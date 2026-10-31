"""The free check must run the real simulator and verify every replay."""

import pytest

from openreward import sim_manager
from tools.experiments.check_headless_clock import check


def test_both_architectures_and_clock_arms_replay_exactly(tmp_path):
    try:
        binary = sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching simulator first")
    from pathlib import Path
    report = check(tmp_path / "clock", Path(binary), steps=8, latency_ms=20)
    assert len(report["cases"]) == 4
    assert {(row["architecture"], row["clock"]) for row in report["cases"]} == {
        (architecture, clock) for architecture in ("centralized", "per-agent")
        for clock in ("measured", "sampled")}
    assert report["cost_usd"] == 0
    assert all(row["diagnostics"]["precise_inputs_match"] for row in report["cases"])
    with pytest.raises(FileExistsError):
        check(tmp_path / "clock", Path(binary), steps=8, latency_ms=20)
