#!/usr/bin/env python3
"""End-to-end protocol and rules checks for Thaw, run against a live sim.

Each check starts its own sim, registers every agent its config declares,
drives the episode over ZMQ and returns a CheckResult with evidence. Most
checks run the sim with --manual-step and advance it one request at a time,
so an action always lands on the tick after it is sent and the results do
not depend on machine speed. The checks that are about wall-clock behavior
(the sim does not wait for agents, the start barrier) run it with
--realtime.

What this covers that the Rust tests, the smoke test and the witness do not:
the registration response and GlobalState field sets as a client decodes
them, the outcomes a client sees for malformed and unmet actions, the start
barrier and handshake refusals, the state PUB layout, the three terminal
outcomes as published, and inventory, exhaustion and multi-agent gathering
seen through observations.

Usage:
  python tools/validation_suite.py                    # all checks
  python tools/validation_suite.py --only 5,21        # some checks
  python tools/validation_suite.py --json-out out.json

The sim binary is THAW_SIM_BINARY, else target/debug/thaw-sim, else
target/release/thaw-sim, else `cargo run`.

Requires: pyzmq
"""

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from enum import Enum
from typing import Optional


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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

def sim_command() -> list:
    """The command that starts the sim, before its arguments."""
    binary = os.environ.get("THAW_SIM_BINARY")
    if binary:
        return [binary]
    for profile in ("debug", "release"):
        path = os.path.join(REPO_ROOT, "target", profile, "thaw-sim")
        if os.path.exists(path):
            return [path]
    return ["cargo", "run", "--quiet", "--bin", "thaw-sim", "--"]


class SimProcess:
    """Starts and stops a thaw sim subprocess with a given config.

    The sim binds every socket on a loopback port the OS assigns and
    announces the endpoints in an --endpoints-file, so suites can run side
    by side."""

    def __init__(self, config_path: str, manual_step: bool = True,
                 realtime: bool = False, startup_wait: float = 60.0):
        self.config_path = config_path
        self.manual_step = manual_step
        self.realtime = realtime
        self.startup_wait = startup_wait
        self.proc: Optional[subprocess.Popen] = None
        self.endpoints: Optional[dict] = None

    def start(self):
        """Start the sim and wait until it has announced its endpoints."""
        scratch = tempfile.mkdtemp(prefix="thaw_validation_")
        endpoints_file = os.path.join(scratch, "endpoints.json")
        args = sim_command() + ["--config", self.config_path, "--json-mode",
                                "--endpoints-file", endpoints_file]
        if self.manual_step:
            args.append("--manual-step")
        if self.realtime:
            args.append("--realtime")
        self.proc = subprocess.Popen(
            args, cwd=REPO_ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        try:
            deadline = time.monotonic() + self.startup_wait
            while not os.path.exists(endpoints_file):
                if self.proc.poll() is not None:
                    stderr = self.proc.stderr.read().decode(errors="replace")
                    raise RuntimeError(f"sim exited immediately: {stderr[:500]}")
                if time.monotonic() > deadline:
                    raise RuntimeError(
                        f"sim did not bind its sockets within {self.startup_wait}s")
                time.sleep(0.01)
            with open(endpoints_file) as f:
                self.endpoints = json.load(f)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)

    def stop(self):
        """Stop the sim with SIGTERM, falling back to SIGKILL."""
        if self.proc is None:
            return
        if self.proc.poll() is None:
            self.proc.send_signal(signal.SIGTERM)
            try:
                self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        self.proc = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
        return False


# ---------------------------------------------------------------------------
# Team -- the ZMQ client for every agent of one sim
# ---------------------------------------------------------------------------

