"""End-to-end LLM agent loop against the real thaw-sim with the fake provider.

Drives llm_agent.main() with --provider fake for USD 0: real sim, real tool
dispatch, real trace writer, real RESULT_JSON, with the Mantle Responses shape
served by an offline client. Verifies the cache/conversation telemetry lands
in the trace rows and totals, that the mechanics block moved into the system
prompt, and that the replay clock advances from the fake's latency.

Skips when the thaw-sim binary is not built (THAW_SIM_BINARY or
target/{debug,release}/thaw-sim). Runs against the real provider layer
(llm_providers.MantleProvider over fake_responses_client); nothing is mocked
except sys.argv and stdout.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parents[1]))

import llm_agent  # noqa: E402


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(),
    reason="thaw-sim binary not built in this checkout",
)


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

def _run_episode(tmp_path, *, conversation_mode, cache_mode, replay_rate=None,
                 latency_ms=0.0, max_steps=30, extra_args=(), tag=""):
    trace = tmp_path / f"trace_{conversation_mode}_{cache_mode}_{replay_rate}{tag}.jsonl"
    argv = [
        "llm_agent.py",
        "--provider", "fake",
        "--model", "openai.gpt-5.6-fake",
        "--config", "level1_1x",
        "--seed", "0",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--max-steps", str(max_steps),
        "--step-log", str(trace),
        "--mantle-conversation-mode", conversation_mode,
        "--mantle-cache-mode", cache_mode,
        "--fake-latency-ms", str(latency_ms),
        "--run-id", f"fake-loop/{conversation_mode}-{cache_mode}/seed-0",
        "--wall-timeout", "300",
        *extra_args,
    ]
    if replay_rate is not None:
        argv += ["--latency-replay-rate", str(replay_rate)]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    stdout = out.getvalue()
    result_lines = [l for l in stdout.splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(result_lines) == 1, stdout[-2000:]
    result = json.loads(result_lines[0][len("RESULT_JSON: "):])
    rows = [json.loads(l) for l in trace.read_text().splitlines() if l.strip()]
    header = [r for r in rows if r.get("record_type") == "episode_header"]
    steps = [r for r in rows if r.get("record_type") == "step"]
    assert len(header) == 1
    return result, header[0], steps


_TELEMETRY_KEYS = (
    "conversation_mode", "cache_mode", "tokens_cached", "tokens_cache_write",
    "input_sha256", "previous_response_id", "output_cap_inferred",
)


def _model_rows(steps):
    return [r for r in steps if r.get("model_response") and r.get("tokens_prompt", 0) > 0]


@requires_sim
@pytest.mark.parametrize("damage", ["before_first", "after_summary", "wrong_model", "unknown_usage", "incomplete",
                                  "summary_then_transport", "summary_then_missing", "summary_then_malformed",
                                  "empty_summary", "incomplete_summary", "zero_prompt"])
def test_request_allowance_rejects_without_losing_completed_usage(tmp_path, monkeypatch, damage):
    original_provider = llm_agent.MantleProvider
    calls = []

    def make_provider(**kwargs):
        provider = original_provider(**kwargs)
        sdk = kwargs["client_factory"]().responses
        send = sdk.create

        def create(**body):
            made = send(**body)
            calls.append(made)
            if damage in ("after_summary", "summary_then_transport", "summary_then_missing",
                          "summary_then_malformed", "empty_summary", "incomplete_summary"):
                if len(calls) == 1:
                    provider._compact_next = True
                elif len(calls) == 2 and damage == "after_summary":
                    provider.request_allowance.limit = provider.request_allowance.reserved
                elif len(calls) == 2 and damage == "empty_summary":
                    made.output_text, made.output = "", []
                elif len(calls) == 2 and damage == "incomplete_summary":
                    made.status = "incomplete"
                elif len(calls) == 3:
                    if damage == "summary_then_transport":
                        raise TimeoutError("usage unknown after transport failure")
                    if damage == "summary_then_missing":
                        made.usage = None
                    elif damage == "summary_then_malformed":
                        made.usage.input_tokens = "bad"
            elif damage == "wrong_model":
                made.model = "openai.gpt-6-luna"
            elif damage == "unknown_usage":
                made.usage = None
            elif damage == "zero_prompt":
                made.usage.input_tokens = 0
            elif damage == "incomplete":
                made.status = "incomplete"
                from types import SimpleNamespace
                made.incomplete_details = SimpleNamespace(reason="max_output_tokens")
            return made

        sdk.create = create
        return provider

    monkeypatch.setattr(llm_agent, "MantleProvider", make_provider)
    result, header, steps = _run_episode(tmp_path, conversation_mode="stateless",
        cache_mode="off", replay_rate=8, latency_ms=20, max_steps=4,
        extra_args=("--model", "openai.gpt-6-sol", "--request-allowance-usd",
                    "0.000001" if damage == "before_first" else "1",
                    "--mantle-context-budget", "9000", "--final-snapshot", "on"))
    assert header["request_allowance_usd"] > 0
    assert result["clock_diagnostics"]["charges_match"]
    assert result["clock_diagnostics"]["precise_inputs_match"]
    assert result["tokens_prompt"] == sum(r.get("tokens_prompt", 0) for r in steps if r.get("model_response"))
    assert result["tokens_completion"] == sum(r.get("tokens_completion", 0) for r in steps if r.get("model_response"))
    assert result["output_cap_retries"] == 0
    allowance = next(iter(result["request_allowance"].values()))
    assert allowance["request_attempts"] == len(calls)
    if damage == "before_first":
        assert not calls and result["tokens_prompt"] == 0
        assert not any(r.get("clock_billed") for r in steps)
    elif damage in ("after_summary", "summary_then_transport", "summary_then_missing", "summary_then_malformed",
                     "empty_summary", "incomplete_summary"):
        assert len(calls) == (3 if damage.startswith("summary_then_") else 2)
        assert result["compaction_count"] == 1
        assert result["tokens_prompt"] == sum(r.usage.input_tokens for r in calls[:2])
        assert result["tokens_completion"] == sum(r.usage.output_tokens for r in calls[:2])
        summary = next(r for r in steps if r.get("action_name") == "compaction")
        assert summary["served_model"] == "openai.gpt-6-sol"
        assert summary["clock_billed"]
        if damage != "after_summary":
            assert result["outcome"] == "infrastructure_error"
    else:
        assert len(calls) == 1
        assert result["outcome"] == "infrastructure_error"
        if damage != "unknown_usage":
            assert result["tokens_prompt"] == calls[0].usage.input_tokens
            assert result["tokens_completion"] == calls[0].usage.output_tokens
            assert len([r for r in steps if r.get("clock_billed")]) == 1


def _assert_common(result, header, steps, *, conversation_mode, cache_mode):
    assert result["provider"] == "fake"
    assert result["conversation_mode"] == conversation_mode
    assert result["cache_mode"] == cache_mode
    assert result["reasoning_replay"] == "by_id"
    assert result["store"] is True
    assert result["mechanics_in_system_prompt"] is True
    assert result["prompt_cache_key"] == result["run_id"]
    assert result["steps"] > 0

    for key in ("conversation_mode", "cache_mode", "prompt_cache_key", "store",
                "reasoning_replay", "mechanics_in_system_prompt",
                "system_prompt_sha256", "tool_schema_sha256"):
        assert key in header, key
    assert header["conversation_mode"] == conversation_mode
    assert header["cache_mode"] == cache_mode
    assert header["prompt_cache_key"] == result["run_id"]
    if header.get("compaction_mode") == "tokens":
        assert header["mantle_reset_interval"] is None
        assert header["context_budget_tokens"] == llm_agent.DEFAULT_CONTEXT_BUDGET_TOKENS
    else:
        assert header["mantle_reset_interval"] == 8
    assert header["reasoning_effort"] == "low"
    assert header["system_prompt"].count(llm_agent.MECHANICS_BLOCK_HEADER) == 1

    model_rows = _model_rows(steps)
    assert len(model_rows) >= 2
    for row in model_rows:
        for key in _TELEMETRY_KEYS:
            assert key in row, (key, sorted(row))
        assert row["conversation_mode"] == conversation_mode
        assert row["cache_mode"] == cache_mode
        # The fake serves the Bedrock shape; the cap is never inferred there.
        assert row["output_cap_inferred"] is False

    # Per-turn observations no longer repeat the mechanics block.
    obs_rows = [r for r in steps if r.get("action_name") in ("observe", "gather")
                and isinstance(r.get("tool_result_content"), str)
                and r["tool_result_content"].startswith("{")]
    assert obs_rows, "expected observation rows with JSON content"
    for row in obs_rows:
        assert "mechanics" not in json.loads(row["tool_result_content"])

    # RESULT_JSON totals equal the trace sums over billed rows.
    for key in ("tokens_prompt", "tokens_completion", "tokens_cached",
                "tokens_cache_write"):
        total = sum(int(r.get(key, 0) or 0) for r in steps if r.get("model_response"))
        assert result[key] == total, (key, result[key], total)
    assert result["tokens_prompt"] > 0


@requires_sim
def test_paused_chained_off(tmp_path):
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="chained", cache_mode="off"
    )
    _assert_common(result, header, steps, conversation_mode="chained", cache_mode="off")
    assert result["tokens_cached"] == 0
    assert result["tokens_cache_write"] == 0
    assert result["latency_replay_rate"] is None
    assert result["clock_mode"] == "paused"
    # Chained mode carries the chain id on every continuation call.
    chained = [r for r in _model_rows(steps)[1:] if not r.get("conversation_reset")]
    assert chained and all(r["previous_response_id"] for r in chained)


@requires_sim
def test_paused_stateless_explicit(tmp_path):
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit"
    )
    _assert_common(result, header, steps, conversation_mode="stateless", cache_mode="explicit")
    model_rows = _model_rows(steps)
    assert model_rows[0]["tokens_cached"] == 0
    assert any(r["tokens_cached"] > 0 for r in model_rows[1:])
    assert result["tokens_cached"] > 0
    assert all(r["previous_response_id"] is None for r in model_rows)


@requires_sim
def test_replay_stateless_implicit_advances_clock(tmp_path):
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="implicit",
        replay_rate=2.0, latency_ms=50.0,
    )
    _assert_common(result, header, steps, conversation_mode="stateless", cache_mode="implicit")
    assert result["clock_mode"] == "latency_replay"
    assert result["latency_replay_rate"] == 2.0
    assert result["latency_replay_total_ticks"] > 0
    assert any(r["tokens_cached"] > 0 for r in _model_rows(steps)[1:])
    assert all(r["inference_wall_ms"] >= 40.0 for r in _model_rows(steps))


@requires_sim
def test_legacy_observation_surface_keeps_mechanics(tmp_path):
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="chained", cache_mode="off", max_steps=6,
        extra_args=("--no-mechanics-in-system-prompt",),
    )
    assert result["mechanics_in_system_prompt"] is False
    assert header["mechanics_in_system_prompt"] is False
    assert llm_agent.MECHANICS_BLOCK_HEADER not in header["system_prompt"]
    obs_rows = [r for r in steps if r.get("action_name") in ("observe", "gather")
                and isinstance(r.get("tool_result_content"), str)
                and r["tool_result_content"].startswith("{")]
    assert obs_rows
    assert all("mechanics" in json.loads(r["tool_result_content"]) for r in obs_rows)


def _write_pool(tmp_path, values, model="openai.gpt-5.6-fake"):
    payload = {
        "schema_version": 1,
        "kind": llm_agent.INJECTED_LATENCY_KIND,
        "model": model,
        "source_run": "synthetic",
        "source_condition_id": "fake_L1_replay_f1",
        "n": len(values),
        "values_ms": values,
        "values_sha256": llm_agent.injected_values_sha256(values),
    }
    path = tmp_path / "pool.json"
    path.write_text(json.dumps(payload))
    return path


@requires_sim
def test_injected_latency_arm_replaces_measured_window(tmp_path):
    """Amendment 1, B5: the injected arm advances the sim by drawn latencies,
    labels itself, keeps the replay tool surface, and audits every draw."""
    values = [600.0, 1200.0, 2400.0]
    pool = _write_pool(tmp_path, values)
    rate = 2.0
    replay_result, _, _ = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        replay_rate=rate, latency_ms=5.0, max_steps=20, tag="_replay",
    )
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        replay_rate=rate, latency_ms=5.0, max_steps=20, tag="_injected",
        extra_args=("--injected-latency-file", str(pool),
                    "--injected-latency-seed", "11"),
    )
    assert result["clock_mode"] == "injected_latency"
    assert result["gate"]["mode"] == "injected_latency"
    assert result["gate"]["gap_unit"] == "base_ticks"
    assert result["gate"]["tick_rate"] == rate
    assert result["injected_latency_n"] == len(values)
    assert result["injected_latency_seed"] == 11
    assert result["injected_latency_sha256"] == llm_agent.injected_values_sha256(values)
    assert result["injected_latency_source"]["file"] == "pool.json"
    assert header["clock_mode"] == "injected_latency"
    assert header["injected_latency_sha256"] == result["injected_latency_sha256"]
    # Same tool surface as the replay arm.
    assert result["tool_schema_sha256"] == replay_result["tool_schema_sha256"]
    assert not any(r.get("action_name") in ("advance_ticks", "wait_for") for r in steps)
    # Every clock-advancing row carries its draw, drawn from the pool.
    draws = [r["injected_latency_ms"] for r in steps
             if r.get("injected_latency_ms") is not None]
    assert draws and set(draws) <= set(values)
    # The sim advanced by the drawn latencies, not the measured ones.
    expected = rate * sum(draws) / 1000.0
    assert abs(result["latency_replay_total_ticks"] - expected) <= len(draws) + 1
    measured = [r["inference_wall_ms"] for r in _model_rows(steps)]
    assert all(m < 500.0 for m in measured)
    # Exactly one row per provider call bills the clock; unbilled rows carry
    # no draw, so the reconciliation can key on clock_billed alone.
    billed = [r for r in steps if r.get("clock_billed")]
    assert len(billed) == len(_model_rows(steps))
    assert all(r.get("injected_latency_ms") is not None for r in billed)
    assert all(r.get("injected_latency_ms") is None for r in steps if not r.get("clock_billed"))
    assert sum(r["latency_advanced_ticks"] for r in billed) == result["latency_replay_total_ticks"]


def test_undeclared_clock_tool_is_rejected_in_the_replay_arm(tmp_path):
    """A hallucinated advance_ticks in an arm whose schema lacks it must not
    move the sim; it is answered with an error and logged as
    undeclared_tool_call."""
    script = [
        {"output": [
            {"type": "reasoning", "id": "rs-1", "summary": [{"type": "summary_text", "text": "x"}]},
            {"type": "function_call", "id": "fc-1", "call_id": "c1", "name": "advance_ticks",
             "arguments": json.dumps({"ticks": 500})},
        ]},
        {"output": [
            {"type": "function_call", "id": "fc-2", "call_id": "c2", "name": "observe",
             "arguments": json.dumps({"agent_id": 0})},
        ]},
    ]
    path = tmp_path / "script.json"
    path.write_text(json.dumps(script))
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        replay_rate=2.0, latency_ms=5.0, max_steps=2, tag="_undeclared",
        extra_args=("--fake-policy", f"scripted:{path}"),
    )
    rows = [r for r in steps if r.get("action_name") == "advance_ticks"]
    assert rows and rows[0]["action_result"] == "undeclared_tool_call"
    assert rows[0]["tick_after"] == rows[0]["tick_before"]
    # Only the replay clock (5 ms per call at 2 ticks/s) moved the sim.
    assert result["latency_replay_total_ticks"] <= 1




def _provider_supports_compaction():
    import inspect
    from llm_providers import MantleProvider
    return "compaction_mode" in inspect.signature(MantleProvider.__init__).parameters


@pytest.mark.skipif(
    not _provider_supports_compaction(),
    reason="MantleProvider has no compaction_mode yet (provider-side change lands separately)",
)
@pytest.mark.parametrize("replay_rate", [None, 2.0])
def test_token_budget_compaction_rows_and_totals(tmp_path, replay_rate):
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        replay_rate=replay_rate, latency_ms=40.0, max_steps=40,
        extra_args=("--mantle-compaction-mode", "tokens", "--mantle-context-budget", "12000"),
        tag="_compact_replay" if replay_rate else "_compact_paused",
    )
    assert header["compaction_mode"] == "tokens"
    assert header["context_budget_tokens"] == 12000
    comp_rows = [r for r in steps if r.get("action_name") == "compaction"]
    assert len(comp_rows) >= 2, "expected at least two compactions at a 12k budget over 40 steps"
    assert result["compaction_count"] == len(comp_rows)
    assert all(r.get("agent_id") == -1 and r.get("model_response") for r in comp_rows)
    assert all(isinstance(r.get("summary_text"), str) and r["summary_text"] for r in comp_rows)
    assert all(r.get("compaction_index") for r in comp_rows)
    model_rows = [r for r in steps if r.get("model_response")]
    for key in ("tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write"):
        assert result[key] == sum(int(r.get(key) or 0) for r in model_rows), key
    assert result["compaction_tokens_prompt"] == sum(int(r["tokens_prompt"]) for r in comp_rows)
    assert all(int(r.get("tokens_prompt") or 0) < 12000 + 6000 for r in model_rows)
    reset_rows = [r for r in steps if r.get("conversation_reset")]
    assert len(reset_rows) == len(comp_rows)
    assert result["compaction_summary_failures"] == 0
    assert all(r.get("summary_status") == "completed" and not r.get("summary_failed") for r in comp_rows)
    # The compaction turn's own window excludes the summary call in both
    # arms: with a 40 ms fake latency per call, the paired turn row must not
    # carry the summary call's 40 ms on top of its own.
    for comp in comp_rows:
        paired = [r for r in steps if r is not comp and r.get("model_response")
                  and r.get("summary_response_id") == comp.get("provider_response_id")]
        assert len(paired) == 1, comp.get("provider_response_id")
        assert paired[0]["provider_response_id"] != comp["provider_response_id"]
        assert comp["inference_wall_ms"] >= 40.0
        assert paired[0]["inference_wall_ms"] < comp["inference_wall_ms"] + 30.0, (paired[0]["inference_wall_ms"], comp["inference_wall_ms"])
        assert comp.get("clock_billed") is bool(replay_rate)
    # Every node in every state snapshot carries a zone (the compaction
    # message logged as checkpoint_input embeds the snapshot JSON).
    snapshots = 0
    for r in steps:
        if not r.get("conversation_reset") or not r.get("checkpoint_input"):
            continue
        text = json.loads(r["checkpoint_input"])[0]["content"]
        text = text if isinstance(text, str) else text[0]["text"]
        head = text.index("Current state snapshot:\n") + len("Current state snapshot:\n")
        body = text[head:text.index("\n\n", head)]
        snap = json.loads(body)
        snapshots += 1
        assert snap["nodes"], "snapshot without nodes"
        assert all(n["zone_id"] is not None for n in snap["nodes"]), snap["nodes"]
        assert all("elapsed_ticks" not in a["last_action"] for a in snap["agents"])
    assert snapshots == len(comp_rows)
    if replay_rate:
        billed = [r for r in steps if r.get("clock_billed")]
        assert result["latency_replay_total_ticks"] == sum(int(r.get("latency_advanced_ticks") or 0) for r in billed)


def test_failed_summary_still_logs_the_compaction(tmp_path):
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        replay_rate=None, latency_ms=0.0, max_steps=40,
        extra_args=("--mantle-compaction-mode", "tokens", "--mantle-context-budget", "12000",
                    "--fake-summary-failures", "1"),
        tag="_compact_summary_fail",
    )
    comp_rows = [r for r in steps if r.get("action_name") == "compaction"]
    assert len(comp_rows) >= 2, (result.get("outcome"), result.get("infrastructure_error"), result.get("provider_error"))
    assert result["compaction_count"] == len(comp_rows)
    failed = [r for r in comp_rows if r.get("summary_failed")]
    assert len(failed) == 1 and result["compaction_summary_failures"] == 1
    assert failed[0]["summary_status"] == "error"
    assert "Injected summary failure" in failed[0]["summary_error"]
    assert failed[0]["tokens_prompt"] == 0 and failed[0]["compaction_index"] == 1
    # The turn after a failed summary still carries the compaction message and
    # the totals still equal the trace sums.
    model_rows = [r for r in steps if r.get("model_response")]
    for key in ("tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write"):
        assert result[key] == sum(int(r.get(key) or 0) for r in model_rows), key


def test_header_and_rows_record_the_same_bedrock_host_on_the_fake_provider(tmp_path):
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        replay_rate=None, latency_ms=0.0, max_steps=6, tag="_host",
    )
    host = header["base_url_host"]
    assert host and "localhost" not in host and "bedrock-mantle" in host
    model_rows = [r for r in steps if r.get("model_response")]
    assert model_rows
    assert {r.get("base_url_host") for r in model_rows} == {host}
    assert result["base_url_host"] == host
    assert header["endpoint"] == "mantle"


# ---------------------------------------------------------------------------
# harness_fixes_2026_09_10
# ---------------------------------------------------------------------------

def _scripted(tmp_path, calls, name="script.json"):
    """A --fake-policy scripted file: one tool call per turn."""
    script = []
    for index, (tool, args) in enumerate(calls):
        script.append({"output": [
            {"type": "function_call", "id": f"fc-{index}", "call_id": f"c{index}",
             "name": tool, "arguments": json.dumps(args)},
        ]})
    path = tmp_path / name
    path.write_text(json.dumps(script))
    return path


@requires_sim
def test_no_match_gather_is_a_failed_precondition_the_model_can_read(tmp_path):
    """Defect 2: a gather whose resource_type matches no node in can_gather is
    rejected by the server (reward -0.01, no sim command) but the harness
    replaced the rejection with a fresh observation and logged the turn ok.
    Agents start at the outpost zone, which has no resource nodes."""
    path = _scripted(tmp_path, [
        ("gather", {"agent_id": 0, "resource_type": "CryoCrystal"}),
        ("move_to", {"agent_id": 0, "target_zone": 1}),
        ("observe", {"agent_id": 0}),
    ])
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        max_steps=3, tag="_nomatch", extra_args=("--fake-policy", f"scripted:{path}"),
    )
    rows = [r for r in steps if r.get("action_name") == "gather"]
    assert len(rows) == 1
    row = rows[0]
    assert row["action_result"] == "failed_precondition"
    assert row["action_valid"] is False
    assert row["reward"] == -0.01
    assert row["tick_after"] == row["tick_before"]
    payload = json.loads(row["tool_result_content"])
    assert payload["action"]["type"] == "gather"
    assert payload["action"]["result"] == "failed_precondition"
    assert payload["action"]["detail"].startswith("No CryoCrystal node available to agent 0")
    assert payload["action"]["tick_after"] is None
    assert row["tool_metadata"]["detail"] == payload["action"]["detail"]
    # An accepted call keeps the payload shape (no detail key) and, with the
    # currency flag off, last_action_outcome carries no is_current key (the
    # archived instrument's payload).
    move = [r for r in steps if r.get("action_name") == "move_to"][0]
    assert move["action_result"] == "pending" and move["action_valid"] is True
    move_payload = json.loads(move["tool_result_content"])
    assert set(move_payload["action"]) == {"type", "result", "elapsed_ticks", "tick_before", "tick_after"}
    for r in (move, [r for r in steps if r.get("action_name") == "observe"][0]):
        lao = json.loads(r["tool_result_content"])["agent"]["last_action_outcome"]
        assert lao is None or "is_current" not in lao
    # Only the accepted move counts as a dispatch.
    assert result["gate"]["realized_dispatch_count"] == 1
    assert header["observation_char_limit"] == llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
    assert "observation_outcome_currency" not in header


@requires_sim
def test_timed_out_request_is_retried_and_not_clock_billed(tmp_path):
    """Defect 3: a request that times out and is retried billed its whole
    wait as replay latency ahead of the retry's action (luna s217/s240 died
    during that advance with no model output). The failed attempt's wall is
    now recorded as unbilled_wall_ms and excluded from the billed window."""
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        replay_rate=2.0, latency_ms=50.0, max_steps=3, tag="_timeout_retry",
        extra_args=("--request-retries", "1",
                    "--fake-request-failures", "1",
                    "--fake-request-failure-ms", "1500"),
    )
    model_rows = _model_rows(steps)
    assert len(model_rows) == 3
    first = model_rows[0]
    assert first["request_retries"] == 1
    assert first["unbilled_wall_ms"] >= 1500.0
    # Only the successful attempt's window is billed: 50 ms at 2 ticks/s.
    assert first["inference_wall_ms"] < 1000.0
    assert first["clock_billed"] is True
    assert first["latency_advanced_ticks"] <= 1
    assert all(r["unbilled_wall_ms"] == 0.0 for r in model_rows[1:])
    assert result["outcome"] not in ("provider_error", "provider_failure")
    assert result["latency_replay_total_ticks"] <= 1
    # No failure row was written: the retry made the turn.
    assert not any(r.get("action_result") == "provider_failure" for r in steps)


@requires_sim
def test_exhausted_retry_budget_ends_as_unbilled_provider_failure(tmp_path):
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        replay_rate=2.0, latency_ms=50.0, max_steps=3, tag="_timeout_fail",
        extra_args=("--request-retries", "1",
                    "--fake-request-failures", "2",
                    "--fake-request-failure-ms", "300"),
    )
    failure = [r for r in steps if r.get("action_name") == "provider_request"]
    assert len(failure) == 1
    row = failure[0]
    assert row["action_result"] == "provider_failure"
    assert row["request_retries"] == 1
    assert row["clock_billed"] is False
    assert row["latency_advanced_ticks"] == 0
    assert row["unbilled_wall_ms"] >= 600.0
    assert row["inference_wall_ms"] >= 300.0
    assert row["tick_after"] == row["tick_before"] == 0
    assert result["outcome"] == "provider_error"
    assert result["provider_error"].endswith("Request timed out.")
    assert result["latency_replay_total_ticks"] == 0
    assert result["survival_ticks"] == 0
    assert steps[-1]["action_name"] == "final_state"
    assert steps[-1]["action_result"] == "provider_failure"


@requires_sim
def test_schema_error_returns_the_validation_text_as_the_tool_result(tmp_path):
    """Defect 5: advance_ticks above the 1000 cap and calls with missing
    arguments are tool_error rows. The model receives the validation text as
    the tool result (function_call_output) and the row records it."""
    path = _scripted(tmp_path, [
        ("advance_ticks", {"agent_id": 0, "ticks": 3000}),
        ("gather", {"agent_id": 0}),
        ("observe", {"agent_id": 0}),
    ], name="schema.json")
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        max_steps=3, tag="_schema",
        extra_args=("--fake-policy", f"scripted:{path}", "--mantle-dump-input"),
    )
    errors = [r for r in steps if r.get("action_result") == "tool_error"]
    assert [r["action_name"] for r in errors] == ["advance_ticks", "gather"]
    cap_row, gather_row = errors
    assert cap_row["action_valid"] is False
    assert cap_row["tool_result_content"].startswith("Tool error:")
    assert "less than or equal to 1000" in cap_row["tool_result_content"]
    assert cap_row["tool_result_chars"] == len(cap_row["tool_result_content"])
    assert cap_row["tick_after"] == cap_row["tick_before"]
    assert "exactly one of resource_node or resource_type" in gather_row["tool_result_content"]
    # The next request carried each error text back to the model.
    later = [r for r in _model_rows(steps) if r["step"] > cap_row["step"]]
    dumped = json.dumps(later[0]["input_dump"])
    assert "less than or equal to 1000" in dumped
    dumped_last = json.dumps(later[-1]["input_dump"])
    assert "exactly one of resource_node or resource_type" in dumped_last


@requires_sim
def test_outcome_currency_flag_adds_is_current_to_last_action_outcome(tmp_path):
    """Defect 4, behind --observation-outcome-currency (default off)."""
    # A process at the outpost with an empty slot is rejected by the sim at
    # its dispatch tick and the outcome stays latched (a Move, by contrast,
    # is re-evaluated by the sim every tick and re-stamped).
    path = _scripted(tmp_path, [
        ("process", {"agent_id": 0, "input_slot": 0, "station": 0}),
        ("advance_ticks", {"agent_id": 0, "ticks": 200}),
        ("observe", {"agent_id": 0}),
    ], name="currency.json")
    result, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit",
        max_steps=3, tag="_currency",
        extra_args=("--fake-policy", f"scripted:{path}",
                    "--observation-outcome-currency"),
    )
    assert header["observation_outcome_currency"] is True
    assert result["observation_outcome_currency"] is True
    payloads = {
        r["action_name"]: json.loads(r["tool_result_content"])
        for r in steps if r.get("action_name") in ("process", "advance_ticks", "observe")
    }
    for name, payload in payloads.items():
        lao = payload["agent"]["last_action_outcome"]
        assert lao is not None, name
        assert "is_current" in lao and "outcome_tick" in lao, name
    rejected = payloads["process"]
    lao = rejected["agent"]["last_action_outcome"]
    assert lao["result"] == "failed_precondition"
    assert lao["outcome_tick"] == rejected["tick"] and lao["is_current"] is True
    # After the 200-tick advance the same rejection is still the latched
    # last_action_outcome; it is older than the observation, so it is
    # flagged stale instead of reading as a fresh rejection (Q11).
    after = payloads["advance_ticks"]
    lao = after["agent"]["last_action_outcome"]
    assert lao["result"] == "failed_precondition"
    assert lao["outcome_tick"] < after["tick"]
    assert lao["is_current"] is False
    assert json.loads([r for r in steps if r["action_name"] == "advance_ticks"][0]["tool_result_content"])["action"]["result"] == "failed_precondition"
    # One boolean key fits the contract budget with room to spare.
    for r in steps:
        if r.get("json_char_limit"):
            assert r["tool_result_chars"] <= r["json_char_limit"]
            assert not r["observation_truncated"]


# ---------------------------------------------------------------------------
# Default step-log path
# ---------------------------------------------------------------------------

def test_default_step_log_path_is_unique_and_outside_cwd(tmp_path, monkeypatch):
    monkeypatch.setattr(llm_agent.tempfile, "tempdir", str(tmp_path))
    cwd = Path.cwd().resolve()
    paths = {
        llm_agent.default_step_log_path("openai/gpt-x", "level1_1x", 3)
        for _ in range(50)
    }
    assert len(paths) == 50
    for p in paths:
        p = Path(p)
        assert p.parent == tmp_path / "thaw-traces"
        assert p.parent.is_dir()
        assert cwd not in p.parents
        assert p.name.startswith("llm_steps_openai_gpt-x_level1_1x_s3_")
        assert f"_p{llm_agent.os.getpid()}_" in p.name
        assert p.suffix == ".jsonl"
    assert "_snone_" in llm_agent.default_step_log_path("m", "c", None)


@requires_sim
def test_run_without_step_log_writes_under_temp_not_cwd(tmp_path, monkeypatch):
    temp_root = tmp_path / "tmp"
    temp_root.mkdir()
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.setattr(llm_agent.tempfile, "tempdir", str(temp_root))
    monkeypatch.chdir(work)
    argv = [
        "llm_agent.py",
        "--provider", "fake",
        "--model", "openai.gpt-5.6-fake",
        "--config", "level1_1x",
        "--seed", "0",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--max-steps", "6",
        "--fake-latency-ms", "0",
        "--run-id", "fake-loop/default-step-log/seed-0",
        "--wall-timeout", "300",
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    stdout = out.getvalue()
    printed = [l for l in stdout.splitlines() if l.startswith("Step log: ")]
    assert printed, stdout[-2000:]
    path = Path(printed[0][len("Step log: "):])
    assert path.parent == temp_root / "thaw-traces"
    assert path.is_file() and path.stat().st_size > 0
    assert not list(work.glob("llm_steps_*"))


@requires_sim
@pytest.mark.parametrize("architecture", ["centralized", "per-agent"])
def test_verified_usage_receipts_reconstruct_real_runner_summaries(tmp_path, monkeypatch, architecture):
    from tools.experiments.clock_source_probe import validate_sdk_receipts
    original = llm_agent.MantleProvider
    providers = []
    def make_provider(**kwargs):
        p = original(**kwargs)
        providers.append(p)
        sdk = kwargs["client_factory"]().responses
        send = sdk.create
        calls = 0
        def create(**body):
            nonlocal calls
            calls += 1
            result = send(**body)
            from types import SimpleNamespace
            result.output.insert(0, SimpleNamespace(type="reasoning", id=f"reasoning-{result.id}",
                summary=[], content=[], encrypted_content=f"provider-opaque-{result.id}"))
            if calls == 1:
                p._compact_next = True
            return result
        sdk.create = create
        return p
    monkeypatch.setattr(llm_agent, "MantleProvider", make_provider)
    result, header, rows = _run_episode(tmp_path, conversation_mode="stateless", cache_mode="off",
        replay_rate=8, latency_ms=20, max_steps=4, extra_args=(
            "--architecture", architecture, "--model", "openai.gpt-6-sol",
            "--request-allowance-usd", "15", "--settle-request-usage", "--capture-sdk-requests",
            "--mantle-context-budget", "9000", "--max-output-tokens", "1024",
            "--mantle-summary-max-output-tokens", "4000", "--final-snapshot", "on"))
    assert header["settle_request_usage"] and header["capture_sdk_requests"]
    assert result["compaction_count"] >= 1
    assert result["clock_diagnostics"]["precise_inputs_match"]
    assert all(p.request_allowance.settled > 0 and not p.request_allowance.outstanding for p in providers)
    validate_sdk_receipts(rows, result["request_allowance"], "openai.gpt-6-sol", architecture, 15)


def test_public_research_graph_keeps_prerequisites_and_redacts_hidden_effects():
    tree = {'schema_version': 1, 'nodes': [
        {'id': 'root', 'prerequisites': [], 'trigger': {'type': 'start'},
         'effect': {'type': 'visible'}},
        {'id': 'choice', 'prerequisites': ['root'], 'choice_group': 'focus',
         'trigger': {'type': 'station_deposit', 'item': 'heat_cell'},
         'hide_effect_until_commit': True,
         'effect': {'secret': 'hidden-one'}, 'effects': [{'secret': 'hidden-two'}]},
    ]}
    text = llm_agent.public_research_graph_text({'tech_tree': tree})
    assert 'hidden-one' not in text and 'hidden-two' not in text
    graph = json.loads(text.split('PUBLIC RESEARCH GRAPH: ', 1)[1])
    assert graph['nodes'][0]['effect'] == {'type': 'visible'}
    assert graph['nodes'][1]['prerequisites'] == ['root']
    assert graph['nodes'][1]['choice_group'] == 'focus'
    assert tree['nodes'][1]['effect'] == {'secret': 'hidden-one'}
    assert llm_agent.public_research_graph_text({}) == ''


@pytest.mark.parametrize('goal,aware_zone,naive_zone', [
    ('thermal_focus', 1, 1), ('power_focus', 3, 1),
])
def test_research_reference_uses_public_goal_before_committing(goal, aware_zone, naive_zone):
    from surface_research_policy import SurfaceResearchPolicy

    tree = {'nodes': [
        {'id': 'survey', 'trigger': {'type': 'start'}},
        {'id': 'thermal_focus', 'prerequisites': ['survey'], 'choice_group': 'focus',
         'trigger': {'type': 'station_deposit', 'item': 'heat_cell'}},
        {'id': 'power_focus', 'prerequisites': ['survey'], 'choice_group': 'focus',
         'trigger': {'type': 'station_deposit', 'item': 'fuel_rod'}},
    ]}
    obs = {'agent': {'id': 0, 'zone': 0, 'location': {'kind': 'in_zone'},
                     'inventory': [{'item': None, 'quantity': 0}]},
           'research_unlocked': ['survey'],
           'available_actions': {'can_gather': [], 'can_move': True},
           'world': [{'zone_id': 1, 'resources': [{'type': 'GeothermalOre', 'accessible': True}]},
                     {'zone_id': 3, 'resources': [{'type': 'CryoCrystal', 'accessible': True}]}]}
    instructions = ('Outpost is in Zone 0.\nmove_speed=0.5 units/tick\n'
                    'gather=15 ticks process=30 ticks\nR0: Z0<->Z1 len=70\n'
                    'thermal=0.1/tick power=0.1/tick biofilter=0.1/tick\n'
                    f"Scenario criteria: {{'type': 'complete_research', 'node_ids': ['{goal}']}}\n"
                    'PUBLIC RESEARCH GRAPH: ' + json.dumps(tree))
    request = {'instructions': instructions, 'input': [
        {'type': 'function_call_output', 'output': json.dumps(obs)}]}
    assert SurfaceResearchPolicy(0).decide(request) == ('move_to', {'target_zone': aware_zone})
    assert SurfaceResearchPolicy(0, thermal_first=True).decide(request) == ('move_to', {'target_zone': naive_zone})
    assert SurfaceResearchPolicy(1).decide({'instructions': instructions, 'input': []}) == ('observe', {})
    request['instructions'] = instructions.replace('PUBLIC RESEARCH GRAPH: ', 'UNDISCLOSED GRAPH: ')
    with pytest.raises(ValueError, match='public graph and goal'):
        SurfaceResearchPolicy(0).decide(request)
    tree['nodes'][2]['trigger']['item'] = 'heat_cell'
    request['instructions'] = instructions.split('PUBLIC RESEARCH GRAPH: ', 1)[0] + 'PUBLIC RESEARCH GRAPH: ' + json.dumps(tree)
    with pytest.raises(ValueError, match='distinct public deposit triggers'):
        SurfaceResearchPolicy(0).decide(request)


@requires_sim
def test_generated_episode_path_is_bound_to_actual_config_for_replay(tmp_path):
    from openreward.sim_manager import _find_thaw_sim_binary
    from tools.seat import replay_session

    original = _HERE.parents[1] / 'episodes' / 'tech_choice_dev.toml'
    episode = tmp_path / 'generated episode.toml'
    episode.write_text(original.read_text())
    _, header, _ = _run_episode(tmp_path, conversation_mode='stateless', cache_mode='explicit',
        max_steps=1, tag='_generated_path', extra_args=(
            '--config', str(episode), '--final-snapshot', 'on'))
    assert header['config_sha256'] == hashlib.sha256(episode.read_text().encode()).hexdigest()
    trace = tmp_path / 'trace_stateless_explicit_None_generated_path.jsonl'
    session = replay_session.load_session(trace)
    replay = replay_session.replay_session(session, sim_binary=_find_thaw_sim_binary())
    assert replay['passed'] and 'snapshot' in replay['references']
    episode.write_text(episode.read_text() + '\n# changed after the run\n')
    with pytest.raises(replay_session.NotReplayable, match='changed'):
        replay_session.replay_session(session, sim_binary=_find_thaw_sim_binary())
    episode.unlink()
    with pytest.raises(replay_session.NotReplayable, match='unavailable'):
        replay_session.check_replayable(header)


def test_generated_corruption_episode_keeps_condition_header_guard(tmp_path):
    from types import SimpleNamespace

    original = _HERE.parents[1] / 'episodes' / 'corrm3_1x.toml'
    episode = tmp_path / 'generated corruption.toml'
    episode.write_text(original.read_text())
    assert llm_agent.config_has_corruption_schedule(str(episode))
    args = SimpleNamespace(config=str(episode), condition_id='revealing-id',
                           condition_header='on', human_seat=None)
    with pytest.raises(llm_agent.CorruptionConditionError, match='condition id'):
        llm_agent.check_corruption_run_options(args)


@requires_sim
def test_public_research_graph_reaches_each_separate_controller(tmp_path):
    _, header, _ = _run_episode(tmp_path, conversation_mode='stateless', cache_mode='explicit',
        max_steps=1, tag='_research_separate', extra_args=(
            '--config', 'hidden_research_dev', '--architecture', 'per-agent', '--world-details',
            '--fake-policy', 'surface-weather'))
    assert len(header['per_agent']) == 2
    for seat in header['per_agent']:
        line = next(line for line in seat['system_prompt'].splitlines()
                    if line.startswith('PUBLIC RESEARCH GRAPH: '))
        graph = json.loads(line.removeprefix('PUBLIC RESEARCH GRAPH: '))
        for node in graph['nodes']:
            if node.get('hide_effect_until_commit'):
                assert 'effect' not in node and 'effects' not in node


@requires_sim
@pytest.mark.parametrize("rich", [False, True])
def test_actual_research_choice_reaches_model_only_after_commit(tmp_path, rich):
    path = _scripted(tmp_path, [
        ('observe', {'agent_id': 0}),
        ('move_to', {'agent_id': 0, 'target_zone': 1}),
        ('wait_for', {'agent_id': 0, 'max_ticks': 1000}),
        ('gather', {'agent_id': 0, 'resource_type': 'GeothermalOre'}),
        ('wait_for', {'agent_id': 0, 'max_ticks': 30}),
        ('move_to', {'agent_id': 0, 'target_zone': 0}),
        ('wait_for', {'agent_id': 0, 'max_ticks': 1000}),
        ('process', {'agent_id': 0, 'input_slot': 0, 'station': 0}),
        ('wait_for', {'agent_id': 0, 'max_ticks': 60}),
        ('deposit', {'agent_id': 0, 'target': 0, 'slot': 1}),
        ('observe', {'agent_id': 0}),
    ])
    flags = ('--world-details',) if rich else ()
    _, header, steps = _run_episode(tmp_path, conversation_mode='stateless', cache_mode='explicit',
        max_steps=11, tag='_research', extra_args=(
            '--config', 'hidden_research_dev', '--fake-policy', f'scripted:{path}', *flags))
    observed = [r for r in steps if r.get('action_name') == 'observe']
    before, after = [json.loads(r['tool_result_content']) for r in (observed[0], observed[-1])]
    if rich:
        line = next(line for line in header['system_prompt'].splitlines()
                    if line.startswith('PUBLIC RESEARCH GRAPH: '))
        graph = json.loads(line.removeprefix('PUBLIC RESEARCH GRAPH: '))
        node = next(n for n in graph['nodes'] if n['id'] == 'thermal_focus')
        assert node['trigger'] == {'type': 'station_deposit', 'item': 'heat_cell'}
        assert node['hide_effect_until_commit'] is True
        assert 'effect' not in node and 'effects' not in node
        assert before['research_unlocked'] == ['survey']
        assert before['research_revealed_effects'] == []
        assert after['research_unlocked'] == ['survey', 'thermal_focus']
        assert after['research_revealed_effects'] == [{'node_id': 'thermal_focus', 'effects': [
            {'type': 'drain_multiplier', 'subsystem': 'thermal', 'multiplier': 0.5}]}]
    else:
        assert 'PUBLIC RESEARCH GRAPH:' not in header['system_prompt']
        assert 'research_unlocked' not in after and 'research_revealed_effects' not in after


@requires_sim
@pytest.mark.parametrize("mode", ["legacy", "details", "geometry"])
def test_world_details_reaches_actual_tool_results_only_when_requested(tmp_path, mode):
    path = _scripted(tmp_path, [
        ("advance_ticks", {"agent_id": 0, "ticks": 3}),
        ("observe", {"agent_id": 0}),
    ])
    rich = mode != "legacy"
    geometry = mode == "geometry"
    flags = ("--world-details", "--world-geometry") if geometry else ("--world-details",) if rich else ()
    _, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit", max_steps=2,
        extra_args=("--config", "cold_snap_dev", "--fake-policy", f"scripted:{path}", *flags),
    )
    assert header.get("world_details", False) is rich
    if not rich:
        assert "world_details" not in header
    row = next(r for r in steps if r.get("action_name") == "advance_ticks")
    payload = json.loads(row["tool_result_content"])
    zone = next(z for z in payload["world"] if z["zone_id"] == 1)
    route = next(r for r in payload["visible_routes"] if r["route_id"] == 0)
    resource = next(r for r in zone["resources"] if r["type"] == "XenofloraSample")
    if rich:
        assert zone["weather_active"] is True
        assert zone["weather_energy_drain_per_tick"] == 0.5
        assert route["movement_speed_multiplier"] == 0.5
        assert route["slowdown_ends_at_tick"] == 6
        assert payload["agent"]["position"] == {"x": 0.0, "y": 0.0}
    else:
        assert "weather_active" not in zone
        assert "weather_energy_drain_per_tick" not in zone
        assert "movement_speed_multiplier" not in route
        assert "slowdown_ends_at_tick" not in route
        assert "position" not in payload["agent"]
    if geometry:
        assert (route["zone_a"], route["zone_b"]) == (0, 1)
        assert route["thaw_level"] >= 0.0
        assert resource["position"] == {"x": 70.0, "y": 0.0}
        assert header["world_geometry"] is True
    else:
        assert "zone_a" not in route and "zone_b" not in route and "thaw_level" not in route
        assert "position" not in resource
        assert "world_geometry" not in header
    assert row["tool_result_chars"] <= row["json_char_limit"]
    assert not row["observation_truncated"]


@requires_sim
@pytest.mark.parametrize("rich", [False, True])
def test_visible_fauna_position_reaches_actual_tool_results_only_with_geometry(tmp_path, rich):
    path = _scripted(tmp_path, [("advance_ticks", {"agent_id": 0, "ticks": 3})])
    flags = ("--world-details", "--world-geometry") if rich else ("--world-details",)
    _, _, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit", max_steps=1,
        extra_args=("--config", "stkm2_1x", "--fake-policy", f"scripted:{path}", *flags),
    )
    row = next(r for r in steps if r.get("action_name") == "advance_ticks")
    payload = json.loads(row["tool_result_content"])
    stalkers = [f for f in payload.get("visible_fauna", []) if f["fauna_type"] == "stalker"]
    assert stalkers
    for stalker in stalkers:
        if rich:
            assert set(stalker["position"]) == {"x", "y"}
        else:
            assert "position" not in stalker
    assert not row["observation_truncated"]


@requires_sim
def test_authored_forager_species_and_birth_follow_model_sight(tmp_path):
    import toml

    config = toml.load(Path(__file__).resolve().parents[2] / "episodes/authored_forager_species_dev.toml")
    script = _scripted(tmp_path, [
        ("advance_ticks", {"agent_id": 0, "ticks": 1}),
        ("advance_ticks", {"agent_id": 0, "ticks": 3}),
    ])
    observations = {}
    for name, sight in (("visible", 100.0), ("limited", 1.0)):
        config["agents"]["perception_range"] = sight
        episode = tmp_path / f"forager_{name}.toml"
        episode.write_text(toml.dumps(config))
        _, _, steps = _run_episode(
            tmp_path, conversation_mode="stateless", cache_mode="explicit", max_steps=2,
            tag=name,
            extra_args=("--config", str(episode), "--fake-policy", f"scripted:{script}",
                        "--world-details", "--world-geometry"),
        )
        rows = [r for r in steps if r.get("action_name") == "advance_ticks"]
        assert len(rows) == 2 and all(not r["observation_truncated"] for r in rows)
        observations[name] = [json.loads(r["tool_result_content"]) for r in rows]

    feeding, birth = observations["visible"]
    assert {f["fauna_type"] for f in feeding["visible_fauna"]} == {"patch_grazer", "ore_mite"}
    resources = {r["type"]: r["quantity"] for z in feeding["world"]
                 if z["zone_id"] == 0 for r in z["resources"]}
    assert resources["XenofloraSample"] == pytest.approx(19.5)
    assert resources["GeothermalOre"] == pytest.approx(19.25)
    assert sum(f["fauna_type"] == "patch_grazer" for f in birth["visible_fauna"]) == 2
    assert any("forager_born" in event for event in birth.get("events", []))
    for view in observations["limited"]:
        assert not view.get("visible_fauna")
        assert all("forager_fed" not in event and "forager_born" not in event
                   and "fauna_spawned" not in event
                   for event in view.get("events", []))
        assert "patch_grazer" not in json.dumps(view) and "ore_mite" not in json.dumps(view)


@requires_sim
def test_seed_carrier_effect_reaches_only_a_sufficiently_visible_model(tmp_path):
    import toml

    config = toml.load(Path(__file__).resolve().parents[2] / "episodes/seed_carrier_dev.toml")
    script = _scripted(tmp_path, [
        ("advance_ticks", {"agent_id": 0, "ticks": 1}),
        ("advance_ticks", {"agent_id": 0, "ticks": 1}),
    ])
    observations = {}
    for name, sight in (("visible", 100.0), ("limited", 2.0)):
        config["agents"]["perception_range"] = sight
        episode = tmp_path / f"carrier_{name}.toml"
        episode.write_text(toml.dumps(config))
        _, header, steps = _run_episode(
            tmp_path, conversation_mode="stateless", cache_mode="explicit", max_steps=2,
            tag=name,
            extra_args=("--config", str(episode), "--fake-policy", f"scripted:{script}",
                        "--world-details", "--world-geometry"),
        )
        rows = [r for r in steps if r.get("action_name") == "advance_ticks"]
        assert len(rows) == 2 and all(not r["observation_truncated"] for r in rows)
        if name == "limited":
            assert "NODE DIRECTORY" not in header["system_prompt"]
        observations[name] = [json.loads(r["tool_result_content"]) for r in rows]

    before, after = observations["visible"]
    carrier = next(f for f in after["visible_fauna"] if f["fauna_type"] == "seed_carrier")
    assert carrier["position"] == {"x": 2.0, "y": 0.0}
    target_before = next(z for z in before["world"] if z["zone_id"] == 1)["resources"][0]
    target_after = next(z for z in after["world"] if z["zone_id"] == 1)["resources"][0]
    assert target_before["quantity"] == 0.0
    assert target_after["quantity"] == pytest.approx(4.0, abs=0.11)
    assert any("seed_carrier_dispersed" in event for event in after.get("events", []))
    for view in observations["limited"]:
        assert all(zone.get("zone_id") != 1 for zone in view.get("world", []))
        assert all(node["node_id"] != target_after["node_id"] for node in view.get("known_nodes", []))
        assert all("seed_carrier_dispersed" not in event for event in view.get("events", []))


@requires_sim
@pytest.mark.parametrize("rich", [False, True])
def test_season_cycle_reaches_actual_tool_results_only_when_requested(tmp_path, rich):
    path = _scripted(tmp_path, [
        ("advance_ticks", {"agent_id": 0, "ticks": 3}),
        ("advance_ticks", {"agent_id": 0, "ticks": 10}),
    ])
    flags = ("--world-details",) if rich else ()
    _, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit", max_steps=2,
        extra_args=("--config", "shared_seasons_dev", "--fake-policy", f"scripted:{path}",
                    "--node-regrowth-rule", "on", *flags),
    )
    assert "rate can change" in header["system_prompt"]
    assert "stays empty for the rest of the episode" not in header["system_prompt"]
    rows = [r for r in steps if r.get("action_name") == "advance_ticks"]
    assert len(rows) == 2
    for row, phase in zip(rows, ("dormancy", "recovery")):
        payload = json.loads(row["tool_result_content"])
        resource = next(r for zone in payload["world"] for r in zone["resources"]
                        if r["type"] == "XenofloraSample")
        if rich:
            assert resource["current_season"] == phase
            assert resource["season_cycle_multipliers"] == pytest.approx([0.0, .5, 1.5, .25])
            assert resource["regen_rate"] == pytest.approx(0.0 if phase == "dormancy" else .0018)
        else:
            assert "current_season" not in resource
            assert "season_cycle_multipliers" not in resource
        assert not row["observation_truncated"]


@requires_sim
@pytest.mark.parametrize("rich", [False, True])
def test_recovery_pulse_reaches_actual_tool_results_only_when_requested(tmp_path, rich):
    import toml

    config = toml.load(Path(__file__).resolve().parents[2] / "episodes/shared_seasons_dev.toml")
    resource = config["resources"][0]
    resource.pop("seasonal_regrowth")
    resource["regen_rate"] = 0.0
    resource["recovery_pulse"] = {"interval_ticks": 8, "amount": 5.0}
    episode = tmp_path / "recovery_pulse.toml"
    episode.write_text(toml.dumps(config))
    path = _scripted(tmp_path, [
        ("advance_ticks", {"agent_id": 0, "ticks": 3}),
        ("advance_ticks", {"agent_id": 0, "ticks": 5}),
    ])
    flags = ("--world-details",) if rich else ()
    _, header, steps = _run_episode(
        tmp_path, conversation_mode="stateless", cache_mode="explicit", max_steps=2,
        extra_args=("--config", str(episode), "--fake-policy", f"scripted:{path}",
                    "--node-regrowth-rule", "on", *flags),
    )
    assert "Recovery pulses" in header["system_prompt"]
    rows = [r for r in steps if r.get("action_name") == "advance_ticks"]
    assert len(rows) == 2
    quantities = []
    for row in rows:
        payload = json.loads(row["tool_result_content"])
        node = next(r for zone in payload["world"] for r in zone["resources"]
                    if r["type"] == "XenofloraSample")
        quantities.append(node["quantity"])
        assert node["regen_rate"] == 0.0
        if rich:
            assert node["recovery_interval_ticks"] == 8
            assert node["recovery_amount"] == pytest.approx(5.0)
        else:
            assert "recovery_interval_ticks" not in node and "recovery_amount" not in node
        assert not row["observation_truncated"]
    assert quantities == pytest.approx([0.0, 5.0])


def test_commander_reference_uses_only_visible_seat_history():
    from surface_commander_policy import SurfaceCommanderPolicy

    rules = ('Outpost is in Zone 0.\nmove_speed=0.5 units/tick\n'
             'gather=15 ticks process=30 ticks\nR0: Z0<->Z1 len=70\n'
             'thermal=0.1/tick power=0.1/tick biofilter=0.1/tick\n')
    def view(aid, tick):
        return {'tick': tick, 'agent': {'id': aid, 'zone': 0, 'energy': 100,
                'max_energy': 100, 'location': {'kind': 'in_zone'},
                'inventory': [{'item': None, 'quantity': 0}]},
                'base': {'subsystems': {'thermal': {'buffer': 10},
                         'power': {'buffer': 20}, 'biofilter': {'buffer': 30}}},
                'available_actions': {'can_gather': [], 'can_move': True},
                'world': [{'zone_id': 1, 'resources': [
                    {'type': 'GeothermalOre', 'accessible': True, 'quantity': 20, 'quality': 1.0}]}]}
    def result(obs):
        return {'type': 'function_call_output', 'output': json.dumps(obs)}
    policy = SurfaceCommanderPolicy()
    request = {'instructions': rules, 'input': []}
    assert policy.decide(request) == ('observe', {'agent_id': 0})
    request['input'] = [result(view(0, 5))]
    assert policy.decide(request) == ('observe', {'agent_id': 1})
    request['input'].append(result(view(1, 8)))
    assert policy.decide(request) == ('move_to', {'agent_id': 0, 'target_zone': 1})
    # Removing one scientist's public history, as compaction can, requires a
    # fresh observation rather than reading an unavailable teammate view.
    request['input'] = [result(view(1, 8))]
    assert policy.decide(request) == ('observe', {'agent_id': 0})
    obs0 = view(0, 5)
    obs0['base']['subsystems']['thermal']['buffer'] = 100
    obs0['base']['subsystems']['biofilter']['buffer'] = 10
    obs0['world'].append({'zone_id': 2, 'resources': [
        {'type': 'XenofloraSample', 'accessible': True, 'quantity': 20, 'quality': 1.0}]})
    request['instructions'] += 'R1: Z0<->Z2 len=70\n'
    request['input'] = [result(obs0), result(view(1, 8))]
    assert policy.decide(request) == ('move_to', {'agent_id': 0, 'target_zone': 2})
    assert SurfaceCommanderPolicy(feedback=False).decide(request) == (
        'move_to', {'agent_id': 0, 'target_zone': 1})
    # Equal-tick views are served in arrival order, avoiding starvation when
    # observations do not advance the simulation clock.
    request['input'] = [result(view(1, 5)), result(view(0, 5))]
    name, args = policy.decide(request)
    assert args['agent_id'] == 1


@requires_sim
@pytest.mark.parametrize('conversation_mode,cache_mode', [('stateless', 'explicit'), ('chained', 'off')])
def test_commander_reference_reaches_real_two_scientist_tools(tmp_path, conversation_mode, cache_mode):
    result, header, rows = _run_episode(
        tmp_path, conversation_mode=conversation_mode, cache_mode=cache_mode, max_steps=6,
        extra_args=('--config', 'level0_1x', '--architecture', 'centralized',
                    '--fake-policy', 'surface-commander', '--world-details'))
    assert result['architecture'] == 'centralized'
    assert header['reference_policy'] == 'surface-commander'
    decisions = [row for row in rows if row.get('model_response') is True
                 and row.get('action_name') != 'compaction']
    assert [(row['action_name'], row['agent_id']) for row in decisions[:2]] == [
        ('observe', 0), ('observe', 1)]
    assert {row['agent_id'] for row in decisions if row.get('dispatched')} == {0, 1}
    assert all(row.get('action_result') not in ('tool_error', 'model_error') for row in decisions)
    from surface_commander_policy import SurfaceCommanderPolicy
    history = []
    for row in rows:
        if row.get('model_response') is not True:
            continue
        if row.get('action_name') == 'compaction':
            history = []
            continue
        assert SurfaceCommanderPolicy().decide({'instructions': header['system_prompt'], 'input': history}) == (
            row['action_name'], json.loads(row.get('tool_args_json') or '{}'))
        if row.get('tool_result_content'):
            history.append({'type': 'function_call_output', 'output': row['tool_result_content']})


@requires_sim
@pytest.mark.local_validation
@pytest.mark.parametrize('charged', (False, True))
def test_seed_carrier_supply_completes_through_model_tools(tmp_path, charged):
    observe = ('observe', {'agent_id': 0})
    gather = ('gather', {'agent_id': 0, 'resource_node': 3})
    process = ('process', {'agent_id': 0, 'input_slot': 0, 'station': 0})
    deposit = ('deposit', {'agent_id': 0, 'slot': 0, 'target': 0})
    if charged:
        calls = [observe] * 61 + [gather] + [observe] * 2 + [process] + [observe] * 2 + [deposit] + [observe] * 260
    else:
        calls = [
            ('advance_ticks', {'agent_id': 0, 'ticks': 121}), gather,
            ('advance_ticks', {'agent_id': 0, 'ticks': 3}), process,
            ('advance_ticks', {'agent_id': 0, 'ticks': 3}), deposit,
            ('advance_ticks', {'agent_id': 0, 'ticks': 500}),
        ]
    script = _scripted(tmp_path, calls, name='seed-carrier-supply.json')
    result, _, steps = _run_episode(
        tmp_path, conversation_mode='stateless', cache_mode='explicit', max_steps=len(calls),
        replay_rate=8 if charged else None, latency_ms=250 if charged else 0,
        tag=f'_seed_carrier_supply_{charged}',
        extra_args=('--config', 'seed_carrier_supply_dev', '--fake-policy', f'scripted:{script}',
                    '--world-details', '--world-geometry'),
    )
    assert result['outcome'] == 'win'
    assert result['scenario_results'][0]['met'] is True
    actions = [row for row in steps if row.get('action_name') in ('gather', 'process', 'deposit')]
    assert [row['action_name'] for row in actions] == ['gather', 'process', 'deposit']
    assert all(row['action_valid'] for row in actions)
    if charged:
        assert all(row['latency_advanced_ticks'] == 2 for row in actions)
    from tools.seat import replay_session

    trace = tmp_path / f"trace_stateless_explicit_{8 if charged else None}_seed_carrier_supply_{charged}.jsonl"
    result_log = tmp_path / f'seed-carrier-{charged}.log'
    result_log.write_text('RESULT_JSON: ' + json.dumps(result) + '\n')
    replayed = replay_session.replay_session(
        replay_session.load_session(trace, result=result_log), log=lambda *_: None)
    assert replayed['passed'], replayed
    assert 'score' in replayed['references']


@requires_sim
def test_flood_route_state_reaches_model_tools_with_matched_initial_views(tmp_path):
    import toml

    episode = Path(__file__).resolve().parents[2] / 'episodes/flood_route_supply_dev.toml'
    config = toml.load(episode)
    config['disasters'] = []
    control = tmp_path / 'no_flood.toml'
    control.write_text(toml.dumps(config))
    script = _scripted(tmp_path, [
        ('observe', {'agent_id': 0}),
        ('advance_ticks', {'agent_id': 0, 'ticks': 120}),
        ('observe', {'agent_id': 0}),
    ], name='flood-route-observe.json')
    worlds = {}
    for name, path in (('flood', episode), ('control', control)):
        _, header, steps = _run_episode(
            tmp_path, conversation_mode='stateless', cache_mode='explicit', max_steps=3,
            tag=f'_flood_route_{name}',
            extra_args=('--config', str(path), '--fake-policy', f'scripted:{script}',
                        '--world-details', '--world-geometry'),
        )
        views = [json.loads(row['tool_result_content']) for row in steps
                 if row.get('action_name') == 'observe']
        assert len(views) == 2
        worlds[name] = (header, views)
    assert worlds['flood'][0]['system_prompt'] == worlds['control'][0]['system_prompt']
    assert worlds['flood'][1][0] == worlds['control'][1][0]
    for name, expected in (('flood', False), ('control', True)):
        routes = {row['route_id']: row for row in worlds[name][1][1]['visible_routes']}
        assert routes[0]['traversable'] is expected
        assert routes[1]['traversable'] is True
        if not expected:
            assert routes[0]['terrain'] == 'flooded'


@requires_sim
@pytest.mark.local_validation
def test_flood_route_supply_completes_through_model_tools(tmp_path):
    script = _scripted(tmp_path, [
        ('advance_ticks', {'agent_id': 0, 'ticks': 140}),
        ('move_to', {'agent_id': 0, 'target_zone': 2}),
        ('advance_ticks', {'agent_id': 0, 'ticks': 15}),
        ('gather', {'agent_id': 0, 'resource_node': 4}),
        ('advance_ticks', {'agent_id': 0, 'ticks': 3}),
        ('move_to', {'agent_id': 0, 'target_zone': 0}),
        ('advance_ticks', {'agent_id': 0, 'ticks': 15}),
        ('process', {'agent_id': 0, 'input_slot': 0, 'station': 0}),
        ('advance_ticks', {'agent_id': 0, 'ticks': 3}),
        ('deposit', {'agent_id': 0, 'slot': 0, 'target': 0}),
        ('advance_ticks', {'agent_id': 0, 'ticks': 500}),
    ], name='flood-route-supply.json')
    result, _, steps = _run_episode(
        tmp_path, conversation_mode='stateless', cache_mode='explicit', max_steps=12,
        tag='_flood_route_supply',
        extra_args=('--config', 'flood_route_supply_dev', '--fake-policy', f'scripted:{script}',
                    '--world-details', '--world-geometry'),
    )
    assert result['outcome'] == 'win' and result['scenario_results'][0]['met'] is True
    actions = [row for row in steps if row.get('action_name') in ('move_to', 'gather', 'process', 'deposit')]
    assert [row['action_name'] for row in actions] == ['move_to', 'gather', 'move_to', 'process', 'deposit']
    assert all(row['action_valid'] for row in actions)
    from tools.seat import replay_session

    trace = tmp_path / 'trace_stateless_explicit_None_flood_route_supply.jsonl'
    result_log = tmp_path / 'flood-route-supply.log'
    result_log.write_text('RESULT_JSON: ' + json.dumps(result) + '\n')
    replayed = replay_session.replay_session(
        replay_session.load_session(trace, result=result_log), log=lambda *_: None)
    assert replayed['passed'] and 'score' in replayed['references'], replayed


@requires_sim
def test_flood_recovery_failure_and_alternate_route_reach_model_tools(tmp_path):
    calls = [
        ('observe', {'agent_id': 0}),
        ('move_to', {'agent_id': 0, 'target_zone': 4}),
        ('advance_ticks', {'agent_id': 0, 'ticks': 140}),
        ('move_to', {'agent_id': 0, 'target_zone': 1}),
        ('observe', {'agent_id': 0}),
        ('move_to', {'agent_id': 0, 'target_zone': 3}),
        ('advance_ticks', {'agent_id': 0, 'ticks': 30}),
        ('observe', {'agent_id': 0}),
    ]
    script = _scripted(tmp_path, calls, name='flood-recovery-tools.json')
    _, _, rows = _run_episode(
        tmp_path, conversation_mode='stateless', cache_mode='explicit', max_steps=len(calls),
        tag='_flood_recovery_tools',
        extra_args=('--config', 'flood_recovery_supply_dev', '--fake-policy', f'scripted:{script}',
                    '--world-details', '--world-geometry'),
    )
    moves = [row for row in rows if row.get('action_name') == 'move_to']
    assert [row['action_result'] for row in moves] == ['pending', 'failed_precondition', 'pending']
    views = [json.loads(row['tool_result_content']) for row in rows
             if row.get('action_name') == 'observe']
    assert views[1]['agent']['last_action_outcome']['result'] == 'failed_precondition'
    assert views[-1]['agent']['zone'] == 3
    routes = {route['route_id']: route['traversable'] for route in views[1]['visible_routes']}
    assert routes[1] is False and routes[2] is False
    assert routes[3] is True and routes[4] is True


@requires_sim
@pytest.mark.parametrize('hint', ('on', 'off'))
def test_flood_and_control_prompts_match_with_explicit_common_hint(tmp_path, hint):
    import toml

    episode = Path(__file__).resolve().parents[2] / 'episodes/flood_recovery_supply_dev.toml'
    config = toml.load(episode)
    config['disasters'] = []
    control = tmp_path / 'no_flood.toml'
    control.write_text(toml.dumps(config))
    script = _scripted(tmp_path, [('observe', {'agent_id': 0})], name='flood-prompt.json')
    prompts, views = [], []
    for name, path in (('flood', episode), ('control', control)):
        _, header, steps = _run_episode(
            tmp_path, conversation_mode='stateless', cache_mode='explicit', max_steps=1,
            tag=f'_flood_prompt_{hint}_{name}',
            extra_args=('--config', str(path), '--fake-policy', f'scripted:{script}',
                        '--condition-header', 'off', '--flood-rules', hint,
                        '--world-details', '--world-geometry'),
        )
        prompts.append(header['system_prompt'])
        views.append(json.loads(next(row['tool_result_content'] for row in steps
                                     if row.get('action_name') == 'observe')))
    assert prompts[0] == prompts[1]
    assert views[0] == views[1]
    assert ('Routes can FLOOD mid-episode' in prompts[0]) is (hint == 'on')
