#!/usr/bin/env python3
"""Build the Art v2 direction mockups (docs/reboot/art_design.md section 11).

Three composites at the viewer's default size (1440x860), each built from
real assets, over the map of the `art_fauna` fixture at tick 2000 (zone
positions, routes, nodes, scientists and fauna as the viewer draws them at
full-map zoom). The HUD panel and timeline are pasted from the viewer's own
screenshot of that frame, so only the map area is mocked.

- v2a: places, not points. The repository's own SVG art (the atlas), with
  each zone painted as a biome region (ice shelf, crystal field, vent field,
  moss hollow, flood lake) densely propped, worn trails and bigger figures.
- v2b: the same map built from Kenney's "RTS Pack: Sci-Fi" (CC0), recolored
  for ice: tiled ground, a station compound of the pack's structures, the
  pack's rocks, crystals and alien flora. The scientists and fauna stay the
  repository's own: the pack's astronauts are small top-down figures that
  turned into grey blocks when tinted, and the pack has no creatures.
- v2c: framing the action. v2b's kit with the camera at 1.8x on the
  station, Moss Hollow and Cinder Gap, figures at 60 px, weather that
  carries state (snow drift on frozen ground, steam over vents, a thaw haze
  round the station), and edge markers for the zones off screen.

The Kenney pack is downloaded into a cache directory (not the repository);
it is CC0 (its License.txt is printed). Nothing here is used by the viewer.

Usage:
    python tools/viewer/art_v2_mockups.py OUT_DIR [--cache DIR]
"""

from __future__ import annotations

import argparse
import io
import json
import math
import random
import urllib.request
import zipfile
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ATLAS = ROOT / "thaw-viewer" / "assets" / "art"
HUD_SHOT = ROOT / "docs" / "reboot" / "art_shots" / "look_fauna_2000.png"
KENNEY_URL = (
    "https://kenney.nl/media/pages/assets/sci-fi-rts/792bcb9cd5-1677693650/"
    "kenney_sci-fi-rts.zip"
)
W, H = 1440, 860
MAP_W, MAP_H = 1110, 772

# The art_fauna fixture at tick 2000, full-map zoom (screen px).
ZONES = {
    "Ember Flats": ((118, 117), "vent", ["ore", "flora"]),
    "Cinder Gap": ((234, 292), "flood", ["ore"]),
    "Kappa Station": ((467, 292), "station", []),
    "Rime Shelf": ((729, 205), "ice", ["crystal"]),
    "Glass Basin": ((991, 205), "crystal", ["crystal"]),
    "Moss Hollow": ((467, 555), "moss", ["flora", "crystal"]),
    "Vent Ridge": ((671, 700), "vent", ["ore"]),
}
ROUTES = [
    ("Ember Flats", "Cinder Gap"),
    ("Ember Flats", "Kappa Station"),
    ("Cinder Gap", "Kappa Station"),
    ("Kappa Station", "Rime Shelf"),
    ("Rime Shelf", "Glass Basin"),
    ("Kappa Station", "Moss Hollow"),
    ("Moss Hollow", "Vent Ridge"),
]
SCIENTISTS = [((455, 540), (247, 228, 99), 0), ((478, 300), (255, 111, 163), 1)]
GRAZERS = [(467, 380), (467, 392)]
LEVIATHAN = (671, 700)

SNOW = np.array([58, 74, 92])
SNOW_SHADOW = np.array([38, 50, 64])
SNOW_LIGHT = np.array([84, 100, 120])
SOIL = np.array([46, 36, 28])
MOSS = np.array([30, 70, 60])
BASALT = np.array([34, 34, 42])
ICE = np.array([150, 196, 222])
WATER = np.array([30, 78, 128])


# ---------------------------------------------------------------- helpers


def stable(text: str) -> int:
    """A seed from a name that is the same in every run (Python's hash of a
    string is not)."""
    return zlib.crc32(text.encode())


