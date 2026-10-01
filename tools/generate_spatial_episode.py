#!/usr/bin/env python3
"""Make a G2 development episode with a seeded resource-site spawn."""

from __future__ import annotations

import argparse
import math
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import map_hazard_generator as g2  # noqa: E402


def check_travel(config: dict, max_route_length: float) -> dict:
    """Check that the simulator's point-zone travel graph serves every site."""
    if not math.isfinite(max_route_length) or max_route_length <= 0:
        raise g2.GeneratorError("route length limit must be positive and finite")
    zone_positions = {}
    for zone in config["map"]["zones"]:
        zone_id = zone["zone_id"]
        position = zone["position"]
        if (type(zone_id) is not int or zone_id in zone_positions
                or any(type(position.get(axis)) not in (int, float)
                       or not math.isfinite(position[axis]) for axis in ("x", "y"))):
            raise g2.GeneratorError("zone IDs and positions must be distinct and finite")
        zone_positions[zone_id] = position
    for a, point_a in zone_positions.items():
        for b, point_b in zone_positions.items():
            if a < b and math.dist((point_a["x"], point_a["y"]),
                                   (point_b["x"], point_b["y"])) < 1.0:
                raise g2.GeneratorError("zone centers must be at least one unit apart")

    start = config["agents"]["spawn_zone"]
    outpost = config["outpost"]["zone_id"]
    if type(config["agents"].get("count")) is not int or config["agents"]["count"] < 1:
        raise g2.GeneratorError("episode needs at least one scientist")
    if type(start) is not int or start not in zone_positions:
        raise g2.GeneratorError("scientist spawn zone is absent")
    if type(outpost) is not int or outpost not in zone_positions:
        raise g2.GeneratorError("outpost zone is absent")
    if config["outpost"]["position"] != zone_positions[outpost]:
        raise g2.GeneratorError("outpost position must match its zone center")
    sites = {node["zone_id"] for node in config["resources"]}
    if not sites or not sites <= zone_positions.keys():
        raise g2.GeneratorError("resource site has no map zone")

    routes = config["map"]["routes"]
    if [route["route_id"] for route in routes] != list(range(len(routes))):
        raise g2.GeneratorError("route IDs must be contiguous")
    neighbors = {zone: set() for zone in zone_positions}
    edges = set()
    for route in routes:
        a, b = route["zone_a"], route["zone_b"]
        edge = tuple(sorted((a, b)))
        if (a not in zone_positions or b not in zone_positions or a == b
                or edge in edges or route.get("initial_traversable") is not True):
            raise g2.GeneratorError("route is invalid, repeated, or blocked")
        length = math.dist((zone_positions[a]["x"], zone_positions[a]["y"]),
                           (zone_positions[b]["x"], zone_positions[b]["y"]))
        if length > max_route_length + 1e-6:
            raise g2.GeneratorError("route exceeds profile length limit")
        cost = route.get("base_traversal_cost")
        if type(cost) not in (int, float) or not math.isfinite(cost) or cost <= 0:
            raise g2.GeneratorError("route traversal cost must be positive and finite")
        neighbors[a].add(b)
        neighbors[b].add(a)
        edges.add(edge)

    reached = {start}
    pending = [start]
    while pending:
        for neighbor in neighbors[pending.pop()] - reached:
            reached.add(neighbor)
            pending.append(neighbor)
    missing = ({outpost} | sites) - reached
    if missing:
        raise g2.GeneratorError(f"outpost or resource sites unreachable from spawn: {sorted(missing)}")
    return {"spawn_zone": start, "outpost_zone": outpost,
            "resource_zones": sorted(sites), "reachable_zones": len(reached)}


def generate(profile_name: str, named_seed: str) -> tuple[dict, dict]:
    """Keep G2's seeded routes and hazard, then select a remote spawn."""
    config, _ = g2.generate(profile_name, named_seed)
    spec, _, _ = g2.load_spec()
    resource_zones = sorted({node["zone_id"] for node in config["resources"]
                             if node["zone_id"] != config["outpost"]["zone_id"]})
    if not resource_zones:
        raise g2.GeneratorError("remote spawn needs a resource site outside the outpost")
    config["agents"]["spawn_zone"] = resource_zones[config["seed"] % len(resource_zones)]
    g2.structural_check(config)
    check = check_travel(config, spec["profiles"][profile_name]["max_route_length"])
    return config, check


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("train", "heldout"), required=True)
    parser.add_argument("--seed", required=True, help="lowercase named generator seed")
    parser.add_argument("--output", type=Path, required=True, help="episode TOML path")
    args = parser.parse_args(argv)
    try:
        config, check = generate(args.profile, args.seed)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(toml.dumps(config))
    except (g2.GeneratorError, OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(1, f"invalid generated episode: {exc}\n")
    print(f"Generated {args.output}: spawn zone {check['spawn_zone']}, "
          f"outpost zone {check['outpost_zone']}, "
          f"{len(check['resource_zones'])} reachable resource zones")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
