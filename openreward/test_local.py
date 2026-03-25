#!/usr/bin/env python3
"""Local integration test for the Thaw OpenReward bridge.

Tests the full pipeline: SimManager -> ZmqBridge -> observation formatting -> reward computation.
Does not require the openreward package to be installed.
"""

import sys
import time

from sim_manager import SimManager
from zmq_bridge import ZmqBridge
from observation import format_observation, format_initial_prompt
from reward import compute_step_reward, compute_terminal_reward


def test_bridge_lifecycle():
    """Start sim, register agents, send actions, verify observations."""
    print("test_bridge_lifecycle ... ", end="", flush=True)

    # Start sim with baseline config at 10Hz (fast enough for testing)
    sim = SimManager("baseline", tick_rate=10)
    sim.start()

    try:
        bridge = ZmqBridge(sim.ports)
        agent_count = sim.agent_count
        print(f"agents={agent_count}", end=" ", flush=True)

        # Register all agents
        bridge.register_all(agent_count)
        print("registered", end=" ", flush=True)

        # Wait for initial observations
        time.sleep(1.0)

        # Get episode info
        info = bridge.request_info()
        assert info.get("status") == "ok", f"info failed: {info}"
        episode_info = info.get("episode", info)
        print("info_ok", end=" ", flush=True)

        # Check observations arrived for all agents
        all_obs = bridge.get_all_latest()
        assert len(all_obs) == agent_count, (
            f"expected {agent_count} observations, got {len(all_obs)}"
        )
        print("obs_ok", end=" ", flush=True)

        # Format initial prompt
        prompt = format_initial_prompt(all_obs, episode_info)
        assert "GAME SUMMARY" in prompt, "initial prompt missing game summary"
        assert "AGENT 0" in prompt, "initial prompt missing agent observation"
        print("prompt_ok", end=" ", flush=True)

        # Format observation for agent 0
        obs_text = format_observation(0, all_obs[0], all_obs, episode_info)
        assert "Tick" in obs_text, "observation missing tick"
        assert "TEAM STATUS" in obs_text, "observation missing team status"
        assert "BASE:" in obs_text, "observation missing base status"
        print("format_ok", end=" ", flush=True)

        # Send Noop for agent 0
        bridge.send_action(0, "Noop")
        time.sleep(0.3)

        new_obs = bridge.get_all_latest()
        assert new_obs[0].get("tick", 0) > all_obs[0].get("tick", 0), (
            "tick did not advance after Noop"
        )
        print("noop_ok", end=" ", flush=True)

        # Compute step reward
        reward = compute_step_reward(all_obs, new_obs)
        assert isinstance(reward, float), f"reward not float: {type(reward)}"
        print(f"reward={reward:.4f}", end=" ", flush=True)

        # Send Move for agent 1
        start_pos = new_obs[1].get("self_state", {}).get("position", {})
        move_action = {
            "Move": {
                "target": {
                    "x": start_pos.get("x", 0) + 20.0,
                    "y": start_pos.get("y", 0) + 20.0,
                }
            }
        }
        bridge.send_action(1, move_action)
        time.sleep(0.5)

        moved_obs = bridge.get_all_latest()
        new_pos = moved_obs[1].get("self_state", {}).get("position", {})
        dx = new_pos.get("x", 0) - start_pos.get("x", 0)
        dy = new_pos.get("y", 0) - start_pos.get("y", 0)
        moved = (dx * dx + dy * dy) ** 0.5
        assert moved > 0.01, f"agent 1 did not move: dx={dx:.3f} dy={dy:.3f}"
        print(f"move={moved:.1f}u", end=" ", flush=True)

        # Format observation with elapsed ticks
        obs_with_elapsed = format_observation(
            1, moved_obs[1], moved_obs, episode_info,
            last_command_tick=all_obs[0].get("tick", 0),
        )
        assert "ticks elapsed" in obs_with_elapsed, (
            "observation missing elapsed ticks"
        )
        print("elapsed_ok", end=" ", flush=True)

        # Test rules caching
        rules1 = bridge.request_rules()
        rules2 = bridge.request_rules()
        assert rules1 == rules2, "rules not cached"
        assert len(rules1) > 0, "rules response empty"
        # Note: thaw-rules.json may not exist yet; sim returns {"status":"ok"} fallback
        print(f"rules_len={len(rules1)}", end=" ", flush=True)

        # Health check
        assert bridge.health_check(), "health check failed"
        print("health_ok", end=" ", flush=True)

        # Clean shutdown
        bridge.close()
        print("PASS")
        return True

    finally:
        sim.stop()


def test_terminal_reward():
    """Test terminal reward computation with synthetic data."""
    print("test_terminal_reward ... ", end="", flush=True)

    # Win scenario
    score = {
        "outcome": "win",
        "communication_efficiency": 0.3,
        "energy_efficiency": 0.05,
    }
    r = compute_terminal_reward(score)
    assert 0.5 < r <= 1.0, f"win reward out of range: {r}"
    print(f"win={r:.3f}", end=" ", flush=True)

    # Loss scenario
    score = {"outcome": "loss"}
    r = compute_terminal_reward(score)
    assert r == 0.0, f"loss reward not 0: {r}"
    print(f"loss={r:.3f}", end=" ", flush=True)

    # Partial with extraction
    score = {
        "outcome": "partial",
        "extraction_completion": 0.7,
        "communication_efficiency": 0.25,
        "energy_efficiency": 0.05,
    }
    r = compute_terminal_reward(score)
    assert 0.2 < r < 0.8, f"partial reward out of range: {r}"
    print(f"partial={r:.3f}", end=" ", flush=True)

    print("PASS")
    return True


def main():
    passed = 0
    failed = 0

    for test_fn in [test_terminal_reward, test_bridge_lifecycle]:
        try:
            if test_fn():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"FAIL: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print(f"\ntest_local: {passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
