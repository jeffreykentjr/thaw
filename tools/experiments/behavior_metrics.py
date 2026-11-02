#!/usr/bin/env python3
"""Per-episode behavior features from the Thaw benchmark corpus mirror.

Three sources describe one episode; every feature name carries the source
it was read from as a suffix so the CSV is self-describing:

- _bin: the sim's per-tick metrics log (instrument independent; positions,
  action types, goods delivered, base health, routes, nodes);
- _trace: the LLM controller's step trace (decisions, tokens, latency,
  buffer snapshots, JSON observations);
- _log: the runner's stdout log (RESULT_JSON, scripted step lines, OBS
  samples, the realized-gap line);
- _summary: the batch summary.jsonl row (identity and campaign columns).

Subcommands:

    extract   walk <corpus>/**/summary.jsonl, match slugs to files, compute
              features per episode (multiprocessing), write
              features/episode_features.{csv,jsonl} and extract_log.md
    aggregate cell statistics with percentile-bootstrap CIs
    matched   heuristic curve interpolation at each LLM cell's realized gap
    verify    cross-source consistency checks -> verification.md

Corpus layout: <corpus>/<phase>/<batch>/[<run_dir>/]<condition_id>/
{logs,traces,metrics}/<condition_id>_s<seed>_a<attempt>.{log,jsonl[.gz],bin}
with summary.jsonl and manifest.json next to the condition dirs.
"""

from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import json
import math
import multiprocessing
import re
import statistics
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
if str(_HERE.parent) not in sys.path:
    sys.path.insert(0, str(_HERE.parent))

from decode_metrics import read_records  # noqa: E402
from episode_metrics import (  # noqa: E402
    CLOCK_ACTIONS, DISPATCH_ACTIONS, OBSERVE_ACTIONS, _trace_rows,
    deposits_by_tick_from_trace, episode_behavior, open_text, resolve_trace,
    dispatch_actions_for_trace,
)
from behavioral_readouts import (  # noqa: E402
    ACCEPTED_GATHER_RESULTS, CONTROL_ACTION_NAMES, _gather_lane,
    _is_decision_turn, _observation_json, episode_readout, node_resource_map,
)
from behavior_geometry import (  # noqa: E402
    LANES, ON_ROUTE, RESOURCE_TO_LANE, Geometry, load_geometry, path_length,
    service_loop_ticks, zone_track,
)
from analyze_level_matrix import (  # noqa: E402
    bootstrap_mean_ci, cell_rng_seed, interp_median_s,
)

# Same regex as run_level_matrix.RESULT_RE (copied so this module does not
# import the runner and its dependencies).
RESULT_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)
STEP_RE = re.compile(
    r"^step=\s*(?P<step>\d+)\s+tick=\s*(?P<tick>\d+)\s+agent=\s*(?P<agent>\d+)"
    r"\s+(?P<action>\S+)(?:\s+critical=(?P<lane>\w+)\((?P<pct>-?\d+)%\))?"
    r"(?:\s+energy=\s*(?P<energy>[-\d.]+))?"
)
OBS_RE = re.compile(
    r"^OBS\s+tick=\s*(?P<tick>\d+)\s+agent=\s*(?P<agent>\d+)\s+zone=\s*(?P<zone>\S+)"
    r"\s+pos=\((?P<x>[-\d.eE+]+),\s*(?P<y>[-\d.eE+]+)\)\s+energy=\s*(?P<energy>[-\d.]+)"
    r".*?T=\s*(?P<t>[-\d.]+)\s+P=\s*(?P<p>[-\d.]+)\s+B=\s*(?P<b>[-\d.]+)"
)
GAP_RE = re.compile(
    r"^Realized gap mean/cv:\s*(?P<mean>[-\d.eE+]+|nan)\s*/\s*(?P<cv>[-\d.eE+]+|nan)"
)
DEPOSIT_DETAIL_RE = re.compile(r"deposited\s+(\d+)\s+(\w+)")

ACTION_CODES = {
    "noop": 0, "move": 1, "gather": 2, "process": 3, "deposit": 4,
    "repel": 5, "build": 6, "repair": 7, "send_message": 8,
}
ACTION_NAMES = {v: k for k, v in ACTION_CODES.items()}
OTHER_CODE = 9
# deposit is instantaneous and never appears as a per-tick action_type, so
# it has no share column.
SHARE_ACTIONS = ("noop", "move", "gather", "process")
BANK_HIGH = 0.8
BANK_LOW = 0.4
# a node is depleted when it holds less than one gather batch
NODE_BATCH_UNITS = 5.0
# lane runway under this many service loops is critical
CRITICAL_LOOPS = 2.0
STALE_FAILED_RESULTS = ("failed_precondition", "tool_error")
BUSY_ONSET_CODES = (1, 2, 3, 4, 5)

WINDOW_TICKS = 600
ROLE_WINDOW_TICKS = 500
EVENT_LOOKBACK_TICKS = 500
COMPACTION_WINDOW = 30
EXHAUSTED_ENERGY = 1e-6
OVERRUN_TOLERANCE = 100

# Largest realized dispatch gap the greedy heuristic tolerates at survival
# >= 0.9, per level (from the campaign's holdable-gap analysis).
HOLDABLE_GAP = {
    "E133B50": 35.0, "E160S130B50": 29.0, "THAW": 40.0, "FLOODR3": 2.0,
    "LATSTRESS": 8.8, "L0": 55.7, "L1": 41.7,
}

INFRA_OUTCOMES = ("infrastructure_failure", "provider_failure")

IDENTITY_FIELDS = (
    "batch_id", "condition_id", "controller", "stratum", "level", "config",
    "cadence_arm", "cadence_mode", "latency_replay_rate", "reasoning_effort",
    "seed", "attempt", "outcome", "survival_fraction", "survival_ticks",
    "realized_mean_gap", "realized_cv", "realized_dispatch_count",
    "served_model", "censored", "censor_reason", "infra_excluded", "cost_usd",
    "max_ticks", "deposits_total", "deposits_trace_total", "decision_turns",
    "dispatch_turns", "clock_turns", "decision_efficiency", "latency_p50_ms",
    "latency_p95_ms", "tokens_prompt", "tokens_completion", "tokens_cached",
    "tokens_cache_write", "compaction_count", "schema_version", "run_id",
    "wall_seconds", "mean_throughput", "energy_efficiency",
)

TIER1_METRICS = (
    "survival_fraction_summary", "deposits_total_bin",
    "time_to_first_deposit_bin", "deposit_interarrival_mean_bin",
    "deposit_interarrival_cv_bin", "longest_drought_ticks_bin",
    "window600_throughput_p50_bin", "window600_throughput_p90_bin",
    "zero_deposit_window_share_bin", "processing_utilization_bin",
    "busy_fraction_bin", "effective_agent_count_bin", "idle_run_max_bin",
    "idle_run_p90_bin", "population_idle_share_bin", "path_length_total_bin",
    "speed_while_moving_bin", "zone_entropy_bin", "on_route_share_bin",
    "outpost_trips_bin", "trip_duration_mean_bin", "gathers_per_trip_bin",
    "wasted_returns_bin", "wasted_return_share_bin", "far_node_share_bin",
    "spatial_division_score_bin", "zone_switch_rate_bin", "role_stability_bin",
    "action_mix_drift_js_bin", "same_zone_share_bin", "both_at_outpost_share_bin",
    "integrity_floor_bin", "ticks_below_50_bin", "integrity_dips_bin",
    "idle_at_outpost_share_bin", "idle_while_integrity_falling_share_bin",
    "staleness_mean_bin", "staleness_p95_bin", "realized_gap_mean_bin",
    "realized_gap_cv_bin", "agent_balance_bin", "dispatch_alternation_rate_bin",
    "energy_min_bin", "exhausted_ticks_bin", "env_reassign_lag_mean_bin",
    "env_deposit_lag_mean_bin",
)

CELL_KEY_FIELDS = (
    "era", "stratum", "controller", "model", "level", "cadence_arm",
    "latency_replay_rate", "reasoning_effort",
)


# --------------------------------------------------------------------------- #
# Readers
# --------------------------------------------------------------------------- #
def _cache_key(path: Path) -> str:
    size = path.stat().st_size if path.is_file() else -1
    return hashlib.sha256(f"{path}|{size}".encode()).hexdigest()[:32]


def _bin_arrays_from_records(records: list[dict]) -> dict:
    n = len(records)
    agent_ids: list[int] = []
    for rec in records:
        for agent in rec.get("per_agent") or []:
            aid = agent.get("agent_id")
            if isinstance(aid, int) and aid not in agent_ids:
                agent_ids.append(aid)
    agent_ids.sort()
    index = {aid: i for i, aid in enumerate(agent_ids)}
    m = len(agent_ids)
    out = {
        "tick": np.zeros(n, dtype=np.int64),
        "sim_time": np.zeros(n, dtype=np.float64),
        "base_health": np.full(n, np.nan, dtype=np.float64),
        "throughput": np.full(n, np.nan, dtype=np.float64),
        "goods": np.zeros(n, dtype=np.int64),
        "thaw_progress": np.full(n, np.nan, dtype=np.float64),
        "accessible_nodes": np.full(n, -1, dtype=np.int64),
        "traversable_routes": np.full(n, -1, dtype=np.int64),
        "disasters_active": np.zeros(n, dtype=bool),
        "decision_latency_us": np.zeros(n, dtype=np.int64),
        "agent_ids": np.array(agent_ids, dtype=np.int64),
        "action": np.full((m, n), OTHER_CODE, dtype=np.int8),
        "staleness": np.zeros((m, n), dtype=np.int64),
        "x": np.full((m, n), np.nan, dtype=np.float64),
        "y": np.full((m, n), np.nan, dtype=np.float64),
        "energy": np.full((m, n), np.nan, dtype=np.float64),
        "messages_sent": np.zeros((m, n), dtype=np.int64),
        "messages_received": np.zeros((m, n), dtype=np.int64),
    }

    def num(value, default=np.nan):
        return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else default

    for i, rec in enumerate(records):
        out["tick"][i] = int(rec.get("tick") or 0)
        out["sim_time"][i] = num(rec.get("sim_time"), 0.0)
        out["base_health"][i] = num(rec.get("base_health"))
        out["throughput"][i] = num(rec.get("throughput_rate"))
        out["goods"][i] = int(rec.get("goods_delivered_this_tick") or 0)
        out["thaw_progress"][i] = num(rec.get("thaw_progress"))
        out["accessible_nodes"][i] = int(rec.get("accessible_resource_nodes") or 0)
        out["traversable_routes"][i] = int(rec.get("traversable_routes") or 0)
        out["disasters_active"][i] = bool(rec.get("active_disasters"))
        out["decision_latency_us"][i] = int(rec.get("decision_latency_us") or 0)
        for agent in rec.get("per_agent") or []:
            ai = index.get(agent.get("agent_id"))
            if ai is None:
                continue
            out["action"][ai, i] = ACTION_CODES.get(agent.get("action_type"), OTHER_CODE)
            out["staleness"][ai, i] = int(agent.get("action_staleness") or 0)
            out["x"][ai, i] = num(agent.get("position_x"))
            out["y"][ai, i] = num(agent.get("position_y"))
            out["energy"][ai, i] = num(agent.get("energy"))
            out["messages_sent"][ai, i] = int(agent.get("messages_sent") or 0)
            out["messages_received"][ai, i] = int(agent.get("messages_received") or 0)
    return out


def read_bin(path, cache_dir=None) -> dict | None:
    """Decoded metrics log as numpy arrays (tick-major; per-agent arrays are
    (n_agents, n_ticks)). Cached as .npz under cache_dir keyed by the path
    string and file size. None when the file is missing or has no records."""
    path = Path(path)
    if not path.is_file():
        return None
    cache_path = None
    if cache_dir is not None:
        cache_path = Path(cache_dir) / f"bin_{_cache_key(path)}.npz"
        if cache_path.is_file():
            try:
                with np.load(cache_path) as data:
                    return {k: data[k] for k in data.files}
            except Exception:
                pass
    try:
        records = [r for r in read_records(str(path)) if isinstance(r.get("tick"), int)]
    except Exception:
        return None
    if not records:
        return None
    arrays = _bin_arrays_from_records(records)
    if cache_path is not None:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache_path.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, **arrays)
        tmp.replace(cache_path)
    return arrays


def read_trace(path) -> tuple[dict | None, list[dict]]:
    """(episode_header or None, step rows). Empty when unreadable."""
    rows = _trace_rows(path)
    if not rows:
        return None, []
    header = None
    steps = []
    for row in rows:
        kind = row.get("record_type", "step")
        if kind == "episode_header":
            header = header or row
        elif kind == "step":
            steps.append(row)
    return header, steps


def read_scripted_log(path) -> dict | None:
    """RESULT_JSON, OBS samples, printed step lines and the realized-gap line
    of a runner log (scripted or LLM; only scripted logs print step lines)."""
    path = Path(path)
    if not path.is_file():
        return None
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    result = None
    matches = RESULT_RE.findall(text)
    if matches:
        try:
            result = json.loads(matches[-1])
        except ValueError:
            result = None
    obs_samples = []
    step_lines = []
    realized_gap = None
    for line in text.splitlines():
        m = STEP_RE.match(line)
        if m:
            step_lines.append({
                "step": int(m.group("step")), "tick": int(m.group("tick")),
                "agent": int(m.group("agent")), "action": m.group("action"),
                "lane": m.group("lane"),
                "pct": int(m.group("pct")) if m.group("pct") is not None else None,
                "energy": float(m.group("energy")) if m.group("energy") else None,
            })
            continue
        m = OBS_RE.match(line)
        if m:
            zone = m.group("zone")
            obs_samples.append({
                "tick": int(m.group("tick")), "agent": int(m.group("agent")),
                "zone": int(zone) if zone.lstrip("-").isdigit() else None,
                "x": float(m.group("x")), "y": float(m.group("y")),
                "energy": float(m.group("energy")),
                "thermal": float(m.group("t")), "power": float(m.group("p")),
                "biofilter": float(m.group("b")),
            })
            continue
        m = GAP_RE.match(line)
        if m:
            realized_gap = (float(m.group("mean")), float(m.group("cv")))
    return {
        "result_json": result, "obs_samples": obs_samples,
        "step_lines": step_lines, "realized_gap": realized_gap,
        "n_result_json": len(matches),
    }


# --------------------------------------------------------------------------- #
# Small numeric helpers
# --------------------------------------------------------------------------- #
def _mean(values) -> float | None:
    vals = [float(v) for v in values if v is not None and not (isinstance(v, float) and math.isnan(v))]
    return sum(vals) / len(vals) if vals else None


def _cv(values) -> float | None:
    vals = [float(v) for v in values if v is not None]
    if len(vals) < 2:
        return None
    mu = statistics.mean(vals)
    if mu == 0:
        return None
    return statistics.pstdev(vals) / mu


def _pct(values, q) -> float | None:
    vals = [float(v) for v in values if v is not None]
    if not vals:
        return None
    return float(np.percentile(np.array(vals), q))


def _share(numer, denom) -> float | None:
    return (numer / denom) if denom else None


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """(start, length) of each run of True in a boolean vector."""
    mask = np.asarray(mask, dtype=bool)
    if mask.size == 0:
        return []
    padded = np.concatenate(([False], mask, [False])).astype(np.int8)
    d = np.diff(padded)
    starts = np.flatnonzero(d == 1)
    ends = np.flatnonzero(d == -1)
    return [(int(s), int(e - s)) for s, e in zip(starts, ends)]


