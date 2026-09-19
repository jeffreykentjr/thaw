"""Tests for the machine-readable preregistration and its invariant checks."""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (str(HERE), str(HERE.parents[1])):
    if p not in sys.path:
        sys.path.insert(0, p)

import prereg  # noqa: E402
from prereg import AMENDMENT1, Divergence, roles_for  # noqa: E402


def test_code_matches_amendment1():
    divergences = prereg.check_code_matches_prereg(AMENDMENT1)
    assert divergences == [], [str(d) for d in divergences]


def test_perturbed_instrument_reports_exactly_that_field():
    perturbed = dataclasses.replace(
        AMENDMENT1,
        instrument=dataclasses.replace(AMENDMENT1.instrument, context_budget_tokens=64000),
    )
    divergences = prereg.check_code_matches_prereg(perturbed)
    assert [d.field for d in divergences] == ["instrument.context_budget_tokens"]
    assert divergences[0].expected == 64000
    assert divergences[0].actual == 120000


def test_perturbed_task_drain_is_detected():
    drains = dict(AMENDMENT1.task.drains)
    drains["L1"] = dataclasses.replace(drains["L1"], power=0.00615)
    perturbed = dataclasses.replace(
        AMENDMENT1, task=dataclasses.replace(AMENDMENT1.task, drains=tuple(drains.items())),
    )
    fields = [d.field for d in prereg.check_code_matches_prereg(perturbed)]
    assert fields == ["task.drains[L1].power"]


def test_perturbed_price_is_detected(monkeypatch):
    """The prereg carries literal prices; perturbing the live table must show."""
    import llm_pricing
    terra = llm_pricing.PRICES["openai.gpt-5.6-terra"]
    perturbed = dataclasses.replace(terra, input_per_mtok=9.9)
    monkeypatch.setitem(prereg.PRICES, "openai.gpt-5.6-terra", perturbed)
    fields = [d.field for d in prereg.check_code_matches_prereg(AMENDMENT1)]
    assert fields == ["prices.openai.gpt-5.6-terra"]


def test_prereg_prices_are_literals_matching_the_documented_table():
    prices = dict(AMENDMENT1.prices)
    assert dict(prices["openai.gpt-5.6-terra"]) == {
        "input_per_mtok": 2.20, "output_per_mtok": 13.20,
        "cache_read_per_mtok": 0.22, "cache_write_per_mtok": 2.75,
    }
    assert dict(prices["openai.gpt-5.6-luna"]) == {
        "input_per_mtok": 0.22, "output_per_mtok": 1.32,
        "cache_read_per_mtok": 0.022, "cache_write_per_mtok": 0.275,
    }


def test_perturbed_schema_version_and_tool_counts_are_detected():
    bumped = dataclasses.replace(
        AMENDMENT1, instrument=dataclasses.replace(AMENDMENT1.instrument, schema_version=99, tool_count_replay=9),
    )
    fields = sorted(d.field for d in prereg.check_code_matches_prereg(bumped))
    assert fields == ["instrument.schema_version", "instrument.tool_count_replay"]


def test_args_check_detects_cli_overrides():
    import run_level_matrix as rlm
    parser = rlm.build_arg_parser()
    clean = parser.parse_args(["--out-dir", "x"])
    assert prereg.check_args_match_prereg(AMENDMENT1, clean, llm_seeds=(0, 1, 2)) == []
    diverged = parser.parse_args([
        "--out-dir", "x", "--llm-conversation-mode", "chained", "--llm-cache-mode", "off",
        "--max-spend-usd", "2000", "--llm-context-budget", "50000", "--llm-workers", "2",
    ])
    fields = sorted(d.field for d in prereg.check_args_match_prereg(AMENDMENT1, diverged, llm_seeds=(1, 99)))
    assert fields == [
        "args.cache_mode", "args.compaction", "args.conversation_mode", "args.llm_seeds",
        "args.max_spend_usd", "args.workers",
    ]
    smoke_only = prereg.check_args_match_prereg(AMENDMENT1, clean, llm_seeds=(0,))
    assert smoke_only == []


def test_budget_binding_passes_at_observed_p95_and_fails_on_short_wall_cap():
    assert prereg.budget_binding(AMENDMENT1, p95_latency_s=3.11) == []
    short = dataclasses.replace(
        AMENDMENT1, instrument=dataclasses.replace(AMENDMENT1.instrument, wall_cap_seconds=8000),
    )
    fields = [d.field for d in prereg.budget_binding(short, p95_latency_s=3.11)]
    assert fields == ["budget.wall_cap"]


def test_budget_binding_flags_a_binding_step_cap():
    capped = dataclasses.replace(
        AMENDMENT1, instrument=dataclasses.replace(AMENDMENT1.instrument, llm_max_steps=800),
    )
    fields = [d.field for d in prereg.budget_binding(capped, p95_latency_s=3.11)]
    assert fields == ["budget.step_cap"]
    generous = dataclasses.replace(
        AMENDMENT1, instrument=dataclasses.replace(AMENDMENT1.instrument, llm_max_steps=10000),
    )
    assert prereg.budget_binding(generous, p95_latency_s=3.11) == []


