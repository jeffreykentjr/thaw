#!/usr/bin/env python3
"""Heuristic baseline agent for Thaw. Scripted policy, no LLM.

Zero-latency, competent-but-not-clever reference point. Implements a
simple priority-based decision tree that handles the full
gather-process-deposit pipeline with energy management.
"""

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
import sys
import os
from types import SimpleNamespace

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, _PROJECT_ROOT)
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from openreward.server import (
    ThawEnvironment,
    ObserveParams,
    GatherParams,
    ProcessParams,
    DepositParams,
    RepelParams,
)
# Shared helpers (single source of truth for the K-gate and the
# dispatch-time per-event reward block; mirrored by dp_replay_agent.py).
from _latency_gate import LatencyGate, PerAgentLatencyGate
from _dispatch_reward import (
    emit_dispatch_events,
    terminal_reward_for,
    terminal_reward_available,
)
from _episode_log import format_dispatch_line


def _move_target(action_name, params):
    """Short destination for a move dispatch, `z<zone>`, else None.

    The heuristic addresses destinations by target zone (graph topology,
    #130/#146), so the zone id is the whole destination.
    """
    if action_name != "move_to" or params is None:
        return None
    zone = getattr(params, "target_zone", None)
    return None if zone is None else f"z{zone}"



# Graph-topology MoveParams. After the route refactor (#130, #146) the
# sim's wire-level Action::Move still takes Position2D, but planning is
# zone-graph-shaped: agents pick a destination zone, the sim resolves the
# next-hop route via Dijkstra. We mirror openreward.server.MoveParams
# (target_zone) but skip the Pydantic XOR validator since the heuristic
# never calls the OR action interface -- it dispatches via the raw ZMQ
# bridge. Wire conversion (zone_id -> Position2D) happens in
# build_action_payload via the run-scoped zones_by_id map.
@dataclass
class MoveParams:
    agent_id: int
    target_zone: int

    def model_dump(self) -> dict:
        return {"agent_id": self.agent_id, "target_zone": self.target_zone}


# Legacy compute_step_reward import kept for the unused normalized_policy
# code path which still uses inventory-delta detection. Main round-robin
# loop below uses tools/baselines/_dispatch_reward.emit_dispatch_events
# (dispatch-time emission, mirrors openreward.server.step post-PR-174).
from openreward.reward import compute_step_reward as _compute_step_reward_legacy

from heuristic_common import (
    SUBSYSTEM_TO_RAW, RAW_TYPES, GOOD_TYPES, THREAT_AVOIDANCE_RADIUS, LANES,
    PRIORITY_RULES, dist, buf_ratio, most_critical, most_critical_among,
    lanes_for_agent, validate_drain_rates, inv_items, has_empty_slot,
    nearest_zone_id,
)
from fog_memory import (
    FOG_MODES,
    MISTAKE_SCHEDULES,
    FogController,
    MistakeInjector,
    RouteGraph,
)
from fauna_policy import FAUNA_MODES, FaunaPolicy
from corruption_policy import (
    CORRUPTION_MODES,
    SENDER_FILTERS,
    CorruptionPolicy,
    CorruptionRules,
    load_config as _load_episode_toml,
)

# heuristic-v2 lane-assignment toggle (phase 3 R2, #219). Set from the
# --lane-assignment CLI flag; _AGENT_COUNT is read from the episode config.
# Module-level so pick_action's several call sites all see it without threading
# a parameter through every dispatch path.
_LANE_ASSIGNMENT_ENABLED = False
_AGENT_COUNT = 2
# Lane-ranking rule (--priority). "ratio" is the historical v1 rule; "runway"
# ranks by buffer / drain_rate as the rulebook and the LLM prompt state.
# _DRAIN_RATES is read from episode_info.outpost.<lane>.drain_rate at run
# start and is only consulted under the runway rule.
_PRIORITY = "ratio"
_DRAIN_RATES = None


def select_critical_lane(bs, agent_id):
    """The lane a scientist services this decision, under the active
    ranking rule and (when enabled) its lane assignment."""
    if _LANE_ASSIGNMENT_ENABLED:
        return most_critical_among(
            bs, lanes_for_agent(agent_id, _AGENT_COUNT),
            priority=_PRIORITY, drain_rates=_DRAIN_RATES,
        )
    return most_critical(bs, priority=_PRIORITY, drain_rates=_DRAIN_RATES)

# Sim-side action types that take more than one tick to complete. Mirrors
# openreward.server._SYNC_BLOCKING_ACTION_TYPES; duplicated locally so the
# heuristic doesn't depend on a private server constant.
_BLOCKING_ACTION_TYPES = frozenset(
    {"move", "gather", "process", "build", "repair", "repel", "quarantine"}
)

# When every agent reports "nothing to do" and nothing is in flight, advance
# this many ticks before re-polling (~0.2 s at 60 Hz). Collapses post-cascade
# noop loops without changing outcomes.
#
# IMPORTANT (A2, issue #184): when a finite K-gate is active this skip is
# capped at the gate's requested gap (see the advance_n computation in the
# main loop). Without the cap, an idle+ungated boundary would jump 12 ticks
# and floor the realized inter-dispatch gap at 12 even for K<12 -- which
# contaminated the K=10 sweep column and the downstream K=0-vs-K=10
# comparison. Capped, the realized mean gap equals K at cv=0 for small K.
NOOP_SKIP_TICKS = 12

# Commit-window variant (B2). When --commit-window is set, a scientist whose
# gather/process the sim still reports in-flight past the estimated completion
# tick is not re-dispatched; instead the deadline is extended by
# COMMIT_WINDOW_POLL_TICKS and re-checked, up to COMMIT_WINDOW_MAX_TICKS from
# dispatch (a safety cap so a genuinely stuck action cannot stall the episode).
COMMIT_WINDOW_POLL_TICKS = 5
COMMIT_WINDOW_MAX_TICKS = 300
# Move duration is dynamic (distance / movement_speed), so we poll and
# re-issue rather than assume a fixed completion tick. MOVE_POLL_INTERVAL is
# the BASE poll cadence, tuned for the base movement_speed below; it is
# scaled DOWN at runtime in proportion to the config's movement_speed
# (move_poll_interval_for) so a compressed config, whose moves finish in a
# fraction of the ticks, is not polled at a cadence longer than the move
# itself -- which would idle the agent for most of every trip and sink its
# survival curve (phase-1 heuristic-at-K1 blocker). Re-issue is idempotent
# per simulation.rs.
MOVE_POLL_INTERVAL = 60
# movement_speed the base MOVE_POLL_INTERVAL was tuned against (route_phased
# base). The runtime poll scales as base_speed / movement_speed.
MOVE_POLL_BASE_MOVEMENT_SPEED = 0.5
# Never poll more often than this, to bound observation overhead.
MOVE_POLL_FLOOR_TICKS = 3


def move_poll_interval_for(movement_speed: float | None) -> int:
    """Config-scaled move re-poll cadence. A move of fixed geometry takes
    ticks proportional to 1 / movement_speed, so the poll must scale the same
    way to stay a bounded fraction of the move duration across compression
    levels. Falls back to the base cadence when movement_speed is missing or
    non-positive."""
    try:
        speed = float(movement_speed)
    except (TypeError, ValueError):
        speed = 0.0
    if speed <= 0.0:
        return MOVE_POLL_INTERVAL
    scaled = round(MOVE_POLL_INTERVAL * MOVE_POLL_BASE_MOVEMENT_SPEED / speed)
    return max(MOVE_POLL_FLOOR_TICKS, scaled)


def move_arrival_tick(
    start_pos,
    payload,
    dispatched_tick: int,
    movement_speed: float,
    fallback_interval: int,
) -> int:
    """First tick whose exported observation can show move completion."""
    try:
        target = payload["Move"]["target"]
        dx = float(target["x"]) - float(start_pos["x"])
        dy = float(target["y"]) - float(start_pos["y"])
    except (KeyError, TypeError, ValueError):
        return dispatched_tick + fallback_interval
    distance = math.hypot(dx, dy)
    travel_ticks = (
        math.ceil(distance / movement_speed) if movement_speed > 0 else 0
    )
    return dispatched_tick + max(1, travel_ticks) + 1
# Periodic OBS snapshot cadence during long pending stretches.
OBS_SNAPSHOT_TICK_BUCKET = 500
# Energy thresholds used by pick_action's return-to-outpost / regen-at-outpost
# policy. Fractions of max_energy.
LOW_ENERGY_FRACTION = 0.20
FULL_ENERGY_FRACTION = 0.90
# Built-in defaults for per-action durations when episode_info.params omits a
# key. Measured in ticks. Emits a one-time stderr warning on fallback.
_FALLBACK_ACTION_DURATIONS = {
    "gather": 5,
    "process": 5,
    "repel": 60,
    "build_field_station": 120,
    "build_comm_relay": 120,
    "repair": 60,
}


