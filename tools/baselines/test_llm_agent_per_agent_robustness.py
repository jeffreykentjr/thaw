"""Per-agent runner robustness (USD 0): env failures inside the scheduler,
episode error flags set from model-call threads, and the --max-steps scope.

The sim tests drive llm_agent.main() with --provider fake against the real
thaw-sim and skip when the binary is not built; the rest use stubs.
"""

from __future__ import annotations

import contextlib
import dataclasses
import io
import json
import sys
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parents[1]))

import llm_agent  # noqa: E402
from test_llm_agent_per_agent import (  # noqa: E402
    _RowSink,
    _act_turn,
    _run,
    _write_pool,
    requires_sim,
)


def _episode(sink=None):
    args = SimpleNamespace(
        wall_timeout=0, model="m", config="c", seed=1, prompt_variant="v",
        synchronous=True, condition_id="cond",
    )
    ep = llm_agent.EpisodeContext(
        args, SimpleNamespace(bridge=None), sink or _RowSink(),
        api_model="m", architecture=llm_agent.PER_AGENT,
        latency_replay_rate=None, injected_latency=None, instrument_like=False,
        mechanics_in_system_prompt=True, outcome_currency=False,
    )
    ep.current_buffer_snapshot = lambda: None
    ep.current_corruption_state = lambda: None
    return ep


def _loops(ep, n):
    ctx = SimpleNamespace(_total_tokens=lambda: 0)
    return {
        a: llm_agent.AgentLoop(ep, provider=None, ctx=ctx, tools=[], agent_id=a)
        for a in range(n)
    }


def test_explicit_compaction_charge_is_not_billed_again_after_terminal():
    sink = _RowSink()
    ep = _episode(sink)
    ep.args.provider = "fake"
    loop = llm_agent.AgentLoop(ep, provider=None, tools=[], agent_id=0,
        ctx=SimpleNamespace(get_messages=lambda: [], _total_tokens=lambda: 0))
    loop.clock_bill_pending = True
    loop.last_latency_advanced_ticks = 3
    loop.log_control_event("compaction", clock_billed=True, consume_step=False)
    loop.log_control_event("response_after_terminal", consume_step=False)
    assert [row["extra"]["clock_billed"] for row in sink.rows] == [True, False]
    assert sum(row["extra"]["latency_advanced_ticks"] for row in sink.rows) == 3


# ---------------------------------------------------------------------------
# (b) error flags from model-call threads
# ---------------------------------------------------------------------------

def test_record_error_keeps_the_lowest_agent_regardless_of_order():
    ep = _episode()
    ep.record_error("provider_error", "late from 2", agent_id=2)
    ep.record_error("provider_error", "from 1", agent_id=1)
    ep.record_error("provider_error", "again from 2", agent_id=2)
    assert ep.provider_error == "from 1"
    ep.record_error("infrastructure_error", "runner", agent_id=None)
    ep.record_error("infrastructure_error", "agent 0", agent_id=0)
    # The team-level (runner / centralized) error sorts first.
    assert ep.infrastructure_error == "runner"
    with pytest.raises(ValueError):
        ep.record_error("finished", True)


def test_record_error_takes_the_episode_lock():
    ep = _episode()
    held = threading.Event()
    release = threading.Event()

    def holder():
        with ep.lock:
            held.set()
            release.wait(5)

    t = threading.Thread(target=holder)
    t.start()
    held.wait(5)
    done = threading.Event()

    def writer():
        ep.record_error("provider_error", "x", agent_id=0)
        ep.mark_wall_budget_exhausted()
        ep.add_sections_dropped(2)
        done.set()

    w = threading.Thread(target=writer)
    w.start()
    assert not done.wait(0.2), "writes did not wait for the lock"
    assert ep.provider_error is None
    release.set()
    t.join(5)
    w.join(5)
    assert done.is_set()
    assert ep.provider_error == "x"
    assert ep.wall_budget_exhausted is True
    assert ep.observation_sections_dropped_total == 2


def test_concurrent_failing_decisions_record_a_deterministic_error():
    """Both scientists' model calls fail in the same concurrent batch; the
    recorded provider error is the lower agent's whichever thread ran last."""
    for delay_agent in (0, 1):
        ep = _episode()
        loops = _loops(ep, 2)
        gate = threading.Barrier(2)

        def failing(agent_id, ep=ep, gate=gate, delay_agent=delay_agent):
            def decide(**_):
                gate.wait(5)
                if agent_id == delay_agent:
                    threading.Event().wait(0.05)
                ep.record_error(
                    "provider_error", f"agent {agent_id} failed",
                    agent_id=agent_id,
                )
                return llm_agent.Turn("break")
            return decide

        for agent_id, loop in loops.items():
            loop.decide = failing(agent_id)
        runner = llm_agent.PerAgentRunner(ep, loops, max_steps=0, parallel=True)
        try:
            decisions = runner.decide([0, 1], 5)
        finally:
            runner.close()
        assert all(d.halt for d in decisions.values())
        assert ep.provider_error == "agent 0 failed"


