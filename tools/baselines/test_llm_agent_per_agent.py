"""The per-agent architecture end to end against the real thaw-sim (USD 0).

Drives llm_agent.main() with --provider fake and --architecture per-agent on
the paused, replay and injected clocks, plus the heuristic fake policy's
survival check against RoundRobinPolicy on latstress_1x in both
architectures. The pure-helper tests at the bottom need no sim.

Skips the sim tests when the thaw-sim binary is not built (THAW_SIM_BINARY
or target/{debug,release}/thaw-sim).
"""

from __future__ import annotations

import asyncio
import contextlib
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace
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


def _run(tmp_path, *, tag, config="level1_1x", architecture="per-agent",
         policy="heuristic", max_steps=40, seed=1, extra_args=()):
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py",
        "--provider", "fake",
        "--model", "openai.gpt-5.6-fake",
        "--config", config,
        "--seed", str(seed),
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", architecture,
        "--fake-policy", policy,
        "--max-steps", str(max_steps),
        "--step-log", str(trace),
        "--run-id", f"per-agent/{tag}/seed-{seed}",
        "--wall-timeout", "900",
        *extra_args,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    stdout = out.getvalue()
    lines = [l for l in stdout.splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, stdout[-2000:]
    result = json.loads(lines[0][len("RESULT_JSON: "):])
    rows = [json.loads(l) for l in trace.read_text().splitlines() if l.strip()]
    header = [r for r in rows if r.get("record_type") == "episode_header"]
    steps = [r for r in rows if r.get("record_type") == "step"]
    assert len(header) == 1
    return result, header[0], steps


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


def _model_rows(steps):
    return [r for r in steps if r.get("model_response")]


def _assert_per_agent_common(result, header, steps, *, agent_count=2):
    assert result["architecture"] == "per-agent"
    assert header["architecture"] == "per-agent"
    assert header["agent_count"] == result["agent_count"] == agent_count
    per_agent = result["per_agent"]
    assert sorted(per_agent) == [str(a) for a in range(agent_count)]
    # One conversation per scientist, each with its own cache key and prompt.
    keys = {entry["prompt_cache_key"] for entry in header["per_agent"]}
    assert len(keys) == agent_count
    assert len({e["system_prompt_sha256"] for e in header["per_agent"]}) == agent_count
    assert "agent_id" not in json.dumps(header["tool_schema"])
    assert header["system_prompt"].startswith("ARCHITECTURE: per-agent. You control scientist 0")
    assert "You control scientist 0 only. Your teammates choose their own actions." in header["system_prompt"]
    assert "You control all" not in header["system_prompt"]
    # Every row but the team's final row carries a real scientist id.
    assert steps[-1]["action_name"] in ("terminal_state", "final_state")
    assert steps[-1]["agent_id"] == -1
    assert {r["agent_id"] for r in steps[:-1]} <= set(range(agent_count))
    for agent_id in range(agent_count):
        own = [r for r in steps[:-1] if r["agent_id"] == agent_id]
        assert own, agent_id
        # Compaction and truncation-retry rows do not consume a step.
        consumed = [r for r in own if r.get("action_name") != "compaction"
                    and r.get("action_result") != "truncated_output_retry"]
        assert per_agent[str(agent_id)]["steps"] == len(consumed)
        assert [r["step"] for r in consumed] == list(range(len(consumed)))
    # Token totals equal the trace sums, per scientist and for the team.
    for key in ("tokens_prompt", "tokens_completion", "tokens_cached",
                "tokens_cache_write"):
        team = sum(int(r.get(key, 0) or 0) for r in _model_rows(steps))
        assert result[key] == team, key
        for agent_id in range(agent_count):
            own = sum(int(r.get(key, 0) or 0) for r in _model_rows(steps)
                      if r["agent_id"] == agent_id)
            assert result["per_agent"][str(agent_id)][key] == own, (key, agent_id)
    assert result["steps"] == sum(e["steps"] for e in per_agent.values()) + 1
    # Gate: the team aggregate plus one block per scientist.
    gate = result["gate"]
    assert sorted(gate["per_agent"]) == [str(a) for a in range(agent_count)]
    team_dispatches = sum(
        gate["per_agent"][str(a)]["realized_dispatch_count"] for a in range(agent_count)
    )
    assert gate["realized_dispatch_count"] == team_dispatches


@requires_sim
@pytest.mark.parametrize("config", ["level1_1x", "fog_r60_1x"])
def test_actual_model_requests_start_from_the_controlled_scientist(tmp_path, config):
    calls = []
    base = llm_agent.FakeResponsesClient

    class Recording(base):
        def _create(self, **kwargs):
            parts = [kwargs.get("instructions") or ""]
            for item in kwargs.get("input") or []:
                if item.get("role") in ("developer", "system"):
                    content = item.get("content") or []
                    parts.extend([content] if isinstance(content, str) else
                                 [block.get("text", "") for block in content])
            calls.append("\n".join(parts))
            return super()._create(**kwargs)

    with mock.patch.object(llm_agent, "FakeResponsesClient", Recording):
        _run(tmp_path, tag="scoped", config=config, policy="surface-feedback", max_steps=2,
             extra_args=("--mantle-conversation-mode", "stateless", "--mechanics-in-system-prompt"))
    assert calls
    seen = set()
    for text in calls:
        seat = 0 if "ARCHITECTURE: per-agent. You control scientist 0 only." in text else 1
        seen.add(seat)
        assert text.lstrip().startswith(f"ARCHITECTURE: per-agent. You control scientist {seat} only.")
        assert f"You control scientist {seat} only. Your teammates choose their own actions." in text
        assert "You control all" not in text
        assert f"AGENT {seat} (you commanded this agent)" in text
        assert f"AGENT {1-seat} (you commanded this agent)" not in text
        assert "fill the four slots" not in text
    assert seen == {0, 1}


@requires_sim
@pytest.mark.parametrize("fogged", [False, True])
def test_actual_requests_bind_all_constant_mechanics_and_tools_to_own_roles(tmp_path, fogged):
    import math
    import tomllib
    import toml

    root = Path(__file__).resolve().parents[2]
    with (root / "episodes/level1_1x.toml").open("rb") as stream:
        config = tomllib.load(stream)
    config["agents"].update(inventory_slots_by_agent=[1, 3],
        movement_speed_multipliers=[1.0, 2.0], gather_speed_multipliers=[1.0, 2.0],
        process_speed_multipliers=[1.0, 2.0], perception_ranges=[20.0, 20.0] if fogged else [10000.0, 10000.0])
    path = tmp_path / "own_roles.toml"
    path.write_text(toml.dumps(config))
    calls = []
    base = llm_agent.FakeResponsesClient

    class Recording(base):
        def _create(self, **kwargs):
            parts = [kwargs.get("instructions") or ""]
            for item in kwargs.get("input") or []:
                if item.get("role") in ("developer", "system"):
                    content = item.get("content") or []
                    parts.extend([content] if isinstance(content, str) else
                                 [block.get("text", "") for block in content])
            calls.append(("\n".join(parts), kwargs["tools"]))
            return super()._create(**kwargs)

    with mock.patch.object(llm_agent, "FakeResponsesClient", Recording):
        _run(tmp_path, tag="own_roles", config=str(path), max_steps=2,
             extra_args=("--mantle-conversation-mode", "stateless", "--mechanics-in-system-prompt"))
    seen = set()
    for text, tools in calls:
        seat = 0 if "ARCHITECTURE: per-agent. You control scientist 0 only." in text else 1
        seen.add(seat)
        mechanics = json.loads(text.split(llm_agent.MECHANICS_BLOCK_HEADER + "\n", 1)[1])
        multiplier = [1, 2][seat]
        gather = math.ceil(config["params"]["gather_duration"] / multiplier)
        process = math.ceil(config["params"]["process_duration"] / multiplier)
        assert mechanics["inventory_slots"] == [1, 3][seat]
        assert mechanics["movement_speed_units_per_tick"] == config["params"]["movement_speed"] * multiplier
        assert mechanics["gather_duration_ticks"] == gather
        assert mechanics["process_duration_ticks"] == process
        assert mechanics["process_duration_ticks_power_offline"] == 2 * process
        assert f"~{2*process} ticks instead of {process}" in text
        descriptions = {t["name"]:t["description"] for t in tools}
        assert f"Takes {gather} ticks" in descriptions["gather"]
        assert f"Takes {process} ticks" in descriptions["process"]
    assert seen == {0, 1}


def _command_rows(steps, agent_id):
    return [
        r for r in steps
        if r.get("agent_id") == agent_id
        and r.get("action_name") in llm_agent._DISPATCH_ACTION_TOOLS
        and (r.get("tool_metadata") or {}).get("tick_after") is not None
    ]


@requires_sim
@pytest.mark.parametrize("architecture, expected_seats", [
    ("per-agent", {0, 1}),
    ("centralized", {-1}),
])
def test_model_seat_budget_stops_before_dispatch(tmp_path, architecture, expected_seats):
    result, _header, steps = _run(
        tmp_path, tag=f"budget-{architecture}", architecture=architecture,
        max_steps=3, extra_args=(
            "--seat-model-budget-usd", "0.000001",
            "--seat-model-budget-pricing", "legacy_flat",
        ),
    )
    assert result["outcome"] == "seat_model_budget_exhausted"
    assert result["stop_reason"] == "seat_model_budget_exhausted"
    budget = result["seat_model_budget"]
    assert budget["limit_usd"] == 0.000001
    assert budget["pricing_basis"] == "legacy_flat"
    assert budget["price_in_per_mtok"] > 0
    assert budget["price_out_per_mtok"] > 0
    assert set(budget["exhausted_seats"]) == expected_seats
    assert {int(seat) for seat in budget["spent_usd_by_seat"]} == expected_seats
    assert all(cost >= budget["limit_usd"] for cost in budget["spent_usd_by_seat"].values())
    responses = [row for row in steps if row.get("model_response")]
    assert {row["agent_id"] for row in responses} == expected_seats
    assert all(row["action_result"] == "seat_model_budget_exhausted" for row in responses)
    assert not any(row.get("dispatched") for row in steps)
    assert result["tokens_prompt"] == sum(row["tokens_prompt"] for row in responses)
    assert result["tokens_completion"] == sum(row["tokens_completion"] for row in responses)
    for seat in expected_seats:
        seat_rows = [row for row in responses if row["agent_id"] == seat]
        expected_cost = sum(llm_agent.seat_model_call_cost(
            SimpleNamespace(
                prompt_tokens=row["tokens_prompt"],
                completion_tokens=row["tokens_completion"],
            ), model=row["model"], basis="legacy_flat",
        ) for row in seat_rows)
        assert budget["spent_usd_by_seat"][str(seat)] == pytest.approx(expected_cost)


@requires_sim
def test_uncapped_result_keeps_legacy_budget_fields_absent(tmp_path):
    result, _header, _steps = _run(
        tmp_path, tag="uncapped", architecture="centralized", max_steps=1,
    )
    assert "seat_model_budget" not in result
    assert "stop_reason" not in result


@requires_sim
def test_zero_model_seat_budget_sends_no_model_request(tmp_path):
    result, _header, steps = _run(
        tmp_path, tag="zero-budget", architecture="centralized", max_steps=3,
        extra_args=("--seat-model-budget-usd", "0"),
    )
    assert result["stop_reason"] == "seat_model_budget_exhausted"
    assert result["seat_model_budget"]["spent_usd_by_seat"] == {"-1": 0.0}
    assert not any(row.get("model_response") for row in steps)


def test_model_seat_budget_cost_uses_cache_aware_campaign_terms():
    usage = SimpleNamespace(
        prompt_tokens=1000, completion_tokens=50,
        cached_tokens=400, cache_write_tokens=100,
    )
    assert llm_agent.seat_model_call_cost(
        usage, model="openai.gpt-5.6-terra", basis="bedrock_list",
    ) == pytest.approx(llm_agent.call_cost_usd(
        "openai.gpt-5.6-terra", 1000, 50,
        cached_tokens=400, cache_write_tokens=100,
        basis="bedrock_list",
    ))
    assert llm_agent.seat_model_call_cost(
        usage, model="synthetic", basis="legacy_flat",
        price_in=1.0, price_out=2.0,
    ) == pytest.approx(0.0011)


@requires_sim
def test_per_agent_paused_rounds_share_one_tick(tmp_path):
    result, header, steps = _run(
        tmp_path, tag="paused", config="latstress_1x", max_steps=40,
    )
    _assert_per_agent_common(result, header, steps)
    assert result["clock_mode"] == "paused"
    assert result["clock_parameters"]["mode"] == "paused"
    assert result["clock_parameters"]["tick_rate_hz"] is None
    assert result["clock_diagnostics"]["charges_match"]
    assert result["latency_replay_total_ticks"] == 0
    # The clock tools exist on the paused clock and pass one scientist's turn.
    names = {t["function"]["name"] for t in header["tool_schema"]}
    assert {"advance_ticks", "wait_for"} <= names
    # Commands landing on one tick went out in one batch: same tick_before,
    # one tick advanced, sent in agent-id order.
    by_tick = {}
    for agent_id in (0, 1):
        for row in _command_rows(steps, agent_id):
            by_tick.setdefault(row["tick_before"], []).append(row)
    shared = [rows for rows in by_tick.values() if len(rows) > 1]
    assert shared, "expected at least one round where both scientists commanded"
    for rows in shared:
        assert {r["tick_after"] for r in rows} == {rows[0]["tick_before"] + 1}
        order = [r["agent_id"] for r in steps if r in rows]
        assert order == sorted(order)
    # On the stopped clock a command is answered on the next tick and the
    # scientist decides again there: back-to-back commands are one tick apart.
    for agent_id in (0, 1):
        own = [r for r in steps if r.get("agent_id") == agent_id]
        for prev, nxt in zip(own, own[1:]):
            if prev in _command_rows(steps, agent_id) and nxt in _command_rows(steps, agent_id):
                assert nxt["tick_before"] == prev["tick_after"]
    # No scientist takes two turns on one tick.
    for agent_id in (0, 1):
        decided = [r["tick_before"] for r in _command_rows(steps, agent_id)]
        assert len(decided) == len(set(decided))


@requires_sim
def test_per_agent_replay_charges_each_scientist_its_own_latency(tmp_path):
    result, header, steps = _run(
        tmp_path, tag="replay", config="latstress_1x", max_steps=40,
        extra_args=("--latency-replay-rate", "40", "--fake-latency-ms", "50",
                    "--mantle-conversation-mode", "stateless",
                    "--mantle-cache-mode", "implicit"),
    )
    _assert_per_agent_common(result, header, steps)
    assert result["clock_mode"] == "latency_replay"
    assert result["clock_parameters"]["latency_replay_rate_hz"] == 40.0
    assert result["clock_diagnostics"]["charges_match"]
    assert result["clock_diagnostics"]["precise_inputs_match"]
    assert result["clock_diagnostics"]["precise_input_rows"] > 0
    measured_rows = [r for r in steps if r.get("clock_billed")]
    assert all(r["decision_timing"]["requests"] for r in measured_rows)
    assert all(r["clock_input"]["measured_ms"] > 0 for r in measured_rows)
    names = {t["function"]["name"] for t in header["tool_schema"]}
    assert not names & {"advance_ticks", "wait_for"}
    billed = [r for r in steps if r.get("clock_billed")]
    assert len(billed) == len([r for r in _model_rows(steps) if r["agent_id"] >= 0
                               and r.get("action_name") != "compaction"])
    assert all(r["latency_advanced_ticks"] >= 1 for r in billed)
    for agent_id in (0, 1):
        charged = sum(r["latency_advanced_ticks"] for r in billed if r["agent_id"] == agent_id)
        assert result["per_agent"][str(agent_id)]["latency_charged_ticks"] == charged
        assert result["gate"]["per_agent"][str(agent_id)]["latency_charged_ticks"] == charged
    assert result["latency_replay_total_ticks"] == sum(
        r["latency_advanced_ticks"] for r in billed
    )
    # A command lands its charge after the tick its scientist decided on.
    # The scientist decides on the tick its previous result was observed
    # (a command's result tick, or the tick an observe was answered), so
    # the landing tick is that tick plus the charge.
    pairs = 0
    for agent_id in (0, 1):
        own = [r for r in steps if r.get("agent_id") == agent_id]
        commands = _command_rows(steps, agent_id)
        for prev, nxt in zip(own, own[1:]):
            if nxt in commands and (prev in commands or prev["action_name"] == "observe"):
                pairs += 1
                assert nxt["tick_before"] == prev["tick_after"] + nxt["latency_advanced_ticks"]
    assert pairs > 0


@requires_sim
def test_per_agent_injected_arm_draws_one_stream_per_scientist(tmp_path):
    values = [100.0, 250.0, 400.0]
    pool = _write_pool(tmp_path, values)
    rate = 20.0
    result, header, steps = _run(
        tmp_path, tag="injected", config="latstress_1x", max_steps=30,
        extra_args=("--latency-replay-rate", str(rate), "--fake-latency-ms", "5",
                    "--injected-latency-file", str(pool),
                    "--injected-latency-seed", "11"),
    )
    _assert_per_agent_common(result, header, steps)
    assert result["clock_mode"] == "injected_latency"
    assert result["clock_diagnostics"]["precise_inputs_match"]
    assert result["clock_parameters"]["injected_latency_seed"] == 11
    assert result["clock_diagnostics"]["charges_match"]
    assert result["gate"]["mode"] == "injected_latency"
    billed = [r for r in steps if r.get("clock_billed")]
    assert billed and all(r["injected_latency_ms"] in values for r in billed)
    assert all(r.get("injected_latency_ms") is None for r in steps if not r.get("clock_billed"))
    # Each scientist draws its own deterministic stream (seed 11, stream id).
    for agent_id in (0, 1):
        draws = [r["injected_latency_ms"] for r in billed if r["agent_id"] == agent_id]
        sampler = llm_agent.make_injected_sampler(values, 11, stream=agent_id)
        assert draws == [sampler() for _ in draws]
        carry = 0.0
        for row in [r for r in billed if r["agent_id"] == agent_id]:
            ticks, carry = llm_agent.latency_replay_ticks(
                row["injected_latency_ms"] / 1000.0, rate, carry
            )
            assert row["latency_advanced_ticks"] == ticks


@requires_sim
def test_per_agent_pins_the_scientist_and_rejects_undeclared_tools(tmp_path):
    """A model that names another scientist still commands its own; a clock
    tool in a latency arm is rejected without moving the sim."""
    turn = lambda i, name, args: {"output": [  # noqa: E731
        {"type": "function_call", "id": f"fc-{i}", "call_id": f"c{i}",
         "name": name, "arguments": json.dumps(args)},
    ]}
    script = {"agents": {
        "0": [turn(0, "move_to", {"agent_id": 1, "target_zone": 1}),
              turn(1, "advance_ticks", {"ticks": 50}),
              turn(2, "observe", {})],
        "1": [turn(0, "observe", {}), turn(1, "observe", {}), turn(2, "observe", {})],
    }}
    path = tmp_path / "script.json"
    path.write_text(json.dumps(script))
    result, header, steps = _run(
        tmp_path, tag="pinned", policy=f"scripted:{path}", max_steps=3,
        extra_args=("--latency-replay-rate", "2.0", "--fake-latency-ms", "5"),
    )
    moves = [r for r in steps if r.get("action_name") == "move_to"]
    assert len(moves) == 1
    assert moves[0]["agent_id"] == 0
    assert moves[0]["tool_metadata"]["acting_agent_id"] == 0
    undeclared = [r for r in steps if r.get("action_name") == "advance_ticks"]
    assert undeclared and undeclared[0]["action_result"] == "undeclared_tool_call"
    assert undeclared[0]["tick_after"] == undeclared[0]["tick_before"]


@requires_sim
def test_centralized_heuristic_policy_runs_and_records_the_architecture(tmp_path):
    result, header, steps = _run(
        tmp_path, tag="central", architecture="centralized", max_steps=40,
    )
    assert result["architecture"] == "centralized"
    assert header["architecture"] == "centralized"
    assert "per_agent" not in result and "per_agent" not in result["gate"]
    assert '"agent_id"' in json.dumps(header["tool_schema"])
    commanded = {r["agent_id"] for r in steps if r.get("action_name") in ("move_to", "gather")}
    assert commanded == {0, 1}
    assert result["gate"]["realized_dispatch_count"] > 0


@requires_sim
def test_per_agent_trace_tokens_match_result_when_the_episode_ends_mid_decision(tmp_path):
    """Run latstress_1x to the base's death with long injected latencies, so
    at the end some scientist has a billed decision that has not landed. Its
    row is flushed as decision_not_landed and the trace token sums equal the
    RESULT_JSON totals, per scientist and for the team."""
    pool = _write_pool(tmp_path, [4000.0, 9000.0, 15000.0])
    result, header, steps = _run(
        tmp_path, tag="undelivered", config="latstress_1x", max_steps=0,
        extra_args=("--latency-replay-rate", "2.0", "--fake-latency-ms", "1",
                    "--injected-latency-file", str(pool),
                    "--injected-latency-seed", "3"),
    )
    assert result["outcome"] == "loss"
    flushed = [r for r in steps if r.get("action_result") == "decision_not_landed"]
    assert flushed, "expected a decision still pending when the base died"
    for row in flushed:
        assert row["agent_id"] in (0, 1)
        assert row["dispatched"] is False
        assert row["decision_status"] in (
            "not_landed", "command_not_sent", "answer_not_delivered",
            "landed_not_recorded",
        )
        assert row["scheduler_stop"] == "finished"
        assert row["land_tick"] >= row["decided_tick"]
        assert row["tokens_prompt"] > 0
    # At most one flushed row per scientist, and the team's final row stays last.
    assert len({r["agent_id"] for r in flushed}) == len(flushed)
    assert steps[-1]["agent_id"] == -1
    _assert_per_agent_common(result, header, steps)
    for agent_id in (0, 1):
        own_billed = [r for r in steps if r.get("clock_billed") and r["agent_id"] == agent_id]
        assert result["per_agent"][str(agent_id)]["latency_charged_ticks"] == sum(
            r["latency_advanced_ticks"] for r in own_billed
        )


# ---------------------------------------------------------------------------
# Survival: the heuristic fake policy is a competent controller.
# ---------------------------------------------------------------------------

@requires_sim
@pytest.mark.local_validation
def test_heuristic_policy_outlives_roundrobin_on_latstress_in_both_architectures(tmp_path):
    """On the stopped clock, with no step cap, RoundRobinPolicy sends
    malformed arguments and deposits nothing: per agent the clock still moves
    one tick per round and the base dies when its buffers drain; centralized,
    only accepted dispatches move the clock, so it barely moves at all. The
    heuristic policy keeps the outpost alive several times longer in both
    architectures, and the two architectures land close to each other."""
    rr_per_agent, _, _ = _run(
        tmp_path, tag="rr_pa", config="latstress_1x", policy="roundrobin",
        max_steps=0,
    )
    rr_central, _, _ = _run(
        tmp_path, tag="rr_c", config="latstress_1x", policy="roundrobin",
        architecture="centralized", max_steps=2000,
    )
    h_per_agent, _, _ = _run(
        tmp_path, tag="h_pa", config="latstress_1x", max_steps=0,
    )
    h_central, _, _ = _run(
        tmp_path, tag="h_c", config="latstress_1x", architecture="centralized",
        max_steps=0,
    )
    print(
        "latstress_1x seed 1 survival_ticks:",
        {"roundrobin_per_agent": rr_per_agent["survival_ticks"],
         "roundrobin_centralized_2000_steps": rr_central["survival_ticks"],
         "heuristic_per_agent": h_per_agent["survival_ticks"],
         "heuristic_centralized": h_central["survival_ticks"]},
    )
    assert rr_per_agent["outcome"] == "loss"
    assert rr_per_agent["gate"]["realized_dispatch_count"] == 0
    assert rr_central["survival_ticks"] < 50
    for heuristic in (h_per_agent, h_central):
        assert heuristic["survival_ticks"] >= 2 * rr_per_agent["survival_ticks"]
        assert heuristic["gate"]["realized_dispatch_count"] > 100
    gap = abs(h_per_agent["survival_ticks"] - h_central["survival_ticks"])
    assert gap <= 0.25 * max(h_per_agent["survival_ticks"], h_central["survival_ticks"])


# ---------------------------------------------------------------------------
# Pure helpers (no sim)
# ---------------------------------------------------------------------------

def _tools(**kwargs):
    base = dict(synchronous=True, sync_tool_mode="nonblocking",
                gather_duration=3, process_duration=5)
    base.update(kwargs)
    return llm_agent.build_tools(2, **base)


def test_per_agent_schema_drops_agent_id_and_keeps_the_tool_set():
    central = _tools()
    mine = _tools(controlled_agent_id=1)
    assert [t["function"]["name"] for t in mine] == [t["function"]["name"] for t in central]
    for tool in mine:
        params = tool["function"]["parameters"]
        assert "agent_id" not in params["properties"]
        assert "agent_id" not in params.get("required", [])
        assert "scientist 1" in tool["function"]["description"].lower() or tool["function"]["name"] == "get_rules"
    # The centralized schema is untouched by building a per-agent one.
    assert central == _tools()
    replay = _tools(latency_replay=True, controlled_agent_id=0)
    assert "advance_ticks" not in {t["function"]["name"] for t in replay}


def test_authored_interaction_tool_is_opt_in_and_uses_the_current_offer_id():
    ordinary = _tools()
    authored = _tools(interactions=True)
    central = {tool["function"]["name"]: tool["function"] for tool in authored}
    assert "interact" not in {tool["function"]["name"] for tool in ordinary}
    assert "interact" in llm_agent.COMMAND_TOOLS
    assert "interact" in llm_agent._OBSERVATION_TOOLS
    assert "interact" in llm_agent._DISPATCH_ACTION_TOOLS
    assert central["interact"]["parameters"]["required"] == [
        "agent_id", "interaction_id",
    ]
    field = central["interact"]["parameters"]["properties"]["interaction_id"]
    assert field["minimum"] == 0 and field["maximum"] == 4_294_967_295
    assert "current available_actions.can_interact offer" in field["description"]

    own = _tools(controlled_agent_id=1, interactions=True)
    tool = next(tool["function"] for tool in own
                if tool["function"]["name"] == "interact")
    assert "agent_id" not in tool["parameters"]["properties"]
    assert tool["parameters"]["required"] == ["interaction_id"]
    assert "scientist 1" in tool["description"]


def test_assigned_latency_only_charges_a_current_available_interaction():
    class Bridge:
        def __init__(self, offers):
            self.offers = offers

        def get_latest_observation(self, agent_id):
            assert agent_id == 0
            return {"available_actions": {"can_interact": self.offers}}

    def charge(offers):
        loop = object.__new__(llm_agent.AgentLoop)
        loop.ep = SimpleNamespace(
            assigned_latency_ticks=12,
            env=SimpleNamespace(
                _agent_count=1,
                episode_info={},
                bridge=Bridge(offers),
            ),
        )
        loop.agent_id = 0
        loop.active_tool_names = {"interact"}
        call = SimpleNamespace(function=SimpleNamespace(
            name="interact", arguments='{"interaction_id": 7}',
        ))
        return loop.assigned_charge(call)

    assert charge([]) == 0
    assert charge([{"interaction_id": 7, "available": False}]) == 0
    assert charge([{"interaction_id": 7, "available": True}]) == 12


def test_per_agent_system_prompt_names_the_scientist_and_leaves_centralized_alone():
    central = llm_agent.build_system_message("PROMPT", clock_mode="paused")
    mine = llm_agent.build_system_message(
        "PROMPT", clock_mode="paused", controlled_agent_id=2, agent_count=4,
    )
    assert mine.startswith("ARCHITECTURE: per-agent. You control scientist 2 only.")
    assert "scientists 0, 1, 3" in mine
    assert "Every tool acts on your scientist." in mine
    assert "Each tool call commands one agent." in central
    assert "Each tool call commands one agent." not in mine
    assert central == llm_agent.build_system_message("PROMPT", clock_mode="paused")
    replay = llm_agent.build_system_message(
        "PROMPT", clock_mode="latency_replay", controlled_agent_id=0, agent_count=2,
    )
    assert "charged to you alone" in replay and "scientist 1)" in replay


def test_run_coroutine_sync_works_inside_a_running_loop():
    async def value():
        await asyncio.sleep(0)
        return 7

    assert llm_agent.run_coroutine_sync(value()) == 7

    async def outer():
        return llm_agent.run_coroutine_sync(value())

    assert asyncio.run(outer()) == 7


def test_cli_requires_the_paused_nonblocking_clock_for_per_agent():
    argv = ["llm_agent.py", "--provider", "fake", "--model", "m",
            "--architecture", "per-agent"]
    with mock.patch.object(sys, "argv", argv), \
            mock.patch.object(llm_agent, "run_agent") as run_agent, \
            contextlib.redirect_stderr(io.StringIO()), \
            pytest.raises(SystemExit):
        llm_agent.main()
    run_agent.assert_not_called()
    captured = {}
    argv = ["llm_agent.py", "--provider", "fake", "--model", "m",
            "--architecture", "per-agent", "--synchronous", "--no-realtime",
            "--fake-policy", "heuristic"]
    with mock.patch.object(sys, "argv", argv), \
            mock.patch.object(llm_agent, "run_agent",
                              side_effect=lambda a: captured.update(vars(a))):
        llm_agent.main()
    assert captured["architecture"] == "per-agent"
    assert captured["sync_tool_mode"] == "nonblocking"


def test_per_agent_prompt_cache_keys_are_distinct():
    assert llm_agent.per_agent_prompt_cache_key("run/1", None) == "run/1"
    assert llm_agent.per_agent_prompt_cache_key("run/1", 3) == "run/1/agent-3"
    assert llm_agent.per_agent_prompt_cache_key(None, 3) is None


class _RowSink:
    def __init__(self):
        self.rows = []

    def log(self, **record):
        self.rows.append(record)


def _stub_episode(sink):
    from types import SimpleNamespace

    args = SimpleNamespace(
        model="m", config="c", seed=1, prompt_variant="v", synchronous=True,
        condition_id="cond",
    )
    return SimpleNamespace(
        args=args, env=SimpleNamespace(bridge=None), step_logger=sink,
        wall_budget=0, finished=False, infrastructure_error=None,
        observation_contract_overflow=None, last_tick=17,
        current_buffer_snapshot=lambda: None,
        current_corruption_state=lambda: None,
    )


def _act_turn(name, tokens_prompt, tokens_completion):
    from types import SimpleNamespace

    call = SimpleNamespace(
        id="c1", function=SimpleNamespace(name=name, arguments="{}"),
    )
    return llm_agent.Turn(
        "act",
        assistant_msg=SimpleNamespace(content="why", tool_calls=[call]),
        provider_extra={"tokens_cached": 3, "tokens_cache_write": 1,
                        "clock_billed": True, "latency_advanced_ticks": 5},
        tokens_prompt=tokens_prompt, tokens_completion=tokens_completion,
        api_messages=[{}, {}], step_wall_start=0.0, inference_wall_ms=12.34,
    )


@pytest.mark.parametrize("ending_tick,after,expected",[(16,17,False),(17,17,False),(18,18,True)])
def test_terminal_tool_acknowledgement_is_not_a_world_dispatch(ending_tick,after,expected,monkeypatch):
    sink=_RowSink();ep=_stub_episode(sink);ep.total_reward=0.0
    ep.mechanics_in_system_prompt=False;ep.outcome_currency=None
    monkeypatch.setattr(llm_agent,"_observation_json_content",lambda *a,**k:"{}")
    ctx=SimpleNamespace(_total_tokens=lambda:0,add_message=lambda _:None,
        available_budget_for_content=lambda:1000,summary=SimpleNamespace(update=lambda *a:None))
    loop=llm_agent.AgentLoop(ep,provider=SimpleNamespace(record_tool_output=lambda *a:None),ctx=ctx,tools=[],agent_id=0)
    turn=_act_turn("move_to",100,7)
    result=SimpleNamespace(reward=1.0,finished=True,metadata=dict(outcome="loss",survival_ticks=ending_tick,
        tick_before=17,tick_after=after,action_result="finished"))
    loop.record_tool_result(turn,turn.assistant_msg.tool_calls[0],"move_to",{"agent_id":0},result,"Episode ended")
    [row]=sink.rows
    assert row["extra"]["dispatched"] is expected
    assert loop.dispatch_ticks == ([17] if expected else [])
    assert row["tokens_prompt"] == 100 and row["tokens_completion"] == 7
    assert row["extra"]["clock_billed"] is True
    assert ep.total_reward == 1.0


def test_decisions_discarded_by_a_halt_are_flushed_with_their_tokens():
    """One scientist's call fails (halt) while the other's succeeded: the
    succeeding decision never lands, and flush_undelivered writes its row
    with its tokens. A loop with nothing pending writes nothing."""
    from types import SimpleNamespace

    sink = _RowSink()
    ep = _stub_episode(sink)
    ctx = SimpleNamespace(_total_tokens=lambda: 0)
    loops = {
        a: llm_agent.AgentLoop(ep, provider=None, ctx=ctx, tools=[], agent_id=a)
        for a in (0, 1)
    }
    loops[0].decide = lambda **_: _act_turn("gather", 100, 7)
    loops[0].pending_charge = 5
    loops[1].decide = lambda **_: llm_agent.Turn("break")
    runner = llm_agent.PerAgentRunner(ep, loops, max_steps=0, parallel=False)
    decisions = runner.decide([0, 1], 17)
    assert all(d.halt for d in decisions.values())
    assert runner.flush_undelivered("halted") == 1
    assert runner.flush_undelivered("halted") == 0
    [row] = sink.rows
    assert row["agent_id"] == 0
    assert row["action_name"] == "gather"
    assert row["action_result"] == "decision_not_landed"
    assert row["tokens_prompt"] == 100 and row["tokens_completion"] == 7
    assert row["tick_before"] == 17
    extra = row["extra"]
    assert extra["tokens_cached"] == 3 and extra["tokens_cache_write"] == 1
    assert extra["decision_status"] == "not_landed"
    assert extra["decided_tick"] == 17 and extra["land_tick"] == 22
    assert extra["scheduler_stop"] == "halted"
    assert extra["dispatched"] is False
    assert loops[0].step == 1 and loops[1].step == 0


def test_a_recorded_decision_is_not_flushed_again():
    from types import SimpleNamespace

    sink = _RowSink()
    ep = _stub_episode(sink)
    ctx = SimpleNamespace(_total_tokens=lambda: 0, add_message=lambda m: None)
    loop = llm_agent.AgentLoop(
        ep, provider=SimpleNamespace(record_tool_output=lambda *a: None),
        ctx=ctx, tools=[], agent_id=0,
    )
    turn = _act_turn("gather", 10, 2)
    loop.decide = lambda **_: turn
    runner = llm_agent.PerAgentRunner(ep, {0: loop}, max_steps=0, parallel=False)
    runner.decide([0], 17)
    # The tool call is rejected at landing: its row is written then.
    loop._tool_text_row(turn, turn.assistant_msg.tool_calls[0], "gather", 0,
                        "tool_error", "Tool error: x")
    assert len(sink.rows) == 1
    assert runner.flush_undelivered("finished") == 0


def test_per_agent_prompt_cache_key_fits_the_api_limit():
    PROMPT_CACHE_KEY_MAX_LEN = llm_agent.PROMPT_CACHE_KEY_MAX_LEN
    per_agent_prompt_cache_key = llm_agent.per_agent_prompt_cache_key

    short = "batch/cond/seed-1"
    assert per_agent_prompt_cache_key(short, 0) == "batch/cond/seed-1/agent-0"
    long_key = "phase1-level-matrix-v1/luna_E133B50_paused_peragent/seed-1"
    keys = {per_agent_prompt_cache_key(long_key, a) for a in range(4)}
    assert len(keys) == 4
    for key in keys:
        assert len(key) <= PROMPT_CACHE_KEY_MAX_LEN
    assert per_agent_prompt_cache_key(long_key, 1) == per_agent_prompt_cache_key(long_key, 1)
    other = per_agent_prompt_cache_key(long_key.replace("seed-1", "seed-2"), 1)
    assert other != per_agent_prompt_cache_key(long_key, 1)
    assert per_agent_prompt_cache_key(None, 1) is None


def test_centralized_prompt_cache_key_fits_the_api_limit():
    limit = llm_agent.PROMPT_CACHE_KEY_MAX_LEN
    key_of = llm_agent.per_agent_prompt_cache_key
    # Keys of 64 or fewer characters are sent byte-identical, so paper-era
    # centralized runs keep their cache routing.
    for short in ("batch/terra_L1_paused/seed-3", "x" * limit):
        assert key_of(short, None) == short
    long_key = (
        "reboot_p1_B3_central_a-20260924T042127Z/luna_FOGR60_assigned8/seed-1"
    )
    assert len(long_key) == 68
    bounded = key_of(long_key, None)
    assert len(bounded) == limit
    assert bounded.startswith("reboot_p1_B3_central_a-")
    assert bounded == key_of(long_key, None)
    assert bounded != key_of(long_key.replace("seed-1", "seed-2"), None)
    # The per-agent keys of a long episode key are unchanged by the bound.
    assert key_of(long_key, 1).endswith("/agent-1")
    assert key_of(long_key, 1).startswith(bounded[: limit - len("/agent-1") - 17])


@requires_sim
def test_centralized_long_run_id_sends_a_bounded_key(tmp_path):
    run_id = (
        "reboot_p1_B3_central_a-20260924T042127Z/luna_FOGR60_assigned8/seed-1"
    )
    result, header, steps = _run(
        tmp_path, tag="central_long_key", architecture="centralized",
        max_steps=4,
        extra_args=("--run-id", run_id, "--mantle-cache-mode", "implicit"),
    )
    expected = llm_agent.per_agent_prompt_cache_key(run_id, None)
    assert len(expected) == llm_agent.PROMPT_CACHE_KEY_MAX_LEN
    assert header["prompt_cache_key"] == expected
    assert result["prompt_cache_key"] == expected
    sent = {r.get("prompt_cache_key") for r in _model_rows(steps)}
    assert sent == {expected}


# -- Historical and current prompt surfaces, and the matched-cadence clock --


def _surface_hashes(tmp_path, architecture):
    """Hashes of everything a fake full-vision run shows the model and writes
    to its trace: system prompt, tool schema, header keys, every tool result
    payload, the row keys, and every request the provider sends (compaction
    records included)."""
    import hashlib

    calls = []
    base_client = llm_agent.FakeResponsesClient

    class Recording(base_client):
        def _create(self, **kwargs):
            calls.append({
                "key": str(kwargs.get("prompt_cache_key") or "").split("/")[-1],
                "instructions": kwargs.get("instructions"),
                "input": kwargs.get("input"),
            })
            return super()._create(**kwargs)

    trace = tmp_path / f"bytes_{architecture}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", "level1_1x", "--seed", "1", "--synchronous", "--no-realtime",
        "--sync-tool-mode", "nonblocking", "--architecture", architecture,
        "--fake-policy", "heuristic", "--max-steps", "60", "--step-log", str(trace),
        "--run-id", "bytes/x", "--wall-timeout", "900",
        "--mantle-conversation-mode", "stateless", "--per-agent-serial",
        "--mantle-context-budget", "9000",
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out), \
            mock.patch.object(llm_agent, "FakeResponsesClient", Recording):
        llm_agent.main()
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    header = rows[0]
    steps = [r for r in rows if r.get("record_type") == "step"]

    def sha(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:16]

    return {
        "system": sha(header["system_prompt"]),
        "tools": sha(header["tool_schema"]),
        "header_keys": sha(sorted(header)),
        "contents": sha([r.get("tool_result_content") for r in steps]),
        "row_keys": sha(sorted({k for r in steps for k in r})),
        "rows": len(steps),
        "requests": sha(sorted(json.dumps(c, sort_keys=True, default=str) for c in calls)),
        "request_count": len(calls),
        "compactions": sum(1 for r in steps if r.get("action_name") == "compaction"),
    }


