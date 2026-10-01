"""Build a node-scale cryo outcrop with a clear sampling center.

Run with Blender 5.2 or newer:
  blender --background --python tools/viewer/build_cryo_outcrop.py

All geometry and materials are authored here. The GLB is committed so normal
viewer builds never require Blender. Coordinates are in viewer world units.
"""

from __future__ import annotations

import math
from pathlib import Path
import random

import bpy


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer" / "assets" / "mesh" / "thaw_cryo_outcrop.glb"
RNG = random.Random(1947)

bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, rgb, roughness=0.68, emission=0.0):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1.0)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return material


STONE = mat("warm grey fractured bedrock", (0.27, 0.27, 0.25), 0.94)
STONE_LIGHT = mat("salt dusted bedrock", (0.43, 0.43, 0.38), 0.91)
SNOW = mat("wind packed snow", (0.73, 0.81, 0.79), 0.94)
ICE_DARK = mat("deep green blue ice", (0.09, 0.29, 0.35), 0.40)
ICE_BODY = mat("sea glass ice", (0.23, 0.52, 0.58), 0.34)
ICE_FACE = mat("fresh fracture face", (0.58, 0.80, 0.76), 0.29)
ICE_EDGE = mat("chalk frost edge", (0.82, 0.87, 0.75), 0.72)
CORE = mat("mineral seam", (0.71, 0.56, 0.30), 0.62, 0.16)
MATERIALS = [STONE, STONE_LIGHT, SNOW, ICE_DARK, ICE_BODY, ICE_FACE, ICE_EDGE, CORE]


def mesh_obj(name, vertices, faces, material_indices):
    # Blender is Z up; the exported glTF and viewer are Y up.
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, z, y) for x, y, z in vertices], [], faces)
    mesh.materials.clear()
    for material in MATERIALS:
        mesh.materials.append(material)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for polygon, index in zip(mesh.polygons, material_indices):
        polygon.material_index = index
        polygon.use_smooth = False
    return obj


def ring_mound(name, radii, heights, aspect=0.84, seed=0, center=(0.0, 0.0)):
    sectors = 24
    vertices = []
    for ring, (radius, height) in enumerate(zip(radii, heights)):
        for sector in range(sectors):
            angle = sector * math.tau / sectors
            jitter = math.sin(angle * 7 + seed) * 0.055 + math.sin(angle * 13 - seed) * 0.028
            r = radius * (1 + jitter)
            y = height + math.sin(angle * 9 + ring * 1.2 + seed) * 0.14
            vertices.append((center[0] + math.cos(angle) * r, y, center[1] + math.sin(angle) * r * aspect))
    faces, indices = [], []
    for ring in range(len(radii) - 1):
        for sector in range(sectors):
            a = ring * sectors + sector
            b = ring * sectors + (sector + 1) % sectors
            c = (ring + 1) * sectors + sector
            d = (ring + 1) * sectors + (sector + 1) % sectors
            faces.extend([(a, b, c), (b, d, c)])
            index = (1 if (sector + ring * 3) % 6 == 0 else 0) if ring > 0 else 2
            indices.extend([index, index])
    return mesh_obj(name, vertices, faces, indices)


