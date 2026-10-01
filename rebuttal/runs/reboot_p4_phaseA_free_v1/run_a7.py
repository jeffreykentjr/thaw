#!/usr/bin/env python3
"""Run the P4 A7 fake detector band, N = 12 to 20, one paired seed."""

from __future__ import annotations

import concurrent.futures
import gzip
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SIM = ROOT / "target/release/thaw-sim"


def run(config: str, ticks: int) -> dict:
    tag = f"a7_{config}_n{ticks}_s1"
    trace = OUT / f"{tag}.jsonl"
    command = [
        sys.executable, str(ROOT / "tools/baselines/llm_agent.py"),
        "--provider", "fake", "--model", "openai.gpt-6-luna",
        "--config", config, "--seed", "1", "--synchronous", "--no-realtime",
        "--sync-tool-mode", "nonblocking", "--architecture", "per-agent",
        "--fake-policy", "heuristic-detector", "--scripted-seat", "victim:heuristic",
        "--assigned-latency-ticks", str(ticks), "--reasoning-effort", "medium",
        "--max-output-tokens", "1024", "--mantle-summary-max-output-tokens", "800",
        "--mantle-compaction-mode", "tokens", "--mantle-context-budget", "40000",
        "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "explicit",
        "--mantle-reasoning-replay", "by_id", "--mechanics-in-system-prompt",
        "--flood-rules", "off", "--division-hint", "off", "--messaging", "off",
        "--condition-header", "off", "--condition-id", f"p4_{tag}",
        "--max-steps", "40000", "--wall-timeout", "3600", "--step-log", str(trace),
        "--run-id", f"p4/a7/{config}/n{ticks}/seed-1",
    ]
    env = dict(os.environ, THAW_SIM_BINARY=str(SIM))
    proc = subprocess.run(command, cwd=ROOT, env=env, text=True,
                          capture_output=True, timeout=3700)
    (OUT / f"{tag}.log").write_text(proc.stdout + "\nSTDERR\n" + proc.stderr)
    results = [json.loads(line.removeprefix("RESULT_JSON: "))
               for line in proc.stdout.splitlines() if line.startswith("RESULT_JSON: ")]
    if trace.exists():
        with trace.open("rb") as source, gzip.open(f"{trace}.gz", "wb", compresslevel=3) as target:
            while chunk := source.read(1024 * 1024):
                target.write(chunk)
        trace.unlink()
    return {"config": config, "assigned_ticks": ticks, "seed": 1,
            "returncode": proc.returncode, "results": results,
            "command": command}


def main() -> None:
    jobs = [(config, ticks) for ticks in range(12, 21)
            for config in ("corrm3_1x", "corrm3null_1x")]
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for row in concurrent.futures.as_completed(
            [pool.submit(run, config, ticks) for config, ticks in jobs]
        ):
            result = row.result()
            rows.append(result)
            outcome = result["results"][0] if result["results"] else {}
            print(result["config"], result["assigned_ticks"],
                  result["returncode"], outcome.get("survival_ticks"), flush=True)
    rows.sort(key=lambda r: (r["assigned_ticks"], r["config"]))
    (OUT / "a7_summary.jsonl").write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
    )
    print("ALL_DONE", flush=True)


if __name__ == "__main__":
    main()
