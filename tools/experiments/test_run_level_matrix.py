"""Offline tests for the phase-1 campaign runner (workstream S5).

No network, no real sim, no real controllers: subprocess execution is mocked
by monkeypatching module-level functions. Run from the repo root:

    python -m pytest tools/experiments/test_run_level_matrix.py -q
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from tools.experiments import run_level_matrix as rlm


# The exact summary.jsonl field set from the shared harness contract.
EXPECTED_FIELDS = {
    "schema_version", "batch_id", "condition_id", "controller", "stratum",
    "level", "config", "max_ticks", "cadence_arm", "cadence_nominal", "seed",
    "gate_scope",
    "attempt", "outcome", "survival_ticks", "survival_fraction",
    "termination_class", "censored", "censor_reason", "achieved_tick",
    "realized_mean_gap", "realized_cv", "realized_dispatch_count",
    "gap_unit", "cadence_mode",
    "sync_action_mode", "latency_replay_rate", "latency_replay_total_ticks",
    "clock_mode", "dispatch_mode", "mantle_reset_interval",
    "reasoning_effort", "max_output_tokens", "observation_char_limit",
    "system_prompt_sha256", "tool_schema_sha256", "config_sha256",
    "conversation_mode", "cache_mode", "mechanics_in_system_prompt",
    "tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write",
    "pricing_basis", "cost_usd", "cost_usd_legacy_flat", "plan_divergence",
    "divergence_policy", "overrun_rounds", "max_round_overrun_ticks",
    "divergence_reasons",
    "infra_excluded", "wall_seconds", "served_model", "run_id",
    # schema 6: outcome and behavior columns
    "mean_throughput", "peak_throughput", "throughput_stability",
    "total_reward", "steps", "energy_efficiency", "output_cap_retries",
    "observation_sections_dropped",
    "deposits_total", "deposits_by_2000", "deposits_by_4000",
    "deposits_by_8000", "deposits_trace_total", "decision_turns",
    "dispatch_turns", "clock_turns", "decision_efficiency",
    "latency_p50_ms", "latency_p95_ms",
    # schema 7: injected-latency provenance
    "injected_latency_sha256", "injected_latency_n", "injected_latency_seed",
    # schema 8: context compaction settings and counters
    "compaction_mode", "context_budget_tokens", "compaction_count",
    "compaction_tokens_prompt", "compaction_tokens_completion", "compactions",
    "compaction_summary_failures",
    # schema 8, additive: the compaction summary call's output cap
    "summary_max_output_tokens",
}


def make_cell(**overrides) -> dict:
    cell = {
        "batch_id": "test-batch",
        "condition_id": "heuristic_L0_k1",
        "controller": "heuristic",
        "stratum": "scripted",
        "level": "L0",
        "family": "6x",
        "config": "level0_6x",
        "max_ticks": 3000,
        "cadence_arm": "k1",
        "cadence_nominal": {"interval_k": 1},
        "interval_k": 1,
        "gate_scope": "global",
    }
    cell.update(overrides)
    return cell


def llm_cell(**overrides) -> dict:
    cell = {
        "batch_id": "test-batch",
        "condition_id": "terra_L1_replay_f1",
        "controller": "terra",
        "stratum": "llm",
        "level": "L1",
        "family": "6x",
        "config": "level1_6x",
        "max_ticks": 3000,
        "cadence_arm": "replay_f1",
        "cadence_nominal": {"mode": "latency_replay", "tick_rate": 3.0},
        "model": "openai.gpt-5.6-terra",
        "tick_rate": 3.0,
    }
    cell.update(overrides)
    return cell


def build_row(cell, result, **kwargs):
    defaults = dict(
        cell=cell, seed=1, attempt=1, result=result, parse_error=None,
        returncode=0, timed_out=False, interrupted=False, wall_seconds=1.5,
        tokens_prompt=0, tokens_completion=0, served_model=None,
    )
    defaults.update(kwargs)
    return rlm.build_summary_row(**defaults)


LEGACY = rlm.PricingSpec(basis="legacy_flat")


# --------------------------------------------------------------------------- #
# Cell enumeration and plan-only
# --------------------------------------------------------------------------- #
def test_default_matrix_cell_counts():
    # dp_replay is the latency-free roofline (K=1 only), so with the default
    # 4-point K grid the scripted stratum is heuristic across the full K grid
    # (2 levels x 4 K = 8) plus dp_replay at K=1 on each level (2) = 10; LLM =
    # 2 models x 2 levels x 2 arms = 8; total 18.
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x",
        k_grid=rlm.DEFAULT_SCRIPTED_K_GRID, rt_rates=rlm.DEFAULT_LLM_RT_RATES,
    )
    n_k = len(rlm.DEFAULT_SCRIPTED_K_GRID)
    assert len(cells) == 2 * n_k + 2 + 8
    scripted = [c for c in cells if c["stratum"] == "scripted"]
    llm = [c for c in cells if c["stratum"] == "llm"]
    assert len(scripted) == 2 * n_k + 2
    assert len(llm) == 8
    assert len({c["condition_id"] for c in cells}) == len(cells)


def test_dp_replay_is_roofline_k1_only():
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1, 8, 24), rt_rates=(2.0, 4.0),
    )
    dp = [c for c in cells if c["controller"] == "dp_replay"]
    heur = [c for c in cells if c["controller"] == "heuristic"]
    assert {c["interval_k"] for c in dp} == {rlm.ROOFLINE_K}
    assert len(dp) == 2  # one per level
    assert {c["interval_k"] for c in heur} == {1, 8, 24}


def test_per_agent_gate_enumerates_only_online_heuristic():
    cells = rlm.enumerate_cells(
        batch_id="b", family="scale", k_grid=(1, 16, 32), rt_rates=(2.0,),
        gate_scope="per_agent",
    )
    scripted = [c for c in cells if c["stratum"] == "scripted"]
    assert len(scripted) == 6
    assert {c["controller"] for c in scripted} == {"heuristic"}
    assert {c["gate_scope"] for c in scripted} == {"per_agent"}
    assert all(c["cadence_arm"].startswith("per_agent_k") for c in scripted)
    assert "heuristic_L0_per_agent_k16" in {
        c["condition_id"] for c in scripted
    }


def test_dp_k_grid_override_enumerates_dp_cadence_cells():
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1, 8, 24), rt_rates=(2.0, 4.0),
        dp_k_grid=(8, 16, 24),
    )
    dp = [c for c in cells if c["controller"] == "dp_replay"]
    heur = [c for c in cells if c["controller"] == "heuristic"]
    assert {c["interval_k"] for c in dp} == {8, 16, 24}
    assert len(dp) == 6  # 3 K values x 2 levels
    # the heuristic grid is untouched by the dp override
    assert {c["interval_k"] for c in heur} == {1, 8, 24}
    ids = {c["condition_id"] for c in cells}
    assert "dp_replay_L0_k16" in ids and "dp_replay_L1_k8" in ids


def test_dp_command_divergence_policy_by_k(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    dp_k1 = rlm.build_command(
        make_cell(
            controller="dp_replay", condition_id="dp_replay_L0_k1",
            config="level0_6x", interval_k=1,
        ),
        4, paths, llm_wall_cap=360,
    )
    assert dp_k1[dp_k1.index("--divergence-policy") + 1] == "gate"
    dp_k8 = rlm.build_command(
        make_cell(
            controller="dp_replay", condition_id="dp_replay_L0_k8",
            config="level0_6x", interval_k=8,
        ),
        4, paths, llm_wall_cap=360,
    )
    assert dp_k8[dp_k8.index("--divergence-policy") + 1] == "report"


def test_build_row_carries_divergence_covariates():
    row = build_row(
        make_cell(
            controller="dp_replay", condition_id="dp_replay_L0_k8",
            config="level0_6x", interval_k=8,
        ),
        {
            "outcome": "loss", "survival_ticks": 1800,
            "divergence_policy": "report", "overrun_rounds": 4,
            "max_round_overrun_ticks": 55,
            "divergence_reasons": "overrun_rounds=4 (max 55 ticks)",
        },
    )
    assert row["outcome"] == "loss"
    assert row["plan_divergence"] is False
    assert row["divergence_policy"] == "report"
    assert row["overrun_rounds"] == 4
    assert row["max_round_overrun_ticks"] == 55
    assert "overrun_rounds=4" in row["divergence_reasons"]
    # non-dp rows keep the fields as None
    heur_row = build_row(
        make_cell(), {"outcome": "win", "survival_ticks": 3000},
    )
    assert heur_row["divergence_policy"] is None
    assert heur_row["overrun_rounds"] is None


def test_condition_id_labels():
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1, 8, 24), rt_rates=(2.0, 4.0),
    )
    ids = {c["condition_id"] for c in cells}
    for expected in (
        "heuristic_L0_k1", "heuristic_L1_k24", "dp_replay_L1_k1",
        "terra_L1_paused", "luna_L0_replay_f1", "luna_L0_replay_f2",
    ):
        assert expected in ids
    # dp_replay never appears at a throttled cadence.
    assert "dp_replay_L1_k24" not in ids
    assert "dp_replay_L0_k8" not in ids


def test_cadence_nominal_shapes():
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(8,), rt_rates=(2.0,),
    )
    by_id = {c["condition_id"]: c for c in cells}
    assert by_id["heuristic_L0_k8"]["cadence_nominal"] == {"interval_k": 8}
    assert by_id["terra_L0_paused"]["cadence_nominal"] == {"mode": "paused"}
    assert by_id["terra_L0_replay_f1"]["cadence_nominal"] == {
        "mode": "latency_replay", "tick_rate": 2.0,
    }


def test_plan_only_enumerates_expected_cells(tmp_path, capsys):
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path),
        "--scripted-k-grid", "1,8",
        "--llm-rt-rates", "2",
        "--plan-only",
    ])
    rc = rlm.run(args)
    assert rc == 0
    out = capsys.readouterr().out
    # heuristic 2 levels x 2 K = 4, dp_replay 2 levels x 1 (roofline) = 2 ->
    # 6 scripted; llm 2 models x 2 levels x (paused + 1 rt) = 8; total 14.
    assert "cells: 14 (6 scripted, 8 llm)" in out
    assert "heuristic_L0_k1" in out
    assert "terra_L1_paused" in out
    # No summary.jsonl is written in plan-only mode.
    assert not (tmp_path / "summary.jsonl").exists()


# --------------------------------------------------------------------------- #
# Summary row construction and outcome normalization
# --------------------------------------------------------------------------- #
def test_row_has_exactly_contract_fields():
    row = build_row(make_cell(), {"outcome": "win", "survival_ticks": 3000})
    assert set(row.keys()) == EXPECTED_FIELDS


def test_scripted_row_defaults_cadence_provenance():
    # A scripted RESULT_JSON with no gap_unit/mode in its gate dict still
    # records the tick-based provenance so the analysis can label the axis.
    row = build_row(
        make_cell(),
        {"outcome": "win", "survival_ticks": 3000, "gate": {}},
    )
    assert row["gap_unit"] == "sim_ticks"
    assert row["cadence_mode"] == "synchronous"


def test_llm_row_carries_gate_provenance():
    row = build_row(
        llm_cell(),
        {
            "outcome": "loss", "survival_ticks": 1500,
            "gate": {
                "realized_mean_gap": 4.2, "realized_cv": 0.1,
                "realized_dispatch_count": 40,
                "gap_unit": "sim_ticks", "mode": "realtime",
            },
        },
    )
    assert row["gap_unit"] == "sim_ticks"
    assert row["cadence_mode"] == "realtime"
    assert row["realized_mean_gap"] == 4.2


def test_survival_fraction_and_win():
    row = build_row(make_cell(), {"outcome": "win", "survival_ticks": 1500})
    assert row["outcome"] == "win"
    assert row["survival_ticks"] == 1500
    assert row["survival_fraction"] == pytest.approx(0.5)
    assert row["infra_excluded"] is False
    assert row["plan_divergence"] is False


def test_survival_fraction_null_when_no_ticks():
    row = build_row(make_cell(), {"outcome": "max_steps_reached"})
    assert row["survival_ticks"] is None
    assert row["survival_fraction"] is None


@pytest.mark.parametrize(
    "controller,result,returncode,timed_out,parse_error,expected",
    [
        ("heuristic", {"outcome": "win", "survival_ticks": 10}, 0, False, None, "win"),
        ("heuristic", {"outcome": "loss", "survival_ticks": 10}, 0, False, None, "loss"),
        ("terra", {"outcome": "provider_error"}, 0, False, None, "provider_failure"),
        ("heuristic", {"outcome": "max_steps_reached"}, 0, False, None, "action_budget_exhausted"),
        ("terra", {"outcome": "infrastructure_error"}, 0, False, None, "infrastructure_failure"),
        ("terra", {"outcome": "wall_budget_exhausted"}, 0, False, None, "wall_budget_exhausted"),
        ("dp_replay", {"outcome": "plan_divergence"}, 1, False, None, "plan_divergence"),
        ("heuristic", {"outcome": "win"}, 3, False, None, "infrastructure_failure"),
        ("heuristic", None, 0, False, "boom", "infrastructure_failure"),
        ("heuristic", {"outcome": "win"}, 0, True, None, "infrastructure_failure"),
        ("heuristic", {"outcome": "incomplete"}, 0, False, None, "incomplete"),
        ("terra", {"outcome": "unknown"}, 0, False, None, "incomplete"),
        ("heuristic", {"steps": 5}, 0, False, None, "incomplete"),
    ],
)
def test_outcome_normalization_mappings(
    controller, result, returncode, timed_out, parse_error, expected,
):
    outcome = rlm.normalize_outcome(
        controller=controller, result=result, parse_error=parse_error,
        returncode=returncode, timed_out=timed_out, interrupted=False,
    )
    assert outcome == expected


@pytest.mark.parametrize("raw", ["partial", "timeout", "mystery"])
def test_normalize_outcome_fails_loud_on_unmodeled(raw):
    # A terminal outcome the phase-1 vocabulary does not cover (the sim's
    # non-endurance "partial"/"timeout", or anything unexpected) must raise
    # rather than silently bucket to a death, so an out-of-scope config
    # cannot corrupt the survival data unnoticed.
    with pytest.raises(ValueError):
        rlm.normalize_outcome(
            controller="heuristic", result={"outcome": raw},
            parse_error=None, returncode=0, timed_out=False, interrupted=False,
        )


def test_infra_excluded_flag_tracks_outcome():
    infra = build_row(
        make_cell(controller="terra", stratum="llm"),
        {"outcome": "infrastructure_error"},
    )
    assert infra["infra_excluded"] is True
    provider = build_row(
        make_cell(controller="terra", stratum="llm"),
        {"outcome": "provider_error"},
    )
    assert provider["infra_excluded"] is True
    loss = build_row(make_cell(), {"outcome": "loss", "survival_ticks": 5})
    assert loss["infra_excluded"] is False


def test_plan_divergence_passthrough():
    cell = make_cell(
        controller="dp_replay", stratum="scripted",
        condition_id="dp_replay_L0_k1",
    )
    row = build_row(cell, {"outcome": "plan_divergence"}, returncode=1)
    assert row["outcome"] == "plan_divergence"
    assert row["plan_divergence"] is True
    assert row["infra_excluded"] is False
    # A non-dp_replay controller never sets the plan_divergence flag.
    other = build_row(make_cell(), {"outcome": "win", "survival_ticks": 1})
    assert other["plan_divergence"] is False


def test_scripted_cost_and_tokens_are_zero():
    row = build_row(
        make_cell(), {"outcome": "win", "survival_ticks": 1},
        tokens_prompt=999, tokens_completion=999, served_model="x",
        tokens_cached=5, tokens_cache_write=5,
    )
    assert row["tokens_prompt"] == 0
    assert row["tokens_completion"] == 0
    assert row["tokens_cached"] == 0
    assert row["tokens_cache_write"] == 0
    assert row["cost_usd"] == 0.0
    assert row["cost_usd_legacy_flat"] == 0.0
    assert row["pricing_basis"] is None
    assert row["served_model"] is None


def test_llm_cost_legacy_flat_and_served_model():
    cell = llm_cell()
    row = build_row(
        cell, {"outcome": "win", "survival_ticks": 3000},
        tokens_prompt=1_000_000, tokens_completion=1_000_000,
        served_model="openai.gpt-5.6-terra", pricing=LEGACY,
    )
    assert row["tokens_prompt"] == 1_000_000
    assert row["cost_usd"] == pytest.approx(2.5 + 10.0)
    assert row["cost_usd_legacy_flat"] == pytest.approx(row["cost_usd"])
    assert row["pricing_basis"] == "legacy_flat"
    assert row["served_model"] == "openai.gpt-5.6-terra"


def test_llm_cost_bedrock_list_cache_aware_identity():
    from tools.baselines.llm_pricing import price_for

    price = price_for("openai.gpt-5.6-terra")
    row = build_row(
        llm_cell(), {"outcome": "win", "survival_ticks": 3000},
        tokens_prompt=1_000_000, tokens_completion=100_000,
        tokens_cached=600_000, tokens_cache_write=100_000,
    )
    expected = (
        0.3 * price.input_per_mtok
        + 0.6 * price.cache_read_per_mtok
        + 0.1 * price.cache_write_per_mtok
        + 0.1 * price.output_per_mtok
    )
    assert row["pricing_basis"] == "bedrock_list"
    assert row["cost_usd"] == pytest.approx(expected)
    assert row["tokens_cached"] == 600_000
    assert row["tokens_cache_write"] == 100_000
    # The legacy figure ignores caching entirely.
    assert row["cost_usd_legacy_flat"] == pytest.approx(2.5 + 1.0)
    # Without cache fields the identity collapses to flat list pricing.
    plain = build_row(
        llm_cell(), {"outcome": "win", "survival_ticks": 3000},
        tokens_prompt=1_000_000, tokens_completion=0,
    )
    assert plain["cost_usd"] == pytest.approx(price.input_per_mtok)


def test_llm_cost_differs_per_model():
    terra = build_row(
        llm_cell(), {"outcome": "win", "survival_ticks": 1},
        tokens_prompt=1_000_000, tokens_completion=0,
    )
    luna = build_row(
        llm_cell(
            controller="luna", condition_id="luna_L1_replay_f1",
            model="openai.gpt-5.6-luna",
        ),
        {"outcome": "win", "survival_ticks": 1},
        tokens_prompt=1_000_000, tokens_completion=0,
    )
    assert terra["cost_usd"] == pytest.approx(2.20)
    assert luna["cost_usd"] == pytest.approx(0.22)
    assert terra["cost_usd_legacy_flat"] == luna["cost_usd_legacy_flat"]


def test_row_carries_conversation_and_cache_mode():
    row = build_row(
        llm_cell(),
        {"outcome": "win", "survival_ticks": 1,
         "conversation_mode": "stateless", "cache_mode": "explicit"},
    )
    assert row["conversation_mode"] == "stateless"
    assert row["cache_mode"] == "explicit"
    bare = build_row(make_cell(), {"outcome": "win", "survival_ticks": 1})
    assert bare["conversation_mode"] is None and bare["cache_mode"] is None
    assert bare["mechanics_in_system_prompt"] is None


def test_row_carries_mechanics_in_system_prompt():
    on = build_row(
        llm_cell(),
        {"outcome": "win", "survival_ticks": 1, "mechanics_in_system_prompt": True},
    )
    off = build_row(
        llm_cell(),
        {"outcome": "win", "survival_ticks": 1, "mechanics_in_system_prompt": False},
    )
    assert on["mechanics_in_system_prompt"] is True
    assert off["mechanics_in_system_prompt"] is False


def test_resolve_pricing_legacy_override(tmp_path):
    default = rlm.resolve_pricing(_args_for(tmp_path))
    assert default.basis == "bedrock_list"
    explicit = rlm.resolve_pricing(_args_for(tmp_path, pricing="legacy_flat"))
    assert explicit.basis == "legacy_flat"
    override = rlm.resolve_pricing(_args_for(tmp_path, price_in_per_mtok=3.0))
    assert override.basis == "legacy_flat"
    assert override.price_in_per_mtok == 3.0
    assert override.price_out_per_mtok == rlm.DEFAULT_PRICE_OUT_PER_MTOK
    # Passing the legacy default value still counts as passing the flag.
    parser = rlm.build_arg_parser()
    same_as_default = parser.parse_args(
        ["--out-dir", str(tmp_path), "--price-in-per-mtok", "2.5"]
    )
    assert rlm.resolve_pricing(same_as_default).basis == "legacy_flat"
    untouched = parser.parse_args(["--out-dir", str(tmp_path)])
    assert untouched.price_in_per_mtok is None
    assert rlm.resolve_pricing(untouched).basis == "bedrock_list"


def test_trace_token_totals_sums_cached_fields(tmp_path):
    trace = tmp_path / "t.jsonl"
    rows = [
        {"record_type": "episode_header", "served_model": "m"},
        {"tokens_prompt": 100, "tokens_completion": 10, "served_model": "m"},
        {"tokens_prompt": 200, "tokens_completion": 20, "tokens_cached": 150,
         "tokens_cache_write": 40, "served_model": "m"},
        {"tokens_prompt": -1, "tokens_cached": "x"},
    ]
    trace.write_text("".join(json.dumps(r) + "\n" for r in rows))
    totals = rlm.trace_token_totals(trace)
    assert (totals.prompt, totals.completion, totals.cached, totals.cache_write) == (
        300, 30, 150, 40
    )
    assert totals.served_model == "m"
    assert rlm.trace_token_totals(tmp_path / "missing.jsonl") == rlm.TraceTokenTotals()


def test_realized_gate_metrics_extracted():
    result = {
        "outcome": "win", "survival_ticks": 3000,
        "gate": {
            "realized_mean_gap": 7.5, "realized_cv": 0.4,
            "realized_dispatch_count": 42,
        },
    }
    row = build_row(make_cell(), result)
    assert row["realized_mean_gap"] == pytest.approx(7.5)
    assert row["realized_cv"] == pytest.approx(0.4)
    assert row["realized_dispatch_count"] == 42
    # Missing gate leaves the fields null.
    bare = build_row(make_cell(), {"outcome": "win", "survival_ticks": 1})
    assert bare["realized_mean_gap"] is None


# --------------------------------------------------------------------------- #
# Seed selection
# --------------------------------------------------------------------------- #
def test_default_seeds_exclude_smoke():
    scripted = rlm.stratum_seeds("scripted", None, include_smoke=False)
    llm = rlm.stratum_seeds("llm", None, include_smoke=False)
    assert 0 not in scripted
    assert 0 not in llm
    assert scripted == list(range(1, 31))
    assert llm == list(range(1, 13))


def test_include_smoke_prepends_seed_zero():
    scripted = rlm.stratum_seeds("scripted", None, include_smoke=True)
    assert scripted[0] == 0
    assert scripted.count(0) == 1
    assert scripted == [0] + list(range(1, 31))


def test_explicit_seed_zero_without_flag_errors():
    with pytest.raises(SystemExit):
        rlm.stratum_seeds("scripted", [0, 1, 2], include_smoke=False)


def test_explicit_seed_zero_with_flag_ok():
    seeds = rlm.stratum_seeds("scripted", [0, 3], include_smoke=True)
    assert seeds == [0, 3]


# --------------------------------------------------------------------------- #
# Spend gate
# --------------------------------------------------------------------------- #
def test_spend_gate_blocks_when_projection_exceeds_cap():
    records = [{"cost_usd": 4.0}, {"cost_usd": 6.0}]
    current = rlm.cumulative_spend_usd(records)
    assert current == pytest.approx(10.0)
    estimate = rlm.next_episode_estimate_usd(
        rlm.observed_episode_costs(records), floor=1.0
    )
    assert estimate == pytest.approx(6.0)
    assert rlm.projected_would_exceed_cap(current, estimate, cap=15.0) is True
    assert rlm.projected_would_exceed_cap(current, estimate, cap=20.0) is False
    assert rlm.projected_would_exceed_cap(current, estimate, cap=None) is False


def test_aggregate_spend_ledger_reserves_settles_and_blocks_duplicates(tmp_path):
    ledger = tmp_path / "aggregate-spend.jsonl"
    allowed, committed = rlm.reserve_aggregate_spend(
        ledger, key="phase12:a", estimate=6.0, cap=10.0,
    )
    assert allowed is True
    assert committed == pytest.approx(6.0)

    # A reservation is a one-shot launch token. A restarted campaign cannot
    # charge a second provider call to the same key.
    allowed, committed = rlm.reserve_aggregate_spend(
        ledger, key="phase12:a", estimate=6.0, cap=10.0,
    )
    assert allowed is False
    assert committed == pytest.approx(6.0)

    rlm.settle_aggregate_spend(ledger, key="phase12:a", actual=4.0)
    rows = rlm.load_jsonl(ledger)
    assert rlm.ledger_committed_spend_usd(rows) == pytest.approx(4.0)

    allowed, committed = rlm.reserve_aggregate_spend(
        ledger, key="phase3:b", estimate=7.0, cap=10.0,
    )
    assert allowed is False
    assert committed == pytest.approx(4.0)

    allowed, committed = rlm.reserve_aggregate_spend(
        ledger, key="phase3:b", estimate=6.0, cap=10.0,
    )
    assert allowed is True
    assert committed == pytest.approx(10.0)

    rlm.settle_aggregate_spend(ledger, key="phase3:b", actual=2.0)
    # Keys outside the batch:condition:seed=N:attempt=M format fall back to the
    # campaign-wide observed maximum (4), which raises a lower estimate (1).
    allowed, committed = rlm.reserve_aggregate_spend(
        ledger, key="phase3:c", estimate=1.0, cap=10.0,
    )
    assert allowed is True
    assert committed == pytest.approx(10.0)


def test_ledger_estimate_is_scoped_per_condition(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    costly = "b:terra_L0_replay_f1:seed=0:attempt=1"
    cheap = "b:luna_L0_paused:seed=0:attempt=1"
    assert rlm.ledger_key_condition(costly) == "terra_L0_replay_f1"
    assert rlm.ledger_key_condition("phase3:c") is None
    rlm.reserve_aggregate_spend(ledger, key=costly, estimate=25.0, cap=None)
    rlm.settle_aggregate_spend(ledger, key=costly, actual=152.19)
    # A different condition is reserved at its own estimate, not at the
    # costliest episode ever settled.
    allowed, committed = rlm.reserve_aggregate_spend(
        ledger, key=cheap, estimate=8.0, cap=None,
    )
    assert allowed is True
    assert committed == pytest.approx(152.19 + 8.0)
    # The same condition is still ratcheted to its own observed maximum.
    allowed, committed = rlm.reserve_aggregate_spend(
        ledger, key="b:terra_L0_replay_f1:seed=1:attempt=1", estimate=25.0,
        cap=None,
    )
    assert allowed is True
    assert committed == pytest.approx(152.19 + 8.0 + 152.19)
    rows = rlm.load_jsonl(ledger)
    assert rlm.ledger_condition_max_actual(rows, cheap) == 0.0
    assert rlm.ledger_condition_max_actual(rows, costly) == pytest.approx(152.19)


# --------------------------------------------------------------------------- #
# Resume and infra-only retry (execute_attempt mocked)
# --------------------------------------------------------------------------- #
def _args_for(tmp_path, **overrides):
    parser = rlm.build_arg_parser()
    argv = ["--out-dir", str(tmp_path)]
    args = parser.parse_args(argv)
    for key, value in overrides.items():
        setattr(args, key, value)
    return args


def test_resume_skips_present_and_retries_infra(tmp_path, monkeypatch):
    cell = make_cell()
    summary_path = tmp_path / "summary.jsonl"

    def row_for(seed, attempt, outcome):
        return build_row(
            cell,
            {"outcome": outcome, "survival_ticks": 1500}
            if outcome in ("win", "loss") else {"outcome": outcome},
            seed=seed, attempt=attempt, returncode=0,
        )

    # Pre-populate: seed 5 settled (win a1), seed 6 has one infra attempt.
    with summary_path.open("w") as handle:
        handle.write(json.dumps(row_for(5, 1, "win"), sort_keys=True) + "\n")
        handle.write(
            json.dumps(row_for(6, 1, "infrastructure_error"), sort_keys=True)
            + "\n"
        )

    calls = []

    def fake_execute_attempt(*, condition_dir, cell, seed, attempt, simulator, args):
        calls.append((seed, attempt))
        return row_for(seed, attempt, "win")

    monkeypatch.setattr(rlm, "execute_attempt", fake_execute_attempt)

    args = _args_for(tmp_path, max_attempts=2)
    rlm.run_condition(
        cell=cell, seeds=[5, 6, 7], out_dir=tmp_path,
        summary_path=summary_path, simulator=Path("/nonexistent/thaw-sim"),
        args=args,
    )

    # seed 5 is skipped (settled); seed 6 retries as attempt 2; seed 7 runs a1.
    assert calls == [(6, 2), (7, 1)]
    rows = rlm.load_jsonl(summary_path)
    keys = {(r["condition_id"], r["seed"], r["attempt"]) for r in rows}
    assert (cell["condition_id"], 6, 2) in keys
    assert (cell["condition_id"], 7, 1) in keys


def test_retry_stops_at_max_attempts(tmp_path, monkeypatch):
    cell = make_cell()
    summary_path = tmp_path / "summary.jsonl"
    summary_path.touch()
    calls = []

    def fake_execute_attempt(*, condition_dir, cell, seed, attempt, simulator, args):
        calls.append((seed, attempt))
        return build_row(
            cell, {"outcome": "infrastructure_error"}, seed=seed, attempt=attempt,
        )

    monkeypatch.setattr(rlm, "execute_attempt", fake_execute_attempt)
    args = _args_for(tmp_path, max_attempts=2)
    rlm.run_condition(
        cell=cell, seeds=[3], out_dir=tmp_path, summary_path=summary_path,
        simulator=Path("/nonexistent/thaw-sim"), args=args,
    )
    # Two infra attempts then give up (no third).
    assert calls == [(3, 1), (3, 2)]


def test_capability_failure_not_retried(tmp_path, monkeypatch):
    cell = make_cell()
    summary_path = tmp_path / "summary.jsonl"
    summary_path.touch()
    calls = []

    def fake_execute_attempt(*, condition_dir, cell, seed, attempt, simulator, args):
        calls.append((seed, attempt))
        return build_row(
            cell, {"outcome": "loss", "survival_ticks": 100},
            seed=seed, attempt=attempt,
        )

    monkeypatch.setattr(rlm, "execute_attempt", fake_execute_attempt)
    args = _args_for(tmp_path, max_attempts=2)
    rlm.run_condition(
        cell=cell, seeds=[3], out_dir=tmp_path, summary_path=summary_path,
        simulator=Path("/nonexistent/thaw-sim"), args=args,
    )
    # A capability failure (loss) is the measurement; never retried.
    assert calls == [(3, 1)]


def test_llm_spend_cap_raises(tmp_path, monkeypatch):
    cell = llm_cell(condition_id="terra_L1_rt_f1")
    summary_path = tmp_path / "summary.jsonl"
    # A prior expensive row pushes projected spend over the cap.
    with summary_path.open("w") as handle:
        handle.write(
            json.dumps(
                build_row(
                    cell, {"outcome": "win", "survival_ticks": 3000},
                    seed=1, attempt=1, tokens_prompt=4_000_000,
                    tokens_completion=0,
                ),
                sort_keys=True,
            )
            + "\n"
        )

    def fake_execute_attempt(*, condition_dir, cell, seed, attempt, simulator, args):
        raise AssertionError("must not launch past the cap")

    monkeypatch.setattr(rlm, "execute_attempt", fake_execute_attempt)
    args = _args_for(
        tmp_path, max_attempts=2, max_spend_usd=5.0,
        episode_cost_estimate_usd=2.0,
    )
    with pytest.raises(rlm.SpendCapReached):
        rlm.run_condition(
            cell=cell, seeds=[2], out_dir=tmp_path, summary_path=summary_path,
            simulator=Path("/nonexistent/thaw-sim"), args=args,
        )


# --------------------------------------------------------------------------- #
# Command builders
# --------------------------------------------------------------------------- #
def test_scripted_commands_carry_gate_and_schedule(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    heur = rlm.build_command(
        make_cell(interval_k=8), 4, paths, llm_wall_cap=360,
    )
    assert "--synchronous" in heur and "--no-realtime" in heur
    assert "--action-interval-ticks" in heur
    assert heur[heur.index("--action-interval-ticks") + 1] == "8"
    assert heur[heur.index("--seed") + 1] == "4"

    dp = rlm.build_command(
        make_cell(
            controller="dp_replay", condition_id="dp_replay_L0_k1",
            config="level0_6x", interval_k=1,
        ),
        4, paths, llm_wall_cap=360,
    )
    assert "--schedule" in dp
    assert dp[dp.index("--schedule") + 1].endswith(
        "schedule_level0_6x_first_feasible.json"
    )
    assert "--overrun-tolerance-ticks" in dp

    primary_dp = rlm.build_command(
        make_cell(
            controller="dp_replay", condition_id="dp_replay_L0_k1",
            config="level0_1x", interval_k=1,
        ),
        4, paths, llm_wall_cap=360,
    )
    assert primary_dp[primary_dp.index("--schedule") + 1].endswith(
        "schedule_level0_1x_exhaustive.json"
    )
    assert primary_dp[
        primary_dp.index("--overrun-tolerance-ticks") + 1
    ] == "0"


def test_attempt_paths_isolate_simulator_metrics(tmp_path):
    paths = rlm.output_paths(tmp_path, llm_cell(), seed=3, attempt=2)
    assert paths["metrics"].parent.name == "metrics"
    assert paths["metrics"].name.endswith("_s3_a2.bin")


def test_manifest_records_llm_max_steps(tmp_path):
    args = _args_for(tmp_path, llm_max_steps=800)
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1,), rt_rates=(2.0,),
    )
    sim = rlm.ROOT / "target" / "release" / "thaw-sim"
    if not sim.exists():
        pytest.skip("built thaw-sim required for manifest provenance")
    manifest = rlm.build_manifest(
        args=args, cells=cells,
        scripted_seed_list=[1], llm_seed_list=[1],
        git={"commit": "test"}, simulator=sim,
        created="2026-08-28T00:00:00Z",
    )
    assert manifest["llm_max_steps"] == 800


def test_axis_families_enumerate_axis_level():
    for family, axis_label, axis_config in (
        ("spec", "SPEC", "spec_1x"),
        ("nonstat", "NONSTAT", "nonstat_1x"),
        ("scale", "SCALE4", "scale4_1x"),
    ):
        cells = rlm.enumerate_cells(
            batch_id="b", family=family, k_grid=(1,), rt_rates=(2.0,),
        )
        llm = [c for c in cells if c["stratum"] == "llm"]
        # the axis LLM confirmation cells exist for both models on the axis level
        axis_llm = {
            c["condition_id"] for c in llm if c["level"] == axis_label
        }
        assert f"terra_{axis_label}_paused" in axis_llm
        assert f"luna_{axis_label}_paused" in axis_llm
        assert all(
            c["config"] == axis_config
            for c in cells if c["level"] == axis_label
        )
        # the canonical L0 reference is paired in
        assert any(
            c["config"] == "level0_1x" and c["level"] == "L0"
            for c in cells
        )


def test_specialization_adds_separately_labeled_lane_assignment_baseline():
    cells = rlm.enumerate_cells(
        batch_id="b", family="spec", k_grid=(1, 8), rt_rates=(3.0,)
    )
    v2 = [cell for cell in cells if cell["controller"] == "heuristic_v2"]
    assert {cell["condition_id"] for cell in v2} == {
        "heuristic_v2_SPEC_k1",
        "heuristic_v2_SPEC_k8",
    }
    assert all(cell["config"] == "spec_1x" for cell in v2)

    paths = {"trace": Path("t"), "log": Path("l")}
    command = rlm.build_command(v2[0], 1, paths, llm_wall_cap=360)
    assert "--lane-assignment" in command


def test_axis_primary_configs_use_exhaustive_schedules():
    for config in ("spec_1x", "nonstat_1x", "scale4_1x"):
        assert rlm.schedule_path(config).name == f"schedule_{config}_exhaustive.json"


def test_two_agent_axes_use_zero_tolerance_and_scale4_declares_serial_skew():
    for config in ("spec_1x", "nonstat_1x"):
        assert rlm.overrun_tolerance_ticks(config) == 0
    assert rlm.overrun_tolerance_ticks("scale4_1x") == 12


def test_default_family_unchanged_by_axis_addition():
    # Adding axis families must not change the base 6x enumeration.
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x",
        k_grid=rlm.DEFAULT_SCRIPTED_K_GRID, rt_rates=rlm.DEFAULT_LLM_RT_RATES,
    )
    assert {c["level"] for c in cells} == {"L0", "L1"}
    assert len(cells) == 2 * len(rlm.DEFAULT_SCRIPTED_K_GRID) + 2 + 8


def test_fast_family_enumerates_fast_configs():
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x_fast",
        k_grid=(1, 8), rt_rates=(2.0,),
    )
    l0 = {c["config"] for c in cells if c["level"] == "L0"}
    l1 = {c["config"] for c in cells if c["level"] == "L1"}
    assert l0 == {"level0_6x_fast"}
    assert l1 == {"level1_6x_fast"}
    assert rlm.LEVEL_CONFIGS["L0"]["6x_fast"] == "level0_6x_fast"
    assert rlm.LEVEL_CONFIGS["L1"]["6x_fast"] == "level1_6x_fast"


def test_llm_max_steps_override(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    default_cmd = rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360)
    assert default_cmd[default_cmd.index("--max-steps") + 1] == str(
        rlm.LLM_MAX_STEPS
    )
    override = rlm.build_command(
        llm_cell(), 2, paths, llm_wall_cap=360, llm_max_steps=800
    )
    assert override[override.index("--max-steps") + 1] == "800"
    # scripted commands are unaffected by the llm override
    scripted = rlm.build_command(
        make_cell(interval_k=8), 2, paths, llm_wall_cap=360, llm_max_steps=800
    )
    assert scripted[scripted.index("--max-steps") + 1] == str(
        rlm.SCRIPTED_MAX_STEPS
    )


def test_llm_commands_paused_vs_latency_replay(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    paused = rlm.build_command(
        llm_cell(condition_id="terra_L0_paused", cadence_arm="paused",
                 cadence_nominal={"mode": "paused"}, tick_rate=None),
        2, paths, llm_wall_cap=360,
    )
    assert "--synchronous" in paused and "--no-realtime" in paused
    assert "--tick-rate" not in paused
    assert paused[paused.index("--model") + 1] == "openai.gpt-5.6-terra"

    replay = rlm.build_command(
        llm_cell(), 2, paths, llm_wall_cap=360,
    )
    assert "--synchronous" in replay and "--no-realtime" in replay
    assert replay[replay.index("--sync-tool-mode") + 1] == "nonblocking"
    assert replay[replay.index("--latency-replay-rate") + 1] == "3.0"
    assert replay[replay.index("--wall-timeout") + 1] == "360"
    assert "--step-log" in replay
    # Zero disables the action cap; only terminal state or the independently
    # classified wall guard can end a valid episode.
    assert paused[paused.index("--max-steps") + 1] == str(rlm.LLM_MAX_STEPS)
    assert replay[replay.index("--max-steps") + 1] == str(rlm.LLM_MAX_STEPS)
    assert rlm.LLM_MAX_STEPS == 0
    # Defaults reproduce the Amendment 1 instrument.
    assert paused[paused.index("--provider") + 1] == "mantle"
    assert paused[paused.index("--mantle-conversation-mode") + 1] == "stateless"
    assert paused[paused.index("--mantle-cache-mode") + 1] == "explicit"
    assert "--fake-latency-ms" not in paused


def test_llm_command_threads_provider_and_cache_flags(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    fake = rlm.build_command(
        llm_cell(), 2, paths, llm_wall_cap=360, llm_provider="fake",
        conversation_mode="stateless", cache_mode="explicit",
        fake_latency_ms=50.0,
    )
    assert fake[fake.index("--provider") + 1] == "fake"
    assert fake[fake.index("--mantle-conversation-mode") + 1] == "stateless"
    assert fake[fake.index("--mantle-cache-mode") + 1] == "explicit"
    assert fake[fake.index("--fake-latency-ms") + 1] == "50.0"
    mantle = rlm.build_command(
        llm_cell(), 2, paths, llm_wall_cap=360, llm_provider="mantle",
        conversation_mode="stateless", cache_mode="implicit",
    )
    assert mantle[mantle.index("--provider") + 1] == "mantle"
    assert mantle[mantle.index("--mantle-cache-mode") + 1] == "implicit"
    assert "--fake-latency-ms" not in mantle
    # Defaults reproduce the agent's default surface explicitly.
    assert mantle[mantle.index("--mantle-reasoning-replay") + 1] == "by_id"
    assert "--mechanics-in-system-prompt" in mantle
    assert "--no-mechanics-in-system-prompt" not in mantle
    legacy = rlm.build_command(
        llm_cell(), 2, paths, llm_wall_cap=360, reasoning_replay="encrypted",
        mechanics_in_system_prompt=False,
    )
    assert legacy[legacy.index("--mantle-reasoning-replay") + 1] == "encrypted"
    assert "--no-mechanics-in-system-prompt" in legacy
    assert "--mechanics-in-system-prompt" not in legacy


def test_runner_threads_reasoning_replay_and_mechanics_flags(tmp_path):
    args = _args_for(
        tmp_path, llm_reasoning_replay="encrypted",
        llm_mechanics_in_system_prompt="off",
    )
    assert rlm.mechanics_flag(args) is False
    assert rlm.mechanics_flag(_args_for(tmp_path)) is True
    simulator = tmp_path / "thaw-sim"
    simulator.write_bytes(b"not a real binary")
    manifest = rlm.build_manifest(
        args=args, cells=[llm_cell()], scripted_seed_list=[], llm_seed_list=[1],
        git={"head": "x"}, simulator=simulator, created="2026-01-01T00:00:00Z",
    )
    instrument = manifest["llm_instrument"]
    assert instrument["reasoning_replay"] == "encrypted"
    assert instrument["mechanics_in_system_prompt"] is False
    assert instrument["conversation_mode"] == "stateless"
    assert manifest["prereg"]["name"] == "reset8_2hz_amendment1"
    assert manifest["prereg_divergences"] == []


def test_cli_rejects_explicit_cache_without_stateless(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["run_level_matrix.py", "--out-dir", str(tmp_path),
         "--llm-conversation-mode", "chained",
         "--llm-cache-mode", "explicit", "--plan-only"],
    )
    with pytest.raises(SystemExit) as excinfo:
        rlm.main()
    assert excinfo.value.code == 2


def test_execute_attempt_uses_trace_totals_and_pricing(tmp_path, monkeypatch):
    cell = llm_cell()
    condition_dir = tmp_path / cell["condition_id"]
    paths = rlm.output_paths(condition_dir, cell, 1, 1)

    def fake_run_controller(cmd, simulator, run_id, timeout, metrics_path=None):
        paths["trace"].parent.mkdir(parents=True, exist_ok=True)
        rows = [
            {"tokens_prompt": 1_000_000, "tokens_completion": 0,
             "served_model": "openai.gpt-5.6-terra"},
            {"tokens_prompt": 1_000_000, "tokens_completion": 100_000,
             "tokens_cached": 900_000, "served_model": "openai.gpt-5.6-terra"},
        ]
        paths["trace"].write_text("".join(json.dumps(r) + "\n" for r in rows))
        result = {"outcome": "win", "survival_ticks": 3000,
                  "conversation_mode": "stateless", "cache_mode": "implicit"}
        return f"RESULT_JSON: {json.dumps(result)}\n", 0, False, 3.0

    monkeypatch.setattr(rlm, "run_controller", fake_run_controller)
    args = _args_for(tmp_path)
    row = rlm.execute_attempt(
        condition_dir=condition_dir, cell=cell, seed=1, attempt=1,
        simulator=Path("/nonexistent"), args=args,
    )
    from tools.baselines.llm_pricing import price_for
    price = price_for("openai.gpt-5.6-terra")
    expected = (
        1.1 * price.input_per_mtok + 0.9 * price.cache_read_per_mtok
        + 0.1 * price.output_per_mtok
    )
    assert row["tokens_prompt"] == 2_000_000
    assert row["tokens_cached"] == 900_000
    assert row["cost_usd"] == pytest.approx(expected)
    assert row["cost_usd_legacy_flat"] == pytest.approx(2 * 2.5 + 1.0)
    assert row["conversation_mode"] == "stateless"
    assert row["cache_mode"] == "implicit"
    assert row["served_model"] == "openai.gpt-5.6-terra"


def test_projection_abort_after_settle(tmp_path, monkeypatch):
    paused = llm_cell(
        condition_id="terra_L1_paused", cadence_arm="paused",
        cadence_nominal={"mode": "paused"}, tick_rate=None,
    )
    replay = llm_cell()
    summary_path = tmp_path / "summary.jsonl"
    summary_path.touch()

    def fake_execute_attempt(*, condition_dir, cell, seed, attempt, simulator, args):
        return build_row(
            cell, {"outcome": "win", "survival_ticks": 3000}, seed=seed,
            attempt=attempt, tokens_prompt=4_000_000, tokens_completion=0,
            pricing=LEGACY,
        )

    monkeypatch.setattr(rlm, "execute_attempt", fake_execute_attempt)
    # Plan: two conditions x seeds 1-3. The first settle costs 10; the two
    # remaining episodes of the observed condition project at 10 each
    # (est_observed 20), the three episodes of the never-observed replay
    # condition sit at the floor (est_floor 6) and do not drive the abort.
    # committed 10 + est_observed 20 = 30 > 15 x 1.5, so the projection
    # aborts after the very first settle.
    args = _args_for(
        tmp_path, max_attempts=2, max_spend_usd=15.0,
        episode_cost_estimate_usd=2.0, projection_abort_factor=1.5,
    )
    args.llm_plan = [(c, s) for s in (1, 2, 3) for c in (paused, replay)]
    with pytest.raises(rlm.SpendCapReached):
        rlm.run_condition_seed(
            cell=paused, seed=1, out_dir=tmp_path, summary_path=summary_path,
            simulator=Path("/nonexistent"), args=args,
        )
    rows = rlm.load_jsonl(summary_path)
    assert len(rows) == 1  # the settled episode is kept
    # A generous cap does not abort.
    summary_path.write_text("")
    args = _args_for(
        tmp_path, max_attempts=2, max_spend_usd=200.0,
        episode_cost_estimate_usd=2.0,
    )
    args.llm_plan = [(c, s) for s in (1, 2, 3) for c in (paused, replay)]
    rlm.run_condition_seed(
        cell=paused, seed=1, out_dir=tmp_path, summary_path=summary_path,
        simulator=Path("/nonexistent"), args=args,
    )
    projection = rlm.projected_remaining_usd(
        rlm.load_jsonl(summary_path), args.llm_plan, 2.0, 2,
    )
    assert projection.remaining == 5
    assert projection.remaining_observed == 2
    assert projection.est_observed == pytest.approx(2 * 10.0)
    assert projection.est_floor == pytest.approx(3 * 2.0)
    assert projection.in_flight == 0


def test_projection_does_not_abort_realistic_plan_after_first_episode(tmp_path, monkeypatch):
    """80 planned episodes, cap 100, first episode 1.28: the floor-priced
    never-observed conditions (79 x 2.0 = 158) must not abort the run; only
    the observed condition's 9 remaining seeds (11.5) count."""
    cells = [
        llm_cell(
            condition_id=f"{model}_{level}_{arm}", controller=model,
            model=f"openai.gpt-5.6-{model}", cadence_arm=arm,
            cadence_nominal={"mode": "paused"} if arm == "paused" else {"mode": "latency_replay", "tick_rate": 2.0},
            tick_rate=None if arm == "paused" else 2.0, level=level,
        )
        for model in ("terra", "luna") for level in ("L0", "L1")
        for arm in ("paused", "replay_f1")
    ]
    assert len(cells) == 8
    summary_path = tmp_path / "summary.jsonl"
    summary_path.touch()

    def fake_execute_attempt(*, condition_dir, cell, seed, attempt, simulator, args):
        return build_row(
            cell, {"outcome": "win", "survival_ticks": 3000}, seed=seed,
            attempt=attempt, tokens_prompt=512_000, tokens_completion=0,
            pricing=LEGACY,  # 1.28 USD
        )

    monkeypatch.setattr(rlm, "execute_attempt", fake_execute_attempt)
    args = _args_for(
        tmp_path, max_attempts=2, max_spend_usd=100.0,
        episode_cost_estimate_usd=2.0, projection_abort_factor=1.5,
    )
    args.llm_plan = [(c, s) for s in range(1, 11) for c in cells]
    assert len(args.llm_plan) == 80
    rlm.run_condition_seed(
        cell=cells[0], seed=1, out_dir=tmp_path, summary_path=summary_path,
        simulator=Path("/nonexistent"), args=args,
    )
    projection = rlm.projected_remaining_usd(rlm.load_jsonl(summary_path), args.llm_plan, 2.0, 2)
    assert projection.remaining == 79
    assert projection.remaining_observed == 9
    assert projection.est_observed == pytest.approx(9 * 1.28)
    assert projection.est_floor == pytest.approx(70 * 2.0)


