#!/usr/bin/env python3
"""Add a bounded quadruped skin and Idle, Walk, and Feed clips offline.

This starts from a single identity mesh node facing positive Z. Existing
geometry, atlas, normals, materials, and UV accessors are retained. Creators
adjust a normalized profile, then inspect the result in the actual game.
"""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimize_glb_png import pack_glb, unpack_glb


def unit(vector):
    length = np.linalg.norm(vector)
    if length < 1e-9:
        raise ValueError("rig contains a zero-length segment")
    return vector / length


def rotation_between(a, b):
    a, b = unit(a), unit(b)
    dot = float(np.clip(a @ b, -1, 1))
    if dot < -.999999:
        axis = unit(np.cross(a, [1, 0, 0]) if abs(a[0]) < .9 else np.cross(a, [0, 1, 0]))
        return np.r_[axis, 0.]
    q = np.r_[np.cross(a, b), 1 + dot]
    return q / np.linalg.norm(q)


def multiply(a, b):
    return np.r_[a[3] * b[:3] + b[3] * a[:3] + np.cross(a[:3], b[:3]),
                 a[3] * b[3] - a[:3] @ b[:3]]


def rotate(q, vector):
    return multiply(multiply(q, np.r_[vector, 0.]), np.r_[-q[:3], q[3]])[:3]


def two_bone(hip, knee, foot, target):
    upper, lower = knee - hip, foot - knee
    a, b = np.linalg.norm(upper), np.linalg.norm(lower)
    toward = target - hip
    distance = np.clip(np.linalg.norm(toward), abs(a - b) + 1e-5, a + b - 1e-5)
    direction = unit(toward)
    reachable = hip + direction * distance
    along = (a * a - b * b + distance * distance) / (2 * distance)
    # Keep the authored knee's side of the bend plane.
    bend = upper - direction * (upper @ direction)
    if np.linalg.norm(bend) < 1e-6:
        bend = np.cross(direction, [1, 0, 0])
    middle = hip + direction * along + unit(bend) * np.sqrt(max(0., a * a - along * along))
    q_upper = rotation_between(upper, middle - hip)
    q_lower = rotation_between(lower, rotate(np.r_[-q_upper[:3], q_upper[3]], reachable - middle))
    q_foot = np.r_[-multiply(q_upper, q_lower)[:3], multiply(q_upper, q_lower)[3]]
    return q_upper, q_lower, q_foot


def validate_profile(profile):
    def number(name, lower, upper):
        value = profile.get(name)
        if not isinstance(value, (int, float)) or not np.isfinite(value) or not lower < value <= upper:
            raise ValueError(f"{name} is outside the authoring range")
    number("cycle_seconds", 0, 10)
    number("stride_fraction", 0, .3)
    feed_pitch = np.asarray(profile.get("feed_pitch", [.50, .63]), dtype=float)
    if (feed_pitch.shape != (2,) or not np.isfinite(feed_pitch).all()
            or not 0 <= feed_pitch[0] < feed_pitch[1] <= .9):
        raise ValueError("feed_pitch must contain a bounded low and high angle")
    for name in ("leg_top", "leg_side", "head_start", "tail_end"):
        number(name, 0, 1)
    if profile["tail_end"] >= profile["head_start"]:
        raise ValueError("head and tail regions must not overlap")
    for name, shape in (("head", (3,)), ("tail", (3,)), ("front", (3, 3)), ("rear", (3, 3))):
        coords = np.asarray(profile.get(name), dtype=float)
        if coords.shape != shape or not np.isfinite(coords).all() or np.any(coords < 0) or np.any(coords > 1):
            raise ValueError(f"{name} must contain normalized finite coordinates")
        if shape == (3, 3) and not coords[0, 1] > coords[1, 1] > coords[2, 1]:
            raise ValueError(f"{name} hip, knee, and foot must descend")


