"""Development-only Python entry point for a bounded snapshot counterfactual.

This supports one typed Note, threat alert, Move, or Gather intervention on a
paused, exact-tick schedule. The threat alert is the FaunaAlert a model's
send_message kind threat produces. It delegates the three fresh restores and
byte-identical null gate to counterfactual_pair. It neither recalls controllers
nor exports data; tools/baselines/fork_resume.py continues model controllers
after a fork (docs/reboot/fork_resume.md).
"""

from __future__ import annotations

import hashlib
import math
import tomllib
from dataclasses import dataclass
from pathlib import Path

from tools.engine.snapshot import load_dispatches, load_snapshot, snapshot_header
from tools.engine.witness import canonical_snapshot
from tools.seat import counterfactual_pair as pair


class UnsupportedFork(ValueError):
    """The request is outside this development API's supported fork contract."""


@dataclass(frozen=True)
class SendNote:
    """The existing SendMessage/Note wire command, targeting one scientist."""

    sender: int
    target: int
    text: str

    @property
    def agent_id(self) -> int:
        return self.sender

    @property
    def label(self) -> str:
        return "send_note"

    def wire_payload(self, tick: int) -> dict:
        if type(self.sender) is not int or self.sender < 0:
            raise UnsupportedFork("note sender must be a nonnegative agent id")
        if type(self.target) is not int or self.target < 0:
            raise UnsupportedFork("note target must be a nonnegative agent id")
        if not isinstance(self.text, str) or not self.text or len(self.text.encode()) > 120:
            raise UnsupportedFork("note text must be 1 to 120 UTF-8 bytes")
        return {"SendMessage": {"message": {
            "sender": self.sender, "tick": tick,
            "payload": {"Note": {"text": self.text}}},
            "target": {"Agent": self.target}}}


@dataclass(frozen=True)
class Move:
    """The existing Move wire command, targeting a world position."""

    agent_id: int
    x: float
    y: float

    @property
    def label(self) -> str:
        return "move"

    def wire_payload(self, tick: int) -> dict:
        if type(self.agent_id) is not int or self.agent_id < 0:
            raise UnsupportedFork("move agent must be a nonnegative agent id")
        for value in (self.x, self.y):
            try:
                coordinate = float(value) if type(value) in (int, float) else math.nan
            except OverflowError:
                coordinate = math.nan
            if not math.isfinite(coordinate) or abs(coordinate) > 3.4028234663852886e38:
                raise UnsupportedFork("move coordinates must be finite f32 values")
        return {"Move": {"target": {"x": float(self.x), "y": float(self.y)}}}


@dataclass(frozen=True)
class SendThreatAlert:
    """A threat alert from one scientist: the FaunaAlert wire action the
    send_message tool builds for kind threat (openreward.server.plan_message),
    so the injected alert is the one a model would send. target is a
    teammate id or "all"."""

    sender: int
    target: int | str
    zone: int
    fauna_type: str = "leviathan"

    @property
    def agent_id(self) -> int:
        return self.sender

    @property
    def label(self) -> str:
        return "send_threat_alert"

    def wire_payload(self, tick: int, *, config: str) -> dict:
        from openreward.server import SendMessageParams, plan_message

        if type(self.sender) is not int or self.sender < 0:
            raise UnsupportedFork("alert sender must be a nonnegative agent id")
        if self.target != "all" and (type(self.target) is not int or self.target < 0):
            raise UnsupportedFork('alert target must be a nonnegative agent id or "all"')
        if type(self.zone) is not int:
            raise UnsupportedFork("alert zone must be an integer zone id")
        info, agent_count = _episode_shape(config)
        try:
            plan = plan_message(
                SendMessageParams(agent_id=self.sender, to=self.target, kind="threat",
                                  zone=self.zone, fauna_type=self.fauna_type),
                episode_info=info, agent_count=agent_count, tick=int(tick),
                bandwidth_remaining=None, fauna_kinds=True)
        except ValueError as error:
            raise UnsupportedFork(f"alert fails the send_message checks: {error}") from error
        (action,) = plan.actions
        return action


def _episode_shape(config: str) -> tuple[dict, int]:
    """The zones and scientist count plan_message checks, from the config."""
    path = Path(__file__).resolve().parents[2] / "episodes" / f"{config}.toml"
    try:
        parsed = tomllib.loads(path.read_text())
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise UnsupportedFork(f"cannot read the config {config!r}: {error}") from error
    zones = [{"zone_id": int(z["zone_id"]), "position": dict(z.get("position") or {})}
             for z in (parsed.get("map") or {}).get("zones") or []]
    count = int((parsed.get("agents") or {}).get("count", 0) or 0)
    return {"zones": zones}, count


