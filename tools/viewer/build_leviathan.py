"""Author the leviathan from code: body, belly plating, fins, fluke and rig.

Run with Blender 5.2.1 from the repository root:

    blender -b --factory-startup --python tools/viewer/build_leviathan.py -- \
        [--out thaw-viewer/assets/mesh/thaw_leviathan.glb] [--preview DIR] \
        [--portrait thaw-viewer/assets/ui/fauna_leviathan_close.png]

Everything here is original geometry: lofted sections with shingled dorsal
armor, throat pleats and transverse belly scutes, two ray fins, a fluke,
pelvic fins, dorsal thorns and pale flank nodes. Color is painted per vertex
(COLOR_0) in the art bible's leviathan family (#5A4A6A, cool rim on plate
and fin edges), so the file carries no texture.

The contract with the viewer (`iso_world.rs`): a skinned scene whose first
animation is the hover loop, sampled at replay time, about 138 model units
across the fins and 124 long, nose at -Y in Blender (+Z in glTF), centered
on the origin. Fin bones are named `Fin_*` so the retired wing spread
(`lift_leviathan_wings`, which matches `Wing_*`) leaves them alone.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
OUT = ROOT / "thaw-viewer/assets/mesh/thaw_leviathan.glb"
PREVIEW = None
PORTRAIT = None
i = 0
while i < len(argv):
    if argv[i] == "--out":
        OUT = Path(argv[i + 1]).resolve()
        i += 2
    elif argv[i] == "--preview":
        PREVIEW = Path(argv[i + 1]).resolve()
        i += 2
    elif argv[i] == "--portrait":
        PORTRAIT = Path(argv[i + 1]).resolve()
        i += 2
    else:
        raise SystemExit(f"unknown argument {argv[i]}")

# Linear albedo. The viewer lifts fauna base color by 1.3 (`fauna_finish.rs`).
DORSAL = np.array([0.038, 0.029, 0.068])
DORSAL_DEEP = np.array([0.014, 0.011, 0.028])
FLANK = np.array([0.062, 0.046, 0.100])
BELLY = np.array([0.100, 0.088, 0.140])
BELLY_SEAM = np.array([0.026, 0.019, 0.045])
RIM = np.array([0.190, 0.270, 0.450])
MEMBRANE = np.array([0.075, 0.052, 0.112])
MOUTH = np.array([0.018, 0.012, 0.030])
NODE = np.array([0.520, 0.780, 0.800])
THORN = np.array([0.300, 0.290, 0.360])

HALF_LENGTH = 58.0


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, w):
    w = np.asarray(w, dtype=float)[..., None]
    return a * (1.0 - w) + b * w


def curve(points, t):
    """A smooth curve through control points (monotone cubic on a fine grid)."""
    xs = np.array([p[0] for p in points])
    ys = np.array([p[1] for p in points])
    fine = np.linspace(0.0, 1.0, 801)
    lin = np.interp(fine, xs, ys)
    kernel = np.exp(-0.5 * (np.arange(-40, 41) / 14.0) ** 2)
    kernel /= kernel.sum()
    pad = np.concatenate([np.full(40, lin[0]), lin, np.full(40, lin[-1])])
    smooth = np.convolve(pad, kernel, mode="valid")
    # Keep the end values exact.
    smooth += (lin[0] - smooth[0]) * (1 - fine) + (lin[-1] - smooth[-1]) * fine
    return np.interp(t, fine, smooth)


def mottle(x, y, z):
    """Broad painterly value patches, about plus or minus eight percent."""
    return 1.0 + 0.08 * (
        np.sin(x * 0.21 + 1.3) * np.sin(y * 0.17 + 0.4)
        + 0.6 * np.sin(y * 0.39 + z * 0.3 + 2.1) * np.sin(x * 0.33 + 0.9)
    )


class Soup:
    """Vertices with color and bone weights, and quads over them."""

    def __init__(self):
        self.co = []
        self.color = []
        self.weights = []  # dict bone -> weight
        self.faces = []

    def grid(self, co, color, weights, flip=False, wrap=False):
        """Add an (n, m, 3) grid. `weights` is a function of a point."""
        n, m, _ = co.shape
        base = len(self.co)
        for a in range(n):
            for b in range(m):
                p = co[a, b]
                self.co.append(tuple(p))
                self.color.append(tuple(np.clip(color[a, b], 0.0, 1.0)))
                self.weights.append(weights(p))
        cols = m if wrap else m - 1
        for a in range(n - 1):
            for b in range(cols):
                b2 = (b + 1) % m
                quad = [
                    base + a * m + b,
                    base + a * m + b2,
                    base + (a + 1) * m + b2,
                    base + (a + 1) * m + b,
                ]
                self.faces.append(quad[::-1] if flip else quad)


def body_weights(p):
    y = p[1]
    tail = float(smoothstep(24.0, 40.0, y))
    fluke = float(smoothstep(42.0, 54.0, y))
    return {"Body": 1.0 - tail, "Tail": tail - fluke, "Fluke": fluke}


def fin_weights(side):
    name, tip = (f"Fin_{side}", f"FinTip_{side}")

    def weights(p):
        x = abs(p[0])
        fin = float(smoothstep(13.0, 24.0, x))
        outer = float(smoothstep(36.0, 52.0, x))
        return {"Body": 1.0 - fin, name: fin - outer, tip: outer}

    return weights


# ---------------------------------------------------------------------------
# Body: a loft of sections from nose (t = 0) to tail stock (t = 1).

WIDTH = [(0.0, 3.0), (0.04, 11.5), (0.12, 15.5), (0.30, 17.0), (0.48, 14.0),
         (0.66, 8.5), (0.84, 3.6), (1.0, 1.6)]
TOP = [(0.0, 1.6), (0.05, 6.0), (0.14, 9.5), (0.30, 11.5), (0.50, 9.5),
       (0.70, 6.0), (0.86, 3.2), (1.0, 1.5)]
BOTTOM = [(0.0, 1.8), (0.05, 5.0), (0.14, 8.0), (0.30, 9.5), (0.50, 7.5),
          (0.70, 4.6), (0.86, 2.6), (1.0, 1.4)]

DORSAL_PLATES = np.linspace(0.13, 0.90, 10)
BELLY_PLATES = np.linspace(0.31, 0.92, 15)
PLEATS = 9  # per side, on the throat


def saw(t, edges):
    """Position inside the plate that holds t, 0 at its front edge, and the
    plate's index. Outside the plated span both are zero."""
    idx = np.clip(np.searchsorted(edges, t, side="right") - 1, 0, len(edges) - 2)
    frac = (t - edges[idx]) / (edges[idx + 1] - edges[idx])
    inside = (t >= edges[0]) & (t <= edges[-1])
    return np.where(inside, np.clip(frac, 0.0, 1.0), 0.0), idx


