#!/usr/bin/env python3
"""Smoke test for route-refactor topology.

Runs route_minimal with 2 agents, issues Move commands, and verifies
the state machine:
    InZone(0) -> OnRoute(0, progress advancing) -> InZone(1)

Wire format reminder:
    obs:    [agent_id u32 LE][tick u64 LE][json payload]
    action: [agent_id u32 LE][json action payload]
    ctrl:   JSON request / JSON response
"""

import json
import signal
import subprocess
import sys
import time

import zmq


def start_sim(config: str) -> subprocess.Popen:
    # Use --realtime so the sim auto-advances; we don't need manual-step for this test.
    args = [
        "./target/debug/thaw-sim",
        "--config",
        f"episodes/{config}.toml",
        "--json-mode",
        "--realtime",
        "--protocol-version",
        "0.2.0",
    ]
    # Keep stdout/stderr so we can debug.
    proc = subprocess.Popen(args, stdout=open("/tmp/smoke_sim.stdout", "w"), stderr=open("/tmp/smoke_sim.stderr", "w"))
    time.sleep(1.5)
    return proc


def stop_sim(proc: subprocess.Popen) -> None:
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def ctrl_req(sock: zmq.Socket, msg: dict) -> dict:
    sock.send(json.dumps(msg).encode())
    raw = sock.recv()
    return json.loads(raw)


def make_act_msg(agent_id: int, action: dict) -> bytes:
    return agent_id.to_bytes(4, "little") + json.dumps(action).encode()


def parse_obs(raw: bytes) -> tuple[int, int, dict]:
    aid = int.from_bytes(raw[0:4], "little")
    tick = int.from_bytes(raw[4:12], "little")
    payload = json.loads(raw[12:])
    return aid, tick, payload


def drain_obs(sock: zmq.Socket, deadline: float) -> dict[int, dict]:
    """Drain all pending observations until deadline. Returns latest per aid."""
    out: dict[int, dict] = {}
    while time.time() < deadline:
        try:
            raw = sock.recv(zmq.DONTWAIT)
        except zmq.Again:
            time.sleep(0.02)
            continue
        aid, _, payload = parse_obs(raw)
        out[aid] = payload
    return out


