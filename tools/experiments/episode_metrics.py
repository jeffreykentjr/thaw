"""Per-episode behavioral metrics from the trace and the sim metrics log.

Two independent sources describe one episode:

- the sim's per-tick metrics log (`<condition>/metrics/<slug>.bin`, one
  length-prefixed MessagePack TickMetrics record per tick, decoded by
  tools/decode_metrics.read_records), which carries goods_delivered_this_tick
  and base_health and is independent of the controller instrument;
- the controller trace (`<condition>/traces/<slug>.jsonl`), which carries one
  row per provider call with the action taken and its outcome.

Deposits by tick from the metrics log are the ground truth; the trace count
of successful deposit rows (the frontier-band definition,
tools/rebuttal/analyze_frontier_band.py) is kept as a cross-check column.
Every function tolerates a missing or undecodable input and returns None
values so a summary row can always be written.
"""

from __future__ import annotations

import gzip
import json
import logging
import math
import sys
from pathlib import Path


def resolve_trace(path):
    """Return the trace path that exists: the given path, or its .gz twin.
    Committed runs store traces gzipped (<slug>.jsonl.gz)."""
    path = Path(path)
    if path.is_file():
        return path
    gz = path.with_name(path.name + ".gz")
    if gz.is_file():
        return gz
    return path


def open_text(path):
    """Open a text file, transparently decompressing .gz."""
    path = Path(path)
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8")
    return path.open(encoding="utf-8")

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from decode_metrics import read_records  # type: ignore
else:
    try:
        from tools.decode_metrics import read_records
    except ImportError:  # pragma: no cover - direct import fallback
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from decode_metrics import read_records  # type: ignore

LOG = logging.getLogger(__name__)

DISPATCH_ACTIONS = frozenset({"move_to", "gather", "process", "deposit", "repel"})
CLOCK_ACTIONS = frozenset({"wait_for", "advance_ticks"})
OBSERVE_ACTIONS = frozenset({"observe", "noop"})
TRUNCATION_RETRY_EVENT = "truncated_output_retry"
COMPACTION_EVENT = "compaction"
DEFAULT_TICKS = (2000, 4000, 8000)

BEHAVIOR_KEYS = (
    "decision_turns", "dispatch_turns", "clock_turns", "observe_turns",
    "other_turns", "decision_efficiency", "resets", "output_cap_retries",
    "latency_p50_ms", "latency_p95_ms", "calls", "compactions",
)


def _empty(ticks) -> dict:
    out = {int(t): None for t in ticks}
    out["final"] = None
    return out


def _records(metrics_bin_path):
    """Decoded TickMetrics records, or None when the file is unusable.

    A list is accepted as already-decoded records so callers that read the
    log once can pass it to several functions."""
    if metrics_bin_path is None:
        return None
    if isinstance(metrics_bin_path, list):
        return metrics_bin_path or None
    path = Path(metrics_bin_path)
    if not path.is_file():
        LOG.warning("metrics log missing: %s", path)
        return None
    try:
        records = [
            r for r in read_records(str(path))
            if isinstance(r, dict) and isinstance(r.get("tick"), int)
        ]
    except Exception as exc:  # decode failure of any kind
        LOG.warning("metrics log undecodable: %s (%s)", path, exc)
        return None
    if not records:
        LOG.warning("metrics log has no records: %s", path)
        return None
    return records


def _at_ticks(records, ticks, value_at):
    """For each T, value_at(last record with tick <= T); 'final' is the last
    record. Records are assumed tick-ascending (the sim writes one per tick)."""
    out = _empty(ticks)
    last_by_tick = {}
    for idx, rec in enumerate(records):
        last_by_tick[rec["tick"]] = idx
    for t in ticks:
        candidates = [tick for tick in last_by_tick if tick <= int(t)]
        if candidates:
            out[int(t)] = value_at(records[last_by_tick[max(candidates)]], records)
    out["final"] = value_at(records[-1], records)
    return out


def deposits_by_tick(metrics_bin_path, ticks=DEFAULT_TICKS) -> dict:
    """Cumulative goods delivered by tick T for each T, plus 'final'.

    Returns {T: int|None, ..., 'final': int|None}; None throughout when the
    metrics log is missing or undecodable.
    """
    records = _records(metrics_bin_path)
    if records is None:
        return _empty(ticks)
    prefix = []
    running = 0
    for rec in records:
        running += int(rec.get("goods_delivered_this_tick") or 0)
        prefix.append(running)
    index_of = {id(rec): i for i, rec in enumerate(records)}

    def value_at(rec, recs):
        return prefix[index_of[id(rec)]]

    return _at_ticks(records, ticks, value_at)


