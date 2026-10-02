"""Live checks for the bounded discrete scientist action view."""

from __future__ import annotations

import numpy as np
import pytest
import toml
from gymnasium.utils.env_checker import check_env

from openreward import sim_manager
from openreward.discrete_seat_mapping import DiscreteSeatMapper, INTERACT_VERB
from openreward.gymnasium_discrete_single import (
    ACTION_COUNT, DEPOSIT_SLOT, GATHER_START, PROCESS_SLOT, ZONE_CAPACITY,
    ThawDiscreteSeatEnv,
)
from openreward.gymnasium_numeric_single import ThawNumericSeatEnv
from openreward.python_api import Transition


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


def test_discrete_offers_use_filtered_ids_and_declared_action_bounds():
    with ThawDiscreteSeatEnv() as env:
        mapper = DiscreteSeatMapper({
            "zones": [
                {"zone_id": 0, "position": {"x": 0, "y": 0}},
                {"zone_id": 2, "position": {"x": -80, "y": 0}},
            ],
            "routes": [{"route_id": 1, "zone_a": 0, "zone_b": 2}],
        }, {"zone_id": 0}, env.env.action_space, interaction_count=2)
        wire = {
            "self_state": {"current_zone": 0, "position": {"x": 0, "y": 0}},
            "visible_routes": [{"route_id": 1, "zone_a": 0, "zone_b": 2,
                                "traversable": True}],
            "available_actions": {
                "can_move": True,
                "can_gather": [
                    {"node_id": 9, "resource_type": "GeothermalOre",
                     "position": {"x": 1, "y": 0}},
                    {"node_id": 3, "resource_type": "GeothermalOre",
                     "position": {"x": 1, "y": 0}},
                    {"node_id": 2**32, "resource_type": "CryoCrystal",
                     "position": {"x": 0, "y": 0}},
                ],
                "can_process": [
                    {"station_id": 2, "open_slots": 1,
                     "processable_inventory_slots": [3, 1]},
                ],
                "can_deposit": [
                    {"target_id": 0, "depositable_inventory_slots": [2]},
                ],
                "can_interact": [
                    {"interaction_id": 51, "available": True},
                    {"interaction_id": 90, "available": False},
                ],
            },
        }
        candidates, neighbors = mapper.candidates_for(wire)
        assert len(candidates) == ACTION_COUNT + 2
        assert neighbors[:2].tolist() == [0, 1]
        assert candidates[2]["target_xy"].tolist() == [-80.0, 0.0]
        assert candidates[GATHER_START]["entity_id"] == 3
        assert candidates[GATHER_START + 1] is None
        assert candidates[PROCESS_SLOT]["entity_id"] == 2
        assert candidates[PROCESS_SLOT]["slot"] == 1
        assert candidates[DEPOSIT_SLOT]["slot"] == 2
        assert candidates[ACTION_COUNT]["entity_id"] == 51
        assert candidates[ACTION_COUNT]["verb"] == INTERACT_VERB
        assert candidates[ACTION_COUNT + 1] is None


def test_discrete_zone_overflow_closes_binding():
    base = {"integrity": 100.0, **{
        name: {"buffer": 1.0, "buffer_max": 2.0, "health": 100.0}
        for name in ("thermal", "power", "biofilter")
    }}

    class FakeBinding:
        agent_ids = (0, 1)
        episode_layout = {
            "zones": [{"zone_id": i, "position": {"x": i, "y": 0}}
                      for i in range(ZONE_CAPACITY + 1)],
            "routes": [],
        }
        outpost_location = {"zone_id": 0, "position": {"x": 0, "y": 0}}

        def __init__(self):
            self.closed = False

        def reset(self, _config, _seed):
            wire = {"tick": 1, "self_state": None, "base_status": base,
                    "visible_resources": []}
            return Transition(1, {0: wire, 1: wire}, False, None)

        def close(self):
            self.closed = True

    with ThawDiscreteSeatEnv() as env:
        fake = FakeBinding()
        env.env.env._team._parallel._binding = fake
        with pytest.raises(RuntimeError, match="17 zones.*capacity of 16"):
            env.reset(seed=1)
        assert fake.closed


