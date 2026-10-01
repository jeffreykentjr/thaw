"""Filtered repair, repel, and quarantine choices in numeric catalogs."""

from __future__ import annotations

from copy import deepcopy

import numpy as np
import pytest

from openreward import sim_manager
from openreward.catalog_actions import CANDIDATE_CAPACITY, FEATURE_NAMES, KIND_NAMES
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


def test_field_rows_are_seat_filtered_and_keep_wire_targets():
    _requires_sim()
    with ThawCatalogParallelEnv("level0_1x") as env:
        env.reset(seed=7)
        wires = {
            seat: deepcopy(env._binding._bridge.get_observation_at_tick(seat, 1))
            for seat in (0, 1)
        }
        first_actions = wires[0]["available_actions"]
        first_actions["can_repair"] = [{
            "structure_id": 5, "structure_type": "FieldStation",
            "position": {"x": 1.0, "y": 2.0}, "health_fraction": 0.4,
        }]
        first_actions["can_repel"] = {
            "in_leviathan_zone": True, "leviathan_zone": 0,
            "current_repel_points": 1, "repel_threshold": 2,
            "ticks_remaining_in_window": 7,
        }
        first_actions["can_quarantine"] = {
            "targets": [1], "file_ticks": 5, "duration_ticks": 60,
        }
        first_actions["can_interact"] = [{
            "interaction_id": 429, "name": "Open the gate",
            "description": "Release the route.", "zone_id": 0,
            "position": {"x": 3.0, "y": 4.0},
            "interaction_range": 8.0, "available": True,
        }]
        wires[1]["visible_structures"] = [{
            "structure_id": 5, "structure_type": "FieldStation",
            "position": {"x": 1.0, "y": 2.0}, "health_fraction": 0.4,
            "operational": True,
        }]
        wires[1]["visible_fauna"] = [{
            "fauna_id": 3, "fauna_type": "leviathan", "current_zone": 0,
            "position": {"x": 0.0, "y": 0.0}, "behavior_state": "patrolling",
            "apparent_target": None,
        }]
        views = env._views(Transition(1, wires, False, None))
        first, second = views["scientist_0"], views["scientist_1"]
        repair, repel, quarantine, interact = (
            _choices(first, kind)[0]
            for kind in ("Repair", "Repel", "Quarantine", "Interact")
        )
        # Visible targets alone do not make an action legal for this seat.
        assert all(not _choices(second, kind)
                   for kind in ("Repair", "Repel", "Quarantine", "Interact"))
        assert first["candidate_target_ids"][[repair, repel, quarantine, interact]].tolist() == [5, 0, 1, 429]
        assert first["candidate_structure_types"][repair] == 1
        assert first["candidate_features"][repair, FEATURE_NAMES.index("subsystem_health")] == pytest.approx(0.4)
        assert first["candidate_repel_state"][repel].tolist() == [1, 2, 7]
        assert first["candidate_quarantine_timing"][quarantine].tolist() == [5, 60]
        assert [env._commands["scientist_0"][row] for row in
                (repair, repel, quarantine, interact)] == [
                    {"Repair": {"target": 5}}, {"Repel": {"zone": 0}},
                    {"Quarantine": {"target": 1}},
                    {"Interact": {"interaction_id": 429}},
                ]

        # Changing only the peer's filtered wire cannot change this seat's rows.
        wires[1]["available_actions"]["can_quarantine"] = {
            "targets": [0], "file_ticks": 9, "duration_ticks": 90,
        }
        after = env._views(Transition(1, wires, False, None))
        for field in first:
            np.testing.assert_array_equal(first[field], after["scientist_0"][field])
        assert _choices(after["scientist_1"], "Quarantine")
        assert not _choices(after["scientist_1"], "Repair")
        assert not _choices(after["scientist_1"], "Repel")

        first_actions["can_repair"] = [
            {**first_actions["can_repair"][0], "structure_id": index}
            for index in range(CANDIDATE_CAPACITY)
        ]
        with pytest.raises(RuntimeError, match="exceeding catalog capacity"):
            env._views(Transition(1, wires, False, None))


def test_live_quarantine_row_files_on_selected_scientist():
    _requires_sim()
    with ThawCatalogParallelEnv("test_corruption_quarantine") as env:
        views, _ = env.reset(seed=7)
        first, second = views["scientist_0"], views["scientist_1"]
        row = next(index for index in _choices(first, "Quarantine")
                   if first["candidate_target_ids"][index] == 1)
        assert first["candidate_quarantine_timing"][row].tolist() == [5, 60]
        assert _choices(second, "Quarantine")
        assert env._commands["scientist_0"][row] == {"Quarantine": {"target": 1}}
        views, _, _, _, _ = env.step({"scientist_0": row, "scientist_1": 0})
        for _ in range(6):
            tick = int(views["scientist_0"]["tick"][0])
            wire = env._binding._bridge.get_observation_at_tick(0, tick)
            if any(entry["agent_id"] == 1 and entry["until_tick"] is not None
                   for entry in wire["quarantined_until"]):
                assert wire["last_action_outcome"]["action_executed"]["action_type"] == "quarantine"
                break
            views, _, _, _, _ = env.step({"scientist_0": 1, "scientist_1": 0})
        else:
            raise AssertionError("selected quarantine did not complete")
