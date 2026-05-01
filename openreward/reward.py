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
"""Per-agent penalty when a new dispatch cancels a still-running gather or
process for the same agent. Only fires when the cancelled action's kind is
gather or process (the productive multi-tick actions). Cancelling a move
or repel mid-flight is free.

Calibration: gather costs 15 ticks; an interrupted gather wastes those
ticks plus the +0.05 reward it would have produced. -0.20 makes the
interrupting dispatch strictly worse than skipping it, which is the
behavioural signal we want."""

# Action kinds that, when cancelled mid-flight, trigger INTERRUPT_PENALTY.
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
        events_out.append({
            "agent_id": int(agent_id),
            "kind": "action_failure",
            "value": float(ACTION_FAILURE_PENALTY),
        })
        return ACTION_FAILURE_PENALTY
    if result not in _ACCEPT_RESULTS:
        # "interrupted" or unknown -- caller should handle interruption via
        # emit_interrupt_penalty; fall through silently.
        return 0.0
    # Normalize the wire kind name once: tool-call name "move_to" maps to
    # the canonical "move" event kind. Done up-front so a future non-zero
    # move reward stays consistent.
    canonical_kind = "move" if action_kind == "move_to" else action_kind
    value = _DISPATCH_REWARD_BY_KIND.get(action_kind, 0.0)
    if value == 0.0:
        return 0.0
    events_out.append({
        "agent_id": int(agent_id),
        "kind": str(canonical_kind),
        "value": float(value),
    })
    return value


def emit_interrupt_penalty(agent_id, prev_action_kind, events_out):
    """Emit INTERRUPT_PENALTY when a new dispatch cancelled a productive
    action (gather or process) for the same agent. No-op for non-productive
    cancellations or when prev_action_kind is None.
    """
    if events_out is None:
        events_out = []
    if not prev_action_kind:
        return 0.0
    if prev_action_kind not in _INTERRUPTIBLE_KINDS:
        return 0.0
    events_out.append({
        "agent_id": int(agent_id),
        "kind": "interrupt",
        "value": float(INTERRUPT_PENALTY),
        "interrupted": str(prev_action_kind),
    })
    return INTERRUPT_PENALTY


def should_emit_interrupt(
    prev_result,
    prev_kind,
    new_result,
    requested_action,
):
    """Return True iff this dispatch should emit INTERRUPT_PENALTY.

    OR-side heuristic for "did this dispatch cancel a productive in-flight
    action?" (until the sim-authoritative `interrupted_prior` wire field is
    plumbed end-to-end -- see TODO in server.py).

    Conditions for the penalty to fire:
    - The prior outcome shows the agent was actively running gather/process
      (prev_result in {started, pending} and prev_kind in {gather, process}).
    - The sim accepted a NEW action this tick (new_result == "started").
      Crucially, NOT "pending": when the model re-dispatches the SAME
      gather/process while it is mid-flight, the sim continues the existing
      OngoingAction and returns "pending" (not "started"). Treating that as
      an interruption would false-positive every same-action re-dispatch.
    - The dispatched kind is different from the prior kind, OR the new
      result is "started" with a different action -- the same-kind
      continuation case is already excluded by the new_result == "started"
      gate above (sim returns "pending" for continuations).
    - Failure outcomes (failed_precondition / invalid / exhausted) are
      handled by emit_dispatch_reward's penalty branch and are not
      additionally penalised as interruptions.
    """
    if prev_result not in ("started", "pending"):
        return False
    if prev_kind not in _INTERRUPTIBLE_KINDS:
        return False
    if new_result != "started":
        # "pending"  -> sim continued the existing action (same-kind
        #               re-dispatch); not an interruption.
        # "success"  -> sync-mode completion of a fresh dispatch; the prior
        #               action already resolved, this is not an interrupt.
        # failures   -> handled by emit_dispatch_reward.
        return False
    if prev_kind == requested_action:
        # Same action kind dispatched fresh (e.g. gather A -> gather B).
        # The sim's apply_gather will treat different-target as interrupt;
        # same-target as continuation. Without sim-authoritative
        # interrupted_prior we cannot disambiguate, so skip the penalty for
        # same-kind dispatches and rely on the sim's own interruption
        # detection landing in a follow-up PR.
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
            events_out.append({
                "agent_id": int(agent_id),
                "kind": "deposit",
                "value": float(value),
            })
            total_emitted += value
    return total_emitted


