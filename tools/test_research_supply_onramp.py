"""The public onramp requires completed supply work, not just survival."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from tools import research_supply_onramp as onramp
from tools import g3_two_stage_recipe as task


def _binary() -> Path:
    binary = Path(os.environ.get("THAW_SIM_BINARY", onramp.ROOT / "target/debug/thaw-sim"))
    if not binary.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    return binary


def test_public_research_supply_rung_and_player_failure(tmp_path, capsys):
    binary = _binary()
    result = onramp.compare(binary)
    assert [row["seed"] for row in result["runs"]] == list(onramp.PUBLIC_SEEDS)
    assert result["reference_successes"] == len(onramp.PUBLIC_SEEDS)
    assert result["passive_successes"] == 0
    assert {row["first_delivery"] for row in result["runs"]} == {
        "GeothermalOre to HeatCell", "XenofloraSample to FilterCompound"}
    for row in result["runs"]:
        reference, passive = row["reference"], row["passive"]
        ticks = list(reference["milestones"].values())
        assert ticks == sorted(ticks) and ticks[-1] <= result["deadline_tick"]
        assert reference["completion_tick"] == ticks[-1]
        assert reference["first_missing_step"] is None
        assert reference["policy_wall_seconds"] >= 0
        assert reference["wall_seconds"] >= 0
        assert passive["completion_tick"] is None
        assert passive["first_missing_step"] == "first_gather"
        assert all(tick is None for tick in passive["milestones"].values())

    actions = tmp_path / "player.json"
    actions.write_text(json.dumps(task.reference_actions(0)))
    assert onramp.main(["--sim-binary", str(binary), "--actions", str(actions),
                        "--seed", "0"]) == 0
    assert "completed at tick" in capsys.readouterr().out

    actions.write_text(json.dumps([]))
    assert onramp.main(["--sim-binary", str(binary), "--actions", str(actions),
                        "--seed", "0"]) == 1
    assert "failed at first gather" in capsys.readouterr().out
