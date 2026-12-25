"""Build the ice ridgeback, an agile relative of the trellis grazer.

    .venv/bin/python tools/viewer/build_basin_ridgeback.py OUTPUT.glb

The low beak, articulated throat, hooked scapular shields, raised tail,
metapodials and four pressure pads are authored in native Y-up space.
The animal shares the grazer's skin atlas, glTF packing and two-bone solver.
"""

import argparse
from pathlib import Path

import numpy as np
from numpy import sin, cos

from build_trellis_grazer import (
    X,
    Y,
    Z,
    TAU,
    PI,
    Surface,
    influence,
    interpolate,
    mix,
    mul,
    pack_animal,
    pigment,
    quat,
    rotate,
    smooth,
    solve_leg,
    unit,
)

STRIDE = 8.4
STANCE = 0.575
# Diagonal footfalls, with a small lag between the rear and front pads.
LEGS = (("RL", -1, False, 0.0), ("FL", -1, True, 0.575), ("RR", 1, False, 0.5), ("FR", 1, True, 0.075))


def orbit(side):
    return np.array([side * 1.339, 5.48, 10.02]), unit(np.array([side, 0.13, 0.53]))


def rig():
    bones = {}

    def joint(name, parent, pt):
        bones[name] = (parent, np.asarray(pt, dtype=float))

    joint("Body", None, (0, 5.67, 0))
    joint("Neck", "Body", (0, 6.13, 5.54))
    joint("Head", "Neck", (0, 5.74, 8.18))
    joint("Jaw", "Head", (0, 4.43, 9.04))
    joint("Tail", "Body", (0, 5.72, -6.04))
    joint("Fan", "Tail", (0, 6.59, -10.02))
    joint("LidL", "Head", orbit(-1)[0])
    joint("LidR", "Head", orbit(1)[0])
    for name, side, front, _ in LEGS:
        z = 4.77 if front else -4.81
        joint("Upper" + name, "Body", (side * 1.89, 5.93 if front else 5.64, z))
        joint("Lower" + name, "Upper" + name, (side * 2.24, 3.74, z + (-1.97 if front else 2.08)))
        joint("Hock" + name, "Lower" + name, (side * 2.41, 1.68, z + (0.35 if front else -0.86)))
        joint("Foot" + name, "Hock" + name, (side * 2.43, 0.48, z + (0.18 if front else -0.14)))
    return bones


