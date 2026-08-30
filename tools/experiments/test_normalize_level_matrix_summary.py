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
