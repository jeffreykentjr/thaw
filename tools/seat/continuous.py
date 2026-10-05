#!/usr/bin/env python3
"""Local continuous play through the existing native/browser seat route."""

from __future__ import annotations

import argparse
import copy
import datetime
import json
import os
from pathlib import Path
import queue
import re
import secrets
import subprocess
import sys
import time
import tomllib

ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT, ROOT / "tools/baselines"):
    sys.path.insert(0, str(path))

from openreward.live_session import LiveSession, SESSION_VERSION
from openreward.live_events import observed_events
from openreward.observation import render_observation_json
from tools.baselines.human_seat import SeatServer, build_seat_episode, write_endpoints_file
from tools.baselines import seat_protocol as sp
from tools.baselines.llm_agent import build_tools, send_message_tool, _receipt_view
from openreward.corruption_text import corruption_settings

CREW = ("Fourier", "Kepler", "Margulis", "Wegener")
CONTROL_TOOLS = ("select_scientist", "standing_order", "cancel_order", "start_game")


def controller_view(frame, selected, info):
    """Union the controller's current observations, with no spectator reads.

    The own state and available actions always belong to the selected scientist.
    A commander sees sites and structures currently observed by its grants.
    A single-scientist controller receives no other scientist's private view.
    """
    observations = frame["observations"]
    own = copy.deepcopy(observations[selected])
    for key, identifier in (("visible_zones", "zone_id"), ("visible_resources", "node_id"),
                            ("visible_structures", "structure_id"), ("visible_fauna", "fauna_id"),
                            ("visible_routes", "route_id")):
        rows = {}
        for scientist in sorted(observations):
            for row in observations[scientist].get(key, []):
                rows[row[identifier]] = row
        own[key] = [copy.deepcopy(rows[k]) for k in sorted(rows)]
    view = render_observation_json(selected, own, observations, info, world_details=True)
    send_info = (own.get("available_actions") or {}).get("can_send_message")
    if isinstance(send_info, dict):
        view["available_actions"]["can_send_message"] = {
            "bandwidth_remaining": send_info.get("bandwidth_remaining"),
            "agents_in_comm_range": [agent for agent in send_info.get("agents_in_comm_range", [])
                                     if agent != selected],
        }
    # The historical model renderer intentionally summarizes fauna by zone.
    # Human pixels need the positions already in these granted observations.
    positions = {row["fauna_id"]: row.get("position") for row in own["visible_fauna"]}
    for row in view.get("visible_fauna", []):
        if positions.get(row["fauna_id"]) is not None:
            row["position"] = copy.deepcopy(positions[row["fauna_id"]])
    if "research_unlocked" in own:
        view["research_unlocked"] = own["research_unlocked"]
    for key in ("mechanics", "messages", "action"):
        view.pop(key, None)
    view["controlled_scientists"] = []
    for scientist, observation in sorted(observations.items()):
        state = observation["self_state"]
        outcome = observation.get("last_action_outcome") or {}
        executed = outcome.get("action_executed") or {}
        action = (executed.get("action_type", "noop")
                  if outcome.get("result") in ("started", "pending", "in_progress") else "noop")
        if (state.get("location") or {}).get("kind") == "on_route": action = "move"
        view["controlled_scientists"].append({"scientist": scientist, "position": state["position"],
                                            "zone": state["current_zone"], "energy": state["energy"],
                                            "action": action})
    view["radio"] = frame["radio"]
    view["known_nodes"] = frame["known_nodes"]
    view["unseen_zones"] = frame["unseen_zones"]
    view["observed_events"] = frame.get("world_events", observed_events(observations, own["tick"]))
    view["events"] = [event["text"] for event in view["observed_events"]] + [
        f"Scientist {event['seat']}: order {event['status']}"
        + (f" ({event['reason']})" if event.get("reason") else "")
        for event in frame["order_history"][-8:]]
    view["orders"] = [{"scientist": scientist,
                       "description": order.get("lane", order.get("order", order.get("macro", "work"))).replace("_", " "),
                       "phase": order["phase"], "started_tick": order["started_tick"]}
                      for scientist, order in frame["orders"].items()]
    return sp.filter_allowed(sp.OBSERVATION, view)


