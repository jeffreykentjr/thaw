#!/usr/bin/env python3
"""Author optional spacious world prototypes, separate from curated missions."""

from __future__ import annotations

import argparse
import math
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.worlds.collection import MISSIONS, mission_config  # noqa: E402

# Existing behavior remains in the source mission. These prototypes change
# public geometry, initial terrain and observed discovery distance only.
PROTOTYPES = {
    "ice_excavation": ("first_supply", 2.4, "frozen", 0.0),
    "geothermal_workcamp": ("field_emergency", 2.1, "thawed", 0.72),
    "living_basin": ("living_colony", 2.4, "overgrown", 0.78),
}

# Positions and route pairs are authored together. Site indices refer to the
# preserved source ordering; actual route endpoints retain arbitrary zone IDs.
COMPOSITIONS = {
    "ice_excavation": (
        [(-230., -60.), (-340., -80.), (-410., 50.), (-260., 100.)],
        [(0, 1), (1, 2), (2, 3), (1, 4), (3, 4)],
        ["Ice cutting", "Shelter ridge", "Melt pocket", "Outer shelf"],
    ),
    "geothermal_workcamp": (
        [(210., 80.), (250., -150.), (400., -170.), (425., 0.),
         (300., 220.), (500., 250.), (550., 60.), (690., -120.),
         (710., 100.), (650., 290.), (800., 320.)],
        [(0, 1), (0, 2), (1, 4), (1, 5), (2, 3), (3, 4), (3, 7),
         (4, 6), (5, 6), (5, 10), (6, 8), (7, 8), (8, 9),
         (9, 10), (9, 11), (10, 11)],
        ["Steam excavation", "Cold stores", "Basalt cutting", "Vent junction",
         "Warm basin", "Upper vents", "Mineral crossing", "Ash shelf",
         "Cooling flats", "Outer fumaroles", "Far survey"],
    ),
    "living_basin": (
        [(210., -100.), (220., 100.), (370., -150.), (400., 90.),
         (560., -120.), (560., 100.), (730., -100.), (760., 120.),
         (910., -130.), (940., 120.), (1100., 0.)],
        [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (3, 5), (4, 6),
         (5, 6), (5, 7), (6, 8), (7, 8), (7, 9), (8, 10),
         (9, 11), (10, 11)],
        ["Mineral ledge", "Trellis grove", "Lower bank", "Living crossing",
         "Stone bank", "Moss reach", "Crystal bank", "Upper grove",
         "Outer mineral shelf", "Far living bank", "Valley head"],
    ),
}


# The living basin keeps the colony's two diets and finite shared living
# stock, so its briefing differs from the source mission's.
BRIEFINGS = {
    "living_basin": "Cross the open basin and bring heat and living samples home.",
}


def briefing(name: str) -> str:
    """The one-line briefing written as a comment at the top of the file."""
    text = BRIEFINGS.get(name, MISSIONS[PROTOTYPES[name][0]][4])
    return name.replace("_", " ").capitalize() + ": " + text


def author(name: str, *, distinct_routes: bool = False) -> dict:
    source, spacing, terrain, thaw = PROTOTYPES[name]
    config = mission_config(source)
    home = config["outpost"]["zone_id"]
    zones = config["map"]["zones"]
    for zone in zones:
        pos = zone["position"]
        pos["x"] = round(pos["x"] * spacing, 3)
        pos["y"] = round(pos["y"] * spacing, 3)
        if zone["zone_id"] != home:
            zone["initial_terrain"] = terrain
            zone["initial_thaw_level"] = thaw
    # Keep resources away from camp so its service court has room to breathe.
    # The emergency template's special camp resource moves to the first site.
    if name == "geothermal_workcamp":
        ore_site = zones[1]["zone_id"]
        for resource in config["resources"]:
            if resource["zone_id"] == home:
                resource["zone_id"] = ore_site
        zones[1]["name"] = "Steam excavation"
    if name == "ice_excavation":
        for zone, title in zip(zones[1:],
                               ("Ice cutting", "Shelter ridge", "Melt pocket", "Outer shelf")):
            zone["name"] = title
    config["agents"]["perception_range"] = 450.0
    if distinct_routes:
        positions, edges, names = COMPOSITIONS[name]
        if len(zones) != len(positions) + 1:
            raise ValueError("source mission changed; review its authored composition")
        for zone, (x, y), title in zip(zones[1:], positions, names):
            zone["position"] = {"x": x, "y": y}
            zone["name"] = title
        config["map"]["routes"] = [
            {"route_id": index, "zone_a": zones[a]["zone_id"],
             "zone_b": zones[b]["zone_id"], "initial_traversable": True,
             "base_traversal_cost": 1.0}
            for index, (a, b) in enumerate(edges)
        ]
    # This is a geometric authoring guard, not evidence of a winning mission.
    assert min(math.hypot(z["position"]["x"], z["position"]["y"])
               for z in zones if z["zone_id"] != home) > 175.0
    assert all(r["zone_id"] != home for r in config["resources"])
    return config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--distinct-routes", action="store_true",
                        help="author an ice shelf, separated vent loops and a two-bank valley")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name in PROTOTYPES:
        path = args.out_dir / f"{name}.toml"
        path.write_text("# Optional prototype. Legal play and installed visual acceptance are separate.\n"
                        f"# {briefing(name)}\n"
                        + toml.dumps(author(name, distinct_routes=args.distinct_routes)))
        print(path)


if __name__ == "__main__":
    main()
