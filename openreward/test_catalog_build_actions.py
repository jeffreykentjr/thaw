"""Filtered numeric Build choices and one live construction."""

from __future__ import annotations

import shlex
from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest
import toml

from openreward import sim_manager
from openreward.catalog_actions import (
    CANDIDATE_CAPACITY, FEATURE_NAMES, KIND_NAMES, REGISTRY_RECIPE_CODE,
)
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from openreward.python_api import Transition


def _choices(view, kind):
    code = KIND_NAMES.index(kind)
    return [index for index in range(CANDIDATE_CAPACITY)
            if view["candidate_mask"][index]
            and view["candidate_kinds"][index] == code]


def _requires_sim():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")


def test_parallel_build_and_material_rows_follow_each_seats_offers():
    _requires_sim()
    with ThawCatalogParallelEnv("level0_1x") as env:
        env.reset(seed=7)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        wires[0]["available_actions"]["can_build"] = {
            "has_materials": True, "material_quantity": 1,
            "buildable": [
                {"structure_type": "FieldStation", "material_cost": 3,
                 "can_afford": False},
                {"structure_type": "CommRelay", "material_cost": 1,
                 "can_afford": True},
            ],
        }
        wires[0]["self_state"]["inventory"] = [
            {"slot_index": 0, "item_type": "BuildingMaterial", "quantity": 1,
             "quality": 1.0},
            {"slot_index": 1, "item_type": "GeothermalOre", "quantity": 5,
             "quality": 0.7},
            {"slot_index": 2, "item_type": "CryoCrystal", "quantity": 5,
             "quality": 0.8},
        ]
        wires[0]["available_actions"]["can_process"] = [{
            "station_id": 0, "position": {"x": 0.0, "y": 0.0},
            "open_slots": 1, "processable_inventory_slots": [1, 2],
        }]
        views = env._views(Transition(1, wires, False, None))
        first, second = views["scientist_0"], views["scientist_1"]
        assert len(_choices(first, "Build")) == 1
        assert not _choices(second, "Build")
        material_rows = [index for index in _choices(first, "Process")
                         if first["candidate_recipe_codes"][index] == 2]
        assert {int(first["candidate_slots"][index]) for index in material_rows} == {1, 2}
        assert all(first["candidate_process_open_slots"][index] == 1
                   for index in _choices(first, "Process"))
        assert not np.any(first["candidate_process_open_slots"][
            first["candidate_kinds"] != KIND_NAMES.index("Process")])
        assert not _choices(second, "Process")
        assert not np.any(second["candidate_process_open_slots"])
        row = _choices(first, "Build")[0]
        own_xy = wires[0]["self_state"]["position"]
        assert first["candidate_structure_types"][row] == 2
        assert first["candidate_features"][row, FEATURE_NAMES.index("item_type")] == 7
        assert first["candidate_features"][row, FEATURE_NAMES.index("quantity")] == 1
        assert env._commands["scientist_0"][row] == {
            "Build": {"structure_type": "CommRelay", "position": own_xy}}

        wires[1]["available_actions"]["can_build"] = {
            "has_materials": True, "material_quantity": 3,
            "buildable": [{"structure_type": "FieldStation", "material_cost": 3,
                           "can_afford": True}],
        }
        after = env._views(Transition(1, wires, False, None))
        for field in first:
            np.testing.assert_array_equal(first[field], after["scientist_0"][field])
        assert len(_choices(after["scientist_1"], "Build")) == 1
        assert after["scientist_1"]["candidate_structure_types"][
            _choices(after["scientist_1"], "Build")[0]] == 1

        wires[0]["available_actions"]["can_build"]["buildable"].append({
            "structure_type": "CommRelay", "material_cost": 1,
            "can_afford": True,
        })
        with pytest.raises(RuntimeError, match="duplicate offered build type"):
            env._views(Transition(1, wires, False, None))


def test_locked_structure_is_not_offered_as_a_catalog_action():
    _requires_sim()
    with ThawCatalogParallelEnv("level0_1x") as env:
        env.reset(seed=7)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        wires[0]["available_actions"]["can_build"] = {
            "has_materials": True,
            "material_quantity": 1,
            "buildable": [{
                "structure_type": "CommRelay",
                "material_cost": 1,
                "can_afford": True,
                "unlocked": False,
            }],
        }
        views = env._views(Transition(1, wires, False, None))
        assert not _choices(views["scientist_0"], "Build")