def build_body(soup):
    around = 76
    plain = np.linspace(0.0, 1.0, 104)
    eps = 1e-4
    steps = []
    for edge in list(DORSAL_PLATES[1:-1]) + list(BELLY_PLATES[1:-1]):
        steps += [edge - eps, edge + eps]
    t = np.unique(np.concatenate([plain, steps]))
    theta = np.linspace(0.0, 2.0 * math.pi, around, endpoint=False)
    T, TH = np.meshgrid(t, theta, indexing="ij")
    sin, cos = np.sin(TH), np.cos(TH)
    up = np.clip(sin, 0.0, 1.0)
    down = np.clip(-sin, 0.0, 1.0)

    width = curve(WIDTH, T)
    height = np.where(sin >= 0.0, curve(TOP, T), curve(BOTTOM, T))
    # A boxier belly (so plates read from below) under a ridged back.
    exponent = np.where(sin >= 0.0, 0.86, 0.62)
    x = width * np.sign(cos) * np.abs(cos) ** np.where(sin >= 0.0, 0.9, 0.72)
    z = height * np.sign(sin) * np.abs(sin) ** exponent
    y = -HALF_LENGTH + 2.0 * HALF_LENGTH * T

    # Dorsal armor: shingles that lift toward their trailing edge.
    dfrac, didx = saw(T, DORSAL_PLATES)
    dmask = smoothstep(0.12, 0.45, up)
    dlift = (0.02 + 0.10 * dfrac**1.6) * dmask
    # The skull shield ahead of the first shingle, with a raised brow rim.
    shield = smoothstep(0.05, 0.11, T) * (1.0 - smoothstep(0.125, 0.131, T))
    dlift += 0.07 * shield * dmask
    # Belly scutes: transverse plates behind the throat.
    bfrac, bidx = saw(T, BELLY_PLATES)
    bmask = smoothstep(0.30, 0.62, down)
    blift = (0.075 * bfrac**1.3) * bmask
    # Throat pleats: grooves running back from the jaw.
    throat = smoothstep(0.035, 0.09, T) * (1.0 - smoothstep(0.26, 0.33, T))
    groove = 0.5 - 0.5 * np.cos(TH * 2.0 * PLEATS * 2.0)
    pmask = throat * smoothstep(0.22, 0.55, down)
    plift = -0.085 * groove**2.0 * pmask
    # The mouth: a wide slot under the snout.
    mouth = (
        (1.0 - smoothstep(0.075, 0.10, T))
        * smoothstep(0.004, 0.02, T)
        * smoothstep(0.10, 0.22, down)
        * (1.0 - smoothstep(0.42, 0.56, down))
    )
    scale = 1.0 + dlift + blift + plift - 0.16 * mouth
    x, z = x * scale, z * scale
    # The whole spine arches a little and the tail stock lifts.
    z = z + 2.2 * np.sin(np.clip(T, 0.0, 1.0) * math.pi) + 3.0 * smoothstep(0.7, 1.0, T) - 1.0

    # Paint.
    base = mix(mix(FLANK, DORSAL, smoothstep(0.05, 0.6, up)), BELLY, smoothstep(0.18, 0.6, down))
    # Each shingle is darker at its root (under the one ahead) and catches a
    # cool edge at its lip.
    root = (1.0 - smoothstep(0.0, 0.22, dfrac)) * dmask * (T > DORSAL_PLATES[0])
    lip = smoothstep(0.80, 0.97, dfrac) * dmask
    base = mix(base, DORSAL_DEEP, 0.75 * root)
    base = mix(base, RIM, 0.62 * lip)
    brow = smoothstep(0.105, 0.125, T) * (1.0 - smoothstep(0.125, 0.131, T)) * dmask
    base = mix(base, RIM, 0.5 * brow)
    # Alternate shingles differ a little in value.
    base = base * (1.0 + 0.10 * ((didx % 2) - 0.5) * dmask)[..., None]
    broot = (1.0 - smoothstep(0.0, 0.16, bfrac)) * bmask * (T > BELLY_PLATES[0])
    blip = smoothstep(0.82, 0.98, bfrac) * bmask
    base = mix(base, BELLY_SEAM, 0.85 * broot)
    base = mix(base, RIM * 1.25, 0.50 * blip)
    base = base * (1.0 + 0.08 * ((bidx % 2) - 0.5) * bmask)[..., None]
    base = mix(base, BELLY_SEAM, 0.9 * groove**3.0 * pmask)
    base = mix(base, MOUTH, smoothstep(0.25, 0.8, mouth))
    # A pale lip line over the mouth.
    lipline = (
        (1.0 - smoothstep(0.085, 0.10, T))
        * smoothstep(0.004, 0.02, T)
        * np.exp(-(((down - 0.07) / 0.05) ** 2))
        * (sin < 0.0)
    )
    base = mix(base, RIM, 0.55 * lipline)
    # A keel line under the tail stock and a dark dorsal stripe.
    base = base * mottle(x, y, z)[..., None]

    co = np.stack([x, y, z], axis=-1)
    soup.grid(co, base, body_weights, wrap=True)
    # Close the nose and the tail end with fans.
    for ring, flip in ((0, True), (len(t) - 1, False)):
        center = co[ring].mean(axis=0)
        fan = np.stack([np.tile(center, (around, 1)), co[ring]], axis=0)
        color = np.stack([np.tile(base[ring].mean(axis=0), (around, 1)), base[ring]], axis=0)
        soup.grid(fan, color, body_weights, wrap=True, flip=flip)
    return co, t


