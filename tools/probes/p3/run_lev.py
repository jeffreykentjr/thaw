#!/usr/bin/env python3
"""P3 design probe: scripted heuristic grid on the leviathan probe configs.

Runs tools/baselines/heuristic_agent.py with the flags of a scripted matrix
cell (synchronous, no realtime, K-gate with jitter CV 0.5, 40000 steps), as
tools/probes/p2/run_grid.py does, and keeps from the action log each
scientist's `repel` dispatch ticks and its gathers by zone. A joint repel
shows as dispatches by `repel_threshold` distinct scientists within one
window.

Cells are a JSON list of [config, controller, scope, K, seed]; controller is
"v1" (stock heuristic) or "v2" (--lane-assignment).

    .venv/bin/python tools/probes/p3/run_lev.py --cells cells.json \
        --out docs/reboot/p3_probes/lev.jsonl --workers 4 \
        --sim-binary target/release/thaw-sim --scratch /tmp/p3_actions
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


def key_of(cell) -> tuple:
    config, controller, scope, k, seed = cell
    return (config, controller, scope, int(k), int(seed))


def run_cell(cell, sim_binary: str, scratch: Path) -> dict:
    config, controller, scope, k, seed = cell
    slug = f"{config}_{controller}_{scope}_k{k}_s{seed}"
    action_log = scratch / f"{slug}.jsonl"
    cmd = [
        sys.executable, str(ROOT / "tools/baselines/heuristic_agent.py"),
        "--config", config, "--synchronous", "--no-realtime",
        "--seed", str(seed),
        "--action-interval-ticks", str(k),
        "--action-interval-jitter-cv", "0.5",
        "--action-interval-scope", scope,
        "--max-steps", "40000",
        "--action-log", str(action_log),
    ]
    if controller == "v2":
        cmd.append("--lane-assignment")
    env = dict(os.environ, THAW_SIM_BINARY=sim_binary)
    proc = subprocess.run(
        cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=3600,
    )
    result = None
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT_JSON: "):
            result = json.loads(line[len("RESULT_JSON: "):])
    with (ROOT / "episodes" / f"{config}.toml").open("rb") as handle:
        horizon = int(tomllib.load(handle)["max_ticks"])
    row = {
        "config": config, "controller": controller, "scope": scope,
        "k": int(k), "seed": int(seed), "returncode": proc.returncode,
    }
    if result is None:
        row["error"] = (proc.stderr or proc.stdout)[-800:]
        return row
    surv = result.get("survival_ticks")
    row["outcome"] = result.get("outcome")
    row["survival_ticks"] = surv
    row["survival_fraction"] = (surv / horizon) if surv is not None else None
    row["realized_gap"] = (result.get("gate") or {}).get("realized_mean_gap")
    repels: dict[str, list] = {}
    actions: Counter = Counter()
    if action_log.exists():
        for raw in action_log.read_text().splitlines():
            rec = json.loads(raw)
            name = rec.get("action") or rec.get("action_name")
            actions[name] += 1
            if name == "repel":
                repels.setdefault(str(rec.get("agent_id")), []).append(rec.get("tick"))
        action_log.unlink()
    row["repel_ticks_by_agent"] = repels
    row["repel_dispatches"] = sum(len(v) for v in repels.values())
    row["actions"] = dict(actions)
    return row


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cells", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--sim-binary", default=str(ROOT / "target/release/thaw-sim"))
    parser.add_argument("--scratch", required=True)
    args = parser.parse_args()
    cells = json.loads(Path(args.cells).read_text())
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    scratch = Path(args.scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            if "error" not in r:
                done.add(key_of((r["config"], r["controller"], r["scope"], r["k"], r["seed"])))
    todo = [c for c in cells if key_of(c) not in done]
    print(f"{len(cells)} cells, {len(todo)} to run", flush=True)
    sim_binary = str(Path(args.sim_binary).resolve())
    with ThreadPoolExecutor(max_workers=args.workers) as pool, out.open("a") as fh:
        futures = {pool.submit(run_cell, c, sim_binary, scratch): c for c in todo}
        for fut in as_completed(futures):
            row = fut.result()
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            print(
                row["config"], row["controller"], row["scope"], row["k"], row["seed"],
                row.get("survival_fraction"), row.get("repel_dispatches"),
                row.get("error", "")[:200], flush=True,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
