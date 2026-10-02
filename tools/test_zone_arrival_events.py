"""A team can reach a zone to trigger a world event and win the mission."""

from __future__ import annotations

from pathlib import Path

import pytest

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes/exploration_reveals_crystal_dev.toml"
WEATHER_EPISODE = ROOT / "episodes/weather_thaw_access_dev.toml"
ZONE_POSITIONS = {0: {"x": 0.0, "y": 0.0},
                  1: {"x": 70.0, "y": 0.0}}


def _slow_transit_episode(tmp_path: Path) -> Path:
    text = EPISODE.read_text().replace(
        "movement_speed = 100.0", "movement_speed = 1.0"
    )
    # This event is deliberately due while the scientist is traveling away
    # from zone 0. It must not mistake CurrentZone's origin value for presence.
    text += '''
\n[[disasters]]
id = 2
[disasters.trigger]
type = "all_of"
[[disasters.trigger.conditions]]
type = "at_tick"
tick = 3
[[disasters.trigger.conditions]]
type = "when_agent_in_zone"
zone_id = 0
[disasters.effect]
type = "resource_boom"
zones = [0]
resource_type = "geothermal_ore"
quantity = 10.0
quality = 0.8
'''
    episode = tmp_path / "exploration_transit_test.toml"
    episode.write_text(text)
    return episode


def _matching_inventory_slot(observation: dict, item: str) -> int | None:
    return next((slot["slot_index"] for slot in observation["self_state"]["inventory"]
                 if slot["item_type"] == item), None)


def _assert_crystal_mission_wins_from_its_unchanged_episode(episode: Path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=42)
        assert state.observations[0]["self_state"]["current_zone"] == 0
        assert not state.observations[0]["available_actions"]["can_gather"]

        # The crystal exists in place. Episode rules determine when frozen
        # ground makes it accessible.
        route = next(row for row in state.observations[0]["visible_routes"]
                     if row["route_id"] == 0)
        assert route["traversable"]
        state = env.step({0: {"Move": {"target": ZONE_POSITIONS[1]}}})
        for _ in range(20):
            if state.observations[0]["self_state"]["current_zone"] == 1:
                break
            assert not state.terminated
            state = env.step()
        assert state.observations[0]["self_state"]["current_zone"] == 1

        gather = None
        for _ in range(4):
            gather = next((row for row in
                           state.observations[0]["available_actions"]["can_gather"]
                           if row["resource_type"] == "CryoCrystal"), None)
            if gather is not None:
                break
            state = env.step()
        assert gather is not None, "episode conditions expose the crystal site"
        ridge = next(zone for zone in state.observations[0]["visible_zones"]
                     if zone["zone_id"] == 1)
        assert ridge["thaw_level"] >= 0.5
        crystal = next(resource for resource in
                       state.observations[0]["visible_resources"]
                       if resource["resource_type"] == "CryoCrystal")
        assert crystal["accessible"]
        state = env.step({0: {"Gather": {"resource_node": gather["node_id"]}}})
        for _ in range(8):
            raw_slot = _matching_inventory_slot(
                state.observations[0], "CryoCrystal")
            if raw_slot is not None:
                break
            state = env.step()
        assert raw_slot is not None

        state = env.step({0: {"Move": {"target": ZONE_POSITIONS[0]}}})
        for _ in range(20):
            if state.observations[0]["self_state"]["current_zone"] == 0:
                break
            assert not state.terminated
            state = env.step()
        assert state.observations[0]["self_state"]["current_zone"] == 0

        process = next(
            target for target in state.observations[0]["available_actions"]["can_process"]
            if raw_slot in target["processable_inventory_slots"]
        )
        recipe = next(row for row in process["recipes"]
                      if row["input_slot"] == raw_slot
                      and row["output_item"] == "FuelRod")
        state = env.step({0: {"Process": {
            "input_slot": raw_slot,
            "station": process["station_id"],
            "recipe_id": recipe["recipe_id"],
        }}})
        for _ in range(8):
            fuel_slot = _matching_inventory_slot(state.observations[0], "FuelRod")
            if fuel_slot is not None:
                break
            state = env.step()
        assert fuel_slot is not None

        deposit = next(
            target for target in state.observations[0]["available_actions"]["can_deposit"]
            if "FuelRod" in target["accepts"]
            and fuel_slot in target["depositable_inventory_slots"]
        )
        state = env.step({0: {"Deposit": {
            "target": deposit["target_id"], "slot": fuel_slot,
        }}})
        for _ in range(300):
            if state.terminated:
                break
            state = env.step()
        assert state.terminated
        assert state.result["outcome"] == "win"
        assert all(row["met"] for row in state.result["scenario_results"])


