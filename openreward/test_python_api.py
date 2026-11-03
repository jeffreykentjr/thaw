"""Free local tests for the versioned synchronous multi-seat binding."""

from __future__ import annotations

from dataclasses import fields
from collections import deque
import json
from pathlib import Path
import shlex
import threading
import time

import pytest
import toml

from openreward import sim_manager
from openreward import zmq_bridge
from openreward.granted_session import GrantedMultiScientistSession
from openreward.python_api import API_VERSION, TeamSnapshot, ThawMultiSeat


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


@pytest.mark.local_validation
@requires_sim
def test_few_line_episode_reaches_authoritative_terminal():
    with ThawMultiSeat() as env:
        state = env.reset("level0_12x", seed=9)
        assert env.api_version == API_VERSION == 1
        assert env.agent_ids == (0, 1)
        assert state.tick == 1
        layout = env.episode_layout
        assert layout["zones"] and layout["routes"]
        layout["zones"].clear()
        assert env.episode_layout["zones"]
        info = env.episode_info
        assert info["zones"] == env.episode_layout["zones"]
        info["zones"].clear()
        assert env.episode_info["zones"]
        while not state.terminated:
            state = env.step({seat: "Noop" for seat in env.agent_ids})
        assert state.result["outcome"] in {"win", "loss"}
        assert state.tick == state.result["survival_ticks"]
        assert set(state.observations) == {0, 1}
        assert {obs["tick"] for obs in state.observations.values()} == {state.tick}
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.step()
    assert env.agent_ids == ()
    assert env.episode_layout is None
    assert env.episode_info is None


@requires_sim
def test_commands_land_together_and_observations_align():
    with ThawMultiSeat() as env:
        state = env.reset("level0_1x", seed=7)
        assert state.tick == 1
        clock = env.clock_parameters
        assert clock == {
            "schema_version": 1, "mode": "manual_lockstep",
            "tick_rate_hz": 60.0, "step_ticks": 1,
            "action_order": "seat_id_ascending_before_advance",
            "observation_rule": "all_seats_exact_tick",
        }
        clock["step_ticks"] = 9
        assert env.clock_parameters["step_ticks"] == 1
        initial = state.observations
        assert {obs["tick"] for obs in state.observations.values()} == {1}
        with pytest.raises(ValueError, match="unknown seat ID"):
            env.step({0: "Noop", 2: "Noop"})
        assert env._bridge.actions_sent == 0
        move = {"Move": {"target": {"x": -120.0, "y": 60.0}}}
        state = env.step({1: "Noop", 0: move})
        assert state.tick == 2
        assert {obs["tick"] for obs in state.observations.values()} == {2}
        assert {obs["last_action_outcome"]["outcome_tick"]
                for obs in state.observations.values()} == {2}
        assert state.observations[0]["last_action_outcome"]["action_submitted"]["action_type"] == "move"
        assert state.observations[1]["last_action_outcome"]["action_submitted"]["action_type"] == "noop"
        assert env._bridge.actions_sent == 2
        state.observations[0]["self_state"]["energy"] = -999
        assert env._bridge.get_observation_at_tick(0, 2)["self_state"]["energy"] >= 0
        assert env.save_snapshot().observations[0]["self_state"]["energy"] >= 0
        again = env.reset("level0_1x", seed=7)
        assert again.tick == 1
        assert {obs["tick"] for obs in again.observations.values()} == {1}
        assert again.observations == initial
        env.reset("level0_1x", seed=7, tick_rate=30)
        assert env.clock_parameters["tick_rate_hz"] == 30.0
    assert env.clock_parameters is None


