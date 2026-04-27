#!/usr/bin/env python3
"""Heuristic baseline agent for Thaw. Scripted policy, no LLM.

Zero-latency, competent-but-not-clever reference point. Implements a
simple priority-based decision tree that handles the full
gather-process-deposit pipeline with energy management.
"""

import argparse
import json
from pathlib import Path
import sys
import os
from types import SimpleNamespace

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, _PROJECT_ROOT)

from openreward.server import (
    ThawEnvironment,
    ObserveParams,
    MoveParams,
    GatherParams,
    ProcessParams,
    DepositParams,
    RepelParams,
    _build_message_action,
)
from openreward.reward import compute_step_reward

from heuristic_common import (
    SUBSYSTEM_TO_RAW, RAW_TYPES, GOOD_TYPES, THREAT_AVOIDANCE_RADIUS,
    dist, buf_ratio, most_critical, inv_items, has_empty_slot,
    maybe_send_message, planned_message, process_messages,
)

# Sim-side action types that take more than one tick to complete. Mirrors
# openreward.server._SYNC_BLOCKING_ACTION_TYPES; duplicated locally so the
# heuristic doesn't depend on a private server constant.
_BLOCKING_ACTION_TYPES = frozenset({"move", "gather", "process", "build", "repair", "repel"})

# When every agent reports "nothing to do" and nothing is in flight, advance
# this many ticks before re-polling (~0.2 s at 60 Hz). Collapses post-cascade
# noop loops without changing outcomes.
NOOP_SKIP_TICKS = 12
# Move duration is dynamic, so we poll and re-issue every ~1 s at 60 Hz.
# Re-issue is idempotent per simulation.rs.
MOVE_POLL_INTERVAL = 60
# Periodic OBS snapshot cadence during long pending stretches.
OBS_SNAPSHOT_TICK_BUCKET = 500
# Watchdog fallback for unknown / fallback-duration action types: poll for
# resolution after this many ticks even if the sim never reports completion.
DEFAULT_ACTION_DURATION_TICKS = 2000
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


