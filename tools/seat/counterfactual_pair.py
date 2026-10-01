"""P6.4 snapshot fork with an exact null control and one wire intervention.

Inputs are an already verified P6.1 snapshot and an explicit, tick-indexed wire
schedule. This module never calls a controller or infers missing commands.
This checks serialized world bytes and named random streams at every post-fork
tick. Optional retained null snapshots supply the separate renderer gate.
"""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import msgpack

from tools.engine.snapshot import restore_snapshot, snapshot_header, take_snapshot
from tools.engine.witness import canonical_snapshot
from tools.seat import replay_session as replay
from tools.seat.replay_timeline import sha256_file

BASELINES = Path(__file__).resolve().parents[1] / "baselines"
if str(BASELINES) not in sys.path:
    sys.path.insert(0, str(BASELINES))


@dataclass(frozen=True)
class Dispatch:
    tick: int
    agent_id: int
    payload: dict


@dataclass(frozen=True)
class Intervention:
    """One additional existing wire action at the declared dispatch tick."""

    dispatch: Dispatch
    label: str
    unrelated_streams: tuple[str, ...]


def _stream_states(snapshot: bytes) -> dict[str, dict]:
    world = msgpack.unpackb(snapshot, raw=False, strict_map_key=False)
    states = (world.get("resources") or {}).get("rngs", {}).get("streams", [])
    return {row["name"]: {key: row[key] for key in
                          ("stream_id", "word_pos_hi", "word_pos_lo")} for row in states}


def _row(tick: int, snapshot: bytes) -> dict:
    return {"tick": tick, "raw_sha256": hashlib.sha256(snapshot).hexdigest(),
            "canonical_sha256": hashlib.sha256(canonical_snapshot(snapshot)).hexdigest(),
            "named_streams": _stream_states(snapshot)}


def _source_replay_lineage(source: dict, report_path: Path | None,
                           branch_tick: int, snapshot: bytes) -> dict:
    """Bind a historical branch to P6.1, or label a free fixture explicitly."""
    if report_path is None:
        fixture_fields = {"fixture", "config", "config_sha256", "sim_binary",
                          "seed", "tick_rate"}
        fields = set(source)
        if (source.get("fixture") != "free-no-model"
                or fields not in (fixture_fields, fixture_fields | {"clock_mode"})
                or ("clock_mode" in source and source["clock_mode"] != "paused")):
            raise ValueError("historical source requires a passed P6.1 replay report")
        return {"kind": "free_fixture", "report": None,
                "continuation": "caller_schedule_only"}
    path = Path(report_path)
    try:
        contents = path.read_bytes()
        report = json.loads(contents)
    except (OSError, ValueError) as exc:
        raise ValueError("P6.1 replay report is missing or malformed") from exc
    if (not isinstance(report, dict) or report.get("schema_version") != 1
            or report.get("passed") is not True
            or report.get("timeline_equal") is not True
            or (report.get("raw_snapshot_hashes_equal") is not True
                and report.get("terminal_transport_difference") is not True)
            or report.get("missing_capture_ticks") != []
            or report.get("source") != source
            or report.get("seed") != source.get("seed")
            or not isinstance(report.get("condition"), str)
            or not report["condition"]):
        raise ValueError("P6.1 replay report did not verify this source")
    timeline = report.get("timeline")
    if not isinstance(timeline, list):
        raise ValueError("P6.1 replay report has no timeline")
    entries = [row for row in timeline if isinstance(row, dict)
               and row.get("tick") == branch_tick]
    if len(entries) != 1:
        raise ValueError("P6.1 replay report lacks a unique branch tick")
    raw = hashlib.sha256(snapshot).hexdigest()
    canonical = hashlib.sha256(canonical_snapshot(snapshot)).hexdigest()
    if (entries[0].get("raw_sha256") != raw
            or entries[0].get("canonical_sha256") != canonical):
        raise ValueError("branch snapshot differs from P6.1 replay timeline")
    return {"kind": "verified_start_snapshot",
            "continuation": "caller_schedule_unverified",
            "report_sha256": hashlib.sha256(contents).hexdigest(),
            "condition": report["condition"], "branch_tick": branch_tick,
            "branch_raw_sha256": raw, "branch_canonical_sha256": canonical}