def animate(bones, mode, times):
    a = TAU * times
    walk, strike = mode == "Walk", mode == "Attack"
    # Weight gathers over the rear paws. A fast jaw opening and reach
    # follow the recoil, then release. Don't pitch the entire animal.
    snap = (0.5 - 0.5 * cos(a)) ** 5 if strike else np.zeros_like(a)
    # The threat is one held build and never loops: the head drops, the
    # body follows it down, then the haunches load and the tail comes up.
    low = crouch = coil = np.zeros_like(a)
    if mode == "Threat":
        low = smooth(0.0, 0.38, times)
        crouch = smooth(0.24, 0.68, times)
        coil = smooth(0.58, 0.90, times)
        a = np.zeros_like(a)
    if walk:
        pitch = -0.023 * cos(2 * a + 0.4)
        roll = 0.036 * sin(a)
        yaw = 0.049 * cos(a - 0.32)
        shift = [0.116 * sin(a + 0.27), -0.184 * cos(2 * a - 0.38), 0.069 * sin(2 * a)]
        nod = 0.057 * sin(2 * a + 0.21)
        turn = -0.049 * cos(a - 0.27)
    elif strike:
        pitch = 0.012 - 0.056 * snap
        roll = 0.032 * sin(a)
        yaw = 0.069 * sin(a - 0.27)
        shift = [0.068 * sin(a), -0.18 + 0.14 * snap, -0.23 + 0.73 * snap]
        nod = 0.106 * cos(a) - 0.145 * snap
        turn = 0.16 * sin(a - 0.16)
    else:
        pitch = 0.011 * cos(a)
        roll = 0.009 * sin(a)
        yaw = 0.017 * sin(a + 0.44)
        shift = [0.037 * sin(a), 0.065 * sin(a + 0.4), 0.062 * cos(a)]
        nod = -0.025 + 0.049 * sin(a + 0.44)
        turn = 0.149 * sin(a)
    pitch = pitch + 0.02 * low + 0.03 * crouch + 0.03 * coil
    shift[1] = shift[1] - 0.30 * low - 1.45 * crouch - 0.30 * coil
    shift[2] = shift[2] + 0.50 * low - 0.40 * crouch - 1.40 * coil
    nod = nod + 0.26 * low - 0.27 * crouch - 0.42 * coil
    aim = 0.10 * crouch + 0.52 * coil
    lift = 0.12 * low + 0.38 * crouch + 0.50 * coil
    curl = 0.24 * crouch + 0.72 * coil
    root = mul(quat(Z, roll), mul(quat(X, pitch), quat(Y, yaw)))
    delta = np.column_stack(shift)
    q = {
        "Body": root,
        "Neck": mul(quat(X, nod), quat(Y, turn)),
        "Head": mul(quat(Z, -0.56 * roll), quat(X, -0.62 * nod + 0.019 * cos(a) - 0.084 * snap - aim)),
        "Jaw": quat(X, 0.017 + 0.016 * sin(2 * a) + 0.347 * snap + 0.52 * coil),
        "Tail": mul(quat(Y, -0.273 * sin(a - 0.31)), quat(X, 0.10 * sin(2 * a + 0.6) - 0.17 * snap + lift)),
        "Fan": mul(quat(Y, -0.432 * sin(a - 1.10)), quat(X, 0.19 * sin(2 * a - 0.37) + curl)),
    }
    blink = smooth(0.64, 0.68, times) * (1 - smooth(0.68, 0.76, times)) if not walk else 0.0
    for side, suffix in ((-1, "L"), (1, "R")):
        facing = orbit(side)[1]
        q["Lid" + suffix] = quat(unit(np.cross(Y, facing)), 0.04 * sin(2 * a) + 1.39 * blink)
    origin = bones["Body"][1]
    for leg, side, front, offset in LEGS:
        foot = bones["Foot" + leg][1]
        hip = origin + delta + rotate(root, bones["Upper" + leg][1] - origin)
        phase = (times - offset) % 1 if walk else np.zeros_like(a)
        u = np.maximum(0.0, (phase - STANCE) / (1 - STANCE))
        rise = sin(PI * u) ** 2
        step = (STRIDE * (STANCE * 0.5 - phase + u * u * (3.0 - 2.0 * u))) if walk else a * 0
        pad = foot + np.column_stack((0.21 * side * rise, 1.39 * rise, step))
        q.update(solve_leg(bones, leg, front, hip, pad, rise, 0.36 * sin(TAU * u) * sin(PI * u), root))
    return origin + delta, q


def tints(words):
    return np.array([pigment(c) for c in words.split()])[:, None]


