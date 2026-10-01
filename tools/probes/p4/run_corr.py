#!/usr/bin/env python3
"""P4 corruption design probe grid (docs/reboot/p4_design.md, section 3).

Runs tools/probes/p4/heuristic_drop.py (the stock heuristic v1, able to stop
commanding a scientist) with the flags run_level_matrix.py passes to a
scripted cell (synchronous, no realtime, K-gate with jitter CV 0.5, 40000
steps) and appends one JSON row per episode to --out: survival, the realized
gap, each scientist's first tick in each corruption phase (from the
heuristic's 500-tick OBS lines, so to the nearest bucket), and the drop tick.

Cells come from a JSON file: a list of [config, drop, scope, K, seed], where
drop is a P4_DROP value (none, onset, tick:T:A), optionally prefixed "v2/"
to run the heuristic with --lane-assignment (static lanes).

    .venv/bin/python tools/probes/p4/run_corr.py --cells cells.json \\
        --out docs/reboot/p4_probes/rows.jsonl --workers 4 \\
        --sim-binary target/release/thaw-sim

Rows already in --out are skipped, so a rerun resumes. Probe configs are
written by corr_probe_config.py and never committed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OBS_RE = re.compile(r"^OBS\s+tick=\s*(\d+) agent=(\d+) zone=(\S+) .* corrupt=(\S+) ")
DROP_RE = re.compile(r"^P4DROP agent=(\d+) tick=(\d+)")


def key_of(cell) -> tuple:
    config, drop, scope, k, seed = cell
    return (config, drop, scope, int(k), int(seed))


def run_cell(cell, sim_binary: str) -> dict:
    config, drop, scope, k, seed = cell
    cmd = [
        sys.executable, str(ROOT / "tools/probes/p4/heuristic_drop.py"),
        "--config", config, "--synchronous", "--no-realtime",
        "--seed", str(seed),
        "--action-interval-ticks", str(k),
        "--action-interval-jitter-cv", "0.5",
        "--action-interval-scope", scope,
        "--max-steps", "40000",
    ]
    mode = drop
    if drop.startswith("v2/"):
        cmd.append("--lane-assignment")
        mode = drop[3:]
    env = dict(os.environ, THAW_SIM_BINARY=sim_binary, P4_DROP=mode)
    env.pop("THAW_METRICS_PATH", None)
    env.pop("THAW_METRICS_DIR", None)
    proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True,
                          timeout=3600)
    result = None
    phases: dict[str, dict[str, int]] = {}
    zone3_obs: dict[str, int] = {}
    drops: dict[str, int] = {}
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT_JSON: "):
            result = json.loads(line[len("RESULT_JSON: "):])
            continue
        m = OBS_RE.match(line)
        if m:
            tick, agent, zone, phase = int(m[1]), m[2], m[3], m[4]
            phases.setdefault(agent, {}).setdefault(phase, tick)
            if zone == "3":
                zone3_obs[agent] = zone3_obs.get(agent, 0) + 1
            continue
        m = DROP_RE.match(line)
        if m:
            drops.setdefault(m[1], int(m[2]))
    with (ROOT / "episodes" / f"{config}.toml").open("rb") as handle:
        horizon = int(tomllib.load(handle)["max_ticks"])
    row = {"config": config, "drop": drop, "scope": scope, "k": int(k),
           "seed": int(seed), "returncode": proc.returncode}
    if result is None:
        row["error"] = (proc.stderr or proc.stdout)[-800:]
        return row
    surv = result.get("survival_ticks")
    row["outcome"] = result.get("outcome")
    row["survival_ticks"] = surv
    row["survival_fraction"] = (surv / horizon) if surv is not None else None
    row["realized_gap"] = (result.get("gate") or {}).get("realized_mean_gap")
    row["steps"] = result.get("steps")
    row["phase_first_tick"] = phases
    row["zone3_obs_buckets"] = zone3_obs
    row["drop_tick"] = drops
    return row


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cells", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--sim-binary", default=str(ROOT / "target/release/thaw-sim"))
    args = parser.parse_args()
    cells = json.loads(Path(args.cells).read_text())
    out = Path(args.out)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            if "error" not in r:
                done.add((r["config"], r["drop"], r["scope"], r["k"], r["seed"]))
    todo = [c for c in cells if key_of(c) not in done]
    print(f"{len(cells)} cells, {len(todo)} to run", flush=True)
    sim_binary = str(Path(args.sim_binary).resolve())
    with ThreadPoolExecutor(max_workers=args.workers) as pool, out.open("a") as fh:
        futures = {pool.submit(run_cell, c, sim_binary): c for c in todo}
        for fut in as_completed(futures):
            row = fut.result()
            fh.write(json.dumps(row, sort_keys=True) + "\n")
            fh.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
