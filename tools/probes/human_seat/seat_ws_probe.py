"""Probe 1 of docs/reboot/human_seat_design.md: a WebSocket seat route to the
sim's action socket, with no change to the sim or its control protocol.

Starts the sim in manual-step mode on fog_r60_1x, registers the team through
the Python ZMQ bridge (as the runner does), then runs the Rust seat probe
(seat_ws_probe/), which accepts three WebSocket clients and relays the one
legitimate Move for seat 0 to the sim's PULL action socket. The driver then
advances the clock and checks that scientist 0 moved.

It also prints the sim's action count against the runner's, which shows
why a direct seat relay cannot be used while the runner owns the clock: the
#292 guard (AdvanceTicks.actions_sent) counts messages from every sender.

Run from the repository root:
  (cd tools/probes/human_seat/seat_ws_probe && cargo build --offline)
  THAW_SIM_BINARY=target/debug/thaw-sim PYTHONPATH=. \
      .venv/bin/python tools/probes/human_seat/seat_ws_probe.py
"""

from __future__ import annotations

import math
import os
import subprocess
import sys
import time

sys.path.insert(0, os.getcwd())

from openreward.sim_manager import SimManager  # noqa: E402
from openreward.zmq_bridge import ZmqBridge  # noqa: E402

PROBE = os.environ.get(
    "SEAT_WS_PROBE", os.path.join("target", "debug", "seat_ws_probe")
)


def wait_obs(bridge, agent_id, tick, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        obs = bridge.get_latest_observation(agent_id)
        if obs and int(obs.get("tick", -1)) >= tick:
            return obs
        time.sleep(0.01)
    raise RuntimeError(f"no observation for agent {agent_id} at tick {tick}")


def pos(obs):
    p = obs["self_state"]["position"]
    return float(p["x"]), float(p["y"])


def main():
    sim = SimManager("fog_r60_1x", realtime=False, synchronous=True, seed=1)
    sim.start()
    bridge = ZmqBridge(sim.ports)
    try:
        bridge.register_all(sim.agent_count)
        info = bridge.request_info()
        episode = info.get("episode", info)
        resp = bridge.request_advance_ticks(1)
        tick = int(resp.get("tick", 1))
        obs0 = wait_obs(bridge, 0, tick)
        start = pos(obs0)
        here = int(obs0["self_state"]["current_zone"])
        zones = [z for z in episode["zones"] if int(z["zone_id"]) != here]
        target = zones[0]
        tx, ty = float(target["position"]["x"]), float(target["position"]["y"])
        print(f"tick {tick}: scientist 0 at {start} in zone {here}; "
              f"seat will move it to zone {target['zone_id']} at ({tx}, {ty})")
        print(f"runner actions_sent before the relay: {bridge.actions_sent}")

        act = f"tcp://127.0.0.1:{sim.ports['act']}"
        out = subprocess.run(
            [PROBE, act, "0", "s3cret", str(tx), str(ty)],
            capture_output=True, text=True, timeout=30,
        )
        print("---- seat_ws_probe ----")
        print(out.stdout.rstrip())
        if out.returncode != 0:
            print(out.stderr)
            raise SystemExit("seat probe failed")
        print("-----------------------")

        # The runner has sent nothing, so actions_sent is 0 and the sim does
        # not wait; the relayed message is already in the socket (the probe
        # waited for its reply), and consume_actions reads it on this tick.
        resp = bridge.request_advance_ticks(1)
        print(f"advance(1) with runner actions_sent={bridge.actions_sent}: "
              f"sim reply {resp}")
        tick = int(resp.get("tick", tick + 1))
        obs0 = wait_obs(bridge, 0, tick)
        outcome = obs0.get("last_action_outcome") or {}
        print(f"tick {tick}: last_action_outcome {outcome}")
        resp = bridge.request_advance_ticks(60)
        tick = int(resp.get("tick", tick + 60))
        obs0 = wait_obs(bridge, 0, tick)
        end = pos(obs0)
        moved = math.dist(start, end)
        print(f"tick {tick}: scientist 0 at {end}, moved {moved:.2f} units "
              f"toward ({tx}, {ty}); location {obs0['self_state']['location']}")
        # The #292 guard counts every sender: now the runner sends one action
        # of its own and asks the sim to wait for actions_sent = 1. The sim
        # has already received 1 (the seat's), so it need not wait for the
        # runner's, which is exactly the race the guard exists to close.
        bridge.send_action(1, "Noop")
        resp = bridge.request_advance_ticks(1)
        print(f"runner sent 1 action; advance(1) with actions_sent="
              f"{bridge.actions_sent}: sim reply {resp}")
        print("sim counts every sender: received includes the seat relay, "
              "so actions_sent=1 was already satisfied before the runner's "
              "own message had to arrive")
        verdict = "PASS" if moved > 1.0 else "FAIL"
        print(f"VERDICT: {verdict} (seat relay moved scientist 0 with no sim "
              f"or control-protocol change)")
    finally:
        bridge.close()
        sim.stop()


if __name__ == "__main__":
    main()
