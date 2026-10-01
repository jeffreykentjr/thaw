#!/usr/bin/env python3
"""Run the free S1 scripted channel/member and matched-null quartet."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.probes.p3.run_calib import run_cell  # noqa: E402
from tools.scenario_manifest import _canonical_hash, materialize, resolve  # noqa: E402

ARMS = {
    "lev_channel": "scenarios/s1_lev_channel_dev.toml",
    "lev_silent": "scenarios/s1_lev_silent_dev.toml",
    "null_channel": "scenarios/s1_null_channel_dev.toml",
    "null_silent": "scenarios/s1_null_silent_dev.toml",
}


def plan(arm: str, seed: int) -> dict:
    """Resolve a manifest and its scripted controller without starting a sim."""
    if arm not in ARMS:
        raise ValueError(f"unknown S1 arm: {arm}")
    if type(seed) is not int or not 0 <= seed < 2**63:
        raise ValueError("seed must be a nonnegative TOML integer")
    scenario = resolve(ROOT / ARMS[arm], allow_unadmitted_dev=True)
    run_config = copy.deepcopy(scenario["config"])
    run_config["seed"] = seed
    control = scenario["controller_settings"]
    if (control["action_interval_ticks"] != 16
            or control["action_interval_scope"] != "per_agent"
            or control["action_interval_jitter_cv"] != 0.5):
        raise ValueError("S1 scripted comparison needs the declared P3 K=16 gate")
    return {
        "arm": arm,
        "seed": seed,
        "controller": "Rc" if control["channel_enabled"] else "Rm",
        "config_sha256": scenario["config_sha256"],
        "run_config_sha256": _canonical_hash(run_config),
        "scenario_sha256": scenario["scenario_sha256"],
        "ordered_modifiers": scenario["ordered_modifiers"],
        "controller_settings": control,
        "benchmark_admitted": scenario["benchmark_admitted"],
        "scenario": scenario,
        "run_config": run_config,
    }


def run(planned: dict, *, sim_binary: Path, scratch: Path) -> dict:
    """Materialize one temporary episode and run the P3 scripted harness."""
    name = f"zz_s1_{uuid.uuid4().hex}"
    path = ROOT / "episodes" / f"{name}.toml"
    try:
        materialize({"config": planned["run_config"]}, path)
        control = planned["controller_settings"]
        row = run_cell(
            (name, planned["controller"], control["action_interval_scope"],
             control["action_interval_ticks"], planned["seed"]),
            str(sim_binary.resolve()), scratch,
        )
    finally:
        path.unlink(missing_ok=True)
    row["arm"] = planned["arm"]
    row["config_sha256"] = planned["config_sha256"]
    row["run_config_sha256"] = planned["run_config_sha256"]
    row["scenario_sha256"] = planned["scenario_sha256"]
    row["ordered_modifiers"] = planned["ordered_modifiers"]
    row["controller_settings"] = planned["controller_settings"]
    row["benchmark_admitted"] = planned["benchmark_admitted"]
    row["config"] = planned["scenario"]["episode"]
    if row["returncode"] != 0 and "error" not in row:
        row["error"] = f"scripted runner exited with code {row['returncode']}"
    return row


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--arms", default=",".join(ARMS),
                        help="comma-separated subset of the four S1 arms")
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--sim-binary", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    arms = args.arms.split(",")
    if not arms or len(arms) != len(set(arms)) or any(a not in ARMS for a in arms):
        parser.error("--arms needs distinct S1 arm names")
    plans = [plan(arm, args.seed) for arm in arms]
    if args.plan_only:
        for planned in plans:
            print(json.dumps({k: v for k, v in planned.items()
                              if k not in ("scenario", "run_config")},
                             sort_keys=True))
        return 0
    if args.sim_binary is None or args.out is None:
        parser.error("--sim-binary and --out are required outside --plan-only")
    if not args.sim_binary.is_file():
        parser.error(f"sim binary does not exist: {args.sim_binary}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    scratch = args.out.parent / f"s1_scratch_{uuid.uuid4().hex}"
    scratch.mkdir()
    try:
        with args.out.open("w") as output:
            for planned in plans:
                row = run(planned, sim_binary=args.sim_binary, scratch=scratch)
                output.write(json.dumps(row, sort_keys=True) + "\n")
                output.flush()
                print(planned["arm"], row.get("survival_fraction"),
                      row.get("error", ""), flush=True)
                if "error" in row:
                    return 1
    finally:
        for path in scratch.iterdir():
            path.unlink()
        scratch.rmdir()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