class ControllerSeat:
    """Transport callbacks enqueue input; only the host thread reads the game."""

    def __init__(self, game, controller="player", *, selected=None, companions=None):
        self.game = game
        self.controller = controller
        self.companions = companions
        frame = game.observe(controller)
        self.scientists = frame["scientists"]
        self.selected = self.scientists[0] if selected is None else selected
        if self.selected not in self.scientists:
            raise ValueError("selected scientist is not granted")
        self.inputs = queue.Queue(maxsize=64)
        self.seq = 0
        self.turn_id = 0
        self.turn_scientists = {}
        self.resolved = {}
        self.forwarded_receipts = set()
        self.attached = False
        self.last_view_time = 0.
        self.ended = False
        self.session_id = secrets.token_hex(12)
        self.server = SeatServer(relay_key=secrets.token_hex(24), on_message=self._input)
        self.tools = self._tools()
        self.capture = None

    def _tools(self):
        settings = corruption_settings(tomllib.loads(self.game.config_text))
        tools = build_tools(self.game.episode_info["agent_count"], controlled_agent_id=self.selected,
                            synchronous=True, sync_tool_mode="nonblocking", infrastructure=True,
                            interactions=True, corruption=settings)
        # Waiting never advances a continuous clock, and observe is local UI.
        tools = [t for t in tools if t["function"]["name"] not in ("observe", "wait_for", "advance_ticks", "get_rules")]
        message = send_message_tool(self.game.episode_info, corruption=settings)
        message["function"]["parameters"]["properties"].pop("agent_id", None)
        message["function"]["parameters"]["required"] = [k for k in message["function"]["parameters"].get("required", []) if k != "agent_id"]
        tools.append(message)
        for name in CONTROL_TOOLS:
            tools.append({"function": {"name": name, "description": name.replace("_", " "),
                                       "parameters": {"type": "object"}}})
        return [{"name": t["function"]["name"], "description": t["function"]["description"],
                 "parameters": t["function"]["parameters"]} for t in tools]

    def _input(self, route, text, takeover):
        if route != 0:
            return
        try:
            message = sp.parse_client(text)
        except ValueError:
            return
        try:
            self.inputs.put_nowait(message)
        except queue.Full:
            # Bounded local input; no callback can stall the scheduler.
            pass

    def send(self, kind, **fields):
        self.seq += 1
        encoded = json.dumps({"type": kind, "seq": self.seq, **fields}, allow_nan=False)
        if self.capture:
            self.capture.write(encoded + "\n")
            self.capture.flush()
        self.server.send(0, encoded)

    def hello(self):
        info = self.game.episode_info
        self.send("hello", protocol=SESSION_VERSION, seat=self.selected, session_id=self.session_id,
                  controller={"name": self.controller, "scientists": self.scientists},
                  episode=build_seat_episode(info),
                  teammates=[{"agent_id": k, "name": CREW[k] if k < len(CREW) else f"Scientist {k}",
                              "kind": "scripted" if self.companions and k in self.companions.jobs else "human"}
                             for k in range(info["agent_count"])],
                  system_prompt="Direct the crew using observed action offers. Orders continue until complete, blocked, replaced, or canceled. V toggles first person; hold middle mouse to look and Home to recenter. B opens actions; Tab switches granted scientists. The fixed clock continues while disconnected."
                                + (" " + self.companions.briefing if self.companions else ""),
                  arm={"clock": "continuous", "assigned_latency_ticks": None, "latency_replay_rate": None,
                       "pace_tps": self.game.pace_tps, "pace_adjustable": False, "interrupts": True,
                       "queue_max": 0, "auto_wait_default": False, "messaging": True,
                       "wake_on_message": True, "wake_on_threat": True, "fogged": True,
                       "reminder_s": 0., "timeout_s": 0., "abandon_s": 0.}, tools=self.tools)

    def refresh(self, *, force=False):
        now = time.monotonic()
        if not self.attached or (not force and now - self.last_view_time < .1):
            return
        self.last_view_time = now
        frame = self.game.observe(self.controller)
        self._message_results(frame)
        self.send("view", tick=frame["tick"], obs=controller_view(frame, self.selected, self.game.episode_info))
        if frame["terminated"]:
            if not self.ended:
                self.ended = True
                self.send("end", outcome=frame["result"]["outcome"], survival_ticks=frame["tick"],
                          score=frame["result"], reveal_token=None)
            return
        self.send("clock", tick=frame["tick"], state="running" if self.game.started else "your_turn", pace_tps=self.game.pace_tps)
        # One open command slot per refresh; old in-flight requests retain
        # the scientist selected when their slot was issued.
        self.turn_id += 1
        self.turn_scientists[self.turn_id] = self.selected
        if len(self.turn_scientists) > 2048:
            oldest = next(iter(self.turn_scientists))
            del self.turn_scientists[oldest]
            self.resolved.pop(oldest, None)
            self.forwarded_receipts = {key for key in self.forwarded_receipts if key[0] != oldest}
        names = [t["name"] for t in self.tools] if self.game.started else ["start_game", "select_scientist"]
        if self.game.started:
            names.remove("start_game")
        self.send("turn", turn_id=self.turn_id, tick=frame["tick"], reason="command_landed", tools=names,
                  queue_len=0, reminder_in_s=0., timeout_in_s=0., reminded=False)

    def dispatch_inputs(self):
        while True:
            try:
                message = self.inputs.get_nowait()
            except queue.Empty:
                return
            kind = message["type"]
            if kind == "resume":
                self.attached = True
                self.ended = False
                self.forwarded_receipts.clear()
                self.hello()
                self.refresh(force=True)
            elif kind == "ping":
                self.send("pong", nonce=message["nonce"])
            elif kind == "detach":
                self.attached = False
            elif kind == "interrupt":
                self.game.submit(self.controller, self.selected, "cancel_order", {}, f"interrupt-{self.seq}")
            elif kind == "command":
                self._command(message)
            else:
                self.send("error", code="not_in_this_arm", message_type=kind, turn_id=None,
                          text="Continuous sessions have a fixed clock and cancellable orders.")

    def _message_results(self, frame):
        """Forward retained own receipts against the original command slot."""
        for command in frame["receipts"]:
            if command["request"]["tool"] != "send_message":
                continue
            if not command["command_id"].isdigit():
                continue
            turn = int(command["command_id"])
            resolved = self.resolved.get(turn)
            if not resolved or resolved[0] != "result":
                continue
            if command["status"] == "rejected":
                key = (turn, None, json.dumps(command, sort_keys=True))
                if key not in self.forwarded_receipts:
                    fields = {**resolved[1], "content": json.dumps(command)}
                    self.resolved[turn] = ("result", fields)
                    self.send("result", **fields)
                    self.forwarded_receipts.add(key)
            for observed in command.get("message_receipts", []):
                key = (turn, observed["observed_tick"], json.dumps(observed["receipt"], sort_keys=True))
                if key in self.forwarded_receipts:
                    continue
                receipt = _receipt_view(observed["receipt"])
                receipt["scientist"] = command["request"]["scientist"]
                if "delivered_at_tick" in observed["receipt"]:
                    receipt["delivered_at_tick"] = observed["receipt"]["delivered_at_tick"]
                fields = {**resolved[1], "land_tick": command["land_tick"],
                          "content": json.dumps({"tick": observed["observed_tick"],
                                                 "scientist": command["request"]["scientist"],
                                                 "sent": [receipt]})}
                self.resolved[turn] = ("result", fields)
                self.send("result", **fields)
                self.forwarded_receipts.add(key)

    def _command(self, message):
        turn = message["turn_id"]
        if turn in self.resolved:
            kind, fields = self.resolved[turn]
            self.send(kind, **fields)
            return
        if turn not in self.turn_scientists:
            self.send("error", code="stale_turn", message_type="command", turn_id=turn, text="Command slot expired.")
            return
        scientist = self.turn_scientists[turn]
        tool, args = message["tool"], message["arguments"]
        frame = self.game.observe(self.controller)
        try:
            if tool == "select_scientist":
                selected = args.get("scientist")
                if type(selected) is not int or selected not in self.scientists:
                    raise ValueError("controller has no grant for this scientist")
                self.selected = selected
                self.tools = self._tools()
                self.hello()
                receipt = {"status": "selected"}
            elif tool == "start_game":
                self.game.start_clock()
                receipt = {"status": "started"}
            else:
                if not self.game.started:
                    raise ValueError("start the mission first")
                if tool not in {t["name"] for t in self.tools}:
                    raise ValueError("tool is not offered")
                receipt = self.game.submit(self.controller, scientist, tool, args, str(turn))
            fields = dict(turn_id=turn, tool=tool, arguments=args, source=message["source"],
                          content=json.dumps(receipt), charge_ticks=0, decided_tick=frame["tick"], land_tick=None)
            self.resolved[turn] = ("result", fields)
            self.send("result", **fields)
        except (ValueError, RuntimeError, TypeError) as exc:
            fields = dict(code="tool_not_offered", message_type="command", turn_id=turn, text=str(exc))
            self.resolved[turn] = ("error", fields)
            self.send("error", **fields)
        self.refresh(force=True)

    def close(self):
        self.server.close()
        if self.capture:
            self.capture.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--config", type=Path, help="Creator config, unverified until admitted")
    from tools.worlds.collection import MISSIONS
    from tools.worlds.verify import DEFAULT_RECORDS
    choice.add_argument("--mission", choices=MISSIONS)
    parser.add_argument("--verification", type=Path, default=DEFAULT_RECORDS)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pace", type=float, default=30.)
    parser.add_argument("--seat", type=int, help="Grant just this scientist; default grants the whole crew")
    parser.add_argument("--scripted-crew", action="store_true", help="With --seat, companions handle the other two supply lanes and station maintenance")
    parser.add_argument("--viewer", choices=("native", "web", "none"), default="native")
    parser.add_argument("--viewer-binary", type=Path)
    parser.add_argument("--bridge-binary", type=Path)
    parser.add_argument("--web-dist", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    os.chdir(ROOT)
    if args.mission:
        from tools.worlds.collection import extra_args
        from tools.worlds.verify import admitted
        import shlex
        os.environ["THAW_SIM_EXTRA_ARGS"] = shlex.join(extra_args(args.mission))
        admitted(args.mission, args.verification)
        args.config = ROOT / f"episodes/play/{args.mission}.toml"
        args.seed = tomllib.loads(args.config.read_text())["seed"]
    if args.out is None:
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S")
        args.out = ROOT / "target/local-play" / f"{stamp}-{secrets.token_hex(3)}"
    args.out.mkdir(parents=True, exist_ok=False)
    count = tomllib.loads(args.config.read_text())["agents"]["count"]
    grants = {"player": [args.seat] if args.seat is not None else list(range(count))}
    if args.scripted_crew:
        from tools.seat.scripted_crew import ScriptedCrew, assignments, controller
        try:
            jobs = assignments(count, args.seat)
        except ValueError as exc:
            parser.error(str(exc))
        grants.update({controller(s): [s] for s in jobs})
    game = LiveSession(grants, pace_tps=args.pace)
    seat = None
    children = []
    logs = []
    http = None
    try:
        game.reset(str(args.config.resolve()), args.seed, record=args.out / "actions.jsonl", start_immediately=False)
        companions = ScriptedCrew(game, args.seat) if args.scripted_crew else None
        seat = ControllerSeat(game, companions=companions)
        seat.capture = (args.out / "seat.jsonl").open("x")
        endpoint = args.out / "seat_endpoints.json"
        write_endpoints_file(endpoint, {"seat_router": seat.server.endpoint, "relay_key": seat.server.relay_key.decode(),
                                        "seats": [0], "session_id": seat.session_id, "pid": os.getpid()})
        token = secrets.token_urlsafe(32)
        token_file = args.out / "tokens.json"
        write_endpoints_file(token_file, {"seats": {"0": token}, "observer": secrets.token_urlsafe(32)})
        from tools.seat.play import find_bridge, serve_directory
        bridge = args.bridge_binary or find_bridge("debug")
        if not bridge:
            raise RuntimeError("build thaw-bridge or pass --bridge-binary")
        bridge_log = (args.out / "bridge.log").open("w")
        logs.append(bridge_log)
        # This local player route carries controller messages only. It has no
        # spectator connection, and no observer credential is exposed.
        children.append(subprocess.Popen([str(bridge), "--spectate", "tcp://127.0.0.1:1", "--listen", "127.0.0.1:0",
                                          "--seat-tokens", str(token_file.resolve()), "--seat-endpoints", str(endpoint.resolve())],
                                         stdout=bridge_log, stderr=subprocess.STDOUT))
        deadline = time.monotonic() + 15.
        match = None
        while time.monotonic() < deadline:
            match = re.search(r"-> ws://(\S+)", (args.out / "bridge.log").read_text())
            if match or children[0].poll() is not None:
                break
            time.sleep(.05)
        if not match:
            raise RuntimeError("bridge failed to start; read bridge.log")
        token_file.unlink()
        url = f"ws://{match.group(1)}/seat/0"
        if args.viewer == "native":
            if not args.viewer_binary:
                from tools.seat.play import viewer_target_dir
                args.viewer_binary = viewer_target_dir() / "release/thaw-viewer"
            if not args.viewer_binary.is_file():
                raise ValueError("build the native viewer in thaw-viewer with cargo build --release, or pass --viewer-binary")
            viewer_log = (args.out / "viewer.log").open("w")
            logs.append(viewer_log)
            children.append(subprocess.Popen([str(args.viewer_binary.resolve()), "--seat", url, "--token", token],
                                             cwd=ROOT / "thaw-viewer", stdout=viewer_log, stderr=subprocess.STDOUT))
        elif args.viewer == "web":
            if not args.web_dist or not (args.web_dist / "index.html").is_file():
                raise ValueError("pass --web-dist with a built browser bundle")
            import urllib.parse
            import webbrowser
            http = serve_directory(args.web_dist, 0)
            query = urllib.parse.urlencode({"seat": url, "token": token})
            webbrowser.open(f"http://127.0.0.1:{http.server_address[1]}/?{query}")
        else:
            print(f"Local player route: {url}?token={token}", flush=True)
        print("Ready. Click Start mission or press Enter. Ctrl-C closes the session.", flush=True)
        while True:
            if children[0].poll() is not None:
                raise RuntimeError("bridge stopped")
            seat.dispatch_inputs()
            if game.started and not game.observe("player")["terminated"]:
                if companions:
                    companions.update()
                game.pump(max_ticks=1 if companions else 4)
            seat.refresh()
            time.sleep(.005)
    except KeyboardInterrupt:
        pass
    finally:
        if seat:
            seat.close()
        game.close()
        if http:
            http.shutdown()
        for child in reversed(children):
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        for log in logs:
            log.close()
        (args.out / "tokens.json").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
