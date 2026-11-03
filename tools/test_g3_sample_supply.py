"""Checks for the fixed public generated supply sample."""

from __future__ import annotations

from copy import deepcopy
import os
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import g3_sample_supply as sample  # noqa: E402
from tools import g3_verify_supply as supply  # noqa: E402
from tools import generate_spatial_episode  # noqa: E402


def binary_path() -> Path:
    candidate = Path(os.environ.get("THAW_SIM_BINARY", ROOT / "target/debug/thaw-sim"))
    if not candidate.is_file():
        pytest.skip("no matching thaw-sim binary; run cargo build")
    return candidate.resolve()


def test_failure_explanation():
    actual = {"delivered": False, "gather_tick": 20,
              "process_tick": None, "deposit_tick": None}
    assert sample.failure_reason({"reason": None}, actual) == \
        "no verified HeatCell process"
    assert sample.failure_reason({"reason": "deadline_before_delivery"}, actual) == \
        "deadline_before_delivery; no verified HeatCell process"
    assert sample.failure_reason({"reason": "deadline_before_delivery",
                                  "raw_type": "CryoCrystal"}, actual) == \
        "deadline_before_delivery; selected CryoCrystal instead of GeothermalOre; " \
        "no verified HeatCell process"
    assert sample.failure_reason({"reason": None}, {**actual, "delivered": True}) is None


def test_task_admission_uses_optimistic_source_trip():
    spec = supply.load_spec()
    config, _ = generate_spatial_episode.generate("train", "supply-train-02")
    config["max_ticks"] = spec["deadline_tick"]
    reason = supply.task_admission_rejection(config, spec)
    assert reason == ("optimistic GeothermalOre source trip needs at least "
                      "1222.6 movement ticks; deadline is 900")

    task_config, _ = supply.admit_task("supply-train-02")
    spawn = task_config["agents"]["spawn_zone"]
    ore = next(resource for resource in task_config["resources"]
               if resource["resource_type"] == "geothermal_ore"
               and resource["zone_id"] == spawn)
    assert ore["requires_thaw_level"] == 0.0
    assert supply.task_admission_rejection(task_config, spec) is None

    reachable_spawn_ore = deepcopy(config)
    spawn_ore = next(resource for resource in reachable_spawn_ore["resources"]
                     if resource["resource_type"] == "geothermal_ore"
                     and resource["zone_id"] == reachable_spawn_ore["agents"]["spawn_zone"])
    spawn_ore["requires_thaw_level"] = 0.0
    assert supply.task_admission_rejection(reachable_spawn_ore, spec) is None

    future_thaw = deepcopy(config)
    future_thaw["thaw"]["thaw_rate"] = 0.0001
    assert supply.task_admission_rejection(future_thaw, spec) is None

    faster_travel = deepcopy(config)
    faster_travel["params"]["movement_speed"] = 1.0
    assert supply.task_admission_rejection(faster_travel, spec) is None

    for seed in sample.SEEDS:
        admitted, _ = supply.admit_task(seed)
        if seed != "supply-train-02":
            original, _ = generate_spatial_episode.generate("train", seed)
            original["max_ticks"] = spec["deadline_tick"]
            assert admitted == original


@pytest.mark.local_validation
def test_targeted_reference_changes_raw_choice_without_changing_verifier(tmp_path):
    binary = binary_path()
    claim, attempt = supply.record_reference_attempt("supply-train-02", binary,
                                                     tmp_path / "reference")
    assert attempt["reason"].startswith("wrong_good:")
    assert attempt["raw_type"] == "CryoCrystal"
    assert claim["actions"]
    report = supply.verify(claim, binary, tmp_path / "verified")
    assert report["status"] == "rejected"
    assert report["reason"] == "authoritative_non_delivery"
    assert report["actions"] == claim["actions"]
    assert sample.failure_reason(attempt, report["actual_result"]).startswith(
        "wrong_good:")

    targeted_claim, targeted_attempt = supply.record_reference_attempt(
        "supply-train-02", binary, tmp_path / "targeted", desired_good="HeatCell")
    assert targeted_attempt["raw_type"] == "GeothermalOre"
    assert targeted_attempt["reason"] == "deadline_before_delivery: return"
    assert targeted_claim["actions"] != claim["actions"]
    targeted = supply.verify(targeted_claim, binary, tmp_path / "targeted_verified")
    assert targeted["status"] == "rejected"
    assert targeted["reason"] == "authoritative_non_delivery"
    assert targeted["actual_result"]["deposit_tick"] is None



@pytest.mark.local_validation
def test_gated_spawn_ore_task_delivers_and_passive_control_fails(tmp_path):
    binary = binary_path()
    claim, attempt = supply.record_reference_attempt(
        "supply-train-02", binary, tmp_path / "spawn", desired_good="HeatCell",
        gather_at_spawn=True)
    assert claim["actions"][0]["tick"] == 1
    assert "Gather" in claim["actions"][0]["action"]
    assert attempt["raw_type"] == "GeothermalOre"
    assert attempt["reason"] is None
    report = supply.verify(claim, binary, tmp_path / "verified")
    assert report["status"] == "accepted"
    assert report["reason"] == "authoritative_delivery"
    assert report["actual_result"]["deposit_tick"] <= supply.load_spec()["deadline_tick"]

    config, _ = supply.build_task("supply-train-02")
    passive = {**claim, "actions": [
        {"tick": 1, "seat": seat, "action": "Noop"}
        for seat in range(config["agents"]["count"])]}
    control = supply.verify(passive, binary, tmp_path / "noop_verified")
    assert control["status"] == "rejected"
    assert control["reason"] == "authoritative_non_delivery"


@pytest.mark.local_validation
def test_visible_spawn_ore_shortens_trip_and_verifier_accepts(tmp_path):
    binary = binary_path()
    claim, attempt = supply.record_reference_attempt(
        "supply-train-04", binary, tmp_path / "spawn", desired_good="HeatCell",
        gather_at_spawn=True)
    assert claim["actions"][0]["tick"] == 1
    assert "Gather" in claim["actions"][0]["action"]
    assert attempt["raw_type"] == "GeothermalOre"
    assert attempt["reason"] is None
    report = supply.verify(claim, binary, tmp_path / "verified")
    assert report["status"] == "accepted"
    assert report["reason"] == "authoritative_delivery"
    assert report["actual_result"]["deposit_tick"] == 585

    config, _ = supply.build_task("supply-train-04")
    passive = {**claim, "actions": [
        {"tick": 1, "seat": seat, "action": "Noop"}
        for seat in range(config["agents"]["count"])]}
    control = supply.verify(passive, binary, tmp_path / "noop_verified")
    assert control["status"] == "rejected"
    assert control["reason"] == "authoritative_non_delivery"
