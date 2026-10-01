#!/usr/bin/env python3
"""Fork-and-inject probe (experiment E1; P4's WP6 name).

Runs model-team source episodes that save fork checkpoints, continues each
fork point as several branches in fresh sims with the same controllers and
their contexts, and reads out what changed. docs/reboot/fork_resume.md is the
guide; this is the driver.

1. Sources. run_level_matrix.run with the same options (the cells, the
   instrument, the spend ledger and cap, the manifest, the infra retries),
   plus llm_agent --fork-trigger or --checkpoint-at-tick: every source is an
   ordinary episode of its condition, and each fork point it reaches is saved
   under OUT/sources/<condition>/checkpoints/<attempt>/fork_tNNNNNN/.
2. Branches. As soon as a fork point's checkpoint is complete, its branches
   start (--arms by --replicates), each an llm_agent --resume-checkpoint
   process with its own sim, under the same clock mode and options as the
   source. A short branch stops --branch-ticks after the fork; the first
   --horizon-replicates replicates of each arm run to the episode's end.
   Each branch reserves its estimate on the spend ledger before it starts
   and settles its cost from its own trace afterwards.
3. Checks and readouts. Per fork point, fork_readouts.verify_fork_point
   compares the branches with the source and with each other, and
   fork_readouts.branch_readout gives each branch's recipient uptake, repel
   starts, energy lost in the held zone, exhausted ticks and survival. The
   paired T minus N analysis bootstraps over fork points (and clustered by
   source episode). Everything lands in OUT: branches.jsonl, fork_points.jsonl,
   readouts.jsonl and report.json / report.md.

--dry-run (or --plan-only) prints the plan, the commands and the projected
spend and starts nothing. --llm-provider fake runs the whole path for free.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import copy
import json
import re
import shlex
import sys
import threading
import time
import tomllib
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_HERE, _ROOT, _ROOT / "tools" / "baselines"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import fork_readouts as fr  # noqa: E402
import p3_readouts as p3  # noqa: E402
import run_level_matrix as rlm  # noqa: E402

ARMS = ("none", "true_alert", "placebo_alert")
DEFAULT_ARMS = "true_alert,none"
SOURCES = "sources"
BRANCHES = "branches"
SLUG_RE = re.compile(r"^(?P<condition>.+)_s(?P<seed>\d+)_a(?P<attempt>\d+)$")
POLL_SECONDS = 2.0


# --------------------------------------------------------------------------- #
# Options
# --------------------------------------------------------------------------- #
def build_arg_parser() -> argparse.ArgumentParser:
    parser = rlm.build_arg_parser()
    parser.description = __doc__.split("\n\n")[0]
    group = parser.add_argument_group("fork probe (docs/reboot/fork_resume.md)")
    group.add_argument(
        "--fork-trigger", dest="llm_fork_trigger",
        choices=("leviathan-sole-sighting", "leviathan-partial-sighting"), default=None,
        help="Same as --llm-fork-trigger: where the sources save fork points.")
    group.add_argument(
        "--arms", default=DEFAULT_ARMS,
        help="Comma list of none, true_alert and placebo_alert (default "
             f"{DEFAULT_ARMS}).")
    group.add_argument("--replicates", type=int, default=3,
                       help="Branches per arm and fork point (default 3).")
    group.add_argument("--branch-ticks", type=int, default=2400,
                       help="A short branch stops this many ticks after the fork.")
    group.add_argument(
        "--horizon-replicates", type=int, default=1,
        help="The first N replicates of each arm run to the episode's end.")
    group.add_argument("--placebo-zone", type=int, default=None,
                       help="The zone the placebo_alert arm names.")
    group.add_argument("--inject-receipt", choices=("hidden", "shown"), default="hidden",
                       help="Passed to llm_agent (default hidden).")
    group.add_argument("--uptake-window", type=int, default=fr.UPTAKE_WINDOW_TICKS,
                       help="Ticks after delivery for uptake and repel starts (120).")
    group.add_argument("--branch-workers", type=int, default=8,
                       help="Branches running at once (default 8).")
    group.add_argument("--branch-max-attempts", type=int, default=2,
                       help="Attempts per branch when one ends in an infrastructure "
                            "error (default 2).")
    group.add_argument(
        "--branch-cost-estimate-usd", type=float, default=None,
        help="Reservation per short branch. Default: the condition's episode "
             "floor times branch-ticks over max_ticks (a horizon branch: the "
             "ticks it has left).")
    group.add_argument(
        "--from-checkpoints", action="store_true",
        help="Run no sources: branch the checkpoints already under OUT/sources.")
    group.add_argument(
        "--analyze-only", action="store_true",
        help="Run nothing: recompute the checks, readouts and report.")
    group.add_argument(
        "--combine", default=None, metavar="DIRS",
        help="With --analyze-only: pool the fork points of these probe "
             "out-dirs (comma list, each already analyzed) into one report "
             "in --out-dir.")
    return parser


def arms_of(args) -> list[str]:
    arms = [a.strip() for a in str(args.arms).split(",") if a.strip()]
    for arm in arms:
        if arm not in ARMS:
            raise ValueError(f"unknown arm {arm!r}; choose from {', '.join(ARMS)}")
    if len(set(arms)) != len(arms):
        raise ValueError("an arm is listed twice")
    return arms


def check_fork_args(parser, args) -> None:
    rlm.check_args(parser, args)
    try:
        arms = arms_of(args)
    except ValueError as exc:
        parser.error(str(exc))
    if not args.llm_fork_trigger and not args.llm_checkpoint_at_tick and not (
            args.from_checkpoints or args.analyze_only):
        parser.error("name the fork points: --fork-trigger or --llm-checkpoint-at-tick")
    if "placebo_alert" in arms and args.placebo_zone is None:
        parser.error("the placebo_alert arm needs --placebo-zone")
    if ("true_alert" in arms or "placebo_alert" in arms) and not args.llm_fork_trigger \
            and not (args.from_checkpoints or args.analyze_only):
        parser.error("an alert arm needs the trigger's sighting scientist: --fork-trigger")
    if args.replicates < 1 or args.branch_ticks < 1 or args.branch_workers < 1:
        parser.error("--replicates, --branch-ticks and --branch-workers must be positive")
    if not 0 <= args.horizon_replicates <= args.replicates:
        parser.error("--horizon-replicates must be between 0 and --replicates")
    if args.branch_max_attempts < 1:
        parser.error("--branch-max-attempts must be >= 1")
    if not rlm.is_fake_provider(args) and not args.plan_only and not args.analyze_only:
        if args.spend_ledger is None or args.max_spend_usd is None:
            parser.error("paid branches need --spend-ledger and --max-spend-usd")


# --------------------------------------------------------------------------- #
# Cells and paths
# --------------------------------------------------------------------------- #
def resolve_cells(args) -> list[dict]:
    cells = rlm.enumerate_cells(
        batch_id=args.batch_id, family=args.family,
        k_grid=args.scripted_k_grid, rt_rates=args.llm_rt_rates,
        dp_k_grid=args.dp_k_grid, gate_scope=args.scripted_gate_scope,
        injected_latency_file=getattr(args, "llm_injected_latency_file", None),
        architectures=rlm.llm_architectures_of(args),
        assigned_ticks=rlm.llm_assigned_ticks_of(args),
        messaging=rlm.llm_messaging_of(args),
        scripted_seats=rlm.llm_scripted_seats_of(args),
        scripted_seat_mistake=rlm.llm_scripted_seat_mistake_of(args),
        division_hints=rlm.llm_division_hints_of(args),
        controllers=rlm.llm_controllers_of(args),
        node_regrowth_rule=rlm.llm_node_regrowth_rule_of(args),
        condition_header=rlm.llm_condition_header_of(args),
        wake_on_threat=rlm.llm_wake_on_threat_of(args),
    )
    rlm.apply_local_labels(cells, args)
    cells = rlm.select_cells(cells, rlm.translate_condition_filter(args.conditions, cells))
    rlm.apply_local_models(cells, args)
    llm = [c for c in cells if c["stratum"] == "llm"]
    if len(llm) != len(cells) or not llm:
        raise ValueError("--conditions must select LLM cells only (the fork sources)")
    for cell in llm:
        if rlm.cell_architecture(cell) != rlm.PER_AGENT:
            raise ValueError(f"{cell['condition_id']} is not per-agent; forks need per-agent")
    return llm


def branch_paths(out_dir: Path, slug: str, fork_id: str, arm: str, replicate: int,
                 attempt: int) -> dict[str, Path]:
    name = f"{arm}_r{replicate}" + (f"_a{attempt}" if attempt > 1 else "")
    base = (out_dir / BRANCHES / slug / fork_id / name).resolve()
    return {"dir": base, "trace": base / "trace.jsonl", "log": base / "log.log",
            "metrics": base / "metrics.bin", "fauna": base / "fauna.jsonl",
            "corruption": base / "corruption.jsonl", "actions": base / "actions.jsonl",
            "checkpoints": base / "checkpoints"}


def source_paths(out_dir: Path, cell: dict, seed: int, attempt: int) -> dict[str, Path]:
    return rlm.output_paths(out_dir / SOURCES / cell["condition_id"], cell, seed, attempt)


def read_config(name: str) -> dict:
    return tomllib.loads(rlm.config_path(name).read_text())


# --------------------------------------------------------------------------- #
# Branch commands
# --------------------------------------------------------------------------- #
def branch_run_id(cell, seed, fork_id, arm, replicate) -> str:
    return f"{rlm.run_id_for(cell, seed)}/{fork_id}/{arm}/r{replicate}"


def branch_command(args, cell: dict, seed: int, paths: dict, *, checkpoint: Path,
                   fork_tick: int, arm: str, replicate: int, horizon: bool,
                   run_id: str) -> tuple[list[str], int | None]:
    """The branch's llm_agent command: the source's command (the same
    builder, the same options) with the branch's trace and run id, and the
    resume, end-tick and injection flags."""
    cmd = rlm.command_for_args(cell, seed, paths, args)
    cmd = list(cmd)
    cmd[cmd.index("--run-id") + 1] = run_id
    end_tick = None
    if not horizon and fork_tick + int(args.branch_ticks) < int(cell["max_ticks"]):
        end_tick = fork_tick + int(args.branch_ticks)
    cmd += ["--resume-checkpoint", str(checkpoint), "--inject-receipt", args.inject_receipt,
            "--final-snapshot", "on"]
    if end_tick is not None:
        cmd += ["--end-tick", str(end_tick)]
    if arm == "true_alert":
        cmd += ["--inject-alert", "trigger"]
    elif arm == "placebo_alert":
        cmd += ["--inject-alert", "trigger", "--inject-alert-zone", str(int(args.placebo_zone))]
    return cmd, end_tick


def branch_estimate(args, cell: dict, fork_tick: int, horizon: bool) -> float:
    if rlm.resolve_pricing(args).basis in rlm.ZERO_COST_BASES:
        return 0.0
    max_ticks = int(cell["max_ticks"])
    ticks = max(0, max_ticks - fork_tick) if horizon else min(int(args.branch_ticks),
                                                               max_ticks - fork_tick)
    if args.branch_cost_estimate_usd is not None and not horizon:
        return float(args.branch_cost_estimate_usd)
    floor = rlm.episode_cost_floor(args, cell["condition_id"], cell)
    return max(0.01, floor * ticks / max_ticks)


def ledger_key(cell, seed, source_attempt, fork_id, arm, replicate, attempt) -> str:
    """batch:condition:seed=N:attempt=M, with the fork point, arm, replicate
    and branch attempt in the condition part so every branch has its own key
    and settled branches never raise another cell's reservation."""
    return (f"{cell['batch_id']}:{cell['condition_id']}~{fork_id}~{arm}~r{replicate}"
            f"~a{attempt}:seed={seed}:attempt={source_attempt}")


