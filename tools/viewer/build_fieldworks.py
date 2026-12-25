"""Build Nansen's relay, field laboratory and crossing mechanisms.

Run .venv/bin/python tools/viewer/build_fieldworks.py OUTPUT_DIRECTORY.
All parts are authored directly in the viewer's Y-up coordinate system.
Each glTF scene has a mechanical pivot shared with art/fieldworks.rs.
"""

import argparse
import itertools
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from finish_expedition_kit import Scene, material_map
from PIL import Image
from polar_station import (
    ALLOY,
    AMBER,
    AQUA,
    BRASS,
    COPPER,
    GLASS,
    GRILLE,
    HAB,
    HAZARD,
    HEAT,
    INTAKE,
    IVORY,
    LAB,
    LENS,
    NANSEN,
    NIGHT,
    OXIDE,
    POWER,
    PV,
    SEAL,
    SHEET,
    STEEL,
    TEAL,
    UP,
    VERMILION,
    WHITE,
    Fabrication,
    X,
    Z,
    casing,
    chart,
    frame,
    hatch,
    sign,
)

ORIGIN = np.zeros(3)
BLUE = (0.022, 0.12, 0.22)
CERAMIC = (0.88, 0.93, 0.94)
SOOT = (0.068, 0.046, 0.045)
PLATE = (0.67, 0.73, 0.79)
GREEN = (0.11, 0.91, 0.68)
RED = (0.98, 0.075, 0.012)


class FieldKit(Scene):
    """One file with a shared chart and independently placeable subassemblies."""

    def __init__(self, size=512, signs=None):
        self.binary = bytearray()
        self.doc = {
            "asset": {"generator": "Thaw polar fieldworks", "version": "2.0"},
            "scene": 0,
            "scenes": [],
            "meshes": [],
            "nodes": [],
            "buffers": [{"byteLength": 0}],
            "accessors": [],
            "bufferViews": [],
            "extensionsUsed": ["KHR_materials_emissive_strength"],
        }
        albedo, orm = chart()
        albedo = albedo.copy()
        for tile, label, detail, ground in (
            (NANSEN, "R-7", "LINE   RELAY", (22, 51, 63)),
            (LAB, "FS", "FIELD   LAB", (19, 76, 81)),
            (POWER, "HOLD", "FIELD   CROSSING", (180, 55, 18)),
            (INTAKE, "LOCK", "PRESSURE   HATCH", (186, 60, 24)),
            (HEAT, "RC", "RESEARCH", (21, 57, 76)),
            (HAB, "08", "FIELD   STOCK", (144, 61, 27)),
        ):
            # Another file built from this chart can letter its own signs.
            label, detail, ground = (signs or {}).get(tile, (label, detail, ground))
            j, i = divmod(tile, 4)
            target = albedo[256 * j : 256 * j + 256, 256 * i : 256 * i + 256]
            sign(target[12:-12, 12:-12], label, detail, ground, (246, 237, 197))

        def texture(name, data):
            reduced = Image.fromarray((np.clip(data, 0, 1) * 255 + 0.5).astype("uint8"))
            reduced = reduced.resize((size, size), Image.Resampling.LANCZOS)
            return dict(material_map(self, name, np.asarray(reduced) / 255), texCoord=0)

        paint = texture("Nansen ceramic and stencil chart", albedo)
        finish = texture("Roughness, metal and recesses", orm)
        self.doc["materials"] = [
            {
                "name": "Insulated ceramic and metal",
                "pbrMetallicRoughness": {
                    "baseColorTexture": paint,
                    "metallicRoughnessTexture": finish,
                },
                "occlusionTexture": finish,
            },
            *(
                {
                    "name": name,
                    "pbrMetallicRoughness": {
                        "baseColorFactor": [*color, 1.0],
                        "roughnessFactor": 0.25,
                        "metallicFactor": 0.02,
                    },
                    "emissiveFactor": color,
                    "extensions": {
                        "KHR_materials_emissive_strength": {
                            "emissiveStrength": strength
                        }
                    },
                }
                for name, color, strength in (
                    ("Pilot green", GREEN, 3.6),
                    ("Fault red", RED, 4.1),
                    ("Cabin light", AMBER, 2.3),
                )
            ),
        ]

    def part(self, name, builder, *args):
        hull = Fabrication()
        lit = Fabrication()
        light = builder(hull, lit, *args)
        primitives = []
        if hull.indices:
            hull.install(self, 0, primitives, shade=False)
        if lit.indices:
            lit.install(self, light, primitives, shade=False)
        index = len(self.doc["meshes"])
        self.doc["meshes"].append({"name": name, "primitives": primitives})
        self.doc["nodes"].append({"name": name, "mesh": index})
        self.doc["scenes"].append({"name": name, "nodes": [index]})


def cable(hull, points, radius, color):
    for start, end in itertools.pairwise(points):
        hull.pipe(start, end, radius, color, n=7)


