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
from dataclasses import dataclass
import signal
import shutil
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

try:
    from tools.experiments.episode_metrics import summarize_episode
except ImportError:  # pragma: no cover - direct script invocation
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from episode_metrics import summarize_episode  # type: ignore

try:
    from tools.baselines.llm_pricing import (
        DEFAULT_PRICING_BASIS,
        LEGACY_FLAT,
        PRICING_BASES,
        call_cost_usd,
        price_for,
    )
    from tools.baselines.llm_providers import (
        CACHE_MODES,
        CONVERSATION_MODES,
        CONVERSE_EFFORT_SEMANTICS,
        CONVERSE_ENDPOINT_HOST,
        JEV_BASE_URL,
        REASONING_REPLAY_MODES,
        SUMMARY_MAX_OUTPUT_TOKENS,
        base_url_host,
    )
except ImportError:  # pragma: no cover - direct script invocation
    sys.path.insert(0, str((Path(__file__).resolve().parents[1] / "baselines")))
    from llm_pricing import (  # type: ignore
        DEFAULT_PRICING_BASIS,
        LEGACY_FLAT,
        PRICING_BASES,
        call_cost_usd,
        price_for,
    )
    from llm_providers import (  # type: ignore
        CACHE_MODES,
        CONVERSATION_MODES,
        CONVERSE_EFFORT_SEMANTICS,
        CONVERSE_ENDPOINT_HOST,
        JEV_BASE_URL,
        REASONING_REPLAY_MODES,
        SUMMARY_MAX_OUTPUT_TOKENS,
        base_url_host,
    )
try:
    from tools.baselines.llm_providers import COMPACTION_MODES
except ImportError:  # pragma: no cover
    from llm_providers import COMPACTION_MODES  # type: ignore

# --------------------------------------------------------------------------- #
# Frozen and placeholder constants
# --------------------------------------------------------------------------- #
# v2: adds divergence covariate fields (divergence_policy, overrun_rounds,
# max_round_overrun_ticks, divergence_reasons) for dp_replay cadence arms.
# Additive only; v1 rows remain readable.
# v5: adds cache-aware cost fields (tokens_cached, tokens_cache_write,
# pricing_basis, cost_usd_legacy_flat) and the conversation/cache mode of the
# LLM instrument. cost_usd follows the run's pricing basis; the legacy flat
# figure is carried alongside for comparability with v4 ledgers.
# v8 (additive, 2026-09-04): summary_max_output_tokens, the output cap of the
# compaction summary call (--llm-summary-max-output-tokens; None on scripted
# rows). max_output_tokens, already a column, now follows
# --llm-max-output-tokens. The version is not bumped: the prereg pins
# instrument.schema_version at 8 and every existing reader tolerates an extra
# key.
SCHEMA_VERSION = 8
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
    # Economy gradient: the 1x L0 reference plus six canonical-timing stems
    # that step the economy past L1 (m120 to m140) with two b50 variants, and
    # three supply-scaled stems (drains x m with every resource node's stock
    # and regen x s) that step past the 1.41 stock ceiling; the stems are
    # documented with their configs. Every stem ends in _1x, so schedule_path
    # resolves its exhaustive schedule and the replay tolerance is the
    # primary zero. Labels must stay free of "_" so condition ids such as
    # terra_E133B50_replay_f3 keep the controller_level_arm shape.
    "econ": [
        ("L0", "level0_1x"),
        ("E120", "econ_m120_1x"),
        ("E128", "econ_m128_1x"),
        ("E133", "econ_m133_1x"),
        ("E140", "econ_m140_1x"),
        ("E120B50", "econ_m120_b50_1x"),
        ("E133B50", "econ_m133_b50_1x"),
        ("E180S150", "econ_m180_s150_1x"),
        ("E200S200", "econ_m200_s200_1x"),
        ("E160S130B50", "econ_m160_s130_b50_1x"),
    ],
    # Environment-property conditions on the econ_m133_b50_1x base (drains
    # x1.333, buffer_max 50). These add DEADLINES the stationary economy
    # cannot: THAW ramps the subsystem drain multiplier to ~1.485 over the
    # episode and unlocks the zone 5/6 nodes at requires_thaw_level 0.5;
    # FLOOD drops three temporary route-only power-lane floods (route 4,
    # ticks 5000/9500/14000) that freeze an in-transit agent until the water
    # recedes. thaw_econ133_1x is DP-certified (schedule + K=1 witness +
    # K=24 roofline at gap ~40) and heuristic-holdable to K=8; flood_econ133_1x
    # is heuristic-witnessed to K=16 but has no round-based DP schedule (the
    # freeze cost is the #57/#97 DP gap), so its cells are LLM/heuristic only,
    # never dp_replay. The thaw_econ133_lock_1x variant is UNSOUND (no
    # controller reaches the horizon) and is deliberately NOT registered.
    "env": [
        ("THAW", "thaw_econ133_1x"),
        ("FLOOD", "flood_econ133_1x"),
        # Harder sibling of FLOOD: floods the direct power link (route 3) with a
        # z0->z5->z3 bypass added, so the whole power lane pays a 2.5x detour each
        # flood. terra paused-ceiling condition. Retuned 2026-09-05 (flood dur
        # 2500->2200) to a clean flood-family witness: commit-window+ratio
        # heuristic wins K=1 and K=2 (18000), loses K=4 (12463); reactive loses
        # K=1. NO DP certificate (the DP flood model is unreliable). Witness
        # evidence: rebuttal/runs/floodr3_witness_v1/.
        ("FLOODR3", "flood_r3bypass_1x"),
    ],
    # Latency-stress: a SHORT-service-loop config (gather 3 / process 5 /
    # movement 9.0, from level0_6x_fast) whose holdable dispatch gap (~8.8) is
    # BELOW the LLM's realized 8-16Hz latency dose (~12-55 ticks/turn), so the
    # clock-as-adversary effect is fatal here where it is not on the slow 1x
    # conditions. Uses a DEFENSIBLE tick_compression 3 (not the fast family's
    # 12) with non-bankable buffer_max 30; exhaustive-DP-certified, dp_replay
    # K=1 gate witness. terra survives paused, degrades under 8/16Hz replay.
    "latency": [
        ("LATSTRESS", "latstress_1x"),
        # Held-out latency-SHORT falsification sibling of LATSTRESS: same short
        # service loop but movement_speed 9->24 (shorter loop) plus power drain
        # 0.03936->0.048, certified to a LOWER holdable (6, vs LATSTRESS's ~9;
        # heuristic commit-window+ratio). Tests that the latency survival cliff
        # tracks the per-config certificate: an LLM whose dose crosses 6 should
        # fail here at a cadence where it survives LATSTRESS. Exhaustive-DP-
        # certified, dp_replay K=1 gate witness at strict tolerance.
        ("LATSHORT", "latshort_1x"),
    ],
}
ALL_FAMILIES = ("1x", "6x", "12x", "6x_fast", "spec", "nonstat", "scale", "econ", "env", "latency")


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
# non-monotonic reactive-controller region and bracket the 2 Hz measured-latency
# replay cadence in base ticks (a modeling choice, not a deployment match; see
# DEFAULT_LLM_REPLAY_RATES and timing_correction.md #275). K=1 is the
# latency-free arm.
DEFAULT_SCRIPTED_K_GRID = (1, 8, 16, 24, 32, 48, 64, 96)
# Measured-latency replay rate: base ticks advanced per wall second of provider
# latency. 2 Hz is the standing modeling choice (#275). It is NOT justified by
# matching a live deployment: the OpenReward path is deprecated and not
# canonical, so there is no deployment to match. The decision record and
# rationale are in docs/experiments/timing_correction.md. The completed pre-#274
# stratum was billed at 3 Hz and is analyzed separately, never pooled with 2 Hz
# rows. The paused arm is always the latency-free anchor.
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
DEFAULT_LLM_SEEDS = tuple(range(1, 13))
SMOKE_SEED = 0

# LLM decoding constants. These are the corrected-campaign values and are NOT
# the preregistered Section 4 constants; both reversals are recorded as
# amendments in docs/experiments/phase1_design.md (A9, A10). History:
# - MANTLE_RESET_INTERVAL: P1 calibration lowered it 8 -> 2 for cost (at 8 the
#   server-side conversation via previous_response_id accumulates ~3k
#   tokens/turn to ~24k before a reset, ~13k median billed prompt tokens/call;
#   at 2, ~4k median). The corrected campaign RESTORED it to 8: resetting every
#   2 turns collapses effective memory to a ~2-call window, so the run measures
#   single-shot decisions rather than agentic play (#272), defeating the
#   benchmark's purpose. The added prompt-token cost is accepted and bounded by
#   the spend cap. Reset-8 is not yet validated by a memory-cadence ablation;
#   scope planning-bottleneck claims to this one cadence until it is.
# - MAX_OUTPUT_TOKENS: raised from the P1 value of 256 to 1024 because 256
#   truncated Terra's reasoning mid-tool-call, logged as no_tool_call at the
#   cost of a step (#250).
REASONING_EFFORT = "low"
REASONING_EFFORT_LEVELS = ("none", "low", "medium", "high")
MAX_OUTPUT_TOKENS = 1024
MANTLE_RESET_INTERVAL = 8
REQUEST_TIMEOUT = 180
REQUEST_RETRIES = 2
# Per-request timeout under the local provider: a 120k-token prefill after a
# compaction on a local GPU can exceed the Bedrock instrument's 180 s, and
# every retry re-sends the whole prefix. Overridable with
# --llm-request-timeout; recorded in the manifest.
LOCAL_REQUEST_TIMEOUT = 600
# AWS profile for the Mantle bearer. There is no committed default: the
# machine-specific SSO profile comes from THAW_AWS_PROFILE, and preflight_aws
# refuses to launch paid cells when it is unset or its credentials do not
# resolve (a bad profile otherwise fails only at the first provider call,
# after the sim has booted, and is misfiled as an infra failure).
AWS_PROFILE = os.environ.get("THAW_AWS_PROFILE") or None
AWS_REGION = os.environ.get("THAW_AWS_REGION", "us-east-2")
# Automatic S3 preservation of the full out-dir (tools/experiments/s3_archive).
# Opt-in by presence: with no bucket configured the push is a silent no-op, so
# CI and offline dev (no AWS creds) are unaffected. A real campaign launch sets
# THAW_S3_BUCKET and every run then self-preserves. The push profile is
# THAW_S3_PROFILE if set, else the Bedrock THAW_AWS_PROFILE -- the two often
# differ (a narrow Bedrock-only credential cannot write S3), so set
# THAW_S3_PROFILE to an identity with s3:PutObject on the bucket. Always
# non-fatal.
DEFAULT_S3_BUCKET = os.environ.get("THAW_S3_BUCKET")
DEFAULT_S3_PREFIX = os.environ.get("THAW_S3_PREFIX", "thaw-experiments")
S3_PROFILE = os.environ.get("THAW_S3_PROFILE") or AWS_PROFILE
DEFAULT_LLM_WALL_CAP_SECONDS = 14400
# Per-episode wall cap under the local provider unless --llm-wall-cap-seconds
# is passed: a thinking model at high effort on a local GPU can spend tens of
# seconds per turn, and a replay episode surviving to the horizon bills
# 18000 / 2 = 9000 s of that latency on top of the decode time itself. 12 h.
# Recorded in the manifest; the Bedrock default above is unchanged.
LOCAL_LLM_WALL_CAP_SECONDS = 43200
# Zero disables the model-speed-coupled action cap. The simulator terminal or
# independently classified wall guard ends an episode (#270).
LLM_MAX_STEPS = 0
# Runner-side communicate() headroom above the child's own wall budget.
LLM_RUNNER_HEADROOM_SECONDS = 120
# Scripted agents have no wall flag; this is only a runner-side guard.
DEFAULT_SCRIPTED_TIMEOUT_SECONDS = 3600

