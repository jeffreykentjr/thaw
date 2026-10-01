#!/usr/bin/env python3
"""Pool the P3 readouts (each block's analysis/p3_readouts.json) by
condition and report team-level means per episode: leviathans repelled
and blocked ticks, the rally latency and arrival spread of repelled
leviathans, repel starts, wasted completions, energy lost waiting, ticks
exhausted, dry trips, and on the messaging arms the rally and threat
receipts with their uptake beside the placebo rate. Per-scientist counts
(sends by scientist) are printed apart.

Usage: .venv/bin/python rebuttal/runs/reboot_p3_phaseB_v1/agg_readouts.py [--json OUT]
"""
import argparse
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.mean(xs), 3) if xs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(HERE / "readouts_by_arm.json"))
    args = ap.parse_args()
    pooled = {}
    for f in sorted(HERE.glob("*/analysis/p3_readouts.json")):
        d = json.loads(f.read_text())
        for cond, c in (d.get("conditions") or {}).items():
            pooled.setdefault(cond, []).extend(c.get("episodes") or [])
    out = {}
    for cond, eps in sorted(pooled.items()):
        joint = [e.get("joint") or {} for e in eps]
        arrivals = [a for j in joint for a in (j.get("per_arrival") or [])]
        rep = [a for a in arrivals if a.get("how") == "repelled"]
        up = [e.get("rally_uptake") or {} for e in eps]
        thr = [e.get("threat") or {} for e in eps]
        out[cond] = {
            "episodes": len(eps),
            "leviathans": len(arrivals),
            "repelled": len(rep),
            "repelled_share": round(len(rep) / len(arrivals), 3) if arrivals else None,
            "blocked_ticks_per_episode": mean([j.get("blocked_ticks") for j in joint]),
            "rally_latency_mean_repelled": mean([a.get("rally_latency") for a in rep]),
            "arrival_spread_mean_repelled": mean([a.get("arrival_spread") for a in rep]),
            "repel_starts_per_leviathan": mean([a.get("repel_starts") for a in arrivals]),
            "wasted_completions_per_episode": mean([j.get("wasted_completions") for j in joint]),
            "started_alone_per_episode": mean([j.get("started_alone") for j in joint]),
            "waiting_energy_lost_per_episode": mean([j.get("waiting_energy_lost") for j in joint]),
            "dry_trips_per_episode": mean([j.get("dry_trips") for j in joint]),
            "ticks_exhausted_per_episode": mean([t.get("ticks_exhausted") for t in thr]),
            "alert_receipts_per_episode": mean([u.get("rendered") for u in up if u]),
            "uptake_mean": mean([u.get("uptake") for u in up if u]),
            "placebo_uptake_mean": mean([u.get("placebo_uptake") for u in up if u]),
            "threat_wakes_per_episode": mean([(e.get("wakes") or {}).get("threat_wakes")
                                              if isinstance(e.get("wakes"), dict) else None
                                              for e in eps]),
        }
    Path(args.json).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    keys = ["episodes", "leviathans", "repelled", "blocked_ticks_per_episode",
            "rally_latency_mean_repelled", "arrival_spread_mean_repelled",
            "repel_starts_per_leviathan", "wasted_completions_per_episode",
            "waiting_energy_lost_per_episode", "dry_trips_per_episode",
            "ticks_exhausted_per_episode", "alert_receipts_per_episode",
            "uptake_mean", "placebo_uptake_mean"]
    print("| condition | " + " | ".join(keys) + " |")
    print("|---|" + "---:|" * len(keys))
    for cond, r in out.items():
        print(f"| {cond} | " + " | ".join("-" if r[k] is None else str(r[k]) for k in keys) + " |")


if __name__ == "__main__":
    main()
