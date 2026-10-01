"""Canonicalize opaque GLB triangle order after Blender export.

Blender's triangulation of UV spheres can emit equivalent triangles in a
different order between processes. Sorting cyclic rotations preserves each
triangle's winding and makes an authored GLB byte-stable across rebuilds.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import struct
import subprocess


COMPONENT_FORMAT = {5121: "B", 5123: "H", 5125: "I"}


def canonicalize_triangle_indices(path: Path) -> None:
    payload = bytearray(path.read_bytes())
    if payload[:4] != b"glTF" or struct.unpack_from("<I", payload, 4)[0] != 2:
        raise ValueError(f"not a GLB 2.0 file: {path}")
    json_size, json_type = struct.unpack_from("<I4s", payload, 12)
    if json_type != b"JSON":
        raise ValueError(f"GLB has no JSON chunk: {path}")
    document = json.loads(payload[20:20 + json_size])
    binary_start = 20 + json_size + 8
    if payload[binary_start - 4:binary_start] != b"BIN\0":
        raise ValueError(f"GLB has no binary chunk: {path}")

    for mesh in document.get("meshes", []):
        for primitive in mesh.get("primitives", []):
            if primitive.get("mode", 4) != 4 or "indices" not in primitive:
                continue
            accessor = document["accessors"][primitive["indices"]]
            count = accessor["count"]
            if count % 3:
                raise ValueError(f"triangle index count is not divisible by three: {mesh['name']}")
            code = COMPONENT_FORMAT[accessor["componentType"]]
            width = struct.calcsize("<" + code)
            view = document["bufferViews"][accessor["bufferView"]]
            stride = view.get("byteStride", width)
            start = binary_start + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
            indices = [struct.unpack_from("<" + code, payload, start + i * stride)[0] for i in range(count)]
            triangles = []
            for i in range(0, count, 3):
                triangle = indices[i:i + 3]
                first = triangle.index(min(triangle))
                triangles.append(tuple(triangle[first:] + triangle[:first]))
            triangles.sort()
            for i, index in enumerate(value for triangle in triangles for value in triangle):
                struct.pack_into("<" + code, payload, start + i * stride, index)

    path.write_bytes(payload)


def optimize_embedded_pngs(path: Path) -> None:
    """Run the lossless PNG stage with the repository's Python environment."""
    root = Path(__file__).resolve().parents[2]
    python = os.environ.get("THAW_ASSET_PYTHON", str(root / ".venv/bin/python"))
    subprocess.run(
        [python, str(Path(__file__).with_name("optimize_glb_png.py")), str(path)],
        check=True,
    )


if __name__ == "__main__":
    import sys

    for filename in sys.argv[1:]:
        canonicalize_triangle_indices(Path(filename))
