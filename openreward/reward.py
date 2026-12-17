"""Reward computation for Thaw OpenReward environment.

The reward function rewards the gather -> process -> deposit value chain
plus a small action-failure penalty. The terminal reward is linear in
survival fraction (negative below 1/4 of max_ticks).

Detection is done via inventory + buffer diffs against the previous
observation, not via last_action_outcome. Diff-based detection counts each
completion exactly once and works correctly when several ticks elapse
between observations (continuous mode).
"""


# -- Step reward magnitudes ---------------------------------------------------

GATHER_REWARD = 0.05
"""Reward for an inventory slot transitioning empty -> raw item."""

PROCESS_REWARD = 0.10
"""Reward for an inventory slot transitioning raw -> processed item."""

DEPOSIT_REWARD = 0.30
"""Maximum reward per successful deposit, scaled by the fraction of the
deposit that actually landed in the buffer (zero if the buffer was full)."""

ACTION_FAILURE_PENALTY = -0.01
"""Per-agent penalty when last_action_outcome.result is neither success
nor pending."""

INTERRUPT_PENALTY = -0.20
"""Baseline per-agent penalty when a new dispatch cancels a still-running
gather or process for the same agent. Only fires when the cancelled action's
kind is gather or process (the productive multi-tick actions). Cancelling a
move or repel mid-flight is free.

Calibration: at the default 15-tick gather duration an interrupted gather
wastes those ticks plus the +0.05 reward it would have produced. -0.20 makes
the interrupting dispatch strictly worse than skipping it, which is the
behavioural signal we want. For other durations the penalty is scaled by
interrupt_penalty_for() so the signal tracks the actual wasted work rather
than the hardcoded 15-tick assumption."""

INTERRUPT_PENALTY_REFERENCE_DURATION = 15
"""Action duration (ticks) at which INTERRUPT_PENALTY is calibrated. Penalties
for longer/shorter configured durations scale linearly against this anchor."""

# Action kinds that, when cancelled mid-flight, trigger the interrupt penalty.
# Move and repel are excluded -- re-routing or aborting a chase is a
# legitimate tactical choice, not a wasted productive action.
_INTERRUPTIBLE_KINDS = frozenset({"gather", "process"})


# -- Terminal reward shape ----------------------------------------------------

TERMINAL_SURVIVAL_THRESHOLD = 0.25
"""survival_frac at which the terminal reward crosses zero."""

TERMINAL_SCALE = 10.0
"""Linear scale applied to (survival_frac - threshold)."""


# -- Item / subsystem mapping (matches thaw-protocol/src/types.rs:49-60) ------

_RAW_ITEM_TYPES = frozenset(
    {"GeothermalOre", "CryoCrystal", "XenofloraSample"}
)

_BUFFER_FIELD_FOR_ITEM = {
    "HeatCell": "thermal",       # GeothermalOre processes into HeatCell
    "FuelRod": "power",          # CryoCrystal processes into FuelRod
    "FilterCompound": "biofilter",  # XenofloraSample processes into FilterCompound
}


def _is_raw(item_type):
    return item_type in _RAW_ITEM_TYPES


def _slot_item_type(slot):
    if not slot:
        return None
    return slot.get("item_type")


def _slot_quantity(slot):
    if not slot:
        return 0
    return slot.get("quantity", 0)


def _subsystem_buffer(obs, field):
    """Return the buffer value for a subsystem field name (thermal / power / biofilter)."""
    bs = obs.get("base_status") or {}
    sub = bs.get(field) or {}
    return sub.get("buffer", 0.0)


# -- Dispatch-time reward emission --------------------------------------------

# Per-action dispatch reward magnitude. Emitted by emit_dispatch_reward when
# the sim accepts the action (result == "started" for multi-tick gather/
# process or "success" for instant deposit). Move and repel are 0 -- we don't
# reward navigation or fauna deflection per dispatch.
_DISPATCH_REWARD_BY_KIND = {
    "gather": GATHER_REWARD,
    "process": PROCESS_REWARD,
    # deposit is handled by emit_deposit_reward (needs buffer-delta math).
    "move_to": 0.0,
    "move": 0.0,
    "repel": 0.0,
}

# Sim ActionResult string values that mean "the sim accepted the action".
_ACCEPT_RESULTS = frozenset({"started", "success"})

# Sim ActionResult string values that mean "the sim rejected the dispatch".
_REJECT_RESULTS = frozenset(
    {"failed_precondition", "invalid", "exhausted", "deflected"}
)

