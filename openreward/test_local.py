#!/usr/bin/env python3
"""Local integration test for the Thaw OpenReward bridge.

Tests the full pipeline: SimManager -> ZmqBridge -> observation formatting -> reward computation.
Does not require the openreward package to be installed.
"""

import asyncio
import sys
import time
from pathlib import Path

from sim_manager import SimManager
from zmq_bridge import ZmqBridge
from observation import format_observation, format_initial_prompt
from reward import compute_step_reward, compute_terminal_reward

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from openreward.server import ThawEnvironment, ObserveParams, MoveParams, GatherParams
from openreward import tasks as task_module


def test_bridge_lifecycle():
    """Start sim, register agents, send actions, verify observations."""
    print("test_bridge_lifecycle ... ", end="", flush=True)

    # Start sim with route_phased config at 10Hz (fast enough for testing)
    sim = SimManager("route_phased", tick_rate=10)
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

        # Send Move for agent 1 -- pick a non-spawn zone so the agent actually
        # transitions onto a route. Under the route refactor (commit 1179b80),
        # same-zone Move is a no-op success; physical motion only happens for
        # different-zone Moves that snap onto a route.
        start_pos = new_obs[1].get("self_state", {}).get("position", {})
        spawn_zone = (new_obs[1].get("self_state") or {}).get("current_zone", 0)
        target_zone = next(
            (z for z in episode_info.get("zones", []) if z.get("zone_id") != spawn_zone),
            None,
        )
        assert target_zone is not None, "expected at least one non-spawn zone"
        target_pos = target_zone.get("position") or {}
        move_action = {
            "Move": {
                "target": {
                    "x": float(target_pos.get("x", 0.0)),
                    "y": float(target_pos.get("y", 0.0)),
                }
            }
        }
        bridge.send_action(1, move_action)
        # Two ticks: one for the in-zone -> on-route snap, one to advance progress.
        time.sleep(1.0)

        moved_obs = bridge.get_all_latest()
        ss1 = moved_obs[1].get("self_state", {}) or {}
        new_pos = ss1.get("position", {})
        dx = new_pos.get("x", 0) - start_pos.get("x", 0)
        dy = new_pos.get("y", 0) - start_pos.get("y", 0)
        moved = (dx * dx + dy * dy) ** 0.5
        location = ss1.get("location") or {}
        # Either the agent snapped onto a route (kind=on_route) or it has
        # already physically advanced; both prove the move took effect.
        progressed = location.get("kind") == "on_route" or moved > 0.01
        assert progressed, (
            f"agent 1 neither moved nor entered a route: dx={dx:.3f} dy={dy:.3f} location={location}"
        )
        print(f"move={moved:.1f}u location={location.get('kind')}", end=" ", flush=True)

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


def test_manual_step_bridge():
    """Manual-step mode should advance only when explicitly requested."""
    print("test_manual_step_bridge ... ", end="", flush=True)

    sim = SimManager("route_phased", tick_rate=10, synchronous=True)
    sim.start()

    try:
        bridge = ZmqBridge(sim.ports)
        bridge.register_all(sim.agent_count)

        time.sleep(0.2)
        resp = bridge.request_advance_ticks(1)
        assert resp.get("status") == "ok", f"initial advance failed: {resp}"
        deadline = time.time() + 2.0
        all_obs = {}
        while time.time() < deadline:
            all_obs = bridge.get_all_latest()
            if all_obs:
                break
            time.sleep(0.05)
        assert all_obs, "expected initial observations in manual-step mode"
        tick0 = all_obs[0].get("tick", 0)
        print(f"tick0={tick0}", end=" ", flush=True)

        # Waiting without advance should not change the buffered tick.
        time.sleep(0.2)
        tick_still = bridge.get_all_latest()[0].get("tick", 0)
        assert tick_still == tick0, f"tick advanced without request: {tick0} -> {tick_still}"
        print("idle_ok", end=" ", flush=True)

        resp = bridge.request_advance_ticks(1)
        assert resp.get("status") == "ok", f"advance failed: {resp}"
        tick1 = tick0
        deadline = time.time() + 2.0
        while time.time() < deadline:
            tick1 = bridge.get_all_latest().get(0, {}).get("tick", 0)
            if tick1 > tick0:
                break
            time.sleep(0.05)
        assert tick1 > tick0, f"tick did not advance after request: {tick0} -> {tick1}"
        print(f"tick1={tick1}", end=" ", flush=True)

        bridge.close()
        print("PASS")
        return True
    finally:
        sim.stop()


