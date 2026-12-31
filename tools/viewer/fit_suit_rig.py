#!/usr/bin/env python3
"""Seat the crew suits on their skeleton and weight them by where they are.

    .venv/bin/python tools/viewer/fit_suit_rig.py IN.glb OUT.glb

The generated suit has longer arms than the CC0 Astronaut skeleton it hangs
on, and its first weights were sampled from that skeleton's own chubby body.
The elbow bent at the shoulder patch, the wrist halfway along the forearm and
the first finger bone carried the whole hand, so a clip that closed the hand
folded it into the sleeve; the pack followed the shoulders and the armpits
stretched into sheets. This is the last step of a suit's build, after
`paint_suits.py` and `pressure_helmet.py`, which expect the arms-out bind pose.

It takes the generated shape back from the pose the first weights were made at
(the first frame of `Idle_Neutral`), puts the arm joints at the suit's own
shoulders, elbows, wrists and knuckles, and gives every vertex weights that
depend only on its place on the body, so two edges that meet stay together.
Clips keep their rotations. The arms bind hanging, as generated, instead of
out along X. Vertex counts, charts, materials and images stay as they are.
"""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimize_glb_png import pack_glb, unpack_glb  # noqa: E402

TYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
MARK = "thaw_suit_fit"
BODY = "Material_0"

# The suit's own right arm in the generated pose, meters, Y up, facing +Z.
# The left arm mirrors it.
SHOULDER = np.array([-0.212, 1.405, 0.012])
ELBOW = np.array([-0.307, 1.175, 0.022])
WRIST = np.array([-0.437, 0.972, 0.098])
KNUCKLE = np.array([-0.482, 0.905, 0.128])
FINGERS = np.array([-0.480, 0.845, 0.146])
FINGERTIP = np.array([-0.458, 0.785, 0.146])
THUMB = np.array([-0.412, 0.925, 0.135])
THUMB_MID = np.array([-0.405, 0.885, 0.142])
THUMB_TIP = np.array([-0.407, 0.850, 0.148])
# The skeleton's upper arm hangs 20 degrees further out than the suit's. The
# suit's arm takes this share of that, which carries it clear of the belt.
UPPER_TURN = 0.5
# The surveyor's lamp sat against the ear of the helmet. Its head moves out and
# back by this much, and its neck leans with it from the same foot.
LAMP = ("S0 survey head", "S0 dark sensor face", "S0 sensor lip", "survey optics")
LAMP_NECK = "S0 survey neck"
LAMP_SHIFT = np.array([-0.085, 0.0, -0.035])
# The generated pack stood as high as the helmet's ears, so a head that looked up
# from a lean went into it. Everything above PACK_KEEP is lowered to PACK_TOP, and
# the front is hollowed to the helmet leaning back as far as any clip takes it.
PACK_KEEP, PACK_WAS, PACK_TOP = 1.30, 1.732, 1.560
HELMET_BACK, HELMET_ROOM = np.array([0.0, 1.650, -0.045]), 0.206
FINGER_NAMES = ("Index", "Middle", "Ring", "Pinky")
# The line in the front view between the torso and the right arm: height, x.
ARMPIT = 1.274
SIDE = np.array([[0.70, -0.330], [0.90, -0.335], [1.03, -0.292], [1.12, -0.250],
                 [1.20, -0.2085], [ARMPIT, -0.187], [1.50, -0.205], [2.00, -0.205]])


def read(document, binary, index):
    accessor = document["accessors"][index]
    view = document["bufferViews"][accessor["bufferView"]]
    kind = np.dtype(TYPES[accessor["componentType"]])
    width = WIDTH[accessor["type"]] * kind.itemsize
    start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    stride = view.get("byteStride") or width
    raw = np.frombuffer(binary, np.uint8, stride * (accessor["count"] - 1) + width, start)
    rows = np.lib.stride_tricks.as_strided(raw, (accessor["count"], width), (stride, 1))
    out = np.frombuffer(rows.tobytes(), kind).reshape(accessor["count"], -1)
    if accessor.get("normalized"):
        return out.astype(np.float64) / np.iinfo(kind).max
    return out.astype(np.float64) if kind.kind == "f" else out