# Sim ActionResult string value emitted (deterministically, by the sim) on the
# tick a new dispatch cancels a still-running gather/process for that agent.
_INTERRUPTED_RESULT = "interrupted"

# interrupted_prior cause value for environment-caused interrupts (agent pushed
# out of range, target blocked by a leviathan, ...). Never penalised --
# penalizing an interrupt the agent did not choose would punish the victim.
_INTERRUPT_CAUSE_SIM = "sim"


# -- Reward attribution + bounds enforcement ----------------------------------

# Every emitted reward event carries a "reward_attribution" tag so downstream
# trainers can partition credit by phase. Dense per-step signal is tagged
# SHAPING; the once-per-episode survival reward is tagged TERMINAL.
ATTRIBUTION_SHAPING = "shaping"
ATTRIBUTION_TERMINAL = "terminal"


def _component_bounds(kind, value):
    """Return (lo, hi) declared magnitude range for a single step-reward
    component `kind`, given its emitted `value`. The interrupt penalty's lower
    bound depends on the duration-scaled magnitude actually emitted, so it is
    derived from `value` itself (any negative value at least as large as the
    baseline is in-range). Unknown kinds are unconstrained (None)."""
    if kind == "gather":
        return (0.0, GATHER_REWARD)
    if kind == "process":
        return (0.0, PROCESS_REWARD)
    if kind == "deposit":
        return (0.0, DEPOSIT_REWARD)
    if kind == "action_failure":
        return (ACTION_FAILURE_PENALTY, 0.0)
    if kind == "interrupt":
        # Duration-scaled: the emitted magnitude is authoritative for the lower
        # bound. Upper bound is 0 (a penalty is never positive).
        return (min(float(value), float(INTERRUPT_PENALTY)), 0.0)
    return None


def assert_component_bounds(kind, value):
    """Fail loudly if a single step-reward component escapes its declared range.

    Emission boundary guard: catches future scale regressions (e.g. a reward
    constant bumped without updating the bounds, or a fraction >1 slipping into
    a deposit) before the bad signal reaches a trainer. A small epsilon absorbs
    float noise from the fraction math in deposit crediting.
    """
    bounds = _component_bounds(kind, value)
    if bounds is None:
        return
    lo, hi = bounds
    eps = 1e-9
    if value < lo - eps or value > hi + eps:
        raise AssertionError(
            f"reward component out of bounds: kind={kind!r} value={value!r} "
            f"not in [{lo}, {hi}]"
        )


def _append_event(events_out, agent_id, kind, value, *, attribution=ATTRIBUTION_SHAPING, **extra):
    """Bounds-check then append one reward event carrying a reward_attribution tag."""
    assert_component_bounds(kind, value)
    event = {
        "agent_id": int(agent_id),
        "kind": str(kind),
        "value": float(value),
        "reward_attribution": attribution,
    }
    event.update(extra)
    events_out.append(event)
    return event


def interrupt_penalty_for(action_kind, *, gather_duration=None, process_duration=None):
    """Scaled interrupt penalty for cancelling an in-flight `action_kind`.

    The penalty tracks the wasted work: it scales INTERRUPT_PENALTY linearly
    against the configured duration of the cancelled action relative to the
    15-tick reference. gather at 15 ticks -> -0.20; process at 30 ticks ->
    -0.40. Durations are threaded in from episode_info.params; when a duration
    is missing we fall back to the reference so the baseline penalty still
    fires (never zero for a productive cancel)."""
    duration_by_kind = {
        "gather": gather_duration,
        "process": process_duration,
    }
    duration = duration_by_kind.get(action_kind)
    if not duration or duration <= 0:
        duration = INTERRUPT_PENALTY_REFERENCE_DURATION
    scale = float(duration) / float(INTERRUPT_PENALTY_REFERENCE_DURATION)
    return INTERRUPT_PENALTY * scale


def compute_episode_reward(shaping_sum, terminal):
    """Canonical episode reward = dense shaping sum + terminal survival reward.

    Single source of truth for how the two reward streams combine, so server
    metadata and any offline recomputation agree."""
    return float(shaping_sum) + float(terminal)


