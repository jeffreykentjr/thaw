"""Offline tests for the phase-1 campaign runner (workstream S5).

No network, no real sim, no real controllers: subprocess execution is mocked
by monkeypatching module-level functions. Run from the repo root:

    python -m pytest tools/experiments/test_run_level_matrix.py -q
"""

from __future__ import annotations

import argparse
import contextlib
import io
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
    "clock_mode", "clock_parameters", "clock_diagnostics", "dispatch_mode",
    "mantle_reset_interval",
    "reasoning_effort", "max_output_tokens", "observation_char_limit",
    "system_prompt_sha256", "tool_schema_sha256", "config_sha256",
    "conversation_mode", "cache_mode", "mechanics_in_system_prompt",
    "tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write",
    "pricing_basis", "cost_usd", "cost_usd_legacy_flat", "seat_usage",
    "seat_usage_reconciliation", "plan_divergence",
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
    # schema 8, additive: LLM controller architecture (None on scripted rows)
    "architecture",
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


def test_trace_seat_usage_accounts_each_response_once(tmp_path):
    trace = tmp_path / "seats.jsonl"
    rows = [
        {"record_type": "episode_header", "agent_id": 0},
        {"agent_id": 0, "model_response": True, "tokens_prompt": 100_000,
         "tokens_completion": 10_000, "tokens_cached": 70_000,
         "inference_wall_ms": 150.0},
        {"agent_id": 0, "model_response": True, "action_result": "extra_tool_call",
         "inference_wall_ms": 150.0},
        {"agent_id": 0, "model_response": True, "action_result": "compaction",
         "tokens_prompt": 20_000, "tokens_completion": 2_000,
         "inference_wall_ms": 50.0},
        {"agent_id": 1, "model_response": True,
         "action_result": "truncated_output_retry", "tokens_prompt": 40_000,
         "tokens_completion": 4_000, "inference_wall_ms": 75.0},
        {"agent_id": 1, "model_response": True, "tokens_prompt": 80_000,
         "tokens_completion": 8_000, "tokens_cache_write": 30_000,
         "inference_wall_ms": 125.0},
        {"agent_id": 1, "action_name": "provider_request",
         "action_result": "provider_failure", "request_retries": 2,
         "inference_wall_ms": 10.0},
        {"tokens_prompt": 5_000, "tokens_completion": 500},
    ]
    trace.write_text("".join(json.dumps(row) + "\n" for row in rows) + "{torn")
    usage = rlm.trace_seat_usage(
        trace, model="openai.gpt-5.6-terra", pricing=rlm.DEFAULT_PRICING,
    )
    assert usage["0"]["calls"] == 2
    assert usage["0"]["latency_ms_total"] == 200.0
    assert usage["0"]["latency_ms_p50"] == 100.0
    assert usage["0"]["latency_basis"] == (
        "recorded_inference_window_per_response_or_final_failure"
    )
    assert usage["1"]["calls"] == 5
    assert usage["1"]["latency_ms_total"] == 210.0
    assert usage["1"]["tokens_cache_write"] == 30_000
    assert usage["unattributed"]["calls"] == 0
    totals = rlm.trace_token_totals(trace)
    for source, field in (("prompt", "tokens_prompt"),
                          ("completion", "tokens_completion"),
                          ("cached", "tokens_cached"),
                          ("cache_write", "tokens_cache_write")):
        assert sum(seat[field] for seat in usage.values()) == getattr(totals, source)
    assert sum(seat["cost_usd"] for seat in usage.values()) == pytest.approx(
        rlm.episode_cost_usd(
            "openai.gpt-5.6-terra", totals.prompt, totals.completion,
            totals.cached, totals.cache_write,
        )
    )
    assert rlm.trace_seat_usage(
        trace, model="openai.gpt-5.6-terra",
        pricing=rlm.PricingSpec(basis="fake"),
    )["0"]["cost_usd"] == 0.0
    assert rlm.trace_seat_usage(
        tmp_path / "absent.jsonl", model="openai.gpt-5.6-terra",
        pricing=rlm.DEFAULT_PRICING,
    ) is None


def test_trace_seat_usage_counts_only_issued_requests_at_wall_budget(tmp_path):
    trace = tmp_path / "budget.jsonl"
    trace.write_text("".join(json.dumps(row) + "\n" for row in [
        {"agent_id": 0, "model_response": True,
         "action_result": "truncated_output_retry"},
        {"agent_id": 0, "action_name": "provider_request",
         "action_result": "wall_budget_exhausted", "request_retries": 0},
    ]))
    usage = rlm.trace_seat_usage(
        trace, model="openai.gpt-5.6-terra", pricing=rlm.DEFAULT_PRICING,
    )
    assert usage["0"]["calls"] == 1

    # A provider error before a retry is not logged as its own row. When
    # budget expires before retry issuance, the terminal marker carries the
    # number of already attempted and unlogged failed requests.
    trace.write_text(json.dumps({
        "agent_id": 0, "action_name": "provider_request",
        "action_result": "wall_budget_exhausted", "request_retries": 1,
    }) + "\n")
    usage = rlm.trace_seat_usage(
        trace, model="openai.gpt-5.6-terra", pricing=rlm.DEFAULT_PRICING,
    )
    assert usage["0"]["calls"] == 1


def test_seat_cost_anomaly_is_reported_without_changing_team_cost(tmp_path):
    trace = tmp_path / "bad-cache.jsonl"
    trace.write_text("".join(json.dumps(row) + "\n" for row in [
        {"agent_id": 0, "model_response": True,
         "tokens_prompt": 0, "tokens_cached": 10},
        {"agent_id": 1, "model_response": True,
         "tokens_prompt": 10, "tokens_cached": 0},
    ]))
    usage = rlm.trace_seat_usage(
        trace, model="openai.gpt-5.6-terra", pricing=rlm.DEFAULT_PRICING,
    )
    assert usage["0"]["cache_subclasses_within_prompt"] is False
    team_cost = rlm.episode_cost_usd(
        "openai.gpt-5.6-terra", 10, 0, 10, 0,
    )
    check = rlm.reconcile_seat_usage(
        usage, tokens_prompt=10, tokens_completion=0, tokens_cached=10,
        tokens_cache_write=0, team_cost_usd=team_cost,
    )
    assert check["token_totals_match"] is True
    assert check["cache_subclasses_within_prompt"] is False
    assert check["cost_reconciles"] is False
    assert check["cost_delta_usd"] > 0
    row = rlm.build_summary_row(
        cell=llm_cell(), seed=1, attempt=1, result=None, parse_error=None,
        returncode=0, timed_out=False, interrupted=False, wall_seconds=0.0,
        tokens_prompt=10, tokens_completion=0, served_model=None,
        tokens_cached=10, seat_usage=usage,
    )
    assert row["cost_usd"] == team_cost
    assert row["seat_usage_reconciliation"] == check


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


def test_clock_provenance_reaches_llm_summary_only():
    parameters = {"mode": "latency_replay", "latency_replay_rate_hz": 3.0}
    diagnostics = {"charges_match": True, "recorded_ticks_by_agent": {"0": 8}}
    result = {
        "outcome": "win", "survival_ticks": 3000,
        "clock_parameters": parameters, "clock_diagnostics": diagnostics,
    }
    row = build_row(llm_cell(), result)
    assert row["clock_parameters"] == parameters
    assert row["clock_diagnostics"] == diagnostics
    legacy = build_row(llm_cell(), {"outcome": "win", "survival_ticks": 3000})
    assert legacy["clock_parameters"] is None
    assert legacy["clock_diagnostics"] is None
    scripted = build_row(make_cell(), result)
    assert scripted["clock_parameters"] is None
    assert scripted["clock_diagnostics"] is None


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


def test_llm_seat_budget_command_and_censored_outcome(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    cell = llm_cell()
    default = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
    assert "--seat-model-budget-usd" not in default
    capped = rlm.build_command(
        cell, 1, paths, llm_wall_cap=360, seat_model_budget_usd=0.25,
        seat_model_budget_pricing=rlm.PricingSpec(basis="legacy_flat",
            price_in_per_mtok=1.0, price_out_per_mtok=2.0),
    )
    assert capped[-8:] == [
        "--seat-model-budget-usd", "0.25",
        "--seat-model-budget-pricing", "legacy_flat",
        "--seat-model-budget-price-in-per-mtok", "1.0",
        "--seat-model-budget-price-out-per-mtok", "2.0",
    ]
    row = build_row(cell, {"outcome": "seat_model_budget_exhausted"})
    assert row["outcome"] == "seat_model_budget_exhausted"
    assert row["termination_class"] == "right_censored"
    assert row["censor_reason"] == "seat_model_budget"
    assert row["infra_excluded"] is False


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
    assert "--world-details" not in mantle
    rich = rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360, world_details=True)
    assert rich.count("--world-details") == 1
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


def test_world_details_is_explicit_in_manifest_and_historical_registration(tmp_path):
    simulator=tmp_path/"thaw-sim";simulator.write_bytes(b"fixture binary")
    def manifest(**flags):
        return rlm.build_manifest(args=_args_for(tmp_path,**flags), cells=[llm_cell()],
            scripted_seed_list=[],llm_seed_list=[1],git={"head":"x"},simulator=simulator,created="now")
    assert "world_details" not in manifest()["llm_instrument"]
    rich=manifest(llm_world_details=True)
    assert rich["llm_instrument"]["world_details"] is True
    divergences=rlm.prereg_check(_args_for(tmp_path,llm_world_details=True), [1], [llm_cell()])
    assert any(d.field=="args.world_details" for d in divergences)


def test_world_geometry_is_explicit_and_requires_world_details(tmp_path):
    paths = rlm.output_paths(tmp_path, llm_cell(), 2, 1)
    command = rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360)
    assert '--world-geometry' not in command
    with pytest.raises(ValueError, match='requires world details'):
        rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360, world_geometry=True)
    command = rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360,
                                world_details=True, world_geometry=True)
    assert command.count('--world-details') == command.count('--world-geometry') == 1
    args = _args_for(tmp_path, llm_world_details=True, llm_world_geometry=True)
    simulator = tmp_path / 'sim'
    simulator.write_bytes(b'fixture')
    manifest = rlm.build_manifest(args=args, cells=[llm_cell()], scripted_seed_list=[],
                                  llm_seed_list=[1], git={'head': 'fixture'}, simulator=simulator, created='now')
    assert manifest['llm_instrument']['world_geometry'] is True
    assert any(d.field == 'args.world_geometry' for d in rlm.prereg_check(args, [1], [llm_cell()]))
    parser = rlm.build_arg_parser()
    missing = parser.parse_args(['--out-dir', str(tmp_path), '--llm-world-geometry'])
    with pytest.raises(SystemExit):
        rlm.check_args(parser, missing)


def test_scoped_instructions_diverge_from_the_historical_paid_registration(tmp_path):
    args = _args_for(tmp_path)
    divergence = next(d for d in rlm.prereg_check(args, [1], [llm_cell()])
                      if d.field == "instrument.controller_instructions")
    assert divergence.expected == "historical shared instructions"
    assert divergence.actual == "p3-scoped"
    assert all(d.field != "instrument.controller_instructions"
               for d in rlm.prereg_check(args, [], [make_cell()]))


def test_actual_scoped_registration_mismatch_stops_before_aws_or_sim(tmp_path, monkeypatch, capsys):
    reached = []
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "fixture"})
    monkeypatch.setattr(rlm, "preflight_aws", lambda *a, **k: reached.append("aws"))
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: reached.append("sim"))
    args = _args_for(tmp_path, conditions="terra_L1_paused", seeds="1", max_spend_usd=100.0)
    assert rlm.run(args) == 2
    assert reached == []
    assert "instrument.controller_instructions" in capsys.readouterr().err


def test_model_infrastructure_tools_require_visible_offers_and_are_declared(tmp_path,capsys):
    paths=rlm.output_paths(tmp_path,llm_cell(),2,1)
    command=rlm.build_command(llm_cell(),2,paths,llm_wall_cap=360)
    assert "--infrastructure-tools" not in command
    with pytest.raises(ValueError,match="require world details"):
        rlm.build_command(llm_cell(),2,paths,llm_wall_cap=360,infrastructure_tools=True)
    command=rlm.build_command(llm_cell(),2,paths,llm_wall_cap=360,
                              infrastructure_tools=True,world_details=True)
    assert command.count("--infrastructure-tools")==command.count("--world-details")==1
    args=_args_for(tmp_path,llm_infrastructure_tools=True,llm_world_details=True)
    simulator=tmp_path/"sim";simulator.write_bytes(b"fixture")
    manifest=rlm.build_manifest(args=args,cells=[llm_cell()],scripted_seed_list=[],
        llm_seed_list=[1],git={"head":"fixture"},simulator=simulator,created="now")
    assert manifest["llm_instrument"]["infrastructure_tools"] is True
    assert any(d.field=="args.infrastructure_tools" for d in rlm.prereg_check(args,[1],[llm_cell()]))
    rlm.print_plan([llm_cell()],[],[1],args)
    assert "infrastructure_tools=True" in capsys.readouterr().out
    parser=rlm.build_arg_parser()
    missing=parser.parse_args(["--out-dir",str(tmp_path),"--llm-infrastructure-tools"])
    with pytest.raises(SystemExit):rlm.check_args(parser,missing)


def test_model_economy_tools_are_explicit_in_command_manifest_plan_and_registration(tmp_path, capsys):
    paths = rlm.output_paths(tmp_path, llm_cell(), 2, 1)
    assert '--economy-tools' not in rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360)
    command = rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360, economy_tools=True)
    assert command.count('--economy-tools') == 1
    args = _args_for(tmp_path, llm_economy_tools=True)
    simulator = tmp_path / 'sim'
    simulator.write_bytes(b'fixture')
    manifest = rlm.build_manifest(args=args, cells=[llm_cell()], scripted_seed_list=[],
        llm_seed_list=[1], git={'head': 'fixture'}, simulator=simulator, created='now')
    assert manifest['llm_instrument']['economy_tools'] is True
    assert any(d.field == 'args.economy_tools' for d in rlm.prereg_check(args, [1], [llm_cell()]))
    assert not any(d.field == 'args.economy_tools' for d in rlm.prereg_check(args, [], [make_cell()]))
    rlm.print_plan([llm_cell()], [], [1], args)
    assert 'economy_tools=True' in capsys.readouterr().out
    parsed = rlm.build_arg_parser().parse_args(['--out-dir', str(tmp_path), '--llm-economy-tools'])
    assert parsed.llm_economy_tools is True


def test_world_details_is_visible_in_prelaunch_plan_only_when_enabled(tmp_path,capsys):
    rlm.print_plan([llm_cell()],[],[1],_args_for(tmp_path))
    assert "world_details=True" not in capsys.readouterr().out
    rlm.print_plan([llm_cell()],[],[1],_args_for(tmp_path,llm_world_details=True))
    assert "world_details=True" in capsys.readouterr().out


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
    assert row["seat_usage"]["unattributed"]["tokens_prompt"] == 2_000_000
    assert row["seat_usage"]["unattributed"]["cost_usd"] == pytest.approx(row["cost_usd"])
    assert row["seat_usage_reconciliation"]["token_totals_match"] is True
    assert row["seat_usage_reconciliation"]["cost_reconciles"] is True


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
    # Isolate credential preflight after registration admission.
    monkeypatch.setattr(rlm, "prereg_check", lambda *a, **k: [])
    monkeypatch.setattr(rlm, "AWS_PROFILE", None)
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: launched.append("sim"))
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    args = _args_for(
        tmp_path, conditions="terra_L1_paused", seeds="1", no_spend_cap=True
    )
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
    # The current-input rejection is exercised separately below.
    monkeypatch.setattr(rlm, "prereg_check", lambda *a, **k: [])
    monkeypatch.setattr(rlm, "AWS_PROFILE", "profile-x")
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile, **k: calls.append(profile))
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "build_manifest", lambda **k: {"s3_destination": None})
    monkeypatch.setattr(rlm, "run_condition", lambda **k: None)
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: None)
    monkeypatch.setattr(rlm, "sync_dir_to_s3", lambda *a, **k: True)
    args = _args_for(
        tmp_path, conditions="terra_L1_paused", seeds="1", max_spend_usd=10.0
    )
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
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused",
        no_spend_cap=True,
    )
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
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused",
        no_spend_cap=True,
    )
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
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused",
        no_spend_cap=True,
    )
    args.seeds = "1"
    args.llm_conversation_mode = "chained"
    args.llm_max_steps = 30
    _mantle_run_setup(tmp_path, monkeypatch)
    assert rlm.run(args) == 2
    err = capsys.readouterr().err
    assert "args.conversation_mode" in err and "args.llm_max_steps" in err


def test_run_records_allowed_arg_divergence_in_manifest(tmp_path, monkeypatch):
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused",
        no_spend_cap=True,
    )
    args.seeds = "1"
    args.llm_conversation_mode = "chained"
    args.allow_prereg_divergence = True
    _mantle_run_setup(tmp_path, monkeypatch)
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["allow_prereg_divergence"] is True
    assert any(d.startswith("args.conversation_mode") for d in manifest["prereg_divergences"])


def test_run_refuses_seeds_outside_the_campaign(tmp_path, monkeypatch, capsys):
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused",
        no_spend_cap=True,
    )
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


