"""Throwaway ZMQ harness for the environment-enforcement probes.

Launches the thaw-sim binary in manual-step + TCP + json mode against an
absolute --config path, drives registration/ready, and exposes deterministic
per-tick stepping so a caller can catch a mid-transit route freeze or sample a
subsystem drain at an exact tick. Based on tools/smoke_test.py wire handling.

Binary is resolved from THAW_SIM_BINARY (required for this environment because
builds land in a non-default CARGO_TARGET_DIR).
"""

from __future__ import annotations

import json
import os
import signal
import socket
import subprocess
import time

import zmq


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


class Sim:
    """Manual-step thaw-sim driver over TCP ZMQ."""

    def __init__(self, config_path: str, agent_count: int):
        self.config_path = config_path
        self.agent_count = agent_count
        self.proc = None
        self.ctx = zmq.Context()
        self.ctrl = None
        self.obs = None
        self.act = None
        self.state = None
        self.ports = None

    def start(self):
        binary = os.environ["THAW_SIM_BINARY"]
        self.ports = {k: _free_port() for k in ("obs", "act", "state", "ctrl")}
        cmd = [
            binary,
            "--manual-step",
            "--tcp",
            "--json-mode",
            "--config", self.config_path,
            "--zmq-obs", f"tcp://127.0.0.1:{self.ports['obs']}",
            "--zmq-act", f"tcp://127.0.0.1:{self.ports['act']}",
            "--zmq-state", f"tcp://127.0.0.1:{self.ports['state']}",
            "--zmq-ctrl", f"tcp://127.0.0.1:{self.ports['ctrl']}",
            "--handshake-timeout", "30",
        ]
        self.proc = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        time.sleep(1.0)
        if self.proc.poll() is not None:
            err = self.proc.stderr.read().decode(errors="replace")
            raise RuntimeError(f"sim exited immediately: {err}")

        self.ctrl = self.ctx.socket(zmq.REQ)
        self.ctrl.connect(f"tcp://127.0.0.1:{self.ports['ctrl']}")
        self.ctrl.setsockopt(zmq.RCVTIMEO, 15000)
        self.ctrl.setsockopt(zmq.SNDTIMEO, 15000)

        # Register then ready every agent; the sim blocks ticking until ready.
        for aid in range(self.agent_count):
            self._req({"type": "register", "agent_id": aid})
        for aid in range(self.agent_count):
            self._req({"type": "ready", "agent_id": aid})

        self.obs = self.ctx.socket(zmq.SUB)
        # Deep receive buffer so a chunked bulk-advance (read exactly N frames
        # per advance) never drops frames and desyncs the tick match.
        self.obs.setsockopt(zmq.RCVHWM, 500000)
        self.obs.connect(f"tcp://127.0.0.1:{self.ports['obs']}")
        # Subscribe to every agent id (4-byte little-endian prefix).
        for aid in range(self.agent_count):
            self.obs.setsockopt(zmq.SUBSCRIBE, aid.to_bytes(4, "little"))
        self.obs.setsockopt(zmq.RCVTIMEO, 20000)

        self.state = self.ctx.socket(zmq.SUB)
        self.state.setsockopt(zmq.RCVHWM, 500000)
        self.state.connect(f"tcp://127.0.0.1:{self.ports['state']}")
        self.state.setsockopt(zmq.SUBSCRIBE, b"")
        self.state.setsockopt(zmq.RCVTIMEO, 20000)

        self.act = self.ctx.socket(zmq.PUSH)
        self.act.connect(f"tcp://127.0.0.1:{self.ports['act']}")
        # Let SUB connections settle to avoid slow-joiner drops.
        time.sleep(0.4)

    def _req(self, obj: dict) -> dict:
        self.ctrl.send(json.dumps(obj).encode())
        resp = json.loads(self.ctrl.recv())
        if resp.get("status") != "ok":
            raise RuntimeError(f"ctrl {obj} -> {resp}")
        return resp

    def send_move(self, agent_id: int, x: float, y: float):
        payload = json.dumps({"Move": {"target": {"x": x, "y": y}}}).encode()
        self.act.send(agent_id.to_bytes(4, "little") + payload)
        # Give the PULL socket time to buffer before the next tick consumes it.
        time.sleep(0.1)

    def advance(self, count: int):
        self._req({"type": "advance_ticks", "count": int(count)})

    def _decode_obs(self, msg: bytes):
        agent_id = int.from_bytes(msg[0:4], "little")
        tick = int.from_bytes(msg[4:12], "little")
        obs = json.loads(msg[12:])
        return agent_id, tick, obs

    def read_agent_obs(self, agent_id: int, want_tick: int | None = None,
                       timeout_ms: int = 15000):
        """Read the newest observation for agent_id.

        If want_tick is set, drain until an observation with tick >= want_tick
        for that agent is seen and return it. Otherwise return the newest
        observation currently queued (draining the rest).
        """
        deadline = time.time() + timeout_ms / 1000.0
        latest = None
        # Blocking first read so we do not race an empty queue.
        while time.time() < deadline:
            try:
                a, t, o = self._decode_obs(self.obs.recv())
            except zmq.Again:
                break
            if a != agent_id:
                continue
            latest = (t, o)
            if want_tick is not None and t >= want_tick:
                break
            if want_tick is None:
                # Drain any further queued frames, keep newest.
                while True:
                    try:
                        a2, t2, o2 = self._decode_obs(self.obs.recv(zmq.DONTWAIT))
                    except zmq.Again:
                        break
                    if a2 == agent_id:
                        latest = (t2, o2)
                break
        return latest

    def drain_obs(self):
        while True:
            try:
                self.obs.recv(zmq.DONTWAIT)
            except zmq.Again:
                break

    def read_state(self, want_tick: int | None = None, timeout_ms: int = 15000):
        deadline = time.time() + timeout_ms / 1000.0
        latest = None
        while time.time() < deadline:
            try:
                raw = self.state.recv()
            except zmq.Again:
                break
            gs = json.loads(raw)
            latest = gs
            if want_tick is not None and gs.get("tick", 0) >= want_tick:
                break
            if want_tick is None:
                while True:
                    try:
                        raw2 = self.state.recv(zmq.DONTWAIT)
                    except zmq.Again:
                        break
                    latest = json.loads(raw2)
                break
        return latest

    def stop(self):
        try:
            if self.proc and self.proc.poll() is None:
                self.proc.send_signal(signal.SIGTERM)
                try:
                    self.proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                    self.proc.wait()
        finally:
            for s in (self.ctrl, self.obs, self.act, self.state):
                if s is not None:
                    s.close(0)
            self.ctx.term()