class Team:
    """Registers and drives every agent of one sim over a shared set of sockets.

    The sim starts ticking only once every agent the config declares is
    ready, so a check registers them all even when it acts for one.
    Observations are read for the agents in `watch` (all when None)."""

    def __init__(self, sim: SimProcess, recv_timeout_ms: int = 10000,
                 watch: Optional[set] = None):
        import zmq
        self.zmq = zmq
        ep = sim.endpoints
        self.recv_timeout_ms = recv_timeout_ms
        self.watch = watch
        self.ctx = zmq.Context()

        self.ctrl = self.ctx.socket(zmq.REQ)
        self.ctrl.connect(ep["ctrl"])
        self.ctrl.setsockopt(zmq.RCVTIMEO, recv_timeout_ms)
        self.ctrl.setsockopt(zmq.SNDTIMEO, recv_timeout_ms)
        self.ctrl.setsockopt(zmq.LINGER, 0)

        self.act = self.ctx.socket(zmq.PUSH)
        self.act.connect(ep["act"])
        self.act.setsockopt(zmq.LINGER, 0)

        self.state = self.ctx.socket(zmq.SUB)
        self.state.setsockopt(zmq.RCVHWM, 0)
        self.state.connect(ep["state"])
        self.state.setsockopt(zmq.SUBSCRIBE, b"")
        self.state.setsockopt(zmq.RCVTIMEO, recv_timeout_ms)

        self.obs_endpoint = ep["obs"]
        self.subs = {}
        self.actions_sent = 0
        self.episode: Optional[dict] = None
        self.latest = {}

    # -- control socket --

    def request(self, msg: dict) -> dict:
        self.ctrl.send(json.dumps(msg).encode())
        return json.loads(self.ctrl.recv())

    def register(self, agent_id: int) -> dict:
        """Register one agent. Subscribes to its observations first when it
        is watched, so no observation is missed."""
        if (self.watch is None or agent_id in self.watch) \
                and agent_id not in self.subs:
            sock = self.ctx.socket(self.zmq.SUB)
            sock.setsockopt(self.zmq.RCVHWM, 0)
            sock.connect(self.obs_endpoint)
            sock.setsockopt(self.zmq.SUBSCRIBE, agent_id.to_bytes(4, "little"))
            sock.setsockopt(self.zmq.RCVTIMEO, self.recv_timeout_ms)
            self.subs[agent_id] = sock
        resp = self.request({"type": "register", "agent_id": agent_id})
        if resp.get("status") == "ok" and self.episode is None:
            self.episode = resp.get("episode")
        return resp

    def ready(self, agent_id: int) -> dict:
        return self.request({"type": "ready", "agent_id": agent_id})

    @property
    def agent_count(self) -> int:
        return self.episode["agent_count"]

    def register_all(self, ready: bool = True) -> dict:
        """Register every agent the config declares, then ready them.

        Returns agent 0's registration response."""
        first = self.register(0)
        if first.get("status") != "ok":
            raise RuntimeError(f"register 0 failed: {first}")
        for aid in range(1, self.agent_count):
            resp = self.register(aid)
            if resp.get("status") != "ok":
                raise RuntimeError(f"register {aid} failed: {resp}")
        # Let the SUB connections finish before the first tick is published.
        time.sleep(0.2)
        if ready:
            for aid in range(self.agent_count):
                resp = self.ready(aid)
                if resp.get("status") != "ok":
                    raise RuntimeError(f"ready {aid} failed: {resp}")
        return first

    # -- actions and ticks --

    def send(self, agent_id: int, action):
        """Send an action for one agent."""
        self.send_raw(agent_id, json.dumps(action).encode())

    def send_raw(self, agent_id: int, payload: bytes):
        """Send an arbitrary action payload for one agent."""
        self.act.send(agent_id.to_bytes(4, "little") + payload)
        self.actions_sent += 1

    def recv_raw(self, agent_id: int) -> bytes:
        return self.subs[agent_id].recv()

    def recv(self, agent_id: int) -> dict:
        """Receive one observation, with its header fields as _agent_id, _tick."""
        return decode_observation(self.recv_raw(agent_id))

    def advance(self, count: int) -> dict:
        """Ask a manual-step sim for `count` ticks. The sim reads every action
        sent so far before the first of them."""
        resp = self.request({"type": "advance_ticks", "count": count,
                             "actions_sent": self.actions_sent})
        if resp.get("status") != "ok":
            raise RuntimeError(f"advance_ticks refused: {resp}")
        return resp

    def step(self, n: int = 1) -> dict:
        """Advance n ticks and return {agent_id: [observation per tick]} for
        the watched agents."""
        out = {aid: [] for aid in self.subs}
        left = n
        while left > 0:
            chunk = min(left, 200)
            self.advance(chunk)
            for aid in self.subs:
                for _ in range(chunk):
                    out[aid].append(self.recv(aid))
            left -= chunk
        for aid, obs in out.items():
            if obs:
                self.latest[aid] = obs[-1]
        return out

    def act_and_step(self, agent_id: int, action, n: int = 1) -> list:
        """Send one action, advance n ticks and return the agent's observations."""
        self.send(agent_id, action)
        return self.step(n)[agent_id]

    def close(self):
        socks = [self.ctrl, self.act, self.state] + list(self.subs.values())
        for sock in socks:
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


def decode_observation(raw: bytes) -> dict:
    """Parse the [agent_id:4][tick:8][json] observation frame."""
    payload = json.loads(raw[12:])
    payload["_agent_id"] = int.from_bytes(raw[0:4], "little")
    payload["_tick"] = int.from_bytes(raw[4:12], "little")
    return payload


def outcome_of(obs: dict) -> dict:
    return obs.get("last_action_outcome") or {}


def submitted_type(obs: dict) -> str:
    return outcome_of(obs).get("action_submitted", {}).get("action_type", "")


def executed_type(obs: dict) -> str:
    return outcome_of(obs).get("action_executed", {}).get("action_type", "")


def first_success(obs_list: list, action_type: str) -> Optional[dict]:
    """First observation whose outcome is a success of action_type."""
    for obs in obs_list:
        if executed_type(obs) == action_type \
                and outcome_of(obs).get("result") == "success":
            return obs
    return None


def run_until_success(team: Team, agent_id: int, action, action_type: str,
                      max_ticks: int) -> tuple:
    """Send an action once, then advance a tick at a time until it succeeds.

    Returns (observation of the success or None, last observation)."""
    obs_list = team.act_and_step(agent_id, action)
    last = obs_list[-1]
    for _ in range(max_ticks):
        hit = first_success([last], action_type)
        if hit is not None:
            return hit, last
        if outcome_of(last).get("result") not in ("started", "pending",
                                                  "success"):
            return None, last
        last = team.step(1)[agent_id][-1]
    return None, last


def filled_slots(obs: dict) -> int:
    inventory = (obs.get("self_state") or {}).get("inventory", [])
    return sum(1 for s in inventory if s.get("item_type") is not None)


def with_team(sim: SimProcess, check, **team_args) -> CheckResult:
    """Run check(team) with every agent registered and ready."""
    with Team(sim, **team_args) as team:
        team.register_all()
        return check(team)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_01_no_pause_property(sim: SimProcess) -> CheckResult:
    """The sim keeps ticking while agents send nothing.

    Runs with --realtime at 60 Hz: in 2 s of silence from every agent the
    sim should advance about 120 ticks. Require at least 60."""
    with Team(sim, watch={0}) as team:
        team.register_all()
        tick1 = team.recv(0)["_tick"]
        time.sleep(2.0)
        tick2 = tick1
        while True:
            try:
                tick2 = decode_observation(
                    team.subs[0].recv(team.zmq.DONTWAIT))["_tick"]
            except team.zmq.Again:
                break
        delta = tick2 - tick1
        if delta >= 60:
            return CheckResult(1, "no_pause_property", True,
                               f"sim advanced {delta} ticks in ~2s with no "
                               f"actions", Severity.CRITICAL)
        return CheckResult(1, "no_pause_property", False,
                           f"sim advanced only {delta} ticks in 2s; expected "
                           f">=60 (does it wait for agents?)",
                           Severity.CRITICAL)


