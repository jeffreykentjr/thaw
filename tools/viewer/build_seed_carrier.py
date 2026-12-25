"""Author the seed carrier in glTF space, Y up and forward along positive Z.

    .venv/bin/python tools/viewer/build_seed_carrier.py OUTPUT.glb

A small body slung between four stilt legs whose knees stand above its back,
under a crown of tufted seeds. The pale round crown and the high knees keep it
apart from the plated grazers and the low ore mite at any distance. It always
wears the crown, because an observation does not say how much seed it holds.
The animal shares the grazer's atlas and glTF packing and the mite's leg
solver; its geometry, skeleton and four-beat walk are its own.
"""

import argparse
from pathlib import Path

import numpy as np
from numpy import cos, sin

from build_ore_mite import Shell, leg_pose
from build_trellis_grazer import (
    PI,
    TAU,
    X,
    Y,
    Z,
    influence,
    interpolate,
    mul,
    pack_animal,
    pigment,
    quat,
    unit,
)

STRIDE = 4.6
STANCE = 0.70
# Name, side, hip z, foot z, gait phase. One foot lifts at a time.
LEGS = (
    ("RL", -1, -1.5, -3.5, 0.0),
    ("FL", -1, 1.7, 3.7, 0.25),
    ("RR", 1, -1.5, -3.5, 0.5),
    ("FR", 1, 1.7, 3.7, 0.75),
)
CROWN = np.array([0.0, 6.35, -0.5])


def skeleton():
    bones = {}

    def add(name, parent, xyz):
        bones[name] = (parent, np.array(xyz, dtype=float))

    add("Body", None, (0, 5.2, 0))
    add("Crown", "Body", CROWN)
    add("Neck", "Body", (0, 5.3, 2.4))
    add("Head", "Neck", (0, 5.5, 4.7))
    add("Probe", "Head", (0, 5.0, 6.1))
    add("Tail", "Body", (0, 5.1, -2.8))
    for name, side, hip, foot, _ in LEGS:
        add("Upper" + name, "Body", (side * 1.25, 5.1, hip))
        add("Lower" + name, "Upper" + name, (side * 2.95, 7.1, hip + 0.55 * (foot - hip)))
        add("Foot" + name, "Lower" + name, (side * 3.55, 0.42, foot))
    return bones


def animate(bones, clip, t):
    a = t * TAU
    walk, feed = clip == "Walk", clip == "Feed"
    still = np.zeros_like(t)
    if walk:
        # The body swings between the knees; the crown follows a beat late.
        delta = np.column_stack((0.22 * sin(a + 0.5), 0.10 * cos(2 * a), still))
        root = mul(quat(Z, 0.045 * sin(a + 0.5)), quat(Y, 0.04 * cos(a)))
        nod, turn, dip = 0.06 * sin(2 * a), 0.08 * sin(a), 0.05 * sin(2 * a + 0.6)
        crown = mul(quat(Z, -0.09 * sin(a - 0.3)), quat(X, 0.05 * sin(2 * a - 0.5)))
    elif feed:
        # Kneel a little, then feel over the ground with the probe.
        delta = np.column_stack((0.08 * sin(a), -0.75 + 0.05 * cos(2 * a), 0.25 + 0.05 * sin(a)))
        root = quat(X, 0.17 + 0.012 * sin(2 * a))
        nod, turn, dip = 0.46 + 0.05 * sin(2 * a), 0.16 * sin(a), 0.16 + 0.14 * sin(4 * a)
        crown = quat(X, -0.05 + 0.03 * sin(2 * a - 0.6))
    else:
        delta = np.column_stack((0.05 * sin(a), 0.07 * sin(a), still))
        root = quat(Z, 0.010 * sin(a))
        nod, turn, dip = 0.03 * sin(a), 0.20 * sin(a + 0.4), 0.05 * sin(2 * a)
        crown = mul(quat(Z, 0.030 * sin(a - 0.7)), quat(X, 0.02 * sin(2 * a)))
    rot = {
        "Body": root,
        "Crown": crown,
        "Neck": mul(quat(X, nod), quat(Y, 0.5 * turn)),
        "Head": mul(quat(X, 0.6 * nod), quat(Y, turn)),
        "Probe": quat(X, dip),
        "Tail": quat(Y, -0.8 * turn),
    }
    body = bones["Body"][1] + delta
    for name, side, _, _, offset in LEGS:
        foot = bones["Foot" + name][1]
        phase = (t - offset) % 1.0
        u = np.maximum(0.0, (phase - STANCE) / (1.0 - STANCE)) if walk else still
        step = STRIDE * (0.5 * STANCE - phase + u * u * (3 - 2 * u)) if walk else still
        lift = sin(PI * u) ** 2
        ankle = foot + np.column_stack((side * 0.15 * lift, 1.35 * lift, step))
        rot.update(leg_pose(bones, name, body, root, ankle))
    return body, rot