def test_projection_excludes_in_flight_reservations(tmp_path):
    paused = llm_cell(
        condition_id="terra_L1_paused", cadence_arm="paused",
        cadence_nominal={"mode": "paused"}, tick_rate=None,
    )
    rows = [
        build_row(paused, {"outcome": "win", "survival_ticks": 3000}, seed=1,
                  tokens_prompt=4_000_000, tokens_completion=0, pricing=LEGACY),
    ]
    plan = [(paused, s) for s in (1, 2, 3, 4)]
    ledger = [
        {"key": f"{paused['batch_id']}:terra_L1_paused:seed=2:attempt=1",
         "status": "reserved", "reserved_usd": 10.0},
        {"key": f"{paused['batch_id']}:terra_L1_paused:seed=3:attempt=1",
         "status": "reserved", "reserved_usd": 10.0},
        {"key": f"{paused['batch_id']}:terra_L1_paused:seed=3:attempt=1",
         "status": "settled", "actual_usd": 9.0},
    ]
    projection = rlm.projected_remaining_usd(rows, plan, 2.0, 2, ledger)
    # seed 1 settled in rows; seed 2 reserved (in flight, already committed);
    # seed 3 settled in the ledger but not yet in rows (counts as remaining);
    # seed 4 remaining.
    assert projection.in_flight == 1
    assert projection.remaining == 2
    assert projection.est_observed == pytest.approx(2 * 10.0)
    without_ledger = rlm.projected_remaining_usd(rows, plan, 2.0, 2)
    assert without_ledger.remaining == 3 and without_ledger.in_flight == 0


