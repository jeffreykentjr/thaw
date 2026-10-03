#!/usr/bin/env python3
"""Generate connected creator worlds. Connectivity is not a winning witness."""

from __future__ import annotations

import argparse
import copy
import math
from pathlib import Path
import random
import tomllib

import toml

ROOT = Path(__file__).resolve().parents[2]
LAYOUTS = ("basin", "ridge", "valley")


def generate(seed: int, *, zones: int = 12, layout: str = "basin",
             zone_ids: list[int] | None = None) -> dict:
    """Compose map, resource sites, and delivery goals from the player template.

    Zone IDs are labels, never array indices or distances. The first ID is the
    station. All sites are connected at the start; authored hazards can change
    routes later. Arbitrary seeds remain unverified until a simulator playthrough.
    """
    if type(seed) is not int or not 0 <= seed < 2 ** 64:
        raise ValueError("seed must be an unsigned 64-bit integer")
    if type(zones) is not int or not 3 <= zones <= 128:
        raise ValueError("zone count must be between 3 and 128")
    if layout not in LAYOUTS:
        raise ValueError(f"layout must be one of {LAYOUTS}")
    ids = list(range(zones)) if zone_ids is None else list(zone_ids)
    if len(ids) != zones or len(set(ids)) != zones or any(
        type(i) is not int or not 0 <= i <= 4_294_967_295 for i in ids
    ):
        raise ValueError("provide one unique unsigned 32-bit ID per zone")
    rng = random.Random(seed)
    phase = rng.uniform(0., math.tau)
    positions = [{"x": 0., "y": 0.}]
    width = math.ceil(math.sqrt(zones))
    for index in range(1, zones):
        if layout == "ridge":
            x = index * 74.
            y = math.sin(index * .9 + phase) * 32.
        elif layout == "valley":
            row, col = divmod(index, width)
            x = col * 85. + math.sin(row * .8 + phase) * 18.
            y = row * 92. + (col % 2) * 20.
        else:
            # Rings of six, twelve, eighteen... sites, with constant spacing.
            ring = 1
            remaining = index - 1
            while remaining >= 6 * ring:
                remaining -= 6 * ring
                ring += 1
            angle = phase + remaining * math.tau / (6 * ring)
            radius = ring * 95.
            x, y = math.cos(angle) * radius, math.sin(angle) * radius
        positions.append({"x": round(x + rng.uniform(-5., 5.), 3),
                          "y": round(y + rng.uniform(-5., 5.), 3)})
    config = tomllib.loads((ROOT / "episodes/nansen_first_supply.toml").read_text())
    config["seed"] = seed
    config["max_ticks"] = 9000
    config["map"] = {"zones": [], "routes": []}
    edges = set()
    for index, (zone_id, pos) in enumerate(zip(ids, positions)):
        config["map"]["zones"].append({
            "zone_id": zone_id, "name": "Station Nansen" if index == 0 else f"{layout.title()} Site {index}",
            "position": pos, "initial_terrain": "frozen", "initial_thaw_level": 0.,
        })
        if index:
            nearest = min(range(index), key=lambda j: math.dist(tuple(pos.values()), tuple(positions[j].values())))
            edges.add((nearest, index))
            # Extra local loops offer a choice when a route closes.
            if index > 1:
                neighbors = sorted(range(index), key=lambda j: math.dist(tuple(pos.values()), tuple(positions[j].values())))
                if math.dist(tuple(pos.values()), tuple(positions[neighbors[1]].values())) < 155.:
                    edges.add((neighbors[1], index))
    for route_id, (a, b) in enumerate(sorted(edges)):
        config["map"]["routes"].append({"route_id": route_id, "zone_a": ids[a], "zone_b": ids[b],
                                         "initial_traversable": True, "base_traversal_cost": 1.})
    station = ids[0]
    config["outpost"]["zone_id"] = station
    config["agents"]["spawn_zone"] = station
    config["agents"]["perception_range"] = 130.
    config["params"]["movement_speed"] = 3.
    sources = copy.deepcopy(config["resources"])
    config["resources"] = []
    for index in range(1, zones):
        resource = copy.deepcopy(sources[(index - 1) % len(sources)])
        resource["zone_id"] = ids[index]
        resource["quantity_max"] = 30.
        config["resources"].append(resource)
    # The minimum three-zone world still includes all three supply lanes.
    if zones == 3:
        resource = copy.deepcopy(sources[2])
        resource["zone_id"] = ids[2]
        config["resources"].append(resource)
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--zones", type=int, default=12)
    parser.add_argument("--layout", choices=LAYOUTS, default="basin")
    parser.add_argument("--zone-ids", help="Comma-separated IDs, station first")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ids = [int(v) for v in args.zone_ids.split(",")] if args.zone_ids else None
    config = generate(args.seed, zones=args.zones, layout=args.layout, zone_ids=ids)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("# Creator world. Not verified for human launch.\n" + toml.dumps(config))
    print(f"Wrote {args.zones} zones and {len(config['map']['routes'])} routes. No winning claim.")


if __name__ == "__main__":
    main()