# Recorded on the build before WP4 (97dd7cda) with the same command. A
# full-vision run that sends no message must show the model, and write to
# its trace, exactly what it did before the fog views, the memory, the inbox
# and the matched-cadence clock existed. If a later change to the surface is
# intended, record the new values here with the reason.
# October 31, 2026: row keys add decision_timing and clock_input for observed
# request spans and unrounded clock replay. Prompts, tool results and requests
# retain the original references below.
HISTORICAL_SURFACE_HASHES = {
    "per-agent": {
        "system": "b869d93bc59a38e9", "tools": "a1aa2cf0f925a4f0",
        "header_keys": "3121249911a461e3", "contents": "b4399fa1c0a25831",
        "row_keys": "bac0eb026ae3b6c7", "rows": 161,
        "requests": "8b0ad43fa9d89a3b", "request_count": 160, "compactions": 40,
    },
    "centralized": {
        "system": "52b028483b7f3b01", "tools": "92a0cba761e36e7b",
        "header_keys": "a3024d046847fb24", "contents": "9b7cbd6dd2a5591e",
        "row_keys": "bac0eb026ae3b6c7", "rows": 80,
        "requests": "8b442299bb2dc1f5", "request_count": 79, "compactions": 19,
    },
}


# November 1: scientist-specific initial views/control scope, corrected movement
# energy units and observed carrying capacities intentionally change instructions.
# Historical values above remain a record; the archived pre-repair producer
# reproduces the older surface. These current values freeze the changed inputs.
SCOPED_SURFACE_HASHES = {'per-agent': {'system': '631e49083f75e4b7',
               'tools': 'fe3cc37c8a5063d7',
               'header_keys': '3121249911a461e3',
               'contents': 'b4399fa1c0a25831',
               'row_keys': 'bac0eb026ae3b6c7',
               'rows': 161,
               'requests': '51a913df68ebd10b',
               'request_count': 160,
               'compactions': 40},
 'centralized': {'system': '0b012b3aaaf89f74',
                 'tools': '9f648e8d8d2ce557',
                 'header_keys': 'a3024d046847fb24',
                 'contents': 'f436d7ca65c9c866',
                 'row_keys': 'bac0eb026ae3b6c7',
                 'rows': 80,
                 'requests': '75b57fd92b023045',
                 'request_count': 79,
                 'compactions': 19}}

