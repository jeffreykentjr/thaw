"""Free two-seat checks for the opt-in shared team marker."""

from __future__ import annotations

import os
import json
from pathlib import Path
import sys
import time

import pytest
import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sim_binary() -> Path | None:
    explicit = os.environ.get("THAW_SIM_BINARY")
    candidates = [Path(explicit)] if explicit else [
        ROOT / "target/debug/thaw-sim", ROOT / "target/release/thaw-sim"]
    return next((path for path in candidates if path.is_file()), None)


def _config(tmp_path: Path, *, enabled: bool, ttl_ticks: int = 4) -> Path:
    config = toml.load(ROOT / "episodes/level0_1x.toml")
    config["max_ticks"] = 80
    config["agents"]["perception_range"] = 1.0
    config["params"]["movement_speed"] = 10000.0
    if enabled:
        config["team_markers"] = {"ttl_ticks": ttl_ticks}
    path = tmp_path / ("markers.toml" if enabled else "legacy.toml")
    path.write_text(toml.dumps(config))
    return path


def _step(bridge, count: int = 1) -> tuple[dict, dict]:
    response = bridge.request_advance_ticks(count)
    assert response["status"] == "ok", response
    tick = bridge.requested_tick
    bridge.wait_for_observations_at_tick(tick, [0, 1], timeout=15)
    return tuple(bridge.get_observation_at_tick(seat, tick) for seat in (0, 1))


def _step_for_action(bridge, seat: int, action_type: str) -> tuple[dict, dict]:
    seen = []
    for _ in range(3):
        observations = _step(bridge)
        obs = observations[seat]
        outcome = obs["last_action_outcome"]
        seen.append((obs["tick"], outcome))
        if (outcome["action_submitted"]["action_type"] == action_type
                and outcome["outcome_tick"] == obs["tick"]):
            return observations
    pytest.fail(f"{action_type} did not land within three ticks: {seen}")


def _run(config: Path, check) -> None:
    from openreward.sim_manager import SimManager
    from openreward.zmq_bridge import ZmqBridge

    sim = SimManager(config, tick_rate=60, realtime=False, synchronous=True)
    sim.start()
    bridge = None
    try:
        bridge = ZmqBridge(sim.ports)
        bridge.register_all(sim.agent_count)
        check(bridge)
    finally:
        if bridge is not None:
            bridge.close()
        sim.stop()


def test_cross_zone_team_marker_update_and_expiry(tmp_path, monkeypatch):
    binary = _sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))

    def check(bridge):
        first = _step(bridge)
        assert all(obs["available_actions"]["can_set_team_marker"] == {
            "ttl_ticks": 4, "max_text_bytes": 64} for obs in first)
        assert all("team_markers" not in obs for obs in first)

        bridge.send_action(1, {"Move": {"target": {"x": -120.0, "y": 60.0}}})
        for _ in range(20):
            _, remote = _step(bridge)
            if (remote["self_state"]["location"]["kind"] == "in_zone"
                    and remote["self_state"]["current_zone"] == 1):
                break
        else:
            pytest.fail("scientist 1 did not reach zone 1")
        assert {zone["zone_id"] for zone in remote["visible_zones"]} == {1}

        bridge.send_action(0, {"SetTeamMarker": {"text": "supply route open"}})
        owner, teammate = _step(bridge)
        expected = {"owner": 0, "zone_id": 0, "text": "supply route open",
                    "updated_tick": owner["tick"], "age_ticks": 0,
                    "ticks_remaining": 4}
        assert owner["team_markers"] == [expected]
        assert teammate["team_markers"] == [expected]
        deadline = time.monotonic() + 2
        state = bridge.get_latest_global_state()
        while state is None and time.monotonic() < deadline:
            time.sleep(0.01)
            state = bridge.get_latest_global_state()
        assert state is not None
        assert "supply route open" not in json.dumps(state)

        bridge.send_action(0, {"SetTeamMarker": {"text": "route closed"}})
        owner, teammate = _step(bridge)
        assert len(owner["team_markers"]) == len(teammate["team_markers"]) == 1
        assert teammate["team_markers"][0]["text"] == "route closed"
        assert teammate["team_markers"][0]["updated_tick"] == owner["tick"]
        bridge.send_action(0, {"SetTeamMarker": {"text": "x" * 65}})
        rejected, teammate = _step(bridge)
        assert rejected["last_action_outcome"]["result"] == "invalid"
        assert teammate["team_markers"][0]["text"] == "route closed"
        assert teammate["team_markers"][0]["age_ticks"] == 1
        _, aged = _step(bridge, 2)
        assert aged["team_markers"][0]["age_ticks"] == 3
        assert aged["team_markers"][0]["ticks_remaining"] == 1
        owner, teammate = _step(bridge)
        assert "team_markers" not in owner
        assert "team_markers" not in teammate

    _run(_config(tmp_path, enabled=True), check)