def test_geometry_grounding_in_prompt_and_observation():
    """Map geometry and coordinate scale should be visible to the model."""
    print("test_geometry_grounding_in_prompt_and_observation ... ", end="", flush=True)

    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 2,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        all_obs = env.bridge.get_all_latest()
        prompt = format_initial_prompt(all_obs, env.episode_info)
        obs_text = format_observation(0, all_obs[0], all_obs, env.episode_info)

        # MAP GEOMETRY is rendered exactly once -- in the initial prompt.
        # Per-step observations skip it to save tokens (it's static across the
        # episode).
        assert "MAP GEOMETRY:" in prompt, prompt
        assert "MAP GEOMETRY:" not in obs_text, obs_text
        assert "Coordinates are world units" in prompt, prompt
        # route_phased uses movement_speed=0.5. Gather/interact/perception
        # ranges are no longer surfaced in the prompt.
        assert "move_speed=0.500 units/tick" in prompt, prompt
        assert "gather_range" not in prompt, prompt
        # Point-zone rendering: zones are points, no `center=` framing and
        # no radius. The position IS the zone.
        assert "Z0 (0.0, 0.0)" in prompt, prompt
        assert "Z0 center=" not in prompt, prompt
        assert "(point-zones; agents arrive at the center)" not in prompt, prompt
        # Routes carry length only; ticks/energy estimates moved to the
        # separate Movement: line and the per-route block omits terrain to
        # avoid noise (terrain shifts surface in the per-step deltas block).
        assert "R0: Z0<->Z1" in prompt, prompt
        assert "len=" in prompt, prompt
        assert "~Nt" not in prompt, prompt
        assert "Movement: speed=" in prompt, prompt
        # route_phased uses tick_compression=2.0, so the per-tick scaling
        # callout fires; the suppression-when-tc=1.0 path is exercised by
        # test_observation_suppresses_tick_compression_callout_when_tc1.
        assert "Per-tick rates are scaled by tick_compression=2.0" in prompt, prompt
        assert "Tick compression: 2.0x" in prompt, prompt
        # Extraction-mode trailer is gone (only relevant in extraction
        # configs, which we don't use for endurance training).
        assert "extraction depot before the deadline" not in prompt, prompt
        # ACTIONS list now mentions Observe explicitly.
        assert "Observe (free, no-action" in prompt, prompt
        # MOVEMENT paragraph clarifies auto-continue + override.
        assert "you do NOT need to reissue Move" in prompt, prompt
        assert "overrides the previous command" in prompt, prompt
        # OBJECTIVE clarifies integrity-vs-buffer-vs-health hierarchy.
        assert "buffer is empty" in prompt, prompt
        assert "while health > 0" in prompt, prompt

        # The per-step observation should expose the agent's graph location
        # without the legacy "(at zone center)" parenthetical.
        assert "Location: IN ZONE Z0" in obs_text, obs_text
        assert "(at zone center)" not in obs_text, obs_text
        assert "Relative to outpost:" in obs_text, obs_text
        # Verbose BASE form: integrity=, buf=, health=, online/OFFLINE labels.
        assert "BASE: integrity=" in obs_text, obs_text
        assert "Thermal: buf=" in obs_text, obs_text
        assert "health=" in obs_text, obs_text
        # The legacy "Reissue Move" warning must be gone (item B); on-route
        # agents are auto-advanced by the sim.
        assert "Reissue Move" not in obs_text, obs_text
        print("grounded", end=" ", flush=True)
        print("PASS")
        return True
    finally:
        env.teardown()


def _snapshot_env_state(env):
    expected_agents = int(env.episode_info.get("agent_count") or 0)
    deadline = time.time() + 2.0
    all_obs = env.bridge.get_all_latest()
    while expected_agents and len(all_obs) < expected_agents and time.time() < deadline:
        time.sleep(0.01)
        all_obs = env.bridge.get_all_latest()
    snap = {
        "ticks": {aid: obs.get("tick", 0) for aid, obs in sorted(all_obs.items())},
        "base_status": None,
        "agents": {},
    }
    if all_obs:
        first_obs = next(iter(all_obs.values()))
        snap["base_status"] = first_obs.get("base_status")
    for aid, obs in sorted(all_obs.items()):
        ss = obs.get("self_state") or {}
        snap["agents"][aid] = {
            "position": ss.get("position"),
            "energy": ss.get("energy"),
            "inventory": ss.get("inventory"),
            "last_action_outcome": obs.get("last_action_outcome"),
        }
    return snap


def _run_observe_then_noop(observe_count: int) -> dict:
    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 10,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        # Drain repeated free observations before the same real action.
        for _ in range(observe_count):
            result = env.observe(ObserveParams(agent_id=0))
            assert not result.finished, "observe unexpectedly finished episode"
        before = _snapshot_env_state(env)
        result = env._execute_action_sync(0, "Noop")
        assert not result.finished, "noop unexpectedly finished episode"
        after = _snapshot_env_state(env)
        return {"before": before, "after": after}
    finally:
        env.teardown()


def _make_action_env(*, synchronous: bool) -> ThawEnvironment:
    env = ThawEnvironment(task_spec={
        "config": "route_interconnected",
        "tick_rate": 10,
        "realtime": not synchronous,
        "seed": 42,
        "synchronous": synchronous,
    })
    env.setup()
    return env


def _first_zone_target(env: ThawEnvironment) -> tuple[float, float]:
    """Pick a non-spawn zone whose resources do not require thaw gating.

    Under the route refactor, picking the farthest zone is no longer a safe
    default -- on configs like route_interconnected the far zones are
    intentionally thaw-gated and have no immediately-gatherable resources at
    tick 0. We prefer the closest non-spawn zone with a thaw-0.0 resource so
    the gather assertions downstream have something to bind to.
    """
    zones = env.episode_info.get("zones", [])
    resources = env.episode_info.get("resources", []) or []
    latest = env.bridge.get_latest_observation(0) or {}
    self_state = latest.get("self_state") or {}
    position = self_state.get("position") or {}
    px = float(position.get("x", 0.0))
    py = float(position.get("y", 0.0))
    spawn_zone_id = self_state.get("current_zone")
    assert zones, "episode missing zones"

    ungated_zone_ids = {
        r.get("zone_id")
        for r in resources
        if float(r.get("requires_thaw_level", 0.0) or 0.0) <= 0.0
    }

    def dist_sq(zone):
        pos = zone.get("position") or {}
        dx = float(pos.get("x", 0.0)) - px
        dy = float(pos.get("y", 0.0)) - py
        return dx * dx + dy * dy

    candidates = [
        z for z in zones
        if z.get("zone_id") != spawn_zone_id
        and (not ungated_zone_ids or z.get("zone_id") in ungated_zone_ids)
    ]
    if not candidates:
        candidates = [z for z in zones if z.get("zone_id") != spawn_zone_id]
    target = min(candidates, key=dist_sq)
    pos = target.get("position") or {}
    return float(pos.get("x", 0.0)), float(pos.get("y", 0.0))


