#!/usr/bin/env python3
"""Summarize the P3 design probe (docs/reboot/p3_design.md, section 3).

Reads docs/reboot/p3_probes/lev.jsonl and stk.jsonl and prints, per cell
(config, controller, scope, K): seeds, mean survival with a 95 percent
percentile bootstrap interval, the count at the horizon, the cost against the
twin (twin minus member, seed-paired), and repel counts. A "joint repel"
proxy counts episodes in which `repel_threshold` distinct scientists
dispatched a repel within 150 ticks of each other (a 30-tick repel plus the
120-tick window).

    .venv/bin/python tools/probes/p3/summarize.py > docs/reboot/p3_probes/summary.txt
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROBES = ROOT / "docs/reboot/p3_probes"
TWIN = {
    "zz_probe_p3lev_s3_d600": "zz_probe_p3lev_s3_twin",
    "zz_probe_p3lev_s3_d2400": "zz_probe_p3lev_s3_twin",
    "zz_probe_p3lev_e2_d2400": "zz_probe_p3lev_e2_twin",
    "zz_probe_p3stk_e2_z3": "zz_probe_p3lev_e2_twin",
}
THRESHOLD = {"s3": 3, "e2": 3}


def boot(values, reps=10000, seed=0):
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(rng.choice(values) for _ in range(n)) / n for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def joint_repels(ticks_by_agent: dict, threshold: int) -> int:
    events = sorted((t, a) for a, ts in ticks_by_agent.items() for t in ts)
    found = 0
    last_end = -1
    for i, (t0, _) in enumerate(events):
        if t0 <= last_end:
            continue
        agents = {a for t, a in events[i:] if t - t0 <= 150}
        if len(agents) >= threshold:
            found += 1
            last_end = t0 + 150
    return found


def main() -> int:
    rows = []
    for name in ("lev.jsonl", "stk.jsonl"):
        path = PROBES / name
        if path.exists():
            rows += [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    rows = [r for r in rows if "error" not in r and r.get("survival_fraction") is not None]
    cells = defaultdict(dict)
    for r in rows:
        cells[(r["config"], r["controller"], r["scope"], r["k"])][r["seed"]] = r
    print(f"{len(rows)} rows")
    print("config | ctrl | scope | K | n | mean [95%] | horizon | cost vs twin [95%] | "
          "repel dispatches/ep | joint repels/ep")
    for key in sorted(cells):
        config, ctrl, scope, k = key
        by_seed = cells[key]
        vals = [by_seed[s]["survival_fraction"] for s in sorted(by_seed)]
        lo, hi = boot(vals)
        horizon = sum(1 for r in by_seed.values() if r.get("outcome") != "loss")
        cost = ""
        twin = TWIN.get(config)
        if twin and (twin, ctrl, scope, k) in cells:
            tw = cells[(twin, ctrl, scope, k)]
            common = sorted(set(tw) & set(by_seed))
            if common:
                diffs = [tw[s]["survival_fraction"] - by_seed[s]["survival_fraction"]
                         for s in common]
                dlo, dhi = boot(diffs)
                cost = f"{sum(diffs) / len(diffs):+.3f} [{dlo:+.3f}, {dhi:+.3f}] (n={len(common)})"
        size = "s3" if "_s3_" in config else "e2"
        rep = sum(r.get("repel_dispatches", 0) for r in by_seed.values()) / len(by_seed)
        joint = sum(joint_repels(r.get("repel_ticks_by_agent") or {}, THRESHOLD[size])
                    for r in by_seed.values()) / len(by_seed)
        print(f"{config.replace('zz_probe_', '')} | {ctrl} | {scope} | {k} | {len(vals)} | "
              f"{sum(vals) / len(vals):.3f} [{lo:.3f}, {hi:.3f}] | {horizon} | {cost} | "
              f"{rep:.1f} | {joint:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
