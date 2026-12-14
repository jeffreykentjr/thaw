"""Machinery along the survey line, in the station's material language."""

from math import cos, pi, sin, tau

import numpy as np
from PIL import Image

from polar_station import (
    ALLOY,
    AQUA,
    BRASS,
    COAT,
    COPPER,
    GLASS,
    GRILLE,
    HAZARD,
    IVORY,
    LENS,
    LIVERY,
    NIGHT,
    OXIDE,
    PV,
    SEAL,
    SNOW,
    STEEL,
    TEAL,
    UP,
    VERMILION,
    WHITE,
    X,
    Z,
    Fabrication,
    casing,
    chart,
    frame,
    hatch,
    unit,
)


def foundation(hull, w, d):
    """Buried abutments under a raised octagonal deck."""
    casing(
        hull,
        np.zeros(3),
        [
            (-5.7, w - 2.2, d - 1.9, 0.83, NIGHT),
            (-0.32, w - 2.2, d - 1.9, 0.83, STEEL),
            (0.14, w, d, 1.0, TEAL),
            (0.54, w, d, 1.0, ALLOY),
            (0.66, w - 0.49, d - 0.49, 0.96, NIGHT),
            (0.68, w - 0.6, d - 0.6, 0.83, NIGHT),
        ],
    )
    for sx in (-1, 1):
        for sz in (-1, 1):
            hull.lathe(
                (sx * (w / 2 - 1.16), 0, sz * (d / 2 - 1.15)),
                [(-5.46, 0.57), (-0.46, 0.57), (0.18, 0.65), (0.76, 0.56), (0.94, 0.37)],
                [STEEL, ALLOY, OXIDE, ALLOY],
                8,
            )
    for side in (-1, 1):
        hull.plate(
            Z * side * (d / 2 + 0.02) + UP * 0.34, side * X * (w * 0.25), UP * 0.18, WHITE, HAZARD
        )


def hub(hull, lamps):
    """An offset listening dish on a fork mount and a small tracking cabin."""
    foundation(hull, 14.85, 10.96)
    p = -X * 2.71
    casing(
        hull,
        p,
        [
            (0.58, 7.2, 8.0, 1.45, STEEL),
            (1.12, 7.81, 8.8, 1.74, OXIDE),
            (2.54, 7.81, 8.8, 1.74, IVORY),
            (2.94, 7.79, 8.56, 1.61, NIGHT),
            (5.08, 7.01, 7.67, 1.67, TEAL),
            (5.29, 7.91, 8.55, 1.75, IVORY),
            (5.74, 7.77, 8.47, 1.72, SNOW),
            (6.09, 6.86, 7.82, 1.54, SNOW),
        ],
    )
    for i in range(4):
        yaw = i * pi / 2
        u, out = frame(yaw)
        r = 3.85 if i % 2 else 4.21
        span = 1.7 if not i % 2 else 1.97
        hull.box(p + out * r + UP * 4.04, (span * 2.32, 1.78, 0.21), GLASS, yaw, 0.2, LENS)
        for side in (-1, 1):
            lamps.box(
                p + out * (r + 0.16) + UP * 4.21 + u * side * span * 0.53,
                (span * 0.84, 1.09, 0.14),
                WHITE,
                yaw,
                0.2,
            )
        hull.plate(p + out * (r + 0.31) + UP * 1.76, u * 1.05, UP * 0.65, WHITE, LIVERY)
    # The insulated feed rises between the fork cheeks.
    s = X * 4.24 - Z * 1.66
    hull.lathe(
        s,
        [(0.59, 2.02), (1.33, 1.8), (1.94, 1.8), (2.27, 1.27), (3.11, 1.32)],
        [IVORY, TEAL, NIGHT, ALLOY],
        12,
    )
    for sign in (-1, 1):
        hull.pipe(s + UP * 2 + X * sign * 1.11, s + UP * 6.3 + X * sign * 0.78, 0.34, ALLOY, 8)
    hull.pipe(s + UP * 6.17 - X * 1.3, s + UP * 6.17 + X * 1.3, 0.52, VERMILION, 10, caps=True)
    n = unit(UP - 0.43 * Z)
    joint = s + UP * 6.16
    hull.lathe(
        joint,
        [
            (0, 0.91),
            (0.57, 1.82),
            (1.06, 2.66),
            (1.26, 2.72),
            (1.36, 2.59),
            (0.86, 1.31),
            (0.74, 0.29),
        ],
        [TEAL, IVORY, OXIDE, IVORY, IVORY, SNOW],
        16,
        axis=n,
    )
    apex = joint + n * 2.73
    for a in (0, tau / 3, -tau / 3):
        hull.pipe(
            joint + n * 1.37 + (cos(a) * X + sin(a) * np.cross(n, X)) * 2.58, apex, 0.085, STEEL, 6
        )
    lamps.lathe(apex, [(-0.51, 0.24), (0.22, 0.25)], [WHITE], 8, axis=n)
    panel = X * 4.16 + Z * 3.29 + UP * 3.63
    hull.box(panel, (4.31, 3.13, 0.27), ALLOY, tilt=1.17)
    hull.plate(
        panel + (Z * cos(1.17) + UP * sin(1.17)) * 0.16,
        X * 2.04,
        (UP * cos(1.17) - Z * sin(1.17)) * 1.46,
        WHITE,
        PV,
    )
    for sign in (-1, 1):
        hull.pipe(panel - UP * 3.12 + X * sign * 1.55, panel + X * sign * 1.55, 0.16, STEEL)


