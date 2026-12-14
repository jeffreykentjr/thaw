"""Build the hinged Nansen expedition gauntlet and sample probe.

Run with the repository environment. Loft profiles in viewer space (ten
units per meter). The origin is the wrist, and the sampler's contact and
the sleeve flex pivot agree with the reach solver in ego.rs.
"""

from collections import defaultdict
from io import BytesIO
from math import pi, cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image
from optimize_glb_png import pack_glb

MESH = Path(__file__).resolve().parents[2] / "thaw-viewer/assets/mesh"
ORIGIN = np.zeros(3)
X, Y, Z = np.eye(3)
TIP = np.array([-0.3, 0.42, -1.9])
LENGTH = np.linalg.norm(TIP)


def unit(v):
    return v / np.maximum(1e-12, np.linalg.norm(v, axis=-1, keepdims=True))


A = unit(TIP)
R = unit(np.cross(A, Y))
U = np.cross(R, A)
ARM = unit(np.array([1.1, -0.45, 0.55]))
# Linear pigments, including occlusion at seams and inside the cup.
rubber = (0.017, 0.025, 0.036)
ink = (0.005, 0.011, 0.017)
hide = (0.066, 0.101, 0.124)
cloth = (0.105, 0.137, 0.146)
enamel = (0.70, 0.68, 0.538)
chamois = (0.177, 0.096, 0.042)
signal = (0.91, 0.085, 0.018)
tape = (0.92, 0.52, 0.057)
steel = (0.28, 0.347, 0.377)
mica = (0.024, 0.055, 0.065)
ice = (0.069, 0.918, 0.977)
role = "insulated role enamel"
fabric = "ripstop"
metal = "bead blasted alloy"
paint = "ceramic"
lamp = "sample readout"


