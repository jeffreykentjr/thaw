#!/usr/bin/env python3
"""Export a bounded nonterminal replay window through the P6 seat-safe pipeline.

``--camera ego`` renders every seat from its scientist's eye, world only; the
default ``follow`` keeps the isometric follow camera. One dataset holds one
camera.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.pixel import assemble_lerobot
from tools.pixel.lerobot_schema import integer_tick_rate
from tools.seat import offline_capture, replay_session, replay_timeline, replay_views

MAX_FRAMES = assemble_lerobot.MAX_BOUNDED_WINDOW_FRAMES
SIZE = (640, 480)


def export_window(*, trace: Path, result: Path | None, metrics: Path | None,
                  sim_binary: Path, source_sim_sha256: str,
                  viewer_binary: Path, start_tick: int, frame_count: int, fps: int,
                  out_dir: Path, source_manifest: Path | None = None,
                  source_checksums: Path | None = None,
                  source_artifact_prefix: str | None = None,
                  capture_workers: int = 1, camera: str = "follow") -> Path:
    """Recheck the complete source, then render and publish a bounded clip."""
    session = replay_session.load_session(trace, result=result, metrics=metrics)
    tick_rate = integer_tick_rate(session.header.get("tick_rate"))
    seat_count = session.header.get("agent_count")
    if type(fps) is not int or fps < 1 or tick_rate % fps:
        raise ValueError("FPS must divide the source's integer tick rate")
    if type(seat_count) is not int or seat_count < 1:
        raise ValueError("source has no fixed scientist team size")
    if (type(start_tick) is not int or start_tick < 1
            or type(frame_count) is not int or not 3 <= frame_count <= MAX_FRAMES):
        raise ValueError(f"window needs 3 to {MAX_FRAMES} post-tick frames")
    interval = tick_rate // fps
    ticks = [start_tick + index * interval for index in range(frame_count)]
    return export_ticks(
        trace=trace, result=result, metrics=metrics, sim_binary=sim_binary,
        source_sim_sha256=source_sim_sha256, viewer_binary=viewer_binary,
        ticks=ticks, fps=fps, out_dir=out_dir, bounded_window=True,
        capture_workers=capture_workers, camera=camera,
        source_manifest=source_manifest, source_checksums=source_checksums,
        source_artifact_prefix=source_artifact_prefix)


def export_ticks(*, trace: Path, result: Path | None, metrics: Path | None,
                 sim_binary: Path, source_sim_sha256: str,
                 viewer_binary: Path, ticks: list[int], fps: int,
                 out_dir: Path, bounded_window: bool,
                 capture_workers: int = 1,
                 source_manifest: Path | None = None,
                 source_checksums: Path | None = None,
                 source_artifact_prefix: str | None = None,
                 source_runner_commit: str | None = None,
                 camera: str = "follow") -> Path:
    """Run the shared replay, seat projection, renderer and writer pipeline."""
    offline_capture.camera_record(camera)
    session = replay_session.load_session(trace, result=result, metrics=metrics)
    tick_rate = integer_tick_rate(session.header.get("tick_rate"))
    seat_count = session.header.get("agent_count")
    if (type(fps) is not int or fps < 1
            or tick_rate % fps or type(seat_count) is not int
            or seat_count < 1 or not ticks or ticks[0] < 1
            or any(right - left != tick_rate // fps
                   for left, right in zip(ticks, ticks[1:]))):
        raise ValueError("capture schedule, rate or team size is invalid")
    if not viewer_binary.is_file():
        raise ValueError("viewer binary is missing")
    if type(capture_workers) is not int or capture_workers not in (1, 2):
        raise ValueError("capture workers must be 1 or 2")
    if out_dir.exists():
        raise FileExistsError(out_dir)
    interval = tick_rate // fps
    out_dir.mkdir(parents=True)
    replay_dir = out_dir / "replay"
    replay_args = [str(trace), "--sim-binary", str(sim_binary),
                   "--source-sim-sha256", source_sim_sha256,
                   "--capture-ticks", ",".join(map(str, ticks)),
                   "--out-dir", str(replay_dir)]
    if source_runner_commit is not None:
        replay_args.extend(("--source-runner-commit", source_runner_commit))
    if not bounded_window:
        replay_args.append("--allow-terminal-republish")
    for option, value in (("--result", result), ("--metrics", metrics),
                          ("--source-manifest", source_manifest),
                          ("--source-checksums", source_checksums),
                          ("--source-artifact-prefix", source_artifact_prefix)):
        if value is not None:
            replay_args.extend((option, str(value)))
    if replay_timeline.main(replay_args) != 0:
        raise RuntimeError("source replay failed; see replay/report.json")

    views_dir = out_dir / "views"
    view_args = ["--trace", str(trace), "--source-report",
                 str(replay_dir / "report.json"), "--sim-binary", str(sim_binary),
                 "--source-snapshot-dir", str(replay_dir / "snapshots"),
                 "--seats", ",".join(map(str, range(seat_count))),
                 "--ticks", ",".join(map(str, ticks)), "--out-dir", str(views_dir)]
    for option, value in (("--result", result), ("--metrics", metrics)):
        if value is not None:
            view_args.extend((option, str(value)))
    if replay_views.main(view_args) != 0:
        raise RuntimeError("filtered replay failed; see views/report.json")

    capture_reports = {}
    for seat in range(seat_count):
        capture_dir = out_dir / "captures" / f"seat_{seat}"
        capture = offline_capture.capture_series(
            seat_messages=views_dir / f"seat_{seat}.jsonl",
            snapshot_dir=replay_dir / "snapshots",
            viewer_binary=viewer_binary, seat=seat, ticks=ticks,
            interval=interval, size=SIZE, out_dir=capture_dir,
            workers=capture_workers, camera=camera)
        if not capture["passed"]:
            raise RuntimeError(f"seat {seat} capture failed")
        capture_reports[seat] = capture_dir / "report.json"

    assemble_args = ["--trace", str(trace), "--source-report",
                     str(replay_dir / "report.json"), "--view-report",
                     str(views_dir / "report.json"), "--snapshot-dir",
                     str(replay_dir / "snapshots"), "--fps", str(fps),
                     "--out-dir", str(out_dir / "dataset")]
    if bounded_window:
        assemble_args.append("--bounded-window")
    for seat in range(seat_count):
        assemble_args.extend(("--view-file", f"{seat}={views_dir / f'seat_{seat}.jsonl'}",
                              "--capture-report", f"{seat}={capture_reports[seat]}"))
    if assemble_lerobot.main(assemble_args) != 0:
        raise RuntimeError("episode assembly failed")
    return out_dir / "dataset"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", required=True, type=Path)
    parser.add_argument("--result", type=Path)
    parser.add_argument("--metrics", type=Path)
    parser.add_argument("--sim-binary", required=True, type=Path)
    parser.add_argument("--source-sim-sha256", required=True)
    parser.add_argument("--source-manifest", type=Path)
    parser.add_argument("--source-checksums", type=Path)
    parser.add_argument("--source-artifact-prefix")
    parser.add_argument("--viewer-binary", required=True, type=Path)
    parser.add_argument("--start-tick", required=True, type=int)
    parser.add_argument("--frames", required=True, type=int)
    parser.add_argument("--fps", required=True, type=int)
    parser.add_argument("--capture-workers", type=int, default=1,
                        help="one renderer by default; two trade memory for speed")
    parser.add_argument("--camera", choices=sorted(offline_capture.CAMERA_MODES),
                        default="follow",
                        help="follow: isometric follow camera; ego: first person, "
                             "world only")
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    try:
        dataset = export_window(
            trace=args.trace, result=args.result, metrics=args.metrics,
            sim_binary=args.sim_binary, source_sim_sha256=args.source_sim_sha256,
            viewer_binary=args.viewer_binary, start_tick=args.start_tick,
            frame_count=args.frames, fps=args.fps, out_dir=args.out_dir,
            capture_workers=args.capture_workers, camera=args.camera,
            source_manifest=args.source_manifest,
            source_checksums=args.source_checksums,
            source_artifact_prefix=args.source_artifact_prefix)
    except (OSError, ValueError, RuntimeError, replay_session.NotReplayable) as exc:
        parser.exit(2, f"P6 WINDOW BLOCKED: {exc}\n")
    print(f"WROTE verified replay window to {dataset}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