def _onsets(row: np.ndarray, codes) -> np.ndarray:
    """Indices where the action enters one of `codes` from a different code."""
    row = np.asarray(row)
    if row.size == 0:
        return np.array([], dtype=np.int64)
    inside = np.isin(row, list(codes))
    prev = np.concatenate(([False], inside[:-1]))
    changed = np.concatenate(([True], row[1:] != row[:-1]))
    return np.flatnonzero(inside & (~prev | changed))


def _entropy_bits(shares) -> float | None:
    vals = [s for s in shares if s and s > 0]
    if not vals:
        return None
    return float(-sum(s * math.log2(s) for s in vals))


def _js_divergence(p: dict, q: dict) -> float | None:
    keys = set(p) | set(q)
    if not keys:
        return None
    ps = sum(p.values())
    qs = sum(q.values())
    if not ps or not qs:
        return None

    def kl(a, b):
        return sum(a[k] * math.log2(a[k] / b[k]) for k in keys if a.get(k, 0) > 0)

    pn = {k: p.get(k, 0) / ps for k in keys}
    qn = {k: q.get(k, 0) / qs for k in keys}
    mix = {k: 0.5 * (pn[k] + qn[k]) for k in keys}
    return 0.5 * kl(pn, mix) + 0.5 * kl(qn, mix)


def _tick_index(b: dict) -> dict[int, int]:
    return {int(t): i for i, t in enumerate(b["tick"])}


# --------------------------------------------------------------------------- #
# Bin feature groups
# --------------------------------------------------------------------------- #
def throughput_features_bin(b: dict) -> dict:
    ticks = b["tick"]
    goods = b["goods"]
    n = ticks.size
    action = b["action"]
    dep_ticks = np.repeat(ticks, np.clip(goods, 0, None))
    total = int(goods.sum())
    out = {"deposits_total": total, "n_ticks": int(n),
           "last_tick": int(ticks[-1]) if n else None}
    span = (int(ticks[-1]) - int(ticks[0]) + 1) if n else 0
    if dep_ticks.size:
        out["time_to_first_deposit"] = int(dep_ticks[0])
        gaps = np.diff(dep_ticks)
        out["deposit_interarrival_mean"] = float(gaps.mean()) if gaps.size else None
        out["deposit_interarrival_cv"] = (
            float(gaps.std() / gaps.mean()) if gaps.size and gaps.mean() > 0 else None
        )
        droughts = [int(dep_ticks[0] - ticks[0]), int(ticks[-1] - dep_ticks[-1])]
        if gaps.size:
            droughts.append(int(gaps.max()))
        out["longest_drought_ticks"] = max(droughts)
    else:
        out["time_to_first_deposit"] = None
        out["deposit_interarrival_mean"] = None
        out["deposit_interarrival_cv"] = None
        out["longest_drought_ticks"] = span
    n_windows = span // WINDOW_TICKS
    if n_windows >= 1:
        edges = ticks[0] + WINDOW_TICKS * np.arange(n_windows + 1)
        counts = np.histogram(dep_ticks, bins=edges)[0] if dep_ticks.size else np.zeros(n_windows)
    else:
        counts = np.array([total], dtype=float)
    out["window600_throughput_p50"] = float(np.percentile(counts, 50))
    out["window600_throughput_p90"] = float(np.percentile(counts, 90))
    out["zero_deposit_window_share"] = float((counts == 0).mean())
    out["window600_n"] = int(counts.size)
    # OLS slope of deposits per 600-tick window against the window index
    out["deposit_rate_slope"] = (
        float(np.polyfit(np.arange(counts.size), counts.astype(float), 1)[0]) if counts.size >= 2 else None
    )
    gather_onsets = [ticks[i] for ai in range(action.shape[0]) for i in _onsets(action[ai], (ACTION_CODES["gather"],))] if action.size else []
    out["coast_tail_ticks"] = (int(ticks[-1]) - int(max(gather_onsets))) if gather_onsets else None
    if action.size:
        out["processing_utilization"] = float((action == ACTION_CODES["process"]).any(axis=0).mean())
        out["gather_utilization"] = float((action == ACTION_CODES["gather"]).any(axis=0).mean())
    else:
        out["processing_utilization"] = None
        out["gather_utilization"] = None
    return out


def time_use_features_bin(b: dict) -> tuple[dict, dict]:
    action = b["action"]
    m, n = action.shape
    out: dict = {}
    per_agent: dict = {}
    busy_sum = 0.0
    idle_runs: list[int] = []
    for ai, aid in enumerate(b["agent_ids"]):
        row = action[ai]
        shares = {}
        for name in SHARE_ACTIONS:
            shares[name] = float((row == ACTION_CODES[name]).mean()) if n else None
        shares["other"] = float(
            (~np.isin(row, [ACTION_CODES[a] for a in SHARE_ACTIONS])).mean()
        ) if n else None
        busy = (1.0 - shares["noop"]) if n else 0.0
        busy_sum += busy
        runs = [length for _s, length in _runs(row == ACTION_CODES["noop"])]
        idle_runs.extend(runs)
        per_agent[int(aid)] = {
            "action_share": shares, "busy_fraction": busy,
            "idle_run_max": max(runs) if runs else 0,
        }
        for name, value in shares.items():
            out[f"agent{aid}_share_{name}"] = value
    out["busy_fraction"] = busy_sum / m if m else None
    out["effective_agent_count"] = busy_sum if m else None
    out["idle_run_max"] = max(idle_runs) if idle_runs else 0
    out["idle_run_p90"] = _pct(idle_runs, 90) if idle_runs else 0.0
    out["population_idle_share"] = (
        float((action == ACTION_CODES["noop"]).all(axis=0).mean()) if n and m else None
    )
    out["n_agents"] = int(m)
    return out, per_agent


def _dominant_zone(zones: np.ndarray) -> int | None:
    vals = zones[zones != ON_ROUTE]
    if vals.size == 0:
        return None
    ids, counts = np.unique(vals, return_counts=True)
    return int(ids[counts.argmax()])


def _pairwise_overlap(shares_by_agent: dict) -> float | None:
    agents = [a for a, s in shares_by_agent.items() if s]
    if len(agents) < 2:
        return None
    overlaps = []
    for i, a in enumerate(agents):
        for bb in agents[i + 1:]:
            keys = set(shares_by_agent[a]) | set(shares_by_agent[bb])
            overlaps.append(sum(min(shares_by_agent[a].get(k, 0.0), shares_by_agent[bb].get(k, 0.0)) for k in keys))
    return sum(overlaps) / len(overlaps)


def movement_features_bin(b: dict, geom: Geometry) -> tuple[dict, dict]:
    action = b["action"]
    ticks = b["tick"]
    goods = b["goods"]
    m, n = action.shape
    out: dict = {}
    per_agent: dict = {}
    far = geom.far_zones()
    outpost = geom.outpost_zone
    tracks = []
    zone_gather_shares: dict[int, dict] = {}
    all_trips = []
    all_gathers_per_trip = []
    wasted = stays_total = 0
    path_total = 0.0
    n_far = n_gather_onsets = 0
    on_route_shares = []
    zone_counts_all: Counter = Counter()
    for ai, aid in enumerate(b["agent_ids"]):
        xs = b["x"][ai]
        ys = b["y"][ai]
        z = zone_track(geom, np.nan_to_num(xs), np.nan_to_num(ys))
        tracks.append(z)
        steps = np.hypot(np.diff(xs), np.diff(ys))
        steps = steps[np.isfinite(steps)]
        path_length = float(steps.sum()) if steps.size else 0.0
        moving = steps > 1e-9
        speed = float(steps[moving].mean()) if moving.any() else None
        path_total += path_length
        in_zone = z != ON_ROUTE
        zone_ids, counts = np.unique(z[in_zone], return_counts=True)
        zone_share = {int(zid): float(c / n) for zid, c in zip(zone_ids, counts)} if n else {}
        for zid, c in zip(zone_ids, counts):
            zone_counts_all[int(zid)] += int(c)
        on_route_share = float((~in_zone).mean()) if n else None
        on_route_shares.append(on_route_share)
        at_outpost = z == outpost
        entries = np.flatnonzero(at_outpost[1:] & ~at_outpost[:-1]) + 1
        away_runs = _runs(~at_outpost)
        trips = []
        gathers_per_trip = []
        gather_onsets = _onsets(action[ai], (ACTION_CODES["gather"],))
        for start, length in away_runs:
            end = start + length
            if end >= n:
                continue  # never returned
            if start == 0:
                continue  # started away (should not happen: spawn at outpost)
            trips.append(length)
            gathers_per_trip.append(int(((gather_onsets >= start) & (gather_onsets < end)).sum()))
        stays = [(s, l) for s, l in _runs(at_outpost) if s > 0]
        wasted_agent = sum(1 for s, l in stays if goods[s:s + l].sum() == 0)
        wasted += wasted_agent
        stays_total += len(stays)
        all_trips.extend(trips)
        all_gathers_per_trip.extend(gathers_per_trip)
        gather_zones = z[gather_onsets]
        n_gather_onsets += int(gather_onsets.size)
        n_far += int(np.isin(gather_zones, list(far)).sum())
        gather_ticks_mask = action[ai] == ACTION_CODES["gather"]
        gz = z[gather_ticks_mask]
        gz = gz[gz != ON_ROUTE]
        if gz.size:
            ids, cts = np.unique(gz, return_counts=True)
            zone_gather_shares[int(aid)] = {int(i): float(c / gz.size) for i, c in zip(ids, cts)}
        else:
            zone_gather_shares[int(aid)] = {}
        compressed = z[in_zone]
        if compressed.size:
            switches = int((compressed[1:] != compressed[:-1]).sum())
        else:
            switches = 0
        span = max(1, int(ticks[-1] - ticks[0] + 1)) if n else 1
        per_agent[int(aid)] = {
            "path_length": path_length, "speed_while_moving": speed,
            "zone_share": zone_share, "on_route_share": on_route_share,
            "outpost_trips": int(entries.size), "trip_duration_mean": _mean(trips),
            "gathers_per_trip": _mean(gathers_per_trip), "wasted_returns": wasted_agent,
            "zone_switches": switches, "zone_switch_rate": 1000.0 * switches / span,
            "gather_zone_share": zone_gather_shares[int(aid)],
            "gather_onsets": int(gather_onsets.size),
        }
        out[f"agent{aid}_path_length"] = path_length
        out[f"agent{aid}_outpost_trips"] = int(entries.size)
        out[f"agent{aid}_zone_switch_rate"] = 1000.0 * switches / span
    total_zone = sum(zone_counts_all.values())
    zone_shares = {z: c / total_zone for z, c in zone_counts_all.items()} if total_zone else {}
    for zid in geom.zone_ids:
        out[f"zone{zid}_visit_share"] = zone_shares.get(zid, 0.0) if total_zone else None
    out["path_length_total"] = path_total
    out["speed_while_moving"] = _mean([per_agent[a]["speed_while_moving"] for a in per_agent])
    out["zone_entropy"] = _entropy_bits(zone_shares.values())
    out["on_route_share"] = _mean(on_route_shares)
    out["outpost_trips"] = sum(per_agent[a]["outpost_trips"] for a in per_agent)
    out["trip_duration_mean"] = _mean(all_trips)
    out["trip_duration_p90"] = _pct(all_trips, 90)
    out["gathers_per_trip"] = _mean(all_gathers_per_trip)
    out["wasted_returns"] = wasted
    out["wasted_return_share"] = _share(wasted, stays_total)
    out["far_node_share"] = _share(n_far, n_gather_onsets)
    out["gather_onsets"] = n_gather_onsets
    out["zone_switch_rate"] = _mean([per_agent[a]["zone_switch_rate"] for a in per_agent])
    overlap = _pairwise_overlap(zone_gather_shares)
    out["spatial_division_score"] = (1.0 - overlap) if overlap is not None else None
    # coordination
    if m >= 2 and n:
        stack = np.vstack(tracks)
        same = (stack == stack[0]).all(axis=0) & (stack[0] != ON_ROUTE)
        out["same_zone_share"] = float(same.mean())
        out["both_at_outpost_share"] = float((stack == outpost).all(axis=0).mean())
    else:
        out["same_zone_share"] = None
        out["both_at_outpost_share"] = None
    # idleness at the outpost and while integrity falls
    if m and n:
        stack = np.vstack(tracks)
        noop = action == ACTION_CODES["noop"]
        out["idle_at_outpost_share"] = float((noop & (stack == outpost)).mean())
        health = b["base_health"]
        falling = np.concatenate(([False], health[1:] < health[:-1]))
        all_idle = noop.all(axis=0)
        out["integrity_falling_share"] = float(falling.mean())
        out["idle_while_integrity_falling_share"] = (
            float(all_idle[falling].mean()) if falling.any() else None
        )
    else:
        out["idle_at_outpost_share"] = None
        out["integrity_falling_share"] = None
        out["idle_while_integrity_falling_share"] = None
    out["role_stability"] = role_stability_bin(b, tracks)
    return out, per_agent


def role_stability_bin(b: dict, tracks: list[np.ndarray]) -> float | None:
    """Share of consecutive 500-tick window pairs in which no agent changed
    its dominant gather zone (pairs where an agent has no gathers in either
    window are skipped for that agent)."""
    action = b["action"]
    m, n = action.shape
    if not m or n < 2 * ROLE_WINDOW_TICKS:
        return None
    n_windows = n // ROLE_WINDOW_TICKS
    dominant = []
    for w in range(n_windows):
        lo, hi = w * ROLE_WINDOW_TICKS, (w + 1) * ROLE_WINDOW_TICKS
        per = []
        for ai in range(m):
            mask = action[ai, lo:hi] == ACTION_CODES["gather"]
            per.append(_dominant_zone(tracks[ai][lo:hi][mask]))
        dominant.append(per)
    stable = compared = 0
    for prev, cur in zip(dominant, dominant[1:]):
        pairs = [(p, c) for p, c in zip(prev, cur) if p is not None and c is not None]
        if not pairs:
            continue
        compared += 1
        if all(p == c for p, c in pairs):
            stable += 1
    return _share(stable, compared)


def safety_features_bin(b: dict) -> tuple[dict, dict]:
    health = b["base_health"]
    out: dict = {}
    per_agent: dict = {}
    finite = health[np.isfinite(health)]
    out["integrity_floor"] = float(finite.min()) if finite.size else None
    out["integrity_final"] = float(finite[-1]) if finite.size else None
    out["ticks_below_50"] = int((finite < 50.0).sum()) if finite.size else None
    falling = health[1:] < health[:-1]
    out["integrity_dips"] = len(_runs(falling))
    energy = b["energy"]
    mins = []
    exhausted = 0
    for ai, aid in enumerate(b["agent_ids"]):
        row = energy[ai][np.isfinite(energy[ai])]
        emin = float(row.min()) if row.size else None
        mins.append(emin)
        ex = int((row <= EXHAUSTED_ENERGY).sum()) if row.size else 0
        exhausted += ex
        per_agent[int(aid)] = {"energy_min": emin, "exhausted_ticks": ex}
        out[f"agent{aid}_energy_min"] = emin
    out["energy_min"] = min([v for v in mins if v is not None], default=None)
    out["exhausted_ticks"] = exhausted
    stale = b["staleness"]
    if stale.size:
        out["staleness_mean"] = float(stale.mean())
        out["staleness_p95"] = float(np.percentile(stale, 95))
    else:
        out["staleness_mean"] = None
        out["staleness_p95"] = None
    out["messages_total"] = int(b["messages_sent"].sum()) if b["messages_sent"].size else 0
    return out, per_agent


def _population_action_mix(action: np.ndarray, lo: int, hi: int) -> dict:
    seg = action[:, lo:hi]
    if seg.size == 0:
        return {}
    ids, counts = np.unique(seg, return_counts=True)
    return {int(i): int(c) for i, c in zip(ids, counts)}


