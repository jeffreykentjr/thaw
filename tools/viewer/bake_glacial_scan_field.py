"""Bake a small public terrain relief field from Poly Haven rock_face_01.

The source scan by Dario Barresi is CC0:
https://polyhaven.com/a/rock_face_01 and https://polyhaven.com/license
This is a top-view height projection of its 1K mesh, not a rendered decal.
The game stretches the relief over the public Rime/Glass pressure face and
samples the same resulting height for ground triangles, actor feet and routes.
Run with Blender 5.2.1: blender --background --python tools/viewer/bake_glacial_scan_field.py
"""
from __future__ import annotations

from collections import deque
import hashlib
from pathlib import Path
from urllib.request import urlretrieve

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / '.art-local/source_rock_face_01'
OUTPUT = ROOT / 'thaw-viewer/assets/mesh/rock_face_01_relief_64.bin'
SOURCE = {
    'rock_face_01_1k.gltf': (
        'https://dl.polyhaven.org/file/ph-assets/Models/gltf/1k/rock_face_01/rock_face_01_1k.gltf',
        'b4855bc7e841a17a94332561a9b301c0',
    ),
    'rock_face_01.bin': (
        'https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/rock_face_01/rock_face_01.bin',
        '06caed23e725af568b64f8cbee210c1c',
    ),
    'textures/rock_face_01_diff_1k.jpg': (
        'https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/rock_face_01/rock_face_01_diff_1k.jpg',
        '98ee9f024a6383d7e6cab44ed41e1f15',
    ),
    'textures/rock_face_01_arm_1k.jpg': (
        'https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/rock_face_01/rock_face_01_arm_1k.jpg',
        '5799e7f5546350576b87bf67c34fb49f',
    ),
    'textures/rock_face_01_nor_gl_1k.jpg': (
        'https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/rock_face_01/rock_face_01_nor_gl_1k.jpg',
        '46e01f5c3b8ac4463aeef2b4c61d1cd4',
    ),
}

for name, (url, expected) in SOURCE.items():
    path = CACHE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        urlretrieve(url, path)
    actual = hashlib.md5(path.read_bytes()).hexdigest()
    if actual != expected:
        raise RuntimeError(f'{name} MD5 {actual} differs from {expected}')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(CACHE / 'rock_face_01_1k.gltf'))
rock = next(obj for obj in bpy.context.scene.objects if obj.type == 'MESH')
size = 64
values = [None] * (size * size)
for y in range(size):
    for x in range(size):
        px = -2.14 + (x + .5) / size * 4.97
        py = -.37 + (y + .5) / size * 3.85
        hit, point, _normal, _index = rock.ray_cast(Vector((px, py, 10.0)), Vector((0, 0, -1)), distance=20.0)
        if hit:
            values[y * size + x] = max(0.0, min(3.55, point.z))

# The scan boundary is not a rectangle. Extend nearest measured relief into
# empty cells; the runtime field fades the whole rectangle at its edges.
queue = deque(i for i, value in enumerate(values) if value is not None)
while queue:
    i = queue.popleft()
    x, y = i % size, i // size
    for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if 0 <= xx < size and 0 <= yy < size and values[yy * size + xx] is None:
            values[yy * size + xx] = values[i]
            queue.append(yy * size + xx)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
# Remove the scan's broad tilt. The public glacier already supplies the
# pressure-front slope; this field contributes only its eroded relief.
OUTPUT.write_bytes(bytes(
    round(max(0.0, min(1.0, .5 + (value / 3.55 - (i // size + .5) / size) * 1.35)) * 255)
    for i, value in enumerate(values)
))
print('Wrote', OUTPUT, OUTPUT.stat().st_size, 'bytes; source MD5s verified')
