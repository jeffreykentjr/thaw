#!/usr/bin/env python3
"""Phase-1 campaign runner: controller x level x cadence x seed survival matrix.

Workstream S5 of docs/experiments/phase1_design.md. This runner drives the
Level 0/1 x cadence matrix across the four phase-1 controllers and emits a
single summary.jsonl (one row per attempt) that the S6 analysis builder reads
per the shared harness contract. It is built on the run_frontier_band.py /
run_frontier_matrix.py patterns (subprocess RESULT_JSON parse with exactly one
match required, resume by (condition, seed, attempt) key, per-condition flock,
require_clean_head provenance plus SHA256SUMS, a hard pre-launch spend gate for
the LLM stratum, outcome normalization, and infra-only retries) but is
self-contained: it imports only the small pure provenance helpers from
tools/rebuttal/common.py and does not modify any rebuttal file.

Two strata:
  * scripted (heuristic, dp_replay): deterministic clock, cadence via the
    LatencyGate dispatch interval K. Cost is always zero.
  * llm (terra, luna via the Mantle gateway): cadence via a paused arm plus
    realtime tick-rate arms. Token counts and USD cost are summed from the
    per-episode step-log trace.

The cadence grid values (scripted K1/K2, LLM realtime tick rates f1/f2) are
TBD-by-pilot-P1. The defaults here are clearly marked placeholders and are
overridable on the command line; nothing in this file freezes them.

12x compression configs are witness-blocked (Section 4) and excluded by
default; pass --family 12x to opt in.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import fcntl
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

try:
    from tools.rebuttal.common import (
        ROOT,
        find_thaw_sim,
        require_clean_head,
        runtime_provenance,
        sha256_file,
        write_json,
    )
except ImportError:  # pragma: no cover - direct script invocation
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rebuttal"))
    from common import (  # type: ignore
        ROOT,
        find_thaw_sim,
        require_clean_head,
        runtime_provenance,
        sha256_file,
        write_json,
    )

try:
    from tools.experiments.s3_archive import (
        phase_from_batch_id,
        s3_destination_uri,
        sync_dir_to_s3,
    )
except ImportError:  # pragma: no cover - direct script invocation
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from s3_archive import (  # type: ignore
        phase_from_batch_id,
        s3_destination_uri,
        sync_dir_to_s3,
    )

# --------------------------------------------------------------------------- #
# Frozen and placeholder constants
# --------------------------------------------------------------------------- #
# v2: adds divergence covariate fields (divergence_policy, overrun_rounds,
# max_round_overrun_ticks, divergence_reasons) for dp_replay cadence arms.
# Additive only; v1 rows remain readable.
SCHEMA_VERSION = 4
DEFAULT_BATCH_ID = "phase1-level-matrix-v1"

PYTHON = Path(sys.executable)
BASELINES = (ROOT / "tools" / "baselines").resolve()
HEURISTIC_AGENT = (BASELINES / "heuristic_agent.py").resolve()
DP_REPLAY_AGENT = (BASELINES / "dp_replay_agent.py").resolve()
LLM_AGENT = (BASELINES / "llm_agent.py").resolve()

# level -> {compression family -> episode config name}
LEVEL_CONFIGS = {
    "L0": {"1x": "level0_1x", "6x": "level0_6x", "12x": "level0_12x", "6x_fast": "level0_6x_fast"},
    "L1": {"1x": "level1_1x", "6x": "level1_6x", "12x": "level1_12x", "6x_fast": "level1_6x_fast"},
}
DEFAULT_FAMILY = "1x"

# Phase-3 axis families (R2-R4): authoritative canonical-timing single-axis
# levels paired with the 1x L0 reference. The historical compressed/fast axis
# configs remain in-tree for reproduction but are not primary evidence.
AXIS_FAMILY_LEVELS = {
    "spec": [("L0", "level0_1x"), ("SPEC", "spec_1x")],
    "nonstat": [("L0", "level0_1x"), ("NONSTAT", "nonstat_1x")],
    "scale": [("L0", "level0_1x"), ("SCALE4", "scale4_1x")],
}
ALL_FAMILIES = ("1x", "6x", "12x", "6x_fast", "spec", "nonstat", "scale")


def family_levels(family: str) -> list[tuple[str, str]]:
    """(level_label, config_name) pairs for a family. The base compression
    families are L0/L1; the phase-3 axis families are the L0-fast reference
    plus their single axis level."""
    if family in AXIS_FAMILY_LEVELS:
        return list(AXIS_FAMILY_LEVELS[family])
    return [
        ("L0", LEVEL_CONFIGS["L0"][family]),
        ("L1", LEVEL_CONFIGS["L1"][family]),
    ]

SCRIPTED_CONTROLLERS = ("heuristic", "dp_replay")
LLM_CONTROLLERS = ("terra", "luna")
LLM_MODELS = {
    "terra": "openai.gpt-5.6-terra",
    "luna": "openai.gpt-5.6-luna",
}

# Authoritative 1x cadence grid. A free seed-1 pilot places the L0 transition
# between K=48 (win) and K=64 (loss); the denser lower points characterize the
# non-monotonic reactive-controller region and bracket the deployment-matched
# replay cadence in base ticks. K=1 is the latency-free arm.
DEFAULT_SCRIPTED_K_GRID = (1, 8, 16, 24, 32, 48, 64, 96)
# Deployment-matched measured-latency replay rate in base ticks per wall second.
# The paused arm is always the latency-free anchor.
DEFAULT_LLM_REPLAY_RATES = (2.0,)
# Compatibility alias for callers that still import the old constant name.
DEFAULT_LLM_RT_RATES = DEFAULT_LLM_REPLAY_RATES

# Frozen scripted jitter. Corrected 1x schedules model all action visibility
# ticks and therefore certify with zero replay tolerance; legacy schedules keep
# their historical six-tick allowance for reproduction.
JITTER_CV = 0.5
PRIMARY_OVERRUN_TOLERANCE_TICKS = 0
# Four scientists share a serial one-dispatch-per-tick command surface.  A
# batch of four process/deposit completions can therefore put the final
# scientist (4 - 1) * inventory_slots = 12 ticks past the simultaneous-round
# DP boundary without accumulating across rounds.  This is a declared replay
# abstraction allowance, not hidden timing slack; two-scientist primary levels
# continue to require exact zero-overrun replay.
SCALE4_OVERRUN_TOLERANCE_TICKS = 12
LEGACY_OVERRUN_TOLERANCE_TICKS = 6

# The DP roofline is the LATENCY-FREE optimum, certified at K=1 with the
# #197 hard gate. By default dp_replay runs only at K=1 and the heuristic
# carries the full K sweep. The earlier rationale here ("throttling it under
# a K>1 gate would starve the base") was asserted without measurement; the
# replay actually executes the schedule in order, just late, and the
# trust-review audit measures how it degrades. Use --dp-k-grid to run
# dp_replay as a cadence arm (divergence-policy report at K>1, so the true
# win/loss outcome survives and divergence counters become covariates). See
# docs/experiments/phase1_trust_review.md.
ROOFLINE_K = 1
SCRIPTED_MAX_STEPS = 40000

# Default seed sets (Section 2.2). Seed 0 is smoke/selection only and never
# enters an estimand denominator; it is opt-in via --include-smoke-seed.
DEFAULT_SCRIPTED_SEEDS = tuple(range(1, 31))
DEFAULT_LLM_SEEDS = tuple(range(1, 11))
SMOKE_SEED = 0

# LLM decoding constants (Section 4). MANTLE_RESET_INTERVAL was lowered from
# 8 to 2 after P1 calibration: at 8, the server-side conversation (via
# previous_response_id) accumulates ~3k tokens/turn to ~24k before a reset,
# ~13k median billed prompt tokens/call; resetting every 2 turns caps the
# accumulation at ~4k median (3.3x fewer prompt tokens, ~2.6x cheaper) with no
# loss of play quality (the state is fully observed each turn). The wall cap
# was raised from 360s: P1 measured ~4-6s median inference latency and the
# base economy needs ~275 servicing actions per episode regardless of
# compression, so a latency-free (paused) episode runs ~20-25 min. See
# docs/experiments/phase1_design.md Section 4 (P1 calibration).
REASONING_EFFORT = "low"
MAX_OUTPUT_TOKENS = 1024
MANTLE_RESET_INTERVAL = 8
REQUEST_TIMEOUT = 180
REQUEST_RETRIES = 2
# AWS profile for the Mantle bearer. Env override (THAW_AWS_PROFILE) keeps the
# machine-specific SSO profile out of the committed default.
AWS_PROFILE = os.environ.get("THAW_AWS_PROFILE", "bedrock")
AWS_REGION = os.environ.get("THAW_AWS_REGION", "us-east-2")
# Automatic S3 preservation of the full out-dir (tools/experiments/s3_archive).
# Opt-in by presence: with no bucket configured the push is a silent no-op, so
# CI and offline dev (no AWS creds) are unaffected. A real campaign launch sets
# THAW_S3_BUCKET and every run then self-preserves. The push reuses the AWS
# profile/region above and is always non-fatal.
DEFAULT_S3_BUCKET = os.environ.get("THAW_S3_BUCKET")
DEFAULT_S3_PREFIX = os.environ.get("THAW_S3_PREFIX", "thaw-experiments")
DEFAULT_LLM_WALL_CAP_SECONDS = 14400
# Zero disables the model-speed-coupled action cap. The simulator terminal or
# independently classified wall guard ends an episode (#270).
LLM_MAX_STEPS = 0
# Runner-side communicate() headroom above the child's own wall budget.
LLM_RUNNER_HEADROOM_SECONDS = 120
# Scripted agents have no wall flag; this is only a runner-side guard.
DEFAULT_SCRIPTED_TIMEOUT_SECONDS = 3600

# Infra-only retry cap, mirroring run_frontier_band's two-attempt supervision.
DEFAULT_MAX_ATTEMPTS = 2

# Pricing basis (Section 4): 2.50 / 10.00 USD per Mtok in/out.
DEFAULT_PRICE_IN_PER_MTOK = 2.5
DEFAULT_PRICE_OUT_PER_MTOK = 10.0
# Conservative per-episode floor for the pre-launch spend gate before any
# episode cost has been observed (pending P1/P3 calibration; the running max
# of observed episode costs overrides it once available).
DEFAULT_EPISODE_COST_ESTIMATE_USD = 2.0

RESULT_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)

# Outcomes that mark an attempt as an infra/provider exclusion (retried,
# excluded from estimand denominators). Everything else is a measurement.
INFRA_EXCLUDED_OUTCOMES = frozenset({"infrastructure_failure", "provider_failure"})

# Raw RESULT_JSON outcome -> normalized summary outcome. "incomplete" and
# "unknown" are the controllers' own no-terminal-data sentinels and map to
# the contract's "incomplete". The sim's non-endurance terminal outcomes
# ("partial", "timeout", scoring/mod.rs) are deliberately absent: phase-1
# configs are endurance-only, so seeing one means the runner is being used
# with an out-of-scope config, and normalize_outcome fails loud rather than
# silently bucketing it as a death (review finding: silent mislabel).
_OUTCOME_MAP = {
    "win": "win",
    "loss": "loss",
    "provider_error": "provider_failure",
    "max_steps_reached": "action_budget_exhausted",
    "infrastructure_error": "infrastructure_failure",
    "wall_budget_exhausted": "wall_budget_exhausted",
    "plan_divergence": "plan_divergence",
    "incomplete": "incomplete",
    "unknown": "incomplete",
}


# --------------------------------------------------------------------------- #
# Time and JSON helpers
# --------------------------------------------------------------------------- #
def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def deferred_termination_signals():
    """Block SIGINT/SIGTERM/SIGHUP around a critical write so a summary append
    or manifest write is never torn by a signal."""
    blocked = {signal.SIGINT, signal.SIGTERM, signal.SIGHUP}
    previous = signal.pthread_sigmask(signal.SIG_BLOCK, blocked)
    try:
        yield
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, previous)


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text().splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


# --------------------------------------------------------------------------- #
# Config metadata (max_ticks, tick_compression) from the episode TOML
# --------------------------------------------------------------------------- #
def config_path(config_name: str) -> Path:
    return (ROOT / "episodes" / f"{config_name}.toml").resolve()


def read_config_meta(config_name: str) -> dict:
    """Return {max_ticks, tick_compression} read straight from the episode TOML."""
    with config_path(config_name).open("rb") as handle:
        data = tomllib.load(handle)
    max_ticks = data["max_ticks"]
    if type(max_ticks) is not int or max_ticks <= 0:
        raise ValueError(f"{config_name}: invalid max_ticks {max_ticks!r}")
    params = data.get("params") or {}
    return {
        "max_ticks": max_ticks,
        "tick_compression": params.get("tick_compression"),
    }


def schedule_path(config_name: str) -> Path:
    mode = (
        "exhaustive"
        if config_name.endswith("_1x")
        else "first_feasible"
    )
    return (
        ROOT / "episodes" / "schedules"
        / f"schedule_{config_name}_{mode}.json"
    ).resolve()


def overrun_tolerance_ticks(config_name: str) -> int:
    if config_name == "scale4_1x":
        return SCALE4_OVERRUN_TOLERANCE_TICKS
    if config_name.endswith("_1x"):
        return PRIMARY_OVERRUN_TOLERANCE_TICKS
    return LEGACY_OVERRUN_TOLERANCE_TICKS


# --------------------------------------------------------------------------- #
# Cell / condition enumeration
# --------------------------------------------------------------------------- #
def scripted_cells(
    *, batch_id: str, family: str, level: str, config_name: str,
    max_ticks: int, k_grid, dp_k_grid=None, gate_scope: str = "global",
) -> list[dict]:
    cells = []
    for controller in SCRIPTED_CONTROLLERS:
        # Per-agent cadence is defined for the online heuristic. The DP
        # replay is one precomputed global schedule, so relabeling it as
        # per-agent would be a semantic error rather than an ablation.
        if gate_scope == "per_agent" and controller == "dp_replay":
            continue
        # dp_replay defaults to the latency-free roofline: K=1 only (see
        # ROOFLINE_K), independent of the sweep grid; the heuristic carries
        # the full latency sweep. --dp-k-grid overrides this to run dp_replay
        # as a measured cadence arm (divergence-policy report at K>1); the
        # K=1 roofline certification semantics are unchanged.
        if controller == "dp_replay":
            controller_k_grid = list(dp_k_grid) if dp_k_grid else [ROOFLINE_K]
        else:
            controller_k_grid = k_grid
        for k in controller_k_grid:
            arm = f"k{k}" if gate_scope == "global" else f"per_agent_k{k}"
            cells.append(
                {
                    "batch_id": batch_id,
                    "condition_id": f"{controller}_{level}_{arm}",
                    "controller": controller,
                    "stratum": "scripted",
                    "level": level,
                    "family": family,
                    "config": config_name,
                    "max_ticks": max_ticks,
                    "cadence_arm": arm,
                    "cadence_nominal": {"interval_k": int(k)},
                    "interval_k": int(k),
                    "gate_scope": gate_scope,
                }
            )
    return cells


def llm_cells(
    *, batch_id: str, family: str, level: str, config_name: str,
    max_ticks: int, rt_rates,
) -> list[dict]:
    cells = []
    for controller in LLM_CONTROLLERS:
        arms = [("paused", {"mode": "paused"}, None)]
        for index, rate in enumerate(rt_rates, start=1):
            arms.append(
                (
                    f"replay_f{index}",
                    {"mode": "latency_replay", "tick_rate": float(rate)},
                    float(rate),
                )
            )
        for arm, nominal, tick_rate in arms:
            cells.append(
                {
                    "batch_id": batch_id,
                    "condition_id": f"{controller}_{level}_{arm}",
                    "controller": controller,
                    "stratum": "llm",
                    "level": level,
                    "family": family,
                    "config": config_name,
                    "max_ticks": max_ticks,
                    "cadence_arm": arm,
                    "cadence_nominal": nominal,
                    "model": LLM_MODELS[controller],
                    "tick_rate": tick_rate,
                }
            )
    return cells


def enumerate_cells(
    *, batch_id: str, family: str, k_grid, rt_rates, dp_k_grid=None,
    gate_scope: str = "global",
) -> list[dict]:
    """Full 24-cell matrix (12 scripted, 12 llm) for one compression family.

    2 scripted controllers x 2 levels x len(k_grid) arms +
    2 llm controllers x 2 levels x (1 paused + len(rt_rates)) arms.
    """
    cells: list[dict] = []
    for level, config_name in family_levels(family):
        max_ticks = read_config_meta(config_name)["max_ticks"]
        level_scripted = scripted_cells(
                batch_id=batch_id, family=family, level=level,
                config_name=config_name, max_ticks=max_ticks, k_grid=k_grid,
                dp_k_grid=dp_k_grid, gate_scope=gate_scope,
            )
        cells.extend(level_scripted)
        if family == "spec" and level == "SPEC":
            for cell in level_scripted:
                if cell["controller"] != "heuristic":
                    continue
                v2 = dict(cell)
                v2["controller"] = "heuristic_v2"
                v2["condition_id"] = v2["condition_id"].replace(
                    "heuristic_", "heuristic_v2_", 1
                )
                cells.append(v2)
        cells.extend(
            llm_cells(
                batch_id=batch_id, family=family, level=level,
                config_name=config_name, max_ticks=max_ticks, rt_rates=rt_rates,
            )
        )
    return cells


def select_cells(cells: list[dict], conditions_filter) -> list[dict]:
    if conditions_filter in (None, "", "all"):
        return list(cells)
    valid = {cell["condition_id"] for cell in cells}
    chosen_ids: list[str] = []
    for token in conditions_filter.split(","):
        token = token.strip()
        if not token:
            continue
        if token not in valid:
            raise SystemExit(
                f"unknown condition {token!r}; valid: {', '.join(sorted(valid))}"
            )
        if token not in chosen_ids:
            chosen_ids.append(token)
    if not chosen_ids:
        raise SystemExit("no conditions selected")
    order = {cell["condition_id"]: index for index, cell in enumerate(cells)}
    return sorted(
        (cell for cell in cells if cell["condition_id"] in chosen_ids),
        key=lambda cell: order[cell["condition_id"]],
    )


def run_id_for(cell: dict, seed: int) -> str:
    return f"{cell['batch_id']}/{cell['condition_id']}/seed-{seed}"


# --------------------------------------------------------------------------- #
# Seed selection
# --------------------------------------------------------------------------- #
def parse_seed_spec(spec: str) -> list[int]:
    chosen: list[int] = []
    for token in spec.split(","):
        token = token.strip()
        if not token:
            continue
        if "-" in token and not token.startswith("-"):
            lo, hi = token.split("-", 1)
            for value in range(int(lo), int(hi) + 1):
                if value not in chosen:
                    chosen.append(value)
        else:
            value = int(token)
            if value not in chosen:
                chosen.append(value)
    return chosen


def stratum_seeds(
    stratum: str, explicit_seeds, include_smoke: bool,
) -> list[int]:
    """Seeds for a stratum. Seed 0 is only ever included with include_smoke;
    passing it explicitly without the flag is a hard error so it never lands
    silently in the main set."""
    if explicit_seeds is not None:
        base = list(explicit_seeds)
    elif stratum == "scripted":
        base = list(DEFAULT_SCRIPTED_SEEDS)
    else:
        base = list(DEFAULT_LLM_SEEDS)
    non_smoke = [s for s in base if s != SMOKE_SEED]
    if SMOKE_SEED in base and not include_smoke:
        raise SystemExit(
            f"seed {SMOKE_SEED} is smoke-only; pass --include-smoke-seed to run it"
        )
    if include_smoke:
        return [SMOKE_SEED] + non_smoke
    return non_smoke


# --------------------------------------------------------------------------- #
# Command builders (invoke each controller exactly per the harness contract)
# --------------------------------------------------------------------------- #
def build_command(
    cell: dict, seed: int, paths: dict[str, Path], *, llm_wall_cap: int,
    llm_max_steps: int = LLM_MAX_STEPS,
) -> list[str]:
    controller = cell["controller"]
    if controller in {"heuristic", "heuristic_v2"}:
        command = [
            str(PYTHON), str(HEURISTIC_AGENT),
            "--config", cell["config"],
            "--synchronous", "--no-realtime",
            "--seed", str(seed),
            "--action-interval-ticks", str(cell["interval_k"]),
            "--action-interval-jitter-cv", str(JITTER_CV),
            "--action-interval-scope", cell.get("gate_scope", "global"),
            "--max-steps", str(SCRIPTED_MAX_STEPS),
        ]
        if controller == "heuristic_v2":
            command.append("--lane-assignment")
        return command
    if controller == "dp_replay":
        return [
            str(PYTHON), str(DP_REPLAY_AGENT),
            "--config", cell["config"],
            "--synchronous", "--no-realtime",
            "--seed", str(seed),
            "--schedule", str(schedule_path(cell["config"])),
            "--overrun-tolerance-ticks",
            str(overrun_tolerance_ticks(cell["config"])),
            "--action-interval-ticks", str(cell["interval_k"]),
            "--action-interval-jitter-cv", str(JITTER_CV),
            "--max-steps", str(SCRIPTED_MAX_STEPS),
            # K=1 cells are roofline certification: keep the #197 hard gate.
            # K>1 cells are deliberate cadence ablations where late dispatch
            # is expected; keep the true win/loss outcome and emit the
            # divergence counters as covariates.
            "--divergence-policy",
            "gate" if cell["interval_k"] <= 1 else "report",
        ]
    # llm stratum (terra, luna)
    cmd = [
        str(PYTHON), str(LLM_AGENT),
        "--config", cell["config"],
        "--model", cell["model"],
        "--provider", "mantle",
        "--seed", str(seed),
    ]
    cmd += [
        "--synchronous", "--no-realtime",
        "--sync-tool-mode", "nonblocking",
    ]
    if cell["cadence_arm"].startswith("replay_"):
        cmd += ["--latency-replay-rate", str(cell["tick_rate"])]
    cmd += [
        "--reasoning-effort", REASONING_EFFORT,
        "--max-output-tokens", str(MAX_OUTPUT_TOKENS),
        "--request-retries", str(REQUEST_RETRIES),
        "--mantle-reset-interval", str(MANTLE_RESET_INTERVAL),
        "--request-timeout", str(REQUEST_TIMEOUT),
        "--aws-profile", AWS_PROFILE,
        "--aws-region", AWS_REGION,
        "--wall-timeout", str(llm_wall_cap),
        "--step-log", str(paths["trace"]),
        "--condition-id", cell["condition_id"],
        "--run-id", run_id_for(cell, seed),
        # Zero disables the action cap. A nonzero explicit override remains
        # available for smoke/debug runs and is right-censored in analysis.
        "--max-steps", str(llm_max_steps),
    ]
    return cmd


# --------------------------------------------------------------------------- #
# RESULT_JSON parse and outcome normalization
# --------------------------------------------------------------------------- #
def parse_result(output: str):
    """Return (result_dict_or_None, parse_error_or_None). Mirrors the frontier
    contract: exactly one RESULT_JSON line is required."""
    matches = RESULT_RE.findall(output)
    if len(matches) != 1:
        return None, f"expected exactly one RESULT_JSON, found {len(matches)}"
    try:
        result = json.loads(matches[0])
    except (json.JSONDecodeError, ValueError) as exc:
        return None, f"malformed RESULT_JSON: {exc}"
    if not isinstance(result, dict):
        return None, "RESULT_JSON is not an object"
    return result, None


def normalize_outcome(
    *, controller: str, result, parse_error, returncode: int,
    timed_out: bool, interrupted: bool,
) -> str:
    """Normalize an attempt to the contract outcome vocabulary.

    dp_replay's nonzero exit paired with outcome == plan_divergence is a real
    divergence label, not infra. Every other timeout / nonzero exit / parse
    failure / missing result maps to infrastructure_failure.
    """
    raw = result.get("outcome") if isinstance(result, dict) else None
    if controller == "dp_replay" and raw == "plan_divergence":
        return "plan_divergence"
    if (
        timed_out
        or interrupted
        or parse_error is not None
        or result is None
        or returncode != 0
    ):
        return "infrastructure_failure"
    if raw is None:
        return "incomplete"
    if raw not in _OUTCOME_MAP:
        raise ValueError(
            f"unmodeled terminal outcome {raw!r} from {controller}; the "
            "phase-1 analysis vocabulary does not cover it (endurance configs "
            "only). Extend _OUTCOME_MAP deliberately rather than bucketing it."
        )
    return _OUTCOME_MAP[raw]


def gate_metric(result, key):
    if not isinstance(result, dict):
        return None
    gate = result.get("gate")
    if not isinstance(gate, dict):
        return None
    value = gate.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


def gate_str(result, key):
    """Read a string-valued gate field (gap_unit, mode). Returns None if
    absent. Needed so the realized-cadence provenance (#184) -- which unit
    the realized gap is measured in, and the clock mode -- survives into the
    summary row and is available to the analysis for commensurability."""
    if not isinstance(result, dict):
        return None
    gate = result.get("gate")
    if not isinstance(gate, dict):
        return None
    value = gate.get(key)
    return value if isinstance(value, str) else None


def survival_ticks_of(result):
    if not isinstance(result, dict):
        return None
    value = result.get("survival_ticks")
    if type(value) is int and value >= 0:
        return value
    return None


# --------------------------------------------------------------------------- #
# LLM trace aggregation (tokens, served model) and cost
# --------------------------------------------------------------------------- #
def trace_token_totals(trace_path: Path):
    """Sum prompt/completion tokens and resolve the served model from a step-log
    trace. Returns (tokens_prompt, tokens_completion, served_model). Tolerant of
    a missing or partially written trace (an infra attempt may leave none)."""
    tokens_prompt = 0
    tokens_completion = 0
    served: set[str] = set()
    if not trace_path.is_file():
        return 0, 0, None
    for row in load_jsonl(trace_path):
        if not isinstance(row, dict):
            continue
        prompt = row.get("tokens_prompt")
        completion = row.get("tokens_completion")
        if type(prompt) is int and prompt >= 0:
            tokens_prompt += prompt
        if type(completion) is int and completion >= 0:
            tokens_completion += completion
        model = row.get("served_model")
        if isinstance(model, str) and model:
            served.add(model)
    served_model = served.pop() if len(served) == 1 else None
    return tokens_prompt, tokens_completion, served_model


def episode_cost_usd(
    tokens_prompt: int, tokens_completion: int,
    price_in_per_mtok: float, price_out_per_mtok: float,
) -> float:
    return (
        tokens_prompt / 1_000_000.0 * price_in_per_mtok
        + tokens_completion / 1_000_000.0 * price_out_per_mtok
    )


# --------------------------------------------------------------------------- #
# Spend gate (pure; unit-tested with synthetic rows)
# --------------------------------------------------------------------------- #
def cumulative_spend_usd(records) -> float:
    """Authoritative cumulative spend = sum of cost_usd over written rows."""
    return sum(float(row.get("cost_usd") or 0.0) for row in records)


def next_episode_estimate_usd(observed_costs, floor) -> float:
    candidates = [c for c in observed_costs if c is not None]
    if floor is not None:
        candidates.append(float(floor))
    return max(candidates) if candidates else 0.0


def projected_would_exceed_cap(current_spend, estimate, cap) -> bool:
    if cap is None:
        return False
    return (current_spend + estimate) > cap


def observed_episode_costs(records) -> list[float]:
    return [float(row["cost_usd"]) for row in records if row.get("cost_usd")]


def spend_ledger_key(cell: dict, seed: int, attempt: int) -> str:
    return (
        f"{cell['batch_id']}:{cell['condition_id']}:"
        f"seed={seed}:attempt={attempt}"
    )


def _ledger_state(rows: list[dict]) -> dict[str, dict]:
    state: dict[str, dict] = {}
    for row in rows:
        key = row.get("key")
        if isinstance(key, str):
            state[key] = row
    return state


def ledger_committed_spend_usd(rows: list[dict]) -> float:
    total = 0.0
    for row in _ledger_state(rows).values():
        if row.get("status") == "settled":
            total += float(row.get("actual_usd") or 0.0)
        else:
            total += float(row.get("reserved_usd") or 0.0)
    return total


def reserve_aggregate_spend(
    ledger_path: Path | None, *, key: str, estimate: float,
    cap: float | None,
) -> tuple[bool, float]:
    """Atomically reserve one paid attempt against a cross-campaign ledger.

    An unsettled reservation survives process failure and continues to count
    against the cap. Keys are one-shot launch tokens; reuse is refused.
    """
    if ledger_path is None:
        return True, 0.0
    ledger_path = ledger_path.resolve()
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with deferred_termination_signals():
        with ledger_path.open("a+") as handle:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                handle.seek(0)
                rows = [
                    json.loads(line)
                    for line in handle
                    if line.strip()
                ]
                state = _ledger_state(rows)
                current = ledger_committed_spend_usd(rows)
                observed_actual = max(
                    (
                        float(row.get("actual_usd") or 0.0)
                        for row in state.values()
                        if row.get("status") == "settled"
                    ),
                    default=0.0,
                )
                effective_estimate = max(float(estimate), observed_actual)
                if key in state:
                    # A prior process already launched (or completed) this
                    # paid attempt. Refuse to launch it again: an unresolved
                    # reservation must be reconciled deliberately rather than
                    # risking duplicate spend under one reservation.
                    return False, current
                if projected_would_exceed_cap(
                    current, effective_estimate, cap
                ):
                    return False, current
                handle.seek(0, os.SEEK_END)
                handle.write(json.dumps({
                    "key": key,
                    "status": "reserved",
                    "reserved_usd": effective_estimate,
                    "timestamp": utc_now(),
                }, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
                return True, current + effective_estimate
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def settle_aggregate_spend(
    ledger_path: Path | None, *, key: str, actual: float,
) -> None:
    if ledger_path is None:
        return
    ledger_path = ledger_path.resolve()
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with deferred_termination_signals():
        with ledger_path.open("a+") as handle:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                handle.seek(0)
                rows = [
                    json.loads(line)
                    for line in handle
                    if line.strip()
                ]
                previous = _ledger_state(rows).get(key)
                if (
                    previous is not None
                    and previous.get("status") == "settled"
                    and float(previous.get("actual_usd") or 0.0) == float(actual)
                ):
                    return
                handle.seek(0, os.SEEK_END)
                handle.write(json.dumps({
                    "key": key,
                    "status": "settled",
                    "actual_usd": float(actual),
                    "timestamp": utc_now(),
                }, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


# --------------------------------------------------------------------------- #
# Summary row construction (EXACTLY the contract schema fields)
# --------------------------------------------------------------------------- #
def build_summary_row(
    *, cell: dict, seed: int, attempt: int, result, parse_error,
    returncode: int, timed_out: bool, interrupted: bool, wall_seconds: float,
    tokens_prompt: int, tokens_completion: int, served_model,
    price_in_per_mtok: float, price_out_per_mtok: float,
) -> dict:
    outcome = normalize_outcome(
        controller=cell["controller"], result=result, parse_error=parse_error,
        returncode=returncode, timed_out=timed_out, interrupted=interrupted,
    )
    survival_ticks = survival_ticks_of(result)
    max_ticks = cell["max_ticks"]
    survival_fraction = (
        survival_ticks / max_ticks if survival_ticks is not None else None
    )
    is_llm = cell["stratum"] == "llm"
    cost_usd = (
        episode_cost_usd(
            tokens_prompt, tokens_completion,
            price_in_per_mtok, price_out_per_mtok,
        )
        if is_llm
        else 0.0
    )
    plan_divergence = (
        cell["controller"] == "dp_replay"
        and isinstance(result, dict)
        and result.get("outcome") == "plan_divergence"
    )
    censored = outcome in {"action_budget_exhausted", "wall_budget_exhausted"}
    if censored:
        termination_class = "right_censored"
        censor_reason = (
            "action_budget" if outcome == "action_budget_exhausted"
            else "wall_budget"
        )
    elif outcome in INFRA_EXCLUDED_OUTCOMES:
        termination_class = "infrastructure_failure"
        censor_reason = None
    else:
        termination_class = "terminal"
        censor_reason = None
    return {
        "schema_version": SCHEMA_VERSION,
        "batch_id": cell["batch_id"],
        "condition_id": cell["condition_id"],
        "controller": cell["controller"],
        "stratum": cell["stratum"],
        "level": cell["level"],
        "config": cell["config"],
        "max_ticks": max_ticks,
        "cadence_arm": cell["cadence_arm"],
        "cadence_nominal": cell["cadence_nominal"],
        "gate_scope": gate_str(result, "scope") or cell.get("gate_scope"),
        "seed": seed,
        "attempt": attempt,
        "outcome": outcome,
        "termination_class": termination_class,
        "censored": censored,
        "censor_reason": censor_reason,
        "achieved_tick": survival_ticks,
        "survival_ticks": survival_ticks,
        "survival_fraction": survival_fraction,
        "realized_mean_gap": gate_metric(result, "realized_mean_gap"),
        "realized_cv": gate_metric(result, "realized_cv"),
        "realized_dispatch_count": gate_metric(result, "realized_dispatch_count"),
        # Realized-cadence provenance (#184). gap_unit records which tick
        # counter the realized gap is measured in; cadence_mode records the
        # clock. LLM rows carry these from llm_agent's gate dict; scripted
        # rows use the LatencyGate tick gap (sim ticks) under a synchronous
        # clock. Kept so the analysis can assert commensurability instead of
        # assuming it.
        "gap_unit": gate_str(result, "gap_unit")
        or ("sim_ticks" if not is_llm else None),
        "cadence_mode": gate_str(result, "mode")
        or ("synchronous" if not is_llm else None),
        "sync_action_mode": (
            result.get("sync_action_mode") if is_llm and isinstance(result, dict)
            else None
        ),
        "latency_replay_rate": (
            result.get("latency_replay_rate") if is_llm and isinstance(result, dict)
            else None
        ),
        "latency_replay_total_ticks": (
            result.get("latency_replay_total_ticks")
            if is_llm and isinstance(result, dict) else None
        ),
        "clock_mode": (
            result.get("clock_mode") if is_llm and isinstance(result, dict)
            else "manual"
        ),
        "dispatch_mode": (
            result.get("dispatch_mode") if is_llm and isinstance(result, dict)
            else "serial_gate"
        ),
        "mantle_reset_interval": (
            result.get("mantle_reset_interval")
            if is_llm and isinstance(result, dict) else None
        ),
        "reasoning_effort": (
            result.get("reasoning_effort")
            if is_llm and isinstance(result, dict) else None
        ),
        "max_output_tokens": (
            result.get("max_output_tokens")
            if is_llm and isinstance(result, dict) else None
        ),
        "observation_char_limit": (
            result.get("observation_char_limit")
            if is_llm and isinstance(result, dict) else None
        ),
        "system_prompt_sha256": (
            result.get("system_prompt_sha256")
            if is_llm and isinstance(result, dict) else None
        ),
        "tool_schema_sha256": (
            result.get("tool_schema_sha256")
            if is_llm and isinstance(result, dict) else None
        ),
        "config_sha256": (
            result.get("config_sha256")
            if is_llm and isinstance(result, dict) else None
        ),
        "tokens_prompt": int(tokens_prompt) if is_llm else 0,
        "tokens_completion": int(tokens_completion) if is_llm else 0,
        "cost_usd": float(cost_usd),
        "plan_divergence": bool(plan_divergence),
        # Divergence covariates for dp_replay cadence arms (divergence-policy
        # report): how far the late-executed schedule drifted. None for
        # non-dp rows and for legacy summaries.
        "divergence_policy": (
            result.get("divergence_policy")
            if cell["controller"] == "dp_replay" and isinstance(result, dict)
            else None
        ),
        "overrun_rounds": (
            result.get("overrun_rounds")
            if cell["controller"] == "dp_replay" and isinstance(result, dict)
            else None
        ),
        "max_round_overrun_ticks": (
            result.get("max_round_overrun_ticks")
            if cell["controller"] == "dp_replay" and isinstance(result, dict)
            else None
        ),
        "divergence_reasons": (
            result.get("divergence_reasons")
            if cell["controller"] == "dp_replay" and isinstance(result, dict)
            else None
        ),
        "infra_excluded": outcome in INFRA_EXCLUDED_OUTCOMES,
        "wall_seconds": float(wall_seconds),
        "served_model": served_model if is_llm else None,
        "run_id": run_id_for(cell, seed),
    }


# --------------------------------------------------------------------------- #
# Subprocess execution of one attempt
# --------------------------------------------------------------------------- #
def _terminate_group(process: subprocess.Popen, grace: float = 10.0) -> None:
    try:
        pgid = os.getpgid(process.pid)
    except (ProcessLookupError, OSError):
        return
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(pgid, sig)
        except (ProcessLookupError, OSError):
            return
        try:
            process.wait(timeout=grace)
            return
        except subprocess.TimeoutExpired:
            continue


def run_controller(
    cmd: list[str], simulator: Path, run_id: str, timeout: float,
    metrics_path: Path | None = None,
):
    """Run one controller subprocess. Returns
    (output, returncode, timed_out, wall_seconds)."""
    env = os.environ.copy()
    env["THAW_SIM_BINARY"] = str(simulator)
    env["THAW_FRONTIER_RUN_ID"] = run_id
    if metrics_path is not None:
        env["THAW_METRICS_PATH"] = str(metrics_path.resolve())
    started = time.monotonic()
    process = subprocess.Popen(
        cmd, cwd=ROOT, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, start_new_session=True,
    )
    timed_out = False
    try:
        output, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        _terminate_group(process)
        try:
            output, _ = process.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            output = ""
    wall_seconds = time.monotonic() - started
    returncode = process.returncode if process.returncode is not None else -1
    return output or "", returncode, timed_out, wall_seconds


def output_paths(condition_dir: Path, cell: dict, seed: int, attempt: int):
    slug = f"{cell['condition_id']}_s{seed}_a{attempt}"
    condition_dir = condition_dir.resolve()
    return {
        "log": condition_dir / "logs" / f"{slug}.log",
        "trace": condition_dir / "traces" / f"{slug}.jsonl",
        "metrics": condition_dir / "metrics" / f"{slug}.bin",
    }


def execute_attempt(
    *, condition_dir: Path, cell: dict, seed: int, attempt: int,
    simulator: Path, args,
) -> dict:
    """Run one attempt and return its summary row (contract schema only)."""
    paths = output_paths(condition_dir, cell, seed, attempt)
    for child in ("logs", "traces", "metrics"):
        (condition_dir / child).mkdir(parents=True, exist_ok=True)
    cmd = build_command(
        cell, seed, paths, llm_wall_cap=args.llm_wall_cap_seconds,
        llm_max_steps=args.llm_max_steps,
    )
    if cell["stratum"] == "llm":
        timeout = args.llm_wall_cap_seconds + LLM_RUNNER_HEADROOM_SECONDS
    else:
        timeout = args.scripted_timeout_seconds
    output, returncode, timed_out, wall_seconds = run_controller(
        cmd, simulator, run_id_for(cell, seed), timeout,
        metrics_path=paths["metrics"],
    )
    paths["log"].write_text(output)
    result, parse_error = parse_result(output)
    if cell["stratum"] == "llm":
        tokens_prompt, tokens_completion, served_model = trace_token_totals(
            paths["trace"]
        )
    else:
        tokens_prompt, tokens_completion, served_model = 0, 0, None
    return build_summary_row(
        cell=cell, seed=seed, attempt=attempt, result=result,
        parse_error=parse_error, returncode=returncode, timed_out=timed_out,
        interrupted=False, wall_seconds=wall_seconds,
        tokens_prompt=tokens_prompt, tokens_completion=tokens_completion,
        served_model=served_model,
        price_in_per_mtok=args.price_in_per_mtok,
        price_out_per_mtok=args.price_out_per_mtok,
    )


# --------------------------------------------------------------------------- #
# Per-condition flock and summary append
# --------------------------------------------------------------------------- #
@contextmanager
def condition_lock(condition_dir: Path):
    """Exclusive lock keyed on the per-condition dir so distinct conditions run
    concurrently while the same condition cannot be double-run."""
    identity = str(condition_dir.resolve()).encode()
    digest = hashlib.sha256(identity).hexdigest()[:20]
    lock_path = Path(tempfile.gettempdir()) / f"thaw-level-matrix-{digest}.lock"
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


def append_summary_row(summary_path: Path, row: dict) -> None:
    """Append one row to the shared summary.jsonl under a cross-process file
    lock, fsynced, with termination signals deferred."""
    with deferred_termination_signals():
        with summary_path.open("a") as handle:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                handle.write(json.dumps(row, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


# --------------------------------------------------------------------------- #
# Provenance / manifest / checksums
# --------------------------------------------------------------------------- #
def resolve_simulator() -> Path:
    simulator = find_thaw_sim()
    if not simulator.is_file() or not os.access(simulator, os.X_OK):
        raise RuntimeError(
            f"thaw-sim binary not found or not executable: {simulator}"
        )
    return simulator


def s3_destination_for(args) -> str | None:
    """The s3:// URI this run's out-dir will be backed up to, or None.

    None when no bucket is configured (the push is then a no-op). The
    destination is deterministic from bucket/prefix/phase/out-dir basename, so
    it is known before the run and recorded in the manifest as provenance.
    """
    bucket = getattr(args, "s3_bucket", None)
    if not bucket:
        return None
    phase = phase_from_batch_id(args.batch_id)
    run_name = args.out_dir.resolve().name
    return s3_destination_uri(
        bucket, args.s3_prefix, phase, run_name, batch_id=args.batch_id
    )


def preserve_out_dir(args, out_dir: Path) -> bool:
    """Back the whole out-dir up to S3 (non-fatal, no-op when unconfigured).

    Reuses the runner's AWS profile/region. Returns True on a successful
    sync, False otherwise; never raises.
    """
    bucket = getattr(args, "s3_bucket", None)
    if not bucket:
        return False
    phase = phase_from_batch_id(args.batch_id)
    return sync_dir_to_s3(
        out_dir, bucket, args.s3_prefix, phase,
        profile=AWS_PROFILE, region=AWS_REGION, batch_id=args.batch_id,
    )


def build_manifest(
    *, args, cells: list[dict], scripted_seed_list, llm_seed_list,
    git: dict, simulator: Path, created: str,
) -> dict:
    compressions = {
        read_config_meta(cell["config"])["tick_compression"] for cell in cells
    }
    uniform_compression = (
        compressions.pop() if len(compressions) == 1 else None
    )
    runtime = runtime_provenance(
        simulator,
        tick_compression=uniform_compression,
    )
    levels = {cell["level"]: cell["config"] for cell in cells}
    return {
        "batch_id": args.batch_id,
        "created": created,
        "git": git,
        "runtime": runtime,
        "seed_sets": {
            "scripted": list(scripted_seed_list),
            "llm": list(llm_seed_list),
            "include_smoke_seed": bool(args.include_smoke_seed),
            "smoke_seed": SMOKE_SEED,
        },
        "cadence_grid": {
            "scripted_k_grid": list(args.scripted_k_grid),
            "scripted_gate_scope": args.scripted_gate_scope,
            "llm_arms": ["paused"] + [
                f"replay_f{i}" for i in range(1, len(args.llm_rt_rates) + 1)
            ],
            "llm_replay_rates": list(args.llm_rt_rates),
            "jitter_cv": JITTER_CV,
            "dp_k_grid": list(args.dp_k_grid) if args.dp_k_grid else None,
        },
        "controllers": {
            "scripted": list(SCRIPTED_CONTROLLERS),
            "llm": {name: LLM_MODELS[name] for name in LLM_CONTROLLERS},
        },
        "levels": levels,
        "family": args.family,
        "conditions": [cell["condition_id"] for cell in cells],
        "max_attempts": args.max_attempts,
        "overrun_tolerance_ticks": {
            config: overrun_tolerance_ticks(config)
            for config in sorted(set(levels.values()))
        },
        "llm_wall_cap_seconds": args.llm_wall_cap_seconds,
        "llm_max_steps": args.llm_max_steps,
        "scripted_workers": args.scripted_workers,
        "llm_workers": args.llm_workers,
        "spend_cap_usd": args.max_spend_usd,
        "aggregate_spend_ledger": (
            str(args.spend_ledger.resolve())
            if getattr(args, "spend_ledger", None) is not None else None
        ),
        "episode_cost_estimate_usd": args.episode_cost_estimate_usd,
        "prices": {
            "in_per_mtok": args.price_in_per_mtok,
            "out_per_mtok": args.price_out_per_mtok,
        },
        "runner_command": list(sys.argv),
        "s3_destination": s3_destination_for(args),
    }


def write_sha256sums(out_dir: Path) -> Path:
    lines = []
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            lines.append(f"{sha256_file(path)}  {path.relative_to(out_dir)}")
    target = out_dir / "SHA256SUMS"
    with deferred_termination_signals():
        target.write_text("\n".join(lines) + ("\n" if lines else ""))
    return target


def write_invocation_manifest(out_dir: Path, manifest: dict) -> Path:
    """Write the current manifest and an immutable per-invocation copy."""
    write_json(out_dir / "manifest.json", manifest)
    created = str(manifest.get("created") or utc_now())
    safe_created = re.sub(r"[^A-Za-z0-9_.-]+", "-", created).strip("-")
    history_dir = out_dir / "manifests"
    history_dir.mkdir(parents=True, exist_ok=True)
    target = history_dir / f"{safe_created}.json"
    suffix = 2
    while target.exists():
        target = history_dir / f"{safe_created}-{suffix}.json"
        suffix += 1
    write_json(target, manifest)
    return target


# --------------------------------------------------------------------------- #
# Resume-aware per-condition execution
# --------------------------------------------------------------------------- #
def seed_is_settled(seed_rows: list[dict], max_attempts: int) -> bool:
    """A (condition, seed) needs no more attempts once its latest attempt is a
    non-infra measurement, or it has exhausted the attempt budget."""
    if not seed_rows:
        return False
    latest = max(seed_rows, key=lambda row: row["attempt"])
    if latest["outcome"] not in INFRA_EXCLUDED_OUTCOMES:
        return True
    return latest["attempt"] >= max_attempts


def run_condition(
    *, cell: dict, seeds: list[int], out_dir: Path, summary_path: Path,
    simulator: Path, args,
) -> None:
    for seed in seeds:
        run_condition_seed(
            cell=cell, seed=seed, out_dir=out_dir,
            summary_path=summary_path, simulator=simulator, args=args,
        )


def run_condition_seed(
    *, cell: dict, seed: int, out_dir: Path, summary_path: Path,
    simulator: Path, args,
) -> None:
    """Run one (condition, seed) to a settled state (win/loss/capability
    failure, or the infra-retry cap). Factored out of run_condition so the
    LLM stratum can interleave conditions seed-major (#192): the per-condition
    flock is taken per seed, so a paused and a realtime arm for the same seed
    run back-to-back in wall-clock time, keeping provider drift from aliasing
    onto the paired paused-vs-realtime contrast."""
    condition_dir = out_dir / cell["condition_id"]
    condition_dir.mkdir(parents=True, exist_ok=True)
    with condition_lock(condition_dir):
        while True:
            # Re-read the shared summary so resume, retry accounting and the
            # spend total all reflect what is actually on disk (robust to a
            # concurrent condition writing the same file).
            existing = load_jsonl(summary_path)
            seed_rows = [
                row for row in existing
                if row["condition_id"] == cell["condition_id"]
                and row["seed"] == seed
            ]
            if seed_is_settled(seed_rows, args.max_attempts):
                break
            next_attempt = (
                max((row["attempt"] for row in seed_rows), default=0) + 1
            )
            if next_attempt > args.max_attempts:
                break
            if cell["stratum"] == "llm":
                current = cumulative_spend_usd(existing)
                estimate = next_episode_estimate_usd(
                    observed_episode_costs(existing),
                    args.episode_cost_estimate_usd,
                )
                ledger_key = spend_ledger_key(cell, seed, next_attempt)
                allowed, aggregate_committed = reserve_aggregate_spend(
                    getattr(args, "spend_ledger", None),
                    key=ledger_key, estimate=estimate, cap=args.max_spend_usd,
                )
                local_blocked = (
                    getattr(args, "spend_ledger", None) is None
                    and projected_would_exceed_cap(
                        current, estimate, args.max_spend_usd
                    )
                )
                if local_blocked or not allowed:
                    if not allowed:
                        current = aggregate_committed
                    print(
                        f"SPEND CAP: stopping before {cell['condition_id']} "
                        f"seed={seed}: current=${current:.4f} + "
                        f"estimate=${estimate:.4f} > "
                        f"cap=${args.max_spend_usd:.2f}",
                        flush=True,
                    )
                    raise SpendCapReached()
            row = execute_attempt(
                condition_dir=condition_dir, cell=cell, seed=seed,
                attempt=next_attempt, simulator=simulator, args=args,
            )
            append_summary_row(summary_path, row)
            if cell["stratum"] == "llm":
                settle_aggregate_spend(
                    getattr(args, "spend_ledger", None),
                    key=ledger_key, actual=float(row["cost_usd"]),
                )
            print(
                f"{cell['condition_id']} seed={seed} "
                f"attempt={next_attempt} outcome={row['outcome']} "
                f"S={row['survival_fraction']}",
                flush=True,
            )
            if not row["infra_excluded"]:
                break
            if next_attempt >= args.max_attempts:
                break


class SpendCapReached(Exception):
    pass


# --------------------------------------------------------------------------- #
# Plan-only rendering
# --------------------------------------------------------------------------- #
def print_plan(
    cells: list[dict], scripted_seed_list, llm_seed_list, args,
) -> None:
    print("=== phase-1 level matrix plan (dry run) ===")
    print(f"batch_id: {args.batch_id}")
    print(f"out_dir: {args.out_dir.resolve()}")
    print(f"family: {args.family}")
    print(f"scripted K grid (pending P1): {list(args.scripted_k_grid)}")
    print(f"scripted gate scope: {args.scripted_gate_scope}")
    print(f"llm latency-replay rates: {list(args.llm_rt_rates)}")
    print(
        f"scripted seeds ({len(scripted_seed_list)}): {scripted_seed_list}"
    )
    print(f"llm seeds ({len(llm_seed_list)}): {llm_seed_list}")
    print(f"include_smoke_seed: {args.include_smoke_seed}")
    print(f"max_attempts (infra-only retry): {args.max_attempts}")
    print(
        f"workers: scripted={args.scripted_workers} llm={args.llm_workers}"
    )
    print(
        f"prices: in=${args.price_in_per_mtok}/Mtok "
        f"out=${args.price_out_per_mtok}/Mtok  "
        f"spend_cap: {args.max_spend_usd}"
    )
    scripted = [c for c in cells if c["stratum"] == "scripted"]
    llm = [c for c in cells if c["stratum"] == "llm"]
    print(f"cells: {len(cells)} ({len(scripted)} scripted, {len(llm)} llm)")
    n_scripted_ep = len(scripted) * len(scripted_seed_list)
    n_llm_ep = len(llm) * len(llm_seed_list)
    print(
        f"episodes (attempt 1): {n_scripted_ep + n_llm_ep} "
        f"({n_scripted_ep} scripted, {n_llm_ep} llm)"
    )
    print("--- cells ---")
    for cell in cells:
        n_seeds = (
            len(scripted_seed_list)
            if cell["stratum"] == "scripted"
            else len(llm_seed_list)
        )
        print(
            f"  {cell['condition_id']:28s} stratum={cell['stratum']:8s} "
            f"level={cell['level']} config={cell['config']:12s} "
            f"arm={cell['cadence_arm']:7s} nominal={cell['cadence_nominal']} "
            f"max_ticks={cell['max_ticks']} seeds={n_seeds}"
        )


# --------------------------------------------------------------------------- #
# Top-level run
# --------------------------------------------------------------------------- #
def run(args) -> int:
    all_cells = enumerate_cells(
        batch_id=args.batch_id, family=args.family,
        k_grid=args.scripted_k_grid, rt_rates=args.llm_rt_rates,
        dp_k_grid=args.dp_k_grid, gate_scope=args.scripted_gate_scope,
    )
    cells = select_cells(all_cells, args.conditions)

    explicit_seeds = (
        parse_seed_spec(args.seeds) if args.seeds not in (None, "all") else None
    )
    scripted_seed_list = stratum_seeds(
        "scripted", explicit_seeds, args.include_smoke_seed
    )
    llm_seed_list = stratum_seeds(
        "llm", explicit_seeds, args.include_smoke_seed
    )

    if args.plan_only:
        print_plan(cells, scripted_seed_list, llm_seed_list, args)
        return 0

    simulator = resolve_simulator()
    git = require_clean_head(allow_unpushed=args.allow_unpushed)
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / "summary.jsonl"
    summary_path.touch()

    created = args.created or utc_now()
    manifest = build_manifest(
        args=args, cells=cells,
        scripted_seed_list=scripted_seed_list, llm_seed_list=llm_seed_list,
        git=git, simulator=simulator, created=created,
    )
    write_invocation_manifest(out_dir, manifest)

    scripted_cells = [c for c in cells if c["stratum"] == "scripted"]
    llm_cells = [c for c in cells if c["stratum"] == "llm"]

    cap_hit = False
    try:
        # Scripted stratum is deterministic given seed (no wall-clock
        # dependence), so condition-major parallelism is safe.
        if args.scripted_workers == 1:
            for cell in scripted_cells:
                run_condition(
                    cell=cell, seeds=scripted_seed_list, out_dir=out_dir,
                    summary_path=summary_path, simulator=simulator, args=args,
                )
        else:
            with concurrent.futures.ThreadPoolExecutor(
                max_workers=args.scripted_workers
            ) as executor:
                futures = [
                    executor.submit(
                        run_condition,
                        cell=cell,
                        seeds=scripted_seed_list,
                        out_dir=out_dir,
                        summary_path=summary_path,
                        simulator=simulator,
                        args=args,
                    )
                    for cell in scripted_cells
                ]
                for future in concurrent.futures.as_completed(futures):
                    future.result()
        # LLM stratum is interleaved seed-major (#192, design 2.2): for each
        # seed, every LLM condition's attempts run before advancing to the
        # next seed, so a seed's paused and realtime arms are adjacent in
        # wall-clock time and provider-side drift cannot be aliased onto the
        # seed-paired paused-vs-realtime contrast. Condition order within a
        # seed is fixed for reproducibility.
        for seed in llm_seed_list:
            if args.llm_workers == 1:
                for cell in llm_cells:
                    run_condition_seed(
                        cell=cell, seed=seed, out_dir=out_dir,
                        summary_path=summary_path, simulator=simulator, args=args,
                    )
                continue
            seed_cap_hit = False
            with concurrent.futures.ThreadPoolExecutor(
                max_workers=args.llm_workers
            ) as executor:
                futures = [
                    executor.submit(
                        run_condition_seed,
                        cell=cell,
                        seed=seed,
                        out_dir=out_dir,
                        summary_path=summary_path,
                        simulator=simulator,
                        args=args,
                    )
                    for cell in llm_cells
                ]
                for future in concurrent.futures.as_completed(futures):
                    try:
                        future.result()
                    except SpendCapReached:
                        seed_cap_hit = True
            if seed_cap_hit:
                raise SpendCapReached()
    except SpendCapReached:
        cap_hit = True
    finally:
        # Finalize and preserve what the run produced even if it hit the spend
        # cap or stopped early. The S3 push is non-fatal and a no-op unless a
        # bucket is configured (opt-in by presence).
        write_sha256sums(out_dir)
        preserve_out_dir(args, out_dir)

    cumulative = cumulative_spend_usd(load_jsonl(summary_path))
    print(
        f"done: cumulative_spend=${cumulative:.4f} cap_hit={cap_hit}",
        flush=True,
    )
    return 0


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _positive_int_list(spec: str) -> tuple[int, ...]:
    values = tuple(int(token) for token in spec.split(",") if token.strip())
    if not values or any(v < 0 for v in values):
        raise argparse.ArgumentTypeError(f"invalid non-negative int list: {spec!r}")
    return values


def _positive_float_list(spec: str) -> tuple[float, ...]:
    values = tuple(float(token) for token in spec.split(",") if token.strip())
    if not values or any(v <= 0 for v in values):
        raise argparse.ArgumentTypeError(f"invalid positive float list: {spec!r}")
    return values


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Phase-1 campaign runner: controller x level x cadence x seed "
            "survival matrix (docs/experiments/phase1_design.md, S5)."
        )
    )
    parser.add_argument(
        "--out-dir", type=Path, required=True,
        help="Output root; holds summary.jsonl, manifest.json, SHA256SUMS.",
    )
    parser.add_argument("--batch-id", default=DEFAULT_BATCH_ID)
    parser.add_argument(
        "--family", choices=ALL_FAMILIES, default=DEFAULT_FAMILY,
        help="Compression family. 12x is witness-blocked (Section 4) and "
        "opt-in only. 6x_fast is the cadence-fair family (movement x3, "
        "phase 2). spec/nonstat/scale are the phase-3 axis families "
        "(R2/R3/R4): the L0-fast reference paired with the axis level "
        "(spec_6x_fast / nonstat_6x_fast / scale4_6x_fast).",
    )
    parser.add_argument(
        "--conditions", default="all",
        help="Comma list of condition_ids (e.g. heuristic_L0_k1) or 'all'.",
    )
    parser.add_argument(
        "--seeds", default="all",
        help="Comma list / ranges applied to BOTH strata (e.g. 1-10). 'all' "
        "uses the per-stratum defaults (scripted 1-30, llm 1-10). Seed 0 "
        "requires --include-smoke-seed.",
    )
    parser.add_argument(
        "--include-smoke-seed", action="store_true",
        help="Prepend smoke seed 0. It is tagged by seed value and excluded "
        "from every estimand denominator by the analysis.",
    )
    parser.add_argument(
        "--scripted-k-grid", type=_positive_int_list,
        default=DEFAULT_SCRIPTED_K_GRID,
        help="Scripted LatencyGate dispatch intervals (PLACEHOLDER pending P1; "
        f"default {list(DEFAULT_SCRIPTED_K_GRID)}).",
    )
    parser.add_argument(
        "--scripted-gate-scope", choices=("global", "per_agent"),
        default="global",
        help="Scope of the heuristic cadence gate (default global). The "
        "per_agent arm keeps an independent gate for every agent and omits "
        "dp_replay, whose schedule is global.",
    )
    parser.add_argument(
        "--llm-replay-rates", "--llm-rt-rates",
        dest="llm_rt_rates",
        type=_positive_float_list,
        default=DEFAULT_LLM_REPLAY_RATES,
        help="Measured-latency replay rates in base ticks/second "
        f"(default {list(DEFAULT_LLM_REPLAY_RATES)}). The paused arm is always added.",
    )
    parser.add_argument(
        "--max-attempts", type=int, default=DEFAULT_MAX_ATTEMPTS,
        help="Attempt cap per (condition, seed); retries are infra-only.",
    )
    parser.add_argument(
        "--llm-wall-cap-seconds", type=int,
        default=DEFAULT_LLM_WALL_CAP_SECONDS,
        help="Per-LLM-episode wall cap passed as --wall-timeout (default "
        f"{DEFAULT_LLM_WALL_CAP_SECONDS}). Derivation: realtime wall = "
        "horizon / tick_rate (3000/2.0 = 1500s); paused wall = servicing "
        "calls x inference latency (~275 x ~5s = ~1400s, P1). The default "
        "covers both with headroom.",
    )
    parser.add_argument(
        "--llm-max-steps", type=int, default=LLM_MAX_STEPS,
        help="Per-LLM-episode step cap (default "
        f"{LLM_MAX_STEPS}). Raise for the cadence-fair fast family, whose "
        "tighter realized gap needs ~560-610 dispatches to reach the "
        "horizon (use 800); too low a cap censors winning episodes short.",
    )
    parser.add_argument(
        "--dp-k-grid", type=_positive_int_list, default=None,
        help="Run dp_replay at these LatencyGate intervals instead of the "
        "roofline-only default (K=1). K>1 dp cells run with "
        "--divergence-policy report: the true win/loss outcome is kept and "
        "divergence counters become covariates, since late dispatch is the "
        "point of the ablation. K=1 keeps the #197 hard gate.",
    )
    parser.add_argument(
        "--scripted-timeout-seconds", type=int,
        default=DEFAULT_SCRIPTED_TIMEOUT_SECONDS,
        help="Runner-side communicate() guard for scripted episodes.",
    )
    parser.add_argument(
        "--scripted-workers", type=int, default=1,
        help="Number of scripted conditions to run concurrently. Default 1.",
    )
    parser.add_argument(
        "--llm-workers", type=int, default=1,
        help="Number of LLM conditions to run concurrently within each seed. "
        "Seed-major ordering and the aggregate spend ledger are preserved. "
        "Default 1.",
    )
    parser.add_argument(
        "--max-spend-usd", type=float, default=None,
        help="HARD cumulative-spend cap in USD for the LLM stratum "
        "(corrected-campaign aggregate cap: 1500). Default: no cap.",
    )
    parser.add_argument(
        "--spend-ledger", type=Path, default=None,
        help="Shared append-only spend ledger. When provided, reservations and "
        "actual costs from every campaign using this file count against "
        "--max-spend-usd atomically. Unsettled reservations remain charged "
        "after interruption.",
    )
    parser.add_argument(
        "--price-in-per-mtok", type=float, default=DEFAULT_PRICE_IN_PER_MTOK,
    )
    parser.add_argument(
        "--price-out-per-mtok", type=float, default=DEFAULT_PRICE_OUT_PER_MTOK,
    )
    parser.add_argument(
        "--episode-cost-estimate-usd", type=float,
        default=DEFAULT_EPISODE_COST_ESTIMATE_USD,
        help="Conservative per-episode floor for the pre-launch spend gate.",
    )
    parser.add_argument(
        "--allow-unpushed", action="store_true",
        help="Permit an unpushed HEAD; records the exact local SHA (tree must "
        "still be clean).",
    )
    parser.add_argument(
        "--plan-only", "--dry-run", dest="plan_only", action="store_true",
        help="Print every cell with resolved settings and exit.",
    )
    parser.add_argument(
        "--created", default=None,
        help="Override the manifest 'created' timestamp (determinism/testing).",
    )
    parser.add_argument(
        "--s3-bucket", default=DEFAULT_S3_BUCKET,
        help="S3 bucket for automatic out-dir preservation at the end of a run "
        "(default from env THAW_S3_BUCKET, else disabled). When unset the push "
        "is a silent no-op; when set, each run self-preserves the full out-dir "
        "to s3://<bucket>/<prefix>/<phase>/<run-dir-name>/ via `aws s3 sync`. "
        "The push is always non-fatal.",
    )
    parser.add_argument(
        "--s3-prefix", default=DEFAULT_S3_PREFIX,
        help="Key prefix under the S3 bucket (default from env THAW_S3_PREFIX, "
        f"else {DEFAULT_S3_PREFIX!r}). The phase segment (phase1/phase2/misc) is "
        "derived from --batch-id and appended after this prefix.",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()
    if args.max_attempts < 1:
        parser.error("--max-attempts must be >= 1")
    if args.max_spend_usd is not None and args.max_spend_usd <= 0:
        parser.error("--max-spend-usd must be positive")
    if args.llm_wall_cap_seconds <= 0:
        parser.error("--llm-wall-cap-seconds must be positive")
    if args.scripted_workers < 1:
        parser.error("--scripted-workers must be >= 1")
    if args.llm_workers < 1:
        parser.error("--llm-workers must be >= 1")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
