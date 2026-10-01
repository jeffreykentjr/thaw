#!/usr/bin/env python3
"""Build and compare typed event logs from existing trace and spectator records.

Usage:
  python -m tools.events.event_log build --trace TRACE.jsonl \
      --recording EPISODE.thawrec -o EVENTS.jsonl
  python -m tools.events.event_log diff LEFT.jsonl RIGHT.jsonl

This R1 slice preserves recorded facts. An opt-in research commitment can
link to one exact recorded Deposit using its simulator-emitted action marker;
other simulator events remain unattributed.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tools.events import SCHEMA_VERSION
from tools.viewer.record_spectator import iter_records

CONTROL_ACTIONS = frozenset({
    "control_event", "provider_request", "provider_response", "compaction",
    "wake_on_message", "terminal_state", "final_state",
})
KIND_ORDER = {"decision": 0, "command": 1, "sim_event": 2}


def _tick(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} must be a non-negative integer")
    return value


def _seat(value):
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _args(row):
    raw = row.get("tool_args_json")
    if raw is None:
        raw = row.get("params")
        if raw is None:
            raw = row.get("tool_args")
        if raw is None:
            return {}
    value = json.loads(raw) if isinstance(raw, str) else raw
    if not isinstance(value, dict):
        raise ValueError("tool_args_json must be a JSON object")
    return value


def _tech_commit_matches(event, command):
    """Match the simulator's explicit Deposit cause to one recorded command."""
    if (event.get("kind") != "sim_event" or event.get("type") != "tech_committed"
            or command.get("kind") != "command" or command.get("type") != "deposit"
            or command.get("seat") != event.get("seat")
            or command.get("tick") != event.get("tick") - 1):
        return False
    payload = event.get("payload")
    if not isinstance(payload, dict):
        return False
    data = payload.get("data")
    if (not isinstance(data, dict) or type(data.get("agent")) is not int
            or data["agent"] < 0 or data["agent"] != event["seat"]
            or not isinstance(data.get("node"), str) or not data["node"]):
        return False
    cause = data.get("cause")
    if not isinstance(cause, dict) or cause.get("action") != "deposit" \
            or type(cause.get("target")) is not int \
            or type(cause.get("slot")) is not int \
            or cause["target"] < 0 or cause["slot"] < 0:
        return False
    command_payload = command.get("payload")
    if not isinstance(command_payload, dict):
        return False
    args = command_payload.get("args")
    return (isinstance(args, dict)
            and type(args.get("target")) is int
            and type(args.get("slot")) is int
            and args["target"] == cause["target"]
            and args["slot"] == cause["slot"]
            and ("agent_id" not in args or args["agent_id"] == data["agent"]))


def _jsonl(path):
    with Path(path).open() as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_number}: expected a JSON object")
            yield row


def _identity(rows, recording_header):
    def checked_seed(value):
        if value is not None and (type(value) is not int or not 0 <= value <= 2**64 - 1):
            raise ValueError("input seed must be a nonnegative integer")
        return value

    trace_header = next(
        (r for r in rows if r.get("record_type") == "episode_header"), None
    ) or next((r for r in rows if r.get("config") is not None
               or r.get("seed") is not None), {})
    config = trace_header.get("config")
    recorded_config = recording_header.get("config_name") if recording_header else None
    if config and recorded_config and Path(config).stem != Path(recorded_config).stem:
        raise ValueError("trace and recording config differ")
    seed = checked_seed(trace_header.get("seed"))
    recorded_seed = checked_seed(recording_header.get("seed")) if recording_header else None
    if seed is not None and recorded_seed is not None and seed != recorded_seed:
        raise ValueError("trace and recording seed differ")
    run_id = trace_header.get("run_id")
    recorded_run_id = recording_header.get("run_id") if recording_header else None
    if run_id and recorded_run_id and run_id != recorded_run_id:
        raise ValueError("trace and recording run_id differ")
    for row in rows:
        row_config = row.get("config")
        if config and row_config and Path(row_config).stem != Path(config).stem:
            raise ValueError("input rows contain mixed configs")
        row_seed = checked_seed(row.get("seed"))
        if seed is not None and row_seed is not None and row_seed != seed:
            raise ValueError("input rows contain mixed seeds")
    return {
        "config": Path(config or recorded_config).stem if (config or recorded_config) else None,
        "seed": seed if seed is not None else recorded_seed,
        "run_id": run_id or recorded_run_id or None,
    }


