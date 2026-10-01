"""Build a compact frost-weathered scree cluster from the CC0 Moss rock scan.

Run with Blender 5.2 or newer:
  blender --background --python tools/viewer/build_scree_cluster.py

The source GLB is built by build_moss_rocks.py from Poly Haven's CC0
rock_moss_set_01. This derivative keeps scanned form and UV/normal detail,
then changes the albedo and spatial assembly for the outboard ice field.
"""

from __future__ import annotations

from pathlib import Path
import subprocess

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "thaw-viewer/assets/mesh/thaw_moss_rocks.glb"
OUTPUT = ROOT / "thaw-viewer/assets/mesh/thaw_scree_cluster.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
keep = {"Thaw_Moss_Rock_01", "Thaw_Moss_Rock_03", "Thaw_Moss_Rock_05"}
for obj in list(bpy.data.objects):
    if obj.type == "MESH" and obj.name not in keep:
        bpy.data.objects.remove(obj, do_unlink=True)

rocks = [bpy.data.objects[name] for name in sorted(keep)]
for obj, xy, yaw, scale in zip(
    rocks,
    [(-1.65, -0.35), (0.75, 0.40), (1.75, -1.05)],
    [0.25, -0.64, 1.18],
    [1.03, 0.85, 0.96],
):
    obj.location = (xy[0], xy[1], -0.08)
    obj.rotation_mode = "XYZ"
    obj.rotation_euler.z = yaw
    obj.scale = (scale, scale, scale)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    decimate = obj.modifiers.new("Playable scree LOD", "DECIMATE")
    decimate.ratio = 0.31
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    obj.select_set(False)

material = bpy.data.materials["rock_moss_set_01"]
# At the play camera each cluster spans only a few dozen pixels. Preserve the
# scan's normal/roughness response while keeping the embedded viewer compact.
for source_map in bpy.data.images:
    if source_map.size[0] > 512 or source_map.size[1] > 512:
        source_map.scale(512, 512)
albedo_node = next(
    node for node in material.node_tree.nodes
    if node.type == "TEX_IMAGE" and "diff" in node.image.name
)
source_image = albedo_node.image
width, height = source_image.size
pixels = np.empty(width * height * 4, dtype=np.float32)
source_image.pixels.foreach_get(pixels)
rgba = pixels.reshape(height, width, 4)
color = rgba[:, :, :3]
luma = (color[:, :, 0] * 0.2126 + color[:, :, 1] * 0.7152 + color[:, :, 2] * 0.0722)
# Retain scan texture and local light/dark contrast, but remove moss-green
# patches and keep the outboard stone distinct from the warm thermal bank.
value = np.clip((luma - 0.08) * 1.18 + 0.16, 0.0, 1.0)
slate = value[:, :, None] * np.array([0.59, 0.69, 0.72], dtype=np.float32)
warm_grain = np.maximum(color[:, :, 0] - color[:, :, 1], 0.0)[:, :, None]
color[:, :, :] = np.clip(slate + warm_grain * np.array([0.10, 0.055, 0.02]), 0.0, 1.0)
image = bpy.data.images.new("Thaw frost-weathered scree albedo", width=width, height=height)
image.pixels.foreach_set(rgba.ravel())
image.update()
albedo_node.image = image

bpy.ops.object.select_all(action="DESELECT")
for obj in rocks:
    obj.select_set(True)
bpy.context.view_layer.objects.active = rocks[0]
bpy.ops.object.join()
cluster = bpy.context.view_layer.objects.active
cluster.name = "Thaw Frost-Weathered Scree Cluster"
material.name = "Frost-weathered scanned rock"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_format="GLB", export_image_format="AUTO")
subprocess.run(
    ["python", str(Path(__file__).with_name("optimize_glb_png.py")), str(OUTPUT)],
    check=True,
)
print(f"Wrote {OUTPUT}, {len(cluster.data.polygons)} triangles")