def check_02_corruption_blending(sim: SimProcess) -> CheckResult:
    """An agent parked in a high-biosphere zone moves from clean to blending.

    validation_corruption.toml spawns the agents in zone 1 (thaw 1.0)."""
    def check(team: Team) -> CheckResult:
        saw_clean = False
        saw_blending = False
        max_ticks = 3000
        tick = 0
        while tick < max_ticks and not saw_blending:
            for obs in team.step(20)[0]:
                phase = (obs.get("self_state") or {}).get(
                    "corruption_phase", "clean")
                if phase == "clean":
                    saw_clean = True
                elif phase == "blending":
                    saw_blending = True
                    tick = obs["tick"]
                    break
            else:
                tick += 20
        if not saw_clean:
            return CheckResult(2, "corruption_blending", False,
                               "never observed clean phase", Severity.HIGH)
        if not saw_blending:
            return CheckResult(2, "corruption_blending", False,
                               f"corruption never reached blending within "
                               f"{max_ticks} ticks", Severity.HIGH)
        return CheckResult(2, "corruption_blending", True,
                           f"clean->blending transition at tick {tick}",
                           Severity.HIGH)
    return with_team(sim, check, watch={0})


def check_03_available_actions_authoritative(sim: SimProcess) -> CheckResult:
    """Actions that available_actions does not offer fail their precondition.

    Baseline config: agents spawn in zone 0 (thaw 0.0), resources need thaw
    >= 0.2 and there are no leviathans, so at the start nothing is gatherable
    and nothing is repellable."""
    def check(team: Team) -> CheckResult:
        errors = []
        aa = team.step(1)[0][-1].get("available_actions", {})
        if not aa.get("can_move", False):
            errors.append("can_move is false at start")
        if aa.get("can_gather"):
            errors.append(f"can_gather has {len(aa['can_gather'])} entries; "
                          f"expected 0 at thaw 0.0")
        if aa.get("can_repel"):
            errors.append(f"can_repel is set with no leviathans: "
                          f"{aa['can_repel']}")
        probes = [
            ({"Gather": {"resource_node": 99999}}, "gather"),
            ({"Repel": {"zone": 0}}, "repel"),
            ({"Deposit": {"target": 0, "slot": 0}}, "deposit"),
            ({"Process": {"input_slot": 0, "station": 0}}, "process"),
        ]
        for action, kind in probes:
            obs = team.act_and_step(0, action)[-1]
            result = outcome_of(obs).get("result")
            if submitted_type(obs) != kind:
                errors.append(f"{kind}: outcome is for "
                              f"'{submitted_type(obs)}'")
            elif result != "failed_precondition":
                errors.append(f"{kind}: result '{result}', expected "
                              f"'failed_precondition'")
        if errors:
            return CheckResult(3, "available_actions_authoritative", False,
                               "; ".join(errors), Severity.HIGH)
        return CheckResult(3, "available_actions_authoritative", True,
                           "gather, repel, deposit and process not offered "
                           "and each failed its precondition", Severity.HIGH)
    return with_team(sim, check, watch={0})


def check_05_gather_process_deposit(sim: SimProcess) -> CheckResult:
    """Gather, process at the outpost and deposit, checking the yield."""
    def check(team: Team) -> CheckResult:
        evidence = []
        obs = team.step(1)[0][-1]
        can_gather = obs.get("available_actions", {}).get("can_gather", [])
        if not can_gather:
            return CheckResult(5, "gather_process_deposit", False,
                               "no gatherable resources in can_gather",
                               Severity.HIGH)
        node_id = can_gather[0]["node_id"]
        evidence.append(f"gather node {node_id} "
                        f"({can_gather[0]['resource_type']})")

        hit, last = run_until_success(
            team, 0, {"Gather": {"resource_node": node_id}}, "gather", 200)
        if hit is None:
            return CheckResult(5, "gather_process_deposit", False,
                               f"gather did not succeed: "
                               f"{outcome_of(last)}", Severity.HIGH)
        raw_slot = next((s for s in hit["self_state"]["inventory"]
                         if s.get("item_type") and s.get("quantity", 0) > 0),
                        None)
        if raw_slot is None:
            return CheckResult(5, "gather_process_deposit", False,
                               "gather succeeded but inventory empty",
                               Severity.HIGH)
        raw_type = raw_slot["item_type"]
        raw_qty = raw_slot["quantity"]
        raw_quality = raw_slot["quality"]
        evidence.append(f"got {raw_qty} {raw_type} q={raw_quality:.2f}")

        hit, last = run_until_success(
            team, 0, {"Process": {"input_slot": raw_slot["slot_index"],
                                  "station": 0}}, "process", 400)
        if hit is None:
            return CheckResult(5, "gather_process_deposit", False,
                               f"process did not succeed: "
                               f"{outcome_of(last)}", Severity.HIGH)
        processed = next((s for s in hit["self_state"]["inventory"]
                          if s.get("item_type") in
                          ("HeatCell", "FuelRod", "FilterCompound")), None)
        if processed is None:
            return CheckResult(5, "gather_process_deposit", False,
                               "process succeeded but no processed good",
                               Severity.HIGH)
        proc_type = processed["item_type"]
        proc_qty = processed["quantity"]
        evidence.append(f"processed -> {proc_qty} {proc_type}")

        errors = []
        yield_map = {"CryoCrystal": 0.6, "GeothermalOre": 0.8,
                     "XenofloraSample": 0.7}
        type_map = {"CryoCrystal": "FuelRod", "GeothermalOre": "HeatCell",
                    "XenofloraSample": "FilterCompound"}
        if raw_type in yield_map:
            expected = max(1, round(raw_qty * raw_quality * yield_map[raw_type]))
            if proc_type != type_map[raw_type]:
                errors.append(f"expected {type_map[raw_type]}, got {proc_type}")
            if proc_qty != expected:
                errors.append(f"yield {proc_qty} != expected {expected}")

        subsys = {"HeatCell": "thermal", "FuelRod": "power",
                  "FilterCompound": "biofilter"}[proc_type]
        before = hit["base_status"][subsys]["buffer"]
        dep = team.act_and_step(0, {"Deposit": {
            "target": 0, "slot": processed["slot_index"]}})[-1]
        if outcome_of(dep).get("result") != "success":
            return CheckResult(5, "gather_process_deposit", False,
                               f"deposit failed: {outcome_of(dep)}",
                               Severity.HIGH)
        after = dep["base_status"][subsys]["buffer"]
        if after > before:
            evidence.append(f"{subsys} buffer {before:.1f}->{after:.1f}")
        else:
            errors.append(f"{subsys} buffer did not rise "
                          f"({before:.1f}->{after:.1f})")
        if errors:
            return CheckResult(5, "gather_process_deposit", False,
                               "; ".join(errors + evidence), Severity.HIGH)
        return CheckResult(5, "gather_process_deposit", True,
                           "; ".join(evidence), Severity.HIGH)
    return with_team(sim, check, watch={0})


