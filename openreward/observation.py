"""Observation formatting for Thaw OpenReward environment.

Converts raw JSON observations into structured text for LLM consumption.
"""

import json
import math
import copy
from functools import lru_cache
import tomllib

try:
    from . import corruption_text, fauna_text
except ImportError:  # imported as a top-level module (openreward/ on sys.path)
    import corruption_text
    import fauna_text


# Per-subsystem consequence label rendered after OFFLINE in the BASE block.
# Mirrors the throttle effects in thaw-sim/src/systems/simulation.rs and
# stays at module scope so it isn't rebuilt on every observation render.
_OFFLINE_CONSEQUENCE = {
    "Thermal": "regen at 25%",
    "Power": "process 2x slower",
    "Biofilter": "contamination rises",
}

# Sim-mirrored constants used by both the text and JSON observation surfaces.
# These are NOT tunable episode params; they mirror fixed rates baked into
# thaw-sim/src/systems/simulation.rs. The only config-dependent scaling is
# tick_compression, applied at render time exactly as the sim applies it. Every
# per-episode number (durations, movement speed, drain rates) MUST come from
# episode_info["params"], never from a literal here -- see #186/#187.
_OFFLINE_INTEGRITY_DRAIN_UNIT = 0.05  # OFFLINE_INTEGRITY_DRAIN_UNIT, scaled by tick_compression
_THERMAL_OFFLINE_REGEN_MULTIPLIER = 0.25  # thermal offline throttles outpost energy regen
_POWER_OFFLINE_PROCESS_MULTIPLIER = 2  # power offline doubles process duration
_GATHER_UNITS_PER_SUCCESS_MAX = 5  # GATHER_AMOUNT in simulation.rs apply_gather
_DEPOSIT_BUFFER_UNITS_PER_ITEM = 1.0
_STRUCTURE_MIN_SPACING = 20.0  # STRUCTURE_MIN_SPACING in simulation.rs apply_build

# Version of what the LLM reads: the JSON observation, the mechanics block and
# the rules text built from them. Recorded in the llm_agent trace header and
# RESULT_JSON so runs on different instruments are never pooled by accident.
# Bump it whenever a change alters the rendered observation or rules text.
#   reboot-1 (2026-09-23): world entries place every node in a zone even when
#   the wire omits zone_id (#281); mechanics states what quality does and that
#   node quantity/quality in the world block are distance-noisy estimates
#   (#282).
#   reboot-2 (2026-09-27): an opt-in station recipe choice appears in the
#   formatted action offer when the sim supplies can_process.recipes.
#   reboot-3 (2026-09-28): text offers include Deposit target IDs and
#   affordable Build and Repair wire parameters from the acting seat.
#   reboot-4 (2026-10-03): JSON includes the acting scientist's position,
#     observed structures, terrain, weather, pollution and structure health goals.
#   reboot-5 (2026-11-03): resource-estimate guidance distinguishes sight
#     range from the configured noise scale and uses actual distance.
#   reboot-6 (2026-11-03): registry episodes describe custom deposit effects
#     only for processed goods the acting scientist carries.
OBSERVATION_INSTRUMENT_VERSION = "reboot-6"

# What resource quality does, derived from thaw-sim/src/systems/simulation.rs:
#   apply_gather: take = min(GATHER_AMOUNT = 5.0, node remaining), stored as
#     ceil(take) units; the slot copies the node's quality unchanged, so
#     quality does not change how much is gathered.
#   processed_yield_amount: output = (quantity * quality * yield_factor)
#     .round().max(1.0) (f32::round, half away from zero); the output slot
#     keeps the input quality.
#   deposit: adds the slot quantity to the buffer with no quality term.
# So quality acts exactly once, as a multiplier on processed yield.
_RESOURCE_QUALITY_EFFECT = (
    "quality multiplies processed yield and is applied exactly once during "
    "processing: output = round(raw_quantity * quality * yield_factor), "
    "minimum 1. It does not change gather quantity (up to 5 raw units per "
    "gather whatever the quality) or deposit value (one buffer point per "
    "processed unit). Example: 5 CryoCrystal at quality 0.9 -> round(2.7) = 3 "
    "FuelRod; at quality 0.8 -> round(2.4) = 2 FuelRod"
)


def _node_estimate_noise(episode_info):
    """Describe the sim's distance noise without equating sight and noise ranges."""
    noise_range = (episode_info or {}).get("perception_noise_range")
    scale = (f"the configured noise range of {float(noise_range):g} units"
             if noise_range is not None else "the scientist's sight range")
    return (
        "node quantity and quality in world and available_actions are "
        "perception estimates, exact at distance 0. For a positive noise "
        "range, the relative quantity offset is uniformly drawn from +/- "
        "(0.3 * distance / effective noise range), and the relative quality "
        "offset is half that draw. Quantity is floored at zero and quality is "
        "clamped to [0, 1]. The effective noise range is " + scale +
        ", multiplied by 0.75 when power is offline. "
        "A zero noise range gives no noise. Inventory slot quality is exact"
    )


_PROCESSING_RECIPES = {
    "GeothermalOre": {"output": "HeatCell", "yield_factor": 0.8},
    "CryoCrystal": {"output": "FuelRod", "yield_factor": 0.6},
    "XenofloraSample": {"output": "FilterCompound", "yield_factor": 0.7},
}


@lru_cache(maxsize=16)
def _custom_deposit_effects(registry_text):
    """Registry effects keyed by custom item ID, never by unseen world state."""
    builtin = {"heat_cell", "fuel_rod", "filter_compound", "building_material"}
    items = tomllib.loads(registry_text).get("items", [])
    return {
        item["id"].casefold(): {
            "buffer": item.get("outpost_buffer"),
            "buffer_per_unit": item.get("outpost_buffer_amount"),
        }
        for item in items
        if item.get("kind") == "processed" and item.get("id") not in builtin
    }


def _subsystem_status_str(buffer, buffer_max):
    """Return a human-readable status label for a subsystem buffer level."""
    if buffer_max <= 0:
        return "offline"
    frac = buffer / buffer_max
    if frac > 0.5:
        return "ok"
    if frac >= 0.2:
        return "low"
    return "critical"


def _distance(ax, ay, bx, by):
    dx = ax - bx
    dy = ay - by
    return math.sqrt(dx * dx + dy * dy)


def _format_inventory(inventory):
    """Format inventory slots into a compact line."""
    parts = []
    for slot in inventory:
        idx = slot.get("slot_index", 0)
        item = slot.get("item_type")
        if item is None:
            parts.append(f"[{idx}] empty")
        else:
            qty = slot.get("quantity", 0)
            quality = slot.get("quality", 0.0)
            parts.append(f"[{idx}] {item} x{qty} q={quality:.1f}")
    return " | ".join(parts) if parts else "(empty)"


def _format_available_actions(aa, *, own_position=None, build_range=None):
    """Format available actions block."""
    lines = []

    # Gather targets -- truncate to 5 entries. Under the route refactor an
    # in-zone agent is at the zone center, so all gatherable nodes in the
    # zone are equivalently reachable -- no XY-distance sort needed. Keep
    # node_id stable order for predictable rendering.
    gather_targets = sorted(
        aa.get("can_gather", []) or [],
        key=lambda g: g.get("node_id", 0),
    )[:5]
    for g in gather_targets:
        lines.append(
            f"    gather: {g['resource_type']} (node_{g['node_id']}) "
            f"qty={g['estimated_quantity']:.0f} q={g['estimated_quality']:.1f}"
        )

    # Process targets
    for pt in aa.get("can_process", []):
        slots_str = ", ".join(str(s) for s in pt.get("processable_inventory_slots", []))
        lines.append(
            f"    process: station_{pt['station_id']} "
            f"slots={pt.get('open_slots', 0)} open, "
            f"can process slots [{slots_str}]"
        )
        for recipe in pt.get("recipes", []):
            lines.append(
                f"      recipe: input_slot={recipe['input_slot']} "
                f"recipe_id={recipe['recipe_id']} -> {recipe['output_item']} "
                f"yield={recipe['yield_factor']:.2f}"
            )

    # Deposit targets
    for dt in aa.get("can_deposit", []):
        accepts = ", ".join(dt.get("accepts", []))
        slots_str = ", ".join(str(s) for s in dt.get("depositable_inventory_slots", []))
        lines.append(
            f"    deposit: {dt['target_type']} "
            f"accepts {accepts} -- target_id={dt['target_id']}, "
            f"depositable slots [{slots_str}]"
        )

    for offer in aa.get("can_interact", []) or []:
        state = "available" if offer.get("available", False) else (
            "unavailable: " + str(offer.get("unavailable_reason") or "not ready")
        )
        name = json.dumps(str(offer.get("name", "control")), ensure_ascii=False)
        lines.append(
            f"    interact: {name} (interaction_id={offer.get('interaction_id')}) "
            f"{state}"
        )

    for target in aa.get("can_repair") or []:
        lines.append(
            f"    repair: {target['structure_type']} "
            f"material_item={target.get('material_item', 'building_material')} "
            f"structure_id={target['structure_id']} "
            f"health={target['health_fraction']:.2f}"
        )

    affordable_builds = [choice for choice in
                         (aa.get("can_build") or {}).get("buildable") or []
                         if choice["can_afford"] and choice.get("unlocked", True)]
    for choice in affordable_builds:
        # Build wire commands need XY even though ordinary location text uses zones.
        if not own_position or "x" not in own_position or "y" not in own_position:
            raise ValueError("affordable Build offer needs the acting seat's position")
        position = json.dumps({"x": own_position["x"], "y": own_position["y"]},
                              separators=(",", ":"))
        duration = (f" duration_ticks={choice['duration_ticks']}"
                    if choice.get("duration_ticks") is not None else "")
        lines.append(
            f"    build: {choice['structure_type']} "
            f"material_cost={choice['material_cost']} "
            f"position={position}{duration}"
        )
    for choice in (aa.get("can_build") or {}).get("buildable") or []:
        if choice.get("unlocked") is False:
            lines.append(f"    locked by research: {choice['structure_type']}")
    if affordable_builds:
        distance_limit = (f"{build_range:g} units" if build_range is not None
                          else "the build range")
        lines.append(
            f"      placement: within {distance_limit} of your current position, "
            f"on unflooded terrain, and at least {_STRUCTURE_MIN_SPACING:g} "
            "units from existing structures; the shown position is a candidate."
        )

    if aa.get("can_store_raw"):
        lines.append(f"    store_raw: inventory slots {aa['can_store_raw']}")
    if aa.get("can_take_raw"):
        lines.append(f"    take_raw: cache slots {aa['can_take_raw']}")
    for target in aa.get("can_give_raw") or []:
        lines.append(
            f"    give_raw: scientist {target['agent_id']} "
            f"inventory slots {target['raw_inventory_slots']}"
        )
    if aa.get("can_maintain"):
        lines.append(f"    maintenance: outpost subsystems {aa['can_maintain']}")

    # Move
    lines.append(f"    move: can_move={aa.get('can_move', False)}")

    # Repel
    repel = aa.get("can_repel")
    if repel and repel.get("in_leviathan_zone"):
        lines.append(
            f"    repel: leviathan in zone {repel.get('leviathan_zone')} "
            f"({repel.get('current_repel_points', 0)}/{repel.get('repel_threshold', 0)} points, "
            f"{repel.get('ticks_remaining_in_window', '?')} ticks left in window)"
        )

    # Quarantine (P4): present only on a config with a corruption schedule,
    # and only while this scientist can file.
    quarantine = aa.get("can_quarantine")
    if quarantine:
        targets = ", ".join(str(t) for t in quarantine.get("targets") or [])
        lines.append(
            f"    quarantine: targets [{targets}] "
            f"(filing {quarantine.get('file_ticks', '?')} ticks, "
            f"lasts {quarantine.get('duration_ticks', '?')} ticks)"
        )

    marker = aa.get("can_set_team_marker")
    if marker:
        lines.append(
            f"    set_team_marker: shared note up to {marker.get('max_text_bytes', 64)} "
            f"UTF-8 bytes, expires after {marker.get('ttl_ticks', '?')} ticks"
        )
    if aa.get("can_publish_route"):
        lines.append("    publish_route: visible route IDs " +
                     ", ".join(str(route_id) for route_id in aa["can_publish_route"]))

    return "\n".join(lines)


