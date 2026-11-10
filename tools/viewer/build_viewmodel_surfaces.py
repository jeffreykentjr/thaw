#!/usr/bin/env python3
"""Repaint the first-person hand and instrument with readable surface tiles.

The field forearm and instrument carry one small tile set per material
(`procedural_surfaces.py`), flat enough that at arm's length the sleeve,
glove and tool read as plain color. This replaces those embedded images, in
place, with tiles that carry a form at the scale the eye sees them:

- fabric: quilted insulation, stitched in rings along the loft, over a
  ripstop weave (sleeve, glove fabric, seam binding);
- rubber: a knurled diamond grip, worn paler on its crowns;
- metal: lathe-turned brushing with a few fine scratches;
- ceramic: a smooth glaze with faint crazing and handling wear.

Only image bytes change: meshes, UVs, hinge nodes and material factors stay
as authored, so the suit role enamel still tints the sleeve.

    .venv/bin/python tools/viewer/build_viewmodel_surfaces.py \
        [--out-dir thaw-viewer/assets/mesh] [--sheet OUT.png]
"""

from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimize_glb_png import pack_glb, unpack_glb

ROOT = Path(__file__).resolve().parents[2]
MESH = ROOT / "thaw-viewer/assets/mesh"
FILES = ("thaw_field_forearm.glb", "thaw_field_instrument.glb")
PROFILE = {
    "insulated role enamel": "fabric",
    "reinforced graphite fabric": "fabric",
    "woven seam binding": "fabric",
    "grip rubber": "rubber",
    "titanium alloy": "metal",
    "ivory ceramic": "ceramic",
}
SIZE = {"fabric": 512, "rubber": 256, "metal": 256, "ceramic": 256}


