#!/usr/bin/env python3
"""Record one short episode that shows the world states the viewer draws.

No committed recording had weather, pollution, a temporary flood, a damaged
and repaired structure and a corrupted, quarantined scientist. This writes a
temporary config from `episodes/route_storm_dev.toml` (the seven-zone review
map) with those events scheduled, drives three scientists with a fixed
script that reacts only to their own observations, and records the spectator
stream. Free: no model calls.

Timeline (ticks):
    25..800    route storm on the route to zone 1 (from the base config)
    120..760   cold snap over zone 3 and its route (drain, slow travel)
    150        scientist 2 is corrupted (mimic 250 ticks, sabotage 250)
    ~170..230  scientist 0 mines the zone 2 vent: pollution source, which
               spreads to the neighboring zones
    420..820   flood over zone 5 and the route to it, then it recedes
    ~600       scientist 0 builds a comm relay beside the zone 2 vent
    ~680       scientist 1 files a quarantine on scientist 2
    700        quake: structures in zone 2 lose 60% health
    ~820       scientist 0 repairs the relay
    900        cleanup event lowers pollution in zones 0, 1 and 2
    ~1000      the station's thermal buffer runs dry

Usage (from the repository root, with a built sim):
    THAW_SIM_BINARY=target/release/thaw-sim \\
        .venv/bin/python tools/viewer/worldstate_demo.py --out WORK/worldstate.thawrec
"""

from __future__ import annotations

import argparse
import os
import shlex
import socket
import sys
import threading
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (ROOT, HERE):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import record_spectator  # noqa: E402

LAST_TICK = 1240
BASE = "route_storm_dev"

EXTRA = """
[weather]
[[weather.events]]
start_tick = 120
end_tick = 760
zone_id = 3
route_ids = [3]
travel_speed_multiplier = 0.5
energy_drain_per_tick = 0.02
comm_range_multiplier = 0.5

[[disasters]]
id = 0
[disasters.trigger]
type = "at_tick"
tick = 420
[disasters.effect]
type = "flood"
zones = [5]
routes = [5]
temporary = true
duration_ticks = 400

[[disasters]]
id = 1
[disasters.trigger]
type = "at_tick"
tick = 700
[disasters.effect]
type = "structure_damage"
zones = [2]
damage_fraction = 0.6

[[disasters]]
id = 2
[disasters.trigger]
type = "at_tick"
tick = 900
[disasters.effect]
type = "pollution_cleanup"
zones = [0, 1, 2]
amount = 0.6

[[corruption.schedule]]
agent = 2
tick = 150

[corruption.program]
mimic_ticks = 250
sabotage_ticks = 250

[corruption.quarantine]
file_ticks = 20
duration_ticks = 240
"""


def config_text() -> str:
    text = (ROOT / "episodes" / f"{BASE}.toml").read_text()

    def swap(old: str, new: str) -> None:
        nonlocal text
        if text.count(old) != 1:
            raise SystemExit(f"{BASE}.toml: expected one {old!r}")
        text = text.replace(old, new)

    swap("max_ticks = 1200", f"max_ticks = {LAST_TICK + 60}")
    swap("\ncount = 2\n", "\ncount = 3\n")
    # The thermal buffer runs dry near tick 1000, so the last stretch shows
    # a station with its heat down.
    swap("[outpost.thermal]\ninitial_buffer = 20.0", "[outpost.thermal]\ninitial_buffer = 5.0")
    swap(
        "[params]\n",
        "[params]\nextraction_pollution_per_gather = 0.3\n"
        "extraction_pollution_spread_per_tick = 0.0015\n",
    )
    return text + EXTRA


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def move(x: float, y: float) -> dict:
    return {"Move": {"target": {"x": x, "y": y}}}


def busy(obs: dict) -> bool:
    """Travelling, or inside a multi-tick action."""
    me = obs.get("self_state") or {}
    if (me.get("location") or {}).get("kind") == "on_route":
        return True
    outcome = obs.get("last_action_outcome") or {}
    kind = (outcome.get("action_executed") or {}).get("action_type")
    return outcome.get("result") in ("started", "pending") and kind in (
        "gather", "process", "build", "repair", "repel", "quarantine")


def zone_of(obs: dict) -> int:
    return int((obs.get("self_state") or {}).get("current_zone", -1))


def gather_in_zone(obs: dict, kind: str):
    zone = zone_of(obs)
    for node in (obs.get("available_actions") or {}).get("can_gather") or []:
        if node.get("resource_type") == kind and node.get("zone_id", zone) == zone:
            return {"Gather": {"resource_node": node["node_id"]}}
    return None


