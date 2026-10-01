"""Offline tests for reconcile_spend.py on synthetic run directories."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.baselines.llm_pricing import LEGACY_FLAT, price_for
from tools.experiments import reconcile_spend as rs

TERRA = "openai.gpt-5.6-terra"
LUNA = "openai.gpt-5.6-luna"


def _write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _row(condition, controller, seed, attempt, prompt, completion, cost, **extra):
    row = {
        "schema_version": 4, "batch_id": "b", "condition_id": condition,
        "controller": controller, "stratum": "llm", "seed": seed,
        "attempt": attempt, "tokens_prompt": prompt,
        "tokens_completion": completion, "cost_usd": cost,
        "served_model": CONTROLLER.get(controller, f"openai.gpt-5.6-{controller}"),
        "run_id": f"b/{condition}/seed-{seed}",
    }
    row.update(extra)
    return row


CONTROLLER = {"terra": TERRA, "luna": LUNA}


def _legacy(prompt, completion):
    return prompt / 1e6 * LEGACY_FLAT.input_per_mtok + completion / 1e6 * LEGACY_FLAT.output_per_mtok


def make_run(tmp_path: Path, *, with_traces=True, ledger=True) -> Path:
    run = tmp_path / "run"
    rows = [
        _row("terra_L1_paused", "terra", 1, 1, 1_000_000, 100_000, _legacy(1_000_000, 100_000)),
        _row("luna_L1_paused", "luna", 1, 1, 2_000_000, 50_000, _legacy(2_000_000, 50_000)),
        {"schema_version": 4, "batch_id": "b", "condition_id": "heuristic_L0_k1",
         "controller": "heuristic", "stratum": "scripted", "seed": 1, "attempt": 1,
         "tokens_prompt": 0, "tokens_completion": 0, "cost_usd": 0.0},
    ]
    _write_jsonl(run / "summary.jsonl", rows)
    if with_traces:
        _write_jsonl(run / "terra_L1_paused" / "traces" / "terra_L1_paused_s1_a1.jsonl", [
            {"record_type": "episode_header", "condition_id": "terra_L1_paused", "seed": 1},
            {"tokens_prompt": 400_000, "tokens_completion": 40_000, "served_model": TERRA},
            {"tokens_prompt": 600_000, "tokens_completion": 60_000, "served_model": TERRA},
        ])
        # Non-canonical file name: found through the header index.
        _write_jsonl(run / "luna_L1_paused" / "traces" / "odd_name_a1.jsonl", [
            {"record_type": "episode_header", "condition_id": "luna_L1_paused", "seed": 1,
             "run_id": "b/luna_L1_paused/seed-1"},
            {"tokens_prompt": 2_000_000, "tokens_completion": 50_000, "served_model": LUNA},
        ])
    if ledger:
        _write_jsonl(run / "spend_ledger.jsonl", [
            {"key": "b:terra_L1_paused:seed=1:attempt=1", "status": "reserved", "reserved_usd": 2.0},
            {"key": "b:terra_L1_paused:seed=1:attempt=1", "status": "settled",
             "actual_usd": _legacy(1_000_000, 100_000)},
            {"key": "b:luna_L1_paused:seed=1:attempt=1", "status": "settled",
             "actual_usd": _legacy(2_000_000, 50_000)},
        ])
    return run


def test_reconcile_clean_run_reproduces_all_bases(tmp_path):
    run = make_run(tmp_path)
    report = rs.reconcile_run(run)
    assert report["mismatch_count"] == 0
    total = report["totals"]
    assert total["episodes"] == 2  # scripted row excluded
    assert total["traces"] == 2
    assert total["row_cost_usd"] == pytest.approx(_legacy(1_000_000, 100_000) + _legacy(2_000_000, 50_000))
    assert total["ledger_usd"] == pytest.approx(total["row_cost_usd"])
    assert total["cost"]["legacy_flat"] == pytest.approx(total["row_cost_usd"])
    terra = price_for(TERRA)
    luna = price_for(LUNA)
    expected_upper = (
        1.0 * terra.input_per_mtok + 0.1 * terra.output_per_mtok
        + 2.0 * luna.input_per_mtok + 0.05 * luna.output_per_mtok
    )
    assert total["cost"]["bedrock_list_upper"] == pytest.approx(expected_upper)
    # No cache fields anywhere: cache-aware equals the upper bound.
    assert total["cost"]["bedrock_list_cache_aware"] == pytest.approx(expected_upper)
    assert set(report["by_condition"]) == {"terra_L1_paused", "luna_L1_paused"}


def test_reconcile_summary_only_run_uses_rows(tmp_path):
    run = make_run(tmp_path, with_traces=False, ledger=False)
    report = rs.reconcile_run(run)
    assert report["mismatch_count"] == 0
    assert report["ledger_path"] is None
    assert report["totals"]["traces"] == 0
    assert all(e["trace_path"] is None for e in report["episodes"])
    assert all(e["ledger_actual_usd"] is None for e in report["episodes"])


def test_reconcile_detects_row_trace_and_ledger_mismatches(tmp_path):
    run = make_run(tmp_path)
    rows = rs.load_jsonl(run / "summary.jsonl")
    rows[0]["cost_usd"] += 1.0  # row disagrees with its own tokens and the ledger
    rows[1]["tokens_prompt"] += 5  # row disagrees with the trace
    _write_jsonl(run / "summary.jsonl", rows)
    report = rs.reconcile_run(run)
    assert report["mismatch_count"] == 2
    terra = next(e for e in report["episodes"] if e["condition_id"] == "terra_L1_paused")
    assert any("recomputed" in m for m in terra["mismatches"])
    assert any("ledger actual" in m for m in terra["mismatches"])
    luna = next(e for e in report["episodes"] if e["condition_id"] == "luna_L1_paused")
    assert any("trace tokens" in m for m in luna["mismatches"])
    assert rs.main([str(run)]) == 1


def test_reconcile_schema5_row_uses_cache_aware_basis(tmp_path):
    run = tmp_path / "run5"
    terra = price_for(TERRA)
    prompt, completion, cached, write = 1_000_000, 100_000, 600_000, 100_000
    cost = (
        0.3 * terra.input_per_mtok + 0.6 * terra.cache_read_per_mtok
        + 0.1 * terra.cache_write_per_mtok + 0.1 * terra.output_per_mtok
    )
    row = _row("terra_L1_paused", "terra", 2, 1, prompt, completion, cost,
               schema_version=5, pricing_basis="bedrock_list",
               tokens_cached=cached, tokens_cache_write=write,
               cost_usd_legacy_flat=_legacy(prompt, completion))
    _write_jsonl(run / "summary.jsonl", [row])
    _write_jsonl(run / "terra_L1_paused" / "traces" / "terra_L1_paused_s2_a1.jsonl", [
        {"record_type": "episode_header", "condition_id": "terra_L1_paused", "seed": 2},
        {"tokens_prompt": prompt, "tokens_completion": completion,
         "tokens_cached": cached, "tokens_cache_write": write, "served_model": TERRA},
    ])
    report = rs.reconcile_run(run)
    assert report["mismatch_count"] == 0
    total = report["totals"]
    assert total["cost"]["bedrock_list_cache_aware"] == pytest.approx(cost)
    assert total["cost"]["bedrock_list_upper"] == pytest.approx(
        1.0 * terra.input_per_mtok + 0.1 * terra.output_per_mtok
    )
    assert total["cost"]["legacy_flat"] == pytest.approx(_legacy(prompt, completion))
    assert total["tokens"]["cached"] == cached


def test_unknown_model_under_bedrock_list_is_a_mismatch(tmp_path):
    run = tmp_path / "run_unknown_model"
    row = _row("nova_L1_paused", "nova", 1, 1, 1_000_000, 0, 999.0,
               schema_version=5, pricing_basis="bedrock_list",
               tokens_cached=0, tokens_cache_write=0, cost_usd_legacy_flat=2.5)
    row["served_model"] = "openai.gpt-5.6-nova"
    _write_jsonl(run / "summary.jsonl", [row])
    report = rs.reconcile_run(run)
    assert report["mismatch_count"] == 1
    assert any("cannot recompute" in m and "nova" in m
               for m in report["episodes"][0]["mismatches"])
    assert rs.main([str(run)]) == 1


def test_unknown_pricing_basis_is_a_mismatch(tmp_path):
    run = tmp_path / "run_unknown_basis"
    row = _row("terra_L1_paused", "terra", 1, 1, 1_000_000, 0, 999.0,
               schema_version=5, pricing_basis="bedrock_lst")
    _write_jsonl(run / "summary.jsonl", [row])
    report = rs.reconcile_run(run)
    assert report["mismatch_count"] == 1
    assert any("unknown pricing_basis" in m for m in report["episodes"][0]["mismatches"])


def test_controller_model_beats_dated_served_model(tmp_path):
    """A dated served-model snapshot id must not make the row unpriceable:
    the controller name resolves to the configured model, as in the runner."""
    run = tmp_path / "run_dated"
    terra = price_for(TERRA)
    row = _row("terra_L1_paused", "terra", 1, 1, 1_000_000, 0, terra.input_per_mtok,
               schema_version=5, pricing_basis="bedrock_list")
    row["served_model"] = "openai.gpt-5.6-terra-2026-08-01"
    _write_jsonl(run / "summary.jsonl", [row])
    report = rs.reconcile_run(run)
    assert report["mismatch_count"] == 0
    assert report["episodes"][0]["model"] == TERRA
    # No controller at all: served_model is the fallback.
    assert rs.resolve_model({"served_model": LUNA}) == LUNA
    assert rs.resolve_model({"controller": "nova", "served_model": "openai.gpt-5.6-nova"}) == "openai.gpt-5.6-nova"
    assert rs.resolve_model({}) == rs.UNKNOWN_MODEL


def test_cli_writes_json_and_markdown(tmp_path, capsys):
    run = make_run(tmp_path)
    out = tmp_path / "out" / "report.json"
    assert rs.main([str(run), "--out-json", str(out), "--markdown"]) == 0
    printed = capsys.readouterr().out
    assert "| condition |" in printed and "TOTAL" in printed
    reports = json.loads(out.read_text())
    assert len(reports) == 1 and reports[0]["mismatch_count"] == 0


def test_resolve_summary_accepts_llm_subdir_and_file(tmp_path):
    run = tmp_path / "campaign"
    _write_jsonl(run / "llm" / "summary.jsonl", [])
    run_dir, summary = rs.resolve_summary(run)
    assert run_dir == (run / "llm").resolve() and summary.name == "summary.jsonl"
    run_dir2, summary2 = rs.resolve_summary(run / "llm" / "summary.jsonl")
    assert (run_dir2, summary2) == (run_dir, summary)
    with pytest.raises(FileNotFoundError):
        rs.resolve_summary(tmp_path / "nothing")
