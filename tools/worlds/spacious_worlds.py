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

from tools.worlds.collection import mission_config  # noqa: E402

# Existing behavior remains in the source mission. These prototypes change
# public geometry, initial terrain and observed discovery distance only.
PROTOTYPES = {
    "ice_excavation": ("first_supply", 2.4, "frozen", 0.0),
    "geothermal_workcamp": ("field_emergency", 2.1, "thawed", 0.72),
    "living_basin": ("living_colony", 2.4, "overgrown", 0.78),
}


def author(name: str) -> dict:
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
    if name == "living_basin":
        # The colony already has two diets and finite shared living stock.
        # Retain those consumers rather than inventing new animal behavior.
        config["scenario"]["description"] = (
            "Cross the open basin and bring heat and living samples home."
        )
    config["agents"]["perception_range"] = 450.0
    config["scenario"]["description"] = (
        name.replace("_", " ").capitalize() + ": "
        + config["scenario"]["description"]
    )
    # This is a geometric authoring guard, not evidence of a winning mission.
    assert min(math.hypot(z["position"]["x"], z["position"]["y"])
               for z in zones if z["zone_id"] != home) > 175.0
    assert all(r["zone_id"] != home for r in config["resources"])
    return config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name in PROTOTYPES:
        path = args.out_dir / f"{name}.toml"
        path.write_text("# Optional prototype. Legal play and installed visual acceptance are separate.\n"
                        + toml.dumps(author(name)))
        print(path)


if __name__ == "__main__":
    main()
