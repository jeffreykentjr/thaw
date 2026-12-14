"""Author Glass Basin's split ice fans and the cryo seam.

Run .venv/bin/python tools/viewer/build_basin_ice.py OUTPUT_DIRECTORY.
The second cryo scene shares the footwall and exposes bare fractures.
Coordinates match the exported Y-up gather contacts in work_surface.rs.
"""

import argparse
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from asset_contact_points import contacts
from crystal_material import validate_baked_frames
from finish_expedition_kit import Scene, material_map

UP = np.array([0.0, 1.0, 0.0])
X = np.array([1.0, 0.0, 0.0])
BED, CORE, SKIN = range(3)


def unit(v):
    return v / np.linalg.norm(v)


def texture(rng, size, rock):
    """Mineral veins, buried silt, pressure bands, rime and a normal field."""

    def noise(w, h):
        tile = Image.fromarray(rng.standard_normal((h, w)).astype("f"))
        return np.asarray(tile.resize((size, size), Image.Resampling.BICUBIC))

    y, x = np.mgrid[:size, :size] / size
    cloud = 0.39 * noise(5, 7) + 0.23 * noise(19, 19) + 0.12 * noise(71, 65)
    fleck = 0.05 * noise(size, size)
    fissure = Image.new("L", (size, size))
    lines = ImageDraw.Draw(fissure)

    def split(p, a, length, power):
        tangent = np.array([cos(a), sin(a)])
        while length > 0:
            q = p + tangent * 0.03 + rng.normal(0, 0.009, 2)
            lines.line(
                [tuple(p * size), tuple(q * size)],
                int(power * 248),
                width=2 if power > 0.77 and rng.random() < 0.45 else 1,
            )
            if power > 0.34 and rng.random() < 0.12:
                split(q, a + rng.choice([-1, 1]) * 0.87, length * 0.49, power * 0.57)
            p, length = q, length - 0.03

    for _ in range(24):
        split(
            rng.random(2),
            rng.uniform(0, tau),
            rng.uniform(0.12, 0.66),
            rng.uniform(0.4, 1.0),
        )
    cracks = np.asarray(fissure, dtype="f") / 255
    halo = np.asarray(fissure.filter(ImageFilter.GaussianBlur(3)), dtype="f") / 255
    silt = noise(11, 179) * 0.035
    relief = 0.7 * cloud + silt + 0.6 * fleck
    field = y - x * 0.24 + 0.019 * relief + 0.018 * np.sin(x * 8 + y * 3)
    strata = (
        np.sin(89 * field) * 0.6
        + 0.33 * np.sin(210 * field)
        + 0.11 * np.sin(36 * field)
    )
    if rock:
        grain = 0.67 + 0.31 * relief + 0.10 * strata + fleck - 0.71 * cracks
        color = grain[:, :, None] * [1.02, 1.03, 1.03]
        color += (0.21 * np.maximum(strata - 0.58, 0))[..., None] * [1.0, 0.82, 0.53]
        height = 1.92 * relief + 0.22 * strata - 0.6 * cracks
        rough = 0.77 + 0.12 * relief
    else:
        # Pale bubbles follow compression planes under the glassy facets.
        bubbles = np.maximum(0.0, noise(169, 184) - 1.48) * np.maximum(strata, 0.05)
        satin = (
            0.79
            + 0.19 * relief
            + 0.075 * strata
            + 0.52 * bubbles
            + 0.61 * cracks
            + 0.43 * halo
        )
        color = satin[..., None] * [0.94, 1.01, 1.04]
        height = 0.43 * relief + 0.067 * strata + 0.1 * bubbles - 0.37 * cracks
        rough = 0.32 + 0.12 * strata + 0.13 * relief + 0.39 * halo + 0.38 * bubbles
    dy, dx = np.gradient(height)
    normal = np.stack((-dx, -dy, np.ones_like(dx)), axis=-1)
    normal = normal / np.linalg.norm(normal, axis=-1, keepdims=True)
    orm = np.stack((np.ones_like(rough), rough, np.full_like(rough, 0.07)), axis=-1)
    return color, orm, 0.5 + 0.5 * normal