def env_events_bin(b: dict) -> list[tuple[int, str]]:
    """(tick, kind) for flood onsets (traversable_routes drops) and unlocks
    (accessible_resource_nodes rises) after the first record."""
    events = []
    routes = b["traversable_routes"]
    nodes = b["accessible_nodes"]
    ticks = b["tick"]
    for i in range(1, ticks.size):
        if routes[i] < routes[i - 1]:
            events.append((int(ticks[i]), "flood"))
        if routes[i] > routes[i - 1]:
            events.append((int(ticks[i]), "route_restored"))
        if nodes[i] > nodes[i - 1]:
            events.append((int(ticks[i]), "unlock"))
    return events


def reactivity_features_bin(b: dict, geom: Geometry | None) -> tuple[dict, dict]:
    action = b["action"]
    ticks = b["tick"]
    goods = b["goods"]
    m, n = action.shape
    out: dict = {}
    nested: dict = {}
    third = n // 3
    if third >= 1:
        out["action_mix_drift_js"] = _js_divergence(
            _population_action_mix(action, 0, third),
            _population_action_mix(action, n - third, n),
        )
    else:
        out["action_mix_drift_js"] = None
    events = env_events_bin(b)
    out["n_flood_events"] = sum(1 for _t, k in events if k == "flood")
    out["n_unlock_events"] = sum(1 for _t, k in events if k == "unlock")
    out["disaster_active_share"] = float(b["disasters_active"].mean()) if n else None
    tp = b["thaw_progress"]
    finite_tp = tp[np.isfinite(tp)]
    out["thaw_progress_final"] = float(finite_tp[-1]) if finite_tp.size else None
    cross = np.flatnonzero(np.isfinite(tp) & (tp >= 0.5))
    out["thaw_half_tick"] = int(ticks[cross[0]]) if cross.size else None
    reassign = []
    dep_lags = []
    details = []
    if geom is not None and m:
        tracks = [zone_track(geom, np.nan_to_num(b["x"][ai]), np.nan_to_num(b["y"][ai])) for ai in range(m)]
        gather_events = []  # (index, zone)
        for ai in range(m):
            for idx in _onsets(action[ai], (ACTION_CODES["gather"],)):
                gather_events.append((int(idx), int(tracks[ai][idx])))
        gather_events.sort()
        dep_idx = np.flatnonzero(goods > 0)
        for tick, kind in events:
            if kind not in ("flood", "unlock"):
                continue
            i0 = int(np.searchsorted(ticks, tick))
            before = {z for idx, z in gather_events if i0 - EVENT_LOOKBACK_TICKS <= idx < i0 and z != ON_ROUTE}
            new_zone = [idx for idx, z in gather_events if idx >= i0 and z != ON_ROUTE and z not in before]
            lag = (int(ticks[new_zone[0]]) - tick) if new_zone else None
            after_dep = dep_idx[dep_idx >= i0]
            dlag = (int(ticks[after_dep[0]]) - tick) if after_dep.size else None
            if lag is not None:
                reassign.append(lag)
            if dlag is not None:
                dep_lags.append(dlag)
            details.append({"tick": tick, "kind": kind, "reassign_lag": lag,
                            "deposit_lag": dlag, "zones_before": sorted(before)})
    out["env_reassign_lag_mean"] = _mean(reassign)
    out["env_deposit_lag_mean"] = _mean(dep_lags)
    out["n_env_events"] = len(details)
    nested["env_events"] = details
    return out, nested


def cadence_features_bin(b: dict) -> tuple[dict, dict]:
    """Dispatch cadence read from action onsets (the scripted controllers
    have no trace): per-agent and population gaps, balance, alternation."""
    action = b["action"]
    ticks = b["tick"]
    m, n = action.shape
    out: dict = {}
    per_agent: dict = {}
    merged = []
    counts = {}
    for ai, aid in enumerate(b["agent_ids"]):
        onsets = _onsets(action[ai], BUSY_ONSET_CODES)
        t = ticks[onsets]
        gaps = np.diff(t)
        per_agent[int(aid)] = {
            "onsets": int(onsets.size),
            "gap_mean": float(gaps.mean()) if gaps.size else None,
            "gap_median": float(np.median(gaps)) if gaps.size else None,
            "gap_cv": float(gaps.std() / gaps.mean()) if gaps.size and gaps.mean() > 0 else None,
        }
        counts[int(aid)] = int(onsets.size)
        merged.extend((int(x), int(aid)) for x in t)
        out[f"agent{aid}_gap_mean"] = per_agent[int(aid)]["gap_mean"]
        out[f"agent{aid}_gap_cv"] = per_agent[int(aid)]["gap_cv"]
    merged.sort()
    mt = np.array([t for t, _a in merged], dtype=float)
    gaps = np.diff(mt)
    out["onsets_total"] = len(merged)
    out["realized_gap_mean"] = float(gaps.mean()) if gaps.size else None
    out["realized_gap_median"] = float(np.median(gaps)) if gaps.size else None
    out["realized_gap_cv"] = float(gaps.std() / gaps.mean()) if gaps.size and gaps.mean() > 0 else None
    out["per_agent_gap_mean"] = _mean([per_agent[a]["gap_mean"] for a in per_agent])
    out["per_agent_gap_median"] = _mean([per_agent[a]["gap_median"] for a in per_agent])
    out["per_agent_gap_cv"] = _mean([per_agent[a]["gap_cv"] for a in per_agent])
    total = sum(counts.values())
    if total and len(counts) >= 2:
        out["agent_balance"] = min(counts.values()) / total
    elif total:
        out["agent_balance"] = 0.0
    else:
        out["agent_balance"] = None
    agents_seq = [a for _t, a in merged]
    out["dispatch_alternation_rate"] = (
        _share(sum(1 for x, y in zip(agents_seq, agents_seq[1:]) if x != y), len(agents_seq) - 1)
        if len(agents_seq) > 1 else None
    )
    return out, per_agent


def lane_demand_bin(b: dict, geom: Geometry | None, until_tick=None) -> dict:
    """Buffer units each lane drains over the recorded ticks (optionally
    only ticks <= until_tick): drain_rate x sum_t (1 + 0.5 x thaw_progress_t),
    which is exactly the sim's per-tick drain (thaw-sim systems/simulation.rs,
    drain_multiplier; tick_compression does not enter the drain)."""
    out = {}
    if geom is None or b is None or not b["tick"].size:
        return out
    mask = np.ones(b["tick"].size, dtype=bool) if until_tick is None else (b["tick"] <= int(until_tick))
    thaw = np.nan_to_num(b["thaw_progress"][mask])
    mult = float((1.0 + 0.5 * thaw).sum())
    for lane in LANES:
        rate = geom.lanes.get(lane, {}).get("drain_rate")
        out[lane] = float(rate) * mult if rate else None
    return out


def supply_demand_features_bin(b: dict, geom: Geometry | None) -> dict:
    """Count-based lane coverage from the bin alone: deposits (count, lane
    and units unknown) per unit of total lane demand. Approximate: a deposit
    carries 1 to inventory-slot-capacity units."""
    out = {}
    n = b["tick"].size
    if not n:
        return out
    last = int(b["tick"][-1])
    half = int(b["tick"][0]) + (last - int(b["tick"][0])) // 2
    demand = lane_demand_bin(b, geom)
    demand_h1 = lane_demand_bin(b, geom, half)
    for lane in LANES:
        out[f"demand_units_{lane}"] = demand.get(lane)
        out[f"demand_units_{lane}_h1"] = demand_h1.get(lane)
    total = sum(v for v in demand.values() if v) if demand else 0.0
    total_h1 = sum(v for v in demand_h1.values() if v) if demand_h1 else 0.0
    goods = b["goods"]
    out["deposit_count_per_demand_unit_approx"] = (float(goods.sum()) / total) if total else None
    out["deposit_count_per_demand_unit_h1_approx"] = (
        float(goods[b["tick"] <= half].sum()) / total_h1) if total_h1 else None
    return out


def bin_features(b: dict, geom: Geometry | None) -> tuple[dict, dict]:
    flat: dict = {}
    nested: dict = {"per_agent": {}}
    flat.update(throughput_features_bin(b))
    tu, per_agent = time_use_features_bin(b)
    flat.update(tu)
    for aid, d in per_agent.items():
        nested["per_agent"].setdefault(aid, {}).update(d)
    if geom is not None:
        mv, per_agent = movement_features_bin(b, geom)
        flat.update(mv)
        for aid, d in per_agent.items():
            nested["per_agent"].setdefault(aid, {}).update(d)
    sf, per_agent = safety_features_bin(b)
    flat.update(sf)
    for aid, d in per_agent.items():
        nested["per_agent"].setdefault(aid, {}).update(d)
    rf, extra = reactivity_features_bin(b, geom)
    flat.update(rf)
    nested.update(extra)
    cf, per_agent = cadence_features_bin(b)
    flat.update(cf)
    for aid, d in per_agent.items():
        nested["per_agent"].setdefault(aid, {}).update(d)
    flat.update(supply_demand_features_bin(b, geom))
    return {f"{k}_bin": v for k, v in flat.items()}, nested


# --------------------------------------------------------------------------- #
# Trace feature groups
# --------------------------------------------------------------------------- #
def _is_dispatch_row(step: dict, dispatch_actions=DISPATCH_ACTIONS) -> bool:
    aid = step.get("agent_id")
    return (
        isinstance(aid, int) and aid >= 0
        and step.get("action_name") in dispatch_actions
        and step.get("dispatched", True) is not False
        and step.get("record_type", "step") == "step"
    )


def _args(step: dict) -> dict:
    raw = step.get("tool_args_json")
    if not isinstance(raw, str):
        return {}
    try:
        val = json.loads(raw)
    except ValueError:
        return {}
    return val if isinstance(val, dict) else {}


def _tick(step: dict, key: str):
    v = step.get(key)
    return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def dispatch_features_trace(steps: list[dict], geom: Geometry | None, *, header=None) -> tuple[dict, dict]:
    """Realized dispatch cadence (deltas of tick_before over dispatch rows,
    the runner's definition), per-agent gaps, balance, alternation, and
    latency-advance statistics."""
    out: dict = {}
    per_agent: dict = {}
    actions = dispatch_actions_for_trace(steps, header)
    disp = [s for s in steps if _is_dispatch_row(s, actions)]
    tb = [_tick(s, "tick_before") for s in disp]
    tb = [t for t in tb if t is not None]
    gaps = np.diff(np.array(tb, dtype=float)) if len(tb) > 1 else np.array([])
    out["dispatch_rows"] = len(disp)
    out["realized_gap_mean"] = float(gaps.mean()) if gaps.size else None
    # median per-decision gap: the program's realized dispatch gap
    # (docs/experiments/experimental_program.md, 4c)
    out["realized_gap_median"] = float(np.median(gaps)) if gaps.size else None
    out["realized_gap_cv"] = float(gaps.std() / gaps.mean()) if gaps.size and gaps.mean() > 0 else None
    by_agent: dict[int, list[int]] = {}
    for s in disp:
        t = _tick(s, "tick_before")
        if t is not None:
            by_agent.setdefault(int(s["agent_id"]), []).append(t)
    for aid, ts in sorted(by_agent.items()):
        g = np.diff(np.array(ts, dtype=float))
        per_agent[aid] = {
            "dispatches": len(ts),
            "gap_mean": float(g.mean()) if g.size else None,
            "gap_median": float(np.median(g)) if g.size else None,
            "gap_cv": float(g.std() / g.mean()) if g.size and g.mean() > 0 else None,
        }
        out[f"agent{aid}_dispatches"] = len(ts)
        out[f"agent{aid}_gap_mean"] = per_agent[aid]["gap_mean"]
        out[f"agent{aid}_gap_median"] = per_agent[aid]["gap_median"]
    out["per_agent_gap_mean"] = _mean([per_agent[a]["gap_mean"] for a in per_agent])
    out["per_agent_gap_median"] = _mean([per_agent[a]["gap_median"] for a in per_agent])
    out["per_agent_gap_cv"] = _mean([per_agent[a]["gap_cv"] for a in per_agent])
    seq = [int(s["agent_id"]) for s in disp]
    out["dispatch_alternation_rate"] = (
        _share(sum(1 for x, y in zip(seq, seq[1:]) if x != y), len(seq) - 1) if len(seq) > 1 else None
    )
    adv = [s.get("latency_advanced_ticks") for s in steps if _is_decision_turn(s)]
    adv = [float(a) for a in adv if isinstance(a, (int, float)) and not isinstance(a, bool)]
    out["latency_advanced_p50"] = _pct(adv, 50)
    out["latency_advanced_p95"] = _pct(adv, 95)
    gd = (geom.params.get("gather_duration") if geom else None)
    out["share_advance_gt_gather_duration"] = (
        _share(sum(1 for a in adv if a > float(gd)), len(adv)) if gd and adv else None
    )
    return out, per_agent


def _turn_ticks(step: dict) -> int:
    """Sim ticks a turn advanced: the latency advance applied before the
    action (replay/injected arms) plus the action bracket."""
    tb, ta = _tick(step, "tick_before"), _tick(step, "tick_after")
    adv = step.get("latency_advanced_ticks")
    adv = int(adv) if isinstance(adv, (int, float)) and not isinstance(adv, bool) else 0
    bracket = max(0, ta - tb) if tb is not None and ta is not None else 0
    return adv + bracket


def decision_quality_trace(steps: list[dict], geom: Geometry | None, paused: bool = True) -> dict:
    """paused: whether the arm pauses the clock between turns. Only there
    does an observe turn choose whether to advance the clock, so
    zero_advance_observe_share is None on replay/injected arms (it is 1.0
    by construction: the latency advance sits in latency_advanced_ticks and
    the bracket is empty); observe_ticks_share covers those arms."""
    out: dict = {}
    decisions = [s for s in steps if _is_decision_turn(s)]
    out["failed_precondition_count"] = sum(1 for s in decisions if s.get("action_result") == "failed_precondition")
    out["invalid_count"] = sum(1 for s in decisions if s.get("action_valid") is False)
    out["extra_tool_call_count"] = sum(
        1 for s in steps if s.get("action_result") == "extra_tool_call"
        or (s.get("agent_id") == -1 and "extra_tool" in str(s.get("action_name")))
    )
    out["truncated_count"] = sum(
        1 for s in steps if s.get("action_name") in ("truncated_output_retry", "truncated_output_failure")
    )
    out["get_rules_count"] = sum(1 for s in decisions if s.get("action_name") == "get_rules")
    observes = [s for s in decisions if s.get("action_name") in OBSERVE_ACTIONS]
    zero = sum(1 for s in observes if _tick(s, "tick_after") == _tick(s, "tick_before"))
    out["zero_advance_observe_share"] = _share(zero, len(observes)) if paused else None
    total_ticks = sum(_turn_ticks(s) for s in decisions)
    out["observe_ticks_share"] = _share(sum(_turn_ticks(s) for s in observes), total_ticks)
    run = best = 0
    for s in decisions:
        if s.get("action_name") in OBSERVE_ACTIONS:
            run += 1
            best = max(best, run)
        else:
            run = 0
    out["max_observe_run"] = best
    out["interrupt_count"] = interrupt_count_trace(steps, geom)
    out["error_rate"] = _share(out["failed_precondition_count"] + out["invalid_count"], len(decisions))
    return out