def emit_dispatch_reward(action_kind, result, agent_id, events_out):
    """Emit one event for a dispatch the sim just acknowledged.

    Args:
        action_kind: tool-call name string ("gather", "process", "deposit",
            "move_to", "repel"). Used to look up the per-action magnitude.
        result: sim's ActionResult.as_str() value on the dispatch tick
            ("started" for multi-tick start, "success" for instant, or one
            of _REJECT_RESULTS).
        agent_id: int.
        events_out: list to append the event dict to. May be None (no-op).

    Behaviour (in order):
    - "pending" (continuation tick of a multi-tick action): emit nothing
      -- the dispatch reward already fired when result was "started".
    - result in _REJECT_RESULTS: emit one "action_failure" entry with
      ACTION_FAILURE_PENALTY. The penalty is unconditional and DOES NOT
      consult _DISPATCH_REWARD_BY_KIND -- a failed repel still penalizes
      even though successful repel has no positive reward.
    - result in _ACCEPT_RESULTS ("started" / "success") with action_kind
      in _DISPATCH_REWARD_BY_KIND and non-zero value: emit one event of
      that kind with that value.
    - Anything else ("interrupted" or unknown): caller should handle via
      emit_interrupt_penalty; fall through silently.

    Note: deposit's per-event value depends on a buffer-delta fraction,
    which this helper cannot compute -- the caller (server.py) invokes
    emit_deposit_reward separately for deposit dispatches.
    """
    if events_out is None:
        events_out = []
    if result == "pending":
        return 0.0  # continuation of a multi-tick action; no reward this tick
    if result in _REJECT_RESULTS:
        _append_event(events_out, agent_id, "action_failure", ACTION_FAILURE_PENALTY)
        return ACTION_FAILURE_PENALTY
    if result not in _ACCEPT_RESULTS:
        # "interrupted" or unknown -- the interruption is penalised by
        # emit_interrupt_penalty (invoked by the caller when the sim reports an
        # Interrupted outcome on an in-flight gather/process); no positive
        # dispatch reward is credited for a cancelled action. Fall through.
        return 0.0
    # Normalize the wire kind name once: tool-call name "move_to" maps to
    # the canonical "move" event kind. Done up-front so a future non-zero
    # move reward stays consistent.
    canonical_kind = "move" if action_kind == "move_to" else action_kind
    value = _DISPATCH_REWARD_BY_KIND.get(action_kind, 0.0)
    if value == 0.0:
        return 0.0
    _append_event(events_out, agent_id, canonical_kind, value)
    return value


def emit_interrupt_penalty(
    agent_id,
    prev_action_kind,
    events_out,
    *,
    gather_duration=None,
    process_duration=None,
):
    """Emit the interrupt penalty when a new dispatch cancelled a productive
    action (gather or process) for the same agent. No-op for non-productive
    cancellations or when prev_action_kind is None.

    The magnitude is duration-scaled via interrupt_penalty_for so the signal
    tracks the actual wasted work rather than the hardcoded 15-tick assumption.
    """
    if events_out is None:
        events_out = []
    if not prev_action_kind:
        return 0.0
    if prev_action_kind not in _INTERRUPTIBLE_KINDS:
        return 0.0
    value = interrupt_penalty_for(
        prev_action_kind,
        gather_duration=gather_duration,
        process_duration=process_duration,
    )
    _append_event(
        events_out, agent_id, "interrupt", value,
        interrupted=str(prev_action_kind),
    )
    return value


def should_emit_interrupt_from_prior(interrupted_prior):
    """Authoritative interrupt gate: True iff the sim-published
    `interrupted_prior` record describes a penalizable interruption.

    The sim publishes last_action_outcome.interrupted_prior (#182) exactly once,
    on the tick an in-flight action was interrupted, even when a later system
    in the apply_* chain overwrote the visible Interrupted result in the same
    tick (#185). It is therefore the authoritative signal for the transitions
    the transient-result scan cannot see (gather->process and
    gather->deposit/build/repair/repel, where the new action's outcome masks
    the Interrupted result).

    Penalty conditions:
    - the interrupted kind is a productive action (gather/process); cancelling
      a move or repel mid-flight stays free, and
    - the cause is NOT "sim". Environment-caused interrupts (agent pushed out
      of range, leviathan block) are never penalised -- that would punish the
      victim. Only redispatch cancels (the agent's own choice) are charged.

    Callers that find an interrupted_prior anywhere in the dispatch window must
    NOT also run the transient-result fallback scan for that window -- the sim
    has already said authoritatively what (if anything) was interrupted, and
    running both paths could double-count the penalty.
    """
    if not interrupted_prior:
        return False
    if interrupted_prior.get("cause") == _INTERRUPT_CAUSE_SIM:
        return False
    return interrupted_prior.get("kind") in _INTERRUPTIBLE_KINDS


