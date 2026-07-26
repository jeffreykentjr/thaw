#!/usr/bin/env python3
"""Produce reproducible qualitative and reward-alignment evidence for rebuttal."""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = Path(
    "~/Documents/scratch/thaw-experiments/"
    "paper/data/post_retune_r7"
)


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def as_float(value: object) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def quantile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[int(round((len(ordered) - 1) * q))]


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2 or len(xs) != len(ys):
        return None
    mean_x = statistics.mean(xs)
    mean_y = statistics.mean(ys)
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    denominator = math.sqrt(
        sum((x - mean_x) ** 2 for x in xs)
        * sum((y - mean_y) ** 2 for y in ys)
    )
    return numerator / denominator if denominator else None


def trace_metrics(path: Path) -> dict:
    rows = read_jsonl(path)
    action_counts = Counter(row.get("action_name") for row in rows)
    successful_deposits = [
        row
        for row in rows
        if row.get("action_name") == "deposit"
        and row.get("action_valid")
        and as_float(row.get("reward")) > 0
    ]
    subsystem_zero = {}
    integrity_thresholds = {}
    for row in rows:
        snapshot = row.get("buffer_snapshot") or {}
        tick = int(row.get("tick_after") or 0)
        for subsystem in ("thermal", "power", "biofilter"):
            state = snapshot.get(subsystem) or {}
            if as_float(state.get("buffer")) <= 0 and subsystem not in subsystem_zero:
                subsystem_zero[subsystem] = tick
        integrity = as_float(snapshot.get("integrity"))
        for threshold in (75, 50, 25, 0):
            if integrity <= threshold and str(threshold) not in integrity_thresholds:
                integrity_thresholds[str(threshold)] = tick

    return {
        "trace_path": str(path),
        "steps": len(rows),
        "last_tick": max((int(row.get("tick_after") or 0) for row in rows), default=0),
        "total_reward": sum(as_float(row.get("reward")) for row in rows),
        "successful_deposits": len(successful_deposits),
        "deposit_ticks": [int(row.get("tick_after") or 0) for row in successful_deposits],
        "action_counts": dict(sorted(action_counts.items())),
        "invalid_count": sum(not bool(row.get("action_valid")) for row in rows),
        "subsystem_first_zero_tick": subsystem_zero,
        "integrity_threshold_ticks": integrity_thresholds,
        "observation_ticks": [
            int(row.get("tick_after") or 0)
            for row in rows
            if row.get("action_name") == "observe"
        ],
        "terminal": any(bool(row.get("terminal")) for row in rows),
        "action_timeline": [
            {
                "step": row.get("step"),
                "tick": row.get("tick_after"),
                "agent": row.get("agent_id"),
                "action": row.get("action_name"),
                "result": row.get("action_result"),
                "reward": row.get("reward"),
            }
            for row in rows
            if (
                as_float(row.get("reward")) != 0
                or bool(row.get("terminal"))
                or row.get("action_name") == "deposit"
            )
        ],
    }