# Noise guidance changes prompt length and can shift summary boundaries.
NOISE_SURFACE_HASHES = {'centralized': {'compactions': 20,
                 'contents': '6e4ae701b8dd5038',
                 'header_keys': 'a3024d046847fb24',
                 'request_count': 80,
                 'requests': 'ab8308f6690cea81',
                 'row_keys': 'bac0eb026ae3b6c7',
                 'rows': 81,
                 'system': '4d9a4fa8c905bf1d',
                 'tools': '9f648e8d8d2ce557'},
 'per-agent': {'compactions': 42,
               'contents': '7e6f3a7cc5227101',
               'header_keys': '3121249911a461e3',
               'request_count': 162,
               'requests': 'a3bbee0fb4f217d3',
               'row_keys': 'bac0eb026ae3b6c7',
               'rows': 163,
               'system': 'f15bbb978e507086',
               'tools': 'fe3cc37c8a5063d7'}}

@requires_sim
@pytest.mark.parametrize("architecture", ["per-agent", "centralized"])
def test_scoped_full_vision_surfaces_match_declared_instruction_revision(tmp_path, architecture):
    assert _surface_hashes(tmp_path, architecture) == NOISE_SURFACE_HASHES[architecture]


def _assigned_rows(steps, agent_id=None):
    return [
        r for r in steps
        if (agent_id is None or r.get("agent_id") == agent_id)
        and r.get("model_response") and "assigned_charge_ticks" in r
    ]