def strut(hull, a, b, radius):
    """Telescoping ram with a chrome plunger and two locking collars."""
    axis = b - a
    length = np.linalg.norm(axis)
    stops = [
        (0, 1.4),
        (0.10, 1.4),
        (0.13, 1.0),
        (0.64, 1.0),
        (0.67, 1.2),
        (0.73, 1.2),
        (0.75, 0.69),
        (0.94, 0.69),
        (0.96, 1.0),
        (1.0, 1.0),
    ]
    hull.lathe(
        a,
        [(s * length, r * radius) for s, r in stops],
        [STEEL, NIGHT, VERMILION, NIGHT, ALLOY, NIGHT, PLATE, STEEL, NIGHT],
        n=8,
        axis=axis,
    )


def relay(hull, lit):
    """Ceramic leg pads, bolted jack feet and triangulated aerial mast."""
    hull.lathe(
        ORIGIN,
        [
            (-4, 2.2),
            (0.14, 2.21),
            (0.46, 2.86),
            (0.76, 2.86),
            (0.96, 2.54),
            (2.64, 2.54),
            (2.91, 2.61),
            (3.45, 2.12),
            (3.79, 2.12),
            (4.2, 1.41),
        ],
        [STEEL, NIGHT, ALLOY, BRASS, TEAL, NIGHT, IVORY, VERMILION, STEEL],
        n=12,
    )
    for i in range(4):
        angle = pi * 0.25 + i * pi * 0.5
        across, out = frame(angle)
        foot = 3.56 * out
        hull.lathe(
            foot,
            [
                (-3.2, 0.44),
                (0.15, 0.53),
                (0.21, 0.69),
                (0.42, 0.69),
                (0.56, 0.62),
                (0.63, 0.35),
                (1.1, 0.33),
            ],
            [STEEL, SEAL, ALLOY, OXIDE, NIGHT, STEEL],
            8,
            phase=pi / 8,
        )
        strut(hull, foot + UP * 0.7, out * 0.94 + UP * 5.58, 0.265)
        hull.pipe(foot + UP * 0.83, out * 1.73 + UP * 2.12, 0.22, ALLOY)
        for side in (-1, 1):
            last = out * 2.08 + across * side * 0.83 + UP * 1.79
            hull.pipe(foot + across * side * 0.18 + UP, last, 0.11, NIGHT)
            hull.pipe(last, last + UP * 0.65, 0.12, COPPER)
        _, radial = frame(angle + pi / 4)
        tangent = np.cross(UP, radial)
        hull.plate(radial * 2.57 + UP * 1.76, tangent * 0.87, UP * 0.58, WHITE, GRILLE)
        hull.plate(radial * 2.61 + UP * 3.02, tangent * 0.68, UP * 0.22, WHITE, HAZARD)
    hull.pipe(UP * 3.5, UP * 13.48, 0.57, STEEL, n=12)
    for i in range(3):
        tangent, radial = frame(tau * i / 3)
        foot = UP * 3.45 + radial * 1.68
        cap = UP * 12.93 + radial * 0.93
        hull.pipe(foot, cap, 0.235, IVORY, n=8)
        for j in range(4):
            a, b = j / 4, (j + 1) / 4
            first = foot + (cap - foot) * a
            second = foot + (cap - foot) * b
            _, next_side = frame(tau * (i + 1) / 3)
            start = first - radial * first.dot(radial) + next_side * first.dot(radial)
            end = second - radial * second.dot(radial) + next_side * second.dot(radial)
            hull.pipe(first, start, 0.104, ALLOY, n=6)
            hull.pipe(start, second, 0.088, BRASS, n=6)
            hull.pipe(first, end, 0.076, OXIDE, n=6)
        hull.pipe(foot + 0.35 * tangent, cap + 0.21 * tangent, 0.083, COPPER, n=6)
    for y, r in ((5.18, 1.77), (10.06, 1.38), (12.87, 1.31)):
        hull.lathe(
            ORIGIN,
            [(y - 0.26, r - 0.16), (y - 0.17, r), (y + 0.1, r), (y + 0.25, r - 0.11)],
            [STEEL, VERMILION, ALLOY],
            12,
        )
    for angle in (0, pi / 2, pi, 3 * pi / 2):
        lateral, facing = frame(angle)
        y = 6.74
        hull.box(facing * 1.42 + UP * y, (2.02, 1.55, 0.23), BLUE, yaw=angle)
        hull.plate(facing * 1.548 + UP * y, lateral * 0.95, UP * 0.687, WHITE, NANSEN)
    hull.lathe(
        ORIGIN,
        [(12.7, 1.2), (13.26, 1.43), (13.44, 1.59), (13.67, 1.59), (13.88, 1.32)],
        [NIGHT, TEAL, IVORY, STEEL],
        16,
    )


