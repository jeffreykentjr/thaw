"""The human seat in the per-agent runner (HS-2,
docs/reboot/human_seat_design.md sections 4 to 6).

A person plays one scientist as a seat of the per-agent runner, exactly
where a --scripted-seat policy plays one: HumanSeatPolicy sits behind the
fake Responses client at zero tokens, so the runner's clock, validation,
charging, trace and score apply to the person as they apply to a model.

Pieces:

- SeatServer: a ZMQ ROUTER bound on loopback. Frames are
  [seat id, relay key, JSON] in and [seat id, JSON] out. One I/O thread owns
  the socket; the runner queues what it sends. A frame without the
  session's relay key is dropped (finding X1).
- SeatSession: the protocol state of one seat (seq, the open turn, the
  person's queue and settings, attachment, the results kept for resume, the
  seat_io log). Client messages are handled on the I/O thread; everything
  that reads the environment runs on the runner's threads.
- HumanSeatPolicy: the fake-provider policy. Each call forwards the previous
  call's tool result as `result` (the text the model would read), then
  answers the turn from the person's queue, with an automatic wait, or by
  sending `turn` and blocking until the person's command, a timeout or
  abandonment.
- SeatPacer: the runner's advance hook. It paces advances for display,
  pauses while the seat is detached, and sends views and clock states. Views
  are built on the runner's thread only (finding L4).
- build_seat_view / build_seat_episode: the allowlisted view and map. The
  view is the model's own JSON observation (render_observation_json over
  fog_view) with the fog tracker's non-draining blocks; the inbox and
  receipts reach the person only inside `result` (finding L1).

Nothing here talks to the sim: the runner stays its only sender (#292).
"""

from __future__ import annotations

import collections
import hmac
import json
import math
import os
import queue
import secrets
import tempfile
import threading
import time
from pathlib import Path

import seat_protocol as sp
from fake_responses_client import (
    PolicyResult,
    function_call_item,
    is_summary_request,
    summary_result,
)

# Every tool that sends a command, the same set the model runner charges and
# queues (llm_agent.COMMAND_TOOLS;
# tools/baselines/test_human_seat_actions.py holds the two equal).
COMMAND_TOOLS = frozenset({
    "move_to", "gather", "process", "deposit", "interact", "repel",
    "quarantine", "send_message", "build", "repair", "maintain",
    "store_raw", "take_raw", "give_raw",
    "set_team_marker", "claim_team_task", "release_team_task", "publish_route",
})
WAIT_TOOLS = frozenset({"wait_for", "advance_ticks"})
AUTO_WAIT_TICKS = 1000
RESULTS_KEPT = 256
# Views per second while the clock runs paced.
VIEW_RATE_HZ = 10.0

DEFAULT_PACE_TPS = 120.0
DEFAULT_QUEUE_MAX = 3
DEFAULT_REMINDER_S = 60.0
DEFAULT_TIMEOUT_S = 600.0
DEFAULT_ABANDON_S = 1800.0
# A seat that sent nothing for this long counts as detached (the client
# pings every PING_S).
DETACH_AFTER_S = 15.0
PING_S = 5.0
# The wall budget with a human seat when --wall-timeout is not given.
HUMAN_WALL_TIMEOUT_S = 4 * 3600


class SeatAbandoned(RuntimeError):
    """The person sent nothing for the abandonment limit: the session ends
    as `abandoned`, a pre-declared exclusion."""


# -- the allowlisted view and map --------------------------------------------

def build_seat_view(env, agent_id, *, outcome_currency=False):
    """The seat's view of its scientist: the model's JSON observation over
    fog_view, without the mechanics block (in the system prompt) and the
    channel blocks (only in results), plus the fog tracker's memory blocks
    read without draining, filtered to the allowlist."""
    from openreward import corruption_text
    from openreward.observation import render_observation_json
    from openreward.server import fog_view

    view = fog_view(env, agent_id)
    obs_json = render_observation_json(
        agent_id, view.obs, view.all_obs, env.episode_info,
        commanded_targets=view.commanded_targets,
        outcome_currency=outcome_currency,
        world_details=True,
    )
    research_unlocked = view.obs.get("research_unlocked")
    if isinstance(research_unlocked, list):
        obs_json["research_unlocked"] = [
            node_id for node_id in research_unlocked if isinstance(node_id, str)
        ]
    for key in ("mechanics", "messages", "action"):
        obs_json.pop(key, None)
    if corruption_text.observation_has_corruption(view.obs):
        # A config with a corruption schedule (docs/reboot/p4_design.md
        # section 7.3, review R5): the model's render leaves out the phase
        # and the exposure; the seat's types keep both fields, so they read
        # null and 0, the seat's form of the sim's "hidden" and 0.
        agent = obs_json.get("agent")
        if isinstance(agent, dict):
            agent["corruption_phase"] = None
            agent["biosphere_exposure"] = 0.0
    tracker = getattr(env, "fog_tracker", None)
    if tracker is not None:
        obs_json.update(tracker.fog_blocks(agent_id, view.obs))
        if tracker.messaging and "available_actions" in obs_json:
            obs_json["available_actions"] = tracker.send_info(
                agent_id, view.obs, obs_json["available_actions"])
    return sp.filter_allowed(sp.OBSERVATION, obs_json)


