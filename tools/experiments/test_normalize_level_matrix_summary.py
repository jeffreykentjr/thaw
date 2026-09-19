from __future__ import annotations

import json

import pytest

from tools.experiments.normalize_level_matrix_summary import normalize_rows


def write_trace(root, condition, seed, attempt, *, outcome, tick):
    path = root / condition / "traces" / f"{condition}_s{seed}_a{attempt}.jsonl"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "action_name": "final_state",
        "action_result": outcome,
        "tick_after": tick,
    }) + "\n")
    return path


def test_recovers_action_budget_survival_without_mutating_raw_row(tmp_path):
    row = {
        "condition_id": "terra_L0_replay_f1",
        "seed": 2,
        "attempt": 1,
        "outcome": "action_budget_exhausted",
        "infra_excluded": False,
        "max_ticks": 18000,
        "survival_ticks": None,
        "survival_fraction": None,
    }
    write_trace(
        tmp_path, row["condition_id"], 2, 1,
        outcome="action_budget_exhausted", tick=12075,
    )

    normalized, repairs = normalize_rows([row], tmp_path)

    assert row["survival_ticks"] is None
    assert normalized[0]["survival_ticks"] == 12075
    assert normalized[0]["survival_fraction"] == 12075 / 18000
    assert normalized[0]["schema_version"] == 4
    assert normalized[0]["termination_class"] == "right_censored"
    assert normalized[0]["censored"] is True
    assert normalized[0]["censor_reason"] == "action_budget"
    assert normalized[0]["achieved_tick"] == 12075
    assert repairs[0]["survival_ticks"] == 12075
    assert len(repairs[0]["trace_sha256"]) == 64


def test_rejects_trace_outcome_mismatch(tmp_path):
    row = {
        "condition_id": "luna_L0_replay_f1",
        "seed": 8,
        "attempt": 1,
        "outcome": "action_budget_exhausted",
        "infra_excluded": False,
        "max_ticks": 18000,
        "survival_ticks": None,
    }
    write_trace(
        tmp_path, row["condition_id"], 8, 1,
        outcome="wall_budget_exhausted", tick=100,
    )

    with pytest.raises(ValueError, match="trace outcome mismatch"):
        normalize_rows([row], tmp_path)


def test_newer_schema_rows_are_not_relabeled(tmp_path):
    """A schema-5 row carries a pricing_basis; relabeling it as schema 4
    would let a reader misprice it as legacy_flat."""
    row = {
        "schema_version": 5, "condition_id": "terra_L1_paused", "seed": 1,
        "attempt": 1, "outcome": "win", "survival_ticks": 100, "max_ticks": 18000,
        "pricing_basis": "bedrock_list", "cost_usd": 0.13,
    }
    normalized, repairs = normalize_rows([row], tmp_path)
    assert normalized[0]["schema_version"] == 5
    assert normalized[0]["source_schema_version"] == 5
    assert normalized[0]["pricing_basis"] == "bedrock_list"
    assert repairs == []


def test_schema_migration_preserves_original_source_version(tmp_path):
    rows = [{
        "schema_version": 3,
        "source_schema_version": 2,
        "outcome": "loss",
        "infra_excluded": False,
        "survival_ticks": 12,
    }]
    normalized, repairs = normalize_rows(rows, tmp_path)
    assert repairs == []
    assert normalized[0]["schema_version"] == 4
    assert normalized[0]["source_schema_version"] == 2


def test_schema_6_behavior_columns_pass_through(tmp_path):
    row = {
        "condition_id": "terra_L1_paused",
        "seed": 3,
        "attempt": 1,
        "outcome": "win",
        "infra_excluded": False,
        "max_ticks": 18000,
        "survival_ticks": 18000,
        "survival_fraction": 1.0,
        "schema_version": 6,
        "deposits_total": 96,
        "deposits_by_4000": 16,
        "decision_efficiency": 0.55,
        "mean_throughput": 0.01,
    }
    normalized, _ = normalize_rows([row], tmp_path)
    out = normalized[0]
    assert out["schema_version"] == 6
    assert out["source_schema_version"] == 6
    assert out["deposits_total"] == 96
    assert out["deposits_by_4000"] == 16
    assert out["decision_efficiency"] == 0.55
    assert out["mean_throughput"] == 0.01