def base_health_at(metrics_bin_path, ticks=DEFAULT_TICKS) -> dict:
    """base_health at the last record with tick <= T for each T, plus 'final'."""
    records = _records(metrics_bin_path)
    if records is None:
        return _empty(ticks)
    return _at_ticks(records, ticks, lambda rec, recs: rec.get("base_health"))


def _trace_rows(trace_path):
    """Parsed trace rows, or None when unreadable; a list passes through."""
    if trace_path is None:
        return None
    if isinstance(trace_path, list):
        return trace_path
    path = Path(trace_path)
    if not path.is_file():
        LOG.warning("trace missing: %s", path)
        return None
    rows = []
    try:
        with open_text(resolve_trace(path)) as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(row, dict):
                    rows.append(row)
    except OSError as exc:
        LOG.warning("trace unreadable: %s (%s)", path, exc)
        return None
    return rows


def _is_step(row) -> bool:
    return row.get("record_type", "step") == "step"


def deposits_by_tick_from_trace(trace_path, ticks=DEFAULT_TICKS) -> dict:
    """Successful dispatched deposit rows (action_name == 'deposit',
    action_result == 'success', dispatched not False: the frontier-band
    definition, tools/rebuttal/analyze_frontier_band.py) with tick_after <= T,
    for each T, plus 'final' (all of them)."""
    rows = _trace_rows(trace_path)
    if rows is None:
        return _empty(ticks)
    deposit_ticks = []
    for row in rows:
        if not _is_step(row):
            continue
        if row.get("action_name") != "deposit":
            continue
        if row.get("action_result") != "success":
            continue
        if row.get("dispatched") is False:
            continue
        tick = row.get("tick_after")
        if isinstance(tick, (int, float)):
            deposit_ticks.append(int(tick))
    out = _empty(ticks)
    for t in ticks:
        out[int(t)] = sum(1 for tick in deposit_ticks if tick <= int(t))
    out["final"] = len(deposit_ticks)
    return out


def _nearest_rank(values, fraction):
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, int(math.ceil(fraction * len(ordered))))
    return float(ordered[rank - 1])


# Control rows of a human seat (tools/baselines/human_seat.py).
SEAT_CONTROL_EVENTS = frozenset({
    "seat_attached", "seat_detached", "seat_reminder", "seat_takeover",
})


def dispatch_actions_for_trace(rows, header=None):
    """Extend the published action set only for explicitly enabled tools."""
    if header is None:
        header = next((r for r in rows if r.get('record_type') == 'episode_header'), {})
    actions = DISPATCH_ACTIONS
    if header.get('economy_tools') is True:
        actions |= {'store_raw', 'take_raw'}
    if header.get('infrastructure_tools') is True:
        actions |= {'build', 'repair', 'maintain'}
    return actions


def episode_behavior(trace_path, *, header=None) -> dict:
    """Turn accounting over the trace's step rows with agent_id >= 0.

    Control-event rows (agent_id == -1) and the episode header are excluded
    from the decision denominator; output_cap_retries counts the
    truncated_output_retry control events; resets counts rows with a truthy
    conversation_reset; latency percentiles are over inference_wall_ms
    (nearest-rank) of agent_id >= 0 step rows; calls counts rows carrying an
    inference_wall_ms (the frontier-band definition: one provider round trip
    per row, which excludes the final-state row that carries tokens 0);
    compaction rows (action_name compaction: the summary call of a context
    compaction) are counted as compactions and excluded from calls so the
    per-call cost and cache bands keep their meaning.
    """
    rows = _trace_rows(trace_path)
    empty = {key: None for key in BEHAVIOR_KEYS}
    if rows is None:
        return empty
    dispatch_actions = dispatch_actions_for_trace(rows, header)
    decision = dispatch = clock = observe = other = 0
    resets = retries = calls = compactions = 0
    latencies = []
    for row in rows:
        if not _is_step(row):
            continue
        if row.get("conversation_reset"):
            resets += 1
        if row.get("action_name") == COMPACTION_EVENT:
            compactions += 1
            continue
        if row.get("action_name") in SEAT_CONTROL_EVENTS:
            # A human seat's attach, detach, reminder and takeover rows:
            # the seat's, not a decision (they consume no step).
            continue
        wall = row.get("inference_wall_ms")
        has_wall = isinstance(wall, (int, float)) and not isinstance(wall, bool)
        if has_wall:
            calls += 1
        agent_id = row.get("agent_id")
        if not isinstance(agent_id, int) or agent_id < 0:
            if row.get("action_name") == TRUNCATION_RETRY_EVENT:
                retries += 1
            continue
        if has_wall:
            latencies.append(float(wall))
        name = row.get("action_name")
        decision += 1
        if (name in dispatch_actions and row.get("action_valid") is not False
                and (dispatch_actions == DISPATCH_ACTIONS or row.get('dispatched', True) is not False)):
            dispatch += 1
        elif name in CLOCK_ACTIONS:
            clock += 1
        elif name in OBSERVE_ACTIONS:
            observe += 1
        else:
            other += 1
    return {
        "decision_turns": decision,
        "dispatch_turns": dispatch,
        "clock_turns": clock,
        "observe_turns": observe,
        "other_turns": other,
        "decision_efficiency": (dispatch / decision) if decision else None,
        "resets": resets,
        "output_cap_retries": retries,
        "latency_p50_ms": _nearest_rank(latencies, 0.5),
        "latency_p95_ms": _nearest_rank(latencies, 0.95),
        "calls": calls,
        "compactions": compactions,
    }