class Kit:
    def __init__(self):
        self.doc = dict(
            asset=dict(version="2.0"),
            scene=0,
            scenes=[dict(nodes=[])],
            nodes=[],
            meshes=[],
            buffers=[],
            bufferViews=[],
            accessors=[],
            materials=[],
            images=[],
            textures=[],
        )
        self.binary = bytearray()
        self.groups = defaultdict(list)
        self.joints = {}
        self.names = {}
        self.current = None

    def node(self, name, pivot=ORIGIN, parent=None):
        self.current = name
        self.joints[name] = (pivot, parent)

    def view(self, data):
        self.binary.extend(bytes(-len(self.binary) % 4))
        views = self.doc["bufferViews"]
        views.append(dict(buffer=0, byteOffset=len(self.binary), byteLength=len(data)))
        self.binary.extend(data)
        return len(views) - 1

    def accessor(self, data, kind):
        ind = kind == "indices"
        data = np.asarray(data)
        if not np.isfinite(data).all() or (
            ind and (data.min() < 0 or data.max() > 65535)
        ):
            raise ValueError(kind)
        data = data.astype("<u2" if ind else "<f4")
        values = self.doc["accessors"]
        a = dict(
            bufferView=self.view(data.tobytes()),
            componentType=5123 if ind else 5126,
            count=len(data),
            type="SCALAR" if ind else "VEC" + str(data.shape[1]),
        )
        if kind == "POSITION":
            a.update(min=data.min(0).tolist(), max=data.max(0).tolist())
        values.append(a)
        return len(values) - 1

    def material(self, name):
        if name not in self.names:
            satin = name == metal
            woven = name in (role, fabric)
            pbr = dict(
                metallicFactor=0.58 if satin else 0.0,
                roughnessFactor=0.38 if satin else 0.83 if woven else 0.45,
            )
            if name == role:
                pbr.update(baseColorFactor=[0.72, 0.75, 0.04, 1.0])
            if woven:
                if not self.doc["images"]:
                    y, x = np.indices((256, 256))
                    warp = np.sin(x * pi / 2) * np.cos(y * pi / 2)
                    base = (
                        224
                        + 14 * warp
                        + np.random.default_rng(18).normal(0, 5, x.shape)
                    )
                    base += np.where((x % 32 < 2) | (y % 32 < 2), 16, 0)
                    data = BytesIO()
                    Image.fromarray(base.clip(0, 255).astype("uint8")).convert(
                        "RGB"
                    ).save(data, format="PNG")
                    self.doc["images"].append(
                        dict(
                            mimeType="image/png", bufferView=self.view(data.getvalue())
                        )
                    )
                    self.doc["textures"].append(dict(source=0))
                pbr.update(baseColorTexture=dict(index=0))
            mat = dict(name=name, pbrMetallicRoughness=pbr)
            if name == lamp:
                mat["emissiveFactor"] = [0.065, 0.74, 0.95]
            self.names[name] = len(self.doc["materials"])
            self.doc["materials"].append(mat)
        return self.names[name]

    def save(self, path):
        ids = {k: i for i, k in enumerate(self.joints)}
        for key, (pivot, parent) in self.joints.items():
            node = dict(
                name=key,
                translation=(
                    pivot - self.joints.get(parent, (ORIGIN, None))[0]
                ).tolist(),
            )
            self.doc["nodes"].append(node)
            if parent is None:
                self.doc["scenes"][0]["nodes"].append(ids[key])
            children = [ids[k] for k, (_, p) in self.joints.items() if p == key]
            if children:
                node["children"] = children
            parts = []
            for (owner, material), blocks in self.groups.items():
                if owner != key:
                    continue
                vertices, normals, colours, uv, indices = zip(*blocks)
                offset = np.cumsum([0] + [len(p) for p in vertices])
                attributes = {
                    k: self.accessor(v, k)
                    for k, v in (
                        ("POSITION", np.vstack(vertices) - pivot),
                        ("NORMAL", np.vstack(normals)),
                        ("COLOR_0", np.vstack(colours)),
                        ("TEXCOORD_0", np.vstack(uv)),
                    )
                }
                faces = np.concatenate(
                    [a + b for a, b in zip(indices, offset[:-1], strict=True)]
                )
                parts.append(
                    dict(
                        attributes=attributes,
                        indices=self.accessor(faces, "indices"),
                        material=self.material(material),
                    )
                )
            if parts:
                node["mesh"] = len(self.doc["meshes"])
                self.doc["meshes"].append(dict(name=key + " surface", primitives=parts))
        for key in ("textures", "images"):
            if not self.doc[key]:
                del self.doc[key]
        self.doc["buffers"] = [dict(byteLength=len(self.binary))]
        path.write_bytes(pack_glb(self.doc, bytes(self.binary)))

    def skin(self, p, c, m, closed=True):
        # p encodes rings around the long axis. Keep a shared normal across
        # the texture seam, and light the recesses through vertex pigments.
        n, w, _ = p.shape
        along = np.gradient(p, axis=0)
        around = (
            np.roll(p, -1, axis=1) - np.roll(p, 1, axis=1)
            if closed
            else np.gradient(p, axis=1)
        )
        norm = unit(np.cross(around, along))
        rgb = np.broadcast_to(c, p.shape).clip(0, 1)
        if closed:
            p, norm, rgb = [np.concatenate([x, x[:, :1]], 1) for x in (p, norm, rgb)]
            w += 1
        a = np.arange(n * w).reshape(n, w)[:-1, :-1].flatten()
        faces = (a[:, None] + [0, 1, w + 1, 0, w + 1, w]).flatten()
        uv = np.zeros((n, w, 2))
        for i in (0, 1):
            dif = np.linalg.norm(np.diff(p, axis=i), axis=-1)
            coord = np.cumsum(dif.mean(axis=1 - i))
            if i:
                uv[:, 1:, 0] = coord
            else:
                uv[1:, :, 1] = coord[:, None]
        self.groups[(self.current, m)].append(
            (
                p.reshape(-1, 3),
                norm.reshape(-1, 3),
                rgb.reshape(-1, 3),
                uv.reshape(-1, 2) / 0.68,
                faces,
            )
        )

    def loft(
        self,
        center,
        direction,
        profile,
        c,
        m=paint,
        sides=28,
        oval=1.0,
        exponent=1.0,
        guide=None,
    ):
        along = unit(direction)
        if guide is None:
            guide = X if abs(along[0]) < 0.9 else Y
        y = unit(np.cross(along, guide))
        x = np.cross(y, along)
        ang = np.arange(sides) * tau / sides

        def power(t):
            return np.sign(t) * np.abs(t) ** exponent

        radial = (
            power(np.cos(ang))[:, None] * x + power(np.sin(ang))[:, None] * y * oval
        )
        p = np.array([center + along * t + radial * r for t, r, *_ in profile])
        shade = np.array([row[2] if len(row) > 2 else 1.0 for row in profile])[
            :, None, None
        ]
        self.skin(p, shade * np.array(c), m)

    def band(self, center, axis, r, width, c, m=paint, b=0.008, **kwargs):
        t = width / 2
        b = min(b, t * 0.85, r * 0.35)
        self.loft(
            center,
            axis,
            [
                (-t, 0.001, 0.58),
                (-t, r - b, 0.83),
                (-t + 0.35 * b, r - 0.22 * b),
                (-t + b, r),
                (t - b, r),
                (t - 0.35 * b, r - 0.22 * b),
                (t, r - b),
                (t, 0.001, 0.8),
            ],
            c,
            m,
            **kwargs,
        )

    def curve(
        self, points, radii, guide, c, m=fabric, sides=14, oval=1.0, exponent=1.0
    ):
        p = np.asarray(points)
        axis = unit(np.gradient(p, axis=0))
        side = unit(np.cross(axis, guide))
        up = np.cross(side, axis)
        a = np.arange(sides) * tau / sides

        def shape(t):
            return (np.sign(t) * np.abs(t) ** exponent)[None, :, None]

        v = up[:, None] * shape(np.cos(a)) * oval + side[:, None] * shape(np.sin(a))
        self.skin(p[:, None] + np.asarray(radii)[:, None, None] * v, c, m)