def _run_branch(config: str, seed: int, tick_rate: float, snapshot: bytes,
                schedule: tuple[Dispatch, ...], end_tick: int,
                seat_view_sink: list[dict] | None = None,
                seat_inbox_sink: list[dict] | None = None,
                seat_id: int | None = None) -> tuple[list[dict], list[bytes]]:
    from openreward.sim_manager import SimManager
    from openreward.zmq_bridge import ZmqBridge
    if seat_view_sink is not None:
        from human_seat import build_seat_view
        from openreward.server import ThawEnvironment

    manager = SimManager(config, tick_rate=tick_rate, realtime=False,
                         seed=seed, synchronous=True)
    bridge = None
    try:
        manager.start()
        bridge = ZmqBridge(manager.ports)
        bridge.register_all(manager.agent_count)
        if seat_view_sink is not None:
            if type(seat_id) is not int or not 0 <= seat_id < manager.agent_count:
                raise ValueError("seat comparison needs a valid scientist id")
            env = ThawEnvironment(task_spec={})
            env.bridge = bridge
            env.episode_info = bridge.request_info().get("episode") or {}
            env._agent_count = manager.agent_count
            # Use the runner's per-seat allowlist even for a full-vision config.
            env.fogged = True
            env.configure_fog_views(per_agent=True)
        tick = restore_snapshot(bridge, snapshot)
        states = [take_snapshot(bridge)[1]]
        rows = [_row(tick, states[0])]
        by_tick: dict[int, list[Dispatch]] = {}
        for dispatch in schedule:
            if not 0 <= dispatch.agent_id < manager.agent_count:
                raise ValueError(f"invalid agent id {dispatch.agent_id}")
            by_tick.setdefault(dispatch.tick, []).append(dispatch)
        while tick < end_tick:
            for dispatch in by_tick.get(tick, ()):
                bridge.send_action(dispatch.agent_id, dispatch.payload)
            reply = bridge.request_advance_ticks(1)
            if reply.get("status") != "ok":
                raise RuntimeError(f"advance at tick {tick} failed: {reply}")
            bridge.wait_for_requested_tick()
            tick += 1
            if seat_view_sink is not None:
                bridge.wait_for_observations_at_tick(tick, [seat_id])
                if seat_inbox_sink is not None:
                    observation = bridge.get_observation_at_tick(seat_id, tick)
                    seat_inbox_sink.append({
                        "tick": tick, "messages": observation.get("messages") or []})
                view = build_seat_view(env, seat_id)
                if view.get("tick") != tick or view.get("agent", {}).get("id") != seat_id:
                    raise RuntimeError("filtered branch seat view is stale or misattributed")
                seat_view_sink.append({"tick": tick, "obs": view})
            actual, state = take_snapshot(bridge)
            if actual != tick:
                raise RuntimeError(f"expected snapshot tick {tick}, got {actual}")
            states.append(state)
            rows.append(_row(tick, state))
        return rows, states
    finally:
        try:
            if bridge is not None:
                bridge.close()
        finally:
            manager.stop()