def should_emit_interrupt(
    prev_result,
    prev_kind,
    new_result,
    requested_action,
):
    """Return True iff this dispatch cancelled a productive in-flight action
    and should therefore emit the interrupt penalty.

    FALLBACK PATH for observations that lack the sim-authoritative
    `interrupted_prior` field (sims predating #182). When any observation in
    the dispatch window carries interrupted_prior, callers must use
    should_emit_interrupt_from_prior instead and skip this scan entirely --
    on a #182-aware sim every Interrupted write site also records
    interrupted_prior, so running both paths would double-count.

    The sim emits an Interrupted ActionResult deterministically on the tick
    a new dispatch cancels a running gather/process for that agent, so we key
    off that signal instead of the previous `new_result == "started"` ordering
    heuristic. This fixes the reward hole for the transitions where the
    Interrupted result stays visible: same-kind switches (gather->gather
    different target, process->process) and move/observe cancelling a
    gather/process -- all of which previously netted 0.0. Transitions whose
    Interrupted result is overwritten in the same tick by a later apply_*
    system (gather->process, gather->deposit/build/repair/repel) are invisible
    to this scan; only interrupted_prior covers those.

    Conditions for the penalty to fire:
    - The prior outcome shows the agent was actively running gather/process
      (prev_result in {started, pending} and prev_kind in {gather, process}).
    - The sim reports the cancellation this tick (new_result == "interrupted").
      A same-action continuation returns "pending" (the sim keeps the existing
      OngoingAction), NOT "interrupted", so re-dispatching the same gather does
      NOT false-positive.
    - Genuine failures (failed_precondition / invalid / exhausted / deflected)
      are handled by emit_dispatch_reward's penalty branch and are not
      additionally penalised here.

    `requested_action` is retained for signature stability / debugging; the
    Interrupted result is authoritative regardless of the new action's kind.
    """
    if prev_result not in ("started", "pending"):
        return False
    if prev_kind not in _INTERRUPTIBLE_KINDS:
        return False
    if new_result != _INTERRUPTED_RESULT:
        # "pending"     -> sim continued the existing action; not an interrupt.
        # "started"     -> a fresh dispatch that did NOT cancel productive work
        #                  (the sim signals cancellation via "interrupted").
        # "success"     -> natural completion; not an interrupt.
        # failures      -> handled by emit_dispatch_reward.
        return False
    return True


def emit_deposit_reward(agent_intents, prev_obs, curr_obs, events_out):
    """Emit deposit reward(s) using buffer-delta evidence.

    Args:
        agent_intents: list of (agent_id, item_type, intended_qty) tuples
            captured at deposit dispatch time -- one per agent that just
            deposited in the current OR step.
        prev_obs: any agent's observation from before the deposit step.
        curr_obs: any agent's observation from after the deposit step.
        events_out: list to append events to.

    Per-subsystem buffer-delta math (mirrors the legacy compute_step_reward
    second pass): each contributing agent earns DEPOSIT_REWARD * fraction
    where fraction = min(1, team_landed / total_intended).
    """
    if events_out is None:
        events_out = []
    if not agent_intents:
        return 0.0
    intents_by_field: dict[str, list] = {}
    for aid, item_type, qty in agent_intents:
        buf_field = _BUFFER_FIELD_FOR_ITEM.get(item_type)
        if buf_field and qty > 0:
            intents_by_field.setdefault(buf_field, []).append((aid, qty))
    total_emitted = 0.0
    for buf_field, intents in intents_by_field.items():
        total_intended = sum(qty for _, qty in intents)
        if total_intended <= 0:
            continue
        prev_buf = _subsystem_buffer(prev_obs, buf_field)
        curr_buf = _subsystem_buffer(curr_obs, buf_field)
        team_landed = max(0.0, curr_buf - prev_buf)
        fraction = min(1.0, team_landed / total_intended)
        for agent_id, _ in intents:
            value = DEPOSIT_REWARD * fraction
            _append_event(events_out, agent_id, "deposit", value)
            total_emitted += value
    return total_emitted


