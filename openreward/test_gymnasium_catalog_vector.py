"""Live checks for the standard vector interface over filtered catalogs."""

from __future__ import annotations

import numpy as np
import pytest
import toml
from gymnasium import spaces
from gymnasium.vector import AutoresetMode, VectorEnv

from openreward import sim_manager
from openreward.gymnasium_catalog_vector import ThawCatalogVectorEnv
from openreward.gymnasium_catalog_team_vector import ThawCatalogTeamVectorEnv


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


def test_vector_preflight_rejects_invalid_slots_and_seeds():
    for count in (0, 65, True, 1.5):
        with pytest.raises(ValueError, match="num_envs"):
            ThawCatalogVectorEnv(count)
    with pytest.raises(ValueError, match="configs"):
        ThawCatalogVectorEnv(2, ["level0_1x"])
    with pytest.raises(ValueError, match="default_seed"):
        ThawCatalogVectorEnv(2, default_seed=2**64 - 1)


@requires_sim
def test_vector_keeps_filtered_slots_independent_through_terminal_and_reset(tmp_path):
    short_config = toml.load("episodes/fog_r60_1x.toml")
    short_config["max_ticks"] = 3
    short = tmp_path / "short.toml"
    short.write_text(toml.dumps(short_config))
    long_config = toml.load("episodes/level0_1x.toml")
    long_config["max_ticks"] = 6
    long = tmp_path / "long.toml"
    long.write_text(toml.dumps(long_config))

    with ThawCatalogVectorEnv(2, [str(short), str(long)]) as env:
        assert isinstance(env, VectorEnv)
        assert env.autoreset_mode == AutoresetMode.NEXT_STEP
        assert env.action_space == spaces.MultiDiscrete([96, 96])
        assert env.envs[0]._binding is not env.envs[1]._binding

        views, info = env.reset(seed=7)
        assert env.observation_space.contains(views)
        assert views["tick"][:, 0].tolist() == [1, 1]
        assert views["visible_resource_mask"].sum(axis=1).tolist() == [0, 8]
        assert views["candidate_mask"].shape == (2, 96)
        assert "wire_json" not in views and "global_state" not in views
        assert info["tick"].tolist() == [1, 1]
        assert info["_tick"].tolist() == [True, True]

        views, rewards, terminated, truncated, info = env.step([0, 0])
        assert views["tick"][:, 0].tolist() == [2, 2]
        assert rewards.tolist() == [0.0, 0.0]
        assert not terminated.any() and not truncated.any()

        terminal, rewards, terminated, truncated, info = env.step([0, 0])
        assert terminal["tick"][:, 0].tolist() == [3, 3]
        assert (terminated | truncated).tolist() == [True, False]
        assert not terminal["candidate_mask"][0].any()
        assert terminal["candidate_mask"][1].any()
        assert info["_team_result"].tolist() == [True, False]
        assert info["team_result"]["outcome"][0] in {
            "win", "partial", "loss", "timeout"
        }

        # Gymnasium resets only the finished slot on the next step.
        views, rewards, terminated, truncated, info = env.step([95, 0])
        assert views["tick"][:, 0].tolist() == [1, 4]
        assert rewards.tolist() == [0.0, 0.0]
        assert not terminated.any() and not truncated.any()
        assert views["visible_resource_mask"].sum(axis=1).tolist() == [0, 8]
        assert "team_result" not in info

        # Gymnasium's partial reset preserves the other simulator's tick.
        views, info = env.reset(
            seed=[13, None],
            options={"reset_mask": np.array([True, False], dtype=np.bool_)},
        )
        assert views["tick"][:, 0].tolist() == [1, 4]
        assert info["_tick"].tolist() == [True, False]
        assert env.observation_space.contains(views)