# --------------------------------------------------------------------------- #
# Running branches
# --------------------------------------------------------------------------- #
def cut_short(row: dict, branch_ticks: int) -> bool:
    """A branch the provider ended before its readout window closed. Its
    readouts are incomplete, so it is retried like an infrastructure failure.
    A horizon branch that fails after the window keeps its window readouts."""
    if row.get("outcome") != "provider_error":
        return False
    return int(row.get("survival_ticks") or 0) < int(row["fork_tick"]) + int(branch_ticks)


def latest_settled(rows: list[dict]) -> list[dict]:
    """The last settled, unskipped row of each branch job, so a retried
    branch counts once."""
    latest: dict = {}
    for row in rows:
        if row.get("settled") and not row.get("skipped"):
            latest[row["job"]] = row
    return list(latest.values())


class BranchRunner:
    """Launches the branches of every complete checkpoint once, on a pool."""

    def __init__(self, args, cells: dict, out_dir: Path, simulator: Path):
        self.args = args
        self.cells = cells
        self.out_dir = out_dir
        self.simulator = simulator
        self.arms = arms_of(args)
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=args.branch_workers)
        self.lock = threading.Lock()
        self.futures = []
        self.seen: set = set()
        self.stopped = False
        self.rows_path = out_dir / "branches.jsonl"
        prior = fr.read_jsonl(self.rows_path)
        self.attempts = {}
        for r in prior:
            if "attempt" in r:
                self.attempts[r["job"]] = max(self.attempts.get(r["job"], 0), int(r["attempt"]))
        self.done = {r["job"] for r in prior if r.get("settled")
                     and not (r.get("fork_tick") is not None
                              and cut_short(r, args.branch_ticks))}
        self.done |= {r["job"] for r in prior if r.get("skipped")}

    def scan(self) -> int:
        """Queue the branches of every complete checkpoint not seen yet."""
        added = 0
        for checkpoint in sorted((self.out_dir / SOURCES).glob("*/checkpoints/*/fork_t*")):
            if not (checkpoint / "manifest.json").is_file() or checkpoint in self.seen:
                continue
            self.seen.add(checkpoint)
            slug = checkpoint.parent.name
            match = SLUG_RE.match(slug)
            if match is None or match["condition"] not in self.cells:
                continue
            manifest = json.loads((checkpoint / "manifest.json").read_text())
            for replicate in range(self.args.replicates):
                for arm in self.arms:
                    job = f"{slug}/{checkpoint.name}/{arm}/r{replicate}"
                    if job in self.done:
                        continue
                    self.futures.append(self.pool.submit(
                        self.run_branch, job=job, checkpoint=checkpoint, manifest=manifest,
                        cell=self.cells[match["condition"]], seed=int(match["seed"]),
                        source_attempt=int(match["attempt"]), slug=slug, arm=arm,
                        replicate=replicate))
                    added += 1
        return added

    def run_branch(self, *, job, checkpoint, manifest, cell, seed, source_attempt, slug,
                   arm, replicate):
        args = self.args
        fork_id, fork_tick = manifest["fork_id"], int(manifest["tick"])
        horizon = replicate < args.horizon_replicates
        skip = self._skip_reason(manifest, arm)
        if skip:
            self._append({"job": job, "settled": True, "skipped": skip, "arm": arm,
                          "replicate": replicate, "fork_id": fork_id, "slug": slug})
            return
        first = self.attempts.get(job, 0) + 1
        last = first + args.branch_max_attempts - 1
        for attempt in range(first, last + 1):
            if self.stopped:
                return
            paths = branch_paths(self.out_dir, slug, fork_id, arm, replicate, attempt)
            paths["dir"].mkdir(parents=True, exist_ok=True)
            run_id = branch_run_id(cell, seed, fork_id, arm, replicate)
            cmd, end_tick = branch_command(
                args, cell, seed, paths, checkpoint=checkpoint, fork_tick=fork_tick,
                arm=arm, replicate=replicate, horizon=horizon, run_id=run_id)
            key = ledger_key(cell, seed, source_attempt, fork_id, arm, replicate, attempt)
            estimate = branch_estimate(args, cell, fork_tick, horizon)
            allowed, committed = rlm.reserve_aggregate_spend(
                args.spend_ledger, key=key, estimate=estimate, cap=args.max_spend_usd)
            if not allowed:
                print(f"SPEND LEDGER: branch {job} refused (committed ${committed:.4f}, "
                      f"estimate ${estimate:.4f}, cap {args.max_spend_usd}); no more "
                      "branches start", flush=True)
                self.stopped = True
                return
            timeout = args.llm_wall_cap_seconds + rlm.LLM_RUNNER_HEADROOM_SECONDS
            fauna = {"fauna_log_path": paths["fauna"]} if rlm.writes_fauna_log(cell) else {}
            output, returncode, timed_out, wall = rlm.run_controller(
                cmd, self.simulator, run_id, timeout, metrics_path=paths["metrics"], **fauna)
            paths["log"].write_text(output)
            result, parse_error = rlm.parse_result(output)
            # The branch's own calls: a decision restored from the source has
            # its row in the branch trace with the source's tokens.
            totals = fr.branch_token_totals(fr.read_jsonl(paths["trace"]),
                                            fr.restored_ids(manifest))
            model = cell.get("model") or rlm.LLM_MODELS.get(cell["controller"])
            cost = rlm.episode_cost_usd(model, totals["prompt"], totals["completion"],
                                        totals["cached"], totals["cache_write"],
                                        pricing=rlm.resolve_pricing(args))
            outcome = (result or {}).get("outcome")
            infra = (result is None or outcome == "infrastructure_error"
                     or (returncode not in (0, 3) and outcome is None)
                     or cut_short({"outcome": outcome, "fork_tick": fork_tick,
                                   "survival_ticks": (result or {}).get("survival_ticks")},
                                  args.branch_ticks))
            fork = (result or {}).get("fork") or {}
            row = {
                "job": job, "settled": not infra or attempt == last,
                "batch_id": cell["batch_id"], "condition_id": cell["condition_id"],
                "seed": seed, "source_attempt": source_attempt, "slug": slug,
                "source_run_id": (manifest.get("source") or {}).get("run_id"),
                "fork_id": fork_id, "fork_tick": fork_tick, "arm": arm,
                "replicate": replicate, "attempt": attempt, "horizon": horizon,
                "end_tick": end_tick, "run_id": run_id, "ledger_key": key,
                "checkpoint": str(checkpoint),
                "sim_snapshot_canonical_sha256": manifest.get("sim_snapshot_canonical_sha256"),
                "runner_state_sha256": manifest["files"]["runner.pkl.gz"],
                "command": shlex.join(cmd), "returncode": returncode, "timed_out": timed_out,
                "wall_seconds": round(wall, 3), "parse_error": parse_error,
                "outcome": outcome, "survival_ticks": (result or {}).get("survival_ticks"),
                "alive_at_end_tick": (result or {}).get("alive_at_end_tick"),
                "infrastructure_error": (result or {}).get("infrastructure_error"),
                "restored_world": fork.get("restored_world"),
                "injected": [{k: v for k, v in i.items() if k != "actions"}
                             for i in fork.get("injected") or []],
                "hidden_receipts": fork.get("hidden_receipts"),
                "reasoning_replay_change": fork.get("reasoning_replay_change"),
                "cost_usd": float(cost), "reserved_usd": float(estimate),
                "tokens_prompt": totals["prompt"], "tokens_completion": totals["completion"],
                "tokens_cached": totals["cached"], "tokens_cache_write": totals["cache_write"],
                "paths": {k: str(v) for k, v in paths.items() if k != "dir"},
            }
            rlm.settle_aggregate_spend(args.spend_ledger, key=key, actual=float(cost),
                                       extra={"fork_branch": job, "fork_id": fork_id,
                                              "arm": arm, "replicate": replicate})
            self._append(row)
            print(f"branch {job} attempt={attempt} outcome={outcome} "
                  f"S={row['survival_ticks']} cost=${cost:.4f}", flush=True)
            if not infra:
                return

    def _skip_reason(self, manifest, arm) -> str | None:
        if arm == "none":
            return None
        events = manifest.get("trigger_events") or []
        if not events:
            return "no trigger event at this fork point (an alert needs a sighting scientist)"
        if arm == "placebo_alert" and events[0].get("zone") == self.args.placebo_zone:
            return "the placebo zone holds the leviathan at this fork point"
        return None

    def _append(self, row):
        with self.lock:
            rlm.append_summary_row(self.rows_path, row)

    def wait(self):
        for future in concurrent.futures.as_completed(list(self.futures)):
            future.result()
        self.pool.shutdown(wait=True)


