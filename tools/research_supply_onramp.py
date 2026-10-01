#!/usr/bin/env python3
"""Try a public research-and-supply task against an idle control."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import g3_catalog_two_stage as catalog  # noqa: E402
from tools import g3_two_stage_recipe as task  # noqa: E402

# These are public development seeds. Odd and even seeds ask for different
# first deliveries before the same research unlock and FuelRod delivery.
PUBLIC_SEEDS = (0, 1, 2, 3)


def _failure_stage(result: dict) -> str | None:
    return next((stage for stage in task.STAGES
                 if result["milestones"][stage] is None), None)


def _timed_verify(seed: int, actions: list[dict], binary: Path) -> dict:
    started = time.monotonic()
    result = task.verify(seed, actions, binary)
    return {"status": result["status"],
            "completion_tick": result["milestones"]["power_deposit"],
            "first_missing_step": _failure_stage(result),
            "milestones": result["milestones"],
            "wall_seconds": round(time.monotonic() - started, 3)}


def compare(binary: Path, seeds: tuple[int, ...] = PUBLIC_SEEDS) -> dict:
    """Run the filtered-seat catalog policy and Noop on the same public seeds."""
    rows = []
    for seed in seeds:
        raw, first_good, _ = task.first_delivery(seed)
        policy_started = time.monotonic()
        try:
            actions = catalog.play(seed, binary)
        except (RuntimeError, ValueError) as exc:
            actions = None
            policy_error = str(exc)
        else:
            policy_error = None
        policy_wall = round(time.monotonic() - policy_started, 3)
        reference = (_timed_verify(seed, actions, binary) if actions is not None else
                     {"status": "rejected", "completion_tick": None,
                      "first_missing_step": "policy_error", "error": policy_error})
        reference["policy_wall_seconds"] = policy_wall
        passive = _timed_verify(seed, [], binary)
        rows.append({"seed": seed, "first_delivery": f"{raw} to {first_good}",
                     "reference": reference, "passive": passive})
    return {"task": "research_unlock_then_fuel_delivery",
            "sample": "public_development", "deadline_tick": 20, "runs": rows,
            "reference_successes": sum(row["reference"]["status"] == "accepted"
                                       for row in rows),
            "passive_successes": sum(row["passive"]["status"] == "accepted"
                                     for row in rows)}


def _describe(arm: dict) -> str:
    if arm["status"] == "accepted":
        outcome = f"completed at tick {arm['completion_tick']}"
    else:
        outcome = f"failed at {arm['first_missing_step'].replace('_', ' ')}"
        if arm.get("error"):
            outcome += f" ({arm['error']})"
    return f"{outcome}, {arm['wall_seconds']:.3f}s" if "wall_seconds" in arm else outcome


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", required=True, type=Path)
    parser.add_argument("--actions", type=Path,
                        help="play one seed with JSON tick/seat/wire-action rows")
    parser.add_argument("--seed", type=int, choices=PUBLIC_SEEDS,
                        help="public seed to use with --actions")
    args = parser.parse_args(argv)
    if (args.actions is None) != (args.seed is None):
        parser.error("--actions and --seed must be supplied together")
    try:
        if args.actions is not None:
            actions = json.loads(args.actions.read_text())
            result = _timed_verify(args.seed, actions, args.sim_binary)
            print(f"seed {args.seed}: {_describe(result)}")
            return 0 if result["status"] == "accepted" else 1
        result = compare(args.sim_binary)
    except (task.TaskError, OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f"research supply task failed: {exc}\n")
    for row in result["runs"]:
        reference = row["reference"]
        print(f"seed {row['seed']} ({row['first_delivery']}): "
              f"reference {_describe(reference)} "
              f"(policy {reference['policy_wall_seconds']:.3f}s); "
              f"Noop {_describe(row['passive'])}")
    count = len(result["runs"])
    print(f"public development sample: {result['reference_successes']}/{count} "
          f"reference complete; {result['passive_successes']}/{count} Noop complete")
    return 0 if result["reference_successes"] == count and result["passive_successes"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