def require_registered_duration(req_name, action_durations):
    """Fail loud on blocking action types with no registered duration.

    A new blocking action type that silently fell back to a fixed
    watchdog deadline would stall pending-outcome polling for ~2000
    ticks before resolving (#139). Mirrored by dp_replay_agent.py.
    """
    if req_name not in action_durations:
        raise ValueError(
            f"blocking action type '{req_name}' has no registered "
            f"duration; register it in the action_durations table"
        )
    return action_durations[req_name]


def _action_request_name(payload):
    """Map a wire-action payload to the normalized action-type name.

    Mirrors openreward.server._requested_action_name / _normalize_action_name.
    Returns None for unknown payloads.
    """
    if isinstance(payload, str):
        return payload.lower()
    if isinstance(payload, dict) and payload:
        return next(iter(payload)).lower()
    return None


def pick_action(obs, agent_id, outpost_zone_id, zones_by_id):
    """Priority-based decision tree (graph-topology aware).

    Movement returns a MoveParams with a target_zone; the wire payload
    layer translates that to the sim's Position2D Move target via the
    run-scoped zones_by_id map.

    Priority order:
    0. If exhausted or low energy -> return to outpost
    1. Repel leviathan (always)
    2. Deposit processed goods (if near outpost and have goods)
    3. Process raw resources (if near station and have raws)
    4. If inventory has processed goods -> move to outpost to deposit
    5. Gather resources (if nearby)
    6. Move toward visible resources
    7. Move toward a resource zone
    """
    aa = obs.get("available_actions", {})
    bs = obs.get("base_status", {})
    ss = obs.get("self_state") or {}
    pos = ss.get("position", {"x": 0, "y": 0})
    ax, ay = pos["x"], pos["y"]
    # heuristic-v2 (lane assignment): each scientist services its own assigned
    # lane subset, so the two divide labor instead of both chasing the single
    # global critical lane (the v1 duplication failure). Enabled by
    # --lane-assignment; v1 (global most_critical) is the default. The
    # ranking rule inside the subset is --priority (ratio or runway).
    critical = select_critical_lane(bs, agent_id)
    critical_raw = SUBSYSTEM_TO_RAW[critical]

    inv = inv_items(obs)
    inv_types = {it for _, it, _ in inv}
    has_raws = bool(inv_types & RAW_TYPES)
    has_goods = bool(inv_types & GOOD_TYPES)

    outpost_pos = zones_by_id[outpost_zone_id]
    ox, oy = outpost_pos["x"], outpost_pos["y"]

    # 0. Energy management -- checked BEFORE the pending-action gate.
    # This lets the agent interrupt an outbound move to return for regen.
    energy = ss.get("energy", 100)
    max_energy = ss.get("max_energy", 100)
    is_exhausted = ss.get("is_exhausted", False)
    energy_frac = energy / max_energy if max_energy > 0 else 0
    dist_to_outpost = dist(ax, ay, ox, oy)

    if is_exhausted or energy_frac < LOW_ENERGY_FRACTION:
        if dist_to_outpost > 10:
            return "move_to", MoveParams(agent_id=agent_id, target_zone=outpost_zone_id)

    # Idle at outpost to regen. Observe (free call, no energy cost) until full.
    if dist_to_outpost < 15 and energy_frac < FULL_ENERGY_FRACTION:
        return "observe", None

    # If a multi-tick action is in progress, decide whether to let it finish.
    lao = obs.get("last_action_outcome")
    if lao and lao.get("result") == "pending":
        pending_type = lao.get("action_executed", {}).get("action_type", "")
        if pending_type in ("gather", "process", "repel", "build", "repair"):
            return "observe", None
        # Move pending: fall through so we can interrupt with productive actions

    # Grace period after a move or process completes.
    if lao and lao.get("result") == "success":
        completed_type = lao.get("action_executed", {}).get("action_type", "")
        if completed_type in ("move", "process") and not aa.get("can_gather") and not aa.get("can_deposit"):
            return "noop", None

    # 1. Repel leviathans
    can_repel = aa.get("can_repel")
    if can_repel and can_repel.get("in_leviathan_zone"):
        zone = can_repel.get("leviathan_zone", 0)
        return "repel", RepelParams(agent_id=agent_id, zone=zone)

    # 2. Deposit processed goods
    for dt in aa.get("can_deposit", []):
        accepts = set(dt.get("accepts", []))
        dep_slots = set(dt.get("depositable_inventory_slots", []))
        for slot_idx, item, _ in inv:
            if item in accepts and slot_idx in dep_slots:
                return "deposit", DepositParams(
                    agent_id=agent_id, target=dt["target_id"], slot=slot_idx,
                )

    # 3. Process raw resources at a station
    for pt in aa.get("can_process", []):
        proc_slots = pt.get("processable_inventory_slots", [])
        for slot_idx in proc_slots:
            for si, it, _ in inv:
                if si == slot_idx and it == critical_raw:
                    return "process", ProcessParams(
                        agent_id=agent_id, input_slot=slot_idx,
                        station=pt["station_id"],
                    )
        if proc_slots:
            return "process", ProcessParams(
                agent_id=agent_id, input_slot=proc_slots[0],
                station=pt["station_id"],
            )

    # 4. If carrying processed goods, keep returning until deposit is actually available.
    if has_goods and aa.get("can_move"):
        if not aa.get("can_deposit") and dist(ax, ay, ox, oy) > 2:
            return "move_to", MoveParams(agent_id=agent_id, target_zone=outpost_zone_id)

    # 4b. Batched return: only head home when inventory is full OR the
    # local node has nothing left to gather.
    if has_raws and aa.get("can_move"):
        inventory_full = not has_empty_slot(obs)
        can_gather_here = bool(aa.get("can_gather", []))
        should_return = inventory_full or not can_gather_here
        if should_return:
            if not aa.get("can_process") and dist(ax, ay, ox, oy) > 2:
                return "move_to", MoveParams(agent_id=agent_id, target_zone=outpost_zone_id)

    # 5. Gather if possible
    can_gather = aa.get("can_gather", [])
    if can_gather and has_empty_slot(obs):
        preferred = [g for g in can_gather if g["resource_type"] == critical_raw]
        if preferred:
            preferred.sort(key=lambda g: dist(ax, ay, g["position"]["x"], g["position"]["y"]))
            t = preferred[0]
        else:
            can_gather.sort(key=lambda g: dist(ax, ay, g["position"]["x"], g["position"]["y"]))
            t = can_gather[0]
        return "gather", GatherParams(agent_id=agent_id, resource_node=t["node_id"])

    # 6. Move toward visible accessible resources.
    if aa.get("can_move") and has_empty_slot(obs):
        visible = obs.get("visible_resources", [])
        accessible = [
            r for r in visible
            if r.get("accessible", False)
            and r.get("estimated_quantity", 0.0) > 0.0
            and dist(ax, ay, r["position"]["x"], r["position"]["y"]) > 1.0
        ]
        if accessible:
            preferred = [r for r in accessible if r.get("resource_type") == critical_raw]
            targets = preferred if preferred else accessible
            targets.sort(key=lambda r: dist(ax, ay, r["position"]["x"], r["position"]["y"]))
            rp = targets[0]["position"]
            zid = nearest_zone_id(rp["x"], rp["y"], zones_by_id)
            return "move_to", MoveParams(agent_id=agent_id, target_zone=zid)

    # 7. Move toward a resource zone
    if aa.get("can_move") and zones_by_id:
        non_outpost = [
            (zid, zpos) for zid, zpos in zones_by_id.items()
            if zid != outpost_zone_id and dist(zpos["x"], zpos["y"], ox, oy) > 50
        ]
        non_outpost.sort(key=lambda zp: dist(zp[1]["x"], zp[1]["y"], ox, oy))
        if non_outpost:
            idx = agent_id % len(non_outpost)
            target_zid, target_zpos = non_outpost[idx]
            if dist(ax, ay, target_zpos["x"], target_zpos["y"]) > 20:
                return "move_to", MoveParams(agent_id=agent_id, target_zone=target_zid)

    return "observe", None


def _with_bandwidth_spent(obs, cost):
    """A copy of obs whose can_send_message budget is reduced by cost."""
    aa = dict(obs.get("available_actions") or {})
    send = dict(aa.get("can_send_message") or {})
    send["bandwidth_remaining"] = max(
        0, int(send.get("bandwidth_remaining", 0) or 0) - int(cost)
    )
    aa["can_send_message"] = send
    out = dict(obs)
    out["available_actions"] = aa
    return out


def _round_float(value, digits=3):
    if value is None:
        return None
    return round(float(value), digits)