def pick_action(obs, agent_id, outpost_pos, zone_positions, msg_signals=None):
    """Priority-based decision tree.

    Priority order:
    0. If exhausted or low energy -> return to outpost
    1. Repel leviathan (always)
    2. Deposit processed goods (if near outpost and have goods)
    3. Process raw resources (if near station and have raws)
    4. If inventory has processed goods -> move to outpost to deposit
    5. Gather resources (if nearby)
    6. Move toward visible resources (avoid threat areas from messages)
    6b. Move toward resource tips from teammate messages
    7. Move toward a resource zone (avoid threat areas from messages)
    """
    if msg_signals is None:
        msg_signals = {"threat_positions": [], "resource_tips": []}
    threat_positions = msg_signals["threat_positions"]

    aa = obs.get("available_actions", {})
    bs = obs.get("base_status", {})
    ss = obs.get("self_state") or {}
    pos = ss.get("position", {"x": 0, "y": 0})
    ax, ay = pos["x"], pos["y"]
    critical = most_critical(bs)
    critical_raw = SUBSYSTEM_TO_RAW[critical]

    inv = inv_items(obs)
    inv_types = {it for _, it, _ in inv}
    has_raws = bool(inv_types & RAW_TYPES)
    has_goods = bool(inv_types & GOOD_TYPES)

    # 0. Energy management -- checked BEFORE the pending-action gate.
    # This lets the agent interrupt an outbound move to return for regen.
    energy = ss.get("energy", 100)
    max_energy = ss.get("max_energy", 100)
    is_exhausted = ss.get("is_exhausted", False)
    energy_frac = energy / max_energy if max_energy > 0 else 0
    dist_to_outpost = dist(ax, ay, outpost_pos[0], outpost_pos[1])

    # Energy regen is per-second (regen_rate * dt), not per-tick.
    # At 60Hz: 0.5 * (1/60) = 0.0083/tick. Move cost: ~0.033/tick.
    # Agents drain while moving, even in zone 0. They must IDLE to regen.
    # With 300 max energy, one round trip to zone 1 (~80 units) costs ~80 energy.
    if is_exhausted or energy_frac < LOW_ENERGY_FRACTION:
        if dist_to_outpost > 10:
            return "move_to", MoveParams(
                agent_id=agent_id, target_x=outpost_pos[0], target_y=outpost_pos[1],
            )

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

    # Grace period after a move or process completes: the sim updates
    # available_actions based on position at the START of the tick. After a
    # move completes, the next observation may not yet have gather targets.
    # Send a Noop (consumes one tick) to let the sim refresh available_actions.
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
        # Prefer critical raw
        for slot_idx in proc_slots:
            for si, it, _ in inv:
                if si == slot_idx and it == critical_raw:
                    return "process", ProcessParams(
                        agent_id=agent_id, input_slot=slot_idx,
                        station=pt["station_id"],
                    )
        # Any raw
        if proc_slots:
            return "process", ProcessParams(
                agent_id=agent_id, input_slot=proc_slots[0],
                station=pt["station_id"],
            )

    # 4. If carrying processed goods, keep returning until deposit is actually available.
    if has_goods and aa.get("can_move"):
        ox, oy = outpost_pos
        if not aa.get("can_deposit") and dist(ax, ay, ox, oy) > 2:
            return "move_to", MoveParams(agent_id=agent_id, target_x=ox, target_y=oy)

    # 4b. Batched return: only head home when inventory is full OR the
    # local node has nothing left to gather. Otherwise stay at the node
    # and let step 5 grab another gather. This matches the DP's trip
    # model (travel out, gather N times, travel back, process N, deposit
    # N) and amortizes movement energy across N gathers.
    if has_raws and aa.get("can_move"):
        inventory_full = not has_empty_slot(obs)
        can_gather_here = bool(aa.get("can_gather", []))
        should_return = inventory_full or not can_gather_here
        if should_return:
            ox, oy = outpost_pos
            if not aa.get("can_process") and dist(ax, ay, ox, oy) > 2:
                return "move_to", MoveParams(agent_id=agent_id, target_x=ox, target_y=oy)

    # 5. Gather if possible
    can_gather = aa.get("can_gather", [])
    if can_gather and has_empty_slot(obs):
        # Prefer critical raw
        preferred = [g for g in can_gather if g["resource_type"] == critical_raw]
        if preferred:
            preferred.sort(key=lambda g: dist(ax, ay, g["position"]["x"], g["position"]["y"]))
            t = preferred[0]
        else:
            can_gather.sort(key=lambda g: dist(ax, ay, g["position"]["x"], g["position"]["y"]))
            t = can_gather[0]
        return "gather", GatherParams(agent_id=agent_id, resource_node=t["node_id"])

    # 6. Move toward visible accessible resources (avoid threat areas).
    # `accessible` in the sim tracks thaw-gating only, not depletion, so we
    # additionally require positive estimated_quantity and a non-zero distance
    # to avoid locking on empty nodes at the agent's own position.
    if aa.get("can_move") and has_empty_slot(obs):
        visible = obs.get("visible_resources", [])
        accessible = [
            r for r in visible
            if r.get("accessible", False)
            and r.get("estimated_quantity", 0.0) > 0.0
            and dist(ax, ay, r["position"]["x"], r["position"]["y"]) > 1.0
        ]
        # Filter out resources near reported threats
        if threat_positions:
            safe = [r for r in accessible
                    if not any(dist(r["position"]["x"], r["position"]["y"], tx, ty)
                               < THREAT_AVOIDANCE_RADIUS for tx, ty in threat_positions)]
            accessible = safe if safe else accessible
        if accessible:
            # Prefer critical raw type
            preferred = [r for r in accessible if r.get("resource_type") == critical_raw]
            targets = preferred if preferred else accessible
            targets.sort(key=lambda r: dist(ax, ay, r["position"]["x"], r["position"]["y"]))
            rp = targets[0]["position"]
            return "move_to", MoveParams(agent_id=agent_id, target_x=rp["x"], target_y=rp["y"])

    # 6b. Check resource tips from teammates (prefer critical raw, sort by distance)
    if aa.get("can_move") and has_empty_slot(obs) and msg_signals.get("resource_tips"):
        tips = msg_signals["resource_tips"]
        # Filter out tips near threats
        if threat_positions:
            tips = [(tx, ty, rt) for tx, ty, rt in tips
                    if not any(dist(tx, ty, thx, thy) < THREAT_AVOIDANCE_RADIUS
                               for thx, thy in threat_positions)]
        if tips:
            # Prefer critical raw type, then sort by distance
            preferred = [(tx, ty, rt) for tx, ty, rt in tips if rt == critical_raw]
            candidates = preferred if preferred else tips
            candidates.sort(key=lambda t: dist(ax, ay, t[0], t[1]))
            tip_x, tip_y, _ = candidates[0]
            if dist(ax, ay, tip_x, tip_y) > 20:
                return "move_to", MoveParams(
                    agent_id=agent_id, target_x=tip_x, target_y=tip_y,
                )

    # 7. Move toward a resource zone
    # Assign each agent to a different zone, sorted by distance from outpost
    if aa.get("can_move") and zone_positions:
        ox, oy = outpost_pos
        non_outpost = [(i, z) for i, z in enumerate(zone_positions)
                       if dist(z["x"], z["y"], ox, oy) > 50]
        # Filter out zones near reported threats
        if threat_positions:
            safe = [(i, z) for i, z in non_outpost
                    if not any(dist(z["x"], z["y"], tx, ty) < THREAT_AVOIDANCE_RADIUS
                               for tx, ty in threat_positions)]
            non_outpost = safe if safe else non_outpost
        non_outpost.sort(key=lambda iz: dist(iz[1]["x"], iz[1]["y"], ox, oy))
        if non_outpost:
            idx = agent_id % len(non_outpost)
            _, target_zone = non_outpost[idx]
            if dist(ax, ay, target_zone["x"], target_zone["y"]) > 20:
                return "move_to", MoveParams(
                    agent_id=agent_id, target_x=target_zone["x"], target_y=target_zone["y"],
                )

    return "observe", None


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