def frontier_audit(summary_path: Path) -> dict:
    records = [
        row for row in read_jsonl(summary_path) if row.get("status") == "ok"
    ]
    runs = []
    for record in records:
        metrics = trace_metrics(Path(record["trace_path"]))
        runs.append({**record, "trace": metrics})

    complete = [
        row
        for row in runs
        if row["label"] == "terra_60hz_complete"
    ]
    representative = None
    if complete:
        ordered = sorted(complete, key=lambda row: row["trace"]["last_tick"])
        representative = ordered[len(ordered) // 2]

    paired_controls = []
    by_key = {(row["label"], row["seed"]): row for row in runs}
    for seed in range(3):
        continuous = by_key.get(("terra_4hz_continuous", seed))
        synchronous = by_key.get(("terra_4hz_synchronous", seed))
        if not continuous or not synchronous:
            continue
        paired_controls.append(
            {
                "seed": seed,
                "continuous_observation_ticks": continuous["trace"][
                    "observation_ticks"
                ][:2],
                "synchronous_observation_ticks": synchronous["trace"][
                    "observation_ticks"
                ][:2],
                "continuous_last_tick": continuous["trace"]["last_tick"],
                "synchronous_last_tick": synchronous["trace"]["last_tick"],
                "calls_each": min(
                    continuous["trace"]["steps"],
                    synchronous["trace"]["steps"],
                ),
            }
        )

    terminal_pairs = []
    for seed in range(3):
        continuous = by_key.get(("terra_60hz_complete", seed))
        synchronous = by_key.get(("terra_60hz_synchronous_complete", seed))
        if not continuous or not synchronous:
            continue
        continuous_survival = int(
            continuous.get("result", {}).get("survival_ticks") or 0
        )
        synchronous_survival = int(
            synchronous.get("result", {}).get("survival_ticks") or 0
        )
        terminal_pairs.append(
            {
                "seed": seed,
                "continuous_survival": continuous_survival,
                "synchronous_survival": synchronous_survival,
                "survival_gain": synchronous_survival - continuous_survival,
                "continuous_deposits": continuous["trace"]["successful_deposits"],
                "synchronous_deposits": synchronous["trace"][
                    "successful_deposits"
                ],
                "continuous_outcome": continuous.get("result", {}).get("outcome"),
                "synchronous_outcome": synchronous.get("result", {}).get("outcome"),
            }
        )

    sop_terminal_pair = None
    sop_continuous = by_key.get(("terra_sop_60hz_complete", 0))
    sop_synchronous = by_key.get(("terra_sop_60hz_synchronous_complete", 0))
    if sop_continuous and sop_synchronous:
        continuous_survival = int(
            sop_continuous.get("result", {}).get("survival_ticks") or 0
        )
        synchronous_survival = int(
            sop_synchronous.get("result", {}).get("survival_ticks") or 0
        )
        sop_terminal_pair = {
            "continuous_survival": continuous_survival,
            "synchronous_survival": synchronous_survival,
            "survival_gain": synchronous_survival - continuous_survival,
            "continuous_deposits": sop_continuous["trace"]["successful_deposits"],
            "synchronous_deposits": sop_synchronous["trace"][
                "successful_deposits"
            ],
            "continuous_outcome": sop_continuous.get("result", {}).get("outcome"),
            "synchronous_outcome": sop_synchronous.get("result", {}).get("outcome"),
        }

    taxonomy = Counter()
    for row in runs:
        trace = row["trace"]
        outcome = row.get("result", {}).get("outcome")
        if outcome == "loss" and trace["successful_deposits"]:
            taxonomy["pipeline_productive_but_too_slow"] += 1
        elif outcome == "loss":
            taxonomy["loss_before_successful_deposit"] += 1
        elif outcome == "max_steps_reached":
            taxonomy["bounded_control_no_terminal"] += 1
        if trace["steps"] and trace["invalid_count"] / trace["steps"] >= 0.25:
            taxonomy["high_invalid_action_rate"] += 1

    return {
        "records": len(runs),
        "representative_frontier_failure": representative,
        "paired_continuous_synchronous_controls": paired_controls,
        "terminal_continuous_synchronous_pairs": terminal_pairs,
        "sop_terminal_pair": sop_terminal_pair,
        "failure_taxonomy_counts": dict(sorted(taxonomy.items())),
    }


def reward_audit(summary_csv: Path) -> dict:
    rows = list(csv.DictReader(summary_csv.open()))
    grouped: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for row in rows:
        grouped[(row["run_dir"], int(row["step"]))].append(row)

    selected_keys = set()
    by_run: dict[str, list[int]] = defaultdict(list)
    for run_dir, step in grouped:
        by_run[run_dir].append(step)
    for run_dir, steps in by_run.items():
        selected_keys.add((run_dir, 0))
        selected_keys.add((run_dir, max(steps)))

    groups = []
    for key in sorted(selected_keys):
        bucket = grouped.get(key, [])
        if not bucket:
            continue
        rewards = [as_float(row["total_reward"]) for row in bucket]
        survivals = [as_float(row["survival_ticks"]) for row in bucket]
        deposits = [
            as_float(row["successful_outpost_deposits"]) for row in bucket
        ]
        reward_q75 = quantile(rewards, 0.75)
        survival_q25 = quantile(survivals, 0.25)

        def compact(row: dict) -> dict:
            return {
                "rollout_id": row["rollout_id"],
                "reward": as_float(row["total_reward"]),
                "survival_ticks": as_float(row["survival_ticks"]),
                "deposits": as_float(row["successful_outpost_deposits"]),
                "invalid": as_float(row["invalid_count"]),
            }

        groups.append(
            {
                "run_dir": key[0],
                "step": key[1],
                "n": len(bucket),
                "reward_survival_pearson": pearson(rewards, survivals),
                "reward_deposit_pearson": pearson(rewards, deposits),
                "highest_reward": compact(
                    max(bucket, key=lambda row: as_float(row["total_reward"]))
                ),
                "longest_survival": compact(
                    max(bucket, key=lambda row: as_float(row["survival_ticks"]))
                ),
                "high_reward_low_survival": [
                    compact(row)
                    for row in bucket
                    if as_float(row["total_reward"]) >= reward_q75
                    and as_float(row["survival_ticks"]) <= survival_q25
                ],
            }
        )

    return {"groups": groups}


def markdown(evidence: dict) -> str:
    frontier = evidence["frontier"]
    reward = evidence["reward_alignment"]
    lines = ["# Trajectory and Reward Audit", ""]
    representative = frontier.get("representative_frontier_failure")
    if representative:
        trace = representative["trace"]
        lines += [
            "## Frontier case study",
            "",
            (
                f"Median Terra 60 Hz run: seed {representative['seed']}, "
                f"{trace['steps']} calls, terminal tick {trace['last_tick']}, "
                f"reward {trace['total_reward']:.2f}, "
                f"{trace['successful_deposits']} successful deposits."
            ),
            (
                "Subsystem first-zero ticks: "
                f"{json.dumps(trace['subsystem_first_zero_tick'], sort_keys=True)}. "
                "Integrity threshold ticks: "
                f"{json.dumps(trace['integrity_threshold_ticks'], sort_keys=True)}."
            ),
            (
                "Action counts: "
                f"{json.dumps(trace['action_counts'], sort_keys=True)}."
            ),
            "",
        ]

    lines += ["## Continuous vs paused-clock control", ""]
    for row in frontier["paired_continuous_synchronous_controls"]:
        lines.append(
            f"- Seed {row['seed']}: first observation ticks continuous="
            f"{row['continuous_observation_ticks']}, paused="
            f"{row['synchronous_observation_ticks']}."
        )
    if not frontier["paired_continuous_synchronous_controls"]:
        lines.append("- Paired controls are still running.")

    lines += ["", "## Terminal paused-clock counterfactual", ""]
    for row in frontier["terminal_continuous_synchronous_pairs"]:
        lines.append(
            f"- Seed {row['seed']}: continuous {row['continuous_outcome']} at "
            f"{row['continuous_survival']} ticks with "
            f"{row['continuous_deposits']} deposits; paused "
            f"{row['synchronous_outcome']} at {row['synchronous_survival']} "
            f"ticks with {row['synchronous_deposits']} deposits "
            f"(+{row['survival_gain']} ticks)."
        )
    sop_pair = frontier.get("sop_terminal_pair")
    if sop_pair:
        lines.append(
            f"- SOP control: continuous {sop_pair['continuous_outcome']} at "
            f"{sop_pair['continuous_survival']} ticks with "
            f"{sop_pair['continuous_deposits']} deposits; paused "
            f"{sop_pair['synchronous_outcome']} at "
            f"{sop_pair['synchronous_survival']} ticks with "
            f"{sop_pair['synchronous_deposits']} deposits "
            f"(+{sop_pair['survival_gain']} ticks)."
        )
    lines.append(
        "- Pausing improves survival and productive behavior but does not flip "
        "these frontier-controller outcomes; plan quality remains co-limiting."
    )

    lines += [
        "",
        "## Reward alignment",
        "",
        "| Run/step | n | reward-survival r | reward-deposit r | "
        "highest reward (reward/survival/deposits) | longest survival |",
        "|---|---:|---:|---:|---|---|",
    ]
    for group in reward["groups"]:
        high = group["highest_reward"]
        longest = group["longest_survival"]
        rs = group["reward_survival_pearson"]
        rd = group["reward_deposit_pearson"]
        lines.append(
            f"| {group['run_dir']} / {group['step']} | {group['n']} | "
            f"{rs:.3f} | {rd:.3f} | "
            f"{high['reward']:.2f}/{high['survival_ticks']:.0f}/"
            f"{high['deposits']:.0f} | "
            f"{longest['reward']:.2f}/{longest['survival_ticks']:.0f}/"
            f"{longest['deposits']:.0f} |"
        )
    lines += [
        "",
        (
            "The audit checks scalar alignment and representative transcripts; it does "
            "not prove that the shaped reward is exploit-free. In particular, weak "
            "reward-survival alignment should be reported as a limitation rather than "
            "as evidence of a strong learned policy."
        ),
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--frontier-summary",
        type=Path,
        default=ROOT / "rebuttal/runs/frontier_matrix/summary.jsonl",
    )
    parser.add_argument(
        "--rollout-summary",
        type=Path,
        default=ARCHIVE / "summary_rollouts.csv",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "rebuttal/evidence",
    )
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    evidence = {
        "frontier": frontier_audit(args.frontier_summary),
        "reward_alignment": reward_audit(args.rollout_summary),
    }
    (args.out_dir / "trajectory_audit.json").write_text(
        json.dumps(evidence, indent=2) + "\n"
    )
    output = args.out_dir / "trajectory_audit.md"
    output.write_text(markdown(evidence))
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
