"""Multi-agent ZMQ client with background observation draining."""

import json
import threading

import zmq


class ZmqBridge:
    """Connects to a running thaw-sim via ZMQ and manages multi-agent I/O."""

    def __init__(self, ports: dict):
        self._ports = ports
        self._ctx = zmq.Context()
        self._agent_count = 0
        self._obs_sockets = {}
        self._obs_buffers = {}
        self._global_state = None
        self._rules_cache = None
        self._ctrl_lock = threading.Lock()
        self._shutdown = threading.Event()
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
        """Register and ready all agents, then set up per-agent obs sockets."""
        self._agent_count = agent_count

        # Register each agent
        for aid in range(agent_count):
            self._ctrl.send(json.dumps({"type": "register", "agent_id": aid}).encode())
            resp = json.loads(self._ctrl.recv())
            if resp.get("status") != "ok":
                raise RuntimeError(f"Failed to register agent {aid}: {resp}")

        # Ready each agent
        for aid in range(agent_count):
            self._ctrl.send(json.dumps({"type": "ready", "agent_id": aid}).encode())
            resp = json.loads(self._ctrl.recv())
            if resp.get("status") != "ok":
                raise RuntimeError(f"Failed to ready agent {aid}: {resp}")

        # Create per-agent SUB sockets filtered by agent_id
        for aid in range(agent_count):
            sock = self._ctx.socket(zmq.SUB)
            sock.connect(f"tcp://127.0.0.1:{self._ports['obs']}")
            sock.setsockopt(zmq.SUBSCRIBE, aid.to_bytes(4, "little"))
            sock.setsockopt(zmq.RCVTIMEO, 1000)
            self._obs_sockets[aid] = sock
            self._obs_buffers[aid] = None

        # Start background drain thread
        self._drain_thread = threading.Thread(
            target=self._drain_loop, daemon=True
        )
        self._drain_thread.start()

    def send_action(self, agent_id: int, action):
        """Send action for a specific agent on the PUSH socket."""
        payload = agent_id.to_bytes(4, "little") + json.dumps(action).encode()
        self._act.send(payload)

    def get_latest_observation(self, agent_id: int) -> dict | None:
        """Read latest observation from per-agent buffer. Non-blocking."""
        return self._obs_buffers.get(agent_id)

    def get_all_latest(self) -> dict[int, dict]:
        """Return dict of latest observation per agent from buffers."""
        return {
            aid: obs
            for aid, obs in self._obs_buffers.items()
            if obs is not None
        }

    def get_latest_global_state(self) -> dict | None:
        """Return latest GlobalState from state socket buffer."""
        return self._global_state

    def request_info(self) -> dict:
        """Send info request on ctrl socket, return episode info."""
        with self._ctrl_lock:
            self._ctrl.send(json.dumps({"type": "info"}).encode())
            resp = json.loads(self._ctrl.recv())
        return resp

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
        for sock in self._obs_sockets.values():
            sock.close()
        self._obs_sockets.clear()
        self._act.close()
        self._ctrl.close()
        self._state.close()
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
                                self._obs_buffers[aid] = obs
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
                            self._global_state = state
                            # Check for episode end (EpisodeScore has "outcome")
                            if "outcome" in state:
                                self.episode_finished = True
                                self.terminal_data = state
                except zmq.Again:
                    pass
