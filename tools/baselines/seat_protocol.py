"""The seat protocol on the Python side (docs/reboot/human_seat_design.md,
section 6.3; the Rust types are thaw-protocol/src/seat.rs).

The runner is the server: it sends hello, view, turn, result, clock, error,
end and pong, each with a seq that increases by one per message to the seat.
The client (the bridge, a headless seat bot) sends command, queue,
interrupt, settings, resume, ping and detach. Every message is a JSON object
tagged by "type".

The allowlists below are the Python copy of the Rust types, which refuse
unknown fields. test_seat_protocol.py pins them to the Rust fixtures in
thaw-protocol/tests/fixtures/seat/, so a field reaches a seat only when it is
in the Rust type, its fixture and here. The runner builds every view and
hello through filter_allowed, so a field the model's renderer gains later is
dropped until it is added in all three places.

Tree notation: a dict maps each allowed key to its subtree; LEAF is a scalar
(or null); OPAQUE is a serde_json::Value on the Rust side, passed as it is
(the sim's own outcome record of the scientist's last action, a tool's
JSON Schema, a command's arguments, the end score); a one-element list holds
the subtree of every element.
"""

from __future__ import annotations

import json

SEAT_PROTOCOL_VERSION = 3

LEAF = None
OPAQUE = "opaque"


class TaggedUnion:
    """Allowlisted object variants selected by their public `type` tag."""

    def __init__(self, variants):
        self.variants = variants

    def for_value(self, value):
        if isinstance(value, dict):
            return self.variants.get(value.get("type"))
        return None

SERVER_TYPES = ("hello", "view", "turn", "result", "clock", "error", "end", "pong")
CLIENT_TYPES = ("command", "queue", "interrupt", "settings", "resume", "ping", "detach")

# Where a turn's call came from (SeatResult.source).
CLIENT_SOURCES = ("click", "key", "composer", "bot")
RUNNER_SOURCES = ("queue", "auto", "timeout")

ERROR_CODES = (
    "stale_turn", "no_open_turn", "tool_not_offered", "queue_full",
    "not_in_this_arm", "bad_message",
)
CLOCK_STATES = (
    "your_turn", "running", "waiting_on_team", "paused_disconnected", "ended",
)

_POINT = {"x": LEAF, "y": LEAF}
_SUBSYSTEM = {
    "buffer": LEAF, "buffer_max": LEAF, "health": LEAF, "operational": LEAF,
    "status": LEAF, "offline_effect": LEAF,
}

ARM = {
    "clock": LEAF, "assigned_latency_ticks": LEAF, "latency_replay_rate": LEAF,
    "pace_tps": LEAF, "pace_adjustable": LEAF, "interrupts": LEAF,
    "queue_max": LEAF, "auto_wait_default": LEAF, "messaging": LEAF,
    "wake_on_message": LEAF, "wake_on_threat": LEAF, "fogged": LEAF,
    "reminder_s": LEAF, "timeout_s": LEAF, "abandon_s": LEAF,
}

EPISODE = {
    "zones": [{
        "zone_id": LEAF, "name": LEAF, "position": _POINT, "initial_terrain": LEAF,
    }],
    "routes": [{
        "route_id": LEAF, "zone_a": LEAF, "zone_b": LEAF, "length": LEAF,
        "initial_terrain": LEAF, "initial_traversable": LEAF,
    }],
    "outpost": {"zone_id": LEAF, "position": _POINT},
    "agent_count": LEAF,
    "max_ticks": LEAF,
    "perception_range": LEAF,
    "inventory_slots": LEAF,
    "max_energy": LEAF,
    "exposure": {"onset": LEAF, "treatment": {
        "file_ticks": LEAF, "duration_ticks": LEAF, "cure": LEAF, "blocks_work": LEAF}},
    "tech_tree": OPAQUE,
    "thaw_centers": [{"position": _POINT, "intensity": LEAF}],
    "bandwidth_budget": {"max": LEAF, "refill_per_tick": LEAF,
                         "refill_every_ticks": LEAF, "delivery_delay_ticks": LEAF,
                         "drop_chance": LEAF, "range_limit": LEAF,
                         "payload_corruption_chance": LEAF,
                         "ping_cost": LEAF, "channels": [LEAF]},
    "scenario_goal_groups": [{"any_of": LEAF, "goals": [TaggedUnion({
        "deliver_item_quantity": {"type": LEAF, "item": LEAF},
        "build_structure": {"type": LEAF, "structure": LEAF, "zone_id": LEAF},
        "complete_research": {"type": LEAF, "node_ids": [LEAF]},
        "complete_any_research": {"type": LEAF, "node_ids": [LEAF]},
        "maintain_throughput": {"type": LEAF, "min_rate": LEAF, "for_ticks": LEAF},
        "recover_from_plague": {"type": LEAF, "resource_type": LEAF, "recovery_ticks": LEAF},
        "clean_zone_pollution": {"type": LEAF, "zone_id": LEAF, "max_level": LEAF},
        "maintain_structure_health": {"type": LEAF, "structure": LEAF, "zone_id": LEAF, "min_health_fraction": LEAF},
        "survive_ticks": {"type": LEAF, "ticks": LEAF},
        "repel_leviathan": {"type": LEAF, "max_ticks": LEAF},
    })]}],
}

