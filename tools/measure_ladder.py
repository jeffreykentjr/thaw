#!/usr/bin/env python3
"""Measure a provisional three-tier ladder with the free scripted controller."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import statistics
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.experiments.run_level_matrix import parse_result, survival_ticks_of  # noqa: E402
from tools.scenario_manifest import materialize, resolve  # noqa: E402

DEFAULT_REGISTRY = ROOT / "scenarios/ladder_v1.json"
HEURISTIC = ROOT / "tools/baselines/heuristic_agent.py"
SAMPLE_SECONDS = 0.05


class LadderError(ValueError):
    """The ladder registration or one measurement is invalid."""


def load_registry(path: Path) -> list[dict]:
    data = json.loads(path.read_text())
    if data.get("schema_version") != 1 or not isinstance(data.get("tiers"), list):
        raise LadderError("ladder registry needs schema_version 1 and tiers")
    tiers = data["tiers"]
    if len(tiers) != 3:
        raise LadderError("first ladder slice requires exactly three tiers")
    seen = set()
    for tier in tiers:
        if set(tier) != {"id", "label", "manifest", "status"}:
            raise LadderError("ladder tier has missing or unknown fields")
        if (not isinstance(tier["id"], str)
                or not re.fullmatch(r"[a-z0-9_]+", tier["id"])
                or tier["id"] in seen):
            raise LadderError("ladder tier id must be unique and filename-safe")
        if tier["status"] != "provisional":
            raise LadderError("first ladder tiers must remain provisional")
        if not isinstance(tier["label"], str) or not tier["label"]:
            raise LadderError("ladder tier needs a label")
        if not isinstance(tier["manifest"], str):
            raise LadderError("ladder tier needs a manifest path")
        seen.add(tier["id"])
    return tiers


def parse_seeds(value: str) -> list[int]:
    try:
        seeds = [int(part.strip()) for part in value.split(",")]
    except ValueError as exc:
        raise LadderError("seeds must be comma-separated nonnegative integers") from exc
    if not seeds or any(seed < 0 for seed in seeds) or len(set(seeds)) != len(seeds):
        raise LadderError("seeds must be distinct nonnegative integers")
    return seeds


def _children(pid: int) -> list[int]:
    try:
        return [int(value) for value in
                Path(f"/proc/{pid}/task/{pid}/children").read_text().split()]
    except (OSError, ValueError):
        return []


def _rss_kib(pid: int) -> int:
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except (OSError, ValueError, IndexError):
        pass
    return 0


def process_tree_rss_kib(pid: int) -> int:
    """One sampled sum of controller and descendant RSS on Linux."""
    pending = [pid]
    seen = set()
    total = 0
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        pending.extend(_children(current))
        total += _rss_kib(current)
    return total


def run_scripted(command: list[str], binary: Path, log_path: Path,
                 timeout_seconds: float) -> dict:
    env = os.environ.copy()
    env["THAW_SIM_BINARY"] = str(binary)
    env.pop("THAW_SIM_EXTRA_ARGS", None)
    started = time.monotonic()
    peak_kib = 0
    with log_path.open("w") as log:
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        try:
            while process.poll() is None:
                peak_kib = max(peak_kib, process_tree_rss_kib(process.pid))
                if time.monotonic() - started > timeout_seconds:
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait()
                    raise LadderError(f"scripted run timed out; see {log_path}")
                time.sleep(SAMPLE_SECONDS)
            peak_kib = max(peak_kib, process_tree_rss_kib(process.pid))
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
    wall_seconds = time.monotonic() - started
    output = log_path.read_text()
    result, parse_error = parse_result(output)
    if process.returncode != 0 or parse_error or not isinstance(result, dict):
        raise LadderError(
            f"scripted run failed (exit {process.returncode}, {parse_error}); see {log_path}")
    survival = survival_ticks_of(result)
    if survival is None or result.get("outcome") not in {"win", "partial", "loss"}:
        raise LadderError(f"scripted run has invalid terminal result; see {log_path}")
    return {"outcome": result["outcome"], "survival_ticks": survival,
            "wall_seconds": round(wall_seconds, 3),
            "peak_process_tree_rss_mib": round(peak_kib / 1024, 3) if peak_kib else None,
            "log": str(log_path)}


def summarize(runs: list[dict]) -> dict:
    survival = [run["survival_ticks"] for run in runs]
    wall = [run["wall_seconds"] for run in runs]
    memory = [run["peak_process_tree_rss_mib"] for run in runs
              if run["peak_process_tree_rss_mib"] is not None]
    return {
        "scripted_win_fraction_proxy": sum(run["outcome"] == "win" for run in runs) / len(runs),
        "survival_ticks": {"min": min(survival), "median": statistics.median(survival),
                           "max": max(survival)},
        "wall_seconds_median": round(statistics.median(wall), 3),
        "peak_process_tree_rss_mib_median": round(statistics.median(memory), 3) if memory else None,
    }


def measure(registry: Path, seeds: list[int], binary: Path, out_dir: Path,
            timeout_seconds: float, selected: set[str] | None = None) -> dict:
    if timeout_seconds <= 0:
        raise LadderError("timeout_seconds must be positive")
    tiers = load_registry(registry)
    if selected and selected - {tier["id"] for tier in tiers}:
        raise LadderError("selected tier is not registered")
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise LadderError(f"sim binary is not executable: {binary}")
    binary = binary.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "schema_version": 1,
        "status": "provisional_scripted_proxy",
        "controller": "heuristic_v2_lane_assignment_runway_commit_window",
        "binary": {"path": str(binary),
                   "sha256": hashlib.sha256(binary.read_bytes()).hexdigest()},
        "seed_set": seeds,
        "registry": {"path": str(registry.resolve()),
                     "sha256": hashlib.sha256(registry.read_bytes()).hexdigest()},
        "memory_method": "50 ms sampled sum of controller and descendant VmRSS on Linux",
        "tiers": [],
    }
    for tier in tiers:
        if selected and tier["id"] not in selected:
            continue
        entry = {"id": tier["id"], "label": tier["label"],
                 "status": "provisional", "runs": []}
        for seed in seeds:
            manifest = ROOT / tier["manifest"]
            resolved = resolve(manifest, allow_unadmitted_dev=True,
                               seed_override=seed)
            if resolved["benchmark_admitted"]:
                raise LadderError("provisional tier unexpectedly benchmark admitted")
            stem = f"{tier['id']}_s{seed}"
            config_path = out_dir / f"{stem}.toml"
            log_path = out_dir / f"{stem}.log"
            materialize(resolved, config_path)
            command = [sys.executable, str(HEURISTIC), "--config", str(config_path.resolve()),
                       "--seed", str(seed), "--tick-rate", "60", "--no-realtime",
                       "--synchronous", "--max-steps", str(resolved["config"]["max_ticks"] * 4),
                       "--lane-assignment", "--priority", "runway", "--commit-window"]
            result = run_scripted(command, binary, log_path, timeout_seconds)
            result.update({"seed": seed, "config_sha256": resolved["config_sha256"],
                           "scenario_sha256": resolved["scenario_sha256"],
                           "config": str(config_path), "sources": resolved["sources"],
                           "command": command, "max_ticks": resolved["config"]["max_ticks"],
                           "benchmark_admitted": False})
            entry["runs"].append(result)
            print(f"{tier['id']} seed {seed}: {result['outcome']} "
                  f"{result['survival_ticks']}/{result['max_ticks']} ticks, "
                  f"{result['wall_seconds']} s", flush=True)
        entry["summary"] = summarize(entry["runs"])
        report["tiers"].append(entry)
        (out_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--seeds", default="42,123")
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=float, default=900)
    parser.add_argument("--tiers", help="comma-separated subset for a quick probe")
    args = parser.parse_args(argv)
    try:
        seeds = parse_seeds(args.seeds)
        selected = set(args.tiers.split(",")) if args.tiers else None
        report = measure(args.registry, seeds, args.sim_binary, args.out_dir,
                         args.timeout_seconds, selected)
    except (LadderError, OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps({"status": report["status"], "report": str(args.out_dir / "report.json")},
                     sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
