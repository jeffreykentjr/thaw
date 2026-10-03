"""The local controller reconnects through the actual player WebSocket route."""
import json
import time
from pathlib import Path

import pytest

from openreward.live_session import LiveSession
from tools.seat.continuous import ControllerSeat
from tools.baselines.human_seat import write_endpoints_file
from tools.baselines.ws_client import WebSocket
from tools.seat.test_bridge_seat_route import Bridge, requires_bridge

ROOT = Path(__file__).resolve().parents[2]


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
