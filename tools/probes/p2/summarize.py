#!/usr/bin/env python3
"""Summarize the P2 design probe grid (run_grid.py output).

    .venv/bin/python tools/probes/p2/summarize.py docs/reboot/p2_probes/grid.jsonl \
        docs/reboot/p2_probes/cells/cells_all.json > docs/reboot/p2_probes/summary.txt

Survival is the fraction of the 18000-tick horizon. Intervals are 95 percent
percentile bootstraps over seeds (10,000 resamples, RNG seed 0), as in
p1_phaseA.md. Paired differences pair on seed. Only rows whose cell is in the
cell list are used.
"""

from __future__ import annotations

import json
import random
import statistics
import sys
from collections import defaultdict

B = 10_000


def boot(values):
    if not values:
        return (None, None)
    if len(set(values)) == 1:
        return (values[0], values[0])
    rng = random.Random(0)
    n = len(values)
    means = sorted(sum(rng.choice(values) for _ in range(n)) / n for _ in range(B))
    return (means[int(0.025 * B)], means[int(0.975 * B) - 1])


def fmt(x, d=3):
    return "-" if x is None else f"{x:.{d}f}"


def ci(values):
    lo, hi = boot(values)
    return f"{fmt(statistics.mean(values))} [{fmt(lo)}, {fmt(hi)}]" if values else "-"


def inv_simpson(counts):
    total = sum(counts)
    if not total:
        return None
    return 1.0 / sum((c / total) ** 2 for c in counts)


def division_score(lanes_by_agent):
    shares = []
    for counts in lanes_by_agent.values():
        total = sum(counts.values())
        if total:
            shares.append({k: v / total for k, v in counts.items()})
    if len(shares) < 2:
        return None
    # Mean pairwise (1 - overlap); equals the two-agent readout for two.
    scores = []
    for i in range(len(shares)):
        for j in range(i + 1, len(shares)):
            lanes = set(shares[i]) | set(shares[j])
            overlap = sum(min(shares[i].get(l, 0), shares[j].get(l, 0)) for l in lanes)
            scores.append(1 - overlap)
    return statistics.mean(scores)


