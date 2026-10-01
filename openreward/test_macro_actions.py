"""Free tests for the filtered-view supply-trip macro."""

from __future__ import annotations

import pytest
import toml

from openreward import sim_manager
from openreward.macro_actions import (
    MACRO_VERSION, BuildRelay, CancelOrder, MaintainSubsystem, RepeatGather,
    RepeatDeposit, RepeatProcess, RepeatStoreRaw, RepeatTakeRaw, SupplyTrip,
    ThawMacroEpisode, _DepositOrder, _GatherOrder, _MaterialWork, _ProcessOrder,
    _StoreRawOrder, _TakeRawOrder,
    _nearest_visible_node,
)
from openreward.python_api import ThawMultiSeat


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout"
)


def test_selects_only_visible_accessible_matching_node():
    obs = {
        "self_state": {"position": {"x": 0, "y": 0}},
        "visible_resources": [
            {"node_id": 1, "zone_id": 1, "resource_type": "CryoCrystal",
             "accessible": False, "estimated_quantity": 20,
             "position": {"x": 1, "y": 1}},
            {"node_id": 2, "zone_id": 2, "resource_type": "CryoCrystal",
             "accessible": True, "estimated_quantity": 20,
             "position": {"x": 10, "y": 0}},
            {"node_id": 3, "zone_id": 3, "resource_type": "GeothermalOre",
             "accessible": True, "estimated_quantity": 20,
             "position": {"x": 2, "y": 0}},
        ],
    }
    assert _nearest_visible_node(obs, "CryoCrystal")["node_id"] == 2
    assert _nearest_visible_node(obs, ("GeothermalOre", "CryoCrystal"))["node_id"] == 3
    assert _nearest_visible_node({**obs, "visible_resources": []}, "CryoCrystal") is None


def test_repeat_gather_stops_when_prior_gather_fails():
    order = _GatherOrder(node_id=4, started_tick=1, pending="gather", issued_tick=2)
    obs = {"last_action_outcome": {
        "outcome_tick": 3, "action_submitted": {"action_type": "gather"},
        "result": "failed_precondition",
    }}
    assert ThawMacroEpisode._next_gather_action(order, obs, 3, None) is None
    assert order.failure == "gather_failed_precondition"


def test_repeat_process_uses_only_offered_raw_slots_and_stops_on_lost_offer():
    order = _ProcessOrder(station_id=7, started_tick=1)
    obs = {"self_state": {"inventory": [
        {"slot_index": 0, "item_type": "GeothermalOre"},
        {"slot_index": 1, "item_type": "CryoCrystal"},
        {"slot_index": 2, "item_type": "HeatCell"},
    ]}, "available_actions": {"can_process": [
        {"station_id": 7, "processable_inventory_slots": [1]},
        {"station_id": 8, "processable_inventory_slots": [0]},
    ]}}
    assert ThawMacroEpisode._next_process_action(order, obs, 2, None) == {
        "Process": {"input_slot": 1, "station": 7}}
    assert order.pending == "process"
    obs["last_action_outcome"] = {"outcome_tick": 3,
                                  "action_submitted": {"action_type": "process"},
                                  "result": "failed_precondition"}
    assert ThawMacroEpisode._next_process_action(order, obs, 3, None) is None
    assert order.failure == "process_failed_precondition"

    lost = _ProcessOrder(station_id=7, started_tick=1)
    obs["available_actions"]["can_process"] = []
    assert ThawMacroEpisode._next_process_action(lost, obs, 3, None) is None
    assert lost.failure == "station_unavailable"


def test_repeat_deposit_uses_only_offered_good_slots_and_stops_on_failure():
    order = _DepositOrder(target_id=7, started_tick=1)
    obs = {"self_state": {"inventory": [
        {"slot_index": 0, "item_type": "HeatCell"},
        {"slot_index": 1, "item_type": "FuelRod"},
        {"slot_index": 2, "item_type": "GeothermalOre"},
    ]}, "available_actions": {"can_deposit": [
        {"target_id": 7, "depositable_inventory_slots": [1, 2]},
        {"target_id": 8, "depositable_inventory_slots": [0]},
    ]}}
    assert ThawMacroEpisode._next_deposit_action(order, obs, 2, None) == {
        "Deposit": {"target": 7, "slot": 1}}
    assert order.pending == "deposit"
    obs["last_action_outcome"] = {"outcome_tick": 3,
                                  "action_submitted": {"action_type": "deposit"},
                                  "result": "failed_precondition"}
    assert ThawMacroEpisode._next_deposit_action(order, obs, 3, None) is None
    assert order.failure == "deposit_failed_precondition"

    lost = _DepositOrder(target_id=7, started_tick=1)
    obs["available_actions"]["can_deposit"] = []
    assert ThawMacroEpisode._next_deposit_action(lost, obs, 3, None) is None
    assert lost.failure == "target_unavailable"

    exhausted = _DepositOrder(target_id=7, started_tick=1)
    obs["self_state"]["inventory"] = [{"slot_index": 0,
                                         "item_type": "GeothermalOre"}]
    assert ThawMacroEpisode._next_deposit_action(exhausted, obs, 3, None) is None
    assert exhausted.phase == "done"

    accepted_only = _DepositOrder(target_id=7, started_tick=1,
                                  accepted_goods=("HeatCell",))
    obs["self_state"]["inventory"] = [{"slot_index": 1,
                                         "item_type": "FuelRod"}]
    assert ThawMacroEpisode._next_deposit_action(accepted_only, obs, 3, None) is None
    assert accepted_only.phase == "done"


