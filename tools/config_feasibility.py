#!/usr/bin/env python3
from __future__ import annotations

import argparse
import heapq
import json
import math
import sys
import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable


GATHER_AMOUNT = 5.0
DEPOSIT_DURATION_TICKS = 1
ACTION_VISIBILITY_TICKS = 1
FIXED_EXPOSURE_DECAY_RATE = 0.01 / 60.0
PLAGUE_XENOFLORA_REGEN_RATE = 0.1 / 60.0

# Integrity-drain constants. Must match thaw-sim/src/systems/simulation.rs
# BASE_INTEGRITY_DRAIN / OFFLINE_INTEGRITY_DRAIN_UNIT / COLD_DAMAGE_RATE /
# CONTAMINATION_INTEGRITY_RATE / CONTAMINATION_ACCUMULATE_RATE /
# CONTAMINATION_SCRUB_RATE.
# Per-tick integrity drain is quadratic in offline-lane count:
#   drain = BASE + OFFLINE_UNIT * n_offline^2 (+ COLD if thermal offline,
#   + contamination * CONTAMINATION_INTEGRITY_RATE if biofilter offline).
BASE_INTEGRITY_DRAIN_PER_TICK = 0.0
OFFLINE_INTEGRITY_DRAIN_UNIT_PER_TICK = 3.0 / 60.0
COLD_DAMAGE_RATE_PER_TICK = 0.02 / 60.0
CONTAMINATION_INTEGRITY_RATE_PER_TICK = 0.01 / 60.0
CONTAMINATION_ACCUMULATE_RATE_PER_TICK = 0.1 / 60.0
CONTAMINATION_SCRUB_RATE_PER_TICK = 0.1 / 60.0

# Subsystem lane identifiers in canonical order. Imported by
# feasibility_functions.py and dp_schedule_optimizer.py.
LANES: tuple[str, ...] = ("thermal", "power", "biofilter")

DEFAULT_PARAMS: dict[str, float] = {
    "gather_range": 15.0,
    "interact_range": 10.0,
    "build_range": 10.0,
    "gather_duration": 15,
    "process_duration": 30,
    "build_duration_field_station": 60,
    "build_duration_comm_relay": 30,
    "repair_duration": 20,
    "repel_duration": 30,
    "base_move_cost": 1.0,
    "base_gather_cost": 1.0,
    "base_process_cost": 2.0,
    "base_build_cost": 3.0,
    "base_repair_cost": 1.5,
    "base_repel_cost": 5.0 / 60.0,
    "comm_base_range": 200.0,
    "movement_speed": 2.0 / 60.0,
    "tick_compression": 1.0,
}

LANE_MAP: dict[str, dict[str, Any]] = {
    "geothermal_ore": {
        "lane": "thermal",
        "yield_factor": 0.8,
        "output_name": "HeatCell",
        "extraction_key": "required_heat_cells",
    },
    "cryo_crystal": {
        "lane": "power",
        "yield_factor": 0.6,
        "output_name": "FuelRod",
        "extraction_key": "required_fuel_rods",
    },
    "xenoflora_sample": {
        "lane": "biofilter",
        "yield_factor": 0.7,
        "output_name": "FilterCompound",
        "extraction_key": "required_filter_compound",
    },
}

LANE_TO_RESOURCE_TYPE = {
    lane_info["lane"]: resource_type for resource_type, lane_info in LANE_MAP.items()
}


@dataclass(frozen=True)
class Point:
    x: float
    y: float


@dataclass(frozen=True)
class Zone:
    zone_id: int
    position: Point
    initial_terrain: str
    initial_thaw_level: float


@dataclass(frozen=True)
class Route:
    route_id: int
    zone_a: int
    zone_b: int
    initial_traversable: bool
    base_traversal_cost: float
    # Route geometry. Under the point-zones model `length` is the euclidean
    # distance between zone centers (set at load time). `initial_terrain`
    # defaults to "frozen" if omitted in the TOML.
    length: float = 0.0
    initial_terrain: str = "frozen"


@dataclass(frozen=True)
class Subsystem:
    initial_buffer: float
    buffer_max: float
    drain_rate: float


@dataclass(frozen=True)
class ResourceNode:
    node_id: str
    zone_id: int
    resource_type: str
    quantity_max: float
    quality: float
    regen_rate: float
    requires_thaw_level: float
    degrade_at_thaw_level: float | None
    harvest_noise: float
    spawn_tick: int = 0
    source: str = "config"

    @property
    def lane(self) -> str:
        return str(LANE_MAP[self.resource_type]["lane"])

    @property
    def yield_factor(self) -> float:
        return float(LANE_MAP[self.resource_type]["yield_factor"])


@dataclass(frozen=True)
class Disaster:
    disaster_id: int
    trigger: dict[str, Any]
    effect: dict[str, Any]


@dataclass(frozen=True)
class ResolvedDisaster:
    disaster_id: int
    tick: int
    effect_type: str
    effect: dict[str, Any]


@dataclass
class Episode:
    path: Path
    mode: str
    max_ticks: int | None
    zones: dict[int, Zone]
    outpost_zone_id: int
    outpost_position: Point
    initial_integrity: float
    processing_slots: int
    subsystems: dict[str, Subsystem]
    agent_count: int
    initial_energy: float
    max_energy: float
    energy_regen_rate: float
    inventory_slots: int
    params: dict[str, float]
    resources: list[ResourceNode]
    thaw_rate: float
    acceleration: float
    thaw_centers: list[tuple[Point, float]]
    corruption: dict[str, float]
    disasters: list[Disaster]
    routes: list[Route] = field(default_factory=list)
    extraction: dict[str, int] | None = None
    # Registry goods the extraction depot must hold. No lane models them.
    extraction_required_goods: dict[str, int] = field(default_factory=dict)
    scenario_criteria: list[dict[str, Any]] = field(default_factory=list)

    @property
    def horizon_ticks(self) -> int:
        if self.mode == "extraction" and self.extraction:
            return int(self.extraction["extraction_tick"])
        if self.max_ticks is not None:
            return int(self.max_ticks)
        return 0


@dataclass
class CandidateAnalysis:
    node_id: str
    zone_id: int
    source: str
    resource_type: str
    lane: str
    first_access_tick: int | None
    access_end_tick: int | None
    first_deposit_tick: int | None
    round_trip_distance: float | None
    travel_ticks_round_trip: int | None
    service_ticks: int | None
    cycle_ticks_nominal: int | None
    startup_recharge_ticks: int | None
    recharge_ticks: int | None
    cycle_ticks_effective: int | None
    yield_units_per_cycle: int | None
    move_energy: float | None
    cycle_energy_cost: float | None
    cycle_energy_regen: float | None
    energy_feasible: bool
    optimistic_processed_supply_upper: float
    notes: list[str] = field(default_factory=list)


@dataclass
class LaneSnapshot:
    start_tick: int
    end_tick: int
    active_candidate_id: str | None
    required_rate: float
    steady_state_agents_required: float | None
    processing_slots_required: float | None
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class LaneReport:
    lane: str
    subsystem_demand_units: float
    extraction_required_units: int
    output_required_units: float
    buffer_depletion_tick: float | None
    optimistic_processed_supply_upper: float
    earliest_first_deposit_tick: int | None
    steady_state_agents_required_max: float | None
    horizon_agents_required: float | None
    processing_slots_required_max: float | None
    selected_candidate: CandidateAnalysis | None
    candidates: list[CandidateAnalysis]
    snapshots: list[LaneSnapshot]
    horizon_allocation: list[dict[str, Any]] = field(default_factory=list)
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class SnapshotReport:
    start_tick: int
    end_tick: int
    total_agents_required: float | None
    total_processing_slots_required: float | None
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class CorruptionBudgetReport:
    node_id: str | None
    zone_id: int | None
    bio_activity: float | None
    exposure_decay_rate_used: float
    exposure_decay_rate_configured: float | None
    exposure_gain_per_cycle: float | None
    exposure_decay_per_cycle: float | None
    net_exposure_per_cycle: float | None
    cycles_before_onset: float | None
    required_cycles_for_horizon: float | None
    team_cycles_before_onset: float | None
    structural_timer: bool
    notes: list[str] = field(default_factory=list)


@dataclass
class ExtractionReport:
    required: dict[str, int]
    completion_supported: bool
    total_agent_equivalents: float | None = None
    total_processing_slots: float | None = None
    failures: list[str] = field(default_factory=list)


@dataclass
class PhaseEvent:
    tick: int
    label: str


@dataclass
class DoNothingReport:
    """Outcome of a no-action outpost simulation over the full horizon.

    Mirrors outpost_subsystem_drain_system in thaw-sim. Tracks the ticks at
    which each subsystem buffer depletes and the tick at which integrity
    reaches 0 assuming no agents ever deposit anything.
    """

    time_to_loss_tick: int | None
    survives_horizon: bool
    final_integrity: float
    thermal_depletion_tick: int | None
    power_depletion_tick: int | None
    biofilter_depletion_tick: int | None


@dataclass
class ConfigReport:
    path: str
    analysis_version: str
    mode: str
    horizon_ticks: int
    agent_count: int
    processing_slots: int
    verdict: str
    binding_constraint: str
    deterministic_disasters: list[ResolvedDisaster]
    unsupported_disasters: list[str]
    unsupported_scenario_criteria: list[str]
    phase_timeline: list[PhaseEvent]
    lane_reports: dict[str, LaneReport]
    snapshots: list[SnapshotReport]
    max_total_steady_state_agents_required: float | None
    max_total_processing_slots_required: float | None
    corruption_budget: CorruptionBudgetReport | None
    extraction_report: ExtractionReport | None
    do_nothing_report: DoNothingReport | None = None
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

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


def rust_round(value: float) -> int:
    if value >= 0.0:
        return int(math.floor(value + 0.5))
    return int(math.ceil(value - 0.5))


def distance(a: Point, b: Point) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def route_key(zone_a: int, zone_b: int) -> tuple[int, int]:
    if zone_a <= zone_b:
        return (zone_a, zone_b)
    return (zone_b, zone_a)


def parse_point(raw: dict[str, Any]) -> Point:
    return Point(float(raw["x"]), float(raw["y"]))


def merge_params(raw_params: dict[str, Any] | None) -> dict[str, float]:
    merged = dict(DEFAULT_PARAMS)
    if raw_params:
        for key, value in raw_params.items():
            merged[key] = float(value)
    return merged