def test_per_condition_estimate_isolates_cheap_cell(tmp_path):
    rows = [
        {"condition_id": "terra_L0_replay_f1", "cost_usd": 152.19},
        {"condition_id": "luna_L0_paused", "cost_usd": 8.33},
    ]
    assert rlm.next_episode_estimate_usd(
        rlm.observed_episode_costs(rows, "luna_L0_paused"), 2.0
    ) == pytest.approx(8.33)
    assert rlm.next_episode_estimate_usd(
        rlm.observed_episode_costs(rows, "terra_L1_paused"), 2.0
    ) == pytest.approx(2.0)
    assert rlm.next_episode_estimate_usd(
        rlm.observed_episode_costs(rows), 2.0
    ) == pytest.approx(152.19)


# --------------------------------------------------------------------------- #
# Automatic S3 preservation wiring (no real S3; internals mocked)
# --------------------------------------------------------------------------- #
def test_s3_destination_for_null_when_unset(tmp_path):
    args = _args_for(tmp_path, s3_bucket=None)
    assert rlm.s3_destination_for(args) is None


def test_s3_destination_for_uri_when_set(tmp_path):
    run_dir = tmp_path / "2026-08-28-campaign"
    args = _args_for(
        run_dir, s3_bucket="my-bucket", s3_prefix="thaw-experiments",
        batch_id="phase2-cadence-fair",
    )
    assert rlm.s3_destination_for(args) == (
        "s3://my-bucket/thaw-experiments/phase2/phase2-cadence-fair/"
        "2026-08-28-campaign/"
    )


