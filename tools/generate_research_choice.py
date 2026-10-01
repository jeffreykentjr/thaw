#!/usr/bin/env python3
"""Emit a public, unadmitted research task with two playable choices."""

from __future__ import annotations

import argparse
from pathlib import Path
import tomllib

import toml

ROOT = Path(__file__).resolve().parents[1]


def build_episode(seed: int) -> dict:
    if type(seed) is not int or not 0 <= seed <= 2**63 - 1:
        raise ValueError("seed must be a nonnegative TOML i64")
    episode = tomllib.loads((ROOT / "episodes/tech_choice_dev.toml").read_text())
    zone = next(zone for zone in episode["map"]["zones"] if zone["zone_id"] == 1)
    episode["seed"] = seed
    episode["mode"] = "scenario"
    episode["max_ticks"] = 20
    episode["agents"]["spawn_zone"] = 1
    episode["outpost"]["zone_id"] = 1
    episode["outpost"]["position"] = zone["position"]
    episode["params"]["gather_duration"] = 2
    episode["params"]["process_duration"] = 2

    # The same two attainable materials offer different subsystem effects.
    # Seed parity changes which material protects which subsystem.
    effects = ("thermal", "biofilter") if seed % 2 == 0 else ("biofilter", "thermal")
    nodes = [{"id": "survey", "prerequisites": [], "trigger": {"type": "start"}}]
    for node_id, item, subsystem in zip(
            ("heat_focus", "filter_focus"), ("heat_cell", "filter_compound"),
            effects, strict=True):
        nodes.append({
            "id": node_id,
            "prerequisites": ["survey"],
            "choice_group": "focus",
            "trigger": {"type": "station_deposit", "item": item},
            "effect": {"type": "drain_multiplier", "subsystem": subsystem,
                       "multiplier": 0.5},
        })
    episode["tech_tree"] = {"schema_version": 1, "nodes": nodes}
    episode["scenario"] = {"success_criteria": [{
        "type": "complete_any_research",
        "node_ids": ["heat_focus", "filter_focus"],
    }]}
    return episode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        episode = build_episode(args.seed)
    except ValueError as exc:
        parser.error(str(exc))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(toml.dumps(episode))
    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
