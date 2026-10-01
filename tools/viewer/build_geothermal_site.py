"""Build a basalt worksite from Thaw's existing CC0 rock scan family.

Run with Blender 5.2 in background mode:
  blender -b -t 4 --python tools/viewer/build_geothermal_site.py

The source is the already shipped `thaw_moss_rocks.glb`, derived from Poly
Haven's Rock Moss Set 01. This build rearranges and recolors its six different
rocks into one compact geothermal exposure. It keeps the source normal map.
"""

from __future__ import annotations

import os
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_canonical import optimize_embedded_pngs


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "thaw-viewer/assets/mesh/thaw_moss_rocks.glb"
OUTPUT = Path(
    os.environ.get(
        "THAW_GEOTHERMAL_OUTPUT",
        str(ROOT / "thaw-viewer/assets/mesh/thaw_geothermal_site.glb"),
    )
)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
rocks = sorted((obj for obj in bpy.context.scene.objects if obj.type == "MESH"), key=lambda o: o.name)
if len(rocks) != 6:
    raise RuntimeError(f"expected six rocks in {SOURCE}, found {len(rocks)}")

# The three large backs form an exposed face. Smaller pieces break its toe
# around an empty contact pocket at the origin. Local XY becomes game XZ.
placements = [
    (-5.5, 2.8, 2.65, -0.25),
    (0.1, 5.2, 3.20, 0.37),
    (5.0, 2.5, 2.60, -0.58),
    (-4.0, -3.2, 1.55, 0.82),
    (3.8, -2.8, 1.70, -0.30),
    (0.4, -4.1, 1.25, 1.23),
]
for obj, (x, y, scale, turn) in zip(rocks, placements):
    obj.location = (x, y, -0.35 * scale)
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = (0.05 * x, -0.035 * y, turn)
    obj.scale = (scale, scale * 0.88, scale * 1.05)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    decimate = obj.modifiers.new("Site WebGL LOD", "DECIMATE")
    decimate.ratio = 0.62
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    obj.name = f"Geothermal rock {obj.name}"

base_images = set()
for material in bpy.data.materials:
    if not material.use_nodes:
        continue
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader is None:
        continue
    for link in shader.inputs["Base Color"].links:
        if link.from_node.type == "TEX_IMAGE" and link.from_node.image:
            base_images.add(link.from_node.image)

for source in base_images:
    width, height = source.size
    rgba = np.empty(width * height * 4, dtype=np.float32)
    source.pixels.foreach_get(rgba)
    rgba = rgba.reshape(height, width, 4)
    luminance = rgba[..., :3] @ np.array([0.27, 0.63, 0.10], dtype=np.float32)
    # Retain the scan's broad mineral marks while removing its green moss.
    # Small warm differences tie the rocks to Ember's soil, without turning
    # the entire node into another orange status cue.
    tone = np.clip(luminance * 0.73 + 0.055, 0.055, 0.48)
    graded = np.empty_like(rgba)
    graded[..., 0] = np.clip(tone * 1.06, 0.0, 1.0)
    graded[..., 1] = tone * 0.98
    graded[..., 2] = tone * 0.89
    graded[..., 3] = 1.0
    image = bpy.data.images.new("Thaw basalt scan albedo", width=width, height=height, alpha=True)
    image.pixels.foreach_set(graded.ravel())
    image.pack()
    for material in bpy.data.materials:
        if material.use_nodes:
            for node in material.node_tree.nodes:
                if node.type == "TEX_IMAGE" and node.image == source:
                    node.image = image

used_images = {
    node.image
    for material in bpy.data.materials
    if material.use_nodes
    for node in material.node_tree.nodes
    if node.type == "TEX_IMAGE" and node.image is not None
}
for image in used_images:
    if max(image.size) > 512:
        image.scale(512, 512)
    image.pack()

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT),
    export_format="GLB",
    export_image_format="AUTO",
)
optimize_embedded_pngs(OUTPUT)
print("geothermal site", OUTPUT, "triangles", sum(len(obj.data.polygons) for obj in rocks))
