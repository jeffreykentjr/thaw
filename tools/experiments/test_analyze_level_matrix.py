"""Tests for the phase-1 survival-curve analysis builder (S6)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.experiments.analyze_level_matrix import (
    build_analysis,
    fall_points,
    km_curve,
    paired_diff_bounds,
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


def test_stochastic_cell_with_censoring_reports_bounds(tmp_path):
    # A capped live episode makes ordinary median/win estimands unidentified.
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
    assert cell["n_censored"] == 1
    assert cell["p_s1"] is None
    assert cell["p_s1_bounds"] == [0.4, 0.6]
    assert cell["median_s"] is None
    assert cell["median_s_bounds"] == [0.7, 1.0]
    assert cell["median_s_ci95"] is None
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


def test_censoring_bounds_are_deterministic(tmp_path):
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
    first_cell = _cell(first, "luna", "L1", "paused")
    second_cell = _cell(second, "luna", "L1", "paused")
    assert first_cell["median_s_bounds"] == second_cell["median_s_bounds"]
    assert first_cell["median_s_ci95"] is None
    third = build_analysis(path, base_seed=43, repeats=5000)
    assert _cell(third, "luna", "L1", "paused")["median_s_bounds"] == first_cell["median_s_bounds"]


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


def _contrast(analysis: dict, name: str) -> dict:
    for entry in analysis["latency_and_contrasts"]["confirmatory_contrasts"]:
        if entry["contrast"] == name:
            return entry
    raise AssertionError(f"contrast not found: {name}")


def test_paired_diff_bounds_partial_identification():
    # Paused arm terminal on all four seeds; realtime arm censored on seed 4
    # (bounded [0.6, 1.0]) and terminal elsewhere.
    paused = {
        "s_values_by_seed": {"1": 0.9, "2": 0.8, "3": 1.0, "4": 0.5},
        "s_bounds_by_seed": {
            "1": [0.9, 0.9], "2": [0.8, 0.8], "3": [1.0, 1.0], "4": [0.5, 0.5],
        },
    }
    rt = {
        "s_values_by_seed": {"1": 0.4, "2": 0.5, "3": 0.7},
        "s_bounds_by_seed": {
            "1": [0.4, 0.4], "2": [0.5, 0.5], "3": [0.7, 0.7], "4": [0.6, 1.0],
        },
    }
    b = paired_diff_bounds(paused, rt)
    assert b["n_pairs"] == 4
    # seed 4 difference is bounded [0.5 - 1.0, 0.5 - 0.6] = [-0.5, -0.1].
    lo, hi = b["mean_diff_bounds"]
    # clean diffs: 0.5, 0.3, 0.3; with seed4 in [-0.5, -0.1] the mean is bounded.
    assert lo == pytest.approx((0.5 + 0.3 + 0.3 - 0.5) / 4)
    assert hi == pytest.approx((0.5 + 0.3 + 0.3 - 0.1) / 4)
    assert lo <= hi
    # The bounds are entirely negative here, so the sign is identified.
    assert b["sign_identified"] is True
    # No worst-case p is produced (it would be anti-conservative); the estimator
    # only reports bounds and sign.
    assert "worstcase_diffs" not in b


def test_censored_contrast_is_partially_identified_not_voided(tmp_path):
    rows = []
    # Paused terra L1: five clean terminal seeds.
    for seed, ticks in [(1, 2700), (2, 2400), (3, MAX_TICKS), (4, 1500), (5, 1800)]:
        outcome = "win" if ticks == MAX_TICKS else "loss"
        rows.append(_row("terra", "L1", "paused", seed, outcome, ticks, stratum="llm"))
    # Replay terra L1: seed 5 censored (capped alive), the rest terminal.
    for seed, (outcome, ticks) in [
        (1, ("loss", 1200)), (2, ("loss", 1500)), (3, ("loss", 900)),
        (4, ("loss", 1400)), (5, ("action_budget_exhausted", 2100)),
    ]:
        rows.append(
            _row("terra", "L1", "replay_f1", seed, outcome, ticks, stratum="llm")
        )
    analysis = build_analysis(_write(tmp_path, rows), base_seed=3, repeats=500)
    contrast = _contrast(analysis, "terra_L1")
    # Old behavior voided the whole contrast (n_pairs 0). It must now keep the
    # four clean pairs and report bounds, but a censored contrast must NOT gate
    # significance: it contributes 1.0 to the Holm family.
    assert contrast["status"] == "partially_identified"
    assert contrast["n_pairs"] == 4
    assert contrast["mean_diff_bounds"] is not None
    assert contrast["mean_diff_bounds"][0] <= contrast["mean_diff_bounds"][1]
    assert contrast["gates_significance"] is False
    assert contrast["p_value_holm"] == pytest.approx(1.0)


def test_uncensored_contrast_stays_estimable(tmp_path):
    rows = []
    for seed, ticks in [(1, 2700), (2, 2400), (3, MAX_TICKS), (4, 1500), (5, 1800)]:
        outcome = "win" if ticks == MAX_TICKS else "loss"
        rows.append(_row("terra", "L1", "paused", seed, outcome, ticks, stratum="llm"))
    for seed, ticks in [(1, 1200), (2, 1500), (3, 900), (4, 1400), (5, 1000)]:
        rows.append(_row("terra", "L1", "replay_f1", seed, "loss", ticks, stratum="llm"))
    analysis = build_analysis(_write(tmp_path, rows), base_seed=3, repeats=500)
    contrast = _contrast(analysis, "terra_L1")
    assert contrast["status"] == "estimable"
    assert contrast["n_pairs"] == 5
    assert contrast["mean_diff_bounds"] is None
    assert contrast["gates_significance"] is True
    # A fully estimable contrast's clean p gates significance (enters Holm).
    assert contrast["p_value_raw"] is not None


def test_censored_contrast_cannot_manufacture_significance(tmp_path):
    # Red-team CRITICAL regression: a contrast whose identified set CONTAINS a
    # null resolution (mean-diff bounds straddle zero) must never produce a
    # significant Holm verdict. Eight clean pairs where paused dominates
    # (diff +1) and eight censored replay pairs whose diff interval is [-1, 0]
    # (paused died at S=0; replay censored, so replay in [0, 1]); the mean-diff
    # bounds straddle zero, so a fully-null resolution exists.
    rows = []
    for seed in range(1, 9):
        # paused wins (S=1), replay dies immediately (S=0): clean diff +1.
        rows.append(_row("terra", "L0", "paused", seed, "win", MAX_TICKS, stratum="llm"))
        rows.append(_row("terra", "L0", "replay_f1", seed, "loss", 0, stratum="llm"))
    for seed in range(9, 17):
        # paused dies immediately (S=0); replay censored alive (S in [x, 1]):
        # per-seed diff interval is [0 - 1, 0 - x] which spans negative values.
        rows.append(_row("terra", "L0", "paused", seed, "loss", 0, stratum="llm"))
        rows.append(
            _row("terra", "L0", "replay_f1", seed, "action_budget_exhausted", 300, stratum="llm")
        )
    analysis = build_analysis(_write(tmp_path, rows), base_seed=11, repeats=500)
    contrast = _contrast(analysis, "terra_L0")
    lo, hi = contrast["mean_diff_bounds"]
    # A null (or paused-worse) resolution exists in the identified set: the
    # mean-diff lower bound reaches 0, so the sign is NOT identified. The buggy
    # per-coordinate worst-case p reported p_holm ~ 0.008 (significant) here.
    assert lo <= 0.0 <= hi
    assert contrast["sign_identified"] is False
    assert contrast["gates_significance"] is False
    assert contrast["p_value_holm"] == pytest.approx(1.0)


# --------------------------------------------------------------------------- #
# Level iteration beyond L0/L1 and the replay-rate collision guard
# --------------------------------------------------------------------------- #
def test_level_order_puts_the_base_levels_first():
    from tools.experiments.analyze_level_matrix import level_order

    assert level_order(["SCALE4", "E133B50", "L1", "E120", "L0", "E120"]) == [
        "L0", "L1", "E120", "E133B50", "SCALE4",
    ]
    assert level_order(["E133", "E128"]) == ["E128", "E133"]
    assert level_order([]) == []


def test_matched_cadence_covers_every_level_present(tmp_path):
    from tools.experiments.analyze_level_matrix import render_report

    rows = []
    for seed in range(1, 4):
        rows.append(_row("heuristic", "E133", "k1", seed, "win", MAX_TICKS,
                         cadence_nominal={"interval_k": 1}))
        rows.append(_row("heuristic", "E133", "k24", seed, "loss",
                         round(0.30 * MAX_TICKS),
                         cadence_nominal={"interval_k": 24}, realized_mean_gap=24.0))
        rows.append(_row("terra", "E133", "paused", seed, "loss",
                         round(0.50 * MAX_TICKS), stratum="llm",
                         cadence_nominal={"mode": "paused"},
                         realized_mean_gap=12.0))
        rows.append(_row("heuristic", "L1", "k1", seed, "loss",
                         round(0.40 * MAX_TICKS),
                         cadence_nominal={"interval_k": 1}))
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=100)
    per_level = analysis["matched_cadence"]["per_level"]
    # No L0 rows: the readout covers exactly the levels present, base first.
    assert list(per_level) == ["L1", "E133"]
    e133 = per_level["E133"]
    assert e133["holdable_gap_threshold"] == 1.0
    llm = [r for r in e133["llm_cells"] if r["controller"] == "terra"]
    assert len(llm) == 1 and llm[0]["realized_gap"] == 12.0
    assert llm[0]["heuristic_matched_median_s"] == pytest.approx(
        1.0 + (12.0 - 1.0) / (24.0 - 1.0) * (0.30 - 1.0), abs=0.02
    )
    assert per_level["L1"]["llm_cells"] == []
    report = render_report(analysis)
    assert "### E133" in report and "### L1" in report
    assert "### L0" not in report
    assert "terra/paused" in report


def test_replay_rate_collision_is_refused(tmp_path):
    from tools.experiments.analyze_level_matrix import latest_attempts

    two_hz = _row("terra", "L1", "replay_f1", 1, "loss", 900, stratum="llm",
                  cadence_nominal={"mode": "latency_replay", "tick_rate": 2.0})
    three_hz = _row("terra", "L1", "replay_f1", 1, "loss", 700, stratum="llm",
                    attempt=2,
                    cadence_nominal={"mode": "latency_replay", "tick_rate": 3.0})
    with pytest.raises(ValueError, match="terra_L1_replay_f1"):
        latest_attempts([two_hz, three_hz])
    with pytest.raises(ValueError, match="cadence_nominal.tick_rate"):
        build_analysis(_write(tmp_path, [two_hz, three_hz]), base_seed=1, repeats=20)
    # The realized rate column is checked on its own as well.
    a = _row("terra", "L1", "replay_f1", 2, "loss", 900, stratum="llm",
             cadence_nominal={"mode": "latency_replay", "tick_rate": 2.0})
    b = _row("terra", "L1", "replay_f1", 2, "loss", 700, stratum="llm", attempt=2,
             cadence_nominal={"mode": "latency_replay", "tick_rate": 2.0})
    a["latency_replay_rate"] = 2.0
    b["latency_replay_rate"] = 3.0
    with pytest.raises(ValueError, match="latency_replay_rate"):
        latest_attempts([a, b])


def test_same_rate_attempts_still_dedupe_to_the_latest(tmp_path):
    from tools.experiments.analyze_level_matrix import latest_attempts

    rows = [
        _row("terra", "L1", "replay_f1", 1, "loss", 900, stratum="llm",
             cadence_nominal={"mode": "latency_replay", "tick_rate": 2.0}),
        _row("terra", "L1", "replay_f1", 1, "loss", 700, stratum="llm", attempt=2,
             cadence_nominal={"mode": "latency_replay", "tick_rate": 2.0}),
        # A row without the rate fields (legacy schema) never trips the guard.
        _row("terra", "L1", "replay_f1", 1, "loss", 500, stratum="llm", attempt=3),
        _row("terra", "L1", "paused", 1, "win", MAX_TICKS, stratum="llm",
             cadence_nominal={"mode": "paused"}),
    ]
    kept = {(r["condition_id"], r["attempt"]) for r in latest_attempts(rows)}
    assert kept == {("terra_L1_replay_f1", 3), ("terra_L1_paused", 1)}


def test_per_agent_rows_are_their_own_cells(tmp_path):
    """A per-agent row (architecture per-agent) shares controller, level and
    arm with the centralized rows but must never pool with them."""
    rows = []
    for seed in (1, 2, 3):
        rows.append(_row("terra", "E133B50", "paused", seed, "win", MAX_TICKS,
                         stratum="llm"))
        per_agent = _row("terra", "E133B50", "paused", seed, "loss", 1000,
                         stratum="llm")
        per_agent["architecture"] = "per-agent"
        per_agent["condition_id"] += "_peragent"
        rows.append(per_agent)
    analysis = build_analysis(_write(tmp_path, rows), base_seed=1, repeats=50)
    central = _cell(analysis, "terra", "E133B50", "paused")
    split = _cell(analysis, "terra_peragent", "E133B50", "paused")
    assert central["n"] == 3 and split["n"] == 3
    assert central["median_s"] > split["median_s"]


def test_endurance_analysis_rejects_scenario_rows(tmp_path):
    from tools.experiments.analyze_level_matrix import classify

    row = _row('luna6m', 'RECOVERYON', 'replay_f1', 42, 'partial', 600,
               stratum='llm')
    row['mode'] = 'scenario'
    with pytest.raises(ValueError, match='not endurance survival data'):
        classify(row)
    path = tmp_path / 'scenario.jsonl'
    path.write_text(json.dumps(row) + '\n')
    with pytest.raises(ValueError, match='not endurance survival data'):
        build_analysis([path], base_seed=1, repeats=20)
    later = dict(row, attempt=2, mode='endurance', outcome='win')
    path.write_text(json.dumps(row) + '\n' + json.dumps(later) + '\n')
    with pytest.raises(ValueError, match='not endurance survival data'):
        build_analysis([path], base_seed=1, repeats=20)


@pytest.mark.parametrize('change', [
    {'mode': None, 'outcome': 'partial'},
    {'mode': None, 'outcome': 'timeout'},
    {'mode': None, 'scenario_results': [{'met': True}]},
    {'mode': None, 'config': 'flood_recovery_supply_dev', 'outcome': 'action_budget_exhausted'},
])
def test_endurance_analysis_rejects_scenario_rows_without_mode(change):
    from tools.experiments.analyze_level_matrix import classify

    row = _row('luna6m', 'RECOVERYON', 'replay_f1', 42, 'win', 600, stratum='llm')
    row.update(change)
    with pytest.raises(ValueError, match='not endurance survival data'):
        classify(row)


def _recovery_rows(seeds=(42,)):
    from tools.experiments import analyze_recovery_pilot as recovery

    rows = []
    for model in recovery.MODELS:
        for world, (level, config, digest) in recovery.WORLDS.items():
            for clock, (arm, clock_mode) in recovery.CLOCKS.items():
                for seed in seeds:
                    rows.append({
                        'condition_id': recovery.expected_id(model, world, clock),
                        'controller': model, 'stratum': 'llm', 'seed': seed, 'attempt': 1,
                        'config': config, 'config_sha256': digest, 'level': level,
                        'architecture': 'per-agent', 'clock_mode': clock_mode,
                        'served_model': recovery.SERVED_MODELS[model],
                        'latency_replay_rate': 8.0, 'mode': 'scenario', 'outcome': 'partial',
                        'scenario_results': [{'criterion': recovery.CRITERION, 'met': False}],
                        'infra_excluded': False,
                        'censored': False, 'censor_reason': None,
                        'injected_latency_sha256': recovery.POOL_DIGESTS[model] if clock == 'sampled' else None,
                        'injected_latency_n': recovery.POOL_SIZES[model] if clock == 'sampled' else None,
                        'injected_latency_seed': seed if clock == 'sampled' else None,
                        'system_prompt_sha256': recovery.PROMPT_SHA, 'tool_schema_sha256': recovery.TOOLS_SHA,
                        'clock_diagnostics': {'charges_match': True, 'precise_inputs_match': True,
                                              'invalid_rows': 0, 'missing_clock_inputs': 0,
                                              'precise_input_rows': 1},
                        'tokens_prompt': 100, 'tokens_completion': 20, 'tokens_cached': 30,
                        'tokens_cache_write': 10, 'cost_usd': 0.0, 'pricing_basis': 'fake',
                    })
    return rows


def test_recovery_analysis_keeps_mission_nonwins_distinct_from_death():
    from tools.experiments import analyze_recovery_pilot as recovery

    rows = _recovery_rows()
    report = recovery.analyze(rows, [42])
    assert report['status'] == 'rehearsal_complete' and report['pricing_basis'] == 'fake'
    assert all(cell['nonwin'] == 1 and cell['success_bounds'] == [0, 0] for cell in report['cells'])
    assert all(item['paired_difference_bounds'] == [0, 0] for item in report['contrasts'])
    assert all(cost['modeled_cost_usd'] == 0 for cost in report['team_costs'].values())


def test_recovery_analysis_preserves_uncertainty_and_rejects_false_matches():
    from tools.experiments import analyze_recovery_pilot as recovery

    rows = _recovery_rows()
    rows[0].update(outcome='seat_model_budget_exhausted', censored=True, censor_reason='seat_model_budget')
    rows[1]['system_prompt_sha256'] = 'wrong'
    rows[3]['injected_latency_seed'] = 99
    report = recovery.analyze(rows[:-1], [42])
    assert report['status'] == 'incomplete'
    assert sum(cell['censored'] for cell in report['cells']) == 1
    assert sum(cell['invalid'] for cell in report['cells']) == 2
    assert sum(cell['missing'] for cell in report['cells']) == 1
    assert all(cell['success_bounds'] in ([0, 0], [0, 1]) for cell in report['cells'])
    assert any(item['paired_difference_bounds'] != [0, 0] for item in report['contrasts'])
    with pytest.raises(ValueError, match='duplicate attempt'):
        recovery.analyze(rows + [dict(rows[0])], [42])


def test_recovery_analysis_counts_failed_attempt_cost_and_detects_unverified_usage():
    from tools.experiments import analyze_recovery_pilot as recovery

    rows = _recovery_rows()
    reconciled = {'cost_reconciles': True, 'token_totals_match': True,
                  'cache_subclasses_within_prompt': True}
    failed = dict(rows[0], outcome='infrastructure_failure', infra_excluded=True,
                  cost_usd=0.25, pricing_basis='bedrock_list', attempt=1,
                  request_allowance_accounting_verified=True, seat_usage_reconciliation=reconciled)
    for row in rows:
        row.update(pricing_basis='bedrock_list', request_allowance_accounting_verified=True,
                   seat_usage_reconciliation=reconciled)
    rows[0]['attempt'] = 2
    report = recovery.analyze([failed] + rows, [42])
    assert report['status'] == 'complete'
    assert report['team_costs']['luna6m']['modeled_cost_usd'] == 0.25
    assert report['team_costs']['luna6m']['attempts'] == 5
    failed['request_allowance_accounting_verified'] = False
    report = recovery.analyze([failed] + rows, [42])
    assert report['status'] == 'incomplete'
    assert report['team_costs']['luna6m']['modeled_cost_usd'] is None
    failed['request_allowance_accounting_verified'] = True
    failed['seat_usage_reconciliation'] = None
    report = recovery.analyze([failed] + rows, [42])
    assert report['status'] == 'incomplete'
    assert report['team_costs']['luna6m']['modeled_cost_usd'] is None
    duplicate = dict(rows[0], attempt=3)
    with pytest.raises(ValueError, match='multiple valid attempts'):
        recovery.analyze(rows + [duplicate], [42])


@pytest.mark.parametrize('field,value', [
    ('served_model', 'global.openai.gpt-6-luna'),
    ('config_sha256', 'wrong'),
    ('tool_schema_sha256', 'wrong'),
    ('clock_diagnostics', {'charges_match': False, 'precise_inputs_match': True}),
    ('clock_diagnostics', {'charges_match': True, 'precise_inputs_match': True,
                           'invalid_rows': 0, 'missing_clock_inputs': 1, 'precise_input_rows': 1}),
    ('scenario_results', [{'met': True}]),
    ('scenario_results', [{'criterion': 'unrelated criterion', 'met': False}]),
    ('censored', True),
    ('injected_latency_sha256', 'wrong'),
    ('injected_latency_n', 1),
])
def test_recovery_analysis_rejects_unmatched_or_contradictory_evidence(field, value):
    from tools.experiments import analyze_recovery_pilot as recovery

    rows = _recovery_rows()
    # The second row is the sampled Luna flood cell.
    rows[1][field] = value
    report = recovery.analyze(rows, [42])
    assert report['status'] == 'incomplete'
    assert sum(cell['invalid'] for cell in report['cells']) == 1
    cell = next(c for c in report['cells'] if c['model'] == 'luna6m'
                and c['world'] == 'flood' and c['clock'] == 'sampled')
    assert cell['success_bounds'] == [0, 1]


def test_recovery_analysis_rejects_mixed_fake_and_paid_bases():
    from tools.experiments import analyze_recovery_pilot as recovery

    rows = _recovery_rows()
    rows[0]['pricing_basis'] = 'bedrock_list'
    with pytest.raises(ValueError, match='different pricing or instrument bases'):
        recovery.analyze(rows, [42])
