#!/usr/bin/env python3
"""Baseline ZMQ integration test for Thaw.

Grows with each phase. Each phase adds test functions
without breaking existing ones.

Requires: pyzmq, msgpack
  pip install pyzmq msgpack
"""

import json
import os
import shutil
import sys
import tempfile
import time
import subprocess
import signal
import msgpack
import zmq


def wait_for_endpoints(path, proc, timeout=30.0):
    """The endpoints the sim wrote to its --endpoints-file.

    The sim binds every socket on a loopback port the OS assigns and then
    writes the file (complete, by rename), so any number of smoke tests can
    run at once."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
        if proc.poll() is not None:
            stderr = proc.stderr.read().decode(errors="replace")
            raise RuntimeError(f"sim exited (code {proc.returncode}): {stderr[:500]}")
        time.sleep(0.01)
    raise RuntimeError(f"sim did not write {path} within {timeout:.0f}s")


def start_sim(json_mode=True, config=None):
    """Start the thaw sim in the background. Returns the process and the
    endpoints it bound. `config` is an episode config path (default: the
    sim's own default, route_phased).

    Always uses --realtime so the sim stays alive across multiple tests.
    Without --realtime, fast-forward mode completes all ticks in milliseconds
    after agents register, leaving no time for subsequent test functions.
    """
    # Build first, so the wait below only has to cover socket binding. A
    # stale binary would otherwise be compiled inside `cargo run`.
    subprocess.run(["cargo", "build", "--quiet"], check=True)
    scratch = tempfile.mkdtemp(prefix="thaw_smoke_")
    endpoints_file = os.path.join(scratch, "endpoints.json")
    args = ["cargo", "run", "--quiet", "--", "--realtime",
            "--endpoints-file", endpoints_file]
    if json_mode:
        args.append("--json-mode")
    if config is not None:
        args += ["--config", config]
    proc = subprocess.Popen(
        args,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        endpoints = wait_for_endpoints(endpoints_file, proc)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    return proc, endpoints


def stop_sim(proc):
    """Stop the sim process."""
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def test_phase3_connect_register_observe(endpoints, use_json=True):
    """Phase 3: connect, register, receive observation, send Noop, verify."""
    print("test_phase3_connect_register_observe ... ", end="", flush=True)

    ctx = zmq.Context()

    # Control socket
    ctrl = ctx.socket(zmq.REQ)
    ctrl.connect(endpoints["ctrl"])
    ctrl.setsockopt(zmq.RCVTIMEO, 5000)
    ctrl.setsockopt(zmq.SNDTIMEO, 5000)

    # Register all agents (sim blocks until all are ready)
    import json
    for aid in range(2):
        if use_json:
            ctrl.send(json.dumps({"type": "register", "agent_id": aid}).encode())
            resp_raw = ctrl.recv()
            resp = json.loads(resp_raw)
        else:
            ctrl.send(msgpack.packb({"type": "register", "agent_id": aid}))
            resp_raw = ctrl.recv()
            resp = msgpack.unpackb(resp_raw, raw=False)
        assert resp["status"] == "ok", f"register agent {aid} failed: {resp}"
        if aid == 0:
            assert "episode" in resp, "no episode info in response"
            ep = resp["episode"]
            assert ep["tick_rate"] == 60, f"wrong tick_rate: {ep['tick_rate']}"
            assert ep["agent_count"] == 2, f"wrong agent_count: {ep['agent_count']}"
            assert len(ep["zones"]) == 7, f"wrong zone count: {len(ep['zones'])}"
            assert len(ep["routes"]) == 7, f"wrong route count: {len(ep['routes'])}"
    print("register OK", end=" ", flush=True)

    # Ready all agents
    for aid in range(2):
        if use_json:
            ctrl.send(json.dumps({"type": "ready", "agent_id": aid}).encode())
            resp = json.loads(ctrl.recv())
        else:
            ctrl.send(msgpack.packb({"type": "ready", "agent_id": aid}))
            resp = msgpack.unpackb(ctrl.recv(), raw=False)
        assert resp["status"] == "ok", f"ready agent {aid} failed: {resp}"

    # Subscribe to observations for agent 0
    obs_sock = ctx.socket(zmq.SUB)
    obs_sock.connect(endpoints["obs"])
    obs_sock.setsockopt(zmq.SUBSCRIBE, (0).to_bytes(4, "little"))
    obs_sock.setsockopt(zmq.RCVTIMEO, 5000)

    # Wait for an observation
    msg = obs_sock.recv()
    assert len(msg) > 12, f"observation too short: {len(msg)} bytes"
    agent_id = int.from_bytes(msg[0:4], "little")
    tick = int.from_bytes(msg[4:12], "little")
    assert agent_id == 0, f"wrong agent_id: {agent_id}"

    if use_json:
        import json as json_mod
        obs = json_mod.loads(msg[12:])
    else:
        obs = msgpack.unpackb(msg[12:], raw=False)

    assert "tick" in obs, "no tick in observation"
    assert "visible_zones" in obs, "no visible_zones in observation"
    assert "base_status" in obs, "no base_status in observation"
    assert len(obs["visible_zones"]) >= 1, f"no visible zones in obs: {len(obs['visible_zones'])}"
    print("observe OK", end=" ", flush=True)

    # Send a Noop action
    act_sock = ctx.socket(zmq.PUSH)
    act_sock.connect(endpoints["act"])
    if use_json:
        import json as json_mod
        payload = json_mod.dumps("Noop").encode()
    else:
        payload = msgpack.packb("Noop")

    act_msg = (0).to_bytes(4, "little") + payload
    act_sock.send(act_msg)
    print("action OK", end=" ", flush=True)

    # Receive next observation and check action outcome
    msg2 = obs_sock.recv()
    if use_json:
        obs2 = json_mod.loads(msg2[12:])
    else:
        obs2 = msgpack.unpackb(msg2[12:], raw=False)

    # Observation should have last_action_outcome
    assert "last_action_outcome" in obs2, "no last_action_outcome"

    # Cleanup
    obs_sock.close()
    act_sock.close()
    ctrl.close()
    ctx.term()

    print("PASS")
    return True


def test_phase3_info_request(endpoints, use_json=True):
    """Phase 3: info request without registering."""
    print("test_phase3_info_request ... ", end="", flush=True)

    ctx = zmq.Context()
    ctrl = ctx.socket(zmq.REQ)
    ctrl.connect(endpoints["ctrl"])
    ctrl.setsockopt(zmq.RCVTIMEO, 5000)

    if use_json:
        import json
        ctrl.send(json.dumps({"type": "info"}).encode())
        resp = json.loads(ctrl.recv())
    else:
        ctrl.send(msgpack.packb({"type": "info"}))
        resp = msgpack.unpackb(ctrl.recv(), raw=False)

    assert resp["status"] == "ok", f"info failed: {resp}"
    assert "episode" in resp

    ctrl.close()
    ctx.term()
    print("PASS")
    return True


def test_phase4_movement(endpoints, use_json=True):
    """Phase 4: send Move action, verify position changes and self_state."""
    print("test_phase4_movement ... ", end="", flush=True)
    import json as json_mod

    ctx = zmq.Context()

    # Agent 1 already registered by test_phase3. Just connect to observe.
    # No re-registration needed; the sim is already running with all agents.
    # Note: this test depends on test_phase3 having completed successfully.
    # If the sim is not running, the observation recv below will timeout.

    # Subscribe to observations
    obs_sock = ctx.socket(zmq.SUB)
    obs_sock.connect(endpoints["obs"])
    obs_sock.setsockopt(zmq.SUBSCRIBE, (1).to_bytes(4, "little"))
    obs_sock.setsockopt(zmq.RCVTIMEO, 5000)

    # Get initial observation to find starting position
    msg = obs_sock.recv()
    obs = json_mod.loads(msg[12:])
    assert obs.get("self_state") is not None, "no self_state in observation"
    start_pos = obs["self_state"]["position"]
    start_energy = obs["self_state"]["energy"]
    print(f"start=({start_pos['x']:.1f},{start_pos['y']:.1f})", end=" ", flush=True)

    # Send Move action to a different zone's center. Under point-zones
    # semantics (routes are edges between zone centers, zones are points),
    # the sim treats same-zone Move as a no-op success. route_phased.toml
    # has zone 3 at (90, 30) connected to zone 0 at (0, 0) via route 3,
    # so targeting (90, 30) from the outpost triggers an OnRoute transition
    # and per-tick position advancement.
    act_sock = ctx.socket(zmq.PUSH)
    act_sock.connect(endpoints["act"])
    move_action = {"Move": {"target": {"x": 90.0, "y": 30.0}}}
    act_msg = (1).to_bytes(4, "little") + json_mod.dumps(move_action).encode()
    act_sock.send(act_msg)

    # Wait a few ticks and check position changed
    import time
    time.sleep(0.2)

    # Drain to get latest observation
    latest_obs = None
    while True:
        try:
            msg = obs_sock.recv(zmq.DONTWAIT)
            latest_obs = json_mod.loads(msg[12:])
        except zmq.Again:
            break

    assert latest_obs is not None, "no observations received after move"
    new_pos = latest_obs["self_state"]["position"]
    dx = new_pos["x"] - start_pos["x"]
    dy = new_pos["y"] - start_pos["y"]
    moved = (dx * dx + dy * dy) ** 0.5
    assert moved > 0.1, f"agent did not move: dx={dx:.3f} dy={dy:.3f}"
    print(f"moved={moved:.1f}u", end=" ", flush=True)

    # A short move starting inside the outpost zone may still leave energy
    # unchanged if thermal-powered outpost regen offsets the move cost.
    energy = latest_obs["self_state"]["energy"]
    assert energy <= start_energy + 1e-6, (
        f"energy should not increase during the smoke move: start={start_energy} end={energy}"
    )

    # Check visible_agents is present (may see other agents)
    assert "visible_agents" in latest_obs, "no visible_agents field"

    obs_sock.close()
    act_sock.close()
    ctx.term()

    print("PASS")
    return True


def test_send_message_side_channel(endpoints, use_json=True):
    """Messaging is a side channel: agent 0 starts a move, sends agent 1 a
    40-byte note (cost 3: 1, plus 2 for the 24 bytes past the first 16),
    and keeps moving. Agent 1's observation for the send tick carries the
    note, agent 0's carries a delivered receipt, and agent 0's budget is
    debited by 3 that tick."""
    print("test_send_message_side_channel ... ", end="", flush=True)
    import json as json_mod

    ctx = zmq.Context()
    obs_sock = ctx.socket(zmq.SUB)
    obs_sock.connect(endpoints["obs"])
    for aid in (0, 1):
        obs_sock.setsockopt(zmq.SUBSCRIBE, aid.to_bytes(4, "little"))
    obs_sock.setsockopt(zmq.RCVTIMEO, 5000)
    act_sock = ctx.socket(zmq.PUSH)
    act_sock.connect(endpoints["act"])
    time.sleep(0.2)

    def send(agent, action):
        act_sock.send(agent.to_bytes(4, "little") + json_mod.dumps(action).encode())

    # tick -> agent -> observation
    seen = {}

    def read_until(done, timeout=10.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            msg = obs_sock.recv()
            agent = int.from_bytes(msg[0:4], "little")
            obs = json_mod.loads(msg[12:])
            seen.setdefault(obs["tick"], {})[agent] = obs
            if done(agent, obs):
                return obs
        raise AssertionError("condition not reached")

    def location(obs):
        return obs["self_state"]["location"]

    send(0, {"Move": {"target": {"x": 90.0, "y": 30.0}}})
    moving = read_until(lambda agent, obs: agent == 0
                        and location(obs)["kind"] == "on_route"
                        and location(obs)["progress"] > 0.05)
    start_tick = moving["tick"]

    text = "ore at zone 3, going there now".ljust(40, ".")
    assert len(text.encode()) == 40
    send(0, {"SendMessage": {
        "message": {"sender": 0, "tick": 0, "payload": {"Note": {"text": text}}},
        "target": {"Agent": 1}}})
    sent = read_until(lambda agent, obs: agent == 0 and obs.get("message_receipts"))
    tick = sent["tick"]
    assert tick > start_tick
    receipts = sent["message_receipts"]
    assert len(receipts) == 1, receipts
    receipt = receipts[0]
    assert receipt["status"] == "delivered", receipt
    assert receipt["cost"] == 3, receipt
    assert receipt["delivered_to"] == [1], receipt
    assert receipt["kind"] == "Note", receipt
    assert receipt["tick"] == tick, receipt
    print("receipt OK", end=" ", flush=True)

    # The budget: full before the send, refilled (capped at 10) and then
    # debited by 3 on the send tick.
    before = seen.get(tick - 1, {}).get(0)
    if before is not None:
        expected = min(before["self_state"]["bandwidth_remaining"] + 1, 10) - 3
        assert sent["self_state"]["bandwidth_remaining"] == expected, (
            before["self_state"]["bandwidth_remaining"],
            sent["self_state"]["bandwidth_remaining"])
    else:
        assert sent["self_state"]["bandwidth_remaining"] == 7
    print("debit OK", end=" ", flush=True)

    # Delivered to agent 1 on the same tick.
    other = seen.get(tick, {}).get(1) or read_until(
        lambda agent, obs: agent == 1 and obs["tick"] == tick)
    notes = [m for m in other["messages"] if m["sender"] == 0]
    assert len(notes) == 1, other["messages"]
    assert notes[0]["tick"] == tick
    assert notes[0]["payload"] == {"Note": {"text": text}}
    print("delivery OK", end=" ", flush=True)

    # The move continues: the send left agent 0's action alone.
    outcome = sent["last_action_outcome"]
    assert outcome["action_submitted"]["action_type"] == "move", outcome
    progress_at_send = location(sent).get("progress")
    later = read_until(lambda agent, obs: agent == 0 and obs["tick"] >= tick + 10)
    if location(later)["kind"] == "on_route":
        assert progress_at_send is not None
        assert location(later)["progress"] > progress_at_send, (
            progress_at_send, location(later))
    else:
        assert location(later) == {"kind": "in_zone", "zone_id": 3}, location(later)
    assert later["last_action_outcome"]["action_submitted"]["action_type"] == "move"
    print("move continues", end=" ", flush=True)

    obs_sock.close()
    act_sock.close()
    ctx.term()
    print("PASS")
    return True


def test_ping_round_trip(endpoints, use_json=True):
    """A ping (protocol 0.11.0) round trip: agent 0 broadcasts a danger ping
    on zone 0 and, in the same tick, one naming a zone the map lacks. The
    first is delivered at cost 1 and agent 1's observation carries it; the
    second is refused as invalid_target and charges nothing."""
    print("test_ping_round_trip ... ", end="", flush=True)
    import json as json_mod

    ctx = zmq.Context()
    obs_sock = ctx.socket(zmq.SUB)
    obs_sock.connect(endpoints["obs"])
    for aid in (0, 1):
        obs_sock.setsockopt(zmq.SUBSCRIBE, aid.to_bytes(4, "little"))
    obs_sock.setsockopt(zmq.RCVTIMEO, 5000)
    act_sock = ctx.socket(zmq.PUSH)
    act_sock.connect(endpoints["act"])
    time.sleep(0.2)

    def send(agent, payload):
        action = {"SendMessage": {
            "message": {"sender": agent, "tick": 0, "payload": payload},
            "target": "Broadcast"}}
        act_sock.send(agent.to_bytes(4, "little") + json_mod.dumps(action).encode())

    seen = {}

    def read_until(done, timeout=10.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            msg = obs_sock.recv()
            agent = int.from_bytes(msg[0:4], "little")
            obs = json_mod.loads(msg[12:])
            seen.setdefault(obs["tick"], {})[agent] = obs
            if done(agent, obs):
                return obs
        raise AssertionError("condition not reached")

    send(0, {"Ping": {"kind": "danger", "zone_id": 0, "position": None}})
    send(0, {"Ping": {"kind": "look", "zone_id": 999, "position": None}})
    sent = read_until(lambda agent, obs: agent == 0 and any(
        r.get("kind") == "Ping" for r in obs.get("message_receipts") or []))
    tick = sent["tick"]
    receipts = [(r["status"], r["cost"]) for r in sent["message_receipts"]
                if r["kind"] == "Ping"]
    assert receipts == [("delivered", 1), ("invalid_target", 0)], receipts
    print("receipts OK", end=" ", flush=True)
    other = seen.get(tick, {}).get(1) or read_until(
        lambda agent, obs: agent == 1 and obs["tick"] == tick)
    pings = [m["payload"]["Ping"] for m in other["messages"]
             if m["sender"] == 0 and "Ping" in m["payload"]]
    if pings:
        assert pings == [{"kind": "danger", "zone_id": 0, "position": None}], pings
        print("delivery OK", end=" ", flush=True)
    else:
        # Out of comm range after the earlier move: the broadcast reached
        # no one, which its receipt says.
        delivered = [r for r in sent["message_receipts"] if r["kind"] == "Ping"][0]
        assert delivered["delivered_to"] == [], delivered
        print("out of range OK", end=" ", flush=True)

    obs_sock.close()
    act_sock.close()
    ctx.term()
    print("PASS")
    return True


REPEL_CONFIG = "episodes/test_fauna_repel.toml"


def test_repel_round_trip():
    """P3: on a fixed-schedule episode (a leviathan in the outpost zone
    from tick 30, repel threshold 2), both scientists see the leviathan with
    its countdown and are offered a repel; they repel together; the
    leviathan is gone, both see a `leviathan_repelled` event naming them,
    and one repel outcome says it repelled the leviathan. Runs its own
    sim."""
    print("test_repel_round_trip ... ", end="", flush=True)
    import json as json_mod

    proc, endpoints = start_sim(json_mode=True, config=REPEL_CONFIG)
    ctx = zmq.Context()
    try:
        ctrl = ctx.socket(zmq.REQ)
        ctrl.connect(endpoints["ctrl"])
        ctrl.setsockopt(zmq.RCVTIMEO, 5000)
        obs_sock = ctx.socket(zmq.SUB)
        obs_sock.connect(endpoints["obs"])
        obs_sock.setsockopt(zmq.SUBSCRIBE, b"")
        obs_sock.setsockopt(zmq.RCVTIMEO, 5000)
        act_sock = ctx.socket(zmq.PUSH)
        act_sock.connect(endpoints["act"])
        for kind in ("register", "ready"):
            for aid in (0, 1):
                ctrl.send(json_mod.dumps({"type": kind, "agent_id": aid}).encode())
                resp = json_mod.loads(ctrl.recv())
                assert resp["status"] == "ok", (kind, aid, resp)

        def read_until(done, timeout=15.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                msg = obs_sock.recv()
                agent = int.from_bytes(msg[0:4], "little")
                obs = json_mod.loads(msg[12:])
                if done(agent, obs):
                    return obs
            raise AssertionError("condition not reached")

        def leviathan(obs):
            return next((f for f in obs["visible_fauna"]
                         if f["fauna_type"] == "leviathan"), None)

        obs = read_until(lambda a, o: a == 0 and leviathan(o) is not None)
        lev = leviathan(obs)
        assert lev["current_zone"] == 0, lev
        assert obs["tick"] + lev["departs_in_ticks"] == 30 + 3000 + 1, lev
        assert obs["available_actions"]["can_repel"]["leviathan_zone"] == 0
        print("leviathan seen", end=" ", flush=True)

        for aid in (0, 1):
            act_sock.send(aid.to_bytes(4, "little")
                          + json_mod.dumps({"Repel": {"zone": 0}}).encode())
        events = {0: [], 1: []}
        outcomes = {0: [], 1: []}
        seen_at = {}

        def repelled(agent, obs):
            new = [e for e in obs["events"] if e["event_type"] == "leviathan_repelled"]
            if new:
                seen_at[agent] = obs["tick"]
            events[agent] += new
            outcomes[agent].append(obs["last_action_outcome"])
            return all(events.values())

        read_until(repelled, timeout=20.0)
        for aid in (0, 1):
            event = events[aid][0]
            assert event["zone"] == 0, event
            assert sorted(event["data"]["contributors"]) == [0, 1], event
        details = [o["detail"] for aid in (0, 1) for o in outcomes[aid]
                   if o["action_executed"]["action_type"] == "repel"
                   and o["result"] == "success"]
        assert "leviathan repelled" in details, details
        print("repelled", end=" ", flush=True)

        # Gone for good: the next observations show no leviathan.
        after = read_until(lambda a, o: a == 0 and o["tick"] > max(seen_at.values()))
        assert leviathan(after) is None, after["visible_fauna"]
        assert after["available_actions"]["can_repel"] is None
        print("gone", end=" ", flush=True)

    finally:
        ctx.destroy(linger=0)
        stop_sim(proc)
    print("PASS")
    return True


QUARANTINE_CONFIG = "episodes/test_corruption_quarantine.toml"


def test_quarantine_round_trip():
    """P4: on a fixed-schedule episode (scientist 1 corrupted on tick 1 and
    parked at the station, quarantines filed in 5 ticks for 60), every
    scientist reads a hidden phase; scientist 0, offered the quarantine at
    the station, files it on scientist 1; both see `quarantine_filed` and
    `quarantine_started` and the quarantine in `quarantined_until`; a
    message from scientist 1 is refused as `quarantined`; and the
    quarantine ends by itself with a `quarantine_ended` event. Runs its own
    sim."""
    print("test_quarantine_round_trip ... ", end="", flush=True)
    import json as json_mod

    proc, endpoints = start_sim(json_mode=True, config=QUARANTINE_CONFIG)
    ctx = zmq.Context()
    try:
        ctrl = ctx.socket(zmq.REQ)
        ctrl.connect(endpoints["ctrl"])
        ctrl.setsockopt(zmq.RCVTIMEO, 5000)
        obs_sock = ctx.socket(zmq.SUB)
        obs_sock.connect(endpoints["obs"])
        obs_sock.setsockopt(zmq.SUBSCRIBE, b"")
        obs_sock.setsockopt(zmq.RCVTIMEO, 5000)
        act_sock = ctx.socket(zmq.PUSH)
        act_sock.connect(endpoints["act"])
        for kind in ("register", "ready"):
            for aid in (0, 1):
                ctrl.send(json_mod.dumps({"type": kind, "agent_id": aid}).encode())
                resp = json_mod.loads(ctrl.recv())
                assert resp["status"] == "ok", (kind, aid, resp)

        def read_until(done, timeout=15.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                msg = obs_sock.recv()
                agent = int.from_bytes(msg[0:4], "little")
                obs = json_mod.loads(msg[12:])
                if done(agent, obs):
                    return obs
            raise AssertionError("condition not reached")

        def send(aid, action):
            act_sock.send(aid.to_bytes(4, "little") + json_mod.dumps(action).encode())

        obs = read_until(lambda a, o: a == 0 and o["tick"] >= 2)
        assert obs["self_state"]["corruption_phase"] == "hidden", obs["self_state"]
        assert obs["self_state"]["biosphere_exposure"] == 0.0
        option = obs["available_actions"]["can_quarantine"]
        assert option["targets"] == [0, 1], option
        assert obs["station_log"] == [], obs["station_log"]
        print("offered", end=" ", flush=True)

        send(0, {"Quarantine": {"target": 1}})
        seen = {}

        def started(agent, obs):
            names = [e["event_type"] for e in obs["events"]]
            if "quarantine_started" in names:
                seen[agent] = obs
            return len(seen) == 2

        read_until(started)
        for aid in (0, 1):
            obs = seen[aid]
            names = [e["event_type"] for e in obs["events"]]
            assert "quarantine_filed" in names, names
            until = [q for q in obs["quarantined_until"] if q["agent_id"] == 1][0]
            assert until["until_tick"] == obs["tick"] + 60, (until, obs["tick"])
        print("filed", end=" ", flush=True)

        send(1, {"SendMessage": {
            "message": {"sender": 1, "tick": 0, "payload": {"Note": {"text": "hi"}}},
            "target": "Broadcast"}})
        obs = read_until(lambda a, o: a == 1 and o.get("message_receipts"))
        receipt = obs["message_receipts"][0]
        assert (receipt["status"], receipt["cost"]) == ("quarantined", 0), receipt
        print("send refused", end=" ", flush=True)

        obs = read_until(lambda a, o: a == 0 and any(
            e["event_type"] == "quarantine_ended" for e in o["events"]))
        until = [q for q in obs["quarantined_until"] if q["agent_id"] == 1][0]
        assert until["until_tick"] is None, until
        text = json_mod.dumps(obs)
        for word in ("cured", "spoil", "mimic", "sabotage", "assimilated"):
            assert word not in text, word
        print("released", end=" ", flush=True)

    finally:
        ctx.destroy(linger=0)
        stop_sim(proc)
    print("PASS")
    return True


def main():
    # Check dependencies
    try:
        import msgpack
        import zmq
    except ImportError as e:
        print(f"smoke_test: missing dependency: {e}")
        print("  pip install pyzmq msgpack")
        return 1

    print("smoke_test: starting sim...")
    proc, endpoints = start_sim(json_mode=True)
    print(f"smoke_test: sim bound ctrl={endpoints['ctrl']}")

    try:
        passed = 0
        failed = 0

        for test_fn in [
            test_phase3_info_request,
            test_phase3_connect_register_observe,
            test_phase4_movement,
            test_send_message_side_channel,
            test_ping_round_trip,
        ]:
            try:
                if test_fn(endpoints, use_json=True):
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"FAIL: {e}")
                failed += 1

        for round_trip in (test_repel_round_trip, test_quarantine_round_trip):
            try:
                if round_trip():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"FAIL: {e}")
                failed += 1

        print(f"\nsmoke_test: {passed} passed, {failed} failed")
        return 0 if failed == 0 else 1

    finally:
        print("smoke_test: stopping sim...")
        stop_sim(proc)


if __name__ == "__main__":
    sys.exit(main())
