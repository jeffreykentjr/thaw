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
    python tools/dp_schedule_optimizer.py episodes/route_phased.toml
    python tools/dp_schedule_optimizer.py episodes/route_phased.toml -v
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
    ACTION_VISIBILITY_TICKS,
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
    ComboTripParams,
    compute_combo_trip_params_at_tick,
    compute_event_ticks,
    compute_trip_params_at_tick,
    simulate_combo_trip_at_tick,
    simulate_trip_at_tick,
    TripParams,
)


# Prefix used to distinguish combo-trip keys from single-lane keys in
# round assignments. A combo trip key looks like "combo:biofilter+thermal"
# (alphabetized lane names) so that two combos covering the same lane set
# always hash to the same string.
COMBO_KEY_PREFIX = "combo:"


def make_combo_key(lanes: tuple[str, ...]) -> str:
    """Canonical combo key: alphabetized lane names joined with '+',
    prefixed with 'combo:'.
    """
    return COMBO_KEY_PREFIX + "+".join(sorted(set(lanes)))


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
    travel_out = (
        math.ceil(params.one_way_distance / params.movement_speed)
        + ACTION_VISIBILITY_TICKS
        if params.one_way_distance > 0 else 0
    )
    gather = (params.gather_duration + ACTION_VISIBILITY_TICKS) * batch_size
    travel_back = (
        math.ceil(params.return_distance / params.movement_speed)
        + ACTION_VISIBILITY_TICKS
        if params.return_distance > 0 else 0
    )
    process_deposit = (
        params.process_duration
        + ACTION_VISIBILITY_TICKS
        + DEPOSIT_DURATION_TICKS
        + ACTION_VISIBILITY_TICKS
    ) * batch_size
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

            regen_ticks = (
                params.process_duration
                + ACTION_VISIBILITY_TICKS
                + DEPOSIT_DURATION_TICKS
                + ACTION_VISIBILITY_TICKS
            ) * batch_size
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
                        regen_ticks_r = (
                            params.process_duration
                            + ACTION_VISIBILITY_TICKS
                            + DEPOSIT_DURATION_TICKS
                            + ACTION_VISIBILITY_TICKS
                        ) * effective_batch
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
# Combo trips: single dispatch, multiple resource types in one zone
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ComboTrip:
    """A combo trip is one agent dispatching to a single zone, gathering
    K different resource types in declared order, returning, and depositing
    all of them. Tied to specific node_ids so the DP can subtract supply
    from each node and add deposits to each lane independently.
    """
    key: str                                 # canonical combo key
    lanes: tuple[str, ...]                   # parallel to node_ids
    node_ids: tuple[str, ...]
    batches: tuple[int, ...]                 # batch_size per resource
    duration: int
    units_deposited: dict[str, int]          # lane -> units this trip yields
    raws_per_agent: dict[str, float]         # node_id -> raw consumed per agent
    energy_delta: float                      # regen - cost over the trip


def _enumerate_batch_splits(
    num_resources: int,
    inventory_slots: int,
) -> list[tuple[int, ...]]:
    """All (b_0, b_1, ..., b_{K-1}) with b_i >= 1 and sum(b_i) <= inventory_slots."""
    splits: list[tuple[int, ...]] = []
    # Each batch must be at least 1 (otherwise the resource isn't gathered;
    # use a single-lane trip for that case).
    if num_resources < 2 or inventory_slots < num_resources:
        return splits
    for combo in itertools.product(
        *[range(1, inventory_slots - num_resources + 2) for _ in range(num_resources)]
    ):
        if sum(combo) <= inventory_slots:
            splits.append(combo)
    return splits


