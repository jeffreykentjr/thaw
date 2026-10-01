#!/usr/bin/env python3
"""Pool the per-episode P2 readouts of each phase B arm across its blocks.

Each block's analysis/behavioral_readouts.json (behavioral_readouts.py --p2
on) holds one P2 readout per episode. This script collects them by condition
over the block dirs analyze.py lists for each arm and prints medians (and
means for shares), plus the per-scientist division detail for B2a. Output:
readouts_by_arm.json next to this script.

Usage: .venv/bin/python rebuttal/runs/reboot_p2_phaseB_v1/agg_readouts.py
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze  # noqa: E402

FIELDS = {
    "division_score": ("division", "division_score"),
    "lane_assignment_error": ("lane_assignment_error", "error"),
    "crossings_per_scientist_per_ktick": ("crossings", "per_scientist_per_ktick"),
    "effective_agents": ("effective_agents", "effective_agents"),
    "busy_sum": ("busy_fraction", "sum"),
    "duplicate_rate": ("duplicate_trips", "duplicate_rate"),
    "reassignment_lag": ("depletion", "reassignment_lag"),
    "lag_minus_dp": ("depletion", "lag_minus_dp"),
    "dry_moves": ("depletion", "dry_moves"),
    "dry_gathers": ("depletion", "dry_gathers"),
    "power_share_before": ("depletion", "lane_share_before"),
    "power_share_after": ("depletion", "lane_share_after"),
    "median_unlock_uptake_lag": ("thaw_front", "median_uptake_lag"),
    "late_supply_from_unlocked": ("thaw_front", "late_supply_from_unlocked"),
}


def get(ep, path):
    x = ep
    for key in path:
        if not isinstance(x, dict):
            return None
        x = x.get(key)
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def main():
    out = {}
    for label, (dirs, condition, _seeds) in analyze.ARMS.items():
        episodes = {}
        for d in dirs:
            p = analyze.ROOT / d / "analysis" / "behavioral_readouts.json"
            if not p.exists():
                continue
            rep = json.loads(p.read_text())
            cond = ((rep.get("p2") or {}).get("conditions") or {}).get(condition)
            if not cond:
                continue
            for ep in cond["episodes"]:
                episodes[ep["seed"]] = ep
        if not episodes:
            continue
        row = {"n": len(episodes)}
        for name, path in FIELDS.items():
            vals = [get(e, path) for e in episodes.values()]
            vals = [v for v in vals if v is not None]
            if vals:
                row[name] = {"median": statistics.median(vals), "mean": statistics.fmean(vals), "n": len(vals)}
        out[label] = row
    (HERE / "readouts_by_arm.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    cols = list(FIELDS)
    print("| arm | n | " + " | ".join(cols) + " |")
    print("|---|---:|" + "---:|" * len(cols))
    for label, row in out.items():
        cells = []
        for c in cols:
            v = row.get(c)
            cells.append("-" if v is None else f"{v['median']:.3g}")
        print(f"| {label} | {row['n']} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
