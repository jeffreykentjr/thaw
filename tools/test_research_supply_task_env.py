"""The research supply Gymnasium task scores filtered, completed work."""

from __future__ import annotations

import json
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest
from gymnasium.utils.env_checker import check_env

from openreward.gymnasium_catalog_team import ThawCatalogTeamEnv
from tools import g3_catalog_two_stage as catalog
from tools import g3_two_stage_recipe as task
from tools.research_supply_task_env import ResearchSupplyTaskEnv


def _binary():
    path = Path(os.environ.get("THAW_SIM_BINARY", task.ROOT / "target/debug/thaw-sim"))
    if not path.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    return path


def _play(env, seed):
    first_raw, first_good, _ = task.first_delivery(seed)
    choices = (
        ("Gather", first_raw, 0),
        ("Process", first_raw, 0),
        ("Deposit", first_good, 0),
        ("Gather", "GeothermalOre", 0),
        ("Process", "GeothermalOre", catalog.FUEL_CODE),
        ("Deposit", "FuelRod", 0),
    )
    views, info = env.reset(seed=seed)
    sent = set()
    rewards = []
    while True:
        stage = next((index for index, name in enumerate(task.STAGES)
                      if info["milestones"][name] is None), None)
        if stage is None:
            break
        selected = None if stage in sent else catalog._choice(
            views["scientist_0"], *choices[stage])
        if selected is not None:
            sent.add(stage)
        views, reward, terminated, truncated, info = env.step(np.array(
            [selected if selected is not None else 1, 1], dtype=np.int64))
        rewards.append(reward)
        if terminated or truncated:
            break
    return views, info, rewards, terminated, truncated


def test_catalog_team_task_matches_verifier_and_checker():
    _binary()
    with ResearchSupplyTaskEnv() as env:
        check_env(env, skip_render_check=True)
        with ThawCatalogTeamEnv(str(env._config)) as generic:
            assert env.action_space == generic.action_space
            assert env.observation_space == generic.observation_space
        for seed in (0, 1):
            views, info, rewards, terminated, truncated = _play(env, seed)
            assert env.observation_space.contains(views)
            assert (terminated, truncated) == (True, False)
            assert info["task_success"] is True
            assert info["completion_tick"] == 15
            assert info["first_missing_step"] is None
            assert rewards.count(1.0) == len(task.STAGES)
            assert sum(rewards) == float(len(task.STAGES))
            assert info["milestones"] == task.verify(
                seed, task.reference_actions(seed), _binary())["milestones"]

        views, info = env.reset(seed=0)
        assert env.observation_space.contains(views)
        while True:
            views, reward, terminated, truncated, info = env.step(
                np.array([0, 0], dtype=np.int64))
            assert reward == 0.0
            if terminated or truncated:
                break
        assert (terminated, truncated) == (False, True)
        assert info["tick"] == 20
        assert info["task_success"] is False
        assert info["first_missing_step"] == "first_gather"
        assert "team_result" not in info


def test_task_scorer_receives_only_own_filtered_view():
    _binary()
    with ResearchSupplyTaskEnv() as env:
        env.reset(seed=0)
        own_before = env._team.filtered_seat_views[0]
        copied = env._team.filtered_seat_views
        copied[1]["private_marker"] = "hidden teammate state"
        assert "private_marker" not in env._team.filtered_seat_views[1]

        original = ThawCatalogTeamEnv.filtered_seat_views.fget

        def with_hidden_teammate(team):
            views = original(team)
            views[1]["private_marker"] = "hidden teammate state"
            return views

        with patch.object(ThawCatalogTeamEnv, "filtered_seat_views",
                          property(with_hidden_teammate)):
            with patch.object(task, "_score", wraps=task._score) as scorer:
                env.step(np.array([0, 0], dtype=np.int64))
        assert scorer.call_count == 1
        before, after = scorer.call_args.args[:2]
        assert before == own_before
        assert after == env._team.filtered_seat_views[0]
        assert "private_marker" not in json.dumps([before, after])


def test_early_simulator_loss_terminates_but_deadline_truncates():
    _binary()
    original = task.build_episode

    def early_loss(seed):
        config = original(seed)
        config["outpost"]["initial_integrity"] = 1.5
        for system in ("thermal", "power", "biofilter"):
            config["outpost"][system]["initial_buffer"] = 0.0
        return config

    with patch.object(task, "build_episode", side_effect=early_loss):
        with ResearchSupplyTaskEnv() as env:
            with ThawCatalogTeamEnv(str(env._config)) as generic:
                generic.reset(seed=0)
                _, _, generic_terminated, generic_truncated, generic_info = (
                    generic.step([0, 0]))
                assert (generic_terminated, generic_truncated) == (True, False)
                assert generic_info["team_result"]["outcome"] == "loss"
                assert generic_info["team_result"]["survival_ticks"] == 2

            env.reset(seed=0)
            _, reward, terminated, truncated, info = env.step([0, 0])
            assert (reward, terminated, truncated) == (0.0, True, False)
            assert info["tick"] == 2 and not info["task_success"]
            assert info["first_missing_step"] == "first_gather"
            assert "team_result" not in info

    with ResearchSupplyTaskEnv() as env:
        env.reset(seed=0)
        while True:
            _, reward, terminated, truncated, info = env.step([0, 0])
            if terminated or truncated:
                break
        assert reward == 0.0
        assert (terminated, truncated) == (False, True)
        assert info["tick"] == 20
