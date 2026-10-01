"""Stable text and JSON projections of one filtered seat observation.

The input is a Transition from the local Python API. This module never reads
spectator state, episode info, another seat, or the authoritative score.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass

from openreward.python_api import Transition

PROJECTION_VERSION = 1

# Top-level Observation fields from thaw-protocol/src/wire.rs. Unknown fields
# fail closed so a future privileged field cannot pass through by accident.
_SEAT_FIELDS = frozenset({
    "tick", "sim_time", "self_state", "last_action_outcome", "available_actions",
    "visible_agents", "visible_zones", "visible_routes", "visible_resources",
    "visible_fauna", "visible_structures", "base_status", "messages", "events",
    "message_receipts", "station_log", "quarantined_until", "team_markers",
    "shared_routes",
})


@dataclass(frozen=True)
class SeatProjections:
    seat: int
    tick: int
    text: str
    structured_json: str


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def _visible_ids(observation: dict, key: str, id_key: str) -> str:
    values = observation.get(key, [])
    return ", ".join(str(value[id_key]) for value in values) or "none"


def project_seat(state: Transition, seat: int) -> SeatProjections:
    """Render two views of exactly one seat's post-tick filtered state."""
    if isinstance(seat, bool) or not isinstance(seat, int) or seat not in state.observations:
        raise ValueError("seat is absent from this transition")
    observation = copy.deepcopy(state.observations[seat])
    if not isinstance(observation, dict) or "tick" not in observation:
        raise ValueError("seat observation must be a wire observation object")
    if set(observation) - _SEAT_FIELDS:
        raise ValueError("seat observation has unknown top-level fields")
    if observation["tick"] != state.tick:
        raise ValueError("seat observation tick does not match transition")
    self_state = observation.get("self_state")
    if self_state is None:
        self_line = "Self: unavailable"
    else:
        self_line = (f"Self: zone {self_state['current_zone']}, "
                     f"energy {self_state['energy']}")
    lines = [
        f"Tick {state.tick} | Seat {seat}",
        self_line,
        f"Visible zones: {_visible_ids(observation, 'visible_zones', 'zone_id')}",
        f"Visible routes: {_visible_ids(observation, 'visible_routes', 'route_id')}",
        f"Visible resources: {_visible_ids(observation, 'visible_resources', 'node_id')}",
        f"Messages: {len(observation.get('messages', []))}",
    ]
    if observation.get("shared_routes"):
        lines.append("Shared routes: " + ", ".join(
            str(entry["route"]["route_id"]) for entry in observation["shared_routes"]))
    structured = {"projection_version": PROJECTION_VERSION, "seat": seat,
                  "tick": state.tick, "observation": observation}
    return SeatProjections(seat=seat, tick=state.tick,
                           text="\n".join(lines) + "\n",
                           structured_json=_canonical(structured) + "\n")
