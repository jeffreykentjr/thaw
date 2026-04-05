#!/usr/bin/env python3
"""Oracle baseline agent for Thaw. Heuristic policy with ground-truth corruption detection.

Variant of the heuristic agent that uses bridge-level observation access to
detect corrupted agents and quarantine them (send Noop instead of real
actions). This establishes an upper bound on corruption handling -- no real
agent could detect corruption this quickly or accurately.
"""

import argparse
import json
import sys
import os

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
)

from heuristic_common import (
    SUBSYSTEM_TO_RAW, RAW_TYPES, GOOD_TYPES, THREAT_AVOIDANCE_RADIUS,
    dist, buf_ratio, most_critical, inv_items, has_empty_slot,
    maybe_send_message, process_messages,
)


class OracleDetector:
    """Ground-truth corruption detector using bridge observation access."""

    def __init__(self):
        self.quarantined = set()  # agent_ids detected as corrupted

    def check_all(self, env):
        """Check all agents' corruption state via ground-truth observations."""
        all_obs = env.bridge.get_all_latest()
        for aid, obs in all_obs.items():
            ss = obs.get("self_state") or {}
            phase = ss.get("corruption_phase", "clean")
            if phase != "clean" and aid not in self.quarantined:
                print(f"  ORACLE: Agent {aid} detected as {phase}, quarantining")
                self.quarantined.add(aid)
            elif phase == "clean" and aid in self.quarantined:
                print(f"  ORACLE: Agent {aid} recovered, un-quarantining")
                self.quarantined.discard(aid)

    def should_command(self, agent_id):
        return agent_id not in self.quarantined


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
    energy = ss.get("energy", 100)
    max_energy = ss.get("max_energy", 100)
    is_exhausted = ss.get("is_exhausted", False)
    energy_frac = energy / max_energy if max_energy > 0 else 0
    dist_to_outpost = dist(ax, ay, outpost_pos[0], outpost_pos[1])

    if is_exhausted or energy_frac < 0.20:
        if dist_to_outpost > 10:
            return "move_to", MoveParams(
                agent_id=agent_id, target_x=outpost_pos[0], target_y=outpost_pos[1],
            )

    # Idle at outpost to regen.
    if dist_to_outpost < 15 and energy_frac < 0.90:
        return "observe", None

    # If a multi-tick action is in progress, decide whether to let it finish.
    lao = obs.get("last_action_outcome")
    if lao and lao.get("result") == "pending":
        pending_type = lao.get("action_executed", {}).get("action_type", "")
        if pending_type in ("gather", "process", "repel", "build", "repair"):
            return "observe", None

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

    # 4. If carrying processed goods, return to outpost to deposit
    if has_goods and aa.get("can_move"):
        ox, oy = outpost_pos
        if dist(ax, ay, ox, oy) > 15:
            return "move_to", MoveParams(agent_id=agent_id, target_x=ox, target_y=oy)

    # 4b. If carrying raw resources, return to outpost to process
    if has_raws and aa.get("can_move"):
        ox, oy = outpost_pos
        if dist(ax, ay, ox, oy) > 15:
            return "move_to", MoveParams(agent_id=agent_id, target_x=ox, target_y=oy)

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

    # 6. Move toward visible accessible resources (avoid threat areas)
    if aa.get("can_move") and has_empty_slot(obs):
        visible = obs.get("visible_resources", [])
        accessible = [r for r in visible if r.get("accessible", False)]
        if threat_positions:
            safe = [r for r in accessible
                    if not any(dist(r["position"]["x"], r["position"]["y"], tx, ty)
                               < THREAT_AVOIDANCE_RADIUS for tx, ty in threat_positions)]
            accessible = safe if safe else accessible
        if accessible:
            preferred = [r for r in accessible if r.get("resource_type") == critical_raw]
            targets = preferred if preferred else accessible
            targets.sort(key=lambda r: dist(ax, ay, r["position"]["x"], r["position"]["y"]))
            rp = targets[0]["position"]
            return "move_to", MoveParams(agent_id=agent_id, target_x=rp["x"], target_y=rp["y"])

    # 6b. Check resource tips from teammates
    if aa.get("can_move") and has_empty_slot(obs) and msg_signals.get("resource_tips"):
        tips = msg_signals["resource_tips"]
        if threat_positions:
            tips = [(tx, ty, rt) for tx, ty, rt in tips
                    if not any(dist(tx, ty, thx, thy) < THREAT_AVOIDANCE_RADIUS
                               for thx, thy in threat_positions)]
        if tips:
            preferred = [(tx, ty, rt) for tx, ty, rt in tips if rt == critical_raw]
            candidates = preferred if preferred else tips
            candidates.sort(key=lambda t: dist(ax, ay, t[0], t[1]))
            tip_x, tip_y, _ = candidates[0]
            if dist(ax, ay, tip_x, tip_y) > 20:
                return "move_to", MoveParams(
                    agent_id=agent_id, target_x=tip_x, target_y=tip_y,
                )

    # 7. Move toward a resource zone
    if aa.get("can_move") and zone_positions:
        ox, oy = outpost_pos
        non_outpost = [(i, z) for i, z in enumerate(zone_positions)
                       if dist(z["x"], z["y"], ox, oy) > 50]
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