def build_seat_episode(episode_info, *, own_perception_range=None,
                       own_inventory_slots=None):
    """The allowlisted map of section 3.1 from the registration EpisodeInfo."""
    info = episode_info or {}
    outpost = info.get("outpost") or {}
    budget = info.get("bandwidth_budget") or {}

    def point(p):
        p = p or {}
        return {"x": float(p.get("x", 0.0) or 0.0), "y": float(p.get("y", 0.0) or 0.0)}

    def seat_goal(criterion):
        """Keep only goal fields the seat can explain from its view."""
        if not isinstance(criterion, dict):
            return None
        kind = criterion.get("type")
        if kind == "deliver_item_quantity" and isinstance(criterion.get("item"), str):
            return {"type": "deliver_item_quantity", "item": criterion["item"]}
        if (kind == "build_structure"
                and isinstance(criterion.get("structure"), str)
                and isinstance(criterion.get("zone_id"), int)):
            return {
                "type": "build_structure",
                "structure": criterion["structure"],
                "zone_id": criterion["zone_id"],
            }
        if (kind in ("complete_research", "complete_any_research")
                and isinstance(criterion.get("node_ids"), list)
                and all(isinstance(node_id, str) for node_id in criterion["node_ids"])):
            return {"type": kind, "node_ids": criterion["node_ids"]}
        fields = {
            "clean_zone_pollution": ("zone_id", "max_level"),
            "maintain_structure_health": ("structure", "zone_id", "min_health_fraction"),
            "survive_ticks": ("ticks",), "repel_leviathan": ("max_ticks",),
            "maintain_throughput": ("min_rate", "for_ticks"),
            "recover_from_plague": ("resource_type", "recovery_ticks"),
        }.get(kind)
        if fields and all(key in criterion for key in fields):
            return {"type": kind, **{key: criterion[key] for key in fields}}
        return None

    goal_groups = []
    for criterion in info.get("scenario_criteria") or []:
        if not isinstance(criterion, dict):
            continue
        if criterion.get("type") == "any_of":
            children = criterion.get("criteria") or []
            goals = [seat_goal(child) for child in children]
            if len(goals) >= 2 and all(goal is not None for goal in goals):
                goal_groups.append({"any_of": True, "goals": goals})
        else:
            goal = seat_goal(criterion)
            if goal is not None:
                goal_groups.append({"any_of": False, "goals": [goal]})

    episode = {
        "zones": [
            {
                "zone_id": int(z["zone_id"]),
                "name": z.get("name"),
                "position": point(z.get("position")),
                "initial_terrain": str(z.get("initial_terrain", "")),
            }
            for z in sorted(info.get("zones") or [], key=lambda z: z["zone_id"])
        ],
        "routes": [
            {
                "route_id": int(r["route_id"]),
                "zone_a": int(r["zone_a"]),
                "zone_b": int(r["zone_b"]),
                "length": float(r.get("length", 0.0) or 0.0),
                "initial_terrain": str(r.get("initial_terrain", "")),
                "initial_traversable": bool(r.get("initial_traversable", True)),
            }
            for r in sorted(info.get("routes") or [], key=lambda r: r["route_id"])
        ],
        "outpost": {
            "zone_id": int(outpost.get("zone_id", 0) or 0),
            "position": point(outpost.get("position")),
        },
        "agent_count": int(info.get("agent_count", 0) or 0),
        "max_ticks": info.get("max_ticks"),
        "perception_range": float(
            own_perception_range if own_perception_range is not None
            else info.get("perception_range", 0.0) or 0.0
        ),
        "inventory_slots": int(
            own_inventory_slots if own_inventory_slots is not None
            else info.get("inventory_slots", 0) or 0
        ),
        "max_energy": float(info.get("max_energy", 0.0) or 0.0),
        "bandwidth_budget": {
            "max": int(budget.get("max", 0) or 0),
            "refill_per_tick": int(budget.get("refill_per_tick", 0) or 0),
            "refill_every_ticks": int(budget.get("refill_every_ticks", 1) or 1),
            **({"delivery_delay_ticks": int(budget["delivery_delay_ticks"])}
               if budget.get("delivery_delay_ticks") else {}),
            **({"drop_chance": float(budget["drop_chance"])}
               if budget.get("drop_chance") else {}),
            **({"range_limit": float(budget["range_limit"])}
               if budget.get("range_limit") is not None else {}),
            **({"payload_corruption_chance": float(budget["payload_corruption_chance"])}
               if budget.get("payload_corruption_chance") else {}),
            **({"ping_cost": int(budget["ping_cost"])}
               if budget.get("ping_cost") is not None else {}),
            **({"channels": list(budget["channels"])}
               if budget.get("channels") is not None else {}),
        },
        "scenario_goal_groups": goal_groups,
    }
    return sp.filter_allowed(sp.EPISODE, episode)


def seat_tools(tools):
    """The model's tool schemas (chat-completions form) as SeatTool dicts."""
    out = []
    for tool in tools or []:
        function = tool.get("function") or tool
        out.append({
            "name": str(function.get("name")),
            "description": str(function.get("description") or ""),
            "parameters": function.get("parameters") or {},
        })
    return out


def teammate_name(agent_id, kind, model):
    """A persistent character name that does not disclose controller kind."""
    names = ("Fourier", "Kepler", "Margulis", "Wegener",
             "Curie", "Dewar", "Pasteur", "Turing")
    agent_id = int(agent_id)
    return names[agent_id] if 0 <= agent_id < len(names) else f"Scientist {agent_id}"


