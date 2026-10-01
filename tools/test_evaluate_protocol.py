"""Versioned development protocol, axis separation, and report provenance."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import evaluate_protocol as protocol  # noqa: E402
from tools.scenario_manifest import resolve  # noqa: E402


def test_registered_manifest_resolves_without_admission():
    data, population, _ = protocol.load_protocol(protocol.DEFAULT_PROTOCOL)
    assert len(data["scenarios"]) == 2
    assert len(data["seeds"]) == 2
    assert [member["id"] for member in population["members"]] == [
        "stock_partner", "mistake_03_partner"]
    horizons = [resolve(ROOT / item["manifest"], allow_unadmitted_dev=True,
                        seed_override=data["seeds"][0])["config"]["max_ticks"]
                for item in data["scenarios"]]
    assert horizons == [2400, 90]


@pytest.mark.parametrize("change,match", [
    (lambda data: data.update(schema_version=True), "schema_version"),
    (lambda data: data.update(seeds=[207, 207]), "distinct"),
    (lambda data: data.update(split="benchmark"), "held_out_development"),
    (lambda data: data["scenarios"].append(copy.deepcopy(data["scenarios"][0])), "unique"),
    (lambda data: data["scenarios"][0].update(manifest="../../etc/passwd"), "inside"),
])
def test_protocol_rejects_invalid_contract(tmp_path, change, match, monkeypatch):
    data = json.loads(protocol.DEFAULT_PROTOCOL.read_text())
    change(data)
    (tmp_path / "scenarios").mkdir()
    for name in ("scripted_partner_population_v1.json", "eval_classic_heldout_dev.toml",
                 "eval_fog_bandwidth_heldout_dev.toml"):
        (tmp_path / "scenarios" / name).write_bytes((ROOT / "scenarios" / name).read_bytes())
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(data))
    monkeypatch.setattr(protocol, "ROOT", tmp_path)
    with pytest.raises(protocol.ProtocolError, match=match):
        protocol.load_protocol(path)


def test_report_separates_axes_and_pins_controller_and_config(tmp_path, monkeypatch):
    binary = tmp_path / "sim"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)
    calls = []

    def fake_run(command, _binary, log_path, _timeout):
        calls.append(command)
        seed = int(command[command.index("--seed") + 1])
        mistake_rate = command[command.index("--mistake-rate") + 1]
        return {"outcome": "loss" if mistake_rate == "0.03" else "win",
                "survival_ticks": seed, "wall_seconds": 0.1,
                "peak_process_tree_rss_mib": 1.0, "log": str(log_path)}

    monkeypatch.setattr(protocol, "run_scripted", fake_run)
    report = protocol.evaluate(protocol.DEFAULT_PROTOCOL, binary, tmp_path / "out", 10)
    assert len(calls) == 8
    assert len(report["cells"]) == 4
    assert report["status"] == "development_only_unadmitted"
    assert report["binary"]["sha256"] == hashlib.sha256(binary.read_bytes()).hexdigest()
    assert report["controller"]["entrypoint"]["sha256"] == hashlib.sha256(
        protocol.HEURISTIC.read_bytes()).hexdigest()
    assert report["controller"]["source_files"]
    for cell in report["cells"]:
        assert cell["summary"]["n"] == 2
        assert len(cell["summary"]["scripted_win_fraction_wilson95"]) == 2
        assert len(cell["summary"]["survival_ticks_mean_bootstrap95"]) == 2
        assert all(run["benchmark_admitted"] is False for run in cell["runs"])
        assert all(run["config_sha256"] and run["sources"] for run in cell["runs"])
        assert all(run["materialized_config_sha256"] == hashlib.sha256(
            Path(run["config"]).read_bytes()).hexdigest() for run in cell["runs"])
    assert {cell["summary"]["scripted_wins"] for cell in report["cells"]} == {0, 2}
    assert (tmp_path / "out/report.json").is_file()


def test_partner_manifest_rejects_invalid_rate(tmp_path, monkeypatch):
    (tmp_path / "scenarios").mkdir()
    data = json.loads(protocol.DEFAULT_PROTOCOL.read_text())
    (tmp_path / "protocol.json").write_text(json.dumps(data))
    for item in data["scenarios"]:
        destination = tmp_path / item["manifest"]
        destination.write_bytes((ROOT / item["manifest"]).read_bytes())
    population_path = tmp_path / data["partner_population"]
    population = json.loads((ROOT / data["partner_population"]).read_text())
    population["members"][1]["mistake_rate"] = float("nan")
    population_path.write_text(json.dumps(population))
    monkeypatch.setattr(protocol, "ROOT", tmp_path)
    with pytest.raises(protocol.ProtocolError, match="mistake_rate"):
        protocol.load_protocol(tmp_path / "protocol.json")


def test_partner_manifest_rejects_boolean_schema_version(tmp_path, monkeypatch):
    (tmp_path / "scenarios").mkdir()
    data = json.loads(protocol.DEFAULT_PROTOCOL.read_text())
    (tmp_path / "protocol.json").write_text(json.dumps(data))
    for item in data["scenarios"]:
        destination = tmp_path / item["manifest"]
        destination.write_bytes((ROOT / item["manifest"]).read_bytes())
    population_path = tmp_path / data["partner_population"]
    population = json.loads((ROOT / data["partner_population"]).read_text())
    population["schema_version"] = True
    population_path.write_text(json.dumps(population))
    monkeypatch.setattr(protocol, "ROOT", tmp_path)
    with pytest.raises(protocol.ProtocolError, match="versioned scripted members"):
        protocol.load_protocol(tmp_path / "protocol.json")


def test_intervals_are_bounded_and_deterministic():
    assert protocol.wilson95(0, 2)[0] == 0.0
    assert protocol.wilson95(2, 2)[1] == 1.0
    assert protocol.bootstrap_mean95([1, 3]) == protocol.bootstrap_mean95([1, 3])
