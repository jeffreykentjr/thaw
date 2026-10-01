#!/usr/bin/env python3
"""Generate a provisional G2 route map and scheduled hazard from an episode."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import tomllib
from typing import Any

import toml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SPEC = ROOT / "generators/g2_map_hazard_v1.toml"
RESOURCE_TYPES = {"geothermal_ore", "cryo_crystal", "xenoflora_sample"}
SEED_PATTERN = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}\Z")


class GeneratorError(ValueError):
    """A requested profile or generated episode is invalid."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_sha(data: dict[str, Any]) -> str:
    return _sha(json.dumps(data, sort_keys=True, separators=(",", ":"),
                           allow_nan=False).encode())


def _inside_root(root: Path, value: str) -> Path:
    if not isinstance(value, str) or not value:
        raise GeneratorError("base_episode needs a repository-relative path")
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise GeneratorError("base_episode must be a file inside the repository")
    return path


class DigestRng:
    """Counter-based SHA-256 draws, stable across Python versions."""

    def __init__(self, key: bytes):
        self.key = key
        self.counter = 0

    def below(self, upper: int) -> int:
        if upper <= 0:
            raise GeneratorError("empty generator choice")
        value = int.from_bytes(hashlib.sha256(
            self.key + self.counter.to_bytes(8, "big")).digest(), "big")
        self.counter += 1
        return value % upper

    def pick(self, values: list[Any]) -> Any:
        return values[self.below(len(values))]


def load_spec(path: Path = DEFAULT_SPEC, *, root: Path = ROOT) -> tuple[dict, dict, dict]:
    root = root.resolve()
    path = path.resolve()
    if not path.is_relative_to(root):
        raise GeneratorError("generator manifest must stay inside the repository")
    spec_bytes = path.read_bytes()
    spec = tomllib.loads(spec_bytes.decode())
    if (set(spec) != {"schema_version", "base_episode", "profiles"}
            or type(spec["schema_version"]) is not int or spec["schema_version"] != 1):
        raise GeneratorError("generator requires schema_version 1 and known fields")
    profiles = spec["profiles"]
    if not isinstance(profiles, dict) or set(profiles) != {"train", "heldout"}:
        raise GeneratorError("generator needs separate train and heldout profiles")
    for name, profile in profiles.items():
        if not isinstance(profile, dict) or set(profile) != {
            "max_route_length", "extra_routes", "hazard_tick_min", "hazard_tick_max"
        }:
            raise GeneratorError(f"profile {name} has missing or unknown fields")
        length = profile["max_route_length"]
        if type(length) not in (int, float) or not math.isfinite(length) or length <= 0:
            raise GeneratorError(f"profile {name} needs a positive route length")
        for field in ("extra_routes", "hazard_tick_min", "hazard_tick_max"):
            if type(profile[field]) is not int or profile[field] < 0:
                raise GeneratorError(f"profile {name} needs nonnegative integer {field}")
        if profile["hazard_tick_min"] < 1 or profile["hazard_tick_max"] < profile["hazard_tick_min"]:
            raise GeneratorError(f"profile {name} has invalid hazard tick bounds")
    episode_path = _inside_root(root, spec["base_episode"])
    episode_bytes = episode_path.read_bytes()
    episode = tomllib.loads(episode_bytes.decode())
    sources = {
        "manifest": {"path": str(path.relative_to(root)), "sha256": _sha(spec_bytes)},
        "base_episode": {"path": str(episode_path.relative_to(root)),
                         "sha256": _sha(episode_bytes)},
        "generator": {"path": "tools/map_hazard_generator.py",
                      "sha256": _sha(Path(__file__).read_bytes())},
    }
    return spec, episode, sources


def _candidate_edges(zones: list[dict], max_length: float) -> list[tuple[int, int]]:
    by_id = {zone["zone_id"]: zone for zone in zones}
    if len(by_id) != len(zones) or any(type(zone_id) is not int for zone_id in by_id):
        raise GeneratorError("base map needs distinct integer zone IDs")
    edges = []
    for index, a in enumerate(sorted(by_id)):
        for b in sorted(by_id)[index + 1:]:
            pa, pb = by_id[a]["position"], by_id[b]["position"]
            if math.dist((pa["x"], pa["y"]), (pb["x"], pb["y"])) <= max_length:
                edges.append((a, b))
    return edges


def structural_check(config: dict) -> dict:
    """Check reachability and supply after the hazard; no economic claim."""
    zones = {zone["zone_id"] for zone in config["map"]["zones"]}
    start = config["outpost"]["zone_id"]
    if start not in zones:
        raise GeneratorError("outpost zone is absent")
    routes = config["map"]["routes"]
    if [route["route_id"] for route in routes] != list(range(len(routes))):
        raise GeneratorError("route IDs must be contiguous")
    adjacency = {zone: set() for zone in zones}
    seen_edges = set()
    for route in routes:
        a, b = route["zone_a"], route["zone_b"]
        edge = tuple(sorted((a, b)))
        if (a not in zones or b not in zones or a == b or edge in seen_edges
                or route.get("initial_traversable") is not True):
            raise GeneratorError("route is invalid, repeated, or blocked")
        seen_edges.add(edge)
        adjacency[a].add(b)
        adjacency[b].add(a)
    reached = {start}
    frontier = [start]
    while frontier:
        zone = frontier.pop()
        for neighbor in adjacency[zone] - reached:
            reached.add(neighbor)
            frontier.append(neighbor)
    if reached != zones:
        raise GeneratorError(f"unreachable zones: {sorted(zones - reached)}")
    hazards = config.get("disasters", [])
    if len(hazards) != 1 or hazards[0]["effect"].get("type") != "plague":
        raise GeneratorError("this G2 slice needs one plague hazard")
    hazard = hazards[0]
    trigger = hazard["trigger"]
    if (trigger.get("type") != "at_tick" or type(trigger.get("tick")) is not int
            or not 0 < trigger["tick"] < config["max_ticks"]):
        raise GeneratorError("hazard tick must be inside the episode")
    effect = hazard["effect"]
    affected = effect.get("zones")
    resource_type = effect.get("resource_type")
    if (resource_type not in RESOURCE_TYPES or not isinstance(affected, list)
            or len(affected) != 1 or affected[0] not in zones):
        raise GeneratorError("hazard placement is invalid")
    resources = config["resources"]
    before = {node["resource_type"] for node in resources if node["zone_id"] in reached}
    after = {node["resource_type"] for node in resources
             if node["zone_id"] in reached and
             not (node["zone_id"] == affected[0] and node["resource_type"] == resource_type)}
    if not RESOURCE_TYPES <= before or not RESOURCE_TYPES <= after:
        raise GeneratorError("hazard removes a reachable resource lane")
    if not any(node["zone_id"] == affected[0] and node["resource_type"] == resource_type
               for node in resources):
        raise GeneratorError("hazard does not target a resource node")
    return {"status": "reachable", "zones_reached": len(reached),
            "resource_types_before": sorted(before), "resource_types_after": sorted(after)}


