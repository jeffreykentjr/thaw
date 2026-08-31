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
    "tokens_prompt", "tokens_completion", "cost_usd", "plan_divergence",
    "divergence_policy", "overrun_rounds", "max_round_overrun_ticks",
    "divergence_reasons",
    "infra_excluded", "wall_seconds", "served_model", "run_id",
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
        price_in_per_mtok=2.5, price_out_per_mtok=10.0,
    )
    defaults.update(kwargs)
    return rlm.build_summary_row(**defaults)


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
    )
    assert row["tokens_prompt"] == 0
    assert row["tokens_completion"] == 0
    assert row["cost_usd"] == 0.0
    assert row["served_model"] is None


def test_llm_cost_and_served_model():
    cell = llm_cell()
    row = build_row(
        cell, {"outcome": "win", "survival_ticks": 3000},
        tokens_prompt=1_000_000, tokens_completion=1_000_000,
        served_model="openai.gpt-5.6-terra",
    )
    assert row["tokens_prompt"] == 1_000_000
    assert row["cost_usd"] == pytest.approx(2.5 + 10.0)
    assert row["served_model"] == "openai.gpt-5.6-terra"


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
    assert llm == list(range(1, 11))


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
    # Cross-campaign observed cost (4) raises a lower caller estimate (1).
    allowed, committed = rlm.reserve_aggregate_spend(
        ledger, key="phase3:c", estimate=1.0, cap=10.0,
    )
    assert allowed is True
    assert committed == pytest.approx(10.0)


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
