"""K5 ordered fog and message-bandwidth scenario modifiers."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import scenario_manifest as scenario  # noqa: E402

COMBINED = ROOT / "scenarios/p2_b1a_fog_bandwidth_dev.toml"
TRANSPORT = ROOT / "scenarios/p2_b1a_fog_bandwidth_transport_dev.toml"
PLAIN = ROOT / "scenarios/p2_b1a_short_dev.toml"


def _mini_root(tmp_path: Path) -> Path:
    root = tmp_path / "mini"
    (root / "episodes").mkdir(parents=True)
    (root / "thaw-sim/content").mkdir(parents=True)
    (root / "episodes/deplete_1x.toml").write_bytes(
        (ROOT / "episodes/deplete_1x.toml").read_bytes())
    (root / "thaw-sim/content/registry_v1.toml").write_bytes(
        (ROOT / "thaw-sim/content/registry_v1.toml").read_bytes())
    return root


def _manifest(modifiers: list[dict], *, extends: str | None = None) -> str:
    header = 'schema_version = 1\nid = "test"\n'
    header += (f'extends = "{extends}"\n' if extends else
               'episode = "episodes/deplete_1x.toml"\n')
    return header + "".join("\n[[modifiers]]\n" + "\n".join(
        f'{key} = {json.dumps(value)}' for key, value in modifier.items()) + "\n"
        for modifier in modifiers)


FOG = {"kind": "fog", "range": 60.0, "noise_range": 10000.0}
BANDWIDTH = {"kind": "message_bandwidth", "max": 2,
             "refill_per_tick": 0, "refill_every_ticks": 10}


def test_combined_condition_is_unadmitted_and_changes_both_axes():
    combined = scenario.resolve(COMBINED, allow_unadmitted_dev=True)
    plain = scenario.resolve(PLAIN, allow_unadmitted_dev=True)
    assert combined["card_status"] == "effective_config_differs_from_card"
    assert combined["benchmark_admitted"] is False
    assert [m["kind"] for m in combined["ordered_modifiers"]] == [
        "fog", "message_bandwidth"]
    assert combined["config"]["agents"]["perception_range"] == 60.0
    assert combined["config"]["agents"]["perception_noise_range"] == 10000.0
    assert combined["config"]["agents"]["bandwidth"] == {
        "max": 2, "refill_per_tick": 0, "refill_every_ticks": 10}
    assert combined["config_sha256"] != plain["config_sha256"]
    assert combined["scenario_sha256"] != plain["scenario_sha256"]


def test_modifier_order_is_in_scenario_hash_and_later_value_wins(tmp_path):
    root = _mini_root(tmp_path)
    forward = root / "forward.toml"
    reverse = root / "reverse.toml"
    forward.write_text(_manifest([FOG, BANDWIDTH]))
    reverse.write_text(_manifest([BANDWIDTH, FOG]))
    a = scenario.resolve(forward, root=root, allow_unadmitted_dev=True)
    b = scenario.resolve(reverse, root=root, allow_unadmitted_dev=True)
    assert a["config"] == b["config"]
    assert a["config_sha256"] == b["config_sha256"]
    assert a["scenario_sha256"] != b["scenario_sha256"]

    child = root / "child.toml"
    child.write_text(_manifest([dict(FOG, range=40.0)], extends="forward.toml"))
    c = scenario.resolve(child, root=root, allow_unadmitted_dev=True)
    assert c["config"]["agents"]["perception_range"] == 40.0
    assert c["config"]["agents"]["bandwidth"]["max"] == 2
    assert [m["kind"] for m in c["ordered_modifiers"]] == [
        "fog", "message_bandwidth", "fog"]


def test_invalid_modifier_fails_before_materialization(tmp_path):
    root = _mini_root(tmp_path)
    manifest = root / "bad.toml"
    manifest.write_text(_manifest([dict(FOG, range=-1.0)]))
    with pytest.raises(scenario.ScenarioError, match="positive finite f32"):
        scenario.resolve(manifest, root=root, allow_unadmitted_dev=True)
    manifest.write_text(_manifest([dict(FOG, range=1e100)]))
    with pytest.raises(scenario.ScenarioError, match="positive finite f32"):
        scenario.resolve(manifest, root=root, allow_unadmitted_dev=True)
    manifest.write_text(_manifest([dict(BANDWIDTH, refill_every_ticks=0)]))
    with pytest.raises(scenario.ScenarioError, match="invalid"):
        scenario.resolve(manifest, root=root, allow_unadmitted_dev=True)
    manifest.write_text(_manifest([dict(BANDWIDTH, max=2**32)]))
    with pytest.raises(scenario.ScenarioError, match="invalid"):
        scenario.resolve(manifest, root=root, allow_unadmitted_dev=True)
    manifest.write_text(_manifest([{"kind": "unknown"}]))
    with pytest.raises(scenario.ScenarioError, match="unsupported modifier"):
        scenario.resolve(manifest, root=root, allow_unadmitted_dev=True)


def test_transport_modifiers_compose_in_order_and_restore_channel_budget(tmp_path):
    result = scenario.resolve(TRANSPORT, allow_unadmitted_dev=True)
    assert not result["benchmark_admitted"]
    assert [item["kind"] for item in result["ordered_modifiers"]] == [
        "fog", "message_bandwidth", "message_transport_delay", "message_loss",
    ]
    assert result["config"]["agents"]["bandwidth"] == {
        "max": 2, "refill_per_tick": 0, "refill_every_ticks": 10,
        "delivery_delay_ticks": 2, "drop_chance": 1.0,
    }
    root = _mini_root(tmp_path)
    manifest = root / "ordered.toml"
    manifest.write_text(_manifest([
        BANDWIDTH, {"kind": "message_transport_delay", "ticks": 2},
        {"kind": "message_loss", "chance": 1.0},
        {"kind": "message_channel", "enabled": False},
        {"kind": "message_transport_delay", "ticks": 0},
        {"kind": "message_loss", "chance": 0.25},
        {"kind": "message_channel", "enabled": True},
    ]))
    restored = scenario.resolve(manifest, root=root, allow_unadmitted_dev=True)
    assert restored["config"]["agents"]["bandwidth"] == {
        "max": 2, "refill_per_tick": 0, "refill_every_ticks": 10,
        "delivery_delay_ticks": 0, "drop_chance": 0.25,
    }


@pytest.mark.parametrize("modifier,detail", [
    ({"kind": "message_transport_delay", "ticks": True}, "integer from 0 to 120"),
    ({"kind": "message_transport_delay", "ticks": -1}, "integer from 0 to 120"),
    ({"kind": "message_transport_delay", "ticks": 121}, "integer from 0 to 120"),
    ({"kind": "message_transport_delay", "ticks": 1.5}, "integer from 0 to 120"),
    ({"kind": "message_transport_delay", "ticks": 2, "extra": 1}, "needs ticks"),
    ({"kind": "message_loss", "chance": True}, "finite from 0 to 1"),
    ({"kind": "message_loss", "chance": -0.1}, "finite from 0 to 1"),
    ({"kind": "message_loss", "chance": 1.1}, "finite from 0 to 1"),
    ({"kind": "message_loss", "chance": 10**400}, "finite from 0 to 1"),
    ({"kind": "message_loss", "chance": float("nan")}, "finite from 0 to 1"),
    ({"kind": "message_loss", "chance": float("inf")}, "finite from 0 to 1"),
    ({"kind": "message_loss", "chance": 0.5, "extra": 1}, "needs chance"),
])
def test_invalid_transport_modifier_is_rejected(modifier, detail):
    config = {"agents": {"bandwidth": {"max": 10, "refill_per_tick": 1}}}
    channel = {"enabled": True, "budget": config["agents"]["bandwidth"].copy()}
    with pytest.raises(scenario.ScenarioError, match=detail):
        scenario._apply_modifier(config, modifier, Path("test.toml"), {}, channel)


def _sim_binary() -> Path | None:
    explicit = os.environ.get("THAW_SIM_BINARY")
    candidates = [Path(explicit)] if explicit else [
        ROOT / "target/debug/thaw-sim", ROOT / "target/release/thaw-sim",
    ]
    return next((path for path in candidates if path.is_file()), None)


def _first_observation(config: Path, *, send_expensive_note: bool = False) -> dict:
    from openreward.sim_manager import SimManager
    from openreward.zmq_bridge import ZmqBridge

    sim = SimManager(config, tick_rate=60, realtime=False, synchronous=True)
    sim.start()
    bridge = None
    try:
        bridge = ZmqBridge(sim.ports)
        bridge.register_all(sim.agent_count)
        advance = bridge.request_advance_ticks(1)
        assert advance["status"] == "ok", advance
        bridge.wait_for_requested_tick(timeout=15)
        first = bridge.get_latest_observation(0)
        assert first is not None
        if not send_expensive_note:
            return first
        note = "ore at zone 3, going there now".ljust(40, ".")
        bridge.send_action(0, {"SendMessage": {
            "message": {"sender": 0, "tick": 0, "payload": {"Note": {"text": note}}},
            "target": {"Agent": 1}}})
        advance = bridge.request_advance_ticks(1)
        assert advance["status"] == "ok", advance
        bridge.wait_for_requested_tick(timeout=15)
        second = bridge.get_latest_observation(0)
        assert second is not None
        return {"first": first, "second": second}
    finally:
        if bridge is not None:
            bridge.close()
        sim.stop()


def test_free_combined_condition_changes_visibility_and_message_budget(tmp_path,
                                                                        monkeypatch):
    binary = _sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))
    plain = tmp_path / "plain.toml"
    combined = tmp_path / "combined.toml"
    scenario.materialize(scenario.resolve(PLAIN, allow_unadmitted_dev=True), plain)
    scenario.materialize(scenario.resolve(COMBINED, allow_unadmitted_dev=True), combined)
    base_obs = _first_observation(plain)
    changed = _first_observation(combined, send_expensive_note=True)
    fog_obs = changed["first"]
    assert len(fog_obs["visible_resources"]) < len(base_obs["visible_resources"])
    assert base_obs["self_state"]["bandwidth_remaining"] == 10
    assert fog_obs["self_state"]["bandwidth_remaining"] == 2
    receipts = changed["second"]["message_receipts"]
    assert len(receipts) == 1
    assert receipts[0]["status"] == "no_bandwidth"


def test_free_combined_transport_delays_then_drops_and_replays_after_restore(
        tmp_path, monkeypatch):
    binary = _sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    monkeypatch.setenv("THAW_SIM_BINARY", str(binary.resolve()))
    from openreward.python_api import ThawMultiSeat

    result = scenario.resolve(TRANSPORT, allow_unadmitted_dev=True)
    config = tmp_path / "combined_transport.toml"
    scenario.materialize(result, config)
    with ThawMultiSeat() as env:
        first = env.reset(str(config), seed=result["seed"])
        assert first.observations[0]["self_state"]["bandwidth_remaining"] == 2
        assert first.observations[0]["visible_resources"] == []
        budget = env.episode_info["bandwidth_budget"]
        assert budget["delivery_delay_ticks"] == 2
        assert budget["drop_chance"] == 1.0

        note = {"SendMessage": {
            "message": {"sender": 0, "tick": first.tick,
                        "payload": {"Note": {"text": "delayed route"}}},
            "target": {"Agent": 1},
        }}
        sent = env.step({0: note, 1: "Noop"})
        assert sent.observations[0]["message_receipts"][0]["status"] == "queued"
        assert sent.observations[0]["message_receipts"][0]["cost"] == 1
        assert sent.observations[0]["self_state"]["bandwidth_remaining"] == 1
        assert sent.observations[1]["messages"] == []
        saved = env.save_snapshot()

        def continue_run():
            waiting = env.step({0: "Noop", 1: "Noop"})
            assert waiting.observations[0].get("message_receipts", []) == []
            assert waiting.observations[1]["messages"] == []
            arrived = env.step({0: "Noop", 1: "Noop"})
            receipt = arrived.observations[0]["message_receipts"][0]
            assert receipt["status"] == "dropped"
            assert receipt["cost"] == 0
            assert receipt["delivered_to"] == []
            assert arrived.observations[1]["messages"] == []
            return waiting, arrived

        original = continue_run()
        assert env.restore_snapshot(saved) == sent
        assert continue_run() == original