def test_registry_recipe_with_unknown_id_is_selectable_and_gym_valid():
    _requires_sim()
    with ThawCatalogParallelEnv("level0_1x") as env:
        env.reset(seed=7)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        wire = wires[0]
        wire["self_state"]["inventory"] = [{
            "slot_index": 1, "item_type": "CryoCrystal", "quantity": 5.0,
            "quality": 0.8,
        }]
        wire["available_actions"]["can_process"] = [{
            "station_id": 0, "position": {"x": 0.0, "y": 0.0},
            "open_slots": 1, "processable_inventory_slots": [1],
            "recipes": [
                {"input_slot": 1,
                 "recipe_id": "cryo_crystal_to_fuel_rod",
                 "output_item": "FuelRod", "yield_factor": 0.6},
                {"input_slot": 1,
                 "recipe_id": "cryo_crystal_to_heat_cell",
                 "output_item": "HeatCell", "yield_factor": 0.45},
            ],
        }]
        view = env._views(Transition(1, wires, False, None))["scientist_0"]
        assert env.observation_space("scientist_0").contains(view)
        rows = _choices(view, "Process")
        custom = next(row for row in rows
                      if view["candidate_recipe_codes"][row] == REGISTRY_RECIPE_CODE)
        built_in = next(row for row in rows
                        if view["candidate_recipe_codes"][row] == 3)
        assert view["candidate_slots"][custom] == 1
        item_type = FEATURE_NAMES.index("item_type")
        yield_factor = FEATURE_NAMES.index("yield_factor")
        assert view["candidate_features"][custom, item_type] == 4
        assert view["candidate_features"][custom, yield_factor] == pytest.approx(0.45)
        assert view["candidate_features"][built_in, item_type] == 2
        assert view["candidate_features"][built_in, yield_factor] == pytest.approx(0.6)
        assert env._commands["scientist_0"][custom] == {
            "Process": {"input_slot": 1, "station": 0,
                        "recipe_id": "cryo_crystal_to_heat_cell"},
        }


def test_single_scientist_builds_real_relay_from_numeric_row(tmp_path):
    _requires_sim()
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 30
    config["outpost"].update(zone_id=1, position=zone["position"])
    config["agents"]["spawn_zone"] = 1
    config["params"].update(gather_duration=2, process_duration=2,
                            build_duration_comm_relay=2)
    path = tmp_path / "catalog_build.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogSeatEnv(str(path)) as env:
        view, _ = env.reset(seed=42)
        assert not _choices(view, "Build")
        ore = next(index for index in _choices(view, "Gather")
                   if view["candidate_features"][index,
                       FEATURE_NAMES.index("item_type")] == 1)
        view, *_ = env.step(ore)
        for _ in range(5):
            if any(view["inventory_items"][:, 0] == 1):
                break
            view, *_ = env.step(1)
        else:
            raise AssertionError("ore gather did not complete")

        material = next(index for index in _choices(view, "Process")
                        if view["candidate_recipe_codes"][index] == 2
                        and view["candidate_slots"][index] == 0)
        assert env._commands[material] == {"Process": {
            "input_slot": 0, "station": 0, "building_material": True,
        }}
        view, *_ = env.step(material)
        for _ in range(5):
            if any(view["inventory_items"][:, 0] == 7):
                break
            view, *_ = env.step(1)
        else:
            raise AssertionError("building material conversion did not complete")
        relay = next(index for index in _choices(view, "Build")
                     if view["candidate_structure_types"][index] == 2)
        assert view["candidate_features"][relay,
               FEATURE_NAMES.index("quantity")] == 1
        assert env._commands[relay]["Build"]["position"] == {
            axis: float(view["self_features"][index])
            for axis, index in (("x", 0), ("y", 1))
        }
        view, *_ = env.step(relay)
        for _ in range(5):
            wire = env._binding._bridge.get_observation_at_tick(
                0, int(view["tick"][0]))
            if wire["last_action_outcome"]["result"] == "success" and (
                    wire["last_action_outcome"]["action_executed"]["action_type"] == "build"):
                assert any(row["structure_type"] == "CommRelay"
                           for row in wire["visible_structures"])
                break
            view, *_ = env.step(1)
        else:
            raise AssertionError("selected Build row did not construct a relay")


