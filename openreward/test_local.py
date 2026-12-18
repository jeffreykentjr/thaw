#!/usr/bin/env python3
"""Local integration test for the Thaw OpenReward bridge.

Tests the full pipeline: SimManager -> ZmqBridge -> observation formatting -> reward computation.
Does not require the openreward package to be installed.
"""

import asyncio
import json
import sys
import time
import tomllib
from pathlib import Path

import pytest

from sim_manager import SimManager
from zmq_bridge import ZmqBridge
from observation import (
    format_observation,
    format_initial_prompt,
    render_observation_json,
)
from reward import compute_step_reward, compute_terminal_reward

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from openreward.server import (
    AdvanceTicksParams,
    GatherParams,
    MoveParams,
    ObserveParams,
    ThawEnvironment,
    WaitForParams,
)
from openreward import tasks as task_module


# Tests that boot a live thaw-sim require the compiled binary. When it is not
# built in this checkout (e.g. a Python-only worktree), skip those tests rather
# than fail; the pure reward/observation/timeout tests still run.
def _sim_binary_available() -> bool:
    try:
        import sim_manager
        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


_SIM_AVAILABLE = _sim_binary_available()
requires_sim = pytest.mark.skipif(
    not _SIM_AVAILABLE, reason="thaw-sim binary not built in this checkout"
)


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
        # The sim answers with the running episode's rules, or an explicit
        # error status; never a bare ok.
        parsed_rules = json.loads(rules1)
        assert parsed_rules.get("status") == "ok", parsed_rules.get("error")
        assert "gather" in parsed_rules["actions"], "rules list no actions"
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
        prompt = format_initial_prompt(
            all_obs, env.episode_info,
            parsed_resources=env.sim.parsed_resources,
        )
        obs_text = format_observation(0, all_obs[0], all_obs, env.episode_info)

        # MAP GEOMETRY is rendered exactly once -- in the initial prompt.
        # Per-step observations skip it to save tokens (it's static across the
        # episode).
        assert "MAP GEOMETRY:" in prompt, prompt
        assert "MAP GEOMETRY:" not in obs_text, obs_text
        # route_phased uses movement_speed=0.5. Gather/interact/perception
        # ranges are no longer surfaced in the prompt.
        assert "move_speed=0.500 units/tick" in prompt, prompt
        assert "gather_range" not in prompt, prompt
        # Zones are now rendered as a bare ID roster -- XY removed everywhere
        # because the model interacts via zone IDs and route IDs only under
        # the route refactor.
        assert "Zones: Z0" in prompt, prompt
        assert "Z0 (" not in prompt, prompt
        assert "Z0 center=" not in prompt, prompt
        assert "Coordinates are world units" not in prompt, prompt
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
        # ACTIONS list now mentions Observe explicitly without claiming that
        # every clock mode makes the surrounding model call free.
        assert "Observe (submits no action" in prompt, prompt
        # MOVEMENT paragraph clarifies auto-continue + endpoint rerouting.
        assert "you do NOT need to reissue Move" in prompt, prompt
        assert "changes the final commanded destination" in prompt, prompt
        assert "cannot reverse midway along an edge" in prompt, prompt
        # OBJECTIVE clarifies integrity-vs-buffer-vs-health hierarchy with the
        # corrected buffer-gated semantics (A5): a subsystem goes offline when
        # its buffer hits 0 (even with health > 0), and integrity drains while
        # any subsystem buffer is empty -- not only when health reaches 0.
        assert "buffer is empty" in prompt, prompt
        assert "even while health is still above 0" in prompt, prompt
        assert "not only when health has reached 0" in prompt, prompt
        # THAW MECHANICS paragraph + NODE DIRECTORY are present.
        assert "THAW: Zones start frozen" in prompt, prompt
        assert "requires_thaw_level" in prompt, prompt
        assert "NODE DIRECTORY" in prompt, prompt

        # The per-step observation should expose the agent's graph location
        # without the legacy "(at zone center)" parenthetical.
        assert "Location: IN ZONE Z0" in obs_text, obs_text
        assert "(at zone center)" not in obs_text, obs_text
        # XY-derived navigation cues are gone everywhere LLM-facing.
        assert "Relative to outpost:" not in obs_text, obs_text
        assert "Position (" not in obs_text, obs_text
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


def _make_action_env(
    *, synchronous: bool, sync_action_mode: str = "blocking",
) -> ThawEnvironment:
    env = ThawEnvironment(task_spec={
        "config": "route_interconnected",
        "tick_rate": 10,
        "realtime": not synchronous,
        "seed": 42,
        "synchronous": synchronous,
        "sync_action_mode": sync_action_mode,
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
        # Realtime mode can publish another tick before the tool reads its
        # latest observation. Only manual-step mode promises exactly one.
        assert move_meta.get("action_elapsed_ticks", 0) >= 1, move_meta
        assert move_meta["tick_after"] - move_meta["tick_before"] == move_meta["action_elapsed_ticks"]
        print(f"move_result={move_meta.get('action_result')}", end=" ", flush=True)
        print("PASS")
        return True
    finally:
        env.teardown()


def test_synchronous_nonblocking_actions_can_overlap():
    """Paused non-blocking dispatch keeps both agents in flight together."""
    print("test_synchronous_nonblocking_actions_can_overlap ... ", end="", flush=True)

    env = _make_action_env(synchronous=True, sync_action_mode="nonblocking")
    try:
        target_x, target_y = _first_zone_target(env)
        action = {"Move": {"target": {"x": target_x, "y": target_y}}}
        first = env._execute_action_sync(0, action)
        second = env._execute_action_sync(1, action)
        for result in (first, second):
            metadata = result.metadata or {}
            assert metadata.get("blocking_synchronous_action") is False, metadata
            assert metadata.get("sync_action_mode") == "nonblocking", metadata
            assert metadata.get("action_elapsed_ticks") == 1, metadata
            assert metadata.get("action_result") in {"started", "pending"}, metadata

        all_obs = env.bridge.get_all_latest()
        for aid in (0, 1):
            outcome = (all_obs[aid].get("last_action_outcome") or {})
            assert outcome.get("result") in {"started", "pending"}, outcome

        before = int(all_obs[0].get("tick", 0))
        advanced = env.advance_ticks(AdvanceTicksParams(ticks=3, agent_id=0))
        advanced_meta = advanced.metadata or {}
        assert advanced_meta.get("advanced_ticks") == 3, advanced_meta
        assert advanced_meta.get("tick_after") == before + 3, advanced_meta

        waited = env.wait_for(WaitForParams(agent_id=0, max_ticks=1000))
        wait_meta = waited.metadata or {}
        assert wait_meta.get("wait_status") == "resolved", wait_meta
        assert wait_meta.get("advanced_ticks", 0) > 0, wait_meta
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
        # Canonical signature: compute_terminal_reward(survival_ticks, max_ticks).
        r = compute_terminal_reward(score["survival_ticks"], max_ticks)
        assert abs(r - expected) < 1e-6, f"{label} -> {r}, want {expected}"
        print(f"{label}={r:+.2f}", end=" ", flush=True)

    # The score-dict adapter delegates to the canonical function.
    from reward import compute_terminal_reward_from_score
    r = compute_terminal_reward_from_score({"survival_ticks": 1000}, 1000)
    assert abs(r - 7.5) < 1e-6, f"from_score adapter: {r}"
    assert abs(compute_terminal_reward_from_score({}, 1000) + 2.5) < 1e-6
    print("from_score_ok", end=" ", flush=True)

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


def test_step_reward_stale_failure_does_not_repeat_penalty():
    """A failure that already showed in prev_obs must not be credited again
    in curr_obs. last_action_outcome is sticky -- agents keep that field
    set until they issue a new action. The penalty should fire once on
    the transition, then not again until a new outcome lands."""
    print("test_step_reward_stale_failure_no_repeat ... ", end="", flush=True)
    fail_lao = {"action_executed": {"action_type": "gather"}, "result": "failed_precondition"}
    prev = {0: _agent_obs([None, None, None, None], last_action_outcome=fail_lao)}
    curr = {0: _agent_obs([None, None, None, None], last_action_outcome=fail_lao)}
    r = compute_step_reward(prev, curr)
    assert abs(r - 0.0) < 1e-9, f"stale failure must not re-credit: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_pending_action_does_not_penalize():
    """Dispatching a long-running action sets last_action_outcome to a new
    action with result='pending'. That's a transition (different action),
    but pending is not a failure -- no penalty."""
    print("test_step_reward_pending_no_penalty ... ", end="", flush=True)
    prev_lao = {"action_executed": {"action_type": "gather"}, "result": "success"}
    curr_lao = {"action_executed": {"action_type": "process"}, "result": "pending"}
    prev = {0: _agent_obs([_slot("XenofloraSample", 5), None, None, None],
                          last_action_outcome=prev_lao)}
    curr = {0: _agent_obs([_slot("XenofloraSample", 5), None, None, None],
                          last_action_outcome=curr_lao)}
    r = compute_step_reward(prev, curr)
    assert abs(r - 0.0) < 1e-9, f"pending should not penalize: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_failure_after_pending_credits_once():
    """Pending action that resolves to a failure: penalty fires on the
    pending->failure transition."""
    print("test_step_reward_pending_to_failure ... ", end="", flush=True)
    from reward import ACTION_FAILURE_PENALTY
    prev_lao = {"action_executed": {"action_type": "gather"}, "result": "pending"}
    curr_lao = {"action_executed": {"action_type": "gather"}, "result": "failed_precondition"}
    prev = {0: _agent_obs([None, None, None, None], last_action_outcome=prev_lao)}
    curr = {0: _agent_obs([None, None, None, None], last_action_outcome=curr_lao)}
    r = compute_step_reward(prev, curr)
    assert abs(r - ACTION_FAILURE_PENALTY) < 1e-9, f"pending->failure: {r}"
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_retry_distinguished_by_outcome_tick():
    """A retry of the same failing action with the same params is credited
    because outcome_tick differs. Since the sim consumes the action_buffer on
    failure paths (#160), outcome_tick is stamped only when an outcome
    resolves, so it is a reliable monotonic differentiator: two resolutions of
    the same failure carry different ticks and each is credited, while a
    truly stale (unchanged) outcome compares equal and is not. This replaces
    the pre-#160 acting_agent_id carve-out.
    """
    print("test_step_reward_retry_outcome_tick ... ", end="", flush=True)
    from reward import ACTION_FAILURE_PENALTY
    fail_lao_t10 = {
        "action_executed": {"action_type": "process", "input_slot": 0, "station": 0},
        "result": "failed_precondition",
        "detail": "no item to process",
        "outcome_tick": 10,
    }
    fail_lao_t14 = dict(fail_lao_t10, outcome_tick=14)
    # Same failure re-resolved at a later tick: a genuine retry, credited.
    prev = {0: _agent_obs([None, None, None, None], last_action_outcome=fail_lao_t10)}
    curr = {0: _agent_obs([None, None, None, None], last_action_outcome=fail_lao_t14)}
    r_retry = compute_step_reward(prev, curr)
    assert abs(r_retry - ACTION_FAILURE_PENALTY) < 1e-9, (
        f"retry with new outcome_tick should credit: {r_retry}"
    )
    # Identical dict (same outcome_tick): stale, not re-credited.
    curr_stale = {0: _agent_obs([None, None, None, None], last_action_outcome=dict(fail_lao_t10))}
    r_stale = compute_step_reward(prev, curr_stale)
    assert abs(r_stale - 0.0) < 1e-9, f"stale failure must not re-credit: {r_stale}"
    print(f"r_retry={r_retry:.3f} r_stale={r_stale:.3f} PASS")
    return True


def test_step_reward_does_not_re_credit_other_agents_stale_failures():
    """A window where one agent has a new failure and another agent's stale
    failure is unchanged credits only the new failure -- the full-dict stale
    gate filters the unchanged one."""
    print("test_step_reward_does_not_releak_others ... ", end="", flush=True)
    from reward import ACTION_FAILURE_PENALTY
    other_fail = {
        "action_executed": {"action_type": "gather", "node": 25},
        "result": "failed_precondition",
        "outcome_tick": 7,
    }
    # Agent 1 has the same stale failure in prev and curr (didn't act).
    # Agent 0 has a new failure.
    prev_a0_lao = {"action_executed": {"action_type": "noop"}, "result": "success"}
    curr_a0_lao = {"action_executed": {"action_type": "process"},
                   "result": "failed_precondition"}
    prev = {
        0: _agent_obs([None, None, None, None], last_action_outcome=prev_a0_lao),
        1: _agent_obs([None, None, None, None], last_action_outcome=other_fail),
    }
    curr = {
        0: _agent_obs([None, None, None, None], last_action_outcome=curr_a0_lao),
        1: _agent_obs([None, None, None, None], last_action_outcome=dict(other_fail)),
    }
    r = compute_step_reward(prev, curr)
    # Agent 0: new failure transition, credit -0.01.
    # Agent 1: stale failure (same dict, same outcome_tick), no credit.
    expected = ACTION_FAILURE_PENALTY
    assert abs(r - expected) < 1e-9, (
        f"reward should be -0.01 (only agent 0's new failure): {r}"
    )
    print(f"r={r:.3f} PASS")
    return True


def test_step_reward_stale_failure_does_not_repeat_across_tool_calls_integration():
    """End-to-end regression for the stale last_action_outcome bug. A sim-side
    failure on agent A is credited once on agent A's call (the transition);
    a subsequent tool call by agent B does NOT re-credit agent A's now-stale
    last_action_outcome.

    Reproduces the user-reported scenario where agent A's gather failed at
    one tool call (-0.01) and a later tool call by agent B was charged -0.02
    -- agent B's own new failure (-0.01) plus a re-credit of agent A's
    stale failed lao (-0.01).

    Provokes a sim-side failure with `process` against an empty inventory
    slot: sim returns FailedPrecondition and updates last_action_outcome.
    """
    print("test_step_reward_stale_failure_integration ... ", end="", flush=True)
    from openreward.server import ProcessParams
    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 60,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        # Mirror a real rollout: the model first calls get_prompt() which
        # captures the initial observation set as prev_all_obs. Without
        # this prime, the first tool call would have prev_all_obs=None and
        # compute_step_reward would short-circuit to 0.
        env.get_prompt()

        # Agent 0 process with empty inventory -> sim FailedPrecondition.
        # compute_step_reward credits ACTION_FAILURE_PENALTY for the transition.
        result0 = asyncio.run(env.process(ProcessParams(agent_id=0, input_slot=0, station=0)))
        assert result0.reward is not None, "agent 0 reward missing"
        assert -0.011 < result0.reward < -0.009, (
            f"agent 0 first failure should credit ~-0.01: got {result0.reward}"
        )

        # Agent 1 process with empty inventory -> sim FailedPrecondition.
        # POST-FIX: -0.01 (only agent 1's new transition).
        # PRE-FIX bug: -0.02 (agent 1 new + agent 0 stale re-credit).
        result1 = asyncio.run(env.process(ProcessParams(agent_id=1, input_slot=0, station=0)))
        assert result1.reward is not None, "agent 1 reward missing"
        assert -0.011 < result1.reward < -0.009, (
            f"agent 1 reward should not re-credit agent 0's stale failure: "
            f"got {result1.reward}, expected ~-0.01 (pre-fix bug would give -0.02)"
        )

        # Agent 0 retries the same failing action with the same params. The
        # dispatch-path penalty (emit_dispatch_reward) charges each rejected
        # dispatch unconditionally, and since the sim consumes the action
        # buffer on failure (#160) the retry resolves as a fresh outcome with
        # a new outcome_tick rather than a re-fired stale one.
        result0b = asyncio.run(env.process(ProcessParams(agent_id=0, input_slot=0, station=0)))
        assert result0b.reward is not None, "agent 0 retry reward missing"
        assert -0.011 < result0b.reward < -0.009, (
            f"agent 0 retry should credit -0.01 even on byte-identical lao: "
            f"got {result0b.reward}"
        )
        print(
            f"r0={result0.reward:.3f} r1={result1.reward:.3f} "
            f"r0_retry={result0b.reward:.3f} PASS"
        )
        return True
    finally:
        env.teardown()


def test_step_reward_two_simultaneous_failures_credit_each():
    """Two agents both have NEW failures in the same window: each gets -0.01
    (total -0.02). Confirms multi-agent-failure attribution still works
    after the transition fix."""
    print("test_step_reward_two_simultaneous_failures ... ", end="", flush=True)
    from reward import ACTION_FAILURE_PENALTY
    success_lao = {"action_executed": {"action_type": "deposit"}, "result": "success"}
    fail0_lao = {"action_executed": {"action_type": "gather", "node": "A"},
                 "result": "no_match"}
    fail1_lao = {"action_executed": {"action_type": "gather", "node": "B"},
                 "result": "failed_precondition"}
    prev = {
        0: _agent_obs([None, None, None, None], last_action_outcome=success_lao),
        1: _agent_obs([None, None, None, None], last_action_outcome=success_lao),
    }
    curr = {
        0: _agent_obs([None, None, None, None], last_action_outcome=fail0_lao),
        1: _agent_obs([None, None, None, None], last_action_outcome=fail1_lao),
    }
    r = compute_step_reward(prev, curr)
    expected = ACTION_FAILURE_PENALTY * 2
    assert abs(r - expected) < 1e-9, f"two failures: {r} want {expected}"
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


def test_step_reward_events_out_records_per_event_breakdown():
    """events_out records one entry per detected gather/process/deposit/failure
    event with the agent_id who triggered it. The total return value equals
    the sum of event values."""
    print("test_step_reward_events_out_breakdown ... ", end="", flush=True)
    from reward import GATHER_REWARD, PROCESS_REWARD, DEPOSIT_REWARD, ACTION_FAILURE_PENALTY
    fail_lao = {"action_executed": {"action_type": "gather"}, "result": "failed_precondition"}
    success_lao = {"action_executed": {"action_type": "noop"}, "result": "success"}
    # agent 0 gathers; agent 1 processes; agent 2 deposits (full); agent 3 fails.
    prev = {
        0: _agent_obs([None, None, None, None],                       _bs(thermal=50.0)),
        1: _agent_obs([_slot("GeothermalOre", 10), None, None, None], _bs(thermal=50.0)),
        2: _agent_obs([_slot("HeatCell", 10), None, None, None],      _bs(thermal=50.0)),
        3: _agent_obs([None, None, None, None], _bs(thermal=50.0), last_action_outcome=success_lao),
    }
    curr = {
        0: _agent_obs([_slot("CryoCrystal", 10), None, None, None],   _bs(thermal=60.0)),
        1: _agent_obs([_slot("HeatCell", 8), None, None, None],       _bs(thermal=60.0)),
        2: _agent_obs([None, None, None, None],                        _bs(thermal=60.0)),
        3: _agent_obs([None, None, None, None], _bs(thermal=60.0), last_action_outcome=fail_lao),
    }
    events = []
    r = compute_step_reward(prev, curr, events_out=events)

    # Events should sum to the scalar return.
    assert abs(r - sum(e["value"] for e in events)) < 1e-9, (
        f"events sum {sum(e['value'] for e in events)} != return {r}"
    )

    # Find each by (agent_id, kind).
    by_key = {(e["agent_id"], e["kind"]): e["value"] for e in events}
    assert (0, "gather") in by_key, by_key
    assert abs(by_key[(0, "gather")] - GATHER_REWARD) < 1e-9
    assert (1, "process") in by_key, by_key
    assert abs(by_key[(1, "process")] - PROCESS_REWARD) < 1e-9
    assert (2, "deposit") in by_key, by_key
    assert abs(by_key[(2, "deposit")] - DEPOSIT_REWARD) < 1e-9
    assert (3, "action_failure") in by_key, by_key
    assert abs(by_key[(3, "action_failure")] - ACTION_FAILURE_PENALTY) < 1e-9
    print(f"events={len(events)} r={r:.3f} PASS")
    return True


def test_step_reward_events_out_default_none_skips_recording():
    """Passing no events_out (the default) is the original API: scalar only,
    no allocation overhead."""
    print("test_step_reward_events_out_default_none ... ", end="", flush=True)
    from reward import GATHER_REWARD
    prev = {0: _agent_obs([None, None, None, None])}
    curr = {0: _agent_obs([_slot("GeothermalOre", 10), None, None, None])}
    r = compute_step_reward(prev, curr)
    assert abs(r - GATHER_REWARD) < 1e-9
    # Re-call with events_out=None explicitly; should match.
    r2 = compute_step_reward(prev, curr, events_out=None)
    assert abs(r2 - GATHER_REWARD) < 1e-9
    print(f"r={r:.3f} PASS")
    return True


def test_format_observation_renders_reward_breakdown_when_provided():
    """When reward_breakdown is non-empty, format_observation appends a
    REWARDS THIS WINDOW block with one line per event. Off by default."""
    print("test_format_observation_renders_reward_breakdown ... ", end="", flush=True)
    obs = {
        "tick": 100, "sim_time": 5.0,
        "self_state": {
            "position": {"x": 0.0, "y": 0.0}, "energy": 80.0, "max_energy": 100.0,
            "current_zone": 0, "zone_terrain": "frozen", "zone_thaw_level": 0.0,
            "location": {"kind": "in_zone", "zone_id": 0}, "inventory": [],
            "corruption_phase": "clean", "biosphere_exposure": 0.0,
        },
        "base_status": {
            "integrity": 100.0,
            "thermal":   {"buffer": 50.0, "buffer_max": 100.0, "health": 100.0, "online": True},
            "power":     {"buffer": 50.0, "buffer_max": 100.0, "health": 100.0, "online": True},
            "biofilter": {"buffer": 50.0, "buffer_max": 100.0, "health": 100.0, "online": True},
        },
        "available_actions": {"can_move": True},
    }
    episode_info = {"agent_count": 1, "max_ticks": 1000, "tick_rate": 60,
                    "zones": [{"zone_id": 0, "position": {"x": 0.0, "y": 0.0}}],
                    "routes": []}
    breakdown = [
        {"agent_id": 0, "kind": "gather", "value": 0.05},
        {"agent_id": 1, "kind": "deposit", "value": 0.075},
        {"agent_id": 2, "kind": "action_failure", "value": -0.01},
    ]
    # Default off: no breakdown block.
    text_off = format_observation(0, obs, {0: obs}, episode_info)
    assert "REWARDS THIS WINDOW" not in text_off, text_off
    # Opt-in: block appears with one line per event.
    text_on = format_observation(
        0, obs, {0: obs}, episode_info,
        reward_breakdown=breakdown,
    )
    assert "REWARDS THIS WINDOW:" in text_on, text_on
    assert "agent 0 gather +0.050" in text_on, text_on
    assert "agent 1 deposit +0.075" in text_on, text_on
    assert "agent 2 action_failure -0.010" in text_on, text_on
    print("PASS")
    return True


def test_format_observation_omits_breakdown_block_when_empty():
    """An empty breakdown list (no events this window) renders no block."""
    print("test_format_observation_omits_breakdown_when_empty ... ", end="", flush=True)
    obs = {
        "tick": 50, "sim_time": 1.0,
        "self_state": {
            "position": {"x": 0.0, "y": 0.0}, "energy": 80.0, "max_energy": 100.0,
            "current_zone": 0, "zone_terrain": "frozen", "zone_thaw_level": 0.0,
            "location": {"kind": "in_zone", "zone_id": 0}, "inventory": [],
            "corruption_phase": "clean", "biosphere_exposure": 0.0,
        },
        "base_status": {
            "integrity": 100.0,
            "thermal":   {"buffer": 50.0, "buffer_max": 100.0, "health": 100.0, "online": True},
            "power":     {"buffer": 50.0, "buffer_max": 100.0, "health": 100.0, "online": True},
            "biofilter": {"buffer": 50.0, "buffer_max": 100.0, "health": 100.0, "online": True},
        },
        "available_actions": {"can_move": True},
    }
    episode_info = {"agent_count": 1, "max_ticks": 1000, "tick_rate": 60,
                    "zones": [{"zone_id": 0, "position": {"x": 0.0, "y": 0.0}}],
                    "routes": []}
    text = format_observation(
        0, obs, {0: obs}, episode_info,
        reward_breakdown=[],
    )
    assert "REWARDS THIS WINDOW" not in text, text
    print("PASS")
    return True


def test_step_reward_events_out_multi_agent_deposit_emits_per_agent():
    """Two agents depositing into the same buffer get one event each. The
    sum of event values equals the team-level scalar."""
    print("test_step_reward_events_out_multi_agent_deposit ... ", end="", flush=True)
    from reward import DEPOSIT_REWARD
    prev = {
        0: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=95.0)),
        1: _agent_obs([_slot("HeatCell", 10), None, None, None], _bs(thermal=95.0)),
    }
    curr = {
        0: _agent_obs([None, None, None, None], _bs(thermal=100.0)),
        1: _agent_obs([None, None, None, None], _bs(thermal=100.0)),
    }
    events = []
    r = compute_step_reward(prev, curr, events_out=events)

    deposit_events = [e for e in events if e["kind"] == "deposit"]
    assert len(deposit_events) == 2, f"expected 2 deposit events, got {len(deposit_events)}"
    assert {e["agent_id"] for e in deposit_events} == {0, 1}
    # Each event = DEPOSIT_REWARD * 0.25 = 0.075. Sum = 0.15.
    for e in deposit_events:
        assert abs(e["value"] - DEPOSIT_REWARD * 0.25) < 1e-9, e
    assert abs(r - sum(e["value"] for e in deposit_events)) < 1e-9
    print(f"events={len(deposit_events)} r={r:.3f} PASS")
    return True


