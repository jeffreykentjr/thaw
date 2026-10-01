"""Fit and reduce the reconstructed whole-station source for the viewer.

First reconstruct the original concept with the command in
``docs/reboot/art_shots/station_whole_compound_2026_09_29/README.md``. Then:

    THAW_STATION_SOURCE=/path/to/raw.glb \
      blender -b -t 4 --python tools/viewer/prepare_station_compound.py

The source GLB is a generated development intermediate. This script preserves
its PBR material, makes one browser-scale mesh and places a practical light by
the inhabited front of the compound. It replaces the earlier authored station
GLB as one unit, so the habitat, shelters and condenser share a silhouette.
"""

from __future__ import annotations

import os
from pathlib import Path
from math import radians

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ["THAW_STATION_SOURCE"])
OUTPUT = Path(
    os.environ.get(
        "THAW_STATION_OUTPUT",
        ROOT / "thaw-viewer/assets/mesh/thaw_station.glb",
    )
)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
if len(meshes) != 1:
    raise RuntimeError(f"Expected one reconstructed mesh in {SOURCE}, found {len(meshes)}")
station = meshes[0]
station.parent = None
station.matrix_world.identity()

# The concept's front is rotated toward the player's Cinder approach. The
# generated source has a compact unit-cube scale; 100 m fits the old work pad.
vertices = [vertex.co for vertex in station.data.vertices]
low = Vector(tuple(min(point[axis] for point in vertices) for axis in range(3)))
high = Vector(tuple(max(point[axis] for point in vertices) for axis in range(3)))
middle = (low + high) * 0.5
scale = 100.0 / max(high.x - low.x, high.y - low.y)
turn = Matrix.Rotation(radians(270), 3, "Z")
for vertex in station.data.vertices:
    local = Vector(
        (
            (vertex.co.x - middle.x) * scale,
            (vertex.co.y - middle.y) * scale,
            (vertex.co.z - low.z) * scale,
        )
    )
    vertex.co = turn @ local
station.data.update()
station.name = "whole-compound source gate"

# At 900 px the 1024 px atlas and 139k source triangles have no visible edge
# over this 512 px, 97k-triangle version. Keep both PBR maps and their links.
for image in bpy.data.images:
    if image.users > 0 and max(image.size) > 512:
        image.scale(512, 512)
bpy.context.view_layer.objects.active = station
bpy.ops.object.select_all(action="DESELECT")
station.select_set(True)
decimate = station.modifiers.new("browser-scale source decimation", "DECIMATE")
decimate.ratio = 0.70
bpy.ops.object.modifier_apply(modifier=decimate.name)

# Delete empty imported roots before exporting a self-contained scene.
for obj in list(bpy.context.scene.objects):
    if obj is not station:
        bpy.data.objects.remove(obj, do_unlink=True)

# A single task light exposes roof plates and the front airlock while the
# darker steel still separates from the amber windows. glTF exports this as
# KHR_lights_punctual; it adds no simulation state or visibility information.
bpy.ops.object.light_add(type="POINT", location=(-5.0, -18.0, 16.0))
lamp = bpy.context.object
lamp.name = "warm airlock work light"
lamp.data.energy = 20_000.0
lamp.data.color = (1.0, 0.75, 0.52)
lamp.data.use_custom_distance = True
lamp.data.cutoff_distance = 58.0

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT),
    export_format="GLB",
    use_selection=True,
    export_lights=True,
    export_image_format="AUTO",
    export_copyright="Original Thaw concept; local MIT TRELLIS.2 adaptation",
)
print(
    "EXPORTED",
    OUTPUT,
    OUTPUT.stat().st_size,
    "TRIANGLES",
    len(station.data.polygons),
    "HEIGHT",
    round((high.z - low.z) * scale, 2),
)