def _format_location(ss, episode_info, commanded_target_zone=None):
    """Render the agent's graph-topology location (in_zone vs on_route).

    Returns (line_text, on_route_note_or_none). The location field is the
    authoritative answer to "can this agent gather/deposit/build/repair right
    now?" -- those actions require kind=in_zone. The on-route note (when
    present) distinguishes the committed current-edge heading from the final
    commanded destination. A new Move can change that final destination, but
    route traversal never reverses in the middle of an edge.
    """
    location = ss.get("location") or {}
    kind = location.get("kind")
    if kind == "on_route":
        route_id = location.get("route_id")
        progress = location.get("progress")
        zone_a = "?"
        zone_b = "?"
        for route in episode_info.get("routes", []) or []:
            if route.get("route_id") == route_id:
                zone_a = route.get("zone_a", "?")
                zone_b = route.get("zone_b", "?")
                break
        # current_zone for an on-route agent is the endpoint they most recently
        # left, so the destination of this hop is the other endpoint.
        from_zone = ss.get("current_zone")
        if from_zone == zone_a:
            heading_to = zone_b
        elif from_zone == zone_b:
            heading_to = zone_a
        else:
            heading_to = None
        progress_str = f"{float(progress) * 100:.0f}%" if progress is not None else "?"
        line = (
            f"  Location: ON ROUTE R{route_id} between Z{zone_a} and Z{zone_b}, "
            f"progress {progress_str}"
        )
        note = None
        if heading_to is not None:
            if (
                commanded_target_zone is not None
                and commanded_target_zone != heading_to
            ):
                note = (
                    f"  >> Current edge is committed toward Z{heading_to} via "
                    f"R{route_id}; after that endpoint, auto-pathfinding "
                    f"continues toward commanded destination "
                    f"Z{commanded_target_zone}."
                )
            else:
                note = f"  >> Heading to Z{heading_to} via R{route_id}."
        return line, note
    if kind == "in_zone":
        zone_id = location.get("zone_id")
        return f"  Location: IN ZONE Z{zone_id}", None
    return None, None


def _format_visible_routes(visible_routes, episode_info):
    """Render route status deltas vs the initial-prompt baseline.

    Static route geometry (id, endpoints, length, initial terrain) lives in
    the initial-prompt MAP GEOMETRY block. Per observation we surface only
    routes whose current state has shifted from baseline:
      - BLOCKED: not currently traversable (e.g. flooded route)
      - terrain change: current terrain differs from initial_terrain (e.g.
        frozen -> thawed without losing traversability)
    When every route still matches its initial state the block is omitted.

    Display:
      R<id>=BLOCKED                       not traversable, terrain unchanged
      R<id>=BLOCKED(<new_terrain>)        not traversable, terrain shifted
      R<id>=<new_terrain>(was <baseline>) terrain shifted, still passable
    """
    if not visible_routes:
        return None

    initial_terrains: dict[int, str | None] = {}
    for route in episode_info.get("routes", []) or []:
        rid = route.get("route_id")
        if rid is not None:
            initial_terrains[rid] = route.get("initial_terrain")

    deltas: list[str] = []
    for route in sorted(visible_routes, key=lambda r: r.get("route_id", 0)):
        rid = route.get("route_id")
        if rid is None:
            continue
        traversable = bool(route.get("traversable", True))
        cur_terrain = route.get("terrain")
        baseline = initial_terrains.get(rid)
        terrain_shifted = (
            cur_terrain is not None
            and baseline is not None
            and cur_terrain != baseline
        )
        if not traversable:
            label = f"R{rid}=BLOCKED"
            if terrain_shifted:
                label += f"({cur_terrain})"
            deltas.append(label)
        elif terrain_shifted:
            deltas.append(f"R{rid}={cur_terrain}(was {baseline})")
    if not deltas:
        return None
    return "  Routes: " + " ".join(deltas)


def _format_leviathan(f):
    """One leviathan with the protocol 0.8.0 fields (docs/reboot/
    p3_design.md section 5.3): its zone, departure countdown and repel
    progress. Fields the wire does not carry are left out."""
    desc = "leviathan"
    zone = f.get("current_zone")
    if zone is not None:
        desc += f" in zone {zone}"
    details = []
    departs = f.get("departs_in_ticks")
    if departs is not None:
        details.append(f"departs in {departs} ticks")
    points = f.get("repel_points")
    if points is not None:
        details.append(f"repel points {points}")
    window = f.get("repel_window_remaining")
    if window is not None:
        details.append(f"{window} ticks left in window")
    if details:
        desc += " (" + ", ".join(details) + ")"
    return desc


def _format_fauna(fauna_list):
    """Summarize visible fauna by type and behavior.

    A leviathan that carries the protocol 0.8.0 countdown is listed on its
    own with its zone, countdown and repel progress; a stalker or grazer
    that carries strike_ready false is marked as not ready to strike. On a
    wire without those fields the text is what it was.
    """
    if not fauna_list:
        return "(none)"
    groups = {}
    singles = []
    for f in fauna_list:
        ftype = f.get("fauna_type", "unknown")
        if ftype == "leviathan" and f.get("departs_in_ticks") is not None:
            singles.append(_format_leviathan(f))
            continue
        behavior = f.get("behavior_state", "unknown")
        target = f.get("apparent_target")
        not_ready = f.get("strike_ready") is False
        key = (ftype, behavior, target, not_ready)
        groups[key] = groups.get(key, 0) + 1

    parts = []
    for (ftype, behavior, target, not_ready), count in groups.items():
        desc = f"{count} {ftype} ({behavior}"
        if target is not None:
            desc += f" agent_{target}"
        if not_ready:
            desc += ", not ready to strike"
        desc += ")"
        parts.append(desc)
    return ", ".join(singles + parts)


def _format_message_payload(payload):
    """Compact summary of a message payload."""
    if isinstance(payload, dict):
        # Tagged enum style from serde
        if "ResourceSighting" in payload:
            d = payload["ResourceSighting"]
            return f"ResourceSighting: {d.get('resource_type')} qty={d.get('quantity', 0):.0f} at ({d['position']['x']:.0f},{d['position']['y']:.0f})"
        if "ThreatAlert" in payload:
            d = payload["ThreatAlert"]
            return f"ThreatAlert: {d.get('fauna_count', 0)} fauna at ({d['position']['x']:.0f},{d['position']['y']:.0f})"
        if "PositionReport" in payload:
            d = payload["PositionReport"]
            return f"PositionReport: {d.get('current_action', '?')} at ({d['position']['x']:.0f},{d['position']['y']:.0f})"
        if "RoleDeclaration" in payload:
            return f"RoleDeclaration: {payload['RoleDeclaration'].get('role', '?')}"
        if "CoordinationRequest" in payload:
            d = payload["CoordinationRequest"]
            return f"CoordinationRequest: {d.get('task', '?')} need {d.get('needed_agents', 0)} agents"
        if "CoordinationAck" in payload:
            d = payload["CoordinationAck"]
            return f"CoordinationAck: req={d.get('request_id', '?')} eta={d.get('eta_ticks', '?')}"
        if "InventoryReport" in payload:
            d = payload["InventoryReport"]
            items = ", ".join(f"{t} x{q}" for t, q in d.get("contents", []))
            return f"InventoryReport: [{items}]"
        if "Warning" in payload:
            d = payload["Warning"]
            return f"Warning to agent_{d.get('target_agent', '?')}: {d.get('reason', '?')}"
        if "Suspect" in payload:
            d = payload["Suspect"]
            return f"Suspect: scientist {d.get('agent', '?')} ({d.get('reason_code', '?')})"
        if "Ping" in payload:
            d = payload["Ping"]
            at = d.get("position")
            where = f" at ({at['x']:.0f},{at['y']:.0f})" if isinstance(at, dict) else ""
            return f"Ping: {d.get('kind', '?')} in zone {d.get('zone_id', '?')}{where}"
        # Flat dict fallback (externally tagged might have type field)
        ptype = payload.get("type", "")
        if ptype:
            return f"{ptype}: {payload}"
    return str(payload)


def _format_station_log(entries):
    """The STATION LOG block (P4): the last deposits at the outpost, oldest
    first, as the wire lists them. Under station_log_detail "deposits" the
    buffer fields are absent and the line leaves them out."""
    if not entries:
        return ["STATION LOG: (no deposits yet)"]
    lines = ["STATION LOG (last deposits at the outpost):"]
    for e in entries:
        line = (
            f"  [tick {e.get('tick', '?')}] Agent {e.get('agent_id', '?')} "
            f"deposited {e.get('quantity', '?')} {e.get('item', '?')} "
            f"into {e.get('subsystem', '?')}"
        )
        before, after = e.get("buffer_before"), e.get("buffer_after")
        if before is not None and after is not None:
            line += (
                f": buffer {float(before):.1f} -> {float(after):.1f} "
                f"(max {float(e.get('buffer_max') or 0.0):.0f})"
            )
        lines.append(line)
    return lines


def _format_quarantines(entries):
    """The QUARANTINE line (P4): every scientist's quarantine end tick."""
    parts = []
    for e in entries:
        until = e.get("until_tick")
        state = "free" if until is None else f"until tick {until}"
        parts.append(f"Agent {e.get('agent_id', '?')} {state}")
    return "QUARANTINE: " + (" | ".join(parts) if parts else "(none)")


def _format_coord(x, y):
    return f"({float(x):.1f}, {float(y):.1f})"


def _iter_sorted_zones(episode_info):
    zones = episode_info.get("zones", []) or []
    return sorted(zones, key=lambda zone: zone.get("zone_id", 0))


def _zone_positions(episode_info):
    """zone_id -> (x, y) from the registration EpisodeInfo."""
    positions = {}
    for zone in (episode_info or {}).get("zones", []) or []:
        pos = zone.get("position") or {}
        try:
            positions[int(zone.get("zone_id"))] = (
                float(pos.get("x")), float(pos.get("y")),
            )
        except (TypeError, ValueError):
            continue
    return positions


def node_zone_id(resource, zone_positions):
    """The zone a visible resource node sits in.

    VisibleResource.zone_id is on the wire since the sim emits it; an older
    sim (or a fixture) omits it, and then every node would fall into one
    zone-less group the model cannot act on (#281). The sim spawns each node
    at its zone's center (simulation.rs, ResourceNodeBundle position =
    zone_pos), so the nearest zone position identifies the zone exactly.
    None only when neither the field nor a usable position is present.
    """
    zone_id = resource.get("zone_id")
    if zone_id is not None:
        return zone_id
    pos = resource.get("position") or {}
    try:
        x, y = float(pos.get("x")), float(pos.get("y"))
    except (TypeError, ValueError):
        return None
    best = None
    for candidate, (zx, zy) in sorted(zone_positions.items()):
        dist = (zx - x) ** 2 + (zy - y) ** 2
        if best is None or dist < best[0]:
            best = (dist, candidate)
    return best[1] if best is not None else None


def map_extent(episode_info):
    """The largest distance between two zone centers. Every position on the
    map lies on a route between zone centers, so a scientist whose
    perception range is at least this sees every zone from anywhere."""
    positions = list(_zone_positions(episode_info).values())
    extent = 0.0
    for i, (ax, ay) in enumerate(positions):
        for bx, by in positions[i + 1:]:
            extent = max(extent, _distance(ax, ay, bx, by))
    return extent