def watch_sources(runner: BranchRunner, stop: threading.Event):
    while not stop.is_set():
        runner.scan()
        stop.wait(POLL_SECONDS)
    runner.scan()


# --------------------------------------------------------------------------- #
# Analysis
# --------------------------------------------------------------------------- #
def analyze(args, out_dir: Path, cells: dict) -> dict:
    rows = latest_settled(fr.read_jsonl(out_dir / "branches.jsonl"))
    deterministic = rlm.is_fake_provider(args)
    by_point: dict = {}
    for row in rows:
        by_point.setdefault((row["slug"], row["fork_id"]), []).append(row)
    fork_points, readouts = [], []
    for (slug, fork_id), branch_rows in sorted(by_point.items()):
        match = SLUG_RE.match(slug)
        cell = cells.get(match["condition"]) if match else None
        if cell is None:
            continue
        seed, attempt = int(match["seed"]), int(match["attempt"])
        spaths = source_paths(out_dir, cell, seed, attempt)
        checkpoint = Path(branch_rows[0]["checkpoint"])
        manifest = json.loads((checkpoint / "manifest.json").read_text())
        src_rows = fr.read_jsonl(spaths["trace"])
        src_result = fr.parse_result(spaths["log"].read_text()) if spaths["log"].is_file() else None
        source = {"records": fr.read_metrics(spaths["metrics"]),
                  "rows_after": src_rows[int(manifest.get("source_trace_lines") or 0):],
                  "survival_ticks": (src_result or {}).get("survival_ticks")}
        source_fauna = p3.read_fauna_log(spaths["fauna"])
        cfg = read_config(cell["config"])
        branches = []
        for row in branch_rows:
            paths = {k: Path(v) for k, v in row["paths"].items()}
            result = fr.parse_result(paths["log"].read_text()) if paths["log"].is_file() else None
            branch = {"branch_id": row["job"], "arm": row["arm"],
                      "replicate": row["replicate"],
                      "records": fr.read_metrics(paths["metrics"]),
                      "rows": fr.read_jsonl(paths["trace"]), "result": result}
            branches.append(branch)
            if result is None or result.get("outcome") in ("infrastructure_error",
                                                            "injection_refused"):
                continue
            readout = fr.branch_readout(
                cfg=cfg, manifest=manifest, result=result, rows=branch["rows"],
                branch_records=branch["records"], source_records=source["records"],
                branch_fauna=p3.read_fauna_log(paths["fauna"]), source_fauna=source_fauna,
                window=args.uptake_window, readout_ticks=args.branch_ticks)
            readouts.append({"fork_point": f"{slug}/{fork_id}", "source_episode": slug,
                             "fork_id": fork_id, "arm": row["arm"],
                             "replicate": row["replicate"], "horizon": row["horizon"],
                             "branch": row["job"], "readout": readout})
        check = fr.verify_fork_point(manifest=manifest, source=source, branches=branches,
                                     deterministic=deterministic)
        check.update({"slug": slug, "source_outcome": (src_result or {}).get("outcome"),
                      "trigger_events": manifest.get("trigger_events"),
                      "fork_reasons": manifest.get("reasons")})
        fork_points.append(check)
    write_jsonl(out_dir / "fork_points.jsonl", fork_points)
    write_jsonl(out_dir / "readouts.jsonl", readouts)
    return write_report(out_dir, fork_points, readouts, rows, deterministic)


