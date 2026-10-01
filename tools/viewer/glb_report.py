#!/usr/bin/env python3
"""Report the geometry and material contract of a binary glTF art candidate.

Usage: python tools/viewer/glb_report.py thaw-viewer/assets/mesh/thaw_grazer.glb
The JSON output is suitable for storing beside a visual review. This inspects
the file; the viewer capture remains the final check for appearance and scale.
"""

import argparse
import json
import math
import struct
from pathlib import Path


def read_glb(path: Path):
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError("expected a binary glTF (.glb) file")
    version, declared_length = struct.unpack_from("<II", data, 4)
    if version != 2 or declared_length != len(data):
        raise ValueError("invalid glTF version or file length")
    offset = 12
    chunks = []
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError("truncated GLB chunk header")
        length, kind = struct.unpack_from("<I4s", data, offset)
        offset += 8
        if offset + length > len(data):
            raise ValueError("truncated GLB chunk")
        chunks.append((kind, data[offset : offset + length]))
        offset += length
    if not chunks or chunks[0][0] != b"JSON":
        raise ValueError("first GLB chunk is not JSON")
    document = json.loads(chunks[0][1].decode("utf-8"))
    binary = next((chunk for kind, chunk in chunks if kind == b"BIN\x00"), b"")
    return document, binary, len(data)


IDENTITY = (1.0, 0.0, 0.0, 0.0,
            0.0, 1.0, 0.0, 0.0,
            0.0, 0.0, 1.0, 0.0,
            0.0, 0.0, 0.0, 1.0)


def multiply(a, b):
    # glTF matrices are column-major: result = a * b.
    return tuple(sum(a[k * 4 + row] * b[col * 4 + k] for k in range(4))
                 for col in range(4) for row in range(4))


def local_matrix(node):
    if "matrix" in node:
        return tuple(node["matrix"])
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    sx, sy, sz = node.get("scale", (1, 1, 1))
    tx, ty, tz = node.get("translation", (0, 0, 0))
    return (
        (1 - 2 * (y*y + z*z)) * sx, (2 * (x*y + z*w)) * sx,
        (2 * (x*z - y*w)) * sx, 0.0,
        (2 * (x*y - z*w)) * sy, (1 - 2 * (x*x + z*z)) * sy,
        (2 * (y*z + x*w)) * sy, 0.0,
        (2 * (x*z + y*w)) * sz, (2 * (y*z - x*w)) * sz,
        (1 - 2 * (x*x + y*y)) * sz, 0.0,
        tx, ty, tz, 1.0,
    )


def transform_point(matrix, point):
    x, y, z = point
    return tuple(matrix[row] * x + matrix[4 + row] * y +
                 matrix[8 + row] * z + matrix[12 + row] for row in range(3))


def primitive_triangles(primitive, accessors):
    mode = primitive.get("mode", 4)
    if mode not in (4, 5, 6):
        return 0
    accessor_index = primitive.get("indices", primitive.get("attributes", {}).get("POSITION"))
    if accessor_index is None:
        return 0
    count = accessors[accessor_index]["count"]
    return count // 3 if mode == 4 else max(0, count - 2)


