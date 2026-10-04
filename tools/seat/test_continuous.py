"""The local controller reconnects through the actual player WebSocket route."""
import json
import time
from pathlib import Path

import pytest

from openreward.live_session import LiveSession
from tools.seat.continuous import ControllerSeat, controller_view
from tools.baselines.human_seat import write_endpoints_file
from tools.baselines.ws_client import WebSocket
from tools.seat.test_bridge_seat_route import Bridge, requires_bridge

ROOT = Path(__file__).resolve().parents[2]


def test_visual_events_keep_observed_identity_without_ungranted_data():
    from copy import deepcopy
    from openreward.live_events import observed_events

    own = {"visible_zones": [{"zone_id": 0}], "events": [
        {"disaster_id": 7, "effect": "structure_damage", "zones": [0, 9]},
        {"event_type": "fauna_struck", "zone": 0, "detail": "Grazer strike",
         "data": {"fauna_id": 3, "agent": 0, "energy_lost": 12.,
                  "hidden_target": 99}},
        {"event_type": "leviathan_repelled", "zone": 0,
         "data": {"fauna_id": 4, "contributors": [1, 0]}},
    ]}
    observations = {0: own}
    original = deepcopy(observations)
    events = observed_events(observations, 17)
    assert observations == original
    assert [(e["kind"], e["tick"], e["zones"]) for e in events] == [
        ("disaster", 17, [0]), ("fauna_struck", 17, [0]),
        ("leviathan_repelled", 17, [0])]
    assert events[0]["effect"] == "structure_damage"
    assert events[1]["fauna"] == {"fauna_id": 3, "agent": 0,
                                    "energy_lost": 12., "contributors": []}
    assert events[2]["fauna"]["contributors"] == [0, 1]
    observations[1] = {"visible_zones": [{"zone_id": 9}], "events": [
        {"event_type": "fauna_struck", "zone": 9, "data": {"agent": 1}}]}
    assert observed_events(observations, 17)[0]["zones"] == [0, 9]
    del observations[1]
    assert observed_events(observations, 17) == events
    own["visible_zones"] = []
    assert all(e["kind"] != "disaster" for e in observed_events(observations, 18))


def test_fauna_positions_follow_current_grants_without_changing_model_records():
    from copy import deepcopy
    from openreward.observation import render_observation_json

    def observation(fauna):
        return {"tick": 2, "self_state": {"position": {"x": 0., "y": 0.},
                "current_zone": 0, "energy": 100., "max_energy": 100., "inventory": []},
                "base_status": {"integrity": 100.}, "available_actions": {},
                "visible_fauna": fauna}

    animal = {"fauna_id": 9, "current_zone": 0, "fauna_type": "patch_grazer",
              "behavior_state": "foraging", "position": {"x": 4.5, "y": -3.}}
    other = {**deepcopy(animal), "fauna_id": 10, "position": {"x": 80., "y": 12.}}
    own, teammate = observation([animal]), observation([other])
    frame = {"observations": {0: own}, "radio": [], "known_nodes": [],
             "unseen_zones": [], "order_history": [], "orders": {}}
    before = deepcopy(frame)
    single = controller_view(frame, 0, {})
    assert [(f["fauna_id"], f["position"]) for f in single["visible_fauna"]] == [(9, animal["position"])]
    assert frame == before
    assert "position" not in render_observation_json(0, own, {0: own}, {}, world_details=True)["visible_fauna"][0]

    frame["observations"][1] = teammate
    commander = controller_view(frame, 0, {})
    assert {f["fauna_id"] for f in commander["visible_fauna"]} == {9, 10}
    assert commander["visible_fauna"][1]["position"] == other["position"]
    own["visible_fauna"] = []
    assert {f["fauna_id"] for f in controller_view(frame, 0, {})["visible_fauna"]} == {10}
    del frame["observations"][1]
    assert not controller_view(frame, 0, {}).get("visible_fauna")


@requires_bridge
@pytest.mark.parametrize('perception, expected', [(1000., True), (10., False)])
def test_quake_history_reaches_the_player_route_without_unseen_zones(tmp_path, perception, expected):
    source = (ROOT / 'episodes/quake_repair_dev.toml').read_text()
    config = tmp_path / 'quake.toml'
    config.write_text(source.replace('tick = 570', 'tick = 6')
                      .replace('perception_range = 1000.0', f'perception_range = {perception}'))
    game = LiveSession({'player': [0]}, pace_tps=10)
    seat = bridge = ws = None
    try:
        game.reset(str(config), 42, now=0.)
        game.pump(now=1., max_ticks=9)
        seat = ControllerSeat(game)
        endpoints = tmp_path / 'endpoints.json'
        write_endpoints_file(endpoints, {'seat_router': seat.server.endpoint,
                                        'relay_key': seat.server.relay_key.decode(), 'seats': [0]})
        bridge = Bridge(tmp_path, endpoints)
        ws = WebSocket.connect(bridge.seat_url())
        ws.send_text(json.dumps({'type': 'resume', 'last_seq': 0}))
        deadline = time.monotonic()+8
        while time.monotonic() < deadline:
            seat.dispatch_inputs()
            seat.refresh()
            message = ws.recv(timeout=.01)
            if message and message[0] == 'text':
                row = json.loads(message[1])
                if row['type'] == 'view':
                    quakes = [e for e in row['obs'].get('observed_events', [])
                              if e.get('effect') == 'structure_damage']
                    assert bool(quakes) is expected
                    if expected:
                        assert [(e['tick'], e['zones']) for e in quakes] == [(6, [1])]
                    return
        raise AssertionError('quake history never reached the player WebSocket')
    finally:
        if ws: ws.close()
        if bridge: bridge.close()
        if seat: seat.close()
        game.close()


