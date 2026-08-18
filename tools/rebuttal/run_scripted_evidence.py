#!/usr/bin/env python3
"""Run the NeurIPS rebuttal scripted-controller evidence matrix."""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / ".venv" / "bin" / "python"
RESULT_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)


def _sim_binary_path() -> str | None:
    """Resolve the thaw-sim binary the harness will actually use (E3 provenance)."""
    explicit = os.environ.get("THAW_SIM_BINARY")
    if explicit and Path(explicit).exists():
        return explicit
    candidate = ROOT / "target" / "release" / "thaw-sim"
    return str(candidate) if candidate.exists() else None


def _sim_sha256() -> str | None:
    binary = _sim_binary_path()
    if not binary:
        return None
    digest = hashlib.sha256()
    with open(binary, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()

BOUNDARY_CELLS = (
    ("heuristic", "route_phased", None, (0, 10, 20)),
    ("heuristic", "route_interconnected", None, (10, 20, 30)),
    ("dp_replay", "route_phased", "first_feasible", (10, 20, 30)),
    ("dp_replay", "route_phased", "exhaustive", (20, 30, 40)),
    ("dp_replay", "route_interconnected", "first_feasible", (20, 30, 40)),
    ("dp_replay", "route_interconnected", "exhaustive", (30, 40, 50)),
)
CVS = (0.0, 0.25, 0.5, 0.75, 1.0)
ABLATION_NAMES = (
    "route_phased_rebuttal_4scientists",
    "route_phased_rebuttal_symmetric_drains",
    "route_phased_rebuttal_richer_graph",
)


def ensure_ablation_configs() -> list[Path]:
    """Return the one-factor ablation configs, generating any that are missing.

    These are committed real files under episodes/ (issue #200): generated only
    on a checkout that lacks them and never deleted. Generation is deterministic
    from route_phased.toml, so a committed file and a regenerated one are
    byte-identical.
    """
    source = toml.load(ROOT / "episodes" / "route_phased.toml")
    written = []

    four = json.loads(json.dumps(source))
    four["agents"]["count"] = 4

    symmetric = json.loads(json.dumps(source))
    for lane in ("thermal", "power", "biofilter"):
        symmetric["outpost"][lane]["drain_rate"] = 0.0051667

    richer = json.loads(json.dumps(source))
    routes = richer["map"]["routes"]
    for route_id, zone_a, zone_b in ((7, 1, 3), (8, 2, 5), (9, 3, 5)):
        routes.append(
            {
                "route_id": route_id,
                "zone_a": zone_a,
                "zone_b": zone_b,
                "initial_traversable": True,
                "base_traversal_cost": 1.0,
                "initial_terrain": "frozen",
            }
        )

    for name, config in zip(ABLATION_NAMES, (four, symmetric, richer), strict=True):
        path = ROOT / "episodes" / f"{name}.toml"
        if not path.exists():
            path.write_text(toml.dumps(config))
        written.append(path)
    return written


def build_schedules(out_dir: Path) -> dict[tuple[str, str], Path]:
    schedules = {}
    for episode in ("route_phased", "route_interconnected"):
        for mode in ("first_feasible", "exhaustive"):
            path = out_dir / f"schedule_{episode}_{mode}.json"
            cmd = [
                str(PYTHON),
                str(ROOT / "tools" / "dp_schedule_optimizer.py"),
                str(ROOT / "episodes" / f"{episode}.toml"),
                "--trace-out",
                str(path),
            ]
            if mode == "first_feasible":
                cmd.append("--stop-on-first-feasible")
            completed = subprocess.run(
                cmd,
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            (out_dir / f"schedule_{episode}_{mode}.log").write_text(completed.stdout)
            if completed.returncode != 0 or not path.exists():
                raise RuntimeError(f"schedule build failed: {episode}/{mode}")
            schedules[(episode, mode)] = path
    return schedules


def command_for(
    agent: str,
    episode: str,
    mode: str | None,
    schedule: Path | None,
    k: int,
    cv: float,
    seed: int,
    arm: str,
    action_log: Path,
) -> list[str]:
    script = ROOT / "tools" / "baselines" / f"{agent}_agent.py"
    cmd = [
        str(PYTHON),
        str(script),
        "--config",
        episode,
        "--no-realtime",
        "--synchronous",
        "--max-steps",
        "40000",
        "--action-log",
        str(action_log),
        "--seed",
        str(seed),
    ]
    if agent == "dp_replay":
        assert schedule is not None and mode is not None
        cmd.extend(["--schedule", str(schedule)])
    if arm == "commit_window":
        cmd.append("--commit-window")
    if k > 1:
        cmd.extend(["--action-interval-ticks", str(k)])
    if cv > 0:
        cmd.extend(["--action-interval-jitter-cv", str(cv)])
    return cmd


def run_command(cmd: list[str], timeout_seconds: float) -> tuple[int, str, bool]:
    process = subprocess.Popen(
        cmd,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )
    try:
        stdout, _ = process.communicate(timeout=timeout_seconds)
        return process.returncode, stdout, False
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            stdout, _ = process.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            stdout, _ = process.communicate()
        return process.returncode, stdout, True


def run_one(
    spec: tuple,
    schedules: dict[tuple[str, str], Path],
    failures: Path,
    logs: Path,
    timeout_seconds: float = 300,
) -> dict:
    agent, episode, mode, k, cv, seed, family, arm = spec
    schedule = schedules.get((episode, mode)) if mode else None
    arm_tag = "_cw" if arm == "commit_window" else ""
    stem = f"{family}_{agent}_{episode}_{mode or 'none'}_K{k}_cv{cv}_s{seed}{arm_tag}"
    action_log = logs / f"{stem}.jsonl"
    cmd = command_for(agent, episode, mode, schedule, k, cv, seed, arm, action_log)
    started = time.monotonic()
    returncode = 1
    stdout = ""
    timed_out = False
    for _attempt in range(3):
        returncode, stdout, timed_out = run_command(cmd, timeout_seconds)
        if returncode == 0 or (not timed_out and "Address already in use" not in stdout):
            break
        time.sleep(0.25)
    elapsed = round(time.monotonic() - started, 3)
    matches = RESULT_RE.findall(stdout)
    record = {
        "family": family,
        "agent": agent,
        "episode": episode,
        "schedule_mode": mode,
        "action_interval_ticks": k,
        "action_interval_jitter_cv": cv,
        "seed": seed,
        "arm": arm,
        "action_log": str(action_log),
        "elapsed_seconds": elapsed,
        "returncode": returncode,
        "command": cmd,
    }
    failure_path = failures / f"{stem}.log"
    if returncode == 0 and matches:
        failure_path.unlink(missing_ok=True)
        record["status"] = "ok"
        record["result"] = json.loads(matches[-1])
        return record

    record["status"] = (
        "timeout"
        if timed_out
        else ("failed" if returncode else "no_result_json")
    )
    failure_path.write_text(stdout)
    record["failure_log"] = str(failure_path)
    return record


def _arms_for(agent: str) -> tuple[str, ...]:
    # The plain reactive tree and a commit-window variant that will not
    # re-dispatch to a scientist with an in-flight action (a reviewer's
    # experiment; the K=0-collapse mechanism, D5). dp_replay has no
    # --commit-window flag, so it runs the plain arm only.
    return ("plain", "commit_window") if agent == "heuristic" else ("plain",)


def _cell_seeds(seeds: range, cv: float) -> range:
    # cv=0 is deterministic (verified by the pilot determinism gate): a single
    # seed fully characterizes the cell, so replicating 30 seeds is wasted
    # compute and statistically a pseudo-replicate (#190). cv>0 cells are
    # genuine replicates and keep the full seed set.
    return seeds if cv > 0 else range(1)


def build_specs(seeds: range) -> list[tuple]:
    specs = []
    for agent, episode, mode, ks in BOUNDARY_CELLS:
        for k in ks:
            cvs = (0.0,) if k <= 1 else CVS
            for cv in cvs:
                for arm in _arms_for(agent):
                    for seed in _cell_seeds(seeds, cv):
                        specs.append(
                            (agent, episode, mode, k, cv, seed, "boundary", arm)
                        )
    for episode in ABLATION_NAMES:
        for k in (0, 10):
            # ablations run at cv=0 (deterministic) -> single seed per arm.
            for arm in _arms_for("heuristic"):
                for seed in _cell_seeds(seeds, 0.0):
                    specs.append(
                        ("heuristic", episode, None, k, 0.0, seed, "ablation", arm)
                    )
    return specs


def spec_key(spec: tuple) -> tuple:
    agent, episode, mode, k, cv, seed, family, arm = spec
    return family, agent, episode, mode, k, cv, seed, arm


def record_key(record: dict) -> tuple:
    return (
        record["family"],
        record["agent"],
        record["episode"],
        record.get("schedule_mode"),
        record["action_interval_ticks"],
        record["action_interval_jitter_cv"],
        record["seed"],
        record.get("arm", "plain"),
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--max-parallel", type=int, default=8)
    parser.add_argument("--seed-count", type=int, default=30)
    parser.add_argument("--run-timeout-seconds", type=float, default=300)
    parser.add_argument(
        "--repair-failures",
        action="store_true",
        help="rerun non-ok and missing records in an existing summary",
    )
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    failures = args.out_dir / "failures"
    failures.mkdir(exist_ok=True)
    logs = args.out_dir / "logs"
    logs.mkdir(exist_ok=True)
    ensure_ablation_configs()
    output_path = args.out_dir / "summary.jsonl"
    output_lock = threading.Lock()
    completed_count = 0

    try:
        output_path = args.out_dir / "summary.jsonl"
        existing_records = []
        if args.repair_failures:
            existing_records = [
                json.loads(line)
                for line in output_path.read_text().splitlines()
                if line.strip()
            ]
            existing_by_key = {
                record_key(record): record for record in existing_records
            }
            expected_specs = build_specs(range(args.seed_count))
            specs = [
                spec
                for spec in expected_specs
                if spec_key(spec) not in existing_by_key
                or existing_by_key[spec_key(spec)].get("status") != "ok"
            ]
            schedules = {
                (episode, mode): args.out_dir / f"schedule_{episode}_{mode}.json"
                for episode in ("route_phased", "route_interconnected")
                for mode in ("first_feasible", "exhaustive")
            }
        else:
            schedules = build_schedules(args.out_dir)
            specs = build_specs(range(args.seed_count))
        manifest = {
            "commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
            ).strip(),
            "sim_binary": _sim_binary_path(),
            "sim_sha256": _sim_sha256(),
            "seed_count": args.seed_count,
            "cvs": CVS,
            "boundary_cells": BOUNDARY_CELLS,
            "ablations": ABLATION_NAMES,
            "arms": ("plain", "commit_window"),
            "cv0_single_seed": True,
            "run_count": len(specs),
        }
        if not args.repair_failures:
            (args.out_dir / "manifest.json").write_text(
                json.dumps(manifest, indent=2) + "\n"
            )

        repair_path = output_path.with_suffix(".repair.jsonl")
        write_path = repair_path if args.repair_failures else output_path
        with write_path.open("w") as output:
            with concurrent.futures.ThreadPoolExecutor(
                max_workers=max(1, args.max_parallel)
            ) as pool:
                futures = [
                    pool.submit(
                        run_one,
                        spec,
                        schedules,
                        failures,
                        logs,
                        args.run_timeout_seconds,
                    )
                    for spec in specs
                ]
                for future in concurrent.futures.as_completed(futures):
                    record = future.result()
                    with output_lock:
                        output.write(json.dumps(record) + "\n")
                        output.flush()
                        completed_count += 1
                        if completed_count % 50 == 0:
                            print(
                                f"completed {completed_count}/{len(specs)}",
                                flush=True,
                            )
        if args.repair_failures:
            repaired = [
                json.loads(line)
                for line in repair_path.read_text().splitlines()
                if line.strip()
            ]
            repaired_by_key = {record_key(row): row for row in repaired}
            merged = []
            merged_keys = set()
            for row in existing_records:
                key = record_key(row)
                merged.append(repaired_by_key.get(key, row))
                merged_keys.add(key)
            merged.extend(
                row
                for row in repaired
                if record_key(row) not in merged_keys
            )
            repair_path.write_text(
                "".join(json.dumps(record) + "\n" for record in merged)
            )
            repair_path.replace(output_path)
    finally:
        # Ablation configs are committed real files (issue #200); never delete.
        pass

    print(f"wrote {completed_count} records to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
