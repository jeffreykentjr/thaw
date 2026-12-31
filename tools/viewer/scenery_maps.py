#!/usr/bin/env python3
"""Write the maps the viewer's scenery check dresses, one JSON file.

    .venv/bin/python tools/viewer/scenery_maps.py thaw-viewer/tests/art_fixtures/scenery_maps.json

Every mission and challenge map in the game, once each, then worlds from the
creator generator in all three layouts, half of them with two kinds of resource
at each site, and one of each with a crystal at the station, as older worlds had. The viewer's test
`scenery_stands_on_the_ground_and_apart` reads the file, so run this again
when a mission's map or the generator changes.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import tomllib
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.worlds.generate import LAYOUTS, generate  # noqa: E402

SEEDS = range(8)


def viewer_map(config: dict[str, Any]) -> dict[str, Any]:
    """An episode config's map as the viewer reads it."""
    places = {zone["zone_id"]: zone["position"] for zone in config["map"]["zones"]}
    station = config["outpost"]["zone_id"]
    return {
        "zones": [
            {"id": zone, "name": f"Zone {zone}", "x": at["x"], "y": at["y"],
             "is_outpost": zone == station}
            for zone, at in places.items()
        ],
        "routes": [
            {"id": route["route_id"],
             "a": [places[route["zone_a"]][axis] for axis in "xy"],
             "b": [places[route["zone_b"]][axis] for axis in "xy"]}
            for route in config["map"]["routes"]
        ],
        "resources": [
            {"id": index, "zone_id": node["zone_id"], "resource_type": node["resource_type"]}
            for index, node in enumerate(config["resources"])
        ],
    }


def maps() -> list[dict[str, Any]]:
    """Each distinct map with a name to report it by."""
    found: list[dict[str, Any]] = []
    for folder in ("missions", "challenges"):
        for path in sorted((ROOT / "thaw-viewer" / folder).glob("*.toml")):
            config = tomllib.loads(path.read_text())
            if "map" not in config:
                continue
            dressed = viewer_map(config)
            if all(other["map"] != dressed for other in found):
                found.append({"name": path.stem, "map": dressed})
    for layout in LAYOUTS:
        for seed in SEEDS:
            dressed = viewer_map(generate(seed, layout=layout))
            name = f"{layout} {seed}"
            if seed % 2:
                name += " mixed"
                nodes = dressed["resources"]
                kinds = [node["resource_type"] for node in nodes]
                nodes += [
                    {"id": len(nodes) + index, "zone_id": node["zone_id"],
                     "resource_type": kinds[(index + 1) % 3]}
                    for index, node in enumerate(nodes)
                ]
            found.append({"name": name, "map": dressed})
        home = viewer_map(generate(0, layout=layout))
        station = next(zone["id"] for zone in home["zones"] if zone["is_outpost"])
        home["resources"].append({
            "id": len(home["resources"]), "zone_id": station,
            "resource_type": "cryo_crystal"})
        found.append({"name": f"{layout} 0 station crystal", "map": home})
    return found


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    found = maps()
    args.output.write_text(
        "[\n" + ",\n".join(json.dumps(item, separators=(",", ":")) for item in found) + "\n]\n")
    print(f"{args.output}: {len(found)} maps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