def check_08_subsystem_failure_cascades(sim: SimProcess) -> CheckResult:
    """With nobody hauling, a subsystem goes offline and then the base decays.

    validation_drain.toml drains the buffers; with idle agents at least one
    subsystem fails, integrity starts falling only after a failure, and when
    the biofilter is among the failures contamination rises after it."""
    def check(team: Team) -> CheckResult:
        offline_at = {}
        integrity_fell_at = None
        contamination_rose_at = None
        initial = None
        max_ticks = team.episode["max_ticks"]
        tick = 0
        while tick < max_ticks and integrity_fell_at is None:
            for obs in team.step(50)[0]:
                bs = obs["base_status"]
                tick = obs["tick"]
                if initial is None:
                    initial = (bs["integrity"], bs["contamination_level"])
                for name in ("thermal", "power", "biofilter"):
                    if not bs[name]["operational"]:
                        offline_at.setdefault(name, tick)
                if "biofilter" in offline_at and contamination_rose_at is None \
                        and bs["contamination_level"] > initial[1] + 0.01:
                    contamination_rose_at = tick
                if integrity_fell_at is None \
                        and bs["integrity"] < initial[0] - 0.5:
                    integrity_fell_at = tick
        errors = []
        if not offline_at:
            errors.append(f"no subsystem went offline by tick {tick}")
        if integrity_fell_at is None:
            errors.append(f"integrity did not fall by tick {tick}")
        elif offline_at and integrity_fell_at < min(offline_at.values()):
            errors.append(f"integrity fell at tick {integrity_fell_at}, before "
                          f"any subsystem failed")
        if "biofilter" in offline_at and contamination_rose_at is None:
            errors.append("biofilter failed but contamination did not rise")
        order = ", ".join(f"{n} offline at {t}" for n, t in
                          sorted(offline_at.items(), key=lambda kv: kv[1]))
        if errors:
            return CheckResult(8, "subsystem_failure_cascades", False,
                               "; ".join(errors) + f" ({order})", Severity.HIGH)
        return CheckResult(8, "subsystem_failure_cascades", True,
                           f"{order}; integrity falling from tick "
                           f"{integrity_fell_at}", Severity.HIGH)
    return with_team(sim, check, watch={0})


def check_09_communication_range(sim: SimProcess) -> CheckResult:
    """A message between co-located agents is delivered.

    Baseline config: 4 agents spawn in zone 0. Agent 0 sends agent 1 a
    PositionReport."""
    def check(team: Team) -> CheckResult:
        errors = []
        obs0 = team.step(1)[0][-1]
        send_info = obs0.get("available_actions", {}).get("can_send_message")
        if send_info is None:
            errors.append("can_send_message not in available_actions")
        elif 1 not in send_info.get("agents_in_comm_range", []):
            errors.append("agent 1 not in agent 0's comm range")
        bw_before = obs0["self_state"]["bandwidth_remaining"]
        team.send(0, {"SendMessage": {
            "message": {"sender": 0, "tick": 0, "payload": {"PositionReport": {
                "position": {"x": 0.0, "y": 0.0}, "current_action": "idle"}}},
            "target": {"Agent": 1}}})
        delivered_at = None
        bw_after = None
        for _ in range(30):
            out = team.step(1)
            if bw_after is None:
                bw_after = out[0][-1]["self_state"]["bandwidth_remaining"]
            if any(m.get("sender") == 0 for m in out[1][-1].get("messages", [])):
                delivered_at = out[1][-1]["tick"]
                break
        if delivered_at is None:
            errors.append("agent 1 never received the message from agent 0")
        if errors:
            return CheckResult(9, "communication_range", False,
                               "; ".join(errors), Severity.MEDIUM)
        return CheckResult(9, "communication_range", True,
                           f"delivered at tick {delivered_at}; sender "
                           f"bandwidth {bw_before}->{bw_after}",
                           Severity.MEDIUM)
    return with_team(sim, check, watch={0, 1})


