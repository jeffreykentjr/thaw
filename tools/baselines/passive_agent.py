#!/usr/bin/env python3
"""Supported passive do-nothing baseline for the Thaw simulator.

Launches thaw-sim in manual-step (synchronous) mode through the harness's
SimManager, registers every agent through ZmqBridge, sends Noop for every
agent on every tick, advances one tick at a time, and runs until the sim
publishes a terminal EpisodeScore. Records the termination tick, outcome,
the first tick each subsystem buffer hit zero, and the last observed
integrity.

Optional --probe-move sends agent 0 a Move to (x, y) at tick 5 and records
energy / location per tick for --probe-ticks ticks, then keeps sending Noop.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from openreward.sim_manager import SimManager  # noqa: E402
from openreward.zmq_bridge import ZmqBridge  # noqa: E402


def wait_for_tick(bridge: ZmqBridge, aid: int, target: int, timeout: float = 30.0) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        obs = bridge.get_latest_observation(aid) or {}
        if int(obs.get("tick", -1)) >= target or bridge.episode_finished:
            return obs
        time.sleep(0.0005)
    raise RuntimeError(f"no observation for agent {aid} at tick {target}")


def wait_for_initial(bridge: ZmqBridge, n: int, timeout: float = 30.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if all(bridge.get_latest_observation(a) is not None for a in range(n)):
            return
        time.sleep(0.005)
    raise RuntimeError("initial observations never arrived")


def run(config: str, seed: int, out_path: str, probe_move, probe_ticks: int) -> dict:
    sim = SimManager(config, tick_rate=60, realtime=False, seed=seed, synchronous=True)
    sim.start()
    bridge = ZmqBridge(sim.ports)
    n = sim.agent_count
    result: dict = {
        "config": config,
        "seed": seed,
        "agent_count": n,
        "binary": os.environ.get("THAW_SIM_BINARY"),
    }
    try:
        bridge.register_all(n)
        info = bridge.request_info()
        max_ticks = info["episode"].get("max_ticks")
        result["max_ticks"] = max_ticks
        # Mirror openreward.server.ThawEnvironment.setup: in manual-step mode
        # the sim publishes its first observation only after an advance.
        time.sleep(0.2)
        resp = bridge.request_advance_ticks(1)
        if resp.get("status") != "ok":
            raise RuntimeError(f"initial advance_ticks failed: {resp}")
        wait_for_initial(bridge, n)
        first_zero: dict[str, int | None] = {"thermal": None, "power": None, "biofilter": None}
        first_not_operational: dict[str, int | None] = {
            "thermal": None, "power": None, "biofilter": None,
        }
        last_integrity = None
        last_tick = None
        integrity_zero_tick = None
        probe_trace = []
        probe_sent = False
        probe_in_flight = False
        hard_cap = (max_ticks or 100000) + 50
        wall_start = time.monotonic()
        while not bridge.episode_finished:
            cur = int((bridge.get_latest_observation(0) or {}).get("tick", 0))
            for aid in range(n):
                action = "Noop"
                if probe_move is not None and aid == 0 and cur == 5 and not probe_sent:
                    action = {"Move": {"target": {"x": probe_move[0], "y": probe_move[1]}}}
                    probe_sent = True
                    probe_in_flight = True
                elif probe_in_flight and aid == 0:
                    # A Noop would overwrite the ActionBuffer and freeze the
                    # agent mid-route; stay silent until the move resolves.
                    lao0 = (bridge.get_latest_observation(0) or {}).get("last_action_outcome") or {}
                    if lao0.get("result") == "success" and (
                        (lao0.get("action_executed") or {}).get("action_type") == "move"
                    ):
                        probe_in_flight = False
                    else:
                        continue
                bridge.send_action(aid, action)
            resp = bridge.request_advance_ticks(1)
            if resp.get("status") != "ok":
                raise RuntimeError(f"advance_ticks failed: {resp}")
            obs = wait_for_tick(bridge, 0, cur + 1)
            if not obs:
                continue
            tick = int(obs.get("tick", cur + 1))
            bs = obs.get("base_status") or {}
            for lane in ("thermal", "power", "biofilter"):
                sub = bs.get(lane) or {}
                if first_zero[lane] is None and float(sub.get("buffer", 1.0)) <= 0.0:
                    first_zero[lane] = tick
                if first_not_operational[lane] is None and sub.get("operational") is False:
                    first_not_operational[lane] = tick
            integ = bs.get("integrity")
            if integ is not None:
                last_integrity = float(integ)
                if integrity_zero_tick is None and last_integrity <= 0.0:
                    integrity_zero_tick = tick
            last_tick = tick
            if probe_move is not None and probe_sent and len(probe_trace) < probe_ticks:
                ss = obs.get("self_state") or {}
                lao = obs.get("last_action_outcome") or {}
                probe_trace.append({
                    "tick": tick,
                    "energy": ss.get("energy"),
                    "location": (ss.get("location") or {}).get("kind"),
                    "current_zone": ss.get("current_zone"),
                    "pos": [round((ss.get("position") or {}).get("x", 0.0), 3),
                            round((ss.get("position") or {}).get("y", 0.0), 3)],
                    "outcome": lao.get("result"),
                    "outcome_type": (lao.get("action_executed") or {}).get("action_type"),
                })
            if tick >= hard_cap:
                result["note"] = f"stopped at hard cap {hard_cap}"
                break
        wall = time.monotonic() - wall_start
        score = bridge.terminal_data
        if score is None:
            for _ in range(20):
                score = bridge.request_final_score()
                if score is not None:
                    break
                try:
                    bridge.request_advance_ticks(1)
                except Exception:
                    pass
                time.sleep(0.05)
        result.update({
            "outcome": (score or {}).get("outcome"),
            "survival_ticks": (score or {}).get("survival_ticks"),
            "last_observed_tick": last_tick,
            "last_observed_integrity": last_integrity,
            "integrity_zero_first_observed_tick": integrity_zero_tick,
            "buffer_zero_first_observed_tick": first_zero,
            "not_operational_first_observed_tick": first_not_operational,
            "wall_seconds": round(wall, 2),
        })
        if result.get("survival_ticks") is not None and max_ticks:
            result["survival_fraction"] = float(result["survival_ticks"]) / float(max_ticks)
        if probe_move is not None:
            result["probe_move_target"] = list(probe_move)
            result["probe_trace"] = probe_trace
    finally:
        bridge.close()
        sim.stop()
    with open(out_path, "w") as fh:
        json.dump(result, fh, indent=2)
    print(json.dumps({k: v for k, v in result.items() if k != "probe_trace"}, indent=2))
    print("RESULT_JSON: " + json.dumps(result, sort_keys=True))
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--probe-move", type=float, nargs=2, default=None)
    ap.add_argument("--probe-ticks", type=int, default=400)
    a = ap.parse_args()
    run(a.config, a.seed, a.out, a.probe_move, a.probe_ticks)