def write_report(out_dir: Path, fork_points, readouts, rows, deterministic) -> dict:
    report = {
        "fork_points": len(fork_points),
        "fork_points_passed": sum(1 for f in fork_points if f["passed"]),
        "branches": len(rows),
        "spend_usd": round(sum(float(r.get("cost_usd") or 0.0) for r in rows), 6),
        "deterministic_controllers": deterministic,
        "checks": [{"fork_point": f"{f['slug']}/{f['fork_id']}", "passed": f["passed"],
                    "failures": f["failures"]} for f in fork_points],
        "analysis": {},
    }
    arms = {r["arm"] for r in readouts}
    for treated in ("true_alert", "placebo_alert"):
        if treated in arms and "none" in arms:
            report["analysis"][f"{treated}_minus_none"] = fr.paired_analysis(
                readouts, treated=treated, control="none")
            report["analysis"][f"{treated}_minus_none_without_sender_alert"] = \
                fr.paired_analysis(readouts, treated=treated, control="none",
                                   exclude_sender_alert=True)
    report["arm_means"] = {
        arm: {field: fr._mean([r["readout"].get(field) for r in readouts if r["arm"] == arm])
              for field in fr.OUTCOMES}
        for arm in sorted(arms)
    }
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    (out_dir / "report.md").write_text(render_report(report))
    return report