def noise(w: int, h: int, cell: int, seed: int) -> np.ndarray:
    """Smooth value noise in [0, 1], one random value per `cell` px."""
    rng = np.random.default_rng(seed)
    small = rng.random((h // cell + 2, w // cell + 2))
    im = Image.fromarray((small * 255).astype(np.uint8)).resize(
        ((w // cell + 2) * cell, (h // cell + 2) * cell), Image.BICUBIC
    )
    return np.asarray(im, dtype=np.float32)[:h, :w] / 255.0


def fbm(w: int, h: int, seed: int) -> np.ndarray:
    return (
        0.5 * noise(w, h, 96, seed)
        + 0.3 * noise(w, h, 32, seed + 1)
        + 0.2 * noise(w, h, 10, seed + 2)
    )


def blob(w: int, h: int, center, radius: float, seed: int, ry: float = 0.62) -> np.ndarray:
    """A soft irregular region round `center`, 1 inside and 0 outside."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (xx - center[0]) / radius
    dy = (yy - center[1]) / (radius * ry)
    d = np.sqrt(dx * dx + dy * dy)
    wobble = (noise(w, h, 28, seed) - 0.5) * 0.7 + (noise(w, h, 9, seed + 7) - 0.5) * 0.25
    return np.clip((1.0 - (d + wobble)) * 6.0, 0.0, 1.0)


def mix(base: np.ndarray, color, mask: np.ndarray) -> np.ndarray:
    m = mask[..., None]
    return base * (1 - m) + np.asarray(color, dtype=np.float32) * m


def to_image(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def tint(im: Image.Image, rgb, amount: float = 1.0) -> Image.Image:
    """Multiply the image's color by `rgb` (white art takes the color)."""
    a = np.asarray(im.convert("RGBA"), dtype=np.float32)
    col = np.asarray(rgb, dtype=np.float32) / 255.0
    a[..., :3] = a[..., :3] * (1 - amount) + a[..., :3] * col * amount
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def recolor(im: Image.Image, dark, light) -> Image.Image:
    """Map the image's luminance onto a dark-to-light ramp, keeping alpha."""
    a = np.asarray(im.convert("RGBA"), dtype=np.float32)
    lum = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]) / 255.0
    lo, hi = np.asarray(dark, np.float32), np.asarray(light, np.float32)
    a[..., :3] = lo + (hi - lo) * lum[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def put(canvas: Image.Image, im: Image.Image, foot, height: float, alpha: float = 1.0) -> None:
    """Paste `im` scaled to `height` px with its bottom center at `foot`."""
    im = im.crop(im.getbbox()) if im.getbbox() else im
    s = height / im.height
    im = im.resize((max(1, round(im.width * s)), max(1, round(height))), Image.LANCZOS)
    if alpha < 1.0:
        a = np.asarray(im, dtype=np.float32)
        a[..., 3] *= alpha
        im = Image.fromarray(a.astype(np.uint8), "RGBA")
    canvas.alpha_composite(im, (round(foot[0] - im.width / 2), round(foot[1] - im.height)))


def glow(canvas: Image.Image, center, radius: float, rgb, strength: float) -> None:
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(12, 0, -1):
        r = radius * i / 12
        a = int(255 * strength * (1 - i / 12) ** 1.5)
        d.ellipse([center[0] - r, center[1] - r * 0.7, center[0] + r, center[1] + r * 0.7], fill=(*rgb, a))
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius / 6)))


def steam(canvas: Image.Image, foot, size: float, seed: int) -> None:
    rng = random.Random(seed)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k in range(7):
        r = size * (0.35 + 0.1 * k)
        x = foot[0] + rng.uniform(-0.3, 0.3) * size + k * size * 0.08
        y = foot[1] - k * size * 0.45
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 242, 248, int(90 - 10 * k)))
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(size * 0.18)))