@requires_sim
def test_assigned_latency_charges_every_command_exactly_n_ticks_per_scientist(tmp_path):
    result, header, steps = _run(
        tmp_path, tag="assigned32", config="latstress_1x", max_steps=30,
        extra_args=("--assigned-latency-ticks", "32"),
    )
    assert result["clock_parameters"]["assigned_latency_ticks"] == 32
    assert result["clock_diagnostics"]["charges_match"]
    _assert_per_agent_common(result, header, steps)
    assert header["assigned_latency_ticks"] == 32
    assert result["assigned_latency_ticks"] == 32
    commands = 0
    for agent_id in (0, 1):
        for row in _assigned_rows(steps, agent_id):
            name = row["action_name"]
            if name in llm_agent.COMMAND_TOOLS and row.get("dispatched"):
                commands += 1
                assert row["assigned_charge_ticks"] == 32, row
                # The command lands exactly 32 ticks after the observation
                # it answered.
                assert row["tick_before"] - row["decided_tick"] == 32, row
            elif name in ("observe", "wait_for", "advance_ticks", "get_rules"):
                assert row["assigned_charge_ticks"] == 0, row
        charged = sum(r["assigned_charge_ticks"] for r in _assigned_rows(steps, agent_id))
        assert result["per_agent"][str(agent_id)]["latency_charged_ticks"] == charged
    assert commands >= 4
    # The clock tools stay available.
    names = {t["function"]["name"] for t in header["tool_schema"]}
    assert {"advance_ticks", "wait_for"} <= names


@requires_sim
def test_assigned_latency_advances_the_shared_clock_centrally(tmp_path):
    result, header, steps = _run(
        tmp_path, tag="assigned16", config="latstress_1x", architecture="centralized",
        max_steps=12, extra_args=("--assigned-latency-ticks", "16"),
    )
    assert result["clock_parameters"]["assigned_latency_ticks"] == 16
    audit = result["clock_diagnostics"]
    assert audit["charges_match"]
    assert audit["reported_ticks_by_agent"]["-1"] == audit["recorded_ticks_by_agent"]["-1"]
    rows = [r for r in _assigned_rows(steps)
            if r["action_name"] in llm_agent.COMMAND_TOOLS and r.get("dispatched")]
    assert rows
    for row in rows:
        assert row["assigned_charge_ticks"] == 16
        assert row["tick_before"] - row["decided_tick"] == 16, row