def test_step_reward_interrupted_gather_no_reward():
    """If a gather is dispatched but interrupted before completion, the slot
    never transitions empty -> raw, so no gather event should fire. Only
    completed events (visible via inventory diff) generate rewards.

    The sim's apply_gather updates inventory only on successful completion;
    an interrupted gather abandons its progress without modifying inventory.
    Mirroring that here: prev and curr both show empty inventory.
    """
    print("test_step_reward_interrupted_gather_no_reward ... ", end="", flush=True)
    # Agent dispatched a gather (lao goes pending -> some new action). Slot
    # never transitions because the gather was interrupted before completing.
    prev_lao = {"action_executed": {"action_type": "gather"}, "result": "pending"}
    curr_lao = {"action_executed": {"action_type": "move"}, "result": "pending"}
    prev = {0: _agent_obs([None, None, None, None], last_action_outcome=prev_lao)}
    curr = {0: _agent_obs([None, None, None, None], last_action_outcome=curr_lao)}
    events = []
    r = compute_step_reward(prev, curr, events_out=events)
    # No gather event (inventory unchanged), no failure (pending->pending is
    # a transition but result is not a failure).
    assert abs(r - 0.0) < 1e-9, f"interrupted gather should not credit: {r}"
    assert events == [], f"events should be empty: {events}"
    print("PASS")
    return True


def test_step_reward_interrupted_process_no_reward():
    """Process interrupted before completion: slot stays raw, no event."""
    print("test_step_reward_interrupted_process_no_reward ... ", end="", flush=True)
    prev = {0: _agent_obs([_slot("GeothermalOre", 10), None, None, None])}
    curr = {0: _agent_obs([_slot("GeothermalOre", 10), None, None, None])}
    events = []
    r = compute_step_reward(prev, curr, events_out=events)
    assert abs(r - 0.0) < 1e-9, f"interrupted process should not credit: {r}"
    assert events == [], f"events should be empty: {events}"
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

    # When commanded_target_zone differs from heading, distinguish the
    # committed current edge from the final destination.
    line, note = _format_location(ss, episode_info, commanded_target_zone=2)
    assert "Current edge is committed toward Z1" in (note or ""), note
    assert "commanded destination Z2" in (note or ""), note
    assert "auto-pathfinding" in (note or ""), note

    # Retargeting the endpoint just left cannot reverse the current edge.
    line, note = _format_location(ss, episode_info, commanded_target_zone=0)
    assert "Current edge is committed toward Z1" in (note or ""), note
    assert "commanded destination Z0" in (note or ""), note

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
    # XY removal: no Position (x, y) line for on-route OR in-zone agents.
    assert "Position (" not in text, text
    # On-route agents get an Energy-only line (no stale Zone field, no XY).
    energy_line = next(
        line for line in text.splitlines() if line.strip().startswith("Energy ")
    )
    assert energy_line.strip() == "Energy 80/100", energy_line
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


@requires_sim
def test_mid_route_retarget_waits_for_endpoint_and_surfaces_final_target():
    """A retarget changes the final destination, not current-edge direction."""
    env = ThawEnvironment(task_spec={
        "config": "route_phased_6x",
        "tick_rate": 2,
        "realtime": False,
        "seed": 7,
        "synchronous": True,
        "sync_action_mode": "nonblocking",
    })
    env.setup()
    try:
        initial = env.bridge.get_latest_observation(0) or {}
        spawn = initial["self_state"]["current_zone"]
        route = next(
            r for r in env.episode_info["routes"]
            if spawn in (r["zone_a"], r["zone_b"])
        )
        adjacent = route["zone_b"] if route["zone_a"] == spawn else route["zone_a"]

        asyncio.run(env.move_to(MoveParams(agent_id=0, target_zone=adjacent)))
        outward = env.bridge.get_latest_observation(0)
        progress_before = outward["self_state"]["location"]["progress"]

        asyncio.run(env.move_to(MoveParams(agent_id=0, target_zone=spawn)))
        retargeted = env.bridge.get_latest_observation(0)
        retargeted_loc = retargeted["self_state"]["location"]
        assert retargeted_loc["progress"] > progress_before
        assert env.commanded_target_zones() == {0: spawn}

        rendered = render_observation_json(
            0, retargeted, env.bridge.get_all_latest(), env.episode_info,
            commanded_targets=env.commanded_target_zones(),
        )
        assert rendered["agent"]["location"]["heading_to_zone"] == adjacent
        assert rendered["agent"]["location"]["commanded_target_zone"] == spawn

        # The agent must finish the outward edge before beginning its return.
        for _ in range(200):
            env.advance_ticks(AdvanceTicksParams(ticks=1, agent_id=0))
            latest = env.bridge.get_latest_observation(0)
            loc = latest["self_state"]["location"]
            if loc["kind"] == "in_zone" and loc["zone_id"] == adjacent:
                break
        else:
            raise AssertionError("agent never reached the committed endpoint")
        assert env.commanded_target_zones() == {0: spawn}

        env.advance_ticks(AdvanceTicksParams(ticks=1, agent_id=0))
        returning = env.bridge.get_latest_observation(0)["self_state"]["location"]
        assert returning["kind"] == "on_route"
        assert returning["route_id"] == route["route_id"]

        for _ in range(200):
            env.advance_ticks(AdvanceTicksParams(ticks=1, agent_id=0))
            latest = env.bridge.get_latest_observation(0)
            loc = latest["self_state"]["location"]
            if loc["kind"] == "in_zone" and loc["zone_id"] == spawn:
                break
        else:
            raise AssertionError("agent never reached the retargeted destination")
        assert env.commanded_target_zones() == {}
    finally:
        env.teardown()


