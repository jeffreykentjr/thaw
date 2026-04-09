"""Observation formatting for Thaw OpenReward environment.

Converts raw JSON observations into structured text for LLM consumption.
"""

import math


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


def _format_available_actions(aa, agent_pos, *, include_send_message=False):
    """Format available actions block."""
    lines = []

    # Gather targets -- truncate to 5 nearest
    gather_targets = aa.get("can_gather", [])
    if gather_targets and agent_pos:
        ax, ay = agent_pos
        gather_targets = sorted(
            gather_targets,
            key=lambda g: _distance(ax, ay, g["position"]["x"], g["position"]["y"]),
        )
        gather_targets = gather_targets[:5]
    for g in gather_targets:
        p = g["position"]
        lines.append(
            f"    gather: node_{g['node_id']} {g['resource_type']} "
            f"at ({p['x']:.1f},{p['y']:.1f}) "
            f"qty={g['estimated_quantity']:.0f} q={g['estimated_quality']:.1f}"
        )

    # Process targets
    for pt in aa.get("can_process", []):
        p = pt["position"]
        slots_str = ", ".join(str(s) for s in pt.get("processable_inventory_slots", []))
        lines.append(
            f"    process: station_{pt['station_id']} "
            f"at ({p['x']:.1f},{p['y']:.1f}) "
            f"slots={pt.get('open_slots', 0)} open, "
            f"can process slots [{slots_str}]"
        )

    # Deposit targets
    for dt in aa.get("can_deposit", []):
        p = dt["position"]
        accepts = ", ".join(dt.get("accepts", []))
        slots_str = ", ".join(str(s) for s in dt.get("depositable_inventory_slots", []))
        lines.append(
            f"    deposit: {dt['target_type']} "
            f"at ({p['x']:.1f},{p['y']:.1f}) "
            f"accepts {accepts} -- depositable slots [{slots_str}]"
        )

    # Move
    lines.append(f"    move: can_move={aa.get('can_move', False)}")

    # Build
    build = aa.get("can_build")
    if build:
        parts = []
        for b in build.get("buildable", []):
            afford = "yes" if b.get("can_afford") else "no"
            parts.append(f"{b['structure_type']} (cost={b['material_cost']}, afford={afford})")
        lines.append(f"    build: {', '.join(parts)}")

    # Repair
    for rt in aa.get("can_repair", []):
        p = rt["position"]
        lines.append(
            f"    repair: {rt['structure_type']} id={rt['structure_id']} "
            f"at ({p['x']:.1f},{p['y']:.1f}) health={rt['health_fraction']:.0%}"
        )

    # Repel
    repel = aa.get("can_repel")
    if repel and repel.get("in_leviathan_zone"):
        lines.append(
            f"    repel: leviathan in zone {repel.get('leviathan_zone')} "
            f"({repel.get('current_repel_points', 0)}/{repel.get('repel_threshold', 0)} points, "
            f"{repel.get('ticks_remaining_in_window', '?')} ticks left in window)"
        )

    if include_send_message:
        msg_info = aa.get("can_send_message")
        if msg_info:
            agents_str = ", ".join(str(a) for a in msg_info.get("agents_in_comm_range", []))
            lines.append(
                f"    send_message: bandwidth={msg_info.get('bandwidth_remaining', 0)}, "
                f"agents in range: [{agents_str}]"
            )

    return "\n".join(lines)


def _format_fauna(fauna_list):
    """Summarize visible fauna by type and behavior."""
    if not fauna_list:
        return "(none)"
    groups = {}
    for f in fauna_list:
        ftype = f.get("fauna_type", "unknown")
        behavior = f.get("behavior_state", "unknown")
        target = f.get("apparent_target")
        key = (ftype, behavior, target)
        groups[key] = groups.get(key, 0) + 1

    parts = []
    for (ftype, behavior, target), count in groups.items():
        desc = f"{count} {ftype} ({behavior}"
        if target is not None:
            desc += f" agent_{target}"
        desc += ")"
        parts.append(desc)
    return ", ".join(parts)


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
        # Flat dict fallback (externally tagged might have type field)
        ptype = payload.get("type", "")
        if ptype:
            return f"{ptype}: {payload}"
    return str(payload)


