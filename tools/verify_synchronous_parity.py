#!/usr/bin/env python3
"""Compare native and synchronous heuristic runs on the same seed."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_heuristic(
    config,
    tick_rate,
    seed,
    synchronous,
    action_log,
    max_steps,
    timeout,
    realtime=False,
    normalized_policy=False,
    normalized_start_tick=60,
    normalized_step_ticks=6,
    comms=True,
):
    cmd = [
        sys.executable,
        str(PROJECT_ROOT / "tools" / "baselines" / "heuristic_agent.py"),
        "--config", config,
        "--tick-rate", str(tick_rate),
        "--seed", str(seed),
        "--max-steps", str(max_steps),
        "--action-log", str(action_log),
    ]
    if not realtime:
        cmd.append("--no-realtime")
    if synchronous:
        cmd.append("--synchronous")
    if normalized_policy:
        cmd.extend([
            "--normalized-policy",
            "--normalized-start-tick", str(normalized_start_tick),
            "--normalized-step-ticks", str(normalized_step_ticks),
        ])
    if not comms:
        cmd.append("--no-comms")
    try:
        proc = subprocess.run(
            cmd,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"heuristic run timed out after {timeout}s\nstdout:\n{exc.stdout}\nstderr:\n{exc.stderr}"
        ) from exc
    result = None
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT_JSON: "):
            result = json.loads(line[len("RESULT_JSON: "):])
            break
    if proc.returncode != 0 or result is None:
        raise RuntimeError(f"heuristic run failed\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")
    with open(action_log) as fh:
        actions = [json.loads(line) for line in fh if line.strip()]
    return result, actions


def normalize_actions(actions):
    normalized = []
    for action in actions:
        entry = {
            "agent_id": action.get("agent_id"),
            "action_name": action.get("action_name"),
            "tick": action.get("tick"),
        }
        if "params" in action:
            entry["params"] = action["params"]
        if "state_before" in action:
            entry["state_before"] = action["state_before"]
        if "state_after" in action:
            entry["state_after"] = action["state_after"]
        normalized.append(entry)
    return normalized


def main():
    parser = argparse.ArgumentParser(description="Verify synchronous/manual-step parity against native heuristic")
    parser.add_argument("--config", default="or_standard")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--max-steps", type=int, default=40000)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--normalized-start-tick", type=int, default=60)
    parser.add_argument("--normalized-step-ticks", type=int, default=6)
    args = parser.parse_args()

    with tempfile.TemporaryDirectory(prefix="thaw_sync_parity_") as tmp:
        native_log = Path(tmp) / "native.jsonl"
        sync_log = Path(tmp) / "sync.jsonl"
        native_result, native_actions = run_heuristic(
            args.config,
            60,
            args.seed,
            False,
            native_log,
            args.max_steps,
            args.timeout,
            realtime=True,
            normalized_policy=True,
            normalized_start_tick=args.normalized_start_tick,
            normalized_step_ticks=args.normalized_step_ticks,
        )
        sync_result, sync_actions = run_heuristic(
            args.config,
            60,
            args.seed,
            True,
            sync_log,
            args.max_steps,
            args.timeout,
            realtime=False,
            normalized_policy=True,
            normalized_start_tick=args.normalized_start_tick,
            normalized_step_ticks=args.normalized_step_ticks,
        )

    comparable_keys = ["outcome", "survival_ticks", "mean_throughput", "steps", "total_messages_sent"]
    mismatches = []
    for key in comparable_keys:
        if native_result.get(key) != sync_result.get(key):
            mismatches.append((key, native_result.get(key), sync_result.get(key)))

    normalized_native = normalize_actions(native_actions)
    normalized_sync = normalize_actions(sync_actions)
    if normalized_native != normalized_sync:
        mismatch_at = None
        for idx, (native_action, sync_action) in enumerate(zip(normalized_native, normalized_sync), start=1):
            if native_action != sync_action:
                mismatch_at = {
                    "step": idx,
                    "native": native_action,
                    "sync": sync_action,
                }
                break
        if mismatch_at is None and len(normalized_native) != len(normalized_sync):
            mismatch_at = {
                "step": min(len(normalized_native), len(normalized_sync)) + 1,
                "native": normalized_native[len(normalized_sync)] if len(normalized_native) > len(normalized_sync) else None,
                "sync": normalized_sync[len(normalized_native)] if len(normalized_sync) > len(normalized_native) else None,
            }
        mismatches.append(("action_log", len(normalized_native), len(normalized_sync), mismatch_at))

    if mismatches:
        print(json.dumps({"status": "mismatch", "mismatches": mismatches}, indent=2))
        raise SystemExit(1)

    print(json.dumps({
        "status": "ok",
        "config": args.config,
        "seed": args.seed,
        "max_steps": args.max_steps,
        "normalized_start_tick": args.normalized_start_tick,
        "normalized_step_ticks": args.normalized_step_ticks,
        "outcome": native_result.get("outcome"),
        "survival_ticks": native_result.get("survival_ticks"),
        "mean_throughput": native_result.get("mean_throughput"),
        "steps": native_result.get("steps"),
    }, indent=2))


if __name__ == "__main__":
    main()
