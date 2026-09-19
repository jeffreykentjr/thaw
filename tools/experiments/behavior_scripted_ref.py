#!/usr/bin/env python3
"""Scripted reference cells for the behavior analysis (fixed cadence by default).

The campaign runner (run_level_matrix.py) freezes the scripted jitter at
JITTER_CV = 0.5 with no override, so the matched-cadence reference curve of
docs/experiments/experimental_program.md section 4c (heuristic gated to an
exact tick gap K, cv=0) cannot be produced by it. This driver reuses the
runner's command shape, output layout and summary-row schema, and by default
only changes the jitter to 0 so every dispatch gap is exactly K.

Flags override the module defaults without changing them: --jitter-cv sets
the gap jitter (default 0.0), --k-grid replaces the per-level requested-gap
grid of both heuristic variants (reactive baseline "heuristic" and patient
baseline "heuristic_cw"), --dp-k-grid replaces the dp_replay grid (K=1 keeps
the gate divergence policy, K>1 replays the planned schedule at that
requested gap in report mode and records the true survival), --controllers
selects a subset, --seeds takes a comma list or ranges (1-10). Without
these flags the plan is exactly CELL_PLAN at JITTER_CV with SEEDS.

Layout (identical to the runner):
  <out>/<condition_id>/{logs,traces,metrics}/<condition_id>_s<seed>_a1.{log,bin}
  <out>/summary.jsonl          one build_summary_row per episode
  <out>/episode_hashes.jsonl   per-episode content hashes with the wall-clock
                               fields removed (seed-invariance check)
  <out>/manifest.json          provenance

Usage:
  .venv/bin/python tools/experiments/behavior_scripted_ref.py \
      --out-dir rebuttal/runs/behavior_heuristic_ref_v1 \
      --sim-binary rebuttal/runs/behavior_heuristic_ref_v1/bin/thaw-sim-local \
      --levels LATSTRESS --workers 6
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import platform
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tools.experiments.run_level_matrix as rlm  # noqa: E402
from tools.experiments.episode_metrics import summarize_episode  # noqa: E402
from tools.decode_metrics import read_records  # noqa: E402

DEFAULT_BATCH_ID = "behavior-heuristic-ref-v1"
JITTER_CV = 0.0
SEEDS = (1, 2, 3)
# Plan order: the reactive baseline, the planned schedule, the patient baseline.
CONTROLLERS = ("heuristic", "dp_replay", "heuristic_cw")

# level label -> (config, family, heuristic K grid, dp_replay K grid,
#                 commit-window heuristic K grid)
# heuristic    = the campaign runner's default flags (v1: ratio priority,
#                reactive re-dispatch), the controller behind the section 4c
#                LATSTRESS curve.
# heuristic_cw = the same controller with --commit-window, the "best variant"
#                behind the capability-matrix K=1 = 1.00 rows on the env and
#                economy conditions (the reactive v1 loses K=1 there).
CELL_PLAN = {
    "LATSTRESS": ("latstress_1x", "latency", (1, 4, 7, 8, 13, 22, 24, 32), (1,), ()),
    "LATSHORT": ("latshort_1x", "latency", (1, 4, 6, 8, 12, 16), (1,), ()),
    "THAW": ("thaw_econ133_1x", "env", (1, 8, 16, 32), (1,), (1, 8, 16, 32)),
    "FLOODR3": ("flood_r3bypass_1x", "env", (1, 8, 16, 32), (), (1, 8, 16, 32)),
    "E133B50": ("econ_m133_b50_1x", "econ", (1, 8, 16, 32, 64), (1,), (1, 8, 16, 32, 64)),
    "E160S130B50": ("econ_m160_s130_b50_1x", "econ", (1, 8, 16, 32, 64), (1,), (1, 8, 16, 32, 64)),
    "L0": ("level0_1x", "1x", (1, 8, 24, 96), (), ()),
}

# Fields of the metrics log that carry wall-clock timing rather than sim state.
WALL_FIELDS = ("wall_time_ms", "decision_latency_us")


def parse_int_grid(spec) -> tuple[int, ...] | None:
    """Comma list of positive ints, order kept, duplicates dropped; None
    when the flag is absent or empty."""
    if spec is None:
        return None
    grid: list[int] = []
    for token in str(spec).split(","):
        token = token.strip()
        if not token:
            continue
        value = int(token)
        if value < 1:
            raise ValueError(f"requested gap must be >= 1, got {value}")
        if value not in grid:
            grid.append(value)
    return tuple(grid) or None


def level_grids(level: str, k_grid=None, dp_k_grid=None) -> dict[str, tuple[int, ...]]:
    """Requested-gap grid per controller for one level.

    Defaults come from CELL_PLAN. k_grid replaces the grid of both heuristic
    variants; dp_k_grid replaces the dp_replay grid on levels whose planned
    schedule exists (a level without a schedule keeps an empty dp grid).
    """
    config, _family, heur_ks, dp_ks, cw_ks = CELL_PLAN[level]
    grids = {
        "heuristic": tuple(heur_ks),
        "dp_replay": tuple(dp_ks),
        "heuristic_cw": tuple(cw_ks),
    }
    if k_grid:
        grids["heuristic"] = tuple(k_grid)
        grids["heuristic_cw"] = tuple(k_grid)
    if dp_k_grid:
        grids["dp_replay"] = (
            tuple(dp_k_grid) if rlm.schedule_path(config).is_file() else ()
        )
    return grids


def plan_cells(batch_id: str, levels, *, controllers=CONTROLLERS,
               k_grid=None, dp_k_grid=None, jitter_cv: float = JITTER_CV) -> list[dict]:
    cells = []
    for level in levels:
        config, family, _heur_ks, _dp_ks, _cw_ks = CELL_PLAN[level]
        max_ticks = rlm.read_config_meta(config)["max_ticks"]
        grids = level_grids(level, k_grid=k_grid, dp_k_grid=dp_k_grid)
        for controller in CONTROLLERS:
            if controller not in controllers:
                continue
            for k in grids[controller]:
                cells.append(
                    {
                        "batch_id": batch_id,
                        "condition_id": f"{controller}_{level}_k{k}",
                        "controller": controller,
                        "stratum": "scripted",
                        "level": level,
                        "family": family,
                        "config": config,
                        "max_ticks": max_ticks,
                        "cadence_arm": f"k{k}",
                        "cadence_nominal": {
                            "interval_k": int(k),
                            "jitter_cv": float(jitter_cv),
                        },
                        "interval_k": int(k),
                        "jitter_cv": float(jitter_cv),
                        "gate_scope": "global",
                    }
                )
    return cells


def build_command(cell: dict, seed: int) -> list[str]:
    """The runner's scripted command with the cell's jitter (default 0)."""
    jitter_cv = float(cell.get("jitter_cv", JITTER_CV))
    if cell["controller"] in ("heuristic", "heuristic_cw"):
        command = [
            str(rlm.PYTHON), str(rlm.HEURISTIC_AGENT),
            "--config", cell["config"],
            "--synchronous", "--no-realtime",
            "--seed", str(seed),
            "--action-interval-ticks", str(cell["interval_k"]),
            "--action-interval-jitter-cv", str(jitter_cv),
            "--action-interval-scope", cell["gate_scope"],
            "--max-steps", str(rlm.SCRIPTED_MAX_STEPS),
        ]
        if cell["controller"] == "heuristic_cw":
            command.append("--commit-window")
        return command
    if cell["controller"] == "dp_replay":
        # K=1 is the certification witness and keeps the hard gate; K>1
        # replays the planned schedule at that requested gap and keeps the
        # sim's true outcome, with the divergence counters as covariates.
        return [
            str(rlm.PYTHON), str(rlm.DP_REPLAY_AGENT),
            "--config", cell["config"],
            "--synchronous", "--no-realtime",
            "--seed", str(seed),
            "--schedule", str(rlm.schedule_path(cell["config"])),
            "--overrun-tolerance-ticks",
            str(rlm.overrun_tolerance_ticks(cell["config"])),
            "--action-interval-ticks", str(cell["interval_k"]),
            "--action-interval-jitter-cv", str(jitter_cv),
            "--max-steps", str(rlm.SCRIPTED_MAX_STEPS),
            "--divergence-policy",
            "gate" if cell["interval_k"] <= 1 else "report",
        ]
    raise ValueError(cell["controller"])


def metrics_hash_nowall(path: Path, up_to_tick=None) -> tuple[str | None, int, int]:
    """sha256 of the decoded metrics records with the wall-clock fields
    removed, plus (records hashed, records in the file).

    The sim keeps writing a tick record for 0 to 3 ticks after the terminal
    tick while the agent disconnects, so two runs of one deterministic episode
    can differ in that trailing count. Passing up_to_tick (the terminal
    survival tick) hashes the sim-state part only. None when unreadable."""
    if not path.is_file():
        return None, 0, 0
    records = []
    total = 0
    for record in read_records(str(path)):
        if not isinstance(record, dict) or not isinstance(record.get("tick"), int):
            continue
        total += 1
        if up_to_tick is not None and record["tick"] > up_to_tick:
            continue
        clean = {k: v for k, v in record.items() if k not in WALL_FIELDS}
        records.append(clean)
    digest = hashlib.sha256()
    for record in records:
        digest.update(json.dumps(record, sort_keys=True).encode())
        digest.update(b"\n")
    return digest.hexdigest(), len(records), total


def result_hash(result) -> str | None:
    """sha256 of the RESULT_JSON with the timing-derived fields removed."""
    if not isinstance(result, dict):
        return None
    drop_prefixes = ("decision_latency", "action_staleness")
    clean = {
        k: v for k, v in result.items()
        if not k.startswith(drop_prefixes) and k != "seed"
    }
    gate = clean.get("gate")
    if isinstance(gate, dict):
        clean["gate"] = {k: v for k, v in gate.items() if k != "jitter_seed"}
    return hashlib.sha256(json.dumps(clean, sort_keys=True).encode()).hexdigest()


def rehash(out_dir: Path, cells: list[dict], seeds) -> int:
    """Rebuild episode_hashes.jsonl from the archived logs and metrics."""
    hashes_path = out_dir / "episode_hashes.jsonl"
    lines = []
    for cell in cells:
        for seed in seeds:
          for attempt in (1, 2, 3):
            paths = rlm.output_paths(out_dir / cell["condition_id"], cell, seed, attempt)
            if not paths["log"].is_file():
                continue
            result, _ = rlm.parse_result(paths["log"].read_text())
            survival = rlm.survival_ticks_of(result)
            bin_hash, n_hashed, n_total = metrics_hash_nowall(
                paths["metrics"], up_to_tick=survival
            )
            episode = summarize_episode(None, paths["metrics"])
            lines.append(
                {
                    "run_id": rlm.run_id_for(cell, seed),
                    "condition_id": cell["condition_id"],
                    "seed": seed,
                    "attempt": attempt,
                    "metrics_sha256_nowall": bin_hash,
                    "metrics_records_hashed": n_hashed,
                    "metrics_records_total": n_total,
                    "result_sha256": result_hash(result),
                    "survival_ticks": survival,
                    "deposits_total": episode.get("deposits_total"),
                    "command": build_command(cell, seed),
                }
            )
    with hashes_path.open("w") as handle:
        for line in lines:
            handle.write(json.dumps(line, sort_keys=True) + "\n")
    print(f"rehashed {len(lines)} episodes -> {hashes_path}")
    return 0


def existing_rows(summary_path: Path) -> set[tuple[str, int]]:
    done = set()
    if not summary_path.is_file():
        return done
    with summary_path.open() as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if row.get("outcome") in rlm.INFRA_EXCLUDED_OUTCOMES:
                continue
            done.add((row["condition_id"], int(row["seed"])))
    return done


def run_episode(cell: dict, seed: int, out_dir: Path, simulator: Path,
                timeout: float, attempt: int = 1) -> tuple[dict, dict]:
    condition_dir = out_dir / cell["condition_id"]
    paths = rlm.output_paths(condition_dir, cell, seed, attempt)
    for child in ("logs", "traces", "metrics"):
        (condition_dir / child).mkdir(parents=True, exist_ok=True)
    cmd = build_command(cell, seed)
    run_id = rlm.run_id_for(cell, seed)
    output, returncode, timed_out, wall_seconds = rlm.run_controller(
        cmd, simulator, run_id, timeout, metrics_path=paths["metrics"],
    )
    paths["log"].write_text(output)
    result, parse_error = rlm.parse_result(output)
    episode = summarize_episode(None, paths["metrics"])
    row = rlm.build_summary_row(
        cell=cell, seed=seed, attempt=attempt, result=result,
        parse_error=parse_error, returncode=returncode, timed_out=timed_out,
        interrupted=False, wall_seconds=wall_seconds,
        tokens_prompt=0, tokens_completion=0, served_model=None,
        episode=episode,
    )
    bin_hash, n_hashed, n_total = metrics_hash_nowall(
        paths["metrics"], up_to_tick=row["survival_ticks"]
    )
    hashes = {
        "run_id": run_id,
        "condition_id": cell["condition_id"],
        "seed": seed,
        "attempt": attempt,
        "metrics_sha256_nowall": bin_hash,
        "metrics_records_hashed": n_hashed,
        "metrics_records_total": n_total,
        "result_sha256": result_hash(result),
        "survival_ticks": row["survival_ticks"],
        "deposits_total": row["deposits_total"],
        "command": cmd,
    }
    return row, hashes


def git_head() -> dict:
    def out(*args):
        return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    return {
        "commit": out("rev-parse", "HEAD"),
        "branch": out("rev-parse", "--abbrev-ref", "HEAD"),
        "sim_source_commit": out(
            "log", "-1", "--format=%H", "HEAD", "--",
            "thaw-sim", "thaw-protocol", "Cargo.toml", "Cargo.lock",
        ),
        "status_porcelain": out("status", "--porcelain"),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--batch-id", default=DEFAULT_BATCH_ID)
    parser.add_argument("--levels", default=",".join(CELL_PLAN),
                        help="Comma list of level labels (default all).")
    parser.add_argument("--seeds", default=",".join(str(s) for s in SEEDS),
                        help="Comma list of seeds; ranges allowed (1-10).")
    parser.add_argument("--controllers", default=",".join(CONTROLLERS),
                        help="Comma subset of heuristic,heuristic_cw,dp_replay "
                        "(default all three, as CELL_PLAN lists them).")
    parser.add_argument("--jitter-cv", type=float, default=JITTER_CV,
                        help="Gap jitter CV for every controller (default 0.0, "
                        "every gap exactly K).")
    parser.add_argument("--k-grid", default=None,
                        help="Comma list of requested gaps for heuristic and "
                        "heuristic_cw on every selected level (default: the "
                        "per-level CELL_PLAN grids).")
    parser.add_argument("--dp-k-grid", default=None,
                        help="Comma list of requested gaps for dp_replay on "
                        "every selected level with a planned schedule; K=1 "
                        "keeps the gate policy, K>1 runs in report mode "
                        "(default: the per-level CELL_PLAN grids).")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout-seconds", type=float,
                        default=rlm.DEFAULT_SCRIPTED_TIMEOUT_SECONDS)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--rehash-only", action="store_true",
                        help="Rebuild episode_hashes.jsonl from the archived "
                        "logs and metrics; run nothing.")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    levels = [x.strip() for x in args.levels.split(",") if x.strip()]
    unknown = [x for x in levels if x not in CELL_PLAN]
    if unknown:
        parser.error(f"unknown levels {unknown}; known {list(CELL_PLAN)}")
    controllers = [x.strip() for x in args.controllers.split(",") if x.strip()]
    unknown = [x for x in controllers if x not in CONTROLLERS]
    if unknown:
        parser.error(f"unknown controllers {unknown}; known {list(CONTROLLERS)}")
    if not controllers:
        parser.error("--controllers selects nothing")
    seeds = rlm.parse_seed_spec(args.seeds)
    if not seeds:
        parser.error("--seeds selects nothing")
    if args.jitter_cv < 0:
        parser.error(f"--jitter-cv must be >= 0, got {args.jitter_cv}")
    try:
        k_grid = parse_int_grid(args.k_grid)
        dp_k_grid = parse_int_grid(args.dp_k_grid)
    except ValueError as exc:
        parser.error(str(exc))
    simulator = args.sim_binary.resolve()
    if not simulator.is_file() or not os.access(simulator, os.X_OK):
        parser.error(f"simulator not executable: {simulator}")
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / "summary.jsonl"
    hashes_path = out_dir / "episode_hashes.jsonl"

    cells = plan_cells(
        args.batch_id, levels, controllers=controllers,
        k_grid=k_grid, dp_k_grid=dp_k_grid, jitter_cv=args.jitter_cv,
    )
    if dp_k_grid and "dp_replay" in controllers:
        for level in levels:
            if not level_grids(level, k_grid, dp_k_grid)["dp_replay"]:
                print(f"note: {level} ({CELL_PLAN[level][0]}) has no planned "
                      "schedule; dp_replay skipped")
    if args.rehash_only:
        return rehash(out_dir, cells, seeds)
    done = existing_rows(summary_path)
    plan = [
        (cell, seed) for cell in cells for seed in seeds
        if (cell["condition_id"], seed) not in done
    ]
    print(f"cells={len(cells)} episodes planned={len(plan)} "
          f"(already done {len(done)}) workers={args.workers}")
    for cell, seed in plan:
        print(f"  {cell['condition_id']:32s} seed={seed} :: "
              + " ".join(build_command(cell, seed)[2:]))
    if args.dry_run:
        return 0

    manifest_path = out_dir / "manifest.json"
    manifest = {}
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text())
    manifest.update(
        {
            "batch_id": args.batch_id,
            "driver": "tools/experiments/behavior_scripted_ref.py",
            "created_utc": manifest.get("created_utc", rlm.utc_now()),
            "started_utc": rlm.utc_now(),
            "jitter_cv": float(args.jitter_cv),
            "controllers": controllers,
            "k_grid": list(k_grid) if k_grid else None,
            "dp_k_grid": list(dp_k_grid) if dp_k_grid else None,
            "gate_scope": "global",
            "scripted_max_steps": rlm.SCRIPTED_MAX_STEPS,
            "simulator_path": str(simulator),
            "simulator_sha256": rlm.sha256_file(simulator),
            "platform": {
                "system": platform.system(),
                "release": platform.release(),
                "machine": platform.machine(),
                "python": sys.version.split()[0],
            },
            "git": git_head(),
            "seeds": seeds,
            "workers": args.workers,
            "levels": manifest.get("levels", {}),
        }
    )
    for level in levels:
        config, family, _heur_ks, _dp_ks, _cw_ks = CELL_PLAN[level]
        grids = level_grids(level, k_grid=k_grid, dp_k_grid=dp_k_grid)
        planned = {
            controller: list(grids[controller]) if controller in controllers else []
            for controller in CONTROLLERS
        }
        manifest["levels"][level] = {
            "config": config,
            "family": family,
            "max_ticks": rlm.read_config_meta(config)["max_ticks"],
            "heuristic_k": planned["heuristic"],
            "dp_replay_k": planned["dp_replay"],
            "heuristic_cw_k": planned["heuristic_cw"],
            "schedule": str(rlm.schedule_path(config).relative_to(ROOT))
            if planned["dp_replay"] else None,
        }
    manifest["conditions"] = sorted(
        set(manifest.get("conditions", [])) | {c["condition_id"] for c in cells}
    )
    templates = {}
    for cell in cells:
        if cell["controller"] not in templates:
            templates[cell["controller"]] = " ".join(
                build_command(cell, 0)[1:]
            ).replace(str(ROOT) + "/", "")
    manifest["command_template"] = templates
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    lock = threading.Lock()
    started = time.monotonic()

    def work(item):
        cell, seed = item
        t0 = time.monotonic()
        row, hashes = run_episode(cell, seed, out_dir, simulator, args.timeout_seconds)
        with lock:
            rlm.append_summary_row(summary_path, row)
            with hashes_path.open("a") as handle:
                handle.write(json.dumps(hashes, sort_keys=True) + "\n")
        print(
            f"done {cell['condition_id']:32s} seed={seed} "
            f"outcome={row['outcome']} survival={row['survival_ticks']} "
            f"deposits={row['deposits_total']} "
            f"gap={row['realized_mean_gap']} "
            f"wall={time.monotonic() - t0:.0f}s",
            flush=True,
        )
        return row

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(work, plan))
    batch_wall = time.monotonic() - started
    print(f"finished {len(rows)} episodes in {batch_wall:.0f}s")
    manifest = json.loads(manifest_path.read_text())
    manifest["finished_utc"] = rlm.utc_now()
    manifest["episode_count"] = len(existing_rows(summary_path))
    manifest.setdefault("wall_time", {})[manifest["started_utc"]] = {
        "episodes_run": len(rows),
        "batch_wall_seconds": round(batch_wall),
        "summed_episode_wall_seconds": round(
            sum(float(r.get("wall_seconds") or 0.0) for r in rows)
        ),
        "workers": args.workers,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