def is_fogged_episode(episode_info):
    """True when a seat may miss a zone. Per-seat configs report only this
    boolean, without publishing teammates' configured ranges."""
    info = episode_info or {}
    if info.get("fogged_seat_present") is not None:
        return bool(info["fogged_seat_present"])
    try:
        perception = float(info.get("perception_range"))
    except (TypeError, ValueError):
        return False
    return perception < map_extent(info)


# Distance from a zone center within which an agent counts as at the zone
# when a position is resolved to a zone (the fog team block).
AT_ZONE_RADIUS = 1.0


def zone_at_position(position, episode_info, radius=AT_ZONE_RADIUS):
    """The zone whose center is within radius of position, else None (the
    agent is on a route between zones)."""
    try:
        x, y = float(position.get("x")), float(position.get("y"))
    except (AttributeError, TypeError, ValueError):
        return None
    best = None
    for zone_id, (zx, zy) in sorted(_zone_positions(episode_info).items()):
        d = _distance(x, y, zx, zy)
        if d <= radius and (best is None or d < best[0]):
            best = (d, zone_id)
    return best[1] if best is not None else None


def fog_team_json(agent_id, obs, episode_info, last_seen=None):
    """The team block under fog, built from this scientist's own view.

    One entry per teammate in view (from visible_agents; zone resolved from
    position, None on a route) and one per teammate seen before but not now
    (its last seen zone and tick, from last_seen: {agent_id: {"tick",
    "zone"}}). A teammate never seen is absent. Nothing here reads another
    scientist's observation.
    """
    team = []
    in_view = set()
    for va in sorted(
        obs.get("visible_agents", []) or [], key=lambda v: v.get("agent_id", 0)
    ):
        aid = va.get("agent_id")
        if aid is None or int(aid) == int(agent_id):
            continue
        in_view.add(int(aid))
        team.append({
            "agent_id": int(aid),
            "in_view": True,
            "zone": zone_at_position(va.get("position") or {}, episode_info),
            "action": va.get("apparent_action"),
            "is_exhausted": bool(va.get("is_exhausted")),
        })
    for aid, seen in sorted((last_seen or {}).items()):
        if int(aid) == int(agent_id) or int(aid) in in_view:
            continue
        team.append({
            "agent_id": int(aid),
            "in_view": False,
            "last_seen_zone": seen.get("zone"),
            "last_seen_tick": seen.get("tick"),
        })
    return team


def _format_map_geometry(episode_info, *, per_seat_speed=False,
                         own_gather_duration=None, own_process_duration=None):
    """Summarize global map geometry and operational constants for grounding."""
    outpost_data = episode_info.get("outpost") or {}
    outpost_zone_id = outpost_data.get("zone_id")
    params = episode_info.get("params") or {}
    move_speed = float(params.get("movement_speed", 0.0) or 0.0)
    base_move_cost = float(params.get("base_move_cost", 0.0) or 0.0)
    base_gather_cost = float(params.get("base_gather_cost", 0.0) or 0.0)
    base_process_cost = float(params.get("base_process_cost", 0.0) or 0.0)
    gather_duration = int(params.get("gather_duration", 0) or 0)
    if own_gather_duration is not None:
        gather_duration = int(own_gather_duration)
    process_duration = int(params.get("process_duration", 0) or 0)
    if own_process_duration is not None:
        process_duration = int(own_process_duration)
    energy_regen_rate = float(episode_info.get("energy_regen_rate", 0.0) or 0.0)
    max_energy = float(episode_info.get("max_energy", 0.0) or 0.0)

    lines = ["MAP GEOMETRY:"]
    if outpost_zone_id is not None:
        lines.append(f"  Outpost is in Zone {outpost_zone_id}.")
    cache_slots = int(outpost_data.get("raw_cache_slots", 0) or 0)
    if cache_slots:
        unit_limit = outpost_data.get("raw_cache_unit_capacity")
        lines.append(
            f"  Shared raw cache: {cache_slots} slots"
            + (f", {unit_limit} total raw units" if unit_limit is not None else "")
            + ". At the outpost, store_raw moves "
            + ("up to the remaining unit space from a carried raw stack"
               if unit_limit is not None else "one carried raw stack")
            + " into an empty slot; take_raw moves one cached stack into "
            "the first empty inventory slot."
        )
    speed_label = "base_move_speed" if per_seat_speed else "move_speed"
    lines.append(
        f"  Action scale: {speed_label}={move_speed:.3f} units/tick "
        f"| gather={gather_duration} ticks "
        f"| process={process_duration} ticks "
        f"({process_duration * 2} if power offline)"
    )
    if max_energy or energy_regen_rate or base_move_cost:
        lines.append(
            f"  Energy: max={max_energy:.0f} "
            f"| regen={energy_regen_rate:.3f}/tick in outpost (x0.25 if thermal offline) "
            f"| base_move_cost={base_move_cost:.2f}/distance unit "
            f"| gather_cost={base_gather_cost:.1f} "
            f"| process_cost={base_process_cost:.1f}"
        )
    lines.append(
        "  Terrain multipliers (movement cost): frozen=1.0 "
        "| thaw_boundary=1.0 | thawed=1.0 | overgrown=1.5 | flooded=impassable"
    )
    thermal_drain = float((outpost_data.get("thermal") or {}).get("drain_rate", 0.0) or 0.0)
    power_drain = float((outpost_data.get("power") or {}).get("drain_rate", 0.0) or 0.0)
    biofilter_drain = float((outpost_data.get("biofilter") or {}).get("drain_rate", 0.0) or 0.0)
    if thermal_drain or power_drain or biofilter_drain:
        lines.append(
            f"  Subsystem drain: thermal={thermal_drain:.4f}/tick "
            f"| power={power_drain:.4f}/tick "
            f"| biofilter={biofilter_drain:.4f}/tick"
        )

    zone_parts = [
        f"Z{zone.get('zone_id', '?')}"
        for zone in _iter_sorted_zones(episode_info)
    ]
    if zone_parts:
        lines.append("  Zones: " + " | ".join(zone_parts))

    routes = episode_info.get("routes", []) or []
    if routes:
        route_parts = []
        for route in sorted(routes, key=lambda route: route.get("route_id", 0))[:8]:
            length = float(route.get("length", 0.0) or 0.0)
            route_parts.append(
                f"R{route.get('route_id', '?')}: "
                f"Z{route.get('zone_a', '?')}<->Z{route.get('zone_b', '?')} "
                f"len={length:.1f}"
            )
        lines.append("  Routes: " + " | ".join(route_parts))
        if move_speed > 0 and base_move_cost > 0:
            lines.append(
                f"  Movement: {'base_speed' if per_seat_speed else 'speed'}={move_speed:.3f} units/tick, "
                f"cost={base_move_cost:.2f} energy per distance unit "
                "(scaled by route base cost and terrain multiplier; "
                "flooded routes are impassable)."
            )

    return lines


