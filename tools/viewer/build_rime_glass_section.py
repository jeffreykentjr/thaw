"""One Rime-to-Glass route section, authored as a single Blender scene.

Run with Blender 5.2 in background mode:

    RG_EXPORT=DIR RG_OUT=OUT blender -b -t 6 --python tools/viewer/build_rime_glass_section.py

``RG_EXPORT`` is a ``THAW_LANDFORM_EXPORT`` directory from the real Glass
restricted seat (see ``bake_landform_patch.py``). ``RG_CAMERAS`` lists more
export directories whose ``camera.json`` should also be rendered (for example
the 900 px seat, full and follow cameras), each as ``name=dir``.
``RG_MODE=baseline`` renders the public ground unchanged.

The scene is built from the exported public ground (analytic relief, masses,
route bed and the already visible Rime field), so every authored height is a
change to what the viewer draws. It writes ``OUT/target.npy``, the authored
absolute ground on the export grid, which ``bake_landform_patch.py`` turns
into a runtime patch, and ``OUT/clay_<camera>.png`` renders at the game
cameras. The section has one continuous snow cap, an exposed stratified
face, a basin bed, a talus toe, an intact road cut, and mineral masses
rooted in the bed. Clay proxies for the scientist and mineral masses are
review-only and never baked.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake_landform_patch import load_export, smooth  # noqa: E402
from landform_lib import (  # noqa: E402
    clay_colors,
    clear,
    cylinder,
    fbm,
    game_camera,
    heightfield_object,
    lights,
    material,
    render,
    segment_distance,
    terrace,
    voronoi,
)

EXPORT = Path(os.environ["RG_EXPORT"])
OUT = Path(os.environ.get("RG_OUT", "/tmp/rime_glass_section"))
MODE = os.environ.get("RG_MODE", "candidate")
OUT.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------- authoring


FOOT = [
    (20, 2), (60, 5), (95, 1), (125, 6), (155, 1), (185, -1), (212, 2),
    (236, 14), (254, 34), (266, 60), (272, 92), (276, 130),
]
# Mineral masses rooted in the bed, authored positions (not resource nodes).
MINERALS = [(214, 20, 1.0), (236, 52, 0.85), (196, 68, 0.75)]
# The spur the road cuts through between Rime Shelf and Glass Basin.
SPUR = ((138, 4), (135, 44))
BED = -1.4


def signed_foot_distance(x, y, with_along=False):
    """Distance to the foot line, positive inside the cliff, and optionally
    the arc length along the foot line of the nearest point."""
    best = np.full(x.shape, 1e9, dtype=np.float64)
    sign = np.ones(x.shape)
    along = np.zeros(x.shape)
    start = 0.0
    for (ax, ay), (bx, by) in zip(FOOT[:-1], FOOT[1:]):
        dx, dy = bx - ax, by - ay
        length = float(np.hypot(dx, dy))
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.hypot(x - ax - t * dx, y - ay - t * dy)
        cross = dx * (y - ay) - dy * (x - ax)
        closer = d < best
        best = np.where(closer, d, best)
        sign = np.where(closer, np.where(cross < 0, 1.0, -1.0), sign)
        along = np.where(closer, start + t * length, along)
        start += length
    if with_along:
        return best * sign, along
    return best * sign


def author(ex: dict) -> tuple[np.ndarray, dict]:
    """The authored absolute ground and the class masks used for clay color."""
    ground = ex["ground"].astype(np.float64)
    x, y = ex["x"].astype(np.float64), ex["y"].astype(np.float64)
    route = ex["route"].astype(np.float64)
    zeros = np.zeros_like(ground)
    masks = {
        k: zeros.copy()
        for k in (
            "snow", "face", "ice", "bed", "talus", "mineral", "basin", "shelf", "sweep", "blocks",
            "glass_toe",
        )
    }
    if MODE == "baseline":
        return ground.copy(), masks

    cellm = ex["meta"]["cell"]
    d, arc = signed_foot_distance(x, y, with_along=True)
    # Bays and buttresses: the foot wanders at two scales.
    d += 7.0 * (fbm(x, y, 55.0, 3) - 0.5) * 2 + 2.5 * (fbm(x, y, 14.0, 4) - 0.5) * 2
    # Jointed columns: blocks along the face set back by different amounts.
    along = x * 0.85 - y * 0.5
    c1, c2, ccell = voronoi(along, d * 0.25, 11.0, 4.1)
    d_block = d + (ccell - 0.5) * 6.0
    # Cliff top varies along its length; it never drops below a wall.
    top = 24.0 + 18.0 * fbm(x, y, 70.0, 7) + 0.10 * np.clip(d - 18, 0, 40)
    run = 16.0 + 7.0 * fbm(x, y, 40.0, 11)
    s = np.clip(d_block / run, 0.0, 1.0)
    lin = 4.0 + (top - 4.0) * (1.0 - (1.0 - s) ** 1.8)
    spacing = 3.4 + 2.2 * fbm(x, y, 80.0, 12)
    beds = terrace(lin, spacing, 0.05 * (x - 150.0) + 0.03 * y, 3.5)
    face_mask = smooth(-0.5, 1.5, d_block) * (1.0 - smooth(run - 2.0, run + 3.0, d_block))
    # Softer bedding: the wall reads as sweeping faces, with a few ledges.
    # Mostly sculpted slope with a little bedding, so the wall reads as
    # carved ice faces rather than grey striation bands.
    bedding = float(os.environ.get("RG_BEDDING", "0.25"))
    face = lin * (1.0 - bedding) + beds * bedding
    # A few ice gullies at irregular places, not a regular comb.
    gully_line = np.abs(np.sin(along * 0.052 + 3.0 * fbm(x, y, 40.0, 5)))
    gully = (1.0 - smooth(0.0, 0.16, gully_line)) * face_mask
    gully *= smooth(0.52, 0.68, fbm(x, y, 70.0, 9))
    face -= gully * 4.0 * (0.3 + 0.7 * s)
    # Talus toe: a concave apron of broken rock below the face.
    # A scree apron strewn with blocks that grow larger toward the foot of
    # the wall, as rockfall sorts them.
    toe_w = 14.0 + 6.0 * fbm(x, y, 25.0, 13)
    q = np.clip((d_block + toe_w) / toe_w, 0.0, 1.0)
    b1, b2, bcell = voronoi(x, y, 4.6, 8.3)
    s1, s2, scell = voronoi(x, y, 2.1, 6.2)
    block_size = 0.8 + 2.2 * q
    blocks = np.clip(1.0 - b1 / (1.2 + 1.6 * q), 0, 1) ** 0.5 * block_size * (0.5 + bcell)
    blocks *= smooth(0.35, 0.6, bcell)
    chips = np.clip(1.0 - s1 / 1.1, 0, 1) ** 0.8 * (0.3 + 0.7 * scell) * 0.7
    rubble = np.maximum(blocks, chips) * smooth(0.05, 0.3, q)
    rubble += (fbm(x, y, 1.4, 19, 2) - 0.5) * 0.4
    toe = 4.0 * q**2.0 + rubble * (1.0 - q * 0.3)
    lip = np.exp(-(((d_block - run - 1.5) / 2.2) ** 2)) * 1.2
    # The cap is a snow shelf only near the edge; further back it breaks
    # into ridges and rejoins the public ridge line.
    # Behind the edge the cap climbs into wind-swept spurs that run
    # downslope, square to the foot line, with gullies between them.
    phase = arc * (2 * np.pi / 38.0) + 4.0 * fbm(x, y, 55.0, 51) + 1.2 * fbm(x, y, 18.0, 52)
    spur = 0.5 + 0.5 * np.cos(phase)
    spur = spur * spur * (3 - 2 * spur)
    # The massif rises behind the edge and comes back down before the
    # section's far side, so it never meets the edge fade as a knife.
    back_rise = smooth(4.0, 55.0, d_block - run) * smooth(-104.0, -62.0, y)
    massif = 6.0 + 14.0 * fbm(x, y, 70.0, 57)
    ridged = top + back_rise * (massif + 12.0 * spur * (0.5 + fbm(x, y, 45.0, 59))) + (
        fbm(x, y, 12.0, 53) - 0.5
    ) * 2.0
    cap = top + lip + (fbm(x, y, 9.0, 23) - 0.5) * 1.6
    cap = cap * (1 - smooth(6.0, 26.0, d_block - run)) + ridged * smooth(6.0, 26.0, d_block - run)
    cliff = np.where(d_block < 0, toe, np.where(d_block < run, face, cap))
    # West of Rime Shelf the wall dies into the hills instead of stopping.
    west = smooth(45.0, 115.0, x)
    cliff = BED + cliff * west

    # Slate basin bed: fractured plates in front of the toe.
    f1, f2, cell = voronoi(x, y, 7.5, 1.7)
    crack = 1.0 - smooth(0.0, 0.7, f2 - f1)
    plates = (cell - 0.5) * 0.5 - crack * 0.35 + (fbm(x, y, 2.0, 29, 2) - 0.5) * 0.25
    # The basin is a warped oval sunk below the valley floor, its shore
    # feathered over about 12 m so it reads as a depression, not a slab.
    bx = (x - 205.0) / 78.0
    by = (y - 42.0) / 58.0
    basin_r = np.hypot(bx, by) + 0.16 * (fbm(x, y, 40.0, 95) - 0.5) * 2
    shore = smooth(1.08, 0.82, basin_r)
    bed = BED - 0.8 * shore + plates * shore
    bed_region = shore
    front = smooth(-8.0, -20.0, d)
    in_bed = bed_region * front

    # Mineral beds: dark fractured outcrops the minerals grow from.
    pedestal = zeros.copy()
    mineral = zeros.copy()
    for mx, my, size in MINERALS:
        r = np.hypot(x - mx, y - my) / (12.0 * size)
        o1, o2, ocell = voronoi(x, y, 4.0, mx * 0.37)
        blocky = 0.75 + 0.5 * ocell - 0.6 * (1.0 - smooth(0.0, 0.5, o2 - o1))
        mound = np.clip(1.0 - r**2, 0.0, 1.0) ** 0.9 * 4.8 * size * blocky
        pedestal = np.maximum(pedestal, mound)
        mineral = np.maximum(mineral, smooth(1.0, 0.5, r))

    # Road cut: a stratified rib off the cliff crosses the route and the
    # road cuts through it with near-vertical walls.
    sd, st = segment_distance(x, y, *SPUR)
    # The rib narrows and drops beyond the road so the far half is a low
    # broken shoulder, not a second hill.
    rib_w = 15.0 - 6.0 * smooth(0.5, 0.8, st)
    rib = np.clip(1.0 - (sd / rib_w) ** 2, 0.0, 1.0) ** 0.55 * (13.0 - 8.0 * smooth(0.45, 0.8, st))
    rib = terrace(rib, 3.0, 0.0, 3.0) * 0.6 + rib * 0.4
    j1, j2, jcell = voronoi(x, y, 5.0, 3.3)
    rib -= (1.0 - smooth(0.0, 0.8, j2 - j1)) * 1.2 * (rib > 2.0)
    rib += (jcell - 0.5) * 2.0 * (rib > 2.0) + (fbm(x, y, 4.0, 31, 3) - 0.5) * 1.2
    cut = smooth(8.5, 10.0, route)
    spur_h = BED + rib * cut

    # Foreground: the public escarpment top, relaxed (its 3 m field
    # facets) and broken by a few snow-buried outcrops.
    k = int(round(4.0 / cellm))
    pad = np.pad(ground, k, mode="edge")
    relaxed = np.zeros_like(ground)
    for oy in range(-k, k + 1, max(1, k // 2)):
        for ox in range(-k, k + 1, max(1, k // 2)):
            relaxed += pad[k + oy : k + oy + ground.shape[0], k + ox : k + ox + ground.shape[1]]
    relaxed /= len(range(-k, k + 1, max(1, k // 2))) ** 2
    # The near rim is kept low so the basin opens toward the camera; it
    # climbs back to the public escarpment further out.
    rim = BED + 0.6 + 11.0 * smooth(78.0, 150.0, y) ** 1.3 + (fbm(x, y, 18.0, 41) - 0.5) * 3.0
    rim = rim * (1 - smooth(150.0, 200.0, y)) + relaxed * smooth(150.0, 200.0, y)
    # Continuous ridge spines across the near rim, running east-west: a
    # long windward slope to the north carved by drift flutes, and a steep
    # lee face to the south that falls into shadow toward the lower right
    # of the screen. Height rises and falls along each crest.
    outcrop = zeros.copy()
    spine_face = zeros.copy()
    for c0, height, seed in ((118.0, 9.0, 101), (162.0, 12.0, 102), (204.0, 10.0, 103)):
        crest = c0 + 9.0 * (fbm(x, x * 0 + c0, 70.0, seed) - 0.5) * 2 + 4.0 * np.sin(x * 0.021 + seed)
        v = y - crest
        along = 0.45 + 0.75 * fbm(x, x * 0 + c0, 45.0, seed + 7)
        span = smooth(60.0 + (seed % 3) * 15.0, 95.0 + (seed % 3) * 15.0, x)
        span *= 1.0 - smooth(290.0, 320.0, x)
        windward = np.clip(1.0 + v / 24.0, 0.0, 1.0) ** 1.4 * (v <= 0)
        lee = np.clip(1.0 - v / 6.5, 0.0, 1.0) ** 0.6 * (v > 0)
        flutes = 1.0 - 0.18 * np.abs(np.sin(x * 0.22 + 2.0 * fbm(x, y, 20.0, seed + 9))) * (v < -2.0)
        h = height * along * span * (windward + lee) * flutes
        outcrop = np.maximum(outcrop, h)
        spine_face = np.maximum(spine_face, (v > 0) * smooth(1.5, 3.5, h))
    fore = smooth(84.0, 100.0, y)
    foreground = rim + outcrop * fore

    region = smooth(28.0, 50.0, x) * (1.0 - smooth(310.0, 335.0, x))
    region *= smooth(-108.0, -90.0, y) * (1.0 - smooth(205.0, 225.0, y))
    valley = bed * in_bed + (BED + 0.6) * (1 - in_bed)
    valley = valley + pedestal
    authored = np.where(d_block > -toe_w, np.maximum(cliff, valley), valley)
    authored = np.maximum(authored, spur_h)
    back = smooth(30.0, 60.0, d)
    authored = authored * (1 - back) + np.maximum(ground, authored) * back
    # The valley ends at the public escarpment on the near side.
    near = smooth(60.0, 84.0, y) * smooth(-10.0, 10.0, -d)
    authored = authored * (1 - near) + np.maximum(foreground, authored * 0 + BED + 0.6) * near
    # Relax one-sample seams from the cell patterns (two 3 x 3 box passes).
    for _ in range(2):
        pad = np.pad(authored, 1, mode="edge")
        authored = sum(
            pad[1 + oy : 1 + oy + authored.shape[0], 1 + ox : 1 + ox + authored.shape[1]]
            for oy in (-1, 0, 1)
            for ox in (-1, 0, 1)
        ) / 9.0
    target = ground * (1 - region) + authored * region

    slope = np.hypot(*np.gradient(target, ex["meta"]["cell"]))
    masks["face"] = face_mask * region * (1 - near)
    masks["ice"] = np.clip(gully * 1.5, 0, 1) * region
    masks["talus"] = smooth(-toe_w - 2, -toe_w + 4, d_block) * (1 - smooth(-1, 1, d_block)) * region
    # The larger blocks read as rock, the ground between them as scree.
    masks["blocks"] = smooth(0.6, 1.4, blocks) * masks["talus"]
    # Grey scree only below the Glass Basin wall, where the toe sits in the
    # wall's shadow; the sunlit Rime reach keeps its warm gravel toe.
    masks["glass_toe"] = smooth(150.0, 175.0, x)
    masks["bed"] = in_bed * region
    masks["mineral"] = mineral * region
    flat = 1.0 - smooth(0.45, 0.8, slope)
    high = smooth(BED + 6.0, BED + 10.0, target)
    rib_mask = smooth(1.0, 2.5, spur_h - BED) * (1 - flat)
    masks["face"] = np.maximum(masks["face"], rib_mask * region)
    masks["mineral"] = np.maximum(masks["mineral"], smooth(0.8, 2.0, pedestal) * region)
    masks["face"] = np.maximum(masks["face"], spine_face * fore * near * region)
    # A continuous snow shelf along the cap edge and on ledges; further
    # back and on the rim, wind breaks the snow and ridge crests show rock.
    shelf = smooth(-1.0, 3.0, d_block - run) * (1 - smooth(14.0, 24.0, d_block - run))
    breakup = smooth(0.40, 0.62, fbm(x, y, 28.0, 61)) * (1 - smooth(0.25, 0.5, slope))
    # Wind comes across the spurs: their lee flank (falling phase) is
    # scoured to rock, the windward flank and crests hold snow.
    lee = smooth(0.1, 0.6, -np.sin(phase)) * smooth(0.25, 0.55, slope) * back_rise
    snow_back = back_rise * (1 - lee) * (1 - smooth(0.7, 1.0, slope))
    snow = np.maximum(shelf * west * (1 - smooth(0.6, 0.9, slope)), flat * breakup * west)
    snow = np.maximum(snow, snow_back * west * smooth(-2.0, 2.0, d_block - run))
    masks["face"] = np.maximum(masks["face"], lee * west * region)
    masks["snow"] = np.clip(snow * high * (1 - masks["face"] * 0.5), 0, 1)
    masks["ice"] = masks["ice"] * smooth(0.5, 0.9, slope)
    # Long streaks down the fall line: where the faces glaze to blue ice.
    masks["sweep"] = smooth(0.38, 0.62, fbm(arc, d * 0.18, 30.0, 91))
    masks["basin"] = np.clip(masks["bed"] * (1 - masks["mineral"]), 0, 1)
    masks["shelf"] = shelf * west * region
    return target.astype(np.float32), masks


# ---------------------------------------------------------------- scene


def minerals(masks_unused=None):
    """Review-only mineral clay: prism clusters on each pedestal."""
    mat = material("mineral clay", (0.62, 0.80, 0.88), 0.3)
    for k, (mx, my, size) in enumerate(MINERALS):
        rng = np.random.default_rng(100 + k)
        for i in range(6):
            angle = rng.uniform(0, 2 * np.pi)
            r = rng.uniform(0, 3.0) * size
            h = rng.uniform(8.0, 18.0) * size
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=rng.uniform(1.4, 2.6) * size, depth=h)
            obj = bpy.context.active_object
            obj.name = f"mineral {k} {i}"
            tilt = rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45)
            obj.rotation_euler = (tilt[0], tilt[1], rng.uniform(0, np.pi))
            px, py = mx + r * np.cos(angle), my + r * np.sin(angle)
            obj.location = (px, -py, MINERAL_BASE[k] + h * 0.35)
            obj.data.materials.append(mat)


MINERAL_BASE = {}


def class_weights(masks):
    """Authored layer weights for the terrain splat: snow, rock, gravel, ice.

    The basin bed is icy slate (ice over rock, frost in the cracks), the
    faces are glazed ice in long sweeps with rock between, the mineral beds
    are rock, the toe is a grey scree apron dusted with snow, and snow wins
    on the cap and ledges. Weights sum to at most 1; the rules fill the rest.
    """
    snow = np.clip(masks["snow"], 0, 1)
    # The faces are glazed ice in long sweeps, with rock between them.
    face = np.clip(masks["face"], 0, 1)
    ice_base = float(os.environ.get("RG_FACE_ICE", "0.35"))
    face_ice = face * (ice_base + 0.45 * masks["sweep"])
    rock = np.clip(np.maximum(face - face_ice, masks["mineral"]), 0, 1)
    # The scree apron is grey rock blocks with grit and a light snow
    # dusting between them. Gravel alone turned olive in the wall's blue
    # shadow; rock alone read saturated blue.
    talus = np.clip(masks["talus"], 0, 1)
    glass = talus * np.clip(masks["glass_toe"], 0, 1)
    blocks = np.clip(masks["blocks"], 0, 1)
    between = glass * (1 - blocks)
    dust = between * 0.25
    rock = np.maximum(rock, glass * (0.45 + 0.4 * blocks))
    # Warm grit between the blocks nets out near neutral in the blue
    # shadow, keeping the apron a low-saturation grey rather than blue;
    # elsewhere the toe stays warm gravel.
    gravel = between * 0.35 + (talus - glass)
    snow = np.maximum(snow, dust)
    ice = np.clip(np.maximum(masks["ice"], face_ice), 0, 1)
    bed = np.clip(masks["bed"], 0, 1) * (1 - rock) * (1 - gravel)
    ice = np.maximum(ice, bed * 0.85)
    rock = np.maximum(rock, bed * 0.15)
    rock = rock * (1 - snow)
    gravel = gravel * (1 - snow) * (1 - rock * (1 - talus))
    gravel = np.clip(gravel, 0, 1)
    ice = ice * (1 - snow) * (1 - rock * 0.5)
    w = np.stack([snow, rock, gravel, ice], axis=-1)
    total = w.sum(axis=-1, keepdims=True)
    return (w / np.maximum(total, 1.0)).astype(np.float32)


def main():
    clear()
    ex = load_export(EXPORT)
    target, masks = author(ex)
    np.save(OUT / "target.npy", target.astype(np.float32))
    np.save(OUT / "classes.npy", class_weights(masks))
    # Semantic regions for the material: basin floor, cliff face, cap
    # shelf, talus toe.
    np.save(
        OUT / "regions.npy",
        np.stack([masks["basin"], masks["face"], masks["shelf"], masks["talus"]], axis=-1)
        .clip(0, 1)
        .astype(np.float32),
    )
    (OUT / "anchors.json").write_text(
        json.dumps([{"kind": "mineral", "x": x, "y": y, "size": s} for x, y, s in MINERALS])
    )
    colors = clay_colors(masks, target.shape)
    # The route tread in warm clay, as the game reads it.
    if ex["route"] is not None:
        tread = 1.0 - smooth(3.0, 5.0, ex["route"])
        colors = colors * (1 - tread[..., None]) + np.array([0.55, 0.40, 0.26]) * tread[..., None]
    heightfield_object("ground", ex, target, colors)
    if MODE != "baseline":
        m = ex["meta"]
        for k, (mx, my, _) in enumerate(MINERALS):
            i = int(round((mx - m["min"][0]) / m["cell"]))
            j = int(round((my - m["min"][1]) / m["cell"]))
            MINERAL_BASE[k] = float(target[j, i]) - 1.0
        minerals()
    lights()
    cameras = [("seat", EXPORT)]
    for item in filter(None, os.environ.get("RG_CAMERAS", "").split(",")):
        name, path = item.split("=")
        cameras.append((name, Path(path)))
    for name, path in cameras:
        camera_json = json.loads((path / "camera.json").read_text())
        for i, s in enumerate(camera_json["scientists"]):
            cylinder(f"scientist {name} {i}", s[:1] + [s[2], s[1]], 19.0, 3.2, (0.85, 0.25, 0.45))
        cam, w, h = game_camera(camera_json, f"cam {name}")
        render(cam, w, h, OUT / f"clay_{MODE}_{name}.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"rime_glass_section_{MODE}.blend"))


main()