def test_manifest_records_only_enabled_seat_budget(tmp_path):
    sim = tmp_path / "sim"
    sim.write_bytes(b"#!/bin/sh\n")
    common = dict(cells=[], scripted_seed_list=[], llm_seed_list=[],
                  git={"commit": "x"}, simulator=sim, created="2026-09-03T00:00:00Z")
    args = _args_for(tmp_path)
    uncapped = rlm.build_manifest(args=args, **common)
    assert "seat_model_budget" not in uncapped["llm_instrument"]
    args.llm_seat_model_budget_usd = 0.25
    capped = rlm.build_manifest(args=args, **common)
    assert capped["llm_instrument"]["seat_model_budget"] == {
        "limit_usd": 0.25, "pricing_basis": "bedrock_list",
    }


@pytest.mark.parametrize("cap", ["-1", "nan", "inf"])
def test_campaign_seat_budget_rejects_invalid_caps(tmp_path, monkeypatch, cap):
    monkeypatch.setattr("sys.argv", ["x", "--out-dir", str(tmp_path),
                                  "--llm-seat-model-budget-usd", cap])
    with pytest.raises(SystemExit) as info:
        rlm.main()
    assert info.value.code == 2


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


def _fake_args(tmp_path, **overrides):
    args = _args_for(tmp_path, conditions="luna_FOGR60_assigned32_peragentmsg",
                     seeds="1", llm_provider="fake")
    args.pricing = None
    for key, value in overrides.items():
        setattr(args, key, value)
    return args


def test_fake_provider_rows_cost_zero_with_the_fake_basis(tmp_path):
    # The phase A6 batch priced fake-provider episodes at Luna list prices
    # (11.81 USD for a paused episode). A fake episode calls no model.
    args = _fake_args(tmp_path)
    pricing = rlm.resolve_pricing(args)
    assert pricing.basis == "fake"
    assert rlm.episode_cost_floor(args, "luna_FOGR60_assigned32_peragentmsg") == 0.0
    # Legacy price flags do not bring a price back under the fake provider.
    args.price_in_per_mtok = 2.5
    assert rlm.resolve_pricing(args).basis == "fake"
    tokens = dict(tokens_prompt=431_026_000, tokens_completion=419_777,
                  tokens_cached=424_019_934, tokens_cache_write=7_006_066)
    row = rlm.build_summary_row(
        cell=llm_cell(), seed=1, attempt=1, result={"outcome": "loss", "steps": 3},
        parse_error=None, returncode=0, timed_out=False, interrupted=False,
        wall_seconds=1.0, served_model="openai.gpt-5.6-luna", pricing=pricing,
        **tokens,
    )
    assert row["cost_usd"] == 0.0
    assert row["cost_usd_legacy_flat"] == 0.0
    assert row["pricing_basis"] == "fake"
    assert row["tokens_prompt"] == 431_026_000
    # The same tokens on a real provider keep their list price.
    paid = _args_for(tmp_path, conditions="luna_FOGR60_assigned32_peragentmsg", seeds="1")
    paid_pricing = rlm.resolve_pricing(paid)
    assert paid_pricing.basis == "bedrock_list"
    paid_row = rlm.build_summary_row(
        cell=llm_cell(), seed=1, attempt=1, result={"outcome": "loss", "steps": 3},
        parse_error=None, returncode=0, timed_out=False, interrupted=False,
        wall_seconds=1.0, served_model="openai.gpt-5.6-terra", pricing=paid_pricing,
        **tokens,
    )
    assert paid_row["cost_usd"] > 0.0
    assert paid_row["pricing_basis"] == "bedrock_list"
    assert set(row) == set(paid_row)
    # The manifest's price table under the fake basis is all zeros.
    prices = rlm.manifest_prices(pricing)
    assert prices["basis"] == "fake"
    assert all(v == 0.0 for per in prices["per_model"].values() for v in per.values())


def test_fake_pricing_conflicts_are_parser_errors(tmp_path, monkeypatch):
    for argv in (
        ["--llm-provider", "fake", "--pricing", "bedrock_list"],
        ["--pricing", "fake"],
    ):
        monkeypatch.setattr("sys.argv", ["x", "--out-dir", str(tmp_path), *argv])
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
        no_spend_cap=True,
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
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused", seeds="1",
        max_spend_usd=10.0,
    )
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
        no_spend_cap=True,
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


# --------------------------------------------------------------------------- #
# LLM controller architecture (centralized vs per-agent)
# --------------------------------------------------------------------------- #
FAIRNESS_GATE_CONDITIONS = (
    "terra_E133B50_paused,terra_E133B50_paused_peragent,"
    "luna_E133B50_paused,luna_E133B50_paused_peragent"
)


def test_default_enumeration_is_centralized_and_unchanged():
    default = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1, 8), rt_rates=(2.0,),
    )
    explicit = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1, 8), rt_rates=(2.0,),
        architectures=("centralized",),
    )
    assert default == explicit
    llm = [c for c in default if c["stratum"] == "llm"]
    assert len(llm) == 8
    assert {c["architecture"] for c in llm} == {"centralized"}
    assert all(
        c["condition_id"] == f"{c['controller']}_{c['level']}_{c['cadence_arm']}"
        for c in llm
    )
    assert all("architecture" not in c for c in default if c["stratum"] == "scripted")


def test_both_architectures_cross_every_llm_arm():
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1, 8), rt_rates=(2.0,),
        architectures=("centralized", "per-agent"),
    )
    scripted = [c for c in cells if c["stratum"] == "scripted"]
    llm = [c for c in cells if c["stratum"] == "llm"]
    # Scripted cells are unaffected; LLM cells double.
    assert len(scripted) == 6
    assert len(llm) == 16
    assert len({c["condition_id"] for c in cells}) == len(cells)
    by_id = {c["condition_id"]: c for c in llm}
    peragent = by_id["terra_L1_replay_f1_peragent"]
    assert peragent["architecture"] == "per-agent"
    assert peragent["cadence_arm"] == "replay_f1"
    assert peragent["controller"] == "terra"
    assert peragent["tick_rate"] == 2.0
    assert by_id["terra_L1_replay_f1"]["architecture"] == "centralized"
    assert by_id["luna_L0_paused_peragent"]["cadence_arm"] == "paused"
    # The two architectures of one arm are adjacent (seed-major run order).
    ids = [c["condition_id"] for c in llm]
    assert ids.index("terra_L0_paused_peragent") == ids.index("terra_L0_paused") + 1
    for cell in llm:
        suffix = "_peragent" if cell["architecture"] == "per-agent" else ""
        assert cell["condition_id"] == (
            f"{cell['controller']}_{cell['level']}_{cell['cadence_arm']}{suffix}"
        )
        assert rlm.centralized_condition_id(cell["condition_id"]) == (
            f"{cell['controller']}_{cell['level']}_{cell['cadence_arm']}"
        )


def test_per_agent_injected_arm_keeps_bare_arm_name():
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1,), rt_rates=(2.0,),
        injected_latency_file="pool.json", architectures=("per-agent",),
    )
    injected = [c for c in cells if c.get("architecture") == "per-agent"
                and c["cadence_arm"] == rlm.INJECTED_ARM]
    assert {c["condition_id"] for c in injected} == {
        "terra_L0_injected_peragent", "terra_L1_injected_peragent",
        "luna_L0_injected_peragent", "luna_L1_injected_peragent",
    }


def test_unknown_architecture_is_rejected():
    with pytest.raises(ValueError):
        rlm.llm_cells(
            batch_id="b", family="6x", level="L0", config_name="level0_6x",
            max_ticks=3000, rt_rates=(2.0,), architectures=("swarm",),
        )
    parser = rlm.build_arg_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["--out-dir", "x", "--architecture", "swarm"])


def test_architecture_cli_parses_comma_list_with_centralized_default(tmp_path):
    parser = rlm.build_arg_parser()
    default = parser.parse_args(["--out-dir", str(tmp_path)])
    assert default.llm_architectures == ("centralized",)
    both = parser.parse_args([
        "--out-dir", str(tmp_path), "--architecture", "centralized,per-agent",
    ])
    assert both.llm_architectures == ("centralized", "per-agent")


def test_build_command_passes_architecture_only_for_per_agent(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    legacy = llm_cell()
    assert "architecture" not in legacy
    centralized = llm_cell(architecture="centralized")
    per_agent = llm_cell(
        architecture="per-agent", condition_id="terra_L1_replay_f1_peragent",
    )
    legacy_cmd = rlm.build_command(legacy, 2, paths, llm_wall_cap=360)
    centralized_cmd = rlm.build_command(centralized, 2, paths, llm_wall_cap=360)
    per_agent_cmd = rlm.build_command(per_agent, 2, paths, llm_wall_cap=360)
    # Centralized command lines are byte-identical to the pre-architecture ones.
    assert centralized_cmd == legacy_cmd
    assert "--architecture" not in centralized_cmd
    assert per_agent_cmd[per_agent_cmd.index("--architecture") + 1] == "per-agent"
    assert per_agent_cmd.count("--architecture") == 1
    assert per_agent_cmd[per_agent_cmd.index("--condition-id") + 1] == (
        "terra_L1_replay_f1_peragent"
    )
    # Arm handling still keys on the bare cadence arm.
    assert "--latency-replay-rate" in per_agent_cmd
    scripted = rlm.build_command(make_cell(), 2, paths, llm_wall_cap=360)
    assert "--architecture" not in scripted


def test_max_steps_scope_reaches_per_agent_commands_and_the_manifest(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    per_agent = llm_cell(
        architecture="per-agent", condition_id="terra_L1_replay_f1_peragent",
    )
    centralized = llm_cell(architecture="centralized")
    default_cmd = rlm.build_command(
        per_agent, 2, paths, llm_wall_cap=360, llm_max_steps=100,
    )
    # The default (agent) scope leaves the command line as it was.
    assert "--max-steps-scope" not in default_cmd
    assert default_cmd == rlm.build_command(
        per_agent, 2, paths, llm_wall_cap=360, llm_max_steps=100,
        llm_max_steps_scope="agent",
    )
    team_cmd = rlm.build_command(
        per_agent, 2, paths, llm_wall_cap=360, llm_max_steps=100,
        llm_max_steps_scope="team",
    )
    assert team_cmd[team_cmd.index("--max-steps-scope") + 1] == "team"
    # A centralized controller is one loop for the team: no flag.
    assert "--max-steps-scope" not in rlm.build_command(
        centralized, 2, paths, llm_wall_cap=360, llm_max_steps=100,
        llm_max_steps_scope="team",
    )
    with pytest.raises(ValueError):
        rlm.build_command(
            per_agent, 2, paths, llm_wall_cap=360, llm_max_steps_scope="x",
        )

    parser = rlm.build_arg_parser()
    assert parser.parse_args(["--out-dir", "x"]).llm_max_steps_scope == "agent"
    args = parser.parse_args(["--out-dir", "x", "--llm-max-steps-scope", "team"])
    assert args.llm_max_steps_scope == "team"
    with pytest.raises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
        parser.parse_args(["--out-dir", "x", "--llm-max-steps-scope", "both"])

    sim = rlm.ROOT / "target" / "release" / "thaw-sim"
    if not sim.exists():
        pytest.skip("built thaw-sim required for manifest provenance")
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1,), rt_rates=(2.0,),
    )
    for scope in ("agent", "team"):
        manifest = rlm.build_manifest(
            args=_args_for(tmp_path, llm_max_steps=100, llm_max_steps_scope=scope),
            cells=cells, scripted_seed_list=[1], llm_seed_list=[1],
            git={"commit": "test"}, simulator=sim,
            created="2026-09-23T00:00:00Z",
        )
        assert manifest["llm_max_steps"] == 100
        assert manifest["llm_max_steps_scope"] == scope


def test_summary_row_records_architecture():
    per_agent = llm_cell(
        architecture="per-agent", condition_id="terra_L1_replay_f1_peragent",
    )
    result = {"outcome": "win", "survival_ticks": 3000}
    assert build_row(per_agent, result)["architecture"] == "per-agent"
    assert build_row(llm_cell(), result)["architecture"] == "centralized"
    # llm_agent's own report wins over the cell value.
    reported = build_row(llm_cell(), dict(result, architecture="per-agent"))
    assert reported["architecture"] == "per-agent"
    # The per-agent gate block does not disturb the team-aggregate columns.
    gated = build_row(per_agent, dict(result, architecture="per-agent", gate={
        "realized_mean_gap": 12.0, "realized_cv": 0.3,
        "realized_dispatch_count": 900,
        "per_agent": {"0": {"realized_mean_gap": 24.0}},
    }))
    assert gated["realized_mean_gap"] == 12.0
    assert set(gated) == EXPECTED_FIELDS
    scripted = build_row(make_cell(), dict(result, architecture="per-agent"))
    assert scripted["architecture"] is None


def test_read_config_meta_reports_agent_count():
    assert rlm.read_config_meta("econ_m133_b50_1x")["agent_count"] == 2
    assert rlm.read_config_meta("scale4_1x")["agent_count"] == 4


def test_architecture_cost_multiplier():
    assert rlm.architecture_cost_multiplier("centralized", 4) == 1
    assert rlm.architecture_cost_multiplier(None, None) == 1
    assert rlm.architecture_cost_multiplier("per-agent", 2) == 2
    assert rlm.architecture_cost_multiplier("per-agent", 4) == 4
    for bad in (None, 0, -1, 2.0, True):
        with pytest.raises(ValueError):
            rlm.architecture_cost_multiplier("per-agent", bad)
    with pytest.raises(ValueError):
        rlm.architecture_cost_multiplier("swarm", 2)
    # The cell form reads the agent count from the episode config.
    per_agent = llm_cell(architecture="per-agent", config="scale4_1x")
    assert rlm.cell_cost_multiplier(per_agent) == 4
    assert rlm.cell_cost_multiplier(llm_cell(config="scale4_1x")) == 1
    assert rlm.cell_cost_multiplier(make_cell()) == 1


def test_cost_floor_scales_per_agent_cells_by_agent_count(tmp_path):
    args = _args_for(tmp_path, llm_provider="mantle")
    two = llm_cell(architecture="per-agent", config="econ_m133_b50_1x",
                   condition_id="terra_E133B50_paused_peragent")
    four = llm_cell(architecture="per-agent", config="scale4_1x",
                    condition_id="terra_SCALE4_paused_peragent")
    central = llm_cell(architecture="centralized", config="econ_m133_b50_1x",
                       condition_id="terra_E133B50_paused")
    scalar = rlm.DEFAULT_EPISODE_COST_ESTIMATE_USD
    assert rlm.episode_cost_floor(args, central["condition_id"], central) == scalar
    assert rlm.episode_cost_floor(args, two["condition_id"], two) == 2 * scalar
    assert rlm.episode_cost_floor(args, four["condition_id"], four) == 4 * scalar
    # Without a cell the historical scalar lookup is unchanged.
    assert rlm.episode_cost_floor(args, two["condition_id"]) == scalar
    args.episode_cost_estimate_usd = 30.0
    assert rlm.episode_cost_floor(args, two["condition_id"], two) == 60.0
    # A prereg-priced centralized sibling is scaled for its per-agent cell.
    sibling = llm_cell(architecture="per-agent", config="level1_1x",
                       condition_id="terra_L1_paused_peragent")
    count = rlm.read_config_meta("level1_1x")["agent_count"]
    assert rlm.episode_cost_floor(args, "terra_L1_paused") == 13.5
    assert rlm.episode_cost_floor(
        args, sibling["condition_id"], sibling
    ) == pytest.approx(13.5 * count)
    # The local basis is free for every architecture.
    args.llm_provider = "local"
    args.pricing = "local"
    assert rlm.episode_cost_floor(args, two["condition_id"], two) == 0.0


def test_unpriced_check_accepts_per_agent_cell_with_priced_sibling(tmp_path):
    args = _args_for(tmp_path, llm_provider="mantle")
    priced = llm_cell(architecture="per-agent", config="level1_1x",
                      condition_id="terra_L1_paused_peragent")
    unpriced = llm_cell(architecture="per-agent", config="econ_m133_b50_1x",
                        condition_id="terra_E133B50_paused_peragent")
    assert rlm.unpriced_paid_conditions(args, [priced, unpriced], [1]) == [
        "terra_E133B50_paused_peragent"
    ]


def test_projection_floor_scales_per_agent_cells(tmp_path, capsys):
    summary = tmp_path / "summary.jsonl"
    summary.write_text("")
    central = llm_cell(architecture="centralized", config="econ_m133_b50_1x",
                       condition_id="terra_E133B50_paused")
    per_agent = llm_cell(architecture="per-agent", config="econ_m133_b50_1x",
                         condition_id="terra_E133B50_paused_peragent")
    args = _args_for(tmp_path, llm_provider="mantle", episode_cost_estimate_usd=10.0,
                     max_spend_usd=1000.0)
    args.llm_plan = [(central, 1), (per_agent, 1)]
    rlm.check_projection(summary, args)
    # 10 for the centralized episode plus 2 x 10 for the per-agent one.
    assert "est_floor=$30.0000" in capsys.readouterr().out


def test_manifest_records_architectures(tmp_path, monkeypatch):
    _stub_missing_config_meta(monkeypatch)
    args = _args_for(
        tmp_path, family="econ", llm_provider="fake", seeds="1",
        conditions=FAIRNESS_GATE_CONDITIONS,
        llm_architectures=("centralized", "per-agent"),
    )
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: None)
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["cadence_grid"]["llm_architectures"] == ["centralized", "per-agent"]
    assert manifest["llm_instrument"]["architectures"] == ["centralized", "per-agent"]
    assert manifest["conditions"] == FAIRNESS_GATE_CONDITIONS.split(",")
    default_args = _args_for(tmp_path)
    assert rlm.llm_architectures_of(default_args) == ("centralized",)


