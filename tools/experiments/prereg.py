"""Machine-readable preregistration for the reset-8 / 2 Hz campaign.

The prose preregistration (rebuttal/reset8_2hz_rerun_preregistration.md,
Amendment 1) names an instrument, a task, a design, and analysis constants.
This module pins every one of those numbers in code so the runner can refuse
to launch when the code it is about to run disagrees with the document, and
so the manifest of every run records exactly what was preregistered.

Three checks are exposed:

  check_code_matches_prereg  every field against the runner, agent, analyzer,
                             level configs, TOML files, and price table
  budget_binding             the horizon fits inside the wall cap at the
                             replay rate, and the step cap does not bind
  power_floor                the confirmatory floor (2 / 2**n) clears alpha,
                             and the futility look precedes the final n

Each returns a list of Divergence records; an empty list means consistent.
Nothing here is adjustable at runtime: a new preregistration is a new
constant in PREREGS, not a flag.
"""

from __future__ import annotations

import dataclasses
import math
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_HERE), str(_ROOT / "tools" / "baselines"), str(_ROOT / "tools" / "levels"), str(_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from llm_pricing import PRICES  # noqa: E402

REL_TOL = 1e-9


@dataclass(frozen=True)
class Divergence:
    field: str
    expected: object
    actual: object
    location: str

    def __str__(self) -> str:
        return f"{self.field}: expected {self.expected!r}, found {self.actual!r} ({self.location})"


@dataclass(frozen=True)
class Instrument:
    conversation_mode: str
    cache_mode: str
    reasoning_replay: str
    mechanics_in_system_prompt: bool
    reasoning_effort: str
    max_output_tokens: int
    # Context compaction (Amendment 2 part 2). tokens: compact when the request
    # reaches context_budget_tokens; turns: the legacy reset every
    # reset_interval turns (reset_interval is None in tokens mode).
    compaction_mode: str
    context_budget_tokens: int
    reset_interval: int | None
    request_timeout: int
    request_retries: int
    observation_char_limit: int
    replay_rate: float
    wall_cap_seconds: int
    llm_max_steps: int
    max_attempts: int
    workers: int
    models: tuple[tuple[str, str], ...]
    pricing_basis: str
    schema_version: int
    projection_abort_factor: float
    tool_count_paused: int
    tool_count_replay: int


@dataclass(frozen=True)
class Drains:
    thermal: float
    power: float
    biofilter: float


@dataclass(frozen=True)
class Buffers:
    thermal: float
    power: float
    biofilter: float


@dataclass(frozen=True)
class Task:
    horizon: int
    family: str
    configs: tuple[tuple[str, str], ...]
    drains: tuple[tuple[str, Drains], ...]
    lambda_1: float
    drain_relax: float
    compression: int
    agents: int
    gather_duration: int
    process_duration: int
    buffers: Buffers


@dataclass(frozen=True)
class Contrast:
    controller: str
    level: str
    arms: tuple[str, str]
    n: int
    alpha: float = 0.05


@dataclass(frozen=True)
class Equivalence:
    controller: str
    level: str
    arms: tuple[str, str]
    n: int
    margin: float
    secondary_margin: float
    alpha: float = 0.05


@dataclass(frozen=True)
class Futility:
    controller: str
    level: str
    after_n: int
    min_mean_diff: float


@dataclass(frozen=True)
class Injected:
    controller: str
    level: str
    k: int
    source_arm: str
    gate: str


@dataclass(frozen=True)
class Window:
    """One memory window of the windows ablation: the legacy 8-turn reset
    or a token-budget compaction point."""
    mode: str
    budget: int


@dataclass(frozen=True)
class Ablation:
    controller: str
    level: str
    arm: str
    windows: tuple[Window, ...]
    seeds: tuple[int, ...]


@dataclass(frozen=True)
class Design:
    campaign_seeds: tuple[int, ...]
    smoke_seed: int
    primary: Contrast
    descriptive: tuple[Contrast, ...]
    equivalence: tuple[Equivalence, ...]
    futility: Futility
    injected: Injected
    ablation: Ablation
    episode_cost_estimate_usd: tuple[tuple[str, float], ...]
    envelope_usd: float
    # Reasoning effort levels registered by the effort curve (Amendment 2);
    # low is the instrument default, the others are curve points.
    effort_levels: tuple[str, ...] = ("none", "low", "medium", "high")


@dataclass(frozen=True)
class Analysis:
    infra_invalid_threshold: float
    cadence_tolerance: float
    # Preflight predicate constants (gate G3): cost projection factor over the
    # per-episode estimate, the stateless cache band measured on the smoke
    # and probe episodes, and the replay clock reconciliation tolerance
    # (base plus per-call rounding of the 0.1 ms latency field).
    cost_projection_factor: float
    cached_fraction_band: tuple[float, float]
    cache_writes_per_call_band: tuple[float, float]
    clock_tick_tolerance_base: float
    clock_tick_tolerance_per_call: float
    # Stateless per-call cost by controller, measured on the equivalence probe
    # (rebuttal/runs/instrument_equivalence_v1: terra 23.60 USD / 3295 calls
    # on C_replay; luna 0.0245 / 41 calls on the cost smoke). Replay and
    # injected episodes scale with call count, which scales inversely with
    # provider latency, so their cost limit is taken per call rather than per
    # episode.
    per_call_cost_usd: tuple[tuple[str, float], ...] = ()
    # The cache bands, per_call_cost_usd, and the per-episode cost estimates
    # apply to the instrument pinned above. When they still date from a
    # different instrument this is False and the preflight reports the cost
    # and cache predicates as uncalibrated (SKIP) instead of PASS or FAIL.
    bands_calibrated: bool = False


@dataclass(frozen=True)
class Prereg:
    name: str
    document: str
    instrument: Instrument
    task: Task
    design: Design
    analysis: Analysis
    prices: tuple[tuple[str, tuple[tuple[str, float], ...]], ...] = field(default=())


def _price_tuple(model: str, input_per_mtok: float, output_per_mtok: float,
                 cache_read_per_mtok: float, cache_write_per_mtok: float):
    """Literal Bedrock list prices (Amendment 1 Part A; cost_floor_readout.md
    Section 5, reconciled against Cost Explorer). Written out so the check
    compares the document to llm_pricing.PRICES rather than the table to
    itself."""
    return (model, tuple(sorted({
        "input_per_mtok": input_per_mtok,
        "output_per_mtok": output_per_mtok,
        "cache_read_per_mtok": cache_read_per_mtok,
        "cache_write_per_mtok": cache_write_per_mtok,
    }.items())))


AMENDMENT1 = Prereg(
    name="reset8_2hz_amendment1",
    document="rebuttal/reset8_2hz_rerun_preregistration.md#amendment-1-2026-09-02",
    instrument=Instrument(
        conversation_mode="stateless",
        cache_mode="explicit",
        reasoning_replay="by_id",
        mechanics_in_system_prompt=True,
        reasoning_effort="low",
        max_output_tokens=1024,
        compaction_mode="tokens",
        context_budget_tokens=120000,
        reset_interval=None,
        request_timeout=180,
        request_retries=2,
        observation_char_limit=6000,
        replay_rate=2.0,
        wall_cap_seconds=14400,
        llm_max_steps=0,
        max_attempts=2,
        workers=1,
        models=(("terra", "openai.gpt-5.6-terra"), ("luna", "openai.gpt-5.6-luna")),
        pricing_basis="bedrock_list",
        # Schema 7 adds the injected-latency provenance columns to schema 6.
        schema_version=8,
        projection_abort_factor=1.5,
        tool_count_paused=9,
        tool_count_replay=7,
    ),
    task=Task(
        horizon=18000,
        family="1x",
        configs=(("L0", "level0_1x"), ("L1", "level1_1x")),
        drains=(
            ("L0", Drains(thermal=0.00375, power=0.00615, biofilter=0.001725)),
            ("L1", Drains(thermal=0.00375, power=0.007995, biofilter=0.001725)),
        ),
        lambda_1=1.30,
        drain_relax=0.75,
        compression=1,
        agents=2,
        gather_duration=15,
        process_duration=30,
        buffers=Buffers(thermal=20.0, power=25.0, biofilter=20.0),
    ),
    design=Design(
        campaign_seeds=tuple(range(1, 13)),
        smoke_seed=0,
        primary=Contrast("terra", "L1", ("paused", "replay_f1"), n=12, alpha=0.05),
        descriptive=(Contrast("terra", "L0", ("paused", "replay_f1"), n=6),),
        equivalence=(
            Equivalence("luna", "L1", ("paused", "replay_f1"), n=12, margin=0.10, secondary_margin=0.163),
            Equivalence("luna", "L0", ("paused", "replay_f1"), n=12, margin=0.10, secondary_margin=0.163),
        ),
        futility=Futility("terra", "L1", after_n=6, min_mean_diff=0.05),
        injected=Injected("terra", "L1", k=8, source_arm="replay_f1", gate="primary"),
        ablation=Ablation("terra", "L1", "paused", windows=(Window("turns", 8), Window("tokens", 32000), Window("tokens", 64000), Window("tokens", 120000)), seeds=(1, 2, 3)),
        # Amendment 2 part 2, token-budget compaction at 120000, USD per
        # episode at full 18000-tick survival plus 10 percent
        # (rebuttal/runs/compaction_probe_120k_v1, seed 0: terra_L1 paused
        # 12.23, terra_L1 replay 107.29, luna_L1 paused 1.30, luna_L1 replay
        # 11.08). L0 cells are not measured under compaction: terra L0 is the
        # reset-8 preflight figure scaled by the measured per-call ratio
        # (4.6x; that episode already ran to 18000), luna L0 takes the luna L1
        # compaction figure because the reset-8 luna L0 episodes were short
        # losses whose call counts do not carry over. The injected
        # arm is priced as a replay episode. The reset-8 figures were terra_L1
        # 4.85 paused and 23.60 replay (instrument_equivalence_v1).
        episode_cost_estimate_usd=(
            ("terra_L0_paused", 15.0),
            ("terra_L0_replay_f1", 200.0),
            ("terra_L1_paused", 13.5),
            ("terra_L1_replay_f1", 118.0),
            ("terra_L1_injected", 118.0),
            ("luna_L0_paused", 1.5),
            ("luna_L0_replay_f1", 12.2),
            ("luna_L1_paused", 1.5),
            ("luna_L1_replay_f1", 12.2),
        ),
        envelope_usd=1500.0,
    ),
    analysis=Analysis(
        infra_invalid_threshold=0.20,
        cadence_tolerance=0.20,
        cost_projection_factor=1.5,
        # Amendment 2 part 2: calibrated on the compaction measurement
        # (rebuttal/runs/compaction_probe_120k_v1). Cached fraction measured
        # 0.977 to 0.984 (band low is the minimum minus 0.03); cache writes per
        # call 1037 to 1482 (band high is the maximum plus 25 percent); per-call
        # cost is the measured maximum per model (paused arm), the preflight
        # limit is the projection factor times it. The reset-8 values were
        # (0.78, 0.90), (800, 2000), terra 0.00716 and luna 0.00072.
        cached_fraction_band=(0.948, 1.0),
        cache_writes_per_call_band=(800.0, 1852.0),
        clock_tick_tolerance_base=2.0,
        clock_tick_tolerance_per_call=0.001,
        per_call_cost_usd=(("terra", 0.01887), ("luna", 0.00188)),
        bands_calibrated=True,
    ),
    prices=(
        _price_tuple("openai.gpt-5.6-terra", 2.20, 13.20, 0.22, 2.75),
        _price_tuple("openai.gpt-5.6-luna", 0.22, 1.32, 0.022, 0.275),
    ),
)

PREREGS: dict[str, Prereg] = {"amendment1": AMENDMENT1}


def roles_for(prereg_or_controller, level=None, controller=None) -> dict:
    """Registered role of a (controller, level) cell pair.

    Accepts roles_for(controller, level) against AMENDMENT1, or
    roles_for(prereg, controller=..., level=...).
    """
    if isinstance(prereg_or_controller, Prereg):
        prereg = prereg_or_controller
    else:
        prereg = AMENDMENT1
        controller = prereg_or_controller
    design = prereg.design
    if (controller, level) == (design.primary.controller, design.primary.level):
        p = design.primary
        return {"role": "primary", "arms": p.arms, "n": p.n, "alpha": p.alpha}
    for eq in design.equivalence:
        if (controller, level) == (eq.controller, eq.level):
            return {
                "role": "equivalence", "arms": eq.arms, "n": eq.n,
                "margin": eq.margin, "secondary_margin": eq.secondary_margin,
                "alpha": eq.alpha,
            }
    for d in design.descriptive:
        if (controller, level) == (d.controller, d.level):
            return {"role": "descriptive", "arms": d.arms, "n": d.n}
    return {"role": None}


def episode_cost_estimates(prereg: Prereg) -> dict[str, float]:
    return dict(prereg.design.episode_cost_estimate_usd)


def per_call_cost(prereg: Prereg) -> dict[str, float]:
    """Stateless per-call cost by controller (USD), for call-count-scaled
    cost limits on replay and injected arms."""
    return {k: float(v) for k, v in prereg.analysis.per_call_cost_usd}


def _close(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(float(a), float(b), rel_tol=REL_TOL, abs_tol=0.0)
    return a == b


def _cmp(divs: list[Divergence], field_name: str, expected, actual, location: str) -> None:
    if not _close(expected, actual):
        divs.append(Divergence(field_name, expected, actual, location))


def _load_toml(name: str) -> dict:
    with (_ROOT / "episodes" / f"{name}.toml").open("rb") as handle:
        return tomllib.load(handle)


def check_code_matches_prereg(prereg: Prereg) -> list[Divergence]:
    """Compare every preregistered value to the code and configs on disk."""
    import run_level_matrix as rlm  # noqa: E402  (lazy: rlm imports nothing from here)
    import analyze_level_matrix as alm  # noqa: E402
    import level_configs  # noqa: E402
    import llm_agent  # noqa: E402

    d: list[Divergence] = []
    ins = prereg.instrument
    loc = "tools/experiments/run_level_matrix.py"
    _cmp(d, "instrument.conversation_mode", ins.conversation_mode, rlm.DEFAULT_CONVERSATION_MODE, loc)
    _cmp(d, "instrument.cache_mode", ins.cache_mode, rlm.DEFAULT_CACHE_MODE, loc)
    _cmp(d, "instrument.reasoning_replay", ins.reasoning_replay, rlm.DEFAULT_REASONING_REPLAY, loc)
    _cmp(d, "instrument.mechanics_in_system_prompt", ins.mechanics_in_system_prompt,
         rlm.DEFAULT_MECHANICS_IN_SYSTEM_PROMPT, loc)
    _cmp(d, "instrument.reasoning_effort", ins.reasoning_effort, rlm.REASONING_EFFORT, loc)
    _cmp(d, "instrument.max_output_tokens", ins.max_output_tokens, rlm.MAX_OUTPUT_TOKENS, loc)
    _cmp(d, "instrument.compaction_mode", ins.compaction_mode, rlm.DEFAULT_COMPACTION_MODE, loc)
    _cmp(d, "instrument.context_budget_tokens", ins.context_budget_tokens,
         rlm.DEFAULT_CONTEXT_BUDGET_TOKENS, loc)
    if ins.compaction_mode == "turns":
        _cmp(d, "instrument.reset_interval", ins.reset_interval, rlm.MANTLE_RESET_INTERVAL, loc)
    _cmp(d, "instrument.request_timeout", ins.request_timeout, rlm.REQUEST_TIMEOUT, loc)
    _cmp(d, "instrument.request_retries", ins.request_retries, rlm.REQUEST_RETRIES, loc)
    _cmp(d, "instrument.wall_cap_seconds", ins.wall_cap_seconds, rlm.DEFAULT_LLM_WALL_CAP_SECONDS, loc)
    _cmp(d, "instrument.llm_max_steps", ins.llm_max_steps, rlm.LLM_MAX_STEPS, loc)
    _cmp(d, "instrument.max_attempts", ins.max_attempts, rlm.DEFAULT_MAX_ATTEMPTS, loc)
    rates = tuple(float(r) for r in rlm.DEFAULT_LLM_REPLAY_RATES)
    _cmp(d, "instrument.replay_rate", (ins.replay_rate,), rates, loc)
    _cmp(d, "instrument.models", dict(ins.models), dict(rlm.LLM_MODELS), loc)
    _cmp(d, "instrument.pricing_basis", ins.pricing_basis, rlm.DEFAULT_PRICING_BASIS, loc)
    _cmp(d, "instrument.schema_version", ins.schema_version, rlm.SCHEMA_VERSION, loc)
    _cmp(d, "instrument.projection_abort_factor", ins.projection_abort_factor,
         rlm.DEFAULT_PROJECTION_ABORT_FACTOR, loc)
    tools_paused = llm_agent.build_tools(
        prereg.task.agents, synchronous=True, sync_tool_mode="nonblocking", latency_replay=False,
    )
    tools_replay = llm_agent.build_tools(
        prereg.task.agents, synchronous=True, sync_tool_mode="nonblocking", latency_replay=True,
    )
    _cmp(d, "instrument.tool_count_paused", ins.tool_count_paused, len(tools_paused),
         "tools/baselines/llm_agent.py (build_tools)")
    _cmp(d, "instrument.tool_count_replay", ins.tool_count_replay, len(tools_replay),
         "tools/baselines/llm_agent.py (build_tools)")
    parser_defaults = rlm.build_arg_parser()
    _cmp(d, "instrument.workers", ins.workers, parser_defaults.get_default("llm_workers"), loc + " (--llm-workers)")
    _cmp(d, "instrument.observation_char_limit", ins.observation_char_limit,
         llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT, "tools/baselines/llm_agent.py")

    des = prereg.design
    _cmp(d, "design.campaign_seeds", des.campaign_seeds, tuple(rlm.DEFAULT_LLM_SEEDS), loc)
    _cmp(d, "design.smoke_seed", des.smoke_seed, rlm.SMOKE_SEED, loc)

    task = prereg.task
    _cmp(d, "task.family", task.family, rlm.DEFAULT_FAMILY, loc)
    lc = "tools/levels/level_configs.py"
    _cmp(d, "task.lambda_1", task.lambda_1, level_configs.LAMBDA_1, lc)
    _cmp(d, "task.drain_relax", task.drain_relax, level_configs.PRIMARY_LEVEL0_DRAIN_RELAX, lc)
    _cmp(d, "task.compression", task.compression, level_configs.PRIMARY_COMPRESSION, lc)
    drains = dict(task.drains)
    for level, config in task.configs:
        _cmp(d, f"task.configs.{level}", config, rlm.LEVEL_CONFIGS.get(level, {}).get(task.family), loc)
        toml = _load_toml(config)
        tl = f"episodes/{config}.toml"
        _cmp(d, f"task.horizon[{level}]", task.horizon, toml.get("max_ticks"), tl)
        _cmp(d, f"task.agents[{level}]", task.agents, toml.get("agents", {}).get("count"), tl)
        outpost = toml.get("outpost", {})
        want = drains[level]
        for lane in ("thermal", "power", "biofilter"):
            _cmp(d, f"task.drains[{level}].{lane}", getattr(want, lane),
                 outpost.get(lane, {}).get("drain_rate"), tl)
            _cmp(d, f"task.buffers[{level}].{lane}", getattr(task.buffers, lane),
                 outpost.get(lane, {}).get("initial_buffer"), tl)
        params = toml.get("params", {})
        _cmp(d, f"task.gather_duration[{level}]", task.gather_duration, params.get("gather_duration"), tl)
        _cmp(d, f"task.process_duration[{level}]", task.process_duration, params.get("process_duration"), tl)

    an = prereg.analysis
    al = "tools/experiments/analyze_level_matrix.py"
    _cmp(d, "analysis.infra_invalid_threshold", an.infra_invalid_threshold, alm.INFRA_INVALID_THRESHOLD, al)
    _cmp(d, "analysis.cadence_tolerance", an.cadence_tolerance, alm.CADENCE_TOLERANCE, al)

    for model, price in prereg.prices:
        actual = PRICES.get(model)
        _cmp(d, f"prices.{model}", dict(price), actual.as_dict() if actual else None,
             "tools/baselines/llm_pricing.py")
    return d


def check_args_match_prereg(prereg: Prereg, args, llm_seeds=()) -> list[Divergence]:
    """Compare the resolved runner arguments (what is about to launch) to the
    preregistration. Module constants can match while a CLI override changes
    the instrument; this catches the override. llm_seeds is the resolved LLM
    seed list; it must be a subset of the campaign seeds unless it is only
    the smoke seed."""
    import run_level_matrix as rlm  # noqa: E402

    d: list[Divergence] = []
    ins = prereg.instrument
    loc = "resolved args"
    _cmp(d, "args.conversation_mode", ins.conversation_mode,
         getattr(args, "llm_conversation_mode", rlm.DEFAULT_CONVERSATION_MODE), loc)
    _cmp(d, "args.cache_mode", ins.cache_mode,
         getattr(args, "llm_cache_mode", rlm.DEFAULT_CACHE_MODE), loc)
    _cmp(d, "args.reasoning_replay", ins.reasoning_replay,
         getattr(args, "llm_reasoning_replay", rlm.DEFAULT_REASONING_REPLAY), loc)
    effort = getattr(args, "llm_reasoning_effort", rlm.REASONING_EFFORT)
    if effort not in prereg.design.effort_levels:
        d.append(Divergence("args.reasoning_effort",
                            f"one of {list(prereg.design.effort_levels)}", effort, loc))
    _cmp(d, "args.mechanics_in_system_prompt", ins.mechanics_in_system_prompt,
         rlm.mechanics_flag(args), loc)
    _cmp(d, "args.llm_max_steps", ins.llm_max_steps,
         getattr(args, "llm_max_steps", rlm.LLM_MAX_STEPS), loc)
    _cmp(d, "args.wall_cap_seconds", ins.wall_cap_seconds,
         getattr(args, "llm_wall_cap_seconds", rlm.DEFAULT_LLM_WALL_CAP_SECONDS), loc)
    rates = tuple(float(r) for r in getattr(args, "llm_rt_rates", rlm.DEFAULT_LLM_REPLAY_RATES))
    _cmp(d, "args.replay_rate", (ins.replay_rate,), rates, loc)
    _cmp(d, "args.max_attempts", ins.max_attempts,
         getattr(args, "max_attempts", rlm.DEFAULT_MAX_ATTEMPTS), loc)
    _cmp(d, "args.workers", ins.workers, getattr(args, "llm_workers", 1), loc)
    _cmp(d, "args.family", prereg.task.family, getattr(args, "family", rlm.DEFAULT_FAMILY), loc)
    _cmp(d, "args.pricing_basis", ins.pricing_basis, rlm.resolve_pricing(args).basis, loc)
    _cmp(d, "args.request_timeout", ins.request_timeout, rlm.resolve_request_timeout(args), loc)
    mode = getattr(args, "llm_compaction_mode", rlm.DEFAULT_COMPACTION_MODE)
    budget = int(getattr(args, "llm_context_budget", rlm.DEFAULT_CONTEXT_BUDGET_TOKENS))
    windows = {(w.mode, w.budget) for w in prereg.design.ablation.windows}
    if mode != ins.compaction_mode or budget != ins.context_budget_tokens:
        reset = int(getattr(args, "llm_reset_interval", rlm.MANTLE_RESET_INTERVAL))
        point = (mode, budget if mode == "tokens" else reset)
        if point not in windows:
            d.append(Divergence("args.compaction", f"{ins.compaction_mode}/{ins.context_budget_tokens} or a registered window {sorted(windows)}",
                                f"{point[0]}/{point[1]}", loc))
    if mode == "turns" and ins.compaction_mode == "turns":
        _cmp(d, "args.reset_interval", ins.reset_interval,
             getattr(args, "llm_reset_interval", rlm.MANTLE_RESET_INTERVAL), loc)
    cap = getattr(args, "max_spend_usd", None)
    if cap is not None and float(cap) > prereg.design.envelope_usd:
        d.append(Divergence("args.max_spend_usd", f"<= envelope {prereg.design.envelope_usd}",
                            cap, loc))
    seeds = tuple(int(s) for s in llm_seeds)
    campaign = set(prereg.design.campaign_seeds)
    non_smoke = [s for s in seeds if s != prereg.design.smoke_seed]
    if non_smoke and not set(non_smoke).issubset(campaign):
        extra = sorted(set(non_smoke) - campaign)
        d.append(Divergence("args.llm_seeds", f"subset of campaign seeds {sorted(campaign)}",
                            extra, loc))
    return d


def budget_binding(prereg: Prereg, p95_latency_s: float, margin: float = 0.2) -> list[Divergence]:
    """The horizon must fit inside the wall cap at the replay rate, and the
    step cap must not bind before the horizon at the observed p95 latency."""
    ins = prereg.instrument
    horizon = prereg.task.horizon
    d: list[Divergence] = []
    billed = horizon / ins.replay_rate
    allowed = ins.wall_cap_seconds * (1.0 - margin)
    if billed > allowed:
        d.append(Divergence(
            "budget.wall_cap", f"horizon/rate <= wall_cap*(1-margin) = {allowed:.0f} s",
            f"{billed:.0f} s", "horizon / replay_rate against wall_cap_seconds",
        ))
    if ins.llm_max_steps != 0:
        if p95_latency_s <= 0:
            d.append(Divergence("budget.step_cap", "p95 latency > 0", p95_latency_s, "p95_latency_s"))
        else:
            needed = horizon / (ins.replay_rate * p95_latency_s) * (1.0 + margin)
            if ins.llm_max_steps < needed:
                d.append(Divergence(
                    "budget.step_cap", f">= {needed:.0f} steps", ins.llm_max_steps,
                    "horizon / (replay_rate * p95) * (1+margin)",
                ))
    return d


def power_floor(prereg: Prereg) -> list[Divergence]:
    """Attainability: the exact sign-flip floor 2/2**n must clear alpha for the
    primary, and the futility look must precede the final n."""
    d: list[Divergence] = []
    p = prereg.design.primary
    floor = 2.0 / (2 ** p.n)
    if floor > p.alpha:
        d.append(Divergence("power.primary_floor", f"2/2**n <= alpha ({p.alpha})", floor, "design.primary"))
    fut = prereg.design.futility
    if fut.after_n >= p.n:
        d.append(Divergence("power.futility_look", f"after_n < primary n ({p.n})", fut.after_n, "design.futility"))
    return d


def as_manifest_block(prereg: Prereg) -> dict:
    """JSON-safe copy of the preregistration for manifests."""
    def convert(obj):
        if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
            return {k: convert(v) for k, v in dataclasses.asdict(obj).items()}
        if isinstance(obj, tuple):
            if obj and all(isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], str) for x in obj):
                return {k: convert(v) for k, v in obj}
            return [convert(x) for x in obj]
        if isinstance(obj, dict):
            return {str(k): convert(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [convert(x) for x in obj]
        return obj
    block = convert(prereg)
    block["drains"] = {level: dataclasses.asdict(dr) for level, dr in prereg.task.drains}
    return block


def main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Check the code against a preregistration.")
    parser.add_argument("--prereg", choices=sorted(PREREGS), default="amendment1")
    parser.add_argument("--p95-latency-s", type=float, default=3.11,
                        help="Observed replay-arm p95 provider latency in seconds for the step-cap check.")
    args = parser.parse_args(argv)
    prereg = PREREGS[args.prereg]
    divs = check_code_matches_prereg(prereg) + budget_binding(prereg, args.p95_latency_s) + power_floor(prereg)
    if not divs:
        print(f"{prereg.name}: code matches the preregistration; budget and power checks pass")
        return 0
    for div in divs:
        print(f"DIVERGENCE {div}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