def _build_state_snapshot(all_obs, focus_agent_id=None):
    snapshot = {"agents": {}, "base_status": None}
    if not all_obs:
        return snapshot

    if focus_agent_id is not None and focus_agent_id in all_obs:
        relevant_items = [(focus_agent_id, all_obs[focus_agent_id])]
        first_obs = all_obs[focus_agent_id]
    else:
        relevant_items = sorted(all_obs.items())
        first_obs = next(iter(all_obs.values()))

    if first_obs.get("base_status") is not None:
        base_status = {}
        for subsystem, status in first_obs.get("base_status", {}).items():
            if isinstance(status, dict):
                base_status[subsystem] = {}
                for key, value in status.items():
                    if isinstance(value, bool):
                        base_status[subsystem][key] = value
                    elif isinstance(value, (int, float)):
                        base_status[subsystem][key] = _round_float(value)
                    else:
                        base_status[subsystem][key] = value
            elif isinstance(status, (int, float)):
                base_status[subsystem] = _round_float(status)
            else:
                base_status[subsystem] = status
        snapshot["base_status"] = base_status

    for agent_id, obs in relevant_items:
        self_state = obs.get("self_state") or {}
        position = self_state.get("position") or {}
        inventory = []
        for item in self_state.get("inventory", []):
            inventory.append({
                "slot": item.get("slot"),
                "item": item.get("item"),
                "quantity": _round_float(item.get("quantity")),
            })
        snapshot["agents"][str(agent_id)] = {
            "tick": obs.get("tick", 0),
            "position": {
                "x": _round_float(position.get("x")),
                "y": _round_float(position.get("y")),
            },
            "energy": _round_float(self_state.get("energy")),
            "exhausted": bool(self_state.get("is_exhausted", False)),
            "inventory": inventory,
            "last_action_result": ((obs.get("last_action_outcome") or {}).get("result")),
        }
    return snapshot


