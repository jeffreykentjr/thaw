"""Observable hosted-request timing and exact simulation-clock inputs.

Request windows include server work and transport. Neither their duration nor
time to first token separates queueing, network and hidden reasoning.
"""

from __future__ import annotations

import math
import time


class DecisionTiming:
    """Measure outer provider attempts and runner backoff without changing billing."""

    def __init__(self, clock=time.perf_counter_ns):
        self.clock = clock
        self.start_ns = clock()
        self.requests = []
        self.backoff_ns = 0

    def call(self, complete, *args, **kwargs):
        start = self.clock()
        response = None
        error = None
        try:
            response = complete(*args, **kwargs)
            return response
        except BaseException as exc:
            error = type(exc).__name__
            raise
        finally:
            end = self.clock()
            meta = getattr(response, "request_meta", None) or {}
            compaction = meta.get("compaction_wall_ms")
            if type(meta.get("compaction_wall_ns")) is int:
                compaction = meta["compaction_wall_ns"] / 1e6
            if type(compaction) not in (int, float) or not math.isfinite(compaction):
                compaction = None
            self.requests.append({
                "start_ns": start, "end_ns": end, "duration_ns": end - start,
                "error_type": error,
                "response_id": getattr(response, "provider_response_id", None),
                "output_status": getattr(response, "output_status", None),
                "compaction_ms_within_request": compaction,
            })

    def sleep(self, seconds, *, sleeper=time.sleep):
        start = self.clock()
        try:
            sleeper(seconds)
        finally:
            self.backoff_ns += self.clock() - start

    def snapshot(self):
        end = self.clock()
        request_ns = sum(row["duration_ns"] for row in self.requests)
        elapsed_ns = end - self.start_ns
        return {
            "start_ns": self.start_ns, "end_ns": end, "elapsed_ns": elapsed_ns,
            "request_window_ns": request_ns, "runner_backoff_ns": self.backoff_ns,
            "runner_other_ns": max(0, elapsed_ns - request_ns - self.backoff_ns),
            "requests": [dict(row) for row in self.requests],
            "provider_queue_ms": None, "network_ms": None, "hidden_reasoning_ms": None,
        }


def validate_clock_input(value):
    """Recompute a billed interval from its unrounded input and fractional carry."""
    if not isinstance(value, dict):
        raise ValueError("clock input must be an object")
    for name in ("measured_ms", "applied_ms", "added_delay_ms", "rate_hz",
                 "carry_before", "carry_after"):
        number = value.get(name)
        if type(number) not in (int, float) or not math.isfinite(number):
            raise ValueError(f"clock input {name} must be finite")
    if (min(value["measured_ms"], value["applied_ms"], value["added_delay_ms"]) < 0
            or value["rate_hz"] <= 0
            or not -1e-10 <= value["carry_before"] < 1
            or not -1e-10 <= value["carry_after"] < 1):
        raise ValueError("clock input outside its range")
    sampled = value.get("sampled")
    if type(sampled) is not bool:
        raise ValueError("clock input sampled flag must be boolean")
    if not sampled and value["applied_ms"] != value["measured_ms"]:
        raise ValueError("measured clock replaced its measured duration")
    ticks = value.get("charged_ticks")
    if type(ticks) is not int or ticks < 0:
        raise ValueError("clock input charged_ticks must be a nonnegative integer")
    total = (value["carry_before"] + (value["applied_ms"] / 1000
             + value["added_delay_ms"] / 1000) * value["rate_hz"])
    expected = math.floor(total + 1e-12)
    requested = value.get("requested_ticks", ticks)
    clipped = value.get("terminal_clipped", False)
    if (type(requested) is not int or requested != expected or ticks > requested
            or type(clipped) is not bool or (ticks != requested and not clipped)
            or not math.isclose(value["carry_after"], total - expected,
                                             rel_tol=0, abs_tol=1e-12)):
        raise ValueError("clock input does not reproduce its charge or carry")
    return ticks