@requires_sim
def test_manual_lockstep_twin_schedule_has_matching_exact_tick_views():
    move = {"Move": {"target": {"x": -120.0, "y": 60.0}}}
    schedule = ({1: "Noop", 0: move}, {0: "Noop", 1: "Noop"},
                {0: "Noop", 1: "Noop"})

    def run():
        with ThawMultiSeat() as env:
            turns = [env.reset("level0_1x", seed=7)]
            assert env.clock_parameters["mode"] == "manual_lockstep"
            for commands in schedule:
                turn = env.step(commands)
                assert turn.tick == len(turns) + 1
                assert set(turn.observations) == set(env.agent_ids)
                assert all(obs["tick"] == turn.tick
                           for obs in turn.observations.values())
                turns.append(turn)
            return turns

    assert run() == run()


@requires_sim
def test_fogged_observations_do_not_expose_hidden_truth():
    with ThawMultiSeat() as env:
        state = env.reset("fog_r60_1x", seed=7)
        assert len(env._sim.parsed_resources) > 0
        assert set(state.observations) == {0, 1}
        assert {field.name for field in fields(state)} == {
            "tick", "observations", "terminated", "result",
        }
        for obs in state.observations.values():
            assert obs["tick"] == state.tick
            assert obs["visible_resources"] == []
            assert "global_state" not in obs
            assert "nodes" not in obs
        state = env.step()
        assert state.tick == 2
        assert all(obs["visible_resources"] == [] for obs in state.observations.values())


@requires_sim
def test_granted_controllers_share_one_tick_without_cross_scientist_access():
    grants = {"commander": (0,), "scout": (1,)}

    def run():
        with GrantedMultiScientistSession(grants) as session:
            frames = session.reset("fog_r60_1x", seed=42)
            assert frames["commander"].tick == frames["scout"].tick == 1
            assert set(frames["commander"].observations) == {0}
            assert set(frames["scout"].observations) == {1}
            with pytest.raises(KeyError):
                _ = frames["commander"].observations[1]
            for frame in frames.values():
                observation = next(iter(frame.observations.values()))
                assert observation["visible_resources"] == []
                assert "global_state" not in observation
                assert "nodes" not in observation

            sent = session._sim._bridge.actions_sent
            with pytest.raises(ValueError, match="no grant for scientist 1"):
                session.step({"commander": {1: "Noop"}})
            assert session._sim._bridge.actions_sent == sent
            assert session.observe("commander").tick == 1
            assert set(session.observe("commander").observations) == {0}

            frames = session.step({
                "commander": {0: "Noop"},
                "scout": {1: "Noop"},
            })
            assert frames["commander"].tick == frames["scout"].tick == 2
            assert set(frames["commander"].observations) == {0}
            assert set(frames["scout"].observations) == {1}
            assert session._sim._bridge.actions_sent == sent + 2
            assert frames["commander"].observations[0]["last_action_outcome"][
                "action_submitted"]["action_type"] == "noop"
            assert frames["scout"].observations[1]["last_action_outcome"][
                "action_submitted"]["action_type"] == "noop"
            return frames

    assert run() == run()


def test_granted_session_rejects_overlapping_scientist_owners():
    with pytest.raises(ValueError, match="already granted"):
        GrantedMultiScientistSession({"commander": (0,), "scout": (0,)})


