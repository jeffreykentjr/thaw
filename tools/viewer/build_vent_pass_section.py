"""The vent pass between Cinder Gap and Ember Flats, as one Blender scene.

Run with Blender 5.2 in background mode:

    VP_EXPORT=DIR VP_OUT=OUT VP_CAMERAS=seat=DIR1,full=DIR2 \\
        blender -b -t 6 --python tools/viewer/build_vent_pass_section.py

Bake with ``--route-clear 5``: the public corridor's bank crest sits 9-15 m
from the route, and a wider clearance leaves a narrow crest that the 2 m
terrain grid draws as a sawtooth on the diagonal. Inside 5 m the tread
keeps its public height.

``VP_EXPORT`` is a ``THAW_LANDFORM_EXPORT`` directory over the pass (the grid
the section is authored on); ``VP_CAMERAS`` names the exports whose
``camera.json`` to render. Writes ``OUT/target.npy``, ``classes.npy``,
``regions.npy`` and ``clay_<camera>.png``, which
``bake_landform_patch.py`` turns into ``vent_pass_section_v1``.

The pass is a warm ochre vent bed along the public routes, walled by chunky
rock masses: broad planar blocks with steep joints, their tops tilted
toward the key light so they read as lit planes, not sawtooth ridges. The
site floors and route treads keep their public height.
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
    terrace,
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

EXPORT = Path(os.environ["VP_EXPORT"])
OUT = Path(os.environ.get("VP_OUT", "/tmp/vent_pass_section"))
OUT.mkdir(parents=True, exist_ok=True)
# Snow on the banks, 0 to 1. The full-map target wants snow-capped ridges
# here, but the seat_3244 target sees the same banks as warm bare canyon
# rock, and any snow in its frame fails its value band (A/B landform_cp3b:
# every frost above 0 dropped seat_3244 from 5 to 2 or 3 hits locally).
FROST = float(os.environ.get("VP_FROST", "0.0"))
NEAR = float(os.environ.get("VP_NEAR", "50.0"))

# Public sites: Ember Flats and Cinder Gap, and the station to the east.
ZONES = [(-120.0, 60.0, 30.0), (-80.0, 0.0, 26.0), (0.0, 0.0, 40.0)]
# Toward the key light in map (x, y): the viewer's sun sits at (-115, 85).
SUN = np.array([-115.0, 85.0]) / np.hypot(115.0, 85.0)


def author(ex: dict):
    ground = ex["ground"].astype(np.float64)
    x, y = ex["x"].astype(np.float64), ex["y"].astype(np.float64)
    route = ex["route"].astype(np.float64)
    cell = ex["meta"]["cell"]
    site = np.full(x.shape, 1e9)
    for zx, zy, zr in ZONES:
        site = np.minimum(site, np.hypot(x - zx, y - zy) - zr)

    # The bed: the public ground with its small relief kept and its large
    # ridges removed, so the routes run through one open floor.
    low = blur(ground, 20.0 / cell)
    bed = np.minimum(low, 1.5) + (ground - low) * 0.15
    bed += (fbm(x, y, 6.0, 71, 3) - 0.5) * 0.5

    # Where rock rises: two banks hugging the pass, higher further out,
    # with a few peaks along each so the masses group rather than tile.
    open_floor = np.minimum(route - 12.0, site)
    envelope = smooth(0.0, 18.0, open_floor)
    peaks = 10.0 + 16.0 * fbm(x, y, 60.0, 73) ** 1.3 + 6.0 * smooth(20.0, 60.0, open_floor)
    # Gaps split the banks into separate masses with open saddles.
    groups = smooth(0.30, 0.52, fbm(x, y, 42.0, 77))
    mass = relax(envelope * peaks * (0.3 + 0.7 * groups), 3)
    smooth_mass = mass
    # Broad tops: gentle terraces so a silhouette steps down in ledges.
    mass = terrace(mass, 4.5, 0.0, 2.2) * 0.6 + mass * 0.4

    # Facets: each cell of a coarse pattern is the plane through the mass
    # at the cell point, tipped toward the key light. Planes meet in
    # shallow creases, so a ridge reads as broad lit faces, stepped not
    # sawtooth. Two pattern sizes vary the facet scale.
    def lookup(values, px, py):
        m = ex["meta"]
        fx = np.clip((px - m["min"][0]) / cell, 0, values.shape[1] - 1.001)
        fy = np.clip((py - m["min"][1]) / cell, 0, values.shape[0] - 1.001)
        ix, iy = fx.astype(int), fy.astype(int)
        tx, ty = fx - ix, fy - iy
        a = values[iy, ix] * (1 - tx) + values[iy, ix + 1] * tx
        b = values[iy + 1, ix] * (1 - tx) + values[iy + 1, ix + 1] * tx
        return a * (1 - ty) + b * ty

    gy, gx = np.gradient(mass, cell)
    rock = np.zeros_like(x)
    for size, seed in ((17.0, 3.1), (10.0, 7.7)):
        f1, f2, rand, cx, cy = voronoi_cells(x, y, size, seed)
        h = lookup(mass, cx, cy)
        sx = lookup(gx, cx, cy) * (0.8 + 0.4 * rand)
        sy = lookup(gy, cx, cy) * (0.8 + 0.4 * rand)
        tip = 0.12 + 0.12 * rand
        facet = h + (x - cx) * (sx - SUN[0] * tip) + (y - cy) * (sy - SUN[1] * tip)
        crease = (1.0 - smooth(0.0, 1.4, f2 - f1)) * (0.4 + 0.5 * smooth(2.0, 10.0, h))
        # A facet may lean off the mass but never spikes past it.
        facet = np.clip(facet, mass - 2.5, mass + 1.2)
        layer = np.clip(facet - crease, 0.0, None) * smooth(0.5, 2.0, mass)
        rock = np.maximum(rock, layer if size > 12 else layer * 0.92)
    # Ridge lines and gullies, as on the west massif: crests sharpened,
    # then runoff routed over the smooth mass cuts down the faces, fading
    # out before the foot so the bed, the tread and the site floors are
    # untouched.
    rock = np.clip(sharpen(rock, cell, 6.0, 0.4), 0.0, None)
    cut = gullies(smooth_mass, x, y, cell, float(os.environ.get("VP_GULLY", "5.5")), 79, area=(14.0, 160.0))
    rock = np.clip(rock - cut * smooth(1.5, 6.0, rock), rock * 0.3, None)
    # A talus skirt of small boulders along each mass's foot.
    t1, t2, trand, _, _ = voronoi_cells(x, y, 3.5, 9.3)
    boulders = np.clip(1.0 - t1 / 2.2, 0, 1) ** 0.7 * (0.5 + trand) * 1.2
    skirt = smooth(0.2, 2.0, rock) * (1 - smooth(3.0, 7.0, rock))
    rock = np.maximum(rock, boulders * skirt * envelope)

    authored = bed + rock
    authored = relax(authored, 1)
    region = smooth(-228.0, -205.0, x) * (1.0 - smooth(-48.0, -25.0, x))
    region *= smooth(-68.0, -48.0, y) * (1.0 - smooth(145.0, 168.0, y))
    target = ground * (1 - region) + authored * region

    slope = np.hypot(*np.gradient(target, cell))
    raised = smooth(0.8, 2.5, rock) * region
    # Snow holds on the banks' gentler faces and tops; rock shows only on
    # steep faces (about 40 degrees and up) and in the creases.
    steep = smooth(0.8, 1.2, slope)
    # Inner canyon walls stay warm bare rock, as the seat view sees them:
    # faces that slope down toward the corridor within reach of it. Snow
    # caps the outer faces and the tops further out, which the full map
    # sees.
    hy, hx = np.gradient(target, cell)
    ry, rx = np.gradient(route, cell)
    toward = (hx * rx + hy * ry) / np.maximum(np.hypot(hx, hy) * np.hypot(rx, ry), 1e-6)
    near = 1.0 - smooth(NEAR, NEAR + 24.0, open_floor)
    inner = np.clip(near * np.maximum(smooth(-0.1, 0.4, toward), 1.0 - smooth(18.0, 32.0, open_floor)), 0, 1)
    # Snow only on the tops well away from the corridor.
    far = smooth(NEAR, NEAR + 24.0, open_floor)
    snowy = raised * (1 - steep) * (1 - inner) * far * smooth(1.5, 4.0, rock)
    # Every raised face is authored: rock wherever the snow does not hold,
    # so the rules never fill the banks with their own snow.
    rocky = raised
    masks = {
        "snow": snowy,
        "face": rocky,
        "ice": np.zeros_like(x),
        "bed": (1 - rocky) * region * (1 - smooth(8.0, 20.0, open_floor)),
        "talus": skirt * envelope * region,
        "mineral": np.zeros_like(x),
    }
    return target.astype(np.float32), masks, rocky, steep, region


def class_weights(masks, rocky, region):
    """Authored layer weights for (snow, rock, gravel, vent), baked with
    ``--layers snow,rock,gravel,vent``: snow on the banks' gentle faces,
    rock on their steep faces, the warm vent floor on the bed with gravel at
    its edges and in the talus, nothing elsewhere so the rules fill it."""
    # The banks carry a partial frost, not full snow: it lifts the rock
    # out of the darkest values on the full map without adding bright snow
    # to the seat's canyon view, whose target is dark and warm.
    snow = np.clip(masks["snow"], 0, 1) * FROST
    rock = np.clip(rocky - snow, 0, 1)
    bed = np.clip(masks["bed"], 0, 1) * (1 - rock) * (1 - snow)
    vent = bed * 0.7
    gravel = np.clip(bed * 0.25 + masks["talus"] * 0.5 * (1 - rock), 0, 1) * (1 - snow)
    w = np.stack([snow, rock, gravel, vent], axis=-1)
    return (w * region[..., None]).astype(np.float32)


def main():
    clear()
    ex = load_export(EXPORT)
    target, masks, rocky, steep, region = author(ex)
    np.save(OUT / "target.npy", target)
    np.save(OUT / "classes.npy", class_weights(masks, rocky, region))
    np.save(
        OUT / "regions.npy",
        np.stack(
            [np.zeros_like(target), masks["face"], np.zeros_like(target), masks["talus"]], axis=-1
        )
        .clip(0, 1)
        .astype(np.float32),
    )
    colors = clay_colors(masks, target.shape)
    tread = 1.0 - smooth(3.0, 5.0, ex["route"])
    colors = colors * (1 - tread[..., None]) + np.array([0.55, 0.40, 0.26]) * tread[..., None]
    heightfield_object("ground", ex, target, colors)
    lights()
    for item in filter(None, os.environ.get("VP_CAMERAS", "").split(",")):
        name, path = item.split("=")
        camera_json = json.loads((Path(path) / "camera.json").read_text())
        for i, s in enumerate(camera_json["scientists"]):
            cylinder(f"scientist {name} {i}", [s[0], s[2], s[1]], 19.0, 3.2, (0.85, 0.25, 0.45))
        cam, w, h = game_camera(camera_json, f"cam {name}")
        render(cam, w, h, OUT / f"clay_{name}.png")


main()
