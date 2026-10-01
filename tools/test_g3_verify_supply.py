"""Free replay checks for the provisional generated supply task."""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import g3_verify_supply as supply  # noqa: E402


def binary_path() -> Path:
    candidate = Path(os.environ.get("THAW_SIM_BINARY", ROOT / "target/debug/thaw-sim"))
    if not candidate.is_file():
        pytest.skip("no matching thaw-sim binary; run cargo build")
    return candidate.resolve()


def test_task_is_bounded_deterministic_and_unadmitted():
    config, task = supply.build_task("sample-04")
    assert (config, task) == supply.build_task("sample-04")
    assert config["max_ticks"] == 900
    assert task["travel_check"]["outpost_zone"] != task["travel_check"]["spawn_zone"]
    assert task["benchmark_admitted"] is False
    assert task["sample_role"] == "public_development_only"
    assert supply.build_task("local-nav-01")[1]["task_sha256"] != task["task_sha256"]
    filter_config, filter_task = supply.build_task("local-nav-01", "filter_compound")
    assert filter_config["max_ticks"] == 900
    assert filter_task["task_sha256"] != supply.build_task("local-nav-01")[1]["task_sha256"]
    assert supply.load_spec("filter_compound")["subsystem"] == "biofilter"


def test_replayed_reference_and_forged_noop_control(tmp_path):
    binary = binary_path()
    claim = supply.reference_claim("sample-04", binary, tmp_path / "reference")
    assert len(claim["actions"]) <= supply.MAX_ACTIONS
    assert {next(iter(row["action"])) for row in claim["actions"]} >= \
        {"Move", "Gather", "Process", "Deposit"}
    accepted = supply.verify(claim, binary, tmp_path / "accepted")
    assert accepted["status"] == "accepted"
    assert "goal" not in accepted
    assert accepted["actions"] == claim["actions"]
    assert {key for key in accepted if key.endswith("_sha256")} == \
        {"task_sha256", "binary_sha256"}
    assert accepted["actual_result"]["gather_tick"] < \
        accepted["actual_result"]["process_tick"] < \
        accepted["actual_result"]["deposit_tick"] <= 900
    assert accepted["actual_result"]["buffer_after"] > \
        accepted["actual_result"]["buffer_before"]
    assert json.loads((tmp_path / "accepted/verification.json").read_text()) == accepted

    forged = copy.deepcopy(claim)
    forged["actions"] = [{"tick": 1, "seat": seat, "action": "Noop"}
                         for seat in (0, 1)]
    rejected = supply.verify(forged, binary, tmp_path / "forged")
    assert rejected["status"] == "rejected"
    assert rejected["reason"] == "authoritative_non_delivery"
    assert rejected["actual_result"]["deposit_tick"] is None
    assert rejected["actual_result"]["stop_tick"] == 900
    assert rejected["actual_result"]["terminal_outcome"] == "win"


def test_hash_mismatch_rejects_before_simulator(tmp_path, monkeypatch):
    binary = binary_path()
    _, task = supply.build_task("sample-04")
    claim = {"schema_version": 1, "named_seed": "sample-04",
             "task_sha256": task["task_sha256"],
             "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
             "claimed_result": "delivered", "actions": []}

    def no_sim(*_args, **_kwargs):
        raise AssertionError("hash mismatch must not launch a simulator")

    monkeypatch.setattr(supply, "run_episode", no_sim)
    wrong_task = {**claim, "task_sha256": "0" * 64}
    assert supply.verify(wrong_task, binary, tmp_path / "task")["reason"] == \
        "task_hash_mismatch"
    wrong_binary = {**claim, "binary_sha256": "0" * 64}
    assert supply.verify(wrong_binary, binary, tmp_path / "binary")["reason"] == \
        "binary_hash_mismatch"