def test_two_seats_claim_release_and_expire_task(tmp_path, monkeypatch):
    binary = _sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))

    def check(bridge):
        _step(bridge)
        bridge.send_action(1, {"Move": {"target": {"x": -120.0, "y": 60.0}}})
        for _ in range(20):
            _, remote = _step(bridge)
            if (remote["self_state"]["location"]["kind"] == "in_zone"
                    and remote["self_state"]["current_zone"] == 1):
                break
        else:
            pytest.fail("scientist 1 did not reach zone 1")
        assert {zone["zone_id"] for zone in remote["visible_zones"]} == {1}
        bridge.send_action(0, {"SetTeamMarker": {"text": "restore power"}})
        owner, teammate = _step(bridge)
        assert all(row["team_markers"][0]["text"] == "restore power"
                   for row in (owner, teammate))
        task = {"owner": 0, "updated_tick": owner["team_markers"][0]["updated_tick"]}
        claim_task = {**task, "text": "restore power"}
        bridge.send_action(1, {"ClaimTeamTask": claim_task})
        owner, teammate = _step(bridge)
        assert all(row["team_markers"][0]["claimed_by"] == 1
                   for row in (owner, teammate))
        bridge.send_action(0, {"ClaimTeamTask": claim_task})
        owner, teammate = _step_for_action(bridge, 0, "claim_team_task")
        assert owner["last_action_outcome"]["result"] == "invalid"
        assert owner["team_markers"][0]["claimed_by"] == 1
        bridge.send_action(0, {"ReleaseTeamTask": task})
        owner, _ = _step_for_action(bridge, 0, "release_team_task")
        assert owner["last_action_outcome"]["result"] == "invalid"
        bridge.send_action(1, {"ReleaseTeamTask": task})
        owner, teammate = _step(bridge)
        assert all("claimed_by" not in row["team_markers"][0]
                   for row in (owner, teammate))
        bridge.send_action(1, {"ClaimTeamTask": claim_task})
        owner, teammate = _step(bridge)
        assert all(row["team_markers"][0]["claimed_by"] == 1
                   for row in (owner, teammate))
        bridge.send_action(0, {"SetTeamMarker": {"text": "repair thermal"}})
        owner, teammate = _step(bridge)
        assert all("claimed_by" not in row["team_markers"][0]
                   for row in (owner, teammate))
        bridge.send_action(0, {"ClaimTeamTask": claim_task})
        _, teammate = _step_for_action(bridge, 0, "claim_team_task")
        assert "claimed_by" not in teammate["team_markers"][0]
        _, teammate = _step(bridge, teammate["team_markers"][0]["ticks_remaining"])
        assert "team_markers" not in teammate
        bridge.send_action(0, {"ClaimTeamTask": claim_task})
        owner, _ = _step_for_action(bridge, 0, "claim_team_task")
        assert owner["last_action_outcome"]["result"] == "invalid"

    _run(_config(tmp_path, enabled=True, ttl_ticks=16), check)


def test_default_episode_rejects_marker_and_keeps_legacy_wire(tmp_path, monkeypatch):
    binary = _sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))

    def check(bridge):
        first = _step(bridge)
        assert all("can_set_team_marker" not in obs["available_actions"]
                   and "team_markers" not in obs for obs in first)
        bridge.send_action(0, {"SetTeamMarker": {"text": "should fail"}})
        owner, teammate = _step(bridge)
        assert owner["last_action_outcome"]["result"] == "invalid"
        assert "team markers are disabled" in owner["last_action_outcome"]["detail"]
        assert "team_markers" not in owner
        assert "team_markers" not in teammate

    _run(_config(tmp_path, enabled=False), check)


def test_quarantine_cannot_use_marker_to_bypass_message_block(tmp_path, monkeypatch):
    binary = _sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))
    config = toml.load(ROOT / "episodes/test_corruption_quarantine.toml")
    config["team_markers"] = {"ttl_ticks": 20}
    path = tmp_path / "quarantine_markers.toml"
    path.write_text(toml.dumps(config))

    def check(bridge):
        _step(bridge)
        bridge.send_action(0, {"Quarantine": {"target": 1}})
        for _ in range(12):
            _, target = _step(bridge)
            if any(row["agent_id"] == 1 and row["until_tick"] is not None
                   for row in target["quarantined_until"]):
                break
        else:
            pytest.fail("quarantine did not start")
        assert "can_set_team_marker" not in target["available_actions"]
        bridge.send_action(1, {"SetTeamMarker": {"text": "bypass"}})
        _, target = _step(bridge)
        assert target["last_action_outcome"]["result"] == "invalid"
        assert "quarantined" in target["last_action_outcome"]["detail"]
        assert "team_markers" not in target

    _run(path, check)


