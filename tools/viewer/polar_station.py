"""Nansen's fabricated pressure shells in exported Y-up viewer coordinates.

The entrance keeps the sample receiver and original FX anchors. Build the
equipment from the same plates and finishes at each station. The station
uses one opaque material and one material for the powered glass.
"""

from functools import cache
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


# Linear pigments. The metal and roughness response comes from the chart.
IVORY = (0.90, 0.80, 0.63)
SNOW = (0.91, 0.97, 1.0)
OXIDE = (0.69, 0.079, 0.027)
VERMILION = (0.99, 0.15, 0.037)
TEAL = (0.018, 0.26, 0.28)
AQUA = (0.07, 0.67, 0.58)
NIGHT = (0.017, 0.034, 0.054)
SEAL = (0.007, 0.013, 0.020)
STEEL = (0.14, 0.22, 0.27)
ALLOY = (0.49, 0.58, 0.63)
BRASS = (0.86, 0.44, 0.089)
COPPER = (0.62, 0.23, 0.074)
GLASS = (0.022, 0.135, 0.20)
AMBER = (1.0, 0.59, 0.20)
WHITE = (1.0, 1.0, 1.0)
X, UP, Z = np.eye(3)

# One tile per surface family. The gaps round the edges protect the first
# three levels of mip filtering even on the narrow strokes of a sign.
COAT, SHEET, POLISHED, LENS, PANEL, PV, HAZARD, GRILLE = range(8)
NANSEN, LAB, POWER, HAB, INTAKE, HEAT, LIVERY, DIAL = range(8, 16)
TILE = 256
GUTTER = 12


def sign(tile, text, subtext, ground, ink):
    """Silkscreen large numerals and expedition markings on the actual panel."""
    root = Path(__file__).resolve().parents[2] / "thaw-viewer/assets/fonts/barlow"
    bold = root / "BarlowCondensed-Bold.ttf"
    image = Image.new("RGB", (768, 384), ground)
    draw = ImageDraw.Draw(image)
    draw.text(
        (384, 140),
        text,
        anchor="mm",
        fill=ink,
        font=ImageFont.truetype(str(bold), 236 if len(text) < 5 else 204),
    )
    draw.rectangle((50, 260, 718, 270), fill=ink)
    draw.text((384, 316), subtext, anchor="mm", fill=ink, font=ImageFont.truetype(str(bold), 66))
    tile[:] = np.array(image.resize((len(tile), len(tile)), Image.Resampling.LANCZOS)) / 255


@cache
def chart():
    """Bake formed seams, gasket shadows, polarized glazing and stencil paint."""
    base = np.ones((4 * TILE, 4 * TILE, 3), dtype=np.float32)
    orm = np.ones_like(base)
    n = TILE - 2 * GUTTER
    y, x = (np.mgrid[:n, :n] + 0.5) / n
    edge = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    ivory, crimson, blue = (245, 230, 205), (179, 53, 24), (19, 46, 59)
    labels = {
        NANSEN: ("NANSEN", "POLAR   SURVEY", blue, ivory),
        LAB: ("02", "FIELD   LAB", blue, ivory),
        POWER: ("03", "POWER", crimson, ivory),
        HAB: ("01", "AIRLOCK", crimson, ivory),
        INTAKE: ("IN", "SAMPLES", ivory, blue),
        HEAT: ("04", "THERMAL", blue, ivory),
    }
    for slot in range(16):
        j, i = divmod(slot, 4)
        tile = np.ones((n, n, 3))
        rough = np.full_like(x, 0.51)
        metal = np.full_like(x, 0.10)
        # Shallow relief along a rolled edge and a wash mark beneath it.
        occ = 1 - 0.095 * np.exp(-edge * 17)
        stain = np.sin(16 * x + 1.8 * np.sin(6 * y)) * np.sin(8 * y + 0.32 * np.cos(11 * x))
        if slot in labels:
            sign(tile, *labels[slot])
            # Matte lettering remains legible by the airlock's work lamp.
            rough[:] = 0.91
            metal[:] = 0.012
            if slot == NANSEN:
                tile *= 0.82
        elif slot == POLISHED:
            metal[:] = 0.81
            rough[:] = 0.28 + 0.045 * np.sin(y * 19)
            tile *= (0.93 + 0.07 * np.sin(3.4 * y))[..., None]
        elif slot == LENS:
            rough[:] = 0.17
            metal[:] = 0.36
            # The laminated upper portion has a soft gradient of blue dye.
            tile *= (0.58 + 0.42 * (1 - y) ** 0.58)[..., None]
            tile[:, :, 0] *= 0.72 + 0.28 * y
            # A broad, angled polarizer band and a dark reveal along the
            # top edge of the panes keep the arch readable from below.
            band = np.clip((x + 0.68 * y - 0.73) * 12, 0, 1) * np.clip(
                (0.92 - x - 0.68 * y) * 12, 0, 1
            )
            tile *= (0.94 + 0.26 * band - 0.14 * np.exp(-y * 7))[..., None]
            occ -= 0.29 * np.exp(-edge * 19)
        elif slot == SHEET:
            lip = np.exp(-(((edge - 0.025) * 95) ** 2))
            tile *= (0.98 - 0.13 * lip)[..., None]
            occ -= 0.25 * lip
            # Salt gathers beneath the standing seam at the panel joint.
            drain = np.exp(-(((np.abs(x - 0.5) - 0.39) * 78) ** 2)) * np.maximum(0, 1 - 3 * y)
            tile *= (1 - 0.16 * drain)[..., None]
            rough += 0.10 * drain
            # Four recessed fasteners in the wide pressed panels.
            d = np.hypot(np.abs(x - 0.5) - 0.428, np.abs(y - 0.5) - 0.428)
            occ -= 0.41 * np.exp(-(((d - 0.018) / 0.006) ** 2))
            bolt = np.clip((0.016 - d) * 430, 0, 1)
            tile *= (1 - 0.47 * bolt)[..., None]
            metal += 0.68 * bolt
            rough -= 0.21 * bolt
        elif slot == PANEL:
            joint = np.abs(np.sin(6 * pi * x)) < 0.1
            tile *= np.where(joint, 0.42, 0.84 + 0.16 * np.cos(12 * pi * x))[..., None]
            metal[:] = 0.36
            occ -= 0.28 * joint
        elif slot == PV:
            cell = (np.abs(np.sin(6 * pi * x)) < 0.075) | (np.abs(np.sin(5 * pi * y)) < 0.07)
            bus = np.abs(np.sin(24 * pi * x)) < 0.16
            tile[:] = (0.13, 0.24, 0.36)
            tile[cell] = (0.52, 0.68, 0.73)
            tile[bus] *= 1.23
            rough[:] = 0.2
            metal[:] = 0.48
        elif slot == HAZARD:
            tile[:] = (0.99, 0.64, 0.125)
            tile[(x * 6 + y * 0.8) % 1 < 0.5] = (0.09, 0.13, 0.16)
        elif slot == GRILLE:
            pitch = (y * 12) % 1
            tile *= np.where(pitch < 0.72, 0.47 + 0.52 * pitch, 0.20)[..., None]
            occ -= 0.39 * (pitch > 0.72)
            rough[:] = 0.44
            metal[:] = 0.56
        elif slot == LIVERY:
            tile[:] = (0.85, 0.26, 0.084)
            # Two tilted pressure ridges form the station insignia.
            for side in (0.27, 0.56):
                band = np.abs(x - side - 0.30 * (1 - y)) < 0.074
                tile[band] = (1.0, 0.95, 0.83)
        elif slot == DIAL:
            tile[:] = (0.052, 0.11, 0.15)
            r = np.hypot(x - 0.5, y - 0.5)
            a = np.arctan2(x - 0.5, 0.5 - y)
            marks = (r > 0.31) & (r < 0.44) & (abs(a) < 2.38) & (np.cos(a * 20) > 0.49)
            tile[marks] = (0.83, 1.0, 0.89)
            tile[(r > 0.28) & (r < 0.32) & (a < 0.92) & (a > -2.32)] = (0.02, 0.91, 0.82)
            tile[(r < 0.42) & (abs(a - 0.95) < 0.058)] = (1.0, 0.3, 0.02)
            tile[r < 0.10] = (0.96, 0.84, 0.64)
            rough[:] = 0.18
        else:
            tile *= (0.96 + 0.04 * np.cos(2 * pi * y))[..., None]
            occ -= 0.11 * np.exp(-edge * 8)
            rough += 0.04 * np.cos(9 * x + np.sin(3 * y))
        tile *= (0.967 + 0.031 * stain)[..., None]
        response = np.stack((occ, rough + 0.032 * stain, metal), axis=-1)
        for atlas, patch in ((base, tile), (orm, response)):
            atlas[j * TILE : (j + 1) * TILE, i * TILE : (i + 1) * TILE] = np.pad(
                patch, ((GUTTER, GUTTER), (GUTTER, GUTTER), (0, 0)), mode="edge"
            )
    return base, orm


