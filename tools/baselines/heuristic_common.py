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


LANES = ("thermal", "power", "biofilter")

# Lane-ranking rules for the heuristic family. "ratio" is the historical
# v1 rule (lowest buffer / buffer_max first). "runway" is the rulebook and
# LLM-prompt rule (shortest buffer / drain_rate first), which serves the
# lane that empties soonest rather than the one that is fractionally
# lowest. The sim multiplies every lane's drain_rate by the same
# thaw-progress scalar each tick, so ranking by the configured base rate
# orders lanes identically to ranking by the live per-tick drain.
PRIORITY_RULES = ("ratio", "runway")


def runway_ticks(sub, drain_rate):
    """Ticks until the lane's buffer reaches 0 at its base drain rate."""
    try:
        rate = float(drain_rate)
    except (TypeError, ValueError):
        rate = 0.0
    if rate <= 0.0:
        return float("inf")
    return sub.get("buffer", 0) / rate


def validate_drain_rates(drain_rates, lanes=LANES):
    """Return {lane: float drain_rate} for every lane in `lanes`, or raise.

    Runway ranking is undefined without a positive drain rate for each
    lane, so a missing or non-positive rate is a hard error rather than a
    silent fallback to the ratio rule."""
    if not isinstance(drain_rates, dict):
        raise ValueError("runway priority needs a {lane: drain_rate} dict")
    resolved = {}
    for lane in lanes:
        try:
            rate = float(drain_rates[lane])
        except (KeyError, TypeError, ValueError):
            raise ValueError(
                f"runway priority: no drain_rate for lane {lane!r}"
            ) from None
        if rate <= 0.0:
            raise ValueError(
                f"runway priority: drain_rate for lane {lane!r} must be "
                f"positive, got {rate}"
            )
        resolved[lane] = rate
    return resolved


def lane_scores(bs, lanes=LANES, priority="ratio", drain_rates=None):
    """Score each lane so that the lowest score is the most critical."""
    if priority == "ratio":
        return {s: buf_ratio(bs.get(s, {})) for s in lanes}
    if priority == "runway":
        rates = validate_drain_rates(drain_rates, lanes)
        return {s: runway_ticks(bs.get(s, {}), rates[s]) for s in lanes}
    raise ValueError(
        f"unknown priority rule {priority!r}; expected one of {PRIORITY_RULES}"
    )


def most_critical(bs, priority="ratio", drain_rates=None):
    """The most-critical lane across all three subsystems.

    Ties resolve in LANES order (thermal, power, biofilter), matching the
    historical v1 behaviour of dict-order min()."""
    scores = lane_scores(bs, LANES, priority, drain_rates)
    return min(scores, key=scores.get)


def lanes_for_agent(agent_id, n_agents=2):
    """Static division of labor for heuristic-v2 (phase 3 R2, #219).

    v1 has every scientist compute the same single critical lane and converge
    on the same node, duplicating work. v2 partitions the lanes so the
    scientists target DIFFERENT lanes and never duplicate. With 2 scientists
    and 3 lanes it dedicates the last scientist to the power lane (the binding,
    highest-throughput lane, and geographically the separate cluster) and gives
    the other scientist thermal+biofilter (the co-located cluster). This is a
    disjoint partition: the two never target the same lane at once. Falls back
    to a round-robin partition for other agent counts, and to all lanes for a
    single agent."""
    if n_agents <= 1:
        return LANES
    if n_agents == 2:
        return ("power",) if agent_id % 2 == 1 else ("thermal", "biofilter")
    assigned = tuple(
        lane for i, lane in enumerate(LANES)
        if i % n_agents == agent_id % n_agents
    )
    return assigned or ("power",)


def most_critical_among(bs, lanes, priority="ratio", drain_rates=None):
    """The most-critical lane among a scientist's assigned subset, under
    the same ranking rule as most_critical. Empty subset falls back to the
    global most-critical."""
    lanes = tuple(lanes) or LANES
    scores = lane_scores(bs, lanes, priority, drain_rates)
    return min(scores, key=scores.get)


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