def test_power_floor_passes_for_amendment1_and_fails_at_n5():
    assert prereg.power_floor(AMENDMENT1) == []
    small = dataclasses.replace(
        AMENDMENT1,
        design=dataclasses.replace(
            AMENDMENT1.design,
            primary=dataclasses.replace(AMENDMENT1.design.primary, n=5),
        ),
    )
    fields = [d.field for d in prereg.power_floor(small)]
    assert "power.primary_floor" in fields
    late_look = dataclasses.replace(
        AMENDMENT1,
        design=dataclasses.replace(
            AMENDMENT1.design,
            futility=dataclasses.replace(AMENDMENT1.design.futility, after_n=12),
        ),
    )
    assert [d.field for d in prereg.power_floor(late_look)] == ["power.futility_look"]


def test_manifest_block_is_json_serializable_and_complete():
    block = prereg.as_manifest_block(AMENDMENT1)
    text = json.dumps(block, sort_keys=True)
    assert "reset8_2hz_amendment1" in text
    assert block["instrument"]["conversation_mode"] == "stateless"
    assert block["design"]["campaign_seeds"] == list(range(1, 13))
    assert block["drains"]["L1"]["power"] == 0.007995
    assert block["design"]["episode_cost_estimate_usd"]["terra_L1_replay_f1"] == 118.0


def test_roles_for():
    assert roles_for("terra", "L1")["role"] == "primary"
    assert roles_for("terra", "L1")["n"] == 12
    assert roles_for("luna", "L1")["role"] == "equivalence"
    assert roles_for("luna", "L0")["margin"] == 0.10
    assert roles_for("terra", "L0")["role"] == "descriptive"
    assert roles_for("qwen", "L1")["role"] is None
    assert roles_for(AMENDMENT1, controller="luna", level="L1")["role"] == "equivalence"


def test_divergence_str_names_field_and_location():
    d = Divergence("x.y", 1, 2, "somewhere")
    assert "x.y" in str(d) and "somewhere" in str(d)


def test_cli_reports_clean_tree(capsys):
    assert prereg.main([]) == 0
    assert "matches the preregistration" in capsys.readouterr().out


def test_registered_effort_levels_pass_args_check_and_others_do_not():
    import types
    import run_level_matrix as rlm
    base = dict(llm_conversation_mode="stateless", llm_cache_mode="explicit", llm_reasoning_replay="by_id",
                llm_mechanics_in_system_prompt="on", llm_max_steps=0, llm_wall_cap_seconds=14400,
                llm_rt_rates=(2.0,), max_attempts=2, llm_workers=1, family="1x", pricing="bedrock_list",
                llm_reset_interval=8, max_spend_usd=100.0)
    for level in ("none", "low", "medium", "high"):
        args = types.SimpleNamespace(**base, llm_reasoning_effort=level)
        divs = [d for d in prereg.check_args_match_prereg(prereg.AMENDMENT1, args, [1]) if d.field == "args.reasoning_effort"]
        assert divs == [], (level, divs)
    args = types.SimpleNamespace(**base, llm_reasoning_effort="xhigh")
    assert any(d.field == "args.reasoning_effort" for d in prereg.check_args_match_prereg(prereg.AMENDMENT1, args, [1]))


def test_compaction_windows_are_registered_and_other_budgets_diverge():
    import run_level_matrix as rlm
    parser = rlm.build_arg_parser()
    for argv in (
        [],
        ["--llm-context-budget", "64000"],
        ["--llm-context-budget", "32000"],
        ["--llm-compaction-mode", "turns", "--llm-reset-interval", "8"],
    ):
        args = parser.parse_args(["--out-dir", "x", *argv])
        fields = [d.field for d in prereg.check_args_match_prereg(AMENDMENT1, args, llm_seeds=(1,))]
        assert "args.compaction" not in fields, (argv, fields)
    for argv in (
        ["--llm-context-budget", "50000"],
        ["--llm-compaction-mode", "turns", "--llm-reset-interval", "4"],
    ):
        args = parser.parse_args(["--out-dir", "x", *argv])
        fields = [d.field for d in prereg.check_args_match_prereg(AMENDMENT1, args, llm_seeds=(1,))]
        assert "args.compaction" in fields, (argv, fields)
    assert AMENDMENT1.instrument.compaction_mode == "tokens"
    assert AMENDMENT1.instrument.context_budget_tokens == 120000
    assert AMENDMENT1.instrument.reset_interval is None
    assert AMENDMENT1.analysis.bands_calibrated is True
    assert AMENDMENT1.analysis.cached_fraction_band[0] < 0.977
    assert AMENDMENT1.analysis.cache_writes_per_call_band[1] > 1482
    block = prereg.as_manifest_block(AMENDMENT1)
    windows = block["design"]["ablation"]["windows"]
    assert windows == [
        {"mode": "turns", "budget": 8}, {"mode": "tokens", "budget": 32000},
        {"mode": "tokens", "budget": 64000}, {"mode": "tokens", "budget": 120000},
    ]
    assert block["instrument"]["compaction_mode"] == "tokens"
