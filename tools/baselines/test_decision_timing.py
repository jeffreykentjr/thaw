"""Observed request spans and unrounded charges reproduce the simulation clock."""

from copy import deepcopy
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decision_timing import DecisionTiming, validate_clock_input
import llm_agent


def test_request_backoff_and_local_spans_are_disjoint_with_compaction_nested():
    now = [0]
    timer = DecisionTiming(clock=lambda: now[0])
    def complete():
        now[0] += 200_000_000
        return SimpleNamespace(provider_response_id="request-1", output_status="completed",
                               request_meta={"compaction_wall_ms": 75.0})
    timer.call(complete)
    def sleep(seconds):
        now[0] += int(seconds * 1e9)
    timer.sleep(.05, sleeper=sleep)
    now[0] += 10_000_000
    report = timer.snapshot()
    assert report["elapsed_ns"] == 260_000_000
    assert report["request_window_ns"] == 200_000_000
    assert report["runner_backoff_ns"] == 50_000_000
    assert report["runner_other_ns"] == 10_000_000
    assert report["requests"][0]["compaction_ms_within_request"] == 75.0
    assert report["provider_queue_ms"] is report["network_ms"] is report["hidden_reasoning_ms"] is None


def test_failed_attempts_and_retry_windows_are_not_lost_or_relabelled():
    now = [0]
    timer = DecisionTiming(clock=lambda: now[0])
    def fail():
        now[0] += 100
        raise TimeoutError("not a response")
    with pytest.raises(TimeoutError):
        timer.call(fail)
    first = timer.snapshot()
    timer.call(lambda: SimpleNamespace(request_meta={}))
    assert len(first["requests"]) == 1
    report = timer.snapshot()
    assert len(report["requests"]) == 2
    assert report["requests"][0]["error_type"] == "TimeoutError"
    assert report["requests"][0]["response_id"] is None
    assert report["requests"][1]["error_type"] is None


def _charge(milliseconds=123.456789, carry=0.2):
    ticks, after = llm_agent.latency_replay_ticks(milliseconds / 1000, 8, carry)
    return dict(measured_ms=milliseconds, applied_ms=milliseconds, added_delay_ms=0,
                rate_hz=8, carry_before=carry, carry_after=after,
                charged_ticks=ticks, sampled=False)


@pytest.mark.parametrize("milliseconds", [0, 0.0001, 123.456789, 125, 80000])
def test_unrounded_interval_reproduces_integer_charge_and_fractional_carry(milliseconds):
    record = _charge(milliseconds)
    assert validate_clock_input(json.loads(json.dumps(record))) == record["charged_ticks"]


@pytest.mark.parametrize("field,value", [
    ("charged_ticks", True), ("charged_ticks", 999), ("rate_hz", 0),
    ("measured_ms", math.nan), ("applied_ms", math.inf),
    ("carry_after", .7), ("carry_before", -1), ("sampled", 1),
])
def test_inconsistent_or_invalid_clock_inputs_are_refused(field, value):
    record = {**_charge(), field: value}
    with pytest.raises(ValueError):
        validate_clock_input(record)


def test_sampled_input_distinguishes_observed_duration_from_applied_draw():
    record = {**_charge(125), "measured_ms": 9999, "sampled": True}
    assert validate_clock_input(record) == 1
    record["sampled"] = False
    with pytest.raises(ValueError, match="replaced"):
        validate_clock_input(record)


def test_terminal_clipping_keeps_requested_charge_and_actual_advance_distinct():
    record = {**_charge(10000), "requested_ticks": 80, "charged_ticks": 30,
              "terminal_clipped": True}
    assert validate_clock_input(record) == 30
    record["terminal_clipped"] = False
    with pytest.raises(ValueError):
        validate_clock_input(record)


def test_trace_diagnostics_detect_tampering_and_discontinuous_carry(tmp_path):
    first = _charge(100)
    second = _charge(100, first["carry_after"])
    def row(value):
        return dict(record_type="step", agent_id=0, clock_billed=True,
                    latency_advanced_ticks=value["charged_ticks"],
                    latency_replay_rate=8, clock_input=value)
    rows = [row(first), row(second)]
    target = tmp_path / "trace.jsonl"
    loops = [SimpleNamespace(agent_id=0, latency_replay_total_ticks=sum(
        item["latency_advanced_ticks"] for item in rows))]
    def check(values):
        target.write_text("".join(json.dumps(item) + "\n" for item in values))
        return llm_agent.clock_charge_diagnostics(target, loops)
    report = check(rows)
    assert report["charges_match"] and report["precise_inputs_match"]
    assert report["precise_input_rows"] == 2
    for invalid in (True, float("nan"), float("inf"), 0):
        damaged = deepcopy(rows)
        damaged[0]["latency_replay_rate"] = invalid
        assert not check(damaged)["precise_inputs_match"]
    damaged = deepcopy(rows)
    damaged[1]["clock_input"] = _charge(100, .25)
    damaged[1]["latency_advanced_ticks"] = damaged[1]["clock_input"]["charged_ticks"]
    assert not check(damaged)["precise_inputs_match"]
    old = [{key: value for key, value in item.items() if key != "clock_input"} for item in rows]
    legacy = check(old)
    assert legacy["charges_match"]
    assert not legacy["precise_inputs_match"] and legacy["missing_clock_inputs"] == 2
