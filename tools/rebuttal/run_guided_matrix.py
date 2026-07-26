#!/usr/bin/env python3
"""Run preregistered planner-guided Terra experiments."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    from .common import (
        ROOT,
        require_clean_pushed,
        runtime_provenance,
        sha256_file,
        write_json,
    )
except ImportError:
    from common import (
        ROOT,
        require_clean_pushed,
        runtime_provenance,
        sha256_file,
        write_json,
    )

PYTHON = ROOT / ".venv" / "bin" / "python"
AGENT = ROOT / "tools" / "baselines" / "dp_replay_agent.py"
SCHEDULE = (
    ROOT
    / "rebuttal/runs/scripted_30seed/schedule_route_phased_exhaustive.json"
)
SIMULATOR = ROOT / "target/release/thaw-sim"
SCHEDULE_SHA256 = (
    "31087804ef10f67782c75ada7b1a4701578baa714b583176cdb9ba972423a2d9"
)
RESULT_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)
BATCH_ID = "guided-v1"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def condition_id(rate: int, synchronous: bool) -> str:
    if synchronous:
        return "terra_dp_guided_60hz_paused"
    return f"terra_dp_guided_{rate}hz_continuous"


def phase_specs(args) -> list[tuple[int, int, bool]]:
    if args.phase == "smoke":
        return [(60, 0, True)]
    if args.phase == "pilot":
        return [(rate, 0, False) for rate in (16, 24, 32, 40)]
    if args.phase == "extension":
        if not args.rates:
            raise ValueError("extension requires --rates")
        return [(rate, 0, False) for rate in args.rates]
    if args.phase == "confirmation":
        if len(args.rates or []) != 2:
            raise ValueError("confirmation requires exactly two --rates")
        return [
            (rate, seed, False)
            for rate in args.rates
            for seed in range(1, 11)
        ]
    if args.phase == "paused":
        return [(60, seed, True) for seed in range(10)]
    raise ValueError(args.phase)


def command(spec, paths: dict[str, Path]) -> list[str]:
    rate, seed, synchronous = spec
    cmd = [
        str(PYTHON),
        str(AGENT),
        "--guided-mantle",
        "--config",
        "route_phased",
        "--schedule",
        str(SCHEDULE),
        "--tick-rate",
        str(rate),
        "--max-steps",
        "40000",
        "--wall-timeout",
        "3600",
        "--seed",
        str(seed),
        "--aws-profile",
        "bedrock",
        "--aws-region",
        "us-east-2",
        "--action-log",
        str(paths["actions"]),
        "--jsonl-log",
        str(paths["trace"]),
        "--guidance-log",
        str(paths["guidance"]),
    ]
    if synchronous:
        cmd.extend(["--synchronous", "--no-realtime"])
    return cmd


def output_paths(out_dir: Path, spec, attempt: int) -> dict[str, Path]:
    rate, seed, synchronous = spec
    slug = f"{condition_id(rate, synchronous)}_s{seed}_a{attempt}"
    return {
        "log": out_dir / "logs" / f"{slug}.log",
        "actions": out_dir / "actions" / f"{slug}.jsonl",
        "trace": out_dir / "traces" / f"{slug}.jsonl",
        "guidance": out_dir / "guidance" / f"{slug}.jsonl",
    }


def run_attempt(out_dir: Path, spec, attempt: int) -> dict:
    rate, seed, synchronous = spec
    paths = output_paths(out_dir, spec, attempt)
    cmd = command(spec, paths)
    started_at = utc_now()
    started = time.monotonic()
    timed_out = False
    try:
        completed = subprocess.run(
            cmd,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=3700,
        )
        output = completed.stdout
        returncode = completed.returncode
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode(errors="replace")
        if isinstance(stderr, bytes):
            stderr = stderr.decode(errors="replace")
        output = stdout + stderr
        returncode = -1
    paths["log"].write_text(output)
    matches = RESULT_RE.findall(output)
    result = json.loads(matches[-1]) if matches else None
    infrastructure = (
        timed_out
        or returncode != 0
        or result is None
        or result.get("outcome") == "infrastructure_failure"
    )
    return {
        "batch_id": BATCH_ID,
        "phase": out_dir.name,
        "condition_id": condition_id(rate, synchronous),
        "tick_rate": rate,
        "seed": seed,
        "synchronous": synchronous,
        "attempt": attempt,
        "started_at": started_at,
        "ended_at": utc_now(),
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "command": cmd,
        "paths": {key: str(value) for key, value in paths.items()},
        "returncode": returncode,
        "timed_out": timed_out,
        "result": result,
        "status": "infrastructure_failure" if infrastructure else "complete",
    }


def key(record: dict) -> tuple:
    return (
        record["condition_id"],
        record["seed"],
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--phase",
        required=True,
        choices=["smoke", "pilot", "extension", "confirmation", "paused"],
    )
    parser.add_argument("--rates", type=int, nargs="*")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    git = require_clean_pushed()
    if sha256_file(SCHEDULE) != SCHEDULE_SHA256:
        raise RuntimeError("frozen schedule SHA-256 mismatch")
    if not SIMULATOR.exists():
        raise RuntimeError("build target/release/thaw-sim before running")
    specs = phase_specs(args)
    phase_dir = args.out_dir / args.phase
    for child in ("logs", "actions", "traces", "guidance"):
        (phase_dir / child).mkdir(parents=True, exist_ok=True)
    summary_path = phase_dir / "summary.jsonl"
    records = []
    if args.resume and summary_path.exists():
        records = [
            json.loads(line)
            for line in summary_path.read_text().splitlines()
            if line.strip()
        ]
    completed_keys = {
        key(record)
        for record in records
        if record["status"] == "complete"
    }
    pending = [
        spec
        for spec in specs
        if (condition_id(spec[0], spec[2]), spec[1]) not in completed_keys
    ]
    manifest = {
        **git,
        **runtime_provenance(SIMULATOR),
        "batch_id": BATCH_ID,
        "phase": args.phase,
        "runner_command": list(__import__("sys").argv),
        "schedule": str(SCHEDULE),
        "schedule_sha256": SCHEDULE_SHA256,
        "specs": [
            {
                "tick_rate": rate,
                "seed": seed,
                "synchronous": synchronous,
                "condition_id": condition_id(rate, synchronous),
            }
            for rate, seed, synchronous in specs
        ],
        "attempt_history": records,
        "started_at": utc_now(),
    }
    write_json(phase_dir / "manifest.json", manifest)

    with summary_path.open("a") as summary:
        for spec in pending:
            final = None
            prior_attempts = [
                record
                for record in records
                if key(record)
                == (condition_id(spec[0], spec[2]), spec[1])
            ]
            for attempt in range(len(prior_attempts), 2):
                record = run_attempt(phase_dir, spec, attempt)
                records.append(record)
                summary.write(json.dumps(record, sort_keys=True) + "\n")
                summary.flush()
                manifest["attempt_history"] = records
                manifest["updated_at"] = utc_now()
                write_json(phase_dir / "manifest.json", manifest)
                final = record
                if record["status"] != "infrastructure_failure":
                    break
            if final and final["status"] == "infrastructure_failure":
                manifest["status"] = "incomplete"
                manifest["ended_at"] = utc_now()
                write_json(phase_dir / "manifest.json", manifest)
                return 2
            if final is None:
                manifest["status"] = "incomplete"
                manifest["ended_at"] = utc_now()
                write_json(phase_dir / "manifest.json", manifest)
                return 2

    manifest["status"] = "complete"
    manifest["ended_at"] = utc_now()
    write_json(phase_dir / "manifest.json", manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
