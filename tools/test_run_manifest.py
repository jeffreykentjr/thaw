"""Local R6 manifest derivation, reload, and rejection gates."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import evaluate_protocol, run_manifest  # noqa: E402


@pytest.fixture
def b2_report(tmp_path, monkeypatch):
    binary = tmp_path / "sim"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)

    def fake_run(command, _binary, log_path, _timeout):
        seed = int(command[command.index("--seed") + 1])
        log_path.write_text(f"RESULT_JSON: {{\"seed\": {seed}}}\n")
        return {"outcome": "win", "survival_ticks": seed,
                "wall_seconds": 0.1, "peak_process_tree_rss_mib": 1.0,
                "log": str(log_path)}

    monkeypatch.setattr(evaluate_protocol, "run_scripted", fake_run)
    evaluate_protocol.evaluate(evaluate_protocol.DEFAULT_PROTOCOL, binary, tmp_path / "out", 10)
    return tmp_path / "out/report.json"


def test_manifest_round_trip_and_separate_axes(b2_report, tmp_path):
    first = run_manifest.build(b2_report, ROOT)
    second = run_manifest.build(b2_report, ROOT)
    assert first == second
    assert first["status"] == "provisional_development_only_unadmitted"
    assert len(first["entries"]) == 8
    assert len({entry["scenario_config"]["id"] for entry in first["entries"]}) == 2
    assert len({entry["partner"]["id"] for entry in first["entries"]}) == 2
    for entry in first["entries"]:
        assert entry["model_controller"]["kind"] == "scripted"
        assert entry["model_controller"]["model"] is None
        assert entry["team_architecture"] == "scripted_centralized"
        assert entry["interface"] == "structured"
        assert entry["clock"] == "manual_step_60hz"
        assert entry["cost"] == {"condition": "free_local_scripted",
                                 "reported_cost_usd": None,
                                 "pricing_basis": None, "seat_usage": None}
        assert entry["scenario_config"]["sources"]["episode"]
        assert entry["scenario_config"]["materialized_config"]["sha256"]
    path = tmp_path / "manifest.json"
    assert run_manifest.main(["--report", str(b2_report), "--out", str(path),
                              "--repo-root", str(ROOT)]) == 0
    assert json.loads(path.read_text()) == first
    assert run_manifest.verify(path, ROOT) == first
    assert run_manifest.main(["--verify", str(path), "--repo-root", str(ROOT)]) == 0


def test_manifest_rejects_schema_tamper_and_artifact_drift(b2_report, tmp_path):
    manifest = run_manifest.build(b2_report, ROOT)
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps({**manifest, "schema_version": 2}))
    with pytest.raises(run_manifest.ManifestError, match="schema"):
        run_manifest.verify(path, ROOT)
    path.write_text(json.dumps({**manifest, "schema_version": True}))
    with pytest.raises(run_manifest.ManifestError, match="schema"):
        run_manifest.verify(path, ROOT)
    damaged = copy.deepcopy(manifest)
    damaged["entries"][0]["result"]["outcome"] = "loss"
    path.write_text(json.dumps(damaged))
    with pytest.raises(run_manifest.ManifestError, match="digest"):
        run_manifest.verify(path, ROOT)
    path.write_text(json.dumps(manifest))
    log = Path(manifest["entries"][0]["log"]["path"])
    log.write_text("changed\n")
    with pytest.raises(run_manifest.ManifestError, match="log hash mismatch"):
        run_manifest.verify(path, ROOT)


def test_manifest_rejects_boolean_report_schema(b2_report):
    report = json.loads(b2_report.read_text())
    report["schema_version"] = True
    b2_report.write_text(json.dumps(report))
    with pytest.raises(run_manifest.ManifestError, match="schema"):
        run_manifest.build(b2_report, ROOT)


def test_manifest_rejects_duplicate_run_and_fabricated_cost(b2_report):
    report = json.loads(b2_report.read_text())
    report["cells"][0]["runs"][1]["seed"] = report["cells"][0]["runs"][0]["seed"]
    b2_report.write_text(json.dumps(report))
    with pytest.raises(run_manifest.ManifestError, match="duplicate"):
        run_manifest.build(b2_report, ROOT)
    report["cells"][0]["runs"][1]["seed"] = 811
    report["cells"][0]["runs"][0]["cost_usd"] = 0.0
    b2_report.write_text(json.dumps(report))
    with pytest.raises(run_manifest.ManifestError, match="metered cost"):
        run_manifest.build(b2_report, ROOT)


def test_metered_i9_usage_needs_separate_condition(b2_report):
    report = json.loads(b2_report.read_text())
    run = report["cells"][0]["runs"][0]
    run["seat_usage"] = {"-1": {"calls": 1, "tokens_prompt": 50,
                                 "tokens_completion": 10, "tokens_cached": 0,
                                 "tokens_cache_write": 0, "latency_ms_total": 25.0,
                                 "latency_ms_p50": 25.0, "cost_usd": 0.003,
                                 "cache_subclasses_within_prompt": True,
                                 "latency_basis": "wall_clock"}}
    run["cost_usd"] = 0.003
    run["pricing_basis"] = "bedrock_list"
    b2_report.write_text(json.dumps(report))
    with pytest.raises(run_manifest.ManifestError, match="metered cost"):
        run_manifest.build(b2_report, ROOT)
