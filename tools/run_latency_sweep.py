#!/usr/bin/env python3
"""Latency-ablation sweep for the heuristic and dp_replay agents.

Sweeps the K (--action-interval-ticks) and CoV (--action-interval-jitter-cv)
knobs across both episodes, both agents, and -- for dp_replay only -- both
DP schedule modes (stop-on-first-feasible vs exhaustive). Captures the
RESULT_JSON line from each run plus full stdout and the per-step action
log. Writes a single summary.jsonl with one record per combination.

Usage:
    python3 tools/run_latency_sweep.py
    python3 tools/run_latency_sweep.py --ks 1 5 10 --cvs 0 0.25
    python3 tools/run_latency_sweep.py --agents dp_replay --schedule-modes exhaustive

Outputs land under tools/runs/latency_sweep_<timestamp>/.
"""

import argparse
import concurrent.futures
import datetime as dt
import json
import logging
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

# Module-level logger so worker threads emit line-atomic records
# (logging.Handler.emit() acquires the handler's lock per record).
logger = logging.getLogger("latency_sweep")

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_PYTHON = str(_PROJECT_ROOT / ".venv" / "bin" / "python")
if not Path(_PYTHON).exists():
    _PYTHON = sys.executable

_DEFAULT_EPISODES = ("route_phased", "route_interconnected")
_DEFAULT_AGENTS = ("heuristic", "dp_replay")
# Defaults match the sweep checked in under docs/archive/2026-05-latency-sweep/.
# Running run_latency_sweep.py with no args reproduces that 888-run sweep.
_DEFAULT_KS = (0, 10, 20, 30, 40, 50, 60, 90)
_DEFAULT_CVS = (0.0, 0.25, 0.5, 0.75, 1.0)
_DEFAULT_SEEDS = (0, 1, 2, 3, 4)
_DEFAULT_SCHEDULE_MODES = ("first_feasible", "exhaustive")
_RESULT_JSON_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)


def build_schedule(episode: str, mode: str, sched_path: Path,
                   log_path: Path) -> bool:
    """Run dp_schedule_optimizer once per (episode, mode); cache to sched_path.

    `mode` is "first_feasible" (passes --stop-on-first-feasible, fast) or
    "exhaustive" (full DP; smaller dp_min).

    Returns True on success. Skips if sched_path already exists.
    """
    if sched_path.exists():
        logger.info("  schedule cached (%s): %s", mode, sched_path.name)
        return True
    episode_path = _PROJECT_ROOT / "episodes" / f"{episode}.toml"
    if not episode_path.exists():
        logger.error("  episode not found: %s", episode_path)
        return False
    cmd = [
        _PYTHON, str(_PROJECT_ROOT / "tools" / "dp_schedule_optimizer.py"),
        str(episode_path),
        "--trace-out", str(sched_path),
    ]
    if mode == "first_feasible":
        cmd.append("--stop-on-first-feasible")
    elif mode != "exhaustive":
        raise ValueError(f"unknown schedule mode: {mode}")
    logger.info("  building schedule [%s] -> %s", mode, sched_path.name)
    t0 = time.monotonic()
    with log_path.open("w") as fh:
        rc = subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT)
    elapsed = time.monotonic() - t0
    if rc != 0:
        logger.error("  FAILED (rc=%d, %.1fs); see %s", rc, elapsed, log_path)
        return False
    logger.info("    built in %.1fs", elapsed)
    return sched_path.exists()