OBSERVATION = {
    "radio": [{"sender": LEAF, "tick": LEAF, "received_tick": LEAF, "payload": OPAQUE}],
    "controlled_scientists": [{"scientist": LEAF, "position": {"x": LEAF, "y": LEAF},
                                "zone": LEAF, "energy": LEAF, "action": LEAF,
                                "exposure": LEAF, "corruption_phase": LEAF}],
    "orders": [{"scientist": LEAF, "description": LEAF, "phase": LEAF, "started_tick": LEAF}],
    "tick": LEAF,
    "sim_time": LEAF,
    "research_unlocked": [LEAF],
    "research_revealed_effects": [{"node_id": LEAF, "effects": OPAQUE}],
    "research_chosen": [LEAF],
    "agent": {
        "position": {"x": LEAF, "y": LEAF},
        "id": LEAF, "zone": LEAF, "zone_terrain": LEAF, "zone_thaw_level": LEAF,
        "energy": LEAF, "max_energy": LEAF,
        "perception_range": LEAF,
        "location": {
            "kind": LEAF, "zone_id": LEAF, "route_id": LEAF, "progress": LEAF,
            "heading_to_zone": LEAF, "commanded_target_zone": LEAF,
        },
        "inventory": [{"slot": LEAF, "item": LEAF, "quantity": LEAF, "quality": LEAF}],
        "corruption_phase": LEAF,
        "biosphere_exposure": LEAF,
        "last_action_outcome": OPAQUE,
    },
    "available_actions": {
        "can_gather": [{
            "node_id": LEAF, "resource_type": LEAF, "estimated_quantity": LEAF,
            "estimated_quality": LEAF,
        }],
        "can_process": [OPAQUE],
        "can_deposit": [OPAQUE],
        "can_build": {
            "position": {"x": LEAF, "y": LEAF},
            "buildable": [{
                "structure_type": LEAF, "material_cost": LEAF, "material_item": LEAF,
                "can_afford": LEAF, "unlocked": LEAF, "duration_ticks": LEAF,
            }],
        },
        "can_repair": [{
            "structure_id": LEAF, "structure_type": LEAF, "material_item": LEAF,
        }],
        "can_move": LEAF,
        "can_repel": OPAQUE,
        "can_send_message": {"bandwidth_remaining": LEAF, "agents_in_comm_range": [LEAF]},
        # P4 (0.10.0): only on configs with a corruption schedule.
        "can_quarantine": OPAQUE,
        "can_set_team_marker": {"ttl_ticks": LEAF, "max_text_bytes": LEAF},
        "can_store_raw": [LEAF],
        "can_take_raw": [LEAF],
        "can_maintain": [LEAF],
        "can_publish_route": [LEAF],
        "can_give_raw": [{
            "agent_id": LEAF, "position": {"x": LEAF, "y": LEAF},
            "raw_inventory_slots": [LEAF],
        }],
        "can_interact": [{
            "interaction_id": LEAF, "name": LEAF, "description": LEAF,
            "zone_id": LEAF, "cost_item": LEAF,
            "available": LEAF, "unavailable_reason": LEAF,
        }],
    },
    "visible_structures": [{
        "structure_id": LEAF, "position": {"x": LEAF, "y": LEAF},
        "structure_type": LEAF, "health_fraction": LEAF, "operational": LEAF,
    }],
    "base": {
        "integrity": LEAF, "integrity_state": LEAF,
        "subsystems": {"thermal": _SUBSYSTEM, "power": _SUBSYSTEM, "biofilter": _SUBSYSTEM},
        "n_offline": LEAF,
        "integrity_drain_floor_when_offline_per_tick": LEAF,
        "integrity_drain_floor_is_lower_bound": LEAF,
        "processing": {"slots": LEAF, "busy": LEAF},
        "power_recovery_window": LEAF,
    },
    "team": [{
        "agent_id": LEAF, "in_view": LEAF, "zone": LEAF, "route_id": LEAF,
        "action": LEAF, "is_exhausted": LEAF, "last_seen_zone": LEAF,
        "last_seen_tick": LEAF, "energy": LEAF, "max_energy": LEAF,
        "corruption_phase": LEAF,
    }],
    "world": [{
        "zone_id": LEAF, "thaw_level": LEAF, "biosphere_activity": LEAF,
        "has_leviathan": LEAF, "noise_level": LEAF,
        "terrain": LEAF, "extraction_pollution": LEAF,
        "weather_active": LEAF, "weather_energy_drain_per_tick": LEAF,
        "resources": [{
            "node_id": LEAF, "type": LEAF, "quantity": LEAF, "quality": LEAF,
            "quantity_max": LEAF, "regen_rate": LEAF, "accessible": LEAF,
            "gathered_by": LEAF,
            "opens_at_thaw": LEAF,
            "melts_at_thaw": LEAF,
        }],
    }],
    "extraction": {
        "heat_cells": OPAQUE, "fuel_rods": OPAQUE, "filter_compound": OPAQUE,
        "ticks_until_extraction": LEAF,
    },
    "visible_routes": [{"route_id": LEAF, "traversable": LEAF, "terrain": LEAF}],
    "visible_fauna": [{
        "fauna_id": LEAF, "zone_id": LEAF, "fauna_type": LEAF, "behavior_state": LEAF,
        "position": _POINT,
        "apparent_target": LEAF, "departs_in_ticks": LEAF, "repel_points": LEAF,
        "repel_window_remaining": LEAF, "strike_ready": LEAF, "repel_threshold": LEAF,
    }],
    "events": [LEAF],
    "observed_events": [{
        "text": LEAF, "kind": LEAF, "effect": LEAF, "tick": LEAF, "zones": [LEAF],
        "fauna": {"fauna_id": LEAF, "agent": LEAF, "energy_lost": LEAF,
                  "contributors": [LEAF]},
    }],
    "known_nodes": [{
        "node_id": LEAF, "zone": LEAF, "type": LEAF, "quantity": LEAF,
        "quantity_max": LEAF, "regen_rate": LEAF, "accessible": LEAF,
        "known_at_tick": LEAF, "source": LEAF,
    }],
    "unseen_zones": [LEAF],
    # P4 (0.10.0): public, and only on configs with a corruption schedule.
    "station_log": [{
        "tick": LEAF, "agent_id": LEAF, "item": LEAF, "quantity": LEAF,
        "subsystem": LEAF, "buffer_before": LEAF, "buffer_after": LEAF,
        "buffer_max": LEAF,
    }],
    "quarantined_until": [{"agent_id": LEAF, "until_tick": LEAF}],
    "team_markers": [{
        "owner": LEAF, "zone_id": LEAF, "text": LEAF,
        "updated_tick": LEAF, "age_ticks": LEAF, "ticks_remaining": LEAF,
        "claimed_by": LEAF,
    }],
    "shared_routes": [{
        "owner": LEAF, "route": {
            "route_id": LEAF, "zone_a": LEAF, "zone_b": LEAF,
            "traversable": LEAF, "terrain": LEAF, "thaw_level": LEAF,
        },
        "updated_tick": LEAF, "age_ticks": LEAF, "ticks_remaining": LEAF,
    }],
    "raw_cache": {"slots": [{
        "slot_index": LEAF, "item_type": LEAF,
        "quantity": LEAF, "quality": LEAF,
    }]},
    # Public progress summaries copied from this scientist's filtered view.
    "scenario_item_progress": [{"item": LEAF, "delivered": LEAF, "required": LEAF}],
    "scenario_structure_progress": [{"structure": LEAF, "zone_id": LEAF, "built": LEAF}],
    "scenario_structure_health_progress": [{
        "structure": LEAF, "zone_id": LEAF, "present": LEAF, "health_fraction": LEAF, "required_fraction": LEAF,
    }],
    "scenario_pollution_progress": [{
        "zone_id": LEAF, "current_level": LEAF, "max_level": LEAF,
    }],
}