def pylon(hull, lamps):
    """A triangulated survey tripod and rotating optical baseline."""
    center = np.zeros(3)
    hull.lathe(
        center,
        [
            (-5.7, 1.89),
            (0.46, 1.89),
            (0.78, 2.13),
            (2.26, 1.96),
            (2.7, 1.43),
            (4.36, 1.26),
            (4.73, 0.99),
            (9.65, 0.62),
        ],
        [NIGHT, STEEL, TEAL, IVORY, STEEL, ALLOY, IVORY],
        12,
    )
    for i in range(3):
        a = pi / 2 + i * tau / 3
        u, out = frame(a)
        foot = center + out * 3.22
        hull.lathe(foot, [(-4.46, 0.43), (0.21, 0.49), (0.78, 0.42)], [STEEL, OXIDE], 8)
        hull.pipe(foot + UP * 0.69, out * 0.76 + UP * 8, 0.33, VERMILION)
        hull.pipe(foot + UP * 0.69, out * 2.67 + UP * 2.39, 0.45, STEEL)
        hull.pipe(out * 2.43 + UP * 2.56, out * 0.31 + UP * 4.56, 0.19, ALLOY)
        hull.pipe(out * 0.92 + UP * 6.65, out * 0.31 + UP * 9.33, 0.36, ALLOY)
        hull.plate(out * 1.37 + UP * 3.22, u * 0.56, UP * 0.43, WHITE, GRILLE)
    hull.lathe(
        center,
        [
            (8.56, 1.19),
            (9.34, 1.24),
            (9.65, 1.62),
            (10.03, 1.57),
            (10.68, 1.42),
            (11.04, 1.06),
            (12.68, 0.71),
            (13.27, 0.79),
        ],
        [TEAL, STEEL, ALLOY, NIGHT, IVORY, VERMILION, IVORY],
        12,
    )
    # A horizontal camera with a hood, a blue lens and a circular mask.
    for sign in (-1, 1):
        lens = center + UP * 10.21
        hull.lathe(
            lens,
            [(0.96, 0.62), (1.66, 0.78), (1.84, 0.76), (1.91, 0.62), (1.95, 0.48), (1.97, 0.39)],
            [IVORY, TEAL, ALLOY, NIGHT, AQUA],
            12,
            axis=Z * sign,
        )
        hull.pipe(lens + X * 1.38 * sign, lens + X * 3.12 * sign, 0.18, STEEL)
        hull.lathe(
            lens + X * 3.11 * sign, [(-0.97, 0.32), (0.78, 0.34), (0.97, 0.22)], [OXIDE, IVORY], 8
        )
    lamps.lathe(center, [(13.17, 0.61), (13.86, 0.65), (14.21, 0.35)], [WHITE, WHITE], 10)