# Infra-only retry cap, mirroring run_frontier_band's two-attempt supervision.
DEFAULT_MAX_ATTEMPTS = 2

# Pricing. Every ledger figure committed before schema 5 was modeled on a flat
# 2.50 / 10.00 USD per Mtok basis (llm_pricing.LEGACY_FLAT). The default basis
# is now the per-model Bedrock list price table with cache-read and cache-write
# terms (llm_pricing.PRICES; PRICING_BASES and DEFAULT_PRICING_BASIS are
# imported from there). --price-in-per-mtok / --price-out-per-mtok remain as
# legacy overrides: passing either forces the legacy_flat basis with those
# numbers. Both bases are recorded in every row (cost_usd, cost_usd_legacy_flat).
DEFAULT_PRICE_IN_PER_MTOK = LEGACY_FLAT.input_per_mtok
DEFAULT_PRICE_OUT_PER_MTOK = LEGACY_FLAT.output_per_mtok
# LLM instrument selection. Mode vocabularies are imported from llm_providers.
# The defaults are the Amendment 1 instrument (rebuttal/reset8_2hz_rerun_
# preregistration.md, in force 2026-09-02): stateless conversation mode with
# explicit cache annotations, reasoning items replayed by id, and the constant
# mechanics JSON block in the system prompt. tools/experiments/prereg.py pins
# these values and run() refuses to launch paid cells when the code diverges
# from the preregistration (--allow-prereg-divergence for probes). The fake
# provider runs the whole loop (real sim, trace, summary, ledger) for USD 0.
# "local" is the Phase A provider (docs/experiments/campaign_plan_of_record.md
# section 3): the same MantleProvider and the same stateless instrument, sent to
# an OpenAI-compatible Responses server (LM Studio) at --llm-base-url with a
# static key. No AWS, zero-cost pricing, the prereg gate records divergences
# but does not refuse the launch, and the spend cap is not consulted.
LLM_PROVIDERS = ("mantle", "fake", "local", "converse", "jev")
DEFAULT_LLM_PROVIDER = "mantle"
# TypeSafe 'Jev' typed-judgment controller. Like the local/converse probe
# paths it is a labelled provider (roles renamed with --llm-local-labels, cell
# carries the served model id). It prices under bedrock_list from the jev-latest
# row in llm_pricing.PRICES (owner-confirmed 0.042/Mtok input, output free);
# TypeSafe returns no cost in its API response, so the cost columns are modeled
# from token counts. The key is read from TYPESAFE_API_KEY by the child agent,
# never passed on the command line.
DEFAULT_JEV_MODEL = "jev-latest"
# The native bedrock-runtime Converse instrument for open-weights models
# (docs/experiments/bedrock_converse_instrument.md). Unlike local, these calls
# are billed (bedrock_list pricing with the model's price row), but this is a
# calibration probe path: the prereg gate records the new-provider/new-model
# divergences without refusing the launch, exactly as the local path does, and
# a converse launch still runs the AWS credential preflight. The default model
# is the released open-weights target; override with --llm-converse-model.
DEFAULT_CONVERSE_MODEL = "nvidia.nemotron-super-3-120b"
DEFAULT_LOCAL_BASE_URL = os.environ.get(
    "THAW_LM_STUDIO_BASE_URL", "http://localhost:1234/v1"
)
LOCAL_LATENCY_SEMANTICS = (
    "replay dose is the local GPU's measured latency; Phase A latency is "
    "never compared to Phase B"
)
# LM Studio maps reasoning effort low, medium and high onto the model's
# reasoning switch ("on"); only none differs ("off"). Recorded in the
# manifest so local rows are never read as a four-point effort curve. See
# docs/experiments/local_serving_parity.md, "Effort and output cap".
LOCAL_EFFORT_SEMANTICS = "lm_studio_on_off"
# Jev is a typed-judgment model with no reasoning-effort axis: it is evaluated
# at a single setting and the effort flag reaching it is ignored. Recorded so
# jev rows are never read as an effort curve or as one of the two existing
# effort blocks (graded / off_on).
JEV_EFFORT_SEMANTICS = "typed_judgment_none"
DEFAULT_CONVERSATION_MODE = "stateless"
DEFAULT_CACHE_MODE = "explicit"
DEFAULT_REASONING_REPLAY = "by_id"
# Context compaction (Amendment 2 part 2): the conversation is compacted by
# token budget, not every N turns. "turns" keeps the legacy 8-turn reset for
# the windows ablation. The budget must stay well under the 272K token tier at
# which Bedrock doubles the per-token price.
DEFAULT_COMPACTION_MODE = "tokens"
DEFAULT_CONTEXT_BUDGET_TOKENS = 120000
DEFAULT_MECHANICS_IN_SYSTEM_PROMPT = True
DEFAULT_FAKE_LATENCY_MS = 0.0
# Projection abort: after every settle, the remaining planned LLM episodes of
# conditions that already have an observed cost are priced at their
# per-condition maximum; the run stops when committed plus that projection
# exceeds the cap times this factor. Conditions with no observation yet are
# reported at the floor but never drive the abort (the floor is a guess).
DEFAULT_PROJECTION_ABORT_FACTOR = 1.5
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
    # #277: a core-observation overflow is excluded (no valid survival) but is
    # NOT infra: it is deterministic in the sim state, so it must not be retried
    # (retrying replays the same breach) and must not inflate the infra fraction.
    "observation_contract_overflow": "observation_contract_overflow",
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


def config_has_flood(config_name: str) -> bool:
    """True when the episode TOML schedules at least one flood disaster.

    Used to gate the flood strategy hint (llm_agent --flood-rules on) so the
    system prompt stays byte-identical for non-flood configs while a flood
    config tells the model that routes can flood mid-episode and freeze an
    in-transit agent. Any [[disasters]] entry with effect.type == "flood".
    """
    try:
        with config_path(config_name).open("rb") as handle:
            data = tomllib.load(handle)
    except FileNotFoundError:
        return False
    for entry in data.get("disasters", []) or []:
        effect = entry.get("effect") or {}
        if str(effect.get("type", "")).lower() == "flood":
            return True
    return False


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


INJECTED_ARM = "injected"


