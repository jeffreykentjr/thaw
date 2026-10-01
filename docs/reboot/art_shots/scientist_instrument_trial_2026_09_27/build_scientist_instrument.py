"""Prototype a two-hand survey corer on the accepted S0 pressure suit.

Run from the repository root with Blender 5.2.1:

    blender -b thaw-viewer/assets/mesh/thaw_scientist_surveyor_hero.blend \
        -t 4 --python \
        docs/reboot/art_shots/scientist_instrument_trial_2026_09_27/build_scientist_instrument.py

The output stays in .art-local until the native play and seat views pass.
"""

import hashlib
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector


ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / "thaw-viewer/assets/mesh/thaw_scientist_surveyor_hero.blend"
SOURCE_SHA256 = "dbc53a51eda02aab5231ae608058adc34c36a0178ca05660570522ca739152fb"
OUT = ROOT / ".art-local/scientist_instrument_v1"
OUT.mkdir(parents=True, exist_ok=True)
if Path(bpy.data.filepath).resolve() != SOURCE.resolve():
    raise SystemExit("open the pinned S0 editable source")
if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256:
    raise SystemExit("S0 editable source changed")

RIG = bpy.data.objects["CharacterArmature"]
DONOR = bpy.data.objects["SpaceSuit_Body"]
ACTION = bpy.data.actions["CharacterArmature|Interact"]


def material(name, color, metal=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Metallic"].default_value = metal
    node.inputs["Roughness"].default_value = .68
    return mat


lemon = material("S0 corer enamel", (.70, .48, .035), .12)
graphite = material("S0 corer rubber", (.035, .051, .054))
alloy = material("S0 corer alloy", (.27, .35, .35), .52)
ice = material("S0 corer ceramic bit", (.55, .71, .70), .15)
porcelain = material("S0 corer light status panel", (.67, .70, .59), .06)


def bind(obj, mat, bone="Chest"):
    obj.data.materials.append(mat)
    inverse = DONOR.matrix_world.inverted()
    for vertex in obj.data.vertices:
        vertex.co = inverse @ vertex.co
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    obj.parent = DONOR.parent
    obj.matrix_world = DONOR.matrix_world.copy()
    modifier = obj.modifiers.new("rigid corer equipment", "ARMATURE")
    modifier.object = RIG


def box(name, center, size, mat, bevel=.008):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = "S0 corer " + name
    obj.scale = size
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if bevel:
        mod = obj.modifiers.new("field radius", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bind(obj, mat)


def rod(name, start, end, radius, mat, sides=10):
    start, end = Vector(start), Vector(end)
    direction = end - start
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sides, radius=radius, depth=direction.length,
        location=(start + end) * .5,
    )
    obj = bpy.context.object
    obj.name = "S0 corer " + name
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bind(obj, mat)


# The right hand's Interact clip already travels to the front. Mirror its
# shoulder and forearm rotations on the left so both hands grasp one crossbar.
# A quaternion mirrored across the actor X plane uses (w, -x, y, -z).
RIG.animation_data_create()
RIG.animation_data.action = ACTION
for frame in range(0, 31):
    bpy.context.scene.frame_set(frame)
    for right, left in (("UpperArm.R", "UpperArm.L"),
                        ("LowerArm.R", "LowerArm.L")):
        source = RIG.pose.bones[right].rotation_quaternion.copy()
        RIG.pose.bones[left].rotation_mode = "QUATERNION"
        RIG.pose.bones[left].rotation_quaternion = Quaternion(
            (source.w, -source.x, source.y, -source.z))
        RIG.pose.bones[left].keyframe_insert(
            data_path="rotation_quaternion", frame=frame, group=left)

for obj in list(bpy.data.objects):
    if obj.name.startswith(("S0 forearm scanner clamp", "S0 forearm scanner screen")):
        bpy.data.objects.remove(obj, do_unlink=True)

# A continuous shoulder-to-ground silhouette: twin rails, a narrow motor,
# an asymmetric second-hand brace and a broad ice-core bit. The bit projects
# toward the nearby exposed ice face. One hand holds the motor top while the
# other reaches across to its diagonal brace around work frame 15.
for side in (-1, 1):
    rod(f"guide rail {side:+d}", (side * .062, -1.00, .17),
        (.255 + side * .062, -.56, 1.25), .025, alloy)
    box(f"rail collar {side:+d}", (.13 + side * .062, -.78, .68),
        (.08, .105, .10), graphite)
rod("spine", (0, -1.00, .13), (.255, -.56, 1.38), .046, graphite, 12)
rod("diagonal second-hand brace", (-.205, -.49, 1.365),
    (.255, -.55, 1.20), .034, alloy, 12)
box("right grip", (-.205, -.49, 1.365), (.105, .08, .075), graphite)
box("left grip", (.205, -.49, 1.365), (.105, .08, .075), graphite)
box("motor casing", (.255, -.55, 1.085), (.23, .19, .38), lemon, .028)
box("motor light panel", (.255, -.657, 1.08),
    (.15, .022, .27), porcelain, .006)
box("motor panel edge", (.255, -.67, 1.08), (.055, .012, .22), graphite)
box("motor upper guard", (.255, -.55, 1.30), (.29, .22, .05), alloy)
box("core sample sleeve", (.035, -.94, .32), (.19, .19, .29), alloy, .018)
for height in (.19, .25, .31):
    rod(f"helical cutter {height:.2f}", (-.11, -.96, height),
        (.12, -.96, height + .055), .028, ice, 8)
box("split ground shoe", (0, -1.00, .13), (.35, .27, .07), graphite, .014)
box("ground tooth", (0, -1.07, .09), (.15, .13, .09), ice, .004)
rod("chest brace", (.11, -.205, 1.30), (.255, -.47, 1.20), .028, alloy)

bpy.context.scene.frame_set(15)
RIG.animation_data.action = ACTION
bpy.context.view_layer.update()
for side in ("R", "L"):
    hand = RIG.matrix_world @ RIG.pose.bones[f"Wrist.{side}"].head
    print("work wrist", side, tuple(round(v, 4) for v in hand))

blend = OUT / "thaw_scientist_surveyor_corer.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.object.select_all(action="DESELECT")
RIG.select_set(True)
for obj in bpy.data.objects:
    if obj.type == "MESH" and (obj.name.startswith("SpaceSuit_") or
                               obj.name.startswith("S0 ")):
        obj.select_set(True)
bpy.context.view_layer.objects.active = RIG
glb = OUT / "thaw_scientist_surveyor_corer.glb"
bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB",
                          use_selection=True, export_animations=True,
                          export_materials="EXPORT")
print("Exported", glb, glb.stat().st_size)