def _offline_run(tmp_path, monkeypatch, **arg_overrides):
    """Run run() fully offline, recording any sync_dir_to_s3 calls."""
    calls = []
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(
        rlm, "require_clean_head", lambda **k: {"commit": "deadbeef"}
    )
    monkeypatch.setattr(
        rlm, "build_manifest",
        lambda **k: {"s3_destination": rlm.s3_destination_for(k["args"])},
    )
    monkeypatch.setattr(rlm, "run_condition", lambda **k: None)
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: None)
    monkeypatch.setattr(
        rlm, "sync_dir_to_s3",
        lambda *a, **k: calls.append((a, k)) or True,
    )
    args = _args_for(tmp_path, conditions="heuristic_L0_k1", **arg_overrides)
    rc = rlm.run(args)
    return rc, calls


def test_run_noop_when_bucket_unset(tmp_path, monkeypatch):
    rc, calls = _offline_run(tmp_path, monkeypatch, s3_bucket=None)
    assert rc == 0  # run completes normally
    assert calls == []  # push skipped entirely: helper never invoked
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["s3_destination"] is None
    history = list((tmp_path / "manifests").glob("*.json"))
    assert len(history) == 1
    assert json.loads(history[0].read_text()) == manifest


def test_run_pushes_when_bucket_set(tmp_path, monkeypatch):
    rc, calls = _offline_run(
        tmp_path, monkeypatch,
        s3_bucket="my-bucket", s3_prefix="thaw-experiments",
        batch_id="phase1-level-matrix-v1",
    )
    assert rc == 0
    assert len(calls) == 1  # pushed once per runner invocation
    args_tuple, kwargs = calls[0]
    # sync_dir_to_s3(out_dir, bucket, prefix, phase, profile=, region=)
    assert args_tuple[1] == "my-bucket"
    assert args_tuple[2] == "thaw-experiments"
    assert args_tuple[3] == "phase1"  # derived from batch_id
    assert kwargs["profile"] == rlm.AWS_PROFILE
    assert kwargs["region"] == rlm.AWS_REGION
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["s3_destination"] == (
        f"s3://my-bucket/thaw-experiments/phase1/phase1-level-matrix-v1/"
        f"{tmp_path.name}/"
    )


def test_run_still_preserves_after_spend_cap(tmp_path, monkeypatch):
    # A run that trips the spend cap must still reach the preservation path.
    def raise_cap(**kwargs):
        raise rlm.SpendCapReached()

    calls = []
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(
        rlm, "require_clean_head", lambda **k: {"commit": "deadbeef"}
    )
    monkeypatch.setattr(
        rlm, "build_manifest", lambda **k: {"s3_destination": None}
    )
    monkeypatch.setattr(rlm, "run_condition", raise_cap)
    monkeypatch.setattr(rlm, "run_condition_seed", raise_cap)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: None)
    monkeypatch.setattr(
        rlm, "sync_dir_to_s3", lambda *a, **k: calls.append(a) or True
    )
    args = _args_for(
        tmp_path, conditions="heuristic_L0_k1", s3_bucket="my-bucket"
    )
    rc = rlm.run(args)
    assert rc == 0
    assert len(calls) == 1  # preserved despite the cap


def test_plan_only_skips_s3_push(tmp_path, monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(
        rlm, "sync_dir_to_s3", lambda *a, **k: calls.append(a) or True
    )
    args = _args_for(
        tmp_path, s3_bucket="my-bucket", plan_only=True,
        conditions="heuristic_L0_k1",
    )
    assert rlm.run(args) == 0
    assert calls == []  # no data produced -> no push


# --------------------------------------------------------------------------- #
# Optional integration smoke (guarded; skipped by default)
# --------------------------------------------------------------------------- #
@pytest.mark.skipif(
    os.environ.get("THAW_S5_INTEGRATION") != "1",
    reason="integration smoke requires a built sim and Mantle access",
)
def test_integration_smoke(tmp_path):  # pragma: no cover - opt-in only
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path),
        "--conditions", "heuristic_L0_k1",
        "--seeds", "0", "--include-smoke-seed",
        "--allow-unpushed",
    ])
    assert rlm.run(args) == 0
    rows = rlm.load_jsonl(tmp_path / "summary.jsonl")
    assert rows and rows[0]["condition_id"] == "heuristic_L0_k1"


# --------------------------------------------------------------------------- #
# Schema 6: outcome and behavior columns
# --------------------------------------------------------------------------- #
EPISODE_COLUMNS = {
    "deposits_total": 7, "deposits_by_2000": 1, "deposits_by_4000": 3,
    "deposits_by_8000": 6, "deposits_trace_total": 7, "decision_turns": 40,
    "dispatch_turns": 22, "clock_turns": 16, "decision_efficiency": 0.55,
    "latency_p50_ms": 1037.5, "latency_p95_ms": 3015.4,
}


def test_schema_6_columns_from_result_and_episode():
    result = {
        "outcome": "win", "survival_ticks": 3000, "mean_throughput": 0.01,
        "peak_throughput": 0.1, "throughput_stability": 1.95,
        "total_reward": 50.6, "steps": 753, "energy_efficiency": 0.05,
        "output_cap_retries": 2, "observation_sections_dropped": 1,
    }
    row = build_row(llm_cell(), result, episode=EPISODE_COLUMNS)
    assert row["schema_version"] == 8
    assert row["mean_throughput"] == 0.01
    assert row["peak_throughput"] == 0.1
    assert row["throughput_stability"] == 1.95
    assert row["total_reward"] == 50.6
    assert row["steps"] == 753
    assert row["energy_efficiency"] == 0.05
    assert row["output_cap_retries"] == 2
    assert row["observation_sections_dropped"] == 1
    for key, value in EPISODE_COLUMNS.items():
        assert row[key] == value, key


def test_schema_6_columns_default_to_none():
    row = build_row(llm_cell(), {"outcome": "win", "survival_ticks": 3000})
    for key in (
        "mean_throughput", "peak_throughput", "throughput_stability",
        "total_reward", "steps", "energy_efficiency", "output_cap_retries",
        "observation_sections_dropped", *EPISODE_COLUMNS,
    ):
        assert row[key] is None, key


def test_scripted_row_keeps_sim_fields_and_drops_llm_counters():
    # Scripted controllers report the sim EpisodeScore too, but have no LLM
    # loop counters and no trace-derived turn accounting.
    result = {
        "outcome": "loss", "survival_ticks": 1200, "mean_throughput": 0.02,
        "total_reward": 3.0, "steps": 40, "output_cap_retries": 9,
    }
    episode = {"deposits_total": 4, "deposits_by_2000": 4,
               "deposits_trace_total": None, "decision_turns": None}
    row = build_row(make_cell(), result, episode=episode)
    assert row["mean_throughput"] == 0.02
    assert row["total_reward"] == 3.0
    assert row["steps"] == 40
    assert row["output_cap_retries"] is None
    assert row["observation_sections_dropped"] is None
    assert row["deposits_total"] == 4
    assert row["deposits_by_2000"] == 4
    assert row["deposits_by_4000"] is None
    assert row["decision_turns"] is None
    assert row["cost_usd"] == 0.0


# --------------------------------------------------------------------------- #
# AWS preflight
# --------------------------------------------------------------------------- #
class _Session:
    def __init__(self, profile_name, credentials="creds", raise_exc=None):
        if raise_exc is not None:
            raise raise_exc
        self._credentials = credentials

    def get_credentials(self):
        return self._credentials


def test_preflight_aws_accepts_resolvable_profile():
    rlm.preflight_aws("ok", session_factory=lambda profile_name: _Session(profile_name))


def test_preflight_aws_rejects_unset_profile():
    with pytest.raises(rlm.PreflightError) as info:
        rlm.preflight_aws(None, session_factory=lambda profile_name: _Session(profile_name))
    assert "THAW_AWS_PROFILE" in str(info.value)


def test_preflight_aws_rejects_unknown_profile():
    def factory(profile_name):
        return _Session(profile_name, raise_exc=KeyError("ProfileNotFound"))

    with pytest.raises(rlm.PreflightError) as info:
        rlm.preflight_aws("ghost", session_factory=factory)
    assert "ghost" in str(info.value)


def test_preflight_aws_rejects_missing_credentials():
    with pytest.raises(rlm.PreflightError) as info:
        rlm.preflight_aws(
            "stale", session_factory=lambda profile_name: _Session(profile_name, credentials=None)
        )
    assert "sso login" in str(info.value)


