"""Gymnasium contract and exact-tick centralized team checks."""

from __future__ import annotations

import json

import numpy as np
import pytest
from gymnasium.utils.env_checker import check_env

from openreward import sim_manager
from openreward.gymnasium_numeric_single import (
    BASE_FEATURES, SELF_FEATURES, ThawNumericSeatEnv,
)
from openreward.gymnasium_team import ADAPTER_VERSION, ThawTeamEnv
from openreward.gymnasium_single import ThawSingleSeatEnv
from openreward.pettingzoo_parallel import TEAM_REWARD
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


def _noop():
    return {"verb": 0, "target_xy": np.zeros(2, dtype=np.float32),
            "entity_id": 0, "slot": 0}


def test_numeric_seat_zero_pads_absent_self_and_rejects_resource_overflow():
    with ThawNumericSeatEnv("level0_12x") as env:
        wire = {"self_state": None, "base_status": {
            "integrity": 90.0,
            **{name: {"buffer": 2.0, "buffer_max": 5.0, "health": 80.0}
               for name in ("thermal", "power", "biofilter")},
        }}
        source = {
            "wire_json": json.dumps(wire), "tick": np.asarray(2, dtype=np.int64),
            "visible_resource_ids": np.zeros(32, dtype=np.uint64),
            "visible_resource_features": np.zeros((32, 9), dtype=np.float32),
            "visible_resource_mask": np.zeros(32, dtype=np.int8),
        }
        numeric = env.observation(source)
        assert set(numeric) == set(env.observation_space.spaces)
        assert "wire_json" not in numeric and "global_state" not in numeric
        assert numeric["self_present"].tolist() == [0]
        assert numeric["self_features"].tolist() == [0.0] * len(SELF_FEATURES)
        assert numeric["base_features"].tolist() == [90.0] + [2.0, 5.0, 80.0] * 3

        class FakeBinding:
            agent_ids = (0, 1)

            def __init__(self):
                self.closed = False

            def reset(self, _config, _seed):
                resource = {"position": {"x": 0.0, "y": 0.0},
                            "resource_type": "CryoCrystal",
                            "estimated_quantity": 1.0, "estimated_quality": 1.0,
                            "accessible": True}
                raw = {"tick": 1, "self_state": None,
                       "base_status": {"integrity": 90.0},
                       "visible_resources": [dict(resource, node_id=node_id)
                                             for node_id in range(33)]}
                return Transition(1, {0: raw, 1: raw}, False, None)

            def close(self):
                self.closed = True

        fake = FakeBinding()
        env.env._team._parallel._binding = fake
        with pytest.raises(RuntimeError, match="exceeding numeric resource capacity"):
            env.reset(seed=1)
        assert fake.closed


@requires_sim
def test_numeric_seat_checker_and_filtered_values():
    with ThawNumericSeatEnv("level0_12x") as env:
        check_env(env, skip_render_check=True)
        numeric, info = env.reset(seed=9)
        assert info["tick"] == 1
        assert env.action_space["verb"].n == 8
        assert env.observation_space.contains(numeric)
        assert "wire_json" not in numeric and "global_state" not in numeric
        assert numeric["self_present"].tolist() == [1]
        wire = json.loads(env.env._observations[env.env.seat]["wire_json"])
        own, base = wire["self_state"], wire["base_status"]
        np.testing.assert_allclose(numeric["self_features"], [
            own["position"]["x"], own["position"]["y"],
            own["velocity"]["x"], own["velocity"]["y"],
            own["energy"], own["max_energy"], float(own["is_exhausted"]),
        ])
        np.testing.assert_allclose(numeric["base_features"], [
            base["integrity"],
            *[base[name][field] for name in ("thermal", "power", "biofilter")
              for field in ("buffer", "buffer_max", "health")],
        ])
        assert len(SELF_FEATURES) == 7 and len(BASE_FEATURES) == 10
        assert numeric["visible_resource_mask"].sum() == len(wire["visible_resources"])
        assert numeric["visible_resource_ids"][
            numeric["visible_resource_mask"].astype(bool)
        ].tolist() == sorted(row["node_id"] for row in wire["visible_resources"])
        after, reward, terminated, truncated, info = env.step(_noop())
        assert env.observation_space.contains(after)
        assert int(after["tick"][0]) == info["tick"] == 2
        assert (reward, terminated, truncated) == (0.0, False, False)


