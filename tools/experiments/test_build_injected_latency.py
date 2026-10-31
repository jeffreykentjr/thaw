"""Tests for build_injected_latency.py: row filter, pool format, gz traces,
and a check against the committed equivalence-probe replay trace."""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parents[1])):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import build_injected_latency as bil  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
C_REPLAY = REPO / "rebuttal" / "runs" / "instrument_equivalence_v1" / "C_replay"


def _write_trace(path: Path, rows, gz: bool):
    text = "\n".join(json.dumps(r) for r in rows) + "\n"
    if gz:
        with gzip.open(path, "wt", encoding="utf-8") as handle:
            handle.write(text)
    else:
        path.write_text(text)


def _rows(seed, latencies, api_model="openai.gpt-5.6-terra"):
    rows = [{"record_type": "episode_header", "api_model": api_model, "seed": seed}]
    for i, ms in enumerate(latencies):
        rows.append({"record_type": "step", "agent_id": i % 2, "step": i,
                     "inference_wall_ms": ms, "tokens_prompt": 10})
    # Control rows and non-step records must not count.
    rows.append({"record_type": "step", "agent_id": -1, "inference_wall_ms": 99999.0,
                 "action_name": "provider_failure"})
    rows.append({"record_type": "step", "agent_id": 0, "inference_wall_ms": None})
    return rows


def _run_dir(tmp_path, gz=True):
    cond = tmp_path / "run" / "terra_L1_replay_f1" / "traces"
    cond.mkdir(parents=True)
    suffix = ".jsonl.gz" if gz else ".jsonl"
    _write_trace(cond / f"terra_L1_replay_f1_s1_a1{suffix}", _rows(1, [1000.0, 1500.0]), gz)
    # Seed 2 has a retried attempt; only a2 counts.
    _write_trace(cond / f"terra_L1_replay_f1_s2_a1{suffix}", _rows(2, [5.0]), gz)
    _write_trace(cond / f"terra_L1_replay_f1_s2_a2{suffix}", _rows(2, [700.0, 2000.0, 900.0]), gz)
    return tmp_path / "run"


@pytest.mark.parametrize("gz", [True, False])
def test_pool_from_synthetic_traces(tmp_path, gz):
    run_dir = _run_dir(tmp_path, gz=gz)
    out = tmp_path / "pool.json"
    assert bil.main([str(run_dir), "--condition", "terra_L1_replay_f1",
                     "--seeds", "1-2", "--out", str(out)]) == 0
    pool = json.loads(out.read_text())
    assert pool["kind"] == bil.KIND
    assert pool["schema_version"] == 1
    assert pool["model"] == "openai.gpt-5.6-terra"
    assert pool["controller"] == "terra" and pool["level"] == "L1"
    assert pool["seeds"] == [1, 2]
    assert pool["values_ms"] == [700.0, 900.0, 1000.0, 1500.0, 2000.0]
    assert pool["n"] == 5
    assert pool["values_sha256"] == hashlib.sha256(
        json.dumps(pool["values_ms"], separators=(",", ":")).encode()
    ).hexdigest()
    assert pool["stats"]["min_ms"] == 700.0 and pool["stats"]["max_ms"] == 2000.0
    assert {t["seed"]: t["attempt"] for t in pool["source_traces"]} == {1: 1, 2: 2}
    assert all(len(t["sha256"]) == 64 for t in pool["source_traces"])
    assert pool["row_filter"] == bil.ROW_FILTER
    assert "generated_utc" in pool and "source_run_git_sha" in pool


def test_missing_seed_is_an_error(tmp_path):
    run_dir = _run_dir(tmp_path)
    with pytest.raises(SystemExit):
        bil.main([str(run_dir), "--condition", "terra_L1_replay_f1",
                  "--seeds", "1-3", "--out", str(tmp_path / "p.json")])


def test_model_override(tmp_path):
    run_dir = _run_dir(tmp_path)
    out = tmp_path / "pool.json"
    bil.main([str(run_dir), "--condition", "terra_L1_replay_f1", "--seeds", "1",
              "--out", str(out), "--model", "openai.gpt-5.6-fake"])
    assert json.loads(out.read_text())["model"] == "openai.gpt-5.6-fake"


def test_loader_roundtrip(tmp_path):
    sys.path.insert(0, str(REPO / "tools" / "baselines"))
    import llm_agent  # noqa: E402

    run_dir = _run_dir(tmp_path)
    out = tmp_path / "pool.json"
    bil.main([str(run_dir), "--condition", "terra_L1_replay_f1", "--seeds", "1-2",
              "--out", str(out)])
    pool = llm_agent.load_injected_latency(out, "openai.gpt-5.6-terra")
    assert pool["n"] == 5


@pytest.mark.skipif(not C_REPLAY.is_dir(), reason="committed C_replay run not present")
def test_committed_c_replay_pool(tmp_path):
    out = tmp_path / "c_replay_pool.json"
    assert bil.main([str(C_REPLAY), "--condition", "terra_L1_replay_f1",
                     "--seeds", "101", "--out", str(out)]) == 0
    pool = json.loads(out.read_text())
    assert pool["model"] == "openai.gpt-5.6-terra"
    assert pool["n"] > 1000
    assert abs(pool["stats"]["p50_ms"] - 1187.0) / 1187.0 < 0.05