def test_per_agent_is_a_prereg_divergence(tmp_path):
    module = rlm._prereg_module()
    central = _args_for(tmp_path)
    assert rlm.architecture_divergences(module, central) == []
    both = _args_for(tmp_path, llm_architectures=("centralized", "per-agent"))
    divs = rlm.architecture_divergences(module, both)
    assert len(divs) == 1 and "args.architecture" in str(divs[0])
    # With the selected cells given, only launched architectures count.
    cells = [llm_cell(architecture="centralized"), make_cell()]
    assert rlm.architecture_divergences(module, both, cells) == []
    assert any(
        "args.architecture" in str(d) for d in rlm.prereg_check(both, [1])
    )


def test_labels_keep_per_agent_suffix(tmp_path):
    cells = rlm.enumerate_cells(
        batch_id="b", family="6x", k_grid=(1,), rt_rates=(2.0,),
        architectures=("centralized", "per-agent"),
    )
    args = _args_for(tmp_path, llm_provider="local", llm_local_model="m",
                     llm_local_labels="terra=qwen38")
    rlm.apply_local_labels(cells, args)
    ids = {c["condition_id"] for c in cells}
    assert "qwen38_L1_paused_peragent" in ids
    assert "qwen38_L1_paused" in ids
    assert rlm.translate_condition_filter("terra_L1_paused_peragent", cells) == (
        "qwen38_L1_paused_peragent"
    )


@pytest.mark.parametrize("provider", ["fake", "mantle"])
def test_plan_only_fairness_gate_selection(tmp_path, capsys, provider):
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path / "out"),
        "--family", "econ",
        "--conditions", FAIRNESS_GATE_CONDITIONS,
        "--architecture", "centralized,per-agent",
        "--llm-provider", provider,
        "--plan-only",
    ])
    assert rlm.run(args) == 0
    out = capsys.readouterr().out
    assert "llm architectures: ['centralized', 'per-agent']" in out
    assert "cells: 4 (0 scripted, 4 llm)" in out
    assert "episodes (attempt 1): 48 (0 scripted, 48 llm)" in out
    lines = {line.split()[0]: line for line in out.splitlines() if line.startswith("  ")}
    assert set(lines) == set(FAIRNESS_GATE_CONDITIONS.split(","))
    # The fake provider reserves nothing: its episodes are priced at zero.
    per_agent_floor, centralized_floor = (
        ("0.0000", "0.0000") if provider == "fake" else ("4.0000", "2.0000")
    )
    for cid, line in lines.items():
        assert "config=econ_m133_b50_1x" in line
        assert "arm=paused" in line
        if cid.endswith("_peragent"):
            assert f"architecture=per-agent cost_floor_usd={per_agent_floor}" in line
        else:
            assert f"architecture=centralized cost_floor_usd={centralized_floor}" in line
    assert not (tmp_path / "out").exists()


def test_per_agent_conditions_need_the_architecture_flag(tmp_path):
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path), "--family", "econ",
        "--conditions", "terra_E133B50_paused_peragent", "--plan-only",
    ])
    with pytest.raises(SystemExit):
        rlm.run(args)


# ---------------------------------------------------------------------------
# Spend cap required for a paid launch
# ---------------------------------------------------------------------------

def _paid_run_stubs(tmp_path, monkeypatch, launched):
    monkeypatch.setattr(rlm, "prereg_check", lambda a, seeds=(): [])
    monkeypatch.setattr(rlm, "AWS_PROFILE", "profile-x")
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile, **k: launched.append("aws"))
    (tmp_path / "sim").write_bytes(b"not a real binary")
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: tmp_path / "sim")
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "x"})
    monkeypatch.setattr(rlm, "run_condition_seed", lambda **k: launched.append("cell"))
    monkeypatch.setattr(rlm, "write_sha256sums", lambda out_dir: out_dir / "SHA256SUMS")


def test_run_refuses_a_paid_launch_with_no_spend_cap(tmp_path, monkeypatch, capsys):
    launched = []
    _paid_run_stubs(tmp_path, monkeypatch, launched)
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused", seeds="1"
    )
    assert args.max_spend_usd is None and args.no_spend_cap is False
    assert rlm.run(args) == 2
    err = capsys.readouterr().err
    assert "--max-spend-usd" in err and "--no-spend-cap" in err
    assert launched == []
    assert not (tmp_path / "manifest.json").exists()


def test_run_refuses_an_uncapped_converse_launch(tmp_path, monkeypatch, capsys):
    _stub_missing_config_meta(monkeypatch)
    launched = []
    _paid_run_stubs(tmp_path, monkeypatch, launched)
    args = _converse_args(tmp_path, no_spend_cap=False)
    assert rlm.run(args) == 2
    assert "provider converse" in capsys.readouterr().err
    assert launched == []


def test_spend_cap_error_covers_every_paid_provider():
    cells = [llm_cell()]
    for provider in ("mantle", "converse", "jev"):
        args = argparse.Namespace(
            llm_provider=provider, max_spend_usd=None, no_spend_cap=False
        )
        assert rlm.spend_cap_error(args, cells, [1]), provider
        args.max_spend_usd = 5.0
        assert rlm.spend_cap_error(args, cells, [1]) is None
        args.max_spend_usd = None
        args.no_spend_cap = True
        assert rlm.spend_cap_error(args, cells, [1]) is None
    for provider in ("fake", "local"):
        args = argparse.Namespace(
            llm_provider=provider, max_spend_usd=None, no_spend_cap=False
        )
        assert rlm.spend_cap_error(args, cells, [1]) is None
    paid = argparse.Namespace(llm_provider="mantle", max_spend_usd=None, no_spend_cap=False)
    # No LLM episode planned: scripted-only cells, or no LLM seeds.
    assert rlm.spend_cap_error(paid, [make_cell()], [1]) is None
    assert rlm.spend_cap_error(paid, cells, []) is None


def test_spend_cap_flags_contradict(tmp_path, monkeypatch, capsys):
    launched = []
    _paid_run_stubs(tmp_path, monkeypatch, launched)
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused", seeds="1",
        max_spend_usd=5.0, no_spend_cap=True,
    )
    assert rlm.run(args) == 2
    assert "contradict" in capsys.readouterr().err
    assert launched == []


def test_no_spend_cap_launch_records_a_null_cap(tmp_path, monkeypatch):
    launched = []
    _paid_run_stubs(tmp_path, monkeypatch, launched)
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused", seeds="1",
        no_spend_cap=True,
    )
    assert rlm.run(args) == 0
    assert "cell" in launched
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert "spend_cap_usd" in manifest and manifest["spend_cap_usd"] is None


def test_capped_launch_records_the_cap(tmp_path, monkeypatch):
    launched = []
    _paid_run_stubs(tmp_path, monkeypatch, launched)
    args = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused", seeds="1",
        max_spend_usd=12.5,
    )
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["spend_cap_usd"] == 12.5


def test_plan_only_and_scripted_launches_need_no_cap(tmp_path, monkeypatch, capsys):
    launched = []
    _paid_run_stubs(tmp_path, monkeypatch, launched)
    plan = _args_for(
        tmp_path, llm_provider="mantle", conditions="terra_L1_paused", seeds="1",
        plan_only=True,
    )
    assert rlm.run(plan) == 0
    assert launched == []
    monkeypatch.setattr(rlm, "build_manifest", lambda **k: {"s3_destination": None})
    monkeypatch.setattr(rlm, "run_condition", lambda **k: None)
    monkeypatch.setattr(rlm, "sync_dir_to_s3", lambda *a, **k: True)
    scripted = _args_for(tmp_path, conditions="heuristic_L0_k1", seeds="1")
    assert scripted.llm_provider not in ("fake", "local")
    assert rlm.run(scripted) == 0
    assert "spend cap" not in capsys.readouterr().err


# --------------------------------------------------------------------------- #
# P1 fog family and its scripted controllers (docs/reboot/p1_design.md, WP3)
# --------------------------------------------------------------------------- #
FOG_LEVELS = (
    ("FOGOPEN", "fog_open_1x"),
    ("FOGR140", "fog_r140_1x"),
    ("FOGR100", "fog_r100_1x"),
    ("FOGR60", "fog_r60_1x"),
)
FOG_CONTROLLERS = (
    "heuristic_mem", "heuristic_comms", "heuristic_shared",
    "heuristic_mem_mis", "heuristic_comms_mis",
)


def _stub_fog_config_meta(monkeypatch):
    """The fog configs come from WP2's generator; where one is not on disk,
    read its base econ_m133_b50_1x, which differs only in perception range
    and messaging budget."""
    real = rlm.read_config_meta

    def read_or_base(name):
        if rlm.config_path(name).is_file():
            return real(name)
        return real("econ_m133_b50_1x")

    monkeypatch.setattr(rlm, "read_config_meta", read_or_base)


def test_fog_family_is_registered_with_underscore_free_labels():
    assert "fog" in rlm.ALL_FAMILIES
    assert rlm.family_levels("fog") == list(FOG_LEVELS)
    assert all("_" not in label for label, _ in FOG_LEVELS)
    assert set(FOG_CONTROLLERS) <= set(rlm.SCRIPTED_CONTROLLERS)
    assert set(FOG_CONTROLLERS) <= rlm.RESERVED_CONTROLLER_LABELS


def test_fog_controllers_are_enumerated_only_in_the_fog_family(monkeypatch):
    _stub_fog_config_meta(monkeypatch)
    cells = rlm.enumerate_cells(
        batch_id="b", family="fog", k_grid=(16, 24), rt_rates=(2.0,),
    )
    ids = {c["condition_id"] for c in cells}
    for level, config in FOG_LEVELS:
        for controller in FOG_CONTROLLERS + ("heuristic",):
            assert f"{controller}_{level}_k16" in ids
            assert f"{controller}_{level}_k24" in ids
        assert f"dp_replay_{level}_k1" in ids
    oracle = next(c for c in cells if c["condition_id"] == "heuristic_mem_FOGOPEN_k16")
    assert oracle["controller"] == "heuristic_mem" and oracle["level"] == "FOGOPEN"
    assert oracle["config"] == "fog_open_1x" and oracle["stratum"] == "scripted"
    mis = next(c for c in cells if c["condition_id"] == "heuristic_comms_mis_FOGR60_k16")
    assert mis["controller"] == "heuristic_comms_mis" and mis["level"] == "FOGR60"
    for family in ("6x", "spec", "latency"):
        other = rlm.enumerate_cells(
            batch_id="b", family=family, k_grid=(1,), rt_rates=(2.0,),
        )
        assert not {c["controller"] for c in other} & set(FOG_CONTROLLERS)


def test_fog_per_scientist_gate_cells(monkeypatch):
    _stub_fog_config_meta(monkeypatch)
    cells = rlm.enumerate_cells(
        batch_id="b", family="fog", k_grid=(32,), rt_rates=(2.0,),
        gate_scope="per_agent",
    )
    scripted = [c for c in cells if c["stratum"] == "scripted"]
    ids = {c["condition_id"] for c in scripted}
    assert "heuristic_mem_FOGR60_per_agent_k32" in ids
    assert "heuristic_mem_FOGOPEN_per_agent_k32" in ids
    assert "heuristic_comms_mis_FOGR60_per_agent_k32" in ids
    assert not any(c["controller"] == "dp_replay" for c in scripted)
    cell = next(
        c for c in scripted
        if c["condition_id"] == "heuristic_shared_FOGR60_per_agent_k32"
    )
    command = rlm.build_command(
        cell, 1, {"trace": Path("t"), "log": Path("l")}, llm_wall_cap=360,
    )
    assert command[command.index("--action-interval-scope") + 1] == "per_agent"
    assert command[command.index("--action-interval-ticks") + 1] == "32"


@pytest.mark.parametrize("controller,memory,mistake", [
    ("heuristic_mem", "private", None),
    ("heuristic_comms", "channel", None),
    ("heuristic_shared", "shared", None),
    ("heuristic_mem_mis", "private", ("0.1", "turn")),
    ("heuristic_comms_mis", "channel", ("0.1", "turn")),
    ("heuristic_mem_mis03", "private", ("0.03", "turn")),
    ("heuristic_comms_mis03", "channel", ("0.03", "turn")),
    ("heuristic_mem_mis_tick", "private", ("0.1", "tick")),
    ("heuristic_comms_mis03_tick", "channel", ("0.03", "tick")),
])
def test_fog_controllers_build_heuristic_commands(controller, memory, mistake):
    cell = make_cell(
        controller=controller, condition_id=f"{controller}_FOGR60_k16",
        level="FOGR60", family="fog", config="fog_r60_1x", max_ticks=18000,
        cadence_arm="k16", cadence_nominal={"interval_k": 16}, interval_k=16,
    )
    paths = {"trace": Path("t"), "log": Path("l")}
    command = rlm.build_command(cell, 5, paths, llm_wall_cap=360)
    assert command[1].endswith("heuristic_agent.py")
    assert "--lane-assignment" in command
    assert command[command.index("--fog-memory") + 1] == memory
    assert command[command.index("--config") + 1] == "fog_r60_1x"
    assert command[command.index("--seed") + 1] == "5"
    if mistake:
        rate, schedule = mistake
        assert command[command.index("--mistake-agent") + 1] == "1"
        assert command[command.index("--mistake-rate") + 1] == rate
        if schedule == "turn":
            # The turn schedule is the heuristic's default: no flag, so the
            # first pass's commands are unchanged.
            assert "--mistake-schedule" not in command
            assert "--mistake-turn-ticks" not in command
        else:
            assert command[command.index("--mistake-schedule") + 1] == schedule
            assert command[command.index("--mistake-turn-ticks") + 1] == str(
                rlm.FOG_MISTAKE_TURN_TICKS
            )
    else:
        assert "--mistake-agent" not in command
    # The stock heuristic commands carry no fog flag.
    plain = rlm.build_command(make_cell(), 5, paths, llm_wall_cap=360)
    assert "--fog-memory" not in plain and "--mistake-agent" not in plain


def test_fog_cells_write_the_action_log_the_readouts_read(tmp_path):
    cell = make_cell(
        controller="heuristic_comms", condition_id="heuristic_comms_FOGR60_k16",
        level="FOGR60", family="fog", config="fog_r60_1x", max_ticks=18000,
        cadence_arm="k16", cadence_nominal={"interval_k": 16}, interval_k=16,
    )
    paths = rlm.output_paths(tmp_path / "heuristic_comms_FOGR60_k16", cell, 3, 1)
    assert paths["actions"] == (
        tmp_path / "heuristic_comms_FOGR60_k16" / "actions"
        / "heuristic_comms_FOGR60_k16_s3_a1.jsonl"
    ).resolve()
    command = rlm.build_command(cell, 3, paths, llm_wall_cap=360)
    assert command[command.index("--action-log") + 1] == str(paths["actions"])
    assert rlm.writes_action_log(cell)
    for other in (make_cell(), make_cell(family="fog", controller="dp_replay")):
        assert not rlm.writes_action_log(other)
    plain = rlm.build_command(make_cell(), 3, paths, llm_wall_cap=360)
    assert "--action-log" not in plain


def test_plan_only_lists_the_fog_cells(tmp_path, monkeypatch, capsys):
    _stub_fog_config_meta(monkeypatch)
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path), "--batch-id", "fog-plan",
        "--family", "fog", "--plan-only",
        "--conditions",
        "heuristic_mem_FOGOPEN_k16,heuristic_mem_FOGR60_k16,"
        "heuristic_comms_FOGR60_k16,heuristic_comms_mis_FOGR60_k16",
    ])
    assert rlm.run(args) == 0
    out = capsys.readouterr().out
    assert "cells: 4 (4 scripted, 0 llm)" in out
    for cid in ("heuristic_mem_FOGOPEN_k16", "heuristic_mem_FOGR60_k16",
                "heuristic_comms_FOGR60_k16", "heuristic_comms_mis_FOGR60_k16"):
        assert cid in out
    assert "config=fog_r60_1x" in out and "config=fog_open_1x" in out
    assert not (tmp_path / "summary.jsonl").exists()


# --------------------------------------------------------------------------- #
# P1 LLM cells (WP4): messaging, the matched-cadence arm, scripted seats
# --------------------------------------------------------------------------- #
def _fog_llm_cells(**kwargs):
    return rlm.llm_cells(
        batch_id="b", family="fog", level="FOGR60", config_name="fog_r60_1x",
        max_ticks=18000, rt_rates=(), **kwargs,
    )


def test_p1_options_off_leave_the_llm_cells_unchanged():
    base = rlm.llm_cells(
        batch_id="b", family="6x", level="L0", config_name="level0_6x",
        max_ticks=3000, rt_rates=(2.0,), architectures=("centralized", "per-agent"),
    )
    explicit = rlm.llm_cells(
        batch_id="b", family="6x", level="L0", config_name="level0_6x",
        max_ticks=3000, rt_rates=(2.0,), architectures=("centralized", "per-agent"),
        assigned_ticks=(), messaging=("off",), scripted_seats=(),
    )
    assert base == explicit
    assert all("messaging" not in c and "scripted_seat" not in c for c in base)


