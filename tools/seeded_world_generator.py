#!/usr/bin/env python3
"""Generate small, playable map-layout and hazard variations from creator settings."""

from __future__ import annotations

import argparse
import hashlib
import heapq
import math
from pathlib import Path
import sys
import tomllib
from typing import Any

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import generate_spatial_episode, map_hazard_generator as g2  # noqa: E402


class WorldGenerationError(ValueError):
    """A selected layout or hazard cannot produce a playable episode."""


def _positions(layout: str, seed: int, zone_ids: list[int]) -> dict[int, dict[str, float]]:
    positions: dict[int, dict[str, float]] = {0: {"x": 0.0, "y": 0.0}}
    if layout == "crater":
        phase = (seed % 360) * math.pi / 180.0
        for index, zone_id in enumerate(zone for zone in zone_ids if zone != 0):
            angle = phase + index * (2.0 * math.pi / 6.0)
            radius = 92.0 + ((seed >> (index % 8)) & 7) * 2.0
            positions[zone_id] = {"x": round(radius * math.cos(angle), 3),
                                  "y": round(radius * math.sin(angle), 3)}
    elif layout == "ridge":
        for zone_id in zone_ids:
            if zone_id == 0:
                continue
            positions[zone_id] = {
                "x": float(zone_id * 58),
                "y": float(12 if zone_id % 2 else -12),
            }
    else:
        raise WorldGenerationError("layout must be crater or ridge")
    if set(positions) != set(zone_ids):
        raise WorldGenerationError("layout did not place every configured zone")
    return positions


def _route_ids_on_shortest_path(config: dict, source: int, target: int) -> list[int]:
    positions = {zone["zone_id"]: zone["position"] for zone in config["map"]["zones"]}
    neighbors: dict[int, list[tuple[float, int, int]]] = {zone: [] for zone in positions}
    for route in config["map"]["routes"]:
        a, b = route["zone_a"], route["zone_b"]
        weight = math.dist((positions[a]["x"], positions[a]["y"]),
                           (positions[b]["x"], positions[b]["y"]))
        neighbors[a].append((weight, b, route["route_id"]))
        neighbors[b].append((weight, a, route["route_id"]))
    pending = [(0.0, source, ())]
    best = {source: 0.0}
    while pending:
        distance, zone, path = heapq.heappop(pending)
        if zone == target:
            return list(path)
        if distance > best.get(zone, math.inf):
            continue
        for weight, neighbor, route_id in sorted(neighbors[zone]):
            candidate = distance + weight
            if candidate < best.get(neighbor, math.inf):
                best[neighbor] = candidate
                heapq.heappush(pending, (candidate, neighbor, path + (route_id,)))
    raise WorldGenerationError(f"no route from zone {source} to {target}")


def _make_routes(config: dict, profile: dict, key: bytes) -> None:
    zones = config["map"]["zones"]
    edges = g2._candidate_edges(zones, float(profile["max_route_length"]))
    zone_ids = {zone["zone_id"] for zone in zones}
    reached = {config["outpost"]["zone_id"]}
    chosen: list[tuple[int, int]] = []
    rng = g2.DigestRng(key)
    while reached != zone_ids:
        frontier = [edge for edge in edges if (edge[0] in reached) != (edge[1] in reached)]
        if not frontier:
            raise WorldGenerationError("selected shape cannot connect every zone")
        edge = rng.pick(frontier)
        chosen.append(edge)
        reached.update(edge)
    extras = [edge for edge in edges if edge not in chosen]
    if profile["extra_routes"] > len(extras):
        raise WorldGenerationError("selected shape has too few optional routes")
    for _ in range(profile["extra_routes"]):
        chosen.append(extras.pop(rng.below(len(extras))))
    config["map"]["routes"] = [
        {"route_id": index, "zone_a": a, "zone_b": b,
         "initial_traversable": True, "base_traversal_cost": 1.0,
         "initial_terrain": "frozen"}
        for index, (a, b) in enumerate(chosen)
    ]


def generate(profile_name: str, named_seed: str, layout: str,
             hazard: str) -> tuple[dict, dict[str, Any]]:
    """Build a fresh route graph and one selected hazard from a named seed."""
    config, _ = generate_spatial_episode.generate(profile_name, named_seed)
    spec, _, _ = g2.load_spec()
    profile = spec["profiles"][profile_name]
    seed = config["seed"]
    positions = _positions(layout, seed, sorted(zone["zone_id"] for zone in config["map"]["zones"]))
    for zone in config["map"]["zones"]:
        zone["position"] = positions[zone["zone_id"]]
    config["outpost"]["position"] = positions[config["outpost"]["zone_id"]]
    key = hashlib.sha256(f"layout-v1\0{layout}\0{hazard}\0{seed}".encode()).digest()
    _make_routes(config, profile, key)

    if hazard == "plague":
        config["map"]["route_storms"] = []
        check = g2.structural_check(config)
        hazard_report: dict[str, Any] = {
            "type": "plague", "zone_id": config["disasters"][0]["effect"]["zones"][0],
            "tick": config["disasters"][0]["trigger"]["tick"],
        }
    elif hazard == "route_storm":
        config["disasters"] = []
        path = _route_ids_on_shortest_path(
            config, config["agents"]["spawn_zone"], config["outpost"]["zone_id"])
        if not path:
            raise WorldGenerationError("route storm needs a nonempty remote-spawn path")
        end_tick = int(profile["hazard_tick_min"])
        config["map"]["route_storms"] = [{
            "route_ids": path, "start_tick": 1, "end_tick": end_tick,
            "slowdown_multiplier": 1.5,
        }]
        check = generate_spatial_episode.check_travel(
            config, float(profile["max_route_length"]))
        hazard_report = {"type": "route_storm", "route_ids": path,
                         "start_tick": 1, "end_tick": end_tick,
                         "slowdown_multiplier": 1.5}
    else:
        raise WorldGenerationError("hazard must be plague or route_storm")
    report = {
        "profile": profile_name, "named_seed": named_seed, "sim_seed": seed,
        "layout": layout, "hazard": hazard_report, "check": check,
        "benchmark_admitted": False,
    }
    return config, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("train", "heldout"), required=True)
    parser.add_argument("--seed", required=True)
    parser.add_argument("--layout", choices=("crater", "ridge"), required=True)
    parser.add_argument("--hazard", choices=("plague", "route_storm"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        config, report = generate(args.profile, args.seed, args.layout, args.hazard)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            "# Generated by tools/seeded_world_generator.py. Do not hand-edit.\n"
            f"# Recreate with --profile {args.profile} --seed {args.seed} "
            f"--layout {args.layout} --hazard {args.hazard}.\n\n"
            + toml.dumps(config))
        zones_reached = report["check"].get(
            "reachable_zones", report["check"].get("zones_reached"))
        print(f"Generated {args.output}: {args.layout} layout, {args.hazard} hazard, "
              f"seed {args.seed}; {zones_reached} zones reachable")
    except (WorldGenerationError, g2.GeneratorError, OSError, KeyError, TypeError,
            ValueError, tomllib.TOMLDecodeError) as exc:
        parser.exit(1, f"world generation failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
