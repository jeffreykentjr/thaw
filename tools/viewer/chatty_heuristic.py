#!/usr/bin/env python3
"""The scripted heuristic, plus a team message at the start of every trip.

A demo controller for the spectator viewer, not a baseline: the heuristic
never sends messages, so a viewer fed by it has none to show. This wrapper
runs tools/baselines/heuristic_agent.py unchanged except for one thing:
when a scientist sets off for a new zone, it first spends one tick
broadcasting a PositionReport ("heading to Ember Flats"), then moves.

    tools/viewer/chatty_heuristic.py --config test_viewer_fauna --seed 42 \\
        --synchronous --no-realtime --action-interval-ticks 1

Takes the heuristic's own arguments. Zone names come from the episode
config when it has them (the optional `name` on each zone).
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEURISTIC = ROOT / "tools" / "baselines" / "heuristic_agent.py"
MAIN_GUARD = 'if __name__ == "__main__":'


def zone_names(config_name: str) -> dict[int, str]:
    """Zone id -> display name from episodes/<config>.toml, if named."""
    try:
        import toml
    except ImportError:
        return {}
    for path in (
        ROOT / "episodes" / f"{config_name}.toml",
        ROOT / "episodes" / "demand" / f"{config_name}.toml",
    ):
        if path.is_file():
            zones = toml.load(path).get("map", {}).get("zones", [])
            return {int(z["zone_id"]): z["name"] for z in zones if z.get("name")}
    return {}


class Chatter:
    """Turns the first move of each trip into a one-tick announcement."""

    def __init__(self, names: dict[int, str]):
        self.names = names
        self.heading: dict[int, int] = {}
        self.pending: dict[int, dict] = {}

    def label(self, zone: int) -> str:
        return self.names.get(zone, f"zone {zone}")

    def wrap_pick(self, pick_action):
        def pick(obs, agent_id, outpost_zone_id, zones_by_id):
            name, params = pick_action(obs, agent_id, outpost_zone_id, zones_by_id)
            target = getattr(params, "target_zone", None)
            if name != "move_to" or target is None:
                return name, params
            if self.heading.get(agent_id) == target:
                return name, params
            self.heading[agent_id] = target
            verb = "returning to" if target == outpost_zone_id else "heading to"
            ss = obs.get("self_state") or {}
            pos = ss.get("position") or {"x": 0.0, "y": 0.0}
            self.pending[agent_id] = {
                "sender": agent_id,
                "tick": int(obs.get("tick", 0)),
                "payload": {
                    "PositionReport": {
                        "position": {"x": float(pos["x"]), "y": float(pos["y"])},
                        "current_action": f"{verb} {self.label(target)}",
                    }
                },
            }
            # A noop this tick carries the message; the move goes next tick.
            return "noop", None

        return pick

    def wrap_send(self, send_action):
        def send(bridge, agent_id, action):
            message = self.pending.pop(agent_id, None)
            if action == "Noop" and message is not None:
                action = {"SendMessage": {"message": message, "target": "Broadcast"}}
            return send_action(bridge, agent_id, action)

        return send


def main() -> None:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(HEURISTIC.parent))
    spec = importlib.util.spec_from_file_location("heuristic_agent", HEURISTIC)
    module = importlib.util.module_from_spec(spec)
    sys.modules["heuristic_agent"] = module
    spec.loader.exec_module(module)

    from openreward.zmq_bridge import ZmqBridge

    config = "baseline"
    if "--config" in sys.argv:
        config = sys.argv[sys.argv.index("--config") + 1]
    chatter = Chatter(zone_names(config))
    module.pick_action = chatter.wrap_pick(module.pick_action)
    ZmqBridge.send_action = chatter.wrap_send(ZmqBridge.send_action)

    # Run the heuristic's own command-line entry point in its namespace, so
    # it sees the wrapped pick_action.
    source = HEURISTIC.read_text()
    entry = source[source.index(MAIN_GUARD):].replace(MAIN_GUARD, "if True:", 1)
    sys.argv[0] = str(HEURISTIC)
    exec(compile(entry, str(HEURISTIC), "exec"), module.__dict__)


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