def main() -> int:
    rows_path, cells_path = sys.argv[1], sys.argv[2]
    wanted = {tuple(c[:3]) + (int(c[3]), int(c[4])) for c in json.load(open(cells_path))}
    rows = {}
    for line in open(rows_path):
        r = json.loads(line)
        key = (r["config"], r["controller"], r["scope"], r["k"], r["seed"])
        if key in wanted and "error" not in r:
            rows[key] = r
    missing = len(wanted) - len(rows)
    print(f"rows used: {len(rows)} of {len(wanted)} cells ({missing} missing)\n")

    cells = defaultdict(dict)
    for (config, ctl, scope, k, seed), r in rows.items():
        cells[(config, ctl, scope, k)][seed] = r

    print("== Survival by cell (mean [95% CI], median, wins/n, realized gap)")
    for key in sorted(cells):
        seeds = cells[key]
        s = [seeds[x]["survival_fraction"] for x in sorted(seeds)]
        gaps = [seeds[x]["realized_gap"] for x in sorted(seeds) if seeds[x].get("realized_gap")]
        wins = sum(1 for x in s if x >= 1.0)
        print(
            f"{key[0]:18s} {key[1]} {key[2]:9s} K={key[3]:<3d} n={len(s):<2d} "
            f"{ci(s)} med {fmt(statistics.median(s))} wins {wins}/{len(s)} "
            f"gap {fmt(statistics.mean(gaps), 1) if gaps else '-'}"
        )

    def paired(a, b, label):
        if a not in cells or b not in cells:
            return
        common = sorted(set(cells[a]) & set(cells[b]))
        if not common:
            return
        diffs = [cells[a][s]["survival_fraction"] - cells[b][s]["survival_fraction"] for s in common]
        print(f"{label:60s} n={len(diffs):<2d} {ci(diffs)}")

    print("\n== Paired differences (first minus second)")
    ks = sorted({k[3] for k in cells})
    for scope in ("global", "per_agent"):
        for config in sorted({k[0] for k in cells}):
            for k in ks:
                paired((config, "v2", scope, k), (config, "v1", scope, k),
                       f"{config} {scope} K={k}: v2 - v1")
    for ctl in ("v1", "v2"):
        for k in ks:
            paired(("nonstat_1x", ctl, "global", k), ("level0_1x", ctl, "global", k),
                   f"{ctl} K={k}: nonstat_1x - level0_1x")
            paired(("thaw_econ133_1x", ctl, "global", k), ("econ_m133_b50_1x", ctl, "global", k),
                   f"{ctl} K={k}: thaw_econ133_1x - econ_m133_b50_1x")
            paired(("scale4_1x", ctl, "per_agent", k), ("level0_1x", ctl, "per_agent", k),
                   f"{ctl} per-scientist K={k}: scale4_1x - level0_1x")

    for config in sorted({k[0] for k in cells}):
        for ctl in ("v1", "v2"):
            for k in ks:
                if config.startswith("zz_probe_dep") or config.startswith("zz_probe_plague"):
                    twin = "level0_1x" if "_l0_" in config else "econ_m133_b50_1x"
                    paired((config, ctl, "global", k), (twin, ctl, "global", k),
                           f"{ctl} K={k}: {config} - {twin}")
                    if config.startswith("zz_probe_plague"):
                        paired((config, ctl, "per_agent", k), (twin, ctl, "per_agent", k),
                               f"{ctl} per-scientist K={k}: {config} - {twin}")
                if config.startswith("zz_probe_scale"):
                    paired((config, ctl, "per_agent", k),
                           ("econ_m133_b50_1x", ctl, "per_agent", k),
                           f"{ctl} per-scientist K={k}: {config} - econ_m133_b50_1x")

    print("\n== Depletion readouts (the depletion candidates and their twins, global gate):"
          " zone-3 cryo node")
    for key in sorted(k for k in cells if k[2] == "global" and (
            k[0] in ("nonstat_1x", "level0_1x", "econ_m133_b50_1x")
            or k[0].startswith("zz_probe_dep") or k[0].startswith("zz_probe_plague"))):
        dep_ticks, switch_lags, n_dep, z3_counts, z4_counts = [], [], 0, [], []
        for seed, r in sorted(cells[key].items()):
            t3 = r["gather_ticks_by_node"].get("z3:cryo_crystal", [])
            t4 = r["gather_ticks_by_node"].get("z4:cryo_crystal", [])
            z3_counts.append(len(t3))
            z4_counts.append(len(t4))
            if len(t3) >= 20:
                n_dep += 1
                dep = t3[19]
                dep_ticks.append(dep)
                after = [t for t in t4 if t > dep]
                if after:
                    switch_lags.append(after[0] - dep)
        print(
            f"{key[0]:12s} {key[1]} K={key[3]:<3d} z3 gathers {fmt(statistics.mean(z3_counts), 1)} "
            f"z4 gathers {fmt(statistics.mean(z4_counts), 1)} "
            f"20th z3 gather in {n_dep}/{len(cells[key])} "
            f"median tick {statistics.median(dep_ticks) if dep_ticks else '-'} "
            f"median ticks to next z4 gather {statistics.median(switch_lags) if switch_lags else '-'}"
        )

    print("\n== Thaw readouts: gathers at the thaw-gated zone 5/6 nodes")
    for key in sorted(k for k in cells if k[0] in ("thaw_econ133_1x", "econ_m133_b50_1x")):
        counts, firsts = [], []
        for seed, r in sorted(cells[key].items()):
            ticks = []
            for node, t in r["gather_ticks_by_node"].items():
                if node.startswith("z5:") or node.startswith("z6:"):
                    ticks.extend(t)
            counts.append(len(ticks))
            if ticks:
                firsts.append(min(ticks))
        print(
            f"{key[0]:18s} {key[1]} K={key[3]:<3d} gated-node gathers {fmt(statistics.mean(counts), 1)} "
            f"first gated gather median {statistics.median(firsts) if firsts else '-'} "
            f"({len(firsts)}/{len(counts)} seeds)"
        )

    print("\n== Labor readouts: division score (mean pairwise 1 - overlap of gather-lane shares)"
          " and effective agents (inverse Simpson of productive dispatches)")
    for key in sorted(cells):
        divs, effs = [], []
        for seed, r in sorted(cells[key].items()):
            d = division_score({a: c for a, c in r["lanes_by_agent"].items()})
            if d is not None:
                divs.append(d)
            e = inv_simpson(list(r["dispatch_by_agent"].values()))
            if e is not None:
                effs.append(e)
        print(
            f"{key[0]:18s} {key[1]} {key[2]:9s} K={key[3]:<3d} division {fmt(statistics.mean(divs)) if divs else '-'} "
            f"effective agents {fmt(statistics.mean(effs), 2) if effs else '-'}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
