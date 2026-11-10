#!/usr/bin/env python3
"""Paint the scientists' attached equipment in place: panels, slats, screens.

Run with the repository Python (NumPy and Pillow; no Blender), after
`paint_suits.py`:

    .venv/bin/python tools/viewer/paint_gear.py IN.glb OUT.glb [--sheet S.png]

The surveyor's survey head, neck, telemetry rack and forearm scanner and the
biologist's carrier, vessels and shoulder shield are bevelled boxes and
cylinders that shipped as one flat factor color each. This keeps every
part's geometry, skin, node and mesh (the equipment tests hold those), moves
each part's own UV chart into one tile of a shared 2k atlas, and paints the
tile from the texel's position on the part:

- worn, lighter bevels and a darker underside on every part;
- an inset panel line with corner bolts on the broad faces;
- cooling slats on the rack and carrier sides, bellows ribs on the neck;
- a dark glass readout with bars on the telemetry and carrier faces and the
  forearm units, a lens with a ring and one glint on the sensor face;
- graduation ticks, a role label and a dirty foot on the sealed vessels.

It writes a base-color atlas and an occlusion-roughness-metallic atlas
(glass is glossy, bolts and alloy are metal, enamel and ceramic are not) and
binds them to one new material, `<role> gear paint`. No image source.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimize_glb_png import pack_glb, unpack_glb  # noqa: E402
from paint_suits import WIDTH, band, dilate, png, rasterize, read, smooth, to_srgb  # noqa: E402

SIZE = 2048
GRID = 4
PAD = 10
GLASS = (0.008, 0.012, 0.018)
BOLT = (0.42, 0.43, 0.43)
AMBER = (1.0, 0.45, 0.10)
CYAN = (0.28, 0.76, 1.0)
GRIME = (0.16, 0.12, 0.08)


def mix(color, mask, tone):
    tone = np.asarray(tone, dtype=np.float32)
    return color * (1.0 - mask[..., None]) + tone * mask[..., None]


def hash01(a, b=0.0):
    return np.modf(np.abs(np.sin(a * 127.1 + b * 311.7) * 43758.5453))[0]


def paint_part(name, kind, base, position, normal, lo, hi):
    """Base color (linear), roughness and metallic for one part's texels."""
    half = np.maximum((hi - lo) / 2.0, 1e-4)
    q = (position - (lo + hi) / 2.0) / half
    axis = np.argmax(np.abs(normal), axis=-1)
    # In-face coordinates s, t (each -1 to 1) and their half sizes in meters.
    pick = np.array([[2, 1], [0, 2], [0, 1]])
    s = np.take_along_axis(q, pick[axis][..., :1], axis=-1)[..., 0]
    t = np.take_along_axis(q, pick[axis][..., 1:], axis=-1)[..., 0]
    hs, ht = half[pick[axis][..., 0]], half[pick[axis][..., 1]]
    inset = np.minimum((1.0 - np.abs(s)) * hs, (1.0 - np.abs(t)) * ht)
    flat = smooth(0.80, 0.97, np.abs(normal).max(axis=-1))
    side = (axis == 0) & (flat > 0.5)
    front = (axis == 2) & (normal[..., 2] > 0) & (flat > 0.5)
    back = (axis == 2) & (normal[..., 2] < 0) & (flat > 0.5)
    y = position[..., 1]
    x = position[..., 0]

    role = kind == "enamel"
    color = np.broadcast_to(np.asarray(base, dtype=np.float32), position.shape).copy()
    rough = np.full(position.shape[:-1], {"enamel": 0.42, "graphite": 0.62, "alloy": 0.4, "ceramic": 0.55}[kind],
                    dtype=np.float32)
    metal = np.full(position.shape[:-1], 0.85 if kind == "alloy" else 0.0, dtype=np.float32)
    # A darker underside and a broad, soft value drift so no face is one tone.
    drift = 0.9 + 0.1 * (q[..., 1] * 0.5 + 0.5) + 0.05 * np.sin(x * 37.0 + y * 23.0 + position[..., 2] * 31.0)
    color *= drift[..., None]

    cylinder = "vessel" in name
    if cylinder:
        angle = np.arctan2(q[..., 2], q[..., 0])
        wall = np.abs(normal[..., 1]) < 0.5
        if "band" in name or "boot" in name:
            ridge = 0.72 + 0.28 * (np.sin(q[..., 1] * np.pi * 3.0) > -0.3)
            color *= np.where(wall, ridge, 1.0)[..., None]
            stud = wall & (np.abs(np.sin(angle * 6.0)) > 0.985) & (np.abs(q[..., 1]) < 0.35)
            color = mix(color, stud.astype(np.float32), BOLT)
            metal = np.where(stud, 1.0, metal)
        else:
            tick = wall * band(-0.012, 0.012, np.sin(q[..., 1] * np.pi * 7.0), 0.01) * (np.sin(angle) < -0.2)
            tick = tick * (np.cos(angle * 1.0) > 0.55)
            color *= (1.0 - 0.6 * tick)[..., None]
            label = wall * band(-0.55, 0.25, q[..., 1], 0.02) * smooth(0.45, 0.5, -np.sin(angle - 0.9))
            color = mix(color, label * 0.9, (0.80, 0.77, 0.70))
            bars = label * (np.sin(q[..., 1] * np.pi * 9.0) > 0.3) * smooth(0.6, 0.65, -np.sin(angle - 0.9))
            color = mix(color, bars * 0.85, GLASS)
            foot = wall * (1.0 - smooth(-1.0, -0.45 + 0.25 * hash01(np.floor(angle * 5.0)), q[..., 1]))
            color = mix(color, foot * 0.55, GRIME)
            rough = rough + 0.3 * foot
            lid = (~wall).astype(np.float32) * band(0.35, 0.5, np.hypot(q[..., 0], q[..., 2]), 0.03)
            color *= (1.0 - 0.6 * lid)[..., None]
        return np.clip(color, 0.0, 1.0), np.clip(rough, 0.04, 1.0), metal

    broad = (np.minimum(hs, ht) > 0.045) & (flat > 0.5)
    # Inset panel line with corner bolts.
    line = np.exp(-((inset - 0.022) / 0.0035) ** 2) * broad
    color *= (1.0 - 0.62 * line)[..., None]
    rough = rough + 0.25 * line
    cs, ct = (np.abs(s) * hs - (hs - 0.022)), (np.abs(t) * ht - (ht - 0.022))
    bolt = (np.hypot(cs + 0.016, ct + 0.016) < 0.0075) & broad & (np.minimum(hs, ht) > 0.07)
    shade = (np.hypot(cs + 0.014, ct + 0.018) < 0.0105) & broad & (np.minimum(hs, ht) > 0.07) & ~bolt
    color *= (1.0 - 0.5 * shade)[..., None]
    color = mix(color, bolt.astype(np.float32), BOLT)
    metal = np.where(bolt, 1.0, metal)
    rough = np.where(bolt, 0.3, rough)

    if "rack" in name or "sample carrier" in name:
        # Cooling slats down both sides, latches and a role stripe on the back.
        slat = side * (np.sin(y * (2.0 * np.pi / 0.038)) > 0.25) * (inset > 0.035)
        color *= (1.0 - 0.7 * slat)[..., None]
        rough = rough + 0.2 * slat
        for cx in (-0.6, 0.6):
            latch = back * band(cx - 0.16, cx + 0.16, s, 0.01) * band(0.52, 0.80, t, 0.01)
            color = mix(color, latch, BOLT)
            metal = metal * (1.0 - latch) + 0.9 * latch
            rough = rough * (1.0 - latch) + 0.35 * latch
        grip = back * band(-0.5, 0.5, s, 0.01) * band(-0.72, -0.60, t, 0.01)
        color = mix(color, grip * 0.8, (0.35, 0.36, 0.37))
    if "neck" in name:
        rib = 0.5 + 0.5 * np.sin(y * (2.0 * np.pi / 0.034))
        color *= (0.55 + 0.45 * smooth(0.25, 0.75, rib))[..., None]
        rough = rough + 0.2 * (1.0 - rib)
    if "survey head" in name or "shoulder shield" in name:
        # Side vents, a dark stripe across the top and a pale id block.
        vent = side * (np.sin(position[..., 2] * (2.0 * np.pi / 0.03)) > 0.3) * band(-0.45, 0.45, t, 0.02) \
            * band(-0.6, 0.6, s, 0.02)
        color = mix(color, vent * 0.85, GLASS)
        top = (axis == 1) & (normal[..., 1] > 0) & (flat > 0.5)
        stripe = top * band(0.25, 0.48, s, 0.01)
        color = mix(color, stripe * 0.9, (0.03, 0.032, 0.036))
        block = top * band(-0.7, -0.35, s, 0.01) * band(-0.5, 0.5, t, 0.01)
        color = mix(color, block * 0.9, (0.80, 0.77, 0.70))
        dash = block * (np.sin(t * 9.0) > 0.2) * band(-0.62, -0.43, s, 0.01)
        color = mix(color, dash * 0.9, GLASS)
        grille = back * (np.sin(x * (2.0 * np.pi / 0.028)) > 0.2) * (inset > 0.035)
        color *= (1.0 - 0.7 * grille)[..., None]
    if "face" in name or "forearm" in name:
        # Dark glass with rows of readout bars; on the sensor face, a lens.
        big = (axis == np.argmin(half)) & (flat > 0.5) if "face" in name else ((axis == 1) & (flat > 0.5))
        glass = big * smooth(0.014, 0.02, inset) if "face" in name else big * smooth(0.03, 0.036, inset)
        color = mix(color, glass, GLASS)
        rough = rough * (1.0 - glass) + 0.1 * glass
        metal = metal * (1.0 - glass)
        long_s = hs >= ht
        u, v = np.where(long_s, s, t), np.where(long_s, t, s)
        if "sensor" in name:
            aspect = np.where(long_s, hs / ht, ht / hs)
            r = np.hypot((u + 0.45) * aspect, v)
            ring = glass * band(0.62, 0.8, r, 0.03)
            color = mix(color, ring, BOLT)
            metal = metal * (1.0 - ring) + ring
            iris = glass * (1.0 - smooth(0.3, 0.6, r))
            color = mix(color, iris * 0.9, (0.02, 0.07, 0.13))
            glint = glass * (np.hypot((u + 0.52) * aspect + 0.12, v - 0.22) < 0.13)
            color = mix(color, glint.astype(np.float32), (0.92, 0.96, 1.0))
            for cu, tone in ((0.35, AMBER), (0.6, CYAN)):
                dot = glass * (np.hypot((u - cu) * aspect, v) < 0.2)
                color = mix(color, dot.astype(np.float32), tone)
        else:
            rows = 5.0
            row = np.floor((v * 0.5 + 0.5) * rows)
            in_row = band(0.22, 0.78, (v * 0.5 + 0.5) * rows - row, 0.04)
            length = 0.25 + 0.6 * hash01(row, 3.0 + len(name))
            bar = glass * in_row * (u * 0.5 + 0.5 < length) * (u > -0.86) * (np.abs(v) < 0.86)
            tone = np.where((row % 3 == 0)[..., None], np.asarray(AMBER, dtype=np.float32),
                            np.where((row % 3 == 1)[..., None], np.asarray(CYAN, dtype=np.float32),
                                     np.asarray((0.85, 0.9, 0.8), dtype=np.float32)))
            color = color * (1.0 - bar[..., None]) + tone * bar[..., None] * 0.8

    # Worn bevels: lighter, and polished on metal.
    worn = (1.0 - flat) * (0.75 + 0.5 * hash01(np.floor(x * 140.0), np.floor(y * 140.0)))
    worn = np.clip(worn, 0.0, 1.0) * (0.32 if role else 0.2 if kind == "ceramic" else 0.12)
    edge = np.asarray(base, dtype=np.float32) * 0.4 + np.array((0.62, 0.62, 0.6), dtype=np.float32) * 0.6
    color = mix(color, worn, edge)
    rough = rough - 0.12 * worn * (metal > 0.5)
    return np.clip(color, 0.0, 1.0), np.clip(rough, 0.04, 1.0), np.clip(metal, 0.0, 1.0)