@requires_bridge
def test_observed_fauna_positions_reach_the_real_player_route(tmp_path):
    game = LiveSession({"player": [0]})
    seat = bridge = ws = None
    try:
        game.reset(str(ROOT / "episodes/authored_forager_species_dev.toml"), 42,
                   start_immediately=False)
        observed = game.observe("player")["observations"][0]["visible_fauna"]
        expected = {f["fauna_id"]: f["position"] for f in observed}
        assert len(expected) == 2
        seat = ControllerSeat(game)
        endpoints = tmp_path / "endpoints.json"
        write_endpoints_file(endpoints, {"seat_router": seat.server.endpoint,
                                        "relay_key": seat.server.relay_key.decode(), "seats": [0]})
        bridge = Bridge(tmp_path, endpoints)
        ws = WebSocket.connect(bridge.seat_url())
        ws.send_text(json.dumps({"type": "resume", "last_seq": 0}))
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            seat.dispatch_inputs()
            seat.refresh()
            message = ws.recv(timeout=.01)
            if message and message[0] == "text":
                row = json.loads(message[1])
                if row["type"] == "view":
                    actual = {f["fauna_id"]: f["position"] for f in row["obs"]["visible_fauna"]}
                    assert actual == expected
                    return
        raise AssertionError("observed fauna never reached the player WebSocket")
    finally:
        if ws: ws.close()
        if bridge: bridge.close()
        if seat: seat.close()
        game.close()


@requires_bridge
def test_ready_start_select_order_radio_and_reconnect(tmp_path):
    game = LiveSession({"player": [0, 1]}, pace_tps=60)
    seat = bridge = ws = None
    try:
        game.reset(str(ROOT / "episodes/nansen_first_supply.toml"), 42, start_immediately=False)
        seat = ControllerSeat(game)
        endpoints = tmp_path / "endpoints.json"
        write_endpoints_file(endpoints, {"seat_router": seat.server.endpoint,
                                        "relay_key": seat.server.relay_key.decode(), "seats": [0]})
        bridge = Bridge(tmp_path, endpoints)
        ws = WebSocket.connect(bridge.seat_url())
        ws.send_text(json.dumps({"type": "resume", "last_seq": 0}))

        def until(predicate):
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                seat.dispatch_inputs()
                if game.started: game.pump(max_ticks=4)
                seat.refresh()
                message = ws.recv(timeout=.01)
                if message and message[0] == "text":
                    row = json.loads(message[1])
                    if predicate(row): return row
            raise AssertionError("controller message did not arrive through bridge")

        def call(tool, arguments):
            turn = until(lambda m: m["type"] == "turn")
            ws.send_text(json.dumps({"type": "command", "turn_id": turn["turn_id"],
                                    "tool": tool, "arguments": arguments, "source": "bridge test"}))
            return until(lambda m: m["type"] in ("result", "error") and m.get("turn_id") == turn["turn_id"])

        ready = until(lambda m: m["type"] == "view")
        assert ready["tick"] == 1 and not game.started
        assert {s["scientist"] for s in ready["obs"]["controlled_scientists"]} == {0, 1}
        assert ready["obs"]["agent"]["position"] == game.observe("player")["observations"][0]["self_state"]["position"]
        assert "can_build" in ready["obs"]["available_actions"]
        assert call("start_game", {})["type"] == "result"
        assert call("standing_order", {"kind": "supply_trip", "lane": "thermal"})["type"] == "result"
        assert call("send_message", {"to": 1, "kind": "note", "note": "Returning with samples."})["type"] == "result"
        radio = until(lambda m: m["type"] == "view" and m["obs"]["radio"])
        assert radio["obs"]["radio"][0]["payload"] == {"Note": {"text": "Returning with samples."}}
        assert call("select_scientist", {"scientist": 1})["type"] == "result"
        before = game.observe("player")["tick"]
        ws.close()
        time.sleep(.05)
        game.pump()
        ws = WebSocket.connect(bridge.seat_url())
        ws.send_text(json.dumps({"type": "resume", "last_seq": radio["seq"]}))
        hello = until(lambda m: m["type"] == "hello")
        assert hello["seat"] == 1
        assert hello["controller"]["scientists"] == [0, 1]
        resumed = until(lambda m: m["type"] == "view")
        assert resumed["tick"] > before
        assert any(o["scientist"] == 0 for o in resumed["obs"]["orders"])
        assert resumed["obs"]["radio"] and resumed["obs"]["known_nodes"]
        assert call("select_scientist", {"scientist": 2})["type"] == "error"
    finally:
        if ws: ws.close()
        if bridge: bridge.close()
        if seat: seat.close()
        game.close()
