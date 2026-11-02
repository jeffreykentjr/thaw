#!/usr/bin/env python3
"""Replay check (HS-6, docs/reboot/human_seat_design.md section 6.7).

The sim is deterministic given its config, its seed and the tick each action
lands on. This tool starts a fresh paused sim with a run's config and seed,
re-sends every command the run landed, at its landing tick and in agent-id
order (the per-agent scheduler's landing rule), through the same tool surface
the runner used, and compares where it ends up with where the run ended up.
A run that fails the check is an instrument fault. It works for a human-seat
session (the person's commands are ordinary command rows with seat fields)
and for model runs of the per-agent and centralized runners on the paused,
assigned-latency and replay clocks.

The landing tick of a command:

- a human-seat row carries `land_tick` (and `decided_tick`);
- a model row lands at its `tick_before` (the tick its dispatch batch was
  sent at), on every clock. The tool checks this wherever a row carries
  more: `land_tick` must equal `tick_before`, and on the assigned clock
  `decided_tick + assigned_charge_ticks` must too.

What is compared:

- every replayed command: the tool surface queues it (the run's did, or it
  would not have reached the sim) and the sim's outcome (`action_result`) and
  the tick after it match the run's row (non-blocking runs; a blocking run's
  rows record the resolved outcome, so they are not compared);
- where the run stopped:
  - after the episode's own end: the sim's EpisodeScore, hashed as the
    witness hashes it (`score_hash`), against the score in the run's
    RESULT_JSON, and the survival tick;
  - where the runner stopped it (a step cap, abandonment, an error): the
    canonical sha256 of a world snapshot at that tick against the one the
    runner recorded (`final_snapshot`, `--final-snapshot on`, on by default
    with a human seat), and the tick;
- the sim's per-tick metrics log, hashed as the witness does, against the
  run's log when there is one (paid runs keep it under `metrics/`).

The run passes when every compared item matches and at least one world-state
reference (score, snapshot or metrics) was available. The report says which
were.

Usage:

  .venv/bin/python tools/seat/replay_session.py TRACE.jsonl \\
      [--result RESULT.log|.json] [--metrics RUN.bin] [--sim-binary PATH] \\
      [--out REPORT.json]

A trace under a run directory's `traces/` finds its RESULT_JSON in
`logs/<name>.log` and its metrics in `metrics/<name>.bin` by itself. Exit
status: 0 passed, 1 failed, 2 not replayable.
"""

