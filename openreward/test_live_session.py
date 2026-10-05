"""Real-clock grants, deduplication, cancellation, and atomic replay."""

import json
from pathlib import Path

import pytest

from openreward.live_session import LiveSession
from openreward.python_api import ThawMultiSeat
from openreward import sim_manager

ROOT = Path(__file__).resolve().parents[1]


def test_delayed_ping_receipts_retain_exact_command_and_granted_sender(tmp_path):
    config = tmp_path / "pings.toml"
    config.write_text((ROOT / "episodes/nansen_first_supply.toml").read_text()
                      .replace("[agents.bandwidth]", "[agents.bandwidth]\nping_cost = 1\ndelivery_delay_ticks = 3"))
    session = LiveSession({"sender": [0], "recipient": [1]}, pace_tps=10)
    try:
        session.reset(str(config),42,now=0.)
        for command, word, now in [("look","look",.101),("danger","danger",.201)]:
            session.submit("sender",0,"send_message",{"kind":"ping","ping":word,"to":"1","zone":0},command)
            session.pump(now=now)
        queued = session.observe("sender")["receipts"]
        assert [r["land_tick"] for r in queued] == [2,3]
        assert [r["message_receipts"][0]["receipt"]["status"] for r in queued] == ["queued","queued"]
        assert session.observe("recipient")["receipts"] == []
        session.pump(now=.501,max_ticks=3)
        delivered = session.observe("sender")["receipts"]
        for command, tick in zip(delivered,[2,3]):
            assert [row["receipt"]["tick"] for row in command["message_receipts"]] == [tick,tick]
            assert [row["observed_tick"] for row in command["message_receipts"]] == [tick,tick+3]
            actual = command["message_receipts"][-1]["receipt"]
            assert actual["status"] == "delivered" and actual["delivered_to"] == [1]
            assert actual["cost"] == 0 and actual["delivered_at_tick"] == tick+3
        session.pump(now=1.,max_ticks=4)
        assert not session.observe("sender")["observations"][0].get("message_receipts")
        assert session.observe("sender")["receipts"] == delivered
        assert session.submit("sender",0,"send_message",{"kind":"ping","ping":"look","to":"1","zone":0},"look") == delivered[0]
        session.submit("sender",0,"send_message",{"kind":"ping","ping":"no","to":"1","zone":0,"x":2000.,"y":0.},"refused")
        session.pump(now=1.101,max_ticks=2)
        refused = session.observe("sender")["receipts"][-1]["message_receipts"][0]["receipt"]
        assert refused["status"] == "invalid_target"
        assert refused["cost"] == 0 and refused["delivered_to"] == []
    finally:
        session.close()


def test_quake_is_retained_between_refreshes_only_when_observed(tmp_path):
    from tools.seat.continuous import controller_view

    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build thaw-sim first")
    source = (ROOT / "episodes/quake_repair_dev.toml").read_text().replace("tick = 570", "tick = 6")
    for perception, expected in ((1000., True), (10., False)):
        config = tmp_path / f"quake-{perception}.toml"
        config.write_text(source.replace("perception_range = 1000.0", f"perception_range = {perception}"))
        game = LiveSession({"player": [0]}, pace_tps=10)
        try:
            game.reset(str(config), 42, now=0.)
            assert game.pump(now=1., max_ticks=9) == 9
            frame = game.observe("player")
            assert not frame["observations"][0]["events"], "the event has left the current tick"
            events = controller_view(frame, 0, game.episode_info)["observed_events"]
            quakes = [e for e in events if e.get("effect") == "structure_damage"]
            assert bool(quakes) is expected
            if expected:
                assert len(quakes) == 1
                assert quakes[0]["tick"] == 6 and quakes[0]["zones"] == [1]
            assert game.observe("player")["world_events"] == frame["world_events"]
        finally:
            game.close()


