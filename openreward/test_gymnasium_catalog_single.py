"""Live checks for the filtered numeric scientist action catalog."""

from __future__ import annotations

from copy import deepcopy

import numpy as np
import pytest
import toml
from gymnasium.utils.env_checker import check_env

from openreward import sim_manager
from openreward.gymnasium_catalog_single import (
    CANDIDATE_CAPACITY, FEATURE_NAMES, ThawCatalogSeatEnv,
)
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


def _choices(view, kind):
    return [index for index in range(CANDIDATE_CAPACITY)
            if view["candidate_mask"][index]
            and view["candidate_kinds"][index] == kind]


def _until(env, view, kind):
    for _ in range(8):
        if _choices(view, kind):
            return view
        view, *_ = env.step(1)  # Continue the active multi-tick action.
    raise AssertionError(f"work offer {kind} did not appear")


@requires_sim
def test_live_recipe_and_deposit_choices_execute_distinct_targets(tmp_path):
    config = toml.load("episodes/old/validation_extraction.toml")
    config["agents"]["count"] = 1
    config["max_ticks"] = 80
    config["extraction"]["extraction_tick"] = 70
    config["params"].update(
        gather_duration=2, process_duration=2,
        geothermal_fuel_recipe=True,
    )
    path = tmp_path / "catalog_extraction.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogSeatEnv(str(path)) as env:
        view, info = env.reset(seed=42)
        assert info == {"tick": 1}
        assert env.action_space.n == CANDIDATE_CAPACITY
        assert env.observation_space.contains(view)
        assert "wire_json" not in view and "global_state" not in view
        assert len(FEATURE_NAMES) == view["candidate_features"].shape[1]
        gather = _choices(view, 3)
        assert len(gather) >= 2
        ore_id = next(row["node_id"] for row in
                      env._binding._bridge.get_observation_at_tick(0, 1)[
                          "available_actions"]["can_gather"]
                      if row["resource_type"] == "GeothermalOre")
        chosen = next(index for index in gather
                      if int(view["candidate_target_ids"][index]) == ore_id)
        view, *_ = env.step(chosen)
        view = _until(env, view, 4)
        process = _choices(view, 4)
        default = next(index for index in process
                       if view["candidate_recipe_codes"][index] == 0)
        fuel = next(index for index in process
                    if view["candidate_recipe_codes"][index] == 1)
        assert default != fuel
        assert view["candidate_slots"][default] == view["candidate_slots"][fuel]
        view, *_ = env.step(fuel)
        view = _until(env, view, 5)
        deposits = _choices(view, 5)
        assert {int(view["candidate_target_ids"][index]) for index in deposits} == {0, 1}
        depot = next(index for index in deposits
                     if view["candidate_target_ids"][index] == 1)
        view, *_ = env.step(depot)
        for _ in range(8):
            wire = env._binding._bridge.get_observation_at_tick(0, int(view["tick"][0]))
            if wire["base_status"]["extraction_depot"]["fuel_rods"]["stored"] > 0:
                break
            view, *_ = env.step(1)
        assert wire["base_status"]["extraction_depot"]["fuel_rods"]["stored"] > 0

        view, _ = env.reset(seed=42)
        ore = next(index for index in _choices(view, 3)
                   if view["candidate_target_ids"][index] == ore_id)
        view, *_ = env.step(ore)
        view = _until(env, view, 4)
        default = next(index for index in _choices(view, 4)
                       if view["candidate_recipe_codes"][index] == 0)
        view, *_ = env.step(default)
        view = _until(env, view, 5)
        before = env._binding._bridge.get_observation_at_tick(0, int(view["tick"][0]))[
            "base_status"]["thermal"]["buffer"]
        outpost = next(index for index in _choices(view, 5)
                       if view["candidate_target_ids"][index] == 0)
        view, *_ = env.step(outpost)
        for _ in range(8):
            wire = env._binding._bridge.get_observation_at_tick(0, int(view["tick"][0]))
            if wire["base_status"]["thermal"]["buffer"] > before:
                break
            view, *_ = env.step(1)
        assert wire["base_status"]["thermal"]["buffer"] > before


