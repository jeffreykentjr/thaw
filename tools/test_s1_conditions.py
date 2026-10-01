"""S1 communication manifests, scripted plan, and free wire receipts."""

from __future__ import annotations

from pathlib import Path
import tomllib

import pytest

from openreward.sim_manager import SimManager, _find_thaw_sim_binary
from openreward.zmq_bridge import ZmqBridge
from tools import scenario_manifest as scenario
from tools.experiments.run_s1_scripted import ARMS, plan

ROOT = Path(__file__).resolve().parents[1]


def test_ordered_channel_bandwidth_and_decision_gap_have_matched_null():
    resolved = {
        arm: scenario.resolve(ROOT / path, allow_unadmitted_dev=True)
        for arm, path in ARMS.items()
    }
    for arm, reference in (("lev_channel", "foglev_1x"),
                           ("null_channel", "fogm3_1x")):
        with (ROOT / "episodes" / f"{reference}.toml").open("rb") as source:
            assert resolved[arm]["config"] == tomllib.load(source)
        assert [item["kind"] for item in resolved[arm]["ordered_modifiers"]] == [
            "fog", "message_channel", "message_bandwidth", "decision_latency",
        ]
        assert resolved[arm]["controller_settings"] == {
            "channel_enabled": True, "action_interval_ticks": 16,
            "action_interval_scope": "per_agent", "action_interval_jitter_cv": 0.5,
        }
        assert plan(arm, 1)["controller"] == "Rc"
    for arm, parent in (("lev_silent", "lev_channel"),
                        ("null_silent", "null_channel")):
        assert resolved[arm]["config"]["agents"]["bandwidth"]["max"] == 0
        assert resolved[arm]["controller_settings"]["channel_enabled"] is False
        assert resolved[arm]["config"]["fauna"] == resolved[parent]["config"]["fauna"]
        assert resolved[arm]["config"]["map"] == resolved[parent]["config"]["map"]
        assert plan(arm, 1)["controller"] == "Rm"
    assert all(not result["benchmark_admitted"] for result in resolved.values())


def test_channel_reenable_restores_last_declared_budget_and_invalid_values_fail():
    config = {"agents": {"bandwidth": {"max": 10, "refill_per_tick": 1}}}
    controls = {}
    channel = {"enabled": True, "budget": config["agents"]["bandwidth"].copy()}
    apply = lambda modifier: scenario._apply_modifier(
        config, modifier, Path("test.toml"), controls, channel,
    )
    apply({"kind": "message_channel", "enabled": False})
    apply({"kind": "message_bandwidth", "max": 3, "refill_per_tick": 0})
    assert config["agents"]["bandwidth"]["max"] == 0
    apply({"kind": "message_channel", "enabled": True})
    assert config["agents"]["bandwidth"] == {"max": 3, "refill_per_tick": 0}
    with pytest.raises(scenario.ScenarioError, match="boolean"):
        apply({"kind": "message_channel", "enabled": 1})
    with pytest.raises(scenario.ScenarioError, match="jitter_cv"):
        apply({"kind": "decision_latency", "ticks": 16,
               "scope": "per_agent", "jitter_cv": float("nan")})
    with pytest.raises(scenario.ScenarioError, match="scope"):
        apply({"kind": "decision_latency", "ticks": 16,
               "scope": "team", "jitter_cv": 0.5})


def _note(target):
    return {"SendMessage": {
        "message": {"sender": 0, "tick": 0,
                    "payload": {"Note": {"text": "S1 receipt probe"}}},
        "target": target,
    }}


def _send_and_observe(config: Path, target) -> tuple[dict, dict, dict]:
    sim = SimManager(config, tick_rate=60, realtime=False, synchronous=True, seed=7)
    sim.start()
    bridge = None
    try:
        bridge = ZmqBridge(sim.ports)
        bridge.register_all(sim.agent_count)
        assert bridge.request_advance_ticks(1)["status"] == "ok"
        bridge.wait_for_requested_tick(timeout=15)
        bridge.send_action(0, _note(target))
        assert bridge.request_advance_ticks(1)["status"] == "ok"
        bridge.wait_for_requested_tick(timeout=15)
        return tuple(bridge.get_observation_at_tick(seat, 2) for seat in range(3))
    finally:
        if bridge is not None:
            bridge.close()
        sim.stop()


def test_direct_broadcast_and_disabled_channel_receipts(tmp_path):
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    channel = tmp_path / "channel.toml"
    silent = tmp_path / "silent.toml"
    null = tmp_path / "null.toml"
    for path, arm in ((channel, "lev_channel"), (silent, "lev_silent"),
                      (null, "null_channel")):
        scenario.materialize(scenario.resolve(ROOT / ARMS[arm],
                                              allow_unadmitted_dev=True), path)
    direct = _send_and_observe(channel, {"Agent": 1})
    receipt = direct[0]["message_receipts"][0]
    assert (receipt["status"], receipt["cost"], receipt["delivered_to"]) == (
        "delivered", 1, [1],
    )
    assert len(direct[1]["messages"]) == 1
    assert direct[2]["messages"] == []
    broadcast = _send_and_observe(null, "Broadcast")
    receipt = broadcast[0]["message_receipts"][0]
    assert receipt["status"] == "delivered"
    assert receipt["delivered_to"] == [1, 2]
    assert all(len(obs["messages"]) == 1 for obs in broadcast[1:])
    blocked = _send_and_observe(silent, {"Agent": 1})
    receipt = blocked[0]["message_receipts"][0]
    assert (receipt["status"], receipt["cost"], receipt["delivered_to"]) == (
        "no_bandwidth", 0, [],
    )
    assert blocked[1]["messages"] == []