def sampler(hull, lamps):
    """Chilled specimen wells served by a pivoting overhead carriage."""
    foundation(hull, 12.43, 9.52)
    p = X * -2.35
    hull.lathe(
        p,
        [
            (0.58, 2.6),
            (1.16, 2.92),
            (1.53, 2.89),
            (2.14, 2.62),
            (5.46, 2.62),
            (6.1, 2.78),
            (6.52, 2.83),
            (6.87, 2.53),
            (7.33, 1.61),
            (7.54, 0.9),
        ],
        [STEEL, IVORY, TEAL, NIGHT, TEAL, IVORY, SNOW, SNOW, ALLOY],
        16,
    )
    for i in range(8):
        a = i * tau / 8
        hull.belt(p, (2.29, 2.71), (5.38, 2.71), a, 0.69, AQUA, LENS, 3)
        lamps.belt(p, (2.71, 2.77), (5.11, 2.77), a, 0.17, WHITE, COAT, 2)
        hull.box(p + frame(a + 0.39)[1] * 2.72 + UP * 3.87, (0.21, 4.26, 0.27), ALLOY, a + 0.39)
    stand = X * 3.22 - Z * 2.31
    hull.lathe(
        stand,
        [
            (0.63, 1.26),
            (1.72, 1.27),
            (2.36, 0.78),
            (8.32, 0.53),
            (8.66, 0.91),
            (9.12, 0.87),
            (9.32, 0.61),
        ],
        [TEAL, NIGHT, IVORY, STEEL, OXIDE, ALLOY],
        12,
    )
    for sign in (-1, 1):
        target = X * 3.09 + Z * (1.39 * sign + 0.89)
        hull.lathe(
            target,
            [(0.57, 1.27), (1.95, 1.32), (2.35, 1.31), (2.71, 1.16), (2.79, 0.94), (2.31, 0.86)],
            [TEAL, IVORY, STEEL, ALLOY, NIGHT],
            12,
        )
        lamps.lathe(target, [(2.31, 0.84), (2.42, 0.85)], [WHITE], 10)
    boom = stand + UP * 8.86
    end = X * 3.12 + Z * 2.31 + UP * 8.86
    hull.box((end + boom) * 0.5, (1.21, 1.12, 5.8), VERMILION)
    hull.box((end + boom) * 0.5 + UP * 0.57, (1.29, 0.23, 5.92), IVORY)
    hull.pipe(end, end - UP * 3.34, 0.28, STEEL, 8)
    hull.lathe(end, [(-4.21, 0.69), (-3.47, 0.72), (-2.56, 0.52)], [NIGHT, ALLOY], 10)
    hull.pipe(p + UP * 1.94, X * 3.13 + UP * 1.94, 0.29, COPPER)


def track(hull, side):
    """Extrude the continuous belt and its cleats around five bogies."""
    rim = np.array(
        [
            (-6.32, 0.09),
            (6.11, 0.09),
            (7.74, 1.04),
            (8.05, 1.76),
            (7.83, 2.81),
            (7.01, 3.43),
            (-6.92, 3.43),
            (-7.82, 2.76),
            (-7.96, 1.87),
            (-7.52, 1.11),
        ]
    )
    hub = np.array((0.0, 1.8))

    def ring(z, scale):
        xy = (rim - hub) * scale + hub
        return np.outer(xy[:, 0], X) + np.outer(xy[:, 1], UP) + Z * z * side

    profiles = [
        ring(2.12, 1.0),
        ring(5.19, 1.0),
        ring(5.32, 0.95),
        ring(5.32, 0.83),
        ring(4.51, 0.81),
    ]
    if side < 0:
        profiles = [row[::-1] for row in profiles]
    hull.sweep(profiles, [SEAL, NIGHT, SEAL, STEEL])
    for x in (-6.16, -3.08, 0, 3.08, 6.16):
        p = X * x + UP * 1.78 + Z * 4.21 * side
        hull.lathe(
            p,
            [
                (0, 1.27),
                (0.64, 1.29),
                (0.83, 1.18),
                (0.94, 0.91),
                (0.79, 0.67),
                (0.83, 0.44),
                (1.11, 0.44),
                (1.17, 0.31),
            ],
            [NIGHT, SEAL, STEEL, ALLOY, NIGHT, OXIDE, ALLOY],
            12,
            axis=Z * side,
        )
    for a, b in zip(rim, np.roll(rim, -1, axis=0)):
        v = b - a
        n = max(1, round(np.linalg.norm(v) / 0.95))
        tangent = unit(X * v[0] + UP * v[1])
        normal = np.cross(tangent, Z)
        for j in range(n):
            x, y = a + (j + 0.5) * v / n
            c = X * x + UP * y + Z * 3.69 * side
            hull.plate(c + 0.12 * normal, tangent * 0.29, Z * 1.63, NIGHT)
            hull.plate(c + Z * side * 1.67, tangent * 0.29, -normal * side * 0.126, STEEL)
            for sign in (-1, 1):
                hull.plate(c + sign * tangent * 0.29, normal * 0.12, Z * sign * 1.63, SEAL)


