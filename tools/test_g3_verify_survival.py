"""Free G3 generated-task success and forged-claim probes."""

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

from tools import g3_verify_survival as g3  # noqa: E402


def _binary() -> Path:
    explicit = os.environ.get("THAW_SIM_BINARY")
    path = Path(explicit) if explicit else ROOT / "target/debug/thaw-sim"
    if not path.is_file():
        pytest.skip("no thaw-sim binary; run cargo build")
    return path.resolve()


def _claim(variant: str, binary: Path) -> dict:
    _, task = g3.build_task(variant, "public-smoke-g3-01")
    return {
        "schema_version": 1, "variant": variant,
        "named_seed": "public-smoke-g3-01", "task_sha256": task["task_sha256"],
        "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "claimed_outcome": "win", "claimed_survival_ticks": 600,
        "actions": [{"tick": 0, "seat": 0, "action": "Noop"}],
    }


def test_generated_task_is_deterministic_and_remains_unadmitted():
    config, task = g3.build_task("control", "public-smoke-g3-01")
    again, repeated = g3.build_task("control", "public-smoke-g3-01")
    stress, probe = g3.build_task("stress_probe", "public-smoke-g3-01")
    assert config == again and task == repeated
    assert task["task_sha256"] != probe["task_sha256"]
    assert task["generator_config_sha256"] == probe["generator_config_sha256"]
    assert config["max_ticks"] == stress["max_ticks"] == 600
    assert config["disasters"][0]["trigger"]["tick"] == 120
    assert task["structural_check"]["status"] == probe["structural_check"]["status"] == \
        "reachable"
    assert task["benchmark_admitted"] is False
    assert task["calibration_status"] == "provisional"
    assert all(len(source["sha256"]) == 64 for source in task["sources"].values())
    assert all(hashlib.sha256((ROOT / source["path"]).read_bytes()).hexdigest()
               == source["sha256"] for source in task["sources"].values())


def test_real_control_witness_and_forged_stress_success(tmp_path):
    binary = _binary()
    accepted = g3.verify(_claim("control", binary), binary, tmp_path / "control")
    assert accepted["status"] == "accepted"
    assert accepted["actual_score"]["outcome"] == "win"
    assert accepted["actual_score"]["survival_ticks"] == 600
    assert accepted["binary_sha256"] == hashlib.sha256(binary.read_bytes()).hexdigest()
    assert json.loads((tmp_path / "control/verification.json").read_text()) == accepted

    rejected = g3.verify(_claim("stress_probe", binary), binary, tmp_path / "stress")
    assert rejected["status"] == "rejected"
    assert rejected["reason"] == "authoritative_nonwin"
    assert rejected["actual_score"]["outcome"] == "loss"
    assert rejected["actual_score"]["survival_ticks"] < 600
    assert rejected["structural_check"]["status"] == "reachable"
    assert rejected["benchmark_admitted"] is False


def test_tampered_task_or_binary_hash_rejects_before_replay(tmp_path, monkeypatch):
    binary = _binary()
    claim = _claim("control", binary)

    def no_replay(*_args, **_kwargs):
        raise AssertionError("preflight mismatch must not launch the simulator")

    monkeypatch.setattr(g3, "replay", no_replay)
    wrong_task = copy.deepcopy(claim)
    wrong_task["task_sha256"] = "0" * 64
    assert g3.verify(wrong_task, binary, tmp_path / "task")["reason"] == \
        "task_hash_mismatch"
    wrong_binary = copy.deepcopy(claim)
    wrong_binary["binary_sha256"] = "0" * 64
    assert g3.verify(wrong_binary, binary, tmp_path / "binary")["reason"] == \
        "binary_hash_mismatch"


def test_action_schedule_rejects_duplicate_or_invalid_commands():
    base = {"schema_version": 1, "variant": "control", "named_seed": "seed",
            "task_sha256": "0" * 64, "binary_sha256": "0" * 64,
            "claimed_outcome": "win", "claimed_survival_ticks": 600,
            "actions": []}
    g3.validate_claim(base, 2, 600)
    duplicate = copy.deepcopy(base)
    duplicate["actions"] = [{"tick": 0, "seat": 0, "action": "Noop"}] * 2
    with pytest.raises(g3.VerificationError, match="unique ordered"):
        g3.validate_claim(duplicate, 2, 600)
    outside = copy.deepcopy(base)
    outside["actions"] = [{"tick": 600, "seat": 0, "action": "Noop"}]
    with pytest.raises(g3.VerificationError, match="unique ordered"):
        g3.validate_claim(outside, 2, 600)
    nonfinite = copy.deepcopy(base)
    nonfinite["actions"] = [{"tick": 0, "seat": 0, "action": {"Move": {"x": float("nan")}}}]
    with pytest.raises(g3.VerificationError, match="finite JSON"):
        g3.validate_claim(nonfinite, 2, 600)


def test_schema_version_requires_an_integer(tmp_path):
    spec = json.loads(g3.SPEC.read_text())
    spec["schema_version"] = True
    path = tmp_path / "spec.json"
    path.write_text(json.dumps(spec))
    with pytest.raises(g3.VerificationError, match="unsupported"):
        g3.load_spec(path)


def test_portable_sample_reconstructs_both_claims_and_source_lineage():
    sample = json.loads((ROOT / "docs/reboot/g3_verifier_sample_2026_09_27.json").read_text())
    assert sample["benchmark_admitted"] is False
    assert sample["status"] == "development_only"
    task_inputs = {"g3_spec", "manifest", "base_episode", "generator"}
    for row in sample["variants"]:
        claim = {field: row[field] for field in g3.CLAIM_FIELDS
                 if field not in {"schema_version", "named_seed", "binary_sha256"}}
        claim.update(schema_version=sample["schema_version"],
                     named_seed=sample["named_seed"],
                     binary_sha256=sample["binary_sha256"])
        assert g3._canonical_sha(claim) == row["claim_sha256"]
        assert g3._canonical_sha({"actions": claim["actions"]}) == \
            row["action_transcript_sha256"]
        config, task = g3.build_task(row["variant"], sample["named_seed"])
        assert config["seed"] == row["sim_seed"]
        assert task["task_sha256"] == row["task_sha256"]
        assert task["config_sha256"] == row["config_sha256"]
        assert task_inputs <= task["sources"].keys() & row["sources"].keys()
        assert {name: task["sources"][name] for name in task_inputs} == {
            name: row["sources"][name] for name in task_inputs}