# ---------------------------------------------------------------------------
# Fins: a fan of rays from the shoulder with membrane between them.

FIN_RAYS = 6
SHOULDER = np.array([11.0, -33.0, 3.5])
FIN_OUTLINE = [(-14.0, 30.0), (2.0, 50.0), (16.0, 61.0), (32.0, 54.0), (52.0, 45.0),
               (74.0, 39.0), (98.0, 37.0)]


def fin_surface(sign):
    phis = np.linspace(0.0, 1.0, FIN_RAYS * 8 + 1)
    rhos = np.linspace(0.0, 1.0, 22) ** 0.85
    P, R = np.meshgrid(phis, rhos, indexing="ij")
    degrees = np.array([p[0] for p in FIN_OUTLINE])
    radii = np.array([p[1] for p in FIN_OUTLINE])
    span = degrees[-1] - degrees[0]
    alpha = np.radians(degrees[0] + P * span)
    outline = curve([((d - degrees[0]) / span, r) for d, r in zip(degrees, radii)], P)
    ray = np.abs(np.cos(math.pi * FIN_RAYS * P))
    # The trailing edge hangs back between the ray tips.
    scallop = 1.0 - 0.11 * (1.0 - ray**0.7) * smoothstep(0.08, 0.3, P)
    reach = outline * scallop * R
    x = SHOULDER[0] + reach * np.cos(alpha)
    y = SHOULDER[1] + reach * np.sin(alpha)
    outward = (x - SHOULDER[0]) / 58.0
    # A gull arch: up from the shoulder, tips drooping.
    z = SHOULDER[2] + 6.0 * np.sin(np.clip(outward, 0.0, 1.0) * math.pi * 0.85) - 7.0 * outward**2
    arm = 1.0 - smoothstep(0.0, 0.10, P)
    bone = np.maximum(ray**10.0, arm)
    thick = (5.2 * (1.0 - R) ** 1.4 + 0.28) * (0.30 + 0.70 * bone)
    thick *= smoothstep(1.0, 0.94, R) * 0.999 + 0.001
    edge = np.minimum(smoothstep(0.0, 0.03, P), smoothstep(1.0, 0.985, P))
    thick = thick * (0.25 + 0.75 * edge)
    top = np.stack([sign * x, y, z + thick * 0.62], axis=-1)
    bottom = np.stack([sign * x, y, z - thick * 0.38], axis=-1)
    rim = smoothstep(0.86, 1.0, R)
    top_color = mix(mix(MEMBRANE * 0.8, FLANK * 1.5, bone), RIM, 0.6 * rim * (0.5 + 0.5 * ray))
    top_color = mix(top_color, RIM, 0.40 * (ray**24.0) * smoothstep(0.15, 0.5, R))
    under = mix(BELLY * 0.80, BELLY_SEAM, 0.85 * ray**6.0)
    under = mix(under, FLANK, 0.5 * arm)
    under = mix(under, RIM * 1.15, 0.50 * rim)
    # Growth bands across the membrane, read from below.
    band = 0.5 + 0.5 * np.cos(R * math.pi * 2.0 * 7.0)
    under = under * (1.0 - 0.10 * band * (1.0 - ray**4.0))[..., None]
    shade = mottle(x, y, z)[..., None]
    return top, top_color * shade, bottom, under * shade


