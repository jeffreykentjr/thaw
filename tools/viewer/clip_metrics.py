#!/usr/bin/env python3
"""Camera and framing numbers for a review clip, from its log.

Usage:
    clip_metrics.py CLIP.log [--json OUT.json] [--fps 30] [--actor 0]

The viewer's --clip writes one line per recorded frame:
    clip frame N tick T camera X Y Z s0 x y s1 x y ...
(the art camera's world position, and each scientist's screen position in
1920x1080 viewport pixels). From those lines this prints, for the motion
judge:

- camera speed in world units a second, with its 95th percentile and
  maximum, and the share of frames where it moves over 0.1 units a second;
- camera jerk (the change of acceleration, world units a second cubed),
  95th percentile and maximum, of the follow camera before the effect
  shake (the log's `rig`; older logs without it use the drawn camera),
  plus the drawn camera's jerk with shake: steady following is low, snaps and
  oscillation are high (logs before the camera was printed to 1e-4 units
  show rounding noise here);
- the followed actor's distance from the frame center (960,540) in pixels:
  mean, 95th percentile, maximum, and the share of frames it is off screen;
- the actor's own screen speed in pixels a frame (what a viewer sees move),
  95th percentile and maximum.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys

NUM = r"(-?[\d.NaN]+)"
LINE = re.compile(rf"clip frame (\d+) tick (-?[\d.]+) camera {NUM} {NUM} {NUM}(?: rig {NUM} {NUM} {NUM})?(.*)")
ACTOR = re.compile(r"s(\d+) (-?[\d.]+) (-?[\d.]+)")
WIDTH, HEIGHT = 1920, 1080


def pct(values: list[float], q: float) -> float:
    if not values:
        return float("nan")
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * (len(ordered) - 1) + 0.5))]


def r2(value: float) -> float:
    return round(value, 2)


def parse(path: str) -> list[dict]:
    frames = []
    for line in open(path, errors="replace"):
        m = LINE.search(line)
        if not m:
            continue
        actors = {int(k): (float(x), float(y)) for k, x, y in ACTOR.findall(m.group(9))}
        camera = tuple(float(m.group(i)) for i in (3, 4, 5))
        rig = tuple(float(m.group(i)) for i in (6, 7, 8)) if m.group(6) else camera
        frames.append(
            {
                "frame": int(m.group(1)),
                "tick": float(m.group(2)),
                "camera": camera,
                "rig": rig,
                "actors": actors,
            }
        )
    frames.sort(key=lambda f: f["frame"])
    return frames


def derivatives(points: list[tuple], dt: float) -> tuple[list[float], list[float]]:
    """Speed and jerk magnitudes of a sampled 3D path."""
    vel = [tuple((b[i] - a[i]) / dt for i in range(3)) for a, b in zip(points, points[1:])]
    acc = [tuple((b[i] - a[i]) / dt for i in range(3)) for a, b in zip(vel, vel[1:])]
    jerk = [tuple((b[i] - a[i]) / dt for i in range(3)) for a, b in zip(acc, acc[1:])]
    return [math.hypot(*v) for v in vel], [math.hypot(*j) for j in jerk]


def metrics(frames: list[dict], fps: float, actor: int) -> dict:
    dt = 1.0 / fps
    # The follow camera itself (before the effect shake), and as drawn.
    speed, jerk_mag = derivatives([f["rig"] for f in frames], dt)
    _, drawn_jerk = derivatives([f["camera"] for f in frames], dt)
    dist, off, missing, step = [], 0, 0, []
    prev = None
    for f in frames:
        p = f["actors"].get(actor)
        if p is None:
            missing += 1
            prev = None
            continue
        x, y = p
        if not (0 <= x <= WIDTH and 0 <= y <= HEIGHT):
            off += 1
        dist.append(math.hypot(x - WIDTH / 2, y - HEIGHT / 2))
        if prev is not None:
            step.append(math.hypot(x - prev[0], y - prev[1]))
        prev = p
    n = len(frames)
    return {
        "frames": n,
        "ticks": [frames[0]["tick"], frames[-1]["tick"]] if frames else None,
        "camera_speed": {
            "mean": r2(sum(speed) / len(speed)) if speed else None,
            "p95": r2(pct(speed, 0.95)),
            "max": r2(max(speed, default=float("nan"))),
            "moving_share": r2(sum(s > 0.1 for s in speed) / len(speed)) if speed else None,
        },
        "camera_jerk": {"p95": r2(pct(jerk_mag, 0.95)), "max": r2(max(jerk_mag, default=float("nan")))},
        "drawn_jerk_with_shake": {
            "p95": r2(pct(drawn_jerk, 0.95)),
            "max": r2(max(drawn_jerk, default=float("nan"))),
        },
        "actor": actor,
        "actor_center_distance_px": {
            "mean": r2(sum(dist) / len(dist)) if dist else None,
            "p95": r2(pct(dist, 0.95)),
            "max": r2(max(dist, default=float("nan"))),
        },
        "actor_off_screen_share": r2(off / n) if n else None,
        "actor_missing_share": r2(missing / n) if n else None,
        "actor_screen_step_px": {"p95": r2(pct(step, 0.95)), "max": r2(max(step, default=float("nan")))},
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("log")
    parser.add_argument("--json")
    parser.add_argument("--fps", type=float, default=30.0)
    parser.add_argument("--actor", type=int, default=0)
    args = parser.parse_args(argv)
    frames = parse(args.log)
    if len(frames) < 4:
        print(f"{args.log}: too few clip frame lines ({len(frames)})", file=sys.stderr)
        return 1
    m = metrics(frames, args.fps, args.actor)
    name = args.log.rsplit("/", 1)[-1].removesuffix(".log")
    cs, cj, cd, st = m["camera_speed"], m["camera_jerk"], m["actor_center_distance_px"], m["actor_screen_step_px"]
    print(
        f"{name}: {m['frames']} frames, ticks {m['ticks'][0]:.0f}-{m['ticks'][1]:.0f}; "
        f"camera speed mean {cs['mean']} p95 {cs['p95']} max {cs['max']} u/s "
        f"(moving {cs['moving_share']:.0%}), jerk p95 {cj['p95']} max {cj['max']} u/s3 "
        f"(with shake p95 {m['drawn_jerk_with_shake']['p95']}); "
        f"S{m['actor']} from center mean {cd['mean']} p95 {cd['p95']} max {cd['max']} px, "
        f"off screen {m['actor_off_screen_share']:.0%}, screen step p95 {st['p95']} max {st['max']} px/frame"
    )
    if args.json:
        with open(args.json, "w") as f:
            json.dump(m, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
