"""Analyzer dry-run on synthetic ground truth (Amendment 1 V7).

Generates schema-6 campaigns with known effects through
synthetic_campaign.generate and checks that analyze_level_matrix recovers
them under the preregistered roles, and that the historical path is
unchanged on the committed corrected campaign.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
for _p in (str(HERE), str(HERE.parent), str(HERE.parents[1])):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import analyze_level_matrix as alm  # noqa: E402
import synthetic_campaign as sc  # noqa: E402

REPO = HERE.parents[1]
PREREG = alm.load_prereg("amendment1")
REPEATS = 300


def _spec(**overrides) -> dict:
    spec = sc.default_spec()
    spec.update(overrides)
    return spec


def _analyze(tmp_path: Path, spec: dict, seed: int, prereg=PREREG) -> dict:
    path = tmp_path / f"s{seed}" / "summary.jsonl"
    sc.write_summary(sc.generate(spec, seed), path)
    return alm.build_analysis(path, base_seed=0, repeats=REPEATS, prereg=prereg)


def _primary(analysis: dict) -> dict:
    return analysis["prereg"]["primary"]


def test_generator_is_deterministic_and_schema_valid():
    from test_run_level_matrix import EXPECTED_FIELDS

    rows_a = sc.generate(sc.default_spec(), 7)
    rows_b = sc.generate(sc.default_spec(), 7)
    assert rows_a == rows_b
    assert all(set(row) == set(EXPECTED_FIELDS) for row in rows_a)
    assert {row["schema_version"] for row in rows_a} == {8}
    assert not any(row["seed"] == 0 for row in rows_a)


def test_primary_recovers_effect_at_n12(tmp_path):
    hits = 0
    for seed in range(10):
        analysis = _analyze(tmp_path, _spec(), seed)
        primary = _primary(analysis)
        assert primary["n_pairs"] == 12
        assert primary["mean_paused_minus_rthigh"] > 0
        assert analysis["latency_and_contrasts"]["family_size"] == 1
        assert primary["p_value_holm"] == primary["p_value_raw"]
        hits += primary["significant"]
    assert hits == 10


def test_null_effect_is_not_significant_and_futility_fires(tmp_path):
    spec = _spec(effect={"terra_L1": 0.0, "terra_L0": 0.0, "luna_L1": 0.0, "luna_L0": 0.0})
    significant = 0
    stops = 0
    for seed in range(20):
        analysis = _analyze(tmp_path, spec, seed)
        significant += _primary(analysis)["significant"]
        fut = analysis["prereg"]["futility"]
        assert fut["applicable"] and fut["n"] == 6 and fut["seeds"] == [1, 2, 3, 4, 5, 6]
        stops += fut["stop"]
    assert significant <= 3
    assert stops >= 14


def test_futility_does_not_fire_on_real_effect(tmp_path):
    for seed in range(10):
        analysis = _analyze(tmp_path, _spec(), seed)
        assert analysis["prereg"]["futility"]["stop"] is False


def test_tost_equivalence_recovered_and_rejected(tmp_path):
    null = _spec(effect={"terra_L1": 0.163, "terra_L0": 0.0, "luna_L1": 0.0, "luna_L0": 0.0})
    shifted = _spec(effect={"terra_L1": 0.163, "terra_L0": 0.0, "luna_L1": 0.15, "luna_L0": 0.15})
    eq_hits = 0
    shift_hits = 0
    for seed in range(10):
        a = _analyze(tmp_path / "null", null, seed)
        eq = {e["contrast"]: e for e in a["prereg"]["equivalence"]}
        assert set(eq) == {"luna_L1", "luna_L0"}
        assert eq["luna_L1"]["margin"] == 0.10 and eq["luna_L1"]["secondary_margin"] == 0.163
        assert eq["luna_L1"]["gates_equivalence"] is True
        eq_hits += bool(eq["luna_L1"]["equivalent"])
        b = _analyze(tmp_path / "shift", shifted, seed)
        eq_b = {e["contrast"]: e for e in b["prereg"]["equivalence"]}
        shift_hits += bool(eq_b["luna_L1"]["equivalent"])
    assert eq_hits >= 9
    assert shift_hits <= 1


def test_tost_hand_computation():
    # n = 12, mean 0, sd 0.0633, margin 0.10: t = 0.10 / (0.0633 / sqrt(12)) = 5.47
    n, sd, margin = 12, 0.0633, 0.10
    base = [-1.0, 1.0] * (n // 2)
    scale = sd / math.sqrt(sum(x * x for x in base) / (n - 1))
    diffs = [x * scale for x in base]
    r = alm.paired_tost(diffs, margin)
    assert abs(r["mean"]) < 1e-12
    assert abs(r["sd"] - sd) < 1e-9
    assert abs(r["t_upper"] + 5.47) < 0.01 and abs(r["t_lower"] - 5.47) < 0.01
    assert r["p_tost"] < 2e-4
    assert r["equivalent"] is True
    assert abs(r["ci90"][1] - 1.796 * sd / math.sqrt(n)) < 1e-3


def test_t_cdf_known_values():
    assert abs(alm.t_cdf(2.201, 11) - 0.975) < 5e-4
    assert abs(alm.t_cdf(1.796, 11) - 0.95) < 5e-4
    assert abs(alm.t_cdf(0.0, 5) - 0.5) < 1e-12
    assert abs(alm.t_quantile(0.975, 11) - 2.201) < 2e-3


def test_censoring_makes_primary_partially_identified(tmp_path):
    spec = _spec(censoring={"fraction": 0.5, "cap": "wall_budget", "arms": ["replay_f1"]})
    analysis = _analyze(tmp_path, spec, 3)
    primary = _primary(analysis)
    assert primary["status"] in {"partially_identified", "not_estimable_censoring"}
    assert primary["gates_significance"] is False
    assert primary["p_value_holm"] == 1.0
    assert primary["significant"] is False
    assert primary["mean_diff_bounds"] is not None


def test_infra_rate_invalidates_cell(tmp_path):
    spec = _spec(infra_rate=0.6)
    analysis = _analyze(tmp_path, spec, 5)
    llm_cells = [c for c in analysis["cells"] if c["stratum"] == "llm"]
    assert llm_cells
    assert any(c["cell_invalid_infra"] for c in llm_cells)
    clean = _analyze(tmp_path / "clean", _spec(), 5)
    assert not any(c["cell_invalid_infra"] for c in clean["cells"] if c["stratum"] == "llm")


def _spec_with_injected(effect: float, injected_effect: float) -> dict:
    spec = _spec(effect={"terra_L1": effect, "terra_L0": 0.0, "luna_L1": 0.0, "luna_L0": 0.0})
    spec["cells"] = [
        {"controller": "terra", "level": "L1", "arms": ["paused", "replay_f1", "injected"]},
        {"controller": "luna", "level": "L1", "arms": ["paused", "replay_f1"]},
    ]
    spec["injected_effect"] = {"terra_L1": injected_effect}
    return spec


def test_injected_contrast_is_gated_by_the_primary(tmp_path):
    null = _analyze(tmp_path / "null", _spec_with_injected(0.0, -0.163), 1)
    inj = null["injected_latency_contrast"]
    assert inj and inj[0]["verdict"] == "descriptive_only"
    assert inj[0]["gate"] == "terra_L1" and inj[0]["gate_significant"] is False
    real = _analyze(tmp_path / "real", _spec_with_injected(0.163, -0.163), 1)
    inj = real["injected_latency_contrast"]
    assert inj[0]["gate_significant"] is True
    assert inj[0]["verdict"] == "significant"
    assert inj[0]["mean_injected_minus_paused"] < 0
    # the injected arm never enters the confirmatory family or the paused/replay slots
    assert real["latency_and_contrasts"]["family_size"] == 1
    lc = real["latency_and_contrasts"]["latency_cost"]
    assert {e["rt_high_arm"] for e in lc} == {"replay_f1"}


def test_no_injected_cell_leaves_report_free_of_the_section(tmp_path):
    analysis = _analyze(tmp_path, _spec(), 2)
    assert "injected_latency_contrast" not in analysis
    assert "Injected-latency" not in alm.render_report(analysis)


def test_report_renders_prereg_sections(tmp_path):
    analysis = _analyze(tmp_path, _spec_with_injected(0.163, -0.1), 4)
    report = alm.render_report(analysis)
    for needle in ("## Preregistered analysis", "Equivalence cells", "Futility look",
                   "## Injected-latency re-anchor", "Dose check terra_L1"):
        assert needle in report


def test_historical_path_unchanged_on_committed_campaign():
    """Without --prereg the confirmatory block on the committed corrected
    campaign equals the pinned fixture (analyzer output at 8565f8f)."""
    run = REPO / "rebuttal" / "runs" / "corrected_phase12_1x_v1"
    paths = [run / "scripted" / "summary.jsonl", run / "llm" / "summary.jsonl"]
    if not all(p.is_file() for p in paths):
        pytest.skip("committed campaign summaries not present")
    fixture = json.loads((HERE / "fixtures" / "corrected_phase12_1x_v1_contrasts.json").read_text())
    analysis = alm.build_analysis(paths, base_seed=0, repeats=10000)
    assert analysis["latency_and_contrasts"] == fixture["latency_and_contrasts"]
    assert "prereg" not in analysis and "injected_latency_contrast" not in analysis


def test_censored_primary_keeps_the_injected_contrast_descriptive(tmp_path):
    """A censored primary has family p 1.0 whatever its clean-pair p; the
    fixed-sequence gate must stay closed."""
    spec = _spec_with_injected(0.163, -0.163)
    spec["censoring"] = {"fraction": 0.25, "cap": "wall_budget", "arms": ["replay_f1"]}
    verdicts = set()
    for seed in range(1, 7):
        analysis = _analyze(tmp_path / f"c{seed}", spec, seed)
        primary = _primary(analysis)
        inj = analysis["injected_latency_contrast"][0]
        if primary["status"] != "estimable":
            assert primary["significant"] is False
            assert inj["gate_significant"] is False
            assert inj["verdict"] == "descriptive_only"
        verdicts.add(inj["verdict"])
    assert "descriptive_only" in verdicts


def test_futility_look_uses_campaign_seeds_one_to_six(tmp_path):
    spec = _spec(seeds=[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13])
    analysis = _analyze(tmp_path, spec, 3)
    fut = analysis["prereg"]["futility"]
    assert fut["look_seeds"] == [1, 2, 3, 4, 5, 6]
    assert fut["missing_seeds"] == [6]
    assert fut["applicable"] is False and fut["stop"] is False
    full = _analyze(tmp_path / "full", _spec(), 3)
    fut = full["prereg"]["futility"]
    assert fut["look_seeds"] == [1, 2, 3, 4, 5, 6] and fut["missing_seeds"] == []
    assert fut["applicable"] is True and fut["seeds"] == [1, 2, 3, 4, 5, 6]