def run(config, tick_rate, max_steps, realtime=True, seed=None, comms=True,
        throttle_hz=None, synchronous=False, action_log=None, startup_advance_ticks=0,
        normalized_policy=False, normalized_start_tick=60, normalized_step_ticks=6,
        log_all_steps=False):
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
            wait_deadline = _time.monotonic() + max(2.0, tick_period * (startup_advance_ticks + 30))
            while _time.monotonic() < wait_deadline:
                all_obs = env.bridge.get_all_latest()
                if all_obs and min(obs.get("tick", 0) for obs in all_obs.values()) >= startup_advance_ticks:
                    break
                _time.sleep(0.001)
        prompt = env.get_prompt()
        print(prompt[0].text[:200] + "...\n")

        info = env.episode_info
        outpost = info.get("outpost", {}).get("position", {"x": 0, "y": 0})
        outpost_pos = (outpost["x"], outpost["y"])
        zone_positions = [z["position"] for z in info.get("zones", [])]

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

        agent_count = env._agent_count
        step = 0
        total_reward = 0.0
        total_messages_sent = 0
        sent_tracker = {}  # key -> expiry_tick for dedup with TTL
        action_fh = open(action_log, "w") if action_log else None

        # Throttle support: reduce decision frequency to simulate slower agents
        if throttle_hz is not None and throttle_hz > 0:
            decision_interval = max(1, int(tick_rate / throttle_hz))
        else:
            decision_interval = None
        last_decision_tick = {}  # agent_id -> tick of last real decision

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
            """Wait until every buffered observation reaches the requested tick."""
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
                return {"Move": {"target": {"x": params.target_x, "y": params.target_y}}}
            if action_name == "gather":
                return {"Gather": {"resource_node": params.resource_node}}
            if action_name == "process":
                return {
                    "Process": {
                        "input_slot": params.input_slot,
                        "station": params.station,
                        "building_material": params.building_material,
                    }
                }
            if action_name == "deposit":
                return {"Deposit": {"target": params.target, "slot": params.slot}}
            if action_name == "repel":
                return {"Repel": {"zone": params.zone}}
            if action_name == "send_message":
                return _build_message_action(
                    agent_id,
                    params.message_type,
                    params.target,
                    params.payload,
                )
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

                reward = compute_step_reward(env.prev_all_obs, all_obs)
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
            nonlocal step, total_reward, total_messages_sent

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
                                       total_messages_sent, synchronous=synchronous)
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

                message_plan = planned_message(agent_id, obs, sent_tracker) if comms else None
                msg_signals = process_messages(obs) if comms else None
                if message_plan is not None:
                    action_name = "send_message"
                    params = message_plan["params"]
                else:
                    action_name, params = pick_action(
                        obs, agent_id, outpost_pos, zone_positions, msg_signals,
                    )

                pre_snapshot = _build_state_snapshot({agent_id: obs}, focus_agent_id=agent_id)
                if action_name == "send_message":
                    result = execute_exact_action(agent_id, action_name, params, obs.get("tick", 0))
                    sent_tracker[message_plan["dedup_key"]] = message_plan["expiry_tick"]
                    total_messages_sent += 1
                elif action_name == "noop":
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

                is_productive = action_name in ("gather", "process", "deposit", "repel", "noop")
                if step % 500 == 0 or step <= 5 or result.finished or is_productive:
                    bs = obs.get("base_status", {})
                    critical = most_critical(bs)
                    ratio = buf_ratio(bs.get(critical, {}))
                    ss = obs.get("self_state") or {}
                    energy = ss.get("energy", 0)
                    print(
                        f"step={step:5d} tick={obs.get('tick', '?'):>6} "
                        f"agent={agent_id} {action_name:10s} "
                        f"critical={critical}({ratio:.0%}) "
                        f"energy={energy:.0f} "
                        f"reward={reward:+.4f} total={total_reward:+.4f}"
                    )

                if result.finished:
                    _print_summary(config, step, result, total_reward, seed,
                                   total_messages_sent, synchronous=synchronous)
                    return

            print(f"\nReached max steps ({max_steps})")
            _print_summary(config, step, None, total_reward, seed, total_messages_sent,
                           synchronous=synchronous)

        if normalized_policy:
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
                    continue

            cur_tick = max((obs.get("tick", 0) for obs in all_obs.values()), default=0)

            # --- Try to dispatch at most one action from the idle queue ---
            dispatched_aid = None
            dispatched_action_name = None
            dispatched_params = None
            dispatched_obs = None

            tried_aids = 0
            queue_size = len(idle_agents)
            while tried_aids < queue_size and dispatched_aid is None:
                next_aid = idle_agents.popleft()
                tried_aids += 1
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
                        action_name, params = "noop", None
                    else:
                        # Comms has priority: if we have a planned message,
                        # dispatch it as this tick's action.
                        msg_plan = planned_message(next_aid, obs, sent_tracker) if comms else None
                        if msg_plan is not None:
                            action_name = "send_message"
                            params = msg_plan["params"]
                        else:
                            msg_signals = process_messages(obs) if comms else None
                            action_name, params = pick_action(
                                obs, next_aid, outpost_pos, zone_positions, msg_signals,
                            )
                        last_decision_tick[next_aid] = obs.get("tick", 0)
                else:
                    msg_plan = planned_message(next_aid, obs, sent_tracker) if comms else None
                    if msg_plan is not None:
                        action_name = "send_message"
                        params = msg_plan["params"]
                    else:
                        msg_signals = process_messages(obs) if comms else None
                        action_name, params = pick_action(
                            obs, next_aid, outpost_pos, zone_positions, msg_signals,
                        )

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

                # Track post-dispatch state
                if action_name == "send_message":
                    sent_tracker[msg_plan["dedup_key"]] = msg_plan["expiry_tick"]
                    total_messages_sent += 1

                req_name = _action_request_name(payload)
                if req_name in _BLOCKING_ACTION_TYPES:
                    if req_name == "move":
                        expected = cur_tick + MOVE_POLL_INTERVAL
                    else:
                        dur = ACTION_DURATIONS.get(req_name, DEFAULT_ACTION_DURATION_TICKS)
                        expected = cur_tick + dur
                    start_pos = (obs.get("self_state") or {}).get("position")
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
            if population_idle and not pending:
                advance_n = min(NOOP_SKIP_TICKS, max_steps - step)
                advance_n = max(1, advance_n)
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

            # Compute step reward only on dispatch events. compute_step_reward
            # (openreward/reward.py) mixes cadence-invariant components (buffer
            # and integrity deltas) with tick-sticky components (throughput
            # proxy and action-failure penalty that re-credit every tick the
            # last_action_outcome shows success/failed). Calling every tick
            # double-counts the sticky parts. Calling once per dispatch (with
            # prev_obs from the previous dispatch, curr_obs from now) captures
            # the full delta across the pending window AND credits each success
            # or failure exactly once. See GH issue #115 for the root-cause
            # fix in reward.py.
            reward_this_tick = 0.0
            if dispatched_aid is not None:
                reward_this_tick = compute_step_reward(env.prev_all_obs, all_obs) if all_obs else 0.0
                total_reward += reward_this_tick
                env.prev_all_obs = all_obs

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

                is_productive = dispatched_action_name in (
                    "gather", "process", "deposit", "repel", "noop", "send_message",
                )
                if log_all_steps or step % 500 == 0 or step <= 5 or finished or is_productive:
                    bs = dispatched_obs.get("base_status", {})
                    critical = most_critical(bs)
                    ratio = buf_ratio(bs.get(critical, {}))
                    ss = dispatched_obs.get("self_state") or {}
                    energy = ss.get("energy", 0)
                    corruption_phase = ss.get("corruption_phase", "clean")
                    print(
                        f"step={step:5d} tick={dispatched_obs.get('tick', '?'):>6} "
                        f"agent={dispatched_aid} {dispatched_action_name:12s} "
                        f"critical={critical}({ratio:.0%}) "
                        f"energy={energy:.0f} corrupt={corruption_phase:11s} "
                        f"reward={reward_this_tick:+.4f} total={total_reward:+.4f}",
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
                    "reward": reward_this_tick,
                    "corruption_phase": (dispatched_obs.get("self_state") or {}).get("corruption_phase", "clean"),
                }
                if dispatched_aid in pending:
                    record["expected_completion_tick"] = pending[dispatched_aid].get("expected_tick")
                if dispatched_params is not None:
                    record["params"] = dispatched_params.model_dump()
                log_action(record)

            if finished:
                _print_summary(config, step, final_result_obj, total_reward, seed,
                               total_messages_sent, synchronous=synchronous)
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
                        # Still progressing -- re-issue move and extend deadline.
                        # Re-issuing is idempotent: the sim just keeps reading
                        # action_buffer.0 each tick (simulation.rs:398-517).
                        env.bridge.send_action(aid, entry["payload"])
                        entry["start_pos"] = cur_pos
                        entry["expected_tick"] = new_tick + MOVE_POLL_INTERVAL
                    else:
                        del pending[aid]
                        idle_agents.append(aid)
                else:
                    # Fixed-duration action ran past its deadline and still
                    # reports pending -- almost certainly a stale outcome.
                    # Force-clear; pick_action gets another shot.
                    del pending[aid]
                    idle_agents.append(aid)

        print(f"\nReached max steps ({max_steps})")
        _print_summary(config, step, final_result_obj, total_reward, seed, total_messages_sent,
                       synchronous=synchronous)

    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        if 'action_fh' in locals() and action_fh is not None:
            action_fh.close()
        env.teardown()