SERVER_TREES = {
    "hello": {
        "controller": {"name": LEAF, "scientists": [LEAF]},
        "type": LEAF, "seq": LEAF, "protocol": LEAF, "seat": LEAF, "session_id": LEAF,
        "arm": ARM, "episode": EPISODE,
        "teammates": [{"agent_id": LEAF, "name": LEAF, "kind": LEAF}],
        "system_prompt": LEAF,
        "tools": [{"name": LEAF, "description": LEAF, "parameters": OPAQUE}],
    },
    "view": {"type": LEAF, "seq": LEAF, "tick": LEAF, "obs": OBSERVATION},
    "turn": {
        "type": LEAF, "seq": LEAF, "turn_id": LEAF, "tick": LEAF, "reason": LEAF,
        "tools": [LEAF], "queue_len": LEAF, "reminder_in_s": LEAF,
        "timeout_in_s": LEAF, "reminded": LEAF,
    },
    "result": {
        "type": LEAF, "seq": LEAF, "turn_id": LEAF, "tool": LEAF, "arguments": OPAQUE,
        "source": LEAF, "content": LEAF, "charge_ticks": LEAF, "decided_tick": LEAF,
        "land_tick": LEAF,
    },
    "clock": {"type": LEAF, "seq": LEAF, "tick": LEAF, "state": LEAF, "pace_tps": LEAF},
    "error": {
        "type": LEAF, "seq": LEAF, "code": LEAF, "message_type": LEAF, "turn_id": LEAF,
        "text": LEAF,
    },
    "end": {
        "type": LEAF, "seq": LEAF, "outcome": LEAF, "survival_ticks": LEAF,
        "score": OPAQUE, "reveal_token": LEAF,
    },
    "pong": {"type": LEAF, "seq": LEAF, "nonce": LEAF},
}