def test_synchronous_long_actions_block():
    """Long-running tools should resolve fully in synchronous mode."""
    print("test_synchronous_long_actions_block ... ", end="", flush=True)

    env = _make_action_env(synchronous=True)
    try:
        target_x, target_y = _first_zone_target(env)
        move_result = env._execute_action_sync(0, {"Move": {"target": {"x": target_x, "y": target_y}}})
        move_meta = move_result.metadata or {}
        assert move_meta.get("blocking_synchronous_action") is True, move_meta
        assert move_meta.get("action_type") == "move", move_meta
        assert move_meta.get("action_result") != "pending", move_meta
        assert move_meta.get("action_elapsed_ticks", 0) > 1, move_meta

        latest_obs = env.bridge.get_latest_observation(0) or {}
        gather_targets = ((latest_obs.get("available_actions") or {}).get("can_gather") or [])
        assert gather_targets, f"expected gather targets after blocking move: {latest_obs}"
        node_id = gather_targets[0]["node_id"]

        gather_result = env._execute_action_sync(0, {"Gather": {"resource_node": node_id}})
        gather_meta = gather_result.metadata or {}
        assert gather_meta.get("blocking_synchronous_action") is True, gather_meta
        assert gather_meta.get("action_type") == "gather", gather_meta
        assert gather_meta.get("action_result") != "pending", gather_meta
        assert gather_meta.get("action_elapsed_ticks", 0) >= 15, gather_meta
        print(
            f"move_ticks={move_meta.get('action_elapsed_ticks')} "
            f"gather_ticks={gather_meta.get('action_elapsed_ticks')}",
            end=" ", flush=True,
        )
        print("PASS")
        return True
    finally:
        env.teardown()


def test_continuous_long_actions_return_pending():
    """Continuous mode should keep exposing pending long-running actions."""
    print("test_continuous_long_actions_return_pending ... ", end="", flush=True)

    env = _make_action_env(synchronous=False)
    try:
        target_x, target_y = _first_zone_target(env)
        move_result = env._execute_action_sync(0, {"Move": {"target": {"x": target_x, "y": target_y}}})
        move_meta = move_result.metadata or {}
        assert move_meta.get("blocking_synchronous_action") is False, move_meta
        assert move_meta.get("action_type") == "move", move_meta
        assert move_meta.get("action_result") == "pending", move_meta
        assert move_meta.get("action_elapsed_ticks") == 1, move_meta
        print(f"move_result={move_meta.get('action_result')}", end=" ", flush=True)
        print("PASS")
        return True
    finally:
        env.teardown()


def test_synchronous_observe_is_free():
    """Repeated observe calls in synchronous mode must not advance world state."""
    print("test_synchronous_observe_is_free ... ", end="", flush=True)

    zero = _run_observe_then_noop(0)
    many = _run_observe_then_noop(10)

    assert zero["before"] == many["before"], (
        "world state drifted before the real action after repeated observe calls"
    )
    assert zero["after"] == many["after"], (
        "world state drifted after the real action when extra observe calls were inserted"
    )
    print("PASS")
    return True


def test_synthetic_splits_and_tasks():
    """Synthetic 2x2 eval and RL splits should be discoverable with metadata."""
    print("test_synthetic_splits_and_tasks ... ", end="", flush=True)

    split_names = [split.name for split in ThawEnvironment.list_splits()]
    expected = {
        "eval_continuous_no_sop",
        "eval_continuous_sop",
        "eval_synchronous_no_sop",
        "eval_synchronous_sop",
        "eval_validation_synchronous_sop",
        "eval_continuous_no_sop_60hz",
        "rl_validation_no_sop",
        "rl_validation_sop",
        "eval_validation_no_sop",
        "eval_validation_sop",
        "eval_transfer_or_standard_no_sop",
        "eval_transfer_or_standard_sop",
    }
    assert expected.issubset(split_names), f"missing synthetic splits: {expected - set(split_names)}"

    sync_task = task_module.list_tasks_for_split("eval_synchronous_sop")[0]
    sync_tasks = task_module.list_tasks_for_split("eval_synchronous_sop")
    assert len(sync_tasks) == 3, f"expected 3 seeded eval tasks: {sync_tasks}"
    assert [task["seed"] for task in sync_tasks] == [42, 123, 456], sync_tasks
    sync_task = sync_tasks[0]
    assert sync_task["condition_id"] == "D", f"wrong condition id: {sync_task}"
    assert sync_task["prompt_variant"] == "sop", f"wrong prompt variant: {sync_task}"
    assert sync_task["synchronous"] is True, f"wrong sync mode: {sync_task}"
    assert sync_task["tick_rate"] == 2, f"wrong sync tick rate: {sync_task}"

    validation_sync_tasks = task_module.list_tasks_for_split("eval_validation_synchronous_sop")
    assert len(validation_sync_tasks) == 3, f"expected 3 validation sync tasks: {validation_sync_tasks}"
    assert [task["seed"] for task in validation_sync_tasks] == [42, 123, 456], validation_sync_tasks
    validation_sync_task = validation_sync_tasks[0]
    assert validation_sync_task["condition_id"] == "validation_sync_sop", f"wrong validation sync condition id: {validation_sync_task}"
    assert validation_sync_task["config"] == "route_phased", f"wrong validation sync config: {validation_sync_task}"
    assert validation_sync_task["prompt_variant"] == "sop", f"wrong validation sync prompt variant: {validation_sync_task}"
    assert validation_sync_task["synchronous"] is True, f"wrong validation sync mode: {validation_sync_task}"
    assert validation_sync_task["tick_rate"] == 2, f"wrong validation sync tick rate: {validation_sync_task}"

    fast_clock_task = task_module.list_tasks_for_split("eval_continuous_no_sop_60hz")[0]
    assert fast_clock_task["condition_id"] == "A60", f"wrong fast-clock condition id: {fast_clock_task}"
    assert fast_clock_task["tick_rate"] == 60, f"wrong fast-clock tick rate: {fast_clock_task}"
    assert fast_clock_task["synchronous"] is False, f"wrong fast-clock mode: {fast_clock_task}"

    rl_task = task_module.list_tasks_for_split("rl_validation_no_sop")[0]
    assert rl_task["config"] == "route_phased", f"wrong RL config: {rl_task}"
    assert rl_task["condition_id"] == "rl_vanilla", f"wrong RL condition: {rl_task}"
    assert rl_task["tick_rate"] == 2, f"wrong RL tick rate: {rl_task}"

    validation_eval_tasks = task_module.list_tasks_for_split("eval_validation_no_sop")
    assert len(validation_eval_tasks) == 5, f"expected 5 validation eval tasks: {validation_eval_tasks}"
    assert [task["seed"] for task in validation_eval_tasks] == [42, 123, 456, 789, 1337], validation_eval_tasks
    assert validation_eval_tasks[0]["config"] == "route_phased", f"wrong validation eval config: {validation_eval_tasks[0]}"

    transfer_tasks = task_module.list_tasks_for_split("eval_transfer_or_standard_sop")
    assert len(transfer_tasks) == 3, f"expected 3 transfer tasks: {transfer_tasks}"
    assert transfer_tasks[0]["prompt_variant"] == "sop", f"wrong transfer prompt: {transfer_tasks[0]}"
    assert transfer_tasks[0]["config"] == "route_interconnected", f"wrong transfer config: {transfer_tasks[0]}"
    print("PASS")
    return True


