"""Build the modular outpost kit as one station family (raw, before restyle).

Run with Blender 5.2 or newer:
  blender -b --python tools/viewer/build_station_kit.py

The raw GLB goes to target/art/thaw_station_kit_raw.glb (not committed).
Use `-- --layout spacious --output /path/to/candidate.glb` for the optional
open-court blockout. It is not a drop-in replacement: installed ground, actor
positions, service contacts and eye clearance must migrate together.
The optional spacious-ice, spacious-geothermal and spacious-living layouts
spread the work areas in different compositions. --rear-service-pads puts
their pads under the benches and adds exterior approach locators; actual
installed ground and the viewer's joint work stance still require validation.
`tools/viewer/restyle_family.py` then applies the family palette, scale chart
and AO, and writes the viewer GLB (see tools/viewer/families/*.json).

This is the bright outpost of the earlier authored station (Quonset huts, a
teal hab dome, solar wings) rebuilt as a few large, simple modules so each one
reads at the 900 px game camera (the direction-1 target frames drop
the old solar wing). Coordinates are Blender Z-up in viewer units
(the station spawns at scale 1). The current layout follows the footprints in
iso_station_site.rs. The
spacious blockout keeps the habitat scale and separates the outbuildings,
leaving a southwest service court with four distinct waist-height work bays.
Every part is flat-colored. `tools/viewer/paint_surfaces.py` with
`tools/viewer/materials/station_paint.json` then paints the shipped GLB: wear,
grime, snow and occlusion baked to one atlas (see MATERIALS.md). Detail that
must read at the game cameras is geometry here: ribs, stringers, window and
door frames, tank bands, flanges and the snow drifts.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--layout", choices=("current", "spacious", "spacious-ice",
                    "spacious-geothermal", "spacious-living"), default="current")
parser.add_argument("--output", type=Path)
parser.add_argument("--rear-service-pads", action="store_true",
                    help="place spacious pads under the benches and mark exterior work approaches")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
if args.rear_service_pads and args.layout == "current":
    parser.error("--rear-service-pads requires a spacious layout")
OUT = args.output or ROOT / "target" / "art" / (
    "thaw_station_kit_raw.glb" if args.layout == "current"
    else f"thaw_station_kit_{args.layout.replace('-', '_')}_raw.glb"
)
SPACIOUS = args.layout != "current"
WEST_HUT = (-85.0, 55.0, 0.0) if SPACIOUS else (-49.0, 37.0, 0.0)
EAST_HUT = (90.0, 75.0, 0.0) if SPACIOUS else (60.0, 50.0, 0.0)
PLANT = (75.0, -65.0) if SPACIOUS else (25.0, -40.0)
TANKS = ((65.0, 12.0), (78.0, 25.0)) if SPACIOUS else ((40.0, 12.0), (50.0, 21.0))
MAST = (-25.0, 90.0) if SPACIOUS else (-20.0, 40.0)
# Viewer x,z positions; Blender uses x,-z. These are independent crew bays,
# not simulated positions or accepted runtime targets.
SERVICE_BAYS = ((-46.0, 40.0), (-72.0, 22.0), (-45.0, 70.0), (-12.0, 58.0))

# Optional compositions keep the same module dimensions and contact hardware.
# Spread work around the habitat instead of repeating one foreground cluster.
# Hut, utility, tank and mast coordinates use Blender's x,y convention above;
# service bays use viewer x,z, just as the original spacious blockout does.
if args.layout == "spacious-ice":
    SERVICE_BAYS = ((-70.0, 40.0), (-25.0, 55.0), (25.0, 55.0), (70.0, 40.0))
elif args.layout == "spacious-geothermal":
    WEST_HUT, EAST_HUT = (-80.0, 65.0, 0.0), (55.0, 90.0, 0.0)
    PLANT = (-85.0, -25.0)
    TANKS = ((25.0, 15.0), (39.0, 28.0))
    MAST = (-20.0, 105.0)
    SERVICE_BAYS = ((-35.0, 40.0), (10.0, 70.0), (65.0, 40.0), (85.0, -5.0))
elif args.layout == "spacious-living":
    WEST_HUT, EAST_HUT = (-95.0, 45.0, 0.0), (90.0, 75.0, 0.0)
    PLANT = (100.0, 35.0)
    TANKS = ((-85.0, -60.0), (-70.0, -70.0))
    MAST = (0.0, 110.0)
    SERVICE_BAYS = ((-55.0, 35.0), (-55.0, -20.0), (55.0, 35.0), (55.0, -20.0))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, rgb, roughness=0.7, metallic=0.0, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


# Bright, few and distinct: shell, accent, hab, steel, glass, glow.
SHELL = mat("hut shell ivory", (0.78, 0.77, 0.72), 0.62)
RIB = mat("hut rib pale steel", (0.55, 0.58, 0.60), 0.5, 0.3)
ACCENT = mat("safety orange", (0.86, 0.36, 0.08), 0.55)
HAB = mat("hab dome teal", (0.12, 0.50, 0.52), 0.45, 0.1)
STEEL = mat("deck dark steel", (0.17, 0.19, 0.21), 0.8, 0.25)
TRIM = mat("trim steel", (0.10, 0.11, 0.12), 0.4, 0.9)
TUBE = mat("tube pale grey", (0.58, 0.62, 0.64), 0.55, 0.2)
RUST = mat("stack oxide red", (0.55, 0.20, 0.10), 0.7, 0.1)
AMBER = mat("tank amber", (0.85, 0.58, 0.16), 0.55, 0.15)
# The restyle keeps this one out of the atlas as `station_windows`, so the
# viewer can brighten the windows on Process.
GLOW = mat("window glow", (1.0, 0.66, 0.30), 0.4, 0.0, 4.0)
DOOR = mat("door charcoal", (0.10, 0.11, 0.12), 0.7)
SEAM_SNOW = mat("dome seam snow", (0.93, 0.95, 0.96), 0.85)
PANEL_SEAM = mat("panel seam", (0.30, 0.27, 0.24), 0.8)
ROOF_SNOW = mat("roof snow", (0.80, 0.82, 0.85), 0.65)
ROOF = mat("roof deck ivory", (0.74, 0.73, 0.69), 0.7)
DOME_FRAME = mat("dome frame pale steel", (0.55, 0.62, 0.60), 0.5, 0.3)
BAND = mat("tank band brass", (0.60, 0.42, 0.14), 0.4, 0.8)
SOOT = mat("stack soot", (0.05, 0.045, 0.04), 0.9)
# The reflector keeps clean enamel: wall grime on it read as smears.
DISH = mat("dish enamel white", (0.80, 0.80, 0.77), 0.45)

parts = []
MODULE = "habitat"


def add(obj, material, bevel=0.0, segments=1):
    if SPACIOUS:
        obj.name = f"{MODULE}_{obj.name}"
    obj.data.materials.clear()
    obj.data.materials.append(material)
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = segments
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
    for p in obj.data.polygons:
        p.use_smooth = False
    parts.append(obj)
    return obj


def box(center, size, material, bevel=0.5, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center, rotation=(0, 0, rot_z))
    o = bpy.context.active_object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return add(o, material, bevel)


def obox(matrix, offset, size, material, bevel=0.15):
    """A box in a local frame: `matrix` places the frame, `offset` the box."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.matrix_world = matrix @ Matrix.Translation(offset)
    return add(o, material, bevel)


