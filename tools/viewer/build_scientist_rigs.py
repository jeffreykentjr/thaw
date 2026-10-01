"""Build Thaw role variants from the 2022 CC0 Quaternius astronaut.

Pass a local copy of the pinned Poly Pizza GLB after checking its SHA-256:

  curl -L --fail https://static.poly.pizza/0076345b-bbea-42d5-931c-4a5ad2050b18.glb -o /tmp/thaw-astronaut.glb
  blender -b --python tools/viewer/build_scientist_rigs.py -- /tmp/thaw-astronaut.glb

Source and license evidence are in thaw-viewer/assets/LICENSES.md. The pack
is recolored and given role equipment. Five selected source clips and the
armature are retained for deterministic replay-tick animation in the viewer.
"""

from pathlib import Path
import hashlib
import sys

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer" / "assets" / "mesh"
SOURCE_SHA256 = "c825fb5dc0f3c2875f8c298938c35df79e884c8117d9ff62a6b213d783957758"
SOURCE = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else None
if SOURCE is None or hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256:
    raise SystemExit("pass the pinned CC0 astronaut GLB with the expected SHA-256")


def material(name, color, metallic=0.0, roughness=0.62):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def box(name, pos, dims, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("rounded machined edge", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")
    return obj


def cylinder(name, a, b, radius, mat, vertices=12):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=(b - a).length,
        location=(a + b) * 0.5,
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(mat)
    return obj


def dome(name, pos, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20, ring_count=10, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def attach(obj, armature):
    # Keep equipment fixed to the armature root. These compact packs overlap
    # the back plate through all selected clips, avoiding a separate skin.
    world = obj.matrix_world.copy()
    obj.parent = armature
    obj.matrix_world = world


def equipment(role, armature, accent, pale, dark):
    objects = []
    if role == "surveyor":
        objects += [
            box("survey body frame", (0, 0.31, 1.18),
                (0.39, 0.23, 0.46), dark, 0.09),
            box("survey saddle casing", (0, 0.45, 1.23),
                (0.37, 0.075, 0.36), accent, 0.055),
            box("left foldout map panel", (-0.28, 0.43, 1.24),
                (0.21, 0.095, 0.39), accent, 0.045),
            box("right foldout map panel", (0.28, 0.43, 1.24),
                (0.21, 0.095, 0.39), accent, 0.045),
            cylinder("survey whip aerial",
                     (-0.19, 0.35, 1.45), (-0.33, 0.35, 1.99),
                     0.018, dark),
            dome("amber range receiver", (-0.33, 0.35, 1.99),
                 (0.095, 0.08, 0.06), accent),
            box("instrument side wing", (0.30, 0.39, 1.53),
                (0.22, 0.14, 0.13), pale, 0.055),
        ]
    elif role == "engineer":
        objects += [
            box("armored engineer pack", (0, 0.31, 1.15),
                (0.48, 0.25, 0.45), dark, 0.11),
            box("coral power casing", (0, 0.45, 1.16),
                (0.42, 0.075, 0.33), accent, 0.075),
            box("engineer crossbar", (0, 0.36, 1.44),
                (0.77, 0.14, 0.14), accent, 0.06),
            cylinder("left hose drum", (-0.30, 0.36, 1.09),
                     (-0.40, 0.36, 1.09), 0.135, pale, 16),
            cylinder("right hose drum", (0.30, 0.36, 1.09),
                     (0.40, 0.36, 1.09), 0.135, pale, 16),
            cylinder("left drum hub", (-0.40, 0.36, 1.09),
                     (-0.44, 0.36, 1.09), 0.073, accent, 16),
            cylinder("right drum hub", (0.40, 0.36, 1.09),
                     (0.44, 0.36, 1.09), 0.073, accent, 16),
            box("helmet side guard", (0.19, -0.03, 1.66),
                (0.11, 0.21, 0.14), accent, 0.045),
        ]
    else:
        objects += [
            box("biology sample chassis", (0, 0.30, 1.15),
                (0.36, 0.20, 0.45), dark, 0.09),
            box("biology specimen shelf", (0, 0.44, 1.07),
                (0.75, 0.18, 0.14), accent, 0.06),
            cylinder("left sample flask", (-0.29, 0.39, 1.02),
                     (-0.29, 0.39, 1.48), 0.10, pale, 16),
            cylinder("right sample flask", (0.29, 0.39, 1.02),
                     (0.29, 0.39, 1.48), 0.10, pale, 16),
            dome("left flask lid", (-0.29, 0.39, 1.49),
                 (0.11, 0.11, 0.045), accent),
            dome("right flask lid", (0.29, 0.39, 1.49),
                 (0.11, 0.11, 0.045), accent),
            box("high sample mast", (0, 0.36, 1.59),
                (0.10, 0.10, 0.32), accent, 0.035),
            dome("sample mast optical crown", (0, 0.36, 1.77),
                 (0.12, 0.11, 0.095), pale),
        ]
    for obj in objects:
        attach(obj, armature)


ROLES = {
    "surveyor": ((0.98, 0.62, 0.12), (0.72, 0.39, 0.07), (0.37, 0.21, 0.045)),
    "engineer": ((0.95, 0.39, 0.27), (0.69, 0.18, 0.20), (0.37, 0.075, 0.10)),
    "biologist": ((0.15, 0.79, 0.64), (0.08, 0.47, 0.39), (0.035, 0.27, 0.23)),
}


for role, (main, light, deep) in ROLES.items():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action, do_unlink=True)
    for old_material in list(bpy.data.materials):
        bpy.data.materials.remove(old_material, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=str(SOURCE))
    used_clips = {
        "CharacterArmature|Idle_Neutral",
        "CharacterArmature|Walk",
        "CharacterArmature|Interact",
        "CharacterArmature|Punch_Right",
        "CharacterArmature|Wave",
    }
    for action in list(bpy.data.actions):
        if action.name not in used_clips:
            bpy.data.actions.remove(action, do_unlink=True)
    if {action.name for action in bpy.data.actions} != used_clips:
        raise RuntimeError("source clip names changed; inspect before exporting")
    armature = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
    colors = {
        "SciFi_Light_Accent": main,
        "SciFi_Light": light,
        "SciFi_MainDark": (0.035, 0.060, 0.070),
        "SciFi_Main": deep,
        "Grey": (0.055, 0.068, 0.068),
    }
    for name, rgb in colors.items():
        m = bpy.data.materials.get(name)
        if m is not None:
            m.diffuse_color = (*rgb, 1)
            m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*rgb, 1)
    accent = material(role + " accent", main)
    pale = material(role + " instrument ceramic", (0.70, 0.84, 0.78), metallic=0.14)
    dark = material(role + " sealed steel", (0.11, 0.16, 0.17), metallic=0.27)
    equipment(role, armature, accent, pale, dark)
    bpy.ops.object.select_all(action="DESELECT")
    armature.select_set(True)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and (
            obj.name.startswith("SpaceSuit_") or obj.parent == armature
        ):
            obj.select_set(True)
    bpy.context.view_layer.objects.active = armature
    path = OUT / f"thaw_scientist_{role}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_animations=True, export_materials="EXPORT",
    )
    print("Exported", role, path.stat().st_size)
