#!/usr/bin/env python3
"""Evaluate public train research graphs with a filtered-seat reference and Noop."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.generated_research_policy import (  # noqa: E402
    BRANCHES, PUBLIC_HELDOUT_DEV, ResearchPolicyError, TRAIN, play,
)
from tools.generate_tech_graph import load_config  # noqa: E402

PUBLIC_TRAIN_SEEDS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 42, 99, 2026)
GOAL_BUDGET_TICK = 2000
HORIZON_TICK = 3000
PROFILES = {"train": TRAIN, "public-heldout-dev": PUBLIC_HELDOUT_DEV,
            "branches": BRANCHES}


class EvaluationError(ValueError):
    """A run does not establish the public development task result."""


def parse_seeds(value: str) -> tuple[int, ...]:
    try:
        seeds = tuple(int(part.strip()) for part in value.split(","))
    except ValueError as exc:
        raise EvaluationError("seeds must be comma-separated TOML i64 integers") from exc
    if (not seeds or any(seed < 0 or seed > 2**63 - 1 for seed in seeds)
            or len(set(seeds)) != len(seeds)):
        raise EvaluationError("seeds must be distinct nonnegative TOML i64 integers")
    return seeds


def validate_pair(reference: dict, passive: dict, budget_tick: int) -> list[str]:
    """Check the simulator score, filtered progress and matched input identity."""
    failures = []
    seed = reference["seed"]
    if reference["tree_sha256"] != passive["tree_sha256"] or (
            reference["episode_sha256"] != passive["episode_sha256"]):
        failures.append("reference and passive used different generated episodes")
    if reference["outcome"] != "win" or reference["research"]["met"] is not True:
        failures.append("reference did not win the simulator research goal")
    if reference["goal_tick"] is None or reference["goal_tick"] > budget_tick:
        failures.append(f"reference did not observe complete research by tick {budget_tick}")
    goal_nodes = set(reference["goal_nodes"])
    unlocked = set(reference["unlocked"])
    if ((not goal_nodes <= unlocked) if reference["goal_mode"] == "all"
            else not bool(goal_nodes & unlocked)):
        failures.append("reference did not observe the required research goal")
    if reference["tick"] != HORIZON_TICK:
        failures.append("reference did not finish the scenario horizon")
    if passive["outcome"] != "partial" or passive["research"]["met"] is not False:
        failures.append("passive control did not remain partial")
    if passive["goal_tick"] is not None or passive["unlocked"] != ["survey"]:
        failures.append("passive control advanced research")
    if passive["tick"] != HORIZON_TICK or passive["actions"]:
        failures.append("passive control changed actions or stopped before the horizon")
    if reference["seed"] != passive["seed"]:
        failures.append("reference and passive seeds differ")
    return [f"seed {seed}: {message}" for message in failures]


def summarize(rows: list[dict]) -> dict:
    successful = [row["reference"] for row in rows if "goal_tick" in row["reference"]
                  and row["reference"]["goal_tick"] is not None]
    counts = [Counter(action["action"] for action in arm["actions"])
              for arm in successful]
    ticks = [arm["goal_tick"] for arm in successful]
    ticks_by_deposits = {
        count: [arm["goal_tick"] for arm in successful
                if len(arm["deposit_plan"]) == count]
        for count in sorted({len(arm["deposit_plan"]) for arm in successful})
    }
    return {
        "pairs": len(rows),
        "unique_graphs": len({row["reference"].get("tree_sha256") for row in rows
                              if row["reference"].get("tree_sha256")}),
        "deposit_plan_lengths": dict(sorted(Counter(
            len(arm["deposit_plan"]) for arm in successful).items())),
        "deposit_plan_patterns": dict(sorted(Counter(
            ",".join(arm["deposit_plan"]) for arm in successful).items())),
        "reference_goal_observed": len(successful),
        "passive_goal_observed": sum(row["passive"].get("goal_tick") is not None
                                     for row in rows),
        "reference_goal_tick_observed": {
            "min": min(ticks) if ticks else None,
            "median": statistics.median(ticks) if ticks else None,
            "max": max(ticks) if ticks else None,
        },
        "reference_goal_tick_by_deposits": {
            count: {"runs": len(values), "min": min(values),
                    "median": statistics.median(values), "max": max(values)}
            for count, values in ticks_by_deposits.items()
        },
        "reference_actions": dict(sorted(sum(counts, Counter()).items())),
        "reference_environment_steps_total": sum(arm["steps"] for arm in successful),
        "passive_environment_steps_total": sum(
            row["passive"].get("steps", 0) for row in rows),
        "reference_sim_energy_total": round(sum(
            arm["total_energy_spent"] for arm in successful), 3),
        "passive_sim_energy_total": round(sum(
            row["passive"].get("total_energy_spent", 0) for row in rows), 3),
        "reference_wall_seconds_total": round(sum(
            arm.get("wall_seconds", 0) for arm in successful), 3),
        "passive_wall_seconds_total": round(sum(
            row["passive"].get("wall_seconds", 0) for row in rows), 3),
    }


def evaluate(seeds: tuple[int, ...], binary: Path,
             budget_tick: int | None = None, profile: str = "train") -> dict:
    if (not seeds or any(type(seed) is not int or not 0 <= seed <= 2**63 - 1
                         for seed in seeds) or len(set(seeds)) != len(seeds)):
        raise EvaluationError("seeds must be distinct nonnegative TOML i64 integers")
    binary = binary.resolve()
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise EvaluationError(f"sim binary is not executable: {binary}")
    if profile not in PROFILES:
        raise EvaluationError(f"unknown research profile: {profile}")
    config = PROFILES[profile]
    if profile == "public-heldout-dev":
        public_seeds = set(load_config(config)["public_smoke_seeds"])
        if set(seeds) - public_seeds:
            raise EvaluationError("public held-out development run requires public smoke seeds")
    if budget_tick is None:
        budget_tick = (GOAL_BUDGET_TICK if profile == "train" else HORIZON_TICK)
    if not 1 <= budget_tick <= HORIZON_TICK:
        raise EvaluationError(f"goal budget must be 1 to {HORIZON_TICK}")
    os.environ["THAW_SIM_BINARY"] = str(binary)
    rows = []
    failures = []
    for seed in seeds:
        arms = {}
        for name, passive in (("reference", False), ("passive", True)):
            try:
                arms[name] = play(seed, passive=passive, config=config)
            except (ResearchPolicyError, RuntimeError, ValueError, OSError,
                    KeyError, TypeError) as exc:
                arms[name] = {"seed": seed, "error": str(exc)}
                failures.append(f"seed {seed}: {name} raised {type(exc).__name__}: {exc}")
        if all("error" not in arm for arm in arms.values()):
            failures.extend(validate_pair(arms["reference"], arms["passive"], budget_tick))
        rows.append({"seed": seed, **arms})
    return {
        "schema_version": 1,
        "status": "passed" if not failures else "failed",
        "scope": {"train": "public_train_development_only",
                  "branches": "public_branch_train_development_only",
                  "public-heldout-dev": "public_heldout_smoke_development_only"}[profile],
        "benchmark_admitted": False,
        "heldout_evaluation": False,
        "generator_config": str(config.relative_to(ROOT)),
        "sim_binary": str(binary),
        "goal_budget_tick": budget_tick,
        "horizon_tick": HORIZON_TICK,
        "goal_tick_resolution": "first observed tick; policy samples every 10 ticks",
        "cost_units": "environment steps, submitted actions, simulator energy and generation-plus-episode wall seconds; no paid model calls",
        "rows": rows,
        "summary": summarize(rows),
        "failures": failures,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True,
                        help="JSON report path; written even when a run fails")
    parser.add_argument("--profile", choices=tuple(PROFILES), default="train")
    parser.add_argument("--seeds", help="comma-separated seeds; defaults to the profile's public set")
    parser.add_argument("--goal-budget-tick", type=int,
                        help="defaults to 2000 for the train profile or the 3000-tick scenario horizon")
    args = parser.parse_args(argv)
    try:
        default_seeds = (tuple(load_config(PUBLIC_HELDOUT_DEV)["public_smoke_seeds"])
                         if args.profile == "public-heldout-dev" else PUBLIC_TRAIN_SEEDS)
        seeds = (parse_seeds(args.seeds) if args.seeds is not None else default_seeds)
        report = evaluate(seeds, args.sim_binary, args.goal_budget_tick,
                          args.profile)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    except (EvaluationError, OSError) as exc:
        parser.exit(2, f"generated research evaluation failed: {exc}\n")
    print(json.dumps({"status": report["status"], "summary": report["summary"],
                      "failures": report["failures"], "report": str(args.out)},
                     sort_keys=True))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