@requires_sim
def test_numeric_seat_live_fog_does_not_expose_hidden_resources():
    assert sim_manager.SimManager("fog_r60_1x").parsed_resources
    with ThawNumericSeatEnv("fog_r60_1x") as env:
        numeric, _ = env.reset(seed=7)
        for tick in range(1, 4):
            wire = json.loads(env.env._observations[env.env.seat]["wire_json"])
            assert wire["visible_resources"] == []
            assert numeric["visible_resource_mask"].sum() == 0
            assert not numeric["visible_resource_ids"].any()
            assert not numeric["visible_resource_features"].any()
            assert set(numeric) == set(env.observation_space.spaces)
            assert "wire_json" not in numeric and "nodes" not in numeric
            if tick < 3:
                numeric, *_ = env.step(_noop())


@requires_sim
def test_action_mask_team_and_single_pass_official_checker():
    with ThawTeamEnv("level0_12x", action_mask=True,
                     extended_actions=True) as team:
        check_env(team, skip_render_check=True)
        observations, _ = team.reset(seed=9)
        assert all(row["action_mask"]["verb"].shape == (10,)
                   for row in observations.values())
        assert all(team.observation_space[agent].contains(row)
                   for agent, row in observations.items())
    with ThawSingleSeatEnv("level0_12x", action_mask=True) as env:
        check_env(env, skip_render_check=True)
        observation, _ = env.reset(seed=9)
        assert observation["action_mask"]["verb"].shape == (8,)
        assert env.observation_space.contains(observation)
        observation, *_ = env.step(_noop())
        assert env.observation_space.contains(observation)


@requires_sim
def test_task_board_spaces_pass_gymnasium_checkers():
    with ThawTeamEnv("level0_12x", task_board_actions=True,
                     action_mask=True) as team:
        check_env(team, skip_render_check=True)
        observations, _ = team.reset(seed=9)
        assert all(row["action_mask"]["verb"].shape == (10,)
                   for row in observations.values())
    with ThawSingleSeatEnv("level0_12x", task_board_actions=True,
                           action_mask=True, extended_actions=True) as env:
        check_env(env, skip_render_check=True)
        observation, _ = env.reset(seed=9)
        assert observation["action_mask"]["verb"].shape == (12,)
        assert env.observation_space.contains(observation)
        observation, *_ = env.step({**_noop(), "structure_type": 0,
                                    "message_target": 0, "message_text": ""})
        assert env.observation_space.contains(observation)


@requires_sim
def test_raw_cache_spaces_pass_team_and_single_checkers():
    with ThawTeamEnv("level0_12x", raw_cache_actions=True,
                     action_mask=True, task_board_actions=True,
                     extended_actions=True) as team:
        check_env(team, skip_render_check=True)
        observations, _ = team.reset(seed=9)
        assert all(row["action_mask"]["verb"].shape == (14,)
                   for row in observations.values())
        assert team.action_space["scientist_0"]["verb"].n == 14
    with ThawSingleSeatEnv("level0_12x", raw_cache_actions=True,
                           action_mask=True) as env:
        check_env(env, skip_render_check=True)
        observation, _ = env.reset(seed=9)
        assert observation["action_mask"]["verb"].shape == (10,)
        assert env.action_space["verb"].n == 10
        observation, *_ = env.step(_noop())
        assert env.observation_space.contains(observation)


@requires_sim
def test_direct_raw_handoff_option_passes_gymnasium_checkers():
    with ThawTeamEnv("level0_12x", direct_raw_handoff_actions=True,
                     action_mask=True) as team:
        check_env(team, skip_render_check=True)
        observations, _ = team.reset(seed=9)
        assert team.action_space["scientist_0"]["verb"].n == 9
        assert all(row["action_mask"]["verb"].shape == (9,)
                   for row in observations.values())
    with ThawSingleSeatEnv("level0_12x", direct_raw_handoff_actions=True,
                           action_mask=True) as env:
        check_env(env, skip_render_check=True)
        observation, _ = env.reset(seed=9)
        assert env.action_space["verb"].n == 9
        assert observation["action_mask"]["verb"].shape == (9,)
    with ThawNumericSeatEnv("level0_12x", direct_raw_handoff_actions=True) as env:
        assert env.action_space["verb"].n == 9


@requires_sim
def test_extended_team_actions_share_the_same_filtered_step():
    checker_env = ThawTeamEnv("level0_12x", extended_actions=True)
    try:
        check_env(checker_env, skip_render_check=True)
    finally:
        checker_env.close()
    with ThawTeamEnv("level0_12x", extended_actions=True) as env:
        observations, _ = env.reset(seed=4)
        actions = {
            agent: {**_noop(), "structure_type": 0,
                    "message_target": 0, "message_text": ""}
            for agent in env.possible_agents
        }
        actions["scientist_0"].update(verb=9, message_target=2,
                                      message_text="meet at base")
        actions["scientist_1"].update(verb=8)
        assert env.action_space.contains(actions)
        observations, reward, terminated, truncated, info = env.step(actions)
        assert env.observation_space.contains(observations)
        assert (info["tick"], reward, terminated, truncated) == (2, 0.0, False, False)
        wire = json.loads(observations["scientist_1"]["wire_json"])
        assert any(message["payload"] == {"Note": {"text": "meet at base"}}
                   for message in wire["messages"])


