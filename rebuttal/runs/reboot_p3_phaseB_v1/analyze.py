#!/usr/bin/env python3
"""P3 phase B survival and cost analysis (docs/reboot/p3_phaseB.md).

Reads every block's summary.jsonl under this batch, keeps one settled row per
(condition, seed) (the last attempt that is not an infrastructure or
provider failure), and reports per condition: n, mean survival with a 95
percent percentile bootstrap over seeds (10,000 resamples, RNG seed 0), wins
with a Clopper-Pearson interval, cost per episode, turns per 1000 ticks,
cache hit rate and wall time. The statistics are P2 phase B's
(rebuttal/runs/reboot_p2_phaseB_v1/analyze.py), imported from there.

Comparisons (p3_design.md sections 8 and 10): on a fauna member every seed
draws its own leviathan schedule, so model and arm comparisons on a member
are paired by seed; member minus twin is paired on the seed list as well.
Unpaired differences are printed beside them.

Usage: .venv/bin/python rebuttal/runs/reboot_p3_phaseB_v1/analyze.py [--json OUT]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_spec = importlib.util.spec_from_file_location(
    "p2b_analyze", ROOT / "rebuttal/runs/reboot_p2_phaseB_v1/analyze.py")
p2b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p2b)

H = "assigned16_peragentnohintnocond"
HM = "assigned16_peragentmsgnohintnocond"
SEAT = "_seat1heuristicrally_seat2heuristicrally"

# (name, a, b): a minus b, by condition id; {m} is the model label.
CONTRASTS = [
    ("joint-action cost, {m} (twin S3 minus member LEV)", "{m}_S3_" + H, "{m}_LEV_" + H),
    ("A1 channel, {m} (FOGLEV messaging minus silent)", "{m}_FOGLEV_" + HM, "{m}_FOGLEV_" + H),
    ("fog cost with the channel, {m} (LEV minus FOGLEV messaging)", "{m}_LEV_" + H, "{m}_FOGLEV_" + HM),
    ("messaging on LEV, {m} (on minus off)", "{m}_LEV_" + HM, "{m}_LEV_" + H),
    ("wake on threat, {m} (on minus off)", "{m}_LEV_" + H, "{m}_LEV_" + H + "nothreatwake"),
    ("two rally seats, {m} (seats minus three model scientists)", "{m}_LEV_" + H + SEAT, "{m}_LEV_" + H),
    ("mistaken rally seat, {m} (mistaken minus competent)",
     "{m}_LEV_" + H + "_seat1heuristicrally_seat2heuristicrallymis03tick", "{m}_LEV_" + H + SEAT),
]
MODEL_PAIRS = [("solm", "luna6m"), ("solm", "luna"), ("luna6m", "luna")]
MODEL_CONDS = ["S3_" + H, "LEV_" + H, "FOGLEV_" + HM, "FOGLEV_" + H]
MODELS = ("solm", "luna6m", "luna")


def all_rows():
    """{condition: {seed: row}} over every block under this batch."""
    out = {}
    for summary in sorted(HERE.glob("*/summary.jsonl")):
        conds = {json.loads(line)["condition_id"]
                 for line in summary.read_text().splitlines() if line.strip()}
        for cond in conds:
            rows = p2b.load_rows([str(summary.parent.relative_to(ROOT))], cond, None)
            for seed, row in rows.items():
                have = out.setdefault(cond, {})
                if seed in have:
                    raise SystemExit(f"{cond} seed {seed} settled in two blocks")
                have[seed] = dict(row, _block=summary.parent.name)
    return out


def contrast(raw, arms, name, a, b):
    if a not in raw or b not in raw:
        return []
    out = [{"name": name, "kind": "unpaired", "a": a, "b": b,
            "n_a": arms[a]["n"], "n_b": arms[b]["n"],
            "diff": arms[a]["mean"] - arms[b]["mean"],
            "ci95": p2b.boot_diff(arms[a]["survival"], arms[b]["survival"])}]
    common = sorted(set(raw[a]) & set(raw[b]))
    if len(common) >= 2:
        d = [raw[a][k]["survival_fraction"] - raw[b][k]["survival_fraction"] for k in common]
        out.append({"name": name, "kind": "paired", "a": a, "b": b, "n": len(common),
                    "seeds": common, "diff": float(np.mean(d)), "ci95": p2b.boot_mean(d)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(HERE / "analysis.json"))
    args = ap.parse_args()
    raw = all_rows()
    arms = {k: dict(p2b.arm_stats(v), blocks=sorted({r["_block"] for r in v.values()}))
            for k, v in sorted(raw.items())}
    comps = []
    for m in MODELS:
        for name, a, b in CONTRASTS:
            comps += contrast(raw, arms, name.format(m=m), a.format(m=m), b.format(m=m))
    for hi, lo in MODEL_PAIRS:
        for cond in MODEL_CONDS:
            comps += contrast(raw, arms, f"{hi} minus {lo}, {cond}", f"{hi}_{cond}", f"{lo}_{cond}")
    Path(args.json).write_text(json.dumps({"arms": arms, "comparisons": comps},
                                          indent=2, sort_keys=True) + "\n")
    print("| condition | n | mean [95% CI] | wins [CP 95%] | USD/ep mean (median) | turns/kt | hit | wall min |")
    print("|---|---:|---|---|---|---:|---:|---:|")
    for k, a in arms.items():
        ci = a["ci95"]
        hit = a["cache_hit"]
        print(f"| {k} | {a['n']} | {a['mean']:.3f} [{ci[0]:.3f}, {ci[1]:.3f}] | {a['wins']} "
              f"[{a['wins_cp95'][0]:.2f}, {a['wins_cp95'][1]:.2f}] | {a['cost_mean_usd']:.2f} "
              f"({a['cost_median_usd']:.2f}) | {a['turns_per_ktick']:.1f} | "
              f"{'-' if hit is None else round(hit, 3)} | {a['wall_min_median']:.0f} |")
    print()
    for c in comps:
        n = f"n={c['n']}" if "n" in c else f"n={c['n_a']} vs {c['n_b']}"
        print(f"- {c['name']} ({c['kind']}, {n}): {c['diff']:+.3f} "
              f"[{c['ci95'][0]:+.3f}, {c['ci95'][1]:+.3f}]")


if __name__ == "__main__":
    main()
