#!/usr/bin/env python3
"""Derive filtered per-seat views from a verified P6.1 replay timeline.

The replay dispatches only original commands at their recorded landing ticks.
At each requested post-tick state this module calls the runner's own
``build_seat_view`` over the sim's filtered observations and FogTracker
memory. Raw snapshots are used only to verify timeline hashes; they never
enter a seat message.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT, ROOT / "tools" / "baselines"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from tools.engine.witness import canonical_snapshot  # noqa: E402
from tools.seat import replay_session as replay  # noqa: E402
from tools.seat import replay_timeline as timeline  # noqa: E402

PROJECTION_SOURCES = (
    "tools/seat/replay_views.py",
    "tools/seat/replay_session.py",
    "tools/seat/replay_timeline.py",
    "tools/engine/witness.py",
    "tools/baselines/human_seat.py",
    "tools/baselines/seat_protocol.py",
    "tools/baselines/llm_agent.py",
    "tools/baselines/fog_memory.py",
    "openreward/observation.py",
    "openreward/server.py",
    "openreward/corruption_text.py",
    "openreward/sim_manager.py",
    "openreward/zmq_bridge.py",
)


def projection_source_hashes() -> dict[str, str]:
    """Pin the direct Python replay and seat-projection implementation files."""
    return {name: timeline.sha256_file(ROOT / name) for name in PROJECTION_SOURCES}


def _hello(env, header: dict, seat: int, trace_sha256: str) -> dict:
    from human_seat import build_seat_episode, seat_arm, teammate_name
    import seat_protocol as protocol

    original_seat = (header.get("human_seats") or {}).get(str(seat)) or {}
    arm = original_seat.get("arm")
    if arm is None:
        assigned = header.get("assigned_latency_ticks")
        rate = header.get("latency_replay_rate")
        arm = seat_arm(
            assigned_latency_ticks=assigned, latency_replay_rate=rate,
            pace_tps=0, queue_max=0, auto_wait=False,
            messaging=header.get("messaging") == "on",
            wake_on_message=False, wake_on_threat=False, fogged=bool(env.fogged),
            reminder_s=0, timeout_s=0, abandon_s=0,
        )
    own_obs = env.bridge.get_latest_observation(seat) or {}
    own_inventory = (own_obs.get("self_state") or {}).get("inventory")
    return {
        "type": "hello", "seq": 1, "protocol": protocol.SEAT_PROTOCOL_VERSION,
        "seat": seat,
        "session_id": original_seat.get("session_id") or f"p6-{trace_sha256[:12]}-{seat}",
        "arm": protocol.filter_allowed(protocol.ARM, arm),
        "episode": build_seat_episode(
            env.episode_info,
            own_perception_range=own_obs.get("own_perception_range"),
            own_inventory_slots=(len(own_inventory)
                                 if isinstance(own_inventory, list) else None),
        ),
        "teammates": [{"agent_id": other, "name": teammate_name(other, None, None), "kind": None}
                      for other in range(env._agent_count) if other != seat],
        "system_prompt": "", "tools": [],
    }


def check_source(session: replay.Session, source_report: dict,
                 binary: Path, requested: set[int]) -> dict[int, str]:
    """Require a passed P6.1 source timeline for these exact inputs."""
    source = source_report.get("source") or {}
    binary_record = source.get("sim_binary") or {}
    expected_binary = binary_record.get("sha256")
    if not expected_binary:
        raise replay.NotReplayable("P6.1 report lacks a pinned sim binary")
    timeline.check_eligible(session, binary, expected_binary)
    if source_report.get("schema_version") != 1 or not source_report.get("passed") \
            or not source_report.get("timeline_equal"):
        raise replay.NotReplayable("P6.1 source timeline did not pass")
    condition = session.header.get("condition_id") or session.header.get("config")
    if source_report.get("condition") != condition:
        raise replay.NotReplayable("P6.1 condition differs from source trace")
    artifacts = source.get("artifacts") or {}
    manifest_record = artifacts.get("manifest") or {}
    manifest_path = (Path(manifest_record["path"]) if manifest_record.get("path")
                     else timeline.source_manifest(session.trace))
    paths = {"trace": session.trace, "result": session.result_path,
             "metrics": session.metrics_path, "manifest": manifest_path}
    for name, path in paths.items():
        record = artifacts.get(name)
        if record is not None and (path is None or
                                   record.get("sha256") != timeline.sha256_file(path)):
            raise replay.NotReplayable(f"source {name} differs from P6.1 report")
    if "trace" not in artifacts:
        raise replay.NotReplayable("P6.1 report lacks source trace hash")
    archive_index = source.get("archive_index")
    if archive_index is not None:
        trace_record = (archive_index.get("artifacts") or {}).get("trace") or {}
        relative = trace_record.get("relative_path")
        index_record = archive_index.get("checksums") or {}
        if not relative or not index_record.get("path") or manifest_path is None:
            raise replay.NotReplayable("P6.1 archive index is incomplete")
        prefix = str(Path(relative).parent.parent)
        verified = timeline.verify_archive_index(
            session, manifest=manifest_path, checksums=Path(index_record["path"]),
            artifact_prefix=prefix, source_sim_sha256=expected_binary,
            runner_commit=source.get("runner_commit"))
        if verified != archive_index:
            raise replay.NotReplayable("P6.1 archive index differs from source")
    if source.get("config") != session.header.get("config") \
            or source.get("config_sha256") != replay._config_sha256(session.header["config"]) \
            or source.get("seed") != session.header.get("seed") \
            or source.get("tick_rate") != session.header.get("tick_rate") \
            or source.get("clock_mode") != session.header.get("clock_mode") \
            or session.header.get("tick_rate") is None:
        raise replay.NotReplayable("P6.1 config, seed, tick rate or clock differs from source")
    expected = {int(row["tick"]): row["canonical_sha256"]
                for row in source_report.get("timeline") or []}
    if len(expected) != len(source_report.get("timeline") or []):
        raise replay.NotReplayable("P6.1 timeline repeats a tick")
    if not requested or not requested <= expected.keys():
        raise replay.NotReplayable("requested capture tick is outside the P6.1 timeline")
    return expected


def derive(session: replay.Session, *, source_report: dict, sim_binary: Path,
           seat_ids: set[int], capture_ticks: set[int],
           source_snapshots: Path | None = None) -> dict:
    """Return a verified report and renderer-ready hello/view rows per seat."""
    from human_seat import build_seat_view
    from llm_agent import FogTracker

    binary = Path(sim_binary).resolve()
    expected = check_source(session, source_report, binary, capture_ticks)
    if not seat_ids or any(seat < 0 for seat in seat_ids):
        raise ValueError("at least one nonnegative seat id is required")
    trace_sha256 = timeline.sha256_file(session.trace)
    messages: dict[int, list[dict]] = {seat: [] for seat in sorted(seat_ids)}
    seen_ticks = []
    holder = {}
    terminal_transport_difference = False

    def on_ready(replayer):
        env = replayer.env
        if max(seat_ids) >= replayer.agent_count:
            raise ValueError("requested seat id exceeds source team size")
        messaging = session.header.get("messaging") == "on"
        tracker = FogTracker(env.episode_info, replayer.agent_count,
                             per_agent=True, fogged=env.fogged, messaging=messaging)
        tracker.attach(env.bridge)
        env.configure_fog_views(per_agent=True, tracker=tracker)
        holder["env"] = env
        holder["tracker"] = tracker
        for seat in messages:
            messages[seat].append(_hello(env, session.header, seat, trace_sha256))

    def on_tick(tick: int, snapshot: bytes):
        nonlocal terminal_transport_difference
        digest = hashlib.sha256(canonical_snapshot(snapshot)).hexdigest()
        if expected.get(tick) != digest:
            terminal = (source_report.get("replays") or [{}])[0].get("end") or {}
            source_row = next((row for row in source_report["timeline"]
                               if row["tick"] == tick), None)
            source_file = (source_snapshots / f"tick_{tick:08d}.msgpack"
                           if source_snapshots is not None else None)
            if (terminal.get("kind") != "terminal" or terminal.get("tick") != tick
                    or source_row is None or source_file is None
                    or hashlib.sha256(source_file.read_bytes()).hexdigest()
                    != source_row.get("raw_sha256")
                    or not timeline.terminal_republish_only(
                        source_file.read_bytes(), snapshot, tick)):
                raise replay.NotReplayable(f"seat replay differs from P6.1 at tick {tick}")
            terminal_transport_difference = True
        holder["tracker"].sync(tick)
        seen_ticks.append(tick)
        if tick not in capture_ticks:
            return
        env = holder["env"]
        for seat, rows in messages.items():
            obs = build_seat_view(
                env, seat,
                outcome_currency=bool(session.header.get("observation_outcome_currency")))
            if int(obs.get("tick", -1)) != tick:
                raise replay.NotReplayable(f"filtered seat {seat} view is not at tick {tick}")
            rows.append({"type": "view", "seq": len(rows) + 1,
                         "tick": tick, "obs": obs})

    replay_report = replay.replay_session(
        session, sim_binary=str(binary), on_ready=on_ready, on_tick=on_tick,
        log=lambda *args: None)
    if not replay_report["passed"] or seen_ticks != sorted(expected):
        raise replay.NotReplayable("seat replay failed or omitted P6.1 timeline ticks")
    if any({row["tick"] for row in rows if row["type"] == "view"} != capture_ticks
           for rows in messages.values()):
        raise replay.NotReplayable("seat replay omitted requested filtered views")
    return {"schema_version": 1, "status": "derived", "passed": True,
            "condition": source_report["condition"], "seed": session.header["seed"],
            "source_trace_sha256": trace_sha256,
            "source_sim_sha256": timeline.sha256_file(binary),
            "projection_sources_sha256": projection_source_hashes(),
            "capture_ticks": sorted(capture_ticks), "seat_ids": sorted(seat_ids),
            "timeline_ticks_verified": len(seen_ticks), "replay": replay_report,
            "terminal_transport_difference": terminal_transport_difference,
            "messages": messages}


def write_seat_files(messages: dict[int, list[dict]], out_dir: Path) -> dict[str, str]:
    """Emit filtered seat files and return hashes of the exact written bytes."""
    hashes = {}
    for seat, rows in sorted(messages.items()):
        name = f"seat_{seat}.jsonl"
        path = out_dir / name
        with path.open("w") as destination:
            for row in rows:
                destination.write(json.dumps(row, sort_keys=True) + "\n")
        hashes[name] = timeline.sha256_file(path)
    return hashes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--trace", required=True, type=Path)
    parser.add_argument("--result", type=Path)
    parser.add_argument("--metrics", type=Path)
    parser.add_argument("--source-report", required=True, type=Path)
    parser.add_argument("--source-snapshot-dir", type=Path)
    parser.add_argument("--sim-binary", required=True, type=Path)
    parser.add_argument("--seats", required=True, help="comma-separated scientist IDs")
    parser.add_argument("--ticks", required=True, help="comma-separated exact capture ticks")
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.out_dir.exists():
        parser.error(f"output directory already exists: {args.out_dir}")
    try:
        seats = {int(value) for value in args.seats.split(",")}
        ticks = {int(value) for value in args.ticks.split(",")}
        session = replay.load_session(args.trace, result=args.result, metrics=args.metrics)
        source = json.loads(args.source_report.read_text())
        result = derive(session, source_report=source, sim_binary=args.sim_binary,
                        seat_ids=seats, capture_ticks=ticks,
                        source_snapshots=args.source_snapshot_dir)
    except (OSError, ValueError, TypeError, KeyError, replay.NotReplayable) as exc:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "report.json").write_text(json.dumps({
            "schema_version": 1, "status": "blocked", "trace": str(args.trace),
            "reason": str(exc),
        }, indent=2, sort_keys=True) + "\n")
        print(f"NOT PROJECTABLE: {exc}", file=sys.stderr)
        return 2
    args.out_dir.mkdir(parents=True)
    result["seat_files_sha256"] = write_seat_files(result.pop("messages"), args.out_dir)
    result["source_report_sha256"] = timeline.sha256_file(args.source_report)
    (args.out_dir / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"PASS: {len(ticks)} ticks for {len(seats)} seats")
    return 0


if __name__ == "__main__":
    sys.exit(main())
