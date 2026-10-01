"""Tests for the pure helpers of analyze_supplementary.py.

Run: .venv/bin/python -m pytest -q rebuttal/runs/arxiv_supplementary_20260928/test_analyze_supplementary.py
"""

import importlib.util
import sys
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "analyze_supplementary", Path(__file__).resolve().parent / "analyze_supplementary.py")
an = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = an  # dataclasses look the module up
_spec.loader.exec_module(an)

COND = "luna6m_CORRQ_x"


def _row(seed, attempt, outcome, s=0.5, **kw):
    return dict(condition_id=COND, seed=seed, attempt=attempt, outcome=outcome,
                survival_fraction=s, **kw)


def test_accept_rows_takes_latest_settled_attempt_and_excludes_failures():
    rows = [
        _row(1, 1, "provider_failure", infra_excluded=True),
        _row(1, 2, "loss", 0.4),
        _row(2, 1, "infrastructure_failure", infra_excluded=True),
        _row(2, 2, "provider_failure", infra_excluded=True),
        _row(3, 1, "win", 1.0),
        _row(3, 2, "loss", 0.7),
        _row(4, 1, "win", 1.0, pricing_basis="fake"),
        dict(_row(5, 1, "win", 1.0), condition_id="other"),
    ]
    accepted, excluded = an.accept_rows(rows, COND)
    assert sorted(accepted) == [1, 3]
    assert accepted[1]["survival_fraction"] == 0.4
    assert accepted[3]["attempt"] == 2
    assert len(excluded) == 3
    accepted, _ = an.accept_rows(rows, COND, seeds={3})
    assert sorted(accepted) == [3]


def test_bootstrap_is_seeded_and_constant_input_is_degenerate():
    assert an.boot_mean_ci([]) is None
    assert an.boot_mean_ci([1.0, 1.0, 1.0]) == [1.0, 1.0]
    vals = [0.1, 0.5, 0.9, 0.3]
    assert an.boot_mean_ci(vals) == an.boot_mean_ci(vals)
    lo, hi = an.boot_mean_ci(vals)
    assert lo < sum(vals) / 4 < hi


def test_paired_effect_uses_common_seeds_only():
    a = {1: 1.0, 2: 0.8, 3: 0.6}
    b = {2: 0.5, 3: 0.6, 4: 0.1}
    eff = an.paired_effect(a, b)
    assert eff["seeds"] == [2, 3]
    assert eff["mean"] == pytest.approx(0.15)
    assert an.paired_effect(a, b, seeds=[3])["mean"] == 0.0
    assert an.paired_effect({1: 1.0}, {2: 1.0}) is None


def test_arm_summary_coverage():
    rows = {1: dict(survival_fraction=1.0, cost_usd=0.5, compaction_count=10,
                    compaction_summary_failures=1, summary_max_output_tokens=4000),
            3: dict(survival_fraction=0.5, cost_usd=0.3)}
    arm = an.arm_summary(rows, range(1, 4))
    assert arm["n"] == 2 and arm["planned"] == 3 and not arm["complete"]
    assert arm["missing_seeds"] == [2]
    assert arm["wins"] == 1
    assert arm["compactions"] == 10 and arm["incomplete_summaries"] == 1
    assert arm["summary_caps"] == [4000]
    empty = an.arm_summary({}, range(1, 3))
    assert empty["n"] == 0 and empty["mean"] is None and empty["ci95"] is None


def _decide(gap, detected=0, shift=None, detected_old=0, null_mean=1.0):
    return an.summary_cap_decision(gap, detected, 10, null_mean, 10, 0, 300,
                                   shift, detected_old, True)


def test_summary_cap_decision_rule():
    persists = {"mean": 0.16, "lo": 0.03, "hi": 0.29}
    assert _decide(persists, detected=2)["verdict"] == "gap persists"
    assert _decide(persists, detected=3)["verdict"] == "report both"
    assert _decide(persists, detected=4)["verdict"] == "gap closes"
    closes = {"mean": 0.05, "lo": -0.05, "hi": 0.15}
    assert _decide(closes)["verdict"] == "gap closes"
    wide = {"mean": 0.10, "lo": -0.02, "hi": 0.22}
    assert _decide(wide)["verdict"] == "report both"
    assert _decide(None)["verdict"] == "no data"
    assert _decide(persists, null_mean=0.9)["null_requirement_met"] is False
    assert _decide(persists)["cap_material"] is False
    assert _decide(persists, shift={"mean": 0.1, "lo": 0.02, "hi": 0.2})["cap_material"] is True
    assert _decide(persists, detected=1, detected_old=0)["cap_material"] is True


def test_macro_names_and_formatting():
    assert an.macro_name("Luna", "FogOpen", "Mean") == "\\sxLunaFogOpenMean"
    with pytest.raises(ValueError):
        an.macro_name("Spec64")
    assert an.fmt_signed(0.1624) == "+0.162"
    assert an.fmt_signed(-0.0421) == "$-$0.042"
    assert an.fmt_signed(-0.0001) == "0.000"
    assert an.fmt_frac(None) == an.MISSING
    assert an.fmt_int(1570) == "1{,}570"


def test_merge_macros_preserves_existing_and_replaces_block():
    existing = "% header\n\\newcommand{\\sxTputA}{1} % src\n"
    block = [an.macro_line("\\sxNewA", "2", "s")]
    once = an.merge_macros(existing, block)
    assert "\\sxTputA}{1}" in once and "\\sxNewA}{2}" in once
    twice = an.merge_macros(once, [an.macro_line("\\sxNewA", "3", "s")])
    assert twice.count(an.BEGIN_MARK) == 1
    assert "\\sxNewA}{3}" in twice and "\\sxNewA}{2}" not in twice
    assert twice.startswith("% header\n\\newcommand{\\sxTputA}{1}")
    with pytest.raises(ValueError):
        an.merge_macros(existing, [an.macro_line("\\sxTputA", "9", "s")])


def test_ledger_totals_uses_latest_row_per_key():
    rows = [
        {"key": "b1:c:seed=1", "status": "reserved", "reserved_usd": 0.7},
        {"key": "b1:c:seed=1", "status": "settled", "actual_usd": 0.4},
        {"key": "b1:c:seed=2", "status": "reserved", "reserved_usd": 0.7},
        {"key": "b2:c:seed=1", "status": "reserved", "reserved_usd": 0.5},
        {"key": "b2:c:seed=1", "status": "orphaned", "reserved_usd": 0.5},
    ]
    t = an.ledger_totals(rows)
    assert t["settled_usd"] == pytest.approx(0.4)
    assert t["open_reserved_usd"] == pytest.approx(1.2)
    assert t["by_batch"]["b1"]["settled"] == 1 and t["by_batch"]["b1"]["open"] == 1