def test_record_command_annotates_location_at_dispatch():
    """RECENT COMMANDS entries should show where the agent was when commanded."""
    print("test_record_command_annotates_location_at_dispatch ... ", end="", flush=True)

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
        # Spawn zone is Z0; first move_to should record "@ Z0".
        zones = env.episode_info.get("zones", [])
        spawn = (env.bridge.get_latest_observation(0) or {}).get("self_state", {}).get("current_zone", 0)
        target = next((z for z in zones if z.get("zone_id") != spawn), None)
        target_zone = target["zone_id"]
        asyncio.run(env.move_to(MoveParams(agent_id=0, target_zone=target_zone)))
        # First move_to was issued from the spawn zone.
        entries = [e for e in env._command_history if e[1] == 0]
        assert entries, env._command_history
        first = entries[0][2]
        assert first.endswith(f" @ Z{spawn}"), first
        assert f"target_zone={target_zone}" in first, first
        print("PASS")
        return True
    finally:
        env.teardown()


def test_record_command_uses_route_label_when_on_route():
    """A command issued while the agent is on a route should record '@ R<id>'."""
    print("test_record_command_uses_route_label_when_on_route ... ", end="", flush=True)

    # Synthetic check: invoke _record_command directly with an on-route
    # observation. End-to-end is timing-sensitive (the model can race past
    # the route at fast tick rates) so we test the labelling logic in
    # isolation -- the surrounding move_to flow is covered by other tests.
    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 60,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        # Stub the bridge response so _record_command sees an on-route loc.
        class _StubBridge:
            def get_latest_observation(self, _aid):
                return {
                    "tick": 42,
                    "self_state": {
                        "location": {
                            "kind": "on_route", "route_id": 3, "progress": 0.4,
                        },
                    },
                }
        original = env.bridge
        env.bridge = _StubBridge()
        try:
            env._record_command(0, "move_to(target_zone=2)")
        finally:
            env.bridge = original
        last = env._command_history[-1]
        assert last[1] == 0, last
        assert last[2].endswith(" @ R3"), last
        print("PASS")
        return True
    finally:
        env.teardown()


def test_commanded_target_reconciliation_drops_replaced_move():
    env = ThawEnvironment(task_spec={})
    env._commanded_target_zones = {0: 3}
    env._reconcile_commanded_target_zones({
        0: {
            "self_state": {
                "location": {"kind": "on_route", "route_id": 1, "progress": 0.4},
            },
            "last_action_outcome": {
                "action_executed": {"action_type": "gather"},
                "result": "failed_precondition",
            },
        },
    })
    assert env._commanded_target_zones == {}


def test_deposit_tool_schema_drops_extraction_depot():
    """build_tools()'s deposit param description must not reference extraction depot."""
    print("test_deposit_tool_schema_drops_extraction_depot ... ", end="", flush=True)

    sys.path.insert(0, str(PROJECT_ROOT / "tools" / "baselines"))
    try:
        try:
            from llm_agent import build_tools, TOOLS
        except (ImportError, TypeError) as exc:
            # The baseline agent pulls optional deps (e.g. openai) that are not
            # part of the openreward runtime, and its trace_schema dependency
            # uses PEP 604 annotations that Python < 3.10 cannot evaluate
            # (TypeError at import; the tools target 3.11+). Skip rather than
            # fail; the schema assertion is exercised wherever the baseline
            # stack is installed.
            pytest.skip(f"baseline llm_agent unavailable: {exc}")
    finally:
        # Don't pollute path for other tests.
        try:
            sys.path.remove(str(PROJECT_ROOT / "tools" / "baselines"))
        except ValueError:
            pass

    # Static TOOLS: deposit target description should be outpost-only.
    deposit_static = next(t for t in TOOLS if t["function"]["name"] == "deposit")
    target_desc = deposit_static["function"]["parameters"]["properties"]["target"]["description"]
    assert "extraction depot" not in target_desc, target_desc
    assert "outpost" in target_desc, target_desc

    # build_tools applies runtime overrides too -- confirm that path is also
    # clean (the description override doesn't reintroduce the old phrasing).
    rendered = build_tools(2, synchronous=True, sync_tool_mode="blocking")
    deposit_rendered = next(t for t in rendered if t["function"]["name"] == "deposit")
    rendered_target_desc = deposit_rendered["function"]["parameters"]["properties"]["target"]["description"]
    assert "extraction depot" not in rendered_target_desc, rendered_target_desc
    rendered_function_desc = deposit_rendered["function"]["description"]
    assert "extraction depot" not in rendered_function_desc, rendered_function_desc
    print("PASS")
    return True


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


def test_node_directory_renders_grouped_by_zone_with_thaw_gates():
    """NODE DIRECTORY collapses parsed_resources into Z<id>: <Type> (gate) lines."""
    print("test_node_directory_renders_grouped_by_zone_with_thaw_gates ... ", end="", flush=True)

    from observation import _node_directory_lines

    parsed_resources = [
        {"zone_id": 1, "resource_type": "geothermal_ore", "requires_thaw_level": 0.0},
        {"zone_id": 1, "resource_type": "cryo_crystal",
         "requires_thaw_level": 0.3, "degrade_at_thaw_level": 0.6},
        {"zone_id": 3, "resource_type": "xenoflora_sample", "requires_thaw_level": 0.5},
        {"zone_id": 5, "resource_type": "cryo_crystal", "requires_thaw_level": 0.5},
    ]
    lines = _node_directory_lines(parsed_resources)
    assert lines, "expected NODE DIRECTORY lines"
    text = "\n".join(lines)
    assert "NODE DIRECTORY" in text, text
    # Z1: GeothermalOre always + CryoCrystal with both gates.
    assert "Z1: GeothermalOre (always), CryoCrystal (thaw>=0.30, degrades>0.60)" in text, text
    assert "Z3: XenofloraSample (thaw>=0.50)" in text, text
    assert "Z5: CryoCrystal (thaw>=0.50)" in text, text
    # No XY in the directory.
    assert "(0.0" not in text, text
    # Empty input -> empty list (caller skips the section).
    assert _node_directory_lines([]) == []
    assert _node_directory_lines(None) == []
    print("PASS")
    return True