@dataclass(frozen=True)
class Gather:
    """The existing Gather wire command, targeting one resource node."""

    agent_id: int
    node_id: int

    @property
    def label(self) -> str:
        return "gather"

    def wire_payload(self, tick: int) -> dict:
        if type(self.agent_id) is not int or self.agent_id < 0:
            raise UnsupportedFork("gather agent must be a nonnegative agent id")
        if type(self.node_id) is not int or not 0 <= self.node_id < 2**64:
            raise UnsupportedFork("gather node must be an unsigned 64-bit node id")
        return {"Gather": {"resource_node": self.node_id}}


@dataclass(frozen=True)
class ForkRequest:
    config: str
    seed: int
    tick_rate: float
    snapshot: bytes
    schedule: tuple[pair.Dispatch, ...]
    end_tick: int
    sim_binary: Path
    source: dict
    controller_version: str
    pair_id: str
    intervention_tick: int
    command: SendNote | SendThreatAlert | Move | Gather
    source_replay_report: Path | None = None
    compare_seat: int | None = None


def run_recorded_counterfactual(*, snapshot_path: Path, action_log: Path,
                                config: str, seed: int, tick_rate: float,
                                end_tick: int, sim_binary: Path, source: dict,
                                controller_version: str, pair_id: str,
                                intervention_tick: int,
                                command: SendNote | SendThreatAlert | Move | Gather,
                                source_replay_report: Path | None = None,
                                compare_seat: int | None = None) -> dict:
    """Fork a saved snapshot using a dp_replay exact-tick dispatch log.

    The log may cover the whole source episode. Only commands in the fork
    interval are replayed. Their recorded dispatch ticks and payloads are
    preserved; no controller is called to fill gaps.
    """
    snapshot = load_snapshot(Path(snapshot_path))
    try:
        branch_tick = snapshot_header(snapshot)["tick"]
    except (ValueError, KeyError, TypeError) as error:
        raise UnsupportedFork(f"invalid snapshot header: {error}") from error
    schedule = tuple(pair.Dispatch(tick, agent, payload)
                     for tick, agent, payload in load_dispatches(Path(action_log))
                     if branch_tick <= tick < end_tick)
    return run_counterfactual(ForkRequest(
        config=config, seed=seed, tick_rate=tick_rate, snapshot=snapshot,
        schedule=schedule, end_tick=end_tick, sim_binary=sim_binary,
        source=source, controller_version=controller_version, pair_id=pair_id,
        intervention_tick=intervention_tick, command=command,
        source_replay_report=source_replay_report,
        compare_seat=compare_seat))


