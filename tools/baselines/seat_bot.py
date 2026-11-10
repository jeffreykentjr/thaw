"""A headless seat client for the human seat (HS-2 and HS-3,
docs/reboot/human_seat_design.md section 11).

The bot speaks the seat protocol over one of two transports:

- ZMQ, as the bridge does: a DEALER that sends [seat id, relay key, JSON]
  frames to the runner's ROUTER and reads [seat id, JSON] back.
- WebSocket, as a browser does: it connects to thaw-bridge's seat route
  (ws://HOST:PORT/seat/<id>?token=...), which relays to the runner.

Either way the bot's first message is its resume, as the viewer's is.

It pings every few seconds and answers every turn with a brain's decision,
optionally after a delay (a stand-in for a person thinking).

Brains:

- ViewBrain plays from seat messages alone (the latest view, the turn's
  tools). It is not competent; it exercises the path, and it can know only
  what a seat is sent, so it drives the clock, leak and end-to-end tests.
- OracleBrain wraps a HeuristicToolPolicy (the scripted seat's policy). That
  policy reads the environment, so the brain runs in the runner's process
  and is oracle-fed exactly like --scripted-seat; turns and commands still
  cross the seat protocol. It is the equivalence test's bot (finding C8).

Out of process (the view brain only):

  .venv/bin/python tools/baselines/seat_bot.py --endpoints FILE [--delay-ms N]
  .venv/bin/python tools/baselines/seat_bot.py --url ws://127.0.0.1:9111/seat/0?token=...
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import seat_protocol as sp  # noqa: E402

PING_S = 5.0
IN_FLIGHT = ("started", "pending")


class ViewBrain:
    """Decide from the seat's view: finish what is in flight, deposit and
    process at the outpost, gather where a node is in view, else move."""

    def __init__(self):
        self.rotation = 0

    def decide(self, turn, state):
        tools = set(turn["tools"])
        view = (state.get("view") or {}).get("obs") or {}
        hello = state.get("hello") or {}
        agent = view.get("agent") or {}
        actions = view.get("available_actions") or {}
        outcome = agent.get("last_action_outcome") or {}
        if outcome.get("result") in IN_FLIGHT and "wait_for" in tools:
            return "wait_for", {"max_ticks": 200}
        inventory = agent.get("inventory") or []
        outpost = ((hello.get("episode") or {}).get("outpost") or {}).get("zone_id", 0)
        goods = [s for s in inventory if s.get("item") in ("HeatCell", "FuelRod", "FilterCompound")]
        raw = [s for s in inventory
               if s.get("item") in ("GeothermalOre", "CryoCrystal", "XenofloraSample")]
        if goods and "deposit" in tools:
            for target in actions.get("can_deposit") or []:
                slots = set(target.get("depositable_inventory_slots") or [])
                accepts = set(target.get("accepts") or [])
                for item in goods:
                    if item["slot"] in slots and item["item"] in accepts:
                        return "deposit", {"target": int(target["target_id"]),
                                           "slot": int(item["slot"])}
        if raw and "process" in tools:
            for station in actions.get("can_process") or []:
                slots = set(station.get("processable_inventory_slots") or [])
                for item in raw:
                    if item["slot"] in slots:
                        return "process", {"input_slot": int(item["slot"]),
                                           "station": int(station["station_id"])}
        slots = int((hello.get("episode") or {}).get("inventory_slots", 4) or 4)
        if actions.get("can_gather") and "gather" in tools and len(raw) + len(goods) < slots:
            node = actions["can_gather"][0]
            return "gather", {"resource_node": int(node["node_id"])}
        if (raw or goods) and agent.get("zone") != outpost and "move_to" in tools:
            return "move_to", {"target_zone": int(outpost)}
        if "move_to" in tools:
            known = [n["zone"] for n in view.get("known_nodes") or [] if n.get("zone") is not None]
            zones = [z["zone_id"] for z in (hello.get("episode") or {}).get("zones") or []]
            options = [z for z in (known or zones) if z != agent.get("zone")]
            if options:
                self.rotation += 1
                return "move_to", {"target_zone": int(options[self.rotation % len(options)])}
        if "advance_ticks" in tools:
            return "advance_ticks", {"ticks": 10}
        return "observe", {}


class OracleBrain:
    """A HeuristicToolPolicy answering seat turns (runner process only)."""

    def __init__(self, policy):
        self.policy = policy

    def decide(self, turn, state):
        kwargs = {"tools": [{"name": name} for name in turn["tools"]], "input": []}
        result = state.get("last_result")
        if result is not None:
            kwargs["input"].append({
                "type": "function_call_output",
                "call_id": f"seat-{result['turn_id']}",
                "output": result["content"],
            })
        return self.policy.decide(set(turn["tools"]), kwargs)


class SeatClosed(RuntimeError):
    """The bridge closed the seat's WebSocket (code 4001: taken over)."""

    def __init__(self, code, reason):
        super().__init__(f"seat connection closed: {code} {reason}")
        self.code = code
        self.reason = reason


class ZmqTransport:
    """[seat id, relay key, JSON] to the runner's ROUTER, [seat id, JSON]
    back."""

    def __init__(self, endpoint, relay_key, seat):
        import zmq

        self.seat = int(seat)
        self.relay_key = str(relay_key).encode()
        self.ctx = zmq.Context()
        self.sock = self.ctx.socket(zmq.DEALER)
        self.sock.setsockopt(zmq.LINGER, 0)
        self.sock.connect(endpoint)
        self.poller = zmq.Poller()
        self.poller.register(self.sock, zmq.POLLIN)

    def send(self, message):
        self.sock.send_multipart([
            str(self.seat).encode(), self.relay_key, sp.dumps(message).encode(),
        ])

    def recv(self, timeout_s):
        if not dict(self.poller.poll(int(timeout_s * 1000))):
            return None
        frames = self.sock.recv_multipart()
        if len(frames) != 2:
            return None
        return json.loads(frames[1].decode("utf-8"))

    def close(self):
        self.sock.close(0)
        self.ctx.term()