def interrupt_count_trace(steps: list[dict], geom: Geometry | None) -> int:
    """Dispatches that cut a running action short: the observation reports
    interrupted_prior, or the same agent's previous accepted gather/process
    was dispatched fewer ticks ago than its duration."""
    durations = {}
    if geom is not None:
        if geom.params.get("gather_duration"):
            durations["gather"] = float(geom.params["gather_duration"])
        if geom.params.get("process_duration"):
            durations["process"] = float(geom.params["process_duration"])
    count = 0
    last: dict[int, tuple[str, int]] = {}
    for s in steps:
        obs = _observation_json(s)
        if obs:
            lao = (obs.get("agent") or {}).get("last_action_outcome") or {}
            if lao.get("interrupted_prior"):
                count += 1
                aid = s.get("agent_id")
                if isinstance(aid, int):
                    last.pop(aid, None)
                continue
        if not _is_dispatch_row(s):
            continue
        aid = int(s["agent_id"])
        tb = _tick(s, "tick_before")
        prev = last.get(aid)
        if prev is not None and tb is not None:
            name, started = prev
            dur = durations.get(name)
            if dur is not None and tb - started < dur:
                count += 1
        if s.get("action_result") in ("started", "pending") and s.get("action_name") in durations:
            ta = _tick(s, "tick_after")
            if ta is not None:
                last[aid] = (s["action_name"], ta)
        else:
            last.pop(aid, None)
    return count


def carrying_features_trace(steps: list[dict], geom: Geometry | None) -> dict:
    """Inventory use read from the JSON observations: items carried when an
    agent arrives at the outpost, max slots in use, process batch sizes, and
    per-deposit item counts from the deposit detail string."""
    outpost = geom.outpost_zone if geom else 0
    prev_zone: dict[int, int | None] = {}
    on_return = []
    slots_max = 0
    batches = []
    deposit_items = []
    for s in steps:
        obs = _observation_json(s)
        if not obs:
            continue
        agent = obs.get("agent") or {}
        aid = agent.get("id")
        if not isinstance(aid, int):
            continue
        loc = agent.get("location") or {}
        zone = agent.get("zone") if loc.get("kind") != "on_route" else None
        inv = [i for i in (agent.get("inventory") or []) if isinstance(i, dict)]
        used = [i for i in inv if i.get("item")]
        slots_max = max(slots_max, len(used))
        if zone == outpost and prev_zone.get(aid, outpost) != outpost:
            on_return.append(sum(float(i.get("quantity") or 0) for i in used))
        prev_zone[aid] = zone
        if s.get("action_name") == "process" and s.get("action_result") in ACCEPTED_GATHER_RESULTS:
            slot = _args(s).get("input_slot")
            for i in inv:
                if i.get("slot") == slot and i.get("item"):
                    batches.append(float(i.get("quantity") or 0))
        if s.get("action_name") == "deposit" and s.get("action_result") == "success":
            detail = str(((agent.get("last_action_outcome") or {}).get("detail")) or "")
            m = DEPOSIT_DETAIL_RE.search(detail)
            if m:
                deposit_items.append(int(m.group(1)))
    return {
        "items_on_return_mean": _mean(on_return),
        "returns_observed": len(on_return),
        "slots_used_max": slots_max,
        "process_batch_size_mean": _mean(batches),
        "deposit_items_mean": _mean(deposit_items),
    }


def lane_switch_features_trace(steps: list[dict]) -> tuple[dict, dict]:
    node_map = node_resource_map(steps)
    lanes_by_agent: dict[int, list[str]] = {}
    for s in steps:
        lane = _gather_lane(s, node_map)
        if lane is None:
            continue
        aid = s.get("agent_id")
        if isinstance(aid, int) and aid >= 0:
            lanes_by_agent.setdefault(aid, []).append(lane)
    per_agent = {}
    rates = []
    for aid, seq in lanes_by_agent.items():
        switches = sum(1 for a, b in zip(seq, seq[1:]) if a != b)
        rate = _share(switches, len(seq) - 1) if len(seq) > 1 else None
        per_agent[aid] = {"gather_lanes": dict(Counter(seq)), "lane_switches": switches, "lane_switch_rate": rate}
        if rate is not None:
            rates.append(rate)
    return {"lane_switch_rate": _mean(rates),
            "lane_switches": sum(p["lane_switches"] for p in per_agent.values())}, per_agent


def _deposit_lane(step: dict) -> str | None:
    obs = _observation_json(step)
    if not obs:
        return None
    detail = str((((obs.get("agent") or {}).get("last_action_outcome") or {}).get("detail")) or "")
    m = DEPOSIT_DETAIL_RE.search(detail)
    return RESOURCE_TO_LANE.get(m.group(2)) if m else None


def _deposit_units(step: dict) -> int | None:
    """Units a successful deposit added (the sim adds item.quantity, clipped
    at buffer_max), read from the observation's deposit detail string."""
    obs = _observation_json(step)
    if not obs:
        return None
    detail = str((((obs.get("agent") or {}).get("last_action_outcome") or {}).get("detail")) or "")
    m = DEPOSIT_DETAIL_RE.search(detail)
    return int(m.group(1)) if m else None


def deposit_events(steps: list[dict], geom: Geometry | None) -> dict[int, tuple[str, float, str]]:
    """{step index: (lane, units, source)} for successful deposit rows.
    source 'detail': lane and nominal units from the observation's
    "deposited N <Good>" string; 'buffer_delta' (older traces without
    tool_result_content): the lane whose buffer rose against the previous
    step's snapshot, units = rise plus the drain over the tick gap (the
    effective, post-clip amount)."""
    out = {}
    prev = None
    for i, s in enumerate(steps):
        if s.get("action_name") == "deposit" and s.get("action_result") == "success":
            lane = _deposit_lane(s)
            units = _deposit_units(s)
            if lane is not None and units is not None:
                out[i] = (lane, float(units), "detail")
            else:
                delta = _deposit_from_delta(s, prev, geom)
                if delta is not None:
                    out[i] = (delta[0], delta[1], "buffer_delta")
        prev = s
    return out


def _deposit_from_delta(step: dict, prev: dict | None, geom: Geometry | None):
    bs = step.get("buffer_snapshot") or {}
    pbs = (prev or {}).get("buffer_snapshot") or {}
    if not bs or not pbs:
        return None
    gap = 0
    tb, ta = _tick(prev or {}, "tick_after"), _tick(step, "tick_after")
    if tb is not None and ta is not None:
        gap = max(0, ta - tb)
    best = None
    for lane in LANES:
        cur, old = bs.get(lane), pbs.get(lane)
        if not (isinstance(cur, dict) and isinstance(old, dict)):
            continue
        b1, b0 = cur.get("buffer"), old.get("buffer")
        if not (isinstance(b1, (int, float)) and isinstance(b0, (int, float))):
            continue
        drain = float(geom.lanes[lane]["drain_rate"]) if geom and geom.lanes.get(lane, {}).get("drain_rate") else 0.0
        rise = float(b1) - float(b0) + drain * gap
        if rise > 0.5 and (best is None or rise > best[1]):
            best = (lane, rise)
    return best


def supply_demand_features_trace(steps: list[dict], geom: Geometry | None, b: dict | None,
                                 survival_ticks=None) -> dict:
    """R1 supply versus demand per lane: units deposited into the lane over
    the episode (and over its first half) divided by the lane's drain over
    the same ticks (lane_demand_bin; without a bin the thaw multiplier is
    taken as 1, flagged by demand_source)."""
    out: dict = {}
    last = None
    if isinstance(survival_ticks, (int, float)) and survival_ticks:
        last = int(survival_ticks)
    elif steps:
        last = _tick(steps[-1], "tick_after")
    if last is None or geom is None:
        return out
    half = last // 2
    if b is not None and b["tick"].size:
        demand = lane_demand_bin(b, geom, last)
        demand_h1 = lane_demand_bin(b, geom, half)
        out["demand_source"] = "bin"
    else:
        demand = {lane: (float(geom.lanes[lane]["drain_rate"]) * last if geom.lanes[lane].get("drain_rate") else None) for lane in LANES}
        demand_h1 = {lane: (float(geom.lanes[lane]["drain_rate"]) * half if geom.lanes[lane].get("drain_rate") else None) for lane in LANES}
        out["demand_source"] = "geometry_no_thaw"
    supply = {lane: 0.0 for lane in LANES}
    supply_h1 = {lane: 0.0 for lane in LANES}
    events = deposit_events(steps, geom)
    sources = set()
    unattributed = 0
    for i, s in enumerate(steps):
        if s.get("action_name") != "deposit" or s.get("action_result") != "success":
            continue
        if i not in events:
            unattributed += 1
            continue
        lane, units, source = events[i]
        sources.add(source)
        supply[lane] += units
        ta = _tick(s, "tick_after")
        if ta is not None and ta <= half:
            supply_h1[lane] += units
    out["supply_units_source"] = "mixed" if len(sources) > 1 else (next(iter(sources)) if sources else None)
    ratios = []
    for lane in LANES:
        out[f"supply_units_{lane}"] = supply[lane]
        out[f"supply_demand_{lane}"] = _share(supply[lane], demand.get(lane)) if demand.get(lane) else None
        out[f"supply_demand_{lane}_h1"] = _share(supply_h1[lane], demand_h1.get(lane)) if demand_h1.get(lane) else None
        if out[f"supply_demand_{lane}"] is not None:
            ratios.append(out[f"supply_demand_{lane}"])
    out["supply_demand_min"] = min(ratios) if ratios else None
    out["lanes_never_served_count"] = sum(1 for lane in LANES if supply[lane] == 0)
    out["supply_units_total"] = sum(supply.values())
    out["deposit_units_unattributed"] = unattributed
    return out


def departure_events(steps: list[dict], geom: Geometry | None) -> list[dict]:
    """Valid move_to dispatches issued from the outpost zone: index, agent,
    tick, target zone, per-lane runway (buffer / drain, ticks) and the lane
    with the least runway."""
    outpost = geom.outpost_zone if geom else 0
    drains = {lane: float(geom.lanes[lane]["drain_rate"]) for lane in LANES
              if geom and geom.lanes.get(lane, {}).get("drain_rate")}
    out = []
    for i, s in enumerate(steps):
        if s.get("action_name") != "move_to" or not _is_dispatch_row(s) or s.get("action_valid") is False:
            continue
        obs = _observation_json(s)
        if not obs or (obs.get("agent") or {}).get("zone") != outpost:
            continue
        bs = s.get("buffer_snapshot") or {}
        runways = {}
        for lane, rate in drains.items():
            state = bs.get(lane)
            if isinstance(state, dict) and isinstance(state.get("buffer"), (int, float)):
                runways[lane] = float(state["buffer"]) / rate
        target = _args(s).get("target_zone")
        out.append({
            "index": i, "agent": int(s["agent_id"]), "tick": _tick(s, "tick_before"),
            "target_zone": int(target) if isinstance(target, int) else None,
            "runways": runways,
            "critical_lane": min(runways, key=runways.get) if runways else None,
        })
    return out


def trip_features_trace(steps: list[dict], geom: Geometry | None) -> dict:
    """R3 per-trip readouts. critical_lane_targeting_share: departures whose
    least-runway lane is among the lanes the agent deposits into before its
    next departure. trip_runway_feasibility_ratio: expected round trip
    (2 x route length to the target zone / movement_speed + 4 x
    gather_duration + 4 x process_duration) over the served lane's runway
    at departure (first deposit of the trip); mean and share above 1."""
    out: dict = {}
    deps = departure_events(steps, geom)
    events = deposit_events(steps, geom)
    matches = with_deposit = 0
    ratios = []
    speed = geom.params.get("movement_speed") if geom else None
    gather = geom.params.get("gather_duration") if geom else None
    process = geom.params.get("process_duration") if geom else None
    for k, dep in enumerate(deps):
        nxt = next((d["index"] for d in deps[k + 1:] if d["agent"] == dep["agent"]), len(steps))
        served = [events[i] for i in sorted(events) if dep["index"] < i < nxt
                  and steps[i].get("agent_id") == dep["agent"]]
        if not served:
            continue
        with_deposit += 1
        lanes = {lane for lane, _u, _src in served}
        if dep["critical_lane"] is not None and dep["critical_lane"] in lanes:
            matches += 1
        first_lane = served[0][0]
        runway = dep["runways"].get(first_lane)
        dist = path_length(geom, geom.outpost_zone, dep["target_zone"]) if geom and dep["target_zone"] is not None else None
        if runway and dist is not None and speed and gather is not None and process is not None:
            expected = 2.0 * dist / float(speed) + 4.0 * float(gather) + 4.0 * float(process)
            ratios.append(expected / runway)
    out["departures_with_deposit"] = with_deposit
    out["critical_lane_targeting_share"] = _share(matches, with_deposit)
    out["trip_runway_feasibility_ratio_mean"] = _mean(ratios)
    out["trip_runway_feasibility_ratio_gt1_share"] = _share(sum(1 for r in ratios if r > 1.0), len(ratios))
    return out


def bank_features_trace(steps: list[dict], geom: Geometry | None) -> dict:
    """R4 banking: deposits made into a lane already above BANK_HIGH x
    buffer_max while another lane sat below BANK_LOW x buffer_max
    (buffer_snapshot on the deposit row, post-deposit), and the runway at
    each departure from the outpost (min over lanes of buffer / drain at a
    move_to dispatched from zone 0)."""
    out: dict = {}
    bank = 0
    deposits = 0
    runways = [min(d["runways"].values()) for d in departure_events(steps, geom) if d["runways"]]
    events = deposit_events(steps, geom)
    for i, s in enumerate(steps):
        bs = s.get("buffer_snapshot") or {}
        if s.get("action_name") == "deposit" and s.get("action_result") == "success":
            deposits += 1
            lane = events[i][0] if i in events else None
            state = bs.get(lane) if lane else None
            if not isinstance(state, dict):
                continue
            bmax = state.get("buffer_max") or (geom.lanes[lane].get("buffer_max") if geom else None)
            buf = state.get("buffer")
            if not (isinstance(buf, (int, float)) and bmax):
                continue
            others_low = False
            for other in LANES:
                if other == lane or not isinstance(bs.get(other), dict):
                    continue
                omax = bs[other].get("buffer_max") or (geom.lanes[other].get("buffer_max") if geom else None)
                obuf = bs[other].get("buffer")
                if isinstance(obuf, (int, float)) and omax and obuf < BANK_LOW * float(omax):
                    others_low = True
            if buf > BANK_HIGH * float(bmax) and others_low:
                bank += 1
    out["bank_to_max_count"] = bank
    out["bank_to_max_share"] = _share(bank, deposits)
    out["departures"] = len(runways)
    out["runway_at_departure_mean"] = _mean(runways)
    out["runway_at_departure_min"] = min(runways) if runways else None
    return out


def node_depletion_features_trace(steps: list[dict]) -> dict:
    """R8 node reassignment: an event fires when a node that was the last
    one gathered for its resource type shows fewer than NODE_BATCH_UNITS in
    an observation; the lag is the ticks until the first accepted gather at
    a different node of the same resource type. Events on the same node
    re-arm once it shows a full batch again."""
    node_map = node_resource_map(steps)
    last_node: dict[str, int] = {}  # resource type -> node last gathered
    depleted: dict[int, int] = {}  # node -> event tick awaiting a reassignment
    armed: set = set()
    lags = []
    n_events = 0
    for s in steps:
        if s.get("action_name") == "gather" and s.get("action_valid") is not False \
                and s.get("action_result") in ACCEPTED_GATHER_RESULTS:
            nid = _args(s).get("resource_node")
            rtype = node_map.get(nid) if isinstance(nid, int) else _args(s).get("resource_type")
            tb = _tick(s, "tick_before")
            if isinstance(nid, int) and rtype:
                for dn, tick in list(depleted.items()):
                    if dn != nid and node_map.get(dn) == rtype and tb is not None:
                        lags.append(tb - tick)
                        depleted.pop(dn)
                last_node[rtype] = nid
        obs = _observation_json(s)
        if not obs:
            continue
        tick = obs.get("tick")
        for zone in obs.get("world") or []:
            for res in zone.get("resources") or []:
                nid = res.get("node_id")
                qty = res.get("quantity")
                if not isinstance(nid, int) or not isinstance(qty, (int, float)):
                    continue
                node_map.setdefault(nid, res.get("type"))
                if qty >= NODE_BATCH_UNITS:
                    armed.discard(nid)
                    continue
                if nid in armed or nid not in last_node.values() or nid in depleted:
                    continue
                if isinstance(tick, int):
                    depleted[nid] = tick
                    armed.add(nid)
                    n_events += 1
    return {
        "node_depletion_events": n_events,
        "node_depletion_reassign_lag_mean": _mean(lags),
        "node_depletion_unresolved": len(depleted),
    }


