"""Build the taller folds that stand in an overgrown zone's living cover.

    .venv/bin/python tools/viewer/build_overgrowth.py OUTPUT.glb --tissue DIR

The viewer drapes the cover itself over the terrain (`art/overgrowth.rs`).
These are its accents: a low bank of pleated folds lying over one another like
shingles, joined by runners. They stay under knee height so a scientist and a
resource still read through them. Scene0 is a bank, Scene1 a creeping clump.
Tissue, charts and the GLB writer come from `build_basin_colonies.py`.

`--tissue` also writes the tiling surface of the draped cover, a shade map and
a normal map of leaves lying over one another.
"""

import argparse
from pathlib import Path

import numpy as np
from numpy import cos, pi, sin
from PIL import Image

from build_basin_colonies import (
    CREAM,
    MIRE,
    MOSS,
    TURN,
    WAX,
    Colony,
)
from build_leviathan import grid, mix, profile, soft, xyz

# Dark wet creases and a fresh yellow-green back. The herd is teal and the soil
# under the cover is dark, so the folds keep clear of both.
CREASE = np.array([0.022, 0.050, 0.018])
BACK = np.array([0.120, 0.235, 0.055])
CROWN = np.array([0.300, 0.420, 0.110])


def fold(s, root, heading, length, width, rise, phase, detail=(9, 34)):
    """One pleated leaf rooted at its heel, its far lip curled off the ground.

    Rows run from under the lip, over it, and back to the closed crown.
    """
    rows, sides = detail
    t, v = grid(rows, sides + 1)
    a = TURN * v
    out, lift = profile(
        t,
        [
            (0.0, 0.74, -0.16),
            (0.12, 0.90, 0.05),
            (0.24, 1.0, 0.30),
            (0.32, 0.985, 0.42),
            (0.42, 0.90, 0.40),
            (0.60, 0.66, 0.44),
            (0.80, 0.34, 0.62),
            (1.0, 0.05, 0.60),
        ],
    )
    toe = 0.5 + 0.5 * cos(a)
    # Pleats fan from the heel. They are deepest at the lip and die out at
    # the sides, so neighboring leaves tuck together.
    pleat = cos(6 * a + 0.5 * sin(2 * a + phase))
    lobe = 1 + 0.09 * cos(3 * a + phase) + 0.05 * pleat
    edge = soft((out - 0.25) / 0.6)
    along = length * out * (0.58 * cos(a) + 0.42 * toe**2) * lobe
    across = width * out * sin(a) * (0.72 + 0.28 * toe) * lobe
    curl = 1.15 * rise * edge**2 * toe**1.5 * (0.8 + 0.2 * sin(2 * a + phase))
    height = rise * lift + curl + 0.15 * rise * pleat * edge * (0.35 + toe)
    c, w = cos(heading), sin(heading)
    pos = xyz(
        root[0] + c * along - w * across,
        root[1] + w * along + c * across,
        root[2] + height,
    )
    vein = 0.5 + 0.5 * pleat
    tissue = mix(CREASE, BACK, 0.25 + 0.75 * vein)
    tissue = mix(tissue, CROWN, 0.70 * soft((out - 0.35) * 1.7) * vein)
    tissue = mix(tissue, CREASE, soft((0.26 - out) * 6) * 0.8)
    lip = soft((0.07 - abs(t - 0.28)) * 22)
    tissue = mix(tissue, mix(CREAM, WAX, 0.35 + 0.35 * sin(4 * a + phase)), 0.50 * lip * (0.35 + 0.65 * toe))
    tissue = mix(tissue, MIRE, 0.4 * soft((0.17 - t) * 9))
    s.sweep(pos, tissue, cup=True)


def ground(x, y):
    return 0.05 * sin(0.4 * x) * cos(0.5 * y)


