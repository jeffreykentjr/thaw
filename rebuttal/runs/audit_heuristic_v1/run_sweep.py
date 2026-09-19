#!/usr/bin/env python3
"""Heuristic controller-variant sweep on level1_1x (stream B audit).

Runs tools/baselines/heuristic_agent.py directly (no campaign runner) for
four controller variants x K in {1, 8, 24, 32, 48} x seeds 1..10, at most
--workers episodes at a time, and appends one JSONL row per episode to
summary.jsonl in this directory. Per-episode stdout goes to logs/ (which is
gitignored; the summary rows, manifest and README are the committed record).

Variants (all with --synchronous --no-realtime, jitter cv 0.5, global scope):
  v1            heuristic_agent.py defaults (ratio priority)
  v1_commit     v1 + --commit-window
  v2_lane       --lane-assignment (heuristic-v2)
  v1_runway     --priority runway

Re-running skips episodes whose (variant, K, seed) row is already present,
so an interrupted sweep can be resumed with the same command line.
"""

from __future__ import annotations

import argparse
import hashlib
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
SEEDS = list(range(1, 11))
KS = [1, 8, 24, 32, 48]
JITTER_CV = 0.5
SCOPE = "global"
MAX_STEPS = 40000

VARIANTS = {
    "v1": [],
    "v1_commit": ["--commit-window"],
    "v2_lane": ["--lane-assignment"],
    "v1_runway": ["--priority", "runway"],
}


def build_command(variant: str, k: int, seed: int) -> list[str]:
    return [
        str(PYTHON), str(AGENT),
        "--config", CONFIG,
        "--synchronous", "--no-realtime",
        "--seed", str(seed),
        "--action-interval-ticks", str(k),
        "--action-interval-jitter-cv", str(JITTER_CV),
        "--action-interval-scope", SCOPE,
        "--max-steps", str(MAX_STEPS),
        *VARIANTS[variant],
    ]


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "unknown"


def run_one(variant: str, k: int, seed: int, log_dir: Path) -> dict:
    cmd = build_command(variant, k, seed)
    log_path = log_dir / f"{variant}_k{k}_s{seed}.log"
    t0 = time.monotonic()
    with open(log_path, "w") as fh:
        proc = subprocess.run(
            cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, text=True,
        )
    wall = time.monotonic() - t0
    text = log_path.read_text(errors="replace")
    matches = RESULT_RE.findall(text)
    row = {
        "variant": variant,
        "interval_k": k,
        "seed": seed,
        "config": CONFIG,
        "max_ticks": MAX_TICKS,
        "wall_seconds": round(wall, 2),
        "exit_code": proc.returncode,
        "log": str(log_path.relative_to(HERE)),
    }
    if len(matches) != 1 or proc.returncode != 0:
        row.update({
            "outcome": "error",
            "win": False,
            "survival_ticks": None,
            "survival_fraction": None,
            "realized_mean_gap": None,
            "realized_cv": None,
            "realized_dispatch_count": None,
            "missed_boundary_redraws": None,
            "steps": None,
            "error": f"exit={proc.returncode} result_lines={len(matches)}",
        })
        return row
    res = json.loads(matches[0])
    gate = res.get("gate") or {}
    surv = res.get("survival_ticks")
    row.update({
        "outcome": res.get("outcome"),
        "win": bool(res.get("win")),
        "survival_ticks": surv,
        "survival_fraction": (surv / MAX_TICKS) if surv is not None else None,
        "realized_mean_gap": gate.get("realized_mean_gap"),
        "realized_cv": gate.get("realized_cv"),
        "realized_dispatch_count": gate.get("realized_dispatch_count"),
        "missed_boundary_redraws": gate.get("missed_boundary_redraws"),
        "steps": res.get("steps"),
        "total_reward": res.get("total_reward"),
        "mean_throughput": res.get("mean_throughput"),
        "total_energy_spent": res.get("total_energy_spent"),
        "agent_variant": res.get("variant"),
    })
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--variants", default=",".join(VARIANTS))
    ap.add_argument("--ks", default=",".join(str(k) for k in KS))
    ap.add_argument("--seeds", default=",".join(str(s) for s in SEEDS))
    args = ap.parse_args()

    binary = os.environ.get("THAW_SIM_BINARY")
    if not binary or not Path(binary).is_file():
        print("set THAW_SIM_BINARY to the simulator binary", file=sys.stderr)
        return 2

    variants = [v for v in args.variants.split(",") if v]
    ks = [int(k) for k in args.ks.split(",") if k]
    seeds = [int(s) for s in args.seeds.split(",") if s]
    for v in variants:
        if v not in VARIANTS:
            print(f"unknown variant {v!r}", file=sys.stderr)
            return 2

    log_dir = HERE / "logs"
    log_dir.mkdir(exist_ok=True)
    summary = HERE / "summary.jsonl"
    done = set()
    if summary.exists():
        for line in summary.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("outcome") != "error":
                done.add((r["variant"], r["interval_k"], r["seed"]))

    jobs = [
        (v, k, s)
        for v in variants for k in ks for s in seeds
        if (v, k, s) not in done
    ]
    manifest = {
        "config": CONFIG,
        "max_ticks": MAX_TICKS,
        "variants": {v: build_command(v, 0, 0)[2:] for v in variants},
        "ks": ks,
        "seeds": seeds,
        "jitter_cv": JITTER_CV,
        "scope": SCOPE,
        "max_steps": MAX_STEPS,
        "workers": args.workers,
        "python": sys.version.split()[0],
        "git_head": git_head(),
        "thaw_sim_binary": binary,
        "thaw_sim_sha256": sha256_of(Path(binary)),
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "planned_episodes": len(variants) * len(ks) * len(seeds),
        "already_done": len(done),
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"{len(jobs)} episodes to run, {len(done)} already done", flush=True)

    lock = threading.Lock()
    n_done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(run_one, v, k, s, log_dir): (v, k, s) for v, k, s in jobs
        }
        for fut in as_completed(futures):
            row = fut.result()
            with lock:
                with open(summary, "a") as fh:
                    fh.write(json.dumps(row, sort_keys=True) + "\n")
                n_done += 1
                print(
                    f"[{n_done}/{len(jobs)}] {row['variant']} K={row['interval_k']} "
                    f"seed={row['seed']} {row['outcome']} "
                    f"surv={row['survival_ticks']} gap={row['realized_mean_gap']} "
                    f"wall={row['wall_seconds']}s",
                    flush=True,
                )
    manifest["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
