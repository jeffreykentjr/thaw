#!/usr/bin/env python3
"""Random baseline agent for Thaw. Picks uniformly random valid actions.

This is the performance floor. It should score terribly on everything.
If it doesn't, the benchmark has a difficulty problem.
"""

import argparse
import json
import random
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


def pick_random_action(obs, agent_id, zone_positions):
    """Pick a random valid action, preferring real actions over idle movement.

    Strategy: if any productive action is available (gather, deposit, process),
    always take one. Only fall back to movement when nothing else is possible.
    """
    aa = obs.get("available_actions", {})

    # If already executing a multi-tick action, let it finish.
    lao = obs.get("last_action_outcome")
    if lao and lao.get("result") == "pending":
        return "observe", None

    # Grace period after move/process completes: send Noop so the sim
    # refreshes available_actions for the agent's new state.
    if lao and lao.get("result") == "success":
        completed = lao.get("action_executed", {}).get("action_type", "")
        if completed in ("move", "process"):
            return "noop", None

    # Collect all available productive actions
    options = []

    for g in aa.get("can_gather", []):
        options.append(("gather", GatherParams(
            agent_id=agent_id, resource_node=g["node_id"],
        )))

    for dt in aa.get("can_deposit", []):
        for slot in dt.get("depositable_inventory_slots", []):
            options.append(("deposit", DepositParams(
                agent_id=agent_id, target=dt["target_id"], slot=slot,
            )))

    for pt in aa.get("can_process", []):
        for slot in pt.get("processable_inventory_slots", []):
            options.append(("process", ProcessParams(
                agent_id=agent_id, input_slot=slot, station=pt["station_id"],
            )))

    can_repel = aa.get("can_repel")
    if can_repel and can_repel.get("in_leviathan_zone"):
        zone = can_repel.get("leviathan_zone", 0)
        options.append(("repel", RepelParams(agent_id=agent_id, zone=zone)))

    # If any productive action is available, pick one randomly
    if options:
        return random.choice(options)

    # No productive action: move toward a random zone center.
    # This ensures agents spread out and discover resources.
    if aa.get("can_move") and zone_positions:
        target_zone = random.choice(zone_positions)
        # Add some randomness to the exact target within the zone
        jitter_x = random.uniform(-30, 30)
        jitter_y = random.uniform(-30, 30)
        return "move_to", MoveParams(
            agent_id=agent_id,
            target_x=target_zone["x"] + jitter_x,
            target_y=target_zone["y"] + jitter_y,
        )

    return "observe", None


def run(config, tick_rate, max_steps, realtime=True, seed=None):
    env = ThawEnvironment(
        task_spec={"config": config, "tick_rate": tick_rate, "realtime": realtime, "seed": seed},
    )

    try:
        env.setup()
        prompt = env.get_prompt()
        print(prompt[0].text[:200] + "...\n")

        # Extract zone positions from episode info for navigation
        zone_positions = [
            z["position"] for z in env.episode_info.get("zones", [])
        ]

        agent_count = env._agent_count
        step = 0
        total_reward = 0.0
        import time as _time
        tick_period = 1.0 / max(tick_rate, 1)

        while step < max_steps:
            for agent_id in range(agent_count):
                if step >= max_steps:
                    break

                obs = env.bridge.get_latest_observation(agent_id)
                if obs is None:
                    result = env.observe(ObserveParams(agent_id=agent_id))
                    if result.finished:
                        print(f"Episode finished at step {step}")
                        _print_summary(config, step, result, total_reward)
                        return
                    obs = env.bridge.get_latest_observation(agent_id)
                    if obs is None:
                        continue

                action_name, params = pick_random_action(obs, agent_id, zone_positions)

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

                if step % 100 == 0 or step <= 10 or result.finished:
                    print(
                        f"step={step:4d} tick={obs.get('tick', '?'):>5} "
                        f"agent={agent_id} action={action_name:8s} "
                        f"reward={reward:+.4f} total={total_reward:+.4f}"
                    )

                if result.finished:
                    print(f"\nEpisode finished at step {step}")
                    _print_summary(config, step, result, total_reward, seed)
                    return

        print(f"\nReached max steps ({max_steps})")
        _print_summary(config, step, None, total_reward, seed)

    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        env.teardown()


def _print_summary(config, steps, final_result, total_reward, seed=None):
    print("\n--- Summary ---")
    print(f"Config: {config}")
    print(f"Steps: {steps}")
    print(f"Total reward: {total_reward:+.3f}")

    terminal_data = None
    if final_result and final_result.metadata:
        terminal_data = final_result.metadata
        td = terminal_data
        print(f"Outcome: {td.get('outcome', 'unknown')}")
        print(f"Survival ticks: {td.get('survival_ticks', '?')}")
        print(f"Mean throughput: {td.get('mean_throughput', '?')}")

    # Machine-parseable result line
    result_obj = {
        "agent": "random",
        "config": config,
        "seed": seed,
        "steps": steps,
        "total_reward": round(total_reward, 4),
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
    parser = argparse.ArgumentParser(description="Random baseline agent for Thaw")
    parser.add_argument("--config", default="baseline", help="Episode config name")
    parser.add_argument("--tick-rate", type=int, default=60, help="Sim tick rate")
    parser.add_argument("--max-steps", type=int, default=40000, help="Max action steps")
    parser.add_argument("--no-realtime", action="store_true", help="Run sim in fast-forward mode")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for deterministic episodes")
    args = parser.parse_args()
    run(args.config, args.tick_rate, args.max_steps, realtime=not args.no_realtime, seed=args.seed)
