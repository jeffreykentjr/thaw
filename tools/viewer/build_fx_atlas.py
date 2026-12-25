"""Build the viewer's particle and ground-decal atlas (assets/fx/fx_atlas.png).

The atlas is an 8 by 8 grid of 128 px cells. Every cell is white with the
shape in alpha, except the mineral chips, which carry a grey facet shading;
the viewer tints each particle by vertex color. The layout is mirrored by
`thaw-viewer/src/fx/atlas.rs`, so change both together.

Row 0: smoke puff flipbook, 8 frames (billow, then thin out)
Row 1: spark streak, star glint, soft dot, snow flake, 4 mineral chips
Row 2: dust puff flipbook, 8 frames (fast spread, fade)
Row 3: impact burst flipbook, 8 frames (bright core, expanding shock ring)
Rows 4-5: 2x2 ground decals: blob shadow, selection ring, threat ring,
          strike telegraph
Row 6: foam flipbook, 8 frames (break-up of a foam patch)
Row 7: shock ring, streak line, spindrift wisp, and five spare cells

Usage: python3.12 tools/viewer/build_fx_atlas.py [OUT.png]
Everything is procedural and seeded, so the output is reproducible. Run it
on Python 3.12: numpy 1.26 on Python 3.14 miscomputes some array expressions.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

CELL = 128
GRID = 8
RNG = np.random.default_rng(20260929)


def grid(size: int = CELL) -> tuple[np.ndarray, np.ndarray]:
    c = (np.arange(size) + 0.5) / size * 2.0 - 1.0
    x, y = np.meshgrid(c, c)
    return x, y


def value_noise(size: int, freq: int, seed: int) -> np.ndarray:
    """Tileable-enough smooth value noise in [0, 1]."""
    rng = np.random.default_rng(seed)
    lattice = rng.random((freq + 1, freq + 1))
    t = np.linspace(0, freq, size, endpoint=False)
    i = t.astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    a = lattice[i][:, i]
    b = lattice[i][:, i + 1]
    c = lattice[i + 1][:, i]
    d = lattice[i + 1][:, i + 1]
    fx = f[None, :]
    fy = f[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(size: int, seed: int, octaves: int = 4, base: int = 4) -> np.ndarray:
    out = np.zeros((size, size))
    amp = 1.0
    total = 0.0
    for o in range(octaves):
        out += value_noise(size, base * 2**o, seed + o * 17) * amp
        total += amp
        amp *= 0.5
    return out / total


def smooth(e0: float, e1: float, v: np.ndarray) -> np.ndarray:
    t = np.clip((v - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def puff(frame: int, frames: int, seed: int, spread: float = 1.0) -> np.ndarray:
    """A billowing cloud that fills most of its cell and breaks up with age.
    The particle's own alpha fades it out; the flipbook changes its shape."""
    x, y = grid()
    t = frame / (frames - 1)
    r = np.sqrt(x * x + y * y)
    noise = fbm(CELL, seed, 5, 3)
    radius = (0.82 + 0.1 * t) * spread
    body = 1.0 - smooth(radius * 0.55, radius, r + (noise - 0.5) * 0.4)
    # Breakup: soft holes open as the puff ages.
    holes = smooth(0.2 + 0.35 * t, 0.5 + 0.35 * t, noise + (1 - r) * 0.3)
    alpha = body * (0.55 + 0.45 * holes) * (1.0 - 0.25 * t)
    return np.clip(alpha, 0, 1)


def dust(frame: int, frames: int) -> np.ndarray:
    x, y = grid()
    t = frame / (frames - 1)
    # Low, wide and ragged; spreads fast.
    yy = y * 1.35 + 0.15
    r = np.sqrt(x * x + yy * yy)
    noise = fbm(CELL, 311, 5, 5)
    radius = 0.35 + 0.6 * t**0.6
    body = 1.0 - smooth(radius * 0.2, radius, r + (noise - 0.5) * 0.7)
    grain = smooth(0.3, 0.7, fbm(CELL, 97, 3, 12))
    return np.clip(body * (0.5 + 0.5 * grain) * (1.0 - t) ** 1.2, 0, 1)


def burst(frame: int, frames: int) -> np.ndarray:
    x, y = grid()
    t = frame / (frames - 1)
    r = np.sqrt(x * x + y * y)
    angle = np.arctan2(y, x)
    core = np.exp(-((r / (0.18 + 0.25 * t)) ** 2)) * (1.0 - t) ** 1.5
    ring_r = 0.2 + 0.72 * t**0.7
    ring = np.exp(-(((r - ring_r) / (0.05 + 0.05 * t)) ** 2)) * (1.0 - t)
    rays = (0.5 + 0.5 * np.cos(angle * 7.0 + 1.3)) ** 6 * np.exp(-((r / (0.4 + 0.5 * t)) ** 2))
    return np.clip(core + ring * 0.85 + rays * 0.6 * (1.0 - t), 0, 1)