def _run_two_granted_scientists_through_the_research_mission(monkeypatch):
    repo = Path(__file__).resolve().parents[1]
    episode = repo / "episodes/custom_material_research_dev.toml"
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")

    with GrantedMultiScientistSession({"commander": (0,), "scout": (1,)}) as game:
        frames = game.reset(str(episode), seed=42)
        assert set(frames["commander"].observations) == {0}
        assert set(frames["scout"].observations) == {1}
        with pytest.raises(KeyError):
            _ = frames["commander"].observations[1]
        with pytest.raises(KeyError):
            _ = frames["scout"].observations[0]

        sent = game._sim._bridge.actions_sent
        with pytest.raises(ValueError, match="no grant for scientist 1"):
            game.step({"commander": {0: "Noop", 1: "Noop"}})
        assert game._sim._bridge.actions_sent == sent
        assert game.observe("commander").tick == 1

        def observation(controller, scientist):
            return frames[controller].observations[scientist]

        def slot(controller, scientist, item):
            return next((row for row in observation(controller, scientist)[
                         "self_state"]["inventory"] if row["item_type"] == item), None)

        obsidian = next(row for row in observation("commander", 0)[
                        "available_actions"]["can_gather"]
                        if row["resource_type"] == "obsidian")
        silica = next(row for row in observation("scout", 1)[
                      "available_actions"]["can_gather"]
                      if row["resource_type"] == "silica")
        frames = game.step({
            "commander": {0: {"Gather": {"resource_node": obsidian["node_id"]}}},
            "scout": {1: {"Gather": {"resource_node": silica["node_id"]}}},
        })
        for _ in range(6):
            if slot("commander", 0, "obsidian") and slot("scout", 1, "silica"):
                break
            frames = game.step()
        raw_obsidian = slot("commander", 0, "obsidian")
        raw_silica = slot("scout", 1, "silica")
        assert raw_obsidian and raw_silica

        ceramic_recipe = next(
            recipe
            for station in observation("commander", 0)["available_actions"]["can_process"]
            for recipe in station.get("recipes", [])
            if recipe["input_slot"] == raw_obsidian["slot_index"]
            and recipe["recipe_id"] == "obsidian_to_ceramic"
        )
        frames = game.step({"commander": {0: {"Process": {
            "input_slot": ceramic_recipe["input_slot"], "station": 0,
            "recipe_id": ceramic_recipe["recipe_id"],
        }}}})
        for _ in range(6):
            if slot("commander", 0, "ceramic"):
                break
            frames = game.step()
        ceramic = slot("commander", 0, "ceramic")
        assert ceramic
        deposit = next(row for row in observation("commander", 0)[
                       "available_actions"]["can_deposit"]
                       if row["target_id"] == 0
                       and ceramic["slot_index"] in row["depositable_inventory_slots"])
        frames = game.step({"commander": {0: {"Deposit": {
            "target": deposit["target_id"], "slot": ceramic["slot_index"],
        }}}})
        assert "glass_study" in observation("scout", 1)["research_unlocked"]

        glass_recipe = next(
            recipe
            for station in observation("scout", 1)["available_actions"]["can_process"]
            for recipe in station.get("recipes", [])
            if recipe["input_slot"] == raw_silica["slot_index"]
            and recipe["recipe_id"] == "silica_to_glass"
        )
        frames = game.step({"scout": {1: {"Process": {
            "input_slot": glass_recipe["input_slot"], "station": 0,
            "recipe_id": glass_recipe["recipe_id"],
        }}}})
        for _ in range(6):
            if slot("scout", 1, "glass"):
                break
            frames = game.step()
        glass = slot("scout", 1, "glass")
        assert glass
        deposit = next(row for row in observation("scout", 1)[
                       "available_actions"]["can_deposit"]
                       if row["target_id"] == 0
                       and glass["slot_index"] in row["depositable_inventory_slots"])
        frames = game.step({"scout": {1: {"Deposit": {
            "target": deposit["target_id"], "slot": glass["slot_index"],
        }}}})
        for _ in range(20):
            if frames["scout"].terminated:
                break
            frames = game.step()
        assert frames["commander"].tick == frames["scout"].tick
        assert frames["commander"].terminated is True
        assert frames["scout"].terminated is True
        assert frames["commander"].result["outcome"] == "win"
        assert all(row["met"] for row in frames["commander"].result["scenario_results"])
        return frames["commander"].tick, frames["commander"].result


@pytest.mark.local_validation
@requires_sim
def test_two_granted_scientists_win_the_custom_research_mission_deterministically(
        monkeypatch):
    first_tick, first_result = _run_two_granted_scientists_through_the_research_mission(
        monkeypatch)
    second_tick, second_result = _run_two_granted_scientists_through_the_research_mission(
        monkeypatch)
    assert first_tick == second_tick
    assert first_result == second_result


