"""Live public supply delivery and survival against the matched passive episode."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys

import pytest

pytestmark = [pytest.mark.local_validation]

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import g3_full_supply_episode as full  # noqa: E402
from tools.baselines import heuristic_agent as heuristic  # noqa: E402


def test_supply_survives_generated_hazard_and_passive_control_loses(tmp_path):
    binary = Path(os.environ.get("THAW_SIM_BINARY", ROOT / "target/debug/thaw-sim"))
    if not binary.is_file():
        pytest.skip("no matching thaw-sim binary; run cargo build")
    previous_policy = (heuristic._LANE_ASSIGNMENT_ENABLED, heuristic._AGENT_COUNT,
                       heuristic._PRIORITY, heuristic._DRAIN_RATES)
    reference = full.run_one(binary, "sample-04", tmp_path / "reference", max_ticks=7000)
    assert (heuristic._LANE_ASSIGNMENT_ENABLED, heuristic._AGENT_COUNT,
            heuristic._PRIORITY, heuristic._DRAIN_RATES) == previous_policy
    passive = full.run_one(binary, "sample-04", tmp_path / "passive",
                           passive=True, max_ticks=7000)
    assert (heuristic._LANE_ASSIGNMENT_ENABLED, heuristic._AGENT_COUNT,
            heuristic._PRIORITY, heuristic._DRAIN_RATES) == previous_policy
    assert (tmp_path / "reference/episode.toml").read_bytes() == \
        (tmp_path / "passive/episode.toml").read_bytes()
    assert reference["gather_tick"] < reference["process_tick"] < \
        reference["deposit_tick"] <= full.DELIVERY_DEADLINE
    assert reference["buffer_after"] > reference["buffer_before"]
    assert reference["delivered_by_deadline"]
    assert reference["hazard_tick"] < reference["stop_tick"] == 7000
    assert reference["terminal_outcome"] == "win"
    assert passive["terminal_outcome"] == "loss"
    assert passive["stop_tick"] < passive["hazard_tick"]
    assert passive["deposit_tick"] is None
    assert not passive["delivered_by_deadline"]
    actions = json.loads((tmp_path / "reference/actions.json").read_text())
    assert {row["seat"] for row in actions} == {0, 1}
    assert not (tmp_path / "passive/actions.json").exists()