@requires_sim
def test_discrete_interaction_candidate_reaches_the_sim_as_interact(monkeypatch):
    monkeypatch.setenv(
        "THAW_SIM_EXTRA_ARGS",
        "--lua-mod thaw-sim/content/lua_control_thaw.lua",
    )
    with ThawDiscreteSeatEnv("operate_ice_gate_dev") as env:
        env.reset(seed=42)
        wire = env._wire()
        assert wire["available_actions"]["can_interact"][0]["available"] is True
        assert wire["visible_routes"][0]["traversable"] is False

        candidate = env._candidates[ACTION_COUNT]
        assert candidate["verb"] == INTERACT_VERB
        env.step(ACTION_COUNT)

        after = env._wire()
        action_type = after["last_action_outcome"]["action_executed"]["action_type"]
        assert action_type == "interact"
        assert after["visible_routes"][0]["traversable"] is True


@requires_sim
def test_discrete_checker_and_fog_navigation_use_filtered_route(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 20
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "discrete_fog.toml"
    path.write_text(toml.dumps(config))
    check_env(ThawDiscreteSeatEnv(str(path)), skip_render_check=True)

    with ThawDiscreteSeatEnv(str(path)) as env:
        view, _ = env.reset(seed=7)
        assert env.action_space.n == ACTION_COUNT == 22
        assert view["zone_mask"].sum() == 7
        assert view["outpost_zone_mask"][:7].tolist() == [1, 0, 0, 0, 0, 0, 0]
        assert view["zone_ids"][:7].tolist() == list(range(7))
        assert not view["visible_resource_mask"].any()
        assert view["visible_open_neighbor_mask"][:7].tolist() == [0, 1, 1, 1, 0, 1, 0]
        assert view["action_mask"][:7].tolist() == [1, 0, 1, 1, 1, 0, 1]
        assert "wire_json" not in view and "global_state" not in view
        assert env.observation_space.contains(view)

        view, _, _, _, info = env.step(1)
        assert info["masked_action"] == 1
        assert int(view["tick"][0]) == 2
        assert view["current_zone_index"].tolist() == [0]
        view, _, _, _, info = env.step(3)
        assert "masked_action" not in info
        assert int(view["tick"][0]) == 3
        assert view["current_zone_index"].tolist() == [2]
        assert view["visible_resource_mask"].any()
        assert view["action_mask"][GATHER_START] == 1
        assert env.observation_space.contains(view)


@requires_sim
def test_discrete_fog_route_remains_offered_during_travel():
    with ThawDiscreteSeatEnv("fog_r60_1x") as env:
        view, _ = env.reset(seed=7)
        assert view["action_mask"][3] == 1
        view, *_ = env.step(3)
        assert view["current_zone_index"].tolist() == [0]
        assert view["route_destination_index"].tolist() == [2]
        assert view["action_mask"][3] == 1
        view, *_ = env.step(3)
        assert view["route_destination_index"].tolist() == [2]
        assert view["action_mask"][3] == 1


@requires_sim
def test_discrete_terminal_flags_and_numeric_values_match_single_seat(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 3
    path = tmp_path / "discrete_short.toml"
    path.write_text(toml.dumps(config))
    with (ThawDiscreteSeatEnv(str(path)) as discrete,
          ThawNumericSeatEnv(str(path)) as numeric):
        a, info_a = discrete.reset(seed=9)
        b, info_b = numeric.reset(seed=9)
        assert info_a == info_b
        while True:
            for key in b:
                np.testing.assert_array_equal(a[key], b[key])
            a, reward_a, ended_a, timed_out_a, info_a = discrete.step(0)
            b, reward_b, ended_b, timed_out_b, info_b = numeric.step({
                "verb": 0, "target_xy": np.zeros(2, dtype=np.float32),
                "entity_id": 0, "slot": 0,
            })
            assert (reward_a, ended_a, timed_out_a, info_a) == (
                reward_b, ended_b, timed_out_b, info_b)
            if ended_a or timed_out_a:
                assert not a["action_mask"].any()
                break