def foam(frame: int, frames: int) -> np.ndarray:
    x, y = grid()
    t = frame / (frames - 1)
    r = np.sqrt(x * x + (y * 1.6) ** 2)
    noise = fbm(CELL, 733, 5, 6)
    cells = fbm(CELL, 734, 3, 10)
    body = 1.0 - smooth(0.45 + 0.25 * t, 0.95, r + (noise - 0.5) * 0.6)
    lace = smooth(0.42 + 0.25 * t, 0.62 + 0.2 * t, cells)
    return np.clip(body * lace * (1.0 - 0.6 * t), 0, 1)


def streak() -> np.ndarray:
    x, y = grid()
    core = np.exp(-((x / 0.09) ** 2)) * np.exp(-((y / 0.85) ** 2) * 2.0)
    glow = np.exp(-((x / 0.25) ** 2)) * np.exp(-((y / 0.95) ** 2) * 1.5) * 0.35
    return np.clip(core + glow, 0, 1)


def glint() -> np.ndarray:
    x, y = grid()
    r = np.sqrt(x * x + y * y)
    cross = np.exp(-((x / 0.05) ** 2)) * np.exp(-np.abs(y) * 3.2)
    cross += np.exp(-((y / 0.05) ** 2)) * np.exp(-np.abs(x) * 3.2)
    diag_u = (x + y) / np.sqrt(2)
    diag_v = (x - y) / np.sqrt(2)
    diag = np.exp(-((diag_u / 0.04) ** 2)) * np.exp(-np.abs(diag_v) * 6.0)
    diag += np.exp(-((diag_v / 0.04) ** 2)) * np.exp(-np.abs(diag_u) * 6.0)
    core = np.exp(-((r / 0.14) ** 2))
    return np.clip(cross + diag * 0.45 + core, 0, 1)


def dot() -> np.ndarray:
    x, y = grid()
    r = np.sqrt(x * x + y * y)
    return np.clip(np.exp(-((r / 0.32) ** 2)) + np.exp(-((r / 0.12) ** 2)) * 0.5, 0, 1)


def flake() -> np.ndarray:
    x, y = grid()
    r = np.sqrt(x * x + y * y)
    angle = np.arctan2(y, x)
    arms = (0.5 + 0.5 * np.cos(angle * 6.0)) ** 8 * smooth(0.75, 0.25, r)
    core = np.exp(-((r / 0.28) ** 2))
    return np.clip(core * 0.9 + arms * 0.45, 0, 1)


def chip(seed: int) -> np.ndarray:
    """An angular mineral chip with grey facet shading in RGB."""
    rng = np.random.default_rng(seed)
    x, y = grid()
    n = rng.integers(5, 8)
    angles = np.sort(rng.random(n) * 2 * np.pi)
    radii = 0.45 + rng.random(n) * 0.45
    pts = np.stack([np.cos(angles) * radii, np.sin(angles) * radii * 0.8], axis=1)
    inside = np.ones_like(x, dtype=bool)
    shade = np.zeros_like(x)
    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        edge = b - a
        normal = np.array([edge[1], -edge[0]])
        side = (x - a[0]) * normal[0] + (y - a[1]) * normal[1]
        inside &= side <= 0
    # Facet shading: a key light from the upper left and a bright edge.
    facet = np.floor((np.arctan2(y, x) + np.pi) / (2 * np.pi) * n)
    light = 0.62 + 0.38 * np.cos(facet * 2.1 + 0.8)
    shade = np.where(inside, light, 0.0)
    alpha = inside.astype(float)
    # Soften the edge by one pixel.
    img = Image.fromarray((alpha * 255).astype(np.uint8)).resize((CELL, CELL))
    alpha = np.asarray(img, dtype=float) / 255.0
    return np.stack([shade, shade, shade, alpha], axis=-1)


def blob_shadow(size: int) -> np.ndarray:
    x, y = grid(size)
    r = np.sqrt(x * x + y * y)
    # A flat core to 45 percent of the cell, fading out by 90 percent: a
    # contact blob that reads at its full alpha, with a soft edge.
    return np.clip(1.0 - smooth(0.45, 0.9, r), 0, 1)


