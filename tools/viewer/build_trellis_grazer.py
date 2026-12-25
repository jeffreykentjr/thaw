"""Author the Nansen grazer in glTF space, Y up and forward along positive Z.

    .venv/bin/python tools/viewer/build_trellis_grazer.py OUTPUT.glb

The same joint centers define the body contours, bind pose and gait. No
outside geometry, textures, animation or modeling software are needed.
"""

import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from optimize_glb_png import pack_glb

STRIDE = 7.2
STANCE = 0.60
TILE = 512
GUTTER = 4
PI = np.pi
TAU = PI * 2
sin, cos = np.sin, np.cos
X, Y, Z = np.eye(3)


def unit(v):
    return v / np.maximum(1.0e-10, np.linalg.norm(v, axis=-1, keepdims=True))


def smooth(lo, hi, x):
    u = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def pigment(hexcode):
    return (np.array(list(bytes.fromhex(hexcode))) / 255.0) ** 2.2


def mix(a, b, amount):
    return a + (b - a) * np.asarray(amount)[..., None]


def atlas(tile=TILE):
    """Four padded swatches, each with its own color, roughness and relief.

    The first coordinate wraps a limb or a plate. The second runs along it.
    The half-lapped scales vary within and among rows. The shells have radial
    growth lines, polished crests and a darker worn edge near each joint.
    """
    size = tile
    rng = np.random.default_rng(1627)
    u, v = np.meshgrid(np.arange(size) / size, np.arange(size) / size)

    def noise(n):
        field = rng.standard_normal((n, n)).astype("f")
        field = np.tile(field, (3, 3))
        image = Image.fromarray(field).resize((3 * size, 3 * size), Image.Resampling.BICUBIC)
        return np.array(image)[size : 2 * size, size : 2 * size]

    clouds, grain, grit = noise(8), noise(35), noise(103)
    # Soft polygonal tubercles, with a dark valley and a narrow lifted rim.
    s, t = 29 * u + 0.18 * clouds + 0.053 * grain, 23 * v + 0.24 * clouds
    nearest = runner = np.full_like(u, 10.0)
    tone = np.zeros_like(u)
    seeds = rng.random((23, 29, 3))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            x, y = np.floor(s) + i, np.floor(t) + j
            r = seeds[y.astype(int) % 23, x.astype(int) % 29]
            d = (x + 0.16 + 0.68 * r[..., 0] - s) ** 2 + (y + 0.16 + 0.68 * r[..., 1] - t) ** 2
            tone = np.where(d < nearest, r[..., 2] - 0.5, tone)
            runner = np.minimum(runner, np.maximum(nearest, d))
            nearest = np.minimum(d, nearest)
    gap = np.sqrt(runner) - np.sqrt(nearest)
    scales = smooth(0.01, 0.16, gap) - 0.45 * nearest
    whorls = 2 * PI * (7.0 * u + 1.1 * cos(4 * PI * v) + 0.2 * clouds + 0.044 * grain)
    mineral = sin(whorls) + 0.42 * sin(2.0 * whorls) + 0.22 * sin(5.0 * whorls)
    traces = sin(37 * TAU * v + 1.1 * sin(9 * TAU * u) + clouds)
    growth = 0.47 * cos(11 * TAU * v + 0.55 * clouds) + 0.24 * traces
    relief = [
        0.65 * scales + 0.035 * grit + 0.064 * grain,
        0.24 * mineral + 0.075 * growth + 0.047 * grit + 0.1 * clouds,
        0.32 * growth + 0.13 * cos(23 * TAU * u + clouds) + 0.056 * grit,
        0.012 * grain,
    ]
    albedo = [
        0.77 + 0.16 * scales + 0.036 * clouds + 0.04 * grain + 0.16 * tone + 0.022 * grit,
        0.84 + 0.065 * mineral + 0.045 * clouds + 0.035 * growth + 0.012 * grit,
        0.83 + 0.058 * clouds + 0.06 * growth + 0.034 * grit,
        0.98 + 0.007 * grain,
    ]
    tiles = [[], [], []]
    for i, (height, light) in enumerate(zip(relief, albedo)):
        # Align the normal field with the authored atlas axes.
        dy, dx = np.gradient(height)
        normal = unit(np.stack((-1.25 * dx, -1.25 * dy, np.ones_like(dx)), -1))
        rough = [0.77, 0.56, 0.57, 0.16][i] - 0.21 * height + 0.028 * grain
        unlit = np.stack((light + 0.013 * clouds, light, light - 0.013 * clouds), -1)
        if i == 1:
            # Interrupted growth stains, faint metallic freckling, pits and
            # pale chips at the oldest folds of each plate.
            stain = smooth(0.56, 1.74, clouds + 0.48 * grain + 0.2 * grit)
            fleck = smooth(1.05, 1.54, 0.65 * grain + 0.76 * grit - 0.23 * clouds)
            split = smooth(0.15, 0.0, gap) * smooth(0.47, 1.25, grain - 0.23 * clouds)
            unlit = mix(unlit, np.array([0.89, 0.72, 0.41]), 0.55 * stain)
            unlit = mix(unlit, np.array([1.0, 0.97, 0.84]), 0.65 * fleck)
            unlit *= (1.0 - 0.33 * split)[..., None]
            rough += 0.22 * split + 0.13 * stain
        orm = np.stack((np.ones_like(rough), rough, np.zeros_like(rough)), -1)
        for grid, data in zip(tiles, (unlit, orm, normal * 0.5 + 0.5)):
            border = (GUTTER, GUTTER)
            grid.append(np.pad(data, (border, border, (0, 0)), mode="wrap"))

    for grid in tiles:
        pixels = np.block(
            [[g.transpose(2, 0, 1) for g in grid[:2]], [g.transpose(2, 0, 1) for g in grid[2:]]]
        ).transpose(1, 2, 0)
        image = Image.fromarray(np.uint8(np.clip(255 * pixels + 0.5, 0, 255)))
        stream = BytesIO()
        image.save(stream, format="PNG", compress_level=5)
        yield stream.getvalue()


def influence(a, b=None, w=0.0):
    return {a: 1.0} if b is None else {a: 1.0 - w, b: w}


def interpolate(points, subdivisions):
    """Cubic sections with one-sided derivatives at the two ends."""
    p = np.asarray(points, dtype=float)
    t = np.arange(subdivisions) / subdivisions
    t = t[None, :, None]
    tangent = np.gradient(p, axis=0)
    q = (
        p[:-1, None] * (1 - t) ** 2 * (1 + 2 * t)
        + p[1:, None] * t**2 * (3 - 2 * t)
        + tangent[:-1, None] * t * (1 - t) ** 2
        - tangent[1:, None] * t**2 * (1 - t)
    )
    return np.concatenate((q.reshape(-1, p.shape[1]), p[-1:]))