@requires_sim
def test_extended_single_seat_uses_default_noop_partner():
    with ThawSingleSeatEnv("level0_12x", seat="scientist_0",
                           extended_actions=True) as env:
        env.reset(seed=4)
        action = {**_noop(), "structure_type": 0, "message_target": 2,
                  "message_text": "meet at base", "verb": 9}
        observation, _, _, _, info = env.step(action)
        assert env.observation_space.contains(observation)
        assert info["tick"] == 2
        partner = json.loads(env._observations["scientist_1"]["wire_json"])
        assert any(message["payload"] == {"Note": {"text": "meet at base"}}
                   for message in partner["messages"])


@requires_sim
def test_official_gymnasium_contract_and_filtered_team_step():
    with ThawTeamEnv("fog_r60_1x") as env:
        assert ADAPTER_VERSION == 1
        assert env.possible_agents == ("scientist_0", "scientist_1")
        check_env(env, skip_render_check=True)
        observations, info = env.reset(seed=7)
        assert env.observation_space.contains(observations)
        assert info["tick"] == 1
        for observation in observations.values():
            wire = json.loads(observation["wire_json"])
            assert wire["visible_resources"] == []
            assert "global_state" not in wire and "nodes" not in wire
        with pytest.raises(ValueError, match="exactly every scientist"):
            env.step({"scientist_0": _noop()})
        assert env._parallel._binding._bridge.actions_sent == 0
        observations, reward, terminated, truncated, info = env.step({
            agent: _noop() for agent in env.possible_agents
        })
        assert env.observation_space.contains(observations)
        assert {int(row["tick"]) for row in observations.values()} == {2}
        assert (reward, terminated, truncated, info["tick"]) == (0.0, False, False, 2)


@pytest.mark.local_validation
@requires_sim
def test_full_episode_has_one_authoritative_team_result():
    with ThawTeamEnv("level0_12x", numeric_resources=True) as env:
        observations, _ = env.reset(seed=9)
        while True:
            observations, reward, terminated, truncated, info = env.step({
                agent: _noop() for agent in env.possible_agents
            })
            assert all(env.observation_space[agent].contains(row)
                       for agent, row in observations.items())
            if terminated or truncated:
                break
        result = info["team_result"]
        assert reward == TEAM_REWARD[result["outcome"]]
        assert terminated != truncated
        assert {int(row["tick"]) for row in observations.values()} == {
            result["survival_ticks"]
        }
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.step({agent: _noop() for agent in env.possible_agents})


def _short_terminal_config(tmp_path):
    import toml
    config = toml.load("episodes/level0_12x.toml")
    config["max_ticks"] = 3
    path = tmp_path / "team_terminal_short.toml"
    path.write_text(toml.dumps(config))
    return str(path)


@requires_sim
@pytest.mark.parametrize("single", [False, True])
def test_short_terminal_result_and_closed_episode(tmp_path, single):
    config = _short_terminal_config(tmp_path)
    env = ThawSingleSeatEnv(config) if single else ThawTeamEnv(config)
    with env:
        observation, _ = env.reset(seed=9)
        for _ in range(4):
            action = _noop() if single else {agent: _noop() for agent in env.possible_agents}
            observation, reward, terminated, truncated, info = env.step(action)
            if terminated or truncated:
                break
        assert terminated != truncated
        assert reward == TEAM_REWARD[info["team_result"]["outcome"]]
        if single:
            assert int(observation["tick"]) == info["team_result"]["survival_ticks"]
        else:
            assert {int(row["tick"]) for row in observation.values()} == {info["team_result"]["survival_ticks"]}
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.step(action)


@requires_sim
def test_numeric_team_and_single_spaces_pass_checker_and_live_step():
    with ThawTeamEnv("level0_12x", numeric_resources=True) as team:
        check_env(team, skip_render_check=True)
    with ThawSingleSeatEnv("level0_12x", numeric_resources=True) as env:
        check_env(env, skip_render_check=True)
        observation, _ = env.reset(seed=9)
        assert env.observation_space.contains(observation)
        assert int(observation["visible_resource_count"]) > 0
        assert observation["visible_resource_mask"].sum() == observation[
            "visible_resource_count"
        ]
        visible = json.loads(observation["wire_json"])["visible_resources"]
        assert observation["visible_resource_ids"][
            observation["visible_resource_mask"].astype(bool)
        ].tolist() == sorted(site["node_id"] for site in visible)
        observation, reward, terminated, truncated, info = env.step(_noop())
        assert env.observation_space.contains(observation)
        assert observation["visible_resource_mask"].sum() == observation[
            "visible_resource_count"
        ]
        assert (reward, terminated, truncated, info["tick"]) == (0.0, False, False, 2)


