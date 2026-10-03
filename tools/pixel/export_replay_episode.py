#!/usr/bin/env python3
"""Export every sampled tick of one finished modern episode to LeRobot.

``--camera ego`` renders every seat from its scientist's eye, world only.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from tools.pixel.export_replay_window import export_ticks
from tools.pixel.lerobot_schema import integer_tick_rate
from tools.seat import offline_capture, replay_session


def complete_ticks(session: replay_session.Session, fps: int) -> list[int]:
    """Require a real terminal result and a capture cadence including both ends."""
    rate = integer_tick_rate(session.header.get("tick_rate"))
    if type(fps) is not int or fps < 1 or rate % fps:
        raise ValueError("FPS must divide the source's integer tick rate")
    final = replay_session.final_row(session)
    result = session.result or {}
    tick = final.get("tick_after") if isinstance(final, dict) else None
    if (not isinstance(final, dict) or final.get("action_name") != "terminal_state"
            or final.get("terminal") is not True or type(tick) is not int
            or tick < 1 or result.get("scheduler_stop") != "finished"
            or result.get("survival_ticks") != tick
            or not isinstance(result.get("outcome"), str)):
        raise ValueError("source must finish at an authoritative terminal tick")
    interval = rate // fps
    if (tick - 1) % interval:
        raise ValueError("FPS does not capture both tick 1 and the terminal tick")
    return list(range(1, tick + 1, interval))


def export_episode(*, trace: Path, result: Path, metrics: Path | None,
                   sim_binary: Path, source_sim_sha256: str,
                   viewer_binary: Path, fps: int, out_dir: Path,
                   source_runner_commit: str, capture_workers: int = 1,
                   camera: str = "follow") -> Path:
    """Reproduce, render and officially verify one complete source episode."""
    session = replay_session.load_session(trace, result=result, metrics=metrics)
    ticks = complete_ticks(session, fps)
    return export_ticks(
        trace=trace, result=result, metrics=metrics, sim_binary=sim_binary,
        source_sim_sha256=source_sim_sha256, viewer_binary=viewer_binary,
        ticks=ticks, fps=fps, out_dir=out_dir, bounded_window=False,
        source_runner_commit=source_runner_commit,
        capture_workers=capture_workers, camera=camera)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", required=True, type=Path)
    parser.add_argument("--result", required=True, type=Path)
    parser.add_argument("--metrics", type=Path)
    parser.add_argument("--sim-binary", required=True, type=Path)
    parser.add_argument("--source-sim-sha256", required=True)
    parser.add_argument("--source-runner-commit", required=True)
    parser.add_argument("--viewer-binary", required=True, type=Path)
    parser.add_argument("--fps", required=True, type=int)
    parser.add_argument("--capture-workers", type=int, default=1,
                        help="one renderer by default; two trade memory for speed")
    parser.add_argument("--camera", choices=sorted(offline_capture.CAMERA_MODES),
                        default="follow",
                        help="follow: isometric follow camera; ego: first person, "
                             "world only")
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        dataset = export_episode(
            trace=args.trace, result=args.result, metrics=args.metrics,
            sim_binary=args.sim_binary,
            source_sim_sha256=args.source_sim_sha256,
            viewer_binary=args.viewer_binary, fps=args.fps,
            out_dir=args.out_dir, source_runner_commit=args.source_runner_commit,
            capture_workers=args.capture_workers, camera=args.camera)
    except (OSError, ValueError, RuntimeError, replay_session.NotReplayable) as exc:
        parser.exit(2, f"P6 EPISODE BLOCKED: {exc}\n")
    print(f"WROTE verified complete episode to {dataset}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
