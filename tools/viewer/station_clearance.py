#!/usr/bin/env python3
"""Check a station GLB against where recorded scientists stand and walk.

    .venv/bin/python tools/viewer/station_clearance.py [thaw-viewer/assets/mesh/thaw_station.glb]
        [--radius 5] [--fixtures 'thaw-viewer/tests/art_fixtures/*.thawrec']

Replays cannot move, so the station has to leave room for the actors. This
reads every frame of the art fixtures, reproduces the displayed position of
each scientist near the camp (agents.rs: `visual_position` and
`apron_position`, including the hab clearance), and raycasts the GLB from
above at that point and on a ring of `--radius` viewer units around it. A
hit higher than one unit above the ground is a frame where a suit would sit
inside or on the station. It prints the count and the worst spots, and exits
nonzero when any frame hits. Keep the Python mirror of `apron_position` in
step with agents.rs.
"""

from __future__ import annotations

import collections
import glob
import json
import math
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_path import find_blender  # noqa: E402

BLENDER = find_blender()
APRON = [(-18.0, 18.0), (-45.0, 8.0), (-18.0, -18.0), (18.0, -18.0)]
HAB_CLEARANCE = 25.0
NEAR = 90.0


def apron_position(agent: int, x: float, y: float, cx: float, cy: float):
    d = math.hypot(x - cx, y - cy)
    blend = (1.0 - min(max((d - 12.0) / 42.0, 0.0), 1.0)) ** 2
    ox, oy = APRON[agent % 4]
    qx, qy = x + ox * blend, y + oy * blend
    r = math.hypot(qx - cx, qy - cy)
    if r < HAB_CLEARANCE:
        if r > 1e-6:
            dx, dy = (qx - cx) / r, (qy - cy) / r
        else:
            n = math.hypot(ox, oy)
            dx, dy = ox / n, oy / n
        return cx + dx * HAB_CLEARANCE, cy + dy * HAB_CLEARANCE
    return qx, qy


def frames(path: str):
    import msgpack

    data = Path(path).read_bytes()
    at = 0
    while at < len(data):
        n = struct.unpack_from("<I", data, at)[0]
        at += 4
        yield msgpack.unpackb(data[at:at + n], raw=False, strict_map_key=False)
        at += n


def actor_points(pattern: str) -> collections.Counter:
    """Displayed actor positions near the camp, relative to its center."""
    points = collections.Counter()
    for path in sorted(glob.glob(pattern)):
        cx = cy = 0.0
        for m in frames(path):
            if m["kind"] == "header":
                outpost = m["episode"]["outpost"]
                zone = next(z for z in m["episode"]["zones"] if z["zone_id"] == outpost["zone_id"])
                cx, cy = zone["position"]["x"], zone["position"]["y"]
                continue
            if m["kind"] != "frame":
                continue
            agents = m["agents"]
            for a in agents:
                x, y = a["position"]["x"], a["position"]["y"]
                if math.hypot(x - cx, y - cy) > NEAR:
                    continue
                together = [b["agent_id"] for b in agents
                            if math.hypot(b["position"]["x"] - x, b["position"]["y"] - y) < 2.0]
                if len(together) > 1:
                    spread = (together.index(a["agent_id"]) - (len(together) - 1) * 0.5) * 8.0
                    x += spread * math.sqrt(0.5)
                    y += spread * math.sqrt(0.5)
                px, py = apron_position(a["agent_id"], x, y, cx, cy)
                points[(round(px - cx), round(py - cy))] += 1
    return points


def _blender_main(job: dict) -> None:
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=job["glb"])
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hits = {}
    for key, _ in job["points"]:
        x, y = key
        # Map (x, y) is viewer (x, z); the glTF import puts viewer z on -Y.
        bx, by = x, -y
        for k in range(9):
            a = k * math.tau / 8
            dx, dy = (0.0, 0.0) if k == 0 else (math.cos(a) * job["radius"], math.sin(a) * job["radius"])
            ok, loc, _, _, obj, _ = bpy.context.scene.ray_cast(
                depsgraph, Vector((bx + dx, by + dy, 500.0)), Vector((0, 0, -1)))
            if ok and loc.z > 1.0:
                hits[f"{x},{y}"] = [obj.name, round(loc.z, 1)]
                break
    Path(job["out"]).write_text(json.dumps(hits))


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("glb", nargs="?", type=Path,
                        default=ROOT / "thaw-viewer/assets/mesh/thaw_station.glb")
    parser.add_argument("--radius", type=float, default=5.0)
    parser.add_argument("--fixtures", default=str(ROOT / "thaw-viewer/tests/art_fixtures/*.thawrec"))
    args = parser.parse_args()
    points = actor_points(args.fixtures)
    with tempfile.TemporaryDirectory() as tmp:
        job = {"glb": str(args.glb.resolve()), "radius": args.radius,
               "points": [[list(k), n] for k, n in points.items()], "out": f"{tmp}/hits.json"}
        subprocess.run([BLENDER, "-b", "--factory-startup", "--python", __file__, "--",
                        "--job", json.dumps(job)], check=True, capture_output=True)
        hits = json.loads(Path(job["out"]).read_text())
    total = sum(points.values())
    bad = collections.Counter({k: points[tuple(map(int, k.split(",")))] for k in hits})
    print(f"{sum(bad.values())} of {total} actor frames near the camp touch the station "
          f"(clearance {args.radius:g} units)")
    for key, n in bad.most_common(12):
        print(f"  map {key}: {n} frames, {hits[key][0]} at height {hits[key][1]}")
    return 1 if bad else 0


if __name__ == "__main__":
    if "--job" in sys.argv:
        _blender_main(json.loads(sys.argv[sys.argv.index("--job") + 1]))
    else:
        sys.exit(main())
