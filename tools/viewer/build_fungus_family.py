"""Build the Moss Hollow fungus family (raw, before restyle).

Run with Blender 5.2 or newer:
  blender -b --python tools/viewer/build_fungus_family.py

Writes target/art/thaw_fungus_{adult,juvenile,spent,colony}_raw.glb (not committed).
paint_surfaces.py with materials/fungus_paint.json sizes them to the shipped
heights (the scale chart), paints the gills, rims and throats from the lathe
charts and writes the viewer GLBs under the old TRELLIS names
(thaw_trellis_moss_*.glb), so the placements in iso_richness.rs are kept.

The forms follow the direction-1 follow target: grouped fungal trumpets with
wavy, fluted rims, a lit ochre cup that shades into its throat, ribbed gills, thick dark stalks
flaring into root buttresses, a porous seed bulb and small button caps at the
base. Smooth-shaded lathe surfaces replace the crumpled TRELLIS sheets. Every
part is a flat-colored named material; the restyle packs them into one atlas.
Coordinates are Blender Z-up in arbitrary units (the chart sets the size).
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "target" / "art"


def mat(name, rgb, roughness=0.75):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return {
        "cap": mat("fungus cap", (0.55, 0.24, 0.06), 0.7),
        "rim": mat("fungus rim", (0.70, 0.36, 0.10), 0.65),
        "gill": mat("fungus gill", (0.22, 0.08, 0.03), 0.8),
        "gill_soft": mat("fungus gill edge", (0.38, 0.15, 0.04), 0.75),
        "outer": mat("fungus cap underside", (0.30, 0.15, 0.05), 0.8),
        "stalk": mat("fungus stalk", (0.20, 0.12, 0.05), 0.85),
        "root": mat("fungus root", (0.09, 0.05, 0.03), 0.9),
        "pod": mat("fungus seed pod", (0.40, 0.14, 0.05), 0.7),
        "pore": mat("fungus pod pore", (0.05, 0.02, 0.01), 0.9),
        "nodule": mat("fungus nodule", (0.18, 0.22, 0.04), 0.6),
    }


class Part:
    """One bmesh with a material index per face; smooth shaded."""

    def __init__(self, materials, supported=False):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("SurfaceUV")
        self.shade = {}
        self.names = list(materials)
        self.mats = materials
        self.supported = supported
        self.section = 'basal_core'
        self.sections = {}
        self.attachments = {}
        self.supports = {}
        self.pivots = {}

    def route(self, name):
        self.section = name

    def face(self, verts, material):
        f = self.bm.faces.new(verts)
        f.material_index = self.names.index(material)
        f.smooth = True
        if self.supported:
            self.sections[f] = self.section
        return f

    def lathe(self, rings, sides, material_of, xform, shade=None):
        """rings: list of (radius_fn(theta), z). Faces between rings.

        shade(ring, theta) gives a per-vertex value multiplier, written to
        COLOR_0; the restyle multiplies its AO bake into it.
        """
        grid = []
        lengths = [0.0]
        for i, (radius, z) in enumerate(rings):
            row = []
            for s in range(sides):
                t = math.tau * s / sides
                r = radius(t)
                v = self.bm.verts.new(xform @ Vector((math.cos(t) * r, math.sin(t) * r, z)))
                if shade is not None:
                    self.shade[v] = shade(i, t)
                row.append(v)
            grid.append(row)
            if i:
                lengths.append(lengths[-1] + sum((a.co - b.co).length
                                                for a, b in zip(grid[-2], row)) / sides)
        span = max(lengths[-1], 1e-6)
        for i in range(len(grid) - 1):
            for s in range(sides):
                n = (s + 1) % sides
                face = self.face([grid[i][s], grid[i][n], grid[i + 1][n], grid[i + 1][s]], material_of(i, s))
                # One chart around this lathed surface, with one longitudinal
                # seam. Corner UVs retain the seam when vertices are welded.
                corners = ((s / sides, lengths[i] / span),
                           ((s + 1) / sides, lengths[i] / span),
                           ((s + 1) / sides, lengths[i + 1] / span),
                           (s / sides, lengths[i + 1] / span))
                for loop, uv in zip(face.loops, corners):
                    loop[self.uv].uv = uv
        return grid

    def trumpet(self, base, height, flare, lean, yaw, rng, sides=22, spent=False,
                stalk_frac=0.62, torn=0.0, depth=0.30):
        """A fluted trumpet: stalk, flaring cup with gills inside, wavy rim.

        `torn` cuts a few ragged notches into the rim; the cup's shading
        carries darker veins along the gill ribs and worn rim patches.
        """
        lobes = rng.choice((5, 6, 7))
        phase = rng.uniform(0, math.tau)
        droop = 0.35 if spent else 0.0
        notches = [(rng.uniform(0, math.tau), torn * rng.uniform(0.5, 1.0), rng.uniform(0.12, 0.3))
                   for _ in range(rng.randint(2, 4) if torn else 0)]
        wear = [(rng.uniform(0, math.tau), rng.uniform(0.2, 0.5)) for _ in range(5)]
        # Each cup carries its own tint, about +-4 L*, so a cluster is not
        # one flat color.
        # Drawn from the cup's position, not the shared generator, so adding
        # it leaves every other draw (and the cluster layout) unchanged.
        hv = math.sin(base.x * 12.9898 + base.y * 78.233 + base.z * 37.719) * 43758.5453
        tint = 0.9 + 0.2 * (hv - math.floor(hv))

        def notch(t):
            cut = 0.0
            for a, depth, width in notches:
                d = ((t - a + math.pi) % math.tau) - math.pi
                cut += depth * math.exp(-(d / width) ** 2)
            return 1.0 - min(cut, 0.6)

        def wave(t, amp):
            return ((1.0 + amp * math.sin(lobes * t + phase) + 0.4 * amp * math.sin(2 * lobes * t))
                    * notch(t) ** (amp * 10))

        def worn(t):
            dim = 0.0
            for a, w in wear:
                d = ((t - a + math.pi) % math.tau) - math.pi
                dim += 0.3 * math.exp(-(d / w) ** 2)
            return 1.0 - min(dim, 0.4)

        xform = (Matrix.Translation(base) @ Matrix.Rotation(yaw, 4, "Z")
                 @ Matrix.Rotation(lean, 4, "X"))
        stalk_r = flare * 0.16
        outer = []
        # Stalk up to the cup (the stalk material), then the cup's outside.
        for k in range(7):
            u = k / 6
            z = height * stalk_frac * u
            r = stalk_r * (1.25 - 0.3 * u)
            outer.append((lambda t, r=r: r, z))
        for k in range(1, 9):
            u = k / 8
            z = height * (stalk_frac + (1 - stalk_frac) * u ** 0.7) - droop * height * u * u
            r = stalk_r + (flare - stalk_r) * u ** 1.6
            outer.append((lambda t, r=r, u=u: r * wave(t, 0.10 * u), z))
        # Underside gills: radial ribs on the outside of the cup, with the
        # groove and the fall toward the stalk shaded per vertex, so the gill
        # read comes from shape and value, not painted stripes.
        ribs = lobes * 4

        def groove(t):
            return max(0.0, math.cos(ribs * t)) ** 6

        n_out = len(outer)
        for k in range(7, n_out):
            r_fn, z = outer[k]
            u = (k - 6) / (n_out - 7)
            outer[k] = (lambda t, r_fn=r_fn, u=u: r_fn(t) * (1.0 - 0.07 * u * groove(t)), z)

        def outer_shade(i, t):
            # A dark core: stalk and gill undersides stay deep brown, lifting
            # only toward the rim.
            if i < 7:
                return 0.55
            u = (i - 6) / (n_out - 7)
            return (0.18 + 0.6 * u ** 2) * (1.0 - 0.45 * groove(t)) * tint

        outside = self.lathe(outer, sides * 2, lambda i, s: "stalk" if i < 6 else "outer", xform, outer_shade)
        # Rim lip, then the cup interior falling back to the throat: one cap
        # material, graded from the lit rim to a deep throat, with shallow
        # ribs whose grooves carry the gills.
        top = height - droop * height
        inner = [
            (lambda t: flare * wave(t, 0.10), top),
            (lambda t: flare * 1.02 * wave(t, 0.11), top + height * 0.02),
            (lambda t: flare * 0.96 * wave(t, 0.10), top + height * 0.03),
        ]
        steps = 9
        for k in range(1, steps + 1):
            u = k / steps
            r = flare * 0.96 * (1 - u) ** 1.2 + stalk_r * 0.4 * u
            z = top + height * 0.03 - height * depth * u ** 1.4
            inner.append((lambda t, r=r, u=u: r * wave(t, 0.10 * (1 - u))
                          * (1.0 - 0.05 * (1 - u) * groove(t)), z))

        def vein(t):
            return max(0.0, math.cos(ribs * t * 0.5 + 0.7)) ** 24

        def inner_shade(i, t):
            if i < 3:
                return worn(t) * tint
            u = (i - 2) / steps
            return tint * ((1.0 - 0.75 * u ** 1.2) * (1.0 - 0.35 * groove(t) * (1 - 0.5 * u))
                    * (1.0 - 0.3 * vein(t) * (1 - u)) * (0.9 + 0.1 * worn(t)))

        self.lathe(inner, sides * 2, lambda i, s: "rim" if i < 2 else "cap", xform, inner_shade)
        return outside[0]

    def blob(self, center, radius, squash, material, rng, pores=False, segments=12):
        bm_tmp = bmesh.new()
        bmesh.ops.create_uvsphere(bm_tmp, u_segments=segments, v_segments=segments // 2 + 2,
                                  radius=radius)
        for v in bm_tmp.verts:
            v.co.z *= squash
            v.co *= 1.0 + rng.uniform(-0.05, 0.05)
        vmap = {v: self.bm.verts.new(v.co + center) for v in bm_tmp.verts}
        # The UV sphere's lower pole is an authored support point. Identify
        # it by its pole topology, rather than fitting a height cutoff.
        pole = [vmap[v] for v in bm_tmp.verts if len(v.link_edges) == segments and v.co.z < 0]
        for k, f in enumerate(bm_tmp.faces):
            m = material
            if pores and k % 7 == 3 and f.calc_center_median().z > 0.0:
                m = "pore"
            self.face([vmap[v] for v in f.verts], m)
        bm_tmp.free()
        return pole

    def root(self, base, direction, length, width):
        """A flared buttress: a tapering wedge from the stalk foot outward."""
        d = direction.normalized()
        side = Vector((-d.y, d.x, 0)) * width
        a = base + Vector((0, 0, length * 0.55))
        b = base + d * length + Vector((0, 0, -0.1))
        c = base - side * 0.5
        e = base + side * 0.5
        v = [self.bm.verts.new(p) for p in (a, b, c, e)]
        self.face([v[0], v[2], v[1]], "root")
        self.face([v[0], v[1], v[3]], "root")
        return v

    def finish(self, name):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        layer = self.bm.loops.layers.color.new("Color")
        for f in self.bm.faces:
            for loop in f.loops:
                v = self.shade.get(loop.vert, 1.0)
                loop[layer] = (v, v, v, 1.0)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        me.color_attributes.active_color = me.color_attributes["Color"]
        for n in self.names:
            me.materials.append(self.mats[n])
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def tube_path(part, points, radii, sides, material, shade=1.0, split_first=False):
    """A tapered tube along a polyline (trunks, side stalks, root tendrils)."""
    rings = []
    for k, (p, r) in enumerate(zip(points, radii)):
        a = points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]
        d = a.normalized()
        side = d.cross(Vector((0, 0, 1)))
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(d).normalized()
        ring = []
        for sct in range(sides):
            th = math.tau * sct / sides
            v = part.bm.verts.new(p + (side * math.cos(th) + up * math.sin(th)) * r)
            part.shade[v] = shade
            ring.append(v)
        rings.append(ring)
    for index, (a, b) in enumerate(zip(rings, rings[1:])):
        if split_first:
            part.route('basal_core' if index == 0 else 'stem_canopy')
        for sct in range(sides):
            n = (sct + 1) % sides
            part.face([a[sct], a[n], b[n], b[sct]], material)
    return rings


def bush(part, rng, height, cups, spent=False, pods=2, spread=1.0):
    """A fungal bush after the target frames: a tall, gnarled, buttressed
    trunk left visible, topped by a few (`cups`) large, deep funnel cups
    with dark throats, with root tendrils, seed pods and green nodules at
    its foot."""
    part.route('basal_core')
    base_support = part.blob(Vector((0, 0, -0.35)), 1.1 * spread, 0.28, "root", rng)
    if part.supported:
        part.supports['basal_core'] = base_support
    trunk = []
    lean = Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0))
    for k in range(8):
        u = k / 7
        wob = Vector((math.sin(u * 4.1 + height), math.cos(u * 3.3 + height), 0)) * 0.22 * spread
        trunk.append(Vector((0, 0, u * height * 0.62)) + lean * u * height * 0.25 + wob)
    radii = [spread * (0.7 - 0.38 * k / 7) * (1.18 if k in (2, 5) else 1.0) for k in range(8)]
    rings = tube_path(part, trunk, radii, 10, "stalk", 0.5, split_first=part.supported)
    if part.supported:
        part.attachments['basal_core'] = rings[1]
        part.attachments['stem_canopy'] = rings[1]
        part.pivots['basal_core'] = trunk[1].copy()
        part.socket_radius = radii[0] * 0.99
    for j in range(5):
        a = j * math.tau / 5 + rng.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        part.route(f'buttress_{j}')
        wedge = part.root(Vector((0, 0, 0)), d, 1.3 * spread + 0.2 * height, 0.55 * spread)
        if part.supported:
            # The wedge's authored top is its stem attachment, not a low-vertex band.
            top = wedge[0]
            part.attachments[f'buttress_{j}'] = [top]
            part.supports[f'buttress_{j}'] = wedge[1:]
            part.pivots[f'buttress_{j}'] = top.co.copy()
        pts = [d * spread * (0.5 + 0.5 * k) + Vector((0, 0, 0.25 - 0.08 * k)) for k in range(5)]
        pts = [p + Vector((-d.y, d.x, 0)) * math.sin(k * 1.3 + j) * 0.3 * spread for k, p in enumerate(pts)]
        part.route(f'tendril_{j}')
        tendril = tube_path(part, pts, [0.16 * spread * (1 - 0.15 * k) for k in range(5)], 5, "root", 0.45)
        if part.supported:
            part.attachments[f'tendril_{j}'] = tendril[0]
            part.supports[f'tendril_{j}'] = tendril[-1]
            part.pivots[f'tendril_{j}'] = pts[0].copy()
    part.route('stem_canopy')
    # A few big, deep funnels from the crown, fanned out and tilted.
    crown = trunk[-1]
    for c in range(cups):
        a = c * math.tau / cups + rng.uniform(-0.4, 0.4)
        out = Vector((math.cos(a), math.sin(a), 0))
        start = trunk[rng.choice((5, 6, 7))]
        tip = start + out * spread * rng.uniform(0.5, 0.9) + Vector((0, 0, rng.uniform(0.3, 0.9) * spread))
        tube_path(part, [start, (start + tip) / 2 + Vector((0, 0, 0.25 * spread)), tip],
                  [0.3 * spread, 0.24 * spread, 0.2 * spread], 7, "stalk", 0.5)
        size = height * rng.uniform(0.55, 0.72) * (1.1 if c == 0 else 1.0)
        part.trumpet(tip, size, size * rng.uniform(0.5, 0.6), rng.uniform(0.15, 0.4),
                     a + math.pi / 2, rng, sides=18, spent=spent, stalk_frac=0.12,
                     torn=rng.uniform(0.2, 0.4), depth=0.62)
    for k in range(pods):
        part.route(f'pod_{k}')
        a = rng.uniform(0, math.tau)
        c = Vector((math.cos(a), math.sin(a), 0)) * spread * rng.uniform(0.9, 1.3)
        support = part.blob(c + Vector((0, 0, 0.55 * spread)), 0.6 * spread, 1.05, "pod", rng, pores=True)
        if part.supported:
            part.supports[part.section] = support
    for k in range(10):
        part.route(f'nodule_{k}')
        a = rng.uniform(0, math.tau)
        c = Vector((math.cos(a), math.sin(a), 0)) * spread * rng.uniform(0.6, 1.6)
        support = part.blob(c + Vector((0, 0, rng.uniform(0.1, 0.9) * spread)), rng.uniform(0.16, 0.3) * spread,
                  1.0, "nodule", rng, segments=6)
        if part.supported:
            part.supports[part.section] = support
    for k in range(3):
        part.route(f'foot_cup_{k}')
        a = rng.uniform(0, math.tau)
        c = Vector((math.cos(a), math.sin(a), 0)) * spread * rng.uniform(1.4, 2.2)
        h = rng.uniform(0.5, 0.9) * spread
        support = part.trumpet(c, h, h * 0.45, rng.uniform(0.2, 0.5), a, rng, sides=6, spent=spent,
                     stalk_frac=0.3, torn=0.3, depth=0.5)
        if part.supported:
            part.supports[part.section] = support
    if not part.supported:
        # Two tight clumps of young trumpets at the foot, so the bush stands
        # in its own small growth instead of on bare ground. Drawn last, so
        # every placement above keeps its draws.
        for clump in range(2):
            ca = rng.uniform(0, math.tau)
            for k in range(3):
                a = ca + rng.uniform(-0.55, 0.55)
                c = Vector((math.cos(a), math.sin(a), 0)) * spread * rng.uniform(1.0, 2.0)
                h = rng.uniform(0.35, 0.8) * spread
                part.trumpet(c, h, h * rng.uniform(0.45, 0.6), rng.uniform(0.15, 0.5), a, rng,
                             sides=5, spent=spent, stalk_frac=0.35, torn=0.25, depth=0.5)


def cluster(part, rng, caps, spent=False, pods=2, buttons=5, spread=1.0, foot=2):
    """A group of trumpets around a shared root mound, tallest in the middle."""
    part.blob(Vector((0, 0, -0.3)), 1.1 * spread, 0.3, "root", rng)
    for k, (h, f) in enumerate(caps):
        a = k * 2.399963 + rng.uniform(-0.3, 0.3)
        r = 0.0 if k == 0 else spread * rng.uniform(1.0, 1.3)
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        lean = 0.05 if k == 0 else rng.uniform(0.35, 0.55)
        # Cap flare varies within the cluster so no two read the same size.
        flare = f * (1.0 if k == 0 else rng.uniform(0.7, 1.05))
        part.trumpet(base, h, flare, lean, a + math.pi / 2, rng, spent=spent)
        for j in range(3):
            d = Vector((math.cos(a + j * 2.1), math.sin(a + j * 2.1), 0))
            part.root(base, d, 0.9 + 0.3 * h, 0.35 + 0.05 * h)
        # A tight clump of small caps at each stalk's foot, as in the target.
        for j in range(foot):
            fa = a + rng.uniform(-1.4, 1.4) + math.pi * (j % 2)
            fr = rng.uniform(0.5, 1.1) + 0.1 * h
            c = base + Vector((math.cos(fa) * fr, math.sin(fa) * fr, 0))
            fh = rng.uniform(0.18, 0.32) * h
            part.trumpet(c, fh, fh * rng.uniform(0.45, 0.65), rng.uniform(0.2, 0.6), fa, rng,
                         sides=6, spent=spent)
    for k in range(pods):
        a = rng.uniform(0, math.tau)
        c = Vector((math.cos(a), math.sin(a), 0)) * spread * rng.uniform(1.3, 1.9)
        part.blob(c + Vector((0, 0, 0.45)), 0.55, 1.05, "pod", rng, pores=True)
    for k in range(buttons):
        a = rng.uniform(0, math.tau)
        c = Vector((math.cos(a), math.sin(a), 0)) * spread * rng.uniform(1.4, 2.4)
        h = rng.uniform(0.5, 0.9)
        part.trumpet(c, h, h * 0.55, rng.uniform(0.1, 0.4), a, rng, sides=12, spent=spent)
    for k in range(6):
        a = rng.uniform(0, math.tau)
        c = Vector((math.cos(a), math.sin(a), 0)) * spread * rng.uniform(0.6, 1.4)
        part.blob(c + Vector((0, 0, 0.25)), 0.16, 1.0, "nodule", rng, segments=6)


def export(name, supported=False):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"thaw_fungus_{name}_raw.glb"
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True,
                              export_apply=True, export_lights=False, export_cameras=False,
                              export_vertex_color="ACTIVE", export_extras=supported)
    print("wrote", path)


def placed(part, offset, build):
    """Build into `part`, then move the new geometry by `offset`."""
    before = set(part.bm.verts)
    build()
    for v in part.bm.verts:
        if v not in before:
            v.co += offset


DECORATIVE_RECIPES = {
    'adult': [(31, 7.0, 4, 2, 1.5, (0., 0., 0.)),
              (32, 5.0, 3, 1, 1.15, (7.5, -3., 0.)),
              (33, 4.2, 3, 1, 1.0, (-5.5, -5.5, 0.))],
    'juvenile': [(57, 3.2, 3, 1, 0.9, (0., 0., 0.))],
    'spent': [(83, 2.8, 3, 1, 0.9, (0., 0., 0.))],
}


def supported_main(argv):
    import argparse
    from fungus_supported_parts import finish

    parser = argparse.ArgumentParser(description='Author candidate attached decorative colony parts')
    parser.add_argument('--supported-parts', action='store_true', required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--only', default='adult,juvenile,spent')
    parser.add_argument('--budgeted-adult', action='store_true',
                        help='author a new lower-polygon adult topology; requires --only adult')
    args = parser.parse_args(argv)
    selected = set(args.only.split(','))
    if args.budgeted_adult and selected != {'adult'}:
        raise ValueError('budgeted adult requires --only adult; other forms retain their existing recipes')
    if not selected or not selected <= set(DECORATIVE_RECIPES):
        raise ValueError('supported parts apply only to decorative adult, juvenile and spent forms')
    if args.out.resolve().is_relative_to(ROOT / 'thaw-viewer' / 'assets'):
        raise ValueError('candidate authoring must not overwrite bundled assets')
    global OUT
    OUT = args.out
    for name, recipes in DECORATIVE_RECIPES.items():
        if name not in selected:
            continue
        materials = reset()
        for index, (seed, height, cups, pods, spread, offset) in enumerate(recipes):
            if args.budgeted_adult:
                from fungus_budgeted_adult import make_part
                part = make_part(materials, index)
            else:
                part = Part(materials, supported=True)
            bush(part, random.Random(seed), height, cups, spent=name == 'spent', pods=pods, spread=spread)
            finish(part, f'colony_bush_{index}', Vector(offset), pods)
        export(name, supported=True)


def default_main():
    # Adult: three bushes spaced apart, so ground and trunks show between them.
    p = Part(reset())
    bush(p, random.Random(31), 7.0, 4, pods=2, spread=1.5)
    placed(p, Vector((7.5, -3.0, 0)), lambda: bush(p, random.Random(32), 5.0, 3, pods=1, spread=1.15))
    placed(p, Vector((-5.5, -5.5, 0)), lambda: bush(p, random.Random(33), 4.2, 3, pods=1, spread=1.0))
    p.finish("fungus adult")
    export("adult")

    # Juvenile: a young bush with four cups.
    p = Part(reset())
    bush(p, random.Random(57), 3.2, 3, pods=1, spread=0.9)
    p.finish("fungus juvenile")
    export("juvenile")

    # Colony: the xenoflora node's gathering bush, compact so the Gather beam
    # and the scientist beside it stay clear (iso_geothermal_site.rs).
    p = Part(reset())
    bush(p, random.Random(19), 3.6, 3, pods=1, spread=0.9)
    p.finish("fungus colony")
    export("colony")

    # Spent: a sagging bush with torn, drooping cups.
    p = Part(reset())
    bush(p, random.Random(83), 2.8, 3, spent=True, pods=1, spread=0.9)
    p.finish("fungus spent")
    export("spent")


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    arguments = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if '--supported-parts' in arguments or '--budgeted-adult' in arguments:
        supported_main(arguments)
    else:
        default_main()