def format_observation(
    agent_id,
    obs,
    all_obs,
    episode_info,
    last_command_tick=None,
    *,
    grounded=True,
    commanded_targets=None,
    recent_commands=None,
    reward_breakdown=None,
):
    """Render a structured text observation for the LLM.

    Args:
        agent_id: The agent being commanded.
        obs: This agent's observation dict.
        all_obs: Dict mapping agent_id (int or str) -> observation for all agents.
        episode_info: EpisodeInfo dict from registration.
        last_command_tick: Tick of last command, or None for the first observation.
        commanded_targets: Optional dict mapping agent_id -> last commanded
            target zone. Used to surface "originally commanded toward Z<X>"
            when an on-route agent's heading no longer matches the original
            destination (e.g. after a turn-around or auto-pathfind hop).
        recent_commands: Optional list of (tick, agent_id, summary) tuples for
            the RECENT COMMANDS block. Pass None to omit the block.
        reward_breakdown: Optional list of per-event reward records produced
            by openreward.reward.compute_step_reward. When non-empty, appends
            a REWARDS THIS WINDOW block at the end of the observation that
            attributes each event to the agent who triggered it. Off by
            default so production training runs are unchanged; opt in via
            the task_spec.debug_show_reward_breakdown flag for debugging or
            human inspection of rollouts.

    Returns:
        Formatted observation string.
    """
    tick = obs.get("tick", 0)
    sim_time = obs.get("sim_time", 0.0)

    header = f"== Tick {tick} | Sim Time {sim_time:.1f}s"
    if last_command_tick is not None:
        elapsed = tick - last_command_tick
        header += f" | {elapsed} ticks elapsed since your last command"
    header += " =="

    lines = [header, ""]

    # -- Self state --
    # MAP GEOMETRY is intentionally NOT re-rendered per observation: it is
    # static across the episode and already lives in the initial prompt.
    # Repeating it cost ~300 tokens per observation under the previous surface.
    ss = obs.get("self_state") or {}
    pos = ss.get("position", {})
    x = pos.get("x", 0.0)
    y = pos.get("y", 0.0)
    zone_id = ss.get("current_zone", "?")
    terrain = ss.get("zone_terrain", "?")
    thaw = ss.get("zone_thaw_level", 0.0)
    energy = ss.get("energy", 0.0)
    max_energy = ss.get("max_energy", 100.0)

    location_kind = ((ss.get("location") or {}).get("kind"))
    on_route = location_kind == "on_route"
    lines.append(f"AGENT {agent_id} (you commanded this agent):")
    # XY is sim-internal under the route refactor (PR #146): the model
    # interacts via zone IDs and route IDs only. Surface the zone-scoped
    # state instead and let the LOCATION line below carry route progress.
    if on_route:
        lines.append(f"  Energy {energy:.0f}/{max_energy:.0f}")
    else:
        lines.append(
            f"  Zone {zone_id} ({terrain}, thaw={thaw:.2f}) "
            f"| Energy {energy:.0f}/{max_energy:.0f}"
        )
    commanded_target = None
    if commanded_targets is not None:
        commanded_target = commanded_targets.get(int(agent_id))
    location_line, on_route_note = _format_location(
        ss, episode_info, commanded_target_zone=commanded_target,
    )
    if location_line:
        lines.append(location_line)
    if on_route_note:
        lines.append(on_route_note)
    if obs.get("own_movement_speed") is not None:
        lines.append(f"  Movement speed: {float(obs['own_movement_speed']):.3f} units/tick")
    if obs.get("own_comm_range") is not None:
        lines.append(f"  Message range: {float(obs['own_comm_range']):g} units")
    if obs.get("own_perception_range") is not None:
        lines.append(f"  Sight range: {float(obs['own_perception_range']):g} units")
    if obs.get("own_gather_duration_ticks") is not None:
        lines.append(f"  Gather time: {int(obs['own_gather_duration_ticks'])} ticks")
    if obs.get("own_process_duration_ticks") is not None:
        lines.append(
            f"  Process time: {int(obs['own_process_duration_ticks'])} ticks at normal power"
        )

    inventory = ss.get("inventory", [])
    lines.append(f"  Inventory: {_format_inventory(inventory)}")

    # A config with a corruption schedule (P4, docs/reboot/p4_design.md
    # section 7): no phase or exposure line, the submitted action beside the
    # executed one when they differ (review R11), and the station log and
    # quarantines below the base. Every other config renders as before.
    p4 = corruption_text.any_observation_has_corruption(obs, *all_obs.values())

    # Last action
    lao = obs.get("last_action_outcome")
    if lao:
        action_exec = lao.get("action_executed", {})
        atype = action_exec.get("action_type", "?")
        result = lao.get("result", "?")
        detail = lao.get("detail", "")
        detail_str = f" {detail}" if detail else ""
        submitted = (lao.get("action_submitted") or {}).get("action_type")
        if p4 and submitted and str(submitted) != str(atype):
            lines.append(
                f"  Last Action: submitted {submitted}, executed {atype} "
                f"-> {result}{detail_str}"
            )
        else:
            lines.append(f"  Last Action: {atype} -> {result}{detail_str}")
    else:
        lines.append("  Last Action: (none)")

    if not p4:
        corruption = ss.get("corruption_phase", "clean")
        exposure = ss.get("biosphere_exposure", 0.0)
        lines.append(f"  Corruption: {corruption} | Biosphere exposure: {exposure:.2f}")

    # Available actions: only render the block when something interesting is
    # actionable. The trivial "move: can_move=True" line is dropped when there
    # are no gather/process/deposit/repel targets in scope, since the model
    # already knows it can move from the GAME SUMMARY.
    aa = obs.get("available_actions", {})
    build_range = ((episode_info or {}).get("params") or {}).get("build_range")
    available_text = _format_available_actions(
        aa, own_position=pos, build_range=build_range,
    )
    if available_text and available_text.strip() != "move: can_move=True":
        lines.append("  Available:")
        lines.append(available_text)

    # Visible routes (dynamic terrain / traversability for navigation)
    visible_routes_block = _format_visible_routes(
        obs.get("visible_routes", []) or [],
        episode_info,
    )
    if visible_routes_block:
        lines.append(visible_routes_block)

    # Fauna: only surface when something is actually nearby.
    fauna = obs.get("visible_fauna", [])
    if fauna:
        lines.append(f"  Nearby: {_format_fauna(fauna)}")

    lines.append("")

    # -- Team status --
    lines.append("TEAM STATUS:")
    all_agent_ids = sorted(int(k) for k in all_obs.keys())
    for aid in all_agent_ids:
        if aid == int(agent_id):
            continue
        other = all_obs.get(aid, all_obs.get(str(aid), {}))
        oss = other.get("self_state") or {}
        oloc = (oss.get("location") or {})
        if oloc.get("kind") == "on_route":
            ozone_str = f"on R{oloc.get('route_id', '?')}"
        else:
            ozone_str = f"Zone {oss.get('current_zone', '?')}"
        oe = oss.get("energy", 0.0)
        ome = oss.get("max_energy", 100.0)
        ocorr = oss.get("corruption_phase", "?")
        olao = other.get("last_action_outcome")
        oaction = "idle"
        if olao:
            oa_exec = olao.get("action_executed", {})
            oaction = oa_exec.get("action_type", "idle")
        phase_str = "" if p4 else f" | {ocorr}"
        lines.append(
            f"  Agent {aid}: {ozone_str} "
            f"| Energy {oe:.0f}/{ome:.0f} | {oaction}{phase_str}"
        )

    # If no other agents found in all_obs, try visible_agents
    if len(all_agent_ids) <= 1:
        for va in obs.get("visible_agents", []):
            aid = va.get("agent_id", "?")
            action = va.get("apparent_action", "?")
            exhausted = " (exhausted)" if va.get("is_exhausted") else ""
            lines.append(
                f"  Agent {aid}: {action}{exhausted}"
            )

    lines.append("")

    # -- Base status --
    bs = obs.get("base_status", {})
    integrity = bs.get("integrity", 0.0)

    thermal = bs.get("thermal", {})
    power = bs.get("power", {})
    biofilter = bs.get("biofilter", {})

    def _sub_str(name, sub):
        buf = float(sub.get("buffer", 0.0) or 0.0)
        bmax = float(sub.get("buffer_max", 100.0) or 100.0)
        health = float(sub.get("health", 0.0) or 0.0)
        operational = bool(sub.get("operational", True))
        status = _subsystem_status_str(buf, bmax)
        if operational:
            state_str = "online"
        else:
            consequence = _OFFLINE_CONSEQUENCE.get(name, "")
            state_str = f"OFFLINE ({consequence})" if consequence else "OFFLINE"
        return (
            f"{name}: buf={buf:.0f}/{bmax:.0f} ({status}), "
            f"health={health:.0f}/100, {state_str}"
        )

    integrity_state = "cascade" if integrity <= 0 else "ok"
    lines.append(
        f"BASE: integrity={integrity:.0f} ({integrity_state}) "
        f"| {_sub_str('Thermal', thermal)} "
        f"| {_sub_str('Power', power)} "
        f"| {_sub_str('Biofilter', biofilter)}"
    )

    # Quadratic-cascade integrity-drain hint and recovery cues. The base
    # 0.05/tick unit is scaled by the config's tick_compression, exactly as
    # the sim scales it (OFFLINE_INTEGRITY_DRAIN_UNIT * tc), so this live
    # hint always matches the GAME SUMMARY and the generated rulebook.
    n_offline = sum(
        1
        for sub in (thermal, power, biofilter)
        if not bool(sub.get("operational", True))
    )
    if n_offline > 0:
        params = (episode_info or {}).get("params") or {}
        tick_compression = float(params.get("tick_compression", 1.0) or 1.0)
        base_per_offline = 0.05 * tick_compression
        per_tick = base_per_offline * n_offline * n_offline
        lines.append(
            f"  Subsystems offline: {n_offline} -- integrity drains at least "
            f"~{per_tick:.2f}/tick (formula: {base_per_offline:.3f} * "
            f"n_offline^2; cold damage and contamination add more while "
            f"thermal/biofilter are down). Each subsystem restored cuts the "
            f"drain sharply (quadratic); it stops only when all three are "
            f"back online."
        )
    # Power-recovery cue: an empty buffer with health still > 0 is the only
    # window in which a FuelRod deposit can restore the subsystem before
    # health decays to 0. Operational state is intentionally NOT in the gate
    # -- a buffer of 0 generally means the subsystem has already gone
    # non-operational this tick, so requiring operational=True would silence
    # the hint exactly when the agent most needs to see it.
    if (
        float(power.get("buffer", 0.0) or 0.0) <= 0.0
        and float(power.get("health", 0.0) or 0.0) > 0.0
    ):
        lines.append(
            "  >> Power buffer is empty but health is still > 0. "
            "Deposit a FuelRod before health drains to 0 to recover the subsystem."
        )

    if p4:
        lines.extend(_format_station_log(obs.get("station_log") or []))
    if p4 or obs.get("quarantined_until") is not None:
        lines.append(_format_quarantines(obs.get("quarantined_until") or []))

    if obs.get("raw_cache") is not None:
        slots = obs["raw_cache"].get("slots") or []
        contents = ", ".join(
            f"{slot['slot_index']}:{slot['item_type']} x{slot['quantity']} q={slot['quality']:.2f}"
            for slot in slots if slot.get("item_type")
        )
        lines.append(f"RAW CACHE: {contents or '(empty)'} ({len(slots)} slots)")

    # Extraction depot
    depot = bs.get("extraction_depot")
    if depot:
        hc = depot.get("heat_cells", {})
        fr = depot.get("fuel_rods", {})
        fc = depot.get("filter_compound", {})
        ticks_rem = depot.get("ticks_until_extraction", 0)
        lines.append(
            f"EXTRACTION: "
            f"HeatCells {hc.get('stored', 0)}/{hc.get('required', 0)} | "
            f"FuelRods {fr.get('stored', 0)}/{fr.get('required', 0)} | "
            f"FilterCompound {fc.get('stored', 0)}/{fc.get('required', 0)} | "
            f"{ticks_rem} ticks until deadline"
        )

    # Recent commands history -- gives the model an explicit memory of what
    # it asked each agent to do recently, so it doesn't have to reconstruct
    # intent from scratch each step.
    if recent_commands:
        lines.append("")
        lines.append("RECENT COMMANDS:")
        for ctick, caid, csummary in recent_commands:
            lines.append(f"  [t={ctick:>5}] a{caid} {csummary}")

    lines.append("")

    # -- Messages (truncate to 10 most recent) --
    messages = obs.get("messages", [])
    if messages:
        lines.append("MESSAGES RECEIVED:")
        if len(messages) > 10:
            lines.append(f"  ({len(messages)} total, showing 10 most recent)")
            messages = messages[-10:]
        for m in messages:
            sender = m.get("sender", "?")
            mtick = m.get("tick", "?")
            payload = m.get("payload", "")
            lines.append(f"  [tick {mtick}] Agent {sender}: {_format_message_payload(payload)}")

    markers = obs.get("team_markers") or []
    if markers:
        lines.append("TEAM MARKERS:")
        quarantined = any(
            row["agent_id"] == int(agent_id) and row["until_tick"] is not None
            for row in obs.get("quarantined_until") or []
        )
        for marker in markers:
            lines.append(
                f"  Agent {marker['owner']} at Z{marker['zone_id']}: "
                f"{json.dumps(marker['text'], ensure_ascii=True)} "
                f"(age {marker['age_ticks']}, expires in "
                f"{marker['ticks_remaining']} ticks, "
                f"{'claimed by agent ' + str(marker['claimed_by']) if marker.get('claimed_by') is not None else 'unclaimed'})"
            )
            action = None
            if not quarantined and marker.get("claimed_by") is None:
                action = {"ClaimTeamTask": {
                    "owner": marker["owner"], "updated_tick": marker["updated_tick"],
                    "text": marker["text"],
                }}
            elif not quarantined and marker.get("claimed_by") == int(agent_id):
                action = {"ReleaseTeamTask": {
                    "owner": marker["owner"], "updated_tick": marker["updated_tick"],
                }}
            if action is not None:
                lines.append("    action: " + json.dumps(
                    action, ensure_ascii=True, separators=(",", ":")))
    shared_routes = obs.get("shared_routes") or []
    if shared_routes:
        lines.append("TEAM ROUTE BOARD (state at publication):")
        for entry in shared_routes:
            route = entry["route"]
            lines.append(
                f"  Route {route['route_id']} Z{route['zone_a']}-Z{route['zone_b']}: "
                f"{'open' if route['traversable'] else 'blocked'}, {route['terrain']} "
                f"(agent {entry['owner']}, age {entry['age_ticks']}, "
                f"expires in {entry['ticks_remaining']} ticks)"
            )

    # -- Events (truncate to 5 most recent) --
    events = obs.get("events", [])
    if events:
        lines.append("")
        if len(events) > 5:
            events = events[-5:]
        event_strs = [str(e) for e in events]
        lines.append(f"EVENTS: {'; '.join(event_strs)}")

    # -- Per-event reward breakdown (opt-in via task_spec.debug_show_reward_breakdown)
    # Helps humans inspecting rollouts see what each reward was for, since the
    # bundled scalar (Reward: 0.05) is otherwise opaque about which agent's
    # action earned it. Off in production training so the LLM doesn't condition
    # on its own reward signal.
    if reward_breakdown:
        lines.append("")
        lines.append("REWARDS THIS WINDOW:")
        for event in reward_breakdown:
            aid = event.get("agent_id", "?")
            kind = event.get("kind", "?")
            value = event.get("value", 0.0)
            sign = "+" if value >= 0 else ""
            lines.append(f"  agent {aid} {kind} {sign}{value:.3f}")

    return "\n".join(lines)


def _subsystem_json(name, sub):
    """Structured subsystem state for the JSON observation surface."""
    buf = float(sub.get("buffer", 0.0) or 0.0)
    bmax = float(sub.get("buffer_max", 100.0) or 100.0)
    health = float(sub.get("health", 0.0) or 0.0)
    operational = bool(sub.get("operational", True))
    return {
        "buffer": buf,
        "buffer_max": bmax,
        "health": health,
        "operational": operational,
        "status": _subsystem_status_str(buf, bmax),
        "offline_effect": _OFFLINE_CONSEQUENCE.get(name),
    }


