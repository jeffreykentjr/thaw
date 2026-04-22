#!/usr/bin/env python3
"""
Round-based DP schedule optimizer for Thaw episodes.

At each round (~500 ticks), assign all agents to lanes simultaneously.
State: (round, buf_thermal, buf_power, buf_biofilter).
Action: partition of agents into lanes (+ idle).

Rounds are sized to the max trip duration available at that tick,
recomputed each round to account for thaw progression, route changes,
and resource access windows.

Energy-aware: trips that cost more energy than they regenerate have
idle recharge ticks added to their duration. Trips costing more than
max_energy are rejected.

Supply-aware: tracks raw resource quantity per node. Multiple agents
on the same node split the available supply + regen.

Event-aware: trips that cross disaster events (floods, plagues,
predator surges) have their yield reduced or are aborted.

MODEL CAVEAT: this DP assumes synchronized per-round dispatch -- all N
agents commit to an assignment at the start of each round and all
deposits land at end-of-round. The real thaw-sim (and the rewritten
heuristic baseline) can only emit one action per tick per agent, so DP
output is an UPPER BOUND on feasibility, not an executable schedule.
The tick-level companion `verify_dp_model` verifies the DP's own
abstraction, not thaw-sim ground truth. See issues #49 and #82 for the
fidelity gap and the plan to thread real per-trip deposit ticks through
LaneTrip.

Usage:
    python tools/dp_schedule_optimizer.py episodes/or_standard.toml
    python tools/dp_schedule_optimizer.py episodes/or_standard.toml -v
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from config_feasibility import (
    DEPOSIT_DURATION_TICKS,
    GATHER_AMOUNT,
    LANE_MAP,
    LANES,
    ConfigReport,
    Episode,
    ResolvedDisaster,
    ResourceNode,
    analyze_episode,
    drain_multiplier_at_tick,
    expand_resource_instances,
    load_episode,
    resolve_deterministic_disasters,
    shortest_path_distance,
)
from feasibility_functions import (
    compute_event_ticks,
    compute_trip_params_at_tick,
    simulate_trip_at_tick,
    TripParams,
)


BUF_STEP = 5.0


# ---------------------------------------------------------------------------
# Change 2: Event-aware trip evaluation
# ---------------------------------------------------------------------------


def find_affecting_events(
    episode: Episode,
    node: ResourceNode,
    departure_tick: int,
    trip_duration: int,
    resolved_disasters: list[ResolvedDisaster],
) -> list[ResolvedDisaster]:
    """Find disasters that trigger during this trip and affect it."""
    affecting: list[ResolvedDisaster] = []
    trip_end = departure_tick + trip_duration

    for disaster in resolved_disasters:
        if disaster.tick <= departure_tick or disaster.tick >= trip_end:
            continue

        if disaster.effect_type == "flood":
            # Check if flood blocks routes to this node's zone
            affected_routes = disaster.effect.get("routes", [])
            affected_zones = disaster.effect.get("zones", [])
            if node.zone_id in affected_zones or affected_routes:
                # Check if route becomes blocked
                post_dist = shortest_path_distance(
                    episode, node.zone_id, disaster.tick, resolved_disasters,
                )
                pre_dist = shortest_path_distance(
                    episode, node.zone_id, departure_tick, resolved_disasters,
                )
                if pre_dist is not None and post_dist is None:
                    affecting.append(disaster)

        elif disaster.effect_type == "plague":
            if (node.zone_id in disaster.effect.get("zones", [])
                    and disaster.effect.get("resource_type") == node.resource_type):
                affecting.append(disaster)

        elif disaster.effect_type == "predator_surge":
            if node.zone_id in disaster.effect.get("zones", []):
                affecting.append(disaster)

    return sorted(affecting, key=lambda d: d.tick)


def compute_trip_phases(params: TripParams, batch_size: int) -> dict[str, int]:
    """Compute tick offsets for each trip phase."""
    travel_out = math.ceil(params.one_way_distance / params.movement_speed) if params.one_way_distance > 0 else 0
    gather = params.gather_duration * batch_size
    travel_back = math.ceil(params.return_distance / params.movement_speed) if params.return_distance > 0 else 0
    process_deposit = (params.process_duration + DEPOSIT_DURATION_TICKS) * batch_size
    return {
        "travel_out_end": travel_out,
        "gather_end": travel_out + gather,
        "travel_back_end": travel_out + gather + travel_back,
        "total": travel_out + gather + travel_back + process_deposit,
    }


# ---------------------------------------------------------------------------
# Trip catalog: best trip per lane at a given tick
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LaneTrip:
    lane: str
    node_id: str
    batch_size: int
    duration: int           # includes idle recharge ticks if energy_delta < 0
    units_deposited: int
    energy_delta: float     # analytical: regen - cost (negative = needs recharge)
    # Supply tracking fields
    yield_per_gather: int   # processed units per single gather
    raw_per_gather: float   # raw units consumed per gather
    node_regen_rate: float
    node_quantity_max: float


def compute_lane_trips(
    episode: Episode,
    all_nodes: list[ResourceNode],
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> dict[str, list[LaneTrip]]:
    """All viable trips per lane at a given tick, sorted by throughput.

    Returns multiple candidates per lane so agents can spread across nodes
    when supply is limited. Energy-aware and event-aware.
    """
    candidates: dict[str, list[LaneTrip]] = {}

    for node in all_nodes:
        lane = str(LANE_MAP.get(node.resource_type, {}).get("lane", ""))
        if not lane:
            continue
        params = compute_trip_params_at_tick(episode, node, tick, resolved_disasters)
        if params is None:
            continue

        for batch_size in range(1, episode.inventory_slots + 1):
            # --- Change 1: Analytical energy accounting ---
            travel_cost = params.base_move_cost * (
                params.one_way_distance + params.return_distance
            ) * params.terrain_cost
            gather_cost = params.gather_energy_cost * batch_size
            process_cost = params.process_energy_cost * batch_size
            total_energy_use = travel_cost + gather_cost + process_cost

            if total_energy_use > params.max_energy:
                continue  # impossible trip

            regen_ticks = (params.process_duration + DEPOSIT_DURATION_TICKS) * batch_size
            total_energy_regen = params.energy_regen_rate * regen_ticks
            energy_delta = total_energy_regen - total_energy_use

            # Simulate to get accurate units_deposited and total_ticks
            result = simulate_trip_at_tick(
                params, batch_size, episode.max_energy, 0, tick, None,
            )
            if result.units_deposited == 0:
                continue

            # Adjust duration for energy recharge if needed
            adjusted_duration = result.total_ticks
            if energy_delta < 0 and params.energy_regen_rate > 0:
                idle_ticks = math.ceil(abs(energy_delta) / params.energy_regen_rate)
                adjusted_duration += idle_ticks

            # --- Change 2: Event-aware yield ---
            effective_units = result.units_deposited
            effective_batch = batch_size

            events = find_affecting_events(
                episode, node, tick, result.total_ticks, resolved_disasters,
            )
            if events:
                event = events[0]  # handle first affecting event
                phases = compute_trip_phases(params, batch_size)
                relative_tick = event.tick - tick

                if relative_tick < phases["travel_out_end"]:
                    # Agent still traveling out -- trip aborted
                    effective_units = 0
                elif relative_tick < phases["gather_end"]:
                    # Agent is gathering -- reduce batch
                    ticks_into_gather = relative_tick - phases["travel_out_end"]
                    completed_gathers = ticks_into_gather // params.gather_duration
                    if completed_gathers <= 0:
                        effective_units = 0
                    else:
                        effective_batch = completed_gathers
                        # Re-simulate with reduced batch
                        reduced = simulate_trip_at_tick(
                            params, effective_batch, episode.max_energy, 0, tick, None,
                        )
                        effective_units = reduced.units_deposited
                        adjusted_duration = reduced.total_ticks
                        # Recompute energy delta for reduced batch
                        gather_cost_r = params.gather_energy_cost * effective_batch
                        process_cost_r = params.process_energy_cost * effective_batch
                        total_use_r = travel_cost + gather_cost_r + process_cost_r
                        regen_ticks_r = (params.process_duration + DEPOSIT_DURATION_TICKS) * effective_batch
                        regen_r = params.energy_regen_rate * regen_ticks_r
                        energy_delta = regen_r - total_use_r
                        if energy_delta < 0 and params.energy_regen_rate > 0:
                            adjusted_duration += math.ceil(abs(energy_delta) / params.energy_regen_rate)
                # else: agent is traveling back or processing -- not affected

            if effective_units == 0:
                continue

            raw_per_gather = min(GATHER_AMOUNT, max(node.quantity_max, 0.0))
            trip = LaneTrip(
                lane=lane,
                node_id=node.node_id,
                batch_size=effective_batch,
                duration=adjusted_duration,
                units_deposited=effective_units,
                energy_delta=energy_delta,
                yield_per_gather=effective_units // effective_batch if effective_batch > 0 else 0,
                raw_per_gather=raw_per_gather,
                node_regen_rate=node.regen_rate,
                node_quantity_max=node.quantity_max,
            )
            if lane not in candidates:
                candidates[lane] = []
            # Keep only the best trip per node (highest throughput)
            existing = [t for t in candidates[lane] if t.node_id == node.node_id]
            throughput = effective_units / adjusted_duration
            if existing:
                existing_tp = existing[0].units_deposited / existing[0].duration
                if throughput > existing_tp:
                    candidates[lane] = [t for t in candidates[lane] if t.node_id != node.node_id]
                    candidates[lane].append(trip)
            else:
                candidates[lane].append(trip)

    # Sort each lane's candidates by throughput (best first)
    for lane in candidates:
        candidates[lane].sort(key=lambda t: t.units_deposited / t.duration, reverse=True)

    return candidates


# ---------------------------------------------------------------------------
# Round construction
# ---------------------------------------------------------------------------


@dataclass
class RoundInfo:
    start_tick: int
    end_tick: int
    duration: int
    lane_trips: dict[str, list[LaneTrip]]  # lane -> sorted candidates (best first)
    total_drain: dict[str, float]
    min_drain_drop: dict[str, float]


def build_rounds(
    episode: Episode,
    all_nodes: list[ResourceNode],
    resolved_disasters: list[ResolvedDisaster],
) -> list[RoundInfo]:
    """Build rounds from tick 0 to horizon.

    Each round's duration = max trip duration at that tick.
    Trips recomputed each round for time-varying conditions.
    """
    horizon = episode.horizon_ticks
    rounds: list[RoundInfo] = []
    tick = 0

    while tick < horizon:
        trips = compute_lane_trips(episode, all_nodes, tick, resolved_disasters)
        if not trips:
            end_tick = min(tick + 500, horizon)
        else:
            max_dur = max(t[0].duration for t in trips.values() if t)
            end_tick = min(tick + max_dur, horizon)

        total_drain: dict[str, float] = {ln: 0.0 for ln in LANES}
        min_drop: dict[str, float] = {ln: 0.0 for ln in LANES}
        cumulative: dict[str, float] = {ln: 0.0 for ln in LANES}

        for t in range(tick, min(end_tick, horizon)):
            dm = drain_multiplier_at_tick(episode, t)
            for ln in LANES:
                drain = episode.subsystems[ln].drain_rate * dm
                total_drain[ln] += drain
                cumulative[ln] -= drain
                if cumulative[ln] < min_drop[ln]:
                    min_drop[ln] = cumulative[ln]

        rounds.append(RoundInfo(
            start_tick=tick,
            end_tick=end_tick,
            duration=end_tick - tick,
            lane_trips=trips,
            total_drain=total_drain,
            min_drain_drop=min_drop,
        ))
        tick = end_tick

    return rounds


# ---------------------------------------------------------------------------
# Generate agent assignments for a round
# ---------------------------------------------------------------------------


def generate_assignments(agent_count: int, available_lanes: list[str]) -> list[dict[str, int]]:
    """All ways to assign agent_count agents to lanes + idle."""
    options = available_lanes + ["idle"]
    assignments: list[dict[str, int]] = []
    for combo in itertools.combinations_with_replacement(options, agent_count):
        counts: dict[str, int] = {}
        for item in combo:
            counts[item] = counts.get(item, 0) + 1
        assignments.append(counts)
    return assignments


def compute_seed_candidates(
    episode: Episode, report: ConfigReport
) -> list[dict[str, int]]:
    """Generate a priority-ordered list of seed assignments.

    The analyzer gives per-lane long-run demands; rounding any single lane
    down loses coverage during peak drain intervals, so we try each lane
    as the "ceiling target" in turn, ordered by demand descending.

    For each priority lane:
      - Give every active lane a baseline of max(1, floor(demand)).
      - If baseline exceeds agent_count, trim from lowest-demand lanes.
      - Distribute remaining agents to the priority lane first, then to
        the next-highest-demand lanes if extras remain.

    The returned list is deduplicated and preserves order, so seeds[0] is
    the first allocation the DP should try.
    """
    per_lane: dict[str, float] = {}
    for ln in LANES:
        lr = report.lane_reports[ln]
        steady = lr.steady_state_agents_required_max or 0.0
        horizon = lr.horizon_agents_required or 0.0
        per_lane[ln] = max(steady, horizon)

    active = sorted(
        (ln for ln in LANES if per_lane[ln] > 0),
        key=lambda l: -per_lane[l],
    )
    if not active:
        seed = {ln: 0 for ln in LANES}
        for i in range(episode.agent_count):
            seed[LANES[i % 3]] += 1
        return [seed]

    baseline: dict[str, int] = {
        ln: max(1, int(per_lane[ln])) if per_lane[ln] > 0 else 0
        for ln in LANES
    }
    while sum(baseline.values()) > episode.agent_count:
        trimmable = [ln for ln in active if baseline[ln] > 0]
        if not trimmable:
            break
        worst = min(trimmable, key=lambda l: per_lane[l])
        baseline[worst] -= 1

    extras = episode.agent_count - sum(baseline.values())

    candidates: list[dict[str, int]] = []
    for priority in active:
        seed = dict(baseline)
        remaining = extras
        if remaining > 0:
            seed[priority] += remaining
            remaining = 0
        candidates.append(seed)

    unique: list[dict[str, int]] = []
    seen: set[tuple[int, ...]] = set()
    for c in candidates:
        key = tuple(c.get(ln, 0) for ln in LANES)
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique


# ---------------------------------------------------------------------------
# DP with supply tracking
# ---------------------------------------------------------------------------


def buf_bucket(b: float) -> int:
    return max(0, int(b / BUF_STEP))


DPKey = tuple  # (round_idx, buf_t, buf_p, buf_b, supply_keys...)


@dataclass
class RoundAction:
    assignment: dict[str, int]


class OptimumFound(Exception):
    """Raised when the DP finds a path matching the round 0 ceiling.

    Carries the optimal value and schedule so solve() can return them.
    """
    def __init__(self, value: float, actions: list["RoundAction"]):
        self.value = value
        self.actions = actions


# Tolerance when comparing best-found min_buffer to round 0 ceiling.
# Tight: only terminate if we're essentially AT the ceiling (within float jitter).
# Larger values would accept suboptimal paths in exchange for early exit.
CEILING_EPSILON = 0.01


def solve(
    episode: Episode,
    verbose: bool = False,
    brute_force: bool = False,
    prior_schedule: list[dict[str, int]] | None = None,
    prior_tail_skip: int = 2,
    prior_dp_min: float | None = None,
    progress_trace_path: Path | None = None,
    stop_on_first_feasible: bool = False,
) -> tuple[float, list[tuple[RoundInfo, RoundAction]]]:
    resolved_disasters, _ = resolve_deterministic_disasters(episode)
    all_nodes = expand_resource_instances(episode, resolved_disasters)
    buf_max = {ln: episode.subsystems[ln].buffer_max for ln in LANES}

    rounds = build_rounds(episode, all_nodes, resolved_disasters)

    # Compute round 0 ceiling: the minimum buffer is bounded above by
    # initial[ln] - drain_during_round_0[ln] for each lane. The DP can
    # never produce dp_min higher than this. If we find a path matching
    # this ceiling, we can terminate immediately.
    if rounds:
        rd0 = rounds[0]
        ceiling = min(
            episode.subsystems[ln].initial_buffer - rd0.total_drain[ln]
            for ln in LANES
        )
    else:
        ceiling = float("inf")

    # If a prior dp_min is provided (e.g. from a shorter-horizon seed),
    # our dp_min can't exceed it. Extending the horizon only adds rounds
    # whose drain can pull min_buffer down; it can never raise the min.
    # Tighten the effective ceiling so early termination fires earlier.
    effective_ceiling = ceiling
    if (
        prior_dp_min is not None
        and prior_dp_min > -1e8
        and prior_dp_min < effective_ceiling
    ):
        effective_ceiling = prior_dp_min

    if verbose:
        print(f"Rounds: {len(rounds)}")
        for i, r in enumerate(rounds[:5]):
            parts = []
            for ln, trips in r.lane_trips.items():
                t = trips[0] if trips else None
                if t:
                    parts.append(f"{ln}:{t.duration}t/{t.units_deposited}u(e={t.energy_delta:+.1f},nodes={len(trips)})")
            print(f"  Round {i}: [{r.start_tick}, {r.end_tick}) {', '.join(parts)}")
        if len(rounds) > 5:
            print(f"  ... and {len(rounds) - 5} more")
        if effective_ceiling < ceiling:
            print(
                f"Round 0 ceiling: {ceiling:.2f}; tightened to {effective_ceiling:.2f} "
                f"by prior dp_min={prior_dp_min:.2f}"
            )
        else:
            print(f"Round 0 ceiling: {ceiling:.2f} (theoretical max for dp_min)")
        print()

    # --- Change 3: Initial supply per node ---
    initial_supply: dict[str, float] = {}
    for node in all_nodes:
        initial_supply[node.node_id] = node.quantity_max
    sorted_nodes = sorted(all_nodes, key=lambda n: n.node_id)
    # Per-node regen info, used to refill supply each round regardless of
    # whether any agent gathers at that node. The real sim's
    # `tick_resources` regens every tick unconditionally; the DP models
    # that as a whole-round bump applied at the start of the round.
    node_regen_info: dict[str, tuple[float, float]] = {
        n.node_id: (n.regen_rate, n.quantity_max) for n in all_nodes
    }

    initial_bufs = (
        episode.subsystems["thermal"].initial_buffer,
        episode.subsystems["power"].initial_buffer,
        episode.subsystems["biofilter"].initial_buffer,
    )

    # Use the static analyzer to pick a priority-ordered list of seed
    # allocations. The analyzer's demand numbers are long-run averages, so
    # we don't treat any seed's schedule as a valid min_buffer. Instead we
    # use the seeds to sort the DP's per-round search order: the DP tries
    # seed-0 first (ceiling the highest-demand lane), seed-1 next, and so
    # on, so a feasible full path is reached quickly and alpha-beta pruning
    # has a real best_overall_min to work with.
    seed_candidates: list[dict[str, int]] = []
    try:
        report = analyze_episode(episode)
        seed_candidates = compute_seed_candidates(episode, report)
    except Exception as ex:  # analyzer failure shouldn't block the DP
        if verbose:
            print(f"  Seed computation failed: {ex}", flush=True)

    prior_len = (
        max(0, len(prior_schedule) - prior_tail_skip)
        if prior_schedule
        else 0
    )

    if verbose:
        for i, seed in enumerate(seed_candidates):
            seed_str = "+".join(
                f"{c}{ln[0].upper()}" for ln, c in seed.items() if c > 0
            )
            print(f"Seed {i} (search prior): {seed_str}")
        if prior_schedule:
            print(
                f"Prior schedule loaded: {len(prior_schedule)} rounds, "
                f"using first {prior_len} as DP seeds (tail skip={prior_tail_skip})"
            )
        print()

    # Cache the raw set of assignments per available-lane set. Sort order
    # is dynamic (depends on current bufs), so we re-sort per dp() call.
    assignment_cache: dict[tuple[str, ...], list[dict[str, int]]] = {}

    buf_max_vec = [buf_max[ln] for ln in LANES]
    seed0 = seed_candidates[0] if seed_candidates else {}

    def _prior_matches(a: dict[str, int], round_idx: int) -> bool:
        if prior_schedule is None or round_idx >= prior_len:
            return False
        prior = prior_schedule[round_idx]
        for ln in LANES:
            if a.get(ln, 0) != prior.get(ln, 0):
                return False
        return a.get("idle", 0) == prior.get("idle", 0)

    def _assign_sort_key(
        a: dict[str, int],
        bufs: tuple[float, float, float],
        round_idx: int,
    ) -> tuple:
        # Primary: exact match with prior schedule (if one is provided).
        # Ties the DP to a known-good prefix for the first N rounds, then
        # falls through to the dynamic sort for later rounds.
        prior_rank = 0 if _prior_matches(a, round_idx) else 1
        # Next: relief-weighted score — how many agents land on the lanes
        # whose buffer has the most room to fill right now.
        relief = sum(
            a.get(LANES[i], 0) * (buf_max_vec[i] - bufs[i])
            for i in range(3)
        )
        active = sum(1 for ln in LANES if a.get(ln, 0) > 0)
        overlap = sum(min(a.get(ln, 0), seed0.get(ln, 0)) for ln in LANES)
        return (prior_rank, -relief, -active, -overlap, a.get("idle", 0))

    def get_assignments_raw(rd: RoundInfo) -> list[dict[str, int]]:
        key = tuple(sorted(ln for ln, trips in rd.lane_trips.items() if trips))
        if key not in assignment_cache:
            available = [ln for ln, trips in rd.lane_trips.items() if trips]
            assignment_cache[key] = generate_assignments(episode.agent_count, available)
        return assignment_cache[key]

    def get_assignments(
        rd: RoundInfo, bufs: tuple[float, float, float], round_idx: int
    ) -> list[dict[str, int]]:
        options = get_assignments_raw(rd)
        return sorted(options, key=lambda a: _assign_sort_key(a, bufs, round_idx))

    memo: dict[DPKey, tuple[float, list[RoundAction]]] = {}
    states_visited = 0
    # Track best complete-path result found so far (for live progress)
    best_overall_min: float = -1e9
    best_overall_actions: list[RoundAction] = []

    # Optional: append a JSONL record every time best_overall_min improves.
    # Keeps prior records intact so a long DP run that dies partway still
    # yields the best schedule(s) it found.
    progress_trace_fh = None
    _dp_start_time = time.time()
    if progress_trace_path is not None:
        progress_trace_fh = progress_trace_path.open("a")

    def _summarize_actions(actions: list[RoundAction], n: int = 3) -> str:
        recent = actions[-n:]
        parts = []
        for a in recent:
            tokens = []
            for ln in LANES:
                c = a.assignment.get(ln, 0)
                if c > 0:
                    tokens.append(f"{c}{ln[0].upper()}")
            idle = a.assignment.get("idle", 0)
            if idle > 0:
                tokens.append(f"{idle}I")
            parts.append("+".join(tokens) if tokens else "-")
        return ",".join(parts)

    def dp(
        round_idx: int,
        bufs: tuple[float, float, float],
        supply: dict[str, float],
        path_min_per_lane: tuple[float, float, float] = (1e9, 1e9, 1e9),
        path_actions: list[RoundAction] | None = None,
    ) -> tuple[float, list[RoundAction]]:
        nonlocal states_visited, best_overall_min, best_overall_actions

        if path_actions is None:
            path_actions = []
        # Update per-lane path minimum buffer with current bufs
        current_path_min_per_lane = (
            min(path_min_per_lane[0], bufs[0]),
            min(path_min_per_lane[1], bufs[1]),
            min(path_min_per_lane[2], bufs[2]),
        )
        current_path_min = min(current_path_min_per_lane)

        # --- Change 1: Alpha-beta pruning ---
        # min_buffer along a path is monotonically non-increasing as more
        # rounds are added (each round can only hold steady or drop). So
        # current_path_min is an upper bound on this path's final min.
        # If we can't beat the best complete path found so far, prune.
        if current_path_min <= best_overall_min:
            return (-1e9, [])

        if not brute_force:
            # Include per-node supply buckets in memo key for correctness.
            # Without this, different supply trajectories collide and produce
            # wrong results.
            supply_keys = tuple(
                int(supply.get(node.node_id, 0.0) / 10.0)
                for node in sorted_nodes
            )
            key = (
                round_idx,
                buf_bucket(bufs[0]),
                buf_bucket(bufs[1]),
                buf_bucket(bufs[2]),
                supply_keys,
            )
            if key in memo:
                return memo[key]

        states_visited += 1
        if states_visited % 100000 == 0:
            best_str = (
                f"{best_overall_min:.2f}" if best_overall_min > -1e8 else "none"
            )
            recent = _summarize_actions(path_actions)
            pm = current_path_min_per_lane
            print(f"    states: {states_visited}, round={round_idx}/{len(rounds)}, "
                  f"bufs=({bufs[0]:.0f},{bufs[1]:.0f},{bufs[2]:.0f}), "
                  f"path_min=T:{pm[0]:.0f}/P:{pm[1]:.0f}/B:{pm[2]:.0f}, "
                  f"recent=[{recent}], "
                  f"best={best_str}", flush=True)

        if round_idx >= len(rounds):
            result_min = min(bufs)
            # The path's full min is the min along the path including final bufs
            full_path_min = min(current_path_min, result_min)
            if full_path_min > best_overall_min:
                best_overall_min = full_path_min
                best_overall_actions = list(path_actions)
                # Optional append-only checkpoint: record every improvement
                # to disk. If the DP gets killed mid-run we still have the
                # best schedule(s) found so far.
                if progress_trace_fh is not None:
                    record = {
                        "timestamp": time.time(),
                        "wall_elapsed_s": time.time() - _dp_start_time,
                        "states_visited": states_visited,
                        "round_reached": round_idx,
                        "best_overall_min": best_overall_min,
                        "rounds": [
                            {
                                "start_tick": rounds[i].start_tick,
                                "end_tick": rounds[i].end_tick,
                                "assignment": dict(act.assignment),
                            }
                            for i, act in enumerate(best_overall_actions)
                        ],
                    }
                    progress_trace_fh.write(json.dumps(record) + "\n")
                    progress_trace_fh.flush()
                # --- Change 2: Early termination at ceiling ---
                # If we've hit the theoretical maximum, no further search
                # can improve. Bail out via exception to skip all the
                # pending recursive calls.
                if best_overall_min >= effective_ceiling - CEILING_EPSILON:
                    raise OptimumFound(best_overall_min, best_overall_actions)
                # Optional: bail out as soon as the very first feasible
                # full path lands. Useful for "is there *any* schedule
                # that works?" queries without paying for tightening.
                if stop_on_first_feasible:
                    raise OptimumFound(best_overall_min, best_overall_actions)
            result = (result_min, [])
            if not brute_force:
                memo[key] = result
            return result

        rd = rounds[round_idx]
        assignments = get_assignments(rd, bufs, round_idx)

        best_min = -1e9
        best_actions: list[RoundAction] = []

        for assignment in assignments:
            # --- Change 3: Supply-aware deposit calculation ---
            # Spread agents across multiple nodes per lane when supply is limited.
            deposits = {ln: 0.0 for ln in LANES}
            # Apply passive regen to every node for the round, capped at
            # quantity_max. This matches the real sim, where nodes regen
            # every tick whether or not an agent is gathering. Gathering
            # then subtracts from the already-regen'd supply.
            new_supply = {
                node_id: min(qmax, supply.get(node_id, 0.0) + regen * rd.duration)
                for node_id, (regen, qmax) in node_regen_info.items()
            }

            for ln in LANES:
                count = assignment.get(ln, 0)
                if count <= 0 or ln not in rd.lane_trips or not rd.lane_trips[ln]:
                    continue

                remaining_agents = count
                for trip in rd.lane_trips[ln]:
                    if remaining_agents <= 0:
                        break

                    raw_per_agent = trip.batch_size * trip.raw_per_gather
                    if raw_per_agent <= 0:
                        continue

                    available_raw = new_supply.get(trip.node_id, 0.0)
                    max_supported = int(available_raw / raw_per_agent) if raw_per_agent > 0 else 0
                    actual = min(remaining_agents, max_supported)
                    if actual <= 0:
                        continue

                    deposits[ln] += actual * trip.units_deposited
                    consumed = actual * raw_per_agent
                    new_supply[trip.node_id] = max(0.0, available_raw - consumed)
                    remaining_agents -= actual

            # Buffer at end of round
            new_bufs = [0.0, 0.0, 0.0]
            for i, ln in enumerate(LANES):
                new_bufs[i] = max(0.0, min(
                    buf_max[ln],
                    bufs[i] + deposits[ln] - rd.total_drain[ln],
                ))

            # Min buffer during round per lane (drain before deposits)
            round_min_per_lane = [
                bufs[i] + rd.min_drain_drop[LANES[i]] for i in range(3)
            ]
            round_min = min(round_min_per_lane)

            # Prune: if any buffer hits 0 during or at end of round, this
            # assignment leads to cascading failure (thermal death kills regen,
            # power death is permanent). Skip it.
            if round_min <= 0.0 or any(b <= 0.0 for b in new_bufs):
                continue

            # Recurse — extend path tracking with this round's action and
            # the worst buffer observed during this round (per lane).
            # Append/pop in place to avoid O(n) list copies per recursion.
            new_path_min_per_lane = (
                min(current_path_min_per_lane[0], round_min_per_lane[0]),
                min(current_path_min_per_lane[1], round_min_per_lane[1]),
                min(current_path_min_per_lane[2], round_min_per_lane[2]),
            )
            path_actions.append(RoundAction(assignment))
            sub_min, sub_actions = dp(
                round_idx + 1,
                (new_bufs[0], new_bufs[1], new_bufs[2]),
                new_supply,
                new_path_min_per_lane,
                path_actions,
            )
            path_actions.pop()
            overall_min = min(round_min, sub_min)

            if overall_min > best_min:
                best_min = overall_min
                best_actions = [RoundAction(assignment)] + sub_actions

        if not brute_force:
            memo[key] = (best_min, best_actions)
        return best_min, best_actions

    if verbose:
        print("Running DP...", flush=True)

    t0 = time.time()
    try:
        best_min, actions = dp(0, initial_bufs, initial_supply)
    except OptimumFound as ex:
        # Early termination — either hit ceiling or stop_on_first_feasible
        if verbose:
            if stop_on_first_feasible and ex.value < effective_ceiling - CEILING_EPSILON:
                print(f"  Early termination: first feasible path found "
                      f"(min_buffer={ex.value:.2f}; ceiling was {ceiling:.2f})", flush=True)
            else:
                print(f"  Early termination: hit ceiling {ceiling:.2f}", flush=True)
        best_min = ex.value
        actions = ex.actions
    finally:
        if progress_trace_fh is not None:
            progress_trace_fh.close()
    dp_time = time.time() - t0

    if verbose:
        print(f"DP complete: {states_visited} states, {dp_time:.1f}s")
        print()

    return best_min, list(zip(rounds, actions))


# ---------------------------------------------------------------------------
# Buffer verification with supply tracking
# ---------------------------------------------------------------------------


def verify_dp_model(
    episode: Episode,
    all_nodes: list[ResourceNode],
    round_actions: list[tuple[RoundInfo, RoundAction]],
    per_round_trace: list[dict] | None = None,
) -> tuple[float, str, int, dict[str, float], bool, dict[str, int], dict[str, float]]:
    """Simulate the DP's own abstraction tick-by-tick. NOT thaw-sim ground truth.

    Models the scheduler exactly as the DP does: deposits applied atomically
    at end of round; passive node regen applied once per round; one trip per
    round per agent; no energy carry-over across rounds; no corruption or
    disaster mid-round effects. Useful for catching DP transition bugs where
    the memoized value disagrees with a direct simulation under the same
    model. It is NOT ground truth for what thaw-sim will do.

    See issues #49/#82 for the fidelity gap and the plan to thread real
    per-trip deposit ticks through LaneTrip.

    If `per_round_trace` is provided, each round appends a dict with the
    round's start/end tick, assignment, deposits, post-round buffers,
    and current per-node supply. Returns a final supply snapshot too.
    """
    horizon = episode.horizon_ticks
    buffers = {ln: episode.subsystems[ln].initial_buffer for ln in LANES}
    buf_max = {ln: episode.subsystems[ln].buffer_max for ln in LANES}

    # Track supply
    supply: dict[str, float] = {}
    for node in all_nodes:
        supply[node.node_id] = node.quantity_max
    # Per-node regen info so passive regen is applied every round.
    node_regen_info: dict[str, tuple[float, float]] = {
        n.node_id: (n.regen_rate, n.quantity_max) for n in all_nodes
    }

    min_buf = min(buffers.values())
    min_lane = min(buffers, key=buffers.get)
    min_tick = 0
    any_depletion = False
    total_deposits: dict[str, int] = {ln: 0 for ln in LANES}

    for rd, action in round_actions:
        # Apply passive regen to every node at round start, capped at
        # quantity_max. The real sim regens unconditionally per tick;
        # we model it as a whole-round bump so the per-round gather
        # accounting can subtract from already-regen'd supply.
        for node_id, (regen, qmax) in node_regen_info.items():
            supply[node_id] = min(qmax, supply.get(node_id, 0.0) + regen * rd.duration)

        # Supply-aware deposits, spread across nodes
        deposits = {ln: 0.0 for ln in LANES}
        for ln in LANES:
            count = action.assignment.get(ln, 0)
            if count <= 0 or ln not in rd.lane_trips or not rd.lane_trips[ln]:
                continue

            remaining = count
            for trip in rd.lane_trips[ln]:
                if remaining <= 0:
                    break
                raw_per_agent = trip.batch_size * trip.raw_per_gather
                if raw_per_agent <= 0:
                    continue
                available_raw = supply.get(trip.node_id, 0.0)
                max_agents = int(available_raw / raw_per_agent) if raw_per_agent > 0 else 0
                actual = min(remaining, max_agents)
                if actual <= 0:
                    continue

                deposits[ln] += actual * trip.units_deposited
                total_deposits[ln] += actual * trip.units_deposited

                consumed = actual * raw_per_agent
                supply[trip.node_id] = max(0.0, available_raw - consumed)
                remaining -= actual

        round_min_buf = min(buffers.values())
        round_min_lane = min(buffers, key=buffers.get)
        round_min_tick = rd.start_tick

        # Tick-by-tick buffer simulation
        for t in range(rd.start_tick, min(rd.end_tick, horizon)):
            dm = drain_multiplier_at_tick(episode, t)
            for ln in LANES:
                if t == rd.end_tick - 1:
                    buffers[ln] = min(buf_max[ln], buffers[ln] + deposits[ln])
                buffers[ln] = max(0.0, buffers[ln] - episode.subsystems[ln].drain_rate * dm)
                if buffers[ln] < round_min_buf:
                    round_min_buf = buffers[ln]
                    round_min_lane = ln
                    round_min_tick = t
                if buffers[ln] < min_buf:
                    min_buf = buffers[ln]
                    min_lane = ln
                    min_tick = t
                if buffers[ln] <= 0.0:
                    any_depletion = True

        if per_round_trace is not None:
            per_round_trace.append({
                "start_tick": rd.start_tick,
                "end_tick": rd.end_tick,
                "assignment": dict(action.assignment),
                "deposits": dict(deposits),
                "post_round_buffers": dict(buffers),
                "round_min_buffer": round_min_buf,
                "round_min_lane": round_min_lane,
                "round_min_tick": round_min_tick,
                "supply": dict(supply),
            })

    return min_buf, min_lane, min_tick, dict(buffers), any_depletion, total_deposits, dict(supply)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Round-based DP schedule optimizer.")
    parser.add_argument("config", type=Path, help="TOML episode config")
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.add_argument("--brute-force", action="store_true",
                        help="Disable memoization (correctness check on small configs)")
    parser.add_argument(
        "--seed-from",
        type=Path,
        default=None,
        help="Path to a schedule JSON (with 'rounds' list of per-round "
             "assignments) to use as a DP search prior.",
    )
    parser.add_argument(
        "--prior-tail-skip",
        type=int,
        default=2,
        help="Number of trailing rounds of the prior schedule to ignore "
             "(they're usually horizon-specific wind-down). Default 2.",
    )
    parser.add_argument(
        "--verify-only",
        type=Path,
        default=None,
        help="Skip the DP search and just simulate the schedule at this "
             "JSON path tick-by-tick. Prints per-round buffer and supply "
             "trace plus final world state.",
    )
    parser.add_argument(
        "--trace-out",
        type=Path,
        default=None,
        help="Write the full per-round trace (buffers, deposits, supply) "
             "as JSON to this path. Works with either --verify-only or a "
             "normal DP run.",
    )
    parser.add_argument(
        "--progress-trace",
        type=Path,
        default=None,
        help="Append a JSONL record each time the DP finds a new "
             "best-overall-min complete path. Lets us recover the best "
             "schedule(s) found so far even if the DP gets killed mid-run.",
    )
    parser.add_argument(
        "--stop-on-first-feasible",
        action="store_true",
        help="Bail out as soon as the DP finds the first feasible "
             "full-horizon path, instead of tightening best_overall_min "
             "toward the ceiling. Returns the first surviving schedule "
             "(min_buffer can be far below ceiling). Useful for fast "
             "'is there any schedule that works?' checks.",
    )
    args = parser.parse_args(argv)

    def _load_schedule_json(path: Path, flag: str) -> dict:
        """Load a schedule JSON and validate that 'rounds' is a list of
        per-round assignment dicts. Fails via parser.error on any issue.
        """
        try:
            with path.open() as f:
                payload = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            parser.error(f"{flag} {path}: cannot load: {e}")
        if not isinstance(payload, dict):
            parser.error(f"{flag} {path}: expected top-level JSON object")
        rounds = payload.get("rounds")
        if rounds is None:
            parser.error(f"{flag} {path}: missing required 'rounds' key")
        if not isinstance(rounds, list):
            parser.error(f"{flag} {path}: 'rounds' must be a list")
        for i, entry in enumerate(rounds):
            if not isinstance(entry, dict):
                parser.error(f"{flag} {path}: rounds[{i}] must be an object")
            if "assignment" not in entry:
                parser.error(
                    f"{flag} {path}: rounds[{i}] missing required 'assignment' key"
                )
            if not isinstance(entry["assignment"], dict):
                parser.error(f"{flag} {path}: rounds[{i}].assignment must be an object")
        return payload

    episode = load_episode(args.config)
    resolved_disasters, _ = resolve_deterministic_disasters(episode)
    all_nodes = expand_resource_instances(episode, resolved_disasters)

    prior_schedule: list[dict[str, int]] | None = None
    prior_dp_min: float | None = None
    if args.seed_from is not None:
        prior_payload = _load_schedule_json(args.seed_from, "--seed-from")
        prior_schedule = [entry["assignment"] for entry in prior_payload["rounds"]]
        raw_prior_min = prior_payload.get("dp_min")
        if isinstance(raw_prior_min, (int, float)) and raw_prior_min > -1e8:
            prior_dp_min = float(raw_prior_min)
        print(
            f"Prior schedule: {args.seed_from} ({len(prior_schedule)} rounds, "
            f"dp_min={prior_dp_min if prior_dp_min is not None else 'unknown'})"
        )

    print(f"Episode: {args.config}")
    print(f"  horizon={episode.horizon_ticks}, agents={episode.agent_count}, "
          f"slots={episode.inventory_slots}, processing={episode.processing_slots}")
    print(f"  buffer resolution: {BUF_STEP} units")
    print()

    if args.verify_only is not None:
        schedule_payload = _load_schedule_json(args.verify_only, "--verify-only")
        schedule_rounds = schedule_payload["rounds"]
        # Rebuild RoundInfos from the episode so per-round trips/drain
        # are consistent with what verify_dp_model expects.
        rounds = build_rounds(episode, all_nodes, resolved_disasters)
        if len(schedule_rounds) != len(rounds):
            print(
                f"warning: schedule has {len(schedule_rounds)} rounds but "
                f"episode resolves to {len(rounds)} rounds; will pair by index"
            )
        round_actions: list[tuple[RoundInfo, RoundAction]] = []
        for i, rd in enumerate(rounds):
            if i < len(schedule_rounds):
                assignment = dict(schedule_rounds[i].get("assignment", {}))
            else:
                assignment = {"idle": episode.agent_count}
            round_actions.append((rd, RoundAction(assignment)))
        dp_min = 0.0  # no DP value when verifying
        print(f"Verify-only mode: loaded {len(schedule_rounds)} rounds from {args.verify_only}")
        print()
    else:
        dp_min, actions = solve(
            episode,
            verbose=args.verbose,
            brute_force=args.brute_force,
            prior_schedule=prior_schedule,
            prior_tail_skip=args.prior_tail_skip,
            prior_dp_min=prior_dp_min,
            progress_trace_path=args.progress_trace,
            stop_on_first_feasible=args.stop_on_first_feasible,
        )
        round_actions = actions

    per_round_trace: list[dict] | None = [] if (args.verbose or args.trace_out or args.verify_only) else None
    min_buf, min_lane, min_tick, finals, depleted, total_deposits, final_supply = verify_dp_model(
        episode, all_nodes, round_actions, per_round_trace=per_round_trace,
    )

    # FEASIBLE only if (a) verify_dp_model didn't see a buffer hit 0, AND
    # (b) we actually found a complete DP path. dp_min == -1e9 sentinel
    # means the DP couldn't construct any path, so verify_dp_model ran on
    # an empty round list and trivially returned no depletion -- not a
    # real feasibility verdict.
    if depleted:
        feasible = "INFEASIBLE"
    elif dp_min < -1e8:
        feasible = "INFEASIBLE (no DP path)"
    else:
        feasible = "FEASIBLE"

    # When the DP found no path, verify_dp_model ran on an empty round
    # list and just echoed the initial buffer values. Don't print those as
    # "verified_min" or "final_buffer" -- they're misleading.
    if dp_min < -1e8:
        print(f"{feasible}  dp_min=NONE  verified_min=NONE (no rounds executed)")
        print()
        print(f"  No DP schedule found. Initial buffers were:")
        for ln in LANES:
            init = episode.subsystems[ln].initial_buffer
            print(f"  {ln:10s}: initial={init:.2f}")
        print()
    else:
        print(f"{feasible}  dp_min={dp_min:.2f}  verified_min={min_buf:.2f} ({min_lane} @ tick {min_tick})")
        print()
        for ln in LANES:
            print(f"  {ln:10s}: deposited={total_deposits[ln]:>5d}, final_buffer={finals[ln]:.2f}")
        print()

    if args.verbose or args.verify_only:
        print("  --- Round-by-Round Trace ---")
        print(
            f"  {'tick range':<16} {'assignment':<28} "
            f"{'buf_T':>6} {'buf_P':>6} {'buf_B':>6} "
            f"{'dep_T':>5} {'dep_P':>5} {'dep_B':>5} "
            f"{'min_buf_in_round':>17}"
        )
        for entry in per_round_trace or []:
            a = entry["assignment"]
            parts = []
            for ln in LANES:
                c = a.get(ln, 0)
                if c > 0:
                    parts.append(f"{c}x{ln[0].upper()}")
            idle = a.get("idle", 0)
            if idle > 0:
                parts.append(f"{idle}xI")
            assign_str = "+".join(parts) if parts else "idle"
            bufs = entry["post_round_buffers"]
            dep = entry["deposits"]
            print(
                f"  [{entry['start_tick']:>6d},{entry['end_tick']:>6d}) "
                f"{assign_str:<28} "
                f"{bufs['thermal']:>6.1f} {bufs['power']:>6.1f} {bufs['biofilter']:>6.1f} "
                f"{int(dep['thermal']):>5d} {int(dep['power']):>5d} {int(dep['biofilter']):>5d} "
                f"{entry['round_min_buffer']:>6.2f}@{entry['round_min_lane']:>9s}@{entry['round_min_tick']:<5d}"
            )
        print()
        print("  --- Final resource node supply ---")
        for node_id, qty in sorted(final_supply.items()):
            print(f"  {node_id}: {qty:.2f}")
        print()

    if args.trace_out is not None:
        payload = {
            "config": str(args.config),
            "horizon": episode.horizon_ticks,
            "agents": episode.agent_count,
            "verdict": "feasible" if not depleted else "infeasible",
            "dp_min": dp_min,
            "verified_min": min_buf,
            "min_buffer_lane": min_lane,
            "min_buffer_tick": min_tick,
            "total_deposits": {ln: int(total_deposits[ln]) for ln in LANES},
            "final_buffers": dict(finals),
            "final_supply": final_supply,
            "rounds": per_round_trace or [],
        }
        with args.trace_out.open("w") as f:
            json.dump(payload, f, indent=2, default=str)
        print(f"Wrote per-round trace to {args.trace_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
