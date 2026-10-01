"""ZmqBridge counts the actions it sends and puts the count on advance_ticks,
and keeps every delivered message and receipt until the controller reads it.

The sim waits for that many action messages before running the requested
ticks, so an action sent just before an advance cannot land a tick late
(issue #292). A message is in one tick's observation only, so the bridge
copies each observation's messages and receipts into a per-agent unread
queue. The unit tests use fake sockets; the live tests run the real sim
binary and skip when none is built.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from zmq_bridge import ZmqBridge  # noqa: E402


class FakeSocket:
    def __init__(self, replies=()):
        self.sent = []
        self.replies = list(replies)

    def send(self, payload):
        self.sent.append(payload)

    def recv(self):
        return json.dumps(self.replies.pop(0)).encode()


def fake_bridge(replies=()):
    bridge = ZmqBridge.__new__(ZmqBridge)
    bridge._ctrl_lock = threading.Lock()
    bridge._act_lock = threading.Lock()
    bridge._actions_sent = 0
    bridge._requested_tick = 0
    bridge._act = FakeSocket()
    bridge._ctrl = FakeSocket(replies)
    bridge._init_unread()
    return bridge


def test_advance_ticks_carries_the_number_of_actions_sent():
    bridge = fake_bridge([
        {"status": "ok", "actions_received": 0},
        {"status": "ok", "actions_received": 3},
        {"status": "ok", "actions_received": 3},
    ])
    bridge.request_advance_ticks(1)
    for agent in range(3):
        bridge.send_action(agent, "Noop")
    bridge.request_advance_ticks(2)
    bridge.request_advance_ticks(1)
    requests = [json.loads(p) for p in bridge._ctrl.sent]
    assert requests == [
        {"type": "advance_ticks", "count": 1, "actions_sent": 0},
        {"type": "advance_ticks", "count": 2, "actions_sent": 3},
        {"type": "advance_ticks", "count": 1, "actions_sent": 3},
    ]
    assert bridge.actions_sent == 3
    assert bridge._act.sent[1][:4] == (1).to_bytes(4, "little")


def test_a_failed_send_is_not_counted():
    bridge = fake_bridge()

    def refuse(_payload):
        raise RuntimeError("socket closed")

    bridge._act.send = refuse
    with pytest.raises(RuntimeError):
        bridge.send_action(0, "Noop")
    assert bridge.actions_sent == 0


def test_the_count_is_consistent_across_threads():
    bridge = fake_bridge()

    def send_many():
        for _ in range(500):
            bridge.send_action(0, "Noop")

    threads = [threading.Thread(target=send_many) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert bridge.actions_sent == 2000 == len(bridge._act.sent)


def _sim_binary_available() -> bool:
    try:
        from sim_manager import _find_thaw_sim_binary
        _find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


@pytest.mark.skipif(not _sim_binary_available(), reason="no thaw-sim binary built")
def test_live_sim_receives_every_action_before_the_advance_runs():
    from sim_manager import SimManager

    sim = SimManager("latstress_1x", tick_rate=60.0, realtime=False,
                     synchronous=True)
    sim.start()
    bridge = ZmqBridge(sim.ports)
    try:
        bridge.register_all(sim.agent_count)

        def wait_for_tick(tick):
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                observed = bridge.get_all_at_tick(tick)
                if len(observed) == sim.agent_count:
                    return observed
                time.sleep(0.005)
            raise AssertionError(f"no observations for tick {tick}")

        # Each tick's actions are sent after the previous tick's observations.
        for tick in range(1, 6):
            for agent in range(sim.agent_count):
                bridge.send_action(agent, "Noop")
            reply = bridge.request_advance_ticks(1)
            assert reply == {
                "status": "ok",
                "actions_received": tick * sim.agent_count,
            }
            # Every agent's action of this tick is consumed on this tick.
            for agent, obs in wait_for_tick(tick).items():
                outcome = obs["last_action_outcome"]
                assert outcome["outcome_tick"] == tick, (agent, outcome)
    finally:
        bridge.close()
        sim.stop()


# -- Unread messages and receipts --

def _message(sender, tick, text="hi"):
    return {"sender": sender, "tick": tick, "payload": {"Note": {"text": text}}}


def _receipt(tick, status="delivered"):
    return {"tick": tick, "target": "Broadcast", "kind": "Note", "cost": 1,
            "status": status, "delivered_to": [1]}


def _obs(tick, messages=(), receipts=None):
    obs = {"tick": tick, "messages": list(messages), "events": []}
    if receipts is not None:
        obs["message_receipts"] = list(receipts)
    return obs


def test_unread_accumulates_across_observations_until_drained():
    bridge = fake_bridge()
    bridge._ingest_observation(1, _obs(5, [_message(0, 5, "a")]))
    bridge._ingest_observation(1, _obs(6))
    bridge._ingest_observation(1, _obs(7, [_message(0, 7, "b"), _message(2, 7, "c")]))
    bridge._ingest_observation(0, _obs(7, receipts=[_receipt(7)]))
    assert bridge.has_unread(1)
    assert not bridge.has_unread(0), "a receipt is not an unread message"

    unread = bridge.drain_unread(1)
    assert [m["payload"]["Note"]["text"] for m in unread["messages"]] == ["a", "b", "c"]
    assert unread["receipts"] == []
    assert unread["overflow"] == 0
    assert not bridge.has_unread(1)
    assert bridge.drain_unread(1) == {"messages": [], "receipts": [], "overflow": 0}

    sent = bridge.drain_unread(0)
    assert sent["receipts"] == [_receipt(7)]
    assert sent["messages"] == []


def test_an_observation_without_the_receipts_field_adds_nothing():
    bridge = fake_bridge()
    bridge._ingest_observation(0, _obs(3))
    assert bridge.drain_unread(0) == {"messages": [], "receipts": [], "overflow": 0}


def test_the_unread_queue_is_bounded_and_counts_what_it_drops():
    from zmq_bridge import UNREAD_LIMIT
    bridge = fake_bridge()
    for tick in range(UNREAD_LIMIT + 10):
        bridge._ingest_observation(1, _obs(tick, [_message(0, tick)]))
    assert bridge.unread_overflow(1) == 10
    unread = bridge.drain_unread(1)
    assert len(unread["messages"]) == UNREAD_LIMIT
    assert unread["messages"][0]["tick"] == 10
    assert unread["overflow"] == 10
    bridge._ingest_observation(1, _obs(999, [_message(0, 999)]))
    assert bridge.drain_unread(1)["overflow"] == 0
    assert bridge.unread_overflow(1) == 10


def test_listeners_see_every_observation_and_a_failing_one_is_contained(capsys):
    bridge = fake_bridge()
    seen = []

    def broken(_agent, _obs):
        raise ValueError("boom")

    bridge.add_observation_listener(broken)
    bridge.add_observation_listener(lambda agent, obs: seen.append((agent, obs["tick"])))
    for tick in (1, 2, 3):
        bridge._ingest_observation(tick % 2, _obs(tick, [_message(9, tick)]))
    assert seen == [(1, 1), (0, 2), (1, 3)]
    assert "observation listener failed" in capsys.readouterr().err
    assert len(bridge.drain_unread(1)["messages"]) == 2


@pytest.mark.skipif(not _sim_binary_available(), reason="no thaw-sim binary built")
def test_live_messages_wait_in_the_unread_queue_until_drained():
    from sim_manager import SimManager

    sim = SimManager("latstress_1x", tick_rate=60.0, realtime=False,
                     synchronous=True)
    sim.start()
    bridge = ZmqBridge(sim.ports)
    try:
        bridge.register_all(sim.agent_count)
        listened = []
        bridge.add_observation_listener(lambda agent, obs: listened.append((agent, obs["tick"])))

        def advance_to(tick):
            bridge.request_advance_ticks(1)
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if len(bridge.get_all_at_tick(tick)) == sim.agent_count:
                    return
                time.sleep(0.005)
            raise AssertionError(f"no observations for tick {tick}")

        advance_to(1)
        send = {"SendMessage": {
            "message": {"sender": 0, "tick": 0,
                        "payload": {"Note": {"text": "zone 2 has ore"}}},
            "target": {"Agent": 1}}}
        bridge.send_action(0, send)
        advance_to(2)
        # Two more ticks pass before either controller looks.
        advance_to(3)
        advance_to(4)
        assert bridge.has_unread(1)
        received = bridge.drain_unread(1)
        assert [(m["sender"], m["tick"]) for m in received["messages"]] == [(0, 2)]
        assert received["messages"][0]["payload"] == {"Note": {"text": "zone 2 has ore"}}
        receipts = bridge.drain_unread(0)["receipts"]
        assert len(receipts) == 1
        assert receipts[0]["status"] == "delivered"
        assert receipts[0]["delivered_to"] == [1]
        assert receipts[0]["cost"] == 1
        assert {(agent, tick) for agent in range(sim.agent_count)
                for tick in (2, 3, 4)} <= set(listened)
    finally:
        bridge.close()
        sim.stop()
