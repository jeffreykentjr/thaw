"""Reward computation for Thaw OpenReward environment.

Computes team-level per-step dense rewards and terminal rewards from
episode scores.
"""


def _get_base_status(obs):
    """Extract base_status from an observation dict."""
    return obs.get("base_status", {})


def _buffer_frac(subsystem):
    """Return buffer fraction for a subsystem status dict."""
    buf = subsystem.get("buffer", 0.0)
    bmax = subsystem.get("buffer_max", 100.0)
    if bmax <= 0:
        return 0.0
    return buf / bmax


def _agent_is_exhausted(obs):
    """Check if the agent in this observation is exhausted."""
    ss = obs.get("self_state") or {}
    return ss.get("is_exhausted", False)


def _last_action_result(obs):
    """Return (action_type, result) from last_action_outcome, or (None, None)."""
    lao = obs.get("last_action_outcome")
    if not lao:
        return None, None
    executed = lao.get("action_executed", {})
    return executed.get("action_type"), lao.get("result")


def compute_step_reward(prev_all_obs, curr_all_obs):
    """Compute team-level dense reward for one step.

    Args:
        prev_all_obs: Dict mapping agent_id -> observation from previous step,
                      or None for the first step.
        curr_all_obs: Dict mapping agent_id -> observation for current step.

    Returns:
        Float reward (not clamped).
    """
    if prev_all_obs is None or not prev_all_obs or not curr_all_obs:
        return 0.0

    reward = 0.0

    # Pick any agent's obs for base status (same for all agents).
    prev_any = next(iter(prev_all_obs.values()))
    curr_any = next(iter(curr_all_obs.values()))
    prev_bs = _get_base_status(prev_any)
    curr_bs = _get_base_status(curr_any)

    # 1. Base integrity delta
    prev_integrity = prev_bs.get("integrity", 100.0)
    curr_integrity = curr_bs.get("integrity", 100.0)
    reward += 0.1 * (curr_integrity - prev_integrity) / 100.0

    # 2. Deposit reward (criticality-weighted, proportional to delta)
    # Reward scales with both how much buffer increased AND how critical
    # the buffer was. Prevents micro-deposit farming.
    for sub_name in ("thermal", "power", "biofilter"):
        prev_sub = prev_bs.get(sub_name, {})
        curr_sub = curr_bs.get(sub_name, {})
        prev_buf = prev_sub.get("buffer", 0.0)
        curr_buf = curr_sub.get("buffer", 0.0)
        bmax = curr_sub.get("buffer_max", 0.0)
        if curr_buf > prev_buf and bmax > 0:
            delta_frac = (curr_buf - prev_buf) / bmax
            prev_frac = prev_buf / bmax
            reward += 0.2 * delta_frac * (1.0 - prev_frac)

    # Extraction depot: reward for stored goods increasing
    prev_depot = prev_bs.get("extraction_depot")
    curr_depot = curr_bs.get("extraction_depot")
    if prev_depot and curr_depot:
        for resource_key in ("heat_cells", "fuel_rods", "filter_compound"):
            prev_stored = prev_depot.get(resource_key, {}).get("stored", 0)
            curr_stored = curr_depot.get(resource_key, {}).get("stored", 0)
            if curr_stored > prev_stored:
                required = curr_depot.get(resource_key, {}).get("required", 1)
                if required > 0:
                    prev_frac = prev_stored / required
                    reward += 0.2 * (1.0 - prev_frac)

    # Per-agent components
    for aid in curr_all_obs:
        curr_obs = curr_all_obs[aid]
        prev_obs = prev_all_obs.get(aid)

        # 3. Team exhaustion penalty
        if prev_obs is not None:
            was_exhausted = _agent_is_exhausted(prev_obs)
            is_exhausted = _agent_is_exhausted(curr_obs)
            if is_exhausted and not was_exhausted:
                reward -= 0.02

        # 4. Action failure penalty
        action_type, result = _last_action_result(curr_obs)
        if result is not None and result not in ("success", "pending"):
            reward -= 0.01

        # 5. Throughput proxy
        if result == "success" and action_type in ("gather", "process"):
            reward += 0.01

    return reward


def compute_terminal_reward(
    episode_score,
    *,
    max_ticks=None,
    completion_bonus=0.5,
):
    """Terminal reward graded by outcome and survival fraction.

    win     -> survival_frac (1.0 by construction) + completion_bonus, then * efficiency
    loss    -> survival_frac * efficiency  (graded; dying late > dying early)
    partial -> (0.3 + 0.4 * extraction_completion) * efficiency  (extraction mode)
    timeout -> survival_frac * efficiency  (extraction/scenario only after the
               sim labels endurance max_ticks as "win")

    Args:
        episode_score: Dict with EpisodeScore fields (outcome, survival_ticks,
                       extraction_completion, communication_efficiency,
                       energy_efficiency).
        max_ticks: Episode max_ticks from EpisodeInfo, used to compute
                   survival_frac. None disables survival shaping (returns 0
                   for win/loss/timeout outcomes).
        completion_bonus: Added to the win base when survival_frac reaches 1.0.

    Returns:
        Float reward. Not clamped; callers can apply tinker's
        min_reward/max_reward env knobs if a hard ceiling is needed.
    """
    outcome = episode_score.get("outcome", "loss")
    survival_ticks = episode_score.get("survival_ticks", 0)
    survival_frac = (
        min(1.0, survival_ticks / max_ticks)
        if max_ticks and max_ticks > 0
        else 0.0
    )

    if outcome == "win":
        base = survival_frac + completion_bonus
    elif outcome == "loss":
        base = survival_frac
    elif outcome == "partial":
        ext = episode_score.get("extraction_completion") or 0.0
        base = 0.3 + 0.4 * ext
    elif outcome == "timeout":
        base = survival_frac
    else:
        base = 0.0

    comm_eff_raw = episode_score.get("communication_efficiency")
    comm_eff = min(1.0, comm_eff_raw / 0.5) if comm_eff_raw is not None else 0.5

    energy_eff_raw = episode_score.get("energy_efficiency")
    energy_eff = min(1.0, energy_eff_raw / 0.1) if energy_eff_raw is not None else 0.5

    multiplier = 0.5 + 0.25 * comm_eff + 0.25 * energy_eff

    return base * multiplier