def selection_ring(size: int) -> np.ndarray:
    x, y = grid(size)
    r = np.sqrt(x * x + y * y)
    angle = np.arctan2(y, x)
    band = smooth(0.78, 0.81, r) * (1.0 - smooth(0.85, 0.88, r))
    glow = np.exp(-(((r - 0.83) / 0.06) ** 2)) * 0.25
    # Four short brackets outside the ring, a strategy-game selection read.
    bracket_zone = smooth(0.90, 0.92, r) * (1.0 - smooth(0.95, 0.97, r))
    bracket = (np.cos(angle * 4.0) > 0.93).astype(float) * bracket_zone
    inner = 0.0 * r
    return np.clip(band + glow + bracket + inner, 0, 1)


def threat_zone(size: int) -> np.ndarray:
    """A ground telegraph: a broad rim band, crisp outside and falling off
    softly inward, over a faint even fill."""
    x, y = grid(size)
    r = np.sqrt(x * x + y * y)
    rim = smooth(0.72, 0.90, r) ** 2 * (1.0 - smooth(0.95, 0.99, r))
    fill = (1.0 - smooth(0.72, 0.86, r)) * 0.14
    return np.clip(rim + fill, 0, 1)


def strike_telegraph(size: int) -> np.ndarray:
    """An imminent-attack mark: a solid disc with a bold ring and chevrons."""
    x, y = grid(size)
    r = np.sqrt(x * x + y * y)
    angle = np.arctan2(y, x)
    disc = (1.0 - smooth(0.52, 0.56, r)) * 0.45
    ring = smooth(0.62, 0.66, r) * (1.0 - smooth(0.74, 0.78, r))
    # Leave the back of each arrow open. In the helmet one of these can
    # fill the foreground on its own, well away from the rest of the ring.
    chev = np.zeros_like(r)
    for k in range(3):
        a = k * 2 * np.pi / 3 + np.pi / 2
        u = x * np.cos(a) + y * np.sin(a)
        v = -x * np.sin(a) + y * np.cos(a)
        distance = np.abs(u - 0.83 - 0.72 * np.abs(v))
        stroke = 1.0 - smooth(0.025, 0.037, distance)
        ends = 1.0 - smooth(0.156, 0.17, np.abs(v))
        chev = np.maximum(chev, stroke * ends)
    return np.clip(disc + ring + chev, 0, 1)


def shock_ring() -> np.ndarray:
    x, y = grid()
    r = np.sqrt(x * x + y * y)
    return np.clip(np.exp(-(((r - 0.82) / 0.07) ** 2)) + np.exp(-(((r - 0.82) / 0.2) ** 2)) * 0.3, 0, 1)


def line() -> np.ndarray:
    x, y = grid()
    return np.clip(np.exp(-((y / 0.12) ** 2)) * smooth(1.0, 0.7, np.abs(x)), 0, 1)


def wisp() -> np.ndarray:
    x, y = grid()
    noise = fbm(CELL, 55, 4, 4)
    yy = y + (noise - 0.5) * 0.5 + 0.15 * np.sin(x * 3.0)
    body = np.exp(-((yy / 0.22) ** 2)) * smooth(1.0, 0.3, np.abs(x))
    return np.clip(body * (0.4 + 0.6 * noise), 0, 1)


def edge_mask(alpha: np.ndarray) -> np.ndarray:
    """Fade a cell to zero before its edge, so a quad never shows its
    square outline."""
    x, y = grid(alpha.shape[0])
    r = np.sqrt(x * x + y * y)
    return alpha * (1.0 - smooth(0.72, 0.97, r))


def white(alpha: np.ndarray) -> np.ndarray:
    return np.stack([np.ones_like(alpha)] * 3 + [alpha], axis=-1)


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else (
        Path(__file__).resolve().parents[2] / "thaw-viewer/assets/fx/fx_atlas.png"
    )
    atlas = np.zeros((CELL * GRID, CELL * GRID, 4))

    def put(col: int, row: int, rgba: np.ndarray, span: int = 1) -> None:
        atlas[row * CELL : (row + span) * CELL, col * CELL : (col + span) * CELL] = rgba

    for f in range(8):
        put(f, 0, white(edge_mask(puff(f, 8, 101))))
        put(f, 2, white(edge_mask(dust(f, 8))))
        put(f, 3, white(edge_mask(burst(f, 8))))
        put(f, 6, white(edge_mask(foam(f, 8))))
    for col, cell in enumerate([streak(), glint(), dot(), flake()]):
        put(col, 1, white(cell))
    for i in range(4):
        put(4 + i, 1, chip(900 + i))
    big = CELL * 2
    put(0, 4, white(blob_shadow(big)), 2)
    put(2, 4, white(selection_ring(big)), 2)
    put(4, 4, white(threat_zone(big)), 2)
    put(6, 4, white(strike_telegraph(big)), 2)
    put(0, 7, white(shock_ring()))
    put(1, 7, white(line()))
    put(2, 7, white(edge_mask(wisp())))

    rgba = (np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba).save(out, optimize=True)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