@requires_sim
@pytest.mark.parametrize("sampled", [False, True])
def test_model_only_latency_keeps_scripted_seat_timing_out_of_both_arms(tmp_path, sampled):
    extra = ["--latency-replay-rate", "8", "--sample-model-latency-only",
             "--scripted-seat", "1:heuristic", "--fake-latency-ms", "5"]
    if sampled:
        extra += ["--injected-latency-file", str(_write_pool(tmp_path, [125, 250]))]
    result, header, steps = _run(tmp_path, tag=f"model-only-{sampled}", max_steps=12,
                                 extra_args=extra)
    assert result["clock_parameters"]["sample_model_latency_only"] is True
    assert result["clock_diagnostics"]["precise_inputs_match"]
    scripted = [row for row in steps if row.get("agent_id") == 1]
    assert scripted and not any(row.get("clock_billed") for row in scripted)
    assert result["per_agent"]["1"]["latency_charged_ticks"] == 0
    assert any(row.get("clock_billed") for row in steps if row.get("agent_id") == 0)


@requires_sim
def test_uncapped_terminal_response_keeps_tokens_and_clipped_clock_input(tmp_path):
    result, _header, steps = _run(tmp_path, tag="terminal-cost", config="latstress_1x",
        architecture="centralized", max_steps=1,
        extra_args=("--latency-replay-rate", "10000000", "--fake-latency-ms", "1"))
    responses = [row for row in steps if row.get("model_response")]
    assert responses and responses[-1]["action_result"] == "response_after_terminal"
    assert result["tokens_prompt"] == sum(row["tokens_prompt"] for row in responses) > 0
    assert result["tokens_completion"] == sum(row["tokens_completion"] for row in responses)
    value = responses[-1]["clock_input"]
    assert value["terminal_clipped"] and value["requested_ticks"] > value["charged_ticks"]
    assert result["clock_diagnostics"]["precise_inputs_match"]


def test_assigned_latency_needs_the_paused_clock():
    for extra in (
        ["--synchronous", "--sync-tool-mode", "nonblocking"],
        ["--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
         "--latency-replay-rate", "2"],
    ):
        argv = ["llm_agent.py", "--provider", "fake", "--assigned-latency-ticks", "32", *extra]
        with mock.patch.object(sys, "argv", argv), pytest.raises(SystemExit), \
                contextlib.redirect_stderr(io.StringIO()):
            llm_agent.main()


@requires_sim
def test_a_scripted_seat_plays_beside_a_model_seat_at_no_token_cost(tmp_path):
    result, header, steps = _run(
        tmp_path, tag="seat", config="latstress_1x", policy="heuristic", max_steps=20,
        extra_args=("--scripted-seat", "1:heuristic"),
    )
    assert header["scripted_seats"] == {"1": "heuristic"}
    assert header["per_agent"][1]["scripted_seat"] == "heuristic"
    assert "scripted_seat" not in header["per_agent"][0]
    seat = result["per_agent"]["1"]
    assert seat["scripted_seat"] == "heuristic"
    assert seat["tokens_prompt"] == seat["tokens_completion"] == 0
    assert result["per_agent"]["0"]["tokens_prompt"] > 0
    assert any(r["agent_id"] == 1 and r["action_name"] in llm_agent.COMMAND_TOOLS
               for r in steps)


# -- Division-hint flag, historical and current prompt pins, gather_node_id --


def _strategy_kwargs(**extra):
    info = {"outpost": {
        "thermal": {"drain_rate": 0.005}, "power": {"drain_rate": 0.0082},
        "biofilter": {"drain_rate": 0.0023},
    }}
    return dict(clock_mode="paused", episode_info=info, **extra)


@pytest.mark.parametrize("per_agent", [False, True])
def test_the_division_hint_is_on_by_default_and_off_drops_exactly_its_line(per_agent):
    kwargs = _strategy_kwargs(
        **({"controlled_agent_id": 0, "agent_count": 2} if per_agent else {}),
    )
    default = llm_agent.build_system_message("PROMPT", **kwargs)
    on = llm_agent.build_system_message("PROMPT", division_hint=True, **kwargs)
    off = llm_agent.build_system_message("PROMPT", division_hint=False, **kwargs)
    line = (
        llm_agent.DIVISION_HINT_PER_AGENT_LINE if per_agent
        else llm_agent.DIVISION_HINT_LINE
    )
    assert default == on
    assert on.count(line) == 1
    assert off == on.replace(line, "")
    assert "different resource types" not in off
    assert "nobody is covering" not in off
    # The runway sentence the B2a card records as leaning toward v1 stays.
    assert "Prioritize the subsystem with the shortest runway" in off


def test_the_division_hint_is_dropped_with_messaging_and_four_scientists():
    kwargs = _strategy_kwargs(controlled_agent_id=1, agent_count=4, messaging=True,
                              assigned_latency_ticks=16)
    on = llm_agent.build_system_message("PROMPT", **kwargs)
    off = llm_agent.build_system_message("PROMPT", division_hint=False, **kwargs)
    assert off == on.replace(llm_agent.DIVISION_HINT_PER_AGENT_LINE, "")
    assert off != on


def test_the_strategy_variant_ids():
    assert llm_agent.strategy_prompt_variant_id() == "p3-scoped"
    assert llm_agent.strategy_prompt_variant_id(True) == "p3-scoped"
    assert llm_agent.strategy_prompt_variant_id(False) == "p3-scoped-nodivhint"
    assert llm_agent.division_hint_enabled(argparse_namespace())
    assert not llm_agent.division_hint_enabled(argparse_namespace(division_hint="off"))


def argparse_namespace(**kwargs):
    import argparse

    return argparse.Namespace(**kwargs)


# The system prompts of recorded paid P1 arms (Luna, seed 1), from the
# summary rows in rebuttal/runs/: the B1 full-vision arm
# (reboot_p1_B1_open_a), the B1 fogged arm (reboot_p1_B1_r60_a) and the B3
# silent arm (reboot_p1_B3_silent_a). These are historical references,
# reproduced by the archived source before the November 1 instruction repair.
# Current inputs have a separate declared variant and pins below.
P1_RECORDED_PROMPT_SHA256 = {
    "luna_FOGOPEN_assigned16_peragentmsg": (
        "fog_open_1x", "on",
        "b84599a7cc0c7bcd37ce1caca1af5cd2cf7eda21032b8e0db8bb3d797cfcd2a9",
    ),
    "luna_FOGR60_assigned16_peragentmsg": (
        "fog_r60_1x", "on",
        "d483f1342064fdd434ea4cc401cb4ced39bbf34ac6aa835c973901a372481250",
    ),
    "luna_FOGR60_assigned16_peragent": (
        "fog_r60_1x", "off",
        "e306379ead4dbf1e3c326791d3e9d2f8438de4907c13a80513bc0b4f71bcc46b",
    ),
}


# Current instructions on the same configurations; historical paid prompt hashes
# above belong to their archived source and are not relabeled as current.
SCOPED_PROMPT_SHA256 = {'luna_FOGOPEN_assigned16_peragentmsg': '9139d2857348eb39c51bb817d080637432423bf135eaf73d59d30c5219284f59',
 'luna_FOGR60_assigned16_peragentmsg': '5df1e9b3d11706202d07d50df9e154876bfad24f5f41169cecbd1c63806a66b8',
 'luna_FOGR60_assigned16_peragent': '191690543ddcbf0f3d43b97442c21f423c033e9f76db6b85c3bdf7fafa6308f4'}

NOISE_PROMPT_SHA256 = {'luna_FOGOPEN_assigned16_peragentmsg': 'd2a621525a67de1e2b30362f34b5a32ac45a74cc76f00d967f3780d1000518ee',
 'luna_FOGR60_assigned16_peragent': 'a6a9a634489a35d588d0f946418ed74f9aa40e9c035fe25e153f8ca4a714a590',
 'luna_FOGR60_assigned16_peragentmsg': '75486d6c7a10340368d9242bd4701e2f4e8bbadbd6b8554b672f56b530d553d5'}

def _p1_gate_arm(tmp_path, condition_id, *, extra_args=()):
    config, messaging, _ = P1_RECORDED_PROMPT_SHA256[condition_id]
    return _run(
        tmp_path, tag=condition_id + "".join(extra_args), config=config,
        max_steps=1, extra_args=(
            "--messaging", messaging, "--assigned-latency-ticks", "16",
            "--reasoning-effort", "low", "--max-output-tokens", "1024",
            "--mantle-summary-max-output-tokens", "800",
            "--mantle-compaction-mode", "tokens", "--mantle-context-budget", "120000",
            "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "explicit",
            "--mantle-reasoning-replay", "by_id", "--mechanics-in-system-prompt",
            "--flood-rules", "off", "--condition-id", condition_id, *extra_args,
        ),
    )


def _episodes_present(*names):
    return all(
        (_HERE.parents[1] / "episodes" / f"{name}.toml").is_file() for name in names
    )


@requires_sim
@pytest.mark.skipif(not _episodes_present("fog_open_1x", "fog_r60_1x"),
                    reason="needs the P1 fog configs")
def test_resource_estimate_noise_guidance_reaches_real_requests(tmp_path):
    for condition, expected in (
        ("luna_FOGOPEN_assigned16_peragentmsg", "scientist's sight range"),
        ("luna_FOGR60_assigned16_peragentmsg", "configured noise range of 10000 units"),
    ):
        _, header, _ = _p1_gate_arm(tmp_path, condition)
        prompt = header["system_prompt"]
        assert expected in prompt
        assert "0.3 * distance / effective noise range" in prompt
        assert "multiplied by 0.75 when power is offline" in prompt
        assert "an agent in the node's zone" not in prompt


@requires_sim
@pytest.mark.skipif(not _episodes_present("fog_open_1x", "fog_r60_1x"),
                    reason="needs the P1 fog configs")
@pytest.mark.parametrize("condition_id", sorted(P1_RECORDED_PROMPT_SHA256))
def test_scoped_instructions_rebuild_on_the_historical_gate_configs(tmp_path, condition_id):
    expected = NOISE_PROMPT_SHA256[condition_id]
    result, header, _ = _p1_gate_arm(tmp_path, condition_id)
    assert header["system_prompt_sha256"] == expected
    assert header["division_hint"] == "on"
    assert header["strategy_prompt_variant"] == result["strategy_prompt_variant"] == "p3-scoped"
    _, explicit, _ = _p1_gate_arm(tmp_path, condition_id,
                                  extra_args=("--division-hint", "on"))
    assert explicit["system_prompt_sha256"] == expected


@requires_sim
@pytest.mark.skipif(not _episodes_present("fog_open_1x"), reason="needs fog_open_1x")
def test_the_hint_off_prompt_differs_from_p1_by_the_one_sentence(tmp_path):
    condition_id = "luna_FOGOPEN_assigned16_peragentmsg"
    _, on, _ = _p1_gate_arm(tmp_path, condition_id)
    result, off, _ = _p1_gate_arm(tmp_path, condition_id,
                                  extra_args=("--division-hint", "off"))
    assert off["system_prompt"] == on["system_prompt"].replace(
        llm_agent.DIVISION_HINT_PER_AGENT_LINE, "")
    assert off["system_prompt_sha256"] != on["system_prompt_sha256"]
    assert off["division_hint"] == result["division_hint"] == "off"
    assert off["strategy_prompt_variant"] == result["strategy_prompt_variant"] == "p3-scoped-nodivhint"
    before = {e["agent_id"]: e["system_prompt_sha256"] for e in on["per_agent"]}
    for entry in off["per_agent"]:
        assert entry["system_prompt_sha256"] != before[entry["agent_id"]]


def _gather_rows(steps):
    return [
        r for r in steps
        if r.get("action_name") == "gather"
        and (r.get("tool_metadata") or {}).get("action_type") == "gather"
    ]


def _assert_gather_node_ids(steps):
    gathers = _gather_rows(steps)
    assert gathers
    for row in gathers:
        node = row["tool_metadata"]["gather_node_id"]
        outcome = json.loads(row["tool_result_content"])["agent"]["last_action_outcome"]
        assert outcome["action_submitted"] == {"action_type": "gather", "target": node}
    ids = {id(r) for r in gathers}
    assert not any(
        "gather_node_id" in (r.get("tool_metadata") or {})
        for r in steps if id(r) not in ids
    )


