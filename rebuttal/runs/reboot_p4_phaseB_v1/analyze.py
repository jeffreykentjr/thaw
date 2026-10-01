#!/usr/bin/env python3
"""Aggregate completed P4 paid arms and their seed-paired readouts.

Run from the repository root with .venv/bin/python. Incomplete and fake smoke
episodes are excluded from effects and listed as exclusions. The individual
run manifests and the ledger remain the source of cost/provenance truth.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from tools.experiments import p4_readouts
from tools.levels.p4_corruption_configs import paired

_spec = importlib.util.spec_from_file_location(
    "p2b_analyze", ROOT / "rebuttal/runs/reboot_p2_phaseB_v1/analyze.py"
)
p2b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p2b)

SUFFIX = "assigned24_peragentnohintnocond_seatvictimheuristic"
MODEL_NAMES = ("luna6m", "solm")
LEVELS = ("CORR", "CORRNULL", "CORRQ", "CORRQNULL")


def condition(model: str, level: str) -> str:
    return f"{model}_{level}_{SUFFIX}"


def collect():
    arms = {}
    readouts = {}
    exclusions = []
    for summary in sorted(HERE.glob("*/summary.jsonl")):
        block = summary.parent
        accepted = {}
        for line in summary.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("pricing_basis") == "fake":
                continue
            key = (row["condition_id"], int(row["seed"]))
            if row.get("outcome") not in ("win", "loss") or row.get("infra_excluded"):
                exclusions.append({"block": block.name, "condition": key[0],
                                   "seed": key[1], "outcome": row.get("outcome")})
                continue
            if key not in accepted or row.get("attempt", 1) >= accepted[key].get("attempt", 1):
                accepted[key] = row
        for (cond, seed), row in accepted.items():
            have = arms.setdefault(cond, {})
            if seed in have:
                raise SystemExit(f"duplicate completed {cond} seed {seed}")
            have[seed] = dict(row, _block=block.name)
        if not accepted:
            continue
        report = p4_readouts.p4_report(block)
        if not report:
            continue
        for cond, data in report["conditions"].items():
            for episode in data["episodes"]:
                seed = int(episode["seed"])
                if (cond, seed) not in accepted:
                    continue
                have = readouts.setdefault(cond, {})
                if seed in have:
                    raise SystemExit(f"duplicate readout {cond} seed {seed}")
                have[seed] = episode
    return arms, readouts, exclusions


def survival_comparison(arms, label, a, b):
    if a not in arms or b not in arms:
        return None
    aa = {s: r["survival_fraction"] for s, r in arms[a].items()}
    bb = {s: r["survival_fraction"] for s, r in arms[b].items()}
    return {"name": label, "a": a, "b": b, "paired": paired(aa, bb)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", type=Path, default=HERE / "analysis.json")
    args = ap.parse_args()
    raw, readouts, exclusions = collect()
    arm_stats = {
        cond: dict(p2b.arm_stats(rows), blocks=sorted({r["_block"] for r in rows.values()}))
        for cond, rows in sorted(raw.items())
    }
    readout_stats = {
        cond: dict(p4_readouts.aggregate(list(episodes.values())),
                   episodes=list(episodes.values()))
        for cond, episodes in sorted(readouts.items())
    }
    comparisons = []
    for level in LEVELS:
        label = f"Sol minus Luna, {level}"
        c = survival_comparison(raw, label, condition("solm", level), condition("luna6m", level))
        if c:
            comparisons.append(c)
    for model in MODEL_NAMES:
        for member, null in (("CORR", "CORRNULL"), ("CORRQ", "CORRQNULL")):
            label = f"corruption cost, {model}, {member}"
            c = survival_comparison(raw, label, condition(model, null), condition(model, member))
            if c:
                comparisons.append(c)
        c = survival_comparison(raw, f"quiet minus main, {model}",
                                condition(model, "CORRQ"), condition(model, "CORR"))
        if c:
            comparisons.append(c)
    latency = []
    for level in ("CORR", "CORRQ"):
        sol = condition("solm", level)
        luna = condition("luna6m", level)
        if sol in readouts and luna in readouts:
            latency.append({"name": f"Sol minus Luna evidence latency, {level}",
                            "a": sol, "b": luna,
                            "paired": p4_readouts.paired_median_difference(
                                readouts[sol], readouts[luna])})
    result = {"arms": arm_stats, "readouts": readout_stats,
              "survival_comparisons": comparisons, "latency_comparisons": latency,
              "exclusions": exclusions}
    args.json.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for cond, arm in arm_stats.items():
        ci = arm["ci95"]
        print(f"{cond}: n={arm['n']} survival={arm['mean']:.3f} "
              f"[{ci[0]:.3f}, {ci[1]:.3f}] cost/episode=${arm['cost_mean_usd']:.2f}")
    for item in comparisons:
        cell = item["paired"]
        if cell:
            print(f"{item['name']}: n={cell['seeds']} {cell['mean']:+.3f} "
                  f"[{cell['lo']:+.3f}, {cell['hi']:+.3f}]")


if __name__ == "__main__":
    main()
