#!/usr/bin/env python3
"""Measure a free local headless Thaw batch with complete build provenance."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.headless_batch import ThawBatch  # noqa: E402
from openreward.python_api import API_VERSION  # noqa: E402
from openreward.sim_manager import _find_thaw_sim_binary  # noqa: E402


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _source_config(config: str) -> Path:
    candidate = Path(config)
    if candidate.is_absolute() and candidate.is_file():
        return candidate
    for path in (ROOT / "episodes" / f"{config}.toml",
                 ROOT / "episodes/demand" / f"{config}.toml"):
        if path.is_file():
            return path
    raise FileNotFoundError(f"episode config not found: {config}")


def _rss_kib(pid: int) -> int | None:
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except (OSError, ValueError):
        pass
    return None


def _process_tree_rss_mib(batch: ThawBatch) -> float | None:
    pids = [os.getpid()]
    pids.extend(env._sim.process.pid for env in batch._envs
                if env._sim is not None and env._sim.process is not None)
    samples = [_rss_kib(pid) for pid in pids]
    return round(sum(samples) / 1024, 3) if all(value is not None for value in samples) else None


def _cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.partition(":")[2].strip()
    except OSError:
        pass
    if platform.system() == "Darwin":
        completed = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"],
                                   capture_output=True, text=True, check=False)
        if completed.returncode == 0 and completed.stdout.strip():
            return completed.stdout.strip()
    return platform.processor() or platform.machine()


def _runner_commit() -> str | None:
    completed = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                               capture_output=True, text=True, check=False)
    return completed.stdout.strip() if completed.returncode == 0 else None


def measure(config: str, seeds: list[int], steps: int, ticks_per_step: int = 1) -> dict:
    if not seeds or len(seeds) > 64 or steps < 1:
        raise ValueError("use 1-64 seeds and at least one step")
    binary = Path(_find_thaw_sim_binary()).resolve()
    source = _source_config(config)
    started = time.perf_counter()
    with ThawBatch(len(seeds), ticks_per_step=ticks_per_step) as batch:
        initial = batch.reset(config, seeds)
        startup_seconds = time.perf_counter() - started
        effective_hashes = [_sha256(Path(env._sim._tmp_toml)) for env in batch._envs]
        peak_rss = _process_tree_rss_mib(batch)
        turns = initial
        stepped = 0
        stepping_started = time.perf_counter()
        for _ in range(steps):
            if any(turn.terminated for turn in turns):
                break
            turns = batch.step(tuple({} for _ in seeds))
            stepped += 1
            rss = _process_tree_rss_mib(batch)
            if rss is not None:
                peak_rss = max(peak_rss or 0, rss)
        stepping_seconds = time.perf_counter() - stepping_started
        final_ticks = [turn.tick for turn in turns]
        terminal = [turn.result if turn.terminated else None for turn in turns]
    return {
        "schema_version": 1,
        "status": "free_development_measurement",
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "config": config,
        "source_config_sha256": _sha256(source),
        "effective_config_sha256_by_slot": effective_hashes,
        "sim_binary_sha256": _sha256(binary),
        "sim_binary": str(binary),
        "runner_commit": _runner_commit(),
        "measurement_script_sha256": _sha256(Path(__file__)),
        "python_api_version": API_VERSION,
        "mode": "manual_tick_render_free",
        "workload": "one empty command batch per step; existing actions continue",
        "instances": len(seeds),
        "ticks_per_step": ticks_per_step,
        "seeds": seeds,
        "requested_steps_per_instance": steps,
        "completed_steps_per_instance": stepped,
        "final_ticks": final_ticks,
        "terminal_results": terminal,
        "startup_wall_seconds": round(startup_seconds, 6),
        "stepping_wall_seconds": round(stepping_seconds, 6),
        "aggregate_steps_per_second": round(
            stepped * len(seeds) / stepping_seconds, 3) if stepping_seconds else None,
        "aggregate_sim_ticks_per_second": round(
            stepped * ticks_per_step * len(seeds) / stepping_seconds, 3)
        if stepping_seconds else None,
        "sampled_peak_controller_plus_sim_rss_mib": peak_rss,
        "memory_sampling": "Linux /proc VmRSS at reset and after every batch step; short peaks may be missed",
        "hardware": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": _cpu_model(),
            "logical_cpus": os.cpu_count(),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="level0_1x")
    parser.add_argument("--seeds", default="7,11", help="comma-separated unsigned seeds")
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--ticks-per-step", type=int, default=1,
                        help="simulator ticks each batch step advances")
    parser.add_argument("--out", type=Path, help="new JSON report; stdout if omitted")
    args = parser.parse_args(argv)
    try:
        seeds = [int(value) for value in args.seeds.split(",")]
        report = measure(args.config, seeds, args.steps, args.ticks_per_step)
        output = json.dumps(report, indent=2, sort_keys=True) + "\n"
        if args.out:
            with args.out.open("x") as destination:
                destination.write(output)
        else:
            print(output, end="")
    except (TypeError, ValueError, OSError, RuntimeError) as exc:
        parser.exit(2, f"HEADLESS BENCHMARK FAILED: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