class WsTransport:
    """The seat route of thaw-bridge, as a browser uses it."""

    def __init__(self, url, connect_timeout_s=30.0):
        import ws_client

        self.ws = ws_client.WebSocket.connect(url, timeout=connect_timeout_s)

    def send(self, message):
        self.ws.send_text(sp.dumps(message))

    def recv(self, timeout_s):
        got = self.ws.recv(timeout=timeout_s)
        if got is None:
            return None
        kind, data = got
        if kind == "close":
            raise SeatClosed(*data)
        if kind == "binary":
            data = data.decode("utf-8")
        return json.loads(data)

    def close(self):
        self.ws.close()


class SeatBot:
    """One seat client on its own thread: over ZMQ (endpoint and relay key)
    or, with url, over the bridge's WebSocket seat route."""

    def __init__(self, endpoint, relay_key, seat, brain, *, delay_ms=0.0, auto_wait=None,
                 send_ping=True, log=None, url=None):
        self.url = url
        self.seat = int(seat)
        self.brain = brain
        self.delay_s = max(0.0, float(delay_ms)) / 1000.0
        self.auto_wait = auto_wait
        self.send_ping = send_ping
        self.log = log
        self.state = {"hello": None, "view": None, "last_result": None}
        self.received = []
        self.answered = set()
        self.last_seq = 0
        self.ended = threading.Event()
        self.error = None
        self._stop = threading.Event()
        self._thread = None
        if url:
            self.transport = WsTransport(url)
        else:
            self.transport = ZmqTransport(endpoint, relay_key, self.seat)

    @classmethod
    def from_endpoints_file(cls, path, brain, **kwargs):
        info = json.loads(Path(path).read_text())
        return cls(info["seat_router"], info["relay_key"], info["seats"][0], brain, **kwargs)

    @classmethod
    def over_websocket(cls, url, seat, brain, **kwargs):
        return cls(None, None, seat, brain, url=url, **kwargs)

    def send(self, message):
        self.transport.send(message)

    def start(self):
        self._thread = threading.Thread(target=self._run, name="seat-bot", daemon=True)
        self._thread.start()
        return self

    def stop(self, timeout=5.0):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=timeout)
        self.transport.close()

    def _run(self):
        try:
            self._loop()
        except Exception as exc:  # recorded for the test that started us
            self.error = exc

    def _loop(self):
        self.send(sp.client_message("resume", last_seq=self.last_seq))
        if self.auto_wait is not None:
            self.send(sp.client_message("settings", auto_wait=bool(self.auto_wait)))
        # Ping once on connect, then every PING_S. A short episode can end
        # inside the first PING_S, and a client that waited would never see
        # a pong.
        last_ping = time.monotonic() - PING_S
        nonce = 0
        while not self._stop.is_set() and not self.ended.is_set():
            if self.send_ping and time.monotonic() - last_ping >= PING_S:
                nonce += 1
                self.send(sp.client_message("ping", nonce=nonce))
                last_ping = time.monotonic()
            message = self.transport.recv(0.05)
            if message is None:
                continue
            self.received.append(message)
            if self.log is not None:
                self.log(message)
            self.last_seq = max(self.last_seq, int(message.get("seq", 0)))
            kind = message.get("type")
            if kind == "hello":
                self.state["hello"] = message
            elif kind == "view":
                self.state["view"] = message
            elif kind == "result":
                self.state["last_result"] = message
            elif kind == "turn" and int(message["turn_id"]) not in self.answered:
                # A turn id is answered once: resume resends the open turn
                # with its id unchanged, and so does a reminder.
                self.answered.add(int(message["turn_id"]))
                tool, args = self.brain.decide(message, self.state)
                if self.delay_s:
                    time.sleep(self.delay_s)
                self.send(sp.client_message(
                    "command", turn_id=int(message["turn_id"]), tool=tool,
                    arguments=dict(args or {}), source="bot",
                ))
            elif kind == "end":
                self.ended.set()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    where = parser.add_mutually_exclusive_group(required=True)
    where.add_argument("--endpoints", help="the runner's seat endpoints file (ZMQ)")
    where.add_argument("--url", help="thaw-bridge's seat route: ws://HOST:PORT/seat/ID?token=T")
    parser.add_argument("--seat", type=int, default=None,
                        help="the seat id with --url (default: the id in the URL path)")
    parser.add_argument("--delay-ms", type=float, default=0.0)
    parser.add_argument("--timeout-s", type=float, default=3600.0)
    args = parser.parse_args(argv)
    if args.url:
        seat = args.seat
        if seat is None:
            seat = int(args.url.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1])
        bot = SeatBot.over_websocket(args.url, seat, ViewBrain(), delay_ms=args.delay_ms).start()
    else:
        deadline = time.monotonic() + 60.0
        path = Path(args.endpoints)
        while not path.exists():
            if time.monotonic() > deadline:
                print(f"no endpoints file at {path}", file=sys.stderr)
                return 2
            time.sleep(0.1)
        bot = SeatBot.from_endpoints_file(path, ViewBrain(), delay_ms=args.delay_ms).start()
    ended = bot.ended.wait(args.timeout_s)
    bot.stop()
    counts = {}
    for message in bot.received:
        counts[message.get("type")] = counts.get(message.get("type"), 0) + 1
    print(json.dumps({"ended": ended, "received": counts, "error": repr(bot.error)}))
    return 0 if ended and bot.error is None else 1


if __name__ == "__main__":
    sys.exit(main())