def test_terminal_reward():
    """Linear in survival fraction, negative below 1/4 of max_ticks.

    formula: (survival_frac - 0.25) * 10
    Outcome label, efficiencies, and extraction_completion are ignored.
    """
    print("test_terminal_reward ... ", end="", flush=True)

    cases = [
        # (description, score, max_ticks, expected)
        ("win@full",    {"outcome": "win",  "survival_ticks": 1000}, 1000,  7.5),
        ("loss@50%",    {"outcome": "loss", "survival_ticks":  500}, 1000,  2.5),
        ("loss@25%",    {"outcome": "loss", "survival_ticks":  250}, 1000,  0.0),
        ("loss@10%",    {"outcome": "loss", "survival_ticks":  100}, 1000, -1.5),
        ("loss@0%",     {"outcome": "loss", "survival_ticks":    0}, 1000, -2.5),
        ("timeout@50%", {"outcome": "timeout", "survival_ticks": 500}, 1000, 2.5),
        # No max_ticks: defensive zero (no shaping signal available)
        ("nomax",       {"outcome": "win", "survival_ticks": 100},   None,  0.0),
        # Extra kwargs (e.g. completion_bonus from older callers) are ignored
        # via **_; ensure the function still accepts them without raising.
    ]
    for label, score, max_ticks, expected in cases:
        kwargs = {} if max_ticks is None else {"max_ticks": max_ticks}
        r = compute_terminal_reward(score, **kwargs)
        assert abs(r - expected) < 1e-6, f"{label} -> {r}, want {expected}"
        print(f"{label}={r:+.2f}", end=" ", flush=True)

    # Backward-compat: completion_bonus kwarg from older callers must be silently ignored.
    r = compute_terminal_reward({"survival_ticks": 1000}, max_ticks=1000, completion_bonus=99.0)
    assert abs(r - 7.5) < 1e-6, f"completion_bonus should be ignored: {r}"
    print("compat_kwarg_ignored", end=" ", flush=True)

    print("PASS")
    return True


# ---------------------------------------------------------------------------
# Step reward tests (inventory + buffer diff detection)
# ---------------------------------------------------------------------------

def _agent_obs(inventory, base_status=None, last_action_outcome=None):
    """Build a minimal observation dict for one agent."""
    return {
        "self_state": {"inventory": inventory},
        "base_status": base_status or {},
        "last_action_outcome": last_action_outcome,
    }


def _slot(item_type, quantity=10, quality=1.0):
    return {"item_type": item_type, "quantity": quantity, "quality": quality}


def _bs(thermal=0.0, power=0.0, biofilter=0.0, max_buf=100.0):
    return {
        "thermal":   {"buffer": thermal,   "buffer_max": max_buf},
        "power":     {"buffer": power,     "buffer_max": max_buf},
        "biofilter": {"buffer": biofilter, "buffer_max": max_buf},
    }