def frame_at(point, normal):
    """A wall frame: local x across the wall, y out of it, z up it."""
    y = Vector(normal).normalized()
    x = y.cross(Vector((0, 0, 1)))
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    z = x.cross(y)
    m = Matrix.Identity(4)
    for i, axis in enumerate((x, y, z)):
        for k in range(3):
            m[k][i] = axis[k]
    m.translation = Vector(point)
    return m


def window(point, normal, width, height, mullions=1):
    """A lit window: a dark steel frame round the glow, mullion bars across
    it, a sill and a hood that catch snow. Returns its parts."""
    m = frame_at(point, normal)
    made = [obox(m, (0, 0.0, 0), (width + 1.2, 0.7, height + 1.2), TRIM, 0.18),
            obox(m, (0, 0.14, 0), (width, 0.7, height), GLOW, 0.0)]
    for k in range(mullions):
        x = (k + 1) / (mullions + 1) * width - width / 2
        made.append(obox(m, (x, 0.5, 0), (0.24, 0.22, height), TRIM, 0.0))
    # Both stay within a unit of the wall: the first-person clearance boxes
    # in ego.rs (STATION_SOLIDS) allow that much and a test holds them to it.
    made.append(obox(m, (0, 0.4, -height / 2 - 0.75), (width + 1.9, 1.0, 0.34), SHELL, 0.1))
    made.append(obox(m, (0, 0.42, height / 2 + 0.78), (width + 1.7, 1.1, 0.3), RIB, 0.1))
    return made


def doorway(point, normal, width, height):
    """A door leaf in a steel frame with a threshold, a kick plate, a center
    seam and a small lit port. `point` is the middle of the threshold."""
    m = frame_at(point, normal)
    return [
        obox(m, (0, 0.0, height / 2 + 0.2), (width + 1.4, 0.8, height + 1.0), TRIM, 0.2),
        obox(m, (0, 0.2, height / 2), (width, 0.8, height), DOOR, 0.12),
        obox(m, (0, 0.64, height / 2), (0.16, 0.1, height - 0.6), PANEL_SEAM, 0.0),
        obox(m, (0, 0.64, 1.1), (width - 0.5, 0.12, 1.6), RIB, 0.05),
        obox(m, (width * 0.22, 0.62, height * 0.68), (1.1, 0.14, 1.1), GLOW, 0.0),
        obox(m, (0, 0.9, 0.12), (width + 2.2, 2.2, 0.35), STEEL, 0.1),
    ]


def cylinder(center, radius, depth, material, verts=16, bevel=0.4, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=center, rotation=rot)
    return add(bpy.context.active_object, material, bevel)


def ring(center, r_out, r_in, depth, material, verts=24, axis="Z", arc=(0.0, math.tau), bevel=0.12):
    """A hoop: an annular band round `axis` through `center`, with no inner
    wall and no disc faces buried in whatever it wraps."""
    bm = bmesh.new()
    closed = abs(arc[1] - arc[0] - math.tau) < 1e-6
    steps = verts if closed else max(2, round(verts * (arc[1] - arc[0]) / math.tau))
    rows = []
    for i in range(steps if closed else steps + 1):
        a = arc[0] + (arc[1] - arc[0]) * i / steps
        row = []
        for r, t in ((r_in, -depth / 2), (r_out, -depth / 2), (r_out, depth / 2), (r_in, depth / 2)):
            u, v = math.cos(a) * r, math.sin(a) * r
            row.append(bm.verts.new((u, v, t) if axis == "Z" else (t, u, v)))
        rows.append(row)
    for i in range(steps):
        a, b = rows[i], rows[(i + 1) % len(rows)]
        for k in range(3):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("ring")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("ring", me)
    scene.collection.objects.link(o)
    o.location = center
    add(o, material, bevel)
    for p in me.polygons:
        p.use_smooth = False
    return o