def test_live_two_slot_station_rows_follow_filtered_process_offers(tmp_path, monkeypatch):
    _requires_sim()
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 60
    config["resources"][0]["zone_id"] = 0
    config["resources"][0]["quality"] = 1.0
    config["resources"][3]["zone_id"] = 0
    config["params"].update(gather_duration=1, process_duration=8,
                            build_duration_field_station=2)
    episode = tmp_path / "catalog_station_slots.toml"
    episode.write_text(toml.dumps(config))
    source = Path("thaw-sim/content/registry_v1.toml").read_text()
    candidate = tmp_path / "two_slot_station.toml"
    candidate.write_text(source.replace("processing_slots = 1", "processing_slots = 2"))
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS",
                       f"--content-registry {shlex.quote(str(candidate))}")

    with ThawCatalogParallelEnv(str(episode)) as env:
        views, _ = env.reset(seed=7)
        state = env._binding._current

        def advance(commands=None):
            nonlocal state, views
            state = env._binding.step(commands)
            views = env._views(state)

        def gather(seat, resource_type):
            node = next(row["node_id"] for row in state.observations[seat]
                        ["available_actions"]["can_gather"]
                        if row["resource_type"] == resource_type)
            advance({seat: {"Gather": {"resource_node": node}}})
            for _ in range(3):
                slots = state.observations[seat]["self_state"]["inventory"]
                if any(slot["item_type"] == resource_type for slot in slots):
                    return next(slot["slot_index"] for slot in slots
                                if slot["item_type"] == resource_type)
                advance()
            raise AssertionError("raw gather did not finish")

        raw_slot = gather(0, "GeothermalOre")
        advance({0: {"Process": {"input_slot": raw_slot, "station": 0,
                                  "building_material": True}}})
        for _ in range(10):
            if any(slot["item_type"] == "BuildingMaterial" for slot in
                   state.observations[0]["self_state"]["inventory"]):
                break
            advance()
        else:
            raise AssertionError("BuildingMaterial conversion did not finish")
        advance({0: {"Build": {"structure_type": "FieldStation",
                               "position": {"x": 5.0, "y": 0.0}}}})
        for _ in range(4):
            station = next((row["structure_id"] for row in
                            state.observations[0]["visible_structures"]
                            if row["structure_type"] == "FieldStation"), None)
            if station is not None:
                break
            advance()
        assert station is not None

        gather(0, "GeothermalOre")
        assert not _choices(views["scientist_1"], "Process")
        gather(1, "CryoCrystal")

        def station_rows(seat):
            view = views[f"scientist_{seat}"]
            return [index for index in _choices(view, "Process")
                    if view["candidate_target_ids"][index] == station]

        first, second = station_rows(0), station_rows(1)
        assert first and second
        assert all(views["scientist_0"]["candidate_process_open_slots"][row] == 2
                   for row in first)
        assert all(views["scientist_1"]["candidate_process_open_slots"][row] == 2
                   for row in second)
        item_type = FEATURE_NAMES.index("item_type")
        assert all(views["scientist_0"]["candidate_features"][row, item_type] == 1
                   for row in first)
        assert all(views["scientist_1"]["candidate_features"][row, item_type] == 2
                   for row in second)

        selected = next(row for row in first
                        if views["scientist_0"]["candidate_recipe_codes"][row] == 0)
        views, *_ = env.step({"scientist_0": selected, "scientist_1": 1})
        assert env._binding._current.observations[0]["last_action_outcome"]["result"] == "started"
        assert all(views["scientist_1"]["candidate_process_open_slots"][row] == 1
                   for row in station_rows(1))
        selected = next(row for row in station_rows(1)
                        if views["scientist_1"]["candidate_recipe_codes"][row] == 0)
        views, *_ = env.step({"scientist_0": 1, "scientist_1": selected})
        assert env._binding._current.observations[1]["last_action_outcome"]["result"] == "started"
        assert not station_rows(0) and not station_rows(1)