def reflector(hull, lit, broken):
    """An interrupted reflector on a bearing. A failed sector peels away."""
    hub = UP * 4.3
    angle = 0.54 if not broken else -0.52
    facing = Z * cos(angle) + UP * sin(angle)
    vertical = UP * cos(angle) - Z * sin(angle)
    origin = hub - facing * 0.88
    hull.lathe(
        ORIGIN,
        [(-0.1, 1.32), (0.24, 1.58), (0.65, 1.49), (1.0, 0.89)],
        [NIGHT, VERMILION, ALLOY],
        16,
    )
    for signum in (-1, 1):
        support = X * signum * 1.42
        hull.pipe(UP * 0.5 + support * 0.57, hub + support * 0.69, 0.27, STEEL)
        strut(
            hull,
            UP * 0.72 + support * 0.83 - Z * 0.56,
            hub + support * 0.75 - facing * 0.87,
            0.175,
        )
    hull.pipe(
        hub - X * 1.72 - facing * 0.42,
        hub + X * 1.72 - facing * 0.42,
        0.45,
        TEAL,
        n=12,
        caps=True,
    )
    hull.lathe(
        origin,
        [(-0.62, 0.56), (-0.29, 1.04), (0.0, 1.09), (0.29, 0.86), (0.37, 0.83)],
        [SEAL, STEEL, TEAL, PLATE],
        16,
        axis=facing,
    )

    def profile(deg, r, skin=0.0):
        return (
            origin
            + (X * cos(deg) + vertical * sin(deg)) * r
            + facing * (0.22 + 0.072 * r * r + skin)
        )

    for i in range(16):
        a = tau * i / 16
        b = a + tau / 16
        if broken and i in (2, 3, 4, 5, 11):
            hull.pipe(profile(a, 0.62, -0.12), profile(a, 2.71, -0.59), 0.093, SOOT)
            continue
        for lo, hi in ((0.61, 1.77), (1.77, 3.31), (3.31, 4.56), (4.56, 4.88)):
            tone = (
                (IVORY if i % 3 else CERAMIC)
                if hi < 4.8
                else (TEAL if i % 4 else OXIDE)
            )
            if broken and i in (1, 6, 12):
                tone = SOOT
            ring = [(a + 0.006, lo), (a + 0.006, hi), (b - 0.006, hi), (b - 0.006, lo)]
            hull.face([profile(t, r) for t, r in ring], tone, SHEET)
            hull.face(
                [profile(t, r, -0.14) for t, r in ring[::-1]], PLATE if i % 3 else TEAL
            )
        hull.pipe(profile(a, 0.45, -0.19), profile(a, 2.42, -0.30), 0.089, STEEL)
        hull.pipe(profile(a, 2.42, -0.30), profile(a, 4.86, -0.11), 0.091, ALLOY)
        hull.pipe(
            profile(a, 4.88, -0.07),
            profile(b, 4.88, -0.07),
            0.118,
            IVORY if i % 3 else VERMILION,
            n=7,
        )
    feed = origin + facing * 3.41
    for i in (0, 6, 10):
        arm = profile(tau * i / 16, 4.6)
        hull.pipe(arm, feed, 0.085, STEEL, n=7)
    hull.lathe(
        feed,
        [(-0.48, 0.48), (-0.31, 0.48), (-0.04, 0.29), (0.14, 0.31), (0.28, 0.22)],
        [IVORY, OXIDE, STEEL, PLATE],
        12,
        axis=facing,
    )
    if broken:
        cable(
            hull,
            [
                hub - X * 0.4,
                hub - X * 1.4 - UP * 0.9,
                hub - X * 1.72 - UP * 3.34,
                hub - X * 1.57 - UP * 3.75,
            ],
            0.085,
            SEAL,
        )
        cable(
            hull,
            [
                hub,
                hub + 0.75 * X - UP * 1.6,
                hub + 1.41 * X - UP * 2.86,
                hub + X * 1.36 - UP * 3.18,
            ],
            0.095,
            COPPER,
        )


def relay_band(hull, lit, warning):
    # The lamp follows the yaw bearing at the top of the telescopic jack.
    for k in range(8):
        a = tau * k / 8
        for y in (-0.39, 0.49):
            hull.belt(ORIGIN, (y, 1.69), (y + 0.1, 1.69), a, 0.79, STEEL, steps=2)
        lit.belt(
            ORIGIN,
            (-0.3, 1.67),
            (0.5, 1.67),
            a,
            0.58 if warning else 0.73,
            WHITE,
            steps=2,
        )
    return 2 if warning else 1


