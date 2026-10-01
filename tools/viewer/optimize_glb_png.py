"""Losslessly repack embedded PNGs after Blender's GLB export.

Run with the repository virtual environment's Python:

    .venv/bin/python tools/viewer/optimize_glb_png.py thaw-viewer/assets/mesh/*.glb

Only PNG IDAT streams and their buffer offsets change. Original PNG color and
source metadata remain in place; mesh, animation, material, and scene bytes
are checked before a GLB is replaced. Requires Pillow from requirements-dev.
"""

from __future__ import annotations

import copy
from io import BytesIO
import json
from pathlib import Path
import struct
import sys

from PIL import Image


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def chunks(data: bytes) -> list[tuple[bytes, bytes]]:
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("embedded image is not a PNG")
    result = []
    at = len(PNG_SIGNATURE)
    while at < len(data):
        if at + 12 > len(data):
            raise ValueError("truncated PNG chunk")
        size, kind = struct.unpack_from(">I4s", data, at)
        end = at + 12 + size
        if end > len(data):
            raise ValueError("truncated PNG chunk payload")
        result.append((kind, data[at:end]))
        at = end
    if not result or result[-1][0] != b"IEND":
        raise ValueError("PNG has no terminal IEND")
    return result


def reencode_png(data: bytes) -> bytes:
    source_chunks = chunks(data)
    source = Image.open(BytesIO(data))
    output = BytesIO()
    source.save(output, format="PNG", optimize=True, compress_level=9)
    encoded = output.getvalue()
    encoded_chunks = chunks(encoded)
    if source_chunks[0][1] != encoded_chunks[0][1]:
        raise ValueError("PNG image header changed")
    idat = [payload for kind, payload in encoded_chunks if kind == b"IDAT"]
    if not idat:
        raise ValueError("optimized PNG has no IDAT")
    result = bytearray(PNG_SIGNATURE)
    replaced = False
    for kind, payload in source_chunks:
        if kind == b"IDAT":
            if not replaced:
                result.extend(b"".join(idat))
                replaced = True
        else:
            result.extend(payload)
    if not replaced:
        raise ValueError("source PNG has no IDAT")
    final = bytes(result)
    if Image.open(BytesIO(final)).tobytes() != source.tobytes():
        raise ValueError("decoded PNG pixels changed")
    if [(kind, payload) for kind, payload in chunks(final) if kind != b"IDAT"] != [
        (kind, payload) for kind, payload in source_chunks if kind != b"IDAT"
    ]:
        raise ValueError("PNG metadata changed")
    return final if len(final) < len(data) else data


def unpack_glb(data: bytes) -> tuple[dict, bytes]:
    if len(data) < 28 or data[:4] != b"glTF" or struct.unpack_from("<I", data, 4)[0] != 2:
        raise ValueError("expected GLB 2.0")
    if struct.unpack_from("<I", data, 8)[0] != len(data):
        raise ValueError("GLB header length differs from file length")
    json_len, json_type = struct.unpack_from("<I4s", data, 12)
    bin_header = 20 + json_len
    if json_type != b"JSON" or bin_header + 8 > len(data):
        raise ValueError("expected JSON then BIN chunks")
    bin_len, bin_type = struct.unpack_from("<I4s", data, bin_header)
    if bin_type != b"BIN\0" or bin_header + 8 + bin_len != len(data):
        raise ValueError("unexpected GLB chunk layout")
    return json.loads(data[20:bin_header]), data[bin_header + 8:]