def _mechanics_json(episode_info, own_observation=None, *, custom_content=False):
    """Config-derived numeric reference block for the JSON observation.

    Every value starts from episode_info (params or top-level) and is scaled
    exactly as the sim scales it. Optional own observations override shared
    capacity, movement speed and action durations, for both the initial system
    reference and per-turn JSON (#186/#187).
    The two sim-mirrored constants
    (integrity-drain unit, thermal-offline regen multiplier, power-offline
    process multiplier) are the only literals, and they carry the same
    tick_compression scaling the text GAME SUMMARY and the rulebook use.
    """
    params = (episode_info or {}).get("params") or {}
    gather_duration = int(params.get("gather_duration", 0) or 0)
    process_duration = int(params.get("process_duration", 0) or 0)
    tick_compression = float(params.get("tick_compression", 1.0) or 1.0)
    max_energy = episode_info.get("max_energy") if episode_info else None
    energy_regen_rate = episode_info.get("energy_regen_rate") if episode_info else None
    outpost = (episode_info or {}).get("outpost") or {}
    subsystem_base_drain = {
        name: float(((outpost.get(name) or {}).get("drain_rate", 0.0)) or 0.0)
        for name in ("thermal", "power", "biofilter")
    }
    mechanics = {
        "gather_duration_ticks": gather_duration,
        "process_duration_ticks": process_duration,
        "process_duration_ticks_power_offline": (
            process_duration * _POWER_OFFLINE_PROCESS_MULTIPLIER
        ),
        "tick_compression": tick_compression,
        # OFFLINE_INTEGRITY_DRAIN_UNIT * tick_compression -- the per-tick
        # integrity drain contributed by a single offline subsystem before
        # the quadratic n_offline^2 term. Rounded to kill float noise so the
        # 6x config reads 0.6, not 0.6000000000000001.
        "integrity_drain_per_offline_unit": round(
            _OFFLINE_INTEGRITY_DRAIN_UNIT * tick_compression, 6
        ),
        "movement_speed_units_per_tick": float(params.get("movement_speed", 0.0) or 0.0),
        "base_move_cost": float(params.get("base_move_cost", 0.0) or 0.0),
        "base_gather_cost": float(params.get("base_gather_cost", 0.0) or 0.0),
        "base_process_cost": float(params.get("base_process_cost", 0.0) or 0.0),
        "thermal_offline_energy_regen_multiplier": _THERMAL_OFFLINE_REGEN_MULTIPLIER,
        "inventory_slots": int((episode_info or {}).get("inventory_slots", 4) or 4),
        "gather_units_per_success_max": _GATHER_UNITS_PER_SUCCESS_MAX,
        "processing_recipes": _PROCESSING_RECIPES,
        "processing_yield_formula": (
            "round(raw_quantity * quality * yield_factor), minimum 1"
        ),
        "resource_quality_effect": _RESOURCE_QUALITY_EFFECT,
        "node_estimate_noise": _node_estimate_noise(episode_info),
        "processing_full_inventory_supported": True,
        "deposit_buffer_units_per_item": _DEPOSIT_BUFFER_UNITS_PER_ITEM,
        "subsystem_base_drain_per_tick": subsystem_base_drain,
        "subsystem_drain_multiplier_range_over_episode": [1.0, 1.5],
        "max_ticks": (episode_info or {}).get("max_ticks"),
        "max_energy": (float(max_energy) if max_energy is not None else None),
        "energy_regen_rate": (
            float(energy_regen_rate) if energy_regen_rate is not None else None
        ),
    }
    if custom_content:
        # A content registry can replace recipes and define goods whose deposit
        # effects differ from the built-in one-point buffer refill.
        mechanics.pop("processing_recipes")
        mechanics.pop("deposit_buffer_units_per_item")
        mechanics["resource_quality_effect"] = (
            "quality affects processing yield, not gather quantity or deposit value; "
            "use current recipe offers for the configured inputs, output and yield"
        )
        mechanics["deposit_effects"] = (
            "built-in supply goods refill one matching buffer point per unit; "
            "custom goods can refill a configured amount or be mission deliveries "
            "without a buffer effect; see custom_deposit_effects for goods you carry"
        )
    own_observation = own_observation or {}
    inventory = (own_observation.get("self_state") or {}).get("inventory")
    if inventory:
        mechanics["inventory_slots"] = len(inventory)
    if own_observation.get("own_movement_speed") is not None:
        mechanics["movement_speed_units_per_tick"] = float(own_observation["own_movement_speed"])
    if own_observation.get("own_gather_duration_ticks") is not None:
        mechanics["gather_duration_ticks"] = int(own_observation["own_gather_duration_ticks"])
    if own_observation.get("own_process_duration_ticks") is not None:
        duration = int(own_observation["own_process_duration_ticks"])
        mechanics["process_duration_ticks"] = duration
        mechanics["process_duration_ticks_power_offline"] = duration * _POWER_OFFLINE_PROCESS_MULTIPLIER
    return mechanics


def _available_actions_json(aa, *, location_kind=None, p4=False, own_position=None, world_details=False):
    """Structured available-actions block. can_gather is truncated to 5
    entries in stable node_id order, mirroring the text surface. p4 (a
    config where quarantines can be filed) adds can_quarantine, null while
    the scientist cannot file."""
    in_zone = location_kind != "on_route"
    gather = sorted(
        (aa.get("can_gather", []) or []) if in_zone else [],
        key=lambda g: g.get("node_id", 0),
    )[:5]
    block = {
        "can_gather": [
            {
                "node_id": g.get("node_id"),
                "resource_type": g.get("resource_type"),
                "estimated_quantity": g.get("estimated_quantity"),
                "estimated_quality": g.get("estimated_quality"),
            }
            for g in gather
        ],
        "can_process": list(aa.get("can_process", []) or []),
        "can_deposit": (
            list(aa.get("can_deposit", []) or []) if in_zone else []
        ),
        "can_move": bool(aa.get("can_move", False)),
        "can_repel": aa.get("can_repel"),
    }
    if p4:
        block["can_quarantine"] = aa.get("can_quarantine")
    if world_details and "can_build" in aa:
        build = aa.get("can_build")
        block["can_build"] = None
        if in_zone and build and own_position:
            block["can_build"] = {
                "position": {"x": own_position["x"], "y": own_position["y"]},
                "buildable": [
                    {key: row[key] for key in
                     ("structure_type", "material_cost", "material_item", "can_afford",
                      "unlocked", "duration_ticks") if key in row}
                    for row in build.get("buildable", [])
                ],
            }
    if world_details and aa.get("can_repair"):
        block["can_repair"] = [
            {"structure_id": row["structure_id"], "structure_type": row["structure_type"],
             "material_item": row.get("material_item", "building_material")}
            for row in (aa.get("can_repair") or [])
        ] if in_zone else []
    if aa.get("can_set_team_marker") is not None:
        info = aa["can_set_team_marker"]
        block["can_set_team_marker"] = {
            "ttl_ticks": info.get("ttl_ticks"),
            "max_text_bytes": info.get("max_text_bytes"),
        }
    if "can_publish_route" in aa:
        block["can_publish_route"] = list(aa.get("can_publish_route") or [])
    if "can_interact" in aa:
        block["can_interact"] = [
            {
                "interaction_id": offer.get("interaction_id"),
                "name": offer.get("name"),
                "description": offer.get("description"),
                "zone_id": offer.get("zone_id"),
                "cost_item": offer.get("cost_item"),
                "available": offer.get("available"),
                "unavailable_reason": offer.get("unavailable_reason"),
            }
            for offer in (aa.get("can_interact") or [])
        ]
    if "can_store_raw" in aa or "can_take_raw" in aa:
        block["can_store_raw"] = list(aa.get("can_store_raw") or []) if in_zone else []
        block["can_take_raw"] = list(aa.get("can_take_raw") or []) if in_zone else []
    if "can_give_raw" in aa:
        block["can_give_raw"] = list(aa.get("can_give_raw") or [])
    if "can_maintain" in aa:
        block["can_maintain"] = list(aa.get("can_maintain") or []) if in_zone else []
    return block


def _location_json(ss, episode_info, *, commanded_target_zone=None):
    """Structured graph-topology location (in_zone vs on_route)."""
    location = ss.get("location") or {}
    kind = location.get("kind")
    if kind == "in_zone":
        return {
            "kind": "in_zone",
            "zone_id": location.get("zone_id"),
            "commanded_target_zone": commanded_target_zone,
        }
    if kind == "on_route":
        route_id = location.get("route_id")
        heading_to = None
        from_zone = ss.get("current_zone")
        for route in (episode_info or {}).get("routes", []) or []:
            if route.get("route_id") == route_id:
                zone_a = route.get("zone_a")
                zone_b = route.get("zone_b")
                if from_zone == zone_a:
                    heading_to = zone_b
                elif from_zone == zone_b:
                    heading_to = zone_a
                break
        return {
            "kind": "on_route",
            "route_id": route_id,
            "progress": location.get("progress"),
            "heading_to_zone": heading_to,
            "commanded_target_zone": commanded_target_zone,
        }
    return None


def _team_json(agent_id, all_obs, obs, *, p4=False):
    """Structured teammate roster, mirroring the text TEAM STATUS block. p4
    (a config with a corruption schedule) leaves out corruption_phase."""
    team = []
    all_agent_ids = sorted(int(k) for k in all_obs.keys())
    for aid in all_agent_ids:
        if aid == int(agent_id):
            continue
        other = all_obs.get(aid, all_obs.get(str(aid), {}))
        oss = other.get("self_state") or {}
        oloc = oss.get("location") or {}
        entry = {
            "agent_id": aid,
            "energy": float(oss.get("energy", 0.0) or 0.0),
            "max_energy": float(oss.get("max_energy", 100.0) or 100.0),
            "corruption_phase": oss.get("corruption_phase"),
        }
        if p4:
            entry.pop("corruption_phase")
        if oloc.get("kind") == "on_route":
            entry["route_id"] = oloc.get("route_id")
            entry["zone"] = None
        else:
            entry["zone"] = oss.get("current_zone")
            entry["route_id"] = None
        olao = other.get("last_action_outcome")
        if olao:
            entry["action"] = (olao.get("action_executed") or {}).get("action_type")
        else:
            entry["action"] = None
        team.append(entry)
    if not team:
        # Single-observation fallback: surface visible_agents like the text.
        for va in obs.get("visible_agents", []) or []:
            team.append(
                {
                    "agent_id": va.get("agent_id"),
                    "action": va.get("apparent_action"),
                    "is_exhausted": bool(va.get("is_exhausted")),
                }
            )
    return team