class Fan(Scene):
    def __init__(self, seed, size):
        self.rng = np.random.default_rng(seed)
        self.binary = bytearray()
        self.doc = dict(
            asset=dict(generator="Thaw icefield workshop", version="2.0"),
            scene=0,
            scenes=[],
            nodes=[],
            meshes=[],
            accessors=[],
            bufferViews=[],
            buffers=[dict(byteLength=0)],
            materials=[],
        )
        self.faces = [[] for _ in range(3)]
        maps = []
        for name in ("Siltstone", "Rime"):
            textures = texture(self.rng, size, not maps)
            fields = []
            for tag, value in zip(("pigment", "relief", "normal"), textures):
                ref = material_map(self, f"{name} {tag}", value)
                fields.append(dict(index=ref["index"]))
            maps.append(fields)
        for index, name in enumerate(
            ("Slate and salt", "Buried light", "Vitreous margin")
        ):
            color, orm, normal = maps[int(index > BED)]
            alpha = 0.38 if index == SKIN else 1.0
            self.doc["materials"].append(
                dict(
                    name=name,
                    normalTexture=normal,
                    alphaMode="BLEND" if index == SKIN else "OPAQUE",
                    pbrMetallicRoughness=dict(
                        baseColorTexture=color,
                        baseColorFactor=[1.0, 1.0, 1.0, alpha],
                        metallicRoughnessTexture=orm,
                        roughnessFactor=0.63 if index == SKIN else 1.0,
                    ),
                )
            )

    def poly(self, material, points, tint):
        """Front-facing convex surface with world-sized texture coordinates."""
        points = np.array(points)
        normal = unit(np.cross(points[1] - points[0], points[2] - points[0]))
        u = unit(np.cross(UP if abs(normal[1]) < 0.87 else X, normal))
        v = np.cross(normal, u)
        uv = np.stack([points @ u, points @ v], axis=1)
        uv -= (uv.min(axis=0) + uv.max(axis=0)) * 0.5
        uv /= max(14.0, np.max(np.abs(uv)) * 2.11)
        uv += self.rng.uniform(-1.0, 1.0, 2) * (0.49 - np.max(np.abs(uv), axis=0)) + 0.5
        colors = np.broadcast_to(np.asarray(tint), points.shape)
        vertices = np.column_stack(
            (
                points,
                np.broadcast_to(normal, points.shape),
                np.broadcast_to([*u, 1], (len(points), 4)),
                uv,
                colors,
            )
        )
        self.faces[material].append(vertices)

    def emit(self, name):
        primitives = []
        for material, faces in enumerate(self.faces):
            if not faces:
                continue
            vertices = np.concatenate(faces)
            indices, first = [], 0
            for face in faces:
                for i in range(1, len(face) - 1):
                    indices.extend((first, first + i, first + i + 1))
                first += len(face)
            attrs = {}
            for label, a, b in [
                ("POSITION", 0, 3),
                ("NORMAL", 3, 6),
                ("TANGENT", 6, 10),
                ("TEXCOORD_0", 10, 12),
                ("COLOR_0", 12, 15),
            ]:
                attrs[label] = self.append(vertices[:, a:b], label)
            attrs["TEXCOORD_1"] = attrs["TEXCOORD_0"]
            primitives.append(
                dict(
                    material=material,
                    attributes=attrs,
                    indices=self.append(indices, "indices"),
                )
            )
            faces.clear()
        i = len(self.doc["meshes"])
        self.doc["meshes"].append(dict(name=name, primitives=primitives))
        self.doc["nodes"].append(dict(name=name, mesh=i))
        return i

    def scene(self, name, nodes):
        self.doc["scenes"].append(dict(name=name, nodes=nodes))

    def finish(self, path):
        self.save(path)
        validate_baked_frames(path.read_bytes())
        print(path, len(self.binary), "bytes")


def radial(theta):
    return np.array([sin(theta), 0.0, cos(theta)])