def build_fins(soup):
    for side, sign in (("L", 1.0), ("R", -1.0)):
        top, top_color, bottom, under = fin_surface(sign)
        weights = fin_weights(side)
        soup.grid(top, top_color, weights, flip=sign > 0)
        soup.grid(bottom, under, weights, flip=sign < 0)


# ---------------------------------------------------------------------------
# Fluke, pelvic fins, thorns and nodes.


def blade(soup, root, span, sweep, chord, thickness, weights, color_top, color_under, mirror):
    """A swept fin blade from `root` out along x (both sides when mirrored)."""
    s = np.linspace(0.0, 1.0, 14)
    c = np.linspace(0.0, 1.0, 9)
    S, C = np.meshgrid(s, c, indexing="ij")
    lead = sweep * S**1.25
    width = chord * (1.0 - 0.80 * S**1.4)
    y = root[1] + lead + width * C
    x = root[0] + span * S
    z = root[2] + 0.12 * span * S
    profile = np.sin(np.clip(C, 0.0, 1.0) ** 0.6 * math.pi)
    thick = thickness * (1.0 - S) ** 0.9 * profile + 0.02
    rim = np.maximum(smoothstep(0.75, 1.0, C), smoothstep(0.85, 1.0, S))
    for sign in (1.0, -1.0) if mirror else (1.0,):
        top = np.stack([sign * x, y, z + thick], axis=-1)
        bottom = np.stack([sign * x, y, z - thick * 0.6], axis=-1)
        soup.grid(top, mix(np.broadcast_to(color_top, top.shape), RIM, 0.55 * rim), weights, flip=sign > 0)
        soup.grid(bottom, mix(np.broadcast_to(color_under, top.shape), RIM, 0.45 * rim), weights, flip=sign < 0)


