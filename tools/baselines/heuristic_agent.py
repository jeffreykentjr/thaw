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
    if is_exhausted or energy_frac < 0.20:
        if dist_to_outpost > 10:
            return "move_to", MoveParams(
                agent_id=agent_id, target_x=outpost_pos[0], target_y=outpost_pos[1],
            )

    # Idle at outpost to regen. Observe (free call, no energy cost) until full.
    if dist_to_outpost < 15 and energy_frac < 0.90:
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

    # 4b. If carrying raw resources, keep returning until the outpost processor is in range.
    if has_raws and aa.get("can_move"):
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

    # 6. Move toward visible accessible resources (avoid threat areas)
    if aa.get("can_move") and has_empty_slot(obs):
        visible = obs.get("visible_resources", [])
        accessible = [r for r in visible if r.get("accessible", False)]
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
        normalized_policy=False, normalized_start_tick=60, normalized_step_ticks=6):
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

        def wait_for_tick(agent_id, min_tick, timeout_s=2.0):
            """Wait until an agent observation reaches the requested sim tick."""
            deadline = _time.monotonic() + timeout_s
            latest = env.bridge.get_latest_observation(agent_id)
            while _time.monotonic() < deadline:
                latest = env.bridge.get_latest_observation(agent_id)
                if latest and latest.get("tick", 0) >= min_tick:
                    return latest
                if env._check_finished():
                    return latest
                _time.sleep(0.001)
            return latest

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

        while step < max_steps:
            for agent_id in range(agent_count):
                if step >= max_steps:
                    break

                obs = env.bridge.get_latest_observation(agent_id)
                if obs is None:
                    result = env.observe(ObserveParams(agent_id=agent_id))
                    if result.finished:
                        _print_summary(config, step, result, total_reward, seed,
                                       total_messages_sent, synchronous=synchronous)
                        return
                    obs = env.bridge.get_latest_observation(agent_id)
                    if obs is None:
                        continue

                # Send messages before deciding on an action
                if comms:
                    msg_sent = maybe_send_message(agent_id, obs, env, sent_tracker)
                    if msg_sent:
                        total_messages_sent += 1
                        step += 1
                        if step >= max_steps:
                            break
                        # Re-observe after sending (observation is stale)
                        result = env.observe(ObserveParams(agent_id=agent_id))
                        if result.finished:
                            _print_summary(config, step, result, total_reward, seed,
                                           total_messages_sent, synchronous=synchronous)
                            return
                        obs = env.bridge.get_latest_observation(agent_id)
                        if obs is None:
                            continue

                # Process incoming messages for decision-making
                msg_signals = process_messages(obs) if comms else None

                # Throttle: skip decision-making if not enough ticks elapsed
                current_tick = obs.get("tick", 0)
                if decision_interval is not None:
                    last_tick = last_decision_tick.get(agent_id, -decision_interval)
                    if current_tick - last_tick < decision_interval:
                        action_name, params = "noop", None
                    else:
                        action_name, params = pick_action(
                            obs, agent_id, outpost_pos, zone_positions, msg_signals,
                        )
                        last_decision_tick[agent_id] = current_tick
                else:
                    action_name, params = pick_action(
                        obs, agent_id, outpost_pos, zone_positions, msg_signals,
                    )

                if action_name == "noop":
                    # Send a real Noop to the sim (consumes one tick, lets
                    # available_actions refresh for the new position).
                    result = env._execute_action(agent_id, "Noop")
                elif params is None:
                    # Agent has a pending action or is regening.
                    # In synchronous/manual-step mode, advance the sim
                    # explicitly. In continuous mode, wait for sim ticks
                    # rather than wall time so fast-forward mode remains
                    # comparable to synchronous/manual-step execution.
                    if synchronous:
                        env.bridge.request_advance_ticks(idle_advance_ticks)
                        wait_for_tick(
                            agent_id,
                            current_tick + idle_advance_ticks,
                            timeout_s=max(2.0, tick_period * 30),
                        )
                    else:
                        wait_for_tick(
                            agent_id,
                            current_tick + idle_advance_ticks,
                            timeout_s=max(2.0, tick_period * 30),
                        )
                    result = env.observe(ObserveParams(agent_id=agent_id))
                else:
                    method = getattr(env, action_name)
                    result = env.call_tool_sync(action_name, params)

                reward = result.reward or 0.0
                total_reward += reward
                step += 1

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

                record = {
                    "step": step,
                    "agent_id": agent_id,
                    "tick": obs.get("tick", 0),
                    "action_name": action_name,
                    "config": config,
                    "seed": seed,
                    "synchronous": synchronous,
                    "throttle_hz": throttle_hz,
                    "reward": reward,
                }
                if params is not None:
                    record["params"] = params.model_dump()
                log_action(record)

                if result.finished:
                    _print_summary(config, step, result, total_reward, seed,
                                   total_messages_sent, synchronous=synchronous)
                    return

        print(f"\nReached max steps ({max_steps})")
        _print_summary(config, step, None, total_reward, seed, total_messages_sent,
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
    args = parser.parse_args()
    run(args.config, args.tick_rate, args.max_steps, realtime=not args.no_realtime,
        seed=args.seed, comms=not args.no_comms, throttle_hz=args.throttle_hz,
        synchronous=args.synchronous, action_log=args.action_log,
        startup_advance_ticks=args.startup_advance_ticks,
        normalized_policy=args.normalized_policy,
        normalized_start_tick=args.normalized_start_tick,
        normalized_step_ticks=args.normalized_step_ticks)