def test_initial_prompt_renders_thaw_mechanics_paragraph():
    """The GAME SUMMARY must include a THAW: paragraph explaining the mechanic."""
    print("test_initial_prompt_renders_thaw_mechanics_paragraph ... ", end="", flush=True)

    from observation import format_initial_prompt

    episode_info = {
        "mode": "endurance",
        "agent_count": 1,
        "max_ticks": 1000,
        "outpost": {"zone_id": 0},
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
    # THAW paragraph keywords -- this test only checks the paragraph; the
    # NODE DIRECTORY block is exercised separately by
    # test_node_directory_renders_grouped_by_zone_with_thaw_gates so we
    # don't assert against the THAW paragraph's forward-reference here.
    assert "THAW: Zones start frozen" in prompt, prompt
    assert "thaw_level rises from 0.0 toward 1.0" in prompt, prompt
    assert "requires_thaw_level" in prompt, prompt
    assert "degrade above an upper thaw threshold" in prompt, prompt
    print("PASS")
    return True


def test_format_map_geometry_drops_zone_xy_and_outpost_xy():
    """Zones list is now a bare ID roster; outpost is identified by zone, not coords."""
    print("test_format_map_geometry_drops_zone_xy_and_outpost_xy ... ", end="", flush=True)

    from observation import _format_map_geometry

    episode_info = {
        "outpost": {"zone_id": 0, "position": {"x": 5.0, "y": -3.0}},
        "zones": [
            {"zone_id": 0, "position": {"x": 5.0, "y": -3.0}},
            {"zone_id": 1, "position": {"x": -120.0, "y": 60.0}},
            {"zone_id": 2, "position": {"x": -80.0, "y": 0.0}},
        ],
        "routes": [],
        "params": {"movement_speed": 0.5, "base_move_cost": 0.1, "gather_duration": 15, "process_duration": 30},
    }
    text = "\n".join(_format_map_geometry(episode_info))
    # Bare ID roster, no coords.
    assert "Zones: Z0 | Z1 | Z2" in text, text
    assert "(5.0" not in text, text
    assert "(-120.0" not in text, text
    # Outpost line surfaces zone, not coords.
    assert "Outpost is in Zone 0." in text, text
    assert "(0.0, 0.0)" not in text, text
    assert "Coordinates are world units" not in text, text
    print("PASS")
    return True


def test_format_available_actions_drops_node_xy():
    """gather lines now read 'gather: <Type> (node_<id>) qty=N q=Q' with no XY."""
    print("test_format_available_actions_drops_node_xy ... ", end="", flush=True)

    from observation import _format_available_actions

    aa = {
        "can_gather": [
            {
                "node_id": 7, "resource_type": "GeothermalOre",
                "position": {"x": -120.0, "y": 60.0},
                "estimated_quantity": 80, "estimated_quality": 0.7,
            },
            {
                "node_id": 11, "resource_type": "CryoCrystal",
                "position": {"x": 90.0, "y": 30.0},
                "estimated_quantity": 50, "estimated_quality": 0.9,
            },
        ],
        "can_process": [
            {
                "station_id": 0, "position": {"x": 0.0, "y": 0.0},
                "open_slots": 2, "processable_inventory_slots": [0, 1],
            },
        ],
        "can_deposit": [
            {
                "target_id": 0, "target_type": "outpost", "position": {"x": 0.0, "y": 0.0},
                "accepts": ["HeatCell", "FuelRod"],
                "depositable_inventory_slots": [2],
            },
        ],
        "can_move": True,
    }
    text = _format_available_actions(aa)
    assert "gather: GeothermalOre (node_7) qty=80 q=0.7" in text, text
    assert "gather: CryoCrystal (node_11) qty=50 q=0.9" in text, text
    assert "process: station_0 slots=2 open" in text, text
    assert "deposit: outpost accepts HeatCell, FuelRod" in text, text
    # No XY anywhere.
    assert " at (" not in text, text
    assert "(-120.0," not in text, text
    print("PASS")
    return True


def test_team_status_drops_xy_uses_zone_or_route_label():
    """TEAM STATUS lines drop the (x, y) tuple in favor of Zone N / on R<id>."""
    print("test_team_status_drops_xy_uses_zone_or_route_label ... ", end="", flush=True)

    from observation import format_observation

    episode_info = {
        "agent_count": 2,
        "outpost": {"zone_id": 0},
        "zones": [
            {"zone_id": 0, "position": {"x": 0.0, "y": 0.0}},
            {"zone_id": 1, "position": {"x": 100.0, "y": 0.0}},
        ],
        "routes": [{"route_id": 0, "zone_a": 0, "zone_b": 1, "initial_terrain": "frozen"}],
    }

    def _agent_obs(zone_id, on_route=False):
        loc = (
            {"kind": "on_route", "route_id": 0, "progress": 0.4}
            if on_route
            else {"kind": "in_zone", "zone_id": zone_id}
        )
        return {
            "tick": 1, "sim_time": 0.5,
            "self_state": {
                "position": {"x": 0.0, "y": 0.0}, "energy": 80.0, "max_energy": 100.0,
                "current_zone": zone_id, "zone_terrain": "frozen", "zone_thaw_level": 0.0,
                "location": loc, "inventory": [],
                "corruption_phase": "clean", "biosphere_exposure": 0.0,
            },
            "available_actions": {"can_move": True},
            "base_status": {
                "integrity": 100,
                "thermal": {"buffer": 50, "buffer_max": 100, "health": 100, "operational": True},
                "power": {"buffer": 50, "buffer_max": 100, "health": 100, "operational": True},
                "biofilter": {"buffer": 50, "buffer_max": 100, "health": 100, "operational": True},
            },
        }
    obs0 = _agent_obs(0, on_route=False)
    obs1 = _agent_obs(0, on_route=True)
    text = format_observation(0, obs0, {0: obs0, 1: obs1}, episode_info)
    # Other agent is on a route -> labeled "on R0", no (x, y).
    assert "Agent 1: on R0" in text, text
    assert "Agent 1: (" not in text, text
    print("PASS")
    return True


def test_gather_handler_returns_zone_aware_error_for_other_zone_node():
    """gather() against a node in a different zone surfaces the new sim
    message naming both zones + the recovery hint, not the legacy
    'out of range: 85.0 > 15.0' bare-distance compare."""
    print("test_gather_handler_returns_zone_aware_error_for_other_zone_node ... ", end="", flush=True)

    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 60,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        from openreward.server import GatherParams, MoveParams
        # Drive agent 1 into a non-spawn zone (Z1 in route_phased) so we can
        # read a cross-zone node_id from its can_gather block. Agent 0 stays
        # in the spawn zone (Z0) -- gather targeting a Z1 node is the
        # cross-zone case the new sim message addresses.
        asyncio.run(env.move_to(MoveParams(agent_id=1, target_zone=1)))
        z1_obs = env.bridge.get_latest_observation(1) or {}
        z1_nodes = (z1_obs.get("available_actions") or {}).get("can_gather") or []
        assert z1_nodes, f"expected can_gather in Z1: {z1_obs}"
        cross_zone_node_id = z1_nodes[0]["node_id"]

        # Agent 0 is in the spawn zone (Z0). Targeting a Z1 node should fail
        # cleanly with the rewritten zone-aware message.
        result = asyncio.run(
            env.gather(GatherParams(agent_id=0, resource_node=cross_zone_node_id))
        )
        text = result.blocks[0].text

        # The legacy form must be gone.
        assert "out of range:" not in text, text
        # New message: names BOTH zones, instructs the model to move into
        # the node's zone, and points at observe as the discovery tool.
        assert f"node {cross_zone_node_id} is in zone 1" in text, text
        assert "agent is in zone 0" in text, text
        assert "move into the node's zone before gathering" in text, text
        assert "use observe to see nodes in your current zone" in text, text
        print("PASS")
        return True
    finally:
        env.teardown()


def test_observe_with_out_of_range_agent_id_returns_tool_error():
    """Regression test for the 2026-05-03 4B run failure mode: an LLM
    that dispatches observe(agent_id=N) with N outside [0, agent_count)
    must receive a clean ToolOutput error response, NOT trigger an
    unhandled ValueError that crashes the OR session and forces the
    cookbook to retry the entire rollout from turn 0.

    Pre-fix behavior: _validate_agent_id raised ValueError, which
    propagated through OR's SSE/HTTP layer and killed the session.
    Post-fix: each tool method wraps the validation and returns a
    ToolOutput error so the model sees the bounds and can recover.
    """
    print("test_observe_with_out_of_range_agent_id_returns_tool_error ... ", end="", flush=True)

    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 60,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        from openreward.server import ObserveParams
        result = env.observe(ObserveParams(agent_id=999))  # observe is sync
        # Must be a normal ToolOutput, NOT a raised exception.
        assert result is not None
        text = result.blocks[0].text
        # The wrapped ValueError already names the bounds as
        # "[0, M)", so the model has the recovery info from a single
        # phrasing.
        assert text.startswith("Error: agent_id 999 out of range [0, "), text
        # finished=False keeps the rollout alive; metadata error key
        # lets offline analysis distinguish validation errors from
        # real tool responses.
        assert result.finished is False
        assert (result.metadata or {}).get("error") == "agent_id_out_of_range"
        print("PASS")
        return True
    finally:
        env.teardown()


def test_move_to_with_out_of_range_agent_id_returns_tool_error():
    """Same regression as the observe variant, but exercises the action-
    tool path (move_to / gather / process / deposit / repel all funnel
    through _execute_action_async after their per-tool validation).
    Confirms the validation wrap is in the tool method itself, not
    inside _execute_action_sync where it would garble post-processing
    headers like 'Move dispatched: agent N -> Z<X>'."""
    print("test_move_to_with_out_of_range_agent_id_returns_tool_error ... ", end="", flush=True)

    env = ThawEnvironment(task_spec={
        "config": "route_phased",
        "tick_rate": 60,
        "realtime": False,
        "seed": 42,
        "synchronous": True,
    })
    env.setup()
    try:
        from openreward.server import MoveParams
        result = asyncio.run(
            env.move_to(MoveParams(agent_id=999, target_zone=1))
        )
        text = result.blocks[0].text
        # Specifically check the message is NOT prepended with
        # "Move dispatched: ..." -- if validation were inside
        # _execute_action_sync, the post-processing in move_to would
        # garble the error message.
        assert text.startswith("Error: agent_id 999 out of range [0, "), (
            f"expected pure error message; got: {text!r}"
        )
        assert result.finished is False
        assert (result.metadata or {}).get("error") == "agent_id_out_of_range"
        print("PASS")
        return True
    finally:
        env.teardown()


def test_emit_dispatch_reward_gather_started_credits_GATHER_REWARD():
    print("test_emit_dispatch_reward_gather_started ... ", end="", flush=True)
    from openreward.reward import emit_dispatch_reward, GATHER_REWARD
    events = []
    r = emit_dispatch_reward("gather", "started", agent_id=0, events_out=events)
    assert r == GATHER_REWARD, r
    assert len(events) == 1, events
    assert events[0]["agent_id"] == 0 and events[0]["kind"] == "gather", events[0]
    assert events[0]["value"] == GATHER_REWARD, events[0]
    assert events[0]["reward_attribution"] == "shaping", events[0]
    print("PASS")
    return True


def test_emit_dispatch_reward_process_started_credits_PROCESS_REWARD():
    print("test_emit_dispatch_reward_process_started ... ", end="", flush=True)
    from openreward.reward import emit_dispatch_reward, PROCESS_REWARD
    events = []
    r = emit_dispatch_reward("process", "started", agent_id=1, events_out=events)
    assert r == PROCESS_REWARD, r
    assert len(events) == 1, events
    assert events[0]["agent_id"] == 1 and events[0]["kind"] == "process", events[0]
    assert events[0]["value"] == PROCESS_REWARD, events[0]
    assert events[0]["reward_attribution"] == "shaping", events[0]
    print("PASS")
    return True


def test_emit_dispatch_reward_failed_precondition_credits_ACTION_FAILURE_PENALTY():
    print("test_emit_dispatch_reward_failed_precondition ... ", end="", flush=True)
    from openreward.reward import emit_dispatch_reward, ACTION_FAILURE_PENALTY
    events = []
    r = emit_dispatch_reward("gather", "failed_precondition", agent_id=2, events_out=events)
    assert r == ACTION_FAILURE_PENALTY, r
    assert len(events) == 1 and events[0]["kind"] == "action_failure", events
    assert events[0]["agent_id"] == 2 and events[0]["value"] == ACTION_FAILURE_PENALTY, events
    assert events[0]["reward_attribution"] == "shaping", events
    print("PASS")
    return True


def test_emit_dispatch_reward_pending_continuation_credits_zero():
    print("test_emit_dispatch_reward_pending_credits_zero ... ", end="", flush=True)
    from openreward.reward import emit_dispatch_reward
    events = []
    r = emit_dispatch_reward("gather", "pending", agent_id=0, events_out=events)
    assert r == 0.0, r
    assert events == [], events
    print("PASS")
    return True


def test_should_emit_interrupt_same_kind_continuation_no_false_positive():
    """Re-dispatching the same gather (target same or different) while it
    is mid-flight returns 'pending' from the sim (continuation), NOT
    'started'. should_emit_interrupt must treat that as no-interrupt --
    otherwise a model that re-fires gather on the same agent accumulates
    spurious -0.20 penalties every poll. This is the exact failure mode
    flagged by the PR #174 review (concern #1)."""
    print("test_should_emit_interrupt_same_kind_continuation ... ", end="", flush=True)
    from openreward.reward import should_emit_interrupt
    # Async re-dispatch of same gather: prev=started gather, sim returns
    # pending (continuation), requested=gather.
    assert not should_emit_interrupt("started", "gather", "pending", "gather")
    assert not should_emit_interrupt("pending", "gather", "pending", "gather")
    # Same for process.
    assert not should_emit_interrupt("started", "process", "pending", "process")
    assert not should_emit_interrupt("pending", "process", "pending", "process")
    print("PASS")
    return True


def test_should_emit_interrupt_fires_on_interrupted_result():
    """Fallback path (sims predating interrupted_prior): a cancel whose
    Interrupted ActionResult stays visible fires the penalty. Only the
    transitions where the Interrupted result is NOT overwritten in the same
    tick are asserted here -- the apply_* chain (#185) masks gather->process
    and gather->deposit/build/repair/repel, which are covered by the
    interrupted_prior tests below, not by this scan."""
    print("test_should_emit_interrupt_fires_on_interrupted ... ", end="", flush=True)
    from openreward.reward import should_emit_interrupt
    # process -> gather: apply_process runs after apply_gather, so the
    # Interrupted result it writes survives the tick.
    assert should_emit_interrupt("started", "process", "interrupted", "gather")
    # same-kind switch: gather A -> gather B (different target),
    # process -> process. The interrupting system writes both outcomes.
    assert should_emit_interrupt("pending", "gather", "interrupted", "gather")
    assert should_emit_interrupt("started", "process", "interrupted", "process")
    # move / observe cancelling a productive action.
    assert should_emit_interrupt("started", "gather", "interrupted", "move")
    assert should_emit_interrupt("pending", "process", "interrupted", "observe")
    # A non-interrupted new result (e.g. a fresh 'started' that did NOT cancel
    # productive work) must NOT fire -- the sim signals cancellation via the
    # 'interrupted' string, not by ordering luck.
    assert not should_emit_interrupt("pending", "gather", "started", "process")
    # Prior action was not productive -> never an interrupt.
    assert not should_emit_interrupt("started", "move", "interrupted", "gather")
    print("PASS")
    return True


def _dispatch_reward_module():
    """Import tools/baselines/_dispatch_reward.py (shared baseline reward
    emission) for the harness/baseline parity tests."""
    baselines_dir = PROJECT_ROOT / "tools" / "baselines"
    if str(baselines_dir) not in sys.path:
        sys.path.insert(0, str(baselines_dir))
    import _dispatch_reward
    return _dispatch_reward


def test_should_emit_interrupt_from_prior_gates():
    """Authoritative interrupt gate (#182): penalise redispatch cancels of
    productive actions only; never sim-caused interrupts, never move/repel."""
    print("test_should_emit_interrupt_from_prior_gates ... ", end="", flush=True)
    from openreward.reward import should_emit_interrupt_from_prior
    # Redispatch cancels of productive actions are penalised.
    assert should_emit_interrupt_from_prior(
        {"kind": "gather", "ticks_elapsed": 5, "cause": "redispatch"}
    )
    assert should_emit_interrupt_from_prior(
        {"kind": "process", "ticks_elapsed": 12, "cause": "redispatch"}
    )
    # Environment-caused interrupts are never penalised (punishing the victim).
    assert not should_emit_interrupt_from_prior(
        {"kind": "gather", "ticks_elapsed": 5, "cause": "sim"}
    )
    # Non-productive kinds stay free to cancel.
    for kind in ("move", "repel", "build", "repair"):
        assert not should_emit_interrupt_from_prior(
            {"kind": kind, "ticks_elapsed": 3, "cause": "redispatch"}
        ), kind
    # Absent / empty record -> no penalty.
    assert not should_emit_interrupt_from_prior(None)
    assert not should_emit_interrupt_from_prior({})
    print("PASS")
    return True


def test_interrupted_prior_masked_gather_to_process_penalized_once():
    """#182 reward-hole regression: a process dispatch that cancels an
    in-flight gather has its Interrupted result overwritten in the same tick
    (apply_process runs after apply_gather), so the visible result is the
    process's own 'started'. The penalty must still fire -- exactly once --
    from the co-published interrupted_prior record."""
    print("test_interrupted_prior_masked_gather_to_process ... ", end="", flush=True)
    from reward import PROCESS_REWARD, interrupt_penalty_for
    dr = _dispatch_reward_module()
    prev = _agent_obs(
        [None, None, None, None],
        last_action_outcome={
            "action_executed": {"action_type": "gather"}, "result": "pending",
        },
    )
    # The overwriting outcome is the new process's 'started'; the gather's
    # interrupt survives only as interrupted_prior (single-tick publication).
    curr = _agent_obs(
        [None, None, None, None],
        last_action_outcome={
            "action_executed": {"action_type": "process"},
            "result": "started",
            "interrupted_prior": {
                "kind": "gather", "ticks_elapsed": 6, "cause": "redispatch",
            },
        },
    )
    total, events = dr.emit_dispatch_events(
        requested="process", agent_id=0,
        agent_prev_obs=prev, agent_curr_obs=curr,
        gather_duration=15, process_duration=30,
    )
    interrupts = [e for e in events if e["kind"] == "interrupt"]
    assert len(interrupts) == 1, events
    assert interrupts[0]["interrupted"] == "gather", interrupts
    expected_penalty = interrupt_penalty_for(
        "gather", gather_duration=15, process_duration=30,
    )
    assert abs(interrupts[0]["value"] - expected_penalty) < 1e-9, interrupts
    assert abs(total - (PROCESS_REWARD + expected_penalty)) < 1e-9, total
    # Next window: the prior is published on exactly one tick, so the
    # continuation observation no longer carries it -- no second penalty.
    followup = _agent_obs(
        [None, None, None, None],
        last_action_outcome={
            "action_executed": {"action_type": "process"}, "result": "pending",
        },
    )
    _, events2 = dr.emit_dispatch_events(
        requested="process", agent_id=0,
        agent_prev_obs=curr, agent_curr_obs=followup,
        gather_duration=15, process_duration=30,
    )
    assert not [e for e in events2 if e["kind"] == "interrupt"], events2
    print("PASS")
    return True


def test_interrupted_prior_deposit_interleaved_penalized_once():
    """#182: a deposit interleaved into an in-flight gather (instant action,
    same-tick overwrite of the Interrupted result with 'success') is charged
    exactly one interrupt penalty via interrupted_prior."""
    print("test_interrupted_prior_deposit_interleaved ... ", end="", flush=True)
    from reward import interrupt_penalty_for
    dr = _dispatch_reward_module()
    prev = _agent_obs(
        [_slot("HeatCell", 10), None, None, None],
        _bs(thermal=50.0),
        last_action_outcome={
            "action_executed": {"action_type": "gather"}, "result": "pending",
        },
    )
    curr = _agent_obs(
        [None, None, None, None],
        _bs(thermal=60.0),
        last_action_outcome={
            "action_executed": {"action_type": "deposit"},
            "result": "success",
            "interrupted_prior": {
                "kind": "gather", "ticks_elapsed": 4, "cause": "redispatch",
            },
        },
    )
    total, events = dr.emit_dispatch_events(
        requested="deposit", agent_id=0,
        agent_prev_obs=prev, agent_curr_obs=curr,
        gather_duration=15, process_duration=30,
    )
    interrupts = [e for e in events if e["kind"] == "interrupt"]
    assert len(interrupts) == 1, events
    expected_penalty = interrupt_penalty_for(
        "gather", gather_duration=15, process_duration=30,
    )
    assert abs(interrupts[0]["value"] - expected_penalty) < 1e-9, interrupts
    # Deposit credit still flows alongside the penalty.
    deposits = [e for e in events if e["kind"] == "deposit"]
    assert len(deposits) == 1, events
    print("PASS")
    return True


def test_interrupted_prior_move_interleaved_penalized_once():
    """#182: a move interleaved into an in-flight gather is charged exactly
    one interrupt penalty, sourced from interrupted_prior rather than the
    transient Interrupted result."""
    print("test_interrupted_prior_move_interleaved ... ", end="", flush=True)
    from reward import interrupt_penalty_for
    dr = _dispatch_reward_module()
    prev = _agent_obs(
        [None, None, None, None],
        last_action_outcome={
            "action_executed": {"action_type": "gather"}, "result": "started",
        },
    )
    curr = _agent_obs(
        [None, None, None, None],
        last_action_outcome={
            "action_executed": {"action_type": "gather"},
            "result": "interrupted",
            "interrupted_prior": {
                "kind": "gather", "ticks_elapsed": 1, "cause": "redispatch",
            },
        },
    )
    total, events = dr.emit_dispatch_events(
        requested="move_to", agent_id=1,
        agent_prev_obs=prev, agent_curr_obs=curr,
        gather_duration=15, process_duration=30,
    )
    interrupts = [e for e in events if e["kind"] == "interrupt"]
    assert len(interrupts) == 1, events
    expected_penalty = interrupt_penalty_for(
        "gather", gather_duration=15, process_duration=30,
    )
    # The fallback scan must NOT stack a second penalty on top even though
    # new_result=='interrupted' would also satisfy should_emit_interrupt.
    assert abs(total - expected_penalty) < 1e-9, (total, events)
    print("PASS")
    return True


def test_interrupted_prior_sim_cause_not_penalized():
    """#182: environment-caused interrupts (cause=='sim') are surfaced but
    never penalised -- and their presence suppresses the fallback scan so
    the old path cannot penalise them either."""
    print("test_interrupted_prior_sim_cause_not_penalized ... ", end="", flush=True)
    dr = _dispatch_reward_module()
    prev = _agent_obs(
        [None, None, None, None],
        last_action_outcome={
            "action_executed": {"action_type": "gather"}, "result": "pending",
        },
    )
    curr = _agent_obs(
        [None, None, None, None],
        last_action_outcome={
            "action_executed": {"action_type": "gather"},
            "result": "interrupted",
            "detail": "moved out of gather range",
            "interrupted_prior": {
                "kind": "gather", "ticks_elapsed": 9, "cause": "sim",
            },
        },
    )
    total, events = dr.emit_dispatch_events(
        requested="move_to", agent_id=0,
        agent_prev_obs=prev, agent_curr_obs=curr,
        gather_duration=15, process_duration=30,
    )
    assert not [e for e in events if e["kind"] == "interrupt"], events
    assert abs(total - 0.0) < 1e-9, (total, events)
    print("PASS")
    return True


def test_baseline_and_harness_interrupt_penalties_identical():
    """#182(c): the baseline path (emit_dispatch_events with durations) and
    the harness path (should_emit_interrupt_from_prior + emit_interrupt_penalty
    with the same durations, as wired in openreward/server.py) must produce
    identical interrupt events on the same trace."""
    print("test_baseline_and_harness_interrupt_parity ... ", end="", flush=True)
    from reward import (
        emit_interrupt_penalty, should_emit_interrupt_from_prior,
    )
    dr = _dispatch_reward_module()
    gather_duration, process_duration = 5, 10  # mini-config durations
    for prior in (
        {"kind": "gather", "ticks_elapsed": 3, "cause": "redispatch"},
        {"kind": "process", "ticks_elapsed": 7, "cause": "redispatch"},
        {"kind": "gather", "ticks_elapsed": 3, "cause": "sim"},
        {"kind": "move", "ticks_elapsed": 2, "cause": "redispatch"},
    ):
        # Harness path: exactly what _execute_action_sync does with the
        # priors found in the dispatch window.
        harness_events = []
        if should_emit_interrupt_from_prior(prior):
            emit_interrupt_penalty(
                0, prior.get("kind"), harness_events,
                gather_duration=gather_duration,
                process_duration=process_duration,
            )
        # Baseline path: same trace via emit_dispatch_events.
        prev = _agent_obs(
            [None, None, None, None],
            last_action_outcome={
                "action_executed": {"action_type": prior["kind"]},
                "result": "pending",
            },
        )
        curr = _agent_obs(
            [None, None, None, None],
            last_action_outcome={
                "action_executed": {"action_type": "process"},
                "result": "started",
                "interrupted_prior": prior,
            },
        )
        _, baseline_events = dr.emit_dispatch_events(
            requested="process", agent_id=0,
            agent_prev_obs=prev, agent_curr_obs=curr,
            gather_duration=gather_duration,
            process_duration=process_duration,
        )
        baseline_interrupts = [
            e for e in baseline_events if e["kind"] == "interrupt"
        ]
        assert baseline_interrupts == harness_events, (
            prior, baseline_interrupts, harness_events,
        )
    print("PASS")
    return True


def test_should_emit_interrupt_completion_does_not_fire():
    """Sync-mode completion: the prior gather completed naturally and
    the dispatch's poll loop returns 'success'. Even though prev_lao
    showed pending, we must not fire interrupt -- this is a fresh
    dispatch + completion cycle, not an interruption."""
    print("test_should_emit_interrupt_completion ... ", end="", flush=True)
    from openreward.reward import should_emit_interrupt
    # Sync re-dispatch of same gather after completion: prev=success or
    # the completion-tick observation shows success, new=success.
    assert not should_emit_interrupt("success", "gather", "success", "gather")
    # The off-by-one case: prev observation captured pending, dispatch
    # arrives, sim completes naturally and returns success. Without
    # interrupted_prior we still rely on new_result; success != "started"
    # so no false interrupt.
    assert not should_emit_interrupt("pending", "gather", "success", "gather")
    print("PASS")
    return True


def test_should_emit_interrupt_failure_does_not_fire():
    """A dispatch that fails (failed_precondition / invalid / exhausted)
    does not also fire interrupt -- emit_dispatch_reward already credits
    ACTION_FAILURE_PENALTY for it. Avoids stacking -0.01 + -0.20 for the
    same dispatch."""
    print("test_should_emit_interrupt_failure ... ", end="", flush=True)
    from openreward.reward import should_emit_interrupt
    for failure_result in ("failed_precondition", "invalid", "exhausted", "deflected"):
        assert not should_emit_interrupt("pending", "gather", failure_result, "process"), failure_result
    print("PASS")
    return True


def test_emit_dispatch_reward_repel_failure_credits_penalty():
    """A failed repel must still credit ACTION_FAILURE_PENALTY even though
    successful repel has no positive reward (zero-value entry in
    _DISPATCH_REWARD_BY_KIND). The penalty path bypasses the kind table."""
    print("test_emit_dispatch_reward_repel_failure ... ", end="", flush=True)
    from openreward.reward import emit_dispatch_reward, ACTION_FAILURE_PENALTY
    events = []
    r = emit_dispatch_reward("repel", "failed_precondition", agent_id=0, events_out=events)
    assert r == ACTION_FAILURE_PENALTY, r
    assert len(events) == 1 and events[0]["kind"] == "action_failure", events
    assert events[0]["agent_id"] == 0 and events[0]["value"] == ACTION_FAILURE_PENALTY, events
    assert events[0]["reward_attribution"] == "shaping", events
    print("PASS")
    return True


def test_emit_dispatch_reward_canonicalises_move_to_to_move():
    """The wire kind for a move dispatch is 'move' regardless of whether
    the tool name is 'move' or 'move_to'. Currently the value is 0.0 so
    no event fires, but if move ever gets a non-zero reward the wire kind
    must stay consistent. Verify the canonicalisation lookup works."""
    print("test_emit_dispatch_reward_move_canonicalisation ... ", end="", flush=True)
    from openreward.reward import emit_dispatch_reward, _DISPATCH_REWARD_BY_KIND
    # Both tool-call surfaces present in the dispatch table.
    assert "move" in _DISPATCH_REWARD_BY_KIND
    assert "move_to" in _DISPATCH_REWARD_BY_KIND
    assert _DISPATCH_REWARD_BY_KIND["move"] == 0.0
    assert _DISPATCH_REWARD_BY_KIND["move_to"] == 0.0
    # Calling with either kind on success emits no event (zero value).
    events = []
    assert emit_dispatch_reward("move_to", "started", 0, events) == 0.0
    assert events == []
    print("PASS")
    return True


def test_emit_interrupt_penalty_only_for_gather_or_process():
    print("test_emit_interrupt_penalty_only_for_productive ... ", end="", flush=True)
    from openreward.reward import emit_interrupt_penalty, INTERRUPT_PENALTY
    # gather and process trigger penalty
    for kind in ("gather", "process"):
        events = []
        r = emit_interrupt_penalty(0, kind, events)
        assert r == INTERRUPT_PENALTY, (kind, r)
        assert len(events) == 1 and events[0]["kind"] == "interrupt", (kind, events)
        assert events[0]["interrupted"] == kind, (kind, events)
    # move and repel do NOT trigger penalty
    for kind in ("move", "move_to", "repel", None, ""):
        events = []
        r = emit_interrupt_penalty(0, kind, events)
        assert r == 0.0, (kind, r)
        assert events == [], (kind, events)
    print("PASS")
    return True


def test_compute_step_reward_total_equals_event_sum():
    print("test_compute_step_reward_total_equals_sum ... ", end="", flush=True)
    # Multi-event scenario: gather + deposit + action_failure for different
    # agents in the same step. Scalar return must equal sum of events.
    prev = {
        0: {
            "self_state": {"inventory": [{"item_type": None}, {"item_type": "HeatCell", "quantity": 5}]},
            "base_status": {"thermal": {"buffer": 50.0}},
            "last_action_outcome": {"result": "success", "action_executed": {"action_type": "noop"}},
        },
        1: {
            "self_state": {"inventory": [{"item_type": None}]},
            "base_status": {"thermal": {"buffer": 50.0}},
            "last_action_outcome": {"result": "success", "action_executed": {"action_type": "noop"}},
        },
    }
    curr = {
        0: {
            "self_state": {"inventory": [{"item_type": "GeothermalOre", "quantity": 5}, {"item_type": None}]},
            "base_status": {"thermal": {"buffer": 55.0}},
            "last_action_outcome": {"result": "success", "action_executed": {"action_type": "deposit"}},
        },
        1: {
            "self_state": {"inventory": [{"item_type": None}]},
            "base_status": {"thermal": {"buffer": 55.0}},
            "last_action_outcome": {"result": "failed_precondition", "action_executed": {"action_type": "gather"}},
        },
    }
    events = []
    r = compute_step_reward(prev, curr, events_out=events)
    assert abs(r - sum(e["value"] for e in events)) < 1e-9, (r, events)
    print("PASS")
    return True


def test_interrupt_penalty_scales_with_duration():
    """A3: the interrupt penalty tracks the configured action duration instead
    of the hardcoded 15-tick assumption."""
    print("test_interrupt_penalty_scales_with_duration ... ", end="", flush=True)
    from openreward.reward import interrupt_penalty_for, INTERRUPT_PENALTY
    # Standard config: gather 15 -> baseline, process 30 -> double.
    assert abs(interrupt_penalty_for("gather", gather_duration=15, process_duration=30) - INTERRUPT_PENALTY) < 1e-9
    assert abs(interrupt_penalty_for("process", gather_duration=15, process_duration=30) - (INTERRUPT_PENALTY * 2)) < 1e-9
    # Mini config: shorter durations scale the penalty down proportionally.
    assert abs(interrupt_penalty_for("gather", gather_duration=5, process_duration=10) - (INTERRUPT_PENALTY * 5 / 15)) < 1e-9
    # Missing duration falls back to the reference so the baseline still fires.
    assert abs(interrupt_penalty_for("gather") - INTERRUPT_PENALTY) < 1e-9
    print("PASS")
    return True


def test_interrupt_gather_gather_exploit_nets_nonpositive():
    """A3 (#182) reward-hole regression: the alternate-gather-targets exploit
    (collect +0.05 every ~2 turns, never completing a gather) must NOT be
    net-positive once the same-kind interrupt is penalised.

    Reproduces the exploit trace at the reward-helper level: every dispatch
    after the first cancels an in-flight gather, so the sim reports Interrupted
    and the interrupt penalty fires."""
    print("test_interrupt_gather_gather_exploit_nonpositive ... ", end="", flush=True)
    from openreward.reward import (
        emit_dispatch_reward, emit_interrupt_penalty, should_emit_interrupt,
        GATHER_REWARD, INTERRUPT_PENALTY,
    )
    total = 0.0
    prev_kind = None
    prev_result = None
    per_cycle_rewards = []
    for _turn in range(6):
        events = []
        # Fresh gather dispatch always credits +GATHER_REWARD at "started".
        emit_dispatch_reward("gather", "started", 0, events)
        # If a gather was already in flight, alternating the target cancels it;
        # the sim emits Interrupted deterministically for that cancel.
        new_result = "interrupted" if prev_kind == "gather" else "started"
        if should_emit_interrupt(prev_result, prev_kind, new_result, "gather"):
            emit_interrupt_penalty(
                0, prev_kind, events, gather_duration=15, process_duration=30,
            )
        turn_reward = sum(e["value"] for e in events)
        per_cycle_rewards.append(turn_reward)
        total += turn_reward
        prev_kind = "gather"
        prev_result = "started"
    # Steady-state cycle (dispatch + interrupt) is strictly non-positive.
    steady = GATHER_REWARD + INTERRUPT_PENALTY
    assert steady <= 0.0, steady
    assert abs(per_cycle_rewards[-1] - steady) < 1e-9, per_cycle_rewards
    # The whole exploit run nets <= 0 (never a farmable positive drip).
    assert total <= 1e-9, total
    print(f"total={total:.3f} PASS")
    return True


def test_interrupt_move_cancels_gather_emits_penalty():
    """A3: a move (or observe) that cancels an in-flight gather/process is
    penalised -- previously these non-productive cancels netted 0.0."""
    print("test_interrupt_move_cancels_gather ... ", end="", flush=True)
    from openreward.reward import (
        should_emit_interrupt, emit_interrupt_penalty, INTERRUPT_PENALTY,
    )
    # Sim reports Interrupted on the gather when the move dispatch cancels it.
    assert should_emit_interrupt("started", "gather", "interrupted", "move")
    events = []
    r = emit_interrupt_penalty(
        0, "gather", events, gather_duration=15, process_duration=30,
    )
    assert r == INTERRUPT_PENALTY, r
    assert len(events) == 1 and events[0]["kind"] == "interrupt", events
    assert events[0]["interrupted"] == "gather", events
    assert events[0]["value"] == INTERRUPT_PENALTY, events
    assert events[0]["reward_attribution"] == "shaping", events
    print("PASS")
    return True


def test_reward_component_bounds_assertion_fires():
    """A4: the emission-boundary bounds guard rejects an out-of-range component."""
    print("test_reward_component_bounds_assertion ... ", end="", flush=True)
    from openreward.reward import assert_component_bounds, GATHER_REWARD, DEPOSIT_REWARD
    # In-range values pass silently.
    assert_component_bounds("gather", GATHER_REWARD)
    assert_component_bounds("deposit", DEPOSIT_REWARD)
    assert_component_bounds("deposit", 0.0)
    # A gather double its magnitude is a scale regression and must raise.
    for kind, bad in (("gather", 0.5), ("deposit", 0.31), ("action_failure", -0.5)):
        try:
            assert_component_bounds(kind, bad)
        except AssertionError:
            pass
        else:
            raise AssertionError(f"expected bounds failure for {kind}={bad}")
    print("PASS")
    return True


def test_compute_episode_reward_is_shaping_plus_terminal():
    """A4: canonical episode reward = shaping sum + terminal."""
    print("test_compute_episode_reward ... ", end="", flush=True)
    from openreward.reward import compute_episode_reward
    assert abs(compute_episode_reward(1.25, 7.5) - 8.75) < 1e-9
    assert abs(compute_episode_reward(-0.30, -2.5) - (-2.8)) < 1e-9
    print("PASS")
    return True


def test_initial_prompt_describes_zero_subsystem_drain():
    from copy import deepcopy
    from observation import format_initial_prompt

    episode = {'mode': 'scenario', 'agent_count': 1, 'max_ticks': 100, 'zones': [],
               'outpost': {name: {'drain_rate': 1.0} for name in ('thermal', 'power', 'biofilter')}}
    baseline = format_initial_prompt({}, episode)
    assert 'buffer (drains every tick, refilled' in baseline
    for name in ('thermal', 'power', 'biofilter'):
        changed = deepcopy(episode)
        changed['outpost'][name]['drain_rate'] = 0.0
        prompt = format_initial_prompt({}, changed)
        assert 'buffer (can drain each tick, depending on the configured rates and world conditions, refilled' in prompt
        assert 'buffer (drains every tick' not in prompt


def test_game_summary_integrity_is_buffer_gated_and_config_derived():
    """A5 (#186/#187): the GAME SUMMARY must describe the real buffer-gated
    integrity-drain trigger and reflect the config's action durations."""
    print("test_game_summary_buffer_gated_and_config_derived ... ", end="", flush=True)
    from observation import _build_game_summary
    summary = _build_game_summary(
        1000, tick_rate=2, gather_duration=15, process_duration=30,
    )
    # Buffer-gated integrity semantics (the corrected trigger).
    assert "buffer is empty" in summary, summary
    assert "even while health is still above 0" in summary, summary
    assert "not only when health has reached 0" in summary, summary
    # The old, incorrect health-0-only claim must be gone.
    assert "only drains while one or more subsystems have health 0" not in summary, summary
    assert "n_offline^2" in summary, summary
    # Durations reflect the config.
    assert "Gathering takes 15 ticks" in summary, summary
    assert "Processing takes 30 ticks" in summary, summary
    assert "doubles to 60" in summary, summary
    # A mini config with divided durations renders those numbers instead.
    mini = _build_game_summary(
        500, tick_rate=2, gather_duration=5, process_duration=10,
    )
    assert "Gathering takes 5 ticks" in mini, mini
    assert "Processing takes 10 ticks" in mini, mini
    assert "doubles to 20" in mini, mini
    print("PASS")
    return True


def test_integrity_rate_consistent_across_surfaces_with_tick_compression():
    """#186: the three prompt surfaces that quote the integrity-drain rate
    (GAME SUMMARY, the live per-tick hint, and the generated SOP rulebook)
    must all scale the 0.05 * n_offline^2 base by the config's
    tick_compression. Uses route_phased_6x (tick_compression != 1), where the
    unscaled live hint used to contradict the GAME SUMMARY by 12x."""
    print("test_integrity_rate_cross_surface_consistency ... ", end="", flush=True)
    import toml as toml_pkg
    from observation import _build_game_summary
    config = toml_pkg.loads(
        (PROJECT_ROOT / "episodes" / "route_phased_6x.toml").read_text()
    )
    params = config.get("params") or {}
    tc = float(params.get("tick_compression", 1.0) or 1.0)
    assert abs(tc - 1.0) > 1e-6, f"test needs a tick_compression != 1 config, got {tc}"
    expected_base = 0.05 * tc

    # Surface 1: GAME SUMMARY.
    summary = _build_game_summary(
        int(config.get("max_ticks", 0) or 0),
        tick_rate=2,
        gather_duration=int(params.get("gather_duration", 15) or 15),
        process_duration=int(params.get("process_duration", 30) or 30),
        tick_compression=tc,
    )
    assert f"adds {expected_base:.3f}/tick" in summary, summary
    assert f"{expected_base:.3f} * n_offline^2" in summary, summary
    # The floor caveat (additive cold-damage/contamination terms) is stated.
    assert "floor" in summary, summary

    # Surface 2: the live per-tick hint in format_observation.
    episode_info = {"params": {"tick_compression": tc}, "zones": [], "routes": []}
    obs = {
        "tick": 100,
        "sim_time": 50.0,
        "self_state": {"inventory": []},
        "base_status": {
            "thermal": {
                "buffer": 0.0, "buffer_max": 100.0,
                "health": 50.0, "operational": False,
            },
            "power": {
                "buffer": 40.0, "buffer_max": 100.0,
                "health": 100.0, "operational": True,
            },
            "biofilter": {
                "buffer": 40.0, "buffer_max": 100.0,
                "health": 100.0, "operational": True,
            },
        },
    }
    obs_text = format_observation(0, obs, {0: obs}, episode_info)
    n_offline = 1
    expected_hint_rate = expected_base * n_offline * n_offline
    assert f"~{expected_hint_rate:.2f}/tick" in obs_text, obs_text
    assert f"{expected_base:.3f} * n_offline^2" in obs_text, obs_text
    # The old wrong claims must be gone: unscaled 0.05 and "halt the cascade"
    # (restoring one of two reduces the drain 4x; it does not halt it).
    assert "0.05 * n_offline^2" not in obs_text, obs_text
    assert "halt the cascade" not in obs_text, obs_text

    # Surface 3: the generated SOP rulebook.
    sys.path.insert(0, str(PROJECT_ROOT / "tools"))
    from generate_rulebook import build_rulebook_text
    rulebook = build_rulebook_text(config, "route_phased_6x")
    assert f"adds {expected_base:.3g} * n_offline^2" in rulebook, rulebook
    assert f"n_offline=1 -> {expected_base:.2f}/tick" in rulebook, rulebook
    assert "floor" in rulebook, rulebook
    assert "Output = round(input quantity * quality * yield factor)" in rulebook
    assert "Quality is applied exactly once" in rulebook
    assert "base_move_cost * distance actually traveled that tick * route base_traversal_cost" in rulebook
    assert "fill the available slots" in rulebook
    assert "fill the four slots" not in rulebook
    print("PASS")
    return True


def test_rulebook_generated_per_episode():
    """#187: the SOP rulebook is generated in-process from the loaded episode
    config, not read from the static route_phased snapshot, so its rates and
    durations track the active config (including tick_compression)."""
    print("test_rulebook_generated_per_episode ... ", end="", flush=True)
    from openreward.server import _generate_rulebook_text
    from tools.generate_rulebook import build_rulebook
    text_std = _generate_rulebook_text("route_phased")
    assert text_std is not None
    assert "route_phased subsystem drain rates" in text_std, text_std
    # route_phased has tick_compression=2 -> 0.05 * 2 = 0.1 base.
    assert "0.1 * n_offline^2" in text_std, text_std
    text_6x = _generate_rulebook_text("route_phased_6x")
    assert text_6x is not None
    assert "route_phased_6x subsystem drain rates" in text_6x, text_6x
    # route_phased_6x has tick_compression=12 -> 0.6 base; the static
    # rulebook_route_phased.txt could never carry this number.
    assert "0.6 * n_offline^2" in text_6x, text_6x
    assert text_6x != text_std
    assert (PROJECT_ROOT / "openreward" / "rulebook_route_phased.txt").read_text() == build_rulebook(
        PROJECT_ROOT / "episodes" / "route_phased.toml"
    )
    # Unknown configs fall back (caller then uses the static file).
    assert _generate_rulebook_text("no_such_config") is None
    print("PASS")
    return True


def test_agent_rules_state_processing_quality_and_rounding():
    rules = json.loads((PROJECT_ROOT / "thaw-rules.json").read_text())
    process = rules["actions"]["process"]
    assert process["yield_formula"].startswith(
        "round(input_quantity * quality * yield_factor)"
    )
    assert "exactly once" in process["quality_effect"]
    assert "four inventory slots" in rules["actions"]["gather"]["trip_batching"]
    assert "full raw inventory" in process["output_slot"]
    assert "yield factor is 1.0" in process["building_material_mode"]
    assert "input_quantity * quality" in process["building_material_mode"]
    assert "quality ignored" not in process["building_material_mode"]


def test_map_geometry_process_offline_uses_doubled_duration():
    """#187: the Action scale line derives the power-offline processing time
    from process_duration * 2 instead of a literal 60."""
    print("test_map_geometry_doubled_process_duration ... ", end="", flush=True)
    from observation import _format_map_geometry
    episode_info = {
        "params": {
            "movement_speed": 0.033,
            "gather_duration": 5,
            "process_duration": 10,
        },
        "zones": [],
        "routes": [],
    }
    lines = "\n".join(_format_map_geometry(episode_info))
    assert "process=10 ticks (20 if power offline)" in lines, lines
    assert "(60 if power offline)" not in lines, lines
    print("PASS")
    return True


def test_compute_poll_timeout_scales_with_tick_period():
    """A6 (#188): the observation-poll deadline must span at least one true
    tick period so sub-1Hz clocks don't read a stale observation."""
    print("test_compute_poll_timeout_scales_with_tick_period ... ", end="", flush=True)
    from openreward.server import compute_poll_timeout
    # 0.25 Hz -> tick period 4s; deadline must exceed one period (== 12s here).
    assert compute_poll_timeout(0.25) >= 1.0 / 0.25, compute_poll_timeout(0.25)
    assert abs(compute_poll_timeout(0.25) - 12.0) < 1e-9, compute_poll_timeout(0.25)
    # 0.1 Hz -> 30s, still >= one 10s period.
    assert compute_poll_timeout(0.1) >= 1.0 / 0.1, compute_poll_timeout(0.1)
    # Fast clocks are floored at 2.0s.
    assert compute_poll_timeout(60) == 2.0, compute_poll_timeout(60)
    assert compute_poll_timeout(2) == 2.0, compute_poll_timeout(2)
    # Non-positive tick rates are rejected explicitly.
    for bad in (0, -1, -0.5):
        try:
            compute_poll_timeout(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for tick_rate={bad}")
    print("PASS")
    return True


def test_dropped_sub_terminal_message_label_unchanged_unit():
    """#181 fault injection (harness level): the lossy state-SUB socket drops
    the terminal EpisodeScore message entirely. The final outcome label must
    be resolved unchanged via the control-channel final_score path -- never
    died_unexpectedly, and not infrastructure_error while the sim is alive
    to answer."""
    print("test_dropped_sub_terminal_label_unit ... ", end="", flush=True)
    authoritative = {
        "outcome": "loss",
        "survival_ticks": 480,
        "final_tick": 480,
    }

    class _FakeBridge:
        # SUB terminal message dropped: neither flag nor payload ever set.
        episode_finished = False
        terminal_data = None

        def __init__(self):
            self.final_score_calls = 0

        def request_final_score(self):
            self.final_score_calls += 1
            return dict(authoritative)

        def get_all_latest(self):
            return {}

        def request_advance_ticks(self, count=1):
            return {"status": "ok"}

    class _FakeSim:
        process = None

    env = ThawEnvironment(task_spec={"config": "route_phased"})
    env.episode_info = {"max_ticks": 600}
    env.bridge = _FakeBridge()
    env.sim = _FakeSim()
    env._tick_rate = 2  # normally set in setup(); needed for metadata
    env._finalize_episode()
    out = env._make_terminal_output()
    label = (out.metadata or {}).get("outcome")
    assert env.bridge.final_score_calls >= 1, "control-channel path not used"
    assert label == "loss", f"label changed by the dropped SUB message: {label}"
    assert label != "died_unexpectedly", label
    assert label != "infrastructure_error", label
    # Terminal reward derives from the authoritative survival_ticks.
    expected = compute_terminal_reward(480, 600)
    assert abs((out.metadata or {}).get("terminal_reward") - expected) < 1e-9, out.metadata
    print("PASS")
    return True


def test_dropped_sub_terminal_message_label_unchanged_live():
    """#181 fault injection (live sim): suppress the bridge's recording of the
    terminal EpisodeScore SUB message and drive a short episode to its end.
    The outcome label must still resolve, unchanged, through the reliable
    control-channel final_score request -- never died_unexpectedly."""
    print("test_dropped_sub_terminal_label_live ... ", end="", flush=True)
    import openreward.server as server_mod
    import openreward.zmq_bridge as bridge_mod

    class _SubTerminalDropBridge(bridge_mod.ZmqBridge):
        """Discards the drain thread's terminal recording, simulating the
        lossy SUB socket dropping the terminal EpisodeScore message."""

        @property
        def episode_finished(self):
            return False

        @episode_finished.setter
        def episode_finished(self, value):
            pass

        @property
        def terminal_data(self):
            return None

        @terminal_data.setter
        def terminal_data(self, value):
            pass

    original_bridge_cls = server_mod.ZmqBridge
    server_mod.ZmqBridge = _SubTerminalDropBridge
    env = None
    try:
        # validation_extraction is the shortest episode (600 ticks).
        env = ThawEnvironment(task_spec={
            "config": "old/validation_extraction",
            "tick_rate": 60,
            "realtime": False,
            "seed": 42,
            "synchronous": True,
        })
        env.setup()
        bridge = env.bridge
        assert isinstance(bridge, _SubTerminalDropBridge)
        max_ticks = int((env.episode_info or {}).get("max_ticks") or 600)

        # Queue enough ticks to cross the episode end (advance_ticks returns
        # immediately; the manual-step scheduler consumes pending ticks per
        # frame), then poll the control channel so the authoritative fetch
        # lands while the sim is still alive.
        resp = bridge.request_advance_ticks(max_ticks + 50)
        assert resp.get("status") == "ok", resp
        score = None
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            score = bridge.request_final_score()
            if score is not None:
                break
            time.sleep(0.02)
        assert score is not None, "episode never finalized via final_score"
        # The fault injection held: the SUB fast-path never saw the terminal.
        assert bridge.terminal_data is None
        assert bridge.episode_finished is False

        env._finalize_episode()
        out = env._make_terminal_output()
        label = (out.metadata or {}).get("outcome")
        assert label == score.get("outcome"), (
            f"label {label!r} != authoritative {score.get('outcome')!r}"
        )
        assert label != "died_unexpectedly", label
        assert label != "infrastructure_error", label
        print(f"outcome={label} PASS")
        return True
    finally:
        server_mod.ZmqBridge = original_bridge_cls
        if env is not None:
            env.teardown()


# Auto-skip the live-sim tests when the thaw-sim binary is not built, so
# `pytest openreward/` passes on a Python-only checkout while still exercising
# them in CI where the binary exists. Applied centrally to avoid decorating
# each test individually; the pure reward/observation/timeout tests are never
# gated.
_LIVE_SIM_TESTS = [
    "test_bridge_lifecycle",
    "test_manual_step_bridge",
    "test_geometry_grounding_in_prompt_and_observation",
    "test_synchronous_long_actions_block",
    "test_continuous_long_actions_return_pending",
    "test_synchronous_nonblocking_actions_can_overlap",
    "test_synchronous_observe_is_free",
    "test_gather_by_resource_type_resolves_or_rejects",
    "test_move_to_dispatched_target_header",
    "test_record_command_annotates_location_at_dispatch",
    "test_record_command_uses_route_label_when_on_route",
    "test_move_to_invalid_target_records_history",
    "test_step_reward_stale_failure_does_not_repeat_across_tool_calls_integration",
    "test_gather_handler_returns_zone_aware_error_for_other_zone_node",
    "test_observe_with_out_of_range_agent_id_returns_tool_error",
    "test_move_to_with_out_of_range_agent_id_returns_tool_error",
    "test_dropped_sub_terminal_message_label_unchanged_live",
]
for _name in _LIVE_SIM_TESTS:
    _fn = globals().get(_name)
    if _fn is not None:
        _fn.pytestmark = list(getattr(_fn, "pytestmark", [])) + [requires_sim]


def _minimal_episode_info_from_toml(config_name):
    """Build an episode_info skeleton from a committed episode TOML.

    Only the fields render_observation_json reads (params sub-table, max_ticks,
    plus best-effort energy top-levels) are populated. This lets the
    cross-surface truth test run without booting the sim: it asserts the JSON
    renderer echoes config-derived values, so a future rescale of durations or
    tick_compression cannot silently desync the LLM-facing numbers (#186/#187).
    """
    cfg_path = PROJECT_ROOT / "episodes" / f"{config_name}.toml"
    with open(cfg_path, "rb") as fh:
        toml = tomllib.load(fh)
    episode_info = {
        "params": toml.get("params", {}),
        "outpost": toml.get("outpost", {}),
        "inventory_slots": (toml.get("agents", {}) or {}).get("inventory_slots", 4),
        "max_ticks": toml.get("max_ticks"),
        # Not present in every TOML; the renderer tolerates None.
        "max_energy": toml.get("max_energy"),
        "energy_regen_rate": toml.get("energy_regen_rate"),
    }
    return episode_info, toml.get("params", {})


def _minimal_obs(base_overrides=None):
    """A minimal single-agent observation dict for the JSON renderer."""
    base = {
        "integrity": 100.0,
        "thermal": {"buffer": 60.0, "buffer_max": 100.0, "health": 100.0, "operational": True},
        "power": {"buffer": 60.0, "buffer_max": 100.0, "health": 100.0, "operational": True},
        "biofilter": {"buffer": 60.0, "buffer_max": 100.0, "health": 100.0, "operational": True},
    }
    if base_overrides:
        for sub, fields in base_overrides.items():
            base[sub] = {**base[sub], **fields}
    return {
        "tick": 42,
        "sim_time": 21.0,
        "self_state": {
            "current_zone": 0,
            "zone_terrain": "frozen",
            "zone_thaw_level": 0.1,
            "energy": 80.0,
            "max_energy": 100.0,
            "location": {"kind": "in_zone", "zone_id": 0},
            "inventory": [],
            "corruption_phase": "clean",
            "biosphere_exposure": 0.0,
        },
        "base_status": base,
        "available_actions": {},
    }


def test_observation_json_mechanics_derive_from_config_params():
    """S3/#208: every numeric field under mechanics is read from the episode
    params, not a hardcoded default. Uses the scaled route_phased_6x config so
    a rescale that forgot to update the LLM surface would flip these values."""
    print("test_observation_json_mechanics_derive_from_config_params ... ", end="", flush=True)
    episode_info, params = _minimal_episode_info_from_toml("route_phased_6x")
    obs = _minimal_obs()
    j = render_observation_json(0, obs, {0: obs}, episode_info)

    # Must be JSON-serializable end to end.
    json.dumps(j)

    mech = j["mechanics"]
    assert mech["gather_duration_ticks"] == int(params["gather_duration"]), mech
    assert mech["process_duration_ticks"] == int(params["process_duration"]), mech
    assert (
        mech["process_duration_ticks_power_offline"]
        == int(params["process_duration"]) * 2
    ), mech
    assert mech["tick_compression"] == float(params["tick_compression"]), mech
    # integrity drain unit = 0.05 * tick_compression, scaled exactly as the sim.
    assert mech["integrity_drain_per_offline_unit"] == round(
        0.05 * float(params["tick_compression"]), 6
    ), mech
    assert mech["movement_speed_units_per_tick"] == float(params["movement_speed"]), mech
    assert mech["base_move_cost"] == float(params["base_move_cost"]), mech
    assert mech["base_gather_cost"] == float(params["base_gather_cost"]), mech
    assert mech["base_process_cost"] == float(params["base_process_cost"]), mech
    assert mech["max_ticks"] == episode_info["max_ticks"], mech
    assert mech["inventory_slots"] == episode_info["inventory_slots"], mech
    assert mech["gather_units_per_success_max"] == 5, mech
    assert mech["processing_recipes"]["CryoCrystal"] == {
        "output": "FuelRod", "yield_factor": 0.6,
    }, mech
    assert mech["processing_full_inventory_supported"] is True
    assert "exactly once during processing" in mech["resource_quality_effect"]
    assert mech["deposit_buffer_units_per_item"] == 1.0, mech
    assert mech["subsystem_base_drain_per_tick"]["power"] == float(
        episode_info["outpost"]["power"]["drain_rate"]
    ), mech

    # Guard against the specific #186/#187 regression: the old hardcoded
    # 15/30/60 defaults. route_phased_6x uses 3/5, so a leak would show here.
    assert mech["gather_duration_ticks"] != 15, mech
    assert mech["process_duration_ticks"] != 30, mech
    assert mech["process_duration_ticks_power_offline"] != 60, mech
    print("PASS")
    return True


def test_observation_json_carries_only_filtered_pollution_goal_rows():
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    obs = _minimal_obs()
    assert "scenario_pollution_progress" not in render_observation_json(
        0, obs, {0: obs}, episode_info,
    )

    obs["scenario_pollution_progress"] = [{
        "zone_id": 2,
        "current_level": 0.31,
        "max_level": 0.25,
        "hidden_zone_name": "Private Basin",
        "world_pollution": {"unseen": 0.9},
    }]
    rendered = render_observation_json(0, obs, {0: obs}, episode_info)
    assert rendered["scenario_pollution_progress"] == [{
        "zone_id": 2, "current_level": 0.31, "max_level": 0.25,
    }]

    obs["scenario_pollution_progress"] = []
    assert render_observation_json(0, obs, {0: obs}, episode_info)[
        "scenario_pollution_progress"
    ] == []


def test_per_seat_movement_speed_uses_own_filtered_observation():
    episode_info, params = _minimal_episode_info_from_toml("route_phased_6x")
    own = _minimal_obs()
    teammate = _minimal_obs()
    own["own_movement_speed"] = float(params["movement_speed"]) * 2
    teammate["own_movement_speed"] = float(params["movement_speed"]) / 2
    all_obs = {0: own, 1: teammate}

    rendered = render_observation_json(0, own, all_obs, episode_info)
    assert rendered["agent"]["movement_speed_units_per_tick"] == own["own_movement_speed"]
    assert rendered["mechanics"]["movement_speed_units_per_tick"] == own["own_movement_speed"]
    assert all("movement_speed_units_per_tick" not in member for member in rendered["team"])
    text = format_observation(0, own, all_obs, episode_info)
    assert f"Movement speed: {own['own_movement_speed']:.3f} units/tick" in text
    prompt = format_initial_prompt(all_obs, episode_info, own_view=(0, own))
    assert "Action scale: base_move_speed=" in prompt
    assert f"Movement speed: {own['own_movement_speed']:.3f} units/tick" in prompt

    legacy = _minimal_obs()
    legacy_rendered = render_observation_json(0, legacy, {0: legacy}, episode_info)
    assert "movement_speed_units_per_tick" not in legacy_rendered["agent"]
    assert legacy_rendered["mechanics"]["movement_speed_units_per_tick"] == float(params["movement_speed"])


def test_research_message_range_uses_only_the_acting_seats_observation():
    episode_info, _params = _minimal_episode_info_from_toml("route_phased_6x")
    own = _minimal_obs()
    teammate = _minimal_obs()
    own["own_comm_range"] = 105.0
    teammate["own_comm_range"] = 40.0
    all_obs = {0: own, 1: teammate}

    rendered = render_observation_json(0, own, all_obs, episode_info)
    assert rendered["agent"]["message_range_units"] == 105.0
    assert all("message_range_units" not in member for member in rendered["team"])
    text = format_observation(0, own, all_obs, episode_info)
    assert "Message range: 105 units" in text
    prompt = format_initial_prompt(all_obs, episode_info, own_view=(0, own))
    assert "Message range: 105 units" in prompt

    legacy = _minimal_obs()
    legacy_rendered = render_observation_json(0, legacy, {0: legacy}, episode_info)
    assert "message_range_units" not in legacy_rendered["agent"]


def test_per_seat_gather_duration_uses_own_filtered_observation():
    episode_info, params = _minimal_episode_info_from_toml("route_phased_6x")
    own = _minimal_obs()
    teammate = _minimal_obs()
    own["own_gather_duration_ticks"] = 3
    teammate["own_gather_duration_ticks"] = 12
    all_obs = {0: own, 1: teammate}

    rendered = render_observation_json(0, own, all_obs, episode_info)
    assert rendered["mechanics"]["gather_duration_ticks"] == 3
    assert all("gather_duration_ticks" not in member for member in rendered["team"])
    text = format_observation(0, own, all_obs, episode_info)
    assert "Gather time: 3 ticks" in text
    prompt = format_initial_prompt(all_obs, episode_info, own_view=(0, own))
    assert "Gather time: 3 ticks" in prompt
    assert "Gather (harvest from node, in_zone only; takes 3 ticks)" in prompt
    assert "| gather=3 ticks" in prompt
    assert "12 ticks" not in prompt

    legacy = _minimal_obs()
    legacy_rendered = render_observation_json(0, legacy, {0: legacy}, episode_info)
    assert legacy_rendered["mechanics"]["gather_duration_ticks"] == int(params["gather_duration"])


def test_per_seat_process_duration_uses_own_filtered_observation():
    episode_info, params = _minimal_episode_info_from_toml("route_phased_6x")
    own = _minimal_obs()
    teammate = _minimal_obs()
    own["own_process_duration_ticks"] = 3
    teammate["own_process_duration_ticks"] = 12
    all_obs = {0: own, 1: teammate}

    rendered = render_observation_json(0, own, all_obs, episode_info)
    assert rendered["mechanics"]["process_duration_ticks"] == 3
    assert rendered["mechanics"]["process_duration_ticks_power_offline"] == 6
    assert all("process_duration_ticks" not in member for member in rendered["team"])
    text = format_observation(0, own, all_obs, episode_info)
    assert "Process time: 3 ticks at normal power" in text
    prompt = format_initial_prompt(all_obs, episode_info, own_view=(0, own))
    assert "Process time: 3 ticks at normal power" in prompt
    assert "Process (raw -> goods at outpost; takes 3 ticks)" in prompt
    assert "| process=3 ticks" in prompt
    assert "12 ticks" not in prompt

    legacy = _minimal_obs()
    legacy_rendered = render_observation_json(0, legacy, {0: legacy}, episode_info)
    assert legacy_rendered["mechanics"]["process_duration_ticks"] == int(params["process_duration"])


def test_per_seat_inventory_capacity_uses_own_filtered_observation():
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    episode_info["inventory_slots"] = 1
    own = _minimal_obs()
    teammate = _minimal_obs()
    own["self_state"]["inventory"] = [
        {"slot_index": 0, "item_type": None, "quantity": 0, "quality": 0.0}
    ]
    teammate["self_state"]["inventory"] = [
        {"slot_index": index, "item_type": None, "quantity": 0, "quality": 0.0}
        for index in range(3)
    ]
    all_obs = {0: own, 1: teammate}

    own_rendered = render_observation_json(0, own, all_obs, episode_info)
    teammate_rendered = render_observation_json(1, teammate, all_obs, episode_info)
    assert own_rendered["mechanics"]["inventory_slots"] == 1
    assert teammate_rendered["mechanics"]["inventory_slots"] == 3
    assert all("inventory_slots" not in member for member in own_rendered["team"])
    text = format_observation(0, own, all_obs, episode_info)
    assert "[0] empty" in text
    assert "[2] empty" not in text
    prompt = format_initial_prompt(all_obs, episode_info, own_view=(0, own))
    assert "[0] empty" in prompt
    assert "[2] empty" not in prompt


def test_observation_json_surfaces_visible_world_state():
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    obs = _minimal_obs()
    obs["visible_zones"] = [
        {"zone_id": 3, "thaw_level": 0.4, "biosphere_activity": 0.2},
        {"zone_id": 1, "thaw_level": 0.1, "has_leviathan": True},
    ]
    obs["visible_resources"] = [{
        "zone_id": 3,
        "node_id": "ore-3",
        "resource_type": "geothermal_ore",
        "estimated_quantity": 7,
        "estimated_quality": 0.8,
        "quantity_max": 80.0,
        "regen_rate": 0.003,
        "accessible": True,
    }]
    rendered = render_observation_json(0, obs, {0: obs}, episode_info)
    assert [zone["zone_id"] for zone in rendered["world"]] == [1, 3]
    assert rendered["world"][1]["resources"][0]["node_id"] == "ore-3"
    assert rendered["world"][1]["resources"][0]["accessible"] is True
    assert rendered["world"][1]["resources"][0]["quantity_max"] == 80.0
    assert rendered["world"][1]["resources"][0]["regen_rate"] == 0.003


def test_world_details_include_only_the_acting_seats_visible_recovery_schedule():
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    obs = _minimal_obs()
    obs["visible_zones"] = [{"zone_id": 3, "thaw_level": 0.0}]
    resource = {"zone_id": 3, "node_id": 17, "resource_type": "XenofloraSample",
                "estimated_quantity": 7, "estimated_quality": .8, "accessible": True,
                "regen_rate": 0.0, "season_period_ticks": 15,
                "season_multipliers": [0.0, .5],
                "season_cycle_multipliers": [0.0, .5, 1.5, .25], "current_season": "dormancy",
                "recovery_interval_ticks": 30, "recovery_amount": 2.0}
    obs["visible_resources"] = [resource]
    other = _minimal_obs()
    other["visible_resources"] = [dict(resource, node_id=99, current_season="secret")]
    legacy = render_observation_json(0, obs, {0: obs, 1: other}, episode_info)
    detailed = render_observation_json(0, obs, {0: obs, 1: other}, episode_info, world_details=True)
    before = legacy["world"][0]["resources"][0]
    after = detailed["world"][0]["resources"][0]
    fields = ("recovery_interval_ticks", "recovery_amount", "season_period_ticks", "season_multipliers",
              "season_cycle_multipliers", "current_season")
    assert all(key not in before for key in fields)
    assert {key: after[key] for key in fields} == {key: resource[key] for key in fields}
    assert after["regen_rate"] == 0.0
    assert [node["node_id"] for zone in detailed["world"] for node in zone["resources"]] == [17]
    assert "secret" not in json.dumps(detailed)
    resource["current_season"] = None
    resource.pop("season_cycle_multipliers")
    sparse = render_observation_json(0, obs, {0: obs}, episode_info, world_details=True)
    node = sparse["world"][0]["resources"][0]
    assert "current_season" not in node and "season_cycle_multipliers" not in node


def test_world_details_include_only_visible_route_and_entity_geometry():
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    obs = _minimal_obs()
    obs["visible_zones"] = [{"zone_id": 3, "thaw_level": .4}]
    obs["visible_resources"] = [{"zone_id": 3, "node_id": 17, "resource_type": "GeothermalOre",
                                 "estimated_quantity": 7, "estimated_quality": .8,
                                 "position": {"x": 4.0, "y": 5.0}, "accessible": True}]
    obs["visible_routes"] = [{"route_id": 2, "zone_a": 3, "zone_b": 4, "thaw_level": 0.0,
                              "traversable": True, "terrain": "frozen"}]
    obs["visible_fauna"] = [{"fauna_id": 7, "current_zone": 3, "fauna_type": "stalker",
                             "behavior_state": "idle", "position": {"x": 6.0, "y": 7.0}}]
    other = _minimal_obs()
    other["visible_fauna"] = [dict(obs["visible_fauna"][0], fauna_id=99, position={"x": 999.0, "y": 999.0})]
    legacy = render_observation_json(0, obs, {0: obs, 1: other}, episode_info)
    old_details = render_observation_json(0, obs, {0: obs, 1: other}, episode_info, world_details=True)
    detailed = render_observation_json(0, obs, {0: obs, 1: other}, episode_info,
                                       world_details=True, world_geometry=True)
    assert "position" not in legacy["world"][0]["resources"][0]
    assert "position" not in legacy["visible_fauna"][0]
    assert "position" not in old_details["visible_fauna"][0]
    assert "position" not in old_details["world"][0]["resources"][0]
    assert all(key not in legacy["visible_routes"][0] for key in ("zone_a", "zone_b", "thaw_level"))
    assert detailed["world"][0]["resources"][0]["position"] == {"x": 4.0, "y": 5.0}
    assert detailed["visible_fauna"][0]["position"] == {"x": 6.0, "y": 7.0}
    assert {key: detailed["visible_routes"][0][key] for key in ("zone_a", "zone_b", "thaw_level")} == {
        "zone_a": 3, "zone_b": 4, "thaw_level": 0.0}
    assert "999.0" not in json.dumps(detailed)


def test_raw_cache_is_public_in_both_agent_surfaces():
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    obs = _minimal_obs()
    obs["raw_cache"] = {"slots": [
        {"slot_index": 0, "item_type": "GeothermalOre", "quantity": 5, "quality": 0.8},
        {"slot_index": 1, "item_type": None, "quantity": 0, "quality": 0.0},
    ]}
    obs["available_actions"]["can_take_raw"] = [0]
    rendered = render_observation_json(0, obs, {0: obs}, episode_info)
    assert rendered["raw_cache"] == obs["raw_cache"]
    assert rendered["available_actions"]["can_take_raw"] == [0]
    text = format_observation(0, obs, {0: obs}, episode_info)
    assert "RAW CACHE: 0:GeothermalOre x5 q=0.80 (2 slots)" in text
    assert "take_raw: cache slots [0]" in text


def test_observation_json_world_places_nodes_without_wire_zone_id():
    """#281: a node whose wire record lacks zone_id (an older sim) must still
    land in its zone, found from its position (nodes sit at zone centers),
    never in a zone-less group the Move tool cannot target."""
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    episode_info["zones"] = [
        {"zone_id": 0, "position": {"x": 0.0, "y": 0.0}},
        {"zone_id": 3, "position": {"x": 120.0, "y": 40.0}},
        {"zone_id": 4, "position": {"x": 210.0, "y": 40.0}},
    ]
    obs = _minimal_obs()
    obs["visible_zones"] = [{"zone_id": 0, "thaw_level": 0.0}]
    obs["visible_resources"] = [
        {
            "node_id": 10, "resource_type": "CryoCrystal",
            "position": {"x": 120.0, "y": 40.0},
            "estimated_quantity": 80.0, "estimated_quality": 0.9,
            "accessible": True,
        },
        {
            "node_id": 11, "resource_type": "CryoCrystal",
            "position": {"x": 210.0, "y": 40.0},
            "estimated_quantity": 120.0, "estimated_quality": 0.8,
            "accessible": True,
        },
        # The wire field wins over the position when both are present.
        {
            "node_id": 12, "zone_id": 0, "resource_type": "GeothermalOre",
            "position": {"x": 118.0, "y": 40.0},
            "estimated_quantity": 5.0, "estimated_quality": 0.5,
            "accessible": True,
        },
    ]
    rendered = render_observation_json(0, obs, {0: obs}, episode_info)
    world = rendered["world"]
    assert all(zone["zone_id"] is not None for zone in world), world
    by_zone = {
        zone["zone_id"]: [r["node_id"] for r in zone["resources"]]
        for zone in world
    }
    assert by_zone == {0: [12], 3: [10], 4: [11]}, by_zone


def test_mechanics_state_what_quality_does_and_estimate_noise():
    """#282: the mechanics block (appended once to the LLM system prompt) says
    quality multiplies processed yield with round() and a floor of one, and
    that node quantity/quality are distance-noisy estimates."""
    from observation import OBSERVATION_INSTRUMENT_VERSION, _mechanics_json

    episode_info, _ = _minimal_episode_info_from_toml("route_phased")
    mech = _mechanics_json(episode_info)
    effect = mech["resource_quality_effect"]
    assert "round(raw_quantity * quality * yield_factor)" in effect
    assert "minimum 1" in effect
    assert "does not change gather quantity" in effect
    # The worked example must match the sim's rounding (f32::round).
    assert "round(2.7) = 3" in effect and "round(2.4) = 2" in effect
    assert int(5 * 0.9 * 0.6 + 0.5) == 3 and int(5 * 0.8 * 0.6 + 0.5) == 2
    assert mech["processing_yield_formula"] == (
        "round(raw_quantity * quality * yield_factor), minimum 1"
    )
    noise = mech["node_estimate_noise"]
    assert "0.3 * distance / effective noise range" in noise
    assert "scientist's sight range" in noise
    assert "relative quality offset is half" in noise
    assert "Inventory slot quality is exact" in noise
    fog_noise = _mechanics_json({**episode_info, "perception_noise_range": 10000.0})["node_estimate_noise"]
    assert "configured noise range of 10000 units" in fog_noise
    assert "edge of perception" not in fog_noise
    assert OBSERVATION_INSTRUMENT_VERSION == "reboot-6"


def test_registry_deposit_effects_only_describe_carried_custom_goods():
    from observation import render_observation_json

    info, _ = _minimal_episode_info_from_toml("route_phased")
    own = _minimal_obs()
    other = _minimal_obs()
    own["self_state"]["inventory"] = [
        {"slot_index": 0, "item_type": "ceramic", "quantity": 2, "quality": 1.0},
        {"slot_index": 1, "item_type": "glass", "quantity": 1, "quality": 1.0},
        {"slot_index": 2, "item_type": None, "quantity": 0, "quality": 0.0},
    ]
    other["self_state"]["inventory"] = [
        {"slot_index": 0, "item_type": "secret", "quantity": 1, "quality": 1.0}
    ]
    registry = '''schema_version = 1
[[items]]
id = "ceramic"
kind = "processed"
outpost_buffer = "thermal"
outpost_buffer_amount = 10.0
[[items]]
id = "glass"
kind = "processed"
[[items]]
id = "secret"
kind = "processed"
outpost_buffer = "power"
outpost_buffer_amount = 99.0
'''
    result = render_observation_json(0, own, {0: own, 1: other}, info,
                                     custom_content=True, content_registry=registry)
    assert result["custom_deposit_effects"] == [
        {"slot": 0, "item": "ceramic", "buffer": "thermal", "buffer_per_unit": 10.0},
        {"slot": 1, "item": "glass", "buffer": None, "buffer_per_unit": None},
    ]
    assert "secret" not in json.dumps(result)
    assert "deposit_buffer_units_per_item" not in result["mechanics"]
    assert "processing_recipes" not in result["mechanics"]


def test_registry_rulebook_does_not_assert_default_yields_or_deposit_effects():
    from openreward.server import _custom_content_rulebook, _load_rulebook_text

    rulebook = _custom_content_rulebook(_load_rulebook_text())
    assert "Configured recipes may differ" in rulebook
    assert "Custom goods may refill a configured amount" in rulebook
    assert "- GeothermalOre -> HeatCell: 0.8" not in rulebook
    assert "Each deposited good unit adds one point" not in rulebook


def test_observation_json_filters_route_only_affordances_and_surfaces_target():
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    episode_info["routes"] = [{"route_id": 0, "zone_a": 0, "zone_b": 1}]
    obs = _minimal_obs()
    obs["self_state"]["current_zone"] = 0
    obs["self_state"]["location"] = {
        "kind": "on_route", "route_id": 0, "progress": 0.25,
    }
    obs["available_actions"] = {
        "can_gather": [{"node_id": 7, "resource_type": "GeothermalOre"}],
        "can_process": [{"station_id": 0, "processable_inventory_slots": [0]}],
        "can_deposit": [{"target_id": 0, "depositable_inventory_slots": [1]}],
        "can_move": True,
    }

    rendered = render_observation_json(
        0, obs, {0: obs}, episode_info, commanded_targets={0: 0},
    )
    assert rendered["agent"]["location"] == {
        "kind": "on_route",
        "route_id": 0,
        "progress": 0.25,
        "heading_to_zone": 1,
        "commanded_target_zone": 0,
    }
    assert rendered["available_actions"]["can_gather"] == []
    assert rendered["available_actions"]["can_deposit"] == []
    # Process is genuinely range-based in the sim and is intentionally kept.
    assert len(rendered["available_actions"]["can_process"]) == 1


def test_initial_prompt_clock_language_matches_execution_mode():
    episode_info, _ = _minimal_episode_info_from_toml("route_phased_6x")
    episode_info.update({"mode": "survival", "agent_count": 1, "zones": [],
                         "routes": [dict(route_id=0, zone_a=0, zone_b=1, length=10.0)]})
    obs = _minimal_obs()

    paused = format_initial_prompt(
        {0: obs}, episode_info, clock_mode="paused", dispatch_mode="nonblocking",
    )
    assert "paused while you think" in paused
    assert "Thinking time is free" in paused
    assert "Observe (no action; does not advance a paused simulation" in paused
    assert "continues to tick while you decide" not in paused
    assert "may Gather repeatedly before returning" in paused
    assert "full raw inventory can still be processed" in paused
    assert "each deposited good unit adds one point" in paused
    assert "cannot reverse midway along an edge" in paused
    assert "base_move_cost * distance actually traveled that tick * route base_traversal_cost" in paused
    assert "energy per distance unit" in paused
    assert "/distance unit" in paused
    assert "energy/tick" not in paused

    replay = format_initial_prompt(
        {0: obs}, episode_info,
        clock_mode="latency_replay",
        latency_replay_rate=2.0,
        dispatch_mode="nonblocking",
    )
    assert "2 base ticks/second" in replay
    assert "Replayed inference time advances the simulation" in replay
    assert "model call's replayed latency advances simulated time" in replay
    assert "realtime sim clock" not in replay


def test_observation_json_integrity_drain_scales_with_offline_count():
    """S3/#208: the per-tick integrity-drain hint under base is the same
    tick_compression-scaled quadratic (unit * n_offline^2) the text surface
    prints -- never an un-scaled literal."""
    print("test_observation_json_integrity_drain_scales_with_offline_count ... ", end="", flush=True)
    episode_info, params = _minimal_episode_info_from_toml("route_phased_6x")
    tc = float(params["tick_compression"])
    unit = round(0.05 * tc, 6)

    # All online: no cascade drain term.
    obs_ok = _minimal_obs()
    j_ok = render_observation_json(0, obs_ok, {0: obs_ok}, episode_info)
    assert j_ok["base"]["n_offline"] == 0
    assert j_ok["base"]["integrity_drain_floor_when_offline_per_tick"] is None
    assert j_ok["base"]["integrity_drain_floor_is_lower_bound"] is False

    # Two subsystems offline: unit * 2^2.
    obs2 = _minimal_obs(
        base_overrides={
            "power": {"buffer": 0.0, "operational": False},
            "biofilter": {"buffer": 0.0, "operational": False},
        }
    )
    j2 = render_observation_json(0, obs2, {0: obs2}, episode_info)
    assert j2["base"]["n_offline"] == 2, j2["base"]
    assert j2["base"]["integrity_drain_floor_when_offline_per_tick"] == round(unit * 4, 6), j2["base"]
    assert j2["base"]["integrity_drain_floor_is_lower_bound"] is True, j2["base"]
    # Power buffer empty with health > 0 must surface the recovery window.
    assert j2["base"]["power_recovery_window"] is True, j2["base"]
    print("PASS")
    return True


@requires_sim
def test_observation_json_matches_text_surface_on_scaled_config():
    """S3/#208: on a live scaled config the JSON mechanics equal the sim's
    episode_info params AND the durations quoted in the text initial prompt --
    the two prompt surfaces cannot desync."""
    print("test_observation_json_matches_text_surface_on_scaled_config ... ", end="", flush=True)
    env = ThawEnvironment(task_spec={
        "config": "route_phased_6x",
        "tick_rate": 2,
        "realtime": False,
        "seed": 7,
        "synchronous": True,
    })
    env.setup()
    try:
        all_obs = env.bridge.get_all_latest()
        assert all_obs, "expected initial observations"
        params = (env.episode_info or {}).get("params") or {}
        j = render_observation_json(0, all_obs[0], all_obs, env.episode_info)
        json.dumps(j)
        mech = j["mechanics"]
        gd = int(params["gather_duration"])
        pd = int(params["process_duration"])
        assert mech["gather_duration_ticks"] == gd, mech
        assert mech["process_duration_ticks"] == pd, mech
        assert mech["tick_compression"] == float(params["tick_compression"]), mech

        world_resources = [
            resource
            for zone in j.get("world", [])
            for resource in zone.get("resources", [])
        ]
        assert world_resources, j.get("world")
        assert all(zone.get("zone_id") is not None for zone in j["world"])
        assert all(resource.get("quantity_max") is not None for resource in world_resources)
        assert all(resource.get("regen_rate") is not None for resource in world_resources)
        assert all(resource.get("quality") is not None for resource in world_resources)
        node_map = {
            zone["zone_id"]: [r["node_id"] for r in zone.get("resources", [])]
            for zone in j["world"]
        }
        assert node_map == {
            0: [], 1: [7, 8], 2: [9], 3: [10], 4: [11],
            5: [12, 13], 6: [14],
        }
        # The baseline's primary structured-observation contract is 6,000
        # characters. The complete eight-node world must survive without
        # triggering optional-section truncation.
        assert len(json.dumps(j, separators=(",", ":"))) <= 6000

        prompt = format_initial_prompt(
            all_obs, env.episode_info,
            parsed_resources=env.sim.parsed_resources,
        )
        assert f"Gathering takes {gd} ticks" in prompt, prompt
        assert f"Processing takes {pd} ticks" in prompt, prompt
    finally:
        env.teardown()
    print("PASS")
    return True


def main():
    passed = 0
    failed = 0

    for test_fn in [
        test_emit_dispatch_reward_gather_started_credits_GATHER_REWARD,
        test_emit_dispatch_reward_process_started_credits_PROCESS_REWARD,
        test_emit_dispatch_reward_failed_precondition_credits_ACTION_FAILURE_PENALTY,
        test_emit_dispatch_reward_pending_continuation_credits_zero,
        test_emit_dispatch_reward_repel_failure_credits_penalty,
        test_emit_dispatch_reward_canonicalises_move_to_to_move,
        test_should_emit_interrupt_same_kind_continuation_no_false_positive,
        test_should_emit_interrupt_fires_on_interrupted_result,
        test_should_emit_interrupt_from_prior_gates,
        test_interrupted_prior_masked_gather_to_process_penalized_once,
        test_interrupted_prior_deposit_interleaved_penalized_once,
        test_interrupted_prior_move_interleaved_penalized_once,
        test_interrupted_prior_sim_cause_not_penalized,
        test_baseline_and_harness_interrupt_penalties_identical,
        test_should_emit_interrupt_completion_does_not_fire,
        test_should_emit_interrupt_failure_does_not_fire,
        test_emit_interrupt_penalty_only_for_gather_or_process,
        test_interrupt_penalty_scales_with_duration,
        test_interrupt_gather_gather_exploit_nets_nonpositive,
        test_interrupt_move_cancels_gather_emits_penalty,
        test_reward_component_bounds_assertion_fires,
        test_compute_episode_reward_is_shaping_plus_terminal,
        test_game_summary_integrity_is_buffer_gated_and_config_derived,
        test_integrity_rate_consistent_across_surfaces_with_tick_compression,
        test_rulebook_generated_per_episode,
        test_map_geometry_process_offline_uses_doubled_duration,
        test_dropped_sub_terminal_message_label_unchanged_unit,
        test_dropped_sub_terminal_message_label_unchanged_live,
        test_compute_poll_timeout_scales_with_tick_period,
        test_compute_step_reward_total_equals_event_sum,
        test_terminal_reward,
        test_step_reward_gather_credits_GATHER_REWARD,
        test_step_reward_process_credits_PROCESS_REWARD,
        test_step_reward_deposit_full_credits_DEPOSIT_REWARD,
        test_step_reward_deposit_partial_overflow_credits_proportional,
        test_step_reward_deposit_into_full_buffer_credits_zero,
        test_step_reward_action_failure_credits_negative,
        test_step_reward_stale_failure_does_not_repeat_penalty,
        test_step_reward_pending_action_does_not_penalize,
        test_step_reward_failure_after_pending_credits_once,
        test_step_reward_two_simultaneous_failures_credit_each,
        test_step_reward_events_out_records_per_event_breakdown,
        test_step_reward_events_out_default_none_skips_recording,
        test_step_reward_events_out_multi_agent_deposit_emits_per_agent,
        test_format_observation_renders_reward_breakdown_when_provided,
        test_format_observation_omits_breakdown_block_when_empty,
        test_step_reward_interrupted_gather_no_reward,
        test_step_reward_interrupted_process_no_reward,
        test_step_reward_retry_distinguished_by_outcome_tick,
        test_step_reward_does_not_re_credit_other_agents_stale_failures,
        test_step_reward_stale_failure_does_not_repeat_across_tool_calls_integration,
        test_step_reward_observe_only_credits_zero,
        test_step_reward_first_step_no_prev_credits_zero,
        test_step_reward_full_cycle_sums_correctly,
        test_step_reward_multi_agent_deposit_overflow_distributes_credit,
        test_step_reward_multi_agent_deposit_no_overflow_credits_full_for_each,
        test_format_location_on_route_drops_reissue_warning,
        test_format_observation_on_route_drops_zone_field,
        test_initial_prompt_suppresses_tick_compression_callout_when_tc1,
        test_format_observation_renders_recent_commands_and_verbose_base,
        test_node_directory_renders_grouped_by_zone_with_thaw_gates,
        test_initial_prompt_renders_thaw_mechanics_paragraph,
        test_format_map_geometry_drops_zone_xy_and_outpost_xy,
        test_format_available_actions_drops_node_xy,
        test_team_status_drops_xy_uses_zone_or_route_label,
        test_gather_handler_returns_zone_aware_error_for_other_zone_node,
        test_observe_with_out_of_range_agent_id_returns_tool_error,
        test_move_to_with_out_of_range_agent_id_returns_tool_error,
        test_bridge_lifecycle,
        test_manual_step_bridge,
        test_geometry_grounding_in_prompt_and_observation,
        test_synchronous_observe_is_free,
        test_synchronous_long_actions_block,
        test_continuous_long_actions_return_pending,
        test_synchronous_nonblocking_actions_can_overlap,
        test_gather_by_resource_type_resolves_or_rejects,
        test_move_to_dispatched_target_header,
        test_record_command_annotates_location_at_dispatch,
        test_record_command_uses_route_label_when_on_route,
        test_deposit_tool_schema_drops_extraction_depot,
        test_move_to_invalid_target_records_history,
        test_synthetic_splits_and_tasks,
        test_visible_routes_renders_terrain_deltas,
    ]:
        try:
            if test_fn():
                passed += 1
            else:
                failed += 1
        except pytest.skip.Exception as e:
            # A test opted out (e.g. missing baseline dep); count as skipped,
            # not a failure, in the direct-run path too.
            print(f"SKIP: {e}")
        except Exception as e:
            print(f"FAIL: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print(f"\ntest_local: {passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