def glove():
    k = Kit()
    # Soft-shell insulation with an asymmetric gathers pattern along the
    # inside of the elbow and a ripstop yoke down the outside.
    k.node("insulated forearm")
    side = unit(np.cross(ARM, Y))
    top = np.cross(side, ARM)
    theta = np.arange(48) * tau / 48
    d = top * np.cos(theta)[:, None] + side * np.sin(theta)[:, None]
    profiles = [
        (0.29, 0.18),
        (0.39, 0.249),
        (0.46, 0.281),
        (0.60, 0.279),
        (0.68, 0.288),
        (0.72, 0.33),
        (0.80, 0.348),
        (0.95, 0.358),
        (1.06, 0.353),
        (1.15, 0.335),
        (1.23, 0.31),
        (1.30, 0.326),
        (1.36, 0.367),
        (1.43, 0.37),
        (1.49, 0.36),
        (1.57, 0.346),
        (1.63, 0.35),
        (1.73, 0.375),
        (1.96, 0.389),
        (2.09, 0.383),
        (2.21, 0.348),
        (2.28, 0.346),
        (2.34, 0.399),
        (2.44, 0.417),
        (2.62, 0.418),
        (2.77, 0.389),
        (2.86, 0.395),
        (2.94, 0.434),
        (3.18, 0.442),
        (3.6, 0.456),
        (4.3, 0.444),
        (5.1, 0.453),
        (7.55, 0.415),
    ]
    rings = []
    pigment = []
    for t, r in profiles:
        fold = (1 if t > 1 else 0) * np.sin(theta * 2 + t * 1.7)
        seam = np.exp(-(((np.cos(theta * 2) - 0.5) / 0.12) ** 2))
        crinkle = np.sin(7 * theta + t * 2) * 0.006 + np.cos(theta * 3 - t) * 0.009
        rings.append(
            (t + 0.064 * fold)[:, None] * ARM
            + d * (r + crinkle - 0.011 * seam)[:, None]
        )
        val = np.clip(1 - 1.85 * max(0, 0.37 - r) - seam * 0.27, 0.4, 1.0)
        pigment.append(val[:, None] * np.array([0.91, 0.77, 0.6]))
    k.skin(np.asarray(rings), np.asarray(pigment), role)
    # An overlock seam and two dark reinforced side gores stitched into the shell.
    for start in (5, 29):
        a = np.asarray(rings)[5:, start : start + 15]
        b = a + 0.004 * d[start : start + 15]
        shade = np.ones(15)
        shade[[0, 1, -2, -1]] = [0.34, 1.55, 1.55, 0.34]
        k.skin(b, np.array(hide) * shade[:, None], fabric, False)
    # Tight weather flap over the seal. Longitudinal ribs alternate with
    # sloped bevels on the lock. Sleeve and cuff pivot as one unit.
    k.node("sealed wrist cuff")
    k.loft(
        ORIGIN,
        ARM,
        [
            (0.245, 0.16),
            (0.276, 0.235),
            (0.319, 0.291),
            (0.354, 0.297),
            (0.412, 0.303),
            (0.46, 0.281),
            (0.492, 0.25),
        ],
        rubber,
    )
    k.band(ARM * 0.372, ARM, 0.301, 0.021, steel, metal, sides=32)
    k.node("panel seam closure")
    k.loft(
        ORIGIN,
        ARM,
        [
            (0.323, 0.192),
            (0.355, 0.268),
            (0.407, 0.303),
            (0.65, 0.314),
            (0.72, 0.316),
            (0.74, 0.287),
        ],
        rubber,
    )
    for t, r, w, c, m in [
        (0.418, 0.309, 0.035, steel, metal),
        (0.49, 0.322, 0.105, hide, fabric),
        (0.575, 0.319, 0.047, enamel, paint),
        (0.64, 0.318, 0.073, signal, paint),
        (0.71, 0.333, 0.042, rubber, paint),
    ]:
        k.band(ARM * t, ARM, r, w, c, m, sides=32)
    for i in range(14):
        a = tau * i / 14
        q = top * cos(a) + side * sin(a)
        k.band(
            ARM * 0.495 + q * 0.317,
            q,
            0.044,
            0.024,
            rubber,
            paint,
            sides=10,
            oval=0.71,
            guide=ARM,
            exponent=0.52,
        )
    # A broad black woven ID band with twin reflective stripes over the
    # pressure liner. All the trim below is swept over the moving sleeve.
    for lo, hi, r, c in [
        (1.02, 1.29, 0.364, ink),
        (1.04, 1.27, 0.37, hide),
        (1.09, 1.136, 0.373, enamel),
        (1.155, 1.19, 0.373, tape),
    ]:
        k.loft(
            ORIGIN,
            ARM,
            [
                (lo, r - 0.017, 0.65),
                (lo + 0.008, r),
                (hi - 0.008, r),
                (hi, r - 0.016, 0.66),
            ],
            c,
            fabric,
            sides=36,
        )
    # Wrist seal extends into the heel. The outside is a continuous contour
    # from the wrist over the metacarpals to the first finger.
    k.node("glove palm")
    k.curve(
        [
            ARM * 0.49,
            ARM * 0.36,
            ARM * 0.25,
            R * 0.21 + A * 0.035,
            R * 0.207 + A * 0.15,
            R * 0.21 + A * 0.33,
            R * 0.215 + A * 0.48,
            R * 0.215 + A * 0.59,
            R * 0.20 + A * 0.675,
            R * 0.19 + A * 0.71,
        ],
        [0.194, 0.238, 0.207, 0.183, 0.171, 0.158, 0.154, 0.143, 0.09, 0.006],
        U,
        hide,
        sides=24,
        oval=1.34,
        exponent=0.8,
    )
    k.curve(
        [
            R * 0.28 + A * t + U * 0.042
            for t in (-0.043, 0.045, 0.2, 0.43, 0.585, 0.652)
        ],
        [0.01, 0.086, 0.094, 0.076, 0.056, 0.006],
        U,
        rubber,
        oval=1.91,
        exponent=0.72,
    )
    k.curve(
        [R * 0.222 + A * t - U * 0.046 for t in (-0.12, -0.04, 0.18, 0.3, 0.35)],
        [0.01, 0.082, 0.096, 0.051, 0.01],
        U,
        chamois,
        oval=1.5,
    )
    # Four different padded phalanges hug the shaft. The palm heel slopes
    # away under the little finger. Roll the pads around the knuckles.
    for i, (t, r) in enumerate(
        ((-0.033, 0.082), (0.139, 0.092), (0.324, 0.096), (0.511, 0.091))
    ):
        name = f"finger {i}"

        def place(deg, radius=0.126, shift=0):
            a = np.radians(deg)
            return A * (t + shift) + (R * cos(a) - U * sin(a)) * (r + radius)

        pivot = place(30)
        middle = place(167)
        k.node(name, pivot)
        k.curve(
            [place(a) for a in (1, 16, 32, 53, 73, 95, 114, 130, 145, 163, 173, 181)],
            r
            * np.array(
                [0.69, 0.92, 1.07, 1.05, 1, 0.96, 1.03, 1.05, 1, 0.96, 0.69, 0.02]
            ),
            A,
            cloth,
            oval=0.95,
            exponent=0.84,
        )
        # A stitched outer welt, then a split backing in soft, contrasting
        # leather. The end rounds over the proximal joint.
        for start, end, color in [(31, 89, rubber), (96, 153, hide)]:
            for radial, base, pad in [(0.86, 1.0, rubber), (1.0, 0.78, color)]:
                k.curve(
                    [place(a, 0.126 + radial * r) for a in np.linspace(start, end, 7)],
                    r * base * np.array([0.025, 0.21, 0.28, 0.305, 0.28, 0.21, 0.025]),
                    A,
                    pad,
                    paint,
                    sides=10,
                    oval=2.48,
                    exponent=0.66,
                )
        k.curve(
            [place(a, 0.126 + r * 1.05) for a in (65, 69, 73, 76)],
            [0.003, 0.019, 0.019, 0.003],
            A,
            signal if i == 3 else enamel,
            paint,
            sides=10,
            oval=2.55,
        )
        k.node(name + " tip", middle, name)
        k.curve(
            [place(a) for a in (151, 159, 168, 181, 200, 218, 232, 244, 250)],
            r * np.array([0.01, 0.77, 0.98, 1, 0.97, 0.94, 0.85, 0.53, 0.01]),
            A,
            rubber,
            exponent=0.83,
        )
        k.curve(
            [place(a, 0.126 + 0.90 * r) for a in (173, 181, 194, 207, 222, 232, 239)],
            [0.002, 0.014, 0.021, 0.022, 0.020, 0.014, 0.002],
            A,
            chamois,
            sides=12,
            oval=3.1,
            exponent=0.73,
        )
        for angle in (190, 200, 210):
            k.curve(
                [
                    place(angle, 0.126 + 0.90 * r + 0.021, shift)
                    for shift in (-0.041, -0.033, 0.033, 0.041)
                ],
                [0.001, 0.005, 0.005, 0.001],
                R,
                cloth,
                sides=6,
            )
    # Opposition starts at the thenar pad and crosses the index from
    # above the shaft. Retain the independent thumb joint when delivering cargo.
    thumb = np.array(
        [
            (0.23, -0.105, 0.235),
            (0.195, -0.171, 0.394),
            (0.141, -0.197, 0.518),
            (0.038, -0.182, 0.618),
            (-0.076, -0.153, 0.679),
            (-0.157, -0.076, 0.692),
            (-0.185, 0.031, 0.654),
            (-0.175, 0.104, 0.611),
            (-0.153, 0.146, 0.568),
        ]
    )
    points = thumb @ np.stack((R, -U, A))
    k.node("opposing thumb", points[0])
    k.curve(
        points,
        [0.068, 0.108, 0.116, 0.113, 0.112, 0.105, 0.10, 0.08, 0.003],
        A,
        cloth,
        sides=18,
    )
    k.curve(
        points[3:] + A * 0.084,
        [0.012, 0.036, 0.037, 0.032, 0.026, 0.01],
        A,
        rubber,
        oval=0.88,
    )
    k.save(MESH / "thaw_field_forearm.glb")