def render_observation_json(
    agent_id,
    obs,
    all_obs,
    episode_info,
    *,
    last_action_metadata=None,
    commanded_targets=None,
    outcome_currency=False,
    world_details=False,
    world_geometry=False,
    custom_content=False,
    content_registry=None,
):
    """Render a structured JSON-serializable observation for the LLM path.

    This is the machine-readable counterpart to format_observation. It draws
    from the same structured state (self_state, base_status, available_actions,
    all_obs, episode_info) but emits a dict instead of prose so the model reads
    unambiguous fields instead of parsing text. format_observation is kept
    intact for every other consumer; this function is additive.

    Truth invariant (#186/#187): numeric mechanics come from episode_info and
    the acting seat's own observed movement speed, scaled as the sim scales
    them. No duration or rate literal is hardcoded here.

    last_action_metadata, when provided, is the ToolOutput.metadata dict from
    the dispatched action (tick_before/tick_after/action_result/action_type/
    action_elapsed_ticks). It is surfaced under "action" so the model sees the
    outcome of the call it just made without parsing a text header.

    commanded_targets is the environment's active Move destination map. It is
    kept separate from heading_to_zone because traversal of the current route
    edge is committed even after a mid-route retarget.

    outcome_currency (off by default so the archived instrument is unchanged)
    adds one boolean key, is_current, to agent.last_action_outcome: true only
    when the outcome resolved on this observation's tick or the action is
    still in flight (result started/pending). last_action_outcome is the
    sim's latched record of the agent's most recent action; on a clock call
    (wait_for/advance_ticks) it can be tens of ticks older than the
    observation and reads like a fresh rejection without this flag. No field
    is removed; outcome_tick stays alongside.
    """
    # Human seats opt into spatial and construction detail. The archived
    # research instrument keeps its established payload and token budget.
    ss = obs.get("self_state") or {}
    tick = obs.get("tick", 0)
    lao = obs.get("last_action_outcome")
    if outcome_currency and isinstance(lao, dict):
        lao = dict(lao)
        in_flight = str(lao.get("result") or "") in ("started", "pending")
        outcome_tick = lao.get("outcome_tick")
        try:
            same_tick = outcome_tick is not None and int(outcome_tick) == int(tick)
        except (TypeError, ValueError):
            same_tick = False
        lao["is_current"] = bool(in_flight or same_tick)
    commanded_target = None
    if commanded_targets is not None:
        commanded_target = commanded_targets.get(
            int(agent_id), commanded_targets.get(str(agent_id))
        )

    p4 = corruption_text.any_observation_has_corruption(obs, *(all_obs or {}).values())
    agent = {
        "id": int(agent_id),
        "zone": ss.get("current_zone"),
        "zone_terrain": ss.get("zone_terrain"),
        "zone_thaw_level": ss.get("zone_thaw_level"),
        "energy": float(ss.get("energy", 0.0) or 0.0),
        "max_energy": float(ss.get("max_energy", 100.0) or 100.0),
        "location": _location_json(
            ss, episode_info, commanded_target_zone=commanded_target,
        ),
        "inventory": [
            {
                "slot": slot.get("slot_index", 0),
                "item": slot.get("item_type"),
                "quantity": slot.get("quantity", 0),
                "quality": slot.get("quality", 0.0),
            }
            for slot in ss.get("inventory", []) or []
        ],
        "corruption_phase": ss.get("corruption_phase", "clean"),
        "biosphere_exposure": float(ss.get("biosphere_exposure", 0.0) or 0.0),
        "last_action_outcome": lao,
    }
    if obs.get("own_movement_speed") is not None:
        agent["movement_speed_units_per_tick"] = float(obs["own_movement_speed"])
    if world_details and ss.get("position"):
        agent["position"] = {key: ss["position"][key] for key in ("x", "y")}
    if obs.get("own_comm_range") is not None:
        agent["message_range_units"] = float(obs["own_comm_range"])
    if obs.get("own_perception_range") is not None:
        agent["perception_range"] = float(obs["own_perception_range"])
    if p4:
        # No phase or exposure on a config with a corruption schedule
        # (p4_design.md section 7.1): the sim writes "hidden" and 0 there,
        # and the render leaves both out.
        for key in corruption_text.PHASE_KEYS:
            agent.pop(key)

    bs = obs.get("base_status", {}) or {}
    thermal = bs.get("thermal", {}) or {}
    power = bs.get("power", {}) or {}
    biofilter = bs.get("biofilter", {}) or {}
    integrity = float(bs.get("integrity", 0.0) or 0.0)
    n_offline = sum(
        1
        for sub in (thermal, power, biofilter)
        if not bool(sub.get("operational", True))
    )
    tick_compression = float(
        ((episode_info or {}).get("params") or {}).get("tick_compression", 1.0) or 1.0
    )
    drain_unit = _OFFLINE_INTEGRITY_DRAIN_UNIT * tick_compression
    # Same value the text surface prints, but it is only the quadratic FLOOR
    # (unit * n_offline^2). While thermal is offline COLD_DAMAGE_RATE adds
    # more, and while biofilter is offline contamination adds more (see
    # simulation.rs integrity drain). The field name and the accompanying
    # is_floor flag say so, so a model reading the JSON does not treat the
    # floor as the true drain and under-react (#186 truthfulness).
    integrity_drain_floor_when_offline = (
        round(drain_unit * n_offline * n_offline, 6) if n_offline > 0 else None
    )
    # Power-recovery window: buffer empty but health still > 0 is the only
    # window a FuelRod deposit can restore Power before health decays to 0.
    power_recovery_window = (
        float(power.get("buffer", 0.0) or 0.0) <= 0.0
        and float(power.get("health", 0.0) or 0.0) > 0.0
    )
    base = {
        "integrity": integrity,
        "integrity_state": "cascade" if integrity <= 0 else "ok",
        "subsystems": {
            "thermal": _subsystem_json("Thermal", thermal),
            "power": _subsystem_json("Power", power),
            "biofilter": _subsystem_json("Biofilter", biofilter),
        },
        "n_offline": n_offline,
        "integrity_drain_floor_when_offline_per_tick": (
            integrity_drain_floor_when_offline
        ),
        "integrity_drain_floor_is_lower_bound": (
            n_offline > 0
        ),
        "power_recovery_window": power_recovery_window,
    }

    depot = bs.get("extraction_depot")
    extraction = None
    if depot:
        extraction = {
            "heat_cells": depot.get("heat_cells"),
            "fuel_rods": depot.get("fuel_rods"),
            "filter_compound": depot.get("filter_compound"),
            "ticks_until_extraction": depot.get("ticks_until_extraction"),
        }

    result = {
        "tick": tick,
        "sim_time": obs.get("sim_time", 0.0),
        "agent": agent,
        "available_actions": _available_actions_json(
            obs.get("available_actions", {}) or {},
            location_kind=((ss.get("location") or {}).get("kind")),
            p4=p4 or obs.get("quarantined_until") is not None,
            own_position=ss.get("position"),
            world_details=world_details,
        ),
        "base": base,
        "team": _team_json(agent_id, all_obs, obs, p4=p4),
    }
    if p4:
        # The public evidence (section 5.5): the station log as the wire
        # lists it, and every scientist's quarantine end tick.
        result["station_log"] = [dict(e) for e in obs.get("station_log") or []]
    if p4 or obs.get("quarantined_until") is not None:
        result["quarantined_until"] = [
            {"agent_id": e.get("agent_id"), "until_tick": e.get("until_tick")}
            for e in obs.get("quarantined_until") or []
        ]
    if obs.get("team_markers"):
        result["team_markers"] = [
            {key: marker[key] for key in (
                "owner", "zone_id", "text", "updated_tick", "age_ticks",
                "ticks_remaining")}
            | ({"claimed_by": marker["claimed_by"]}
               if marker.get("claimed_by") is not None else {})
            for marker in obs["team_markers"]
        ]
    if obs.get("shared_routes"):
        result["shared_routes"] = [dict(entry) for entry in obs["shared_routes"]]
    if obs.get("raw_cache") is not None:
        result["raw_cache"] = {"slots": [dict(slot) for slot in obs["raw_cache"].get("slots") or []]}
    if custom_content and content_registry:
        effects = _custom_deposit_effects(content_registry)
        carried = [
            {"slot": slot.get("slot_index"), "item": slot.get("item_type"),
             **effects[str(slot.get("item_type")).casefold()]}
            for slot in ss.get("inventory", []) or []
            if slot.get("item_type") is not None
            and str(slot["item_type"]).casefold() in effects
        ]
        if carried:
            result["custom_deposit_effects"] = carried

    # The simulator already applies perception_range before emitting these
    # fields.  Surface that same map-wide state to the LLM so it is not given
    # less information than the scripted controllers (#237).
    visible_zones = obs.get("visible_zones", []) or []
    visible_resources = obs.get("visible_resources", []) or []
    if world_details and obs.get("visible_structures"):
        result["visible_structures"] = [dict(row) for row in obs["visible_structures"]]
    if visible_zones or visible_resources:
        resources_by_zone = {}
        zone_positions = _zone_positions(episode_info)
        for resource in visible_resources:
            zone_id = node_zone_id(resource, zone_positions)
            resources_by_zone.setdefault(zone_id, []).append({
                "node_id": resource.get("node_id"),
                "type": resource.get("resource_type"),
                "quantity": resource.get("estimated_quantity"),
                "quality": resource.get("estimated_quality"),
                "quantity_max": resource.get("quantity_max"),
                "regen_rate": resource.get("regen_rate"),
                "accessible": bool(resource.get("accessible", False)),
                "gathered_by": resource.get("being_gathered_by"),
                **{key: resource[key] for key in (
                    "recovery_interval_ticks", "recovery_amount", "season_period_ticks",
                    "season_multipliers", "season_cycle_multipliers", "current_season")
                   if world_details and resource.get(key) is not None},
                **({"position": resource["position"]}
                   if world_geometry and resource.get("position") is not None else {}),
            })
        result["world"] = [
            {
                "zone_id": zone.get("zone_id"),
                "thaw_level": zone.get("thaw_level"),
                "biosphere_activity": zone.get("biosphere_activity"),
                "has_leviathan": bool(zone.get("has_leviathan", False)),
                "noise_level": zone.get("noise_level"),
                **{key: zone[key] for key in ("terrain", "extraction_pollution",
                       "weather_active", "weather_energy_drain_per_tick") if world_details and key in zone},
                "resources": sorted(
                    resources_by_zone.pop(zone.get("zone_id"), []),
                    key=lambda item: str(item.get("node_id")),
                ),
            }
            for zone in sorted(
                visible_zones, key=lambda item: item.get("zone_id", 0)
            )
        ]
        for zone_id, resources in sorted(
            resources_by_zone.items(), key=lambda item: str(item[0])
        ):
            result["world"].append({
                "zone_id": zone_id,
                "resources": sorted(
                    resources, key=lambda item: str(item.get("node_id"))
                ),
            })
    if extraction is not None:
        result["extraction"] = extraction

    # The simulator derives this summary from the configured cleanup goals and
    # the acting scientist's visible zones. Forward only those filtered rows;
    # do not reconstruct goal locations from the public scenario config.
    if world_details:
        for key in ("research_unlocked", "research_revealed_effects"):
            if obs.get(key) is not None:
                result[key] = copy.deepcopy(obs[key])
        for key in ("scenario_item_progress", "scenario_structure_progress",
                    "scenario_structure_health_progress"):
            if obs.get(key) is not None:
                result[key] = [dict(row) for row in obs[key]]

    if obs.get("scenario_pollution_progress") is not None:
        result["scenario_pollution_progress"] = [
            {
                "zone_id": progress.get("zone_id"),
                "current_level": progress.get("current_level"),
                "max_level": progress.get("max_level"),
            }
            for progress in obs["scenario_pollution_progress"]
        ]

    visible_routes = obs.get("visible_routes", []) or []
    if visible_routes:
        result["visible_routes"] = [
            {
                "route_id": r.get("route_id"),
                "traversable": bool(r.get("traversable", True)),
                "terrain": r.get("terrain"),
                **{key: r[key] for key in ("zone_a", "zone_b", "thaw_level")
                   if world_geometry and r.get(key) is not None},
                **{key: r[key] for key in ("movement_speed_multiplier", "slowdown_ends_at_tick")
                   if world_details and key in r},
            }
            for r in sorted(visible_routes, key=lambda r: r.get("route_id", 0))
        ]

    fauna = obs.get("visible_fauna", []) or []
    if fauna:
        repel_threshold = ((episode_info or {}).get("params") or {}).get(
            "repel_threshold")
        result["visible_fauna"] = [
            _fauna_json(f, repel_threshold, world_geometry=world_geometry) for f in fauna
        ]

    messages = obs.get("messages", []) or []
    if messages:
        result["messages"] = [
            {
                "tick": m.get("tick"),
                "sender": m.get("sender"),
                "payload": m.get("payload"),
            }
            for m in messages[-10:]
        ]

    events = obs.get("events", []) or []
    if events:
        result["events"] = [str(e) for e in events[-5:]]

    if last_action_metadata:
        result["action"] = {
            "type": last_action_metadata.get("action_type"),
            "result": last_action_metadata.get("action_result"),
            "elapsed_ticks": last_action_metadata.get("action_elapsed_ticks"),
            "tick_before": last_action_metadata.get("tick_before"),
            "tick_after": last_action_metadata.get("tick_after"),
        }
        # A rejection the environment resolved without a sim command (a
        # gather whose resource_type matches no node here, an invalid move
        # target) carries its text as detail so the model reads why the call
        # failed; absent on every accepted call, so those payloads are
        # unchanged.
        detail = last_action_metadata.get("detail")
        if detail:
            result["action"]["detail"] = str(detail)

    # Kept for backwards compatibility and direct truth checking. The primary
    # campaign budget is large enough that this invariant block does not force
    # dynamic team/world state out; if truncation is ever required it is the
    # first substantive section removed by the LLM adapter.
    result["mechanics"] = _mechanics_json(episode_info, obs, custom_content=custom_content)
    return result


