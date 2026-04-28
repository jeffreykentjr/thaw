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


def compute_terminal_reward(episode_score, *, timeout_is_win_reward=None):
    """Compute terminal reward from the EpisodeScore dict.

    Args:
        episode_score: Dict with fields from EpisodeScore (outcome,
                       extraction_completion, communication_efficiency,
                       energy_efficiency, etc.)
        timeout_is_win_reward: When not None, an episode whose outcome is
                       "timeout" returns this value directly (no efficiency
                       multiplier, no [0, 1] clamp). Use to incentivize
                       endurance-mode survival to max_ticks: in those configs
                       reaching max_ticks without integrity collapse is
                       semantically a win, but the sim labels it "timeout"
                       because there is no explicit win trigger. Set this
                       large (e.g. 10.0) for training so PPO sees a clear
                       terminal signal for full-duration survival; leave None
                       for paper-faithful evaluation.

    Returns:
        Float reward. Normally clamped to [0.0, 1.0]; when
        timeout_is_win_reward fires, the unclamped override value is
        returned instead.
    """
    outcome = episode_score.get("outcome", "loss")

    if outcome == "timeout" and timeout_is_win_reward is not None:
        return float(timeout_is_win_reward)

    outcome_base = {
        "win": 1.0,
        "loss": 0.0,
        "timeout": 0.2,
        "partial": 0.3,
    }
    base = outcome_base.get(outcome, 0.0)

    if outcome == "partial":
        extraction_completion = episode_score.get("extraction_completion")
        if extraction_completion is not None:
            base = 0.3 + 0.4 * extraction_completion

    # Efficiency multiplier (0.5-1.0 range)
    comm_eff_raw = episode_score.get("communication_efficiency")
    if comm_eff_raw is not None:
        comm_eff = min(1.0, comm_eff_raw / 0.5)
    else:
        comm_eff = 0.5

    energy_eff_raw = episode_score.get("energy_efficiency")
    if energy_eff_raw is not None:
        energy_eff = min(1.0, energy_eff_raw / 0.1)
    else:
        energy_eff = 0.5

    multiplier = 0.5 + 0.25 * comm_eff + 0.25 * energy_eff

    return max(0.0, min(1.0, base * multiplier))