def normalize(*, trace=None, action_log=None, recording=None):
    """Return stable typed envelopes for one recorded timeline.

    A trace or scripted action log supplies decisions and commands. A
    spectator recording supplies simulator events. A command's causal link
    names its decision row. A research commitment links to a unique matching
    Deposit when its simulator-emitted marker and the recording agree.
    """
    if bool(trace) == bool(action_log):
        raise ValueError("supply exactly one of trace or action_log")
    rows = list(_jsonl(trace or action_log))
    source = "trace" if trace else "action_log"
    recording_rows = list(iter_records(Path(recording))) if recording else []
    headers = [r for r in recording_rows if r.get("kind") == "header"]
    if recording and not headers:
        raise ValueError("spectator recording has no header")
    if len({h.get("restore_seq", 0) for h in headers}) > 1:
        raise ValueError("recording crosses restore timelines")
    if headers and any(
        (h.get("config_name"), h.get("seed"), h.get("run_id")) !=
        (headers[0].get("config_name"), headers[0].get("seed"),
         headers[0].get("run_id"))
        for h in headers[1:]
    ):
        raise ValueError("recording headers contain mixed episode identities")
    identity = _identity(rows, headers[0] if headers else None)
    drafts = []

    def add(tick, seat, row_source, kind, event_type, payload, index, cause=None):
        draft = {
            "schema_version": SCHEMA_VERSION,
            "episode": identity,
            "tick": _tick(tick, f"{row_source} event tick"),
            "seat": _seat(seat),
            "source": row_source,
            "kind": kind,
            "type": event_type,
            "caused_by": None,
            "payload": payload,
            "source_index": index,
            "_cause": cause,
        }
        drafts.append(draft)
        return len(drafts) - 1

    for index, row in enumerate(rows):
        if row.get("record_type") not in (None, "step", "action"):
            continue
        name = row.get("action_name")
        if not isinstance(name, str) or name in CONTROL_ACTIONS:
            continue
        if source == "action_log" and not isinstance(row.get("step"), int):
            continue
        args = _args(row)
        seat = _seat(row.get("agent_id"))
        if seat is None:
            seat = _seat(args.get("agent_id"))
        decision_tick = row.get("decided_tick")
        if decision_tick is None:
            decision_tick = row.get("tick_before" if trace else "tick")
        decision_tick = _tick(decision_tick, "decision tick")
        decision = add(
            decision_tick, seat, source, "decision", name,
            {"step": row.get("step"), "args": args,
             "result": row.get("action_result"), "valid": row.get("action_valid"),
             "dispatched": row.get("dispatched")}, index,
        )
        dispatched = row.get("dispatched")
        if dispatched is None:
            dispatched = row.get("action_valid") is True or source == "action_log"
        if dispatched:
            land_tick = row.get("land_tick")
            if land_tick is None:
                land_tick = row.get("tick_before" if trace else "tick")
            _tick(land_tick, "command landing tick")
            if decision_tick > land_tick:
                raise ValueError("decision tick follows its command landing tick")
            if trace and row.get("tick_before") is not None \
                    and row["tick_before"] != land_tick:
                raise ValueError("command land_tick differs from tick_before")
            command_seat = _seat(args.get("agent_id")) if seat == -1 else seat
            add(
                land_tick, command_seat if command_seat is not None else seat,
                source, "command", name,
                {"args": args, "result": row.get("action_result"),
                 "tick_after": row.get("tick_after"), "step": row.get("step")},
                index, cause=decision,
            )

    last_frame_tick = -1
    for index, row in enumerate(recording_rows):
        if row.get("kind") != "frame":
            continue
        frame_tick = _tick(row.get("tick"), "spectator frame tick")
        if frame_tick <= last_frame_tick:
            raise ValueError("spectator frame ticks must increase")
        for event in row.get("events") or []:
            if not isinstance(event, dict):
                raise ValueError("spectator event must be an object")
            tick = _tick(event.get("tick"), "spectator event tick")
            if tick <= last_frame_tick or tick > frame_tick:
                raise ValueError("spectator event tick falls outside its frame interval")
            event_type = event.get("event_type")
            if not isinstance(event_type, str):
                effect = event.get("effect")
                if not isinstance(effect, str):
                    raise ValueError("spectator event has no event_type or effect")
                event_type = f"disaster:{effect}"
            data = event.get("data")
            seat = _seat(event.get("agent_id"))
            if seat is None and isinstance(data, dict):
                seat = _seat(data.get("agent_id"))
            if seat is None and event_type == "tech_committed" and isinstance(data, dict):
                seat = _seat(data.get("agent"))
            cause = None
            if event_type == "tech_committed":
                draft = {"kind": "sim_event", "type": event_type, "tick": tick,
                         "seat": seat, "payload": event}
                matches = [number for number, command in enumerate(drafts)
                           if _tech_commit_matches(draft, command)]
                if len(matches) == 1:
                    cause = matches[0]
            add(tick, seat, "spectator", "sim_event", event_type, event, index,
                cause=cause)
        last_frame_tick = frame_tick

    by_creation = list(drafts)
    drafts.sort(key=lambda event: (
        event["tick"], KIND_ORDER[event["kind"]],
        (event["seat"] if event["seat"] is not None else -2)
        if event["kind"] != "sim_event" else 0,
        event["source_index"],
    ))
    ids = {id(event): f"e{number:08d}" for number, event in enumerate(drafts, 1)}
    for event in drafts:
        event["event_id"] = ids[id(event)]
        cause = event.pop("_cause")
        if cause is not None:
            event["caused_by"] = ids[id(by_creation[cause])]
    return drafts