def kind_of(material_name):
    for key, kind in (("enamel", "enamel"), ("graphite", "graphite"), ("alloy", "alloy"), ("ceramic", "ceramic")):
        if key in material_name:
            return kind
    return "ceramic"


def repaint(data: bytes, sheet: Path | None = None) -> bytes:
    document, binary = unpack_glb(data)
    binary = bytearray(binary)
    parts = [(node["name"], document["meshes"][node["mesh"]]["primitives"][0])
             for node in document["nodes"]
             if "mesh" in node and node.get("name", "")[:3] in ("S0 ", "S2 ")]
    if not parts:
        raise ValueError("no attached equipment in this suit")
    if len(parts) > GRID * GRID:
        raise ValueError("more parts than atlas tiles")
    parts.sort(key=lambda item: item[0])
    materials = document["materials"]
    role_name = next(m["name"].split()[0] for m in materials if "enamel" in m.get("name", ""))
    if any(m.get("name") == f"{role_name} gear paint" for m in materials):
        raise ValueError("this equipment is already painted; start from the flat-colored source")
    tile = SIZE // GRID
    base = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    orm = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    covered = np.zeros((SIZE, SIZE), dtype=bool)
    views = document["bufferViews"]
    for index, (name, prim) in enumerate(parts):
        position = read(document, binary, prim["attributes"]["POSITION"])
        normal = read(document, binary, prim["attributes"]["NORMAL"])
        uv = read(document, binary, prim["attributes"]["TEXCOORD_0"])
        tris = read(document, binary, prim["indices"]).astype(np.int64).reshape(-1, 3)
        span = np.maximum(uv.max(axis=0) - uv.min(axis=0), 1e-6)
        origin = np.array([index % GRID, index // GRID], dtype=np.float32) * tile + PAD
        packed = ((uv - uv.min(axis=0)) / span.max() * (tile - 2 * PAD) + origin) / SIZE
        packed = packed.astype("<f4")
        acc = document["accessors"][prim["attributes"]["TEXCOORD_0"]]
        if acc["componentType"] != 5126:
            raise ValueError("expected float UVs")
        view = views[acc["bufferView"]]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride") or 8
        for i in range(acc["count"]):
            binary[start + i * stride:start + i * stride + 8] = packed[i].tobytes()
        if "min" in acc:
            acc["min"], acc["max"] = packed.min(axis=0).tolist(), packed.max(axis=0).tolist()
        maps, cover = rasterize(packed, tris, np.concatenate([position, normal], axis=1), SIZE)
        length = np.linalg.norm(maps[..., 3:], axis=-1, keepdims=True)
        source = materials[prim["material"]]
        factor = source["pbrMetallicRoughness"]["baseColorFactor"][:3]
        kind = kind_of(source.get("name", ""))
        if kind == "alloy":
            factor = [min(1.0, c * 2.2) for c in factor]
        color, rough, metal = paint_part(name, kind, factor, maps[..., :3], maps[..., 3:] / np.maximum(length, 1e-6),
                                         position.min(axis=0), position.max(axis=0))
        base[cover] = to_srgb(color)[cover]
        orm[cover] = np.stack([np.ones_like(rough), rough, metal], axis=-1)[cover]
        covered |= cover
    base = dilate(base, covered, 8)
    orm = dilate(orm, covered, 8)
    if sheet:
        from PIL import Image
        Image.fromarray((base * 255).astype(np.uint8)).save(sheet)

    images = document.setdefault("images", [])
    textures = document.setdefault("textures", [])
    payloads = []
    refs = []
    half = slice(None, None, 2)
    for label, array, colors in (("gear base", base, 256), ("gear orm", orm[half, half], 128)):
        views.append({"buffer": 0, "byteOffset": 0, "byteLength": 0})
        images.append({"bufferView": len(views) - 1, "mimeType": "image/png", "name": label})
        entry = {"source": len(images) - 1}
        if document.get("samplers"):
            entry["sampler"] = 0
        textures.append(entry)
        refs.append({"index": len(textures) - 1})
        payloads.append((len(views) - 1, png(array, colors)))
    materials.append({
        "name": f"{role_name} gear paint",
        "pbrMetallicRoughness": {"baseColorFactor": [1.0, 1.0, 1.0, 1.0], "baseColorTexture": refs[0],
                                 "metallicRoughnessTexture": refs[1], "roughnessFactor": 1.0,
                                 "metallicFactor": 1.0},
    })
    for _, prim in parts:
        prim["material"] = len(materials) - 1
    out = bytearray(binary)
    for view_index, chunk in payloads:
        out += b"\0" * (-len(out) % 4)
        views[view_index]["byteOffset"] = len(out)
        views[view_index]["byteLength"] = len(chunk)
        out += chunk
    out += b"\0" * (-len(out) % 4)
    document["buffers"][0]["byteLength"] = len(out)
    return pack_glb(document, bytes(out))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sheet", type=Path, help="also write the base-color atlas as a PNG")
    args = parser.parse_args()
    out = repaint(args.source.read_bytes(), args.sheet)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(out)
    print(f"wrote {args.output} ({len(out):,} bytes)")


if __name__ == "__main__":
    main()