def check_11_action_validation(sim: SimProcess) -> CheckResult:
    """Malformed and unmet actions come back with the right outcome.

    1. Bytes that are not JSON -> invalid
    2. JSON that is not an Action -> invalid
    3. Gather with a node that does not exist -> failed_precondition
    4. Process with an empty slot -> failed_precondition
    5. Build without materials -> failed_precondition
    """
    def check(team: Team) -> CheckResult:
        errors = []
        team.step(1)
        for label, payload in [
                ("garbage payload", b"\x00\xff\xfe garbage not json"),
                ("malformed action", json.dumps(
                    {"NotAnAction": {"foo": "bar"}}).encode())]:
            team.send_raw(0, payload)
            obs = team.step(1)[0][-1]
            oc = outcome_of(obs)
            if oc.get("result") != "invalid" or submitted_type(obs) != "unknown":
                errors.append(f"{label}: got {oc.get('result')} for "
                              f"'{submitted_type(obs)}', expected invalid")
        for label, action, kind in [
                ("Gather bogus node", {"Gather": {"resource_node": 999999}},
                 "gather"),
                ("Process empty slot",
                 {"Process": {"input_slot": 0, "station": 0}}, "process"),
                ("Build without materials", {"Build": {
                    "structure_type": "FieldStation",
                    "position": {"x": 0.0, "y": 0.0}}}, "build")]:
            obs = team.act_and_step(0, action)[-1]
            result = outcome_of(obs).get("result")
            if submitted_type(obs) != kind or result != "failed_precondition":
                errors.append(f"{label}: got {result} for "
                              f"'{submitted_type(obs)}', expected "
                              f"failed_precondition")
        if errors:
            return CheckResult(11, "action_validation", False,
                               "; ".join(errors), Severity.HIGH)
        return CheckResult(11, "action_validation", True,
                           "malformed actions invalid, unmet actions "
                           "failed_precondition", Severity.HIGH)
    return with_team(sim, check, watch={0})


def check_12_wire_format(sim: SimProcess) -> CheckResult:
    """Observation frames are [agent_id:4][tick:8][payload]."""
    def check(team: Team) -> CheckResult:
        team.advance(1)
        raw = team.recv_raw(0)
        if len(raw) < 13:
            return CheckResult(12, "wire_format", False,
                               f"message too short: {len(raw)} bytes",
                               Severity.CRITICAL)
        errors = []
        agent_id = int.from_bytes(raw[0:4], "little")
        tick = int.from_bytes(raw[4:12], "little")
        if agent_id != 0:
            errors.append(f"agent_id={agent_id}, expected 0")
        if tick != 1:
            errors.append(f"tick={tick}, expected 1 after one advance")
        try:
            payload = json.loads(raw[12:])
        except json.JSONDecodeError as e:
            return CheckResult(12, "wire_format", False,
                               f"payload not valid JSON: {e}",
                               Severity.CRITICAL)
        if payload.get("tick") != tick:
            errors.append(f"header tick={tick} != payload tick="
                          f"{payload.get('tick')}")
        if errors:
            return CheckResult(12, "wire_format", False, "; ".join(errors),
                               Severity.CRITICAL)
        return CheckResult(12, "wire_format", True,
                           f"{len(raw)} bytes, agent_id={agent_id}, "
                           f"tick={tick}", Severity.CRITICAL)
    return with_team(sim, check, watch={0})


REGISTRATION_FIELDS = {
    "episode": ["tick_rate", "realtime_lock", "max_ticks", "mode",
                "agent_count", "spawn_zone", "initial_energy", "max_energy",
                "energy_regen_rate", "perception_range", "inventory_slots",
                "zones", "routes", "thaw_centers", "outpost",
                "bandwidth_budget", "resource_types", "params"],
    "zone": ["zone_id", "position", "initial_terrain", "initial_thaw_level"],
    "route": ["route_id", "zone_a", "zone_b", "initial_traversable",
              "base_traversal_cost", "length", "initial_terrain"],
    "subsystem": ["initial_buffer", "buffer_max", "drain_rate"],
    "params": ["gather_range", "interact_range", "build_range",
               "gather_duration", "process_duration",
               "build_duration_field_station", "build_duration_comm_relay",
               "repair_duration", "repel_duration",
               "base_move_cost", "base_gather_cost", "base_process_cost",
               "base_build_cost", "base_repair_cost", "base_repel_cost",
               "comm_base_range", "movement_speed",
               "stalker_speed_multiplier", "stalker_pursuit_grace_ticks",
               "exposure_threshold", "exposure_decay_rate",
               "repel_threshold", "repel_window", "tick_compression"],
    "bandwidth_budget": ["max", "refill_per_tick"],
}


def check_13_registration_handshake(sim: SimProcess) -> CheckResult:
    """The registration response carries every EpisodeInfo field, and the
    handshake refuses what it should."""
    with Team(sim, watch=set()) as team:
        resp = team.register(0)
        if resp.get("status") != "ok" or "episode" not in resp:
            return CheckResult(13, "registration_handshake", False,
                               f"register failed: {resp}", Severity.CRITICAL)
        ep = resp["episode"]
        missing = [f"episode.{f}" for f in REGISTRATION_FIELDS["episode"]
                   if f not in ep]
        for zone in ep.get("zones", []):
            missing += [f"zone.{f}" for f in REGISTRATION_FIELDS["zone"]
                        if f not in zone]
        for route in ep.get("routes", []):
            missing += [f"route.{f}" for f in REGISTRATION_FIELDS["route"]
                        if f not in route]
        outpost = ep.get("outpost", {})
        for sub in ("thermal", "power", "biofilter"):
            missing += [f"outpost.{sub}.{f}"
                        for f in REGISTRATION_FIELDS["subsystem"]
                        if f not in outpost.get(sub, {})]
        missing += [f"params.{f}" for f in REGISTRATION_FIELDS["params"]
                    if f not in ep.get("params", {})]
        missing += [f"bandwidth_budget.{f}"
                    for f in REGISTRATION_FIELDS["bandwidth_budget"]
                    if f not in ep.get("bandwidth_budget", {})]
        errors = []
        if missing:
            errors.append(f"{len(missing)} missing fields: "
                          + ", ".join(sorted(set(missing))[:8]))
        if len(ep.get("zones", [])) == 0 or len(ep.get("routes", [])) == 0:
            errors.append("no zones or no routes")

        count = ep.get("agent_count", 0)
        refusals = [
            ("second register of agent 0", {"type": "register", "agent_id": 0}),
            ("register past agent_count",
             {"type": "register", "agent_id": count}),
            ("ready before register", {"type": "ready", "agent_id": count - 1}),
        ]
        for label, msg in refusals:
            reply = team.request(msg)
            if reply.get("status") != "error":
                errors.append(f"{label} not refused: {reply}")
        info = team.request({"type": "info"})
        if info.get("episode") != ep:
            errors.append("info reply differs from the registration response")
        if errors:
            return CheckResult(13, "registration_handshake", False,
                               "; ".join(errors), Severity.CRITICAL)
        return CheckResult(13, "registration_handshake", True,
                           f"all fields present over {len(ep['zones'])} zones "
                           f"and {len(ep['routes'])} routes; duplicate, "
                           f"out-of-range and unregistered requests refused",
                           Severity.CRITICAL)