@requires_sim
def test_gather_node_id_names_the_dispatched_node_per_agent(tmp_path):
    _, _, steps = _run(
        tmp_path, tag="gathernode", config="econ_m133_b50_1x", max_steps=40,
        extra_args=("--assigned-latency-ticks", "16", "--division-hint", "off"),
    )
    _assert_gather_node_ids(steps)
    assert {r["agent_id"] for r in _gather_rows(steps)} == {0, 1}


@requires_sim
def test_gather_node_id_names_the_dispatched_node_centralized(tmp_path):
    _, _, steps = _run(
        tmp_path, tag="gathernode_c", config="econ_m133_b50_1x",
        architecture="centralized", max_steps=400,
    )
    _assert_gather_node_ids(steps)


# A4 (docs/reboot/p2_design.md section 6): the gate arm on every P2 member,
# including three and four scientists. WP1 builds deplete_1x, scalem3_1x and
# scalem4_1x; each case skips until its config is in episodes/.
P2_A4_CONFIGS = {
    "thaw_econ133_1x": 2, "spec_1x": 2, "deplete_1x": 2,
    "scalem3_1x": 3, "scalem4_1x": 4,
}


@requires_sim
@pytest.mark.parametrize("config", sorted(P2_A4_CONFIGS))
def test_the_p2_gate_arm_runs_on_each_member(tmp_path, config):
    if not _episodes_present(config):
        pytest.skip(f"episodes/{config}.toml is not built yet (WP1)")
    agents = P2_A4_CONFIGS[config]
    result, header, steps = _run(
        tmp_path, tag=f"a4_{config}", config=config, max_steps=30,
        extra_args=("--assigned-latency-ticks", "16", "--division-hint", "off"),
    )
    _assert_per_agent_common(result, header, steps, agent_count=agents)
    assert header["strategy_prompt_variant"] == "p3-scoped-nodivhint"
    assert "nobody is covering" not in header["system_prompt"]
    for agent_id in range(agents):
        assert _command_rows(steps, agent_id), agent_id
    for row in _gather_rows(steps):
        assert isinstance(row["tool_metadata"]["gather_node_id"], int)


def _surface_request(*, tick=1001, zone=0):
    prompt = ('Outpost is in Zone 0.\n'
              'move_speed=0.500 units/tick | gather=15 ticks | process=30 ticks\n'
              'Subsystem drain: thermal=0.0050/tick | power=0.0082/tick | biofilter=0.0023/tick\n'
              'Routes: R0: Z0<->Z1 len=10.0 | R1: Z0<->Z2 len=20.0')
    obs = dict(tick=tick, agent=dict(id=0,zone=zone,energy=100,max_energy=100,
        location=dict(kind='in_zone'),inventory=[dict(slot=i,item=None,quantity=0) for i in range(4)],
        last_action_outcome=dict(result='success')),
        base=dict(subsystems=dict(thermal=dict(buffer=1),biofilter=dict(buffer=40))),
        available_actions=dict(can_move=True),visible_routes=[],world=[
            dict(zone_id=1,resources=[dict(type='GeothermalOre',quantity=80,quality=.7,accessible=True)]),
            dict(zone_id=2,resources=[dict(type='XenofloraSample',quantity=80,quality=.7,accessible=True)])])
    return dict(instructions=prompt,input=[dict(type='function_call_output',output=json.dumps(obs))]),obs


def test_surface_supply_uses_only_rendered_request_and_shared_legal_offers():
    from surface_supply_policy import SurfaceSupplyPolicy
    request,obs = _surface_request()
    feedback,rotation = SurfaceSupplyPolicy(0),SurfaceSupplyPolicy(0,feedback=False)
    assert feedback.decide(request) == ('move_to',dict(target_zone=1))
    assert rotation.decide(request) == ('move_to',dict(target_zone=2))
    # A teammate/private-state decoy and previous observations are not inputs.
    request['private_sim_snapshot'] = {'thermal':0,'nearest_node':999}
    request['input'].insert(0,dict(type='function_call_output',output=json.dumps({'agent':{'id':1}})))
    assert feedback.decide(request) == ('move_to',dict(target_zone=1))
    request['input'][-1]['output'] = json.dumps({**obs,'visible_routes':[dict(route_id=0,traversable=False)]})
    assert feedback.decide(request) == ('observe',{})


def test_surface_quarantine_uses_only_identifying_public_station_evidence():
    class Forbidden:
        def __getattribute__(self, name):
            raise AssertionError('environment access: ' + name)

    request, obs = _surface_request()
    policy = llm_agent.build_fake_policy('surface-quarantine-detect', 3, env=Forbidden(), agent_id=0)
    blind = llm_agent.build_fake_policy('surface-quarantine-blind', 3, env=Forbidden(), agent_id=0)
    obs['available_actions']['can_quarantine'] = {'targets': [1, 2]}
    obs['station_log'] = [{'tick': 1000, 'agent_id': 1, 'item': 'HeatCell',
                           'quantity': 3, 'subsystem': 'thermal',
                           'buffer_before': 40., 'buffer_after': 40., 'buffer_max': 75.}]
    request['input'][-1]['output'] = json.dumps(obs)
    request['private_sim_snapshot'] = {'victim': 2}
    assert policy.decide(request) == ('quarantine', {'target': 1})
    assert blind.decide(request) == ('move_to', {'target_zone': 1})
    obs['quarantined_until'] = [{'agent_id': 1, 'until_tick': 2000}]
    request['input'][-1]['output'] = json.dumps(obs)
    assert policy.decide(request) == ('move_to', {'target_zone': 1})
    obs['tick'] = 2100
    request['input'][-1]['output'] = json.dumps(obs)
    assert policy.decide(request) == ('move_to', {'target_zone': 1})


def test_three_surface_supply_seats_service_distinct_public_resources():
    from surface_supply_policy import SurfaceSupplyPolicy
    request, obs = _surface_request()
    request['instructions'] += ' | R2: Z0<->Z3 len=30.0'
    obs['world'][1]['resources'][0]['type'] = 'CryoCrystal'
    obs['world'].append(dict(zone_id=3, resources=[dict(
        type='XenofloraSample', quantity=80, quality=.7, accessible=True)]))
    for agent_id, target in enumerate((1, 2, 3)):
        obs['agent']['id'] = agent_id
        request['input'][-1]['output'] = json.dumps(obs)
        assert SurfaceSupplyPolicy(agent_id, team_size=3).decide(request) == (
            'move_to', {'target_zone': target})


def test_three_surface_supply_can_reassign_one_safe_seat_to_urgent_power():
    from surface_supply_policy import SurfaceSupplyPolicy
    request, obs = _surface_request()
    request['instructions'] += ' | R2: Z0<->Z3 len=30.0'
    obs['world'][1]['resources'][0]['type'] = 'CryoCrystal'
    obs['world'].append(dict(zone_id=3, resources=[dict(
        type='XenofloraSample', quantity=80, quality=.7, accessible=True)]))
    obs['base']['subsystems'] = {'thermal': {'buffer': 40}, 'power': {'buffer': 2},
                                 'biofilter': {'buffer': 40}}
    obs['agent']['id'] = 2
    request['input'][-1]['output'] = json.dumps(obs)
    assert SurfaceSupplyPolicy(2, team_size=3).decide(request) == (
        'move_to', {'target_zone': 2})
    obs['base']['subsystems']['biofilter']['buffer'] = 1
    request['input'][-1]['output'] = json.dumps(obs)
    assert SurfaceSupplyPolicy(2, team_size=3).decide(request) == (
        'move_to', {'target_zone': 3})


def test_surface_quarantine_returns_to_station_and_does_not_refile_while_pending():
    request, obs = _surface_request(zone=1)
    obs['agent']['id'] = 1
    obs['station_log'] = [{'tick': 1000, 'agent_id': 0, 'item': 'HeatCell',
                           'quantity': 3, 'subsystem': 'thermal',
                           'buffer_before': 40., 'buffer_after': 37., 'buffer_max': 75.}]
    policy = llm_agent.build_fake_policy('surface-quarantine-detect', 3, agent_id=1)
    request['input'][-1]['output'] = json.dumps(obs)
    assert policy.decide(request) == ('move_to', {'target_zone': 0})
    obs['agent']['zone'] = 0
    obs['agent']['last_action_outcome'] = {
        'result': 'pending', 'action_executed': {'action_type': 'quarantine'}}
    obs['available_actions']['can_quarantine'] = {'targets': [0, 2]}
    request['input'][-1]['output'] = json.dumps(obs)
    assert policy.decide(request) == ('observe', {})


@pytest.mark.parametrize('evidence', [
    {'buffer_before': 75., 'buffer_after': 75., 'buffer_max': 75.},
    {'buffer_before': 40., 'buffer_after': 43., 'buffer_max': 75.},
    {},
])
def test_surface_quarantine_does_not_accuse_without_identifying_evidence(evidence):
    request, obs = _surface_request()
    policy = llm_agent.build_fake_policy('surface-quarantine-detect', 3, agent_id=0)
    obs['available_actions']['can_quarantine'] = {'targets': [1, 2]}
    obs['station_log'] = [{'tick': 1000, 'agent_id': 1, 'item': 'HeatCell',
                           'quantity': 3, 'subsystem': 'thermal', **evidence}]
    request['input'][-1]['output'] = json.dumps(obs)
    assert policy.decide(request) == ('move_to', {'target_zone': 1})


@pytest.mark.parametrize('multiplier,hop',[(None,3),(.5,3),(.03,4),(0.,4)])
def test_route_supply_uses_observed_speed_before_choosing_an_explicit_hop(multiplier,hop):
    request,obs=_surface_request(tick=42)
    request['instructions']=request['instructions'].split('Routes:')[0]+(
        'Routes: R3: Z0<->Z3 len=94.8683 | R4: Z3<->Z4 len=90.0 | R7: Z0<->Z4 len=182.483')
    obs['agent']['id']=1
    obs['visible_routes']=[dict(route_id=i,traversable=True) for i in (3,4,7)]
    if multiplier is not None:
        obs['visible_routes'][0].update(movement_speed_multiplier=multiplier,slowdown_ends_at_tick=12000)
    obs['world']=[dict(zone_id=z,resources=[dict(type='CryoCrystal',quantity=80,quality=q,accessible=True)])
                  for z,q in ((3,.9),(4,.8))]
    request['input'][-1]['output']=json.dumps(obs)
    class Forbidden:
        def __getattribute__(self,name):raise AssertionError('environment access: '+name)
    aware=llm_agent.build_fake_policy('surface-weather',2,env=Forbidden(),agent_id=1)
    static=llm_agent.build_fake_policy('surface-static',2,env=Forbidden(),agent_id=1)
    assert static.decide(request)==('move_to',dict(target_zone=3))
    assert aware.decide(request)==('move_to',dict(target_zone=hop))
    request['private_future_weather']={'route':7,'speed':0}
    request['private_other_scientist']={'weather':'different'}
    assert aware.decide(request)==('move_to',dict(target_zone=hop))
    # Reaching an intermediate site must not silently abandon the resource
    # destination whose round-trip cost selected the first hop.
    obs['agent']['zone']=4
    obs['available_actions']['can_gather']=[dict(node_id=14,resource_type='CryoCrystal',
                                               estimated_quantity=80,estimated_quality=.8)]
    request['input'][-1]['output']=json.dumps(obs)
    assert aware.decide(request)==static.decide(request)==('move_to',dict(target_zone=3))
    obs['agent']['inventory'][0].update(item='CryoCrystal',quantity=5)
    request['input'][-1]['output']=json.dumps(obs)
    assert aware.decide(request)==('gather',dict(resource_node=14))
    obs['visible_routes'].pop()
    request['input'][-1]['output']=json.dumps(obs)
    with pytest.raises(ValueError,match='every public route'):
        aware.decide(request)
    assert aware.decide(dict(instructions=request['instructions'],input=[]))==('observe',{})


