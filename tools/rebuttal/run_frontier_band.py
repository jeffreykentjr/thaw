#!/usr/bin/env python3
"""Bedrock frontier-band harness (Workstream C1).

Conditions: {terra, luna} x tick rates {16, 24, 32, 40} Hz, n=10 seeds (0-9),
config route_phased, realtime async, prompt_variant="default". condition_id =
f"{model}_{rate}hz" (e.g. terra_24hz).

This runner reuses the robust per-attempt supervision, crash-recovery and
trace/result validation machinery of run_frontier_matrix (imported as
`frontier`). That module is parameterised by a small set of module-level
constants and one command builder; the band reconfigures exactly those for its
own batch (BATCH_ID, MAX_STEPS, WALL_TIMEOUT, SIMULATOR, command) inside
_configure_frontier(), which is called only from the live run path -- never at
import -- so importing this module (e.g. from tests) leaves run_frontier_matrix
untouched and its tests unaffected.

On top of that machinery the band adds:
  * a HARD cumulative-spend guardrail (--max-spend-usd) checked before every
    seed launch, with resume-safe accounting summed over written trace rows;
  * per-condition file locking (hashes the per-condition dir, not the shared
    out_dir) so distinct conditions can run concurrently;
  * an --allow-unpushed provenance path (records the exact HEAD SHA; tree must
    still be clean);
  * --resume (skip conditions/seeds already complete in summary.jsonl);
  * --plan-only / small-batch (--conditions, --seeds) selection for dry cells;
  * explicit win / loss / provider_failure accounting with provider_failure
    excluded from the win-rate denominator;
  * SHA256SUMS over all emitted artifacts.

The served-model identity gate (served_model == api_model) and the per-call
trace logging (tick_before/tick_after/inference_wall_ms/token counts -> the D1
overlay data) are inherited unchanged from the reused machinery.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import shutil
import signal
import sys
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

try:
    from tools.baselines.llm_pricing import LEGACY_FLAT, call_cost_usd
except ImportError:  # pragma: no cover - script invocation
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "baselines"))
    from llm_pricing import LEGACY_FLAT, call_cost_usd  # type: ignore

try:
    from tools.rebuttal import run_frontier_matrix as frontier
    from tools.rebuttal.common import (
        ROOT,
        find_thaw_sim,
        require_clean_head,
        sha256_file,
        write_json,
    )
except ImportError:  # pragma: no cover - script invocation
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import run_frontier_matrix as frontier
    from common import (
        ROOT,
        find_thaw_sim,
        require_clean_head,
        sha256_file,
        write_json,
    )

BAND_BATCH_ID = "frontier-band-v1"
EPISODE = "route_phased"
RATES = (16, 24, 32, 40)
# model label (used in condition_id) -> Bedrock model / served instance id.
MODELS = {
    "terra": {
        "model": "openai.gpt-5.6-terra",
        "api_model": "openai.gpt-5.6-terra",
    },
    "luna": {
        "model": "openai.gpt-5.6-luna",
        "api_model": "openai.gpt-5.6-luna",
    },
}
SEEDS = tuple(range(10))
# See MAX_STEPS justification in the module docstring / delivery notes: in
# realtime mode the sim reaches the route_phased horizon (18000 ticks) after
# horizon/tick_rate seconds of WALL time regardless of agent step count. The
# slowest rate (16 Hz) reaches horizon at 18000/16 = 1125 s. Every model call
# consumes real wall time (~2.1 s/call measured; >=~1 s structural floor for an
# ~11.8k-token Bedrock prompt), so a full-horizon 16 Hz episode makes at most
# ~1125 calls and ~536 at the measured mean. 1200 sits above even the ~1 s/call
# ceiling, so a full-horizon low-rate episode terminates on the sim horizon
# (win/loss) or the wall/latency budget -- never the action-step cap.
DEFAULT_MAX_STEPS = 1200
WALL_TIMEOUT = 3600
CONTEXT_LIMIT = 8192
AWS_PROFILE = "bedrock"
AWS_REGION = "us-east-2"
REQUEST_RETRIES = 2
REASONING_EFFORT = "low"
MAX_OUTPUT_TOKENS = 256
MANTLE_RESET_INTERVAL = 8
REQUEST_TIMEOUT = 180
CANONICAL_OUT_DIR = (ROOT / "rebuttal" / "runs" / "frontier_band_v1").resolve()

# The flat legacy basis every committed frontier-band spend figure was built
# on; sourced from the single price table so the number is defined once.
DEFAULT_PRICE_IN_PER_MTOK = LEGACY_FLAT.input_per_mtok
DEFAULT_PRICE_OUT_PER_MTOK = LEGACY_FLAT.output_per_mtok
# Conservative per-episode floor used before any episode cost has been observed
# (the running max of observed episode costs overrides it once available).
DEFAULT_EPISODE_COST_ESTIMATE_USD = 30.0

# Outcomes that are provider/infra faults rather than model performance and are
# therefore excluded from the win-rate denominator (still reported separately).
DENOMINATOR_EXCLUDED_OUTCOMES = ("provider_failure", "infrastructure_failure")


# --------------------------------------------------------------------------- #
# Condition matrix
# --------------------------------------------------------------------------- #
def band_conditions() -> list[dict]:
    """The 8 band conditions in canonical (model, rate) order."""
    conditions = []
    for label, spec in MODELS.items():
        for rate in RATES:
            conditions.append(
                {
                    "condition_id": f"{label}_{rate}hz",
                    "model_label": label,
                    "provider": "mantle",
                    "model": spec["model"],
                    "api_model": spec["api_model"],
                    "rate": rate,
                }
            )
    return conditions


def band_condition_ids() -> tuple[str, ...]:
    return tuple(c["condition_id"] for c in band_conditions())


def band_matrix(
    max_steps: int,
    *,
    paused: bool = False,
    injected_delay: float = 0.0,
) -> list[dict]:
    """All (condition x seed) run specs. 8 conditions x 10 seeds = 80 specs.

    The default (paused=False, injected_delay=0.0) is the C1 continuous
    realtime-async arm: synchronous=False, realtime=True. Two matched variants
    reuse the same machinery:
      * paused=True (C2): synchronous=True, realtime=False -- the sim is paused
        between control steps so model latency never advances the clock.
      * injected_delay>0 (C3): the continuous arm plus an additive per-response
        slow-model gap (seconds) that llm_agent sleeps before dispatching the
        tool, in realtime only. This raises the realized call-gap at FIXED model
        quality (the clean causal latency test).
    Paused and injected_delay are mutually exclusive (a sleep does not move a
    paused clock); the runner rejects the combination.
    """
    specs = []
    for condition in band_conditions():
        for seed in SEEDS:
            specs.append(
                {
                    "condition_id": condition["condition_id"],
                    "provider": "mantle",
                    "model": condition["model"],
                    "api_model": condition["api_model"],
                    "synchronous": bool(paused),
                    "realtime": not paused,
                    "injected_delay": float(injected_delay),
                    "prompt_variant": "default",
                    "config": EPISODE,
                    "tick_rate": condition["rate"],
                    "rate": condition["rate"],
                    "max_steps": max_steps,
                    "wall_timeout": WALL_TIMEOUT,
                    "context_limit": CONTEXT_LIMIT,
                    "seed": seed,
                }
            )
    return specs


def condition_specs(
    condition_id: str,
    max_steps: int,
    *,
    paused: bool = False,
    injected_delay: float = 0.0,
) -> list[dict]:
    return [
        spec
        for spec in band_matrix(
            max_steps, paused=paused, injected_delay=injected_delay
        )
        if spec["condition_id"] == condition_id
    ]


def run_id_for(spec: dict) -> str:
    return f"{BAND_BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"


def band_command(spec: dict, paths: dict[str, Path]) -> list[str]:
    """Command builder installed onto the frontier module for band runs.

    Mantle-only (terra/luna). Differs from frontier.command only in that it
    passes --request-retries 2 (capped backoff is implemented in llm_agent).

    Emits mode flags to match the spec:
      * continuous (synchronous=False, realtime=True): no mode flag -- the
        llm_agent default. This preserves the exact C1 command.
      * paused (synchronous=True, realtime=False): --synchronous --no-realtime.
      * injected_delay>0 (continuous only): --injected-delay SECONDS.
    """
    assert spec["provider"] == "mantle", "band is Bedrock/Mantle only"
    synchronous = spec["synchronous"]
    realtime = spec["realtime"]
    assert (synchronous, realtime) in {(False, True), (True, False)}, (
        f"unsupported mode (synchronous={synchronous}, realtime={realtime})"
    )
    injected_delay = float(spec.get("injected_delay", 0.0) or 0.0)
    assert injected_delay >= 0.0, "injected_delay must be non-negative"
    assert not (injected_delay > 0.0 and not realtime), (
        "injected-delay is realtime-only (a paused clock does not advance "
        "during the sleep)"
    )
    cmd = [
        str(frontier.PYTHON),
        str(frontier.AGENT),
        "--provider",
        "mantle",
        "--model",
        spec["model"],
        "--api-model",
        spec["api_model"],
        "--config",
        spec["config"],
        "--tick-rate",
        str(spec["tick_rate"]),
        "--max-steps",
        str(spec["max_steps"]),
        "--wall-timeout",
        str(spec["wall_timeout"]),
        "--context-limit",
        str(spec["context_limit"]),
        "--seed",
        str(spec["seed"]),
        "--step-log",
        str(paths["trace"]),
        "--condition-id",
        spec["condition_id"],
        "--run-id",
        run_id_for(spec),
        "--prompt-variant",
        spec["prompt_variant"],
        "--aws-profile",
        AWS_PROFILE,
        "--aws-region",
        AWS_REGION,
        "--reasoning-effort",
        REASONING_EFFORT,
        "--max-output-tokens",
        str(MAX_OUTPUT_TOKENS),
        "--mantle-reset-interval",
        str(MANTLE_RESET_INTERVAL),
        "--request-timeout",
        str(REQUEST_TIMEOUT),
        "--request-retries",
        str(REQUEST_RETRIES),
    ]
    if synchronous:
        cmd.append("--synchronous")
    if not realtime:
        cmd.append("--no-realtime")
    if injected_delay > 0.0:
        cmd.extend(["--injected-delay", repr(injected_delay)])
    return cmd


# --------------------------------------------------------------------------- #
# Spend accounting (pure, unit-tested with synthetic trace rows)
# --------------------------------------------------------------------------- #
def row_cost_usd(
    row: dict, price_in_per_mtok: float, price_out_per_mtok: float,
    *, model: str | None = None, basis: str = "legacy_flat",
) -> float:
    """USD cost of one trace row from its token counts.

    The default basis is legacy_flat with the given prices, so the committed
    frontier-band spend figures stay reproducible. With basis="bedrock_list"
    and a model id the row is priced from tools/baselines/llm_pricing.py,
    using its cached-token fields when present.
    """
    prompt = int(row.get("tokens_prompt") or 0)
    completion = int(row.get("tokens_completion") or 0)
    if basis == "legacy_flat":
        return (
            prompt / 1_000_000.0 * price_in_per_mtok
            + completion / 1_000_000.0 * price_out_per_mtok
        )
    resolved_model = model or row.get("served_model") or row.get("api_model")
    return call_cost_usd(
        resolved_model, prompt, completion,
        cached_tokens=int(row.get("tokens_cached") or 0),
        cache_write_tokens=int(row.get("tokens_cache_write") or 0),
        basis=basis,
    )


def trace_rows_cost_usd(
    rows, price_in_per_mtok: float, price_out_per_mtok: float,
    *, model: str | None = None, basis: str = "legacy_flat",
) -> float:
    return sum(
        row_cost_usd(
            row, price_in_per_mtok, price_out_per_mtok, model=model, basis=basis,
        )
        for row in rows
    )


def trace_file_cost_usd(
    path: Path, price_in_per_mtok: float, price_out_per_mtok: float,
    *, model: str | None = None, basis: str = "legacy_flat",
) -> float:
    return trace_rows_cost_usd(
        frontier.load_jsonl(path), price_in_per_mtok, price_out_per_mtok,
        model=model, basis=basis,
    )


def _trace_files(out_dir: Path):
    return sorted(out_dir.glob("*/traces/*.jsonl"))


def cumulative_spend_usd(
    out_dir: Path, price_in_per_mtok: float, price_out_per_mtok: float
) -> float:
    """Authoritative cumulative spend = sum over every written trace row."""
    return sum(
        trace_file_cost_usd(path, price_in_per_mtok, price_out_per_mtok)
        for path in _trace_files(out_dir)
    )


def observed_max_episode_cost_usd(
    out_dir: Path, price_in_per_mtok: float, price_out_per_mtok: float
) -> float:
    costs = [
        trace_file_cost_usd(path, price_in_per_mtok, price_out_per_mtok)
        for path in _trace_files(out_dir)
    ]
    return max(costs) if costs else 0.0


def next_episode_estimate_usd(observed_costs, floor) -> float:
    """Conservative one-episode estimate: never below the configured floor nor
    below the most expensive episode observed so far."""
    candidates = list(observed_costs)
    if floor is not None:
        candidates.append(float(floor))
    return max(candidates) if candidates else 0.0


def projected_would_exceed_cap(current_spend, estimate, cap) -> bool:
    """True if launching one more episode could breach the hard cap.

    Because the estimate is conservative (>= observed max, >= floor) and we
    refuse to launch whenever current + estimate > cap, realised cumulative
    spend never exceeds the cap so long as an episode does not cost more than
    the estimate.
    """
    if cap is None:
        return False
    return (current_spend + estimate) > cap


def simulate_spend_gate(episode_costs, cap, floor):
    """Replay the pre-launch spend gate over a list of episode costs.

    Returns (launched_count, realised_spend). Used by the unit tests to assert
    the cap triggers at the right point.
    """
    current = 0.0
    observed: list[float] = []
    launched = 0
    for cost in episode_costs:
        estimate = next_episode_estimate_usd(observed, floor)
        if projected_would_exceed_cap(current, estimate, cap):
            break
        launched += 1
        current += cost
        observed.append(cost)
    return launched, current


# --------------------------------------------------------------------------- #
# Win / loss / provider_failure accounting
# --------------------------------------------------------------------------- #
def last_record_per_seed(records) -> dict[tuple[str, int], dict]:
    grouped: dict[tuple[str, int], list[dict]] = {}
    for record in records:
        grouped.setdefault(
            (record["condition_id"], record["seed"]), []
        ).append(record)
    latest = {}
    for record_key, rows in grouped.items():
        latest[record_key] = max(rows, key=lambda row: row["attempt"])
    return latest


def compute_accounting(records, specs) -> dict:
    """Per-condition win/loss/provider_failure accounting.

    provider_failure and infrastructure_failure are reported but excluded from
    the win-rate denominator; seeds not yet run are excluded entirely.
    """
    latest = last_record_per_seed(records)
    counts: Counter = Counter()
    for spec in specs:
        record = latest.get((spec["condition_id"], spec["seed"]))
        outcome = record["primary_outcome"] if record else "not_run"
        counts[outcome] += 1
    wins = counts.get("win", 0)
    denominator = sum(
        value
        for outcome, value in counts.items()
        if outcome != "not_run"
        and outcome not in DENOMINATOR_EXCLUDED_OUTCOMES
    )
    win_rate = (wins / denominator) if denominator > 0 else None
    return {
        "counts": dict(counts),
        "wins": wins,
        "losses": counts.get("loss", 0),
        "provider_failure": counts.get("provider_failure", 0),
        "infrastructure_failure": counts.get("infrastructure_failure", 0),
        "not_run": counts.get("not_run", 0),
        "denominator": denominator,
        "denominator_excludes": list(DENOMINATOR_EXCLUDED_OUTCOMES),
        "win_rate": win_rate,
    }


# --------------------------------------------------------------------------- #
# Provenance / locking / artifacts
# --------------------------------------------------------------------------- #
def resolve_simulator() -> Path:
    """Locate thaw-sim via the shared helper (THAW_SIM_BINARY override,
    release build, else the debug build, then PATH); raise if unresolvable."""
    simulator = find_thaw_sim()
    if not simulator.is_file() or not os.access(simulator, os.X_OK):
        raise RuntimeError(
            f"thaw-sim binary not found or not executable: {simulator}"
        )
    return simulator


def _configure_frontier(simulator: Path, max_steps: int) -> None:
    """Reconfigure the reused run_frontier_matrix module for the band batch.

    Called only from the live run path (run_band), never at import, so tests
    importing this module do not perturb run_frontier_matrix globals.
    """
    frontier.BATCH_ID = BAND_BATCH_ID
    frontier.EPISODE = EPISODE
    frontier.MAX_STEPS = max_steps
    frontier.WALL_TIMEOUT = WALL_TIMEOUT
    frontier.CONTEXT_LIMIT = CONTEXT_LIMIT
    frontier.AWS_PROFILE = AWS_PROFILE
    frontier.AWS_REGION = AWS_REGION
    frontier.SIMULATOR = simulator
    frontier.command = band_command


@contextmanager
def band_condition_lock(condition_dir: Path):
    """Exclusive lock keyed on the PER-CONDITION dir (fixes the out_dir-level
    lock that serialised all conditions), so distinct conditions run
    concurrently while the same condition cannot be double-run."""
    identity = str(condition_dir.resolve()).encode()
    digest = hashlib.sha256(identity).hexdigest()[:20]
    lock_path = Path("/tmp") / f"thaw-frontier-band-{digest}.lock"
    handle = lock_path.open("a+")
    try:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError(
                f"another runner holds the lock for {condition_dir}"
            ) from exc
        yield
    finally:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()


def write_sha256sums(out_dir: Path) -> Path:
    lines = []
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            lines.append(f"{sha256_file(path)}  {path.relative_to(out_dir)}")
    target = out_dir / "SHA256SUMS"
    with frontier.deferred_termination_signals():
        target.write_text("\n".join(lines) + ("\n" if lines else ""))
    return target


def _provenance(git: dict, simulator: Path, args) -> dict:
    return {
        "batch_id": BAND_BATCH_ID,
        "commit": git["commit"],
        "harness_git_commit": git["commit"],
        "upstream_commit": git.get("upstream_commit"),
        "allow_unpushed": git.get("allow_unpushed", False),
        "clean_status": git.get("clean_status"),
        "episode": EPISODE,
        "realtime": not args.paused,
        "synchronous": bool(args.paused),
        "paused": bool(args.paused),
        "injected_delay_s": float(args.injected_delay),
        "prompt_variant": "default",
        "aws_profile": AWS_PROFILE,
        "aws_region": AWS_REGION,
        "simulator_path": str(simulator),
        "simulator_sha256": sha256_file(simulator),
        "max_steps": args.max_steps,
        "wall_timeout": WALL_TIMEOUT,
        "context_limit": CONTEXT_LIMIT,
        "request_retries": REQUEST_RETRIES,
        "price_in_per_mtok": args.price_in_per_mtok,
        "price_out_per_mtok": args.price_out_per_mtok,
        "max_spend_usd": args.max_spend_usd,
        "episode_cost_estimate_usd": args.episode_cost_estimate_usd,
        "runner_command": list(sys.argv),
    }


def write_condition_manifest(
    condition_dir: Path,
    condition_id: str,
    git: dict,
    simulator: Path,
    args,
    target_specs: list[dict],
    records: list[dict],
    accounting: dict,
    status: str,
    cap_hit: bool,
) -> None:
    rate = condition_specs(
        condition_id,
        args.max_steps,
        paused=args.paused,
        injected_delay=args.injected_delay,
    )[0]["tick_rate"]
    manifest = {
        **_provenance(git, simulator, args),
        "condition_id": condition_id,
        "tick_rate": rate,
        "seeds": sorted({spec["seed"] for spec in target_specs}),
        "specs": [{"run_id": run_id_for(spec), **spec} for spec in target_specs],
        "attempt_history": records,
        "accounting": accounting,
        "status": status,
        "cap_hit": cap_hit,
        "updated_at": frontier.utc_now(),
    }
    write_json(condition_dir / "manifest.json", manifest)


def write_band_manifest(
    out_dir: Path,
    git: dict,
    simulator: Path,
    args,
    conditions: list[str],
    seeds: list[int],
    per_condition_accounting: dict,
    cumulative_spend: float,
    cap_hit: bool,
    stop_reason,
    started_at: str,
) -> None:
    manifest = {
        **_provenance(git, simulator, args),
        "rates": list(RATES),
        "models": {label: spec["model"] for label, spec in MODELS.items()},
        "conditions": conditions,
        "seeds": seeds,
        "per_condition_accounting": per_condition_accounting,
        "cumulative_spend_usd": round(cumulative_spend, 6),
        "cap_hit": cap_hit,
        "stop_reason": stop_reason,
        "started_at": started_at,
        "ended_at": frontier.utc_now(),
    }
    write_json(out_dir / "manifest.json", manifest)


# --------------------------------------------------------------------------- #
# Execution
# --------------------------------------------------------------------------- #
def _reconcile_summary(summary, summary_records, records):
    """Append any recovered attempt records not yet present in summary.jsonl."""
    summarized = {
        (row["condition_id"], row["seed"], row["attempt"])
        for row in summary_records
    }
    with frontier.deferred_termination_signals():
        for row in records:
            record_key = (row["condition_id"], row["seed"], row["attempt"])
            if record_key not in summarized:
                summary.write(json.dumps(row, sort_keys=True) + "\n")
                summarized.add(record_key)
        summary.flush()
        os.fsync(summary.fileno())
    return summarized


def _run_condition_locked(
    *,
    condition_dir: Path,
    condition_id: str,
    out_dir: Path,
    seeds: list[int],
    git: dict,
    simulator: Path,
    args,
) -> dict:
    for child in ("logs", "traces", "attempts"):
        (condition_dir / child).mkdir(parents=True, exist_ok=True)

    full_specs = condition_specs(
        condition_id,
        args.max_steps,
        paused=args.paused,
        injected_delay=args.injected_delay,
    )
    target_specs = [spec for spec in full_specs if spec["seed"] in seeds]

    summary_path = condition_dir / "summary.jsonl"
    summary_records = (
        frontier.load_jsonl(summary_path) if summary_path.exists() else []
    )
    records = frontier.recover_attempt_records(condition_dir, summary_records)
    if args.resume:
        records = frontier.finalize_recovered_running(condition_dir, records)
    # Integrity of any prior artifacts (validates the served-model gate too).
    frontier.validate_recovered_records(condition_dir, records, full_specs)
    completed = set(frontier.final_complete_records(records))

    price_in = args.price_in_per_mtok
    price_out = args.price_out_per_mtok
    cap = args.max_spend_usd
    floor = args.episode_cost_estimate_usd

    cap_hit = False
    interrupted = None
    with summary_path.open("a") as summary:
        summarized = _reconcile_summary(summary, summary_records, records)
        for spec in target_specs:
            if frontier.key(spec) in completed:
                continue
            # HARD spend guardrail: refuse to launch if the projected spend
            # (authoritative current + a conservative one-episode estimate)
            # could breach the cap. Never exceed the cap.
            current = cumulative_spend_usd(out_dir, price_in, price_out)
            estimate = next_episode_estimate_usd(
                [observed_max_episode_cost_usd(out_dir, price_in, price_out)],
                floor,
            )
            if projected_would_exceed_cap(current, estimate, cap):
                cap_hit = True
                print(
                    f"SPEND CAP: stopping before {condition_id} "
                    f"seed={spec['seed']}: current=${current:.4f} + "
                    f"estimate=${estimate:.4f} > cap=${cap:.2f}",
                    flush=True,
                )
                break

            prior_attempts = [
                row for row in records if frontier.key(row) == frontier.key(spec)
            ]
            final = None
            for attempt in range(len(prior_attempts), 2):
                record = frontier.run_attempt(condition_dir, spec, attempt)
                with frontier.deferred_termination_signals():
                    records.append(record)
                    record_key = (
                        record["condition_id"],
                        record["seed"],
                        record["attempt"],
                    )
                    if record_key not in summarized:
                        summary.write(json.dumps(record, sort_keys=True) + "\n")
                        summary.flush()
                        os.fsync(summary.fileno())
                        summarized.add(record_key)
                final = record
                print(
                    f"{condition_id} seed={spec['seed']} attempt={attempt} "
                    f"status={record['status']} "
                    f"outcome={record['primary_outcome']}",
                    flush=True,
                )
                if record["interrupted_signal"] is not None:
                    interrupted = record["interrupted_signal"]
                    break
                if record["status"] != "infrastructure_failure":
                    break
            if interrupted is not None:
                break
            completed = set(frontier.final_complete_records(records))

    accounting = compute_accounting(records, target_specs)
    complete_keys = set(frontier.final_complete_records(records))
    missing = [
        frontier.key(spec)
        for spec in target_specs
        if frontier.key(spec) not in complete_keys
    ]
    if interrupted is not None:
        status = "interrupted"
    elif cap_hit:
        status = "partial_cap_hit"
    elif missing:
        status = "incomplete"
    else:
        status = "complete"
    write_condition_manifest(
        condition_dir,
        condition_id,
        git,
        simulator,
        args,
        target_specs,
        records,
        accounting,
        status,
        cap_hit,
    )
    return {
        "cap_hit": cap_hit,
        "interrupted": interrupted,
        "accounting": accounting,
        "status": status,
    }


def select_conditions(spec: str) -> list[str]:
    if spec in (None, "", "all"):
        return list(band_condition_ids())
    ids = band_condition_ids()
    chosen = []
    for token in spec.split(","):
        token = token.strip()
        if not token:
            continue
        if token not in ids:
            raise SystemExit(
                f"unknown condition {token!r}; valid: {', '.join(ids)}"
            )
        if token not in chosen:
            chosen.append(token)
    if not chosen:
        raise SystemExit("no conditions selected")
    return chosen


def select_seeds(spec: str) -> list[int]:
    if spec in (None, "", "all"):
        return list(SEEDS)
    chosen: list[int] = []
    for token in spec.split(","):
        token = token.strip()
        if not token:
            continue
        if "-" in token:
            lo, hi = token.split("-", 1)
            for value in range(int(lo), int(hi) + 1):
                if value not in chosen:
                    chosen.append(value)
        else:
            value = int(token)
            if value not in chosen:
                chosen.append(value)
    for value in chosen:
        if value not in SEEDS:
            raise SystemExit(f"seed {value} outside 0-9")
    if not chosen:
        raise SystemExit("no seeds selected")
    return sorted(chosen)


def print_plan(conditions, seeds, args) -> None:
    n_episodes = len(conditions) * len(seeds)
    floor = args.episode_cost_estimate_usd
    print("=== frontier band plan (dry run) ===")
    print(f"batch_id: {BAND_BATCH_ID}")
    print(f"out_dir: {args.out_dir.resolve()}")
    print(f"conditions ({len(conditions)}): {', '.join(conditions)}")
    print(f"seeds ({len(seeds)}): {seeds}")
    print(f"episodes: {n_episodes}")
    print(f"max_steps: {args.max_steps}")
    mode = (
        "paused (realtime=False, synchronous)"
        if args.paused
        else "realtime async"
    )
    print(
        f"mode: {mode}  injected_delay_s: {args.injected_delay}  "
        f"prompt_variant: default"
    )
    print(
        f"prices: in=${args.price_in_per_mtok}/Mtok "
        f"out=${args.price_out_per_mtok}/Mtok"
    )
    print(f"per-episode estimate floor: ${floor}")
    print(f"projected worst-case spend: ${n_episodes * floor:.2f}")
    print(f"max_spend_usd cap: {args.max_spend_usd}")


def run_band(args) -> int:
    started_at = frontier.utc_now()
    simulator = resolve_simulator()
    conditions = select_conditions(args.conditions)
    seeds = select_seeds(args.seeds)

    if args.plan_only:
        print_plan(conditions, seeds, args)
        return 0

    _configure_frontier(simulator, args.max_steps)
    git = require_clean_head(allow_unpushed=args.allow_unpushed)
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    price_in = args.price_in_per_mtok
    price_out = args.price_out_per_mtok

    per_condition_accounting: dict[str, dict] = {}
    cap_hit = False
    interrupted = None
    stop_reason = None
    for condition_id in conditions:
        condition_dir = out_dir / condition_id
        with band_condition_lock(condition_dir):
            result = _run_condition_locked(
                condition_dir=condition_dir,
                condition_id=condition_id,
                out_dir=out_dir,
                seeds=seeds,
                git=git,
                simulator=simulator,
                args=args,
            )
        per_condition_accounting[condition_id] = result["accounting"]
        if result["interrupted"] is not None:
            interrupted = result["interrupted"]
            stop_reason = "interrupted"
            break
        if result["cap_hit"]:
            cap_hit = True
            stop_reason = "max_spend_cap"
            break

    cumulative_spend = cumulative_spend_usd(out_dir, price_in, price_out)
    write_band_manifest(
        out_dir,
        git,
        simulator,
        args,
        conditions,
        seeds,
        per_condition_accounting,
        cumulative_spend,
        cap_hit,
        stop_reason,
        started_at,
    )
    write_sha256sums(out_dir)
    print(
        f"cumulative_spend=${cumulative_spend:.4f} cap_hit={cap_hit} "
        f"stop_reason={stop_reason}",
        flush=True,
    )
    if interrupted is not None:
        return 128 + int(interrupted)
    return 0


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Bedrock frontier-band harness (Workstream C1)"
    )
    parser.add_argument("--out-dir", type=Path, default=CANONICAL_OUT_DIR)
    parser.add_argument(
        "--conditions",
        default="all",
        help="Comma list of condition_ids (e.g. terra_24hz,luna_16hz) or 'all'",
    )
    parser.add_argument(
        "--seeds",
        default="all",
        help="Comma list / ranges of seeds (e.g. 0 or 0-2 or 0,3,7) or 'all'",
    )
    parser.add_argument("--resume", action="store_true")
    parser.add_argument(
        "--plan-only",
        "--dry-run",
        dest="plan_only",
        action="store_true",
        help="Print the matrix and cost projection without launching anything",
    )
    parser.add_argument(
        "--allow-unpushed",
        action="store_true",
        help="Permit an unpushed HEAD; records the exact local SHA (tree must "
        "still be clean)",
    )
    parser.add_argument("--max-steps", type=int, default=DEFAULT_MAX_STEPS)
    parser.add_argument(
        "--paused",
        action="store_true",
        help="Paused arm (C2): synchronous=True + realtime=False, so model "
        "latency never advances the sim clock. Removes latency entirely.",
    )
    parser.add_argument(
        "--injected-delay",
        type=float,
        default=0.0,
        dest="injected_delay",
        help="Additive slow-model gap in SECONDS slept after each response "
        "before tool dispatch (realtime only, C3 latency injection). Default 0.",
    )
    parser.add_argument(
        "--max-spend-usd",
        type=float,
        default=None,
        help="HARD cumulative-spend cap in USD across all trace rows",
    )
    parser.add_argument(
        "--price-in-per-mtok",
        type=float,
        default=DEFAULT_PRICE_IN_PER_MTOK,
        help="USD per million prompt tokens (default 2.5)",
    )
    parser.add_argument(
        "--price-out-per-mtok",
        type=float,
        default=DEFAULT_PRICE_OUT_PER_MTOK,
        help="USD per million completion tokens (default 10.0)",
    )
    parser.add_argument(
        "--episode-cost-estimate-usd",
        type=float,
        default=DEFAULT_EPISODE_COST_ESTIMATE_USD,
        help="Conservative per-episode cost floor for the pre-launch spend gate",
    )
    return parser


def main() -> int:
    frontier._FIRST_TERMINATION_SIGNAL = None
    parser = build_arg_parser()
    args = parser.parse_args()
    if args.max_steps <= 0:
        parser.error("--max-steps must be positive")
    if args.max_spend_usd is not None and args.max_spend_usd <= 0:
        parser.error("--max-spend-usd must be positive")
    if args.injected_delay < 0.0:
        parser.error("--injected-delay must be non-negative")
    if args.paused and args.injected_delay > 0.0:
        parser.error(
            "--paused is incompatible with --injected-delay: a sleep does not "
            "advance a paused sim clock"
        )
    previous_handlers = {}
    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        previous_handlers[signum] = signal.signal(
            signum, frontier._raise_runner_signal
        )
    try:
        return run_band(args)
    finally:
        for signum, handler in previous_handlers.items():
            signal.signal(signum, handler)


if __name__ == "__main__":
    raise SystemExit(main())
