#!/usr/bin/env python3
"""Rasterize the viewer's SVG art sources and pack them into one atlas.

Sources: thaw-viewer/art-src/<group>/<name>.svg, drawn at 2x (a 48 px
source is a 24 px sprite on screen), and the vendored Kenney CC0 files in
thaw-viewer/art-src/kenney/*.png (128 px "Retina" PNGs), recolored here to
the art palette (`recolor_kit`). Everything is packed at DENSITY times the
authored size (SVGs rasterized with resvg --zoom, Kenney PNGs as they are,
taken as 2x of a 64 px authored size), so sprites stay sharp when the
follow camera grows the art up to 3x. Output, committed so building the
viewer needs no art tools:
    thaw-viewer/assets/art/atlas.png   RGBA8, power-of-two sides
    thaw-viewer/assets/art/atlas.json  {"size": [w, h], "density": d,
                                        "regions": {"<group>/<name>": [x, y, w, h]}}

Rasterizing uses resvg, pinned: `cargo install resvg --version 0.45.1
--locked`. Packing uses Pillow (in requirements-dev.txt). The output is
deterministic: the same sources give the same bytes.

UI sources are separate (art-src/ui/, left out of the art atlas):
    art-src/ui/icons/<name>.svg  single-color icons drawn in white so the
        HUD tints them; packed in UI_ICONS order into a fixed grid of
        UI_CELL px cells at thaw-viewer/assets/ui/icons.png, with the
        order in icons.json (the viewer's `ui::icons` test checks it)
    art-src/ui/frames/<name>.svg  small HUD shapes (cargo pips, marker
        diamonds), rasterized one to one to thaw-viewer/assets/ui/frames/
    thaw-viewer/assets/ui/frost.png  the glass panels' tileable frost, made
        here from a seeded noise (`frost_texture`)

--import-sprite SPRITE.svg replaces art-src/ui/icons from an SVG sprite
of <symbol id="i-<name>"> elements drawn in currentColor, the format of
the HUD mockups, so a chosen mockup's icon set drops in with one command.
Icons the sprite lacks keep their current source.

Usage:
    python tools/viewer/build_atlas.py [--resvg PATH] [--check]
    python tools/viewer/build_atlas.py --import-sprite SPRITE.svg

--check rebuilds into a temporary directory and fails when the committed
atlas differs, so a source edit without a rebuild is caught.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "thaw-viewer" / "art-src"
OUT = ROOT / "thaw-viewer" / "assets" / "art"
RESVG_VERSION = "0.45.1"
PAD = 2
# Atlas pixels per authored pixel.
DENSITY = 2
KIT = SRC / "kenney"
UI_SRC = SRC / "ui"
UI_OUT = ROOT / "thaw-viewer" / "assets" / "ui"
# Icon cell size in the UI atlas; icons are authored on a 32 px canvas.
UI_CELL = 64
UI_COLUMNS = 8
# The UI icon order, which is the viewer's `UiIcon` enum order.
UI_ICONS = [
    "thermal", "power", "biofilter", "energy", "cargo", "cryo", "xeno", "ore",
    "move", "gather", "process", "deposit", "repel", "message", "wait", "grazer",
    "stalker", "leviathan", "station", "integrity", "eye", "alert", "surveyor",
    "engineer", "biologist", "map", "clock", "pin", "radio", "play", "pause",
    "store", "take", "give", "note", "claim", "release", "share",
]

# The art palette the Kenney kit is recolored to (docs/reboot/art_design.md
# section 1.1): neutral greys to a cool steel ramp, the kit's orange to
# station amber, its blue to the power lane and its green to the biofilter
# lane. Values are sRGB.
STEEL_DARK = (24, 30, 40)
STEEL_LIGHT = (196, 208, 220)
AMBER_DARK = (122, 70, 26)
AMBER_LIGHT = (255, 196, 120)
POWER = (92, 200, 255)
BIOFILTER = (186, 142, 255)


def rasterize(resvg: str, svg: Path, png: Path) -> None:
    subprocess.run([resvg, "--zoom", str(DENSITY), str(svg), str(png)], check=True)


def recolor_kit(im: Image.Image) -> Image.Image:
    """Map a Kenney sprite onto the art palette, keeping its shading and
    alpha: each pixel's lightness picks a point on the ramp of its hue
    family (neutral, orange, blue, green)."""
    im = im.convert("RGBA")
    raw = im.tobytes()
    out = bytearray()
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i : i + 4]
        h, l, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        deg = h * 360
        if sat < 0.22 or l < 0.08:
            lo, hi = STEEL_DARK, STEEL_LIGHT
        elif deg < 50 or deg > 330:
            lo, hi = AMBER_DARK, AMBER_LIGHT
        elif 170 <= deg <= 260:
            lo, hi = (12, 34, 52), POWER
        else:
            lo, hi = (30, 22, 50), BIOFILTER
        t = min(1.0, max(0.0, l))
        out.extend(round(lo[k] + (hi[k] - lo[k]) * t) for k in range(3))
        out.append(a)
    return Image.frombytes("RGBA", im.size, bytes(out))


def pack(images: dict[str, Image.Image]) -> tuple[Image.Image, dict[str, list[int]]]:
    """Shelf packing, tallest first, names breaking ties; power-of-two
    sides, the smallest width from 256 up that fits."""
    order = sorted(images, key=lambda k: (-images[k].height, -images[k].width, k))
    width = 256
    while True:
        x = y = shelf = 0
        rects: dict[str, list[int]] = {}
        for key in order:
            im = images[key]
            if x + im.width + PAD > width:
                x, y, shelf = 0, y + shelf + PAD, 0
            rects[key] = [x, y, im.width, im.height]
            x += im.width + PAD
            shelf = max(shelf, im.height)
        height = y + shelf
        if height <= width or width >= 2048:
            break
        width *= 2
    side = 1
    while side < height:
        side *= 2
    atlas = Image.new("RGBA", (width, side), (0, 0, 0, 0))
    for key, (rx, ry, _, _) in rects.items():
        atlas.paste(images[key], (rx, ry))
    return atlas, rects


def build(resvg: str, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    images: dict[str, Image.Image] = {}
    with tempfile.TemporaryDirectory() as tmp:
        for svg in sorted(p for p in SRC.rglob("*.svg") if UI_SRC not in p.parents):
            key = svg.relative_to(SRC).with_suffix("").as_posix()
            png = Path(tmp) / (key.replace("/", "__") + ".png")
            rasterize(resvg, svg, png)
            images[key] = Image.open(png).convert("RGBA")
            images[key].load()
    for png in sorted(KIT.glob("*.png")):
        key = png.relative_to(SRC).with_suffix("").as_posix()
        images[key] = recolor_kit(Image.open(png))
    atlas, rects = pack(images)
    atlas.save(out / "atlas.png", optimize=True)
    (out / "atlas.json").write_text(
        json.dumps(
            {"size": list(atlas.size), "density": DENSITY, "regions": rects},
            indent=1,
            sort_keys=True,
        )
        + "\n"
    )
    print(f"{len(rects)} regions, atlas {atlas.size[0]}x{atlas.size[1]}, "
          f"{(out / 'atlas.png').stat().st_size / 1e3:.0f} kB", file=sys.stderr)


def build_ui(resvg: str, out: Path) -> None:
    """The HUD's icon grid and its 9-slice frames."""
    (out / "frames").mkdir(parents=True, exist_ok=True)
    rows = -(-len(UI_ICONS) // UI_COLUMNS)
    grid = Image.new("RGBA", (UI_COLUMNS * UI_CELL, rows * UI_CELL), (0, 0, 0, 0))
    with tempfile.TemporaryDirectory() as tmp:
        for i, name in enumerate(UI_ICONS):
            png = Path(tmp) / f"{name}.png"
            subprocess.run(
                [resvg, "-w", str(UI_CELL), "-h", str(UI_CELL),
                 str(UI_SRC / "icons" / f"{name}.svg"), str(png)],
                check=True,
            )
            im = Image.open(png).convert("RGBA")
            grid.paste(im, ((i % UI_COLUMNS) * UI_CELL, (i // UI_COLUMNS) * UI_CELL))
        for svg in sorted((UI_SRC / "frames").glob("*.svg")):
            subprocess.run([resvg, str(svg), str(out / "frames" / f"{svg.stem}.png")], check=True)
    grid.save(out / "icons.png", optimize=True)
    frost_texture().save(out / "frost.png", optimize=True)
    (out / "icons.json").write_text(
        json.dumps({"cell": UI_CELL, "columns": UI_COLUMNS, "icons": UI_ICONS}, indent=1)
        + "\n"
    )


def frost_texture(size: int = 256, seed: int = 29) -> Image.Image:
    """White frost on transparency, tileable, drawn 1:1: a fine grain of
    1 to 3 px, very low in contrast, and a few thin diagonal streaks. No
    cloudy wash, which read as 40-80 px blotches, and no single-pixel
    speckle, which read as TV static. Alpha at most .06, mean about .02.
    Deterministic."""
    import random

    from PIL import ImageFilter

    rng = random.Random(seed)
    # Draw on a 3x3 tile so the blurs wrap, then keep the middle tile.
    big = Image.new("L", (size * 3, size * 3), 0)
    px = big.load()
    # The grain: random values blurred just under 1 px, so each fleck is
    # 1 to 3 px across.
    grain = [[rng.random() for _ in range(size)] for _ in range(size)]
    for x in range(size):
        for y in range(size):
            v = int(grain[x][y] * 70)
            for tx in range(3):
                for ty in range(3):
                    px[x + tx * size, y + ty * size] = v
    big = big.filter(ImageFilter.GaussianBlur(0.9))
    px = big.load()
    # A few thin streaks, brighter than the grain, fading at both ends.
    for _ in range(8):
        x0, y0 = rng.random() * size, rng.random() * size
        length = rng.uniform(30, 90)
        strength = rng.uniform(40, 90)
        for t in range(int(length)):
            fade = 1.0 - abs(2.0 * t / length - 1.0)
            x = int(x0 + t * 0.94) % size
            y = int(y0 - t * 0.34) % size
            for tx in range(3):
                for ty in range(3):
                    px[x + tx * size, y + ty * size] = min(
                        255, px[x + tx * size, y + ty * size] + int(strength * fade)
                    )
    big = big.filter(ImageFilter.GaussianBlur(0.6))
    tile = big.crop((size, size, size * 2, size * 2))
    # Scale so the brightest fleck is alpha .06; the grain sits near .02.
    peak = max(tile.getdata()) or 1
    alpha = tile.point(lambda v: round(v / peak * 0.06 * 255))
    im = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    im.putalpha(alpha)
    return im


def import_sprite(sprite: Path) -> int:
    """Write art-src/ui/icons/<name>.svg from a mockup sprite, in white."""
    text = sprite.read_text()
    style = re.search(r"<style>(.*?)</style>", text, re.S)
    accent = ""
    if style and (m := re.search(r"\.a\{([^}]*)\}", style.group(1))):
        accent = m.group(1).replace("currentColor", "#ffffff")
    found = {}
    for m in re.finditer(r'<symbol id="i-([\w-]+)"([^>]*)>(.*?)</symbol>', text, re.S):
        found[m.group(1)] = (m.group(2), m.group(3))
    aliases = {
        "xeno": ["xeno", "xenoflora"],
        "biofilter": ["biofilter", "bio"],
        "alert": ["alert", "warn"],
    }
    missing = []
    (UI_SRC / "icons").mkdir(parents=True, exist_ok=True)
    for name in UI_ICONS:
        key = next((k for k in aliases.get(name, [name]) if k in found), None)
        if key is None:
            # A sprite may cover only part of the set; the rest stay.
            if not (UI_SRC / "icons" / f"{name}.svg").exists():
                missing.append(name)
            continue
        attrs, body = found[key]
        attrs = attrs.replace("currentColor", "#ffffff")
        body = body.replace("currentColor", "#ffffff")
        body = re.sub(r'class="a"', f'style="{accent}"', body)
        (UI_SRC / "icons" / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"{attrs}>'
            f"{body}</svg>\n"
        )
    if missing:
        print(f"sprite has no icon for: {', '.join(missing)}", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--resvg", default=shutil.which("resvg") or "resvg")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--import-sprite", type=Path)
    args = parser.parse_args(argv)
    if args.import_sprite:
        return import_sprite(args.import_sprite)
    version = subprocess.run([args.resvg, "--version"], capture_output=True, text=True)
    if version.stdout.strip() != RESVG_VERSION:
        print(f"resvg {version.stdout.strip()!r}, pinned {RESVG_VERSION}: "
              f"cargo install resvg --version {RESVG_VERSION} --locked", file=sys.stderr)
        return 2
    if not args.check:
        build(args.resvg, OUT)
        build_ui(args.resvg, UI_OUT)
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        build(args.resvg, Path(tmp))
        build_ui(args.resvg, Path(tmp) / "ui")
        pairs = [(Path(tmp) / n, OUT / n) for n in ("atlas.png", "atlas.json")]
        pairs += [
            (Path(tmp) / "ui" / n, UI_OUT / n) for n in ("icons.png", "icons.json", "frost.png")
        ]
        pairs += [
            (f, UI_OUT / "frames" / f.name) for f in sorted((Path(tmp) / "ui" / "frames").glob("*.png"))
        ]
        for fresh, committed in pairs:
            if not committed.exists() or fresh.read_bytes() != committed.read_bytes():
                print(f"{committed.name} is stale: run tools/viewer/build_atlas.py", file=sys.stderr)
                return 1
    print("atlas up to date", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
