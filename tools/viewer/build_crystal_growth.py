"""Build rooted mineral crystal growth (raw, before restyle).

Run with Blender 5.2 or newer:
  blender -b --python tools/viewer/build_crystal_growth.py

Writes two raw GLBs to target/art/ (not committed); restyle_family.py applies
the crystal family palette, scale chart and AO:

- thaw_crystal_growth_raw.glb: the cryo resource site. It replaces
  thaw_cryo_outcrop.glb and keeps its contract with iso_resource_site.rs: the
  same local frame (spawned at SITE_SCALE 0.78, yawed along the route) and an
  open, lit mineral seam at SEAM_LOCAL (1.2, 5.7), where Gather lands.
- thaw_crystal_cluster_raw.glb: one free-standing cluster for crystal-field
  dressing (iso_dressing.rs places the shared authored scene).

Crystals are hexagonal prisms with pyramidal tips, splayed out of a faceted
slate root mass so they read as grown from the ground, not placed on it. The
large spires stand on the far side of the seam so they frame the scientist
instead of hiding them. Coordinates are Blender Z-up in GLB units: glTF
(x, z) = Blender (x, -y), so the seam is at Blender (1.2, -5.7).
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "target" / "art"
SEAM = Vector((1.2, -5.7, 0.0))


def mat(name, rgb, roughness=0.6, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return {
        "root": mat("slate root", (0.16, 0.17, 0.19), 0.92),
        "root_light": mat("frosted slate", (0.34, 0.36, 0.39), 0.88),
        "body": mat("crystal body", (0.20, 0.46, 0.58), 0.3),
        "face": mat("crystal fracture face", (0.46, 0.74, 0.84), 0.25),
        "tip": mat("crystal tip", (0.80, 0.93, 0.97), 0.3),
        "seam": mat("mineral seam", (0.95, 0.62, 0.22), 0.5, 2.5),
    }


class Builder:
    """Collects faces into one bmesh with a material index per face."""

    def __init__(self, materials, close_view=False):
        self.bm = bmesh.new()
        self.names = list(materials)
        self.mats = materials
        self.close_view = close_view
        self.uv_layer = self.bm.loops.layers.uv.new("CrystalUV") if close_view else None

    def face(self, verts, material, uv=None):
        f = self.bm.faces.new([self.bm.verts.new(v) for v in verts])
        f.material_index = self.names.index(material)
        if self.uv_layer is not None:
            for loop, point in zip(f.loops, uv or [(0.0, 0.0)] * len(verts)):
                loop[self.uv_layer].uv = point
        return f

    def crystal(self, base, axis, height, radius, rng, sides=6):
        """A hexagonal prism with a pyramidal tip, sunk a little into the root."""
        axis = axis.normalized()
        rot = axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
        spin = Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z")
        m = Matrix.Translation(base - axis * radius * 0.8) @ rot @ spin
        radii = [radius * rng.uniform(0.82, 1.12) for _ in range(sides)]
        # Short termination facets retain the grown prism silhouette while
        # avoiding the long pale pyramids of the old dressing source.
        shoulder = height * rng.uniform(*(0.82, 0.9) if self.close_view else (0.68, 0.8))
        taper = rng.uniform(0.8, 0.95)
        tip = Vector((rng.uniform(-0.15, 0.15) * radius, rng.uniform(-0.15, 0.15) * radius, height))
        ring0, ring1 = [], []
        for i in range(sides):
            a = math.tau * i / sides
            d = Vector((math.cos(a), math.sin(a), 0))
            ring0.append(m @ (d * radii[i]))
            ring1.append(m @ (d * radii[i] * taper + Vector((0, 0, shoulder))))
        apex = m @ tip
        # Each prism has a continuous body chart in physical asset units.
        # The wrap seam is between the last and first face. Termination
        # triangles keep their real face area; roots are projected by the
        # static baker, which packs all charts at equal texel density.
        widths = [(ring0[(i + 1) % sides] - ring0[i]).length for i in range(sides)]
        offsets = [0.0]
        for width in widths:
            offsets.append(offsets[-1] + width)
        for i in range(sides):
            j = (i + 1) % sides
            # Alternate body and brighter fracture faces for a faceted read.
            u0, u1 = offsets[i], offsets[i + 1]
            self.face([ring0[i], ring0[j], ring1[j], ring1[i]],
                      "face" if i % 3 == 0 else "body",
                      [(u0, 0.0), (u1, 0.0), (u1, shoulder), (u0, shoulder)])
            tip_height = (apex - (ring1[i] + ring1[j]) * 0.5).length
            self.face([ring1[i], ring1[j], apex], "tip",
                      [(u0, shoulder), (u1, shoulder), ((u0 + u1) * 0.5, shoulder + tip_height)])
        self.face(list(reversed(ring0)), "body")

    def rock(self, center, size, rng, material="root", segments=7, rings=3):
        """A faceted, flattened boulder: a jittered low-poly dome."""
        rows = []
        for r in range(rings + 1):
            t = r / rings
            z = math.sin(t * math.pi / 2) * size.z
            rad = math.cos(t * math.pi / 2)
            if r == rings:
                rows.append([center + Vector((0, 0, size.z * rng.uniform(0.9, 1.05)))])
                break
            row = []
            for s in range(segments):
                a = math.tau * s / segments + r * 0.4
                j = rng.uniform(0.85, 1.12)
                row.append(center + Vector((math.cos(a) * size.x * rad * j,
                                            math.sin(a) * size.y * rad * j, z - size.z * 0.15)))
            rows.append(row)
        for r in range(rings):
            lo, hi = rows[r], rows[r + 1]
            for s in range(segments):
                t = (s + 1) % segments
                mat_name = "root_light" if r == rings - 1 else material
                if len(hi) == 1:
                    self.face([lo[s], lo[t], hi[0]], mat_name)
                else:
                    self.face([lo[s], lo[t], hi[t], hi[s]], mat_name)
        self.face(list(reversed(rows[0])), material)

    def cluster(self, center, count, height, radius, rng, lean=0.35, spread=None):
        """Crystals splayed out of one root: tallest near the middle."""
        spread = spread if spread is not None else radius * 1.6
        self.rock(center + Vector((0, 0, -0.2)),
                  Vector((spread * 1.25, spread * 1.05, radius * 1.4)), rng)
        for k in range(count):
            a = rng.uniform(0, math.tau)
            r = spread * math.sqrt(rng.uniform(0.0, 1.0)) * (0.2 if k == 0 else 1.0)
            off = Vector((math.cos(a) * r, math.sin(a) * r, 0))
            out = off.normalized() if r > 1e-3 else Vector((1, 0, 0))
            tilt = lean * (r / spread) + rng.uniform(0.0, 0.12)
            axis = Vector((0, 0, 1)) + out * math.tan(tilt)
            h = height * (1.0 if k == 0 else rng.uniform(0.35, 0.8) * (1 - 0.4 * r / spread))
            self.crystal(center + off + Vector((0, 0, radius * 0.4)), axis, h,
                         radius * (1.0 if k == 0 else rng.uniform(0.45, 0.8)), rng)

    def finish(self, name):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for n in self.names:
            me.materials.append(self.mats[n])
        for p in me.polygons:
            p.use_smooth = False
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        return o


def export(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True,
                              export_apply=True, export_lights=False, export_cameras=False)
    print("wrote", path)


def build_resource_site(output):
    # --- The resource site: spires behind the seam, low growth to the sides.
    rng = random.Random(7031)
    b = Builder(reset())
    # Main spire cluster on the far side of the seam, then two flanking groups.
    b.cluster(Vector((-1.5, 7.0, 0)), 7, 22.0, 3.4, rng, lean=0.4, spread=7.5)
    b.cluster(Vector((-12.0, -1.0, 0)), 5, 13.0, 2.6, rng, lean=0.5, spread=5.0)
    b.cluster(Vector((13.0, 1.5, 0)), 5, 15.0, 2.7, rng, lean=0.5, spread=5.0)
    b.cluster(Vector((10.5, -12.0, 0)), 3, 12.0, 2.2, rng, lean=0.6, spread=3.2)
    b.cluster(Vector((-9.5, -12.5, 0)), 3, 10.0, 2.0, rng, lean=0.6, spread=3.0)
    # Loose root boulders tie the groups into one outcrop.
    for c, s in (((3.0, 0.0), (6.0, 5.0, 2.4)), ((-6.0, 4.0), (5.0, 4.0, 2.0)),
                 ((6.5, 7.5), (5.5, 4.5, 2.6)), ((-4.0, -7.0), (3.0, 2.5, 1.2))):
        b.rock(Vector((c[0], c[1], -0.3)), Vector(s), rng)
    # The mineral seam: an open, glowing fissure plate where Gather lands.
    seam_pts = [SEAM + Vector((math.cos(a) * 3.2, math.sin(a) * 1.7, 0.35))
                for a in [math.tau * i / 8 for i in range(8)]]
    b.face(seam_pts, "seam")
    for i in range(8):
        j = (i + 1) % 8
        lip_i = SEAM + (seam_pts[i] - SEAM) * 1.45 + Vector((0, 0, -0.25))
        lip_j = SEAM + (seam_pts[j] - SEAM) * 1.45 + Vector((0, 0, -0.25))
        b.face([lip_i, lip_j, seam_pts[j] + Vector((0, 0, 0.35)), seam_pts[i] + Vector((0, 0, 0.35))],
               "root_light")
    b.crystal(SEAM + Vector((-1.2, 0.4, 0)), Vector((-0.3, 0.2, 1)), 5.0, 0.9, rng)
    b.crystal(SEAM + Vector((1.4, -0.2, 0)), Vector((0.35, -0.1, 1)), 4.0, 0.8, rng)
    b.finish("crystal growth")
    export(output / "thaw_crystal_growth_raw.glb")


def build_dressing_cluster(output):
    # --- One free-standing cluster for crystal-field dressing.
    rng = random.Random(4417)
    b = Builder(reset(), close_view=True)
    b.cluster(Vector((0, 0, 0)), 8, 16.0, 3.0, rng, lean=0.45, spread=6.5)
    b.cluster(Vector((8.5, -4.0, 0)), 3, 12.0, 2.0, rng, lean=0.6, spread=3.0)
    b.finish("crystal cluster")
    export(output / "thaw_crystal_cluster_raw.glb")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=("all", "site", "cluster"), default="all",
                        help="Build the resource site, dressing cluster, or both raw sources")
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.part in ("all", "site"):
        build_resource_site(args.output)
    if args.part in ("all", "cluster"):
        build_dressing_cluster(args.output)


if __name__ == "__main__":
    main()
