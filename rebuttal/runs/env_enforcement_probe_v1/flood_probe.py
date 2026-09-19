"""FLOOD enforcement probe.

Confirms that on the current binary a temporary route flood (routes=[0] at
tick 300) actually freezes an agent mid-transit on route 0, exposes the block
in the wire observation, and forces a second agent to reroute around the
flooded edge. Falsifies the stale docs/rulebook.md:31 note that claims Move
does not enforce route blocking.

The sim runs in manual-step mode. To keep observation reads perfectly in sync
with ticks, every advance is exactly one tick and we read exactly agent_count
observation frames per tick (PUB->SUB is FIFO on a single connection). Bulk
advancing and then draining is avoided because in-flight frames make draining
racy.

Usage: THAW_SIM_BINARY=... python flood_probe.py /tmp/flood_probe.toml
"""

from __future__ import annotations

import json
import sys

from probe_harness import Sim


def route0(o):
    for r in o.get("visible_routes", []):
        if r.get("route_id") == 0:
            return r.get("traversable"), r.get("terrain")
    return None, None


def loc(o):
    ss = o.get("self_state") or {}
    l = ss.get("location") or {}
    p = ss.get("position") or {}
    return l.get("kind"), l.get("route_id"), l.get("progress"), (p.get("x"), p.get("y"))


def oc(o):
    a = o.get("last_action_outcome")
    if not a:
        return None, None
    return a.get("result"), a.get("detail")


def main():
    cfg = sys.argv[1]
    n = 2
    sim = Sim(cfg, agent_count=n)
    r = {"probe": "flood", "config": cfg}
    try:
        sim.start()

        def step():
            """Advance one tick, return {agent_id: (tick, obs)}."""
            sim.advance(1)
            got = {}
            for _ in range(n):
                a, t, o = sim._decode_obs(sim.obs.recv())
                got[a] = (t, o)
            return got

        # Baseline at tick 1: agent 0 in zone 0, route 0 traversable.
        g = step()
        t0, o0 = g[0]
        r["baseline_tick"] = t0
        r["baseline_route0_traversable"], r["baseline_route0_terrain"] = route0(o0)
        r["baseline_location"] = loc(o0)

        # Single-step to tick 289 so the dispatch below leaves the agent
        # mid-transit on route 0 when the flood fires at tick 300.
        cur = t0
        while cur < 289:
            g = step()
            cur = g[0][0]

        # Dispatch agent 0 onto route 0 toward zone 1 center (-120, 60).
        sim.send_move(0, -120.0, 60.0)

        prev = None
        freeze = None
        track = []
        onroute_pre_flood = False
        for _ in range(25):
            g = step()
            t, o = g[0]
            kind, rid, prog, pos = loc(o)
            res, det = oc(o)
            trav, terr = route0(o)
            if kind == "on_route" and t < 300:
                onroute_pre_flood = True
            frozen = (
                kind == "on_route" and prev is not None and pos == prev
                and res == "failed_precondition" and det and "impassable" in det
            )
            if t >= 298:
                track.append({"tick": t, "kind": kind, "route_id": rid,
                              "progress": prog, "pos": pos, "result": res,
                              "detail": det, "route0_traversable": trav,
                              "route0_terrain": terr})
            if frozen and freeze is None:
                freeze = {"tick": t, "pos": pos, "kind": kind, "route_id": rid,
                          "progress": prog, "result": res, "detail": det,
                          "route0_traversable": trav, "route0_terrain": terr}
            prev = pos
        r["onroute_seen_before_flood"] = onroute_pre_flood
        r["freeze"] = freeze
        r["track_near_flood"] = track

        # Now dispatch agent 1 (still in zone 0) toward zone 1 AFTER the flood.
        sim.send_move(1, -120.0, 60.0)
        reroute = None
        for _ in range(4):
            g = step()
            t, o = g[1]
            kind, rid, prog, pos = loc(o)
            res, det = oc(o)
            if kind == "on_route":
                reroute = {"tick": t, "route_id": rid, "progress": prog,
                           "pos": pos, "result": res}
                break
            if res == "failed_precondition" and det and "no traversable path" in det:
                reroute = {"tick": t, "no_path": True, "result": res, "detail": det}
                break
        r["agent1_reroute"] = reroute

        # Verdicts.
        fz = r["freeze"]
        r["PASS_flood_enforced"] = bool(
            fz and fz["result"] == "failed_precondition" and fz["kind"] == "on_route"
            and onroute_pre_flood
        )
        r["PASS_flood_observation_exposed"] = bool(
            fz and fz["route0_traversable"] is False and fz["route0_terrain"] == "flooded"
        )
        rr = r["agent1_reroute"]
        r["PASS_reroute"] = bool(
            rr and ((rr.get("route_id") not in (None, 0)) or rr.get("no_path"))
        )
    finally:
        sim.stop()

    print(json.dumps(r, indent=2, default=str))


if __name__ == "__main__":
    main()