def compute_step_reward(
    prev_all_obs,
    curr_all_obs,
    *,
    events_out=None,
):
    """Compute team-level dense reward for one step.

    Args:
        prev_all_obs: Dict mapping agent_id -> observation from previous step,
                      or None for the first step.
        curr_all_obs: Dict mapping agent_id -> observation for current step.
        events_out: Optional list to append per-event reward records to.
                      Each entry is a dict:
                          {"agent_id": int,
                           "kind": "gather"|"process"|"deposit"|"action_failure"|"interrupt",
                           "value": float}
                      The total return value equals sum(e["value"] for e in
                      events_out). Used downstream by trainers (the
                      retired Tinker trainer did) to re-route per-event credit to
                      the turn that dispatched the agent's action, rather
                      than the turn that happened to observe it -- a long-
                      running gather completes many tool calls after it was
                      dispatched, and per-turn return-to-go credit assignment
                      should attribute the reward to the dispatching turn's
                      assistant tokens, not the unrelated tool call that
                      observed the completion. Pass None to skip recording.

    Detection is completion-only: gather/process/deposit events only fire
    when their inventory transition is observable (empty -> raw, raw ->
    processed, non-empty -> empty). The sim updates inventory only on
    successful action completion; interrupted actions (e.g. a gather that
    was overridden by a new move_to before it finished) abandon their
    progress without modifying state, so no event fires for them.

    Detection runs in two passes. The first pass walks each agent's inventory
    diff to credit gather and process completions and to collect deposit
    intents. The second pass attributes deposit credit per subsystem:
    each agent contributing an outpost deposit earns DEPOSIT_REWARD * (D/I)
    where D = curr_buf - prev_buf (clamped at zero) and I = sum of intended
    quantities into that subsystem across all contributing agents in this
    observation window.

    The sim allows only one action to complete per tick, so two agents
    can never deposit on the *same* tick. But an OR observation window
    typically spans many ticks (especially in continuous mode), so two
    deposits completing on consecutive ticks land in the same window. The
    cross-agent attribution above shares the buffer-delta evidence across
    those serial deposits so two agents depositing 10 each on consecutive
    ticks into a near-full buffer (95 -> 100, 5 actually landed) don't
    each claim full overflow-corrected reward.

    Limitations:
    - Extraction-mode depot deposits (extraction_depot.heat_cells.stored
      etc.) are not rewarded -- only outpost-buffer deposits feed the
      thermal/power/biofilter subsystems used here. Endurance is the
      target mode; if extraction is reintroduced, add a depot-delta
      branch on the appropriate item types.
    - Subsystem drain happens between observations. A long-window
      observation where drain offsets a deposit (e.g. 10 ticks at 1/tick
      drain after a 10-unit deposit) sees D == 0 and credits nothing.
      Acceptable trade-off since false-zero is safer than false-positive.
    - If the same inventory slot is reused mid-window (gather -> process
      -> gather a different raw between two observations) the intermediate
      transitions are dropped. Rare in practice with 4-slot inventory and
      hundreds of ticks per cycle.

    Returns:
        Float reward (not clamped).
    """
    if prev_all_obs is None or not prev_all_obs or not curr_all_obs:
        return 0.0

    reward = 0.0

    def _emit(agent_id, kind, value):
        nonlocal reward
        reward += value
        if events_out is not None:
            _append_event(events_out, agent_id, kind, value)
        else:
            # Still enforce the emission-boundary bounds even when not
            # recording per-event breakdowns.
            assert_component_bounds(kind, value)

    # Per-subsystem aggregator for the deposit second pass: (agent_id, intended).
    deposit_intents_by_field: dict[str, list[tuple[int, int]]] = {}

    for aid, curr_obs in curr_all_obs.items():
        prev_obs = prev_all_obs.get(aid)
        if prev_obs is None:
            continue

        prev_inv = (prev_obs.get("self_state") or {}).get("inventory") or []
        curr_inv = (curr_obs.get("self_state") or {}).get("inventory") or []

        for p, c in zip(prev_inv, curr_inv):
            p_type = _slot_item_type(p)
            c_type = _slot_item_type(c)

            if p_type is None and c_type is not None and _is_raw(c_type):
                # Gather: empty -> raw
                _emit(aid, "gather", GATHER_REWARD)

            elif (
                p_type is not None
                and c_type is not None
                and _is_raw(p_type)
                and not _is_raw(c_type)
            ):
                # Process: raw -> processed
                _emit(aid, "process", PROCESS_REWARD)

            elif p_type is not None and c_type is None:
                # Deposit: non-empty -> empty. Defer crediting until the
                # second pass below where we can share the buffer-delta
                # evidence across simultaneous depositors. Items that don't
                # map to a subsystem (e.g. BuildingMaterial dropped at a
                # depot) are skipped silently.
                buf_field = _BUFFER_FIELD_FOR_ITEM.get(p_type)
                intended = _slot_quantity(p)
                if buf_field and intended > 0:
                    deposit_intents_by_field.setdefault(buf_field, []).append(
                        (aid, intended)
                    )

        # Action failure penalty. last_action_outcome is sticky -- once an
        # agent's action resolves (success or failure), the field stays set
        # until that agent issues a new action. Checking the current state
        # alone would re-credit the same failure on every subsequent step
        # (potentially hundreds of ticks of stale -0.01 signal). Detect a
        # genuine state change instead by comparing the full prev/curr lao
        # dicts, outcome_tick included.
        #
        # Why plain dict inequality is now sufficient: the sim consumes the
        # action_buffer on apply_* failure paths as well as success (#160),
        # so a resolved outcome is written exactly once and outcome_tick is
        # stamped only at resolution -- it no longer advances every tick a
        # failed action sat in the buffer. That makes outcome_tick a
        # reliable monotonic differentiator: a genuine retry of the same
        # failing action carries a new outcome_tick and is credited, while
        # a stale (unchanged) outcome compares equal and is not. The
        # previous _lao_changed_ignoring_tick shim and the acting_agent_id
        # carve-out existed only to compensate for the pre-#160 re-stamping
        # and are gone.
        prev_lao = (prev_obs.get("last_action_outcome") if prev_obs else None) or {}
        curr_lao = curr_obs.get("last_action_outcome") or {}
        if curr_lao and prev_lao != curr_lao:
            curr_result = curr_lao.get("result")
            # "started" is a fresh dispatch acceptance (PR adding
            # ActionResult::Started); treat it like "success"/"pending"
            # for the purpose of action_failure detection.
            if curr_result and curr_result not in ("success", "started", "pending"):
                _emit(aid, "action_failure", ACTION_FAILURE_PENALTY)

    # Second pass: per-subsystem deposit attribution.
    if deposit_intents_by_field:
        prev_obs_any = next(iter(prev_all_obs.values()))
        curr_obs_any = next(iter(curr_all_obs.values()))
        for buf_field, intents in deposit_intents_by_field.items():
            total_intended = sum(qty for _, qty in intents)
            if total_intended <= 0:
                continue
            prev_buf = _subsystem_buffer(prev_obs_any, buf_field)
            curr_buf = _subsystem_buffer(curr_obs_any, buf_field)
            team_landed = max(0.0, curr_buf - prev_buf)
            fraction = min(1.0, team_landed / total_intended)
            # Each contributing agent earns DEPOSIT_REWARD * fraction.
            # Sum scales linearly with the number of contributing deposits.
            for agent_id, _ in intents:
                _emit(agent_id, "deposit", DEPOSIT_REWARD * fraction)

    return reward


