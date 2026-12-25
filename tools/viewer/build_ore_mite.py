"""Author the ore mite in glTF space, Y up and forward along positive Z.

    .venv/bin/python tools/viewer/build_ore_mite.py OUTPUT.glb

A low, six-legged, plated forager with crumbs of the seam grown into its back.
The slate shell, its pale worn edges and the short rasping face keep it apart
from the teal herd and the red striker at any distance. The animal shares the grazer's atlas,
glTF packing and quaternion helpers; its geometry, skeleton and tripod gait
are its own.
"""

import argparse
from pathlib import Path

import numpy as np
from numpy import cos, sin

from build_trellis_grazer import (
    PI,
    TAU,
    X,
    Y,
    Z,
    Surface,
    between,
    influence,
    interpolate,
    inverse,
    mix,
    mul,
    pack_animal,
    pigment,
    quat,
    rotate,
    smooth,
    unit,
)

STRIDE = 4.4
STANCE = 0.62
# Name, side, hip z, foot z, gait phase. Two tripods alternate, so three feet
# always carry the plates.
LEGS = (
    ("FL", -1, 3.3, 4.9, 0.0),
    ("MR", 1, 0.2, 0.3, 0.0),
    ("RL", -1, -3.0, -4.5, 0.0),
    ("FR", 1, 3.3, 4.9, 0.5),
    ("ML", -1, 0.2, 0.3, 0.5),
    ("RR", 1, -3.0, -4.5, 0.5),
)
# Center z, half width, crown, rim height, half length. The middle plate is
# the widest and the tail plates tuck under one another.
PLATES = (
    (-7.7, 1.30, 2.10, 1.10, 1.05),
    (-6.3, 2.35, 2.95, 1.15, 1.35),
    (-4.5, 3.35, 3.85, 1.05, 1.55),
    (-2.4, 4.10, 4.55, 0.98, 1.70),
    (-0.1, 4.45, 4.90, 0.95, 1.80),
    (2.3, 4.20, 4.70, 1.02, 1.80),
    (4.6, 3.35, 3.95, 1.20, 1.65),
)


