"""A live research choice with seasonal regrowth and pollution spillover."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import toml

from openreward.python_api import ThawMultiSeat

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes/ecology_research_choice_dev.toml"


def _binary() -> Path:
    path = Path(os.environ.get("THAW_SIM_BINARY", ROOT / "target/debug/thaw-sim"))
    if not path.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    return path


def _run_to(env: ThawMultiSeat, state, tick: int):
    while state.tick < tick:
        state = env.step()
    return state


def _resource_rate(observation: dict, node_id: int) -> float:
    resource = next(row for row in observation["visible_resources"]
                    if row["node_id"] == node_id)
    return resource["regen_rate"]


def _pollution(observation: dict, zone_id: int) -> float:
    zone = next(row for row in observation["visible_zones"]
                if row["zone_id"] == zone_id)
    return zone["extraction_pollution"]


@pytest.mark.parametrize("branch", ["thermal_focus", "biofilter_focus"])
def test_research_choice_changes_survival_focus_in_a_living_basin(
        branch: str, monkeypatch):
    monkeypatch.setenv("THAW_SIM_BINARY", str(_binary().resolve()))
    episode = toml.loads(EPISODE.read_text())
    seed = episode["seed"]
    with ThawMultiSeat() as env:
        state = env.reset(str(EPISODE), seed=seed)
        assert env.episode_info["scenario_criteria"] == [{
            "type": "complete_any_research",
            "node_ids": ["thermal_focus", "biofilter_focus"],
        }]
        assert _resource_rate(state.observations[0], 8) == pytest.approx(0.0018)
        assert _pollution(state.observations[0], 1) == 0.0

        state = _run_to(env, state, 1)
        if branch == "thermal_focus":
            raw_node, product, subsystem = 7, "HeatCell", "thermal"
        else:
            raw_node, product, subsystem = 8, "FilterCompound", "biofilter"
        state = env.step({0: {"Gather": {"resource_node": raw_node}}})
        state = _run_to(env, state, 4)
        if branch == "thermal_focus":
            assert _pollution(state.observations[0], 1) == pytest.approx(0.25)
            assert _resource_rate(state.observations[0], 8) == pytest.approx(0.00144)
        else:
            assert _pollution(state.observations[0], 1) == 0.0
        state = _run_to(env, state, 11)
        if branch == "thermal_focus":
            # Spillover has reached the neighboring zone's plant by this tick.
            assert _pollution(state.observations[0], 2) > 0.0
            assert _resource_rate(state.observations[0], 10) < 0.003
            assert _resource_rate(state.observations[0], 8) < 0.0054
        else:
            assert _resource_rate(state.observations[0], 8) == pytest.approx(0.0054)

        state = env.step({0: {"Process": {"input_slot": 0, "station": 0}}})
        state = _run_to(env, state, 14)
        assert any(slot["item_type"] == product
                   for slot in state.observations[0]["self_state"]["inventory"])
        state = env.step({0: {"Deposit": {"target": 0, "slot": 1}}})
        assert branch in state.observations[0]["research_unlocked"]
        other_branch = ("biofilter_focus" if branch == "thermal_focus"
                        else "thermal_focus")
        assert other_branch not in state.observations[0]["research_unlocked"]
        before = state.observations[0]["base_status"][subsystem]["buffer"]
        state = env.step()
        after = state.observations[0]["base_status"][subsystem]["buffer"]
        drain_rate = episode["outpost"][subsystem]["drain_rate"]
        assert 0.4 < (before - after) / drain_rate < 0.6
        event_resource = "GeothermalOre" if branch == "thermal_focus" else "XenofloraSample"
        assert any(
            row["resource_type"] == event_resource
            and row["quantity_max"] == 12.0
            and row["regen_rate"] == 0.0
            for row in state.observations[0]["visible_resources"]
        )

        # The geothermal route creates local pollution. Gathering xenoflora
        # later clears it, which restores that node's seasonal growth rate.
        if branch == "biofilter_focus":
            state = _run_to(env, state, 19)
            state = env.step({0: {"Gather": {"resource_node": 7}}})
            state = _run_to(env, state, 22)
        polluted_rate = _resource_rate(state.observations[0], 8)
        assert _pollution(state.observations[0], 1) > 0.0
        if branch == "thermal_focus":
            assert _pollution(state.observations[0], 2) > 0.0
        state = _run_to(env, state, state.tick + 1)
        state = env.step({0: {"Gather": {"resource_node": 8}}})
        state = _run_to(env, state, state.tick + 2)
        assert _pollution(state.observations[0], 1) == 0.0
        clean_rate = _resource_rate(state.observations[0], 8)
        assert clean_rate == pytest.approx(
            0.0054 if branch == "thermal_focus" else 0.0018
        )
        assert clean_rate > polluted_rate

        state = _run_to(env, state, 80)
        assert state.terminated
        assert state.result["outcome"] == "win"
        assert state.result["scenario_results"][0]["met"] is True
        assert state.result["scenario_results"][0]["detail"] == (
            f"committed research choice {branch}")