def tileable_noise(size, lowest, highest, seed, stretch=(1, 1)):
    """Seamless noise from whole-number harmonics with fixed phases."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[:size, :size].astype(float) / size * 2.0 * np.pi
    out = np.zeros((size, size))
    for _ in range(28):
        fx = int(rng.integers(lowest, highest + 1)) * stretch[0] * rng.choice((-1, 1))
        fy = int(rng.integers(lowest, highest + 1)) * stretch[1]
        amplitude = 1.0 / max(abs(fx) / stretch[0], abs(fy) / stretch[1], 1.0)
        out += amplitude * np.sin(fx * x + fy * y + rng.uniform(0.0, 2.0 * np.pi))
    out -= out.min()
    return out / out.max()


def fabric(size):
    v, u = np.mgrid[:size, :size].astype(float) / size
    # Two quilted channels a tile along the loft, stitched between.
    channel = np.abs(np.sin(np.pi * 2.0 * v))
    puff = channel**0.45
    stitch_row = np.exp(-((channel / 0.035) ** 2))
    stitches = stitch_row * (0.5 + 0.5 * np.sign(np.sin(2.0 * np.pi * 36.0 * u)))
    # Ripstop: a fine weave with a heavier thread every sixth pick.
    weave = 0.5 * np.sin(2.0 * np.pi * 72.0 * u) * np.sin(2.0 * np.pi * 72.0 * v)
    rip = np.maximum(
        np.exp(-((np.sin(np.pi * 12.0 * u) / 0.10) ** 2)),
        np.exp(-((np.sin(np.pi * 12.0 * v) / 0.10) ** 2)),
    )
    wear = tileable_noise(size, 1, 4, 11)
    height = 1.0 * puff + 0.03 * weave + 0.022 * rip - 0.10 * stitches
    color = 0.88 + 0.09 * puff - 0.28 * stitch_row * (1.0 - 0.6 * stitches) + 0.02 * rip
    color += 0.03 * weave + 0.08 * (wear - 0.5)
    rough = 0.80 - 0.10 * puff + 0.10 * stitch_row + 0.05 * (wear - 0.5)
    return height, color, rough, 0.0, 6.5


def rubber(size):
    v, u = np.mgrid[:size, :size].astype(float) / size
    a = np.abs(np.sin(np.pi * 26.0 * (u + v)))
    b = np.abs(np.sin(np.pi * 26.0 * (u - v)))
    crown = np.minimum(a, b) ** 0.6
    scuff = tileable_noise(size, 1, 5, 23)
    height = crown
    color = 0.76 + 0.24 * crown + 0.10 * (scuff - 0.5)
    rough = 0.93 - 0.20 * crown * (0.4 + 0.6 * scuff)
    return height, color, rough, 0.0, 2.2


def metal(size):
    brushed = tileable_noise(size, 1, 3, 37, stretch=(1, 24))
    fine = tileable_noise(size, 2, 6, 41, stretch=(1, 60))
    blotch = tileable_noise(size, 1, 3, 43)
    v, u = np.mgrid[:size, :size].astype(float) / size
    rng = np.random.default_rng(47)
    scratch = np.zeros((size, size))
    for _ in range(9):
        slope = rng.uniform(-0.25, 0.25)
        offset = rng.uniform(0.0, 1.0)
        line = np.abs(((v - offset - slope * u + 0.5) % 1.0) - 0.5)
        scratch = np.maximum(scratch, np.exp(-((line / 0.0035) ** 2)) * rng.uniform(0.4, 1.0))
    height = 0.55 * brushed + 0.45 * fine - 0.5 * scratch
    color = 0.80 + 0.14 * brushed + 0.08 * (blotch - 0.5) + 0.10 * scratch
    rough = 0.30 + 0.16 * fine + 0.12 * (blotch - 0.5) + 0.2 * scratch
    return height, color, rough, 0.9, 1.6


def ceramic(size):
    wear = tileable_noise(size, 1, 4, 53)
    cells = tileable_noise(size, 3, 7, 59)
    craze = np.exp(-((np.abs(cells - 0.5) / 0.012) ** 2))
    speck = tileable_noise(size, 10, 24, 61)
    height = 0.25 * wear - 0.35 * craze
    color = 0.93 + 0.07 * (wear - 0.5) - 0.12 * craze - 0.05 * (speck > 0.8)
    rough = 0.30 + 0.20 * (wear - 0.5) + 0.25 * craze
    return height, color, rough, 0.0, 0.9


BUILDERS = {"fabric": fabric, "rubber": rubber, "metal": metal, "ceramic": ceramic}


def tiles(profile):
    size = SIZE[profile]
    height, color, rough, metallic, relief = BUILDERS[profile](size)
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 0.5 * size / 256.0
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 0.5 * size / 256.0
    normal = np.dstack((-dx * relief, -dy * relief, np.ones_like(height)))
    normal /= np.linalg.norm(normal, axis=2)[..., None]
    color = np.clip(color, 0.0, 1.0)
    rough = np.clip(rough, 0.05, 1.0)
    return {
        "base": np.repeat((color[..., None] * 255).round().astype(np.uint8), 3, axis=2),
        "normal": ((normal * 0.5 + 0.5) * 255).round().astype(np.uint8),
        "orm": np.dstack(
            (np.full_like(rough, 255), rough * 255, np.full_like(rough, metallic * 255))
        ).round().astype(np.uint8),
    }


def png(pixels):
    out = BytesIO()
    Image.fromarray(pixels).save(out, format="PNG", optimize=True)
    return out.getvalue()


def repaint(data):
    document, binary = unpack_glb(data)
    cache = {}
    replace = {}
    for material in document["materials"]:
        profile = PROFILE.get(material.get("name", ""))
        if profile is None:
            continue
        if profile not in cache:
            cache[profile] = {k: png(v) for k, v in tiles(profile).items()}
        pbr = material["pbrMetallicRoughness"]
        for channel, texture in (
            ("base", pbr["baseColorTexture"]),
            ("orm", pbr["metallicRoughnessTexture"]),
            ("normal", material["normalTexture"]),
        ):
            image = document["images"][document["textures"][texture["index"]]["source"]]
            replace[image["bufferView"]] = cache[profile][channel]
    # Lay every view out again, with the repainted images in place.
    rebuilt = bytearray()
    for index, view in enumerate(document["bufferViews"]):
        start = view.get("byteOffset", 0)
        chunk = replace.get(index, binary[start : start + view["byteLength"]])
        rebuilt.extend(b"\0" * (-len(rebuilt) % 4))
        view["byteOffset"] = len(rebuilt)
        view["byteLength"] = len(chunk)
        rebuilt.extend(chunk)
    document["buffers"][0]["byteLength"] = len(rebuilt) + (-len(rebuilt) % 4)
    return pack_glb(document, bytes(rebuilt))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=MESH)
    parser.add_argument("--sheet", type=Path, help="write the base and normal tiles side by side")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        out = repaint((MESH / name).read_bytes())
        (args.out_dir / name).write_bytes(out)
        print(f"{name}: {len(out)} bytes")
    if args.sheet:
        sheet = Image.new("RGB", (4 * 256, 2 * 256))
        for k, profile in enumerate(BUILDERS):
            made = tiles(profile)
            for row, channel in enumerate(("base", "normal")):
                sheet.paste(Image.fromarray(made[channel]).resize((256, 256)), (k * 256, row * 256))
        sheet.save(args.sheet)


main()
