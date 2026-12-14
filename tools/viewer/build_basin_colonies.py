"""Build the rooted population and three generations of the Moss Hollow colonies.

    .venv/bin/python tools/viewer/build_basin_colonies.py OUTPUT_DIRECTORY

Use the printed contacts for MOSS_COLONY in thaw-viewer/src/art/work_surface.rs.
Author in Z up with the native GLB conversion shared by the airborne animal.
Each scene has one draw. The gills, folded rims and branching stems are geometry.
The procedural charts add capillaries, frost, pores and wet surface reflection.
"""

import argparse
from pathlib import Path

import numpy as np
from numpy import cos, pi, sin
from PIL import Image

from build_leviathan import grid, mix, native, profile, soft, unit, xyz
from finish_expedition_kit import Scene, material_map


MIRE = np.array([0.022, 0.044, 0.039])
BARK = np.array([0.092, 0.061, 0.046])
RIND = np.array([0.196, 0.114, 0.064])
MOSS = np.array([0.081, 0.174, 0.089])
SEA = np.array([0.078, 0.279, 0.227])
SAGE = np.array([0.318, 0.488, 0.286])
CREAM = np.array([0.85, 0.684, 0.378])
WAX = np.array([1.0, 0.63, 0.183])
GOLD = np.array([0.946, 0.316, 0.028])
CIDER = np.array([0.622, 0.145, 0.042])
RUST = np.array([0.297, 0.059, 0.027])
PLUM = np.array([0.055, 0.027, 0.043])
TURN = 2 * pi


def maps(n):
    """Upper UV panel follows each cup. The lower panel serves the ground life."""
    rng = np.random.default_rng(77144)
    u, v = grid(n, n)
    t = u / 0.775

    def noise(size):
        field = rng.standard_normal((size, size)).astype(np.float32)
        field = np.array(Image.fromarray(field).resize((n, n), Image.Resampling.BICUBIC))
        # Wrap the rim without a vertical discontinuity.
        field = field * (1 - soft(v - 0.5) * 0.77) + field[:, :1] * soft(v - 0.5) * 0.77
        return field - (field[:, -1:] - field[:, :1]) * soft((v - 0.91) / 0.09)

    large = noise(14) * 0.54 + noise(32) * 0.26 + noise(78) * 0.1
    grain = noise(128) * 0.73 + noise(268) * 0.43 + noise(432) * 0.25
    bend = v + 0.006 * large + 0.0009 * grain + 0.005 * sin(14 * t + 3 * sin(6 * pi * v))
    radial = 0.5 + 0.5 * cos(TURN * 24 * bend)
    vein = np.exp(-17 * abs(sin(pi * 48 * bend)))
    vein += 0.34 * np.exp(-12 * abs(sin(pi * (144 * bend - 5 * t + 0.62 * large))))
    irregular = sin(138 * t + 4 * large + 0.6 * grain)
    wet = soft((t - 0.52) * 3) * soft((1 - t) * 7)
    gill = soft((t - 0.3) * 7) * soft((0.69 - t) * 34)
    dark = 0.55 + 0.18 * large + 0.057 * grain + (0.1 + 0.09 * gill) * radial
    base = mix([0.65, 0.49, 0.41], [1.0, 0.94, 0.82], dark)
    base *= (0.98 + 0.15 * large + 0.07 * grain + 0.12 * vein + 0.12 * wet * irregular)[..., None]
    base = mix(base, [0.99, 0.99, 0.92], soft(large + grain * 0.19 - 0.14) * 0.64)
    base = mix(base, [0.28, 0.22, 0.19], soft(-large - 0.22) * 0.65)
    relief = 0.41 * radial + 0.22 * vein + 0.16 * large + 0.07 * grain + 0.12 * wet * irregular
    glow = xyz(0.040, 0.012, 0.001) * (wet * vein)[..., None]

    # Veils of fluid beads and pits condense behind the edge. A few have
    # burst, leaving only a brighter crescent and a dark attachment scar.
    for index in range(1340):
        y = rng.uniform(0.2, 0.96) if index % 3 else rng.uniform(0.68, 0.83)
        x = rng.uniform(0.018, 0.982)
        i, j = int(y * n * 0.775), int(x * n)
        r = rng.uniform(0.0015, 0.007) * n
        bounds = np.s_[i - 7 : i + 8, j - 7 : j + 8]
        d = ((v[:, j - 7 : j + 8] - x) * n, (u[i - 7 : i + 8] - y * 0.775) * n)
        radius = np.hypot(*d) / (r + 0.2)
        ring = soft((1.25 - radius) * 3)
        pulse = soft((0.86 - radius) * 3)
        pigment = [0.55, 0.215, 0.046] if index % 7 else [0.037, 0.029, 0.025]
        tint = mix(base[bounds], [0.96, 0.82, 0.54], 0.78 * ring)
        base[bounds] = mix(tint, pigment, pulse * 0.87)
        relief[bounds] += 0.85 * ring - 1.56 * pulse
        if index % 7 and y > 0.6:
            glow[bounds] += pulse[..., None] * [0.22, 0.047, 0.004]
    dy, dx = np.gradient(relief)
    # Image rows advance along the height of a stem. U follows the rings.
    normal = unit(xyz(-dx, -dy, 1)) * 0.5 + 0.5
    sheen = 0.78 - 0.39 * wet + 0.069 * grain - 0.14 * vein
    return [
        ("Stippled wax", np.clip(base, 0, 1) ** (1 / 2.2)),
        ("Damp gills", xyz(1, sheen, 0)),
        ("Spore craters", normal),
        ("Amber fluid", glow ** (1 / 2.2)),
    ]