@requires_sim
def test_vector_replay_is_deterministic_with_explicit_reset_seed(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 3
    path = tmp_path / "short.toml"
    path.write_text(toml.dumps(config))
    with ThawCatalogVectorEnv(1, str(path)) as env:
        episodes = []
        for _ in range(2):
            env.reset(seed=19)
            for _ in range(2):
                env.step([0])
            view, reward, terminated, truncated, info = env.step([0])
            assert view["tick"][0, 0] == 1
            assert not terminated.any() and not truncated.any()
            episodes.append((view, reward, info))
        for key in episodes[0][0]:
            np.testing.assert_array_equal(episodes[0][0][key], episodes[1][0][key])
        np.testing.assert_array_equal(episodes[0][1], episodes[1][1])
        assert episodes[0][2]["tick"].tolist() == episodes[1][2]["tick"].tolist()


def test_team_vector_preflight_requires_matching_rosters():
    with pytest.raises(ValueError, match="same scientist count"):
        ThawCatalogTeamVectorEnv(2, ["level0_1x", "route_interconnected_2x"])
    with pytest.raises(ValueError, match="num_envs"):
        ThawCatalogTeamVectorEnv(True)


@requires_sim
def test_team_vector_batches_joint_actions_and_resets_finished_slot(tmp_path):
    short_config = toml.load("episodes/fog_r60_1x.toml")
    short_config["max_ticks"] = 3
    short_config["params"]["movement_speed"] = 200.0
    short = tmp_path / "short_team.toml"
    short.write_text(toml.dumps(short_config))
    long_config = toml.load("episodes/level0_1x.toml")
    long_config["max_ticks"] = 6
    long = tmp_path / "long_team.toml"
    long.write_text(toml.dumps(long_config))

    with ThawCatalogTeamVectorEnv(2, [str(short), str(long)]) as env:
        assert isinstance(env, VectorEnv)
        assert env.autoreset_mode == AutoresetMode.NEXT_STEP
        assert env.action_space == spaces.Box(0, 95, shape=(2, 2), dtype=np.int64)
        assert env.envs[0]._parallel._binding is not env.envs[1]._parallel._binding

        views, info = env.reset(seed=7)
        assert env.observation_space.contains(views)
        assert views["scientist_0"]["tick"][:, 0].tolist() == [1, 1]
        assert views["scientist_1"]["tick"][:, 0].tolist() == [1, 1]
        assert views["scientist_0"]["visible_resource_mask"].sum(axis=1).tolist() == [0, 8]
        assert views["scientist_1"]["visible_resource_mask"].sum(axis=1).tolist() == [0, 8]
        assert views["scientist_0"]["candidate_mask"].shape == (2, 96)
        assert "wire_json" not in views["scientist_0"]
        assert info["tick"].tolist() == [1, 1]

        first = views["scientist_0"]
        move = next(index for index in range(96)
                    if first["candidate_mask"][0, index]
                    and first["candidate_kinds"][0, index] == 2
                    and first["candidate_target_ids"][0, index] == 2)
        views, rewards, terminated, truncated, info = env.step([
            [move, 0], [0, 0],
        ])
        assert views["scientist_0"]["tick"][:, 0].tolist() == [2, 2]
        assert views["scientist_0"]["visible_resource_mask"].sum(axis=1)[0] > 0
        assert views["scientist_1"]["visible_resource_mask"].sum(axis=1)[0] == 0
        assert rewards.tolist() == [0.0, 0.0]
        assert not terminated.any() and not truncated.any()

        terminal, rewards, terminated, truncated, info = env.step([
            [0, 0], [0, 0],
        ])
        assert terminal["scientist_0"]["tick"][:, 0].tolist() == [3, 3]
        assert (terminated | truncated).tolist() == [True, False]
        assert all(not terminal[agent]["candidate_mask"][0].any()
                   for agent in ("scientist_0", "scientist_1"))
        assert all(terminal[agent]["candidate_mask"][1].any()
                   for agent in ("scientist_0", "scientist_1"))
        assert info["_team_result"].tolist() == [True, False]

        views, rewards, terminated, truncated, info = env.step([
            [95, 95], [0, 0],
        ])
        assert views["scientist_0"]["tick"][:, 0].tolist() == [1, 4]
        assert views["scientist_1"]["tick"][:, 0].tolist() == [1, 4]
        assert rewards.tolist() == [0.0, 0.0]
        assert not terminated.any() and not truncated.any()
        assert "team_result" not in info

        views, info = env.reset(
            seed=[13, None],
            options={"reset_mask": np.array([True, False], dtype=np.bool_)},
        )
        assert views["scientist_0"]["tick"][:, 0].tolist() == [1, 4]
        assert views["scientist_1"]["tick"][:, 0].tolist() == [1, 4]
        assert info["_tick"].tolist() == [True, False]
        assert env.observation_space.contains(views)
