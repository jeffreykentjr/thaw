"""Blender render of the bundled grazer GLB for the restricted wildlife card.

    blender -b --factory-startup --python tools/viewer/render_grazer_portrait.py

Writes thaw-viewer/assets/ui/fauna_grazer_close.png (480 by 300, transparent).
The corner colors (baked occlusion and painted tone) multiply the palette, as
they do in the viewer.
"""
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT / "thaw-viewer/assets/mesh/thaw_grazer.glb"))
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.render.resolution_x = 480
scene.render.resolution_y = 300
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "Standard"
scene.view_settings.exposure = 0.9
world = bpy.data.worlds.new("neutral card light")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.34, 0.39, 0.42, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8

# glTF import leaves COLOR_0 unconnected: multiply it into the base color.
for material in bpy.data.materials:
    if not material.use_nodes:
        continue
    tree = material.node_tree
    bsdf = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None or not bsdf.inputs["Base Color"].is_linked:
        continue
    source = bsdf.inputs["Base Color"].links[0].from_socket
    paint = tree.nodes.new("ShaderNodeVertexColor")
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    tree.links.new(source, mix.inputs["A"])
    tree.links.new(paint.outputs["Color"], mix.inputs["B"])
    tree.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

# The model is Y-up in glTF, so it stands on Blender's XY plane facing -Y.
for location, power, size, color in [
    ((18, -20, 22), 5200, 17, (0.80, 0.92, 1.0)),
    ((-14, -6, 9), 2200, 13, (1.0, 0.62, 0.36)),
]:
    data = bpy.data.lights.new("glacial softbox", "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    data.color = color
    lamp = bpy.data.objects.new("glacial softbox", data)
    bpy.context.collection.objects.link(lamp)
    lamp.location = location
    lamp.rotation_euler = (Vector((0, 0, 4)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
camera_data = bpy.data.cameras.new("portrait camera")
camera = bpy.data.objects.new("portrait camera", camera_data)
bpy.context.collection.objects.link(camera)
scene.camera = camera
camera_data.type = "ORTHO"
camera_data.ortho_scale = 31
camera.location = (30, -26, 17)
camera.rotation_euler = (Vector((0, -2.5, 3.6)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.frame_set(0)
scene.render.filepath = str(ROOT / "thaw-viewer/assets/ui/fauna_grazer_close.png")
bpy.ops.render.render(write_still=True)