def laboratory(hull, lit):
    """Two pressure vessels cantilevered from a common field lab skid."""
    casing(
        hull,
        ORIGIN,
        [
            (-4.0, 11.2, 8.9, 1.2, NIGHT),
            (0.12, 11.2, 8.9, 1.2, STEEL),
            (0.39, 13.26, 11.88, 1.34, ALLOY),
            (0.86, 13.26, 11.88, 1.34, OXIDE),
            (1.0, 12.83, 11.38, 1.24, NIGHT),
        ],
    )
    for side in (-1, 1):
        for end in (-1, 1):
            foot = X * 5.62 * side + Z * 4.33 * end
            hull.lathe(
                foot,
                [
                    (-3.85, 0.65),
                    (0.2, 0.78),
                    (0.59, 0.96),
                    (0.86, 0.96),
                    (1.13, 0.74),
                    (1.28, 0.6),
                    (2.58, 0.54),
                ],
                [NIGHT, ALLOY, STEEL, OXIDE, NIGHT, IVORY],
                8,
            )
            hull.pipe(foot + UP * 2.4, foot - X * side * 1.02 + UP * 5.2, 0.21, STEEL)
    # Ceramic cylinder with a compressible gasket around each hatch.
    hull.lathe(
        UP * 6.11,
        [
            (-5.33, 4.87),
            (-4.76, 5.46),
            (-4.56, 5.51),
            (-4.42, 5.18),
            (-3.73, 5.18),
            (-3.52, 5.22),
            (3.52, 5.22),
            (3.69, 5.18),
            (4.56, 5.18),
            (4.71, 5.43),
            (5.02, 5.43),
            (5.48, 4.97),
        ],
        [TEAL, ALLOY, NIGHT, IVORY, OXIDE, CERAMIC, OXIDE, IVORY, NIGHT, TEAL, STEEL],
        n=20,
        axis=Z,
        slot=SHEET,
    )
    for side in (-1, 1):
        for j in range(3):
            pos = X * side * 5.25 + UP * 6.74 + Z * (j - 1) * 2.27
            hull.box(pos, (0.55, 2.44, 1.89), NIGHT)
            hull.plate(pos + X * side * 0.29, -Z * side * 0.84, UP * 0.93, WHITE, LENS)
            hull.pipe(
                pos + UP * 1.24 - Z * 1.03, pos + UP * 1.24 + Z * 1.03, 0.14, ALLOY
            )
        for i in (0, 1):
            origin = X * 4.99 * side + Z * ((i - 0.5) * 4.27)
            hull.lathe(
                origin,
                [
                    (1.12, 0.94),
                    (1.72, 1.05),
                    (2.0, 0.97),
                    (3.87, 0.97),
                    (4.28, 0.89),
                    (4.51, 0.68),
                ],
                [NIGHT, ALLOY, OXIDE, ALLOY, IVORY],
                12,
            )
            hull.plate(
                origin + UP * 2.96 + X * side,
                -Z * side * 0.76,
                UP * 0.64,
                WHITE,
                GRILLE,
            )
    for end in (-1, 1):
        outside = Z * end
        right = X * end
        p = outside * 5.42 + UP * 5.9
        hatch(
            hull,
            p,
            0 if end == 1 else pi,
            5.45,
            7.22,
            [
                (-0.56, 0.14, NIGHT),
                (0.15, 0, IVORY),
                (0.47, 0.17, TEAL),
                (0.58, 0.43, STEEL),
                (0.52, 0.5, NIGHT),
                (0.18, 0.62, OXIDE),
                (0.28, 0.91, IVORY),
            ],
            cut=1.12,
        )
        hull.plate(p + outside * 0.31 + UP * 1.16, right * 1.52, UP * 0.98, WHITE, LENS)
        hull.plate(
            p + outside * 0.31 - UP * 0.93, right * 1.71, UP * 0.64, WHITE, INTAKE
        )
        hull.pipe(
            p + outside * 0.43 - UP * 1.92 - right * 1.47,
            p + outside * 0.43 - UP * 1.92 + right * 1.47,
            0.15,
            NIGHT,
        )
        for i in range(4):
            step = p + outside * (0.64 + i * 0.43) - UP * (3.71 + 0.45 * i)
            hull.box(step, (4.68, 0.42, 0.49), STEEL)
            hull.plate(step + outside * 0.25, right * 2.27, UP * 0.15, WHITE, HAZARD)
        for signum in (-1, 1):
            seal = p + right * 3.17 * signum
            hull.pipe(seal - UP * 1.82, seal + UP * 1.87, 0.21, ALLOY)
            hull.pipe(
                seal + UP * 1.89, p + UP * 2.72 + right * 1.94 * signum, 0.22, ALLOY
            )
        hull.box(p + UP * 3.88, (4.41, 1.65, 0.25), TEAL)
        hull.plate(
            p + UP * 3.88 + outside * 0.153, right * 2.07, UP * 0.765, WHITE, LAB
        )
    casing(
        hull,
        UP * 10.59,
        [
            (-1.1, 8.56, 8.43, 0.69, NIGHT),
            (0.51, 8.56, 8.43, 0.69, STEEL),
            (0.82, 8.19, 8.43, 0.59, ALLOY),
            (1.55, 8.19, 8.43, 0.59, TEAL),
            (1.72, 7.38, 8.18, 0.53, CERAMIC),
        ],
    )
    for side in (-1, 1):
        r = side * Z
        hull.pipe(UP * 12.22 + r * 3.38, UP * 13.87 + r * 3.38, 0.43, STEEL)