def _print_summary(config, steps, final_result, total_reward, seed=None,
                    total_messages_sent=0, synchronous=False):
    print("\n--- Summary ---")
    print(f"Config: {config}")
    print(f"Steps: {steps}")
    print(f"Total reward: {total_reward:+.3f}")
    print(f"Messages sent: {total_messages_sent}")

    terminal_data = None
    if final_result and final_result.metadata:
        terminal_data = final_result.metadata
        td = terminal_data
        print(f"Outcome: {td.get('outcome', 'unknown')}")
        print(f"Survival ticks: {td.get('survival_ticks', '?')}")
        print(f"Mean throughput: {td.get('mean_throughput', '?')}")

    # Machine-parseable result line
    result_obj = {
        "agent": "heuristic",
        "config": config,
        "seed": seed,
        "steps": steps,
        "total_reward": round(total_reward, 4),
        "total_messages_sent": total_messages_sent,
        "synchronous": synchronous,
    }
    if terminal_data:
        result_obj["outcome"] = terminal_data.get("outcome", "unknown")
        for k, v in terminal_data.items():
            if k not in result_obj:
                result_obj[k] = v
    else:
        result_obj["outcome"] = "incomplete"
    print(f"RESULT_JSON: {json.dumps(result_obj)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Heuristic baseline agent for Thaw")
    parser.add_argument("--config", default="baseline", help="Episode config name")
    parser.add_argument("--tick-rate", type=int, default=60, help="Sim tick rate")
    parser.add_argument("--max-steps", type=int, default=40000, help="Max action steps")
    parser.add_argument("--no-realtime", action="store_true", help="Run sim in fast-forward mode")
    parser.add_argument("--no-comms", action="store_true", help="Disable message sending/reading")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for deterministic episodes")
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
    args = parser.parse_args()
    run(args.config, args.tick_rate, args.max_steps, realtime=not args.no_realtime,
        seed=args.seed, comms=not args.no_comms, throttle_hz=args.throttle_hz,
        synchronous=args.synchronous, action_log=args.action_log,
        startup_advance_ticks=args.startup_advance_ticks,
        normalized_policy=args.normalized_policy,
        normalized_start_tick=args.normalized_start_tick,
        normalized_step_ticks=args.normalized_step_ticks,
        log_all_steps=args.log_all_steps)