def test_run_exits_2_when_preflight_fails(tmp_path, monkeypatch, capsys):
    launched = []
    monkeypatch.setattr(rlm, "AWS_PROFILE", None)
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: launched.append("sim"))
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    args = _args_for(tmp_path, conditions="terra_L1_paused", seeds="1")
    rc = rlm.run(args)
    assert rc == 2
    assert launched == []  # nothing resolved or launched
    assert "THAW_AWS_PROFILE" in capsys.readouterr().err


def test_run_skips_preflight_for_fake_provider_and_scripted(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(rlm, "AWS_PROFILE", None)
    monkeypatch.setattr(rlm, "preflight_aws", lambda *a, **k: calls.append(a))
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "build_manifest", lambda **k: {"s3_destination": None})
    monkeypatch.setattr(rlm, "run_condition", lambda **k: None)
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: None)
    monkeypatch.setattr(rlm, "sync_dir_to_s3", lambda *a, **k: True)
    args = _args_for(tmp_path, conditions="heuristic_L0_k1", seeds="1")
    assert rlm.run(args) == 0
    args = _args_for(
        tmp_path, conditions="terra_L1_paused", seeds="1", llm_provider="fake"
    )
    assert rlm.run(args) == 0
    assert calls == []


def test_run_calls_preflight_for_mantle_llm_cells(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(rlm, "AWS_PROFILE", "profile-x")
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile, **k: calls.append(profile))
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "build_manifest", lambda **k: {"s3_destination": None})
    monkeypatch.setattr(rlm, "run_condition", lambda **k: None)
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: None)
    monkeypatch.setattr(rlm, "sync_dir_to_s3", lambda *a, **k: True)
    args = _args_for(tmp_path, conditions="terra_L1_paused", seeds="1")
    assert rlm.run(args) == 0
    assert calls == ["profile-x"]


def test_build_command_passes_aws_profile_only_when_set(tmp_path, monkeypatch):
    paths = rlm.output_paths(tmp_path, llm_cell(), 2, 1)
    monkeypatch.setattr(rlm, "AWS_PROFILE", None)
    cmd = rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360)
    assert "--aws-profile" not in cmd
    assert "--aws-region" in cmd
    monkeypatch.setattr(rlm, "AWS_PROFILE", "profile-x")
    cmd = rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360)
    assert cmd[cmd.index("--aws-profile") + 1] == "profile-x"


def test_run_refuses_paid_cells_on_prereg_divergence(tmp_path, monkeypatch, capsys):
    import prereg as prereg_module
    args = _args_for(tmp_path, llm_provider="mantle", conditions="terra_L1_paused")
    args.seeds = "1"
    monkeypatch.setattr(
        rlm, "prereg_check",
        lambda a, seeds=(): [prereg_module.Divergence("instrument.cache_mode", "explicit", "off", "test")],
    )
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile: None)
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    assert rlm.run(args) == 2
    err = capsys.readouterr().err
    assert "prereg check failed" in err and "instrument.cache_mode" in err


def test_run_allows_prereg_divergence_when_flagged(tmp_path, monkeypatch):
    import prereg as prereg_module
    args = _args_for(tmp_path, llm_provider="mantle", conditions="terra_L1_paused")
    args.seeds = "1"
    args.allow_prereg_divergence = True
    monkeypatch.setattr(
        rlm, "prereg_check",
        lambda a, seeds=(): [prereg_module.Divergence("instrument.cache_mode", "explicit", "off", "test")],
    )
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile: None)
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["prereg_divergences"] == ["instrument.cache_mode: expected 'explicit', found 'off' (test)"]


def test_run_skips_prereg_check_for_fake_provider(tmp_path, monkeypatch):
    args = _args_for(tmp_path, llm_provider="fake", conditions="terra_L1_paused")
    args.seeds = "1"
    called = []
    monkeypatch.setattr(rlm, "prereg_check", lambda a, seeds=(): called.append(True) or [])
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    assert called == []


def test_preflight_report_flag_writes_report_and_sets_exit_code(tmp_path, monkeypatch):
    args = _args_for(tmp_path, llm_provider="fake", conditions="terra_L1_paused")
    args.seeds = "1"
    args.preflight_report = True
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    rc = rlm.run(args)
    report = json.loads((tmp_path / "preflight_report.json").read_text())
    assert (tmp_path / "preflight_report.md").is_file()
    assert report["prereg"] == "reset8_2hz_amendment1"
    # The plan named one episode and none ran: plan_complete FAILs, so the
    # verdict is FAIL (an unplanned empty run would be INCONCLUSIVE instead).
    assert report["overall"] == "FAIL"
    by_name = {p["name"]: p["status"] for p in report["predicates"]}
    assert by_name["plan_complete"] == "FAIL"
    assert rc == 1
    monkeypatch.setattr(rlm, "write_preflight_report", lambda out_dir, a: True)
    assert rlm.run(args) == 1


def test_injected_arm_is_opt_in(tmp_path):
    default = rlm.enumerate_cells(
        batch_id="b", family="6x",
        k_grid=rlm.DEFAULT_SCRIPTED_K_GRID, rt_rates=rlm.DEFAULT_LLM_RT_RATES,
    )
    assert not [c for c in default if c["cadence_arm"] == rlm.INJECTED_ARM]
    pool = tmp_path / "pool.json"
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x",
        k_grid=rlm.DEFAULT_SCRIPTED_K_GRID, rt_rates=rlm.DEFAULT_LLM_RT_RATES,
        injected_latency_file=pool,
    )
    llm = [c for c in cells if c["stratum"] == "llm"]
    assert len(llm) == 8 + 4
    injected = [c for c in llm if c["cadence_arm"] == rlm.INJECTED_ARM]
    assert {c["condition_id"] for c in injected} == {
        "terra_L0_injected", "terra_L1_injected",
        "luna_L0_injected", "luna_L1_injected",
    }
    for cell in injected:
        assert cell["cadence_nominal"] == {
            "mode": "injected_latency",
            "tick_rate": float(rlm.DEFAULT_LLM_RT_RATES[0]),
        }
        assert cell["tick_rate"] == float(rlm.DEFAULT_LLM_RT_RATES[0])
        assert not cell["cadence_arm"].startswith(("rt", "replay_"))


def test_llm_command_injected_arm(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    pool = tmp_path / "pool.json"
    cell = llm_cell(
        condition_id="terra_L1_injected", cadence_arm=rlm.INJECTED_ARM,
        cadence_nominal={"mode": "injected_latency", "tick_rate": 2.0},
        tick_rate=2.0,
    )
    cmd = rlm.build_command(cell, 7, paths, llm_wall_cap=360,
                            injected_latency_file=pool)
    assert cmd[cmd.index("--latency-replay-rate") + 1] == "2.0"
    assert cmd[cmd.index("--injected-latency-file") + 1] == str(pool)
    assert cmd[cmd.index("--injected-latency-seed") + 1] == "7"
    assert "--injected-delay" not in cmd
    assert cmd[cmd.index("--sync-tool-mode") + 1] == "nonblocking"
    with pytest.raises(ValueError):
        rlm.build_command(cell, 7, paths, llm_wall_cap=360)


def test_injected_row_carries_cadence_fields():
    cell = llm_cell(
        condition_id="terra_L1_injected", cadence_arm=rlm.INJECTED_ARM,
        cadence_nominal={"mode": "injected_latency", "tick_rate": 2.0},
        tick_rate=2.0,
    )
    row = build_row(
        cell,
        {
            "outcome": "loss", "survival_ticks": 1500,
            "clock_mode": "injected_latency",
            "latency_replay_rate": 2.0, "latency_replay_total_ticks": 1300,
            "gate": {
                "realized_mean_gap": 4.2, "realized_cv": 0.1,
                "realized_dispatch_count": 40,
                "gap_unit": "base_ticks", "mode": "injected_latency",
            },
        },
    )
    assert row["cadence_arm"] == "injected"
    assert row["cadence_mode"] == "injected_latency"
    assert row["gap_unit"] == "base_ticks"
    assert row["clock_mode"] == "injected_latency"
    assert row["cadence_nominal"]["mode"] == "injected_latency"


def _mantle_run_setup(tmp_path, monkeypatch):
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile: None)
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")


def test_run_refuses_paid_cells_when_cli_overrides_diverge(tmp_path, monkeypatch, capsys):
    """The constants can match the prereg while a flag changes the instrument;
    the launch check compares the resolved arguments too."""
    args = _args_for(tmp_path, llm_provider="mantle", conditions="terra_L1_paused")
    args.seeds = "1"
    args.llm_conversation_mode = "chained"
    args.llm_max_steps = 30
    _mantle_run_setup(tmp_path, monkeypatch)
    assert rlm.run(args) == 2
    err = capsys.readouterr().err
    assert "args.conversation_mode" in err and "args.llm_max_steps" in err


def test_run_records_allowed_arg_divergence_in_manifest(tmp_path, monkeypatch):
    args = _args_for(tmp_path, llm_provider="mantle", conditions="terra_L1_paused")
    args.seeds = "1"
    args.llm_conversation_mode = "chained"
    args.allow_prereg_divergence = True
    _mantle_run_setup(tmp_path, monkeypatch)
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["allow_prereg_divergence"] is True
    assert any(d.startswith("args.conversation_mode") for d in manifest["prereg_divergences"])


def test_run_refuses_seeds_outside_the_campaign(tmp_path, monkeypatch, capsys):
    args = _args_for(tmp_path, llm_provider="mantle", conditions="terra_L1_paused")
    args.seeds = "99"
    _mantle_run_setup(tmp_path, monkeypatch)
    assert rlm.run(args) == 2
    assert "args.llm_seeds" in capsys.readouterr().err


def test_llm_reset_interval_flag_threads_to_the_agent():
    cell = llm_cell()
    paths = {"trace": Path("/tmp/t.jsonl"), "metrics": Path("/tmp/m.bin")}
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=14400, reset_interval=4)
    assert cmd[cmd.index("--mantle-reset-interval") + 1] == "4"
    default = rlm.build_command(cell, 1, paths, llm_wall_cap=14400)
    assert default[default.index("--mantle-reset-interval") + 1] == str(rlm.MANTLE_RESET_INTERVAL)
    parser = rlm.build_arg_parser()
    assert parser.get_default("llm_reset_interval") == rlm.MANTLE_RESET_INTERVAL


def test_episode_cost_floor_prefers_the_prereg_estimate(tmp_path):
    args = _args_for(tmp_path)
    args.episode_cost_estimate_usd = 2.0
    assert rlm.episode_cost_floor(args, "terra_L1_replay_f1") == 118.0
    assert rlm.episode_cost_floor(args, "terra_L1_injected") == 118.0
    assert rlm.episode_cost_floor(args, "made_up_condition") == 2.0
    args.prereg = None
    assert rlm.episode_cost_floor(args, "terra_L1_replay_f1") == 2.0


def test_summary_row_carries_injected_provenance():
    cell = llm_cell(cadence_arm="injected", condition_id="terra_L1_injected",
                    cadence_nominal={"mode": "injected_latency", "tick_rate": 2.0})
    row = build_row(cell, {
        "outcome": "loss", "survival_ticks": 9000,
        "injected_latency_sha256": "abc", "injected_latency_n": 3292,
        "injected_latency_seed": 1,
    })
    assert row["injected_latency_sha256"] == "abc"
    assert row["injected_latency_n"] == 3292
    assert row["injected_latency_seed"] == 1
    plain = build_row(llm_cell(), {"outcome": "loss", "survival_ticks": 9000})
    assert plain["injected_latency_sha256"] is None


def test_run_writes_run_status(tmp_path, monkeypatch):
    args = _args_for(tmp_path, llm_provider="fake", conditions="terra_L1_paused")
    args.seeds = "1"
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    status = json.loads((tmp_path / "run_status.json").read_text())
    assert status["cap_hit"] is False and status["completed"] is True
    assert status["cumulative_spend_usd"] == 0.0


def test_projection_floor_uses_prereg_per_condition_estimates(tmp_path):
    cell = llm_cell(condition_id="terra_L1_replay_f1", cadence_arm="replay_f1")
    plan = [(cell, 1), (cell, 2)]
    projection = rlm.projected_remaining_usd([], plan, lambda cid: 23.60, 2, None)
    assert projection.est_floor == pytest.approx(47.20)
    projection = rlm.projected_remaining_usd([], plan, 2.0, 2, None)
    assert projection.est_floor == pytest.approx(4.0)


def test_llm_reasoning_effort_flag_threads_to_agent_and_manifest(tmp_path):
    cell = llm_cell()
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=100, reasoning_effort="medium")
    assert cmd[cmd.index("--reasoning-effort") + 1] == "medium"
    default = rlm.build_command(cell, 1, paths, llm_wall_cap=100)
    assert default[default.index("--reasoning-effort") + 1] == "low"
    parser = rlm.build_arg_parser()
    args = parser.parse_args(["--out-dir", str(tmp_path), "--llm-reasoning-effort", "high"])
    assert args.llm_reasoning_effort == "high"


def test_compaction_flags_thread_to_agent_manifest_and_row(tmp_path):
    cell = llm_cell()
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=100)
    assert cmd[cmd.index("--mantle-compaction-mode") + 1] == "tokens"
    assert cmd[cmd.index("--mantle-context-budget") + 1] == "120000"
    turns = rlm.build_command(cell, 1, paths, llm_wall_cap=100, compaction_mode="turns",
                              context_budget_tokens=64000)
    assert turns[turns.index("--mantle-compaction-mode") + 1] == "turns"
    assert turns[turns.index("--mantle-context-budget") + 1] == "64000"
    parser = rlm.build_arg_parser()
    args = parser.parse_args(["--out-dir", str(tmp_path), "--llm-compaction-mode", "turns",
                              "--llm-context-budget", "32000"])
    assert args.llm_compaction_mode == "turns" and args.llm_context_budget == 32000
    assert parser.get_default("llm_compaction_mode") == "tokens"
    assert parser.get_default("llm_context_budget") == 120000
    result = {"outcome": "loss", "survival_ticks": 900, "compaction_mode": "tokens",
              "context_budget_tokens": 120000, "compaction_count": 3,
              "compaction_tokens_prompt": 300000, "compaction_tokens_completion": 1200,
              "mantle_reset_interval": None}
    row = build_row(cell, result, episode={"compactions": 3})
    assert row["schema_version"] == 8
    assert row["compaction_mode"] == "tokens" and row["context_budget_tokens"] == 120000
    assert row["compaction_count"] == 3 and row["compaction_tokens_prompt"] == 300000
    assert row["compaction_tokens_completion"] == 1200 and row["compactions"] == 3
    assert row["mantle_reset_interval"] is None


def test_manifest_records_compaction_settings(tmp_path):
    (tmp_path / "sim").write_bytes(b"#!/bin/sh\n")
    parser = rlm.build_arg_parser()
    args = parser.parse_args(["--out-dir", str(tmp_path)])
    manifest = rlm.build_manifest(
        args=args, cells=[], scripted_seed_list=[], llm_seed_list=[],
        git={"commit": "x"}, simulator=tmp_path / "sim", created="2026-09-03T00:00:00Z",
    )
    inst = manifest["llm_instrument"]
    assert inst["compaction_mode"] == "tokens" and inst["context_budget_tokens"] == 120000
    assert inst["mantle_reset_interval"] is None
    args2 = parser.parse_args(["--out-dir", str(tmp_path), "--llm-compaction-mode", "turns"])
    inst2 = rlm.build_manifest(
        args=args2, cells=[], scripted_seed_list=[], llm_seed_list=[],
        git={"commit": "x"}, simulator=tmp_path / "sim", created="2026-09-03T00:00:00Z",
    )["llm_instrument"]
    assert inst2["mantle_reset_interval"] == rlm.MANTLE_RESET_INTERVAL