def miner(zones: dict):
    """Scientist 0: mine the zone 2 vent, build a relay there, repair it."""
    obs = yield None
    obs = yield move(*zones[2])
    done = 0
    while done < 3:
        action = gather_in_zone(obs, "GeothermalOre")
        if action is None:
            obs = yield None
            continue
        obs = yield action
        done += 1
    obs = yield move(*zones[0])
    while zone_of(obs) != 0:
        obs = yield None
    for _ in range(2):
        offers = (obs.get("available_actions") or {}).get("can_process") or []
        if offers and offers[0].get("processable_inventory_slots"):
            obs = yield {"Process": {
                "input_slot": offers[0]["processable_inventory_slots"][0],
                "station": offers[0]["station_id"], "building_material": True}}
    # The relay goes up beside the vent, clear of the station's own kit.
    obs = yield move(*zones[2])
    while zone_of(obs) != 2:
        obs = yield None
    built = False
    while not built:
        build = (obs.get("available_actions") or {}).get("can_build") or {}
        row = next((r for r in build.get("buildable") or []
                    if r["structure_type"] == "CommRelay" and r.get("can_afford")), None)
        if row is None or obs["tick"] > 690:
            obs = yield None
            if obs["tick"] > 690:
                break
            continue
        me = obs["self_state"]["position"]
        position = build.get("position") or {"x": me["x"] + 6.0, "y": me["y"] + 4.0}
        obs = yield {"Build": {"structure_type": "CommRelay", "position": position}}
        built = True
    while obs["tick"] < 820:
        obs = yield None
    while True:
        repairs = (obs.get("available_actions") or {}).get("can_repair") or []
        obs = yield ({"Repair": {"target": repairs[0]["structure_id"]}} if repairs else None)


def surveyor(zones: dict):
    """Scientist 1: into the cold snap, back, then file the quarantine."""
    obs = yield None
    obs = yield move(*zones[3])
    for _ in range(2):
        while zone_of(obs) != 3:
            obs = yield None
        action = gather_in_zone(obs, "CryoCrystal")
        obs = yield action
    obs = yield move(*zones[0])
    while obs["tick"] < 600 or zone_of(obs) != 0:
        obs = yield None
    obs = yield {"Quarantine": {"target": 2}}
    while True:
        obs = yield None


def biologist(zones: dict):
    """Scientist 2: a sample from zone 5 before the flood, then home."""
    obs = yield None
    obs = yield move(*zones[5])
    while zone_of(obs) != 5:
        obs = yield None
    obs = yield gather_in_zone(obs, "XenofloraSample")
    obs = yield move(*zones[0])
    while True:
        obs = yield None


def observations(env, count: int) -> dict:
    for _ in range(5000):
        obs = {a: env.bridge.get_latest_observation(a) for a in range(count)}
        if all(o is not None for o in obs.values()):
            ticks = {int(o.get("tick", 0)) for o in obs.values()}
            if len(ticks) == 1:
                return obs
        time.sleep(0.001)
    raise RuntimeError("no observation")


def step(env, count: int, tick: int) -> dict:
    env.bridge.request_advance_ticks(1)
    for _ in range(40000):
        obs = observations(env, count)
        if int(obs[0]["tick"]) > tick:
            return obs
        time.sleep(0.0005)
    raise RuntimeError(f"the sim did not advance past tick {tick}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    out = args.out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    name = f"zz_test_worldstate_{uuid.uuid4().hex[:8]}"
    config = ROOT / "episodes" / f"{name}.toml"
    config.write_text(config_text())
    port = free_port()
    stop = threading.Event()
    result: dict = {}

    def run_recorder():
        result["rec"] = record_spectator.record(
            f"tcp://127.0.0.1:{port}", out, idle_timeout=30.0, max_seconds=None, stop=stop)

    os.environ["THAW_SIM_EXTRA_ARGS"] = shlex.join([
        "--zmq-spectate", f"tcp://127.0.0.1:{port}", "--spectate-every", "1",
        "--spectate-name", "worldstate_demo"])
    thread = threading.Thread(target=run_recorder, daemon=True)
    thread.start()
    time.sleep(0.5)
    from openreward.server import ThawEnvironment

    env = ThawEnvironment(task_spec={"config": name, "tick_rate": 60, "realtime": False,
                                     "seed": 42, "synchronous": True})
    try:
        env.setup()
        zones = {}
        for z in env.episode_info["zones"]:
            pos = z.get("position") or {"x": z["x"], "y": z["y"]}
            zones[int(z["zone_id"])] = (float(pos["x"]), float(pos["y"]))
        programs = [miner(zones), surveyor(zones), biologist(zones)]
        for program in programs:
            next(program)
        count = len(programs)
        obs = step(env, count, 0)
        tick = int(obs[0]["tick"])
        while tick < LAST_TICK:
            for agent, program in enumerate(programs):
                if busy(obs[agent]):
                    continue
                action = program.send(obs[agent])
                if action is not None:
                    if args.verbose:
                        print(tick, agent, action)
                    env.bridge.send_action(agent, action)
            obs = step(env, count, tick)
            tick = int(obs[0]["tick"])
    finally:
        env.teardown()
        stop.set()
        thread.join(timeout=40)
        config.unlink(missing_ok=True)
    frames = result["rec"].frames if result.get("rec") else 0
    print(f"{out}: {frames} frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