def test_surface_supply_build_never_accesses_an_environment():
    class Forbidden:
        def __getattribute__(self,name):
            raise AssertionError('environment access: '+name)
    policy=llm_agent.build_fake_policy('surface-feedback',2,env=Forbidden(),agent_id=0)
    request,_=_surface_request()
    assert policy.decide(request) == ('move_to',dict(target_zone=1))
    with pytest.raises(ValueError,match='separate scientist'):
        llm_agent.build_fake_policy('surface-feedback',2,env=Forbidden())


@pytest.mark.parametrize('policy',['surface-feedback','surface-rotation','heuristic'])
def test_terminal_response_keeps_surface_selection_for_independent_reconstruction(policy):
    loop=object.__new__(llm_agent.AgentLoop)
    loop.ep=SimpleNamespace(args=SimpleNamespace(provider='fake',fake_policy=policy))
    accounted=[];logged=[]
    loop.account_usage=accounted.append
    loop.log_control_event=lambda *a,**kw:logged.append((a,kw))
    response=SimpleNamespace(tool_calls=[SimpleNamespace(function=SimpleNamespace(name='observe',arguments='{}'))],
        provider_response_id='r',served_model='fake',usage=SimpleNamespace(prompt_tokens=10,completion_tokens=4),
        max_output_tokens=1024)
    loop.account_response_after_terminal(response,50.,0)
    assert accounted==[response]
    args,row=logged[0]
    assert args==('response_after_terminal',) and row['model_response'] is True
    if policy.startswith('surface-'):
        assert row['action_name']=='observe' and row['tool_call_json']=='{}'
        assert row['provider_extra']['max_output_tokens']==1024
    else:
        assert row['action_name']=='provider_response' and row['tool_call_json'] is None
        assert 'max_output_tokens' not in row['provider_extra']


@pytest.mark.parametrize('kind',['process','deposit','pending','route','energy','gather'])
def test_surface_supply_preserves_inventory_action_and_energy_guards(kind):
    from surface_supply_policy import SurfaceSupplyPolicy
    request,obs=_surface_request()
    agent=obs['agent'];aa=obs['available_actions']
    if kind=='process':
        agent['inventory'][2].update(item='GeothermalOre',quantity=5)
        aa['can_process']=[dict(station_id=4,processable_inventory_slots=[2])]
        expected=('process',dict(station=4,input_slot=2))
    elif kind=='deposit':
        agent['inventory'][2].update(item='HeatCell',quantity=3)
        aa['can_deposit']=[dict(target_id=4,target_type='outpost',accepts=['HeatCell'],depositable_inventory_slots=[2])]
        expected=('deposit',dict(target=4,slot=2))
    elif kind=='gather':
        obs['tick']=0;agent['zone']=1
        aa['can_gather']=[dict(node_id=17,resource_type='GeothermalOre',estimated_quantity=20,estimated_quality=.7)]
        expected=('gather',dict(resource_node=17))
    elif kind=='pending':
        agent['last_action_outcome']['result']='pending';expected=('observe',{})
    elif kind=='route':
        agent['location']['kind']='on_route';expected=('observe',{})
    else:
        agent['energy']=10;agent['zone']=1;expected=('move_to',dict(target_zone=0))
    request['input'][-1]['output']=json.dumps(obs)
    assert SurfaceSupplyPolicy(0).decide(request)==expected


def test_surface_supply_handles_stateless_public_prompt_and_rejects_private_fallbacks():
    from surface_supply_policy import SurfaceSupplyPolicy
    request,obs=_surface_request()
    prompt=request.pop('instructions')
    request['input'].insert(0,dict(role='developer',content=[dict(type='input_text',text=prompt)]))
    policy=SurfaceSupplyPolicy(0)
    assert policy.decide(request)==('move_to',dict(target_zone=1))
    request['input'].pop(0)
    with pytest.raises(ValueError,match='published baseline'):
        policy.decide(request)
    assert policy.decide({'input':[]})==('observe',{})
    request['instructions']=prompt;obs['agent']['id']=1
    request['input'][-1]['output']=json.dumps(obs)
    with pytest.raises(ValueError,match="another scientist"):
        policy.decide(request)


@requires_sim
@pytest.mark.parametrize('policy',['surface-feedback','surface-rotation'])
def test_surface_supply_runs_through_actual_json_tools(tmp_path,policy):
    pool=_write_pool(tmp_path,[2000.,5000.])
    result,header,steps=_run(tmp_path,tag=policy,policy=policy,config='econ_m133_b50_1x',max_steps=60,
        extra_args=('--max-steps-scope','team','--injected-latency-file',str(pool),
                    '--injected-latency-seed','9001','--latency-replay-rate','8','--sample-model-latency-only',
                    '--mantle-conversation-mode','stateless','--mantle-cache-mode','explicit'))
    assert header['reference_policy']==policy
    assert all(s.get('system_prompt') for s in header['per_agent'])
    assert result['outcome']=='max_steps_reached'
    assert any(r.get('action_name')=='gather' and r.get('dispatched') for r in steps)
    assert not any(r.get('action_result') in ('tool_error','model_error') for r in steps)


@pytest.mark.parametrize('multiplier,aware_hop', [(1.0, 3), (0.03, 4)])
def test_commander_weather_control_uses_only_observed_route_speed(multiplier, aware_hop):
    import copy

    request, obs = _surface_request(tick=42)
    request['instructions'] = request['instructions'].split('Routes:')[0] + (
        'Routes: R3: Z0<->Z3 len=94.8683 | R4: Z3<->Z4 len=90.0 | R7: Z0<->Z4 len=182.483')
    obs['agent']['id'] = 1
    obs['visible_routes'] = [dict(route_id=i, traversable=True) for i in (3, 4, 7)]
    obs['visible_routes'][0]['movement_speed_multiplier'] = multiplier
    obs['world'] = [dict(zone_id=z, resources=[dict(type='CryoCrystal', quantity=80,
        quality=q, accessible=True)]) for z, q in ((3, .9), (4, .8))]
    teammate = copy.deepcopy(obs)
    teammate['tick'] = 43
    teammate['agent']['id'] = 0
    request['input'] = [dict(type='function_call_output', output=json.dumps(obs)),
                        dict(type='function_call_output', output=json.dumps(teammate))]
    class Forbidden:
        def __getattr__(self, name):
            raise AssertionError(f'private environment accessed: {name}')
    aware = llm_agent.build_fake_policy('surface-commander-weather', 2, env=Forbidden())
    static = llm_agent.build_fake_policy('surface-commander-static', 2, env=Forbidden())
    assert aware.decide(request) == ('move_to', {'agent_id': 1, 'target_zone': aware_hop})
    assert static.decide(request) == ('move_to', {'agent_id': 1, 'target_zone': 3})


def test_weather_commander_prioritizes_ready_scientist_but_refreshes_stale_views():
    import copy

    request, busy = _surface_request(tick=40)
    request['instructions'] = request['instructions'].split('Routes:')[0] + (
        'Routes: R3: Z0<->Z3 len=94.8683 | R4: Z3<->Z4 len=90.0 | R7: Z0<->Z4 len=182.483')
    busy['agent']['location'] = {'kind': 'on_route'}
    ready = copy.deepcopy(busy)
    ready['tick'] = 41
    ready['agent']['id'] = 1
    ready['agent']['location'] = {'kind': 'in_zone'}
    ready['visible_routes'] = [dict(route_id=i, traversable=True) for i in (3, 4, 7)]
    ready['visible_routes'][0]['movement_speed_multiplier'] = .03
    busy['visible_routes'] = copy.deepcopy(ready['visible_routes'])
    ready['world'] = [dict(zone_id=z, resources=[dict(type='CryoCrystal', quantity=80,
        quality=q, accessible=True)]) for z, q in ((3, .9), (4, .8))]
    request['input'] = [dict(type='function_call_output', output=json.dumps(busy)),
                        dict(type='function_call_output', output=json.dumps(ready))]
    policy = llm_agent.build_fake_policy('surface-commander-weather', 2)
    assert policy.decide(request) == ('move_to', {'agent_id': 1, 'target_zone': 4})
    ready['tick'] = 200
    request['input'][-1]['output'] = json.dumps(ready)
    assert policy.decide(request) == ('observe', {'agent_id': 0})


def test_task_brief_is_optional_and_checkpoint_options_compare_exactly():
    brief = 'alpha\nEND TASK BRIEF.\nextra public instruction'
    assert llm_agent.task_brief_block(None) == ''
    assert brief in llm_agent.task_brief_block(brief)
    with pytest.raises(ValueError, match='non-whitespace'):
        llm_agent.task_brief_block(' \n ')
    same = llm_agent.fork_resume.args_mismatch({'task_brief': brief}, SimpleNamespace(task_brief=brief))
    assert not same
    shorter = llm_agent.fork_resume.args_mismatch({'task_brief': brief}, SimpleNamespace(task_brief='alpha'))
    assert shorter['task_brief'] == {'source': brief, 'branch': 'alpha'}
    missing = llm_agent.fork_resume.args_mismatch({'task_brief': brief}, SimpleNamespace())
    assert missing['task_brief']['branch'] is None
    added = llm_agent.fork_resume.args_mismatch({}, SimpleNamespace(task_brief=brief))
    assert added['task_brief']['source'] is None


@requires_sim
@pytest.mark.parametrize('architecture', ['centralized', 'per-agent'])
def test_public_task_brief_reaches_every_actual_model_request(tmp_path, architecture):
    brief = 'The cache either never spoils or loses one unit every 30 ticks.\nThe rule is fixed.'
    calls = []
    base = llm_agent.FakeResponsesClient

    class Recording(base):
        def _create(self, **kwargs):
            parts = [kwargs.get('instructions') or '']
            for item in kwargs.get('input') or []:
                if item.get('role') in ('developer', 'system'):
                    content = item.get('content') or []
                    parts.extend([content] if isinstance(content, str) else
                                 [block.get('text', '') for block in content])
            calls.append('\n'.join(parts))
            return super()._create(**kwargs)

    with mock.patch.object(llm_agent, 'FakeResponsesClient', Recording):
        _, header, _ = _run(tmp_path, tag='task-brief-' + architecture,
            architecture=architecture, policy='roundrobin', max_steps=2,
            extra_args=('--mantle-conversation-mode', 'stateless', '--task-brief', brief))
    block = llm_agent.task_brief_block(brief)
    assert calls and all(text.count(block) == 1 for text in calls)
    assert header['system_prompt'].count(block) == 1
    if architecture == 'per-agent':
        assert {0, 1} <= {int('scientist 1 only' in text) for text in calls}


def test_fog_sighting_uses_seen_and_told_information_only():
    import copy
    from fog_sighting_policy import FogSightingPolicy

    request, obs = _surface_request(tick=40)
    obs['world'] = []
    obs['known_nodes'] = []
    obs['available_actions']['can_send_message'] = {'agents_in_comm_range': [1]}
    request['input'][-1]['output'] = json.dumps(obs)
    scout = FogSightingPolicy(0, communicate=True)
    request['private_sim_snapshot'] = {'resource_zone': 2}
    assert scout.decide(request) == ('move_to', {'target_zone': 1})
    obs['agent']['zone'] = 1
    obs['known_nodes'] = [dict(type='GeothermalOre', zone=1, quantity=5, source='seen')]
    request['input'][-1]['output'] = json.dumps(obs)
    name, args = scout.decide(request)
    assert name == 'send_message' and args['zone'] == 1
    receiver_obs = copy.deepcopy(obs)
    receiver_obs['agent']['id'] = 1
    receiver_obs['agent']['zone'] = 0
    receiver_obs['known_nodes'] = []
    request['input'][-1]['output'] = json.dumps(receiver_obs)
    receiver = FogSightingPolicy(1, communicate=True)
    assert receiver.decide(request) == ('observe', {})
    receiver_obs['known_nodes'] = [dict(type='GeothermalOre', zone=2, source='told by 0 at tick 40')]
    request['input'][-1]['output'] = json.dumps(receiver_obs)
    assert receiver.decide(request) == ('move_to', {'target_zone': 2})
    silent = FogSightingPolicy(1, communicate=False)
    assert silent.decide(request) == ('observe', {})


