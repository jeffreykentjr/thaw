"""The massif south-west of the station, as one Blender scene.

Run with Blender 5.2 in background mode:

    WM_EXPORT=DIR WM_OUT=OUT WM_CAMERAS=full=DIR1,seat=DIR2 \\
        blender -b -t 6 --python tools/viewer/build_west_massif_section.py

``WM_EXPORT`` is a ``THAW_LANDFORM_EXPORT`` directory over the massif. Writes
``OUT/target.npy``, ``classes.npy``, ``regions.npy`` and
``clay_<camera>.png`` for ``bake_landform_patch.py``
(``west_massif_section_v1``).

The public outer ridges here read from the full map as many similar dark
lumps in bands. This section replaces them with a few long ridges whose
peaks vary along their length, cut into broad planar facets that face the
key light. Snow holds on the gentler upper faces; rock shows on the steep
ones. Routes and site floors keep their public ground.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake_landform_patch import load_export, smooth  # noqa: E402
from landform_lib import (  # noqa: E402
    blur,
    clay_colors,
    clear,
    cylinder,
    fbm,
    game_camera,
    gullies,
    heightfield_object,
    lights,
    relax,
    render,
    sharpen,
    voronoi_cells,
)

EXPORT = Path(os.environ["WM_EXPORT"])
OUT = Path(os.environ.get("WM_OUT", "/tmp/west_massif_section"))
OUT.mkdir(parents=True, exist_ok=True)

# Public sites nearby: station, Cinder Gap, Moss Hollow, Vent Ridge.
ZONES = [(0.0, 0.0, 48.0), (-80.0, 0.0, 30.0), (0.0, -90.0, 40.0), (70.0, -140.0, 45.0)]
SUN = np.array([-115.0, 85.0]) / np.hypot(115.0, 85.0)


def lookup(values, meta, px, py):
    cell = meta["cell"]
    fx = np.clip((px - meta["min"][0]) / cell, 0, values.shape[1] - 1.001)
    fy = np.clip((py - meta["min"][1]) / cell, 0, values.shape[0] - 1.001)
    ix, iy = fx.astype(int), fy.astype(int)
    tx, ty = fx - ix, fy - iy
    a = values[iy, ix] * (1 - tx) + values[iy, ix + 1] * tx
    b = values[iy + 1, ix] * (1 - tx) + values[iy + 1, ix + 1] * tx
    return a * (1 - ty) + b * ty


def author(ex: dict):
    ground = ex["ground"].astype(np.float64)
    x, y = ex["x"].astype(np.float64), ex["y"].astype(np.float64)
    route = ex["route"].astype(np.float64)
    meta = ex["meta"]
    cell = meta["cell"]
    site = np.full(x.shape, 1e9)
    for zx, zy, zr in ZONES:
        site = np.minimum(site, np.hypot(x - zx, y - zy) - zr)
    open_floor = np.minimum(route - 16.0, site)
    envelope = smooth(0.0, 30.0, open_floor)

    # A few long ridges across the massif, warped and with peaks that rise
    # and fall along each, so no two lumps repeat.
    warp = 38.0 * (fbm(x, y, 140.0, 81) - 0.5) + 14.0 * (fbm(x, y, 45.0, 82) - 0.5)
    across = (x * 0.62 - y * 0.78 + warp) / 105.0
    crest = (1.0 - np.abs(np.sin(np.pi * across))) ** 1.5
    peaks = 14.0 + 30.0 * fbm(x, y, 90.0, 83) ** 1.4
    floor = 3.0 + 3.0 * fbm(x, y, 60.0, 84)
    mass = envelope * (floor + peaks * crest)
    # A light relax only: eight passes rounded every crest into a dome.
    mass = relax(mass, 3)
    # Ribs sweep down both flanks of each ridge in a herringbone: sharp
    # rib crests with open chutes between them, deepest at mid flank, and
    # a shallower second set between the first.
    flank = np.abs(across - np.round(across)) * 2.0
    along = x * 0.78 + y * 0.62 + 22.0 * (fbm(x, y, 70.0, 88) - 0.5)
    mid = smooth(0.04, 0.3, flank) * (1.0 - smooth(0.75, 1.0, flank))
    chute = 0.0
    for spacing, share in ((27.0, 0.7), (11.5, 0.3)):
        phase = along / spacing + flank * 1.1 + 3.0 * (fbm(x, y, 55.0, 89) - 0.5)
        chute = chute + share * np.abs(np.sin(np.pi * phase)) ** 0.7
    ribs = -0.3 * mass * mid * chute

    # Broad planar facets, clamped to the mass (see the vent pass).
    gy, gx = np.gradient(mass, cell)
    rock = np.zeros_like(x)
    for size, seed, scale in ((26.0, 5.3, 1.0), (14.0, 6.1, 0.94)):
        f1, f2, rand, cx, cy = voronoi_cells(x, y, size, seed)
        h = lookup(mass, meta, cx, cy)
        sx = lookup(gx, meta, cx, cy) * (0.85 + 0.3 * rand)
        sy = lookup(gy, meta, cx, cy) * (0.85 + 0.3 * rand)
        tip = 0.10 + 0.10 * rand
        facet = h + (x - cx) * (sx - SUN[0] * tip) + (y - cy) * (sy - SUN[1] * tip)
        facet = np.clip(facet, mass - 3.0, mass + 1.5)
        crease = (1.0 - smooth(0.0, 1.6, f2 - f1)) * (0.2 + 0.3 * smooth(3.0, 14.0, h))
        rock = np.maximum(rock, np.clip(facet - crease, 0.0, None) * scale)
    rock = np.clip(rock + ribs * smooth(2.0, 9.0, rock), rock * 0.3, None)
    # Ridge lines and gullies: the facets alone left each ridge a smooth
    # loaf from the game cameras. Runoff routed over the smooth mass cuts
    # gullies down every face, leaving rock ribs between them and notches
    # in the skyline. The cut fades out toward the foot, so the skirts,
    # routes and site floors keep their ground.
    cut = gullies(mass + ribs, x, y, cell, float(os.environ.get("WM_GULLY", "6.0")), 87)
    rock = np.clip(rock - cut * smooth(2.0, 9.0, rock), rock * 0.3, None)
    # The terrain material draws the snow line per fragment now, so two
    # relax passes are enough to keep creases off the 2 m terrain grid.
    authored = relax(np.minimum(ground, 2.0) * (1 - envelope) + rock, int(os.environ.get("WM_RELAX", "2")))
    region = smooth(-328.0, -305.0, x) * (1.0 - smooth(12.0, 34.0, x))
    region *= smooth(-328.0, -305.0, y) * (1.0 - smooth(-100.0, -82.0, y))
    target = ground * (1 - region) + np.maximum(authored, ground * (1 - envelope)) * region

    # Masks follow the broad slope (a 6 m blur), not every crease, so the
    # snow line is a smooth curve rather than a zigzag along the facets.
    slope = blur(np.hypot(*np.gradient(target, cell)), 6.0 / cell)
    high = smooth(1.0, 4.0, rock)
    # Snow holds up to about 40 degrees; only steeper faces show rock.
    steep = smooth(0.85, 1.25, slope)
    breakup = smooth(0.35, 0.6, fbm(x, y, 22.0, 85))
    snow = blur(high * (1 - steep) * (0.85 + 0.15 * breakup), 2.0 / cell) * float(os.environ.get("WM_SNOW", "0.8"))
    masks = {
        "snow": snow * region,
        "face": high * steep * region,
        "ice": np.zeros_like(x),
        "bed": np.zeros_like(x),
        "talus": smooth(0.5, 3.0, rock) * (1 - high) * envelope * region,
        "mineral": np.zeros_like(x),
    }
    return target.astype(np.float32), masks, region


def class_weights(masks, region):
    """(snow, rock, gravel, ice): snow on the gentle upper faces, rock on
    the steep ones and ridge crests the wind strips, gravel in the skirts."""
    snow = np.clip(masks["snow"], 0, 1)
    rock = np.clip(masks["face"], 0, 1) * (1 - snow)
    gravel = np.clip(masks["talus"] * 0.6, 0, 1) * (1 - snow) * (1 - rock)
    w = np.stack([snow, rock, gravel, np.zeros_like(snow)], axis=-1)
    return (w * region[..., None]).astype(np.float32)


def main():
    clear()
    ex = load_export(EXPORT)
    target, masks, region = author(ex)
    np.save(OUT / "target.npy", target)
    np.save(OUT / "classes.npy", class_weights(masks, region))
    np.save(
        OUT / "regions.npy",
        np.stack(
            [np.zeros_like(target), masks["face"], masks["snow"], masks["talus"]], axis=-1
        )
        .clip(0, 1)
        .astype(np.float32),
    )
    colors = clay_colors(masks, target.shape)
    tread = 1.0 - smooth(3.0, 5.0, ex["route"])
    colors = colors * (1 - tread[..., None]) + np.array([0.55, 0.40, 0.26]) * tread[..., None]
    heightfield_object("ground", ex, target, colors)
    lights()
    for item in filter(None, os.environ.get("WM_CAMERAS", "").split(",")):
        name, path = item.split("=")
        camera_json = json.loads((Path(path) / "camera.json").read_text())
        for i, s in enumerate(camera_json["scientists"]):
            cylinder(f"scientist {name} {i}", [s[0], s[2], s[1]], 19.0, 3.2, (0.85, 0.25, 0.45))
        cam, w, h = game_camera(camera_json, f"cam {name}")
        render(cam, w, h, OUT / f"clay_{name}.png")


main()