def radiator(hull, lit, broken):
    """Finned heat exchangers connected to a rolling solar collector."""
    hull.lathe(
        ORIGIN,
        [(-1.23, 0.63), (1.14, 0.67), (1.7, 0.76), (2.08, 0.45)],
        [STEEL, OXIDE, IVORY],
        n=12,
    )
    for j in (-1, 0, 1):
        hull.pipe(
            UP * 0.2 - X * 5.72 + Z * j * 3.5,
            UP * 0.2 + X * 5.72 + Z * j * 3.5,
            0.21,
            ALLOY,
            n=8,
        )
    for side in (-1, 1):
        for i in (-1, 0, 1):
            pos = X * side * 3.72 + UP * 0.41 + Z * 2.9 * i
            if broken and side == 1 and i == 0:
                continue
            tilt = -0.40 if broken and side == 1 else -0.08
            hull.box(pos, (5.7, 0.32, 2.71), SOOT if broken else IVORY, tilt=tilt)
            normal = UP * cos(tilt) - Z * sin(tilt)
            across = Z * cos(tilt) + UP * sin(tilt)
            hull.plate(
                pos + normal * 0.17,
                X * 2.67,
                -across * 1.25,
                SOOT if broken and side == 1 else WHITE,
                PV,
            )
        for i in range(5):
            at = X * side * 1.8 + Z * (i - 2) * 0.85
            hull.pipe(at - UP * 0.86, at + UP * 0.1, 0.19, STEEL)
    if not broken:
        lit.lathe(
            ORIGIN, [(1.93, 0.49), (2.58, 0.49), (2.81, 0.23)], [WHITE, WHITE], n=12
        )
    else:
        cable(
            hull,
            [
                0.53 * X + 0.41 * UP,
                X * 3 - UP * 0.64,
                X * 4.86 - UP * 2.19,
                X * 6.29 - UP * 3.62,
            ],
            0.083,
            COPPER,
        )
        lit.lathe(ORIGIN, [(1.93, 0.49), (2.31, 0.49)], [WHITE], n=12)
    return 2 if broken else 3


def crossing(hull, lit):
    """Crossing pivot tower. The two towers sit clear of the public track."""
    casing(
        hull,
        ORIGIN,
        [
            (-5, 2.14, 3.31, 0.37, STEEL),
            (0.17, 2.14, 3.31, 0.37, STEEL),
            (0.34, 3.08, 4.34, 0.5, ALLOY),
            (0.61, 3.08, 4.34, 0.5, OXIDE),
            (0.76, 2.88, 4.21, 0.49, IVORY),
            (1.72, 2.88, 4.21, 0.49, STEEL),
            (1.93, 2.36, 3.22, 0.28, NIGHT),
            (2.06, 2.36, 3.22, 0.26, TEAL),
            (3.82, 2.26, 3.12, 0.28, ALLOY),
            (4.24, 2.0, 2.99, 0.31, NIGHT),
        ],
    )
    for end in (-1, 1):
        p = Z * end * 1.61
        hull.plate(p + UP * 2.83, X * end * 0.81, UP * 0.49, WHITE, GRILLE)
        hull.plate(
            p + Z * end * 0.52 + UP * 1.25, X * end * 1.0, UP * 0.36, WHITE, HAZARD
        )
        hull.pipe(
            p + UP * 3.76 - Z * end * 0.27, p + UP * 6.89 - Z * end * 0.27, 0.41, STEEL
        )
        hull.lathe(
            UP * 5.61,
            [(-0.66, 0.78), (0.03, 0.81), (0.29, 0.74), (0.43, 0.49), (0.47, 0.31)],
            [TEAL, ALLOY, OXIDE, ALLOY],
            n=12,
            axis=Z * end,
        )
    origin = -X * 0.95 - Z * 0.82
    hull.lathe(
        origin,
        [
            (1.81, 0.36),
            (4.47, 0.42),
            (5.01, 0.47),
            (8.02, 0.33),
            (8.26, 0.64),
            (9.89, 0.64),
        ],
        [NIGHT, VERMILION, IVORY, STEEL, TEAL],
        n=12,
    )
    hull.lathe(
        origin,
        [(10.83, 0.72), (11.05, 0.69), (11.38, 0.51), (11.53, 0.32)],
        [SEAL, IVORY, STEEL],
        n=12,
    )
    for side in (-1, 1):
        hull.pipe(
            origin + side * X * 0.64 + UP * 9.79,
            origin + side * X * 0.64 + UP * 10.94,
            0.09,
            STEEL,
        )


def arm(hull, lit):
    """An eight-meter lattice arm. Positive X points to the other pivot."""
    hull.lathe(
        ORIGIN,
        [(-1.25, 0.74), (-0.84, 0.99), (0.84, 0.99), (1.25, 0.74)],
        [STEEL, VERMILION, STEEL],
        n=16,
        axis=Z,
    )
    hull.box(-X * 1.55, (1.68, 2.29, 1.24), TEAL)
    for end in (-1, 1):
        hull.plate(-X * 1.63 + Z * 0.64 * end, X * 0.65 * end, UP * 0.93, WHITE, HAZARD)
    for y in (-0.67, 0.67):
        for j in range(4):
            hull.box(
                X * (j * 1.89 + 1.22) + UP * y,
                (1.9, 0.38, 0.65),
                IVORY if (j + (y > 0)) % 2 else VERMILION,
            )
    for j in range(6):
        a, b = X * (1.24 * j + 0.64), X * (1.24 * (j + 1) + 0.64)
        hull.pipe(a - UP * 0.69, b + UP * 0.69, 0.119, ALLOY, n=6)
        hull.pipe(a + UP * 0.69, b - UP * 0.69, 0.083, STEEL, n=6)
    hull.box(X * 7.99, (0.49, 1.63, 0.83), OXIDE)
    hull.box(X * 4.97, (3.94, 2.35, 0.79), NIGHT)
    for end in (-1, 1):
        hull.plate(X * 4.97 + Z * end * 0.41, X * end * 1.87, UP * 1.07, WHITE, POWER)