def load_episode(path: Path) -> Episode:
    raw = tomllib.loads(path.read_text())
    zones = {
        int(zone["zone_id"]): Zone(
            zone_id=int(zone["zone_id"]),
            position=parse_point(zone["position"]),
            initial_terrain=str(zone["initial_terrain"]),
            initial_thaw_level=float(zone["initial_thaw_level"]),
        )
        for zone in raw["map"]["zones"]
    }
    resources = [
        ResourceNode(
            node_id=f"config:{index}",
            zone_id=int(resource["zone_id"]),
            resource_type=str(resource["resource_type"]),
            quantity_max=float(resource["quantity_max"]),
            quality=float(resource["quality"]),
            regen_rate=float(resource["regen_rate"]),
            requires_thaw_level=float(resource.get("requires_thaw_level", 0.0)),
            degrade_at_thaw_level=(
                float(resource["degrade_at_thaw_level"])
                if resource.get("degrade_at_thaw_level") is not None
                else None
            ),
            harvest_noise=float(resource.get("harvest_noise", 1.0)),
        )
        for index, resource in enumerate(raw.get("resources", []))
    ]
    def _build_route(r: dict[str, Any]) -> Route:
        zone_a_id = int(r["zone_a"])
        zone_b_id = int(r["zone_b"])
        za = zones.get(zone_a_id)
        zb = zones.get(zone_b_id)
        if za is not None and zb is not None:
            # Point-zones model: route length is the euclidean distance
            # between zone centers (no radius subtraction).
            length = math.sqrt(
                (za.position.x - zb.position.x) ** 2
                + (za.position.y - zb.position.y) ** 2
            )
        else:
            length = 0.0
        return Route(
            route_id=int(r["route_id"]),
            zone_a=zone_a_id,
            zone_b=zone_b_id,
            initial_traversable=bool(r.get("initial_traversable", True)),
            base_traversal_cost=float(r.get("base_traversal_cost", 1.0)),
            length=length,
            initial_terrain=str(r.get("initial_terrain", "frozen")),
        )

    routes = [_build_route(r) for r in raw["map"].get("routes", [])]
    disasters = [
        Disaster(
            disaster_id=int(disaster["id"]),
            trigger=dict(disaster["trigger"]),
            effect=dict(disaster["effect"]),
        )
        for disaster in raw.get("disasters", [])
    ]
    extraction = dict(raw["extraction"]) if raw.get("extraction") else None
    extraction_required_goods = {
        str(item): int(quantity)
        for item, quantity in ((extraction or {}).pop("required_goods", None) or {}).items()
    }
    scenario_criteria = []
    if raw.get("scenario"):
        scenario_criteria = [dict(item) for item in raw["scenario"].get("success_criteria", [])]
    return Episode(
        path=path.resolve(),
        mode=str(raw["mode"]),
        max_ticks=int(raw["max_ticks"]) if raw.get("max_ticks") is not None else None,
        zones=zones,
        outpost_zone_id=int(raw["outpost"]["zone_id"]),
        outpost_position=parse_point(raw["outpost"]["position"]),
        initial_integrity=float(raw["outpost"]["initial_integrity"]),
        processing_slots=int(raw["outpost"]["processing_slots"]),
        subsystems={
            lane: Subsystem(
                initial_buffer=float(raw["outpost"][lane]["initial_buffer"]),
                buffer_max=float(raw["outpost"][lane]["buffer_max"]),
                drain_rate=float(raw["outpost"][lane]["drain_rate"]),
            )
            for lane in ("thermal", "power", "biofilter")
        },
        agent_count=int(raw["agents"]["count"]),
        initial_energy=float(raw["agents"]["initial_energy"]),
        max_energy=float(raw["agents"]["max_energy"]),
        energy_regen_rate=float(raw["agents"]["energy_regen_rate"]),
        inventory_slots=int(raw["agents"].get("inventory_slots", 4)),
        params=merge_params(raw.get("params")),
        resources=resources,
        thaw_rate=float(raw["thaw"]["thaw_rate"]),
        acceleration=float(raw["thaw"]["acceleration"]),
        thaw_centers=[
            (parse_point(center["position"]), float(center["intensity"]))
            for center in raw["thaw"].get("thaw_centers", [])
        ],
        # The exposure machine's numbers; the P4 corruption blocks (schedule,
        # schedule_draw, program, quarantine) are tables and are not read here.
        corruption={key: float(value) for key, value in raw["corruption"].items()
                    if not isinstance(value, (dict, list))},
        disasters=disasters,
        routes=routes,
        extraction={key: int(value) for key, value in extraction.items()} if extraction else None,
        extraction_required_goods=extraction_required_goods,
        scenario_criteria=scenario_criteria,
    )


def resolve_inputs(paths: Iterable[str]) -> list[Path]:
    resolved: dict[str, Path] = {}
    for raw_path in paths:
        path = Path(raw_path).expanduser()
        if path.is_file():
            if path.suffix == ".toml":
                resolved[str(path.resolve())] = path.resolve()
            continue
        if path.is_dir():
            for child in sorted(path.rglob("*.toml")):
                resolved[str(child.resolve())] = child.resolve()
    return [resolved[key] for key in sorted(resolved)]


def zone_influence(zone: Zone, episode: Episode) -> float:
    cache = getattr(episode, "_zone_influence_cache", None)
    if cache is None:
        cache = {}
        setattr(episode, "_zone_influence_cache", cache)
    if zone.zone_id in cache:
        return float(cache[zone.zone_id])
    influence = 0.0
    for center, intensity in episode.thaw_centers:
        dist = max(1.0, distance(zone.position, center))
        influence += intensity / (1.0 + dist * 0.01)
    cache[zone.zone_id] = influence
    return influence


def thaw_level_after_ticks(zone: Zone, episode: Episode, ticks: int) -> float:
    if ticks <= 0:
        return zone.initial_thaw_level
    influence = zone_influence(zone, episode)
    thaw_delta = influence * (
        ticks * episode.thaw_rate
        + episode.acceleration * ticks * (ticks - 1) / 2.0
    )
    return min(1.0, zone.initial_thaw_level + thaw_delta)


def ticks_to_reach_thaw(zone: Zone, episode: Episode, threshold: float) -> int | None:
    if zone.initial_thaw_level >= threshold:
        return 0
    horizon = max(episode.horizon_ticks, 0)
    if thaw_level_after_ticks(zone, episode, horizon) < threshold:
        return None
    lo = 0
    hi = horizon
    while lo < hi:
        mid = (lo + hi) // 2
        if thaw_level_after_ticks(zone, episode, mid) >= threshold:
            hi = mid
        else:
            lo = mid + 1
    return lo


def thaw_progress_at_tick(episode: Episode, tick: int) -> float:
    cache = getattr(episode, "_thaw_progress_cache", None)
    if cache is None:
        horizon = max(episode.horizon_ticks, 0)
        zone_count = max(len(episode.zones), 1)
        cache = [0.0] * (horizon + 1)
        for current_tick in range(horizon + 1):
            cache[current_tick] = sum(
                thaw_level_after_ticks(zone, episode, current_tick)
                for zone in episode.zones.values()
            ) / zone_count
        setattr(episode, "_thaw_progress_cache", cache)
    clamped = min(max(int(tick), 0), len(cache) - 1)
    return float(cache[clamped])


def drain_multiplier_at_tick(episode: Episode, tick: int) -> float:
    return 1.0 + thaw_progress_at_tick(episode, tick) * 0.5


def cumulative_drain_multipliers(episode: Episode) -> list[float]:
    cache = getattr(episode, "_cumulative_drain_multiplier_cache", None)
    if cache is None:
        horizon = max(episode.horizon_ticks, 0)
        cache = [0.0] * (horizon + 1)
        running = 0.0
        for tick in range(horizon):
            running += drain_multiplier_at_tick(episode, tick)
            cache[tick + 1] = running
        setattr(episode, "_cumulative_drain_multiplier_cache", cache)
    return list(cache)


def subsystem_cumulative_drain(subsystem: Subsystem, episode: Episode, ticks: int) -> float:
    prefix = cumulative_drain_multipliers(episode)
    clamped = min(max(int(ticks), 0), len(prefix) - 1)
    return subsystem.drain_rate * prefix[clamped]


def subsystem_required_units(episode: Episode, subsystem: Subsystem, horizon_ticks: int) -> float:
    return max(
        0.0,
        subsystem_cumulative_drain(subsystem, episode, horizon_ticks) - subsystem.initial_buffer,
    )


def subsystem_buffer_depletion_tick(subsystem: Subsystem, episode: Episode) -> float | None:
    if subsystem.drain_rate <= 0.0:
        return None
    if subsystem.initial_buffer <= 0.0:
        return 0.0
    prefix = cumulative_drain_multipliers(episode)
    if subsystem.drain_rate * prefix[-1] + 1e-9 < subsystem.initial_buffer:
        return None
    lo = 0
    hi = len(prefix) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if subsystem.drain_rate * prefix[mid] >= subsystem.initial_buffer:
            hi = mid
        else:
            lo = mid + 1
    return float(lo)


def subsystem_is_operational_through_tick(
    subsystem: Subsystem,
    episode: Episode,
    tick: int | float,
) -> bool:
    if subsystem.initial_buffer <= 0.0:
        return False
    depletion_tick = subsystem_buffer_depletion_tick(subsystem, episode)
    if depletion_tick is None:
        return True
    return float(tick) < depletion_tick - 1e-9


def base_terrain_from_thaw(zone: Zone, thaw_level: float) -> str:
    if zone.initial_terrain in {"flooded", "overgrown"}:
        return zone.initial_terrain
    if thaw_level >= 0.7:
        return "thawed"
    if thaw_level >= 0.3:
        return "thawing"
    return "frozen"