@requires_sim
def test_live_team_snapshot_restores_tick_views_and_null_continuation():
    with ThawMultiSeat() as env:
        with pytest.raises(RuntimeError, match="reset must be called"):
            env.save_snapshot()
        turn = env.reset("fog_r60_1x", seed=7)
        note = {"SendMessage": {
            "message": {"sender": 0, "tick": turn.tick,
                        "payload": {"Note": {"text": "private route"}}},
            "target": {"Agent": 1}}}
        turn = env.step({0: note, 1: "Noop"})
        assert turn.tick == 2
        assert all(obs["visible_resources"] == []
                   for obs in turn.observations.values())
        assert any("private route" in str(message)
                   for message in turn.observations[1]["messages"])
        assert not any("private route" in str(message)
                       for message in turn.observations[0]["messages"])
        saved = env.save_snapshot()
        assert isinstance(saved, TeamSnapshot)
        assert saved.tick == turn.tick
        assert saved.observations == turn.observations
        edited_views = saved.observations
        edited_views[0]["visible_resources"].append({"fake": True})
        edited_views[1]["messages"].clear()
        assert saved.observations == turn.observations
        first = env.step({0: "Noop", 1: "Noop"})
        first_bytes = json.dumps(first.observations, sort_keys=True).encode()
        second = env.step({0: "Noop", 1: "Noop"})
        second_bytes = json.dumps(second.observations, sort_keys=True).encode()

        restored = env.restore_snapshot(saved)
        assert restored == turn
        assert {obs["tick"] for obs in restored.observations.values()} == {saved.tick}
        restored.observations[0]["visible_resources"].append({"fake": True})
        assert env.restore_snapshot(saved) == turn
        discarded_text = "discarded branch only"
        discarded_note = {"SendMessage": {
            "message": {"sender": 1, "tick": saved.tick,
                        "payload": {"Note": {"text": discarded_text}}},
            "target": {"Agent": 0}}}
        divergent = env.step({0: "Noop", 1: discarded_note})
        assert divergent.tick == first.tick
        assert any(discarded_text in str(message)
                   for message in divergent.observations[0]["messages"])
        assert not any(discarded_text in str(message)
                       for message in divergent.observations[1]["messages"])
        assert env.restore_snapshot(saved) == turn
        null_again = env.step({0: "Noop", 1: "Noop"})
        assert null_again == first
        assert all(discarded_text not in str(message)
                   for obs in null_again.observations.values()
                   for message in obs["messages"])
        assert json.dumps(env.save_snapshot().observations, sort_keys=True).encode() == first_bytes
        assert env.step({0: "Noop", 1: "Noop"}) == second
        assert json.dumps(env.save_snapshot().observations, sort_keys=True).encode() == second_bytes
        with pytest.raises(TypeError, match="TeamSnapshot"):
            env.restore_snapshot(saved.data)


@requires_sim
def test_building_registry_variant_changes_live_build_cost(tmp_path, monkeypatch):
    registry_path = Path(__file__).resolve().parents[1] / "thaw-sim/content/registry_v1.toml"
    variant = tmp_path / "buildings.toml"
    variant.write_text(registry_path.read_text().replace("material_cost = 3", "material_cost = 4"))

    def episode(registry=None):
        if registry is None:
            monkeypatch.delenv("THAW_SIM_EXTRA_ARGS", raising=False)
        else:
            monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")
        with ThawMultiSeat() as env:
            state = env.reset("level0_1x", seed=7)
            buildable = state.observations[0]["available_actions"]["can_build"]["buildable"]
            costs = {entry["structure_type"]: entry["material_cost"] for entry in buildable}
            action = {"Build": {"structure_type": "FieldStation", "position": {"x": 0.0, "y": 0.0}}}
            state = env.step({0: action, 1: "Noop"})
            outcome = state.observations[0]["last_action_outcome"]
            assert outcome["result"] == "failed_precondition"
            return costs, outcome["detail"]

    default_costs, default_detail = episode()
    variant_costs, variant_detail = episode(variant)
    assert default_costs == {"FieldStation": 3, "CommRelay": 1}
    assert variant_costs == {"FieldStation": 4, "CommRelay": 1}
    assert "need 3 BuildingMaterial" in default_detail
    assert "need 4 BuildingMaterial" in variant_detail