def combine(args, out_dir: Path, dirs: list[Path]) -> dict:
    """One report over several probe out-dirs (the E1 blocks)."""
    fork_points, readouts, rows = [], [], []
    for d in dirs:
        fork_points += fr.read_jsonl(d / "fork_points.jsonl")
        readouts += fr.read_jsonl(d / "readouts.jsonl")
        rows += latest_settled(fr.read_jsonl(d / "branches.jsonl"))
    report = write_report(out_dir, fork_points, readouts, rows,
                          rlm.is_fake_provider(args))
    report["combined_from"] = [str(d) for d in dirs]
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def write_jsonl(path: Path, rows) -> None:
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def render_report(report: dict) -> str:
    lines = ["# Fork probe report", "",
             f"Fork points: {report['fork_points']} ({report['fork_points_passed']} passed "
             f"the continuation checks). Branches: {report['branches']}. Spend: "
             f"USD {report['spend_usd']:.4f}.", ""]
    for check in report["checks"]:
        if not check["passed"]:
            lines.append(f"- {check['fork_point']}: " + "; ".join(check["failures"]))
    lines += ["", "| arm | " + " | ".join(fr.OUTCOMES) + " |",
              "|---|" + "---|" * len(fr.OUTCOMES)]
    for arm, means in report["arm_means"].items():
        lines.append(f"| {arm} | " + " | ".join(
            "" if means[f] is None else f"{means[f]:.3f}" for f in fr.OUTCOMES) + " |")
    for name, analysis in report["analysis"].items():
        lines += ["", f"## {name}", "", "| outcome | fork points | mean diff | 95% CI | "
                  "95% CI clustered |", "|---|---|---|---|---|"]
        for field, stats in analysis["outcomes"].items():
            mean = stats.get("mean_diff")
            lines.append(
                f"| {field} | {stats['n_fork_points']} | "
                f"{'' if mean is None else f'{mean:+.3f}'} | "
                f"{stats.get('ci95_fork_points', '')} | "
                f"{stats.get('ci95_clustered_by_episode', '')} |")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------- #