def crawler(hull, lamps):
    """A split survey cab and a folded coring arm on twin steel tracks."""
    for side in (-1, 1):
        track(hull, side)
    hull.box((0, 2.67, 0), (14.07, 1.86, 6.44), STEEL)
    casing(
        hull,
        np.zeros(3),
        [
            (3.43, 15.5, 9.18, 0.86, SEAL),
            (3.79, 16.56, 10.71, 0.94, OXIDE),
            (4.59, 16.63, 10.71, 0.91, VERMILION),
            (4.86, 15.83, 10.14, 0.95, STEEL),
        ],
    )
    # Pressure cab. The narrow shoulder carries a single wraparound visor.
    p = X * 4.91
    casing(
        hull,
        p,
        [
            (4.01, 6.76, 8.34, 1.17, VERMILION),
            (5.62, 8.86, 9.38, 1.68, IVORY),
            (6.14, 8.53, 9.18, 1.59, NIGHT),
            (6.66, 8.32, 9.03, 1.64, GLASS),
            (9.11, 6.25, 7.48, 1.22, NIGHT),
            (9.48, 6.59, 7.83, 1.26, IVORY),
            (9.88, 6.39, 7.62, 1.22, SNOW),
            (10.18, 5.34, 6.59, 1.18, SNOW),
        ],
        LENS,
    )
    for side in (-1, 1):
        # A front and side pane meet at a solid rollover pillar.
        front = p + X * 3.71 + UP * 7.82 - Z * side * 1.35
        hull.box(front, (2.47, 2.41, 0.23), GLASS, pi / 2, 0.392, LENS)
        window = p + UP * 7.78 + side * Z * 4.18
        hull.box(window, (3.93, 2.33, 0.27), GLASS, 0 if side > 0 else pi, 0.3, LENS)
        hull.pipe(
            p + Z * side * 2.76 + UP * 6.05 + X * 4.19,
            p + Z * side * 2.48 + UP * 9.61 + X * 3.06,
            0.195,
            IVORY,
            6,
        )
        hull.box(p + X * 4.11 + UP * 4.89 + Z * side * 2.55, (0.54, 1.04, 1.71), NIGHT)
        lamps.box(p + X * 4.41 + UP * 4.91 + Z * side * 2.55, (0.19, 0.58, 1.28), WHITE)
    hull.pipe(p + X * 4.31 + UP * 6.47, p + X * 3.09 + UP * 9.43, 0.126, ALLOY)
    hull.box(p + X * 4.02 + UP * 3.89, (0.84, 0.73, 7.58), NIGHT)
    hull.plate(p + X * 4.46 + UP * 3.89, -Z * 2.52, UP * 0.31, WHITE, HAZARD)
    # The roof hatch opens clear of the stowed sampler. Its latch and
    # small defroster intake distinguish the cab from the assay locker.
    hatch_center = p + UP * 10.12
    hull.lathe(
        hatch_center,
        [(0, 1.92), (0.28, 1.95), (0.45, 1.71), (0.62, 1.64), (0.81, 1.27)],
        [NIGHT, ALLOY, TEAL, IVORY],
        16,
    )
    hull.box(hatch_center + UP * 0.87, (1.88, 0.24, 0.34), OXIDE)
    for sign in (-1, 1):
        start = p + Z * sign * 4.91 + UP * 4.73
        hull.pipe(start - X * 2.36, start - X * 2.36 + UP * 0.79, 0.105, ALLOY)
        hull.pipe(start - X * 2.36 + UP * 0.79, start + X * 1.9 + UP * 0.79, 0.105, ALLOY)
        hull.pipe(start + X * 1.9 + UP * 0.79, start + X * 1.9, 0.105, ALLOY)
        # The high-visibility strip is a footplate under the cab.
        hull.plate(start + Z * sign * 0.47 - UP * 0.55, X * sign * 2.66, UP * 0.176, WHITE, HAZARD)
    # The assay locker rides lower than the driver sightline.
    locker = -X * 3.71
    casing(
        hull,
        locker,
        [
            (4.42, 8.8, 8.52, 0.81, STEEL),
            (5.13, 8.92, 8.86, 0.85, TEAL),
            (7.52, 8.86, 8.77, 0.83, IVORY),
            (8.08, 8.49, 8.46, 0.87, SNOW),
            (8.22, 8.11, 8.03, 0.87, SNOW),
        ],
    )
    for side in (-1, 1):
        face = locker + UP * 6.39 + Z * 4.49 * side
        hatch(
            hull,
            face,
            0 if side > 0 else pi,
            7.33,
            2.51,
            [(-0.25, 0, STEEL), (0.29, 0.14, IVORY), (0.37, 0.35, TEAL)],
            0.5,
        )
        hull.plate(face + X * 1.84 + Z * 0.41 * side, side * X * 1.36, UP * 0.86, WHITE, LIVERY)
        hull.plate(face - X * 1.22 + Z * 0.41 * side, side * X * 1.43, UP * 0.72, WHITE, GRILLE)
    for i in (-1, 1):
        hull.plate(locker + UP * 8.25 + Z * i * 2.49, X * 3.25, -Z * 1.16, WHITE, PV)
    # The hinge axle is carried by the roof, with a hydraulic ram below
    # the arm. Both fork plates share the boom's load at the heel.
    mount = locker + X * 2.1 + UP * 8.17
    hull.lathe(mount, [(0, 1.41), (0.41, 1.49), (0.88, 1.06)], [NIGHT, BRASS], 12)
    hinge = mount + UP * 1.04
    elbow = -X * 5.95 + UP * 10.68
    crown = -X * 8.02 + UP * 8.66
    for a, b in ((hinge, elbow), (elbow, crown)):
        hull.pipe(a, b, 0.44, VERMILION, 6, slot=COAT)
    for joint in (hinge, elbow, crown):
        hull.pipe(joint - Z * 0.82, joint + Z * 0.82, 0.59, STEEL, 10, caps=True)
        hull.pipe(joint - Z * 0.87, joint + Z * 0.87, 0.32, BRASS, 10, caps=True)
    hull.pipe(hinge - UP * 0.36, elbow - UP * 0.53, 0.21, ALLOY)
    hull.pipe(hinge - UP * 0.36, (elbow + hinge) * 0.5 - UP * 0.45, 0.34, NIGHT)
    hull.lathe(
        crown,
        [(-2.98, 0.56), (-2.63, 0.82), (-1.79, 0.79), (-1.52, 0.48), (0, 0.31)],
        [ALLOY, TEAL, ALLOY, STEEL],
        10,
    )
    hull.box((-8.12, 6.17, 0), (0.34, 2.87, 2.13), STEEL)
    # Supply and return hoses follow the pivot, with slack at the joint.
    for sign in (-1, 1):
        route = [
            mount + Z * 0.94 * sign,
            hinge + UP * 0.61 + Z * 0.82 * sign,
            elbow + UP * 0.58 + Z * 0.78 * sign,
            crown + Z * 0.66 * sign,
            crown - UP * 1.72 + Z * 0.62 * sign,
        ]
        for a, b in zip(route, route[1:]):
            hull.pipe(a, b, 0.12, NIGHT, 6)
    lights_position = X * 6.83 + UP * 9.78
    hull.box(lights_position, (0.82, 0.52, 5.42), TEAL)
    for sign in (-1, 1):
        lamps.box(lights_position + Z * 1.44 * sign + X * 0.45, (0.12, 0.3, 2.36), WHITE)


