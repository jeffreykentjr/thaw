"""Build the interim stalker from the pinned CC0 Quaternius Wolf.

Run from the repository root with Blender 5.2.1:

    blender -b -t 4 --python tools/viewer/build_stalker_wolf.py

The original rig and Idle, Walk, and Gallop clips remain on the derivative.
The source grant and checksum are in thaw-viewer/assets/LICENSES.md.
"""

from __future__ import annotations

import argparse
import hashlib
import math
from pathlib import Path
import sys
import tempfile

import bpy


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "thaw-viewer/art-src/fauna/quaternius_wolf_2021_cc0.glb"
OUTPUT = ROOT / "thaw-viewer/assets/mesh/thaw_stalker.glb"
SOURCE_SHA256 = "16ac96339d06f7def9af20d5d9b27622d61e53580dab43970c9edb1bffbe8f84"


def coat_material(name, dark, light):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    links = mat.node_tree.links
    output = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.91
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    coords = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 31
    noise.inputs["Detail"].default_value = 3.2
    noise.inputs["Roughness"].default_value = 0.72
    links.new(coords.outputs["Generated"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*light, 1)
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def flat_material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


def shape_skin(wolf):
    # Reshape the source skin while retaining all authored vertex weights.
    for vertex in wolf.data.vertices:
        x = vertex.co.x * 100
        height = -vertex.co.y * 100
        length = vertex.co.z * 100
        if height > 1.40:
            taper = math.exp(-((x / 0.66) ** 2)) * min(1, max(0, (height - 1.40) / 0.55))
            shoulder = 0.14 * math.exp(-(((length + 0.5) / 0.75) ** 2))
            shoulder += 0.07 * math.exp(-(((length + 1.2) / 0.30) ** 2))
            haunch = 0.20 * math.exp(-(((length - 0.45) / 0.42) ** 2))
            vertex.co.y -= (shoulder - haunch) * taper / 100
        ear_weight = sum(
            group.weight
            for group in vertex.groups
            if wolf.vertex_groups[group.group].name.startswith("Ear4")
        )
        if ear_weight and height > 2.45:
            vertex.co.y += 0.12 * ear_weight * min(1, (height - 2.45) / 0.15) / 100


def bake_skin(wolf, rig, texture_path):
    mats = (
        coat_material("Stalker graphite hide", (0.095, 0.069, 0.066), (0.24, 0.155, 0.12)),
        coat_material("Stalker ventral hide", (0.105, 0.09, 0.087), (0.15, 0.13, 0.117)),
        coat_material("Stalker pale muzzle", (0.18, 0.165, 0.146), (0.29, 0.26, 0.225)),
        flat_material("Stalker ember eyes", (0.55, 0.095, 0.08)),
        flat_material("Stalker nose", (0.028, 0.026, 0.024)),
    )
    original_indices = [polygon.material_index for polygon in wolf.data.polygons]
    wolf.data.materials.clear()
    for mat in mats:
        wolf.data.materials.append(mat)
    for polygon, index in zip(wolf.data.polygons, original_indices):
        if index == 0:
            polygon.material_index = 0
        elif index == 1:
            polygon.material_index = 2 if polygon.center.z < -0.013 else 1
        elif index == 2:
            polygon.material_index = 3
        else:
            polygon.material_index = 4

    rig.animation_data_create()
    rig.animation_data.action = bpy.data.actions["AnimalArmature|Idle"]
    scene = bpy.context.scene
    scene.frame_set(0)
    bpy.ops.object.select_all(action="DESELECT")
    wolf.select_set(True)
    bpy.context.view_layer.objects.active = wolf
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")

    image = bpy.data.images.new("stalker_coat", width=1024, height=1024, alpha=False)
    image.filepath_raw = str(texture_path)
    image.file_format = "PNG"
    for mat in wolf.data.materials:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        node.select = True
        mat.node_tree.nodes.active = node
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    scene.render.bake.margin = 4
    bpy.ops.object.bake(type="DIFFUSE")
    image.save()

    baked = bpy.data.materials.new("Thaw stalker coat")
    baked.use_nodes = True
    nodes = baked.node_tree.nodes
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    baked.node_tree.links.new(
        texture.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"]
    )
    wolf.data.materials.clear()
    wolf.data.materials.append(baked)
    for polygon in wolf.data.polygons:
        polygon.material_index = 0


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    source = args.source.resolve(strict=True)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != SOURCE_SHA256:
        raise SystemExit(f"wrong source GLB: {digest}")

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(source))
    for obj in list(bpy.context.scene.objects):
        if obj.type not in {"MESH", "ARMATURE"} or (obj.type == "MESH" and obj.name != "Wolf"):
            bpy.data.objects.remove(obj, do_unlink=True)
    wolf = bpy.data.objects["Wolf"]
    rig = bpy.data.objects["AnimalArmature"]
    shape_skin(wolf)
    with tempfile.TemporaryDirectory(prefix="thaw-stalker-") as scratch:
        bake_skin(wolf, rig, Path(scratch) / "stalker_coat.png")
        rig.scale *= 3.5
        bpy.ops.object.select_all(action="DESELECT")
        wolf.select_set(True)
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        args.output.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(
            filepath=str(args.output),
            export_format="GLB",
            use_selection=True,
            export_animations=True,
            export_animation_mode="ACTIONS",
            export_force_sampling=True,
        )
    print(f"exported {args.output}: {len(wolf.data.polygons)} faces, {len(bpy.data.actions)} clips")


if __name__ == "__main__":
    main()