def test_rows_without_record_type_count_as_steps():
    """Matches episode_metrics._is_step: a missing record_type is a step."""
    import build_injected_latency as bil
    rows = [{"record_type": "episode_header", "api_model": "openai.gpt-5.6-terra", "seed": 1},
            {"agent_id": 0, "inference_wall_ms": 500.0, "tokens_prompt": 10},
            {"record_type": "step", "agent_id": 1, "inference_wall_ms": 700.0, "tokens_prompt": 10},
            {"record_type": "control", "agent_id": 1, "inference_wall_ms": 900.0}]
    assert sorted(bil.latencies_from_rows(rows)) == [500.0, 700.0]


def _billed_row(milliseconds, *, agent=0, sampled=False):
    import math
    total = milliseconds / 1000 * 8
    ticks = math.floor(total + 1e-12)
    return {"record_type": "step", "agent_id": agent, "clock_billed": True,
            "served_model": "openai.gpt-6-luna",
            "tokens_prompt": 10, "tokens_completion": 1, "tokens_cached": 0, "tokens_cache_write": 0,
            "latency_advanced_ticks": ticks, "latency_replay_rate": 8,
            "clock_input": {"measured_ms": milliseconds, "applied_ms": milliseconds,
                "added_delay_ms": 0, "rate_hz": 8, "carry_before": 0,
                "carry_after": total - ticks, "charged_ticks": ticks, "sampled": sampled}}


def test_billed_windows_include_unrounded_centralized_compaction_and_zero_tick_calls():
    rows = [_billed_row(0.001), _billed_row(125, agent=-1),
            {"record_type": "step", "agent_id": 0, "clock_billed": False,
             "inference_wall_ms": 900000}]
    assert bil.billed_latencies_from_rows(rows) == [0.001, 125]


@pytest.mark.parametrize("row", [
    {"clock_billed": True}, _billed_row(125, sampled=True),
    {**_billed_row(125), "latency_advanced_ticks": 2},
    *({**_billed_row(125), "clock_billed": value} for value in ("false", 1, None)),
    *({**_billed_row(125), "latency_advanced_ticks": value} for value in (True, 1.0, -1)),
    *({**_billed_row(125), "latency_replay_rate": value}
      for value in (True, float("nan"), float("inf"), 0)),
])
def test_billed_window_pool_refuses_missing_sampled_or_contradictory_input(row):
    with pytest.raises(ValueError):
        bil.billed_latencies_from_rows([row])


def test_billed_pool_binds_model_and_architecture(tmp_path):
    trace = tmp_path / "luna_L1_replay_f1/traces/luna_L1_replay_f1_s1_a1.jsonl"
    trace.parent.mkdir(parents=True)
    _write_trace(trace, [
        {"record_type": "episode_header", "api_model": "openai.gpt-6-luna",
         "architecture": "per-agent"}, _billed_row(125)], gz=False)
    pool = bil.build_pool(tmp_path, "luna_L1_replay_f1", [1], billed_windows=True)
    assert pool["source_architecture"] == "per-agent"
    assert pool["values_ms"] == [125]
    path = tmp_path / "pool.json"
    pool.pop("_per_seed")
    path.write_text(json.dumps(pool))
    from tools.baselines import llm_agent
    assert llm_agent.load_injected_latency(path, "openai.gpt-6-luna",
        expected_architecture="per-agent")["n"] == 1
    with pytest.raises(ValueError, match="architecture"):
        llm_agent.load_injected_latency(path, "openai.gpt-6-luna",
            expected_architecture="centralized")
    with pytest.raises(ValueError, match="models or architectures"):
        bil.build_pool(tmp_path, "luna_L1_replay_f1", [1], model="another-model",
                       billed_windows=True)


@pytest.mark.parametrize("served", [None, "", "openai.gpt-6-sol"])
def test_billed_pool_rejects_missing_or_wrong_summary_model(served):
    row = {**_billed_row(125, agent=-1), "action_name": "compaction", "served_model": served}
    with pytest.raises(ValueError, match="served model"):
        bil.billed_latencies_from_rows([row], "openai.gpt-6-luna")


@pytest.mark.parametrize("failure", [
    {"action_result": "provider_failure"}, {"action_result": "truncated_output_retry"},
    {"summary_failed": True}, {"unbilled_wall_ms": 100},
    {"request_allowance_error": "provider response lacks usable token accounting"},
])
def test_rejected_requests_cannot_be_hidden_behind_earlier_good_latency(failure):
    with pytest.raises(ValueError):
        bil.billed_latencies_from_rows([_billed_row(125), failure], "openai.gpt-6-luna")


@pytest.mark.parametrize("value", [None, True, "10", -1, 1.5])
@pytest.mark.parametrize("key", ["tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write"])
def test_billed_pool_rejects_unusable_token_counts(key, value):
    with pytest.raises(ValueError, match="token accounting"):
        bil.billed_latencies_from_rows([{**_billed_row(125), key: value}])


def test_billed_pool_rejects_absent_or_inconsistent_token_accounting():
    for damage in ({"tokens_prompt": 0}, {"tokens_cached": 8, "tokens_cache_write": 8}):
        with pytest.raises(ValueError, match="token accounting"):
            bil.billed_latencies_from_rows([{**_billed_row(125), **damage}])


@pytest.mark.parametrize("value", [-1, "bad", True, 2])
def test_billed_pool_rejects_inconsistent_reasoning_tokens(value):
    with pytest.raises(ValueError, match="reasoning token"):
        bil.billed_latencies_from_rows([{**_billed_row(125), "reasoning_tokens": value}])