def rig(data, profile):
    validate_profile(profile)
    original, old_binary = unpack_glb(data)
    doc, binary = copy.deepcopy(original), bytearray(old_binary)
    nodes = doc.get("nodes", [])
    if len(nodes) != 1 or nodes[0].get("mesh") != 0 or any(
        key in nodes[0] for key in ("matrix", "translation", "rotation", "scale", "skin", "children")
    ) or len(doc.get("meshes", [])) != 1 or doc.get("skins") or doc.get("animations"):
        raise ValueError("prepare one static identity mesh node before rigging")
    buffers = doc.get("buffers", [])
    if len(buffers) != 1 or buffers[0].get("uri"):
        raise ValueError("use one embedded GLB buffer")

    def read(index):
        accessor = doc["accessors"][index]
        view = doc["bufferViews"][accessor["bufferView"]]
        if accessor.get("sparse") or accessor["componentType"] != 5126 or accessor["type"] != "VEC3":
            raise ValueError("positions must be dense floating-point VEC3 accessors")
        start = accessor.get("byteOffset", 0)
        stride = view.get("byteStride", 12)
        count = accessor["count"]
        if count <= 0 or stride < 12 or start < 0 or start + (count - 1) * stride + 12 > view["byteLength"]:
            raise ValueError("position accessor exceeds its buffer view")
        offset = view.get("byteOffset", 0) + start
        result = np.ndarray((count, 3), '<f4', buffer=old_binary, offset=offset,
                            strides=(stride, 4)).copy()
        if not np.isfinite(result).all():
            raise ValueError("positions must be finite")
        return result

    def append(values, kind, component=5126, target=None, bounds=False):
        values = np.ascontiguousarray(values, dtype='<f4' if component == 5126 else '<u2')
        binary.extend(b'\0' * (-len(binary) % 4))
        view = {"buffer": 0, "byteOffset": len(binary), "byteLength": values.nbytes}
        if target:
            view["target"] = target
        binary.extend(values.tobytes())
        view_index = len(doc["bufferViews"])
        doc["bufferViews"].append(view)
        accessor = {"bufferView": view_index, "componentType": component, "count": len(values), "type": kind}
        if bounds:
            accessor.update(min=[float(values.min())], max=[float(values.max())])
        doc["accessors"].append(accessor)
        return len(doc["accessors"]) - 1

    primitives = doc["meshes"][0]["primitives"]
    if not primitives or any(p.get("targets") or p.get("extensions") or p.get("mode", 4) != 4
                             or "JOINTS_0" in p.get("attributes", {}) for p in primitives):
        raise ValueError("use unskinned triangle primitives without morph targets or compression")
    points = [read(p["attributes"]["POSITION"]) for p in primitives]
    all_points = np.concatenate(points)
    low, high = all_points.min(axis=0), all_points.max(axis=0)
    size = high - low
    if np.any(size <= 1e-6):
        raise ValueError("the mesh needs positive width, height, and length")

    def position(coords):
        # X is a fraction of half-width; Y of height; Z of the length span.
        return np.array([(low[0] + high[0]) / 2 + coords[0] * size[0] / 2, low[1] + coords[1] * size[1], low[2] + coords[2] * size[2]])

    names, rests, parents = ["Body", "Head", "Tail"], [np.zeros(3), position(profile["head"]), position(profile["tail"])], [None, 0, 0]
    legs = []
    for side, label in [(-1, "L"), (1, "R")]:
        for section, part in [("front", "F"), ("rear", "R")]:
            base = len(names)
            leg = profile[section]
            h, k, f = [position([side * p[0], p[1], p[2]]) for p in leg]
            legs.append((base, h, k, f, 0. if (side == -1) == (part == "F") else .5))
            names.extend([f"Upper{part}{label}", f"Lower{part}{label}", f"Foot{part}{label}"])
            rests.extend([h, k, f]); parents.extend([0, base, base + 1])
    joint_nodes = []
    for name, rest, parent in zip(names, rests, parents):
        index = len(nodes)
        node = {"name": name, "translation": (rest if parent is None else rest - rests[parent]).tolist()}
        nodes.append(node); joint_nodes.append(index)
        if parent is not None:
            nodes[joint_nodes[parent]].setdefault("children", []).append(index)
    doc["scenes"][doc.get("scene", 0)]["nodes"].append(joint_nodes[0])
    inverse = np.repeat(np.eye(4)[None], len(rests), axis=0)
    inverse[:, :3, 3] = -np.array(rests)
    doc["skins"] = [{"name": "Authored quadruped", "joints": joint_nodes, "skeleton": joint_nodes[0],
                     "inverseBindMatrices": append(inverse.transpose(0, 2, 1).reshape(-1, 16), "MAT4")}]
    nodes[0]["skin"] = 0
    for primitive, coords in zip(primitives, points):
        weights = np.zeros((len(coords), len(rests)))
        weights[:, 0] = 1.
        normalized_y = (coords[:, 1] - low[1]) / size[1]
        for i, point in enumerate(coords):
            if normalized_y[i] < profile["leg_top"] and abs(point[0] - (low[0] + high[0]) / 2) > size[0] * profile["leg_side"] / 2:
                base, h, k, f, _ = min(legs, key=lambda leg: np.linalg.norm(point[[0, 2]] - leg[1][[0, 2]]))
                lower = np.clip((h[1] - point[1]) / (h[1] - k[1]), 0, 1)
                hoof_start = f[1] + (k[1] - f[1]) * .65
                hoof = np.clip((hoof_start - point[1]) / max(hoof_start - f[1], 1e-6), 0, 1)
                body = np.clip((normalized_y[i] - profile["leg_top"] + .12) / .12, 0, 1)
                weights[i] = 0; weights[i, 0] = body
                weights[i, base:base + 3] = np.array([1 - lower, lower * (1 - hoof), lower * hoof]) * (1 - body)
            elif point[2] > low[2] + profile["head_start"] * size[2]:
                amount = np.clip((point[2] - low[2] - profile["head_start"] * size[2]) / (.1 * size[2]), 0, 1)
                weights[i, 0], weights[i, 1] = 1 - amount, amount
            elif point[2] < low[2] + profile["tail_end"] * size[2]:
                amount = np.clip((low[2] + profile["tail_end"] * size[2] - point[2]) / (.08 * size[2]), 0, 1)
                weights[i, 0], weights[i, 2] = 1 - amount, amount
        joints = np.argsort(weights, axis=1)[:, -4:]
        selected = np.take_along_axis(weights, joints, axis=1)
        selected /= selected.sum(axis=1, keepdims=True)
        primitive["attributes"]["JOINTS_0"] = append(joints, "VEC4", 5123, 34962)
        primitive["attributes"]["WEIGHTS_0"] = append(selected, "VEC4", target=34962)

    duration = profile["cycle_seconds"]
    times = np.linspace(0., duration, 61)
    time_index = append(times, "SCALAR", bounds=True)
    doc["animations"] = []
    for name in ("Idle", "Walk", "Feed"):
        channels, samplers = [], []
        rotations = np.zeros((len(rests), len(times), 4)); rotations[:, :, 3] = 1.
        for frame, time in enumerate(times):
            phase = time / duration
            if name == "Feed":
                low_pitch, high_pitch = profile.get("feed_pitch", [.50, .63])
                pitch = low_pitch + (high_pitch - low_pitch) * (.5 + .5 * np.sin(phase * 2 * np.pi))
            else:
                pitch = .02 * np.sin(phase * 2 * np.pi)
            rotations[1, frame] = [np.sin(pitch / 2), 0, 0, np.cos(pitch / 2)]
            tail = .10 * np.sin(phase * 2 * np.pi)
            rotations[2, frame] = [0, np.sin(tail / 2), 0, np.cos(tail / 2)]
            if name == "Walk":
                for base, h, k, f, offset in legs:
                    step = (phase + offset) % 1
                    target = f.copy()
                    stride = profile["stride_fraction"] * size[2]
                    if step < .6:
                        target[2] += stride * (.5 - step / .6)
                    else:
                        swing = (step - .6) / .4
                        smooth = swing * swing * (3 - 2 * swing)
                        target[2] += stride * (-.5 + smooth)
                        target[1] += size[1] * .10 * np.sin(swing * np.pi)
                    rotations[base:base + 3, frame] = two_bone(h, k, f, target)
        for joint in range(1, len(rests)):
            samplers.append({"input": time_index, "output": append(rotations[joint], "VEC4"), "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": joint_nodes[joint], "path": "rotation"}})
        doc["animations"].append({"name": name, "samplers": samplers, "channels": channels})
    mesh_extras = doc["meshes"][0].setdefault("extras", {})
    if not isinstance(mesh_extras, dict):
        raise ValueError("mesh extras must be an object to retain author metadata")
    # This measured stride and model forward axis drive playback in the viewer.
    mesh_extras["thaw_motion"] = {"walk_stride": float(profile["stride_fraction"] * size[2] / .6),
                                  "forward": "+Z"}
    doc["buffers"][0]["byteLength"] = len(binary)
    return pack_glb(doc, bytes(binary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--profile", type=Path, required=True)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("write a separate staged asset before accepting it")
    output = rig(args.source.read_bytes(), json.loads(args.profile.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(output)
    print(f"Wrote {args.output}: existing surface retained, 15 joints and three clips.")


if __name__ == "__main__":
    main()
