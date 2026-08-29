#!/usr/bin/env python3
"""
Feasibility-analysis library + standalone analyzer for Thaw episodes.

Primarily used as a library by `tools/dp_schedule_optimizer.py` (which imports
`compute_trip_params_at_tick`, `simulate_trip_at_tick`, `worst_case_terrain_cost`,
etc.). Also exposes a standalone CLI that runs a three-layer continuous-fractional
feasibility analysis:
  Layer 1: Time-aware tick-level trip simulation per resource candidate
  Layer 2: Interval-based agent allocation across lanes
  Layer 3: Buffer trajectory verification with worst-case deposit phasing

Usage:
    python tools/feasibility_functions.py analyze episodes/route_phased.toml
    python tools/feasibility_functions.py analyze episodes/ --json-out report.json
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from config_feasibility import (
    ACTION_VISIBILITY_TICKS,
    DEPOSIT_DURATION_TICKS,
    GATHER_AMOUNT,
    LANE_MAP,
    LANE_TO_RESOURCE_TYPE,
    LANES,
    Episode,
    ResolvedDisaster,
    ResourceNode,
    Subsystem,
    build_event_ticks,
    drain_multiplier_at_tick,
    expand_resource_instances,
    load_episode,
    optimistic_processed_supply_upper,
    resolve_deterministic_disasters,
    resolve_inputs,
    resource_access_window,
    rust_round,
    shortest_path_distance,
    subsystem_buffer_depletion_tick,
    terrain_at_tick,
    terrain_energy_multiplier,
    thaw_level_after_ticks,
    ticks_to_reach_thaw,
)


# Public surface imported by tools/dp_schedule_optimizer.py, tests, and any
# downstream consumers. TripParams field order and names are part of the
# contract -- reordering or renaming silently miscompiles callers that
# construct TripParams positionally or by keyword.
__all__ = [
    "TripParams",
    "TripResult",
    "ComboTripParams",
    "ComboTripResult",
    "compute_event_ticks",
    "compute_trip_params_at_tick",
    "compute_combo_trip_params_at_tick",
    "simulate_trip_at_tick",
    "simulate_combo_trip_at_tick",
    "analyze_episode_dp",
    "DPFeasibilityReport",
    "LaneDetail",
    "IntervalAllocation",
    "BufferTrajectory",
    "TrajectoryResult",
    "build_lane_throughput",
    "allocate_agents_per_interval",
    "verify_buffer_trajectories",
    "LANES",
]


EXHAUSTION_RECOVERY_FRACTION = 0.2

# Sim constants from simulation.rs
SUBSYSTEM_HEALTH_DEGRADE_RATE = 1.0 / 60.0


# ---------------------------------------------------------------------------
# Layer 1: Time-aware trip simulation
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TripParams:
    """Trip parameters computed for a specific departure context."""
    one_way_distance: float
    return_distance: float
    movement_speed: float
    base_move_cost: float
    terrain_cost: float
    gather_duration: int
    gather_energy_cost: float
    process_duration: int
    process_energy_cost: float
    energy_regen_rate: float
    max_energy: float
    recovery_threshold: float
    inventory_slots: int
    yield_per_gather: int
    # Access window end tick -- gathering must complete before this tick.
    # tick_resources checks Accessible on the completion tick, not the start tick.
    access_end_tick: int | None


@dataclass
class TripResult:
    batch_size: int
    recharge_ticks: int
    total_ticks: int
    units_deposited: int
    energy_start: float
    energy_end: float
    throughput: float
    aborted: bool
    abort_reason: str | None
    # Absolute ticks at which deposits land in the buffer (for Layer 3).
    deposit_ticks: list[int]
    deposit_amount_per: int


def worst_case_terrain_cost(
    episode: Episode,
    destination_zone_id: int,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> float:
    """Worst-case terrain energy multiplier along the energy-optimal
    outpost-to-destination path, sampling both zones visited AND routes
    traversed. Path selection is shared with shortest_path_distance so
    both functions agree on which route the agent takes.
    """
    if destination_zone_id == episode.outpost_zone_id:
        return terrain_energy_multiplier(
            terrain_at_tick(episode, episode.outpost_zone_id, tick, resolved_disasters)
        )

    # Use the same Dijkstra that shortest_path_distance uses so both functions
    # agree on the chosen path. Report the worst terrain multiplier on that path.
    from config_feasibility import _shortest_path_dijkstra, route_terrain_at_tick

    result = _shortest_path_dijkstra(
        episode, destination_zone_id, tick, resolved_disasters
    )
    if result is None:
        # Path doesn't exist; return a baseline multiplier so callers that
        # check reachability elsewhere don't misinterpret.
        return 1.0
    _physical, _energy, path_zones, path_routes = result

    worst = 1.0
    for zid in path_zones:
        worst = max(
            worst,
            terrain_energy_multiplier(
                terrain_at_tick(episode, zid, tick, resolved_disasters)
            ),
        )
    for rid in path_routes:
        worst = max(
            worst,
            terrain_energy_multiplier(
                route_terrain_at_tick(episode, rid, tick, resolved_disasters)
            ),
        )
    return worst


def compute_trip_params_at_tick(
    episode: Episode,
    node: ResourceNode,
    departure_tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> TripParams | None:
    """Build trip parameters for a specific departure tick, or None if infeasible."""
    access_start, access_end = resource_access_window(episode, node, resolved_disasters)
    if access_start is None:
        return None
    if departure_tick < access_start:
        return None
    if access_end is not None and departure_tick >= access_end:
        return None

    path_dist = shortest_path_distance(
        episode, node.zone_id, departure_tick, resolved_disasters,
    )
    if path_dist is None:
        return None

    # Under the point-zones model: agent travels outpost-center -> target-center,
    # arrives exactly at the resource node (all resources are at zone centers),
    # so there's no gather_range "slack" on the outbound leg. Return leg is
    # the same distance back to outpost center.
    one_way = path_dist
    return_dist = path_dist

    # ISSUE-014: Use worst-case terrain cost across all zones on the route,
    # not just the destination zone.
    t_cost = worst_case_terrain_cost(
        episode, node.zone_id, departure_tick, resolved_disasters,
    )

    yield_factor = float(LANE_MAP[node.resource_type]["yield_factor"])
    raw_gather = min(GATHER_AMOUNT, max(node.quantity_max, 0.0))
    # Yield chain must match sim: ceil(take_amount) -> round(quantity * quality * yield_factor)
    yield_per_gather = max(1, rust_round(raw_gather * node.quality * yield_factor))

    return TripParams(
        one_way_distance=one_way,
        return_distance=return_dist,
        movement_speed=float(episode.params["movement_speed"]),
        base_move_cost=float(episode.params["base_move_cost"]),
        terrain_cost=t_cost,
        gather_duration=int(episode.params["gather_duration"]),
        gather_energy_cost=float(episode.params["base_gather_cost"]) * node.harvest_noise,
        process_duration=int(episode.params["process_duration"]),
        process_energy_cost=float(episode.params["base_process_cost"]),
        energy_regen_rate=episode.energy_regen_rate,
        max_energy=episode.max_energy,
        recovery_threshold=episode.max_energy * EXHAUSTION_RECOVERY_FRACTION,
        inventory_slots=episode.inventory_slots,
        yield_per_gather=yield_per_gather,
        access_end_tick=access_end,
    )


def simulate_trip_at_tick(
    params: TripParams,
    batch_size: int,
    start_energy: float,
    recharge_ticks: int,
    departure_tick: int,
    thermal_depletion_tick: float | None,
) -> TripResult:
    """Tick-level simulation of a single gather trip starting at departure_tick.

    Models the sim's exact mechanics:
    - Movement: base_move_cost * move_dist * terrain_cost per tick
    - Gather energy: base_gather_cost * harvest_noise, once on completion
    - Process energy: base_process_cost, once on completion
    - Energy regen: energy_regen_rate per tick, only at outpost, only if thermal operational
    - Exhaustion: onset at energy <= 0, recovery at energy > max * 0.2 (strict >)
    - Exhausted agents cannot gather or process, can move at half speed and deposit
    - Ordering: tick_base (drain) runs before tick_energy (regen) per the sim's
      `.after(tick_base)` constraint on tick_energy, so if thermal depletes on
      tick T the agent does NOT get regen on tick T.
    """
    energy = start_energy
    exhausted = energy <= 0.0
    tick = 0  # relative tick within the trip
    units_deposited = 0
    gathers_completed = 0
    deposit_ticks: list[int] = []

    def abs_tick() -> int:
        return departure_tick + tick

    def thermal_ok() -> bool:
        if thermal_depletion_tick is None:
            return True
        return float(abs_tick()) < thermal_depletion_tick - 1e-9

    def try_regen() -> None:
        nonlocal energy, exhausted
        if thermal_ok():
            energy = min(params.max_energy, energy + params.energy_regen_rate)
        if exhausted and energy > params.recovery_threshold:
            exhausted = False

    def traverse(distance: float) -> None:
        """Walk `distance` units, one tick per step, charging energy and
        flipping exhausted as it drains. Mutates energy / exhausted / tick.
        """
        nonlocal energy, exhausted, tick
        remaining = distance
        while remaining > 1e-9:
            speed = params.movement_speed * (0.5 if exhausted else 1.0)
            move_dist = min(speed, remaining)
            cost = params.base_move_cost * move_dist * params.terrain_cost
            energy = max(0.0, energy - cost)
            if energy <= 0.0:
                exhausted = True
            remaining -= move_dist
            tick += 1

    # Phase 1: Recharge at outpost
    for _ in range(recharge_ticks):
        try_regen()
        tick += 1

    # Phase 2: Travel to resource zone
    traverse(params.one_way_distance)
    tick += ACTION_VISIBILITY_TICKS

    # Phase 3: Gather N times
    # Correctness trap #6: tick_resources checks Accessible on each tick.
    # If access_end_tick is set, gathering must complete before that tick.
    for gather_idx in range(batch_size):
        if exhausted:
            break
        # Check if the gather would complete after access window closes.
        gather_completion_tick = abs_tick() + params.gather_duration
        if params.access_end_tick is not None and gather_completion_tick > params.access_end_tick:
            break
        for _ in range(params.gather_duration):
            tick += 1
        # Energy cost charged on gather completion (sim line 1172)
        energy = max(0.0, energy - params.gather_energy_cost)
        if energy <= 0.0:
            exhausted = True
        gathers_completed += 1
        tick += ACTION_VISIBILITY_TICKS

    if gathers_completed == 0:
        # Must return empty-handed
        traverse(params.return_distance)
        for _ in range(ACTION_VISIBILITY_TICKS):
            try_regen()
            tick += 1
        return TripResult(
            batch_size=batch_size,
            recharge_ticks=recharge_ticks,
            total_ticks=tick,
            units_deposited=0,
            energy_start=start_energy,
            energy_end=energy,
            throughput=0.0,
            aborted=True,
            abort_reason="no gathers completed",
            deposit_ticks=[],
            deposit_amount_per=params.yield_per_gather,
        )

    # Phase 4: Travel back to outpost
    traverse(params.return_distance)
    for _ in range(ACTION_VISIBILITY_TICKS):
        try_regen()
        tick += 1

    # Phase 5: Process and deposit each gathered slot
    for slot_idx in range(gathers_completed):
        # Wait for exhaustion recovery before processing
        while exhausted:
            try_regen()
            tick += 1

        # Process: regen each tick (at outpost), cost on completion
        for _ in range(params.process_duration):
            try_regen()
            tick += 1
        # Process energy cost charged on completion (sim line 2560)
        energy = max(0.0, energy - params.process_energy_cost)
        if energy <= 0.0:
            exhausted = True
        for _ in range(ACTION_VISIBILITY_TICKS):
            try_regen()
            tick += 1

        # Deposit: regen each tick, no energy cost
        # Sim: deposit can happen even while exhausted (no exhaustion check)
        for _ in range(DEPOSIT_DURATION_TICKS):
            try_regen()
            tick += 1
        for _ in range(ACTION_VISIBILITY_TICKS):
            try_regen()
            tick += 1
        units_deposited += params.yield_per_gather
        deposit_ticks.append(abs_tick())

    throughput = units_deposited / tick if tick > 0 else 0.0
    aborted = gathers_completed < batch_size

    return TripResult(
        batch_size=batch_size,
        recharge_ticks=recharge_ticks,
        total_ticks=tick,
        units_deposited=units_deposited,
        energy_start=start_energy,
        energy_end=energy,
        throughput=throughput,
        aborted=aborted,
        abort_reason=(
            f"only gathered {gathers_completed}/{batch_size}"
            if aborted else None
        ),
        deposit_ticks=deposit_ticks,
        deposit_amount_per=params.yield_per_gather,
    )


# ---------------------------------------------------------------------------
# Layer 1.5: Combo trips (single dispatch, multiple resource types in one zone)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ComboTripParams:
    """Single dispatch to one zone, gathering K different resource types.

    Travel/terrain/movement are shared across the resources (same zone). The
    per-resource fields are parallel tuples ordered the same way the agent
    will gather them: index i refers to the i-th resource in the combo.
    """
    one_way_distance: float
    return_distance: float
    movement_speed: float
    base_move_cost: float
    terrain_cost: float
    energy_regen_rate: float
    max_energy: float
    recovery_threshold: float
    inventory_slots: int
    # Combo runs only as long as ALL constituent nodes remain accessible.
    access_end_tick: int | None
    # Per-resource parallel tuples (length K = number of resources):
    lanes: tuple[str, ...]
    node_ids: tuple[str, ...]
    gather_durations: tuple[int, ...]
    gather_energy_costs: tuple[float, ...]
    process_durations: tuple[int, ...]
    process_energy_costs: tuple[float, ...]
    yields_per_gather: tuple[int, ...]
    raws_per_gather: tuple[float, ...]


@dataclass
class ComboTripResult:
    batches: tuple[int, ...]                     # batch_size per resource
    recharge_ticks: int
    total_ticks: int
    units_deposited_per_lane: dict[str, int]     # lane -> units
    raw_consumed_per_node: dict[str, float]      # node_id -> raw consumed
    energy_start: float
    energy_end: float
    aborted: bool
    abort_reason: str | None
    # Absolute deposit ticks per lane, in dispatch order. List of (lane, tick).
    deposit_events: list[tuple[str, int]]


def compute_combo_trip_params_at_tick(
    episode: Episode,
    nodes_in_zone: list[ResourceNode],
    departure_tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> ComboTripParams | None:
    """Build a ComboTripParams for a list of resource nodes that all live in
    the same zone (one node per lane). Returns None if any node is inaccessible
    or the zone has no traversable path from outpost.
    """
    if len(nodes_in_zone) < 2:
        return None
    zone_ids = {n.zone_id for n in nodes_in_zone}
    if len(zone_ids) != 1:
        # Multi-zone combos are out of scope.
        return None

    target_zone_id = next(iter(zone_ids))

    # All nodes must have an open access window covering departure_tick.
    access_ends: list[int | None] = []
    for node in nodes_in_zone:
        access_start, access_end = resource_access_window(
            episode, node, resolved_disasters
        )
        if access_start is None:
            return None
        if departure_tick < access_start:
            return None
        if access_end is not None and departure_tick >= access_end:
            return None
        access_ends.append(access_end)
    # Combo's access window closes at the first node to close.
    finite_ends = [e for e in access_ends if e is not None]
    combo_access_end: int | None = min(finite_ends) if finite_ends else None

    path_dist = shortest_path_distance(
        episode, target_zone_id, departure_tick, resolved_disasters,
    )
    if path_dist is None:
        return None

    t_cost = worst_case_terrain_cost(
        episode, target_zone_id, departure_tick, resolved_disasters,
    )

    base_gather_cost = float(episode.params["base_gather_cost"])
    gather_duration = int(episode.params["gather_duration"])
    process_duration = int(episode.params["process_duration"])
    process_energy_cost = float(episode.params["base_process_cost"])

    lanes: list[str] = []
    node_ids: list[str] = []
    gather_durations: list[int] = []
    gather_energy_costs: list[float] = []
    process_durations: list[int] = []
    process_energy_costs: list[float] = []
    yields_per_gather: list[int] = []
    raws_per_gather: list[float] = []

    for node in nodes_in_zone:
        lane = str(LANE_MAP.get(node.resource_type, {}).get("lane", ""))
        if not lane:
            return None
        yield_factor = float(LANE_MAP[node.resource_type]["yield_factor"])
        raw_gather = min(GATHER_AMOUNT, max(node.quantity_max, 0.0))
        yield_per_gather = max(1, rust_round(raw_gather * node.quality * yield_factor))
        lanes.append(lane)
        node_ids.append(node.node_id)
        gather_durations.append(gather_duration)
        gather_energy_costs.append(base_gather_cost * node.harvest_noise)
        process_durations.append(process_duration)
        process_energy_costs.append(process_energy_cost)
        yields_per_gather.append(yield_per_gather)
        raws_per_gather.append(raw_gather)

    return ComboTripParams(
        one_way_distance=path_dist,
        return_distance=path_dist,
        movement_speed=float(episode.params["movement_speed"]),
        base_move_cost=float(episode.params["base_move_cost"]),
        terrain_cost=t_cost,
        energy_regen_rate=episode.energy_regen_rate,
        max_energy=episode.max_energy,
        recovery_threshold=episode.max_energy * EXHAUSTION_RECOVERY_FRACTION,
        inventory_slots=episode.inventory_slots,
        access_end_tick=combo_access_end,
        lanes=tuple(lanes),
        node_ids=tuple(node_ids),
        gather_durations=tuple(gather_durations),
        gather_energy_costs=tuple(gather_energy_costs),
        process_durations=tuple(process_durations),
        process_energy_costs=tuple(process_energy_costs),
        yields_per_gather=tuple(yields_per_gather),
        raws_per_gather=tuple(raws_per_gather),
    )


def simulate_combo_trip_at_tick(
    params: ComboTripParams,
    batches: tuple[int, ...],
    start_energy: float,
    recharge_ticks: int,
    departure_tick: int,
    thermal_depletion_tick: float | None,
) -> ComboTripResult:
    """Tick-level simulation of a combo trip. Mirrors simulate_trip_at_tick but
    iterates per-resource gather and process phases in declared order.

    `batches[i]` is the number of times the agent gathers resource i. The total
    must satisfy sum(batches) <= params.inventory_slots (caller's responsibility).
    """
    assert len(batches) == len(params.lanes)
    energy = start_energy
    exhausted = energy <= 0.0
    tick = 0
    units_deposited_per_lane: dict[str, int] = {ln: 0 for ln in params.lanes}
    raw_consumed_per_node: dict[str, float] = {nid: 0.0 for nid in params.node_ids}
    gathers_completed = [0 for _ in params.lanes]
    deposit_events: list[tuple[str, int]] = []

    def abs_tick() -> int:
        return departure_tick + tick

    def thermal_ok() -> bool:
        if thermal_depletion_tick is None:
            return True
        return float(abs_tick()) < thermal_depletion_tick - 1e-9

    def try_regen() -> None:
        nonlocal energy, exhausted
        if thermal_ok():
            energy = min(params.max_energy, energy + params.energy_regen_rate)
        if exhausted and energy > params.recovery_threshold:
            exhausted = False

    def traverse(distance: float) -> None:
        nonlocal energy, exhausted, tick
        remaining = distance
        while remaining > 1e-9:
            speed = params.movement_speed * (0.5 if exhausted else 1.0)
            move_dist = min(speed, remaining)
            cost = params.base_move_cost * move_dist * params.terrain_cost
            energy = max(0.0, energy - cost)
            if energy <= 0.0:
                exhausted = True
            remaining -= move_dist
            tick += 1

    # Phase 1: Recharge at outpost
    for _ in range(recharge_ticks):
        try_regen()
        tick += 1

    # Phase 2: Travel to the zone
    traverse(params.one_way_distance)
    tick += ACTION_VISIBILITY_TICKS

    # Phase 3: Gather each resource in declared order. The combo aborts early
    # if exhausted or if the access window closes before a gather completes.
    aborted = False
    abort_reason: str | None = None
    for i, batch in enumerate(batches):
        if exhausted or aborted:
            break
        for _ in range(batch):
            if exhausted:
                break
            gather_completion_tick = abs_tick() + params.gather_durations[i]
            if (
                params.access_end_tick is not None
                and gather_completion_tick > params.access_end_tick
            ):
                aborted = True
                abort_reason = f"access window closed during {params.lanes[i]} gather"
                break
            for _ in range(params.gather_durations[i]):
                tick += 1
            energy = max(0.0, energy - params.gather_energy_costs[i])
            if energy <= 0.0:
                exhausted = True
            gathers_completed[i] += 1
            raw_consumed_per_node[params.node_ids[i]] += params.raws_per_gather[i]
            tick += ACTION_VISIBILITY_TICKS

    if all(g == 0 for g in gathers_completed):
        # Empty-handed return.
        traverse(params.return_distance)
        for _ in range(ACTION_VISIBILITY_TICKS):
            try_regen()
            tick += 1
        return ComboTripResult(
            batches=batches,
            recharge_ticks=recharge_ticks,
            total_ticks=tick,
            units_deposited_per_lane=units_deposited_per_lane,
            raw_consumed_per_node=raw_consumed_per_node,
            energy_start=start_energy,
            energy_end=energy,
            aborted=True,
            abort_reason=abort_reason or "no gathers completed",
            deposit_events=[],
        )

    # Phase 4: Travel back to outpost
    traverse(params.return_distance)
    for _ in range(ACTION_VISIBILITY_TICKS):
        try_regen()
        tick += 1

    # Phase 5: Process and deposit each gathered resource in declared order.
    for i, completed in enumerate(gathers_completed):
        if completed <= 0:
            continue
        for _ in range(completed):
            while exhausted:
                try_regen()
                tick += 1
            for _ in range(params.process_durations[i]):
                try_regen()
                tick += 1
            energy = max(0.0, energy - params.process_energy_costs[i])
            if energy <= 0.0:
                exhausted = True
            for _ in range(ACTION_VISIBILITY_TICKS):
                try_regen()
                tick += 1
            for _ in range(DEPOSIT_DURATION_TICKS):
                try_regen()
                tick += 1
            for _ in range(ACTION_VISIBILITY_TICKS):
                try_regen()
                tick += 1
            units_deposited_per_lane[params.lanes[i]] += params.yields_per_gather[i]
            deposit_events.append((params.lanes[i], abs_tick()))

    aborted_overall = aborted or any(
        gathers_completed[i] < batches[i] for i in range(len(batches))
    )

    return ComboTripResult(
        batches=batches,
        recharge_ticks=recharge_ticks,
        total_ticks=tick,
        units_deposited_per_lane=units_deposited_per_lane,
        raw_consumed_per_node=raw_consumed_per_node,
        energy_start=start_energy,
        energy_end=energy,
        aborted=aborted_overall,
        abort_reason=(
            abort_reason
            if abort_reason
            else (
                "partial gathers"
                if aborted_overall
                else None
            )
        ),
        deposit_events=deposit_events,
    )


def _min_viable_recharge(
    params: TripParams,
    batch_size: int,
    start_energy: float,
    departure_tick: int,
    thermal_depletion_tick: float | None,
    max_recharge: int,
) -> TripResult | None:
    """Binary search for the minimum recharge that produces a non-aborted trip.

    Throughput decreases monotonically with recharge (more idle time), so the
    minimum viable recharge gives the best throughput for a given batch size.
    """
    # Quick check: does recharge=0 already work?
    result = simulate_trip_at_tick(
        params, batch_size, start_energy, 0,
        departure_tick, thermal_depletion_tick,
    )
    if result.units_deposited > 0 and not result.aborted:
        return result

    # Quick check: does max_recharge work at all?
    result_max = simulate_trip_at_tick(
        params, batch_size, start_energy, max_recharge,
        departure_tick, thermal_depletion_tick,
    )
    if result_max.units_deposited == 0:
        # Even full recharge can't make this batch size work.
        # Return the recharge=0 result if it produced anything.
        return result if result.units_deposited > 0 else None

    if not result_max.aborted:
        # Viable somewhere in [0, max_recharge]. Binary search for minimum.
        lo, hi = 0, max_recharge
        while lo < hi:
            mid = (lo + hi) // 2
            mid_result = simulate_trip_at_tick(
                params, batch_size, start_energy, mid,
                departure_tick, thermal_depletion_tick,
            )
            if mid_result.units_deposited > 0 and not mid_result.aborted:
                hi = mid
            else:
                lo = mid + 1
        return simulate_trip_at_tick(
            params, batch_size, start_energy, lo,
            departure_tick, thermal_depletion_tick,
        )

    # max_recharge produced units but was aborted (partial batch).
    # Return whatever recharge=0 gave us, or the max if 0 gave nothing.
    return result if result.units_deposited > 0 else result_max


def find_best_trip(
    params: TripParams,
    start_energy: float,
    departure_tick: int,
    thermal_depletion_tick: float | None,
) -> TripResult | None:
    """Find the (batch_size, recharge) combo that maximizes throughput."""
    # Max useful recharge: ticks to fully recharge from 0 to max_energy.
    # If a full recharge doesn't make the trip viable, nothing will.
    if params.energy_regen_rate > 0:
        max_recharge = int(math.ceil(params.max_energy / params.energy_regen_rate))
    else:
        max_recharge = 0

    best: TripResult | None = None
    for batch_size in range(1, params.inventory_slots + 1):
        result = _min_viable_recharge(
            params, batch_size, start_energy,
            departure_tick, thermal_depletion_tick, max_recharge,
        )
        if result is None or result.units_deposited == 0:
            continue
        if best is None or result.throughput > best.throughput:
            best = result
    return best


# ---------------------------------------------------------------------------
# Layer 1 continued: Per-lane throughput tables (Step 3)
# ---------------------------------------------------------------------------


@dataclass
class ThroughputEntry:
    """Throughput for a single candidate in a single interval."""
    interval_start: int
    interval_end: int
    node_id: str
    throughput_per_agent: float  # units/tick for one dedicated agent
    best_batch_size: int
    trip_ticks: int
    yield_per_gather: int
    supply_upper: float = 0.0  # max processed units extractable from this node over horizon
    processing_fraction: float = 0.0  # fraction of trip spent processing (for slot contention)


@dataclass
class LaneThroughput:
    """Best available throughput for a lane across all intervals."""
    lane: str
    entries: list[ThroughputEntry]
    candidates_considered: int


def steady_state_energy(params: TripParams, initial_energy: float, batch_size: int) -> float:
    """Compute the energy an agent starts a trip with after reaching steady state.

    After the first trip from initial_energy, the agent ends at some level.
    Subsequent trips start from that level. The energy delta per trip is constant
    (same cost, same regen), so the steady state is just initial + one delta,
    clamped to [0, max].

    Cost per trip:
      travel = base_move_cost * (one_way + return) * terrain_cost
      gather = N * base_gather_cost * harvest_noise
      process = N * base_process_cost
    Regen per trip (at outpost during process + deposit):
      regen = N * (process + visibility + deposit + visibility) * regen_rate
    """
    travel_cost = params.base_move_cost * (
        params.one_way_distance + params.return_distance
    ) * params.terrain_cost
    gather_cost = batch_size * params.gather_energy_cost
    process_cost = batch_size * params.process_energy_cost
    total_cost = travel_cost + gather_cost + process_cost

    outpost_ticks = batch_size * (
        params.process_duration
        + ACTION_VISIBILITY_TICKS
        + DEPOSIT_DURATION_TICKS
        + ACTION_VISIBILITY_TICKS
    )
    total_regen = outpost_ticks * params.energy_regen_rate

    net = total_regen - total_cost
    return max(0.0, min(params.max_energy, initial_energy + net))


def build_candidate_throughput(
    episode: Episode,
    node: ResourceNode,
    event_ticks: list[int],
    resolved_disasters: list[ResolvedDisaster],
    thermal_depletion_tick: float | None,
) -> list[ThroughputEntry]:
    """Compute throughput entries for one candidate across all intervals."""
    # Compute the total extractable processed units from this node over the
    # horizon. If an agent's cumulative demand exceeds this, the node depletes.
    supply = optimistic_processed_supply_upper(
        episode, node, resolved_disasters, episode.horizon_ticks,
    )

    entries: list[ThroughputEntry] = []
    for start, end in zip(event_ticks, event_ticks[1:]):
        if end <= start:
            continue
        params = compute_trip_params_at_tick(episode, node, start, resolved_disasters)
        if params is None:
            entries.append(ThroughputEntry(
                interval_start=start,
                interval_end=end,
                node_id=node.node_id,
                throughput_per_agent=0.0,
                best_batch_size=0,
                trip_ticks=0,
                yield_per_gather=0,
            ))
            continue
        # Compute steady-state start energy analytically. The energy delta
        # per trip is constant, so one application of the delta gives us
        # the energy level for all subsequent trips.
        ss_energy = steady_state_energy(
            params, episode.initial_energy, params.inventory_slots,
        )
        trip = find_best_trip(params, ss_energy, start, thermal_depletion_tick)
        if trip is None or trip.units_deposited == 0:
            entries.append(ThroughputEntry(
                interval_start=start,
                interval_end=end,
                node_id=node.node_id,
                throughput_per_agent=0.0,
                best_batch_size=0,
                trip_ticks=0,
                yield_per_gather=params.yield_per_gather,
            ))
            continue

        # Processing fraction: what share of trip time is spent occupying
        # a processing slot. Used for ISSUE-009 slot contention check.
        proc_frac = (
            trip.batch_size * params.process_duration / trip.total_ticks
            if trip.total_ticks > 0 else 0.0
        )

        entries.append(ThroughputEntry(
            interval_start=start,
            interval_end=end,
            node_id=node.node_id,
            throughput_per_agent=trip.throughput,
            best_batch_size=trip.batch_size,
            trip_ticks=trip.total_ticks,
            yield_per_gather=trip.deposit_amount_per,
            supply_upper=supply,
            processing_fraction=proc_frac,
        ))
    return entries


def build_lane_throughput(
    episode: Episode,
    lane: str,
    all_nodes: list[ResourceNode],
    event_ticks: list[int],
    resolved_disasters: list[ResolvedDisaster],
    thermal_depletion_tick: float | None,
) -> LaneThroughput:
    """For a lane, pick the best candidate per interval, respecting supply limits.

    Tracks cumulative supply consumed from each candidate. When the best
    candidate's supply is exhausted, falls back to the next-best candidate.
    This models resource depletion (ISSUE-008).
    """
    candidates = [
        n for n in all_nodes
        if str(LANE_MAP.get(n.resource_type, {}).get("lane", "")) == lane
    ]
    if not candidates:
        return LaneThroughput(
            lane=lane,
            entries=[
                ThroughputEntry(s, e, "", 0.0, 0, 0, 0)
                for s, e in zip(event_ticks, event_ticks[1:])
                if e > s
            ],
            candidates_considered=0,
        )

    # Build throughput for each candidate
    candidate_tables = [
        build_candidate_throughput(
            episode, node, event_ticks, resolved_disasters, thermal_depletion_tick,
        )
        for node in candidates
    ]

    # Track remaining supply per candidate (keyed by node_id)
    remaining_supply: dict[str, float] = {}
    for table in candidate_tables:
        for entry in table:
            if entry.node_id and entry.supply_upper > 0:
                remaining_supply[entry.node_id] = entry.supply_upper
                break  # supply_upper is the same for all intervals of one candidate

    # Pick best candidate per interval, respecting supply limits.
    # Since we don't know the agent allocation yet (Layer 2 depends on
    # Layer 1), estimate consumption pessimistically: assume one full
    # agent harvests the candidate for the entire interval. If supply
    # runs out, fall back to the next-best candidate.
    best_entries: list[ThroughputEntry] = []
    interval_count = len(candidate_tables[0]) if candidate_tables else 0
    for i in range(interval_count):
        # Collect all viable entries for this interval, sorted by throughput
        viable: list[ThroughputEntry] = []
        for table in candidate_tables:
            if i < len(table):
                entry = table[i]
                if entry.throughput_per_agent > 0:
                    viable.append(entry)
        viable.sort(key=lambda e: e.throughput_per_agent, reverse=True)

        # Pick the best candidate that still has supply
        chosen: ThroughputEntry | None = None
        for entry in viable:
            supply_left = remaining_supply.get(entry.node_id, 0.0)
            if supply_left > 0:
                chosen = entry
                break

        if chosen is None:
            # No candidate with remaining supply
            fallback = viable[0] if viable else None
            if fallback is None:
                for table in candidate_tables:
                    if i < len(table):
                        fallback = table[i]
                        break
            if fallback is not None:
                best_entries.append(ThroughputEntry(
                    interval_start=fallback.interval_start,
                    interval_end=fallback.interval_end,
                    node_id=fallback.node_id,
                    throughput_per_agent=0.0,
                    best_batch_size=0,
                    trip_ticks=0,
                    yield_per_gather=fallback.yield_per_gather,
                    supply_upper=0.0,
                    processing_fraction=0.0,
                ))
            continue

        # Consume supply pessimistically: one agent at full throughput
        interval_duration = chosen.interval_end - chosen.interval_start
        consumed = chosen.throughput_per_agent * interval_duration
        remaining_supply[chosen.node_id] = max(
            0.0, remaining_supply.get(chosen.node_id, 0.0) - consumed,
        )

        best_entries.append(chosen)

    return LaneThroughput(
        lane=lane,
        entries=best_entries,
        candidates_considered=len(candidates),
    )


# ---------------------------------------------------------------------------
# Layer 2: Interval allocation
# ---------------------------------------------------------------------------


@dataclass
class IntervalAllocation:
    interval_start: int
    interval_end: int
    lane_agents: dict[str, float]         # lane -> agent-equivalents allocated
    lane_throughputs: dict[str, float]     # lane -> units/tick per agent
    lane_trip_ticks: dict[str, int]        # lane -> ticks per trip (for deposit phasing)
    lane_yield_per_gather: dict[str, int]  # lane -> units per single gather
    lane_batch_size: dict[str, int]        # lane -> gathers per trip
    total_agents_required: float
    concurrent_processing_load: float     # processing slots needed (ISSUE-009)
    feasible: bool
    slack: float
    notes: list[str] = field(default_factory=list)


def compute_event_ticks(
    episode: Episode,
    all_nodes: list[ResourceNode],
    resolved_disasters: list[ResolvedDisaster],
    lead_time_ticks: int = 0,
) -> list[int]:
    """Compute interval boundaries including thaw terrain transitions and access windows.

    lead_time_ticks: if > 0, add dispatch boundaries at depletion_tick - lead_time_ticks
    so agents can be allocated before buffers deplete.
    """
    horizon = episode.horizon_ticks
    ticks: set[int] = {0, horizon}

    # From config_feasibility's build_event_ticks logic
    for disaster in resolved_disasters:
        ticks.add(disaster.tick)
    depletion_ticks: list[int] = []
    for subsystem in episode.subsystems.values():
        depletion = subsystem_buffer_depletion_tick(subsystem, episode)
        if depletion is not None:
            dep_int = int(depletion)
            ticks.add(dep_int)
            depletion_ticks.append(dep_int)

    # Add lead-time dispatch boundaries: agents must start gathering
    # trip_ticks before the buffer depletes so the first deposit arrives on time.
    if lead_time_ticks > 0:
        for dep in depletion_ticks:
            dispatch_tick = max(0, dep - lead_time_ticks)
            ticks.add(dispatch_tick)

    # Resource access windows (thaw-gated access)
    for node in all_nodes:
        access_start, access_end = resource_access_window(episode, node, resolved_disasters)
        if access_start is not None:
            ticks.add(access_start)
        if access_end is not None:
            ticks.add(access_end)

    # Thaw terrain transitions at 0.3 (frozen->thawing) and 0.7 (thawing->thawed)
    # for zones containing resources, since these change terrain energy cost.
    resource_zone_ids = {node.zone_id for node in all_nodes}
    for zone_id in resource_zone_ids:
        zone = episode.zones.get(zone_id)
        if zone is None:
            continue
        for threshold in (0.3, 0.7):
            transition_tick = ticks_to_reach_thaw(zone, episode, threshold)
            if transition_tick is not None:
                ticks.add(transition_tick)

    return sorted(t for t in ticks if 0 <= t <= horizon)


def allocate_agents_per_interval(
    demands: dict[str, float],
    throughputs: dict[str, float],
    agent_count: int,
) -> tuple[dict[str, float], bool]:
    """Compute minimum agent-equivalents per lane and check feasibility.

    demands: lane -> units/tick required to sustain the buffer
    throughputs: lane -> units/tick one agent can produce
    Returns (lane -> agent_equivalents, feasible).
    """
    allocation: dict[str, float] = {}
    total = 0.0
    for lane in LANES:
        demand = demands.get(lane, 0.0)
        tp = throughputs.get(lane, 0.0)
        if demand <= 1e-12:
            allocation[lane] = 0.0
            continue
        if tp <= 1e-12:
            # Demand exists but no throughput -- infeasible
            allocation[lane] = float("inf")
            total = float("inf")
            continue
        agents = demand / tp
        allocation[lane] = agents
        total += agents
    feasible = total <= agent_count + 1e-9
    return allocation, feasible


def build_interval_allocations(
    episode: Episode,
    event_ticks: list[int],
    lane_throughputs: dict[str, LaneThroughput],
    resolved_disasters: list[ResolvedDisaster],
    early_start: bool = False,
) -> list[IntervalAllocation]:
    """Layer 2: for each interval, compute demand and allocate agents.

    If early_start is False (default): agents are dispatched just-in-time,
    starting trip_ticks before buffer depletion. Event_ticks should include
    lead-time boundaries.

    If early_start is True: agents are dispatched from tick 0, using the
    worst-case drain rate for the interval. This models optimal play where
    agents bank surplus in buffers early, potentially requiring fewer total
    agents since the buffer headroom absorbs timing gaps.
    """
    allocations: list[IntervalAllocation] = []

    # Precompute per-lane depletion ticks (without deposits)
    lane_depletion: dict[str, float | None] = {}
    for lane in LANES:
        lane_depletion[lane] = subsystem_buffer_depletion_tick(
            episode.subsystems[lane], episode,
        )

    for start, end in zip(event_ticks, event_ticks[1:]):
        if end <= start:
            continue
        notes: list[str] = []

        # Compute demand: drain rate at interval midpoint
        mid = (start + end) // 2
        dm = drain_multiplier_at_tick(episode, mid)

        demands: dict[str, float] = {}
        throughputs_for_interval: dict[str, float] = {}
        trip_ticks_for_interval: dict[str, int] = {}
        yield_for_interval: dict[str, int] = {}
        batch_for_interval: dict[str, int] = {}
        proc_fractions: dict[str, float] = {}

        for lane in LANES:
            subsystem = episode.subsystems[lane]
            drain_per_tick = subsystem.drain_rate * dm

            # Get throughput from lane table
            lt = lane_throughputs[lane]
            entry = next(
                (e for e in lt.entries if e.interval_start == start),
                None,
            )
            tp = entry.throughput_per_agent if entry else 0.0
            trip_t = entry.trip_ticks if entry else 0
            throughputs_for_interval[lane] = tp
            trip_ticks_for_interval[lane] = trip_t
            yield_for_interval[lane] = entry.yield_per_gather if entry else 0
            batch_for_interval[lane] = entry.best_batch_size if entry else 0
            proc_fractions[lane] = entry.processing_fraction if entry else 0.0

            if early_start:
                # Early-start: allocate agents from tick 0 for any lane
                # whose buffer would eventually deplete without deposits.
                # If the buffer survives the full horizon, no agents needed.
                dep = lane_depletion[lane]
                if dep is None or dep > episode.horizon_ticks:
                    demands[lane] = 0.0
                elif subsystem.drain_rate > 0.0:
                    demands[lane] = drain_per_tick
                else:
                    demands[lane] = 0.0
            else:
                # Just-in-time: dispatch agents trip_ticks before buffer depletes.
                dep = lane_depletion[lane]
                if dep is None:
                    demands[lane] = 0.0
                elif start + trip_t >= dep:
                    demands[lane] = drain_per_tick
                elif end > dep - trip_t:
                    demands[lane] = drain_per_tick
                    notes.append(
                        f"{lane}: dispatch interval, first deposit must arrive by tick {int(dep)}"
                    )
                else:
                    demands[lane] = 0.0

        allocation, feasible = allocate_agents_per_interval(
            demands, throughputs_for_interval, episode.agent_count,
        )
        total_agents = sum(
            a for a in allocation.values() if math.isfinite(a)
        )
        slack = (
            (episode.agent_count - total_agents) / episode.agent_count
            if episode.agent_count > 0 and math.isfinite(total_agents)
            else 0.0
        )

        # ISSUE-009: processing slot contention. Each agent occupies a
        # processing slot for processing_fraction of its trip time. The
        # total concurrent processing load is the sum across all lanes.
        concurrent_proc = sum(
            allocation.get(lane, 0.0) * proc_fractions.get(lane, 0.0)
            for lane in LANES
            if math.isfinite(allocation.get(lane, 0.0))
        )
        if concurrent_proc > episode.processing_slots + 1e-9:
            feasible = False
            notes.append(
                f"processing slot contention: {concurrent_proc:.2f} slots needed, "
                f"{episode.processing_slots} available"
            )

        allocations.append(IntervalAllocation(
            interval_start=start,
            interval_end=end,
            lane_agents=allocation,
            lane_throughputs=throughputs_for_interval,
            lane_trip_ticks=trip_ticks_for_interval,
            lane_yield_per_gather=yield_for_interval,
            lane_batch_size=batch_for_interval,
            total_agents_required=total_agents if math.isfinite(total_agents) else float("inf"),
            concurrent_processing_load=concurrent_proc,
            feasible=feasible,
            slack=slack,
            notes=notes,
        ))

    return allocations


# ---------------------------------------------------------------------------
# Layer 3: Buffer trajectory verification
# ---------------------------------------------------------------------------


@dataclass
class BufferTrajectory:
    lane: str
    min_buffer: float
    min_buffer_tick: int
    depletion_tick: int | None
    final_buffer: float


@dataclass
class SubsystemHealth:
    thermal_health: float = 100.0
    power_health: float = 100.0
    biofilter_health: float = 100.0
    thermal_dead: bool = False
    power_dead: bool = False


@dataclass
class TrajectoryResult:
    trajectories: dict[str, BufferTrajectory]
    subsystem_health: SubsystemHealth
    feasible: bool
    notes: list[str]


def verify_buffer_trajectories(
    episode: Episode,
    allocations: list[IntervalAllocation],
    resolved_disasters: list[ResolvedDisaster],
) -> TrajectoryResult:
    """Tick-level buffer simulation with worst-case deposit phasing.

    Deposit ordering matches the sim: deposits land BEFORE drain in the same tick.
    Ordering: tick_base (drain) runs before tick_energy (regen) per the sim's
    `.after(tick_base)` constraint on tick_energy.
    """
    horizon = episode.horizon_ticks
    if horizon <= 0:
        return TrajectoryResult(
            trajectories={},
            subsystem_health=SubsystemHealth(),
            feasible=True,
            notes=["zero-length horizon"],
        )

    # Initialize
    buffers: dict[str, float] = {
        lane: episode.subsystems[lane].initial_buffer
        for lane in LANES
    }
    buffer_max: dict[str, float] = {
        lane: episode.subsystems[lane].buffer_max
        for lane in LANES
    }
    drain_rates: dict[str, float] = {
        lane: episode.subsystems[lane].drain_rate
        for lane in LANES
    }

    min_buffer = dict(buffers)
    min_buffer_tick: dict[str, int] = {lane: 0 for lane in buffers}
    depletion_tick: dict[str, int | None] = {lane: None for lane in buffers}
    health = SubsystemHealth()
    notes: list[str] = []

    # Build a mapping from tick -> which interval allocation is active
    alloc_by_tick: list[IntervalAllocation | None] = [None] * horizon
    for alloc in allocations:
        for t in range(alloc.interval_start, min(alloc.interval_end, horizon)):
            alloc_by_tick[t] = alloc

    # Build per-tick deposit amounts for each lane.
    #
    # For each lane, find the first interval where agents are dispatched.
    # The first deposit arrives trip_ticks after that dispatch point.
    # After startup, deposits arrive at the steady-state rate: agents produce
    # throughput_per_agent units/tick. We model deposits as lumpy (one full
    # trip's worth every trip_ticks/agents ticks) for worst-case phasing.
    # Deposits from one interval spill into later intervals -- a trip
    # started in one interval deposits when it completes, regardless of
    # interval boundaries.
    deposits_at_tick: dict[str, dict[int, float]] = {lane: {} for lane in buffers}

    for lane in LANES:
        # Find the first dispatch tick for this lane
        dispatch_start: int | None = None
        for alloc in allocations:
            agents = alloc.lane_agents.get(lane, 0.0)
            if agents > 1e-12:
                dispatch_start = alloc.interval_start
                break

        if dispatch_start is None:
            continue

        # Build the deposit stream: walk through all allocations from
        # dispatch_start onward, scheduling deposits with worst-case phasing.
        # The first deposit arrives at dispatch_start + trip_ticks.
        # Track the next_deposit_tick across interval boundaries.
        next_deposit_tick: float | None = None

        for alloc in allocations:
            if alloc.interval_end <= dispatch_start:
                continue

            agents = alloc.lane_agents.get(lane, 0.0)
            trip_ticks = alloc.lane_trip_ticks.get(lane, 0)
            yield_per = alloc.lane_yield_per_gather.get(lane, 0)
            batch_size = alloc.lane_batch_size.get(lane, 0)

            if agents <= 1e-12 or trip_ticks <= 0 or yield_per <= 0:
                continue

            deposit_per_trip = batch_size * yield_per
            deposit_interval = trip_ticks / agents

            if next_deposit_tick is None:
                # First interval with agents: first deposit after one full trip
                next_deposit_tick = float(alloc.interval_start + trip_ticks)

            # Schedule deposits from next_deposit_tick through this interval
            # (and into future intervals -- we continue the stream)
            while next_deposit_tick < alloc.interval_end:
                tick_int = int(next_deposit_tick)
                if 0 <= tick_int < horizon:
                    deposits_at_tick[lane][tick_int] = (
                        deposits_at_tick[lane].get(tick_int, 0.0) + deposit_per_trip
                    )
                next_deposit_tick += deposit_interval

    # Simulate tick by tick
    for tick in range(horizon):
        dm = drain_multiplier_at_tick(episode, tick)

        for lane in LANES:
            # Step 1: Deposits land (before drain, matching sim ordering)
            dep = deposits_at_tick[lane].get(tick, 0.0)
            if dep > 0.0:
                buffers[lane] = min(buffer_max[lane], buffers[lane] + dep)

            # Step 2: Drain
            drain = drain_rates[lane] * dm
            buffers[lane] = max(0.0, buffers[lane] - drain)

            # Track min/depletion
            if buffers[lane] < min_buffer[lane]:
                min_buffer[lane] = buffers[lane]
                min_buffer_tick[lane] = tick
            if buffers[lane] <= 0.0 and depletion_tick[lane] is None:
                depletion_tick[lane] = tick

        # Subsystem health consequences
        if buffers["thermal"] <= 0.0 and not health.thermal_dead:
            health.thermal_health = max(
                0.0, health.thermal_health - SUBSYSTEM_HEALTH_DEGRADE_RATE,
            )
            if health.thermal_health <= 0.0:
                health.thermal_dead = True
                notes.append(
                    f"thermal health reached 0 at tick {tick}: "
                    "energy regen permanently disabled"
                )

        # Power failure is permanent and immediate
        if buffers["power"] <= 0.0 and not health.power_dead:
            health.power_health = 0.0
            health.power_dead = True
            notes.append(f"power failed permanently at tick {tick}")

        if buffers["biofilter"] <= 0.0:
            health.biofilter_health = max(
                0.0, health.biofilter_health - SUBSYSTEM_HEALTH_DEGRADE_RATE,
            )

    trajectories = {
        lane: BufferTrajectory(
            lane=lane,
            min_buffer=min_buffer[lane],
            min_buffer_tick=min_buffer_tick[lane],
            depletion_tick=depletion_tick[lane],
            final_buffer=buffers[lane],
        )
        for lane in LANES
    }

    # Feasible if no subsystem permanently failed
    feasible = not health.thermal_dead and not health.power_dead
    # Also check if any buffer depleted at all
    for lane, traj in trajectories.items():
        if traj.depletion_tick is not None:
            notes.append(f"{lane} buffer depleted at tick {traj.depletion_tick}")
            feasible = False

    return TrajectoryResult(
        trajectories=trajectories,
        subsystem_health=health,
        feasible=feasible,
        notes=notes,
    )


# ---------------------------------------------------------------------------
# Assembly: analyze_episode_dp
# ---------------------------------------------------------------------------


@dataclass
class LaneDetail:
    lane: str
    throughput_per_agent: float
    best_candidate_id: str
    best_batch_size: int
    trip_ticks: int
    peak_agents_required: float
    notes: list[str] = field(default_factory=list)


@dataclass
class DPFeasibilityReport:
    path: str
    analysis_version: str
    mode: str
    horizon_ticks: int
    agent_count: int
    inventory_slots: int
    processing_slots: int
    verdict: str
    binding_constraint: str
    lane_details: dict[str, LaneDetail]
    peak_total_agents_required: float
    interval_allocations: list[IntervalAllocation]
    buffer_trajectories: dict[str, BufferTrajectory]
    deterministic_disasters: list[ResolvedDisaster]
    unsupported_disasters: list[str]
    failures: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return _jsonify(asdict(self))


def _jsonify(value: Any) -> Any:
    if isinstance(value, float):
        if math.isfinite(value):
            return value
        return None
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {key: _jsonify(val) for key, val in value.items()}
    if isinstance(value, list):
        return [_jsonify(item) for item in value]
    return value


def analyze_episode_dp(
    episode: Episode,
    early_start: bool = False,
) -> DPFeasibilityReport:
    """Main entry point: three-layer DP-based feasibility analysis.

    If early_start is True, agents are dispatched from tick 0 for all lanes,
    banking surplus in buffers. This models optimal agent play and typically
    requires fewer agents than just-in-time dispatch.
    """
    resolved_disasters, unsupported = resolve_deterministic_disasters(episode)
    all_nodes = expand_resource_instances(episode, resolved_disasters)

    # Thermal depletion tick (without deposits) for Layer 1 energy regen checks
    thermal_depletion = subsystem_buffer_depletion_tick(
        episode.subsystems["thermal"], episode,
    )

    # Pass 1: compute event ticks without lead time, build throughput tables
    # to determine trip_ticks for lead time calculation.
    preliminary_ticks = compute_event_ticks(episode, all_nodes, resolved_disasters)
    if len(preliminary_ticks) < 2:
        preliminary_ticks = [0, episode.horizon_ticks]

    lane_tp: dict[str, LaneThroughput] = {}
    for lane in LANES:
        lane_tp[lane] = build_lane_throughput(
            episode, lane, all_nodes, preliminary_ticks,
            resolved_disasters, thermal_depletion,
        )

    # Determine max trip_ticks across all lanes for lead time
    max_trip_ticks = 0
    for lt in lane_tp.values():
        for entry in lt.entries:
            if entry.trip_ticks > max_trip_ticks:
                max_trip_ticks = entry.trip_ticks

    # Pass 2: recompute event ticks with lead-time dispatch boundaries,
    # then rebuild throughput tables on the refined intervals.
    # Early-start mode doesn't need lead-time boundaries since agents
    # are dispatched from tick 0.
    if early_start:
        lead_time = 0
    else:
        # +1 margin because subsystem_buffer_depletion_tick returns a tick count
        # (number of drain operations) while the sim depletes one tick earlier.
        lead_time = max_trip_ticks + 1
    event_ticks = compute_event_ticks(
        episode, all_nodes, resolved_disasters,
        lead_time_ticks=lead_time,
    )
    if len(event_ticks) < 2:
        event_ticks = [0, episode.horizon_ticks]

    for lane in LANES:
        lane_tp[lane] = build_lane_throughput(
            episode, lane, all_nodes, event_ticks,
            resolved_disasters, thermal_depletion,
        )

    # Layer 2: interval allocation
    allocations = build_interval_allocations(
        episode, event_ticks, lane_tp, resolved_disasters,
        early_start=early_start,
    )

    # Layer 3: buffer trajectory verification
    trajectory_result = verify_buffer_trajectories(
        episode, allocations, resolved_disasters,
    )

    # Build lane details and collect failures
    failures: list[str] = []
    notes: list[str] = list(trajectory_result.notes)
    lane_details: dict[str, LaneDetail] = {}
    peak_total = 0.0

    for lane in LANES:
        lt = lane_tp[lane]
        # Find peak throughput and its entry
        best_entry = max(lt.entries, key=lambda e: e.throughput_per_agent) if lt.entries else None
        # Find peak agents required across intervals
        peak_agents = max(
            (a.lane_agents.get(lane, 0.0) for a in allocations),
            default=0.0,
        )

        lane_notes: list[str] = []
        lane_dep = subsystem_buffer_depletion_tick(episode.subsystems[lane], episode)
        lane_needs_deposits = (
            lane_dep is not None and lane_dep <= episode.horizon_ticks
        )
        if best_entry is None or best_entry.throughput_per_agent <= 0.0:
            if lane_needs_deposits:
                failures.append(f"{lane}: no candidate can produce throughput")
            elif episode.subsystems[lane].drain_rate > 0.0:
                notes.append(f"{lane}: no candidate, but buffer survives the horizon")

        lane_details[lane] = LaneDetail(
            lane=lane,
            throughput_per_agent=(
                best_entry.throughput_per_agent if best_entry else 0.0
            ),
            best_candidate_id=best_entry.node_id if best_entry else "",
            best_batch_size=best_entry.best_batch_size if best_entry else 0,
            trip_ticks=best_entry.trip_ticks if best_entry else 0,
            peak_agents_required=peak_agents if math.isfinite(peak_agents) else float("inf"),
            notes=lane_notes,
        )

    # ISSUE-008: Check total lane supply vs demand over the horizon.
    # If the total processed supply from ALL candidates in a lane is less
    # than the total drain demand, the lane will eventually starve.
    # Sum supply from all resource nodes for the lane, not just the selected ones.
    for lane in LANES:
        lane_candidates = [
            n for n in all_nodes
            if str(LANE_MAP.get(n.resource_type, {}).get("lane", "")) == lane
        ]
        total_supply = sum(
            optimistic_processed_supply_upper(episode, n, resolved_disasters, episode.horizon_ticks)
            for n in lane_candidates
        )
        # Total demand: cumulative drain over the horizon minus initial buffer
        lane_dep = subsystem_buffer_depletion_tick(episode.subsystems[lane], episode)
        if lane_dep is not None and lane_dep <= episode.horizon_ticks:
            from config_feasibility import subsystem_cumulative_drain
            total_demand = max(
                0.0,
                subsystem_cumulative_drain(episode.subsystems[lane], episode, episode.horizon_ticks)
                - episode.subsystems[lane].initial_buffer,
            )
            if total_supply + 1e-9 < total_demand:
                failures.append(
                    f"{lane}: total resource supply {total_supply:.1f} < "
                    f"demand {total_demand:.1f} over horizon"
                )

    # ISSUE-009: Check peak processing slot contention across all intervals.
    peak_proc = max(
        (a.concurrent_processing_load for a in allocations),
        default=0.0,
    )
    if peak_proc > episode.processing_slots + 1e-9:
        failures.append(
            f"processing slot contention: peak {peak_proc:.2f} slots needed, "
            f"{episode.processing_slots} available"
        )

    # Check allocation feasibility. Allocation infeasibility means the
    # agent math doesn't work for an interval, but the trajectory
    # verification is the final authority on whether buffers survive.
    for alloc in allocations:
        if not alloc.feasible:
            notes.append(
                f"interval {alloc.interval_start}..{alloc.interval_end}: "
                f"allocation requires {alloc.total_agents_required:.2f} agents, "
                f"have {episode.agent_count}"
            )
        if math.isfinite(alloc.total_agents_required):
            peak_total = max(peak_total, alloc.total_agents_required)

    # Trajectory verification is the source of truth for feasibility.
    if not trajectory_result.feasible:
        for lane, traj in trajectory_result.trajectories.items():
            if traj.depletion_tick is not None:
                failures.append(
                    f"{lane} buffer depletes at tick {traj.depletion_tick}"
                )

    if unsupported:
        notes.extend(unsupported)

    # Deduplicate
    failures = list(dict.fromkeys(failures))
    notes = list(dict.fromkeys(notes))

    # Verdict
    verdict = "feasible"
    binding_constraint = "none"
    if failures:
        verdict = "infeasible"
        binding_constraint = failures[0]
    elif unsupported:
        verdict = "marginal"
        binding_constraint = unsupported[0]
    elif any(a.slack < 0.10 for a in allocations):
        verdict = "marginal"
        tightest = min(allocations, key=lambda a: a.slack)
        binding_constraint = (
            f"agent slack {tightest.slack:.2f} at "
            f"{tightest.interval_start}..{tightest.interval_end}"
        )

    return DPFeasibilityReport(
        path=str(episode.path),
        analysis_version="dp-v1",
        mode=episode.mode,
        horizon_ticks=episode.horizon_ticks,
        agent_count=episode.agent_count,
        inventory_slots=episode.inventory_slots,
        processing_slots=episode.processing_slots,
        verdict=verdict,
        binding_constraint=binding_constraint,
        lane_details=lane_details,
        peak_total_agents_required=peak_total,
        interval_allocations=allocations,
        buffer_trajectories=trajectory_result.trajectories,
        deterministic_disasters=resolved_disasters,
        unsupported_disasters=unsupported,
        failures=failures,
        notes=notes,
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _fmt(value: float | None) -> str:
    if value is None or not math.isfinite(value):
        return "n/a"
    return f"{value:.4f}"


def render_console_report(
    reports: list[DPFeasibilityReport],
    verbose: bool = False,
) -> str:
    lines: list[str] = []
    for report in reports:
        lines.append(
            f"{report.verdict.upper():10s} {report.path} "
            f"(binding={report.binding_constraint}, "
            f"peak_agents={_fmt(report.peak_total_agents_required)}/{report.agent_count})"
        )
        lines.append(
            f"  mode={report.mode}, horizon={report.horizon_ticks}, "
            f"agents={report.agent_count}, slots={report.inventory_slots}, "
            f"processing={report.processing_slots}"
        )
        lines.append("")

        for lane, detail in report.lane_details.items():
            lines.append(
                f"  {lane:10s}: "
                f"throughput/agent={_fmt(detail.throughput_per_agent)} units/tick, "
                f"batch={detail.best_batch_size}, "
                f"trip={detail.trip_ticks} ticks, "
                f"peak_agents={_fmt(detail.peak_agents_required)}"
            )
        lines.append("")

        for lane, traj in report.buffer_trajectories.items():
            dep = f"tick {traj.depletion_tick}" if traj.depletion_tick is not None else "never"
            lines.append(
                f"  {lane:10s} buffer: min={traj.min_buffer:.2f} @ tick {traj.min_buffer_tick}, "
                f"depletes={dep}, final={traj.final_buffer:.2f}"
            )
        lines.append("")

        for failure in report.failures:
            lines.append(f"  FAIL: {failure}")
        for note in report.notes:
            lines.append(f"  note: {note}")

        if verbose:
            lines.append("")
            lines.append("  --- Interval Allocations ---")
            for alloc in report.interval_allocations:
                total = _fmt(alloc.total_agents_required)
                status = "OK" if alloc.feasible else "INFEASIBLE"
                proc = f" proc_slots={alloc.concurrent_processing_load:.2f}/{report.processing_slots}" if alloc.concurrent_processing_load > 0.01 else ""
                lines.append(
                    f"  [{alloc.interval_start:>6d}, {alloc.interval_end:>6d}) "
                    f"agents={total}/{report.agent_count} "
                    f"slack={alloc.slack:.2f}{proc} {status}"
                )
                for lane in LANES:
                    a = alloc.lane_agents.get(lane, 0.0)
                    tp = alloc.lane_throughputs.get(lane, 0.0)
                    tt = alloc.lane_trip_ticks.get(lane, 0)
                    bs = alloc.lane_batch_size.get(lane, 0)
                    yld = alloc.lane_yield_per_gather.get(lane, 0)
                    if a > 1e-12 or tp > 1e-12:
                        lines.append(
                            f"    {lane:10s}: agents={a:.3f}, "
                            f"throughput/agent={_fmt(tp)}, "
                            f"trip={tt}, batch={bs}, yield/gather={yld}"
                        )
                for n in alloc.notes:
                    lines.append(f"    note: {n}")

            if report.deterministic_disasters:
                lines.append("")
                lines.append("  --- Deterministic Disasters ---")
                for d in report.deterministic_disasters:
                    lines.append(
                        f"  tick {d.tick:>6d}: disaster {d.disaster_id} "
                        f"({d.effect_type})"
                    )

            if report.unsupported_disasters:
                lines.append("")
                lines.append("  --- Unsupported Disasters ---")
                for u in report.unsupported_disasters:
                    lines.append(f"  {u}")

        lines.append("")
    return "\n".join(lines)


def analyze_path(path: Path, early_start: bool = False) -> DPFeasibilityReport:
    return analyze_episode_dp(load_episode(path), early_start=early_start)


def analyze_paths(paths: list[Path], early_start: bool = False) -> list[DPFeasibilityReport]:
    reports = [analyze_path(p, early_start=early_start) for p in paths]
    return sorted(reports, key=lambda r: r.path)


@dataclass
class SingleAgentResult:
    resource_type: str
    zone_id: int
    node_id: str
    total_units: int
    total_trips: int
    idle_ticks: int
    avg_throughput: float
    trips: list[TripResult]
    batch_counts: dict[int, int]  # effective_batch -> count


def single_agent_optimize(
    episode: Episode,
    node: ResourceNode,
    verbose: bool = False,
) -> SingleAgentResult:
    """Chain time-aware trips over the full horizon for a single agent/resource.

    Unlike the throughput table (which assumes steady-state), this tracks
    energy across trips and respects time-varying terrain, routes, access
    windows, and thermal depletion.
    """
    resolved_disasters, _ = resolve_deterministic_disasters(episode)
    horizon = episode.horizon_ticks

    # Single-agent analysis assumes thermal stays alive (other agents sustain it).
    # Using the no-deposit thermal depletion tick would incorrectly kill energy
    # regen after ~6800 ticks, causing the agent to exhaust. Pass None so regen
    # is always available at the outpost. See ISSUE-016.
    thermal_depletion = None

    # Precompute access window once (it doesn't change per trip)
    access_start, _ = resource_access_window(episode, node, resolved_disasters)

    trips: list[TripResult] = []
    total_units = 0
    tick = 0
    energy = episode.initial_energy

    while tick < horizon:
        params = compute_trip_params_at_tick(episode, node, tick, resolved_disasters)

        if params is None:
            # Resource not accessible. Advance to access window start.
            if access_start is not None and access_start > tick:
                tick = access_start
                continue
            break

        trip = find_best_trip(params, energy, tick, thermal_depletion)
        if trip is None or trip.units_deposited == 0:
            break
        if tick + trip.total_ticks > horizon:
            break

        trips.append(trip)
        total_units += trip.units_deposited
        tick += trip.total_ticks
        energy = trip.energy_end

    idle_ticks = horizon - tick
    avg_throughput = total_units / (horizon - idle_ticks) if horizon - idle_ticks > 0 else 0.0

    batch_counts: dict[int, int] = {}
    for trip in trips:
        effective = trip.units_deposited // trip.deposit_amount_per if trip.deposit_amount_per > 0 else 0
        batch_counts[effective] = batch_counts.get(effective, 0) + 1

    return SingleAgentResult(
        resource_type=node.resource_type,
        zone_id=node.zone_id,
        node_id=node.node_id,
        total_units=total_units,
        total_trips=len(trips),
        idle_ticks=idle_ticks,
        avg_throughput=avg_throughput,
        trips=trips,
        batch_counts=batch_counts,
    )


def print_single_agent_report(
    episode: Episode,
    node: ResourceNode,
    verbose: bool = False,
) -> None:
    resolved_disasters, _ = resolve_deterministic_disasters(episode)
    thermal_depletion = subsystem_buffer_depletion_tick(
        episode.subsystems["thermal"], episode,
    )

    # Trip parameters at tick 0 for the summary
    params = compute_trip_params_at_tick(episode, node, 0, resolved_disasters)

    print(f"Resource: {node.resource_type} at zone {node.zone_id} ({node.node_id})")
    print(f"  harvest_noise: {node.harvest_noise}")
    if params:
        print(f"  yield_per_gather: {params.yield_per_gather} processed units")
        print()
        print("Trip parameters (at tick 0):")
        print(f"  outbound distance: {params.one_way_distance:.1f}")
        print(f"  return distance:   {params.return_distance:.1f}")
        print(f"  movement speed:    {params.movement_speed:.4f} /tick")
        print(f"  gather duration:   {params.gather_duration} ticks")
        print(f"  process duration:  {params.process_duration} ticks")
        print(f"  gather energy:     {params.gather_energy_cost:.3f}")
        print(f"  process energy:    {params.process_energy_cost:.3f}")
        print(f"  travel energy (out):    {params.base_move_cost * params.one_way_distance:.3f}")
        print(f"  travel energy (back):   {params.base_move_cost * params.return_distance:.3f}")
        print(f"  energy regen rate: {params.energy_regen_rate:.5f} /tick (outpost only)")
        print(f"  max energy:        {params.max_energy:.1f}")
        print(f"  recovery threshold: {params.recovery_threshold:.1f} (20% of max)")
        print(f"  inventory slots:   {params.inventory_slots}")
        print(f"  terrain cost:      {params.terrain_cost}")
        if params.access_end_tick is not None:
            print(f"  access ends:       tick {params.access_end_tick}")
        print()

        # Single-trip analysis for each batch size from initial energy
        print("=== Single trip from full energy (no recharge) ===")
        print()
        print(f"{'batch':>5s} {'ticks':>6s} {'units':>5s} {'thru/tick':>10s} {'e_end':>8s} {'aborted':>8s} {'note'}")
        print("-" * 75)
        for n in range(1, params.inventory_slots + 1):
            result = simulate_trip_at_tick(params, n, episode.initial_energy, 0, 0, thermal_depletion)
            note = result.abort_reason or ""
            print(
                f"{n:>5d} {result.total_ticks:>6d} {result.units_deposited:>5d} "
                f"{result.throughput:>10.6f} {result.energy_end:>8.2f} "
                f"{'YES' if result.aborted else 'no':>8s} {note}"
            )
        print()

        # Steady-state energy
        ss = steady_state_energy(params, episode.initial_energy, params.inventory_slots)
        print(f"Steady-state energy: {ss:.2f}")
        print()
    else:
        print("  Resource is not accessible at tick 0")
        print()

    # Full horizon optimization
    print(f"=== Horizon optimization ({episode.horizon_ticks} ticks, time-aware) ===")
    print()
    result = single_agent_optimize(episode, node, verbose=verbose)
    print(f"Total deposited: {result.total_units} units")
    print(f"Total trips: {result.total_trips}")
    print(f"Idle ticks at end: {result.idle_ticks}")
    print(f"Avg throughput: {result.avg_throughput:.6f} units/tick")
    print()
    print("Trips by effective batch size:")
    for b in sorted(result.batch_counts):
        print(f"  batch {b}: {result.batch_counts[b]} trips")

    # Compare with static analyzer
    if params:
        print()
        print("=== Comparison with config_feasibility single-slot model ===")
        print()
        travel_rt = math.ceil(
            (params.one_way_distance + params.return_distance) / params.movement_speed
        )
        analyzer_cycle = (
            travel_rt
            + 2 * ACTION_VISIBILITY_TICKS
            + params.gather_duration
            + ACTION_VISIBILITY_TICKS
            + params.process_duration
            + ACTION_VISIBILITY_TICKS
            + DEPOSIT_DURATION_TICKS
            + ACTION_VISIBILITY_TICKS
        )
        analyzer_throughput = params.yield_per_gather / analyzer_cycle if analyzer_cycle > 0 else 0
        analyzer_total = int(analyzer_throughput * episode.horizon_ticks)
        print(f"Analyzer cycle (single-slot): {analyzer_cycle} ticks")
        print(f"Analyzer throughput: {analyzer_throughput:.6f} units/tick")
        print(f"Analyzer projected units: {analyzer_total}")
        if result.total_units > 0 and analyzer_total > 0:
            ratio = result.total_units / analyzer_total
            print(f"Optimizer / Analyzer ratio: {ratio:.2f}x")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DP-based Thaw episode feasibility analyzer.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="analyze one or more TOML files or directories")
    analyze.add_argument("paths", nargs="+", help="TOML file(s) or directories to analyze")
    analyze.add_argument("--json-out", type=Path, help="write JSON results to this path")
    analyze.add_argument("-v", "--verbose", action="store_true",
                         help="show interval allocations, disasters, and full detail")
    analyze.add_argument("--early-start", action="store_true",
                         help="dispatch agents from tick 0 (optimal play) instead of just-in-time")

    single = subparsers.add_parser("single-agent",
                                   help="optimize a single agent on a single resource")
    single.add_argument("config", type=Path, help="TOML episode config")
    single.add_argument("--zone", type=int, required=True, help="zone_id of the resource")
    single.add_argument("--resource", type=str, required=True, help="resource_type to optimize")
    single.add_argument("-v", "--verbose", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "analyze":
        input_paths = resolve_inputs(args.paths)
        if not input_paths:
            print("no TOML files found in the requested paths", file=sys.stderr)
            return 1

        reports = analyze_paths(input_paths, early_start=args.early_start)
        print(render_console_report(reports, verbose=args.verbose))

        if args.json_out is not None:
            args.json_out.parent.mkdir(parents=True, exist_ok=True)
            args.json_out.write_text(
                json.dumps([r.to_dict() for r in reports], indent=2, sort_keys=True)
            )
        return 0

    if args.command == "single-agent":
        episode = load_episode(args.config)
        node = next(
            (r for r in episode.resources
             if r.zone_id == args.zone and r.resource_type == args.resource),
            None,
        )
        if node is None:
            print(f"no {args.resource} resource in zone {args.zone}", file=sys.stderr)
            return 1
        print_single_agent_report(episode, node, verbose=args.verbose)
        return 0

    parser.error(f"unsupported command: {args.command}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