def _format_coord(x, y):
    return f"({float(x):.1f}, {float(y):.1f})"


def _iter_sorted_zones(episode_info):
    zones = episode_info.get("zones", []) or []
    return sorted(zones, key=lambda zone: zone.get("zone_id", 0))


def _format_map_geometry(episode_info):
    """Summarize global map geometry and action scale for grounding."""
    outpost = (episode_info.get("outpost") or {}).get("position") or {}
    params = episode_info.get("params") or {}
    perception_range = float(episode_info.get("perception_range", 0.0) or 0.0)
    move_speed = float(params.get("movement_speed", 0.0) or 0.0)
    gather_range = float(params.get("gather_range", 0.0) or 0.0)
    interact_range = float(params.get("interact_range", 0.0) or 0.0)

    lines = ["MAP GEOMETRY:"]
    lines.append(
        "  Coordinates are world units on a compact map. "
        f"Outpost is at {_format_coord(outpost.get('x', 0.0), outpost.get('y', 0.0))}."
    )
    lines.append(
        f"  Action scale: move_speed={move_speed:.3f} units/tick | "
        f"gather_range={gather_range:.1f} | interact_range={interact_range:.1f} | "
        f"perception_range={perception_range:.1f}"
    )

    zone_parts = []
    for zone in _iter_sorted_zones(episode_info):
        pos = zone.get("position") or {}
        zone_parts.append(
            f"Z{zone.get('zone_id', '?')} center={_format_coord(pos.get('x', 0.0), pos.get('y', 0.0))} "
            f"r={float(zone.get('radius', 0.0) or 0.0):.1f}"
        )
    if zone_parts:
        lines.append("  Zones: " + " | ".join(zone_parts))

    routes = episode_info.get("routes", []) or []
    if routes:
        route_parts = []
        for route in sorted(routes, key=lambda route: route.get("route_id", 0))[:8]:
            route_parts.append(
                f"R{route.get('route_id', '?')}: Z{route.get('zone_a', '?')}<->Z{route.get('zone_b', '?')}"
            )
        lines.append("  Routes: " + " | ".join(route_parts))

    return lines


