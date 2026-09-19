"""Observation formatting for Thaw OpenReward environment.

Converts raw JSON observations into structured text for LLM consumption.
"""

import math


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
_GATHER_UNITS_PER_SUCCESS_MAX = 5
_DEPOSIT_BUFFER_UNITS_PER_ITEM = 1.0
_PROCESSING_RECIPES = {
    "GeothermalOre": {"output": "HeatCell", "yield_factor": 0.8},
    "CryoCrystal": {"output": "FuelRod", "yield_factor": 0.6},
    "XenofloraSample": {"output": "FilterCompound", "yield_factor": 0.7},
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


def _format_available_actions(aa):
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

    # Deposit targets
    for dt in aa.get("can_deposit", []):
        accepts = ", ".join(dt.get("accepts", []))
        slots_str = ", ".join(str(s) for s in dt.get("depositable_inventory_slots", []))
        lines.append(
            f"    deposit: {dt['target_type']} "
            f"accepts {accepts} -- depositable slots [{slots_str}]"
        )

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
    """Summarize global map geometry and operational constants for grounding."""
    outpost_data = episode_info.get("outpost") or {}
    outpost_zone_id = outpost_data.get("zone_id")
    params = episode_info.get("params") or {}
    move_speed = float(params.get("movement_speed", 0.0) or 0.0)
    base_move_cost = float(params.get("base_move_cost", 0.0) or 0.0)
    base_gather_cost = float(params.get("base_gather_cost", 0.0) or 0.0)
    base_process_cost = float(params.get("base_process_cost", 0.0) or 0.0)
    gather_duration = int(params.get("gather_duration", 0) or 0)
    process_duration = int(params.get("process_duration", 0) or 0)
    energy_regen_rate = float(episode_info.get("energy_regen_rate", 0.0) or 0.0)
    max_energy = float(episode_info.get("max_energy", 0.0) or 0.0)

    lines = ["MAP GEOMETRY:"]
    if outpost_zone_id is not None:
        lines.append(f"  Outpost is in Zone {outpost_zone_id}.")
    lines.append(
        f"  Action scale: move_speed={move_speed:.3f} units/tick "
        f"| gather={gather_duration} ticks "
        f"| process={process_duration} ticks "
        f"({process_duration * 2} if power offline)"
    )
    if max_energy or energy_regen_rate or base_move_cost:
        lines.append(
            f"  Energy: max={max_energy:.0f} "
            f"| regen={energy_regen_rate:.3f}/tick in outpost (x0.25 if thermal offline) "
            f"| base_move_cost={base_move_cost:.2f}/tick "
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
                f"  Movement: speed={move_speed:.3f} units/tick, "
                f"cost={base_move_cost:.2f} energy/tick "
                f"(scaled by route terrain multiplier; flooded routes are impassable)."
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

    # Available actions: only render the block when something interesting is
    # actionable. The trivial "move: can_move=True" line is dropped when there
    # are no gather/process/deposit/repel targets in scope, since the model
    # already knows it can move from the GAME SUMMARY.
    aa = obs.get("available_actions", {})
    available_text = _format_available_actions(aa)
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
        lines.append(
            f"  Agent {aid}: {ozone_str} "
            f"| Energy {oe:.0f}/{ome:.0f} | {oaction} | {ocorr}"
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


def _mechanics_json(episode_info):
    """Config-derived numeric reference block for the JSON observation.

    Every value is read from episode_info (params or top-level) and scaled
    exactly as the sim scales it, so the model is never told one rate while
    the sim runs another (#186/#187). The two sim-mirrored constants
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
    return {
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
        "resource_quality_effect": (
            "applied exactly once during processing; does not change gather "
            "quantity or deposit value"
        ),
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


def _available_actions_json(aa, *, location_kind=None):
    """Structured available-actions block. can_gather is truncated to 5
    entries in stable node_id order, mirroring the text surface."""
    in_zone = location_kind != "on_route"
    gather = sorted(
        (aa.get("can_gather", []) or []) if in_zone else [],
        key=lambda g: g.get("node_id", 0),
    )[:5]
    return {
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


def _team_json(agent_id, all_obs, obs):
    """Structured teammate roster, mirroring the text TEAM STATUS block."""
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
):
    """Render a structured JSON-serializable observation for the LLM path.

    This is the machine-readable counterpart to format_observation. It draws
    from the same structured state (self_state, base_status, available_actions,
    all_obs, episode_info) but emits a dict instead of prose so the model reads
    unambiguous fields instead of parsing text. format_observation is kept
    intact for every other consumer; this function is additive.

    Truth invariant (#186/#187): every numeric field under "mechanics" and the
    integrity-drain hint under "base" is derived from episode_info, scaled by
    tick_compression exactly as the sim scales it. No duration or rate literal
    is hardcoded here.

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
        ),
        "base": base,
        "team": _team_json(agent_id, all_obs, obs),
    }

    # The simulator already applies perception_range before emitting these
    # fields.  Surface that same map-wide state to the LLM so it is not given
    # less information than the scripted controllers (#237).
    visible_zones = obs.get("visible_zones", []) or []
    visible_resources = obs.get("visible_resources", []) or []
    if visible_zones or visible_resources:
        resources_by_zone = {}
        for resource in visible_resources:
            zone_id = resource.get("zone_id")
            resources_by_zone.setdefault(zone_id, []).append({
                "node_id": resource.get("node_id"),
                "type": resource.get("resource_type"),
                "quantity": resource.get("estimated_quantity"),
                "quality": resource.get("estimated_quality"),
                "quantity_max": resource.get("quantity_max"),
                "regen_rate": resource.get("regen_rate"),
                "accessible": bool(resource.get("accessible", False)),
                "gathered_by": resource.get("being_gathered_by"),
            })
        result["world"] = [
            {
                "zone_id": zone.get("zone_id"),
                "thaw_level": zone.get("thaw_level"),
                "biosphere_activity": zone.get("biosphere_activity"),
                "has_leviathan": bool(zone.get("has_leviathan", False)),
                "noise_level": zone.get("noise_level"),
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

    visible_routes = obs.get("visible_routes", []) or []
    if visible_routes:
        result["visible_routes"] = [
            {
                "route_id": r.get("route_id"),
                "traversable": bool(r.get("traversable", True)),
                "terrain": r.get("terrain"),
            }
            for r in sorted(visible_routes, key=lambda r: r.get("route_id", 0))
        ]

    fauna = obs.get("visible_fauna", []) or []
    if fauna:
        result["visible_fauna"] = [
            {
                "fauna_type": f.get("fauna_type"),
                "behavior_state": f.get("behavior_state"),
                "apparent_target": f.get("apparent_target"),
            }
            for f in fauna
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
    result["mechanics"] = _mechanics_json(episode_info)
    return result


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
    clock_mode="realtime",
    latency_replay_rate=None,
    gather_duration=15,
    process_duration=30,
    tick_compression=1.0,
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
    """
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
    return f"""GAME SUMMARY:
You are controlling agents in Thaw, a survival benchmark on an alien ice world.{clock} {pressure}

OBJECTIVE: Keep the outpost alive by maintaining its three subsystems (thermal, power, biofilter). Each subsystem has a buffer (drains every tick, refilled by depositing the matching processed good) and a health value. A subsystem goes OFFLINE the moment its buffer hits 0 (its offline effect applies even while health is still above 0 -- e.g. power offline does not stop processing, it doubles the process duration); once offline, its health decays each tick until you refill the buffer. The outpost itself has integrity 100 which drains whenever one or more subsystems are offline -- that is, whenever a subsystem buffer is empty (the failure cascade), not only when health has reached 0. Win by surviving {duration} ticks. Lose if integrity reaches 0.{tc_note}

RESOURCE CHAIN: Gather raw resources (GeothermalOre, CryoCrystal, XenofloraSample) from nodes in zones. Each successful Gather automatically uses one empty inventory slot and takes up to 5 raw units. An agent has four slots and may Gather repeatedly before returning. Process one raw slot per call at the outpost into goods (GeothermalOre -> HeatCell at 0.8 yield; CryoCrystal -> FuelRod at 0.6; XenofloraSample -> FilterCompound at 0.7). A full raw inventory can still be processed: if no spare slot exists, the output replaces its input slot. Output quantity is round(raw quantity * quality * yield), minimum 1; quality is applied exactly once during processing and does not alter gather quantity or deposit value. Deposit one processed slot per call; each deposited good unit adds one point to its matching subsystem buffer, capped at buffer_max. Processing takes {process_duration} ticks (doubles to {process_offline} if power is offline). Gathering takes {gather_duration} ticks.

THAW: Zones start frozen and thaw over time. Each tick a zone's thaw_level rises based on its distance to the configured thaw centers, and the base rate accelerates linearly across the episode. thaw_level rises from 0.0 toward 1.0. Some resources are gated by thaw level: a node only becomes gatherable once its zone's thaw_level meets the resource's requires_thaw_level. Some resources also degrade above an upper thaw threshold. The NODE DIRECTORY (in the initial prompt) lists thaw thresholds per resource so you can plan which lanes unlock when. Per-zone thaw is shown live on each agent's observation as `thaw=N.NN`.

MOVEMENT: All movement is along routes between zones. Move accepts either a target_zone (preferred -- the sim auto-pathfinds across the graph one route at a time) OR a target_route + the destination zone of that route. Same-zone Move = no-op. Once issued, the agent continues moving every tick until the destination is reached -- you do NOT need to reissue Move. A route edge is committed once entered: a new Move while ON a route changes the final commanded destination, but the agent first finishes the current edge and reroutes from its next endpoint; it cannot reverse midway along an edge. Agents auto-idle between commands. While ON a route, gather/deposit return FailedPrecondition -- the agent must reach a zone first. Per-tick energy on a route = base_traversal_cost * route_terrain_multiplier; flooded routes are impassable.

ACTIONS: {observe_semantics}; lists every currently executable gather target in the agent's zone with its resource_type, node_id, and current quantity/quality -- no need to guess names or IDs), Move (graph movement; auto-continues until destination), Gather (harvest from node, in_zone only; takes {gather_duration} ticks), Process (raw -> goods at outpost; takes {process_duration} ticks), Deposit (instant, refill buffers, in_zone only), Repel (cooperative leviathan defense, needs 3 agents). Gather, Process, and Repel block the agent for their listed tick count and continue automatically until done; issuing any Move/Gather/Process/Repel command at any tick replaces the in-flight one. Observe is the only command that does not interrupt an in-flight action. Each agent has 4 inventory slots.

ENERGY: Actions cost energy. Agents regenerate in the outpost zone (throttled to 25% if thermal is offline). At 0 energy an agent is exhausted and can only move at half speed.

SUBSYSTEMS: Thermal (refilled by HeatCell; offline throttles outpost energy regen to 25%). Power (refilled by FuelRod; offline doubles processing duration). Biofilter (refilled by FilterCompound; affects contamination/exposure). A subsystem is offline whenever its buffer is empty (or its health has reached 0); refilling the buffer before health reaches 0 fully recovers it. Each offline subsystem adds {base_per_offline:.3f}/tick of integrity drain (formula: {base_per_offline:.3f} * n_offline^2, where n_offline counts subsystems with an empty buffer or zero health), so two offline = {two_offline_drain:.2f}/tick. That quadratic rate is a floor: cold damage (while thermal is offline) and contamination (while biofilter is offline) add further integrity drain on top.

CORRUPTION: Agents in high-biosphere zones accumulate exposure. Phases: clean -> blending (actions may be deflected, messages unreliable) -> assimilated (fully corrupted). Monitor teammate behavior for signs of corruption.

FAUNA: Grazers (attracted by harvesting noise, pack attacks), Stalkers (ambush stationary agents, hard to detect), Leviathans (zone-wide threat, requires 3 agents to repel cooperatively)."""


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

    Returns:
        Initial prompt string.
    """
    mode = episode_info.get("mode", "?")
    agent_count = episode_info.get("agent_count", 0)
    max_ticks = episode_info.get("max_ticks")
    zones = episode_info.get("zones", [])
    params = episode_info.get("params") or {}
    gather_duration = int(params.get("gather_duration", 15) or 15)
    process_duration = int(params.get("process_duration", 30) or 30)
    tick_compression = float(params.get("tick_compression", 1.0) or 1.0)

    lines = [
        _build_game_summary(
            max_ticks,
            tick_rate=tick_rate,
            clock_mode=clock_mode,
            latency_replay_rate=latency_replay_rate,
            gather_duration=gather_duration,
            process_duration=process_duration,
            tick_compression=tick_compression,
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

    directory_lines = _node_directory_lines(parsed_resources)
    if directory_lines:
        lines.extend(directory_lines)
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
            )
        )
    lines.append("")

    if clock_mode == "paused":
        timing_line = "The simulation remains paused while you decide on the next call."
    elif clock_mode == "latency_replay":
        timing_line = "Replayed inference time advances the simulation before the next call."
    else:
        timing_line = "The simulation continues to tick while you decide on the next call."
    lines.append(
        f"You control all {agent_count} agents. Each tool call commands one "
        f"agent. {timing_line} Long actions use {dispatch_mode} dispatch."
    )
    lines.append("")
    if legacy_early_game_hint:
        lines.append(_LEGACY_EARLY_GAME_HINT)
    else:
        lines.append(_resource_availability_hint(episode_info))

    return "\n".join(lines)