def generate(profile_name: str, named_seed: str, *, spec_path: Path = DEFAULT_SPEC,
             root: Path = ROOT) -> tuple[dict, dict]:
    if not SEED_PATTERN.fullmatch(named_seed):
        raise GeneratorError("seed must be a lowercase name of at most 64 characters")
    spec, base, sources = load_spec(spec_path, root=root)
    if profile_name not in spec["profiles"]:
        raise GeneratorError("profile must be train or heldout")
    profile = spec["profiles"][profile_name]
    if base.get("disasters"):
        raise GeneratorError("base episode must have no existing disasters")
    if profile["hazard_tick_max"] >= base["max_ticks"]:
        raise GeneratorError("hazard tick bounds exceed episode horizon")
    key = hashlib.sha256((f"g2-v1\0{profile_name}\0{named_seed}\0"
                          f"{sources['manifest']['sha256']}\0"
                          f"{sources['base_episode']['sha256']}").encode()).digest()
    rng = DigestRng(key)
    config = copy.deepcopy(base)
    zones = config["map"]["zones"]
    zone_ids = {zone["zone_id"] for zone in zones}
    edges = _candidate_edges(zones, profile["max_route_length"])
    reached = {config["outpost"]["zone_id"]}
    chosen = []
    while reached != zone_ids:
        frontier = [edge for edge in edges if (edge[0] in reached) != (edge[1] in reached)]
        if not frontier:
            raise GeneratorError("route length limit cannot connect the base map")
        edge = rng.pick(frontier)
        chosen.append(edge)
        reached.update(edge)
    extras = [edge for edge in edges if edge not in chosen]
    if profile["extra_routes"] > len(extras):
        raise GeneratorError("profile requests more extra routes than available")
    for _ in range(profile["extra_routes"]):
        chosen.append(extras.pop(rng.below(len(extras))))
    config["map"]["routes"] = [
        {"route_id": index, "zone_a": a, "zone_b": b,
         "initial_traversable": True, "base_traversal_cost": 1.0,
         "initial_terrain": "frozen"}
        for index, (a, b) in enumerate(chosen)
    ]
    candidates = sorted({(node["resource_type"], node["zone_id"])
                         for node in config["resources"]
                         if node["resource_type"] in RESOURCE_TYPES and
                         any(other["resource_type"] == node["resource_type"]
                             and other["zone_id"] != node["zone_id"]
                             for other in config["resources"])})
    if not candidates:
        raise GeneratorError("base episode has no hazard target with backup supply")
    resource_type, hazard_zone = rng.pick(candidates)
    hazard_tick = profile["hazard_tick_min"] + rng.below(
        profile["hazard_tick_max"] - profile["hazard_tick_min"] + 1)
    config["disasters"] = [{
        "id": 0,
        "trigger": {"type": "at_tick", "tick": hazard_tick},
        "effect": {"type": "plague", "resource_type": resource_type,
                   "zones": [hazard_zone], "convert_to_xenoflora": False},
    }]
    config["seed"] = int.from_bytes(key[:8], "big") & ((1 << 63) - 1)
    check = structural_check(config)
    report = {
        "schema_version": 1, "profile": profile_name, "named_seed": named_seed,
        "sim_seed": config["seed"], "benchmark_admitted": False,
        "certification_status": "development_only",
        "heldout_evaluation_eligible": False, "check": check,
        "hazard": {"zone_id": hazard_zone, "resource_type": resource_type,
                   "tick": hazard_tick},
        "route_edges": chosen, "sources": sources,
        "config_sha256": _canonical_sha({"schema_version": 1, "config": config}),
    }
    return config, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_SPEC)
    parser.add_argument("--profile", choices=("train", "heldout"), required=True)
    parser.add_argument("--seed", required=True, help="lowercase named generator seed")
    parser.add_argument("--output", type=Path, required=True, help="generated episode TOML")
    parser.add_argument("--report", type=Path, required=True, help="provenance JSON")
    args = parser.parse_args(argv)
    try:
        config, report = generate(args.profile, args.seed, spec_path=args.manifest)
        episode_bytes = toml.dumps(config).encode()
        report["episode_toml_sha256"] = _sha(episode_bytes)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(episode_bytes)
        args.report.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    except (GeneratorError, OSError, KeyError, TypeError, ValueError,
            tomllib.TOMLDecodeError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