def painted(rows, tones):
    """One color per ring, blended along the sweep."""
    paint = np.array([pigment(c) for c in tones])
    at = np.linspace(0, len(tones) - 1, rows)
    return np.stack([np.interp(at, range(len(tones)), paint[:, c]) for c in range(3)], -1)[:, None]


def torso(mesh):
    rings = interpolate(
        [
            (0, 5.05, -4.3, 0.22, 0.20),
            (0, 5.15, -3.2, 0.85, 0.80),
            (0, 5.20, -1.6, 1.62, 1.35),
            (0, 5.20, 0.3, 1.78, 1.42),
            (0, 5.25, 1.9, 1.30, 1.12),
            (0, 5.35, 3.2, 0.78, 0.76),
            (0, 5.50, 4.6, 0.62, 0.62),
        ],
        4,
    )
    links = []
    for z in rings[:, 2]:
        if z > 1.6:
            links.append(influence("Body", "Neck", float(np.clip((z - 1.6) / 1.6, 0, 1))))
        else:
            links.append(influence("Body", "Tail", float(np.clip((-2.2 - z) / 1.2, 0, 1))))
    n = 20
    around = np.linspace(0, TAU, n + 1)
    color = painted(len(rings), ("5a2f22", "7a3f28", "8a4a2c", "93522f", "a86238", "b8703e"))
    # Bars across the flanks, and a pale belly.
    bars = 0.80 + 0.28 * (0.5 + 0.5 * sin(rings[:, 2] * 4.4)) ** 2
    color = color * (bars[:, None] * (1 + 0.0 * around))[..., None]
    mesh.sweep(rings, np.clip(color, 0, 1), links, n=n, swatch=0, width=0.7, length=0.7)


def tuft(mesh, axis, reach, size, seed):
    """One seed: a dark grain at the crown, a stem and a pale spread parasol."""
    axis = unit(np.asarray(axis, float))
    base = CROWN + axis * (reach - 1.5)
    ref = X if abs(axis[0]) < 0.7 else Z
    grain = [(0.0, 0.10), (0.18, 0.30), (0.42, 0.40), (0.68, 0.30), (0.86, 0.12)]
    rings = [(*(base + axis * s), r * size, r * size) for s, r in grain]
    mesh.sweep(rings, painted(5, ("6e2f18", "c8622a", "e08a3a", "b8562a")), "Crown", n=9, swatch=2, ref=ref, width=0.3, length=0.3)
    # Stem, cup and a rim that turns over, closed underneath.
    cup = [(0.80, 0.08), (1.05, 0.10), (1.18, 0.30), (1.36, 0.62), (1.66, 0.98), (1.80, 1.10), (1.78, 0.98), (1.58, 0.60), (1.42, 0.28), (1.38, 0.10)]
    n = 27
    around = np.linspace(0, TAU, n + 1)
    b = unit(np.cross(axis, ref))
    a = np.cross(b, axis)
    p = np.array(
        [
            [
                base
                + axis * (s + (0.09 * cos(9 * w + seed) if r > 0.5 else 0))
                + (a * cos(w) + b * sin(w)) * r * size * (1 + (0.17 * cos(9 * w + seed) if r > 0.9 else 0))
                for w in around
            ]
            for s, r in cup
        ]
    )
    color = painted(len(cup), ("8a6a44", "b08a54", "d8b47c", "ecd2a0", "fff0cc", "fff8e6", "fff4d8", "f4d8a0", "e09a4a", "b8562a"))
    streak = 0.90 + 0.10 * cos(9 * around + seed)[None, :, None]
    mesh.grid(p, np.clip(color * streak, 0, 1), "Crown", swatch=2, width=0.12, length=0.10)


def crown(mesh):
    """Seeds packed over the back like a dandelion clock."""
    mesh.oval(CROWN + Y * 0.05, (1.45, 0.85, 1.75), "5c4a26", "Crown", swatch=2, n=16, rings=9)
    rows = ((1, 0.0, 2.75, 0.98), (6, 0.72, 2.70, 0.96), (9, 1.28, 2.62, 0.90))
    for index, (count, polar, reach, size) in enumerate(rows):
        for k in range(count):
            w = (k + 0.5 * (index % 2)) * TAU / count + 0.2
            axis = np.array([sin(polar) * cos(w), cos(polar), 1.08 * sin(polar) * sin(w)])
            tuft(mesh, axis, reach + 0.10 * sin(5.1 * k + index), size, 1.7 * k + index)


