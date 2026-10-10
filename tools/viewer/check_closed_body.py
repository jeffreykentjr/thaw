"""Check an optional embedded body without changing its source rig or equipment."""

import argparse
import copy
import hashlib
import json
from pathlib import Path

from author_closed_suit import read_suit, require, require_closed_embedded_surface
from optimize_glb_png import unpack_glb


def preserved_rig(source, candidate):
    original, binary, node, _, _, _ = read_suit(source)
    revised, revised_binary = unpack_glb(Path(candidate).read_bytes())
    require(revised_binary[: len(binary)] == binary, "original binary prefix changed")
    require(
        len(revised.get("buffers", [])) == 1
        and not revised["buffers"][0].get("uri")
        and revised["buffers"][0]["byteLength"] == len(revised_binary),
        "one complete embedded candidate buffer required",
    )
    normalized = copy.deepcopy(revised)
    for field in ("accessors", "bufferViews"):
        require(
            normalized.get(field, [])[: len(original[field])] == original[field],
            f"original {field} changed",
        )
        normalized[field] = original[field]
    normalized["buffers"] = original["buffers"]
    mesh = node["mesh"]
    require(
        len(normalized.get("meshes", [])) == len(original["meshes"])
        and len(normalized["meshes"][mesh].get("primitives", [])) == 1,
        "original mesh ownership or body primitive count changed",
    )
    body = normalized["meshes"][mesh]["primitives"][0]
    original_body = original["meshes"][mesh]["primitives"][0]
    for field in ("attributes", "indices"):
        require(field in body, f"candidate body missing {field}")
        body[field] = original_body[field]
    require(
        normalized == original,
        "rig, clips, equipment, materials, transforms or body ownership changed",
    )
    return {
        "source_sha256": hashlib.sha256(Path(source).read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(Path(candidate).read_bytes()).hexdigest(),
        "original_binary_prefix_bytes": len(binary),
        "preserved_rig_clips_equipment_and_document": True,
        "new_body_node": node.get("name"),
        "limits": "Document and binary preservation only; static and posed body checks are separate.",
    }


def check_body(source, candidate, triangle_cap):
    original_indices = read_suit(source)[4]
    require(0 < triangle_cap <= len(original_indices) // 3, "finite source body triangle cap required")
    report = preserved_rig(source, candidate)
    _, _, _, fields, indices, names = read_suit(candidate)
    require(len(indices) // 3 <= triangle_cap, "candidate exceeds body triangle cap")
    surface = require_closed_embedded_surface(
        fields["POSITION"].astype(float), indices.reshape(-1, 3)
    )
    report.update(
        vertices=len(fields["POSITION"]),
        triangles=len(indices) // 3,
        actual_joint_palette_count=len(names),
        raw_surface=surface,
        limits="Optional raw embedded body with preserved source rig and clips. New triangle IDs; posed support, hardware, contact, normal-speed animation, renderer and art acceptance remain open.",
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--triangle-cap", type=int, default=8_000)
    args = parser.parse_args()
    print(json.dumps(check_body(args.source, args.candidate, args.triangle_cap), indent=2))


if __name__ == "__main__":
    main()
