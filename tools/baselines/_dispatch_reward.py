"""Dispatch-time reward emission shared by the standalone baselines.

Mirrors the per-event reward block from `openreward.server.step()`
post-PR #174. Used by both `heuristic_agent.py` and `dp_replay_agent.py`
so the two agents stay in lock-step on attribution semantics.

The "previous" reference for interrupt detection and deposit-intent
reconstruction is the agent's obs immediately BEFORE `send_action` (the
local `dispatched_obs` variable in each agent loop), NOT a post-advance
per-agent prev like server.step uses. server.step blocks for multi-tick
actions so its prev_all_obs[aid] reflects the END of the previous tool
call (e.g. slot=processed after a 30-tick process completes); our agents
only advance 1 tick per dispatch, so a post-advance prev would still
show mid-action state for multi-tick gather/process and break deposit
attribution.
"""

from __future__ import annotations

from openreward.reward import (
    emit_dispatch_reward,
    emit_deposit_reward,
    emit_interrupt_penalty,
    should_emit_interrupt,
)

# Canonical terminal-reward helper (A4 contract). The openreward agent owns
# openreward/reward.py and is standardizing on the signature
# `compute_terminal_reward(survival_ticks: int, max_ticks: int) -> float`
# (range about [-2.5, +7.5]). We import it here so the scripted baselines
# share the SAME terminal constants as the LLM/RL reward path and never
# re-hardcode TERMINAL_SCALE / threshold. The import is guarded so the
# baselines still run in a worktree where openreward may be mid-edit.
try:
    from openreward.reward import compute_terminal_reward as _compute_terminal_reward
except Exception:  # pragma: no cover - import-availability shim
    _compute_terminal_reward = None


def terminal_reward_available() -> bool:
    """True iff openreward.reward.compute_terminal_reward imported."""
    return _compute_terminal_reward is not None


def terminal_reward_for(survival_ticks, max_ticks) -> float:
    """Terminal survival reward via the canonical openreward helper.

    Primary path uses the A4 contract signature
    `compute_terminal_reward(survival_ticks, max_ticks)`. During the
    migration window a worktree may still expose the pre-A4 signature
    `compute_terminal_reward(episode_score_dict, *, max_ticks=...)`; we fall
    back to that form on TypeError so the SAME helper (same constants) is
    used either way. Returns 0.0 when the helper is unavailable or when
    inputs are missing (no survival_frac to anchor against).
    """
    if _compute_terminal_reward is None:
        return 0.0
    if not max_ticks or survival_ticks is None:
        return 0.0
    try:
        return float(_compute_terminal_reward(int(survival_ticks), int(max_ticks)))
    except TypeError:
        # Pre-A4 signature: (episode_score_dict, *, max_ticks=...).
        return float(
            _compute_terminal_reward(
                {"survival_ticks": int(survival_ticks)}, max_ticks=int(max_ticks)
            )
        )


def emit_dispatch_events(
    *,
    requested: str,
    agent_id: int,
    agent_prev_obs: dict | None,
    agent_curr_obs: dict | None,
) -> tuple[float, list[dict]]:
    """Compute per-event reward for one dispatched action.

    Args:
        requested: tool-call name string ("move_to", "gather", "process",
            "deposit", "repel", ...). The agents normalize via
            `_action_request_name(payload)` before passing in.
        agent_id: int.
        agent_prev_obs: this agent's observation immediately BEFORE
            `send_action` for this dispatch (the `dispatched_obs` local).
            None / empty dict on the agent's first dispatch.
        agent_curr_obs: this agent's observation AFTER the post-dispatch
            advance, so `last_action_outcome` reflects the sim's
            acknowledgment ("started" / "success" / "failed_*").

    Returns:
        (total_reward, events) where:
            - `total_reward` is the float sum of event values (matches the
              scalar return of `compute_step_reward` for the same window).
            - `events` is the list of event dicts emitted by the helper
              functions, each with keys {agent_id, kind, value} and
              possibly `interrupted` for interrupt events.
    """
    events: list[dict] = []
    prev = agent_prev_obs or {}
    curr = agent_curr_obs or {}

    new_lao = curr.get("last_action_outcome") or {}
    new_result = new_lao.get("result")

    prev_lao = prev.get("last_action_outcome") or {}
    prev_result = prev_lao.get("result")
    prev_kind_raw = (prev_lao.get("action_executed") or {}).get("action_type")
    prev_kind = prev_kind_raw.lower() if isinstance(prev_kind_raw, str) else None

    if should_emit_interrupt(prev_result, prev_kind, new_result, requested):
        emit_interrupt_penalty(agent_id, prev_kind, events)

    emit_dispatch_reward(requested, new_result, agent_id, events)

    if requested == "deposit" and new_result == "success":
        deposit_intents = []
        prev_inv = (prev.get("self_state") or {}).get("inventory") or []
        curr_inv = (curr.get("self_state") or {}).get("inventory") or []
        for p, c in zip(prev_inv, curr_inv):
            p_type = p.get("item_type") if p else None
            c_type = c.get("item_type") if c else None
            if p_type and not c_type:
                deposit_intents.append((agent_id, p_type, p.get("quantity", 0)))
        if deposit_intents:
            emit_deposit_reward(deposit_intents, prev, curr, events)

    total = sum(e["value"] for e in events)
    return total, events
