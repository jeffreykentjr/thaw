"""Render a small CPU-only Blender proof of the three role silhouettes."""

from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
MESH = ROOT / "thaw-viewer/assets/mesh"
OUTPUT = ROOT / "docs/reboot/art_shots/scientist_pressure_trio/blender_proof.png"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

for role, offset in zip(("surveyor", "engineer", "biologist"), (-1.55, 0, 1.55)):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(MESH / f"thaw_scientist_{role}.glb"))
    imported = set(bpy.data.objects) - before
    for obj in imported:
        if obj.parent is None:
            obj.location.x += offset

world = bpy.context.scene.world
world.color = (.6, .65, .69)
world.use_nodes = True
background = world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (.45, .53, .60, 1)
background.inputs["Strength"].default_value = .65

bpy.ops.object.light_add(type="AREA", location=(-3, -4, 7))
bpy.context.object.data.energy = 900
bpy.context.object.data.shape = "DISK"
bpy.context.object.data.size = 6

bpy.ops.object.camera_add(location=(3.4, -7.5, 3.4))
camera = bpy.context.object
direction = Vector((0, 0, 1.05)) - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 5.4
bpy.context.scene.camera = camera

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.render.resolution_x = 540
scene.render.resolution_y = 220
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUTPUT)
scene.view_settings.view_transform = "AgX"
bpy.ops.render.render(write_still=True)
print("Rendered", OUTPUT)