def write_events(path, events):
    with Path(path).open("w") as handle:
        for event in events:
            handle.write(json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n")


def _complete_episode_identity(identity):
    return (isinstance(identity, dict)
            and isinstance(identity.get("config"), str)
            and bool(identity["config"].strip())
            and type(identity.get("seed")) is int
            and 0 <= identity["seed"] <= 2**64 - 1)


def read_events(path):
    events = list(_jsonl(path))
    previous_tick = -1
    seen = {}
    identity = None
    for number, event in enumerate(events, 1):
        if (type(event.get("schema_version")) is not int
                or event["schema_version"] != SCHEMA_VERSION):
            raise ValueError(f"{path}: unsupported event schema")
        if event.get("event_id") != f"e{number:08d}":
            raise ValueError(f"{path}: event IDs are not in stable order")
        tick = _tick(event.get("tick"), "event tick")
        if tick < previous_tick:
            raise ValueError(f"{path}: event ticks are not sorted")
        if event.get("kind") not in KIND_ORDER or not isinstance(event.get("type"), str):
            raise ValueError(f"{path}: invalid event kind or type")
        if event.get("source") not in ("trace", "action_log", "spectator"):
            raise ValueError(f"{path}: invalid event source")
        if (event["kind"] == "sim_event") != (event["source"] == "spectator"):
            raise ValueError(f"{path}: simulator events require spectator source")
        if event.get("seat") is not None and _seat(event["seat"]) is None:
            raise ValueError(f"{path}: invalid seat")
        if not _complete_episode_identity(event.get("episode")):
            raise ValueError(f"{path}: incomplete or invalid episode identity")
        if identity is None:
            identity = event["episode"]
        elif event["episode"] != identity:
            raise ValueError(f"{path}: mixed episode identities")
        if not isinstance(event.get("payload"), dict):
            raise ValueError(f"{path}: event payload must be an object")
        cause = event.get("caused_by")
        if event["kind"] == "command":
            decision = seen.get(cause) if isinstance(cause, str) else None
            if (decision is None or decision["kind"] != "decision"
                    or decision["source"] != event["source"]
                    or decision.get("source_index") != event.get("source_index")):
                raise ValueError(f"{path}: command causal link must name its decision")
        elif event["kind"] == "sim_event" and cause is not None:
            command = seen.get(cause) if isinstance(cause, str) else None
            matching = [row for row in seen.values()
                        if _tech_commit_matches(event, row)]
            if command is None or len(matching) != 1 or matching[0] is not command:
                raise ValueError(f"{path}: simulator causal link does not match its Deposit")
        elif cause is not None:
            raise ValueError(f"{path}: unsupported causal link")
        previous_tick = tick
        seen[event["event_id"]] = event
    return events


def episode_identity_issue(left_identity, right_identity):
    """Return why two event streams cannot share a replay identity, if any."""
    if (not _complete_episode_identity(left_identity)
            or not _complete_episode_identity(right_identity)):
        return "episode_identity_incomplete"
    if (left_identity["config"] != right_identity["config"]
            or left_identity["seed"] != right_identity["seed"]):
        return "episode_identity_mismatch"
    return None


def compare(left, right):
    """Compare replay-significant fields and report the first divergence."""
    if not left or not right:
        return {"replay_aligned": False, "reason": "empty_event_log",
                "common_prefix": 0, "left_count": len(left),
                "right_count": len(right), "left": None, "right": None}
    left_identity = left[0].get("episode") or {}
    right_identity = right[0].get("episode") or {}
    issue = episode_identity_issue(left_identity, right_identity)
    if issue:
        return {"replay_aligned": False, "reason": issue,
                "common_prefix": 0, "left_count": len(left),
                "right_count": len(right), "left": left_identity,
                "right": right_identity}
    fields = ("tick", "seat", "source", "kind", "type", "caused_by", "payload")
    for index in range(max(len(left), len(right))):
        a = left[index] if index < len(left) else None
        b = right[index] if index < len(right) else None
        if a is None or b is None or any(a.get(key) != b.get(key) for key in fields):
            return {"replay_aligned": False, "common_prefix": index,
                    "left_count": len(left), "right_count": len(right),
                    "left": a, "right": b}
    return {"replay_aligned": True, "common_prefix": len(left),
            "left_count": len(left), "right_count": len(right),
            "left": None, "right": None}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="normalize an episode to typed JSONL")
    inputs = build.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--trace", type=Path)
    inputs.add_argument("--action-log", type=Path)
    build.add_argument("--recording", type=Path)
    build.add_argument("-o", "--output", type=Path, required=True)
    diff = commands.add_parser("diff", help="compare two normalized episodes")
    diff.add_argument("left", type=Path)
    diff.add_argument("right", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            events = normalize(trace=args.trace, action_log=args.action_log,
                               recording=args.recording)
            write_events(args.output, events)
            print(json.dumps({"events": len(events), "output": str(args.output)}))
            return 0
        result = compare(read_events(args.left), read_events(args.right))
        print(json.dumps(result, sort_keys=True))
        return 0 if result["replay_aligned"] else 1
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