def run_agent(agent: str, episode: str, K: int, cv: float,
              schedule_mode: str | None, out_dir: Path,
              schedule_path: Path | None, max_steps: int,
              seed: int | None) -> dict:
    """Run one (agent, episode, K, cv, schedule_mode?, seed?) combination.

    Returns a summary record. For heuristic, schedule_mode is None.
    """
    cv_tag = f"cv{int(round(cv * 100)):03d}"
    sched_tag = f"_{schedule_mode}" if schedule_mode else ""
    seed_tag = f"_s{seed}" if seed is not None else ""
    tag = f"{agent}_{episode}_K{K}_{cv_tag}{sched_tag}{seed_tag}"
    log_path = out_dir / f"{tag}.log"
    actions_path = out_dir / f"{tag}_actions.jsonl"

    if agent == "heuristic":
        script = _PROJECT_ROOT / "tools" / "baselines" / "heuristic_agent.py"
        cmd = [
            _PYTHON, str(script),
            "--config", episode,
            "--no-realtime", "--synchronous",
            "--max-steps", str(max_steps),
            "--action-log", str(actions_path),
        ]
    elif agent == "dp_replay":
        script = _PROJECT_ROOT / "tools" / "baselines" / "dp_replay_agent.py"
        if schedule_path is None or not schedule_path.exists():
            return {
                "agent": agent, "episode": episode,
                "action_interval_ticks": K,
                "action_interval_jitter_cv": cv,
                "schedule_mode": schedule_mode,
                "status": "no_schedule", "log_path": str(log_path),
            }
        cmd = [
            _PYTHON, str(script),
            "--config", episode,
            "--no-realtime", "--synchronous",
            "--max-steps", str(max_steps),
            "--schedule", str(schedule_path),
            "--action-log", str(actions_path),
        ]
    else:
        raise ValueError(f"unknown agent: {agent}")

    if K is not None and K > 1:
        cmd += ["--action-interval-ticks", str(K)]
    if cv and cv > 0:
        cmd += ["--action-interval-jitter-cv", str(cv)]
    if seed is not None:
        cmd += ["--seed", str(seed)]

    t0 = time.monotonic()
    with log_path.open("w") as fh:
        rc = subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT)
    elapsed = time.monotonic() - t0

    record = {
        "agent": agent, "episode": episode,
        "action_interval_ticks": K,
        "action_interval_jitter_cv": cv,
        "schedule_mode": schedule_mode,
        "seed": seed,
        "returncode": rc, "elapsed_seconds": round(elapsed, 2),
        "log_path": str(log_path), "actions_path": str(actions_path),
        "command": " ".join(cmd),
    }

    if rc != 0:
        record["status"] = "failed"
        logger.warning("  %s -> FAILED (%.1fs, rc=%d)", tag, elapsed, rc)
        return record

    try:
        log_text = log_path.read_text()
    except OSError as e:
        record["status"] = f"log_read_error: {e}"
        logger.warning("  %s -> log unreadable (%.1fs)", tag, elapsed)
        return record

    matches = _RESULT_JSON_RE.findall(log_text)
    if not matches:
        record["status"] = "no_result_json"
        logger.warning("  %s -> no RESULT_JSON (%.1fs)", tag, elapsed)
        return record

    try:
        result = json.loads(matches[-1])
    except json.JSONDecodeError as e:
        record["status"] = f"result_json_parse_error: {e}"
        logger.warning("  %s -> bad RESULT_JSON (%.1fs)", tag, elapsed)
        return record

    record["status"] = "ok"
    record["result"] = result
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", nargs="+", default=list(_DEFAULT_EPISODES))
    parser.add_argument("--agents", nargs="+", default=list(_DEFAULT_AGENTS),
                        choices=["heuristic", "dp_replay"])
    parser.add_argument("--ks", nargs="+", type=int, default=list(_DEFAULT_KS),
                        help="K values for --action-interval-ticks")
    parser.add_argument("--cvs", nargs="+", type=float, default=list(_DEFAULT_CVS),
                        help="CoV values for --action-interval-jitter-cv "
                             "(0 = deterministic, 0.5 = noisy)")
    parser.add_argument("--schedule-modes", nargs="+",
                        default=list(_DEFAULT_SCHEDULE_MODES),
                        choices=["first_feasible", "exhaustive"],
                        help="Which DP schedules to test against. Heuristic "
                             "agent ignores this (no schedule needed).")
    parser.add_argument("--max-steps", type=int, default=40000)
    parser.add_argument("--seeds", nargs="+", type=int,
                        default=list(_DEFAULT_SEEDS),
                        help="Seed(s) for jitter RNG (and episode RNG). "
                             "Provide multiple to repeat each cv>0 cell N times. "
                             "cv=0 cells (and K=0 cells) only run with the FIRST "
                             "seed since no randomness is consumed.")
    # Backwards-compat single --seed alias. Hidden from --help; if both
    # --seed and --seeds are supplied --seed wins with a warning.
    parser.add_argument("--seed", type=int, default=None,
                        help=argparse.SUPPRESS)
    parser.add_argument("--max-parallel", type=int, default=1,
                        help="Number of agent runs to launch concurrently. "
                             "Each run spawns its own thaw-sim subprocess "
                             "with dynamically-allocated ports (no port "
                             "collisions). Default 1 (sequential). 4-8 is "
                             "typical on a multi-core dev machine.")
    parser.add_argument("--out-dir", type=Path, default=None,
                        help="Output directory (default: tools/runs/latency_sweep_<ts>/)")
    args = parser.parse_args(argv)

    # Configure logging once. The handler's lock makes worker-thread
    # log records line-atomic (vs concurrent print() which can interleave).
    if not logger.handlers:
        h = logging.StreamHandler(sys.stdout)
        h.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(h)
        logger.setLevel(logging.INFO)
        logger.propagate = False

    if args.out_dir is None:
        ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        args.out_dir = _PROJECT_ROOT / "tools" / "runs" / f"latency_sweep_{ts}"
    args.out_dir.mkdir(parents=True, exist_ok=True)

    summary_path = args.out_dir / "summary.jsonl"

    # Compute total combinations.
    n_heuristic = (
        len(args.episodes) * len(args.ks) * len(args.cvs)
        if "heuristic" in args.agents else 0
    )
    n_dp_replay = (
        len(args.episodes) * len(args.ks) * len(args.cvs)
        * len(args.schedule_modes)
        if "dp_replay" in args.agents else 0
    )
    total = n_heuristic + n_dp_replay

    logger.info("Sweep output dir: %s", args.out_dir)
    logger.info("Episodes:       %s", args.episodes)
    logger.info("Agents:         %s", args.agents)
    logger.info("K values:       %s", args.ks)
    logger.info("CoV values:     %s", args.cvs)
    logger.info("Schedule modes: %s (dp_replay only)", args.schedule_modes)
    logger.info("max_steps=%s, seed=%s", args.max_steps, args.seed)
    logger.info(
        "Total runs: %d (%d heuristic + %d dp_replay)",
        total, n_heuristic, n_dp_replay,
    )

    schedule_paths: dict[tuple[str, str], Path] = {}
    if "dp_replay" in args.agents:
        logger.info("Building DP schedules...")
        for episode in args.episodes:
            for mode in args.schedule_modes:
                sched = args.out_dir / f"schedule_{episode}_{mode}.json"
                sched_log = args.out_dir / f"schedule_{episode}_{mode}.log"
                if build_schedule(episode, mode, sched, sched_log):
                    schedule_paths[(episode, mode)] = sched
                else:
                    logger.warning(
                        "  %s/%s unavailable; matching dp_replay runs will be skipped",
                        episode, mode,
                    )

    # Backwards-compat: if --seed was passed, use it as a single-element seed
    # list. Else use --seeds. Warn if both supplied, since --seed wins.
    if args.seed is not None:
        if list(args.seeds) != list(_DEFAULT_SEEDS):
            logger.warning(
                "--seed and --seeds both supplied; "
                "--seed=%d overrides --seeds=%s",
                args.seed, args.seeds,
            )
        seeds_list = [args.seed]
    else:
        seeds_list = list(args.seeds)
    if not seeds_list:
        seeds_list = [0]

    # Build run list.
    # K=0 has no gate (interval_K is None when K<=1) so cv has nothing to
    # randomize -- only emit (K=0, cv=0, seed=seeds[0]).
    # cv=0 has deterministic behavior so only emit one seed regardless.
    # cv>0 emits every seed in seeds_list.
    runs: list[tuple[str, str, int, float, str | None, int]] = []
    for agent in args.agents:
        for episode in args.episodes:
            for K in args.ks:
                for cv in args.cvs:
                    if K <= 1 and cv != 0.0:
                        continue  # K=0/1 has no gate; cv is meaningless
                    use_seeds = seeds_list if cv > 0 else seeds_list[:1]
                    for seed in use_seeds:
                        if agent == "dp_replay":
                            for mode in args.schedule_modes:
                                runs.append((agent, episode, K, cv, mode, seed))
                        else:
                            runs.append((agent, episode, K, cv, None, seed))

    parallelism = max(1, int(args.max_parallel))
    logger.info(
        "Running %d combinations (%s)...",
        len(runs),
        "sequential" if parallelism == 1 else f"{parallelism}-way concurrent",
    )
    t_start = time.monotonic()

    sfh_lock = threading.Lock()
    completed = [0]
    completed_lock = threading.Lock()

    def _run_one(idx_run: tuple[int, tuple]):
        idx, (agent, episode, K, cv, mode, seed) = idx_run
        sched_path = (
            schedule_paths.get((episode, mode)) if mode else None
        )
        logger.info(
            "[%d/%d] start agent=%s episode=%s K=%s cv=%s mode=%s seed=%s",
            idx, len(runs), agent, episode, K, cv, mode or "-", seed,
        )
        record = run_agent(
            agent=agent, episode=episode, K=K, cv=cv,
            schedule_mode=mode, out_dir=args.out_dir,
            schedule_path=sched_path,
            max_steps=args.max_steps, seed=seed,
        )
        with sfh_lock:
            sfh.write(json.dumps(record) + "\n")
            sfh.flush()
        with completed_lock:
            completed[0] += 1
            done = completed[0]
        elapsed_total = time.monotonic() - t_start
        eta_min = (elapsed_total / done) * (len(runs) - done) / 60 if done else 0
        res = record.get("result") or {}
        outcome = res.get("outcome", "?")
        surv = res.get("survival_ticks", "?")
        reward = res.get("total_reward", "?")
        logger.info(
            "[%d/%d done] %s %s K=%s cv=%s mode=%s seed=%s -> "
            "%s outcome=%s surv=%s reward=%s (%ss) eta=%.1fm",
            done, len(runs), agent, episode, K, cv, mode or "-", seed,
            record.get("status", "?"), outcome, surv, reward,
            record.get("elapsed_seconds", "?"), eta_min,
        )
        return record

    # Collect every worker's exception (if any) and re-raise an aggregate
    # at the end. The previous behavior surfaced only the first via
    # fut.result() inside the as_completed loop, which silently dropped
    # any later failures; for an 800+ run sweep that's data loss.
    worker_errors: list[tuple[int, BaseException]] = []
    with summary_path.open("w") as sfh:
        if parallelism == 1:
            for i, run in enumerate(runs, 1):
                try:
                    _run_one((i, run))
                except BaseException as exc:
                    logger.exception("[%d/%d] worker raised: %s", i, len(runs), exc)
                    worker_errors.append((i, exc))
        else:
            with concurrent.futures.ThreadPoolExecutor(
                max_workers=parallelism
            ) as pool:
                fut_to_idx = {
                    pool.submit(_run_one, (i, run)): i
                    for i, run in enumerate(runs, 1)
                }
                for fut in concurrent.futures.as_completed(fut_to_idx):
                    idx = fut_to_idx[fut]
                    try:
                        fut.result()
                    except BaseException as exc:
                        logger.exception(
                            "[%d/%d] worker raised: %s", idx, len(runs), exc,
                        )
                        worker_errors.append((idx, exc))

    total_elapsed = time.monotonic() - t_start
    logger.info("Wrote summary: %s", summary_path)
    logger.info("Total elapsed: %.1f min", total_elapsed / 60)
    if worker_errors:
        logger.error(
            "%d worker(s) raised exceptions; first exception was at run idx %d",
            len(worker_errors), worker_errors[0][0],
        )
    print_summary_table(summary_path)
    if worker_errors:
        # Re-raise an aggregate so the caller sees a non-zero exit code.
        raise RuntimeError(
            f"{len(worker_errors)} worker(s) raised; see logs above"
        ) from worker_errors[0][1]
    return 0


