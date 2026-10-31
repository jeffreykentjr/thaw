#!/usr/bin/env python3
"""Free measured/sampled clock checks with exact simulator replay in both architectures.

This uses synthetic model responses and costs zero dollars. It validates the
instrument; its capped episodes do not calibrate task difficulty or model skill.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.experiments.build_injected_latency import build_pool


def run_checked(command, *, env, log):
    result = subprocess.run(command, cwd=ROOT, env=env, text=True,
                            capture_output=True, timeout=180)
    log.write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"command failed ({result.returncode}): {log}")
    return result.stdout


def check(out: Path, binary: Path, *, steps=24, latency_ms=50.0):
    out = out.resolve()
    binary = binary.resolve()
    # A second invocation must not overwrite a source or its replay evidence.
    out.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, THAW_SIM_BINARY=str(binary))
    env.pop("THAW_SIM_EXTRA_ARGS", None)
    env.pop("THAW_METRICS_PATH", None)
    env.pop("THAW_METRICS_DIR", None)
    cases = []
    for architecture in ("centralized", "per-agent"):
        pool_path = None
        for clock in ("measured", "sampled"):
            condition = f"fake_LATSHORT_{architecture}_{clock}"
            directory = out / condition
            traces = directory / "traces"
            traces.mkdir(parents=True)
            trace = traces / f"{condition}_s101_a1.jsonl"
            log = directory / "runner.log"
            command = [sys.executable, str(ROOT / "tools/baselines/llm_agent.py"),
                "--provider", "fake", "--model", "openai.gpt-6-luna",
                "--config", "latshort_1x", "--seed", "101",
                "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
                "--architecture", architecture, "--fake-policy", "heuristic",
                "--max-steps", str(steps), "--max-steps-scope", "team",
                "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "implicit",
                "--mantle-context-budget", "9000", "--reasoning-effort", "medium",
                "--latency-replay-rate", "8", "--fake-latency-ms", str(latency_ms),
                "--sample-model-latency-only", "--final-snapshot", "on",
                "--condition-id", condition, "--step-log", str(trace),
                "--run-id", f"free-clock-check/{condition}/seed-101"]
            if pool_path is not None:
                command += ["--injected-latency-file", str(pool_path),
                            "--injected-latency-seed", "7101"]
            stdout = run_checked(command, env=env, log=log)
            results = [json.loads(line.removeprefix("RESULT_JSON: "))
                       for line in stdout.splitlines() if line.startswith("RESULT_JSON: ")]
            if len(results) != 1:
                raise RuntimeError(f"missing unique runner result: {log}")
            result = results[0]
            diagnostics = result["clock_diagnostics"]
            if (not diagnostics["charges_match"] or not diagnostics["precise_inputs_match"]
                    or not diagnostics["precise_input_rows"]):
                raise RuntimeError(f"clock accounting failed: {log}")
            replay_path = directory / "replay.json"
            replay_command = [sys.executable, str(ROOT / "tools/seat/replay_session.py"),
                              str(trace), "--result", str(log), "--sim-binary", str(binary),
                              "--out", str(replay_path)]
            run_checked(replay_command, env=env, log=directory / "replay.log")
            replay = json.loads(replay_path.read_text())
            cases.append({"architecture": architecture, "clock": clock,
                "source_trace": str(trace.relative_to(out)),
                "runner_log": str(log.relative_to(out)),
                "command": command, "replay_command": replay_command,
                "diagnostics": diagnostics, "replay": replay,
                "tokens_prompt": result["tokens_prompt"],
                "tokens_completion": result["tokens_completion"],
                "model_cost_usd": 0.0, "pricing_basis": "fake",
                "tokens_are_synthetic": True})
            if clock == "measured":
                pool = build_pool(out, condition, [101], billed_windows=True)
                pool.pop("_per_seed")
                pool_path = directory / "latency_pool.json"
                pool_path.write_text(json.dumps(pool, indent=2) + "\n")
    report = {"purpose": "free clock instrument validation, not model evaluation",
              "simulator_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
              "charge_rate_hz": 8, "seed": 101, "cost_usd": 0.0,
              "cases": cases}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--sim-binary", type=Path, required=True)
    args = parser.parse_args(argv)
    report = check(args.out_dir, args.sim_binary)
    print(f"{len(report['cases'])} clock cases passed with exact replay; model cost USD 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