class Shell(Surface):
    """The grazer's loft surface plus hard-edged mineral facets."""

    def facets(self, polygons, colors, joint, swatch=2):
        """Flat polygons with their own normals, for crystals that must not
        shade like skin. Every polygon winds counterclockwise from outside."""
        bone = self.joints.index(joint)
        size = 2 * (self.tile + 8)
        for polygon, color in zip(polygons, colors):
            p = np.asarray(polygon, float)
            normal = unit(np.cross(p[1] - p[0], p[2] - p[0]))
            tangent = unit(p[1] - p[0])
            bitangent = np.cross(normal, tangent)
            flat = np.stack(((p - p[0]) @ tangent, (p - p[0]) @ bitangent), -1)
            flat = (flat - flat.min(0)) / max(np.ptp(flat, axis=0).max(), 1e-6) * 0.2
            uv = (flat * self.tile + 4) / size + 0.5 * np.array([swatch % 2, swatch // 2])
            n = len(p)
            joints = np.zeros((n, 4), dtype=np.uint16)
            joints[:, 0] = bone
            weights = np.zeros((n, 4))
            weights[:, 0] = 1
            self.chunks.append(
                [
                    p,
                    np.tile(normal, (n, 1)),
                    np.tile(np.append(tangent, 1.0), (n, 1)),
                    np.tile(color, (n, 1)),
                    uv,
                    joints,
                    weights,
                ]
            )
            fan = [(self.count, self.count + i, self.count + i + 1) for i in range(1, n - 1)]
            self.triangles.append(np.array(fan))
            self.count += n

    def crystal(self, base, axis, radius, height, tint, joint, sides=5, turn=0.0):
        """A blunt prism seated in the shell, darker at its buried root."""
        axis = unit(np.asarray(axis, float))
        u = unit(np.cross(axis, X if abs(axis[0]) < 0.8 else Z))
        v = np.cross(axis, u)
        a = turn + np.arange(sides) * TAU / sides
        ring = cos(a)[:, None] * u + sin(a)[:, None] * v
        wide = radius * (1 + 0.16 * sin(3 * a + turn))[:, None]
        base = np.asarray(base, float)
        low = base - axis * 0.4 + ring * wide
        high = base + axis * height * (0.80 + 0.13 * cos(a + turn))[:, None] + ring * wide * 0.84
        tip = base + axis * height + ring[0] * radius * 0.18
        color = pigment(tint)
        faces, shades = [], []
        for i in range(sides):
            j = (i + 1) % sides
            faces.append([low[i], low[j], high[j], high[i]])
            shades.append(color * (0.74 + 0.3 * ((i * 2 + 1) % 5) / 4))
            faces.append([high[i], high[j], tip])
            shades.append(color * (1.15 + 0.1 * (i % 2)))
        self.facets(faces, np.clip(shades, 0, 1), joint)


def skeleton():
    bones = {}

    def add(name, parent, xyz):
        bones[name] = (parent, np.array(xyz, dtype=float))

    add("Body", None, (0, 2.3, 0))
    add("Fore", "Body", (0, 2.3, 3.4))
    add("Head", "Fore", (0, 1.9, 5.6))
    add("RakeL", "Head", (-0.75, 1.35, 7.1))
    add("RakeR", "Head", (0.75, 1.35, 7.1))
    add("Rear", "Body", (0, 2.1, -3.4))
    for name, side, hip, foot, _ in LEGS:
        reach = 5.35 if name[0] == "M" else 4.75
        add("Upper" + name, "Body", (side * 2.7, 1.75, hip))
        add("Lower" + name, "Upper" + name, (side * (reach - 0.75), 2.35, hip + 0.62 * (foot - hip)))
        add("Foot" + name, "Lower" + name, (side * reach, 0.42, foot))
    return bones


def leg_pose(bones, name, body, root, ankle):
    """Bend one leg from the moving body to a level foot at `ankle`."""
    h, k, f = (bones[part + name][1] for part in ("Upper", "Lower", "Foot"))
    hip = body + rotate(root, h - bones["Body"][1])
    a, b = np.linalg.norm(k - h), np.linalg.norm(f - k)
    to = ankle - hip
    dist = np.linalg.norm(to, axis=1, keepdims=True)
    if np.any(dist > a + b - 1e-6):
        raise ValueError(f"{name} target exceeds leg extension")
    axis = unit(to)
    bend = unit((k - h) - (axis @ (k - h))[:, None] * axis)
    along = (a * a - b * b + dist * dist) / (2 * dist)
    knee = hip + axis * along + bend * np.sqrt(a * a - along * along)
    upper, lower = between(k - h, knee - hip), between(f - k, ankle - knee)
    return {
        "Upper" + name: mul(inverse(root), upper),
        "Lower" + name: mul(inverse(upper), lower),
        "Foot" + name: inverse(lower),
    }


def animate(bones, clip, t):
    a = t * TAU
    walk, feed = clip == "Walk", clip == "Feed"
    still = np.zeros_like(t)
    if walk:
        # A tripod shuffle: the plates rock toward the loaded side and hardly
        # rise. Nothing about the animal hurries.
        delta = np.column_stack((0.10 * sin(a), 0.055 * cos(2 * a), still))
        root = mul(quat(Z, 0.032 * sin(a)), quat(Y, 0.035 * cos(a)))
        nod, turn = 0.05 * sin(2 * a), 0.10 * sin(a + 0.6)
        rake = 0.10 * sin(2 * a)
        curl = 0.04 * sin(a)
    elif feed:
        # Lean into the seam, then work the two rasps in alternation.
        delta = np.column_stack((0.05 * sin(a), -0.10 + 0.03 * cos(2 * a), 0.20 + 0.10 * sin(2 * a)))
        root = quat(X, 0.035 + 0.012 * sin(2 * a))
        nod, turn = 0.20 + 0.06 * sin(2 * a), 0.11 * sin(a)
        rake = 0.10 + 0.34 * sin(4 * a)
        curl = -0.05 + 0.02 * sin(a)
    else:
        delta = np.column_stack((still, 0.045 * sin(a), still))
        root = quat(Z, 0.007 * sin(a))
        nod, turn = -0.03 + 0.025 * sin(a), 0.14 * sin(a + 0.4)
        rake = 0.05 * sin(2 * a)
        curl = 0.02 * sin(a)
    rot = {
        "Body": root,
        "Fore": mul(quat(X, 0.4 * nod), quat(Y, 0.4 * turn)),
        "Head": mul(quat(X, nod), quat(Y, turn)),
        "RakeL": mul(quat(X, rake), quat(Y, 0.16 * rake)),
        "RakeR": mul(quat(X, -rake if feed else rake), quat(Y, -0.16 * rake)),
        "Rear": mul(quat(X, curl), quat(Y, -0.5 * turn)),
    }
    body = bones["Body"][1] + delta
    for name, side, _, _, offset in LEGS:
        foot = bones["Foot" + name][1]
        phase = (t - offset) % 1.0
        u = np.maximum(0.0, (phase - STANCE) / (1.0 - STANCE)) if walk else still
        step = STRIDE * (0.5 * STANCE - phase + u * u * (3 - 2 * u)) if walk else still
        lift = sin(PI * u) ** 2
        ankle = foot + np.column_stack((side * 0.12 * lift, 0.95 * lift, step))
        rot.update(leg_pose(bones, name, body, root, ankle))
    return body, rot


def belly(mesh):
    rings = interpolate(
        [
            (0, 2.05, -7.0, 0.5, 0.35),
            (0, 1.95, -5.4, 2.0, 0.85),
            (0, 1.95, -2.6, 3.0, 1.10),
            (0, 1.95, 0.4, 3.25, 1.15),
            (0, 2.00, 3.2, 2.75, 1.10),
            (0, 2.05, 5.2, 1.75, 0.90),
            (0, 1.95, 6.0, 0.9, 0.55),
        ],
        3,
    )
    links = []
    for z in rings[:, 2]:
        links.append(
            influence("Body", "Fore", float(smooth(2.4, 4.4, z)))
            if z > 0
            else influence("Body", "Rear", float(smooth(-2.4, -4.4, z)))
        )
    mesh.sweep(rings, "40332f", links, n=20, width=0.6, length=0.6)


def plate(mesh, index):
    center, half, crown, rim, length = PLATES[index]
    joint = "Rear" if index < 3 else "Fore" if index > 5 else "Body"
    # Thickness and fore-aft position of one closed section through a plate:
    # the hidden front, the worn pale back edge, and the crown.
    section = [
        (-0.42, 0.98, "1b2126"),
        (-0.46, 0.10, "15191e"),
        (-0.40, -0.82, "1d2024"),
        (-0.24, -1.02, "45423d"),
        (-0.06, -1.10, "9d937e"),
        (0.13, -1.07, "d6ccb4"),
        (0.24, -0.95, "8d8878"),
        (0.20, -0.82, "3a3633"),
        (0.28, -0.68, "525b60"),
        (0.35, -0.40, "616c72"),
        (0.38, -0.05, "58636b"),
        (0.30, 0.35, "444f58"),
        (0.10, 0.72, "2e373f"),
        (-0.18, 0.97, "20272d"),
        (-0.42, 0.98, "1b2126"),
    ]
    d, f = np.array([s[:2] for s in section]).T[:, None, :]
    paint = np.array([pigment(s[2]) for s in section])[None]
    side = np.linspace(-1, 1, 49)[:, None]
    s = abs(side)
    arc = side * 1.52
    # A keel and two shoulder lines break the dome into planes.
    keel = np.exp(-((side / 0.09) ** 2))
    shoulder = np.exp(-(((s - 0.52) / 0.07) ** 2))
    scallop = 0.10 * cos(side * 17 + index * 1.3) + 0.05 * sin(side * 31 + index)
    chip = np.exp(-(((side - 0.7 * sin(2.6 * index + 0.8)) / 0.07) ** 2))
    ribs = cos(side * 46) * smooth(0.50, 0.72, s) * (1 - smooth(0.90, 1.0, s))
    close = np.sqrt(np.maximum(0.10, 1 - 0.90 * smooth(0.86, 1.0, s) ** 2))
    top = 1 - f * f * 0.55
    depth = close * (d * 1.35 + (0.34 * keel + 0.22 * shoulder + 0.09 * ribs) * np.maximum(top, 0) * (d > 0))
    x = half * sin(arc) / sin(1.52) + depth * sin(arc)
    y = rim + (crown - rim) * (cos(arc) - cos(1.52)) / (1 - cos(1.52)) + depth * cos(arc)
    # Each plate lifts at the back over the one behind it.
    y = y - 0.24 * f * (1 - 0.6 * s)
    z = center + f * length * (1 - 0.14 * s) + (scallop + 0.3 * chip) * smooth(-0.2, -0.95, f) - 0.45 * s * s
    coat = paint * (0.86 + 0.22 * cos(1.5 * arc) + 0.10 * ribs)[..., None]
    dust = smooth(0.25, 0.95, sin(5.3 * side + index * 2.1) * sin(4 * f + index) + 0.35 * keel)
    coat = mix(coat, pigment("a08a68"), 0.40 * dust * (d > 0.1))
    coat = mix(coat, pigment("8f4622"), 0.22 * shoulder * smooth(-0.9, 0.2, -f) * (d > 0))
    coat = mix(coat, pigment("2a2019"), 0.65 * smooth(0.80, 1.0, s))
    # The tail carries the brow's pale shield, so the back view has an end.
    coat = mix(coat, pigment("b4bfc0") * (0.8 + 0.2 * ribs)[..., None], (0.62, 0.34, 0.12, 0, 0, 0, 0)[index] * (d > 0))
    mesh.grid(np.stack((x, y, z), -1), coat, joint, swatch=0, start=0.01 * index, length=0.93, width=0.95)


def seam_growth(mesh):
    """Crumbs of ore, quartz and rust that have set into the shell."""
    rng = np.random.default_rng(714)
    tints = ("d98a3c", "c8702c", "b9a88a", "e0b266", "8c4a2a")
    for index in range(2, 6):
        center, half, crown, rim, length = PLATES[index]
        joint = "Rear" if index < 3 else "Fore" if index > 5 else "Body"
        for k in range(3 if index == 2 else 5):
            side = (-1) ** (k + index) * (0.16 + 0.62 * rng.random())
            arc = side * 1.45
            at = np.array(
                [
                    half * sin(arc),
                    rim + (crown - rim) * (cos(arc) - cos(1.52)) / (1 - cos(1.52)) + 0.32,
                    center + (rng.random() - 0.35) * length * 0.8,
                ]
            )
            lean = np.array([sin(arc) * 0.9, cos(arc), -0.35 + 0.5 * (rng.random() - 0.5)])
            size = 0.30 + 0.34 * rng.random() * (1.3 - abs(side))
            at = at - 0.95 * size * unit(lean)
            mesh.crystal(
                at,
                lean,
                size,
                size * (1.5 + 1.5 * rng.random()),
                tints[rng.integers(len(tints))],
                joint,
                sides=5 + k % 2,
                turn=rng.random() * TAU,
            )


def head(mesh):
    """A blunt wedge under the front plate with a brow, beads and two rasps."""
    skull = interpolate(
        [
            (0, 2.35, 4.9, 1.5, 1.05),
            (0, 2.35, 5.9, 1.95, 1.18),
            (0, 2.15, 6.8, 1.85, 1.0),
            (0, 1.85, 7.6, 1.45, 0.72),
            (0, 1.60, 8.1, 0.85, 0.40),
        ],
        3,
    )
    tone = np.array([pigment(c) for c in ("4a3a30", "a8764c", "dca468", "f0c284", "a87048")])
    at = np.linspace(0, len(tone) - 1, len(skull))
    color = np.stack([np.interp(at, range(len(tone)), tone[:, c]) for c in range(3)], -1)
    mesh.sweep(skull, color[:, None], "Head", n=18, width=0.6, length=0.5)
    # The brow plate reads as the front of the shell when the head is down.
    brow = interpolate(
        [
            (0, 3.10, 5.0, 1.95, 0.42),
            (0, 3.20, 5.9, 2.20, 0.46),
            (0, 2.95, 6.8, 1.95, 0.36),
            (0, 2.62, 7.35, 1.35, 0.20),
        ],
        3,
    )
    rust = np.array([pigment(c) for c in ("4a555c", "93a2a8", "b4bfc0", "e09a5c")])
    at = np.linspace(0, len(rust) - 1, len(brow))
    color = np.stack([np.interp(at, range(len(rust)), rust[:, c]) for c in range(3)], -1)
    mesh.sweep(brow, color[:, None], "Head", n=18, swatch=0, width=0.6, length=0.5)
    for side, suffix in ((-1, "L"), (1, "R")):
        for k in range(3):
            mesh.oval(
                (side * (1.78 - 0.17 * k), 2.42 - 0.06 * k, 6.35 + 0.42 * k),
                (0.17, 0.17, 0.17),
                "0c0d11",
                "Head",
                swatch=3,
                n=8,
                rings=6,
            )
        # A rasp: a curved bar of pale worn teeth, hinged under the cheek.
        bar = interpolate(
            [
                (side * 0.85, 1.45, 6.9, 0.34, 0.36),
                (side * 1.18, 1.10, 7.8, 0.44, 0.40),
                (side * 0.98, 0.72, 8.6, 0.40, 0.32),
                (side * 0.52, 0.48, 9.05, 0.22, 0.17),
            ],
            2,
        )
        mesh.sweep(bar, "7b4c30", "Rake" + suffix, n=9, swatch=2, width=0.3, length=0.4)
        for k in range(4):
            z = 7.75 + 0.36 * k
            mesh.crystal(
                (side * (1.12 - 0.17 * k), 0.92 - 0.13 * k, z),
                (-side * 0.45, -0.85, 0.35),
                0.17,
                0.52,
                "a5875c",
                "Rake" + suffix,
                sides=4,
                turn=0.4 * k,
            )
        # Two short feelers held low over the rock.
        mesh.sweep(
            interpolate(
                [
                    (side * 1.25, 2.2, 7.2, 0.13, 0.13),
                    (side * 1.95, 2.35, 8.3, 0.10, 0.10),
                    (side * 2.35, 1.75, 9.4, 0.07, 0.07),
                    (side * 2.45, 1.05, 9.9, 0.03, 0.03),
                ],
                3,
            ),
            "a4562a",
            "Head",
            n=6,
            swatch=2,
            width=0.2,
            length=0.4,
        )


def leg(mesh, bones, name, side):
    upper, lower, foot = (part + name for part in ("Upper", "Lower", "Foot"))
    hip, knee, toe = (bones[part][1] for part in (upper, lower, foot))
    rows = [
        (hip - X * side * 0.9, 0.72, 0.62, "2b2624", "Body", upper, 0.1),
        (hip, 0.80, 0.70, "3a312c", "Body", upper, 0.7),
        (hip + 0.5 * (knee - hip), 0.72, 0.66, "4c4a49", upper, lower, 0.05),
        (hip + 0.88 * (knee - hip) + 0.12 * Y, 0.68, 0.68, "59646b", upper, lower, 0.35),
        (knee + 0.12 * Y + X * side * 0.12, 0.62, 0.66, "4f5a61", upper, lower, 0.6),
        (knee + 0.35 * (toe - knee) + X * side * 0.18, 0.55, 0.56, "7a4327", lower, foot, 0.0),
        (knee + 0.72 * (toe - knee) + X * side * 0.1, 0.44, 0.46, "4a2c1e", lower, foot, 0.2),
        (toe + Y * 0.12, 0.42, 0.44, "2c2320", lower, foot, 0.8),
    ]
    rings = np.array([[*r[0], r[1], r[2]] for r in rows])
    color = np.array([pigment(r[3]) for r in rows])[:, None]
    mesh.sweep(rings, color, [influence(*r[4:]) for r in rows], n=11, ref=Z, width=0.4, length=0.5)
    # A blunt two-part foot whose flat sole stays on the ground.
    for split in (-1, 1):
        y = np.array([0.52, 0.36, 0.16, 0.05, 0.0])[:, None]
        r = np.array([0.26, 0.36, 0.42, 0.42, 0.34])[:, None]
        a = np.linspace(0, TAU, 11)[None, :]
        x = toe[0] + side * 0.10 + r * cos(a)
        z = toe[2] + split * 0.30 + 0.85 * r * sin(a)
        tint = np.array([pigment(c) for c in ("3a2c26", "6a4a36", "a98a63", "7d624a", "241c1a")])
        mesh.grid(np.stack((x, y + 0 * a, z), -1), tint[:, None], foot, swatch=2, width=0.3, length=0.2)


def model(bones):
    mesh = Shell(list(bones), tile=320)
    belly(mesh)
    for index in range(len(PLATES)):
        plate(mesh, index)
    seam_growth(mesh)
    head(mesh)
    for name, side, *_ in LEGS:
        leg(mesh, bones, name, side)
    return mesh


def export():
    bones = skeleton()
    return pack_animal(
        "Ore mite",
        "Mite skin",
        bones,
        model(bones),
        animate,
        STRIDE,
        (("Idle", 3.4), ("Walk", 0.9), ("Feed", 2.2)),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(export())


if __name__ == "__main__":
    main()