_QUEUED = {"tool": LEAF, "arguments": OPAQUE, "source": LEAF}
CLIENT_TREES = {
    "command": {"type": LEAF, "turn_id": LEAF, "tool": LEAF, "arguments": OPAQUE, "source": LEAF},
    "queue": {"type": LEAF, "commands": [_QUEUED]},
    "interrupt": {"type": LEAF},
    "settings": {"type": LEAF, "auto_wait": LEAF, "pace_tps": LEAF},
    "resume": {"type": LEAF, "last_seq": LEAF},
    "ping": {"type": LEAF, "nonce": LEAF},
    "detach": {"type": LEAF},
}

# Keys a client message must carry (Rust fields that are not Option).
CLIENT_REQUIRED = {
    "command": ("turn_id", "tool", "arguments", "source"),
    "queue": ("commands",),
    "interrupt": (),
    "settings": (),
    "resume": ("last_seq",),
    "ping": ("nonce",),
    "detach": (),
}


# -- trees --------------------------------------------------------------------

def filter_allowed(tree, value):
    """value restricted to tree: keys outside the allowlist are dropped at
    every level. Scalars pass; an OPAQUE subtree passes whole."""
    if tree is OPAQUE:
        return value
    if isinstance(tree, TaggedUnion):
        variant = tree.for_value(value)
        return filter_allowed(variant, value) if variant is not None else None
    if isinstance(tree, dict):
        if not isinstance(value, dict):
            return value if value is None else None
        return {k: filter_allowed(tree[k], v) for k, v in value.items() if k in tree}
    if isinstance(tree, list):
        if not isinstance(value, list):
            return value if value is None else []
        return [filter_allowed(tree[0], item) for item in value]
    if isinstance(value, (dict, list)):
        # A scalar slot that received a structure: never pass it.
        return None
    return value