def cartridges(k):
    # Slender ceramic shoes against opposite facets of a cryo crystal.
    # Both faces arrive in the contact plane together.
    k.node("ice bridge")
    k.band(A * 1.70, A, 0.192, 0.088, mica, metal, oval=0.75, guide=R, exponent=0.55)
    k.band(A * 1.735, A, 0.187, 0.025, ice, lamp, oval=0.71, guide=R, exponent=0.55)
    for sign in [-1, 1]:
        k.node("ice shoe " + str(sign), A * 1.74 + sign * R * 0.112)
        rail = R * sign
        k.curve(
            [
                A * t + rail * r
                for t, r in [
                    (1.684, 0.15),
                    (1.718, 0.151),
                    (1.785, 0.145),
                    (1.887, 0.103),
                    (1.95, 0.097),
                    (1.968, 0.095),
                ]
            ],
            [0.018, 0.048, 0.049, 0.043, 0.039, 0.013],
            U,
            steel,
            metal,
            oval=1.45,
            exponent=0.48,
        )
        k.band(
            A * 1.88 + rail * 0.109,
            A,
            0.048,
            0.079,
            enamel,
            oval=1.49,
            guide=R,
            exponent=0.57,
        )
        k.band(
            A * 1.953 + rail * 0.096,
            A,
            0.046,
            0.034,
            ice,
            lamp,
            oval=1.42,
            guide=R,
            exponent=0.5,
        )
        for i in range(3):
            k.band(
                A * (1.77 + 0.025 * i) + rail * (0.145 - 0.01 * i),
                A,
                0.05,
                0.009,
                ink,
                oval=1.46,
                guide=R,
                exponent=0.45,
            )
    # The ore head has a fluted contact wheel and a sprung copper jacket.
    k.node("ore wheel", A * 1.68)
    k.loft(
        ORIGIN,
        A,
        [
            (1.647, 0.146),
            (1.693, 0.172),
            (1.764, 0.168),
            (1.798, 0.141),
            (1.827, 0.135),
            (1.86, 0.124),
            (1.938, 0.106),
            (1.966, 0.086),
            (1.966, 0.048),
            (1.872, 0.045, 0.18),
        ],
        steel,
        metal,
    )
    copper = (0.63, 0.225, 0.065)
    for n in range(5):
        k.band(A * (1.71 + n * 0.031), A, 0.209 - 0.009 * n, 0.02, copper, metal)
    for i in range(10):
        angle = tau * i / 10
        q = R * cos(angle) + U * sin(angle)
        k.curve(
            [
                A * z + q * r
                for z, r in [
                    (1.832, 0.09),
                    (1.876, 0.121),
                    (1.92, 0.113),
                    (1.953, 0.107),
                    (1.969, 0.086),
                ]
            ],
            [0.013, 0.026, 0.028, 0.024, 0.005],
            q,
            ink if i % 2 else tape,
            metal,
            exponent=0.54,
            oval=0.78,
        )
    # A flexible bellows around a filter membrane. The annular foot stays
    # on the outside of the colony while the colored sample enters the cup.
    k.node("spore collector")
    green = (0.05, 0.56, 0.36)
    k.loft(
        ORIGIN,
        A,
        [
            (1.646, 0.14),
            (1.703, 0.16),
            (1.744, 0.137),
            (1.772, 0.111),
            (1.809, 0.109),
            (1.878, 0.134),
            (1.91, 0.132),
            (1.929, 0.107),
        ],
        mica,
    )
    for i in range(4):
        k.band(
            A * (1.688 + 0.044 * i),
            A,
            0.197 - 0.016 * i,
            0.029,
            green if i == 0 else rubber,
        )
    k.loft(
        ORIGIN,
        A,
        [
            (1.805, 0.106),
            (1.827, 0.118),
            (1.889, 0.143),
            (1.923, 0.148),
            (1.939, 0.147),
            (1.94, 0.126),
            (1.896, 0.11, 0.4),
            (1.801, 0.075, 0.14),
        ],
        enamel,
    )
    k.band(A * 1.941, A, 0.152, 0.053, green)
    k.band(A * 1.964, A, 0.137, 0.012, rubber)
    k.node("sample piston", A * 1.847)
    # A sliding telltale on the casing follows the piston.
    for side in (-R, R):
        k.band(
            A * 1.573 + side * 0.21,
            side,
            0.055,
            0.035,
            green,
            guide=A,
            oval=0.63,
            exponent=0.48,
        )
        k.band(
            A * 1.573 + side * 0.234, side, 0.026, 0.018, ice, lamp, guide=A, oval=0.66
        )