def test_step_reward_gather_credits_GATHER_REWARD():
    print("test_step_reward_gather ... ", end="", flush=True)
    from reward import GATHER_REWARD
    prev = {0: _agent_obs([None, None, None, None])}
    curr = {0: _agent_obs([_slot("GeothermalOre", 10), None, None, None])}
    r = compute_step_reward(prev, curr)
    assert abs(r - GATHER_REWARD) < 1e-9, f"gather reward: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_process_credits_PROCESS_REWARD():
    print("test_step_reward_process ... ", end="", flush=True)
    from reward import PROCESS_REWARD
    prev = {0: _agent_obs([_slot("GeothermalOre", 10), None, None, None])}
    curr = {0: _agent_obs([_slot("HeatCell", 8), None, None, None])}
    r = compute_step_reward(prev, curr)
    assert abs(r - PROCESS_REWARD) < 1e-9, f"process reward: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_deposit_full_credits_DEPOSIT_REWARD():
    print("test_step_reward_deposit_full ... ", end="", flush=True)
    from reward import DEPOSIT_REWARD
    # Buffer goes 50 -> 60, intended quantity 10. Fully landed.
    prev = {0: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=50.0))}
    curr = {0: _agent_obs([None, None, None, None],                    _bs(thermal=60.0))}
    r = compute_step_reward(prev, curr)
    assert abs(r - DEPOSIT_REWARD) < 1e-9, f"deposit full reward: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_deposit_partial_overflow_credits_proportional():
    print("test_step_reward_deposit_partial_overflow ... ", end="", flush=True)
    from reward import DEPOSIT_REWARD
    # Buffer 95 -> 100 (capped). Intended 10, landed 5 -> 50% reward.
    prev = {0: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=95.0))}
    curr = {0: _agent_obs([None, None, None, None],                    _bs(thermal=100.0))}
    r = compute_step_reward(prev, curr)
    assert abs(r - DEPOSIT_REWARD * 0.5) < 1e-9, f"deposit partial: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_deposit_into_full_buffer_credits_zero():
    print("test_step_reward_deposit_into_full ... ", end="", flush=True)
    # Buffer 100 -> 100 (already full). Inventory still cleared by sim.
    prev = {0: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=100.0))}
    curr = {0: _agent_obs([None, None, None, None],                    _bs(thermal=100.0))}
    r = compute_step_reward(prev, curr)
    assert abs(r - 0.0) < 1e-9, f"full-buffer deposit: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_action_failure_credits_negative():
    print("test_step_reward_action_failure ... ", end="", flush=True)
    from reward import ACTION_FAILURE_PENALTY
    fail_lao = {"action_executed": {"action_type": "gather"}, "result": "failed_precondition"}
    prev = {0: _agent_obs([None, None, None, None])}
    curr = {0: _agent_obs([None, None, None, None], last_action_outcome=fail_lao)}
    r = compute_step_reward(prev, curr)
    assert abs(r - ACTION_FAILURE_PENALTY) < 1e-9, f"failure penalty: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_observe_only_credits_zero():
    print("test_step_reward_observe_only ... ", end="", flush=True)
    # No inventory change, no failed action -> zero reward.
    obs_lao = {"action_executed": {"action_type": "noop"}, "result": "success"}
    prev = {0: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=50.0))}
    curr = {0: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=50.0),
                          last_action_outcome=obs_lao)}
    r = compute_step_reward(prev, curr)
    assert abs(r - 0.0) < 1e-9, f"observe-only: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_first_step_no_prev_credits_zero():
    print("test_step_reward_first_step ... ", end="", flush=True)
    curr = {0: _agent_obs([_slot("GeothermalOre", 10), None, None, None])}
    r = compute_step_reward(None, curr)
    assert r == 0.0, f"first step: {r}"
    print("PASS")
    return True


def test_step_reward_full_cycle_sums_correctly():
    print("test_step_reward_full_cycle ... ", end="", flush=True)
    from reward import GATHER_REWARD, DEPOSIT_REWARD
    # Two agents in the same window: agent 0 gathers, agent 1 deposits.
    # base_status is the global outpost state, shared across agents in
    # production -- mirror that here on both agents.
    prev = {
        0: _agent_obs([None, None, None, None],                    _bs(thermal=50.0)),
        1: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=50.0)),
    }
    curr = {
        0: _agent_obs([_slot("CryoCrystal", 10), None, None, None], _bs(thermal=60.0)),
        1: _agent_obs([None, None, None, None],                      _bs(thermal=60.0)),
    }
    r = compute_step_reward(prev, curr)
    expected = GATHER_REWARD + DEPOSIT_REWARD
    assert abs(r - expected) < 1e-9, f"full cycle: {r}, want {expected}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_multi_agent_deposit_overflow_distributes_credit():
    """Two agents depositing into the same near-full buffer (across consecutive
    ticks within one observation window) split the credit so the team total
    matches the actual buffer contribution, not 2x of it."""
    print("test_step_reward_multi_agent_deposit_overflow ... ", end="", flush=True)
    from reward import DEPOSIT_REWARD
    # Both agents deposit 10 HeatCell. Buffer 95 -> 100 (5 landed, 15 wasted).
    # Total intended = 20, team_landed = 5, fraction = 0.25.
    # Each contributing deposit earns DEPOSIT_REWARD * 0.25 = 0.075.
    # Total = 0.15 (matches a solo deposit of 10 into 95 -> 100).
    prev = {
        0: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=95.0)),
        1: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=95.0)),
    }
    curr = {
        0: _agent_obs([None, None, None, None], _bs(thermal=100.0)),
        1: _agent_obs([None, None, None, None], _bs(thermal=100.0)),
    }
    r = compute_step_reward(prev, curr)
    expected = DEPOSIT_REWARD * 0.25 * 2
    assert abs(r - expected) < 1e-9, f"multi-agent overflow: {r} want {expected}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_multi_agent_deposit_no_overflow_credits_full_for_each():
    """Two agents both depositing fully into a not-near-full buffer each get
    their own full DEPOSIT_REWARD."""
    print("test_step_reward_multi_agent_deposit_no_overflow ... ", end="", flush=True)
    from reward import DEPOSIT_REWARD
    # Both deposit 10. Buffer 50 -> 70 (no overflow).
    prev = {
        0: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=50.0)),
        1: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=50.0)),
    }
    curr = {
        0: _agent_obs([None, None, None, None], _bs(thermal=70.0)),
        1: _agent_obs([None, None, None, None], _bs(thermal=70.0)),
    }
    r = compute_step_reward(prev, curr)
    expected = DEPOSIT_REWARD * 2
    assert abs(r - expected) < 1e-9, f"multi-agent no-overflow: {r} want {expected}"
    print(f"r={r:.3f} PASS")
    return True


