"""Scheduled foragers consume the same visible xenoflora scientists gather."""

from __future__ import annotations

import pytest
import toml

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat


def _config(tmp_path, *, forager: bool, spawn_zone: int = 1,
            sight: float = 50.0, speed: float = 5.0):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 12
    config["agents"]["spawn_zone"] = spawn_zone
    config["agents"]["perception_range"] = sight
    config["fauna"]["natural_spawns"] = False
    config["fauna"]["territory_radius"] = 20.0
    config["params"]["movement_speed"] = speed
    config["resources"][1]["quantity_max"] = 5.0
    config["resources"][1]["regen_rate"] = 0.0
    if forager:
        config["fauna"]["forager"] = {
            "consumption_per_tick": 1.0,
            "perception_range": 30.0,
            "speed_multiplier": 1.0,
        }
        config["fauna"]["schedule"] = [
            {"kind": "forager", "zone": 1, "at_tick": 2},
        ]
    path = tmp_path / f"forager_{forager}_{spawn_zone}_{sight}.toml"
    path.write_text(toml.dumps(config))
    return str(path)


def _flora(view):
    return next(node for node in view["visible_resources"]
                if node["resource_type"] == "XenofloraSample"
                and node["position"] == {"x": -120.0, "y": 60.0})


def test_forager_competes_for_visible_flora_and_restores(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

    with ThawMultiSeat() as control:
        turn = control.reset(_config(tmp_path, forager=False), seed=7)
        for _ in range(5):
            turn = control.step({})
        control_quantity = _flora(turn.observations[0])["estimated_quantity"]
        assert any(offer["resource_type"] == "XenofloraSample"
                   for offer in turn.observations[0]["available_actions"]["can_gather"])

    with ThawMultiSeat() as enabled:
        turn = enabled.reset(_config(tmp_path, forager=True), seed=7)
        assert not turn.observations[0]["visible_fauna"]
        for _ in range(2):
            turn = enabled.step({})
        saved = enabled.save_snapshot()
        first = [enabled.step({}) for _ in range(3)]
        final = first[-1].observations[0]
        assert final["visible_fauna"][0]["fauna_type"] == "forager"
        assert final["visible_fauna"][0]["behavior_state"] == "foraging"
        assert _flora(final)["estimated_quantity"] < control_quantity - 1.0
        assert any(event["event_type"] == "forager_fed"
                   for turn in first for event in turn.observations[0]["events"])
        enabled.restore_snapshot(saved)
        replay = [enabled.step({}) for _ in range(3)]
        assert [turn.observations for turn in replay] == [
            turn.observations for turn in first]
        for _ in range(2):
            turn = enabled.step({})
        depleted = turn.observations[0]
        assert _flora(depleted)["estimated_quantity"] == 0.0
        assert all(offer["resource_type"] != "XenofloraSample"
                   for offer in depleted["available_actions"]["can_gather"])
        node_id = _flora(depleted)["node_id"]
        refused = enabled.step({0: {"Gather": {"resource_node": node_id}}})
        assert refused.observations[0]["last_action_outcome"]["detail"] == "node depleted"


@pytest.mark.parametrize("spawn_zone,sight,speed,first_action", [
    (0, 20.0, 5.0, {}),
    (1, 5.0, 30.0, {0: {"Move": {"target": {"x": 0.0, "y": 0.0}}}}),
])
def test_forager_and_feeding_stay_hidden_outside_sight(
        tmp_path, spawn_zone, sight, speed, first_action):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

    with ThawMultiSeat() as control:
        turn = control.reset(_config(tmp_path, forager=False, spawn_zone=spawn_zone,
                                     sight=sight, speed=speed), seed=7)
        baseline = []
        for step in range(5):
            turn = control.step(first_action if step == 0 else {})
            baseline.append(turn.observations[0])

    with ThawMultiSeat() as hidden:
        hidden.reset(_config(tmp_path, forager=True, spawn_zone=spawn_zone,
                             sight=sight, speed=speed), seed=7)
        filtered = []
        for step in range(5):
            turn = hidden.step(first_action if step == 0 else {})
            view = turn.observations[0]
            filtered.append(view)
            assert view["visible_fauna"] == []
            assert view["visible_resources"] == []
            assert all(event["event_type"] != "forager_fed"
                       for event in view["events"])
        assert filtered == baseline


def test_visible_node_does_not_reveal_an_unseen_forager(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

    with ThawMultiSeat() as env:
        turn = env.reset(_config(tmp_path, forager=True, spawn_zone=1,
                                 sight=1.0), seed=7)
        initial = _flora(turn.observations[0])["estimated_quantity"]
        for _ in range(5):
            turn = env.step({})
            view = turn.observations[0]
            assert view["visible_fauna"] == []
            assert all(event["event_type"] not in {"fauna_spawned", "forager_fed"}
                       for event in view["events"])
        assert _flora(turn.observations[0])["estimated_quantity"] < initial


def test_two_foragers_share_the_last_unit_in_id_order(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

    config = toml.load(_config(tmp_path, forager=True))
    config["resources"][1]["quantity_max"] = 1.0
    config["fauna"]["schedule"].append(
        {"kind": "forager", "zone": 1, "at_tick": 2})
    path = tmp_path / "two_foragers.toml"
    path.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        turn = env.reset(str(path), seed=7)
        feeding_events = []
        for _ in range(4):
            turn = env.step({})
            feeding_events.extend(event for event in turn.observations[0]["events"]
                                  if event["event_type"] == "forager_fed")
        fauna_ids = sorted(row["fauna_id"] for row in turn.observations[0]["visible_fauna"])
        assert len(fauna_ids) == 2
        assert [event["data"]["fauna_id"] for event in feeding_events] == [fauna_ids[0]]
        assert _flora(turn.observations[0])["estimated_quantity"] == 0.0
