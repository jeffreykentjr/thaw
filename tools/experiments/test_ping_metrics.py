"""Ping metrics from recordings (tools/experiments/ping_metrics.py)."""
from __future__ import annotations

import struct

import msgpack

from tools.experiments import ping_metrics as pm


def _agent(k, zone, move_to=None):
    return {"agent_id": k, "current_zone": zone,
            "action": "move" if move_to is not None else "noop",
            "action_target": f"zone {move_to}" if move_to is not None else None}


def _ping(sender, tick, kind, zone, status="delivered", reached=(1,)):
    return {"sender": sender, "tick": tick, "seq": 0, "target": "Broadcast",
            "payload": {"Ping": {"kind": kind, "zone_id": zone, "position": None}},
            "receipt": {"tick": tick, "kind": "Ping", "status": status, "cost": 1,
                        "delivered_to": list(reached)}}


def _recording():
    """Two scientists over 3600 ticks (one minute at 60 a second). At tick
    100 scientist 0 pings go to zone 3 and scientist 1 never heads there; at
    200 it pings help at zone 2 and 1 starts moving there at 250; at 300 it
    pings danger at zone 1, where 1 stands until 420; at 400 a refused ping."""
    records = [{"kind": "header", "episode": {"tick_rate": 60, "agent_count": 2}}]
    for tick in range(0, 3601, 10):
        zone1 = 1 if 300 <= tick < 420 else 0
        move = 2 if 250 <= tick < 400 else None
        frame = {"kind": "frame", "tick": tick,
                 "agents": [_agent(0, 0), _agent(1, zone1, move)]}
        messages = {
            100: [_ping(0, 100, "go", 3)],
            200: [_ping(0, 200, "help", 2)],
            300: [_ping(0, 300, "danger", 1)],
            400: [_ping(0, 400, "look", 9, status="invalid_target", reached=())],
        }.get(tick)
        if messages:
            frame["messages"] = messages
        records.append(frame)
    return records


def test_ping_metrics_count_uptake_conflict_and_danger_response():
    got = pm.metrics(_recording(), window=300)
    assert got["pings_sent"] == {"go": 1, "help": 1, "danger": 1}
    assert got["refused"] == {"invalid_target": 1}
    assert got["pings_by_scientist"] == {"0": 3}
    # Three pings by two scientists over one minute.
    assert abs(sum(got["pings_per_scientist_minute"].values()) - 1.5) < 1e-6
    assert got["go_uptake"] == 0.0 and got["go_conflict_avoided"] == 1.0
    assert got["help_uptake"] == 1.0
    assert got["danger_response_ticks"] == 120


def test_a_recording_reads_back_from_its_bytes(tmp_path):
    path = tmp_path / "run.thawrec"
    with path.open("wb") as f:
        for record in _recording():
            payload = msgpack.packb(record)
            f.write(struct.pack("<I", len(payload)) + payload)
    assert pm.metrics(pm.read_records(path)) == pm.metrics(_recording())


def test_a_ping_sent_between_frames_reads_the_frame_before_it():
    """With a frame every 10 ticks, a danger ping sent at 305 reads the
    world at frame 300, where the recipient stands in the zone."""
    records = _recording()
    for r in records:
        for m in r.get("messages") or []:
            if m["payload"]["Ping"]["kind"] == "danger":
                m["tick"] = m["receipt"]["tick"] = 305
    got = pm.metrics(records, window=300)
    assert got["danger_count"] == 1
    assert got["danger_response_ticks"] == 115


def test_a_delayed_ping_resolves_from_its_delivery_event():
    """delivery_delay_ticks above 0: the send's frame says queued and the
    outcome arrives as a message_delivery event; one the recording never
    resolves is counted apart."""
    records = _recording()
    for r in records:
        for m in r.get("messages") or []:
            if m["payload"]["Ping"]["kind"] in ("help", "go"):
                m["receipt"]["status"] = "queued"
                m["receipt"]["delivered_to"] = []
        if r.get("tick") == 210:
            r["events"] = [{"event_type": "message_delivery", "tick": 210, "data": {
                "sender": 0, "sent_tick": 200, "status": "delivered",
                "delivered_to": [1], "injected": False}}]
    got = pm.metrics(records, window=300)
    assert got["help_uptake"] == 1.0 and got["help_count"] == 1
    assert got["go_count"] == 0 and got["pings_unresolved"] == 1
    assert got["pings_sent"] == {"go": 1, "help": 1, "danger": 1}
