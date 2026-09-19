#!/usr/bin/env python3
"""Synthetic campaign generator for the analyzer dry-run (Amendment 1 V7).

Produces schema-6 summary rows through run_level_matrix.build_summary_row
under a known ground truth, so the analyzer can be checked against what it
should recover before it meets paid data. Deterministic by seed.

Spec (dict):
  cells: list of {controller, level, arms: [paused, replay_f1, injected?]}
  seeds: list of ints (campaign seeds; seed 0 is never emitted)
  base_survival: {"<controller>_<level>": float}   paused-arm mean S
  effect: {"<controller>_<level>": float}          true paused-minus-replay S
  sd: {"<controller>_<level>": float}              per-pair noise sd
  injected_effect: {"<controller>_<level>": float} true injected-minus-paused
  censoring: {"fraction": float, "cap": "wall_budget" | "action_budget",
              "arms": [arm names]}                  right-censor some episodes
  tie_probability: float                            paused == replay exactly
  infra_rate: float                                 fraction of episodes that
                                                    get a failed attempt 1
  max_ticks: int (default 18000)
Each episode's survival fraction is clipped to [0.05, 1.0]; S == 1.0 is a win.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parents[1])):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import run_level_matrix as rlm  # noqa: E402

MODELS = {"terra": "openai.gpt-5.6-terra", "luna": "openai.gpt-5.6-luna"}
CONFIGS = {"L0": "level0_1x", "L1": "level1_1x"}


def default_spec() -> dict:
    return {
        "cells": [
            {"controller": "terra", "level": "L1", "arms": ["paused", "replay_f1"]},
            {"controller": "terra", "level": "L0", "arms": ["paused", "replay_f1"]},
            {"controller": "luna", "level": "L1", "arms": ["paused", "replay_f1"]},
            {"controller": "luna", "level": "L0", "arms": ["paused", "replay_f1"]},
        ],
        "seeds": list(range(1, 13)),
        "base_survival": {"terra_L1": 0.75, "terra_L0": 1.0, "luna_L1": 0.30, "luna_L0": 0.36},
        "effect": {"terra_L1": 0.163, "terra_L0": 0.0, "luna_L1": 0.0, "luna_L0": 0.0},
        "sd": {"terra_L1": 0.07, "terra_L0": 0.0, "luna_L1": 0.063, "luna_L0": 0.063},
        "injected_effect": {},
        "censoring": {"fraction": 0.0, "cap": "wall_budget", "arms": ["replay_f1"]},
        "tie_probability": 0.0,
        "infra_rate": 0.0,
        "max_ticks": 18000,
        "replay_rate": 2.0,
    }


def _cell(spec: dict, controller: str, level: str, arm: str) -> dict:
    rate = float(spec.get("replay_rate", 2.0))
    if arm == "paused":
        nominal = {"mode": "paused"}
    elif arm == "injected":
        nominal = {"mode": "injected_latency", "tick_rate": rate}
    else:
        nominal = {"mode": "latency_replay", "tick_rate": rate}
    return {
        "batch_id": "synthetic",
        "condition_id": f"{controller}_{level}_{arm}",
        "controller": controller,
        "stratum": "llm",
        "level": level,
        "family": "1x",
        "config": CONFIGS[level],
        "max_ticks": int(spec.get("max_ticks", 18000)),
        "cadence_arm": arm,
        "cadence_nominal": nominal,
        "model": MODELS[controller],
        "tick_rate": None if arm == "paused" else rate,
    }


def _result(spec: dict, arm: str, s_fraction: float, censored: str | None,
            rng: random.Random) -> dict:
    max_ticks = int(spec.get("max_ticks", 18000))
    rate = float(spec.get("replay_rate", 2.0))
    ticks = int(round(s_fraction * max_ticks))
    if censored:
        outcome = "wall_budget_exhausted" if censored == "wall_budget" else "max_steps_reached"
    else:
        outcome = "win" if ticks >= max_ticks else "loss"
    if arm == "paused":
        mode, unit, replay_rate, replay_ticks = "paused", "advanced_ticks", None, 0
    elif arm == "injected":
        mode, unit, replay_rate = "injected_latency", "base_ticks", rate
        replay_ticks = int(ticks * 0.95)
    else:
        mode, unit, replay_rate = "latency_replay", "base_ticks", rate
        replay_ticks = int(ticks * 0.95)
    dispatches = max(1, int(ticks / rng.uniform(35.0, 45.0)))
    return {
        "outcome": outcome,
        "survival_ticks": ticks,
        "gate": {
            "realized_mean_gap": ticks / dispatches,
            "realized_cv": 0.4,
            "realized_dispatch_count": dispatches,
            "gap_unit": unit,
            "mode": mode,
            "scope": "global",
        },
        "sync_action_mode": "nonblocking",
        "latency_replay_rate": replay_rate,
        "latency_replay_total_ticks": replay_ticks,
        "clock_mode": mode,
        "dispatch_mode": "nonblocking",
        "mantle_reset_interval": None,
        "compaction_mode": "tokens",
        "context_budget_tokens": 120000,
        "compaction_count": 0,
        "compaction_tokens_prompt": 0,
        "compaction_tokens_completion": 0,
        "compaction_summary_failures": 0,
        "reasoning_effort": "low",
        "max_output_tokens": 1024,
        "summary_max_output_tokens": 800,
        "observation_char_limit": 6000,
        "system_prompt_sha256": "synthetic-prompt",
        "tool_schema_sha256": "synthetic-tools-9" if arm == "paused" else "synthetic-tools-7",
        "config_sha256": "synthetic-config",
        "conversation_mode": "stateless",
        "cache_mode": "explicit",
        "mechanics_in_system_prompt": True,
        "tokens_prompt": 0,
        "tokens_completion": 0,
        "tokens_cached": 0,
        "tokens_cache_write": 0,
    }


def _clip(value: float) -> float:
    return max(0.05, min(1.0, value))


def generate(spec: dict, seed: int) -> list[dict]:
    """Return schema-6 summary rows for the spec, deterministic in seed."""
    rng = random.Random(seed)
    rows: list[dict] = []
    censoring = spec.get("censoring") or {}
    cens_fraction = float(censoring.get("fraction", 0.0))
    cens_cap = censoring.get("cap", "wall_budget")
    cens_arms = set(censoring.get("arms", ["replay_f1"]))
    tie_p = float(spec.get("tie_probability", 0.0))
    infra_rate = float(spec.get("infra_rate", 0.0))
    for cell_spec in spec["cells"]:
        controller, level = cell_spec["controller"], cell_spec["level"]
        name = f"{controller}_{level}"
        base = float(spec["base_survival"][name])
        effect = float(spec.get("effect", {}).get(name, 0.0))
        sd = float(spec.get("sd", {}).get(name, 0.0))
        inj_effect = float(spec.get("injected_effect", {}).get(name, 0.0))
        for episode_seed in spec["seeds"]:
            paused_s = _clip(base + rng.gauss(0.0, sd) if sd else base)
            if rng.random() < tie_p:
                replay_s = paused_s
            else:
                replay_s = _clip(paused_s - effect + (rng.gauss(0.0, sd) if sd else 0.0))
            injected_s = _clip(paused_s + inj_effect + (rng.gauss(0.0, sd) if sd else 0.0))
            values = {"paused": paused_s, "replay_f1": replay_s, "injected": injected_s}
            for arm in cell_spec["arms"]:
                cell = _cell(spec, controller, level, arm)
                attempt = 1
                if infra_rate and rng.random() < infra_rate:
                    rows.append(rlm.build_summary_row(
                        cell=cell, seed=episode_seed, attempt=attempt,
                        result=None, parse_error="synthetic infra failure",
                        returncode=1, timed_out=False, interrupted=False,
                        wall_seconds=1.0, tokens_prompt=0, tokens_completion=0,
                        served_model=None,
                    ))
                    attempt += 1
                censored = None
                if arm in cens_arms and cens_fraction and rng.random() < cens_fraction:
                    censored = cens_cap
                result = _result(spec, arm, values[arm], censored, rng)
                rows.append(rlm.build_summary_row(
                    cell=cell, seed=episode_seed, attempt=attempt, result=result,
                    parse_error=None, returncode=0, timed_out=False,
                    interrupted=False, wall_seconds=100.0,
                    tokens_prompt=0, tokens_completion=0, served_model=None,
                ))
    return rows


def write_summary(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, default=None, help="JSON spec file (default: built-in)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, required=True, help="summary.jsonl to write")
    args = parser.parse_args()
    spec = default_spec()
    if args.spec:
        spec.update(json.loads(args.spec.read_text()))
    rows = generate(spec, args.seed)
    write_summary(rows, args.out)
    print(f"{len(rows)} rows -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
