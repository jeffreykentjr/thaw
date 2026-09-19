#!/usr/bin/env python3
"""Timing-sensitivity probe for the K=1 heuristic outcome on level1_1x.

At K=1 the gate is off and jitter never fires, so every seed yields the
same deterministic trajectory. This probe shifts that trajectory by a few
ticks with --startup-advance-ticks (the agent's first decision is delayed
by N ticks; nothing else changes) and records whether the outcome flips.
If a handful of ticks of offset flips a loss into a win, the K=1 point is
a chaotic property of the greedy policy's trajectory, not a cadence
effect. Rows go to offset_probe.jsonl next to this file; per-episode
stdout goes to logs/ (gitignored).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AGENT = ROOT / "tools" / "baselines" / "heuristic_agent.py"
PYTHON = Path(sys.executable)
RESULT_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)
CONFIG = "level1_1x"
MAX_TICKS = 18000
OFFSETS = [0, 1, 2, 3, 5, 8, 13, 21, 34, 55]
VARIANTS = {
    "v1": [],
    "v1_commit": ["--commit-window"],
    "v1_runway": ["--priority", "runway"],
}


def command(variant: str, offset: int, agent: Path) -> list[str]:
    return [
        str(PYTHON), str(agent),
        "--config", CONFIG,
        "--synchronous", "--no-realtime",
        "--seed", "1",
        "--action-interval-ticks", "1",
        "--action-interval-jitter-cv", "0.5",
        "--action-interval-scope", "global",
        "--max-steps", "40000",
        "--startup-advance-ticks", str(offset),
        *VARIANTS[variant],
    ]


def run_one(variant: str, offset: int, agent: Path, tag: str, log_dir: Path) -> dict:
    cmd = command(variant, offset, agent)
    log_path = log_dir / f"offset_{tag}_{variant}_off{offset}.log"
    t0 = time.monotonic()
    with open(log_path, "w") as fh:
        proc = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, text=True)
    wall = time.monotonic() - t0
    matches = RESULT_RE.findall(log_path.read_text(errors="replace"))
    row = {
        "probe": tag, "variant": variant, "startup_advance_ticks": offset,
        "interval_k": 1, "seed": 1, "config": CONFIG,
        "agent_script": str(agent), "wall_seconds": round(wall, 2),
        "exit_code": proc.returncode, "log": str(log_path.relative_to(HERE)),
    }
    if len(matches) != 1 or proc.returncode != 0:
        row.update({"outcome": "error", "win": False, "survival_ticks": None,
                    "survival_fraction": None, "steps": None})
        return row
    res = json.loads(matches[0])
    surv = res.get("survival_ticks")
    row.update({
        "outcome": res.get("outcome"), "win": bool(res.get("win")),
        "survival_ticks": surv,
        "survival_fraction": (surv / MAX_TICKS) if surv is not None else None,
        "steps": res.get("steps"),
        "agent_variant": res.get("variant"),
    })
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--variants", default="v1,v1_commit")
    ap.add_argument("--offsets", default=",".join(str(o) for o in OFFSETS))
    ap.add_argument("--agent", default=str(AGENT),
                    help="heuristic_agent.py to drive (a scratch copy is allowed)")
    ap.add_argument("--tag", default="main", help="probe label written to each row")
    ap.add_argument("--out", default="offset_probe.jsonl")
    args = ap.parse_args()
    if not os.environ.get("THAW_SIM_BINARY"):
        print("set THAW_SIM_BINARY", file=sys.stderr)
        return 2
    agent = Path(args.agent).resolve()
    variants = [v for v in args.variants.split(",") if v]
    offsets = [int(o) for o in args.offsets.split(",") if o]
    log_dir = HERE / "logs"
    log_dir.mkdir(exist_ok=True)
    out = HERE / args.out
    lock = threading.Lock()
    jobs = [(v, o) for v in variants for o in offsets]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(run_one, v, o, agent, args.tag, log_dir): (v, o) for v, o in jobs}
        for fut in as_completed(futs):
            row = fut.result()
            with lock:
                with open(out, "a") as fh:
                    fh.write(json.dumps(row, sort_keys=True) + "\n")
                print(f"{row['probe']} {row['variant']} off={row['startup_advance_ticks']} "
                      f"{row['outcome']} surv={row['survival_ticks']} wall={row['wall_seconds']}s",
                      flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