def test_repeat_store_raw_uses_only_offered_slots_and_stops_on_limits():
    order = _StoreRawOrder(started_tick=1, unit_capacity=None)
    obs = {"self_state": {"inventory": [
        {"slot_index": 0, "item_type": "GeothermalOre"},
        {"slot_index": 1, "item_type": "CryoCrystal"},
        {"slot_index": 2, "item_type": "HeatCell"},
    ]}, "raw_cache": {"slots": [
        {"slot_index": 0, "item_type": None, "quantity": 0},
        {"slot_index": 1, "item_type": None, "quantity": 0},
    ]}, "available_actions": {"can_store_raw": [1]}}
    assert ThawMacroEpisode._next_store_raw_action(order, obs, 2, None) == {
        "StoreRaw": {"slot": 1}}
    assert order.pending == "store_raw"
    obs["last_action_outcome"] = {"outcome_tick": 3,
                                  "action_submitted": {"action_type": "store_raw"},
                                  "result": "failed_precondition"}
    assert ThawMacroEpisode._next_store_raw_action(order, obs, 3, None) is None
    assert order.failure == "store_raw_failed_precondition"

    full = _StoreRawOrder(started_tick=1, unit_capacity=None)
    obs["raw_cache"]["slots"] = [
        {"slot_index": 0, "item_type": "CryoCrystal", "quantity": 1}]
    obs["available_actions"]["can_store_raw"] = []
    assert ThawMacroEpisode._next_store_raw_action(full, obs, 3, None) is None
    assert (full.phase, full.completion_reason) == ("done", "cache_full")

    unit_limited = _StoreRawOrder(started_tick=1, unit_capacity=1)
    obs["raw_cache"]["slots"].append(
        {"slot_index": 1, "item_type": None, "quantity": 0})
    assert ThawMacroEpisode._next_store_raw_action(unit_limited, obs, 3, None) is None
    assert (unit_limited.phase, unit_limited.completion_reason) == ("done", "cache_full")

    lost = _StoreRawOrder(started_tick=1, unit_capacity=None)
    obs["raw_cache"]["slots"][0]["item_type"] = None
    obs["raw_cache"]["slots"][0]["quantity"] = 0
    assert ThawMacroEpisode._next_store_raw_action(lost, obs, 3, None) is None
    assert lost.failure == "store_unavailable"


def test_repeat_take_raw_uses_only_offered_slots_and_stops_on_limits():
    order = _TakeRawOrder(started_tick=1)
    obs = {"self_state": {"inventory": [
        {"slot_index": 0, "item_type": None},
        {"slot_index": 1, "item_type": None},
    ]}, "raw_cache": {"slots": [
        {"slot_index": 0, "item_type": "GeothermalOre", "quantity": 1},
        {"slot_index": 1, "item_type": "CryoCrystal", "quantity": 1},
    ]}, "available_actions": {"can_take_raw": [1]}}
    assert ThawMacroEpisode._next_take_raw_action(order, obs, 2, None) == {
        "TakeRaw": {"cache_slot": 1}}
    assert order.pending == "take_raw"
    obs["last_action_outcome"] = {"outcome_tick": 3,
                                  "action_submitted": {"action_type": "take_raw"},
                                  "result": "failed_precondition"}
    assert ThawMacroEpisode._next_take_raw_action(order, obs, 3, None) is None
    assert order.failure == "take_raw_failed_precondition"

    full = _TakeRawOrder(started_tick=1)
    obs["self_state"]["inventory"] = [
        {"slot_index": 0, "item_type": "FuelRod"}]
    assert ThawMacroEpisode._next_take_raw_action(full, obs, 3, None) is None
    assert (full.phase, full.completion_reason) == ("done", "inventory_full")

    empty = _TakeRawOrder(started_tick=1)
    obs["self_state"]["inventory"][0]["item_type"] = None
    obs["raw_cache"]["slots"] = []
    assert ThawMacroEpisode._next_take_raw_action(empty, obs, 3, None) is None
    assert (empty.phase, empty.completion_reason) == ("done", "cache_empty")

    lost = _TakeRawOrder(started_tick=1)
    obs["raw_cache"]["slots"] = [
        {"slot_index": 0, "item_type": "GeothermalOre", "quantity": 1}]
    obs["available_actions"]["can_take_raw"] = []
    assert ThawMacroEpisode._next_take_raw_action(lost, obs, 3, None) is None
    assert lost.failure == "take_unavailable"