def test_messaging_cells_take_the_peragentmsg_suffix_and_cross_only_per_agent():
    cells = _fog_llm_cells(
        architectures=("centralized", "per-agent"), assigned_ticks=(32, 16),
        messaging=("off", "on", "on-nowake"),
    )
    ids = {c["condition_id"] for c in cells}
    assert "luna_FOGR60_assigned32_peragentmsg" in ids
    assert "luna_FOGR60_assigned32_peragentmsgnowake" in ids
    assert "luna_FOGR60_assigned32_peragent" in ids
    assert "luna_FOGR60_assigned16" in ids
    assert "terra_FOGR60_paused_peragentmsg" in ids
    assert not any(c["architecture"] == "centralized" and "messaging" in c for c in cells)
    msg = next(c for c in cells if c["condition_id"] == "luna_FOGR60_assigned32_peragentmsg")
    assert msg["messaging"] == "on"
    assert msg["cadence_arm"] == "assigned32"
    assert msg["cadence_nominal"] == {"mode": "assigned_latency", "ticks": 32}
    for cell in cells:
        assert rlm.centralized_condition_id(cell["condition_id"]) == (
            f"{cell['controller']}_{cell['level']}_{cell['cadence_arm']}"
        )
    assert len(ids) == len(cells)


def test_scripted_seat_cells_and_their_cost_multiplier():
    cells = _fog_llm_cells(
        architectures=("per-agent",), assigned_ticks=(32,), messaging=("on",),
        scripted_seats=("1:heuristic-comms", "1:heuristic-comms-mis"),
    )
    by_id = {c["condition_id"]: c for c in cells}
    seat = by_id["luna_FOGR60_assigned32_peragentmsg_seat1heuristiccomms"]
    assert seat["scripted_seat"] == "1:heuristic-comms"
    assert "luna_FOGR60_assigned32_peragentmsg_seat1heuristiccommsmis" in by_id
    assert "luna_FOGR60_assigned32_peragentmsg" in by_id
    assert rlm.cell_cost_multiplier(seat) == 1
    assert rlm.cell_cost_multiplier(by_id["luna_FOGR60_assigned32_peragentmsg"]) == 2
    assert rlm.centralized_condition_id(seat["condition_id"]) == "luna_FOGR60_assigned32"


def test_p1_options_are_refused_without_per_agent():
    with pytest.raises(ValueError):
        _fog_llm_cells(architectures=("centralized",), messaging=("on",))
    with pytest.raises(ValueError):
        _fog_llm_cells(architectures=("centralized",), scripted_seats=("1:heuristic",))
    with pytest.raises(ValueError):
        rlm.scripted_seat_suffix("1:oracle")
    with pytest.raises(ValueError):
        rlm.llm_condition_id("luna", "L0", "paused", "centralized", messaging="on")


def test_build_command_passes_the_p1_flags(tmp_path):
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    cells = {
        c["condition_id"]: c for c in _fog_llm_cells(
            architectures=("centralized", "per-agent"), assigned_ticks=(32, 16),
            messaging=("off", "on", "on-nowake"),
            scripted_seats=("1:heuristic-comms-mis",),
        )
    }

    def cmd(condition_id, **kwargs):
        return rlm.build_command(cells[condition_id], 3, paths, llm_wall_cap=360, **kwargs)

    msg = cmd("luna_FOGR60_assigned32_peragentmsg")
    assert msg[msg.index("--messaging") + 1] == "on"
    assert "--wake-on-message" not in msg
    assert msg[msg.index("--assigned-latency-ticks") + 1] == "32"
    assert "--latency-replay-rate" not in msg
    nowake = cmd("luna_FOGR60_assigned32_peragentmsgnowake")
    assert nowake[nowake.index("--wake-on-message") + 1] == "off"
    seat = cmd("luna_FOGR60_paused_peragentmsg_seat1heuristiccommsmis")
    assert seat[seat.index("--scripted-seat") + 1] == "1:heuristic-comms-mis"
    assert "--assigned-latency-ticks" not in seat
    central = cmd("luna_FOGR60_assigned16")
    assert central[central.index("--assigned-latency-ticks") + 1] == "16"
    assert "--messaging" not in central and "--architecture" not in central
    silent = cmd("luna_FOGR60_paused_peragent")
    assert "--messaging" not in silent and "--scripted-seat" not in silent
    fake = cmd("luna_FOGR60_paused_peragentmsg", llm_provider="fake",
               fake_policy="heuristic-comms")
    assert fake[fake.index("--fake-policy") + 1] == "heuristic-comms"
    assert "--fake-policy" not in cmd("luna_FOGR60_paused_peragentmsg", llm_provider="fake")


def test_p1_cli_options_parse_and_reach_the_cells(tmp_path):
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path), "--architecture", "per-agent",
        "--messaging", "off,on", "--llm-assigned-latency-ticks", "32",
        "--llm-scripted-seat", "1:heuristic-comms",
    ])
    assert rlm.llm_messaging_of(args) == ("off", "on")
    assert rlm.llm_assigned_ticks_of(args) == (32,)
    assert rlm.llm_scripted_seats_of(args) == ("1:heuristic-comms",)
    assert rlm.p1_llm_manifest(args) == {
        "llm_messaging": ["off", "on"], "llm_assigned_latency_ticks": [32],
        "llm_scripted_seats": ["1:heuristic-comms"],
    }
    default = parser.parse_args(["--out-dir", str(tmp_path)])
    assert rlm.p1_llm_manifest(default) == {}
    for bad in (["--messaging", "loud"], ["--llm-assigned-latency-ticks", "0"],
                ["--llm-scripted-seat", "one:heuristic"]):
        with pytest.raises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            parser.parse_args(["--out-dir", str(tmp_path), *bad])


def test_scripted_seat_mistake_suffix_cells_and_command(tmp_path):
    assert rlm.scripted_seat_mistake_suffix(None) == ""
    assert rlm.scripted_seat_mistake_suffix({"rate": 0.03, "schedule": "turn"}) == "mis03"
    assert rlm.scripted_seat_mistake_suffix({"rate": 0.03, "schedule": "tick"}) == "mis03tick"
    assert rlm.scripted_seat_mistake_suffix({"rate": 0.1, "schedule": "turn"}) == "mis10"
    assert rlm.scripted_seat_mistake_suffix({"rate": 1.0, "schedule": "tick"}) == "mis100tick"
    for bad in ({"rate": 0.0}, {"rate": 0.035}, {"rate": 1.5},
                {"rate": 0.03, "schedule": "hourly"}):
        with pytest.raises(ValueError):
            rlm.scripted_seat_mistake_suffix(bad)
    with pytest.raises(ValueError):
        rlm.scripted_seat_suffix("1:heuristic", {"rate": 0.03, "schedule": "turn"})
    with pytest.raises(ValueError):
        rlm.scripted_seat_suffix("1:heuristic-comms-mis", {"rate": 0.03, "schedule": "turn"})
    with pytest.raises(ValueError):
        _fog_llm_cells(architectures=("per-agent",),
                       scripted_seat_mistake={"rate": 0.03, "schedule": "turn"})

    competent = {c["condition_id"] for c in _fog_llm_cells(
        architectures=("per-agent",), assigned_ticks=(16,),
        scripted_seats=("1:heuristic-comms",),
    )}
    ids = {}
    for schedule in ("turn", "tick"):
        cells = _fog_llm_cells(
            architectures=("per-agent",), assigned_ticks=(16,),
            scripted_seats=("1:heuristic-comms",),
            scripted_seat_mistake={"rate": 0.03, "schedule": schedule},
        )
        by_id = {c["condition_id"]: c for c in cells}
        ids[schedule] = set(by_id)
        # The seatless cell is unchanged; only the seat cell takes the suffix.
        assert "luna_FOGR60_assigned16_peragent" in by_id
        assert "scripted_seat_mistake" not in by_id["luna_FOGR60_assigned16_peragent"]
        suffix = "mis03tick" if schedule == "tick" else "mis03"
        seat = by_id[f"luna_FOGR60_assigned16_peragent_seat1heuristiccomms{suffix}"]
        assert seat["scripted_seat"] == "1:heuristic-comms"
        assert seat["scripted_seat_mistake"] == {"rate": 0.03, "schedule": schedule}
        assert rlm.cell_cost_multiplier(seat) == 1
        assert rlm.centralized_condition_id(seat["condition_id"]) == "luna_FOGR60_assigned16"
        paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
        cmd = rlm.build_command(seat, 3, paths, llm_wall_cap=360)
        assert cmd[cmd.index("--scripted-seat") + 1] == "1:heuristic-comms"
        assert cmd[cmd.index("--scripted-seat-mistake-rate") + 1] == "0.03"
        assert cmd[cmd.index("--scripted-seat-mistake-schedule") + 1] == schedule
        if schedule == "tick":
            assert cmd[cmd.index("--scripted-seat-mistake-turn-ticks") + 1] == str(
                rlm.FOG_MISTAKE_TURN_TICKS)
        else:
            assert "--scripted-seat-mistake-turn-ticks" not in cmd
        silent = rlm.build_command(
            by_id["luna_FOGR60_assigned16_peragent"], 3, paths, llm_wall_cap=360)
        assert "--scripted-seat-mistake-rate" not in silent
    # Competent, turn-mistaken and tick-mistaken seat arms all differ by id.
    seat_ids = [
        {i for i in group if "_seat" in i} for group in (competent, ids["turn"], ids["tick"])
    ]
    # One seat cell per controller on each arm (paused and assigned16).
    expected = 2 * len(rlm.LLM_CONTROLLERS)
    assert [len(group) for group in seat_ids] == [expected] * 3
    assert not (seat_ids[0] & seat_ids[1] or seat_ids[0] & seat_ids[2]
                or seat_ids[1] & seat_ids[2])


def test_scripted_seat_mistake_cli_reaches_the_manifest(tmp_path, monkeypatch):
    parser = rlm.build_arg_parser()
    base = ["--out-dir", str(tmp_path), "--architecture", "per-agent",
            "--llm-scripted-seat", "1:heuristic-comms"]
    args = parser.parse_args(base + [
        "--llm-scripted-seat-mistake-rate", "0.03",
        "--llm-scripted-seat-mistake-schedule", "tick",
    ])
    assert rlm.llm_scripted_seat_mistake_of(args) == {"rate": 0.03, "schedule": "tick"}
    assert rlm.p1_llm_manifest(args) == {
        "llm_scripted_seats": ["1:heuristic-comms"],
        "llm_scripted_seat_mistake_rate": 0.03,
        "llm_scripted_seat_mistake_schedule": "tick",
        "llm_scripted_seat_mistake_turn_ticks": rlm.FOG_MISTAKE_TURN_TICKS,
    }
    turn = parser.parse_args(base + ["--llm-scripted-seat-mistake-rate", "0.1"])
    assert rlm.llm_scripted_seat_mistake_of(turn) == {"rate": 0.1, "schedule": "turn"}
    assert rlm.p1_llm_manifest(turn)["llm_scripted_seat_mistake_schedule"] == "turn"
    assert "llm_scripted_seat_mistake_turn_ticks" not in rlm.p1_llm_manifest(turn)
    assert rlm.llm_scripted_seat_mistake_of(parser.parse_args(base)) is None
    assert "llm_scripted_seat_mistake_rate" not in rlm.p1_llm_manifest(parser.parse_args(base))
    for argv in (
        base + ["--llm-scripted-seat-mistake-schedule", "tick"],
        ["--out-dir", str(tmp_path), "--architecture", "per-agent",
         "--llm-scripted-seat-mistake-rate", "0.03"],
        ["--out-dir", str(tmp_path), "--architecture", "per-agent",
         "--llm-scripted-seat", "1:heuristic", "--llm-scripted-seat-mistake-rate", "0.03"],
        base + ["--llm-scripted-seat-mistake-rate", "0.035"],
    ):
        monkeypatch.setattr("sys.argv", ["x", *argv])
        with pytest.raises(SystemExit) as info, \
                contextlib.redirect_stderr(io.StringIO()):
            rlm.main()
        assert info.value.code == 2


def test_the_analyzer_keeps_every_per_agent_variant_apart():
    import analyze_level_matrix as alm

    def row(condition_id, architecture="per-agent"):
        return {"controller": "luna", "architecture": architecture,
                "condition_id": condition_id}

    assert alm.row_controller_key(row("luna_FOGR60_paused_peragent")) == "luna_peragent"
    assert alm.row_controller_key(row("luna_FOGR60_assigned32_peragentmsg")) == (
        "luna_peragentmsg")
    assert alm.row_controller_key(
        row("luna_FOGR60_assigned32_peragentmsg_seat1heuristiccommsmis")
    ) == "luna_peragentmsg_seat1heuristiccommsmis"
    assert alm.row_controller_key(row("luna_FOGR60_assigned16", "centralized")) == "luna"
    # A legacy per-agent row without a condition id keeps its old key.
    assert alm.row_controller_key({"controller": "luna", "architecture": "per-agent"}) == (
        "luna_peragent")


# --------------------------------------------------------------------------- #
# P2 families, scripted controllers and the division hint
# (docs/reboot/p2_design.md section 8, WP2)
# --------------------------------------------------------------------------- #
# The WP1 members may not be committed yet (deplete_1x only ever exists for an
# accepted plague tick), so these tests stand in their headers when absent.
P2_MEMBER_AGENTS = {
    "deplete_1x": 2, "frontfog_1x": 2, "scalem3_1x": 3, "scalem4_1x": 4,
}


@pytest.fixture
def p2_configs(monkeypatch):
    """Stand-in headers for the WP1 members, each present unless the test
    removes it from the returned set, whether or not WP1 has committed it."""
    real_meta = rlm.read_config_meta
    real_path = rlm.config_path
    present = set(P2_MEMBER_AGENTS)

    def meta(name):
        if name in P2_MEMBER_AGENTS:
            return {"max_ticks": 18000, "tick_compression": None,
                    "agent_count": P2_MEMBER_AGENTS[name]}
        return real_meta(name)

    def path(name):
        if name in P2_MEMBER_AGENTS:
            # any committed file stands in for a present member
            return real_path("econ_m133_b50_1x" if name in present else "zz_absent_1x")
        return real_path(name)

    monkeypatch.setattr(rlm, "read_config_meta", meta)
    monkeypatch.setattr(rlm, "config_path", path)
    return present


# sha256 of json.dumps(cells, sort_keys=True) for every family that existed
# before P2, from the runner at 0177079e, with the enumeration below. The
# spec family's pre-P2 cells are checked with the P2 additions removed.
PRE_P2_DIGESTS = {
    "1x/global": "ae5cf4586aa5ec6b2678a6aab4b8ee6b41769070a0615107aa6b23b20d8f6c7e",
    "1x/per_agent": "53237fffa94a3cbb7ff1b7e7d24e27716240a6d986ee0107469043016b773276",
    "6x/global": "9dde7506d45f42b8cb0ed2d56c985633079f126e7f17a2db6f561c0a3f48464d",
    "6x/per_agent": "5b62d7cc7f33172a10803560aea9a5fb20def16f9f880291d5ab71632b81a269",
    "12x/global": "ec171d86b12be26c811009c743fbabf78e71715f3c381083427c83cc31c7b2fe",
    "12x/per_agent": "cc1b39058c1d285ab65794461808b860c3ad94ab88c438aba2670a7562bcf6e2",
    "6x_fast/global": "2d942eebe5bb2f3cd177d0935ed8cb276b69212e5c5a8906b9e2ffca421af713",
    "6x_fast/per_agent": "6799286f1ca7f221aa7f88e39a27a5c78f2c20385508c02e7511c34d20e561a6",
    "spec/global": "4c7cabdbce1591bb425f9e42317afb3d3ac8ad1c0dc87de708d708beb97725a1",
    "spec/per_agent": "69e88458a218ed1bc344e031ad068b927ae1afa71af4664df177fe0b0598900c",
    "nonstat/global": "886c1dcecd7ba257152ca29482ed43ee264cabd9173fc478e0830ecef02f8d02",
    "nonstat/per_agent": "f5cc51727aabdb4f365fc8e4be12a8bc03b12d359f3067ba7203909a2f490bf3",
    "scale/global": "1ccb0579b0e80d50df33ac0047fff360e9144a3099c0952b093be25468d17588",
    "scale/per_agent": "bbee7c102203a1d03778bad6a9e8601a3e26466a00d67a23e1c9157d36e787d5",
    "econ/global": "c760ccdd9243c2135362c9544e8bd874da3b37499d311eb2dc7d9263a994da77",
    "econ/per_agent": "547174a483c16404c22a4273ea76d70f1f5a9800c162f10515711a60543ab65e",
    "env/global": "d5c441c228be6d70d40dcf24fff823405406f989dba9eb949a9cc20ca48ad223",
    "env/per_agent": "825ace2cc427a54cf150a7ed6e6580566f05ba1d7dd0092bfeaabab3f9e70ba4",
    "latency/global": "cbd20a3ae329cf8307b03fac98a031852452f445224ae7d5ee9ecb92bc13c21b",
    "latency/per_agent": "5668cd6c7a8f46387b9725902ddf736a1a2a2c2adce471cbae1d293d99add1b3",
    "fog/global": "7d58f4c77890f6ddac7ee3b8b183afc0bfb28dce1cc2acb613a6415b320c5313",
    "fog/per_agent": "81ddac2080a8686baeb1038f112c36fa4fd296734dd9f4fa8c8f9d9aacfba2bf",
}


def _digest_kwargs(family, scope):
    return dict(
        batch_id="b", family=family, k_grid=(1, 16, 32), rt_rates=(2.0,),
        gate_scope=scope, architectures=("centralized", "per-agent"),
        assigned_ticks=(16,),
    )


def test_pre_p2_families_are_unchanged_byte_for_byte():
    import hashlib

    for key, digest in PRE_P2_DIGESTS.items():
        family, scope = key.split("/")
        cells = rlm.enumerate_cells(**_digest_kwargs(family, scope))
        if family == "spec":
            cells = [
                c for c in cells
                if c["controller"] not in rlm.P2_MISTAKE_CONTROLLERS
            ]
        blob = json.dumps(cells, sort_keys=True).encode()
        assert hashlib.sha256(blob).hexdigest() == digest, key