def simulate_do_nothing(
    episode: Episode,
    resolved_disasters: list[ResolvedDisaster],
) -> DoNothingReport:
    """Tick-accurate outpost simulation with zero agent actions.

    Matches outpost_subsystem_drain_system in thaw-sim. Each tick: buffers
    drain by drain_rate * drain_multiplier, a subsystem is offline when its
    buffer hits 0, contamination accumulates while biofilter is offline,
    and integrity drains by BASE + OFFLINE_UNIT * n_offline^2 + COLD
    (thermal offline) + contamination * CONTAMINATION_INTEGRITY_RATE
    (biofilter offline).

    The Rust sim defines `*_ok = health > 0 && buffer > 0`; this function
    uses `buffer > 0` alone. That simplification is only sound for the
    do-nothing case: with zero deposits a buffer that hits 0 never
    recovers, so the *_ok flag transitions monotonically from True to
    False at the tick the buffer depletes. Health degradation is downstream
    of buffer depletion (health drains only while buffer <= 0) and adds no
    new state transitions for *_ok, so we omit it. Do NOT generalize this
    function to the agent-active case without restoring health tracking,
    since deposits can lift `buffer` back above 0 while `health` has
    already drained to 0.
    """
    horizon = max(episode.horizon_ticks, 0)
    thermal_sub = episode.subsystems["thermal"]
    power_sub = episode.subsystems["power"]
    biofilter_sub = episode.subsystems["biofilter"]

    # tick_compression scales all per-tick integrity / contamination rates
    # so a time-compressed config (rates already 6x for 6x-shorter horizon)
    # also has its failure cascade compressed proportionally. Mirrors
    # `params.tick_compression` in thaw-sim/src/config/mod.rs (default 1.0).
    tc = float(episode.params.get("tick_compression", 1.0))

    thermal = thermal_sub.initial_buffer
    power = power_sub.initial_buffer
    biofilter = biofilter_sub.initial_buffer
    integrity = episode.initial_integrity
    contamination = 0.0

    thermal_tick: int | None = None
    power_tick: int | None = None
    biofilter_tick: int | None = None
    loss_tick: int | None = None

    for tick in range(horizon):
        dm = drain_multiplier_at_tick(episode, tick)

        thermal = max(0.0, thermal - thermal_sub.drain_rate * dm)
        power = max(0.0, power - power_sub.drain_rate * dm)
        biofilter = max(0.0, biofilter - biofilter_sub.drain_rate * dm)

        if thermal_tick is None and thermal <= 0.0 and thermal_sub.drain_rate > 0.0:
            thermal_tick = tick
        if power_tick is None and power <= 0.0 and power_sub.drain_rate > 0.0:
            power_tick = tick
        if biofilter_tick is None and biofilter <= 0.0 and biofilter_sub.drain_rate > 0.0:
            biofilter_tick = tick

        thermal_ok = thermal > 0.0
        power_ok = power > 0.0
        biofilter_ok = biofilter > 0.0

        if not biofilter_ok:
            zone_bio = bio_activity_at_tick(
                episode, episode.outpost_zone_id, tick, resolved_disasters
            )
            contamination += zone_bio * CONTAMINATION_ACCUMULATE_RATE_PER_TICK * tc
        else:
            contamination = max(
                0.0, contamination - CONTAMINATION_SCRUB_RATE_PER_TICK * tc
            )

        n_offline = (
            (0 if thermal_ok else 1)
            + (0 if power_ok else 1)
            + (0 if biofilter_ok else 1)
        )
        drain = (
            BASE_INTEGRITY_DRAIN_PER_TICK * tc
            + OFFLINE_INTEGRITY_DRAIN_UNIT_PER_TICK * tc * (n_offline * n_offline)
        )
        if not thermal_ok:
            drain += COLD_DAMAGE_RATE_PER_TICK * tc
        if not biofilter_ok:
            drain += contamination * CONTAMINATION_INTEGRITY_RATE_PER_TICK * tc

        integrity = max(0.0, integrity - drain)
        if integrity <= 0.0:
            loss_tick = tick
            break

    return DoNothingReport(
        time_to_loss_tick=loss_tick,
        survives_horizon=loss_tick is None,
        final_integrity=integrity,
        thermal_depletion_tick=thermal_tick,
        power_depletion_tick=power_tick,
        biofilter_depletion_tick=biofilter_tick,
    )


def base_bio_activity_from_thaw(thaw_level: float) -> float:
    if thaw_level >= 0.7:
        return min(1.0, (thaw_level - 0.7) / 0.3)
    if thaw_level >= 0.3:
        return max(0.0, (thaw_level - 0.3) * 0.1)
    return 0.0


def resolve_deterministic_disasters(episode: Episode) -> tuple[list[ResolvedDisaster], list[str]]:
    resolved: dict[int, ResolvedDisaster] = {}
    unsupported: list[str] = []
    pending = list(episode.disasters)
    progress = True
    while pending and progress:
        progress = False
        next_pending: list[Disaster] = []
        for disaster in pending:
            trigger_type = str(disaster.trigger["type"])
            tick: int | None = None
            if trigger_type == "at_tick":
                tick = int(disaster.trigger["tick"])
            elif trigger_type == "at_thaw_level":
                zone = episode.zones[int(disaster.trigger["zone"])]
                tick = ticks_to_reach_thaw(zone, episode, float(disaster.trigger["level"]))
            elif trigger_type == "after_disaster":
                ref = int(disaster.trigger["disaster_id"])
                if ref in resolved:
                    tick = resolved[ref].tick + int(disaster.trigger["delay"])
            elif trigger_type in {"random", "when_throughput", "when_base_health"}:
                unsupported.append(
                    f"disaster {disaster.disaster_id} uses unsupported trigger {trigger_type}"
                )
            else:
                unsupported.append(
                    f"disaster {disaster.disaster_id} uses unknown trigger {trigger_type}"
                )
            if tick is None:
                if trigger_type in {"at_thaw_level", "after_disaster"}:
                    next_pending.append(disaster)
                continue
            resolved[disaster.disaster_id] = ResolvedDisaster(
                disaster_id=disaster.disaster_id,
                tick=tick,
                effect_type=str(disaster.effect["type"]),
                effect=dict(disaster.effect),
            )
            progress = True
        pending = next_pending
    for disaster in pending:
        unsupported.append(
            f"disaster {disaster.disaster_id} with trigger {disaster.trigger['type']} never resolves deterministically"
        )
    return sorted(resolved.values(), key=lambda item: (item.tick, item.disaster_id)), unsupported


def resource_destroy_tick(node: ResourceNode, resolved_disasters: list[ResolvedDisaster]) -> int | None:
    destroy_tick: int | None = None
    for disaster in resolved_disasters:
        if disaster.effect_type != "plague":
            continue
        if node.zone_id not in disaster.effect.get("zones", []):
            continue
        if disaster.effect.get("resource_type") != node.resource_type:
            continue
        destroy_tick = disaster.tick if destroy_tick is None else min(destroy_tick, disaster.tick)
    return destroy_tick


def expand_resource_instances(
    episode: Episode,
    resolved_disasters: list[ResolvedDisaster],
) -> list[ResourceNode]:
    nodes = list(episode.resources)
    for disaster in resolved_disasters:
        if disaster.effect_type == "plague" and disaster.effect.get("convert_to_xenoflora"):
            for zone_id in disaster.effect.get("zones", []):
                nodes.append(
                    ResourceNode(
                        node_id=f"plague_xenoflora:{disaster.disaster_id}:{zone_id}",
                        zone_id=int(zone_id),
                        resource_type="xenoflora_sample",
                        quantity_max=20.0,
                        quality=0.5,
                        regen_rate=PLAGUE_XENOFLORA_REGEN_RATE,
                        requires_thaw_level=0.0,
                        degrade_at_thaw_level=None,
                        harvest_noise=2.0,
                        spawn_tick=disaster.tick,
                        source=f"plague_xenoflora:{disaster.disaster_id}",
                    )
                )
        if disaster.effect_type == "resource_boom":
            for zone_id in disaster.effect.get("zones", []):
                nodes.append(
                    ResourceNode(
                        node_id=f"resource_boom:{disaster.disaster_id}:{zone_id}",
                        zone_id=int(zone_id),
                        resource_type=str(disaster.effect["resource_type"]),
                        quantity_max=float(disaster.effect["quantity"]),
                        quality=float(disaster.effect["quality"]),
                        regen_rate=0.0,
                        requires_thaw_level=0.0,
                        degrade_at_thaw_level=None,
                        harvest_noise=2.0,
                        spawn_tick=disaster.tick,
                        source=f"resource_boom:{disaster.disaster_id}",
                    )
                )
    return nodes