@requires_sim
def test_live_cache_offers_follow_the_scientist_inventory(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 35
    config["params"].update(movement_speed=200.0, gather_duration=2)
    config["map"]["zones"][2]["position"] = {"x": -8.0, "y": 0.0}
    config["outpost"]["raw_cache_slots"] = 2
    path = tmp_path / "catalog_fog_cache.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogSeatEnv(str(path)) as env:
        view, _ = env.reset(seed=7)
        wire = env._binding._bridge.get_observation_at_tick(0, 1)
        ore_ids = {row["node_id"] for row in wire["available_actions"]["can_gather"]
                   if row["resource_type"] == "GeothermalOre"}
        ore = next(i for i in _choices(view, 3)
                   if int(view["candidate_target_ids"][i]) in ore_ids)
        view, *_ = env.step(ore)
        for _ in range(8):
            wire = env._binding._bridge.get_observation_at_tick(0, int(view["tick"][0]))
            if wire["self_state"]["inventory"][0]["item_type"] == "GeothermalOre":
                break
            view, *_ = env.step(1)
        view = _until(env, view, 6)
        store = _choices(view, 6)
        assert len(store) == 1
        view, *_ = env.step(store[0])
        view = _until(env, view, 7)
        assert _choices(view, 7)


@requires_sim
def test_live_fog_catalog_uses_only_filtered_resource_offers(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 20
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "catalog_fog.toml"
    path.write_text(toml.dumps(config))
    with ThawCatalogSeatEnv(str(path)) as env:
        check_env(env, skip_render_check=True)
        view, _ = env.reset(seed=7)
        own = env._binding._bridge.get_observation_at_tick(0, 1)
        assert own["visible_resources"] == []
        assert not view["visible_resource_mask"].any()
        assert not _choices(view, 3)
        assert "wire_json" not in view and "global_state" not in view
        view, _, _, _, info = env.step(17)
        assert info["masked_action"] == 17
        assert not _choices(view, 3)
        move = next(index for index in _choices(view, 2)
                    if view["candidate_target_ids"][index] == 2)
        view, *_ = env.step(move)
        view = _until(env, view, 3)
        wire = env._binding._bridge.get_observation_at_tick(0, int(view["tick"][0]))
        assert {int(view["candidate_target_ids"][i]) for i in _choices(view, 3)} == {
            row["node_id"] for row in wire["available_actions"]["can_gather"]
        }


@requires_sim
def test_other_seat_cannot_change_candidates_and_overflow_is_explicit():
    with ThawCatalogSeatEnv("fog_r60_1x") as env:
        env.reset(seed=7)
        own = env._binding._bridge.get_observation_at_tick(0, 1)
        other = deepcopy(own)
        baseline = env._view(Transition(1, {0: own, 1: other}, False, None))
        other["available_actions"]["can_maintain"] = ["Power"]
        other["self_state"]["inventory"][0] = {
            "slot_index": 0, "item_type": "HeatCell", "quantity": 9, "quality": 1.0,
        }
        other["available_actions"]["can_gather"] = [{
            "node_id": 999, "resource_type": "GeothermalOre",
            "position": {"x": 0.0, "y": 0.0},
            "estimated_quantity": 5.0, "estimated_quality": 1.0,
        }]
        after = env._view(Transition(1, {0: own, 1: other}, False, None))
        for key in baseline:
            np.testing.assert_array_equal(after[key], baseline[key])

        own_inventory = deepcopy(own)
        own_inventory["self_state"]["inventory"][0] = {
            "slot_index": 0, "item_type": "GeothermalOre", "quantity": 5,
            "quality": 1.0,
        }
        carrying = env._view(Transition(1, {0: own_inventory, 1: other}, False, None))
        assert carrying["inventory_items"][0].tolist() == [1.0, 5.0]
        assert not carrying["inventory_items"][1:].any()

        own_maint = deepcopy(own)
        own_maint["available_actions"]["can_maintain"] = ["Power"]
        own_maint["base_status"]["power"]["health"] = 50.0
        maintenance = env._view(Transition(1, {0: own_maint, 1: other}, False, None))
        choices = _choices(maintenance, 8)
        assert len(choices) == 1
        assert maintenance["candidate_slots"][choices[0]] == 1
        assert maintenance["candidate_features"][choices[0], -1] == 50.0

        own = deepcopy(own)
        own["available_actions"]["can_gather"] = [
            {"node_id": 1000 + index, "resource_type": "GeothermalOre",
             "position": {"x": 0.0, "y": 0.0},
             "estimated_quantity": 5.0, "estimated_quality": 1.0}
            for index in range(CANDIDATE_CAPACITY)
        ]
        with pytest.raises(RuntimeError, match="exceeding catalog capacity"):
            env._view(Transition(1, {0: own, 1: other}, False, None))


@requires_sim
def test_terminal_view_masks_all_candidates(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 3
    path = tmp_path / "catalog_terminal.toml"
    path.write_text(toml.dumps(config))
    with ThawCatalogSeatEnv(str(path)) as env:
        view, _ = env.reset(seed=9)
        assert view["candidate_mask"][0:2].tolist() == [1, 1]
        view, _, terminated, truncated, info = env.step(1)
        assert not terminated and not truncated
        view, reward, terminated, truncated, info = env.step(1)
        assert terminated or truncated
        assert not view["candidate_mask"].any()
        assert info["team_result"]["outcome"] in {"win", "partial", "loss", "timeout"}
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.step(0)


@requires_sim
def test_snapshot_rebuilds_catalog_after_divergence_and_terminal(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 4
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "catalog_branching.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogSeatEnv(str(path)) as env:
        with pytest.raises(RuntimeError, match="reset must be called"):
            env.save_snapshot()
        original, _ = env.reset(seed=7)
        saved = env.save_snapshot()
        move = next(index for index in _choices(original, 2)
                    if original["candidate_target_ids"][index] == 2)
        null_turn = env.step(0)
        env.restore_snapshot(saved)
        moved, *_ = env.step(move)
        assert moved["visible_resource_mask"].any()
        assert not null_turn[0]["visible_resource_mask"].any()

        restored, info = env.restore_snapshot(saved)
        assert info == {"tick": saved.tick}
        for key in original:
            np.testing.assert_array_equal(restored[key], original[key])
        assert env._commands[move] == {"Move": {"target": {
            "x": float(original["candidate_features"][move, 0]),
            "y": float(original["candidate_features"][move, 1]),
        }}}
        replay = env.step(0)
        for key in null_turn[0]:
            np.testing.assert_array_equal(replay[0][key], null_turn[0][key])
        assert replay[1:] == null_turn[1:]
        while not (replay[2] or replay[3]):
            replay = env.step(0)
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.save_snapshot()
        restored, info = env.restore_snapshot(saved)
        assert info == {"tick": saved.tick}
        assert restored["candidate_mask"][move]
        assert env.step(0)[4]["tick"] == saved.tick + 1