@pytest.mark.parametrize("receiver_slots,expected_commands,reason", [
    (1, [], "inventory_full"),
    (3, [{"TakeRaw": {"cache_slot": 1}}], "cache_empty"),
])
@requires_sim
def test_repeat_take_raw_handoff_cancel_restore_and_exact_replay(
        tmp_path, receiver_slots, expected_commands, reason):
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 45
    config["agents"]["spawn_zone"] = 1
    config["agents"]["inventory_slots_by_agent"] = [2, receiver_slots]
    config["outpost"].update(zone_id=1, position=zone["position"],
                             raw_cache_slots=2)
    config["params"]["gather_duration"] = 2
    config["resources"] = [config["resources"][0]]
    path = tmp_path / "repeat_take_raw.toml"
    path.write_text(toml.dumps(config))

    schedule = []

    def record(turn):
        schedule.append((turn.tick, turn.dispatched, turn.observations))
        return turn

    with ThawMacroEpisode() as env:
        initial = env.reset(str(path), seed=42)
        denied = record(env.step({1: RepeatTakeRaw()}))
        assert denied.events == ({"seat": 1, "status": "failed",
                                  "reason": "take_not_offered"},)
        node = initial.observations[0]["available_actions"]["can_gather"][0]["node_id"]
        for _ in range(2):
            turn = record(env.step({0: {"Gather": {"resource_node": node}}}))
            for _ in range(5):
                outcome = turn.observations[0]["last_action_outcome"]
                if outcome["result"] == "success":
                    break
                assert outcome["result"] in {"started", "pending"}, outcome
                turn = record(env.step())
            else:
                pytest.fail("raw Gather did not complete")
        stored = record(env.step({0: RepeatStoreRaw()}))
        assert stored.dispatched == {0: {"StoreRaw": {"slot": 0}}}
        for _ in range(5):
            if any(event.get("order") == "repeat_store_raw"
                   and event["status"] == "completed" for event in stored.events):
                break
            stored = record(env.step())
        else:
            pytest.fail("source scientist did not fill shared cache")
        assert [slot["item_type"] for slot in stored.observations[1]
                ["raw_cache"]["slots"]] == ["GeothermalOre", "GeothermalOre"]
        assert stored.observations[1]["available_actions"]["can_take_raw"] == [0, 1]
        assert stored.observations[0]["available_actions"].get("can_take_raw", []) == [0, 1]

        started = record(env.step({1: RepeatTakeRaw()}))
        assert started.dispatched == {1: {"TakeRaw": {"cache_slot": 0}}}
        assert started.active[1]["order"] == "repeat_take_raw"
        saved = env.save_snapshot()
        canceled = env.step({1: CancelOrder()})
        assert canceled.dispatched == {1: "Noop"}
        assert canceled.events == ({"seat": 1, "status": "canceled"},)
        assert canceled.active == {}

        restored = env.restore_snapshot(saved)
        assert restored.observations == saved.team.observations
        assert restored.active[1]["pending"] == "take_raw"
        continuation = []
        for _ in range(5):
            turn = env.step()
            continuation.append((turn.tick, turn.dispatched, turn.observations,
                                 turn.events, turn.active))
            if any(event.get("order") == "repeat_take_raw"
                   and event["status"] == "completed" for event in turn.events):
                break
        else:
            pytest.fail("standing TakeRaw did not stop")
        assert [row[1][1] for row in continuation if 1 in row[1]] == expected_commands
        assert continuation[-1][3] == ({"seat": 1, "status": "completed",
                                        "order": "repeat_take_raw", "reason": reason},)
        assert continuation[-1][4] == {}
        assert sum(slot["item_type"] is not None for slot in turn.observations[1]
                   ["self_state"]["inventory"]) == min(2, receiver_slots)
        assert sum(slot["item_type"] is not None for slot in turn.observations[1]
                   ["raw_cache"]["slots"]) == 2 - min(2, receiver_slots)
        assert env.restore_snapshot(saved).active[1]["pending"] == "take_raw"
        replayed = []
        for _ in continuation:
            turn = env.step()
            replayed.append((turn.tick, turn.dispatched, turn.observations,
                             turn.events, turn.active))
        assert replayed == continuation

    with ThawMultiSeat() as direct:
        direct.reset(str(path), seed=42)
        for tick, commands, observations in schedule + [
                (tick, commands, observations)
                for tick, commands, observations, _, _ in continuation]:
            state = direct.step(commands)
            assert state.tick == tick
            assert state.observations == observations