def print_summary_table(summary_path: Path) -> None:
    with summary_path.open() as f:
        records = [json.loads(l) for l in f]
    if not records:
        return
    print("\n--- Sweep summary ---")
    # Both total_reward and mean_throughput are now reliable across K.
    # Reward = sum of dispatch-time emit_dispatch/deposit/interrupt events
    # (matches openreward.server.step()'s attribution post-PR-174).
    # Throughput = sim-authoritative deposits per tick.
    header = (
        f"{'agent':<12} {'episode':<22} {'K':>4} {'cv':>5} {'mode':<14} "
        f"{'seed':>4} {'outcome':<10} {'survival':>9} {'reward':>9} {'throughput':>10} {'rl_skips':>9}"
    )
    print(header)
    print("-" * len(header))
    for r in records:
        res = r.get("result", {})
        outcome = res.get("outcome", r.get("status", "?"))
        survival = res.get("survival_ticks", "")
        reward = res.get("total_reward", "")
        throughput = res.get("mean_throughput", "")
        rl_skips = res.get("rate_limit_skips", "")
        K = r.get("action_interval_ticks", "")
        cv = r.get("action_interval_jitter_cv", "")
        mode = r.get("schedule_mode") or "-"
        seed = r.get("seed", "")
        rew_s = f"{reward:.3f}" if isinstance(reward, (int, float)) else str(reward)
        thr_s = f"{throughput:.4f}" if isinstance(throughput, (int, float)) else str(throughput)
        print(
            f"{r['agent']:<12} {r['episode']:<22} {str(K):>4} {str(cv):>5} "
            f"{mode:<14} {str(seed):>4} {str(outcome):<10} {str(survival):>9} "
            f"{rew_s:>9} {thr_s:>10} {str(rl_skips):>9}"
        )


if __name__ == "__main__":
    sys.exit(main())
