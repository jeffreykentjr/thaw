#!/usr/bin/env python3
"""DP-schedule replay agent.

Runs the DP scheduler on an episode, then dispatches the planned trip
actions in the real Rust sim via ZMQ. Serves as:
  1. A validation harness: detects sim/DP model divergence (terrain, energy,
     multi-hop pathing) that the analyzer's abstraction misses.
  2. A "perfect-planner / mechanical-executor" baseline above the heuristic.

The main loop is a trimmed version of the heuristic's one-action-per-tick
round-robin: idle_agents deque + pending{} tracker. The per-agent decision
function pops from a pre-computed queue built from the DP's schedule instead
of running a priority tree.

Intra-trip ordering (move -> gather x N -> move -> process x N -> deposit x N)
is preserved per agent. Round-boundary stagger (one action per tick across
agents) is absorbed by per-agent noop padding so later rounds do not start
before the DP's planned round_duration has elapsed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time as _time
import tomllib
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, _PROJECT_ROOT)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from openreward.server import (
    ThawEnvironment,
    ObserveParams,
    GatherParams,
    ProcessParams,
    DepositParams,
)

import config_feasibility as cf
import dp_schedule_optimizer as dp
from dp_schedule_optimizer import LaneTrip, ComboTrip, RoundInfo, RoundAction

# Shared helpers (single source of truth for the K-gate and the
# dispatch-time per-event reward block; mirrored by heuristic_agent.py).
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from _latency_gate import LatencyGate
from _dispatch_reward import (
    emit_dispatch_events,
    terminal_reward_for,
    terminal_reward_available,
)
from _episode_log import format_dispatch_line
from planner_guidance import GuidedMantleAdapter, expected_action_arguments

# Sim-side blocking action types (shared with heuristic).
_BLOCKING_ACTION_TYPES = frozenset({"move", "gather", "process", "build", "repair", "repel"})
MOVE_POLL_INTERVAL = 60
# movement_speed the base MOVE_POLL_INTERVAL was tuned against; the runtime
# poll cadence scales as base_speed / movement_speed.
#
# #245: unlike heuristic_agent, dp_replay does NOT consult this scaled value to
# decide when a move has arrived. Its pending-resolution loop recognizes arrival
# from last_action_outcome (it acts the tick after the move completes), so the
# scaled interval only feeds the diagnostic expected_tick field in the trace (a
# nominal completion estimate, never read back) and never gates dispatch
# timing. This is deliberate: honoring a
# poll-interval deadline here would import the heuristic's off-by-one idle
# (#229) into the roofline. Do not wire expected_tick into the pending loop.
MOVE_POLL_BASE_MOVEMENT_SPEED = 0.5
MOVE_POLL_FLOOR_TICKS = 3


def default_aws_profile() -> str | None:
    """The AWS profile from the environment, or None for boto3's own default.

    This was hard-coded to one operator's SSO profile, which named the
    organisation inside an anonymized supplementary bundle and was wrong for
    anyone else running this.
    """
    return (os.environ.get("THAW_AWS_PROFILE")
            or os.environ.get("AWS_PROFILE") or None)


def move_poll_interval_for(movement_speed) -> int:
    try:
        speed = float(movement_speed)
    except (TypeError, ValueError):
        speed = 0.0
    if speed <= 0.0:
        return MOVE_POLL_INTERVAL
    scaled = round(MOVE_POLL_INTERVAL * MOVE_POLL_BASE_MOVEMENT_SPEED / speed)
    return max(MOVE_POLL_FLOOR_TICKS, scaled)
NOOP_SKIP_TICKS = 12
OBS_SNAPSHOT_TICK_BUCKET = 500
DRIFT_THRESHOLD_TICKS = 5
GUIDED_SCHEDULE_SHA256 = (
    "dc0d5e12fea5655b95f7ac43f0215bd86699494cbe845485aa6453a97508eebb"
)
GUIDANCE_REQUEST_TIMEOUT_SECONDS = 180.0

_FALLBACK_ACTION_DURATIONS = {
    "gather": 5,
    "process": 5,
    "repel": 60,
    "build_field_station": 120,
    "build_comm_relay": 120,
    "repair": 60,
}


class ObservationRefreshError(RuntimeError):
    """Raised when the simulator bridge cannot provide a complete fresh view."""


def compute_round_overruns(
    round_last_dispatch: dict[int, int],
    round_end_ticks: list[int],
    tolerance_ticks: int = 0,
) -> tuple[int, int]:
    """Count schedule rounds whose last dispatch exceeded their end tick.

    Returns (overrun_rounds, max_overrun_ticks). A dispatch past the
    round's end_tick means the executor was still issuing that round's
    planned work after the DP said the round was over: replay divergence,
    gated hard at overrun_rounds == 0 (#197).

    tolerance_ticks admits a declared allowance for the fixed per-action
    serialization lag (one tick for the sim to process a dispatch, one
    for the outcome observation, per queued agent). That lag does not
    shrink with tick_compression while round lengths do, so on
    compressed configs (phase-1 level configs, rounds of ~40-80 ticks)
    a benign few-tick tail overrun would otherwise be mislabeled as
    plan divergence. The default stays 0 (strict); a campaign that
    relaxes it must preregister the value (docs/experiments/
    phase1_design.md fixes 3 * agent_count). max_overrun_ticks is
    always the raw maximum, ignoring the tolerance, so reports stay
    honest about observed lag.
    """
    overruns = [
        last_tick - round_end_ticks[round_idx]
        for round_idx, last_tick in round_last_dispatch.items()
        if 0 <= round_idx < len(round_end_ticks)
        and last_tick > round_end_ticks[round_idx]
    ]
    beyond_tolerance = [gap for gap in overruns if gap > tolerance_ticks]
    return len(beyond_tolerance), max(overruns, default=0)


def require_registered_duration(
    req_name: str, action_durations: dict[str, int]
) -> int:
    """Fail loud on blocking action types with no registered duration.

    A new blocking action type that silently fell back to a fixed
    watchdog deadline would stall pending-outcome polling for ~2000
    ticks before resolving (#139). Mirrored by heuristic_agent.py.
    """
    if req_name not in action_durations:
        raise ValueError(
            f"blocking action type '{req_name}' has no registered "
            f"duration; register it in the action_durations table"
        )
    return action_durations[req_name]


def validate_observation_snapshot(
    latest: dict[int, dict],
    agent_count: int,
    *,
    min_tick: int | None = None,
    require_coherent: bool = False,
) -> dict[int, dict]:
    """Validate that a bridge snapshot covers every expected agent and tick."""
    expected_ids = set(range(agent_count))
    if set(latest) != expected_ids:
        raise ObservationRefreshError(
            f"incomplete observation snapshot: expected agents "
            f"{sorted(expected_ids)}, got {sorted(latest)}"
        )
    ticks = []
    for agent_id in range(agent_count):
        tick = latest[agent_id].get("tick")
        if isinstance(tick, bool) or not isinstance(tick, int):
            raise ObservationRefreshError(
                f"agent {agent_id} has invalid observation tick: {tick!r}"
            )
        ticks.append(tick)
    if min_tick is not None and min(ticks) < min_tick:
        raise ObservationRefreshError(
            f"stale observation snapshot: minimum tick {min(ticks)} "
            f"is below required tick {min_tick}"
        )
    if require_coherent and max(ticks) != min(ticks):
        raise ObservationRefreshError(
            f"incoherent observation ticks: {ticks}"
        )
    return latest


def wait_for_observation_tick(
    env,
    *,
    agent_count: int,
    min_tick: int,
    timeout_s: float = 2.0,
    require_coherent: bool = False,
) -> dict[int, dict]:
    """Wait for a complete bridge snapshot at or beyond ``min_tick``."""
    deadline = _time.monotonic() + timeout_s
    latest = env.bridge.get_all_latest()
    while _time.monotonic() < deadline:
        latest = env.bridge.get_all_latest()
        if len(latest) == agent_count:
            ticks = [obs.get("tick", 0) for obs in latest.values()]
            if min(ticks) >= min_tick and (
                not require_coherent or max(ticks) == min(ticks)
            ):
                return validate_observation_snapshot(
                    latest,
                    agent_count,
                    min_tick=min_tick,
                    require_coherent=require_coherent,
                )
        if env._check_finished():
            return latest
        _time.sleep(0.001)
    validate_observation_snapshot(
        latest,
        agent_count,
        min_tick=min_tick,
        require_coherent=require_coherent,
    )
    raise AssertionError("unreachable")


def wait_for_complete_observations(
    env,
    *,
    agent_count: int,
    timeout_s: float = 2.0,
) -> dict[int, dict]:
    """Wait for a complete snapshot without advancing the simulation."""
    deadline = _time.monotonic() + timeout_s
    latest = env.bridge.get_all_latest()
    last_error = None
    while _time.monotonic() < deadline:
        latest = env.bridge.get_all_latest()
        try:
            return validate_observation_snapshot(latest, agent_count)
        except ObservationRefreshError as exc:
            last_error = exc
        if env._check_finished():
            raise ObservationRefreshError(
                "simulator terminated before all initial observations arrived"
            ) from last_error
        _time.sleep(0.001)
    raise ObservationRefreshError(
        f"timed out waiting for complete observations: {last_error}"
    ) from last_error


def refresh_initial_observations(
    env,
    *,
    agent_count: int,
    synchronous: bool,
    tick_period: float,
    first_wait_s: float | None = None,
) -> dict[int, dict]:
    """A complete observation snapshot for the first dispatch.

    env.setup() already ran the first tick in synchronous mode, so wait for
    its observations first. Advancing while some were still in flight ran a
    second tick before the first dispatch, and under load the replay then
    dispatched a tick late (the startup race behind issue #292). Advance one
    tick only when they never arrive.
    """
    if first_wait_s is None:
        first_wait_s = max(5.0, tick_period * 30)
    try:
        return wait_for_complete_observations(
            env, agent_count=agent_count, timeout_s=first_wait_s,
        )
    except ObservationRefreshError:
        if not synchronous:
            raise
    resp = env.bridge.request_advance_ticks(1)
    if resp.get("status") != "ok":
        raise ObservationRefreshError(f"initial advance_ticks response: {resp}")
    return wait_for_complete_observations(
        env, agent_count=agent_count, timeout_s=max(2.0, tick_period * 30),
    )


def dispatch_adherent_action(
    queue: list,
    spec,
    bridge,
    agent_id: int,
    payload: object,
) -> None:
    """Dispatch first, then consume the planner command on bridge success."""
    bridge.send_action(agent_id, payload)
    if queue and queue[0] is spec:
        queue.pop(0)


def guidance_result_precedence(decision, env) -> tuple[str | None, str | None, Any]:
    """Apply controller failures before a terminal reached during inference."""
    if not decision.adherence:
        return decision.status, decision.error, None
    if env._check_finished():
        return None, None, env._make_terminal_output()
    return None, None, None


# ---------------------------------------------------------------------------
# Action specs: per-agent queue elements
# ---------------------------------------------------------------------------


@dataclass
class ActionSpec:
    """One planned action for one agent, dispatched when the agent is idle.

    `params` holds the concrete Pydantic params (MoveParams, GatherParams, ...)
    or None for noop. For gather/process/deposit, some fields (sim node_id,
    inventory slot, station id, deposit target) are resolved at dispatch time
    from the agent's observation, since they depend on sim state.
    """
    action_name: str
    # Resolution kind drives dispatch-time field lookup:
    # "move", "gather_dp_node", "process_next_raw", "deposit_next_good", "noop"
    kind: str
    # Static payload bits (populated by builder):
    target_x: float = 0.0
    target_y: float = 0.0
    dp_node_id: str = ""     # e.g. "config:3"
    # Absolute planned start tick, for drift diagnostics. None means "no
    # planned tick recorded"; 0 is a real plan time (round 0 starts at
    # tick 0), so guards must use `is not None`, never `> 0` (#197).
    planned_tick: int | None = None


# ---------------------------------------------------------------------------
# Schedule -> per-agent action queues
# ---------------------------------------------------------------------------


def lane_trip_actions(
    trip: LaneTrip,
    zone_pos: tuple[float, float],
    outpost_pos: tuple[float, float],
    planned_start_tick: int,
) -> tuple[list[ActionSpec], int]:
    """Translate a LaneTrip into a concrete action sequence for one agent.

    Returns (actions, trip_ticks). `trip_ticks` is the DP's planned duration,
    used by the caller to compute noop padding to the round boundary.
    """
    actions: list[ActionSpec] = []
    actions.append(ActionSpec(
        action_name="move_to", kind="move",
        target_x=zone_pos[0], target_y=zone_pos[1],
        planned_tick=planned_start_tick,
    ))
    for _ in range(trip.batch_size):
        actions.append(ActionSpec(
            action_name="gather", kind="gather_dp_node",
            dp_node_id=trip.node_id,
            planned_tick=planned_start_tick,
        ))
    actions.append(ActionSpec(
        action_name="move_to", kind="move",
        target_x=outpost_pos[0], target_y=outpost_pos[1],
        planned_tick=planned_start_tick,
    ))
    for _ in range(trip.batch_size):
        actions.append(ActionSpec(
            action_name="process", kind="process_next_raw",
            planned_tick=planned_start_tick,
        ))
        actions.append(ActionSpec(
            action_name="deposit", kind="deposit_next_good",
            planned_tick=planned_start_tick,
        ))
    return actions, trip.duration


def combo_trip_actions(
    trip: ComboTrip,
    zone_pos: tuple[float, float],
    outpost_pos: tuple[float, float],
    planned_start_tick: int,
) -> tuple[list[ActionSpec], int]:
    """Translate a ComboTrip into a concrete action sequence.

    Gathers each resource's batch in declared order, returns once, then
    processes+deposits each batch in the same order.
    """
    actions: list[ActionSpec] = []
    actions.append(ActionSpec(
        action_name="move_to", kind="move",
        target_x=zone_pos[0], target_y=zone_pos[1],
        planned_tick=planned_start_tick,
    ))
    for i, nid in enumerate(trip.node_ids):
        for _ in range(trip.batches[i]):
            actions.append(ActionSpec(
                action_name="gather", kind="gather_dp_node",
                dp_node_id=nid,
                planned_tick=planned_start_tick,
            ))
    actions.append(ActionSpec(
        action_name="move_to", kind="move",
        target_x=outpost_pos[0], target_y=outpost_pos[1],
        planned_tick=planned_start_tick,
    ))
    total_batches = sum(trip.batches)
    for _ in range(total_batches):
        actions.append(ActionSpec(
            action_name="process", kind="process_next_raw",
            planned_tick=planned_start_tick,
        ))
        actions.append(ActionSpec(
            action_name="deposit", kind="deposit_next_good",
            planned_tick=planned_start_tick,
        ))
    return actions, trip.duration


def build_agent_round_trips(
    schedule: list[tuple[RoundInfo, RoundAction]],
    agent_count: int,
    zone_positions: dict[int, tuple[float, float]],
    outpost_pos: tuple[float, float],
    dp_nodes: dict[str, cf.ResourceNode],
    trip_dispatches_per_round: list[list[dict]],
) -> list[list[list[ActionSpec]]]:
    """Build per-agent per-round trip action lists from the DP's
    authoritative trip_dispatches.

    Returns `per_agent[aid][round_idx] = [ActionSpec, ...]`. An empty inner
    list means the agent is idle that round (noop until round end). Noop
    padding is implicit: the main loop keeps the agent in noop mode until
    the round's end_tick, avoiding interaction with NOOP_SKIP_TICKS.

    `trip_dispatches_per_round[round_idx]` is required (one list per round
    in the schedule, may be empty for an all-idle round). Each dispatch is
    a dict like `{"kind": "lane", "lane": "thermal", "node_id": "config:2",
    "batch_size": 4, "agents": 1, ...}` or `{"kind": "combo", "combo_key":
    "combo:biofilter+thermal", "node_ids": ["config:1", "config:0"],
    "batches": [2, 2], "agents": 2, ...}`. These come from
    `verify_dp_model` and capture the exact per-node agent assignment the
    DP committed to.

    Workload distribution: the cursor that picks which agent_id gets each
    dispatch is rotated across rounds (round N starts the cursor at
    `N % agent_count`). Without rotation, partial-agent rounds always
    assign agent 0 first, piling 2-3x more work onto agent 0 than agent 3
    over a 60-round schedule -- this serialized agent 0's queue and
    introduced ~6000 ticks of drift behind the DP plan on
    route_interconnected. With rotation each agent gets a fair share of
    the "first slot" position.
    """
    if len(trip_dispatches_per_round) != len(schedule):
        raise ValueError(
            f"trip_dispatches_per_round has {len(trip_dispatches_per_round)} "
            f"entries but schedule has {len(schedule)} rounds"
        )

    per_agent: list[list[list[ActionSpec]]] = [
        [[] for _ in schedule] for _ in range(agent_count)
    ]
    start_cursor = 0

    for round_idx, (rd, _action) in enumerate(schedule):
        dispatches = trip_dispatches_per_round[round_idx]
        agent_cursor = start_cursor
        agents_used_this_round = 0
        for disp in dispatches:
            if agents_used_this_round >= agent_count:
                break
            actual = int(disp.get("agents", 0))
            if actual <= 0:
                continue
            kind = disp.get("kind")
            if kind == "lane":
                node_id = disp["node_id"]
                zone_id = dp_nodes[node_id].zone_id
                zpos = zone_positions[zone_id]
                # Find the matching LaneTrip on the RoundInfo so we can
                # reconstruct the exact action sequence. The DP's lane
                # trips are keyed by node_id; match on that.
                lane = disp["lane"]
                match: LaneTrip | None = None
                for cand in rd.lane_trips.get(lane, []):
                    if cand.node_id == node_id:
                        match = cand
                        break
                if match is None:
                    # Episode changed vs schedule -- skip this dispatch.
                    continue
                actions_template, _ = lane_trip_actions(
                    match, zpos, outpost_pos, rd.start_tick,
                )
            elif kind == "combo":
                combo_key = disp["combo_key"]
                node_ids = tuple(disp["node_ids"])
                zone_id = dp_nodes[node_ids[0]].zone_id
                zpos = zone_positions[zone_id]
                match_combo: ComboTrip | None = None
                for cand in rd.combo_trips.get(combo_key, []):
                    if cand.node_ids == node_ids and cand.batches == tuple(disp.get("batches", cand.batches)):
                        match_combo = cand
                        break
                if match_combo is None:
                    # Relax: match on node_ids only (batches may differ
                    # slightly under config tweaks).
                    for cand in rd.combo_trips.get(combo_key, []):
                        if cand.node_ids == node_ids:
                            match_combo = cand
                            break
                if match_combo is None:
                    continue
                actions_template, _ = combo_trip_actions(
                    match_combo, zpos, outpost_pos, rd.start_tick,
                )
            else:
                continue
            for _ in range(actual):
                if agents_used_this_round >= agent_count:
                    break
                aid = agent_cursor % agent_count
                agent_cursor += 1
                agents_used_this_round += 1
                per_agent[aid][round_idx] = list(actions_template)
        start_cursor = (start_cursor + 1) % agent_count

    return per_agent


# ---------------------------------------------------------------------------
# Dispatch: action_name + params -> wire payload
# ---------------------------------------------------------------------------


def _action_request_name(payload):
    if isinstance(payload, str):
        return payload.lower()
    if isinstance(payload, dict) and payload:
        return next(iter(payload)).lower()
    return None


def build_action_payload(agent_id: int, action_name: str, params) -> Any:
    """Same shape as heuristic_agent.build_action_payload, minus send_message."""
    if action_name == "noop":
        return "Noop"
    if action_name == "move_to":
        return {"Move": {"target": {"x": params.target_x, "y": params.target_y}}}
    if action_name == "gather":
        return {"Gather": {"resource_node": params.resource_node}}
    if action_name == "process":
        return {
            "Process": {
                "input_slot": params.input_slot,
                "station": params.station,
                "building_material": False,
            }
        }
    if action_name == "deposit":
        return {"Deposit": {"target": params.target, "slot": params.slot}}
    raise ValueError(f"Unsupported replay action: {action_name}")


# ---------------------------------------------------------------------------
# DP node_id <-> sim node_id mapping
# ---------------------------------------------------------------------------

# The resource types the sim spawns (spawn_world in
# thaw-sim/src/systems/simulation.rs). A config node of any other type is
# skipped there without taking an id, so it is skipped here too.
_SIM_RESOURCE_TYPES = ("geothermal_ore", "cryo_crystal", "xenoflora_sample")


def config_node_id_map(raw_config: dict) -> dict[str, int]:
    """The sim node id of every config node, from the episode config alone.

    spawn_world allocates ids past the largest zone id, route id and agent
    count, then gives each [[resources]] entry of a known type the next id in
    TOML order. `config:N` is the DP's name for the N-th entry
    (config_feasibility.load_episode). The map never depends on what any
    scientist sees, so a replay under fog knows every node from tick 0.
    """
    zones = (raw_config.get("map") or {}).get("zones") or []
    routes = (raw_config.get("map") or {}).get("routes") or []
    max_zone = max((int(z["zone_id"]) for z in zones), default=0)
    max_route = max((int(r["route_id"]) for r in routes), default=0)
    agent_count = int((raw_config.get("agents") or {}).get("count", 0))
    next_id = max(max_zone, max_route, agent_count) + 1
    mapping: dict[str, int] = {}
    for index, resource in enumerate(raw_config.get("resources") or []):
        if resource.get("resource_type") not in _SIM_RESOURCE_TYPES:
            continue
        mapping[f"config:{index}"] = next_id
        next_id += 1
    return mapping


def update_node_id_map(
    dp_to_sim: dict[str, int],
    dp_nodes: dict[str, cf.ResourceNode],
    all_obs: dict[int, dict],
) -> None:
    """Map the nodes a disaster spawns mid-episode from what scientists see.

    Config nodes are mapped from the config before the loop starts
    (config_node_id_map) and are never matched here. A node spawned by a
    disaster (the DP's `plague_xenoflora:` and `resource_boom:` instances)
    takes an id only when it spawns, so it is matched on first sight by
    (zone, resource_type), nearest zone center first. Episodes without such
    disasters return before reading any observation.
    """
    dynamic = [nid for nid in dp_nodes if nid not in dp_to_sim]
    if not dynamic:
        return
    known_sim_ids = set(dp_to_sim.values())
    for obs in all_obs.values():
        for vr in obs.get("visible_resources", []) or []:
            sim_id = vr.get("node_id")
            rtype = vr.get("resource_type")
            if sim_id is None or rtype is None or sim_id in known_sim_ids:
                continue
            # Convert "GeothermalOre" -> "geothermal_ore" (DP uses snake_case).
            rtype_dp = _wire_to_dp_resource_type(rtype)
            pos = vr.get("position") or {}
            px, py = pos.get("x", 0.0), pos.get("y", 0.0)
            best = None
            best_dist = float("inf")
            for nid in dynamic:
                if nid in dp_to_sim:
                    continue
                node = dp_nodes[nid]
                if node.resource_type != rtype_dp:
                    continue
                zone_node = _zone_pos_for_node(node, dp_nodes)
                if zone_node is None:
                    continue
                zx, zy = zone_node
                d = (zx - px) ** 2 + (zy - py) ** 2
                if d < best_dist:
                    best = nid
                    best_dist = d
            if best is not None:
                dp_to_sim[best] = sim_id
                known_sim_ids.add(sim_id)


def _wire_to_dp_resource_type(wire: str) -> str:
    """Translate wire's PascalCase to config's snake_case.

    Wire: GeothermalOre, CryoCrystal, XenofloraSample.
    Config: geothermal_ore, cryo_crystal, xenoflora_sample.
    """
    m = {
        "GeothermalOre": "geothermal_ore",
        "CryoCrystal": "cryo_crystal",
        "XenofloraSample": "xenoflora_sample",
    }
    return m.get(wire, wire.lower())


def _zone_pos_for_node(node: cf.ResourceNode, dp_nodes: dict[str, cf.ResourceNode]):
    """Return the zone center coordinates that the DP associates with this node.

    Stored on the shared _EpisodeZoneMap set up in run(). Falls back to None.
    """
    zp = getattr(_zone_pos_for_node, "_zone_positions", {})
    return zp.get(node.zone_id)


# ---------------------------------------------------------------------------
# Per-agent "pick next" function
# ---------------------------------------------------------------------------


_RAW_ITEM_TYPES = {"GeothermalOre", "CryoCrystal", "XenofloraSample"}
_GOOD_ITEM_TYPES = {"HeatCell", "FuelRod", "FilterCompound", "BuildingMaterial"}


def _inventory_items(obs: dict) -> list[dict]:
    ss = obs.get("self_state") or {}
    return ss.get("inventory", []) or []


def _has_raw(obs: dict) -> bool:
    for it in _inventory_items(obs):
        if (it.get("item_type") or "") in _RAW_ITEM_TYPES:
            return True
    return False


def _has_good(obs: dict) -> bool:
    for it in _inventory_items(obs):
        if (it.get("item_type") or "") in _GOOD_ITEM_TYPES:
            return True
    return False


def resolve_next_action(
    spec: ActionSpec,
    agent_id: int,
    obs: dict,
    dp_to_sim_node: dict[str, int],
) -> tuple[str, Any] | None | str:
    """Turn an ActionSpec into (action_name, params) using current observation.

    Return values:
      - (action_name, params): ready to dispatch.
      - None: keep spec at head of queue; retry next tick (observation not
        yet caught up, or node_id mapping still pending).
      - "skip": pop the spec without dispatching; the upstream precondition
        failed permanently (e.g., no raws in inventory for a process spec).
    """
    aa = obs.get("available_actions", {}) or {}

    if spec.kind == "noop":
        return ("noop", None)

    if spec.kind == "move":
        # OpenReward's MoveParams now requires target_zone/target_route, but
        # the sim's wire-level Action::Move still takes a raw Position2D and
        # resolves the destination zone from coordinates. We dispatch via the
        # ZmqBridge directly (not the OR action interface), so return the
        # ActionSpec itself as the params object -- build_action_payload only
        # reads target_x/target_y, which the spec already carries.
        return ("move_to", spec)

    if spec.kind == "gather_dp_node":
        sim_id = dp_to_sim_node.get(spec.dp_node_id)
        if sim_id is None:
            # Not mapped yet; agent may need to move closer.
            return None
        return ("gather", GatherParams(agent_id=agent_id, resource_node=sim_id))

    if spec.kind == "process_next_raw":
        for pt in aa.get("can_process", []) or []:
            slots = pt.get("processable_inventory_slots", []) or []
            if slots:
                return ("process", ProcessParams(
                    agent_id=agent_id, input_slot=slots[0],
                    station=pt["station_id"], building_material=False,
                ))
        # can_process is empty. If inventory has no raws at all, the
        # upstream gather(s) failed and this spec will never resolve -- skip.
        # If raws exist, the observation may just not have updated yet
        # (post-move race); retry next tick.
        return "skip" if not _has_raw(obs) else None

    if spec.kind == "deposit_next_good":
        for dt in aa.get("can_deposit", []) or []:
            slots = dt.get("depositable_inventory_slots", []) or []
            if slots:
                return ("deposit", DepositParams(
                    agent_id=agent_id, target=dt["target_id"], slot=slots[0],
                ))
        return "skip" if not _has_good(obs) else None

    raise ValueError(f"Unknown ActionSpec kind: {spec.kind}")


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------


def load_schedule_from_json(
    path: Path,
    episode: cf.Episode,
    resolved_disasters,
    all_nodes,
) -> tuple[float, list[tuple[RoundInfo, RoundAction]], list[list[dict]]]:
    """Reconstruct a DP schedule from a JSON trace produced by
    `dp_schedule_optimizer.py --trace-out PATH`.

    The JSON contains per-round start/end ticks, assignment dicts
    (lane/combo keys -> agent counts), and `trip_dispatches` -- the
    authoritative per-node agent assignment that `verify_dp_model`
    captured at DP time. With variable per-round durations (issue #136
    Option 2) we walk the JSON in order, calling
    `compute_candidates_at_tick(start_tick)` per round to regenerate
    the LaneTrip/ComboTrip lists (deterministic function of episode +
    tick + thaw state) and bind them to a RoundInfo using the JSON's
    end_tick. The assignment dict is wrapped in a RoundAction -- the
    same structure `dp.solve()` returns.

    `trip_dispatches` is required per round: empty list `[]` is fine
    (an all-idle round), but a missing field is an error. If you have
    a legacy schedule without it, regenerate via:

        python3 tools/dp_schedule_optimizer.py episodes/foo.toml \\
            --stop-on-first-feasible --trace-out PATH

    This lets the replay agent skip the expensive DP solve step when the
    schedule has already been computed and saved. The only requirement is
    that the episode file hasn't changed between the DP run and the replay
    (if it has, `compute_candidates_at_tick()` will produce different
    candidate sets and the replay will pick the updated candidates, which
    is usually the intended behavior for testing config tweaks).
    """
    with path.open() as f:
        payload = json.load(f)
    rounds_data = payload.get("rounds")
    if not isinstance(rounds_data, list):
        raise ValueError(f"{path}: missing or malformed 'rounds' list")
    dp_min_raw = payload.get("dp_min")
    dp_min = float(dp_min_raw) if isinstance(dp_min_raw, (int, float)) else 0.0

    horizon = episode.horizon_ticks
    schedule: list[tuple[RoundInfo, RoundAction]] = []
    trip_dispatches_per_round: list[list[dict]] = []
    for i, entry in enumerate(rounds_data):
        if not isinstance(entry, dict) or "start_tick" not in entry or "assignment" not in entry:
            raise ValueError(
                f"{path}: rounds[{i}] missing required 'start_tick' / 'assignment'"
            )
        start = int(entry["start_tick"])
        end = int(entry.get("end_tick", start))
        if end <= start:
            raise ValueError(
                f"{path}: rounds[{i}] has end_tick={end} <= start_tick={start}"
            )
        if start < 0 or end > horizon:
            raise ValueError(
                f"{path}: rounds[{i}] start_tick={start} / end_tick={end} "
                f"outside episode horizon [0, {horizon}) -- was the schedule "
                f"generated for a different config?"
            )
        duration = end - start
        tier_cap_raw = entry.get("tier_cap")
        tier_cap = int(tier_cap_raw) if tier_cap_raw is not None else None
        cands = dp.compute_candidates_at_tick(
            episode, all_nodes, start, resolved_disasters,
        )
        # Apply the same tier filter the DP committed to so the
        # RoundInfo's lane_trips/combo_trips contain only the trips the
        # round was allowed to dispatch. The replay agent doesn't actually
        # need this (it works off trip_dispatches), but it keeps the
        # RoundInfo consistent with what `solve()` produced.
        if tier_cap is not None:
            cands = dp.filter_candidates_by_cap(cands, tier_cap)
        total_drain, min_drain_drop = dp.compute_round_drain(
            episode, start, duration, horizon,
        )
        rd = RoundInfo(
            start_tick=start,
            end_tick=end,
            duration=duration,
            lane_trips=cands.lane_trips,
            combo_trips=cands.combo_trips,
            total_drain=total_drain,
            min_drain_drop=min_drain_drop,
            tier_cap=tier_cap,
        )
        assignment = {k: int(v) for k, v in entry["assignment"].items()}
        schedule.append((rd, RoundAction(assignment=assignment)))
        td = entry.get("trip_dispatches")
        if not isinstance(td, list):
            raise ValueError(
                f"{path}: rounds[{i}] missing 'trip_dispatches' list "
                f"(legacy schedule). Regenerate with "
                f"`dp_schedule_optimizer.py --trace-out PATH`."
            )
        trip_dispatches_per_round.append(td)

    return dp_min, schedule, trip_dispatches_per_round


def validate_guided_settings(
    *,
    config: str,
    tick_rate: int,
    max_steps: int,
    synchronous: bool,
    schedule_path: Path | None,
    action_interval_ticks: int | None,
    action_interval_jitter_cv: float,
    wall_timeout_seconds: float,
) -> None:
    if config != "route_phased":
        raise ValueError("guided runs require config=route_phased")
    if schedule_path is None:
        raise ValueError("guided runs require the frozen exhaustive schedule")
    digest = hashlib.sha256(schedule_path.read_bytes()).hexdigest()
    if digest != GUIDED_SCHEDULE_SHA256:
        raise ValueError(
            f"guided schedule SHA-256 mismatch: {digest} "
            f"!= {GUIDED_SCHEDULE_SHA256}"
        )
    if max_steps != 40000:
        raise ValueError("guided runs require max_steps=40000")
    if wall_timeout_seconds != 3600.0:
        raise ValueError("guided runs require wall_timeout_seconds=3600")
    if action_interval_ticks is not None or action_interval_jitter_cv != 0.0:
        raise ValueError("guided runs prohibit synthetic dispatch intervals")
    allowed_rates = {8, 12, 16, 24, 32, 40, 48, 60}
    if tick_rate not in allowed_rates:
        raise ValueError(f"unsupported guided tick rate: {tick_rate}")
    # Paused (synchronous) guided runs are parameterized over the same
    # rate grid as the continuous arm (#192); the old 60 Hz-only paused
    # restriction was the confound that welded the paused control to a
    # single cadence.


def _prepare_replay_runtime(
    env,
    schedule,
    dp_nodes,
    trip_dispatches_per_round,
) -> dict[str, Any]:
    prompt = env.get_prompt()
    print(prompt[0].text[:200] + "...\n")
    info = env.episode_info
    outpost = info.get("outpost", {}).get("position", {"x": 0, "y": 0})
    outpost_pos = (outpost["x"], outpost["y"])
    zone_positions = {
        int(z["zone_id"]): (z["position"]["x"], z["position"]["y"])
        for z in info.get("zones", [])
    }
    _zone_pos_for_node._zone_positions = zone_positions
    agent_count = env._agent_count
    per_round_trips = build_agent_round_trips(
        schedule,
        agent_count,
        zone_positions,
        outpost_pos,
        dp_nodes,
        trip_dispatches_per_round=trip_dispatches_per_round,
    )
    agent_queues = [
        [action for round_trips in per_round_trips[aid] for action in round_trips]
        for aid in range(agent_count)
    ]
    round_end_ticks = [rd.end_tick for rd, _ in schedule]
    print(
        f"Schedule has {len(schedule)} rounds; horizon = "
        f"{round_end_ticks[-1] if schedule else 0} ticks\n"
    )
    print(
        f"Built per-agent action queues: "
        f"{[len(q) for q in agent_queues]} total actions\n"
    )
    ep_params = info.get("params", {})

    # Missing keys fall back to _FALLBACK_ACTION_DURATIONS and emit a
    # one-time stderr warning so typos/renames don't silently force-
    # clear a still-running action via the past-deadline path (#139;
    # same pattern as heuristic_agent._duration).
    def duration(ep_key: str, fallback_key: str) -> int:
        if ep_key in ep_params:
            return int(ep_params[ep_key])
        fb = _FALLBACK_ACTION_DURATIONS[fallback_key]
        print(
            f"warn: episode_info.params missing '{ep_key}'; "
            f"falling back to {fb} ticks",
            file=sys.stderr,
        )
        return int(fb)

    action_durations = {
        "gather": duration("gather_duration", "gather"),
        "process": duration("process_duration", "process"),
        "repel": duration("repel_duration", "repel"),
        "build": max(
            duration("build_duration_field_station", "build_field_station"),
            duration("build_duration_comm_relay", "build_comm_relay"),
        ),
        "repair": duration("repair_duration", "repair"),
    }
    return {
        "info": info,
        "outpost_pos": outpost_pos,
        "agent_count": agent_count,
        "agent_queues": agent_queues,
        "action_durations": action_durations,
        "move_poll_interval": move_poll_interval_for(
            ep_params.get("movement_speed")
        ),
    }



def schedule_pings(schedule_path: Path | None) -> list[dict]:
    """The scripted pings a schedule lists (docs/play/pings.md), sorted by
    tick: each {"tick", "agent", "kind", "zone", "x"?, "y"?, "to"?}, with
    "to" a teammate id or "all" (the default). A witness condition uses
    them to put the ping path under the determinism witness; a schedule
    without the key has none."""
    if schedule_path is None:
        return []
    raw = json.loads(Path(schedule_path).read_text()).get("pings") or []
    pings = []
    for entry in raw:
        to = entry.get("to", "all")
        position = (
            {"x": float(entry["x"]), "y": float(entry["y"])}
            if "x" in entry else None
        )
        pings.append({
            "tick": int(entry["tick"]),
            "agent": int(entry["agent"]),
            "action": {"SendMessage": {
                "message": {"sender": int(entry["agent"]), "tick": 0, "payload": {
                    "Ping": {
                        "kind": str(entry["kind"]),
                        "zone_id": int(entry["zone"]),
                        "position": position,
                    },
                }},
                "target": "Broadcast" if to == "all" else {"Agent": int(to)},
            }},
        })
    return sorted(pings, key=lambda p: p["tick"])


def schedule_quarantines(schedule_path: Path | None) -> list[dict]:
    """The scripted quarantines a schedule lists, sorted by tick: each
    {"tick", "agent", "target"}. Filing is a blocking action, so the filer must
    be a scientist the rounds leave idle at the station. A witness condition
    uses them to put treatment under the determinism witness; a schedule
    without the key has none."""
    if schedule_path is None:
        return []
    raw = json.loads(Path(schedule_path).read_text()).get("quarantines") or []
    return sorted(
        ({
            "tick": int(entry["tick"]),
            "agent": int(entry["agent"]),
            "action": {"Quarantine": {"target": int(entry["target"])}},
        } for entry in raw),
        key=lambda q: q["tick"],
    )


def snapshot_requests(snapshot_at_tick, snapshot_out) -> list[tuple[int, str]]:
    """(tick, path) pairs of the requested world snapshots, sorted by tick.
    Each argument is None, one value, or a list; the n-th tick pairs with
    the n-th path."""
    ticks = [] if snapshot_at_tick is None else (
        list(snapshot_at_tick) if isinstance(snapshot_at_tick, (list, tuple))
        else [snapshot_at_tick]
    )
    outs = [] if snapshot_out is None else (
        list(snapshot_out) if isinstance(snapshot_out, (list, tuple))
        else [snapshot_out]
    )
    if len(ticks) != len(outs):
        raise ValueError("--snapshot-at-tick and --snapshot-out go together")
    return sorted(
        ((int(tick), str(out)) for tick, out in zip(ticks, outs)),
        key=lambda pair: pair[0],
    )

def run(
    config: str,
    tick_rate: int,
    max_steps: int,
    realtime: bool = True,
    seed: int | None = None,
    synchronous: bool = False,
    action_log: str | None = None,
    log_all_steps: bool = False,
    stop_on_first_feasible: bool = True,
    schedule_path: Path | None = None,
    jsonl_log: str | None = None,
    action_interval_ticks: int | None = None,
    action_interval_jitter_cv: float = 0.0,
    guided_mantle: bool = False,
    guidance_log: str | None = None,
    aws_profile: str | None = None,
    aws_region: str = "us-east-2",
    wall_timeout_seconds: float = 3600.0,
    guidance_adapter_factory=None,
    overrun_tolerance_ticks: int = 0,
    divergence_policy: str = "gate",
    snapshot_at_tick: int | list[int] | None = None,
    snapshot_out: str | list[str] | None = None,
) -> int:
    """Run the replay. Returns a process exit code: 0 on a clean replay,
    1 when the divergence gate fired (outcome plan_divergence, #197).

    divergence_policy: "gate" (default) preserves the #197 semantics: any
    accumulating divergence overrides the outcome to plan_divergence and
    exits 1. "report" keeps the sim's true win/loss outcome and exit code
    and records the divergence evidence as counters plus a
    divergence_reasons field. Use "report" for deliberate cadence
    ablations (K > 1), where late dispatch is expected and the question
    is how survival degrades, not whether the replay is a feasibility
    witness. Roofline certification cells must keep "gate"."""
    run_wall_start = _time.monotonic()
    snapshot_plan = snapshot_requests(snapshot_at_tick, snapshot_out)
    ping_plan = schedule_pings(schedule_path)
    quarantine_plan = schedule_quarantines(schedule_path)
    if snapshot_plan and not synchronous:
        raise ValueError("--snapshot-at-tick needs --synchronous")
    if guided_mantle:
        validate_guided_settings(
            config=config,
            tick_rate=tick_rate,
            max_steps=max_steps,
            synchronous=synchronous,
            schedule_path=schedule_path,
            action_interval_ticks=action_interval_ticks,
            action_interval_jitter_cv=action_interval_jitter_cv,
            wall_timeout_seconds=wall_timeout_seconds,
        )
    # --- Phase 1: load episode and obtain schedule ---
    episode_path = Path(_PROJECT_ROOT) / "episodes" / f"{config}.toml"
    if not episode_path.exists():
        raise FileNotFoundError(f"Episode config '{config}' not found")

    print(f"Loading episode {episode_path}")
    episode = cf.load_episode(episode_path)
    resolved_disasters, _ = cf.resolve_deterministic_disasters(episode)
    all_nodes = dp.expand_resource_instances(episode, resolved_disasters)
    dp_nodes = {n.node_id: n for n in all_nodes}

    if schedule_path is not None:
        print(f"Loading schedule from {schedule_path}")
        dp_min, schedule, trip_dispatches_per_round = load_schedule_from_json(
            schedule_path, episode, resolved_disasters, all_nodes,
        )
        print(
            f"Schedule loaded: dp_min={dp_min:.2f}, {len(schedule)} rounds\n"
        )
    else:
        print("Solving DP...")
        dp_min, schedule = dp.solve(
            episode, verbose=True, stop_on_first_feasible=stop_on_first_feasible,
        )
        print(f"DP solved: dp_min={dp_min:.2f}, {len(schedule)} rounds")
        # Re-run verify_dp_model with per_round_trace=[] to capture
        # trip_dispatches per round -- the same source of truth that
        # `--trace-out` writes. Required by build_agent_round_trips.
        per_round_trace: list[dict] = []
        dp.verify_dp_model(
            episode, all_nodes, schedule, per_round_trace=per_round_trace,
        )
        trip_dispatches_per_round = [
            entry.get("trip_dispatches", []) for entry in per_round_trace
        ]
        print(
            f"Computed authoritative trip_dispatches for "
            f"{len(trip_dispatches_per_round)} rounds\n"
        )

    # --- Phase 2: boot sim and build queues ---
    env = ThawEnvironment(
        task_spec={
            "config": config,
            "tick_rate": tick_rate,
            "realtime": realtime,
            "seed": seed,
            "synchronous": synchronous,
        },
    )

    tick_period = 1.0 / max(tick_rate, 1)
    exact_tick_timeout = max(0.05, min(0.25, tick_period * 5))

    try:
        env.setup()
        runtime = _prepare_replay_runtime(
            env, schedule, dp_nodes, trip_dispatches_per_round
        )
    except BaseException:
        env.teardown()
        raise

    # TODO(openreward-public-api): the rest of this function reaches into
    # ThawEnvironment internals -- env._agent_count, env._check_finished(),
    # env._make_terminal_output(), env.bridge.get_all_latest(),
    # env.bridge.send_action(), env.bridge.request_advance_ticks(),
    # env.bridge.get_latest_observation(), env.prev_all_obs,
    # env.last_command_tick. heuristic_agent.py has the same coupling.
    # Migrate to a stable public ThawEnvironment API once one exists; until
    # then, any refactor of openreward's internals needs to update both
    # baselines in lockstep.
    info = runtime["info"]
    outpost_pos = runtime["outpost_pos"]
    agent_count = runtime["agent_count"]
    agent_queues = runtime["agent_queues"]
    ACTION_DURATIONS = runtime["action_durations"]
    move_poll_interval = runtime["move_poll_interval"]

    step = 0
    total_reward = 0.0
    action_fh = None
    jsonl_fh = None
    guidance_adapter = None
    try:
        action_fh = open(action_log, "w") if action_log else None
        jsonl_fh = open(jsonl_log, "w") if jsonl_log else None
        if guided_mantle:
            if not guidance_log:
                raise ValueError(
                    "--guidance-log is required with --guided-mantle"
                )
            if guidance_adapter_factory is not None:
                guidance_adapter = guidance_adapter_factory(
                    Path(guidance_log)
                )
            else:
                guidance_adapter = GuidedMantleAdapter(
                    Path(guidance_log),
                    profile=aws_profile,
                    region=aws_region,
                )
    except BaseException:
        if action_fh is not None:
            action_fh.close()
        if jsonl_fh is not None:
            jsonl_fh.close()
        if guidance_adapter is not None:
            guidance_adapter.close()
        env.teardown()
        raise
    forced_outcome: str | None = None
    forced_error: str | None = None
    # Every config node is mapped from the config; only disaster-spawned
    # nodes are left for update_node_id_map.
    with episode_path.open("rb") as _cfg_fh:
        dp_to_sim_node: dict[str, int] = config_node_id_map(tomllib.load(_cfg_fh))

    def _round_idx_for_tick(tick: int) -> int:
        """Find the schedule round whose [start_tick, end_tick) contains tick."""
        for i, (rd, _) in enumerate(schedule):
            if rd.start_tick <= tick < rd.end_tick:
                return i
        return len(schedule) - 1

    def emit_trace(
        tick: int,
        agent_id: int,
        obs: dict | None,
        event_type: str,
        action_dispatched: str | None = None,
        action_payload: object | None = None,
        spec=None,
        pending_entry: dict | None = None,
    ) -> None:
        """Emit one JSONL record covering a single agent's state at a tick.

        Records cover three kinds of events (`event_type`):
          - `dispatch`: the replay sent an action this tick (may be noop).
          - `obs_tick`: the agent's observation advanced (no dispatch attached).
          - `terminal`: a pending action's outcome was observed and cleared.

        Each record captures EVERYTHING the obs exposes plus the replay's
        own state (queue head, pending action, schedule context). Designed
        for offline analysis / plotting without needing the source obs.
        """
        if jsonl_fh is None:
            return
        ss = (obs or {}).get("self_state") or {}
        bs = (obs or {}).get("base_status") or {}
        lao = (obs or {}).get("last_action_outcome") or {}
        head = agent_queues[agent_id][0] if agent_queues[agent_id] else None
        round_idx = _round_idx_for_tick(tick)
        rd_start = schedule[round_idx][0].start_tick if 0 <= round_idx < len(schedule) else 0
        rd_end = schedule[round_idx][0].end_tick if 0 <= round_idx < len(schedule) else 0
        planned = spec.planned_tick if spec else (head.planned_tick if head else None)

        thermal = bs.get("thermal", {}) or {}
        power = bs.get("power", {}) or {}
        bio = bs.get("biofilter", {}) or {}
        proc = bs.get("processing_station") or {}

        record = {
            "tick": int(tick),
            "agent_id": int(agent_id),
            "event": event_type,
            "sim_time": (obs or {}).get("sim_time"),

            # What we asked the sim to do this tick.
            "action_dispatched": action_dispatched,
            "action_payload": action_payload if isinstance(action_payload, (str, dict)) else None,

            # SelfState: everything the wire surfaces.
            "self_state": {
                "energy": ss.get("energy"),
                "max_energy": ss.get("max_energy"),
                "is_exhausted": ss.get("is_exhausted"),
                "current_zone": ss.get("current_zone"),
                "position": ss.get("position"),
                "velocity": ss.get("velocity"),
                "location": ss.get("location"),
                "zone_terrain": ss.get("zone_terrain"),
                "zone_thaw_level": ss.get("zone_thaw_level"),
                "zone_biosphere_activity": ss.get("zone_biosphere_activity"),
                "bandwidth_remaining": ss.get("bandwidth_remaining"),
                "biosphere_exposure": ss.get("biosphere_exposure"),
                "corruption_phase": ss.get("corruption_phase"),
                "inventory": [
                    {"item_type": it.get("item_type"), "quantity": it.get("quantity"),
                     "quality": it.get("quality")}
                    for it in (ss.get("inventory") or []) if it.get("item_type")
                ],
            },

            # Outpost subsystem state with health and operational flags
            # (not just buffer values -- a 0-buffer thermal subsystem
            # disables agent regen even if the buffer recovers later).
            "base_status": {
                "integrity": bs.get("integrity"),
                "contamination_level": bs.get("contamination_level"),
                "thermal": {
                    "buffer": thermal.get("buffer"),
                    "buffer_max": thermal.get("buffer_max"),
                    "health": thermal.get("health"),
                    "operational": thermal.get("operational"),
                },
                "power": {
                    "buffer": power.get("buffer"),
                    "buffer_max": power.get("buffer_max"),
                    "health": power.get("health"),
                    "operational": power.get("operational"),
                },
                "biofilter": {
                    "buffer": bio.get("buffer"),
                    "buffer_max": bio.get("buffer_max"),
                    "health": bio.get("health"),
                    "operational": bio.get("operational"),
                },
                "processing_station": {
                    "active_processing_count": proc.get("active_processing_count"),
                    "max_concurrent_processing": proc.get("max_concurrent_processing"),
                },
                "extraction_depot": bs.get("extraction_depot"),
            },

            "last_action_outcome": {
                "submitted": (lao.get("action_submitted") or {}).get("action_type"),
                "submitted_target": (lao.get("action_submitted") or {}).get("target"),
                "executed": (lao.get("action_executed") or {}).get("action_type"),
                "executed_target": (lao.get("action_executed") or {}).get("target"),
                "result": lao.get("result"),
                "detail": lao.get("detail"),
            },

            # Visible-world snapshots: small lists, but invaluable for
            # debugging fauna damage, depleted nodes, and other agents'
            # actions during noop windows. Trim to keys we care about so
            # the JSONL stays parseable; full obs is recoverable from the
            # sim if needed.
            "visible_fauna": [
                {
                    "fauna_id": f.get("fauna_id"),
                    "fauna_type": f.get("fauna_type"),
                    "behavior_state": f.get("behavior_state"),
                    "current_zone": f.get("current_zone"),
                    "position": f.get("position"),
                    "apparent_target": f.get("apparent_target"),
                }
                for f in ((obs or {}).get("visible_fauna") or [])
            ],
            "visible_resources": [
                {
                    "node_id": r.get("node_id"),
                    "resource_type": r.get("resource_type"),
                    "position": r.get("position"),
                    "estimated_quantity": r.get("estimated_quantity"),
                    "estimated_quality": r.get("estimated_quality"),
                    "accessible": r.get("accessible"),
                    "being_gathered_by": r.get("being_gathered_by"),
                }
                for r in ((obs or {}).get("visible_resources") or [])
            ],
            "visible_agents": [
                {
                    "agent_id": a.get("agent_id"),
                    "position": a.get("position"),
                    "apparent_action": a.get("apparent_action"),
                    "is_exhausted": a.get("is_exhausted"),
                }
                for a in ((obs or {}).get("visible_agents") or [])
            ],
            "visible_structures": [
                {
                    "structure_id": s.get("structure_id"),
                    "structure_type": s.get("structure_type"),
                    "position": s.get("position"),
                    "health_fraction": s.get("health_fraction"),
                    "operational": s.get("operational"),
                }
                for s in ((obs or {}).get("visible_structures") or [])
            ],
            "visible_routes": [
                {
                    "route_id": r.get("route_id"),
                    "zone_a": r.get("zone_a"),
                    "zone_b": r.get("zone_b"),
                    "traversable": r.get("traversable"),
                    "terrain": r.get("terrain"),
                    "thaw_level": r.get("thaw_level"),
                }
                for r in ((obs or {}).get("visible_routes") or [])
            ],
            "messages": [
                {"sender_id": m.get("sender_id"), "content": m.get("content")}
                for m in ((obs or {}).get("messages") or [])
            ],
            "events": [
                # Sim events list (zone_terrain_changed, fauna_spawned, etc.).
                # Includes string-keyed dicts; we pass through as-is.
                e for e in ((obs or {}).get("events") or [])
            ],

            # Replay-specific state that can't be recovered from the obs.
            "queue": {
                "length": len(agent_queues[agent_id]),
                "head_kind": head.kind if head else None,
                "head_target": [head.target_x, head.target_y] if head else None,
                "head_node": head.dp_node_id if head else None,
            },
            "pending": (
                {
                    "requested": pending_entry["requested"],
                    "dispatched_tick": pending_entry.get("dispatched_tick"),
                    "expected_tick": pending_entry.get("expected_tick"),
                }
                if pending_entry else None
            ),
            "schedule": {
                "round_idx": round_idx,
                "round_start_tick": rd_start,
                "round_end_tick": rd_end,
                "planned_tick": planned,
                "drift_ticks": int(tick) - planned if planned is not None else 0,
            },
        }
        jsonl_fh.write(json.dumps(record) + "\n")

    # Divergence tracking
    deposit_failures: dict[str, int] = {}
    gather_failures: dict[str, int] = {}
    move_mismatches = 0
    skipped_unresolved = 0
    # Round-overrun tracking (#197): per planned round, the latest tick at
    # which one of its actions was actually dispatched. A round whose last
    # dispatch lands past its end_tick has overrun the DP plan.
    round_last_dispatch: dict[int, int] = {}
    # Latency ablation: GLOBAL K-tick rate limit. Across the whole
    # population, at most one dispatch every K ticks. After dispatching at
    # tick T, the next dispatch is allowed at T + K. Between dispatches no
    # ZMQ messages are sent (silent gap) so each agent's ActionBuffer holds
    # whatever was last issued; sending Noop in the gap would overwrite an
    # in-flight Gather/Move/Process and cancel it.
    # Global K-tick latency gate (see tools/baselines/_latency_gate.py).
    # Each slot draws gap ~ N(K, (cv*K)^2). cv=0 -> gap is exactly K.
    # interval_K <= 1 -> gate disabled (every-tick baseline). The gate
    # owns the canonical interval_K / jitter_cv; read them via
    # gate.interval_K / gate.jitter_cv where needed.
    gate = LatencyGate(
        interval_K=action_interval_ticks,
        jitter_cv=action_interval_jitter_cv,
        seed=seed,
    )

    def log_action(record):
        if action_fh is None:
            return
        action_fh.write(json.dumps(record) + "\n")
        action_fh.flush()

    # --- 1-action-per-tick round-robin main loop ---
    idle_agents = deque(range(agent_count))
    pending: dict[int, dict] = {}
    # Per-agent last tick we wrote a JSONL record for. Used to avoid
    # double-emitting on the same tick when both a dispatch and an
    # obs-tick advance would fire.
    _last_jsonl_tick: dict[int, int] = {aid: -1 for aid in range(agent_count)}
    final_result_obj = None
    last_obs_snapshot_bucket = -1
    _next_diag_tick = [0]  # list so nested scope can mutate

    try:
        while step < max_steps:
            if env._check_finished():
                final_result_obj = env._make_terminal_output()
                break
            if (
                guidance_adapter is not None
                and wall_timeout_seconds > 0
                and _time.monotonic() - run_wall_start >= wall_timeout_seconds
            ):
                forced_outcome = "wall_budget_exhausted"
                break

            all_obs = env.bridge.get_all_latest()
            if not all_obs or len(all_obs) < agent_count:
                try:
                    for aid in range(agent_count):
                        if aid not in all_obs:
                            env.observe(ObserveParams(agent_id=aid))
                    all_obs = refresh_initial_observations(
                        env,
                        agent_count=agent_count,
                        synchronous=synchronous,
                        tick_period=tick_period,
                    )
                except Exception as exc:
                    forced_outcome = "infrastructure_failure"
                    forced_error = (
                        "initial observation refresh failed: "
                        f"{type(exc).__name__}: {exc}"
                    )
                    break

            update_node_id_map(dp_to_sim_node, dp_nodes, all_obs)
            cur_tick = max((obs.get("tick", 0) for obs in all_obs.values()), default=0)

            # World snapshots for tools/engine/snapshot.py and the witness:
            # each taken once, at the first tick >= its requested tick,
            # before this tick's dispatch, so the dispatches logged at this
            # tick and later are the remainder of the episode.
            due = [out for at, out in snapshot_plan if cur_tick >= at]
            if due:
                reply = env.bridge.request_snapshot()
                if reply.get("status") != "ok":
                    forced_outcome = "infrastructure_failure"
                    forced_error = f"snapshot failed: {reply}"
                    break
                for out in due:
                    Path(out).write_bytes(reply["snapshot"])
                    print(
                        f"SNAPSHOT tick={reply['tick']} "
                        f"bytes={len(reply['snapshot'])} path={out}",
                        flush=True,
                    )
                snapshot_plan = [
                    (at, out) for at, out in snapshot_plan if cur_tick < at
                ]

            # Scripted pings: each sent once, at the first tick >= its tick
            # (the advance below stops on that tick), before this tick's
            # dispatch. A message is a side channel and never replaces the
            # scientist's action.
            for ping in [p for p in ping_plan if cur_tick >= p["tick"]]:
                env.bridge.send_action(ping["agent"], ping["action"])
                print(f"PING tick={cur_tick} agent={ping['agent']} "
                      f"{json.dumps(ping['action'])}", flush=True)
            ping_plan = [p for p in ping_plan if cur_tick < p["tick"]]
            for filing in [q for q in quarantine_plan if cur_tick >= q["tick"]]:
                env.bridge.send_action(filing["agent"], filing["action"])
                print(f"QUARANTINE tick={cur_tick} agent={filing['agent']} "
                      f"{json.dumps(filing['action'])}", flush=True)
            quarantine_plan = [q for q in quarantine_plan if cur_tick < q["tick"]]

            # --- Dispatch at most one action ---
            dispatched_aid = None
            dispatched_action_name = None
            dispatched_params = None
            dispatched_obs = None
            dispatched_spec = None
            dispatched_payload = None

            # DIAGNOSTIC: every 500 ticks, dump full state to understand
            # why agents might be stuck. Fires even when loop is stalled.
            if cur_tick >= _next_diag_tick[0]:
                _next_diag_tick[0] = cur_tick + 500
                for _aid in range(agent_count):
                    _obs = all_obs.get(_aid) if all_obs else None
                    _ss = (_obs or {}).get("self_state") or {}
                    _lao = (_obs or {}).get("last_action_outcome") or {}
                    _exec = (_lao.get("action_executed") or {}).get("action_type")
                    _pend = pending.get(_aid)
                    _pend_payload = _pend["payload"] if _pend else None
                    _in_idle = _aid in idle_agents
                    _q = agent_queues[_aid]
                    _head = _q[0] if _q else None
                    print(
                        f"DIAG tick={cur_tick} a={_aid} "
                        f"idle_q={_in_idle} pending={_pend is not None} "
                        f"pending_req={_pend['requested'] if _pend else '-'} "
                        f"pend_dispatched={_pend.get('dispatched_tick') if _pend else '-'} "
                        f"pend_payload={_pend_payload} "
                        f"qlen={len(_q)} "
                        f"head_kind={_head.kind if _head else '-'} "
                        f"head_tgt=({_head.target_x if _head else '-'},"
                        f"{_head.target_y if _head else '-'}) "
                        f"head_node={_head.dp_node_id if _head else '-'} "
                        f"e={_ss.get('energy', 0):.0f}/{_ss.get('max_energy', 0):.0f} "
                        f"pos=({_ss.get('position', {}).get('x', 0):.1f},"
                        f"{_ss.get('position', {}).get('y', 0):.1f}) "
                        f"loc_kind={(_ss.get('location') or {}).get('kind')} "
                        f"lao.exec={_exec} lao.result={_lao.get('result')} "
                        f"lao.detail={_lao.get('detail')!r}",
                        flush=True,
                    )

            # One real dispatch per outer iter (matches the sim's
            # one-action-per-agent-per-tick semantics). If the first
            # idle agent would noop (gated, no queue, unresolved) we
            # DON'T send a Noop -- the sim's ActionBuffer defaults to
            # Noop and is reset to Noop after each completed action, so
            # an agent that doesn't receive a fresh command auto-noops
            # for that tick. We re-queue the noop'ing agent and try the
            # NEXT idle agent in case THEY have a real action ready.
            # Either way, at most one real `send_action` per tick.
            # Global latency K-gate: across the whole population, at most one
            # dispatch every K ticks. If we're inside the silent-gap window,
            # don't even enter the candidate loop -- just advance to the next
            # K-boundary. Emit one noop:rate_limit trace per gated outer iter
            # for offline analysis (attributed to agent 0 by convention).
            if gate.is_gated(cur_tick):
                gated_globally = True
                gate.note_skip()
                emit_trace(
                    tick=cur_tick,
                    agent_id=0,
                    obs=all_obs.get(0),
                    event_type="noop:rate_limit",
                    action_dispatched=None,
                    action_payload=None,
                    spec=None,
                    pending_entry=None,
                )
            else:
                gated_globally = False

            tried_aids = 0
            queue_size = len(idle_agents) if not gated_globally else 0
            while tried_aids < queue_size and dispatched_aid is None:
                next_aid = idle_agents.popleft()
                tried_aids += 1

                obs = all_obs.get(next_aid)
                if obs is None:
                    env.observe(ObserveParams(agent_id=next_aid))
                    obs = env.bridge.get_latest_observation(next_aid)
                if obs is None:
                    idle_agents.append(next_aid)
                    continue

                # Decide what this agent should do this tick.
                spec = None
                action_name = "noop"
                params = None
                gate_reason = None
                if not agent_queues[next_aid]:
                    spec = ActionSpec(action_name="noop", kind="noop", planned_tick=cur_tick)
                    gate_reason = "queue_empty"
                else:
                    spec = agent_queues[next_aid][0]

                    # Recharge gate AND schedule-ahead gate.
                    #
                    # DP plans each trip starting at round_start_tick. If the
                    # real sim finishes the prior trip early (because DP is
                    # pessimistic about round duration / travel) agents
                    # would pop the next outbound move before the target
                    # zone's thaw-gated resources have actually thawed, or
                    # before the destination is reachable in the sim. Gate:
                    # don't leave outpost for an outbound move until
                    # cur_tick >= spec.planned_tick (DP's planned start).
                    # Pair this with the energy-recharge gate: don't leave
                    # with a partial tank.
                    if spec.kind == "move":
                        target_is_outpost = (
                            abs(spec.target_x - outpost_pos[0]) < 0.5
                            and abs(spec.target_y - outpost_pos[1]) < 0.5
                        )
                        if not target_is_outpost:
                            ss = obs.get("self_state") or {}
                            energy = ss.get("energy", 0)
                            max_e = ss.get("max_energy", energy)
                            if energy < max_e - 1e-6:
                                gate_reason = "energy_recharge"
                            elif (
                                spec.planned_tick is not None
                                and cur_tick < spec.planned_tick
                            ):
                                gate_reason = "planned_tick"

                    if gate_reason is None:
                        resolved = resolve_next_action(spec, next_aid, obs, dp_to_sim_node)
                        if resolved is None:
                            # A resource node can temporarily disappear from
                            # the observation surface while several agents
                            # consume its stock and it regenerates.  The spec
                            # stays queued and may resolve on a later tick, so
                            # this retry is not a skipped action or permanent
                            # plan divergence.  Only resolver_skip below pops
                            # an action without dispatching it.
                            gate_reason = "resolver_none"
                        elif resolved == "skip":
                            skipped_unresolved += 1
                            agent_queues[next_aid].pop(0)
                            gate_reason = "resolver_skip"
                        else:
                            action_name, params = resolved

                # Noop branch: don't send anything to the sim. Re-queue the
                # agent so they get tried again next tick, and emit a JSONL
                # trace record marking the noop reason for offline analysis.
                # Continue trying OTHER idle agents this iteration in case
                # one of them has a real action ready.
                if action_name == "noop":
                    idle_agents.append(next_aid)
                    emit_trace(
                        tick=cur_tick,
                        agent_id=next_aid,
                        obs=obs,
                        event_type=f"noop:{gate_reason}",
                        action_dispatched=None,
                        action_payload=None,
                        spec=spec,
                        pending_entry=None,
                    )
                    continue

                # Real action: send it.
                payload = build_action_payload(next_aid, action_name, params)
                if guidance_adapter is not None:
                    elapsed = _time.monotonic() - run_wall_start
                    if (
                        elapsed + GUIDANCE_REQUEST_TIMEOUT_SECONDS
                        > wall_timeout_seconds
                    ):
                        forced_outcome = "wall_budget_exhausted"
                        idle_agents.appendleft(next_aid)
                        break
                    guidance_args = expected_action_arguments(
                        next_aid, action_name, params
                    )
                    tick_before_inference = cur_tick
                    decision = guidance_adapter.authorize(
                        action_name=action_name,
                        arguments=guidance_args,
                        tick_before=tick_before_inference,
                        step=step + 1,
                        agent_id=next_aid,
                    )
                    try:
                        if synchronous:
                            refreshed = env.bridge.get_all_latest()
                            validate_observation_snapshot(
                                refreshed,
                                agent_count,
                                min_tick=tick_before_inference,
                            )
                        else:
                            refreshed = wait_for_observation_tick(
                                env,
                                agent_count=agent_count,
                                min_tick=tick_before_inference + 1,
                                timeout_s=max(2.0, tick_period * 30),
                            )
                    except ObservationRefreshError as exc:
                        forced_outcome = "infrastructure_failure"
                        forced_error = (
                            "post-inference observation refresh failed: "
                            f"{exc}"
                        )
                        guidance_adapter.record(
                            decision=decision,
                            step=step + 1,
                            agent_id=next_aid,
                            tick_after=tick_before_inference,
                            tick_before=tick_before_inference,
                        )
                        idle_agents.appendleft(next_aid)
                        break
                    tick_after_inference = max(
                        (
                            refreshed_obs.get("tick", tick_before_inference)
                            for refreshed_obs in refreshed.values()
                        ),
                        default=tick_before_inference,
                    )
                    if env._check_finished():
                        terminal_tick = (
                            (env.bridge.terminal_data or {}).get(
                                "survival_ticks"
                            )
                        )
                        if (
                            isinstance(terminal_tick, int)
                            and not isinstance(terminal_tick, bool)
                        ):
                            tick_after_inference = max(
                                tick_after_inference, terminal_tick
                            )
                    if (
                        not synchronous
                        and tick_after_inference <= tick_before_inference
                    ):
                        forced_outcome = "infrastructure_failure"
                        forced_error = (
                            "continuous post-inference refresh did not "
                            "produce a newer tick"
                        )
                        guidance_adapter.record(
                            decision=decision,
                            step=step + 1,
                            agent_id=next_aid,
                            tick_after=tick_after_inference,
                            tick_before=tick_before_inference,
                        )
                        idle_agents.appendleft(next_aid)
                        break
                    guidance_adapter.record(
                        decision=decision,
                        step=step + 1,
                        agent_id=next_aid,
                        tick_after=tick_after_inference,
                        tick_before=tick_before_inference,
                    )
                    (
                        guidance_outcome,
                        guidance_error,
                        guidance_terminal,
                    ) = guidance_result_precedence(decision, env)
                    if guidance_outcome is not None:
                        forced_outcome = guidance_outcome
                        forced_error = guidance_error
                        idle_agents.appendleft(next_aid)
                        break
                    if guidance_terminal is not None:
                        final_result_obj = guidance_terminal
                        idle_agents.appendleft(next_aid)
                        break
                    if (
                        wall_timeout_seconds > 0
                        and _time.monotonic() - run_wall_start
                        >= wall_timeout_seconds
                    ):
                        forced_outcome = "wall_budget_exhausted"
                        idle_agents.appendleft(next_aid)
                        break
                    cur_tick = tick_after_inference
                    if next_aid in refreshed:
                        obs = refreshed[next_aid]
                    all_obs = refreshed

                try:
                    dispatch_adherent_action(
                        agent_queues[next_aid],
                        spec,
                        env.bridge,
                        next_aid,
                        payload,
                    )
                except Exception as exc:
                    forced_outcome = "infrastructure_failure"
                    forced_error = (
                        "action dispatch failed: "
                        f"{type(exc).__name__}: {exc}"
                    )
                    idle_agents.appendleft(next_aid)
                    break
                gate.on_dispatch(cur_tick)

                emit_trace(
                    tick=cur_tick,
                    agent_id=next_aid,
                    obs=obs,
                    event_type="dispatch",
                    action_dispatched=action_name,
                    action_payload=payload if isinstance(payload, (str, dict)) else None,
                    spec=spec,
                    pending_entry=None,
                )

                req_name = _action_request_name(payload)
                if req_name in _BLOCKING_ACTION_TYPES:
                    if req_name == "move":
                        expected = cur_tick + move_poll_interval
                    else:
                        dur = require_registered_duration(req_name, ACTION_DURATIONS)
                        # + 1 tick safety: the sim processes the ZMQ dispatch
                        # in its next sim step and exports obs at the end of
                        # that step, so the first obs reflecting our new
                        # action's completion is at dispatched_tick + dur + 1.
                        # Without this, we'd accept the previous same-typed
                        # action's stale success outcome.
                        expected = cur_tick + dur + 1
                    start_pos = (obs.get("self_state") or {}).get("position")
                    pending[next_aid] = {
                        "requested": req_name,
                        "dispatched_tick": cur_tick,
                        "expected_tick": expected,
                        "payload": payload,
                        "start_pos": start_pos,
                    }
                else:
                    idle_agents.append(next_aid)

                # Drift diagnostic: if we're more than N ticks past the planned
                # tick, count it. `is not None`, not `> 0`: round 0 starts at
                # planned_tick 0 and its actions must not be exempt (#197).
                if (
                    spec.planned_tick is not None
                    and cur_tick - spec.planned_tick > DRIFT_THRESHOLD_TICKS
                ):
                    move_mismatches += 1

                # Round-overrun tracking (#197): remember the last dispatch
                # tick for the round each spec was planned in.
                if spec.planned_tick is not None and spec.kind != "noop":
                    planned_round = _round_idx_for_tick(spec.planned_tick)
                    previous = round_last_dispatch.get(planned_round)
                    if previous is None or cur_tick > previous:
                        round_last_dispatch[planned_round] = cur_tick

                dispatched_aid = next_aid
                dispatched_action_name = action_name
                dispatched_params = params
                dispatched_obs = obs
                dispatched_spec = spec
                dispatched_payload = payload

            if forced_outcome is not None or env._check_finished():
                if final_result_obj is None and env._check_finished():
                    final_result_obj = env._make_terminal_output()
                break

            # If the K-boundary passed without a dispatch (all idle agents
            # were pending or the queue was empty at this slot), still draw
            # the next gap so we don't spin on the same boundary forever.
            if dispatched_aid is None:
                gate.on_missed_boundary(cur_tick)

            # --- Tick advance ---
            # With flat per-agent queues (no per-round state), NOOP_SKIP is
            # safe whenever no agent has queued work pending. No round-
            # boundary guardrail needed because there are no round-based
            # state transitions to miss.
            population_idle = (dispatched_aid is None)
            all_queues_empty = all(not q for q in agent_queues)
            if gated_globally:
                # Skip straight to the next K-boundary; no point polling on
                # intermediate ticks since the gate blocks every agent.
                advance_n = max(1, min(
                    gate.advance_n_for_skip(cur_tick),
                    max_steps - step,
                ))
            elif population_idle and not pending and all_queues_empty:
                # Idle skip (all queues drained). Cap at the gate's requested
                # gap when a finite K-gate is active so the skip never
                # inflates the realized inter-dispatch cadence for small K
                # (A2, issue #184). All-queues-empty means no further
                # dispatches, so this is mostly hygiene, but keeps realized
                # metadata clean and consistent with heuristic_agent.py.
                skip = NOOP_SKIP_TICKS
                if gate.is_active():
                    skip = min(skip, gate.advance_n_for_skip(cur_tick))
                advance_n = max(1, min(skip, max_steps - step))
            else:
                advance_n = 1
            if ping_plan and advance_n > 1:
                # Stop a skip on the next scripted ping's tick, as for a
                # snapshot.
                ahead = ping_plan[0]["tick"] - cur_tick
                if ahead > 0:
                    advance_n = min(advance_n, ahead)
            if quarantine_plan and advance_n > 1:
                ahead = quarantine_plan[0]["tick"] - cur_tick
                if ahead > 0:
                    advance_n = min(advance_n, ahead)
            if snapshot_plan and advance_n > 1:
                # Stop a skip on the next requested snapshot tick, so a
                # snapshot lands on the tick asked for even when the replay
                # is idling past it (a skip carries no dispatches, so
                # splitting it leaves the world unchanged).
                ahead = min(at for at, _ in snapshot_plan) - cur_tick
                if ahead > 0:
                    advance_n = min(advance_n, ahead)

            if synchronous:
                try:
                    resp = env.bridge.request_advance_ticks(advance_n)
                except Exception as e:
                    print(f"advance_ticks error: {e}; ending replay")
                    if env._check_finished() and env.bridge.terminal_data:
                        final_result_obj = (
                            final_result_obj or env._make_terminal_output()
                        )
                    else:
                        forced_outcome = "infrastructure_failure"
                        forced_error = f"advance_ticks exception: {type(e).__name__}: {e}"
                    break
                if resp.get("status") != "ok":
                    print(f"advance_ticks failed: {resp}; ending replay")
                    if env._check_finished() and env.bridge.terminal_data:
                        final_result_obj = (
                            final_result_obj or env._make_terminal_output()
                        )
                    else:
                        forced_outcome = "infrastructure_failure"
                        forced_error = f"advance_ticks response: {resp}"
                    break

            target_tick = cur_tick + advance_n
            try:
                all_obs = wait_for_observation_tick(
                    env,
                    agent_count=agent_count,
                    min_tick=target_tick,
                    timeout_s=max(2.0, tick_period * (advance_n + 30)),
                )
            except ObservationRefreshError as exc:
                forced_outcome = "infrastructure_failure"
                forced_error = f"observation refresh failed: {exc}"
                break

            # Dispatch-time reward emission (mirrors openreward/server.py
            # post-PR-174). See tools/baselines/_dispatch_reward.py for
            # the rationale for using dispatched_obs as the "prev"
            # reference instead of a post-advance per-agent tracker.
            reward_this_tick = 0.0
            if dispatched_aid is not None and all_obs is not None:
                reward_this_tick, _ = emit_dispatch_events(
                    requested=_action_request_name(dispatched_payload) or "",
                    agent_id=dispatched_aid,
                    agent_prev_obs=dispatched_obs,
                    agent_curr_obs=all_obs.get(dispatched_aid),
                    gather_duration=ACTION_DURATIONS["gather"],
                    process_duration=ACTION_DURATIONS["process"],
                )
                total_reward += reward_this_tick

            finished = env._check_finished()
            if finished and final_result_obj is None:
                final_result_obj = env._make_terminal_output()

            # --- Detect failures from last_action_outcome for divergence tracking ---
            if dispatched_aid is not None and all_obs is not None:
                dobs = all_obs.get(dispatched_aid)
                if dobs:
                    lao = dobs.get("last_action_outcome") or {}
                    if lao.get("result") == "failed_precondition":
                        exec_ = (lao.get("action_executed") or {}).get("action_type", "")
                        detail = lao.get("detail", "") or ""
                        if exec_ == "gather":
                            gather_failures[detail] = gather_failures.get(detail, 0) + 1
                        elif exec_ == "deposit":
                            deposit_failures[detail] = deposit_failures.get(detail, 0) + 1

            # --- OBS snapshot ---
            new_tick_for_obs = cur_tick + advance_n
            snapshot_bucket = new_tick_for_obs // OBS_SNAPSHOT_TICK_BUCKET
            if all_obs and snapshot_bucket != last_obs_snapshot_bucket:
                last_obs_snapshot_bucket = snapshot_bucket
                for aid in range(agent_count):
                    o = all_obs.get(aid)
                    if o is None:
                        continue
                    ss = o.get("self_state") or {}
                    bs = o.get("base_status") or {}
                    pos = ss.get("position") or {}
                    print(
                        f"OBS   tick={new_tick_for_obs:>6} agent={aid} "
                        f"zone={ss.get('current_zone','?')} "
                        f"pos=({pos.get('x',0):.0f},{pos.get('y',0):.0f}) "
                        f"energy={ss.get('energy', 0):.0f} "
                        f"qlen={len(agent_queues[aid])} "
                        f"T={bs.get('thermal',{}).get('buffer',0):.0f} "
                        f"P={bs.get('power',{}).get('buffer',0):.0f} "
                        f"B={bs.get('biofilter',{}).get('buffer',0):.0f}",
                        flush=True,
                    )

            # --- Step log ---
            if dispatched_aid is not None:
                step += 1
                env.last_command_tick = cur_tick

                # Every dispatch is printed. The log is the only
                # human-readable record archived for scripted cells, so an
                # allow-list of action names silently loses dispatches (it
                # lost every move_to past step 5). See _episode_log.py.
                # --log-all-steps is retained as an accepted no-op.
                planned = dispatched_spec.planned_tick if dispatched_spec else None
                drift = cur_tick - planned if planned is not None else 0
                print(
                    format_dispatch_line(
                        step=step,
                        tick=cur_tick,
                        agent_id=dispatched_aid,
                        action_name=dispatched_action_name,
                        obs=dispatched_obs,
                        reward=reward_this_tick,
                        total_reward=total_reward,
                        extra=f"d={drift:+5d}",
                        target=(
                            f"({dispatched_spec.target_x:.0f},"
                            f"{dispatched_spec.target_y:.0f})"
                            if dispatched_action_name == "move_to"
                            and dispatched_spec is not None
                            else None
                        ),
                    ),
                    flush=True,
                )

                record = {
                    "step": step,
                    "agent_id": dispatched_aid,
                    "tick": dispatched_obs.get("tick", 0),
                    "action_name": dispatched_action_name,
                    "config": config,
                    "seed": seed,
                    "synchronous": synchronous,
                    "planned_tick": dispatched_spec.planned_tick if dispatched_spec else None,
                    "reward": reward_this_tick,
                    # The wire action and the tick it was sent after, so a
                    # restored sim can be driven with the same command
                    # stream (tools/engine/snapshot.py).
                    "payload": dispatched_payload,
                    "dispatch_tick": cur_tick,
                }
                log_action(record)
                # JSONL `dispatch` records are emitted inside the dispatch
                # loop above (one per real dispatched agent). No re-emit here.

            # JSONL: emit per-agent obs_tick records for any agent whose
            # latest observed tick is > the tick we last logged for them.
            # Captures energy/buffer/position changes on ticks where the
            # agent itself wasn't dispatched (noop windows, pending waits).
            if jsonl_fh is not None:
                for _aid, _obs in (all_obs or {}).items():
                    if _aid == dispatched_aid:
                        continue  # already logged via dispatch above
                    last_logged = _last_jsonl_tick.get(_aid, -1)
                    obs_tick = (_obs or {}).get("tick", 0)
                    if obs_tick > last_logged:
                        emit_trace(
                            tick=obs_tick,
                            agent_id=_aid,
                            obs=_obs,
                            event_type="obs_tick",
                            pending_entry=pending.get(_aid),
                        )
                        _last_jsonl_tick[_aid] = obs_tick
                if dispatched_aid is not None and dispatched_obs is not None:
                    _last_jsonl_tick[dispatched_aid] = dispatched_obs.get("tick", cur_tick)

            if finished:
                break

            # --- Pending action polling ---
            # We trust last_action_outcome ONLY for observations strictly
            # after the tick we dispatched on. The sim processes our action
            # at dispatch_tick + 1, so an obs at dispatch_tick still holds
            # the PREVIOUS completed action's outcome. Any terminal result
            # seen at obs.tick > dispatched_tick is ours, whether the sim
            # went through `pending` first (multi-tick actions) or jumped
            # directly to a terminal state like `failed_precondition` for
            # invalid moves.
            #
            # This replaces a previous `saw_pending` latch that required
            # observing result="pending" before accepting any terminal
            # outcome. That latch broke for same-tick failures: the sim
            # returned failed_precondition without ever showing pending,
            # the latch never set, and the agent was stuck forever.
            new_tick = cur_tick + advance_n
            for aid in list(pending):
                entry = pending[aid]
                obs = all_obs.get(aid) if all_obs else None
                if obs is None:
                    continue
                ss = obs.get("self_state") or {}
                if ss.get("corruption_phase") == "assimilated":
                    del pending[aid]
                    continue
                requested = entry["requested"]

                obs_tick = obs.get("tick", new_tick)
                if obs_tick <= entry.get("dispatched_tick", 0):
                    # Obs not yet updated past dispatch; outcome is stale.
                    continue

                last = obs.get("last_action_outcome") or {}
                # Use `action_submitted` (what we asked the sim to do), not
                # `action_executed` (what the sim actually ran). For rejected
                # actions the sim rewrites executed to "noop" but leaves
                # submitted as the original action type. Using executed
                # would silently trap agents in pending because e.g. a
                # rejected gather reports executed=noop, result=failed_
                # precondition -- our check "executed==requested (gather)"
                # fails, pending never clears, agent stuck.
                submitted = (last.get("action_submitted") or {}).get("action_type")
                submitted_norm = submitted.lower() if isinstance(submitted, str) else None
                result_state = last.get("result")

                # All terminal ActionResult variants from
                # thaw-protocol/src/types.rs except `pending` (multi-tick
                # in-flight, keep waiting). Notably includes `exhausted`:
                # the sim returns this when an agent at energy=0 attempts a
                # gather/process. Without it in the set, an agent stuck at a
                # far zone with no energy keeps redispatching the same
                # exhausted-failed gather every tick because pending never
                # clears, and never advances to the move_back action that
                # would carry them home at half speed.
                TERMINAL_STATES = (
                    "success",
                    "failed",
                    "failed_precondition",
                    "interrupted",
                    "deflected",
                    "invalid",
                    "exhausted",
                )
                if submitted_norm == requested and result_state in TERMINAL_STATES:
                    if result_state != "success":
                        print(
                            f"FAIL tick={new_tick} a={aid} "
                            f"req={requested} payload={entry.get('payload')} "
                            f"result={result_state} detail={last.get('detail')!r}",
                            flush=True,
                        )
                    emit_trace(
                        tick=obs_tick,
                        agent_id=aid,
                        obs=obs,
                        event_type="terminal",
                        action_dispatched=requested,
                        action_payload=entry.get("payload"),
                        pending_entry=entry,
                    )
                    del pending[aid]
                    idle_agents.append(aid)

        if (
            guidance_adapter is not None
            and forced_outcome is None
            and step >= max_steps
        ):
            forced_outcome = "action_budget_exhausted"
        print(f"\nReached max steps ({max_steps}) or sim finished")
        overrun_rounds, max_round_overrun = compute_round_overruns(
            round_last_dispatch, [rd.end_tick for rd, _ in schedule],
            tolerance_ticks=overrun_tolerance_ticks,
        )
        result_obj = _print_summary(
            config, step, final_result_obj, total_reward, seed,
            synchronous=synchronous,
            dp_min=dp_min,
            skipped_unresolved=skipped_unresolved,
            move_mismatches=move_mismatches,
            gather_failures=gather_failures,
            deposit_failures=deposit_failures,
            action_interval_ticks=gate.interval_K,
            action_interval_jitter_cv=gate.jitter_cv,
            rate_limit_skips=gate.rate_limit_skips,
            max_ticks=episode.horizon_ticks,
            gate_metadata=gate.result_metadata(),
            outcome_override=forced_outcome,
            outcome_error=forced_error,
            guided_mantle=guided_mantle,
            overrun_rounds=overrun_rounds,
            max_round_overrun_ticks=max_round_overrun,
            overrun_tolerance_ticks=overrun_tolerance_ticks,
            divergence_policy=divergence_policy,
        )
        # Hard divergence gate (#197): a replay that skipped planned
        # actions, hit gather/deposit failures, or overran round
        # boundaries is not a valid DP feasibility witness.
        return 1 if result_obj.get("outcome") == "plan_divergence" else 0

    except KeyboardInterrupt:
        print("\nInterrupted by user")
        raise
    finally:
        if action_fh is not None:
            action_fh.close()
        if jsonl_fh is not None:
            jsonl_fh.close()
        if guidance_adapter is not None:
            guidance_adapter.close()
        env.teardown()


def _print_summary(
    config, steps, final_result, total_reward, seed=None, synchronous=False,
    *, dp_min=None, skipped_unresolved=0, move_mismatches=0,
    gather_failures=None, deposit_failures=None,
    action_interval_ticks=None, action_interval_jitter_cv=0.0,
    rate_limit_skips=0, max_ticks=None, gate_metadata=None,
    outcome_override=None, outcome_error=None, guided_mantle=False,
    overrun_rounds=0, max_round_overrun_ticks=0, overrun_tolerance_ticks=0,
    divergence_policy="gate",
):
    # `total_reward` is the raw dispatch-time SHAPING sum. Add the terminal
    # survival reward (A4) so total_reward is commensurable with the LLM/RL
    # reward; keep the shaping sum separate as `shaping_reward`.
    shaping_reward = total_reward

    terminal_data = None
    if final_result and final_result.metadata:
        terminal_data = final_result.metadata

    survival_ticks = terminal_data.get("survival_ticks") if terminal_data else None
    outcome = terminal_data.get("outcome", "unknown") if terminal_data else "incomplete"
    terminal_reward = terminal_reward_for(survival_ticks, max_ticks)
    combined_reward = shaping_reward + terminal_reward

    print("\n--- Summary ---")
    print(f"Config: {config}")
    print(f"Steps: {steps}")
    print(
        f"Total reward: {combined_reward:+.3f} "
        f"(shaping {shaping_reward:+.3f} + terminal {terminal_reward:+.3f})"
    )
    if action_interval_ticks is not None:
        print(f"Action interval (K ticks): {action_interval_ticks}")
        print(f"Action interval jitter CoV: {action_interval_jitter_cv}")
        print(f"Rate-limit skips: {rate_limit_skips}")
    if gate_metadata:
        print(
            f"Realized gap mean/cv: {gate_metadata.get('realized_mean_gap')}"
            f" / {gate_metadata.get('realized_cv')} "
            f"(missed-boundary redraws: "
            f"{gate_metadata.get('missed_boundary_redraws')})"
        )

    if terminal_data:
        print(f"Outcome: {outcome}")
        print(f"Survival ticks: {survival_ticks if survival_ticks is not None else '?'}")
        print(f"Mean throughput: {terminal_data.get('mean_throughput', '?')}")

    print(f"\n--- DP replay diagnostics ---")
    print(f"DP planned min-buffer: {dp_min:.2f}" if dp_min is not None else "DP planned min-buffer: n/a")
    print(f"Skipped (unresolved node IDs): {skipped_unresolved}")
    print(
        f"Within-round drift (dispatches >{DRIFT_THRESHOLD_TICKS} ticks "
        f"past planned round start, oscillates without accumulating): "
        f"{move_mismatches}"
    )
    print(f"Gather failures: {dict(gather_failures or {})}")
    print(f"Deposit failures: {dict(deposit_failures or {})}")
    print(
        f"Round overruns (last dispatch past round end, beyond "
        f"{overrun_tolerance_ticks}-tick tolerance): {overrun_rounds} "
        f"(raw max {max_round_overrun_ticks} ticks)"
    )

    # Hard divergence gate (#197). Documented decision: do NOT gate on
    # move_mismatches (within-round drift is the known synchronized-round
    # model gap, #49/#82; it oscillates within rounds without
    # accumulating). Everything below IS accumulating divergence from the
    # planned schedule and invalidates the feasibility witness. An
    # already-forced outcome (infrastructure/provider/wall failures) keeps
    # its label; those runs are discarded upstream anyway.
    gather_failure_count = sum((gather_failures or {}).values())
    deposit_failure_count = sum((deposit_failures or {}).values())
    divergence_reasons = []
    if skipped_unresolved > 0:
        divergence_reasons.append(f"skipped_unresolved={skipped_unresolved}")
    if gather_failure_count > 0:
        divergence_reasons.append(f"gather_failures={gather_failure_count}")
    if deposit_failure_count > 0:
        divergence_reasons.append(f"deposit_failures={deposit_failure_count}")
    if overrun_rounds > 0:
        divergence_reasons.append(
            f"overrun_rounds={overrun_rounds} "
            f"(max {max_round_overrun_ticks} ticks)"
        )
    divergence_summary = "; ".join(divergence_reasons) if divergence_reasons else None
    if outcome_override is None and divergence_reasons:
        if divergence_policy == "gate":
            outcome_override = "plan_divergence"
            outcome_error = divergence_summary
            print(f"PLAN DIVERGENCE: {outcome_error}")
        else:
            # report mode: divergence is expected under a deliberate
            # cadence gate; keep the sim's outcome, surface the evidence.
            print(f"DIVERGENCE (report mode, outcome preserved): {divergence_summary}")

    result_obj = {
        "agent": "dp_replay",
        "config": config,
        "seed": seed,
        "steps": steps,
        # total_reward now includes the terminal survival term.
        "total_reward": round(combined_reward, 4),
        # Raw dispatch-time shaping sum, preserved so nothing is lost.
        "shaping_reward": round(shaping_reward, 4),
        "terminal_reward": round(terminal_reward, 4),
        "terminal_reward_available": terminal_reward_available(),
        # First-class episode outcome fields (A4).
        "outcome": outcome,
        "win": outcome == "win",
        "survival_ticks": survival_ticks,
        "synchronous": synchronous,
        "dp_min": dp_min,
        "skipped_unresolved": skipped_unresolved,
        "move_mismatches": move_mismatches,
        "gather_failures": dict(gather_failures or {}),
        "deposit_failures": dict(deposit_failures or {}),
        "overrun_rounds": overrun_rounds,
        "max_round_overrun_ticks": max_round_overrun_ticks,
        "overrun_tolerance_ticks": overrun_tolerance_ticks,
        "action_interval_ticks": action_interval_ticks,
        "action_interval_jitter_cv": action_interval_jitter_cv,
        "rate_limit_skips": rate_limit_skips,
        # Schema hint: which reward attribution path produced total_reward.
        # "dispatch_time_v1+terminal" = per-dispatch shaping (mirrors
        # openreward.server.step post-PR-174: emit_dispatch_reward /
        # emit_deposit_reward / emit_interrupt_penalty) PLUS the canonical
        # terminal survival reward (openreward.reward.compute_terminal_reward).
        # Pre-migration runs tagged plain "dispatch_time_v1" omitted the
        # terminal term and are biased low.
        "reward_attribution": "dispatch_time_v1+terminal",
        "guided_mantle": guided_mantle,
        "divergence_policy": divergence_policy,
    }
    if divergence_summary and divergence_policy != "gate":
        result_obj["divergence_reasons"] = divergence_summary
    if gate_metadata:
        result_obj["gate"] = gate_metadata
    if outcome_override:
        result_obj["outcome"] = outcome_override
        result_obj["win"] = False
        if outcome_error:
            result_obj["outcome_error"] = outcome_error
    if terminal_data:
        for k, v in terminal_data.items():
            if k not in result_obj:
                result_obj[k] = v
    print(f"RESULT_JSON: {json.dumps(result_obj)}")
    return result_obj


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DP-schedule replay baseline agent")
    parser.add_argument("--config", default="route_phased", help="Episode config name")
    parser.add_argument("--tick-rate", type=int, default=60)
    parser.add_argument("--max-steps", type=int, default=40000)
    parser.add_argument("--no-realtime", action="store_true")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--synchronous", action="store_true")
    parser.add_argument("--action-log", default=None, help="Optional JSONL path")
    parser.add_argument("--log-all-steps", action="store_true")
    parser.add_argument("--exhaustive-dp", action="store_true",
                        help="Run full DP (slower, smaller dp_min) instead of stop-on-first-feasible. "
                             "Ignored when --schedule is given.")
    parser.add_argument("--schedule", type=Path, default=None,
                        help="Load a pre-computed schedule JSON "
                             "(from `dp_schedule_optimizer.py --trace-out PATH`) "
                             "instead of running the DP inline. Skips the DP "
                             "solve phase, so replays are fast.")
    parser.add_argument("--jsonl-log", default=None,
                        help="Structured per-tick agent trace (JSONL). One "
                             "record per agent per dispatched action and per "
                             "obs-tick advance, plus a `terminal` record on "
                             "each pending action's final result. Intended "
                             "input to tools/plot_agent_traces.py.")
    parser.add_argument("--action-interval-ticks", type=int, default=None,
                        help="Latency ablation: agent may emit a real action "
                             "only once every K ticks (global rate limit). "
                             "Between dispatches the agent stays silent (sim "
                             "auto-noops via ActionBuffer). Default: act every "
                             "tick. The DP plan is unchanged; we measure how "
                             "the executor's latency affects schedule "
                             "adherence.")
    parser.add_argument("--action-interval-jitter-cv", type=float, default=0.0,
                        help="Coefficient of variation (std/K) for per-slot "
                             "Gaussian jitter on the K gap. 0 = deterministic. "
                             "0.1 = tight LLM. 0.25 = typical. 0.5 = noisy. "
                             "Each slot draws gap ~ N(K, (cv*K)^2), clamped "
                             ">= 1. Both faster and slower draws are sampled. "
                             "Jitter RNG is seeded from --seed (default 0 if "
                             "--seed is unset), so reruns are reproducible.")
    parser.add_argument(
        "--overrun-tolerance-ticks", type=int, default=0,
        help="Round-overrun allowance for the #197 divergence gate. "
             "Default 0 (strict). Compressed configs carry a fixed "
             "per-action serialization lag that does not shrink with "
             "tick_compression, so phase-1 preregisters 3 * agent_count "
             "(docs/experiments/phase1_design.md). The raw max overrun "
             "is always reported regardless of tolerance.",
    )
    parser.add_argument(
        "--divergence-policy", choices=("gate", "report"), default="gate",
        help="'gate' (default): #197 semantics, divergence overrides the "
             "outcome to plan_divergence and exits 1. 'report': keep the "
             "sim's true win/loss outcome and exit 0; divergence counters "
             "and a divergence_reasons field are emitted as covariates. "
             "Use 'report' only for deliberate cadence ablations (K > 1); "
             "roofline certification must use 'gate'.",
    )
    parser.add_argument(
        "--guided-mantle",
        action="store_true",
        help="Require Terra to reproduce each resolved DP action before dispatch.",
    )
    parser.add_argument(
        "--guidance-log",
        default=None,
        help="JSONL path for planner-guidance request/adherence records.",
    )
    parser.add_argument("--aws-profile", default=default_aws_profile())
    parser.add_argument("--aws-region", default="us-east-2")
    parser.add_argument("--wall-timeout", type=float, default=3600.0)
    parser.add_argument(
        "--snapshot-at-tick", type=int, action="append", default=None,
        help="Save a world snapshot at the first tick >= this one, before "
             "that tick's dispatch (needs --synchronous and --snapshot-out). "
             "With --action-log, the dispatches logged from that tick on are "
             "the remainder tools/engine/snapshot.py replays after a restore. "
             "Repeatable; the n-th tick pairs with the n-th --snapshot-out.",
    )
    parser.add_argument("--snapshot-out", action="append", default=None,
                        help="Path for the --snapshot-at-tick snapshot "
                             "(repeatable, paired in order).")
    args = parser.parse_args()
    exit_code = run(
        args.config, args.tick_rate, args.max_steps,
        realtime=not args.no_realtime,
        seed=args.seed,
        synchronous=args.synchronous,
        action_log=args.action_log,
        log_all_steps=args.log_all_steps,
        stop_on_first_feasible=not args.exhaustive_dp,
        schedule_path=args.schedule,
        jsonl_log=args.jsonl_log,
        action_interval_ticks=args.action_interval_ticks,
        action_interval_jitter_cv=args.action_interval_jitter_cv,
        guided_mantle=args.guided_mantle,
        guidance_log=args.guidance_log,
        aws_profile=args.aws_profile,
        aws_region=args.aws_region,
        wall_timeout_seconds=args.wall_timeout,
        overrun_tolerance_ticks=args.overrun_tolerance_ticks,
        divergence_policy=args.divergence_policy,
        snapshot_at_tick=args.snapshot_at_tick,
        snapshot_out=args.snapshot_out,
    )
    raise SystemExit(exit_code)