def compute_combo_trips(
    episode: Episode,
    all_nodes: list[ResourceNode],
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> dict[str, list[ComboTrip]]:
    """Build combo trip candidates per (alphabetized) combo key at a given tick.

    Process:
      1. Group resource nodes by zone_id.
      2. For each zone with >= 2 distinct lanes represented, enumerate
         non-empty subsets of lanes (size >= 2) and for each subset enumerate
         valid batch splits.
      3. For each (zone, lane subset, batch split), build ComboTripParams and
         simulate the trip. Skip if energy-infeasible or zero deposits.
      4. Sort candidates per combo key by total-units-per-tick.
    """
    candidates: dict[str, list[ComboTrip]] = {}

    # Group nodes by zone.
    nodes_by_zone: dict[int, list[ResourceNode]] = {}
    for node in all_nodes:
        lane = str(LANE_MAP.get(node.resource_type, {}).get("lane", ""))
        if not lane:
            continue
        nodes_by_zone.setdefault(node.zone_id, []).append(node)

    for zone_id, zone_nodes in nodes_by_zone.items():
        # Pick the best (highest yield) node per lane in this zone so combo
        # candidates only consider the strongest representative per lane.
        # Multiple nodes of the same lane in one zone become parallel
        # single-lane candidates upstream; the combo concept is "do K lanes
        # in one trip", not "drain two thermal nodes in one trip".
        best_per_lane: dict[str, ResourceNode] = {}
        for n in zone_nodes:
            lane = str(LANE_MAP[n.resource_type]["lane"])
            cur = best_per_lane.get(lane)
            if cur is None:
                best_per_lane[lane] = n
                continue
            # Prefer higher quality * yield_factor; fall back to higher
            # quantity_max as a tiebreaker.
            yf = float(LANE_MAP[n.resource_type]["yield_factor"])
            cur_yf = float(LANE_MAP[cur.resource_type]["yield_factor"])
            score_n = n.quality * yf
            score_c = cur.quality * cur_yf
            if score_n > score_c or (
                abs(score_n - score_c) < 1e-9 and n.quantity_max > cur.quantity_max
            ):
                best_per_lane[lane] = n

        if len(best_per_lane) < 2:
            continue

        # Enumerate lane subsets of size >= 2 in canonical (alphabetized) order.
        sorted_lanes = sorted(best_per_lane.keys())
        for subset_size in range(2, len(sorted_lanes) + 1):
            for subset in itertools.combinations(sorted_lanes, subset_size):
                subset_nodes = [best_per_lane[ln] for ln in subset]
                params = compute_combo_trip_params_at_tick(
                    episode, subset_nodes, tick, resolved_disasters,
                )
                if params is None:
                    continue
                key = make_combo_key(params.lanes)

                # Enumerate batch splits.
                splits = _enumerate_batch_splits(
                    len(subset_nodes), episode.inventory_slots,
                )
                for batches in splits:
                    # Energy check: travel + sum(gather + process) costs.
                    travel_cost = (
                        params.base_move_cost
                        * (params.one_way_distance + params.return_distance)
                        * params.terrain_cost
                    )
                    gather_cost_total = sum(
                        params.gather_energy_costs[i] * batches[i]
                        for i in range(len(batches))
                    )
                    process_cost_total = sum(
                        params.process_energy_costs[i] * batches[i]
                        for i in range(len(batches))
                    )
                    total_use = travel_cost + gather_cost_total + process_cost_total
                    if total_use > params.max_energy:
                        continue

                    # Regen during process+deposit phases (sim regens at outpost).
                    regen_ticks = sum(
                        (
                            params.process_durations[i]
                            + ACTION_VISIBILITY_TICKS
                            + DEPOSIT_DURATION_TICKS
                            + ACTION_VISIBILITY_TICKS
                        )
                        * batches[i]
                        for i in range(len(batches))
                    )
                    total_regen = params.energy_regen_rate * regen_ticks
                    energy_delta = total_regen - total_use

                    result = simulate_combo_trip_at_tick(
                        params, batches, episode.max_energy, 0, tick, None,
                    )
                    total_units = sum(result.units_deposited_per_lane.values())
                    if total_units == 0:
                        continue

                    duration = result.total_ticks
                    if energy_delta < 0 and params.energy_regen_rate > 0:
                        idle_ticks = math.ceil(
                            abs(energy_delta) / params.energy_regen_rate
                        )
                        duration += idle_ticks

                    raws_per_agent = {
                        params.node_ids[i]: params.raws_per_gather[i] * batches[i]
                        for i in range(len(batches))
                    }

                    trip = ComboTrip(
                        key=key,
                        lanes=params.lanes,
                        node_ids=params.node_ids,
                        batches=batches,
                        duration=duration,
                        units_deposited=dict(result.units_deposited_per_lane),
                        raws_per_agent=raws_per_agent,
                        energy_delta=energy_delta,
                    )
                    candidates.setdefault(key, []).append(trip)

    # Sort each combo key's candidates by total-units / duration (best first).
    for key in candidates:
        candidates[key].sort(
            key=lambda t: sum(t.units_deposited.values()) / t.duration,
            reverse=True,
        )

    return candidates


# ---------------------------------------------------------------------------
# Round construction
# ---------------------------------------------------------------------------


@dataclass
class RoundInfo:
    """A specific round instance with its timing and drain accounting.

    Unlike the pre-Option-2 model where rounds were precomputed once at
    fixed cadence by `build_rounds()`, RoundInfos are now constructed
    dynamically inside `solve()`/`verify_dp_model()` once an assignment
    has been chosen: `end_tick = start_tick + actual_duration_of_longest_assigned_trip`.
    Short-trip rounds stay short, long-trip rounds extend just for that
    one round, so DP drain accounting matches the trips actually executed.
    """
    start_tick: int
    end_tick: int
    duration: int
    lane_trips: dict[str, list[LaneTrip]]  # lane -> sorted candidates (best first)
    combo_trips: dict[str, list[ComboTrip]]  # combo_key -> sorted candidates
    total_drain: dict[str, float]
    min_drain_drop: dict[str, float]
    # Maximum trip duration the DP allowed for this round. Trips longer
    # than this were excluded from spillover, so actual_dur <= tier_cap.
    # `None` means unbounded (Option-2 behavior — equivalent to picking
    # the largest tier the candidates expose).
    tier_cap: int | None = None

    def assignment_options(self) -> list[str]:
        """Available assignment keys for this round (lane keys + combo keys + idle).
        Stable order so the DP traverses combinations deterministically.
        """
        opts = sorted(self.lane_trips.keys()) + sorted(self.combo_trips.keys())
        return opts + ["idle"]


@dataclass
class RoundCandidates:
    """Trip candidates available at a given start tick.

    A pure function of (episode, tick, thaw state). The DP visits the
    same start-tick from many paths during search, so callers memoize
    these lookups.
    """
    lane_trips: dict[str, list[LaneTrip]]
    combo_trips: dict[str, list[ComboTrip]]
    tick: int


# Default round duration when an assignment routes no agents to any lane.
# Matches the pre-Option-2 fallback in `build_rounds` for ticks that had
# no candidates available.
IDLE_ROUND_DURATION = 500


def compute_candidates_at_tick(
    episode: Episode,
    all_nodes: list[ResourceNode],
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> RoundCandidates:
    """Build the per-tick lane and combo trip candidate lists.

    Used by `solve()` and `verify_dp_model()` once per visited start
    tick. The returned object is safe to share across DP paths since
    candidates depend only on tick + thaw state, not on the path taken.
    """
    lane_trips = compute_lane_trips(episode, all_nodes, tick, resolved_disasters)
    combos = compute_combo_trips(episode, all_nodes, tick, resolved_disasters)
    return RoundCandidates(lane_trips=lane_trips, combo_trips=combos, tick=tick)


def compute_round_drain(
    episode: Episode,
    start_tick: int,
    duration: int,
    horizon: int,
) -> tuple[dict[str, float], dict[str, float]]:
    """Total drain and min-drain-drop over [start_tick, start_tick+duration).

    Honors `drain_multiplier_at_tick` so disaster surges and drain
    schedules are reflected. Returns (total_drain, min_drain_drop) per
    lane. min_drain_drop is the worst (most negative) cumulative drain
    seen during the interval; since drain is non-negative every tick,
    that point is the end of the window, so min_drain_drop = -total_drain.

    `solve()` precomputes a cumulative-drain table for the whole horizon
    so its inner loop avoids O(duration) work per call. This standalone
    function is for callers that don't have that table (e.g.
    `verify_dp_model`, `load_schedule_from_json`).
    """
    total_drain: dict[str, float] = {ln: 0.0 for ln in LANES}
    end_tick = min(start_tick + duration, horizon)
    for t in range(start_tick, end_tick):
        dm = drain_multiplier_at_tick(episode, t)
        for ln in LANES:
            total_drain[ln] += episode.subsystems[ln].drain_rate * dm
    min_drop: dict[str, float] = {ln: -total_drain[ln] for ln in LANES}
    return total_drain, min_drop


def estimate_round_duration(
    assignment: dict[str, int],
    lane_trips: dict[str, list[LaneTrip]],
    combo_trips: dict[str, list[ComboTrip]],
) -> int:
    """Best-trip-based pre-estimate of round duration.

    Used to size regen for spillover supply. Spillover may push the
    actually-used trip durations longer than this estimate; the spillover
    walk reports the true `actual_dur` afterwards.
    """
    durs: list[int] = []
    for ln in LANES:
        if assignment.get(ln, 0) > 0 and ln in lane_trips and lane_trips[ln]:
            durs.append(lane_trips[ln][0].duration)
    for k, c in assignment.items():
        if not k.startswith(COMBO_KEY_PREFIX) or c <= 0:
            continue
        if k in combo_trips and combo_trips[k]:
            durs.append(combo_trips[k][0].duration)
    if not durs:
        return IDLE_ROUND_DURATION
    return max(durs)


def compute_tier_caps(
    cands: RoundCandidates,
    max_tiers: int = 4,
    bucket_tolerance: int = 50,
) -> list[int]:
    """Distinct trip-duration tiers available at this tick.

    Sorts unique trip durations across all lane and combo candidates,
    collapses clusters within `bucket_tolerance` ticks (each cluster is
    represented by its largest member, so all trips in the cluster
    satisfy `duration <= cap`), and sub-samples evenly if more than
    `max_tiers` survive. Returns the sorted ascending list of caps the
    DP should consider this round.

    Empty candidates -> `[IDLE_ROUND_DURATION]` so an all-idle round can
    still be enumerated with a sensible duration.
    """
    durs: set[int] = set()
    for trips in cands.lane_trips.values():
        for t in trips:
            durs.add(t.duration)
    for trips in cands.combo_trips.values():
        for t in trips:
            durs.add(t.duration)
    if not durs:
        return [IDLE_ROUND_DURATION]

    sorted_durs = sorted(durs)
    # Cluster within tolerance: each cluster is represented by its max
    # duration, so trips at any duration in the cluster are <= cap.
    deduped: list[int] = []
    for d in sorted_durs:
        if not deduped or d - deduped[-1] >= bucket_tolerance:
            deduped.append(d)
        else:
            deduped[-1] = d
    if len(deduped) <= max_tiers:
        return deduped
    # Sub-sample evenly to keep search space bounded.
    step = (len(deduped) - 1) / (max_tiers - 1)
    return [deduped[round(i * step)] for i in range(max_tiers)]


def filter_candidates_by_cap(
    cands: RoundCandidates, tier_cap: int,
) -> RoundCandidates:
    """Tier-filtered candidates: only trips with duration <= tier_cap.

    Empty lane/combo entries are dropped so `get_assignments_raw` doesn't
    generate impossible assignments at this tier (and so `assignment_cache`
    in `solve()` keys on the actually-available lanes).
    """
    lane_trips = {
        ln: [t for t in trips if t.duration <= tier_cap]
        for ln, trips in cands.lane_trips.items()
    }
    lane_trips = {ln: trips for ln, trips in lane_trips.items() if trips}
    combo_trips = {
        ck: [t for t in trips if t.duration <= tier_cap]
        for ck, trips in cands.combo_trips.items()
    }
    combo_trips = {ck: trips for ck, trips in combo_trips.items() if trips}
    return RoundCandidates(
        lane_trips=lane_trips, combo_trips=combo_trips, tick=cands.tick,
    )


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
    progress_trace_path: Path | None = None,
    stop_on_first_feasible: bool = False,
) -> tuple[float, list[tuple[RoundInfo, RoundAction]]]:
    resolved_disasters, _ = resolve_deterministic_disasters(episode)
    all_nodes = expand_resource_instances(episode, resolved_disasters)
    buf_max = {ln: episode.subsystems[ln].buffer_max for ln in LANES}
    horizon = episode.horizon_ticks

    # Per-tick candidate cache: same start tick is visited from many DP
    # paths during search; lane/combo candidates are a deterministic
    # function of (episode, tick), so we cache them.
    candidates_cache: dict[int, RoundCandidates] = {}

    def get_candidates(t: int) -> RoundCandidates:
        if t not in candidates_cache:
            candidates_cache[t] = compute_candidates_at_tick(
                episode, all_nodes, t, resolved_disasters,
            )
        return candidates_cache[t]

    # Precompute cumulative drain per lane per tick so any window
    # [start, start+dur) is an O(1) prefix-sum lookup. Memoizing
    # `compute_round_drain(start, dur)` is too coarse: with variable
    # durations the DP visits many distinct (start, dur) pairs and
    # each cache miss is O(dur) ticks. Prefix sums make the inner
    # loop O(LANES) per call.
    cum_drain: dict[str, list[float]] = {ln: [0.0] * (horizon + 1) for ln in LANES}
    cum_min_drop: dict[str, list[float]] = {ln: [0.0] * (horizon + 1) for ln in LANES}
    # Worst (most negative) cumulative position per lane over [0, t].
    # The min-drop over [start, start+dur) is computed below as
    # min_over_window - cum_drain_at_start, since cum_min_drop[t]
    # tracks the worst point on the path from tick 0.
    for t in range(horizon):
        dm = drain_multiplier_at_tick(episode, t)
        for ln in LANES:
            drain = episode.subsystems[ln].drain_rate * dm
            cum_drain[ln][t + 1] = cum_drain[ln][t] + drain
            cum_min_drop[ln][t + 1] = min(
                cum_min_drop[ln][t], -cum_drain[ln][t + 1],
            )

    drain_cache: dict[
        tuple[int, int], tuple[dict[str, float], dict[str, float]]
    ] = {}

    def get_drain(start_t: int, dur: int) -> tuple[dict[str, float], dict[str, float]]:
        end_t = min(start_t + dur, horizon)
        cache_key = (start_t, end_t)
        cached = drain_cache.get(cache_key)
        if cached is not None:
            return cached
        total_drain: dict[str, float] = {}
        for ln in LANES:
            total_drain[ln] = cum_drain[ln][end_t] - cum_drain[ln][start_t]
        # cum_drain is monotonically non-decreasing (drain >= 0), so the
        # min cumulative position during the window is at end_t and equals
        # -total_drain.
        min_drop: dict[str, float] = {ln: -total_drain[ln] for ln in LANES}
        drain_cache[cache_key] = (total_drain, min_drop)
        return total_drain, min_drop

    # Sound objective upper bound.  A previous implementation subtracted the
    # drain of one guessed round-0 duration and called that a ceiling.  The DP
    # can choose a shorter first round, so schedules could exceed that value;
    # using it for early termination mislabeled a partial search as optimal.
    # No schedule can have a minimum buffer above its smallest initial buffer.
    # This bound is deliberately conservative so "ceiling_reached" is a proof;
    # normal exhaustive solves finish by exhausting the search.
    cands0 = get_candidates(0)
    ceiling = min(
        episode.subsystems[ln].initial_buffer for ln in LANES
    )
    effective_ceiling = ceiling

    if verbose:
        parts = []
        for ln, trips in cands0.lane_trips.items():
            t = trips[0] if trips else None
            if t:
                parts.append(f"{ln}:{t.duration}t/{t.units_deposited}u(e={t.energy_delta:+.1f},nodes={len(trips)})")
        for ck, ctrips in cands0.combo_trips.items():
            ct = ctrips[0] if ctrips else None
            if ct:
                units_total = sum(ct.units_deposited.values())
                parts.append(
                    f"{ck}:{ct.duration}t/{units_total}u(e={ct.energy_delta:+.1f},candidates={len(ctrips)})"
                )
        print(f"Tick 0 candidates: {', '.join(parts)}")
        print(f"Horizon: {horizon} ticks (variable round duration)")
        print(f"Objective upper bound: {ceiling:.2f} (initial minimum buffer)")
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
    # Cache key is (lane_keys_tuple, combo_keys_tuple) so rounds with
    # different combo availability don't share assignment lists.
    assignment_cache: dict[
        tuple[tuple[str, ...], tuple[str, ...]],
        list[dict[str, int]],
    ] = {}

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

    def get_assignments_raw(cands: RoundCandidates) -> list[dict[str, int]]:
        # Cache key includes both lane and combo options so ticks with
        # different available combos don't share assignment lists.
        lane_key = tuple(sorted(ln for ln, trips in cands.lane_trips.items() if trips))
        combo_key = tuple(sorted(ck for ck, ts in cands.combo_trips.items() if ts))
        cache_key = (lane_key, combo_key)
        if cache_key not in assignment_cache:
            available = [
                ln for ln, trips in cands.lane_trips.items() if trips
            ] + [
                ck for ck, ts in cands.combo_trips.items() if ts
            ]
            assignment_cache[cache_key] = generate_assignments(
                episode.agent_count, available,
            )
        return assignment_cache[cache_key]

    def _supply_caps(
        cands: RoundCandidates, round_start_supply: dict[str, float]
    ) -> dict[str, int]:
        """Per-assignment-key max agent count given current supply.

        For a single-lane key: greedy spillover sum over node candidates.
        For a combo key: sum over combo-trip candidates of min(per-node cap).
        Conservative against shared-node interference (e.g. zone 1 xeno used
        by both `biofilter` single-trip and `combo:biofilter+thermal` in the
        same round): each key's cap is computed as if it owned the node's
        supply, so the filter never wrongly excludes a viable assignment;
        consumption-time falloff still handles cross-key starvation.
        """
        caps: dict[str, int] = {}
        for ln, trips in cands.lane_trips.items():
            total = 0
            for trip in trips:
                raw_per_agent = trip.batch_size * trip.raw_per_gather
                if raw_per_agent <= 0:
                    continue
                total += int(round_start_supply.get(trip.node_id, 0.0) // raw_per_agent)
            caps[ln] = total
        for combo_key, ctrips in cands.combo_trips.items():
            total = 0
            for combo_trip in ctrips:
                per_node: list[int] = []
                for nid in combo_trip.node_ids:
                    raw = combo_trip.raws_per_agent[nid]
                    if raw <= 0:
                        continue
                    per_node.append(int(round_start_supply.get(nid, 0.0) // raw))
                if per_node:
                    total += min(per_node)
            caps[combo_key] = total
        return caps

    def get_assignments(
        cands: RoundCandidates,
        bufs: tuple[float, float, float],
        round_idx: int,
        round_start_supply: dict[str, float] | None = None,
    ) -> list[dict[str, int]]:
        options = get_assignments_raw(cands)
        if round_start_supply is not None:
            caps = _supply_caps(cands, round_start_supply)
            # Drop assignments routing more agents to a key than supply supports.
            # Idle is unbounded.
            options = [
                a for a in options
                if all(
                    a.get(k, 0) <= caps.get(k, 0)
                    for k in caps
                )
            ]
        return sorted(options, key=lambda a: _assign_sort_key(a, bufs, round_idx))

    memo: dict[DPKey, tuple[float, list[tuple[RoundInfo, RoundAction]]]] = {}
    states_visited = 0
    # Track best complete-path result found so far (for live progress)
    best_overall_min: float = -1e9
    best_overall_actions: list[tuple[RoundInfo, RoundAction]] = []

    # Optional: append a JSONL record every time best_overall_min improves.
    # Keeps prior records intact so a long DP run that dies partway still
    # yields the best schedule(s) it found.
    progress_trace_fh = None
    _dp_start_time = time.time()
    if progress_trace_path is not None:
        progress_trace_fh = progress_trace_path.open("a")

    def _summarize_actions(
        actions: list[tuple[RoundInfo, RoundAction]], n: int = 3,
    ) -> str:
        recent = actions[-n:]
        parts = []
        for _rd, a in recent:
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
        tick: int,
        bufs: tuple[float, float, float],
        supply: dict[str, float],
        round_idx: int = 0,
        path_min_per_lane: tuple[float, float, float] = (1e9, 1e9, 1e9),
        path_actions: list[tuple[RoundInfo, RoundAction]] | None = None,
    ) -> tuple[float, list[tuple[RoundInfo, RoundAction]]]:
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

        key = None
        if not brute_force:
            # Memo keyed on EXACT tick (not bucketed): the cached suffix
            # contains RoundInfos with absolute start_ticks, so a hit at
            # a different tick would return a schedule whose timing is
            # inconsistent with the current state. Buf and supply are
            # still bucketed (approximate) like the pre-Option-2 model.
            supply_keys = tuple(
                int(supply.get(node.node_id, 0.0) / 10.0)
                for node in sorted_nodes
            )
            key = (
                tick,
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
            pct = int(100 * tick / horizon) if horizon > 0 else 0
            print(f"    states: {states_visited}, tick={tick}/{horizon} ({pct}%), "
                  f"bufs=({bufs[0]:.0f},{bufs[1]:.0f},{bufs[2]:.0f}), "
                  f"path_min=T:{pm[0]:.0f}/P:{pm[1]:.0f}/B:{pm[2]:.0f}, "
                  f"recent=[{recent}], "
                  f"best={best_str}", flush=True)

        if tick >= horizon:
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
                        "round_reached": len(best_overall_actions),
                        "best_overall_min": best_overall_min,
                        "rounds": [
                            {
                                "start_tick": rd.start_tick,
                                "end_tick": rd.end_tick,
                                "tier_cap": rd.tier_cap,
                                "assignment": dict(act.assignment),
                            }
                            for rd, act in best_overall_actions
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
            result: tuple[float, list[tuple[RoundInfo, RoundAction]]] = (result_min, [])
            if not brute_force and key is not None:
                memo[key] = result
            return result

        cands = get_candidates(tick)
        tier_caps = compute_tier_caps(cands)

        best_min = -1e9
        best_actions: list[tuple[RoundInfo, RoundAction]] = []

        # Iterate tiers shortest first: short, predictable rounds get
        # explored before long high-yield ones, so a feasible
        # tier-bounded path can be found quickly and alpha-beta pruning
        # can cut later (longer-tier) branches that can't beat it.
        for tier_cap in tier_caps:
            tier_cap_clipped = min(tier_cap, horizon - tick)
            if tier_cap_clipped <= 0:
                continue
            tier_cands = filter_candidates_by_cap(cands, tier_cap)
            # Pre-regen supply for this tier. `regen_est_dur` is the max
            # of best-trip durations across active lanes/combos in this
            # tier, clipped at the tier cap. KNOWN OPTIMISTIC BIAS: the
            # eventual `actual_dur` (max of trips spillover actually
            # picks) can be shorter than `regen_est_dur` when the chosen
            # assignment doesn't activate the longest-best-trip lane,
            # which credits supply for ticks the round didn't occupy.
            # For typical regen rates (~0.001-0.005/tick) and tier
            # spreads (~500 ticks), the over-credit is well under one
            # raw_per_agent so the supply-cap filter rarely lets a
            # bogus assignment through. `verify_dp_model` uses the same
            # formula so dp_min and verified_min agree internally.
            # A clean fix would be a two-pass spillover (estimate ->
            # actual_dur -> recompute supply -> redo spillover); the
            # extra walk per assignment branch isn't justified by the
            # measured fidelity gap (route_interconnected: sim min 47.4
            # vs DP plan 46.39, within 1 unit). Tracked as a follow-up.
            regen_est_dur = IDLE_ROUND_DURATION
            tier_durs: list[int] = [
                t[0].duration for t in tier_cands.lane_trips.values() if t
            ]
            tier_durs += [
                c[0].duration for c in tier_cands.combo_trips.values() if c
            ]
            if tier_durs:
                regen_est_dur = max(tier_durs)
            regen_est_dur = min(regen_est_dur, tier_cap_clipped)
            round_start_supply = {
                node_id: min(qmax, supply.get(node_id, 0.0) + regen * regen_est_dur)
                for node_id, (regen, qmax) in node_regen_info.items()
            }
            assignments = get_assignments(
                tier_cands, bufs, round_idx, round_start_supply,
            )

            for assignment in assignments:
                # Supply-aware deposit calculation, restricted to this
                # tier's trip pool.
                deposits = {ln: 0.0 for ln in LANES}
                new_supply = dict(round_start_supply)
                durs_used: list[int] = []

                for ln in LANES:
                    count = assignment.get(ln, 0)
                    if count <= 0 or ln not in tier_cands.lane_trips or not tier_cands.lane_trips[ln]:
                        continue

                    remaining_agents = count
                    for trip in tier_cands.lane_trips[ln]:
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
                        durs_used.append(trip.duration)

                # Combo trips: agent must find supply at all source nodes,
                # consumes from each, and deposits to each lane.
                for combo_key, count in assignment.items():
                    if not combo_key.startswith(COMBO_KEY_PREFIX) or count <= 0:
                        continue
                    if combo_key not in tier_cands.combo_trips or not tier_cands.combo_trips[combo_key]:
                        continue

                    remaining_agents = count
                    for combo_trip in tier_cands.combo_trips[combo_key]:
                        if remaining_agents <= 0:
                            break
                        per_node_caps: list[int] = []
                        for nid in combo_trip.node_ids:
                            raw = combo_trip.raws_per_agent[nid]
                            if raw <= 0:
                                continue
                            avail = new_supply.get(nid, 0.0)
                            per_node_caps.append(int(avail // raw))
                        if not per_node_caps:
                            continue
                        max_supported = min(per_node_caps)
                        actual = min(remaining_agents, max_supported)
                        if actual <= 0:
                            continue
                        for ln, units in combo_trip.units_deposited.items():
                            deposits[ln] += actual * units
                        for nid in combo_trip.node_ids:
                            raw = combo_trip.raws_per_agent[nid]
                            avail = new_supply.get(nid, 0.0)
                            new_supply[nid] = max(0.0, avail - actual * raw)
                        remaining_agents -= actual
                        durs_used.append(combo_trip.duration)

                # Round duration = longest trip actually picked by
                # spillover, bounded by the tier cap.
                actual_dur = max(durs_used) if durs_used else IDLE_ROUND_DURATION
                actual_dur = min(actual_dur, tier_cap_clipped)
                if actual_dur <= 0:
                    continue

                total_drain, min_drain_drop = get_drain(tick, actual_dur)

                new_bufs = [0.0, 0.0, 0.0]
                for i, ln in enumerate(LANES):
                    new_bufs[i] = max(0.0, min(
                        buf_max[ln],
                        bufs[i] + deposits[ln] - total_drain[ln],
                    ))

                round_min_per_lane = [
                    bufs[i] + min_drain_drop[LANES[i]] for i in range(3)
                ]
                round_min = min(round_min_per_lane)

                if round_min <= 0.0 or any(b <= 0.0 for b in new_bufs):
                    continue

                # Build a RoundInfo for path tracking. Use the tier-filtered
                # candidate dicts so verify_dp_model and the replay agent
                # see exactly the trips this round was allowed to dispatch.
                rd = RoundInfo(
                    start_tick=tick,
                    end_tick=tick + actual_dur,
                    duration=actual_dur,
                    lane_trips=tier_cands.lane_trips,
                    combo_trips=tier_cands.combo_trips,
                    total_drain=total_drain,
                    min_drain_drop=min_drain_drop,
                    tier_cap=tier_cap,
                )

                new_path_min_per_lane = (
                    min(current_path_min_per_lane[0], round_min_per_lane[0]),
                    min(current_path_min_per_lane[1], round_min_per_lane[1]),
                    min(current_path_min_per_lane[2], round_min_per_lane[2]),
                )
                action = RoundAction(assignment)
                path_actions.append((rd, action))
                sub_min, sub_actions = dp(
                    tick + actual_dur,
                    (new_bufs[0], new_bufs[1], new_bufs[2]),
                    new_supply,
                    round_idx + 1,
                    new_path_min_per_lane,
                    path_actions,
                )
                path_actions.pop()
                overall_min = min(round_min, sub_min)

                if overall_min > best_min:
                    best_min = overall_min
                    best_actions = [(rd, action)] + sub_actions

        if not brute_force and key is not None:
            memo[key] = (best_min, best_actions)
        return best_min, best_actions

    if verbose:
        print("Running DP...", flush=True)

    t0 = time.time()
    stop_reason = "search_exhausted"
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
        stop_reason = (
            "first_feasible"
            if stop_on_first_feasible
            and ex.value < effective_ceiling - CEILING_EPSILON
            else "objective_ceiling"
        )
    finally:
        if progress_trace_fh is not None:
            progress_trace_fh.close()
    dp_time = time.time() - t0
    solve.last_metadata = {
        "solver_mode": (
            "first_feasible" if stop_on_first_feasible else "exhaustive_max_min"
        ),
        "objective": "maximize_minimum_subsystem_buffer",
        "objective_ceiling": float(effective_ceiling),
        "objective_upper_bound": float(effective_ceiling),
        "optimality_status": (
            "feasibility_witness"
            if stop_on_first_feasible else
            "ceiling_reached"
            if stop_reason == "objective_ceiling" else
            "search_complete"
        ),
        "stop_reason": stop_reason,
        "states_visited": int(states_visited),
        "solve_wall_seconds": float(dp_time),
    }

    if verbose:
        print(f"DP complete: {states_visited} states, {dp_time:.1f}s")
        print()

    return best_min, actions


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

    Round durations are variable: each `RoundInfo`'s start_tick/end_tick
    span the longest trip the assignment actually picks (Option 2 from
    issue #136). So drain over [start_tick, end_tick) and the regen bump
    `regen * rd.duration` reflect the chosen trip rather than a fixed
    cadence.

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
        #
        # Match `solve()`: bump by `regen * regen_est_dur` where
        # `regen_est_dur = min(max(tier_best_trip_durations), tier_cap)`.
        # `rd.lane_trips`/`rd.combo_trips` are already tier-filtered (solve
        # stores the tier-filtered candidates on the RoundInfo), so the
        # `all_best_durs` max is the in-tier maximum. Clamp to `rd.tier_cap`
        # if set, else `rd.duration` (Option-2 fallback for legacy
        # schedules without a recorded tier_cap).
        all_best_durs: list[int] = [
            t[0].duration for t in rd.lane_trips.values() if t
        ] + [
            c[0].duration for c in rd.combo_trips.values() if c
        ]
        regen_est_dur = max(all_best_durs) if all_best_durs else IDLE_ROUND_DURATION
        cap_for_regen = rd.tier_cap if rd.tier_cap is not None else rd.duration
        regen_est_dur = min(regen_est_dur, cap_for_regen)
        for node_id, (regen, qmax) in node_regen_info.items():
            supply[node_id] = min(
                qmax, supply.get(node_id, 0.0) + regen * regen_est_dur,
            )

        # Track per-trip node assignments (one row per (lane/combo key,
        # node_id(s), agent_count) spill). Recorded here so per_round_trace
        # can expose exactly which nodes each agent targets -- the DP's
        # assignment dict alone (e.g. "thermal": 2) doesn't specify whether
        # both agents go to zone 2 or one spills to zone 1 when zone 2 is
        # short on supply. Consumers like dp_replay_agent read this to
        # skip re-deriving the greedy locally.
        trip_dispatches: list[dict] = []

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

                trip_dispatches.append({
                    "kind": "lane",
                    "lane": ln,
                    "node_id": trip.node_id,
                    "batch_size": trip.batch_size,
                    "agents": actual,
                    "units_deposited_per_agent": trip.units_deposited,
                    "raw_per_agent": raw_per_agent,
                })

                consumed = actual * raw_per_agent
                supply[trip.node_id] = max(0.0, available_raw - consumed)
                remaining -= actual

        # Combo trips: same greedy semantics as solve(). Agents must find
        # supply at all source nodes; deposits flow to each lane.
        for combo_key, count in action.assignment.items():
            if not combo_key.startswith(COMBO_KEY_PREFIX) or count <= 0:
                continue
            if combo_key not in rd.combo_trips or not rd.combo_trips[combo_key]:
                continue
            remaining = count
            for combo_trip in rd.combo_trips[combo_key]:
                if remaining <= 0:
                    break
                per_node_caps: list[int] = []
                for nid in combo_trip.node_ids:
                    raw = combo_trip.raws_per_agent[nid]
                    if raw <= 0:
                        continue
                    avail = supply.get(nid, 0.0)
                    per_node_caps.append(int(avail // raw))
                if not per_node_caps:
                    continue
                max_supported = min(per_node_caps)
                actual = min(remaining, max_supported)
                if actual <= 0:
                    continue
                for ln, units in combo_trip.units_deposited.items():
                    deposits[ln] += actual * units
                    total_deposits[ln] += actual * units
                trip_dispatches.append({
                    "kind": "combo",
                    "combo_key": combo_key,
                    "lanes": list(combo_trip.lanes),
                    "node_ids": list(combo_trip.node_ids),
                    "batches": list(combo_trip.batches),
                    "agents": actual,
                    "units_deposited_per_agent": dict(combo_trip.units_deposited),
                    "raws_per_agent": dict(combo_trip.raws_per_agent),
                })
                for nid in combo_trip.node_ids:
                    raw = combo_trip.raws_per_agent[nid]
                    avail = supply.get(nid, 0.0)
                    supply[nid] = max(0.0, avail - actual * raw)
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
                "tier_cap": rd.tier_cap,
                "assignment": dict(action.assignment),
                "trip_dispatches": trip_dispatches,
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
        solve_metadata = {
            "solver_mode": "verify_only",
            "objective": None,
            "objective_ceiling": None,
            "objective_upper_bound": None,
            "optimality_status": "not_applicable",
            "stop_reason": "verify_only",
            "states_visited": 0,
            "solve_wall_seconds": 0.0,
        }
        schedule_payload = _load_schedule_json(args.verify_only, "--verify-only")
        schedule_rounds = schedule_payload["rounds"]
        # With variable per-round durations (Option 2), each JSON round's
        # start_tick/end_tick is authoritative. Walk the JSON in order,
        # compute candidates at each start_tick, and rebuild the
        # RoundInfo with the JSON's end_tick and tier_cap (if recorded).
        # Tier-bounded candidates ensure verify spillover matches whatever
        # cap the DP committed to.
        horizon = episode.horizon_ticks
        round_actions: list[tuple[RoundInfo, RoundAction]] = []
        for i, entry in enumerate(schedule_rounds):
            start_tick = int(entry.get("start_tick", 0))
            end_tick = int(entry.get("end_tick", start_tick))
            duration = max(0, end_tick - start_tick)
            assignment = dict(entry.get("assignment", {}))
            tier_cap_raw = entry.get("tier_cap")
            tier_cap = int(tier_cap_raw) if tier_cap_raw is not None else None
            cands = compute_candidates_at_tick(
                episode, all_nodes, start_tick, resolved_disasters,
            )
            if tier_cap is not None:
                cands = filter_candidates_by_cap(cands, tier_cap)
            total_drain, min_drain_drop = compute_round_drain(
                episode, start_tick, duration, horizon,
            )
            rd = RoundInfo(
                start_tick=start_tick,
                end_tick=end_tick,
                duration=duration,
                lane_trips=cands.lane_trips,
                combo_trips=cands.combo_trips,
                total_drain=total_drain,
                min_drain_drop=min_drain_drop,
                tier_cap=tier_cap,
            )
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
            progress_trace_path=args.progress_trace,
            stop_on_first_feasible=args.stop_on_first_feasible,
        )
        solve_metadata = dict(solve.last_metadata)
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
            # Combo trips: render as "{count}xC[T+B]" (initials of constituent lanes).
            for key in sorted(a.keys()):
                if not key.startswith(COMBO_KEY_PREFIX):
                    continue
                c = a.get(key, 0)
                if c <= 0:
                    continue
                lane_initials = "+".join(
                    ln[0].upper() for ln in key[len(COMBO_KEY_PREFIX):].split("+")
                )
                parts.append(f"{c}xC[{lane_initials}]")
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
            **solve_metadata,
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