def run_pair(*, config: str, seed: int, tick_rate: float, snapshot: bytes,
             schedule: list[Dispatch], end_tick: int, sim_binary: Path,
             source: dict, controller_version: str, pair_id: str,
             intervention: Intervention | None = None,
             source_replay_report: Path | None = None,
             snapshot_dir: Path | None = None,
             capture_ticks: set[int] | None = None,
             compare_seat: int | None = None) -> dict:
    """Restore twice for a null gate, then optionally run an intervention pair.

    Historical source snapshots must match a passed P6.1 report at the branch
    tick. The post-fork schedule is caller supplied and is not checked against
    the original trace or P6.1 continuation. A free fixture without that report
    is labeled as such. Other caller metadata remains a provenance assertion.
    Snapshot retention does not derive filtered seat views or verify source
    continuation; the separate frame gate checks those conditions.
    """
    header = snapshot_header(snapshot)
    branch_tick = header["tick"]
    if header["seed"] != seed or end_tick <= branch_tick:
        raise ValueError("seed mismatch or end_tick must follow branch_tick")
    if (snapshot_dir is None) != (capture_ticks is None):
        raise ValueError("snapshot_dir and capture_ticks must be supplied together")
    if capture_ticks is not None and (type(capture_ticks) is not set or not capture_ticks or
            any(type(tick) is not int or not branch_tick <= tick <= end_tick
                for tick in capture_ticks)):
        raise ValueError("capture ticks must be within the fork interval")
    if snapshot_dir is not None and Path(snapshot_dir).exists():
        raise ValueError("snapshot output already exists")
    if not pair_id or not controller_version or not isinstance(source, dict) or not source:
        raise ValueError("pair id, controller version and source lineage are required")
    if any(d.tick < branch_tick or d.tick >= end_tick for d in schedule):
        raise ValueError("schedule dispatch outside the fork interval")
    if intervention is not None:
        if not intervention.label or not intervention.unrelated_streams:
            raise ValueError("intervention label and unrelated streams are required")
        if not branch_tick <= intervention.dispatch.tick < end_tick:
            raise ValueError("intervention dispatch outside the fork interval")
    if compare_seat is not None and (type(compare_seat) is not int or compare_seat < 0):
        raise ValueError("comparison seat must be a nonnegative scientist id")
    binary = Path(sim_binary).resolve()
    if not binary.is_file():
        raise ValueError(f"sim binary missing: {binary}")
    config_sha256 = replay._config_sha256(config)
    if config_sha256 is None:
        raise ValueError(f"config missing: {config}")
    binary_sha256 = sha256_file(binary)
    source_binary_sha256 = (source.get("sim_binary") or {}).get("sha256")
    if not source_binary_sha256 or not source.get("config_sha256"):
        raise ValueError("source lineage lacks pinned sim binary or config digest")
    if source_binary_sha256 != binary_sha256 or source["config_sha256"] != config_sha256:
        raise ValueError("pair binary or config differs from source lineage")
    if source.get("config") != config:
        raise ValueError("pair config name differs from source lineage")
    try:
        source_tick_rate = float(source["tick_rate"])
    except (KeyError, TypeError, ValueError):
        source_tick_rate = None
    if source_tick_rate != float(tick_rate):
        raise ValueError("pair tick rate differs from source lineage")
    if source.get("seed") != seed:
        raise ValueError("pair seed differs from source lineage")
    source_replay = _source_replay_lineage(
        source, source_replay_report, branch_tick, snapshot)
    schedule = tuple(schedule)
    views = ({name: [] for name in ("control", "null_repeat", "intervention")}
             if compare_seat is not None else None)
    inboxes = ({name: [] for name in ("control", "null_repeat", "intervention")}
               if compare_seat is not None else None)

    def run(name: str, commands: tuple[Dispatch, ...]):
        if views is None:
            return _run_branch(config, seed, tick_rate, snapshot, commands, end_tick)
        return _run_branch(config, seed, tick_rate, snapshot, commands, end_tick,
                           seat_view_sink=views[name],
                           seat_inbox_sink=inboxes[name], seat_id=compare_seat)

    with replay._env_vars(THAW_SIM_BINARY=str(binary)):
        control, control_bytes = run("control", schedule)
        null, null_bytes = run("null_repeat", schedule)
        # The raw serialized bytes are the strict gate. Canonical hashes alone
        # could hide a restore allocator difference.
        null_equal = control_bytes == null_bytes
        if not null_equal:
            raise RuntimeError("null fork diverged; intervention is blocked")
        if control[0]["canonical_sha256"] != hashlib.sha256(
                canonical_snapshot(snapshot)).hexdigest():
            raise RuntimeError("restored branch differs from source snapshot")
        changed = None
        if intervention is not None:
            # The per-agent scheduler dispatches same-tick commands by agent id.
            changed_schedule = tuple(sorted(
                (*schedule, intervention.dispatch), key=lambda row: (row.tick, row.agent_id)))
            changed, changed_bytes = run("intervention", changed_schedule)
    stream_names = set(control[0]["named_streams"])
    if intervention is not None and not set(intervention.unrelated_streams) <= stream_names:
        raise ValueError("unknown unrelated named stream")
    first_difference = None
    streams_equal = None
    if changed is not None:
        first_difference = next((left["tick"] for left, right in zip(control, changed)
                                 if left["canonical_sha256"] != right["canonical_sha256"]), None)
        streams_equal = all(
            left["named_streams"][name] == right["named_streams"][name]
            for left, right in zip(control, changed)
            for name in intervention.unrelated_streams)
    first_seat_difference = None
    if views is not None:
        if (views["control"] != views["null_repeat"]
                or inboxes["control"] != inboxes["null_repeat"]):
            raise RuntimeError("null fork filtered seat data diverged")
        if changed is not None:
            first_seat_difference = next((left["tick"] for left, right, inbox_left,
                                          inbox_right in zip(
                views["control"], views["intervention"],
                inboxes["control"], inboxes["intervention"])
                if left != right or inbox_left != inbox_right), None)
            if any(left != right or inbox_left != inbox_right
                   for left, right, inbox_left, inbox_right in zip(
                       views["control"], views["intervention"],
                       inboxes["control"], inboxes["intervention"])
                   if left["tick"] <= intervention.dispatch.tick):
                raise RuntimeError("seat data changed before intervention took effect")
    lineage = {
        "pair_id": pair_id, "branch_tick": branch_tick,
        "branch_snapshot_sha256": hashlib.sha256(snapshot).hexdigest(),
        "config": config, "config_sha256": config_sha256,
        "seed": seed, "tick_rate": tick_rate,
        "sim_binary_sha256": binary_sha256, "source": source,
        "source_replay": source_replay,
        "baseline_schedule_provenance": "caller_supplied_unverified",
        "controller_version": controller_version,
        "schedule_sha256": hashlib.sha256(json.dumps(
            [d.__dict__ for d in schedule], sort_keys=True).encode()).hexdigest(),
        "intervention": None if intervention is None else {
            "label": intervention.label, "dispatch": intervention.dispatch.__dict__,
            "unrelated_streams": list(intervention.unrelated_streams)},
    }
    passed = (null_equal and (changed is None or
              (first_difference is not None and
               first_difference > intervention.dispatch.tick and streams_equal)))
    if views is not None and changed is not None:
        passed = passed and first_seat_difference is not None \
            and first_seat_difference > intervention.dispatch.tick
    retained = None
    if snapshot_dir is not None:
        output = Path(snapshot_dir).resolve()
        output.mkdir(parents=True)
        retained = {"capture_ticks": sorted(capture_ticks)}
        for name, states in (("control", control_bytes), ("null_repeat", null_bytes)):
            branch = output / name
            branch.mkdir()
            records = {}
            for row, state in zip(control if name == "control" else null, states):
                tick = row["tick"]
                if tick not in capture_ticks:
                    continue
                path = branch / f"tick_{tick:08d}.msgpack"
                path.write_bytes(state)
                records[str(tick)] = {"path": str(path), "raw_sha256": row["raw_sha256"],
                                      "canonical_sha256": row["canonical_sha256"]}
            retained[name] = records
        if changed is not None:
            branch = output / "intervention"
            branch.mkdir()
            records = {}
            for row, state in zip(changed, changed_bytes):
                tick = row["tick"]
                if tick in capture_ticks:
                    path = branch / f"tick_{tick:08d}.msgpack"
                    path.write_bytes(state)
                    records[str(tick)] = {"path": str(path),
                                          "raw_sha256": row["raw_sha256"],
                                          "canonical_sha256": row["canonical_sha256"]}
            retained["intervention"] = records
    report = {"schema_version": 1, "lineage": lineage,
            "historical_continuation_verified": False,
            "null_equal_raw_bytes": null_equal, "null": {"control": control, "repeat": null},
            "intervention": changed, "first_intervention_difference_tick": first_difference,
            "unrelated_streams_equal": streams_equal,
            "frames_gate": "pending offline renderer", "passed": passed}
    if views is not None:
        report["seat_comparison"] = {
            "seat": compare_seat, "views": views, "inboxes": inboxes,
            "first_difference_tick": first_seat_difference}
    if retained is not None:
        report["retained_null_snapshots"] = retained
    return report
