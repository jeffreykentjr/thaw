#!/usr/bin/env python3
"""Run 30-seed route_phased DP controls at zero dispatch gap."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
from pathlib import Path

from run_scripted_evidence import ROOT, run_one


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--schedule-dir",
        type=Path,
        default=ROOT / "rebuttal/runs/scripted_30seed_fixed",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "rebuttal/runs/scripted_30seed_fixed/planned_k0.jsonl",
    )
    parser.add_argument("--max-parallel", type=int, default=8)
    args = parser.parse_args()
    failures = args.schedule_dir / "failures"
    failures.mkdir(parents=True, exist_ok=True)
    logs = args.schedule_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    schedules = {
        ("route_phased", mode): args.schedule_dir
        / f"schedule_route_phased_{mode}.json"
        for mode in ("first_feasible", "exhaustive")
    }
    # K=0 is deterministic: a single seed fully characterizes each planned
    # control. (The committed 30-seed control was a pseudo-replicate, #190.)
    specs = [
        ("dp_replay", "route_phased", mode, 0, 0.0, 0, "planned_k0", "plain")
        for mode in ("first_feasible", "exhaustive")
    ]
    records = []
    with concurrent.futures.ThreadPoolExecutor(
        max_workers=args.max_parallel
    ) as pool:
        futures = [
            pool.submit(run_one, spec, schedules, failures, logs)
            for spec in specs
        ]
        for future in concurrent.futures.as_completed(futures):
            records.append(future.result())
    records.sort(key=lambda row: (row["schedule_mode"], row["seed"]))
    args.output.write_text(
        "".join(json.dumps(record) + "\n" for record in records)
    )
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
