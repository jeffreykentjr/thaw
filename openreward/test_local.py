#!/usr/bin/env python3
"""Local integration test for the Thaw OpenReward bridge.

Tests the full pipeline: SimManager -> ZmqBridge -> observation formatting -> reward computation.
Does not require the openreward package to be installed.
"""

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
        # Point-zone rendering: zone center, no radius.
        assert "Z0 center=(0.0, 0.0)" in prompt, prompt
        assert " r=" not in prompt.split("Z0 center=")[1].splitlines()[0], (
            "zone radius should not be rendered under point-zones",
            prompt,
        )
        # Routes carry length and initial terrain in the static map block.
        assert "R0: Z0<->Z1" in prompt, prompt
        assert "len=" in prompt, prompt

        # The per-step observation should expose the agent's graph location.
        assert "Location: IN ZONE Z0" in obs_text, obs_text
        assert "Relative to outpost:" in obs_text, obs_text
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

    # Timeout default behavior: clamped to outcome_base["timeout"] = 0.2,
    # then multiplied by efficiency, so somewhere in [0.1, 0.2].
    timeout_score = {"outcome": "timeout", "communication_efficiency": 0.3, "energy_efficiency": 0.05}
    r = compute_terminal_reward(timeout_score)
    assert 0.05 < r <= 0.2, f"timeout default reward out of range: {r}"
    print(f"timeout={r:.3f}", end=" ", flush=True)

    # Timeout with override: returns the override value verbatim, no
    # efficiency multiplier, no [0,1] clamp. Lets us treat timeout as a win
    # for endurance training (max_ticks survival = success).
    r = compute_terminal_reward(timeout_score, timeout_is_win_reward=10.0)
    assert r == 10.0, f"timeout override should be exactly 10.0: {r}"
    print(f"timeout_override={r:.1f}", end=" ", flush=True)

    # Override does NOT affect non-timeout outcomes.
    r_win = compute_terminal_reward({"outcome": "win"}, timeout_is_win_reward=10.0)
    assert 0.0 < r_win <= 1.0, f"override leaked into win path: {r_win}"
    r_loss = compute_terminal_reward({"outcome": "loss"}, timeout_is_win_reward=10.0)
    assert r_loss == 0.0, f"override leaked into loss path: {r_loss}"

    print("PASS")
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


def main():
    passed = 0
    failed = 0

    for test_fn in [
        test_terminal_reward,
        test_bridge_lifecycle,
        test_manual_step_bridge,
        test_geometry_grounding_in_prompt_and_observation,
        test_synchronous_observe_is_free,
        test_synchronous_long_actions_block,
        test_continuous_long_actions_return_pending,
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