def signal(hull, lit, warning):
    origin = -X * 0.95 - Z * 0.82
    lit.lathe(origin, [(9.78, 0.64), (10.95, 0.66)], [WHITE], n=12)
    if warning:
        for end in (-1, 1):
            lit.box(UP * 8.68 + origin + Z * end * 0.61, (1.09, 0.26, 0.17), WHITE)
    else:
        for end in (-1, 1):
            lit.box(UP * 8.92 + origin + Z * end * 0.61, (0.24, 1.18, 0.17), WHITE)
    return 2 if warning else 1


def receiver(hull, lit):
    """The research spectrometer bolts to the Nansen roof bearing."""
    hull.lathe(
        ORIGIN,
        [
            (-0.68, 2.04),
            (0.37, 2.28),
            (0.61, 2.02),
            (0.73, 1.83),
            (2.82, 1.83),
            (3.12, 1.67),
            (3.43, 1.42),
            (3.72, 0.84),
            (4.22, 0.69),
        ],
        [STEEL, ALLOY, TEAL, CERAMIC, NIGHT, TEAL, VERMILION, STEEL],
        16,
    )
    for i in range(4):
        u, v = frame(i * pi / 2)
        hull.plate(v * 1.865 + UP * 1.69, u * 1.11, UP * 0.81, WHITE, HEAT)
    hull.pipe(UP * 3.65, UP * 6.41, 0.26, NIGHT, 12)
    hull.lathe(ORIGIN, [(5.49, 0.38), (6.46, 0.54), (6.79, 0.46)], [ALLOY, TEAL], 12)
    lit.lathe(ORIGIN, [(6.64, 0.32), (7.29, 0.26), (7.36, 0.17)], [WHITE, WHITE], 12)
    return 1


def optic(hull, lit):
    """One hinged collector. The pivot sits on the short edge at x=0."""
    for side in (-1, 1):
        hull.pipe(0.18 * X + side * Z * 0.67, X * 4.87 + side * Z * 1.81, 0.21, STEEL)
        hull.pipe(Z * side * 0.37, UP * 0.24 + X * 1.91 + Z * side * 1.96, 0.11, BRASS)
    hull.pipe(-Z * 1.13, Z * 1.13, 0.32, VERMILION, 12, caps=True)
    hull.box(UP * 0.34 + X * 4.92, (6.81, 0.43, 3.82), IVORY)
    for i in range(3):
        hull.plate(UP * 0.57 + X * (2.77 + i * 2.14), X * 0.98, -Z * 1.77, WHITE, PV)
        hull.plate(
            UP * 0.108 + X * (2.77 + i * 2.14), X * 0.98, Z * 1.77, ALLOY, GRILLE
        )
    hull.box(UP * 0.32 + X * 8.25, (0.44, 0.57, 3.81), OXIDE)
    lit.box(UP * 0.37 + X * 8.49, (0.11, 0.32, 3.5), WHITE)
    return 1


