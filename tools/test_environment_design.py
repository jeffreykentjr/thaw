"""Bounded tests for the train-only R3 environment design hook."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import environment_design as design  # noqa: E402
from tools import map_hazard_generator as g2  # noqa: E402


def test_train_sample_dials_and_provenance_are_deterministic():
    sparse = design.Dials(extra_routes=0, hazard_tick=300, horizon_ticks=900)
    dense = design.Dials(extra_routes=2, hazard_tick=600, horizon_ticks=900)
    config, lineage = design.sample_train("r3-sample-1", sparse)
    again, repeat = design.sample_train("r3-sample-1", sparse)
    dense_config, dense_lineage = design.sample_train("r3-sample-1", dense)
    assert config == again and lineage == repeat
    assert lineage["profile"] == "train"
    assert lineage["generator"]["profile"] == "train"
    assert lineage["benchmark_admitted"] is False
    assert lineage["structural_check"]["status"] == "reachable"
    assert len(config["map"]["routes"]) == 6
    assert len(dense_config["map"]["routes"]) == 8
    assert len(lineage["route_edges"]) == 6
    assert config["disasters"][0]["trigger"]["tick"] == 300
    assert config["max_ticks"] == 900
    assert lineage["scenario_config_sha256"] != dense_lineage["scenario_config_sha256"]
    assert lineage["scenario_config_sha256"] == g2._canonical_sha(
        {"schema_version": 1, "effective_config": config})


@pytest.mark.parametrize("dials, error", [
    (design.Dials(extra_routes=3), "extra_routes"),
    (design.Dials(hazard_tick=3000), "hazard_tick"),
    (design.Dials(horizon_ticks=6010), "horizon_ticks"),
    (design.Dials(extra_routes=True), "extra_routes"),
])
def test_bad_dials_are_rejected(dials, error):
    with pytest.raises(design.DesignError, match=error):
        design.sample_train("r3-sample-1", dials)


def test_curriculum_selects_lowest_reward_with_stable_tie_break(monkeypatch):
    rewards = {"z-seed": 12.0, "b-seed": 8.0, "a-seed": 8.0}

    def fake_evaluate(seed, _dials, **_kwargs):
        return {"named_seed": seed, "reference": {"total_reward": rewards[seed]},
                "objective": {"name": "minimize_reference_total_reward_v1",
                              "value": -rewards[seed]}}

    monkeypatch.setattr(design, "evaluate_candidate", fake_evaluate)
    report = design.select_curriculum(
        ["z-seed", "b-seed", "a-seed"], design.Dials(),
        sim_binary=Path("/unused"), binary_build_id="test")
    assert report["selected_seed"] == "a-seed"
    assert report["profile"] == "train"
    assert report["benchmark_admitted"] is False
    with pytest.raises(design.DesignError, match="distinct"):
        design.select_curriculum(["a-seed", "a-seed"], design.Dials(),
                                 sim_binary=Path("/unused"), binary_build_id="test")


def test_imported_helper_changes_controller_source_set_hash(tmp_path):
    sources_dir = tmp_path / "tools/baselines"
    sources_dir.mkdir(parents=True)
    (sources_dir / "heuristic_agent.py").write_text("from _dispatch_reward import score\n")
    helper = sources_dir / "_dispatch_reward.py"
    helper.write_text("score = 1\n")
    before = design.controller_sources(tmp_path)
    before_hash = design.controller_source_set_sha256(before)
    helper.write_text("score = 2\n")
    after = design.controller_sources(tmp_path)
    assert before[1] == after[1]  # entry point unchanged
    assert before_hash != design.controller_source_set_sha256(after)


def test_free_cli_returns_objective_and_complete_provenance(tmp_path):
    explicit = os.environ.get("THAW_SIM_BINARY")
    binary = Path(explicit) if explicit else ROOT / "target/debug/thaw-sim"
    if not binary.is_file():
        pytest.skip("no thaw-sim binary; run cargo build")
    report_path = tmp_path / "curriculum.json"
    result = subprocess.run([
        sys.executable, str(ROOT / "tools/environment_design.py"),
        "--seeds", "r3-smoke-1", "--extra-routes", "1",
        "--hazard-tick", "120", "--horizon-ticks", "600",
        "--sim-binary", str(binary), "--binary-build-id", "local-test-build",
        "--report", str(report_path),
    ], cwd=ROOT, capture_output=True, text=True, timeout=60, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(report_path.read_text())
    candidate = report["candidates"][0]
    assert report["selected_seed"] == "r3-smoke-1"
    assert report["benchmark_admitted"] is False
    assert candidate["generator"]["profile"] == "train"
    assert candidate["binary"]["sha256"] == hashlib.sha256(binary.read_bytes()).hexdigest()
    assert candidate["binary"]["build_id"] == "local-test-build"
    assert candidate["controller"]["sha256"] == hashlib.sha256(
        (ROOT / candidate["controller"]["path"]).read_bytes()).hexdigest()
    source_paths = {source["path"] for source in candidate["controller"]["sources"]}
    assert {"tools/baselines/_dispatch_reward.py",
            "tools/baselines/_latency_gate.py",
            "tools/baselines/heuristic_common.py",
            "openreward/reward.py", "openreward/server.py"} <= source_paths
    assert candidate["controller"]["source_set_sha256"] == (
        design.controller_source_set_sha256(candidate["controller"]["sources"]))
    assert candidate["controller"]["arguments"][0:2] == [
        "--config", "<materialized-episode>"]
    assert candidate["reference"]["survival_ticks"] <= 600
    assert candidate["objective"]["value"] == -candidate["reference"]["total_reward"]
    assert candidate["monetary_cost_usd"] == 0.0
    assert len(candidate["scenario_config_sha256"]) == 64
    assert len(candidate["episode_toml_sha256"]) == 64
    assert json.loads(result.stdout)["benchmark_admitted"] is False