def check_14_global_state_pub(sim: SimProcess) -> CheckResult:
    """The state PUB sends [tick:8][GlobalState] once per tick."""
    def check(team: Team) -> CheckResult:
        team.step(2)
        frames = [team.state.recv(), team.state.recv()]
        errors = []
        required = ["tick", "sim_time", "base_integrity", "thaw_progress",
                    "agent_count", "active_disasters", "fauna_count"]
        ticks = []
        for raw in frames:
            if len(raw) < 9:
                return CheckResult(14, "global_state_pub", False,
                                   f"state message too short: {len(raw)} bytes",
                                   Severity.MEDIUM)
            tick = int.from_bytes(raw[0:8], "little")
            ticks.append(tick)
            try:
                state = json.loads(raw[8:])
            except json.JSONDecodeError as e:
                return CheckResult(14, "global_state_pub", False,
                                   f"state payload not valid JSON: {e}",
                                   Severity.MEDIUM)
            errors += [f"missing field: {f}" for f in required
                       if f not in state]
            if state.get("tick") != tick:
                errors.append(f"header tick={tick} != payload tick="
                              f"{state.get('tick')}")
            if state.get("agent_count") != team.agent_count:
                errors.append(f"agent_count={state.get('agent_count')}, "
                              f"expected {team.agent_count}")
        if ticks != [1, 2]:
            errors.append(f"state ticks {ticks}, expected [1, 2]")
        if errors:
            return CheckResult(14, "global_state_pub", False,
                               "; ".join(sorted(set(errors))), Severity.MEDIUM)
        return CheckResult(14, "global_state_pub", True,
                           f"one frame per tick, {len(required)} fields",
                           Severity.MEDIUM)
    return with_team(sim, check, watch=set())


def _await_final_score(team: Team, sim: SimProcess,
                       timeout_s: float = 60.0) -> tuple:
    """Read the state PUB until the terminal EpisodeScore (it has "outcome").

    Returns (score or None, last tick seen)."""
    zmq = team.zmq
    deadline = time.time() + timeout_s
    last_tick = 0
    while time.time() < deadline:
        try:
            raw = team.state.recv(zmq.DONTWAIT)
        except zmq.Again:
            if sim.proc is not None and sim.proc.poll() is not None:
                break
            time.sleep(0.01)
            continue
        if len(raw) < 9:
            continue
        last_tick = max(last_tick, int.from_bytes(raw[0:8], "little"))
        try:
            payload = json.loads(raw[8:])
        except json.JSONDecodeError:
            continue
        if "outcome" in payload:
            return payload, last_tick
    return None, last_tick


def _termination_case(label: str, config: str, accept: tuple) -> str:
    sim = SimProcess(config)
    try:
        sim.start()
        with Team(sim, watch=set()) as team:
            team.register_all()
            team.advance(team.episode["max_ticks"] + 10)
            score, last_tick = _await_final_score(team, sim)
        if score is None:
            return f"{label}:FAIL no final score (last_tick={last_tick})"
        if score["outcome"] not in accept:
            return (f"{label}:FAIL outcome={score['outcome']}, expected "
                    f"{'/'.join(accept)}")
        ticks = score.get("survival_ticks")
        return f"{label}:PASS outcome={score['outcome']} survival_ticks={ticks}"
    except Exception as e:
        return f"{label}:FAIL exception: {e}"
    finally:
        sim.stop()


def check_17_episode_termination(sim: SimProcess) -> CheckResult:
    """The three ways an episode ends, as published on the state socket.

    A: endurance survives to max_ticks with idle agents (test_3000.toml,
       whose buffers outlast the horizon) -> win
    B: extraction deadline with nothing stockpiled
       (validation_extraction.toml) -> loss or partial
    C: endurance with nobody hauling (validation_drain.toml) -> loss

    Each case starts its own sim; the shared one is not used."""
    sub = [
        _termination_case("A", "episodes/old/test_3000.toml", ("win",)),
        _termination_case("B", "episodes/old/validation_extraction.toml",
                          ("loss", "partial")),
        _termination_case("C", "episodes/old/validation_drain.toml",
                          ("loss",)),
    ]
    passed = all(":PASS" in r for r in sub)
    return CheckResult(17, "episode_termination", passed, "; ".join(sub),
                       Severity.HIGH)


def check_18_multiple_agents_resource(sim: SimProcess) -> CheckResult:
    """Two agents gather from the same node at once; both succeed."""
    def check(team: Team) -> CheckResult:
        obs = team.step(1)
        can_gather = obs[0][-1].get("available_actions", {}).get(
            "can_gather", [])
        if not can_gather:
            return CheckResult(18, "multiple_agents_resource", False,
                               "no gatherable node found", Severity.MEDIUM)
        node_id = can_gather[0]["node_id"]
        action = {"Gather": {"resource_node": node_id}}
        team.send(0, action)
        team.send(1, action)
        done = {0: None, 1: None}
        for _ in range(200):
            out = team.step(1)
            for aid in done:
                if done[aid] is None and first_success(out[aid], "gather"):
                    done[aid] = out[aid][-1]["tick"]
            if all(done.values()):
                break
        if not all(done.values()):
            return CheckResult(18, "multiple_agents_resource", False,
                               f"gathers on node {node_id} completed at "
                               f"{done}", Severity.MEDIUM)
        return CheckResult(18, "multiple_agents_resource", True,
                           f"agents 0 and 1 both gathered node {node_id} "
                           f"(ticks {done[0]} and {done[1]})",
                           Severity.MEDIUM)
    return with_team(sim, check, watch={0, 1})


