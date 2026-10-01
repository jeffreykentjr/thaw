"""Alignment and fog-leak checks for paired seat projections."""

from __future__ import annotations

import copy
import json

import pytest

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat, Transition
from openreward.seat_projections import PROJECTION_VERSION, project_seat


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


@requires_sim
def test_fogged_live_seat_has_aligned_stable_text_and_json():
    with ThawMultiSeat() as env:
        state = env.reset("fog_r60_1x", seed=7)
        assert len(env._sim.parsed_resources) > 0
        first = project_seat(state, 0)
        assert first == project_seat(state, 0)
        parsed = json.loads(first.structured_json)
        assert parsed["projection_version"] == PROJECTION_VERSION == 1
        assert parsed["seat"] == first.seat == 0
        assert parsed["tick"] == first.tick == state.tick == 1
        assert first.text.startswith("Tick 1 | Seat 0\n")
        assert parsed["observation"] == state.observations[0]
        assert parsed["observation"]["visible_resources"] == []
        assert "Visible resources: none" in first.text
        assert "global_state" not in first.structured_json
        assert "ground_truth" not in first.structured_json
        assert "global_state" not in first.text

        # A different seat, score, or hidden simulator truth is not an input
        # to either projection of seat 0.
        changed = copy.deepcopy(state.observations)
        changed[1]["visible_resources"] = [{"node_id": 999}]
        assert project_seat(Transition(state.tick, changed, False,
                                       {"ground_truth": "secret"}), 0) == first

        next_state = env.step({0: "Noop", 1: "Noop"})
        second = project_seat(next_state, 0)
        assert second.tick == 2
        assert second.text.startswith("Tick 2 | Seat 0\n")
        assert json.loads(second.structured_json)["observation"]["tick"] == 2


def test_projection_rejects_stale_or_unrecognized_fields():
    observation = {"tick": 5, "self_state": None, "visible_zones": [],
                   "visible_routes": [], "visible_resources": [], "messages": [],
                   "team_markers": [{"owner": 0, "zone_id": 2, "text": "safe",
                                     "updated_tick": 4, "age_ticks": 1,
                                     "ticks_remaining": 99}]}
    state = Transition(5, {0: observation}, False, None)
    result = project_seat(state, 0)
    assert json.loads(result.structured_json)["observation"] == observation
    with pytest.raises(ValueError, match="absent"):
        project_seat(state, 1)
    with pytest.raises(ValueError, match="tick does not match"):
        project_seat(Transition(6, {0: observation}, False, None), 0)
    leaked = {**observation, "global_state": {"hidden_routes": [17]}}
    with pytest.raises(ValueError, match="unknown top-level fields"):
        project_seat(Transition(5, {0: leaked}, False, None), 0)
