#!/usr/bin/env python3
"""Baseline ZMQ integration test for Thaw.

Grows with each phase. Each phase adds test functions
without breaking existing ones.

Requires: pyzmq, msgpack
  pip install pyzmq msgpack
"""

import sys
import time
import subprocess
import signal
import msgpack
import zmq


def start_sim(json_mode=True):
    """Start the thaw sim in the background. Returns the process.

    Always uses --realtime so the sim stays alive across multiple tests.
    Without --realtime, fast-forward mode completes all ticks in milliseconds
    after agents register, leaving no time for subsequent test functions.
    """
    args = ["cargo", "run", "--", "--realtime"]
    if json_mode:
        args.append("--json-mode")
    proc = subprocess.Popen(
        args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    # Give the sim time to start and bind sockets
    time.sleep(1.0)
    return proc


def stop_sim(proc):
    """Stop the sim process."""
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def test_phase3_connect_register_observe(use_json=True):
    """Phase 3: connect, register, receive observation, send Noop, verify."""
    print("test_phase3_connect_register_observe ... ", end="", flush=True)

    ctx = zmq.Context()

    # Control socket
    ctrl = ctx.socket(zmq.REQ)
    ctrl.connect("ipc:///tmp/thaw-ctrl")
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
    obs_sock.connect("ipc:///tmp/thaw-obs")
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
    act_sock.connect("ipc:///tmp/thaw-act")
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


def test_phase3_info_request(use_json=True):
    """Phase 3: info request without registering."""
    print("test_phase3_info_request ... ", end="", flush=True)

    ctx = zmq.Context()
    ctrl = ctx.socket(zmq.REQ)
    ctrl.connect("ipc:///tmp/thaw-ctrl")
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


def test_phase4_movement(use_json=True):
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
    obs_sock.connect("ipc:///tmp/thaw-obs")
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
    act_sock.connect("ipc:///tmp/thaw-act")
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
    proc = start_sim(json_mode=True)

    try:
        passed = 0
        failed = 0

        for test_fn in [
            test_phase3_info_request,
            test_phase3_connect_register_observe,
            test_phase4_movement,
        ]:
            try:
                if test_fn(use_json=True):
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