def rotation(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def arc(a, b, share=1.0):
    """The smallest rotation that turns direction `a` toward `b`, `share` of the way."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    b = a + (b - a) * share
    b = b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def smooth(value, low, high):
    """0 at `low` to 1 at `high`, level at both ends; `low` may be the larger."""
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


class Rig:
    """A suit's nodes, their rest transforms and its clips."""

    def __init__(self, document, binary):
        self.document, self.binary = document, binary
        nodes = document["nodes"]
        self.parent = [-1] * len(nodes)
        for index, node in enumerate(nodes):
            for child in node.get("children", []):
                self.parent[child] = index
        self.at = {node.get("name"): i for i, node in enumerate(nodes)}
        self.joints = document["skins"][0]["joints"]
        self.names = [nodes[i]["name"] for i in self.joints]
        self.slot = {name: k for k, name in enumerate(self.names)}
        self.rest = [{"translation": np.array(n.get("translation", [0, 0, 0]), float),
                      "rotation": np.array(n.get("rotation", [0, 0, 0, 1]), float),
                      "scale": np.array(n.get("scale", [1, 1, 1]), float)} for n in nodes]

    def world(self, local):
        done = {}

        def of(i):
            if i < 0:
                return np.eye(4)
            if i not in done:
                m = np.eye(4)
                m[:3, :3] = rotation(local[i]["rotation"]) * local[i]["scale"]
                m[:3, 3] = local[i]["translation"]
                done[i] = of(self.parent[i]) @ m
            return done[i]

        return [of(i) for i in range(len(local))]

    def first_frame(self, clip):
        """Local transforms at the first key of the clip whose name ends in `clip`."""
        found, = (a for a in self.document["animations"] if a["name"].endswith(clip))
        local = [dict(node) for node in self.rest]
        for channel in found["channels"]:
            sampler = found["samplers"][channel["sampler"]]
            value = read(self.document, self.binary, sampler["output"])[0]
            local[channel["target"]["node"]][channel["target"]["path"]] = value
        return local


def mirror(point, side):
    return point if side == "R" else point * [-1, 1, 1]


def along(p, a, b):
    """How far each point is along the segment from `a` to `b`: 0 to 1 between them."""
    d = b - a
    return (p - a) @ d / (d @ d)


def on_pack(p):
    """1 on the pack, 0 on the back, and between them on what joins the two."""
    x, y, z = p.T
    return (smooth(z, -0.060, -0.100) * smooth(y, 1.02, 1.10)
            * smooth(np.abs(x), 0.30, 0.24))


def clear_helmet(p):
    """Lower the pack's top and hollow its front so the helmet can lean back."""
    held = on_pack(p)[:, None]
    low = p.copy()
    over = np.maximum(p[:, 1] - PACK_KEEP, 0)
    low[:, 1] -= over * (PACK_WAS - PACK_TOP) / (PACK_WAS - PACK_KEEP)
    away = low - HELMET_BACK
    far = np.linalg.norm(away, axis=1, keepdims=True)
    low = HELMET_BACK + away * np.maximum(far, HELMET_ROOM) / np.maximum(far, 1e-9)
    return p + (low - p) * held


def weights(p, slot):
    """Joint weights of body points `p` in the generated pose, by place alone."""
    w = np.zeros((len(p), len(slot)))
    x, y, z = p.T
    # Down the trunk: each joint takes over from the one below across it.
    trunk = {}
    left = np.ones(len(p))
    for name, middle, half in (("Chest", 1.24, 0.07), ("Torso", 1.10, 0.05),
                               ("Abdomen", 0.985, 0.045)):
        share = smooth(y, middle - half, middle + half)
        trunk[name] = left * share
        left = left * (1 - share)
    trunk["Hips"] = left
    # The hidden inner helmet turns with the pressure helmet. The collar
    # under it stays with the chest, and the pack is one rigid box on it. What
    # joins the pack to the back and to the inner helmet gives between them.
    pack = (z < -0.10) & (y > 1.08) & (np.abs(x) < 0.26)
    held = on_pack(p)
    head = np.where(pack, 0, smooth(y, 1.50, 1.56) * smooth(np.abs(x), 0.235, 0.215))
    head = np.where(z < -0.06, head * smooth(y, 1.56, 1.64), head)
    head = head * smooth(z, -0.100, -0.020)
    for name in trunk:
        trunk[name] = (trunk[name] * (1 - held) + (name == "Chest") * held) * (1 - head)
    # Legs: they start under the belt. A pouch on the belt stays with it, and
    # the seat and crotch hold to the pelvis so the thighs do not part there.
    pouch = (y > 0.925) & (np.abs(x) > 0.165)
    leg = np.where(pouch, 0, smooth(y, 0.985, 0.845))
    leg = leg * (1 - smooth(np.abs(x), 0.100, 0.0) * smooth(y, 0.76, 0.84))
    on_arm = np.zeros(len(p))
    for side, out in (("R", -1), ("L", 1)):
        far = out * x
        line = -np.interp(y, SIDE[:, 0], SIDE[:, 1])
        # Above the armpit the sleeve runs into the yoke; below it, it is loose.
        width = np.interp(y, [1.17, 1.22, ARMPIT, 1.38], [0.001, 0.018, 0.036, 0.060])
        arm = smooth(far - line, -width, width)
        arm = np.where(pack | (y < 0.72), 0, arm * smooth(y, 1.60, 1.53))
        on_arm += arm
        points = {n: mirror(v, side) for n, v in (
            ("shoulder", SHOULDER), ("elbow", ELBOW), ("wrist", WRIST), ("knuckle", KNUCKLE),
            ("fingers", FINGERS), ("tip", FINGERTIP), ("thumb", THUMB),
            ("thumb_mid", THUMB_MID), ("thumb_tip", THUMB_TIP))}
        # The elbow bends across the plane that halves the two arm bones.
        axis = points["wrist"] - points["elbow"]
        upper = points["elbow"] - points["shoulder"]
        across = axis / np.linalg.norm(axis) + upper / np.linalg.norm(upper)
        across /= np.linalg.norm(across)
        fore = smooth((p - points["elbow"]) @ across, -0.060, 0.060)
        reach = points["knuckle"] - points["elbow"]
        reach = reach / np.linalg.norm(reach)
        hand = smooth((p - points["wrist"]) @ reach, -0.020, 0.024)
        w[:, slot[f"UpperArm.{side}"]] += arm * (1 - fore)
        w[:, slot[f"LowerArm.{side}"]] += arm * fore * (1 - hand)
        palm = arm * fore * hand
        # The glove's four fingers are one shell, so one finger's chain bends them.
        gap = np.interp(y, [0.84, 0.94], [0.432, 0.424])
        is_thumb = (far < gap) & (y < 0.952)
        first = smooth(along(p, points["wrist"], points["knuckle"]), 0.80, 1.20)
        second = smooth(along(p, points["knuckle"], points["fingers"]), 0.75, 1.25)
        third = smooth(along(p, points["fingers"], points["tip"]), 0.35, 0.85)
        base = smooth(along(p, points["thumb"], points["thumb_mid"]), -0.55, 0.35)
        bend = smooth(along(p, points["thumb"], points["thumb_mid"]), 0.7, 1.3)
        chain = ((f"Middle1.{side}", first * (1 - second)),
                 (f"Middle2.{side}", first * second * (1 - third)),
                 (f"Middle3.{side}", first * second * third))
        w[:, slot[f"Wrist.{side}"]] += palm * np.where(is_thumb, 1 - base, 1 - first)
        for name, share in chain:
            w[:, slot[name]] += palm * np.where(is_thumb, 0, share)
        w[:, slot[f"Thumb1.{side}"]] += palm * np.where(is_thumb, base * (1 - bend), 0)
        w[:, slot[f"Thumb2.{side}"]] += palm * np.where(is_thumb, base * bend, 0)
    body = np.clip(1 - on_arm, 0, 1)
    for name, share in trunk.items():
        w[:, slot[name]] += body * share * (1 - leg)
    w[:, slot["Head"]] += body * np.where(pack, 0, head)
    for side, out in (("R", -1), ("L", 1)):
        mine = body * leg * (out * x > 0)
        shin = smooth(y, 0.605, 0.475)
        foot = smooth(y, 0.195, 0.125)
        w[:, slot[f"UpperLeg.{side}"]] += mine * (1 - shin)
        w[:, slot[f"LowerLeg.{side}"]] += mine * shin * (1 - foot)
        w[:, slot[f"Foot.{side}"]] += mine * shin * foot
    keep = np.argsort(-w, axis=1, kind="stable")[:, :4]
    amount = np.take_along_axis(w, keep, 1)
    return keep, amount / amount.sum(1, keepdims=True)


def blended(matrices, joints, amounts):
    return np.einsum("vk,vkij->vij", amounts, matrices[joints])


def applied(matrices, points):
    return np.einsum("vij,vj->vi", matrices[:, :3, :3], points) + matrices[:, :3, 3]


def normals(p, faces, crease=0.45):
    """Vertex normals averaged over the faces that meet there within the crease."""
    n = np.cross(p[faces[:, 1]] - p[faces[:, 0]], p[faces[:, 2]] - p[faces[:, 0]])
    area = np.linalg.norm(n, axis=1, keepdims=True)
    unit = n / np.maximum(area, 1e-20)
    own = np.zeros_like(p)
    for k in range(3):
        np.add.at(own, faces[:, k], n)
    own /= np.maximum(np.linalg.norm(own, axis=1, keepdims=True), 1e-20)
    _, place = np.unique(np.round(p / 5e-4).astype(np.int64), axis=0, return_inverse=True)
    place = place.reshape(-1)
    by_place = np.argsort(place, kind="stable")
    start = np.searchsorted(place[by_place], np.arange(place.max() + 2))
    corner_face = np.repeat(np.arange(len(faces)), 3)
    at = place[faces.reshape(-1)]
    out = own.copy()
    total = np.zeros_like(p)
    longest = int(np.max(np.diff(start)))
    for k in range(longest):
        has = start[at] + k < start[at + 1]
        vertex = by_place[(start[at] + k)[has]]
        face = corner_face[has]
        near = np.einsum("ij,ij->i", own[vertex], unit[face]) > crease
        np.add.at(total, vertex[near], n[face[near]])
    size = np.linalg.norm(total, axis=1)
    out[size > 1e-20] = total[size > 1e-20] / size[size > 1e-20, None]
    return out


def close_cracks(p, faces, reach=0.004):
    """Bring together the open edges that face each other across a hairline."""
    _, place = np.unique(np.round(p / 1e-5).astype(np.int64), axis=0, return_inverse=True)
    place = place.reshape(-1)
    at = np.zeros((place.max() + 1, 3))
    at[place] = p
    edges = np.sort(np.concatenate([place[faces][:, e] for e in ([0, 1], [1, 2], [2, 0])]), 1)
    edges = edges[edges[:, 0] != edges[:, 1]]
    edge, uses = np.unique(edges, axis=0, return_counts=True)
    open_edge = edge[uses == 1]
    rim = np.unique(open_edge)
    joined = {tuple(e) for e in edge.tolist()}
    cell = {}
    for v in rim.tolist():
        cell.setdefault(tuple((at[v] // reach).astype(int)), []).append(v)
    best = {}
    for v in rim.tolist():
        base = (at[v] // reach).astype(int)
        choice = (reach, -1)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for u in cell.get((base[0] + dx, base[1] + dy, base[2] + dz), ()):
                        if u != v and (min(u, v), max(u, v)) not in joined:
                            d = float(np.linalg.norm(at[u] - at[v]))
                            choice = min(choice, (d, u))
        best[v] = choice[1]
    moved = at.copy()
    for v, u in best.items():
        if u >= 0 and best.get(u) == v:
            moved[v] = (at[v] + at[u]) / 2
    return moved[place]


def append(document, binary, values, like):
    """Store `values` as a new accessor shaped like accessor `like`; its index."""
    binary.extend(b"\0" * (-len(binary) % 4))
    data = values.tobytes()
    view = {"buffer": 0, "byteOffset": len(binary), "byteLength": len(data)}
    source = document["bufferViews"][document["accessors"][like]["bufferView"]]
    if "target" in source:
        view["target"] = source["target"]
    document["bufferViews"].append(view)
    binary.extend(data)
    accessor = {k: v for k, v in document["accessors"][like].items()
                if k in ("type", "count", "name")}
    kind = next(k for k, v in TYPES.items() if np.dtype(v) == values.dtype)
    accessor.update(bufferView=len(document["bufferViews"]) - 1, componentType=kind)
    if "min" in document["accessors"][like]:
        accessor.update(min=values.min(0).tolist(), max=values.max(0).tolist())
    document["accessors"].append(accessor)
    return len(document["accessors"]) - 1


def compact(document, binary):
    """Drop the accessors and views nothing uses any more."""
    refs = []

    def note(holder, key):
        refs.append((holder, key))

    for mesh in document["meshes"]:
        for primitive in mesh["primitives"]:
            for key in primitive["attributes"]:
                note(primitive["attributes"], key)
            note(primitive, "indices")
    for skin in document["skins"]:
        note(skin, "inverseBindMatrices")
    for clip in document["animations"]:
        for sampler in clip["samplers"]:
            note(sampler, "input")
            note(sampler, "output")
    order = sorted({holder[key] for holder, key in refs})
    renamed = {old: new for new, old in enumerate(order)}
    for holder, key in refs:
        holder[key] = renamed[holder[key]]
    document["accessors"] = [document["accessors"][i] for i in order]
    views = [(a, "bufferView") for a in document["accessors"]]
    views += [(i, "bufferView") for i in document.get("images", []) if "bufferView" in i]
    order = sorted({holder[key] for holder, key in views})
    renamed = {old: new for new, old in enumerate(order)}
    out, kept = bytearray(), []
    for old in order:
        view = dict(document["bufferViews"][old])
        out.extend(b"\0" * (-len(out) % 4))
        start = view.get("byteOffset", 0)
        view["byteOffset"] = len(out)
        out.extend(binary[start:start + view["byteLength"]])
        kept.append(view)
    for holder, key in views:
        holder[key] = renamed[holder[key]]
    document["bufferViews"] = kept
    document["buffers"] = [{"byteLength": len(out)}]
    return document, bytes(out)


def fit(data: bytes) -> bytes:
    document, original = unpack_glb(data)
    if document.get("asset", {}).get("extras", {}).get(MARK):
        raise ValueError("this suit is already fitted; start from the painted one")
    document = copy.deepcopy(document)
    rig = Rig(document, original)
    old_bind = read(document, original, document["skins"][0]["inverseBindMatrices"])
    old_bind = old_bind.reshape(-1, 4, 4).transpose(0, 2, 1)
    rest = rig.world(rig.rest)
    posed = rig.world(rig.first_frame("Idle_Neutral"))
    chest = rig.at["Chest"]
    to_rest = rest[chest] @ np.linalg.inv(posed[chest])

    # Where each arm joint goes in the generated pose. A bone keeps the turn
    # it had there, corrected so that it lies along the suit's own arm.
    seated = {}
    for side in "RL":
        s = {n: mirror(v, side) for n, v in (
            ("s", SHOULDER), ("e", ELBOW), ("w", WRIST), ("k", KNUCKLE), ("f", FINGERS),
            ("t", THUMB), ("m", THUMB_MID), ("tip", FINGERTIP), ("u", THUMB_TIP))}

        def was(name):
            return posed[rig.at[f"{name}.{side}"]]

        upper = arc(was("LowerArm")[:3, 3] - was("UpperArm")[:3, 3], s["e"] - s["s"],
                    UPPER_TURN)
        fore = arc(was("Wrist")[:3, 3] - was("LowerArm")[:3, 3], s["w"] - s["e"])
        places = {"UpperArm": (upper, s["s"]), "LowerArm": (fore, s["e"]), "Wrist": (fore, s["w"])}
        for finger in FINGER_NAMES:
            places.update({f"{finger}1": (fore, s["k"]), f"{finger}2": (fore, s["f"]),
                           f"{finger}3": (fore, (s["f"] + s["tip"]) / 2),
                           f"{finger}4": (fore, s["tip"])})
        places.update({"Thumb1": (fore, s["t"]), "Thumb2": (fore, s["m"]),
                       "Thumb3": (fore, s["u"])})
        for name, (turn, place) in places.items():
            m = was(name).copy()
            m[:3, :3] = turn @ m[:3, :3]
            m[:3, 3] = place
            seated[rig.at[f"{name}.{side}"]] = m

    # Each arm joint's offset from its parent is new; its rotation is not.
    moved = {}
    for i, m in seated.items():
        above = rig.parent[i]
        parent = seated.get(above, posed[above])
        moved[i] = (np.linalg.inv(parent) @ m)[:3, 3]
    drawn = [seated.get(i, posed[i]) for i in range(len(posed))]
    bind = np.array([to_rest @ seated[i] if i in seated else rest[i] for i in rig.joints])
    new_bind = np.linalg.inv(bind)

    binary = bytearray(original)
    before = np.array([posed[i] for i in rig.joints]) @ old_bind
    after = np.array([drawn[i] for i in rig.joints]) @ new_bind
    arms = {rig.joints.index(i) for i in seated}
    part = {n["mesh"]: n.get("name") for n in document["nodes"] if "mesh" in n}
    for index, mesh in enumerate(document["meshes"]):
        for primitive in mesh["primitives"]:
            fields = primitive["attributes"]
            if part[index] in (*LAMP, LAMP_NECK):
                p = read(document, original, fields["POSITION"])
                low, high = p[:, 1].min(), p[:, 1].max()
                share = (p[:, 1:2] - low) / (high - low) if part[index] == LAMP_NECK else 1.0
                p = (p + LAMP_SHIFT * share).astype("<f4")
                fields["POSITION"] = append(document, binary, p, fields["POSITION"])
                continue
            joints = read(document, original, fields["JOINTS_0"]).astype(int)
            amounts = read(document, original, fields["WEIGHTS_0"])
            p = read(document, original, fields["POSITION"])
            n = read(document, original, fields["NORMAL"])
            body = document["materials"][primitive["material"]].get("name") == BODY
            if not body and not (set(np.unique(joints[amounts > 0])) & arms):
                continue
            p = applied(blended(before, joints, amounts), p)
            if body:
                faces = read(document, original, primitive["indices"]).reshape(-1, 3).astype(int)
                p = close_cracks(p, faces)
                joints, amounts = weights(p, rig.slot)
                p = clear_helmet(p)
                n = normals(p, faces)
                for key, values in (("JOINTS_0", joints), ("WEIGHTS_0", amounts)):
                    kind = np.dtype(TYPES[document["accessors"][fields[key]]["componentType"]])
                    fields[key] = append(document, binary, values.astype(
                        kind if key == "JOINTS_0" else "<f4"), fields[key])
            else:
                turn = blended(before, joints, amounts)[:, :3, :3]
                n = np.einsum("vij,vj->vi", np.linalg.inv(turn).transpose(0, 2, 1), n)
            back = np.linalg.inv(blended(after, joints, amounts))
            p = applied(back, p)
            n = np.einsum("vij,vj->vi", np.linalg.inv(back[:, :3, :3]).transpose(0, 2, 1), n)
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            fields["POSITION"] = append(document, binary, p.astype("<f4"), fields["POSITION"])
            fields["NORMAL"] = append(document, binary, n.astype("<f4"), fields["NORMAL"])
    # The shell is one sheet with hairline seams. A seam that opens at a bend
    # shows the cloth's other side instead of what is behind the suit.
    for material in document["materials"]:
        if material.get("name") == BODY:
            material["doubleSided"] = True
    skin = document["skins"][0]
    skin["inverseBindMatrices"] = append(
        document, binary, new_bind.transpose(0, 2, 1).reshape(-1, 16).astype("<f4"),
        skin["inverseBindMatrices"])
    for i, offset in moved.items():
        document["nodes"][i]["translation"] = offset.tolist()
    # The clips hold every arm joint's offset still, so they hold the new one.
    for clip in document["animations"]:
        for channel in clip["channels"]:
            target = channel["target"]
            if target["path"] != "translation" or target["node"] not in moved:
                continue
            sampler = clip["samplers"][channel["sampler"]]
            values = read(document, original, sampler["output"])
            if np.ptp(values, axis=0).max() > 1e-3 * np.abs(values).max():
                raise ValueError("a clip moves an arm joint off its bone")
            held = np.broadcast_to(moved[target["node"]], values.shape).astype("<f4").copy()
            sampler = dict(sampler, output=append(document, binary, held, sampler["output"]))
            clip["samplers"].append(sampler)
            channel["sampler"] = len(clip["samplers"]) - 1
        used = sorted({c["sampler"] for c in clip["channels"]})
        clip["samplers"] = [clip["samplers"][i] for i in used]
        for channel in clip["channels"]:
            channel["sampler"] = used.index(channel["sampler"])
    document["asset"].setdefault("extras", {})[MARK] = 1
    document, packed = compact(document, bytes(binary))
    return pack_glb(document, packed)


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    args.output.write_bytes(fit(args.source.read_bytes()))


if __name__ == "__main__":
    main()
