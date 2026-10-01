"""The research supply PettingZoo task scores filtered, completed work."""

from __future__ import annotations

import json
import os
from pathlib import Path
from unittest.mock import patch

import pytest
from pettingzoo.test import parallel_api_test

from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from tools import g3_catalog_two_stage as catalog
from tools import g3_two_stage_recipe as task
from tools.research_supply_parallel_env import ResearchSupplyParallelEnv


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
    views, infos = env.reset(seed=seed)
    sent = set()
    rewards = []
    while env.agents:
        milestones = infos["scientist_0"]["milestones"]
        stage = next((index for index, name in enumerate(task.STAGES)
                      if milestones[name] is None), None)
        selected = None if stage is None or stage in sent else catalog._choice(
            views["scientist_0"], *choices[stage])
        if selected is not None:
            sent.add(stage)
        views, reward, ends, timeouts, infos = env.step({
            "scientist_0": selected if selected is not None else 1,
            "scientist_1": 1,
        })
        assert reward["scientist_0"] == reward["scientist_1"]
        rewards.append(reward["scientist_0"])
    return views, infos, rewards, ends, timeouts


def test_parallel_task_completes_and_passes_official_checker():
    binary = _binary()
    parallel_api_test(ResearchSupplyParallelEnv(), num_cycles=4)
    with ResearchSupplyParallelEnv() as env:
        with ThawCatalogParallelEnv(str(env._config)) as generic:
            for agent in env.possible_agents:
                assert env.action_space(agent) == generic.action_space(agent)
                assert env.observation_space(agent) == generic.observation_space(agent)
        for seed in (0, 1):
            views, infos, rewards, ends, timeouts = _play(env, seed)
            assert all(env.observation_space(agent).contains(view)
                       for agent, view in views.items())
            assert set(ends.values()) == {True}
            assert set(timeouts.values()) == {False}
            for info in infos.values():
                assert info["task_success"] is True
                assert info["completion_tick"] == 15
                assert info["first_missing_step"] is None
                assert "team_result" not in info
            assert rewards.count(1.0) == len(task.STAGES)
            assert sum(rewards) == float(len(task.STAGES))
            assert infos["scientist_0"]["milestones"] == task.verify(
                seed, task.reference_actions(seed), binary)["milestones"]
            assert env.step({}) == ({}, {}, {}, {}, {})

        _, infos = env.reset(seed=0)
        while env.agents:
            _, rewards, ends, timeouts, infos = env.step({agent: 0
                                                          for agent in env.agents})
            assert set(rewards.values()) == {0.0}
        assert set(ends.values()) == {False}
        assert set(timeouts.values()) == {True}
        assert {info["tick"] for info in infos.values()} == {20}
        assert {info["first_missing_step"] for info in infos.values()} == {
            "first_gather"}


def test_task_scorer_sees_only_scientist_zero_filtered_view():
    _binary()
    with ResearchSupplyParallelEnv() as env:
        env.reset(seed=0)
        own_before = env._team.filtered_seat_views[0]
        original = ThawCatalogParallelEnv.filtered_seat_views.fget

        def with_hidden_teammate(team):
            views = original(team)
            views[1]["private_marker"] = "hidden teammate state"
            return views

        with patch.object(ThawCatalogParallelEnv, "filtered_seat_views",
                          property(with_hidden_teammate)):
            with patch.object(task, "_score", wraps=task._score) as scorer:
                env.step({"scientist_0": 0, "scientist_1": 0})
        assert scorer.call_count == 1
        before, after = scorer.call_args.args[:2]
        assert before == own_before
        assert after == env._team.filtered_seat_views[0]
        assert "private_marker" not in json.dumps([before, after])


def test_early_loss_terminates_while_deadline_truncates():
    _binary()
    original = task.build_episode

    def early_loss(seed):
        config = original(seed)
        config["outpost"]["initial_integrity"] = 1.5
        for system in ("thermal", "power", "biofilter"):
            config["outpost"][system]["initial_buffer"] = 0.0
        return config

    with patch.object(task, "build_episode", side_effect=early_loss):
        with ResearchSupplyParallelEnv() as env:
            env.reset(seed=0)
            _, rewards, ends, timeouts, infos = env.step({
                "scientist_0": 0, "scientist_1": 0})
            assert set(rewards.values()) == {0.0}
            assert set(ends.values()) == {True}
            assert set(timeouts.values()) == {False}
            assert {info["tick"] for info in infos.values()} == {2}
            assert all(not info["task_success"] and "team_result" not in info
                       for info in infos.values())
