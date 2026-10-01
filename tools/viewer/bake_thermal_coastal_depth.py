"""Bake Coastal Cliff 01 frontal depth for a clean Vent side mesh.

Run with Blender 5.2.1 in background mode. The source was verified and
downloaded by build_thermal_coastal_face.py. Output is a little-endian float32
grid, row-major bottom to top, containing the scan's front depth in meters.
This is a source-derived *interior* relief donor, never an asset perimeter.
"""

from __future__ import annotations

import math
import struct
import subprocess
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "thaw-viewer/target/polyhaven/thermal_coastal_cliff_01/coastal_cliff_01_1k.gltf"
OUTPUT = ROOT / "thaw-viewer/assets/mesh/coastal_thermal_depth_128x48.bin"
PREVIEW = ROOT / ".art-local/vent-cinder/coastal_depth_preview.pgm"
ALBEDO = ROOT / "thaw-viewer/assets/materials/coastal_thermal_projected_512x192.png"
WIDTH, HEIGHT = 128, 48
X_MIN, X_MAX = -43.0, 45.0
Z_MIN, Z_MAX = 0.15, 9.35


if not SOURCE.exists():
    raise RuntimeError("Run build_thermal_coastal_face.py to verify and cache the source first")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
if len(meshes) != 1:
    raise RuntimeError(f"Expected one scan mesh, got {len(meshes)}")
obj = meshes[0]
obj.rotation_mode = "XYZ"
matrix = obj.matrix_world
inverse = matrix.inverted()
normal_matrix = matrix.to_3x3().inverted().transposed()
bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
ray_direction = (inverse.to_3x3() @ Vector((0.0, 1.0, 0.0))).normalized()


def front_hit(x: float, z: float):
    start = inverse @ Vector((x, -12.0, z))
    return bvh.ray_cast(start, ray_direction, 30.0)

grid = []
hits = 0
for row in range(HEIGHT):
    z = Z_MIN + (row + 0.5) * (Z_MAX - Z_MIN) / HEIGHT
    values = []
    for col in range(WIDTH):
        x = X_MIN + (col + 0.5) * (X_MAX - X_MIN) / WIDTH
        hit, normal, face, _ = front_hit(x, z)
        if hit is None or face is None:
            values.append(math.nan)
            continue
        world_hit = matrix @ hit
        front_normal = (normal_matrix @ normal).normalized()
        if front_normal.y > -0.08:
            # A back-facing fold is still usable as depth, but not an edge.
            pass
        values.append(-world_hit.y)
        hits += 1
    grid.append(values)

# Fill isolated scan holes from the nearest sampled neighbor. The generated
# side mesh's authored perimeter is independent of these values.
known = [(row, col) for row in range(HEIGHT) for col in range(WIDTH)
         if not math.isnan(grid[row][col])]
if hits < WIDTH * HEIGHT * 0.72:
    raise RuntimeError(f"Insufficient front-surface coverage: {hits}/{WIDTH * HEIGHT}")
for row in range(HEIGHT):
    for col in range(WIDTH):
        if not math.isnan(grid[row][col]):
            continue
        nearest = min(known, key=lambda at: (at[0] - row) ** 2 * 4 + (at[1] - col) ** 2)
        grid[row][col] = grid[nearest[0]][nearest[1]]

values = [value for row in grid for value in row]
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_bytes(struct.pack("<" + "f" * len(values), *values))
low, high = min(values), max(values)
PREVIEW.parent.mkdir(parents=True, exist_ok=True)
with PREVIEW.open("wb") as output:
    output.write(f"P5\n{WIDTH} {HEIGHT}\n255\n".encode())
    output.write(bytes(round((value - low) / (high - low) * 255) for value in values))
print(f"COASTAL_DEPTH coverage={hits}/{WIDTH * HEIGHT} depth={low:.3f}..{high:.3f}m bytes={OUTPUT.stat().st_size}")

# Reproject the scan's own diffuse onto the same clean rectangle. Its native UV
# atlas does not tile on a new mesh. Geometry and color are independently
# editable, while the original open scan and its crop edges are absent.
image = bpy.data.images.load(
    str(SOURCE.parent / "textures/coastal_cliff_01_diff_1k.jpg"), check_existing=False
)
pixels = image.pixels[:]
image_width, image_height = image.size
uv_layer = obj.data.uv_layers.active.data


def color_at(hit: Vector, face: int) -> tuple[int, int, int]:
    polygon = obj.data.polygons[face]
    if len(polygon.vertices) != 3:
        raise RuntimeError("Source is not triangulated")
    verts = [obj.data.vertices[index].co for index in polygon.vertices]
    a, b, c = verts
    v0, v1, v2 = b - a, c - a, hit - a
    d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
    d20, d21 = v2.dot(v0), v2.dot(v1)
    denom = d00 * d11 - d01 * d01
    if abs(denom) < 1e-12:
        return (80, 80, 80)
    w1 = (d11 * d20 - d01 * d21) / denom
    w2 = (d00 * d21 - d01 * d20) / denom
    weights = (1.0 - w1 - w2, w1, w2)
    uv = sum((uv_layer[polygon.loop_start + i].uv * weight for i, weight in enumerate(weights)), Vector((0, 0)))
    col = max(0, min(image_width - 1, round(uv.x * (image_width - 1))))
    row = max(0, min(image_height - 1, round(uv.y * (image_height - 1))))
    at = (row * image_width + col) * 4
    return tuple(round(max(0.0, min(1.0, pixels[at + i])) * 255) for i in range(3))


color_width, color_height = 512, 192
color_rows = []
color_hits = 0
for row in range(color_height):
    z = Z_MIN + (row + 0.5) * (Z_MAX - Z_MIN) / color_height
    colors = []
    for col in range(color_width):
        x = X_MIN + (col + 0.5) * (X_MAX - X_MIN) / color_width
        hit, _, face, _ = front_hit(x, z)
        if hit is None or face is None:
            colors.append(None)
            continue
        colors.append(color_at(hit, face))
        color_hits += 1
    known_columns = [col for col, color in enumerate(colors) if color is not None]
    if not known_columns:
        raise RuntimeError(f"No scan color along row {row}")
    for col, color in enumerate(colors):
        if color is None:
            nearest = min(known_columns, key=lambda valid: abs(valid - col))
            colors[col] = colors[nearest]
    color_rows.append(colors)

ppm = PREVIEW.with_name("coastal_projected_source.ppm")
with ppm.open("wb") as output:
    output.write(f"P6\n{color_width} {color_height}\n255\n".encode())
    output.write(bytes(channel for row in color_rows for color in row for channel in color))
ALBEDO.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(
    ["magick", str(ppm), "-colorspace", "Gray", "-fill", "#615a53",
     "-colorize", "23%", "-evaluate", "multiply", "0.82", str(ALBEDO)],
    check=True,
)
print(f"COASTAL_ALBEDO coverage={color_hits}/{color_width * color_height} bytes={ALBEDO.stat().st_size}")