def test_schedule_and_good_quantity_checks():
    base = {"schema_version": 1, "named_seed": "seed", "task_sha256": "0" * 64,
            "binary_sha256": "0" * 64, "claimed_result": "delivered", "actions": []}
    supply.validate_claim(base, 900, 2)
    for actions in ([{"tick": 1, "seat": 0, "action": "Noop"}] * 2,
                    [{"tick": 900, "seat": 0, "action": "Noop"}],
                    [{"tick": 1, "seat": 2, "action": "Noop"}]):
        with pytest.raises(supply.SupplyVerificationError, match="unique ordered"):
            supply.validate_claim({**base, "actions": actions}, 900, 2)
    previous = {"tick": 40, "self_state": {"inventory": [
        {"item_type": "HeatCell", "quantity": 2}]},
        "base_status": {"thermal": {"buffer": 10.0}}}
    after = {"tick": 41, "self_state": {"inventory": [
        {"item_type": "HeatCell", "quantity": 1}]},
        "base_status": {"thermal": {"buffer": 11.0}},
        "last_action_outcome": {"action_submitted": {"action_type": "deposit"},
                                "result": "success", "outcome_tick": 41}}
    progress = {"gather_tick": 10, "process_tick": 30, "deposit_tick": None,
                "buffer_before": None, "buffer_after": None}
    supply.score_transition(previous, after, supply.load_spec(), progress)
    assert progress["deposit_tick"] is None


def test_filter_compound_delivery_and_noop_control(tmp_path):
    binary = binary_path()
    claim = supply.reference_claim(
        "local-nav-01", binary, tmp_path / "reference",
        goal="filter_compound", gather_at_spawn=True)
    assert claim["goal"] == "filter_compound"
    assert {next(iter(row["action"])) for row in claim["actions"]} >= \
        {"Gather", "Move", "Process", "Deposit"}
    accepted = supply.verify(claim, binary, tmp_path / "accepted")
    actual = accepted["actual_result"]
    assert accepted["status"] == "accepted"
    assert accepted["goal"] == "filter_compound"
    assert actual["gather_tick"] < actual["process_tick"] < actual["deposit_tick"] <= 900
    assert actual["buffer_after"] > actual["buffer_before"]

    control = {**claim, "actions": [
        {"tick": 1, "seat": seat, "action": "Noop"} for seat in (0, 1)]}
    rejected = supply.verify(control, binary, tmp_path / "noop")
    assert rejected["status"] == "rejected"
    assert rejected["reason"] == "authoritative_non_delivery"
    assert rejected["actual_result"]["deposit_tick"] is None

    wrong_goal = {**claim, "goal": "heat_cell"}
    mismatch = supply.verify(wrong_goal, binary, tmp_path / "wrong_goal")
    assert mismatch["reason"] == "task_hash_mismatch"


def test_filter_goal_requires_its_good_and_biofilter_change():
    spec = supply.load_spec("filter_compound")
    progress = {"gather_tick": 10, "process_tick": 20, "deposit_tick": None,
                "buffer_before": None, "buffer_after": None}
    before = {"tick": 40, "self_state": {"inventory": [
        {"item_type": "HeatCell", "quantity": 2}]},
        "base_status": {"thermal": {"buffer": 10.0}, "biofilter": {"buffer": 10.0}}}
    after = {"tick": 41, "self_state": {"inventory": []},
             "base_status": {"thermal": {"buffer": 12.0},
                             "biofilter": {"buffer": 10.0}},
             "last_action_outcome": {"action_submitted": {"action_type": "deposit"},
                                     "result": "success", "outcome_tick": 41}}
    supply.score_transition(before, after, spec, progress)
    assert progress["deposit_tick"] is None
    before["self_state"]["inventory"][0]["item_type"] = "FilterCompound"
    supply.score_transition(before, after, spec, progress)
    assert progress["deposit_tick"] is None
    after["base_status"]["biofilter"]["buffer"] = 12.0
    supply.score_transition(before, after, spec, progress)
    assert progress["deposit_tick"] == 41