def check_19_start_barrier(sim: SimProcess) -> CheckResult:
    """The sim holds tick 0 until the last agent is ready, then starts every
    agent at the spawn zone.

    Runs with --realtime. Readies all agents but the last, waits 1 s and
    checks that no observation or state frame arrived; then readies the last
    one and checks its first observation."""
    zmq_timeout = 3000
    with Team(sim, recv_timeout_ms=zmq_timeout) as team:
        team.register_all(ready=False)
        last = team.agent_count - 1
        for aid in range(last):
            team.ready(aid)
        time.sleep(1.0)
        early = []
        for sock in list(team.subs.values()) + [team.state]:
            try:
                sock.recv(team.zmq.DONTWAIT)
                early.append(sock)
            except team.zmq.Again:
                pass
        if early:
            return CheckResult(19, "start_barrier", False,
                               f"{len(early)} sockets received data before the "
                               f"last agent was ready", Severity.MEDIUM)
        team.ready(last)
        obs = team.recv(last)
        errors = []
        if obs["_agent_id"] != last:
            errors.append(f"wrong agent_id {obs['_agent_id']}")
        if obs["_tick"] < 1:
            errors.append(f"first tick {obs['_tick']}")
        for field_name in ("tick", "visible_zones", "base_status",
                           "self_state"):
            if field_name not in obs:
                errors.append(f"missing field: {field_name}")
        location = (obs.get("self_state") or {}).get("location", {})
        spawn = team.episode["spawn_zone"]
        if location.get("kind") != "in_zone" or location.get("zone_id") != spawn:
            errors.append(f"agent {last} at {location}, expected zone {spawn}")
        if errors:
            return CheckResult(19, "start_barrier", False, "; ".join(errors),
                               Severity.MEDIUM)
        return CheckResult(19, "start_barrier", True,
                           f"nothing published until agent {last} was ready; "
                           f"its first observation is tick {obs['_tick']} in "
                           f"zone {spawn}", Severity.MEDIUM)


def check_20_energy_exhaustion(sim: SimProcess) -> CheckResult:
    """An agent whose energy reaches 0 is exhausted: it cannot gather, it
    can still move, and its energy regenerates at the outpost.

    validation_energy.toml spawns the agents in zone 1. Agent 0 shuttles
    between zones 1 and 2 until it is exhausted, then walks to the outpost.
    Exhaustion clears only at 20% energy, which the slow regen of this
    config does not reach within the check, so the check stops at regen."""
    def check(team: Team) -> CheckResult:
        zones = {z["zone_id"]: z["position"] for z in team.episode["zones"]}
        outpost = team.episode["outpost"]["zone_id"]
        evidence = []
        errors = []
        exhausted = None
        obs = team.step(1)[0][-1]
        legs = [2, 1] * 10
        for goal in legs:
            team.send(0, {"Move": {"target": zones[goal]}})
            for _ in range(100):
                batch = team.step(20)[0]
                obs = batch[-1]
                exhausted = next((o for o in batch
                                  if o["self_state"]["is_exhausted"]), None)
                loc = obs["self_state"]["location"]
                if exhausted is not None or (loc.get("kind") == "in_zone"
                                             and loc.get("zone_id") == goal):
                    break
            if exhausted is not None:
                break
        if exhausted is None:
            return CheckResult(20, "energy_exhaustion", False,
                               f"never exhausted by tick {obs['tick']}, "
                               f"energy={obs['self_state']['energy']:.1f}",
                               Severity.MEDIUM)
        evidence.append(f"exhausted at tick {exhausted['tick']} (energy "
                        f"{exhausted['self_state']['energy']:.2f})")
        if exhausted["self_state"]["energy"] > 0.0:
            errors.append("is_exhausted set with energy above 0")

        team.send(0, {"Move": {"target": zones[outpost]}})
        start = team.step(1)[0][-1]
        arrived = None
        moved = False
        for _ in range(200):
            batch = team.step(20)[0]
            for o in batch:
                loc = o["self_state"]["location"]
                if loc != start["self_state"]["location"]:
                    moved = True
                if loc.get("kind") == "in_zone" and loc.get("zone_id") == outpost:
                    arrived = o
                    break
            if arrived is not None:
                break
        if not moved:
            errors.append("an exhausted agent did not move")
        if arrived is None:
            errors.append("exhausted agent never reached the outpost")
        else:
            evidence.append(f"reached the outpost exhausted at tick "
                            f"{arrived['tick']}")
            if not arrived["self_state"]["is_exhausted"]:
                errors.append("exhaustion cleared before the gather probe")
            node = next((r["node_id"] for r in
                         arrived.get("visible_resources", [])), 0)
            gather = team.act_and_step(0, {"Gather": {"resource_node": node}})[-1]
            result = outcome_of(gather).get("result")
            if result == "exhausted":
                evidence.append("Gather refused as exhausted")
            else:
                errors.append(f"Gather while exhausted -> {result} "
                              f"({outcome_of(gather).get('detail')})")
            rest = team.step(100)[0]
            gained = max(o["self_state"]["energy"] for o in rest) \
                - arrived["self_state"]["energy"]
            if gained > 0.0:
                evidence.append(f"energy regenerated by {gained:.2f} in "
                                f"100 ticks at the outpost")
            else:
                errors.append("no energy regen at the outpost")
        if errors:
            return CheckResult(20, "energy_exhaustion", False,
                               "; ".join(errors + evidence), Severity.MEDIUM)
        return CheckResult(20, "energy_exhaustion", True, "; ".join(evidence),
                           Severity.MEDIUM)
    return with_team(sim, check, watch={0})


