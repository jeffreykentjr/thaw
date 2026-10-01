"""Build one connected CC0 coastal escarpment as a compact Bevy GLB.

Run with Blender 5.2.1:
    blender -b --python tools/viewer/build_coastal_escarpment.py

Poly Haven source files and their MD5 hashes are pinned below. Downloaded
source stays under thaw-viewer/target, not in the repository or viewer binary.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "thaw-viewer" / "target" / "polyhaven" / "coastal_cliff_02"
OUTPUT = ROOT / "thaw-viewer" / "assets" / "mesh" / "thaw_coastal_escarpment.glb"
SHOTS = ROOT / "docs" / "reboot" / "art_shots" / "coastal_escarpment"
FILES = {
    "coastal_cliff_02_1k.gltf": ("Models/gltf/1k/coastal_cliff_02/coastal_cliff_02_1k.gltf", "adb7787407c87cd1bd74c8e005577a7d"),
    "coastal_cliff_02.bin": ("Models/gltf/8k/coastal_cliff_02/coastal_cliff_02.bin", "e6324e54479fd0f9aefe707dfa9e728b"),
    "textures/coastal_cliff_02_diff_1k.jpg": ("Models/jpg/1k/coastal_cliff_02/coastal_cliff_02_diff_1k.jpg", "e4d66e6aab22152dcbdd101d23d19e61"),
    "textures/coastal_cliff_02_nor_gl_1k.jpg": ("Models/jpg/1k/coastal_cliff_02/coastal_cliff_02_nor_gl_1k.jpg", "bcb1e2089066001eceb38079f33f3a12"),
    "textures/coastal_cliff_02_arm_1k.jpg": ("Models/jpg/1k/coastal_cliff_02/coastal_cliff_02_arm_1k.jpg", "f6fc408070af611ce36d8624952e4ccb"),
}


def fetch_sources() -> Path:
    for name, (relative_url, expected_md5) in FILES.items():
        path = CACHE / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            url = f"https://dl.polyhaven.org/file/ph-assets/{relative_url}"
            path.write_bytes(urlopen(Request(url, headers={"User-Agent": "ThawAssetBuild/1.0"})).read())
        actual = hashlib.md5(path.read_bytes()).hexdigest()
        if actual != expected_md5:
            raise RuntimeError(f"Source hash mismatch for {name}: {actual}")

    # The viewer omits JPEG decoding. Derive PNG images before Blender imports
    # the glTF, because changing image.file_format after import leaves JPEG
    # bytes in Blender's glTF export.
    data = json.loads((CACHE / "coastal_cliff_02_1k.gltf").read_text())
    for entry in data["images"]:
        source = CACHE / entry["uri"]
        image = bpy.data.images.load(str(source), check_existing=False)
        _ = image.pixels[0]
        target = source.with_suffix(".png")
        image.file_format = "PNG"
        image.filepath_raw = str(target)
        image.save()
        entry["uri"] = str(Path(entry["uri"]).with_suffix(".png"))
        bpy.data.images.remove(image)
    derived = CACHE / "coastal_cliff_02_1k_png.gltf"
    derived.write_text(json.dumps(data))
    return derived


def bounds(obj: bpy.types.Object) -> tuple[Vector, Vector]:
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return (
        Vector(min(point[i] for point in points) for i in range(3)),
        Vector(max(point[i] for point in points) for i in range(3)),
    )


def add_camera(name: str, position: tuple[float, float, float], target: Vector, scale: float) -> bpy.types.Object:
    camera_data = bpy.data.cameras.new(name)
    camera = bpy.data.objects.new(name, camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = position
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = scale
    return camera


def render_views(obj: bpy.types.Object) -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Review_World")
    scene.world.color = (0.34, 0.37, 0.39)
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -0.2))
    floor = bpy.context.object
    floor.name = "Review_Floor_Not_Exported"
    floor.scale = (30, 14, 1)
    floor_mat = bpy.data.materials.new("review_floor")
    floor_mat.diffuse_color = (0.18, 0.22, 0.24, 1)
    floor_mat.use_nodes = True
    floor_mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.18, 0.22, 0.24, 1)
    floor.data.materials.append(floor_mat)
    sun_data = bpy.data.lights.new("Review_Key", "AREA")
    sun = bpy.data.objects.new("Review_Key", sun_data)
    bpy.context.collection.objects.link(sun)
    sun.location = (-16, -22, 24)
    sun_data.energy = 9500
    sun_data.shape = "DISK"
    sun_data.size = 18
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    target = Vector((0, 0, 4.2))
    views = {
        "front": ((0, -58, 24), target, 48),
        "isometric": ((-35, -42, 31), target, 54),
        "detail": ((0, -27, 16), target, 22),
        "top": ((0, -0.1, 68), target, 48),
    }
    for name, (position, aim, scale) in views.items():
        scene.camera = add_camera("Review_" + name, position, aim, scale)
        scene.render.filepath = str(SHOTS / f"{name}.png")
        bpy.ops.render.render(write_still=True)


source = fetch_sources()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
if not meshes:
    raise RuntimeError("No mesh imported from Poly Haven")
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes:
    obj.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
obj = bpy.context.object
obj.name = "Thaw_Coastal_Escarpment"
obj.data.name = "Coastal_Escarpment_Geometry"
lo, hi = bounds(obj)
source_triangles = len(obj.data.polygons)
print(f"SOURCE bounds {tuple(lo)} to {tuple(hi)}; faces {source_triangles}")
obj.location.x -= (lo.x + hi.x) / 2
obj.location.y -= (lo.y + hi.y) / 2
obj.location.z -= lo.z + 0.2
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
modifier = obj.modifiers.new("WebGL2_Landmark", "DECIMATE")
modifier.ratio = 0.022
bpy.ops.object.modifier_apply(modifier=modifier.name)
obj.data.materials[0].name = "CC0_Coastal_Rock_PBR"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_format="GLB", use_selection=True, export_image_format="AUTO")
print(f"OUTPUT {OUTPUT.stat().st_size} bytes, {len(obj.data.polygons)} faces")
render_views(obj)
