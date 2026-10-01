#!/usr/bin/env python3
"""Check that one generated research mission can be won in the real simulator."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.evaluate_generated_research import (  # noqa: E402
    HORIZON_TICK, PROFILES, validate_pair,
)
from tools.generate_tech_graph import load_config  # noqa: E402
from tools.generated_research_policy import play  # noqa: E402


REPEAT_FIELDS = (
    "tree_sha256", "episode_sha256", "tick", "outcome", "goal_tick",
    "goal_tick_window", "goal_node_count", "goal_nodes", "goal_mode",
    "research", "unlocked",
    "deposit_plan", "batches", "actions", "steps", "total_energy_spent",
)


def verify(seed: int, sim_binary: Path, profile: str = "train") -> dict:
    """Return verified only after repeated legal-action wins and a passive control."""
    if profile not in PROFILES:
        raise ValueError(f"unknown research profile: {profile}")
    if type(seed) is not int or not 0 <= seed <= 2**63 - 1:
        raise ValueError("seed must be a nonnegative TOML i64")
    config = PROFILES[profile]
    if profile == "public-heldout-dev":
        allowed = set(load_config(config)["public_smoke_seeds"])
        if seed not in allowed:
            raise ValueError(
                "public held-out development checks accept only listed smoke seeds")
    sim_binary = Path(sim_binary).resolve()
    if not sim_binary.is_file() or not os.access(sim_binary, os.X_OK):
        raise ValueError(f"simulator binary is not executable: {sim_binary}")
    failures: list[str] = []
    runs: dict[str, dict] = {}
    with patch.dict(os.environ, {"THAW_SIM_BINARY": str(sim_binary)}):
        for name, passive in (("first", False), ("repeat", False), ("control", True)):
            try:
                runs[name] = play(seed, passive=passive, config=config)
            except Exception as exc:
                runs[name] = {"seed": seed, "error": f"{type(exc).__name__}: {exc}"}
                failures.append(f"{name} run failed: {type(exc).__name__}: {exc}")

    if "error" not in runs["first"] and "error" not in runs["repeat"]:
        first, repeat = runs["first"], runs["repeat"]
        if any(first.get(field) != repeat.get(field) for field in REPEAT_FIELDS):
            failures.append("same-seed replays produced different plans or results")

    if "error" not in runs["first"] and "error" not in runs["control"]:
        failures.extend(validate_pair(runs["first"], runs["control"], HORIZON_TICK))

    first = runs["first"]
    control = runs["control"]
    return {
        "status": "physically_verified" if not failures else "not_verified",
        "scope": "one generated episode on the current fixed source world",
        "profile": profile,
        "seed": seed,
        "win": first.get("outcome") == "win" and
               first.get("research", {}).get("met") is True,
        "terminal_tick": first.get("tick"),
        "goal_first_observed_tick": first.get("goal_tick"),
        "research_result": first.get("research"),
        "unlocked_nodes": first.get("unlocked"),
        "deposit_plan": first.get("deposit_plan"),
        "actions": first.get("actions"),
        "same_seed_repeat_matches": (
            "error" not in runs["first"] and "error" not in runs["repeat"] and
            all(first.get(field) == runs["repeat"].get(field)
                for field in REPEAT_FIELDS)
        ),
        "no_action_control": {
            "outcome": control.get("outcome"),
            "research_result": control.get("research"),
            "unlocked_nodes": control.get("unlocked"),
        },
        "failures": failures,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--profile", choices=tuple(PROFILES), default="train")
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        report = verify(args.seed, args.sim_binary, args.profile)
    except Exception as exc:
        report = {"status": "not_verified", "profile": args.profile,
                  "seed": args.seed,
                  "failures": [f"{type(exc).__name__}: {exc}"]}
    print(json.dumps(report, sort_keys=True))
    return int(report["status"] != "physically_verified")


if __name__ == "__main__":
    raise SystemExit(main())