def cone(soup, base, tip, radius, weights, color, tip_color, sides=7):
    base, tip = np.array(base, dtype=float), np.array(tip, dtype=float)
    axis = tip - base
    axis /= np.linalg.norm(axis)
    side = np.cross(axis, [1.0, 0.0, 0.0])
    if np.linalg.norm(side) < 1e-3:
        side = np.cross(axis, [0.0, 1.0, 0.0])
    side /= np.linalg.norm(side)
    other = np.cross(axis, side)
    rings = []
    colors = []
    for k, f in enumerate((0.0, 0.45, 0.8, 1.0)):
        # Curve the thorn back a little as it rises.
        center = base + (tip - base) * f + np.array([0.0, 1.0, 0.0]) * radius * 0.9 * f * f
        r = radius * (1.0 - f) ** 0.8 + 0.02
        ring = [center + r * (math.cos(a) * side + math.sin(a) * other)
                for a in np.linspace(0.0, 2.0 * math.pi, sides, endpoint=False)]
        rings.append(ring)
        colors.append([color * (1.0 - f) + tip_color * f] * sides)
    soup.grid(np.array(rings), np.array(colors), weights, wrap=True)


def dome(soup, center, normal, radius, weights, color):
    center, normal = np.array(center, dtype=float), np.array(normal, dtype=float)
    normal /= np.linalg.norm(normal)
    side = np.cross(normal, [0.0, 1.0, 0.0])
    side /= np.linalg.norm(side)
    other = np.cross(normal, side)
    rings, colors = [], []
    for f in (0.0, 0.5, 0.85, 1.0):
        lift = radius * 0.55 * math.sin(f * math.pi / 2.0) - radius * 0.25
        r = radius * math.cos(f * math.pi / 2.0) + 0.01
        rings.append([center + normal * lift + r * (math.cos(a) * side + math.sin(a) * other)
                      for a in np.linspace(0.0, 2.0 * math.pi, 8, endpoint=False)])
        colors.append([color * (0.55 + 0.45 * f)] * 8)
    soup.grid(np.array(rings), np.array(colors), weights, wrap=True)


def surface_point(co, t, at_t, theta_index):
    ring = int(np.argmin(np.abs(t - at_t)))
    return co[ring, theta_index % co.shape[1]]