from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import json
import os
import shlex
import sys
import tempfile
import time
from dataclasses import dataclass, field
from itertools import groupby
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parents[1]
for _path in (ROOT, ROOT / "tools" / "baselines"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

MAX_REPORTED = 20
TERMINAL_OUTCOMES = frozenset({"win", "loss", "partial", "timeout"})
CHUNK = 1000


class NotReplayable(RuntimeError):
    """The trace cannot be replayed (a realtime run, a changed config)."""


@dataclass
class Command:
    tick: int
    agent_id: int
    order: int
    name: str
    args: dict
    action_result: str | None
    tick_after: int | None
    step: int | None
    seat: bool = False


@dataclass
class Session:
    trace: Path
    header: dict
    steps: list
    result: dict | None = None
    result_path: Path | None = None
    metrics_path: Path | None = None
    commands: list = field(default_factory=list)
    landing_mismatches: list = field(default_factory=list)


# -- reading a run -------------------------------------------------------------

def _read_jsonl(path):
    rows = []
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt") as source:
        for line in source:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def read_result(path):
    """RESULT_JSON from a runner log (the RESULT_JSON: line) or a JSON file."""
    path = Path(path)
    text = path.read_text()
    for line in reversed(text.splitlines()):
        if "RESULT_JSON: " in line:
            return json.loads(line.split("RESULT_JSON: ", 1)[1])
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def _discover(trace, kind, suffix):
    """runs/<cell>/traces/<name>.jsonl -> runs/<cell>/<kind>/<name><suffix>."""
    trace = Path(trace)
    if trace.parent.name != "traces":
        return None
    name = trace.name.removesuffix(".gz").removesuffix(".jsonl")
    candidate = trace.parent.parent / kind / (name + suffix)
    return candidate if candidate.is_file() else None


def landing_tick(row):
    """The tick a command row landed at, and a reason when the row's own
    fields disagree about it (None when they agree)."""
    metadata = row.get("tool_metadata") or {}
    tick_before = int(metadata.get("tick_before", row.get("tick_before")))
    problems = []
    if row.get("land_tick") is not None and int(row["land_tick"]) != tick_before:
        problems.append(f"land_tick {row['land_tick']} != tick_before {tick_before}")
    if row.get("tick_before") is not None and int(row["tick_before"]) != tick_before:
        problems.append(
            f"row tick_before {row['tick_before']} != dispatch tick_before {tick_before}")
    charge = row.get("assigned_charge_ticks")
    if row.get("decided_tick") is not None and charge is not None:
        if int(row["decided_tick"]) + int(charge) != tick_before:
            problems.append(
                f"decided_tick {row['decided_tick']} + charge {charge} != {tick_before}")
    land = int(row["land_tick"]) if row.get("seat") == "human" and row.get("land_tick") is not None \
        else tick_before
    return land, ("; ".join(problems) or None)


def landed_commands(header, steps, command_tools):
    """(commands in landing order, landing-tick disagreements). A command
    row counts when it reached the sim: dispatched, with the tick metadata a
    sent command gets (a call refused before the sim has none)."""
    per_agent = header.get("architecture") == "per-agent"
    commands, mismatches = [], []
    for order, row in enumerate(steps):
        name = row.get("action_name")
        if name not in command_tools or not row.get("dispatched"):
            continue
        metadata = row.get("tool_metadata") or {}
        if metadata.get("tick_after") is None:
            continue
        args = json.loads(row.get("tool_args_json") or row.get("tool_call_json") or "{}")
        if not isinstance(args, dict):
            continue
        agent_id = int(row["agent_id"]) if per_agent else int(args.get("agent_id", row["agent_id"]))
        args["agent_id"] = agent_id
        tick, problem = landing_tick(row)
        if problem:
            mismatches.append({"step": row.get("step"), "agent_id": agent_id, "problem": problem})
        commands.append(Command(
            tick=tick, agent_id=agent_id, order=order, name=name, args=args,
            action_result=row.get("action_result"),
            tick_after=(int(row["tick_after"]) if row.get("tick_after") is not None else None),
            step=row.get("step"), seat=row.get("seat") == "human",
        ))
    commands.sort(key=lambda c: (c.tick, c.agent_id, c.order))
    return commands, mismatches


def load_session(trace, *, result=None, metrics=None):
    from llm_agent import COMMAND_TOOLS

    rows = _read_jsonl(trace)
    headers = [r for r in rows if r.get("record_type") == "episode_header"]
    if not headers:
        raise NotReplayable(f"{trace}: no episode_header row")
    steps = [r for r in rows if r.get("record_type") in (None, "step")]
    result_path = Path(result) if result else _discover(trace, "logs", ".log")
    metrics_path = Path(metrics) if metrics else _discover(trace, "metrics", ".bin")
    session = Session(
        trace=Path(trace), header=headers[0], steps=steps,
        result=read_result(result_path) if result_path else None,
        result_path=result_path, metrics_path=metrics_path,
    )
    session.commands, session.landing_mismatches = landed_commands(
        session.header, steps, COMMAND_TOOLS)
    return session


def final_row(session):
    """The run's episode-level last row (terminal_state or final_state)."""
    for row in reversed(session.steps):
        if row.get("action_name") in ("terminal_state", "final_state"):
            return row
    return None


def recorded_snapshot(session):
    row = final_row(session) or {}
    snap = row.get("final_snapshot")
    if snap is None and session.result:
        snap = session.result.get("final_snapshot")
    return snap if isinstance(snap, dict) and snap.get("sha256") else None


# -- replaying -------------------------------------------------------------------

def _config_sha256(config):
    from openreward.sim_manager import episode_config_candidates

    path = next((Path(p) for p in episode_config_candidates(config, ROOT) if Path(p).is_file()), None)
    return hashlib.sha256(path.read_text().encode()).hexdigest() if path else None


def check_replayable(header):
    if header.get("realtime") or header.get("clock_mode") == "realtime":
        raise NotReplayable("a realtime run: its landing ticks are not the runner's")
    config = header.get("config")
    if not config:
        raise NotReplayable("the header names no config")
    recorded = header.get("config_sha256")
    current = _config_sha256(config)
    if recorded and current is None and Path(config).is_absolute():
        raise NotReplayable(f"episode config is unavailable: {config}")
    if recorded and current and recorded != current:
        raise NotReplayable(
            f"episode config {config} changed since the run "
            f"({current[:12]} now, {recorded[:12]} then)")


@contextlib.contextmanager
def _env_vars(**values):
    saved = {k: os.environ.get(k) for k in values}
    try:
        for key, value in values.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = str(value)
        yield
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class Replayer:
    """A fresh paused sim driven the way the runner drives it: commands in a
    dispatch batch that advances one tick, the clock through the
    environment's advance_ticks in chunks of at most 1000."""

    def __init__(self, header, *, on_tick=None):
        from openreward.server import ThawEnvironment

        task_spec = {
            "config": header["config"],
            "tick_rate": header.get("tick_rate") or 2,
            "synchronous": True,
            "realtime": False,
            "sync_action_mode": "nonblocking",
        }
        if header.get("seed") is not None:
            task_spec["seed"] = header["seed"]
        self.env = ThawEnvironment(task_spec=task_spec)
        self.env.setup()
        self.agent_count = int(self.env._agent_count)
        self.tick = self._observed_tick()
        self.on_tick = on_tick
        self.last_recorded_tick = None

    def record_tick(self):
        """Record the state after a completed tick, while it is snapshotable."""
        if self.on_tick is None or self.tick == self.last_recorded_tick:
            return
        reply = self.env.bridge.request_snapshot()
        if reply.get("status") != "ok" or int(reply.get("tick", -1)) != self.tick:
            raise NotReplayable(f"snapshot unavailable at replay tick {self.tick}: {reply}")
        self.on_tick(self.tick, reply["snapshot"])
        self.last_recorded_tick = self.tick

    def _observed_tick(self):
        bridge = self.env.bridge
        ticks = [int((bridge.get_latest_observation(a) or {}).get("tick", 0) or 0)
                 for a in range(self.agent_count)]
        return min(ticks) if ticks else 0

    def finished(self):
        return bool(self.env._check_finished())

    def await_tick(self, tick, timeout=30.0):
        from openreward.zmq_bridge import ObservationWaitTimeout

        try:
            self.env.bridge.wait_for_observations_at_tick(
                tick, range(self.agent_count), timeout=timeout)
        except ObservationWaitTimeout as exc:
            raise NotReplayable(f"observations unavailable at replay tick {tick}: {exc}") from exc

    def control_terminal(self):
        """Resolve a completed score without relying on lossy PUB delivery."""
        bridge = self.env.bridge
        request = getattr(bridge, "request_final_score", None)
        score = request() if request is not None else None
        if (not isinstance(score, dict) or score.get("outcome") not in TERMINAL_OUTCOMES
                or type(score.get("survival_ticks")) is not int or score["survival_ticks"] < 0):
            return None
        bridge.terminal_data = score
        bridge.episode_finished = True
        return score

    def advance_to(self, target):
        """Advance to target; False when the episode ends first."""
        from openreward.server import AdvanceTicksParams

        while self.tick < target:
            if self.finished():
                return False
            chunk = min(1 if self.on_tick is not None else CHUNK, target - self.tick)
            tick_before = self.tick
            out = self.env.advance_ticks(AdvanceTicksParams(ticks=chunk, agent_id=0))
            metadata = out.metadata or {}
            advanced = int(metadata.get("advanced_ticks", 0) or 0)
            self.tick = int(metadata.get("tick_after", self.tick) or self.tick)
            terminal_tick = None
            score = None
            # The score can reach the bridge before the final seat views, so
            # advance_ticks may report zero even though the terminal tick ran.
            if out.finished or self.env.bridge.episode_finished:
                outcome = metadata.get("outcome")
                score = metadata if outcome in TERMINAL_OUTCOMES else None
                if score is None:
                    candidate = self.env.bridge.terminal_data
                    candidate_outcome = (candidate.get("outcome")
                                         if isinstance(candidate, dict) else None)
                    if candidate_outcome in TERMINAL_OUTCOMES:
                        score = candidate
                if score is not None:
                    terminal_tick = score.get("survival_ticks")
            if score is None and self.on_tick is None:
                # A large control chunk can finish after the scored horizon
                # before the PUB terminal flag arrives. Its physical end tick
                # is not a seat observation target or the scored horizon.
                score = self.control_terminal()
                if score is not None:
                    terminal_tick = score["survival_ticks"]
            score_advanced = type(terminal_tick) is int and terminal_tick > tick_before
            if type(terminal_tick) is int:
                self.tick = terminal_tick
            if self.tick > tick_before and (advanced > 0 or score_advanced):
                # Score/metrics replay has no terminal seat-view reference.
                # Terminal PUB delivery can omit that final tick even when
                # the reliable score and complete metrics reached it. View
                # capture callbacks still require every seat observation.
                if not score_advanced or self.on_tick is not None:
                    try:
                        self.await_tick(self.tick)
                    except NotReplayable:
                        # Keep missing nonterminal views fatal. A late score
                        # may resolve this wait only for score/metrics replay.
                        score = self.control_terminal() if self.on_tick is None else None
                        if score is None:
                            raise
                        self.tick = score["survival_ticks"]
                        return False
                self.record_tick()
            if score is not None or out.finished or advanced <= 0:
                return not self.finished() and self.tick >= target
        return not self.finished()

    def run_out(self):
        """Advance until the episode ends on its own."""
        while not self.finished():
            if not self.advance_to(self.tick + CHUNK):
                break
        return self.terminal()

    def terminal(self):
        self.finished()
        data = getattr(self.env, "_resolved_terminal", None)
        if data is None and self.env.bridge is not None:
            data = self.env.bridge.terminal_data
        return data

    def land(self, commands):
        """Send one landing tick's commands in one batch; returns
        [(command, output or None, refusal text or None)]."""
        from llm_agent import dispatch_tool_call

        env = self.env
        env.begin_dispatch_batch()
        queued, results = [], []
        try:
            for command in commands:
                output, text = dispatch_tool_call(env, command.name, dict(command.args))
                metadata = (output.metadata or {}) if output is not None else {}
                if metadata.get("deferred_dispatch"):
                    queued.append(command)
                else:
                    results.append((command, output, text))
            outputs = env.commit_dispatch_batch()
        finally:
            if env._dispatch_batch is not None:
                env.abort_dispatch_batch()
        if queued:
            self.tick += 1
            score = self.control_terminal() if self.on_tick is None else None
            if score is None:
                try:
                    self.await_tick(self.tick)
                except NotReplayable:
                    score = self.control_terminal() if self.on_tick is None else None
                    if score is None:
                        raise
            if score is not None and score["survival_ticks"] != self.tick:
                raise NotReplayable("terminal command batch ended at a different scored tick")
            self.record_tick()
        for command, output in zip(queued, outputs):
            results.append((command, output, None))
        return results

    def snapshot(self):
        from tools.engine.witness import canonical_snapshot

        reply = self.env.bridge.request_snapshot()
        if reply.get("status") != "ok":
            return {"error": str(reply.get("error", reply))}
        digest = hashlib.sha256(canonical_snapshot(reply["snapshot"])).hexdigest()
        return {"tick": int(reply["tick"]), "sha256": digest}

    def close(self):
        self.env.teardown()


def _check(session_value, replay_value):
    return {"session": session_value, "replay": replay_value,
            "match": session_value == replay_value}


def tool_result_reference(output):
    """Use the terminal score when the ending reply omits action fields."""
    metadata = output.metadata or {}
    result, after = metadata.get("action_result"), metadata.get("tick_after")
    scored_tick = metadata.get("survival_ticks")
    if (output.finished and metadata.get("outcome") in TERMINAL_OUTCOMES
            and type(scored_tick) is int and scored_tick >= 0):
        if result is None:
            result = "finished"
        if after is None:
            after = scored_tick
    return result, after


def terminal_pending_move_reply(command, output, score, end_tick):
    """Recognize a pending move view delivered before its terminal wrapper."""
    metadata = output.metadata or {}
    return bool(
        command.name == "move_to" and command.action_result == "finished"
        and not output.finished and metadata.get("action_result") == "pending"
        and metadata.get("action_type") == "move"
        and type(metadata.get("tick_before")) is int and metadata["tick_before"] == command.tick
        and type(metadata.get("tick_after")) is int
        and isinstance(score, dict) and score.get("outcome") in TERMINAL_OUTCOMES
        and type(score.get("survival_ticks")) is int
        and score["survival_ticks"] == end_tick == command.tick_after
        == metadata["tick_after"] == command.tick + 1
    )


def _terminal_receipt(command, output, score, end_tick, row, snapshot,
                      *, action, result, target):
    """Bind a generic ending reply to the same final action receipt.

    The terminal PUB message can wrap the final dispatch before or after its
    ordinary reply is built. Only a current public receipt matching the
    reliable control snapshot permits this projection, in either direction.
    Explicit failures and other actions retain ordinary result comparison.
    """
    got, after = tool_result_reference(output)
    metadata = output.metadata or {}
    recorded = row.get("tool_metadata") or {}
    if not (
        command.name == action and {command.action_result, got} == {result, "finished"}
        and isinstance(score, dict) and score.get("outcome") in TERMINAL_OUTCOMES
        and type(score.get("survival_ticks")) is int
        and type(command.tick) is int and type(command.tick_after) is int
        and score["survival_ticks"] == end_tick == after == command.tick_after == command.tick + 1
        and row.get("dispatched") is True and row.get("action_name") == command.name
        and row.get("action_result") == command.action_result
        and row.get("agent_id") == command.agent_id
        and recorded.get("action_result") == command.action_result
        and recorded.get("action_type") == action
        and recorded.get("acting_agent_id") == command.agent_id
        and type(recorded.get("tick_before")) is int and recorded["tick_before"] == command.tick
        and type(recorded.get("tick_after")) is int and recorded["tick_after"] == end_tick
    ):
        return None
    terminal_metadata = metadata if got == "finished" else recorded
    if (terminal_metadata.get("outcome") != score["outcome"]
            or type(terminal_metadata.get("survival_ticks")) is not int
            or terminal_metadata["survival_ticks"] != end_tick
            or (got == "finished" and not output.finished)):
        return None
    if got == "finished" and any(
        key in metadata and metadata[key] != value for key, value in (
            ("action_type", action), ("acting_agent_id", command.agent_id),
            ("tick_before", command.tick), ("tick_after", end_tick))
    ):
        return None
    if got == result and (
        output.finished or metadata.get("action_type") != action
        or metadata.get("acting_agent_id") != command.agent_id
        or type(metadata.get("tick_before")) is not int or metadata["tick_before"] != command.tick
        or type(metadata.get("tick_after")) is not int or metadata["tick_after"] != end_tick
    ):
        return None
    try:
        import msgpack

        args = json.loads(row["tool_args_json"])
        args["agent_id"] = command.agent_id
        if args != command.args:
            return None
        public = json.loads(row["tool_result_content"])
        own = public["agent"]
        receipt = own["last_action_outcome"]
        summary = {"action_type": action, "target": target}
        if (type(public["tick"]) is not int or public["tick"] != end_tick
                or own["id"] != command.agent_id or receipt["result"] != result
                or type(receipt["outcome_tick"]) is not int or receipt["outcome_tick"] != end_tick
                or receipt["action_submitted"] != summary or receipt["action_executed"] != summary):
            return None
        if snapshot.get("status") != "ok" or type(snapshot.get("tick")) is not int or snapshot["tick"] != end_tick:
            return None
        world = msgpack.unpackb(snapshot["snapshot"], raw=False, strict_map_key=False)
        if type(world["tick"]) is not int or world["tick"] != end_tick:
            return None
        agents = [saved["components"] for saved in world["entities"]["agents"]]
        agents += [saved["components"][0] for saved in world["entities"]["acting_agents"]]
        matches = [agent for agent in agents if agent["agent_id"] == command.agent_id]
        if len(matches) != 1:
            return None
        agent = matches[0]
        actual = dict(agent["action_outcome"])
        if actual.get("result") != result.capitalize():
            return None
        actual["result"] = result
        if actual != receipt or agent["action_timestamp"] != end_tick:
            return None
    except (KeyError, TypeError, ValueError, IndexError):
        return None
    proof = {"basis": f"terminal_{action}_receipt", "step": command.step,
             "agent_id": command.agent_id, "tick": command.tick, "tick_after": end_tick,
             "recorded": command.action_result, "replay": got, "receipt": receipt}
    return args, own, agent, world, proof


def terminal_deposit_reply(command, output, score, end_tick, row, snapshot):
    """Require a current successful deposit receipt and an empty deposited slot."""
    target = command.args.get("target")
    slot = command.args.get("slot")
    if type(slot) is not int or slot < 0 or type(target) is not int or target < 0:
        return None
    checked = _terminal_receipt(command, output, score, end_tick, row, snapshot,
                                action="deposit", result="success", target=target)
    if checked is None:
        return None
    _, own, agent, _, proof = checked
    try:
        public_slots = [s for s in own["inventory"] if s["slot"] == slot]
        if (agent["location"] != {"InZone": target}
                or agent["inventory"]["slots"][slot] is not None
                or len(public_slots) != 1 or public_slots[0]["item"] is not None
                or public_slots[0]["quantity"] != 0):
            return None
    except (KeyError, TypeError, ValueError, IndexError):
        return None
    return proof


def terminal_process_reply(command, output, score, end_tick, row, snapshot):
    """Require the exact processing action to have started on the terminal tick."""
    args = command.args
    slot, station = args.get("input_slot"), args.get("station")
    material, recipe = args.get("building_material", False), args.get("recipe_id")
    if (type(slot) is not int or slot < 0 or type(station) is not int or station < 0
            or type(material) is not bool or (recipe is not None and not isinstance(recipe, str))
            or set(args) - {"agent_id", "input_slot", "station", "building_material", "recipe_id"}):
        return None
    checked = _terminal_receipt(command, output, score, end_tick, row, snapshot,
                                action="process", result="started", target=station)
    if checked is None:
        return None
    _, own, agent, world, proof = checked
    process = {"input_slot": slot, "station": station, "building_material": material}
    if recipe is not None:
        process["recipe_id"] = recipe
    expected = {"Process": process}
    try:
        acting = [saved["components"][1] for saved in world["entities"]["acting_agents"]
                  if saved["components"][0]["agent_id"] == command.agent_id]
        if len(acting) != 1:
            return None
        ongoing = acting[0]
        remaining = ongoing["ticks_remaining"]
        public_slots = [s for s in own["inventory"] if s["slot"] == slot]
        actual_slot = agent["inventory"]["slots"][slot]
        if (agent["action_buffer"] != expected or ongoing["action"] != expected
                or type(ongoing["started_tick"]) is not int or ongoing["started_tick"] != end_tick
                or type(remaining) is not int or remaining <= 0
                or proof["receipt"]["detail"] != f"started, ticks_remaining={remaining}"
                or len(public_slots) != 1 or actual_slot is None
                or public_slots[0]["item"] != actual_slot["item_type"]
                or public_slots[0]["quantity"] != actual_slot["quantity"]
                or type(actual_slot["quantity"]) is not int or actual_slot["quantity"] <= 0):
            return None
    except (KeyError, TypeError, ValueError, IndexError):
        return None
    proof["process"] = process
    proof["ticks_remaining"] = remaining
    return proof


def replay_session(session, *, sim_binary=None, log=print, on_tick=None,
                   on_ready=None):
    """Replay a loaded session and return the report (see the module
    docstring). ``on_ready`` may attach read-only observation listeners before
    the initial tick is recorded; it never decides or sends commands."""
    from tools.engine.witness import score_hash
    from tools.experiments.behavior_scripted_ref import metrics_hash_nowall

    header = session.header
    check_replayable(header)
    compare_results = header.get("dispatch_mode", "nonblocking") == "nonblocking"
    last = final_row(session)
    terminal_session = bool(last and last.get("action_name") == "terminal_state")
    end_tick = None
    if last is not None and last.get("tick_after") is not None:
        end_tick = int(last["tick_after"])
    elif session.result and session.result.get("survival_ticks") is not None:
        end_tick = int(session.result["survival_ticks"])
    snapshot_ref = recorded_snapshot(session)
    if snapshot_ref is not None and not terminal_session:
        end_tick = int(snapshot_ref["tick"])

    report = {
        "trace": str(session.trace),
        "config": header.get("config"),
        "seed": header.get("seed"),
        "architecture": header.get("architecture"),
        "clock_mode": header.get("clock_mode"),
        "assigned_latency_ticks": header.get("assigned_latency_ticks"),
        "human_seats": sorted((header.get("human_seats") or {}).keys()),
        "result_file": str(session.result_path) if session.result_path else None,
        "metrics_file": str(session.metrics_path) if session.metrics_path else None,
        "commands": len(session.commands),
        "seat_commands": sum(1 for c in session.commands if c.seat),
        "landing_ticks": len({c.tick for c in session.commands}),
        "landing_mismatches": session.landing_mismatches[:MAX_REPORTED],
        "landing_mismatch_count": len(session.landing_mismatches),
        "results_compared": compare_results,
        "command_mismatches": [],
        "command_mismatch_count": 0,
        "terminal_reply_projections": [],
        "end": {"kind": "terminal" if terminal_session else "stopped", "tick": end_tick},
        "checks": {},
    }
    mismatches = []

    def mismatch(command, problem):
        mismatches.append({"step": command.step, "agent_id": command.agent_id,
                           "tick": command.tick, "tool": command.name, "problem": problem})

    metrics_dir = tempfile.mkdtemp(prefix="thaw_replay_")
    metrics_out = Path(metrics_dir) / "replay.bin"
    env_vars = {"THAW_METRICS_PATH": str(metrics_out), "THAW_METRICS_DIR": None}
    if sim_binary:
        env_vars["THAW_SIM_BINARY"] = str(sim_binary)
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="thaw_replay_content_") as content_dir:
        if "content_registry" in header or "lua_mod" in header:
            # Recorded rules take precedence over the caller's current files.
            extra = iter(shlex.split(os.environ.get("THAW_SIM_EXTRA_ARGS", "")))
            kept = []
            for arg in extra:
                if arg in ("--content-registry", "--lua-mod"):
                    next(extra, None)
                elif not arg.startswith(("--content-registry=", "--lua-mod=")):
                    kept.append(arg)
            for key, filename in (("content_registry", "registry.toml"), ("lua_mod", "mechanic.lua")):
                if key not in header:
                    continue
                text = header[key]
                if not isinstance(text, str) or not text.strip():
                    raise NotReplayable(f"the recorded {key} is empty or invalid")
                path = Path(content_dir) / filename
                path.write_text(text, encoding="utf-8")
                kept.extend(["--" + key.replace("_", "-"), str(path)])
            env_vars["THAW_SIM_EXTRA_ARGS"] = shlex.join(kept)
        with _env_vars(**env_vars):
            replayer = Replayer(header, on_tick=on_tick)
    try:
        if on_ready is not None:
            on_ready(replayer)
        replayer.record_tick()
        ended_early = None
        for tick, group in groupby(session.commands, key=lambda c: c.tick):
            group = list(group)
            if tick < replayer.tick:
                for command in group:
                    mismatch(command, f"lands at {tick}, before the replay's tick {replayer.tick}")
                continue
            if not replayer.advance_to(tick):
                ended_early = replayer.tick
                for command in group:
                    mismatch(command, f"the replayed episode ended at tick {replayer.tick}")
                break
            for command, output, refused in replayer.land(group):
                if refused is not None:
                    mismatch(command, f"refused before the sim on replay: {refused[:200]}")
                    continue
                got_result, got_after = tool_result_reference(output)
                if (compare_results and terminal_session and command.name == "deposit"
                        and {command.action_result, got_result} == {"success", "finished"}):
                    proof = terminal_deposit_reply(
                        command, output, replayer.terminal(), end_tick,
                        session.steps[command.order], replayer.env.bridge.request_snapshot())
                    if proof is not None:
                        report["terminal_reply_projections"].append(proof)
                        got_result = command.action_result
                if (compare_results and terminal_session and command.name == "process"
                        and {command.action_result, got_result} == {"started", "finished"}):
                    proof = terminal_process_reply(
                        command, output, replayer.terminal(), end_tick,
                        session.steps[command.order], replayer.env.bridge.request_snapshot())
                    if proof is not None:
                        report["terminal_reply_projections"].append(proof)
                        got_result = command.action_result
                if (compare_results and terminal_session and got_result == "pending"
                        and command.action_result == "finished" and terminal_pending_move_reply(
                        command, output, replayer.terminal(), end_tick)):
                    report["terminal_reply_projections"].append({
                        "step": command.step, "tick": command.tick,
                        "tick_after": got_after, "recorded": "finished", "replay": "pending",
                    })
                    got_result = "finished"
                if compare_results and got_result != command.action_result:
                    mismatch(command, f"action_result {got_result!r}, the run had "
                                      f"{command.action_result!r}")
                elif (compare_results and command.tick_after is not None
                      and got_after is not None and int(got_after) != command.tick_after):
                    mismatch(command, f"tick_after {got_after}, the run had {command.tick_after}")
        report["commands_replayed_s"] = round(time.monotonic() - started, 1)
        checks = report["checks"]
        if terminal_session:
            terminal = replayer.run_out() if ended_early is None else replayer.terminal()
            replay_survival = (terminal or {}).get("survival_ticks")
            replay_outcome = (terminal or {}).get("outcome")
            if end_tick is not None:
                checks["survival_ticks"] = _check(end_tick, replay_survival)
            session_outcome = str(last.get("action_result", "")).removeprefix("terminal_")
            checks["outcome"] = _check(session_outcome or None, replay_outcome)
            if session.result and "mode" in session.result:
                checks["score"] = _check(score_hash(session.result), score_hash(terminal))
        else:
            if end_tick is not None and ended_early is None:
                reached = replayer.advance_to(end_tick)
                checks["end_tick"] = _check(end_tick, replayer.tick if reached else None)
                if reached and snapshot_ref is not None:
                    snap = replayer.snapshot()
                    checks["snapshot"] = _check(snapshot_ref["sha256"], snap.get("sha256"))
            elif ended_early is not None:
                checks["end_tick"] = _check(end_tick, None)
    finally:
        replayer.close()
    if session.metrics_path is not None:
        up_to = end_tick
        if terminal_session and "survival_ticks" in report["checks"]:
            up_to = report["checks"]["survival_ticks"]["session"]
        recorded, recorded_n, _ = metrics_hash_nowall(session.metrics_path, up_to_tick=up_to)
        replayed, replayed_n, _ = metrics_hash_nowall(metrics_out, up_to_tick=up_to)
        report["checks"]["metrics"] = {
            **_check(recorded, replayed), "records": [recorded_n, replayed_n],
        }
    with contextlib.suppress(OSError):
        metrics_out.unlink()
        os.rmdir(metrics_dir)
    report["command_mismatches"] = mismatches[:MAX_REPORTED]
    report["command_mismatch_count"] = len(mismatches)
    references = [k for k in ("score", "snapshot", "metrics") if k in report["checks"]]
    report["references"] = references
    failed = [k for k, v in report["checks"].items() if not v["match"]]
    report["failed_checks"] = failed
    report["passed"] = bool(
        references and not failed and not mismatches and not session.landing_mismatches
    )
    report["wall_s"] = round(time.monotonic() - started, 1)
    return report


