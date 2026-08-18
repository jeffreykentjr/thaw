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
        default=ROOT / "rebuttal/runs/scripted_30seed",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "rebuttal/runs/scripted_30seed/planned_k0.jsonl",
    )
    parser.add_argument("--seed-count", type=int, default=30)
    parser.add_argument("--max-parallel", type=int, default=8)
    args = parser.parse_args()
    failures = args.schedule_dir / "failures"
    schedules = {
        ("route_phased", mode): args.schedule_dir
        / f"schedule_route_phased_{mode}.json"
        for mode in ("first_feasible", "exhaustive")
    }
    specs = [
        ("dp_replay", "route_phased", mode, 0, 0.0, seed, "planned_k0")
        for mode in ("first_feasible", "exhaustive")
        for seed in range(args.seed_count)
    ]
    records = []
    with concurrent.futures.ThreadPoolExecutor(
        max_workers=args.max_parallel
    ) as pool:
        futures = [
            pool.submit(run_one, spec, schedules, failures) for spec in specs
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
