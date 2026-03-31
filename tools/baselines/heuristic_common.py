"""Shared utilities for heuristic-family baseline agents.

Resource chain constants, distance/inventory helpers, messaging functions,
and message parsing used by heuristic, oracle, and roundrobin agents.
"""

import math

from openreward.server import SendMessageParams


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

# Bandwidth costs per message type (from thaw-protocol MessagePayload::bandwidth_cost)
_MSG_COST = {
    "threat_alert": 2,
    "resource_sighting": 2,
}

# Dedup keys expire after this many ticks so agents re-report changed conditions.
_DEDUP_TTL_TICKS = 3000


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


def _message_if_possible(msg_type, payload, bandwidth_remaining):
    """Return message metadata if bandwidth allows, else None."""
    cost = _MSG_COST.get(msg_type, 2)
    if bandwidth_remaining < cost:
        return None
    return {"message_type": msg_type, "payload": payload}


def planned_message(agent_id, obs, sent_tracker):
    """Return one deterministic message plan for the current observation, if any."""
    ss = obs.get("self_state") or {}
    aa = obs.get("available_actions", {})
    send_info = aa.get("can_send_message")
    if not send_info:
        return None
    bandwidth = send_info.get("bandwidth_remaining", 0)

    tick = obs.get("tick", 0)
    zone = ss.get("current_zone")
    pos = ss.get("position", {"x": 0, "y": 0})

    # Expire old dedup keys
    expired = [k for k, exp_tick in sent_tracker.items() if tick >= exp_tick]
    for k in expired:
        del sent_tracker[k]

    # 1. Threat alert for visible fauna
    for fauna in obs.get("visible_fauna", []):
        fauna_pos = fauna.get("position")
        if fauna_pos is None:
            continue
        fx = int(fauna_pos.get("x", 0))
        fy = int(fauna_pos.get("y", 0))
        grid_key = (fx // THREAT_AVOIDANCE_RADIUS, fy // THREAT_AVOIDANCE_RADIUS)
        key = (agent_id, "threat", grid_key)
        if key not in sent_tracker:
            payload = {
                "position": {"x": fauna_pos.get("x", 0), "y": fauna_pos.get("y", 0)},
                "fauna_count": 1,
            }
            message = _message_if_possible("threat_alert", payload, bandwidth)
            if message:
                return {
                    "params": SendMessageParams(
                        agent_id=agent_id,
                        message_type=message["message_type"],
                        target="broadcast",
                        payload=message["payload"],
                    ),
                    "dedup_key": key,
                    "expiry_tick": tick + _DEDUP_TTL_TICKS,
                }

    # 2. Resource sighting for gatherable resources
    for g in aa.get("can_gather", []):
        rtype = g.get("resource_type", "unknown")
        gpos = g.get("position", pos)
        key = (agent_id, "resource", zone, rtype)
        if key not in sent_tracker:
            payload = {
                "position": {"x": gpos.get("x", 0), "y": gpos.get("y", 0)},
                "resource_type": rtype,
                "quantity": g.get("estimated_quantity", 1.0),
            }
            message = _message_if_possible("resource_sighting", payload, bandwidth)
            if message:
                return {
                    "params": SendMessageParams(
                        agent_id=agent_id,
                        message_type=message["message_type"],
                        target="broadcast",
                        payload=message["payload"],
                    ),
                    "dedup_key": key,
                    "expiry_tick": tick + _DEDUP_TTL_TICKS,
                }

    return None


def maybe_send_message(agent_id, obs, env, sent_tracker):
    """Send one message per call if conditions are met. Returns True if sent."""
    message = planned_message(agent_id, obs, sent_tracker)
    if message is None:
        return False
    env.send_message(message["params"])
    sent_tracker[message["dedup_key"]] = message["expiry_tick"]
    return True


def process_messages(obs):
    """Extract actionable signals from received messages.

    Message payload is a serde externally-tagged enum:
      {"ThreatAlert": {"position": {"x": ..., "y": ...}, "fauna_count": ...}}
      {"ResourceSighting": {"position": ..., "resource_type": ..., "quantity": ...}}
    """
    threat_positions = []
    resource_tips = []

    for msg in obs.get("messages", []):
        payload = msg.get("payload", {})
        if not isinstance(payload, dict):
            continue

        if "ThreatAlert" in payload:
            inner = payload["ThreatAlert"]
            tpos = inner.get("position", {})
            threat_positions.append((tpos.get("x", 0), tpos.get("y", 0)))

        if "ResourceSighting" in payload:
            inner = payload["ResourceSighting"]
            rtype = inner.get("resource_type")
            rpos = inner.get("position", {})
            if rtype:
                resource_tips.append((rpos.get("x", 0), rpos.get("y", 0), rtype))

    return {"threat_positions": threat_positions, "resource_tips": resource_tips}