def tube(a, b, radius, material, verts=12, bevel=0.3):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.to_track_quat("Z", "Y").to_euler()
    return cylinder((a + b) / 2, radius, d.length, material, verts, bevel, rot)


def half_shell(name, length, radius, segments, material, thickness=0.0):
    """Quonset shell along X: an extruded semicircle with end caps."""
    bm = bmesh.new()
    rings = []
    for x in (-length / 2, length / 2):
        ring = []
        for i in range(segments + 1):
            a = math.pi * i / segments
            ring.append(bm.verts.new((x, math.cos(a) * radius, math.sin(a) * radius)))
        rings.append(ring)
    for i in range(segments):
        bm.faces.new((rings[0][i], rings[0][i + 1], rings[1][i + 1], rings[1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[1])
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return add(o, material)


def drift_edge(t, seed):
    """A smooth, irregular edge profile in -1..1 along t (any range)."""
    return (0.55 * math.sin(t * 0.61 + seed * 1.3) + 0.3 * math.sin(t * 1.37 + seed * 2.9)
            + 0.15 * math.sin(t * 3.1 + seed * 0.7))


def snow_blanket(name, length, radius, lift, seed):
    """A drift of snow lying along the crown of a Quonset shell.

    It covers a fifth to two fifths of the arc. Its lower edge wanders
    smoothly along the hut and ends in a low rounded lip that buries the
    ribs under it.
    """
    cols, half = 48, 7
    bm = bmesh.new()
    rows = []
    for c in range(cols + 1):
        u = c / cols
        x = -length / 2 - 0.5 + (length + 1.0) * u
        reach = [math.radians(19.5 + 6 * drift_edge(c * 0.32, seed + side * 3.1)) for side in (0, 1)]
        ends = 1.0 - abs(u * 2 - 1) ** 10
        row = []
        for k in range(2 * half + 1):
            t = k / half - 1.0
            a = math.pi / 2 + t * reach[0 if t < 0 else 1]
            body = (1.0 - abs(t) ** 2.4) * ends
            bump = 1.0 + 0.12 * math.sin(c * 0.45 + k * 0.7 + seed) * math.sin(c * 0.21 + seed)
            # A rounded lip: the drift is already thicker than the ribs
            # stand proud just inside its edge, so they do not show
            # through it as a row of tabs.
            lip = 0.62 * (1.0 - abs(t) ** 10) * ends
            r = radius + 0.04 + lip + lift * body * bump
            row.append(bm.verts.new((x, math.cos(a) * r, math.sin(a) * r)))
        rows.append(row)
    for c in range(cols):
        for k in range(2 * half):
            bm.faces.new((rows[c][k], rows[c][k + 1], rows[c + 1][k + 1], rows[c + 1][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    add(o, ROOF_SNOW)
    for p in me.polygons:
        p.use_smooth = True
    return o


def quonset(center, length, radius, yaw, door_end=1):
    """Hut: plinth, smooth shell, ribs, stringers, end walls, a framed door,
    framed flank windows, a flue and a drift along the crown."""
    cx, cy, cz = center
    m = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(yaw, 4, "Z")
    made = []
    made.append(box((0, 0, 1.0), (length + 4, radius * 2 + 4, 2.0), STEEL, 0.6))
    made.append(box((0, 0, 2.25), (length + 1.6, radius * 2 + 1.6, 0.5), RIB, 0.15))
    shell = half_shell("hut shell", length, radius, 20, SHELL)
    shell.location = (0, 0, 2.0)
    for p in shell.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    made.append(shell)
    ribs = 8
    for i in range(ribs):
        x = -length / 2 + 1.2 + i * (length - 2.4) / (ribs - 1)
        rib = ring((x, 0, 2.0), radius + 0.5, radius - 0.3, 0.8, RIB, 56, "X",
                   (math.radians(-4), math.radians(184)))
        made.append(rib)
    # Lengthwise stringers: the seam lines between the shell's sheets.
    for deg in (22, 48, 132, 158):
        a = math.radians(deg)
        s = box((0, math.cos(a) * (radius + 0.08), 2.0 + math.sin(a) * (radius + 0.08)),
                (length - 0.6, 0.3, 0.3), PANEL_SEAM, 0.0)
        s.rotation_euler = (a - math.pi / 2, 0, 0)
        made.append(s)
    blanket = snow_blanket("hut roof snow", length, radius, 1.2, int(abs(cx) * 7 + abs(cy)))
    blanket.location = (0, 0, 2.0)
    made.append(blanket)
    # End walls, set in by a little so the first and last rib outline them.
    for end in (-1, 1):
        wall = half_shell("hut end", 1.2, radius - 0.4, 20, ACCENT)
        wall.location = (end * (length / 2 + 0.2), 0, 2.0)
        made.append(wall)
        for y in (-radius * 0.5, radius * 0.5):  # end wall panel seams
            made.append(box((end * (length / 2 + 0.82), y, 2.0 + radius * 0.4),
                            (0.12, 0.25, radius * 0.8), PANEL_SEAM, 0.0))
    made += doorway((door_end * (length / 2 + 0.8), 0, 2.0), (door_end, 0, 0), 6.0, 8.2)
    made += window((door_end * (length / 2 + 0.85), 0, 2.0 + 10.1), (door_end, 0, 0), 3.6, 1.3, 0)
    made += window((-door_end * (length / 2 + 0.85), 0, 2.0 + 6.0), (-door_end, 0, 0), 5.0, 2.6, 1)
    # A strip of lit windows along the camera-facing flank, set into the
    # curve of the shell like dormers.
    for i in range(3):
        x = -length / 2 + 6.6 + i * (length - 13.2) / 2
        a = math.radians(40)
        made += window((x, -math.cos(a) * (radius + 0.1), 2.0 + math.sin(a) * (radius + 0.1)),
                       (0, -math.cos(a), math.sin(a)), 4.0, 2.4, 1)
    # A stove flue through the far side of the roof.
    fx = -door_end * (length / 2 - 6.0)
    a = math.radians(118)
    fy, fz = math.cos(a) * radius, 2.0 + math.sin(a) * radius
    made.append(cylinder((fx, fy, fz + 1.6), 0.7, 4.4, TRIM, 10, 0.1))
    made.append(cylinder((fx, fy, fz + 4.0), 1.1, 0.5, RUST, 10, 0.1))
    made.append(cylinder((fx, fy, fz - 0.2), 1.2, 0.5, RIB, 10, 0.1))
    # Locations set on data-built objects reach matrix_world on this update.
    bpy.context.view_layer.update()
    for o in made:
        o.matrix_world = m @ o.matrix_world
    return made


def dome(center, radius, drum, squash, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=radius,
                                         location=(0, 0, 0))
    o = bpy.context.active_object
    bm = bmesh.new()
    bm.from_mesh(o.data)
    cut = [v for v in bm.verts if v.co.z < -1e-4]
    bmesh.ops.delete(bm, geom=cut, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.scale = (1, 1, squash)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = (center[0], center[1], center[2] + drum)
    return add(o, material)


# --- Hab: the teal dome on a drum with a ring of lit windows.
# The layout keeps clear ground where recorded scientists stand and walk.
# agents.rs::apron_position shows station actors at fixed offsets from the
# camp center (Blender (-18,-18), (-45,-8), (-18,18), (18,18)), and they walk
# in along the public routes. So the hab stays inside radius 20, its door
# faces the camera-side apron, and the outbuildings sit in the sectors
# between those points and routes. tools/viewer/station_clearance.py checks
# a built kit against every art fixture.
HX, HY = 0.0, 0.0
HAB_R = 17.5
DOOR_ANGLE = math.radians(225)
cylinder((HX, HY, 1.0), 20.0, 2.0, STEEL, 8, 0.6)          # octagonal pad
cylinder((HX, HY, 2.0 + 4.5), HAB_R, 9.0, SHELL, 24, 0.5)    # drum
ring((HX, HY, 2.0 + 0.5), HAB_R + 0.5, HAB_R - 0.3, 1.0, RIB, 24)     # drum skirt
for i in range(12):  # drum panel seams
    a = math.tau * i / 12 + 0.46
    box((HX + math.cos(a) * (HAB_R + 0.05), HY + math.sin(a) * (HAB_R + 0.05), 2.0 + 4.3),
        (0.3, 0.35, 8.2), PANEL_SEAM, 0.0, rot_z=a)
ring((HX, HY, 2.0 + 9.3), HAB_R + 0.7, HAB_R - 0.6, 1.2, ACCENT, 24)    # drum band
for i in range(10):
    a = math.tau * i / 10 + 0.2
    if abs(math.remainder(a - DOOR_ANGLE, math.tau)) < 0.35:
        continue
    window((HX + math.cos(a) * (HAB_R - 0.1), HY + math.sin(a) * (HAB_R - 0.1), 6.4),
           (math.cos(a), math.sin(a), 0), 3.4, 2.4, 1)
hab_dome = dome((HX, HY, 2.0), HAB_R - 0.5, 9.5, 1.15, HAB)
DOME_TOP = 2.0 + 9.5 + (HAB_R - 0.5) * 1.15


def seam_snow(dome_obj, rng_seed=11):
    """Soft snow caught along the dome's panel seams.

    Thin strips ride just above chosen meridian edges from the crown down to
    a varying ring, tapering as they fall, plus short runs along the top two
    rings. Deterministic, so rebuilds are identical.
    """
    import random

    rng = random.Random(rng_seed)
    me = dome_obj.data
    mw = dome_obj.matrix_world
    top = max((mw @ v.co).z for v in me.vertices)
    base = min((mw @ v.co).z for v in me.vertices)
    normals = {}
    for poly in me.polygons:
        for key in poly.edge_keys:
            normals.setdefault(key, []).append(mw.to_3x3() @ poly.normal)
    reach = {}
    bm = bmesh.new()
    for key, ns in normals.items():
        a, b = (mw @ me.vertices[i].co for i in key)
        if a.z < b.z:
            a, b = b, a
        n = sum(ns, Vector()).normalized()
        azimuth = math.atan2((a + b).y / 2 - HY, (a + b).x / 2 - HX)
        sector = round(azimuth / (math.tau / 18)) % 18
        vertical = abs(a.z - b.z) > 0.5
        if vertical:
            if sector not in reach:
                reach[sector] = rng.uniform(0.25, 0.85) if sector % 2 == 0 else rng.uniform(0.0, 0.4)
            # Fraction of the dome height, measured down from the crown.
            if (top - b.z) / (top - base) > reach[sector]:
                continue
        elif (top - a.z) / (top - base) > 0.3 or rng.random() < 0.6:
            continue
        depth = (top - a.z) / (top - base)
        # Broken, uneven runs read as drifted snow rather than a drawn frame.
        if vertical and depth > 0.2 and rng.random() < 0.25:
            continue
        side = (b - a).cross(n).normalized()
        fall = lambda p: 1.0 - 0.75 * (top - p.z) / (top - base)
        width = 0.6 * rng.uniform(0.6, 1.3)
        wa, wb = width * fall(a), width * fall(b) * rng.uniform(0.5, 0.9)
        lift = n * 0.12
        quad = [a + lift - side * wa, a + lift + side * wa, b + lift + side * wb, b + lift - side * wb]
        bm.faces.new([bm.verts.new(p) for p in quad])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        centre = f.calc_center_median()
        if f.normal.dot(centre - Vector((HX, HY, base))) < 0:
            f.normal_flip()
    strip = bpy.data.meshes.new("dome seam snow")
    bm.to_mesh(strip)
    bm.free()
    obj = bpy.data.objects.new("dome seam snow", strip)
    scene.collection.objects.link(obj)
    return add(obj, SEAM_SNOW)


bpy.context.view_layer.update()
def dome_snow(radius, squash, base_z, seed=5, meridians=12, phase=0.26):
    """A drift over the dome crown: about a quarter of the roof in plan,
    with a wandering edge that runs further down the frame's meridians, and
    a thickness that falls to nothing at the edge."""
    sectors, rings = 72, 8
    bm = bmesh.new()
    grid = []
    for r in range(rings + 1):
        row = []
        t = r / rings  # 0 at the edge, 1 at the crown
        for sct in range(sectors):
            th = math.tau * sct / sectors
            finger = max(0.0, math.cos(meridians * (th - phase))) ** 5
            edge = math.radians(64 + 5 * drift_edge(sct * 0.3, seed) - 9 * finger
                                * (0.5 + 0.5 * math.sin(sct * 0.9 + seed)))
            phi = edge + (math.pi / 2 - edge) * t
            rr = radius + 0.1 + 0.95 * (1.0 - (1.0 - t) ** 2.2)
            row.append(bm.verts.new((HX + math.cos(th) * math.cos(phi) * rr,
                                     HY + math.sin(th) * math.cos(phi) * rr,
                                     base_z + math.sin(phi) * rr * squash)))
        grid.append(row)
    for r in range(rings):
        for sct in range(sectors):
            n = (sct + 1) % sectors
            bm.faces.new((grid[r][sct], grid[r][n], grid[r + 1][n], grid[r + 1][sct]))
    bm.faces.new(grid[rings])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    me = bpy.data.meshes.new("dome snow")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("dome snow", me)
    scene.collection.objects.link(o)
    add(o, ROOF_SNOW)
    for p in me.polygons:
        p.use_smooth = True
    return o


# The dome's top-face snow comes from the restyle's snow mask now; the
# painted seam strips read as a white wedge pattern (checkpoint 6).


def dome_frame(radius, squash, base_z, meridians=12, rings=(0.38, 0.7)):
    """Dark structural ribs over the dome: meridians from the drum to the
    crown ring and two latitude rings, so the largest surface in the kit
    carries detail at the scale of the rover's rails and treads."""
    def point(theta, phi):
        return Vector((HX + math.cos(theta) * math.cos(phi) * radius,
                       HY + math.sin(theta) * math.cos(phi) * radius,
                       base_z + math.sin(phi) * radius * squash))

    for m in range(meridians):
        theta = math.tau * m / meridians + 0.26
        steps = 5
        pts = [point(theta, (math.pi / 2) * 0.86 * k / steps) for k in range(steps + 1)]
        for a, b in zip(pts, pts[1:]):
            tube(a, b, 0.36, DOME_FRAME, 4, 0.0)
    for f in rings:
        phi = (math.pi / 2) * f
        n = 24
        pts = [point(math.tau * k / n, phi) for k in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            tube(a, b, 0.32, DOME_FRAME, 4, 0.0)
    # A roof hatch and a vent cowl on the camera side break the silhouette.
    hatch = point(math.radians(225), math.radians(52))
    box((hatch.x, hatch.y, hatch.z + 0.4), (4.0, 3.0, 1.2), TRIM, 0.2, rot_z=math.radians(45))
    vent = point(math.radians(300), math.radians(40))
    cylinder((vent.x, vent.y, vent.z + 1.4), 1.4, 3.2, TRIM, 10, 0.2)
    cylinder((vent.x, vent.y, vent.z + 3.2), 1.9, 0.6, TUBE, 10, 0.1)


dome_frame(HAB_R - 0.5 + 0.25, 1.15, 2.0 + 9.5)
dome_snow(HAB_R - 0.5, 1.15, 2.0 + 9.5)
cylinder((HX, HY, DOME_TOP), 4.0, 2.4, TUBE, 12, 0.4)  # crown ring
cylinder((HX, HY, DOME_TOP + 1.8), 2.4, 1.6, GLOW, 12, 0.3)  # beacon
# The airlock door sits in the drum, facing the camera-side apron where
# scientists deposit and process; a shallow canopy, no protruding porch.
porch = Vector((math.cos(DOOR_ANGLE), math.sin(DOOR_ANGLE), 0))
pc = Vector((HX, HY, 0)) + porch * HAB_R
doorway((pc.x, pc.y, 2.0), porch, 5.4, 7.2)
# The canopy stays as shallow as it was: scientists stand on the apron five
# units out (tools/viewer/station_clearance.py).
cp = pc + porch * 1.2
box((cp.x, cp.y, 10.3), (1.6, 8.0, 0.6), RIB, 0.2, rot_z=DOOR_ANGLE)
for side in (-1, 1):  # canopy brackets
    bp = cp + Vector((-porch.y, porch.x, 0)) * side * 3.6
    tube((bp.x, bp.y, 10.0), (bp.x - porch.x * 0.9, bp.y - porch.y * 0.9, 8.8), 0.18, TRIM, 6, 0.0)
dp = pc + porch * 0.8

# --- Quonset huts in the open sectors: one behind-left of the hab (between
# the Cinder Gap road and the Moss Hollow road), one behind-right.
MODULE = "west_hut"
quonset(WEST_HUT, 30.0, 11.5, 0.0, door_end=1)
MODULE = "east_hut"
quonset(EAST_HUT, 30.0, 12.0, 0.0, door_end=-1)

# --- Thermal plant in front-right, clear of the Rime Shelf road.
MODULE = "utilities"
PX, PY = PLANT
box((PX, PY - 1.0, 1.0), (28.0, 24.0, 2.0), STEEL, 0.6)
box((PX, PY, 2.0 + 7.0), (24.0, 20.0, 14.0), ACCENT, 0.9)
box((PX, PY, 2.0 + 14.6), (25.4, 21.4, 1.2), ROOF, 0.4)
for i in range(3):
    window((PX - 8.0 + i * 8.0, PY - 10.0, 8.6), (0, -1, 0), 4.4, 2.2, 1)
doorway((PX - 12.0, PY - 3.0, 2.0), (-1, 0, 0), 5.0, 7.6)
window((PX - 12.0, PY + 5.0, 9.0), (-1, 0, 0), 3.6, 2.2, 1)
box((PX, PY, 2.0 + 0.6), (24.8, 20.8, 1.2), STEEL, 0.2)          # plinth course
box((PX + 5.0, PY - 3.0, 2.0 + 16.0), (6.0, 5.0, 2.0), TUBE, 0.3)  # roof unit
box((PX + 5.0, PY - 5.7, 2.0 + 16.0), (4.6, 0.3, 1.2), DOOR, 0.0)  # its louvre
cylinder((PX + 9.0, PY + 3.0, 2.0 + 16.2), 1.3, 2.4, TRIM, 10, 0.15)
cylinder((PX + 9.0, PY + 3.0, 2.0 + 17.6), 1.8, 0.4, TUBE, 10, 0.1)
# Panel seams: thin strips break the plant's large camera-facing walls
# into painted plates, so the block does not read as a bare primitive.
for x in (PX - 8.0, PX, PX + 8.0):
    box((x, PY - 10.1, 2.0 + 7.0), (0.35, 0.3, 13.2), PANEL_SEAM, 0.0)
for y in (PY - 6.0, PY, PY + 6.0):
    box((PX - 11.9, y, 2.0 + 7.0), (0.3, 0.35, 13.2), PANEL_SEAM, 0.0)
for z in (2.0 + 4.0, 2.0 + 11.0):
    box((PX, PY - 10.1, z), (23.6, 0.3, 0.3), PANEL_SEAM, 0.0)
    box((PX - 11.9, PY, z), (0.3, 19.6, 0.3), PANEL_SEAM, 0.0)
SX, SY = PX - 8.0, PY + 4.0  # condenser stack
cylinder((SX, SY, 2.0 + 21.0), 4.2, 42.0, RUST, 14, 0.5)
ring((SX, SY, 2.0 + 38.0), 5.2, 4.0, 2.0, SHELL, 14)
ring((SX, SY, 2.0 + 30.0), 5.0, 4.0, 1.4, SHELL, 14)
ring((SX, SY, 2.0 + 17.0), 4.7, 4.0, 0.9, RIB, 14)       # roof flashing
cylinder((SX, SY, 2.0 + 41.6), 4.5, 1.0, SOOT, 14, 0.2)      # sooted lip
cylinder((SX, SY, 2.0 + 42.05), 3.4, 0.2, SOOT, 14, 0.0)     # dark bore
tube((SX - 4.5, SY - 1.2, 2.0 + 15.2), (SX - 4.5, SY - 1.2, 2.0 + 37.0), 0.3, TRIM, 6, 0.0)
tube((SX - 4.2, SY - 2.4, 2.0 + 15.2), (SX - 4.2, SY - 2.4, 2.0 + 37.0), 0.3, TRIM, 6, 0.0)
EX, EY = PX + 6.0, PY + 9.0  # exhaust pipe
cylinder((EX, EY, 2.0 + 10.0), 3.0, 20.0, TUBE, 12, 0.4)
ring((EX, EY, 2.0 + 19.4), 3.5, 2.8, 1.0, RIB, 12)
ring((EX, EY, 2.0 + 15.0), 3.3, 2.8, 0.6, RIB, 12)
cylinder((EX, EY, 2.0 + 20.05), 2.4, 0.2, SOOT, 12, 0.0)

# --- Brass tanks to the right of the hab, between the apron and the road.
MODULE = "storage"
for i, (x, y) in enumerate(TANKS):
    cylinder((x, y, 1.0), 6.8, 2.0, STEEL, 12, 0.4)
    # Smooth-shaded brass so the key paints a specular streak down the side.
    body = cylinder((x, y, 2.0 + 7.0), 5.8, 14.0, AMBER, 24, 0.6)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=8, radius=5.8,
                                         location=(x, y, 16.0))
    cap = bpy.context.active_object
    cap.scale = (1, 1, 0.5)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    add(cap, AMBER)
    for part in (body, cap):
        for poly in part.data.polygons:
            poly.use_smooth = True
    for z in (3.2, 8.0, 12.8, 15.6):  # raised hoops
        ring((x, y, z), 6.05, 5.6, 0.7, BAND, 24)
    cylinder((x, y, 19.1), 1.5, 0.9, TRIM, 10, 0.15)     # fill hatch
    cylinder((x, y, 19.7), 1.0, 0.5, BAND, 10, 0.1)
    # A feed pipe down the camera side, with a valve wheel.
    px_, py_ = x - 4.4, y - 4.4
    tube((px_, py_, 2.0), (px_, py_, 14.5), 0.42, TUBE, 8, 0.0)
    tube((px_, py_, 14.5), (x - 3.0, y - 3.0, 16.6), 0.42, TUBE, 8, 0.0)
    cylinder((px_ - 0.5, py_ - 0.5, 7.0), 1.0, 0.3, RUST, 10, 0.05,
             (math.pi / 2, 0, math.radians(-45)))

# --- Comms mast with a dish behind the hab, off the walked ring round it.
MODULE = "communications"
MX, MY = MAST
cylinder((MX, MY, 1.0), 3.5, 2.0, STEEL, 8, 0.3)
cylinder((MX, MY, 2.0 + 20.5), 0.9, 41.0, TUBE, 8, 0.2)
cylinder((MX, MY, 2.0 + 1.0), 1.5, 2.0, RIB, 8, 0.2)         # base sleeve
for k in range(3):                                            # guy struts
    a = math.tau * k / 3 + 0.5
    tube((MX + math.cos(a) * 3.0, MY + math.sin(a) * 3.0, 2.0), (MX, MY, 2.0 + 9.0), 0.22, TRIM, 6, 0.0)
# The reflector crowns the mast: a shallow faceted paraboloid that opens to
# the sky with a slight lean to the sun side, so the game cameras look down
# into its lit bowl. It rides above the height a standing scientist covers
# on screen, so a scientist at the crystal node beside the mast stays in
# view at the follow and seat cameras. A rim hoop, eight back ribs and a
# hub give the back its form; the beacon lamp tops the feed horn. It stays
# inside the mast's first-person clearance box (ego.rs STATION_SOLIDS: 7
# units either side of the mast in x, 9 toward the camera and 5 away in y),
# which a viewer test checks against the model.
DISH_R, DISH_DEPTH = 4.0, 1.2
dish_axis = Vector((-0.30, -0.12, 0.95)).normalized()
MAST_TOP = Vector((MX, MY, 2.0 + 41.0))
dish_at = MAST_TOP + dish_axis * (DISH_DEPTH + 1.6)
dm = Matrix.Translation(dish_at) @ dish_axis.to_track_quat("Z", "Y").to_matrix().to_4x4()


def dish_z(r):
    return DISH_DEPTH * (r / DISH_R) ** 2 - DISH_DEPTH


bm = bmesh.new()
segs, rows = 16, 4
apex = bm.verts.new((0, 0, dish_z(0)))
loops = []
for r_i in range(1, rows + 1):
    r = DISH_R * r_i / rows
    loops.append([bm.verts.new((math.cos(math.tau * k / segs) * r, math.sin(math.tau * k / segs) * r,
                                dish_z(r))) for k in range(segs)])
for k in range(segs):
    n = (k + 1) % segs
    bm.faces.new((apex, loops[0][k], loops[0][n]))
    for r_i in range(rows - 1):
        bm.faces.new((loops[r_i][k], loops[r_i + 1][k], loops[r_i + 1][n], loops[r_i][n]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:
    if f.normal.z < 0:
        f.normal_flip()
me = bpy.data.meshes.new("dish reflector")
bm.to_mesh(me)
bm.free()
dish = bpy.data.objects.new("dish reflector", me)
scene.collection.objects.link(dish)
dish.matrix_world = dm
add(dish, DISH)
shell_mod = dish.modifiers.new("shell", "SOLIDIFY")
shell_mod.thickness = 0.35
shell_mod.offset = -1.0
rim_hoop = ring((0, 0, 0), DISH_R + 0.28, DISH_R - 0.12, 0.55, RIB, 16)
rim_hoop.matrix_world = dm @ Matrix.Translation((0, 0, -0.1))
for k in range(8):                                            # back ribs
    a = math.tau * k / 8 + math.tau / 32
    pts = [dm @ Vector((math.cos(a) * r, math.sin(a) * r, dish_z(r) - 0.4))
           for r in (1.0, DISH_R * 0.55, DISH_R - 0.1)]
    for p0, p1 in zip(pts, pts[1:]):
        tube(p0, p1, 0.2, RIB, 4, 0.0)
hub = cylinder(dm @ Vector((0, 0, -DISH_DEPTH - 0.6)), 1.2, 1.0, TRIM, 10, 0.15)
hub.rotation_euler = dm.to_euler()
tube(MAST_TOP - Vector((0, 0, 0.6)), dm @ Vector((0, 0, -DISH_DEPTH - 0.9)), 0.6, TRIM, 6, 0.0)
ring(MAST_TOP - Vector((0, 0, 0.8)), 1.4, 0.8, 1.4, TRIM, 8)    # mast clamp
ring((MX, MY, 2.0 + 20.0), 1.25, 0.8, 0.7, RIB, 8)             # mast joint
# Feed horn on three struts, in the dish's own frame.
bpy.context.view_layer.update()
feed = dm @ Vector((0, 0, 2.0))
for k in range(3):
    a = math.tau * k / 3 + 0.4
    rim = dm @ Vector((math.cos(a) * (DISH_R - 0.3), math.sin(a) * (DISH_R - 0.3), -0.1))
    tube(rim, feed, 0.14, TRIM, 5, 0.0)
horn = cylinder(feed, 0.6, 1.0, TRIM, 8, 0.1)
horn.rotation_euler = dm.to_euler()
lamp_parts = (
    cylinder(dm @ Vector((0, 0, 2.6)), 1.05, 0.3, TRIM, 8, 0.05),      # lamp collar
    cylinder(dm @ Vector((0, 0, 3.3)), 0.95, 1.1, GLOW, 8, 0.1),       # beacon
    cylinder(dm @ Vector((0, 0, 4.0)), 1.0, 0.3, TRIM, 8, 0.05),       # lamp cap
)
for part in lamp_parts:
    part.rotation_euler = dm.to_euler()

if SPACIOUS:
    # A low working apron leaves the view across the court open. Physical
    # service hardware faces the scientist, away from the habitat wall.
    for slot, (x, z) in enumerate(SERVICE_BAYS):
        MODULE = f"service_bay_{slot}"
        y = -z
        pad_y = y - 5.0 if args.rear_service_pads else y
        box((x, pad_y, 0.35), (16.0, 16.0, 0.7), STEEL, 0.25)
        box((x, y - 5.0, 5.0), (11.0, 5.0, 9.0), SHELL, 0.5)
        box((x, y - 5.0, 9.8), (12.0, 6.0, 0.7), TRIM, 0.25)
        for port_x in (-2.8, 2.8):
            box((x + port_x, y - 2.4, 7.5), (2.0, 0.6, 2.0), ACCENT, 0.2)
            box((x + port_x, y - 2.0, 7.5), (1.2, 0.25, 1.2), DOOR, 0.1)
        box((x, y - 5.0, 11.0), (4.0, 1.0, 2.0), HAB, 0.25)
        anchor = bpy.data.objects.new(f"fx_service_contact_{slot}", None)
        anchor.location = (x, y - 2.0, 7.5)
        scene.collection.objects.link(anchor)
        if args.rear_service_pads:
            # The locator sits five units in front of the original bay
            # center, two units outside the relocated pad's front edge.
            # A consumer must measure its actual contact gap and ground height;
            # the locator's height does not provide a standing datum.
            approach = bpy.data.objects.new(f"fx_service_approach_{slot}", None)
            approach.location = (x, y + 5.0, 0.0)
            scene.collection.objects.link(approach)

# The warm airlock work light: iso_station_life.rs dims warm lights near the
# camp with the public power flag. Same color, power and range as before.
lamp = bpy.data.lights.new("warm airlock work light", "POINT")
lamp.color = (1.0, 0.75, 0.52)
lamp.energy = 20000.0
lamp.use_custom_distance = True
lamp.cutoff_distance = 58.0
lamp_obj = bpy.data.objects.new("warm airlock work light", lamp)
scene.collection.objects.link(lamp_obj)
lamp_obj.location = (pc.x + porch.x * 4.0, pc.y + porch.y * 4.0, 18.0)

# Named anchors for replay-driven effects (steam, deposit arcs). They are
# empties, so they cost nothing to draw; the restyle pass keeps fx_* nodes.
for name, at in (
    ("fx_stack_top", (SX, SY, 2.0 + 42.0)),
    ("fx_exhaust_plant", (EX, EY, 2.0 + 20.0)),
    ("fx_exhaust_hab", (HX, HY, DOME_TOP + 1.2)),
    ("fx_door", (dp.x + porch.x * 0.8, dp.y + porch.y * 0.8, 3.0)),
):
    anchor = bpy.data.objects.new(name, None)
    anchor.empty_display_size = 2.0
    anchor.location = at
    scene.collection.objects.link(anchor)

# Apply modifiers and export flat-colored raw geometry.
bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.convert(target="MESH")
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.context.view_layer.update()
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True,
                          export_apply=True, export_lights=True, export_cameras=False)
print("wrote", OUT)
