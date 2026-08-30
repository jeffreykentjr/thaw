"""Tests for the phase-1 survival-curve analysis builder (S6)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.experiments.analyze_level_matrix import (
    build_analysis,
    fall_points,
    km_curve,
)

MAX_TICKS = 3000


def _row(
    controller: str,
    level: str,
    cadence_arm: str,
    seed: int,
    outcome: str,
    survival_ticks,
    *,
    attempt: int = 1,
    realized_mean_gap: float | None = 1.0,
    infra_excluded: bool = False,
    plan_divergence: bool = False,
    stratum: str = "scripted",
    cadence_nominal=None,
    gap_unit: str | None = None,
    cadence_mode: str | None = None,
) -> dict:
    survival_fraction = (
        None if survival_ticks is None else survival_ticks / MAX_TICKS
    )
    return {
        "schema_version": 1,
        "batch_id": "test",
        "condition_id": f"{controller}_{level}_{cadence_arm}",
        "controller": controller,
        "stratum": stratum,
        "level": level,
        "config": f"{level.lower()}_6x",
        "max_ticks": MAX_TICKS,
        "cadence_arm": cadence_arm,
        "cadence_nominal": cadence_nominal,
        "seed": seed,
        "attempt": attempt,
        "outcome": outcome,
        "survival_ticks": survival_ticks,
        "survival_fraction": survival_fraction,
        "realized_mean_gap": realized_mean_gap,
        "gap_unit": gap_unit,
        "cadence_mode": cadence_mode,
        "infra_excluded": infra_excluded,
        "plan_divergence": plan_divergence,
    }


def _write(tmp_path: Path, rows: list[dict]) -> Path:
    path = tmp_path / "summary.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return path


def _cell(analysis: dict, controller: str, level: str, arm: str) -> dict:
    for cell in analysis["cells"]:
        if (
            cell["controller"] == controller
            and cell["level"] == level
            and cell["cadence_arm"] == arm
        ):
            return cell
    raise AssertionError(f"cell not found: {controller}/{level}/{arm}")


def test_build_analysis_combines_multiple_summary_files(tmp_path):
    first_dir = tmp_path / "first"
    second_dir = tmp_path / "second"
    first_dir.mkdir()
    second_dir.mkdir()
    first = _write(
        first_dir, [_row("heuristic", "L0", "k1", 1, "win", MAX_TICKS)]
    )
    second = _write(
        second_dir, [_row("heuristic", "L0", "k1", 2, "win", MAX_TICKS)]
    )

    analysis = build_analysis([first, second], base_seed=1, repeats=20)

    assert analysis["raw_attempts"] == 2
    assert analysis["latest_attempts"] == 2
    assert analysis["source"] == [str(first), str(second)]


def test_deterministic_zero_variance_cell_has_no_interval(tmp_path):
    # Five seeds, all loss at the same tick: S is constant (variance 0). #190:
    # flagged deterministic, NO interval on median S or P(S=1).
    rows = [
        _row("heuristic", "L0", "k1", seed, "loss", 1500)
        for seed in range(1, 6)
    ]
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=200)
    cell = _cell(analysis, "heuristic", "L0", "k1")
    assert cell["deterministic"] is True
    assert cell["median_s"] == 0.5
    assert cell["median_s_ci95"] is None
    assert cell["p_s1"] == 0.0
    assert cell["p_s1_wilson95"] is None


def test_all_wins_median_one_and_mass_at_one(tmp_path):
    # Censoring mass at S = 1: every episode is a win (right-censored at
    # max_ticks). median S == 1.0 and P(S=1) == 1.0.
    rows = [
        _row("dp_replay", "L0", "k1", seed, "win", MAX_TICKS)
        for seed in range(1, 8)
    ]
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=200)
    cell = _cell(analysis, "dp_replay", "L0", "k1")
    assert cell["median_s"] == 1.0
    assert cell["p_s1"] == 1.0
    # All-wins is zero-variance: flagged, no interval.
    assert cell["deterministic"] is True
    assert cell["p_s1_wilson95"] is None
    # KM curve stays at 1.0 (no death events; wins are censored).
    ticks = cell["km_curve"]
    assert ticks[0] == {"tick": 0, "survival": 1.0, "at_risk": 7, "deaths": 0}
    assert all(point["survival"] == 1.0 for point in ticks)


def test_stochastic_cell_gets_intervals(tmp_path):
    # Mixed wins and deaths: variance is nonzero, so Wilson and a bootstrap CI
    # both appear, and the cell is not flagged deterministic.
    outcomes = [
        ("win", MAX_TICKS),
        ("win", MAX_TICKS),
        ("loss", 900),
        ("loss", 1500),
        ("action_budget_exhausted", 2100),
    ]
    rows = [
        _row("terra", "L1", "paused", seed, outcome, ticks, stratum="llm")
        for seed, (outcome, ticks) in enumerate(outcomes, start=1)
    ]
    analysis = build_analysis(_write(tmp_path, rows), base_seed=7, repeats=1000)
    cell = _cell(analysis, "terra", "L1", "paused")
    assert cell["deterministic"] is False
    assert cell["p_s1"] == 0.4
    assert cell["p_s1_wilson95"] is not None
    lo, hi = cell["p_s1_wilson95"]
    assert 0.0 <= lo < 0.4 < hi <= 1.0
    assert cell["median_s_ci95"] is not None
    # Capability failures are KEPT (they are the measurement): n counts all 5.
    assert cell["n"] == 5


def test_exclusion_accounting_and_plan_divergence_flag(tmp_path):
    rows = []
    # Four good capability measurements (kept).
    for seed, (outcome, ticks) in enumerate(
        [("win", MAX_TICKS), ("loss", 1200), ("loss", 800), ("win", MAX_TICKS)],
        start=1,
    ):
        rows.append(_row("dp_replay", "L1", "k24", seed, outcome, ticks))
    # One infra failure (excluded from denominators, tallied).
    rows.append(
        _row(
            "dp_replay", "L1", "k24", 5, "infrastructure_failure", None,
            infra_excluded=True,
        )
    )
    # One smoke seed-0 row (never in any denominator).
    rows.append(_row("dp_replay", "L1", "k24", 0, "win", MAX_TICKS))
    # One plan_divergence episode (invalidates that episode; flags the cell).
    rows.append(
        _row(
            "dp_replay", "L1", "k24", 6, "plan_divergence", 700,
            plan_divergence=True,
        )
    )
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=200)
    cell = _cell(analysis, "dp_replay", "L1", "k24")
    acc = cell["accounting"]
    assert cell["n"] == 4
    assert acc["included"] == 4
    assert acc["infra"] == 1
    assert acc["smoke"] == 1
    assert acc["plan_divergence"] == 1
    assert cell["plan_divergence_flagged"] is True
    # Excluded rows do not enter the S denominator.
    assert set(cell["s_values_by_seed"]) == {"1", "2", "3", "4"}
    assert cell["infra_fraction"] == 1 / 6


def test_infra_over_threshold_marks_cell_invalid(tmp_path):
    rows = [_row("terra", "L0", "rt_f2", 1, "win", MAX_TICKS, stratum="llm")]
    for seed in range(2, 6):
        rows.append(
            _row(
                "terra", "L0", "rt_f2", seed, "provider_failure", None,
                infra_excluded=True, stratum="llm",
            )
        )
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=200)
    cell = _cell(analysis, "terra", "L0", "rt_f2")
    assert cell["infra_fraction"] == 4 / 5
    assert cell["cell_invalid_infra"] is True


def test_latest_attempt_wins(tmp_path):
    # Two attempts for the same (condition, seed): the later attempt is kept.
    rows = [
        _row("heuristic", "L0", "k8", 1, "loss", 600, attempt=1),
        _row("heuristic", "L0", "k8", 1, "win", MAX_TICKS, attempt=2),
        _row("heuristic", "L0", "k8", 2, "loss", 1500, attempt=1),
    ]
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=200)
    cell = _cell(analysis, "heuristic", "L0", "k8")
    assert cell["n"] == 2
    assert cell["s_values_by_seed"]["1"] == 1.0


def test_bootstrap_determinism(tmp_path):
    outcomes = [
        ("win", MAX_TICKS),
        ("loss", 2400),
        ("loss", 1500),
        ("loss", 900),
        ("action_budget_exhausted", 300),
        ("win", MAX_TICKS),
    ]
    rows = [
        _row("luna", "L1", "paused", seed, outcome, ticks, stratum="llm")
        for seed, (outcome, ticks) in enumerate(outcomes, start=1)
    ]
    path = _write(tmp_path, rows)
    first = build_analysis(path, base_seed=42, repeats=5000)
    second = build_analysis(path, base_seed=42, repeats=5000)
    ci_first = _cell(first, "luna", "L1", "paused")["median_s_ci95"]
    ci_second = _cell(second, "luna", "L1", "paused")["median_s_ci95"]
    assert ci_first == ci_second
    assert ci_first is not None
    # A different seed is allowed to differ; determinism is per (input, seed).
    third = build_analysis(path, base_seed=43, repeats=5000)
    ci_third = _cell(third, "luna", "L1", "paused")["median_s_ci95"]
    assert ci_third is not None


def test_fall_point_bracket_on_monotone_grid(tmp_path):
    # Three arms with increasing realized gap and decreasing median S. The
    # median crosses 0.5 between the gap-8 and gap-24 arms.
    def cell_rows(arm, gap, s_list):
        out = []
        for seed, s in enumerate(s_list, start=1):
            ticks = round(s * MAX_TICKS)
            outcome = "win" if s >= 1.0 else "loss"
            out.append(
                _row(
                    "heuristic", "L1", arm, seed, outcome, ticks,
                    realized_mean_gap=gap,
                )
            )
        return out

    rows = []
    rows += cell_rows("k1", 1.0, [1.0, 1.0, 1.0, 1.0, 1.0])
    rows += cell_rows("k8", 8.0, [1.0, 1.0, 0.7, 0.2, 0.1])   # median 0.7
    rows += cell_rows("k24", 24.0, [0.6, 0.4, 0.2, 0.1, 0.05])  # median 0.2
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=200)
    fp = [
        entry
        for entry in analysis["fall_points"]
        if entry["controller"] == "heuristic" and entry["level"] == "L1"
    ][0]
    assert fp["status"] == "bracketed"
    assert fp["bracket"]["lower_gap"] == 8.0
    assert fp["bracket"]["upper_gap"] == 24.0
    assert fp["bracket"]["lower_arm"] == "k8"
    assert fp["bracket"]["upper_arm"] == "k24"


def test_fall_point_above_grid_when_never_crosses(tmp_path):
    def cell_rows(arm, gap, s):
        return [
            _row("heuristic", "L0", arm, seed, "win", round(s * MAX_TICKS),
                 realized_mean_gap=gap)
            for seed in range(1, 4)
        ]

    rows = cell_rows("k1", 1.0, 1.0) + cell_rows("k8", 8.0, 1.0)
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=100)
    fp = [
        e for e in analysis["fall_points"]
        if e["controller"] == "heuristic"
    ][0]
    assert fp["status"] == "above_grid"
    assert fp["bracket"]["lower_gap"] == 8.0
    assert fp["bracket"]["upper_gap"] is None


def test_roofline_excluded_from_fall_points(tmp_path):
    # dp_replay (the roofline) is measured at K=1 only and must never appear
    # on the latency-axis fall points -- a single best-case point would read
    # as "never falls" (optimistic artifact). Heuristic still appears.
    rows = [
        _row("dp_replay", "L1", "k1", seed, "win", MAX_TICKS,
             realized_mean_gap=1.0)
        for seed in range(1, 4)
    ] + [
        _row("heuristic", "L1", "k8", seed, "loss", 900, realized_mean_gap=8.0)
        for seed in range(1, 4)
    ]
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=100)
    controllers = {e["controller"] for e in analysis["fall_points"]}
    assert "dp_replay" not in controllers
    assert "heuristic" in controllers


def test_confirmatory_contrasts_holm(tmp_path):
    # Build paused and RT-high LLM cells for both models at L1 so the paired
    # contrasts are populated and Holm adjustment runs over the family.
    rows = []
    for model in ("terra", "luna"):
        for seed in range(1, 9):
            rows.append(
                _row(model, "L1", "paused", seed, "win", MAX_TICKS,
                     stratum="llm", realized_mean_gap=0.0)
            )
            # RT-high arm: mostly deaths, so paused - rt is strongly positive.
            rows.append(
                _row(model, "L1", "rt_f2", seed, "loss", 600,
                     stratum="llm", realized_mean_gap=24.0)
            )
            # RT-low arm present too; RT-high must be picked (larger gap).
            rows.append(
                _row(model, "L1", "rt_f1", seed, "loss", 1500,
                     stratum="llm", realized_mean_gap=8.0)
            )
    analysis = build_analysis(_write(tmp_path, rows), base_seed=3, repeats=100)
    lc = analysis["latency_and_contrasts"]
    contrasts = {c["contrast"]: c for c in lc["confirmatory_contrasts"]}
    assert set(contrasts) == {"terra_L1", "luna_L1"}
    for contrast in contrasts.values():
        assert contrast["n_pairs"] == 8
        assert contrast["mean_paused_minus_rthigh"] > 0
        assert contrast["p_value_holm"] is not None
        assert 0.0 <= contrast["p_value_holm"] <= 1.0
    # RT-high selection is the larger realized-gap arm (rt_f2), not rt_f1.
    latency = {e["model"]: e for e in lc["latency_cost"]}
    assert latency["terra"]["rt_high_arm"] == "rt_f2"


def test_confirmatory_contrast_accepts_corrected_replay_arm(tmp_path):
    rows = []
    for seed in range(1, 5):
        rows.append(
            _row("terra", "L0", "paused", seed, "win", MAX_TICKS,
                 stratum="llm", realized_mean_gap=48.0)
        )
        rows.append(
            _row("terra", "L0", "replay_f1", seed, "loss", 2100,
                 stratum="llm", realized_mean_gap=46.0)
        )

    analysis = build_analysis(_write(tmp_path, rows), base_seed=3, repeats=100)
    contrasts = analysis["latency_and_contrasts"]["confirmatory_contrasts"]

    assert len(contrasts) == 1
    assert contrasts[0]["contrast"] == "terra_L0"
    assert contrasts[0]["n_pairs"] == 4


def test_cadence_tolerance_flags_out_of_band_scripted_cell(tmp_path):
    # Scripted K=8 cell whose median realized gap is 12 (50% over nominal)
    # must be flagged; a K=8 cell realized at 8.5 (~6%) must not (#184).
    off_rows = [
        _row("heuristic", "L0", "k8", seed, "loss", 1500,
             cadence_nominal={"interval_k": 8}, realized_mean_gap=12.0)
        for seed in range(1, 6)
    ]
    ok_rows = [
        _row("heuristic", "L1", "k8", seed, "loss", 1500,
             cadence_nominal={"interval_k": 8}, realized_mean_gap=8.5)
        for seed in range(1, 6)
    ]
    analysis = build_analysis(
        _write(tmp_path, off_rows + ok_rows), base_seed=1, repeats=100
    )
    off = _cell(analysis, "heuristic", "L0", "k8")["cadence_tolerance"]
    ok = _cell(analysis, "heuristic", "L1", "k8")["cadence_tolerance"]
    assert off is not None and off["within_tolerance"] is False
    assert off["deviation_frac"] == pytest.approx(0.5)
    assert ok is not None and ok["within_tolerance"] is True


def test_cadence_tolerance_not_applicable_for_llm_or_k1(tmp_path):
    # LLM cells have no nominal tick-gap; K=1 has an inactive gate. Both yield
    # a None tolerance record (label by realized only), never a false flag.
    rows = [
        _row("terra", "L0", "rt_f1", seed, "loss", 1500, stratum="llm",
             cadence_nominal={"mode": "realtime", "tick_rate": 2.0},
             realized_mean_gap=4.0)
        for seed in range(1, 6)
    ]
    rows += [
        _row("heuristic", "L0", "k1", seed, "loss", 1500,
             cadence_nominal={"interval_k": 1}, realized_mean_gap=1.0)
        for seed in range(1, 6)
    ]
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=100)
    assert _cell(analysis, "terra", "L0", "rt_f1")["cadence_tolerance"] is None
    assert _cell(analysis, "heuristic", "L0", "k1")["cadence_tolerance"] is None


def test_holm_family_keeps_null_contrast_at_p_one(tmp_path):
    # One model's paused and RT-high are identical on every seed (all-null
    # paired diffs). That contrast must stay in the Holm family at p=1.0, so
    # the family size does not shrink and make the other contrast optimistic.
    rows = []
    # terra: real separation.
    for seed in range(1, 9):
        rows.append(_row("terra", "L1", "paused", seed, "win", MAX_TICKS,
                         stratum="llm", realized_mean_gap=0.0))
        rows.append(_row("terra", "L1", "rt_f2", seed, "loss", 600,
                         stratum="llm", realized_mean_gap=24.0))
    # luna: identical arms -> all-null diffs.
    for seed in range(1, 9):
        rows.append(_row("luna", "L1", "paused", seed, "loss", 1500,
                         stratum="llm", realized_mean_gap=0.0))
        rows.append(_row("luna", "L1", "rt_f2", seed, "loss", 1500,
                         stratum="llm", realized_mean_gap=24.0))
    analysis = build_analysis(_write(tmp_path, rows), base_seed=3, repeats=100)
    lc = analysis["latency_and_contrasts"]
    assert lc["family_size"] == 2
    contrasts = {c["contrast"]: c for c in lc["confirmatory_contrasts"]}
    assert contrasts["luna_L1"]["p_value_holm"] is not None
    # terra's Holm value uses family size 2 (min over the pair), not 1.
    assert contrasts["terra_L1"]["p_value_holm"] is not None


def test_km_curve_step_function():
    episodes = [
        {"survival_ticks": 3000, "is_death": False},  # win, censored
        {"survival_ticks": 1000, "is_death": True},
        {"survival_ticks": 2000, "is_death": True},
        {"survival_ticks": 2000, "is_death": True},
    ]
    curve = km_curve(episodes)
    assert curve[0]["survival"] == 1.0
    # First death at 1000 with 4 at risk: S = 3/4.
    assert curve[1]["tick"] == 1000
    assert abs(curve[1]["survival"] - 0.75) < 1e-9
    # Two deaths at 2000 with 3 at risk: S = 0.75 * (1 - 2/3) = 0.25.
    assert curve[2]["tick"] == 2000
    assert abs(curve[2]["survival"] - 0.25) < 1e-9


def test_matched_cadence_compares_at_llm_realized_gap(tmp_path):
    # The cadence-confound the second red-team caught: the LLM's paused
    # realized gap (~16) is far above the heuristic's winning cadence (gap~1),
    # so comparing scripted-K1 to LLM-paused is NOT matched cadence. The
    # honest comparison brackets the heuristic AT THE LLM'S OWN realized gap.
    # Heuristic L0 curve: gap 1 -> 1.0 (holds), gap 8 -> 0.85, gap 24 -> 0.27.
    # LLM paused at gap 16 -> 0.50; the heuristic interpolated at gap 16 is
    # ~0.42 (between the 8 and 24 points), so the LLM is comparable, and its
    # gap is ABOVE the holdable threshold (largest gap the heuristic holds).
    rows = []
    for seed in range(1, 4):
        rows.append(_row("heuristic", "L0", "k1", seed, "win", MAX_TICKS,
                         cadence_nominal={"interval_k": 1}))
        rows.append(_row("heuristic", "L0", "k8", seed, "loss",
                         round(0.85 * MAX_TICKS),
                         cadence_nominal={"interval_k": 8}, realized_mean_gap=8.0))
        rows.append(_row("heuristic", "L0", "k24", seed, "loss",
                         round(0.27 * MAX_TICKS),
                         cadence_nominal={"interval_k": 24}, realized_mean_gap=24.0))
        rows.append(_row("terra", "L0", "paused", seed, "loss",
                         round(0.50 * MAX_TICKS), stratum="llm",
                         cadence_nominal={"mode": "paused"},
                         realized_mean_gap=16.0))
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=100)
    mc = analysis["matched_cadence"]["per_level"]["L0"]
    # Holdable threshold is gap 1 (only K=1 reaches S>=0.9).
    assert mc["holdable_gap_threshold"] == 1.0
    row = [r for r in mc["llm_cells"] if r["controller"] == "terra"][0]
    assert row["realized_gap"] == 16.0
    # Heuristic interpolated at gap 16: between (8, 0.85) and (24, 0.27) ->
    # 0.85 + (16-8)/(24-8)*(0.27-0.85) = 0.56.
    assert row["heuristic_matched_median_s"] == pytest.approx(0.56, abs=0.02)
    # LLM (0.50) is at or below the heuristic at matched cadence (0.56).
    assert row["llm_at_or_below_heuristic"] is True
    # And the LLM's gap is above the holdable threshold (1.0) -- the level is
    # unholdable at the LLM's cadence.
    assert row["gap_exceeds_holdable_threshold"] is True


def test_matched_cadence_exposes_measured_bracket(tmp_path):
    # Trust-review addition: the interpolation point alone is not evidence
    # when the curve has cliffs. The comparison must expose the measured
    # bracket (nearest curve points below/above the LLM's gap) and the
    # segment width the interpolation spans.
    rows = []
    for seed in range(1, 4):
        rows.append(_row("heuristic", "L0", "k8", seed, "loss",
                         round(0.85 * MAX_TICKS),
                         cadence_nominal={"interval_k": 8},
                         realized_mean_gap=9.5))
        rows.append(_row("heuristic", "L0", "k16", seed, "loss",
                         round(0.47 * MAX_TICKS),
                         cadence_nominal={"interval_k": 16},
                         realized_mean_gap=16.8))
        rows.append(_row("terra", "L0", "paused", seed, "loss",
                         round(0.48 * MAX_TICKS), stratum="llm",
                         cadence_nominal={"mode": "paused"},
                         realized_mean_gap=16.3))
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=100)
    row = [
        r for r in analysis["matched_cadence"]["per_level"]["L0"]["llm_cells"]
        if r["controller"] == "terra"
    ][0]
    assert row["heuristic_bracket_below"] == {
        "realized_gap": 9.5, "median_s": 0.85}
    assert row["heuristic_bracket_above"] == {
        "realized_gap": 16.8, "median_s": 0.47}
    assert row["interp_segment_width"] == pytest.approx(7.3, abs=0.01)


def test_dp_replay_under_k_summarizes_report_mode_cells(tmp_path):
    # dp_replay K>1 cells (divergence-policy report) are summarized as a
    # measured cadence arm with overrun covariates; the K=1 roofline cell is
    # not part of the table.
    rows = []
    for seed in range(1, 4):
        rows.append(_row("dp_replay", "L0", "k1", seed, "win", MAX_TICKS,
                         cadence_nominal={"interval_k": 1}))
        r8 = _row("dp_replay", "L0", "k8", seed, "win", MAX_TICKS,
                  cadence_nominal={"interval_k": 8}, realized_mean_gap=9.6)
        r8["overrun_rounds"] = 12
        r8["max_round_overrun_ticks"] = 1200
        r8["divergence_policy"] = "report"
        rows.append(r8)
        r16 = _row("dp_replay", "L0", "k16", seed, "loss",
                   round(0.47 * MAX_TICKS),
                   cadence_nominal={"interval_k": 16}, realized_mean_gap=16.3)
        r16["overrun_rounds"] = 4
        r16["max_round_overrun_ticks"] = 400
        r16["divergence_policy"] = "report"
        rows.append(r16)
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=100)
    dpk = analysis["dp_replay_under_k"]["per_level"]["L0"]
    assert [a["nominal_k"] for a in dpk] == [8, 16]
    k8 = dpk[0]
    assert k8["n"] == 3 and k8["wins"] == 3 and k8["median_s"] == 1.0
    assert k8["median_overrun_rounds"] == 12
    assert k8["median_max_round_overrun_ticks"] == 1200
    k16 = dpk[1]
    assert k16["wins"] == 0 and k16["median_s"] == pytest.approx(0.47)
    # report-mode rows keep their true outcome and stay in the cell table
    cell = _cell(analysis, "dp_replay", "L0", "k8")
    assert cell["n"] == 3
    assert cell["plan_divergence_flagged"] is False


def test_dp_replay_under_k_honors_exclusion_contract(tmp_path):
    # Smoke seed 0 and infra-excluded rows never enter the dp-under-K
    # medians or win counts (same contract as the cell tables).
    rows = []
    for seed in range(1, 4):
        r = _row("dp_replay", "L0", "k8", seed, "loss",
                 round(0.4 * MAX_TICKS),
                 cadence_nominal={"interval_k": 8}, realized_mean_gap=9.6)
        r["divergence_policy"] = "report"
        rows.append(r)
    smoke = _row("dp_replay", "L0", "k8", 0, "win", MAX_TICKS,
                 cadence_nominal={"interval_k": 8}, realized_mean_gap=9.6)
    rows.append(smoke)
    infra = _row("dp_replay", "L0", "k8", 4, "infrastructure_failure", None,
                 cadence_nominal={"interval_k": 8}, infra_excluded=True)
    rows.append(infra)
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=100)
    arm = analysis["dp_replay_under_k"]["per_level"]["L0"][0]
    assert arm["n"] == 3
    assert arm["wins"] == 0
    assert arm["median_s"] == pytest.approx(0.4)
