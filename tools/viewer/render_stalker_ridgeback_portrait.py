"""Blender render of the ice ridgeback GLB for the restricted wildlife card."""

import bpy
from pathlib import Path
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
ROOT = Path(__file__).resolve().parents[2]
bpy.ops.import_scene.gltf(filepath=str(ROOT / "thaw-viewer/assets/mesh/thaw_stalker.glb"))
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 24
sc.render.resolution_x = 480
sc.render.resolution_y = 300
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = 1.15
world = bpy.data.worlds.new("neutral card light")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.34, 0.39, 0.42, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
for loc, power, size, color in [
    ((16, -18, 24), 4000, 17, (0.77, 0.91, 1)),
    ((-10, 10, 10), 1800, 13, (1, 0.60, 0.35)),
]:
    d = bpy.data.lights.new("glacial softbox", "AREA")
    d.energy = power
    d.shape = "DISK"
    d.size = size
    d.color = color
    ob = bpy.data.objects.new("glacial softbox", d)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 4)) - ob.location).to_track_quat("-Z", "Y").to_euler()
camdata = bpy.data.cameras.new("portrait camera")
cam = bpy.data.objects.new("portrait camera", camdata)
bpy.context.collection.objects.link(cam)
sc.camera = cam
camdata.type = "ORTHO"
camdata.ortho_scale = 28
cam.location = (32, -11, 14)
cam.rotation_euler = (Vector((0, -0.9, 5.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.frame_set(0)
sc.render.filepath = str(ROOT / "thaw-viewer/assets/ui/fauna_stalker_close.png")
bpy.ops.render.render(write_still=True)