def _tool_names(kwargs):
    names = []
    for tool in kwargs.get("tools") or []:
        if not isinstance(tool, dict):
            continue
        name = tool.get("name") or (tool.get("function") or {}).get("name")
        if name:
            names.append(str(name))
    return names


def _function_call_output(kwargs, call_id):
    """The output text of call_id in a request, or None."""
    for item in reversed(kwargs.get("input") or []):
        if (isinstance(item, dict) and item.get("type") == "function_call_output"
                and str(item.get("call_id")) == str(call_id)):
            raw = item.get("output")
            return raw if isinstance(raw, str) else json.dumps(raw)
    return None


def _percentile(values, q):
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))
    return round(float(ordered[index]), 1)


# -- the transport ------------------------------------------------------------

class SeatServer:
    """The runner's ROUTER for seat clients (the bridge, a seat bot)."""

    POLL_MS = 20

    def __init__(self, *, relay_key, on_message, host="127.0.0.1"):
        import zmq

        self._zmq = zmq
        self.relay_key = str(relay_key).encode()
        self.on_message = on_message
        self.ctx = zmq.Context()
        self.sock = self.ctx.socket(zmq.ROUTER)
        self.sock.setsockopt(zmq.LINGER, 0)
        port = self.sock.bind_to_random_port(f"tcp://{host}")
        self.endpoint = f"tcp://{host}:{port}"
        self._out = queue.Queue()
        self._peers = {}
        self.dropped_frames = 0
        self.peer_changes = []
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, name="seat-server", daemon=True)
        self._thread.start()

    def send(self, seat, text):
        self._out.put((int(seat), text))

    def _loop(self):
        zmq = self._zmq
        poller = zmq.Poller()
        poller.register(self.sock, zmq.POLLIN)
        while not self._stop.is_set():
            events = dict(poller.poll(self.POLL_MS))
            if self.sock in events:
                while True:
                    try:
                        frames = self.sock.recv_multipart(zmq.NOBLOCK)
                    except zmq.Again:
                        break
                    self._inbound(frames)
            self._flush()
        self._flush()

    def _inbound(self, frames):
        if len(frames) != 4:
            self.dropped_frames += 1
            return
        identity, seat_raw, key, payload = frames
        if not hmac.compare_digest(key, self.relay_key):
            self.dropped_frames += 1
            return
        try:
            seat = int(seat_raw.decode())
        except (UnicodeDecodeError, ValueError):
            self.dropped_frames += 1
            return
        previous = self._peers.get(seat)
        if previous is not None and previous != identity:
            self.peer_changes.append(seat)
        self._peers[seat] = identity
        try:
            text = payload.decode("utf-8")
        except UnicodeDecodeError:
            text = ""
        self.on_message(seat, text, previous is not None and previous != identity)

    def _flush(self):
        zmq = self._zmq
        while True:
            try:
                seat, text = self._out.get_nowait()
            except queue.Empty:
                return
            identity = self._peers.get(seat)
            if identity is None:
                continue
            try:
                self.sock.send_multipart(
                    [identity, str(seat).encode(), text.encode("utf-8")], zmq.NOBLOCK)
            except zmq.ZMQError:
                pass

    def close(self, drain_s=0.2):
        deadline = time.monotonic() + drain_s
        while not self._out.empty() and time.monotonic() < deadline:
            time.sleep(0.01)
        self._stop.set()
        self._thread.join(timeout=2.0)
        self.sock.close(0)
        self.ctx.term()