def build_details(soup, co, t):
    around = co.shape[1]
    crown = around // 4
    # The fluke: two swept lobes on the tail end.
    tail_end = co[-1].mean(axis=0)
    blade(soup, (0.0, tail_end[1] - 9.0, tail_end[2]), 23.0, 13.0, 13.5, 1.5, body_weights,
          DORSAL * 1.1, BELLY * 0.8, mirror=True)
    # Pelvic fins under the hips.
    hip = surface_point(co, t, 0.66, int(around * 0.86))
    blade(soup, (abs(hip[0]) * 0.8, hip[1], hip[2] + 0.6), 13.0, 8.0, 8.0, 0.9, body_weights,
          FLANK, BELLY * 0.85, mirror=True)
    # A thorn at the lip of each dorsal shingle, smaller toward the tail.
    for k, edge in enumerate(DORSAL_PLATES[1:-1]):
        foot = surface_point(co, t, edge - 0.004, crown)
        size = 5.2 * (1.0 - 0.6 * k / len(DORSAL_PLATES))
        cone(soup, foot - np.array([0.0, size * 0.3, 0.6]), foot + np.array([0.0, size * 0.55, size]),
             size * 0.34, body_weights, DORSAL, THORN)
    # Two brow horns sweeping back from the skull shield.
    for sign in (1.0, -1.0):
        foot = surface_point(co, t, 0.11, crown - int(sign * around * 0.09))
        cone(soup, foot - np.array([0.0, 1.0, 1.0]), foot + np.array([sign * 3.0, 11.0, 5.5]), 1.9,
             body_weights, DORSAL, THORN)
    # Three eyes a side behind the jaw, and a row of pale nodes down each
    # flank: the cold accents, unlit.
    for sign in (1.0, -1.0):
        col = lambda frac: int(around * frac) if sign > 0 else int(around * (0.5 - frac)) % around
        for k, (at_t, frac, size) in enumerate(((0.062, 0.035, 1.25), (0.085, 0.05, 0.95), (0.105, 0.06, 0.7))):
            p = surface_point(co, t, at_t, col(frac))
            dome(soup, p, (sign, -0.3, 0.35), size, body_weights, NODE)
        for k in range(9):
            at_t = 0.36 + k * 0.058
            p = surface_point(co, t, at_t, col(0.012))
            dome(soup, p, (sign, 0.0, 0.1), 0.95 - 0.06 * k, body_weights, NODE * 0.9)


# ---------------------------------------------------------------------------


def to_mesh(soup):
    mesh = bpy.data.meshes.new("Leviathan_Hull")
    mesh.from_pydata(soup.co, [], soup.faces)
    mesh.update()
    obj = bpy.data.objects.new("Leviathan_Hull", mesh)
    bpy.context.scene.collection.objects.link(obj)
    attr = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    flat = np.array([c + (1.0,) for c in soup.color], dtype=np.float32).ravel()
    attr.data.foreach_set("color", flat)
    for name in ("Body", "Tail", "Fluke", "Fin_L", "FinTip_L", "Fin_R", "FinTip_R"):
        obj.vertex_groups.new(name=name)
    for index, weights in enumerate(soup.weights):
        for name, weight in weights.items():
            if weight > 1e-4:
                obj.vertex_groups[name].add([index], float(weight), "REPLACE")

    # Weld the doubled rings where a step has no height, drop the faces that
    # collapse, and keep every real step as a hard edge.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-3)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    limit = math.radians(38.0)
    for edge in bm.edges:
        if len(edge.link_faces) == 2:
            edge.smooth = edge.calc_face_angle(0.0) < limit
    for face in bm.faces:
        face.smooth = True
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate()
    mesh.color_attributes.active_color = mesh.color_attributes["Color"]
    mesh.color_attributes.render_color_index = 0

    material = bpy.data.materials.new("leviathan hide")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.46
    bsdf.inputs["Metallic"].default_value = 0.0
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Color"
    material.node_tree.links.new(color.outputs["Color"], bsdf.inputs["Base Color"])
    mesh.materials.append(material)
    return obj


