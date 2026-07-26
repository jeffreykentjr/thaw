#!/usr/bin/env python3
"""Run bounded real-inference experiments for the NeurIPS rebuttal."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / ".venv" / "bin" / "python"
AGENT = ROOT / "tools" / "baselines" / "llm_agent.py"
RESULT_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)


def mantle(
    label: str,
    model: str,
    *,
    config: str = "route_phased",
    tick_rate: float = 4,
    seeds: range,
    max_steps: int,
    synchronous: bool = False,
    effort: str = "low",
    wall_timeout: int = 1800,
    request_retries: int = 0,
    prompt_variant: str = "default",
) -> list[dict]:
    return [
        {
            "label": label,
            "provider": "mantle",
            "model": model,
            "config": config,
            "tick_rate": tick_rate,
            "seed": seed,
            "max_steps": max_steps,
            "synchronous": synchronous,
            "effort": effort,
            "wall_timeout": wall_timeout,
            "request_retries": request_retries,
            "prompt_variant": prompt_variant,
        }
        for seed in seeds
    ]


def local(
    label: str,
    *,
    tick_rate: float,
    seeds: range,
    max_steps: int,
    synchronous: bool = False,
    wall_timeout: int = 1800,
) -> list[dict]:
    return [
        {
            "label": label,
            "provider": "lm-studio",
            "model": "qwen/qwen3.5-4b",
            "config": "route_phased",
            "tick_rate": tick_rate,
            "seed": seed,
            "max_steps": max_steps,
            "synchronous": synchronous,
            "effort": None,
            "wall_timeout": wall_timeout,
            "prompt_variant": "default",
        }
        for seed in seeds
    ]


def matrix() -> list[dict]:
    specs = []
    for model, short in (
        ("openai.gpt-5.6-terra", "terra"),
        ("openai.gpt-5.6-luna", "luna"),
    ):
        specs += mantle(
            f"{short}_60hz_complete",
            model,
            tick_rate=60,
            seeds=range(5),
            max_steps=300,
        )
        specs += mantle(
            f"{short}_4hz_continuous",
            model,
            tick_rate=4,
            seeds=range(3),
            max_steps=20,
        )
        specs += mantle(
            f"{short}_4hz_synchronous",
            model,
            tick_rate=4,
            seeds=range(3),
            max_steps=20,
            synchronous=True,
            wall_timeout=3600,
        )
    specs += mantle(
        "terra_2hz_continuous",
        "openai.gpt-5.6-terra",
        tick_rate=2,
        seeds=range(3),
        max_steps=20,
    )
    specs += mantle(
        "terra_8hz_continuous",
        "openai.gpt-5.6-terra",
        tick_rate=8,
        seeds=range(3),
        max_steps=20,
    )
    specs += mantle(
        "terra_medium_4hz",
        "openai.gpt-5.6-terra",
        tick_rate=4,
        seeds=range(3),
        max_steps=20,
        effort="medium",
    )
    specs += mantle(
        "terra_60hz_synchronous_complete",
        "openai.gpt-5.6-terra",
        tick_rate=60,
        seeds=range(3),
        max_steps=300,
        synchronous=True,
        wall_timeout=3600,
        request_retries=2,
    )
    specs += mantle(
        "terra_sop_60hz_complete",
        "openai.gpt-5.6-terra",
        tick_rate=60,
        seeds=range(1),
        max_steps=300,
        wall_timeout=3600,
        request_retries=2,
        prompt_variant="sop",
    )
    specs += mantle(
        "terra_sop_60hz_synchronous_complete",
        "openai.gpt-5.6-terra",
        tick_rate=60,
        seeds=range(1),
        max_steps=300,
        synchronous=True,
        wall_timeout=3600,
        request_retries=2,
        prompt_variant="sop",
    )
    specs += mantle(
        "terra_interconnected_3hz",
        "openai.gpt-5.6-terra",
        config="route_interconnected",
        tick_rate=3,
        seeds=range(3),
        max_steps=100,
    )
    specs += local(
        "qwen4b_60hz_complete",
        tick_rate=60,
        seeds=range(5),
        max_steps=300,
    )
    specs += local(
        "qwen4b_4hz_continuous",
        tick_rate=4,
        seeds=range(3),
        max_steps=20,
    )
    specs += local(
        "qwen4b_4hz_synchronous",
        tick_rate=4,
        seeds=range(3),
        max_steps=20,
        synchronous=True,
        wall_timeout=3600,
    )
    return specs


def command(spec: dict, trace_path: Path) -> list[str]:
    cmd = [
        str(PYTHON),
        str(AGENT),
        "--provider",
        spec["provider"],
        "--model",
        spec["model"],
        "--config",
        spec["config"],
        "--tick-rate",
        str(spec["tick_rate"]),
        "--max-steps",
        str(spec["max_steps"]),
        "--wall-timeout",
        str(spec["wall_timeout"]),
        "--seed",
        str(spec["seed"]),
        "--step-log",
        str(trace_path),
        "--condition-id",
        spec["label"],
        "--prompt-variant",
        spec.get("prompt_variant", "default"),
    ]
    if spec["synchronous"]:
        cmd.append("--synchronous")
    if spec["provider"] == "mantle":
        cmd.extend(
            [
                "--aws-profile",
                "bedrock",
                "--aws-region",
                "us-east-2",
                "--reasoning-effort",
                spec["effort"],
                "--max-output-tokens",
                "256",
                "--mantle-reset-interval",
                "8",
                "--request-timeout",
                "180",
                "--request-retries",
                str(spec.get("request_retries", 0)),
            ]
        )
    else:
        cmd.extend(["--base-url", "http://localhost:1235/v1"])
    return cmd


def run_one(spec: dict, out_dir: Path, local_lock: threading.Lock) -> dict:
    slug = f"{spec['label']}_s{spec['seed']}"
    trace_path = out_dir / "traces" / f"{slug}.jsonl"
    log_path = out_dir / "logs" / f"{slug}.log"
    cmd = command(spec, trace_path)
    started = time.monotonic()

    def invoke() -> subprocess.CompletedProcess:
        return subprocess.run(
            cmd,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

    if spec["provider"] == "lm-studio":
        with local_lock:
            completed = invoke()
    else:
        completed = invoke()

    log_path.write_text(completed.stdout)
    matches = RESULT_RE.findall(completed.stdout)
    record = {
        **spec,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "returncode": completed.returncode,
        "trace_path": str(trace_path),
        "log_path": str(log_path),
        "command": cmd,
    }
    if completed.returncode == 0 and matches:
        result = json.loads(matches[-1])
        record["result"] = result
        record["status"] = (
            "failed" if result.get("outcome") == "provider_error" else "ok"
        )
    else:
        record["status"] = "failed" if completed.returncode else "no_result_json"
    return record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--mantle-parallel", type=int, default=4)
    parser.add_argument(
        "--resume",
        action="store_true",
        help="run non-ok and missing cells while preserving completed records",
    )
    args = parser.parse_args()

    for child in ("traces", "logs"):
        (args.out_dir / child).mkdir(parents=True, exist_ok=True)
    expected_specs = matrix()
    summary = args.out_dir / "summary.jsonl"
    existing_records = []
    if args.resume:
        existing_records = [
            json.loads(line)
            for line in summary.read_text().splitlines()
            if line.strip()
        ]
        existing_by_key = {
            (record["label"], record["seed"]): record
            for record in existing_records
        }
        specs = [
            spec
            for spec in expected_specs
            if (spec["label"], spec["seed"]) not in existing_by_key
            or existing_by_key[(spec["label"], spec["seed"])].get("status") != "ok"
        ]
    else:
        specs = expected_specs
    manifest = {
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "specs": expected_specs,
        "note": (
            "60 Hz conditions target terminal outcomes. Lower-rate and synchronous "
            "conditions are bounded trajectory controls."
        ),
    }
    if not args.resume:
        (args.out_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n"
        )

    local_lock = threading.Lock()
    output_lock = threading.Lock()
    repair_path = summary.with_suffix(".repair.jsonl")
    write_path = repair_path if args.resume else summary
    completed_count = 0
    with write_path.open("w") as output:
        has_local = any(spec["provider"] == "lm-studio" for spec in specs)
        worker_count = max(1, args.mantle_parallel + int(has_local))
        with concurrent.futures.ThreadPoolExecutor(max_workers=worker_count) as pool:
            futures = [
                pool.submit(run_one, spec, args.out_dir, local_lock) for spec in specs
            ]
            for future in concurrent.futures.as_completed(futures):
                record = future.result()
                with output_lock:
                    output.write(json.dumps(record) + "\n")
                    output.flush()
                    completed_count += 1
                    print(
                        f"completed {completed_count}/{len(specs)} "
                        f"{record['label']} seed={record['seed']} "
                        f"status={record['status']}",
                        flush=True,
                    )
    if args.resume:
        repaired = [
            json.loads(line)
            for line in repair_path.read_text().splitlines()
            if line.strip()
        ]
        repaired_by_key = {
            (record["label"], record["seed"]): record for record in repaired
        }
        merged = []
        merged_keys = set()
        for record in existing_records:
            key = record["label"], record["seed"]
            merged.append(repaired_by_key.get(key, record))
            merged_keys.add(key)
        merged.extend(
            record
            for record in repaired
            if (record["label"], record["seed"]) not in merged_keys
        )
        repair_path.write_text(
            "".join(json.dumps(record) + "\n" for record in merged)
        )
        repair_path.replace(summary)
        (args.out_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