@pytest.fixture
def game(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build thaw-sim first")
    session = LiveSession({"commander": [0, 1], "field": [2]}, pace_tps=10)
    path = tmp_path / "actions.jsonl"
    session.reset(str(ROOT / "episodes/nansen_first_supply.toml"), 42, now=0., record=path)
    yield session, path
    session.close()


def test_submit_and_reconnect_do_not_advance_and_grants_cannot_be_crossed(game):
    session, _ = game
    before = session.observe("commander")
    assert set(before["observations"]) == {0, 1}
    assert set(session.observe("field")["observations"]) == {2}
    receipt = session.submit("commander", 0, "standing_order", {"kind": "supply_trip", "lane": "thermal"}, "one")
    assert receipt == session.submit("commander", 0, "standing_order", {"kind": "supply_trip", "lane": "thermal"}, "one")
    with pytest.raises(ValueError, match="reused"):
        session.submit("commander", 0, "standing_order", {"kind": "supply_trip", "lane": "power"}, "one")
    with pytest.raises(ValueError, match="no grant"):
        session.submit("field", 0, "cancel_order", {}, "bad")
    assert session.observe("commander")["tick"] == before["tick"] == 1
    assert session.pump(now=.05) == 0
    assert session.pump(now=.101) == 1
    assert 0 in session.observe("commander")["orders"]
    assert session.observe("field")["orders"] == {}
    session.submit("commander", 0, "cancel_order", {}, "cancel")
    session.pump(now=.201)
    assert session.observe("commander")["orders"] == {}
    assert session.observe("commander")["receipts"][-1]["land_tick"] == 3


def test_recorded_atomic_actions_replay_the_same_filtered_world(game):
    session, path = game
    session.submit("commander", 0, "standing_order", {"kind": "supply_trip", "lane": "thermal"}, "supply")
    assert session.pump(now=10., max_ticks=12) == 12
    actual = session.observe("commander")
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert rows[0]["version"] == 3
    with ThawMultiSeat() as replay:
        state = replay.reset(str(ROOT / "episodes/nansen_first_supply.toml"), 42)
        for row in rows[1:]:
            state = replay.step({int(k): v for k, v in row["actions"].items()})
            assert state.tick == row["tick"]
        assert state.observations[0] == actual["observations"][0]
        assert state.observations[1] == actual["observations"][1]


def test_hidden_or_malformed_targets_are_rejected_before_queueing(game):
    session, _ = game
    with pytest.raises(ValueError, match="not currently offered"):
        session.submit("commander", 0, "repair", {"target": 999999}, "hidden")
    with pytest.raises(ValueError):
        session.submit("commander", 0, "build", {"x": float("nan"), "y": 0.}, "nan")
    assert session.observe("commander")["receipts"] == []


def test_ready_clock_starts_once_and_radio_does_not_cancel_work(tmp_path):
    session = LiveSession({"commander": [0, 1]}, pace_tps=10)
    try:
        session.reset(str(ROOT / "episodes/nansen_first_supply.toml"), 42,
                      now=0., start_immediately=False)
        assert not session.started
        assert session.observe("commander")["tick"] == 1
        session.start_clock(now=0.)
        with pytest.raises(RuntimeError, match="once"):
            session.start_clock(now=0.)
        session.submit("commander", 0, "standing_order", {"kind": "supply_trip", "lane": "thermal"}, "work")
        session.pump(now=.101)
        session.submit("commander", 0, "send_message", {"to": 1, "kind": "note", "note": "Returning with samples."}, "radio")
        session.pump(now=.301)
        frame = session.observe("commander")
        assert 0 in frame["orders"]
        assert frame["radio"][0]["payload"] == {"Note": {"text": "Returning with samples."}}
        assert frame["radio"][0]["received_tick"] >= frame["radio"][0]["tick"]
        assert frame["known_nodes"]
    finally:
        session.close()


def test_continuous_transport_resends_results_and_retains_scientist_at_issue(game):
    from tools.seat.continuous import ControllerSeat
    from tools.baselines import seat_protocol as sp
    session, _ = game
    seat = ControllerSeat(session, "commander")
    sent = []
    seat.server.send = lambda route, text: sent.append(json.loads(text))
    try:
        seat.attached = True
        seat.hello()
        seat.refresh(force=True)
        assert all(not sp.validate_server(message) for message in sent)
        view = next(m["obs"] for m in sent if m["type"] == "view")
        assert {row["scientist"] for row in view["controlled_scientists"]} == {0, 1}
        assert 2 not in {row["scientist"] for row in view["controlled_scientists"]}
        assert view["controlled_scientists"][0]["position"] == session.observe("commander")["observations"][0]["self_state"]["position"]
        old = seat.turn_id
        command = {"type": "command", "turn_id": old, "tool": "standing_order",
                   "arguments": {"kind": "supply_trip", "lane": "thermal"}, "source": "bot"}
        seat.selected = 1
        seat._command(command)
        assert session.observe("commander")["receipts"][-1]["request"]["scientist"] == 0
        first = sent[-4] if sent[-4]["type"] == "result" else next(m for m in sent if m["type"] == "result")
        seat._command(command)
        assert sent[-1]["type"] == "result"
        assert sent[-1]["content"] == first["content"]
        assert len(session.observe("commander")["receipts"]) == 1
    finally:
        seat.close()

def test_saved_continuous_record_replays_and_refuses_changed_inputs(game, tmp_path):
    from openreward.live_record import replay, check_inputs
    session, path = game
    session.submit("commander", 0, "gather", {
        "resource_node": session.observe("commander")["observations"][0]["available_actions"]["can_gather"][0]["node_id"]}, "gather")
    session.pump(now=1., max_ticks=8)
    session.close()
    assert replay(path)["replay"] == "passed"
    header = json.loads(path.read_text().splitlines()[0])
    different = tmp_path / "different.toml"
    different.write_text(header["config"] + "\n# changed\n")
    with pytest.raises(ValueError, match="config differs"):
        check_inputs(header, different, 42)
