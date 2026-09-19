"""Offline tests for the local Responses parity probe: it must run the whole
probe list against a Responses-shaped fake and degrade gracefully."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
for p in (str(HERE), str(HERE.parent / "baselines")):
    if p not in sys.path:
        sys.path.insert(0, p)

import probe_local_responses as probe  # noqa: E402
from fake_responses_client import FakeResponsesClient, RoundRobinPolicy  # noqa: E402
from llm_providers import SUMMARY_REQUEST  # noqa: E402


def test_default_trace_is_committed():
    from episode_metrics import resolve_trace
    assert Path(resolve_trace(probe.DEFAULT_TRACE)).is_file()
    turn = probe.load_turn(probe.DEFAULT_TRACE)
    assert "GAME" in turn["system_prompt"] or len(turn["system_prompt"]) > 1000
    assert turn["tool_schema"] and turn["observation"]


def test_load_turn_falls_back_without_a_trace(tmp_path):
    turn = probe.load_turn(tmp_path / "missing.jsonl")
    assert turn["tool_schema"] == probe.FALLBACK_TOOLS
    assert "error" in turn["source"]


def test_probes_run_against_the_fake_and_recommend_flags(tmp_path):
    fake = FakeResponsesClient(RoundRobinPolicy(agent_count=2), served_model="qwen3-30b")
    turn = probe.load_turn(tmp_path / "missing.jsonl")
    records = probe.run_probes(fake, "qwen/qwen3-30b", turn, skip_overflow=True, max_output_tokens=256)
    names = [r["probe"] for r in records]
    assert names == [
        "b_turn", "c_replay_by_id", "c_replay_none", "d_prompt_cache_key",
        "d_breakpoint_annotation", "d_prompt_cache_options", "e_summary_request",
        "f_store_false", "g_output_cap_16", "h_context_overflow",
    ]
    assert records[0]["ok"] and records[0]["function_call_has_call_id"]
    assert records[-1]["skipped"]
    rec = probe.recommend(records, {"ok": True, "ids": ["qwen3-30b"]}, "qwen/qwen3-30b")
    assert rec["served_model_ids"] == ["qwen3-30b"]
    assert rec["reasoning_replay"] in ("by_id", "none")
    assert "--llm-provider local" in rec["runner_flags"]
    assert any(f.startswith("--llm-reasoning-replay") for f in rec["runner_flags"])
    record = {"generated_utc": "now", "base_url_host": "http://x:1234", "model": "m",
              "probes": records, "recommendation": rec}
    text = probe.render(record)
    assert "Recommended runner flags" in text and "b_turn" in text
    json.dumps(record, default=str)


def test_errors_are_recorded_not_raised(tmp_path):
    class Broken:
        class responses:
            @staticmethod
            def create(**kwargs):
                raise RuntimeError("server down")

    turn = probe.load_turn(tmp_path / "missing.jsonl")
    records = probe.run_probes(Broken(), "m", turn, skip_overflow=False, max_output_tokens=64)
    assert all(not r["ok"] for r in records)
    assert records[0]["error"].startswith("server down")
    rec = probe.recommend(records, {"ok": False, "ids": []}, "m")
    assert rec["reasoning_replay"] == "unknown"
    assert any("not listed" in d for d in rec["deviations"])


class _Rejecting:
    """A fake that rejects any request carrying one named parameter."""

    def __init__(self, inner, param):
        self.inner = inner
        self.param = param
        outer = self

        class Responses:
            @staticmethod
            def create(**kwargs):
                if outer.param in kwargs:
                    raise RuntimeError(f"Unrecognized request argument: {outer.param}")
                return outer.inner.responses.create(**kwargs)

        self.responses = Responses()


def test_probe_isolates_a_rejected_parameter(tmp_path):
    inner = FakeResponsesClient(RoundRobinPolicy(agent_count=2), served_model="qwen3-30b")
    turn = probe.load_turn(tmp_path / "missing.jsonl")
    records = probe.run_probes(_Rejecting(inner, "parallel_tool_calls"), "qwen3-30b", turn,
                               skip_overflow=True, max_output_tokens=128)
    by = {r["probe"]: r for r in records}
    assert not by["b_turn"]["ok"]
    assert not by["b_turn_without_reasoning"]["ok"]
    assert by["b_turn_without_parallel_tool_calls"]["ok"]
    # The later probes ran on the working variant.
    assert by["c_replay_by_id"]["ok"] and by["f_store_false"]["ok"]
    rec = probe.recommend(records, {"ok": True, "ids": ["qwen3-30b"]}, "qwen3-30b")
    assert rec["rejected_parameter"] == "parallel_tool_calls"
    assert any("needs a provider change: parallel_tool_calls" in d for d in rec["deviations"])
    assert "needs a provider change" in probe.render(
        {"generated_utc": "now", "base_url_host": "h", "model": "m", "probes": records, "recommendation": rec})


def test_probe_flags_missing_input_usage_and_silent_truncation(tmp_path):
    turn = probe.load_turn(tmp_path / "missing.jsonl")
    records = [{
        "probe": "b_turn", "ok": True, "status": "completed", "latency_ms": 900.0,
        "function_call": True, "function_call_has_call_id": True, "reasoning_items": 1,
        "reasoning_item_ids": [None], "usage": {"input_tokens": 0, "cached_tokens": None,
                                               "reasoning_tokens": None},
    }, {"probe": "c_replay_by_id", "ok": True, "reasoning_items": 1},
       {"probe": "c_replay_none", "ok": True},
       {"probe": "h_context_overflow", "ok": True, "accepted_oversize_input": True,
        "sent_tokens_estimate": 400000, "reported_input_tokens": 4096, "usage": {"input_tokens": 4096}}]
    rec = probe.recommend(records, {"ok": True, "ids": ["m"]}, "m")
    assert rec["input_usage_reported"] is False
    assert any("usage.input_tokens absent or zero" in d for d in rec["deviations"])
    assert any("truncates silently" in d and "Stop at Limit" in d for d in rec["deviations"])
    assert any("without ids" in d for d in rec["deviations"])
    assert rec["reasoning_replay"] == "none"
    assert "--llm-reasoning-replay none" in rec["runner_flags"]
    assert turn["tool_schema"]


def test_default_base_url_prefers_the_environment(monkeypatch):
    monkeypatch.setenv("THAW_LM_STUDIO_BASE_URL", "http://strix:1235/v1")
    assert probe.default_base_url() == "http://strix:1235/v1"
    monkeypatch.delenv("THAW_LM_STUDIO_BASE_URL", raising=False)
    assert probe.default_base_url() == probe.DEFAULT_BASE_URL == "http://localhost:1234/v1"


def test_reasoning_param_matches_the_provider():
    assert probe.reasoning_param("none") == {"effort": "none"}
    assert probe.reasoning_param("high") == {"effort": "high", "summary": "auto"}
    with pytest.raises(ValueError):
        probe.reasoning_param("xhigh")


def _summary_calls(fake):
    return [c for c in fake.calls
            if c["input"][-1]["content"][0]["text"].startswith(SUMMARY_REQUEST[:40])]


def test_effort_and_caps_reach_every_request_and_the_recommendation(tmp_path):
    fake = FakeResponsesClient(RoundRobinPolicy(agent_count=2), served_model="qwen3.8-27b")
    turn = probe.load_turn(tmp_path / "missing.jsonl")
    records = probe.run_probes(fake, "qwen/qwen3.8-27b", turn, skip_overflow=True,
                               max_output_tokens=4096, reasoning_effort="high",
                               summary_max_output_tokens=2000)
    assert all(r["ok"] for r in records if r["probe"] != "h_context_overflow")
    turn_calls = [c for c in fake.calls if c not in _summary_calls(fake)]
    assert turn_calls and all(c["reasoning"] == {"effort": "high", "summary": "auto"} for c in turn_calls)
    assert turn_calls[0]["max_output_tokens"] == 4096
    summary = _summary_calls(fake)
    assert len(summary) == 1 and summary[0]["max_output_tokens"] == 2000
    assert summary[0]["reasoning"] == {"effort": "high", "summary": "auto"}
    capped = [c for c in fake.calls if c["max_output_tokens"] == 16]
    assert len(capped) == 1
    rec = probe.recommend(records, {"ok": True, "ids": ["qwen3.8-27b"]}, "qwen/qwen3.8-27b",
                          reasoning_effort="high", max_output_tokens=4096,
                          summary_max_output_tokens=2000)
    assert "--llm-reasoning-effort high" in rec["runner_flags"]
    assert "--llm-max-output-tokens 4096" in rec["runner_flags"]
    assert "--llm-summary-max-output-tokens 2000" in rec["runner_flags"]
    assert rec["reasoning_effort"] == "high"
    record = {"generated_utc": "now", "base_url_host": "http://x:1235", "model": "m",
              "reasoning_effort": "high", "max_output_tokens": 4096,
              "summary_max_output_tokens": 2000, "probes": records, "recommendation": rec}
    text = probe.render(record)
    assert "Reasoning effort: high" in text and "summary 2000" in text
    # The defaults add none of those flags, and effort none sends no summary request.
    default = probe.recommend(records, {"ok": True, "ids": ["qwen3.8-27b"]}, "qwen/qwen3.8-27b")
    assert not any(f.startswith(("--llm-reasoning-effort", "--llm-max-output", "--llm-summary")) for f in default["runner_flags"])
    fake2 = FakeResponsesClient(RoundRobinPolicy(agent_count=2), served_model="qwen3.8-27b")
    probe.run_probes(fake2, "qwen/qwen3.8-27b", turn, skip_overflow=True,
                     max_output_tokens=256, reasoning_effort="none")
    assert all(c["reasoning"] == {"effort": "none"} for c in fake2.calls)