def mat(s, seed, leaves, radius, rise, runners):
    """Shingle rings of folds outward, tallest at the middle."""
    rng = np.random.default_rng(seed)
    for k in range(leaves):
        share = (k + 0.5) / leaves
        angle = k * 2.39996 + 0.35 * rng.uniform(-1, 1)
        far = radius * share**0.62
        x, y = far * cos(angle), far * sin(angle)
        size = radius * (0.58 - 0.17 * share) * rng.uniform(0.85, 1.2)
        fold(
            s,
            (x * 0.72, y * 0.72, ground(x, y) + rise * 0.34 * (1 - share)),
            angle + 0.5 * rng.uniform(-1, 1),
            size * 1.3,
            size * 0.78,
            rise * (1.05 - 0.5 * share) * rng.uniform(0.8, 1.15),
            rng.uniform(0, TURN),
        )
    for k in range(runners):
        angle = k * TURN / runners + rng.uniform(-0.3, 0.3)
        reach = radius * rng.uniform(1.15, 1.55)
        start = np.array([cos(angle), sin(angle), 0]) * radius * 0.35
        end = np.array([cos(angle + 0.25), sin(angle + 0.25), 0]) * reach - xyz(0, 0, 0.12)
        side = np.array([-sin(angle), cos(angle), 0.0])
        s.shoot(start, end, 0.34, side * rng.uniform(-1.8, 1.8) + xyz(0, 0, 0.30), MOSS * 1.4, count=9)
        # Young folds root where a runner touches down.
        for at in (0.62, 0.9):
            p = start + (end - start) * at
            fold(
                s,
                (p[0], p[1], -0.02),
                angle + rng.uniform(-1.2, 1.2),
                radius * 0.23 * (1.3 - at * 0.5),
                radius * 0.15 * (1.3 - at * 0.5),
                rise * 0.42,
                rng.uniform(0, TURN),
                detail=(7, 20),
            )
    for k in range(leaves // 2):
        angle, far = rng.uniform(0, TURN), radius * rng.uniform(0.25, 0.9)
        size = rng.uniform(0.16, 0.34)
        s.bead(
            np.array([far * cos(angle), far * sin(angle), rise * 0.62 * (1.1 - far / radius) + 0.4]),
            [size, size, size * 1.25],
            CREAM if k % 3 else WAX,
        )


def tissue(n=512, seed=5):
    """Tiling shade (n, n, 4) and normal (n, n, 3) maps, 0..1.

    Leaves of many sizes are laid over one another in a random order. The
    shade map's alpha is a rank per leaf, .55 to 1: the viewer multiplies it by
    the cover and cuts at .5, so thin cover loses whole leaves.
    """
    rng = np.random.default_rng(seed)
    height, value, warm = np.full((n, n), -1.0), np.full((n, n), 0.20), np.full((n, n), 0.4)
    rank = np.full((n, n), 0.55)
    # Broad old leaves first, then smaller young ones on top.
    sizes = np.concatenate([rng.uniform(48, 66, 100), rng.uniform(28, 46, 130), rng.uniform(15, 27, 130)])
    # The old leaves are dealt one to a cell, so they close the ground.
    cells = rng.permutation(100)
    # Neighbors lean the same way in drifts, never in rows.
    drift = rng.uniform(0, TURN, 3)
    for k, size in enumerate(sizes):
        x0, y0 = rng.uniform(0, n, 2)
        if k < 100:
            x0, y0 = (cells[k] % 10 + x0 / n) * n / 10, (cells[k] // 10 + y0 / n) * n / 10
        turn = 1.5 * (sin(TURN * x0 / n + drift[0]) + cos(TURN * y0 / n + drift[1])) + rng.normal(0, 0.75) + drift[2]
        reach = int(size) + 2
        dy, dx = np.mgrid[-reach : reach + 1, -reach : reach + 1].astype(float)
        c, s = cos(turn), sin(turn)
        u, v = (c * dx + s * dy) / size, (c * dy - s * dx) / size
        v = v - 0.10 * rng.uniform(-1, 1) * (1 - u * u)
        t = np.clip((u + 0.9) / 1.8, 0, 1)
        half = rng.uniform(0.34, 0.50) * np.sin(pi * t**0.8) ** 0.7 * (1 + 0.05 * cos(t * 40))
        inside = (np.abs(u) < 0.9) & (np.abs(v) < half)
        across = np.clip(np.abs(v) / np.maximum(half, 1e-3), 0, 1)
        rib = np.exp(-((v / 0.028) ** 2)) * (1 - t)
        vein = (0.5 + 0.5 * cos(TURN * (t * 7 - across * 1.6))) ** 5 * (1 - across)
        # Cupped blade, tip lifted off the leaf below.
        dome = 0.30 * t + 0.16 * across**2 + 0.08 * rib - 0.05 * vein + 0.10 * k / len(sizes)
        dome = dome * size / 50 + k / len(sizes) * 0.35
        yy, xx = (np.round(y0).astype(int) + dy.astype(int)) % n, (np.round(x0).astype(int) + dx.astype(int)) % n
        # A soft contact shade on whatever this leaf covers.
        under = np.clip((half + 0.14 - np.abs(v)) / 0.14, 0, 1) * (np.abs(u) < 0.98) * ~inside
        value[yy, xx] *= 1 - 0.38 * under
        tone, hue = rng.uniform(-1, 1), rng.uniform(0, 1)
        blade = 0.70 + 0.10 * tone + 0.16 * t + 0.10 * rib - 0.10 * vein - 0.10 * (1 - t) ** 3
        height[yy, xx] = np.where(inside, dome, height[yy, xx])
        value[yy, xx] = np.where(inside, blade, value[yy, xx])
        warm[yy, xx] = np.where(inside, 0.75 * hue + 0.35 * rib + 0.15 * t, warm[yy, xx])
        rank[yy, xx] = np.where(inside, rng.uniform(0.56, 1.0), rank[yy, xx])
    height = np.maximum(height, -0.1)
    for k in (0, 1):
        height = 0.5 * height + 0.25 * (np.roll(height, 1, k) + np.roll(height, -1, k))
    slope = [(np.roll(height, -1, k) - np.roll(height, 1, k)) * 11 for k in (1, 0)]
    slope = [np.clip(d, -1.6, 1.6) for d in slope]
    # Green points up the image, as in glTF.
    normal = np.stack([-0.55 * slope[0], 0.55 * slope[1], np.ones((n, n))], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    warm = np.clip(warm, 0, 1)[..., None]
    shade = value[..., None] * ((1 - warm) * [0.84, 1.0, 0.90] + warm * [1.0, 0.94, 0.70])
    return np.clip(np.concatenate([shade, rank[..., None]], -1), 0, 1), normal * 0.5 + 0.5


def build():
    s = Colony("Fold bank", 512)
    # Nothing in the cover glows.
    for key in ("emissiveTexture", "emissiveFactor"):
        del s.doc["materials"][0][key]
    mat(s, 23, 7, 6.4, 1.25, 4)
    s.scene("Fold bank")
    mat(s, 41, 4, 4.0, 0.7, 5)
    s.scene("Creeping clump")
    return s


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--tissue", type=Path, metavar="DIR", help="write the cover's tiling maps")
    args = parser.parse_args(argv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    build().finish(args.output)
    if args.tissue:
        for name, image in zip(("albedo", "normal"), tissue()):
            Image.fromarray(np.round(image * 255).astype(np.uint8)).save(
                args.tissue / f"overgrowth_{name}_512.png", optimize=True
            )


if __name__ == "__main__":
    main()