def check_21_inventory_full(sim: SimProcess) -> CheckResult:
    """With every slot filled, can_gather is empty and Gather fails its
    precondition."""
    def check(team: Team) -> CheckResult:
        slots = team.episode["inventory_slots"]
        evidence = []
        obs = team.step(1)[0][-1]
        node_id = None
        for n in range(slots):
            cg = obs.get("available_actions", {}).get("can_gather", [])
            if not cg:
                return CheckResult(21, "inventory_full", False,
                                   f"can_gather empty after {n} gathers "
                                   f"({filled_slots(obs)}/{slots} slots)",
                                   Severity.LOW)
            node_id = cg[0]["node_id"]
            hit, obs = run_until_success(
                team, 0, {"Gather": {"resource_node": node_id}}, "gather", 200)
            if hit is None:
                return CheckResult(21, "inventory_full", False,
                                   f"gather {n + 1} failed: {outcome_of(obs)}",
                                   Severity.LOW)
            obs = hit
        filled = filled_slots(obs)
        if filled < slots:
            return CheckResult(21, "inventory_full", False,
                               f"only {filled}/{slots} slots filled after "
                               f"{slots} gathers", Severity.LOW)
        evidence.append(f"all {slots} slots filled")
        errors = []
        obs = team.step(1)[0][-1]
        if obs.get("available_actions", {}).get("can_gather"):
            errors.append("can_gather not empty with a full inventory")
        obs = team.act_and_step(0, {"Gather": {"resource_node": node_id}})[-1]
        oc = outcome_of(obs)
        if oc.get("result") == "failed_precondition":
            evidence.append(f"extra Gather refused: {oc.get('detail')}")
        else:
            errors.append(f"extra Gather result '{oc.get('result')}'")
        if errors:
            return CheckResult(21, "inventory_full", False,
                               "; ".join(errors + evidence), Severity.LOW)
        return CheckResult(21, "inventory_full", True, "; ".join(evidence),
                           Severity.LOW)
    return with_team(sim, check, watch={0})


# ---------------------------------------------------------------------------
# Check registry and runner
# ---------------------------------------------------------------------------

# (check id, check, config, sim options). Config paths are relative to the
# repository root. Each check gets a fresh sim.
MANUAL = {"manual_step": True}
REALTIME = {"manual_step": False, "realtime": True}

RUNTIME_CHECKS = [
    (1, check_01_no_pause_property, "episodes/old/baseline.toml", REALTIME),
    (2, check_02_corruption_blending,
     "episodes/old/validation_corruption.toml", MANUAL),
    (3, check_03_available_actions_authoritative,
     "episodes/old/baseline.toml", MANUAL),
    (5, check_05_gather_process_deposit, "episodes/old/validation.toml", MANUAL),
    (8, check_08_subsystem_failure_cascades,
     "episodes/old/validation_drain.toml", MANUAL),
    (9, check_09_communication_range, "episodes/old/baseline.toml", MANUAL),
    (11, check_11_action_validation, "episodes/old/baseline.toml", MANUAL),
    (12, check_12_wire_format, "episodes/old/baseline.toml", MANUAL),
    (13, check_13_registration_handshake, "episodes/old/baseline.toml", MANUAL),
    (14, check_14_global_state_pub, "episodes/old/baseline.toml", MANUAL),
    (17, check_17_episode_termination, None, None),
    (18, check_18_multiple_agents_resource,
     "episodes/old/validation.toml", MANUAL),
    (19, check_19_start_barrier, "episodes/old/validation.toml", REALTIME),
    (20, check_20_energy_exhaustion,
     "episodes/old/validation_energy.toml", MANUAL),
    (21, check_21_inventory_full, "episodes/old/validation.toml", MANUAL),
]


def run_check(check_id: int, check_fn, config: Optional[str],
              options: Optional[dict]) -> CheckResult:
    """Run one check against a fresh sim (or none, for check 17)."""
    started = time.monotonic()
    sim = SimProcess(config, **options) if config else None
    try:
        if sim is not None:
            sim.start()
        result = check_fn(sim)
    except Exception as e:
        result = CheckResult(check_id, check_fn.__name__, False,
                             f"exception: {type(e).__name__}: {e}",
                             Severity.CRITICAL)
    finally:
        if sim is not None:
            sim.stop()
    status = "PASS" if result.passed else "FAIL"
    print(f"  [{status}] check {check_id:2d} {result.name} "
          f"({time.monotonic() - started:.1f}s)", flush=True)
    return result


def run_all_checks(only: Optional[set] = None) -> list:
    return [run_check(cid, fn, config, options)
            for cid, fn, config, options in RUNTIME_CHECKS
            if only is None or cid in only]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--only", help="comma-separated check ids to run")
    parser.add_argument("--json-out", help="write the results as JSON here")
    args = parser.parse_args(argv)

    try:
        import zmq  # noqa: F401
    except ImportError as e:
        print(f"validation_suite: missing dependency: {e}")
        print("  pip install pyzmq")
        return 1

    only = None
    if args.only:
        only = {int(x) for x in args.only.split(",") if x.strip()}

    started = time.monotonic()
    results = run_all_checks(only)
    passed = sum(1 for r in results if r.passed)
    failed = len(results) - passed
    print(f"\n=== Results: {passed} passed, {failed} failed "
          f"({time.monotonic() - started:.0f}s) ===")
    for r in sorted(results, key=lambda r: r.check_id):
        status = "PASS" if r.passed else "FAIL"
        print(f"  [{status}] check {r.check_id:2d}: {r.name} -- {r.details}")

    if args.json_out:
        with open(args.json_out, "w") as f:
            json.dump({"passed": passed, "failed": failed,
                       "results": [r.to_dict() for r in results]}, f, indent=2)
        print(f"\nJSON results written to {args.json_out}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