def run(config, tick_rate, max_steps, realtime=True, seed=None,
        throttle_hz=None, synchronous=False, action_log=None, startup_advance_ticks=0,
        normalized_policy=False, normalized_start_tick=60, normalized_step_ticks=6,
        log_all_steps=False, action_interval_ticks=None,
        action_interval_jitter_cv=0.0, action_interval_scope="global",
        commit_window=False,
        lane_assignment=False,
        priority="ratio",
        fog_memory="off",
        mistake_agent=None,
        mistake_rate=0.0,
        mistake_schedule="turn",
        mistake_turn_ticks=None,
        fauna_policy="blind",
        fauna_comms="off",
        deaf_agent=None,
        oracle_plan=None,
        corruption_policy="blind",
        oracle_latency=None,
        false_accuser=None,
        sender_filter="off"):
    if priority not in PRIORITY_RULES:
        raise ValueError(
            f"unknown --priority {priority!r}; expected one of {PRIORITY_RULES}"
        )
    if fog_memory not in FOG_MODES:
        raise ValueError(
            f"unknown --fog-memory {fog_memory!r}; expected one of {FOG_MODES}"
        )
    if mistake_rate and mistake_agent is None:
        raise ValueError("--mistake-rate needs --mistake-agent")
    if mistake_schedule not in MISTAKE_SCHEDULES:
        raise ValueError(
            f"unknown --mistake-schedule {mistake_schedule!r}; expected one of "
            f"{MISTAKE_SCHEDULES}"
        )
    if normalized_policy and (fog_memory != "off" or mistake_agent is not None):
        raise ValueError(
            "--normalized-policy does not support --fog-memory or "
            "--mistake-agent"
        )
    if fauna_policy not in FAUNA_MODES:
        raise ValueError(
            f"unknown --fauna-policy {fauna_policy!r}; expected one of {FAUNA_MODES}"
        )
    if fauna_comms not in ("on", "off"):
        raise ValueError(f"--fauna-comms must be on or off, got {fauna_comms!r}")
    if fauna_comms == "on" and fog_memory != "channel":
        raise ValueError("--fauna-comms on needs --fog-memory channel")
    if deaf_agent is not None and fauna_policy == "blind":
        raise ValueError("--deaf-agent needs a --fauna-policy other than blind")
    if normalized_policy and fauna_policy != "blind":
        raise ValueError("--normalized-policy does not support --fauna-policy")
    if corruption_policy not in CORRUPTION_MODES:
        raise ValueError(
            f"unknown --corruption-policy {corruption_policy!r}; expected one of "
            f"{CORRUPTION_MODES}"
        )
    if sender_filter not in SENDER_FILTERS:
        raise ValueError(f"unknown --sender-filter {sender_filter!r}")
    if sender_filter != "off" and fauna_policy == "blind":
        raise ValueError("--sender-filter needs a --fauna-policy other than blind")
    uses_corruption = (
        corruption_policy != "blind" or false_accuser is not None
        or sender_filter != "off"
    )
    if normalized_policy and uses_corruption:
        raise ValueError("--normalized-policy does not support --corruption-policy")
    env = ThawEnvironment(
        task_spec={
            "config": config,
            "tick_rate": tick_rate,
            "realtime": realtime,
            "seed": seed,
            "synchronous": synchronous,
        },
    )

    try:
        import time as _time
        tick_period = 1.0 / max(tick_rate, 1)
        idle_advance_ticks = 6
        exact_tick_timeout = max(0.05, min(0.25, tick_period * 5))

        env.setup()
        if synchronous and startup_advance_ticks > 0:
            env.bridge.request_advance_ticks(startup_advance_ticks)
            env.bridge.wait_for_requested_tick()
        prompt = env.get_prompt()
        print(prompt[0].text[:200] + "...\n")

        info = env.episode_info
        # Episode horizon for the terminal survival reward (A4). May be
        # None if the sim didn't surface it; terminal_reward_for handles
        # that by returning 0.0.
        max_ticks = info.get("max_ticks")
        outpost_info = info.get("outpost", {})
        outpost_zone_id = int(outpost_info.get("zone_id", 0))
        zones_by_id = {
            int(z["zone_id"]): {"x": z["position"]["x"], "y": z["position"]["y"]}
            for z in info.get("zones", [])
        }
        # Outpost lives at its zone's center under the point-zones model;
        # fall back to the outpost.position field if zones_by_id missed it.
        if outpost_zone_id not in zones_by_id:
            outpost_pos = outpost_info.get("position", {"x": 0, "y": 0})
            zones_by_id[outpost_zone_id] = {"x": outpost_pos["x"], "y": outpost_pos["y"]}

        # Per-action durations pulled from episode_info.params. Used to
        # compute expected_completion_tick for pending blocking actions so
        # we only start polling after the action should have completed.
        # Missing keys fall back to _FALLBACK_ACTION_DURATIONS and emit a
        # one-time stderr warning so typos/renames don't silently force-
        # clear a still-running action via the past-deadline path.
        ep_params = info.get("params", {})

        def _duration(ep_key: str, fallback_key: str) -> int:
            if ep_key in ep_params:
                return int(ep_params[ep_key])
            fb = _FALLBACK_ACTION_DURATIONS[fallback_key]
            print(
                f"warn: episode_info.params missing '{ep_key}'; "
                f"falling back to {fb} ticks",
                file=sys.stderr,
            )
            return int(fb)

        ACTION_DURATIONS = {
            "gather":  _duration("gather_duration",  "gather"),
            "process": _duration("process_duration", "process"),
            "repel":   _duration("repel_duration",   "repel"),
            "build":   max(
                _duration("build_duration_field_station", "build_field_station"),
                _duration("build_duration_comm_relay",    "build_comm_relay"),
            ),
            "repair":  _duration("repair_duration",  "repair"),
        }
        if uses_corruption:
            # P4: filing a quarantine blocks for the config's file_ticks. Only
            # a corruption policy files, so every other run keeps its table.
            ACTION_DURATIONS["quarantine"] = CorruptionRules.from_config(
                _load_episode_toml(config)
            ).file_ticks

        movement_speed = float(
            ep_params.get("movement_speed", MOVE_POLL_BASE_MOVEMENT_SPEED)
            or MOVE_POLL_BASE_MOVEMENT_SPEED
        )
        move_poll_interval = move_poll_interval_for(
            ep_params.get("movement_speed")
        )
        # Idle-skip span, scaled the same way as the move poll so a compressed
        # config does not idle-advance a large fraction of an agent's trip
        # when the population briefly has no queued work.
        noop_skip_ticks = max(
            1,
            round(NOOP_SKIP_TICKS * MOVE_POLL_BASE_MOVEMENT_SPEED / movement_speed),
        )

        def move_arrival_estimate(start_pos, payload, dispatched_tick):
            """Expected completion tick for a move: straight-line distance to
            the target over movement_speed. Routes are >= straight line, so
            this is a lower bound and may poll slightly early, which the
            re-issue path handles by extending; it removes the flat-interval
            idle that sinks survival on compressed configs. Falls back to the
            poll interval when positions are unavailable."""
            return move_arrival_tick(
                start_pos,
                payload,
                dispatched_tick,
                movement_speed,
                move_poll_interval,
            )

        agent_count = env._agent_count
        # Wire heuristic-v2 lane assignment (module-level so pick_action's
        # several dispatch paths all see it). agent_count comes from the config.
        global _LANE_ASSIGNMENT_ENABLED, _AGENT_COUNT, _PRIORITY, _DRAIN_RATES
        _LANE_ASSIGNMENT_ENABLED = lane_assignment
        _AGENT_COUNT = agent_count
        # Lane drain rates come from the registration handshake
        # (EpisodeInfo.outpost.<lane>.drain_rate); the per-tick observation's
        # base_status carries only buffer / buffer_max / health / operational.
        # Validated up front so a config that omits a rate fails at startup
        # rather than mid-episode.
        _PRIORITY = priority
        if priority == "runway":
            _DRAIN_RATES = validate_drain_rates({
                lane: (outpost_info.get(lane) or {}).get("drain_rate")
                for lane in LANES
            })
            print(
                "priority=runway drain_rates="
                + json.dumps(_DRAIN_RATES, sort_keys=True)
            )
        else:
            _DRAIN_RATES = None
        step = 0
        total_reward = 0.0
        action_fh = open(action_log, "w") if action_log else None

        # Throttle support: reduce decision frequency to simulate slower agents
        if throttle_hz is not None and throttle_hz > 0:
            decision_interval = max(1, int(tick_rate / throttle_hz))
        else:
            decision_interval = None
        last_decision_tick = {}  # agent_id -> tick of last real decision

        # Latency ablation: GLOBAL K-tick rate limit. Across the whole
        # population, at most one dispatch every K ticks. Between dispatches
        # we send NOTHING (silent gap) so the sim's ActionBuffer holds
        # whatever action was last issued for each agent. Sending Noop in
        # the gap would overwrite an in-flight Gather/Move/Process and cancel
        # it -- the sim only resets ActionBuffer to Noop on action termination.
        # Boundaries: first dispatch allowed at any tick; thereafter, next
        # allowed at last_dispatch_tick + K. K=1 reproduces baseline (one
        # dispatch per tick).
        # Global K-tick latency gate (see tools/baselines/_latency_gate.py).
        # The gate owns the canonical interval_K / jitter_cv; read them via
        # gate.interval_K / gate.jitter_cv where needed.
        if action_interval_scope == "per_agent":
            gate = PerAgentLatencyGate(
                interval_K=action_interval_ticks,
                jitter_cv=action_interval_jitter_cv,
                seed=seed,
                agent_count=agent_count,
            )
        else:
            gate = LatencyGate(
                interval_K=action_interval_ticks,
                jitter_cv=action_interval_jitter_cv,
                seed=seed,
            )

        variant = {
            "priority": priority,
            "commit_window": bool(commit_window),
            "lane_assignment": bool(lane_assignment),
        }
        # Fog memory and the seeded-mistake teammate (docs/reboot/p1_design.md
        # section 5). Both are absent by default, and then every dispatch,
        # log record and result line is what it was before they existed.
        fog = None
        if fog_memory != "off":
            variant["fog_memory"] = fog_memory
            fog = FogController(
                fog_memory, agent_count, zones_by_id, outpost_zone_id,
                RouteGraph.from_episode_info(info), select_critical_lane,
                movement_speed=movement_speed,
                lane_assignment=lane_assignment,
                make_move=lambda aid, zone: MoveParams(agent_id=aid, target_zone=zone),
            )
            fog.attach(env.bridge)
        mistakes = None
        if mistake_agent is not None:
            variant["mistake_agent"] = int(mistake_agent)
            variant["mistake_rate"] = float(mistake_rate)
            turn_ticks = None
            if mistake_schedule != "turn":
                # The tick schedule's nominal ticks per decision turn of the
                # mistaken scientist: --mistake-turn-ticks, else the gate's
                # nominal slot for one scientist (K per scientist, or K times
                # the team size under the global gate), else 1.
                if mistake_turn_ticks is not None:
                    turn_ticks = float(mistake_turn_ticks)
                elif action_interval_ticks:
                    turn_ticks = float(action_interval_ticks) * (
                        1 if action_interval_scope == "per_agent" else agent_count
                    )
                else:
                    turn_ticks = 1.0
                variant["mistake_schedule"] = mistake_schedule
                variant["mistake_turn_ticks"] = turn_ticks
            mistakes = MistakeInjector(
                mistake_agent, mistake_rate, seed,
                schedule=mistake_schedule, turn_ticks=turn_ticks,
            )

        # P3 fauna policy (docs/reboot/p3_design.md section 7). Absent under
        # the default blind policy, so every other run is what it was.
        fauna = None
        if fauna_policy != "blind":
            variant["fauna_policy"] = fauna_policy
            if fauna_comms == "on":
                variant["fauna_comms"] = "on"
            if deaf_agent is not None:
                variant["deaf_agent"] = int(deaf_agent)
            if oracle_plan is not None:
                variant["oracle_plan"] = oracle_plan
            fauna = FaunaPolicy(
                fauna_policy, agent_count=agent_count, episode_info=info,
                config=config, seed=seed, comms=(fauna_comms == "on"),
                memory=(
                    "full" if fog_memory == "off"
                    else "shared" if fog_memory == "shared" else "private"
                ),
                deaf_agent=deaf_agent, base_pick=pick_action,
                oracle_plan=oracle_plan,
                make_move=lambda aid, zone: MoveParams(agent_id=aid, target_zone=zone),
            )
            fauna.attach(env.bridge)
            if fog is not None:
                fog.fauna = fauna

        # P4 corruption policy (docs/reboot/p4_design.md sections 6.1 and 8).
        # Absent under the default blind policy, so every other run is what
        # it was.
        corr_policy = None
        if uses_corruption:
            variant["corruption_policy"] = corruption_policy
            if oracle_latency is not None:
                variant["oracle_latency"] = str(oracle_latency)
            if false_accuser is not None:
                variant["false_accuser"] = int(false_accuser)
            if sender_filter != "off":
                variant["sender_filter"] = sender_filter
            corr_policy = CorruptionPolicy(
                corruption_policy, agent_count=agent_count, episode_info=info,
                config=config, seed=seed, oracle_latency=oracle_latency,
                false_accuser=false_accuser, sender_filter=sender_filter,
                make_move=lambda aid, zone: MoveParams(agent_id=aid, target_zone=zone),
            )
            corr_policy.attach(env.bridge)
            if fauna is not None and sender_filter != "off":
                fauna.sender_filter = corr_policy.distrusts

        def extra_result():
            extra = {}
            if fog is not None:
                fog.sync()
                extra["fog"] = fog.stats()
            if mistakes is not None:
                extra["mistake"] = mistakes.stats()
            if fauna is not None:
                fauna.sync()
                extra["fauna"] = fauna.stats()
            if corr_policy is not None:
                corr_policy.sync()
                extra["corruption"] = corr_policy.stats()
            return extra or None

        def base_decision(obs, aid):
            """(action_name, params) of the stock, fauna and fog policies."""
            base_pick = pick_action
            if fauna is not None:
                fauna.sync()
                base_pick = fauna.pick_action
            if fog is not None:
                name, params = fog.pick(
                    obs, aid, outpost_zone_id, zones_by_id, base_pick,
                )
                if fauna is not None:
                    name, params = fauna.filter_decision(
                        obs, aid, (name, params), outpost_zone_id, zones_by_id,
                    )
            else:
                name, params = base_pick(
                    obs, aid, outpost_zone_id, zones_by_id,
                )
            return name, params

        def decide(obs, aid):
            """(action_name, params, mistaken) for one decision turn."""
            if corr_policy is not None:
                corr_policy.sync()
                name, params = corr_policy.pick_action(
                    obs, aid, outpost_zone_id, zones_by_id,
                    lambda o: base_decision(o, aid),
                )
            else:
                name, params = base_decision(obs, aid)
            mistaken = False
            # A decision turn is one that dispatches an action; an observe
            # (params None) sends nothing.
            if mistakes is not None and (params is not None or name == "noop"):
                ss = obs.get("self_state") or {}
                cur = ss.get("current_zone")
                if cur is None:
                    pos = ss.get("position") or {"x": 0.0, "y": 0.0}
                    cur = nearest_zone_id(pos["x"], pos["y"], zones_by_id)
                name, params, mistaken = mistakes.apply(
                    aid, name, params, cur, zones_by_id,
                    lambda a, z: MoveParams(agent_id=a, target_zone=z),
                    tick=obs.get("tick", 0),
                )
            return name, params, mistaken

        def wait_for_exact_agent_tick(agent_id, target_tick, timeout_s=2.0):
            """Wait until the exact tick for one agent is available in history."""
            deadline = _time.monotonic() + timeout_s
            obs = env.bridge.get_observation_at_tick(agent_id, target_tick)
            while _time.monotonic() < deadline:
                obs = env.bridge.get_observation_at_tick(agent_id, target_tick)
                if obs is not None:
                    return obs
                if env._check_finished():
                    return obs
                _time.sleep(0.001)
            return obs

        def wait_for_all_agents_tick(min_tick, timeout_s=2.0, require_coherent=False):
            """Wait until every buffered observation reaches the requested tick.

            Synchronous: wait for every scientist's observation of the last
            tick the bridge asked for, with no short cutoff; the bridge
            raises rather than let the policy read a scientist stale."""
            if synchronous:
                env.bridge.wait_for_requested_tick()
                return env.bridge.get_all_latest()
            deadline = _time.monotonic() + timeout_s
            latest = env.bridge.get_all_latest()
            while _time.monotonic() < deadline:
                latest = env.bridge.get_all_latest()
                if len(latest) == agent_count:
                    ticks = [obs.get("tick", 0) for obs in latest.values()]
                    if min(ticks) >= min_tick and (not require_coherent or max(ticks) == min(ticks)):
                        return latest
                if env._check_finished():
                    return latest
                _time.sleep(0.001)
            return latest

        def wait_for_exact_all_agents_tick(target_tick, timeout_s=2.0):
            """Wait until every agent has the exact target tick buffered in history."""
            deadline = _time.monotonic() + timeout_s
            exact = env.bridge.get_all_at_tick(target_tick)
            while _time.monotonic() < deadline:
                exact = env.bridge.get_all_at_tick(target_tick)
                if len(exact) == agent_count:
                    return exact
                if env._check_finished():
                    return exact
                _time.sleep(0.001)
            return exact

        def build_action_payload(agent_id, action_name, params):
            if action_name == "noop":
                return "Noop"
            if action_name == "move_to":
                # MoveParams now carries a target_zone (graph-topology). The
                # sim's Action::Move still takes Position2D; resolve from
                # the run-scoped zones_by_id map.
                zpos = zones_by_id[params.target_zone]
                return {"Move": {"target": {"x": zpos["x"], "y": zpos["y"]}}}
            if action_name == "gather":
                return {"Gather": {"resource_node": params.resource_node}}
            if action_name == "process":
                # building_material has #[serde(default)] in
                # thaw-protocol/src/types.rs (defaults to false). Heuristic
                # never wants to build materials -- omit the field entirely.
                return {
                    "Process": {
                        "input_slot": params.input_slot,
                        "station": params.station,
                    }
                }
            if action_name == "deposit":
                return {"Deposit": {"target": params.target, "slot": params.slot}}
            if action_name == "repel":
                return {"Repel": {"zone": params.zone}}
            if action_name == "quarantine":
                return {"Quarantine": {"target": params.target}}
            raise ValueError(f"Unsupported normalized action: {action_name}")

        def execute_exact_action(agent_id, action_name, params, current_tick):
            if env._check_finished():
                return env._make_terminal_output()

            with env._action_lock:
                payload = build_action_payload(agent_id, action_name, params)
                env.bridge.send_action(agent_id, payload)

                if synchronous:
                    resp = env.bridge.request_advance_ticks(1)
                    if resp.get("status") != "ok":
                        raise RuntimeError(f"advance_ticks failed: {resp}")

                all_obs = wait_for_all_agents_tick(
                    current_tick + 1,
                    timeout_s=max(2.0, tick_period * 30),
                    require_coherent=synchronous,
                )
                exact_obs = wait_for_exact_all_agents_tick(
                    current_tick + 1,
                    timeout_s=exact_tick_timeout,
                )
                if len(exact_obs) == agent_count:
                    all_obs = exact_obs

                if env._check_finished():
                    return env._make_terminal_output()

                reward = _compute_step_reward_legacy(env.prev_all_obs, all_obs)
                agent_obs = all_obs.get(agent_id, {})
                env.prev_all_obs = all_obs
                env.last_command_tick = agent_obs.get("tick", env.last_command_tick)
                return SimpleNamespace(reward=reward, finished=False, metadata=None)

        def log_action(record):
            if action_fh is None:
                return
            action_fh.write(json.dumps(record) + "\n")
            action_fh.flush()

        def execute_normalized_policy():
            nonlocal step, total_reward

            while step < max_steps:
                agent_id = step % agent_count
                target_tick = normalized_start_tick + step * normalized_step_ticks
                current_all_obs = env.bridge.get_all_latest()
                current_min_tick = (
                    min(obs.get("tick", 0) for obs in current_all_obs.values())
                    if len(current_all_obs) == agent_count else 0
                )
                if current_min_tick < target_tick:
                    delta = target_tick - current_min_tick
                    if synchronous:
                        env.bridge.request_advance_ticks(delta)
                    wait_for_all_agents_tick(
                        target_tick,
                        timeout_s=max(2.0, tick_period * (delta + normalized_step_ticks + 30)),
                        require_coherent=synchronous,
                    )
                all_obs = env.bridge.get_all_latest()
                if len(all_obs) != agent_count:
                    result = env.observe(ObserveParams(agent_id=agent_id))
                    if result.finished:
                        _print_summary(config, step, result, total_reward, seed,
                                       synchronous=synchronous,
                                       action_interval_ticks=gate.interval_K, action_interval_jitter_cv=gate.jitter_cv,
                                   max_ticks=max_ticks, gate_metadata=gate.result_metadata(),
                                   variant=variant, extra=extra_result())
                        return
                    all_obs = env.bridge.get_all_latest()
                    if len(all_obs) != agent_count:
                        continue

                obs = wait_for_exact_agent_tick(
                    agent_id,
                    target_tick,
                    timeout_s=exact_tick_timeout,
                )
                if obs is None:
                    obs = all_obs.get(agent_id)
                if obs is None:
                    continue

                action_name, params = pick_action(
                    obs, agent_id, outpost_zone_id, zones_by_id,
                )

                pre_snapshot = _build_state_snapshot({agent_id: obs}, focus_agent_id=agent_id)
                if action_name == "noop":
                    result = execute_exact_action(agent_id, action_name, None, obs.get("tick", 0))
                elif params is None:
                    result = env.observe(ObserveParams(agent_id=agent_id))
                else:
                    result = execute_exact_action(agent_id, action_name, params, obs.get("tick", 0))

                reward = result.reward or 0.0
                total_reward += reward
                step += 1

                if params is None:
                    post_snapshot = pre_snapshot
                else:
                    post_obs = wait_for_exact_agent_tick(
                        agent_id,
                        obs.get("tick", 0) + 1,
                        timeout_s=exact_tick_timeout,
                    )
                    if post_obs is None:
                        post_all_obs = env.bridge.get_all_latest()
                        post_snapshot = _build_state_snapshot(post_all_obs, focus_agent_id=agent_id)
                    else:
                        post_snapshot = _build_state_snapshot({agent_id: post_obs}, focus_agent_id=agent_id)
                record = {
                    "step": step,
                    "agent_id": agent_id,
                    "tick": obs.get("tick", 0),
                    "action_name": action_name,
                    "config": config,
                    "seed": seed,
                    "synchronous": synchronous,
                    "normalized_policy": True,
                    "reward": reward,
                    "state_before": pre_snapshot,
                    "state_after": post_snapshot,
                }
                if params is not None:
                    record["params"] = params.model_dump()
                log_action(record)

                # Every dispatch is printed. The log is the only
                # human-readable record archived for scripted cells, so an
                # allow-list of action names silently loses dispatches (it
                # lost every move_to past step 5). See _episode_log.py.
                bs = obs.get("base_status", {})
                critical = select_critical_lane(bs, agent_id)
                ratio = buf_ratio(bs.get(critical, {}))
                print(
                    format_dispatch_line(
                        step=step,
                        tick=obs.get("tick", "?"),
                        agent_id=agent_id,
                        action_name=action_name,
                        obs=obs,
                        reward=reward,
                        total_reward=total_reward,
                        extra=f"crit={critical}({ratio:.0%})",
                        target=_move_target(action_name, params),
                    )
                )

                if result.finished:
                    _print_summary(config, step, result, total_reward, seed,
                                   synchronous=synchronous,
                                   action_interval_ticks=gate.interval_K, action_interval_jitter_cv=gate.jitter_cv,
                                   max_ticks=max_ticks, gate_metadata=gate.result_metadata(),
                                   variant=variant, extra=extra_result())
                    return

            print(f"\nReached max steps ({max_steps})")
            _print_summary(config, step, None, total_reward, seed,
                           synchronous=synchronous,
                           action_interval_ticks=gate.interval_K, action_interval_jitter_cv=gate.jitter_cv,
                           max_ticks=max_ticks, gate_metadata=gate.result_metadata(),
                           variant=variant, extra=extra_result())

        if normalized_policy:
            # The normalized-policy code path predates the K-gate and does
            # not honor it. Refuse the combination outright rather than
            # silently ignoring the latency settings.
            if gate.is_active() or gate.jitter_cv > 0:
                raise ValueError(
                    "--normalized-policy is not compatible with "
                    "--action-interval-ticks / --action-interval-jitter-cv "
                    "(the normalized-policy code path does not consult the "
                    "K-gate). Drop one of the flags."
                )
            execute_normalized_policy()
            return

        # --- 1-action-per-tick round-robin main loop ---
        #
        # Real sim clients send exactly one ZMQ action per tick, and agents
        # all share a single tick clock. The loop emulates that:
        #   * `idle_agents` -- round-robin queue of agents ready for a new action
        #   * `pending`     -- agents whose blocking action is still in flight
        # Each iteration: pick at most one idle agent, compute & dispatch their
        # action (via send_action, no tick advance), then advance exactly one
        # tick. Agents whose action resolved rejoin idle_agents in FIFO order.
        from collections import deque

        idle_agents = deque(range(agent_count))
        # pending[aid] = {
        #     "requested": normalized_action_type_name,
        #     "dispatched_tick": int, "expected_tick": int,
        #     "payload": original wire payload (for move re-issue),
        #     "start_pos": {"x","y"} at dispatch time,
        # }
        pending = {}
        final_result_obj = None
        last_obs_snapshot_bucket = -1

        while step < max_steps:
            if env._check_finished():
                final_result_obj = env._make_terminal_output()
                break

            all_obs = env.bridge.get_all_latest()
            if not all_obs or len(all_obs) < agent_count:
                # Get any missing observations; retry this iter
                for aid in range(agent_count):
                    if aid not in all_obs:
                        env.observe(ObserveParams(agent_id=aid))
                        if env._check_finished():
                            final_result_obj = env._make_terminal_output()
                            break
                if env._check_finished():
                    continue
                all_obs = env.bridge.get_all_latest()
                if len(all_obs) < agent_count:
                    # Still not ready; advance a tick and retry
                    if synchronous:
                        env.bridge.request_advance_ticks(1)
                        env.bridge.wait_for_requested_tick()
                    continue

            cur_tick = max((obs.get("tick", 0) for obs in all_obs.values()), default=0)
            if fog is not None:
                # Memory is fed by every observation, every tick.
                fog.sync()
            if fauna is not None:
                fauna.sync()
            if corr_policy is not None:
                corr_policy.sync()

            # --- Try to dispatch at most one action from the idle queue ---
            dispatched_aid = None
            dispatched_action_name = None
            dispatched_params = None
            dispatched_obs = None
            dispatched_payload = None
            dispatched_mistaken = False
            dispatched_messages = []

            # Global latency K-gate: across the whole population, at most one
            # dispatch every K ticks. If we're inside the silent-gap window,
            # don't even enter the candidate loop -- just advance to the next
            # dispatch boundary.
            if action_interval_scope == "global" and gate.is_gated(cur_tick):
                gated_globally = True
                gate.note_skip()
            elif (
                action_interval_scope == "per_agent"
                and gate.all_gated(cur_tick, idle_agents)
            ):
                gated_globally = True
            else:
                gated_globally = False

            tried_aids = 0
            queue_size = len(idle_agents) if not gated_globally else 0
            while tried_aids < queue_size and dispatched_aid is None:
                next_aid = idle_agents.popleft()
                tried_aids += 1

                if (
                    action_interval_scope == "per_agent"
                    and gate.is_gated(cur_tick, next_aid)
                ):
                    gate.note_skip(next_aid)
                    idle_agents.append(next_aid)
                    continue

                obs = all_obs.get(next_aid)
                if obs is None:
                    env.observe(ObserveParams(agent_id=next_aid))
                    obs = env.bridge.get_latest_observation(next_aid)
                if obs is None:
                    # Can't decide without an obs; re-enqueue and try next
                    idle_agents.append(next_aid)
                    continue

                # Throttle: only make a "real" decision every `decision_interval`
                # ticks. Outside that window, just noop (keeps throughput bounded).
                if decision_interval is not None:
                    last_tick = last_decision_tick.get(next_aid, -decision_interval)
                    if obs.get("tick", 0) - last_tick < decision_interval:
                        action_name, params, mistaken = "noop", None, False
                    else:
                        action_name, params, mistaken = decide(obs, next_aid)
                        last_decision_tick[next_aid] = obs.get("tick", 0)
                else:
                    action_name, params, mistaken = decide(obs, next_aid)

                # Agent wants to wait (regen at outpost). Don't dispatch, but
                # re-enqueue so we retry on a future tick after energy has
                # regenerated. Skip to next idle candidate.
                if params is None and action_name != "noop":
                    idle_agents.append(next_aid)
                    continue

                # Build payload + dispatch
                payload = build_action_payload(next_aid, action_name, params)
                if payload is None:
                    idle_agents.append(next_aid)
                    continue
                env.bridge.send_action(next_aid, payload)
                # heuristic_comms: messages ride the decision turn, after its
                # action. They go to the sender's outbox, not its action slot.
                # A fauna policy's alerts and rallies go first, and the fog
                # controller plans within the bandwidth they leave.
                if fog is not None:
                    fauna_messages = (
                        fauna.outgoing(next_aid, obs) if fauna is not None else []
                    )
                    fog_obs = obs
                    if fauna_messages:
                        fog_obs = _with_bandwidth_spent(
                            obs, FaunaPolicy.messages_cost(fauna_messages)
                        )
                    dispatched_messages = fauna_messages + fog.outgoing(
                        next_aid, fog_obs, action_name, params, mistaken=mistaken,
                    )
                    for message in dispatched_messages:
                        env.bridge.send_action(next_aid, message)
                if action_interval_scope == "per_agent":
                    gate.on_dispatch(cur_tick, next_aid)
                else:
                    gate.on_dispatch(cur_tick)

                req_name = _action_request_name(payload)
                if req_name in _BLOCKING_ACTION_TYPES:
                    start_pos = (obs.get("self_state") or {}).get("position")
                    if req_name == "move":
                        expected = move_arrival_estimate(
                            start_pos, payload, cur_tick
                        )
                    else:
                        dur = require_registered_duration(req_name, ACTION_DURATIONS)
                        expected = cur_tick + dur
                    pending[next_aid] = {
                        "requested": req_name,
                        "dispatched_tick": cur_tick,
                        "expected_tick": expected,
                        "payload": payload,
                        "start_pos": start_pos,
                    }
                    # Agent is now in-flight; don't re-enqueue.
                else:
                    # Non-blocking (Noop, Deposit, SendMessage): resolves this
                    # tick. Re-enqueue for a new action next iter.
                    idle_agents.append(next_aid)

                dispatched_aid = next_aid
                dispatched_action_name = action_name
                dispatched_params = params
                dispatched_obs = obs
                dispatched_payload = payload
                dispatched_mistaken = mistaken

            # If the K-boundary passed without a dispatch (no idle agent
            # could act this slot), draw the next gap so we don't spin on
            # the same boundary forever.
            if dispatched_aid is None:
                if action_interval_scope == "per_agent":
                    gate.on_missed_boundaries(cur_tick, idle_agents)
                else:
                    gate.on_missed_boundary(cur_tick)

            # --- Advance ticks ---
            # Default: 1 tick per iteration, faithful to the wire protocol.
            # Optimization: when the whole population is effectively idle --
            # either the dispatched action was Noop, or nothing was dispatched
            # because every candidate re-enqueued with params=None (regen at
            # outpost) -- and no blocking action is in flight, we'd otherwise
            # waste thousands of polling iterations. Skip NOOP_SKIP_TICKS ticks
            # before re-polling.
            population_idle = (
                dispatched_action_name == "noop" or dispatched_aid is None
            )
            if gated_globally:
                # Skip straight to the next K-boundary; no point polling on
                # intermediate ticks since the global gate blocks everything.
                advance_n = max(1, min(
                    (
                        gate.advance_n_for_skip(cur_tick, idle_agents)
                        if action_interval_scope == "per_agent"
                        else gate.advance_n_for_skip(cur_tick)
                    ),
                    max_steps - step,
                ))
            elif population_idle and not pending:
                # Idle skip. When a finite K-gate is active, never advance
                # past the gate's requested gap: on_missed_boundary above
                # just redrew next_dispatch_tick, so advance_n_for_skip is
                # the fresh gap (== K at cv=0). Capping here keeps the
                # realized inter-dispatch cadence at K for small K instead
                # of flooring it at NOOP_SKIP_TICKS (A2, issue #184).
                skip = noop_skip_ticks
                if gate.is_active():
                    skip = min(
                        skip,
                        gate.advance_n_for_skip(cur_tick, idle_agents)
                        if action_interval_scope == "per_agent"
                        else gate.advance_n_for_skip(cur_tick),
                    )
                advance_n = max(1, min(skip, max_steps - step))
            else:
                advance_n = 1

            if synchronous:
                resp = env.bridge.request_advance_ticks(advance_n)
                if resp.get("status") != "ok":
                    raise RuntimeError(f"advance_ticks failed: {resp}")

            target_tick = cur_tick + advance_n
            all_obs = wait_for_all_agents_tick(
                target_tick,
                timeout_s=max(2.0, tick_period * (advance_n + 30)),
            )

            # Dispatch-time reward emission. See
            # tools/baselines/_dispatch_reward.py for the rationale for
            # using dispatched_obs as the "prev" reference rather than a
            # post-advance per-agent tracker (multi-tick action mid-state).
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

            # Periodic per-agent obs snapshot -- once per OBS_SNAPSHOT_TICK_BUCKET
            # ticks, dump subsystem buffers + position + corruption for each agent.
            # Uses the FRESH all_obs we just polled. Gives visibility into long
            # pending-stretches where no action is being dispatched.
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
                        f"corrupt={ss.get('corruption_phase','?')} "
                        f"T={bs.get('thermal',{}).get('buffer',0):.0f} "
                        f"P={bs.get('power',{}).get('buffer',0):.0f} "
                        f"B={bs.get('biofilter',{}).get('buffer',0):.0f}",
                        flush=True,
                    )

            # --- Log the dispatched action (if any) ---
            if dispatched_aid is not None:
                step += 1
                env.last_command_tick = cur_tick

                # Every dispatch is printed; see the synchronous path above
                # and _episode_log.py for why there is no allow-list here.
                # --log-all-steps is retained as an accepted no-op.
                bs = dispatched_obs.get("base_status", {})
                critical = most_critical(bs)
                ratio = buf_ratio(bs.get(critical, {}))
                print(
                    format_dispatch_line(
                        step=step,
                        tick=dispatched_obs.get("tick", "?"),
                        agent_id=dispatched_aid,
                        action_name=dispatched_action_name,
                        obs=dispatched_obs,
                        reward=reward_this_tick,
                        total_reward=total_reward,
                        extra=f"crit={critical}({ratio:.0%})",
                        target=_move_target(
                            dispatched_action_name, dispatched_params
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
                    "throttle_hz": throttle_hz,
                    "action_interval_ticks": gate.interval_K,
                    "action_interval_jitter_cv": gate.jitter_cv,
                    "reward": reward_this_tick,
                    "corruption_phase": (dispatched_obs.get("self_state") or {}).get("corruption_phase", "clean"),
                }
                if dispatched_aid in pending:
                    record["expected_completion_tick"] = pending[dispatched_aid].get("expected_tick")
                if dispatched_params is not None:
                    record["params"] = dispatched_params.model_dump()
                if fog is not None:
                    decision = fog.decisions.get(dispatched_aid)
                    record["fog"] = {
                        "explore": bool(decision and decision.explore),
                        "target_zone": decision.target_zone if decision else None,
                        "target_type": decision.target_type if decision else None,
                        "messages": [
                            m["SendMessage"]["message"]["payload"]
                            for m in dispatched_messages
                        ],
                    }
                    # Fields the fog readouts read (fog_readouts.py): the
                    # raw type a move is for, and what a gather takes.
                    if dispatched_action_name == "move_to":
                        record["gather_type"] = (
                            None if dispatched_mistaken or decision is None
                            else decision.target_type
                        )
                    elif dispatched_action_name == "gather":
                        record.update(fog.gather_fields(
                            dispatched_obs, dispatched_params.resource_node,
                        ))
                if mistakes is not None:
                    record["mistake"] = bool(dispatched_mistaken)
                log_action(record)
            if fog is not None:
                for event in fog.drain_log_events():
                    log_action(event)

            if finished:
                _print_summary(config, step, final_result_obj, total_reward, seed,
                               synchronous=synchronous,
                               action_interval_ticks=gate.interval_K, action_interval_jitter_cv=gate.jitter_cv,
                               max_ticks=max_ticks, gate_metadata=gate.result_metadata(),
                               variant=variant, extra=extra_result())
                return

            # --- Scan pending for resolutions + corruption + deadlines ---
            #
            # Resolution is determined by one of three signals, in order:
            #   1. agent is assimilated (corruption terminal) -> drop from pool
            #   2. before expected_tick -> leave alone (don't waste obs)
            #   3. past expected_tick -> check last_action_outcome. If not
            #      resolved: for move, re-issue if making progress; otherwise
            #      force-clear and re-enqueue (covers the stale-outcome bug
            #      caused by biosphere-substitution of Move with Noop).
            new_tick = cur_tick + advance_n
            for aid in list(pending):
                entry = pending[aid]
                obs = all_obs.get(aid) if all_obs else None
                if obs is None:
                    continue

                ss = obs.get("self_state") or {}
                corruption = ss.get("corruption_phase", "clean")

                # Corruption short-circuit: biosphere overrides our commands
                # for assimilated agents; whatever we dispatch is useless.
                # Drop them and do NOT re-enqueue (permanent removal).
                if corruption == "assimilated":
                    del pending[aid]
                    continue

                # A fauna policy may take back a scientist whose move a rally
                # or a block overrides, or whose gather a stalker hunts. It
                # is asked again at its next command slot.
                if fauna is not None and fauna.wants_interrupt(
                    aid, obs, entry["requested"], entry.get("payload"),
                ):
                    del pending[aid]
                    idle_agents.append(aid)
                    continue
                # A corruption policy may take back a filer on a trip away
                # from the station once it should leave for it.
                if corr_policy is not None and corr_policy.wants_interrupt(
                    aid, obs, entry["requested"], entry.get("payload"),
                ):
                    del pending[aid]
                    idle_agents.append(aid)
                    continue

                # Not yet past the expected completion tick -- keep waiting
                # without wasting a poll.
                if new_tick < entry["expected_tick"]:
                    continue

                last = obs.get("last_action_outcome") or {}
                executed = (last.get("action_executed") or {}).get("action_type")
                executed_norm = executed.lower() if isinstance(executed, str) else None
                result_state = last.get("result")
                requested = entry["requested"]

                if executed_norm == requested and result_state != "pending":
                    # Legitimate resolution
                    del pending[aid]
                    idle_agents.append(aid)
                    continue

                # Past deadline but action still shows pending. For move,
                # re-issue if we're still making progress; otherwise give up
                # and let pick_action re-plan.
                if requested == "move":
                    cur_pos = ss.get("position")
                    start_pos = entry.get("start_pos")
                    moved = (
                        cur_pos is not None
                        and start_pos is not None
                        and (cur_pos.get("x") != start_pos.get("x")
                             or cur_pos.get("y") != start_pos.get("y"))
                    )
                    if moved:
                        # Still progressing. The action buffer keeps the move
                        # active, so do not redispatch it and do not hide its
                        # completion behind another full polling interval.
                        entry["start_pos"] = cur_pos
                        entry["expected_tick"] = new_tick + 1
                    else:
                        del pending[aid]
                        idle_agents.append(aid)
                elif commit_window and result_state == "pending" and (
                    new_tick - entry["dispatched_tick"]
                    < COMMIT_WINDOW_MAX_TICKS
                ):
                    # Commit-window variant (B2 / reviewer test of the K=0
                    # mechanism): the sim still reports this productive action
                    # in flight, so re-dispatching would interrupt the
                    # gather/process chain before it completes -- exactly the
                    # "switching focus" behaviour hypothesised to cause the K=0
                    # collapse. Hold the commitment: extend the deadline and keep
                    # waiting for the sim to resolve the action, up to a safety
                    # cap of COMMIT_WINDOW_MAX_TICKS from dispatch.
                    entry["expected_tick"] = new_tick + COMMIT_WINDOW_POLL_TICKS
                else:
                    # Fixed-duration action ran past its deadline and still
                    # reports pending -- almost certainly a stale outcome.
                    # Force-clear; pick_action gets another shot.
                    del pending[aid]
                    idle_agents.append(aid)

        print(f"\nReached max steps ({max_steps})")
        _print_summary(config, step, final_result_obj, total_reward, seed,
                       synchronous=synchronous,
                       action_interval_ticks=gate.interval_K, action_interval_jitter_cv=gate.jitter_cv,
                       max_ticks=max_ticks, gate_metadata=gate.result_metadata(),
                       variant=variant, extra=extra_result())

    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        if 'action_fh' in locals() and action_fh is not None:
            action_fh.close()
        env.teardown()


def _print_summary(config, steps, final_result, total_reward, seed=None,
                    synchronous=False, action_interval_ticks=None,
                    action_interval_jitter_cv=0.0, max_ticks=None,
                    gate_metadata=None, variant=None, extra=None):
    # `total_reward` is the raw dispatch-time SHAPING sum accumulated by the
    # main loop. The terminal survival reward is added here (A4) so scripted
    # total_reward is commensurable with the LLM/RL reward, while the raw
    # shaping sum is preserved separately as `shaping_reward`.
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

    # Machine-parseable result line
    result_obj = {
        "agent": "heuristic",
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
        "action_interval_ticks": action_interval_ticks,
        "action_interval_jitter_cv": action_interval_jitter_cv,
        # Schema hint: which reward attribution path produced total_reward.
        # "dispatch_time_v1+terminal" = per-dispatch shaping (mirrors
        # openreward.server.step post-PR-174: emit_dispatch_reward /
        # emit_deposit_reward / emit_interrupt_penalty) PLUS the canonical
        # terminal survival reward (openreward.reward.compute_terminal_reward).
        # Pre-migration runs tagged plain "dispatch_time_v1" omitted the
        # terminal term and are biased low.
        "reward_attribution": "dispatch_time_v1+terminal",
    }
    if gate_metadata:
        result_obj["gate"] = gate_metadata
    if variant:
        # Controller-variant provenance: which lane-ranking rule, and whether
        # the commit-window and lane-assignment toggles were on.
        result_obj["variant"] = dict(variant)
    if extra:
        # Fog-memory and mistake counters; absent unless those are enabled.
        result_obj.update(extra)
    if terminal_data:
        for k, v in terminal_data.items():
            if k not in result_obj:
                result_obj[k] = v
    print(f"RESULT_JSON: {json.dumps(result_obj)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Heuristic baseline agent for Thaw")
    parser.add_argument("--config", default="baseline", help="Episode config name")
    parser.add_argument("--tick-rate", type=int, default=60, help="Sim tick rate")
    parser.add_argument("--max-steps", type=int, default=40000, help="Max action steps")
    parser.add_argument("--no-realtime", action="store_true", help="Run sim in fast-forward mode")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for deterministic episodes")
    parser.add_argument("--lane-assignment", action="store_true",
                        help="heuristic-v2 (#219): each scientist services its "
                             "own assigned lane subset (division of labor) "
                             "instead of all chasing the single global critical "
                             "lane. v1 (default) leaves it off.")
    parser.add_argument("--throttle-hz", type=float, default=None,
                        help="Limit decision frequency (Hz). None = full speed.")
    parser.add_argument("--synchronous", action="store_true",
                        help="Run through the manual-step synchronous bridge mode")
    parser.add_argument("--action-log", default=None,
                        help="Optional JSONL path for per-step action records")
    parser.add_argument("--startup-advance-ticks", type=int, default=0,
                        help="Extra ticks to advance before the first decision in synchronous mode")
    parser.add_argument("--normalized-policy", action="store_true",
                        help="Use the deterministic tick-indexed reference policy loop")
    parser.add_argument("--normalized-start-tick", type=int, default=60,
                        help="First decision tick for the normalized reference policy")
    parser.add_argument("--normalized-step-ticks", type=int, default=6,
                        help="Tick spacing between successive normalized policy decisions")
    parser.add_argument("--log-all-steps", action="store_true",
                        help="Print every dispatched step to stdout, including movements. "
                             "Default only prints productive actions + first 5 + every 500th.")
    parser.add_argument("--action-interval-ticks", type=int, default=None,
                        help="Latency ablation: agent may emit a real action only "
                             "once every K ticks (global rate limit). Between "
                             "dispatches the agent stays silent (sim auto-noops "
                             "via ActionBuffer). Default: no rate limiting (act "
                             "every tick). Distinct from --throttle-hz, which "
                             "sends explicit Noop fillers and would cancel any "
                             "in-flight gather/move/process.")
    parser.add_argument("--action-interval-jitter-cv", type=float, default=0.0,
                        help="Coefficient of variation (std/K) for per-slot "
                             "Gaussian jitter on the K gap. 0 = deterministic. "
                             "0.1 = tight LLM. 0.25 = typical. 0.5 = noisy. "
                             "Each slot draws gap ~ N(K, (cv*K)^2), clamped "
                             ">= 1. Both faster and slower draws are sampled. "
                             "Jitter RNG is seeded from --seed (default 0 if "
                             "--seed is unset), so reruns are reproducible.")
    parser.add_argument(
        "--action-interval-scope",
        choices=("global", "per_agent"),
        default="global",
        help="Apply K across the team or independently to each scientist.",
    )
    parser.add_argument("--priority", choices=PRIORITY_RULES, default="ratio",
                        help="Lane-ranking rule. ratio (default, v1): serve "
                             "the lane with the lowest buffer / buffer_max. "
                             "runway: serve the lane with the shortest "
                             "buffer / drain_rate, the rule the rulebook and "
                             "the LLM prompt state. Composes with "
                             "--lane-assignment (ranks within the assigned "
                             "subset) and --commit-window.")
    parser.add_argument("--commit-window", action="store_true",
                        help="Commit-window heuristic variant (B2): do not "
                             "re-dispatch a scientist whose gather/process the "
                             "sim still reports in-flight, even past the "
                             "estimated completion tick. Tests whether the K=0 "
                             "loss is caused by the reactive tree switching "
                             "focus before a chain completes.")
    parser.add_argument("--fog-memory", choices=FOG_MODES, default="off",
                        help="Memory and messaging under fog (P1 spec section "
                             "5). off (default): the stock policy. private: "
                             "heuristic_mem, each scientist remembers what it "
                             "saw and explores unseen zones. channel: "
                             "heuristic_comms, private plus sightings and "
                             "claims over the message channel (needs a sim "
                             "with the message side channel). shared: "
                             "heuristic_shared, one free team memory, a "
                             "diagnostic ceiling.")
    parser.add_argument("--mistake-agent", type=int, default=None,
                        help="Seeded-mistake teammate: this scientist replaces "
                             "its action, with probability --mistake-rate per "
                             "decision turn, by a move to a random other zone.")
    parser.add_argument("--mistake-rate", type=float, default=0.0,
                        help="Per-decision-turn mistake probability for "
                             "--mistake-agent (default 0).")
    parser.add_argument("--mistake-schedule", choices=MISTAKE_SCHEDULES,
                        default="turn",
                        help="turn (default): one draw per decision turn, so "
                             "diverging trajectories draw different mistakes. "
                             "tick: mistake times drawn per tick from the seed "
                             "(hazard --mistake-rate / --mistake-turn-ticks), "
                             "each taken at the scientist's next decision turn, "
                             "so diverging trajectories face the same mistake "
                             "times.")
    parser.add_argument("--mistake-turn-ticks", type=float, default=None,
                        help="Tick schedule only: nominal ticks per decision "
                             "turn of the mistaken scientist, which turns the "
                             "per-turn rate into a per-tick hazard. Default: "
                             "the gate's K per scientist (K times the team "
                             "size under the global gate).")
    parser.add_argument("--fauna-policy", choices=FAUNA_MODES, default="blind",
                        help="P3 fauna policy (docs/reboot/p3_design.md "
                             "section 7, tools/baselines/fauna_policy.py). "
                             "blind (default) is today's heuristic, which "
                             "repels whenever it stands in a leviathan zone.")
    parser.add_argument("--fauna-comms", choices=("on", "off"), default="off",
                        help="With --fog-memory channel and a rally policy: "
                             "send FaunaAlert and Rally on a sighting, relay "
                             "once and answer with an Intent (section 6.3).")
    parser.add_argument("--deaf-agent", type=int, default=None,
                        help="This scientist ignores rallies and alerts and "
                             "plays the base heuristic (it still repels when "
                             "it stands in a leviathan zone).")
    parser.add_argument("--oracle-plan", default=None,
                        help="rally-oracle only: R (rally) or W (wait it out) "
                             "for each scheduled leviathan in spawn order, "
                             "for example RW. Default: rally on every one.")
    parser.add_argument("--corruption-policy", choices=CORRUPTION_MODES,
                        default="blind",
                        help="P4 corruption policy (docs/reboot/p4_design.md "
                             "sections 6.1 and 8, "
                             "tools/baselines/corruption_policy.py). blind "
                             "(default) is today's heuristic.")
    parser.add_argument("--oracle-latency", default=None,
                        help="oracle only: file this many ticks after onset "
                             "(O-late): an integer or a sum with mimic "
                             "(mimic_ticks) and assim (mimic_ticks + "
                             "sabotage_ticks), for example mimic+600.")
    parser.add_argument("--false-accuser", type=int, default=None,
                        help="This scientist files one quarantine on a "
                             "teammate other than the victim, at a tick in "
                             "the onset window, both drawn from --seed.")
    parser.add_argument("--sender-filter", choices=SENDER_FILTERS, default="off",
                        help="With a fauna policy (A3b): ignore rallies and "
                             "alerts from a quarantined or suspected sender "
                             "(evidence) or from the victim after onset "
                             "(oracle).")
    args = parser.parse_args()
    run(args.config, args.tick_rate, args.max_steps, realtime=not args.no_realtime,
        seed=args.seed, throttle_hz=args.throttle_hz,
        synchronous=args.synchronous, action_log=args.action_log,
        startup_advance_ticks=args.startup_advance_ticks,
        normalized_policy=args.normalized_policy,
        normalized_start_tick=args.normalized_start_tick,
        normalized_step_ticks=args.normalized_step_ticks,
        log_all_steps=args.log_all_steps,
        action_interval_ticks=args.action_interval_ticks,
        action_interval_jitter_cv=args.action_interval_jitter_cv,
        action_interval_scope=args.action_interval_scope,
        commit_window=args.commit_window,
        lane_assignment=args.lane_assignment,
        priority=args.priority,
        fog_memory=args.fog_memory,
        mistake_agent=args.mistake_agent,
        mistake_rate=args.mistake_rate,
        mistake_schedule=args.mistake_schedule,
        mistake_turn_ticks=args.mistake_turn_ticks,
        fauna_policy=args.fauna_policy,
        fauna_comms=args.fauna_comms,
        deaf_agent=args.deaf_agent,
        oracle_plan=args.oracle_plan,
        corruption_policy=args.corruption_policy,
        oracle_latency=args.oracle_latency,
        false_accuser=args.false_accuser,
        sender_filter=args.sender_filter)
