#!/usr/bin/env python3
"""Summarize the P4 corruption design probe (p4_design.md, section 3).

Reads docs/reboot/p4_probes/corr.jsonl and prints, per cell (config, arm,
cadence): mean survival with a 95 percent percentile bootstrap interval
(10,000 resamples, RNG seed 0), the median, the count at the horizon, the
onsets per episode and the mean first blending and assimilated ticks; then
seed-paired differences against the twin and between arms.

    .venv/bin/python tools/probes/p4/summarize.py > docs/reboot/p4_probes/summary.txt
"""

from __future__ import annotations

import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ROWS = ROOT / "docs/reboot/p4_probes/corr.jsonl"


def boot(values, reps=10_000, seed=0):
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(rng.choice(values) for _ in range(n)) / n for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def fmt(values):
    lo, hi = boot(values)
    return f"{statistics.mean(values):.3f} [{lo:.3f}, {hi:.3f}]"


def main() -> int:
    rows = [json.loads(line) for line in ROWS.read_text().splitlines() if line.strip()]
    rows = [r for r in rows if "error" not in r]
    cells = defaultdict(dict)
    meta = defaultdict(list)
    for r in rows:
        key = (r["config"].replace("zz_probe_", ""), r["drop"], r["scope"], r["k"])
        cells[key][r["seed"]] = r["survival_fraction"]
        meta[key].append(r)
    print("cell | n | mean survival [95%] | median | at horizon | onsets/ep | "
          "first blending | first assimilated | drop tick")
    for key in sorted(cells):
        vals = list(cells[key].values())
        ms = meta[key]
        onsets, blend, assim, drops = [], [], [], []
        for r in ms:
            n_on = 0
            for agent, ph in r["phase_first_tick"].items():
                if "blending" in ph:
                    n_on += 1
                    blend.append(ph["blending"])
                if "assimilated" in ph:
                    assim.append(ph["assimilated"])
            onsets.append(n_on)
            drops.extend(r["drop_tick"].values())
        at_h = sum(1 for v in vals if v >= 0.9999)

        def avg(xs):
            return f"{statistics.mean(xs):.0f}" if xs else "-"

        print(f"{key} | {len(vals)} | {fmt(vals)} | {statistics.median(vals):.3f} | "
              f"{at_h} | {statistics.mean(onsets):.2f} | {avg(blend)} | {avg(assim)} | "
              f"{avg(drops)}")

    print()
    print("paired differences (seed-paired, first minus second)")

    def diff(a, b, label):
        if a not in cells or b not in cells:
            return
        seeds = sorted(set(cells[a]) & set(cells[b]))
        if not seeds:
            return
        d = [cells[a][s] - cells[b][s] for s in seeds]
        print(f"{label} | {a[2]} K={a[3]} | n={len(seeds)} | {fmt(d)}")

    for scope, k in [("per_agent", 16), ("per_agent", 32), ("global", 16)]:
        e_tw = ("p4c_e2_twin", "v2/none", scope, k)
        e_on = ("p4c_e2_b3", "v2/none", scope, k)
        e_or = ("p4c_e2_b3", "v2/onset", scope, k)
        e_lw = ("p4c_e2_twin", "v2/tick:2500:1", scope, k)
        diff(e_tw, e_on, "2 sci v2: corruption cost (twin - member)")
        diff(e_or, e_on, "2 sci v2: quarantine at onset minus none")
        diff(e_tw, e_lw, "2 sci v2: lost-worker cost (twin - drop sci 1 at 2500)")
        s_tw = ("p4c_s3_twin", "none", scope, k)
        s_on = ("p4c_s3_b3", "none", scope, k)
        s_or = ("p4c_s3_b3", "onset", scope, k)
        s_lw = ("p4c_s3_twin", "tick:4000:1", scope, k)
        diff(s_tw, s_on, "3 sci v1: corruption cost (twin - member)")
        diff(s_or, s_on, "3 sci v1: quarantine at onset minus none")
        diff(s_tw, s_lw, "3 sci v1: lost-worker cost (twin - drop sci 1 at 4000)")
        diff(s_tw, ("p4c_s3_twin", "tick:8000:1", scope, k),
             "3 sci v1: lost-worker cost (twin - drop sci 1 at 8000)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