def safety_features_trace(steps: list[dict], geom: Geometry | None) -> dict:
    """Runway at deposit (lane buffer / drain, in ticks) and the lag from a
    lane going offline to the next accepted deposit of that lane."""
    drains = {}
    if geom is not None:
        for lane in LANES:
            d = geom.lanes.get(lane, {}).get("drain_rate")
            if d:
                drains[lane] = float(d)
    runways = []
    offline_since: dict[str, int] = {}
    operational: dict[str, bool] = {lane: True for lane in LANES}
    lags = []
    n_offline_events = 0
    events = deposit_events(steps, geom)
    for i, s in enumerate(steps):
        bs = s.get("buffer_snapshot") or {}
        tick = _tick(s, "tick_after")
        for lane in LANES:
            state = bs.get(lane)
            if not isinstance(state, dict):
                continue
            op = bool(state.get("operational", True))
            if operational.get(lane, True) and not op and tick is not None:
                offline_since[lane] = tick
                n_offline_events += 1
            operational[lane] = op
        if s.get("action_name") == "deposit" and s.get("action_result") == "success":
            lane = events[i][0] if i in events else None
            if lane and isinstance(bs.get(lane), dict):
                buf = bs[lane].get("buffer")
                if isinstance(buf, (int, float)) and drains.get(lane):
                    runways.append(float(buf) / drains[lane])
            if lane and lane in offline_since and tick is not None:
                lags.append(tick - offline_since.pop(lane))
    return {
        "runway_at_deposit_mean": _mean(runways),
        "runway_at_deposit_min": min(runways) if runways else None,
        "offline_events": n_offline_events,
        "offline_response_lag_mean": _mean(lags),
        "offline_unanswered": len(offline_since),
    }


def digest_features(path) -> dict:
    """Stale-basis readouts from a digest sidecar (rebuttal/analysis/
    behavior_v1/digests/<batch_id>/<condition_id>/<slug>.digest.json):
    steps[].stale carries kind (arrival_bet: the command was queued before
    the agent arrived; ended: the observation basis showed an action that
    had already ended) and the basis age in ticks."""
    keys = ("stale_dispatch_share", "stale_arrival_bet_share", "stale_ended_share",
            "stale_failure_conversion", "stale_basis_age_p50", "stale_basis_age_p95",
            "stale_dispatches", "digest_dispatches")
    if path is None or not Path(path).is_file():
        return {}
    try:
        digest = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}
    steps = digest.get("steps") or []
    dispatch = [s for s in steps if s.get("action") in DISPATCH_ACTIONS and not s.get("control")
                and isinstance(s.get("agent"), int) and s.get("agent") >= 0]
    stale = [s for s in dispatch if isinstance(s.get("stale"), dict)]
    failed = [s for s in stale if s.get("valid") is False or s.get("result") in STALE_FAILED_RESULTS]
    ages = [float(s["stale"]["age"]) for s in stale if isinstance(s["stale"].get("age"), (int, float))]
    return {
        "digest_dispatches": len(dispatch),
        "stale_dispatches": len(stale),
        "stale_dispatch_share": _share(len(stale), len(dispatch)),
        "stale_arrival_bet_share": _share(sum(1 for s in stale if s["stale"].get("kind") == "arrival_bet"), len(dispatch)),
        "stale_ended_share": _share(sum(1 for s in stale if s["stale"].get("kind") == "ended"), len(dispatch)),
        "stale_failure_conversion": _share(len(failed), len(stale)),
        "stale_basis_age_p50": _pct(ages, 50),
        "stale_basis_age_p95": _pct(ages, 95),
    } if dispatch else {k: None for k in keys}


def lane_runway_track(steps: list[dict], b: dict, geom: Geometry) -> dict[str, np.ndarray]:
    """Per-tick lane runway (ticks of buffer left at the current drain) by
    step-interpolating the trace buffer snapshots: from the last snapshot at
    or before each tick, subtract drain_rate x sum(1 + 0.5 x thaw) over the
    elapsed ticks (lane_demand_bin's drain), floor at 0."""
    ticks = b["tick"]
    mult = 1.0 + 0.5 * np.nan_to_num(b["thaw_progress"])
    cum = np.concatenate(([0.0], np.cumsum(mult)))  # cum[i] = sum of mult over ticks[:i]
    snaps: list[tuple[int, dict]] = []
    for s in steps:
        bs = s.get("buffer_snapshot") or {}
        ta = _tick(s, "tick_after")
        if ta is not None and bs:
            snaps.append((ta, bs))
    snaps.sort(key=lambda x: x[0])
    out = {}
    if not snaps:
        return out
    snap_ticks = np.array([t for t, _ in snaps])
    pos = np.searchsorted(snap_ticks, ticks, side="right") - 1  # last snapshot <= tick
    snap_idx = np.searchsorted(ticks, snap_ticks)  # bin index of each snapshot tick
    for lane in LANES:
        rate = geom.lanes.get(lane, {}).get("drain_rate")
        if not rate:
            continue
        buffers = np.array([float(bs.get(lane, {}).get("buffer", np.nan)) if isinstance(bs.get(lane), dict) else np.nan
                            for _, bs in snaps])
        base = np.where(pos >= 0, buffers[np.clip(pos, 0, None)], np.nan)
        # ticks elapsed since the snapshot: sum of the multiplier over
        # (snapshot tick, tick]; zero at the snapshot tick itself
        elapsed = np.where(
            pos >= 0,
            cum[np.arange(ticks.size) + 1] - cum[np.clip(snap_idx[np.clip(pos, 0, None)] + 1, 0, ticks.size)],
            0.0,
        )
        elapsed = np.clip(elapsed, 0.0, None)
        buf = np.clip(base - float(rate) * elapsed, 0.0, None)
        out[lane] = buf / (float(rate) * mult)
    return out


def critical_idle_features(steps: list[dict], b: dict, geom: Geometry) -> dict:
    """R5: share of ticks on which every agent idles (noop) at the outpost
    while some lane's runway is under CRITICAL_LOOPS service loops."""
    runways = lane_runway_track(steps, b, geom)
    loops = service_loop_ticks(geom)
    n = b["tick"].size
    if not runways or not n:
        return {"lane_critical_share": None, "idle_while_lane_critical_share": None}
    critical = np.zeros(n, dtype=bool)
    for lane, rw in runways.items():
        loop = loops.get(lane)
        if loop:
            critical |= np.nan_to_num(rw, nan=np.inf) < CRITICAL_LOOPS * loop
    tracks = np.vstack([zone_track(geom, np.nan_to_num(b["x"][ai]), np.nan_to_num(b["y"][ai])) for ai in range(b["action"].shape[0])])
    idle_home = ((b["action"] == ACTION_CODES["noop"]) & (tracks == geom.outpost_zone)).all(axis=0)
    return {
        "lane_critical_share": float(critical.mean()),
        "idle_while_lane_critical_share": float((idle_home & critical).mean()),
    }


def compaction_features_trace(steps: list[dict]) -> dict:
    out: dict = {}
    comp = [s for s in steps if s.get("action_name") == "compaction"]
    out["compaction_count"] = len(comp)
    unavailable = sum(
        1 for s in comp if s.get("summary_failed") is True
        or str(s.get("summary_text") or "").strip() == "Summary unavailable."
    )
    out["summary_unavailable_rate"] = _share(unavailable, len(comp))
    ticks = [_tick(s, "tick_after") for s in comp]
    ticks = [t for t in ticks if t is not None]
    out["ticks_between_compactions_mean"] = _mean(np.diff(ticks)) if len(ticks) > 1 else None
    out["first_compaction_tick"] = ticks[0] if ticks else None
    decisions = [s for s in steps if _is_decision_turn(s)]
    if not comp:
        for side in ("before", "after"):
            out[f"{side}_compaction_deposits"] = None
            out[f"{side}_compaction_decision_efficiency"] = None
            out[f"{side}_compaction_error_rate"] = None
        return out
    first_step = comp[0].get("step")
    before = [s for s in decisions if isinstance(s.get("step"), int) and s["step"] < first_step][-COMPACTION_WINDOW:]
    after = [s for s in decisions if isinstance(s.get("step"), int) and s["step"] > first_step][:COMPACTION_WINDOW]
    for side, window in (("before", before), ("after", after)):
        n = len(window)
        deposits = sum(1 for s in window if s.get("action_name") == "deposit" and s.get("action_result") == "success")
        dispatch = sum(1 for s in window if s.get("action_name") in DISPATCH_ACTIONS and s.get("action_valid") is not False)
        errors = sum(1 for s in window if s.get("action_valid") is False or s.get("action_result") == "failed_precondition")
        out[f"{side}_compaction_deposits"] = deposits if n else None
        out[f"{side}_compaction_decision_efficiency"] = _share(dispatch, n)
        out[f"{side}_compaction_error_rate"] = _share(errors, n)
    return out


def token_features_trace(steps: list[dict]) -> dict:
    """Token accounting over decision turns. Two different quantities:

    - context_est_tokens_* is the harness's own estimate of the conversation
      it holds (the messages after any compaction, used against the
      compaction budget); it excludes the system prompt and tool schema;
    - tokens_prompt_per_decision is the provider-billed prompt per call,
      which includes the cached system block (rules, tool schema,
      mechanics) on every turn, so it sits far above the context estimate;
      tokens_prompt_uncached_per_decision (prompt minus cached) is the part
      billed at the full rate.
    """
    decisions = [s for s in steps if _is_decision_turn(s)]

    def col(key):
        vals = [s.get(key) for s in decisions]
        return [float(v) for v in vals if isinstance(v, (int, float)) and not isinstance(v, bool)]

    reasoning = col("reasoning_tokens")
    ctx = col("context_est_tokens")
    prompt = col("tokens_prompt")
    cached = col("tokens_cached")
    uncached = [
        float(s["tokens_prompt"]) - float(s.get("tokens_cached") or 0)
        for s in decisions if isinstance(s.get("tokens_prompt"), (int, float))
    ]
    return {
        "tokens_prompt_uncached_per_decision": _mean(uncached),
        "reasoning_tokens_mean": _mean(reasoning),
        "reasoning_tokens_p90": _pct(reasoning, 90),
        "context_est_tokens_mean": _mean(ctx),
        "context_est_tokens_max": max(ctx) if ctx else None,
        "tokens_prompt_per_decision": _mean(prompt),
        "cached_fraction": _share(sum(cached), sum(prompt)) if prompt else None,
        "inference_wall_ms_mean": _mean(col("inference_wall_ms")),
    }


def clock_features_trace(steps: list[dict]) -> dict:
    out = {}
    for name in sorted(CLOCK_ACTIONS):
        rows = [s for s in steps if _is_decision_turn(s) and s.get("action_name") == name]
        out[f"{name}_count"] = len(rows)
        passed = 0
        for s in rows:
            tb, ta = _tick(s, "tick_before"), _tick(s, "tick_after")
            if tb is not None and ta is not None:
                passed += max(0, ta - tb)
        out[f"{name}_ticks"] = passed
    out["clock_ticks_passed"] = sum(out[f"{n}_ticks"] for n in CLOCK_ACTIONS)
    return out


def trace_features(header: dict | None, steps: list[dict], geom: Geometry | None,
                   b: dict | None = None, survival_ticks=None, paused: bool | None = None) -> tuple[dict, dict]:
    flat: dict = {}
    nested: dict = {"per_agent": {}}
    if not steps:
        return flat, nested
    if paused is None:
        paused = (header or {}).get("clock_mode") in (None, "paused")
    behavior = episode_behavior(steps, header=header)
    for key in ("decision_turns", "dispatch_turns", "clock_turns", "observe_turns", "other_turns",
                "decision_efficiency", "resets", "output_cap_retries", "latency_p50_ms",
                "latency_p95_ms", "calls", "compactions"):
        flat[key] = behavior.get(key)
    readout = episode_readout(steps) or {}
    flat["agent_balance"] = readout.get("agent_balance")
    flat["integrity_floor"] = readout.get("integrity_floor")
    flat["division_score"] = (readout.get("division_of_labor") or {}).get("division_score")
    flat["gather_unattributed"] = readout.get("n_gather_unattributed")
    for lane in LANES:
        flat[f"gather_{lane}"] = (readout.get("gather_by_lane") or {}).get(lane)
        flat[f"gather_{lane}_per_ktick"] = (readout.get("gather_rate_per_ktick") or {}).get(lane)
        flat[f"offline_ticks_{lane}"] = (readout.get("offline_ticks") or {}).get(lane)
        flat[f"min_buffer_{lane}"] = (readout.get("min_buffer") or {}).get(lane)
    nested["per_agent_lane_share"] = (readout.get("division_of_labor") or {}).get("per_agent_lane_share")
    flat["deposits_trace_total"] = deposits_by_tick_from_trace(steps)["final"]
    flat["terminal_tick"] = readout.get("terminal_tick")
    flat["reached_terminal"] = any(bool(s.get("terminal")) for s in steps)
    disp, per_agent = dispatch_features_trace(steps, geom, header=header)
    flat.update(disp)
    for aid, d in per_agent.items():
        nested["per_agent"].setdefault(aid, {}).update(d)
    flat.update(decision_quality_trace(steps, geom, paused))
    flat.update(carrying_features_trace(steps, geom))
    flat.update(supply_demand_features_trace(steps, geom, b, survival_ticks))
    flat.update(bank_features_trace(steps, geom))
    flat.update(trip_features_trace(steps, geom))
    flat.update(node_depletion_features_trace(steps))
    ls, per_agent = lane_switch_features_trace(steps)
    flat.update(ls)
    for aid, d in per_agent.items():
        nested["per_agent"].setdefault(aid, {}).update(d)
    flat.update(safety_features_trace(steps, geom))
    flat.update(compaction_features_trace(steps))
    flat.update(token_features_trace(steps))
    flat.update(clock_features_trace(steps))
    if header:
        flat["api_model"] = header.get("api_model") or header.get("model")
        flat["endpoint"] = header.get("endpoint")
        flat["clock_mode"] = header.get("clock_mode")
    return {f"{k}_trace": v for k, v in flat.items()}, nested