def frame(angle):
    return np.array((cos(angle), 0, -sin(angle))), np.array((sin(angle), 0, cos(angle)))


def unit(v):
    return v / np.linalg.norm(v)


class Faces:
    def __init__(self):
        self.points = []
        self.normals = []
        self.colors = []
        self.uv = []
        self.indices = []

    def face(self, points, pigment, slot=COAT, uv=None, normal=None):
        p = np.asarray(points, float)
        if normal is None:
            normal = unit(np.cross(p[1] - p[0], p[2] - p[0]))
        if uv is None:
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)][: len(p)]
        origin = np.array((slot % 4, slot // 4)) * TILE + GUTTER
        self.uv.extend((origin + (TILE - 2 * GUTTER) * np.asarray(uv)) / (TILE * 4))
        k = len(self.points)
        self.points.extend(p)
        self.normals.extend([normal] * len(p))
        self.colors.extend(np.broadcast_to(pigment, (len(p), 3)))
        for j in range(2, len(p)):
            self.indices.extend((k, k + j - 1, k + j))

    def install(self, scene, material, primitive_list, shade=True):
        colors = np.asarray(self.colors, float)
        if shade:
            # Occluded toes, cooler underside paint, clean exposed bevels.
            h = np.asarray(self.points)[:, 1]
            up = np.asarray(self.normals)[:, 1]
            colors *= (0.71 + 0.29 * np.clip(up + 1, 0, 1))[:, None]
            colors *= (0.58 + 0.42 * np.clip((h - 0.8) / 4.3, 0, 1))[:, None]
        attrs = {
            key: scene.append(values, key)
            for key, values in (
                ("POSITION", self.points),
                ("NORMAL", self.normals),
                ("COLOR_0", np.clip(colors, 0, 1)),
                ("TEXCOORD_0", self.uv),
            )
        }
        primitive_list.append(
            dict(attributes=attrs, material=material, indices=scene.append(self.indices, "indices"))
        )


class Fabrication(Faces):
    """Each profile owns its structural rings, caps, overlaps and bevels."""

    def plate(self, center, right, up, pigment, slot=COAT):
        p = np.asarray(center)
        self.face([p - right - up, p + right - up, p + right + up, p - right + up], pigment, slot)

    def box(self, center, size, pigment, yaw=0, tilt=0, slot=COAT):
        u, w = frame(yaw)
        axes = (
            u * size[0] / 2,
            (UP * cos(tilt) - w * sin(tilt)) * size[1] / 2,
            (w * cos(tilt) + UP * sin(tilt)) * size[2] / 2,
        )
        for i, axis in enumerate(axes):
            for sign in (-1, 1):
                self.plate(
                    center + sign * axis, sign * axes[(i + 1) % 3], axes[(i + 2) % 3], pigment, slot
                )

    def sweep(self, profiles, colors, slot=COAT, caps=True):
        """Oriented sections run clockwise when seen from the start."""
        rings = np.asarray(profiles)
        if len(rings) != len(colors) + 1:
            raise ValueError("Each profile span needs a material")
        for a, b, c in zip(rings, rings[1:], colors):
            for j in range(len(a)):
                self.face([a[j - 1], a[j], b[j], b[j - 1]], c, slot)
        if caps:
            for ring, c in ((rings[0][::-1], colors[0]), (rings[-1], colors[-1])):
                mid = ring.mean(axis=0)
                # One continuous planar chart for the whole end plate.
                axes = np.argsort(np.ptp(ring, axis=0))[1:]
                uv = ring[:, axes]
                uv = (uv - uv.min(axis=0)) / np.ptp(uv, axis=0)
                center = uv.mean(axis=0)
                for j in range(len(ring)):
                    self.face([mid, ring[j - 1], ring[j]], c, COAT, [center, uv[j - 1], uv[j]])

    def lathe(self, origin, profile, colors, n=16, slot=COAT, phase=0, axis=UP, caps=True):
        axis = unit(np.asarray(axis, float))
        radial = unit(np.cross(axis, Z if abs(axis[2]) < 0.98 else X))
        around = np.cross(axis, radial)
        angles = np.arange(n) * tau / n + phase
        circle = np.outer(np.cos(angles), radial) + np.outer(np.sin(angles), around)
        rings = [origin + axis * y + circle * r for y, r in profile]
        self.sweep(rings, colors, slot, caps)

    def pipe(self, a, b, r, pigment, n=8, slot=POLISHED, caps=False):
        a, b = np.asarray(a), np.asarray(b)
        self.lathe(
            a, [(0, r), (np.linalg.norm(b - a), r)], [pigment], n, slot, axis=b - a, caps=caps
        )

    def belt(self, center, low, high, angle, span, pigment, slot=COAT, steps=1):
        """Cladding on a conical or cylindrical section with continuous UV."""
        angles = np.linspace(angle - span / 2, angle + span / 2, steps + 1)

        def at(a, point):
            y, r = point
            return center + UP * y + frame(a)[1] * r

        for j, (a, b) in enumerate(zip(angles, angles[1:])):
            u, t = j / steps, (j + 1) / steps
            self.face(
                [at(a, low), at(b, low), at(b, high), at(a, high)],
                pigment,
                slot,
                [(u, 1), (t, 1), (t, 0), (u, 0)],
            )


def chamfer(width, height, cut):
    w, h = width / 2, height / 2
    return np.array(
        [
            (-w + cut, -h),
            (w - cut, -h),
            (w, -h + cut),
            (w, h - cut),
            (w - cut, h),
            (-w + cut, h),
            (-w, h - cut),
            (-w, -h + cut),
        ]
    )


def hatch(kit, center, angle, width, height, layers, cut=0.8):
    """Depth and edge inset of successive sections of a formed hatch."""
    u, out = frame(angle)
    sections = []
    for depth, inset, _ in layers:
        shape = chamfer(width - 2 * inset, height - 2 * inset, max(0.03, cut - inset * 0.48))
        sections.append(center + out * depth + np.outer(shape[:, 0], u) + np.outer(shape[:, 1], UP))
    kit.sweep(sections, [c for _, _, c in layers[:-1]], caps=False)
    kit.face(
        sections[-1],
        layers[-1][2],
        SHEET,
        chamfer(
            width - 2 * layers[-1][1],
            height - 2 * layers[-1][1],
            max(0.03, cut - layers[-1][1] * 0.48),
        )
        / (width, -height)
        + 0.5,
    )


def airlock(hull, lights):
    angle = -pi / 4
    right, out = frame(angle)

    def at(x, y, d):
        return right * x + UP * y + out * d

    # A chamfered pressure seal meets the drum on either side of a flat
    # landing. The face carrying the work sample is in the original plane.
    hatch(
        hull,
        at(0, 8.86, 15.7),
        angle,
        12.38,
        16.54,
        [
            (0, 0, SEAL),
            (2.35, 0.12, STEEL),
            (3.1, 0.56, IVORY),
            (3.19, 0.79, VERMILION),
            (3.19, 1.22, OXIDE),
            (2.83, 1.48, STEEL),
            (2.83, 1.61, SEAL),
            (2.25, 1.67, NIGHT),
        ],
        1.8,
    )
    hatch(hull, at(0, 8.86, 17.96), angle, 8.74, 12.91, [(0, 0, STEEL), (0.065, 0.15, TEAL)], 0.92)
    hull.box(at(0, 8.87, 18.066), (0.15, 12.88, 0.095), SEAL, angle)
    hull.box(at(-1.188, 6.896, 18.04), (1.73, 1.64, 0.071), SEAL, angle)
    lights.box(at(-1.188, 6.896, 18.12), (1.1, 1.1, 0.14), AMBER, angle)
    hull.plate(at(1.79, 6.81, 18.047), right * 1.24, UP * 1.11, WHITE, HAB)
    hull.plate(at(-1.35, 5.53, 18.05), right * 0.81, UP * 0.33, WHITE, INTAKE)
    for s in (-1, 1):
        # Each leaf is stamped around its pressure seal and inspection
        # port. The lower slip plate protects the locking rods.
        center = s * 2.14
        for dx in (-1.83, 1.83):
            hull.box(at(center + dx, 8.99, 18.05), (0.075, 10.67, 0.089), STEEL, angle)
        hull.box(at(center, 9.67, 18.09), (3.68, 0.77, 0.15), NIGHT, angle)
        hull.plate(at(center, 9.69, 18.176), right * 1.73, UP * 0.19, WHITE, HAZARD)
        hull.box(at(center, 3.43, 18.079), (3.69, 0.56, 0.18), STEEL, angle)
        # Two sliding leaves and a narrow insulated view port at eye level.
        hull.box(at(s * 2.13, 12.13, 18.15), (3.61, 3.08, 0.33), NIGHT, angle)
        hull.box(at(s * 2.13, 12.13, 18.33), (3.26, 2.54, 0.16), GLASS, angle, slot=LENS)
        lights.box(at(s * 2.13, 12.16, 18.45), (2.66, 1.79, 0.09), AMBER, angle)
        hull.plate(at(s * 2.13, 4.14, 18.085), right * 1.53, UP * 0.46, WHITE, GRILLE)
        for y in (10.94, 13.33):
            hull.box(at(center, y, 18.38), (3.51, 0.21, 0.32), ALLOY, angle)
        hull.box(at(center, 12.11, 18.55), (0.13, 2.16, 0.13), STEEL, angle)
        for y in (4.17, 9.22, 13.84):
            hull.box(at(s * 5.21, y, 18.94), (0.92, 0.62, 0.4), NIGHT, angle)
            hull.box(at(s * 5.21, y + 0.04, 19.15), (0.70, 0.22, 0.13), IVORY, angle)
        hull.pipe(at(s * 3.45, 4.71, 18.51), at(s * 3.45, 7.73, 18.51), 0.12, BRASS)
        for y in (4.76, 7.69):
            hull.pipe(at(s * 3.45, y, 18.02), at(s * 3.45, y, 18.53), 0.125, ALLOY, caps=True)
    hull.box(at(0, 2.55, 18.4), (8.53, 0.55, 2.78), STEEL, angle)
    hull.plate(at(0, 2.57, 19.81), right * 4.02, UP * 0.2, WHITE, HAZARD)
    hull.box(at(0, 15.22, 18.66), (7.87, 0.78, 1.45), NIGHT, angle)
    lights.box(at(0, 15.22, 19.43), (7.48, 0.32, 0.09), AMBER, angle)


def pressure_dome(hull, lights):
    center = np.zeros(3)
    front = -pi / 4
    # Main beam, overhanging drum and shoulder of the observation gallery.
    hull.lathe(
        center,
        [
            (-6.31, 18.87),
            (-0.32, 18.87),
            (0.8, 19.67),
            (1.5, 19.67),
            (2, 18.1),
            (3.15, 16.15),
            (11.2, 16.15),
            (12.05, 18.37),
            (12.92, 18.37),
            (13.28, 17.87),
            (16.4, 17.1),
            (17.26, 18.72),
            (17.96, 18.72),
            (18.55, 17.54),
        ],
        [
            NIGHT,
            STEEL,
            STEEL,
            NIGHT,
            SEAL,
            NIGHT,
            STEEL,
            IVORY,
            TEAL,
            SEAL,
            NIGHT,
            VERMILION,
            IVORY,
        ],
        32,
        phase=pi / 32,
    )
    # A flattened opening leaves a clear recess for the vertical hatch.
    facing = frame(front)[1]
    for index, point in enumerate(hull.points):
        if point[1] > 10.8 and point @ facing > 17.36:
            hull.points[index] = point - facing * (point @ facing - 17.36)
    # The deep recess between the upper and lower glass catches shadow
    # under the hood. The moving window gain belongs to the inset lamps.
    for i in range(16):
        a = front + i * tau / 16
        u, out = frame(a)
        if i:
            hull.belt(center, (2.28, 17.1), (4.44, 17.27), a, 0.379, TEAL, PANEL, 2)
            hull.belt(
                center, (4.5, 17.28), (10.85, 16.68), a, 0.386, IVORY if i % 4 else OXIDE, SHEET, 2
            )
            hull.belt(center, (5.02, 17.31), (5.43, 17.33), a, 0.39, VERMILION, COAT, 2)
            if i % 4:
                hull.belt(center, (6.57, 17.19), (9.33, 16.94), a, 0.322, NIGHT, COAT, 2)
                hull.belt(center, (6.87, 17.26), (9.06, 17.05), a, 0.29, GLASS, LENS, 2)
                lights.belt(center, (7.23, 17.36), (8.92, 17.19), a, 0.242, AMBER, COAT, 2)
                hull.box(out * 17.39 + UP * 8.05, (0.17, 2.52, 0.24), STEEL, a)
            else:
                hull.plate(out * 17.33 + UP * 8.06, u * 1.72, UP * 1.79, WHITE, LIVERY)
        if i == 0:
            continue
        hull.belt(
            center, (13.25, 17.93), (16.48, 17.17), a, 0.376, AQUA if i % 4 else TEAL, LENS, 3
        )
        hull.belt(center, (13.27, 18.03), (13.54, 17.97), a, 0.37, ALLOY, POLISHED, 3)
        hull.box(
            frame(a + 0.196)[1] * 17.56 + UP * 14.92,
            (0.34, 3.51, 0.37),
            STEEL,
            a + 0.196,
            tilt=0.22,
        )
    # The cap is a structural fan. Each panel slopes back to the exhaust
    # collar. Broad ivory shoulders alternate with teal glazed sectors.
    sections = [
        (18.43, 17.49),
        (21.8, 16.82),
        (25.74, 14.24),
        (28.33, 10.19),
        (29.44, 6.52),
        (29.66, 4.31),
    ]
    hull.lathe(center, [(h, r - 0.13) for h, r in sections], [NIGHT] * 5, 32, phase=pi / 32)
    for i in range(16):
        a = front + i * tau / 16
        kit_color = [AQUA, AQUA, TEAL, IVORY][(i + 1) % 4]
        wide = (i + 1) % 4 == 3
        for k, (low, high) in enumerate(zip(sections, sections[1:])):
            color = kit_color if k < 3 else SNOW
            if wide and k == 0:
                color = VERMILION
            hull.belt(
                center, low, high, a, 0.385, color, SHEET if wide else LENS if k < 3 else COAT, 3
            )
        # Segmented frame at the edge of the pressure pane, half buried
        # in a snow mantle that narrows towards the low side.
        for k, (low, high) in enumerate(zip(sections, sections[1:])):
            start = (low[0] + 0.13, low[1] + 0.13)
            end = (high[0] + 0.13, high[1] + 0.13)
            hull.belt(center, start, end, a + 0.196, 0.029, IVORY if k < 3 else ALLOY)
        if not wide:
            offset = 0.28 + 0.22 * cos(i * 1.7) + 0.06 * sin(i * 0.48)
            hull.belt(
                center,
                (28.43 - 2.6 * offset, 10.25 + 4.1 * offset),
                (29.59, 6.6),
                a,
                0.374,
                SNOW,
                COAT,
                3,
            )
    # Folded ribs transmit roof loads to the shoulder hoop.
    for i in range(4):
        a = front + (2 + i * 4) * tau / 16
        for sign in (-1, 1):
            ridge = frame(a + sign * 0.187)[1]
            path = [center + UP * (h + 0.11) + ridge * r for h, r in sections]
            for p, q in zip(path, path[1:]):
                hull.pipe(p, q, 0.23, ALLOY, 6)
    # Eight folded struts transmit the load through the deck to the feet.
    for i in range(8):
        a = front + (i + 0.5) * tau / 8
        u, out = frame(a)
        shape = [
            (17.42, 1.2, 1.27),
            (18.92, 2.34, 1.18),
            (18.86, 4.2, 1.11),
            (17.77, 10.31, 0.75),
            (18.46, 12.22, 0.72),
            (18.27, 13.18, 0.62),
        ]
        rings = []
        for r, y, w in shape:
            rings.append(
                [
                    out * (r + q) + UP * y + u * t
                    for t, q in [(-w, 0.48), (w, 0.48), (w, -1.58), (-w, -1.58)]
                ]
            )
        hull.sweep(rings, [STEEL, STEEL, IVORY, IVORY, VERMILION])
        hull.box(out * 18.38 + UP * 8.47, (1.27, 3.32, 0.48), OXIDE, a, tilt=0.18)
    hull.lathe(
        center,
        [
            (29.49, 4.8),
            (30.26, 5.3),
            (30.56, 5.3),
            (30.8, 4.6),
            (31.23, 4.4),
            (31.68, 3.9),
            (31.89, 2.29),
            (32.22, 2.29),
        ],
        [TEAL, IVORY, NIGHT, OXIDE, IVORY, SNOW, STEEL],
        24,
    )
    lights.lathe(center, [(31.86, 2.5), (32.21, 2.55)], [AMBER], 16, caps=False)
    # A single long nameboard sits across the airlock visor. It is a
    # physical painted panel, legible from the ground even with power off.
    right, out = frame(front)
    hatch(
        hull,
        out * 17.38 + UP * 18.09,
        front,
        13.8,
        4.87,
        [(0, 0, NIGHT), (1.53, 0.18, IVORY), (1.69, 0.36, TEAL), (1.69, 0.48, NIGHT)],
        0.91,
    )
    hull.plate(out * 19.11 + UP * 18.09, right * 5.9, UP * 1.89, WHITE, NANSEN)
    airlock(hull, lights)


def hut(hull, lights, x, z, east):
    """Ski-borne insulated workshops with a broad continuous bent sidewall."""
    center = np.array((x, 0.0, z))
    trim = OXIDE if east else TEAL
    # Contour viewed from the warm end, running down the leeward side
    # and then up the exposed front. X sections share this die.
    arch = np.array(
        [
            (2.06, -7.9),
            (2.06, 8.16),
            (3.77, 10.1),
            (6.26, 11.11),
            (10.55, 10.2),
            (13.31, 8.16),
            (15.7, 4.8),
            (16.49, 1.12),
            (16.42, -3.52),
            (15.25, -6.9),
            (12.52, -9.56),
            (8.75, -10.76),
            (5.48, -10.52),
            (3.42, -9.65),
        ]
    )[::-1]
    middle = np.array([8.91, 0])

    def ring(at, scale=1):
        shape = middle + (arch - middle) * scale
        return center + at * X + np.outer(shape[:, 0], UP) + np.outer(shape[:, 1], Z)

    hull.sweep(
        [ring(-15.18, 0.88), ring(-14.75, 0.94), ring(14.75, 0.94), ring(15.18, 0.88)],
        [IVORY, NIGHT, IVORY],
    )
    # Natural sections of the bent wall are one chart each. Closer ribs
    # at both end hoops distribute the door loads into the skids.
    spans = [-14.6, -12, -5.3, 1.5, 8, 12.16, 14.6]
    for j, (a, b) in enumerate(zip(spans, spans[1:])):
        start = ring(a + 0.035)
        stop = ring(b - 0.035)
        for k in range(len(arch)):
            y = (arch[k - 1, 0] + arch[k, 0]) / 2
            color = SNOW if y > 15.1 else IVORY if y > 6.21 else trim if y > 3 else NIGHT
            if j in (0, 5) and y < 14.5:
                color = trim
            hull.face([start[k - 1], start[k], stop[k], stop[k - 1]], color, SHEET)
    for i, s in enumerate(spans):
        hull.sweep(
            [
                ring(s - 0.31, 0.955),
                ring(s - 0.24, 1.025),
                ring(s + 0.24, 1.025),
                ring(s + 0.31, 0.955),
            ],
            [STEEL, IVORY if i in (0, 6) else ALLOY, STEEL],
            caps=False,
        )
    # Deep footings support both runners where the terrain drops away.
    casing(
        hull,
        center,
        [
            (-7, 26.72, 14.04, 2.1, NIGHT),
            (0.36, 26.72, 14.04, 2.1, STEEL),
            (0.64, 27.5, 14.9, 2.3, STEEL),
        ],
    )
    for side in (-1, 1):
        # Upturned runner tips and their vertical shock mounts.
        base = center + Z * side * 6.86
        hull.box(base + UP * 0.42, (28.25, 1.14, 2.96), NIGHT)
        for dx in (-10.0, 0.0, 10.0):
            hull.lathe(
                base + X * dx,
                [(0.81, 1.38), (1.36, 1.19), (2.31, 1.05), (2.66, 1.38)],
                [ALLOY, OXIDE, STEEL],
                8,
            )
        hull.box(base + UP * 1.23, (28.41, 0.43, 2.37), ALLOY)
    # A ribbon of amber glazing is let into the bent wall. Above the
    # sill, the glazed face tilts back into the shell.
    for side in (-1, 1):
        yaw = 0 if side > 0 else pi
        s = center + UP * 8.37 + Z * side * 10.75
        slope = 0.2 if side > 0 else 0.043
        hull.box(s, (24.73, 4.91, 0.79), NIGHT, yaw, slope)
        for i, (a, b) in enumerate(zip(spans[1:5], spans[2:6])):
            u = X * (a + b) / 2
            width = b - a - 0.68
            hull.box(s + u + Z * side * 0.47, (width, 3.7, 0.26), GLASS, yaw, slope, LENS)
            if i == 3:
                hull.box(
                    s + u + Z * side * 0.71, (width - 0.31, 2.89, 0.19), STEEL, yaw, slope, GRILLE
                )
            else:
                lights.box(s + u + Z * side * 0.69, (width - 0.58, 2.13, 0.2), AMBER, yaw, slope)
                hull.box(s + u + Z * side * 0.89, (0.27, 2.98, 0.18), STEEL, yaw, slope)
        hull.box(s + UP * 2.4 + Z * side * 0.15, (25.07, 0.44, 1.44), trim)
        hull.box(s - UP * 2.48 + Z * side * 0.61, (24.78, 0.42, 1.36), IVORY)
    for end in (-1, 1):
        yaw = end * pi / 2
        u, out = frame(yaw)
        face = center + out * 15.21
        if end == (-1 if east else 1):
            hatch(
                hull,
                face + UP * 7.81,
                yaw,
                10.9,
                11.7,
                [
                    (-0.22, 0, NIGHT),
                    (0.42, 0.19, trim),
                    (0.67, 0.47, trim),
                    (0.67, 1.28, ALLOY),
                    (0.26, 1.55, NIGHT),
                    (0.16, 1.67, STEEL),
                ],
                1.89,
            )
            hull.box(face + out * 0.23 + UP * 7.9, (0.19, 8.22, 0.17), NIGHT, yaw)
            for side in (-1, 1):
                pane = face + out * 0.37 + u * side * 1.69 + UP * 9.49
                hull.box(pane, (2.66, 2.52, 0.32), NIGHT, yaw)
                lights.box(pane + out * 0.23, (2.19, 1.49, 0.16), AMBER, yaw)
            hull.plate(face + out * 0.71 + UP * 12.86, u * 2.13, UP * 0.32, WHITE, HAZARD)
            hull.box(face + out * 0.5 + UP * 1.52, (8.35, 1.93, 1.73), NIGHT, yaw)
        else:
            hatch(
                hull,
                face + UP * 8.36,
                yaw,
                14.43,
                9.86,
                [(-0.13, 0, NIGHT), (0.52, 0.28, trim), (0.69, 0.75, trim), (0.52, 1.25, STEEL)],
                1.67,
            )
            hull.plate(
                face + out * 0.56 + UP * 8.47, u * 5.51, UP * 3.34, WHITE, POWER if east else LAB
            )
    if east:
        # Three flush banks of solar cells replace the front roof courses.
        tilt = 0.915
        top = Z * cos(tilt) + UP * sin(tilt)
        tangent = UP * cos(tilt) - Z * sin(tilt)
        for side in (-1, 0, 1):
            panel = center + X * side * 8.96 + UP * 14.91 + Z * 6.78
            hull.box(panel, (8.75, 9.33, 0.74), STEEL, tilt=tilt)
            hull.plate(panel + top * 0.41, X * 4.04, tangent * 4.28, WHITE, PV)
            for t in (-4.48, 4.48):
                hull.box(panel + top * 0.47 + t * tangent, (8.76, 0.42, 0.33), ALLOY, tilt=tilt)
    else:
        # One scoop spanning the clean bench, two downwind louvred mouths.
        for dx in (-5.65, 5.65):
            s = center + X * dx + UP * 16.58
            hatch(
                hull,
                s,
                0,
                10.69,
                4.71,
                [
                    (-4.69, 1.63, TEAL),
                    (0.46, 0, TEAL),
                    (2.96, 0, IVORY),
                    (3.33, 0.41, IVORY),
                    (3.33, 0.73, NIGHT),
                    (3.12, 0.97, STEEL),
                ],
                1.13,
            )
            hull.plate(s + Z * 3.15, X * 4.32, UP * 1.32, ALLOY, GRILLE)
            hull.box(s + UP * 2.38 + Z * 1.77, (9.02, 0.32, 3.16), SNOW)


def casing(kit, origin, layers, slot=SHEET):
    frames = []
    for y, w, d, cut, _ in layers:
        rim = chamfer(w, d, cut)
        frames.append(origin + UP * y + np.outer(rim[:, 0], X) - np.outer(rim[:, 1], Z))
    kit.sweep(frames, [c for *_, c in layers[:-1]], slot)


def boiler(hull, lights):
    """The exchanger feeds the exhaust through an insulated riser."""
    p = np.array((24.0, 0.0, 40.0))
    casing(
        hull,
        p,
        [
            (-6.3, 26.4, 22.1, 2.3, NIGHT),
            (-0.25, 26.4, 22.1, 2.3, STEEL),
            (1.08, 27.15, 22.74, 2.25, NIGHT),
            (1.74, 27.15, 22.74, 2.25, ALLOY),
            (2.3, 24.2, 20.0, 2.8, NIGHT),
            (3.83, 23.87, 19.75, 2.77, OXIDE),
            (12.4, 23.87, 19.75, 2.77, IVORY),
            (15.15, 23.45, 19.34, 3.1, STEEL),
            (15.42, 24.13, 20.5, 3.03, IVORY),
            (16.65, 24.13, 20.5, 3.03, SNOW),
            (17.29, 21.8, 18.6, 2.97, SNOW),
        ],
    )
    # Tilting cooling vanes face the basin, clear of the air intake.
    front = p + Z * 10.19 + UP * 9.02
    hatch(
        hull,
        front,
        0,
        17.04,
        10.77,
        [
            (-0.51, 0, SEAL),
            (0.57, 0.21, IVORY),
            (0.75, 0.52, IVORY),
            (0.75, 1.07, STEEL),
            (0.24, 1.28, NIGHT),
        ],
        1.6,
    )
    for dx in np.arange(-6, 6.01, 2.0):
        for sign in (-1, 1):
            hull.box(
                front + X * (dx + sign * 0.42) + Z * 0.69,
                (0.84, 7.96, 0.42),
                COPPER,
                sign * 0.4,
                slot=POLISHED,
            )
    for y in (-2.6, 0, 2.6):
        hull.box(front + UP * y + Z * 1.14, (15.28, 0.36, 0.39), NIGHT)
        hull.box(front + UP * (y + 0.09) + Z * 1.38, (15.21, 0.11, 0.11), ALLOY)
    # Maintenance side, with a high strip of recessed glazing below the
    # steam line. Door and panel are protected by the same bevel as the lab.
    out = -X
    face = p + out * 12.08
    hatch(
        hull,
        face + UP * 7.42 + Z * 2.24,
        -pi / 2,
        8.11,
        10.74,
        [
            (-0.5, 0, STEEL),
            (0.74, 0.22, IVORY),
            (1, 0.59, IVORY),
            (1, 0.99, NIGHT),
            (0.62, 1.21, TEAL),
        ],
        1.44,
    )
    hull.box(face + UP * 8.71 + Z * 2.24 + out * 0.74, (4.71, 2.5, 0.43), NIGHT, -pi / 2)
    lights.box(face + UP * 8.76 + Z * 2.24 + out * 0.99, (3.95, 1.48, 0.15), AMBER, -pi / 2)
    hull.plate(face + UP * 8.0 - Z * 4.5, Z * 2.44, UP * 2.97, WHITE, HEAT)
    hull.box(face + UP * 13.68 + out * 0.13, (13.74, 2.36, 0.72), NIGHT, -pi / 2)
    for dx in (-4.21, 0, 4.21):
        lights.box(face + UP * 13.69 + Z * dx + out * 0.62, (3.82, 1.43, 0.27), AMBER, -pi / 2)
    # Paired returns straddle the exchanger intake on the field side.
    service = p + X * 12.03
    hatch(
        hull,
        service + UP * 8.61,
        pi / 2,
        9.69,
        9.87,
        [
            (-0.26, 0, STEEL),
            (0.64, 0.13, IVORY),
            (0.91, 0.52, IVORY),
            (0.91, 0.92, NIGHT),
            (0.67, 1.21, STEEL),
        ],
        1.38,
    )
    hull.plate(service + UP * 8.65 + X * 0.705, -Z * 3.56, UP * 3.44, ALLOY, GRILLE)
    hull.box(service + UP * 8.71 + X * 1.04, (0.64, 3.09, 3.08), NIGHT)
    hull.plate(service + UP * 8.71 + X * 1.39, -Z * 1.42, UP * 1.42, WHITE, DIAL)
    for side in (-1, 1):
        run = service + Z * 6.02 * side
        low = run + UP * 2.84 + X * 1.04
        high = run + UP * 14.52 + X * 1.04
        hull.pipe(low, high, 0.68, COPPER, 12, caps=True)
        for anchor in (low, high):
            hull.pipe(anchor - X * 1.43, anchor, 0.68, COPPER, 12)
        for y in (4.64, 12.74):
            hull.pipe(
                run + X * 1.04 + UP * y,
                run + X * 1.04 + UP * (y + 0.74),
                0.83,
                ALLOY,
                12,
                caps=True,
            )
    # Broad plenum, elbows, a second low flue and the mouth of the hot
    # stack. The ash lip is open. Steam starts at the original FX locators.
    stack = np.array((17.0, 0.0, 36.0))
    exhaust = np.array((31.0, 0.0, 31.0))
    lip_start = len(hull.points)
    hull.lathe(
        stack,
        [
            (16.48, 6.0),
            (17.47, 6.45),
            (18.62, 6.25),
            (19.84, 5.64),
            (22.08, 5.64),
            (22.92, 5.25),
            (31.45, 4.16),
            (32.12, 4.14),
            (37.3, 3.57),
            (37.62, 3.98),
            (39.92, 3.98),
            (40.32, 3.61),
            (42.08, 3.53),
            (42.36, 3.93),
            (43.69, 3.93),
            (44.0, 3.56),
            (44.0, 2.88),
            (40.94, 2.73),
        ],
        [
            STEEL,
            STEEL,
            ALLOY,
            NIGHT,
            OXIDE,
            OXIDE,
            ALLOY,
            OXIDE,
            STEEL,
            IVORY,
            IVORY,
            OXIDE,
            NIGHT,
            STEEL,
            NIGHT,
            SEAL,
            SEAL,
        ],
        16,
        phase=pi / 16,
    )
    # A tapered band of soot and heat-darkened iron hugs the hot lip.
    for i in range(lip_start, len(hull.points)):
        x, y, z = hull.points[i] - stack
        ash = np.clip((y - 39.6 - 0.69 * sin(3 * np.arctan2(x, z))) / 3, 0, 1)
        hull.colors[i] = np.asarray(hull.colors[i]) * (1 - 0.68 * ash)
    hull.lathe(
        exhaust,
        [
            (15.91, 3.0),
            (18.01, 2.95),
            (18.47, 2.7),
            (20.96, 2.65),
            (21.42, 2.96),
            (22.0, 2.79),
            (22.0, 2.19),
            (19.07, 2.1),
        ],
        [NIGHT, IVORY, STEEL, ALLOY, NIGHT, NIGHT, SEAL],
        12,
    )
    # Stays support the upper inspection gallery at the expansion joint.
    hull.lathe(
        stack,
        [(27.15, 5.39), (27.30, 6.35), (27.91, 6.35), (28.04, 5.02)],
        [STEEL, VERMILION, ALLOY],
        16,
        caps=False,
    )
    for i in range(8):
        radial = frame(i * pi / 4)[1]
        hull.pipe(stack + radial * 5 + UP * 23.53, stack + radial * 6.04 + UP * 27.45, 0.24, ALLOY)
        hull.pipe(
            stack + radial * 6.09 + UP * 27.61, stack + radial * 6.09 + UP * 30.54, 0.14, STEEL, 6
        )
    hull.lathe(
        stack,
        [(30.36, 6.14), (30.56, 6.31), (30.79, 6.04), (30.56, 5.88), (30.36, 6.14)],
        [BRASS, IVORY, IVORY, BRASS],
        16,
        caps=False,
    )
    for z in (36.44, 39.4):
        hull.pipe((20.8, 21.05, z), (30, 21.05, z), 0.97, ALLOY, 12, caps=True)
        hull.pipe((29.38, 21.03, z), (29.38, 16.55, z), 0.96, ALLOY, 12)
        hull.pipe((25.78, 21.05, z), (26.72, 21.05, z), 1.15, COPPER, 12)
    for x in (23.5, 30.1):
        hull.box((x, 17.89, 45.26), (6.12, 1.32, 5.52), STEEL)
        hull.plate(np.array((x, 18.57, 45.26)), X * 2.61, -Z * 2.33, WHITE, GRILLE)


def condensers(hull, lights):
    """The upper and lower lobes of each spun tank sit between steel hoops."""
    for i, (x, z) in enumerate(((40, -12), (50, -21))):
        p = np.array((x, 0.0, z))
        hull.lathe(
            p,
            [(-6.24, 5.78), (-0.35, 5.68), (0.64, 5.96), (1.18, 5.96), (1.44, 5.08), (3.22, 5.08)],
            [NIGHT, STEEL, NIGHT, ALLOY, NIGHT],
            16,
        )
        hull.lathe(
            p,
            [
                (1.97, 4.31),
                (2.61, 5.24),
                (4.24, 5.59),
                (13.66, 5.59),
                (15.72, 5.33),
                (17.43, 4.48),
                (18.54, 3.02),
                (18.92, 1.49),
            ],
            [BRASS, BRASS, BRASS, BRASS, BRASS, BRASS, BRASS],
            20,
            POLISHED,
        )
        for h in (4.22, 13.53):
            hull.lathe(
                p,
                [(h - 0.61, 5.64), (h - 0.42, 5.87), (h + 0.49, 5.87), (h + 0.65, 5.56)],
                [NIGHT, IVORY, STEEL],
                20,
                caps=False,
            )
        for j in range(6):
            yaw = j * tau / 6 + pi / 6
            right, out = frame(yaw)
            hull.box(p + UP * 8.6 + out * 5.61, (0.37, 12.49, 0.44), STEEL, yaw)
            hull.box(p + UP * 2.89 + out * 5.13, (1.46, 5.83, 1.24), STEEL, yaw)
        a = -pi / 3
        hull.belt(p, (5.36, 5.72), (12.45, 5.72), a, 0.90, TEAL if i else OXIDE, COAT, 4)
        for j in range(i + 1):
            hull.belt(p, (6.98, 5.78), (10.87, 5.78), a + (j - 0.5 * i) * 0.21, 0.12, IVORY)
        hull.lathe(
            p,
            [(18.41, 2.59), (19.53, 2.6), (19.72, 2.29), (20.11, 1.72), (20.6, 1.72)],
            [STEEL, ALLOY, IVORY, SNOW],
            12,
        )
        hull.box(p + UP * 9.1 + Z * 5.57, (1.71, 7.39, 0.41), NIGHT)
        lights.box(p + UP * 9.1 + Z * 5.81, (0.41, 5.83, 0.19), AMBER)
    # Insulated common return with shutoff wheels at both ends.
    a, b = np.array((40, 16.7, -12)), np.array((50, 16.7, -21))
    hull.pipe(a, b, 0.84, STEEL, 12)
    hull.pipe(a * 0.56 + b * 0.44, a * 0.44 + b * 0.56, 1.08, VERMILION, 12, caps=True)


def aerial(hull, lights):
    """Faceted tracking reflector, on a tapered, braced mast."""
    foot = np.array((-29.0, 0.0, -38.47))
    hull.lathe(
        foot,
        [
            (-6.3, 2.77),
            (-0.27, 2.77),
            (1.34, 2.97),
            (1.69, 2.41),
            (3.5, 2.02),
            (4.11, 1.9),
            (38.2, 0.75),
            (41.16, 1.09),
            (41.69, 0.76),
        ],
        [NIGHT, STEEL, NIGHT, TEAL, IVORY, IVORY, STEEL, ALLOY],
        8,
    )
    for s in (-1, 1):
        hull.pipe(foot + X * s * 2.7 + UP * 0.9, foot + UP * 18, 0.29, STEEL)
    hull.lathe(foot, [(29.1, 1.18), (32.78, 1.13)], [VERMILION], 8)
    normal = unit(UP + 0.34 * Z - 0.22 * X)
    joint = foot + UP * 41.32
    hull.lathe(
        joint,
        [
            (-0.76, 1.11),
            (0.18, 2.76),
            (1.52, 5.28),
            (2.26, 5.61),
            (2.47, 5.55),
            (2.51, 5.1),
            (1.19, 3.22),
            (0.67, 0.9),
        ],
        [NIGHT, STEEL, TEAL, IVORY, IVORY, SNOW, IVORY],
        16,
        axis=normal,
    )
    tip = joint + normal * 6.94
    side = unit(np.cross(normal, X))
    for angle in (0, tau / 3, -tau / 3):
        rim = (
            joint + normal * 2.42 + 4.98 * (cos(angle) * side + sin(angle) * np.cross(normal, side))
        )
        hull.pipe(rim, tip, 0.134, STEEL, 6)
    hull.lathe(tip, [(-1.43, 0.7), (-0.7, 0.89), (0, 0.55)], [TEAL, ALLOY], 10, axis=normal)
    lights.lathe(tip, [(0, 0.63), (0.65, 0.57), (0.83, 0.34)], [AMBER, AMBER], 10, axis=normal)


def station(scene, material_map):
    """Replace the bulk structure. Keep the public entrance and steam anchors."""
    hull = Fabrication()
    lights = Fabrication()
    pressure_dome(hull, lights)
    hut(hull, lights, -49.0, -37.0, False)
    hut(hull, lights, 59.0, -50.0, True)
    boiler(hull, lights)
    condensers(hull, lights)
    aerial(hull, lights)
    doc = scene.doc
    scene.rebuild_structure("Thaw polar station")
    base, orm = chart()
    albedo = material_map(scene, "Insulated shell and screen printing", base)
    masks = material_map(scene, "Formed metal and laminated glass", orm)
    for texture in (albedo, masks):
        texture["texCoord"] = 0
    doc["materials"][0] = dict(
        name="Nansen enamel and spun brass",
        pbrMetallicRoughness=dict(baseColorTexture=albedo, metallicRoughnessTexture=masks),
        occlusionTexture=masks,
    )
    window = doc["materials"][1]
    window.pop("emissiveTexture", None)
    window["emissiveFactor"] = [1.0, 0.58, 0.19]
    window["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = 2.68
    hull.install(scene, 0, scene.primitives)
    lights.install(scene, 1, scene.primitives, shade=False)