def report(path: Path):
    doc, binary, file_bytes = read_glb(path)
    meshes = doc.get("meshes", [])
    accessors = doc.get("accessors", [])
    nodes = doc.get("nodes", [])
    materials = doc.get("materials", [])
    textures = doc.get("textures", [])
    images = doc.get("images", [])
    scene_index = doc.get("scene", 0)
    scenes = doc.get("scenes", [])
    roots = scenes[scene_index].get("nodes", []) if scenes else list(range(len(nodes)))
    scene_triangles = 0
    bounds_lo = [math.inf] * 3
    bounds_hi = [-math.inf] * 3
    missing_position_bounds = 0
    visited = set()

    def visit(index, parent):
        nonlocal scene_triangles, missing_position_bounds
        if index in visited:
            raise ValueError("node appears twice or node graph contains a cycle")
        visited.add(index)
        node = nodes[index]
        world = multiply(parent, local_matrix(node))
        if "mesh" in node:
            for primitive in meshes[node["mesh"]].get("primitives", []):
                scene_triangles += primitive_triangles(primitive, accessors)
                position_index = primitive.get("attributes", {}).get("POSITION")
                if position_index is None:
                    continue
                accessor = accessors[position_index]
                if "min" not in accessor or "max" not in accessor:
                    missing_position_bounds += 1
                    continue
                low, high = accessor["min"], accessor["max"]
                for x in (low[0], high[0]):
                    for y in (low[1], high[1]):
                        for z in (low[2], high[2]):
                            point = transform_point(world, (x, y, z))
                            for axis in range(3):
                                bounds_lo[axis] = min(bounds_lo[axis], point[axis])
                                bounds_hi[axis] = max(bounds_hi[axis], point[axis])
        for child in node.get("children", []):
            visit(child, world)

    for root in roots:
        visit(root, IDENTITY)

    primitive_report = []
    for mesh_index, mesh in enumerate(meshes):
        for primitive_index, primitive in enumerate(mesh.get("primitives", [])):
            attributes = primitive.get("attributes", {})
            position_index = attributes.get("POSITION")
            primitive_report.append({
                "mesh": mesh_index,
                "mesh_name": mesh.get("name"),
                "primitive": primitive_index,
                "triangles": primitive_triangles(primitive, accessors),
                "vertices": accessors[position_index]["count"] if position_index is not None else None,
                "material": primitive.get("material"),
                "attributes": sorted(attributes),
                "indexed": "indices" in primitive,
            })
    unique_triangles = sum(item["triangles"] for item in primitive_report)
    material_report = []
    for index, material in enumerate(materials):
        pbr = material.get("pbrMetallicRoughness", {})
        slots = {
            slot: value["index"]
            for slot, value in (
                ("baseColor", pbr.get("baseColorTexture")),
                ("metallicRoughness", pbr.get("metallicRoughnessTexture")),
                ("normal", material.get("normalTexture")),
                ("occlusion", material.get("occlusionTexture")),
                ("emissive", material.get("emissiveTexture")),
            ) if value is not None
        }
        material_report.append({
            "index": index,
            "name": material.get("name"),
            "alpha_mode": material.get("alphaMode", "OPAQUE"),
            "double_sided": material.get("doubleSided", False),
            "texture_slots": slots,
        })
    unresolved_texture_slots = []
    for material in material_report:
        for slot, texture_index in material["texture_slots"].items():
            if texture_index >= len(textures):
                unresolved_texture_slots.append(f"material {material['index']} {slot}: missing texture")
                continue
            texture = textures[texture_index]
            source = texture.get("source", texture.get("extensions", {})
                                 .get("KHR_texture_basisu", {}).get("source"))
            if source is None or source >= len(images):
                unresolved_texture_slots.append(f"material {material['index']} {slot}: missing image")
    image_report = []
    views = doc.get("bufferViews", [])
    for index, item in enumerate(images):
        view_index = item.get("bufferView")
        view = views[view_index] if view_index is not None else None
        image_report.append({
            "index": index,
            "name": item.get("name"),
            "mime_type": item.get("mimeType"),
            "uri": item.get("uri"),
            "embedded_bytes": view.get("byteLength") if view else None,
        })
    bounds = None if math.isinf(bounds_lo[0]) else {
        "min": [round(value, 5) for value in bounds_lo],
        "max": [round(value, 5) for value in bounds_hi],
        "size": [round(bounds_hi[i] - bounds_lo[i], 5) for i in range(3)],
    }
    return {
        "file": str(path), "file_bytes": file_bytes,
        "mesh_count": len(meshes), "node_count": len(nodes),
        "primitive_count": len(primitive_report), "primitives": primitive_report,
        "unique_triangles": unique_triangles, "scene_triangles": scene_triangles,
        "scene_bounds_gltf_units": bounds,
        "primitives_without_position_bounds": missing_position_bounds,
        "material_count": len(materials), "materials": material_report,
        "texture_count": len(textures), "images": image_report,
        "unresolved_texture_slots": unresolved_texture_slots,
        "animation_names": [a.get("name", f"animation_{i}")
                            for i, a in enumerate(doc.get("animations", []))],
        "skinned_node_count": sum("skin" in n for n in nodes),
        "extensions_required": doc.get("extensionsRequired", []),
        "embedded_binary_bytes": len(binary),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(args.glb), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