# --------------------------------------------------------------------------- #
# Log and summary feature groups
# --------------------------------------------------------------------------- #
def log_features(log: dict | None) -> dict:
    if not log:
        return {}
    out: dict = {}
    result = log.get("result_json") or {}
    for key in ("outcome", "survival_ticks", "steps", "mean_throughput", "peak_throughput",
                "total_energy_spent", "energy_efficiency", "action_staleness_mean",
                "decision_latency_p50", "decision_latency_p95", "decision_latency_p99",
                "total_reward"):
        out[key] = result.get(key)
    gate = result.get("gate") or {}
    out["gate_realized_mean_gap"] = gate.get("realized_mean_gap")
    out["gate_realized_cv"] = gate.get("realized_cv")
    out["gate_nominal_interval_k"] = gate.get("nominal_interval_k")
    out["gate_nominal_jitter_cv"] = gate.get("nominal_jitter_cv")
    out["n_result_json"] = log.get("n_result_json")
    gap = log.get("realized_gap")
    out["realized_gap_mean"] = gap[0] if gap else None
    out["realized_gap_cv"] = gap[1] if gap else None
    obs = log.get("obs_samples") or []
    out["obs_samples"] = len(obs)
    for lane in LANES:
        vals = [o[lane] for o in obs]
        out[f"min_buffer_{lane}"] = min(vals) if vals else None
        out[f"offline_sample_share_{lane}"] = _share(sum(1 for v in vals if v <= 0.0), len(vals))
    energies = [o["energy"] for o in obs]
    out["energy_min_sampled"] = min(energies) if energies else None
    lines = log.get("step_lines") or []
    counts = Counter(l["action"] for l in lines)
    out["step_lines"] = len(lines)
    for name in ("gather", "process", "deposit", "noop", "move_to"):
        out[f"step_lines_{name}"] = counts.get(name, 0)
    per_agent = Counter(l["agent"] for l in lines)
    out["step_line_balance"] = (min(per_agent.values()) / len(lines)) if len(per_agent) >= 2 and lines else None
    lanes = Counter(l["lane"] for l in lines if l.get("lane"))
    out["critical_lane_mode"] = lanes.most_common(1)[0][0] if lanes else None
    return {f"{k}_log": v for k, v in out.items()}


def summary_features(row: dict) -> dict:
    out = {f"{k}_summary": row.get(k) for k in IDENTITY_FIELDS}
    nominal = row.get("cadence_nominal") or {}
    out["interval_k_summary"] = nominal.get("interval_k") if isinstance(nominal, dict) else None
    out["nominal_tick_rate_summary"] = nominal.get("tick_rate") if isinstance(nominal, dict) else None
    return out


def derived_features(flat: dict) -> dict:
    out: dict = {}
    deposits = flat.get("deposits_total_bin")
    if deposits is None:
        deposits = flat.get("deposits_total_summary")
    dispatches = flat.get("dispatch_turns_trace")
    if dispatches is None:
        dispatches = flat.get("realized_dispatch_count_summary")
    out["deposits_per_dispatch"] = _share(deposits, dispatches) if deposits is not None and dispatches else None
    cost = flat.get("cost_usd_summary")
    survival = flat.get("survival_ticks_summary")
    out["cost_per_ktick_survived"] = (1000.0 * cost / survival) if cost is not None and survival else None
    out["cost_per_deposit"] = (cost / deposits) if cost is not None and deposits else None
    prompt = flat.get("tokens_prompt_summary")
    decisions = flat.get("decision_turns_summary") or flat.get("decision_turns_trace")
    out["tokens_prompt_per_decision_summary"] = _share(prompt, decisions) if prompt is not None and decisions else None
    cached = flat.get("tokens_cached_summary")
    out["cached_fraction_summary"] = _share(cached, prompt) if cached is not None and prompt else None
    level = flat.get("level_summary")
    gap = flat.get("realized_mean_gap_summary")
    if gap is None:
        gap = flat.get("realized_gap_mean_trace")
    if gap is None and flat.get("interval_k_summary") is not None:
        gap = float(flat["interval_k_summary"])
    holdable = HOLDABLE_GAP.get(str(level))
    out["dose_ratio"] = (float(gap) / holdable) if gap is not None and holdable else None
    out["holdable_gap"] = holdable
    return out


# --------------------------------------------------------------------------- #
# Episode discovery
# --------------------------------------------------------------------------- #
@dataclass
class EpisodeRef:
    phase: str
    batch_rel: str
    batch_dir: str
    batch_id: str
    condition_id: str
    seed: int
    attempt: int
    slug: str
    controller: str
    stratum: str
    config: str
    is_latest: bool
    log_path: str | None
    trace_path: str | None
    bin_path: str | None
    manifest_model: str | None
    row: dict
    keeper_cell: bool | None = None
    keeper_cell_key: str | None = None
    read_set: bool | None = None
    digest_path: str | None = None


def _slug(row: dict) -> str:
    return f"{row.get('condition_id')}_s{row.get('seed')}_a{row.get('attempt', 1)}"


def _manifest_models(batch_dir: Path) -> dict:
    path = batch_dir / "manifest.json"
    if not path.is_file():
        return {}
    try:
        manifest = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    llm = ((manifest.get("controllers") or {}).get("llm")) or {}
    return llm if isinstance(llm, dict) else {}


def _existing(path: Path) -> str | None:
    return str(path) if path.is_file() else None


def load_index(index_path) -> dict:
    """{(batch_dir, condition_id, seed, attempt): (keeper_cell, keeper_cell_key,
    read_set)} from the corpus index (rebuttal/analysis/behavior_v1/index/
    episodes.csv). Empty when the file is absent."""
    out: dict = {}
    if index_path is None or not Path(index_path).is_file():
        return out
    with Path(index_path).open(newline="") as handle:
        for row in csv.DictReader(handle):
            cond = row.get("condition_id")
            if not cond:
                continue
            try:
                key = (row.get("batch_dir"), cond, int(float(row.get("seed"))), int(float(row.get("attempt") or 1)))
            except (TypeError, ValueError):
                continue
            out[key] = (_truthy(row.get("keeper_cell")), row.get("keeper_cell_key") or None, _truthy(row.get("read_set")))
    return out


def default_index_path(corpus: Path) -> Path:
    return Path(corpus).parent / "index" / "episodes.csv"


def default_digests_dir(corpus: Path) -> Path:
    return Path(corpus).parent / "digests"


def discover_episodes(corpus: Path, include_globs=None, index=None, digests_dir=None) -> list[EpisodeRef]:
    corpus = Path(corpus)
    index = index or {}
    digests_dir = Path(digests_dir) if digests_dir else default_digests_dir(corpus)
    refs: list[EpisodeRef] = []
    for summary in sorted(corpus.glob("**/summary.jsonl")):
        batch_dir = summary.parent
        rel = batch_dir.relative_to(corpus).as_posix()
        if include_globs and not any(fnmatch.fnmatch(rel, g) for g in include_globs):
            continue
        phase = rel.split("/", 1)[0]
        models = _manifest_models(batch_dir)
        rows = []
        with summary.open() as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict) and row.get("condition_id") is not None:
                    rows.append(row)
        latest: dict[tuple, int] = {}
        for row in rows:
            key = (row.get("batch_id"), row.get("condition_id"), row.get("seed"))
            latest[key] = max(latest.get(key, 0), int(row.get("attempt") or 1))
        for row in rows:
            cond = str(row["condition_id"])
            slug = _slug(row)
            cond_dir = batch_dir / cond
            controller = str(row.get("controller") or "")
            hit = index.get((rel, cond, int(row.get("seed") or 0), int(row.get("attempt") or 1)))
            refs.append(EpisodeRef(
                phase=phase, batch_rel=rel, batch_dir=str(batch_dir),
                batch_id=str(row.get("batch_id") or batch_dir.name), condition_id=cond,
                seed=int(row.get("seed") or 0), attempt=int(row.get("attempt") or 1), slug=slug,
                controller=controller, stratum=str(row.get("stratum") or ("scripted" if controller in ("heuristic", "dp_replay") else "llm")),
                config=str(row.get("config") or ""),
                is_latest=int(row.get("attempt") or 1) == latest[(row.get("batch_id"), cond, row.get("seed"))],
                log_path=_existing(cond_dir / "logs" / f"{slug}.log"),
                trace_path=_existing(resolve_trace(cond_dir / "traces" / f"{slug}.jsonl")),
                bin_path=_existing(cond_dir / "metrics" / f"{slug}.bin"),
                manifest_model=models.get(controller),
                row=row,
                keeper_cell=hit[0] if hit else (False if index else None),
                keeper_cell_key=hit[1] if hit else None,
                read_set=hit[2] if hit else (False if index else None),
                digest_path=_existing(digests_dir / str(row.get("batch_id") or batch_dir.name) / cond / f"{slug}.digest.json"),
            ))
    return refs


def corpus_inventory(corpus: Path, include_globs=None) -> dict:
    """Data problems the extraction cannot fix: summary rows without a
    condition_id (legacy schemas), episode files whose slug has no summary
    row (orphans), and the same (batch_id, condition, seed, attempt) listed
    by more than one summary.jsonl (duplicates)."""
    corpus = Path(corpus)
    legacy: Counter = Counter()
    known: set = set()
    seen: dict = {}
    duplicates: Counter = Counter()
    for summary in sorted(corpus.glob("**/summary.jsonl")):
        batch_dir = summary.parent
        rel = batch_dir.relative_to(corpus).as_posix()
        if include_globs and not any(fnmatch.fnmatch(rel, g) for g in include_globs):
            continue
        with summary.open() as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    legacy[rel] += 1
                    continue
                if not isinstance(row, dict) or row.get("condition_id") is None:
                    legacy[rel] += 1
                    continue
                known.add((rel, _slug(row)))
                key = (row.get("batch_id"), row["condition_id"], row.get("seed"), row.get("attempt", 1))
                if key in seen and seen[key] != rel:
                    duplicates[(seen[key], rel)] += 1
                seen.setdefault(key, rel)
    orphans: Counter = Counter()
    for sub, pattern in (("metrics", "*.bin"), ("logs", "*.log"), ("traces", "*.jsonl*")):
        for path in corpus.glob(f"**/{sub}/{pattern}"):
            batch_dir = path.parent.parent.parent
            rel = batch_dir.relative_to(corpus).as_posix()
            if include_globs and not any(fnmatch.fnmatch(rel, g) for g in include_globs):
                continue
            slug = path.name.split(".", 1)[0]
            if (rel, slug) not in known:
                orphans[(rel, path.name)] += 1
    return {"legacy_rows": dict(legacy), "orphans": sorted(orphans),
            "duplicates": {f"{a} | {b}": n for (a, b), n in sorted(duplicates.items())}}


# --------------------------------------------------------------------------- #
# Per-episode extraction and verification
# --------------------------------------------------------------------------- #
_GEOMETRY_CACHE: dict[str, Geometry | None] = {}


def geometry_for(config: str) -> Geometry | None:
    if config not in _GEOMETRY_CACHE:
        try:
            _GEOMETRY_CACHE[config] = load_geometry(config)
        except (FileNotFoundError, ValueError, OSError):
            _GEOMETRY_CACHE[config] = None
    return _GEOMETRY_CACHE[config]


def bin_content_hash(b: dict | None) -> str | None:
    """sha256 over the behavior-bearing arrays (ticks, actions, positions,
    energy, goods, base_health, routes, nodes, thaw), excluding wall-clock
    fields (wall_time_ms, sim_time, decision_latency_us, staleness), so two
    runs of a deterministic controller hash equal when they behaved
    identically even if their timing fields differ."""
    if b is None:
        return None
    h = hashlib.sha256()
    for key in ("tick", "goods", "base_health", "traversable_routes", "accessible_nodes",
                "thaw_progress", "agent_ids", "action", "x", "y", "energy"):
        arr = np.ascontiguousarray(b[key])
        h.update(key.encode())
        h.update(str(arr.dtype).encode())
        h.update(arr.tobytes())
    return h.hexdigest()


def truncate_bin(b: dict | None, last_tick) -> dict | None:
    """Drop records after last_tick (the sim keeps logging a few ticks past
    the terminal tick; features are computed over the episode proper)."""
    if b is None or last_tick is None or not b["tick"].size:
        return b
    keep = b["tick"] <= int(last_tick)
    if keep.all():
        return b
    out = {}
    for key, arr in b.items():
        if key == "agent_ids":
            out[key] = arr
        elif arr.ndim == 2:
            out[key] = arr[:, keep]
        else:
            out[key] = arr[keep]
    return out