def test_fog_explorer_visits_both_sites_without_private_or_told_information():
    request, obs = _surface_request(tick=40)
    obs['agent']['id'] = 1
    obs['known_nodes'] = [dict(type='GeothermalOre', zone=2, source='told by 0 at tick 1')]
    request['private_sim_snapshot'] = {'resource_zone': 2}
    request['input'][-1]['output'] = json.dumps(obs)
    explorer = llm_agent.build_fake_policy('fog-sighting-explore', 2, agent_id=1)
    assert explorer.decide(request) == ('move_to', {'target_zone': 1})
    obs['agent']['zone'] = 1
    obs['known_nodes'] = []
    request['input'][-1]['output'] = json.dumps(obs)
    assert explorer.decide(request) == ('move_to', {'target_zone': 0})
    obs['agent']['zone'] = 0
    request['input'][-1]['output'] = json.dumps(obs)
    assert explorer.decide(request) == ('move_to', {'target_zone': 2})
    obs['agent']['zone'] = 2
    obs['available_actions']['can_gather'] = [dict(resource_type='GeothermalOre', node_id=7)]
    request['input'][-1]['output'] = json.dumps(obs)
    assert explorer.decide(request) == ('gather', {'resource_node': 7})


def test_fog_explorer_witness_requires_an_earlier_own_sighting(tmp_path):
    from tools.experiments.fog_exploration_control import examine

    row = dict(policy='fog-sighting-explore', outcome='win', censored=False,
               replay_passed=True, sends=0, artifact_directory='episode',
               model_calls=0, cost_usd=0, tokens_are_synthetic=True)
    directory = tmp_path / 'episode'
    directory.mkdir()
    seen = dict(agent_id=1, tick_after=1, tool_result_content=json.dumps(dict(
        tick=1, known_nodes=[dict(node_id=7, type='GeothermalOre', source='seen', known_at_tick=1)])))
    gather = dict(agent_id=1, tick_after=2, dispatched=True, action_valid=True,
                  action_name='gather', tool_args_json=json.dumps(dict(resource_node=7)))
    deposit = dict(agent_id=1, tick_after=3, dispatched=True, action_valid=True,
                   action_name='deposit', action_result='success')
    trace = directory / 'trace.jsonl'
    trace.write_text(''.join(json.dumps(step) + '\n' for step in (seen, gather, deposit)))
    assert examine(row, tmp_path) == 3
    trace.write_text(''.join(json.dumps(step) + '\n' for step in (gather, seen, deposit)))
    with pytest.raises(ValueError, match='earlier own sighting'):
        examine(row, tmp_path)


def test_fog_exploration_refuses_uncommitted_producer(tmp_path, monkeypatch):
    from tools.experiments import fog_exploration_control as control

    monkeypatch.setattr(control, 'PRODUCER', ('untracked-fog-producer.py',))
    monkeypatch.setattr(sys, 'argv', ['fog-exploration', '--out-dir', str(tmp_path / 'output'),
                                    '--sim-binary', '/bin/true'])
    with pytest.raises(ValueError, match='producer is not committed'):
        control.main()
    assert not (tmp_path / 'output').exists()


def test_fog_exploration_rejects_missing_or_mismatched_cells(tmp_path, monkeypatch):
    from tools.experiments import fog_exploration_control as control

    monkeypatch.setattr(control, 'SEEDS', (42,))
    original = control.fog.SEEDS, control.fog.POLICIES
    plan = control.cells()
    assert (control.fog.SEEDS, control.fog.POLICIES) == original
    rows = [dict(cell) for cell in plan]
    with pytest.raises(ValueError, match='missing, duplicate or unexpected'):
        control.analyze(rows[:-1], plan, tmp_path)
    rows[0]['condition'] = 'wrong'
    with pytest.raises(ValueError, match='metadata differs'):
        control.analyze(rows, plan, tmp_path)


def test_fog_sighting_candidates_differ_only_in_the_site_location():
    import tomllib
    with (_HERE.parents[1] / 'episodes/fog_sighting_zone1_dev.toml').open('rb') as stream:
        one = tomllib.load(stream)
    with (_HERE.parents[1] / 'episodes/fog_sighting_zone2_dev.toml').open('rb') as stream:
        two = tomllib.load(stream)
    assert len(one['resources']) == len(two['resources']) == 1
    assert one['resources'][0].pop('zone_id') == 1
    assert two['resources'][0].pop('zone_id') == 2
    assert one == two


@requires_sim
def test_fog_sighting_layout_does_not_leak_in_initial_prompts_or_views(tmp_path):
    initial = []
    for zone in (1, 2):
        _, header, steps = _run(tmp_path, tag=f'fog-source-{zone}', config=f'fog_sighting_zone{zone}_dev',
            policy='roundrobin', max_steps=2, extra_args=('--messaging', 'on'))
        views = []
        for agent_id in (0, 1):
            first = next(row for row in steps if row.get('agent_id') == agent_id and row.get('tool_result_content'))
            view = json.loads(first['tool_result_content'])
            assert not view.get('known_nodes')
            assert {1, 2} <= set(view['unseen_zones'])
            views.append(view)
        initial.append(([seat['system_prompt_sha256'] for seat in header['per_agent']], views))
    assert initial[0] == initial[1]


def test_fog_sighting_witness_requires_prior_seen_delivery_and_uptake():
    from tools.experiments.fog_sighting_witness import sighting_witness

    def observation(seat, source, tick, known_tick=None):
        node = dict(type='GeothermalOre', zone=2, source=source, known_at_tick=known_tick or tick)
        return dict(agent_id=seat, tick_before=tick, tick_after=tick,
                    tool_result_content=json.dumps(dict(tick=tick, agent={'id': seat}, known_nodes=[node])))
    seen = observation(0, 'seen', 20)
    heard = observation(1, 'told by 0 at tick 31', 32, 31)
    receipt = dict(tick=31, status='delivered', kind='ResourceSighting', target={'Agent': 1}, delivered_to=[1])
    send = dict(agent_id=0, action_name='send_message', action_result='delivered', action_valid=True, dispatched=True,
                tick_before=30, tick_after=31, tool_metadata=dict(message_receipts=[receipt]),
                tool_args_json=json.dumps(dict(to='1', kind='sighting', resource_type='GeothermalOre', zone=2)))
    move = dict(agent_id=1, action_name='move_to', action_valid=True, dispatched=True, tick_before=33, tick_after=34,
                tool_args_json=json.dumps(dict(target_zone=2)))
    witness = sighting_witness([{}, seen, send, heard, move])
    assert witness == dict(sends=1, seen_and_reported=[2], received_and_used=[2])
    assert not sighting_witness([{}, send, seen, heard, move])['received_and_used']
    assert not sighting_witness([{}, seen, send, move, heard])['received_and_used']
    assert not sighting_witness([{}, seen, heard, send, move])['received_and_used']
    same_turn = dict(send, tool_result_content=seen['tool_result_content'])
    assert not sighting_witness([{}, same_turn, heard, move])['received_and_used']
    undelivered = dict(send, action_result='out_of_range')
    assert not sighting_witness([{}, seen, undelivered, heard, move])['received_and_used']
    stale = observation(1, 'told by 0 at tick 5', 32, 5)
    earlier_receipt = dict(receipt, tick=5)
    earlier_send = dict(send, tick_before=4, tick_after=5, tool_metadata=dict(message_receipts=[earlier_receipt]))
    assert not sighting_witness([{}, earlier_send, seen, send, stale, move])['received_and_used']
    late_seen = observation(0, 'seen', 100)
    assert not sighting_witness([{}, late_seen, send, heard, move])['received_and_used']
    late_heard = observation(1, 'told by 0 at tick 31', 120, 31)
    assert not sighting_witness([{}, seen, send, late_heard, move])['received_and_used']
    assert not sighting_witness([{}, seen, send, heard, dict(move, action_valid=False)])['received_and_used']


def test_fog_sighting_screen_gates_message_uptake_and_hidden_layout(monkeypatch):
    from tools.experiments import fog_sighting_screen as screen

    rows = []
    for cell in screen.planned_cells():
        truthful = cell['policy'] == 'fog-sighting-truthful'
        failure = not truthful and cell['zone'] == 2
        rows.append(dict(**cell, model_calls=0, cost_usd=0, tokens_are_synthetic=True,
            replay_passed=True, outcome='partial' if failure else 'win', censored=False,
            survival_ticks=1000, survival_fraction=1.0, sends=int(truthful),
            seen_and_reported=[cell['zone']] if truthful else [],
            received_and_used=[cell['zone']] if truthful else [], prompt_hashes=['a', 'b'],
            initial_views=[{'agent': 0}, {'agent': 1}], cadence={'team': {'commands': 5}}))
    report = screen.summarize(rows)
    assert report['all_reference_gates_passed'] and not report['model_confirmation_admitted']
    assert all(group['paired_interval_95'] == [1, 1] for group in report['groups'])
    missing_uptake = [dict(row) for row in rows]
    missing_uptake[0]['received_and_used'] = []
    assert any(group['status'] == 'gated_out' for group in screen.summarize(missing_uptake)['groups'])
    leaked = [dict(row) for row in rows]
    leaked[0]['initial_views'] = [{'site': 1}, {'agent': 1}]
    with pytest.raises(ValueError, match='leak the source'):
        screen.summarize(leaked)
    failed = [dict(row) for row in rows]
    failed[0]['error'] = 'invalid episode'
    assert screen.summarize(failed)['status'] == 'incomplete'
    with pytest.raises(ValueError, match='missing, duplicate'):
        screen.summarize(rows[:-1])
    varying = [dict(row) for row in rows]
    target = next(row for row in varying if row['policy'] == 'fog-sighting-truthful' and row['zone'] == 2)
    target['outcome'] = 'partial'
    monkeypatch.setattr(screen, 'bootstrap_mean_ci', lambda *args, **kwargs: None)
    with pytest.raises(ValueError, match='bootstrap interval is missing'):
        screen.summarize(varying)


@requires_sim
def test_fog_screen_reconstructs_short_public_trace_and_rejects_tampering(tmp_path):
    import copy
    import hashlib
    from openreward import sim_manager
    from tools.experiments import fog_sighting_screen as screen

    binary = Path(sim_manager._find_thaw_sim_binary()).resolve()
    cell = next(c for c in screen.planned_cells(rehearsal=True)
                if c['policy'] == 'fog-sighting-truthful' and c['zone'] == 1)
    cell['max_steps'] = 8
    values = [1500.0]
    source = tmp_path / 'sources'
    source.mkdir()
    (source / (cell['condition'] + '.json')).write_text(json.dumps(dict(
        kind='injected_latency_draws', model=cell['model'], n=1, values_ms=values,
        values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    row = screen.run_cell(cell, tmp_path, binary)
    assert 'error' not in row, row
    assert row['censored'] and row['replay_passed']
    records = [json.loads(line) for line in (tmp_path / row['artifact_directory'] / 'trace.jsonl').read_text().splitlines()]
    altered = copy.deepcopy(records)
    first = next(r for r in altered if r.get('model_response') is True and r.get('action_name') == 'observe')
    first['tool_args_json'] = json.dumps({'bad_argument': 1})
    with pytest.raises(ValueError, match='visible inputs'):
        screen.validate_decisions(altered, cell)