def pack_glb(document: dict, binary: bytes) -> bytes:
    json_bytes = json.dumps(document, separators=(",", ":"), ensure_ascii=False).encode()
    json_bytes += b" " * (-len(json_bytes) % 4)
    binary += b"\0" * (-len(binary) % 4)
    total = 12 + 8 + len(json_bytes) + 8 + len(binary)
    return (struct.pack("<4sII", b"glTF", 2, total)
            + struct.pack("<I4s", len(json_bytes), b"JSON") + json_bytes
            + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def repack_glb(data: bytes) -> tuple[bytes, int]:
    old_document, binary_bytes = unpack_glb(data)
    document = copy.deepcopy(old_document)
    binary = bytearray(binary_bytes)
    views = document.get("bufferViews", [])
    images = document.get("images", [])
    accessor_views = {
        view
        for accessor in document.get("accessors", [])
        for view in (
            accessor.get("bufferView"),
            accessor.get("sparse", {}).get("indices", {}).get("bufferView"),
            accessor.get("sparse", {}).get("values", {}).get("bufferView"),
        )
        if view is not None
    }
    image_views = set()
    replacements = []
    for image in images:
        if image.get("mimeType") != "image/png" or "bufferView" not in image:
            continue
        index = image["bufferView"]
        if index in accessor_views:
            raise ValueError("embedded PNG shares a mesh or animation buffer view")
        if index in image_views:
            continue
        image_views.add(index)
        view = views[index]
        if view.get("buffer", 0) != 0:
            raise ValueError("embedded PNG uses nonzero buffer")
        start = view.get("byteOffset", 0)
        end = start + view["byteLength"]
        if start % 4 or end > len(binary):
            raise ValueError("invalid embedded PNG buffer view")
        original = bytes(binary[start:end])
        optimized = reencode_png(original)
        if len(optimized) < len(original):
            replacements.append((start, end, index, optimized))

    for start, end, index, optimized in sorted(replacements, reverse=True):
        padded_end = end + (-end % 4)
        for other_index, view in enumerate(views):
            if other_index == index:
                continue
            other_start = view.get("byteOffset", 0)
            other_end = other_start + view["byteLength"]
            if other_start < padded_end and other_end > start:
                raise ValueError("PNG buffer view overlaps another view")
        replacement = optimized + b"\0" * (-len(optimized) % 4)
        delta = len(replacement) - (padded_end - start)
        binary[start:padded_end] = replacement
        views[index]["byteLength"] = len(optimized)
        for other_index, view in enumerate(views):
            if other_index != index and view.get("byteOffset", 0) >= padded_end:
                view["byteOffset"] = view.get("byteOffset", 0) + delta

    if not replacements:
        return data, 0
    document["buffers"][0]["byteLength"] = len(binary)
    result = pack_glb(document, bytes(binary))
    after, after_binary = unpack_glb(result)
    old_structure = copy.deepcopy(old_document)
    new_structure = copy.deepcopy(after)
    for structure in (old_structure, new_structure):
        structure["buffers"][0].pop("byteLength")
        for view in structure["bufferViews"]:
            view.pop("byteOffset", None)
            view.pop("byteLength", None)
    if old_structure != new_structure:
        raise ValueError("glTF scene, mesh, material, or animation structure changed")
    for index, view in enumerate(views):
        old_view = old_document["bufferViews"][index]
        old_start = old_view.get("byteOffset", 0)
        new_start = view.get("byteOffset", 0)
        before_bytes = binary_bytes[old_start:old_start + old_view["byteLength"]]
        after_bytes = after_binary[new_start:new_start + view["byteLength"]]
        if index in image_views:
            before_image = Image.open(BytesIO(before_bytes))
            after_image = Image.open(BytesIO(after_bytes))
            if (before_image.size != after_image.size or
                    before_image.mode != after_image.mode or
                    before_image.tobytes() != after_image.tobytes()):
                raise ValueError("decoded embedded PNG changed")
            before_metadata = [(kind, payload) for kind, payload in chunks(before_bytes)
                               if kind != b"IDAT"]
            after_metadata = [(kind, payload) for kind, payload in chunks(after_bytes)
                              if kind != b"IDAT"]
            if before_metadata != after_metadata:
                raise ValueError("embedded PNG metadata changed")
        elif before_bytes != after_bytes:
            raise ValueError("nonimage buffer view changed")
    return result, len(replacements)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for arg in sys.argv[1:]:
        path = Path(arg)
        before = path.read_bytes()
        after, count = repack_glb(before)
        if after != before:
            path.write_bytes(after)
        print(f"{path}: {len(before)} -> {len(after)} bytes; {count} optimized PNGs")


if __name__ == "__main__":
    main()