@pytest.mark.parametrize("cache_slots,unit_capacity,expected_commands,reason", [
    (2, None, [{"StoreRaw": {"slot": 1}}], "no_eligible_raw_slot"),
    (1, None, [], "cache_full"),
    (2, 1, [], "cache_full"),
])
@requires_sim
def test_repeat_store_raw_batches_or_stops_at_cache_capacity_and_replays(
        tmp_path, cache_slots, unit_capacity, expected_commands, reason):
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 40
    config["agents"]["spawn_zone"] = 1
    config["agents"]["inventory_slots_by_agent"] = [2, 2]
    config["outpost"].update(zone_id=1, position=zone["position"],
                             raw_cache_slots=cache_slots)
    if unit_capacity is not None:
        config["outpost"]["raw_cache_unit_capacity"] = unit_capacity
    config["params"]["gather_duration"] = 2
    config["resources"] = [config["resources"][0]]
    path = tmp_path / "repeat_store_raw.toml"
    path.write_text(toml.dumps(config))

    schedule = []

    def record(turn):
        schedule.append((turn.tick, turn.dispatched, turn.observations))
        return turn

    with ThawMacroEpisode() as env:
        initial = env.reset(str(path), seed=42)
        denied = record(env.step({1: RepeatStoreRaw()}))
        assert denied.events == ({"seat": 1, "status": "failed",
                                  "reason": "store_not_offered"},)
        node = initial.observations[0]["available_actions"]["can_gather"][0]["node_id"]
        for _ in range(2):
            turn = record(env.step({0: {"Gather": {"resource_node": node}}}))
            for _ in range(5):
                outcome = turn.observations[0]["last_action_outcome"]
                if outcome["result"] == "success":
                    break
                assert outcome["result"] in {"started", "pending"}, outcome
                turn = record(env.step())
            else:
                pytest.fail("raw Gather did not complete")
        assert [slot["item_type"] for slot in turn.observations[0]
                ["self_state"]["inventory"]] == ["GeothermalOre", "GeothermalOre"]
        assert turn.observations[0]["available_actions"]["can_store_raw"] == [0, 1]
        assert turn.observations[1]["available_actions"].get("can_store_raw", []) == []

        started = record(env.step({0: RepeatStoreRaw()}))
        assert started.dispatched == {0: {"StoreRaw": {"slot": 0}}}
        assert started.active[0]["order"] == "repeat_store_raw"
        saved = env.save_snapshot()
        canceled = env.step({0: CancelOrder()})
        assert canceled.dispatched == {0: "Noop"}
        assert canceled.events == ({"seat": 0, "status": "canceled"},)
        assert canceled.active == {}

        restored = env.restore_snapshot(saved)
        assert restored.observations == saved.team.observations
        assert restored.active[0]["pending"] == "store_raw"
        continuation = []
        for _ in range(5):
            turn = env.step()
            continuation.append((turn.tick, turn.dispatched, turn.observations,
                                 turn.events, turn.active))
            if any(event.get("order") == "repeat_store_raw"
                   and event["status"] == "completed" for event in turn.events):
                break
        else:
            pytest.fail("standing StoreRaw did not stop")
        assert [row[1][0] for row in continuation if 0 in row[1]] == expected_commands
        assert continuation[-1][3] == ({"seat": 0, "status": "completed",
                                        "order": "repeat_store_raw", "reason": reason},)
        assert continuation[-1][4] == {}
        remaining_raw = sum(slot["item_type"] is not None for slot in
                            turn.observations[0]["self_state"]["inventory"])
        if unit_capacity is None:
            assert remaining_raw == 2 - cache_slots
        else:
            assert remaining_raw >= 1
        assert sum(slot["item_type"] is not None for slot in turn.observations[0]
                   ["raw_cache"]["slots"]) == (1 if unit_capacity else cache_slots)
        assert env.restore_snapshot(saved).active[0]["pending"] == "store_raw"
        replayed = []
        for _ in continuation:
            turn = env.step()
            replayed.append((turn.tick, turn.dispatched, turn.observations,
                             turn.events, turn.active))
        assert replayed == continuation

    with ThawMultiSeat() as direct:
        direct.reset(str(path), seed=42)
        for tick, commands, observations in schedule + [
                (tick, commands, observations)
                for tick, commands, observations, _, _ in continuation]:
            state = direct.step(commands)
            assert state.tick == tick
            assert state.observations == observations


