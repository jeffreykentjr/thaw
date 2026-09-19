"""render_observation_json: the optional last_action_outcome.is_current flag
and the rejection detail on the action block (harness_fixes_2026_09_10)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openreward.observation import render_observation_json  # noqa: E402


def _obs(tick, outcome):
    return {
        "tick": tick,
        "sim_time": float(tick) / 2.0,
        "self_state": {
            "current_zone": 0,
            "energy": 89.5,
            "max_energy": 100.0,
            "location": {"kind": "in_zone", "zone_id": 0},
            "inventory": [],
        },
        "base_status": {
            "integrity": 100.0,
            "thermal": {"buffer": 30.0, "buffer_max": 50.0, "health": 100.0, "operational": True},
            "power": {"buffer": 30.0, "buffer_max": 50.0, "health": 100.0, "operational": True},
            "biofilter": {"buffer": 30.0, "buffer_max": 50.0, "health": 100.0, "operational": True},
        },
        "available_actions": {"can_move": True},
        "last_action_outcome": outcome,
    }


def _outcome(result, outcome_tick):
    return {
        "action_submitted": {"action_type": "process"},
        "action_executed": {"action_type": "process"},
        "result": result,
        "detail": "exhausted" if result == "failed_precondition" else None,
        "outcome_tick": outcome_tick,
    }


EPISODE_INFO = {"params": {"tick_compression": 1.0}, "zones": []}


def _render(obs, **kwargs):
    return render_observation_json(0, obs, {0: obs}, EPISODE_INFO, **kwargs)


def test_flag_off_leaves_last_action_outcome_untouched():
    outcome = _outcome("failed_precondition", 100)
    rendered = _render(_obs(192, outcome))
    assert rendered["agent"]["last_action_outcome"] == outcome
    assert "is_current" not in rendered["agent"]["last_action_outcome"]
    assert rendered["agent"]["last_action_outcome"] is outcome


def test_flag_on_marks_a_stale_echo_and_keeps_every_field():
    outcome = _outcome("failed_precondition", 100)
    rendered = _render(_obs(192, outcome), outcome_currency=True)
    lao = rendered["agent"]["last_action_outcome"]
    assert lao["is_current"] is False
    for key, value in outcome.items():
        assert lao[key] == value
    # The source dict is not mutated.
    assert "is_current" not in outcome


def test_flag_on_marks_same_tick_and_in_flight_outcomes_current():
    same_tick = _render(_obs(100, _outcome("failed_precondition", 100)), outcome_currency=True)
    assert same_tick["agent"]["last_action_outcome"]["is_current"] is True
    in_flight = _render(_obs(150, _outcome("started", 120)), outcome_currency=True)
    assert in_flight["agent"]["last_action_outcome"]["is_current"] is True
    pending = _render(_obs(150, _outcome("pending", 120)), outcome_currency=True)
    assert pending["agent"]["last_action_outcome"]["is_current"] is True
    none = _render(_obs(150, None), outcome_currency=True)
    assert none["agent"]["last_action_outcome"] is None


def test_flag_adds_one_key_and_a_bounded_number_of_chars():
    outcome = _outcome("failed_precondition", 100)
    off = json.dumps(_render(_obs(192, outcome)), separators=(",", ":"))
    on = json.dumps(_render(_obs(192, outcome), outcome_currency=True), separators=(",", ":"))
    assert len(on) - len(off) == len(',"is_current":false')


def test_rejection_detail_rides_on_the_action_block_only_when_present():
    obs = _obs(50, _outcome("success", 40))
    rejected = _render(obs, last_action_metadata={
        "action_result": "failed_precondition",
        "action_type": "gather",
        "acting_agent_id": 0,
        "detail": "No CryoCrystal node available to agent 0 from its current zone.",
    })
    assert rejected["action"]["result"] == "failed_precondition"
    assert rejected["action"]["detail"].startswith("No CryoCrystal node")
    assert rejected["action"]["tick_after"] is None
    accepted = _render(obs, last_action_metadata={
        "action_result": "started", "action_type": "gather",
        "tick_before": 40, "tick_after": 41, "action_elapsed_ticks": 1,
    })
    assert "detail" not in accepted["action"]
    assert set(accepted["action"]) == {"type", "result", "elapsed_ticks", "tick_before", "tick_after"}
