"""Free local checks for the cadence-limited team controller."""

from __future__ import annotations

import copy
import pytest

from openreward import sim_manager
from openreward.hybrid_team import Goal, HybridTeam


def _sim_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(not _sim_available(), reason="thaw-sim not built")


def _movement_trace(*, switch: bool):
    calls = []

    def plan(tick, observations):
        calls.append(tick)
        resource = "CryoCrystal" if switch and tick >= 4 else "GeothermalOre"
        return {seat: Goal("harvest", resource) for seat in observations}

    with HybridTeam(plan, planner_interval_ticks=3) as team:
        state = team.reset("level0_12x", 9)
        trace = []
        while not state.terminated:
            state = team.step()
            trace.append((state.tick, copy.deepcopy(team.last_commands), {
                seat: observation["self_state"]["position"]
                for seat, observation in state.observations.items()
            }))
        return calls, trace, state.result


@pytest.mark.local_validation
@requires_sim
def test_slow_goal_change_redirects_real_team_and_replays():
    changed_calls, changed, changed_result = _movement_trace(switch=True)
    control_calls, control, control_result = _movement_trace(switch=False)
    assert (changed_calls, changed, changed_result) == _movement_trace(switch=True)
    assert changed_calls[:7] == control_calls[:7] == [1, 4, 7, 10, 13, 16, 19]
    assert changed_result["survival_ticks"] == changed[-1][0]
    assert control_result["survival_ticks"] == control[-1][0]
    assert changed[:3] == control[:3]
    for seat in (0, 1):
        assert changed[0][1][seat] == {"Move": {"target": {"x": -80.0, "y": 0.0}}}
        assert changed[3][1][seat] == "Noop"
        assert changed[4][1][seat] == {"Move": {"target": {"x": 90.0, "y": 30.0}}}
        assert control[4][1][seat] == {"Move": {"target": {"x": -80.0, "y": 0.0}}}
        assert changed[15][2][seat]["x"] > control[15][2][seat]["x"]


@requires_sim
def test_harvest_goal_completes_work_that_hold_goal_does_not():
    def run(mode):
        with HybridTeam(
            lambda _tick, observations: {
                seat: Goal(mode, "GeothermalOre" if mode == "harvest" else None)
                for seat in observations
            },
            planner_interval_ticks=30,
        ) as team:
            state = team.reset("level0_12x", 9)
            deposited = False
            for _ in range(70):
                state = team.step()
                for observation in state.observations.values():
                    outcome = observation["last_action_outcome"] or {}
                    submitted = outcome.get("action_submitted") or {}
                    deposited |= (submitted.get("action_type") == "deposit"
                                  and outcome.get("result") == "success")
            return deposited, state.observations[0]["base_status"]["thermal"]["buffer"]

    harvest_deposit, harvest_buffer = run("harvest")
    hold_deposit, hold_buffer = run("hold")
    assert harvest_deposit
    assert not hold_deposit
    assert harvest_buffer > hold_buffer + 5


@requires_sim
def test_executor_cannot_target_resources_hidden_by_fog():
    def plan(_tick, observations):
        assert all(observation["visible_resources"] == []
                   for observation in observations.values())
        assert all("global_state" not in observation for observation in observations.values())
        return {seat: Goal("harvest", "CryoCrystal") for seat in observations}

    with HybridTeam(plan, planner_interval_ticks=3) as team:
        state = team.reset("fog_r60_1x", 7)
        for _ in range(2):
            state = team.step()
            assert all(observation["last_action_outcome"]["action_submitted"]
                       ["action_type"] == "noop"
                       for observation in state.observations.values())


@requires_sim
def test_hold_goal_finishes_work_already_in_progress():
    held = False

    def plan(_tick, observations):
        nonlocal held
        if any(_started_gather(observation) for observation in observations.values()):
            held = True
        goal = Goal("hold") if held else Goal("harvest", "GeothermalOre")
        return {seat: goal for seat in observations}

    def _started_gather(observation):
        outcome = observation.get("last_action_outcome") or {}
        return (outcome.get("result") == "started"
                and (outcome.get("action_executed") or {}).get("action_type") == "gather")

    with HybridTeam(plan, planner_interval_ticks=2) as team:
        state = team.reset("level0_12x", 9)
        for _ in range(30):
            state = team.step()
            if held:
                break
        assert held, "the harvest should have started before the planner switches goals"
        working_seats = [seat for seat, observation in state.observations.items()
                         if _started_gather(observation)]
        assert working_seats

        state = team.step()
        assert all(state.observations[seat]["last_action_outcome"]["result"] == "success"
                   and state.observations[seat]["last_action_outcome"]["action_executed"]
                   ["action_type"] == "gather" for seat in working_seats)
        state = team.step()
        assert all(observation["last_action_outcome"]["action_submitted"]
                   ["action_type"] == "noop"
                   for observation in state.observations.values())


def test_invalid_plans_fail_before_dispatch():
    with pytest.raises(ValueError, match="known resource"):
        Goal("harvest", "hidden-resource")
    with pytest.raises(ValueError, match="interval"):
        HybridTeam(lambda _tick, _observations: {}, planner_interval_ticks=1)