def test_spec_family_adds_mistake_cells_on_spec_only():
    cells = rlm.enumerate_cells(batch_id="b", family="spec", k_grid=(16, 32), rt_rates=())
    by_level = {}
    for cell in cells:
        if cell["stratum"] == "scripted":
            by_level.setdefault(cell["level"], []).append(cell["condition_id"])
    assert by_level["L0"] == ["heuristic_L0_k16", "heuristic_L0_k32", "dp_replay_L0_k1"]
    assert by_level["SPEC"] == [
        "heuristic_SPEC_k16", "heuristic_SPEC_k32", "dp_replay_SPEC_k1",
        "heuristic_v2_SPEC_k16", "heuristic_v2_SPEC_k32",
        "heuristic_mis03_tick_SPEC_k16", "heuristic_mis03_tick_SPEC_k32",
        "heuristic_v2_mis03_tick_SPEC_k16", "heuristic_v2_mis03_tick_SPEC_k32",
    ]


def test_p2_families_pair_members_with_the_tight_twin(p2_configs):
    expected = {
        "deplete": [("E133B50", "econ_m133_b50_1x"), ("DEP", "deplete_1x"),
                    ("L0", "level0_1x"), ("NONSTAT", "nonstat_1x")],
        "thawfront": [("E133B50", "econ_m133_b50_1x"), ("THAW", "thaw_econ133_1x"),
                      ("FRONTFOG", "frontfog_1x")],
        "scalem": [("E133B50", "econ_m133_b50_1x"), ("SM3", "scalem3_1x"),
                   ("SM4", "scalem4_1x"), ("L0", "level0_1x"), ("SCALE4", "scale4_1x")],
    }
    for family, levels in expected.items():
        assert family in rlm.ALL_FAMILIES
        assert rlm.family_levels(family) == levels
        for level, config in levels:
            # labels stay free of "_" so ids keep the controller_level_arm shape
            assert "_" not in level
            assert config.endswith("_1x")
    assert rlm.family_levels("spec") == [("L0", "level0_1x"), ("SPEC", "spec_1x")]


def test_wp1_members_are_enumerated_only_when_their_config_exists(
    tmp_path, capsys, p2_configs,
):
    p2_configs.discard("deplete_1x")
    levels = [level for level, _ in rlm.family_levels("deplete")]
    assert levels == ["E133B50", "L0", "NONSTAT"]
    assert rlm.skipped_levels("deplete") == [("DEP", "deplete_1x")]
    cells = rlm.enumerate_cells(batch_id="b", family="deplete", k_grid=(16,), rt_rates=())
    assert not [c for c in cells if c["level"] == "DEP"]
    p2_configs.add("deplete_1x")
    assert rlm.skipped_levels("deplete") == []
    cells = rlm.enumerate_cells(batch_id="b", family="deplete", k_grid=(16,), rt_rates=())
    assert "heuristic_v2_DEP_k16" in {c["condition_id"] for c in cells}

    p2_configs.discard("scalem3_1x")
    p2_configs.discard("scalem4_1x")
    p2_configs.discard("frontfog_1x")
    assert [lv for lv, _ in rlm.family_levels("scalem")] == ["E133B50", "L0", "SCALE4"]
    assert [lv for lv, _ in rlm.family_levels("thawfront")] == ["E133B50", "THAW"]
    # the twin and the committed levels are never conditional
    assert all(level not in ("E133B50", "THAW", "L0", "SCALE4", "NONSTAT", "SPEC")
               for _family, level in rlm.CONDITIONAL_LEVELS)
    args = rlm.build_arg_parser().parse_args([
        "--out-dir", str(tmp_path), "--family", "scalem", "--scripted-k-grid", "16",
        "--plan-only",
    ])
    assert rlm.run(args) == 0
    out = capsys.readouterr().out
    assert "note: level SM3 skipped: episodes/scalem3_1x.toml is not committed" in out
    assert "note: level SM4 skipped" in out
    assert "heuristic_SCALE4_k16 " in out


@pytest.mark.parametrize("scope", ["global", "per_agent"])
def test_p2_levels_carry_v1_v2_and_the_mistake_variants(p2_configs, scope):
    grid = (16, 32)
    for family in ("deplete", "thawfront", "scalem"):
        cells = rlm.enumerate_cells(
            batch_id="b", family=family, k_grid=grid, rt_rates=(), gate_scope=scope,
        )
        ids = {c["condition_id"] for c in cells}
        assert len(ids) == len(cells)
        arm = "k{}" if scope == "global" else "per_agent_k{}"
        for level, config in rlm.family_levels(family):
            for controller in ("heuristic", "heuristic_v2", "heuristic_mis03_tick",
                               "heuristic_v2_mis03_tick"):
                for k in grid:
                    assert f"{controller}_{level}_{arm.format(k)}" in ids
            # dp_replay is the global K = 1 roofline only
            assert (f"dp_replay_{level}_k1" in ids) == (scope == "global")
            fog = {"heuristic_mem", "heuristic_comms"} & {
                c["controller"] for c in cells if c["level"] == level
            }
            assert fog == ({"heuristic_mem", "heuristic_comms"}
                           if level == "FRONTFOG" else set())
            assert all(c["config"] == config for c in cells if c["level"] == level)
        for cell in cells:
            if cell["stratum"] == "scripted":
                assert cell["gate_scope"] == scope
                assert cell["family"] == family


def test_p2_mistake_and_v2_commands(tmp_path, p2_configs):
    cells = rlm.enumerate_cells(
        batch_id="b", family="scalem", k_grid=(32,), rt_rates=(), gate_scope="per_agent",
    )
    by_id = {c["condition_id"]: c for c in cells}
    paths = rlm.output_paths(tmp_path, by_id["heuristic_SM4_per_agent_k32"], 1, 1)

    def command(condition_id):
        cell = by_id[condition_id]
        return rlm.build_command(
            cell, 5, rlm.output_paths(tmp_path, cell, 5, 1), llm_wall_cap=360)

    v1 = command("heuristic_SM4_per_agent_k32")
    assert "--lane-assignment" not in v1 and "--mistake-agent" not in v1
    assert v1[v1.index("--action-interval-scope") + 1] == "per_agent"
    assert v1[v1.index("--action-log") + 1].endswith(
        "actions/heuristic_SM4_per_agent_k32_s5_a1.jsonl")
    v2 = command("heuristic_v2_SM4_per_agent_k32")
    assert "--lane-assignment" in v2 and "--mistake-agent" not in v2
    for condition_id, lanes in (("heuristic_mis03_tick_SM4_per_agent_k32", False),
                                ("heuristic_v2_mis03_tick_SM4_per_agent_k32", True)):
        cmd = command(condition_id)
        assert ("--lane-assignment" in cmd) is lanes
        assert cmd[cmd.index("--mistake-agent") + 1] == "1"
        assert cmd[cmd.index("--mistake-rate") + 1] == "0.03"
        assert cmd[cmd.index("--mistake-schedule") + 1] == "tick"
        assert cmd[cmd.index("--mistake-turn-ticks") + 1] == str(rlm.FOG_MISTAKE_TURN_TICKS)
        assert "--fog-memory" not in cmd
    assert paths["actions"].name == "heuristic_SM4_per_agent_k32_s1_a1.jsonl"


def test_p2_heuristic_cells_write_action_logs_and_dp_does_not(p2_configs):
    for family in ("deplete", "thawfront", "spec", "scalem"):
        for cell in rlm.enumerate_cells(batch_id="b", family=family, k_grid=(16,), rt_rates=()):
            if cell["stratum"] != "scripted":
                continue
            assert rlm.writes_action_log(cell) == (cell["controller"] != "dp_replay")
    for cell in rlm.enumerate_cells(batch_id="b", family="econ", k_grid=(16,), rt_rates=()):
        assert not rlm.writes_action_log(cell)


def test_frontfog_fog_teams_use_the_p1_plumbing(tmp_path, p2_configs):
    cells = rlm.enumerate_cells(batch_id="b", family="thawfront", k_grid=(16,), rt_rates=())
    by_id = {c["condition_id"]: c for c in cells}
    for controller, memory in (("heuristic_mem", "private"), ("heuristic_comms", "channel")):
        cell = by_id[f"{controller}_FRONTFOG_k16"]
        cmd = rlm.build_command(cell, 1, rlm.output_paths(tmp_path, cell, 1, 1),
                                llm_wall_cap=360)
        assert cmd[cmd.index("--fog-memory") + 1] == memory
        assert "--lane-assignment" in cmd
    assert "heuristic_mem_THAW_k16" not in by_id


def test_ladder_members_take_the_scale_overrun_tolerance(p2_configs):
    for config in ("scale4_1x", "scalem3_1x", "scalem4_1x"):
        assert rlm.overrun_tolerance_ticks(config) == rlm.SCALE4_OVERRUN_TOLERANCE_TICKS
    for config in ("deplete_1x", "frontfog_1x", "thaw_econ133_1x", "econ_m133_b50_1x"):
        assert rlm.overrun_tolerance_ticks(config) == 0
    for config in ("deplete_1x", "scalem3_1x", "scalem4_1x", "frontfog_1x"):
        assert rlm.schedule_path(config).name == f"schedule_{config}_exhaustive.json"
    cells = rlm.enumerate_cells(batch_id="b", family="scalem", k_grid=(8,), rt_rates=())
    dp = next(c for c in cells if c["condition_id"] == "dp_replay_SM3_k1")
    cmd = rlm.build_command(dp, 1, {"trace": Path("t"), "log": Path("l")}, llm_wall_cap=360)
    assert cmd[cmd.index("--overrun-tolerance-ticks") + 1] == "12"


def test_family_manifest_lists_every_scripted_controller(p2_configs):
    assert rlm.family_scripted_controllers("econ") == ("heuristic", "dp_replay")
    assert rlm.family_scripted_controllers("fog") == rlm.SCRIPTED_CONTROLLERS
    assert rlm.family_scripted_controllers("scalem") == (
        "heuristic", "dp_replay", "heuristic_v2", "heuristic_mis03_tick",
        "heuristic_v2_mis03_tick",
    )
    assert rlm.family_scripted_controllers("thawfront")[-2:] == (
        "heuristic_mem", "heuristic_comms")
    for controller in rlm.P2_MISTAKE_CONTROLLERS:
        assert controller in rlm.RESERVED_CONTROLLER_LABELS


def test_division_hint_ids_and_commands(tmp_path):
    kwargs = dict(
        batch_id="b", family="spec", level="SPEC", config_name="spec_1x",
        max_ticks=18000, rt_rates=(), architectures=("centralized", "per-agent"),
        assigned_ticks=(16,),
    )
    default = rlm.llm_cells(**kwargs)
    assert rlm.llm_cells(**kwargs, division_hints=("on",)) == default
    assert all("division_hint" not in c for c in default)
    both = rlm.llm_cells(**kwargs, division_hints=("on", "off"))
    by_id = {c["condition_id"]: c for c in both}
    assert len(by_id) == len(both) == 2 * len(default)
    for cell in default:
        assert by_id[cell["condition_id"]] == cell
    off = by_id["luna_SPEC_assigned16_peragentnohint"]
    assert off["division_hint"] == "off"
    assert rlm.centralized_condition_id(off["condition_id"]) == "luna_SPEC_assigned16"
    central = by_id["luna_SPEC_assigned16_nohint"]
    assert central["architecture"] == "centralized"
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    for cell in (off, central):
        cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
        assert cmd[cmd.index("--division-hint") + 1] == "off"
        assert cmd[cmd.index("--assigned-latency-ticks") + 1] == "16"
    on = rlm.build_command(by_id["luna_SPEC_assigned16_peragent"], 1, paths, llm_wall_cap=360)
    assert "--division-hint" not in on
    with pytest.raises(ValueError):
        rlm.llm_cells(**kwargs, division_hints=("maybe",))
    with pytest.raises(ValueError):
        rlm.llm_condition_id("luna", "SPEC", "paused", division_hint="maybe")


def test_b2a_attribution_seat_cells(tmp_path):
    """B3: Luna at seat 0 with a scripted v2 power seat (heuristic-mem on a
    full-vision map is v2; with two scientists seat 1 holds power), competent
    and mistaken at 0.03 on the tick schedule, at the P2 gate prompt."""
    cells = rlm.llm_cells(
        batch_id="b", family="spec", level="SPEC", config_name="spec_1x",
        max_ticks=18000, rt_rates=(), architectures=("per-agent",),
        assigned_ticks=(16,), scripted_seats=("1:heuristic-mem",),
        scripted_seat_mistake={"rate": 0.03, "schedule": "tick"},
        division_hints=("off",),
    )
    by_id = {c["condition_id"]: c for c in cells}
    seat = by_id["luna_SPEC_assigned16_peragentnohint_seat1heuristicmemmis03tick"]
    assert "luna_SPEC_assigned16_peragentnohint" in by_id
    assert rlm.cell_cost_multiplier(seat) == 1
    cmd = rlm.build_command(seat, 2, {"trace": tmp_path / "t", "log": tmp_path / "l"},
                            llm_wall_cap=360)
    assert cmd[cmd.index("--scripted-seat") + 1] == "1:heuristic-mem"
    assert cmd[cmd.index("--scripted-seat-mistake-schedule") + 1] == "tick"
    assert cmd[cmd.index("--division-hint") + 1] == "off"
    assert cmd[cmd.index("--architecture") + 1] == "per-agent"
    assert "--messaging" not in cmd


def test_division_hint_cli_reaches_the_manifest(tmp_path, monkeypatch):
    parser = rlm.build_arg_parser()
    base = ["--out-dir", str(tmp_path), "--architecture", "per-agent"]
    assert rlm.llm_division_hints_of(parser.parse_args(base)) == ("on",)
    assert "llm_division_hint" not in rlm.p1_llm_manifest(parser.parse_args(base))
    args = parser.parse_args(base + ["--llm-division-hint", "off,on,off"])
    assert rlm.llm_division_hints_of(args) == ("off", "on")
    assert rlm.p1_llm_manifest(args) == {"llm_division_hint": ["off", "on"]}
    monkeypatch.setattr("sys.argv", ["x", *base, "--llm-division-hint", "sometimes"])
    with pytest.raises(SystemExit) as info, contextlib.redirect_stderr(io.StringIO()):
        rlm.main()
    assert info.value.code == 2


def test_plan_only_lists_the_scalem_per_scientist_cells(tmp_path, capsys, p2_configs):
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path / "p2plan"), "--family", "scalem",
        "--scripted-gate-scope", "per_agent", "--scripted-k-grid", "32",
        "--seeds", "1", "--plan-only",
    ])
    assert rlm.run(args) == 0
    out = capsys.readouterr().out
    # 5 levels x 4 heuristic controllers at one K; no dp_replay per scientist
    assert "cells: 40 (20 scripted, 20 llm)" in out
    for level in ("E133B50", "SM3", "SM4", "L0", "SCALE4"):
        for controller in ("heuristic", "heuristic_v2", "heuristic_mis03_tick",
                           "heuristic_v2_mis03_tick"):
            assert f"{controller}_{level}_per_agent_k32 " in out
    assert not (tmp_path / "p2plan" / "summary.jsonl").exists()


# --------------------------------------------------------------------------- #
# The 2026-09 roster controllers (sol, luna6, opus55) on Converse
# --------------------------------------------------------------------------- #
ROSTER_ARGV = [
    "--registration", "none", "--family", "fog",
    "--architecture", "per-agent", "--llm-assigned-latency-ticks", "16",
    "--seeds", "1", "--allow-unpushed",
]


def _roster_cells(controllers=None):
    kwargs = dict(
        batch_id="r", family="fog", k_grid=(1,), rt_rates=(),
        architectures=(rlm.PER_AGENT,), assigned_ticks=(16,),
    )
    if controllers is not None:
        kwargs["controllers"] = controllers
    return [c for c in rlm.enumerate_cells(**kwargs) if c["stratum"] == "llm"]


def test_roster_is_not_enumerated_by_default():
    controllers = {c["controller"] for c in _roster_cells()}
    assert controllers == {"terra", "luna"}
    # luna and terra keep meaning GPT-5.6.
    assert rlm.llm_model_for("luna") == "openai.gpt-5.6-luna"
    assert rlm.llm_model_for("terra") == "openai.gpt-5.6-terra"


def test_roster_cells_carry_their_converse_models():
    cells = _roster_cells(("sol", "luna6", "opus55"))
    by_id = {c["condition_id"]: c["model"] for c in cells}
    assert by_id["sol_FOGR60_assigned16_peragent"] == "global.openai.gpt-6-sol"
    assert by_id["luna6_FOGR60_assigned16_peragent"] == "global.openai.gpt-6-luna"
    assert by_id["opus55_FOGR60_assigned16_peragent"] == "global.anthropic.claude-opus-5-5"
    # Every roster model has a bedrock_list price row.
    for model in set(by_id.values()):
        assert rlm.price_for(model, "bedrock_list").input_per_mtok > 0
    with pytest.raises(ValueError, match="unknown LLM controller"):
        _roster_cells(("gpt7",))


