#!/usr/bin/env python3
"""P2 phase B survival and cost analysis (docs/reboot/p2_phaseB.md).

Reads each block's summary.jsonl, keeps one settled row per (condition,
seed) (the last attempt that is not an infrastructure failure), and reports
per arm: n, mean survival with a 95 percent percentile bootstrap over seeds
(10,000 resamples, RNG seed 0), wins with a Clopper-Pearson interval, cost
per episode, turns per 1000 ticks and the realized per-scientist command gap.
Comparisons: unpaired bootstrap for model and card contrasts (p2_design.md
section 7; seed pairing is nominal on these configs) and paired by seed for
the budget bridge and the member-minus-twin readout that the coordinator
asked for.

Usage: .venv/bin/python rebuttal/runs/reboot_p2_phaseB_v1/analyze.py [--json OUT]
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
B = "rebuttal/runs/reboot_p2_phaseB_v1"
BR = "rebuttal/runs/reboot_roster_bridges_v1"
T = "rebuttal/runs/reboot_p2_terra_v1"

# label -> (list of block dirs, condition id, seeds or None for all)
ARMS = {
    # budget bridge (P1 gate arm, fog_r60_1x, messaging on, hint on)
    "bridge_40k_s1_10": ([f"{BR}/luna_b40_a", f"{BR}/luna_b40_b"], "luna_FOGR60_assigned16_peragentmsg", None),
    "bridge_120k_s1_10": ([f"{BR}/luna_b120_a", f"{BR}/luna_b120_b"], "luna_FOGR60_assigned16_peragentmsg", None),
    "bridge_40k_s11_20": ([f"{B}/b0_bridge40"], "luna_FOGR60_assigned16_peragentmsg", None),
    "bridge_120k_s11_20": ([f"{B}/b0_bridge120"], "luna_FOGR60_assigned16_peragentmsg", None),
    # shared control (E133B50), gate arm
    "luna_ctl_nohint": ([f"{B}/b0_ctl", f"{B}/b1_ctl"], "luna_E133B50_assigned16_peragentnohint", None),
    "luna_ctl_hint": ([f"{B}/b0_ctl"], "luna_E133B50_assigned16_peragent", None),
    "luna_L0_nohint": ([f"{B}/b0_spec"], "luna_L0_assigned16_peragentnohint", None),
    # members, Luna, gate arm
    "luna_DEP": ([f"{B}/b1_dep_a", f"{B}/b1_dep_b"], "luna_DEP_assigned16_peragentnohint", None),
    "luna_twin_regrow": ([f"{B}/b1_twinrg_a", f"{B}/b1_twinrg_b"], "luna_E133B50_assigned16_peragentnohintregrow", None),
    "luna_FRONTFOG": ([f"{B}/ff_a", f"{B}/ff_b"], "luna_FRONTFOG_assigned16_peragentmsg", None),
    "luna_THAW": ([f"{B}/b0_thaw", f"{B}/b1_thaw"], "luna_THAW_assigned16_peragentnohint", None),
    "luna_SPEC": ([f"{B}/b0_spec", f"{B}/b1_spec"], "luna_SPEC_assigned16_peragentnohint", None),
    "luna_SPEC_hint": ([f"{B}/b3_spec16"], "luna_SPEC_assigned16_peragent", None),
    "luna_SPEC_seat": ([f"{B}/b3_spec16seat"], "luna_SPEC_assigned16_peragentnohint_seat1heuristicmem", None),
    "luna_SPEC_seatmis": ([f"{B}/b3_spec16mis"], "luna_SPEC_assigned16_peragentnohint_seat1heuristicmemmis03tick", None),
    # B2a sparser arm (Amendment 1, item 7)
    "luna_SPEC64": ([f"{B}/b1_spec64", f"{B}/b1_spec64b"], "luna_SPEC_assigned64_peragentnohint", None),
    "luna_SPEC64_hint": ([f"{B}/b3_spec64"], "luna_SPEC_assigned64_peragent", None),
    "luna_SPEC64_seat": ([f"{B}/b3_spec64seat"], "luna_SPEC_assigned64_peragentnohint_seat1heuristicmem", None),
    "luna_SPEC64_seatmis": ([f"{B}/b3_spec64mis"], "luna_SPEC_assigned64_peragentnohint_seat1heuristicmemmis03tick", None),
    "luna_SPEC48": ([f"{B}/b1_spec64"], "luna_SPEC_assigned48_peragentnohint", None),
    "luna_SPEC48_hint": ([f"{B}/b3_spec64"], "luna_SPEC_assigned48_peragent", None),
    "luna_SPEC48_seat": ([f"{B}/b3_spec64seat"], "luna_SPEC_assigned48_peragentnohint_seat1heuristicmem", None),
    "luna_SPEC48_seatmis": ([f"{B}/b3_spec64mis"], "luna_SPEC_assigned48_peragentnohint_seat1heuristicmemmis03tick", None),
    # header bridge (Amendment 3): header off, and the header-on comparators
    "hdr_off_r60": ([f"{B}/hdr_r60_a", f"{B}/hdr_r60_b"], "luna_FOGR60_assigned16_peragentmsgnocond", None),
    "hdr_off_open": ([f"{B}/hdr_open_a", f"{B}/hdr_open_b"], "luna_FOGOPEN_assigned16_peragentmsgnocond", None),
    "hdr_off_thaw": ([f"{B}/hdr_thaw_a", f"{B}/hdr_thaw_b"], "luna_THAW_assigned16_peragentnohintnocond", None),
    "hdr_off_ctl": ([f"{B}/hdr_ctl_a", f"{B}/hdr_ctl_b"], "luna_E133B50_assigned16_peragentnohintnocond", None),
    "p1_open_120k": (["rebuttal/runs/reboot_p1_B1_open_a", "rebuttal/runs/reboot_p1_B1_open_b"], "luna_FOGOPEN_assigned16_peragentmsg", None),
    # Amendment 4: Terra where Luna is off the ceiling
    "terra_SPEC64": ([f"{T}/spec64_s{i}" for i in range(1, 7)], "terra_SPEC_assigned64_peragentnohint", None),
    "terra_FRONTFOG": ([f"{T}/ff_s{i}" for i in range(1, 7)], "terra_FRONTFOG_assigned16_peragentmsg", None),
    # Terra
    "terra_ctl_nohint": ([f"{B}/b2_terra_ctl"], "terra_E133B50_assigned16_peragentnohint", None),
    "terra_THAW": ([f"{B}/b2_terra_thaw"], "terra_THAW_assigned16_peragentnohint", None),
    "terra_L0_nohint": ([f"{B}/b2_terra_l0"], "terra_L0_assigned16_peragentnohint", None),
    "terra_SPEC": ([f"{B}/b2_terra_spec"], "terra_SPEC_assigned16_peragentnohint", None),
}

UNPAIRED = [
    ("THAW front cost, Luna (control minus member)", "luna_ctl_nohint", "luna_THAW"),
    ("plague cost, Luna (twin with the regrowth line minus DEP)", "luna_twin_regrow", "luna_DEP"),
    ("regrowth line alone, Luna (twin with line minus plain twin)", "luna_twin_regrow", "luna_ctl_nohint"),
    ("mixed contrast, Luna (plain control minus DEP)", "luna_ctl_nohint", "luna_DEP"),
    ("front cost under fog, Luna (FOGR60 at 40k, seeds 1-20, minus FRONTFOG)", "bridge_40k_all", "luna_FRONTFOG"),
    ("SPEC minus control, Luna", "luna_SPEC", "luna_ctl_nohint"),
    ("division hint on the control (on minus off)", "luna_ctl_hint", "luna_ctl_nohint"),
    ("division hint on SPEC, assigned16 (on minus off)", "luna_SPEC_hint", "luna_SPEC"),
    ("v2 power seat on SPEC, assigned16 (seat minus two Luna)", "luna_SPEC_seat", "luna_SPEC"),
    ("mistaken v2 seat on SPEC, assigned16 (mistaken minus competent)", "luna_SPEC_seatmis", "luna_SPEC_seat"),
    ("division hint on SPEC, assigned64 (on minus off)", "luna_SPEC64_hint", "luna_SPEC64"),
    ("v2 power seat on SPEC, assigned64 (seat minus two Luna)", "luna_SPEC64_seat", "luna_SPEC64"),
    ("mistaken v2 seat on SPEC, assigned64 (mistaken minus competent)", "luna_SPEC64_seatmis", "luna_SPEC64_seat"),
    ("division hint on SPEC, assigned48 (on minus off)", "luna_SPEC48_hint", "luna_SPEC48"),
    ("v2 power seat on SPEC, assigned48 (seat minus two Luna)", "luna_SPEC48_seat", "luna_SPEC48"),
    ("assigned16 minus assigned64 on SPEC, Luna", "luna_SPEC", "luna_SPEC64"),
    ("Terra minus Luna, control", "terra_ctl_nohint", "luna_ctl_nohint"),
    ("Terra minus Luna, THAW", "terra_THAW", "luna_THAW"),
    ("THAW front cost, Terra (control minus member)", "terra_ctl_nohint", "terra_THAW"),
    ("40k minus 120k, bridge seeds 11-20 (unpaired)", "bridge_40k_s11_20", "bridge_120k_s11_20"),
    ("Terra minus Luna, SPEC at assigned64 (Terra 6 seeds, Luna 10)", "terra_SPEC64", "luna_SPEC64"),
    ("Terra minus Luna, FRONTFOG (Terra 6 seeds, Luna 10)", "terra_FRONTFOG", "luna_FRONTFOG"),
    ("Terra SPEC64 minus Luna with the v2 power seat at assigned64", "terra_SPEC64", "luna_SPEC64_seat"),
]
PAIRED = [
    ("40k minus 120k, bridge seeds 1-10", "bridge_40k_s1_10", "bridge_120k_s1_10"),
    ("40k minus 120k, bridge seeds 11-20", "bridge_40k_s11_20", "bridge_120k_s11_20"),
    ("40k minus 120k, bridge seeds 1-20", "bridge_40k_all", "bridge_120k_all"),
    ("THAW front cost, Luna, paired by seed (control minus member)", "luna_ctl_nohint", "luna_THAW"),
    ("plague cost, Luna, paired by seed (twin with line minus DEP)", "luna_twin_regrow", "luna_DEP"),
    ("regrowth line alone, Luna, paired by seed (twin with line minus plain twin)", "luna_twin_regrow", "luna_ctl_nohint"),
    ("mixed contrast, Luna, paired by seed (plain control minus DEP)", "luna_ctl_nohint", "luna_DEP"),
    ("front cost under fog, Luna, paired by seed (FOGR60 40k minus FRONTFOG)", "bridge_40k_all", "luna_FRONTFOG"),
    ("Terra minus Luna, SPEC at assigned64, paired by seed", "terra_SPEC64", "luna_SPEC64"),
    ("Terra minus Luna, FRONTFOG, paired by seed", "terra_FRONTFOG", "luna_FRONTFOG"),
]


def load_rows(dirs, condition, seeds):
    best = {}
    for d in dirs:
        p = ROOT / d / "summary.jsonl"
        if not p.exists():
            continue
        for line in p.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("condition_id") != condition or r.get("infra_excluded"):
                continue
            if r.get("outcome") in ("infrastructure_failure", "provider_failure"):
                continue
            if seeds is not None and r["seed"] not in seeds:
                continue
            key = r["seed"]
            if key not in best or r.get("attempt", 1) >= best[key].get("attempt", 1):
                best[key] = r
    return best


def boot_mean(x, n_boot=10000, seed=0):
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    m = x[idx].mean(axis=1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def boot_diff(a, b, n_boot=10000, seed=0):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    rng = np.random.default_rng(seed)
    ia = rng.integers(0, len(a), size=(n_boot, len(a)))
    ib = rng.integers(0, len(b), size=(n_boot, len(b)))
    d = a[ia].mean(axis=1) - b[ib].mean(axis=1)
    return [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]


def _binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def _solve(f, target):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if f(mid) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def cp(k, n):
    """Clopper-Pearson 95 percent interval for k wins in n."""
    # P(X >= k) rises with p, so solve on its negation, which falls.
    lo = 0.0 if k == 0 else _solve(lambda p: _binom_cdf(k - 1, n, p) - 1, -0.025)
    hi = 1.0 if k == n else _solve(lambda p: _binom_cdf(k, n, p), 0.025)
    return [lo, hi]


def arm_stats(rows):
    seeds = sorted(rows)
    s = [rows[k]["survival_fraction"] for k in seeds]
    wins = sum(1 for k in seeds if rows[k]["survival_fraction"] >= 0.999999)
    cost = [rows[k].get("cost_usd") or 0.0 for k in seeds]
    ticks = [rows[k].get("survival_ticks") or rows[k].get("achieved_tick") or 0 for k in seeds]
    steps = [rows[k].get("steps") or 0 for k in seeds]
    gap = [rows[k].get("realized_mean_gap") for k in seeds if rows[k].get("realized_mean_gap") is not None]
    tokp = sum(rows[k].get("tokens_prompt") or 0 for k in seeds)
    tokc = sum(rows[k].get("tokens_cached") or 0 for k in seeds)
    wall = [rows[k].get("wall_seconds") or 0 for k in seeds]
    return {
        "n": len(s),
        "seeds": seeds,
        "survival": s,
        "mean": float(np.mean(s)),
        "ci95": boot_mean(s),
        "wins": wins,
        "wins_cp95": cp(wins, len(s)),
        "cost_mean_usd": float(np.mean(cost)),
        "cost_median_usd": float(np.median(cost)),
        "cost_total_usd": float(np.sum(cost)),
        "turns_per_ktick": float(np.sum(steps) / max(1, np.sum(ticks)) * 1000),
        "realized_mean_gap_median": float(np.median(gap)) if gap else None,
        "cache_hit": (tokc / tokp) if tokp else None,
        "wall_min_median": float(np.median(wall) / 60),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(ROOT / B / "analysis.json"))
    args = ap.parse_args()
    raw = {label: load_rows(*spec) for label, spec in ARMS.items()}
    raw["bridge_40k_all"] = {**raw["bridge_40k_s1_10"], **raw["bridge_40k_s11_20"]}
    raw["bridge_120k_all"] = {**raw["bridge_120k_s1_10"], **raw["bridge_120k_s11_20"]}
    arms = {k: arm_stats(v) for k, v in raw.items() if v}
    comps = []
    for name, a, b in UNPAIRED:
        if a in arms and b in arms:
            d = arms[a]["mean"] - arms[b]["mean"]
            comps.append({"name": name, "kind": "unpaired", "a": a, "b": b,
                          "diff": d, "ci95": boot_diff(arms[a]["survival"], arms[b]["survival"])})
    for name, a, b in PAIRED:
        if a in raw and b in raw:
            common = sorted(set(raw[a]) & set(raw[b]))
            if not common:
                continue
            d = [raw[a][k]["survival_fraction"] - raw[b][k]["survival_fraction"] for k in common]
            comps.append({"name": name, "kind": "paired", "a": a, "b": b, "n": len(common),
                          "diff": float(np.mean(d)), "ci95": boot_mean(d)})
    # Header bridge: each pair's gap (twin minus member) with the header off
    # and on, paired by seed over the seeds present in all four arms.
    gaps = []
    for name, on_twin, on_mem, off_twin, off_mem in (
        ("fog pair (FOGOPEN minus FOGR60)", "p1_open_120k", "bridge_40k_s1_10", "hdr_off_open", "hdr_off_r60"),
        ("thaw-front pair (E133B50 minus THAW)", "luna_ctl_nohint", "luna_THAW", "hdr_off_ctl", "hdr_off_thaw"),
    ):
        arms4 = [raw.get(k, {}) for k in (on_twin, on_mem, off_twin, off_mem)]
        common = sorted(set.intersection(*(set(a) for a in arms4))) if all(arms4) else []
        if not common:
            continue
        sv = [[a[k]["survival_fraction"] for k in common] for a in arms4]
        g_on = np.array(sv[0]) - np.array(sv[1])
        g_off = np.array(sv[2]) - np.array(sv[3])
        gaps.append({
            "name": name, "n": len(common), "seeds": common,
            "gap_header_on": float(g_on.mean()), "gap_header_on_ci95": boot_mean(g_on),
            "gap_header_off": float(g_off.mean()), "gap_header_off_ci95": boot_mean(g_off),
            "off_minus_on": float((g_off - g_on).mean()), "off_minus_on_ci95": boot_mean(g_off - g_on),
        })
    out = {"arms": arms, "comparisons": comps, "header_bridge": gaps}
    Path(args.json).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print("| arm | n | mean [95% CI] | wins [CP 95%] | USD/ep mean (median) | turns/kt | gap | hit | wall min |")
    print("|---|---:|---|---|---|---:|---:|---:|---:|")
    for k, a in arms.items():
        ci = a["ci95"]
        print(f"| {k} | {a['n']} | {a['mean']:.3f} [{ci[0]:.3f}, {ci[1]:.3f}] | {a['wins']} "
              f"[{a['wins_cp95'][0]:.2f}, {a['wins_cp95'][1]:.2f}] | {a['cost_mean_usd']:.2f} "
              f"({a['cost_median_usd']:.2f}) | {a['turns_per_ktick']:.1f} | "
              f"{a['realized_mean_gap_median'] if a['realized_mean_gap_median'] is None else round(a['realized_mean_gap_median'], 1)} | "
              f"{a['cache_hit'] if a['cache_hit'] is None else round(a['cache_hit'], 3)} | {a['wall_min_median']:.0f} |")
    print()
    for c in comps:
        n = f" n={c['n']}" if "n" in c else ""
        print(f"- {c['name']} ({c['kind']}{n}): {c['diff']:+.3f} [{c['ci95'][0]:+.3f}, {c['ci95'][1]:+.3f}]")
    for g in gaps:
        print(f"- header bridge, {g['name']}, n={g['n']}: on {g['gap_header_on']:+.3f} "
              f"[{g['gap_header_on_ci95'][0]:+.3f}, {g['gap_header_on_ci95'][1]:+.3f}], off "
              f"{g['gap_header_off']:+.3f} [{g['gap_header_off_ci95'][0]:+.3f}, "
              f"{g['gap_header_off_ci95'][1]:+.3f}], off minus on {g['off_minus_on']:+.3f} "
              f"[{g['off_minus_on_ci95'][0]:+.3f}, {g['off_minus_on_ci95'][1]:+.3f}]")


if __name__ == "__main__":
    main()