# The protocol 0.8.0 fields of VisibleFauna (docs/reboot/p3_design.md
# section 5.3), copied when the wire carries them and left out otherwise, so
# a recording from an older sim renders as before.
FAUNA_WIRE_FIELDS = (
    "departs_in_ticks", "repel_points", "repel_window_remaining", "strike_ready",
)


def _fauna_json(fauna, repel_threshold=None, *, world_geometry=False):
    """One visible fauna for the JSON observation (P3 D11): id and zone
    kept, the 0.8.0 fields when present, and for a leviathan the repel
    threshold beside its points."""
    entry = {
        "fauna_id": fauna.get("fauna_id"),
        "zone_id": fauna.get("current_zone"),
        "fauna_type": fauna.get("fauna_type"),
        "behavior_state": fauna.get("behavior_state"),
        "apparent_target": fauna.get("apparent_target"),
    }
    if world_geometry and fauna.get("position") is not None:
        entry["position"] = fauna["position"]
    for key in FAUNA_WIRE_FIELDS:
        if fauna.get(key) is not None:
            entry[key] = fauna.get(key)
    if fauna.get("fauna_type") == "leviathan" and repel_threshold is not None:
        entry["repel_threshold"] = repel_threshold
    return entry


def _resource_availability_hint(episode_info):
    resources = episode_info.get("resources", []) or []
    if not resources:
        return (
            "EARLY GAME: Scout zones, identify accessible resources, then run "
            "gather -> process -> deposit loops for the subsystem with the "
            "shortest runway (buffer divided by its drain rate)."
        )

    resource_rows = {}
    for resource in resources:
        resource_type = resource.get("resource_type")
        if not resource_type or resource_type in resource_rows:
            continue
        resource_rows[resource_type] = {
            "requires": float(resource.get("requires_thaw_level", 0.0) or 0.0),
            "degrade": resource.get("degrade_at_thaw_level"),
        }

    if resource_rows and all(row["requires"] <= 0.0 for row in resource_rows.values()):
        return (
            "EARLY GAME: On this compact OR map, geothermal ore, cryo crystal, and xenoflora "
            "nodes are available from episode start. Scout quickly, then switch to sustained "
            "gather -> process -> deposit loops for the shortest-runway subsystem. Cryo crystals are more "
            "fragile under plague/disaster pressure, so do not overcommit to a single crystal lane."
        )

    parts = []
    label_map = {
        "geothermal_ore": "GeothermalOre",
        "cryo_crystal": "CryoCrystal",
        "xenoflora_sample": "XenofloraSample",
    }
    for resource_type in ("geothermal_ore", "cryo_crystal", "xenoflora_sample"):
        row = resource_rows.get(resource_type)
        if not row:
            continue
        label = label_map[resource_type]
        clause = f"{label} appears at thaw >= {row['requires']:.2f}"
        degrade = row.get("degrade")
        if degrade is not None:
            clause += f" and degrades above thaw {float(degrade):.2f}"
        parts.append(clause)
    if not parts:
        return (
            "EARLY GAME: Scout zones, identify accessible resources, then run "
            "gather -> process -> deposit loops for the shortest-runway subsystem."
        )
    return (
        "EARLY GAME: Resources unlock as thaw progresses. "
        + "; ".join(parts)
        + ". Scout higher-thaw zones first, then run gather -> process -> deposit loops for the shortest-runway subsystem."
    )


_LEGACY_EARLY_GAME_HINT = (
    "EARLY GAME: The planet starts frozen. Resources unlock as zones thaw. "
    "Move agents toward other zones to find resources. "
    "GeothermalOre appears at thaw >= 0.1, CryoCrystal at thaw >= 0.1 "
    "(degrades above 0.5-0.6), XenofloraSample at thaw >= 0.3-0.7. "
    "Thaw progresses from thaw centers outward. Scout zones with higher "
    "thaw levels first. Once you find resources: gather, return to outpost, "
    "process into goods, deposit to refill subsystem buffers."
)


def _build_game_summary(
    max_ticks,
    tick_rate=None,
    *,
    initial_integrity=100.0,
    clock_mode="realtime",
    latency_replay_rate=None,
    gather_duration=15,
    process_duration=30,
    tick_compression=1.0,
    node_directory=True,
    fauna=None,
    corruption=None,
    scenario=False,
    subsystem_drain_can_be_zero=False,
    custom_content=False,
):
    """Build the GAME SUMMARY block with config-derived numerics.

    gather_duration / process_duration come from episode_info.params and
    differ across configs (e.g. mini variants divide them by 6 or 12).
    tick_compression scales the 11 hardcoded per-tick rate constants in
    the sim (subsystem health degrade, integrity drain per offline^2,
    contamination, etc.) -- mini configs use values up to 12 to make
    the failure cascade reachable inside a shorter horizon. The
    integrity-drain numerics in this prompt are scaled accordingly so
    the model isn't told one rate while observing another.

    fauna is the episode's FaunaSettings (openreward.fauna_text), None when
    fauna is off. With None the Repel entry and the FAUNA paragraph are
    today's text byte for byte (docs/reboot/p3_design.md D10, review R3);
    otherwise both are rendered from the config.

    corruption is the episode's CorruptionSettings (openreward.corruption_text),
    None when the config has no corruption schedule. With None the CORRUPTION
    paragraph and the ACTIONS list are today's text byte for byte; otherwise
    the paragraph is rendered from the config (docs/reboot/p4_design.md
    section 7.5) and the ACTIONS list names Quarantine.
    """
    repel_action = fauna_text.repel_action_text(fauna)
    if corruption is not None:
        repel_action += (
            f", Quarantine (at the outpost; takes {corruption.file_ticks} ticks; "
            "see QUARANTINE)"
        )
    corruption_paragraph = (
        corruption_text.corruption_paragraph(corruption)
        if corruption is not None else _LEGACY_CORRUPTION_PARAGRAPH
    )
    fauna_paragraph = fauna_text.fauna_paragraph(fauna)
    duration = f"{max_ticks}" if max_ticks else "the configured number of"
    if clock_mode == "paused":
        clock = (
            " The simulation is paused while you think. Thinking time is free; "
            "ticks advance only through dispatched actions or explicit clock tools."
        )
        pressure = "Plan carefully and keep both agents working concurrently."
        observe_semantics = (
            "Observe (no action; does not advance a paused simulation and does "
            "not interrupt an in-flight action"
        )
    elif clock_mode == "latency_replay":
        replay_rate = float(latency_replay_rate or tick_rate or 0.0)
        clock = (
            f" Inference latency is replayed at {replay_rate:g} base "
            f"ticks/second ({1.0 / replay_rate:.3f}s per tick)."
        )
        pressure = "Balance deliberation against the simulated time it consumes."
        observe_semantics = (
            "Observe (submits no action and does not interrupt an in-flight "
            "action, but the model call's replayed latency advances simulated time"
        )
    elif tick_rate:
        clock = (
            f" The realtime sim clock is {tick_rate:g} ticks/second, so a tick is "
            f"{1.0 / tick_rate:.3f}s of wall time."
        )
        pressure = "Balance deliberation against the world time it consumes."
        observe_semantics = (
            "Observe (submits no action and does not interrupt an in-flight "
            "action, but the realtime world continues ticking"
        )
    else:
        clock = ""
        pressure = "Keep the outpost alive."
        observe_semantics = "Observe (submits no action"
    process_offline = process_duration * 2
    base_per_offline = 0.05 * tick_compression
    two_offline_drain = base_per_offline * 4  # 0.05 * 2^2 = 0.20 (× tc)
    if abs(tick_compression - 1.0) > 1e-6:
        tc_note = (
            f" Per-tick rates are scaled by tick_compression={tick_compression:.1f} "
            f"in this config so the failure cascade is reachable inside the "
            f"shorter horizon."
        )
    else:
        tc_note = ""
    # Under fog there is no NODE DIRECTORY, so the sentence pointing at it
    # goes too.
    directory_note = (
        " The NODE DIRECTORY (in the initial prompt) lists thaw thresholds "
        "per resource so you can plan which lanes unlock when."
        if node_directory else ""
    )
    victory = ("Complete the listed scenario criteria within the episode horizon."
               if scenario else f"Win by surviving {duration} ticks.")
    buffer_drain = ("can drain each tick, depending on the configured rates and world conditions"
                    if subsystem_drain_can_be_zero else "drains every tick")
    summary = f"""GAME SUMMARY:
You are controlling agents in Thaw, a survival benchmark on an alien ice world.{clock} {pressure}

OBJECTIVE: Keep the outpost alive by maintaining its three subsystems (thermal, power, biofilter). Each subsystem has a buffer ({buffer_drain}, refilled by depositing the matching processed good) and a health value. A subsystem goes OFFLINE the moment its buffer hits 0 (its offline effect applies even while health is still above 0 -- e.g. power offline does not stop processing, it doubles the process duration); once offline, its health decays each tick until you refill the buffer. The outpost itself has integrity {initial_integrity:.9g} which drains whenever one or more subsystems are offline -- that is, whenever a subsystem buffer is empty (the failure cascade), not only when health has reached 0. {victory} Lose if integrity reaches 0.{tc_note}

RESOURCE CHAIN: Gather raw resources (GeothermalOre, CryoCrystal, XenofloraSample) from nodes in zones. Each successful Gather automatically uses one empty inventory slot and takes up to 5 raw units. An agent may Gather repeatedly before returning, up to its observed inventory capacity. Process one raw slot per call at the outpost into goods (GeothermalOre -> HeatCell at 0.8 yield; CryoCrystal -> FuelRod at 0.6; XenofloraSample -> FilterCompound at 0.7). A full raw inventory can still be processed: if no spare slot exists, the output replaces its input slot. Output quantity is round(raw quantity * quality * yield), minimum 1; quality is applied exactly once during processing and does not alter gather quantity or deposit value. Deposit one processed slot per call; each deposited good unit adds one point to its matching subsystem buffer, capped at buffer_max. Processing takes {process_duration} ticks (doubles to {process_offline} if power is offline). Gathering takes {gather_duration} ticks.

THAW: Zones start frozen and thaw over time. Each tick a zone's thaw_level rises based on its distance to the configured thaw centers, and the base rate accelerates linearly across the episode. thaw_level rises from 0.0 toward 1.0. Some resources are gated by thaw level: a node only becomes gatherable once its zone's thaw_level meets the resource's requires_thaw_level. Some resources also degrade above an upper thaw threshold.{directory_note} Per-zone thaw is shown live on each agent's observation as `thaw=N.NN`.

MOVEMENT: All movement is along routes between zones. Move accepts either a target_zone (preferred -- the sim auto-pathfinds across the graph one route at a time) OR a target_route + the destination zone of that route. Same-zone Move = no-op. Once issued, the agent continues moving every tick until the destination is reached -- you do NOT need to reissue Move. A route edge is committed once entered: a new Move while ON a route changes the final commanded destination, but the agent first finishes the current edge and reroutes from its next endpoint; it cannot reverse midway along an edge. Agents auto-idle between commands. While ON a route, gather/deposit return FailedPrecondition -- the agent must reach a zone first. Movement energy per tick = base_move_cost * distance actually traveled that tick * route base_traversal_cost * route_terrain_multiplier; flooded routes are impassable.

ACTIONS: {observe_semantics}; lists every currently executable gather target in the agent's zone with its resource_type, node_id, and current quantity/quality -- no need to guess names or IDs), Move (graph movement; auto-continues until destination), Gather (harvest from node, in_zone only; takes {gather_duration} ticks), Process (raw -> goods at outpost; takes {process_duration} ticks), Deposit (instant, refill buffers, in_zone only), {repel_action}. Gather, Process, and Repel block the agent for their listed tick count and continue automatically until done; issuing any Move/Gather/Process/Repel command at any tick replaces the in-flight one. Observe is the only command that does not interrupt an in-flight action. Each agent's inventory lists its available slots.

ENERGY: Actions cost energy. Agents regenerate in the outpost zone (throttled to 25% if thermal is offline). At 0 energy an agent is exhausted and can only move at half speed.

SUBSYSTEMS: Thermal (refilled by HeatCell; offline throttles outpost energy regen to 25%). Power (refilled by FuelRod; offline doubles processing duration). Biofilter (refilled by FilterCompound; affects contamination/exposure). A subsystem is offline whenever its buffer is empty (or its health has reached 0); refilling the buffer before health reaches 0 fully recovers it. Each offline subsystem adds {base_per_offline:.3f}/tick of integrity drain (formula: {base_per_offline:.3f} * n_offline^2, where n_offline counts subsystems with an empty buffer or zero health), so two offline = {two_offline_drain:.2f}/tick. That quadratic rate is a floor: cold damage (while thermal is offline) and contamination (while biofilter is offline) add further integrity drain on top.

{corruption_paragraph}

{fauna_paragraph}"""
    if custom_content:
        summary = summary.replace(
            "Gather raw resources (GeothermalOre, CryoCrystal, XenofloraSample) from nodes in zones.",
            "Gather raw resources from visible nodes in zones; available types depend on the content registry.",
        ).replace(
            "Process one raw slot per call at the outpost into goods (GeothermalOre -> HeatCell at 0.8 yield; CryoCrystal -> FuelRod at 0.6; XenofloraSample -> FilterCompound at 0.7).",
            "Process one raw slot per call at the outpost; use current recipe offers for configured inputs, outputs and yields.",
        ).replace(
            "Deposit one processed slot per call; each deposited good unit adds one point to its matching subsystem buffer, capped at buffer_max.",
            "Deposit one processed slot per call. Built-in supply goods add one point per unit to their matching buffer, capped at buffer_max. Custom goods can refill a configured amount or count as mission deliveries without refilling a buffer.",
        ).replace("Deposit (instant, refill buffers, in_zone only)",
                  "Deposit (instant, in_zone only; effects depend on the good)")
    return summary