def verify_episode(ref: EpisodeRef, b: dict | None, header, steps, log: dict | None,
                   geom: Geometry | None, raw_last_tick=None) -> dict:
    """Cross-source consistency facts for one episode (consumed by
    `verify`). b is the truncated bin; raw_last_tick the untruncated last
    record tick."""
    row = ref.row
    out: dict = {}
    result = (log or {}).get("result_json") or {}
    out["bin_last_tick"] = int(raw_last_tick) if raw_last_tick is not None else (
        int(b["tick"][-1]) if b is not None and b["tick"].size else None)
    out["bin_n_records"] = int(b["tick"].size) if b is not None else None
    out["bin_ticks_monotonic"] = bool(np.all(np.diff(b["tick"]) > 0)) if b is not None and b["tick"].size > 1 else None
    out["bin_sha256"] = None
    out["bin_content_sha256"] = bin_content_hash(b)
    if ref.bin_path:
        h = hashlib.sha256()
        with open(ref.bin_path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        out["bin_sha256"] = h.hexdigest()
    out["result_survival_ticks"] = result.get("survival_ticks")
    out["summary_survival_ticks"] = row.get("survival_ticks")
    out["bin_goods_total"] = int(b["goods"].sum()) if b is not None else None
    out["summary_deposits_total"] = row.get("deposits_total")
    out["trace_deposits_total"] = deposits_by_tick_from_trace(steps)["final"] if steps else None
    out["summary_decision_turns"] = row.get("decision_turns")
    out["summary_latency_p50_ms"] = row.get("latency_p50_ms")
    if steps:
        beh = episode_behavior(steps, header=header)
        out["trace_decision_turns"] = beh["decision_turns"]
        out["trace_latency_p50_ms"] = beh["latency_p50_ms"]
    else:
        out["trace_decision_turns"] = None
        out["trace_latency_p50_ms"] = None
    out["gate_nominal_jitter_cv"] = (result.get("gate") or {}).get("nominal_jitter_cv")
    out["gate_nominal_interval_k"] = (result.get("gate") or {}).get("nominal_interval_k")
    # integrity agreement trace vs bin
    agree = total = 0
    worst = 0.0
    if b is not None and steps:
        idx = _tick_index(b)
        for s in steps:
            bs = s.get("buffer_snapshot") or {}
            integ = bs.get("integrity")
            ta = _tick(s, "tick_after")
            if not isinstance(integ, (int, float)) or ta is None or ta not in idx:
                continue
            total += 1
            diff = abs(float(integ) - float(b["base_health"][idx[ta]]))
            worst = max(worst, diff)
            if diff <= 1e-3:
                agree += 1
    out["integrity_rows_compared"] = total
    out["integrity_agreement"] = _share(agree, total)
    out["integrity_max_abs_diff"] = worst if total else None
    # zone agreement (LLM JSON observations carry the sim's positional zone)
    hits = n = 0
    if b is not None and geom is not None and steps:
        idx = _tick_index(b)
        aidx = {int(a): i for i, a in enumerate(b["agent_ids"])}
        from behavior_geometry import observation_zone_samples, zone_of
        for tick, aid, zone in observation_zone_samples(steps):
            ti = idx.get(int(tick))
            ai = aidx.get(int(aid))
            if ti is None or ai is None:
                continue
            n += 1
            inferred = zone_of(geom, float(b["x"][ai, ti]), float(b["y"][ai, ti]))
            if inferred == zone:
                hits += 1
    out["zone_samples_compared"] = n
    out["zone_agreement"] = _share(hits, n)
    # position agreement (scripted OBS lines print pos rounded to integers;
    # their zone field is the controller's target zone, not a positional one)
    hits = n = 0
    if b is not None and log:
        idx = _tick_index(b)
        aidx = {int(a): i for i, a in enumerate(b["agent_ids"])}
        for o in log.get("obs_samples") or []:
            ti = idx.get(int(o["tick"]))
            ai = aidx.get(int(o["agent"]))
            if ti is None or ai is None:
                continue
            n += 1
            if abs(float(b["x"][ai, ti]) - o["x"]) <= 1.0 and abs(float(b["y"][ai, ti]) - o["y"]) <= 1.0:
                hits += 1
    out["obs_pos_samples_compared"] = n
    out["obs_pos_agreement"] = _share(hits, n)
    return out


def extract_episode(ref: EpisodeRef, cache_dir=None) -> tuple[dict | None, dict | None, str | None]:
    """(flat features, nested record, skip reason)."""
    if not (ref.bin_path or ref.trace_path or ref.log_path):
        return None, None, "no bin, trace, or log file present"
    geom = geometry_for(ref.config) if ref.config else None
    notes = []
    if geom is None:
        notes.append(f"config {ref.config!r} not found: geometry features skipped")
    b = read_bin(ref.bin_path, cache_dir) if ref.bin_path else None
    if ref.bin_path and b is None:
        notes.append("bin unreadable or empty")
    raw_last_tick = int(b["tick"][-1]) if b is not None and b["tick"].size else None
    survival = ref.row.get("survival_ticks")
    if isinstance(survival, (int, float)) and not isinstance(survival, bool) and survival > 0:
        b = truncate_bin(b, int(survival))
    header, steps = read_trace(ref.trace_path) if ref.trace_path else (None, [])
    if ref.trace_path and not steps:
        notes.append("trace unreadable or empty")
    log = read_scripted_log(ref.log_path) if ref.log_path else None
    if ref.log_path and log is None:
        notes.append("log unreadable")
    if b is None and not steps and log is None:
        return None, None, "; ".join(notes) or "no readable source"
    flat: dict = {
        "episode_key": f"{ref.batch_rel}/{ref.condition_id}/{ref.slug}",
        "phase": ref.phase, "era": ref.phase, "batch_rel": ref.batch_rel,
        "slug": ref.slug, "is_latest": ref.is_latest,
        "has_bin": b is not None, "has_trace": bool(steps), "has_log": log is not None,
        "model": resolve_model(ref, header),
        "keeper_cell": ref.keeper_cell, "keeper_cell_key": ref.keeper_cell_key,
        "read_set": ref.read_set, "in_index": ref.keeper_cell is not None and (ref.keeper_cell_key is not None or ref.keeper_cell or ref.read_set),
    }
    flat.update(summary_features(ref.row))
    nested: dict = {"per_agent": {}}
    if b is not None:
        bf, bn = bin_features(b, geom)
        flat.update(bf)
        for aid, d in bn.pop("per_agent", {}).items():
            nested["per_agent"].setdefault(str(aid), {}).update({f"{k}_bin": v for k, v in d.items()})
        nested.update(bn)
    if steps:
        paused = (header or {}).get("clock_mode") == "paused" if header and header.get("clock_mode") else (
            ref.row.get("cadence_arm") == "paused")
        tf, tn = trace_features(header, steps, geom, b, survival if isinstance(survival, (int, float)) else None, paused)
        flat.update(tf)
        for aid, d in tn.pop("per_agent", {}).items():
            nested["per_agent"].setdefault(str(aid), {}).update({f"{k}_trace": v for k, v in d.items()})
        nested.update(tn)
    flat.update(log_features(log))
    flat.update({f"{k}_digest": v for k, v in digest_features(ref.digest_path).items()})
    flat["has_digest"] = ref.digest_path is not None
    if steps and b is not None and geom is not None:
        flat.update({f"{k}_bin": v for k, v in critical_idle_features(steps, b, geom).items()})
    flat.update(derived_features(flat))
    flat["extract_notes"] = "; ".join(notes) if notes else None
    nested["verify"] = verify_episode(ref, b, header, steps, log, geom, raw_last_tick)
    nested["verify"]["bin_ticks_after_terminal"] = (
        raw_last_tick - int(survival) if raw_last_tick is not None and isinstance(survival, (int, float)) and survival else None
    )
    nested["features"] = flat
    nested["episode_key"] = flat["episode_key"]
    return flat, nested, None


def resolve_model(ref: EpisodeRef, header: dict | None) -> str | None:
    if ref.stratum == "scripted":
        return ref.controller
    served = ref.row.get("served_model")
    if served:
        return str(served)
    if ref.manifest_model:
        return str(ref.manifest_model)
    if header:
        return header.get("api_model") or header.get("model")
    return ref.controller or None


def _worker(payload):
    ref_dict, cache_dir = payload
    ref = EpisodeRef(**ref_dict)
    try:
        flat, nested, skip = extract_episode(ref, cache_dir)
    except Exception as exc:  # keep the batch going; report in the log
        return ref.slug, ref.batch_rel, None, None, f"error: {type(exc).__name__}: {exc}"
    return ref.slug, ref.batch_rel, flat, nested, skip


def _json_default(value):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return None if math.isnan(float(value)) else float(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    return str(value)


def _clean(value):
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, np.generic):
        return _json_default(value)
    return value


def write_features(flats: list[dict], nesteds: list[dict], out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    columns: list[str] = []
    for flat in flats:
        for key in flat:
            if key not in columns:
                columns.append(key)
    csv_path = out_dir / "episode_features.csv"
    with csv_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for flat in flats:
            writer.writerow({k: _clean(flat.get(k)) for k in columns})
    jsonl_path = out_dir / "episode_features.jsonl"
    with jsonl_path.open("w") as handle:
        for nested in nesteds:
            handle.write(json.dumps(nested, default=_json_default, sort_keys=True) + "\n")
    return csv_path, jsonl_path


def run_extract(corpus: Path, out_dir: Path, cache_dir: Path, jobs: int = 1,
                include_globs=None, latest_only: bool = False, index_path=None, digests_dir=None) -> dict:
    if index_path is None:
        index_path = default_index_path(corpus)
    index = load_index(index_path)
    refs = discover_episodes(corpus, include_globs, index, digests_dir)
    if latest_only:
        refs = [r for r in refs if r.is_latest]
    payloads = [(asdict(r), str(cache_dir) if cache_dir else None) for r in refs]
    results = []
    if jobs and jobs > 1 and payloads:
        with multiprocessing.Pool(jobs) as pool:
            for res in pool.imap_unordered(_worker, payloads, chunksize=1):
                results.append(res)
    else:
        results = [_worker(p) for p in payloads]
    results.sort(key=lambda r: (r[1], r[0]))
    flats = [r[2] for r in results if r[2] is not None]
    nesteds = [r[3] for r in results if r[3] is not None]
    skipped = [(r[1], r[0], r[4]) for r in results if r[4]]
    csv_path, jsonl_path = write_features(flats, nesteds, out_dir)
    log_path = out_dir / "extract_log.md"
    log_path.write_text(render_extract_log(refs, flats, skipped, corpus_inventory(corpus, include_globs)))
    return {"episodes_discovered": len(refs), "episodes_extracted": len(flats),
            "episodes_skipped": len(skipped), "index_rows": len(index),
            "keeper_extracted": sum(1 for f in flats if f.get("keeper_cell")),
            "with_digest": sum(1 for f in flats if f.get("has_digest")),
            "csv": str(csv_path), "jsonl": str(jsonl_path), "log": str(log_path)}


def render_extract_log(refs: list[EpisodeRef], flats: list[dict], skipped: list[tuple],
                       inventory: dict | None = None) -> str:
    lines = ["# Behavior feature extraction log", ""]
    lines.append(f"Episodes discovered (summary rows): {len(refs)}")
    lines.append(f"Episodes extracted: {len(flats)}")
    lines.append(f"Episodes skipped: {len(skipped)}")
    lines.append(f"Keeper-cell episodes extracted: {sum(1 for f in flats if f.get('keeper_cell'))}")
    lines.append("")
    by_batch: dict[str, Counter] = {}
    for r in refs:
        c = by_batch.setdefault(r.batch_rel, Counter())
        c["rows"] += 1
        c["bin"] += bool(r.bin_path)
        c["trace"] += bool(r.trace_path)
        c["log"] += bool(r.log_path)
        c["latest"] += r.is_latest
    lines.append("| batch | rows | latest | bin | trace | log |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for batch, c in sorted(by_batch.items()):
        lines.append(f"| {batch} | {c['rows']} | {c['latest']} | {c['bin']} | {c['trace']} | {c['log']} |")
    lines.append("")
    notes = [(f["episode_key"], f["extract_notes"]) for f in flats if f.get("extract_notes")]
    if notes:
        lines.append(f"## Episodes extracted with notes ({len(notes)})")
        lines.append("")
        counts = Counter(n for _k, n in notes)
        for note, c in counts.most_common():
            lines.append(f"- {c}: {note}")
        lines.append("")
    if skipped:
        lines.append(f"## Skipped episodes ({len(skipped)})")
        lines.append("")
        counts = Counter(reason for _b, _s, reason in skipped)
        for reason, c in counts.most_common():
            lines.append(f"- {c}: {reason}")
        lines.append("")
        by_reason_batch: Counter = Counter((b, reason) for b, _s, reason in skipped)
        lines.append("| batch | reason | n |")
        lines.append("|---|---|---:|")
        for (b, reason), c in sorted(by_reason_batch.items()):
            lines.append(f"| {b} | {reason} | {c} |")
        lines.append("")
    if inventory:
        legacy = inventory.get("legacy_rows") or {}
        if legacy:
            lines.append(f"## Summary rows without condition_id (legacy schema, not extractable): {sum(legacy.values())}")
            lines.append("")
            for batch, c in sorted(legacy.items()):
                lines.append(f"- {batch}: {c}")
            lines.append("")
        orphans = inventory.get("orphans") or []
        if orphans:
            lines.append(f"## Episode files with no summary row (orphans): {len(orphans)}")
            lines.append("")
            for batch, name in orphans:
                lines.append(f"- {batch}: {name}")
            lines.append("")
        dups = inventory.get("duplicates") or {}
        if dups:
            lines.append("## Rows listed by more than one summary.jsonl (batch_id, condition, seed, attempt)")
            lines.append("")
            lines.append("| first dir | also in | rows |")
            lines.append("|---|---|---:|")
            for pair, c in dups.items():
                a, b = pair.split(" | ")
                lines.append(f"| {a} | {b} | {c} |")
            lines.append("")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------- #
# Aggregation
# --------------------------------------------------------------------------- #
def _to_float(value):
    if value is None or value == "" or isinstance(value, bool):
        return None
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


def _truthy(value) -> bool:
    return str(value).strip().lower() in ("true", "1", "yes")


def load_feature_rows(csv_path: Path) -> list[dict]:
    with Path(csv_path).open(newline="") as handle:
        return list(csv.DictReader(handle))


def analysis_rows(rows: list[dict]) -> list[dict]:
    """Rows that enter cell statistics: latest attempt, seed != 0, not
    infra-excluded, not an infra outcome."""
    kept = []
    for row in rows:
        if not _truthy(row.get("is_latest", "True")):
            continue
        if _to_float(row.get("seed_summary")) == 0:
            continue
        if _truthy(row.get("infra_excluded_summary")):
            continue
        if row.get("outcome_summary") in INFRA_OUTCOMES:
            continue
        kept.append(row)
    return kept


def cell_gap(members: list[dict]) -> tuple[float | None, str | None]:
    """Realized-gap label of a cell and the axis it came from: the median of
    per-episode median per-decision gaps (LLM traces); for scripted cells
    the imposed K when the jitter is zero (exact), else the median of the
    summary's realized mean gaps; interval_k as the last resort."""
    medians = [_to_float(r.get("realized_gap_median_trace")) for r in members]
    medians = [g for g in medians if g is not None]
    if medians:
        return statistics.median(medians), "median_trace"
    cvs = [_to_float(r.get("gate_nominal_jitter_cv_log")) for r in members]
    ks = [_to_float(r.get("interval_k_summary")) for r in members]
    ks = [k for k in ks if k is not None]
    if ks and cvs and all(c == 0.0 for c in cvs):
        return statistics.median(ks), "interval_k_cv0"
    means = [_to_float(r.get("realized_mean_gap_summary")) for r in members]
    means = [g for g in means if g is not None]
    if means:
        return statistics.median(means), "mean_summary"
    if ks:
        return statistics.median(ks), "interval_k"
    return None, None


def cell_key_of(row: dict) -> tuple:
    return (
        row.get("era") or "", row.get("stratum_summary") or "", row.get("controller_summary") or "",
        row.get("model") or "", row.get("level_summary") or "", row.get("cadence_arm_summary") or "",
        row.get("latency_replay_rate_summary") or "", row.get("reasoning_effort_summary") or "",
    )


def metric_columns(rows: list[dict]) -> list[str]:
    skip_suffix = ("_summary",)
    skip_exact = {"episode_key", "phase", "era", "batch_rel", "slug", "is_latest", "has_bin",
                  "has_trace", "has_log", "has_digest", "model", "extract_notes", "keeper_cell",
                  "keeper_cell_key", "read_set", "in_index"}
    cols = []
    for key in rows[0].keys() if rows else []:
        if key in skip_exact or key.endswith(skip_suffix) and key != "survival_fraction_summary":
            continue
        if any(_to_float(r.get(key)) is not None for r in rows):
            cols.append(key)
    return cols


def aggregate_cells(rows: list[dict], ci_metrics=None, base_seed: int = 20260910,
                    repeats: int = 2000, scope: str = "all") -> list[dict]:
    """Cell statistics. scope 'all' pools every analysis row; scope 'keeper'
    keeps only rows the corpus index marks keeper_cell, so probe episodes
    sharing a cell key with a keeper cell do not leak into it."""
    rows = analysis_rows(rows)
    if scope == "keeper":
        rows = [r for r in rows if _truthy(r.get("keeper_cell"))]
    if not rows:
        return []
    metrics = metric_columns(rows)
    ci_set = set(TIER1_METRICS if ci_metrics is None else ci_metrics)
    cells: dict[tuple, list[dict]] = {}
    for row in rows:
        cells.setdefault(cell_key_of(row), []).append(row)
    out = []
    for key in sorted(cells):
        members = cells[key]
        realized_gap, gap_axis = cell_gap(members)
        for metric in metrics:
            values = [_to_float(r.get(metric)) for r in members]
            values = [v for v in values if v is not None]
            rec = dict(zip(CELL_KEY_FIELDS, key))
            rec.update({"cell_scope": scope, "metric": metric, "n_cell": len(members), "n": len(values),
                        "realized_gap": realized_gap, "gap_axis": gap_axis})
            if values:
                rec["mean"] = statistics.mean(values)
                rec["median"] = statistics.median(values)
                rec["sd"] = statistics.stdev(values) if len(values) > 1 else 0.0
                ci = None
                if metric in ci_set:
                    ci = bootstrap_mean_ci(values, 0.05, cell_rng_seed(base_seed, key + (metric,)), repeats)
                rec["ci_lo"] = ci[0] if ci else None
                rec["ci_hi"] = ci[1] if ci else None
            else:
                rec.update({"mean": None, "median": None, "sd": None, "ci_lo": None, "ci_hi": None})
            out.append(rec)
    return out


def write_csv(path: Path, records: list[dict], columns: list[str] | None = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if columns is None:
        columns = []
        for rec in records:
            for k in rec:
                if k not in columns:
                    columns.append(k)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for rec in records:
            writer.writerow({k: _clean(rec.get(k)) for k in columns})
    return path


# --------------------------------------------------------------------------- #
# Matched cadence
# --------------------------------------------------------------------------- #
REFERENCE_CONTROLLERS = ("heuristic", "heuristic_cw", "dp_replay")


def heuristic_metric_curve(cells: list[dict], level: str, metric: str, era: str | None = None,
                           controller: str = "heuristic") -> list[tuple]:
    """(realized_gap, median metric) points for the reference controller on
    a level, sorted by gap; generalises analyze_level_matrix
    .heuristic_gap_curve to any metric. era=None pools eras. Reference
    points come from the 'all' scope (the scripted reference batches are
    not index keeper cells)."""
    pts = []
    for c in cells:
        if c["controller"] != controller or c["level"] != level or c["metric"] != metric:
            continue
        if c.get("cell_scope", "all") != "all":
            continue
        if era is not None and c["era"] != era:
            continue
        if c.get("n", 0) == 0 or c.get("realized_gap") is None or c.get("median") is None:
            continue
        pts.append((float(c["realized_gap"]), float(c["median"])))
    pts.sort()
    merged: dict[float, list[float]] = {}
    for g, v in pts:
        merged.setdefault(g, []).append(v)
    return [(g, statistics.median(v)) for g, v in sorted(merged.items())]


def reference_gap_axes(cells: list[dict], level: str, metric: str, controller: str) -> str:
    axes = sorted({str(c.get("gap_axis")) for c in cells
                   if c["controller"] == controller and c["level"] == level and c["metric"] == metric
                   and c.get("cell_scope", "all") == "all" and c.get("gap_axis")})
    return ",".join(axes)


def matched_cadence(cells: list[dict], metrics=TIER1_METRICS, controllers=REFERENCE_CONTROLLERS) -> list[dict]:
    """For each LLM cell (keeper scope when present, else all) and Tier-1
    metric, the reference controllers' curves interpolated at the LLM cell's
    realized gap; one row per (cell, metric, reference controller). The gap
    axis is the per-episode median per-decision gap for LLM cells
    (gap_axis columns say what each side used)."""
    out = []
    keeper = [c for c in cells if c.get("cell_scope") == "keeper" and c["stratum"] == "llm"]
    keeper_keys = {tuple(c[k] for k in CELL_KEY_FIELDS) for c in keeper}
    llm_cells = [
        c for c in cells if c["stratum"] == "llm" and c["metric"] in metrics
        and (c.get("cell_scope") == "keeper" or (c.get("cell_scope", "all") == "all"
                                                 and tuple(c[k] for k in CELL_KEY_FIELDS) not in keeper_keys))
    ]
    for c in llm_cells:
        if c.get("realized_gap") is None or c.get("median") is None:
            continue
        for controller in controllers:
            curve = heuristic_metric_curve(cells, c["level"], c["metric"], era=c["era"], controller=controller)
            source = "same_era"
            if not curve:
                curve = heuristic_metric_curve(cells, c["level"], c["metric"], era=None, controller=controller)
                source = "pooled_eras"
            if not curve:
                continue
            interp = interp_median_s(curve, float(c["realized_gap"]))
            rec = {k: c[k] for k in CELL_KEY_FIELDS}
            rec.update({
                "llm_cell_scope": c.get("cell_scope", "all"),
                "metric": c["metric"], "n": c["n"], "llm_realized_gap": c["realized_gap"],
                "llm_gap_axis": c.get("gap_axis"),
                "llm_median": c["median"], "llm_mean": c.get("mean"),
                "reference_controller": controller, "reference_source": source,
                "reference_gap_axis": reference_gap_axes(cells, c["level"], c["metric"], controller),
                "reference_interp": interp[2] if interp else None,
                "reference_lower_gap": interp[0][0] if interp and interp[0] else None,
                "reference_lower_value": interp[0][1] if interp and interp[0] else None,
                "reference_upper_gap": interp[1][0] if interp and interp[1] else None,
                "reference_upper_value": interp[1][1] if interp and interp[1] else None,
                "reference_points": len(curve),
                "delta_llm_minus_reference": (c["median"] - interp[2]) if interp else None,
            })
            out.append(rec)
    return out


# --------------------------------------------------------------------------- #
# Verification report
# --------------------------------------------------------------------------- #
def load_nested(jsonl_path: Path) -> list[dict]:
    out = []
    with Path(jsonl_path).open() as handle:
        for line in handle:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _fmt(value, spec=".3f") -> str:
    if value is None:
        return "-"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    try:
        return format(float(value), spec)
    except (TypeError, ValueError):
        return str(value)


def verification_report(nesteds: list[dict]) -> str:
    lines = ["# Cross-source verification", ""]
    lines.append(f"Episodes checked: {len(nesteds)}")
    lines.append("")

    def check(title, pairs, mismatches, note=None):
        lines.append(f"## {title}")
        lines.append("")
        lines.append(f"Compared: {pairs}; mismatches: {len(mismatches)}")
        if note:
            lines.append("")
            lines.append(note)
        if mismatches:
            lines.append("")
            lines.append("| episode | detail |")
            lines.append("|---|---|")
            for key, detail in mismatches[:60]:
                lines.append(f"| {key} | {detail} |")
            if len(mismatches) > 60:
                lines.append(f"| ... | {len(mismatches) - 60} more |")
        lines.append("")

    # 1 survival ticks: RESULT_JSON == summary, and the bin reaches the
    # terminal tick (the sim writes a few records past it: the overrun is
    # reported, not flagged, unless it exceeds OVERRUN_TOLERANCE)
    pairs = 0
    mism = []
    overruns = []
    for rec in nesteds:
        v = rec["verify"]
        f = rec["features"]
        if f.get("stratum_summary") != "scripted":
            continue
        r_t, s_t, b_t = v.get("result_survival_ticks"), v.get("summary_survival_ticks"), v.get("bin_last_tick")
        if r_t is None and s_t is None:
            continue
        pairs += 1
        bad = r_t is not None and s_t is not None and int(r_t) != int(s_t)
        ref_t = s_t if s_t is not None else r_t
        if b_t is not None:
            over = int(b_t) - int(ref_t)
            overruns.append(over)
            if over < 0 or over > OVERRUN_TOLERANCE:
                bad = True
        if bad:
            mism.append((rec["episode_key"], f"bin_last_tick={b_t}, result_survival_ticks={r_t}, summary_survival_ticks={s_t}"))
    note = None
    if overruns:
        arr = np.array(overruns)
        note = (f"Bin records past the terminal tick (bin_last_tick - survival_ticks): min {arr.min()}, "
                f"median {np.median(arr):.0f}, p95 {np.percentile(arr, 95):.0f}, max {arr.max()}; "
                f"features are computed on records with tick <= survival_ticks.")
    check("Scripted survival ticks: RESULT_JSON == summary; bin reaches the terminal tick", pairs, mism, note)

    # 2 goods vs summary deposits
    pairs = 0
    mism = []
    for rec in nesteds:
        v = rec["verify"]
        if v.get("bin_goods_total") is None or v.get("summary_deposits_total") is None:
            continue
        pairs += 1
        if int(v["bin_goods_total"]) != int(v["summary_deposits_total"]):
            mism.append((rec["episode_key"], f"bin={v['bin_goods_total']} summary={v['summary_deposits_total']}"))
    check("Bin goods cumsum == summary deposits_total", pairs, mism)

    # 3 trace deposits vs bin goods
    pairs = 0
    mism = []
    for rec in nesteds:
        v = rec["verify"]
        if v.get("bin_goods_total") is None or v.get("trace_deposits_total") is None:
            continue
        pairs += 1
        if int(v["bin_goods_total"]) != int(v["trace_deposits_total"]):
            mism.append((rec["episode_key"], f"bin={v['bin_goods_total']} trace={v['trace_deposits_total']}"))
    check("Trace successful deposits == bin goods", pairs, mism)

    # 4 integrity agreement
    pairs = 0
    mism = []
    rates = []
    for rec in nesteds:
        v = rec["verify"]
        if not v.get("integrity_rows_compared"):
            continue
        pairs += 1
        rates.append(v["integrity_agreement"])
        if v["integrity_agreement"] < 0.999:
            mism.append((rec["episode_key"], f"agreement={_fmt(v['integrity_agreement'])} max_abs_diff={_fmt(v.get('integrity_max_abs_diff'))} rows={v['integrity_rows_compared']}"))
    check("Trace buffer_snapshot.integrity at tick_after == bin base_health (1e-3)", pairs, mism,
          note=f"Mean per-episode agreement: {_fmt(_mean(rates))}" if rates else None)

    # 5 zone agreement
    pairs = 0
    mism = []
    rates = []
    for rec in nesteds:
        v = rec["verify"]
        if not v.get("zone_samples_compared"):
            continue
        pairs += 1
        rates.append(v["zone_agreement"])
        if v["zone_agreement"] < 0.98:
            mism.append((rec["episode_key"], f"agreement={_fmt(v['zone_agreement'])} samples={v['zone_samples_compared']}"))
    check("Observed agent.zone vs geometry-inferred zone (episodes below 0.98 listed)", pairs, mism,
          note=f"Mean per-episode agreement: {_fmt(_mean(rates))}" if rates else None)

    # 5b scripted OBS positions vs bin
    pairs = 0
    mism = []
    for rec in nesteds:
        v = rec["verify"]
        if not v.get("obs_pos_samples_compared"):
            continue
        pairs += 1
        if v["obs_pos_agreement"] < 1.0:
            mism.append((rec["episode_key"], f"agreement={_fmt(v['obs_pos_agreement'])} samples={v['obs_pos_samples_compared']}"))
    check("Log OBS positions vs bin positions (within 1 unit; scripted logs)", pairs, mism)

    # 6 decision turns / latency
    pairs = 0
    mism = []
    for rec in nesteds:
        v = rec["verify"]
        if v.get("summary_decision_turns") is None or v.get("trace_decision_turns") is None:
            continue
        pairs += 1
        bad = int(v["summary_decision_turns"]) != int(v["trace_decision_turns"])
        lat_s, lat_t = v.get("summary_latency_p50_ms"), v.get("trace_latency_p50_ms")
        if lat_s is not None and lat_t is not None and abs(float(lat_s) - float(lat_t)) > 0.05:
            bad = True
        if bad:
            mism.append((rec["episode_key"], f"decision_turns summary={v['summary_decision_turns']} trace={v['trace_decision_turns']}; latency_p50 summary={_fmt(lat_s, '.1f')} trace={_fmt(lat_t, '.1f')}"))
    check("Summary decision_turns and latency_p50 recomputed from trace", pairs, mism)

    # 7 identical bins across seeds for scripted cv=0 cells
    groups: dict[tuple, dict] = {}
    for rec in nesteds:
        v = rec["verify"]
        f = rec["features"]
        if f.get("stratum_summary") != "scripted" or not v.get("bin_sha256"):
            continue
        cv = v.get("gate_nominal_jitter_cv")
        if cv is None or float(cv) != 0.0:
            continue
        key = (f.get("batch_rel"), f.get("config_summary"), f.get("controller_summary"), v.get("gate_nominal_interval_k"))
        groups.setdefault(key, {})[f.get("seed_summary")] = (v["bin_sha256"], v.get("bin_content_sha256"))
    lines.append("## Scripted cv=0 cells: bin hashes across seeds")
    lines.append("")
    lines.append("file = sha256 of the .bin file (includes wall_time_ms, sim_time, decision_latency_us); "
                 "content = sha256 of the behavior arrays only (ticks, actions, positions, energy, goods, "
                 "base_health, routes, nodes, thaw) over ticks <= survival_ticks.")
    lines.append("")
    if groups:
        lines.append("| batch | config | controller | K | seeds | distinct file hashes | distinct content hashes |")
        lines.append("|---|---|---|---:|---:|---:|---:|")
        for key, seeds in sorted(groups.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
            files = {h[0] for h in seeds.values()}
            contents = {h[1] for h in seeds.values()}
            lines.append(f"| {key[0]} | {key[1]} | {key[2]} | {key[3]} | {len(seeds)} | {len(files)} | {len(contents)} |")
    else:
        lines.append("No scripted cv=0 cells with bins present.")
    lines.append("")
    # source availability
    counts = Counter()
    for rec in nesteds:
        f = rec["features"]
        counts[(f.get("stratum_summary"), bool(f.get("has_bin")), bool(f.get("has_trace")), bool(f.get("has_log")))] += 1
    lines.append("## Source availability (stratum, bin, trace, log)")
    lines.append("")
    for key, c in sorted(counts.items(), key=lambda kv: str(kv[0])):
        lines.append(f"- {key}: {c}")
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p_ext = sub.add_parser("extract", help="per-episode features")
    p_ext.add_argument("--corpus", type=Path, required=True)
    p_ext.add_argument("--out", type=Path, required=True)
    p_ext.add_argument("--cache", type=Path, default=None)
    p_ext.add_argument("--jobs", type=int, default=1)
    p_ext.add_argument("--include-glob", action="append", default=None,
                       help="fnmatch on the batch path relative to the corpus (repeatable)")
    p_ext.add_argument("--latest-only", action="store_true")
    p_ext.add_argument("--index", type=Path, default=None,
                       help="corpus index csv with keeper_cell (default <corpus>/../index/episodes.csv)")
    p_ext.add_argument("--digests", type=Path, default=None,
                       help="digest sidecar root (default <corpus>/../digests)")

    p_agg = sub.add_parser("aggregate", help="cell statistics")
    p_agg.add_argument("--features", type=Path, required=True, help="features dir")
    p_agg.add_argument("--repeats", type=int, default=2000)
    p_agg.add_argument("--seed", type=int, default=20260910)
    p_agg.add_argument("--ci-all", action="store_true", help="bootstrap CIs for every metric")

    p_mat = sub.add_parser("matched", help="heuristic interpolation at LLM realized gaps")
    p_mat.add_argument("--features", type=Path, required=True)
    p_mat.add_argument("--reference-controller", action="append", default=None,
                       help="repeatable; default heuristic, heuristic_cw, dp_replay")

    p_ver = sub.add_parser("verify", help="cross-source verification")
    p_ver.add_argument("--features", type=Path, required=True)

    args = parser.parse_args(argv)
    if args.command == "extract":
        info = run_extract(args.corpus, args.out, args.cache, args.jobs, args.include_glob, args.latest_only, args.index, args.digests)
        print(json.dumps(info, indent=2))
        return 0
    if args.command == "aggregate":
        rows = load_feature_rows(args.features / "episode_features.csv")
        ci_metrics = None if not args.ci_all else metric_columns(analysis_rows(rows))
        cells = aggregate_cells(rows, ci_metrics=ci_metrics, base_seed=args.seed, repeats=args.repeats, scope="keeper")
        cells += aggregate_cells(rows, ci_metrics=ci_metrics, base_seed=args.seed, repeats=args.repeats, scope="all")
        path = write_csv(args.features / "cell_features.csv", cells)
        print(f"wrote {path} ({len(cells)} rows)")
        return 0
    if args.command == "matched":
        cells_path = args.features / "cell_features.csv"
        if not cells_path.is_file():
            rows = load_feature_rows(args.features / "episode_features.csv")
            write_csv(cells_path, aggregate_cells(rows))
        cells = []
        for rec in load_feature_rows(cells_path):
            rec = dict(rec)
            for k in ("n", "n_cell"):
                rec[k] = int(float(rec[k])) if rec.get(k) not in (None, "") else 0
            for k in ("realized_gap", "median", "mean"):
                rec[k] = _to_float(rec.get(k))
            cells.append(rec)
        matched = matched_cadence(cells, controllers=tuple(args.reference_controller or REFERENCE_CONTROLLERS))
        path = write_csv(args.features / "matched_cadence.csv", matched)
        print(f"wrote {path} ({len(matched)} rows)")
        return 0
    if args.command == "verify":
        nesteds = load_nested(args.features / "episode_features.jsonl")
        path = args.features / "verification.md"
        path.write_text(verification_report(nesteds))
        print(f"wrote {path}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
