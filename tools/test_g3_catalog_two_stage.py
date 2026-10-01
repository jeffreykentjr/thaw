"""Live numeric catalog policy checks for both public two-stage task variants."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from tools import g3_catalog_two_stage as catalog
from tools import g3_two_stage_recipe as task


@pytest.mark.parametrize("seed", [0, 1])
def test_catalog_solves_both_variants_and_passive_control_fails(seed):
    binary = Path(os.environ.get("THAW_SIM_BINARY", task.ROOT / "target/debug/thaw-sim"))
    if not binary.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    actions = catalog.play(seed, binary)
    assert [next(iter(row["action"])) for row in actions] == [
        "Gather", "Process", "Deposit", "Gather", "Process", "Deposit",
    ]
    assert actions[4]["action"]["Process"]["recipe_id"] == task.FUEL_RECIPE
    assert task.verify(seed, actions, binary)["status"] == "accepted"
    passive = task.verify(seed, [], binary)
    assert passive["status"] == "rejected"
    assert all(value is None for value in passive["milestones"].values())