def test_visible_routes_renders_terrain_deltas():
    """_format_visible_routes surfaces only blocked routes and terrain shifts."""
    print("test_visible_routes_renders_terrain_deltas ... ", end="", flush=True)

    from observation import _format_visible_routes

    episode_info = {
        "routes": [
            {"route_id": 0, "zone_a": 0, "zone_b": 1, "initial_terrain": "frozen"},
            {"route_id": 1, "zone_a": 0, "zone_b": 2, "initial_terrain": "frozen"},
            {"route_id": 2, "zone_a": 1, "zone_b": 2, "initial_terrain": "frozen"},
            {"route_id": 3, "zone_a": 0, "zone_b": 3, "initial_terrain": "frozen"},
        ],
    }

    def vr(rid, terrain="frozen", traversable=True):
        return {"route_id": rid, "terrain": terrain, "traversable": traversable}

    # 1. Empty visible_routes -> None.
    assert _format_visible_routes([], episode_info) is None

    # 2. All passable, terrain matches baseline -> None (block omitted).
    assert _format_visible_routes(
        [vr(0), vr(1), vr(2), vr(3)], episode_info,
    ) is None

    # 3. One BLOCKED, terrain unchanged.
    out = _format_visible_routes(
        [vr(0), vr(1), vr(2, traversable=False), vr(3)], episode_info,
    )
    assert out == "  Routes: R2=BLOCKED", repr(out)

    # 4. One BLOCKED with terrain shift (e.g. flooded).
    out = _format_visible_routes(
        [vr(0), vr(1), vr(2, terrain="flooded", traversable=False), vr(3)],
        episode_info,
    )
    assert out == "  Routes: R2=BLOCKED(flooded)", repr(out)

    # 5. Passable route with terrain shift (e.g. thaw event without blocking).
    out = _format_visible_routes(
        [vr(0), vr(1), vr(2), vr(3, terrain="thawed")], episode_info,
    )
    assert out == "  Routes: R3=thawed(was frozen)", repr(out)

    # 6. Multiple deltas of mixed kinds, sorted by route_id.
    out = _format_visible_routes(
        [
            vr(0),
            vr(1, terrain="thawed"),                       # passable terrain shift
            vr(2, terrain="flooded", traversable=False),   # blocked + shift
            vr(3, traversable=False),                      # blocked, no shift
        ],
        episode_info,
    )
    assert out == "  Routes: R1=thawed(was frozen) R2=BLOCKED(flooded) R3=BLOCKED", repr(out)

    # 7. Missing initial_terrain in episode_info baseline -> no shift surfaced
    #    even when current terrain differs (we can't know what the baseline was).
    sparse_episode_info = {
        "routes": [{"route_id": 0, "zone_a": 0, "zone_b": 1}],  # no initial_terrain
    }
    assert _format_visible_routes(
        [vr(0, terrain="thawed")], sparse_episode_info,
    ) is None

    print("PASS")
    return True


def test_format_location_on_route_drops_reissue_warning():
    """On-route _format_location should not emit the legacy 'Reissue Move' warning."""
    print("test_format_location_on_route_drops_reissue_warning ... ", end="", flush=True)

    from observation import _format_location

    episode_info = {
        "routes": [
            {"route_id": 0, "zone_a": 0, "zone_b": 1, "initial_terrain": "frozen"},
            {"route_id": 1, "zone_a": 1, "zone_b": 2, "initial_terrain": "frozen"},
        ],
    }
    # Agent on R0 heading from Z0 toward Z1 -- current_zone is the most
    # recently-left endpoint.
    ss = {
        "current_zone": 0,
        "location": {"kind": "on_route", "route_id": 0, "progress": 0.4},
    }
    line, note = _format_location(ss, episode_info)
    assert "ON ROUTE R0" in line, line
    assert "progress 40%" in line, line
    assert "Heading to Z1" in (note or ""), note
    assert "Reissue Move" not in (note or ""), note
    assert "(or Z0)" not in (note or ""), note

    # When commanded_target_zone differs from heading, surface the original.
    line, note = _format_location(ss, episode_info, commanded_target_zone=2)
    assert "originally commanded toward Z2" in (note or ""), note
    assert "auto-pathfinding" in (note or ""), note

    # When commanded_target_zone matches, no original-toward annotation.
    line, note = _format_location(ss, episode_info, commanded_target_zone=1)
    assert "originally commanded toward" not in (note or ""), note

    # In-zone agent: no parenthetical, no note.
    ss_inzone = {"location": {"kind": "in_zone", "zone_id": 3}}
    line, note = _format_location(ss_inzone, episode_info)
    assert line == "  Location: IN ZONE Z3", line
    assert note is None
    print("PASS")
    return True


def test_format_observation_on_route_drops_zone_field():
    """An on-route agent's Position line should not show a (stale) Zone field."""
    print("test_format_observation_on_route_drops_zone_field ... ", end="", flush=True)

    from observation import format_observation

    episode_info = {
        "agent_count": 1,
        "outpost": {"position": {"x": 0.0, "y": 0.0}},
        "routes": [
            {"route_id": 0, "zone_a": 0, "zone_b": 1, "initial_terrain": "frozen"},
        ],
        "zones": [
            {"zone_id": 0, "position": {"x": 0.0, "y": 0.0}},
            {"zone_id": 1, "position": {"x": 100.0, "y": 0.0}},
        ],
    }
    obs = {
        "tick": 42,
        "sim_time": 21.0,
        "self_state": {
            "position": {"x": 30.0, "y": 0.0},
            "energy": 80.0,
            "max_energy": 100.0,
            "current_zone": 0,
            "zone_terrain": "frozen",
            "zone_thaw_level": 0.1,
            "location": {"kind": "on_route", "route_id": 0, "progress": 0.3},
            "inventory": [],
            "corruption_phase": "clean",
            "biosphere_exposure": 0.0,
        },
        "available_actions": {"can_move": True},
        "base_status": {
            "integrity": 100,
            "thermal": {"buffer": 50, "buffer_max": 100, "health": 100, "operational": True},
            "power": {"buffer": 50, "buffer_max": 100, "health": 100, "operational": True},
            "biofilter": {"buffer": 50, "buffer_max": 100, "health": 100, "operational": True},
        },
    }
    text = format_observation(0, obs, {0: obs}, episode_info)
    # Position line for on-route agents drops the Zone (terrain, thaw=...) chunk.
    pos_line = next(line for line in text.splitlines() if line.strip().startswith("Position ("))
    assert "Zone" not in pos_line, pos_line
    assert "Energy 80/100" in pos_line, pos_line
    # LOCATION still rendered with Heading note.
    assert "ON ROUTE R0" in text, text
    assert "Heading to Z1" in text, text
    print("PASS")
    return True


