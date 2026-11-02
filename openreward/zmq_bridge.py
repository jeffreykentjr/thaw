"""Multi-agent ZMQ client with background observation draining."""

from __future__ import annotations

import base64
from collections import deque
import json
import sys
import threading
import time

import zmq


# Most unread entries (messages and receipts together) kept per agent. When
# a controller falls this far behind, the oldest entries are dropped and
# counted in unread_overflow().
UNREAD_LIMIT = 256

# How long wait_for_requested_tick waits for the observations of the ticks
# the bridge has asked for. The wait itself ends on the observations, not on
# wall time; this bound only turns a sim that stopped publishing (a crash, a
# dropped message) into a loud failure instead of a hang. A starved CI
# runner delivers a tick's observations within a fraction of a second.
OBSERVATION_WAIT_TIMEOUT_S = 10.0


class ObservationWaitTimeout(RuntimeError):
    """The sim ran the requested ticks, but some scientist's observation of
    the last one did not arrive in time. Continuing would read that
    scientist one or more ticks stale, so the episode must stop."""


class ZmqBridge:
    # The maintained Python client stack can express every simulator action,
    # including episode-authored Interact controls. Advertising per seat lets
    # an interaction episode refuse an older external client before play.
    SUPPORTED_ACTIONS = (
        "noop", "move", "gather", "process", "deposit", "build", "repair",
        "maintenance", "repel", "send_message", "quarantine",
        "set_team_marker", "claim_team_task", "release_team_task",
        "store_raw", "take_raw", "publish_route", "give_raw", "interact",
    )
    """Connects to a running thaw-sim via ZMQ and manages multi-agent I/O."""

    def __init__(self, ports: dict):
        self._ports = ports
        self._ctx = zmq.Context()
        self._agent_count = 0
        self._obs_sockets = {}
        self._obs_buffers = {}
        self._obs_history = {}
        self._global_state = None
        self._rules_cache = None
        self._ctrl_lock = threading.Lock()
        # Action messages sent on the PUSH socket since connecting. Each
        # advance_ticks request carries it as actions_sent, and the sim
        # waits until it has received that many before running the ticks,
        # so an action sent before an advance cannot land a tick late while
        # it is still in flight (issue #292).
        self._act_lock = threading.Lock()
        self._actions_sent = 0
        self._shutdown = threading.Event()
        # The tick the sim will have reached once it has run every tick this
        # bridge asked for (manual-step mode). The sim starts at tick 0 and
        # publishes one observation per scientist per tick, so after an
        # advance every scientist's latest observation is at this tick
        # unless the episode ended first. A restore sets it to the restored
        # tick.
        self._requested_tick = 0
        # Notified by the drain thread whenever observations or the episode
        # end arrive.
        self._obs_cond = threading.Condition()
        self._init_unread()
        self.episode_finished = False
        self.terminal_data = None

        # Control socket (REQ/REP)
        # REQ_CORRELATE + REQ_RELAXED allow recovery from lost replies
        # (e.g., health_check timeout) without corrupting the socket state.
        self._ctrl = self._ctx.socket(zmq.REQ)
        self._ctrl.setsockopt(zmq.REQ_CORRELATE, 1)
        self._ctrl.setsockopt(zmq.REQ_RELAXED, 1)
        self._ctrl.connect(f"tcp://127.0.0.1:{ports['ctrl']}")
        self._ctrl.setsockopt(zmq.RCVTIMEO, 10000)
        self._ctrl.setsockopt(zmq.SNDTIMEO, 5000)

        # Action socket (PUSH)
        self._act = self._ctx.socket(zmq.PUSH)
        self._act.connect(f"tcp://127.0.0.1:{ports['act']}")

        # Global state socket (SUB, subscribe to all)
        self._state = self._ctx.socket(zmq.SUB)
        self._state.connect(f"tcp://127.0.0.1:{ports['state']}")
        self._state.setsockopt(zmq.SUBSCRIBE, b"")
        self._state.setsockopt(zmq.RCVTIMEO, 1000)

        self._drain_thread = None

    def register_all(self, agent_count: int):
        """Register agents, subscribe to observations, then mark agents ready.

        Continuous mode starts ticking immediately after the final `ready`
        handshake reply. Setting up SUB sockets first avoids dropping the
        earliest observations and keeps startup behavior closer to
        synchronous/manual-step mode.
        """
        self._agent_count = agent_count

        # Register each agent
        for aid in range(agent_count):
            self._ctrl.send(json.dumps({
                "type": "register",
                "agent_id": aid,
                "supported_actions": self.SUPPORTED_ACTIONS,
            }).encode())
            resp = json.loads(self._ctrl.recv())
            if resp.get("status") != "ok":
                raise RuntimeError(f"Failed to register agent {aid}: {resp}")

        # Create per-agent SUB sockets filtered by agent_id
        for aid in range(agent_count):
            sock = self._ctx.socket(zmq.SUB)
            sock.connect(f"tcp://127.0.0.1:{self._ports['obs']}")
            sock.setsockopt(zmq.SUBSCRIBE, aid.to_bytes(4, "little"))
            sock.setsockopt(zmq.RCVTIMEO, 1000)
            self._obs_sockets[aid] = sock
            self._obs_buffers[aid] = None
            self._obs_history[aid] = deque(maxlen=512)

        # Start background drain thread
        self._drain_thread = threading.Thread(
            target=self._drain_loop, daemon=True
        )
        self._drain_thread.start()

        # Ready each agent only after observation subscriptions exist.
        time.sleep(0.2)
        for aid in range(agent_count):
            self._ctrl.send(json.dumps({"type": "ready", "agent_id": aid}).encode())
            resp = json.loads(self._ctrl.recv())
            if resp.get("status") != "ok":
                raise RuntimeError(f"Failed to ready agent {aid}: {resp}")

    def send_action(self, agent_id: int, action):
        """Send action for a specific agent on the PUSH socket."""
        payload = agent_id.to_bytes(4, "little") + json.dumps(action).encode()
        with self._act_lock:
            self._act.send(payload)
            self._actions_sent += 1

    @property
    def actions_sent(self) -> int:
        """Action messages sent on the action socket since connecting."""
        with self._act_lock:
            return self._actions_sent

    def get_latest_observation(self, agent_id: int) -> dict | None:
        """Read latest observation from per-agent buffer. Non-blocking."""
        return self._obs_buffers.get(agent_id)

    def get_observation_at_tick(self, agent_id: int, tick: int) -> dict | None:
        """Return the buffered observation for the exact tick, if still retained."""
        history = self._obs_history.get(agent_id, ())
        for obs in reversed(history):
            obs_tick = obs.get("tick", 0)
            if obs_tick == tick:
                return obs
            if obs_tick < tick:
                break
        return None

    def wait_for_observations_at_tick(
            self, tick: int, agent_ids, timeout: float | None = None) -> None:
        """Wait for every named seat's exact observation, including at termination.

        A terminal state can arrive before the last seat observation. This
        wait does not treat episode_finished as a substitute for that view.
        """
        limit = OBSERVATION_WAIT_TIMEOUT_S if timeout is None else float(timeout)
        deadline = time.monotonic() + limit
        with self._obs_cond:
            while True:
                missing = [aid for aid in agent_ids
                           if self.get_observation_at_tick(aid, tick) is None]
                if not missing:
                    return
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ObservationWaitTimeout(
                        f"observations of tick {tick} missing for scientists "
                        f"{missing} after {limit:.1f} s")
                self._obs_cond.wait(remaining)

    def get_all_latest(self) -> dict[int, dict]:
        """Return dict of latest observation per agent from buffers."""
        return {
            aid: obs
            for aid, obs in self._obs_buffers.items()
            if obs is not None
        }

    def recent_observations(self, agent_id: int) -> list:
        """Return a snapshot list of the agent's buffered observation history.

        Used by the interrupt-detection path to look for the sim's
        deterministic Interrupted ActionResult on ticks that elapsed during a
        dispatch, without depending on which single observation happened to be
        latest when the poll loop exited (avoids relying on ordering luck).
        """
        return list(self._obs_history.get(agent_id, ()))

    def get_all_at_tick(self, tick: int) -> dict[int, dict]:
        """Return exact-tick observations for all agents that have them buffered."""
        return {
            aid: obs
            for aid in self._obs_history
            if (obs := self.get_observation_at_tick(aid, tick)) is not None
        }

    # -- Unread messages and receipts --
    #
    # A delivered message is in one tick's observation only, and a controller
    # that reads a later observation would never see it. The drain thread
    # therefore copies every observation's `messages` and `message_receipts`
    # into a per-agent unread queue, which the controller empties with
    # drain_unread() on its own schedule. Nothing depends on how deep the
    # observation history is.

    def _init_unread(self):
        self._unread_lock = threading.Lock()
        self._unread = {}
        self._unread_overflow = {}
        self._unread_overflow_since_drain = {}
        self._observation_listeners = []

    def add_observation_listener(self, listener):
        """Call listener(agent_id, observation) for every observation the
        drain thread receives, in arrival order, whether or not a controller
        reads it. The listener runs on the drain thread and must be quick;
        an exception it raises is reported on stderr and does not stop the
        drain."""
        with self._unread_lock:
            self._observation_listeners.append(listener)

    def _ingest_observation(self, agent_id: int, obs: dict):
        """Record one observation's messages and receipts as unread, then
        call the observation listeners."""
        entries = [("message", m) for m in obs.get("messages") or ()]
        entries += [("receipt", r) for r in obs.get("message_receipts") or ()]
        with self._unread_lock:
            if entries:
                queue = self._unread.setdefault(agent_id, deque())
                for entry in entries:
                    if len(queue) >= UNREAD_LIMIT:
                        queue.popleft()
                        self._unread_overflow[agent_id] = (
                            self._unread_overflow.get(agent_id, 0) + 1)
                        self._unread_overflow_since_drain[agent_id] = (
                            self._unread_overflow_since_drain.get(agent_id, 0) + 1)
                    queue.append(entry)
            listeners = list(self._observation_listeners)
        for listener in listeners:
            try:
                listener(agent_id, obs)
            except Exception as exc:  # noqa: BLE001 - keep draining
                print(f"zmq_bridge: observation listener failed: {exc!r}",
                      file=sys.stderr)

    def drain_unread(self, agent_id: int) -> dict:
        """Return and clear the agent's unread entries, oldest first:
        {"messages": [...], "receipts": [...], "overflow": n}. Messages and
        receipts are the observation's wire dicts. `overflow` counts the
        entries dropped since the previous drain because the queue was full."""
        with self._unread_lock:
            queue = self._unread.pop(agent_id, deque())
            overflow = self._unread_overflow_since_drain.pop(agent_id, 0)
        return {
            "messages": [entry for kind, entry in queue if kind == "message"],
            "receipts": [entry for kind, entry in queue if kind == "receipt"],
            "overflow": overflow,
        }

    def has_unread(self, agent_id: int) -> bool:
        """True when a message (not only a receipt) waits unread."""
        with self._unread_lock:
            return any(kind == "message"
                       for kind, _ in self._unread.get(agent_id, ()))

    def unread_overflow(self, agent_id: int) -> int:
        """Entries dropped from the agent's unread queue since connecting."""
        with self._unread_lock:
            return self._unread_overflow.get(agent_id, 0)

    def get_latest_global_state(self) -> dict | None:
        """Return latest GlobalState from state socket buffer."""
        return self._global_state

    def request_info(self) -> dict:
        """Send info request on ctrl socket, return episode info."""
        with self._ctrl_lock:
            self._ctrl.send(json.dumps({"type": "info"}).encode())
            resp = json.loads(self._ctrl.recv())
        return resp

    def request_advance_ticks(self, count: int = 1, *, observe: str | None = None) -> dict:
        """Advance the sim by a fixed number of ticks in manual-step mode.

        The request carries actions_sent, the number of actions this bridge
        has sent, so the sim reads every one of them before the first
        requested tick. The reply then also has actions_received. A sim
        that times out waiting answers status "error"; a sim older than the
        field ignores it and does not wait.

        observe="last" asks the sim to publish the scientists' observations
        only for the last requested tick (and from the tick the episode ends
        on), instead of every tick. The ticks in between then leave nothing
        in the observation buffers, the unread message queues or the
        observation listeners, so use it only when the caller reads just the
        last tick's view.
        """
        if observe not in (None, "every", "last"):
            raise ValueError("observe must be None, 'every' or 'last'")
        request = {"type": "advance_ticks", "count": count,
                   "actions_sent": self.actions_sent}
        if observe is not None:
            request["observe"] = observe
        with self._ctrl_lock:
            self._ctrl.send(json.dumps(request).encode())
            resp = json.loads(self._ctrl.recv())
            if resp.get("status") == "ok":
                self._requested_tick += int(count)
        return resp

    @property
    def requested_tick(self) -> int:
        """The tick the sim reaches once every requested tick has run."""
        return self._requested_tick

    def _team_ticks(self) -> dict:
        return {aid: int((self._obs_buffers.get(aid) or {}).get("tick", 0) or 0)
                for aid in self._obs_sockets}

    def wait_for_requested_tick(self, timeout: float | None = None) -> int:
        """Block until every scientist's latest observation has reached
        requested_tick, or the episode has ended. Returns requested_tick.

        advance_ticks is answered before the ticks run: the sim queues them
        and publishes each scientist's observation of each tick as it runs
        it. Reading the buffers before the last tick's observations have
        all arrived reads a scientist stale, and whatever is decided or
        dispatched next lands on a different tick than a replay would give
        it. So the wait has no short wall-clock cutoff: it ends when the
        observations are there. If they are not there after `timeout`
        seconds (default OBSERVATION_WAIT_TIMEOUT_S), it asks the sim
        whether the episode ended and otherwise raises
        ObservationWaitTimeout."""
        target = self._requested_tick
        limit = OBSERVATION_WAIT_TIMEOUT_S if timeout is None else float(timeout)
        start = time.monotonic()
        deadline = start + limit
        next_score_check = start + 1.0
        while True:
            with self._obs_cond:
                if self.episode_finished:
                    return target
                ticks = self._team_ticks()
                if ticks and min(ticks.values()) >= target:
                    return target
                now = time.monotonic()
                if now >= deadline:
                    break
                if now < next_score_check:
                    # The drain thread notifies on every arrival; the short
                    # bound only covers a notification that raced the check.
                    self._obs_cond.wait(min(deadline - now, 0.05))
                    continue
            # No observations for a second: the episode may have ended short
            # of the target with its terminal message dropped. The control
            # socket answers that authoritatively.
            next_score_check = time.monotonic() + 1.0
            if self._episode_ended():
                return target
        if self._episode_ended():
            return target
        raise ObservationWaitTimeout(
            f"observations of tick {target} did not all arrive within {limit:.0f} s "
            f"(latest tick per scientist: {self._team_ticks()}); stopping rather "
            "than reading a scientist stale")

    def _episode_ended(self) -> bool:
        score = self.request_final_score()
        if score is None:
            return False
        self.episode_finished = True
        if self.terminal_data is None:
            self.terminal_data = score
        return True

    def request_final_score(self) -> dict | None:
        """Request the authoritative terminal EpisodeScore over the control socket.

        The sim answers a `{"type": "final_score"}` control request with either
        the terminal EpisodeScore dict (same shape as the state-socket payload,
        carrying an "outcome" field) once the episode has ended, or
        `{"status": "pending"}` if it has not ended yet.

        Returns the parsed dict iff it contains "outcome" (i.e. it is a real
        terminal score); returns None for the pending case, for a malformed
        reply, or on any socket error. Callers treat None as "not authoritative
        yet" and retry / fall back accordingly -- never as a terminal loss.
        """
        with self._ctrl_lock:
            try:
                self._ctrl.send(json.dumps({"type": "final_score"}).encode())
                resp = json.loads(self._ctrl.recv())
            except (zmq.ZMQError, json.JSONDecodeError, UnicodeDecodeError):
                return None
        if isinstance(resp, dict) and "outcome" in resp:
            return resp
        return None

    def request_snapshot(self) -> dict:
        """Ask the sim for a world snapshot (manual-step mode only).

        Returns the reply dict. On success it has status "ok", the tick, the
        format_version and "snapshot" as bytes (decoded from the base64 the
        JSON control socket carries). On failure it has status "error" and
        an "error" message."""
        with self._ctrl_lock:
            self._ctrl.send(json.dumps({"type": "snapshot"}).encode())
            resp = json.loads(self._ctrl.recv())
        if resp.get("status") == "ok":
            resp["snapshot"] = base64.b64decode(resp["snapshot"])
        return resp

    def request_restore(self, snapshot: bytes) -> dict:
        """Replace the sim's world with a snapshot from request_snapshot.

        Returns the reply dict: status "ok" and the restored tick, or status
        "error" and a message."""
        payload = {
            "type": "restore",
            "snapshot": base64.b64encode(snapshot).decode("ascii"),
        }
        with self._ctrl_lock:
            self._ctrl.send(json.dumps(payload).encode())
            resp = json.loads(self._ctrl.recv())
            if resp.get("status") == "ok" and "tick" in resp:
                self._requested_tick = int(resp["tick"])
            return resp

    def replace_observations_after_restore(self, observations: dict[int, dict]) -> None:
        """Discard later-branch buffers and seed the saved filtered seat views."""
        with self._obs_cond:
            for aid in self._obs_sockets:
                obs = observations.get(aid)
                self._obs_buffers[aid] = obs
                history = self._obs_history[aid]
                history.clear()
                if obs is not None:
                    history.append(obs)
            self._global_state = None
            self.episode_finished = False
            self.terminal_data = None
            self._obs_cond.notify_all()
        with self._unread_lock:
            self._unread.clear()
            self._unread_overflow.clear()
            self._unread_overflow_since_drain.clear()

    def request_rules(self) -> str:
        """Send rules request on ctrl socket, return rules JSON string. Cached."""
        if self._rules_cache is not None:
            return self._rules_cache
        with self._ctrl_lock:
            self._ctrl.send(json.dumps({"type": "rules"}).encode())
            raw = self._ctrl.recv()
        self._rules_cache = raw.decode()
        return self._rules_cache

    def health_check(self) -> bool:
        """Check if sim is responsive via a short-timeout info request."""
        with self._ctrl_lock:
            try:
                old_timeout = self._ctrl.getsockopt(zmq.RCVTIMEO)
                self._ctrl.setsockopt(zmq.RCVTIMEO, 2000)
                self._ctrl.send(json.dumps({"type": "info"}).encode())
                resp = json.loads(self._ctrl.recv())
                self._ctrl.setsockopt(zmq.RCVTIMEO, old_timeout)
                return resp.get("status") == "ok"
            except zmq.ZMQError:
                return False

    def close(self):
        """Shut down the background thread and close all sockets.

        Safe to call multiple times.
        """
        if self._ctx is None:
            return
        self._shutdown.set()
        if self._drain_thread is not None:
            self._drain_thread.join(timeout=3)
            self._drain_thread = None
        # At teardown a disconnected simulator cannot receive queued messages.
        # Do not let ZeroMQ's default infinite linger block context termination.
        for sock in self._obs_sockets.values():
            sock.close(linger=0)
        self._obs_sockets.clear()
        self._act.close(linger=0)
        self._ctrl.close(linger=0)
        self._state.close(linger=0)
        self._ctx.term()
        self._ctx = None

    def _drain_loop(self):
        """Background thread: poll obs and state sockets, update buffers."""
        poller = zmq.Poller()
        for sock in self._obs_sockets.values():
            poller.register(sock, zmq.POLLIN)
        poller.register(self._state, zmq.POLLIN)

        while not self._shutdown.is_set():
            try:
                events = dict(poller.poll(timeout=100))
            except zmq.ZMQError:
                break

            arrived = False
            # Drain observation sockets
            for aid, sock in self._obs_sockets.items():
                if sock in events:
                    try:
                        while True:
                            msg = sock.recv(zmq.DONTWAIT)
                            if len(msg) > 12:
                                try:
                                    obs = json.loads(msg[12:])
                                except (json.JSONDecodeError, UnicodeDecodeError):
                                    continue
                                with self._obs_cond:
                                    self._obs_buffers[aid] = obs
                                    self._obs_history[aid].append(obs)
                                self._ingest_observation(aid, obs)
                                arrived = True
                    except zmq.Again:
                        pass

            # Drain state socket
            # State messages have format: [tick:8][json_payload]
            if self._state in events:
                try:
                    while True:
                        msg = self._state.recv(zmq.DONTWAIT)
                        if len(msg) > 8:
                            try:
                                state = json.loads(msg[8:])
                            except (json.JSONDecodeError, UnicodeDecodeError):
                                continue
                            with self._obs_cond:
                                self._global_state = state
                                # Check for episode end (EpisodeScore has "outcome")
                                if "outcome" in state:
                                    self.episode_finished = True
                                    self.terminal_data = state
                                    arrived = True
                except zmq.Again:
                    pass

            if arrived:
                with self._obs_cond:
                    self._obs_cond.notify_all()