# ---------------------------------------------------------------------------
# (a) a raising decision keeps the others' billed decisions
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("parallel", [True, False])
def test_a_raising_decision_keeps_the_billed_decisions_of_the_others(parallel):
    sink = _RowSink()
    ep = _episode(sink)
    ep.last_tick = 17
    loops = _loops(ep, 3)
    loops[0].decide = lambda **_: _act_turn("gather", 100, 7)
    loops[0].pending_charge = 4

    def boom(**_):
        raise RuntimeError("adapter blew up")

    loops[1].decide = boom
    called = []
    loops[2].decide = lambda **_: called.append(2) or _act_turn("move_to", 50, 3)
    runner = llm_agent.PerAgentRunner(ep, loops, max_steps=0, parallel=parallel)
    try:
        with pytest.raises(RuntimeError, match="adapter blew up"):
            runner.decide([0, 1, 2], 17)
    finally:
        runner.close()
    written = runner.flush_undelivered(llm_agent.STOP_HOOK_ERROR)
    rows = sink.rows
    assert rows[0]["agent_id"] == 0
    assert rows[0]["action_result"] == "decision_not_landed"
    assert rows[0]["tokens_prompt"] == 100
    assert rows[0]["extra"]["scheduler_stop"] == "hook_error"
    if parallel:
        # Every call was already in flight; all billed decisions are kept.
        assert called == [2] and written == 2
        assert [r["agent_id"] for r in rows] == [0, 2]
    else:
        # Serially the batch stops at the failure: no further model call.
        assert called == [] and written == 1


# ---------------------------------------------------------------------------
# (c) team step budget
# ---------------------------------------------------------------------------

def test_team_scope_grants_the_remaining_budget_in_agent_order():
    ep = _episode()
    loops = _loops(ep, 3)
    loops[0].step = 2
    loops[1].step = 1
    # Agent 2's previous decision is billed but has not written its row.
    loops[2]._undelivered = {"turn": object()}
    for loop in loops.values():
        loop.decide = lambda **_: llm_agent.Turn("continue")
    runner = llm_agent.PerAgentRunner(
        ep, loops, max_steps=5, parallel=False,
        max_steps_scope=llm_agent.MAX_STEPS_SCOPE_TEAM,
    )
    assert runner.team_steps_committed() == 4
    decisions = runner.decide([0, 1], 9)
    assert not decisions[0].retire and decisions[1].retire
    # Per scientist the same state leaves both agents well inside 5 steps.
    agent_runner = llm_agent.PerAgentRunner(ep, loops, max_steps=5, parallel=False)
    decisions = agent_runner.decide([0, 1], 9)
    assert not decisions[0].retire and not decisions[1].retire
    with pytest.raises(ValueError):
        llm_agent.PerAgentRunner(ep, loops, max_steps=5, max_steps_scope="x")


@requires_sim
def test_max_steps_scope_sets_the_team_budget_and_is_recorded(tmp_path):
    per_agent_scope, header_a, _ = _run(tmp_path, tag="scope_agent", max_steps=20)
    team_scope, header_t, _ = _run(
        tmp_path, tag="scope_team", max_steps=20,
        extra_args=("--max-steps-scope", "team"),
    )
    central, header_c, _ = _run(
        tmp_path, tag="scope_central", max_steps=20, architecture="centralized",
        extra_args=("--max-steps-scope", "agent"),
    )
    for result, header, scope in (
        (per_agent_scope, header_a, "agent"),
        (team_scope, header_t, "team"),
        (central, header_c, "team"),
    ):
        assert result["max_steps"] == 20 and header["max_steps"] == 20
        assert result["max_steps_scope"] == scope == header["max_steps_scope"]
        assert result["observation_instrument_version"] == "reboot-6"
        assert header["observation_instrument_version"] == "reboot-6"

    def team_steps(result):
        return sum(entry["steps"] for entry in result["per_agent"].values())

    assert team_steps(per_agent_scope) == 40
    assert all(e["steps"] == 20 for e in per_agent_scope["per_agent"].values())
    assert team_steps(team_scope) == 20
    assert team_scope["outcome"] == per_agent_scope["outcome"] == "max_steps_reached"


# ---------------------------------------------------------------------------
# (a) end to end: advance_ticks raises inside scheduler.run
# ---------------------------------------------------------------------------