_LAO_STALE_GATE_FIELDS = ("action_submitted", "action_executed", "result", "detail")


def _lao_changed_ignoring_tick(prev_lao, curr_lao):
    """Compare two last_action_outcome dicts on the fields that matter for
    stale detection. Excludes outcome_tick because the sim re-stamps it on
    every tick a failed action is in the buffer (apply_* failure paths
    don't consume the action_buffer; only success paths do). With
    outcome_tick included, two consecutive observations of the same failure
    would compare unequal and the failure would be re-credited every tick.
    With outcome_tick excluded, the comparison only fires on genuine
    action / result / detail changes.
    """
    return any(
        prev_lao.get(field) != curr_lao.get(field)
        for field in _LAO_STALE_GATE_FIELDS
    )


def compute_step_reward(
    prev_all_obs,
    curr_all_obs,
    *,
    acting_agent_id=None,
    events_out=None,
):
    """Compute team-level dense reward for one step.

    Args:
        prev_all_obs: Dict mapping agent_id -> observation from previous step,
                      or None for the first step.
        curr_all_obs: Dict mapping agent_id -> observation for current step.
        acting_agent_id: Optional id of the agent whose tool call triggered
                      this reward computation. For that agent, the action-
                      failure check skips the prev/curr lao dict-equality
                      stale gate -- we know that agent just dispatched, so
                      a byte-identical lao (e.g. retrying the same failing
                      action with the same params) is still a fresh failure
                      that should be credited. Other agents continue to use
                      dict equality (their lao only changes when their queued
                      action resolves between observations).
        events_out: Optional list to append per-event reward records to.
                      Each entry is a dict:
                          {"agent_id": int,
                           "kind": "gather"|"process"|"deposit"|"action_failure"|"interrupt",
                           "value": float}
                      The total return value equals sum(e["value"] for e in
                      events_out). Used downstream by trainers (see
                      tools/tinker/main.py) to re-route per-event credit to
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
            events_out.append({
                "agent_id": int(agent_id),
                "kind": kind,
                "value": float(value),
            })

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
        # genuine state change instead by comparing prev/curr lao while
        # ignoring outcome_tick.
        #
        # Why exclude outcome_tick from the equality check: the sim re-fires
        # a failed action's outcome every tick (the action_buffer is only
        # consumed on success), so outcome_tick advances each tick even when
        # the agent didn't dispatch anything new. We want stale detection
        # to be based on whether action / result / detail actually changed,
        # not on whether the sim re-stamped the tick. outcome_tick is still
        # useful as a wire-level monotonic differentiator (any downstream
        # consumer that wants to detect distinct retries can read it
        # directly), but the dict-equality gate here ignores it.
        #
        # Exception: the calling agent (acting_agent_id) just dispatched a
        # new action -- treat their lao as fresh even if action/result/detail
        # are byte-identical to prev (an agent retrying the same failing
        # action with identical params; without this carve-out, the second
        # failure would be silently dropped).
        prev_lao = (prev_obs.get("last_action_outcome") if prev_obs else None) or {}
        curr_lao = curr_obs.get("last_action_outcome") or {}
        if curr_lao:
            is_calling_agent = acting_agent_id is not None and aid == acting_agent_id
            if is_calling_agent or _lao_changed_ignoring_tick(prev_lao, curr_lao):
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


def compute_terminal_reward(episode_score, *, max_ticks=None, **_):
    """Linear in survival fraction, negative below TERMINAL_SURVIVAL_THRESHOLD.

    survival_frac == 0.00 -> -2.5
    survival_frac == 0.25 ->  0.0
    survival_frac == 0.50 -> +2.5
    survival_frac == 1.00 -> +7.5  (full endurance survival)

    When max_ticks is missing or non-positive we return 0.0 -- there is no
    survival_frac to anchor against, so neither the negative nor the positive
    branch is meaningful. Callers that want a hard "no information" floor can
    apply tinker's min_reward env knob.

    The **_ kwargs swallow lets older callers passing completion_bonus= keep
    working without raising. This is a transitional shim; once no in-tree
    caller passes the old kwarg, drop the swallow so unknown kwargs surface
    as TypeError instead of silently being ignored.
    """
    if not max_ticks or max_ticks <= 0:
        return 0.0
    survival_ticks = episode_score.get("survival_ticks", 0)
    survival_frac = min(1.0, survival_ticks / max_ticks)
    return (survival_frac - TERMINAL_SURVIVAL_THRESHOLD) * TERMINAL_SCALE