def test_initial_prompt_suppresses_tick_compression_callout_when_tc1():
    """When tick_compression == 1.0, per-tick scaling callouts must be omitted."""
    print("test_initial_prompt_suppresses_tick_compression_callout_when_tc1 ... ", end="", flush=True)

    from observation import format_initial_prompt

    episode_info = {
        "mode": "endurance",
        "agent_count": 1,
        "max_ticks": 1000,
        "outpost": {"position": {"x": 0.0, "y": 0.0}},
        "zones": [{"zone_id": 0, "position": {"x": 0.0, "y": 0.0}}],
        "routes": [],
        "params": {
            "movement_speed": 0.5,
            "base_move_cost": 0.1,
            "tick_compression": 1.0,
            "gather_duration": 15,
            "process_duration": 30,
        },
    }
    obs = {
        "tick": 0, "sim_time": 0.0,
        "self_state": {
            "position": {"x": 0.0, "y": 0.0}, "energy": 100.0, "max_energy": 100.0,
            "current_zone": 0, "zone_terrain": "frozen", "zone_thaw_level": 0.0,
            "location": {"kind": "in_zone", "zone_id": 0}, "inventory": [],
            "corruption_phase": "clean", "biosphere_exposure": 0.0,
        },
        "available_actions": {"can_move": True},
        "base_status": {
            "integrity": 100,
            "thermal": {"buffer": 100, "buffer_max": 100, "health": 100, "operational": True},
            "power": {"buffer": 100, "buffer_max": 100, "health": 100, "operational": True},
            "biofilter": {"buffer": 100, "buffer_max": 100, "health": 100, "operational": True},
        },
    }
    prompt = format_initial_prompt({0: obs}, episode_info)
    assert "Per-tick rates are scaled by tick_compression" not in prompt, prompt
    assert "Tick compression:" not in prompt, prompt
    # Extraction-mode trailer is gone universally.
    assert "extraction depot before the deadline" not in prompt, prompt
    print("PASS")
    return True


def test_format_observation_renders_recent_commands_and_verbose_base():
    """RECENT COMMANDS block + verbose BASE format should be present."""
    print("test_format_observation_renders_recent_commands_and_verbose_base ... ", end="", flush=True)

    from observation import format_observation

    episode_info = {
        "agent_count": 1,
        "outpost": {"position": {"x": 0.0, "y": 0.0}},
        "zones": [{"zone_id": 0, "position": {"x": 0.0, "y": 0.0}}],
        "routes": [],
    }
    obs = {
        "tick": 100,
        "sim_time": 50.0,
        "self_state": {
            "position": {"x": 0.0, "y": 0.0},
            "energy": 75.0,
            "max_energy": 100.0,
            "current_zone": 0,
            "zone_terrain": "frozen",
            "zone_thaw_level": 0.0,
            "location": {"kind": "in_zone", "zone_id": 0},
            "inventory": [],
            "corruption_phase": "clean",
            "biosphere_exposure": 0.0,
        },
        "available_actions": {"can_move": True},
        "base_status": {
            "integrity": 0,
            "thermal": {"buffer": 0, "buffer_max": 100, "health": 99, "operational": False},
            "power": {"buffer": 0, "buffer_max": 100, "health": 69, "operational": False},
            "biofilter": {"buffer": 11, "buffer_max": 100, "health": 100, "operational": True},
        },
    }
    recent = [
        (95, 0, "move_to(target_zone=1)"),
        (97, 1, "gather(GeothermalOre)"),
        (99, 0, "deposit(target=0, slot=2)"),
    ]
    text = format_observation(
        0, obs, {0: obs}, episode_info,
        recent_commands=recent,
    )
    # Verbose BASE: integrity= with cascade label, per-subsystem buf=/health=
    # and OFFLINE consequence text.
    assert "BASE: integrity=0 (cascade)" in text, text
    assert "Thermal: buf=0/100 (critical), health=99/100, OFFLINE (regen at 25%)" in text, text
    assert "Power: buf=0/100 (critical), health=69/100, OFFLINE (process 2x slower)" in text, text
    assert "Biofilter: buf=11/100 (critical), health=100/100, online" in text, text
    # RECENT COMMANDS block in tick-prefixed compact form.
    assert "RECENT COMMANDS:" in text, text
    assert "[t=   95] a0 move_to(target_zone=1)" in text, text
    assert "[t=   97] a1 gather(GeothermalOre)" in text, text
    assert "[t=   99] a0 deposit(target=0, slot=2)" in text, text
    # Empty recent_commands -> no block.
    text_empty = format_observation(0, obs, {0: obs}, episode_info)
    assert "RECENT COMMANDS:" not in text_empty, text_empty
    print("PASS")
    return True


