#!/usr/bin/env python3
"""P3 WP2 calibration grids (docs/reboot/p3_design.md sections 6.1, 6.2, 17).

Runs tools/baselines/heuristic_agent.py with the flags run_level_matrix.py
passes to a scripted fauna cell (synchronous, no realtime, K-gate with
jitter CV 0.5, 40000 steps), with the sim's fauna log in a scratch
directory, and appends one JSON row per episode to --out: survival, the
realized gap, and a summary of the fauna log (arrivals, departures, repels,
completions, strikes, energy lost to fauna, ticks exhausted). The fauna log
is deleted after the row is written. No metrics or action log is kept.

Cells come from a JSON file: a list of [config, controller, scope, K, seed].
Controllers:

  v1   stock heuristic (fauna-blind)
  v2   --lane-assignment (fauna-blind; B3a's B)
  W    --fauna-policy avoid              (v1-based)
  R    --fauna-policy rally              (v1-based)
  O    --fauna-policy rally-oracle       (v1-based)
  T    --fauna-policy threat, v2-based
  TO   --fauna-policy threat-oracle, v2-based
  Wm, Rm, Rc, Rs   A1 teams: avoid and rally with private memory, rally
                   with the channel (--fauna-comms on), rally with shared memory
  O:<plan>         the oracle with --oracle-plan <plan>, R or W per leviathan

    .venv/bin/python tools/probes/p3/run_calib.py --cells cells.json \\
        --out docs/reboot/p3_wp2/rows.jsonl --workers 3 \\
        --sim-binary target/release/thaw-sim --scratch <scratch>

Rows already in --out (same config, controller, scope, K, seed) are skipped,
so a rerun resumes. Candidate ladder configs are written with
tools/levels/p3_fauna_configs.py candidate and never committed.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tomllib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

CONTROLLER_FLAGS = {
    "v1": [],
    "v2": ["--lane-assignment"],
    "W": ["--fauna-policy", "avoid"],
    "R": ["--fauna-policy", "rally"],
    "O": ["--fauna-policy", "rally-oracle"],
    "T": ["--lane-assignment", "--fauna-policy", "threat"],
    "TO": ["--lane-assignment", "--fauna-policy", "threat-oracle"],
    # A1 teams (section 6.3), v1-based with P1's fog memory
    "Wm": ["--fog-memory", "private", "--fauna-policy", "avoid"],
    "Rm": ["--fog-memory", "private", "--fauna-policy", "rally"],
    "Rc": ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on"],
    "Rs": ["--fog-memory", "shared", "--fauna-policy", "rally"],
    # A1 on the stalker member (fallback), v2-based as B3a: blind with
    # memory, threat with memory, threat with the channel, threat shared
    "Bm": ["--lane-assignment", "--fog-memory", "private"],
    "Tm": ["--lane-assignment", "--fog-memory", "private", "--fauna-policy", "threat"],
    "Tc": ["--lane-assignment", "--fog-memory", "channel", "--fauna-policy", "threat",
           "--fauna-comms", "on"],
    "Ts": ["--lane-assignment", "--fog-memory", "shared", "--fauna-policy", "threat"],
}


def controller_flags(controller: str) -> list[str]:
    """The flags of a controller; O:<plan> is the oracle with a per-leviathan
    plan (R rallies, W waits), for example O:RW."""
    if controller.startswith("O:"):
        return [*CONTROLLER_FLAGS["O"], "--oracle-plan", controller[2:]]
    return list(CONTROLLER_FLAGS[controller])


def key_of(cell) -> tuple:
    config, controller, scope, k, seed = cell
    return (config, controller, scope, int(k), int(seed))


def summarize_fauna_log(path: Path, horizon: int) -> dict:
    rows = []
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    events = Counter(r.get("event") for r in rows)
    spawns = [r for r in rows if r.get("event") == "spawn"]
    lev_spawns = [r for r in spawns if r.get("fauna_type") == "leviathan"]
    repelled = [r for r in rows if r.get("event") == "leviathan_repelled"]
    departed = [r for r in rows if r.get("event") == "leviathan_departed"]
    ends = {r.get("fauna_id"): int(r["tick"]) for r in repelled + departed}
    blocked = 0
    for r in lev_spawns:
        end = ends.get(r.get("fauna_id"), horizon)
        blocked += max(0, min(end, horizon) - int(r["tick"]))
    strikes = [r for r in rows if r.get("event") == "fauna_struck"]
    exhausted_ticks = 0
    open_at: dict = {}
    for r in rows:
        if r.get("event") == "exhausted":
            open_at[r.get("agent")] = int(r["tick"])
        elif r.get("event") == "recovered" and r.get("agent") in open_at:
            exhausted_ticks += int(r["tick"]) - open_at.pop(r.get("agent"))
    for start in open_at.values():
        exhausted_ticks += max(0, horizon - start)
    return {
        "leviathan_arrivals": [int(r["tick"]) for r in lev_spawns],
        "repelled_ticks": [int(r["tick"]) for r in repelled],
        "departed_ticks": [int(r["tick"]) for r in departed],
        "blocked_ticks": blocked,
        "repel_completions": events.get("repel_complete", 0),
        "repel_counted": sum(1 for r in rows if r.get("event") == "repel_complete" and r.get("counted")),
        "strikes": len(strikes),
        "energy_lost_to_strikes": round(sum(float(r.get("energy_lost") or 0.0) for r in strikes), 3),
        "hunts": events.get("hunt", 0),
        "disengaged": events.get("disengaged", 0),
        "exhaustions": events.get("exhausted", 0),
        "ticks_exhausted": exhausted_ticks,
    }


def run_cell(cell, sim_binary: str, scratch: Path) -> dict:
    config, controller, scope, k, seed = cell
    slug = f"{config}_{controller}_{scope}_k{k}_s{seed}"
    fauna_log = scratch / f"{slug}.fauna.jsonl"
    fauna_log.unlink(missing_ok=True)
    cmd = [
        sys.executable, str(ROOT / "tools/baselines/heuristic_agent.py"),
        "--config", config, "--synchronous", "--no-realtime",
        "--seed", str(seed),
        "--action-interval-ticks", str(k),
        "--action-interval-jitter-cv", "0.5",
        "--action-interval-scope", scope,
        "--max-steps", "40000",
        *controller_flags(controller),
    ]
    env = dict(os.environ, THAW_SIM_BINARY=sim_binary,
               THAW_SIM_EXTRA_ARGS=f"--fauna-log {fauna_log}")
    # No metrics log: the row needs only the result and the fauna log.
    env.pop("THAW_METRICS_PATH", None)
    env.pop("THAW_METRICS_DIR", None)
    proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True,
                          timeout=3600)
    result = None
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT_JSON: "):
            result = json.loads(line[len("RESULT_JSON: "):])
    with (ROOT / "episodes" / f"{config}.toml").open("rb") as handle:
        horizon = int(tomllib.load(handle)["max_ticks"])
    row = {"config": config, "controller": controller, "scope": scope,
           "k": int(k), "seed": int(seed), "returncode": proc.returncode}
    if result is None:
        row["error"] = (proc.stderr or proc.stdout)[-800:]
        return row
    surv = result.get("survival_ticks")
    row["outcome"] = result.get("outcome")
    row["survival_ticks"] = surv
    row["survival_fraction"] = (surv / horizon) if surv is not None else None
    row["realized_gap"] = (result.get("gate") or {}).get("realized_mean_gap")
    row["steps"] = result.get("steps")
    row["fauna"] = summarize_fauna_log(fauna_log, surv if surv is not None else horizon)
    policy = result.get("fauna")
    if policy:
        row["policy"] = {k: v for k, v in policy.items() if k != "schedule"}
    fauna_log.unlink(missing_ok=True)
    return row


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cells", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--sim-binary", default=str(ROOT / "target/release/thaw-sim"))
    parser.add_argument("--scratch", required=True)
    args = parser.parse_args()
    cells = json.loads(Path(args.cells).read_text())
    out = Path(args.out)
    scratch = Path(args.scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            if "error" not in r:
                done.add((r["config"], r["controller"], r["scope"], r["k"], r["seed"]))
    todo = [c for c in cells if key_of(c) not in done]
    print(f"{len(cells)} cells, {len(todo)} to run", flush=True)
    sim_binary = str(Path(args.sim_binary).resolve())
    with ThreadPoolExecutor(max_workers=args.workers) as pool, out.open("a") as fh:
        futures = {pool.submit(run_cell, c, sim_binary, scratch): c for c in todo}
        for fut in as_completed(futures):
            row = fut.result()
            fh.write(json.dumps(row, sort_keys=True) + "\n")
            fh.flush()
            print(row["config"], row["controller"], row["scope"], row["k"], row["seed"],
                  row.get("survival_fraction"), row.get("error", "")[:200], flush=True)
    print("ALL_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