def summarize(report):
    status = "PASS" if report["passed"] else "FAIL"
    lines = [
        f"{status} {report['trace']}",
        f"  {report['config']} seed {report['seed']}, {report['architecture']}, "
        f"clock {report['clock_mode']}, {report['commands']} commands "
        f"({report['seat_commands']} from a human seat) at {report['landing_ticks']} ticks",
        f"  end: {report['end']['kind']} at tick {report['end']['tick']}",
    ]
    for name, check in report["checks"].items():
        mark = "ok" if check["match"] else "DIFFERS"
        lines.append(f"  {name}: {mark} ({check['session']} / {check['replay']})")
    if not report["references"]:
        lines.append("  no world-state reference (score, snapshot or metrics) in this run")
    if report["landing_mismatch_count"]:
        lines.append(f"  landing-tick disagreements: {report['landing_mismatch_count']}")
    if report["command_mismatch_count"]:
        lines.append(f"  command mismatches: {report['command_mismatch_count']}")
        for item in report["command_mismatches"][:5]:
            lines.append(f"    {item}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("trace", help="the run's step log (JSONL)")
    parser.add_argument("--result", help="the run's RESULT_JSON (a runner log or a JSON file)")
    parser.add_argument("--metrics", help="the run's sim metrics log (.bin)")
    parser.add_argument("--sim-binary", help="thaw-sim to replay with (else THAW_SIM_BINARY, ...)")
    parser.add_argument("--out", help="write the report here as JSON")
    args = parser.parse_args(argv)
    try:
        session = load_session(args.trace, result=args.result, metrics=args.metrics)
        report = replay_session(session, sim_binary=args.sim_binary)
    except NotReplayable as exc:
        print(f"NOT REPLAYABLE {args.trace}: {exc}")
        return 2
    print(summarize(report))
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
