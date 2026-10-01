"""Derive role-specific pressure suits from the editable S1 garment.

  blender -b thaw-viewer/assets/mesh/thaw_scientist_engineer_hero.blend \
      -t 4 --python tools/viewer/build_scientist_trio.py -- surveyor
  blender -b thaw-viewer/assets/mesh/thaw_scientist_engineer_hero.blend \
      -t 4 --python tools/viewer/build_scientist_trio.py -- biologist

The S1 source itself is generated from the pinned CC0 astronaut by
build_scientist_hero.py. This script retains its rig, garment, legs, and five
clips while replacing the engineer-specific service equipment.
"""

from pathlib import Path
import hashlib
import sys

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer/assets/mesh"
SOURCE = OUT / "thaw_scientist_engineer_hero.blend"
SOURCE_SHA256 = "901dedc31693c92424fc6a26b297c22cf702cb5b94f9ddbf861117e39559b46b"
if (Path(bpy.data.filepath).resolve() != SOURCE.resolve() or
        hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256):
    raise SystemExit("open the pinned S1 editable source before deriving roles")
ROLE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else None
if ROLE not in {"surveyor", "biologist"}:
    raise SystemExit("pass surveyor or biologist")
NUMBER = 0 if ROLE == "surveyor" else 2
P = f"S{NUMBER}"
ACCENT = (.70, .48, .035) if NUMBER == 0 else (.065, .47, .31)
PALE = (.51, .50, .36) if NUMBER == 0 else (.40, .52, .45)


def set_color(mat, color):
    mat.diffuse_color = (*color, 1)
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*color, 1)