def test_shipped_arrival_mission_wins_from_its_unchanged_episode():
    _assert_crystal_mission_wins_from_its_unchanged_episode(EPISODE)


def test_weather_thaw_mission_wins_from_its_unchanged_episode():
    _assert_crystal_mission_wins_from_its_unchanged_episode(WEATHER_EPISODE)


def test_zone_trigger_uses_physical_presence_and_team_wins_from_episode_start(
    tmp_path,
):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

    with ThawMultiSeat() as env:
        state = env.reset(str(_slow_transit_episode(tmp_path)), seed=42)
        assert state.observations[0]["self_state"]["current_zone"] == 0
        routes = {route["route_id"]: route
                  for route in state.observations[0]["visible_routes"]}
        assert routes[0]["traversable"]
        assert not state.observations[0]["available_actions"]["can_gather"]

        def move_to(zone_id: int, route_id: int):
            nonlocal state
            observation = state.observations[0]
            current = observation["self_state"]["current_zone"]
            route = next(row for row in observation["visible_routes"]
                         if row["route_id"] == route_id)
            assert route["traversable"], f"route {route_id} is closed"
            assert {current, zone_id} == {route["zone_a"], route["zone_b"]}
            state = env.step({0: {"Move": {"target": ZONE_POSITIONS[zone_id]}}})
            for _ in range(100):
                if state.observations[0]["self_state"]["current_zone"] == zone_id:
                    return
                state = env.step()
            raise AssertionError(f"scientist did not reach zone {zone_id}")

        # This offered, traversable route reaches the relay ridge. Arrival
        # fires the event that thaws the mission's only crystal node.
        state = env.step({0: {"Move": {"target": ZONE_POSITIONS[1]}}})
        assert state.observations[0]["self_state"]["location"]["kind"] == "on_route"
        state = env.step()  # the origin-zone event is due during transit
        observation = state.observations[0]
        assert observation["self_state"]["location"]["kind"] == "on_route"
        assert not any(resource["resource_type"] == "GeothermalOre"
                       for resource in observation["visible_resources"])

        move_to(1, 0)
        state = env.step()  # publish the world view after the event effect
        assert not any(resource["resource_type"] == "GeothermalOre"
                       for resource in state.observations[0]["visible_resources"])
        gather = next((row for row in
                       state.observations[0]["available_actions"]["can_gather"]
                       if row["resource_type"] == "CryoCrystal"), None)
        assert gather is not None
        ridge = next(zone for zone in state.observations[0]["visible_zones"]
                     if zone["zone_id"] == 1)
        assert ridge["thaw_level"] >= 0.5
        crystal = next(resource for resource in
                       state.observations[0]["visible_resources"]
                       if resource["resource_type"] == "CryoCrystal")
        assert crystal["accessible"]

        # The thaw and newly accessible crystal survive snapshot and restore.
        saved = env.save_snapshot()
        following = env.step()
        assert env.restore_snapshot(saved) == state
        assert env.step() == following
        state = following

        state = env.step({0: {"Gather": {"resource_node": gather["node_id"]}}})
        for _ in range(6):
            if _matching_inventory_slot(state.observations[0], "CryoCrystal") is not None:
                break
            state = env.step()
        raw_slot = _matching_inventory_slot(state.observations[0], "CryoCrystal")
        assert raw_slot is not None

        move_to(0, 0)
        process = state.observations[0]["available_actions"]["can_process"][0]
        assert raw_slot in process["processable_inventory_slots"]
        assert any(recipe["input_slot"] == raw_slot
                   and recipe["output_item"] == "FuelRod"
                   for recipe in process["recipes"])
        state = env.step({0: {"Process": {"input_slot": raw_slot,
                                          "station": process["station_id"]}}})
        for _ in range(6):
            fuel_slot = _matching_inventory_slot(state.observations[0], "FuelRod")
            if fuel_slot is not None:
                break
            state = env.step()
        fuel_slot = _matching_inventory_slot(state.observations[0], "FuelRod")
        assert fuel_slot is not None

        deposit = next(row for row in state.observations[0]["available_actions"]["can_deposit"]
                       if "FuelRod" in row["accepts"]
                       and fuel_slot in row["depositable_inventory_slots"])
        state = env.step({0: {"Deposit": {"target": deposit["target_id"],
                                          "slot": fuel_slot}}})
        for _ in range(300):
            if state.terminated:
                break
            state = env.step()
        assert state.terminated
        assert state.result["outcome"] == "win"
