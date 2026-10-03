#!/usr/bin/env python3
"""Render and verify one P6 null-pair frame from a source-identical tail.

The source seat view is valid only when the fork has no commands through the
selected tick and both restored branches match the passed replay timeline at
every tick in that interval. Other continuations need pair-specific filtered
views and are refused here. ``--camera`` picks the capture camera (``follow``
or ``ego``, see ``offline_capture``); both branches render with it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.engine.witness import canonical_snapshot
from tools.seat import offline_capture, replay_session, replay_views


class NullFrameError(ValueError):
    """The inputs cannot support a source-bound rendered null pair."""


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise NullFrameError(reason)


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _read(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    value = json.loads(raw)
    _require(isinstance(value, dict), f"report must be an object: {path}")
    return value, _sha(raw)


def check_inputs(*, pair_report: Path, source_report: Path, view_report: Path,
                 trace: Path, seat_messages: Path, seat: int, tick: int) -> dict:
    """Fail before rendering unless both null states share a filtered source view."""
    pair, pair_hash = _read(pair_report)
    source, source_hash = _read(source_report)
    views, view_hash = _read(view_report)
    lineage = pair.get("lineage") or {}
    source_lineage = lineage.get("source_replay") or {}
    _require(type(pair.get("schema_version")) is int
             and pair["schema_version"] == 1 and pair.get("passed") is True
             and pair.get("null_equal_raw_bytes") is True,
             "null pair did not pass the raw-byte gate")
    _require(type(source.get("schema_version")) is int
             and source["schema_version"] == 1
             and source.get("passed") is True and source.get("timeline_equal") is True
             and source.get("raw_snapshot_hashes_equal") is True
             and source.get("missing_capture_ticks") == [],
             "source replay did not pass the P6.1 timeline gate")
    _require(source_lineage.get("kind") == "verified_start_snapshot"
             and source_lineage.get("report_sha256") == source_hash
             and lineage.get("source") == source.get("source"),
             "pair is not bound to this passed source replay")
    branch_tick = lineage.get("branch_tick")
    _require(type(branch_tick) is int and type(tick) is int
             and type(seat) is int and seat >= 0 and tick > branch_tick,
             "capture tick must follow the branch tick")
    empty_schedule_hash = _sha(json.dumps([], sort_keys=True).encode())
    _require(lineage.get("schedule_sha256") == empty_schedule_hash,
             "source continuation differs: null schedule is not empty")
    trace_hash = _sha(trace.read_bytes())
    source_trace = ((source.get("source") or {}).get("artifacts") or {}).get("trace") or {}
    _require(source_trace.get("sha256") == trace_hash,
             "source trace differs from passed replay")
    session = replay_session.load_session(trace)
    _require(not any(branch_tick <= command.tick <= tick for command in session.commands),
             "source continuation differs: a command lands in the fork interval")
    _require(type(views.get("schema_version")) is int
             and views["schema_version"] == 1 and views.get("passed") is True
             and views.get("source_report_sha256") == source_hash
             and views.get("source_trace_sha256") == trace_hash
             and views.get("source_sim_sha256") ==
             (source.get("source") or {}).get("sim_binary", {}).get("sha256")
             and views.get("projection_sources_sha256") ==
             replay_views.projection_source_hashes()
             and seat in views.get("seat_ids", [])
             and tick in views.get("capture_ticks", [])
             and views.get("seat_files_sha256", {}).get(seat_messages.name) ==
             _sha(seat_messages.read_bytes()),
             "filtered seat file is not bound to this source replay")
    _, selected = offline_capture.seat_prefix(seat_messages, seat=seat, tick=tick)
    _require(selected["obs"]["agent"]["id"] == seat,
             "selected view belongs to another seat")
    expected_rows = source.get("timeline") or []
    _require(isinstance(expected_rows, list)
             and all(isinstance(row, dict) for row in expected_rows),
             "source timeline is malformed")
    expected = {row.get("tick"): row for row in expected_rows}
    _require(len(expected) == len(expected_rows), "source timeline repeats a tick")
    start = expected.get(branch_tick) or {}
    _require(source_lineage.get("branch_tick") == branch_tick
             and source_lineage.get("condition") == source.get("condition")
             and source_lineage.get("branch_raw_sha256") ==
             lineage.get("branch_snapshot_sha256") == start.get("raw_sha256")
             and source_lineage.get("branch_canonical_sha256") ==
             start.get("canonical_sha256")
             and source.get("seed") == lineage.get("seed")
             and views.get("condition") == source.get("condition")
             and views.get("seed") == source.get("seed"),
             "pair branch or seat view differs from source replay")
    retained = pair.get("retained_null_snapshots") or {}
    retained_ticks = retained.get("capture_ticks")
    _require(isinstance(retained_ticks, list)
             and all(type(value) is int for value in retained_ticks)
             and retained_ticks == sorted(set(retained_ticks))
             and tick in retained_ticks,
             "null pair did not retain this capture tick")
    null = pair.get("null") or {}
    paths = {}
    for branch, rows_key in (("control", "control"), ("null_repeat", "repeat")):
        rows = null.get(rows_key)
        _require(isinstance(rows, list), f"{branch} timeline is missing")
        through = [row for row in rows if isinstance(row, dict)
                   and type(row.get("tick")) is int
                   and branch_tick <= row["tick"] <= tick]
        _require([row["tick"] for row in through] == list(range(branch_tick, tick + 1)),
                 f"{branch} timeline has a gap")
        for row in through:
            _require(row["tick"] in expected and
                     row.get("canonical_sha256") == expected[row["tick"]].get(
                         "canonical_sha256"),
                     "source continuation differs: branch state hash changed")
        claim = (retained.get(branch) or {}).get(str(tick)) or {}
        path = Path(claim.get("path", ""))
        _require(path.is_file(), f"{branch} retained snapshot is missing")
        raw = path.read_bytes()
        _require(claim.get("raw_sha256") == _sha(raw) == through[-1].get("raw_sha256")
                 and claim.get("canonical_sha256") == _sha(canonical_snapshot(raw))
                 == through[-1].get("canonical_sha256"),
                 f"{branch} retained snapshot differs from pair timeline")
        paths[branch] = path
    _require(paths["control"].read_bytes() == paths["null_repeat"].read_bytes(),
             "retained null snapshots are not byte-identical")
    control_rows = null["control"]
    repeat_rows = null["repeat"]
    _require(len(control_rows) == len(repeat_rows)
             and all(a.get("tick") == b.get("tick") and
                     a.get("raw_sha256") == b.get("raw_sha256")
                     for a, b in zip(control_rows, repeat_rows)),
             "null pair timelines are not byte-identical")
    return {"pair_report_sha256": pair_hash, "source_report_sha256": source_hash,
            "view_report_sha256": view_hash, "source_trace_sha256": trace_hash,
            "seat_messages_sha256": _sha(seat_messages.read_bytes()),
            "pair_id": lineage.get("pair_id"), "branch_tick": branch_tick,
            "tick": tick, "seat": seat, "snapshots": paths}


def render(*, pair_report: Path, source_report: Path, view_report: Path,
           trace: Path, seat_messages: Path, viewer_binary: Path, seat: int,
           tick: int, size: tuple[int, int], out_dir: Path,
           camera: str = "follow") -> dict:
    """Render the same filtered seat prefix from two verified restored worlds."""
    try:
        camera_fields = offline_capture.camera_record(camera)
    except ValueError as exc:
        raise NullFrameError(str(exc)) from exc
    inputs = check_inputs(pair_report=pair_report, source_report=source_report,
                          view_report=view_report, trace=trace,
                          seat_messages=seat_messages, seat=seat, tick=tick)
    if out_dir.exists():
        raise NullFrameError("output directory already exists")
    out_dir.mkdir(parents=True)
    captures = {}
    for branch in ("control", "null_repeat"):
        captures[branch] = offline_capture.capture(
            seat_messages=seat_messages, world_snapshot=inputs["snapshots"][branch],
            viewer_binary=viewer_binary, seat=seat, tick=tick, size=size,
            out_dir=out_dir / branch, camera=camera)
    checked_again = check_inputs(pair_report=pair_report, source_report=source_report,
                                 view_report=view_report, trace=trace,
                                 seat_messages=seat_messages, seat=seat, tick=tick)
    _require(checked_again == inputs
             and all(capture["seat_messages_sha256"] == inputs["seat_messages_sha256"]
                     for capture in captures.values())
             and captures["control"]["seat_prefix_sha256"] ==
             captures["null_repeat"]["seat_prefix_sha256"],
             "source or filtered seat input changed during capture")
    _require(all(capture["camera"] == camera_fields["camera"]
                 and capture["projection"] == camera_fields["projection"]
                 for capture in captures.values()),
             "a branch rendered with another camera")
    pixels_equal = (captures["control"]["frame"]["pixel_sha256"] ==
                    captures["null_repeat"]["frame"]["pixel_sha256"])
    report = {key: value for key, value in inputs.items() if key != "snapshots"}
    report.update({"schema_version": 1, "status": "passed" if pixels_equal else "failed",
                   "passed": pixels_equal, "pixels_equal": pixels_equal,
                   "viewer_binary_sha256": _sha(viewer_binary.read_bytes()),
                   **camera_fields,
                   "captures": {branch: {
                       "report_sha256": _sha((out_dir / branch / "report.json").read_bytes()),
                       "world": capture["world"], "frame": capture["frame"],
                       "seat_prefix_sha256": capture["seat_prefix_sha256"],
                       "truth_overlays": capture["truth_overlays"],
                       "camera": capture["camera"]}
                       for branch, capture in captures.items()}})
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("pair-report", "source-report", "view-report", "trace",
                 "seat-messages", "viewer-binary", "out-dir"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    parser.add_argument("--seat", required=True, type=int)
    parser.add_argument("--tick", required=True, type=int)
    parser.add_argument("--size", default="640x480")
    parser.add_argument("--camera", choices=sorted(offline_capture.CAMERA_MODES),
                        default="follow")
    args = parser.parse_args(argv)
    try:
        size = tuple(int(value) for value in args.size.split("x"))
        if len(size) != 2:
            raise NullFrameError("size must be WxH")
        report = render(pair_report=args.pair_report, source_report=args.source_report,
                        view_report=args.view_report, trace=args.trace,
                        seat_messages=args.seat_messages, viewer_binary=args.viewer_binary,
                        seat=args.seat, tick=args.tick, size=size, out_dir=args.out_dir,
                        camera=args.camera)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        print(f"NULL FRAME BLOCKED: {exc}", file=sys.stderr)
        return 2
    print(f"{'PASS' if report['passed'] else 'FAIL'}: null pair seat {args.seat} tick {args.tick}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