def limbs(s, bones):
    for label, side, front, _ in LEGS:
        arm, shin, hock, pad = [name + label for name in ("Upper", "Lower", "Hock", "Foot")]
        h, k, j, f = [bones[key][1] for key in (arm, shin, hock, pad)]
        # The long shoulder or haunch narrows towards a pointed elbow,
        # an inflected wrist, the dew-claw and a flexible spreading pad.
        rows = [
            (h + 1.67 * Y, 0.41, 0.58, "353040", "Body", arm, 0.07),
            (h + 1.25 * Y, 0.83, 1.34, "494454", "Body", arm, 0.31),
            (h + 0.64 * Y, 1.04, 1.67, "80614e", "Body", arm, 0.6),
            (h, 1.11, 1.69, "56414a", "Body", arm, 0.82),
            (mix(h, k, 0.36), 0.97, 1.37, "433440", "Body", arm, 0.94),
            (mix(h, k, 0.71), 0.825, 1.25, "362e38", arm, shin, 0.21),
            (k, 0.75, 0.93, "776058", arm, shin, 0.53),
            (mix(k, j, 0.29), 0.704, 0.71, "584043", arm, shin, 0.90),
            (mix(k, j, 0.51), 0.596, 0.64, "44373b", arm, shin, 0.99),
            (mix(k, j, 0.76), 0.47, 0.50, "82715b", shin, hock, 0.19),
            (j, 0.44, 0.45, "baa379", shin, hock, 0.54),
            (mix(j, f, 0.37), 0.41, 0.42, "563638", shin, hock, 0.97),
            (mix(j, f, 0.79), 0.49, 0.53, "372634", hock, pad, 0.27),
            (f, 0.59, 0.68, "322c34", hock, pad, 0.63),
            (f - 0.26 * Y, 0.52, 0.56, "28242d", hock, pad, 0.98),
        ]
        c = np.array([row[0] for row in rows])
        a = np.linspace(0, TAU, 21)[None, :]
        w, d = np.array([row[1:3] for row in rows]).T[:, :, None]
        ribs = 1 + 0.032 * cos(5 * a + 2 * c[:, 1:2]) + 0.027 * sin(7 * a - c[:, 2:3])
        x = c[:, 0:1] + w * cos(a) * ribs
        z = c[:, 2:3] + d * sin(a) * ribs
        y = c[:, 1:2] + 0.35 * d * unit(np.gradient(c[:, 1:3], axis=0))[:, 1:] * sin(a)
        weights = [influence(*row[4:]) for row in rows]
        color = np.array([pigment(row[3]) for row in rows])[:, None]
        skin = color * (0.82 + 0.23 * cos(a) * side + 0.14 * sin(a * 9 + y))[..., None]
        s.grid(np.stack((x, y, z), -1), skin, weights, width=0.81, length=0.92)
        # Round the bony points of the elbow and hock. A small dark spur
        # points back away from the foot and the pressure pads.
        s.oval(k, (0.719, 0.69, 0.962), "49373c", shin, n=16, rings=9, length=0.37, width=0.57)
        s.oval(j, (0.463, 0.442, 0.476), "90714e", hock, n=14, rings=9, length=0.27, width=0.49)
        spur = [
            (j[0], j[1] + 0.25, j[2] - 0.14, 0.25, 0.27),
            (j[0], j[1] - 0.07, j[2] - 0.44, 0.19, 0.188),
            (j[0], j[1] - 0.27, j[2] - 0.63, 0.124, 0.127),
            (j[0], j[1] - 0.52, j[2] - 0.73, 0.027, 0.036),
        ]
        s.sweep(spur, tints("4d3635 563b36 2c2633 1d1c27"), hock, n=10, swatch=2, width=0.3, length=0.42)
        for i in range(3):
            xx = h[0] + side * (0.77 + 0.12 * cos(i - 1))
            zz = h[2] + 0.71 - 0.71 * i
            yy = h[1] + 0.38 - 0.37 * abs(i - 1) + 0.27 * sin(2 * i + side)
            plate = [
                (xx - side * 0.44, yy + 1.26, zz, 0.21, 0.35),
                (xx - side * 0.01, yy + 0.75, zz, 0.32, 0.58),
                (xx + side * 0.17, yy - 0.15, zz - 0.08, 0.26, 0.53),
                (xx + side * 0.24, yy - 0.61, zz - 0.41, 0.17, 0.46),
                (xx + side * 0.21, yy - 0.87, zz - 0.73, 0.037, 0.051),
            ]
            bind = [influence("Body", arm, v) for v in (0.31, 0.52, 0.82, 0.89, 0.97)]
            s.sweep(
                plate,
                tints("372b31 583d38 958367 b0733a 643943"),
                bind,
                n=12,
                swatch=1,
                width=0.31,
                length=0.67,
            )
        for i in (-1, 0, 1):
            # Three pads flex together. Keep a common planar sole throughout stance.
            shape = np.array(
                [
                    (0.66, 0.15, 0.27, -0.06),
                    (0.48, 0.285, 0.57, 0.107),
                    (0.23, 0.249, 0.73, 0.24),
                    (0.07, 0.218, 0.69, 0.23),
                    (0, 0.185, 0.61, 0.186),
                ]
            )
            y, rx, rz, dz = shape.T[:, :, None]
            x = f[0] + i * (0.37 + 0.225 * (1 - y) + 0.099 * sin(a)) + rx * cos(a)
            z = f[2] + dz + rz * sin(a) - 0.13 * abs(i)
            s.grid(
                np.stack((x, y + a * 0, z), -1),
                tints("242136 322a2b 493535 282027 171621"),
                pad,
                swatch=2,
                width=0.29,
                length=0.34,
            )
            tx, tz = f[0] + i * 0.51, f[2] - 0.16 * abs(i)
            s.sweep(
                [
                    (tx, 0.29, tz + 0.49, 0.15, 0.15),
                    (tx, 0.35, tz + 0.75, 0.171, 0.13),
                    (tx, 0.28, tz + 0.98, 0.108, 0.123),
                    (tx + 0.058 * i, 0.08, tz + 1.16, 0.027, 0.022),
                ],
                tints("402f36 917257 ceb293 f4e0bf"),
                pad,
                n=9,
                swatch=2,
                width=0.24,
                length=0.31,
            )