@requires_sim
def test_repeat_deposit_two_slots_cancel_restore_and_exact_replay(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 45
    config["agents"]["spawn_zone"] = 1
    config["agents"]["inventory_slots_by_agent"] = [2, 2]
    config["outpost"].update(zone_id=1, position=zone["position"])
    config["params"].update(gather_duration=2, process_duration=3)
    config["resources"] = [config["resources"][0]]
    path = tmp_path / "repeat_deposit.toml"
    path.write_text(toml.dumps(config))

    schedule = []

    def record(turn):
        schedule.append((turn.tick, turn.dispatched, turn.observations))
        return turn

    with ThawMacroEpisode() as env:
        initial = env.reset(str(path), seed=42)
        with pytest.raises(ValueError, match="nonnegative integer"):
            env.step({0: RepeatDeposit(True)})
        denied = record(env.step({0: RepeatDeposit(0)}))
        assert denied.events[0]["reason"] == "target_not_offered"
        node = initial.observations[0]["available_actions"]["can_gather"][0]["node_id"]
        for _ in range(2):
            turn = record(env.step({0: {"Gather": {"resource_node": node}}}))
            for _ in range(5):
                outcome = turn.observations[0]["last_action_outcome"]
                if outcome["result"] == "success":
                    break
                assert outcome["result"] in {"started", "pending"}, outcome
                turn = record(env.step())
            else:
                pytest.fail("raw Gather did not complete")
        for slot in range(2):
            turn = record(env.step({0: {"Process": {"input_slot": slot, "station": 0}}}))
            for _ in range(6):
                outcome = turn.observations[0]["last_action_outcome"]
                if outcome["result"] == "success":
                    break
                assert outcome["result"] in {"started", "pending"}, outcome
                turn = record(env.step())
            else:
                pytest.fail("raw Process did not complete")
        own = turn.observations[0]
        assert [slot["item_type"] for slot in own["self_state"]["inventory"]] == [
            "HeatCell", "HeatCell"]
        assert own["available_actions"]["can_deposit"][0][
            "depositable_inventory_slots"] == [0, 1]
        assert turn.observations[1]["available_actions"]["can_deposit"] == []

        denied = record(env.step({1: RepeatDeposit(0)}))
        assert denied.events == ({"seat": 1, "status": "failed",
                                  "reason": "target_not_offered"},)
        started = record(env.step({0: RepeatDeposit(0)}))
        assert started.dispatched == {0: {"Deposit": {"target": 0, "slot": 0}}}
        assert started.active[0]["order"] == "repeat_deposit"
        saved = env.save_snapshot()
        canceled = env.step({0: CancelOrder()})
        assert canceled.dispatched == {0: "Noop"}
        assert canceled.events == ({"seat": 0, "status": "canceled"},)
        assert canceled.active == {}

        restored = env.restore_snapshot(saved)
        assert restored.observations == saved.team.observations
        assert restored.active[0]["target_id"] == 0
        continuation = []
        for _ in range(8):
            turn = env.step()
            continuation.append((turn.tick, turn.dispatched, turn.observations,
                                 turn.events, turn.active))
            if any(event.get("order") == "repeat_deposit"
                   and event["status"] == "completed" for event in turn.events):
                break
        else:
            pytest.fail("standing Deposit did not finish two good slots")
        assert [row[1][0] for row in continuation if 0 in row[1]] == [
            {"Deposit": {"target": 0, "slot": 1}}]
        assert continuation[-1][3] == ({"seat": 0, "status": "completed",
                                        "order": "repeat_deposit",
                                        "reason": "no_eligible_good_slot"},)
        assert continuation[-1][4] == {}
        assert all(slot["item_type"] is None for slot in turn.observations[0]
                   ["self_state"]["inventory"])
        assert env.restore_snapshot(saved).active[0]["pending"] == "deposit"
        replayed = []
        for _ in continuation:
            turn = env.step()
            replayed.append((turn.tick, turn.dispatched, turn.observations,
                             turn.events, turn.active))
        assert replayed == continuation

    with ThawMultiSeat() as direct:
        direct.reset(str(path), seed=42)
        for tick, commands, observations in schedule + [
                (tick, commands, observations)
                for tick, commands, observations, _, _ in continuation]:
            state = direct.step(commands)
            assert state.tick == tick
            assert state.observations == observations


@requires_sim
def test_repeat_process_two_slots_cancel_restore_and_exact_replay(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 40
    config["agents"]["spawn_zone"] = 1
    config["agents"]["inventory_slots_by_agent"] = [2, 2]
    config["outpost"].update(zone_id=1, position=zone["position"])
    config["params"].update(gather_duration=2, process_duration=3)
    config["resources"] = [config["resources"][0]]
    path = tmp_path / "repeat_process.toml"
    path.write_text(toml.dumps(config))

    schedule = []

    def record(turn):
        schedule.append((turn.tick, turn.dispatched, turn.observations))
        return turn

    with ThawMacroEpisode() as env:
        initial = env.reset(str(path), seed=42)
        with pytest.raises(ValueError, match="nonnegative integer"):
            env.step({0: RepeatProcess(True)})
        denied = record(env.step({0: RepeatProcess(0)}))
        assert denied.events[0]["reason"] == "station_not_offered"
        node = initial.observations[0]["available_actions"]["can_gather"][0]["node_id"]
        for _ in range(2):
            turn = record(env.step({0: {"Gather": {"resource_node": node}}}))
            for _ in range(5):
                outcome = turn.observations[0]["last_action_outcome"]
                if outcome["result"] == "success":
                    break
                assert outcome["result"] in {"started", "pending"}, outcome
                turn = record(env.step())
            else:
                pytest.fail("raw Gather did not complete")
        own = turn.observations[0]
        assert [slot["item_type"] for slot in own["self_state"]["inventory"]] == [
            "GeothermalOre", "GeothermalOre"]
        assert own["available_actions"]["can_process"][0][
            "processable_inventory_slots"] == [0, 1]
        assert turn.observations[1]["available_actions"]["can_process"] == []

        denied = record(env.step({1: RepeatProcess(0)}))
        assert denied.events == ({"seat": 1, "status": "failed",
                                  "reason": "station_not_offered"},)
        started = record(env.step({0: RepeatProcess(0)}))
        assert started.dispatched == {0: {"Process": {"input_slot": 0, "station": 0}}}
        assert started.active[0]["order"] == "repeat_process"
        saved = env.save_snapshot()
        canceled = env.step({0: CancelOrder()})
        assert canceled.dispatched == {0: "Noop"}
        assert canceled.events == ({"seat": 0, "status": "canceled"},)
        assert canceled.active == {}

        restored = env.restore_snapshot(saved)
        assert restored.observations == saved.team.observations
        assert restored.active[0]["station_id"] == 0
        continuation = []
        for _ in range(12):
            turn = env.step()
            continuation.append((turn.tick, turn.dispatched, turn.observations,
                                 turn.events, turn.active))
            if any(event.get("order") == "repeat_process"
                   and event["status"] == "completed" for event in turn.events):
                break
        else:
            pytest.fail("standing Process did not finish two raw slots")
        assert [row[1][0] for row in continuation if 0 in row[1]] == [
            {"Process": {"input_slot": 1, "station": 0}}]
        assert continuation[-1][3] == ({"seat": 0, "status": "completed",
                                        "order": "repeat_process",
                                        "reason": "no_eligible_raw_slot"},)
        assert continuation[-1][4] == {}
        assert [slot["item_type"] for slot in turn.observations[0]
                ["self_state"]["inventory"]] == ["HeatCell", "HeatCell"]
        assert env.restore_snapshot(saved).active[0]["pending"] == "process"
        replayed = []
        for _ in continuation:
            turn = env.step()
            replayed.append((turn.tick, turn.dispatched, turn.observations,
                             turn.events, turn.active))
        assert replayed == continuation

    with ThawMultiSeat() as direct:
        direct.reset(str(path), seed=42)
        for tick, commands, observations in schedule + [
                (tick, commands, observations)
                for tick, commands, observations, _, _ in continuation]:
            state = direct.step(commands)
            assert state.tick == tick
            assert state.observations == observations


@requires_sim
def test_repeat_gather_depletes_and_replays_after_snapshot(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 30
    config["agents"]["spawn_zone"] = 1
    config["outpost"].update(zone_id=1, position=zone["position"])
    config["params"]["gather_duration"] = 2
    config["resources"] = [config["resources"][0]]
    config["resources"][0].update(quantity_max=15.0, regen_rate=0.0)
    path = tmp_path / "repeat_gather.toml"
    path.write_text(toml.dumps(config))

    with ThawMacroEpisode() as env:
        initial = env.reset(str(path), seed=42)
        node_id = initial.observations[0]["available_actions"]["can_gather"][0]["node_id"]
        assert "global_state" not in initial.observations[0]
        started = env.step({0: RepeatGather(node_id)})
        assert started.dispatched == {0: {"Gather": {"resource_node": node_id}}}
        assert started.active[0]["order"] == "repeat_gather"
        saved = env.save_snapshot()

        def continuation():
            rows = []
            for _ in range(10):
                turn = env.step()
                rows.append((turn.tick, turn.dispatched, turn.events,
                             turn.active, turn.observations))
                if any(event.get("reason") == "node_depleted" for event in turn.events):
                    break
            else:
                pytest.fail("standing Gather did not stop on node depletion")
            return rows

        first = continuation()
        assert [command[0] for _, command, _, _, _ in first if 0 in command] == [
            {"Gather": {"resource_node": node_id}}] * 2
        assert first[-1][2] == ({"seat": 0, "status": "completed",
                                 "order": "repeat_gather", "reason": "node_depleted"},)
        assert first[-1][3] == {}
        restored = env.restore_snapshot(saved)
        assert restored.tick == saved.team.tick
        assert restored.observations == saved.team.observations
        assert restored.active[0]["order"] == "repeat_gather"
        assert continuation() == first

    with ThawMultiSeat() as direct:
        direct.reset(str(path), seed=42)
        direct.step(started.dispatched)
        for tick, commands, _, _, observations in first:
            replay = direct.step(commands)
            assert replay.tick == tick
            assert replay.observations == observations


@requires_sim
def test_repeat_gather_requires_own_offer_and_cancels_in_flight(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["agents"]["spawn_zone"] = 1
    config["params"]["gather_duration"] = 4
    path = tmp_path / "repeat_gather_cancel.toml"
    path.write_text(toml.dumps(config))

    with ThawMacroEpisode() as env:
        initial = env.reset("fog_r60_1x", seed=7)
        assert initial.observations[0]["visible_resources"] == []
        hidden = env.step({0: RepeatGather(0)})
        assert hidden.dispatched == {} and hidden.active == {}
        assert hidden.events[0]["reason"] == "node_not_visible_or_reachable"

        initial = env.reset(str(path), seed=7)
        offered = initial.observations[0]["available_actions"]["can_gather"]
        node_id = offered[0]["node_id"]
        with pytest.raises(ValueError, match="nonnegative integer"):
            env.step({0: RepeatGather(True)})
        started = env.step({0: RepeatGather(node_id)})
        assert started.active[0]["order"] == "repeat_gather"
        assert started.active[0]["pending"] == "gather"
        canceled = env.step({0: CancelOrder()})
        assert canceled.dispatched == {0: "Noop"}
        assert canceled.events == ({"seat": 0, "status": "canceled"},)
        assert canceled.active == {}
        assert env.step().dispatched == {}

        env.reset(str(path), seed=7)
        env.step({0: RepeatGather(node_id)})
        overridden = env.step({0: "Noop"})
        assert overridden.events == ({"seat": 0, "status": "interrupted"},)
        assert overridden.dispatched == {0: "Noop"}
        assert overridden.active == {}
        assert env.step().dispatched == {}

        env.reset(str(path), seed=7)
        assert env.step().active == {}

        initial = env.reset(str(path), seed=7)
        other_node = initial.observations[1]["available_actions"]["can_gather"][0]["node_id"]
        both = env.step({0: RepeatGather(node_id), 1: RepeatGather(other_node)})
        assert set(both.active) == {0, 1}
        one_canceled = env.step({0: CancelOrder()})
        assert one_canceled.dispatched == {0: "Noop"}
        assert set(one_canceled.active) == {1}


@requires_sim
def test_supply_trip_completes_and_atomic_schedule_replays_exactly():
    schedule = []
    with ThawMacroEpisode() as env:
        state = env.reset("level0_1x", seed=7)
        assert env.macro_version == MACRO_VERSION == 1
        assert state.tick == 1
        assert "global_state" not in state.observations[0]
        outpost = env._binding.outpost_location
        outpost["position"]["x"] = 999
        assert env._binding.outpost_location["position"]["x"] == 0
        initial_power = state.observations[0]["base_status"]["power"]["buffer"]
        for index in range(1000):
            state = env.step({0: SupplyTrip("power")} if index == 0 else None)
            assert state.tick == index + 2
            assert all(obs["tick"] == state.tick for obs in state.observations.values())
            schedule.append((state.tick, state.dispatched, state.observations))
            if any(event["status"] == "completed" for event in state.events):
                break
            assert not state.terminated
        else:
            pytest.fail("supply trip did not complete")
        assert state.tick < 1000
        assert state.active == {}
        assert state.observations[0]["base_status"]["power"]["buffer"] > initial_power
        assert all(slot["item_type"] is None
                   for slot in state.observations[0]["self_state"]["inventory"])

    actions = [next(iter(commands[0])) for _, commands, _ in schedule if 0 in commands]
    assert actions == (["Move"] + ["Gather"] * 4 + ["Move"]
                       + ["Process"] * 4 + ["Deposit"] * 4)
    with ThawMultiSeat() as replay:
        replay.reset("level0_1x", seed=7)
        for tick, commands, observations in schedule:
            direct = replay.step(commands)
            assert direct.tick == tick
            assert direct.observations == observations


@requires_sim
def test_hidden_node_is_not_selected_and_new_command_interrupts():
    with ThawMacroEpisode() as env:
        state = env.reset("fog_r60_1x", seed=7)
        assert state.observations[0]["visible_resources"] == []
        state = env.step({0: SupplyTrip("power")})
        assert state.dispatched == {}
        assert state.events == ({"seat": 0, "status": "failed",
                                 "reason": "no_visible_accessible_node"},)
        assert state.active == {}

    with ThawMacroEpisode() as env:
        env.reset("level0_1x", seed=7)
        started = env.step({0: SupplyTrip("power")})
        assert started.active[0]["phase"] == "outbound"
        interrupted = env.step({0: "Noop"})
        assert interrupted.events == ({"seat": 0, "status": "interrupted"},)
        assert interrupted.dispatched == {0: "Noop"}
        assert interrupted.active == {}
        with pytest.raises(ValueError, match="unsupported supply lane"):
            env.step({0: SupplyTrip("unknown")})
        assert env._binding._bridge.actions_sent == 2


@requires_sim
def test_relay_macro_builds_and_atomic_schedule_replays_exactly(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 30
    config["outpost"].update(zone_id=1, position=zone["position"])
    config["agents"]["spawn_zone"] = 1
    config["params"].update(gather_duration=2, process_duration=2,
                            build_duration_comm_relay=2)
    path = tmp_path / "relay_macro.toml"
    path.write_text(toml.dumps(config))

    schedule = []
    with ThawMacroEpisode(max_macro_ticks=25) as env:
        state = env.reset(str(path), seed=42)
        assert "global_state" not in state.observations[0]
        for index in range(25):
            state = env.step({0: BuildRelay()} if index == 0 else None)
            schedule.append((state.tick, state.dispatched, state.observations))
            assert all(view["tick"] == state.tick for view in state.observations.values())
            if {"seat": 0, "status": "completed", "macro": "build_relay"} in state.events:
                break
            assert not state.terminated
            assert not any(event["status"] == "failed" for event in state.events)
        else:
            pytest.fail("relay build did not complete")
        assert state.active == {}
        assert any(row["structure_type"] == "CommRelay"
                   for row in state.observations[0]["visible_structures"])

    actions = [next(iter(commands[0])) for _, commands, _ in schedule if 0 in commands]
    assert actions == ["Gather", "Process", "Build"]
    with ThawMultiSeat() as replay:
        replay.reset(str(path), seed=42)
        for tick, commands, observations in schedule:
            direct = replay.step(commands)
            assert direct.tick == tick
            assert direct.observations == observations


@requires_sim
def test_relay_macro_rejects_hidden_raw_and_can_be_interrupted():
    with ThawMacroEpisode() as env:
        state = env.reset("fog_r60_1x", seed=7)
        assert state.observations[0]["visible_resources"] == []
        state = env.step({0: BuildRelay()})
        assert state.dispatched == {}
        assert state.events == ({"seat": 0, "status": "failed",
                                 "reason": "no_visible_accessible_raw_node"},)
        assert state.active == {}

    with ThawMacroEpisode() as env:
        env.reset("level0_1x", seed=7)
        started = env.step({0: BuildRelay()})
        assert started.active[0]["macro"] == "build_relay"
        stopped = env.step({0: "Noop"})
        assert stopped.events == ({"seat": 0, "status": "interrupted"},)
        assert stopped.dispatched == {0: "Noop"}
        assert stopped.active == {}


def test_relay_macro_reports_missing_build_offer():
    trip = _MaterialWork(node_id=1, zone_id=1, node_position={"x": 0, "y": 0},
                         resource_type="GeothermalOre", started_tick=1,
                         phase="building")
    observation = {
        "self_state": {
            "inventory": [{"slot_index": 0, "item_type": "BuildingMaterial",
                           "quantity": 1}],
            "location": {"kind": "in_zone", "zone_id": 1},
            "position": {"x": 0, "y": 0},
        },
        "available_actions": {},
    }
    assert ThawMacroEpisode._next_material_action(
        trip, observation, tick=2, outpost={"zone_id": 1}) is None
    assert trip.failure == "relay_build_unavailable"
    trip.failure = None
    observation["available_actions"]["can_build"] = {
        "buildable": [{"structure_type": "CommRelay", "can_afford": True,
                       "unlocked": False}],
    }
    assert ThawMacroEpisode._next_material_action(
        trip, observation, tick=2, outpost={"zone_id": 1}) is None
    assert trip.failure == "relay_build_unavailable"
    trip.failure = None
    observation["available_actions"]["can_build"]["buildable"][0]["unlocked"] = True
    observation["available_actions"]["can_build"]["buildable"][0]["can_afford"] = False
    assert ThawMacroEpisode._next_material_action(
        trip, observation, tick=2, outpost={"zone_id": 1}) is None
    assert trip.failure == "relay_unaffordable"


@requires_sim
def test_maintenance_macro_restores_health_and_replays_atomic_schedule(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    zone = next(row for row in config["map"]["zones"] if row["zone_id"] == 1)
    config["max_ticks"] = 30
    config["outpost"].update(zone_id=1, position=zone["position"],
                             maintenance_enabled=True)
    config["outpost"]["thermal"].update(initial_buffer=0, drain_rate=0)
    config["outpost"]["power"]["drain_rate"] = 0
    config["outpost"]["biofilter"]["drain_rate"] = 0
    config["agents"]["spawn_zone"] = 1
    config["params"].update(gather_duration=2, process_duration=2,
                            repair_duration=2, tick_compression=60)
    path = tmp_path / "maintenance_macro.toml"
    path.write_text(toml.dumps(config))

    schedule = []
    with ThawMacroEpisode(max_macro_ticks=25) as env:
        state = env.reset(str(path), seed=42)
        initial_health = state.observations[0]["base_status"]["thermal"]["health"]
        assert initial_health < 100
        assert "global_state" not in state.observations[0]
        for index in range(25):
            state = env.step({0: MaintainSubsystem("Thermal")} if index == 0 else None)
            schedule.append((state.tick, state.dispatched, state.observations))
            assert all(view["tick"] == state.tick for view in state.observations.values())
            if {"seat": 0, "status": "completed", "macro": "maintain_subsystem",
                "subsystem": "Thermal"} in state.events:
                break
            assert not state.terminated
            assert not any(event["status"] == "failed" for event in state.events)
        else:
            pytest.fail("maintenance macro did not complete")
        assert state.active == {}
        repaired_health = state.observations[0]["base_status"]["thermal"]["health"]

    actions = [next(iter(commands[0])) for _, commands, _ in schedule if 0 in commands]
    assert actions == ["Gather", "Process", "Maintenance"]
    with ThawMultiSeat() as replay:
        replay.reset(str(path), seed=42)
        for tick, commands, observations in schedule:
            direct = replay.step(commands)
            assert direct.tick == tick
            assert direct.observations == observations
    with ThawMultiSeat() as control:
        passive = control.reset(str(path), seed=42)
        for _ in schedule:
            passive = control.step({0: "Noop"})
        control_health = passive.observations[0]["base_status"]["thermal"]["health"]
    assert repaired_health > control_health + 5
    with ThawMacroEpisode() as env:
        env.reset(str(path), seed=42)
        started = env.step({0: MaintainSubsystem("Thermal")})
        assert started.active[0]["macro"] == "maintain_subsystem"
        stopped = env.step({0: "Noop"})
        assert stopped.events == ({"seat": 0, "status": "interrupted"},)
        assert stopped.dispatched == {0: "Noop"}
        assert stopped.active == {}


def test_maintenance_macro_requires_visible_damage_and_offer():
    trip = _MaterialWork(node_id=1, zone_id=1, node_position={"x": 0, "y": 0},
                         resource_type="GeothermalOre", started_tick=1,
                         macro="maintain_subsystem", subsystem="Thermal",
                         phase="maintaining")
    observation = {
        "self_state": {
            "inventory": [{"slot_index": 0, "item_type": "BuildingMaterial",
                           "quantity": 1}],
            "location": {"kind": "in_zone", "zone_id": 1},
            "position": {"x": 0, "y": 0},
        },
        "available_actions": {"can_maintain": []},
    }
    assert ThawMacroEpisode._next_material_action(
        trip, observation, tick=2, outpost={"zone_id": 1}) is None
    assert trip.failure == "maintenance_unavailable"


@requires_sim
def test_maintenance_macro_rejects_hidden_raw_and_healthy_subsystem(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["outpost"]["maintenance_enabled"] = True
    config["outpost"]["thermal"].update(initial_buffer=0, drain_rate=0)
    path = tmp_path / "hidden_maintenance.toml"
    path.write_text(toml.dumps(config))
    with ThawMacroEpisode() as env:
        state = env.reset(str(path), seed=7)
        assert state.observations[0]["visible_resources"] == []
        state = env.step({0: MaintainSubsystem("Thermal")})
        assert state.dispatched == {}
        assert state.events == ({"seat": 0, "status": "failed",
                                 "reason": "no_visible_accessible_raw_node"},)
        assert state.active == {}

    with ThawMacroEpisode() as env:
        env.reset("level0_1x", seed=7)
        with pytest.raises(ValueError, match="unsupported maintenance subsystem"):
            env.step({0: MaintainSubsystem("Unknown")})
        healthy = env.step({0: MaintainSubsystem("Thermal")})
        assert healthy.events == ({"seat": 0, "status": "failed",
                                  "reason": "subsystem_not_damaged"},)
