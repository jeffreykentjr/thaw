"""Build a WebGL-sized CC0 rock cluster from Poly Haven's rock_moss_set_01.

Run with Blender 5.2: blender -b --python tools/viewer/build_moss_rocks.py
The source URLs and MD5s are pinned. The resulting GLB is committed so normal
viewer builds never fetch assets or require Blender.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_canonical import optimize_embedded_pngs

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "thaw-viewer" / "target" / "polyhaven" / "rock_moss_set_01"
OUTPUT = ROOT / "thaw-viewer" / "assets" / "mesh" / "thaw_moss_rocks.glb"
FILES = {
    "rock_moss_set_01_1k.gltf": (
        "https://dl.polyhaven.org/file/ph-assets/Models/gltf/1k/rock_moss_set_01/rock_moss_set_01_1k.gltf",
        "75113cc1c21806cca5d8badad4737af7",
    ),
    "rock_moss_set_01.bin": (
        "https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/rock_moss_set_01/rock_moss_set_01.bin",
        "207a51c9f56d34732e9814bbf9cc07b1",
    ),
    "textures/rock_moss_set_01_diff_1k.jpg": (
        "https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/rock_moss_set_01/rock_moss_set_01_diff_1k.jpg",
        "b8742301e6b4bc5683d2de712e83f772",
    ),
    "textures/rock_moss_set_01_nor_gl_1k.jpg": (
        "https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/rock_moss_set_01/rock_moss_set_01_nor_gl_1k.jpg",
        "eb7ebd31ad08e78d0497900652ff1568",
    ),
    "textures/rock_moss_set_01_rough_1k.jpg": (
        "https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/rock_moss_set_01/rock_moss_set_01_rough_1k.jpg",
        "ed9d8a2c863262f76f881346e8047c6a",
    ),
}

for name, (url, expected_md5) in FILES.items():
    path = CACHE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(urlopen(Request(url, headers={"User-Agent": "ThawAssetBuild/1.0"})).read())
    actual = hashlib.md5(path.read_bytes()).hexdigest()
    if actual != expected_md5:
        raise RuntimeError(f"{name}: MD5 {actual} does not match Poly Haven {expected_md5}")

# Bevy's small viewer build deliberately omits JPEG decoding. Transcode the
# pinned source maps before Blender imports the scene, then export PNG images
# embedded in the GLB. The source files and their hashes remain unchanged.
source_gltf = CACHE / "rock_moss_set_01_1k.gltf"
derived_gltf = CACHE / "rock_moss_set_01_1k_png.gltf"
source_data = json.loads(source_gltf.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
for image_entry in source_data["images"]:
    old_path = CACHE / image_entry["uri"]
    image = bpy.data.images.load(str(old_path), check_existing=False)
    _ = image.pixels[0]
    new_path = old_path.with_suffix(".png")
    # This compact patch occupies at most a few hundred pixels in the follow
    # camera. A 512 px source map preserves its visible grain and avoids
    # shipping three mostly unused 1K maps in every browser bundle.
    image.scale(512, 512)
    image.file_format = "PNG"
    image.filepath_raw = str(new_path)
    image.save()
    image_entry["uri"] = str(Path(image_entry["uri"]).with_suffix(".png"))
derived_gltf.write_text(json.dumps(source_data))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(derived_gltf))
rocks = sorted((o for o in bpy.context.scene.objects if o.type == "MESH"), key=lambda o: o.name)
if len(rocks) != 6:
    raise RuntimeError(f"expected 6 source rocks, got {len(rocks)}")
placements = [(-2.5, -0.9), (-0.2, 1.2), (2.3, -0.8), (-1.7, 2.8), (2.2, 2.4), (0.2, -2.8)]
for i, (obj, (x, y)) in enumerate(zip(rocks, placements)):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    decimate = obj.modifiers.new("WebGL2 LOD", "DECIMATE")
    decimate.ratio = 0.28
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    obj.select_set(False)
    obj.location.x, obj.location.y = x, y
    obj.rotation_euler.z = i * 1.21
    obj.name = f"Thaw_Moss_Rock_{i+1:02d}"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_format="GLB", export_image_format="AUTO")
optimize_embedded_pngs(OUTPUT)
print(f"Wrote {OUTPUT}, {sum(len(o.data.polygons) for o in rocks)} triangles")