def haunches(s):
    # Swept-up belly and arched saddle. The narrow coupling between them
    # lets the high front ridge stand out from the pelvis in profile.
    sections = [
        (-7.84, 5.85, 0.36, 0.41),
        (-6.92, 5.67, 1.39, 1.54),
        (-5.08, 5.59, 2.16, 1.96),
        (-3.47, 5.71, 1.97, 1.71),
        (-1.66, 5.88, 1.84, 1.55),
        (0.3, 5.95, 2.16, 1.91),
        (2.94, 5.99, 2.43, 2.55),
        (4.64, 6.02, 2.37, 2.69),
        (6.11, 6.13, 2.14, 2.26),
        (7.07, 6.08, 1.91, 1.97),
        (8.36, 5.73, 1.76, 1.56),
        (9.38, 5.11, 1.34, 1.19),
    ]
    z, height, width, depth = interpolate(sections, 4).T[:, :, None]
    a = np.linspace(-0.5 * PI, 1.5 * PI, 41)[None, :]
    wave = 3.64 * z + 2.4 * sin(a) + 0.49 * sin(3 * a)
    ribs = 0.041 * sin(wave) + 0.013 * cos(13 * a + wave)
    p = np.stack(((width + ribs) * cos(a), height + depth * sin(a), z + 0 * a), -1)
    tint = mix(pigment("272738"), pigment("6c4640"), smooth(0.24, 0.86, -sin(a)))
    stripe = smooth(-0.43, 0.32, sin(a)) * smooth(0.72, 0.26, sin(a))
    tint = mix(tint, pigment("9d6c48"), 0.43 * stripe * sin(0.51 * wave) ** 8)
    tint *= (0.8 + 0.08 * cos(14 * a - z) + 0.17 * sin(wave))[..., None]
    s.grid(p, tint, [influence("Body", "Neck", w) for w in smooth(4.67, 7.45, z[:, 0])])
    # Interlocking ivory shields have a thick raised keel, a chestnut collar
    # and two irregular hanging corners. Windward edges are paler and worn.
    for j, mid in enumerate(np.arange(-6.9, 7.76, 1.47)):
        h, w, d = [np.interp(mid, z[:, 0], attr[:, 0]) for attr in (height, width, depth)]
        shoulder = np.exp(-(((mid - 5.1) / 3.16) ** 2))
        width_at = 0.77 + 0.13 * shoulder
        hgt = 0.51 + 0.91 * shoulder + 0.18 * cos(j * 1.76)
        par = smooth(4.67, 7.45, mid)
        t = np.linspace(0, 1, 29)[:, None]
        theta = np.linspace(0, TAU, 21)[None, :]
        x = 2 * t - 1
        along = x * width_at * 1.45
        lift = 1 - abs(x) ** 1.74
        breadth = (0.94 + 0.23 * shoulder + 0.12 * cos(j * 0.78)) * (0.115 + 0.885 * sin(t * PI) ** 0.57)
        keel = np.exp(-((x / 0.21) ** 2))
        cleft = 0.045 * sin(5.42 * j + t * 19) + 0.019 * cos(38 * t)
        back = mid + (lift + cleft) * 0.27 - 0.35 * keel
        y = h + d * (0.09 + 0.95 * lift) + hgt * (0.29 + keel * 0.47 + 0.17 * lift)
        y += 0.29 * x * cos(j * 3.419) - 0.47 * abs(x) ** 6 + 0.093 * sin(24 * t + 2.4 * j)
        dy = np.gradient(y, axis=0)
        nx = unit(np.stack((-dy, np.gradient(along, axis=0)), -1))
        relief = (0.34 + 0.23 * lift + 0.18 * shoulder + 0.075 * cos(t * 21)) * (
            0.31 + 0.69 * sin(PI * t) ** 0.33
        )
        xx = w * along + nx[..., 0] * relief * sin(theta)
        yy = y + nx[..., 1] * relief * sin(theta)
        zz = back + breadth * cos(theta) - 0.25 * sin(theta)
        seam = sin(11.6 * x + 0.73 * j + cos(theta)) + 0.47 * sin(23.45 * x - 0.85 * j)
        xx += 0.044 * seam * x
        zz += 0.072 * seam - 0.72 * abs(x) ** 5
        yy -= 0.25 * abs(x) ** 5 * (1.12 + 0.47 * seam)
        panel = np.stack((xx, yy, zz), -1)
        # Cross section runs along X. The outer surface points up and back.
        ivory = mix(
            pigment("694636"),
            pigment("c3a379"),
            0.17 + 0.54 * lift + 0.18 * cos(13 * t + j) + 0.154 * sin(4.19 * j),
        )
        ivory = mix(ivory, pigment("645241"), 0.47 * smooth(0.0, 0.93, sin(21 * x + 1.72 * j)))
        shade = smooth(-0.9, 0.68, sin(theta) - 0.18 * cos(theta))
        patina = mix(pigment("3d3139"), ivory, shade)
        patina = mix(patina, pigment("fff4c8"), 0.39 * keel * shade)
        edge = smooth(0.55, 0.92, abs(cos(theta - 0.25)))
        strata = smooth(0.15, 1.0, sin(7.7 * theta + 0.62 * seam + 2.39 * j - 0.54 * x))
        patina = mix(patina, pigment("422f39"), 0.47 * edge * strata)
        patina *= (0.76 + 0.15 * cos(3 * theta + 2 * PI * t + 0.51 * j) + 0.16 * strata)[..., None]
        s.grid(
            panel[:, ::-1].copy(),
            patina[:, ::-1].copy(),
            [influence("Body", "Neck", par)] * len(t),
            swatch=1,
            width=0.65,
            length=0.95,
        )


