#!/usr/bin/env python3
"""Check sampled native camera paths against a visible static GLB.

Uses propagated scene-root transforms in native motion logs. Blender builds a
BVH from the supplied GLB's evaluated mesh geometry. Checks surface clearance
at each sample and triangle intersections along straight segments between
samples. It does not prove that a camera is outside a closed volume, test
unsampled curved motion, or check other assets, animated meshes, or terrain.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_path import find_blender


def vector(value, count: int, label: str) -> list[float]:
    if (not isinstance(value, list) or len(value) != count
            or any(isinstance(v, bool) or not isinstance(v, (int, float))
                   or not math.isfinite(v) for v in value)):
        raise ValueError(f"invalid {label}")
    return [float(v) for v in value]


def samples(log: Path, asset_path: str) -> list[dict]:
    """Refuse missing coverage or moving roots instead of reporting a pass."""
    result = []
    installed = None
    for line in log.read_text().splitlines():
        if not line.startswith("motion "):
            continue
        frame = json.loads(line[7:])
        if not isinstance(frame, dict):
            raise ValueError("motion frame must be an object")
        number = frame.get("frame")
        tick = frame.get("tick")
        if (isinstance(number, bool) or not isinstance(number, int)
                or number != len(result)):
            raise ValueError("motion frames must start at zero and be consecutive")
        if (isinstance(tick, bool) or not isinstance(tick, (int, float))
                or not math.isfinite(tick)
                or (result and tick <= result[-1]["tick"])):
            raise ValueError("motion ticks must increase")
        camera = frame.get("camera")
        if not isinstance(camera, dict):
            raise ValueError("motion frame lacks a camera object")
        camera = vector(camera.get("p"), 3, "camera position")
        roots = []
        assets = frame.get("world_assets")
        if not isinstance(assets, list):
            raise ValueError("motion log lacks propagated world assets")
        for asset in assets:
            if not isinstance(asset, dict):
                raise ValueError("visible asset must be an object")
            if asset.get("path") != asset_path:
                continue
            root = asset.get("root")
            if not isinstance(root, str) or not root:
                raise ValueError("visible asset lacks a root identity")
            transform = vector(asset.get("transform"), 16, "root transform")
            # Column-major affine transforms. Blender validates invertibility.
            if any(abs(transform[i]) > 1e-6 for i in (3, 7, 11)) or abs(transform[15] - 1) > 1e-6:
                raise ValueError("root transform must be affine")
            roots.append({"root": root, "transform": transform})
        if not roots:
            raise ValueError(f"requested visible asset missing at frame {number}")
        roots.sort(key=lambda root: root["root"])
        if len({root["root"] for root in roots}) != len(roots):
            raise ValueError("duplicate visible root")
        if installed is None:
            installed = roots
        elif roots != installed:
            raise ValueError("asset roots changed or moved; this check requires a static scene")
        result.append({"frame": number, "tick": tick, "camera": camera, "roots": roots})
    if len(result) < 2:
        raise ValueError("at least two motion frames are required")
    return result


def static_glb(path: Path) -> bytes:
    data = path.read_bytes()
    if (len(data) < 20 or data[:4] != b"glTF"
            or struct.unpack_from("<I", data, 4)[0] != 2
            or struct.unpack_from("<I", data, 8)[0] != len(data)
            or data[16:20] != b"JSON"):
        raise ValueError("asset must be a valid GLB 2 container")
    length = struct.unpack_from("<I", data, 12)[0]
    if 20 + length > len(data):
        raise ValueError("truncated GLB JSON")
    scene = json.loads(data[20:20 + length])
    if not isinstance(scene, dict):
        raise ValueError("GLB JSON must be an object")
    if scene.get("animations") or any("skin" in node for node in scene.get("nodes", [])):
        raise ValueError("animated or skinned GLBs are outside this static-mesh check")
    if not isinstance(scene.get("scenes"), list) or len(scene["scenes"]) != 1:
        raise ValueError("a single-scene GLB is required to match the imported Scene0")
    return data


def check_geometry(job: dict) -> None:
    """Executed inside Blender, with its actual glTF importer and BVH."""
    import bpy
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=job["asset"])
    if any(obj.type == "ARMATURE" for obj in bpy.context.scene.objects):
        raise ValueError("skinned assets are outside this static-mesh check")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    vertices, triangles = [], []
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        try:
            mesh.calc_loop_triangles()
            start = len(vertices)
            vertices.extend(evaluated.matrix_world @ v.co for v in mesh.vertices)
            triangles.extend(tuple(start + i for i in face.vertices) for face in mesh.loop_triangles)
        finally:
            evaluated.to_mesh_clear()
    if not triangles:
        raise ValueError("asset contains no triangles")
    # glTF/Bevy (x, y, z) becomes Blender (x, -z, y).
    basis = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    inverse = basis.inverted()
    trees = []
    for root in job["samples"][0]["roots"]:
        values = root["transform"]
        matrix = Matrix(tuple(tuple(values[c * 4 + r] for c in range(4)) for r in range(4)))
        if abs(matrix.determinant()) < 1e-12:
            raise ValueError("singular root transform")
        transform = basis @ matrix @ inverse
        points = [transform @ p for p in vertices]
        trees.append((root["root"], BVHTree.FromPolygons(points, triangles, all_triangles=True)))
    near, crossings = [], []
    minimum = float("inf")
    previous = None
    for sample in job["samples"]:
        point = basis @ Vector(sample["camera"])
        for root, tree in trees:
            hit = tree.find_nearest(point)
            if hit[0] is None:
                raise ValueError("BVH returned no nearest surface")
            distance = hit[3]
            minimum = min(minimum, distance)
            if distance < job["clearance"]:
                near.append({"frame": sample["frame"], "tick": sample["tick"],
                             "root": root, "distance": distance})
            if previous is not None:
                delta = point - previous
                length = delta.length
                if length > 1e-6:
                    hit = tree.ray_cast(previous, delta / length, length)
                    if hit[0] is not None:
                        crossings.append({"from_frame": sample["frame"] - 1,
                                          "to_frame": sample["frame"], "tick": sample["tick"],
                                          "root": root, "distance_along_segment": hit[3]})
        previous = point
    result = {"samples": len(job["samples"]), "triangles_per_root": len(triangles),
              "roots": len(trees), "minimum_sample_distance": minimum,
              "near_surface": near, "sampled_segment_crossings": crossings}
    Path(job["result"]).write_text(json.dumps(result, indent=2) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--asset", type=Path, required=True)
    parser.add_argument("--asset-path", required=True, help="exact path from world_assets in the motion log")
    parser.add_argument("--expected-frames", type=int, required=True, help="frame count requested by the capture")
    parser.add_argument("--clearance", type=float, default=0.5, help="world units; default matches the ego near plane")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not math.isfinite(args.clearance) or args.clearance < 0:
        parser.error("clearance must be finite and nonnegative")
    if args.expected_frames < 2:
        parser.error("expected frames must be at least two")
    try:
        if args.out.exists():
            raise ValueError("output already exists; choose a new report path")
        asset_bytes = static_glb(args.asset)
        if not args.asset_path.endswith("#Scene0"):
            raise ValueError("the asset path must select Scene0")
        data = samples(args.log, args.asset_path)
        if len(data) != args.expected_frames:
            raise ValueError(f"expected {args.expected_frames} frames, got {len(data)}")
        with tempfile.TemporaryDirectory(prefix="thaw-camera-surface-") as temporary:
            folder = Path(temporary)
            result = folder / "result.json"
            job = {"asset": str(args.asset.resolve()), "samples": data,
                   "clearance": args.clearance, "result": str(result)}
            path = folder / "job.json"
            path.write_text(json.dumps(job))
            run = subprocess.run([find_blender(), "-b", "--factory-startup", "--python",
                                  str(Path(__file__).resolve()), "--", "--job", str(path)],
                                 capture_output=True, text=True, timeout=180)
            if run.returncode or not result.is_file():
                raise ValueError(f"Blender check failed ({run.returncode}): {run.stdout[-2000:]} {run.stderr[-2000:]}")
            report = json.loads(result.read_text())
        report.update({"asset": str(args.asset.resolve()), "asset_path": args.asset_path,
                       "asset_sha256": hashlib.sha256(asset_bytes).hexdigest(),
                       "log": str(args.log.resolve()),
                       "log_sha256": hashlib.sha256(args.log.read_bytes()).hexdigest(),
                       "clearance": args.clearance,
                       "scope": "sampled points and straight segments against the supplied static GLB; not an inside-volume or full-scene proof"})
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n")
        failed = bool(report["near_surface"] or report["sampled_segment_crossings"])
        print(f"{report['samples']} samples: {len(report['near_surface'])} near surfaces, "
              f"{len(report['sampled_segment_crossings'])} sampled segment crossings")
        return int(failed)
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        print(f"camera surface check incomplete: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    if "--job" in sys.argv:
        check_geometry(json.loads(Path(sys.argv[sys.argv.index("--job") + 1]).read_text()))
    else:
        sys.exit(main())