SURVEY = {
    "transect_crawler": crawler,
    "transect_hub": hub,
    "transect_sampler": sampler,
    "transect_pylon": pylon,
}


def survey(scene, name, material_map):
    hull = Fabrication()
    lamps = Fabrication()
    SURVEY[name](hull, lamps)
    doc = scene.doc
    scene.rebuild_structure("Thaw polar survey")
    base, orm = chart()

    def tile(name, rgb):
        small = Image.fromarray(np.rint(np.clip(rgb, 0, 1) * 255).astype("uint8")).resize(
            (256, 256), Image.Resampling.LANCZOS
        )
        return dict(material_map(scene, name, np.asarray(small) / 255), texCoord=0)

    albedo = tile("Survey paint", base)
    masks = tile("Rolled metal and insulated glazing", orm)
    color = (0.08, 0.93, 0.75) if name == "transect_sampler" else (1.0, 0.54, 0.12)
    doc["materials"] = [
        dict(
            name="Survey kit",
            pbrMetallicRoughness=dict(baseColorTexture=albedo, metallicRoughnessTexture=masks),
            occlusionTexture=masks,
        ),
        dict(
            name="Survey lamps",
            pbrMetallicRoughness=dict(
                baseColorFactor=[*color, 1], metallicFactor=0, roughnessFactor=0.28
            ),
            emissiveFactor=color,
            extensions={"KHR_materials_emissive_strength": {"emissiveStrength": 2.65}},
        ),
    ]
    hull.install(scene, 0, scene.primitives)
    lamps.install(scene, 1, scene.primitives, shade=False)