def trail(canvas: Image.Image, pts, width: float, dark, light, seed: int) -> None:
    """A worn trail: a soft dark band with a paler center, gently curved."""
    (x0, y0), (x1, y1) = pts
    rng = random.Random(seed)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), x1 - x0
    ln = math.hypot(nx, ny) or 1.0
    bend = rng.uniform(-0.08, 0.08) * math.hypot(x1 - x0, y1 - y0)
    cx, cy = mx + nx / ln * bend, my + ny / ln * bend
    path = [
        ((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
         (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)
        for t in np.linspace(0, 1, 40)
    ]
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line(path, fill=(*dark, 200), width=round(width), joint="curve")
    d.line(path, fill=(*light, 150), width=max(1, round(width * 0.4)), joint="curve")
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(width * 0.18)))


def plate(canvas: Image.Image, center, text: str, color=(200, 214, 228), size: int = 12) -> None:
    font = load_font(size)
    d = ImageDraw.Draw(canvas)
    box = d.textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    x, y = center[0] - w / 2, center[1]
    d.rounded_rectangle([x - 5, y - 3, x + w + 5, y + h + 5], 3, fill=(10, 18, 30, 200))
    d.text((x, y - box[1]), text, font=font, fill=color)


_FONTS: dict[int, ImageFont.ImageFont] = {}


def load_font(size: int):
    if size not in _FONTS:
        for path in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"):
            try:
                _FONTS[size] = ImageFont.truetype(path, size)
                break
            except OSError:
                continue
        else:
            _FONTS[size] = ImageFont.load_default()
    return _FONTS[size]


def snow_drift(canvas: Image.Image, mask: np.ndarray, seed: int, count: int) -> None:
    """Short wind streaks of blown snow where `mask` (frozen ground) is 1."""
    rng = random.Random(seed)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(count):
        x, y = rng.uniform(0, MAP_W), rng.uniform(0, MAP_H)
        if mask[int(y) % mask.shape[0], int(x) % mask.shape[1]] < 0.5:
            continue
        ln = rng.uniform(6, 16)
        d.line([(x, y), (x + ln, y + ln * 0.18)], fill=(220, 235, 250, rng.randint(16, 38)), width=1)
    canvas.alpha_composite(layer)


def finish(canvas: Image.Image, title: str) -> Image.Image:
    """Paste the viewer's real HUD panel and timeline, and a caption."""
    hud = Image.open(HUD_SHOT).convert("RGBA")
    out = canvas.copy()
    out.alpha_composite(hud.crop((MAP_W, 0, W, H)), (MAP_W, 0))
    out.alpha_composite(hud.crop((0, MAP_H, MAP_W, H)), (0, MAP_H))
    plate(out, (MAP_W / 2, 10), title, color=(170, 232, 255), size=13)
    return out


# ------------------------------------------------------------- the assets


class Atlas:
    """The viewer's own art (thaw-viewer/assets/art)."""

    def __init__(self) -> None:
        self.image = Image.open(ATLAS / "atlas.png").convert("RGBA")
        self.regions = json.loads((ATLAS / "atlas.json").read_text())["regions"]

    def get(self, name: str) -> Image.Image:
        x, y, w, h = self.regions[name]
        return self.image.crop((x, y, x + w, y + h))

    def scientist(self, rgb, k: int) -> Image.Image:
        suit = tint(self.get("actors/suit_idle_0"), rgb)
        pack = tint(self.get(f"actors/pack_{k % 8}"), tuple(int(c * 0.75) for c in rgb))
        out = Image.new("RGBA", suit.size)
        out.alpha_composite(pack)
        out.alpha_composite(suit)
        out.alpha_composite(self.get("actors/helmet"))
        return out


