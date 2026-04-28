"""Shared utilities for heuristic-family baseline agents.

Resource chain constants, distance/inventory helpers, and graph-topology
zone lookup. Messaging helpers were removed when the heuristic dropped
inter-agent comms (the OR tool surface no longer exposes send_message).
"""

import math


# Resource chain: subsystem -> processed good -> raw resource
SUBSYSTEM_TO_GOOD = {
    "thermal": "HeatCell",
    "power": "FuelRod",
    "biofilter": "FilterCompound",
}
GOOD_TO_RAW = {
    "HeatCell": "GeothermalOre",
    "FuelRod": "CryoCrystal",
    "FilterCompound": "XenofloraSample",
}
SUBSYSTEM_TO_RAW = {s: GOOD_TO_RAW[g] for s, g in SUBSYSTEM_TO_GOOD.items()}
RAW_TYPES = set(GOOD_TO_RAW.values())
GOOD_TYPES = set(GOOD_TO_RAW.keys())

THREAT_AVOIDANCE_RADIUS = 100


def dist(ax, ay, bx, by):
    return math.sqrt((ax - bx) ** 2 + (ay - by) ** 2)


def buf_ratio(sub):
    bmax = sub.get("buffer_max", 0)
    return sub.get("buffer", 0) / bmax if bmax > 0 else 1.0


def most_critical(bs):
    ratios = {s: buf_ratio(bs.get(s, {})) for s in ("thermal", "power", "biofilter")}
    return min(ratios, key=ratios.get)


def inv_items(obs):
    """Return list of (slot_index, item_type, quantity)."""
    ss = obs.get("self_state") or {}
    return [
        (s["slot_index"], s.get("item_type"), s.get("quantity", 0))
        for s in ss.get("inventory", [])
        if s.get("item_type") is not None
    ]


def has_empty_slot(obs):
    ss = obs.get("self_state") or {}
    for s in ss.get("inventory", []):
        if s.get("item_type") is None:
            return True
    return False


# --------------------------------------------------------------------
# Messaging stubs.
#
# heuristic_agent dropped inter-agent comms when openreward.server's
# send_message tool surface was removed. oracle_agent and
# roundrobin_agent still import these names; keep them as harmless
# stubs (process_messages returns empty signals, maybe_send_message
# always reports "didn't send") so those baselines still load. Both
# baselines have other route-refactor breakage to fix separately
# before they can run end-to-end.
# --------------------------------------------------------------------
def process_messages(obs):
    """No-op: messaging is disabled in the heuristic family."""
    return {"threat_positions": [], "resource_tips": []}


def maybe_send_message(agent_id, obs, env, sent_tracker):
    """No-op: messaging is disabled in the heuristic family."""
    return False


def nearest_zone_id(x, y, zones_by_id):
    """Find the zone whose center is closest to (x, y).

    Used to convert resource-position observations (which sit at a zone
    center under the point-zones model) to a zone_id for the new
    target_zone Move API.
    """
    best_id = None
    best_d = float("inf")
    for zid, zpos in zones_by_id.items():
        d = (zpos["x"] - x) ** 2 + (zpos["y"] - y) ** 2
        if d < best_d:
            best_d = d
            best_id = zid
    return best_id