def box(name, center, size, mat, bone="Chest", bevel=.006):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = f"{P} {name}"
    obj.scale = size
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if bevel:
        mod = obj.modifiers.new("field radius", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bind(obj, mat, bone)
    return obj


def cylinder(name, center, radius, depth, mat, bone="Chest", sides=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius,
                                        depth=depth, location=center)
    obj = bpy.context.object
    obj.name = f"{P} {name}"
    bind(obj, mat, bone)
    return obj


def bind(obj, mat, bone):
    donor = bpy.data.objects["SpaceSuit_Body"]
    rig = bpy.data.objects["CharacterArmature"]
    obj.data.materials.append(mat)
    inverse = donor.matrix_world.inverted()
    for vertex in obj.data.vertices:
        vertex.co = inverse @ vertex.co
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    obj.parent = donor.parent
    obj.matrix_world = donor.matrix_world.copy()
    modifier = obj.modifiers.new("rigid role equipment", "ARMATURE")
    modifier.object = rig


def replace_palette():
    for mat in bpy.data.materials:
        if mat.name in {"S1 rose waxed canvas", "S1 helmet stripe and boots"}:
            set_color(mat, ACCENT)
        elif mat.name in {"S1 warm ceramic pressure shell", "S1 helmet and boot ceramic"}:
            set_color(mat, PALE)
        if mat.name.startswith("S1 "):
            mat.name = mat.name.replace("S1 ", f"{P} ", 1)
    # S1 uses the same vertex color attribute for its jacket and trousers.
    # Repaint the existing corner colors so no rose survives in the new roles.
    rose = Vector((.52, .047, .17))
    warm = Vector((.46, .48, .39))
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        layer = obj.data.color_attributes.get("SuitColor")
        if layer is None:
            continue
        for datum in layer.data:
            c = Vector(datum.color[:3])
            rose_weight = max(0., min(1., (c.x - c.y) / (rose.x - rose.y)))
            pale_weight = max(0., min(1., (c.x - .115) / (warm.x - .115)))
            # The original paint blends dark fabric, ceramic and rose at
            # material scale; keep its shading while shifting hue by role.
            if rose_weight > .20 and c.x > c.z * 1.15:
                target = c.lerp(Vector(ACCENT), rose_weight)
            elif pale_weight > .35 and c.x > .20:
                target = c.lerp(Vector(PALE), pale_weight * .5)
            else:
                target = c
            datum.color = (*target, 1)
    for obj in bpy.data.objects:
        if obj.name.startswith("S1 "):
            obj.name = obj.name.replace("S1 ", f"{P} ", 1)


def replace_equipment():
    for obj in list(bpy.data.objects):
        if obj.name.startswith((f"{P} hard life-support", f"{P} rear access",
                                f"{P} top instrument", f"{P} pack left",
                                f"{P} pack right", f"{P} repair probe")):
            bpy.data.objects.remove(obj, do_unlink=True)
    accent = bpy.data.materials[f"{P} rose waxed canvas"]
    ceramic = bpy.data.materials[f"{P} warm ceramic pressure shell"]
    alloy = bpy.data.materials[f"{P} weathered alloy"]
    graphite = bpy.data.materials[f"{P} charcoal joint fabric"]
    if NUMBER == 0:
        # Surveyor: shallow field telemetry rack and a single offset optic.
        # The small scanner sits on the forearm, so it cannot float beside
        # the hand when the work clip rotates the wrist.
        box("survey telemetry pack", (0, .235, 1.26), (.31, .13, .32), graphite)
        box("telemetry face", (0, .308, 1.27), (.25, .025, .24), accent)
        box("instrument rail", (0, .215, 1.45), (.33, .14, .06), alloy)
        box("optic shoulder socket", (-.33, .03, 1.50),
            (.10, .11, .15), graphite)
        box("optic upright", (-.33, .03, 1.64),
            (.075, .08, .19), ceramic)
        box("optic head", (-.33, -.02, 1.75),
            (.18, .15, .095), accent)
        box("optic glass", (-.33, -.105, 1.75),
            (.125, .015, .055), graphite)
        box("forearm scanner clamp", (-.58, -.09, 1.43),
            (.17, .15, .085), alloy, "LowerArm.R")
        box("forearm scanner screen", (-.58, -.174, 1.43),
            (.125, .018, .05), accent, "LowerArm.R")
    else:
        # Biologist: paired sealed specimen vessels flank the upper back,
        # making a split silhouette against S0's single raised optic.
        box("specimen rack", (0, .225, 1.26), (.36, .13, .34), graphite)
        box("specimen rack rear panel", (0, .305, 1.27),
            (.29, .025, .25), accent)
        for side in (-1, 1):
            x = side * (.39 if side > 0 else .245)
            radius = .083 if side > 0 else .068
            cylinder(f"specimen vessel {side:+d}", (x, .19, 1.36),
                     radius, .40, ceramic)
            cylinder(f"vessel collar {side:+d}", (x, .19, 1.58),
                     radius + .01, .055, accent)
            box(f"vessel lower cage {side:+d}", (x, .19, 1.14),
                (.17, .16, .09), alloy)
        box("specimen rack top", (0, .25, 1.51), (.39, .15, .055), alloy)
        box("front sample satchel", (.17, -.143, 1.08),
            (.17, .085, .16), graphite)
        box("sample satchel latch", (.17, -.20, 1.12),
            (.09, .018, .05), accent)
        box("bio forearm casing", (-.58, -.09, 1.43),
            (.17, .15, .11), accent, "LowerArm.R")
        box("bio sample intake", (-.58, -.18, 1.43),
            (.12, .025, .055), graphite, "LowerArm.R")


replace_palette()
replace_equipment()
out_blend = OUT / f"thaw_scientist_{ROLE}_hero.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
bpy.ops.object.select_all(action="DESELECT")
rig = bpy.data.objects["CharacterArmature"]
rig.select_set(True)
for obj in bpy.data.objects:
    if obj.type == "MESH" and (obj.name.startswith("SpaceSuit_") or
                               obj.name.startswith(f"{P} ")):
        obj.select_set(True)
bpy.context.view_layer.objects.active = rig
out_glb = OUT / f"thaw_scientist_{ROLE}.glb"
bpy.ops.export_scene.gltf(filepath=str(out_glb), export_format="GLB",
                          use_selection=True, export_animations=True,
                          export_materials="EXPORT")
print("Exported", out_glb, out_glb.stat().st_size)