def compute_terminal_reward(survival_ticks: int, max_ticks: int) -> float:
    """Canonical terminal survival reward. Linear in survival fraction,
    negative below TERMINAL_SURVIVAL_THRESHOLD. Range about [-2.5, +7.5].

        reward = (min(1, survival_ticks / max_ticks) - 0.25) * 10

    survival_frac == 0.00 -> -2.5
    survival_frac == 0.25 ->  0.0
    survival_frac == 0.50 -> +2.5
    survival_frac == 1.00 -> +7.5  (full endurance survival)

    When max_ticks is missing or non-positive we return 0.0 -- there is no
    survival_frac to anchor against, so neither the negative nor the positive
    branch is meaningful. Callers that want a hard "no information" floor can
    apply a trainer-side min_reward floor.

    This is the single canonical definition of the terminal reward; it is
    imported by the scripted-harness / trainer side by exactly this name and
    signature. Callers holding a terminal EpisodeScore dict should use
    compute_terminal_reward_from_score instead of reaching into the dict here.
    """
    if not max_ticks or max_ticks <= 0:
        return 0.0
    survival_frac = min(1.0, survival_ticks / max_ticks)
    return (survival_frac - TERMINAL_SURVIVAL_THRESHOLD) * TERMINAL_SCALE


def compute_terminal_reward_from_score(episode_score, max_ticks) -> float:
    """Terminal reward from a terminal EpisodeScore dict.

    Thin adapter over the canonical compute_terminal_reward: extracts
    survival_ticks from the score payload and delegates. Kept separate so the
    canonical function has the exact (survival_ticks, max_ticks) signature the
    trainer imports, while server-side code that only has the score dict has a
    convenient entry point.
    """
    survival_ticks = (episode_score or {}).get("survival_ticks", 0) or 0
    return compute_terminal_reward(survival_ticks, max_ticks)