def tray(hull, lit, material):
    """Insulated pallet of fragile glass, fractured obsidian or fired ceramic."""
    casing(
        hull,
        ORIGIN,
        [
            (-1.89, 7.1, 5.4, 0.71, NIGHT),
            (0.16, 7.1, 5.4, 0.71, ALLOY),
            (0.41, 7.58, 5.89, 0.86, TEAL),
            (0.62, 7.58, 5.89, 0.86, STEEL),
            (0.99, 7.26, 5.51, 0.71, NIGHT),
        ],
    )
    for side in (-1, 1):
        for front in (-1, 1):
            post = X * side * 3.21 + Z * front * 2.22
            hull.lathe(
                post,
                [(0.65, 0.224), (1.31, 0.27), (2.91, 0.19), (3.02, 0.29), (3.14, 0.25)],
                [VERMILION, IVORY, ALLOY, STEEL],
                8,
            )
        for height in (1.42, 2.77):
            hull.pipe(
                Z * side * 2.22 - X * 3.25 + UP * height,
                Z * side * 2.22 + X * 3.25 + UP * height,
                0.122,
                ALLOY,
                n=6,
            )
        hull.box(Z * side * 2.4 + UP * 2.11, (2.21, 1.41, 0.18), STEEL)
        hull.plate(Z * side * 2.51 + UP * 2.11, X * side * 1.03, UP * 0.62, WHITE, HAB)
    for i in range(8):
        # Slab spacing and end cuts differ for native glass and ceramic.
        thick = 0.38 + 0.09 * sin(i * 4.3)
        h = 4.9 + 0.83 * cos(i * 7.31)
        x = i * 0.742 - 2.59
        if material == "obsidian":
            p = X * x
            rings = []
            for y, r, off in [
                (0.79, 1.0, 0.0),
                (2.94, 0.91, 0.11),
                (h - 0.7, 0.78, -0.13),
                (h + 0.38, 0.5, -0.32),
            ]:
                outline = np.array(
                    [
                        (-0.32, -1.87),
                        (0.15, -1.83),
                        (0.33, -0.97),
                        (0.32, 1.82),
                        (-0.21, 1.89),
                        (-0.32, 0.39),
                    ]
                )
                rings.append(
                    p
                    + UP * y
                    + np.outer(outline[:, 0] * r + off, X)
                    - np.outer(outline[:, 1] * r, Z)
                )
            hull.sweep(rings, [NIGHT, BLUE, GLASS], LENS)
            hull.pipe(
                p + UP * (h - 0.72) - X * 0.31 - Z * 0.98,
                p + UP * (h + 0.43) - X * 0.43 + Z * 0.63,
                0.048,
                COPPER,
                n=5,
            )
        else:
            frame_at = X * x
            hull.box(
                frame_at + UP * (0.86 + h * 0.5),
                (thick, h, 3.62),
                AQUA if i % 3 else PLATE,
                slot=LENS,
            )
            for offset in (-1, 1):
                hull.box(
                    frame_at + UP * (0.86 + h * 0.5) + Z * offset * 1.83,
                    (thick + 0.08, h, 0.16),
                    IVORY if i % 2 else TEAL,
                )
            hull.box(frame_at + UP * (0.92 + h), (thick + 0.09, 0.14, 3.69), ALLOY)
            hull.box(
                frame_at + UP * (0.97 + h) + Z * (0.95 - i * 0.18),
                (thick + 0.12, 0.19, 0.54),
                BRASS,
            )


def colony(hull, lit, stocked):
    """Fertile folded cups around a permanent dark mat of exposed rhizomes."""
    ochre = (0.76, 0.28, 0.052)
    coral = (0.71, 0.117, 0.046)
    peat = (0.10, 0.048, 0.054)
    frond = (0.085, 0.225, 0.162)
    for i in range(11):
        angle = i * 2.39996
        across, out = frame(angle)
        reach = 3.3 + (i * 3) % 5
        at = out * reach + UP * 1.63
        if not stocked:
            elbow = out * 2.1 + across * 1.2 + UP * 2.19
            hull.pipe(UP * 0.38, elbow, 0.57, peat)
            hull.pipe(elbow, at, 0.34, frond)
            hull.lathe(
                at,
                [
                    (-3.6, 0.6),
                    (-0.12, 1.23),
                    (0.48, 0.94),
                    (0.91, 0.6),
                    (1.01, 0.55),
                    (0.62, 0.34),
                    (0.60, 0.08),
                ],
                [peat, frond, peat, ochre, coral, peat],
                n=9,
            )
            continue
        height = 3.1 + (i * 5) % 7
        neck = at + UP * height * 0.68 + out * 0.97 + across * 0.53
        hull.pipe(at, neck, 0.34, frond)
        axis = UP + out * (0.47 + i % 3 * 0.17)
        axis /= np.linalg.norm(axis)
        radius = 1.16 + i % 4 * 0.29
        hull.lathe(
            neck,
            [
                (0.0, 0.39),
                (0.82, 0.52),
                (1.37, radius * 0.79),
                (2.13, radius),
                (2.28, radius * 1.02),
                (2.17, radius * 0.85),
                (1.4, 0.45),
                (1.29, 0.14),
            ],
            [peat, coral, ochre, IVORY, ochre, coral, peat],
            n=12,
            axis=axis,
        )
        lit.lathe(
            neck,
            [(1.3, 0.29), (1.85, 0.56), (2.15, 0.44), (2.32, 0.12)],
            [AMBER, AMBER, AMBER],
            n=8,
            axis=axis,
        )
        for j in range(6):
            a = tau * j / 6
            rib = across * cos(a) + np.cross(axis, across) * sin(a)
            hull.pipe(
                neck + axis * 0.67 + rib * 0.36,
                neck + axis * 2.07 + rib * radius,
                0.088,
                coral,
                n=5,
            )
    return 3