@requires_sim
def test_building_registry_duration_changes_live_build_and_seat_offer(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    config = toml.load(root / "episodes/level0_1x.toml")
    config["resources"][0]["zone_id"] = 0
    config["resources"][0]["quality"] = 1.0
    config["params"]["gather_duration"] = 1
    config["params"]["process_duration"] = 1
    config["params"]["build_duration_field_station"] = 6
    config["params"]["build_duration_comm_relay"] = 4
    episode_path = tmp_path / "local_build.toml"
    episode_path.write_text(toml.dumps(config))

    source = (root / "thaw-sim/content/registry_v1.toml").read_text()
    candidate = tmp_path / "quick_build.toml"
    candidate.write_text(source.replace(
        "duration_ticks = 60", "duration_ticks = 2\noverride_episode_duration = true"
    ).replace(
        "duration_ticks = 30", "duration_ticks = 3\noverride_episode_duration = true"
    ))

    def run(registry=None):
        if registry is None:
            monkeypatch.delenv("THAW_SIM_EXTRA_ARGS", raising=False)
        else:
            monkeypatch.setenv(
                "THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")
        with ThawMultiSeat() as env:
            state = env.reset(str(episode_path), seed=7)
            params = env._bridge.request_info()["episode"]["params"]
            offer = {row["structure_type"]: row for row in
                     state.observations[0]["available_actions"]["can_build"]["buildable"]}
            target = next(row for row in state.observations[0]["available_actions"]["can_gather"]
                          if row["resource_type"] == "GeothermalOre")
            state = env.step({0: {"Gather": {"resource_node": target["node_id"]}}})
            for _ in range(3):
                if any(slot["item_type"] == "GeothermalOre" for slot in
                       state.observations[0]["self_state"]["inventory"]):
                    break
                state = env.step()
            raw = next(slot["slot_index"] for slot in
                       state.observations[0]["self_state"]["inventory"]
                       if slot["item_type"] == "GeothermalOre")
            state = env.step({0: {"Process": {
                "input_slot": raw, "station": 0, "building_material": True}}})
            for _ in range(3):
                if any(slot["item_type"] == "BuildingMaterial" for slot in
                       state.observations[0]["self_state"]["inventory"]):
                    break
                state = env.step()
            assert any(slot["item_type"] == "BuildingMaterial" for slot in
                       state.observations[0]["self_state"]["inventory"])
            state = env.step({0: {"Build": {
                "structure_type": "FieldStation", "position": {"x": 5.0, "y": 0.0}}}})
            started = state.observations[0]["last_action_outcome"]
            assert started["result"] == "pending"
            start_tick = state.tick
            for _ in range(8):
                state = env.step()
                if any(row["structure_type"] == "FieldStation" for row in
                       state.observations[0]["visible_structures"]):
                    break
            assert any(row["structure_type"] == "FieldStation" for row in
                       state.observations[0]["visible_structures"])
            return params, offer, started["detail"], state.tick - start_tick

    default_params, default_offer, default_detail, default_elapsed = run()
    candidate_params, candidate_offer, candidate_detail, candidate_elapsed = run(candidate)
    assert default_params["build_duration_field_station"] == 6
    assert default_params["build_duration_comm_relay"] == 4
    assert "duration_ticks" not in default_offer["FieldStation"]
    assert candidate_params["build_duration_field_station"] == 2
    assert candidate_params["build_duration_comm_relay"] == 3
    assert candidate_offer["FieldStation"]["duration_ticks"] == 2
    assert candidate_offer["CommRelay"]["duration_ticks"] == 3
    assert "ticks_remaining=6" in default_detail
    assert "ticks_remaining=2" in candidate_detail
    assert default_elapsed == 6
    assert candidate_elapsed == 2


@requires_sim
def test_field_station_content_slots_control_two_scientists_and_restore(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    config = toml.load(root / "episodes/level0_1x.toml")
    config["resources"][0]["zone_id"] = 0
    config["resources"][0]["quality"] = 1.0
    config["params"]["gather_duration"] = 1
    config["params"]["process_duration"] = 8
    config["params"]["build_duration_field_station"] = 2
    episode = tmp_path / "station_slots.toml"
    episode.write_text(toml.dumps(config))

    source = (root / "thaw-sim/content/registry_v1.toml").read_text()
    candidate = tmp_path / "two_slot_registry.toml"
    candidate.write_text(source.replace("processing_slots = 1", "processing_slots = 2"))

    def raw_slot(state, seat):
        return next(
            slot["slot_index"] for slot in
            state.observations[seat]["self_state"]["inventory"]
            if slot["item_type"] == "GeothermalOre"
        )

    def gather(env, state, seat):
        node = next(
            row["node_id"] for row in
            state.observations[seat]["available_actions"]["can_gather"]
            if row["resource_type"] == "GeothermalOre"
        )
        state = env.step({seat: {"Gather": {"resource_node": node}}})
        for _ in range(3):
            if any(slot["item_type"] == "GeothermalOre" for slot in
                   state.observations[seat]["self_state"]["inventory"]):
                return state
            state = env.step()
        raise AssertionError("gather did not finish")

    def station_offer(state, seat, station):
        return next(
            (row for row in state.observations[seat]["available_actions"]["can_process"]
             if row["station_id"] == station), None
        )

    def run(registry=None):
        if registry is None:
            monkeypatch.delenv("THAW_SIM_EXTRA_ARGS", raising=False)
        else:
            monkeypatch.setenv(
                "THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")
        with ThawMultiSeat() as env:
            state = env.reset(str(episode), seed=7)
            state = gather(env, state, 0)
            state = env.step({0: {"Process": {
                "input_slot": raw_slot(state, 0), "station": 0,
                "building_material": True}}})
            for _ in range(10):
                if any(slot["item_type"] == "BuildingMaterial" for slot in
                       state.observations[0]["self_state"]["inventory"]):
                    break
                state = env.step()
            assert any(slot["item_type"] == "BuildingMaterial" for slot in
                       state.observations[0]["self_state"]["inventory"])
            state = env.step({0: {"Build": {
                "structure_type": "FieldStation", "position": {"x": 5.0, "y": 0.0}}}})
            for _ in range(4):
                station = next(
                    (row["structure_id"] for row in
                     state.observations[0]["visible_structures"]
                     if row["structure_type"] == "FieldStation"), None
                )
                if station is not None:
                    break
                state = env.step()
            assert station is not None
            state = gather(env, state, 0)
            state = gather(env, state, 1)
            first_offer = station_offer(state, 0, station)
            assert first_offer is not None
            first_open = first_offer["open_slots"]
            state = env.step({0: {"Process": {
                "input_slot": raw_slot(state, 0), "station": station,
                "building_material": False}}})
            assert state.observations[0]["last_action_outcome"]["result"] == "started"
            second_offer = station_offer(state, 1, station)
            state = env.step({1: {"Process": {
                "input_slot": raw_slot(state, 1), "station": station,
                "building_material": False}}})
            second_result = state.observations[1]["last_action_outcome"]["result"]
            if registry is not None:
                assert second_offer is not None and second_offer["open_slots"] == 1
                assert station_offer(state, 0, station) is None
                assert station_offer(state, 1, station) is None
                snapshot = env.save_snapshot()
                following = env.step().observations
                restored = env.restore_snapshot(snapshot)
                assert restored.tick == snapshot.tick
                assert env.step().observations == following
            return first_open, second_result

    assert run() == (1, "failed_precondition")
    assert run(candidate) == (2, "started")


@requires_sim
def test_scoring_registry_variant_changes_live_extraction_outcome(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    config = toml.load(root / "episodes/old/validation_extraction.toml")
    config["extraction"]["extraction_tick"] = 3
    config["max_ticks"] = 4
    episode_path = tmp_path / "short_extraction.toml"
    episode_path.write_text(toml.dumps(config))

    registry_path = root / "thaw-sim/content/registry_v1.toml"
    candidate = tmp_path / "scoring.toml"
    candidate.write_text(registry_path.read_text().replace(
        "extraction_partial_threshold = 0.0",
        "extraction_partial_threshold = 0.25"))

    def run(registry=None):
        if registry is None:
            monkeypatch.delenv("THAW_SIM_EXTRA_ARGS", raising=False)
        else:
            monkeypatch.setenv(
                "THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")
        with ThawMultiSeat() as env:
            state = env.reset(str(episode_path), seed=7)
            while not state.terminated:
                state = env.step({seat: "Noop" for seat in env.agent_ids})
            return state.result, state.observations

    default, default_views = run()
    candidate_score, candidate_views = run(candidate)
    assert default_views == candidate_views
    assert default["survival_ticks"] == candidate_score["survival_ticks"] == 3
    assert default["extraction_completion"] == candidate_score["extraction_completion"] == 0.0
    assert default["outcome"] == "partial"
    assert candidate_score["outcome"] == "loss"
    assert {key: value for key, value in default.items() if key != "outcome"} == {
        key: value for key, value in candidate_score.items() if key != "outcome"}


def _world_after(ticks_per_step: int, schedule, *, ticks: int):
    """Run schedule, a list of (tick, commands), for ticks ticks after reset.

    Commands keyed by tick are sent in the step that starts at that tick.
    Returns the world snapshot and the final transition."""
    with ThawMultiSeat(ticks_per_step=ticks_per_step) as env:
        turn = env.reset("level0_1x", seed=7)
        assert env.clock_parameters["step_ticks"] == ticks_per_step
        commands = dict(schedule)
        while turn.tick < 1 + ticks:
            before = turn.tick
            turn = env.step(commands.get(turn.tick, {}))
            assert not turn.terminated
            assert turn.tick == before + ticks_per_step
            assert {obs["tick"] for obs in turn.observations.values()} == {turn.tick}
        snapshot = env._bridge.request_snapshot()
        assert snapshot["status"] == "ok", snapshot
        assert snapshot["tick"] == turn.tick
        return snapshot["snapshot"], turn


@requires_sim
def test_multi_tick_step_matches_single_tick_steps():
    """A k-tick step leaves the world exactly as k one-tick steps do."""
    k = 8
    move = {"Move": {"target": {"x": -120.0, "y": 60.0}}}
    back = {"Move": {"target": {"x": 0.0, "y": 0.0}}}
    # Commands only on ticks where a k-tick step starts, so both clocks can
    # send them at the same tick.
    schedule = [(1, {0: move, 1: "Noop"}), (1 + 2 * k, {0: back}),
                (1 + 3 * k, {1: move})]
    multi_world, multi_turn = _world_after(k, schedule, ticks=5 * k)
    single_world, single_turn = _world_after(1, schedule, ticks=5 * k)
    assert multi_turn.tick == single_turn.tick == 1 + 5 * k
    assert multi_turn.observations == single_turn.observations
    assert multi_world == single_world


@requires_sim
def test_multi_tick_step_publishes_only_the_last_tick():
    with ThawMultiSeat(ticks_per_step=4) as env:
        env.reset("level0_1x", seed=7)
        env.step({})
        env.step({})
        for seat in env.agent_ids:
            ticks = [obs["tick"] for obs in env._bridge.recent_observations(seat)]
            assert ticks == [1, 5, 9]


@pytest.mark.local_validation
@requires_sim
def test_multi_tick_step_stops_at_the_terminal_tick():
    with ThawMultiSeat(ticks_per_step=512) as env:
        turn = env.reset("level0_12x", seed=9)
        assert turn.tick == 1
        while not turn.terminated:
            before = turn.tick
            turn = env.step({seat: "Noop" for seat in env.agent_ids})
            assert turn.tick <= before + 512
        assert turn.tick == turn.result["survival_ticks"]
        assert {obs["tick"] for obs in turn.observations.values()} == {turn.tick}


@pytest.mark.parametrize("value, error", [
    (0, ValueError), (513, ValueError), (-1, ValueError),
    (True, TypeError), (2.0, TypeError), ("4", TypeError),
])
def test_ticks_per_step_is_checked(value, error):
    with pytest.raises(error, match="ticks_per_step"):
        ThawMultiSeat(ticks_per_step=value)


def test_api_rejects_invalid_calls_before_launch_or_send():
    env = ThawMultiSeat()
    with pytest.raises(RuntimeError, match="reset must be called"):
        env.step({0: "Noop"})
    with pytest.raises(ValueError, match="seed"):
        env.reset("level0_1x", seed=-1)
    with pytest.raises(ValueError, match="tick_rate"):
        env.reset("level0_1x", seed=1, tick_rate=float("nan"))
    env.close()
    env.close()


def _terminal_race_bridge():
    bridge = zmq_bridge.ZmqBridge.__new__(zmq_bridge.ZmqBridge)
    bridge._obs_cond = threading.Condition()
    bridge._obs_history = {0: deque([{"tick": 8}, {"tick": 9}]),
                           1: deque([{"tick": 8}])}
    bridge._requested_tick = 10
    bridge.terminal_data = {"outcome": "loss", "survival_ticks": 9}
    bridge.episode_finished = True
    return bridge


def test_terminal_state_waits_for_last_seat_exact_tick():
    bridge = _terminal_race_bridge()
    env = ThawMultiSeat()
    env._bridge = bridge
    env._agent_ids = (0, 1)

    def arrive():
        time.sleep(0.05)
        with bridge._obs_cond:
            bridge._obs_history[1].append({"tick": 9})
            bridge._obs_cond.notify_all()

    thread = threading.Thread(target=arrive)
    thread.start()
    try:
        transition = env._transition()
    finally:
        thread.join()
    assert transition.terminated is True
    assert transition.tick == 9
    assert {seat: obs["tick"] for seat, obs in transition.observations.items()} == {
        0: 9, 1: 9}


def test_terminal_state_missing_exact_tick_fails_instead_of_using_stale(
        monkeypatch):
    bridge = _terminal_race_bridge()
    env = ThawMultiSeat()
    env._bridge = bridge
    env._agent_ids = (0, 1)
    monkeypatch.setattr(zmq_bridge, "OBSERVATION_WAIT_TIMEOUT_S", 0.02)
    with pytest.raises(zmq_bridge.ObservationWaitTimeout,
                       match="tick 9 missing for scientists \\[1\\]"):
        env._transition()


@requires_sim
@pytest.mark.parametrize("ticks_per_step", [1, 512])
def test_short_episode_reports_terminal_and_stops_at_terminal_tick(tmp_path, ticks_per_step):
    config = toml.load("episodes/level0_12x.toml")
    config["max_ticks"] = 3
    episode = tmp_path / "api_short_terminal.toml"
    episode.write_text(toml.dumps(config))
    with ThawMultiSeat(ticks_per_step=ticks_per_step) as env:
        turn = env.reset(str(episode), seed=9)
        for _ in range(4):
            before = turn.tick
            turn = env.step({seat: "Noop" for seat in env.agent_ids})
            assert turn.tick <= before + ticks_per_step
            if turn.terminated:
                break
        assert turn.terminated and turn.tick == turn.result["survival_ticks"] == 3
        assert {view["tick"] for view in turn.observations.values()} == {turn.tick}
        with pytest.raises(RuntimeError, match="episode has ended"):
            env.step()