def tail(s):
    path = interpolate(
        [
            (0, 5.8, -5.6, 1.21, 1.43),
            (0, 5.6, -7.74, 0.94, 0.92),
            (0, 5.91, -9.08, 0.71, 0.67),
            (0, 6.69, -10.26, 0.55, 0.54),
            (0, 7.82, -11.18, 0.439, 0.42),
            (0, 9.74, -11.83, 0.25, 0.24),
            (0, 10.63, -11.92, 0.053, 0.076),
        ],
        3,
    )
    binds = [
        influence("Body", "Tail", smooth(-5.87, -7.36, z))
        if z > -8.67
        else influence("Tail", "Fan", smooth(-8.71, -10.64, z))
        for z in path[:, 2]
    ]
    s.sweep(path, "483743", binds, n=16, width=0.54)
    for j in range(7):
        i = 3 + 2 * j
        x, y, z, w, h = path[i]
        rise = unit(path[i + 1, :3] - path[i - 1, :3])
        out = np.cross(rise, -X)
        spine = []
        for v, thick in ((-0.52, 0.089), (-0.28, 0.32), (0.096, 0.398), (0.46, 0.24), (0.97, 0.05)):
            center = np.array([0, y, z]) + out * h * (0.71 + 0.56 * sin((v + 0.55) * 2.09)) + v * rise
            spine.append([*center, w * 1.14 * thick * 2.4, h * thick])
        s.sweep(
            spine,
            tints("49373a 815b45 b7916d e4cc97 f5deac"),
            [binds[i]] * len(spine),
            n=10,
            swatch=1,
            width=0.3,
            length=0.33,
        )


