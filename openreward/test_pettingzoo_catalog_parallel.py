"""Live checks for separate filtered team action catalogs."""

from __future__ import annotations

from copy import deepcopy

import numpy as np
import pytest
import toml
from pettingzoo.test import parallel_api_test

from openreward import sim_manager
from openreward.catalog_actions import CANDIDATE_CAPACITY
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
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


def _continue_first(env, views, kind):
    for _ in range(8):
        if _choices(views["scientist_0"], kind):
            return views
        views, *_ = env.step({"scientist_0": 1, "scientist_1": 0})
    raise AssertionError(f"scientist_0 work offer {kind} did not appear")


@requires_sim
def test_live_numeric_direct_raw_handoff_is_seat_filtered(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 30
    config["agents"]["spawn_zone"] = 1
    config["params"]["gather_duration"] = 2
    config["params"]["direct_raw_handoff"] = True
    path = tmp_path / "direct_raw_handoff.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogParallelEnv(str(path)) as env:
        views, _ = env.reset(seed=4)
        gather = next(row for row in _choices(views["scientist_0"], 3)
                      if views["scientist_0"]["candidate_features"][row, 3] == 1)
        views, *_ = env.step({"scientist_0": gather, "scientist_1": 0})
        for _ in range(5):
            offers = _choices(views["scientist_0"], 17)
            if offers:
                break
            views, *_ = env.step({"scientist_0": 1, "scientist_1": 0})
        assert len(offers) == 1
        assert not _choices(views["scientist_1"], 17)
        give = offers[0]
        assert views["scientist_0"]["candidate_target_ids"][give] == 1
        assert views["scientist_0"]["candidate_slots"][give] == 0
        assert views["scientist_0"]["candidate_features"][give, 3] == 1
        assert env._commands["scientist_0"][give] == {
            "GiveRaw": {"target": 1, "slot": 0},
        }
        views, *_ = env.step({"scientist_0": give, "scientist_1": 0})
        assert not views["scientist_0"]["inventory_items"].any()
        assert views["scientist_1"]["inventory_items"][0, 0] == 1
        assert views["scientist_1"]["inventory_items"][0, 1] > 0


@requires_sim
def test_catalog_parallel_passes_official_checker():
    parallel_api_test(ThawCatalogParallelEnv("level0_12x"), num_cycles=4)


@requires_sim
def test_live_fog_masks_and_offers_are_seat_filtered(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 20
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "catalog_parallel_fog.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogParallelEnv(str(path)) as env:
        views, infos = env.reset(seed=7)
        first, second = views["scientist_0"], views["scientist_1"]
        assert infos == {agent: {"tick": 1} for agent in env.possible_agents}
        assert all(env.observation_space(agent).contains(view)
                   for agent, view in views.items())
        assert not first["visible_resource_mask"].any()
        assert not second["visible_resource_mask"].any()
        move = next(index for index in _choices(first, 2)
                    if first["candidate_target_ids"][index] == 2)
        views, rewards, ends, timeouts, infos = env.step({
            "scientist_0": move, "scientist_1": 0,
        })
        first, second = views["scientist_0"], views["scientist_1"]
        assert first["visible_resource_mask"].any()
        assert _choices(first, 3)
        assert not second["visible_resource_mask"].any()
        assert not _choices(second, 3)
        assert first["zone_ids"].tolist() == second["zone_ids"].tolist()
        assert first["zone_links"].tolist() == second["zone_links"].tolist()
        assert set(rewards.values()) == {0.0}
        assert not any(ends.values()) and not any(timeouts.values())
        assert {info["tick"] for info in infos.values()} == {2}
        assert all("wire_json" not in view and "global_state" not in view
                   for view in views.values())

        views, _, _, _, infos = env.step({
            "scientist_0": 1, "scientist_1": 18,
        })
        assert "masked_action" not in infos["scientist_0"]
        assert infos["scientist_1"]["masked_action"] == 18
        assert {int(view["tick"][0]) for view in views.values()} == {3}


@requires_sim
def test_complete_action_batch_and_shared_terminal_flags(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 3
    path = tmp_path / "catalog_parallel_terminal.toml"
    path.write_text(toml.dumps(config))
    with ThawCatalogParallelEnv(str(path)) as env:
        with pytest.raises(TypeError, match="options must be a dictionary"):
            env.reset(options="unsupported")
        with pytest.raises(ValueError, match="clock options are unsupported"):
            env.reset(options={"clock_mode": "realtime"})
        views, _ = env.reset(seed=9)
        with pytest.raises(ValueError, match="exactly the live scientists"):
            env.step({"scientist_0": 0})
        with pytest.raises(ValueError, match="scientist_1"):
            env.step({"scientist_0": 0, "scientist_1": 96})
        assert {int(view["tick"][0]) for view in views.values()} == {1}
        views, rewards, ends, timeouts, infos = env.step({
            "scientist_0": 1, "scientist_1": 0,
        })
        assert not any(ends.values()) and not any(timeouts.values())
        assert set(rewards.values()) == {0.0}
        views, rewards, ends, timeouts, infos = env.step({
            "scientist_0": 1, "scientist_1": 0,
        })
        assert all(ends.values()) or all(timeouts.values())
        assert rewards["scientist_0"] == rewards["scientist_1"]
        assert infos["scientist_0"]["team_result"] == infos["scientist_1"]["team_result"]
        assert all(not view["candidate_mask"].any() for view in views.values())
        assert env.agents == []
        assert env.step({}) == ({}, {}, {}, {}, {})


@requires_sim
def test_snapshot_restores_parallel_catalogs_and_live_agents(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 4
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "parallel_catalog_branching.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogParallelEnv(str(path)) as env:
        original, _ = env.reset(seed=7)
        saved = env.save_snapshot()
        first = original["scientist_0"]
        move = next(index for index in _choices(first, 2)
                    if first["candidate_target_ids"][index] == 2)
        null_actions = {agent: 0 for agent in env.agents}
        null_turn = env.step(null_actions)
        env.restore_snapshot(saved)
        moved, *_ = env.step({"scientist_0": move, "scientist_1": 0})
        assert moved["scientist_0"]["visible_resource_mask"].any()
        assert not moved["scientist_1"]["visible_resource_mask"].any()

        restored, infos = env.restore_snapshot(saved)
        assert env.agents == env.possible_agents
        assert infos == {agent: {"tick": saved.tick} for agent in env.agents}
        for agent in env.agents:
            for key in original[agent]:
                np.testing.assert_array_equal(restored[agent][key], original[agent][key])
        replay = env.step(null_actions)
        for agent in env.possible_agents:
            for key in null_turn[0][agent]:
                np.testing.assert_array_equal(
                    replay[0][agent][key], null_turn[0][agent][key],
                )
        assert replay[1:] == null_turn[1:]
        while env.agents:
            env.step(null_actions)
        assert env.step({}) == ({}, {}, {}, {}, {})
        restored, _ = env.restore_snapshot(saved)
        assert env.agents == env.possible_agents
        assert restored["scientist_0"]["candidate_mask"][move]
        assert env.step(null_actions)[4]["scientist_0"]["tick"] == saved.tick + 1


@requires_sim
def test_cache_and_maintenance_choices_do_not_cross_seats():
    with ThawCatalogParallelEnv("fog_r60_1x") as env:
        env.reset(seed=7)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        baseline = env._views(Transition(1, wires, False, None))
        wires[1]["available_actions"]["can_maintain"] = ["Power"]
        wires[1]["base_status"]["power"]["health"] = 50.0
        wires[1]["raw_cache"] = {"slots": [{
            "slot_index": 1, "item_type": "GeothermalOre",
            "quantity": 2.0, "quality": 0.9,
        }]}
        wires[1]["available_actions"]["can_take_raw"] = [1]
        wires[1]["self_state"]["inventory"] = [{
            "slot_index": 0, "item_type": "HeatCell",
            "quantity": 9, "quality": 1.0,
        }]
        changed = env._views(Transition(1, wires, False, None))
        for key in baseline["scientist_0"]:
            np.testing.assert_array_equal(
                baseline["scientist_0"][key], changed["scientist_0"][key],
            )
        assert len(_choices(changed["scientist_1"], 7)) == 1
        assert len(_choices(changed["scientist_1"], 8)) == 1
        assert not _choices(changed["scientist_0"], 7)
        assert not _choices(changed["scientist_0"], 8)
        assert changed["scientist_1"]["inventory_items"][0].tolist() == [4.0, 9.0]
        assert not changed["scientist_0"]["inventory_items"].any()
        take = _choices(changed["scientist_1"], 7)[0]
        assert env._commands["scientist_1"][take] == {"TakeRaw": {"cache_slot": 1}}

        wires[0]["self_state"]["inventory"] = [{
            "slot_index": 0, "item_type": "GeothermalOre",
            "quantity": 2.0, "quality": 0.9,
        }]
        wires[0]["available_actions"]["can_store_raw"] = [0]
        changed = env._views(Transition(1, wires, False, None))
        assert changed["scientist_0"]["inventory_items"][0].tolist() == [1.0, 2.0]
        assert changed["scientist_1"]["inventory_items"][0].tolist() == [4.0, 9.0]
        assert len(_choices(changed["scientist_0"], 6)) == 1
        assert not _choices(changed["scientist_1"], 6)
        store = _choices(changed["scientist_0"], 6)[0]
        assert env._commands["scientist_0"][store] == {"StoreRaw": {"slot": 0}}


@requires_sim
def test_live_cache_unit_limit_masks_store_until_teammate_takes(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 15
    config["agents"]["spawn_zone"] = 1
    config["outpost"].update(zone_id=1, position=zone["position"],
                             raw_cache_slots=2, raw_cache_unit_capacity=3)
    config["params"]["gather_duration"] = 2
    path = tmp_path / "catalog_cache_units.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogParallelEnv(str(path)) as env:
        views, _ = env.reset(seed=7)
        first, second = views["scientist_0"], views["scientist_1"]
        assert not _choices(second, 6)
        ore = next(index for index in _choices(first, 3)
                   if first["candidate_features"][index, 3] == 1)
        views, *_ = env.step({"scientist_0": ore, "scientist_1": 0})
        views = _continue_first(env, views, 6)
        store = _choices(views["scientist_0"], 6)[0]
        views, *_ = env.step({"scientist_0": store, "scientist_1": 0})
        first, second = views["scientist_0"], views["scientist_1"]
        assert first["inventory_items"][0].tolist() == [1.0, 2.0]
        assert not second["inventory_items"].any()
        assert not _choices(first, 6) and not _choices(second, 6)
        take = _choices(second, 7)[0]
        assert second["candidate_features"][take, 4] == 3

        views, *_ = env.step({"scientist_0": 1, "scientist_1": take})
        first, second = views["scientist_0"], views["scientist_1"]
        assert second["inventory_items"][0].tolist() == [1.0, 3.0]
        assert _choices(first, 6)
        views, *_ = env.step({"scientist_0": _choices(first, 6)[0],
                              "scientist_1": 0})
        assert not views["scientist_0"]["inventory_items"].any()
        assert not _choices(views["scientist_0"], 6)


@requires_sim
def test_live_distinct_recipe_and_deposit_choices(tmp_path):
    config = toml.load("episodes/demand/validation_extraction_demand.toml")
    config["max_ticks"] = 80
    config["extraction"]["extraction_tick"] = 70
    config["agents"]["count"] = 2
    config["params"].update(
        gather_duration=2, process_duration=2, deposit_duration=2,
        geothermal_fuel_recipe=True,
    )
    path = tmp_path / "catalog_parallel_extraction.toml"
    path.write_text(toml.dumps(config))

    with ThawCatalogParallelEnv(str(path)) as env:
        views, _ = env.reset(seed=42)
        first = views["scientist_0"]
        gather = next(index for index in _choices(first, 3)
                      if first["candidate_features"][index, 3] == 1.0)
        views, *_ = env.step({"scientist_0": gather, "scientist_1": 0})
        views = _continue_first(env, views, 4)
        first, second = views["scientist_0"], views["scientist_1"]
        process = _choices(first, 4)
        default = next(index for index in process
                       if first["candidate_recipe_codes"][index] == 0)
        fuel = next(index for index in process
                    if first["candidate_recipe_codes"][index] == 1)
        assert default != fuel
        assert first["candidate_slots"][default] == first["candidate_slots"][fuel]
        assert not _choices(second, 4)
        views, *_ = env.step({"scientist_0": fuel, "scientist_1": 0})
        views = _continue_first(env, views, 5)
        first, second = views["scientist_0"], views["scientist_1"]
        deposit = _choices(first, 5)
        assert {int(first["candidate_target_ids"][index]) for index in deposit} == {0, 1}
        assert not _choices(second, 5)
        depot = next(index for index in deposit
                     if first["candidate_target_ids"][index] == 1)
        views, *_ = env.step({"scientist_0": depot, "scientist_1": 0})
        for _ in range(8):
            wire = env._binding._bridge.get_observation_at_tick(
                0, int(views["scientist_0"]["tick"][0]),
            )
            if wire["base_status"]["extraction_depot"]["fuel_rods"]["stored"] > 0:
                break
            views, *_ = env.step({"scientist_0": 1, "scientist_1": 0})
        assert wire["base_status"]["extraction_depot"]["fuel_rods"]["stored"] > 0