class Kenney:
    """Kenney's RTS Pack: Sci-Fi (CC0), cached outside the repository."""

    def __init__(self, cache: Path) -> None:
        self.dir = cache / "kenney_sci-fi-rts"
        if not self.dir.exists():
            data = urllib.request.urlopen(KENNEY_URL, timeout=120).read()
            zipfile.ZipFile(io.BytesIO(data)).extractall(self.dir)
        print((self.dir / "License.txt").read_text().strip().splitlines()[4:7])
        self.png = self.dir / "PNG" / "Retina"

    def get(self, group: str, n: int) -> Image.Image:
        name = {"tile": "Tile/scifiTile", "env": "Environment/scifiEnvironment",
                "structure": "Structure/scifiStructure", "unit": "Unit/scifiUnit"}[group]
        im = Image.open(self.png / f"{name}_{n:02d}.png").convert("RGBA")
        return im.crop(im.getbbox())


# ---------------------------------------------------------------- mockups


def ground(seed: int, biomes: dict, scale: float = 1.0, focus=None) -> tuple[np.ndarray, np.ndarray]:
    """Frozen ground with each zone's biome painted as a region. Returns the
    ground and the frozen mask (for snow drift)."""
    n = fbm(MAP_W, MAP_H, seed)
    g = SNOW_SHADOW + (SNOW_LIGHT - SNOW_SHADOW) * n[..., None]
    frozen = np.ones((MAP_H, MAP_W), np.float32)
    for name, ((x, y), kind, _) in ZONES.items():
        c = place((x, y), scale, focus)
        r = biomes.get(kind, 0) * scale
        if not r:
            continue
        m = blob(MAP_W, MAP_H, c, r, seed + stable(name) % 97)
        if kind == "moss":
            col = SOIL[None, None, :] + (MOSS - SOIL)[None, None, :] * noise(MAP_W, MAP_H, 14, 5)[..., None]
            g = g * (1 - m[..., None]) + col * m[..., None]
        elif kind == "vent":
            g = mix(g, BASALT + 14 * (n[..., None] - 0.5), m)
        elif kind == "ice":
            g = mix(g, ICE * (0.78 + 0.22 * n[..., None]), m * 0.85)
        elif kind == "crystal":
            g = mix(g, SNOW_LIGHT + 18, m * 0.8)
        elif kind == "flood":
            g = mix(g, WATER * (0.8 + 0.3 * n[..., None]), m)
        elif kind == "station":
            g = mix(g, SOIL + 10, m * 0.9)
        frozen *= 1 - m
    return g, frozen


def place(p, scale: float, focus):
    if focus is None:
        return p
    return ((p[0] - focus[0]) * scale + MAP_W / 2, (p[1] - focus[1]) * scale + MAP_H / 2)


def scatter(rng: random.Random, center, radius: float, count: int, ry: float = 0.55):
    pts = []
    for _ in range(count):
        a = rng.uniform(0, math.tau)
        r = radius * math.sqrt(rng.uniform(0.1, 1.0))
        pts.append((center[0] + math.cos(a) * r, center[1] + math.sin(a) * r * ry))
    return sorted(pts, key=lambda p: p[1])


