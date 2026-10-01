#!/usr/bin/env python3
"""Run matched heuristic and passive controls on the provisional ladder."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.measure_ladder import (  # noqa: E402
    DEFAULT_REGISTRY, LadderError, measure, parse_seeds, run_scripted,
)
from tools import research_supply_onramp as supply  # noqa: E402

PASSIVE = ROOT / "tools/baselines/passive_agent.py"
SUPPLY_TASK = "research_supply"


def compare(registry: Path, seeds: list[int], binary: Path, out_dir: Path,
            timeout_seconds: float, selected: set[str] | None = None) -> list[dict]:
    """Compare selected provisional tiers or the public supply task with Noop."""
    binary = binary.resolve()
    ladder_selected = selected - {SUPPLY_TASK} if selected is not None else None
    if selected == {SUPPLY_TASK}:
        if timeout_seconds <= 0:
            raise LadderError("timeout_seconds must be positive")
        if not binary.is_file() or not os.access(binary, os.X_OK):
            raise LadderError(f"sim binary is not executable: {binary}")
        out_dir.mkdir(parents=True, exist_ok=True)
        measured = {"tiers": []}
    else:
        measured = measure(registry, seeds, binary, out_dir / "heuristic",
                           timeout_seconds, ladder_selected)
    rows = []
    for tier in measured["tiers"]:
        for heuristic in tier["runs"]:
            seed = heuristic["seed"]
            stem = f"{tier['id']}_s{seed}"
            log_path = out_dir / f"{stem}_passive.log"
            result_path = out_dir / f"{stem}_passive.json"
            result_path.unlink(missing_ok=True)
            command = [sys.executable, str(PASSIVE), "--config",
                       str(Path(heuristic["config"]).resolve()), "--seed", str(seed),
                       "--out", str(result_path.resolve())]
            passive = run_scripted(command, binary, log_path, timeout_seconds)
            if not result_path.is_file():
                raise LadderError(f"passive controller wrote no result: {result_path}")
            result = json.loads(result_path.read_text())
            if not isinstance(result, dict):
                raise LadderError(f"passive controller wrote an invalid result: {result_path}")
            expected = {"config": command[command.index("--config") + 1],
                        "seed": seed, "binary": str(binary),
                        "max_ticks": heuristic["max_ticks"],
                        "outcome": passive["outcome"],
                        "survival_ticks": passive["survival_ticks"]}
            if any(result.get(key) != value for key, value in expected.items()):
                raise LadderError(f"passive result disagrees with matched run: {result_path}")
            row = {"tier": tier["id"], "seed": seed,
                   "max_ticks": heuristic["max_ticks"],
                   "heuristic": {key: heuristic[key] for key in
                                 ("outcome", "survival_ticks", "wall_seconds")},
                   "passive": {key: passive[key] for key in
                               ("outcome", "survival_ticks", "wall_seconds")}}
            rows.append(row)
            print(f"{tier['id']} seed {seed}: "
                  f"heuristic {heuristic['outcome']} {heuristic['survival_ticks']} ticks "
                  f"in {heuristic['wall_seconds']} s; "
                  f"passive {passive['outcome']} {passive['survival_ticks']} ticks "
                  f"in {passive['wall_seconds']} s", flush=True)
    if selected is not None and SUPPLY_TASK in selected:
        task_result = supply.compare(binary, tuple(seeds))
        (out_dir / "research_supply.json").write_text(
            json.dumps(task_result, indent=2) + "\n")
        for run in task_result["runs"]:
            row = {"tier": SUPPLY_TASK, "seed": run["seed"],
                   "max_ticks": task_result["deadline_tick"],
                   "first_delivery": run["first_delivery"],
                   "reference": {**run["reference"],
                                 "task_success": run["reference"]["status"] == "accepted"},
                   "passive": {**run["passive"],
                               "task_success": run["passive"]["status"] == "accepted"}}
            rows.append(row)
            print(f"{SUPPLY_TASK} seed {row['seed']}: "
                  f"reference {supply._describe(run['reference'])} "
                  f"(policy {run['reference']['policy_wall_seconds']:.3f}s); "
                  f"Noop {supply._describe(run['passive'])}", flush=True)
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--seeds", help="comma-separated seeds; task-only defaults to 0,1,2,3")
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=float, default=900,
                        help="limit each ladder controller run; task episodes end by tick 20")
    parser.add_argument("--tiers", help="comma-separated subset for a quick probe")
    args = parser.parse_args(argv)
    try:
        selected = set(args.tiers.split(",")) if args.tiers else None
        seeds = (list(supply.PUBLIC_SEEDS) if args.seeds is None
                 and selected == {SUPPLY_TASK} else
                 parse_seeds(args.seeds if args.seeds is not None else "42"))
        rows = compare(args.registry, seeds, args.sim_binary, args.out_dir,
                       args.timeout_seconds, selected)
    except (LadderError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    result = {"status": ("public_task_pair" if selected == {SUPPLY_TASK}
                         else "mixed_provisional_and_public_task_pair"
                         if selected is not None and SUPPLY_TASK in selected
                         else "provisional_scripted_pair"), "rows": rows}
    if selected != {SUPPLY_TASK}:
        result["heuristic_report"] = str(args.out_dir / "heuristic/report.json")
    if selected is not None and SUPPLY_TASK in selected:
        result["task_report"] = str(args.out_dir / "research_supply.json")
    print(json.dumps(result, sort_keys=True))
    return 1 if any(row["tier"] == SUPPLY_TASK and (
        not row["reference"]["task_success"] or row["passive"]["task_success"])
                    for row in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