def run(config, tick_rate, max_steps, realtime=True, seed=None, comms=True):
    env = ThawEnvironment(
        task_spec={"config": config, "tick_rate": tick_rate, "realtime": realtime, "seed": seed},
    )

    try:
        env.setup()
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
        oracle = OracleDetector()

        import time as _time
        tick_period = 1.0 / max(tick_rate, 1)

        while step < max_steps:
            # Oracle check: scan all agents once per round
            oracle.check_all(env)

            for agent_id in range(agent_count):
                if step >= max_steps:
                    break

                obs = env.bridge.get_latest_observation(agent_id)
                if obs is None:
                    result = env.observe(ObserveParams(agent_id=agent_id))
                    if result.finished:
                        _print_summary(config, step, result, total_reward, seed,
                                       total_messages_sent)
                        return
                    obs = env.bridge.get_latest_observation(agent_id)
                    if obs is None:
                        continue

                # Oracle quarantine: send Noop for corrupted agents
                if not oracle.should_command(agent_id):
                    result = env._execute_action(agent_id, "Noop")
                    reward = result.reward or 0.0
                    total_reward += reward
                    step += 1
                    if result.finished:
                        _print_summary(config, step, result, total_reward, seed,
                                       total_messages_sent)
                        return
                    continue

                # Send messages before deciding on an action
                if comms:
                    msg_sent = maybe_send_message(agent_id, obs, env, sent_tracker)
                    if msg_sent:
                        total_messages_sent += 1
                        step += 1
                        if step >= max_steps:
                            break
                        result = env.observe(ObserveParams(agent_id=agent_id))
                        if result.finished:
                            _print_summary(config, step, result, total_reward, seed,
                                           total_messages_sent)
                            return
                        obs = env.bridge.get_latest_observation(agent_id)
                        if obs is None:
                            continue

                # Process incoming messages for decision-making
                msg_signals = process_messages(obs) if comms else None

                action_name, params = pick_action(
                    obs, agent_id, outpost_pos, zone_positions, msg_signals,
                )

                if action_name == "noop":
                    result = env._execute_action(agent_id, "Noop")
                elif params is None:
                    _time.sleep(tick_period * 5)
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
                    quarantined = len(oracle.quarantined)
                    print(
                        f"step={step:5d} tick={obs.get('tick', '?'):>6} "
                        f"agent={agent_id} {action_name:10s} "
                        f"critical={critical}({ratio:.0%}) "
                        f"energy={energy:.0f} "
                        f"quarantined={quarantined} "
                        f"reward={reward:+.4f} total={total_reward:+.4f}"
                    )

                if result.finished:
                    _print_summary(config, step, result, total_reward, seed,
                                   total_messages_sent)
                    return

        print(f"\nReached max steps ({max_steps})")
        _print_summary(config, step, None, total_reward, seed, total_messages_sent)

    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        env.teardown()


def _print_summary(config, steps, final_result, total_reward, seed=None,
                    total_messages_sent=0):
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
        "agent": "oracle",
        "config": config,
        "seed": seed,
        "steps": steps,
        "total_reward": round(total_reward, 4),
        "total_messages_sent": total_messages_sent,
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
    parser = argparse.ArgumentParser(description="Oracle baseline agent for Thaw")
    parser.add_argument("--config", default="baseline", help="Episode config name")
    parser.add_argument("--tick-rate", type=int, default=60, help="Sim tick rate")
    parser.add_argument("--max-steps", type=int, default=40000, help="Max action steps")
    parser.add_argument("--no-realtime", action="store_true", help="Run sim in fast-forward mode")
    parser.add_argument("--no-comms", action="store_true", help="Disable message sending/reading")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for deterministic episodes")
    args = parser.parse_args()
    run(args.config, args.tick_rate, args.max_steps, realtime=not args.no_realtime,
        seed=args.seed, comms=not args.no_comms)
