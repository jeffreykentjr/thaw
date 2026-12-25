"""Blender renders of the ground animals for the restricted wildlife card.

    blender -b --factory-startup -t 2 --python tools/viewer/render_grazer_portrait.py \\
        -- [grazer | grazer_striking | ore_mite | seed_carrier]

Writes thaw-viewer/assets/ui/fauna_NAME_close.png (480 by 300, transparent)
from mesh/thaw_NAME.glb. The default is the herd grazer.
The corner colors multiply the pigment texture, as they do in the viewer.
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
# Frame width and the point the camera looks at, by animal.
FRAMES = {
    "grazer": (27, (0, -1.8, 4.6)),
    "grazer_striking": (30, (0, -2.4, 5.2)),
    "ore_mite": (18.5, (0, -0.9, 2.2)),
    "seed_carrier": (20, (0, -1.2, 4.6)),
}
NAME = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "grazer"
WIDTH, FOCUS = FRAMES[NAME]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT / f"thaw-viewer/assets/mesh/thaw_{NAME}.glb"))
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.render.threads_mode = "FIXED"
scene.render.threads = 2
scene.cycles.samples = 32
scene.cycles.max_bounces = 4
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

# Some Blender versions already multiply COLOR_0 into the base color.
for material in bpy.data.materials:
    if not material.use_nodes:
        continue
    tree = material.node_tree
    if any(n.bl_idname in {"ShaderNodeVertexColor", "ShaderNodeAttribute"}
           and n.outputs["Color"].is_linked for n in tree.nodes):
        continue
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
    ((18, -20, 22), 5500, 17, (1.0, 0.87, 0.72)),
    ((-14, -6, 9), 1900, 13, (0.65, 0.84, 1.0)),
    ((-9, 15, 21), 6900, 12, (0.65, 0.84, 1.0)),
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
camera_data.ortho_scale = WIDTH
camera.location = (34, -32, 17)
camera.rotation_euler = (Vector(FOCUS) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.frame_set(0)
scene.render.filepath = str(ROOT / f"thaw-viewer/assets/ui/fauna_{NAME}_close.png")
bpy.ops.render.render(write_still=True)