def main() -> int:
    ctx = zmq.Context()

    ctrl = ctx.socket(zmq.REQ)
    ctrl.setsockopt(zmq.RCVTIMEO, 5000)
    ctrl.setsockopt(zmq.SNDTIMEO, 5000)
    ctrl.connect("ipc:///tmp/thaw-ctrl")

    obs_sub = ctx.socket(zmq.SUB)
    obs_sub.setsockopt(zmq.RCVTIMEO, 2000)
    # Subscribe to all messages (empty filter) so we don't miss anything.
    obs_sub.setsockopt(zmq.SUBSCRIBE, b"")
    obs_sub.connect("ipc:///tmp/thaw-obs")
    time.sleep(0.3)  # let SUB settle

    act = ctx.socket(zmq.PUSH)
    act.connect("ipc:///tmp/thaw-act")

    # Register both agents.
    for aid in (0, 1):
        resp = ctrl_req(ctrl, {"type": "register", "agent_id": aid})
        if resp.get("status") != "ok":
            print(f"FAIL: register agent {aid}: {resp}")
            return 1
        if aid == 0:
            ep = resp["episode"]
            zones = ep["zones"]
            routes = ep["routes"]
            assert len(zones) == 2, f"expected 2 zones, got {len(zones)}"
            assert len(routes) == 1, f"expected 1 route, got {len(routes)}"
            # Point-zones model: no radius field. Zone positions are just points.
            assert "radius" not in zones[0], f"legacy radius field leaked: {zones[0]}"
            r0 = routes[0]
            # Route length = euclidean center-to-center = 100.
            assert r0["length"] == 100.0, f"route length: {r0['length']}"
            assert r0["initial_terrain"] == "frozen"
            print(f"OK: registration, zones={len(zones)}, routes={len(routes)}, route0_length={r0['length']}")

    # Ready.
    for aid in (0, 1):
        resp = ctrl_req(ctrl, {"type": "ready", "agent_id": aid})
        assert resp["status"] == "ok", resp

    # Handshake complete. Sim auto-advances in realtime mode.
    # Wait for observations to stream.
    time.sleep(0.5)
    obs_by_aid = drain_obs(obs_sub, time.time() + 2.0)
    if 0 not in obs_by_aid:
        print(f"FAIL: no initial observation for agent 0 (drained: {list(obs_by_aid)})")
        return 1

    init = obs_by_aid[0]
    ss = init["self_state"]
    loc = ss["location"]
    assert loc["kind"] == "in_zone", f"expected initial in_zone, got {loc}"
    assert loc["zone_id"] == 0, f"expected initial zone 0, got {loc}"
    assert init["visible_routes"], f"expected visible_routes populated: {init.get('visible_routes')}"
    vr0 = init["visible_routes"][0]
    assert vr0["route_id"] == 0, vr0
    assert vr0["traversable"] is True, vr0
    assert vr0["terrain"] == "frozen", vr0
    print(f"OK: agent 0 starts in_zone(0) at pos {ss['position']}")
    print(f"    visible_routes: {init['visible_routes']}")

    # Issue Move target in zone 1 for agent 0, Noop for agent 1.
    # Serde enum format: {"VariantName": { ...fields... }} or "VariantName" for unit.
    move_action = {"Move": {"target": {"x": 100.0, "y": 0.0}}}
    noop_action = "Noop"
    act.send(make_act_msg(0, move_action))
    act.send(make_act_msg(1, noop_action))

    # Advance in 10-tick chunks for up to 30 cycles (300 ticks). Track transitions.
    transitions: list[tuple[int, str, int | None, int | None, float | None]] = []
    last_kind: str | None = None
    arrived = False

    for cycle in range(30):
        # Let the sim run for ~10 ticks at 60Hz in realtime.
        time.sleep(0.2)
        obs_by_aid = drain_obs(obs_sub, time.time() + 0.3)
        if 0 not in obs_by_aid:
            continue
        o = obs_by_aid[0]
        ss = o["self_state"]
        loc = ss["location"]
        kind = loc["kind"]
        if kind != last_kind:
            transitions.append(
                (o["tick"], kind, loc.get("zone_id"), loc.get("route_id"), loc.get("progress"))
            )
            last_kind = kind
        # Re-issue Move each cycle (idempotent per sim).
        act.send(make_act_msg(0, move_action))
        act.send(make_act_msg(1, noop_action))
        if kind == "in_zone" and loc.get("zone_id") == 1:
            arrived = True
            break

    print("\nState transitions for agent 0:")
    for t, k, zid, rid, prog in transitions:
        if prog is not None:
            print(f"  tick={t:>5}  {k:10s}  zone={zid}  route={rid}  progress={prog:.3f}")
        else:
            print(f"  tick={t:>5}  {k:10s}  zone={zid}  route={rid}")

    kinds = [t[1] for t in transitions]
    assert "in_zone" in kinds, "no InZone state seen"
    assert "on_route" in kinds, f"agent never transitioned to OnRoute: {transitions}"
    assert arrived, f"agent did not arrive in zone 1 after 300 ticks (last: {transitions[-1]})"
    print(f"\nOK: state machine traversed InZone(0) -> OnRoute(0) -> InZone(1)")
    print(f"    final agent 0 pos: {obs_by_aid[0]['self_state']['position']}")
    return 0


if __name__ == "__main__":
    proc = start_sim("route_minimal")
    rc = 2
    try:
        rc = main()
    except AssertionError as e:
        print(f"FAIL: {e}")
        rc = 1
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        rc = 2
    finally:
        stop_sim(proc)
    sys.exit(rc)
