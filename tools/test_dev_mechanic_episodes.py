"""Scripted playthroughs of the opt-in mechanic dev episodes.

Each test plays one short episode from `episodes/` with fixed commands and
asserts the effect a scientist can observe: cargo changes hands, a route
report reaches a teammate, a claimed task shows on the board, subsystem
health decays and is restored, a payload arrives garbled, a message does not
cross the range limit, and a grazer retreats from a pair.
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat


ROOT = Path(__file__).resolve().parents[1]
STATION = {"x": 0.0, "y": 0.0}
BASIN = {"x": 70.0, "y": 0.0}


@pytest.fixture(autouse=True)
def _available_sim() -> None:
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")


def _start(env: ThawMultiSeat, name: str, seed: int):
    return env.reset(str(ROOT / "episodes" / name), seed=seed)


def _carried(observation: dict) -> dict[str, int]:
    return {
        row["item_type"]: row["quantity"]
        for row in observation["self_state"]["inventory"]
        if row["item_type"]
    }


def _run_until(env: ThawMultiSeat, state, done, limit: int = 30):
    """Advance without new commands until done(observations) holds."""
    for _ in range(limit):
        if done(state.observations):
            return state
        state = env.step()
    raise AssertionError("condition not reached within the step limit")


def _note(text: str, target) -> dict:
    return {"SendMessage": {
        "message": {"sender": 0, "tick": 0, "payload": {"Note": {"text": text}}},
        "target": target,
    }}


def _in_zone(observation: dict, zone_id: int) -> bool:
    location = observation["self_state"]["location"]
    return location.get("kind") == "in_zone" and location.get("zone_id") == zone_id


def test_raw_handoff_moves_cargo_and_wins_the_delivery():
    with ThawMultiSeat() as env:
        state = _start(env, "direct_raw_handoff_dev.toml", 51)
        first = state.observations
        # The gatherer is fast at gathering and the processor at processing.
        assert first[0]["own_gather_duration_ticks"] < first[1]["own_gather_duration_ticks"]
        assert first[1]["own_process_duration_ticks"] < first[0]["own_process_duration_ticks"]
        node = first[0]["available_actions"]["can_gather"][0]["node_id"]
        state = env.step({0: {"Gather": {"resource_node": node}}})
        state = _run_until(
            env, state, lambda obs: obs[0]["available_actions"].get("can_give_raw"))
        offer = state.observations[0]["available_actions"]["can_give_raw"][0]
        before = _carried(state.observations[0])
        assert offer["agent_id"] == 1 and before.get("GeothermalOre", 0) > 0
        assert _carried(state.observations[1]) == {}

        state = env.step({0: {"GiveRaw": {
            "target": 1, "slot": offer["raw_inventory_slots"][0]}}})
        outcome = state.observations[0]["last_action_outcome"]
        assert outcome["action_executed"]["action_type"] == "give_raw"
        assert outcome["result"] == "success"
        assert _carried(state.observations[0]) == {}
        assert _carried(state.observations[1]) == before

        station = state.observations[1]["available_actions"]["can_process"][0]
        state = env.step({1: {"Process": {
            "input_slot": station["processable_inventory_slots"][0],
            "station": station["station_id"]}}})
        state = _run_until(
            env, state, lambda obs: obs[1]["available_actions"]["can_deposit"])
        target = state.observations[1]["available_actions"]["can_deposit"][0]
        state = env.step({1: {"Deposit": {
            "target": target["target_id"],
            "slot": target["depositable_inventory_slots"][0]}}})
        progress = state.observations[0]["scenario_item_progress"][0]
        assert progress["delivered"] >= progress["required"]
        while not state.terminated:
            state = env.step()
        assert state.result["outcome"] == "win"


def test_published_route_reaches_a_teammate_that_cannot_see_it():
    ridge_route = 1
    with ThawMultiSeat() as env:
        state = _start(env, "shared_route_report_dev.toml", 52)
        for observation in state.observations.values():
            assert ridge_route not in {
                route["route_id"] for route in observation["visible_routes"]}
            assert observation.get("shared_routes", []) == []
            assert ridge_route not in observation["available_actions"].get(
                "can_publish_route", [])

        # An unseen route cannot be published.
        state = env.step({0: {"PublishRoute": {"route_id": ridge_route}}})
        refused = state.observations[0]["last_action_outcome"]
        assert refused["result"] == "invalid"
        assert "not in this scientist's visible routes" in refused["detail"]

        state = env.step({0: {"Move": {"target": BASIN}}})
        state = _run_until(env, state, lambda obs: _in_zone(obs[0], 1))
        scout = state.observations[0]
        assert ridge_route in scout["available_actions"]["can_publish_route"]
        seen = next(route for route in scout["visible_routes"]
                    if route["route_id"] == ridge_route)
        assert seen["traversable"] is False

        state = env.step({0: {"PublishRoute": {"route_id": ridge_route}}})
        published_tick = state.observations[0]["tick"]
        teammate = state.observations[1]
        assert _in_zone(teammate, 0)
        assert ridge_route not in {
            route["route_id"] for route in teammate["visible_routes"]}
        report = teammate["shared_routes"][0]
        assert report["owner"] == 0
        assert report["route"]["route_id"] == ridge_route
        assert report["route"]["traversable"] is False
        assert report["updated_tick"] == published_tick

        # The report expires after the configured lifetime.
        lifetime = report["ticks_remaining"]
        assert 0 < lifetime <= 12
        state = _run_until(env, state, lambda obs: obs[1].get("shared_routes", []) == [], limit=14)
        assert state.observations[1]["tick"] <= published_tick + 12


def test_a_claimed_task_shows_on_the_board_for_both_scientists():
    with ThawMultiSeat() as env:
        state = _start(env, "team_task_board_dev.toml", 53)
        assert state.observations[0]["available_actions"]["can_set_team_marker"][
            "ttl_ticks"] == 15
        state = env.step({0: {"SetTeamMarker": {"text": "ore run to the basin"}}})
        note = state.observations[1]["team_markers"][0]
        assert (note["owner"], note["zone_id"], note["text"]) == (
            0, 0, "ore run to the basin")
        assert "claimed_by" not in note

        claim = {"ClaimTeamTask": {
            "owner": 0, "updated_tick": note["updated_tick"], "text": note["text"]}}
        state = env.step({1: claim})
        for observation in state.observations.values():
            assert observation["team_markers"][0]["claimed_by"] == 1

        # A second claim is refused while the first stands.
        state = env.step({0: claim})
        refused = state.observations[0]["last_action_outcome"]
        assert refused["result"] == "invalid"
        assert refused["detail"] == "team task is already claimed"

        state = env.step({1: {"ReleaseTeamTask": {
            "owner": 0, "updated_tick": note["updated_tick"]}}})
        for observation in state.observations.values():
            assert "claimed_by" not in observation["team_markers"][0]

        state = _run_until(env, state, lambda obs: obs[0].get("team_markers", []) == [], limit=16)
        assert state.observations[0]["tick"] <= note["updated_tick"] + 15


def test_maintenance_restores_decayed_power_health():
    def power(observation: dict) -> dict:
        return observation["base_status"]["power"]

    with ThawMultiSeat() as env:
        state = _start(env, "outpost_maintenance_dev.toml", 54)
        first = state.observations[0]
        assert power(first)["operational"] is False
        assert first["available_actions"].get("can_maintain", []) == []

        node = first["available_actions"]["can_gather"][0]["node_id"]
        state = env.step({0: {"Gather": {"resource_node": node}}})
        state = _run_until(env, state, lambda obs: _carried(obs[0]).get("GeothermalOre"))
        state = env.step({0: {"Process": {
            "input_slot": 0, "station": 0, "building_material": True}}})
        state = _run_until(
            env, state, lambda obs: "Power" in obs[0]["available_actions"].get(
                "can_maintain", []))
        decayed = power(state.observations[0])["health"]
        assert decayed < power(first)["health"] <= 100.0
        material = _carried(state.observations[0])["BuildingMaterial"]

        state = env.step({0: {"Maintenance": {"subsystem": "Power"}}})
        state = _run_until(
            env, state,
            lambda obs: obs[0]["last_action_outcome"]["action_executed"]["action_type"]
            == "maintenance" and obs[0]["last_action_outcome"]["result"] == "success")
        outcome = state.observations[0]["last_action_outcome"]
        assert "health restored by 25" in outcome["detail"]
        assert power(state.observations[0])["health"] > decayed
        assert _carried(state.observations[0]).get("BuildingMaterial", 0) == material - 1
        # Maintenance does not refill the buffer.
        assert power(state.observations[0])["buffer"] == 0.0


def test_a_garbled_payload_differs_from_what_was_sent():
    sent = {"Note": {"text": "ore at the basin"}}
    with ThawMultiSeat() as env:
        state = _start(env, "garbled_radio_dev.toml", 55)
        state = env.step({0: _note(sent["Note"]["text"], {"Agent": 1})})
        receipt = state.observations[0]["message_receipts"][0]
        assert receipt["status"] == "corrupted"
        assert receipt["kind"] == "Note" and receipt["cost"] == 1
        assert receipt["delivered_to"] == [1]
        received = state.observations[1]["messages"]
        assert len(received) == 1 and received[0]["sender"] == 0
        assert received[0]["payload"] == "Garbled"
        assert received[0]["payload"] != sent
        assert "ore at the basin" not in str(received[0])


def test_a_message_beyond_the_range_limit_is_not_delivered():
    with ThawMultiSeat() as env:
        state = _start(env, "radio_range_limit_dev.toml", 56)
        assert state.observations[0]["available_actions"]["can_send_message"][
            "agents_in_comm_range"] == [1]
        state = env.step({0: _note("together", {"Agent": 1})})
        assert state.observations[0]["message_receipts"][0]["status"] == "delivered"
        assert [m["payload"] for m in state.observations[1]["messages"]] == [
            {"Note": {"text": "together"}}]

        state = env.step({1: {"Move": {"target": BASIN}}})
        state = _run_until(env, state, lambda obs: _in_zone(obs[1], 1))
        assert state.observations[0]["available_actions"]["can_send_message"][
            "agents_in_comm_range"] == []
        state = env.step({0: _note("apart", {"Agent": 1})})
        receipt = state.observations[0]["message_receipts"][0]
        assert receipt["status"] == "out_of_range"
        assert receipt["delivered_to"] == []
        assert state.observations[1].get("messages", []) == []
        # A broadcast reaches nobody either.
        state = env.step({0: _note("anyone", "Broadcast")})
        receipt = state.observations[0]["message_receipts"][0]
        assert (receipt["status"], receipt["delivered_to"]) == ("delivered", [])
        assert state.observations[1].get("messages", []) == []


def test_a_grazer_retreats_from_a_pair_and_closes_on_a_lone_scientist():
    def grazer(observation: dict) -> dict:
        return next(row for row in observation["visible_fauna"]
                    if row["fauna_type"] == "grazer")

    def gap(observation: dict) -> float:
        position = grazer(observation)["position"]
        return math.hypot(position["x"] - BASIN["x"], position["y"] - BASIN["y"])

    with ThawMultiSeat() as env:
        state = _start(env, "grazer_group_retreat_dev.toml", 57)
        state = _run_until(env, state, lambda obs: obs[0].get("visible_fauna"))
        assert all(_in_zone(observation, 1) for observation in state.observations.values())
        start = gap(state.observations[0])
        for _ in range(8):
            state = env.step()
            assert grazer(state.observations[0])["behavior_state"] == "retreating"
        retreated = gap(state.observations[0])
        assert retreated > start + 1.0
        assert not any(event.get("event_type") == "fauna_struck"
                       for event in state.observations[0].get("events", []))

        # One scientist leaves; the grazer turns on the one that stayed.
        state = env.step({1: {"Move": {"target": STATION}}})
        for _ in range(10):
            state = env.step()
        lone = grazer(state.observations[0])
        assert lone["behavior_state"] != "retreating"
        assert lone["apparent_target"] == 0
        assert gap(state.observations[0]) < retreated - 1.0