class Colony(Scene):
    def __init__(self, name, size):
        self.binary = bytearray()
        self.doc = {
            "asset": {"version": "2.0", "generator": "Thaw living basin"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0, "name": name}],
            "accessors": [],
            "bufferViews": [],
            "buffers": [{"byteLength": 0}],
        }
        paint, orm, relief, amber = [
            dict(material_map(self, title, field), texCoord=0) for title, field in maps(size)
        ]
        self.doc["materials"] = [
            dict(
                name="Mineral wax and living gills",
                pbrMetallicRoughness=dict(
                    baseColorTexture=paint,
                    metallicFactor=0,
                    roughnessFactor=1.0,
                    metallicRoughnessTexture=orm,
                ),
                normalTexture=dict(relief, scale=0.86),
                emissiveTexture=amber,
                emissiveFactor=[0.64, 0.49, 0.28],
            )
        ]
        self.arrays = []
        self.faces = []
        self.contact = []
        self.rear = []
        self.size = 0

    def sweep(self, pos, color, cup=False, work=False):
        """Join rings in order around the stalk, then inward down its throat."""
        n, m, _ = pos.shape
        along = np.gradient(pos, axis=0)
        through = np.gradient(pos, axis=1)
        through[:, 0] = through[:, -1] = 0.5 * (pos[:, 1] - pos[:, -2])
        normal = unit(np.cross(through, along))
        tangent = unit(through)
        u, v = grid(n, m)
        uv = xyz(v, 0.775 * u if cup else 0.794 + 0.197 * u, 0)[..., :2]
        indices = np.arange(n * m).reshape(n, m)[:-1, :-1, None]
        tri = indices + [0, 1, m, m, 1, m + 1]
        world = native(pos.reshape(-1, 3))
        if work:
            # Upper lip only. Gather at actual triangle centers on the outside.
            rows = (u[:-1, 0] >= 0.632) & (u[:-1, 0] <= 0.69)
            self.contact.append(world[tri[rows].reshape(-1, 3)].mean(axis=1))
            if not self.rear:
                # The field sampler can reach the rear shoulder of the highest
                # crown. The shorter cups in front of it sit below the hand.
                self.rear.append(
                    world[tri.reshape(-1, 3)].astype(np.float32).astype(np.float64).mean(axis=1)
                )
        self.faces.append(tri.reshape(-1) + self.size)
        self.size += len(world)
        self.arrays.append(
            dict(
                POSITION=world,
                NORMAL=native(normal.reshape(-1, 3)),
                TANGENT=np.column_stack((native(tangent.reshape(-1, 3)), np.ones(n * m))),
                TEXCOORD_0=uv.reshape(-1, 2),
                COLOR_0=np.broadcast_to(color, pos.shape).reshape(-1, 3).clip(0.001, 1),
            )
        )

    def shoot(self, start, end, radius, bend, color, count=6, sides=6, swelling=0.24):
        """A curved fibrous stem in a moving frame with buried ends."""
        t, v = grid(count, sides + 1)
        a = TURN * v
        spine = start + (end - start) * t + bend * sin(pi * t)
        axis = unit(np.gradient(spine, axis=0))
        seed = np.eye(3)[np.argmin(abs(unit(end - start)))]
        u = unit(np.cross(axis, seed))
        w = np.cross(axis, u)
        r = radius * (0.46 + 0.42 * (1 - t) + swelling * sin(2.4 * pi * t) ** 2)
        ring = (r * cos(a))[..., None] * u[:, None] + (r * sin(a))[..., None] * w[:, None]
        self.sweep(spine[:, None] + ring, mix(MIRE, color, 0.25 + 0.55 * t + 0.19 * cos(4 * a + t)))

    def bead(self, center, size, color, count=5, sides=7):
        u, v = grid(count, sides + 1)
        a, b = pi * (u - 0.5) * 0.985, TURN * v
        ring = xyz(cos(a) * cos(b), cos(a) * sin(b), sin(a)) * size
        pigment = mix(color * 0.43, color, 0.63 + 0.3 * sin(a) + 0.07 * cos(7 * b))
        self.sweep(center + ring, pigment)

    def scene(self, name):
        attrs = {}
        for key in self.arrays[0]:
            vertices = np.concatenate([a[key] for a in self.arrays])
            if key in ("TANGENT", "NORMAL"):
                if np.max(abs(np.linalg.norm(vertices[:, :3], axis=1) - 1)) > 1e-5:
                    raise ValueError(f"Collapsed ring in {key}")
            attrs[key] = self.append(vertices, key)
        tris = np.concatenate(self.faces)
        prim = dict(attributes=attrs, indices=self.append(tris, "indices"), material=0)
        meshes = self.doc.setdefault("meshes", [])
        if meshes:
            self.doc["scenes"].append({"nodes": [len(meshes)]})
            self.doc["nodes"].append({"mesh": len(meshes), "name": name})
        meshes.append(dict(name=name, primitives=[prim]))
        print(name, self.size, "vertices,", len(tris) // 3, "triangles")
        self.arrays.clear()
        self.faces.clear()
        self.size = 0

    def finish(self, path):
        self.save(path)
        if self.contact:
            cloud = np.concatenate(self.contact)
            for a in np.arange(9) * TURN / 16:
                direction = np.array([cos(a), sin(a)])
                plane = cloud[:, [0, 2]]
                distance = plane @ direction
                off = plane @ (direction[::-1] * [-1, 1])
                idx = np.argmax(distance - 0.42 * abs(off) + 0.16 * cloud[:, 1])
                print("    " + str([round(float(f"{x:.6f}"), 5) for x in cloud[idx]]) + ",")
            rear = self.rear[0]
            for x in (-5.8, -5.25, -4.0, -3.65):
                idx = np.linalg.norm(rear - [x, 15.6, -8.56], axis=1).argmin()
                print("    " + str(rear[idx].round(5).tolist()) + ",")


def trumpet(s, top, height, width, phase, *, kind="adult", work=False, detail=1):
    """One wall from the buttress to a rolled lip and a shaded cup inside."""
    old, bud = kind == "spent", kind == "juvenile"
    rows, sides = ((12, 16), (23, 44), (37, 104))[detail]
    t, v = grid(rows, sides + 1)
    a = TURN * v
    r, h = profile(
        t,
        [
            (0, 0.33, -0.085),
            (0.11, 0.242, 0.12),
            (0.23, 0.165, 0.42),
            (0.31, 0.18, 0.56),
            (0.43, 0.31, 0.692),
            (0.52, 0.61, 0.768),
            (0.59, 0.873, 0.85),
            (0.628, 0.96, 0.926),
            (0.657, 1.0, 0.965),
            (0.674, 0.994, 0.996),
            (0.702, 0.935, 0.999),
            (0.756, 0.775, 0.946),
            (0.819, 0.512, 0.897),
            (0.94, 0.182, 0.752),
            (1, 0.009, 0.723),
        ],
    )
    if bud:
        r *= 1 - 0.40 * soft((t - 0.54) / 0.18)
        h += 0.082 * soft((t - 0.46) / 0.15)
    rim = soft((r - 0.09) / 0.79)
    gills = soft((t - 0.24) / 0.15) * soft((0.65 - t) / 0.115)
    # The lower stem leans from its common socket. Give the upper ribs
    # a slight spiral and let the scalloped edges hang above them.
    twist = 0.61 * (1 - h) ** 2 + 0.129 * sin(3 * t + phase)
    angle = a + twist
    plate = cos(5 * a + phase) * 0.61 + 0.22 * sin(9 * a + phase * 0.8) + 0.17 * sin(14 * a)
    fold = (
        0.53 * cos(3 * a + phase)
        + 0.19 * cos(6 * a + phase * 0.17)
        + 0.19 * sin(10 * a)
        + 0.09 * cos(19 * a)
    )
    radial = 0.5 + 0.5 * cos((sides // 4) * a)
    ribs = radial**1.32 * (0.9 + 0.12 * sin(7 * a + phase))
    # A desiccated lip splits along a few deep seams.
    tear = (0.5 + 0.5 * cos(5 * a + 0.31 * sin(2 * a) + phase)) ** 8
    body = 1 + 0.125 * plate * rim + 0.075 * sin(3 * a + phase) + 0.012 * sin(14 * a)
    h = h + (0.078 * fold + 0.035 * sin(a + phase)) * rim
    if old:
        body -= 0.35 * tear * rim
        h -= (0.17 * tear + 0.084 * sin(3 * a)) * rim
    radius = width * (r * body + (0.026 + 0.02 * r) * ribs * gills)
    h -= 0.046 * ribs * gills
    socket = np.array(top) * 0.38
    sway = (np.array(top) - socket) * soft(h / 0.81)[..., None]
    bend = sin(pi * h)[..., None] * width * 0.13 * xyz(cos(phase), sin(phase), 0)
    pos = socket + sway + bend + xyz(radius * cos(angle), radius * sin(angle), height * h)
    # Distinct underside, cap, wetted rim, and an amber pool in the throat.
    stalk = mix(MIRE, RIND if old else SEA, 0.29 + 0.24 * sin(5 * a + 7 * t) + 0.24 * soft(t * 4))
    fibrous = (0.4 + 0.56 * radial) * soft((0.41 - t) * 7)
    stalk = mix(stalk, MOSS if old else SAGE, 0.28 * fibrous)
    gill = mix(PLUM, RIND if old else CIDER, 0.42 + 0.52 * soft((t - 0.4) * 4))
    gill = mix(gill, CREAM if not old else RIND * 1.3, 0.63 * ribs)
    outer = mix(stalk, gill, soft((t - 0.25) * 6))
    upper = mix(
        CIDER if not old else RIND,
        GOLD if not old else BARK,
        0.45 + 0.36 * sin(6 * a + phase) + 0.17 * cos(27 * a),
    )
    upper = mix(upper, PLUM, soft((t - 0.80) / 0.19) * 0.9)
    if bud:
        upper = mix(upper, SAGE, 0.37 + 0.15 * plate)
    wax = mix(WAX, CREAM * 1.18, 0.51 + 0.42 * plate) if not old else RIND * 1.4
    pigment = mix(outer, upper, soft((t - 0.644) * 24))
    pigment = mix(pigment, wax, soft((0.069 - abs(t - 0.664)) * 31))
    s.sweep(pos, pigment, cup=True, work=work)

    # Raised branching seams along the stem and the roots. Give the main
    # canopy a handful of real beads that catch the light in silhouette.
    legs = 5 if detail else 3
    angle = np.arange(legs) * TURN / legs + phase
    for k, az in enumerate(angle):
        dr = xyz(cos(az), sin(az), 0)
        start = socket + width * 0.74 * dr - xyz(0, 0, height * 0.065)
        end = socket + np.array(top) * 0.24 + width * 0.08 * dr + xyz(0, 0, height * 0.39)
        s.shoot(
            start, end, width * 0.128, xyz(0, 0, height * 0.17), RIND if old else MOSS, count=5, sides=5
        )
    if detail:
        for i in range(2, sides, 4 if detail == 1 else 6):
            row = round((0.73 + 0.074 * cos(1.41 * i + phase)) * (rows - 1))
            p = pos[row, i]
            scale = width * (0.03 + 0.024 * sin(0.62 * i + phase) ** 2)
            s.bead(p, [scale, scale, scale * 0.85], CREAM if not old else BARK)
            if detail == 2 and not old:
                s.bead(pos[row, i - 1], [scale * 0.6] * 3, WAX)
                s.bead(pos[row, i + 1], [scale * 0.41] * 3, GOLD)
        if not old:
            # A frill of uneven lamellae near the shoulder. Start and end
            # each rib inside the wall. Shorter veins fork off a parent.
            n = sides // 4
            for k in range(n):
                i = k * 4
                length = round((0.28 + 0.043 * sin(2 * k + phase)) * (rows - 1))
                end = round(0.616 * (rows - 1))
                crease = pos[end - length : end + 1, i]
                u = np.linspace(0, 1, len(crease))
                offset = np.array([cos(TURN * k / n), sin(TURN * k / n), -0.8])
                path = crease + offset * width * (0.015 - 0.039 * cos(pi * u) ** 8)[:, None]
                direction = unit(np.gradient(path, axis=0))
                across = unit(np.cross(direction, offset))
                down = np.cross(direction, across)
                a = np.linspace(0, TURN, 6)
                ring = across[:, None] * cos(a)[None, :, None] + 2.1 * down[:, None] * sin(a)[None, :, None]
                radius = width * (0.006 + 0.015 * sin(pi * u) ** 0.65)
                pigment = mix(GOLD * 0.66, CREAM, 0.37 + 0.33 * sin(a) + 0.24 * sin(k * 4.2))
                s.sweep(path[:, None] + radius[:, None, None] * ring, pigment)


def roots(s, spread, count, seed):
    rng = np.random.default_rng(seed)
    for k in range(count):
        a = k * 2.399963
        side = xyz(cos(a), sin(a), 0)
        out = side * spread * rng.uniform(0.58, 0.99)
        drift = spread * 0.16 * xyz(-sin(a), cos(a), 0)
        p = out * 0.28
        p[2] = spread * 0.14
        s.shoot(p, out - xyz(0, 0, spread * 0.22), spread * 0.066, drift + xyz(0, 0, spread * 0.09), MOSS)
        q = out * 0.7 + drift + xyz(0, 0, spread * 0.032)
        s.shoot(p * 0.7, q + drift * 1.72 - xyz(0, 0, spread * 0.15), spread * 0.04, drift * 0.45, SEA)
        scale = spread * rng.uniform(0.053, 0.124)
        color = SEA if k % 3 else RIND
        s.bead(out * 0.43, [scale, scale, scale * 1.2], color, 5, 7)
        # A small spore sac growing between branching hyphae.
        tip = q + xyz(0, 0, spread * rng.uniform(0.13, 0.51))
        s.shoot(out * 0.52 - xyz(0, 0, spread * 0.1), tip, spread * 0.028, -drift * 0.23, SEA, sides=6)
        s.bead(tip, [scale * 0.62, scale * 0.62, scale], GOLD if k % 2 else SAGE, 6, 8)
        s.bead(tip + xyz(0, 0, scale * 0.8), [scale * 0.4] * 3, CREAM, 5, 6)


# Each crown specifies the position of its lip, height, width, phyllotaxis
# phase, maturity and level of detail. The lower stems share a common base.
FORMS = {
    "moss_colony": [
        ((-3.32, 1.7, 0), 16.42, 4.78, 0.54, "adult", 2),
        ((4.39, 0.04, 0), 15.36, 3.69, 3.88, "adult", 2),
        ((1.47, 5.92, 0), 12.86, 2.94, 1.84, "adult", 1),
        ((-0.36, -4.51, 0), 13.74, 3.54, 2.37, "adult", 1),
        ((-4.55, -2.94, 0), 9.6, 3.0, 4.6, "juvenile", 1),
    ],
    "trellis_moss_adult": [
        ((-0.51, 0.52, 0), 16.13, 7.79, 0.52, "adult", 2),
        ((9.67, -4.69, 0), 12.87, 6.11, 1.81, "adult", 1),
        ((-8.41, -4.4, 0), 11.67, 4.81, 4.77, "adult", 1),
        ((-1.77, -5.95, 0), 6.01, 3.51, 2.21, "juvenile", 0),
        ((3.69, 3.04, 0), 8.72, 3.31, 3.99, "juvenile", 0),
    ],
    "trellis_moss_juvenile": [
        ((0.29, -0.1, 0), 6.11, 2.83, 3.55, "juvenile", 1),
        ((-1.83, -0.85, 0), 4.55, 1.97, 0.74, "juvenile", 1),
        ((1.67, 1.25, 0), 3.15, 1.39, 2.73, "adult", 0),
    ],
    "trellis_moss_spent": [
        ((-0.43, 0.5, 0), 5.23, 2.37, 2.38, "spent", 1),
        ((1.5, -0.66, 0), 3.73, 1.56, 0.18, "spent", 1),
        ((-0.88, -1.33, 0), 2.87, 1.11, 3.83, "juvenile", 0),
    ],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    for index, (name, crowns) in enumerate(FORMS.items()):
        work = name == "moss_colony"
        large = len(crowns) >= 5
        s = Colony("thaw_" + name, 512 if large else 256)
        for center, height, width, phase, kind, detail in crowns:
            trumpet(s, center, height, width, phase, kind=kind, detail=detail, work=work and height > 12)
        spread = [6.32, 9.32, 3.1, 2.81][index]
        if work:
            s.scene("Stationary crowns")
        roots(s, spread, 10 if large else 5, 1315 + index)
        for j in range(5 if large else 2):
            a = j * 2.399963 + index
            top = spread * xyz(cos(a), sin(a), 0) * (0.56 + 0.22 * sin(a) ** 2)
            height = spread * (0.32 + 0.24 * cos(2 * a) ** 2)
            trumpet(s, top, height, 0.38 * height, a, kind="juvenile", detail=0)
        if work:
            # A real mesh split keeps the sampled crowns fixed. After cutting,
            # the perennial mat and stubs remain while the suckers regrow.
            s.scene("Perennial rhizomes")
            for j in range(8):
                angle = j * 2.399963
                top = (5.92 + 0.57 * sin(9 * angle)) * xyz(cos(angle), sin(angle), 0)
                height = 5.3 + 4.55 * sin(1.28 * angle) ** 2
                trumpet(
                    s,
                    top,
                    height,
                    1.78 + 0.39 * cos(5 * angle),
                    angle,
                    kind="juvenile" if j % 3 else "adult",
                    detail=1 if j % 3 == 0 else 0,
                )
            s.scene("New growth")
        else:
            s.scene(name)
        s.finish(args.output / f"thaw_{name}.glb")


if __name__ == "__main__":
    main()