# Plan
# --------------------------------------------------------------------------- #
def expected_fork_points(cfg: dict) -> int:
    draws = (cfg.get("fauna") or {}).get("schedule_draw")
    draws = draws if isinstance(draws, list) else [draws] if isinstance(draws, dict) else []
    return sum(int(d.get("count", 0) or 0) for d in draws
               if str(d.get("kind", "")).lower() == "leviathan")


def print_plan(args, cells: list[dict], seeds: list[int]) -> dict:
    arms = arms_of(args)
    out_dir = args.out_dir
    total_sources = total_branches = 0.0
    plan = {"cells": [], "arms": arms, "replicates": args.replicates,
            "branch_ticks": args.branch_ticks,
            "horizon_replicates": args.horizon_replicates}
    print("=== fork probe plan (dry run: nothing starts) ===")
    print(f"out_dir: {out_dir}  batch_id: {args.batch_id}")
    print(f"arms: {', '.join(arms)}  replicates: {args.replicates}  branch ticks: "
          f"{args.branch_ticks}  horizon replicates: {args.horizon_replicates}  "
          f"branch workers: {args.branch_workers}")
    print(f"fork points: {args.llm_fork_trigger or ''} "
          f"{args.llm_checkpoint_at_tick or ''}".rstrip())
    print(f"spend: cap {args.max_spend_usd} ledger {args.spend_ledger} pricing "
          f"{rlm.resolve_pricing(args).basis}")
    for cell in cells:
        cfg = read_config(cell["config"])
        per_source = (expected_fork_points(cfg) if args.llm_fork_trigger else 0) + len(
            args.llm_checkpoint_at_tick or [])
        floor = rlm.episode_cost_floor(args, cell["condition_id"], cell)
        mid = int(cell["max_ticks"]) // 2
        short = branch_estimate(args, cell, mid, False)
        full = branch_estimate(args, cell, mid, True)
        n_points = per_source * len(seeds)
        n_horizon = n_points * len(arms) * args.horizon_replicates
        n_short = n_points * len(arms) * (args.replicates - args.horizon_replicates)
        sources_usd = 0.0 if args.from_checkpoints else floor * len(seeds)
        branches_usd = n_short * short + n_horizon * full
        total_sources += sources_usd
        total_branches += branches_usd
        seed = seeds[0]
        spaths = source_paths(out_dir, cell, seed, 1)
        src_cmd = rlm.command_for_args(cell, seed, spaths, args) + rlm.fork_source_flags(
            args, spaths)
        example = spaths["checkpoints"] / "fork_tNNNNNN"
        bpaths = branch_paths(out_dir, spaths["trace"].stem, "fork_tNNNNNN", arms[0], 0, 1)
        br_cmd, _ = branch_command(args, cell, seed, bpaths, checkpoint=example,
                                   fork_tick=mid, arm=arms[0], replicate=0,
                                   horizon=args.horizon_replicates > 0,
                                   run_id=branch_run_id(cell, seed, "fork_tNNNNNN", arms[0], 0))
        print(f"--- {cell['condition_id']} config={cell['config']} max_ticks="
              f"{cell['max_ticks']} seeds={seeds}")
        print(f"  fork points: up to {per_source} per source, {n_points} in all")
        print(f"  branches: {n_short} short + {n_horizon} to the horizon")
        print(f"  reservation floors: source ${floor:.4f}; short branch ${short:.4f}; "
              f"horizon branch from mid-episode ${full:.4f}")
        print(f"  projected: sources ${sources_usd:.2f} + branches ${branches_usd:.2f}")
        print(f"  source command (seed {seed}):\n    {shlex.join(src_cmd)}")
        print(f"  branch command ({arms[0]}, replicate 0, fork at tick {mid} for the "
              f"example):\n    {shlex.join(br_cmd)}")
        plan["cells"].append({"condition_id": cell["condition_id"], "seeds": seeds,
                              "fork_points_max": n_points, "short_branches": n_short,
                              "horizon_branches": n_horizon,
                              "projected_sources_usd": round(sources_usd, 4),
                              "projected_branches_usd": round(branches_usd, 4),
                              "source_command": src_cmd, "branch_command": br_cmd})
    print(f"projected total (reservation floors, no contingency): "
          f"${total_sources + total_branches:.2f}")
    plan["projected_total_usd"] = round(total_sources + total_branches, 4)
    return plan


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def run(args) -> int:
    # The sources' out-dir holds the batch id, so a resumed probe keeps it.
    probe_args = copy.copy(args)
    probe_args.out_dir = Path(args.out_dir) / SOURCES
    args.batch_id = rlm.resolve_batch_id(probe_args, persist=not args.plan_only)
    try:
        cells = resolve_cells(args)
    except ValueError as exc:
        print(f"fork probe: {exc}", file=sys.stderr)
        return 2
    explicit = rlm.parse_seed_spec(args.seeds) if args.seeds not in (None, "all") else None
    seeds = rlm.stratum_seeds("llm", explicit, args.include_smoke_seed)
    if args.plan_only:
        print_plan(args, cells, seeds)
        return 0
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    by_id = {c["condition_id"]: c for c in cells}
    if args.analyze_only and args.combine:
        report = combine(args, out_dir, [Path(d) for d in args.combine.split(",") if d])
        print(json.dumps({k: report[k] for k in ("fork_points", "fork_points_passed",
                                                 "branches", "spend_usd")}))
        return 0
    if args.analyze_only:
        report = analyze(args, out_dir, by_id)
        print(json.dumps({k: report[k] for k in ("fork_points", "fork_points_passed",
                                                 "branches", "spend_usd")}))
        return 0
    rlm.apply_sim_binary_flag(args)
    simulator = rlm.resolve_simulator()
    runner = BranchRunner(args, by_id, out_dir, simulator)
    rc = 0
    if args.from_checkpoints:
        runner.scan()
    else:
        source_args = copy.copy(args)
        source_args.out_dir = out_dir / SOURCES
        source_args.plan_only = False
        stop = threading.Event()
        watcher = threading.Thread(target=watch_sources, args=(runner, stop), daemon=True)
        watcher.start()
        try:
            rc = rlm.run(source_args)
        finally:
            stop.set()
            watcher.join()
    runner.wait()
    report = analyze(args, out_dir, by_id)
    print(f"fork probe: {report['fork_points']} fork points "
          f"({report['fork_points_passed']} passed the continuation checks), "
          f"{report['branches']} branches, spend ${report['spend_usd']:.4f}", flush=True)
    failed = report["fork_points"] - report["fork_points_passed"]
    return rc or (1 if failed else 0)


def main(argv=None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    check_fork_args(parser, args)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