def terrain_at_tick(
    episode: Episode,
    zone_id: int,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> str:
    zone = episode.zones[zone_id]
    terrain = base_terrain_from_thaw(zone, thaw_level_after_ticks(zone, episode, tick))
    for disaster in resolved_disasters:
        if disaster.effect_type != "flood":
            continue
        if zone_id not in disaster.effect.get("zones", []):
            continue
        temporary = bool(disaster.effect.get("temporary", False))
        if temporary:
            duration = int(disaster.effect.get("duration_ticks") or 600)
            if disaster.tick <= tick < disaster.tick + duration:
                return "flooded"
        elif disaster.tick <= tick:
            return "flooded"
    return terrain


def route_terrain_at_tick(
    episode: Episode,
    route_id: int,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> str:
    """Route terrain under the graph-topology refactor.

    Starts from the route's `initial_terrain`. A flood disaster that lists
    this route in `effect.routes` flips terrain to "flooded" for the duration
    (or permanently if `temporary: false`).
    """
    route = next(
        (candidate for candidate in episode.routes if candidate.route_id == route_id),
        None,
    )
    if route is None:
        return "frozen"
    terrain = route.initial_terrain
    for disaster in resolved_disasters:
        if disaster.effect_type != "flood":
            continue
        if route_id not in disaster.effect.get("routes", []):
            continue
        temporary = bool(disaster.effect.get("temporary", False))
        if temporary:
            duration = int(disaster.effect.get("duration_ticks") or 600)
            if disaster.tick <= tick < disaster.tick + duration:
                return "flooded"
        elif disaster.tick <= tick:
            return "flooded"
    return terrain


def bio_activity_at_tick(
    episode: Episode,
    zone_id: int,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> float:
    zone = episode.zones[zone_id]
    activity = base_bio_activity_from_thaw(thaw_level_after_ticks(zone, episode, tick))
    for disaster in resolved_disasters:
        if disaster.effect_type != "biosphere_surge":
            continue
        if zone_id not in disaster.effect.get("zones", []):
            continue
        permanent = bool(disaster.effect.get("permanent", False))
        if permanent and disaster.tick <= tick:
            activity += float(disaster.effect["activity_boost"])
            continue
        duration = int(disaster.effect.get("duration_ticks") or 600)
        if disaster.tick <= tick < disaster.tick + duration:
            activity += float(disaster.effect["activity_boost"])
    return max(0.0, min(1.0, activity))


def terrain_energy_multiplier(terrain: str) -> float:
    if terrain == "flooded":
        return 2.0
    if terrain == "overgrown":
        return 1.5
    return 1.0


def gather_units_per_cycle(node: ResourceNode) -> int:
    return max(1, int(math.ceil(min(GATHER_AMOUNT, max(node.quantity_max, 0.0)))))


def processed_units_per_cycle(node: ResourceNode) -> int:
    return max(
        1,
        rust_round(gather_units_per_cycle(node) * node.quality * node.yield_factor),
    )


def route_traversable_at_tick(
    episode: Episode,
    route_id: int,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> bool:
    route = next((candidate for candidate in episode.routes if candidate.route_id == route_id), None)
    if route is None:
        return False
    traversable = route.initial_traversable
    for disaster in resolved_disasters:
        if disaster.effect_type != "flood":
            continue
        if route_id not in disaster.effect.get("routes", []):
            continue
        temporary = bool(disaster.effect.get("temporary", False))
        if temporary:
            duration = int(disaster.effect.get("duration_ticks") or 600)
            if disaster.tick <= tick < disaster.tick + duration:
                traversable = False
        elif disaster.tick <= tick:
            traversable = False
    return traversable


def _route_terrain_multiplier_value(terrain: str) -> float:
    """Per-unit-distance energy multiplier for a route's current terrain."""
    if terrain == "flooded":
        return 2.0
    if terrain == "overgrown":
        return 1.5
    return 1.0


def _shortest_path_dijkstra(
    episode: Episode,
    destination_zone_id: int,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> tuple[float, float, list[int], list[int]] | None:
    """Core pathfinder. Selects the energy-optimal path and reports BOTH its
    physical length (for time calcs) and its energy-weighted length (for
    selection/reference), plus the zones and routes traversed.

    Path selection is optimized by energy-weighted edge cost:
        edge_energy = route.length * base_traversal_cost * terrain_mult(tick)

    Returned tuple: (physical_length, energy_length, zones_on_path, routes_on_path).
    """
    if destination_zone_id == episode.outpost_zone_id:
        return (0.0, 0.0, [episode.outpost_zone_id], [])

    # adjacency: zone -> [(neighbor, route_id, physical_length, energy_weight)]
    adjacency: dict[int, list[tuple[int, int, float, float]]] = {
        zone_id: [] for zone_id in episode.zones
    }
    for route in episode.routes:
        if not route_traversable_at_tick(episode, route.route_id, tick, resolved_disasters):
            continue
        terrain = route_terrain_at_tick(episode, route.route_id, tick, resolved_disasters)
        terrain_mult = _route_terrain_multiplier_value(terrain)
        energy_w = route.length * route.base_traversal_cost * terrain_mult
        adjacency[route.zone_a].append(
            (route.zone_b, route.route_id, route.length, energy_w)
        )
        adjacency[route.zone_b].append(
            (route.zone_a, route.route_id, route.length, energy_w)
        )

    # Dijkstra priority is energy_weight; physical length is tracked alongside.
    best_energy: dict[int, float] = {episode.outpost_zone_id: 0.0}
    best_physical: dict[int, float] = {episode.outpost_zone_id: 0.0}
    prev: dict[int, tuple[int, int]] = {}  # zone -> (prev_zone, route_id)
    # Heap entries: (energy_cost, physical_dist, zone_id)
    frontier: list[tuple[float, float, int]] = [(0.0, 0.0, episode.outpost_zone_id)]
    while frontier:
        ec, pd, zone_id = heapq.heappop(frontier)
        if zone_id == destination_zone_id:
            # Walk back to collect zones and routes.
            zones_path: list[int] = [destination_zone_id]
            routes_path: list[int] = []
            cursor = destination_zone_id
            while cursor in prev:
                pz, rid = prev[cursor]
                routes_path.append(rid)
                zones_path.append(pz)
                cursor = pz
            zones_path.reverse()
            routes_path.reverse()
            return (pd, ec, zones_path, routes_path)
        if ec > best_energy.get(zone_id, math.inf) + 1e-9:
            continue
        for neighbor, route_id, phys, energy_w in adjacency.get(zone_id, []):
            next_ec = ec + energy_w
            if next_ec + 1e-9 < best_energy.get(neighbor, math.inf):
                best_energy[neighbor] = next_ec
                best_physical[neighbor] = pd + phys
                prev[neighbor] = (zone_id, route_id)
                heapq.heappush(frontier, (next_ec, pd + phys, neighbor))
    return None


def shortest_path_distance(
    episode: Episode,
    destination_zone_id: int,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> float | None:
    """Physical length (sum of route.length) along the energy-optimal path.

    Path SELECTION is terrain-aware (Dijkstra weighted by
    length * base_cost * terrain_mult(tick)), so the analyzer auto-reroutes
    around overgrown/flooded routes. The RETURNED value is the pure geometric
    length of the chosen path -- divide by movement_speed for trip duration;
    multiply by base_move_cost * terrain_cost for energy.

    Fully impassable routes are excluded by route_traversable_at_tick.
    """
    result = _shortest_path_dijkstra(
        episode, destination_zone_id, tick, resolved_disasters
    )
    if result is None:
        return None
    physical_length, _energy_length, _zones, _routes = result
    return physical_length


def shortest_path_energy_weight(
    episode: Episode,
    destination_zone_id: int,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> float | None:
    """Energy-weighted path cost along the energy-optimal path.

    Equals sum over the path of (route.length * base_traversal_cost *
    terrain_mult(tick)). Useful for "how bad is the detour?" metrics.
    Returns None if no path exists.
    """
    result = _shortest_path_dijkstra(
        episode, destination_zone_id, tick, resolved_disasters
    )
    if result is None:
        return None
    _physical_length, energy_length, _zones, _routes = result
    return energy_length


def travel_distance_one_way(
    episode: Episode,
    node: ResourceNode,
    tick: int,
    resolved_disasters: list[ResolvedDisaster],
) -> float | None:
    """One-way travel distance from outpost to a resource node.

    Under the point-zones model the Dijkstra sum over route lengths equals the
    agent's actual center-to-center travel distance. The resource node lives
    at its home zone's center, so the agent stops exactly at the zone's
    point -- no additional interior travel, and gather_range slack is
    absorbed in the gather action itself (not in the travel budget).
    """
    path_distance = shortest_path_distance(episode, node.zone_id, tick, resolved_disasters)
    if path_distance is None:
        return None
    return path_distance


def extraction_required_for_lane(episode: Episode, lane: str) -> int:
    if not episode.extraction:
        return 0
    key = str(LANE_MAP[LANE_TO_RESOURCE_TYPE[lane]]["extraction_key"])
    return int(episode.extraction.get(key, 0))


def resource_access_window(
    episode: Episode,
    node: ResourceNode,
    resolved_disasters: list[ResolvedDisaster],
) -> tuple[int | None, int | None]:
    zone = episode.zones[node.zone_id]
    start_tick = max(node.spawn_tick, 0)
    if node.requires_thaw_level > 0.0:
        unlock_tick = ticks_to_reach_thaw(zone, episode, node.requires_thaw_level)
        if unlock_tick is None:
            return None, None
        start_tick = max(start_tick, unlock_tick)

    end_tick = episode.horizon_ticks
    if node.degrade_at_thaw_level is not None:
        degrade_tick = ticks_to_reach_thaw(zone, episode, node.degrade_at_thaw_level)
        if degrade_tick is not None:
            end_tick = min(end_tick, degrade_tick)
    destroy_tick = resource_destroy_tick(node, resolved_disasters)
    if destroy_tick is not None:
        end_tick = min(end_tick, destroy_tick)

    if start_tick >= end_tick:
        return None, end_tick

    route_event_ticks = {start_tick, end_tick}
    for disaster in resolved_disasters:
        if disaster.effect_type != "flood":
            continue
        if disaster.effect.get("routes"):
            route_event_ticks.add(disaster.tick)
            if bool(disaster.effect.get("temporary", False)):
                duration = int(disaster.effect.get("duration_ticks") or 600)
                route_event_ticks.add(disaster.tick + duration)

    accessible_start: int | None = None
    accessible_end = end_tick
    for tick in sorted(route_event_ticks):
        if tick < start_tick or tick >= end_tick:
            continue
        if shortest_path_distance(episode, node.zone_id, tick, resolved_disasters) is None:
            if accessible_start is not None:
                accessible_end = tick
                break
            continue
        if accessible_start is None:
            accessible_start = tick

    if accessible_start is None:
        if shortest_path_distance(episode, node.zone_id, start_tick, resolved_disasters) is not None:
            accessible_start = start_tick
        else:
            return None, end_tick

    if accessible_start >= accessible_end:
        return None, accessible_end
    return accessible_start, accessible_end


def optimistic_processed_supply_upper(
    episode: Episode,
    node: ResourceNode,
    resolved_disasters: list[ResolvedDisaster],
    horizon_ticks: int,
) -> float:
    access_start, access_end = resource_access_window(episode, node, resolved_disasters)
    if access_start is None:
        return 0.0
    effective_end = min(horizon_ticks, access_end if access_end is not None else horizon_ticks)
    if effective_end <= access_start:
        return 0.0
    active_duration = effective_end - access_start
    raw_upper = node.quantity_max + active_duration * node.regen_rate
    processed_upper = raw_upper * node.quality * node.yield_factor
    return float(max(0, math.ceil(processed_upper - 1e-9)))


def static_candidate_analysis(
    episode: Episode,
    node: ResourceNode,
    resolved_disasters: list[ResolvedDisaster],
) -> CandidateAnalysis:
    access_start, access_end = resource_access_window(episode, node, resolved_disasters)
    supply_upper = optimistic_processed_supply_upper(
        episode=episode,
        node=node,
        resolved_disasters=resolved_disasters,
        horizon_ticks=episode.horizon_ticks,
    )
    notes: list[str] = []
    if access_start is None:
        return CandidateAnalysis(
            node_id=node.node_id,
            zone_id=node.zone_id,
            source=node.source,
            resource_type=node.resource_type,
            lane=node.lane,
            first_access_tick=None,
            access_end_tick=access_end,
            first_deposit_tick=None,
            round_trip_distance=None,
            travel_ticks_round_trip=None,
            service_ticks=None,
            cycle_ticks_nominal=None,
            startup_recharge_ticks=None,
            recharge_ticks=None,
            cycle_ticks_effective=None,
            yield_units_per_cycle=None,
            move_energy=None,
            cycle_energy_cost=None,
            cycle_energy_regen=None,
            energy_feasible=False,
            optimistic_processed_supply_upper=supply_upper,
            notes=["resource never becomes accessible within the horizon"],
        )

    movement_speed = float(episode.params["movement_speed"])
    one_way_distance = travel_distance_one_way(episode, node, access_start, resolved_disasters)
    if one_way_distance is None:
        return CandidateAnalysis(
            node_id=node.node_id,
            zone_id=node.zone_id,
            source=node.source,
            resource_type=node.resource_type,
            lane=node.lane,
            first_access_tick=access_start,
            access_end_tick=access_end,
            first_deposit_tick=None,
            round_trip_distance=None,
            travel_ticks_round_trip=None,
            service_ticks=None,
            cycle_ticks_nominal=None,
            startup_recharge_ticks=None,
            recharge_ticks=None,
            cycle_ticks_effective=None,
            yield_units_per_cycle=None,
            move_energy=None,
            cycle_energy_cost=None,
            cycle_energy_regen=None,
            energy_feasible=False,
            optimistic_processed_supply_upper=supply_upper,
            notes=["resource zone is not reachable from the outpost under current route traversability"],
        )
    round_trip_distance = one_way_distance * 2.0
    if round_trip_distance > 0.0 and movement_speed <= 0.0:
        return CandidateAnalysis(
            node_id=node.node_id,
            zone_id=node.zone_id,
            source=node.source,
            resource_type=node.resource_type,
            lane=node.lane,
            first_access_tick=access_start,
            access_end_tick=access_end,
            first_deposit_tick=None,
            round_trip_distance=round_trip_distance,
            travel_ticks_round_trip=None,
            service_ticks=None,
            cycle_ticks_nominal=None,
            startup_recharge_ticks=None,
            recharge_ticks=None,
            cycle_ticks_effective=None,
            yield_units_per_cycle=None,
            move_energy=None,
            cycle_energy_cost=None,
            cycle_energy_regen=None,
            energy_feasible=False,
            optimistic_processed_supply_upper=supply_upper,
            notes=["movement speed is zero, so the resource cannot be serviced"],
        )

    travel_ticks_round_trip = (
        int(math.ceil(one_way_distance / movement_speed)) * 2
        + 2 * ACTION_VISIBILITY_TICKS
        if round_trip_distance > 0.0 else 0
    )
    gather_duration = int(episode.params["gather_duration"])
    process_duration = int(episode.params["process_duration"])

    # ISSUE-001 fix: agents batch inventory_slots gathers per trip rather
    # than one. They travel out, gather N times, travel back, then process
    # and deposit N times at the outpost. This matches the sim's actual
    # agent behavior and the batching logic in feasibility_functions.py.
    batch_size = max(1, int(episode.inventory_slots))
    service_ticks = (
        (gather_duration + ACTION_VISIBILITY_TICKS) * batch_size
        + (
            process_duration
            + ACTION_VISIBILITY_TICKS
            + DEPOSIT_DURATION_TICKS
            + ACTION_VISIBILITY_TICKS
        ) * batch_size
    )
    cycle_ticks_nominal = travel_ticks_round_trip + service_ticks
    yield_units = processed_units_per_cycle(node) * batch_size

    terrain = terrain_at_tick(episode, node.zone_id, access_start, resolved_disasters)
    move_energy = float(episode.params["base_move_cost"]) * round_trip_distance * terrain_energy_multiplier(terrain)
    gather_cost = float(episode.params["base_gather_cost"]) * node.harvest_noise * batch_size
    process_cost = float(episode.params["base_process_cost"]) * batch_size
    cycle_energy_cost = move_energy + gather_cost + process_cost
    # Energy regenerates while the agent is at the outpost processing and
    # depositing. With a batched trip that's N * (process_duration + deposit)
    # ticks of in-outpost time.
    cycle_energy_regen = episode.energy_regen_rate * (
        process_duration
        + ACTION_VISIBILITY_TICKS
        + DEPOSIT_DURATION_TICKS
        + ACTION_VISIBILITY_TICKS
    ) * batch_size

    energy_feasible = True
    startup_recharge_ticks = 0
    recharge_ticks: int | None = 0
    thermal_subsystem = episode.subsystems["thermal"]
    power_subsystem = episode.subsystems["power"]
    if cycle_energy_cost > episode.max_energy + 1e-9:
        energy_feasible = False
        notes.append(
            f"cycle energy cost {cycle_energy_cost:.2f} exceeds agent max energy {episode.max_energy:.2f}"
        )
        recharge_ticks = None
    else:
        if cycle_energy_cost > episode.initial_energy + 1e-9:
            if episode.energy_regen_rate <= 0.0:
                energy_feasible = False
                notes.append(
                    f"cycle energy cost {cycle_energy_cost:.2f} exceeds initial energy {episode.initial_energy:.2f} and no recharge is available"
                )
                recharge_ticks = None
            else:
                startup_recharge_ticks = int(
                    math.ceil((cycle_energy_cost - episode.initial_energy) / episode.energy_regen_rate)
                )
                if not subsystem_is_operational_through_tick(
                    thermal_subsystem,
                    episode,
                    startup_recharge_ticks,
                ):
                    energy_feasible = False
                    recharge_ticks = None
                    notes.append(
                        "first cycle requires startup recharge at the outpost, but thermal is offline before that recharge can complete"
                    )
                else:
                    notes.append(
                        f"first cycle requires {startup_recharge_ticks} startup recharge ticks at the outpost"
                    )
        net_deficit = cycle_energy_cost - cycle_energy_regen
        if energy_feasible and net_deficit > 1e-9:
            if episode.energy_regen_rate <= 0.0:
                energy_feasible = False
                recharge_ticks = None
                notes.append("cycle is not energy-sustainable because recharge rate is zero")
            else:
                recharge_ticks = int(math.ceil(net_deficit / episode.energy_regen_rate))

    # With batched gathers, first process happens after travel_out + N
    # gathers + travel_back (the full round trip + all gathers at the node).
    first_process_tick = (
        access_start
        + startup_recharge_ticks
        + travel_ticks_round_trip
        + gather_duration * batch_size
    )
    if energy_feasible and not subsystem_is_operational_through_tick(
        power_subsystem,
        episode,
        first_process_tick,
    ):
        energy_feasible = False
        recharge_ticks = None
        notes.append(
            "processing station is offline before the first process tick because power depletes first"
        )

    cycle_ticks_effective = (
        cycle_ticks_nominal + startup_recharge_ticks + (recharge_ticks or 0)
        if energy_feasible and recharge_ticks is not None
        else None
    )
    first_deposit_tick = (
        access_start + startup_recharge_ticks + cycle_ticks_nominal
        if energy_feasible
        else None
    )

    if access_end is not None and first_deposit_tick is not None and first_deposit_tick >= access_end:
        notes.append("resource access ends before the first processed deposit lands")

    return CandidateAnalysis(
        node_id=node.node_id,
        zone_id=node.zone_id,
        source=node.source,
        resource_type=node.resource_type,
        lane=node.lane,
        first_access_tick=access_start,
        access_end_tick=access_end,
        first_deposit_tick=first_deposit_tick,
        round_trip_distance=round_trip_distance,
        travel_ticks_round_trip=travel_ticks_round_trip,
        service_ticks=service_ticks,
        cycle_ticks_nominal=cycle_ticks_nominal,
        startup_recharge_ticks=startup_recharge_ticks,
        recharge_ticks=recharge_ticks,
        cycle_ticks_effective=cycle_ticks_effective,
        yield_units_per_cycle=yield_units,
        move_energy=move_energy,
        cycle_energy_cost=cycle_energy_cost,
        cycle_energy_regen=cycle_energy_regen,
        energy_feasible=energy_feasible,
        optimistic_processed_supply_upper=supply_upper,
        notes=notes,
    )


def build_event_ticks(
    episode: Episode,
    candidates: list[CandidateAnalysis],
    resolved_disasters: list[ResolvedDisaster],
) -> list[int]:
    ticks = {0, episode.horizon_ticks}
    for candidate in candidates:
        if candidate.first_access_tick is not None:
            ticks.add(candidate.first_access_tick)
        if candidate.access_end_tick is not None:
            ticks.add(candidate.access_end_tick)
        if candidate.first_deposit_tick is not None:
            ticks.add(candidate.first_deposit_tick)
    for disaster in resolved_disasters:
        ticks.add(disaster.tick)
    for subsystem in episode.subsystems.values():
        depletion_tick = subsystem_buffer_depletion_tick(subsystem, episode)
        if depletion_tick is not None:
            ticks.add(int(depletion_tick))
    return sorted(tick for tick in ticks if 0 <= tick <= episode.horizon_ticks)


def allocate_lane_horizon(
    required_units: float,
    candidates: list[CandidateAnalysis],
    process_duration: int,
    horizon_ticks: int,
) -> tuple[float | None, list[dict[str, Any]], float]:
    if required_units <= 0.0:
        return 0.0, [], 0.0

    viable: list[tuple[float, CandidateAnalysis]] = []
    for candidate in candidates:
        if (
            not candidate.energy_feasible
            or candidate.cycle_ticks_effective is None
            or candidate.yield_units_per_cycle is None
            or candidate.first_deposit_tick is None
            or candidate.optimistic_processed_supply_upper <= 0.0
        ):
            continue
        candidate_end = (
            candidate.access_end_tick
            if candidate.access_end_tick is not None
            else horizon_ticks
        )
        available_ticks = max(0.0, candidate_end - candidate.first_deposit_tick)
        if available_ticks <= 0.0:
            continue
        unit_agent_cost = candidate.cycle_ticks_effective / (
            candidate.yield_units_per_cycle * available_ticks
        )
        viable.append((unit_agent_cost, candidate))

    viable.sort(key=lambda item: item[0])
    remaining = required_units
    total_agents = 0.0
    allocation: list[dict[str, Any]] = []

    for unit_agent_cost, candidate in viable:
        if remaining <= 1e-9:
            break
        candidate_end = (
            candidate.access_end_tick
            if candidate.access_end_tick is not None
            else horizon_ticks
        )
        available_ticks = max(0.0, candidate_end - candidate.first_deposit_tick)
        take_units = min(remaining, candidate.optimistic_processed_supply_upper)
        agent_equiv = take_units * unit_agent_cost
        processing_load = take_units * process_duration / (
            candidate.yield_units_per_cycle * available_ticks
        )
        allocation.append(
            {
                "node_id": candidate.node_id,
                "zone_id": candidate.zone_id,
                "units": take_units,
                "agent_equivalents": agent_equiv,
                "processing_slots": processing_load,
            }
        )
        total_agents += agent_equiv
        remaining -= take_units

    if remaining > 1e-9:
        return None, allocation, remaining
    return total_agents, allocation, 0.0


def analyze_lane(
    episode: Episode,
    lane: str,
    candidates: list[CandidateAnalysis],
    event_ticks: list[int],
) -> LaneReport:
    subsystem = episode.subsystems[lane]
    horizon = episode.horizon_ticks
    subsystem_units = subsystem_required_units(episode, subsystem, horizon)
    extraction_units = extraction_required_for_lane(episode, lane)
    output_required_units = subsystem_units + extraction_units
    buffer_depletion_tick = subsystem_buffer_depletion_tick(subsystem, episode)
    optimistic_supply = sum(candidate.optimistic_processed_supply_upper for candidate in candidates)
    earliest_first_deposit = min(
        (
            candidate.first_deposit_tick
            for candidate in candidates
            if candidate.first_deposit_tick is not None
        ),
        default=None,
    )

    snapshots: list[LaneSnapshot] = []
    steady_state_agents_required_max = 0.0
    processing_slots_required_max = 0.0
    best_snapshot_candidate: CandidateAnalysis | None = None
    best_snapshot_cost = math.inf
    failures: list[str] = []
    notes: list[str] = []

    for start_tick, end_tick in zip(event_ticks, event_ticks[1:]):
        if end_tick <= start_tick:
            continue
        if buffer_depletion_tick is None or end_tick <= buffer_depletion_tick + 1e-9:
            required_rate = 0.0
        else:
            required_rate = subsystem.drain_rate * drain_multiplier_at_tick(episode, end_tick - 1)
        active: list[CandidateAnalysis] = []
        for candidate in candidates:
            if (
                not candidate.energy_feasible
                or candidate.cycle_ticks_effective is None
                or candidate.yield_units_per_cycle is None
                or candidate.first_access_tick is None
                or candidate.first_access_tick > start_tick
            ):
                continue
            access_end = candidate.access_end_tick if candidate.access_end_tick is not None else horizon
            if access_end <= start_tick:
                continue
            if candidate.first_deposit_tick is None or candidate.first_deposit_tick >= end_tick:
                continue
            active.append(candidate)

        snapshot_failures: list[str] = []
        snapshot_notes: list[str] = []
        active_candidate_id: str | None = None
        steady_agents: float | None = None
        processing_slots: float | None = None
        if required_rate > 0.0:
            if not active:
                snapshot_failures.append(
                    f"no active {lane} candidate can sustain the interval {start_tick}..{end_tick}"
                )
            else:
                chosen = min(
                    active,
                    key=lambda candidate: candidate.cycle_ticks_effective / candidate.yield_units_per_cycle,  # type: ignore[arg-type]
                )
                active_candidate_id = chosen.node_id
                steady_agents = (
                    required_rate * chosen.cycle_ticks_effective / chosen.yield_units_per_cycle
                )
                processing_slots = (
                    required_rate * int(episode.params["process_duration"]) / chosen.yield_units_per_cycle
                )
                steady_state_agents_required_max = max(
                    steady_state_agents_required_max, steady_agents
                )
                processing_slots_required_max = max(
                    processing_slots_required_max, processing_slots
                )
                unit_cost = chosen.cycle_ticks_effective / chosen.yield_units_per_cycle
                if unit_cost < best_snapshot_cost:
                    best_snapshot_cost = unit_cost
                    best_snapshot_candidate = chosen
                if lane != "thermal" and (
                    (chosen.startup_recharge_ticks or 0) > 0 or (chosen.recharge_ticks or 0) > 0
                ):
                    snapshot_notes.append(
                        "energy recharge assumes the outpost thermal system remains online"
                    )

        snapshots.append(
            LaneSnapshot(
                start_tick=start_tick,
                end_tick=end_tick,
                active_candidate_id=active_candidate_id,
                required_rate=required_rate,
                steady_state_agents_required=steady_agents,
                processing_slots_required=processing_slots,
                failures=snapshot_failures,
                notes=snapshot_notes,
            )
        )

    selected_candidate = best_snapshot_candidate
    horizon_agents_required, horizon_allocation, unmet_units = allocate_lane_horizon(
        required_units=output_required_units,
        candidates=candidates,
        process_duration=int(episode.params["process_duration"]),
        horizon_ticks=horizon,
    )
    if horizon_allocation:
        selected_id = str(horizon_allocation[0]["node_id"])
        selected_candidate = next(
            (candidate for candidate in candidates if candidate.node_id == selected_id),
            selected_candidate,
        )

    if output_required_units > 0.0 and not candidates:
        failures.append("no resource nodes exist for this lane")
    if output_required_units > 0.0 and earliest_first_deposit is None:
        failures.append("no candidate can deliver a first deposit within the horizon")
    if (
        output_required_units > 0.0
        and buffer_depletion_tick is not None
        and earliest_first_deposit is not None
        and earliest_first_deposit > buffer_depletion_tick + 1e-9
    ):
        failures.append(
            f"first deposit at tick {earliest_first_deposit} misses buffer depletion at tick {buffer_depletion_tick:.1f}"
        )
    if output_required_units > 0.0 and optimistic_supply + 1e-9 < output_required_units:
        failures.append(
            f"optimistic processed supply upper bound {optimistic_supply:.1f} is below required {output_required_units:.1f}"
        )
    if output_required_units > 0.0 and unmet_units > 1e-9:
        failures.append(
            f"viable horizon allocation only covers {output_required_units - unmet_units:.1f} of {output_required_units:.1f} required units"
        )
    for snapshot in snapshots:
        failures.extend(snapshot.failures)
        notes.extend(snapshot.notes)

    for candidate in candidates:
        if not candidate.energy_feasible:
            notes.append(f"{candidate.node_id}: energy-infeasible")

    return LaneReport(
        lane=lane,
        subsystem_demand_units=subsystem_units,
        extraction_required_units=extraction_units,
        output_required_units=output_required_units,
        buffer_depletion_tick=buffer_depletion_tick,
        optimistic_processed_supply_upper=optimistic_supply,
        earliest_first_deposit_tick=earliest_first_deposit,
        steady_state_agents_required_max=(
            steady_state_agents_required_max if snapshots else None
        ),
        horizon_agents_required=horizon_agents_required,
        processing_slots_required_max=(
            processing_slots_required_max if snapshots else None
        ),
        selected_candidate=selected_candidate,
        candidates=candidates,
        snapshots=snapshots,
        horizon_allocation=horizon_allocation,
        failures=failures,
        notes=notes,
    )


def unsupported_scenario_criteria(episode: Episode) -> list[str]:
    unsupported: list[str] = []
    for criterion in episode.scenario_criteria:
        criterion_type = criterion.get("type")
        if criterion_type in {"survive_ticks", "maintain_throughput", "recover_from_plague"}:
            continue
        unsupported.append(str(criterion_type))
    return unsupported


def build_phase_timeline(
    lane_reports: dict[str, LaneReport],
    resolved_disasters: list[ResolvedDisaster],
) -> list[PhaseEvent]:
    events: list[PhaseEvent] = []
    for lane, lane_report in lane_reports.items():
        first_access = min(
            (
                candidate.first_access_tick
                for candidate in lane_report.candidates
                if candidate.first_access_tick is not None
            ),
            default=None,
        )
        if first_access is not None:
            events.append(PhaseEvent(first_access, f"{lane} resources first accessible"))
    for lane_report in lane_reports.values():
        for candidate in lane_report.candidates:
            if candidate.resource_type == "cryo_crystal" and candidate.access_end_tick is not None:
                events.append(PhaseEvent(candidate.access_end_tick, "cryo crystal access ends"))
    for disaster in resolved_disasters:
        events.append(PhaseEvent(disaster.tick, f"disaster {disaster.disaster_id}: {disaster.effect_type}"))
    seen: set[tuple[int, str]] = set()
    deduped: list[PhaseEvent] = []
    for event in sorted(events, key=lambda item: (item.tick, item.label)):
        key = (event.tick, event.label)
        if key not in seen:
            seen.add(key)
            deduped.append(event)
    return deduped


def analyze_corruption_budget(
    episode: Episode,
    lane_report: LaneReport,
    resolved_disasters: list[ResolvedDisaster],
) -> CorruptionBudgetReport | None:
    if lane_report.lane != "biofilter" or not lane_report.horizon_allocation:
        return None

    allocation_entries: list[tuple[dict[str, Any], CandidateAnalysis]] = []
    for entry in lane_report.horizon_allocation:
        candidate = next(
            (candidate for candidate in lane_report.candidates if candidate.node_id == entry["node_id"]),
            None,
        )
        if candidate is not None:
            allocation_entries.append((entry, candidate))
    if not allocation_entries:
        return None

    notes: list[str] = []
    gather_ticks = int(episode.params["gather_duration"])
    process_ticks = int(episode.params["process_duration"])
    outpost_ticks_per_cycle = (
        process_ticks
        + ACTION_VISIBILITY_TICKS
        + DEPOSIT_DURATION_TICKS
        + ACTION_VISIBILITY_TICKS
    )
    required_cycles = 0.0
    infinite_budget = False
    team_cycles_before_onset = 0.0
    primary_candidate = allocation_entries[0][1] if len(allocation_entries) == 1 else None

    representative_bio_activity: float | None = None
    representative_gain: float | None = None
    representative_decay: float | None = None
    representative_net: float | None = None
    representative_cycles: float | None = None

    for entry, candidate in allocation_entries:
        if (
            candidate.first_access_tick is None
            or candidate.travel_ticks_round_trip is None
            or candidate.yield_units_per_cycle is None
        ):
            continue
        field_ticks_per_cycle = (
            candidate.travel_ticks_round_trip
            + gather_ticks
            + ACTION_VISIBILITY_TICKS
        )
        bio_activity = bio_activity_at_tick(
            episode,
            candidate.zone_id,
            candidate.first_access_tick,
            resolved_disasters,
        )
        exposure_gain = 0.0
        if bio_activity > episode.corruption["exposure_threshold"]:
            exposure_gain = field_ticks_per_cycle * bio_activity * episode.corruption["base_rate"]
        exposure_decay = outpost_ticks_per_cycle * FIXED_EXPOSURE_DECAY_RATE
        net_exposure = max(0.0, exposure_gain - exposure_decay)
        required_cycles += entry["units"] / candidate.yield_units_per_cycle

        if representative_bio_activity is None:
            representative_bio_activity = bio_activity
            representative_gain = exposure_gain
            representative_decay = exposure_decay
            representative_net = net_exposure

        if net_exposure <= 1e-12:
            infinite_budget = True
            representative_cycles = None
            notes.append(
                f"{candidate.node_id}: cycle exposure does not accumulate toward onset under the closed-form bound"
            )
            continue

        cycles_before_onset = math.floor(episode.corruption["onset_threshold"] / net_exposure)
        representative_cycles = float(cycles_before_onset)
        team_cycles_before_onset += cycles_before_onset * entry["agent_equivalents"]

    if len(allocation_entries) > 1:
        notes.append(
            f"aggregate corruption budget computed across {len(allocation_entries)} allocated biofilter nodes"
        )
    configured_decay = episode.corruption.get("decay_rate")
    if not math.isclose(
        FIXED_EXPOSURE_DECAY_RATE,
        configured_decay if configured_decay is not None else FIXED_EXPOSURE_DECAY_RATE,
        rel_tol=0.0,
        abs_tol=1e-12,
    ):
        notes.append(
            "engine uses a fixed exposure decay rate from BiosphereExposure::default instead of config.corruption.decay_rate"
        )

    structural_timer = False
    team_budget_value: float | None
    if infinite_budget:
        team_budget_value = None
    else:
        team_budget_value = team_cycles_before_onset
        structural_timer = required_cycles > team_cycles_before_onset + 1e-9

    return CorruptionBudgetReport(
        node_id=primary_candidate.node_id if primary_candidate else None,
        zone_id=primary_candidate.zone_id if primary_candidate else None,
        bio_activity=representative_bio_activity,
        exposure_decay_rate_used=FIXED_EXPOSURE_DECAY_RATE,
        exposure_decay_rate_configured=configured_decay,
        exposure_gain_per_cycle=representative_gain,
        exposure_decay_per_cycle=representative_decay,
        net_exposure_per_cycle=representative_net,
        cycles_before_onset=representative_cycles,
        required_cycles_for_horizon=required_cycles,
        team_cycles_before_onset=team_budget_value,
        structural_timer=structural_timer,
        notes=notes,
    )


def analyze_episode(episode: Episode) -> ConfigReport:
    resolved_disasters, unsupported_disasters = resolve_deterministic_disasters(episode)
    do_nothing_report = simulate_do_nothing(episode, resolved_disasters)
    all_candidates = [
        static_candidate_analysis(episode, node, resolved_disasters)
        for node in expand_resource_instances(episode, resolved_disasters)
    ]
    event_ticks = build_event_ticks(episode, all_candidates, resolved_disasters)
    if len(event_ticks) < 2:
        event_ticks = [0, episode.horizon_ticks]

    lane_reports = {
        lane: analyze_lane(
            episode,
            lane,
            [candidate for candidate in all_candidates if candidate.lane == lane],
            event_ticks,
        )
        for lane in ("thermal", "power", "biofilter")
    }

    snapshots: list[SnapshotReport] = []
    failures: list[str] = []
    notes: list[str] = []
    max_total_agents = 0.0
    max_total_processing = 0.0
    min_slack = math.inf
    min_slack_label = "none"

    interval_count = min(len(report.snapshots) for report in lane_reports.values()) if lane_reports else 0
    for index in range(interval_count):
        start_tick = lane_reports["thermal"].snapshots[index].start_tick
        end_tick = lane_reports["thermal"].snapshots[index].end_tick
        total_agents = 0.0
        total_processing = 0.0
        snapshot_failures: list[str] = []
        snapshot_notes: list[str] = []
        for lane, lane_report in lane_reports.items():
            snapshot = lane_report.snapshots[index]
            for failure in snapshot.failures:
                snapshot_notes.append(f"{lane}: {failure}")
            if snapshot.steady_state_agents_required is not None:
                total_agents += snapshot.steady_state_agents_required
            if snapshot.processing_slots_required is not None:
                total_processing += snapshot.processing_slots_required

        total_agents_value: float | None = total_agents if snapshot_failures == [] or total_agents >= 0.0 else None
        total_processing_value: float | None = total_processing if snapshot_failures == [] or total_processing >= 0.0 else None

        if total_agents > episode.agent_count + 1e-9:
            snapshot_failures.append(
                f"interval {start_tick}..{end_tick}: total steady-state agent requirement {total_agents:.2f} exceeds agent count {episode.agent_count}"
            )
        if total_processing > episode.processing_slots + 1e-9:
            snapshot_failures.append(
                f"interval {start_tick}..{end_tick}: processing-slot requirement {total_processing:.2f} exceeds slot count {episode.processing_slots}"
            )

        max_total_agents = max(max_total_agents, total_agents)
        max_total_processing = max(max_total_processing, total_processing)
        if episode.agent_count > 0:
            slack = (episode.agent_count - total_agents) / episode.agent_count
            if slack < min_slack:
                min_slack = slack
                min_slack_label = f"agents@{start_tick}..{end_tick}"
        if episode.processing_slots > 0:
            slack = (episode.processing_slots - total_processing) / episode.processing_slots
            if slack < min_slack:
                min_slack = slack
                min_slack_label = f"processing@{start_tick}..{end_tick}"

        snapshots.append(
            SnapshotReport(
                start_tick=start_tick,
                end_tick=end_tick,
                total_agents_required=total_agents_value,
                total_processing_slots_required=total_processing_value,
                failures=snapshot_failures,
                notes=snapshot_notes,
            )
        )
        failures.extend(snapshot_failures)

    for lane, lane_report in lane_reports.items():
        failures.extend(f"{lane}: {failure}" for failure in lane_report.failures)
        notes.extend(f"{lane}: {note}" for note in lane_report.notes)
        if lane_report.buffer_depletion_tick and lane_report.earliest_first_deposit_tick is not None:
            slack = (
                lane_report.buffer_depletion_tick - lane_report.earliest_first_deposit_tick
            ) / lane_report.buffer_depletion_tick
            if slack < min_slack:
                min_slack = slack
                min_slack_label = f"{lane}_buffer_race"
        if (
            lane_report.horizon_agents_required is not None
            and episode.agent_count > 0
        ):
            slack = (episode.agent_count - lane_report.horizon_agents_required) / episode.agent_count
            if slack < min_slack:
                min_slack = slack
                min_slack_label = f"{lane}_horizon_allocation"

    extraction_report = None
    if episode.mode == "extraction" and episode.extraction:
        extraction_failures: list[str] = []
        for lane, lane_report in lane_reports.items():
            if lane_report.extraction_required_units > 0 and lane_report.failures:
                extraction_failures.append(
                    f"{lane}: extraction demand is not supported by the static lane capacity"
                )
        extraction_agents = 0.0
        extraction_slots = 0.0
        for lane_report in lane_reports.values():
            if lane_report.extraction_required_units <= 0:
                continue
            extraction_agents += sum(
                float(entry["agent_equivalents"]) for entry in lane_report.horizon_allocation
            )
            extraction_slots += sum(
                float(entry["processing_slots"]) for entry in lane_report.horizon_allocation
            )
        if extraction_agents > episode.agent_count + 1e-9:
            extraction_failures.append(
                "joint extraction allocation exceeds available agents"
            )
        if extraction_slots > episode.processing_slots + 1e-9:
            extraction_failures.append(
                "joint extraction allocation exceeds available processing slots"
            )
        extraction_report = ExtractionReport(
            required={
                "thermal": extraction_required_for_lane(episode, "thermal"),
                "power": extraction_required_for_lane(episode, "power"),
                "biofilter": extraction_required_for_lane(episode, "biofilter"),
            },
            completion_supported=not extraction_failures,
            total_agent_equivalents=extraction_agents,
            total_processing_slots=extraction_slots,
            failures=extraction_failures,
        )
        failures.extend(extraction_failures)
        max_total_agents = max(max_total_agents, extraction_agents)
        max_total_processing = max(max_total_processing, extraction_slots)
        if episode.agent_count > 0:
            slack = (episode.agent_count - extraction_agents) / episode.agent_count
            if slack < min_slack:
                min_slack = slack
                min_slack_label = "extraction_agents"
        if episode.processing_slots > 0:
            slack = (episode.processing_slots - extraction_slots) / episode.processing_slots
            if slack < min_slack:
                min_slack = slack
                min_slack_label = "extraction_processing"

    unsupported_criteria = unsupported_scenario_criteria(episode) if episode.mode == "scenario" else []
    if unsupported_criteria:
        notes.append(
            "unsupported scenario criteria not included in the verdict: "
            + ", ".join(sorted(unsupported_criteria))
        )

    corruption_budget = analyze_corruption_budget(
        episode,
        lane_reports["biofilter"],
        resolved_disasters,
    )
    if corruption_budget and corruption_budget.structural_timer:
        failures.append(
            "biofilter corruption budget is structurally insufficient under the closed-form bound"
        )

    unsupported_limitations: list[str] = []
    if unsupported_disasters:
        notes.extend(unsupported_disasters)
        unsupported_limitations.extend(unsupported_disasters)
    if unsupported_criteria:
        unsupported_limitations.append(
            "unsupported scenario criteria not included in the verdict"
        )
    required_goods = sorted(
        item for item, quantity in episode.extraction_required_goods.items() if quantity > 0
    )
    if episode.mode == "extraction" and required_goods:
        limitation = (
            "extraction required_goods not included in the verdict: "
            + ", ".join(required_goods)
        )
        notes.append(limitation)
        unsupported_limitations.append(limitation)

    failures = list(dict.fromkeys(failures))
    notes = list(dict.fromkeys(notes))

    verdict = "feasible"
    binding_constraint = "none"
    if failures:
        verdict = "infeasible"
        binding_constraint = failures[0]
    elif unsupported_limitations:
        verdict = "marginal"
        binding_constraint = unsupported_limitations[0]
    elif min_slack < 0.10:
        verdict = "marginal"
        binding_constraint = min_slack_label

    return ConfigReport(
        path=str(episode.path),
        analysis_version="static-v2",
        mode=episode.mode,
        horizon_ticks=episode.horizon_ticks,
        agent_count=episode.agent_count,
        processing_slots=episode.processing_slots,
        verdict=verdict,
        binding_constraint=binding_constraint,
        deterministic_disasters=resolved_disasters,
        unsupported_disasters=unsupported_disasters,
        unsupported_scenario_criteria=unsupported_criteria,
        phase_timeline=build_phase_timeline(lane_reports, resolved_disasters),
        lane_reports=lane_reports,
        snapshots=snapshots,
        max_total_steady_state_agents_required=max_total_agents if snapshots else None,
        max_total_processing_slots_required=max_total_processing if snapshots else None,
        corruption_budget=corruption_budget,
        extraction_report=extraction_report,
        do_nothing_report=do_nothing_report,
        failures=failures,
        notes=notes,
    )


def analyze_path(path: Path) -> ConfigReport:
    return analyze_episode(load_episode(path))


def analyze_paths(paths: list[Path]) -> list[ConfigReport]:
    reports = [analyze_path(path) for path in paths]
    return sorted(reports, key=lambda report: report.path)


def _fmt(value: float | None) -> str:
    if value is None or not math.isfinite(value):
        return "n/a"
    return f"{value:.2f}"


def has_positive_demand(report: ConfigReport) -> bool:
    if report.extraction_report is not None and any(
        required > 0 for required in report.extraction_report.required.values()
    ):
        return True
    return any(
        lane_report.output_required_units > 0.0 for lane_report in report.lane_reports.values()
    )


def _format_do_nothing_line(report: ConfigReport) -> str | None:
    """One-line summary of the do-nothing (zero-agent) outpost sim.

    Returns None if the report is absent. Shows the first subsystem to
    deplete and time-to-loss (or 'survives' when integrity holds through
    horizon).
    """
    dn = report.do_nothing_report
    if dn is None:
        return None
    first_depletions = [
        (name, tick)
        for name, tick in (
            ("power", dn.power_depletion_tick),
            ("thermal", dn.thermal_depletion_tick),
            ("biofilter", dn.biofilter_depletion_tick),
        )
        if tick is not None
    ]
    first_depletions.sort(key=lambda x: x[1])
    if first_depletions:
        lane, lane_tick = first_depletions[0]
        first_part = f"first offline: {lane}@{lane_tick}"
    else:
        first_part = "no subsystem depletes"
    if dn.time_to_loss_tick is not None:
        ttl_part = f"loss@{dn.time_to_loss_tick}"
    else:
        ttl_part = f"survives (integrity={dn.final_integrity:.1f})"
    return f"do-nothing: {first_part}, {ttl_part}"


def render_console_report(reports: list[ConfigReport]) -> str:
    lines: list[str] = []
    for report in reports:
        lines.append(
            f"{report.verdict.upper():10s} {report.path} "
            f"(binding={report.binding_constraint}, max_agents={_fmt(report.max_total_steady_state_agents_required)})"
        )
        dn_line = _format_do_nothing_line(report)
        if dn_line is not None:
            lines.append(f"  {dn_line}")
        for failure in report.failures:
            lines.append(f"  - {failure}")
    return "\n".join(lines)


def render_markdown_report(reports: list[ConfigReport]) -> str:
    infeasible = [report for report in reports if report.verdict == "infeasible"]
    marginal = [report for report in reports if report.verdict == "marginal"]
    feasible = [report for report in reports if report.verdict == "feasible"]
    feasible_positive_demand = [report for report in feasible if has_positive_demand(report)]
    feasible_zero_demand = [report for report in feasible if not has_positive_demand(report)]

    lines: list[str] = []
    lines.append("# Thaw Static Playability Report")
    lines.append("")
    lines.append(f"Analyzed {len(reports)} episode TOMLs with the `static-v2` feasibility model.")
    lines.append("")
    lines.append("This report is deterministic and structural: it computes obvious necessary blockers from config arithmetic, thaw timing, deterministic disasters, energy bounds, and corruption bounds. It does not simulate runs.")
    lines.append("`feasible` means no modeled blocker was forced before horizon. Zero-demand horizons are broken out separately below, and unsupported mechanics are reported as `marginal` rather than counted as proven feasible.")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Verdict | Count |")
    lines.append("| --- | ---: |")
    lines.append(f"| Infeasible | {len(infeasible)} |")
    lines.append(f"| Marginal | {len(marginal)} |")
    lines.append(f"| Feasible | {len(feasible)} |")
    lines.append(f"| Feasible with positive demand | {len(feasible_positive_demand)} |")
    lines.append(f"| Feasible with zero forced demand | {len(feasible_zero_demand)} |")
    lines.append("")

    if infeasible:
        lines.append("## Infeasible Configs")
        lines.append("")
        for report in infeasible:
            lines.append(f"### `{report.path}`")
            lines.append("")
            lines.append(f"- Binding constraint: `{report.binding_constraint}`")
            lines.append(f"- Max total steady-state agents: `{_fmt(report.max_total_steady_state_agents_required)}` / `{report.agent_count}`")
            lines.append(f"- Max processing slots: `{_fmt(report.max_total_processing_slots_required)}` / `{report.processing_slots}`")
            for failure in report.failures[:8]:
                lines.append(f"- {failure}")
            lines.append("")

    if marginal:
        lines.append("## Marginal Configs")
        lines.append("")
        for report in marginal:
            lines.append(f"- `{report.path}`: binding `{report.binding_constraint}`")
        lines.append("")

    if feasible_zero_demand:
        lines.append("## Zero-Demand Feasible Configs")
        lines.append("")
        lines.append("These configs are structurally clear under the model, but no lane is forced to sustain positive throughput before horizon.")
        lines.append("")
        for report in feasible_zero_demand:
            lines.append(f"- `{report.path}`")
        lines.append("")

    lines.append("## All Configs")
    lines.append("")
    lines.append(
        "| Path | Verdict | Binding | Max Agents | Max Slots "
        "| Thermal \u21920 | Power \u21920 | Biofilter \u21920 "
        "| Do-nothing TTL | Final Integrity |"
    )
    lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for report in reports:
        dn = report.do_nothing_report
        if dn is None:
            thermal_cell = "n/a"
            power_cell = "n/a"
            biofilter_cell = "n/a"
            ttl_cell = "n/a"
            integrity_cell = "n/a"
        else:
            thermal_cell = f"{dn.thermal_depletion_tick}" if dn.thermal_depletion_tick is not None else "-"
            power_cell = f"{dn.power_depletion_tick}" if dn.power_depletion_tick is not None else "-"
            biofilter_cell = f"{dn.biofilter_depletion_tick}" if dn.biofilter_depletion_tick is not None else "-"
            if dn.time_to_loss_tick is not None:
                ttl_cell = f"{dn.time_to_loss_tick}"
                integrity_cell = "0.0"
            else:
                ttl_cell = "survives"
                integrity_cell = f"{dn.final_integrity:.1f}"
        lines.append(
            f"| `{report.path}` | `{report.verdict}` | `{report.binding_constraint}` "
            f"| `{_fmt(report.max_total_steady_state_agents_required)}` "
            f"| `{_fmt(report.max_total_processing_slots_required)}` "
            f"| {thermal_cell} | {power_cell} | {biofilter_cell} "
            f"| {ttl_cell} | {integrity_cell} |"
        )
    lines.append("")
    lines.append(
        "**Thermal/Power/Biofilter \u21920** = tick at which that subsystem's buffer "
        "first reaches 0 under the do-nothing (zero-agent) sim. "
        "`-` means the buffer never depletes (no drain or horizon too short)."
    )
    lines.append("")
    lines.append(
        "**Do-nothing TTL** = tick at which outpost integrity reaches 0 "
        "with zero agent deposits (from `simulate_do_nothing`). "
        "`survives` means integrity held through the horizon."
    )
    lines.append("")

    lines.append("## Per-Config Detail")
    lines.append("")
    for report in reports:
        lines.append(f"### `{report.path}`")
        lines.append("")
        lines.append(f"- Verdict: `{report.verdict}`")
        lines.append(f"- Binding constraint: `{report.binding_constraint}`")
        lines.append(f"- Max total steady-state agents: `{_fmt(report.max_total_steady_state_agents_required)}` / `{report.agent_count}`")
        lines.append(f"- Max total processing slots: `{_fmt(report.max_total_processing_slots_required)}` / `{report.processing_slots}`")
        lines.append(f"- Positive modeled demand before horizon: `{has_positive_demand(report)}`")
        if report.do_nothing_report is not None:
            dn = report.do_nothing_report
            ttl = (
                f"`{dn.time_to_loss_tick}`"
                if dn.time_to_loss_tick is not None
                else "`survives horizon`"
            )
            lines.append(
                f"- Do-nothing: time-to-loss {ttl}, "
                f"final integrity `{dn.final_integrity:.1f}`, "
                f"power depletes `{dn.power_depletion_tick}`, "
                f"thermal depletes `{dn.thermal_depletion_tick}`, "
                f"biofilter depletes `{dn.biofilter_depletion_tick}`"
            )
        if report.phase_timeline:
            lines.append(
                "- Phase timeline: "
                + "; ".join(f"{event.tick}:{event.label}" for event in report.phase_timeline[:8])
            )
        for lane_name, lane_report in report.lane_reports.items():
            lines.append(
                f"- `{lane_name}`: required `{lane_report.output_required_units:.1f}`, "
                f"supply upper `{lane_report.optimistic_processed_supply_upper:.1f}`, "
                f"first deposit `{lane_report.earliest_first_deposit_tick if lane_report.earliest_first_deposit_tick is not None else 'n/a'}`, "
                f"max steady agents `{_fmt(lane_report.steady_state_agents_required_max)}`"
            )
            if lane_report.selected_candidate is not None:
                candidate = lane_report.selected_candidate
                lines.append(
                    f"  candidate `{candidate.node_id}`: cycle nominal `{candidate.cycle_ticks_nominal}`, "
                    f"cycle effective `{candidate.cycle_ticks_effective}`, yield/cycle `{candidate.yield_units_per_cycle}`, "
                    f"energy cost `{_fmt(candidate.cycle_energy_cost)}`"
                )
            if lane_report.horizon_allocation:
                lines.append(
                    "  horizon allocation: "
                    + "; ".join(
                        f"{entry['node_id']}={entry['units']:.1f}u/{entry['agent_equivalents']:.2f}ae"
                        for entry in lane_report.horizon_allocation
                    )
                )
            for failure in lane_report.failures[:4]:
                lines.append(f"  failure: {failure}")
        if report.corruption_budget is not None:
            budget = report.corruption_budget
            lines.append(
                f"- Corruption budget: net exposure/cycle `{_fmt(budget.net_exposure_per_cycle)}`, "
                f"cycles before onset `{_fmt(budget.cycles_before_onset)}`, "
                f"team cycles before onset `{_fmt(budget.team_cycles_before_onset)}`, "
                f"required cycles `{_fmt(budget.required_cycles_for_horizon)}`, "
                f"structural_timer=`{budget.structural_timer}`"
            )
        if report.extraction_report is not None:
            lines.append(
                f"- Extraction coupling: agent_equivalents `{_fmt(report.extraction_report.total_agent_equivalents)}` / `{report.agent_count}`, "
                f"processing_slots `{_fmt(report.extraction_report.total_processing_slots)}` / `{report.processing_slots}`, "
                f"completion_supported=`{report.extraction_report.completion_supported}`"
            )
            for failure in report.extraction_report.failures[:4]:
                lines.append(f"  extraction failure: {failure}")
        for note in report.notes[:6]:
            lines.append(f"- Note: {note}")
        lines.append("")

    return "\n".join(lines)


def write_outputs(
    reports: list[ConfigReport],
    markdown_out: Path | None,
    json_out: Path | None,
) -> None:
    if markdown_out is not None:
        markdown_out.parent.mkdir(parents=True, exist_ok=True)
        markdown_out.write_text(render_markdown_report(reports))
    if json_out is not None:
        json_out.parent.mkdir(parents=True, exist_ok=True)
        json_out.write_text(
            json.dumps([report.to_dict() for report in reports], indent=2, sort_keys=True)
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze Thaw episode feasibility.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="analyze one or more TOML files or directories")
    analyze.add_argument("paths", nargs="+", help="TOML file(s) or directories to analyze")
    analyze.add_argument("--markdown-out", type=Path, help="write a Markdown report to this path")
    analyze.add_argument("--json-out", type=Path, help="write JSON results to this path")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command != "analyze":
        parser.error(f"unsupported command: {args.command}")

    input_paths = resolve_inputs(args.paths)
    if not input_paths:
        print("no TOML files found in the requested paths", file=sys.stderr)
        return 1

    reports = analyze_paths(input_paths)
    print(render_console_report(reports))
    write_outputs(reports, args.markdown_out, args.json_out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
