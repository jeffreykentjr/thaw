"""Tests for episode_metrics: deposits by tick from the sim metrics log and
the trace, turn accounting, and the runner's schema-6 columns end to end
through the fake provider (skipped when the sim binary is absent).

    python -m pytest tools/experiments/test_episode_metrics.py -q
"""

from __future__ import annotations

import json
import os
import struct
from pathlib import Path

import msgpack
import pytest

from tools.experiments import episode_metrics as em



def write_metrics(path: Path, deliveries_by_tick, base_health=100.0):
    """Write TickMetrics records the way the sim does: [u32 LE len][msgpack
    positional array], one record per tick starting at tick 1."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        for tick, delivered in enumerate(deliveries_by_tick, start=1):
            record = [
                tick, float(tick), 0.0, base_health, 0.0, [], 0.0, 0, 0, 0,
                delivered, 0, [],
            ]
            payload = msgpack.packb(record, use_bin_type=True)
            handle.write(struct.pack("<I", len(payload)))
            handle.write(payload)
    return path


def step(step_no, tick, name, *, agent_id=0, valid=True, result="success",
         wall=None, tokens=100, reset=False):
    row = {
        "record_type": "step", "step": step_no, "tick_before": tick,
        "tick_after": tick, "agent_id": agent_id, "action_name": name,
        "action_valid": valid, "action_result": result,
        "tokens_prompt": tokens, "tokens_completion": 5,
    }
    if wall is not None:
        row["inference_wall_ms"] = wall
    if reset:
        row["conversation_reset"] = True
    return row


def write_trace(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as handle:
        handle.write(json.dumps({"record_type": "episode_header"}) + "\n")
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    return path


def test_deposits_by_tick_prefix_sums(tmp_path):
    # deliveries at ticks 3, 5 (two), 9
    deliveries = [0, 0, 1, 0, 2, 0, 0, 0, 1, 0]
    path = write_metrics(tmp_path / "m.bin", deliveries)
    out = em.deposits_by_tick(path, (2, 4, 5, 8, 100))
    assert out == {2: 0, 4: 1, 5: 3, 8: 3, 100: 4, "final": 4}


def test_deposits_by_tick_before_first_record_is_none(tmp_path):
    path = write_metrics(tmp_path / "m.bin", [1, 0])
    out = em.deposits_by_tick(path, (0,))
    assert out[0] is None
    assert out["final"] == 1


def test_base_health_at(tmp_path):
    path = write_metrics(tmp_path / "m.bin", [0, 0, 0], base_health=77.5)
    out = em.base_health_at(path, (2,))
    assert out == {2: 77.5, "final": 77.5}


def test_missing_or_corrupt_metrics_yield_none(tmp_path):
    assert em.deposits_by_tick(tmp_path / "absent.bin", (10,)) == {10: None, "final": None}
    bad = tmp_path / "bad.bin"
    bad.write_bytes(b"\x00\x00\x00\x05abc")
    assert em.deposits_by_tick(bad, (10,)) == {10: None, "final": None}


def test_deposits_from_trace_counts_successful_deposits_only(tmp_path):
    rows = [
        step(0, 10, "deposit"),
        step(1, 20, "deposit", result="failed"),
        step(2, 30, "deposit", valid=False, result="success"),
        step(3, 40, "gather"),
        step(4, 50, "deposit"),
        dict(step(5, 55, "deposit"), dispatched=False),
    ]
    path = write_trace(tmp_path / "t.jsonl", rows)
    out = em.deposits_by_tick_from_trace(path, (15, 45, 60))
    # The frontier-band definition (analyze_frontier_band.py): action_name
    # deposit, action_result success, dispatched not False. action_valid is
    # not part of it, so step 2 counts; the undispatched step 5 does not.
    assert out == {15: 1, 45: 2, 60: 3, "final": 3}


@pytest.mark.parametrize('header,expected', [
    ({}, 1), ({'economy_tools': True}, 3),
    ({'infrastructure_tools': True}, 4),
    ({'economy_tools': True, 'infrastructure_tools': True}, 6),
])
def test_declared_advanced_tools_extend_valid_dispatch_turns_only(header, expected):
    rows = [dict(record_type='episode_header', **header)]
    for i, name in enumerate(('gather', 'store_raw', 'take_raw', 'build', 'repair', 'maintain')):
        rows.append(dict(step(i, i + 1, name), dispatched=True))
    rows.append(dict(step(6, 7, 'take_raw', valid=False), dispatched=True))
    rows.append(dict(step(7, 8, 'store_raw'), dispatched=False))
    result = em.episode_behavior(rows)
    assert result['dispatch_turns'] == expected
    assert result['decision_turns'] == 8


def test_episode_behavior_accounting(tmp_path):
    rows = [
        step(0, 1, "observe", wall=100.0),
        step(1, 2, "gather", wall=200.0),
        step(2, 3, "wait_for", wall=300.0),
        step(3, 4, "deposit", valid=False, wall=400.0),
        step(4, 5, "advance_ticks", wall=500.0, reset=True),
        step(5, 6, "get_rules", wall=600.0),
        step(6, 7, "process", wall=700.0),
        # control rows: excluded from decisions, retry counted
        {"record_type": "step", "agent_id": -1,
         "action_name": "truncated_output_retry", "tokens_prompt": 50},
        {"record_type": "step", "agent_id": -1,
         "action_name": "provider_request", "tokens_prompt": 0},
        # a control row that carries a latency (e.g. provider_failure):
        # counted as a call, excluded from the latency percentiles
        {"record_type": "step", "agent_id": -1,
         "action_name": "provider_failure", "tokens_prompt": 0,
         "inference_wall_ms": 9000.0},
        # the final-state row carries tokens 0 and no latency: not a call
        {"record_type": "step", "agent_id": -1,
         "action_name": "final_state", "tokens_prompt": 0},
    ]
    out = em.episode_behavior(write_trace(tmp_path / "t.jsonl", rows))
    assert out["decision_turns"] == 7
    assert out["dispatch_turns"] == 2  # gather, process; invalid deposit excluded
    assert out["clock_turns"] == 2
    assert out["observe_turns"] == 1
    assert out["other_turns"] == 2  # invalid deposit, get_rules
    assert out["decision_efficiency"] == pytest.approx(2 / 7)
    assert out["resets"] == 1
    assert out["output_cap_retries"] == 1
    # calls: rows with an inference_wall_ms (one provider round trip each)
    assert out["calls"] == 8
    # percentiles over decision rows only (the 9000 ms control row is out)
    assert out["latency_p50_ms"] == 400.0
    assert out["latency_p95_ms"] == 700.0


def test_episode_behavior_missing_trace(tmp_path):
    out = em.episode_behavior(tmp_path / "absent.jsonl")
    assert all(value is None for value in out.values())


def test_summarize_episode_combines_sources(tmp_path):
    metrics = write_metrics(tmp_path / "m.bin", [0, 1, 0, 1, 0, 0, 1])
    rows = [step(0, 2, "deposit"), step(1, 4, "deposit"), step(2, 7, "deposit")]
    trace = write_trace(tmp_path / "t.jsonl", rows)
    out = em.summarize_episode(trace, metrics, ticks=(3, 6))
    assert out["deposits_total"] == 3
    assert out["deposits_trace_total"] == 3
    assert out["deposits_by_3"] == 1
    assert out["deposits_by_6"] == 2
    assert out["dispatch_turns"] == 3
    assert out["decision_efficiency"] == 1.0
    assert set(out) == {
        "deposits_total", "deposits_trace_total", "deposits_by_3",
        "deposits_by_6", "decision_turns", "dispatch_turns", "clock_turns",
        "decision_efficiency", "latency_p50_ms", "latency_p95_ms", "compactions",
        "terminal_latency_fault",
    }
    assert out["terminal_latency_fault"] is False


def test_summarize_episode_default_ticks_and_missing_inputs():
    out = em.summarize_episode(None, None)
    assert set(out) == set(em.SUMMARY_KEYS) | {"terminal_latency_fault"}
    assert all(value is None for value in out.values())


# --------------------------------------------------------------------------- #
# End to end through the runner with the fake provider (real sim, USD 0)
# --------------------------------------------------------------------------- #
def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


@pytest.mark.skipif(
    not _sim_binary_available(),
    reason="thaw-sim binary not built in this checkout",
)
def test_runner_fake_provider_rows_carry_schema_6_columns(tmp_path, monkeypatch):
    """Drive run() in-process (the provenance gate is patched so a dirty dev
    worktree does not block the test); everything else is the real path:
    real sim, fake provider, trace, metrics log, summary row, ledger."""
    from tools.experiments import run_level_matrix as rlm

    monkeypatch.delenv("THAW_AWS_PROFILE", raising=False)
    monkeypatch.setattr(rlm, "AWS_PROFILE", None)
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "test"})
    monkeypatch.setattr(rlm, "sync_dir_to_s3", lambda *a, **k: True)
    parser = rlm.build_arg_parser()
    args = parser.parse_args([
        "--out-dir", str(tmp_path / "out"),
        "--batch-id", "episode-metrics-fake",
        "--family", "1x",
        "--conditions", "terra_L1_paused",
        "--seeds", "0", "--include-smoke-seed",
        "--llm-provider", "fake",
        "--llm-conversation-mode", "stateless",
        "--llm-cache-mode", "implicit",
        "--llm-max-steps", "20",
        "--llm-workers", "1",
        "--max-spend-usd", "50",
        "--spend-ledger", str(tmp_path / "ledger.jsonl"),
        "--episode-cost-estimate-usd", "1",
    ])
    assert rlm.run(args) == 0
    rows = [
        json.loads(line)
        for line in (tmp_path / "out" / "summary.jsonl").read_text().splitlines()
        if line.strip()
    ]
    assert len(rows) == 1
    row = rows[0]
    assert row["schema_version"] == 8
    for key in em.SUMMARY_KEYS:
        assert key in row, key
    # The sim writes its metrics log through an 8 KiB BufWriter that is
    # flushed when it fills and at episode end; a 20-step fake episode is
    # killed by the action cap after a few ticks, so the log may be empty. When it has records the two
    # deposit sources must agree; the trace-derived count is always present.
    assert row["deposits_trace_total"] == 0  # round-robin fake never succeeds a deposit
    metrics = tmp_path / "out" / "terra_L1_paused" / "metrics" / "terra_L1_paused_s0_a1.bin"
    if metrics.stat().st_size > 0:
        assert row["deposits_total"] == row["deposits_trace_total"]
    else:
        assert row["deposits_total"] is None
    assert row["decision_turns"] == 20
    assert row["dispatch_turns"] + row["clock_turns"] <= row["decision_turns"]
    assert row["latency_p50_ms"] is not None
    assert row["steps"] == 21  # RESULT_JSON loop counter reaches the row
    assert row["total_reward"] is not None
    # No terminal EpisodeScore for an action-capped episode.
    assert "mean_throughput" in row


def test_compaction_rows_counted_and_excluded_from_calls():
    import episode_metrics as em
    rows = [
        {"record_type": "episode_header"},
        {"record_type": "step", "agent_id": 0, "action_name": "observe", "inference_wall_ms": 900.0,
         "tokens_prompt": 5000, "action_valid": True},
        {"record_type": "step", "agent_id": 1, "action_name": "gather", "inference_wall_ms": 1100.0,
         "tokens_prompt": 6000, "action_valid": True},
        {"record_type": "step", "agent_id": -1, "action_name": "compaction", "inference_wall_ms": 2500.0,
         "tokens_prompt": 120500, "tokens_completion": 400, "model_response": True, "clock_billed": True},
        {"record_type": "step", "agent_id": 0, "action_name": "gather", "inference_wall_ms": 1000.0,
         "tokens_prompt": 7000, "action_valid": True, "conversation_reset": True},
    ]
    b = em.episode_behavior(rows)
    assert b["calls"] == 3
    assert b["compactions"] == 1
    assert b["resets"] == 1
    assert b["decision_turns"] == 3 and b["dispatch_turns"] == 2
    assert "compactions" in em.SUMMARY_KEYS and "compactions" in em.BEHAVIOR_KEYS


def test_a_human_seats_control_rows_are_not_decisions():
    """HS-6: the seat's attach, detach, reminder and takeover rows consume no
    step and are left out of the turn accounting."""
    rows = [
        {"record_type": "episode_header"},
        {"record_type": "step", "agent_id": 0, "action_name": "seat_attached",
         "seat": "human"},
        {"record_type": "step", "agent_id": 0, "action_name": "move_to", "action_valid": True,
         "seat": "human", "seat_source": "click", "decided_tick": 1, "land_tick": 17},
        {"record_type": "step", "agent_id": 0, "action_name": "seat_reminder", "seat": "human"},
        {"record_type": "step", "agent_id": 0, "action_name": "seat_detached", "seat": "human"},
        {"record_type": "step", "agent_id": 0, "action_name": "wait_for", "seat": "human"},
    ]
    b = em.episode_behavior(rows)
    assert b["decision_turns"] == 2 and b["dispatch_turns"] == 1 and b["other_turns"] == 0


# harness_fixes_2026_09_10, defect 6: terminal latency-fault detection.

def _step(**fields):
    row = {"record_type": "step", "agent_id": -1}
    row.update(fields)
    return row


def test_terminal_latency_fault_flags_a_billed_terminal_row_with_no_output():
    # luna s217: terminal_state row +935 ticks, inference_wall_ms null.
    rows = [
        {"record_type": "episode_header"},
        _step(action_name="observe", agent_id=0, inference_wall_ms=800.0,
              latency_advanced_ticks=6),
        _step(action_name="terminal_state", action_result="terminal_loss",
              inference_wall_ms=None, latency_advanced_ticks=935),
    ]
    out = em.terminal_latency_fault(rows)
    assert out == {
        "terminal_latency_advanced_ticks": 935,
        "terminal_inference_wall_ms": None,
        "terminal_latency_fault": True,
    }


def test_terminal_latency_fault_is_false_for_measured_or_small_advances():
    # A slow-but-completed turn carries its wall: not a fault.
    measured = [_step(action_name="terminal_state", inference_wall_ms=120763.7,
                      latency_advanced_ticks=966)]
    assert em.terminal_latency_fault(measured)["terminal_latency_fault"] is False
    # A small unmeasured advance (the normal death-row bookkeeping) is not a fault.
    small = [_step(action_name="terminal_state", inference_wall_ms=None,
                   latency_advanced_ticks=5)]
    assert em.terminal_latency_fault(small)["terminal_latency_fault"] is False
    # Exactly the threshold is not above it.
    edge = [_step(action_name="terminal_state", inference_wall_ms=None,
                  latency_advanced_ticks=em.TERMINAL_LATENCY_FAULT_TICKS)]
    assert em.terminal_latency_fault(edge)["terminal_latency_fault"] is False
    # Paused-arm rows carry 0.
    paused = [_step(action_name="final_state", inference_wall_ms=None,
                    latency_advanced_ticks=0)]
    assert em.terminal_latency_fault(paused)["terminal_latency_fault"] is False


def test_terminal_latency_fault_none_without_rows():
    assert em.terminal_latency_fault(None)["terminal_latency_fault"] is None
    assert em.terminal_latency_fault([{"record_type": "episode_header"}])["terminal_latency_fault"] is None
    summary = em.summarize_episode(None, None)
    assert summary["terminal_latency_fault"] is None
    assert "terminal_latency_fault" not in em.SUMMARY_KEYS
