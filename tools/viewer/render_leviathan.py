"""CPU card and inspection renders from the exported skinned asset.

Called by build_leviathan.py. Blender 5.2.1, no external scene or HDRI.
"""

import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


parser = argparse.ArgumentParser()
parser.add_argument("glb")
parser.add_argument("--preview", type=Path)
parser.add_argument("--portrait", type=Path)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.glb)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 2
scene.view_settings.view_transform = "Standard"
scene.world = bpy.data.worlds.new("sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"]
sky.inputs[0].default_value = (.37, .52, .74, 1.)
sky.inputs[1].default_value = 1.1
for name, angle, power, color in [
        ("Sun", (90, -140, 150), 4.6, (1., .90, .81)),
        ("Ice", (-75, 125, 80), 3.3, (.59, .81, 1.)),
        ("Fill", (-60, -90, -80), 2.1, (.74, .91, 1.))]:
    light = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    light.data.energy = power
    light.data.angle = .17
    light.data.color = color
    light.rotation_euler = Vector(angle).to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(light)
camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.lens = 56


def render(path, eye, target=(0, 0, 0), frame=23):
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.frame_set(frame)
    camera.location = eye
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if args.preview:
    scene.render.resolution_x, scene.render.resolution_y = 832, 520
    scene.cycles.samples = 8
    render(args.preview / "mouth.png", (11, -126, -12), (0, -47, -2))
    render(args.preview / "jaw.png", (-28, -101, -14), (0, -46, -3), 54)
    render(args.preview / "iso.png", (128, -164, 132))
    render(args.preview / "head.png", (49, -106, 14), (0, -38, 0))
    render(args.preview / "below.png", (88, -195, -113), (0, -2, 0), 43)
    render(args.preview / "gills.png", (65, 29, -34), (0, -2, -3), 47)
    render(args.preview / "front.png", (0, -234, 39), frame=3)
    render(args.preview / "top.png", (0, -8, 360))
if args.portrait:
    scene.render.resolution_x, scene.render.resolution_y = 480, 300
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.cycles.samples = 48
    render(args.portrait, (143, -173, 84), (7, -1, 0), frame=19)