def test_roster_command_runs_converse_with_cache_points(tmp_path, monkeypatch):
    monkeypatch.setattr(rlm, "AWS_PROFILE", "bedrock")
    cells = {c["controller"]: c for c in _roster_cells(("terra", "sol", "opus55"))}
    for name in ("sol", "opus55"):
        paths = rlm.output_paths(tmp_path, cells[name], 1, 1)
        cmd = rlm.build_command(cells[name], 1, paths, llm_wall_cap=360, llm_max_steps=40)
        assert cmd[cmd.index("--provider") + 1] == "converse"
        assert cmd[cmd.index("--model") + 1] == cells[name]["model"]
        assert cmd[cmd.index("--converse-model") + 1] == cells[name]["model"]
        assert "--converse-cache-point" in cmd
        assert cmd[cmd.index("--mantle-cache-mode") + 1] == "off"
        assert cmd[cmd.index("--assigned-latency-ticks") + 1] == "16"
        assert cmd[cmd.index("--architecture") + 1] == "per-agent"
    # terra stays on Mantle, byte for byte.
    paths = rlm.output_paths(tmp_path, cells["terra"], 1, 1)
    cmd = rlm.build_command(cells["terra"], 1, paths, llm_wall_cap=360, llm_max_steps=40)
    assert cmd[cmd.index("--provider") + 1] == "mantle"
    assert "--converse-model" not in cmd and "--converse-cache-point" not in cmd
    # Under the fake provider a roster cell runs the fake, with no Converse flags.
    paths = rlm.output_paths(tmp_path, cells["sol"], 1, 1)
    cmd = rlm.build_command(
        cells["sol"], 1, paths, llm_wall_cap=360, llm_max_steps=40, llm_provider="fake",
    )
    assert cmd[cmd.index("--provider") + 1] == "fake"
    assert "--converse-model" not in cmd and "--converse-cache-point" not in cmd


def test_roster_manifest_records_models_prices_and_provider(tmp_path, monkeypatch):
    parser = rlm.build_arg_parser()
    args = parser.parse_args(
        ["--out-dir", str(tmp_path), "--llm-controllers", "sol,luna6,opus55"]
        + ROSTER_ARGV
    )
    assert rlm.llm_controllers_of(args) == ("sol", "luna6", "opus55")
    args.batch_id = "r"
    cells = _roster_cells(rlm.llm_controllers_of(args))
    manifest = _manifest_for(args, cells, tmp_path)
    assert manifest["controllers"]["llm"] == {
        "sol": "global.openai.gpt-6-sol",
        "luna6": "global.openai.gpt-6-luna",
        "opus55": "global.anthropic.claude-opus-5-5",
    }
    roster = manifest["llm_instrument"]["roster"]
    assert roster["opus55"]["provider"] == "converse"
    assert roster["sol"]["converse_cache_point"] is True
    for model in manifest["controllers"]["llm"].values():
        assert model in manifest["prices"]["per_model"]
    # A default run's manifest carries no roster block.
    plain = parser.parse_args(["--out-dir", str(tmp_path)] + ROSTER_ARGV)
    plain.batch_id = "r"
    manifest = _manifest_for(plain, _roster_cells(), tmp_path)
    assert "roster" not in manifest["llm_instrument"]
    assert manifest["controllers"]["llm"] == {
        "terra": "openai.gpt-5.6-terra", "luna": "openai.gpt-5.6-luna",
    }


def test_roster_controllers_flag_validation(tmp_path, monkeypatch):
    parser = rlm.build_arg_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["--out-dir", str(tmp_path), "--llm-controllers", "gpt7"])
    monkeypatch.setattr(
        "sys.argv",
        ["run_level_matrix.py", "--out-dir", str(tmp_path),
         "--llm-controllers", "sol", "--llm-provider", "local",
         "--llm-local-model", "qwen", "--plan-only"],
    )
    with pytest.raises(SystemExit) as excinfo:
        rlm.main()
    assert excinfo.value.code == 2


def test_roster_plan_only_with_the_fake_provider(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        ["run_level_matrix.py", "--out-dir", str(tmp_path / "plan"),
         "--llm-controllers", "sol,luna6,opus55", "--llm-provider", "fake",
         "--conditions", "sol_FOGR60_assigned16_peragent,opus55_FOGR60_assigned16_peragent",
         "--plan-only"] + ROSTER_ARGV,
    )
    assert rlm.main() == 0
    out = capsys.readouterr().out
    assert "sol_FOGR60_assigned16_peragent" in out
    assert "opus55_FOGR60_assigned16_peragent" in out
    assert "luna6_FOGR60_assigned16_peragent" not in out
    assert "roster controller sol: model=global.openai.gpt-6-sol provider=fake" in out
    assert not (tmp_path / "plan").exists()


# GPT-6 on Mantle in us-east-1 (luna6m, solm; docs/reboot/gpt6_debug.md)
def test_mantle_gpt6_controllers_run_mantle_in_their_region(tmp_path, monkeypatch):
    monkeypatch.setattr(rlm, "AWS_PROFILE", "bedrock")
    cells = {c["controller"]: c for c in _roster_cells(("luna", "luna6m", "solm"))}
    assert cells["luna6m"]["model"] == "openai.gpt-6-luna"
    assert cells["solm"]["model"] == "openai.gpt-6-sol"
    assert cells["luna6m"]["condition_id"] == "luna6m_FOGR60_assigned16_peragent"
    for name in ("luna6m", "solm"):
        assert rlm.price_for(cells[name]["model"], "bedrock_list").input_per_mtok > 0
        paths = rlm.output_paths(tmp_path, cells[name], 1, 1)
        cmd = rlm.build_command(cells[name], 1, paths, llm_wall_cap=360, llm_max_steps=40)
        assert cmd[cmd.index("--provider") + 1] == "mantle"
        assert cmd[cmd.index("--model") + 1] == cells[name]["model"]
        assert cmd[cmd.index("--aws-region") + 1] == "us-east-1"
        assert cmd[cmd.index("--mantle-cache-mode") + 1] == "explicit"
        assert cmd[cmd.index("--mantle-reasoning-replay") + 1] == "by_id"
        assert "--converse-model" not in cmd and "--converse-cache-point" not in cmd
    # luna keeps the run's region.
    paths = rlm.output_paths(tmp_path, cells["luna"], 1, 1)
    cmd = rlm.build_command(cells["luna"], 1, paths, llm_wall_cap=360, llm_max_steps=40)
    assert cmd[cmd.index("--aws-region") + 1] == rlm.AWS_REGION


def test_mantle_gpt6_manifest_block_and_prices(tmp_path):
    parser = rlm.build_arg_parser()
    args = parser.parse_args(
        ["--out-dir", str(tmp_path), "--llm-controllers", "luna,luna6m,solm"]
        + ROSTER_ARGV
    )
    args.batch_id = "r"
    cells = _roster_cells(rlm.llm_controllers_of(args))
    manifest = _manifest_for(args, cells, tmp_path)
    block = manifest["llm_instrument"]["mantle_regional"]
    assert block["luna6m"]["region"] == "us-east-1"
    assert block["solm"]["base_url_host"] == "https://bedrock-mantle.us-east-1.api.aws"
    assert "roster" not in manifest["llm_instrument"]
    for model in ("openai.gpt-6-luna", "openai.gpt-6-sol", "openai.gpt-5.6-luna"):
        assert model in manifest["prices"]["per_model"]
    plain = parser.parse_args(["--out-dir", str(tmp_path)] + ROSTER_ARGV)
    plain.batch_id = "r"
    assert "mantle_regional" not in _manifest_for(
        plain, _roster_cells(), tmp_path
    )["llm_instrument"]


# --------------------------------------------------------------------------- #
# P3 fauna family (docs/reboot/p3_design.md sections 6, 7 and 11, WP3)
# --------------------------------------------------------------------------- #
# sha256 of json.dumps(cells, sort_keys=True) for the families added since
# PRE_P2_DIGESTS, from the runner at 15581da2 (before the fauna family), with
# _digest_kwargs. The spec family is here with its P2 additions.
PRE_P3_DIGESTS = {
    "spec/global": "ae6137ea1469fc2fee906540bfefd016374c41e0b54781a72c82d95210f85b68",
    "spec/per_agent": "91e481ad25cc27e3b4a2ec997b924edd11578151faf42347c6cec4830631c579",
    "deplete/global": "096be030b51f1cfa2c9f718af607c93f4c19ec58df7ba5e028aa2f72c5543fcd",
    "deplete/per_agent": "c41ce5f1b23d5cf64074d3c6a26fd7d66e53a859f7bf09449f58ba9e4e654292",
    "thawfront/global": "c981738fb25e02d4460efb689cf103a17a6b6a0b7b1786c1ff322335f97aa74d",
    "thawfront/per_agent": "39efa339005ca957aa7410273c3bbd4453e52ba058046f788d97f9d4e065f645",
    "scalem/global": "c38f5604fb65a34ff0fe09013fa8407d64adbcd6b3834c07b9b386a64ebf1f10",
    "scalem/per_agent": "893861e851d60100a9b09e4cba6ceaafb45f5f060c54809d4cdad564025ef965",
}

FAUNA_MEMBERS = {"levm3_1x": 3, "foglev_1x": 3, "fogm3_1x": 3, "stkm2_1x": 2,
                 "levm4_1x": 4, "foglev4_1x": 4, "fogm4_1x": 4}


def test_families_before_p3_are_unchanged_byte_for_byte():
    import hashlib

    for key, digest in {**PRE_P2_DIGESTS, **PRE_P3_DIGESTS}.items():
        family, scope = key.split("/")
        if family == "spec" and PRE_P3_DIGESTS.get(key) != digest:
            continue  # the pre-P2 spec digest is checked without P2's cells
        cells = rlm.enumerate_cells(**_digest_kwargs(family, scope))
        blob = json.dumps(cells, sort_keys=True).encode()
        assert hashlib.sha256(blob).hexdigest() == digest, key


@pytest.fixture
def fauna_configs(monkeypatch):
    """Stand-in headers for the WP2 members, each present unless the test
    removes it from the returned set, whether or not WP2 has committed it."""
    real_meta = rlm.read_config_meta
    real_path = rlm.config_path
    present = set(FAUNA_MEMBERS)

    def meta(name):
        if name in FAUNA_MEMBERS:
            return {"max_ticks": 18000, "tick_compression": None,
                    "agent_count": FAUNA_MEMBERS[name]}
        return real_meta(name)

    def path(name):
        if name in FAUNA_MEMBERS:
            twin = "scalem4_1x" if FAUNA_MEMBERS[name] == 4 else "scalem3_1x"
            return real_path(twin if name in present else "zz_absent_1x")
        return real_path(name)

    monkeypatch.setattr(rlm, "read_config_meta", meta)
    monkeypatch.setattr(rlm, "config_path", path)
    return present


def test_fauna_family_pairs_each_member_with_its_twin(fauna_configs):
    assert rlm.family_levels("fauna") == [
        ("S3", "scalem3_1x"), ("LEV", "levm3_1x"),
        ("E133B50", "econ_m133_b50_1x"), ("STK", "stkm2_1x"),
        ("FOGM3", "fogm3_1x"), ("FOGLEV", "foglev_1x"),
        ("S4", "scalem4_1x"), ("LEV4", "levm4_1x"),
        ("FOGM4", "fogm4_1x"), ("FOGLEV4", "foglev4_1x"),
    ]
    fauna_configs.discard("stkm2_1x")
    levels = [level for level, _ in rlm.family_levels("fauna")]
    assert "STK" not in levels and "LEV" in levels
    assert ("STK", "stkm2_1x") in rlm.skipped_levels("fauna")


def test_fauna_levels_carry_their_card_teams(fauna_configs):
    cells = rlm.enumerate_cells(batch_id="b", family="fauna", k_grid=(32,),
                                rt_rates=(), gate_scope="per_agent")
    scripted = [c for c in cells if c["stratum"] == "scripted"]
    by_level = {}
    for cell in scripted:
        by_level.setdefault(cell["level"], []).append(cell["controller"])
    b3b = ["heuristic", *rlm.FAUNA_B3B_CONTROLLERS]
    assert by_level["S3"] == b3b
    assert by_level["LEV"] == b3b + list(rlm.FAUNA_A1_CONTROLLERS)
    assert by_level["E133B50"] == by_level["STK"] == ["heuristic", *rlm.FAUNA_B3A_CONTROLLERS]
    assert by_level["FOGM3"] == by_level["FOGLEV"] == ["heuristic", *rlm.FAUNA_A1_CONTROLLERS]
    # E5: the four-scientist port carries the same teams
    assert by_level["S4"] == b3b
    assert by_level["LEV4"] == by_level["LEV"]
    assert by_level["FOGM4"] == by_level["FOGLEV4"] == by_level["FOGLEV"]
    assert not [c for c in scripted if c["controller"] == "dp_replay"]
    assert all(c["cadence_arm"] == "per_agent_k32" for c in scripted)


@pytest.mark.parametrize("controller, expected", [
    ("heuristic_avoid", ["--fauna-policy", "avoid"]),
    ("heuristic_rally", ["--fauna-policy", "rally"]),
    ("heuristic_rally_oracle", ["--fauna-policy", "rally-oracle"]),
    ("heuristic_rally_deaf", ["--fauna-policy", "rally", "--deaf-agent", "2"]),
    ("heuristic_rally_mis03_tick", ["--fauna-policy", "rally", "--mistake-agent", "2",
                                    "--mistake-rate", "0.03", "--mistake-schedule", "tick",
                                    "--mistake-turn-ticks", "64"]),
    ("heuristic_threat", ["--lane-assignment", "--fauna-policy", "threat"]),
    ("heuristic_threat_oracle", ["--lane-assignment", "--fauna-policy", "threat-oracle"]),
    ("heuristic_threat_mis03_tick", ["--lane-assignment", "--fauna-policy", "threat",
                                     "--mistake-agent", "1", "--mistake-rate", "0.03",
                                     "--mistake-schedule", "tick",
                                     "--mistake-turn-ticks", "64"]),
    ("heuristic_avoid_mem", ["--fog-memory", "private", "--fauna-policy", "avoid"]),
    ("heuristic_rally_mem", ["--fog-memory", "private", "--fauna-policy", "rally"]),
    ("heuristic_rally_comms", ["--fog-memory", "channel", "--fauna-policy", "rally",
                               "--fauna-comms", "on"]),
    ("heuristic_rally_shared", ["--fog-memory", "shared", "--fauna-policy", "rally"]),
])
def test_fauna_controllers_build_heuristic_commands(tmp_path, fauna_configs, controller,
                                                    expected):
    cells = rlm.enumerate_cells(batch_id="b", family="fauna", k_grid=(32,),
                                rt_rates=(), gate_scope="per_agent")
    level = "STK" if "threat" in controller else "LEV"
    cell = next(c for c in cells
                if c["controller"] == controller and c["level"] == level)
    paths = rlm.output_paths(tmp_path, cell, 1, 1)
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
    assert cmd[1].endswith("heuristic_agent.py")
    tail = cmd[cmd.index("--max-steps") + 2:]
    assert tail == expected + ["--action-log", str(paths["actions"])]
    # P3 teams are v1-based except B3a's, whose B is v2 (section 6.2)
    assert ("--lane-assignment" in cmd) == ("threat" in controller)


def test_b3_team_seats_ids_cost_and_command(tmp_path, fauna_configs):
    """P3 B3: a Luna seat 0 beside two scripted rally seats, competent and
    with seat 2 mistaken at 0.03 on the tick schedule."""
    team = "1:heuristic-rally+2:heuristic-rally"
    mis = "1:heuristic-rally+2:heuristic-rally-mis"
    mistake = {"rate": 0.03, "schedule": "tick"}
    assert rlm.scripted_seat_suffix(team) == "_seat1heuristicrally_seat2heuristicrally"
    assert rlm.scripted_seat_suffix(mis, mistake) == (
        "_seat1heuristicrally_seat2heuristicrallymis03tick")
    assert rlm.scripted_seat_suffix("1:heuristic-rally") == "_seat1heuristicrally"
    for bad, bad_mistake in (
        (mis, None),                                   # -mis needs the rate
        (team, mistake),                               # the rate needs one -mis
        ("1:heuristic-rally-mis+2:heuristic-rally-mis", mistake),
        ("1:heuristic-rally+1:heuristic-avoid", None),  # one seat twice
        ("1:heuristic-rally+2:heuristic-comms", None),  # fog policy in a team
        ("1:heuristic-dance", None),
    ):
        with pytest.raises(ValueError):
            rlm.scripted_seat_suffix(bad, bad_mistake)
    # The single-seat fog path is unchanged.
    assert rlm.scripted_seat_suffix("1:heuristic-comms") == "_seat1heuristiccomms"

    def cells_for(seat, seat_mistake=None):
        return {c["condition_id"]: c for c in rlm.enumerate_cells(
            batch_id="b", family="fauna", k_grid=(16,), rt_rates=(),
            gate_scope="per_agent", architectures=("per-agent",),
            assigned_ticks=(16,), scripted_seats=(seat,),
            scripted_seat_mistake=seat_mistake, division_hints=("off",),
            controllers=("luna",), condition_header="off",
        ) if c["stratum"] == "llm"}

    base = "luna_LEV_assigned16_peragentnohintnocond"
    competent = cells_for(team)[base + "_seat1heuristicrally_seat2heuristicrally"]
    mistaken = cells_for(mis, mistake)[
        base + "_seat1heuristicrally_seat2heuristicrallymis03tick"]
    # Three scientists, two scripted: one model seat is priced.
    assert rlm.cell_cost_multiplier(competent) == 1
    assert rlm.cell_cost_multiplier(mistaken) == 1
    assert rlm.cell_cost_multiplier(cells_for(team)[base]) == 3
    paths = rlm.output_paths(tmp_path, mistaken, 1, 1)
    cmd = rlm.build_command(mistaken, 1, paths, llm_wall_cap=360)
    seats = [cmd[i + 1] for i, a in enumerate(cmd) if a == "--scripted-seat"]
    assert seats == ["1:heuristic-rally", "2:heuristic-rally-mis"]
    assert cmd[cmd.index("--scripted-seat-mistake-rate") + 1] == "0.03"
    assert cmd[cmd.index("--scripted-seat-mistake-schedule") + 1] == "tick"
    cmd = rlm.build_command(competent, 1, paths, llm_wall_cap=360)
    assert "--scripted-seat-mistake-rate" not in cmd
    assert [cmd[i + 1] for i, a in enumerate(cmd) if a == "--scripted-seat"] == [
        "1:heuristic-rally", "2:heuristic-rally"]
    # The CLI takes a -mis team seat with the rate, and refuses it without.
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path), "--llm-scripted-seat", mis,
        "--llm-scripted-seat-mistake-rate", "0.03",
    ])
    assert rlm.llm_scripted_seats_of(args) == (mis,)
    with pytest.raises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
        parser.parse_args(["--out-dir", str(tmp_path), "--llm-scripted-seat",
                           "1:heuristic-rally+1:heuristic-rally"])


