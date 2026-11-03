"""Free PettingZoo contract and tick-alignment checks for the Thaw adapter."""

from __future__ import annotations

import json

import numpy as np
import pytest
import toml
from pettingzoo.test import parallel_api_test

from openreward import sim_manager
from openreward.gymnasium_numeric_single import ThawNumericSeatEnv
from openreward.pettingzoo_numeric_parallel import ThawNumericParallelEnv
from openreward.pettingzoo_parallel import (
    ADAPTER_VERSION, NUMERIC_RESOURCE_CAPACITY, RESOURCE_FEATURES, ThawParallelEnv,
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


def _action(verb=0, *, x=0.0, y=0.0, entity_id=0, slot=0):
    return {
        "verb": verb,
        "target_xy": np.array([x, y], dtype=np.float32),
        "entity_id": entity_id,
        "slot": slot,
    }


def _extended_action(verb=0, *, structure_type=0, message_target=0,
                     message_text="", **kwargs):
    return {
        **_action(verb, **kwargs),
        "structure_type": structure_type,
        "message_target": message_target,
        "message_text": message_text,
    }


def _resource(node_id, resource_type="CryoCrystal"):
    return {
        "node_id": node_id,
        "position": {"x": float(node_id), "y": -2.0},
        "resource_type": resource_type,
        "estimated_quantity": 7.5,
        "estimated_quality": 0.75,
        "accessible": True,
        "regen_rate": 0.003,
    }


def test_action_mask_checks_offered_parameters_against_declared_space():
    with ThawParallelEnv("level0_12x") as default:
        assert "action_mask" not in default.observation_space("scientist_0").spaces
        assert default.action_space("scientist_0")["verb"].n == 8
    with pytest.raises(TypeError, match="action_mask must be a boolean"):
        ThawParallelEnv("level0_12x", action_mask=1)

    with ThawParallelEnv("operate_ice_gate_dev", action_mask=True,
                         extended_actions=True) as env:
        available = {
            "can_move": True,
            "can_gather": [{"node_id": 2**32}],
            "can_process": [{"station_id": 4, "open_slots": 1,
                             "processable_inventory_slots": [64]}],
            "can_deposit": [{"target_id": 0,
                             "depositable_inventory_slots": [2]}],
            "can_repair": [{"structure_id": 2**32}],
            "can_repel": {"in_leviathan_zone": True,
                          "leviathan_zone": 2**32},
            "can_quarantine": {"targets": [1]},
            "can_build": {"buildable": [{"structure_type": "FieldStation",
                                         "can_afford": True,
                                         "unlocked": False}]},
            "can_send_message": {"bandwidth_remaining": 0,
                                 "agents_in_comm_range": [1]},
        }
        mask = env._action_mask({"available_actions": available}, agent="scientist_0")
        assert mask.tolist() == [1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0]
        sample_mask = {key: mask if key == "verb" else None
                       for key in env.action_space("scientist_0").spaces}
        assert env.observation_space("scientist_0").spaces["action_mask"].contains(
            sample_mask)
        assert env.action_space("scientist_0").contains(
            env.action_space("scientist_0").sample(mask=sample_mask))

        available["can_gather"][0]["node_id"] = 3
        available["can_process"][0]["processable_inventory_slots"] = [1]
        available["can_repair"][0]["structure_id"] = 6
        available["can_repel"]["leviathan_zone"] = 7
        available["can_build"]["buildable"][0]["can_afford"] = True
        available["can_build"]["buildable"][0]["unlocked"] = True
        available["can_send_message"]["bandwidth_remaining"] = 1
        available["can_interact"] = [{"interaction_id": 7, "available": True}]
        mask = env._action_mask({"available_actions": available}, agent="scientist_0")
        assert mask.tolist() == [1] * 11
        assert env._wire_action(_action(10, entity_id=7), seat=0) == {
            "Interact": {"interaction_id": 7},
        }
        available["can_interact"][0]["available"] = False
        assert env._action_mask({"available_actions": available},
                                agent="scientist_0")[-1] == 0


def test_task_board_action_spaces_and_filtered_versions():
    with ThawParallelEnv("level0_12x") as default:
        assert default.action_space("scientist_0")["verb"].n == 8
    with ThawParallelEnv("level0_12x", extended_actions=True,
                         task_board_actions=True, action_mask=True) as env:
        assert env.action_space("scientist_0")["verb"].n == 12
        env._last_wires = {
            0: {"team_markers": [{"owner": 1, "updated_tick": 7,
                                  "text": "restore power \u03b1"}]},
            1: {"team_markers": [{"owner": 1, "updated_tick": 8,
                                  "text": "different"}]},
        }
        claim = _extended_action(10, entity_id=1)
        assert env._wire_action(claim, seat=0) == {
            "ClaimTeamTask": {"owner": 1, "updated_tick": 7,
                              "text": "restore power \u03b1"}}
        assert env._wire_action(claim, seat=1)["ClaimTeamTask"]["text"] == "different"
        assert env._wire_action(_extended_action(11, entity_id=1), seat=0) == {
            "ReleaseTeamTask": {"owner": 1, "updated_tick": 7}}
        assert env._wire_action(_extended_action(10, entity_id=0), seat=0) == {
            "ClaimTeamTask": {"owner": 2, "updated_tick": 0, "text": ""}}
        assert env._wire_action(_extended_action(11, entity_id=0), seat=0) == {
            "ReleaseTeamTask": {"owner": 2, "updated_tick": 0}}
        with pytest.raises(RuntimeError, match="duplicate task owner"):
            env._last_wires[0]["team_markers"].append(
                {"owner": 1, "updated_tick": 9, "text": "duplicate"})
            env._wire_action(claim, seat=0)

    with ThawParallelEnv("level0_12x", task_board_actions=True,
                         action_mask=True) as env:
        assert env.action_space("scientist_0")["verb"].n == 10
        markers = [{"owner": 1, "updated_tick": 7, "text": "route"},
                   {"owner": 0, "updated_tick": 6, "text": "power",
                    "claimed_by": 0}]
        wire = {"team_markers": markers}
        assert env._action_mask(wire, agent="scientist_0")[-2:].tolist() == [1, 1]
        assert env._action_mask(wire, agent="scientist_1")[-2:].tolist() == [1, 0]
        wire["quarantined_until"] = [{"agent_id": 0, "until_tick": 30}]
        assert env._action_mask(wire, agent="scientist_0")[-2:].tolist() == [0, 0]


def test_raw_cache_verbs_append_after_existing_actions_and_use_filtered_mask():
    with pytest.raises(TypeError, match="raw_cache_actions must be a boolean"):
        ThawParallelEnv("level0_12x", raw_cache_actions=1)
    for extended, board, start in ((False, False, 8), (True, False, 10),
                                   (False, True, 10), (True, True, 12)):
        with ThawParallelEnv("level0_12x", extended_actions=extended,
                             task_board_actions=board, raw_cache_actions=True,
                             action_mask=True) as env:
            space = env.action_space("scientist_0")
            assert space["verb"].n == start + 2
            action = _extended_action(start, slot=3) if extended else _action(start, slot=3)
            assert env._wire_action(action, seat=0) == {"StoreRaw": {"slot": 3}}
            action["verb"] += 1
            assert env._wire_action(action, seat=0) == {"TakeRaw": {"cache_slot": 3}}
            own = {"available_actions": {"can_store_raw": [3],
                                          "can_take_raw": [64]}}
            other = {"available_actions": {"can_store_raw": [],
                                            "can_take_raw": [2]}}
            assert env._action_mask(own, agent="scientist_0")[-2:].tolist() == [1, 0]
            assert env._action_mask(other, agent="scientist_1")[-2:].tolist() == [0, 1]


def test_direct_raw_handoff_uses_only_the_acting_seat_offer():
    with pytest.raises(TypeError, match="direct_raw_handoff_actions must be a boolean"):
        ThawParallelEnv("level0_12x", direct_raw_handoff_actions=1)
    with ThawParallelEnv("level0_12x") as default:
        assert default.action_space("scientist_0")["verb"].n == 8
    with ThawParallelEnv("level0_12x", extended_actions=True,
                         task_board_actions=True, raw_cache_actions=True,
                         direct_raw_handoff_actions=True, action_mask=True) as env:
        assert env.action_space("scientist_0")["verb"].n == 15
        own = {"available_actions": {"can_give_raw": [
            {"agent_id": 1, "raw_inventory_slots": [3]}]}}
        other = {"available_actions": {"can_give_raw": []}}
        assert env._action_mask(own, agent="scientist_0")[-1] == 1
        assert env._action_mask(other, agent="scientist_1")[-1] == 0
        assert env._wire_action(_extended_action(14, entity_id=1, slot=3), seat=0) == {
            "GiveRaw": {"target": 1, "slot": 3}}
        assert env._wire_action(_extended_action(14, entity_id=1, slot=2), seat=0) == {
            "GiveRaw": {"target": 1, "slot": 2}}
        own["available_actions"]["can_give_raw"][0]["raw_inventory_slots"] = [64]
        assert env._action_mask(own, agent="scientist_0")[-1] == 0


@requires_sim
def test_live_direct_raw_handoff_transfer_and_full_receiver(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 30
    config["agents"]["spawn_zone"] = 1
    config["agents"]["inventory_slots"] = 1
    config["params"]["gather_duration"] = 1
    config["params"]["direct_raw_handoff"] = True
    path = tmp_path / "standard_direct_raw_handoff.toml"
    path.write_text(toml.dumps(config))
    parallel_api_test(ThawParallelEnv(str(path), direct_raw_handoff_actions=True,
                                     action_mask=True), num_cycles=4)

    def run(receiver_full):
        with ThawParallelEnv(str(path), direct_raw_handoff_actions=True,
                             action_mask=True) as env:
            views, _ = env.reset(seed=4)
            assert views["scientist_0"]["action_mask"]["verb"][-1] == 0
            seat0 = json.loads(views["scientist_0"]["wire_json"])
            ore = next(row["node_id"] for row in seat0["available_actions"]["can_gather"]
                       if row["resource_type"] == "GeothermalOre")
            actions = {"scientist_0": _action(2, entity_id=ore),
                       "scientist_1": _action(2, entity_id=ore) if receiver_full else _action()}
            views, *_ = env.step(actions)
            for _ in range(4):
                own = json.loads(views["scientist_0"]["wire_json"])
                other = json.loads(views["scientist_1"]["wire_json"])
                if (own["self_state"]["inventory"][0]["item_type"] == "GeothermalOre"
                        and (not receiver_full or other["self_state"]["inventory"][0]["item_type"]
                             == "GeothermalOre")):
                    break
                views, *_ = env.step({"scientist_0": _action(2, entity_id=ore),
                                      "scientist_1": (_action(2, entity_id=ore)
                                                      if receiver_full else _action())})
            assert own["self_state"]["inventory"][0]["item_type"] == "GeothermalOre"
            if receiver_full:
                assert other["self_state"]["inventory"][0]["item_type"] == "GeothermalOre"
            offers = own["available_actions"]["can_give_raw"]
            assert len(offers) == 1 and offers[0]["agent_id"] == 1
            assert offers[0]["raw_inventory_slots"] == [0]
            assert views["scientist_0"]["action_mask"]["verb"][-1] == 1
            assert views["scientist_1"]["action_mask"]["verb"][-1] == int(receiver_full)
            views, *_ = env.step({"scientist_0": _action(8, entity_id=1, slot=0),
                                  "scientist_1": _action()})
            own = json.loads(views["scientist_0"]["wire_json"])
            other = json.loads(views["scientist_1"]["wire_json"])
            if receiver_full:
                assert own["last_action_outcome"]["result"] == "failed_precondition"
                assert own["last_action_outcome"]["detail"] == "recipient inventory full"
                assert own["self_state"]["inventory"][0]["item_type"] == "GeothermalOre"
                assert other["self_state"]["inventory"][0]["item_type"] == "GeothermalOre"
            else:
                assert own["last_action_outcome"]["result"] == "success"
                assert own["self_state"]["inventory"][0]["item_type"] is None
                assert other["self_state"]["inventory"][0]["item_type"] == "GeothermalOre"

    run(False)
    run(True)


@requires_sim
def test_live_task_board_claim_release_and_parallel_checker(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 80
    config["team_markers"] = {"ttl_ticks": 40}
    path = tmp_path / "board.toml"
    path.write_text(toml.dumps(config))
    parallel_api_test(ThawParallelEnv(str(path), task_board_actions=True,
                                     action_mask=True), num_cycles=4)

    with ThawParallelEnv(str(path), task_board_actions=True,
                         action_mask=True) as env:
        observations, _ = env.reset(seed=4)
        assert observations["scientist_1"]["action_mask"]["verb"][-2:].tolist() == [0, 0]
        # Authoring remains on the direct binding. Resume the adapter from
        # that exact filtered transition, then use only declared adapter actions.
        turn = env._binding.step({0: {"SetTeamMarker": {"text": "restore power \u03b1"}},
                                  1: "Noop"})
        env._tick = turn.tick
        observations = env._observations(turn)
        marker = json.loads(observations["scientist_1"]["wire_json"])["team_markers"][0]
        assert marker["text"] == "restore power \u03b1"
        assert observations["scientist_1"]["action_mask"]["verb"][-2:].tolist() == [1, 0]

        observations, *_ = env.step({"scientist_0": _action(),
                                     "scientist_1": _action(8, entity_id=0)})
        claimed = json.loads(observations["scientist_1"]["wire_json"])["team_markers"][0]
        assert claimed["claimed_by"] == 1
        assert observations["scientist_1"]["action_mask"]["verb"][-2:].tolist() == [0, 1]
        observations, *_ = env.step({"scientist_0": _action(),
                                     "scientist_1": _action(9, entity_id=0)})
        released = json.loads(observations["scientist_1"]["wire_json"])["team_markers"][0]
        assert "claimed_by" not in released
        assert observations["scientist_1"]["action_mask"]["verb"][-2:].tolist() == [1, 0]


@requires_sim
def test_live_raw_cache_handoff_and_parallel_checker(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 30
    config["outpost"]["raw_cache_slots"] = 1
    config["outpost"]["zone_id"] = 1
    config["outpost"]["position"] = config["map"]["zones"][1]["position"]
    config["agents"]["spawn_zone"] = 1
    config["params"]["gather_duration"] = 1
    path = tmp_path / "raw_cache.toml"
    path.write_text(toml.dumps(config))
    parallel_api_test(ThawParallelEnv(str(path), raw_cache_actions=True,
                                     action_mask=True), num_cycles=4)

    with ThawParallelEnv(str(path), raw_cache_actions=True,
                         action_mask=True) as env:
        observations, _ = env.reset(seed=4)
        seat0 = json.loads(observations["scientist_0"]["wire_json"])
        ore = next(row["node_id"] for row in seat0["available_actions"]["can_gather"]
                   if row["resource_type"] == "GeothermalOre")
        observations, *_ = env.step({"scientist_0": _action(2, entity_id=ore),
                                     "scientist_1": _action()})
        observations, *_ = env.step({"scientist_0": _action(2, entity_id=ore),
                                     "scientist_1": _action()})
        seat0 = json.loads(observations["scientist_0"]["wire_json"])
        raw_slot = seat0["available_actions"]["can_store_raw"][0]
        assert observations["scientist_0"]["action_mask"]["verb"][-2:].tolist() == [1, 0]

        observations, *_ = env.step({"scientist_0": _action(8, slot=raw_slot),
                                     "scientist_1": _action()})
        seat1 = json.loads(observations["scientist_1"]["wire_json"])
        cached = seat1["raw_cache"]["slots"][0]
        assert cached["item_type"] == "GeothermalOre"
        assert observations["scientist_1"]["action_mask"]["verb"][-2:].tolist() == [0, 1]

        observations, *_ = env.step({"scientist_0": _action(),
                                     "scientist_1": _action(9, slot=0)})
        seat1 = json.loads(observations["scientist_1"]["wire_json"])
        withdrawn = next(row for row in seat1["self_state"]["inventory"]
                         if row["item_type"] == "GeothermalOre")
        assert (withdrawn["quantity"], withdrawn["quality"]) == (
            cached["quantity"], cached["quality"])
        assert seat1["last_action_outcome"]["result"] == "success"


def test_action_mask_changes_with_each_filtered_seat_view():
    def wire(tick, available):
        return {"tick": tick, "self_state": None,
                "base_status": {"integrity": 1.0},
                "visible_resources": [], "available_actions": available}

    class FakeBinding:
        agent_ids = (0, 1)

        def reset(self, _config, _seed):
            return Transition(1, {
                0: wire(1, {"can_move": True,
                            "can_gather": [{"node_id": 8}]}),
                1: wire(1, {"can_move": False}),
            }, False, None)

        def step(self, _commands):
            return Transition(2, {
                0: wire(2, {"can_move": False}),
                1: wire(2, {"can_move": True,
                            "can_gather": [{"node_id": 9}]}),
            }, False, None)

        def close(self):
            pass

    with ThawParallelEnv("level0_12x", action_mask=True) as env:
        env._binding = FakeBinding()
        observations, _ = env.reset(seed=1)
        assert observations["scientist_0"]["action_mask"]["verb"].tolist() == [
            1, 1, 1, 0, 0, 0, 0, 0]
        assert observations["scientist_1"]["action_mask"]["verb"].tolist() == [
            1, 0, 0, 0, 0, 0, 0, 0]
        observations, *_ = env.step({agent: _action() for agent in env.agents})
        assert observations["scientist_0"]["action_mask"]["verb"].tolist() == [
            1, 0, 0, 0, 0, 0, 0, 0]
        assert observations["scientist_1"]["action_mask"]["verb"].tolist() == [
            1, 1, 1, 0, 0, 0, 0, 0]


@requires_sim
def test_action_mask_uses_live_filtered_seat_views_and_passes_checker():
    parallel_api_test(ThawParallelEnv("level0_12x", action_mask=True,
                                     extended_actions=True), num_cycles=4)
    with ThawParallelEnv("fog_r60_1x", action_mask=True) as env:
        observations, _ = env.reset(seed=7)
        for agent, observation in observations.items():
            available = json.loads(observation["wire_json"])["available_actions"]
            mask = observation["action_mask"]["verb"]
            assert mask.shape == (8,)
            assert mask[:2].tolist() == [1, int(available["can_move"])]
            assert mask[2] == int(bool(available["can_gather"]))
            assert env.observation_space(agent).contains(observation)
        observations, *_ = env.step({agent: _action() for agent in env.agents})
        assert all(env.observation_space(agent).contains(observation)
                   for agent, observation in observations.items())


def test_numeric_resources_use_only_each_filtered_seat_and_pad_unused_rows():
    def wire(tick, resources):
        return {"tick": tick,
                "self_state": {"position": {"x": 0.0, "y": 0.0}, "energy": 100.0},
                "base_status": {"integrity": 1.0}, "visible_resources": resources}

    class FakeBinding:
        agent_ids = (0, 1)

        def reset(self, _config, _seed):
            return Transition(1, {
                0: wire(1, [_resource(9), _resource(3, "GeothermalOre")]),
                1: wire(1, []),
            }, False, None)

        def step(self, _commands):
            return Transition(2, {
                0: wire(2, []),
                1: wire(2, [_resource(4, "XenofloraSample")]),
            }, False, None)

        def close(self):
            pass

    with ThawParallelEnv("level0_12x") as default:
        assert "visible_resource_features" not in default.observation_space(
            "scientist_0"
        ).spaces
    with ThawParallelEnv("level0_12x", numeric_resources=True) as env:
        env._binding = FakeBinding()
        observations, _ = env.reset(seed=1)
        first = observations["scientist_0"]
        hidden = observations["scientist_1"]
        assert RESOURCE_FEATURES == (
            "x", "y", "estimated_quantity", "estimated_quality", "accessible",
            "geothermal_ore", "cryo_crystal", "xenoflora_sample", "regen_rate",
        )
        assert first["visible_resource_ids"].shape == (NUMERIC_RESOURCE_CAPACITY,)
        assert first["visible_resource_ids"][:3].tolist() == [3, 9, 0]
        assert first["visible_resource_mask"][:3].tolist() == [1, 1, 0]
        assert not first["visible_resource_mask"][2:].any()
        np.testing.assert_array_equal(first["visible_resource_features"][0, :8],
                                      [3, -2, 7.5, 0.75, 1, 1, 0, 0])
        np.testing.assert_array_equal(first["visible_resource_features"][1, :8],
                                      [9, -2, 7.5, 0.75, 1, 0, 1, 0])
        assert np.isclose(first["visible_resource_features"][0, 8], 0.003)
        assert np.isclose(first["visible_resource_features"][1, 8], 0.003)
        assert not hidden["visible_resource_mask"].any()
        assert not hidden["visible_resource_ids"].any()
        assert not hidden["visible_resource_features"].any()
        assert all(env.observation_space(agent).contains(row)
                   for agent, row in observations.items())
        observations, *_ = env.step({agent: _action() for agent in env.agents})
        assert not observations["scientist_0"]["visible_resource_mask"].any()
        assert observations["scientist_1"]["visible_resource_ids"][:3].tolist() == [4, 0, 0]
        assert observations["scientist_1"]["visible_resource_features"][0, 7] == 1
        assert np.isclose(
            observations["scientist_1"]["visible_resource_features"][0, 8],
            0.003,
        )


def test_numeric_resource_capacity_rejects_invalid_value_and_overflow():
    with pytest.raises(TypeError, match="must be a boolean"):
        ThawParallelEnv("level0_12x", numeric_resources=1)

    class FakeBinding:
        agent_ids = (0, 1)

        def __init__(self):
            self.closed = False

        def reset(self, _config, _seed):
            wire = {"tick": 1, "self_state": None,
                    "base_status": {"integrity": 1.0},
                    "visible_resources": [
                        _resource(node_id)
                        for node_id in range(NUMERIC_RESOURCE_CAPACITY + 1)
                    ]}
            return Transition(1, {0: wire, 1: wire}, False, None)

        def close(self):
            self.closed = True

    env = ThawParallelEnv("level0_12x", numeric_resources=True)
    fake = FakeBinding()
    env._binding = fake
    with pytest.raises(RuntimeError, match="33 visible resources.*capacity of 32"):
        env.reset(seed=1)
    assert fake.closed and env.agents == []


def test_numeric_parallel_keeps_existing_action_space_options():
    with ThawNumericParallelEnv("level0_12x") as default:
        assert default.action_space("scientist_0")["verb"].n == 8
        assert "wire_json" not in default.observation_space("scientist_0").spaces
    with ThawNumericParallelEnv(
        "level0_12x", extended_actions=True, task_board_actions=True,
        raw_cache_actions=True, direct_raw_handoff_actions=True,
    ) as extended:
        assert extended.action_space("scientist_0")["verb"].n == 15
        assert extended.action_space("scientist_0") is extended.env.action_space(
            "scientist_0")


@requires_sim
def test_numeric_parallel_passes_checker_and_preserves_tick_and_rewards(tmp_path):
    parallel_api_test(ThawNumericParallelEnv("level0_12x"), num_cycles=4)
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 3
    path = tmp_path / "numeric_parallel_short.toml"
    path.write_text(toml.dumps(config))
    with (ThawNumericParallelEnv(str(path)) as numeric,
          ThawParallelEnv(str(path), numeric_resources=True) as original,
          ThawNumericSeatEnv(str(path)) as single):
        views, infos = numeric.reset(seed=9)
        original_views, original_infos = original.reset(seed=9)
        single_view, _ = single.reset(seed=9)
        assert infos == original_infos
        for agent, view in views.items():
            assert set(view) == set(single_view)
            assert "wire_json" not in view and "global_state" not in view
            assert numeric.observation_space(agent).contains(view)
            assert numeric.action_space(agent) == original.action_space(agent)
            assert int(view["tick"][0]) == int(original_views[agent]["tick"])
        while numeric.agents:
            actions = {agent: _action() for agent in numeric.agents}
            views, rewards, ends, timeouts, infos = numeric.step(actions)
            originals = original.step(actions)
            assert (rewards, ends, timeouts, infos) == originals[1:]
            assert {int(view["tick"][0]) for view in views.values()} == {
                int(view["tick"]) for view in originals[0].values()
            }
            assert all(numeric.observation_space(agent).contains(view)
                       for agent, view in views.items())
        assert all(ends.values()) != all(timeouts.values())


@requires_sim
def test_numeric_parallel_live_fog_rows_stay_per_seat(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 16
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "numeric_parallel_fog.toml"
    path.write_text(toml.dumps(config))
    with ThawNumericParallelEnv(str(path)) as env:
        views, _ = env.reset(seed=7)
        assert all(not view["visible_resource_mask"].any() for view in views.values())
        for _ in range(4):
            views, *_ = env.step({
                "scientist_0": _action(1, x=-120.0, y=60.0),
                "scientist_1": _action(),
            })
            if views["scientist_0"]["visible_resource_mask"].any():
                break
        first, second = views["scientist_0"], views["scientist_1"]
        assert first["visible_resource_mask"].any()
        assert not second["visible_resource_mask"].any()
        assert not second["visible_resource_ids"].any()
        assert not second["visible_resource_features"].any()
        assert set(first) == set(second) == set(env.observation_space("scientist_0").spaces)
        for agent, view in views.items():
            wire = env.env._last_wires[int(agent.rsplit("_", 1)[1])]
            expected = sorted(row["node_id"] for row in wire["visible_resources"])
            assert view["visible_resource_ids"][
                view["visible_resource_mask"].astype(bool)
            ].tolist() == expected
            assert "wire_json" not in view and "nodes" not in view


def test_extended_actions_keep_default_space_and_encode_build_and_note():
    def wire(tick):
        return {"tick": tick,
                "self_state": {"position": {"x": 0.0, "y": 0.0}, "energy": 100.0},
                "base_status": {"integrity": 1.0}, "visible_resources": []}

    class FakeBinding:
        agent_ids = (0, 1)

        def reset(self, _config, _seed):
            return Transition(1, {0: wire(1), 1: wire(1)}, False, None)

        def step(self, commands):
            self.commands = commands
            return Transition(2, {0: wire(2), 1: wire(2)}, False, None)

        def close(self):
            pass

    with ThawParallelEnv("level0_12x") as default:
        assert default.action_space("scientist_0").contains(_action())
        assert not default.action_space("scientist_0").contains(
            _extended_action(8))
    with ThawParallelEnv("level0_12x", extended_actions=True) as env:
        binding = FakeBinding()
        env._binding = binding
        env.reset(seed=1)
        actions = {
            "scientist_0": _extended_action(8, x=2.0, y=-3.0,
                                            structure_type=1),
            "scientist_1": _extended_action(9, message_target=1,
                                            message_text="go to base"),
        }
        assert all(env.action_space(agent).contains(action)
                   for agent, action in actions.items())
        env.step(actions)
        assert binding.commands == {
            0: {"Build": {"structure_type": "CommRelay",
                          "position": {"x": 2.0, "y": -3.0}}},
            1: {"SendMessage": {
                "message": {"sender": 1, "tick": 1,
                            "payload": {"Note": {"text": "go to base"}}},
                "target": {"Agent": 0},
            }},
        }


@requires_sim
def test_extended_actions_reach_live_simulator():
    parallel_api_test(ThawParallelEnv("level0_12x", extended_actions=True),
                      num_cycles=4)
    with ThawParallelEnv("level0_12x", extended_actions=True) as env:
        env.reset(seed=4)
        observations, _, _, _, _ = env.step({
            "scientist_0": _extended_action(9, message_target=2,
                                            message_text="meet at base"),
            "scientist_1": _extended_action(8, x=0.0, y=0.0,
                                            structure_type=0),
        })
        recipient = json.loads(observations["scientist_1"]["wire_json"])
        assert any(message["payload"] == {"Note": {"text": "meet at base"}}
                   for message in recipient["messages"])
        assert recipient["last_action_outcome"]["action_submitted"]["action_type"] == "build"


@requires_sim
def test_official_parallel_api_and_exact_tick_actions():
    env = ThawParallelEnv("level0_12x")
    assert ADAPTER_VERSION == 1
    assert env.possible_agents == ["scientist_0", "scientist_1"]
    assert env.observation_space("scientist_0") is env.observation_space("scientist_0")
    assert env.action_space("scientist_0") is env.action_space("scientist_0")
    parallel_api_test(env, num_cycles=4)
    observations, infos = env.reset(seed=7)
    assert all(env.observation_space(agent).contains(observations[agent])
               for agent in env.agents)
    assert {info["tick"] for info in infos.values()} == {1}
    with pytest.raises(ValueError, match="exactly the live agents"):
        env.step({"scientist_0": _action()})
    assert env._binding._bridge.actions_sent == 0
    observations, rewards, terminated, truncated, infos = env.step({
        "scientist_0": _action(1, x=-120.0, y=60.0),
        "scientist_1": _action(),
    })
    assert {int(obs["tick"]) for obs in observations.values()} == {2}
    assert {info["tick"] for info in infos.values()} == {2}
    assert set(rewards.values()) == {0.0}
    assert not any(terminated.values()) and not any(truncated.values())
    wire = {agent: json.loads(obs["wire_json"])
            for agent, obs in observations.items()}
    assert wire["scientist_0"]["last_action_outcome"]["action_submitted"]["action_type"] == "move"
    assert wire["scientist_1"]["last_action_outcome"]["action_submitted"]["action_type"] == "noop"
    assert all(obs["tick"] == 2 for obs in wire.values())
    env.close()


@requires_sim
def test_numeric_parallel_space_passes_official_checker():
    parallel_api_test(
        ThawParallelEnv("level0_12x", numeric_resources=True),
        num_cycles=4,
    )


@requires_sim
def test_fogged_wire_projection_stays_seat_filtered():
    with ThawParallelEnv("fog_r60_1x", numeric_resources=True) as env:
        observations, _ = env.reset(seed=7)
        for observation in observations.values():
            wire = json.loads(observation["wire_json"])
            assert wire["visible_resources"] == []
            assert "global_state" not in wire
            assert "nodes" not in wire
            assert observation["visible_resource_count"] == 0
            assert not observation["visible_resource_mask"].any()
            assert not observation["visible_resource_ids"].any()
            assert not observation["visible_resource_features"].any()


@pytest.mark.local_validation
@requires_sim
def test_short_free_episode_ends_with_authoritative_team_score():
    with ThawParallelEnv("level0_12x") as env:
        observations, _ = env.reset(seed=9)
        while env.agents:
            observations, rewards, terminations, truncations, infos = env.step({
                agent: _action() for agent in env.agents
            })
        result = infos["scientist_0"]["team_result"]
        assert result == infos["scientist_1"]["team_result"]
        assert {int(obs["tick"]) for obs in observations.values()} == {
            result["survival_ticks"]
        }
        assert len(set(rewards.values())) == 1
        assert all(terminations.values()) != all(truncations.values())


@pytest.mark.parametrize("outcome,reward,terminated,truncated", [
    ("win", 1.0, True, False),
    ("partial", 0.5, True, False),
    ("loss", 0.0, True, False),
    ("timeout", 0.0, False, True),
])
def test_shared_terminal_reward_and_end_flags(outcome, reward, terminated, truncated):
    def wire(tick):
        return {
            "tick": tick,
            "self_state": {"position": {"x": 0.0, "y": 0.0}, "energy": 100.0},
            "base_status": {"integrity": 1.0},
            "visible_resources": [],
        }

    class FakeBinding:
        agent_ids = (0, 1)

        def reset(self, config, seed):
            return Transition(1, {0: wire(1), 1: wire(1)}, False, None)

        def step(self, commands):
            assert commands == {0: "Noop", 1: "Noop"}
            return Transition(2, {0: wire(2), 1: wire(2)}, True,
                              {"outcome": outcome, "survival_ticks": 2})

        def close(self):
            pass

    env = ThawParallelEnv("level0_12x")
    env._binding = FakeBinding()
    env.reset(seed=1)
    obs, rewards, terminations, truncations, infos = env.step({
        agent: _action() for agent in env.agents
    })
    assert set(obs) == set(env.possible_agents)
    assert set(rewards.values()) == {reward}
    assert set(terminations.values()) == {terminated}
    assert set(truncations.values()) == {truncated}
    assert all(info["team_result"]["outcome"] == outcome for info in infos.values())
    assert env.agents == []
    assert env.step({}) == ({}, {}, {}, {}, {})
    env.close()


def test_rejects_clock_options_and_incomplete_action_batches_before_send():
    env = ThawParallelEnv("level0_12x")
    with pytest.raises(ValueError, match="clock options"):
        env.reset(seed=1, options={"clock_mode": "realtime"})
    with pytest.raises(RuntimeError, match="reset must be called"):
        env.step({})
    env.close()


@pytest.mark.parametrize("failure", ["reset_projection", "step_projection",
                                     "terminal_outcome"])
def test_projection_or_result_failure_closes_binding(failure):
    def wire(tick, *, valid=True):
        row = {"tick": tick, "self_state": {"position": {"x": 0.0, "y": 0.0},
                                             "energy": 100.0},
               "visible_resources": []}
        if valid:
            row["base_status"] = {"integrity": 1.0}
        return row

    class FakeBinding:
        agent_ids = (0, 1)

        def __init__(self):
            self.closed = 0

        def reset(self, _config, _seed):
            valid = failure != "reset_projection"
            return Transition(1, {0: wire(1, valid=valid), 1: wire(1)},
                              False, None)

        def step(self, _commands):
            valid = failure != "step_projection"
            terminal = failure == "terminal_outcome"
            return Transition(2, {0: wire(2, valid=valid), 1: wire(2)},
                              terminal, {"outcome": "invalid"} if terminal else None)

        def close(self):
            self.closed += 1

    env = ThawParallelEnv("level0_12x")
    fake = FakeBinding()
    env._binding = fake
    if failure == "reset_projection":
        with pytest.raises(KeyError, match="base_status"):
            env.reset(seed=1)
    else:
        env.reset(seed=1)
        with pytest.raises(KeyError if failure == "step_projection" else RuntimeError):
            env.step({agent: _action() for agent in env.agents})
    assert fake.closed == 1
    assert env.agents == []
    assert env._started is False


@requires_sim
def test_multi_tick_parallel_adapters_pass_official_checker():
    parallel_api_test(ThawParallelEnv("level0_1x", ticks_per_step=4), num_cycles=4)
    parallel_api_test(ThawNumericParallelEnv("level0_1x", ticks_per_step=4),
                      num_cycles=4)
    with ThawParallelEnv("level0_1x", ticks_per_step=4) as env:
        assert env.ticks_per_step == 4
        env.reset(seed=7)
        observations, _, _, _, infos = env.step({
            agent: _action() for agent in env.possible_agents
        })
        assert {int(row["tick"]) for row in observations.values()} == {5}
        assert {info["tick"] for info in infos.values()} == {5}