def llm_cells(
    *, batch_id: str, family: str, level: str, config_name: str,
    max_ticks: int, rt_rates, injected_latency_file=None,
) -> list[dict]:
    """LLM cells for one level: paused, one replay arm per rate, and, only
    when a draw file is supplied, the injected-latency arm (Amendment 1, B5)
    on the replay clock of the first rate. The arm name must not start with
    "rt" or "replay_" so the analyzer never treats it as the replay arm."""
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
        if injected_latency_file is not None and rt_rates:
            rate = float(rt_rates[0])
            arms.append(
                (
                    INJECTED_ARM,
                    {"mode": "injected_latency", "tick_rate": rate},
                    rate,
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
    gate_scope: str = "global", injected_latency_file=None,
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
                injected_latency_file=injected_latency_file,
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
    llm_provider: str = DEFAULT_LLM_PROVIDER,
    conversation_mode: str = DEFAULT_CONVERSATION_MODE,
    cache_mode: str = DEFAULT_CACHE_MODE,
    reasoning_replay: str = DEFAULT_REASONING_REPLAY,
    mechanics_in_system_prompt: bool = DEFAULT_MECHANICS_IN_SYSTEM_PROMPT,
    fake_latency_ms: float = DEFAULT_FAKE_LATENCY_MS,
    injected_latency_file=None,
    reset_interval: int = MANTLE_RESET_INTERVAL,
    reasoning_effort: str = REASONING_EFFORT,
    compaction_mode: str = DEFAULT_COMPACTION_MODE,
    context_budget_tokens: int = DEFAULT_CONTEXT_BUDGET_TOKENS,
    local_base_url: str | None = None,
    local_model: str | None = None,
    local_model_luna: str | None = None,
    send_prompt_cache_key: bool = False,
    request_timeout: int = REQUEST_TIMEOUT,
    max_output_tokens: int = MAX_OUTPUT_TOKENS,
    summary_max_output_tokens: int = SUMMARY_MAX_OUTPUT_TOKENS,
    jev_route_retarget_mode: str = "never",
    jev_policy: str = "api",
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
    local = llm_provider == "local"
    converse = llm_provider == "converse"
    if local:
        # The model assignment follows the internal role (terra or luna);
        # cell["controller"] may carry a --llm-local-labels label instead.
        role = cell.get("role") or controller
        model = local_model_for(role, local_model, local_model_luna)
        if not model:
            raise ValueError("provider local requires --llm-local-model")
        # Explicit cache annotations are Bedrock-specific; a local server gets
        # the plain input array and reports whatever cache fields it has.
        if cache_mode == "explicit":
            cache_mode = "implicit"
    else:
        model = cell["model"]
    if converse:
        if not model:
            raise ValueError("provider converse requires a resolved model id")
        # The native Converse instrument has no Responses cache annotations.
        cache_mode = "off"
    cmd = [
        str(PYTHON), str(LLM_AGENT),
        "--config", cell["config"],
        "--model", model,
        "--provider", "mantle" if local else llm_provider,
        "--seed", str(seed),
    ]
    if local:
        cmd += [
            "--mantle-endpoint", "openai-compatible",
            "--mantle-base-url", str(local_base_url or DEFAULT_LOCAL_BASE_URL),
        ]
        if send_prompt_cache_key:
            cmd.append("--mantle-send-prompt-cache-key")
    if converse:
        cmd += ["--converse-model", model]
    if llm_provider == "jev":
        cmd += [
            "--jev-route-retarget-mode", jev_route_retarget_mode,
            "--jev-policy", jev_policy,
        ]
    cmd += [
        "--synchronous", "--no-realtime",
        "--sync-tool-mode", "nonblocking",
    ]
    if cell["cadence_arm"].startswith("replay_"):
        cmd += ["--latency-replay-rate", str(cell["tick_rate"])]
    elif cell["cadence_arm"] == INJECTED_ARM:
        if injected_latency_file is None:
            raise ValueError(
                "injected arm requires --llm-injected-latency-file"
            )
        cmd += [
            "--latency-replay-rate", str(cell["tick_rate"]),
            "--injected-latency-file", str(injected_latency_file),
            "--injected-latency-seed", str(seed),
        ]
    cmd += [
        "--reasoning-effort", reasoning_effort,
        "--max-output-tokens", str(int(max_output_tokens)),
        "--mantle-summary-max-output-tokens", str(int(summary_max_output_tokens)),
        "--request-retries", str(REQUEST_RETRIES),
        "--mantle-reset-interval", str(reset_interval),
        "--mantle-compaction-mode", compaction_mode,
        "--mantle-context-budget", str(context_budget_tokens),
        "--mantle-conversation-mode", conversation_mode,
        "--mantle-cache-mode", cache_mode,
        "--mantle-reasoning-replay", reasoning_replay,
        (
            "--mechanics-in-system-prompt" if mechanics_in_system_prompt
            else "--no-mechanics-in-system-prompt"
        ),
        "--flood-rules", "on" if config_has_flood(cell["config"]) else "off",
        "--request-timeout", str(int(request_timeout)),
    ]
    if AWS_PROFILE and not local:
        cmd += ["--aws-profile", AWS_PROFILE]
    cmd += [
        "--aws-region", AWS_REGION,
        "--wall-timeout", str(llm_wall_cap),
        "--step-log", str(paths["trace"]),
        "--condition-id", cell["condition_id"],
        "--run-id", run_id_for(cell, seed),
        # Zero disables the action cap. A nonzero explicit override remains
        # available for smoke/debug runs and is right-censored in analysis.
        "--max-steps", str(llm_max_steps),
    ]
    if llm_provider == "fake":
        cmd += ["--fake-latency-ms", str(float(fake_latency_ms))]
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
@dataclass(frozen=True)
class TraceTokenTotals:
    prompt: int = 0
    completion: int = 0
    cached: int = 0
    cache_write: int = 0
    served_model: str | None = None


def _nonneg_int(value) -> int:
    return value if type(value) is int and value >= 0 else 0


def trace_token_totals(trace_path: Path) -> TraceTokenTotals:
    """Sum prompt/completion/cached/cache-write tokens and resolve the served
    model from a step-log trace. Tolerant of a missing or partially written
    trace (an infra attempt may leave none) and of pre-cache traces that carry
    no cached fields (they count as zero)."""
    prompt = completion = cached = cache_write = 0
    served: set[str] = set()
    if not trace_path.is_file():
        return TraceTokenTotals()
    for row in load_jsonl(trace_path):
        if not isinstance(row, dict):
            continue
        prompt += _nonneg_int(row.get("tokens_prompt"))
        completion += _nonneg_int(row.get("tokens_completion"))
        cached += _nonneg_int(row.get("tokens_cached"))
        cache_write += _nonneg_int(row.get("tokens_cache_write"))
        model = row.get("served_model")
        if isinstance(model, str) and model:
            served.add(model)
    served_model = served.pop() if len(served) == 1 else None
    return TraceTokenTotals(prompt, completion, cached, cache_write, served_model)


@dataclass(frozen=True)
class PricingSpec:
    """Resolved pricing basis for a run. legacy_flat with explicit prices is
    the pre-schema-5 model; bedrock_list prices each model from
    llm_pricing.PRICES with cache-aware terms."""
    basis: str = DEFAULT_PRICING_BASIS
    price_in_per_mtok: float = DEFAULT_PRICE_IN_PER_MTOK
    price_out_per_mtok: float = DEFAULT_PRICE_OUT_PER_MTOK


DEFAULT_PRICING = PricingSpec()


def resolve_pricing(args) -> PricingSpec:
    """Passing either legacy price flag (even with the legacy default value)
    forces the legacy_flat basis with those numbers, so old invocations keep
    producing the numbers they always did. The flags default to None so
    "passed" is distinguishable from "equal to the default"."""
    raw_in = getattr(args, "price_in_per_mtok", None)
    raw_out = getattr(args, "price_out_per_mtok", None)
    basis = getattr(args, "pricing", None) or (
        "local" if is_local_provider(args)
        else DEFAULT_PRICING_BASIS
    )
    if raw_in is not None or raw_out is not None:
        basis = "legacy_flat"
    price_in = float(raw_in) if raw_in is not None else DEFAULT_PRICE_IN_PER_MTOK
    price_out = float(raw_out) if raw_out is not None else DEFAULT_PRICE_OUT_PER_MTOK
    return PricingSpec(basis=basis, price_in_per_mtok=price_in, price_out_per_mtok=price_out)


def legacy_flat_cost_usd(
    tokens_prompt: int, tokens_completion: int,
    price_in_per_mtok: float = DEFAULT_PRICE_IN_PER_MTOK,
    price_out_per_mtok: float = DEFAULT_PRICE_OUT_PER_MTOK,
) -> float:
    return (
        tokens_prompt / 1_000_000.0 * price_in_per_mtok
        + tokens_completion / 1_000_000.0 * price_out_per_mtok
    )


def episode_cost_usd(
    model: str, tokens_prompt: int, tokens_completion: int,
    tokens_cached: int = 0, tokens_cache_write: int = 0,
    *, pricing: PricingSpec = DEFAULT_PRICING,
) -> float:
    if pricing.basis == "legacy_flat":
        return legacy_flat_cost_usd(
            tokens_prompt, tokens_completion,
            pricing.price_in_per_mtok, pricing.price_out_per_mtok,
        )
    return call_cost_usd(
        model, tokens_prompt, tokens_completion,
        cached_tokens=tokens_cached, cache_write_tokens=tokens_cache_write,
        basis=pricing.basis,
    )


def manifest_prices(pricing: PricingSpec, extra_models: tuple = ()) -> dict:
    per_model = {}
    models = dict(LLM_MODELS)
    for model in extra_models:
        if model:
            models[str(model)] = str(model)
    for name, model in models.items():
        if pricing.basis == "legacy_flat":
            price = type(LEGACY_FLAT)(
                pricing.price_in_per_mtok, pricing.price_out_per_mtok,
                pricing.price_in_per_mtok, pricing.price_in_per_mtok,
            )
        else:
            price = price_for(model, pricing.basis)
        per_model[model] = {
            "input_per_mtok": price.input_per_mtok,
            "output_per_mtok": price.output_per_mtok,
            "cache_read_per_mtok": price.cache_read_per_mtok,
            "cache_write_per_mtok": price.cache_write_per_mtok,
        }
    return {"basis": pricing.basis, "per_model": per_model}


# --------------------------------------------------------------------------- #
# Spend gate (pure; unit-tested with synthetic rows)
# --------------------------------------------------------------------------- #
def cumulative_spend_usd(records) -> float:
    """Authoritative cumulative spend = sum of cost_usd over written rows."""
    return sum(float(row.get("cost_usd") or 0.0) for row in records)


def episode_cost_estimate_arg(args) -> float:
    """The scalar --episode-cost-estimate-usd. The parser default is None so
    an explicit pass is distinguishable from the constant (the same pattern
    as the legacy price flags); None resolves to the constant here."""
    value = getattr(args, "episode_cost_estimate_usd", None)
    return DEFAULT_EPISODE_COST_ESTIMATE_USD if value is None else float(value)


def prereg_episode_cost_estimates(args) -> dict[str, float]:
    """Preregistered per-episode estimates keyed by condition id for the
    selected --prereg; empty when none is selected or it cannot be loaded."""
    name = getattr(args, "prereg", None)
    if not name:
        return {}
    try:
        module = _prereg_module()
        prereg = module.PREREGS.get(name)
        if prereg is None:
            return {}
        return {str(k): float(v) for k, v in module.episode_cost_estimates(prereg).items()}
    except Exception:  # pragma: no cover - the floor must never block a launch
        return {}


def episode_cost_floor(args, condition_id: str) -> float:
    """Reservation floor for a condition: the preregistered per-episode
    estimate when the prereg names the condition, else the scalar
    --episode-cost-estimate-usd."""
    if resolve_pricing(args).basis == "local":
        return 0.0
    estimates = prereg_episode_cost_estimates(args)
    if condition_id in estimates:
        return estimates[condition_id]
    return episode_cost_estimate_arg(args)


def unpriced_paid_conditions(args, cells, llm_seed_list) -> list[str]:
    """LLM condition ids that are about to launch against the paid provider
    with no preregistered per-episode estimate while --episode-cost-estimate-usd
    was not passed. Their reservation floor would silently fall back to the
    2.0 USD constant under a replay episode that costs about 100 USD, so
    run() refuses the launch until the operator states a figure. Empty for
    the fake and local providers, when no LLM episode is planned, or when
    the flag was passed explicitly."""
    if not needs_aws_preflight(args, cells, llm_seed_list):
        return []
    if getattr(args, "episode_cost_estimate_usd", None) is not None:
        return []
    estimates = prereg_episode_cost_estimates(args)
    return sorted({
        cell["condition_id"] for cell in cells
        if cell["stratum"] == "llm" and cell["condition_id"] not in estimates
    })


def next_episode_estimate_usd(observed_costs, floor) -> float:
    candidates = [c for c in observed_costs if c is not None]
    if floor is not None:
        candidates.append(float(floor))
    return max(candidates) if candidates else 0.0


def projected_would_exceed_cap(current_spend, estimate, cap) -> bool:
    if cap is None:
        return False
    return (current_spend + estimate) > cap


def observed_episode_costs(records, condition_id: str | None = None) -> list[float]:
    """Observed episode costs, optionally restricted to one condition. The
    per-condition restriction is what keeps a cheap paused cell from being
    reserved at the price of the costliest replay episode ever settled."""
    return [
        float(row["cost_usd"]) for row in records
        if row.get("cost_usd")
        and (condition_id is None or row.get("condition_id") == condition_id)
    ]


def spend_ledger_key(cell: dict, seed: int, attempt: int) -> str:
    return (
        f"{cell['batch_id']}:{cell['condition_id']}:"
        f"seed={seed}:attempt={attempt}"
    )


_LEDGER_KEY_RE = re.compile(r"^(?P<batch>[^:]+):(?P<condition>[^:]+):seed=(?P<seed>\d+):attempt=(?P<attempt>\d+)$")


def ledger_key_condition(key) -> str | None:
    """condition_id embedded in a ledger key, or None for keys that do not
    follow the batch:condition:seed=N:attempt=M format."""
    if not isinstance(key, str):
        return None
    match = _LEDGER_KEY_RE.match(key)
    return match.group("condition") if match else None


def ledger_condition_max_actual(rows: list[dict], key: str) -> float:
    """Largest settled actual for ledger keys sharing the condition of `key`.
    Keys that do not parse fall back to the campaign-wide maximum."""
    condition = ledger_key_condition(key)
    best = 0.0
    for row_key, row in _ledger_state(rows).items():
        if row.get("status") != "settled":
            continue
        if condition is not None and ledger_key_condition(row_key) != condition:
            continue
        best = max(best, float(row.get("actual_usd") or 0.0))
    return best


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
                observed_actual = ledger_condition_max_actual(rows, key)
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
    tokens_cached: int = 0, tokens_cache_write: int = 0,
    pricing: PricingSpec = DEFAULT_PRICING,
    episode: dict | None = None,
) -> dict:
    """Build one summary row.

    ``episode`` is the flat dict from episode_metrics.summarize_episode
    (deposits from the sim metrics log, turn accounting and latency from the
    trace); when None every episode column is None.
    """
    episode = dict(episode or {})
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
    if is_llm:
        model = cell.get("model") or LLM_MODELS.get(cell["controller"])
        if model is None:
            raise ValueError(
                f"LLM cell {cell.get('condition_id')!r} has no model id; "
                "cannot price it"
            )
        cost_usd = episode_cost_usd(
            model, tokens_prompt, tokens_completion,
            tokens_cached, tokens_cache_write, pricing=pricing,
        )
        cost_usd_legacy_flat = legacy_flat_cost_usd(tokens_prompt, tokens_completion)
    else:
        cost_usd = 0.0
        cost_usd_legacy_flat = 0.0
    plan_divergence = (
        cell["controller"] == "dp_replay"
        and isinstance(result, dict)
        and result.get("outcome") == "plan_divergence"
    )
    censored = outcome in {"action_budget_exhausted", "wall_budget_exhausted"}
    # Amendment (docs/experiments/harness_fixes_2026_09_10.md): a terminal
    # row advanced by more than TERMINAL_LATENCY_FAULT_TICKS replay ticks with
    # no model output behind them is a provider fault billed to the clock,
    # so the episode is classed with the infra failures (and excluded) even
    # though the sim recorded a death. The outcome column keeps the sim's
    # word; termination_class, censor_reason and infra_excluded carry the
    # classification.
    latency_fault = bool(episode.get("terminal_latency_fault"))
    infra_excluded = outcome in INFRA_EXCLUDED_OUTCOMES or latency_fault
    if censored:
        termination_class = "right_censored"
        censor_reason = (
            "action_budget" if outcome == "action_budget_exhausted"
            else "wall_budget"
        )
    elif outcome in INFRA_EXCLUDED_OUTCOMES:
        termination_class = "infrastructure_failure"
        censor_reason = None
    elif latency_fault:
        termination_class = "infrastructure_failure"
        censor_reason = "terminal_latency_fault"
    else:
        termination_class = "terminal"
        censor_reason = None
    def result_field(key):
        return result.get(key) if isinstance(result, dict) else None

    def llm_result_field(key):
        return result.get(key) if is_llm and isinstance(result, dict) else None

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
        # schema 8: context compaction settings and counters (Amendment 2 part 2)
        "compaction_mode": (
            result.get("compaction_mode")
            if is_llm and isinstance(result, dict) else None
        ),
        "context_budget_tokens": (
            result.get("context_budget_tokens")
            if is_llm and isinstance(result, dict) else None
        ),
        "max_output_tokens": (
            result.get("max_output_tokens")
            if is_llm and isinstance(result, dict) else None
        ),
        # Output cap of the compaction summary call (additive within schema 8).
        "summary_max_output_tokens": llm_result_field("summary_max_output_tokens"),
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
        "conversation_mode": (
            result.get("conversation_mode")
            if is_llm and isinstance(result, dict) else None
        ),
        "cache_mode": (
            result.get("cache_mode")
            if is_llm and isinstance(result, dict) else None
        ),
        "mechanics_in_system_prompt": (
            result.get("mechanics_in_system_prompt")
            if is_llm and isinstance(result, dict) else None
        ),
        "tokens_prompt": int(tokens_prompt) if is_llm else 0,
        "tokens_completion": int(tokens_completion) if is_llm else 0,
        "tokens_cached": int(tokens_cached) if is_llm else 0,
        "tokens_cache_write": int(tokens_cache_write) if is_llm else 0,
        "pricing_basis": pricing.basis if is_llm else None,
        "cost_usd": float(cost_usd),
        "cost_usd_legacy_flat": float(cost_usd_legacy_flat),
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
        "infra_excluded": infra_excluded,
        "wall_seconds": float(wall_seconds),
        "served_model": served_model if is_llm else None,
        "run_id": run_id_for(cell, seed),
        # Outcome and behavior (schema 6). The sim's EpisodeScore fields ride
        # in RESULT_JSON for every controller; the LLM loop adds its own
        # counters. Deposits and turn accounting come from episode_metrics.
        "mean_throughput": result_field("mean_throughput"),
        "peak_throughput": result_field("peak_throughput"),
        "throughput_stability": result_field("throughput_stability"),
        "total_reward": result_field("total_reward"),
        "steps": result_field("steps"),
        "energy_efficiency": result_field("energy_efficiency"),
        "output_cap_retries": llm_result_field("output_cap_retries"),
        "injected_latency_sha256": llm_result_field("injected_latency_sha256"),
        "injected_latency_n": llm_result_field("injected_latency_n"),
        "injected_latency_seed": llm_result_field("injected_latency_seed"),
        "observation_sections_dropped": llm_result_field(
            "observation_sections_dropped"
        ),
        "compaction_count": llm_result_field("compaction_count"),
        "compaction_tokens_prompt": llm_result_field("compaction_tokens_prompt"),
        "compaction_tokens_completion": llm_result_field("compaction_tokens_completion"),
        "compaction_summary_failures": llm_result_field("compaction_summary_failures"),
        "compactions": episode.get("compactions"),
        "deposits_total": episode.get("deposits_total"),
        "deposits_by_2000": episode.get("deposits_by_2000"),
        "deposits_by_4000": episode.get("deposits_by_4000"),
        "deposits_by_8000": episode.get("deposits_by_8000"),
        "deposits_trace_total": episode.get("deposits_trace_total"),
        "decision_turns": episode.get("decision_turns"),
        "dispatch_turns": episode.get("dispatch_turns"),
        "clock_turns": episode.get("clock_turns"),
        "decision_efficiency": episode.get("decision_efficiency"),
        "latency_p50_ms": episode.get("latency_p50_ms"),
        "latency_p95_ms": episode.get("latency_p95_ms"),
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
        llm_provider=getattr(args, "llm_provider", DEFAULT_LLM_PROVIDER),
        reasoning_effort=getattr(args, "llm_reasoning_effort", REASONING_EFFORT),
        conversation_mode=getattr(
            args, "llm_conversation_mode", DEFAULT_CONVERSATION_MODE
        ),
        cache_mode=getattr(args, "llm_cache_mode", DEFAULT_CACHE_MODE),
        reasoning_replay=getattr(
            args, "llm_reasoning_replay", DEFAULT_REASONING_REPLAY
        ),
        mechanics_in_system_prompt=mechanics_flag(args),
        fake_latency_ms=getattr(args, "fake_latency_ms", DEFAULT_FAKE_LATENCY_MS),
        injected_latency_file=getattr(args, "llm_injected_latency_file", None),
        reset_interval=getattr(args, "llm_reset_interval", MANTLE_RESET_INTERVAL),
        compaction_mode=getattr(args, "llm_compaction_mode", DEFAULT_COMPACTION_MODE),
        context_budget_tokens=getattr(
            args, "llm_context_budget", DEFAULT_CONTEXT_BUDGET_TOKENS
        ),
        local_base_url=getattr(args, "llm_base_url", None),
        local_model=getattr(args, "llm_local_model", None),
        local_model_luna=getattr(args, "llm_local_model_luna", None),
        send_prompt_cache_key=bool(getattr(args, "llm_send_prompt_cache_key", False)),
        request_timeout=resolve_request_timeout(args),
        max_output_tokens=resolve_max_output_tokens(args),
        summary_max_output_tokens=resolve_summary_max_output_tokens(args),
        jev_route_retarget_mode=getattr(
            args, "llm_jev_route_retarget_mode", "never"
        ),
        jev_policy=getattr(args, "llm_jev_policy", "api"),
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
        totals = trace_token_totals(paths["trace"])
    else:
        totals = TraceTokenTotals()
    # Scripted controllers write no trace; the sim still writes the metrics
    # log, so deposits come through and the trace-derived columns stay None.
    episode = summarize_episode(
        paths["trace"] if paths["trace"].is_file() else None,
        paths["metrics"],
    )
    return build_summary_row(
        cell=cell, seed=seed, attempt=attempt, result=result,
        parse_error=parse_error, returncode=returncode, timed_out=timed_out,
        interrupted=False, wall_seconds=wall_seconds,
        tokens_prompt=totals.prompt, tokens_completion=totals.completion,
        served_model=totals.served_model,
        tokens_cached=totals.cached, tokens_cache_write=totals.cache_write,
        pricing=resolve_pricing(args), episode=episode,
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
        profile=S3_PROFILE, region=AWS_REGION, batch_id=args.batch_id,
    )


def manifest_prereg_block(args) -> dict | None:
    name = getattr(args, "prereg", "amendment1")
    if not name:
        return None
    module = _prereg_module()
    prereg = module.PREREGS.get(name)
    return module.as_manifest_block(prereg) if prereg else None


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
            ] + (
                [INJECTED_ARM]
                if getattr(args, "llm_injected_latency_file", None) else []
            ),
            "llm_replay_rates": list(args.llm_rt_rates),
            "llm_injected_latency_file": (
                str(args.llm_injected_latency_file)
                if getattr(args, "llm_injected_latency_file", None) else None
            ),
            "llm_injected_latency_sha256": (
                sha256_file(Path(args.llm_injected_latency_file))
                if getattr(args, "llm_injected_latency_file", None)
                and Path(args.llm_injected_latency_file).is_file() else None
            ),
            "jitter_cv": JITTER_CV,
            "dp_k_grid": list(args.dp_k_grid) if args.dp_k_grid else None,
        },
        "controllers": {
            "scripted": list(SCRIPTED_CONTROLLERS),
            # Under the local provider the LLM controllers are the labels
            # that appear in condition ids and rows (--llm-local-labels, else
            # the role names), each mapped to the served model playing it.
            "llm": (
                {
                    controller_label(role, args): local_model_for(
                        role, args.llm_local_model,
                        getattr(args, "llm_local_model_luna", None),
                    )
                    for role in LLM_CONTROLLERS
                }
                if is_local_provider(args)
                else {
                    controller_label(role, args): converse_model_of(args)
                    for role in LLM_CONTROLLERS
                }
                if is_converse_provider(args)
                else {
                    controller_label(role, args): jev_model_of(args)
                    for role in LLM_CONTROLLERS
                }
                if is_jev_provider(args)
                else {name: LLM_MODELS[name] for name in LLM_CONTROLLERS}
            ),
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
        "episode_cost_estimate_usd": episode_cost_estimate_arg(args),
        "projection_abort_factor": getattr(
            args, "projection_abort_factor", DEFAULT_PROJECTION_ABORT_FACTOR
        ),
        "prices": manifest_prices(
            resolve_pricing(args),
            extra_models=(
                (getattr(args, "llm_local_model", None),
                 getattr(args, "llm_local_model_luna", None))
                if is_local_provider(args)
                else (converse_model_of(args),) if is_converse_provider(args)
                else (jev_model_of(args),) if is_jev_provider(args)
                else ()
            ),
        ),
        "llm_instrument": {
            "provider": args.llm_provider,
            "endpoint": (
                "openai-compatible" if is_local_provider(args)
                else "converse" if is_converse_provider(args)
                else "typesafe" if is_jev_provider(args)
                else "mantle"
            ),
            "base_url_host": (
                base_url_host(getattr(args, "llm_base_url", None) or DEFAULT_LOCAL_BASE_URL)
                if is_local_provider(args)
                else base_url_host(CONVERSE_ENDPOINT_HOST.format(region=AWS_REGION))
                if is_converse_provider(args)
                else base_url_host(JEV_BASE_URL) if is_jev_provider(args) else None
            ),
            "local_models": (
                {
                    "terra": local_model_for("terra", args.llm_local_model),
                    "luna": local_model_for(
                        "luna", args.llm_local_model,
                        getattr(args, "llm_local_model_luna", None),
                    ),
                }
                if is_local_provider(args) else None
            ),
            # The Converse open-model instrument: the served bedrock-runtime
            # modelId and the two Converse handling behaviors the live probe
            # surfaced (reasoningContent stripped on resend; a capped no-tool
            # turn treated as output-cap-incomplete, retried once then failed).
            "converse_model": (
                converse_model_of(args) if is_converse_provider(args) else None
            ),
            "converse_handling": (
                {
                    "reasoning_content_stripped_on_resend": True,
                    "max_tokens_no_tool_is_output_cap_incomplete": True,
                }
                if is_converse_provider(args) else None
            ),
            "send_prompt_cache_key": (
                bool(getattr(args, "llm_send_prompt_cache_key", False))
                if is_local_provider(args) else None
            ),
            "latency_semantics": (
                LOCAL_LATENCY_SEMANTICS if is_local_provider(args) else None
            ),
            "request_timeout": resolve_request_timeout(args),
            "conversation_mode": (
                "stateless" if is_converse_provider(args) else args.llm_conversation_mode
            ),
            "cache_mode": (
                "off" if is_converse_provider(args) else args.llm_cache_mode
            ),
            "reasoning_replay": (
                None if is_converse_provider(args)
                else getattr(args, "llm_reasoning_replay", DEFAULT_REASONING_REPLAY)
            ),
            "mechanics_in_system_prompt": mechanics_flag(args),
            "fake_latency_ms": args.fake_latency_ms,
            "compaction_mode": getattr(args, "llm_compaction_mode", DEFAULT_COMPACTION_MODE),
            "context_budget_tokens": getattr(
                args, "llm_context_budget", DEFAULT_CONTEXT_BUDGET_TOKENS
            ),
            "mantle_reset_interval": (
                getattr(args, "llm_reset_interval", MANTLE_RESET_INTERVAL)
                if getattr(args, "llm_compaction_mode", DEFAULT_COMPACTION_MODE) == "turns"
                else None
            ),
            "reasoning_effort": getattr(args, "llm_reasoning_effort", REASONING_EFFORT),
            "effort_semantics": (
                LOCAL_EFFORT_SEMANTICS if is_local_provider(args)
                else CONVERSE_EFFORT_SEMANTICS if is_converse_provider(args)
                else JEV_EFFORT_SEMANTICS if is_jev_provider(args)
                else None
            ),
            "jev_route_retarget_mode": (
                getattr(args, "llm_jev_route_retarget_mode", "never")
                if is_jev_provider(args) else None
            ),
            "jev_policy": (
                getattr(args, "llm_jev_policy", "api")
                if is_jev_provider(args) else None
            ),
            "max_output_tokens": resolve_max_output_tokens(args),
            "summary_max_output_tokens": resolve_summary_max_output_tokens(args),
            "wall_cap_seconds": args.llm_wall_cap_seconds,
            "controller_labels": (
                controller_labels(args) or None if is_labelled_provider(args) else None
            ),
        },
        "prereg": manifest_prereg_block(args),
        "prereg_divergences": list(getattr(args, "prereg_divergences", [])),
        "allow_prereg_divergence": bool(getattr(args, "allow_prereg_divergence", False)),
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
                    observed_episode_costs(existing, cell["condition_id"]),
                    episode_cost_floor(args, cell["condition_id"]),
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
                    if local_blocked:
                        print(
                            f"SPEND CAP: stopping before {cell['condition_id']} "
                            f"seed={seed}: current=${current:.4f} + "
                            f"estimate=${estimate:.4f} > "
                            f"cap=${args.max_spend_usd:.2f}",
                            flush=True,
                        )
                    else:
                        print(
                            f"SPEND LEDGER: launch refused for {ledger_key}; "
                            "the key was already used or the aggregate cap "
                            f"would be exceeded (committed=${aggregate_committed:.4f}, "
                            f"estimate=${estimate:.4f}, cap=${args.max_spend_usd})",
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
            if cell["stratum"] == "llm":
                check_projection(summary_path, args)
            if not row["infra_excluded"]:
                break
            if next_attempt >= args.max_attempts:
                break


class SpendCapReached(Exception):
    pass


@dataclass(frozen=True)
class Projection:
    """Remaining planned LLM spend split by evidence quality.

    est_observed sums the per-condition observed maximum over remaining
    episodes of conditions that have at least one settled cost in this
    campaign; it is the only term that drives the abort. est_floor sums the
    pre-launch floor over remaining episodes of conditions with no observation
    yet; it is printed for the operator but a guess cannot abort a run.
    in_flight counts planned episodes whose ledger reservation is currently
    open; they are already charged in the committed figure, so counting them
    again as remaining would double-bill them (multi-worker runs)."""
    remaining: int = 0
    remaining_observed: int = 0
    est_observed: float = 0.0
    est_floor: float = 0.0
    in_flight: int = 0


def _reserved_condition_seeds(ledger_rows: list[dict] | None) -> set[tuple[str, str, int]]:
    """(batch, condition, seed) of every ledger key whose latest status is
    reserved (unsettled)."""
    reserved: set[tuple[str, str, int]] = set()
    if not ledger_rows:
        return reserved
    for key, row in _ledger_state(ledger_rows).items():
        if row.get("status") == "settled":
            continue
        match = _LEDGER_KEY_RE.match(key) if isinstance(key, str) else None
        if match:
            reserved.add((match.group("batch"), match.group("condition"), int(match.group("seed"))))
    return reserved


def projected_remaining_usd(
    rows: list[dict], plan, floor, max_attempts, ledger_rows: list[dict] | None = None,
) -> Projection:
    """Projection of the remaining planned LLM episodes from the summary rows
    on disk. Each unsettled (cell, seed) is priced at its condition's observed
    maximum when the condition has been observed, else at the floor; see
    Projection for which term drives the abort. Episodes with an open ledger
    reservation are excluded (already committed)."""
    reserved = _reserved_condition_seeds(ledger_rows)
    remaining = remaining_observed = in_flight = 0
    est_observed = est_floor = 0.0
    for cell, seed in plan:
        seed_rows = [
            row for row in rows
            if row["condition_id"] == cell["condition_id"] and row["seed"] == seed
        ]
        if seed_is_settled(seed_rows, max_attempts):
            continue
        if (cell.get("batch_id"), cell["condition_id"], int(seed)) in reserved:
            in_flight += 1
            continue
        remaining += 1
        observed = observed_episode_costs(rows, cell["condition_id"])
        if observed:
            remaining_observed += 1
            est_observed += max(observed)
        else:
            est_floor += float(floor(cell["condition_id"]) if callable(floor) else (floor or 0.0))
    return Projection(
        remaining=remaining, remaining_observed=remaining_observed,
        est_observed=est_observed, est_floor=est_floor, in_flight=in_flight,
    )


def check_projection(summary_path: Path, args) -> None:
    """Cost re-projection as code (G8). Runs after every LLM settle. Prints one
    projection line and raises SpendCapReached when committed plus the
    observed-basis projection (Projection.est_observed) exceeds the cap times
    --projection-abort-factor. The floor-basis estimate for never-observed
    conditions is printed but does not abort. Silent when the runner was not
    given a plan (direct run_condition callers)."""
    plan = getattr(args, "llm_plan", None)
    if not plan:
        return
    rows = load_jsonl(summary_path)
    ledger_path = getattr(args, "spend_ledger", None)
    ledger_rows = None
    if ledger_path is not None and Path(ledger_path).is_file():
        ledger_rows = load_jsonl(Path(ledger_path))
        committed = ledger_committed_spend_usd(ledger_rows)
    else:
        committed = cumulative_spend_usd(rows)
    projection = projected_remaining_usd(
        rows, plan, lambda cid: episode_cost_floor(args, cid), args.max_attempts, ledger_rows,
    )
    cap = getattr(args, "max_spend_usd", None)
    print(
        f"projection: remaining={projection.remaining} "
        f"est_observed=${projection.est_observed:.4f} "
        f"({projection.remaining_observed} episodes) "
        f"est_floor=${projection.est_floor:.4f} "
        f"in_flight={projection.in_flight} "
        f"committed=${committed:.4f} cap={cap}",
        flush=True,
    )
    if cap is None:
        return
    factor = float(
        getattr(args, "projection_abort_factor", DEFAULT_PROJECTION_ABORT_FACTOR)
    )
    if committed + projection.est_observed > cap * factor:
        print(
            f"PROJECTION ABORT: committed=${committed:.4f} + "
            f"est_observed=${projection.est_observed:.4f} > cap=${cap:.2f} x {factor}",
            flush=True,
        )
        raise SpendCapReached()


def local_model_for(controller: str, local_model, local_model_luna=None):
    """The locally served model id playing a controller role: the luna role
    uses --llm-local-model-luna when given, else the same model as terra."""
    if controller == "luna" and local_model_luna:
        return str(local_model_luna)
    return str(local_model) if local_model else None


def is_local_provider(args) -> bool:
    return getattr(args, "llm_provider", DEFAULT_LLM_PROVIDER) == "local"


def is_converse_provider(args) -> bool:
    return getattr(args, "llm_provider", DEFAULT_LLM_PROVIDER) == "converse"


def is_jev_provider(args) -> bool:
    return getattr(args, "llm_provider", DEFAULT_LLM_PROVIDER) == "jev"


def is_labelled_provider(args) -> bool:
    """Providers whose controller roles may be renamed with --llm-local-labels
    and whose cells carry an operator-chosen served model id (local, the native
    Converse open-model instrument, and the TypeSafe Jev judgment model)."""
    return (is_local_provider(args) or is_converse_provider(args)
            or is_jev_provider(args))


def converse_model_of(args) -> str:
    """The bedrock-runtime modelId played under --llm-provider converse."""
    return str(getattr(args, "llm_converse_model", None) or DEFAULT_CONVERSE_MODEL)


def jev_model_of(args) -> str:
    """The TypeSafe model id played under --llm-provider jev."""
    return str(getattr(args, "llm_jev_model", None) or DEFAULT_JEV_MODEL)


def resolve_request_timeout(args) -> int:
    """--llm-request-timeout when given, else the local default under the
    local provider, else the preregistered Bedrock value."""
    explicit = getattr(args, "llm_request_timeout", None)
    if explicit is not None:
        return int(explicit)
    return LOCAL_REQUEST_TIMEOUT if is_local_provider(args) else REQUEST_TIMEOUT


def apply_local_provider_defaults(args) -> list[str]:
    """Resolve the Phase A provider's implied settings in place and return
    the notes to print: explicit cache annotations become implicit, the
    spend cap is dropped (every token costs zero), the pricing basis
    defaults to local, and a thinking-on effort is noted as the server's
    single reasoning-on setting (LOCAL_EFFORT_SEMANTICS). Returns [] for
    any other provider."""
    notes: list[str] = []
    if not is_local_provider(args):
        return notes
    if not getattr(args, "llm_local_model", None):
        raise ValueError("--llm-provider local requires --llm-local-model")
    if getattr(args, "llm_cache_mode", DEFAULT_CACHE_MODE) == "explicit":
        args.llm_cache_mode = "implicit"
        notes.append("local provider: cache_mode explicit is Bedrock-specific; using implicit")
    if getattr(args, "max_spend_usd", None) is not None:
        args.max_spend_usd = None
        notes.append("local provider: spend cap not consulted (local pricing basis is zero)")
    if getattr(args, "pricing", None) is None:
        args.pricing = "local"
    if (
        not getattr(args, "llm_wall_cap_seconds_explicit", False)
        and getattr(args, "llm_wall_cap_seconds", DEFAULT_LLM_WALL_CAP_SECONDS)
        == DEFAULT_LLM_WALL_CAP_SECONDS
    ):
        args.llm_wall_cap_seconds = LOCAL_LLM_WALL_CAP_SECONDS
        notes.append(
            f"local provider: wall cap {LOCAL_LLM_WALL_CAP_SECONDS}s per episode "
            f"(pass --llm-wall-cap-seconds to override)"
        )
    effort = getattr(args, "llm_reasoning_effort", REASONING_EFFORT)
    if effort != "none":
        notes.append(
            f"local provider: reasoning effort {effort!r} is served as reasoning "
            f"on (effort_semantics {LOCAL_EFFORT_SEMANTICS}: low, medium and "
            "high are the same request on LM Studio; only none differs)"
        )
    return notes


def resolve_max_output_tokens(args) -> int:
    """--llm-max-output-tokens when given, else the instrument constant."""
    value = getattr(args, "llm_max_output_tokens", None)
    return int(value) if value is not None else int(MAX_OUTPUT_TOKENS)


def resolve_summary_max_output_tokens(args) -> int:
    """--llm-summary-max-output-tokens when given, else the provider's
    SUMMARY_MAX_OUTPUT_TOKENS."""
    value = getattr(args, "llm_summary_max_output_tokens", None)
    return int(value) if value is not None else int(SUMMARY_MAX_OUTPUT_TOKENS)


# Controller labels (--llm-local-labels). One label per role, used as the
# controller name in condition ids, summary rows, and the manifest. A label
# is one condition-id segment: no underscore (the id is split on the first
# one to find the controller) and none of the scripted controller names.
LOCAL_LABEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.\-]*$")
RESERVED_CONTROLLER_LABELS = set(SCRIPTED_CONTROLLERS) | {"heuristic_v2"}


def parse_local_labels(spec) -> dict[str, str]:
    """Parse "terra=qwen38,luna=qwen36" into {role: label}. Roles must be
    LLM controller roles; labels must be distinct condition-id segments."""
    labels: dict[str, str] = {}
    if spec in (None, ""):
        return labels
    if isinstance(spec, dict):
        items = [(str(k), str(v)) for k, v in spec.items()]
    else:
        items = []
        for token in str(spec).split(","):
            token = token.strip()
            if not token:
                continue
            if "=" not in token:
                raise ValueError(f"--llm-local-labels entry {token!r} is not role=label")
            role, label = token.split("=", 1)
            items.append((role.strip(), label.strip()))
    for role, label in items:
        if role not in LLM_CONTROLLERS:
            raise ValueError(
                f"--llm-local-labels role {role!r} is not one of {list(LLM_CONTROLLERS)}"
            )
        if not LOCAL_LABEL_RE.match(label):
            raise ValueError(
                f"--llm-local-labels label {label!r} must be letters, digits, '.' or '-' "
                "(no underscore: condition ids split on it)"
            )
        if label in RESERVED_CONTROLLER_LABELS:
            raise ValueError(f"--llm-local-labels label {label!r} is a scripted controller name")
        if role in labels:
            raise ValueError(f"--llm-local-labels names role {role!r} twice")
        labels[role] = label
    if len(set(labels.values())) != len(labels):
        raise ValueError("--llm-local-labels labels must be distinct")
    for role in LLM_CONTROLLERS:
        if role not in labels and role in labels.values():
            raise ValueError(
                f"--llm-local-labels label {role!r} collides with the unlabelled role of the same name"
            )
    return labels


def controller_labels(args) -> dict[str, str]:
    """{role: label} from --llm-local-labels (empty without the flag)."""
    return parse_local_labels(getattr(args, "llm_local_labels", None))


def controller_label(role: str, args) -> str:
    """The controller name a role carries in this run: its label, else itself."""
    return controller_labels(args).get(role, role)


def apply_local_labels(cells: list[dict], args) -> list[dict]:
    """Rename the LLM controllers in place per --llm-local-labels. The role
    stays on the cell (cell["role"]) for the model assignment, and the
    role-form condition id (cell["role_condition_id"]) stays addressable by
    --conditions so the runbook commands keep working under labels."""
    labels = controller_labels(args) if is_labelled_provider(args) else {}
    for cell in cells:
        if cell.get("stratum") != "llm":
            continue
        role = cell.get("role") or cell["controller"]
        cell["role"] = role
        label = labels.get(role)
        if not label:
            continue
        cell["role_condition_id"] = cell["condition_id"]
        cell["controller"] = label
        cell["condition_id"] = f"{label}_{cell['level']}_{cell['cadence_arm']}"
    return cells


def translate_condition_filter(spec, cells: list[dict]):
    """Map role-form condition ids in a --conditions filter (terra_L1_paused)
    to their labelled ids when --llm-local-labels renamed them."""
    if spec in (None, "", "all"):
        return spec
    aliases = {
        cell["role_condition_id"]: cell["condition_id"]
        for cell in cells if cell.get("role_condition_id")
    }
    if not aliases:
        return spec
    return ",".join(
        aliases.get(token.strip(), token.strip())
        for token in str(spec).split(",") if token.strip()
    )


def apply_local_models(cells: list[dict], args) -> list[dict]:
    """With the local or converse provider, record the served model id on every
    LLM cell so the manifest's cell list, pricing and ledger name the model that
    actually played."""
    if is_converse_provider(args):
        model = converse_model_of(args)
        for cell in cells:
            if cell.get("stratum") == "llm":
                cell["model"] = model
        return cells
    if is_jev_provider(args):
        model = jev_model_of(args)
        for cell in cells:
            if cell.get("stratum") == "llm":
                cell["model"] = model
        return cells
    if not is_local_provider(args):
        return cells
    for cell in cells:
        if cell.get("stratum") == "llm":
            cell["model"] = local_model_for(
                cell.get("role") or cell["controller"], args.llm_local_model,
                getattr(args, "llm_local_model_luna", None),
            )
    return cells


def mechanics_flag(args) -> bool:
    """--llm-mechanics-in-system-prompt on|off as a bool (default on)."""
    value = getattr(args, "llm_mechanics_in_system_prompt", None)
    if value is None:
        return DEFAULT_MECHANICS_IN_SYSTEM_PROMPT
    if isinstance(value, bool):
        return value
    return str(value).lower() == "on"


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
    injected = getattr(args, "llm_injected_latency_file", None)
    print(
        "llm injected-latency arm: "
        + (f"enabled ({injected})" if injected else "disabled")
    )
    print(
        f"scripted seeds ({len(scripted_seed_list)}): {scripted_seed_list}"
    )
    print(f"llm seeds ({len(llm_seed_list)}): {llm_seed_list}")
    print(f"include_smoke_seed: {args.include_smoke_seed}")
    print(f"max_attempts (infra-only retry): {args.max_attempts}")
    print(
        f"workers: scripted={args.scripted_workers} llm={args.llm_workers}"
    )
    pricing = resolve_pricing(args)
    print(
        f"pricing: basis={pricing.basis} "
        f"legacy_in=${pricing.price_in_per_mtok}/Mtok "
        f"legacy_out=${pricing.price_out_per_mtok}/Mtok  "
        f"spend_cap: {args.max_spend_usd}"
    )
    if is_local_provider(args):
        print(
            f"local endpoint: base_url={base_url_host(getattr(args, 'llm_base_url', None) or DEFAULT_LOCAL_BASE_URL)} "
            f"terra={local_model_for('terra', args.llm_local_model)} "
            f"luna={local_model_for('luna', args.llm_local_model, getattr(args, 'llm_local_model_luna', None))} "
            f"pricing=local request_timeout={resolve_request_timeout(args)}s "
            f"labels={controller_labels(args) or None} "
            f"effort_semantics={LOCAL_EFFORT_SEMANTICS}; "
            f"{LOCAL_LATENCY_SEMANTICS}"
        )
    if is_converse_provider(args):
        print(
            f"converse endpoint: "
            f"base_url={base_url_host(CONVERSE_ENDPOINT_HOST.format(region=AWS_REGION))} "
            f"modelId={converse_model_of(args)} "
            f"pricing={resolve_pricing(args).basis} "
            f"request_timeout={resolve_request_timeout(args)}s "
            f"labels={controller_labels(args) or None} "
            f"effort={getattr(args, 'llm_reasoning_effort', REASONING_EFFORT)} "
            f"effort_semantics={CONVERSE_EFFORT_SEMANTICS} "
            f"cache_point=off (calibration probe; prereg divergences recorded)"
        )
    print(
        f"llm instrument: provider={args.llm_provider} "
        f"conversation_mode={args.llm_conversation_mode} "
        f"cache_mode={args.llm_cache_mode} "
        f"reasoning_replay={args.llm_reasoning_replay} "
        f"reasoning_effort={getattr(args, 'llm_reasoning_effort', REASONING_EFFORT)} "
        f"mechanics_in_system_prompt={mechanics_flag(args)} "
        f"compaction={getattr(args, 'llm_compaction_mode', DEFAULT_COMPACTION_MODE)}"
        f"/{getattr(args, 'llm_context_budget', DEFAULT_CONTEXT_BUDGET_TOKENS)} "
        f"max_output_tokens={resolve_max_output_tokens(args)} "
        f"summary_max_output_tokens={resolve_summary_max_output_tokens(args)} "
        f"wall_cap={args.llm_wall_cap_seconds}s"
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
class PreflightError(RuntimeError):
    """Raised when a paid run cannot start (credentials, profile)."""


def preflight_aws(profile, *, session_factory=None) -> None:
    """Resolve credentials for the Mantle bearer before any cell launches.

    Raises PreflightError naming THAW_AWS_PROFILE when the profile is unset,
    unknown, or yields no credentials. boto3 is imported lazily so offline
    tests and scripted-only runs never need it.
    """
    if not profile:
        raise PreflightError(
            "no AWS profile: set THAW_AWS_PROFILE to the SSO profile that "
            "carries the Bedrock Mantle bearer (see the runbook)"
        )
    if session_factory is None:
        try:
            import boto3
        except ImportError as exc:
            raise PreflightError(
                f"boto3 is not installed; cannot resolve THAW_AWS_PROFILE="
                f"{profile}"
            ) from exc
        session_factory = boto3.Session
    try:
        credentials = session_factory(profile_name=profile).get_credentials()
    except Exception as exc:  # ProfileNotFound and every botocore error
        raise PreflightError(
            f"THAW_AWS_PROFILE={profile} did not resolve: "
            f"{type(exc).__name__}: {exc}"
        ) from exc
    if credentials is None:
        raise PreflightError(
            f"THAW_AWS_PROFILE={profile} has no credentials; run "
            f"`aws sso login --profile {profile}`"
        )


def needs_aws_preflight(args, cells, llm_seed_list) -> bool:
    return (
        getattr(args, "llm_provider", DEFAULT_LLM_PROVIDER) == "mantle"
        and any(c["stratum"] == "llm" for c in cells)
        and bool(llm_seed_list)
    )


def _prereg_module():
    try:
        from tools.experiments import prereg as module  # type: ignore
    except ImportError:  # pragma: no cover - direct script invocation
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import prereg as module  # type: ignore
    return module


def prereg_check(args, llm_seed_list=()) -> list:
    """Divergences between the selected preregistration and both the code
    constants and the resolved arguments of this launch."""
    module = _prereg_module()
    prereg = module.PREREGS[getattr(args, "prereg", "amendment1")]
    divs = list(module.check_code_matches_prereg(prereg))
    divs += list(module.check_args_match_prereg(prereg, args, llm_seed_list))
    divs += output_cap_divergences(module, prereg, args)
    return divs


def output_cap_divergences(module, prereg, args) -> list:
    """Divergences of the resolved output caps from the preregistered
    instrument. The prereg module's args check covers neither
    --llm-max-output-tokens (it compares the MAX_OUTPUT_TOKENS constant only)
    nor --llm-summary-max-output-tokens (not a prereg field; the provider's
    SUMMARY_MAX_OUTPUT_TOKENS is the instrument value), so the runner adds
    them here and they land in the manifest like any other divergence."""
    divs = []
    pinned = int(prereg.instrument.max_output_tokens)
    cap = resolve_max_output_tokens(args)
    if cap != pinned:
        divs.append(module.Divergence("args.max_output_tokens", pinned, cap, "resolved args"))
    summary_cap = resolve_summary_max_output_tokens(args)
    if summary_cap != int(SUMMARY_MAX_OUTPUT_TOKENS):
        divs.append(module.Divergence(
            "args.summary_max_output_tokens", int(SUMMARY_MAX_OUTPUT_TOKENS),
            summary_cap, "resolved args",
        ))
    return divs


def write_run_status(out_dir: Path, summary_path: Path, cap_hit: bool) -> Path:
    """Record how the run ended (spend-cap stop or completion) and the
    cumulative modeled spend, so the preflight can refuse to read a verdict
    off a partial run."""
    try:
        cumulative = cumulative_spend_usd(load_jsonl(summary_path))
    except Exception:  # pragma: no cover - the status must never block finalization
        cumulative = None
    status = {
        "cap_hit": bool(cap_hit),
        "completed": not bool(cap_hit),
        "cumulative_spend_usd": cumulative,
        "written": datetime.now(timezone.utc).isoformat(),
    }
    path = Path(out_dir) / "run_status.json"
    path.write_text(json.dumps(status, indent=2, sort_keys=True) + "\n")
    return path


def write_preflight_report(out_dir: Path, args) -> bool:
    """Evaluate the preflight predicates over the out-dir; return True when
    the overall verdict is not PASS (a FAIL, or INCONCLUSIVE when nothing was
    evaluated)."""
    try:
        from tools.experiments import preflight_check as module  # type: ignore
    except ImportError:  # pragma: no cover - direct script invocation
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import preflight_check as module  # type: ignore
    prereg = _prereg_module().PREREGS[getattr(args, "prereg", "amendment1")]
    report = module.run_preflight(out_dir, prereg)
    module.write_report(
        report, out_dir / "preflight_report.json", out_dir / "preflight_report.md",
    )
    print(f"preflight: {report['overall']} ({out_dir / 'preflight_report.md'})", flush=True)
    return report["overall"] != module.PASS


def run(args) -> int:
    all_cells = enumerate_cells(
        batch_id=args.batch_id, family=args.family,
        k_grid=args.scripted_k_grid, rt_rates=args.llm_rt_rates,
        dp_k_grid=args.dp_k_grid, gate_scope=args.scripted_gate_scope,
        injected_latency_file=getattr(args, "llm_injected_latency_file", None),
    )
    apply_local_labels(all_cells, args)
    cells = select_cells(
        all_cells, translate_condition_filter(args.conditions, all_cells)
    )
    for note in apply_local_provider_defaults(args):
        print(note, flush=True)
    apply_local_models(cells, args)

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

    prereg_divergences = []
    llm_planned = any(c["stratum"] == "llm" for c in cells) and bool(llm_seed_list)
    local_llm_run = is_local_provider(args) and llm_planned
    converse_llm_run = is_converse_provider(args) and llm_planned
    jev_llm_run = is_jev_provider(args) and llm_planned
    if local_llm_run or converse_llm_run or jev_llm_run:
        # A new provider/model (local, Converse, or Jev) is a divergence from
        # the preregistered GPT/Responses instrument. These calibration paths
        # record their divergences in the manifest without pretending to be the
        # preregistered campaign. The enforcing gate is reserved for Mantle.
        who = (
            "local provider" if local_llm_run
            else "converse provider" if converse_llm_run
            else "Jev provider"
        )
        prereg_divergences = prereg_check(args, llm_seed_list)
        if prereg_divergences:
            print(
                f"prereg: {len(prereg_divergences)} divergence(s) from "
                f"{args.prereg} recorded in the manifest ({who}; not enforced)",
                flush=True,
            )
            for div in prereg_divergences:
                print(f"  {div}", flush=True)
    if needs_aws_preflight(args, cells, llm_seed_list):
        prereg_divergences = prereg_check(args, llm_seed_list)
        if prereg_divergences and not getattr(args, "allow_prereg_divergence", False):
            print(
                "prereg check failed: the code diverges from "
                f"{args.prereg}; pass --allow-prereg-divergence for a probe",
                file=sys.stderr,
            )
            for div in prereg_divergences:
                print(f"  {div}", file=sys.stderr)
            return 2
    args.prereg_divergences = [str(d) for d in prereg_divergences]

    unpriced = unpriced_paid_conditions(args, cells, llm_seed_list)
    if unpriced:
        print(
            f"cost floor check failed: {len(unpriced)} paid LLM condition(s) "
            f"have no preregistered per-episode estimate in "
            f"{getattr(args, 'prereg', None)} and --episode-cost-estimate-usd "
            f"was not passed, so their reservations would fall back to the "
            f"{DEFAULT_EPISODE_COST_ESTIMATE_USD:.2f} USD default (a replay "
            f"episode costs about 100 USD): {', '.join(unpriced)}. Pass "
            f"--episode-cost-estimate-usd with a per-episode figure for these "
            f"conditions or register them in tools/experiments/prereg.py",
            file=sys.stderr,
        )
        return 2

    if needs_aws_preflight(args, cells, llm_seed_list) or converse_llm_run:
        # The Converse instrument authenticates through the same AWS profile as
        # Mantle, so the credential preflight runs for it too (a bad profile
        # otherwise fails only at the first Bedrock call, after the sim booted).
        try:
            preflight_aws(AWS_PROFILE)
        except PreflightError as exc:
            print(f"preflight failed: {exc}", file=sys.stderr)
            return 2

    simulator = resolve_simulator()
    git = require_clean_head(allow_unpushed=args.allow_unpushed)
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / "summary.jsonl"
    summary_path.touch()

    pool = getattr(args, "llm_injected_latency_file", None)
    if pool is not None:
        # Keep the draw pool with the run so SHA256SUMS and the manifest cover
        # the exact values the injected arm was dosed with.
        copied = out_dir / "injected_latency_pool.json"
        if Path(pool).resolve() != copied.resolve():
            shutil.copyfile(pool, copied)
        args.llm_injected_latency_file = copied

    created = args.created or utc_now()
    manifest = build_manifest(
        args=args, cells=cells,
        scripted_seed_list=scripted_seed_list, llm_seed_list=llm_seed_list,
        git=git, simulator=simulator, created=created,
    )
    write_invocation_manifest(out_dir, manifest)

    scripted_cells = [c for c in cells if c["stratum"] == "scripted"]
    llm_cells = [c for c in cells if c["stratum"] == "llm"]
    # Seed-major plan of every LLM episode, used by the post-settle projection.
    args.llm_plan = [(cell, seed) for seed in llm_seed_list for cell in llm_cells]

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
        # bucket is configured (opt-in by presence). The preflight report is
        # written before the sums so SHA256SUMS covers it.
        preflight_failed = False
        write_run_status(out_dir, summary_path, cap_hit)
        if getattr(args, "preflight_report", False):
            preflight_failed = write_preflight_report(out_dir, args)
        write_sha256sums(out_dir)
        preserve_out_dir(args, out_dir)

    cumulative = cumulative_spend_usd(load_jsonl(summary_path))
    print(
        f"done: cumulative_spend=${cumulative:.4f} cap_hit={cap_hit}",
        flush=True,
    )
    return 1 if preflight_failed else 0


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


class _ExplicitStore(argparse.Action):
    """store, plus <dest>_explicit=True when the flag was passed, so a
    provider-dependent default can tell "left at the default" from "passed
    the default value"."""

    def __call__(self, parser, namespace, values, option_string=None):
        setattr(namespace, self.dest, values)
        setattr(namespace, self.dest + "_explicit", True)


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
        "--llm-injected-latency-file", type=Path, default=None,
        metavar="PATH",
        help="Opt in to the injected-latency arm (Amendment 1, B5): adds an "
        "'injected' cadence arm per LLM cell that replaces measured latency "
        "with draws from this pool on the first replay rate's clock. Built "
        "by tools/experiments/build_injected_latency.py.",
    )
    parser.add_argument(
        "--llm-reset-interval", type=int, default=MANTLE_RESET_INTERVAL,
        help="Mantle conversation reset interval passed to the agent; only "
        "used with --llm-compaction-mode turns (the legacy 8-turn reset). "
        f"Default {MANTLE_RESET_INTERVAL}.",
    )
    parser.add_argument(
        "--llm-compaction-mode", choices=COMPACTION_MODES,
        default=DEFAULT_COMPACTION_MODE,
        help="Context compaction: tokens (default; compact when the request "
        "reaches --llm-context-budget) or turns (legacy reset every "
        "--llm-reset-interval turns). Recorded in the manifest and rows.",
    )
    parser.add_argument(
        "--llm-context-budget", type=int, default=DEFAULT_CONTEXT_BUDGET_TOKENS,
        help="Token budget that triggers compaction in tokens mode "
        f"(default {DEFAULT_CONTEXT_BUDGET_TOKENS}; must stay under the 272K "
        "pricing tier). Budgets other than the registered windows are prereg "
        "divergences.",
    )
    parser.add_argument(
        "--max-attempts", type=int, default=DEFAULT_MAX_ATTEMPTS,
        help="Attempt cap per (condition, seed); retries are infra-only.",
    )
    parser.add_argument(
        "--llm-wall-cap-seconds", type=int,
        default=DEFAULT_LLM_WALL_CAP_SECONDS, action=_ExplicitStore,
        help="Per-LLM-episode wall cap passed as --wall-timeout (default "
        f"{DEFAULT_LLM_WALL_CAP_SECONDS}; {LOCAL_LLM_WALL_CAP_SECONDS} under "
        "--llm-provider local unless passed). Derivation for the corrected 18000-"
        "tick horizon: a pure-replay episode surviving to horizon bills "
        "horizon / replay_rate = 18000 / 2.0 = 9000s of provider latency at "
        "2 Hz, so the default leaves ~5400s (60 percent) headroom for "
        "retry/timeout overhead; paused wall = servicing calls x inference "
        "latency "
        "(~275 x ~5s = ~1400s). Re-derive if the horizon or replay rate "
        "changes. A wall-censored episode is now partially identified in the "
        "contrast analysis (#278), not voided.",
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
        help="HARD cumulative-spend cap in USD for the LLM stratum. Forward "
        "runs draw on the fresh envelope in docs/experiments/spend_ledger.md "
        "(2026-09-01: 1500 max total new spend); the old corrected-campaign "
        "1500 cap is retired. Default: no cap.",
    )
    parser.add_argument(
        "--spend-ledger", type=Path, default=None,
        help="Shared append-only spend ledger. When provided, reservations and "
        "actual costs from every campaign using this file count against "
        "--max-spend-usd atomically. Unsettled reservations remain charged "
        "after interruption.",
    )
    parser.add_argument(
        "--pricing", choices=PRICING_BASES, default=None,
        help="Cost basis for cost_usd (default bedrock_list: per-model Bedrock "
        "list prices with cache-read/cache-write terms from "
        "tools/baselines/llm_pricing.py). legacy_flat reproduces the flat "
        "2.50/10.00 model every pre-schema-5 ledger was built on; the legacy "
        "figure is always recorded alongside as cost_usd_legacy_flat.",
    )
    parser.add_argument(
        "--price-in-per-mtok", type=float, default=None,
        help="Legacy override. Passing this (any value, including the legacy "
        f"default {DEFAULT_PRICE_IN_PER_MTOK}) forces --pricing legacy_flat "
        "with the given input price.",
    )
    parser.add_argument(
        "--price-out-per-mtok", type=float, default=None,
        help="Legacy override. Passing this (any value, including the legacy "
        f"default {DEFAULT_PRICE_OUT_PER_MTOK}) forces --pricing legacy_flat "
        "with the given output price.",
    )
    parser.add_argument(
        "--projection-abort-factor", type=float,
        default=DEFAULT_PROJECTION_ABORT_FACTOR,
        help="After every LLM settle, abort when committed plus projected "
        "remaining spend exceeds --max-spend-usd times this factor "
        f"(default {DEFAULT_PROJECTION_ABORT_FACTOR}).",
    )
    parser.add_argument(
        "--llm-provider", choices=LLM_PROVIDERS, default=DEFAULT_LLM_PROVIDER,
        help="LLM provider passed to llm_agent (default mantle). fake runs the "
        "full loop against an in-process Responses-shaped fake for USD 0. "
        "local sends the same stateless instrument to an OpenAI-compatible "
        "Responses server (LM Studio) at --llm-base-url: no AWS, zero-cost "
        "pricing, prereg divergences recorded but not enforced.",
    )
    parser.add_argument(
        "--llm-base-url", default=None,
        help="local provider: base URL of the OpenAI-compatible server "
        "(default THAW_LM_STUDIO_BASE_URL or http://localhost:1234/v1).",
    )
    parser.add_argument(
        "--llm-local-model", default=None,
        help="local provider: the served model id that plays the terra role "
        "(and the luna role unless --llm-local-model-luna is given). Required "
        "with --llm-provider local.",
    )
    parser.add_argument(
        "--llm-local-model-luna", default=None,
        help="local provider: a second served model id for the luna role.",
    )
    parser.add_argument(
        "--llm-converse-model", default=None,
        help="converse provider: the bedrock-runtime modelId served on the "
        f"native Converse API (default {DEFAULT_CONVERSE_MODEL}). Priced from "
        "tools/baselines/llm_pricing.py under the bedrock_list basis; must have "
        "a price row there. Recorded in the manifest, every cell, and the "
        "ledger. Use --llm-local-labels to name the controller (e.g. "
        "terra=nemotron) so rows are labelled by model, not by the GPT role.",
    )
    parser.add_argument(
        "--llm-jev-model", default=None,
        help="jev provider: the TypeSafe model id (default "
        f"{DEFAULT_JEV_MODEL}). Priced under bedrock_list from the jev-latest "
        "row in llm_pricing (0.042/Mtok input, output free); TypeSafe returns "
        "no cost in its response, so cost is modeled from tokens. Use "
        "--llm-local-labels terra=jev so rows are labelled by model. The key is "
        "read from TYPESAFE_API_KEY.",
    )
    parser.add_argument(
        "--llm-jev-route-retarget-mode",
        choices=("never", "legacy-running"),
        default="never",
        help=(
            "Jev integration mode. never is the clean default; legacy-running "
            "reproduces the old running-clock route-retarget surface."
        ),
    )
    parser.add_argument(
        "--llm-jev-policy",
        choices=("api", "first", "uniform"),
        default="api",
        help=(
            "Jev decision source. first and uniform are zero-cost adapter "
            "controls over the same enumerated actions."
        ),
    )
    parser.add_argument(
        "--llm-local-labels", default=None,
        help="local provider: rename the controller roles in condition ids, "
        "summary rows and the manifest, e.g. terra=qwen38,luna=qwen36. The "
        "model assignment still follows the role (--llm-local-model, "
        "--llm-local-model-luna); --conditions accepts either form. Labels "
        "are one id segment (letters, digits, '.' and '-'; no underscore).",
    )
    parser.add_argument(
        "--llm-max-output-tokens", type=int, default=None,
        help="Per-turn output-token ceiling passed as --max-output-tokens "
        f"(default {MAX_OUTPUT_TOKENS}, the preregistered value). Recorded in "
        "the manifest and every LLM row; any other value is a prereg "
        "divergence. Thinking models at high effort need 4096 or more.",
    )
    parser.add_argument(
        "--llm-summary-max-output-tokens", type=int, default=None,
        help="Output-token ceiling of the compaction summary call passed as "
        f"--mantle-summary-max-output-tokens (default {SUMMARY_MAX_OUTPUT_TOKENS}, "
        "the provider's constant). Recorded in the manifest and every LLM row.",
    )
    parser.add_argument(
        "--llm-request-timeout", type=int, default=None,
        help="Per-request timeout in seconds passed to llm_agent (default "
        f"{REQUEST_TIMEOUT}, the preregistered Bedrock value; "
        f"{LOCAL_REQUEST_TIMEOUT} under --llm-provider local). Recorded in the "
        "manifest and compared against the prereg for paid runs.",
    )
    parser.add_argument(
        "--llm-send-prompt-cache-key", action="store_true",
        help="local provider: also send prompt_cache_key (off by default; turn "
        "on once tools/experiments/probe_local_responses.py shows the server "
        "accepts it).",
    )
    parser.add_argument(
        "--llm-conversation-mode", choices=CONVERSATION_MODES,
        default=DEFAULT_CONVERSATION_MODE,
        help="Mantle conversation structure (default chained, the "
        "preregistered previous_response_id instrument). stateless resends "
        "the window since the last reset as an explicit input array.",
    )
    parser.add_argument(
        "--llm-cache-mode", choices=CACHE_MODES, default=DEFAULT_CACHE_MODE,
        help="Prompt cache annotations (default off). explicit requires "
        "--llm-conversation-mode stateless.",
    )
    parser.add_argument(
        "--llm-reasoning-replay", choices=REASONING_REPLAY_MODES,
        default=DEFAULT_REASONING_REPLAY,
        help="Stateless mode only: replay prior reasoning items by id with "
        "store=true (default), as encrypted content with store=false, or "
        "none (no reasoning items replayed; for local servers without "
        "stable reasoning item ids).",
    )
    parser.add_argument(
        "--llm-reasoning-effort",
        choices=REASONING_EFFORT_LEVELS,
        default=REASONING_EFFORT,
        help=(
            "Reasoning effort for every LLM cell in this run (default low, the "
            "preregistered instrument). Other levels are registered by the effort "
            "curve in Amendment 2 and are recorded in the manifest and rows."
        ),
    )
    parser.add_argument(
        "--llm-mechanics-in-system-prompt", choices=("on", "off"), default="on",
        help="on (default): carry the constant mechanics block once in the "
        "system prompt and strip it from every per-turn observation. off: the "
        "legacy surface that repeats it in every observation. Recorded in the "
        "manifest and every summary row; differs from the preregistered "
        "instrument, see the LLM instrument comment near the top of this file.",
    )
    parser.add_argument(
        "--fake-latency-ms", type=float, default=DEFAULT_FAKE_LATENCY_MS,
        help="Synthetic per-call latency for --llm-provider fake so replay "
        "arms advance the clock.",
    )
    parser.add_argument(
        "--episode-cost-estimate-usd", type=float, default=None,
        help="Conservative per-episode floor for the pre-launch spend gate "
        f"(default {DEFAULT_EPISODE_COST_ESTIMATE_USD}); used for conditions "
        "the prereg does not price. A paid launch with such conditions must "
        "pass it explicitly.",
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
        "--prereg", choices=("amendment1",), default="amendment1",
        help="Preregistration whose constants the code must match before paid "
        "LLM cells launch (tools/experiments/prereg.py). Default amendment1.",
    )
    parser.add_argument(
        "--allow-prereg-divergence", action="store_true",
        help="Launch paid cells even when the code diverges from --prereg "
        "(probes only); divergences are still recorded in the manifest.",
    )
    parser.add_argument(
        "--preflight-report", action="store_true",
        help="After the run, evaluate the preregistered preflight predicates "
        "over the out-dir (tools/experiments/preflight_check.py) and write "
        "preflight_report.json and .md; exit 1 if any predicate FAILs.",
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
    if is_local_provider(args) and getattr(args, "pricing", None) == "bedrock_list":
        parser.error(
            "--pricing bedrock_list has no price row for a local model; use "
            "--pricing local (the default under --llm-provider local)"
        )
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
    if args.llm_cache_mode == "explicit" and args.llm_conversation_mode != "stateless":
        parser.error("--llm-cache-mode explicit requires --llm-conversation-mode stateless")
    if args.llm_provider == "local" and not args.llm_local_model:
        parser.error("--llm-provider local requires --llm-local-model")
    if args.llm_local_labels is not None:
        if not is_labelled_provider(args):
            parser.error(
                "--llm-local-labels applies to --llm-provider local or converse only"
            )
        try:
            parse_local_labels(args.llm_local_labels)
        except ValueError as exc:
            parser.error(str(exc))
    if args.llm_converse_model is not None and not is_converse_provider(args):
        parser.error("--llm-converse-model applies to --llm-provider converse only")
    if args.llm_max_output_tokens is not None and args.llm_max_output_tokens <= 0:
        parser.error("--llm-max-output-tokens must be positive")
    if (
        args.llm_summary_max_output_tokens is not None
        and args.llm_summary_max_output_tokens <= 0
    ):
        parser.error("--llm-summary-max-output-tokens must be positive")
    if args.llm_reasoning_replay == "none" and args.llm_conversation_mode != "stateless":
        parser.error("--llm-reasoning-replay none requires --llm-conversation-mode stateless")
    if args.projection_abort_factor < 1.0:
        parser.error("--projection-abort-factor must be >= 1.0")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