def build_rig(obj):
    data = bpy.data.armatures.new("LeviathanRig")
    rig = bpy.data.objects.new("LeviathanRig", data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bones = {
        "Body": ((0, 0, 0), (0, 15, 0), None),
        "Tail": ((0, 24, 1), (0, 42, 2), "Body"),
        "Fluke": ((0, 42, 2), (0, 58, 3), "Tail"),
        "Fin_L": ((13, -24, 5), (38, -22, 9), "Body"),
        "FinTip_L": ((38, -22, 9), (66, -18, 5), "Fin_L"),
        "Fin_R": ((-13, -24, 5), (-38, -22, 9), "Body"),
        "FinTip_R": ((-38, -22, 9), (-66, -18, 5), "Fin_R"),
    }
    for name, (head, tail, parent) in bones.items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail = head, tail
        if parent:
            bone.parent = data.edit_bones[parent]
        # Local X lies fore and aft on the fins and across the tail, so a
        # turn about it flaps or sways.
        bone.align_roll(Vector((0, 0, 1)))
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.parent = rig
    modifier = obj.modifiers.new("Hover deform", "ARMATURE")
    modifier.object = rig

    # The hover loop: 48 frames at 24 a second. The fin tips trail the
    # roots and the fluke trails the tail, so a wave runs outward.
    action = bpy.data.actions.new("Animation")
    rig.animation_data_create()
    rig.animation_data.action = action
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, 49
    swings = {
        "Fin_L": (0.15, 0.0, 1.0), "Fin_R": (0.15, 0.0, -1.0),
        "FinTip_L": (0.22, -1.1, 1.0), "FinTip_R": (0.22, -1.1, -1.0),
        "Tail": (0.10, -0.6, 1.0), "Fluke": (0.16, -1.5, 1.0),
    }
    for frame in range(1, 50):
        phase = (frame - 1) / 48.0 * 2.0 * math.pi
        for name, (amplitude, lag, sign) in swings.items():
            bone = rig.pose.bones[name]
            bone.rotation_mode = "XYZ"
            bone.rotation_euler = (sign * amplitude * math.sin(phase + lag), 0.0, 0.0)
            bone.keyframe_insert("rotation_euler", frame=frame)
        body = rig.pose.bones["Body"]
        body.location = (0.0, 0.0, 0.0)
        body.keyframe_insert("location", frame=frame)
    scene.frame_set(1)
    return rig


def export(obj, rig):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(
        filepath=str(OUT),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_normals=True,
        export_tangents=False,
        export_texcoords=False,
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=False,
        export_animations=True,
        export_animation_mode="ACTIVE_ACTIONS",
        export_bake_animation=True,
        export_force_sampling=True,
        export_frame_range=True,
        export_anim_slide_to_zero=True,
        export_skins=True,
        export_morph=False,
    )
    triangles = len(obj.data.polygons)
    co = np.array([v.co[:] for v in obj.data.vertices])
    print(f"Exported {OUT}: {triangles} triangles, {OUT.stat().st_size} bytes, "
          f"bounds {co.min(0).round(1)} to {co.max(0).round(1)}")


def stage():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs[0].default_value = (0.25, 0.42, 0.62, 1.0)
    background.inputs[1].default_value = 1.6
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 6.0
    sun.rotation_euler = (math.radians(55), 0.0, math.radians(-60))
    scene.collection.objects.link(sun)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    return scene, camera


def aim(camera, place):
    camera.location = place
    camera.rotation_euler = (-camera.location).to_track_quat("-Z", "Y").to_euler()


def preview():
    """Review stills from below, the side and the isometric angle. Not a
    game frame: the look is judged in the viewer."""
    PREVIEW.mkdir(parents=True, exist_ok=True)
    scene, camera = stage()
    scene.render.resolution_x, scene.render.resolution_y = 1280, 800
    views = {
        "below": (30.0, -40.0, -150.0),
        "below_front": (20.0, -150.0, -70.0),
        "iso": (120.0, -120.0, 120.0),
        "side": (170.0, -20.0, 10.0),
        "top": (0.0, -10.0, 190.0),
    }
    for name, place in views.items():
        aim(camera, Vector(place))
        scene.render.filepath = str(PREVIEW / f"leviathan_{name}.png")
        bpy.ops.render.render(write_still=True)


def portrait():
    """The selected-fauna card's still: 480 by 300, transparent."""
    scene, camera = stage()
    scene.render.resolution_x, scene.render.resolution_y = 480, 300
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    camera.data.lens = 62.0
    aim(camera, Vector((150.0, -150.0, 60.0)))
    scene.render.filepath = str(PORTRAIT)
    bpy.ops.render.render(write_still=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    soup = Soup()
    co, t = build_body(soup)
    build_fins(soup)
    build_details(soup, co, t)
    obj = to_mesh(soup)
    rig = build_rig(obj)
    export(obj, rig)
    if PREVIEW:
        preview()
    elif PORTRAIT:
        portrait()


main()
