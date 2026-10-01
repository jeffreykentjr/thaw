"""Screen the original image-to-3D thermal plant in the accepted station.

This is an asset-override source trial. The generated mesh and atlas remain
outside Git until a native 900-pixel scene review accepts the composition.
"""

from pathlib import Path
import os
from math import atan2, hypot, radians

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[2]
RAW = Path(os.getenv("THAW_THERMAL_RAW", "/tmp/thaw-thermal-trellis-v3/thermal_raw.glb"))
BASE = Path(os.getenv("THAW_THERMAL_BASE", ROOT / "thaw-viewer/assets/mesh/thaw_station.glb"))
OUT = Path(os.getenv("THAW_THERMAL_OUT", "/tmp/thaw-thermal-trellis-v3/optimized/mesh/thaw_station.glb"))
WIDTH = float(os.getenv("THAW_THERMAL_WIDTH", "40"))
YAW = float(os.getenv("THAW_THERMAL_YAW", "-90"))
POSITION_X = float(os.getenv("THAW_THERMAL_X", "32"))
POSITION_Z = float(os.getenv("THAW_THERMAL_Z", "-18"))
CONNECT = os.getenv("THAW_THERMAL_CONNECT", "1") == "1"
OPTIMIZE = os.getenv("THAW_THERMAL_OPTIMIZE", "1") == "1"
OUT.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(BASE))
accepted = set(bpy.context.scene.objects)
bpy.ops.import_scene.gltf(filepath=str(RAW))
added = [obj for obj in bpy.context.scene.objects if obj not in accepted]
meshes = [obj for obj in added if obj.type == "MESH"]
if len(meshes) != 1:
    raise RuntimeError(f"Expected one source mesh; found {len(meshes)}")

plant = meshes[0]
plant.name = "concept-reconstructed thermal condenser trial"
plant.parent = None
plant.matrix_world.identity()
points = [vert.co for vert in plant.data.vertices]
low = Vector(tuple(min(point[axis] for point in points) for axis in range(3)))
high = Vector(tuple(max(point[axis] for point in points) for axis in range(3)))
mid = (low + high) * 0.5
scale = WIDTH / max(high.x - low.x, high.y - low.y)
turn = Matrix.Rotation(radians(YAW), 3, "Z")
position = Vector((POSITION_X, POSITION_Z, -0.4))
for vert in plant.data.vertices:
    local = Vector(((vert.co.x - mid.x) * scale,
                    (vert.co.y - mid.y) * scale,
                    (vert.co.z - low.z) * scale))
    vert.co = turn @ local + position
plant.data.update()
if OPTIMIZE:
    bpy.context.view_layer.objects.active = plant
    bpy.ops.object.select_all(action="DESELECT")
    plant.select_set(True)
    decimate = plant.modifiers.new("screen-scale source reduction", "DECIMATE")
    decimate.ratio = 0.36
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    source_images = {
        node.image for material in plant.data.materials if material.use_nodes
        for node in material.node_tree.nodes
        if node.type == "TEX_IMAGE" and node.image is not None
    }
    for source_image in source_images:
        if source_image.size[0] > 512 or source_image.size[1] > 512:
            source_image.scale(512, 512)

# Remove empty import roots; the transformed mesh has its own world placement.
for obj in added:
    if obj is not plant:
        bpy.data.objects.remove(obj, do_unlink=True)


def block(name, x, y, z, sx, sy, sz, material, angle=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, z, y))
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = (sx, sz, sy)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.z = angle
    obj.data.materials.append(material)
    bevel = obj.modifiers.new("machined edge", "BEVEL")
    bevel.width = min(0.17, sx * 0.06, sy * 0.2, sz * 0.06)
    bevel.segments = 2
    obj.modifiers.new("face normals", "WEIGHTED_NORMAL")
    return obj


def pipe(name, start, end, radius, material):
    a = Vector((start[0], start[2], start[1]))
    b = Vector((end[0], end[2], end[1]))
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius,
                                       depth=(b - a).length,
                                       location=(a + b) * 0.5)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(material)
    return obj