def sampler():
    k = Kit()
    k.node("thermal sampler")
    # The handle runs through all four fingers, with a lanyard lock at
    # the heel and a compressible gasket under the removable sensor head.
    k.loft(
        ORIGIN,
        A,
        [
            (-0.28, 0.001),
            (-0.275, 0.108),
            (-0.245, 0.14),
            (-0.228, 0.14),
            (-0.22, 0.128),
            (0.721, 0.128),
            (0.74, 0.153),
            (0.795, 0.153),
            (0.8, 0.11),
        ],
        rubber,
        sides=24,
    )
    for t, r, w, c in [
        (-0.246, 0.143, 0.036, steel),
        (-0.189, 0.136, 0.039, signal),
        (0.774, 0.162, 0.055, steel),
        (0.83, 0.18, 0.052, rubber),
    ]:
        k.band(A * t, A, r, w, c, metal)
    # Fluted amber ferrule, flared shoulders, and a rounded triangular
    # ceramic housing with a dark split line between the two castings.
    k.loft(
        ORIGIN,
        A,
        [
            (0.809, 0.136),
            (0.83, 0.196),
            (0.865, 0.214),
            (0.892, 0.216),
            (0.945, 0.212),
            (0.958, 0.207),
            (1.22, 0.20),
            (1.59, 0.196),
            (1.68, 0.16),
            (1.70, 0.13),
        ],
        rubber,
        oval=0.92,
        exponent=0.62,
        guide=R,
    )
    k.band(
        A * 0.918, A, 0.226, 0.127, signal, b=0.018, oval=0.93, exponent=0.63, guide=R
    )
    for t, r, w, c in [(0.844, 0.201, 0.019, ink), (0.989, 0.214, 0.043, steel)]:
        k.band(A * t, A, r, w, c, metal, oval=0.94, exponent=0.62, guide=R)
    k.loft(
        ORIGIN,
        A,
        [
            (1.01, 0.196, 0.56),
            (1.036, 0.236, 0.91),
            (1.075, 0.254),
            (1.161, 0.257),
            (1.361, 0.252),
            (1.472, 0.242),
            (1.52, 0.217),
            (1.531, 0.190, 0.7),
        ],
        enamel,
        oval=0.91,
        exponent=0.59,
        guide=R,
        sides=36,
    )
    k.band(A * 1.563, A, 0.212, 0.066, hide, metal, oval=0.92, exponent=0.65, guide=R)
    k.band(A * 1.64, A, 0.209, 0.084, signal, oval=0.92, exponent=0.7, guide=R)
    # The inspection windows share a raised removable bezel, small
    # phosphor cells and a scribed scale. They read from either hand roll.
    for side, (q, tangent) in enumerate(((-R, U), (R, U), (U, R), (-U, R))):
        face = 1.259 * A + q * (0.246 if abs(q @ R) > 0.5 else 0.222)

        def key(delta, h, w, b, c, m=paint):
            k.band(
                face + q * h + delta,
                q,
                w,
                0.017,
                c,
                m,
                oval=b / w,
                exponent=0.45,
                sides=16,
                guide=A,
            )

        key(ORIGIN, 0, 0.214, 0.118, rubber)
        key(ORIGIN, 0.009, 0.191, 0.095, steel, metal)
        key(ORIGIN, 0.016, 0.18, 0.084, mica)
        if side == 1:
            # The ribbed mechanical catch on the back releases the liner.
            key(ORIGIN, 0.023, 0.144, 0.049, steel, metal)
            for i in range(7):
                key(A * (i - 3) * 0.04, 0.031, 0.012, 0.04, rubber)
            continue
        if side == 2:
            # Round pressure gauge and analog needle on top.
            dial = face + A * 0.061 + q * 0.028
            for r, h, c in [
                (0.095, 0.002, ink),
                (0.084, 0.009, steel),
                (0.073, 0.018, enamel),
            ]:
                k.band(dial + q * h, q, r, 0.018, c, sides=26)
            for i in range(9):
                angle = -0.57 * pi + i * 0.14 * pi
                unit_tick = A * cos(angle) + tangent * sin(angle)
                k.band(
                    dial + unit_tick * 0.055 + q * 0.027,
                    q,
                    0.012,
                    0.005,
                    signal if i > 6 else ink,
                    sides=8,
                    guide=unit_tick,
                    oval=0.36,
                )
            k.band(
                dial + q * 0.034 - A * 0.017,
                q,
                0.046,
                0.006,
                signal,
                sides=10,
                guide=A * 0.6 + tangent,
                oval=0.17,
            )
            for i in range(3):
                key(
                    A * (-0.139 + i * 0.034),
                    0.028,
                    0.009,
                    0.046,
                    ice if i == 1 else hide,
                    lamp if i == 1 else paint,
                )
            continue
        if side == 3:
            # The trigger is guarded on both edges by the case.
            key(ORIGIN, 0.027, 0.152, 0.055, rubber)
            key(A * -0.055, 0.035, 0.083, 0.047, signal)
            for i in range(4):
                key(A * (0.05 + i * 0.029), 0.032, 0.007, 0.04, steel, metal)
            continue
        key(A * 0.085, 0.026, 0.055, 0.053, ink)
        key(A * 0.085, 0.031, 0.041, 0.04, ice, lamp)
        for i in range(5):
            key(
                A * (-0.131 + i * 0.032),
                0.026,
                0.01,
                0.026 + 0.006 * i,
                ice if i < 3 else cloth,
                lamp if i < 3 else paint,
            )
        for i in (-1, 1):
            k.band(
                face + q * 0.007 + A * (0.195 * i),
                q,
                0.012,
                0.017,
                steel,
                metal,
                sides=6,
            )
    # Four independent sprung shoes surrounding a dark annular mouth.
    cartridges(k)
    k.node("survey contact")
    k.loft(
        ORIGIN,
        A,
        [
            (1.65, 0.144),
            (1.68, 0.162),
            (1.705, 0.164),
            (1.72, 0.142),
            (1.82, 0.142),
            (1.85, 0.12),
            (1.864, 0.087),
            (1.85, 0.064, 0.4),
            (1.719, 0.063, 0.15),
        ],
        steel,
        metal,
    )
    k.band(A * 1.746, A, 0.151, 0.034, ink)
    k.band(A * 1.79, A, 0.147, 0.031, ice, lamp)
    for angle in (pi * 0.25, pi * 0.75, pi * 1.25, pi * 1.75):
        q = R * cos(angle) + U * sin(angle)
        k.curve(
            [
                q * r + A * t
                for t, r in [
                    (1.606, 0.189),
                    (1.649, 0.187),
                    (1.724, 0.192),
                    (1.81, 0.184),
                    (1.901, 0.158),
                    (1.963, 0.134),
                    (1.993, 0.123),
                    (2.004, 0.123),
                ]
            ],
            [0.018, 0.033, 0.036, 0.036, 0.033, 0.031, 0.026, 0.003],
            q,
            enamel,
            metal,
            exponent=0.56,
            oval=0.68,
        )
        k.band(A * 1.721 + q * 0.209, q, 0.019, 0.014, ink, metal, sides=10)
    k.loft(
        ORIGIN,
        A,
        [
            (1.75, 0.066, 0.32),
            (1.875, 0.071),
            (LENGTH - 0.01, 0.079),
            (LENGTH, 0.075),
            (LENGTH, 0.042),
            (LENGTH - 0.012, 0.04, 0.67),
            (1.76, 0.039, 0.2),
        ],
        steel,
        metal,
        sides=24,
    )
    k.band(A * (LENGTH - 0.014), A, 0.028, 0.03, ice, lamp, sides=16)
    k.save(MESH / "thaw_field_instrument.glb")


if __name__ == "__main__":
    glove()
    sampler()