# --------------------------------------------------------------------------- #
# Phase A local provider (LM Studio over the stateless Responses instrument)
# --------------------------------------------------------------------------- #
def _local_args(tmp_path, **overrides):
    args = _args_for(tmp_path, conditions="terra_L1_paused,luna_L1_replay_f1", seeds="1",
                     llm_provider="local")
    args.llm_local_model = "qwen/qwen3-30b"
    args.llm_local_model_luna = None
    args.llm_base_url = "http://strix.local:1234/v1"
    args.llm_send_prompt_cache_key = False
    args.pricing = None
    for key, value in overrides.items():
        setattr(args, key, value)
    return args


def test_local_command_targets_the_openai_compatible_endpoint(tmp_path, monkeypatch):
    monkeypatch.setattr(rlm, "AWS_PROFILE", "profile-x")
    paths = rlm.output_paths(tmp_path, llm_cell(), 2, 1)
    cmd = rlm.build_command(
        llm_cell(), 2, paths, llm_wall_cap=360, llm_provider="local",
        cache_mode="explicit", local_base_url="http://strix.local:1234/v1",
        local_model="qwen/qwen3-30b",
    )
    assert cmd[cmd.index("--provider") + 1] == "mantle"
    assert cmd[cmd.index("--mantle-endpoint") + 1] == "openai-compatible"
    assert cmd[cmd.index("--mantle-base-url") + 1] == "http://strix.local:1234/v1"
    assert cmd[cmd.index("--model") + 1] == "qwen/qwen3-30b"
    assert cmd[cmd.index("--mantle-cache-mode") + 1] == "implicit"
    assert "--aws-profile" not in cmd
    assert "--mantle-send-prompt-cache-key" not in cmd
    assert "--fake-latency-ms" not in cmd
    luna = dict(llm_cell(), controller="luna", condition_id="luna_L1_paused")
    cmd = rlm.build_command(
        luna, 2, paths, llm_wall_cap=360, llm_provider="local",
        local_model="qwen/qwen3-30b", local_model_luna="qwen/qwen3-8b",
        send_prompt_cache_key=True,
    )
    assert cmd[cmd.index("--model") + 1] == "qwen/qwen3-8b"
    assert "--mantle-send-prompt-cache-key" in cmd
    with pytest.raises(ValueError):
        rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360, llm_provider="local")


def test_jev_command_records_explicit_route_retarget_ablation(tmp_path):
    paths = rlm.output_paths(tmp_path, llm_cell(), 2, 1)
    default = rlm.build_command(
        llm_cell(), 2, paths, llm_wall_cap=360, llm_provider="jev")
    ablation = rlm.build_command(
        llm_cell(), 2, paths, llm_wall_cap=360, llm_provider="jev",
        jev_route_retarget_mode="legacy-running", jev_policy="uniform",
    )
    assert default[default.index("--provider") + 1] == "jev"
    assert default[default.index("--jev-route-retarget-mode") + 1] == "never"
    assert default[default.index("--jev-policy") + 1] == "api"
    assert ablation[ablation.index("--jev-route-retarget-mode") + 1] == "legacy-running"
    assert ablation[ablation.index("--jev-policy") + 1] == "uniform"


def test_local_pricing_basis_and_zero_floor(tmp_path):
    args = _local_args(tmp_path)
    assert rlm.resolve_pricing(args).basis == "local"
    assert rlm.episode_cost_floor(args, "terra_L1_replay_f1") == 0.0
    args.pricing = "bedrock_list"
    assert rlm.resolve_pricing(args).basis == "bedrock_list"
    paid = _args_for(tmp_path, conditions="terra_L1_paused", seeds="1")
    paid.pricing = None
    assert rlm.resolve_pricing(paid).basis == "bedrock_list"


def test_local_provider_defaults_drop_cap_and_explicit_cache(tmp_path):
    args = _local_args(tmp_path, max_spend_usd=50.0, llm_cache_mode="explicit")
    notes = rlm.apply_local_provider_defaults(args)
    assert args.max_spend_usd is None
    assert args.llm_cache_mode == "implicit"
    assert args.pricing == "local"
    assert args.llm_wall_cap_seconds == rlm.LOCAL_LLM_WALL_CAP_SECONDS == 43200
    assert len(notes) == 4
    assert any(rlm.LOCAL_EFFORT_SEMANTICS in note for note in notes)
    paid = _args_for(tmp_path, conditions="terra_L1_paused", seeds="1")
    assert rlm.apply_local_provider_defaults(paid) == []
    bad = _local_args(tmp_path, llm_local_model=None)
    with pytest.raises(ValueError):
        rlm.apply_local_provider_defaults(bad)


def test_local_run_skips_aws_records_prereg_and_names_models(tmp_path, monkeypatch):
    import prereg as prereg_module
    args = _local_args(tmp_path, max_spend_usd=25.0)
    aws_calls = []
    monkeypatch.setattr(rlm, "AWS_PROFILE", "profile-x")
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile, **k: aws_calls.append(profile))
    monkeypatch.setattr(
        rlm, "prereg_check",
        lambda a, seeds=(): [prereg_module.Divergence("args.pricing_basis", "bedrock_list", "local", "test")],
    )
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    seen = []
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: seen.append(k))
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    assert aws_calls == []
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["prereg_divergences"] == [
        "args.pricing_basis: expected 'bedrock_list', found 'local' (test)"
    ]
    instrument = manifest["llm_instrument"]
    assert instrument["provider"] == "local"
    assert instrument["endpoint"] == "openai-compatible"
    assert instrument["base_url_host"] == "http://strix.local:1234"
    assert instrument["local_models"] == {"terra": "qwen/qwen3-30b", "luna": "qwen/qwen3-30b"}
    assert instrument["latency_semantics"] == rlm.LOCAL_LATENCY_SEMANTICS
    assert instrument["effort_semantics"] == rlm.LOCAL_EFFORT_SEMANTICS == "lm_studio_on_off"
    assert instrument["cache_mode"] == "implicit"
    assert manifest["spend_cap_usd"] is None
    assert manifest["prices"]["basis"] == "local"
    assert manifest["prices"]["per_model"]["qwen/qwen3-30b"]["input_per_mtok"] == 0.0
    assert set(manifest["conditions"]) == {"terra_L1_paused", "luna_L1_replay_f1"}
    # The cells handed to the run carry the served model id.
    assert {k["cell"]["model"] for k in seen} == {"qwen/qwen3-30b"}


def test_local_row_costs_zero_and_keeps_the_schema(tmp_path):
    args = _local_args(tmp_path)
    pricing = rlm.resolve_pricing(args)
    cell = dict(llm_cell(), model="qwen/qwen3-30b")
    row = rlm.build_summary_row(
        cell=cell, seed=1, attempt=1, result={"outcome": "loss", "steps": 3},
        parse_error=None, returncode=0, timed_out=False, interrupted=False,
        wall_seconds=1.0, tokens_prompt=500_000, tokens_completion=20_000,
        served_model="qwen3-30b", tokens_cached=0, tokens_cache_write=0,
        pricing=pricing,
    )
    assert row["cost_usd"] == 0.0
    assert row["pricing_basis"] == "local"
    assert row["served_model"] == "qwen3-30b"
    assert row["cost_usd_legacy_flat"] > 0.0
    paid_row = rlm.build_summary_row(
        cell=llm_cell(), seed=1, attempt=1, result={"outcome": "loss", "steps": 3},
        parse_error=None, returncode=0, timed_out=False, interrupted=False,
        wall_seconds=1.0, tokens_prompt=500_000, tokens_completion=20_000,
        served_model="openai.gpt-5.6-terra", tokens_cached=0, tokens_cache_write=0,
    )
    assert set(row) == set(paid_row)


def test_main_requires_a_local_model_and_accepts_replay_none(tmp_path, monkeypatch):
    parser = rlm.build_arg_parser()
    monkeypatch.setattr("sys.argv", ["x", "--out-dir", str(tmp_path), "--llm-provider", "local"])
    with pytest.raises(SystemExit):
        rlm.main()
    args = parser.parse_args(["--out-dir", str(tmp_path), "--llm-provider", "local",
                              "--llm-local-model", "qwen/qwen3-30b",
                              "--llm-reasoning-replay", "none"])
    assert args.llm_reasoning_replay == "none"
    assert args.pricing is None


def test_request_timeout_defaults_and_override(tmp_path):
    parser = rlm.build_arg_parser()
    paid = parser.parse_args(["--out-dir", str(tmp_path)])
    assert rlm.resolve_request_timeout(paid) == rlm.REQUEST_TIMEOUT == 180
    local = parser.parse_args(["--out-dir", str(tmp_path), "--llm-provider", "local",
                               "--llm-local-model", "qwen3-30b"])
    assert rlm.resolve_request_timeout(local) == rlm.LOCAL_REQUEST_TIMEOUT == 600
    explicit = parser.parse_args(["--out-dir", str(tmp_path), "--llm-provider", "local",
                                  "--llm-local-model", "qwen3-30b", "--llm-request-timeout", "900"])
    assert rlm.resolve_request_timeout(explicit) == 900
    cell = llm_cell()
    paths = rlm.output_paths(tmp_path, cell, 1, 1)
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=100, llm_provider="local",
                            local_model="qwen3-30b", request_timeout=900)
    assert cmd[cmd.index("--request-timeout") + 1] == "900"
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=100)
    assert cmd[cmd.index("--request-timeout") + 1] == "180"


def test_bedrock_pricing_with_the_local_provider_is_a_parser_error(tmp_path, monkeypatch):
    monkeypatch.setattr("sys.argv", ["x", "--out-dir", str(tmp_path), "--llm-provider", "local",
                                     "--llm-local-model", "qwen3-30b", "--pricing", "bedrock_list"])
    with pytest.raises(SystemExit) as info:
        rlm.main()
    assert info.value.code == 2


# --------------------------------------------------------------------------- #
# Economy-gradient family and the unpriced-condition cost guard
# --------------------------------------------------------------------------- #
ECON_LEVELS = (
    ("E120", "econ_m120_1x"),
    ("E128", "econ_m128_1x"),
    ("E133", "econ_m133_1x"),
    ("E140", "econ_m140_1x"),
    ("E120B50", "econ_m120_b50_1x"),
    ("E133B50", "econ_m133_b50_1x"),
    ("E180S150", "econ_m180_s150_1x"),
    ("E200S200", "econ_m200_s200_1x"),
    ("E160S130B50", "econ_m160_s130_b50_1x"),
)
ECON_LEVEL_COUNT = 1 + len(ECON_LEVELS)


def _stub_missing_config_meta(monkeypatch):
    """Enumeration needs only max_ticks from the episode TOML. The econ
    configs are generated alongside their schedules, so when a stem is not
    on disk read the 1x L0 reference's metadata in its place."""
    real = rlm.read_config_meta

    def read_or_reference(name):
        if rlm.config_path(name).is_file():
            return real(name)
        return real("level0_1x")

    monkeypatch.setattr(rlm, "read_config_meta", read_or_reference)


def test_econ_family_is_registered_with_the_l0_reference_first():
    assert "econ" in rlm.ALL_FAMILIES
    assert rlm.family_levels("econ") == [("L0", "level0_1x"), *ECON_LEVELS]
    assert all("_" not in label for label, _ in ECON_LEVELS)


def test_econ_family_enumerates_every_level(monkeypatch):
    _stub_missing_config_meta(monkeypatch)
    cells = rlm.enumerate_cells(
        batch_id="b", family="econ", k_grid=(1, 24), rt_rates=(2.0, 4.0, 8.0),
    )
    expected = set()
    for level, _ in (("L0", "level0_1x"), *ECON_LEVELS):
        expected |= {f"heuristic_{level}_k1", f"heuristic_{level}_k24", f"dp_replay_{level}_k1"}
        for controller in ("terra", "luna"):
            expected |= {
                f"{controller}_{level}_paused",
                f"{controller}_{level}_replay_f1",
                f"{controller}_{level}_replay_f2",
                f"{controller}_{level}_replay_f3",
            }
    assert {c["condition_id"] for c in cells} == expected
    assert len(cells) == ECON_LEVEL_COUNT * 11
    by_level = {}
    for cell in cells:
        by_level.setdefault(cell["level"], set()).add(cell["config"])
        assert cell["family"] == "econ"
        assert cell["max_ticks"] == 18000
    assert by_level == {"L0": {"level0_1x"}, **{label: {stem} for label, stem in ECON_LEVELS}}
    f3 = next(c for c in cells if c["condition_id"] == "terra_E133B50_replay_f3")
    assert f3["level"] == "E133B50" and f3["tick_rate"] == 8.0
    assert f3["cadence_nominal"] == {"mode": "latency_replay", "tick_rate": 8.0}


def test_econ_labels_survive_selection_ledger_keys_and_commands(monkeypatch):
    _stub_missing_config_meta(monkeypatch)
    cells = rlm.enumerate_cells(
        batch_id="b", family="econ", k_grid=(1, 24), rt_rates=(2.0, 4.0, 8.0),
    )
    chosen = rlm.select_cells(
        cells, "terra_E133_replay_f3,heuristic_E133_k24,terra_E133_paused",
    )
    assert [c["condition_id"] for c in chosen] == [
        "heuristic_E133_k24", "terra_E133_paused", "terra_E133_replay_f3",
    ]
    f3 = next(c for c in cells if c["condition_id"] == "terra_E133B50_replay_f3")
    key = rlm.spend_ledger_key(f3, 7, 2)
    assert key == "b:terra_E133B50_replay_f3:seed=7:attempt=2"
    assert rlm.ledger_key_condition(key) == "terra_E133B50_replay_f3"
    assert rlm.run_id_for(f3, 7) == "b/terra_E133B50_replay_f3/seed-7"
    paths = {"trace": Path("t"), "log": Path("l"), "metrics": Path("m")}
    dp = next(c for c in cells if c["condition_id"] == "dp_replay_E120B50_k1")
    command = rlm.build_command(dp, 1, paths, llm_wall_cap=360)
    assert command[command.index("--config") + 1] == "econ_m120_b50_1x"
    assert command[command.index("--schedule") + 1].endswith(
        "schedule_econ_m120_b50_1x_exhaustive.json"
    )
    assert command[command.index("--overrun-tolerance-ticks") + 1] == "0"
    heuristic = next(c for c in cells if c["condition_id"] == "heuristic_E140_k24")
    command = rlm.build_command(heuristic, 1, paths, llm_wall_cap=360)
    assert command[command.index("--config") + 1] == "econ_m140_1x"
    assert command[command.index("--action-interval-ticks") + 1] == "24"