if CONNECT:
    metal = bpy.data.materials["salt worn blue enamel"]
    graphite = bpy.data.materials["warm graphite"]
    copper = bpy.data.materials["weathered copper"]
    edge = bpy.data.materials["abraded galvanized edge"]
    amber = bpy.data.materials["thermal amber"]
    ivory = bpy.data.materials["salt worn ivory cladding"]
    # A genuine route from the accepted circular habitat to the generated
    # condenser: one walkable deck and two prominent insulated return lines.
    start = (8.0, -5.0)
    finish = (29.0, -18.8)
    dx, dz = finish[0] - start[0], finish[1] - start[1]
    length = hypot(dx, dz)
    angle = atan2(dz, dx)
    mid_x, mid_z = (start[0] + finish[0]) * 0.5, (start[1] + finish[1]) * 0.5
    block("shared hab to condenser catwalk", mid_x, 2.45, mid_z,
          length + 1.4, 0.70, 5.1, graphite, angle)
    for fraction in (0.22, 0.48, 0.74):
        x = start[0] + dx * fraction
        z = start[1] + dz * fraction
        block(f"catwalk pale grate {fraction}", x, 2.86, z,
              0.42, 0.10, 4.7, edge, angle)
    nx, nz = -dz / length, dx / length
    for side in (-1, 1):
        a = (start[0] + nx * 2.5 * side, 4.05,
             start[1] + nz * 2.5 * side)
        b = (finish[0] + nx * 2.5 * side, 4.05,
             finish[1] + nz * 2.5 * side)
        pipe(f"catwalk continuous copper guard {side}", a, b, 0.20, copper)
        for fraction in (0.0, 0.34, 0.68, 1.0):
            x = a[0] + (b[0] - a[0]) * fraction
            z = a[2] + (b[2] - a[2]) * fraction
            pipe(f"catwalk guard upright {side} {fraction}",
                 (x, 2.8, z), (x, 4.05, z), 0.14, edge)
    for index, height in enumerate((6.3, 8.8)):
        points = [(8.0, height, -3.6), (14.5, height + 1.1, -5.8),
                  (21.0, height + 0.2, -10.7),
                  (28.5, height + 0.2, -16.0)]
        for section, (a, b) in enumerate(zip(points, points[1:])):
            pipe(f"condenser occupied return {index} {section}",
                 a, b, 0.92 if index == 0 else 0.70,
                 copper if index == 0 else metal)
    # This occupied pressure threshold is deliberately at the junction, not
    # on the Cinder access route or over the S1 operating ring.
    block("joined pressure vestibule blue shell", 26.8, 3.5, -18.2,
          7.3, 6.5, 7.1, metal)
    block("joined vestibule weathered roof", 26.8, 6.96, -18.2,
          8.4, 0.65, 8.0, ivory)
    block("joined vestibule deep doorway", 26.8, 3.1, -22.05,
          4.5, 5.6, 0.48, graphite)
    block("joined vestibule luminous interior", 26.8, 3.1, -22.38,
          3.2, 4.2, 0.16, amber)
    block("joined vestibule split pressure leaf", 26.8, 2.8, -22.55,
          2.35, 3.8, 0.12, metal)
    for x in (23.3, 30.3):
        block(f"joined vestibule worn flank {x}", x, 3.4, -22.12,
              0.55, 5.8, 0.45, copper)
    block("joined threshold landing", 26.8, 0.75, -23.7,
          7.6, 0.65, 3.8, graphite)
    block("joined threshold safety lip", 26.8, 1.09, -25.42,
          7.2, 0.15, 0.36, edge)
    pipe("vestibule warm work lamp", (26.8, 7.2, -22.6),
         (26.8, 8.2, -22.6), 0.36, amber)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(
    filepath=str(OUT), export_format="GLB", use_selection=True,
    export_image_format="AUTO", export_copyright=(
        "Original Thaw concept; local MIT TRELLIS.2 source trial"),
)
print("EXPORTED", OUT, OUT.stat().st_size,
      "TRIANGLES", sum(len(face.vertices) - 2 for face in plant.data.polygons),
      "HEIGHT", round((high.z - low.z) * scale, 2))
