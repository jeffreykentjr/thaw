"""The paired ladder command can run the public objective-based task."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from tools import compare_ladder_controls as paired
from tools import research_supply_onramp as supply


def test_public_task_runs_through_paired_ladder_command(tmp_path, capsys):
    binary = Path(os.environ.get("THAW_SIM_BINARY", supply.ROOT / "target/debug/thaw-sim"))
    if not binary.is_file():
        pytest.skip("build a matching thaw-sim binary first")

    code = paired.main(["--tiers", "research_supply", "--sim-binary", str(binary),
                        "--out-dir", str(tmp_path)])
    assert code == 0
    result = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert result["status"] == "public_task_pair"
    assert [row["seed"] for row in result["rows"]] == list(supply.PUBLIC_SEEDS)
    assert not (tmp_path / "heuristic").exists()
    for row in result["rows"]:
        assert row["tier"] == "research_supply"
        assert row["max_ticks"] == 20
        assert row["reference"]["task_success"] is True
        assert row["reference"]["completion_tick"] == 15
        assert row["reference"]["first_missing_step"] is None
        assert row["reference"]["wall_seconds"] >= 0
        assert row["reference"]["policy_wall_seconds"] >= 0
        assert row["passive"]["task_success"] is False
        assert row["passive"]["completion_tick"] is None
        assert row["passive"]["first_missing_step"] == "first_gather"
        assert row["passive"]["wall_seconds"] >= 0
    report = json.loads((tmp_path / "research_supply.json").read_text())
    assert report["reference_successes"] == len(supply.PUBLIC_SEEDS)
    assert report["passive_successes"] == 0


def test_failed_task_reference_returns_a_failing_status(tmp_path, monkeypatch):
    binary = tmp_path / "sim"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)
    failure = {"status": "rejected", "completion_tick": None,
               "first_missing_step": "first_gather", "wall_seconds": 0.1}
    monkeypatch.setattr(supply, "compare", lambda _binary, _seeds: {
        "deadline_tick": 20,
        "runs": [{"seed": 0, "first_delivery": "GeothermalOre to HeatCell",
                  "reference": {**failure, "policy_wall_seconds": 0.1},
                  "passive": failure}],
        "reference_successes": 0, "passive_successes": 0,
    })
    assert paired.main(["--tiers", "research_supply", "--seeds", "0",
                        "--sim-binary", str(binary), "--out-dir", str(tmp_path / "out")]) == 1