def test_reset_and_action_contract_rejections_before_sim_start():
    with ThawTeamEnv("level0_12x") as env:
        with pytest.raises(RuntimeError, match="reset must be called"):
            env.step({})
        with pytest.raises(ValueError, match="clock options"):
            env.reset(seed=1, options={"clock_mode": "realtime"})


def test_rejects_cross_seat_information_tick_mismatch():
    def wire(tick):
        return {"tick": tick,
                "self_state": {"position": {"x": 0.0, "y": 0.0}, "energy": 100.0},
                "base_status": {"integrity": 1.0}, "visible_resources": []}

    class FakeBinding:
        agent_ids = (0, 1)

        def __init__(self):
            self.closed = False

        def reset(self, _config, _seed):
            return Transition(1, {0: wire(1), 1: wire(1)}, False, None)

        def step(self, _commands):
            return Transition(2, {0: wire(2), 1: wire(2)}, False, None)

        def close(self):
            self.closed = True

    env = ThawTeamEnv("level0_12x")
    fake = FakeBinding()
    env._parallel._binding = fake
    env.reset(seed=3)
    env._parallel._infos = lambda _transition: {
        "scientist_0": {"tick": 2}, "scientist_1": {"tick": 1}
    }
    with pytest.raises(RuntimeError, match="information is not tick aligned"):
        env.step({agent: _noop() for agent in env.possible_agents})
    assert fake.closed


@requires_sim
def test_single_seat_checker_and_scripted_partner_episode():
    partner_calls = []

    def partner(seat, observation):
        wire = json.loads(observation["wire_json"])
        assert seat == "scientist_0"
        assert "global_state" not in wire and "nodes" not in wire
        partner_calls.append(int(observation["tick"]))
        if len(partner_calls) == 1:
            return {"verb": 1, "target_xy": np.array([-120.0, 60.0],
                    dtype=np.float32), "entity_id": 0, "slot": 0}
        return _noop()

    with ThawSingleSeatEnv("level0_12x", seat="scientist_1",
                           partner_policy=partner) as env:
        check_env(env, skip_render_check=True)
        partner_calls.clear()
        observation, info = env.reset(seed=9)
        assert info["tick"] == 1
        assert env.observation_space.contains(observation)
        assert set(observation) == set(env.observation_space.spaces)
        wire = json.loads(observation["wire_json"])
        assert "global_state" not in wire and "nodes" not in wire
        assert "scientist_0" not in observation
        observation, reward, terminated, truncated, info = env.step(_noop())
        assert info["tick"] == 2
        assert partner_calls == [1]
        partner_wire = json.loads(env._observations["scientist_0"]["wire_json"])
        assert partner_wire["last_action_outcome"]["action_submitted"]["action_type"] == "move"
        assert env._team._parallel._binding._bridge.actions_sent == 2
        assert (reward, terminated, truncated) == (0.0, False, False)


@pytest.mark.local_validation
@requires_sim
def test_full_single_seat_episode_result():
    calls = []

    def partner(_seat, observation):
        calls.append(int(observation["tick"]))
        if len(calls) == 1:
            return {"verb": 1, "target_xy": np.array([-120.0, 60.0], dtype=np.float32),
                    "entity_id": 0, "slot": 0}
        return _noop()

    with ThawSingleSeatEnv("level0_12x", seat="scientist_1", partner_policy=partner) as env:
        observation, info = env.reset(seed=9)
        terminated = truncated = False
        while not (terminated or truncated):
            observation, reward, terminated, truncated, info = env.step(_noop())
        assert reward == TEAM_REWARD[info["team_result"]["outcome"]]
        assert terminated != truncated
        assert int(observation["tick"]) == info["team_result"]["survival_ticks"]
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.step(_noop())


@requires_sim
def test_multi_tick_team_and_single_seat_pass_official_checker():
    with ThawTeamEnv("level0_1x", ticks_per_step=4) as team:
        check_env(team, skip_render_check=True)
        _, info = team.reset(seed=7)
        assert info["tick"] == 1
        observations, _, _, _, info = team.step({
            agent: _noop() for agent in team.possible_agents
        })
        assert info["tick"] == 5
        assert {int(row["tick"]) for row in observations.values()} == {5}
    with ThawSingleSeatEnv("level0_1x", ticks_per_step=4) as single:
        check_env(single, skip_render_check=True)
        single.reset(seed=7)
        observation, *_ = single.step(_noop())
        assert int(observation["tick"]) == 5
    with ThawNumericSeatEnv("level0_1x", ticks_per_step=4) as numeric:
        check_env(numeric, skip_render_check=True)