def test_gather_by_resource_type_resolves_or_rejects():
    """gather() should accept resource_type as an alias and resolve from current zone's nodes."""
    print("test_gather_by_resource_type_resolves_or_rejects ... ", end="", flush=True)

    env = ThawEnvironment(task_spec={
        "config": "route_interconnected",
        "tick_rate": 10,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        # Drive agent 0 to a zone with a gatherable node -- reuse the helper
        # from the existing synchronous test.
        target_x, target_y = _first_zone_target(env)
        env._execute_action_sync(0, {"Move": {"target": {"x": target_x, "y": target_y}}})

        latest = env.bridge.get_latest_observation(0) or {}
        targets = ((latest.get("available_actions") or {}).get("can_gather") or [])
        assert targets, f"expected gather targets after move: {latest}"
        rtype = targets[0]["resource_type"]
        expected_node = min(
            t["node_id"] for t in targets
            if str(t.get("resource_type", "")).lower() == rtype.lower()
        )

        # resource_type alias resolves to the lowest matching node_id.
        result = asyncio.run(env.gather(GatherParams(agent_id=0, resource_type=rtype)))
        text = result.blocks[0].text
        assert "Gather dispatched" in text, text
        assert f"node_{expected_node}" in text, text
        assert (result.metadata or {}).get("action_type") == "gather", result.metadata

        # XOR validator: must provide exactly one of node or type.
        try:
            GatherParams(agent_id=0)
        except Exception as exc:
            assert "exactly one" in str(exc), exc
        else:
            raise AssertionError("GatherParams accepted neither field")
        try:
            GatherParams(agent_id=0, resource_node=1, resource_type="GeothermalOre")
        except Exception as exc:
            assert "exactly one" in str(exc), exc
        else:
            raise AssertionError("GatherParams accepted both fields")

        # Asking for a type that isn't in the current zone should produce a
        # clean rejection without dispatching to the sim.
        result = asyncio.run(env.gather(GatherParams(agent_id=0, resource_type="NotARealType")))
        text = result.blocks[0].text
        assert "No NotARealType node" in text, text
        assert (result.reward or 0) < 0, result.reward
        print("PASS")
        return True
    finally:
        env.teardown()


def test_move_to_dispatched_target_header():
    """move_to should prepend a 'Move dispatched: ...' header revealing target zone."""
    print("test_move_to_dispatched_target_header ... ", end="", flush=True)

    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 10,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        zones = env.episode_info.get("zones", [])
        spawn = (env.bridge.get_latest_observation(0) or {}).get("self_state", {}).get("current_zone", 0)
        target = next((z for z in zones if z.get("zone_id") != spawn), None)
        assert target is not None, "expected at least one non-spawn zone"
        target_zone = target["zone_id"]

        from openreward.server import MoveParams
        result = asyncio.run(env.move_to(MoveParams(agent_id=0, target_zone=target_zone)))
        text = result.blocks[0].text
        first_line = text.splitlines()[0]
        assert first_line.startswith(f"Move dispatched: agent 0 -> Z{target_zone}"), first_line
        assert "auto-pathfinding" in first_line, first_line
        # ETA is intentionally NOT included -- Euclidean / move_speed
        # underestimates multi-hop graph paths and the model can derive a
        # better bound from the route lengths in the prompt.
        assert "ETA" not in first_line, first_line
        # Command history records the dispatched target.
        assert any(
            entry[1] == 0 and f"target_zone={target_zone}" in entry[2]
            for entry in env._command_history
        ), env._command_history
        # In synchronous mode the move resolves before we return, and the
        # commanded-target state is cleared on arrival. (No stale "originally
        # commanded toward Z<X>" surfaces on subsequent observations.)
        assert env._commanded_target_zones.get(0) is None, env._commanded_target_zones
        print("PASS")
        return True
    finally:
        env.teardown()


def test_move_to_invalid_target_records_history():
    """move_to with a bogus target should still record what the model tried."""
    print("test_move_to_invalid_target_records_history ... ", end="", flush=True)

    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 10,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        from openreward.server import MoveParams
        # 99999 is well outside the configured zone IDs.
        result = asyncio.run(env.move_to(MoveParams(agent_id=0, target_zone=99999)))
        assert "Invalid move target" in result.blocks[0].text, result.blocks[0].text
        assert (result.reward or 0) < 0, result.reward
        # The attempted command appears in history with an "invalid" suffix.
        assert any(
            entry[1] == 0
            and "target_zone=99999" in entry[2]
            and "invalid" in entry[2]
            for entry in env._command_history
        ), env._command_history
        # And no stale commanded-target was recorded for the failed dispatch.
        assert env._commanded_target_zones.get(0) is None, env._commanded_target_zones
        print("PASS")
        return True
    finally:
        env.teardown()


def main():
    passed = 0
    failed = 0

    for test_fn in [
        test_terminal_reward,
        test_step_reward_gather_credits_GATHER_REWARD,
        test_step_reward_process_credits_PROCESS_REWARD,
        test_step_reward_deposit_full_credits_DEPOSIT_REWARD,
        test_step_reward_deposit_partial_overflow_credits_proportional,
        test_step_reward_deposit_into_full_buffer_credits_zero,
        test_step_reward_action_failure_credits_negative,
        test_step_reward_observe_only_credits_zero,
        test_step_reward_first_step_no_prev_credits_zero,
        test_step_reward_full_cycle_sums_correctly,
        test_step_reward_multi_agent_deposit_overflow_distributes_credit,
        test_step_reward_multi_agent_deposit_no_overflow_credits_full_for_each,
        test_format_location_on_route_drops_reissue_warning,
        test_format_observation_on_route_drops_zone_field,
        test_initial_prompt_suppresses_tick_compression_callout_when_tc1,
        test_format_observation_renders_recent_commands_and_verbose_base,
        test_bridge_lifecycle,
        test_manual_step_bridge,
        test_geometry_grounding_in_prompt_and_observation,
        test_synchronous_observe_is_free,
        test_synchronous_long_actions_block,
        test_continuous_long_actions_return_pending,
        test_gather_by_resource_type_resolves_or_rejects,
        test_move_to_dispatched_target_header,
        test_move_to_invalid_target_records_history,
        test_synthetic_splits_and_tasks,
        test_visible_routes_renders_terrain_deltas,
    ]:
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