def test_public_tool_reaches_marker_and_model_text(tmp_path, monkeypatch):
    binary = _sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))
    from openreward.server import ThawEnvironment
    sys.path.insert(0, str(ROOT / "tools/baselines"))
    import llm_agent

    env = ThawEnvironment(task_spec={
        "config": str(_config(tmp_path, enabled=True)),
        "tick_rate": 60,
        "realtime": False,
        "synchronous": True,
        "sync_action_mode": "nonblocking",
    })
    env.setup()
    try:
        active = llm_agent.build_tools(
            2, synchronous=True, sync_tool_mode="nonblocking",
            team_markers=env.sim._parsed_config["team_markers"],
        )
        assert {"set_team_marker", "claim_team_task", "release_team_task"} <= {
            tool["function"]["name"] for tool in active}
        assert "set_team_marker" in {tool["function"]["name"] for tool in (
            llm_agent.build_tools(
                2, synchronous=True, sync_tool_mode="nonblocking",
                controlled_agent_id=0,
                team_markers=env.sim._parsed_config["team_markers"],
            ))}
        assert "set_team_marker" not in {tool["function"]["name"] for tool in (
            llm_agent.build_tools(2, synchronous=True, sync_tool_mode="nonblocking"))}
        result, _ = llm_agent.dispatch_tool_call(
            env, "set_team_marker", {"agent_id": 0, "text": "supply route open"})
        assert result.metadata["action_result"] == "success", result.metadata
        assert "TEAM MARKERS:" in result.blocks[0].text
        assert 'Agent 0 at Z0: "supply route open"' in result.blocks[0].text
        assert env.bridge.get_latest_observation(1)["team_markers"][0]["text"] == (
            "supply route open")
        task_tick = env.bridge.get_latest_observation(1)["team_markers"][0]["updated_tick"]
        claimed, _ = llm_agent.dispatch_tool_call(
            env, "claim_team_task", {"agent_id": 1, "owner": 0,
                                     "updated_tick": task_tick,
                                     "text": "supply route open"})
        assert claimed.metadata["action_result"] == "success", claimed.metadata
        assert env.bridge.get_latest_observation(0)["team_markers"][0]["claimed_by"] == 1
        released, _ = llm_agent.dispatch_tool_call(
            env, "release_team_task", {"agent_id": 1, "owner": 0,
                                       "updated_tick": task_tick})
        assert released.metadata["action_result"] == "success", released.metadata
        stale, _ = llm_agent.dispatch_tool_call(
            env, "claim_team_task", {"agent_id": 1, "owner": 0,
                                     "updated_tick": task_tick, "text": "different task"})
        assert stale.metadata["action_result"] == "rejected"
        rejected, _ = llm_agent.dispatch_tool_call(
            env, "set_team_marker", {"agent_id": 0, "text": "é" * 33})
        assert rejected.metadata["action_result"] == "rejected"
        assert env.bridge.get_latest_observation(0)["team_markers"][0]["text"] == (
            "supply route open")
    finally:
        env.teardown()


def test_human_seat_projection_keeps_only_the_filtered_marker():
    sys.path.insert(0, str(ROOT / "tools/baselines"))
    import human_seat
    import seat_protocol

    obs = json.loads((ROOT / "thaw-sim/tests/fixtures/p4/member_observation.json").read_text())
    marker = {"owner": 1, "zone_id": 3, "text": "route closed",
              "updated_tick": obs["tick"] - 2, "age_ticks": 2,
              "ticks_remaining": 2, "claimed_by": 0}
    obs["team_markers"] = [dict(marker, hidden_resource="never copy this")]
    obs["available_actions"]["can_set_team_marker"] = {
        "ttl_ticks": 4, "max_text_bytes": 64}

    class Env:
        episode_info = {"params": {"tick_compression": 1.0}}
        fog_tracker = None

        def __init__(self):
            self.bridge = self

        def get_all_latest(self):
            return {0: obs}

        def fog_views_active(self):
            return False

        def commanded_target_zones(self, agent_id=None):
            return {}

        def command_history(self, agent_id=None):
            return []

    view = human_seat.build_seat_view(Env(), 0)
    assert view["team_markers"] == [marker]
    assert view["available_actions"]["can_set_team_marker"] == {
        "ttl_ticks": 4, "max_text_bytes": 64}
    assert seat_protocol.validate_server({
        "type": "view", "seq": 1, "tick": obs["tick"], "obs": view}) == []


@pytest.mark.parametrize("action_type", [
    "set_team_marker", "claim_team_task", "release_team_task",
])
def test_board_outcome_does_not_erase_an_inflight_move_target(action_type):
    from openreward.server import ThawEnvironment

    env = ThawEnvironment(task_spec={})
    env._commanded_target_zones[0] = 2
    env._reconcile_commanded_target_zones({0: {
        "self_state": {"location": {"kind": "on_route", "route_id": 0}},
        "last_action_outcome": {
            "action_executed": {"action_type": action_type},
            "result": "success",
        },
    }})
    assert env._commanded_target_zones == {0: 2}
    env._reconcile_commanded_target_zones({0: {
        "self_state": {"location": {"kind": "in_zone", "zone_id": 2}},
        "last_action_outcome": {
            "action_executed": {"action_type": action_type},
            "result": "success",
        },
    }})
    assert env._commanded_target_zones == {}