def format_observation(
    agent_id,
    obs,
    all_obs,
    episode_info,
    last_command_tick=None,
    *,
    grounded=True,
    include_send_message=False,
):
    """Render a structured text observation for the LLM.

    Args:
        agent_id: The agent being commanded.
        obs: This agent's observation dict.
        all_obs: Dict mapping agent_id (int or str) -> observation for all agents.
        episode_info: EpisodeInfo dict from registration.
        last_command_tick: Tick of last command, or None for the first observation.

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

    if grounded:
        lines.extend(_format_map_geometry(episode_info))
        lines.append("")

    # -- Self state --
    ss = obs.get("self_state") or {}
    pos = ss.get("position", {})
    x = pos.get("x", 0.0)
    y = pos.get("y", 0.0)
    zone_id = ss.get("current_zone", "?")
    terrain = ss.get("zone_terrain", "?")
    thaw = ss.get("zone_thaw_level", 0.0)
    energy = ss.get("energy", 0.0)
    max_energy = ss.get("max_energy", 100.0)

    lines.append(f"AGENT {agent_id} (you commanded this agent):")
    lines.append(
        f"  Position ({x:.1f}, {y:.1f}) | Zone {zone_id} ({terrain}, thaw={thaw:.2f}) "
        f"| Energy {energy:.0f}/{max_energy:.0f}"
    )
    outpost = (episode_info.get("outpost") or {}).get("position") or {}
    dist_to_outpost = _distance(x, y, outpost.get("x", 0.0), outpost.get("y", 0.0))
    if grounded:
        lines.append(
            f"  Relative to outpost: {_format_coord(x - outpost.get('x', 0.0), y - outpost.get('y', 0.0))} "
            f"| Distance to outpost {dist_to_outpost:.1f}"
        )

    inventory = ss.get("inventory", [])
    lines.append(f"  Inventory: {_format_inventory(inventory)}")

    # Last action
    lao = obs.get("last_action_outcome")
    if lao:
        action_exec = lao.get("action_executed", {})
        atype = action_exec.get("action_type", "?")
        result = lao.get("result", "?")
        detail = lao.get("detail", "")
        detail_str = f" {detail}" if detail else ""
        lines.append(f"  Last Action: {atype} -> {result}{detail_str}")
    else:
        lines.append("  Last Action: (none)")

    corruption = ss.get("corruption_phase", "clean")
    exposure = ss.get("biosphere_exposure", 0.0)
    lines.append(f"  Corruption: {corruption} | Biosphere exposure: {exposure:.2f}")

    # Available actions
    aa = obs.get("available_actions", {})
    agent_pos = (x, y) if ss else None
    lines.append("  Available:")
    lines.append(
        _format_available_actions(
            aa,
            agent_pos,
            include_send_message=include_send_message,
        )
    )

    # Fauna
    fauna = obs.get("visible_fauna", [])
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
        opos = oss.get("position", {})
        ox = opos.get("x", 0.0)
        oy = opos.get("y", 0.0)
        oz = oss.get("current_zone", "?")
        oe = oss.get("energy", 0.0)
        ome = oss.get("max_energy", 100.0)
        ocorr = oss.get("corruption_phase", "?")
        olao = other.get("last_action_outcome")
        oaction = "idle"
        if olao:
            oa_exec = olao.get("action_executed", {})
            oaction = oa_exec.get("action_type", "idle")
        lines.append(
            f"  Agent {aid}: ({ox:.1f}, {oy:.1f}) Zone {oz} "
            f"| Energy {oe:.0f}/{ome:.0f} | {oaction} | {ocorr}"
        )

    # If no other agents found in all_obs, try visible_agents
    if len(all_agent_ids) <= 1:
        for va in obs.get("visible_agents", []):
            aid = va.get("agent_id", "?")
            vp = va.get("position", {})
            action = va.get("apparent_action", "?")
            exhausted = " (exhausted)" if va.get("is_exhausted") else ""
            lines.append(
                f"  Agent {aid}: ({vp.get('x', 0):.1f}, {vp.get('y', 0):.1f}) "
                f"| {action}{exhausted}"
            )

    lines.append("")

    # -- Base status --
    bs = obs.get("base_status", {})
    integrity = bs.get("integrity", 0.0)

    thermal = bs.get("thermal", {})
    power = bs.get("power", {})
    biofilter = bs.get("biofilter", {})

    def _sub_str(name, sub):
        buf = sub.get("buffer", 0.0)
        bmax = sub.get("buffer_max", 100.0)
        status = _subsystem_status_str(buf, bmax)
        return f"{name} {buf:.0f}/{bmax:.0f} ({status})"

    lines.append(
        f"BASE: Integrity {integrity:.0f}% "
        f"| {_sub_str('Thermal', thermal)} "
        f"| {_sub_str('Power', power)} "
        f"| {_sub_str('Biofilter', biofilter)}"
    )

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

    lines.append("")

    # -- Messages (truncate to 10 most recent) --
    messages = obs.get("messages", [])
    lines.append("MESSAGES RECEIVED:")
    if messages:
        if len(messages) > 10:
            lines.append(f"  ({len(messages)} total, showing 10 most recent)")
            messages = messages[-10:]
        for m in messages:
            sender = m.get("sender", "?")
            mtick = m.get("tick", "?")
            payload = m.get("payload", "")
            lines.append(f"  [tick {mtick}] Agent {sender}: {_format_message_payload(payload)}")
    else:
        lines.append("  (none this tick)")

    # -- Events (truncate to 5 most recent) --
    events = obs.get("events", [])
    if events:
        lines.append("")
        if len(events) > 5:
            events = events[-5:]
        event_strs = [str(e) for e in events]
        lines.append(f"EVENTS: {'; '.join(event_strs)}")

    return "\n".join(lines)


def _resource_availability_hint(episode_info):
    resources = episode_info.get("resources", []) or []
    if not resources:
        return (
            "EARLY GAME: Scout zones, identify accessible resources, then run "
            "gather -> process -> deposit loops to stabilize the lowest buffer."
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
            "gather -> process -> deposit loops for the lowest buffer. Cryo crystals are more "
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
            "gather -> process -> deposit loops to stabilize the lowest buffer."
        )
    return (
        "EARLY GAME: Resources unlock as thaw progresses. "
        + "; ".join(parts)
        + ". Scout higher-thaw zones first, then run gather -> process -> deposit loops to refill the lowest buffer."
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


_GAME_SUMMARY = """GAME SUMMARY:
You are controlling agents in Thaw, a cooperative survival benchmark on an alien ice world.

