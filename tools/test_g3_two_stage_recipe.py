"""Live checks for the public generated research prerequisite task."""

from __future__ import annotations

import copy
import os
from pathlib import Path

import pytest
import toml

from openreward.python_api import ThawMultiSeat
from tools import g3_two_stage_recipe as task


def binary_path() -> Path:
    path = Path(os.environ.get("THAW_SIM_BINARY", task.ROOT / "target/debug/thaw-sim"))
    if not path.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    return path


@pytest.mark.parametrize("seed,first_good", [(0, "HeatCell"), (1, "FilterCompound")])
def test_generated_prerequisite_has_live_reference_and_passive_control(seed, first_good):
    assert task.first_delivery(seed)[1] == first_good
    binary = binary_path()
    reference = task.verify(seed, task.reference_actions(seed), binary)
    passive = task.verify(seed, [], binary)
    assert reference["status"] == "accepted"
    assert list(reference["milestones"].values()) == [4, 7, 8, 11, 14, 15]
    assert passive["status"] == "rejected"
    assert all(tick is None for tick in passive["milestones"].values())


def test_failed_recipe_or_wrong_first_material_cannot_complete():
    binary = binary_path()
    actions = copy.deepcopy(task.reference_actions(1))
    actions[0]["action"]["Gather"]["resource_node"] = 7
    result = task.verify(1, actions, binary)
    assert result["status"] == "rejected"
    assert result["milestones"]["first_gather"] is None

    actions = copy.deepcopy(task.reference_actions(0))
    actions[4]["action"]["Process"]["recipe_id"] = "geothermal_ore_to_heat_cell"
    result = task.verify(0, actions, binary)
    assert result["status"] == "rejected"
    assert result["milestones"]["fuel_process"] is None


def test_locked_recipe_is_absent_and_authoritatively_refused(tmp_path, monkeypatch):
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary_path()))
    episode = tmp_path / "episode.toml"
    episode.write_text(toml.dumps(task.build_episode(0)))
    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=0)
        state = env.step({0: {"Gather": {"resource_node": 7}}})
        while state.tick < 4:
            state = env.step()
        offers = state.observations[0]["available_actions"]["can_process"]
        assert task.FUEL_RECIPE not in {
            recipe["recipe_id"] for target in offers for recipe in target["recipes"]}
        state = env.step({0: {"Process": {
            "input_slot": 0, "station": 0, "recipe_id": task.FUEL_RECIPE}}})
        assert state.observations[0]["last_action_outcome"]["result"] == "failed_precondition"
        assert task._quantity(state.observations[0], "GeothermalOre") == 5


def test_reference_can_shift_later_without_matching_exact_ticks():
    actions = copy.deepcopy(task.reference_actions(0))
    for row in actions[1:]:
        row["tick"] += 1
    assert task.verify(0, actions, binary_path())["status"] == "accepted"