class Surface:
    """A continuous ring loft carries color, tangent space and up to four bones."""

    def __init__(self, joints, tile=TILE):
        self.joints = joints
        self.tile = tile
        self.count = 0
        self.chunks = []
        self.triangles = []

    def grid(self, p, color, part, swatch=0, length=1.0, width=1.0, start=0.0, caps=True):
        rows, cols, _ = p.shape
        # Duplicate the UV seam, keeping position and frame identical.
        p[:, -1] = p[:, 0]
        du = np.gradient(p, axis=1)
        du[:, 0] = du[:, -1] = (p[:, 1] - p[:, -2]) * 0.5
        dv = np.gradient(p, axis=0)
        normal = unit(np.cross(du, dv))
        tangent = np.concatenate((unit(du), np.ones((rows, cols, 1))), axis=-1)
        if isinstance(color, str):
            color = pigment(color)
        colors = np.broadcast_to(color, p.shape)
        u, v = np.meshgrid(np.linspace(0, width, cols), np.linspace(start, start + length, rows))
        atlas_size = 2 * (self.tile + 2 * GUTTER)
        uv = (np.stack((u, v), -1) * self.tile + GUTTER) / atlas_size + 0.5 * np.array([swatch % 2, swatch // 2])
        if isinstance(part, str):
            part = [influence(part)] * rows
        joints = np.zeros((rows, cols, 4), dtype=np.uint16)
        weights = np.zeros((rows, cols, 4))
        for j, links in enumerate(part):
            for i, (bone, weight) in enumerate(links.items()):
                joints[j, :, i] = self.joints.index(bone)
                weights[j, :, i] = weight
        indices = np.arange(rows * cols).reshape(rows, cols) + self.count
        a = indices[:-1, :-1].ravel()
        faces = np.vstack((np.stack((a, a + 1, a + cols), -1), np.stack((a + cols + 1, a + cols, a + 1), -1)))
        # Cap both poles. Never use a zero-radius row of coincident vertices.
        edges = (indices[0, :-1][::-1], indices[-1, :-1]) if caps else ()
        for edge in edges:
            cap = np.stack((np.full(cols - 3, edge[0]), edge[1:-1], edge[2:]), -1)
            faces = np.vstack((faces, cap))
        self.triangles.append(faces)
        self.chunks.append(
            [a.reshape(-1, a.shape[-1]) for a in (p, normal, tangent, colors, uv, joints, weights)]
        )
        self.count += rows * cols

    def sweep(self, rings, color, part, n=12, ref=X, swatch=0, detail=1, **kw):
        # Each section gives a center and two radii. A perpendicular frame
        # follows the spine for free curves such as the horns and head ridges.
        data = interpolate(rings, detail) if detail > 1 else np.asarray(rings, dtype=float)
        c = data[:, :3]
        direction = unit(np.gradient(c, axis=0))
        b = unit(np.cross(direction, ref))
        a = np.cross(b, direction)
        angle = np.linspace(0, TAU, n + 1)[None, :, None]
        p = (
            c[:, None]
            + (a * data[:, 3:4])[:, None] * np.cos(angle)
            + (b * data[:, 4:5])[:, None] * np.sin(angle)
        )
        self.grid(p, color, part, swatch, **kw)

    def oval(self, center, radii, color, joint, swatch=0, n=10, rings=6, **kw):
        x, y, z = center
        a, b, c = radii
        profile = [(x, y, z + c * sin(t), a * cos(t), b * cos(t)) for t in np.linspace(-1.51, 1.51, rings)]
        self.sweep(profile, color, joint, n=n, swatch=swatch, **kw)


# Hoof placements are in model units. Staggered footfalls keep two or
# three legs supporting the animal at all times in the walking loop.
LEGS = (("RL", -1, False, 0.0), ("FL", -1, True, 0.25), ("RR", 1, False, 0.5), ("FR", 1, True, 0.75))


def orbit(side):
    return np.array([side * 1.756, 5.306, 11.37]), unit(np.array([side, 0.06, 0.49]))


def skeleton():
    bones = {}

    def add(name, parent, xyz):
        bones[name] = (parent, np.array(xyz, dtype=float))

    add("Body", None, (0, 4.6, 0))
    add("Neck", "Body", (0, 5.1, 5.3))
    add("Head", "Neck", (0, 5.2, 9.1))
    add("Jaw", "Head", (0, 3.98, 11.3))
    add("Tail", "Body", (0, 4.55, -6.6))
    add("Fan", "Tail", (0, 3.5, -9.5))
    for side, name in ((-1, "L"), (1, "R")):
        add("Lid" + name, "Head", orbit(side)[0])
        add("Pinna" + name, "Head", (side * 1.7, 5.3, 9.7))
        add("Rake" + name, "Jaw", (side * 0.88, 3.05, 13.43))
    for label, side, front, _ in LEGS:
        z = 4.73 if front else -4.91
        add("Upper" + label, "Body", (side * 2.83, 4.65, z))
        add("Lower" + label, "Upper" + label, (side * 3.37, 2.86, z + (-1.49 if front else 1.58)))
        add("Hock" + label, "Lower" + label, (side * 3.58, 1.32, z + (0.37 if front else -0.60)))
        add("Foot" + label, "Hock" + label, (side * 3.64, 0.55, z + (0.20 if front else -0.10)))
    return bones


def quat(axis, a):
    return np.column_stack((axis * sin(a / 2)[:, None], cos(a / 2)))


def mul(a, b):
    v, w = a[:, :3], a[:, 3:]
    p, q = b[:, :3], b[:, 3:]
    return np.column_stack((v * q + p * w + np.cross(v, p), w * q - np.sum(v * p, axis=1, keepdims=True)))


def inverse(q):
    return q * [-1, -1, -1, 1]


def rotate(q, v):
    return v + 2 * np.cross(q[:, :3], np.cross(q[:, :3], v) + q[:, 3:] * v)


def between(a, b):
    u, v = unit(a), unit(b)
    return unit(np.column_stack((np.cross(u, v), 1.0 + v @ u)))


def solve_leg(bones, label, front, hip, ankle, swing, curl, parent):
    """Solve the elbow or stifle from a wrist above a planted sole."""
    h, k, j, f = (bones[name + label][1] for name in ("Upper", "Lower", "Hock", "Foot"))
    # At toe-off, unfold the hock, then tuck it back underneath the body.
    hoof = quat(X, curl)
    hock = quat(X, swing * (0.55 if front else -0.61))
    wrist = ankle + rotate(hock, j - f)
    a, b = np.linalg.norm(k - h), np.linalg.norm(j - k)
    to = wrist - hip
    dist = np.linalg.norm(to, axis=1, keepdims=True)
    if np.any(dist > a + b):
        raise ValueError(f"{label} target exceeds leg extension")
    axis = unit(to)
    bend = unit((k - h) - (axis @ (k - h))[:, None] * axis)
    along = (a * a - b * b + dist * dist) / (2.0 * dist)
    knee = hip + axis * along + bend * np.sqrt(a * a - along * along)
    upper = between(k - h, knee - hip)
    lower = between(j - k, wrist - knee)
    return {
        "Upper" + label: mul(inverse(parent), upper),
        "Lower" + label: mul(inverse(upper), lower),
        "Hock" + label: mul(inverse(lower), hock),
        "Foot" + label: mul(inverse(hock), hoof),
    }


def animate(bones, clip, t):
    a = t * TAU
    walk = clip == "Walk"
    feeding = clip == "Feed"
    if walk:
        # Shift the barrel away from each lifting pair. The high point
        # follows the passing leg, the low point is just after touchdown.
        pitch = -0.026 * cos(2 * a)
        roll = 0.055 * sin(a + 0.2)
        yaw = 0.036 * cos(a)
        delta = np.column_stack((0.19 * sin(a + 0.45), -0.116 * cos(2 * a - 0.54), 0.042 * sin(2 * a)))
        nod, turn = 0.044 * sin(2 * a + 0.6), 0.038 * sin(a + 0.7)
    elif feeding:
        pitch = 0.024 + 0.006 * cos(a * 2)
        roll = 0.019 * sin(a)
        yaw = -0.044 * sin(a + 0.7)
        delta = np.column_stack((0.038 * sin(a), -0.046 + 0.045 * cos(2 * a), 0.145 + 0.06 * sin(2 * a)))
        nod, turn = 0.204 + 0.035 * sin(2 * a + 0.3), 0.074 * sin(a)
    else:
        pitch = 0.009 * cos(a)
        roll = 0.018 * sin(a)
        yaw = 0.009 * sin(a)
        delta = np.column_stack((0.08 * sin(a), 0.065 * sin(a + 0.4), 0.028 * cos(a)))
        nod, turn = -0.046 + 0.028 * sin(a + 0.7), 0.096 * sin(a)
    root = mul(mul(quat(Z, roll), quat(Y, yaw)), quat(X, pitch))
    # Counter-rotate the skull relative to the nape. The jaw and each
    # feeding comb articulate separately from the nod.
    rot = {
        "Body": root,
        "Neck": mul(quat(X, nod), quat(Y, turn)),
        "Head": mul(
            quat(X, (-0.055 + 0.03 * cos(a * 2.0)) if feeding else -0.47 * nod + 0.025 * cos(a)),
            quat(Z, -0.46 * roll),
        ),
        "Jaw": quat(X, (0.025 + 0.078 * (0.5 + 0.5 * sin(4 * a))) if feeding else 0.014 + 0.013 * sin(a)),
        "Tail": mul(quat(Y, 0.29 * sin(a - 0.2)), quat(X, 0.065 * sin(2 * a + 0.7))),
        "Fan": mul(quat(Y, 0.32 * sin(a - 1.03)), quat(X, 0.13 * sin(2 * a - 0.27))),
    }
    for sign, suffix in ((-1, "L"), (1, "R")):
        # A quick blink and slower reopening. The walk only squints into
        # the wind, so repeated strides do not force a metronomic blink.
        when = (0.64 if feeding else 0.36) + 0.005 * sign
        blink = smooth(when - 0.042, when, t) * (1.0 - smooth(when, when + 0.067, t))
        close = 0.041 * (1.0 + sin(2 * a)) + (0.0 if walk else 1.56) * blink
        rot["Lid" + suffix] = quat(unit(np.cross(Y, orbit(sign)[1])), close)
        twitch = 0.19 * (0.5 + 0.5 * cos(a - sign * 1.33)) ** 12
        rot["Pinna" + suffix] = mul(
            quat(Y, sign * (twitch + 0.06 * sin(2 * a))), quat(Z, sign * (0.09 * sin(a + 0.7) + twitch))
        )
        rot["Rake" + suffix] = quat(Y, sign * (0.11 if feeding else 0.026) * sin((4 if feeding else 2) * a))
    origin = bones["Body"][1]
    for label, side, front, offset in LEGS:
        center = bones["Upper" + label][1]
        foot = bones["Foot" + label][1]
        hip = origin + delta + rotate(root, center - origin)
        phase = (t - offset) % 1.0 if walk else np.zeros_like(t)
        u = np.maximum(0.0, (phase - STANCE) / (1.0 - STANCE))
        # Foot speed in stance exactly cancels the root's public travel.
        # The cubic swing joins it with continuous velocity at both ends.
        step = STRIDE * (0.5 * STANCE - phase + u * u * (3 - 2 * u)) if walk else t * 0.0
        swing = sin(PI * u) ** 2
        ankle = foot + np.column_stack((side * 0.25 * swing, 1.26 * swing, step))
        rot.update(solve_leg(bones, label, front, hip, ankle, swing, 0.39 * sin(TAU * u) * sin(PI * u), root))
    return origin + delta, rot


def barrel(mesh):
    # The profile is deepest under the shoulder and rises toward the hips.
    # Keep the flank soft between the haunch masses and the ventral folds.
    sections = interpolate(
        [
            (-8.20, 4.3, 0.36, 0.37),
            (-7.33, 4.18, 2.02, 1.48),
            (-5.9, 4.31, 2.90, 2.06),
            (-4.4, 4.44, 3.26, 2.35),
            (-2.3, 4.43, 3.29, 2.12),
            (0, 4.58, 3.61, 2.35),
            (2.23, 4.77, 3.81, 2.69),
            (4.67, 4.85, 3.63, 2.82),
            (6.11, 4.88, 2.99, 2.49),
            (7.7, 4.62, 1.94, 1.77),
            (8.5, 4.83, 1.73, 1.67),
            (9.64, 4.9, 1.48, 1.34),
        ],
        3,
    )
    z, cy, w, h = sections.T[:, :, None]
    a = np.linspace(-PI / 2, 1.5 * PI, 33)[None, :]
    ribs = sin(z * 3.7 + sin(a) * 2.8) * 0.046
    w = w + ribs * (1 - smooth(0.65, 0.9, abs(sin(a))))
    p = np.stack((w * cos(a), cy + h * sin(a), z + 0 * a), -1)
    warm = smooth(0.48, 0.92, -sin(a) + 0.051 * cos(2 * z))
    skin = mix(pigment("354453"), pigment("cfa87e"), warm)
    shade = 1.0 - 0.42 * smooth(-0.11, 0.56, sin(a)) - 0.25 * smooth(0.6, 0.96, -sin(a))
    skin *= shade[..., None]
    neck = smooth(4.5, 7.95, z[:, 0])
    mesh.grid(p, skin, [influence("Body", "Neck", w) for w in neck])
    # Pleats run back along the throat. Their warm edges catch side light
    # when the animal bends down to scrape a colony.
    for j in range(4):
        z = 6.72 + 0.56 * j
        r = 2.62 - 0.19 * j
        arc = np.linspace(-PI + 0.1, -0.1, 15)
        lip = np.array(
            [
                pigment(c)
                for c in [
                    "293b48",
                    "453f40",
                    "674d42",
                    "9b6a42",
                    "ba894f",
                    "a27e53",
                    "927051",
                    "553d36",
                    "393641",
                    "2b3543",
                    "2e3946",
                    "293b48",
                ]
            ]
        )
        mesh.sweep(
            [
                (
                    (r + 0.034 * sin(19 * a + j)) * cos(a),
                    4.98 + (r - 0.46) * sin(a),
                    z + 0.28 * cos(2 * a),
                    0.33,
                    0.44 + 0.06 * sin(11 * a),
                )
                for a in arc
            ],
            lip[None],
            "Neck",
            n=11,
            ref=Z,
            length=0.67,
            width=0.46,
        )


def shell(mesh):
    # On each arched plate, grow a broad curved rim over a recessed next
    # layer. Change the length and roll angle of each flank independently.
    # The big mantle wraps the shoulder. The tail plates curl close.
    profiles = (
        # back, width, crown, lower edge, length, crown spike, sweep, staining
        (-6.72, 3.43, 6.77, 3.64, 1.28, 0.47, 0.36, "54737a"),
        (-4.77, 3.93, 7.20, 3.54, 1.53, 0.79, 1.07, "57918c"),
        (-2.71, 4.12, 7.46, 3.00, 1.72, 0.54, 0.71, "638e89"),
        (-0.29, 4.28, 7.83, 3.27, 1.65, 1.06, 0.44, "508a88"),
        (1.79, 4.57, 8.19, 3.58, 1.82, 1.48, 0.97, "519886"),
        (4.35, 4.73, 8.60, 4.06, 2.02, 1.81, 1.28, "66a38d"),
        (6.03, 3.69, 7.92, 4.51, 1.49, 0.81, 0.76, "69948a"),
    )
    # depth, longitudinal position, pigment. The return lip is just behind
    # the ridge and catches the strongest light as the back rolls.
    section = [
        (-0.56, 0.72, "182935"),
        (-0.76, 0.0, "102539"),
        (-0.55, -0.66, "152436"),
        (-0.38, -0.87, "3b3334"),
        (-0.27, -0.93, "6e5036"),
        (-0.17, -0.988, "a36e43"),
        (-0.05, -1.0, "dba45c"),
        (0.065, -0.979, "f5cb7c"),
        (0.17, -0.91, "dac78d"),
        (0.245, -0.83, "5d816c"),
        (0.215, -0.73, "3d655c"),
        (0.286, -0.64, "79a482"),
        (0.31, -0.51, "708977"),
        (0.35, -0.46, "66917b"),
        (0.375, -0.32, "659886"),
        (0.39, -0.19, "76b394"),
        (0.46, -0.11, "84b797"),
        (0.44, 0.03, "629884"),
        (0.32, 0.22, "487a71"),
        (0.24, 0.34, "355966"),
        (0.12, 0.52, "304f60"),
        (0.03, 0.60, "2a4958"),
        (-0.12, 0.79, "213643"),
        (-0.28, 0.9, "192839"),
        (-0.41, 0.89, "182535"),
        (-0.56, 0.72, "182935"),
    ]
    d, f = np.array([v[:2] for v in section]).T[:, None, :]
    colors = np.array([pigment(v[-1]) for v in section])[None]
    side = np.linspace(-1.0, 1.0, 37)[:, None]
    s = abs(side)
    for index, (center, half, crown, low, length, height, angle, tint) in enumerate(profiles):
        arc = side * 1.69
        wear = sin(4.2 * side + index * 1.5) + 0.28 * sin(13.0 * side + index)
        shoulder = np.exp(-(((s - 0.52) / 0.23) ** 2))
        # Roll the edges under the carapace, tapering toward a rounded tip.
        # Alternate concave and convex growth fronts. One end is often a
        # little shorter or scuffed from a lifetime of scraping rock.
        rim = smooth(0.72, 0.99, s)
        decay = 0.97 * smooth(0.80, 1.0, s)
        cap = np.sqrt(1.0 - decay**2)
        ripple = 0.086 * sin(22 * s + 0.7 * index) + 0.045 * sin(29 * side + 0.73 * index)
        chip = np.exp(-(((side - 0.64 * sin(3.42 * index + 0.4)) / 0.086) ** 2))
        relief = (0.5 * np.exp(-s * s * 80) + 0.19 * shoulder + ripple * 0.61) * (1.0 - f * f)
        beading = np.exp(-(((f + 0.61) / 0.17) ** 2)) * (0.18 + 0.09 * cos(28.0 * side + 0.77 * index))
        depth = cap * (d * (1.47 + 0.27 * s) + relief - 0.11 * chip + beading)
        x = half * sin(arc) + (depth + 0.085 * wear - 0.18 * rim) * sin(arc)
        y = crown - (crown - low) * (1.0 - cos(arc)) / 1.12
        y = y + depth * cos(arc) + (0.16 * wear - 0.24 * angle) * s + ripple * 0.7
        y += cap * (-0.57 * f + (0.15 + 0.17 * angle) * shoulder)
        z = center + angle * (0.75 * shoulder - 0.65 * rim) + s * 0.27 + 0.20 * wear * s
        z = z + cap * (f * length * (1.0 - 0.24 * rim) + ripple + 0.24 * chip * smooth(-0.58, -1.0, f))
        coat = mix(colors, pigment(tint), 0.41 * smooth(-0.93, -0.32, f))
        lichen = 0.71 * np.exp(-(((s - 0.45 - 0.05 * wear) / 0.16) ** 2)) * smooth(0.22, -0.55, f)
        coat = mix(coat, pigment("bad492"), lichen)
        wear_band = smooth(-0.55, -0.88, f) * chip
        coat = mix(coat, pigment("fad8a0"), 0.52 * wear_band)
        # Copper at the raised edge fades into a dark belt where the next
        # layer rubs against it. Break the color band on the oldest edges.
        belt = np.exp(-(((f + 0.63 + 0.025 * wear) / 0.13) ** 2))
        band = belt * (0.79 + 0.18 * sin(18.0 * s + 0.67 * index) - 0.34 * chip)
        coat = mix(coat, pigment("e8a653"), band)
        coat *= (1.0 - 0.56 * np.exp(-(((f + 0.45) / 0.081) ** 2)))[..., None]
        coat *= (1.0 - 0.37 * smooth(0.66, 0.82, s))[..., None]
        coat *= (1.12 + 0.13 * wear + 0.15 * cos(23 * s) - 0.38 * s + 0.09 * cos(index * 1.78))[..., None]
        coat *= (1.0 - 0.52 * rim[..., None]) * (1.0 - 0.34 * smooth(0.34, 0.80, f)[..., None])
        anchors = [influence("Body", "Neck", 0.24 if index == 6 else 0.0)] * len(s)
        mesh.grid(
            np.stack((x, y, z), -1),
            coat,
            anchors,
            swatch=1,
            start=0.03 * (index % 4),
            length=0.89,
            width=0.89 + 0.027 * (index % 4),
        )
        # The spine is a fluted growth rising out of the shield. Low ridges
        # at both ends give way to the high curved shoulder fin.
        crown_x = 0.097 * sin(index * 1.26)
        swept = 0.81 + height * 0.42
        blade = [
            (crown_x, crown + 0.12, center + 0.7, 0.23, 0.19),
            (0, crown + 0.68, center + 0.36, 0.52, 0.73),
            (0, crown + 1.0, center - 0.10, 0.51, 0.91),
            (0, crown + 1.16 + height * 0.18, center - 0.53, 0.44, 0.82),
            (crown_x, crown + 1.22 + height * 0.31, center - 0.78 * swept, 0.36, 0.58),
            (crown_x, crown + 1.23 + height * 0.47, center - 1.01 * swept, 0.28, 0.41),
            (crown_x * 2, crown + 1.24 + height * 0.64, center - 1.17 * swept, 0.15, 0.24),
            (crown_x * 3, crown + 1.23 + height * 0.72, center - 1.25 * swept, 0.041, 0.068),
        ]
        color = np.array(
            [pigment(v) for v in ["193146", "254854", tint, "599688", "759379", "ad8a62", "e4b570", "f1deaa"]]
        )
        mesh.sweep(blade, color[:, None], anchors[:8], n=13, swatch=2, width=0.64, length=0.68)


def tail(mesh):
    points = interpolate(
        [
            (0, 4.63, -6.1, 1.71, 1.59),
            (0, 4.17, -7.8, 1.15, 0.96),
            (0, 3.67, -9.26, 0.72, 0.56),
            (0, 3.42, -10.47, 0.45, 0.38),
            (0, 3.51, -11.7, 0.20, 0.15),
        ],
        3,
    )
    binds = [
        influence("Body", "Tail", 1.0 - smooth(-7.85, -6.2, z))
        if z > -8.0
        else influence("Tail", "Fan", smooth(-8.81, -10.3, z))
        for z in points[:, 2]
    ]
    mesh.sweep(points, "4e665e", binds, n=14, width=0.39, length=0.53)
    for j in range(3):
        z = -8.35 - 0.89 * j
        y = 4.85 - 0.39 * j
        mesh.sweep(
            [
                (0, y - 0.35, z + 0.58, 1.05 - 0.16 * j, 0.36),
                (0, y, z, 0.89 - 0.16 * j, 0.48),
                (0, y + 0.33, z - 0.47, 0.56 - 0.12 * j, 0.26),
                (0, y + 0.41, z - 0.91, 0.055, 0.08),
            ],
            "668f83",
            "Tail" if j == 0 else "Fan",
            swatch=1,
            n=10,
            width=0.5,
            length=0.37,
        )
    for i in (-1, 0, 1):
        mesh.sweep(
            [
                (0, 3.5, -10.4, 0.16, 0.21),
                (i * 0.38, 3.54, -11.45, 0.38, 0.19),
                (i * 0.77, 3.77, -12.32, 0.31, 0.18),
                (i * 0.9, 3.9, -12.79 + abs(i) * 0.24, 0.04, 0.05),
            ],
            "d0a156" if i == 0 else "548684",
            "Fan",
            n=9,
            swatch=2,
            width=0.21,
            length=0.45,
        )


def leg(mesh, bones, label, side, front):
    upper, lower, hock, foot = [name + label for name in ("Upper", "Lower", "Hock", "Foot")]
    hip, knee, wrist, toe = (bones[n][1] for n in (upper, lower, hock, foot))
    # Vary the profile independently of the bone. Bulge forward on the
    # hindquarters and reverse the elbow in the front pair. A continuous
    # weighted skin joins thigh, calf, pastern and the soft heel.
    swell = 1.0 if front else 1.12
    rows = [
        (hip + np.array([-side * 0.48, 1.66, 0]), 0.78, 1.03, "26353f", "Body", upper, 0.18),
        (hip + np.array([-side * 0.18, 1.14, 0.07]), 1.27, 1.50, "304652", "Body", upper, 0.42),
        (hip + 0.59 * Y, 1.45, 1.68, "3b5660", "Body", upper, 0.70),
        (hip, 1.47, 1.72, "526965", "Body", upper, 0.87),
        (mix(hip, knee, 0.30), 1.38, 1.53, "5b6860", "Body", upper, 0.96),
        (mix(hip, knee, 0.57), 1.18, 1.24, "58615a", upper, lower, 0.06),
        (mix(hip, knee, 0.80), 0.98, 0.96, "525653", upper, lower, 0.25),
        (knee, 0.85, 0.88, "474d4b", upper, lower, 0.53),
        (mix(knee, wrist, 0.19), 0.86, 0.82, "343e46", upper, lower, 0.78),
        (mix(knee, wrist, 0.40), 0.77, 0.74, "39414b", upper, lower, 0.96),
        (mix(knee, wrist, 0.64), 0.62, 0.68, "614f48", lower, hock, 0.04),
        (mix(knee, wrist, 0.85), 0.56, 0.59, "ae865c", lower, hock, 0.28),
        (wrist, 0.58, 0.56, "c4a47a", lower, hock, 0.55),
        (mix(wrist, toe, 0.29), 0.55, 0.54, "70534a", lower, hock, 0.90),
        (mix(wrist, toe, 0.64), 0.52, 0.49, "36323c", hock, foot, 0.23),
        (toe, 0.60, 0.64, "24252d", hock, foot, 0.72),
        (toe - 0.29 * Y, 0.56, 0.53, "211e26", hock, foot, 0.96),
        (toe - 0.39 * Y, 0.42, 0.39, "2b2633", hock, foot, 1.0),
    ]
    a = np.linspace(0, TAU, 17)[None, :]
    c = np.array([r[0] for r in rows])
    w = np.array([r[1] for r in rows])[:, None]
    d = np.array([r[2] for r in rows])[:, None]
    muscle = 0.83 + 0.17 * swell + 0.048 * cos(3 * a + c[:, 1:2]) + 0.03 * cos(5 * a)
    # Follow the inclination of the bones into the fold. The joint profile
    # rounds into the elbow and bulges slightly on the outside of each leg.
    joint = np.exp(-(((np.arange(len(rows))[:, None] - 7.0) / 2.0) ** 2))
    outward = (0.18 + 0.21 * joint) * smooth(0.29, 0.96, cos(a) * side)
    x = c[:, 0:1] + (w * muscle + outward) * cos(a)
    bend = unit(np.gradient(c[:, 1:3], axis=0))
    y = c[:, 1:2] + 0.53 * d * bend[:, 1:2] * sin(a)
    z = c[:, 2:3] + (d * swell + 0.19 * joint) * sin(a)
    color = np.array([pigment(r[3]) for r in rows])[:, None]
    speck = 0.66 * joint * smooth(0.33, 0.95, cos(a) * side)
    color = mix(color, pigment("927355"), speck)
    color = color * (0.82 + 0.28 * cos(a) * side + 0.07 * cos(4 * a))[..., None]
    weights = [influence(a, b, t) for _, _, _, _, a, b, t in rows]
    mesh.grid(np.stack((x, y, z), -1), color, weights, width=0.6, length=0.54)
    # The outer muscle carries three tucked enamel ridges at the shoulder.
    for j in range(3):
        z = hip[2] + (0.85 - j * 0.66)
        xx = hip[0] + side * (1.31 - 0.11 * abs(1 - j))
        rise = (1 - j) * 0.13
        channels = [influence("Body", upper, t) for t in (0.44, 0.67, 0.85, 0.96, 0.98)]
        rings = [
            (xx - 0.36 * side, 5.86 + rise, z, 0.14, 0.35),
            (xx - 0.12 * side, 5.27 + rise, z, 0.26, 0.43),
            (xx + 0.07 * side, 4.83 + rise, z - 0.04, 0.22, 0.39),
            (xx + 0.14 * side, 4.51 + rise, z - 0.18, 0.16, 0.26),
            (xx + 0.10 * side, 4.21 + rise, z - 0.32, 0.055, 0.078),
        ]
        tint = np.array([pigment(v) for v in ["293644", "345666", "538073", "a69062", "eac775"]])
        mesh.sweep(rings, tint[:, None], channels, n=8, swatch=1, width=0.21, length=0.44)
    # A forked hoof. The two blunt soles lie on the same ground plane and
    # bear full weight through the distal joint from heel to toe.
    for split in (-1, 1):
        shape = np.array(
            [
                (0.86, 0.22, 0.28, -0.05),
                (0.70, 0.31, 0.53, 0.03),
                (0.48, 0.355, 0.73, 0.13),
                (0.28, 0.385, 0.89, 0.24),
                (0.12, 0.392, 0.91, 0.25),
                (0.045, 0.37, 0.87, 0.24),
                (0.0, 0.31, 0.78, 0.23),
            ]
        )
        t = np.linspace(0, TAU, 13)[None, :]

        def soft(c):
            return np.sign(c) * abs(c) ** 0.77

        y, rx, rz, offset = shape.T[:, :, None]
        x = toe[0] + split * (0.267 + 0.106 * (1 - y) + 0.084 * sin(t)) + rx * soft(cos(t))
        z = toe[2] + offset + rz * soft(sin(t))
        surface = np.stack((x, y + 0 * t, z), -1)
        tint = np.array(
            [pigment(v) for v in ["2b262a", "47413e", "706459", "998169", "74614a", "3f3938", "171921"]]
        )
        mesh.grid(surface, tint[:, None], foot, swatch=2, length=0.33, width=0.5)


def snout(mesh):
    # Deep orbit behind the cheek, widening again into a blunt scraping bill.
    head = interpolate(
        [
            (8.14, 5.14, 1.06, 1.28),
            (8.96, 5.16, 1.76, 1.59),
            (9.86, 5.18, 2.01, 1.69),
            (10.7, 5.02, 2.12, 1.70),
            (11.5, 4.89, 1.95, 1.49),
            (12.3, 4.65, 1.55, 1.05),
            (13.31, 4.35, 1.54, 0.83),
            (14.3, 4.04, 1.82, 0.68),
            (14.85, 3.9, 1.57, 0.53),
            (15.12, 3.7, 0.95, 0.23),
        ],
        2,
    )
    z, y, w, h = head.T[:, :, None]
    t = np.linspace(-PI / 2, 1.5 * PI, 25)[None, :]
    groove = 0.32 * np.exp(-(((z - 11.24) / 0.67) ** 2) - 0.5 * ((sin(t) - 0.24) / 0.37) ** 2)
    p = np.stack(((w - groove) * cos(t), y + h * sin(t), z + 0 * t), -1)
    color = mix(pigment("3e4d52"), pigment("b8936c"), smooth(0.28, 0.80, -sin(t)) + z * 0)
    mask = np.exp(-(((z - 11.06) / 1.46) ** 2) - ((sin(t) - 0.2) / 0.43) ** 2)
    color = mix(color, pigment("1e2432"), mask)
    lateral = np.exp(-(((sin(t) + 0.16) / 0.22) ** 2))
    stripe = 0.66 * lateral * smooth(11.52, 13.55, z)
    color = mix(color, pigment("aa7d54"), stripe)
    color = mix(color, pigment("61433a"), smooth(13.45, 14.53, z))
    freckles = cos(t * 9.0 + 0.58 * z) * sin(z * 7.2 + 0.47 * sin(t))
    color *= (0.68 + 0.27 * freckles + 0.27 * smooth(11.0, 14.0, z))[..., None]
    mesh.grid(p, color, "Head", width=1.0, length=0.69)
    # Mouth, lip and the suspended lower mandible.
    mesh.sweep(
        [
            (0, 3.75, 11.28, 1.18, 0.39),
            (0, 3.45, 12.72, 1.45, 0.34),
            (0, 3.43, 13.94, 1.71, 0.21),
            (0, 3.39, 14.75, 1.41, 0.135),
        ],
        "311e22",
        "Head",
        n=16,
        width=0.58,
        length=0.35,
    )
    mesh.sweep(
        [
            (0, 3.89, 10.36, 1.57, 0.67),
            (0, 3.69, 11.54, 1.62, 0.63),
            (0, 3.34, 12.8, 1.50, 0.42),
            (0, 3.22, 14.0, 1.63, 0.32),
            (0, 3.28, 14.72, 1.42, 0.156),
        ],
        "917152",
        "Jaw",
        n=16,
        width=0.66,
        length=0.28,
    )
    for side, suffix in [(-1, "L"), (1, "R")]:
        mesh.sweep(
            [
                (side * 1.60, 4.14, 11.06, 0.27, 0.23),
                (side * 1.47, 3.76, 12.08, 0.16, 0.16),
                (side * 1.50, 3.59, 13.46, 0.15, 0.155),
                (side * 1.76, 3.53, 14.22, 0.129, 0.13),
                (side * 1.42, 3.48, 14.76, 0.125, 0.08),
            ],
            "e2b271",
            "Head",
            n=8,
            ref=Y,
            swatch=2,
            width=0.24,
            length=0.45,
        )
        # A pair of recessed intake slots, set obliquely across the bill.
        axis = unit(np.array([side * 0.44, 0.81, 0.68]))
        tip = np.array([side * 1.11, 4.44, 14.36])
        rings = [
            (-0.29, 0.67, 0.55),
            (-0.09, 0.64, 0.47),
            (0.09, 0.57, 0.38),
            (0.21, 0.48, 0.33),
            (0.25, 0.40, 0.26),
            (0.22, 0.35, 0.19),
            (0.126, 0.24, 0.12),
            (0.12, 0.06, 0.034),
        ]
        color = np.array(
            [
                pigment(c)
                for c in ["604038", "87614b", "917059", "b48152", "604433", "261a1c", "12111a", "0b0b12"]
            ]
        )
        # The final rings fold back inside. Retain the frame across that
        # reversal so the crease points into the recess.
        d, w, h = np.array(rings).T[:, :, None]
        u = unit(np.cross(axis, X))
        v = np.cross(u, axis)
        t = np.linspace(0, TAU, 17)[None, :]
        intake = tip + d[..., None] * axis + (w * cos(t))[..., None] * v + (h * sin(t))[..., None] * u
        mesh.grid(intake, color[:, None], "Head", width=0.38, length=0.26)
        for j, width in enumerate((1.8, 1.68, 1.542, 1.45)):
            at = (side * width, 4.08 + 0.023 * j, 14.26 - 0.39 * j)
            mesh.oval(at, (0.11, 0.117, 0.136), "794b39", "Head", n=8, rings=5, swatch=2)
        # Grouped flexible probes visibly spread as the jaw closes.
        for i in range(3):
            x = 0.34 + 0.46 * i
            z = 14.61 - 0.12 * i
            base = 2.82 + 0.06 * i
            mesh.sweep(
                [
                    (side * x * 0.85, 3.27, 13.47, 0.25, 0.32),
                    (side * x * 0.98, 3.22, 14.14, 0.235, 0.28),
                    (side * x, 3.07, z, 0.235, 0.18),
                    (side * x * 1.11, base + 0.06, z + 0.33, 0.18, 0.11),
                    (side * x * 1.13, base, z + 0.38, 0.15, 0.058),
                ],
                np.array([pigment(v) for v in ["725242", "b7895a", "d9a35e", "eed094", "ecdfbb"]])[:, None],
                "Rake" + suffix,
                n=9,
                swatch=2,
                width=0.24,
                length=0.40,
            )
        # Lip barbels follow the mandible rather than the orbit.
        for i in range(3):
            z = 13.66 - 0.36 * i
            mesh.sweep(
                [
                    (side * 1.4, 3.21, z, 0.12, 0.14),
                    (side * 1.61, 3.02, z + 0.14, 0.079, 0.11),
                    (side * (1.81 + 0.08 * i), 2.91, z + 0.28, 0.027, 0.042),
                ],
                "d7b581",
                "Rake" + suffix,
                n=6,
                swatch=2,
                width=0.15,
                length=0.27,
            )


def eye(mesh, side):
    # Nest the amber iris inside a dark scleral rim. The eye faces mostly
    # outwards, with a slight forward cant so both eyes read in three-quarter.
    at, facing = orbit(side)
    tangent = unit(np.cross(Y, facing))

    up = np.cross(facing, tangent)
    angle = np.linspace(0, TAU, 29)[None, :]
    x, y = cos(angle), sin(angle)

    # A shallow lens tucked inside a long orbit. Darken the upper iris
    # under the brow. Narrow amber striations follow the pupil radially.
    profile = [
        (-0.29, 0.37, 0.225, "24212b"),
        (-0.08, 0.47, 0.30, "16202a"),
        (0.123, 0.46, 0.285, "121923"),
        (0.179, 0.38, 0.254, "121923"),
        (0.206, 0.313, 0.234, "472b21"),
        (0.222, 0.279, 0.208, "aa6022"),
        (0.248, 0.243, 0.174, "df963f"),
        (0.255, 0.222, 0.136, "c17c2e"),
        (0.261, 0.204, 0.117, "412417"),
        (0.267, 0.193, 0.105, "0a1016"),
        (0.277, 0.139, 0.072, "080d14"),
        (0.279, 0.062, 0.033, "080d14"),
    ]
    d, w, h = np.asarray([p[:3] for p in profile]).T[:, :, None]
    point = at + d[..., None] * facing + (w * x)[..., None] * tangent + (h * y)[..., None] * up
    pigment_rows = np.array([pigment(p[3]) for p in profile])[:, None]
    glint = 0.81 - 0.64 * y + 0.21 * sin(11 * angle) + 0.10 * cos(5 * angle)
    mesh.grid(point, pigment_rows * glint[..., None], "Head", swatch=3, width=0.36, length=0.21)
    mesh.oval(
        at + 0.26 * facing + 0.066 * up + 0.088 * tangent,
        (0.031, 0.029, 0.039),
        "d4e2ec",
        "Head",
        swatch=3,
        n=8,
        rings=5,
    )
    # The dark lash line and orbital skin taper to the corners. The
    # raised upper bank shields the eye, the lower bank blends into the cheek.
    profile = [
        (-0.15, 0.79, 0.59, "3e4348"),
        (0.12, 0.77, 0.52, "37454b"),
        (0.26, 0.73, 0.449, "495150"),
        (0.348, 0.67, 0.387, "75614b"),
        (0.389, 0.576, 0.298, "896849"),
        (0.38, 0.515, 0.261, "524437"),
        (0.369, 0.47, 0.22, "352c2b"),
        (0.327, 0.412, 0.178, "191923"),
        (0.283, 0.393, 0.159, "11151a"),
        (0.146, 0.359, 0.153, "17181d"),
    ]
    d, w, h = np.asarray([p[:3] for p in profile]).T[:, :, None]
    # Let the heavy upper lid hide the iris crest at rest.
    height = h * y * (1.0 - 0.38 * x * x) + side * 0.046 * x - 0.053 * np.maximum(y, 0.0) ** 2
    depth = d + 0.019 * y - 0.14 * x * x
    point = at + depth[..., None] * facing + (w * x)[..., None] * tangent + height[..., None] * up
    pigment_rows = np.array([pigment(p[3]) for p in profile])[:, None]
    # Retain the opening instead of spanning it with end caps.
    mesh.grid(point, pigment_rows, "Head", width=0.34, length=0.22, caps=False)
    # The upper eyelid is a thin, curved fold that pivots outside the lens.
    arc = np.deg2rad([158, 134, 109, 91, 75, 64, 59, 58, 61, 83, 116, 143, 158])[None, :]
    dist = np.array([0.58, 0.65, 0.70, 0.69, 0.67, 0.65, 0.63, 0.599, 0.565, 0.55, 0.56, 0.56, 0.58])[None, :]
    width = np.linspace(-1.54, 1.54, 15)[:, None]
    p = (
        at
        + (0.491 * sin(width))[..., None] * tangent
        + (0.55 * dist * cos(width))[..., None] * (cos(arc)[..., None] * facing + sin(arc)[..., None] * up)
    )
    color = np.array(
        [
            pigment(c)
            for c in [
                "242232",
                "352530",
                "493232",
                "6b4337",
                "664437",
                "493836",
                "261e26",
                "201923",
                "292131",
                "221f27",
                "262330",
                "242032",
                "242232",
            ]
        ]
    )
    mesh.grid(p, color[None], "Lid" + ("R" if side > 0 else "L"), width=0.34, length=0.42)
    # Facial hornlets frame the eyes and carry their stripe into the cheek.
    for top in (True, False):
        s = 1.0 if top else -1.0
        h = 0.215 if top else 0.118
        brow = [
            (side * 1.71, 5.34 + s * 0.32, 10.03, 0.07, 0.12),
            (side * 2.065, 5.35 + s * 0.486, 10.74, 0.235, h),
            (side * 1.96, 5.31 + s * 0.423, 11.29, 0.24, h),
            (side * 1.704, 5.254 + s * 0.288, 11.91, 0.183, h * 0.97),
            (side * 1.43, 5.196 + s * 0.159, 12.21, 0.147, 0.112),
            (side * 1.046, 5.154 + s * 0.07, 12.48, 0.059, 0.049),
        ]
        mesh.sweep(
            brow,
            "977446" if top else "785945",
            "Head",
            n=9,
            ref=Y,
            swatch=2,
            detail=2,
            width=0.36,
            length=0.72,
        )
    for index in range(3):
        z = 9.63 + 0.54 * index
        mesh.sweep(
            [
                (side * 1.99, 5.47, z, 0.22, 0.51),
                (side * 2.17, 4.98, z - 0.04, 0.29, 0.56),
                (side * 2.04, 4.39, z - 0.15, 0.24, 0.47),
                (side * 1.89, 4.12, z - 0.4, 0.12, 0.3),
                (side * 1.78, 3.88, z - 0.59, 0.05, 0.056),
            ],
            ["4c6f74", "63918a", "9f9572"][index],
            "Head",
            n=10,
            swatch=1,
            width=0.37,
            length=0.41,
        )


def horns(mesh, side, suffix):
    # Bent, ridged thermal horns emerge from the brow shield. The polished
    # growth edge looks different on successive layers of each swept arc.
    center = interpolate(
        [
            (1.20, 6.06, 10.7, 0.76),
            (1.79, 6.57, 10.29, 0.86),
            (2.43, 6.99, 9.71, 0.71),
            (2.98, 7.69, 8.99, 0.60),
            (3.31, 8.44, 8.57, 0.48),
            (3.48, 9.14, 8.67, 0.32),
            (3.49, 9.65, 9.17, 0.17),
            (3.25, 10.07, 9.88, 0.024),
        ],
        4,
    )
    center[:, 0] *= side
    rings, colors = [], []
    for j, (x, y, z, r) in enumerate(center):
        flute = 0.092 * (j % 2) * sin(PI * j / len(center))
        rings.append((x, y, z, r + flute, 0.94 * r + flute))
        g = j / (len(center) - 1)
        color = mix(pigment("44353b"), pigment("cc864a"), smooth(0.10, 0.7, g))
        color = mix(color, pigment("ffe3af"), smooth(0.55, 0.96, g))
        colors.append(color * (0.76 + 0.24 * (j % 2)))
    mesh.sweep(rings, np.array(colors)[:, None], "Head", n=12, ref=X, swatch=2, width=0.74)
    # Pointed sensory vanes flex against the horns. A pale medial stripe
    # splits the two fields of dark, folded tissue.
    palette = np.array(
        [
            pigment(v)
            for v in [
                "ad8856",
                "685044",
                "4d4e50",
                "343445",
                "453437",
                "68362f",
                "a24b38",
                "d59056",
                "f5c77b",
                "d29d65",
                "c58e51",
                "ad8856",
            ]
        ]
    )
    mesh.sweep(
        [
            (side * 1.38, 5.23, 9.76, 0.49, 0.31),
            (side * 2.51, 5.64, 9.31, 0.63, 0.39),
            (side * 3.22, 5.78, 8.73, 0.58, 0.36),
            (side * 3.89, 5.98, 8.24, 0.34, 0.18),
            (side * 4.36, 6.36, 7.99, 0.048, 0.075),
        ],
        palette[None],
        "Pinna" + suffix,
        n=11,
        ref=Y,
        swatch=2,
        width=0.38,
        length=0.6,
    )
    mesh.sweep(
        [
            (side * 1.53, 5.87, 10.80, 0.32, 0.39),
            (side * 1.24, 6.37, 11.31, 0.43, 0.37),
            (side * 0.92, 6.18, 11.98, 0.31, 0.29),
            (side * 0.62, 5.82, 12.41, 0.189, 0.22),
            (side * 0.43, 5.37, 12.86, 0.06, 0.11),
        ],
        "728e79",
        "Head",
        n=11,
        ref=X,
        swatch=1,
        width=0.37,
        length=0.45,
    )


def model(bones, surface=Surface, crown=horns):
    """The whole animal. The striking grazer reuses it with its own surface
    pigments and horns (`build_striking_grazer.py`)."""
    mesh = surface(list(bones))
    barrel(mesh)
    shell(mesh)
    tail(mesh)
    for leg_id in LEGS:
        leg(mesh, bones, *leg_id[:3])
    snout(mesh)
    for side, suffix in [(-1, "L"), (1, "R")]:
        eye(mesh, side)
        crown(mesh, side, suffix)
    # A central ridge continues from the brows down the long nasal bridge.
    mesh.sweep(
        [
            (0, 6.08, 8.84, 0.68, 0.52),
            (0, 6.32, 9.87, 1.23, 0.88),
            (0, 6.26, 10.77, 1.31, 0.77),
            (0, 6.03, 11.39, 1.09, 0.63),
            (0, 5.64, 12.04, 0.87, 0.51),
            (0, 5.16, 12.73, 0.51, 0.36),
            (0, 4.65, 13.51, 0.22, 0.24),
        ],
        "6e9281",
        "Head",
        n=13,
        swatch=1,
        detail=2,
        width=0.56,
        length=0.56,
    )
    return mesh


def export():
    bones = skeleton()
    return pack_animal("Trellis grazer", "Grazer skin", bones, model(bones), animate, STRIDE,
                       (("Idle", 2.85), ("Walk", 1.0), ("Feed", 1.90)))


def pack_animal(label, skin, bones, animal, sample, stride, clips, held=()):
    """Pack a quadruped's body, skin, tactile atlas and clips into a GLB.

    A clip named in `held` ends in its own last pose. The others loop.
    """
    doc = {
        "asset": {"version": "2.0", "generator": "Thaw " + label.lower()},
        "scene": 0,
        "scenes": [{"name": label, "nodes": [0, 1]}],
        "nodes": [{"name": skin, "mesh": 0, "skin": 0}],
        "bufferViews": [],
        "accessors": [],
        "animations": [],
        "textures": [],
        "images": [],
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
        "materials": [
            {
                "name": "Carapace and hide",
                "pbrMetallicRoughness": {
                    "baseColorTexture": {"index": 0},
                    "metallicRoughnessTexture": {"index": 1},
                    "metallicFactor": 0.0,
                },
                "normalTexture": {"index": 2},
            }
        ],
    }
    raw = bytearray()

    def view(data, target=None):
        raw.extend(b"\0" * (-len(raw) % 4))
        v = {"buffer": 0, "byteOffset": len(raw), "byteLength": len(data)}
        if target:
            v["target"] = target
        doc["bufferViews"].append(v)
        raw.extend(data)
        return len(doc["bufferViews"]) - 1

    def put(data, kind=None, component=5126, target=None, bounds=False, normalized=False):
        data = np.ascontiguousarray(data, dtype={5126: "<f4", 5123: "<u2", 5121: "u1"}[component])
        acc = {
            "bufferView": view(data.tobytes(), target),
            "componentType": component,
            "count": len(data),
            "type": kind or "VEC" + str(data.shape[1]),
        }
        if normalized:
            acc["normalized"] = True
        if bounds:
            acc.update(min=data.min(axis=0).reshape(-1).tolist(), max=data.max(axis=0).reshape(-1).tolist())
        doc["accessors"].append(acc)
        return len(doc["accessors"]) - 1

    p, n, t, c, uv, j, w = [np.concatenate(arrays) for arrays in zip(*animal.chunks)]
    if len(p) >= 65535:
        raise ValueError("mesh exceeds 16 bit index range")
    rgba = np.clip(np.column_stack((c, np.ones(len(c)))) * 255.0 + 0.5, 0.0, 255.0)
    attrs = {
        "POSITION": put(p, target=34962, bounds=True),
        "NORMAL": put(n, target=34962),
        "TANGENT": put(t, target=34962),
        "TEXCOORD_0": put(uv, target=34962),
        "COLOR_0": put(rgba, component=5121, target=34962, normalized=True),
        "JOINTS_0": put(j, component=5123, target=34962),
        "WEIGHTS_0": put(w, target=34962),
    }
    indices = put(np.concatenate(animal.triangles).ravel(), "SCALAR", 5123, 34963)
    doc["meshes"] = [
        {
            "name": label,
            "primitives": [{"attributes": attrs, "indices": indices, "material": 0}],
            "extras": {"thaw_motion": {"walk_stride": stride, "forward": "+Z"}},
        }
    ]
    for i, pixels in enumerate(atlas(animal.tile)):
        doc["textures"].append({"sampler": 0, "source": i})
        doc["images"].append({"bufferView": view(pixels), "mimeType": "image/png"})

    node = {bone: i for i, bone in enumerate(bones, 1)}
    inverse_bind = np.repeat(np.eye(4)[None], len(bones), axis=0)
    for i, (name, (parent, center)) in enumerate(bones.items()):
        inverse_bind[i, 3, :3] = -center
        offset = center
        if parent:
            offset = center - bones[parent][1]
            doc["nodes"][node[parent]].setdefault("children", []).append(node[name])
        doc["nodes"].append({"name": name, "translation": offset.tolist()})
    doc["skins"] = [
        {
            "name": label,
            "joints": list(node.values()),
            "skeleton": node["Body"],
            "inverseBindMatrices": put(inverse_bind.reshape(-1, 16), "MAT4"),
        }
    ]

    for name, duration in clips:
        times = np.linspace(0.0, 1.0, 81)
        track = put(times * duration, "SCALAR", bounds=True)
        shift, rotations = sample(bones, name, times)
        channels = []
        samplers = []
        for joint, values in [("Body", shift), *rotations.items()]:
            if name not in held:
                values[-1] = values[0]
            path = "translation" if values.shape[1] == 3 else "rotation"
            channels.append({"sampler": len(samplers), "target": {"node": node[joint], "path": path}})
            samplers.append({"input": track, "output": put(values), "interpolation": "LINEAR"})
        doc["animations"].append({"name": name, "samplers": samplers, "channels": channels})
    doc["buffers"] = [{"byteLength": len(raw)}]
    return pack_glb(doc, bytes(raw))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(export())