def run_counterfactual(request: ForkRequest) -> dict:
    """Run an identical null pair, then one typed intervention branch.

    The source mapping is a caller provenance assertion from a P6.1 replay
    report. The original binary identity must be established outside this API.
    A passed return means the state/null/stream gates passed. The supplied
    schedule is a new fork from the verified start snapshot, not a verified
    continuation of the historical trace.
    """
    if type(request) is not ForkRequest:
        raise UnsupportedFork("expected a ForkRequest")
    if type(request.command) not in (SendNote, SendThreatAlert, Move, Gather):
        raise UnsupportedFork(
            "only typed SendNote, SendThreatAlert, Move, and Gather interventions are supported")
    if not isinstance(request.source, dict):
        raise UnsupportedFork("source lineage must be a mapping")
    if request.source.get("clock_mode") != "paused":
        raise UnsupportedFork("only a paused source clock is supported")
    if type(request.snapshot) is not bytes:
        raise UnsupportedFork("snapshot must be raw sim bytes")
    try:
        header = snapshot_header(request.snapshot)
    except (ValueError, KeyError, TypeError) as error:
        raise UnsupportedFork(f"invalid snapshot header: {error}") from error
    if (type(request.intervention_tick) is not int or type(request.end_tick) is not int
            or not header["tick"] <= request.intervention_tick < request.end_tick):
        raise UnsupportedFork("intervention tick is outside the fork interval")
    if type(request.schedule) is not tuple or any(type(row) is not pair.Dispatch
                                                   for row in request.schedule):
        raise UnsupportedFork("schedule must be a tuple of recorded Dispatch rows")
    slots = [(row.tick, row.agent_id) for row in request.schedule]
    if any(type(tick) is not int or type(agent) is not int or
           tick < header["tick"] or tick >= request.end_tick or agent < 0
           for tick, agent in slots):
        raise UnsupportedFork("schedule contains an unsupported dispatch slot")
    if slots != sorted(slots) or len(slots) != len(set(slots)):
        raise UnsupportedFork("schedule must be ordered with one command per agent and tick")
    command = request.command
    payload = (command.wire_payload(request.intervention_tick, config=request.config)
               if type(command) is SendThreatAlert
               else command.wire_payload(request.intervention_tick))
    if (request.intervention_tick, command.agent_id) in slots:
        raise UnsupportedFork("intervention overlaps a scheduled command for its agent")
    if (request.compare_seat is not None and
            (type(request.compare_seat) is not int or request.compare_seat < 0)):
        raise UnsupportedFork("comparison seat must be a nonnegative scientist id")
    try:
        named_streams = tuple(sorted(pair._stream_states(request.snapshot)))
    except (ValueError, KeyError, TypeError) as error:
        raise UnsupportedFork(f"invalid named streams: {error}") from error
    if not named_streams:
        raise UnsupportedFork("the snapshot has no named random streams to compare")
    # Gather can change resource visibility, harvest noise, disaster triggers,
    # and action telemetry. Compare the corruption and message streams; the
    # latter appear in snapshots only after they have been used.
    if type(command) is Gather:
        unrelated_streams = tuple(name for name in named_streams
                                  if name in ("corruption", "message_noise",
                                              "message_payload_noise"))
    elif type(command) is Move:
        # Movement can change which resource estimates draw perception noise.
        unrelated_streams = tuple(name for name in named_streams if name != "perception")
    else:
        unrelated_streams = named_streams
    if not unrelated_streams:
        raise UnsupportedFork("the snapshot has no unrelated random streams to compare")
    dispatch = pair.Dispatch(request.intervention_tick, command.agent_id, payload)
    report = pair.run_pair(
        config=request.config, seed=request.seed, tick_rate=request.tick_rate,
        snapshot=request.snapshot, schedule=list(request.schedule),
        end_tick=request.end_tick, sim_binary=request.sim_binary,
        source=request.source, controller_version=request.controller_version,
        pair_id=request.pair_id,
        source_replay_report=request.source_replay_report,
        intervention=pair.Intervention(dispatch, command.label, unrelated_streams),
        compare_seat=request.compare_seat)
    initial_hash = hashlib.sha256(canonical_snapshot(request.snapshot)).hexdigest()
    branches = {"control": report["null"]["control"],
                "null_repeat": report["null"]["repeat"],
                "intervention": report["intervention"]}
    initial_equal = all(rows and rows[0]["canonical_sha256"] == initial_hash
                        for rows in branches.values())
    null_streams_equal = (
        len(branches["control"]) == len(branches["null_repeat"])
        and all(left["named_streams"] == right["named_streams"]
                for left, right in zip(branches["control"], branches["null_repeat"])))
    shared_prefix_equal = all(
        left["tick"] == right["tick"] and left["canonical_sha256"] == right["canonical_sha256"]
        for left, right in zip(branches["control"], branches["intervention"])
        if left["tick"] <= request.intervention_tick)
    if not initial_equal or not report["null_equal_raw_bytes"] or not null_streams_equal:
        raise RuntimeError("restored branches do not share the source state and null streams")
    shared = {"pair_id": request.pair_id,
              "branch_tick": header["tick"],
              "branch_snapshot_sha256": report["lineage"]["branch_snapshot_sha256"],
              "config": report["lineage"]["config"],
              "config_sha256": report["lineage"]["config_sha256"],
              "seed": report["lineage"]["seed"],
              "tick_rate": report["lineage"]["tick_rate"],
              "sim_binary_sha256": report["lineage"]["sim_binary_sha256"],
              "controller_version": report["lineage"]["controller_version"],
              "source": request.source,
              "source_replay": report["lineage"]["source_replay"],
              "baseline_schedule_provenance": "caller_supplied_unverified",
              "historical_continuation_verified": False,
              "schedule_sha256": report["lineage"]["schedule_sha256"]}
    report["branch_lineage"] = {
        name: {**shared, "branch_id": f"{request.pair_id}:{name}",
               "intervention": (report["lineage"]["intervention"]
                                if name == "intervention" else None)}
        for name in branches}
    report["lineage_checks"] = {
        "same_source_snapshot": initial_equal,
        "same_null_named_streams": null_streams_equal,
        "shared_state_through_intervention_tick": shared_prefix_equal,
        "unrelated_named_streams_equal": report["unrelated_streams_equal"],
    }
    report["passed"] = report["passed"] and shared_prefix_equal
    return report