def prism(fan, base, h, radius, angle, tilt, thin, broken=False):
    """Triclinic blade with a buried core, a sheared growth face and an ice lip."""
    rng = fan.rng
    axis = radial(angle)
    lateral = np.cross(UP, axis)
    base = np.asarray(base)
    foot = base - UP * h * 0.16
    head = base + (axis * tilt + UP) * h
    broad = lateral * radius
    narrow = axis * radius * thin
    o = rng.uniform(-0.3, 0.3)
    profile = [
        (-0.82, 1.0),
        (0.67, 1.0),
        (1.0, 0.35),
        (0.93, -0.78),
        (-0.34, -1.0),
        (-1.0, -0.36),
    ]
    profile = np.asarray(profile) + rng.normal(0, 0.08, (6, 2))
    ribs = np.array([broad * x + narrow * z for x, z in profile])
    # An oblique truncation keeps every tip distinct, including twins.
    slope = rng.choice([-1.0, 1.0]) * rng.uniform(0.42, 1.12)
    roof = (profile[:, 0] * slope + profile[:, 1] * 0.48) * min(radius, 0.32 * h)
    top = (0.84 + o * 0.4) * ribs + UP * roof[:, None]
    light = (
        np.array([0.18, 0.79, 0.82])
        if rng.random() < 0.43
        else np.array([0.26, 0.58, 0.88])
    )
    if broken:
        light *= 0.7
    for material, offset in [(CORE, 0.89), (SKIN, 1.0)]:
        lower = foot + ribs * (offset + 0.14)
        knee = lower * 0.71 + (head + top * offset) * 0.29
        shoulder = head + offset * top - UP * h * (0.025 if material == SKIN else 0.07)
        crown = (
            head + (top * offset) * 0.85 - UP * h * (0 if material == SKIN else 0.046)
        )
        for i in range(6):
            j = (i + 1) % 6
            tone = rng.uniform(0.78, 1.05)
            if material == CORE:
                deep = light * tone * [0.17, 0.25, 0.42]
                body = light * tone * [0.33, 0.61, 0.68]
                tip = np.clip(light * tone * [1.23, 1.13, 1.18], 0.0, 1.0)
                fan.poly(
                    CORE,
                    [lower[i], lower[j], knee[j], knee[i]],
                    [deep, deep, body, body],
                )
                fan.poly(
                    CORE,
                    [knee[i], knee[j], shoulder[j], shoulder[i]],
                    [body, body, tip, tip],
                )
            else:
                deep = light * [0.12, 0.36, 0.48]
                lip = light * [0.8, 1.0, 1.0]
                fan.poly(
                    SKIN,
                    [lower[i], lower[j], shoulder[j], shoulder[i]],
                    [deep, deep, lip, lip],
                )
            fan.poly(
                material,
                [shoulder[i], shoulder[j], crown[j], crown[i]],
                [0.68, 0.93, 0.95],
            )
        fan.poly(
            material, crown, [0.77, 0.93, 0.96] if not broken else [0.36, 0.68, 0.75]
        )


def block(fan, base, radius, height, angle, cold=False):
    """Thin, rusty intervening beds within cleft slate and its veneer of firn."""
    rng = fan.rng
    n = int(rng.integers(5, 8))
    broad = radial(angle) * radius
    narrow = np.cross(UP, broad) * rng.uniform(0.58, 0.98)
    contour = np.array(
        [
            (broad * cos(a) + narrow * sin(a)) * rng.uniform(0.82, 1.08)
            for a in np.arange(n) * tau / n
        ]
    )
    dip = rng.uniform(-0.35, 0.49)
    roof = np.array([p + UP * (p @ broad) * dip / radius for p in contour])
    lean = radial(angle + 0.73) * rng.uniform(-0.32, 0.47) * radius
    shale = np.array([0.165, 0.216, 0.272]) * rng.uniform(0.76, 1.5)
    if cold:
        shale = np.array([0.27, 0.40, 0.48])
    band = [0.53, 0.38, 0.23] if not cold else [0.56, 0.79, 0.84]
    snow = [0.91, 0.97, 1.0]
    rings = [
        (-1.1, 1.15, shale * 0.48),
        (0.49, 1.0, shale),
        (0.54, 0.94, band),
        (0.79, 0.89, shale * 1.19),
        (1.0, 0.63, snow if cold or rng.random() < 0.38 else shale * 1.42),
    ]
    last = None
    for t, r, tint in rings:
        layer = base + (UP * height + lean) * t + r * roof
        if last is not None:
            for i in range(n):
                j = (i + 1) % n
                fan.poly(
                    BED,
                    [last[i], last[j], layer[j], layer[i]],
                    np.asarray(tint) * rng.uniform(0.78, 1.04),
                )
        last = layer
    fan.poly(BED, last, tint)


def talus(fan, spread):
    rng = fan.rng
    for i in range(6):
        a = tau * i / 6
        p = radial(a) * spread * 0.47
        block(
            fan,
            p,
            spread * rng.uniform(0.39, 0.58),
            spread * rng.uniform(0.16, 0.28),
            a + 0.1,
            i % 3 == 2,
        )
    for i in range(29):
        a = tau * i / 29
        p = radial(a) * spread * rng.uniform(0.68, 1.17)
        block(
            fan,
            p,
            spread * rng.uniform(0.073, 0.22),
            spread * rng.uniform(0.051, 0.19),
            a + 0.9,
            i % 4 == 1,
        )


def druse(fan, at, width, height, turn, tilt, strength=1.0):
    p = np.array([at[0], 0.0, at[1]])
    prism(fan, p, height * strength, width, turn, tilt, 0.45, strength < 0.9)
    for k, side in enumerate((1.0, -1.0, 1.0)):
        theta = turn + side * (0.81 if k < 2 else 1.88)
        base = p + radial(theta) * width * 0.93
        prism(
            fan,
            base,
            height * strength * fan.rng.uniform(0.38, 0.76),
            width * 0.47,
            theta,
            tilt * 1.5 + 0.065,
            0.66,
            strength < 0.9,
        )