def blade(name, center, width, depth, height, yaw, lean, salt):
    sides = 7
    cx, cz = center
    vertices = []
    levels = [(0.2, 1.05), (0.24 * height, 1.0), (0.66 * height, 0.79), (0.89 * height, 0.46)]
    for layer, (y, scale) in enumerate(levels):
        for side in range(sides):
            a = yaw + math.tau * side / sides
            warp = 1 + 0.11 * math.sin(side * 8.3 + salt * 1.7)
            dx = math.cos(a) * width * scale * warp
            dz = math.sin(a) * depth * scale * warp
            vertices.append((cx + dx + lean[0] * y / height, y, cz + dz + lean[1] * y / height))
    vertices.append((cx + lean[0] * 1.2, height, cz + lean[1] * 1.2))
    faces = []
    indices = []
    for layer in range(len(levels) - 1):
        for side in range(sides):
            a = layer * sides + side
            b = layer * sides + (side + 1) % sides
            c = (layer + 1) * sides + side
            d = (layer + 1) * sides + (side + 1) % sides
            # Offset the facet diagonals from level to level to avoid a
            # perfectly regular prism silhouette.
            if (side + layer) % 2:
                faces.extend([(a, b, d), (a, d, c)])
            else:
                faces.extend([(a, b, c), (b, d, c)])
            color = (3, 4, 5, 4, 6, 5, 4)[(side + salt + layer) % 7]
            indices.extend([color, color])
    tip = len(vertices) - 1
    for side in range(sides):
        faces.append(((len(levels) - 1) * sides + side, (len(levels) - 1) * sides + (side + 1) % sides, tip))
        indices.append(5 if side % 3 else 6)
    return mesh_obj(name, vertices, faces, indices)


for side in (-1, 1):
    ring_mound(
        f"fractured rock bank {side}",
        [0.6, 3.5, 7.5, 11.5, 12.5],
        [0.42, 0.55, 0.68, 0.35, 0.03],
        0.30,
        2 + side,
        (0.0, side * 8.2),
    )
    ring_mound(
        f"snow trapped against rock {side}",
        [2.0, 6.0, 10.2, 12.5],
        [0.57, 0.73, 0.49, 0.09],
        0.28,
        5 + side,
        (0.0, side * 8.2),
    )

# The crystals stand on both sides of an 8 m clear corridor through the
# playable node. The wider sheared plates read as ice rather than cones.
formations = [
    ((-8.3, -7.8), 2.2, 1.5, 9.4, 0.18, (-1.0, -1.0)),
    ((-2.7, -8.4), 2.5, 1.5, 11.6, 0.47, (-0.4, -1.1)),
    ((4.1, -8.1), 1.9, 1.5, 7.6, 1.14, (0.8, -0.7)),
    ((9.1, -7.0), 2.2, 1.6, 10.2, 1.85, (1.0, -0.8)),
    ((-8.2, 7.2), 2.1, 1.4, 8.4, 2.47, (-1.2, 0.8)),
    ((-2.4, 8.8), 2.6, 1.8, 12.0, 2.98, (-0.6, 1.0)),
    ((4.7, 8.6), 2.3, 1.5, 9.2, 4.23, (0.7, 1.1)),
    ((9.3, 7.0), 1.5, 1.2, 6.2, 5.10, (1.0, 0.8)),
]
for index, args in enumerate(formations):
    blade(f"sheared glacier blade {index:02d}", *args, index)

# Low fracture chips make the visible material continue into the ground.
for index in range(26):
    angle = index * 2.39996 + RNG.uniform(-0.2, 0.2)
    radius = RNG.uniform(4.2, 11.4)
    if abs(math.sin(angle) * radius * 0.84) < 4.6:
        continue
    blade(
        f"debris shard {index:02d}",
        (math.cos(angle) * radius, math.sin(angle) * radius * 0.84),
        RNG.uniform(0.38, 0.95),
        RNG.uniform(0.35, 0.75),
        RNG.uniform(0.9, 2.6),
        angle,
        (math.cos(angle) * 0.4, math.sin(angle) * 0.4),
        index + 17,
    )

# A low exposed mineral seam gives the playable node a focal point, while
# staying off the traversed centerline.
for index, x in enumerate((-2.5, -0.8, 1.2, 3.0)):
    vertices = [
        (x - 0.7, 0.35, 5.0),
        (x + 0.5, 0.33, 5.2),
        (x + 0.8, 0.62 + index * 0.08, 6.5),
        (x - 0.4, 0.48, 6.4),
        (x + 0.2, 0.78, 5.7),
    ]
    mesh_obj(f"exposed seam {index:02d}", vertices, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [7, 5, 7, 5])

OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_image_format="AUTO")
print(f"Wrote {OUT} with {sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')} triangles")