def test_econ_stems_resolve_exhaustive_schedules_and_zero_tolerance():
    for _, stem in ECON_LEVELS:
        path = rlm.schedule_path(stem)
        assert path.name == f"schedule_{stem}_exhaustive.json"
        assert path.parent == (rlm.ROOT / "episodes" / "schedules").resolve()
        assert rlm.overrun_tolerance_ticks(stem) == rlm.PRIMARY_OVERRUN_TOLERANCE_TICKS == 0


def test_plan_only_lists_econ_scripted_cells(tmp_path, monkeypatch, capsys):
    _stub_missing_config_meta(monkeypatch)
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path), "--batch-id", "econ-plan",
        "--family", "econ", "--plan-only",
        "--scripted-k-grid", "1,4,8,12,16,20,24,28,32,40,48,64",
        "--seeds", "1-2",
    ])
    assert rlm.run(args) == 0
    out = capsys.readouterr().out
    # 10 levels x (12 heuristic + 1 dp roofline) scripted; 10 x 2 models x
    # (paused + one replay rate) llm.
    scripted = ECON_LEVEL_COUNT * 13
    llm = ECON_LEVEL_COUNT * 4
    assert f"cells: {scripted + llm} ({scripted} scripted, {llm} llm)" in out
    for level, stem in ECON_LEVELS:
        assert f"heuristic_{level}_k64" in out
        assert f"dp_replay_{level}_k1" in out
        assert f"config={stem}" in out
    assert "scripted seeds (2): [1, 2]" in out
    assert not (tmp_path / "summary.jsonl").exists()


def test_episode_cost_estimate_flag_defaults_to_the_constant_when_absent(tmp_path):
    parser = rlm.build_arg_parser()
    absent = parser.parse_args(["--out-dir", str(tmp_path)])
    assert absent.episode_cost_estimate_usd is None
    assert rlm.episode_cost_estimate_arg(absent) == rlm.DEFAULT_EPISODE_COST_ESTIMATE_USD == 2.0
    assert rlm.episode_cost_floor(absent, "terra_E133_replay_f1") == 2.0
    assert rlm.episode_cost_floor(absent, "terra_L1_replay_f1") == 118.0
    explicit = parser.parse_args(
        ["--out-dir", str(tmp_path), "--episode-cost-estimate-usd", "7.5"]
    )
    assert explicit.episode_cost_estimate_usd == 7.5
    assert rlm.episode_cost_floor(explicit, "terra_E133_replay_f1") == 7.5
    assert rlm.episode_cost_floor(explicit, "terra_L1_replay_f1") == 118.0
    # The local basis floors every condition at zero whatever the flag says.
    local = parser.parse_args(
        ["--out-dir", str(tmp_path), "--llm-provider", "local",
         "--llm-local-model", "qwen3-30b", "--episode-cost-estimate-usd", "7.5"]
    )
    assert rlm.episode_cost_floor(local, "terra_E133_replay_f1") == 0.0


def test_unpriced_paid_conditions_names_only_unregistered_llm_cells(tmp_path, monkeypatch):
    _stub_missing_config_meta(monkeypatch)
    cells = rlm.enumerate_cells(
        batch_id="b", family="econ", k_grid=(1,), rt_rates=(2.0,),
    )
    paid = _args_for(tmp_path, llm_provider="mantle")
    unpriced = rlm.unpriced_paid_conditions(paid, cells, [1])
    assert unpriced == sorted(
        f"{controller}_{level}_{arm}"
        for controller in ("terra", "luna")
        for level, _ in ECON_LEVELS
        for arm in ("paused", "replay_f1")
    )
    assert not any(cid.startswith(("heuristic", "dp_replay")) for cid in unpriced)
    assert not any("_L0_" in cid for cid in unpriced)
    # No LLM episode planned, a non-paid provider, or an explicit figure: no guard.
    assert rlm.unpriced_paid_conditions(paid, cells, []) == []
    assert rlm.unpriced_paid_conditions(_args_for(tmp_path, llm_provider="fake"), cells, [1]) == []
    assert rlm.unpriced_paid_conditions(
        _args_for(tmp_path, llm_provider="local", llm_local_model="qwen"), cells, [1],
    ) == []
    assert rlm.unpriced_paid_conditions(
        _args_for(tmp_path, llm_provider="mantle", episode_cost_estimate_usd=60.0), cells, [1],
    ) == []
    # Every registered 1x condition is priced, so the base family is untouched.
    base = rlm.enumerate_cells(batch_id="b", family="1x", k_grid=(1,), rt_rates=(2.0,))
    assert rlm.unpriced_paid_conditions(paid, base, [1]) == []


def _guarded_run_args(tmp_path, monkeypatch, **overrides):
    _stub_missing_config_meta(monkeypatch)
    settings = dict(
        family="econ", llm_provider="mantle",
        conditions="terra_E133_paused,terra_E133_replay_f1", seeds="1",
    )
    settings.update(overrides)
    args = _args_for(tmp_path, **settings)
    monkeypatch.setattr(rlm, "prereg_check", lambda a, seeds=(): [])
    monkeypatch.setattr(rlm, "AWS_PROFILE", "profile-x")
    return args


def test_run_refuses_paid_launch_with_unpriced_conditions(tmp_path, monkeypatch, capsys):
    args = _guarded_run_args(tmp_path, monkeypatch)
    launched = []
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile, **k: launched.append("aws"))
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: launched.append("sim"))
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    assert rlm.run(args) == 2
    err = capsys.readouterr().err
    assert "cost floor check failed" in err
    assert "terra_E133_paused, terra_E133_replay_f1" in err
    assert "--episode-cost-estimate-usd" in err
    assert launched == []
    assert not (tmp_path / "manifest.json").exists()


def test_run_permits_unpriced_conditions_with_an_explicit_estimate(tmp_path, monkeypatch):
    args = _guarded_run_args(tmp_path, monkeypatch, episode_cost_estimate_usd=60.0)
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile, **k: None)
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["episode_cost_estimate_usd"] == 60.0
    assert rlm.episode_cost_floor(args, "terra_E133_replay_f1") == 60.0


def test_run_permits_priced_paid_conditions_without_the_flag(tmp_path, monkeypatch):
    args = _args_for(tmp_path, llm_provider="mantle", conditions="terra_L1_paused", seeds="1")
    assert args.episode_cost_estimate_usd is None
    monkeypatch.setattr(rlm, "prereg_check", lambda a, seeds=(): [])
    monkeypatch.setattr(rlm, "AWS_PROFILE", "profile-x")
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile, **k: None)
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["episode_cost_estimate_usd"] == 2.0


def test_fake_provider_skips_the_cost_guard(tmp_path, monkeypatch):
    args = _guarded_run_args(tmp_path, monkeypatch, llm_provider="fake")
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    assert (tmp_path / "manifest.json").exists()
def _manifest_for(args, cells, tmp_path):
    if not (tmp_path / "sim").exists():
        (tmp_path / "sim").write_bytes(b"not a real binary")
    return rlm.build_manifest(
        args=args, cells=cells, scripted_seed_list=[], llm_seed_list=[1],
        git={"commit": "x"}, simulator=tmp_path / "sim", created="2026-09-04T00:00:00Z",
    )


def test_output_caps_are_plumbed_to_command_manifest_and_row(tmp_path):
    parser = rlm.build_arg_parser()
    args = parser.parse_args(["--out-dir", str(tmp_path), "--llm-provider", "local",
                              "--llm-local-model", "qwen3.8-27b",
                              "--llm-max-output-tokens", "4096",
                              "--llm-summary-max-output-tokens", "2000"])
    assert rlm.resolve_max_output_tokens(args) == 4096
    assert rlm.resolve_summary_max_output_tokens(args) == 2000
    default = parser.parse_args(["--out-dir", str(tmp_path)])
    assert rlm.resolve_max_output_tokens(default) == rlm.MAX_OUTPUT_TOKENS == 1024
    assert rlm.resolve_summary_max_output_tokens(default) == rlm.SUMMARY_MAX_OUTPUT_TOKENS == 800
    paths = rlm.output_paths(tmp_path, llm_cell(), 1, 1)
    cmd = rlm.build_command(llm_cell(), 1, paths, llm_wall_cap=100, llm_provider="local",
                            local_model="qwen3.8-27b", max_output_tokens=4096,
                            summary_max_output_tokens=2000)
    assert cmd[cmd.index("--max-output-tokens") + 1] == "4096"
    assert cmd[cmd.index("--mantle-summary-max-output-tokens") + 1] == "2000"
    paid = rlm.build_command(llm_cell(), 1, paths, llm_wall_cap=100)
    assert paid[paid.index("--max-output-tokens") + 1] == "1024"
    assert paid[paid.index("--mantle-summary-max-output-tokens") + 1] == "800"
    inst = _manifest_for(args, [], tmp_path)["llm_instrument"]
    assert inst["max_output_tokens"] == 4096
    assert inst["summary_max_output_tokens"] == 2000
    row = rlm.build_summary_row(
        cell=dict(llm_cell(), model="qwen3.8-27b"), seed=1, attempt=1,
        result={"outcome": "loss", "steps": 3, "max_output_tokens": 4096,
                "summary_max_output_tokens": 2000},
        parse_error=None, returncode=0, timed_out=False, interrupted=False,
        wall_seconds=1.0, tokens_prompt=10, tokens_completion=5,
        served_model="qwen3.8-27b", pricing=rlm.resolve_pricing(args),
    )
    assert row["max_output_tokens"] == 4096 and row["summary_max_output_tokens"] == 2000
    assert set(row) == EXPECTED_FIELDS
    scripted = build_row(make_cell(), {"outcome": "win", "survival_ticks": 3000})
    assert scripted["summary_max_output_tokens"] is None
    for argv in (["--llm-max-output-tokens", "0"], ["--llm-summary-max-output-tokens", "-5"]):
        with pytest.raises(SystemExit):
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr("sys.argv", ["x", "--out-dir", str(tmp_path), *argv])
                rlm.main()


def test_non_default_output_caps_surface_as_prereg_divergences(tmp_path):
    parser = rlm.build_arg_parser()
    args = parser.parse_args(["--out-dir", str(tmp_path), "--llm-provider", "local",
                              "--llm-local-model", "qwen3.8-27b",
                              "--llm-max-output-tokens", "4096",
                              "--llm-summary-max-output-tokens", "2000"])
    divs = {d.field: d for d in rlm.prereg_check(args, [1])}
    assert divs["args.max_output_tokens"].expected == 1024
    assert divs["args.max_output_tokens"].actual == 4096
    assert divs["args.summary_max_output_tokens"].expected == 800
    assert divs["args.summary_max_output_tokens"].actual == 2000
    clean = parser.parse_args(["--out-dir", str(tmp_path)])
    fields = [d.field for d in rlm.prereg_check(clean, [1])]
    assert "args.max_output_tokens" not in fields
    assert "args.summary_max_output_tokens" not in fields


def test_local_wall_cap_defaults_to_twelve_hours_unless_passed(tmp_path):
    parser = rlm.build_arg_parser()
    base = ["--out-dir", str(tmp_path), "--llm-provider", "local", "--llm-local-model", "qwen3.8-27b"]
    local = parser.parse_args(base)
    notes = rlm.apply_local_provider_defaults(local)
    assert local.llm_wall_cap_seconds == rlm.LOCAL_LLM_WALL_CAP_SECONDS == 43200
    assert any("43200" in n for n in notes)
    same = parser.parse_args([*base, "--llm-wall-cap-seconds", "14400"])
    rlm.apply_local_provider_defaults(same)
    assert same.llm_wall_cap_seconds == 14400
    other = parser.parse_args([*base, "--llm-wall-cap-seconds", "3600"])
    rlm.apply_local_provider_defaults(other)
    assert other.llm_wall_cap_seconds == 3600
    paid = parser.parse_args(["--out-dir", str(tmp_path)])
    rlm.apply_local_provider_defaults(paid)
    assert paid.llm_wall_cap_seconds == rlm.DEFAULT_LLM_WALL_CAP_SECONDS == 14400
    manifest = _manifest_for(local, [], tmp_path)
    assert manifest["llm_wall_cap_seconds"] == 43200
    assert manifest["llm_instrument"]["wall_cap_seconds"] == 43200
    assert "args.wall_cap_seconds" in [d.field for d in rlm.prereg_check(local, [1])]
    assert "args.wall_cap_seconds" not in [d.field for d in rlm.prereg_check(paid, [1])]


def test_local_labels_parse_and_validate(tmp_path, monkeypatch):
    assert rlm.parse_local_labels(None) == {}
    assert rlm.parse_local_labels("terra=qwen38") == {"terra": "qwen38"}
    assert rlm.parse_local_labels(" terra=qwen38, luna=qwen36 ") == {"terra": "qwen38", "luna": "qwen36"}
    assert rlm.parse_local_labels({"luna": "qwen3.6-a3b"}) == {"luna": "qwen3.6-a3b"}
    for bad in ("terra", "gpt=qwen", "terra=qwen_38", "terra=heuristic", "terra=dp_replay",
                "terra=x,luna=x", "terra=luna", "terra=a,terra=b", "terra="):
        with pytest.raises(ValueError):
            rlm.parse_local_labels(bad)
    for argv in (
        ["--llm-local-labels", "terra=qwen38"],
        ["--llm-provider", "local", "--llm-local-model", "m", "--llm-local-labels", "terra=qwen_38"],
    ):
        monkeypatch.setattr("sys.argv", ["x", "--out-dir", str(tmp_path), *argv])
        with pytest.raises(SystemExit) as info:
            rlm.main()
        assert info.value.code == 2