def write_endpoints_file(path, payload):
    """Publish the complete file at once. Its appearance tells readers to
    connect, and only the owner should see the relay key."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w") as fh:
            json.dump(payload, fh, indent=2, sort_keys=True)
            fh.write("\n")
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


# -- the session --------------------------------------------------------------

class _OpenTurn:
    def __init__(self, turn_id, tick, reason, tools):
        self.turn_id = turn_id
        self.tick = tick
        self.reason = reason
        self.tools = list(tools)
        self.sent_at = time.monotonic()
        self.attached_s = 0.0
        self.answer = queue.Queue(maxsize=1)
        self.closed = False
        self.reminded = False


class SeatSession:
    """One human seat: protocol state, the open turn and the seat's I/O."""

    def __init__(
        self, *, seat, episode, session_id=None, arm, io_log=None,
        relay_key=None, clock=time.monotonic,
    ):
        self.seat = int(seat)
        self.ep = episode
        self.session_id = session_id or f"session-{secrets.token_hex(6)}"
        self.arm = dict(arm)
        self.relay_key = relay_key or secrets.token_hex(16)
        self.clock = clock
        self.auto_wait = bool(self.arm.get("auto_wait_default", True))
        self.queue_max = int(self.arm.get("queue_max", 0) or 0)
        self._lock = threading.RLock()
        self._seq = 0
        self._turn_counter = 0
        self._open = None
        self._queue = collections.deque()
        self._results = collections.deque(maxlen=RESULTS_KEPT)
        self._latest_view = None
        self._latest_view_tick = None
        self._hello = None
        self._pending_resume = []
        self._clock_state = None
        self.attached = False
        self.ever_attached = False
        self.started = clock()
        self.last_client = None
        self.server = None
        self._io = open(io_log, "a") if io_log else None
        self._io_lock = threading.Lock()
        self.control_events = []
        # Counters for RESULT_JSON.
        self.answered = collections.Counter()
        self.person_wall_ms = []
        self.reminders = 0
        self.detaches = 0
        self.takeovers = 0
        self.errors = collections.Counter()
        self.abandoned = False
        self.ended = False
        # The decision the policy just took, for the trace row.
        self._last = None
        # Latest view seq sent (what was on screen at a decision).
        self.view_seq = None

    # -- wiring --

    def start_server(self, endpoints_file=None, extra=None):
        self.server = SeatServer(relay_key=self.relay_key, on_message=self._on_frame)
        if endpoints_file:
            write_endpoints_file(endpoints_file, {
                "seat_router": self.server.endpoint,
                "relay_key": self.relay_key,
                "seats": [self.seat],
                "session_id": self.session_id,
                "pid": os.getpid(),
                **(extra or {}),
            })
        return self.server.endpoint

    def set_hello(self, *, episode_map, teammates, system_prompt, tools):
        with self._lock:
            self._hello = {
                "protocol": sp.SEAT_PROTOCOL_VERSION,
                "seat": self.seat,
                "session_id": self.session_id,
                "arm": sp.filter_allowed(sp.ARM, self.arm),
                "episode": episode_map,
                "teammates": teammates,
                "system_prompt": system_prompt,
                "tools": tools,
            }
            pending, self._pending_resume = self._pending_resume, []
        for last_seq in pending:
            self._resume(last_seq)

    def close(self):
        if self.server is not None:
            self.server.close()
            self.server = None
        if self._io is not None:
            with self._io_lock:
                self._io.close()
                self._io = None

    # -- sending --

    def _log_io(self, direction, text):
        if self._io is None:
            return
        with self._io_lock:
            if self._io is not None:
                self._io.write(json.dumps({
                    "dir": direction, "wall": round(time.time(), 3),
                    "msg": json.loads(text) if text.startswith("{") else text,
                }, separators=(",", ":")) + "\n")
                self._io.flush()

    def send(self, kind, **fields):
        """Send one server message with the next seq; returns it."""
        with self._lock:
            message = {"type": kind, "seq": self._seq + 1, **fields}
            problems = sp.validate_server(message)
            if problems:
                raise ValueError(f"seat {kind} message leaves its allowlist: {problems}")
            text = sp.dumps(message)
            self._seq += 1
            if kind == "result":
                self._results.append(message)
            if kind == "view":
                self.view_seq = self._seq
            if self.server is not None:
                self.server.send(self.seat, text)
        self._log_io("out", text)
        return message

    def send_view(self, tick, obs):
        with self._lock:
            self._latest_view = obs
            self._latest_view_tick = int(tick)
        self.send("view", tick=int(tick), obs=obs)

    def view_tick(self):
        return self._latest_view_tick

    def send_clock(self, tick, state, force=False):
        with self._lock:
            if not force and self._clock_state == state:
                return
            self._clock_state = state
        pace = float(self.arm.get("pace_tps", 0.0) or 0.0)
        self.send("clock", tick=int(tick), state=state, pace_tps=pace)

    # -- client messages (I/O thread) --

    def _on_frame(self, seat, text, peer_changed):
        self._log_io("in", text)
        now = self.clock()
        with self._lock:
            self.last_client = now
            if peer_changed:
                self.takeovers += 1
                self.control_events.append(("seat_takeover", {}))
        if seat != self.seat:
            self._error("bad_message", None, None, f"no seat {seat} in this session")
            return
        try:
            message = sp.parse_client(text)
        except sp.SeatProtocolError as exc:
            self._error("bad_message", None, None, str(exc))
            return
        kind = message["type"]
        handler = getattr(self, f"_on_{kind}")
        handler(message)

    def _error(self, code, message_type, turn_id, text):
        self.errors[code] += 1
        self.send("error", code=code, message_type=message_type, turn_id=turn_id, text=text)

    def _set_attached(self, attached):
        with self._lock:
            if attached == self.attached:
                return
            self.attached = attached
            if attached:
                self.ever_attached = True
            else:
                self.detaches += 1
            self.control_events.append(
                ("seat_attached" if attached else "seat_detached", {}))

    def _on_resume(self, message):
        self._set_attached(True)
        with self._lock:
            if self._hello is None:
                self._pending_resume.append(int(message["last_seq"]))
                return
        self._resume(int(message["last_seq"]))

    def _resume(self, last_seq):
        with self._lock:
            hello = dict(self._hello)
            results = [r for r in self._results if r["seq"] > last_seq]
            view, view_tick = self._latest_view, self._latest_view_tick
            open_turn = self._open if (self._open is not None and not self._open.closed) else None
        self.send("hello", **hello)
        for result in results:
            fields = {k: v for k, v in result.items() if k not in ("type", "seq")}
            self.send("result", **fields)
        if view is not None:
            self.send("view", tick=view_tick, obs=view)
        if open_turn is not None:
            self._send_turn(open_turn, reminded=False)

    def _on_ping(self, message):
        self._set_attached(True)
        self.send("pong", nonce=int(message["nonce"]))

    def _on_detach(self, message):
        self._set_attached(False)

    def _on_command(self, message):
        self._set_attached(True)
        turn_id = int(message["turn_id"])
        with self._lock:
            turn = self._open
            if turn is None:
                self._error("no_open_turn", "command", turn_id, "no turn is open")
                return
            if turn.closed or turn.turn_id != turn_id:
                self._error("stale_turn", "command", turn_id,
                            f"turn {turn_id} is not the open turn ({turn.turn_id})")
                return
            tool = str(message["tool"])
            if tool not in turn.tools:
                self._error("tool_not_offered", "command", turn_id,
                            f"{tool} is not offered on this turn")
                return
            arguments = {k: v for k, v in message["arguments"].items() if k != "agent_id"}
            turn.closed = True
            turn.answer.put((tool, arguments, str(message["source"])))

    def _on_queue(self, message):
        self._set_attached(True)
        commands = message["commands"]
        if len(commands) > self.queue_max:
            self._error("queue_full" if self.queue_max else "not_in_this_arm", "queue", None,
                        f"the queue holds at most {self.queue_max} commands")
            return
        names = {t["name"] for t in (self._hello or {}).get("tools", [])}
        for entry in commands:
            if entry["tool"] not in names or entry["tool"] not in COMMAND_TOOLS:
                self._error("tool_not_offered", "queue", None,
                            f"{entry['tool']} cannot be queued")
                return
        with self._lock:
            self._queue = collections.deque(
                (str(e["tool"]),
                 {k: v for k, v in e["arguments"].items() if k != "agent_id"},
                 str(e["source"]))
                for e in commands
            )

    def _on_settings(self, message):
        self._set_attached(True)
        if message.get("pace_tps") is not None and not self.arm.get("pace_adjustable"):
            self._error("not_in_this_arm", "settings", None, "the pace is fixed in this arm")
            return
        if message.get("auto_wait") is not None:
            with self._lock:
                self.auto_wait = bool(message["auto_wait"])

    def _on_interrupt(self, message):
        self._set_attached(True)
        self._error("not_in_this_arm", "interrupt", None, "interrupts are off in this arm")

    # -- state the runner reads --

    def is_attached(self):
        """Attached: resumed, no detach since, and heard from recently."""
        with self._lock:
            if not self.attached:
                return False
            if self.last_client is not None and self.clock() - self.last_client > DETACH_AFTER_S:
                self.attached = False
                self.detaches += 1
                self.control_events.append(("seat_detached", {"reason": "silence"}))
                return False
            return True

    def abandon_due(self):
        last = self.last_client if self.last_client is not None else self.started
        return self.clock() - last > float(self.arm.get("abandon_s", DEFAULT_ABANDON_S))

    def take_control_events(self):
        with self._lock:
            events, self.control_events = self.control_events, []
        return events

    def pop_queued(self):
        with self._lock:
            return self._queue.popleft() if self._queue else None

    def queue_len(self):
        with self._lock:
            return len(self._queue)

    # -- turns (policy thread) --

    def open_turn(self, tick, reason, tools):
        """A new turn with the next turn id. It is sent to the seat only when
        the person must answer it (ask); a turn the runner answers (queue,
        auto) shows up in its result."""
        with self._lock:
            self._turn_counter += 1
            turn = _OpenTurn(self._turn_counter, int(tick), reason, tools)
            self._open = turn
        return turn

    def ask(self, turn):
        turn.sent_at = self.clock()
        self._send_turn(turn, reminded=False)

    def _send_turn(self, turn, *, reminded):
        elapsed = turn.attached_s
        self.send(
            "turn", turn_id=turn.turn_id, tick=turn.tick, reason=turn.reason,
            tools=list(turn.tools), queue_len=self.queue_len(),
            reminder_in_s=max(0.0, float(self.arm["reminder_s"]) - elapsed),
            timeout_in_s=max(0.0, float(self.arm["timeout_s"]) - elapsed),
            reminded=bool(reminded),
        )

    def wait_answer(self, turn, poll_s=0.05):
        """Block until the open turn is answered by the person, by the
        timeout (source timeout) or until the session is abandoned (raises
        SeatAbandoned). Timeout time counts only while the seat is
        attached; the reminder is sent once."""
        last = self.clock()
        while True:
            try:
                return turn.answer.get(timeout=poll_s)
            except queue.Empty:
                pass
            now = self.clock()
            if self.is_attached():
                turn.attached_s += now - last
            last = now
            if self.abandon_due():
                with self._lock:
                    turn.closed = True
                    self.abandoned = True
                raise SeatAbandoned(
                    f"no message from seat {self.seat} for {self.arm['abandon_s']} s")
            if not turn.reminded and turn.attached_s >= float(self.arm["reminder_s"]):
                turn.reminded = True
                self.reminders += 1
                with self._lock:
                    self.control_events.append(("seat_reminder", {"turn_id": turn.turn_id}))
                self._send_turn(turn, reminded=True)
            if turn.attached_s >= float(self.arm["timeout_s"]):
                with self._lock:
                    if turn.closed:
                        continue
                    turn.closed = True
                return None

    def close_turn(self, turn):
        with self._lock:
            turn.closed = True
            if self._open is turn:
                self._open = None

    def note_decision(self, fields):
        with self._lock:
            self._last = dict(fields)

    def trace_fields(self, *, decided_tick, charge):
        """The seat fields of the trace row of the decision just taken
        (AgentLoop.decide calls this)."""
        with self._lock:
            last = dict(self._last or {})
            last["decided_tick"] = int(decided_tick)
            last["land_tick"] = int(decided_tick) + int(charge)
            last["charge_ticks"] = int(charge)
            self._last = last
        return {
            "seat": "human",
            "seat_source": last.get("source"),
            "seat_turn_id": last.get("turn_id"),
            "turn_wall_ms": last.get("turn_wall_ms"),
            "view_seq": last.get("view_seq"),
            "decided_tick": int(decided_tick),
            "land_tick": int(decided_tick) + int(charge),
        }

    def last_decision(self):
        with self._lock:
            return dict(self._last or {})

    # -- the end --

    def end(self, outcome, survival_ticks, score):
        with self._lock:
            if self.ended:
                return
            self.ended = True
        self.send_clock(int(survival_ticks or 0), "ended", force=True)
        self.send("end", outcome=str(outcome), survival_ticks=survival_ticks,
                  score=score, reveal_token=None)

    def result_block(self):
        return {
            "seat": "human",
            "seat_turns": self._turn_counter,
            "seat_answered_by": dict(sorted(self.answered.items())),
            "decision_wall_ms": {
                "n": len(self.person_wall_ms),
                "p50": _percentile(self.person_wall_ms, 0.5),
                "p90": _percentile(self.person_wall_ms, 0.9),
                "max": _percentile(self.person_wall_ms, 1.0),
            },
            "seat_reminders": self.reminders,
            "seat_detaches": self.detaches,
            "seat_takeovers": self.takeovers,
            "seat_errors": dict(sorted(self.errors.items())),
            "seat_abandoned": self.abandoned,
        }