@requires_sim
def test_env_failure_inside_the_scheduler_still_reports_and_flushes(tmp_path):
    """advance_ticks raises on the dead-sim path mid-episode. The run still
    prints one RESULT_JSON with an infrastructure outcome, and every billed
    decision reaches the trace, so trace token sums equal the totals."""
    real_advance = llm_agent.ThawEnvironment.advance_ticks
    calls = {"n": 0}

    def flaky_advance(self, params):
        calls["n"] += 1
        if calls["n"] >= 6:
            raise RuntimeError("sim process exited")
        return real_advance(self, params)

    pool = _write_pool(tmp_path, [4000.0, 9000.0, 15000.0])
    with mock.patch.object(
        llm_agent.ThawEnvironment, "advance_ticks", flaky_advance,
    ):
        result, header, steps = _run(
            tmp_path, tag="advance_raises", config="latstress_1x", max_steps=0,
            extra_args=("--latency-replay-rate", "2.0", "--fake-latency-ms", "1",
                        "--injected-latency-file", str(pool),
                        "--injected-latency-seed", "3"),
        )
    assert calls["n"] >= 6
    assert result["outcome"] == "infrastructure_error"
    assert result["infrastructure_error"] == (
        "per-agent scheduler: RuntimeError: sim process exited"
    )
    assert result["scheduler_stop"] == "hook_error"
    assert steps[-1]["action_name"] == "final_state"
    assert steps[-1]["action_result"] == "infrastructure_error"
    flushed = [r for r in steps if r.get("action_result") == "decision_not_landed"]
    assert flushed, "expected a billed decision pending when advance raised"
    assert all(r["scheduler_stop"] == "hook_error" for r in flushed)
    for field in ("tokens_prompt", "tokens_completion"):
        assert sum(int(r.get(field) or 0) for r in steps) == result[field], field
    for agent_id in (0, 1):
        own = [r for r in steps if r["agent_id"] == agent_id]
        assert sum(int(r.get("tokens_prompt") or 0) for r in own) == (
            result["per_agent"][str(agent_id)]["tokens_prompt"]
        )


@requires_sim
def test_a_scientist_whose_observation_never_arrives_stops_the_run_loudly(tmp_path):
    """The paused clock never reads a scientist stale. Scientist 1's
    observations stop reaching the bridge after tick 40 (a sim that stopped
    publishing, or a message dropped): the next wait for the team's
    observation of the tick raises after its bound instead of letting the
    run continue, and the run reports it as an infrastructure error."""
    from openreward import zmq_bridge

    real_loop = zmq_bridge.ZmqBridge._drain_loop

    def drain_loop(self):
        # Drop scientist 1's buffer updates past tick 40 by pinning it.
        original = self._obs_buffers

        class Pinned(dict):
            def __setitem__(self, aid, obs):
                if aid == 1 and int(obs.get("tick", 0)) > 40:
                    return
                super().__setitem__(aid, obs)

        self._obs_buffers = Pinned(original)
        return real_loop(self)

    with mock.patch.object(zmq_bridge, "OBSERVATION_WAIT_TIMEOUT_S", 1.5), \
            mock.patch.object(zmq_bridge.ZmqBridge, "_drain_loop", drain_loop):
        result, _, steps = _run(tmp_path, tag="obs_missing", config="latstress_1x",
                                max_steps=200)
    assert result["outcome"] == "infrastructure_error"
    assert "ObservationWaitTimeout" in result["infrastructure_error"]
    assert "did not all arrive" in result["infrastructure_error"]
    assert steps[-1]["action_result"] == "infrastructure_error"
    # Nothing was decided on a stale view of scientist 1.
    assert all(int(r.get("tick_after") or 0) <= 41 for r in steps
               if r.get("agent_id") == 1 and r.get("action_name") not in
               ("final_state", "terminal_state", "decision_not_landed"))


@requires_sim
def test_extra_tool_calls_do_not_bill_the_response_twice(tmp_path):
    """A response with parallel tool calls (Claude Opus 5.5 issues them) is
    one billed request: the extra_tool_call rows carry no tokens, so the
    trace token sums still equal the episode totals."""
    real_build = llm_agent.build_fake_provider

    def doubling_build(*a, **k):
        provider = real_build(*a, **k)
        real_complete = provider.complete

        def complete(*ca, **ck):
            response = real_complete(*ca, **ck)
            if response.tool_calls:
                first = response.tool_calls[0]
                twin = type(first)(id=first.id + "-twin", function=first.function)
                response = dataclasses.replace(
                    response, tool_calls=list(response.tool_calls) + [twin]
                )
            return response

        provider.complete = complete
        return provider

    with mock.patch.object(llm_agent, "build_fake_provider", doubling_build):
        result, _header, steps = _run(tmp_path, tag="extra_calls", max_steps=6)
    extra = [r for r in steps if r.get("action_result") == "extra_tool_call"]
    assert extra, "expected rejected extra tool calls in the trace"
    assert all(int(r.get("tokens_prompt") or 0) == 0 for r in extra)
    assert all(int(r.get("tokens_completion") or 0) == 0 for r in extra)
    for field in ("tokens_prompt", "tokens_completion"):
        assert sum(int(r.get(field) or 0) for r in steps) == result[field], field
