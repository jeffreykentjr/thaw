#!/usr/bin/env python3
"""Summarize the E3 headless throughput runs: median and range of the
aggregate sim ticks per wall second over three repetitions per cell.

Usage: .venv/bin/python rebuttal/runs/arxiv_supplementary_20260928/e3_throughput/summarize.py
Writes summary.json beside this script.
"""
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCIENTISTS = {"level0_1x": 2, "scalem3_1x": 3, "scalem4_1x": 4}

cells = {}
for path in sorted(HERE.glob("*_n*_rep*.json")):
    row = json.loads(path.read_text())
    cells.setdefault((row["config"], row["instances"]), []).append(row)

out = []
for (config, n), rows in sorted(cells.items(), key=lambda kv: (SCIENTISTS[kv[0][0]], kv[0][1])):
    rates = [r["aggregate_sim_ticks_per_second"] for r in rows]
    startup = [r["startup_wall_seconds"] for r in rows]
    out.append({
        "config": config, "scientists": SCIENTISTS[config], "instances": n,
        "repetitions": len(rows),
        "steps_per_instance": rows[0]["requested_steps_per_instance"],
        "ticks_per_second_median": statistics.median(rates),
        "ticks_per_second_min": min(rates), "ticks_per_second_max": max(rates),
        "ticks_per_second_reps": rates,
        "per_instance_ticks_per_second_median": statistics.median(rates) / n,
        "startup_seconds_median": statistics.median(startup),
        "all_completed": all(min(r["final_ticks"]) > r["requested_steps_per_instance"] for r in rows),
        "sim_binary_sha256": sorted({r["sim_binary_sha256"] for r in rows}),
        "files": [p.name for p in sorted(HERE.glob(f"{config}_n{n}_rep*.json"))],
    })
(HERE / "summary.json").write_text(json.dumps({"cells": out}, indent=2) + "\n")
for c in out:
    print(f"{c['config']:11s} N={c['scientists']} x{c['instances']:>2}: "
          f"{c['ticks_per_second_median']:8.1f} [{c['ticks_per_second_min']:.1f}, "
          f"{c['ticks_per_second_max']:.1f}] per-instance {c['per_instance_ticks_per_second_median']:.1f}")