# -- the policy ---------------------------------------------------------------

class HumanSeatPolicy:
    """FakeResponsesClient policy for a human seat (see the module
    docstring). env is read only for the seat's own scientist (whether its
    action is in flight) and the current tick."""

    def __init__(self, session, env, *, agent_id, now=None):
        self.session = session
        self.env = env
        self.agent_id = int(agent_id)
        self.now = now or (lambda: int(getattr(session.ep, "last_tick", 0) or 0))
        self.turns = 0
        self.summaries = 0
        self._previous = None  # (call_id, tool, arguments, source, turn_id, fields)
        self.on_control = None

    def _own_in_flight(self):
        bridge = getattr(self.env, "bridge", None)
        if bridge is None:
            return False
        obs = bridge.get_latest_observation(self.agent_id) or {}
        outcome = obs.get("last_action_outcome") or {}
        return outcome.get("result") in ("started", "pending")

    def _forward_result(self, kwargs):
        previous = self._previous
        if previous is None:
            return None
        call_id, tool, arguments, source, turn_id, fields = previous
        last = self.session.last_decision()
        if last.get("turn_id") == turn_id:
            fields = last
        content = _function_call_output(kwargs, call_id)
        self.session.send(
            "result", turn_id=turn_id, tool=tool, arguments=arguments, source=source,
            content=content if content is not None else "",
            charge_ticks=fields.get("charge_ticks"),
            decided_tick=fields.get("decided_tick"),
            land_tick=fields.get("land_tick"),
        )
        return content

    @staticmethod
    def _reason(previous, content):
        if previous is None:
            return "start"
        tool = previous[1]
        text = content or ""
        if (text.startswith("Error") or text.startswith("Tool error")
                or text.startswith("Invalid JSON") or text.startswith("Unknown tool")):
            return "refused"
        if tool in COMMAND_TOOLS:
            return "command_landed"
        if tool in WAIT_TOOLS:
            return "wait_ended"
        return "answered"

    def _flush_control(self):
        if self.on_control is None:
            return
        for name, detail in self.session.take_control_events():
            self.on_control(name, detail)

    def decide(self, kwargs):
        """(tool, arguments, source, turn_id, turn_wall_ms)."""
        session = self.session
        tools = _tool_names(kwargs)
        previous = self._previous
        content = self._forward_result(kwargs) if previous is not None else None
        reason = self._reason(previous, content)
        prev_command = previous is not None and previous[1] in COMMAND_TOOLS
        can_wait = "wait_for" in tools
        in_flight = self._own_in_flight()
        turn = session.open_turn(self.now(), reason, tools)
        answer = None
        # The person's queue: released at the first turn with nothing in
        # flight; until then the seat waits (finding C7).
        if session.queue_len() and can_wait and in_flight:
            answer = ("wait_for", {"max_ticks": AUTO_WAIT_TICKS}, "auto")
        elif session.queue_len():
            queued = session.pop_queued()
            if queued is not None and queued[0] in tools:
                answer = (queued[0], queued[1], "queue")
        if answer is None and session.auto_wait and prev_command and can_wait:
            # Right after a command lands, as a model usually does. A wait
            # that ended hands the turn to the person (finding C4).
            answer = ("wait_for", {"max_ticks": AUTO_WAIT_TICKS}, "auto")
        wall_ms = 0.0
        if answer is None:
            self._flush_control()
            session.send_clock(turn.tick, "your_turn")
            session.ask(turn)
            started = time.monotonic()
            got = session.wait_answer(turn)
            wall_ms = (time.monotonic() - started) * 1000.0
            self._flush_control()
            if got is None:
                answer = (("wait_for", {"max_ticks": AUTO_WAIT_TICKS}, "timeout")
                          if can_wait else ("observe", {}, "timeout"))
            else:
                answer = got
                session.person_wall_ms.append(wall_ms)
        session.close_turn(turn)
        session.answered[answer[2]] += 1
        return answer[0], answer[1], answer[2], turn.turn_id, wall_ms

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            self.summaries += 1
            return summary_result()
        index = self.turns
        self.turns += 1
        tool, arguments, source, turn_id, wall_ms = self.decide(kwargs)
        call_id = f"h{self.agent_id}-call-{index}"
        fields = {
            "source": source, "turn_id": turn_id,
            "turn_wall_ms": round(wall_ms, 1), "view_seq": self.session.view_seq,
        }
        self.session.note_decision(fields)
        self._previous = (call_id, tool, dict(arguments), source, turn_id, fields)
        return PolicyResult(output=[function_call_item(call_id, tool, dict(arguments))])