def violations(tree, value, path="$"):
    """Every place value leaves tree: an unknown key, or a structure where
    the tree has a scalar. Returns a list of path strings."""
    out = []
    if tree is OPAQUE or value is None:
        return out
    if isinstance(tree, TaggedUnion):
        variant = tree.for_value(value)
        if variant is None:
            return [f"{path}.type: unknown goal type"]
        return violations(variant, value, path)
    if isinstance(tree, dict):
        if not isinstance(value, dict):
            return [f"{path}: expected an object"]
        for key, item in value.items():
            if key not in tree:
                out.append(f"{path}.{key}: not allowed")
            else:
                out.extend(violations(tree[key], item, f"{path}.{key}"))
        return out
    if isinstance(tree, list):
        if not isinstance(value, list):
            return [f"{path}: expected a list"]
        for index, item in enumerate(value):
            out.extend(violations(tree[0], item, f"{path}[{index}]"))
        return out
    if isinstance(value, (dict, list)):
        return [f"{path}: expected a scalar"]
    return out


def tree_of(value, opaque_like=None):
    """The allowlist tree a fixture spells out: every key it holds, lists by
    their first element. opaque_like is a tree whose OPAQUE positions are
    kept OPAQUE (a fixture shows an example value there, not a schema)."""
    if opaque_like is OPAQUE:
        return OPAQUE
    if isinstance(opaque_like, TaggedUnion):
        variant = opaque_like.for_value(value)
        return tree_of(value, variant) if variant is not None else None
    if isinstance(value, dict):
        sub = opaque_like if isinstance(opaque_like, dict) else {}
        return {k: tree_of(v, sub.get(k)) for k, v in value.items()}
    if isinstance(value, list):
        sub = opaque_like[0] if isinstance(opaque_like, list) and opaque_like else None
        if not value:
            return [LEAF]
        return [tree_of(value[0], sub)]
    return LEAF


def validate_server(message):
    """Violations of one server message against its allowlist."""
    kind = message.get("type") if isinstance(message, dict) else None
    if kind not in SERVER_TREES:
        return [f"$.type: unknown server message {kind!r}"]
    return violations(SERVER_TREES[kind], message)


# -- client messages ----------------------------------------------------------

class SeatProtocolError(ValueError):
    """A client message the runner refuses (SeatError code bad_message)."""


def parse_client(text):
    """Decode and check one client message; raises SeatProtocolError."""
    try:
        message = json.loads(text)
    except (TypeError, ValueError) as exc:
        raise SeatProtocolError(f"not JSON: {exc}") from None
    if not isinstance(message, dict):
        raise SeatProtocolError("a message is a JSON object")
    kind = message.get("type")
    if kind not in CLIENT_TREES:
        raise SeatProtocolError(f"unknown message type {kind!r}")
    problems = violations(CLIENT_TREES[kind], message)
    missing = [k for k in CLIENT_REQUIRED[kind] if k not in message]
    if missing:
        problems.append(f"missing {', '.join(missing)}")
    if kind == "command":
        if not isinstance(message.get("arguments"), dict):
            problems.append("arguments must be an object")
        if not isinstance(message.get("turn_id"), int):
            problems.append("turn_id must be an integer")
    if kind == "queue":
        for entry in message.get("commands") or []:
            if not isinstance(entry, dict) or not isinstance(entry.get("arguments"), dict):
                problems.append("each queued command needs an arguments object")
            elif "tool" not in entry:
                problems.append("each queued command needs a tool")
    if problems:
        raise SeatProtocolError("; ".join(problems))
    return message


def client_message(kind, **fields):
    """A client message dict (for bots and tests)."""
    if kind not in CLIENT_TREES:
        raise ValueError(f"unknown client message {kind!r}")
    return {"type": kind, **fields}


def dumps(message):
    """The wire form: compact JSON."""
    return json.dumps(message, separators=(",", ":"), allow_nan=False)