def mockup_a(atlas: Atlas) -> Image.Image:
    """Places, not points, from the repository's own art."""
    rng = random.Random(3)
    biomes = {"vent": 70, "flood": 80, "ice": 95, "crystal": 80, "moss": 95, "station": 85}
    g, frozen = ground(11, biomes)
    canvas = to_image(g).crop((0, 0, MAP_W, MAP_H))
    canvas = canvas.resize((MAP_W, MAP_H))
    full = Image.new("RGBA", (W, H), (7, 11, 19, 255))
    full.alpha_composite(canvas)
    canvas = full
    for a, b in ROUTES:
        trail(canvas, (ZONES[a][0], ZONES[b][0]), 11, (34, 42, 54), (92, 104, 118), stable(a + b) % 1000)
    glow(canvas, ZONES["Kappa Station"][0], 150, (255, 170, 80), 0.22)
    props = {
        "ore": ["props/geothermal_ore_full", "props/geothermal_ore_partial"],
        "crystal": ["props/cryo_crystal_full", "props/cryo_crystal_partial"],
        "flora": ["props/xenoflora_sample_full", "props/xenoflora_sample_partial"],
    }
    for name, ((x, y), kind, res) in ZONES.items():
        if kind == "station":
            continue
        items = []
        if kind == "ice":
            d = ImageDraw.Draw(canvas)
            for _ in range(14):
                sx, sy = x + rng.uniform(-80, 80), y + rng.uniform(-40, 40)
                d.line([(sx, sy), (sx + rng.uniform(-22, 22), sy + rng.uniform(-10, 10))],
                       fill=(230, 245, 255, 140), width=1)
        if kind == "flood":
            d = ImageDraw.Draw(canvas)
            for r in (30, 46, 62):
                d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.55], outline=(170, 232, 255, 70), width=1)
        for kind_res in res:
            for p in scatter(rng, (x + 10, y - 8), 62, 4):
                items.append((p, rng.choice(props[kind_res]), rng.uniform(44, 64)))
        for p, key, h in sorted(items, key=lambda i: i[0][1]):
            put(canvas, atlas.get(key), p, h)
            if "geothermal" in key and "full" in key:
                steam(canvas, (p[0], p[1] - h * 0.8), 10, int(p[0]))
        put(canvas, atlas.get("zone/beacon"), (x, y + 6), 34)
        plate(canvas, (x, y + 24), name)
    sx, sy = ZONES["Kappa Station"][0]
    put(canvas, atlas.get("station/station"), (sx, sy + 38), 150)
    plate(canvas, (sx, sy + 44), "KAPPA STATION", color=(255, 180, 92))
    lev = atlas.get("fauna/leviathan_patrolling")
    put(canvas, lev, (LEVIATHAN[0], LEVIATHAN[1] + 70), 150)
    for p in GRAZERS:
        put(canvas, atlas.get("fauna/grazer_patrolling"), p, 34)
    for (p, rgb, k) in SCIENTISTS:
        put(canvas, atlas.scientist(rgb, k), (p[0], p[1] + 20), 52)
    snow_drift(canvas, frozen, 4, 380)
    return finish(canvas, "Art v2 mockup A: places, not points (the repository's own SVG art)")


def kenney_props(k: Kenney) -> dict:
    basalt = lambda im: recolor(im, (20, 20, 26), (110, 104, 112))  # noqa: E731
    return {
        "ore": [basalt(k.get("env", n)) for n in (4, 5, 6, 7)],
        "crystal": [k.get("env", n) for n in (9, 10, 11, 12, 13)],
        "flora": [k.get("env", n) for n in (16, 17, 18, 19)] + [
            recolor(k.get("env", n), (20, 60, 60), (120, 240, 210)) for n in (14, 15)
        ],
    }


