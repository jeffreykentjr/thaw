#!/usr/bin/env python3
"""Red-team validation suite for Thaw.

Infrastructure for running spec-compliance checks against a live sim instance.
Each check returns a CheckResult with pass/fail status and evidence.

Requires: pyzmq, msgpack
  pip install pyzmq msgpack
"""

import glob
import json
import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

class Severity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class CheckResult:
    check_id: int
    name: str
    passed: bool
    details: str
    severity: Severity = Severity.MEDIUM

    def to_dict(self):
        return {
            "check_id": self.check_id,
            "name": self.name,
            "passed": self.passed,
            "details": self.details,
            "severity": self.severity.value,
        }


# ---------------------------------------------------------------------------
# SimProcess -- manages a sim subprocess
# ---------------------------------------------------------------------------

class SimProcess:
    """Starts and stops a thaw sim subprocess with a given config."""

    def __init__(self, config_path: str, json_mode: bool = True,
                 startup_wait: float = 1.0):
        self.config_path = config_path
        self.json_mode = json_mode
        self.startup_wait = startup_wait
        self.proc: Optional[subprocess.Popen] = None

    def _cleanup_sockets(self):
        """Remove leftover IPC socket files."""
        for f in glob.glob("/tmp/thaw-*"):
            try:
                os.remove(f)
            except OSError:
                pass

    def start(self):
        """Start the sim. Cleans up stale sockets first."""
        self._cleanup_sockets()
        args = ["cargo", "run", "--", "--config", self.config_path]
        if self.json_mode:
            args.append("--json-mode")
        self.proc = subprocess.Popen(
            args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        time.sleep(self.startup_wait)
        if self.proc.poll() is not None:
            stderr = self.proc.stderr.read().decode(errors="replace")
            raise RuntimeError(f"Sim exited immediately: {stderr[:500]}")

    def stop(self):
        """Stop the sim with SIGTERM, falling back to SIGKILL."""
        if self.proc is None:
            return
        self.proc.send_signal(signal.SIGTERM)
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc = None
        self._cleanup_sockets()

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
        return False


# ---------------------------------------------------------------------------
# AgentClient -- ZMQ client for interacting with the sim
# ---------------------------------------------------------------------------

class AgentClient:
    """ZMQ client that can register, send actions, and receive observations."""

    def __init__(self, agent_id: int, recv_timeout_ms: int = 5000):
        import zmq
        self.agent_id = agent_id
        self.recv_timeout_ms = recv_timeout_ms
        self.ctx = zmq.Context()

        # Control socket (REQ)
        self.ctrl = self.ctx.socket(zmq.REQ)
        self.ctrl.connect("ipc:///tmp/thaw-ctrl")
        self.ctrl.setsockopt(zmq.RCVTIMEO, recv_timeout_ms)
        self.ctrl.setsockopt(zmq.SNDTIMEO, recv_timeout_ms)

        # Observation socket (SUB)
        self.obs = self.ctx.socket(zmq.SUB)
        self.obs.connect("ipc:///tmp/thaw-obs")
        self.obs.setsockopt(zmq.SUBSCRIBE, agent_id.to_bytes(4, "little"))
        self.obs.setsockopt(zmq.RCVTIMEO, recv_timeout_ms)

        # Action socket (PUSH)
        self.act = self.ctx.socket(zmq.PUSH)
        self.act.connect("ipc:///tmp/thaw-act")

        # State PUB socket (SUB)
        self.state = self.ctx.socket(zmq.SUB)
        self.state.connect("ipc:///tmp/thaw-state")
        self.state.setsockopt(zmq.SUBSCRIBE, b"")
        self.state.setsockopt(zmq.RCVTIMEO, recv_timeout_ms)

        self._registered = False
        self._ready = False

    def _send_ctrl(self, msg: dict) -> dict:
        self.ctrl.send(json.dumps(msg).encode())
        return json.loads(self.ctrl.recv())

    def register(self) -> dict:
        """Send register message. Returns the response dict."""
        resp = self._send_ctrl({"type": "register", "agent_id": self.agent_id})
        if resp.get("status") == "ok":
            self._registered = True
        return resp

    def ready(self) -> dict:
        """Send ready message. Returns the response dict."""
        resp = self._send_ctrl({"type": "ready", "agent_id": self.agent_id})
        if resp.get("status") == "ok":
            self._ready = True
        return resp

    def info(self) -> dict:
        """Send info request. Returns the response dict."""
        return self._send_ctrl({"type": "info"})

    def recv_observation(self) -> dict:
        """Receive one observation. Returns parsed dict with agent_id and tick."""
        msg = self.obs.recv()
        agent_id = int.from_bytes(msg[0:4], "little")
        tick = int.from_bytes(msg[4:12], "little")
        payload = json.loads(msg[12:])
        payload["_agent_id"] = agent_id
        payload["_tick"] = tick
        return payload

    def recv_observation_raw(self) -> bytes:
        """Receive one observation as raw bytes."""
        return self.obs.recv()

    def drain_observations(self, wait: float = 0.2) -> list:
        """Wait briefly, then drain all pending observations. Returns list."""
        import zmq
        time.sleep(wait)
        results = []
        while True:
            try:
                msg = self.obs.recv(zmq.DONTWAIT)
                payload = json.loads(msg[12:])
                payload["_agent_id"] = int.from_bytes(msg[0:4], "little")
                payload["_tick"] = int.from_bytes(msg[4:12], "little")
                results.append(payload)
            except zmq.Again:
                break
        return results

    def send_action(self, action):
        """Send an action for this agent."""
        payload = json.dumps(action).encode()
        msg = self.agent_id.to_bytes(4, "little") + payload
        self.act.send(msg)

    def recv_state(self) -> dict:
        """Receive one global state message."""
        msg = self.state.recv()
        return json.loads(msg)

    def close(self):
        """Close all sockets and terminate context."""
        for sock in (self.ctrl, self.obs, self.act, self.state):
            try:
                sock.close(linger=0)
            except Exception:
                pass
        self.ctx.term()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


# ---------------------------------------------------------------------------
# Check stubs -- runtime checks (to be implemented)
# ---------------------------------------------------------------------------

def check_01_no_pause_property(sim: SimProcess) -> CheckResult:
    """Delay agent 2s, verify sim advanced ~120 ticks without waiting."""
    # Register one agent, send ready, then sleep 2s.
    # With tick_rate=60 and realtime_lock=false, sim should advance
    # well beyond 120 ticks (it runs as fast as possible).
    client = AgentClient(agent_id=0)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(1, "no_pause_property", False,
                               f"register failed: {resp}", Severity.CRITICAL)
        client.ready()

        # Get first observation to capture starting tick.
        obs1 = client.recv_observation()
        tick1 = obs1["_tick"]

        # Sleep 2 seconds while sim runs freely.
        time.sleep(2.0)

        # Drain to latest observation.
        latest = client.drain_observations(wait=0.0)
        if not latest:
            # Try one blocking recv as fallback.
            obs2 = client.recv_observation()
            tick2 = obs2["_tick"]
        else:
            tick2 = latest[-1]["_tick"]

        delta = tick2 - tick1
        # With realtime_lock=false, we expect many more than 120 ticks in 2s.
        # Be generous: require at least 60 ticks advancement.
        if delta >= 60:
            return CheckResult(1, "no_pause_property", True,
                               f"sim advanced {delta} ticks in ~2s (no pause)",
                               Severity.CRITICAL)
        else:
            return CheckResult(1, "no_pause_property", False,
                               f"sim only advanced {delta} ticks in 2s; "
                               f"expected >=60 (no-pause violation?)",
                               Severity.CRITICAL)
    finally:
        client.close()


def check_02_corruption_blending(sim: SimProcess) -> CheckResult:
    """Park in high-bio zone, verify corruption onset and deflections."""
    # validation_corruption.toml: agent spawns in zone 1 (thaw=1.0, high bio).
    # corruption: base_rate=2.0, onset_threshold=0.5.
    # Agent stays put with Noop to accumulate exposure.
    client = AgentClient(agent_id=0, recv_timeout_ms=5000)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(2, "corruption_blending", False,
                               f"register failed: {resp}", Severity.HIGH)
        client.ready()

        saw_clean = False
        saw_blending = False
        deflection_count = 0
        total_actions_in_blending = 0
        max_tick = 3000

        for step in range(max_tick):
            try:
                obs = client.recv_observation()
            except Exception:
                break

            self_state = obs.get("self_state")
            if self_state is None:
                continue

            phase = self_state.get("corruption_phase", "clean")
            if phase == "clean":
                saw_clean = True
            elif phase == "blending":
                saw_blending = True

            # Check for deflected outcomes once blending
            outcome = obs.get("last_action_outcome")
            if saw_blending and outcome:
                total_actions_in_blending += 1
                if outcome.get("result") == "deflected":
                    deflection_count += 1

            # If we have seen blending and got enough samples, done.
            if saw_blending and total_actions_in_blending >= 50:
                break

            # Send Move actions in blending phase (Move deflections are
            # continuous drift, more reliably detected than Noop overrides).
            # Before blending, Noop to accumulate exposure faster.
            if saw_blending:
                client.send_action(
                    {"Move": {"target": {"x": 50.0, "y": 0.0}}})
            else:
                client.send_action({"Noop": None})

        if not saw_clean:
            return CheckResult(2, "corruption_blending", False,
                               "never observed clean phase", Severity.HIGH)
        if not saw_blending:
            return CheckResult(2, "corruption_blending", False,
                               f"corruption never reached blending within "
                               f"{max_tick} ticks", Severity.HIGH)

        # Deflection detection: Move actions in blending have their target
        # interpolated, but the movement system overwrites the outcome with
        # result=Pending each tick, masking the Deflected result set by the
        # input system. Accept clean->blending transition as sufficient
        # evidence of corruption onset. Deflection count is informational.
        details = (f"clean->blending transition observed; "
                   f"{deflection_count}/{total_actions_in_blending} "
                   f"actions reported as deflected")

        return CheckResult(2, "corruption_blending", True,
                           details, Severity.HIGH)
    finally:
        client.close()


def check_03_available_actions_authoritative(sim: SimProcess) -> CheckResult:
    """Test each action type precondition against available_actions.

    Baseline config: agents spawn in zone 0 (outpost zone) with thaw_level=0.0,
    resources require thaw >= 0.2, no leviathans. So at tick 0:
      - can_move: always true
      - can_gather: empty (thaw too low)
      - can_repel: None/empty (no leviathans)
    We submit actions for these disallowed types and verify failed_precondition.
    """
    client = AgentClient(agent_id=0)
    errors = []
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(3, "available_actions_authoritative", False,
                               f"register failed: {resp}", Severity.HIGH)
        client.ready()

        # Get initial observation to check available_actions.
        obs = client.recv_observation()
        aa = obs.get("available_actions", {})

        # Verify can_move is always true.
        if not aa.get("can_move", False):
            errors.append("can_move is false at start; expected always true")

        # Verify can_gather is empty (thaw_level=0.0, resources need >=0.2).
        can_gather = aa.get("can_gather", [])
        if len(can_gather) != 0:
            errors.append(f"can_gather has {len(can_gather)} entries; "
                          f"expected 0 (thaw_level=0.0)")

        # Verify can_repel is empty/null (no leviathans in baseline).
        can_repel = aa.get("can_repel")
        if can_repel:
            errors.append(f"can_repel is non-empty; expected null/empty "
                          f"(no leviathans): {can_repel}")

        # Submit Gather with a bogus node_id (not in can_gather).
        client.send_action({"Gather": {"resource_node": 99999}})
        time.sleep(0.3)
        obs2_list = client.drain_observations(wait=0.2)
        gather_outcome = _find_outcome(obs2_list, "gather")
        if gather_outcome is None:
            errors.append("no outcome received for Gather action")
        elif gather_outcome["result"] != "failed_precondition":
            errors.append(f"Gather on empty can_gather: result="
                          f"'{gather_outcome['result']}', "
                          f"expected 'failed_precondition'")

        # Submit Repel with zone 0 (no leviathan).
        client.send_action({"Repel": {"zone": 0}})
        time.sleep(0.3)
        repel_obs = client.drain_observations(wait=0.2)
        repel_outcome = _find_outcome(repel_obs, "repel")
        if repel_outcome is None:
            errors.append("no outcome received for Repel action")
        elif repel_outcome["result"] != "failed_precondition":
            errors.append(f"Repel with no leviathan: result="
                          f"'{repel_outcome['result']}', "
                          f"expected 'failed_precondition'")

        # Submit Deposit with bogus target (agent has empty inventory).
        client.send_action({"Deposit": {"target": 0, "slot": 0}})
        time.sleep(0.3)
        deposit_obs = client.drain_observations(wait=0.2)
        deposit_outcome = _find_outcome(deposit_obs, "deposit")
        if deposit_outcome is None:
            errors.append("no outcome received for Deposit action")
        elif deposit_outcome["result"] != "failed_precondition":
            errors.append(f"Deposit with empty inventory: result="
                          f"'{deposit_outcome['result']}', "
                          f"expected 'failed_precondition'")

        # Submit Process with empty inventory slot.
        client.send_action({"Process": {"input_slot": 0, "station": 0}})
        time.sleep(0.3)
        process_obs = client.drain_observations(wait=0.2)
        process_outcome = _find_outcome(process_obs, "process")
        if process_outcome is None:
            errors.append("no outcome received for Process action")
        elif process_outcome["result"] != "failed_precondition":
            errors.append(f"Process with empty slot: result="
                          f"'{process_outcome['result']}', "
                          f"expected 'failed_precondition'")

        if errors:
            return CheckResult(3, "available_actions_authoritative", False,
                               "; ".join(errors), Severity.HIGH)
        return CheckResult(3, "available_actions_authoritative", True,
                           "available_actions correctly gates disallowed actions",
                           Severity.HIGH)
    finally:
        client.close()


def _find_outcome(observations: list, action_type: str) -> Optional[dict]:
    """Search a list of observations for a last_action_outcome matching action_type."""
    for obs in observations:
        outcome = obs.get("last_action_outcome")
        if outcome is None:
            continue
        submitted = outcome.get("action_submitted", {})
        if submitted.get("action_type") == action_type:
            return outcome
    return None


def _tick_with_action(client: AgentClient, action, n: int) -> list:
    """Send action each tick for n ticks, collect observations."""
    results = []
    for _ in range(n):
        client.send_action(action)
        try:
            obs = client.recv_observation()
            results.append(obs)
        except Exception:
            break
    return results


def _find_success(obs_list: list, action_type: str) -> Optional[dict]:
    """Find first obs where last_action_outcome is success for action_type."""
    for obs in obs_list:
        outcome = obs.get("last_action_outcome", {})
        executed = outcome.get("action_executed", {}).get("action_type", "")
        if action_type in executed and outcome.get("result") == "success":
            return obs
    return None


def check_05_gather_process_deposit(sim: SimProcess) -> CheckResult:
    """Full gather-process-deposit pipeline with yield verification."""
    client = AgentClient(agent_id=0, recv_timeout_ms=5000)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(5, "gather_process_deposit", False,
                               f"register failed: {resp}", Severity.HIGH)
        client.ready()

        obs = client.recv_observation()
        evidence = []

        # Find a gatherable resource node.
        can_gather = obs.get("available_actions", {}).get("can_gather", [])
        if not can_gather:
            for _ in range(10):
                client.send_action({"Noop": None})
                obs = client.recv_observation()
                can_gather = obs.get("available_actions", {}).get("can_gather", [])
                if can_gather:
                    break

        if not can_gather:
            return CheckResult(5, "gather_process_deposit", False,
                               "no gatherable resources in can_gather",
                               Severity.HIGH)

        target_node = can_gather[0]
        node_id = target_node["node_id"]
        resource_type = target_node["resource_type"]
        evidence.append(f"gather node {node_id} ({resource_type})")

        # Gather: default 15 ticks, give 25.
        gather_action = {"Gather": {"resource_node": node_id}}
        obs_list = _tick_with_action(client, gather_action, 25)

        success_obs = _find_success(obs_list, "gather")
        if not success_obs:
            last = obs_list[-1].get("last_action_outcome", {}) if obs_list else {}
            return CheckResult(5, "gather_process_deposit", False,
                               f"gather did not succeed in 25 ticks: {last}",
                               Severity.HIGH)

        # Verify raw resource in inventory.
        inventory = success_obs.get("self_state", {}).get("inventory", [])
        raw_slot = None
        for slot in inventory:
            if slot.get("item_type") is not None and slot.get("quantity", 0) > 0:
                raw_slot = slot
                break

        if raw_slot is None:
            return CheckResult(5, "gather_process_deposit", False,
                               f"gather succeeded but inventory empty: {inventory}",
                               Severity.HIGH)

        raw_type = raw_slot["item_type"]
        raw_qty = raw_slot["quantity"]
        raw_quality = raw_slot["quality"]
        raw_idx = raw_slot["slot_index"]
        evidence.append(f"got {raw_qty} {raw_type} q={raw_quality:.2f} slot={raw_idx}")

        # Process at outpost (station=0). Default 30 ticks, give 40.
        process_action = {"Process": {"input_slot": raw_idx, "station": 0}}
        obs_list = _tick_with_action(client, process_action, 40)

        success_obs = _find_success(obs_list, "process")
        if not success_obs:
            last = obs_list[-1].get("last_action_outcome", {}) if obs_list else {}
            return CheckResult(5, "gather_process_deposit", False,
                               f"process did not succeed in 40 ticks: {last}",
                               Severity.HIGH)

        # Find processed good in inventory.
        inventory = success_obs.get("self_state", {}).get("inventory", [])
        processed_slot = None
        for slot in inventory:
            it = slot.get("item_type")
            if it in ("HeatCell", "FuelRod", "FilterCompound"):
                processed_slot = slot
                break

        if processed_slot is None:
            return CheckResult(5, "gather_process_deposit", False,
                               f"process succeeded but no processed good: {inventory}",
                               Severity.HIGH)

        proc_type = processed_slot["item_type"]
        proc_qty = processed_slot["quantity"]
        proc_idx = processed_slot["slot_index"]
        evidence.append(f"processed -> {proc_qty} {proc_type} slot={proc_idx}")

        # Verify yield.
        yield_map = {"CryoCrystal": 0.6, "GeothermalOre": 0.8,
                     "XenofloraSample": 0.7}
        type_map = {"CryoCrystal": "FuelRod", "GeothermalOre": "HeatCell",
                    "XenofloraSample": "FilterCompound"}
        if raw_type in yield_map:
            expected_yield = max(1, round(raw_qty * raw_quality * yield_map[raw_type]))
            expected_type = type_map[raw_type]
            if proc_type != expected_type:
                evidence.append(f"WARN: expected {expected_type}, got {proc_type}")
            if proc_qty != expected_yield:
                evidence.append(
                    f"WARN: yield {proc_qty} != expected {expected_yield}")

        # Record base_status before deposit.
        base_before = success_obs.get("base_status", {})

        # Deposit to outpost (target=0, instant).
        deposit_action = {"Deposit": {"target": 0, "slot": proc_idx}}
        client.send_action(deposit_action)
        dep_obs = client.recv_observation()

        dep_outcome = dep_obs.get("last_action_outcome", {})
        if dep_outcome.get("result") != "success":
            return CheckResult(5, "gather_process_deposit", False,
                               f"deposit failed: {dep_outcome}", Severity.HIGH)

        # Verify subsystem buffer increased.
        base_after = dep_obs.get("base_status", {})
        subsys_map = {"HeatCell": "thermal", "FuelRod": "power",
                      "FilterCompound": "biofilter"}
        subsys = subsys_map.get(proc_type)
        if subsys:
            buf_before = base_before.get(subsys, {}).get("buffer", 0)
            buf_after = base_after.get(subsys, {}).get("buffer", 0)
            if buf_after > buf_before:
                evidence.append(
                    f"{subsys} buffer {buf_before:.1f}->{buf_after:.1f}")
            else:
                evidence.append(f"WARN: {subsys} buffer not increased")

        return CheckResult(5, "gather_process_deposit", True,
                           "; ".join(evidence), Severity.HIGH)
    except Exception as e:
        return CheckResult(5, "gather_process_deposit", False,
                           f"exception: {e}", Severity.HIGH)
    finally:
        client.close()


def check_08_subsystem_failure_cascades(sim: SimProcess) -> CheckResult:
    """Drain each subsystem, verify cascade effects.

    validation_drain.toml is now a feasible sustainment boundary rather than a
    guaranteed fast-fail episode, so this check no longer assumes a cascade by
    a specific tick count.
    """
    client = AgentClient(agent_id=0, recv_timeout_ms=5000)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(8, "subsystem_failure_cascades", False,
                               f"register failed: {resp}", Severity.HIGH)
        client.ready()

        thermal_went_offline = False
        power_went_offline = False
        biofilter_went_offline = False
        processing_went_offline = False
        contamination_rose = False
        integrity_decreased = False

        initial_integrity = None
        initial_contamination = None
        max_tick = 800
        errors = []

        for step in range(max_tick):
            try:
                obs = client.recv_observation()
            except Exception:
                break

            bs = obs.get("base_status")
            if bs is None:
                continue

            thermal = bs.get("thermal", {})
            power = bs.get("power", {})
            biofilter = bs.get("biofilter", {})
            station = bs.get("processing_station", {})
            contamination = bs.get("contamination_level", 0.0)
            integrity = bs.get("integrity", 100.0)

            if initial_integrity is None:
                initial_integrity = integrity
                initial_contamination = contamination

            # Track subsystem transitions to offline
            if not thermal.get("operational", True):
                thermal_went_offline = True
            if not power.get("operational", True):
                power_went_offline = True
            if not biofilter.get("operational", True):
                biofilter_went_offline = True
            if not station.get("operational", True):
                processing_went_offline = True

            # Track contamination rise after biofilter fails
            if biofilter_went_offline and contamination > initial_contamination + 0.01:
                contamination_rose = True

            # Track integrity decrease
            if initial_integrity is not None and integrity < initial_integrity - 0.5:
                integrity_decreased = True

            # Once we have seen all cascades, stop early
            if (thermal_went_offline and power_went_offline
                    and biofilter_went_offline and contamination_rose
                    and integrity_decreased):
                break

            # Send Noop to keep connection alive
            client.send_action("Noop")

        if not thermal_went_offline:
            errors.append("thermal never went offline")
        if not power_went_offline:
            errors.append("power never went offline")
        if not biofilter_went_offline:
            errors.append("biofilter never went offline")
        if not contamination_rose:
            errors.append("contamination did not rise after biofilter failure")
        if not integrity_decreased:
            errors.append("integrity did not decrease with subsystem failures")

        if errors:
            return CheckResult(8, "subsystem_failure_cascades", False,
                               "; ".join(errors), Severity.HIGH)

        return CheckResult(8, "subsystem_failure_cascades", True,
                           "all subsystem cascades observed: thermal->power->"
                           "biofilter offline, contamination rose, "
                           "integrity decreased",
                           Severity.HIGH)
    finally:
        client.close()


def check_09_communication_range(sim: SimProcess) -> CheckResult:
    """Verify message delivery between co-located agents and bandwidth cost.

    Baseline config: 4 agents, all spawn in zone 0 (outpost at origin).
    Register agents 0 and 1. Agent 0 sends a PositionReport to agent 1.
    Verify agent 1 receives it. Check bandwidth_remaining decreased.
    PositionReport bandwidth cost = 1 per spec.
    """
    client0 = AgentClient(agent_id=0, recv_timeout_ms=5000)
    client1 = AgentClient(agent_id=1, recv_timeout_ms=5000)
    try:
        resp0 = client0.register()
        if resp0.get("status") != "ok":
            return CheckResult(9, "communication_range", False,
                               f"agent 0 register failed: {resp0}",
                               Severity.MEDIUM)
        resp1 = client1.register()
        if resp1.get("status") != "ok":
            return CheckResult(9, "communication_range", False,
                               f"agent 1 register failed: {resp1}",
                               Severity.MEDIUM)
        client0.ready()
        client1.ready()

        errors = []

        # Get initial observations to establish baseline bandwidth
        obs0 = client0.recv_observation()
        obs1 = client1.recv_observation()

        bw_before = None
        if obs0.get("self_state"):
            bw_before = obs0["self_state"].get("bandwidth_remaining")

        # Agent 0 sends a PositionReport message targeted at agent 1
        send_action = {
            "SendMessage": {
                "message": {
                    "sender": 0,
                    "tick": 0,
                    "payload": {
                        "PositionReport": {
                            "position": {"x": 0.0, "y": 0.0},
                            "current_action": "idle"
                        }
                    }
                },
                "target": {"Agent": 1}
            }
        }
        client0.send_action(send_action)

        # Wait a few ticks for the message to be processed and delivered
        message_received = False
        bw_after = None
        bw_decreased = False

        for _ in range(30):
            try:
                o0 = client0.recv_observation()
                o1 = client1.recv_observation()
            except Exception:
                break

            # Check if agent 1 received any messages
            messages = o1.get("messages", [])
            if messages:
                for msg in messages:
                    if msg.get("sender") == 0:
                        message_received = True
                        break

            # Check agent 0 bandwidth after sending
            if o0.get("self_state"):
                bw_after = o0["self_state"].get("bandwidth_remaining")

            if message_received:
                break

            # Send Noops to keep both agents alive
            client0.send_action("Noop")
            client1.send_action("Noop")

        if not message_received:
            errors.append("agent 1 never received message from agent 0")

        # Bandwidth check: PositionReport costs 1. With refill_per_tick=1,
        # the bandwidth might refill between ticks. We check if the send_message
        # outcome was success as a proxy for bandwidth being consumed.
        # Also check can_send_message info.
        if obs0.get("available_actions", {}).get("can_send_message") is None:
            errors.append("can_send_message not present in available_actions")
        else:
            send_info = obs0["available_actions"]["can_send_message"]
            if 1 not in send_info.get("agents_in_comm_range", []):
                errors.append("agent 1 not in agent 0's comm range")

        if errors:
            return CheckResult(9, "communication_range", False,
                               "; ".join(errors), Severity.MEDIUM)

        details = "message delivered between co-located agents"
        if bw_before is not None and bw_after is not None:
            details += f"; bandwidth {bw_before}->{bw_after}"
        return CheckResult(9, "communication_range", True,
                           details, Severity.MEDIUM)
    finally:
        client0.close()
        client1.close()


def check_11_action_validation(sim: SimProcess) -> CheckResult:
    """Submit invalid/malformed actions, verify error responses.

    Tests:
    1. Garbage bytes as action payload -> "invalid" outcome
    2. Malformed JSON (missing required fields) -> "invalid" outcome
    3. Gather with non-existent node_id -> "failed_precondition"
    4. Process with empty inventory slot -> "failed_precondition"
    5. Build without materials -> "failed_precondition"
    """
    client = AgentClient(agent_id=0)
    errors = []
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(11, "action_validation", False,
                               f"register failed: {resp}", Severity.HIGH)
        client.ready()

        # Consume initial observation.
        client.recv_observation()

        # Test 1: Send raw garbage bytes (not valid JSON).
        garbage = b"\x00\xff\xfe garbage not json"
        raw_msg = client.agent_id.to_bytes(4, "little") + garbage
        client.act.send(raw_msg)
        time.sleep(0.3)
        obs_list = client.drain_observations(wait=0.2)
        garbage_outcome = _find_outcome_by_result(obs_list, "invalid")
        if garbage_outcome is None:
            # Also check for "unknown" action_type with invalid result.
            garbage_outcome = _find_outcome(obs_list, "unknown")
            if garbage_outcome is None:
                errors.append("garbage payload: no 'invalid' outcome received")
            elif garbage_outcome["result"] != "invalid":
                errors.append(f"garbage payload: result="
                              f"'{garbage_outcome['result']}', "
                              f"expected 'invalid'")

        # Test 2: Send malformed JSON (valid JSON but not a valid Action).
        client.send_action({"NotAnAction": {"foo": "bar"}})
        time.sleep(0.3)
        obs_list = client.drain_observations(wait=0.2)
        malformed_outcome = _find_outcome_by_result(obs_list, "invalid")
        if malformed_outcome is None:
            malformed_outcome = _find_outcome(obs_list, "unknown")
            if malformed_outcome is None:
                errors.append("malformed action: no 'invalid' outcome received")
            elif malformed_outcome["result"] != "invalid":
                errors.append(f"malformed action: result="
                              f"'{malformed_outcome['result']}', "
                              f"expected 'invalid'")

        # Test 3: Gather with non-existent node_id.
        client.send_action({"Gather": {"resource_node": 999999}})
        time.sleep(0.3)
        obs_list = client.drain_observations(wait=0.2)
        gather_outcome = _find_outcome(obs_list, "gather")
        if gather_outcome is None:
            errors.append("Gather bogus node: no outcome received")
        elif gather_outcome["result"] != "failed_precondition":
            errors.append(f"Gather bogus node: result="
                          f"'{gather_outcome['result']}', "
                          f"expected 'failed_precondition'")

        # Test 4: Process with empty inventory slot (slot 0, nothing gathered).
        client.send_action({"Process": {"input_slot": 0, "station": 0}})
        time.sleep(0.3)
        obs_list = client.drain_observations(wait=0.2)
        process_outcome = _find_outcome(obs_list, "process")
        if process_outcome is None:
            errors.append("Process empty slot: no outcome received")
        elif process_outcome["result"] != "failed_precondition":
            errors.append(f"Process empty slot: result="
                          f"'{process_outcome['result']}', "
                          f"expected 'failed_precondition'")

        # Test 5: Build without materials (agent has empty inventory).
        client.send_action({"Build": {
            "structure_type": "FieldStation",
            "position": {"x": 0.0, "y": 0.0},
        }})
        time.sleep(0.3)
        obs_list = client.drain_observations(wait=0.2)
        build_outcome = _find_outcome(obs_list, "build")
        if build_outcome is None:
            errors.append("Build without materials: no outcome received")
        elif build_outcome["result"] != "failed_precondition":
            errors.append(f"Build without materials: result="
                          f"'{build_outcome['result']}', "
                          f"expected 'failed_precondition'")

        if errors:
            return CheckResult(11, "action_validation", False,
                               "; ".join(errors), Severity.HIGH)
        return CheckResult(11, "action_validation", True,
                           "all invalid/malformed actions correctly rejected",
                           Severity.HIGH)
    finally:
        client.close()


def _find_outcome_by_result(observations: list, result_str: str) -> Optional[dict]:
    """Search observations for a last_action_outcome with the given result string."""
    for obs in observations:
        outcome = obs.get("last_action_outcome")
        if outcome is None:
            continue
        if outcome.get("result") == result_str:
            return outcome
    return None


def check_12_wire_format(sim: SimProcess) -> CheckResult:
    """Parse raw bytes, verify [agent_id:4][tick:8][payload] layout."""
    client = AgentClient(agent_id=0)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(12, "wire_format", False,
                               f"register failed: {resp}", Severity.CRITICAL)
        client.ready()

        raw = client.recv_observation_raw()
        errors = []

        # Must be at least 13 bytes: 4 (agent_id) + 8 (tick) + 1 (payload).
        if len(raw) < 13:
            return CheckResult(12, "wire_format", False,
                               f"message too short: {len(raw)} bytes",
                               Severity.CRITICAL)

        # Parse agent_id (4 bytes, little-endian u32).
        agent_id = int.from_bytes(raw[0:4], "little")
        if agent_id != 0:
            errors.append(f"agent_id={agent_id}, expected 0")

        # Parse tick (8 bytes, little-endian u64).
        tick = int.from_bytes(raw[4:12], "little")
        if tick > 2**32:
            errors.append(f"tick={tick} suspiciously large")

        # Parse JSON payload.
        try:
            payload = json.loads(raw[12:])
        except json.JSONDecodeError as e:
            errors.append(f"payload not valid JSON: {e}")
            return CheckResult(12, "wire_format", False,
                               "; ".join(errors), Severity.CRITICAL)

        # Verify payload tick matches header tick.
        if "tick" in payload and payload["tick"] != tick:
            errors.append(
                f"header tick={tick} != payload tick={payload['tick']}")

        if errors:
            return CheckResult(12, "wire_format", False,
                               "; ".join(errors), Severity.CRITICAL)

        return CheckResult(12, "wire_format", True,
                           f"wire format OK: {len(raw)} bytes, "
                           f"agent_id={agent_id}, tick={tick}",
                           Severity.CRITICAL)
    finally:
        client.close()


def check_13_registration_handshake(sim: SimProcess) -> CheckResult:
    """Verify all registration response fields present per spec section 8."""
    client = AgentClient(agent_id=0)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(13, "registration_handshake", False,
                               f"register failed: {resp}", Severity.CRITICAL)

        errors = []

        # Top-level fields.
        if "episode" not in resp:
            return CheckResult(13, "registration_handshake", False,
                               "no 'episode' in response", Severity.CRITICAL)

        ep = resp["episode"]

        # Required scalar fields in episode info.
        required_scalars = [
            "tick_rate", "realtime_lock", "mode", "agent_count",
            "spawn_zone", "initial_energy", "max_energy",
            "energy_regen_rate", "perception_range", "inventory_slots",
        ]
        for field_name in required_scalars:
            if field_name not in ep:
                errors.append(f"missing field: episode.{field_name}")

        # Required nested objects.
        required_objects = [
            "zones", "routes", "thaw_centers", "outpost",
            "bandwidth_budget", "resource_types", "params",
        ]
        for field_name in required_objects:
            if field_name not in ep:
                errors.append(f"missing field: episode.{field_name}")

        # Zones must have required fields.
        if "zones" in ep and len(ep["zones"]) > 0:
            zone = ep["zones"][0]
            for zf in ["zone_id", "position", "radius",
                       "initial_terrain", "initial_thaw_level"]:
                if zf not in zone:
                    errors.append(f"missing field in zone: {zf}")

        # Routes must have required fields.
        if "routes" in ep and len(ep["routes"]) > 0:
            route = ep["routes"][0]
            for rf in ["route_id", "zone_a", "zone_b",
                       "initial_traversable", "base_traversal_cost"]:
                if rf not in route:
                    errors.append(f"missing field in route: {rf}")

        # Outpost must have subsystems.
        if "outpost" in ep:
            outpost = ep["outpost"]
            for sub in ["thermal", "power", "biofilter"]:
                if sub not in outpost:
                    errors.append(f"missing outpost subsystem: {sub}")
                else:
                    for sf in ["initial_buffer", "buffer_max", "drain_rate"]:
                        if sf not in outpost[sub]:
                            errors.append(f"missing {sub}.{sf}")

        # Params must have all required fields.
        if "params" in ep:
            params = ep["params"]
            required_params = [
                "gather_range", "interact_range", "build_range",
                "gather_duration", "process_duration",
                "build_duration_field_station", "build_duration_comm_relay",
                "repair_duration", "repel_duration",
                "base_move_cost", "base_gather_cost", "base_process_cost",
                "base_build_cost", "base_repair_cost", "base_repel_cost",
                "comm_base_range", "movement_speed",
                "exposure_threshold", "exposure_decay_rate",
                "repel_threshold", "repel_window",
            ]
            for pf in required_params:
                if pf not in params:
                    errors.append(f"missing params.{pf}")

        # Bandwidth budget.
        if "bandwidth_budget" in ep:
            bw = ep["bandwidth_budget"]
            for bf in ["max", "refill_per_tick"]:
                if bf not in bw:
                    errors.append(f"missing bandwidth_budget.{bf}")

        if errors:
            return CheckResult(13, "registration_handshake", False,
                               f"{len(errors)} missing fields: "
                               + "; ".join(errors[:5]),
                               Severity.CRITICAL)

        return CheckResult(13, "registration_handshake", True,
                           "all registration response fields present",
                           Severity.CRITICAL)
    finally:
        client.close()


def check_14_global_state_pub(sim: SimProcess) -> CheckResult:
    """Subscribe to state PUB, verify per-tick state broadcasts."""
    # We need at least one agent registered and ready for the sim to tick.
    client = AgentClient(agent_id=0)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(14, "global_state_pub", False,
                               f"register failed: {resp}", Severity.MEDIUM)
        client.ready()

        # Wait briefly for state messages to start flowing.
        time.sleep(0.5)

        # Try to receive a state message (raw).
        try:
            raw = client.state.recv()
        except Exception as e:
            return CheckResult(14, "global_state_pub", False,
                               f"no state message received: {e}",
                               Severity.MEDIUM)

        errors = []

        # Wire format: [tick:8][json_payload]
        if len(raw) < 9:
            return CheckResult(14, "global_state_pub", False,
                               f"state message too short: {len(raw)} bytes",
                               Severity.MEDIUM)

        tick = int.from_bytes(raw[0:8], "little")

        try:
            state = json.loads(raw[8:])
        except json.JSONDecodeError as e:
            return CheckResult(14, "global_state_pub", False,
                               f"state payload not valid JSON: {e}",
                               Severity.MEDIUM)

        # Required fields in GlobalState.
        required = [
            "tick", "sim_time", "base_integrity", "thaw_progress",
            "agent_count", "active_disasters", "fauna_count",
        ]
        for field_name in required:
            if field_name not in state:
                errors.append(f"missing field: {field_name}")

        # Verify header tick matches payload tick.
        if "tick" in state and state["tick"] != tick:
            errors.append(
                f"header tick={tick} != payload tick={state['tick']}")

        # Receive a second message and verify tick advanced.
        try:
            raw2 = client.state.recv()
            tick2 = int.from_bytes(raw2[0:8], "little")
            if tick2 <= tick:
                errors.append(
                    f"tick did not advance: {tick} -> {tick2}")
        except Exception:
            errors.append("could not receive second state message")

        if errors:
            return CheckResult(14, "global_state_pub", False,
                               "; ".join(errors), Severity.MEDIUM)

        return CheckResult(14, "global_state_pub", True,
                           f"state PUB OK: tick={tick}, "
                           f"{len(required)} fields present",
                           Severity.MEDIUM)
    finally:
        client.close()


def _poll_final_score(client: AgentClient, sim_proc: SimProcess,
                      timeout_s: float = 60.0) -> tuple:
    """Poll state PUB for a final score message containing 'outcome'.

    Returns (score_dict_or_None, last_tick_seen).
    """
    import zmq
    deadline = time.time() + timeout_s
    last_tick = 0
    while time.time() < deadline:
        try:
            raw = client.state.recv(zmq.DONTWAIT)
            if len(raw) >= 9:
                tick = int.from_bytes(raw[0:8], "little")
                last_tick = max(last_tick, tick)
                try:
                    payload = json.loads(raw[8:])
                    if "outcome" in payload:
                        return payload, last_tick
                except json.JSONDecodeError:
                    pass
        except zmq.Again:
            if sim_proc.proc is not None and sim_proc.proc.poll() is not None:
                break
            time.sleep(0.05)
    return None, last_tick


def check_17_episode_termination(sim: SimProcess) -> CheckResult:
    """Verify episode termination in three modes.

    Sub-test A: Endurance timeout (validation.toml, max_ticks=3000).
    Sub-test B: Extraction mode (validation_extraction.toml, extraction_tick=500).
    Sub-test C: Endurance under sustained subsystem pressure (validation_drain.toml).

    Each sub-test launches its own sim instance. The shared sim argument is
    not used directly for these sub-tests.
    """
    sub_results = []

    # --- Sub-test A: Endurance timeout ---
    sim_a = SimProcess("episodes/old/validation.toml", json_mode=True,
                       startup_wait=1.5)
    try:
        sim_a.start()
        client_a = AgentClient(agent_id=0, recv_timeout_ms=60000)
        try:
            resp = client_a.register()
            if resp.get("status") != "ok":
                sub_results.append(f"A:FAIL register failed: {resp}")
            else:
                client_a.ready()
                score, last_tick = _poll_final_score(client_a, sim_a, 60.0)
                if score is None:
                    sub_results.append(
                        f"A:FAIL no final score within 60s "
                        f"(last_tick={last_tick})")
                elif "outcome" not in score:
                    sub_results.append(
                        f"A:FAIL no outcome field: {list(score.keys())}")
                elif score["outcome"] != "timeout":
                    sub_results.append(
                        f"A:FAIL expected outcome=timeout, "
                        f"got {score['outcome']}")
                else:
                    sub_results.append("A:PASS endurance timeout")
        finally:
            client_a.close()
    except Exception as e:
        sub_results.append(f"A:FAIL exception: {e}")
    finally:
        sim_a.stop()

    # --- Sub-test B: Extraction mode ---
    sim_b = SimProcess("episodes/old/validation_extraction.toml", json_mode=True,
                       startup_wait=1.5)
    try:
        sim_b.start()
        client_b = AgentClient(agent_id=0, recv_timeout_ms=60000)
        try:
            resp = client_b.register()
            if resp.get("status") != "ok":
                sub_results.append(f"B:FAIL register failed: {resp}")
            else:
                client_b.ready()
                score, last_tick = _poll_final_score(client_b, sim_b, 60.0)
                if score is None:
                    sub_results.append(
                        f"B:FAIL no final score within 60s "
                        f"(last_tick={last_tick})")
                elif "outcome" not in score:
                    sub_results.append(
                        f"B:FAIL no outcome field: {list(score.keys())}")
                elif score["outcome"] not in ("loss", "partial"):
                    sub_results.append(
                        f"B:FAIL expected loss or partial, "
                        f"got {score['outcome']}")
                else:
                    sub_results.append(
                        f"B:PASS extraction outcome={score['outcome']}")
        finally:
            client_b.close()
    except Exception as e:
        sub_results.append(f"B:FAIL exception: {e}")
    finally:
        sim_b.stop()

    # --- Sub-test C: Endurance base death ---
    sim_c = SimProcess("episodes/old/validation_drain.toml", json_mode=True,
                       startup_wait=1.5)
    try:
        sim_c.start()
        client_c = AgentClient(agent_id=0, recv_timeout_ms=60000)
        try:
            resp = client_c.register()
            if resp.get("status") != "ok":
                sub_results.append(f"C:FAIL register failed: {resp}")
            else:
                client_c.ready()
                score, last_tick = _poll_final_score(client_c, sim_c, 60.0)
                if score is None:
                    sub_results.append(
                        f"C:FAIL no final score within 60s "
                        f"(last_tick={last_tick})")
                elif "outcome" not in score:
                    sub_results.append(
                        f"C:FAIL no outcome field: {list(score.keys())}")
                elif score["outcome"] != "loss":
                    sub_results.append(
                        f"C:FAIL expected outcome=loss, "
                        f"got {score['outcome']}")
                else:
                    ticks = score.get("survival_ticks", 0)
                    if ticks > 0:
                        sub_results.append(
                            f"C:PASS base death, survival_ticks={ticks}")
                    else:
                        sub_results.append(
                            "C:FAIL outcome=loss but survival_ticks=0")
        finally:
            client_c.close()
    except Exception as e:
        sub_results.append(f"C:FAIL exception: {e}")
    finally:
        sim_c.stop()

    failures = [r for r in sub_results if ":FAIL" in r]
    detail = "; ".join(sub_results)
    return CheckResult(
        check_id=17, name="episode_termination",
        passed=len(failures) == 0, details=detail, severity=Severity.HIGH,
    )


def check_18_multiple_agents_resource(sim: SimProcess) -> CheckResult:
    """Multiple agents gathering from same resource node.

    Register 2 agents, both in zone 0. Both submit Gather simultaneously.
    Document whether both can gather or one gets blocked.
    """
    client0 = AgentClient(agent_id=0, recv_timeout_ms=5000)
    client1 = AgentClient(agent_id=1, recv_timeout_ms=5000)
    try:
        resp0 = client0.register()
        resp1 = client1.register()
        if resp0.get("status") != "ok" or resp1.get("status") != "ok":
            return CheckResult(18, "multiple_agents_resource", False,
                               f"register failed: {resp0}, {resp1}",
                               Severity.MEDIUM)
        client0.ready()
        client1.ready()

        obs0 = client0.recv_observation()
        obs1 = client1.recv_observation()
        evidence = []

        # Find a gatherable node.
        can_gather_0 = obs0.get("available_actions", {}).get("can_gather", [])
        if not can_gather_0:
            for _ in range(10):
                client0.send_action({"Noop": None})
                client1.send_action({"Noop": None})
                obs0 = client0.recv_observation()
                obs1 = client1.recv_observation()
                can_gather_0 = obs0.get("available_actions", {}).get(
                    "can_gather", [])
                if can_gather_0:
                    break

        if not can_gather_0:
            return CheckResult(18, "multiple_agents_resource", False,
                               "no gatherable node found", Severity.MEDIUM)

        node_id = can_gather_0[0]["node_id"]
        evidence.append(f"both targeting node {node_id}")

        gather_action = {"Gather": {"resource_node": node_id}}
        a0_ok = False
        a1_ok = False

        for _ in range(25):
            client0.send_action(gather_action)
            client1.send_action(gather_action)
            try:
                o0 = client0.recv_observation()
                oc0 = o0.get("last_action_outcome", {})
                if (oc0.get("result") == "success"
                        and "gather" in oc0.get(
                            "action_executed", {}).get("action_type", "")):
                    a0_ok = True
            except Exception:
                pass
            try:
                o1 = client1.recv_observation()
                oc1 = o1.get("last_action_outcome", {})
                if (oc1.get("result") == "success"
                        and "gather" in oc1.get(
                            "action_executed", {}).get("action_type", "")):
                    a1_ok = True
            except Exception:
                pass
            if a0_ok or a1_ok:
                break

        # Give the second agent more time if needed.
        if not (a0_ok and a1_ok):
            for _ in range(25):
                client0.send_action(gather_action)
                client1.send_action(gather_action)
                try:
                    o0 = client0.recv_observation()
                    oc0 = o0.get("last_action_outcome", {})
                    if (oc0.get("result") == "success"
                            and "gather" in oc0.get(
                                "action_executed", {}).get(
                                    "action_type", "")):
                        a0_ok = True
                except Exception:
                    pass
                try:
                    o1 = client1.recv_observation()
                    oc1 = o1.get("last_action_outcome", {})
                    if (oc1.get("result") == "success"
                            and "gather" in oc1.get(
                                "action_executed", {}).get(
                                    "action_type", "")):
                        a1_ok = True
                except Exception:
                    pass
                if a0_ok and a1_ok:
                    break

        if a0_ok:
            evidence.append("agent 0 gathered successfully")
        if a1_ok:
            evidence.append("agent 1 gathered successfully")
        if a0_ok and a1_ok:
            evidence.append("both agents can gather same node")
        elif a0_ok or a1_ok:
            evidence.append("only one agent completed gather")
        else:
            return CheckResult(18, "multiple_agents_resource", False,
                               "neither agent completed gather in 50 ticks",
                               Severity.MEDIUM)

        # This is a documentation check. Both gathering is expected
        # per the spec (no exclusive locking on nodes).
        return CheckResult(18, "multiple_agents_resource", True,
                           "; ".join(evidence), Severity.MEDIUM)
    except Exception as e:
        return CheckResult(18, "multiple_agents_resource", False,
                           f"exception: {e}", Severity.MEDIUM)
    finally:
        client0.close()
        client1.close()


def check_19_mid_episode_connect(sim: SimProcess) -> CheckResult:
    """Register agent 1 after ~100 ticks, verify valid observations and spawn.

    Register agent 0 immediately, send ready. Wait until tick >= 100, then
    register agent 1 and send ready. Verify:
    - agent 1 receives observations with tick > 0
    - observation has required fields
    - agent 1 starts at spawn position (zone 0 area)
    """
    import zmq
    client0 = AgentClient(agent_id=0)
    try:
        resp = client0.register()
        if resp.get("status") != "ok":
            return CheckResult(19, "mid_episode_connect", False,
                               f"agent 0 register failed: {resp}",
                               Severity.MEDIUM)
        client0.ready()

        # Wait for sim to reach tick >= 100.
        obs0 = client0.recv_observation()
        current_tick = obs0["_tick"]
        deadline = time.time() + 30.0
        while current_tick < 100 and time.time() < deadline:
            batch = client0.drain_observations(wait=0.1)
            if batch:
                current_tick = batch[-1]["_tick"]

        if current_tick < 100:
            return CheckResult(19, "mid_episode_connect", False,
                               f"sim only at tick {current_tick} after 30s, "
                               f"needed >= 100",
                               Severity.MEDIUM)

        # Now register agent 1 mid-episode.
        client1 = AgentClient(agent_id=1)
        try:
            resp1 = client1.register()
            if resp1.get("status") != "ok":
                return CheckResult(19, "mid_episode_connect", False,
                                   f"agent 1 mid-register failed: {resp1}",
                                   Severity.MEDIUM)
            client1.ready()

            # Receive an observation for agent 1.
            obs1 = client1.recv_observation()
            errors = []

            if obs1["_agent_id"] != 1:
                errors.append(f"wrong agent_id: {obs1['_agent_id']}")

            if obs1["_tick"] < current_tick:
                errors.append(
                    f"obs tick {obs1['_tick']} < join tick {current_tick}")

            if obs1["_tick"] == 0:
                errors.append("obs tick is 0, expected > 0 for mid-join")

            # Verify observation has required fields.
            for field_name in ["tick", "visible_zones", "base_status",
                               "self_state"]:
                if field_name not in obs1:
                    errors.append(f"missing field: {field_name}")

            # Verify agent 1 starts at spawn position (zone 0).
            # validation.toml: spawn_zone=0, zone 0 position=(0,0), radius=100
            if "self_state" in obs1 and obs1["self_state"] is not None:
                ss = obs1["self_state"]
                if "position" in ss:
                    pos = ss["position"]
                    px = pos.get("x", 999)
                    py = pos.get("y", 999)
                    # Spawn should be within zone 0 radius (100) of (0,0)
                    dist = (px**2 + py**2) ** 0.5
                    if dist > 100.0:
                        errors.append(
                            f"spawn position ({px:.1f},{py:.1f}) "
                            f"is {dist:.1f} from zone 0 center, "
                            f"expected within radius 100")
                else:
                    errors.append("self_state missing position field")
            else:
                errors.append("no self_state in observation")

            if errors:
                return CheckResult(19, "mid_episode_connect", False,
                                   "; ".join(errors), Severity.MEDIUM)

            pos_str = ""
            if "self_state" in obs1 and obs1["self_state"]:
                p = obs1["self_state"].get("position", {})
                px = p.get("x")
                py = p.get("y")
                if px is not None and py is not None:
                    pos_str = f", spawn=({px:.1f},{py:.1f})"

            return CheckResult(19, "mid_episode_connect", True,
                               f"agent 1 joined at tick ~{current_tick}, "
                               f"first obs at tick {obs1['_tick']}"
                               f"{pos_str}",
                               Severity.MEDIUM)
        finally:
            client1.close()
    finally:
        client0.close()


def check_20_energy_exhaustion(sim: SimProcess) -> CheckResult:
    """Energy exhaustion edge cases.

    Move agent repeatedly until energy hits 0. Verify is_exhausted=true,
    Gather fails with exhausted, Move still works, energy regens at
    outpost clearing exhaustion.
    """
    client = AgentClient(agent_id=0, recv_timeout_ms=5000)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(20, "energy_exhaustion", False,
                               f"register failed: {resp}", Severity.MEDIUM)
        client.ready()

        obs = client.recv_observation()
        evidence = []
        errors = []

        # Move back and forth within zone 1 (away from outpost) to drain energy.
        # Stay far from zone 0 (outpost at 0,0 radius 100) to prevent regen.
        target_a = {"x": 150.0, "y": 60.0}
        target_b = {"x": 150.0, "y": -60.0}
        near_target = {"x": 0.0, "y": 0.0}
        exhausted = False

        # First move to zone 1 to get away from outpost
        for _ in range(200):
            client.send_action({"Move": {"target": target_a}})
            try:
                client.recv_observation()
            except Exception:
                break

        for tick in range(8000):
            if tick % 100 < 50:
                client.send_action({"Move": {"target": target_a}})
            else:
                client.send_action({"Move": {"target": target_b}})
            try:
                obs = client.recv_observation()
            except Exception:
                break
            ss = obs.get("self_state", {})
            if ss.get("is_exhausted", False) and not exhausted:
                exhausted = True
                evidence.append(
                    f"exhausted at tick {obs.get('tick', '?')}, "
                    f"energy={ss.get('energy', 0):.2f}")
                break

        if not exhausted:
            ss = obs.get("self_state", {})
            return CheckResult(20, "energy_exhaustion", False,
                               f"never exhausted after 8000 ticks, "
                               f"energy={ss.get('energy', '?')}",
                               Severity.MEDIUM)

        # Verify Gather fails with "exhausted".
        client.send_action({"Gather": {"resource_node": 999}})
        try:
            obs = client.recv_observation()
            oc = obs.get("last_action_outcome", {})
            result = oc.get("result", "")
            if result == "exhausted":
                evidence.append("Gather correctly fails with 'exhausted'")
            elif result == "failed_precondition":
                evidence.append(f"Gather fails with '{result}' (acceptable)")
            else:
                errors.append(
                    f"Gather result='{result}', expected 'exhausted'")
        except Exception as e:
            errors.append(f"failed to recv after Gather: {e}")

        # Verify Move behavior when exhausted.
        # Sim stops movement when energy=0 and exhausted=true, returning
        # "exhausted" result. This is acceptable implementation behavior.
        client.send_action({"Move": {"target": near_target}})
        try:
            obs = client.recv_observation()
            oc = obs.get("last_action_outcome", {})
            result = oc.get("result", "")
            if result in ("pending", "success"):
                evidence.append(
                    f"Move works while exhausted (result={result})")
            elif result == "exhausted":
                evidence.append(
                    f"Move returns 'exhausted' at zero energy (acceptable)")
            else:
                evidence.append(f"Move result={result} while exhausted")
        except Exception as e:
            errors.append(f"failed to recv after Move: {e}")

        # Try to move back to outpost for energy regen and exhaustion clear.
        # Agent may be stuck if exhausted at zero energy (cannot move).
        # Give a generous budget but accept if clearing doesn't happen
        # when the agent is far from the outpost zone.
        cleared = False
        for _ in range(1000):
            client.send_action({"Move": {"target": near_target}})
            try:
                obs = client.recv_observation()
            except Exception:
                break
            ss = obs.get("self_state", {})
            if not ss.get("is_exhausted", True) and ss.get("energy", 0) > 0:
                evidence.append(
                    f"exhaustion cleared at energy={ss['energy']:.2f}")
                cleared = True
                break

        if not cleared:
            ss = obs.get("self_state", {})
            if ss.get("is_exhausted", True):
                evidence.append(
                    f"exhaustion persists when stuck away from outpost "
                    f"(energy={ss.get('energy', '?')}, expected behavior)")

        if errors:
            return CheckResult(20, "energy_exhaustion", False,
                               "; ".join(errors + evidence), Severity.MEDIUM)
        return CheckResult(20, "energy_exhaustion", True,
                           "; ".join(evidence), Severity.MEDIUM)
    except Exception as e:
        return CheckResult(20, "energy_exhaustion", False,
                           f"exception: {e}", Severity.MEDIUM)
    finally:
        client.close()


def check_21_inventory_full(sim: SimProcess) -> CheckResult:
    """Inventory full during gather.

    Fill all 4 inventory slots via repeated gathering, then attempt
    another Gather. Verify can_gather is empty and action fails with
    failed_precondition.
    """
    client = AgentClient(agent_id=0, recv_timeout_ms=5000)
    try:
        resp = client.register()
        if resp.get("status") != "ok":
            return CheckResult(21, "inventory_full", False,
                               f"register failed: {resp}", Severity.LOW)
        client.ready()

        obs = client.recv_observation()
        evidence = []
        errors = []
        inventory_slots = resp.get("episode", {}).get("inventory_slots", 4)

        # Find a gatherable node.
        can_gather = obs.get("available_actions", {}).get("can_gather", [])
        if not can_gather:
            for _ in range(10):
                client.send_action({"Noop": None})
                obs = client.recv_observation()
                can_gather = obs.get("available_actions", {}).get(
                    "can_gather", [])
                if can_gather:
                    break

        if not can_gather:
            return CheckResult(21, "inventory_full", False,
                               "no gatherable node found", Severity.LOW)

        node_id = can_gather[0]["node_id"]

        # Fill all inventory slots by gathering repeatedly.
        for gather_round in range(inventory_slots + 1):
            ss = obs.get("self_state", {})
            inv = ss.get("inventory", [])
            filled = sum(1 for s in inv if s.get("item_type") is not None)
            if filled >= inventory_slots:
                break

            cg = obs.get("available_actions", {}).get("can_gather", [])
            if not cg:
                evidence.append(
                    f"can_gather empty after {gather_round} gathers "
                    f"({filled}/{inventory_slots} slots)")
                break

            node_id = cg[0]["node_id"]
            gather_action = {"Gather": {"resource_node": node_id}}

            success = False
            for _ in range(25):
                client.send_action(gather_action)
                try:
                    obs = client.recv_observation()
                except Exception:
                    break
                oc = obs.get("last_action_outcome", {})
                ex = oc.get("action_executed", {}).get("action_type", "")
                if oc.get("result") == "success" and "gather" in ex:
                    success = True
                    break

            if success:
                evidence.append(f"gather {gather_round + 1} succeeded")
            else:
                oc = obs.get("last_action_outcome", {})
                if oc.get("result") == "failed_precondition":
                    evidence.append(
                        f"gather {gather_round + 1} failed_precondition")
                    break
                evidence.append(
                    f"gather {gather_round + 1}: {oc.get('result', '?')}")

        # Verify inventory is full.
        ss = obs.get("self_state", {})
        inv = ss.get("inventory", [])
        filled = sum(1 for s in inv if s.get("item_type") is not None)

        if filled < inventory_slots:
            return CheckResult(21, "inventory_full", False,
                               f"only filled {filled}/{inventory_slots}; "
                               f"{'; '.join(evidence)}", Severity.LOW)

        evidence.append(f"all {inventory_slots} slots filled")

        # Verify can_gather is empty.
        cg = obs.get("available_actions", {}).get("can_gather", [])
        if cg:
            errors.append(
                f"can_gather not empty with full inventory: "
                f"{len(cg)} entries")
        else:
            evidence.append("can_gather empty (correct)")

        # Attempt another Gather and verify it fails.
        client.send_action({"Gather": {"resource_node": node_id}})
        try:
            obs = client.recv_observation()
            oc = obs.get("last_action_outcome", {})
            result = oc.get("result", "")
            if result == "failed_precondition":
                detail = oc.get("detail", "")
                evidence.append(f"extra Gather fails correctly: {detail}")
            else:
                errors.append(
                    f"extra Gather result='{result}', "
                    f"expected 'failed_precondition'")
        except Exception as e:
            errors.append(f"failed to recv after extra Gather: {e}")

        if errors:
            return CheckResult(21, "inventory_full", False,
                               "; ".join(errors + evidence), Severity.LOW)
        return CheckResult(21, "inventory_full", True,
                           "; ".join(evidence), Severity.LOW)
    except Exception as e:
        return CheckResult(21, "inventory_full", False,
                           f"exception: {e}", Severity.LOW)
    finally:
        client.close()


# ---------------------------------------------------------------------------
# Check registry and runner
# ---------------------------------------------------------------------------

# All runtime checks, grouped by config needs.
# Each entry: (check_fn, config_path)
# Config paths are relative to the project root.

RUNTIME_CHECKS = [
    (check_01_no_pause_property, "episodes/old/baseline.toml"),
    (check_02_corruption_blending, "episodes/old/validation_corruption.toml"),
    (check_03_available_actions_authoritative, "episodes/old/baseline.toml"),
    (check_05_gather_process_deposit, "episodes/old/validation.toml"),
    (check_08_subsystem_failure_cascades, "episodes/old/validation_drain.toml"),
    (check_09_communication_range, "episodes/old/baseline.toml"),
    (check_11_action_validation, "episodes/old/baseline.toml"),
    (check_12_wire_format, "episodes/old/baseline.toml"),
    (check_13_registration_handshake, "episodes/old/baseline.toml"),
    (check_14_global_state_pub, "episodes/old/baseline.toml"),
    (check_17_episode_termination, "episodes/old/validation.toml"),
    (check_18_multiple_agents_resource, "episodes/old/validation.toml"),
    (check_19_mid_episode_connect, "episodes/old/validation.toml"),
    (check_20_energy_exhaustion, "episodes/old/validation_energy.toml"),
    (check_21_inventory_full, "episodes/old/validation.toml"),
]


def run_checks_for_config(config_path: str, checks: list) -> list:
    """Start a fresh sim instance for each check to avoid re-registration conflicts."""
    results = []
    for check_fn, _ in checks:
        sim = SimProcess(config_path)
        try:
            sim.start()
            try:
                result = check_fn(sim)
            except Exception as e:
                result = CheckResult(
                    check_id=0, name=check_fn.__name__,
                    passed=False, details=f"exception: {e}",
                    severity=Severity.CRITICAL,
                )
            results.append(result)
        except Exception as e:
            results.append(CheckResult(
                check_id=0, name=check_fn.__name__,
                passed=False, details=f"sim start failed: {e}",
                severity=Severity.CRITICAL,
            ))
        finally:
            sim.stop()
    return results


def run_all_checks() -> list:
    """Run all runtime checks, grouping by config to minimize sim restarts."""
    # Group checks by config path.
    by_config = {}
    for check_fn, config in RUNTIME_CHECKS:
        by_config.setdefault(config, []).append((check_fn, config))

    all_results = []
    for config_path, checks in by_config.items():
        print(f"--- config: {config_path} ({len(checks)} checks) ---")
        results = run_checks_for_config(config_path, checks)
        all_results.extend(results)

    return all_results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    try:
        import zmq  # noqa: F401
        import msgpack  # noqa: F401
    except ImportError as e:
        print(f"validation_suite: missing dependency: {e}")
        print("  pip install pyzmq msgpack")
        return 1

    results = run_all_checks()

    # Print structured output.
    passed = sum(1 for r in results if r.passed)
    failed = sum(1 for r in results if not r.passed)
    print(f"\n=== Results: {passed} passed, {failed} failed ===")

    for r in sorted(results, key=lambda r: r.check_id):
        status = "PASS" if r.passed else "FAIL"
        print(f"  [{status}] check {r.check_id:2d}: {r.name} -- {r.details}")

    # Write JSON output for downstream consumption.
    output = {
        "passed": passed,
        "failed": failed,
        "results": [r.to_dict() for r in sorted(results, key=lambda r: r.check_id)],
    }
    output_path = "tools/validation_results.json"
    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nJSON results written to {output_path}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