def lens(s, side):
    # A raking, shaded aperture. The amber pupil sits below the superciliary
    # crest and never protrudes through the rim, even with a half-closed lid.
    at, axis = orbit(side)
    across = unit(np.cross(Y, axis))
    up = np.cross(axis, across)
    theta = np.linspace(0, TAU, 29)[None, :]
    u, v = cos(theta), sin(theta)
    for rim, rows, colors in [
        (
            False,
            [
                (0.031, 0.4, 0.21),
                (0.125, 0.36, 0.145),
                (0.175, 0.266, 0.115),
                (0.181, 0.231, 0.112),
                (0.198, 0.163, 0.102),
                (0.21, 0.119, 0.075),
                (0.214, 0.016, 0.025),
            ],
            "18202b 1b1c27 583825 98552e b87b43 201724 0e1119",
        ),
        (
            True,
            [
                (-0.18, 0.711, 0.463),
                (0.127, 0.69, 0.395),
                (0.292, 0.56, 0.295),
                (0.32, 0.49, 0.223),
                (0.274, 0.43, 0.165),
                (0.198, 0.392, 0.142),
                (0.139, 0.354, 0.129),
            ],
            "624e45 9d744e ad8759 734535 40262e 211820 12151b",
        ),
    ]:
        depth, width, height = np.array(rows).T[:, :, None]
        if rim:
            height = height * (1 - 0.37 * u * u)
            depth = depth + 0.032 * v - 0.128 * u * u
        pos = (
            at
            + axis * depth[..., None]
            + across * (width * u)[..., None]
            + up * (height * v - 0.068 * u * side)[..., None]
        )
        s.grid(
            pos,
            tints(colors) * (0.94 - 0.32 * v + 0.077 * sin(11 * theta))[..., None],
            "Head",
            swatch=0 if rim else 3,
            width=0.29,
            length=0.36,
            caps=not rim,
        )
    s.oval(
        at + axis * 0.206 + up * 0.041 - across * 0.054,
        (0.028, 0.02, 0.026),
        "bdd8eb",
        "Head",
        3,
        n=8,
        rings=4,
    )
    a = np.linspace(-1.49, 1.49, 13)[:, None]
    fold = np.linspace(0.72, 2.15, 11)[None, :]
    pos = (
        at
        + across * (0.419 * sin(a))[..., None]
        + (0.289 * cos(a))[..., None] * (cos(fold)[..., None] * axis + sin(fold)[..., None] * up)
    )
    s.grid(pos, "413038", "LidL" if side == -1 else "LidR", length=0.19, width=0.27)