def kenney_ground(k: Kenney, scale: float, focus) -> tuple[Image.Image, np.ndarray]:
    """Kenney's sand tiles recolored to snow, with the zones' biomes."""
    tile = recolor(k.get("tile", 41), (40, 52, 68), (104, 122, 142))
    ts = round(64 * scale)
    tile = tile.resize((ts, ts), Image.LANCZOS)
    base = Image.new("RGBA", (MAP_W, MAP_H))
    for ty in range(0, MAP_H, ts):
        for tx in range(0, MAP_W, ts):
            base.alpha_composite(tile, (tx, ty))
    g = np.asarray(base.convert("RGB"), dtype=np.float32)
    shade = fbm(MAP_W, MAP_H, 21)
    g = g * (0.8 + 0.35 * shade[..., None])
    biomes = {"vent": 70, "flood": 80, "ice": 95, "crystal": 80, "moss": 95, "station": 110}
    # Ice: Kenney's ice tiles, clipped to the region.
    ice_tile = k.get("tile", 13).resize((ts, ts), Image.LANCZOS)
    ice = Image.new("RGBA", (MAP_W, MAP_H))
    for ty in range(0, MAP_H, ts):
        for tx in range(0, MAP_W, ts):
            ice.alpha_composite(ice_tile, (tx, ty))
    ice_arr = np.asarray(ice.convert("RGB"), dtype=np.float32) * 0.85
    frozen = np.ones((MAP_H, MAP_W), np.float32)
    n = fbm(MAP_W, MAP_H, 5)
    for name, (p, kind, _) in ZONES.items():
        c = place(p, scale, focus)
        m = blob(MAP_W, MAP_H, c, biomes[kind] * scale, 40 + stable(name) % 50)
        if kind == "ice":
            g = g * (1 - m[..., None]) + ice_arr * m[..., None]
        elif kind == "flood":
            g = g * (1 - m[..., None]) + (ice_arr * np.array([0.35, 0.6, 0.9])) * m[..., None]
        elif kind == "vent":
            g = mix(g, BASALT + 20 * (n[..., None] - 0.5), m)
        elif kind == "moss":
            col = SOIL[None, None, :] + (MOSS - SOIL)[None, None, :] * noise(MAP_W, MAP_H, 12, 8)[..., None]
            g = g * (1 - m[..., None]) + col * m[..., None]
        elif kind == "station":
            g = mix(g, np.array([72, 66, 60]), m * 0.8)
        elif kind == "crystal":
            g = mix(g, np.array([118, 140, 160]), m * 0.6)
        frozen *= 1 - m
    full = Image.new("RGBA", (W, H), (7, 11, 19, 255))
    full.alpha_composite(to_image(g))
    return full, frozen


def station_compound(canvas: Image.Image, k: Kenney, c, s: float) -> None:
    """The station as a compound of the pack's structures."""
    parts = [
        (10, (-40, -6), 78), (5, (38, -14), 66), (11, (-86, 24), 40),
        (1, (82, 26), 42), (12, (0, -58), 46), (14, (44, 34), 44), (2, (-30, 40), 36),
    ]
    for n, (dx, dy), h in sorted(parts, key=lambda p: p[1][1]):
        put(canvas, k.get("structure", n), (c[0] + dx * s, c[1] + dy * s + h * s * 0.5), h * s)


def mockup_b(atlas: Atlas, k: Kenney) -> Image.Image:
    rng = random.Random(8)
    canvas, frozen = kenney_ground(k, 1.0, None)
    for a, b in ROUTES:
        trail(canvas, (ZONES[a][0], ZONES[b][0]), 12, (70, 84, 100), (150, 168, 188), stable(a + b) % 1000)
    glow(canvas, ZONES["Kappa Station"][0], 150, (255, 170, 80), 0.2)
    props = kenney_props(k)
    for name, ((x, y), kind, res) in ZONES.items():
        if kind == "station":
            continue
        items = []
        for r in res:
            for p in scatter(rng, (x + 8, y - 6), 64, 5):
                items.append((p, rng.choice(props[r]), rng.uniform(26, 46), r))
        for p, im, h, r in sorted(items, key=lambda i: i[0][1]):
            put(canvas, im, p, h)
            if r == "ore" and rng.random() < 0.5:
                steam(canvas, (p[0], p[1] - h), 9, int(p[0] + p[1]))
        plate(canvas, (x, y + 22), name)
    station_compound(canvas, k, ZONES["Kappa Station"][0], 1.0)
    sx, sy = ZONES["Kappa Station"][0]
    plate(canvas, (sx, sy - 78), "KAPPA STATION", color=(255, 180, 92))
    put(canvas, atlas.get("fauna/leviathan_patrolling"), (LEVIATHAN[0], LEVIATHAN[1] + 70), 150)
    for p in GRAZERS:
        put(canvas, atlas.get("fauna/grazer_patrolling"), p, 32)
    for i, (p, rgb, kk) in enumerate(SCIENTISTS):
        put(canvas, atlas.scientist(rgb, kk), (p[0], p[1] + 20), 50)
        plate(canvas, (p[0], p[1] - 46), f"S{i}", color=rgb, size=11)
    snow_drift(canvas, frozen, 9, 380)
    return finish(canvas, "Art v2 mockup B: Kenney RTS Sci-Fi kit (CC0), recolored for ice")