def crystal_field(path):
    fan = Fan(142, 320)
    talus(fan, 6.4)
    druse(fan, (-0.4, -0.81), 2.1, 12.48, 0.76, 0.17)
    druse(fan, (-2.8, -1.18), 1.27, 7.8, 4.7, 0.31)
    druse(fan, (2.83, 1.7), 1.52, 7.6, 2.11, 0.39)
    druse(fan, (0.21, 2.9), 1.23, 6.4, -0.16, 0.21)
    fan.scene("Pressure fan", [fan.emit("Intersecting blades")])
    # Small calving scarps run along the perimeter of the basin, where
    # sheets of avalanche ice break across seams of darker glacial till.
    for i in range(13):
        a = tau * i / 13.0
        p = radial(a) * fan.rng.uniform(2.0, 5.4)
        block(
            fan,
            p,
            fan.rng.uniform(1.6, 3.25),
            fan.rng.uniform(1.0, 3.0),
            a + 0.9,
            i % 3 != 1,
        )
    for i, x in enumerate([-5.0, -3.2, -1.7, 0.57, 2.4, 4.8]):
        h = (3.1, 5.4, 6.1, 8.2, 5.4, 3.5)[i]
        p = np.array([x, 0.0, sin(i * 2.07)])
        prism(fan, p, h, 2.13, 0.19 + i * 0.071, 0.24, 0.63)
        p[2] -= 1.9
        block(fan, p, 2.41, h * 0.78, 0.53, True)
    fan.scene("Calving edge", [fan.emit("Tilted ice shelves")])
    fan.finish(path)


def seam(path):
    fan = Fan(83, 448)
    talus(fan, 12.3)
    for x, z, h, w in [
        (-15, 1, 3.8, 3.1),
        (-12, -4, 5.21, 4.12),
        (13, 1, 5.54, 4.84),
        (6.0, 9.0, 3.6, 4.4),
        (-6.0, 10.8, 2.9, 3.4),
        (10.2, 9.0, 4.5, 3.7),
    ]:
        block(fan, np.array([x, 0.0, z]), w, h, 0.23, True)
    # Hard matrix around the working face endures when the stock is gone.
    for at, w, h, a, t in [
        ((-9.0, 0.29), 2.49, 10.2, -1.32, 0.18),
        ((10.63, -2.86), 2.34, 7.0, 1.94, 0.63),
        ((-7.0, 9.15), 2.49, 7.5, -0.49, 0.5),
        ((9.67, 9.17), 2.27, 9.25, 0.68, 0.38),
        ((1.0, 5.6), 1.93, 6.12, 0.22, 0.13),
    ]:
        druse(fan, at, w, h, a, t)
    foot = fan.emit("Faulted footwall")
    for label, strength in [("Cryo seam", 1.0), ("Spalled seam", 0.24)]:
        druse(fan, (-1.0, -3.0), 3.54, 25.7, -2.96, 0.22, strength)
        druse(fan, (3.6, 1.94), 3.13, 20.6, 1.2, 0.20, strength)
        druse(fan, (-4.0, 2.6), 2.6, 16.8, -0.88, 0.35, strength)
        druse(fan, (-8.6, -3.56), 2.29, 16.2, -2.32, 0.24, strength)
        fan.scene(label, [foot, fan.emit(label)])
    fan.finish(path)
    refs = [
        [16.8, 7.0, 1.59],
        [13.8, 9.0, 12.3],
        [13.3, 9.0, 13.5],
        [12.3, 9.0, 13.66],
        [-8.0, 7.0, 13.4],
        [-9.0, 7.0, 13.0],
        [-17.9, 3.0, 1.66],
        [-18.5, 2.69, 1.1],
        [-13.86, 4.3, -4.8],
        [-13.72, 3.92, -5.46],
        [-2.59, 10.0, -10.2],
        [-0.58, 17.0, -10.2],
        [0.0, 10.0, -10.5],
        [17.3, 5.4, -3.65],
        [17.7, 5.33, -3.2],
        [-10.95, 9.32, 0.92],
    ]
    print("Contacts in scene space. Last line is the raised crown.")
    for point in contacts(path, refs):
        print([round(x, 6) for x in point])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    out = p.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    crystal_field(out / "thaw_crystal_cluster.glb")
    seam(out / "thaw_cryo_outcrop.glb")