def face(s):
    # Double-curved beak with a separate moving mandible. The dark slot
    # at the closure is edged by two strips of flexible buccal tissue.
    skull = [
        (0, 5.74, 7.21, 1.46, 1.31),
        (0, 5.77, 8.22, 1.79, 1.69),
        (0, 5.46, 9.34, 1.58, 1.41),
        (0, 5.19, 10.16, 1.368, 1.021),
        (0, 4.85, 11.17, 1.02, 0.77),
        (0, 4.32, 12.87, 0.681, 0.423),
        (0, 3.99, 13.79, 0.37, 0.25),
        (0, 3.66, 14.39, 0.154, 0.16),
        (0, 3.32, 14.49, 0.036, 0.08),
    ]
    s.sweep(skull, "775844", "Head", n=24, detail=4, swatch=1)
    jaw = [
        (0, 5.04, 7.88, 0.81, 0.53),
        (0, 4.62, 8.64, 1.39, 1.08),
        (0, 4.21, 9.98, 1.24, 0.72),
        (0, 3.944, 11.18, 0.928, 0.421),
        (0, 3.67, 12.87, 0.56, 0.295),
        (0, 3.477, 13.78, 0.31, 0.176),
        (0, 3.514, 14.16, 0.063, 0.086),
    ]
    s.sweep(jaw, "77553e", "Jaw", n=20, detail=3, swatch=2)
    s.sweep(
        [
            (0, 4.52, 9.46, 0.56, 0.3),
            (0, 4.5, 10.61, 0.6, 0.24),
            (0, 4.36, 11.2, 0.5, 0.21),
            (0, 4.06, 12.37, 0.3, 0.17),
            (0, 3.84, 12.95, 0.1, 0.08),
        ],
        "7a3832",
        "Jaw",
        n=14,
        detail=2,
    )
    for side in (-1, 1):
        # A hinged cheek folds over the attachment of the mandible.
        s.oval((side * 0.99, 4.767, 8.86), (0.707, 0.974, 1.18), "493847", "Head", n=20, rings=13)
        s.sweep(
            [
                (side * 1.35, 5.19, 8.18, 0.291, 0.737),
                (side * 1.53, 4.754, 9.12, 0.288, 0.626),
                (side * 1.454, 4.529, 9.75, 0.143, 0.392),
                (side * 1.106, 4.381, 10.77, 0.112, 0.176),
                (side * 0.83, 4.183, 11.54, 0.063, 0.079),
            ],
            tints("534046 634445 784934 87543a c17c52"),
            "Head",
            n=15,
            swatch=2,
            width=0.56,
            length=0.49,
        )
        for i in range(5):
            z = 8.36 + 0.34 * i
            y = 4.49 - 0.084 * i
            x = 1.39 + 0.16 * sin(0.87 * i)
            s.sweep(
                [
                    (side * (x + 0.076), y + 0.25, z, 0.21, 0.28),
                    (side * x, y - 0.135, z - 0.095, 0.22, 0.276),
                    (side * (x - 0.21), y - 0.471, z - 0.268, 0.21, 0.26),
                    (side * (x - 0.58), y - 0.632, z - 0.38, 0.08, 0.12),
                ],
                tints("35293a 70503c 75513e 332834"),
                "Jaw",
                swatch=2,
                width=0.31,
                length=0.62,
            )
        lens(s, side)
        for j in range(4):
            z = 9.47 - 0.59 * j + 0.09 * cos(2.6 * j + side)
            top = 6.61 + 0.239 * j + 0.188 * sin(2.59 * j)
            x = (1.284 + 0.161 * j) * side
            points = [
                (x * 0.61, top + 0.41, z + 0.18, 0.546, 0.72),
                (x * 0.926, top - 0.016, z, 0.604, 0.69),
                (x * 1.24, top - 0.45, z - 0.28, 0.397, 0.58),
                (x * 1.31, top - 1.14, z - 0.62, 0.284, 0.394),
                (x * 1.26, top - 1.43, z - 1.37, 0.156, 0.169),
                (x * 1.18, top - 1.53, z - 1.78, 0.049, 0.037),
            ]
            s.sweep(
                points,
                tints("956845 bca273 aa7852 795243 5a3b35 342636"),
                "Head" if j < 2 else "Neck",
                n=14,
                swatch=1,
                width=0.57,
                length=0.79,
            )
        for i in range(4):
            x = side * (1.017 - 0.117 * i)
            z = 11.32 + 0.41 * i
            y = 5.056 - 0.17 * i
            s.oval([x * 0.987, y, z], [0.086, 0.13 - 0.013 * i, 0.191], "a36846", "Head", 2)
            s.oval([x * 1.036, y - 0.031, z], [0.076, 0.086 - 0.013 * i, 0.138], "231b24", "Head", 3)
        s.sweep(
            [
                (side * 0.91, 6.83, 8.81, 0.331, 0.69),
                (side * 1.32, 6.31, 9.43, 0.317, 0.553),
                (side * 1.36, 5.85, 9.98, 0.259, 0.297),
                (side * 1.08, 5.61, 10.72, 0.235, 0.24),
                (side * 0.91, 5.17, 11.83, 0.158, 0.19),
                (side * 0.49, 4.57, 13.35, 0.102, 0.123),
                (side * 0.17, 4.12, 14.01, 0.026, 0.051),
            ],
            "bd9766",
            "Head",
            n=14,
            detail=3,
            swatch=1,
            width=0.47,
            length=0.82,
        )
        for j in range(4):
            z = 10.06 + j * 0.355
            x = side * (1.102 - 0.124 * j)
            y = 4.021 - 0.115 * j
            s.sweep(
                [
                    (x, y, z, 0.14, 0.217),
                    (x * 1.11, y - 0.27, z + 0.08, 0.113, 0.161),
                    (x * 0.89, y - 0.65, z - 0.101, 0.123, 0.098),
                    (x * 0.82, y - 0.83, z - 0.32, 0.047, 0.037),
                ],
                tints("3e2832 683932 9e593e bd834f"),
                "Jaw",
                swatch=2,
                n=8,
                width=0.26,
                length=0.34,
            )


def export():
    bones = rig()
    s = Surface(list(bones))
    haunches(s)
    tail(s)
    limbs(s, bones)
    face(s)
    for _, normals, _, _, _, _, _ in s.chunks:
        if np.max(abs(np.linalg.norm(normals, axis=1) - 1)) > 1e-5:
            raise ValueError("collapsed ridgeback surface")
    return pack_animal(
        "Ice ridgeback",
        "Ridgeback skin",
        bones,
        s,
        animate,
        STRIDE,
        (("Idle", 3.13), ("Walk", 1.0), ("Attack", 0.92), ("Threat", 1.0)),
        held=("Threat",),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(export())