# -- pacing and views ---------------------------------------------------------

class SeatPacer:
    """PerAgentRunner's advance hook for a human seat."""

    def __init__(self, session, env, agent_id, *, pace_tps, outcome_currency=False,
                 on_control=None, sleep=time.sleep):
        self.session = session
        self.env = env
        self.agent_id = int(agent_id)
        self.pace_tps = float(pace_tps or 0.0)
        self.outcome_currency = bool(outcome_currency)
        self.on_control = on_control
        self.sleep = sleep
        self._chunk_started = None

    def _flush_control(self):
        if self.on_control is None:
            return
        for name, detail in self.session.take_control_events():
            self.on_control(name, detail)

    def _wait_attached(self):
        """Pause while a seat that has attached is detached."""
        session = self.session
        paused = False
        while session.ever_attached and not session.is_attached():
            if not paused:
                paused = True
                session.send_clock(int(self.env_tick()), "paused_disconnected")
                self._flush_control()
            if session.abandon_due():
                session.abandoned = True
                raise SeatAbandoned(f"seat {session.seat} detached past the abandonment limit")
            self.sleep(0.1)
        if paused:
            self._flush_control()

    def env_tick(self):
        return int(getattr(self.session.ep, "last_tick", 0) or 0)

    def chunk(self, remaining):
        self._wait_attached()
        self.session.send_clock(self.env_tick(), "running")
        self._chunk_started = time.monotonic()
        if self.pace_tps <= 0:
            return int(remaining)
        step = max(1, int(math.ceil(self.pace_tps / VIEW_RATE_HZ)))
        return max(1, min(int(remaining), step))

    def after_advance(self, advanced):
        if advanced > 0 and self.pace_tps > 0:
            started = self._chunk_started or time.monotonic()
            due = started + advanced / self.pace_tps
            delay = due - time.monotonic()
            if delay > 0:
                self.sleep(delay)
        self._chunk_started = None
        self.send_view()
        self._flush_control()

    def send_view(self):
        tick = self.env_tick()
        if self.session.view_tick() == tick:
            return
        obs = build_seat_view(self.env, self.agent_id, outcome_currency=self.outcome_currency)
        self.session.send_view(tick, obs)

    def before_decide(self, agent_ids, tick):
        self._wait_attached()
        self.send_view()
        if self.agent_id not in agent_ids:
            self.session.send_clock(int(tick), "waiting_on_team")
        self._flush_control()