def head(mesh):
    skull = interpolate(
        [
            (0, 5.50, 4.1, 0.60, 0.60),
            (0, 5.62, 4.9, 1.02, 0.94),
            (0, 5.45, 5.7, 0.88, 0.78),
            (0, 5.10, 6.3, 0.48, 0.44),
        ],
        4,
    )
    mesh.sweep(skull, painted(len(skull), ("a86238", "d89050", "eab878", "c07a44")), "Head", n=16, swatch=0, width=0.5, length=0.4)
    snout = interpolate(
        [
            (0, 5.12, 6.1, 0.40, 0.38),
            (0, 4.70, 7.0, 0.30, 0.28),
            (0, 4.00, 7.7, 0.22, 0.22),
            (0, 3.20, 8.0, 0.20, 0.20),
            (0, 2.85, 8.02, 0.30, 0.30),
            (0, 2.70, 8.02, 0.16, 0.16),
        ],
        4,
    )
    mesh.sweep(snout, painted(len(snout), ("c07a44", "8a4a2c", "5a2f22", "3a2018", "d89050")), "Probe", n=10, swatch=2, width=0.3, length=0.6)
    for side in (-1, 1):
        mesh.oval((side * 0.82, 5.82, 5.25), (0.30, 0.34, 0.34), "0c0d11", "Head", swatch=3, n=10, rings=7)
        # Two feathered feelers sweep back over the neck.
        mesh.sweep(
            interpolate(
                [
                    (side * 0.45, 6.3, 5.0, 0.10, 0.10),
                    (side * 0.95, 7.3, 5.2, 0.26, 0.08),
                    (side * 1.45, 8.2, 4.8, 0.30, 0.07),
                    (side * 1.75, 8.8, 4.1, 0.08, 0.04),
                ],
                3,
            ),
            painted(10, ("8a4a2c", "e08a3a", "fbf3dc")),
            "Head",
            n=8,
            swatch=2,
            width=0.2,
            length=0.4,
        )


def leg(mesh, bones, name, side):
    upper, lower, foot = (part + name for part in ("Upper", "Lower", "Foot"))
    hip, knee, toe = (bones[part][1] for part in (upper, lower, foot))
    rows = [
        (hip - X * side * 0.5, 0.52, 0.52, "7a3f28", "Body", upper, 0.2),
        (hip + 0.12 * (knee - hip), 0.60, 0.58, "8a4a2c", "Body", upper, 0.8),
        (hip + 0.55 * (knee - hip), 0.42, 0.40, "a86238", upper, lower, 0.05),
        (hip + 0.90 * (knee - hip), 0.40, 0.40, "e0a868", upper, lower, 0.35),
        (knee + 0.16 * Y + X * side * 0.10, 0.44, 0.44, "f0d8a8", upper, lower, 0.6),
        (knee + 0.12 * (toe - knee) + X * side * 0.12, 0.34, 0.34, "b8703e", lower, foot, 0.0),
        (knee + 0.45 * (toe - knee) + X * side * 0.08, 0.27, 0.27, "6a3826", lower, foot, 0.0),
        (knee + 0.80 * (toe - knee), 0.24, 0.24, "4a2a20", lower, foot, 0.2),
        (toe + Y * 0.10, 0.27, 0.27, "3a2018", lower, foot, 0.8),
    ]
    rings = np.array([[*r[0], r[1], r[2]] for r in rows])
    color = np.array([pigment(r[3]) for r in rows])[:, None]
    mesh.sweep(rings, color, [influence(*r[4:]) for r in rows], n=10, ref=Z, width=0.3, length=0.7)
    # Caps over the two sharp bends, where a bent tube would open.
    mesh.oval(knee + Y * 0.02 + X * side * 0.04, (0.47, 0.50, 0.47), "e4b878", lower, swatch=2, n=12, rings=9)
    mesh.oval(toe + Y * 0.12, (0.34, 0.34, 0.34), "4a2a20", foot, swatch=2, n=10, rings=7)
    # A splayed pad with a flat sole.
    # Tall enough to show when a slope takes the sole.
    y = np.array([1.25, 0.95, 0.55, 0.2, 0.0])[:, None]
    r = np.array([0.26, 0.44, 0.62, 0.72, 0.66])[:, None]
    a = np.linspace(0, TAU, 13)[None, :]
    lobes = 1 + 0.14 * cos(3 * a) * (r > 0.4)
    p = np.stack((toe[0] + r * lobes * cos(a), y + 0 * a, toe[2] + 0.15 + 1.1 * r * lobes * sin(a)), -1)
    tint = np.array([pigment(c) for c in ("3a2018", "6a3826", "c08a54", "8a5a38", "241c1a")])
    mesh.grid(p, tint[:, None], foot, swatch=2, width=0.3, length=0.2)


def model(bones):
    mesh = Shell(list(bones), tile=256)
    torso(mesh)
    crown(mesh)
    head(mesh)
    for name, side, *_ in LEGS:
        leg(mesh, bones, name, side)
    return mesh


def export():
    bones = skeleton()
    return pack_animal(
        "Seed carrier",
        "Carrier skin",
        bones,
        model(bones),
        animate,
        STRIDE,
        (("Idle", 3.6), ("Walk", 1.2), ("Feed", 2.6)),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(export())


if __name__ == "__main__":
    main()