def mockup_c(atlas: Atlas, k: Kenney) -> Image.Image:
    rng = random.Random(12)
    scale, focus = 1.8, (400, 400)
    canvas, frozen = kenney_ground(k, scale, focus)
    P = lambda p: place(p, scale, focus)  # noqa: E731
    for a, b in ROUTES:
        trail(canvas, (P(ZONES[a][0]), P(ZONES[b][0])), 20, (70, 84, 100), (150, 168, 188), stable(a + b) % 1000)
    glow(canvas, P(ZONES["Kappa Station"][0]), 280, (255, 170, 80), 0.28)
    props = kenney_props(k)
    for name, ((x, y), kind, res) in ZONES.items():
        c = P((x, y))
        if kind == "station" or not (-40 < c[0] < MAP_W + 40 and -40 < c[1] < MAP_H + 40):
            continue
        items = []
        for r in res:
            for p in scatter(rng, (c[0] + 14, c[1] - 10), 110, 6):
                items.append((p, rng.choice(props[r]), rng.uniform(48, 80), r))
        for p, im, h, r in sorted(items, key=lambda i: i[0][1]):
            put(canvas, im, p, h)
            if r == "ore":
                steam(canvas, (p[0], p[1] - h), 16, int(p[0] + p[1]))
        plate(canvas, (c[0], c[1] + 40), name, size=13)
    station_compound(canvas, k, P(ZONES["Kappa Station"][0]), 1.8)
    sx, sy = P(ZONES["Kappa Station"][0])
    plate(canvas, (sx, sy - 150), "KAPPA STATION", color=(255, 180, 92), size=14)
    for p in GRAZERS:
        put(canvas, atlas.get("fauna/grazer_patrolling"), P(p), 56)
    for i, (p, rgb, _) in enumerate(SCIENTISTS):
        q = P(p)
        put(canvas, atlas.scientist(rgb, SCIENTISTS[i][2]), (q[0], q[1] + 30), 72)
        plate(canvas, (q[0], q[1] - 60), f"S{i}  gather" if i == 0 else f"S{i}  process", color=rgb, size=12)
    snow_drift(canvas, frozen, 13, 520)
    # Edge markers for the zones off screen.
    for name, ((x, y), kind, _) in ZONES.items():
        c = P((x, y))
        if 0 <= c[0] <= MAP_W and 0 <= c[1] <= MAP_H:
            continue
        ex = min(max(c[0], 70), MAP_W - 110)
        ey = min(max(c[1], 40), MAP_H - 40)
        label = name + (" (leviathan)" if name == "Vent Ridge" else "")
        plate(canvas, (ex, ey - 8), label, color=(176, 124, 255) if name == "Vent Ridge" else (200, 214, 228))
    return finish(canvas, "Art v2 mockup C: framing the action (1.8x on the station), with weather")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--cache", type=Path, default=Path.home() / ".cache" / "thaw-art")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    atlas = Atlas()
    kenney = Kenney(args.cache)
    for name, im in (
        ("artv2_mockup_a_places.png", mockup_a(atlas)),
        ("artv2_mockup_b_kenney_kit.png", mockup_b(atlas, kenney)),
        ("artv2_mockup_c_framed.png", mockup_c(atlas, kenney)),
    ):
        im.convert("RGB").save(args.out / name, optimize=True)
        print("wrote", args.out / name)


if __name__ == "__main__":
    main()