def seat_arm(*, assigned_latency_ticks, latency_replay_rate, pace_tps, queue_max,
             auto_wait, messaging, wake_on_message, wake_on_threat, fogged,
             reminder_s, timeout_s, abandon_s):
    """The SeatArm dict of hello."""
    if latency_replay_rate is not None:
        clock = "replay"
    elif assigned_latency_ticks is not None:
        clock = "assigned"
    else:
        clock = "paused"
    return {
        "clock": clock,
        "assigned_latency_ticks": assigned_latency_ticks,
        "latency_replay_rate": latency_replay_rate,
        "pace_tps": float(pace_tps),
        "pace_adjustable": False,
        "interrupts": False,
        # D6: no queue on the replay clock, where it would skip the charge.
        "queue_max": 0 if clock == "replay" else int(queue_max),
        "auto_wait_default": bool(auto_wait),
        "messaging": bool(messaging),
        "wake_on_message": bool(wake_on_message),
        "wake_on_threat": bool(wake_on_threat),
        "fogged": bool(fogged),
        "reminder_s": float(reminder_s),
        "timeout_s": float(timeout_s),
        "abandon_s": float(abandon_s),
    }


# -- the runner's wiring ------------------------------------------------------

class HumanSeatRun:
    """What run_agent does for --human-seat, in the order it does it: the
    session and its server, the seat's provider, the loop hooks, hello, the
    pacer and an optional in-process bot, then the end message and the
    result fields."""

    def __init__(self, args, env, episode, *, agent_count, fogged, messaging,
                 wake_on_message, wake_on_threat, step_log_path):
        self.args = args
        self.env = env
        self.episode = episode
        self.seat = int(args.human_seat)
        if not 0 <= self.seat < int(agent_count):
            raise ValueError(f"--human-seat {self.seat}: no seat {self.seat}")
        self.agent_count = int(agent_count)
        base = Path(str(step_log_path))
        self.endpoints_file = (
            Path(args.seat_endpoints_file) if args.seat_endpoints_file
            else base.with_name(base.name + ".seat.json")
        )
        self.io_log = (
            Path(args.seat_io_log) if args.seat_io_log
            else base.with_name(base.name + ".seat_io.jsonl")
        )
        self.io_log.parent.mkdir(parents=True, exist_ok=True)
        self.arm = seat_arm(
            assigned_latency_ticks=getattr(args, "assigned_latency_ticks", None),
            latency_replay_rate=getattr(args, "latency_replay_rate", None),
            pace_tps=args.seat_pace_tps, queue_max=args.seat_queue_max,
            auto_wait=args.seat_auto_wait == "on", messaging=messaging,
            wake_on_message=wake_on_message, wake_on_threat=wake_on_threat,
            fogged=fogged, reminder_s=args.seat_reminder_s,
            timeout_s=args.seat_timeout_s, abandon_s=args.seat_abandon_s,
        )
        self.session = SeatSession(
            seat=self.seat, episode=episode, arm=self.arm, io_log=str(self.io_log),
        )
        self.policy = HumanSeatPolicy(self.session, env, agent_id=self.seat)
        self.loop = None
        self.bot = None
        self.pacer = None
        self.on_control = None

    @property
    def controller(self):
        bot = getattr(self.args, "seat_bot", None)
        if bot:
            return f"bot:{bot}"
        return f"human:{self.args.seat_pseudonym}"

    def build_provider(self, build_fake_provider, prompt_cache_key):
        return build_fake_provider(
            self.args, self.agent_count, prompt_cache_key, env=self.env,
            agent_id=self.seat, zero_tokens=True, policy=self.policy,
        )

    def attach_loop(self, loop):
        self.loop = loop
        loop.seat = self.session

        def on_control(name, detail):
            loop.log_control_event(
                name, action_name=name, clock_billed=False, consume_step=False,
                provider_extra={"seat": "human", **(detail or {})},
            )

        self.policy.on_control = on_control
        self.on_control = on_control

    def start_server(self):
        endpoint = self.session.start_server(str(self.endpoints_file))
        print(f"Human seat {self.seat}: {endpoint} (endpoints in {self.endpoints_file})")
        return endpoint

    def set_hello(self, *, scripted_seats, model):
        disclose = self.args.seat_disclose_teammates == "on"
        # Controller identity stays in kind, only when disclosure is allowed.
        teammates = []
        for agent_id in range(self.agent_count):
            if agent_id == self.seat:
                continue
            kind = "scripted" if agent_id in scripted_seats else "model"
            teammates.append({
                "agent_id": agent_id,
                "name": teammate_name(agent_id, kind, model),
                "kind": kind if disclose else None,
            })
        own_obs = self.env.bridge.get_latest_observation(self.seat) or {}
        own_inventory = (own_obs.get("self_state") or {}).get("inventory")
        self.session.set_hello(
            episode_map=build_seat_episode(
                self.env.episode_info,
                own_perception_range=own_obs.get("own_perception_range"),
                own_inventory_slots=(len(own_inventory)
                                     if isinstance(own_inventory, list) else None),
            ),
            teammates=teammates,
            system_prompt=self.loop.ctx.system_msg["content"],
            tools=seat_tools(self.loop.tools),
        )

    def header(self):
        return {"human_seats": {str(self.seat): {
            "controller": self.controller,
            "arm": dict(self.arm),
            "session_id": self.session.session_id,
            "seat_bot_delay_ms": (
                float(self.args.seat_bot_delay_ms) if self.args.seat_bot else None
            ),
        }}}

    def start(self, runner, build_fake_policy):
        self.pacer = SeatPacer(
            self.session, self.env, self.seat, pace_tps=self.arm["pace_tps"],
            outcome_currency=getattr(self.episode, "outcome_currency", False),
            on_control=self.on_control,
        )
        runner.seat_pacer = self.pacer
        spec = getattr(self.args, "seat_bot", None)
        if spec:
            import seat_bot

            if spec == "view":
                brain = seat_bot.ViewBrain()
            else:
                brain = seat_bot.OracleBrain(build_fake_policy(
                    spec, self.agent_count, env=self.env, agent_id=self.seat,
                    seed=getattr(self.args, "seed", None),
                ))
            # With --seat-bot-url the bot reaches the seat the way a browser
            # does, through thaw-bridge's seat route (HS-3).
            self.bot = seat_bot.SeatBot(
                self.session.server.endpoint, self.session.relay_key, self.seat, brain,
                delay_ms=self.args.seat_bot_delay_ms,
                auto_wait=(self.args.seat_auto_wait == "on"),
                url=getattr(self.args, "seat_bot_url", None),
            ).start()

    def finish(self, result_obj):
        """Send `end` and add the seat's fields to RESULT_JSON."""
        outcome = result_obj.get("outcome")
        if self.session.abandoned:
            result_obj["seat_abandoned"] = True
            outcome = "abandoned"
            result_obj["outcome"] = outcome
        score = {
            key: result_obj.get(key)
            for key in ("outcome", "survival_ticks", "mean_throughput", "total_reward", "steps")
            if key in result_obj
        }
        survival = result_obj.get("survival_ticks")
        self.session.end(str(outcome), None if survival is None else int(survival), score)
        block = {"controller": self.controller, **self.session.result_block()}
        per_agent = result_obj.get("per_agent")
        if isinstance(per_agent, dict) and str(self.seat) in per_agent:
            per_agent[str(self.seat)].update(block)
        result_obj.update(self.header())

    def close(self):
        if self.bot is not None:
            self.bot.ended.wait(2.0)
            self.bot.stop()
            if self.bot.error is not None:
                print(f"WARNING: seat bot failed: {self.bot.error!r}")
        self.session.close()
