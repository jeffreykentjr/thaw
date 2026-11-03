"""Pinned provisional scripted ladder reference and cheap live sentinel."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.sim_manager import _find_thaw_sim_binary  # noqa: E402
from tools import run_r7_reference as reference  # noqa: E402
from tools import compare_ladder_controls as paired  # noqa: E402
from tools.measure_ladder import LadderError  # noqa: E402


def test_portable_result_excludes_paths_and_timing(tmp_path):
    log = tmp_path / "result.log"
    result = {"agent": "heuristic", "seed": 42, "variant": reference.VARIANT,
              "synchronous": True, "outcome": "win", "survival_ticks": 3000,
              "steps": 127, "total_reward": 22.0755}
    log.write_text("RESULT_JSON: " + json.dumps(result) + "\n")
    run = {"log": str(log), "seed": 42, "outcome": "win",
           "survival_ticks": 3000, "config_sha256": "config",
           "scenario_sha256": "scenario", "wall_seconds": 100.0}
    first = reference.portable_run("classic_candidate", run)
    run["wall_seconds"] = 200.0
    assert reference.portable_run("classic_candidate", run) == first
    result["steps"] = 128
    log.write_text("RESULT_JSON: " + json.dumps(result) + "\n")
    assert reference.portable_run("classic_candidate", run)["result_sha256"] != first[
        "result_sha256"]
    result["outcome"] = "loss"
    log.write_text("RESULT_JSON: " + json.dumps(result) + "\n")
    with pytest.raises(LadderError, match="disagrees"):
        reference.portable_run("classic_candidate", run)


def test_pinned_reference_tracks_sources_and_all_provisional_tiers():
    pinned = json.loads(reference.REFERENCE.read_text())
    current = reference.source_hashes()
    assert set(pinned["source_sha256"]) == set(reference.POLICY_SOURCES) | {
        reference.PARSER_SOURCE}
    assert all(pinned["source_sha256"][path] == current[path]
               for path in reference.PINNED_SOURCES)
    assert "tools/scenario_manifest.py" in pinned["source_sha256"]
    for path in ("tools/baselines/_dispatch_reward.py",
                 "tools/baselines/fog_memory.py", reference.PARSER_SOURCE):
        assert path in reference.PINNED_SOURCES
    assert set(reference.UNPINNED_REFERENCE_SOURCES) <= set(reference.POLICY_SOURCES)
    assert set(reference.UNPINNED_REFERENCE_SOURCES).isdisjoint(reference.PINNED_SOURCES)
    assert [run["tier"] for run in pinned["runs"]] == [
        "classic_candidate", "intermediate_route", "flagship_route"]
    assert all(run["seed"] == reference.SEED for run in pinned["runs"])
    reference.compare_reference(pinned, pinned)
    altered = json.loads(json.dumps(pinned))
    altered["runs"][0]["steps"] += 1
    with pytest.raises(LadderError, match="classic_candidate"):
        reference.compare_reference(altered, pinned)
    altered = json.loads(json.dumps(pinned))
    altered["source_sha256"]["tools/baselines/fog_memory.py"] = "0" * 64
    with pytest.raises(LadderError, match="fog_memory.py"):
        reference.compare_reference(altered, pinned)
    for path in ("openreward/zmq_bridge.py", "openreward/sim_manager.py",
                 "openreward/fauna_text.py"):
        altered = json.loads(json.dumps(pinned))
        altered["source_sha256"][path] = "0" * 64
        reference.compare_reference(altered, pinned)


@pytest.mark.local_validation
def test_classic_live_ci_sentinel(tmp_path):
    try:
        binary = Path(_find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    report = reference.run(binary, tmp_path, ci_sentinel=True)
    assert [run["tier"] for run in report["runs"]] == ["classic_candidate"]
    assert report["reference_check"] == "matched"
    assert (tmp_path / "reference_report.json").is_file()


def test_paired_control_reuses_exact_heuristic_config_and_checks_passive_result(
        tmp_path, monkeypatch):
    config = tmp_path / "classic.toml"
    config.write_text("max_ticks = 3000\n")
    binary = tmp_path / "thaw-sim"
    binary.write_text("binary")
    heuristic = {"seed": 42, "config": str(config), "max_ticks": 3000,
                 "outcome": "win", "survival_ticks": 3000, "wall_seconds": 7.0}
    calls = []

    def fake_measure(registry, seeds, selected_binary, out_dir, timeout, selected):
        calls.append((registry, seeds, selected_binary, out_dir, timeout, selected))
        out_dir.mkdir(parents=True)
        return {"tiers": [{"id": "classic_candidate", "runs": [heuristic]}]}

    def fake_run(command, selected_binary, log_path, timeout):
        assert command[command.index("--config") + 1] == str(config.resolve())
        assert command[command.index("--seed") + 1] == "42"
        assert selected_binary == binary.resolve()
        assert timeout == 30
        assert log_path.name == "classic_candidate_s42_passive.log"
        result_path = Path(command[command.index("--out") + 1])
        result_path.write_text(json.dumps({
            "config": str(config.resolve()), "seed": 42, "binary": str(binary.resolve()),
            "max_ticks": 3000, "outcome": "loss", "survival_ticks": 2000,
        }))
        return {"outcome": "loss", "survival_ticks": 2000, "wall_seconds": 6.0}

    monkeypatch.setattr(paired, "measure", fake_measure)
    monkeypatch.setattr(paired, "run_scripted", fake_run)
    rows = paired.compare(paired.DEFAULT_REGISTRY, [42], binary,
                          tmp_path / "paired", 30, {"classic_candidate"})
    assert calls[0][1] == [42]
    assert rows == [{"tier": "classic_candidate", "seed": 42, "max_ticks": 3000,
                     "heuristic": {"outcome": "win", "survival_ticks": 3000,
                                   "wall_seconds": 7.0},
                     "passive": {"outcome": "loss", "survival_ticks": 2000,
                                 "wall_seconds": 6.0}}]

    def stale_result(command, selected_binary, log_path, timeout):
        result = fake_run(command, selected_binary, log_path, timeout)
        result_path = Path(command[command.index("--out") + 1])
        payload = json.loads(result_path.read_text())
        payload["seed"] = 123
        result_path.write_text(json.dumps(payload))
        return result

    monkeypatch.setattr(paired, "run_scripted", stale_result)
    with pytest.raises(LadderError, match="disagrees with matched run"):
        paired.compare(paired.DEFAULT_REGISTRY, [42], binary,
                       tmp_path / "paired2", 30, {"classic_candidate"})
