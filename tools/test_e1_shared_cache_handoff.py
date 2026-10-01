"""Free live checks for the public two-scientist cache handoff."""

from __future__ import annotations

import copy
import os
from pathlib import Path

import pytest

from tools import e1_shared_cache_handoff as handoff


def binary_path() -> Path:
    path = Path(os.environ.get("THAW_SIM_BINARY", handoff.ROOT / "target/debug/thaw-sim"))
    if not path.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    return path


def test_reference_requires_the_real_cross_seat_transfer():
    result = handoff.public_sample(binary_path())
    reference, passive = result["reference"], result["passive_control"]
    assert reference["status"] == "accepted"
    assert reference["milestones"] == {
        "gather": 4, "store_raw": 5, "take_raw": 6, "process": 9, "deposit": 10,
    }
    assert reference["raw_quantity"] == 5
    assert passive["status"] == "rejected"
    assert all(tick is None for tick in passive["milestones"].values())
    assert reference["terminal_outcome"] == passive["terminal_outcome"] == "win"
    assert reference["stop_tick"] == passive["stop_tick"] == 12


def test_submitted_take_must_succeed_in_the_simulator():
    actions = copy.deepcopy(handoff.load_fixture()["reference_actions"])
    actions[2]["action"]["TakeRaw"]["cache_slot"] = 1
    result = handoff.verify(actions, binary_path())
    assert result["status"] == "rejected"
    assert result["milestones"]["gather"] == 4
    assert result["milestones"]["store_raw"] == 5
    assert result["milestones"]["take_raw"] is None
    assert result["milestones"]["deposit"] is None


def test_later_valid_handoff_is_accepted_without_matching_reference_ticks():
    actions = copy.deepcopy(handoff.load_fixture()["reference_actions"])
    for row in actions[1:]:
        row["tick"] += 1
    result = handoff.verify(actions, binary_path())
    assert result["status"] == "accepted"
    assert result["milestones"] == {
        "gather": 4, "store_raw": 6, "take_raw": 7, "process": 10, "deposit": 11,
    }


def test_wrong_material_and_self_supply_are_not_handoffs():
    actions = copy.deepcopy(handoff.load_fixture()["reference_actions"])
    actions[0]["action"]["Gather"]["resource_node"] = 8
    result = handoff.verify(actions, binary_path())
    assert result["status"] == "rejected"
    assert result["milestones"]["gather"] is None

    actions = copy.deepcopy(handoff.load_fixture()["reference_actions"])
    actions[0]["seat"] = 1
    with pytest.raises(handoff.HandoffError, match="only seat 0"):
        handoff.validate_actions(actions, 12)
