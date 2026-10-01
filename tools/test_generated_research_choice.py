"""Two real resource routes must finish one generated research choice task."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import toml

from openreward.python_api import ThawMultiSeat
from openreward.catalog_actions import CatalogMapper
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv
from tools.generate_research_choice import build_episode
from tools.research_choice_catalog import play


def _binary() -> Path:
    path = Path(os.environ.get("THAW_SIM_BINARY", "target/debug/thaw-sim"))
    if not path.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    return path


def _run_to(env, state, tick):
    while state.tick < tick:
        state = env.step()
    return state


@pytest.mark.parametrize("seed", [0, 1])
@pytest.mark.parametrize("branch", ["heat", "filter"])
def test_both_generated_choices_win_with_distinct_effects(seed, branch, tmp_path,
                                                          monkeypatch):
    monkeypatch.setenv("THAW_SIM_BINARY", str(_binary().resolve()))
    episode = build_episode(seed)
    path = tmp_path / "episode.toml"
    path.write_text(toml.dumps(episode))
    node = f"{branch}_focus"
    other = "filter_focus" if branch == "heat" else "heat_focus"
    resource = 7 if branch == "heat" else 8
    item = "HeatCell" if branch == "heat" else "FilterCompound"
    subsystem = episode["tech_tree"]["nodes"][1 if branch == "heat" else 2][
        "effect"]["subsystem"]

    with ThawMultiSeat() as env:
        state = env.reset(str(path), seed=seed)
        graph = env.episode_info["tech_tree"]
        assert graph["nodes"][1]["choice_group"] == "focus"
        assert graph["nodes"][2]["choice_group"] == "focus"
        assert env.episode_info["scenario_criteria"] == [{
            "type": "complete_any_research",
            "node_ids": ["heat_focus", "filter_focus"],
        }]
        assert all(view["research_unlocked"] == ["survey"]
                   for view in state.observations.values())

        state = _run_to(env, state, 1)
        state = env.step({0: {"Gather": {"resource_node": resource}}})
        state = _run_to(env, state, 4)
        assert any(slot["item_type"] == ("GeothermalOre" if branch == "heat"
                                               else "XenofloraSample") for slot in
                   state.observations[0]["self_state"]["inventory"])
        state = env.step({0: {"Process": {"input_slot": 0, "station": 0}}})
        state = _run_to(env, state, 7)
        assert any(slot["item_type"] == item for slot in
                   state.observations[0]["self_state"]["inventory"])
        state = env.step({0: {"Deposit": {"target": 0, "slot": 1}}})
        assert state.tick == 8
        for view in state.observations.values():
            assert view["research_unlocked"] == sorted(["survey", node])
            assert any(event["event_type"] == "tech_committed"
                       and event["data"]["node"] == node for event in view["events"])

        saved = env.save_snapshot()
        next_state = env.step()
        assert env.restore_snapshot(saved) == state
        assert env.step() == next_state
        selected_drop = (state.observations[0]["base_status"][subsystem]["buffer"]
                         - next_state.observations[0]["base_status"][subsystem]["buffer"])
        other_system = "biofilter" if subsystem == "thermal" else "thermal"
        other_drop = (state.observations[0]["base_status"][other_system]["buffer"]
                      - next_state.observations[0]["base_status"][other_system]["buffer"])
        selected_rate = episode["outpost"][subsystem]["drain_rate"]
        other_rate = episode["outpost"][other_system]["drain_rate"]
        assert 0.4 < selected_drop / selected_rate < 0.6
        assert 0.9 < other_drop / other_rate < 1.1
        state = next_state
        state = env.step({0: {"Gather": {"resource_node": 8 if branch == "heat" else 7}}})
        state = _run_to(env, state, 12)
        state = env.step({0: {"Process": {"input_slot": 0, "station": 0}}})
        state = _run_to(env, state, 15)
        state = env.step({0: {"Deposit": {"target": 0, "slot": 1}}})
        assert state.observations[0]["last_action_outcome"]["result"] == "success"
        assert state.observations[0]["research_unlocked"] == sorted(["survey", node])
        assert state.observations[0]["base_status"][subsystem]["buffer"] > 0
        while not state.terminated:
            state = env.step()
        assert state.result["outcome"] == "win"
        assert state.result["scenario_results"][0]["met"] is True
        assert state.result["scenario_results"][0]["detail"] == (
            f"committed research choice {node}")
        assert all(view["research_unlocked"] == sorted(["survey", node])
                   for view in state.observations.values())
        assert other not in state.observations[0]["research_unlocked"]


def test_no_research_choice_does_not_win(tmp_path, monkeypatch):
    monkeypatch.setenv("THAW_SIM_BINARY", str(_binary().resolve()))
    path = tmp_path / "episode.toml"
    path.write_text(toml.dumps(build_episode(0)))
    with ThawMultiSeat() as env:
        state = env.reset(str(path), seed=0)
        while not state.terminated:
            state = env.step()
        assert state.result["outcome"] == "partial"
        assert state.result["scenario_results"][0]["met"] is False
        assert state.result["scenario_results"][0]["detail"] == (
            "committed research choice none")


def test_seed_deterministically_changes_which_system_gets_protected():
    even = build_episode(0)
    odd = build_episode(1)
    assert build_episode(0) == even
    assert [node["effect"]["subsystem"] for node in even["tech_tree"]["nodes"][1:]] == [
        "thermal", "biofilter"]
    assert [node["effect"]["subsystem"] for node in odd["tech_tree"]["nodes"][1:]] == [
        "biofilter", "thermal"]
    with pytest.raises(ValueError, match="seed"):
        build_episode(-1)


def test_numeric_catalog_shows_either_goal_and_mutual_exclusion():
    episode = build_episode(0)
    registration = {"tech_tree": episode["tech_tree"],
                    "scenario_criteria": episode["scenario"]["success_criteria"]}
    fields = CatalogMapper._research_registration(registration)["fields"]
    assert fields["research_node_mask"][:3].tolist() == [1, 1, 1]
    assert fields["research_goal"][:3].tolist() == [0, 0, 0]
    assert fields["research_goal_any"][:3].tolist() == [0, 1, 1]
    assert fields["research_choice_group"][:3].tolist() == [0, 1, 1]
    assert fields["research_trigger_codes"][:3].tolist() == [1, 2, 4]
    assert fields["research_drain_system"][:3].tolist() == [0, 1, 3]
    assert fields["research_drain_multiplier"][:3].tolist() == [0.0, 0.5, 0.5]


def test_live_catalog_exposes_generated_choice(tmp_path, monkeypatch):
    monkeypatch.setenv("THAW_SIM_BINARY", str(_binary().resolve()))
    path = tmp_path / "episode.toml"
    path.write_text(toml.dumps(build_episode(0)))
    with ThawCatalogSeatEnv(str(path)) as env:
        observation, _ = env.reset(seed=0)
        assert env.observation_space.contains(observation)
        assert observation["research_goal_any"][:3].tolist() == [0, 1, 1]
        assert observation["research_choice_group"][:3].tolist() == [0, 1, 1]
        assert observation["research_drain_system"][:3].tolist() == [0, 1, 3]


@pytest.mark.parametrize("seed", [0, 1])
@pytest.mark.parametrize("protect", ["thermal", "biofilter"])
def test_numeric_catalog_policy_wins_either_research_choice(seed, protect, monkeypatch):
    monkeypatch.setenv("THAW_SIM_BINARY", str(_binary().resolve()))
    result = play(seed, protect)
    expected_product = ("HeatCell" if (seed % 2 == 0) == (protect == "thermal")
                        else "FilterCompound")
    assert result["route"] == expected_product
    assert result["outcome"] == "win"
    assert result["goal_committed"] is True
    assert [row["kind"] for row in result["actions"]] == [
        "Gather", "Process", "Deposit"]
    assert result["tick"] == 20


def test_numeric_catalog_passive_control_is_partial(monkeypatch):
    monkeypatch.setenv("THAW_SIM_BINARY", str(_binary().resolve()))
    result = play(0, "thermal", noop=True)
    assert result["outcome"] == "partial"
    assert result["goal_committed"] is False
    assert result["actions"] == []
