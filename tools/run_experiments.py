#!/usr/bin/env python3
"""Experiment harness: runs baseline agents across configs and seeds, collects results to CSV."""

import argparse
import csv
import json
import os
import subprocess
import sys
import time

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

MATRIX = [
    ("heuristic", "or_standard", [42, 123, 456]),
    ("heuristic", "or_flood_cascade", [42, 123, 456]),
    ("heuristic", "or_single_plague", [42, 123, 456]),
    ("random", "or_standard", [42, 123, 456]),
    ("heuristic", "or_trust_inference", [42]),
]

# Targeted runs for paper v2: plague timing fix + communication
MATRIX_V2 = [
    ("heuristic", "or_single_plague", [42, 123]),          # adaptation metrics
    ("heuristic", "or_standard", [42]),                     # communication baseline
    ("heuristic", "or_standard", [42], ["--no-comms"]),     # control (no comms)
]

RUN_TIMEOUT = 720  # seconds (36000 ticks at 60Hz = 600s + buffer)


def expand_matrix(matrix):
    """Expand matrix into list of (agent, config, seed, extra_args) tuples."""
    runs = []
    for entry in matrix:
        agent, config, seeds = entry[0], entry[1], entry[2]
        extra_args = entry[3] if len(entry) > 3 else []
        for seed in seeds:
            runs.append((agent, config, seed, extra_args))
    return runs


def run_single(agent, config, seed, extra_args=None):
    """Run a single agent experiment. Returns parsed result dict or None."""
    script = os.path.join(PROJECT_ROOT, "tools", "baselines", f"{agent}_agent.py")
    cmd = [
        sys.executable, script,
        "--config", config,
        "--tick-rate", "60",
        "--seed", str(seed),
    ]
    if extra_args:
        cmd.extend(extra_args)
    env = dict(os.environ, PYTHONUNBUFFERED="1")

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=RUN_TIMEOUT,
            env=env,
            cwd=PROJECT_ROOT,
        )
    except subprocess.TimeoutExpired:
        return {"agent": agent, "config": config, "seed": seed, "outcome": "timeout"}

    # Find the RESULT_JSON line in stdout
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT_JSON: "):
            try:
                return json.loads(line[len("RESULT_JSON: "):])
            except json.JSONDecodeError:
                pass

    # No result line found -- agent crashed or didn't finish cleanly
    return {
        "agent": agent,
        "config": config,
        "seed": seed,
        "outcome": "error",
        "stderr_tail": (proc.stderr or "")[-500:],
    }


def write_csv(results, output_path):
    """Write results list to CSV."""
    if not results:
        return
    # Collect all keys across all results
    fieldnames = []
    seen = set()
    for r in results:
        for k in r:
            if k not in seen:
                fieldnames.append(k)
                seen.add(k)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in results:
            # Serialize nested structures as JSON so CSV columns are parseable
            row = {}
            for k, v in r.items():
                if isinstance(v, (list, dict)):
                    row[k] = json.dumps(v)
                else:
                    row[k] = v
            writer.writerow(row)


def print_summary(results):
    """Print a summary table of results."""
    print("\n=== Experiment Summary ===\n")
    # Header
    print(f"{'Agent':<12} {'Config':<22} {'Seed':<6} {'Outcome':<12} {'Survival':<10} {'Throughput':<12} {'Reward':<10}")
    print("-" * 84)
    for r in results:
        print(
            f"{r.get('agent', '?'):<12} "
            f"{r.get('config', '?'):<22} "
            f"{str(r.get('seed', '?')):<6} "
            f"{r.get('outcome', '?'):<12} "
            f"{str(r.get('survival_ticks', '-')):<10} "
            f"{str(r.get('mean_throughput', '-')):<12} "
            f"{str(r.get('total_reward', '-')):<10}"
        )


def main():
    parser = argparse.ArgumentParser(description="Run Thaw baseline experiments")
    parser.add_argument(
        "--output", default="results/experiment_results.csv",
        help="Output CSV path (default: results/experiment_results.csv)",
    )
    parser.add_argument(
        "--matrix", choices=["v1", "v2"], default="v1",
        help="Experiment matrix to run (v1=original, v2=targeted paper fixes)",
    )
    args = parser.parse_args()

    matrix = MATRIX_V2 if args.matrix == "v2" else MATRIX
    if args.matrix == "v2" and args.output == "results/experiment_results.csv":
        args.output = "results/experiment_results_v2.csv"
    runs = expand_matrix(matrix)
    total = len(runs)
    results = []

    print(f"Running {total} experiments\n")

    for i, (agent, config, seed, extra_args) in enumerate(runs, 1):
        extra_label = f" {' '.join(extra_args)}" if extra_args else ""
        print(f"[{i}/{total}] {agent} {config} seed={seed}{extra_label} ...", flush=True)
        t0 = time.monotonic()
        result = run_single(agent, config, seed, extra_args)
        elapsed = time.monotonic() - t0
        # Tag no-comms runs so they're distinguishable in results
        if "--no-comms" in (extra_args or []):
            result["agent"] = result.get("agent", agent) + "_nocomms"
        results.append(result)

        outcome = result.get("outcome", "?")
        survival = result.get("survival_ticks", "-")
        throughput = result.get("mean_throughput", "-")
        print(f"  -> outcome={outcome} survival={survival} throughput={throughput} ({elapsed:.0f}s)")

    output_path = os.path.join(PROJECT_ROOT, args.output)
    write_csv(results, output_path)
    print(f"\nResults written to {output_path}")

    print_summary(results)


if __name__ == "__main__":
    main()