OBJECTIVE: Keep the outpost alive by maintaining its three subsystems (thermal, power, biofilter). Each drains its buffer every tick. When a buffer empties, that subsystem fails, causing cascading damage. If outpost integrity reaches 0, the episode ends in loss.

RESOURCE CHAIN: Gather raw resources (GeothermalOre, CryoCrystal, XenofloraSample) from nodes in zones. Process them at the outpost or field stations into goods (HeatCell, FuelRod, FilterCompound). Deposit goods into the outpost to refill subsystem buffers. Processing takes 30 ticks. Gathering takes 15 ticks.

ACTIONS: Move (continuous movement), Gather (harvest from node), Process (raw -> goods at station), Deposit (instant, refill buffers), Build (FieldStation for remote processing, CommRelay for comms), Repair (fix damaged structures), Repel (cooperative leviathan defense, needs 3 agents), SendMessage (coordinate with teammates), Noop (idle).

ENERGY: Actions cost energy. Agents regenerate in the outpost zone (if thermal works). At 0 energy an agent is exhausted and can only move at half speed.

SUBSYSTEMS: Thermal (HeatCell, affects integrity), Power (FuelRod, affects processing/comms/perception), Biofilter (FilterCompound, affects contamination/exposure). Priority: keep the most critical buffer from emptying.

CORRUPTION: Agents in high-biosphere zones accumulate exposure. Phases: clean -> blending (actions may be deflected, messages unreliable) -> assimilated (fully corrupted). Monitor teammate behavior for signs of corruption.

FAUNA: Grazers (attracted by harvesting noise, pack attacks), Stalkers (ambush stationary agents, hard to detect), Leviathans (zone-wide threat, requires 3 agents to repel cooperatively).

COMMUNICATION: Bandwidth-limited messaging. Use PositionReport, ResourceSighting, ThreatAlert, CoordinationRequest etc. to coordinate. CommRelays extend range.

In extraction mode, you must also stockpile HeatCells, FuelRods, and FilterCompound in the extraction depot before the deadline."""


def format_initial_prompt(
    all_obs,
    episode_info,
    *,
    grounded=True,
    include_send_message=False,
    legacy_early_game_hint=False,
):
    """Format the initial prompt including game summary and first observations.

    Args:
        all_obs: Dict mapping agent_id -> observation for all agents.
        episode_info: EpisodeInfo dict from registration.

    Returns:
        Initial prompt string.
    """
    lines = [_GAME_SUMMARY, ""]

    # Episode config summary
    mode = episode_info.get("mode", "?")
    agent_count = episode_info.get("agent_count", 0)
    max_ticks = episode_info.get("max_ticks")
    zones = episode_info.get("zones", [])

    lines.append("EPISODE CONFIG:")
    lines.append(f"  Mode: {mode} | Agents: {agent_count} | Zones: {len(zones)} | Max ticks: {max_ticks or 'unlimited'}")

    extraction = episode_info.get("extraction")
    if extraction:
        lines.append(
            f"  Extraction deadline: tick {extraction['extraction_tick']} | "
            f"Required: {extraction['required_heat_cells']} HeatCells, "
            f"{extraction['required_fuel_rods']} FuelRods, "
            f"{extraction['required_filter_compound']} FilterCompound"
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
        lines.extend(_format_map_geometry(episode_info))
        lines.append("")

    # Initial observations -- full for agent 0, compact for others
    sorted_ids = sorted(int(k) for k in all_obs.keys())
    if sorted_ids:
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
                include_send_message=include_send_message,
            )
        )
    lines.append("")

    lines.append(
        f"You control all {agent_count} agents. "
        "Each tool call commands one agent. "
        "Batch observations, plan sequences, then rapid-fire actions."
    )
    lines.append("")
    if legacy_early_game_hint:
        lines.append(_LEGACY_EARLY_GAME_HINT)
    else:
        lines.append(_resource_availability_hint(episode_info))

    return "\n".join(lines)
