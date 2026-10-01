"""Live numeric-catalog policy proof for the public shared-cache handoff."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from tools import e1_shared_cache_handoff as handoff
from tools.e1_catalog_cache_policy import play


def test_catalog_policy_completes_handoff_against_passive_control():
    binary = Path(os.environ.get("THAW_SIM_BINARY", handoff.ROOT / "target/debug/thaw-sim"))
    if not binary.is_file():
        pytest.skip("build a matching thaw-sim binary first")

    actions = play(binary)
    assert [next(iter(row["action"])) for row in actions] == [
        "Gather", "StoreRaw", "TakeRaw", "Process", "Deposit",
    ]
    assert [row["seat"] for row in actions] == [0, 0, 1, 1, 1]
    result = handoff.verify(actions, binary)
    passive = handoff.verify([
        {"tick": 1, "seat": seat, "action": "Noop"} for seat in (0, 1)
    ], binary)

    assert result["status"] == "accepted"
    assert all(tick is not None for tick in result["milestones"].values())
    assert result["raw_quantity"] == 5
    assert passive["status"] == "rejected"
    assert all(tick is None for tick in passive["milestones"].values())
    assert result["stop_tick"] == passive["stop_tick"] == 12
    assert result["terminal_outcome"] == passive["terminal_outcome"] == "win"
