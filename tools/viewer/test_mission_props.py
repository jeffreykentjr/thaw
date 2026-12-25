"""Offline checks of the mission art builders."""

import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_cargo
import build_creature_stage
import build_depot
import build_overgrowth
import build_surge_pods


def test_the_leaf_maps_tile_and_every_leaf_survives_full_cover():
    shade, normal = build_overgrowth.tissue()
    assert shade.shape == (512, 512, 4) and normal.shape == (512, 512, 3)
    # The viewer cuts at .5, so closed cover must keep every texel.
    assert shade[..., 3].min() > 0.5
    # The wrap seam is no rougher than the inside.
    inside = np.abs(np.diff(shade[..., :3], axis=0)).mean()
    seam = np.abs(shade[0, :, :3] - shade[-1, :, :3]).mean()
    assert seam < 2 * inside
    # The ground hardly shows between the leaves.
    assert (shade[..., :3].max(-1) < 0.25).mean() < 0.08


def test_the_stage_puts_every_animal_in_the_zone_state_asked_for(tmp_path):
    out = tmp_path / "stage.json"
    build_creature_stage.main([str(out), "--terrain", "overgrown"])
    text = out.read_text()
    json.loads(text)
    for word in ("overgrown", "ore_mite", "trellis_grazer", '"grazer"'):
        assert word in text


def test_surge_pods_have_three_scenes_that_stay_under_a_scientist():
    doc = build_surge_pods.build().doc
    assert [scene["nodes"] for scene in doc["scenes"]] == [[0], [1], [2]]
    heights = []
    for mesh in doc["meshes"]:
        tops = [doc["accessors"][p["attributes"]["POSITION"]]["max"][1] for p in mesh["primitives"]]
        heights.append(max(tops))
        # Every scene has its lit sulfur.
        assert 1 in [p["material"] for p in mesh["primitives"]]
    # A scientist is 18.6 units tall, and the creep stays at the ankle.
    assert max(heights) < 9.3 and heights[2] < 1.8, heights


def test_every_good_fits_a_pack_slot_and_has_its_own_outline():
    source = (Path(__file__).parents[2] / "thaw-viewer/src/art/cargo.rs").read_text()
    names = re.search(r"enum Cargo \{(.*?)\n\}", source, re.S).group(1)
    variants = re.findall(r"^    (\w+),$", names, re.M)
    doc = build_cargo.build().doc
    assert len(doc["scenes"]) == 15
    # The depot's pod and cradle follow the goods and the stand.
    assert len(build_depot.build().doc["scenes"]) == len(variants) - 15 == 2
    *goods, _bay = doc["meshes"]
    sizes = set()
    for mesh in goods:
        spots = [doc["accessors"][p["attributes"]["POSITION"]] for p in mesh["primitives"]]
        low = np.min([a["min"] for a in spots], axis=0)
        high = np.max([a["max"] for a in spots], axis=0)
        # Meters, centered on the grip.
        assert (high - low).max() < 0.6 and np.abs(high + low).max() < 0.12, mesh.get("name")
        sizes.add(tuple(np.round(high - low, 2)))
    assert len(sizes) >= 8