def test_local_labels_rename_controllers_but_keep_roles(tmp_path):
    import prereg as prereg_module
    args = _local_args(tmp_path, llm_local_labels="terra=qwen38,luna=qwen36",
                       llm_local_model_luna="qwen/qwen3-8b")
    cells = rlm.enumerate_cells(
        batch_id=args.batch_id, family=args.family, k_grid=args.scripted_k_grid,
        rt_rates=args.llm_rt_rates, dp_k_grid=None, gate_scope="global",
    )
    rlm.apply_local_labels(cells, args)
    llm = [c for c in cells if c["stratum"] == "llm"]
    assert {c["controller"] for c in llm} == {"qwen38", "qwen36"}
    assert {c["role"] for c in llm} == {"terra", "luna"}
    by_id = {c["condition_id"]: c for c in cells}
    assert by_id["qwen38_L1_paused"]["role_condition_id"] == "terra_L1_paused"
    assert by_id["qwen36_L1_replay_f1"]["role"] == "luna"
    assert "heuristic_L1_k1" in by_id and "terra_L1_paused" not in by_id
    # --conditions accepts the role form and the label form.
    spec = rlm.translate_condition_filter("terra_L1_paused,qwen36_L1_replay_f1", cells)
    selected = rlm.select_cells(cells, spec)
    assert [c["condition_id"] for c in selected] == ["qwen38_L1_paused", "qwen36_L1_replay_f1"]
    rlm.apply_local_models(selected, args)
    assert [c["model"] for c in selected] == ["qwen/qwen3-30b", "qwen/qwen3-8b"]
    paths = rlm.output_paths(tmp_path, selected[1], 1, 1)
    cmd = rlm.build_command(selected[1], 1, paths, llm_wall_cap=100, llm_provider="local",
                            local_model="qwen/qwen3-30b", local_model_luna="qwen/qwen3-8b")
    assert cmd[cmd.index("--model") + 1] == "qwen/qwen3-8b"
    assert cmd[cmd.index("--condition-id") + 1] == "qwen36_L1_replay_f1"
    assert cmd[cmd.index("--run-id") + 1].endswith("/qwen36_L1_replay_f1/seed-1")
    row = rlm.build_summary_row(
        cell=selected[0], seed=1, attempt=1, result={"outcome": "loss", "steps": 3},
        parse_error=None, returncode=0, timed_out=False, interrupted=False,
        wall_seconds=1.0, tokens_prompt=10, tokens_completion=5,
        served_model="qwen3-30b", pricing=rlm.resolve_pricing(args),
    )
    assert row["controller"] == "qwen38" and row["condition_id"] == "qwen38_L1_paused"
    assert row["cost_usd"] == 0.0 and set(row) == EXPECTED_FIELDS
    manifest = _manifest_for(args, selected, tmp_path)
    assert manifest["controllers"]["llm"] == {"qwen38": "qwen/qwen3-30b", "qwen36": "qwen/qwen3-8b"}
    assert manifest["llm_instrument"]["controller_labels"] == {"terra": "qwen38", "luna": "qwen36"}
    assert manifest["llm_instrument"]["local_models"] == {"terra": "qwen/qwen3-30b", "luna": "qwen/qwen3-8b"}
    assert manifest["conditions"] == ["qwen38_L1_paused", "qwen36_L1_replay_f1"]
    # Unlabelled runs keep the role names everywhere.
    plain = _local_args(tmp_path)
    plain_cells = rlm.apply_local_labels(rlm.enumerate_cells(
        batch_id=plain.batch_id, family=plain.family, k_grid=plain.scripted_k_grid,
        rt_rates=plain.llm_rt_rates, dp_k_grid=None, gate_scope="global"), plain)
    assert {c["controller"] for c in plain_cells if c["stratum"] == "llm"} == {"terra", "luna"}
    assert rlm.translate_condition_filter("terra_L1_paused", plain_cells) == "terra_L1_paused"
    assert _manifest_for(plain, [], tmp_path)["llm_instrument"]["controller_labels"] is None
    assert _manifest_for(plain, [], tmp_path)["controllers"]["llm"] == {
        "terra": "qwen/qwen3-30b", "luna": "qwen/qwen3-30b"}
    # A label is not a registered role; the prereg answers None instead of raising.
    assert prereg_module.roles_for("qwen38", "L1")["role"] is None


def test_local_run_with_labels_names_labelled_conditions(tmp_path, monkeypatch):
    args = _local_args(tmp_path, llm_local_labels="terra=qwen38,luna=qwen36")
    monkeypatch.setattr(rlm, "AWS_PROFILE", None)
    monkeypatch.setattr(rlm, "prereg_check", lambda a, seeds=(): [])
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    seen = []
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: seen.append(k))
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert set(manifest["conditions"]) == {"qwen38_L1_paused", "qwen36_L1_replay_f1"}
    assert manifest["llm_instrument"]["controller_labels"] == {"terra": "qwen38", "luna": "qwen36"}
    assert manifest["llm_wall_cap_seconds"] == 43200
    assert {k["cell"]["condition_id"] for k in seen} == {"qwen38_L1_paused", "qwen36_L1_replay_f1"}
    assert {(k["cell"]["controller"], k["cell"]["role"]) for k in seen} == {
        ("qwen38", "terra"), ("qwen36", "luna")}


def test_analyzer_tolerates_unregistered_controller_labels(tmp_path):
    import analyze_level_matrix as alm
    import synthetic_campaign as sc
    rows = sc.generate(sc.default_spec(), 3)
    relabel = {"terra": "qwen38", "luna": "qwen36"}
    for row in rows:
        role = row["controller"]
        if role in relabel:
            row["controller"] = relabel[role]
            row["condition_id"] = row["condition_id"].replace(f"{role}_", f"{relabel[role]}_", 1)
    path = tmp_path / "summary.jsonl"
    sc.write_summary(rows, path)
    analysis = alm.build_analysis(path, base_seed=0, repeats=50, prereg=alm.load_prereg("amendment1"))
    # No registered contrast matches a label, so the confirmatory family is
    # empty; the grouped cells and the report still render.
    assert analysis["latency_and_contrasts"]["confirmatory_contrasts"] == []
    assert analysis["prereg"]["primary"] is None
    assert analysis["prereg"]["equivalence"] == []
    cell_controllers = {c["controller"] for c in analysis["cells"] if c["stratum"] == "llm"}
    assert cell_controllers == {"qwen38", "qwen36"}
    text = alm.render_report(analysis)
    assert "qwen38" in text


def test_effort_semantics_recorded_under_the_local_provider_only(tmp_path):
    # LM Studio serves low, medium and high as the one reasoning-on setting;
    # the manifest says so, and the launch notes say so unless effort is none.
    local = _local_args(tmp_path)
    inst = _manifest_for(local, [], tmp_path)["llm_instrument"]
    assert inst["effort_semantics"] == rlm.LOCAL_EFFORT_SEMANTICS == "lm_studio_on_off"
    assert inst["reasoning_effort"] == "low"
    paid = _args_for(tmp_path, conditions="terra_L1_paused", seeds="1")
    assert _manifest_for(paid, [], tmp_path)["llm_instrument"]["effort_semantics"] is None
    off = _local_args(tmp_path, llm_reasoning_effort="none")
    assert not any("effort_semantics" in n for n in rlm.apply_local_provider_defaults(off))
    on = _local_args(tmp_path, llm_reasoning_effort="high")
    notes = rlm.apply_local_provider_defaults(on)
    assert any("'high'" in n and "lm_studio_on_off" in n for n in notes)


# --------------------------------------------------------------------------- #
# Native Converse open-model instrument (nvidia.nemotron-super-3-120b)
# --------------------------------------------------------------------------- #
def _converse_args(tmp_path, **overrides):
    args = _args_for(
        tmp_path, family="econ", conditions="nemotron_E133B50_paused",
        seeds="0", include_smoke_seed=True, llm_provider="converse",
    )
    args.llm_converse_model = "nvidia.nemotron-super-3-120b"
    args.llm_local_labels = "terra=nemotron"
    args.llm_reasoning_effort = "high"
    args.llm_max_output_tokens = 4096
    args.llm_summary_max_output_tokens = 2000
    args.llm_max_steps = 25
    args.allow_unpushed = True
    args.allow_prereg_divergence = True
    for key, value in overrides.items():
        setattr(args, key, value)
    return args


def _converse_econ_cells(args, monkeypatch):
    _stub_missing_config_meta(monkeypatch)
    cells = rlm.enumerate_cells(batch_id="cs", family="econ", k_grid=(1,), rt_rates=(2.0,))
    rlm.apply_local_labels(cells, args)
    selected = rlm.select_cells(
        cells, rlm.translate_condition_filter(args.conditions, cells)
    )
    rlm.apply_local_models(selected, args)
    return cells, selected


def test_converse_enumerates_labelled_nemotron_conditions(tmp_path, monkeypatch):
    args = _converse_args(tmp_path)
    cells, selected = _converse_econ_cells(args, monkeypatch)
    # The terra role is relabelled to nemotron; the role-form condition id
    # still resolves through --conditions.
    assert [c["condition_id"] for c in selected] == ["nemotron_E133B50_paused"]
    cell = selected[0]
    assert cell["controller"] == "nemotron"
    assert cell["role"] == "terra"
    assert cell["role_condition_id"] == "terra_E133B50_paused"
    assert cell["model"] == "nvidia.nemotron-super-3-120b"
    assert cell["config"] == "econ_m133_b50_1x"
    # apply_local_models (run() calls it on the selected cells) stamps the
    # converse model on every selected llm cell.
    assert {c["model"] for c in selected if c["stratum"] == "llm"} == {
        "nvidia.nemotron-super-3-120b"
    }
    # A full-matrix apply also relabels and stamps both role cells.
    full = rlm.apply_local_models(rlm.apply_local_labels(cells, args), args)
    assert {c["model"] for c in full if c["stratum"] == "llm"} == {
        "nvidia.nemotron-super-3-120b"
    }


def test_converse_command_targets_the_native_converse_provider(tmp_path, monkeypatch):
    monkeypatch.setattr(rlm, "AWS_PROFILE", "bedrock")
    monkeypatch.setattr(rlm, "AWS_REGION", "us-east-2")
    args = _converse_args(tmp_path)
    _, selected = _converse_econ_cells(args, monkeypatch)
    paths = rlm.output_paths(tmp_path, selected[0], 0, 1)
    cmd = rlm.build_command(
        selected[0], 0, paths, llm_wall_cap=360, llm_provider="converse",
        reasoning_effort="high", max_output_tokens=4096,
        summary_max_output_tokens=2000, llm_max_steps=25,
    )
    assert cmd[cmd.index("--provider") + 1] == "converse"
    assert cmd[cmd.index("--model") + 1] == "nvidia.nemotron-super-3-120b"
    assert cmd[cmd.index("--converse-model") + 1] == "nvidia.nemotron-super-3-120b"
    assert cmd[cmd.index("--reasoning-effort") + 1] == "high"
    assert cmd[cmd.index("--max-output-tokens") + 1] == "4096"
    assert cmd[cmd.index("--mantle-summary-max-output-tokens") + 1] == "2000"
    assert cmd[cmd.index("--mantle-compaction-mode") + 1] == "tokens"
    # Responses-only cache annotations are off on the native instrument.
    assert cmd[cmd.index("--mantle-cache-mode") + 1] == "off"
    assert cmd[cmd.index("--aws-profile") + 1] == "bedrock"
    assert cmd[cmd.index("--max-steps") + 1] == "25"
    assert "--mantle-base-url" not in cmd
    assert "--fake-latency-ms" not in cmd


def test_converse_pricing_basis_is_bedrock_list_with_a_price_row(tmp_path):
    args = _converse_args(tmp_path)
    pricing = rlm.resolve_pricing(args)
    assert pricing.basis == "bedrock_list"
    # The model has a real (placeholder) price row, so a converse episode is
    # priced, not zeroed like local.
    cost = rlm.episode_cost_usd(
        "nvidia.nemotron-super-3-120b", 10_000, 2_000, pricing=pricing
    )
    assert cost > 0.0


def test_converse_manifest_records_instrument_model_and_handling(tmp_path, monkeypatch):
    monkeypatch.setattr(rlm, "AWS_REGION", "us-east-2")
    args = _converse_args(tmp_path)
    _, selected = _converse_econ_cells(args, monkeypatch)
    manifest = _manifest_for(args, selected, tmp_path)
    inst = manifest["llm_instrument"]
    assert inst["provider"] == "converse"
    assert inst["endpoint"] == "converse"
    assert inst["converse_model"] == "nvidia.nemotron-super-3-120b"
    assert inst["effort_semantics"] == rlm.CONVERSE_EFFORT_SEMANTICS
    assert inst["conversation_mode"] == "stateless"
    assert inst["cache_mode"] == "off"
    assert inst["reasoning_replay"] is None
    assert inst["controller_labels"] == {"terra": "nemotron"}
    assert inst["base_url_host"] == "https://bedrock-runtime.us-east-2.amazonaws.com"
    assert inst["converse_handling"] == {
        "reasoning_content_stripped_on_resend": True,
        "max_tokens_no_tool_is_output_cap_incomplete": True,
    }
    # the model is priced and named in the controller map
    assert "nvidia.nemotron-super-3-120b" in manifest["prices"]["per_model"]
    assert manifest["controllers"]["llm"]["nemotron"] == "nvidia.nemotron-super-3-120b"


def test_converse_run_records_prereg_and_runs_credential_preflight(tmp_path, monkeypatch):
    import prereg as prereg_module
    _stub_missing_config_meta(monkeypatch)
    args = _converse_args(tmp_path)
    aws_calls = []
    monkeypatch.setattr(rlm, "AWS_PROFILE", "bedrock")
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile, **k: aws_calls.append(profile))
    monkeypatch.setattr(
        rlm, "prereg_check",
        lambda a, seeds=(): [
            prereg_module.Divergence("args.provider", "mantle", "converse", "test")
        ],
    )
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    seen = []
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: seen.append(k))
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    # The converse credential preflight ran (same profile as Mantle).
    assert aws_calls == ["bedrock"]
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["prereg_divergences"] == [
        "args.provider: expected 'mantle', found 'converse' (test)"
    ]
    assert manifest["conditions"] == ["nemotron_E133B50_paused"]
    assert {k["cell"]["model"] for k in seen} == {"nvidia.nemotron-super-3-120b"}


def test_converse_skips_the_unpriced_cost_floor_guard(tmp_path, monkeypatch):
    # unpriced_paid_conditions gates on the mantle preflight, so converse (a
    # calibration probe, non-enforcing) never trips the cost-floor guard.
    _stub_missing_config_meta(monkeypatch)
    cells = rlm.enumerate_cells(batch_id="b", family="econ", k_grid=(1,), rt_rates=(2.0,))
    args = _converse_args(tmp_path)
    assert rlm.unpriced_paid_conditions(args, cells, [0]) == []


def test_converse_model_flag_requires_the_converse_provider(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["run_level_matrix.py", "--out-dir", str(tmp_path),
         "--llm-converse-model", "nvidia.nemotron-super-3-120b", "--plan-only"],
    )
    with pytest.raises(SystemExit) as excinfo:
        rlm.main()
    assert excinfo.value.code == 2


def test_converse_accepts_llm_local_labels(tmp_path):
    parser = rlm.build_arg_parser()
    ok = parser.parse_args([
        "--out-dir", str(tmp_path), "--llm-provider", "converse",
        "--llm-local-labels", "terra=nemotron",
    ])
    assert rlm.is_labelled_provider(ok)
    assert rlm.is_converse_provider(ok)
    assert rlm.controller_labels(ok) == {"terra": "nemotron"}
    assert rlm.converse_model_of(ok) == rlm.DEFAULT_CONVERSE_MODEL


# harness_fixes_2026_09_10, defect 6: the terminal latency-fault amendment.

def test_terminal_latency_fault_is_classed_infrastructure_failure():
    cell = llm_cell()
    result = {"outcome": "loss", "survival_ticks": 950}
    row = build_row(cell, result, episode={"terminal_latency_fault": True})
    # The sim's outcome word is kept; the classification columns change.
    assert row["outcome"] == "loss"
    assert row["termination_class"] == "infrastructure_failure"
    assert row["censor_reason"] == "terminal_latency_fault"
    assert row["censored"] is False
    assert row["infra_excluded"] is True
    assert row["survival_ticks"] == 950
    assert set(row) == EXPECTED_FIELDS


def test_terminal_without_latency_fault_is_unchanged():
    cell = llm_cell()
    result = {"outcome": "loss", "survival_ticks": 950}
    for episode in (None, {"terminal_latency_fault": False}, {"terminal_latency_fault": None}):
        row = build_row(cell, result, episode=episode)
        assert row["termination_class"] == "terminal"
        assert row["censor_reason"] is None
        assert row["infra_excluded"] is False
    # An infra outcome keeps its own classification (no reason) even when
    # its terminal row also shows the fault signature.
    infra = build_row(cell, {"outcome": "provider_error"},
                      episode={"terminal_latency_fault": True})
    assert infra["termination_class"] == "infrastructure_failure"
    assert infra["censor_reason"] is None
    assert infra["infra_excluded"] is True