# Amendment (harness_fixes_2026_09_10): an episode whose last trace row was
# advanced by more than this many replay ticks with no model output behind
# them (inference_wall_ms null) ended on a provider fault billed to the clock,
# not on a controller decision. The threshold is above any single-turn
# advance a completed request produced in the archived latency arms other
# than the fault rows themselves.
TERMINAL_LATENCY_FAULT_TICKS = 500


def terminal_latency_fault(trace_path, threshold=TERMINAL_LATENCY_FAULT_TICKS) -> dict:
    """Whether the trace's last step row is a clock-billed provider fault.

    Returns {'terminal_latency_advanced_ticks', 'terminal_inference_wall_ms',
    'terminal_latency_fault'}; the flag is True when the last step row
    carries latency_advanced_ticks above threshold and a null
    inference_wall_ms, None when the trace is unreadable or has no step rows.
    """
    out = {
        "terminal_latency_advanced_ticks": None,
        "terminal_inference_wall_ms": None,
        "terminal_latency_fault": None,
    }
    rows = _trace_rows(trace_path)
    if rows is None:
        return out
    steps = [row for row in rows if _is_step(row)]
    if not steps:
        return out
    last = steps[-1]
    advanced = last.get("latency_advanced_ticks")
    wall = last.get("inference_wall_ms")
    has_advanced = isinstance(advanced, (int, float)) and not isinstance(advanced, bool)
    has_wall = isinstance(wall, (int, float)) and not isinstance(wall, bool)
    out["terminal_latency_advanced_ticks"] = int(advanced) if has_advanced else None
    out["terminal_inference_wall_ms"] = float(wall) if has_wall else None
    out["terminal_latency_fault"] = bool(
        has_advanced and not has_wall and int(advanced) > int(threshold)
    )
    return out


SUMMARY_KEYS = (
    "deposits_total", "deposits_by_2000", "deposits_by_4000",
    "deposits_by_8000", "deposits_trace_total", "decision_turns",
    "dispatch_turns", "clock_turns", "decision_efficiency",
    "latency_p50_ms", "latency_p95_ms", "compactions",
)


def summarize_episode(trace_path, metrics_path, ticks=DEFAULT_TICKS) -> dict:
    """Flat dict of summary-row columns for one episode.

    deposits_total and deposits_by_<T> come from the metrics log; the
    deposits_trace_total cross-check and the turn accounting come from the
    trace. Missing inputs yield None for the affected columns.
    """
    ticks = tuple(int(t) for t in ticks)
    records = _records(metrics_path)
    rows = _trace_rows(trace_path)
    by_tick = deposits_by_tick(records, ticks)
    from_trace = deposits_by_tick_from_trace(rows, ticks)
    behavior = episode_behavior(rows)
    out = {
        "deposits_total": by_tick["final"],
        "deposits_trace_total": from_trace["final"],
    }
    for t in ticks:
        out[f"deposits_by_{t}"] = by_tick[t]
    for key in (
        "decision_turns", "dispatch_turns", "clock_turns",
        "decision_efficiency", "latency_p50_ms", "latency_p95_ms", "compactions",
    ):
        out[key] = behavior[key]
    # Not a summary-row column (SUMMARY_KEYS): the runner folds it into
    # termination_class / censor_reason / infra_excluded.
    out["terminal_latency_fault"] = terminal_latency_fault(rows)["terminal_latency_fault"]
    return out