def console(hull, lit):
    """A field control: a plinth, a sloped desk facing +Z and a signal mast."""
    casing(
        hull,
        ORIGIN,
        [
            (-4, 6.4, 5.2, 0.7, STEEL),
            (0.35, 6.4, 5.2, 0.7, STEEL),
            (0.6, 7.6, 6.2, 0.9, ALLOY),
            (1.0, 7.6, 6.2, 0.9, OXIDE),
            (1.2, 5.6, 4.2, 0.6, IVORY),
            (6.6, 5.0, 3.6, 0.6, TEAL),
            (7.6, 5.6, 4.4, 0.6, NIGHT),
        ],
    )
    hull.plate(Z * 2.05 + UP * 3.9, X * 1.7, UP * 1.7, WHITE, GRILLE)
    # The desk leans toward whoever stands in front of it.
    desk = UP * 8.7 + Z * 0.7
    hull.box(desk, (8.4, 1.3, 5.6), IVORY, tilt=-0.5)
    hull.box(desk + UP * 0.58 + Z * 0.31, (7.2, 0.5, 4.4), NIGHT, tilt=-0.5)
    for i in range(3):
        at = desk + X * (i - 1) * 2.1 + UP * 0.76 + Z * 0.42
        hull.lathe(
            at,
            [(0, 0.66), (0.35, 0.66), (0.5, 0.5)],
            [ALLOY, (VERMILION, IVORY, TEAL)[i]],
            n=12,
            axis=UP * cos(0.5) + Z * sin(0.5),
        )
    # A handwheel on the side, big enough to read from the follow camera.
    hub = X * 3.1 + UP * 5.2
    hull.pipe(hub - X * 0.6, hub + X * 1.5, 0.34, STEEL, 10, caps=True)
    rim = [
        hub + X * 1.4 + (UP * cos(a) + Z * sin(a)) * 1.9
        for a in np.linspace(0, tau, 13)
    ]
    for a, b in itertools.pairwise(rim):
        hull.pipe(a, b, 0.3, VERMILION, 7)
    for a in range(3):
        spoke = UP * cos(a * tau / 3) + Z * sin(a * tau / 3)
        hull.pipe(hub + X * 1.4, hub + X * 1.4 + spoke * 1.9, 0.2, ALLOY, 6)
    mast = -Z * 2.3
    hull.lathe(
        mast,
        [(0.8, 0.85), (7.8, 0.72), (8.2, 0.95), (9.0, 0.95), (9.3, 0.55), (19.4, 0.46)],
        [STEEL, NIGHT, VERMILION, NIGHT, IVORY],
        n=12,
    )
    hull.lathe(
        mast,
        [(19.4, 0.95), (19.9, 1.05), (20.1, 0.8)],
        [STEEL, NIGHT],
        n=12,
    )
    hull.lathe(
        mast,
        [(22.0, 0.95), (22.3, 1.05), (22.8, 0.5)],
        [NIGHT, VERMILION],
        n=12,
    )
    for side in (-1, 1):
        post = mast + X * side * 0.9
        hull.pipe(post + UP * 19.7, post + UP * 22.2, 0.11, STEEL, 6)
    cable(
        hull,
        [
            mast + X * 0.7 + UP * 9.2,
            mast + X * 1.5 + UP * 5.4,
            mast + X * 2.6 - Z * 0.6 + UP * 1.6,
            mast + X * 3.6 - Z * 1.5 - UP * 0.6,
        ],
        0.24,
        SEAL,
    )


def console_arm(hull, lit):
    """The signal paddle, pivoting on Z. Up means the control is unused."""
    hull.lathe(
        ORIGIN,
        [(-0.9, 0.7), (-0.7, 0.9), (0.7, 0.9), (0.9, 0.7)],
        [STEEL, NIGHT, STEEL],
        n=14,
        axis=Z,
    )
    hull.box(X * 1.9, (2.6, 0.55, 0.5), STEEL)
    hull.box(X * 4.3, (2.6, 2.3, 0.45), VERMILION)
    hull.box(X * 6.1, (1.0, 2.3, 0.45), WHITE)
    hull.box(X * 7.5, (1.8, 2.3, 0.45), VERMILION)
    hull.box(-X * 1.5, (1.6, 1.3, 0.8), NIGHT)


def console_ready(hull, lit):
    """The lamps that burn while the control can still be used."""
    lit.lathe(-Z * 2.3, [(20.0, 0.72), (22.1, 0.72)], [WHITE], n=12)
    lit.box(UP * 10.35 - Z * 1.55, (5.6, 0.4, 0.3), WHITE)
    return 3


def main(path):
    kit = FieldKit()
    # Scene numbers are the viewer's Bevy asset labels.
    kit.part("Relay base", relay)
    kit.part("Steerable dish", reflector, False)
    kit.part("Fractured reflector", reflector, True)
    kit.part("Link", relay_band, False)
    kit.part("Relay warning", relay_band, True)
    kit.part("Field laboratory", laboratory)
    kit.part("Heat recovery", radiator, False)
    kit.part("Damaged collector", radiator, True)
    kit.part("Crossing pivot", crossing)
    kit.part("Crossing arm", arm)
    kit.part("Open crossing", signal, False)
    kit.part("Closed crossing", signal, True)
    kit.part("Spectrometer", receiver)
    kit.part("Optic wing", optic)
    kit.part("Perennial rhizomes", colony, False)
    kit.part("Fertile cups", colony, True)
    kit.part("Field console", console)
    kit.part("Console signal", console_arm)
    kit.part("Console lamps", console_ready)
    path.mkdir(exist_ok=True, parents=True)
    kit.save(path / "thaw_fieldworks.glb")
    # Custom appearance packs refer to scene zero of a standalone GLB.
    for material in ("obsidian", "silica"):
        stock = FieldKit(size=256)
        stock.part(f"{material.title()} stock", tray, material)
        stock.save(path / f"thaw_{material}_stock.glb")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    main(parser.parse_args().output)
