"""Live contract checks for centralized numeric catalog control."""

from __future__ import annotations

import numpy as np
import pytest
import toml
from gymnasium.utils.env_checker import check_env

from openreward import sim_manager
from openreward.catalog_actions import CANDIDATE_CAPACITY
from openreward.gymnasium_catalog_team import ThawCatalogTeamEnv
from openreward.pettingzoo_parallel import TEAM_REWARD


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
def test_checker_and_two_seat_routing_with_filtered_masks(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 20
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "catalog_team_fog.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogTeamEnv(str(path)) as env:
        assert env.action_space.nvec.tolist() == [CANDIDATE_CAPACITY] * 2
        check_env(env, skip_render_check=True)
        views, info = env.reset(seed=7)
        assert info == {"tick": 1}
        assert env.observation_space.contains(views)
        first, second = views["scientist_0"], views["scientist_1"]
        assert not first["visible_resource_mask"].any()
        assert not second["visible_resource_mask"].any()
        assert "wire_json" not in first and "global_state" not in second
        move = next(index for index in range(CANDIDATE_CAPACITY)
                    if first["candidate_mask"][index]
                    and first["candidate_kinds"][index] == 2
                    and first["candidate_target_ids"][index] == 2)
        with pytest.raises(ValueError, match="one catalog row per scientist"):
            env.step([move])
        assert env._parallel._binding._bridge.actions_sent == 0

        views, reward, terminated, truncated, info = env.step(
            np.array([move, 0], dtype=np.int64)
        )
        first, second = views["scientist_0"], views["scientist_1"]
        assert first["visible_resource_mask"].any()
        assert not second["visible_resource_mask"].any()
        assert not np.array_equal(first["self_features"][:2],
                                  second["self_features"][:2])
        assert any(first["candidate_mask"] & (first["candidate_kinds"] == 3))
        assert not any(second["candidate_mask"] & (second["candidate_kinds"] == 3))
        assert first["zone_ids"].tolist() == second["zone_ids"].tolist()
        assert env._parallel._binding._bridge.actions_sent == 2
        assert (reward, terminated, truncated, info) == (0.0, False, False, {"tick": 2})

        views, _, _, _, info = env.step([1, 18])
        assert info == {"tick": 3, "masked_actions": {"scientist_1": 18}}
        assert {int(row["tick"][0]) for row in views.values()} == {3}


@requires_sim
def test_shared_terminal_result_and_reset(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 3
    path = tmp_path / "catalog_team_terminal.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogTeamEnv(str(path)) as env:
        with pytest.raises(RuntimeError, match="reset must be called"):
            env.step([0, 0])
        views, _ = env.reset(seed=9)
        assert env.observation_space.contains(views)
        views, reward, terminated, truncated, info = env.step([1, 0])
        assert (reward, terminated, truncated, info["tick"]) == (0.0, False, False, 2)
        views, reward, terminated, truncated, info = env.step([1, 0])
        assert terminated != truncated
        assert reward == TEAM_REWARD[info["team_result"]["outcome"]]
        assert env.observation_space.contains(views)
        assert all(not row["candidate_mask"].any() for row in views.values())
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.step([0, 0])
        views, info = env.reset(seed=9)
        assert info["tick"] == 1
        assert env.observation_space.contains(views)


@requires_sim
def test_snapshot_reopens_team_and_replays_null_joint_action(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 4
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "catalog_team_branching.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogTeamEnv(str(path)) as env:
        with pytest.raises(RuntimeError, match="reset must be called"):
            env.save_snapshot()
        original, _ = env.reset(seed=7)
        saved = env.save_snapshot()
        first = original["scientist_0"]
        move = next(index for index in range(CANDIDATE_CAPACITY)
                    if first["candidate_mask"][index]
                    and first["candidate_kinds"][index] == 2
                    and first["candidate_target_ids"][index] == 2)
        null_turn = env.step([0, 0])
        env.restore_snapshot(saved)
        moved, *_ = env.step([move, 0])
        assert moved["scientist_0"]["visible_resource_mask"].any()
        assert not moved["scientist_1"]["visible_resource_mask"].any()

        restored, info = env.restore_snapshot(saved)
        assert info == {"tick": saved.tick}
        assert env.observation_space.contains(restored)
        for agent in env.possible_agents:
            for key in original[agent]:
                np.testing.assert_array_equal(restored[agent][key], original[agent][key])
        replay = env.step([0, 0])
        for agent in env.possible_agents:
            for key in null_turn[0][agent]:
                np.testing.assert_array_equal(
                    replay[0][agent][key], null_turn[0][agent][key],
                )
        assert replay[1:] == null_turn[1:]
        while not (replay[2] or replay[3]):
            replay = env.step([0, 0])
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.save_snapshot()
        restored, info = env.restore_snapshot(saved)
        assert info == {"tick": saved.tick}
        assert restored["scientist_0"]["candidate_mask"][move]
        assert env.step([0, 0])[4]["tick"] == saved.tick + 1