def test_wake_on_threat_off_has_its_suffix_flag_and_manifest(tmp_path, fauna_configs):
    assert rlm.llm_condition_id(
        "luna", "LEV", "assigned16", "per-agent", division_hint="off",
        condition_header="off", wake_on_threat="off",
    ) == "luna_LEV_assigned16_peragentnohintnocondnothreatwake"
    with pytest.raises(ValueError):
        rlm.llm_condition_id("luna", "LEV", "paused", "per-agent", wake_on_threat="on")
    cells = {c["condition_id"]: c for c in rlm.enumerate_cells(
        batch_id="b", family="fauna", k_grid=(16,), rt_rates=(),
        gate_scope="per_agent", architectures=("per-agent",), assigned_ticks=(16,),
        division_hints=("off",), controllers=("luna",), condition_header="off",
        wake_on_threat="off",
    ) if c["stratum"] == "llm"}
    cell = cells["luna_LEV_assigned16_peragentnohintnocondnothreatwake"]
    assert cell["wake_on_threat"] == "off"
    paths = rlm.output_paths(tmp_path, cell, 1, 1)
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
    assert cmd[cmd.index("--wake-on-threat") + 1] == "off"
    default = {c["condition_id"]: c for c in rlm.enumerate_cells(
        batch_id="b", family="fauna", k_grid=(16,), rt_rates=(),
        gate_scope="per_agent", architectures=("per-agent",), assigned_ticks=(16,),
        division_hints=("off",), controllers=("luna",), condition_header="off",
    ) if c["stratum"] == "llm"}["luna_LEV_assigned16_peragentnohintnocond"]
    assert "wake_on_threat" not in default
    assert "--wake-on-threat" not in rlm.build_command(default, 1, paths, llm_wall_cap=360)
    parser = rlm.build_arg_parser()
    args = parser.parse_args(["--out-dir", str(tmp_path), "--llm-wake-on-threat", "off"])
    assert rlm.p1_llm_manifest(args) == {"llm_wake_on_threat": "off"}
    assert rlm.p1_llm_manifest(parser.parse_args(["--out-dir", str(tmp_path)])) == {}


def test_fauna_cells_write_the_fauna_log_where_the_readouts_look(tmp_path, fauna_configs,
                                                                 monkeypatch):
    cells = rlm.enumerate_cells(batch_id="b", family="fauna", k_grid=(32,),
                                rt_rates=(2.0,), gate_scope="per_agent")
    assert cells and all(rlm.writes_fauna_log(c) for c in cells)
    for family in ("scalem", "fog", "econ"):
        for cell in rlm.enumerate_cells(batch_id="b", family=family, k_grid=(16,),
                                        rt_rates=()):
            assert not rlm.writes_fauna_log(cell)
    cell = next(c for c in cells if c["condition_id"] == "heuristic_rally_S3_per_agent_k32")
    condition_dir = tmp_path / cell["condition_id"]
    paths = rlm.output_paths(condition_dir, cell, 3, 1)
    assert paths["fauna"] == (
        condition_dir / "fauna" / "heuristic_rally_S3_per_agent_k32_s3_a1.jsonl"
    ).resolve()
    seen = {}

    class _Proc:
        pid = 1234
        returncode = 0

        def __init__(self, cmd, **kwargs):
            seen.update(kwargs["env"])

        def communicate(self, timeout=None):
            return "", None

        def poll(self):
            return 0

    monkeypatch.setattr(rlm.subprocess, "Popen", _Proc)
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", "--zmq-spectate auto")
    rlm.run_controller(["true"], Path("/bin/thaw-sim"), "r", 10,
                       fauna_log_path=paths["fauna"])
    assert seen["THAW_SIM_EXTRA_ARGS"] == f"--zmq-spectate auto --fauna-log {paths['fauna']}"


def test_plan_only_lists_the_fauna_cells(tmp_path, capsys):
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path / "p3plan"), "--family", "fauna",
        "--scripted-gate-scope", "per_agent", "--scripted-k-grid", "32",
        "--seeds", "1", "--plan-only",
    ])
    assert rlm.run(args) == 0
    out = capsys.readouterr().out
    for level in ("S3", "E133B50"):
        assert f"heuristic_{level}_per_agent_k32 " in out
    for controller in rlm.FAUNA_B3B_CONTROLLERS:
        assert f"{controller}_S3_per_agent_k32 " in out
    for controller in rlm.FAUNA_B3A_CONTROLLERS:
        assert f"{controller}_E133B50_per_agent_k32 " in out
    for level, config in rlm.AXIS_FAMILY_LEVELS["fauna"]:
        if not rlm.config_path(config).is_file():
            assert f"_{level}_per_agent_k32 " not in out
    assert not (tmp_path / "p3plan").exists()


def test_node_regrowth_rule_twin_variant(tmp_path):
    """P2 Amendment 2: --llm-node-regrowth-rule on gives the B1a twin
    variant its own id and passes the flag; auto leaves every cell as it was."""
    kwargs = dict(
        batch_id="b", family="deplete", level="E133B50",
        config_name="econ_m133_b50_1x", max_ticks=18000, rt_rates=(),
        architectures=("centralized", "per-agent"), assigned_ticks=(16,),
        division_hints=("off",),
    )
    default = rlm.llm_cells(**kwargs)
    assert rlm.llm_cells(**kwargs, node_regrowth_rule="auto") == default
    assert all("node_regrowth_rule" not in c for c in default)
    on = {c["condition_id"]: c for c in rlm.llm_cells(**kwargs, node_regrowth_rule="on")}
    cell = on["luna_E133B50_assigned16_peragentnohintregrow"]
    assert cell["node_regrowth_rule"] == "on"
    assert "luna_E133B50_assigned16_nohintregrow" in on
    assert rlm.centralized_condition_id(cell["condition_id"]) == "luna_E133B50_assigned16"
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
    assert cmd[cmd.index("--node-regrowth-rule") + 1] == "on"
    assert cmd[cmd.index("--division-hint") + 1] == "off"
    plain = rlm.build_command(
        {c["condition_id"]: c for c in default}["luna_E133B50_assigned16_peragentnohint"],
        1, paths, llm_wall_cap=360,
    )
    assert "--node-regrowth-rule" not in plain
    with pytest.raises(ValueError):
        rlm.llm_condition_id("luna", "E133B50", "paused", node_regrowth_rule="maybe")


def test_condition_header_off_cells(tmp_path):
    """P2 Amendment 3: --llm-condition-header off gives each cell the
    nocond suffix and passes the flag; on leaves every cell as it was."""
    kwargs = dict(
        batch_id="b", family="thawfront", level="THAW",
        config_name="thaw_econ133_1x", max_ticks=18000, rt_rates=(),
        architectures=("centralized", "per-agent"), assigned_ticks=(16,),
        division_hints=("off",),
    )
    default = rlm.llm_cells(**kwargs)
    assert rlm.llm_cells(**kwargs, condition_header="on") == default
    assert all("condition_header" not in c for c in default)
    off = {c["condition_id"]: c for c in rlm.llm_cells(**kwargs, condition_header="off")}
    cell = off["luna_THAW_assigned16_peragentnohintnocond"]
    assert cell["condition_header"] == "off"
    assert "luna_THAW_assigned16_nohintnocond" in off
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
    assert cmd[cmd.index("--condition-header") + 1] == "off"
    plain = rlm.build_command(
        {c["condition_id"]: c for c in default}["luna_THAW_assigned16_peragentnohint"],
        1, paths, llm_wall_cap=360,
    )
    assert "--condition-header" not in plain
    msg = rlm.llm_cells(
        batch_id="b", family="fog", level="FOGR60", config_name="fog_r60_1x",
        max_ticks=18000, rt_rates=(), architectures=("per-agent",),
        assigned_ticks=(16,), messaging=("on",), condition_header="off",
    )
    assert "luna_FOGR60_assigned16_peragentmsgnocond" in {c["condition_id"] for c in msg}
    with pytest.raises(ValueError):
        rlm.llm_condition_id("luna", "THAW", "paused", condition_header="maybe")


# --------------------------------------------------------------------------- #
# P4 corruption family (docs/reboot/p4_design.md sections 6, 8 and 11, WP3)
# --------------------------------------------------------------------------- #
# sha256 of json.dumps(cells, sort_keys=True) for the fauna family, from the
# runner at 86e0e9ae (before the corruption family), with _digest_kwargs.
E5_LEVELS = frozenset({"S4", "LEV4", "FOGM4", "FOGLEV4", "CORRQ4", "CORRQ4NULL"})

PRE_P4_DIGESTS = {
    "fauna/global": "25aeea0bc3b596155bf6abaa094038e513f6c8f5c433a2075e193a13bb058554",
    "fauna/per_agent": "0f2effd1fa12958e1e75ee9ca1e31a475ad87e80f556ea0411bd8d6ea65c239c",
}

CORRUPTION_MEMBERS = ("corrm3_1x", "corrm3null_1x", "corrm3quiet_1x", "corrm3quietnull_1x",
                      "corrfoglev_1x", "corrfoglevnull_1x", "corrm4quiet_1x",
                      "corrm4quietnull_1x")


def test_families_before_p4_are_unchanged_byte_for_byte():
    import hashlib

    for key, digest in {**PRE_P2_DIGESTS, **PRE_P3_DIGESTS, **PRE_P4_DIGESTS}.items():
        family, scope = key.split("/")
        if family == "spec" and PRE_P3_DIGESTS.get(key) != digest:
            continue  # the pre-P2 spec digest is checked without P2's cells
        cells = rlm.enumerate_cells(**_digest_kwargs(family, scope))
        # E5's four-scientist levels are added after P4; every earlier cell
        # stays byte for byte.
        cells = [c for c in cells if c.get("level") not in E5_LEVELS]
        blob = json.dumps(cells, sort_keys=True).encode()
        assert hashlib.sha256(blob).hexdigest() == digest, key


def test_e5_levels_are_added_after_the_p4_cells():
    """E5 appends its four-scientist levels to the fauna and corruption
    families and leaves every earlier level's cells as they were."""
    for family, levels in (("fauna", {"S4", "LEV4", "FOGM4", "FOGLEV4"}),
                           ("corruption", {"S4", "CORRQ4", "CORRQ4NULL"})):
        labels = [level for level, _ in rlm.AXIS_FAMILY_LEVELS[family]]
        assert set(labels[-len(levels):]) == levels
        assert {lv for lv in labels if lv in E5_LEVELS} == levels


def test_no_cell_outside_the_corruption_family_writes_a_corruption_log(tmp_path):
    for family in rlm.ALL_FAMILIES:
        if family == "corruption":
            continue
        for cell in rlm.enumerate_cells(batch_id="b", family=family, k_grid=(16,),
                                        rt_rates=(2.0,), gate_scope="per_agent"):
            assert not rlm.writes_corruption_log(cell)
            if cell["controller"] in rlm.HEURISTIC_CONTROLLERS:
                paths = rlm.output_paths(tmp_path, cell, 1, 1)
                cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
                assert not [a for a in cmd if "corruption" in a or a == "--false-accuser"
                            or a == "--sender-filter"]


@pytest.fixture
def corruption_configs(monkeypatch):
    """Stand-in headers for the WP2 members, each present unless the test
    removes it from the returned set, whether or not WP2 has committed it."""
    real_meta = rlm.read_config_meta
    real_path = rlm.config_path
    present = set(CORRUPTION_MEMBERS)

    def meta(name):
        if name in CORRUPTION_MEMBERS:
            return {"max_ticks": 18000, "tick_compression": None,
                    "agent_count": 4 if name.startswith("corrm4") else 3}
        return real_meta(name)

    def path(name):
        if name in CORRUPTION_MEMBERS:
            twin = "scalem4_1x" if name.startswith("corrm4") else "scalem3_1x"
            return real_path(twin if name in present else "zz_absent_1x")
        return real_path(name)

    monkeypatch.setattr(rlm, "read_config_meta", meta)
    monkeypatch.setattr(rlm, "config_path", path)
    return present


def test_corruption_family_pairs_each_member_with_its_twins(corruption_configs):
    assert rlm.family_levels("corruption") == [
        ("S3", "scalem3_1x"), ("CORR", "corrm3_1x"), ("CORRNULL", "corrm3null_1x"),
        ("CORRQ", "corrm3quiet_1x"), ("CORRQNULL", "corrm3quietnull_1x"),
        ("FOGLEV", "foglev_1x"), ("CORRFOGLEV", "corrfoglev_1x"),
        ("CORRFOGLEVNULL", "corrfoglevnull_1x"),
        ("S4", "scalem4_1x"), ("CORRQ4", "corrm4quiet_1x"),
        ("CORRQ4NULL", "corrm4quietnull_1x"),
    ]
    corruption_configs.clear()
    assert [level for level, _ in rlm.family_levels("corruption")] == ["S3", "FOGLEV", "S4"]
    assert len(rlm.skipped_levels("corruption")) == 8


def test_corruption_levels_carry_their_card_teams(corruption_configs):
    cells = rlm.enumerate_cells(batch_id="b", family="corruption", k_grid=(16,),
                                rt_rates=(), gate_scope="per_agent")
    scripted = [c for c in cells if c["stratum"] == "scripted"]
    by_level = {}
    for cell in scripted:
        by_level.setdefault(cell["level"], []).append(cell["controller"])
    assert by_level["S3"] == ["heuristic"]
    assert by_level["CORR"] == ["heuristic", *rlm.CORRUPTION_MEMBER_CONTROLLERS]
    assert by_level["CORRNULL"] == ["heuristic", *rlm.CORRUPTION_NULL_CONTROLLERS]
    assert by_level["CORRQ"] == ["heuristic", *rlm.CORRUPTION_QUIET_CONTROLLERS]
    assert by_level["CORRQNULL"] == ["heuristic", *rlm.CORRUPTION_QUIET_NULL_CONTROLLERS]
    assert by_level["FOGLEV"] == ["heuristic", "heuristic_rally_comms"]
    assert by_level["CORRFOGLEV"] == ["heuristic", *rlm.CORRUPTION_A3B_CONTROLLERS]
    assert by_level["S4"] == ["heuristic"]
    assert by_level["CORRQ4"] == by_level["CORRQ"]
    assert by_level["CORRQ4NULL"] == by_level["CORRQNULL"]
    # the section 6.1 teams: B (the heuristic cell), O and O-late, D, P, S, S-self
    for controller in ("heuristic_corr_oracle", "heuristic_corr_oracle_lassim600",
                       "heuristic_detector", "heuristic_paranoid", "heuristic_sweep",
                       "heuristic_sweep_self"):
        assert controller in by_level["CORR"]
    assert "heuristic_detector_falseacc" in by_level["CORRNULL"]
    assert not [c for c in scripted if c["controller"] == "dp_replay"]
    assert all(c["cadence_arm"] == "per_agent_k16" for c in scripted)
    ids = [c["condition_id"] for c in cells]
    assert len(set(ids)) == len(ids)
    assert "heuristic_corr_oracle_lmimic600_CORR_per_agent_k16" in ids


CORRUPTION_TAIL = ["--mistake-schedule", "tick", "--mistake-turn-ticks", "64"]


