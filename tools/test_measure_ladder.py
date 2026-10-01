"""Free ladder registration and measurement report contracts."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import measure_ladder as ladder  # noqa: E402
from tools import scenario_manifest as scenario  # noqa: E402


def test_registered_tiers_resolve_as_provisional_through_same_surface():
    tiers = ladder.load_registry(ladder.DEFAULT_REGISTRY)
    assert [tier["id"] for tier in tiers] == [
        "classic_candidate", "intermediate_route", "flagship_route"]
    horizons = []
    for tier in tiers:
        result = scenario.resolve(ROOT / tier["manifest"],
                                  allow_unadmitted_dev=True, seed_override=123)
        assert result["seed"] == 123
        assert result["benchmark_admitted"] is False
        assert result["sources"]["certification_card"] is None
        horizons.append(result["config"]["max_ticks"])
    assert horizons == [3000, 18000, 36000]


def test_seed_override_changes_effective_config_hash():
    manifest = ROOT / "scenarios/classic_candidate.toml"
    first = scenario.resolve(manifest, allow_unadmitted_dev=True, seed_override=42)
    second = scenario.resolve(manifest, allow_unadmitted_dev=True, seed_override=123)
    assert first["sources"] == second["sources"]
    assert first["config_sha256"] != second["config_sha256"]
    with pytest.raises(scenario.ScenarioError, match="nonnegative"):
        scenario.resolve(manifest, allow_unadmitted_dev=True, seed_override=-1)


def test_registry_and_seed_validation(tmp_path):
    assert ladder.parse_seeds("42,123") == [42, 123]
    for value in ("", "42,42", "-1", "oops"):
        with pytest.raises(ladder.LadderError):
            ladder.parse_seeds(value)
    bad = tmp_path / "bad.json"
    data = json.loads(ladder.DEFAULT_REGISTRY.read_text())
    data["tiers"][0]["status"] = "certified"
    bad.write_text(json.dumps(data))
    with pytest.raises(ladder.LadderError, match="provisional"):
        ladder.load_registry(bad)


def test_report_records_distribution_and_pinned_provenance(tmp_path, monkeypatch):
    binary = tmp_path / "sim"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)
    calls = []

    def fake_run(command, _binary, log_path, _timeout):
        calls.append(command)
        log_path.write_text("scripted result\n")
        seed = int(command[command.index("--seed") + 1])
        return {"outcome": "win" if seed == 42 else "loss",
                "survival_ticks": 3000 if seed == 42 else 1500,
                "wall_seconds": 1.0 if seed == 42 else 2.0,
                "peak_process_tree_rss_mib": 80.0 if seed == 42 else 100.0,
                "log": str(log_path)}

    monkeypatch.setattr(ladder, "run_scripted", fake_run)
    report = ladder.measure(ladder.DEFAULT_REGISTRY, [42, 123], binary,
                            tmp_path / "out", 30, {"classic_candidate"})
    assert len(calls) == 2
    tier = report["tiers"][0]
    assert tier["summary"]["scripted_win_fraction_proxy"] == 0.5
    assert tier["summary"]["survival_ticks"]["median"] == 2250
    assert tier["summary"]["peak_process_tree_rss_mib_median"] == 90.0
    assert tier["runs"][0]["config_sha256"] != tier["runs"][1]["config_sha256"]
    assert all(run["benchmark_admitted"] is False for run in tier["runs"])
    assert (tmp_path / "out/report.json").is_file()


def test_committed_two_seed_sample_keeps_its_historical_sources():
    sample = json.loads((ROOT / "docs/reboot/b1_ladder_sample_2026_09_27.json").read_text())
    assert sample["status"] == "free_provisional_scripted_sample"
    assert sample["seeds"] == [42, 123]
    assert sample["measurement_script_sha256"] == hashlib.sha256(
        (ROOT / "tools/measure_ladder.py").read_bytes()).hexdigest()
    assert sample["registry_sha256"] == hashlib.sha256(
        ladder.DEFAULT_REGISTRY.read_bytes()).hexdigest()
    # The K3 content registry is intentionally mutable during development.
    # This sample records the registry used by its original binary, so a later
    # recipe addition must not rewrite or invalidate its historical result.
    original_content_sha = "645e1e977f939d558dd13620175e236abef1c2acc9dae4ae8bf7c19e1ebaf923"
    for tier in sample["tiers"]:
        manifest = ROOT / f"scenarios/{tier['id']}.toml"
        for run in tier["runs"]:
            resolved = scenario.resolve(manifest, allow_unadmitted_dev=True,
                                        seed_override=run["seed"])
            assert run["config_sha256"] == resolved["config_sha256"]
            assert run["scenario_sha256"] == resolved["scenario_sha256"]
            assert run["sources"]["content_registry"] == {
                "path": "thaw-sim/content/registry_v1.toml",
                "sha256": original_content_sha,
            }
            assert {key: value for key, value in run["sources"].items()
                    if key != "content_registry"} == {
                key: value for key, value in resolved["sources"].items()
                if key != "content_registry"
            }
