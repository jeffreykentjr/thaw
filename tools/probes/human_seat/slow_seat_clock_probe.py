"""Probe 2 of docs/reboot/human_seat_design.md: does a slow seat change the
tick accounting on the runner's clocks?

A human is a seat whose decisions take seconds of wall time. The per-agent
runner's clocks claim that on the paused and assigned-latency clocks wall
time does not reach the tick accounting, and that on the own-latency
(replay) clock it does, at the replay rate. This probe checks the claim with
the zero-cost fake provider: the same per-agent heuristic-mem team on
fog_r60_1x, seed 1, 40 decisions per scientist, with every decision made
slow by --fake-latency-ms (a stand-in for a person thinking), on each clock.

For each arm it records the decision trace as (scientist, tick_before,
tool, arguments) rows and the survival tick, and compares the fast and slow
runs of each clock.

Run from the repository root (no paid calls):
  THAW_SIM_BINARY=target/debug/thaw-sim \
      .venv/bin/python tools/probes/human_seat/slow_seat_clock_probe.py OUT_DIR
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time

BASE = [
    "tools/baselines/llm_agent.py", "--provider", "fake",
    "--fake-policy", "heuristic-mem", "--architecture", "per-agent",
    "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
    "--config", "fog_r60_1x", "--seed", "1", "--max-steps", "40",
]

ARMS = [
    ("paused_fast", [], 0),
    ("paused_slow", [], 400),
    ("assigned16_fast", ["--assigned-latency-ticks", "16"], 0),
    ("assigned16_slow", ["--assigned-latency-ticks", "16"], 400),
    ("replay20_fast", ["--latency-replay-rate", "20"], 0),
    ("replay20_slow", ["--latency-replay-rate", "20"], 400),
]


def trace_rows(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            row = json.loads(line)
            if "action_name" not in row or row.get("agent_id") is None:
                continue
            rows.append((
                int(row["agent_id"]), row.get("tick_before"),
                row["action_name"], row.get("tool_args_json"),
            ))
    return rows


def result_json(text):
    for line in text.splitlines():
        if line.startswith("RESULT_JSON: "):
            return json.loads(line[len("RESULT_JSON: "):])
    return {}


def main():
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    python = sys.executable
    summary = {}
    for name, extra, latency_ms in ARMS:
        log = os.path.join(out_dir, f"{name}.jsonl")
        cmd = [python, *BASE, *extra, "--fake-latency-ms", str(latency_ms),
               "--step-log", log]
        start = time.monotonic()
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
        wall = time.monotonic() - start
        res = result_json(proc.stdout)
        rows = trace_rows(log)
        digest = hashlib.sha256(json.dumps(rows).encode()).hexdigest()[:16]
        summary[name] = {
            "latency_ms": latency_ms,
            "wall_s": round(wall, 1),
            "rows": len(rows),
            "trace_sha": digest,
            "survival_ticks": res.get("survival_ticks"),
            "outcome": res.get("outcome"),
            "clock_mode": res.get("clock_mode"),
            "charged_ticks": {
                k: v.get("latency_charged_ticks")
                for k, v in (res.get("per_agent") or {}).items()
            },
            "last_tick_before": max((r[1] or 0) for r in rows) if rows else None,
        }
        print(f"{name:16s} lat={latency_ms:4d}ms wall={wall:6.1f}s "
              f"rows={len(rows):3d} trace={digest} "
              f"last_tick={summary[name]['last_tick_before']} "
              f"charged={summary[name]['charged_ticks']} "
              f"clock={res.get('clock_mode')}", flush=True)
        if proc.returncode != 0:
            print(proc.stderr[-2000:])
    print()
    for clock in ("paused", "assigned16", "replay20"):
        fast, slow = summary[f"{clock}_fast"], summary[f"{clock}_slow"]
        same = fast["trace_sha"] == slow["trace_sha"]
        print(f"{clock:10s}: slow seat trace {'IDENTICAL to' if same else 'DIFFERS from'} "
              f"fast seat trace")
    with open(os.path.join(out_dir, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)


if __name__ == "__main__":
    main()
