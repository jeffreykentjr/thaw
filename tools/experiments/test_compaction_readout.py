"""Tests for the compaction readout on a synthetic run directory."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import compaction_readout as cr  # noqa: E402


def _turn(step, prompt, cached, write, completion, latency=1000.0, reset=False):
    return {"record_type": "step", "step": step, "model_response": True, "action_name": "gather",
            "tokens_prompt": prompt, "tokens_cached": cached, "tokens_cache_write": write,
            "tokens_completion": completion, "inference_wall_ms": latency, "conversation_reset": reset,
            "tick_after": step * 10}


def _compaction(index, prompt, cached, write, completion, text, failed=False):
    return {"record_type": "step", "step": None, "model_response": True, "action_name": "compaction",
            "agent_id": -1, "compaction_index": index, "compaction_tokens_before": prompt - 800,
            "tokens_prompt": prompt, "tokens_cached": cached, "tokens_cache_write": write,
            "tokens_completion": completion, "inference_wall_ms": 900.0, "summary_text": text,
            "summary_failed": failed, "summary_status": "error" if failed else "completed"}


def _write_run(root: Path, name: str, cond: str, rows: list[dict], row: dict) -> Path:
    run = root / name
    (run / cond / "traces").mkdir(parents=True)
    header = {"record_type": "episode_header", "system_prompt_sha256": "abc", "api_model": "openai.gpt-5.6-terra"}
    trace = run / cond / "traces" / f"{cond}_s0_a1.jsonl"
    trace.write_text("\n".join(json.dumps(r) for r in [header] + rows) + "\n")
    summary = dict(condition_id=cond, seed=0, attempt=1, model="openai.gpt-5.6-terra", outcome="win",
                   survival_fraction=1.0, survival_ticks=len(rows) * 10, compaction_mode="tokens",
                   context_budget_tokens=12000, cost_usd=0.0)
    summary.update(row)
    (run / "summary.jsonl").write_text(json.dumps(summary) + "\n")
    return run


def test_readout_counts_compactions_costs_and_pairs(tmp_path):
    comp_rows = [_turn(0, 4000, 0, 4000, 50), _turn(1, 5300, 4000, 1300, 40),
                 _compaction(1, 6600, 6500, 100, 400, "Plan: keep going."),
                 _turn(2, 3000, 2000, 1000, 40, reset=True), _turn(3, 4300, 3000, 1300, 40)]
    ref_rows = [_turn(0, 4000, 0, 4000, 50), _turn(1, 5300, 4000, 1300, 40),
                _turn(2, 3000, 2000, 1000, 40, reset=True)]
    run = _write_run(tmp_path, "comp", "terra_L1_paused", comp_rows, {"compaction_count": 1})
    ref = _write_run(tmp_path, "ref", "terra_L1_paused", ref_rows,
                     {"compaction_mode": "turns", "mantle_reset_interval": 8, "survival_fraction": 0.5,
                      "outcome": "loss", "survival_ticks": 30})
    report = cr.build_report(run, ref, "bedrock_list")
    ep = report["episodes"][0]
    assert ep["calls"] == 4 and ep["compactions"] == 1 and ep["compaction_summary_failures"] == 0
    assert ep["prompt_tokens_max"] == 6600 and ep["over_pricing_tier"] is False
    assert abs(ep["cached_fraction"] - (4000 + 6500 + 2000 + 3000) / (4000 + 5300 + 6600 + 3000 + 4300)) < 1e-9
    assert ep["cost_usd_trace"] > 0 and abs(ep["cost_per_call_usd"] * 4 - ep["cost_usd_trace"]) < 1e-9
    assert ep["summary_first"] == "Plan: keep going."
    pair = report["pairs"][0]
    assert pair["resets_or_compactions_reference"] == 1 and pair["compactions"] == 1
    assert pair["outcome_reference"] == "loss" and pair["outcome_compaction"] == "win"
    assert pair["cost_ratio"] > 1.0
    bands = report["bands"]["openai.gpt-5.6-terra"]
    assert bands["cached_fraction_band_low"] < bands["cached_fraction_min"]
    assert bands["cost_per_call_usd_limit"] > bands["cost_per_call_usd_max"]
    text = cr.render(report)
    assert "terra_L1_paused" in text and "Proposed bands" in text and "Plan: keep going." in text


def test_readout_flags_failures_and_pricing_tier(tmp_path):
    rows = [_turn(0, 4000, 0, 4000, 50), _compaction(1, 280000, 0, 280000, 0, "Summary unavailable.", failed=True),
            _turn(1, 3000, 0, 3000, 40, reset=True)]
    run = _write_run(tmp_path, "comp", "terra_L1_paused", rows, {"compaction_count": 1})
    ep = cr.build_report(run, None, "bedrock_list")["episodes"][0]
    assert ep["compaction_summary_failures"] == 1 and ep["over_pricing_tier"] is True
    assert "YES" in cr.render(cr.build_report(run, None, "bedrock_list"))