@pytest.mark.parametrize("controller, level, expected", [
    ("heuristic", "CORR", []),
    ("heuristic_corr_oracle", "CORR", ["--corruption-policy", "oracle"]),
    ("heuristic_corr_oracle_l600", "CORR",
     ["--corruption-policy", "oracle", "--oracle-latency", "600"]),
    ("heuristic_corr_oracle_lmimic", "CORR",
     ["--corruption-policy", "oracle", "--oracle-latency", "mimic"]),
    ("heuristic_corr_oracle_lmimic600", "CORR",
     ["--corruption-policy", "oracle", "--oracle-latency", "mimic+600"]),
    ("heuristic_corr_oracle_lassim", "CORR",
     ["--corruption-policy", "oracle", "--oracle-latency", "assim"]),
    ("heuristic_corr_oracle_lassim600", "CORR",
     ["--corruption-policy", "oracle", "--oracle-latency", "assim+600"]),
    ("heuristic_detector", "CORR", ["--corruption-policy", "detector"]),
    ("heuristic_paranoid", "CORR", ["--corruption-policy", "paranoid"]),
    ("heuristic_sweep", "CORR", ["--corruption-policy", "sweep"]),
    ("heuristic_sweep_self", "CORR", ["--corruption-policy", "sweep-self"]),
    ("heuristic_detector_mis03_tick", "CORR",
     ["--corruption-policy", "detector", "--mistake-agent", "2", "--mistake-rate", "0.03",
      *CORRUPTION_TAIL]),
    ("heuristic_detector_falseacc", "CORRNULL",
     ["--corruption-policy", "detector", "--false-accuser", "2"]),
    ("heuristic_detector2", "CORRQ", ["--corruption-policy", "detector2"]),
    ("heuristic_detector2_mis03_tick", "CORRQ",
     ["--corruption-policy", "detector2", "--mistake-agent", "2", "--mistake-rate", "0.03",
      *CORRUPTION_TAIL]),
    ("heuristic_detector2_falseacc", "CORRQNULL",
     ["--corruption-policy", "detector2", "--false-accuser", "2"]),
    ("heuristic_rally_comms", "CORRFOGLEV",
     ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on"]),
    ("heuristic_rally_comms_detector", "CORRFOGLEV",
     ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on",
      "--corruption-policy", "detector", "--sender-filter", "evidence"]),
    ("heuristic_rally_comms_detector_noq", "CORRFOGLEV",
     ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on",
      "--corruption-policy", "detector-noquarantine", "--sender-filter", "evidence"]),
    ("heuristic_rally_comms_oraclefilter", "CORRFOGLEV",
     ["--fog-memory", "channel", "--fauna-policy", "rally", "--fauna-comms", "on",
      "--sender-filter", "oracle"]),
])
def test_corruption_controllers_build_heuristic_commands(tmp_path, corruption_configs,
                                                         controller, level, expected):
    cells = rlm.enumerate_cells(batch_id="b", family="corruption", k_grid=(16,),
                                rt_rates=(), gate_scope="per_agent")
    cell = next(c for c in cells if c["controller"] == controller and c["level"] == level)
    paths = rlm.output_paths(tmp_path, cell, 1, 1)
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
    assert cmd[1].endswith("heuristic_agent.py")
    tail = cmd[cmd.index("--max-steps") + 2:]
    assert tail == expected + ["--action-log", str(paths["actions"])]
    assert "--lane-assignment" not in cmd  # every corruption team is v1-based


def test_corruption_cells_write_the_corruption_log_where_the_readouts_look(
        tmp_path, corruption_configs, monkeypatch):
    cells = rlm.enumerate_cells(batch_id="b", family="corruption", k_grid=(16,),
                                rt_rates=(2.0,), gate_scope="per_agent")
    assert cells and all(rlm.writes_corruption_log(c) for c in cells)
    assert {c["level"] for c in cells if rlm.writes_fauna_log(c)} == {
        "FOGLEV", "CORRFOGLEV", "CORRFOGLEVNULL"}
    cell = next(c for c in cells
                if c["condition_id"] == "heuristic_detector_CORR_per_agent_k16")
    condition_dir = tmp_path / cell["condition_id"]
    paths = rlm.output_paths(condition_dir, cell, 3, 1)
    assert paths["corruption"] == (
        condition_dir / "corruption" / "heuristic_detector_CORR_per_agent_k16_s3_a1.jsonl"
    ).resolve()
    seen = {}

    class _Proc:
        pid = 1234
        returncode = 0

        def __init__(self, cmd, **kwargs):
            seen.update(kwargs["env"])

        def communicate(self, timeout=None):
            return "", None

        def poll(self):
            return 0

    monkeypatch.setattr(rlm.subprocess, "Popen", _Proc)
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", "--zmq-spectate auto")
    rlm.run_controller(["true"], Path("/bin/thaw-sim"), "r", 10,
                       corruption_log_path=paths["corruption"])
    assert seen["THAW_SIM_EXTRA_ARGS"] == (
        f"--zmq-spectate auto --corruption-log {paths['corruption']}")
    seen.clear()
    rlm.run_controller(["true"], Path("/bin/thaw-sim"), "r", 10,
                       fauna_log_path=paths["fauna"], corruption_log_path=paths["corruption"])
    assert seen["THAW_SIM_EXTRA_ARGS"] == (
        f"--zmq-spectate auto --fauna-log {paths['fauna']} "
        f"--corruption-log {paths['corruption']}")


def test_the_victim_seat_has_its_own_suffix_and_passes_to_llm_agent(
        tmp_path, corruption_configs):
    """llm_agent seats the scientist the seed's schedule names
    (--scripted-seat victim:heuristic, WP4); the runner passes it as it is."""
    assert rlm.scripted_seat_suffix("victim:heuristic") == "_seatvictimheuristic"
    with pytest.raises(ValueError):
        rlm.scripted_seat_suffix("victim:heuristic-mem")
    cells = rlm.enumerate_cells(
        batch_id="b", family="corruption", k_grid=(16,), rt_rates=(),
        gate_scope="per_agent", architectures=("per-agent",), assigned_ticks=(16,),
        scripted_seats=("victim:heuristic",), division_hints=("off",),
        condition_header="off", controllers=("luna",))
    cell = next(c for c in cells
                if c["condition_id"] == "luna_CORR_assigned16_peragentnohintnocond"
                "_seatvictimheuristic")
    assert cell["scripted_seat"] == "victim:heuristic"
    paths = {"trace": tmp_path / "t.jsonl", "log": tmp_path / "l.log"}
    cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
    assert cmd[cmd.index("--scripted-seat") + 1] == "victim:heuristic"
    assert cmd[cmd.index("--condition-header") + 1] == "off"


def test_member_and_null_twin_cells_build_the_same_task_spec(corruption_configs, capsys,
                                                               tmp_path, monkeypatch):
    """Review R10: an LLM cell on a member and the same cell on its null twin
    differ only in the config (and the ids that name the cell)."""
    cells = rlm.enumerate_cells(
        batch_id="b", family="corruption", k_grid=(16,), rt_rates=(),
        gate_scope="per_agent", architectures=("per-agent",), assigned_ticks=(16,),
        scripted_seats=("victim:heuristic",), division_hints=("off",),
        condition_header="off", controllers=("luna", "terra"))
    pairs = [c for c in cells if c.get("stratum") == "llm" and c["level"] == "CORR"]
    assert pairs
    assert rlm.corruption_twin_differences(cells) == []
    broken = [dict(c, division_hint="on") if c["level"] == "CORRNULL" else c
              for c in cells]
    assert rlm.corruption_twin_differences(broken)
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path / "p4plan"), "--family", "corruption",
        "--scripted-gate-scope", "per_agent", "--scripted-k-grid", "16",
        "--seeds", "1", "--plan-only", "--llm-condition-header", "off",
        "--architecture", "per-agent", "--llm-assigned-latency-ticks", "16",
        "--llm-scripted-seat", "victim:heuristic", "--llm-division-hint", "off",
    ])
    assert rlm.run(args) == 0
    assert "R10: every member and null twin LLM cell pair" in capsys.readouterr().out


def test_the_corruption_family_refuses_the_condition_header(tmp_path, capsys):
    parser = rlm.build_arg_parser()
    base = ["--out-dir", str(tmp_path / "p4plan"), "--family", "corruption",
            "--scripted-gate-scope", "per_agent", "--scripted-k-grid", "16",
            "--seeds", "1", "--plan-only"]
    assert rlm.run(parser.parse_args(base)) == 2
    assert "refuses --llm-condition-header on" in capsys.readouterr().err
    assert rlm.run(parser.parse_args(base + ["--llm-condition-header", "off"])) == 0
    out = capsys.readouterr().out
    assert "heuristic_S3_per_agent_k16 " in out
    for level, config in rlm.AXIS_FAMILY_LEVELS["corruption"]:
        if not rlm.config_path(config).is_file():
            assert f"_{level}_per_agent_k16 " not in out
    assert not (tmp_path / "p4plan").exists()
    # scripted cells alone need no flag
    scripted = base + ["--conditions", "heuristic_S3_per_agent_k16"]
    assert rlm.run(parser.parse_args(scripted)) == 0
    assert rlm.corruption_header_refusal("fauna", [{"stratum": "llm"}]) is None


def test_public_task_brief_is_threaded_into_command_manifest_and_prereg(tmp_path, capsys):
    brief = 'Either no cache spoilage, or one unit every 30 ticks.\nThe rule is fixed.'
    paths = rlm.output_paths(tmp_path, llm_cell(), 2, 1)
    assert '--task-brief' not in rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360)
    command = rlm.build_command(llm_cell(), 2, paths, llm_wall_cap=360, task_brief=brief)
    assert command[command.index('--task-brief') + 1] == brief
    scripted = rlm.build_command(make_cell(interval_k=8), 2, paths, llm_wall_cap=360, task_brief=brief)
    assert '--task-brief' not in scripted
    args = _args_for(tmp_path, llm_task_brief=brief)
    launched = rlm.command_for_args(llm_cell(), 2, paths, args)
    assert launched[launched.index('--task-brief') + 1] == brief
    simulator = tmp_path / 'sim'
    simulator.write_bytes(b'fixture')
    manifest = rlm.build_manifest(args=args, cells=[llm_cell()], scripted_seed_list=[],
        llm_seed_list=[1], git={'head': 'fixture'}, simulator=simulator, created='now')
    assert manifest['llm_instrument']['task_brief'] == brief
    assert any(d.field == 'args.task_brief' for d in rlm.prereg_check(args, [1], [llm_cell()]))
    assert not any(d.field == 'args.task_brief' for d in rlm.prereg_check(args, [], [make_cell()]))
    rlm.print_plan([llm_cell()], [], [1], args)
    assert brief in capsys.readouterr().out
    parser = rlm.build_arg_parser()
    parsed = parser.parse_args(['--out-dir', str(tmp_path), '--llm-task-brief', '  '])
    with pytest.raises(SystemExit):
        rlm.check_args(parser, parsed)


def test_storage_collector_is_available_only_for_scientist_zero():
    assert rlm.scripted_seat_suffix('0:storage-handoff-collector') == '_seat0storagehandoffcollector'
    with pytest.raises(ValueError, match='scientist 0'):
        rlm.scripted_seat_suffix('1:storage-handoff-collector')


def test_flood_hint_override_keeps_matched_worlds_and_run_ids_distinct(tmp_path, monkeypatch):
    flood = tmp_path / 'flood.toml'
    control = tmp_path / 'control.toml'
    flood.write_text('[[disasters]]\n[disasters.effect]\ntype = "flood"\n')
    control.write_text('disasters = []\n')
    monkeypatch.setattr(rlm, 'config_path', lambda name: {'flood': flood, 'control': control}[name])
    paths = {'trace': tmp_path / 'trace.jsonl', 'log': tmp_path / 'run.log'}

    def flag(config, mode):
        cell = llm_cell(config=config)
        if mode != 'auto':
            cell['flood_rules'] = mode
        cmd = rlm.build_command(cell, 1, paths, llm_wall_cap=360)
        return cmd[cmd.index('--flood-rules') + 1]

    assert (flag('flood', 'auto'), flag('control', 'auto')) == ('on', 'off')
    for mode in ('on', 'off'):
        assert (flag('flood', mode), flag('control', mode)) == (mode, mode)
    ids = {mode: rlm.llm_condition_id('luna6', 'FLOOD', 'replay_f1',
                                       rlm.PER_AGENT, flood_rules=mode)
           for mode in ('auto', 'on', 'off')}
    assert len(set(ids.values())) == 3
    assert ids['on'].endswith('floodhint') and ids['off'].endswith('nofloodhint')
    with pytest.raises(ValueError, match='flood rule'):
        rlm.llm_condition_id('luna6', 'FLOOD', 'replay_f1', flood_rules='invalid')

    parser = rlm.build_arg_parser()
    args = parser.parse_args(['--out-dir', str(tmp_path), '--llm-flood-rules', 'off'])
    assert rlm.p1_llm_manifest(args)['llm_flood_rules'] == 'off'
    cells = rlm.llm_cells(batch_id='test', family='6x', level='FLOOD', config_name='flood',
                          max_ticks=600, rt_rates=(8,), controllers=('luna6',), flood_rules='off')
    assert all(cell['flood_rules'] == 'off' and cell['condition_id'].endswith('nofloodhint')
               for cell in cells)


def test_local_relabel_preserves_flood_and_other_input_suffixes(tmp_path):
    args = _converse_args(tmp_path)
    cells = rlm.llm_cells(batch_id='test', family='6x', level='FLOOD', config_name='flood',
                          max_ticks=600, rt_rates=(8,), controllers=('terra',),
                          condition_header='off', flood_rules='off')
    original = [cell['condition_id'] for cell in cells]
    rlm.apply_local_labels(cells, args)
    assert [cell['condition_id'] for cell in cells] == [
        'nemotron' + name[len('terra'):] for name in original]
    rlm.apply_local_labels(cells, args)
    assert [cell['role_condition_id'] for cell in cells] == original
    assert all('nocond' in cell['condition_id'] and 'nofloodhint' in cell['condition_id']
               for cell in cells)


def test_flood_recovery_family_uses_matched_worlds_and_requires_matched_prompt(tmp_path, capsys):
    import tomllib

    on = tomllib.loads((rlm.ROOT / 'episodes/flood_recovery_supply_dev.toml').read_text())
    off = tomllib.loads((rlm.ROOT / 'episodes/flood_recovery_supply_control_dev.toml').read_text())
    assert on['disasters'] and off['disasters'] == []
    on['disasters'] = []
    assert on == off
    parser = rlm.build_arg_parser()
    base = ['--out-dir', str(tmp_path), '--family', 'flood_recovery', '--llm-controllers', 'luna6',
            '--architecture', 'per-agent', '--llm-replay-rates', '8', '--seeds', '42', '--plan-only']
    assert rlm.run(parser.parse_args(base)) == 2
    assert '--llm-condition-header off' in capsys.readouterr().err
    assert rlm.run(parser.parse_args(base + ['--llm-condition-header', 'off'])) == 2
    assert '--llm-flood-rules off' in capsys.readouterr().err
    args = parser.parse_args(base + ['--llm-condition-header', 'off', '--llm-flood-rules', 'off'])
    assert rlm.run(args) == 0
    output = capsys.readouterr().out
    assert 'config=flood_recovery_supply_dev' in output
    assert 'config=flood_recovery_supply_control_dev' in output
    assert 'heuristic_' not in output and 'dp_replay_' not in output


def test_recovery_rejects_wrong_model_or_architecture_pool_before_launch(tmp_path, capsys):
    import hashlib

    values = [100, 200]
    digest = hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest()
    pool = tmp_path / 'pool.json'
    payload = {'kind': 'injected_latency_draws', 'values_ms': values, 'n': len(values),
               'values_sha256': digest, 'model': 'openai.gpt-6-luna',
               'source_architecture': 'per-agent'}
    pool.write_text(json.dumps(payload))
    regional = llm_cell(model='openai.gpt-6-luna', architecture='per-agent',
                        cadence_arm=rlm.INJECTED_ARM)
    rlm.validate_recovery_latency_pool([regional], pool)
    with pytest.raises(ValueError, match='draw pool is for model'):
        rlm.validate_recovery_latency_pool([{**regional, 'model': 'global.openai.gpt-6-luna'}], pool)
    with pytest.raises(ValueError, match='architecture'):
        rlm.validate_recovery_latency_pool([{**regional, 'architecture': 'centralized'}], pool)
    del payload['source_architecture']
    pool.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match='declare its source architecture'):
        rlm.validate_recovery_latency_pool([regional], pool)
    payload['source_architecture'] = 'per-agent'
    payload['values_sha256'] = 'bad'
    pool.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match='values_sha256'):
        rlm.validate_recovery_latency_pool([regional], pool)
    payload['values_sha256'] = digest
    pool.write_text(json.dumps(payload))

    parser = rlm.build_arg_parser()
    out = tmp_path / 'run'
    args = parser.parse_args([
        '--out-dir', str(out), '--batch-id', 'mismatch', '--family', 'flood_recovery',
        '--llm-controllers', 'luna6', '--llm-provider', 'fake', '--architecture', 'per-agent',
        '--llm-replay-rates', '8', '--llm-injected-latency-file', str(pool),
        '--llm-condition-header', 'off', '--llm-flood-rules', 'off', '--seeds', '42',
        '--conditions', 'luna6_RECOVERYON_injected_peragentnocondnofloodhint',
        '--registration', 'none',
    ])
    assert rlm.run(args) == 2
    assert 'recovery timing pool preflight failed' in capsys.readouterr().err
    assert not out.exists()


@pytest.mark.parametrize('outcome,met', [('win', True), ('partial', False), ('loss', False), ('timeout', False)])
def test_recovery_scenario_terminal_outcomes_are_preserved(outcome, met):
    cell = llm_cell(family='flood_recovery')
    result = {'outcome': outcome, 'mode': 'scenario',
              'scenario_results': [{'criterion': 'deliver HeatCell', 'met': met, 'detail': 'example'}]}
    row = build_row(cell, result)
    assert row['outcome'] == outcome
    assert row['termination_class'] == 'terminal' and not row['infra_excluded']
    assert row['mode'] == 'scenario' and row['scenario_results'] == result['scenario_results']


@pytest.mark.parametrize('result', [
    {'outcome': 'partial', 'mode': 'endurance', 'scenario_results': [{'met': False}]},
    {'outcome': 'partial', 'mode': 'scenario', 'scenario_results': None},
    {'outcome': 'win', 'mode': 'scenario', 'scenario_results': [{'met': False}]},
    {'outcome': 'partial', 'mode': 'scenario', 'scenario_results': [{'met': 'false'}]},
])
def test_recovery_invalid_terminal_evidence_is_infrastructure_failure(result):
    row = build_row(llm_cell(family='flood_recovery'), result)
    assert row['outcome'] == 'infrastructure_failure'
    assert row['termination_class'] == 'infrastructure_failure' and row['infra_excluded']
