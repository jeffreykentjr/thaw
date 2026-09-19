#!/usr/bin/env python3
"""Merge the roofline meta files and RESULT_JSON lines into summary.jsonl."""
import json
import sys
from pathlib import Path

src = Path(sys.argv[1])
dst = Path(sys.argv[2])
keep = (
    "config", "seed", "outcome", "win", "survival_ticks", "steps", "dp_min",
    "overrun_rounds", "max_round_overrun_ticks", "overrun_tolerance_ticks",
    "divergence_policy", "skipped_unresolved", "gather_failures", "deposit_failures",
    "move_mismatches", "action_interval_ticks", "action_interval_jitter_cv",
    "total_energy_spent", "mean_throughput", "synchronous",
)
rows = []
for meta_path in sorted(src.glob("*.meta.json")):
    meta = json.loads(meta_path.read_text())
    stem = meta_path.name[: -len(".meta.json")]
    log = (src / f"{stem}.log").read_text().splitlines()
    result = None
    for line in log:
        if line.startswith("RESULT_JSON: "):
            result = json.loads(line[len("RESULT_JSON: "):])
    row = {"config": meta["config"], "seed": meta["seed"], "exit_code": meta["exit_code"],
           "wall_seconds": meta["wall_seconds"]}
    if result:
        for k in keep:
            if k in result:
                row[k] = result[k]
        max_ticks = 18000
        row["survival"] = (result.get("survival_ticks") or 0) / max_ticks
        row["plan_divergence"] = 1 if result.get("outcome") == "plan_divergence" else 0
    rows.append(row)
with dst.open("w") as fh:
    for row in rows:
        fh.write(json.dumps(row) + "\n")
for row in rows:
    print(row["config"], row["seed"], "exit", row["exit_code"], row.get("outcome"),
          "surv", row.get("survival"), "overrun", row.get("overrun_rounds"),
          row.get("max_round_overrun_ticks"), "div", row.get("plan_divergence"),
          "wall", row["wall_seconds"])
