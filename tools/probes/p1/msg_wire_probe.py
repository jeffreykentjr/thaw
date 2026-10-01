#!/usr/bin/env python3
"""P1 design probe: the wire path of Action::SendMessage on the current sim.

Throwaway. Agent 0 starts a move to zone 3, sends a ResourceSighting 41 ticks
in, and the probe prints agent 0's location, outcome and budget and both
agents' received messages at the send tick and after it. Then agent 1 sends
eight messages in one tick. Output for econ_m133_b50_1x is in
docs/reboot/p1_probes/msg_wire_probe.txt.

  THAW_SIM_BINARY=target/release/thaw-sim \
    .venv/bin/python tools/probes/p1/msg_wire_probe.py econ_m133_b50_1x
"""
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from openreward.server import ThawEnvironment  # noqa: E402

env = ThawEnvironment(task_spec={"config": sys.argv[1], "tick_rate": 60, "realtime": False,
                                 "seed": 1, "synchronous": True})
env.setup()
b = env.bridge


def adv(n=1):
    before = max(o.get("tick", 0) for o in b.get_all_latest().values())
    b.request_advance_ticks(n)
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        obs = b.get_all_latest()
        if all(o.get("tick", 0) >= before + n for o in obs.values()):
            return obs
        time.sleep(0.005)
    return b.get_all_latest()


def show(tag, obs):
    o0, o1 = obs[0], obs[1]
    s0 = o0["self_state"]
    print(json.dumps({
        "tag": tag, "tick": o0["tick"], "a0_loc": s0["location"], "a0_pos": s0["position"],
        "a0_outcome": {k: o0["last_action_outcome"][k] for k in ("action_executed", "result", "detail")}
        if o0.get("last_action_outcome") else None,
        "a0_bw": s0["bandwidth_remaining"], "a0_msgs": o0["messages"],
        "a1_msgs": o1["messages"],
        "a0_can_send": o0["available_actions"].get("can_send_message"),
    }))


zones = {z["zone_id"]: z["position"] for z in env.episode_info["zones"]}
target = zones[3]
b.send_action(0, {"Move": {"target": target}})
obs = adv(1)
show("after move dispatch", obs)
obs = adv(40)
show("mid-route", obs)
msg = {"SendMessage": {"message": {"sender": 0, "tick": 0, "payload": {
    "ResourceSighting": {"position": target, "resource_type": "CryoCrystal", "quantity": 40.0}}},
    "target": "Broadcast"}}
b.send_action(0, msg)
obs = adv(1)
show("tick of send", obs)
obs = adv(1)
show("one tick later", obs)
obs = adv(40)
show("40 ticks later", obs)
# Flood: 8 messages in one tick against a budget of 10
for _ in range(8):
    b.send_action(1, msg)
obs = adv(1)
show("agent1 sent 8 in one tick", obs)
env.close() if hasattr(env, "close") else None