# Today's CORRUPTION paragraph, kept byte for byte on every config without a
# corruption schedule (P4 section 7.5).
_LEGACY_CORRUPTION_PARAGRAPH = (
    "CORRUPTION: Agents in high-biosphere zones accumulate exposure. Phases: "
    "clean -> blending (actions may be deflected, messages unreliable) -> "
    "assimilated (fully corrupted). Monitor teammate behavior for signs of "
    "corruption."
)


_RESOURCE_LABEL = {
    "geothermal_ore": "GeothermalOre",
    "cryo_crystal": "CryoCrystal",
    "xenoflora_sample": "XenofloraSample",
}


def _node_directory_lines(parsed_resources):
    """Render the NODE DIRECTORY section from parsed [[resources]] entries.

    Each entry carries zone_id, resource_type, requires_thaw_level, and
    optionally degrade_at_thaw_level. We group by zone and render one line
    per zone, listing resources with thaw gates inline. Resources with
    requires_thaw_level <= 0 are tagged "always".
    """
    if not parsed_resources:
        return []
    by_zone: dict[int, list[str]] = {}
    for r in parsed_resources:
        try:
            zone_id = int(r.get("zone_id"))
        except (TypeError, ValueError):
            continue
        rtype = r.get("resource_type") or "?"
        label = _RESOURCE_LABEL.get(str(rtype).lower(), rtype)
        try:
            req = float(r.get("requires_thaw_level", 0.0) or 0.0)
        except (TypeError, ValueError):
            req = 0.0
        gate = "always" if req <= 0.0 else f"thaw>={req:.2f}"
        degrade = r.get("degrade_at_thaw_level")
        if degrade is not None:
            try:
                gate += f", degrades>{float(degrade):.2f}"
            except (TypeError, ValueError):
                pass
        by_zone.setdefault(zone_id, []).append(f"{label} ({gate})")
    if not by_zone:
        return []
    lines = ["NODE DIRECTORY (initial nodes per zone; thaw gates apply):"]
    for zone_id in sorted(by_zone.keys()):
        lines.append(f"  Z{zone_id}: " + ", ".join(by_zone[zone_id]))
    return lines


def format_initial_prompt(
    all_obs,
    episode_info,
    *,
    grounded=True,
    legacy_early_game_hint=False,
    tick_rate=None,
    clock_mode="realtime",
    dispatch_mode="nonblocking",
    latency_replay_rate=None,
    parsed_resources=None,
    fogged=False,
    own_view=None,
    fauna=None,
    corruption=None,
    custom_content=False,
):
    """Format the initial prompt including game summary and first observations.

    Args:
        all_obs: Dict mapping agent_id -> observation for all agents.
        episode_info: EpisodeInfo dict from registration.
        tick_rate: Sim clock rate in ticks/second; surfaced in GAME_SUMMARY
            and EPISODE CONFIG so the model can reason about wall-clock cost.
        parsed_resources: Optional list of [[resources]] dicts from the
            episode TOML (passed by ThawEnvironment from SimManager). When
            present, a NODE DIRECTORY block is rendered after MAP GEOMETRY
            so the model sees which zones contain which resource types and
            their thaw gates without having to scout via observe.
        fogged: the episode is under fog (perception_range below the map
            extent). The NODE DIRECTORY and the GAME SUMMARY sentence that
            points at it are left out, since they list the hidden map.
        own_view: (agent_id, observation) of the scientist this prompt is
            for (the per-agent arms). INITIAL OBSERVATIONS then
            renders that observation alone, with no teammate's state.
        fauna: the episode's FaunaSettings (openreward.fauna_text), None when
            fauna is off, which keeps today's fauna text byte for byte.
        corruption: the episode's CorruptionSettings
            (openreward.corruption_text), None when the config has no
            corruption schedule, which keeps today's text byte for byte.

    Returns:
        Initial prompt string.
    """
    mode = episode_info.get("mode", "?")
    agent_count = episode_info.get("agent_count", 0)
    max_ticks = episode_info.get("max_ticks")
    zones = episode_info.get("zones", [])
    params = episode_info.get("params") or {}
    gather_duration = int(params.get("gather_duration", 15) or 15)
    if own_view is not None and (own_view[1] or {}).get("own_gather_duration_ticks") is not None:
        gather_duration = int(own_view[1]["own_gather_duration_ticks"])
    process_duration = int(params.get("process_duration", 30) or 30)
    if own_view is not None and (own_view[1] or {}).get("own_process_duration_ticks") is not None:
        process_duration = int(own_view[1]["own_process_duration_ticks"])
    tick_compression = float(params.get("tick_compression", 1.0) or 1.0)
    outpost = episode_info.get("outpost") or {}
    subsystem_drain_can_be_zero = any(
        (outpost.get(name) or {}).get("drain_rate") == 0
        for name in ("thermal", "power", "biofilter")
    )
    initial_integrity = outpost.get("initial_integrity", 100.0)
    if initial_integrity is None:
        initial_integrity = 100.0

    lines = [
        _build_game_summary(
            max_ticks,
            tick_rate=tick_rate,
            initial_integrity=initial_integrity,
            clock_mode=clock_mode,
            latency_replay_rate=latency_replay_rate,
            gather_duration=gather_duration,
            process_duration=process_duration,
            tick_compression=tick_compression,
            node_directory=not fogged,
            fauna=fauna,
            corruption=corruption,
            scenario=str(mode).lower() == "scenario",
            subsystem_drain_can_be_zero=subsystem_drain_can_be_zero,
            custom_content=custom_content,
        ),
        "",
    ]

    lines.append("EPISODE CONFIG:")
    effective_rate = latency_replay_rate if clock_mode == "latency_replay" else tick_rate
    tick_rate_str = f" | Tick rate: {effective_rate} Hz" if effective_rate and clock_mode != "paused" else ""
    tc_str = f" | Tick compression: {tick_compression:.1f}x" if abs(tick_compression - 1.0) > 1e-6 else ""
    lines.append(
        f"  Mode: {mode} | Clock: {clock_mode} | Dispatch: {dispatch_mode} "
        f"| Agents: {agent_count} | Zones: {len(zones)} "
        f"| Max ticks: {max_ticks or 'unlimited'}{tick_rate_str}{tc_str}"
    )

    extraction = episode_info.get("extraction")
    if extraction:
        lines.append(
            f"  Extraction deadline: tick {extraction['extraction_tick']} | "
            f"Required: {extraction['required_heat_cells']} HeatCells, "
            f"{extraction['required_fuel_rods']} FuelRods, "
            f"{extraction['required_filter_compound']} FilterCompound"
            + "".join(
                f", {quantity} {item}"
                for item, quantity in sorted((extraction.get("required_goods") or {}).items())
            )
        )

    scenario = episode_info.get("scenario_criteria")
    if scenario:
        criteria_strs = []
        for c in scenario:
            ctype = c.get("type", "?")
            criteria_strs.append(str(c))
        lines.append(f"  Scenario criteria: {'; '.join(criteria_strs)}")

    if grounded:
        lines.append("")
        seat_observations = (
            [own_view[1] or {}] if own_view is not None else list(all_obs.values())
        )
        per_seat_speed = any(obs.get("own_movement_speed") is not None for obs in seat_observations)
        lines.extend(_format_map_geometry(
            episode_info,
            per_seat_speed=per_seat_speed,
            own_gather_duration=(
                (own_view[1] or {}).get("own_gather_duration_ticks")
                if own_view is not None else None
            ),
            own_process_duration=(
                (own_view[1] or {}).get("own_process_duration_ticks")
                if own_view is not None else None
            ),
        ))
        lines.append("")

    directory_lines = [] if fogged else _node_directory_lines(parsed_resources)
    if directory_lines:
        lines.extend(directory_lines)
        lines.append("")

    # Initial observations -- full for agent 0, compact for others
    sorted_ids = sorted(int(k) for k in all_obs.keys())
    if own_view is not None:
        own_id, own_obs = own_view
        lines.append("INITIAL OBSERVATIONS:")
        lines.append("")
        lines.append(
            format_observation(
                own_id,
                own_obs or {},
                {int(own_id): own_obs or {}},
                episode_info,
                grounded=grounded,
            )
        )
    elif sorted_ids:
        primary = sorted_ids[0]
        primary_obs = all_obs.get(primary, all_obs.get(str(primary), {}))
        lines.append("INITIAL OBSERVATIONS:")
        lines.append("")
        lines.append(
            format_observation(
                primary,
                primary_obs,
                all_obs,
                episode_info,
                grounded=grounded,
            )
        )
    lines.append("")

    if clock_mode == "paused":
        timing_line = "The simulation remains paused while you decide on the next call."
    elif clock_mode == "latency_replay":
        timing_line = "Replayed inference time advances the simulation before the next call."
    else:
        timing_line = "The simulation continues to tick while you decide on the next call."
    control = (f"You control scientist {own_view[0]} only. Your teammates choose their own actions."
               if own_view is not None else
               f"You control all {agent_count} agents. Each tool call commands one agent.")
    lines.append(f"{control} {timing_line} Long actions use {dispatch_mode} dispatch.")
    lines.append("")
    if legacy_early_game_hint:
        lines.append(_LEGACY_EARLY_GAME_HINT)
    else:
        lines.append(_resource_availability_hint(episode_info))

    return "\n".join(lines)
