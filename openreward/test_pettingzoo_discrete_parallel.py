"""Contract and privacy checks for discrete PettingZoo scientists."""

from __future__ import annotations

import numpy as np
import pytest
import toml
from pettingzoo.test import parallel_api_test

from openreward import sim_manager
from openreward.discrete_seat_mapping import GATHER_START, ZONE_CAPACITY
from openreward.pettingzoo_discrete_parallel import ThawDiscreteParallelEnv
from openreward.pettingzoo_numeric_parallel import ThawNumericParallelEnv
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


def _wire(tick: int, *, offered: bool) -> dict:
    resource = {
        "node_id": 5, "position": {"x": -80.0, "y": 0.0},
        "resource_type": "GeothermalOre", "estimated_quantity": 10.0,
        "estimated_quality": 0.8, "accessible": True,
    }
    return {
        "tick": tick,
        "self_state": {
            "position": {"x": 0.0, "y": 0.0},
            "velocity": {"x": 0.0, "y": 0.0},
            "energy": 100.0, "max_energy": 100.0, "is_exhausted": False,
            "current_zone": 0, "location": {"kind": "in_zone", "zone_id": 0},
        },
        "base_status": {"integrity": 100.0, **{
            name: {"buffer": 1.0, "buffer_max": 2.0, "health": 100.0}
            for name in ("thermal", "power", "biofilter")
        }},
        "visible_resources": [resource] if offered else [],
        "visible_routes": ([{"route_id": 1, "zone_a": 0, "zone_b": 2,
                             "traversable": True}] if offered else []),
        "available_actions": {
            "can_move": True,
            "can_gather": [resource] if offered else [],
        },
    }


class FakeBinding:
    agent_ids = (0, 1)
    outpost_location = {"zone_id": 0, "position": {"x": 0.0, "y": 0.0}}

    def __init__(self, zone_count=2):
        self.episode_layout = {
            "zones": [{"zone_id": i, "position": {"x": -40.0 * i, "y": 0.0}}
                      for i in range(zone_count)],
            "routes": [{"route_id": 1, "zone_a": 0, "zone_b": 2}]
            if zone_count > 2 else [],
        }
        self.commands = None
        self.closed = False

    def reset(self, _config, _seed):
        return Transition(1, {0: _wire(1, offered=True),
                              1: _wire(1, offered=False)}, False, None)

    def step(self, commands):
        self.commands = commands
        return Transition(2, {0: _wire(2, offered=False),
                              1: _wire(2, offered=True)}, False, None)

    def close(self):
        self.closed = True


def test_discrete_parallel_never_uses_another_seats_filtered_offer():
    with ThawDiscreteParallelEnv() as env:
        fake = FakeBinding(zone_count=3)
        env.env.env._binding = fake
        views, _ = env.reset(seed=1)
        first, second = views["scientist_0"], views["scientist_1"]
        assert first["action_mask"][3] == 1
        assert first["action_mask"][GATHER_START] == 1
        assert second["action_mask"][3] == 0
        assert second["action_mask"][GATHER_START] == 0
        assert not second["visible_resource_mask"].any()
        views, _, _, _, infos = env.step({
            "scientist_0": GATHER_START, "scientist_1": GATHER_START,
        })
        assert fake.commands == {0: {"Gather": {"resource_node": 5}}, 1: "Noop"}
        assert "masked_action" not in infos["scientist_0"]
        assert infos["scientist_1"]["masked_action"] == GATHER_START
        assert views["scientist_0"]["action_mask"][GATHER_START] == 0
        assert views["scientist_1"]["action_mask"][GATHER_START] == 1
        assert {int(row["tick"][0]) for row in views.values()} == {2}


def test_discrete_parallel_rejects_oversized_public_map_and_closes():
    with ThawDiscreteParallelEnv() as env:
        fake = FakeBinding(zone_count=ZONE_CAPACITY + 1)
        env.env.env._binding = fake
        with pytest.raises(RuntimeError, match="17 zones.*capacity of 16"):
            env.reset(seed=1)
        assert fake.closed


@requires_sim
def test_discrete_parallel_passes_official_checker():
    parallel_api_test(ThawDiscreteParallelEnv("level0_12x"), num_cycles=4)


@requires_sim
def test_discrete_parallel_live_fog_is_asymmetric(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 16
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "discrete_parallel_fog.toml"
    path.write_text(toml.dumps(config))
    with ThawDiscreteParallelEnv(str(path)) as env:
        views, _ = env.reset(seed=7)
        assert all(not row["visible_resource_mask"].any() for row in views.values())
        assert all(row["action_mask"][3] == 1 for row in views.values())
        views, rewards, ends, timeouts, infos = env.step({
            "scientist_0": 3, "scientist_1": 0,
        })
        first, second = views["scientist_0"], views["scientist_1"]
        assert first["current_zone_index"].tolist() == [2]
        assert second["current_zone_index"].tolist() == [0]
        assert first["visible_resource_mask"].any()
        assert first["action_mask"][GATHER_START] == 1
        assert not second["visible_resource_mask"].any()
        assert not second["visible_resource_ids"].any()
        assert not second["visible_resource_features"].any()
        assert second["action_mask"][GATHER_START] == 0
        assert set(rewards.values()) == {0.0}
        assert not any(ends.values()) and not any(timeouts.values())
        assert {info["tick"] for info in infos.values()} == {2}
        assert all("wire_json" not in row for row in views.values())


@requires_sim
def test_discrete_parallel_matches_numeric_tick_reward_and_terminal(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 3
    path = tmp_path / "discrete_parallel_short.toml"
    path.write_text(toml.dumps(config))
    with (ThawDiscreteParallelEnv(str(path)) as discrete,
          ThawNumericParallelEnv(str(path)) as numeric):
        views, infos = discrete.reset(seed=9)
        originals, original_infos = numeric.reset(seed=9)
        assert infos == original_infos
        while True:
            for agent, original in originals.items():
                for key, value in original.items():
                    np.testing.assert_array_equal(views[agent][key], value)
            actions = {agent: 0 for agent in discrete.agents}
            views, rewards, ends, timeouts, infos = discrete.step(actions)
            originals, expected_rewards, expected_ends, expected_timeouts, expected_infos = (
                numeric.step({agent: {
                    "verb": 0, "target_xy": np.zeros(2, dtype=np.float32),
                    "entity_id": 0, "slot": 0,
                } for agent in numeric.agents})
            )
            assert (rewards, ends, timeouts, infos) == (
                expected_rewards, expected_ends, expected_timeouts, expected_infos)
            assert {int(row["tick"][0]) for row in views.values()} == {
                int(row["tick"][0]) for row in originals.values()
            }
            if not discrete.agents:
                assert all(not row["action_mask"].any() for row in views.values())
                break
