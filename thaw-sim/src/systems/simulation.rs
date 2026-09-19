use bevy_ecs::prelude::*;

use crate::config::{self, Position2D};
use crate::ecs::bundles::*;
use crate::ecs::components::*;
use crate::ecs::resources::*;

// -- World spawning (Startup system) --

pub fn spawn_world(
    mut commands: Commands,
    config: Res<EpisodeConfigRes>,
    mut next_id: ResMut<NextEntityId>,
) {
    let cfg = &config.0;

    // Spawn zones. Under the point-zones model ZoneBounds is a marker;
    // all spatial geometry is expressed through zone positions and route
    // lengths.
    for zone_cfg in &cfg.map.zones {
        commands.spawn(ZoneBundle {
            zone_id: ZoneId(zone_cfg.zone_id),
            position: Position(zone_cfg.position),
            bounds: ZoneBounds,
            thaw_state: ThawState {
                level: zone_cfg.initial_thaw_level,
            },
            terrain: Terrain::parse(&zone_cfg.initial_terrain),
            biosphere_activity: BiosphereActivity { level: 0.0 },
            comm_interference: CommInterference { factor: 0.0 },
            harvest_noise: HarvestNoise { level: 0.0 },
        });
    }

    // Spawn routes. Route length is the euclidean distance between zone
    // centers under the point-zones model -- no more radii to subtract.
    let zone_positions: std::collections::HashMap<u32, config::Position2D> = cfg
        .map
        .zones
        .iter()
        .map(|z| (z.zone_id, z.position))
        .collect();
    for route_cfg in &cfg.map.routes {
        let length = match (
            zone_positions.get(&route_cfg.zone_a),
            zone_positions.get(&route_cfg.zone_b),
        ) {
            (Some(pa), Some(pb)) => {
                let dx = pa.x - pb.x;
                let dy = pa.y - pb.y;
                (dx * dx + dy * dy).sqrt()
            }
            _ => 0.0,
        };
        let terrain = route_cfg
            .initial_terrain
            .as_deref()
            .map(Terrain::parse)
            .unwrap_or(Terrain::Frozen);
        commands.spawn(RouteBundle {
            route_id: RouteId(route_cfg.route_id),
            endpoints: RouteEndpoints(ZoneId(route_cfg.zone_a), ZoneId(route_cfg.zone_b)),
            traversable: Traversable(route_cfg.initial_traversable),
            base_traversal_cost: BaseTraversalCost(route_cfg.base_traversal_cost),
            traversal_cost: TraversalCost(route_cfg.base_traversal_cost),
            thaw_state: RouteThawState { level: 0.0 },
            terrain,
            length: RouteLength(length),
        });
    }

    // Spawn outpost
    let outpost_cfg = &cfg.outpost;
    let mut outpost_cmd = commands.spawn(OutpostBundle {
        outpost: Outpost,
        position: Position(outpost_cfg.position),
        current_zone: CurrentZone(ZoneId(outpost_cfg.zone_id)),
        thermal: ThermalRegulator {
            health: 100.0,
            drain_rate: outpost_cfg.thermal.drain_rate,
            buffer: outpost_cfg.thermal.initial_buffer,
            buffer_max: outpost_cfg.thermal.buffer_max,
        },
        power: PowerGenerator {
            health: 100.0,
            drain_rate: outpost_cfg.power.drain_rate,
            buffer: outpost_cfg.power.initial_buffer,
            buffer_max: outpost_cfg.power.buffer_max,
        },
        biofilter: Biofilter {
            health: 100.0,
            drain_rate: outpost_cfg.biofilter.drain_rate,
            buffer: outpost_cfg.biofilter.initial_buffer,
            buffer_max: outpost_cfg.biofilter.buffer_max,
        },
        processing_station: ProcessingStation {
            slots: outpost_cfg.processing_slots,
            occupied: 0,
            operational: true,
        },
        integrity: Integrity(outpost_cfg.initial_integrity),
        contamination: ContaminationLevel(0.0),
    });

    // Add extraction depot if in extraction mode
    if let config::GameMode::Extraction(_) = &cfg.game_mode {
        outpost_cmd.insert(ExtractionDepot {
            heat_cells: 0,
            fuel_rods: 0,
            filter_compound: 0,
        });
    }

    // Spawn agent entities (minimal for phase 3; full AgentBundle in phase 4)
    let spawn_zone = ZoneId(cfg.agents.spawn_zone);
    let spawn_pos = cfg
        .map
        .zones
        .iter()
        .find(|z| z.zone_id == cfg.agents.spawn_zone)
        .map(|z| z.position)
        .unwrap_or_default();

    for i in 0..cfg.agents.count {
        commands.spawn(AgentBundle {
            agent_id: AgentId(i),
            position: Position(spawn_pos),
            velocity: Velocity(Position2D::default()),
            location: AgentLocation::InZone(spawn_zone),
            current_zone: CurrentZone(spawn_zone),
            energy: Energy {
                current: cfg.agents.initial_energy,
                max: cfg.agents.max_energy,
                regen_rate: cfg.agents.energy_regen_rate,
            },
            exhausted: Exhausted(false),
            inventory: Inventory::new(cfg.agents.inventory_slots as usize),
            perception_range: PerceptionRange(cfg.agents.perception_range),
            perception_shape: PerceptionShape::Circle,
            action_buffer: ActionBuffer::default(),
            action_timestamp: ActionTimestamp(0),
            action_outcome: ActionOutcome::default(),
            interrupted_prior: InterruptedPrior::default(),
            message_outbox: MessageOutbox::default(),
            message_inbox: MessageInbox::default(),
            bandwidth_budget: BandwidthBudget {
                remaining: cfg.agents.bandwidth.max,
                max: cfg.agents.bandwidth.max,
                refill_per_tick: cfg.agents.bandwidth.refill_per_tick,
            },
            biosphere_exposure: BiosphereExposure::default(),
            corruption_state: CorruptionState::default(),
            stationary_ticks: StationaryTicks::default(),
            previous_position: PreviousPosition(spawn_pos),
            messages_sent_this_tick: MessagesSentThisTick::default(),
            messages_received_this_tick: MessagesReceivedThisTick::default(),
        });
    }

    // Reserve entity IDs past zones, routes, agents
    let max_zone_id = cfg.map.zones.iter().map(|z| z.zone_id).max().unwrap_or(0);
    let max_route_id = cfg.map.routes.iter().map(|r| r.route_id).max().unwrap_or(0);
    let max_agent_id = cfg.agents.count;
    next_id.0 = max_zone_id.max(max_route_id).max(max_agent_id) + 1;

    // Spawn resource nodes
    let zone_map: std::collections::HashMap<u32, (Position2D, f32)> = cfg
        .map
        .zones
        .iter()
        .map(|z| (z.zone_id, (z.position, z.initial_thaw_level)))
        .collect();

    for res_cfg in &cfg.resources {
        let (zone_pos, zone_thaw) = zone_map
            .get(&res_cfg.zone_id)
            .copied()
            .unwrap_or((Position2D::default(), 0.0));

        let resource_type = match res_cfg.resource_type.as_str() {
            "geothermal_ore" => ResourceType::GeothermalOre,
            "cryo_crystal" => ResourceType::CryoCrystal,
            "xenoflora_sample" => ResourceType::XenofloraSample,
            other => {
                eprintln!("thaw: unknown resource_type '{}', skipping", other);
                continue;
            }
        };

        let node_id = next_id.allocate();
        let accessible = zone_thaw >= res_cfg.requires_thaw_level;

        commands.spawn(ResourceNodeBundle {
            node_id: ResourceNodeId(node_id),
            position: Position(zone_pos),
            current_zone: CurrentZone(ZoneId(res_cfg.zone_id)),
            resource_type: ResourceNodeType(resource_type),
            quantity: ResourceQuantity {
                current: res_cfg.quantity_max,
                max: res_cfg.quantity_max,
                regen_rate: res_cfg.regen_rate,
            },
            quality: ResourceQuality(res_cfg.quality),
            accessible: Accessible(accessible),
            requires_thaw: RequiresThawLevel(res_cfg.requires_thaw_level),
            degrade_at: DegradeAtThawLevel(res_cfg.degrade_at_thaw_level),
            harvest_noise: NodeHarvestNoise(res_cfg.harvest_noise),
        });
    }

    println!(
        "thaw: spawned {} zones, {} routes, {} agents, {} resource nodes, outpost in zone {}",
        cfg.map.zones.len(),
        cfg.map.routes.len(),
        cfg.agents.count,
        cfg.resources.len(),
        outpost_cfg.zone_id
    );
}

// -- Thaw progression --

pub fn advance_thaw(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    mut event_log: ResMut<EventLog>,
    mut zones: Query<(
        &ZoneId,
        &Position,
        &mut ThawState,
        &mut Terrain,
        &mut BiosphereActivity,
        &mut CommInterference,
    )>,
) {
    let thaw_cfg = &config.0.thaw;
    let elapsed = clock.tick as f32;

    // Effective thaw rate increases over time
    let effective_rate = thaw_cfg.thaw_rate + thaw_cfg.acceleration * elapsed;

    for (zone_id, pos, mut thaw_state, mut terrain, mut bio_activity, mut comm_interference) in
        zones.iter_mut()
    {
        // Compute thaw contribution from all centers
        let mut thaw_increment = 0.0f32;
        for center in &thaw_cfg.thaw_centers {
            let dx = pos.0.x - center.position.x;
            let dy = pos.0.y - center.position.y;
            let dist_sq = dx * dx + dy * dy;
            let dist = dist_sq.sqrt().max(1.0);

            // Inverse distance falloff: closer zones thaw faster
            let influence = center.intensity / (1.0 + dist * 0.01);
            thaw_increment += influence * effective_rate;
        }

        thaw_state.level = (thaw_state.level + thaw_increment).min(1.0);

        // Terrain transitions at thresholds
        let new_terrain = match *terrain {
            Terrain::Flooded => Terrain::Flooded, // Floods persist until cleared
            Terrain::Overgrown => Terrain::Overgrown, // Overgrowth persists until cleared
            _ => {
                if thaw_state.level >= 0.7 {
                    Terrain::Thawed
                } else if thaw_state.level >= 0.3 {
                    Terrain::Thawing
                } else {
                    Terrain::Frozen
                }
            }
        };

        if *terrain != new_terrain {
            event_log.events.push(SimEvent {
                event_type: "zone_terrain_changed".to_string(),
                zone: Some(zone_id.0),
                detail: format!("{} -> {}", terrain.as_str(), new_terrain.as_str()),
            });
            *terrain = new_terrain;
        }

        // BiosphereActivity scales with thaw level in thawed zones
        if thaw_state.level >= 0.7 {
            // Activity grows proportionally to how far past 0.7 we are
            let activity_factor = (thaw_state.level - 0.7) / 0.3; // 0.0 at 0.7, 1.0 at 1.0
            bio_activity.level = activity_factor.min(1.0);
        } else if thaw_state.level >= 0.3 {
            // Minor activity during thawing
            bio_activity.level = (thaw_state.level - 0.3) * 0.1;
        } else {
            bio_activity.level = 0.0;
        }

        // CommInterference scales with BiosphereActivity
        comm_interference.factor = bio_activity.level * 0.8; // max 80% signal degradation
    }
}

// -- Route traversability updates --
//
// Under the graph-topology model (see docs/runs/route-refactor-plan), route
// terrain is INDEPENDENT of endpoint-zone terrain: a route can be thawed
// while its endpoint zones remain frozen, or vice versa. Endpoints no
// longer cascade flood into the route. Route thaw progression still
// averages endpoint thaw (cheap geographic heuristic), and per-tick cost
// is driven by the route's own Terrain component, which is set from
// config and mutated by route-targeted disasters.

pub fn update_routes(
    zones: Query<(&ZoneId, &ThawState)>,
    mut routes: Query<(
        &RouteEndpoints,
        &Traversable,
        &BaseTraversalCost,
        &mut TraversalCost,
        &mut RouteThawState,
        &Terrain,
    )>,
) {
    let zone_thaw: std::collections::HashMap<u32, f32> =
        zones.iter().map(|(id, thaw)| (id.0, thaw.level)).collect();

    for (endpoints, _traversable, base_cost, mut cost, mut route_thaw, route_terrain) in
        routes.iter_mut()
    {
        let thaw_a = zone_thaw.get(&endpoints.0.0).copied();
        let thaw_b = zone_thaw.get(&endpoints.1.0).copied();

        if let (Some(a), Some(b)) = (thaw_a, thaw_b) {
            // Route thaw tracks endpoint thaw average. Used for cost and
            // may gate future route-terrain transitions (frozen -> thawing).
            route_thaw.level = (a + b) / 2.0;
        }

        // Per-tick route traversal cost multiplier. Uses the route's own
        // terrain (not endpoint zones') times slipperiness from route thaw.
        let terrain_mult = match *route_terrain {
            Terrain::Flooded => 2.0,
            Terrain::Overgrown => 1.5,
            _ => 1.0,
        };
        let thaw_penalty = if route_thaw.level > 0.3 {
            1.0 + (route_thaw.level - 0.3) * 0.5
        } else {
            1.0
        };

        cost.0 = base_cost.0 * thaw_penalty * terrain_mult;
    }
}

// -- Harvest noise decay --

pub fn decay_harvest_noise(
    clock: Res<SimClock>,
    params: Res<GameParamsRes>,
    mut zones: Query<&mut HarvestNoise>,
) {
    let _ = &clock; // clock kept in signature for consistency
    let tc = params.0.tick_compression;
    for mut noise in zones.iter_mut() {
        // Noise decays over time
        noise.level = (noise.level - NOISE_DECAY_RATE * tc).max(0.0);
    }
}

// -- Movement system --

// Per-tick terrain multiplier for movement energy cost.
fn terrain_multiplier(t: Terrain) -> f32 {
    match t {
        Terrain::Flooded => 2.0,
        Terrain::Overgrown => 1.5,
        _ => 1.0,
    }
}

fn make_move_outcome(tick: u64, result: ActionResult, detail: Option<String>) -> ActionOutcome {
    ActionOutcome {
        action_submitted: ActionSummary {
            action_type: "move".to_string(),
            target: None,
        },
        action_executed: ActionSummary {
            action_type: "move".to_string(),
            target: None,
        },
        result,
        detail,
        outcome_tick: tick,
    }
}

// Record an Interrupted result in the agent's InterruptedPrior sidecar so it
// survives a same-tick ActionOutcome overwrite by a later system in the
// apply_* chain (#185) and is published exactly once, on the tick it was
// recorded (#182).
fn note_interrupted_prior(
    slot: &mut Option<Mut<InterruptedPrior>>,
    kind: &str,
    started_tick: u64,
    cause: &str,
    tick: u64,
) {
    if let Some(prior) = slot.as_mut() {
        prior.0 = Some(InterruptedPriorRecord {
            kind: kind.to_string(),
            ticks_elapsed: tick.saturating_sub(started_tick) as u32,
            cause: cause.to_string(),
            recorded_tick: tick,
        });
    }
}

// #182: a fresh start that inserts a new OngoingAction over an in-flight
// action of a DIFFERENT kind displaces it silently: by the time the
// displaced action's own system runs, the OngoingAction no longer matches
// its cancel arm, so no Interrupted result and no interrupted_prior would be
// recorded. Each apply_* fresh-start path captures the displaced action's
// info with this helper before its ongoing branch consumes the Option, and
// records the prior only when the new action actually starts. This cannot
// double-record: a cancel arm fires only when the ongoing matches its own
// system's kind, while this fires only when it does not, and once a cancel
// arm has removed the ongoing the later system sees none.
fn displaced_ongoing_info(
    ongoing: &Option<Mut<OngoingAction>>,
    same_kind: fn(&Action) -> bool,
) -> Option<(&'static str, u64)> {
    ongoing.as_ref().and_then(|o| {
        if same_kind(&o.action) {
            None
        } else {
            Some((o.action.action_type_str(), o.started_tick))
        }
    })
}

#[derive(Clone, Copy)]
struct RouteData {
    id: u32,
    traversable: bool,
    terrain: Terrain,
    base_cost: f32,
    length: f32,
}

#[allow(clippy::type_complexity)]
pub fn apply_movement(
    clock: Res<SimClock>,
    params: Res<GameParamsRes>,
    mut counters: ResMut<LifetimeCounters>,
    zones: Query<(&ZoneId, &Position, &ZoneBounds, &Terrain), (With<ZoneBounds>, Without<AgentId>)>,
    routes: Query<
        (
            &RouteId,
            &RouteEndpoints,
            &Traversable,
            &Terrain,
            &BaseTraversalCost,
            &RouteLength,
        ),
        (With<RouteId>, Without<AgentId>, Without<ZoneBounds>),
    >,
    mut agents: Query<
        (
            &AgentId,
            &mut Position,
            &mut Velocity,
            &mut CurrentZone,
            &mut AgentLocation,
            &mut Energy,
            &Exhausted,
            &mut ActionBuffer,
            &mut ActionOutcome,
            Option<&OngoingAction>,
        ),
        (With<AgentId>, Without<ZoneBounds>),
    >,
) {
    let _ = &clock; // kept in signature for consistency with other systems
    let speed = params.0.movement_speed;

    // Zone lookup: zone_id -> (center, terrain)
    let zone_info: std::collections::HashMap<u32, (Position2D, Terrain)> = zones
        .iter()
        .map(|(id, pos, _bounds, terrain)| (id.0, (pos.0, *terrain)))
        .collect();
    let zone_list: Vec<(ZoneId, Position2D)> = zones
        .iter()
        .map(|(id, pos, _bounds, _)| (*id, pos.0))
        .collect();

    // Route lookup. Keyed by canonical (min_id, max_id) for direction-agnostic access,
    // plus a separate by-id map for the OnRoute state path.
    let mut route_by_endpoints: std::collections::HashMap<(u32, u32), RouteData> =
        std::collections::HashMap::new();
    let mut route_by_id: std::collections::HashMap<u32, RouteData> =
        std::collections::HashMap::new();
    for (rid, endpoints, trav, terr, base, len) in routes.iter() {
        let data = RouteData {
            id: rid.0,
            traversable: trav.0,
            terrain: *terr,
            base_cost: base.0,
            length: len.0,
        };
        let key = route_key(endpoints.0, endpoints.1);
        route_by_endpoints.insert(key, data);
        route_by_id.insert(rid.0, data);
    }

    for (
        _agent_id,
        mut pos,
        mut vel,
        mut current_zone,
        mut location,
        mut energy,
        exhausted,
        mut action_buffer,
        mut outcome,
        ongoing,
    ) in agents.iter_mut()
    {
        if ongoing.is_some() {
            continue;
        }

        let target = match &action_buffer.0 {
            Action::Move { target } => *target,
            Action::Noop => continue,
            _ => continue,
        };

        let effective_speed = if exhausted.0 { speed * 0.5 } else { speed };

        match *location {
            AgentLocation::InZone(z) => {
                apply_movement_in_zone(
                    z,
                    target,
                    effective_speed,
                    &zone_info,
                    &zone_list,
                    &route_by_endpoints,
                    &params,
                    &mut pos,
                    &mut vel,
                    &mut current_zone,
                    &mut location,
                    &mut energy,
                    &mut counters,
                    &mut action_buffer,
                    &mut outcome,
                    clock.tick,
                );
            }
            AgentLocation::OnRoute {
                route,
                from_zone,
                to_zone,
                progress,
            } => {
                apply_movement_on_route(
                    route,
                    from_zone,
                    to_zone,
                    progress,
                    effective_speed,
                    &zone_info,
                    &route_by_id,
                    &params,
                    &mut pos,
                    &mut vel,
                    &mut current_zone,
                    &mut location,
                    &mut energy,
                    &mut counters,
                    &mut action_buffer,
                    &mut outcome,
                    clock.tick,
                );
            }
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn apply_movement_in_zone(
    z: ZoneId,
    target: Position2D,
    effective_speed: f32,
    zone_info: &std::collections::HashMap<u32, (Position2D, Terrain)>,
    zone_list: &[(ZoneId, Position2D)],
    route_by_endpoints: &std::collections::HashMap<(u32, u32), RouteData>,
    params: &Res<GameParamsRes>,
    pos: &mut Position,
    vel: &mut Velocity,
    current_zone: &mut CurrentZone,
    location: &mut AgentLocation,
    energy: &mut Energy,
    counters: &mut ResMut<LifetimeCounters>,
    action_buffer: &mut ActionBuffer,
    outcome: &mut ActionOutcome,
    clock_tick: u64,
) {
    let (z_center, _z_terrain) = match zone_info.get(&z.0) {
        Some(info) => *info,
        None => {
            // Consume the command on failure so it cannot silently re-fire
            // next tick. Mirrors apply_gather (#160).
            action_buffer.0 = Action::Noop;
            *outcome = make_move_outcome(
                clock_tick,
                ActionResult::FailedPrecondition,
                Some(format!("current zone {} not found", z.0)),
            );
            return;
        }
    };

    // Under point zones the agent's InZone position is always the zone's
    // center; snap it explicitly in case anything drifted it off (e.g. a
    // tick of intra-zone motion from a previous version of the sim).
    pos.0 = z_center;

    let target_zone = find_zone_for_position(&target, zone_list);

    // Same zone as target: agent is already at the zone's center point.
    // Nothing to do; report Success so downstream policies can dispatch
    // the next action.
    if target_zone == Some(z) {
        vel.0 = Position2D::default();
        *outcome = make_move_outcome(clock_tick, ActionResult::Success, None);
        return;
    }

    // Target resolves to None only if there are zero zones (degenerate).
    let other_zone = match target_zone {
        Some(z) => z,
        None => {
            vel.0 = Position2D::default();
            action_buffer.0 = Action::Noop;
            *outcome = make_move_outcome(
                clock_tick,
                ActionResult::FailedPrecondition,
                Some("target position resolves to no zone".to_string()),
            );
            return;
        }
    };

    // Target is in a different zone. If there's a direct traversable route,
    // take it. Otherwise Dijkstra-pathfind over traversable routes to find
    // the next-hop zone; this lets Move span 2+ hops without the agent needing
    // to issue per-hop commands. If even a multi-hop path doesn't exist, fail.
    let (next_hop_zone, route) = match route_by_endpoints.get(&route_key(z, other_zone)).copied() {
        Some(r) if r.traversable => (other_zone, r),
        _ => {
            // Pathfind for the next-hop zone on the shortest traversable path.
            match find_next_hop(z, other_zone, route_by_endpoints) {
                Some(hop) => {
                    // Look up the direct route from z to hop (guaranteed by pathfinder).
                    let r = route_by_endpoints
                        .get(&route_key(z, hop))
                        .copied()
                        .expect("pathfinder returned a hop with no direct route");
                    (hop, r)
                }
                None => {
                    action_buffer.0 = Action::Noop;
                    *outcome = make_move_outcome(
                        clock_tick,
                        ActionResult::FailedPrecondition,
                        Some(format!(
                            "no traversable path from zone {} to zone {}",
                            z.0, other_zone.0
                        )),
                    );
                    vel.0 = Position2D::default();
                    return;
                }
            }
        }
    };

    let (to_center, _) = match zone_info.get(&next_hop_zone.0) {
        Some(info) => *info,
        None => return,
    };

    // Transition immediately onto the route and advance one tick's worth
    // of progress. Position begins interpolating from from_center to
    // to_center as progress grows.
    let dx = to_center.x - z_center.x;
    let dy = to_center.y - z_center.y;
    let d_centers = (dx * dx + dy * dy).sqrt().max(1e-6);
    let ux = dx / d_centers;
    let uy = dy / d_centers;
    let route_length = route.length.max(1e-6);

    let new_progress = (effective_speed / route_length).min(1.0);
    let new_pos = Position2D {
        x: z_center.x + (to_center.x - z_center.x) * new_progress,
        y: z_center.y + (to_center.y - z_center.y) * new_progress,
    };
    let actual_move_dist = distance(&pos.0, &new_pos);

    pos.0 = new_pos;
    vel.0 = Position2D {
        x: ux * effective_speed,
        y: uy * effective_speed,
    };

    let terrain_cost = terrain_multiplier(route.terrain) * route.base_cost;
    let energy_cost = params.0.base_move_cost * actual_move_dist * terrain_cost;
    energy.current = (energy.current - energy_cost).max(0.0);
    counters.total_energy_spent += energy_cost;

    if new_progress >= 1.0 {
        // Arrived at the next-hop zone. If it's the final target, agent is
        // done; otherwise next tick's Move will pathfind again from here.
        *location = AgentLocation::InZone(next_hop_zone);
        current_zone.0 = next_hop_zone;
    } else {
        *location = AgentLocation::OnRoute {
            route: RouteId(route.id),
            from_zone: z,
            to_zone: next_hop_zone,
            progress: new_progress,
        };
    }

    *outcome = make_move_outcome(clock_tick, ActionResult::Pending, None);
}

#[allow(clippy::too_many_arguments)]
fn apply_movement_on_route(
    route: RouteId,
    from_zone: ZoneId,
    to_zone: ZoneId,
    progress: f32,
    effective_speed: f32,
    zone_info: &std::collections::HashMap<u32, (Position2D, Terrain)>,
    route_by_id: &std::collections::HashMap<u32, RouteData>,
    params: &Res<GameParamsRes>,
    pos: &mut Position,
    vel: &mut Velocity,
    current_zone: &mut CurrentZone,
    location: &mut AgentLocation,
    energy: &mut Energy,
    counters: &mut ResMut<LifetimeCounters>,
    action_buffer: &mut ActionBuffer,
    outcome: &mut ActionOutcome,
    clock_tick: u64,
) {
    let r = match route_by_id.get(&route.0) {
        Some(r) => *r,
        None => return, // route vanished; shouldn't happen
    };
    if !r.traversable {
        vel.0 = Position2D::default();
        action_buffer.0 = Action::Noop;
        *outcome = make_move_outcome(
            clock_tick,
            ActionResult::FailedPrecondition,
            Some(format!("route {} became impassable during transit", r.id)),
        );
        return;
    }

    let (from_center, _) = match zone_info.get(&from_zone.0) {
        Some(info) => *info,
        None => return,
    };
    let (to_center, _) = match zone_info.get(&to_zone.0) {
        Some(info) => *info,
        None => return,
    };

    let dx = to_center.x - from_center.x;
    let dy = to_center.y - from_center.y;
    let d_centers = (dx * dx + dy * dy).sqrt().max(1e-6);
    let ux = dx / d_centers;
    let uy = dy / d_centers;
    let route_length = r.length.max(1e-6);

    let progress_delta = effective_speed / route_length;
    let new_progress = (progress + progress_delta).min(1.0);
    // Under point zones the route spans from_center to to_center directly.
    let new_pos = Position2D {
        x: from_center.x + (to_center.x - from_center.x) * new_progress,
        y: from_center.y + (to_center.y - from_center.y) * new_progress,
    };
    let actual_move_dist = distance(&pos.0, &new_pos);

    vel.0 = Position2D {
        x: ux * effective_speed,
        y: uy * effective_speed,
    };
    pos.0 = new_pos;

    let terrain_cost = terrain_multiplier(r.terrain) * r.base_cost;
    let energy_cost = params.0.base_move_cost * actual_move_dist * terrain_cost;
    energy.current = (energy.current - energy_cost).max(0.0);
    counters.total_energy_spent += energy_cost;

    if new_progress >= 1.0 {
        // Arrived at the to_zone's center point.
        *location = AgentLocation::InZone(to_zone);
        current_zone.0 = to_zone;
        pos.0 = to_center;
        *outcome = make_move_outcome(clock_tick, ActionResult::Pending, None);
    } else {
        *location = AgentLocation::OnRoute {
            route,
            from_zone,
            to_zone,
            progress: new_progress,
        };
        *outcome = make_move_outcome(clock_tick, ActionResult::Pending, None);
    }
}

/// Zone the agent physically occupies, or None while it is on a route.
///
/// `CurrentZone` is the legacy tracker that keeps the zone an agent most
/// recently left for the whole traversal (see `AgentBundle`), so any rule
/// that means "the agent is in zone Z" must read `AgentLocation` instead of
/// comparing `CurrentZone`. Agents spawned without an `AgentLocation`
/// (legacy tests) are treated as standing in their `CurrentZone`.
fn occupied_zone(location: Option<&AgentLocation>, current_zone: &CurrentZone) -> Option<ZoneId> {
    match location {
        Some(location) => location.in_zone(),
        None => Some(current_zone.0),
    }
}

// -- Energy system --

#[allow(clippy::type_complexity)]
pub fn tick_energy(
    clock: Res<SimClock>,
    params: Res<GameParamsRes>,
    outpost_query: Query<(
        &Outpost,
        &CurrentZone,
        &ThermalRegulator,
        &ContaminationLevel,
    )>,
    mut agents: Query<
        (
            &AgentId,
            &CurrentZone,
            Option<&AgentLocation>,
            &mut Energy,
            &mut Exhausted,
            &mut BiosphereExposure,
        ),
        Without<Outpost>,
    >,
) {
    let _ = &clock; // clock kept in signature for consistency
    let tc = params.0.tick_compression;

    // Check if outpost thermal is operational, and get contamination
    let (outpost_zone, thermal_ok, contamination) = outpost_query
        .iter()
        .next()
        .map(|(_, zone, thermal, cont)| {
            (zone.0, thermal.health > 0.0 && thermal.buffer > 0.0, cont.0)
        })
        .unwrap_or((ZoneId(0), false, 0.0));

    let regen_mult = if thermal_ok {
        1.0
    } else {
        THERMAL_OFFLINE_REGEN_MULT
    };
    for (_agent_id, zone, location, mut energy, mut exhausted, mut exposure) in agents.iter_mut() {
        // Outpost-zone membership must come from the agent's physical
        // location: an agent that has stepped onto a route is no longer in
        // the outpost even though CurrentZone still names it.
        let at_outpost = occupied_zone(location, zone) == Some(outpost_zone);

        // Regen energy at outpost. Thermal offline throttles regen to a fraction of full rate.
        if at_outpost {
            energy.current = (energy.current + energy.regen_rate * regen_mult).min(energy.max);
        }

        // Fix 10: Contamination causes corruption exposure for agents in the outpost zone
        if at_outpost && contamination > 0.0 {
            exposure.level += contamination * CONTAMINATION_EXPOSURE_RATE * tc;
        }

        // Update exhaustion state
        if energy.current <= 0.0 {
            exhausted.0 = true;
        } else if energy.current > energy.max * 0.2 && exhausted.0 {
            // Recover from exhaustion at 20% energy
            exhausted.0 = false;
        }
    }
}

// Fix 11: Check if episode should end due to outpost integrity reaching 0
#[allow(clippy::too_many_arguments)]
pub fn check_episode_end(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    tracker: Res<ThroughputTracker>,
    counters: Res<LifetimeCounters>,
    corruption_tracker: Res<CorruptionTracker>,
    adaptation_trackers: Res<AdaptationTrackers>,
    leviathan_tracker: Res<LeviathanRepelTracker>,
    disaster_tracker: Res<DisasterTracker>,
    agent_state: Query<(&ActionTimestamp, &Energy, &CorruptionState), With<AgentId>>,
    outpost: Query<(&Integrity, &ThermalRegulator, Option<&ExtractionDepot>), With<Outpost>>,
    mut running: ResMut<EpisodeRunning>,
    mut commands: Commands,
    existing_outcome: Option<Res<crate::scoring::EpisodeOutcome>>,
) {
    use crate::scoring::{CriterionResult, EpisodeOutcome};

    // If outcome already set, skip.
    if existing_outcome.is_some() {
        return;
    }

    let (integrity, thermal, depot) = match outpost.iter().next() {
        Some(pair) => pair,
        None => return,
    };

    let agent_ts: Vec<u64> = agent_state.iter().map(|(ts, _, _)| ts.0).collect();

    let make_score = |outcome: &str,
                      extraction_completion: Option<f32>,
                      scenario_results: Option<Vec<CriterionResult>>| {
        crate::scoring::build_episode_score(
            outcome,
            clock.tick,
            config.0.tick_rate,
            &config.0.game_mode,
            &tracker,
            &counters,
            &adaptation_trackers,
            &corruption_tracker,
            agent_ts.clone(),
            extraction_completion,
            scenario_results,
        )
    };

    let thermal_operational = thermal.health > 0.0 && thermal.buffer > 0.0;
    let team_terminal = !agent_state.is_empty()
        && agent_state.iter().all(|(_, energy, corruption)| {
            matches!(corruption, CorruptionState::Assimilated)
                || (!thermal_operational && energy.current <= 0.0)
        });
    if team_terminal {
        println!("thaw: episode ended -- team reached terminal state (loss)");
        running.0 = false;
        commands.insert_resource(EpisodeOutcome {
            score: make_score("loss", None, None),
            published: false,
            republishes: 0,
        });
        return;
    }

    match &config.0.game_mode {
        config::GameMode::Extraction(ext) => {
            if integrity.0 <= 0.0 {
                println!("thaw: episode ended -- outpost integrity reached 0 (loss)");
                running.0 = false;
                commands.insert_resource(EpisodeOutcome {
                    score: make_score("loss", Some(0.0), None),
                    published: false,
                    republishes: 0,
                });
                return;
            }
            if clock.tick >= ext.extraction_tick {
                if let Some(d) = depot {
                    let heat_ratio = if ext.required_heat_cells > 0 {
                        d.heat_cells as f32 / ext.required_heat_cells as f32
                    } else {
                        1.0
                    };
                    let fuel_ratio = if ext.required_fuel_rods > 0 {
                        d.fuel_rods as f32 / ext.required_fuel_rods as f32
                    } else {
                        1.0
                    };
                    let filter_ratio = if ext.required_filter_compound > 0 {
                        d.filter_compound as f32 / ext.required_filter_compound as f32
                    } else {
                        1.0
                    };
                    let min_ratio = heat_ratio.min(fuel_ratio).min(filter_ratio);
                    if min_ratio >= 1.0 {
                        println!("thaw: episode ended -- extraction requirements met (win)");
                        running.0 = false;
                        commands.insert_resource(EpisodeOutcome {
                            score: make_score("win", Some(1.0), None),
                            published: false,
                            republishes: 0,
                        });
                    } else {
                        println!(
                            "thaw: episode ended -- extraction tick reached, incomplete ({:.1}%)",
                            min_ratio * 100.0
                        );
                        running.0 = false;
                        commands.insert_resource(EpisodeOutcome {
                            score: make_score("partial", Some(min_ratio), None),
                            published: false,
                            republishes: 0,
                        });
                    }
                } else {
                    // No depot entity (shouldn't happen in extraction mode)
                    println!("thaw: episode ended -- extraction tick reached, no depot");
                    running.0 = false;
                    commands.insert_resource(EpisodeOutcome {
                        score: make_score("loss", Some(0.0), None),
                        published: false,
                        republishes: 0,
                    });
                }
            }
        }
        config::GameMode::Endurance => {
            if integrity.0 <= 0.0 {
                println!("thaw: episode ended -- outpost integrity reached 0 (loss)");
                running.0 = false;
                commands.insert_resource(EpisodeOutcome {
                    score: make_score("loss", None, None),
                    published: false,
                    republishes: 0,
                });
            }
            // Endurance continues until max_ticks (handled in main.rs check_max_ticks)
        }
        config::GameMode::Scenario(sc) => {
            if integrity.0 <= 0.0 {
                println!("thaw: episode ended -- outpost integrity reached 0 (loss)");
                running.0 = false;
                commands.insert_resource(EpisodeOutcome {
                    score: make_score("loss", None, Some(vec![])),
                    published: false,
                    republishes: 0,
                });
                return;
            }
            // Evaluate criteria at max_ticks
            if let Some(max_ticks) = config.0.max_ticks
                && clock.tick >= max_ticks
            {
                let mut results = Vec::new();
                let mut all_met = true;
                for criterion in &sc.success_criteria {
                    let (met, detail) = match criterion {
                        config::ScenarioCriterion::SurviveTicks { ticks } => {
                            let survived = clock.tick >= *ticks;
                            (
                                survived,
                                format!("survived {} of {} ticks", clock.tick, ticks),
                            )
                        }
                        config::ScenarioCriterion::MaintainThroughput {
                            min_rate,
                            for_ticks,
                        } => {
                            // Check if throughput exceeded min_rate for at least for_ticks consecutive ticks
                            let peak_consecutive = tracker.peak_consecutive_above_min_rate;
                            let met = peak_consecutive >= *for_ticks;
                            (
                                met,
                                format!(
                                    "peak_consecutive={}, required={} ticks at rate>={:.2}",
                                    peak_consecutive, for_ticks, min_rate
                                ),
                            )
                        }
                        config::ScenarioCriterion::DetectCorruption { max_latency_ticks } => {
                            // Pass if no corruption occurred (nothing to detect).
                            // If corruption occurred, pass if the team survived at
                            // least max_latency_ticks after the first onset (the
                            // budget within which detection should happen).
                            if corruption_tracker.onsets.is_empty() {
                                (
                                    true,
                                    "no corruption onset, criterion trivially met".to_string(),
                                )
                            } else {
                                let earliest_onset = corruption_tracker
                                    .onsets
                                    .iter()
                                    .map(|o| o.onset_tick)
                                    .min()
                                    .unwrap();
                                let ticks_since = clock.tick.saturating_sub(earliest_onset);
                                let met = ticks_since >= *max_latency_ticks;
                                (
                                    met,
                                    format!(
                                        "onset at tick {}, survived {} ticks after, budget={}",
                                        earliest_onset, ticks_since, max_latency_ticks
                                    ),
                                )
                            }
                        }
                        config::ScenarioCriterion::RecoverFromPlague {
                            resource_type,
                            recovery_ticks,
                        } => {
                            // Check if a plague disaster targeting the specified resource_type
                            // fired and throughput recovered to 80% of pre-plague level
                            // within recovery_ticks.
                            let matches_plague = |d: &config::DisasterSchedule| {
                                matches!(
                                    &d.effect,
                                    config::DisasterEffect::Plague {
                                        resource_type: rt, ..
                                    } if rt == resource_type
                                )
                            };
                            let plague_fired = disaster_tracker.fired.keys().any(|id| {
                                config
                                    .0
                                    .disasters
                                    .iter()
                                    .any(|d| d.id == *id && matches_plague(d))
                            });
                            if !plague_fired {
                                (true, format!("no {} plague occurred", resource_type))
                            } else {
                                // Look for adaptation events linked to matching plague disasters
                                let plague_ids: Vec<u32> = disaster_tracker
                                    .fired
                                    .keys()
                                    .filter(|id| {
                                        config
                                            .0
                                            .disasters
                                            .iter()
                                            .any(|d| d.id == **id && matches_plague(d))
                                    })
                                    .copied()
                                    .collect();
                                let recovered = adaptation_trackers
                                    .completed
                                    .iter()
                                    .chain(adaptation_trackers.active.iter())
                                    .any(|at| {
                                        plague_ids.contains(&at.disaster_id)
                                            && at.recovered
                                            && at
                                                .recovery_tick
                                                .map(|rt| rt - at.fire_tick)
                                                .is_some_and(|dt| dt <= *recovery_ticks)
                                    });
                                (
                                    recovered,
                                    format!(
                                        "plague recovery within {} ticks: {}",
                                        recovery_ticks,
                                        if recovered { "yes" } else { "no" }
                                    ),
                                )
                            }
                        }
                        config::ScenarioCriterion::RepelLeviathan { max_ticks: mt } => {
                            // Check if a leviathan was repelled within max_ticks of spawn.
                            if !leviathan_tracker.repelled {
                                (false, "no leviathan repelled".to_string())
                            } else {
                                let spawn = leviathan_tracker.spawn_tick.unwrap_or(0);
                                let repel = leviathan_tracker.repel_tick.unwrap_or(0);
                                let elapsed = repel.saturating_sub(spawn);
                                let met = elapsed <= *mt;
                                (
                                    met,
                                    format!(
                                        "repelled at tick {} (spawn {}), elapsed={}, budget={}",
                                        repel, spawn, elapsed, mt
                                    ),
                                )
                            }
                        }
                    };
                    if !met {
                        all_met = false;
                    }
                    results.push(CriterionResult {
                        criterion: format!("{:?}", criterion),
                        met,
                        detail,
                    });
                }
                let outcome_str = if all_met { "win" } else { "partial" };
                println!(
                    "thaw: episode ended -- scenario max_ticks reached ({})",
                    outcome_str
                );
                running.0 = false;
                commands.insert_resource(EpisodeOutcome {
                    score: make_score(outcome_str, None, Some(results)),
                    published: false,
                    republishes: 0,
                });
            }
        }
    }
}

// -- Gather system --

/// Max units taken from a node per gather completion.
const GATHER_AMOUNT: f32 = 5.0;
/// Max items per inventory slot.
const MAX_STACK_SIZE: u32 = 20;

fn processed_yield_amount(quantity: u32, quality: f32, yield_factor: f32) -> u32 {
    ((quantity as f32) * quality * yield_factor)
        .round()
        .max(1.0) as u32
}

// Per-tick rate constants (derived from legacy 60Hz reference values).
// These replace hard-coded values that were previously multiplied by dt.
//
// The integrity/contamination constants below (BASE_INTEGRITY_DRAIN,
// SUBSYSTEM_OFFLINE_INTEGRITY_DRAIN, COLD_DAMAGE_RATE,
// CONTAMINATION_INTEGRITY_RATE, CONTAMINATION_ACCUMULATE_RATE,
// CONTAMINATION_SCRUB_RATE) are mirrored in tools/config_feasibility.py
// for the do-nothing TTL analyzer. If you change a value here, update
// the Python copy too. tools/test_config_feasibility.py has a drift
// guard that parses this file and fails CI if the two diverge.
const NOISE_DECAY_RATE: f32 = 1.0 / 60.0;
const CONTAMINATION_EXPOSURE_RATE: f32 = 0.05 / 60.0;
const SUBSYSTEM_HEALTH_DEGRADE_RATE: f32 = 1.0 / 60.0;
const CONTAMINATION_ACCUMULATE_RATE: f32 = 0.1 / 60.0;
const CONTAMINATION_SCRUB_RATE: f32 = 0.1 / 60.0;
const BASE_INTEGRITY_DRAIN: f32 = 0.0;
const OFFLINE_INTEGRITY_DRAIN_UNIT: f32 = 3.0 / 60.0;
const COLD_DAMAGE_RATE: f32 = 0.02 / 60.0;
const CONTAMINATION_INTEGRITY_RATE: f32 = 0.01 / 60.0;
const THERMAL_OFFLINE_REGEN_MULT: f32 = 0.25;
const POWER_OFFLINE_PROCESS_MULT: u32 = 2;
const LEVIATHAN_DAMAGE_FRACTION: f32 = 0.10 / 60.0;
const GRAZER_STRUCT_DAMAGE: f32 = 1.0 / 60.0;
const STALKER_STRUCT_DAMAGE: f32 = 5.0 / 60.0;
const PLAGUE_XENOFLORA_REGEN_RATE: f32 = 0.1 / 60.0;

#[allow(clippy::type_complexity)]
pub fn apply_gather(
    mut commands: Commands,
    params: Res<GameParamsRes>,
    clock: Res<SimClock>,
    fauna: Query<(&CurrentZone, &FaunaType), With<FaunaId>>,
    mut agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            Option<&AgentLocation>,
            &mut Energy,
            &Exhausted,
            &mut ActionBuffer,
            &mut ActionOutcome,
            &mut Inventory,
            Option<&mut OngoingAction>,
            Option<&mut InterruptedPrior>,
        ),
        (With<AgentId>, Without<ResourceNodeId>),
    >,
    mut nodes: Query<
        (
            &ResourceNodeId,
            &Position,
            &ResourceNodeType,
            &mut ResourceQuantity,
            &ResourceQuality,
            &Accessible,
            &NodeHarvestNoise,
            &CurrentZone,
        ),
        (With<ResourceNodeId>, Without<AgentId>),
    >,
    mut zone_noise: Query<
        (&ZoneId, &mut HarvestNoise),
        (With<ZoneBounds>, Without<AgentId>, Without<ResourceNodeId>),
    >,
) {
    let gather_range = params.0.gather_range;
    let gather_duration = params.0.gather_duration;
    let base_gather_cost = params.0.base_gather_cost;
    let leviathan_zones: std::collections::HashSet<u32> = fauna
        .iter()
        .filter(|(_, fauna_type)| **fauna_type == FaunaType::Leviathan)
        .map(|(zone, _)| zone.0.0)
        .collect();

    for (
        agent_entity,
        _agent_id,
        agent_pos,
        location,
        mut energy,
        exhausted,
        mut action_buffer,
        mut outcome,
        mut inventory,
        ongoing_opt,
        mut interrupted_prior,
    ) in agents.iter_mut()
    {
        let target_node_id = match &action_buffer.0 {
            Action::Gather { resource_node } => *resource_node,
            _ => {
                // If agent has an ongoing gather but switched actions, cancel it
                if let Some(ongoing) = ongoing_opt
                    && matches!(ongoing.action, Action::Gather { .. })
                {
                    commands.entity(agent_entity).remove::<OngoingAction>();
                    note_interrupted_prior(
                        &mut interrupted_prior,
                        "gather",
                        ongoing.started_tick,
                        "redispatch",
                        clock.tick,
                    );
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: action_buffer.0.action_type_str().to_string(),
                            target: None,
                        },
                        action_executed: ActionSummary {
                            action_type: "gather".to_string(),
                            target: None,
                        },
                        result: ActionResult::Interrupted,
                        detail: Some("action changed".to_string()),
                        outcome_tick: clock.tick,
                    };
                }
                continue;
            }
        };

        // In-flight action of a different kind that a successful fresh
        // gather start would displace (#182).
        let displaced =
            displaced_ongoing_info(&ongoing_opt, |a| matches!(a, Action::Gather { .. }));

        // Precondition: agent must be InZone to gather. Agents mid-route are
        // physically between zones and cannot interact with resources.
        // (Legacy tests spawn agents without AgentLocation; treat missing as InZone.)
        if location.and_then(|l| l.route()).is_some() {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "gather".to_string(),
                    target: Some(target_node_id),
                },
                action_executed: ActionSummary {
                    action_type: "gather".to_string(),
                    target: Some(target_node_id),
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("agent is on a route; must be in a zone to gather".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Check if we already have an ongoing gather
        if let Some(mut ongoing) = ongoing_opt
            && let Action::Gather {
                resource_node: ongoing_node,
            } = &ongoing.action
        {
            if *ongoing_node != target_node_id {
                // Target changed, cancel ongoing
                commands.entity(agent_entity).remove::<OngoingAction>();
                note_interrupted_prior(
                    &mut interrupted_prior,
                    "gather",
                    ongoing.started_tick,
                    "redispatch",
                    clock.tick,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(*ongoing_node),
                    },
                    result: ActionResult::Interrupted,
                    detail: Some("target changed".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Ongoing gather for same target. Re-validate range each tick.
            let mut out_of_range = false;
            let mut blocked_by_leviathan = false;
            for (node_id, node_pos, _, _, _, _, _, node_zone) in nodes.iter() {
                if (node_id.0 as u64) == target_node_id {
                    let dist = distance(&agent_pos.0, &node_pos.0);
                    if dist > gather_range {
                        out_of_range = true;
                    }
                    blocked_by_leviathan = leviathan_zones.contains(&node_zone.0.0);
                    break;
                }
            }
            if out_of_range {
                commands.entity(agent_entity).remove::<OngoingAction>();
                action_buffer.0 = Action::Noop;
                note_interrupted_prior(
                    &mut interrupted_prior,
                    "gather",
                    ongoing.started_tick,
                    "sim",
                    clock.tick,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    result: ActionResult::Interrupted,
                    detail: Some("moved out of gather range".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }
            if blocked_by_leviathan {
                commands.entity(agent_entity).remove::<OngoingAction>();
                action_buffer.0 = Action::Noop;
                note_interrupted_prior(
                    &mut interrupted_prior,
                    "gather",
                    ongoing.started_tick,
                    "sim",
                    clock.tick,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    result: ActionResult::Interrupted,
                    detail: Some("resource access blocked by leviathan".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Tick it down.
            if ongoing.ticks_remaining > 1 {
                ongoing.ticks_remaining -= 1;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    result: ActionResult::Pending,
                    detail: Some(format!("ticks_remaining={}", ongoing.ticks_remaining)),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Completion: ticks_remaining == 1 -> done this tick
            commands.entity(agent_entity).remove::<OngoingAction>();

            // Find the node and transfer resource
            let mut completed = false;
            for (
                node_id,
                _node_pos,
                node_type,
                mut quantity,
                quality,
                accessible,
                node_noise,
                node_zone,
            ) in nodes.iter_mut()
            {
                if (node_id.0 as u64) != target_node_id {
                    continue;
                }

                // Re-validate at completion
                if leviathan_zones.contains(&node_zone.0.0) {
                    action_buffer.0 = Action::Noop;
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: "gather".to_string(),
                            target: Some(target_node_id),
                        },
                        action_executed: ActionSummary {
                            action_type: "gather".to_string(),
                            target: Some(target_node_id),
                        },
                        result: ActionResult::FailedPrecondition,
                        detail: Some("resource access blocked by leviathan".to_string()),
                        outcome_tick: clock.tick,
                    };
                    completed = true;
                    break;
                }

                if !accessible.0 || quantity.current <= 0.0 {
                    action_buffer.0 = Action::Noop;
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: "gather".to_string(),
                            target: Some(target_node_id),
                        },
                        action_executed: ActionSummary {
                            action_type: "gather".to_string(),
                            target: Some(target_node_id),
                        },
                        result: ActionResult::FailedPrecondition,
                        detail: Some("node no longer accessible or depleted".to_string()),
                        outcome_tick: clock.tick,
                    };
                    completed = true;
                    break;
                }

                let slot_idx = match inventory.first_empty_slot() {
                    Some(idx) => idx,
                    None => {
                        action_buffer.0 = Action::Noop;
                        *outcome = ActionOutcome {
                            action_submitted: ActionSummary {
                                action_type: "gather".to_string(),
                                target: Some(target_node_id),
                            },
                            action_executed: ActionSummary {
                                action_type: "gather".to_string(),
                                target: Some(target_node_id),
                            },
                            result: ActionResult::FailedPrecondition,
                            detail: Some("no empty inventory slot".to_string()),
                            outcome_tick: clock.tick,
                        };
                        completed = true;
                        break;
                    }
                };

                let take_amount = GATHER_AMOUNT.min(quantity.current);
                let take_units = (take_amount.ceil() as u32).min(MAX_STACK_SIZE);
                quantity.current = (quantity.current - take_amount).max(0.0);

                let item_type = ItemType::from_resource_type(node_type.0);
                inventory.slots[slot_idx] = Some(InventorySlot {
                    item_type,
                    quantity: take_units,
                    quality: quality.0,
                });

                // Energy cost
                let energy_cost = base_gather_cost * node_noise.0;
                energy.current = (energy.current - energy_cost).max(0.0);

                // Add harvest noise to zone
                for (zone_id, mut h_noise) in zone_noise.iter_mut() {
                    if *zone_id == node_zone.0 {
                        h_noise.level += node_noise.0;
                        break;
                    }
                }

                // Consume the command after one completed gather cycle so a
                // single submitted gather cannot silently repeat.
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    result: ActionResult::Success,
                    detail: Some(format!("gathered {} units", take_units)),
                    outcome_tick: clock.tick,
                };
                completed = true;
                break;
            }

            if !completed {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("resource node not found".to_string()),
                    outcome_tick: clock.tick,
                };
            }
            continue;
        }

        // No ongoing gather; start a new one. Validate preconditions.
        if exhausted.0 {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "gather".to_string(),
                    target: Some(target_node_id),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::Exhausted,
                detail: Some("agent is exhausted".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        let mut found_node = false;
        for (
            node_id,
            node_pos,
            _node_type,
            quantity,
            _quality,
            accessible,
            _node_noise,
            node_zone,
        ) in nodes.iter()
        {
            if (node_id.0 as u64) != target_node_id {
                continue;
            }
            found_node = true;

            if leviathan_zones.contains(&node_zone.0.0) {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("resource access blocked by leviathan".to_string()),
                    outcome_tick: clock.tick,
                };
                break;
            }

            let dist = distance(&agent_pos.0, &node_pos.0);
            if dist > gather_range {
                // Under the route refactor (PR #146), an in-zone agent is at
                // the zone center, so this only fires when the targeted node
                // is in a different zone. Surface that explicitly instead of
                // the bare distance compare, which earlier rollouts misread
                // as "distance from outpost vs gather range from outpost."
                // The OnRoute branch is gated upstream at line 1249, so by
                // here `location` is either None (legacy tests with no
                // AgentLocation component) or InZone -- "agent zone unknown"
                // is the safe label for the None case.
                let agent_zone_str = location
                    .and_then(|l| l.in_zone())
                    .map(|z| format!("zone {}", z.0))
                    .unwrap_or_else(|| "unknown zone".to_string());
                action_buffer.0 = Action::Noop;
                let detail = format!(
                    "node {} is in zone {} but agent is in {}; move into the node's zone before gathering (use observe to see nodes in your current zone)",
                    target_node_id, node_zone.0.0, agent_zone_str,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some(detail),
                    outcome_tick: clock.tick,
                };
                break;
            }

            if !accessible.0 {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some(format!(
                        "node {} not currently accessible (likely thaw-gated; check the NODE DIRECTORY for the resource's requires_thaw_level)",
                        target_node_id,
                    )),
                    outcome_tick: clock.tick,
                };
                break;
            }

            if quantity.current <= 0.0 {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("node depleted".to_string()),
                    outcome_tick: clock.tick,
                };
                break;
            }

            if !inventory.has_empty_slot() {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "gather".to_string(),
                        target: Some(target_node_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("inventory full".to_string()),
                    outcome_tick: clock.tick,
                };
                break;
            }

            // All preconditions met. Start ongoing gather.
            commands.entity(agent_entity).insert(OngoingAction {
                action: Action::Gather {
                    resource_node: target_node_id,
                },
                ticks_remaining: gather_duration,
                target_entity: None,
                started_tick: clock.tick,
            });
            if let Some((kind, started)) = displaced {
                note_interrupted_prior(
                    &mut interrupted_prior,
                    kind,
                    started,
                    "redispatch",
                    clock.tick,
                );
            }

            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "gather".to_string(),
                    target: Some(target_node_id),
                },
                action_executed: ActionSummary {
                    action_type: "gather".to_string(),
                    target: Some(target_node_id),
                },
                // Started = first tick the multi-tick action is accepted.
                // Subsequent ticks set Pending (line ~1371). OR uses this to
                // emit per-event reward exactly once at dispatch time.
                result: ActionResult::Started,
                detail: Some(format!("started, ticks_remaining={}", gather_duration)),
                outcome_tick: clock.tick,
            };
            break;
        }

        if !found_node {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "gather".to_string(),
                    target: Some(target_node_id),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("resource node not found".to_string()),
                outcome_tick: clock.tick,
            };
        }
    }
}

#[cfg(test)]
mod tests {
    use super::{
        PLAGUE_XENOFLORA_REGEN_RATE, apply_gather, apply_movement, distance, tick_corruption,
        tick_disasters, tick_fauna, tick_resources,
    };
    use crate::config::loader::load_episode_config;
    use crate::config::{
        AgentConfig, BandwidthConfig, CorruptionConfig, DisasterEffect, DisasterSchedule,
        DisasterTrigger, EpisodeConfig, FaunaConfig, GameMode, GameParams, MapConfig,
        OutpostConfig, Position2D, ResourceSpawnConfig, RouteConfig, SubsystemConfig, ThawConfig,
        ZoneConfig,
    };
    use crate::ecs::components::{
        Accessible, Action, ActionBuffer, ActionOutcome, AgentId, AgentLocation, BaseTraversalCost,
        BiosphereActivity, BiosphereExposure, CorruptionState, CurrentZone, DegradeAtThawLevel,
        Energy, Exhausted, FaunaBehavior, FaunaId, FaunaType, HarvestNoise, Integrity, Inventory,
        NodeHarvestNoise, OngoingAction, Outpost, PerceptionRange, Position, RequiresThawLevel,
        ResourceNodeId, ResourceNodeType, ResourceQuality, ResourceQuantity, ResourceType,
        RouteEndpoints, RouteId, RouteLength, StationaryTicks, Terrain, ThawState, Traversable,
        TraversalCost, Velocity, ZoneBounds, ZoneId,
    };
    use crate::ecs::resources::{
        AdaptationTrackers, DisasterEvents, DisasterTracker, EpisodeConfigRes, EventLog,
        GameParamsRes, LeviathanRepelTracker, LifetimeCounters, NextEntityId, PowerStatus,
        SimClock, SimRng, ThroughputTracker,
    };
    use bevy_ecs::prelude::*;

    fn plague_conversion_test_config() -> EpisodeConfig {
        EpisodeConfig {
            seed: 42,
            tick_rate: 60.0,
            realtime_lock: false,
            max_ticks: None,
            game_mode: GameMode::Endurance,
            map: MapConfig {
                zones: vec![ZoneConfig {
                    zone_id: 2,
                    position: Position2D { x: -30.0, y: 35.0 },
                    initial_terrain: "thawed".to_string(),
                    initial_thaw_level: 1.0,
                }],
                routes: Vec::<RouteConfig>::new(),
            },
            thaw: ThawConfig {
                thaw_rate: 0.0,
                thaw_centers: vec![],
                acceleration: 0.0,
            },
            outpost: OutpostConfig {
                zone_id: 2,
                position: Position2D { x: 0.0, y: 0.0 },
                initial_integrity: 100.0,
                thermal: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.0,
                },
                power: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.0,
                },
                biofilter: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.0,
                },
                processing_slots: 2,
            },
            agents: AgentConfig {
                count: 1,
                spawn_zone: 2,
                initial_energy: 100.0,
                max_energy: 100.0,
                energy_regen_rate: 0.0,
                perception_range: 100.0,
                inventory_slots: 4,
                bandwidth: BandwidthConfig {
                    max: 10,
                    refill_per_tick: 1,
                },
            },
            resources: Vec::<ResourceSpawnConfig>::new(),
            fauna: FaunaConfig {
                grazer_noise_threshold: 5.0,
                grazer_pack_size_min: 2,
                grazer_pack_size_max: 6,
                stalker_stationary_threshold: 60,
                stalker_biosphere_threshold: 0.6,
                stalker_speed_multiplier: 1.2,
                stalker_pursuit_grace_ticks: 15,
                leviathan_biosphere_threshold: 0.9,
                leviathan_spawn_chance_per_tick: 0.0,
                leviathan_departure_ticks: 300,
                repel_threshold: 3,
                repel_window: 120,
                territory_radius: 30.0,
            },
            disasters: vec![DisasterSchedule {
                id: 1,
                trigger: DisasterTrigger::AtTick { tick: 1 },
                effect: DisasterEffect::Plague {
                    resource_type: "cryo_crystal".to_string(),
                    zones: vec![2],
                    convert_to_xenoflora: true,
                },
            }],
            corruption: CorruptionConfig {
                exposure_threshold: 0.3,
                base_rate: 0.0,
                onset_threshold: 10.0,
                assimilation_rate: 0.0,
                decay_rate: 0.0,
                mimic_ceiling: 0.4,
                sabotage_ceiling: 0.8,
            },
            params: GameParams::default(),
        }
    }

    fn advance_clock_for_test(world: &mut World) {
        let mut clock = world.resource_mut::<SimClock>();
        clock.tick += 1;
        clock.sim_time += clock.dt;
        clock.wall_time = std::time::Instant::now();
    }

    #[test]
    fn exhausted_agents_can_move_at_half_speed() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_movement);

        let mut params = GameParams::default();
        params.movement_speed = 2.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(SimClock::new(60.0, false));

        // Two zones + a traversable route between them. Exhausted agents
        // should advance progress at half the normal speed.
        world.spawn((
            ZoneId(1),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            ZoneId(2),
            Position(Position2D { x: 100.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            RouteId(1),
            RouteEndpoints(ZoneId(1), ZoneId(2)),
            Traversable(true),
            Terrain::Thawed,
            BaseTraversalCost(1.0),
            TraversalCost(1.0),
            RouteLength(100.0),
        ));

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Velocity(Position2D::default()),
                CurrentZone(ZoneId(1)),
                AgentLocation::InZone(ZoneId(1)),
                Energy {
                    current: 0.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(true),
                ActionBuffer(Action::Move {
                    target: Position2D { x: 100.0, y: 0.0 },
                }),
                ActionOutcome::default(),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        // Effective speed = 2.0 * 0.5 = 1.0. route_length = 100.
        // progress_delta = 1.0 / 100.0 = 0.01. Position lerps from (0,0)
        // toward (100,0) by 1% -> (1.0, 0.0).
        let position = world.get::<Position>(agent).unwrap().0;
        let velocity = world.get::<Velocity>(agent).unwrap().0;
        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        let location = *world.get::<AgentLocation>(agent).unwrap();

        assert!((position.x - 1.0).abs() < 1e-6);
        assert_eq!(position.y, 0.0);
        assert!((velocity.x - 1.0).abs() < 1e-6);
        assert!(matches!(
            location,
            AgentLocation::OnRoute {
                from_zone: ZoneId(1),
                to_zone: ZoneId(2),
                ..
            }
        ));
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::Pending
        ));
    }

    #[test]
    fn movement_requires_a_traversable_route_between_zones() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_movement);

        let mut params = GameParams::default();
        params.movement_speed = 10.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(SimClock::new(60.0, false));

        // Point zones at (0,0) and (30,0). Route length = 30 (euclidean).
        world.spawn((
            ZoneId(1),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            ZoneId(2),
            Position(Position2D { x: 30.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        let route_length = 30.0;
        let route = world
            .spawn((
                RouteId(1),
                RouteEndpoints(ZoneId(1), ZoneId(2)),
                Traversable(false),
                Terrain::Thawed,
                BaseTraversalCost(1.0),
                TraversalCost(1.0),
                RouteLength(route_length),
            ))
            .id();

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Velocity(Position2D::default()),
                CurrentZone(ZoneId(1)),
                AgentLocation::InZone(ZoneId(1)),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Move {
                    target: Position2D { x: 30.0, y: 0.0 },
                }),
                ActionOutcome::default(),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        // Route not traversable -> immediate FailedPrecondition, agent
        // stays at the zone 1 center point.
        let position = world.get::<Position>(agent).unwrap().0;
        let zone = world.get::<CurrentZone>(agent).unwrap().0;
        let location = *world.get::<AgentLocation>(agent).unwrap();
        let outcome = world.get::<ActionOutcome>(agent).unwrap();

        assert_eq!(position.x, 0.0);
        assert_eq!(position.y, 0.0);
        assert_eq!(zone, ZoneId(1));
        assert!(matches!(location, AgentLocation::InZone(ZoneId(1))));
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::FailedPrecondition
        ));

        // Make the route traversable and re-issue the Move: the failed
        // command was consumed from the buffer (#160), so continuing
        // requires a fresh dispatch.
        world.get_mut::<Traversable>(route).unwrap().0 = true;
        world.get_mut::<ActionBuffer>(agent).unwrap().0 = Action::Move {
            target: Position2D { x: 30.0, y: 0.0 },
        };

        // Tick N+1: route open -> agent transitions to OnRoute and advances
        // effective_speed/route_length = 10/30 ~= 0.333 progress.
        schedule.run(&mut world);
        world.flush();

        let position = world.get::<Position>(agent).unwrap().0;
        let location = *world.get::<AgentLocation>(agent).unwrap();
        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        // Position at (0 + 30 * 1/3, 0) = (10, 0).
        assert!((position.x - 10.0).abs() < 1e-4);
        assert!(matches!(
            location,
            AgentLocation::OnRoute {
                from_zone: ZoneId(1),
                to_zone: ZoneId(2),
                ..
            }
        ));
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::Pending
        ));

        // Tick N+2: progress ~ 2/3, position at (20, 0).
        schedule.run(&mut world);
        world.flush();
        let position = world.get::<Position>(agent).unwrap().0;
        assert!((position.x - 20.0).abs() < 1e-4);

        // Tick N+3: progress hits 1.0, agent arrives at zone 2 center.
        schedule.run(&mut world);
        world.flush();
        let position = world.get::<Position>(agent).unwrap().0;
        let zone = world.get::<CurrentZone>(agent).unwrap().0;
        let location = *world.get::<AgentLocation>(agent).unwrap();
        assert!((position.x - 30.0).abs() < 1e-4);
        assert_eq!(zone, ZoneId(2));
        assert!(matches!(location, AgentLocation::InZone(ZoneId(2))));
    }

    /// Agent mid-route when route floods should freeze and fail; re-issuing
    /// Move after traversability restores should resume from current progress.
    #[test]
    fn route_flood_mid_transit_freezes_agent_until_restored() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_movement);

        let mut params = GameParams::default();
        params.movement_speed = 10.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(SimClock::new(60.0, false));

        world.spawn((
            ZoneId(1),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            ZoneId(2),
            Position(Position2D { x: 30.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        let route = world
            .spawn((
                RouteId(1),
                RouteEndpoints(ZoneId(1), ZoneId(2)),
                Traversable(true),
                Terrain::Thawed,
                BaseTraversalCost(1.0),
                TraversalCost(1.0),
                RouteLength(30.0),
            ))
            .id();

        let agent = world
            .spawn((
                AgentId(0),
                // Start at zone 1's center (point-zones model).
                Position(Position2D { x: 0.0, y: 0.0 }),
                Velocity(Position2D::default()),
                CurrentZone(ZoneId(1)),
                AgentLocation::OnRoute {
                    route: RouteId(1),
                    from_zone: ZoneId(1),
                    to_zone: ZoneId(2),
                    progress: 0.0,
                },
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Move {
                    target: Position2D { x: 30.0, y: 0.0 },
                }),
                ActionOutcome::default(),
            ))
            .id();

        // Tick 1: advance once along the route. progress 10/30 = 1/3.
        // Position lerps from (0,0) -> (30,0) by 1/3 -> (10, 0).
        schedule.run(&mut world);
        world.flush();
        let pos_before_flood = world.get::<Position>(agent).unwrap().0;
        assert!((pos_before_flood.x - 10.0).abs() < 1e-4);

        // Route floods.
        world.get_mut::<Traversable>(route).unwrap().0 = false;
        world
            .get_mut::<Terrain>(route)
            .unwrap()
            .clone_from(&Terrain::Flooded);

        // Tick 2: attempt to advance -- frozen, FailedPrecondition, position unchanged.
        schedule.run(&mut world);
        world.flush();
        let pos_during_flood = world.get::<Position>(agent).unwrap().0;
        let location_during_flood = *world.get::<AgentLocation>(agent).unwrap();
        let outcome = world.get::<ActionOutcome>(agent).unwrap().clone();
        assert!((pos_during_flood.x - pos_before_flood.x).abs() < 1e-9);
        assert!(matches!(
            location_during_flood,
            AgentLocation::OnRoute { .. }
        ));
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::FailedPrecondition
        ));

        // Route restored. Re-issue the Move: the failed command was consumed
        // from the buffer (#160), so resuming requires a fresh dispatch.
        world.get_mut::<Traversable>(route).unwrap().0 = true;
        world
            .get_mut::<Terrain>(route)
            .unwrap()
            .clone_from(&Terrain::Thawed);
        world.get_mut::<ActionBuffer>(agent).unwrap().0 = Action::Move {
            target: Position2D { x: 30.0, y: 0.0 },
        };

        // Tick 3: advance resumes from saved progress. Another 1/3 -> (20, 0).
        schedule.run(&mut world);
        world.flush();
        let pos_after_restore = world.get::<Position>(agent).unwrap().0;
        assert!((pos_after_restore.x - 20.0).abs() < 1e-4);
    }

    /// Agent trying to move to a zone without a route fails immediately.
    #[test]
    fn move_to_unconnected_zone_fails_precondition() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_movement);

        let mut params = GameParams::default();
        params.movement_speed = 5.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(SimClock::new(60.0, false));

        world.spawn((
            ZoneId(1),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            ZoneId(2),
            Position(Position2D { x: 40.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        // No route between zones.

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Velocity(Position2D::default()),
                CurrentZone(ZoneId(1)),
                AgentLocation::InZone(ZoneId(1)),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Move {
                    target: Position2D { x: 40.0, y: 0.0 },
                }),
                ActionOutcome::default(),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        let position = world.get::<Position>(agent).unwrap().0;
        let location = *world.get::<AgentLocation>(agent).unwrap();
        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(position.x, 0.0);
        assert!(matches!(location, AgentLocation::InZone(ZoneId(1))));
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::FailedPrecondition
        ));
    }

    /// Multi-hop Move: target is 2 zones away with no direct route. The sim
    /// should pathfind and move the agent toward the first hop, then (next
    /// tick) continue toward the final target.
    #[test]
    fn move_multi_hop_pathfinds_through_intermediate_zone() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_movement);

        let mut params = GameParams::default();
        params.movement_speed = 30.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(SimClock::new(60.0, false));

        // 3 zones in a line: 0 -- 1 -- 2. Direct routes 0<->1 and 1<->2, but
        // no 0<->2. Agent at zone 0 wants to reach zone 2.
        world.spawn((
            ZoneId(0),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            ZoneId(1),
            Position(Position2D { x: 30.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            ZoneId(2),
            Position(Position2D { x: 60.0, y: 0.0 }),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            RouteId(0),
            RouteEndpoints(ZoneId(0), ZoneId(1)),
            Traversable(true),
            Terrain::Thawed,
            BaseTraversalCost(1.0),
            TraversalCost(1.0),
            RouteLength(30.0),
        ));
        world.spawn((
            RouteId(1),
            RouteEndpoints(ZoneId(1), ZoneId(2)),
            Traversable(true),
            Terrain::Thawed,
            BaseTraversalCost(1.0),
            TraversalCost(1.0),
            RouteLength(30.0),
        ));

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Velocity(Position2D::default()),
                CurrentZone(ZoneId(0)),
                AgentLocation::InZone(ZoneId(0)),
                Energy {
                    current: 1000.0,
                    max: 1000.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                // Target is at zone 2's center (60, 0). No direct 0<->2 route.
                ActionBuffer(Action::Move {
                    target: Position2D { x: 60.0, y: 0.0 },
                }),
                ActionOutcome::default(),
            ))
            .id();

        // Tick 1: sim pathfinds, picks zone 1 as next hop, advances along
        // route 0. effective_speed=30, route_length=30 -> progress=1.0 ->
        // arrives at zone 1 center (30, 0) this tick.
        schedule.run(&mut world);
        world.flush();
        let position = world.get::<Position>(agent).unwrap().0;
        let location = *world.get::<AgentLocation>(agent).unwrap();
        assert!((position.x - 30.0).abs() < 1e-4);
        assert!(matches!(location, AgentLocation::InZone(ZoneId(1))));

        // Tick 2: now at zone 1, agent's Move still targets (60, 0) -> zone 2.
        // Sim finds direct route 1<->2 (no pathfinding needed this time),
        // transitions to OnRoute and advances full route length -> arrives
        // at zone 2 center (60, 0).
        schedule.run(&mut world);
        world.flush();
        let position = world.get::<Position>(agent).unwrap().0;
        let location = *world.get::<AgentLocation>(agent).unwrap();
        assert!((position.x - 60.0).abs() < 1e-4);
        assert!(matches!(location, AgentLocation::InZone(ZoneId(2))));
    }

    #[test]
    fn stalkers_only_spawn_when_a_stationary_agent_is_present() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(tick_fauna);

        let mut config = plague_conversion_test_config();
        config.fauna.stalker_biosphere_threshold = 0.0;
        config.fauna.stalker_stationary_threshold = 3;
        world.insert_resource(EpisodeConfigRes(config.clone()));
        world.insert_resource(GameParamsRes(config.params.clone()));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(SimRng::new(42));
        world.insert_resource(NextEntityId(1));
        world.insert_resource(EventLog::default());
        world.insert_resource(LeviathanRepelTracker::default());

        world.spawn((
            ZoneId(2),
            Position(Position2D { x: -30.0, y: 35.0 }),
            ZoneBounds,
            BiosphereActivity { level: 200.0 },
            HarvestNoise { level: 0.0 },
        ));
        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: -30.0, y: 35.0 }),
                CurrentZone(ZoneId(2)),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                ActionBuffer(Action::Noop),
                StationaryTicks(2),
                PerceptionRange(100.0),
                BiosphereExposure::default(),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        let stalker_count = world
            .query::<&FaunaType>()
            .iter(&world)
            .filter(|fauna_type| **fauna_type == FaunaType::Stalker)
            .count();
        assert_eq!(stalker_count, 0);

        world.get_mut::<StationaryTicks>(agent).unwrap().0 = 3;

        schedule.run(&mut world);
        world.flush();

        let stalkers: Vec<(FaunaType, FaunaBehavior)> = world
            .query::<(&FaunaType, &FaunaBehavior)>()
            .iter(&world)
            .map(|(fauna_type, behavior)| (*fauna_type, *behavior))
            .collect();

        assert_eq!(
            stalkers
                .iter()
                .filter(|(fauna_type, _)| *fauna_type == FaunaType::Stalker)
                .count(),
            1
        );
        assert!(stalkers.iter().any(|(fauna_type, behavior)| {
            *fauna_type == FaunaType::Stalker && *behavior == FaunaBehavior::Lurking
        }));
    }

    #[test]
    fn lack_of_stationary_agents_does_not_block_leviathan_spawn() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(tick_fauna);

        let mut config = plague_conversion_test_config();
        config.fauna.stalker_biosphere_threshold = 0.0;
        config.fauna.stalker_stationary_threshold = 3;
        config.fauna.leviathan_biosphere_threshold = 0.5;
        config.fauna.leviathan_spawn_chance_per_tick = 1.0;
        world.insert_resource(EpisodeConfigRes(config.clone()));
        world.insert_resource(GameParamsRes(config.params.clone()));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(SimRng::new(42));
        world.insert_resource(NextEntityId(1));
        world.insert_resource(EventLog::default());
        world.insert_resource(LeviathanRepelTracker::default());

        world.spawn((
            ZoneId(2),
            Position(Position2D { x: -30.0, y: 35.0 }),
            ZoneBounds,
            BiosphereActivity { level: 1.0 },
            HarvestNoise { level: 0.0 },
        ));
        world.spawn((
            AgentId(0),
            Position(Position2D { x: -30.0, y: 35.0 }),
            CurrentZone(ZoneId(2)),
            Energy {
                current: 100.0,
                max: 100.0,
                regen_rate: 0.0,
            },
            ActionBuffer(Action::Noop),
            StationaryTicks(0),
            PerceptionRange(100.0),
            BiosphereExposure::default(),
        ));

        schedule.run(&mut world);
        world.flush();

        assert_eq!(
            world
                .query::<&FaunaType>()
                .iter(&world)
                .filter(|fauna_type| **fauna_type == FaunaType::Stalker)
                .count(),
            0
        );
        assert_eq!(
            world
                .query::<&FaunaType>()
                .iter(&world)
                .filter(|fauna_type| **fauna_type == FaunaType::Leviathan)
                .count(),
            1
        );
    }

    #[test]
    fn exposure_threshold_is_enforced_before_exposure_accumulates() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(tick_corruption);

        let mut config = plague_conversion_test_config();
        config.corruption.exposure_threshold = 0.3;
        config.corruption.base_rate = 0.4;
        world.insert_resource(EpisodeConfigRes(config));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(crate::ecs::resources::CorruptionTracker::default());

        let zone = world
            .spawn((
                ZoneId(2),
                ZoneBounds,
                Terrain::Thawed,
                BiosphereActivity { level: 0.2 },
            ))
            .id();
        let agent = world
            .spawn((
                AgentId(0),
                CurrentZone(ZoneId(2)),
                BiosphereExposure {
                    level: 1.0,
                    decay_rate: 0.1,
                },
                CorruptionState::Clean,
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        assert!((world.get::<BiosphereExposure>(agent).unwrap().level - 0.9).abs() < 1e-6);

        world.get_mut::<BiosphereActivity>(zone).unwrap().level = 0.5;
        world.get_mut::<BiosphereExposure>(agent).unwrap().level = 0.0;

        schedule.run(&mut world);
        world.flush();

        assert!((world.get::<BiosphereExposure>(agent).unwrap().level - 0.2).abs() < 1e-6);
    }

    #[test]
    fn leviathans_block_gathering_in_their_zone() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_gather);

        let mut params = GameParams::default();
        params.gather_duration = 2;
        params.gather_range = 20.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(SimClock::new(60.0, false));

        world.spawn((ZoneId(1), ZoneBounds, HarvestNoise { level: 0.0 }));

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Gather { resource_node: 10 }),
                ActionOutcome::default(),
                Inventory::new(4),
                CurrentZone(ZoneId(1)),
            ))
            .id();

        world.spawn((
            ResourceNodeId(10),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ResourceNodeType(ResourceType::GeothermalOre),
            ResourceQuantity {
                current: 20.0,
                max: 20.0,
                regen_rate: 0.0,
            },
            ResourceQuality(0.8),
            Accessible(true),
            NodeHarvestNoise(1.0),
            CurrentZone(ZoneId(1)),
        ));
        world.spawn((FaunaId(99), CurrentZone(ZoneId(1)), FaunaType::Leviathan));

        schedule.run(&mut world);
        world.flush();

        let action_buffer = world.get::<ActionBuffer>(agent).unwrap();
        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        let inventory = world.get::<Inventory>(agent).unwrap();

        assert!(matches!(action_buffer.0, Action::Noop));
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::FailedPrecondition
        ));
        assert_eq!(
            outcome.detail.as_deref(),
            Some("resource access blocked by leviathan")
        );
        assert!(inventory.slots.iter().all(Option::is_none));
    }

    #[test]
    fn gather_is_consumed_after_one_completed_cycle() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_gather);

        let mut params = GameParams::default();
        params.gather_duration = 2;
        params.gather_range = 20.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(SimClock::new(60.0, false));

        world.spawn((ZoneId(1), ZoneBounds, HarvestNoise { level: 0.0 }));

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Gather { resource_node: 10 }),
                ActionOutcome::default(),
                Inventory::new(4),
                CurrentZone(ZoneId(1)),
            ))
            .id();

        let node = world
            .spawn((
                ResourceNodeId(10),
                Position(Position2D { x: 0.0, y: 0.0 }),
                ResourceNodeType(ResourceType::GeothermalOre),
                ResourceQuantity {
                    current: 20.0,
                    max: 20.0,
                    regen_rate: 0.0,
                },
                ResourceQuality(0.8),
                Accessible(true),
                NodeHarvestNoise(1.0),
                CurrentZone(ZoneId(1)),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        {
            let ongoing = world.get::<OngoingAction>(agent);
            let action_buffer = world.get::<ActionBuffer>(agent).unwrap();
            let inventory = world.get::<Inventory>(agent).unwrap();

            assert!(ongoing.is_some());
            assert!(matches!(
                action_buffer.0,
                Action::Gather { resource_node: 10 }
            ));
            assert!(inventory.slots.iter().all(Option::is_none));
        }

        schedule.run(&mut world);
        world.flush();

        {
            let ongoing = world.get::<OngoingAction>(agent);
            let action_buffer = world.get::<ActionBuffer>(agent).unwrap();
            let inventory = world.get::<Inventory>(agent).unwrap();

            assert!(ongoing.is_some());
            assert!(matches!(
                action_buffer.0,
                Action::Gather { resource_node: 10 }
            ));
            assert!(inventory.slots.iter().all(Option::is_none));
        }

        schedule.run(&mut world);
        world.flush();

        {
            let ongoing = world.get::<OngoingAction>(agent);
            let action_buffer = world.get::<ActionBuffer>(agent).unwrap();
            let inventory = world.get::<Inventory>(agent).unwrap();
            let outcome = world.get::<ActionOutcome>(agent).unwrap();
            let node_quantity = world.get::<ResourceQuantity>(node).unwrap();

            assert!(ongoing.is_none());
            assert!(matches!(action_buffer.0, Action::Noop));
            assert!(inventory.slots[0].is_some());
            assert!(inventory.slots[1].is_none());
            assert!(matches!(
                outcome.result,
                crate::ecs::components::ActionResult::Success
            ));
            assert_eq!(node_quantity.current, 15.0);
            // outcome_tick should reflect the sim's current tick when the
            // outcome resolved, not the default 0. SimClock starts at 0 and
            // is never advanced in this test, so we assert >= 0 (any value
            // matching clock.tick works); use the live clock for equality.
            let live_tick = world.resource::<SimClock>().tick;
            assert_eq!(
                outcome.outcome_tick, live_tick,
                "outcome_tick should match the sim tick at resolution",
            );
        }
    }

    #[test]
    fn outcome_tick_is_populated_from_clock_for_apply_gather() {
        // Drive the clock forward to a non-zero, non-default value before
        // dispatching gather. This catches the regression where outcome_tick
        // was hard-coded to 0 instead of clock.tick.
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_gather);

        let mut params = GameParams::default();
        params.gather_duration = 1; // resolve in a single tick
        params.gather_range = 20.0;
        world.insert_resource(GameParamsRes(params));
        let mut clock = SimClock::new(60.0, false);
        clock.tick = 42; // distinctive non-zero, non-default
        world.insert_resource(clock);

        world.spawn((ZoneId(1), ZoneBounds, HarvestNoise { level: 0.0 }));

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Gather { resource_node: 10 }),
                ActionOutcome::default(),
                Inventory::new(4),
                CurrentZone(ZoneId(1)),
            ))
            .id();
        world.spawn((
            ResourceNodeId(10),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ResourceNodeType(ResourceType::GeothermalOre),
            ResourceQuantity {
                current: 20.0,
                max: 20.0,
                regen_rate: 0.0,
            },
            ResourceQuality(0.8),
            Accessible(true),
            NodeHarvestNoise(1.0),
            CurrentZone(ZoneId(1)),
        ));

        // First run starts the gather (sets Started). Outcome_tick should
        // already reflect clock.tick=42 here -- the sim sets it whenever it
        // updates the outcome, including on dispatch. Started (not Pending)
        // signals the dispatch tick so OR can credit GATHER_REWARD exactly
        // once.
        schedule.run(&mut world);
        world.flush();
        let outcome_after_dispatch = world.get::<ActionOutcome>(agent).unwrap().clone();
        assert_eq!(outcome_after_dispatch.outcome_tick, 42);
        assert!(
            matches!(
                outcome_after_dispatch.result,
                crate::ecs::components::ActionResult::Started
            ),
            "gather dispatch tick should set Started, got {:?}",
            outcome_after_dispatch.result,
        );
        // Advance clock and run again to complete (gather_duration=1).
        world.resource_mut::<SimClock>().tick = 43;
        schedule.run(&mut world);
        world.flush();
        let outcome_after_complete = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(outcome_after_complete.outcome_tick, 43);
        assert!(matches!(
            outcome_after_complete.result,
            crate::ecs::components::ActionResult::Success
        ));
    }

    #[test]
    fn exhausted_gather_is_consumed_and_does_not_auto_retry_after_recovery() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_gather);

        let mut params = GameParams::default();
        params.gather_duration = 2;
        params.gather_range = 20.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(SimClock::new(60.0, false));

        world.spawn((ZoneId(1), ZoneBounds, HarvestNoise { level: 0.0 }));

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 0.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(true),
                ActionBuffer(Action::Gather { resource_node: 10 }),
                ActionOutcome::default(),
                Inventory::new(4),
                CurrentZone(ZoneId(1)),
            ))
            .id();

        let node = world
            .spawn((
                ResourceNodeId(10),
                Position(Position2D { x: 0.0, y: 0.0 }),
                ResourceNodeType(ResourceType::GeothermalOre),
                ResourceQuantity {
                    current: 20.0,
                    max: 20.0,
                    regen_rate: 0.0,
                },
                ResourceQuality(0.8),
                Accessible(true),
                NodeHarvestNoise(1.0),
                CurrentZone(ZoneId(1)),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        {
            let ongoing = world.get::<OngoingAction>(agent);
            let action_buffer = world.get::<ActionBuffer>(agent).unwrap();
            let outcome = world.get::<ActionOutcome>(agent).unwrap();
            let inventory = world.get::<Inventory>(agent).unwrap();
            let node_quantity = world.get::<ResourceQuantity>(node).unwrap();

            assert!(ongoing.is_none());
            assert!(matches!(action_buffer.0, Action::Noop));
            assert!(matches!(
                outcome.result,
                crate::ecs::components::ActionResult::Exhausted
            ));
            assert!(inventory.slots.iter().all(Option::is_none));
            assert_eq!(node_quantity.current, 20.0);
        }

        {
            let mut exhausted = world.get_mut::<Exhausted>(agent).unwrap();
            exhausted.0 = false;
        }

        schedule.run(&mut world);
        world.flush();

        {
            let ongoing = world.get::<OngoingAction>(agent);
            let action_buffer = world.get::<ActionBuffer>(agent).unwrap();
            let inventory = world.get::<Inventory>(agent).unwrap();
            let node_quantity = world.get::<ResourceQuantity>(node).unwrap();

            assert!(ongoing.is_none());
            assert!(matches!(action_buffer.0, Action::Noop));
            assert!(inventory.slots.iter().all(Option::is_none));
            assert_eq!(node_quantity.current, 20.0);
        }
    }

    #[test]
    fn plague_converted_xenoflora_regen_is_tick_based() {
        let mut world = World::new();
        let mut disaster_schedule = Schedule::default();
        let mut resource_schedule = Schedule::default();
        disaster_schedule.add_systems(tick_disasters);
        resource_schedule.add_systems(tick_resources);

        let mut clock = SimClock::new(60.0, false);
        clock.tick = 1;
        world.insert_resource(clock);
        world.insert_resource(EpisodeConfigRes(plague_conversion_test_config()));
        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(SimRng::new(42));
        world.insert_resource(NextEntityId(100));
        world.insert_resource(DisasterTracker::default());
        world.insert_resource(DisasterEvents::default());
        world.insert_resource(ThroughputTracker::default());
        world.insert_resource(AdaptationTrackers::default());

        world.spawn((
            ZoneId(2),
            Position(Position2D { x: -30.0, y: 35.0 }),
            ZoneBounds,
            ThawState { level: 1.0 },
            BiosphereActivity { level: 0.0 },
            Terrain::Thawed,
        ));
        world.spawn((Outpost, Integrity(100.0)));
        world.spawn((
            ResourceNodeId(10),
            CurrentZone(ZoneId(2)),
            ResourceNodeType(ResourceType::CryoCrystal),
            ResourceQuantity {
                current: 30.0,
                max: 30.0,
                regen_rate: 0.0,
            },
            Accessible(true),
            RequiresThawLevel(0.0),
            DegradeAtThawLevel(None),
        ));

        disaster_schedule.run(&mut world);
        world.flush();

        let mut converted_entity = None;
        let mut query = world.query::<(
            Entity,
            &CurrentZone,
            &ResourceNodeType,
            &ResourceQuantity,
            &Accessible,
        )>();
        for (entity, zone, node_type, quantity, accessible) in query.iter(&world) {
            if zone.0 == ZoneId(2) && node_type.0 == ResourceType::XenofloraSample {
                converted_entity = Some(entity);
                assert!(accessible.0);
                assert!((quantity.regen_rate - PLAGUE_XENOFLORA_REGEN_RATE).abs() < 1e-6);
            }
        }

        let converted_entity = converted_entity.expect("converted xenoflora node should spawn");
        world
            .get_mut::<ResourceQuantity>(converted_entity)
            .unwrap()
            .current = 10.0;

        resource_schedule.run(&mut world);
        world.flush();

        let quantity = world.get::<ResourceQuantity>(converted_entity).unwrap();
        assert!((quantity.current - (10.0 + PLAGUE_XENOFLORA_REGEN_RATE)).abs() < 1e-6);
    }

    #[test]
    fn or_standard_plague_conversion_regen_matches_legacy_60hz() {
        let path = std::path::Path::new("episodes/old/or_standard.toml");
        if !path.exists() {
            return;
        }

        let config = load_episode_config(path).expect("or_standard.toml should load");
        assert_eq!(config.tick_rate, 60.0);

        let mut world = World::new();
        world.insert_resource(EpisodeConfigRes(config.clone()));
        world.insert_resource(GameParamsRes(config.params.clone()));
        world.insert_resource(NextEntityId(1));
        world.insert_resource(SimClock::new(config.tick_rate, false));
        world.insert_resource(SimRng::new(config.seed));
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(EventLog::default());
        world.insert_resource(DisasterTracker::default());
        world.insert_resource(DisasterEvents::default());
        world.insert_resource(ThroughputTracker::default());
        world.insert_resource(AdaptationTrackers::default());
        world.insert_resource(PowerStatus::default());

        let mut startup_schedule = Schedule::default();
        let mut thaw_schedule = Schedule::default();
        let mut resource_schedule = Schedule::default();
        let mut disaster_schedule = Schedule::default();
        let mut movement_schedule = Schedule::default();
        let mut gather_schedule = Schedule::default();

        startup_schedule.add_systems(super::spawn_world);
        thaw_schedule.add_systems(super::advance_thaw);
        resource_schedule.add_systems(tick_resources);
        disaster_schedule.add_systems(tick_disasters);
        movement_schedule.add_systems(super::apply_movement);
        gather_schedule.add_systems(apply_gather);

        startup_schedule.run(&mut world);
        world.flush();

        let agent_entity = world
            .query::<(Entity, &AgentId)>()
            .iter(&world)
            .find_map(|(entity, agent_id)| (agent_id.0 == 0).then_some(entity))
            .expect("agent 0 should exist");

        let target_pos = Position2D { x: -30.0, y: 35.0 };
        world.get_mut::<ActionBuffer>(agent_entity).unwrap().0 =
            Action::Move { target: target_pos };

        for _ in 0..1200 {
            advance_clock_for_test(&mut world);

            thaw_schedule.run(&mut world);
            world.flush();
            resource_schedule.run(&mut world);
            world.flush();
            disaster_schedule.run(&mut world);
            world.flush();
            movement_schedule.run(&mut world);
            world.flush();
            gather_schedule.run(&mut world);
            world.flush();
        }

        let mut converted_node = None;
        let mut node_query = world.query::<(
            Entity,
            &Position,
            &ResourceNodeId,
            &ResourceNodeType,
            &ResourceQuantity,
        )>();
        for (entity, position, node_id, node_type, quantity) in node_query.iter(&world) {
            if node_type.0 == ResourceType::XenofloraSample
                && (position.0.x - target_pos.x).abs() < 1e-6
                && (position.0.y - target_pos.y).abs() < 1e-6
            {
                converted_node = Some((entity, node_id.0 as u64));
                assert!((quantity.current - 20.0).abs() < 1e-6);
            }
        }

        let (converted_entity, converted_id) =
            converted_node.expect("plague should spawn converted xenoflora in zone 2");
        let agent_pos = world.get::<Position>(agent_entity).unwrap().0;
        assert!(distance(&agent_pos, &target_pos) < config.params.gather_range);

        world.get_mut::<ActionBuffer>(agent_entity).unwrap().0 = Action::Gather {
            resource_node: converted_id,
        };

        for _ in 0..16 {
            advance_clock_for_test(&mut world);

            thaw_schedule.run(&mut world);
            world.flush();
            resource_schedule.run(&mut world);
            world.flush();
            disaster_schedule.run(&mut world);
            world.flush();
            movement_schedule.run(&mut world);
            world.flush();
            gather_schedule.run(&mut world);
            world.flush();
        }

        let quantity_after_gather = world.get::<ResourceQuantity>(converted_entity).unwrap();
        assert!((quantity_after_gather.current - 15.0).abs() < 1e-6);

        advance_clock_for_test(&mut world);
        thaw_schedule.run(&mut world);
        world.flush();
        resource_schedule.run(&mut world);
        world.flush();
        disaster_schedule.run(&mut world);
        world.flush();
        movement_schedule.run(&mut world);
        world.flush();
        gather_schedule.run(&mut world);
        world.flush();

        let quantity_after_regen = world.get::<ResourceQuantity>(converted_entity).unwrap();
        assert!((quantity_after_regen.current - (15.0 + PLAGUE_XENOFLORA_REGEN_RATE)).abs() < 1e-6);
    }
}

// -- Resource tick system --

pub fn tick_resources(
    clock: Res<SimClock>,
    zones: Query<(&ZoneId, &ThawState), With<ZoneBounds>>,
    mut nodes: Query<
        (
            &CurrentZone,
            &mut ResourceQuantity,
            &mut Accessible,
            &RequiresThawLevel,
            &DegradeAtThawLevel,
        ),
        With<ResourceNodeId>,
    >,
) {
    let _ = &clock; // clock kept in signature for consistency

    // Build zone thaw lookup
    let zone_thaw: std::collections::HashMap<u32, f32> =
        zones.iter().map(|(id, thaw)| (id.0, thaw.level)).collect();

    for (zone, mut quantity, mut accessible, requires_thaw, degrade_at) in nodes.iter_mut() {
        let thaw_level = zone_thaw.get(&zone.0.0).copied().unwrap_or(0.0);

        // Accessibility based on thaw level
        let mut is_accessible = thaw_level >= requires_thaw.0;

        // CryoCrystal degradation: becomes inaccessible when thaw exceeds threshold
        if let Some(degrade_level) = degrade_at.0
            && thaw_level >= degrade_level
        {
            is_accessible = false;
        }

        accessible.0 = is_accessible;

        // Regeneration: any node below max regenerates each tick. The
        // previous `> 0.0` guard turned routine over-extraction into
        // permanent node death, which the DP scheduler's continuous-
        // regen supply model has no way to anticipate and which doesn't
        // match the ecological priors of the rest of the sim. Clamping
        // to `>= 0.0` afterwards keeps any negative outliers safe.
        if quantity.current < quantity.max {
            quantity.current = (quantity.current + quantity.regen_rate).min(quantity.max);
        }
        if quantity.current < 0.0 {
            quantity.current = 0.0;
        }
    }
}

// -- Process system --

// #40: apply a slot-occupancy delta to one station's live component and to
// the per-tick tally used for same-tick gating.
#[allow(clippy::type_complexity)]
fn adjust_processing_occupancy(
    station_id: u64,
    delta: i32,
    occupied_now: &mut std::collections::HashMap<u64, u32>,
    outpost: &mut Query<
        (Entity, &Position, &mut ProcessingStation),
        (With<Outpost>, Without<AgentId>, Without<StructureId>),
    >,
    field_stations: &mut Query<
        (&StructureId, &Position, &Structure, &mut ProcessingStation),
        (With<StructureId>, Without<Outpost>, Without<AgentId>),
    >,
) {
    let tally = occupied_now.entry(station_id).or_insert(0);
    *tally = tally.saturating_add_signed(delta);
    if station_id == 0 {
        if let Some((_, _, mut ps)) = outpost.iter_mut().next() {
            ps.occupied = ps.occupied.saturating_add_signed(delta);
        }
    } else if let Some((_, _, _, mut ps)) = field_stations
        .iter_mut()
        .find(|(sid, _, _, _)| sid.0 as u64 == station_id)
    {
        ps.occupied = ps.occupied.saturating_add_signed(delta);
    }
}

#[allow(clippy::type_complexity)]
pub fn apply_process(
    mut commands: Commands,
    params: Res<GameParamsRes>,
    power_status: Res<PowerStatus>,
    clock: Res<SimClock>,
    mut agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            &mut Energy,
            &Exhausted,
            &mut ActionBuffer,
            &mut ActionOutcome,
            &mut Inventory,
            Option<&mut OngoingAction>,
            Option<&mut InterruptedPrior>,
        ),
        (With<AgentId>, Without<Outpost>, Without<StructureId>),
    >,
    mut outpost: Query<
        (Entity, &Position, &mut ProcessingStation),
        (With<Outpost>, Without<AgentId>, Without<StructureId>),
    >,
    mut field_stations: Query<
        (&StructureId, &Position, &Structure, &mut ProcessingStation),
        (With<StructureId>, Without<Outpost>, Without<AgentId>),
    >,
) {
    let interact_range = params.0.interact_range;
    let process_duration = params.0.process_duration;
    let base_process_cost = params.0.base_process_cost;

    // #40: occupancy is recounted from live OngoingAction components each
    // tick rather than trusted as a running total. Systems that can run
    // before this one (apply_gather's start path, apply_build/repair/repel)
    // may overwrite an agent's ongoing Process without this system observing
    // the cancellation, which would permanently leak a stored counter.
    let mut occupied_now: std::collections::HashMap<u64, u32> = std::collections::HashMap::new();
    for (_, _, _, _, _, _, _, _, ongoing, _) in agents.iter() {
        if let Some(ongoing) = ongoing
            && let Action::Process { station, .. } = ongoing.action
        {
            *occupied_now.entry(station).or_insert(0) += 1;
        }
    }
    if let Some((_, _, mut ps)) = outpost.iter_mut().next() {
        ps.occupied = occupied_now.get(&0).copied().unwrap_or(0);
    }
    for (sid, _, _, mut ps) in field_stations.iter_mut() {
        ps.occupied = occupied_now.get(&(sid.0 as u64)).copied().unwrap_or(0);
    }

    // Get outpost info (use entity index as station id for now; station_id=0 is outpost)
    let outpost_info: Option<(Entity, Position2D, u32, bool)> = outpost
        .iter()
        .next()
        .map(|(e, pos, ps)| (e, pos.0, ps.slots, ps.operational));

    // Collect field station info: (station_id, position, total_slots, operational)
    let field_station_info: Vec<(u64, Position2D, u32, bool)> = field_stations
        .iter()
        .filter(|(_, _, s, _)| s.structure_type == StructureType::FieldStation)
        .map(|(sid, pos, s, ps)| {
            (
                sid.0 as u64,
                pos.0,
                ps.slots,
                ps.operational && s.operational,
            )
        })
        .collect();

    for (
        agent_entity,
        _agent_id,
        agent_pos,
        mut energy,
        exhausted,
        mut action_buffer,
        mut outcome,
        mut inventory,
        ongoing_opt,
        mut interrupted_prior,
    ) in agents.iter_mut()
    {
        let (target_slot, target_station, want_building_material) = match &action_buffer.0 {
            Action::Process {
                input_slot,
                station,
                building_material,
            } => (*input_slot, *station, *building_material),
            _ => {
                // If agent has an ongoing process but switched actions, cancel it
                if let Some(ongoing) = ongoing_opt
                    && let Action::Process {
                        station: cancelled_station,
                        ..
                    } = ongoing.action
                {
                    commands.entity(agent_entity).remove::<OngoingAction>();
                    adjust_processing_occupancy(
                        cancelled_station,
                        -1,
                        &mut occupied_now,
                        &mut outpost,
                        &mut field_stations,
                    );
                    note_interrupted_prior(
                        &mut interrupted_prior,
                        "process",
                        ongoing.started_tick,
                        "redispatch",
                        clock.tick,
                    );
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: action_buffer.0.action_type_str().to_string(),
                            target: None,
                        },
                        action_executed: ActionSummary {
                            action_type: "process".to_string(),
                            target: None,
                        },
                        result: ActionResult::Interrupted,
                        detail: Some("action changed".to_string()),
                        outcome_tick: clock.tick,
                    };
                }
                continue;
            }
        };

        // In-flight action of a different kind that a successful fresh
        // process start would displace (#182).
        let displaced =
            displaced_ongoing_info(&ongoing_opt, |a| matches!(a, Action::Process { .. }));

        // Check if we already have an ongoing process
        if let Some(mut ongoing) = ongoing_opt
            && let Action::Process {
                input_slot: ongoing_slot,
                station: ongoing_station,
                building_material: ongoing_bm,
            } = &ongoing.action
        {
            if *ongoing_slot != target_slot || *ongoing_station != target_station {
                // Target changed, cancel
                commands.entity(agent_entity).remove::<OngoingAction>();
                adjust_processing_occupancy(
                    *ongoing_station,
                    -1,
                    &mut occupied_now,
                    &mut outpost,
                    &mut field_stations,
                );
                note_interrupted_prior(
                    &mut interrupted_prior,
                    "process",
                    ongoing.started_tick,
                    "redispatch",
                    clock.tick,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "process".to_string(),
                        target: Some(target_station),
                    },
                    action_executed: ActionSummary {
                        action_type: "process".to_string(),
                        target: Some(*ongoing_station),
                    },
                    result: ActionResult::Interrupted,
                    detail: Some("target changed".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Tick down. When outpost power is offline, processing runs at half speed:
            // we only decrement on even clock ticks so a mid-process power failure slows the
            // remaining work as well.
            if ongoing.ticks_remaining > 1 {
                let should_decrement = power_status.operational || clock.tick.is_multiple_of(2);
                if should_decrement {
                    ongoing.ticks_remaining -= 1;
                }
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "process".to_string(),
                        target: Some(target_station),
                    },
                    action_executed: ActionSummary {
                        action_type: "process".to_string(),
                        target: Some(target_station),
                    },
                    result: ActionResult::Pending,
                    detail: Some(format!("ticks_remaining={}", ongoing.ticks_remaining)),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Completion
            commands.entity(agent_entity).remove::<OngoingAction>();
            adjust_processing_occupancy(
                target_station,
                -1,
                &mut occupied_now,
                &mut outpost,
                &mut field_stations,
            );

            // Re-validate inventory slot at completion
            let slot_contents = inventory.slots.get(target_slot).cloned().flatten();
            let slot_item = match slot_contents {
                Some(item) if item.item_type.is_raw() => item,
                _ => {
                    // Consume the command on failure so it cannot silently
                    // re-fire next tick. Mirrors apply_gather (#160). Applied
                    // at every FailedPrecondition site in this system.
                    action_buffer.0 = Action::Noop;
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: "process".to_string(),
                            target: Some(target_station),
                        },
                        action_executed: ActionSummary {
                            action_type: "process".to_string(),
                            target: Some(target_station),
                        },
                        result: ActionResult::FailedPrecondition,
                        detail: Some("input slot no longer contains raw resource".to_string()),
                        outcome_tick: clock.tick,
                    };
                    continue;
                }
            };

            let output_slot = inventory
                .slots
                .iter()
                .enumerate()
                .find(|(idx, slot)| *idx != target_slot && slot.is_none())
                .map(|(idx, _)| idx)
                .unwrap_or(target_slot);

            // Convert raw to processed (or BuildingMaterial if requested)
            let (processed_type, yield_factor) = if *ongoing_bm {
                (ItemType::BuildingMaterial, 1.0)
            } else {
                match slot_item.item_type.processed_form() {
                    Some(pt) => (pt, slot_item.item_type.processing_yield_factor()),
                    None => {
                        action_buffer.0 = Action::Noop;
                        *outcome = ActionOutcome {
                            action_submitted: ActionSummary {
                                action_type: "process".to_string(),
                                target: Some(target_station),
                            },
                            action_executed: ActionSummary {
                                action_type: "process".to_string(),
                                target: Some(target_station),
                            },
                            result: ActionResult::FailedPrecondition,
                            detail: Some("no processing recipe for this item".to_string()),
                            outcome_tick: clock.tick,
                        };
                        continue;
                    }
                }
            };

            let yield_amount =
                processed_yield_amount(slot_item.quantity, slot_item.quality, yield_factor);

            // If there is no spare slot, overwrite the input slot so a full raw
            // inventory can still be processed instead of deadlocking the agent.
            if output_slot != target_slot {
                inventory.slots[target_slot] = None;
            }
            inventory.slots[output_slot] = Some(InventorySlot {
                item_type: processed_type,
                quantity: yield_amount,
                quality: slot_item.quality,
            });

            // Energy cost
            energy.current = (energy.current - base_process_cost).max(0.0);

            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "process".to_string(),
                    target: Some(target_station),
                },
                action_executed: ActionSummary {
                    action_type: "process".to_string(),
                    target: Some(target_station),
                },
                result: ActionResult::Success,
                detail: Some(format!(
                    "produced {} units of {:?}",
                    yield_amount, processed_type
                )),
                outcome_tick: clock.tick,
            };
            // Consume the command after one completed process cycle so a
            // single submitted process cannot silently re-fire next tick
            // against the now-empty (or now-processed) input slot. Mirrors
            // apply_gather. Only safe at this completion path: the
            // start-new-process branch below intentionally relies on
            // ActionBuffer persisting across ticks of an OngoingAction.
            action_buffer.0 = Action::Noop;
            continue;
        }

        // No ongoing process; start a new one. Validate preconditions.
        if exhausted.0 {
            // Consume on exhaustion too, matching apply_gather: the reward
            // layer assumes every failure path consumes (#160).
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "process".to_string(),
                    target: Some(target_station),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::Exhausted,
                detail: Some("agent is exhausted".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Find the station: station_id 0 = outpost, others = field stations
        let station_info: Option<(Position2D, u32, bool)> = if target_station == 0 {
            outpost_info.map(|(_, pos, total, op)| (pos, total, op))
        } else {
            field_station_info
                .iter()
                .find(|(sid, _, _, _)| *sid == target_station)
                .map(|(_, pos, total, op)| (*pos, *total, *op))
        };

        let (station_pos, total_slots, operational) = match station_info {
            Some(info) => info,
            None => {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "process".to_string(),
                        target: Some(target_station),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("no processing station found".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }
        };

        // Range check
        let dist = distance(&agent_pos.0, &station_pos);
        if dist > interact_range {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "process".to_string(),
                    target: Some(target_station),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(format!("out of range: {:.1} > {:.1}", dist, interact_range)),
                outcome_tick: clock.tick,
            };
            continue;
        }

        if !operational {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "process".to_string(),
                    target: Some(target_station),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("station not operational".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // #40: gate on the live per-tick tally so slot exhaustion binds, and
        // so agents earlier in this loop count against later ones.
        let occupied = occupied_now.get(&target_station).copied().unwrap_or(0);
        if occupied >= total_slots {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "process".to_string(),
                    target: Some(target_station),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("all processing slots occupied".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Validate input slot
        let slot_contents = inventory.slots.get(target_slot).cloned().flatten();
        match slot_contents {
            Some(item) if item.item_type.is_raw() => {}
            _ => {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "process".to_string(),
                        target: Some(target_station),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("input slot does not contain a raw resource".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }
        }

        // All preconditions met. Start ongoing process. When outpost power is offline,
        // the total duration doubles.
        let effective_duration = if power_status.operational {
            process_duration
        } else {
            process_duration.saturating_mul(POWER_OFFLINE_PROCESS_MULT)
        };
        commands.entity(agent_entity).insert(OngoingAction {
            action: Action::Process {
                input_slot: target_slot,
                station: target_station,
                building_material: want_building_material,
            },
            ticks_remaining: effective_duration,
            target_entity: None,
            started_tick: clock.tick,
        });
        adjust_processing_occupancy(
            target_station,
            1,
            &mut occupied_now,
            &mut outpost,
            &mut field_stations,
        );
        if let Some((kind, started)) = displaced {
            note_interrupted_prior(
                &mut interrupted_prior,
                kind,
                started,
                "redispatch",
                clock.tick,
            );
        }

        *outcome = ActionOutcome {
            action_submitted: ActionSummary {
                action_type: "process".to_string(),
                target: Some(target_station),
            },
            action_executed: ActionSummary {
                action_type: "process".to_string(),
                target: Some(target_station),
            },
            // Started = first tick the multi-tick process is accepted.
            // Subsequent ticks set Pending (line ~3243). OR uses this to
            // emit PROCESS_REWARD exactly once at dispatch time.
            result: ActionResult::Started,
            detail: Some(format!("started, ticks_remaining={}", effective_duration)),
            outcome_tick: clock.tick,
        };
    }
}

// -- Deposit system --

#[allow(clippy::type_complexity)]
pub fn apply_deposit(
    params: Res<GameParamsRes>,
    clock: Res<SimClock>,
    mut tracker: ResMut<ThroughputTracker>,
    mut agents: Query<
        (
            &AgentId,
            &Position,
            Option<&AgentLocation>,
            &Exhausted,
            &mut ActionBuffer,
            &mut ActionOutcome,
            &mut Inventory,
            Option<&OngoingAction>,
        ),
        (With<AgentId>, Without<Outpost>),
    >,
    mut outpost: Query<
        (
            &Position,
            &mut ThermalRegulator,
            &mut PowerGenerator,
            &mut Biofilter,
            Option<&mut ExtractionDepot>,
        ),
        (With<Outpost>, Without<AgentId>),
    >,
) {
    let interact_range = params.0.interact_range;

    // Get outpost data
    let outpost_data = outpost.iter_mut().next();
    if outpost_data.is_none() {
        return;
    }
    let (outpost_pos, mut thermal, mut power, mut biofilter, mut depot) = outpost_data.unwrap();
    let outpost_pos = outpost_pos.0;

    for (
        _agent_id,
        agent_pos,
        location,
        _exhausted,
        mut action_buffer,
        mut outcome,
        mut inventory,
        ongoing,
    ) in agents.iter_mut()
    {
        let (target_id, slot_idx) = match &action_buffer.0 {
            Action::Deposit { target, slot } => (*target, *slot),
            _ => continue,
        };

        // Precondition: agent must be in a zone to deposit.
        if location.and_then(|l| l.route()).is_some() {
            // Consume the command on failure so it cannot silently re-fire
            // next tick. Mirrors apply_gather (#160). Applied at every
            // FailedPrecondition site in this system.
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "deposit".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "deposit".to_string(),
                    target: Some(target_id),
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("agent is on a route; must be in a zone to deposit".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // If agent has an ongoing multi-tick action, don't process deposit
        if ongoing.is_some() {
            continue;
        }

        // Range check to outpost
        let dist = distance(&agent_pos.0, &outpost_pos);
        if dist > interact_range {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "deposit".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(format!("out of range: {:.1} > {:.1}", dist, interact_range)),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Validate slot
        let slot_contents = inventory.slots.get(slot_idx).cloned().flatten();
        let item = match slot_contents {
            Some(item) => item,
            None => {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "deposit".to_string(),
                        target: Some(target_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("slot is empty".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }
        };

        // Route deposit based on target_id: 0 = outpost subsystem buffers, 1 = extraction depot
        let deposited = if target_id == 0 {
            // Deposit to outpost subsystem buffers
            match item.item_type {
                ItemType::HeatCell => {
                    let amount = item.quantity as f32;
                    thermal.buffer = (thermal.buffer + amount).min(thermal.buffer_max);
                    true
                }
                ItemType::FuelRod => {
                    if power.health <= 0.0 {
                        false
                    } else {
                        let amount = item.quantity as f32;
                        power.buffer = (power.buffer + amount).min(power.buffer_max);
                        true
                    }
                }
                ItemType::FilterCompound => {
                    let amount = item.quantity as f32;
                    biofilter.buffer = (biofilter.buffer + amount).min(biofilter.buffer_max);
                    true
                }
                _ => false,
            }
        } else if target_id == 1 {
            // Deposit to extraction depot
            if let Some(ref mut depot) = depot {
                match item.item_type {
                    ItemType::HeatCell => {
                        depot.heat_cells += item.quantity;
                        true
                    }
                    ItemType::FuelRod => {
                        depot.fuel_rods += item.quantity;
                        true
                    }
                    ItemType::FilterCompound => {
                        depot.filter_compound += item.quantity;
                        true
                    }
                    _ => false,
                }
            } else {
                false
            }
        } else {
            false
        };

        if deposited {
            inventory.slots[slot_idx] = None;
            // Throughput accounting: only outpost-buffer deposits (target=0)
            // count toward delivery throughput. Done here, atomically with
            // the success outcome, so the next-tick clear of ActionBuffer
            // doesn't hide the delivery from update_throughput_tracker.
            if target_id == 0 {
                tracker.recent_deliveries.push_back((clock.tick, 1.0));
                tracker.total_lifetime_deliveries += 1.0;
            }
            // Consume the command after one completed deposit so a single
            // submitted deposit cannot silently re-fire next tick against
            // the now-empty slot (which would write a stale 'slot is empty'
            // failed_precondition outcome). Mirrors apply_gather.
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "deposit".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "deposit".to_string(),
                    target: Some(target_id),
                },
                result: ActionResult::Success,
                detail: Some(format!("deposited {} {:?}", item.quantity, item.item_type)),
                outcome_tick: clock.tick,
            };
        } else {
            let detail =
                if target_id == 0 && item.item_type == ItemType::FuelRod && power.health <= 0.0 {
                    "power subsystem permanently collapsed".to_string()
                } else {
                    "target does not accept this item type".to_string()
                };
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "deposit".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(detail),
                outcome_tick: clock.tick,
            };
        }
    }
}

// -- Base tick system --

#[allow(clippy::type_complexity)]
pub fn tick_base(
    clock: Res<SimClock>,
    params: Res<GameParamsRes>,
    zones: Query<(&ZoneId, &ThawState, &BiosphereActivity), With<ZoneBounds>>,
    mut power_status: ResMut<PowerStatus>,
    mut event_log: ResMut<EventLog>,
    mut outpost: Query<
        (
            &CurrentZone,
            &mut ThermalRegulator,
            &mut PowerGenerator,
            &mut Biofilter,
            &mut ProcessingStation,
            &mut Integrity,
            &mut ContaminationLevel,
        ),
        With<Outpost>,
    >,
) {
    let _ = &clock; // clock kept in signature for consistency
    let tc = params.0.tick_compression;

    // Compute global thaw progress for drain scaling
    let zone_count = zones.iter().count() as f32;
    let thaw_progress = if zone_count > 0.0 {
        zones.iter().map(|(_, t, _)| t.level).sum::<f32>() / zone_count
    } else {
        0.0
    };

    let drain_multiplier = 1.0 + thaw_progress * 0.5;

    // Build zone biosphere activity lookup
    let zone_bio: std::collections::HashMap<u32, f32> =
        zones.iter().map(|(id, _, bio)| (id.0, bio.level)).collect();

    for (
        outpost_zone,
        mut thermal,
        mut power,
        mut biofilter,
        mut station,
        mut integrity,
        mut contamination,
    ) in outpost.iter_mut()
    {
        // Drain subsystem buffers; detect transitions to 0 for events
        let thermal_was_ok = thermal.buffer > 0.0;
        let power_was_ok = power.buffer > 0.0;
        let biofilter_was_ok = biofilter.buffer > 0.0;

        thermal.buffer = (thermal.buffer - thermal.drain_rate * drain_multiplier).max(0.0);
        power.buffer = (power.buffer - power.drain_rate * drain_multiplier).max(0.0);
        biofilter.buffer = (biofilter.buffer - biofilter.drain_rate * drain_multiplier).max(0.0);

        if thermal_was_ok && thermal.buffer <= 0.0 {
            event_log.events.push(SimEvent {
                event_type: "subsystem_failed".to_string(),
                zone: Some(outpost_zone.0.0),
                detail: "thermal buffer depleted".to_string(),
            });
        }
        if power_was_ok && power.buffer <= 0.0 {
            event_log.events.push(SimEvent {
                event_type: "subsystem_failed".to_string(),
                zone: Some(outpost_zone.0.0),
                detail: "power buffer depleted".to_string(),
            });
        }
        if biofilter_was_ok && biofilter.buffer <= 0.0 {
            event_log.events.push(SimEvent {
                event_type: "subsystem_failed".to_string(),
                zone: Some(outpost_zone.0.0),
                detail: "biofilter buffer depleted".to_string(),
            });
        }

        // If buffer hits 0, subsystem health decreases slowly for all three subsystems.
        if thermal.buffer <= 0.0 {
            thermal.health = (thermal.health - SUBSYSTEM_HEALTH_DEGRADE_RATE * tc).max(0.0);
        }
        if power.buffer <= 0.0 {
            power.health = (power.health - SUBSYSTEM_HEALTH_DEGRADE_RATE * tc).max(0.0);
        }
        if biofilter.buffer <= 0.0 {
            biofilter.health = (biofilter.health - SUBSYSTEM_HEALTH_DEGRADE_RATE * tc).max(0.0);
        }

        // Power failure no longer hard-locks processing; the outpost can still process
        // non-power supplies while the episode winds down toward other loss conditions.
        let power_ok = power.health > 0.0 && power.buffer > 0.0;
        station.operational = true;

        // Fix 8: Update PowerStatus resource
        if power_ok {
            power_status.operational = true;
            power_status.comm_range_factor = 1.0;
            power_status.perception_factor = 1.0;
        } else {
            power_status.operational = false;
            power_status.comm_range_factor = 0.5;
            power_status.perception_factor = 0.75;
        }

        // Fix 9: Update ContaminationLevel on biofilter failure
        let biofilter_ok = biofilter.health > 0.0 && biofilter.buffer > 0.0;
        let zone_bio_activity = zone_bio.get(&outpost_zone.0.0).copied().unwrap_or(0.0);
        if !biofilter_ok {
            contamination.0 += zone_bio_activity * CONTAMINATION_ACCUMULATE_RATE * tc;
        } else {
            // Scrub contamination when biofilter is operational
            contamination.0 = (contamination.0 - CONTAMINATION_SCRUB_RATE * tc).max(0.0);
        }

        // Integrity is stable when all subsystems are healthy. Each additional offline
        // subsystem accelerates drain quadratically in the count of offline subsystems.
        let thermal_ok = thermal.health > 0.0 && thermal.buffer > 0.0;
        let n_offline = (!thermal_ok as u32) + (!power_ok as u32) + (!biofilter_ok as u32);
        let mut integrity_drain = BASE_INTEGRITY_DRAIN * tc
            + OFFLINE_INTEGRITY_DRAIN_UNIT * tc * (n_offline * n_offline) as f32;

        if !thermal_ok {
            integrity_drain += COLD_DAMAGE_RATE * tc;
        }
        if !biofilter_ok {
            integrity_drain += contamination.0 * CONTAMINATION_INTEGRITY_RATE * tc;
        }

        integrity.0 = (integrity.0 - integrity_drain).max(0.0);
    }
}

// -- Fauna system --

/// Fauna contact range in world units.
const FAUNA_CONTACT_RANGE: f32 = 5.0;
/// Grazers lose interest after this many ticks without contact.
const GRAZER_INTEREST_TIMEOUT: u64 = 60;
/// Stalkers retreat when this many agents are within this radius.
const STALKER_RETREAT_AGENT_COUNT: usize = 2;
const STALKER_RETREAT_RADIUS: f32 = 30.0;
/// Leviathans spawn at most this many per episode.
const MAX_LEVIATHANS_PER_EPISODE: usize = 2;

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn tick_fauna(
    mut commands: Commands,
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    params: Res<GameParamsRes>,
    mut rng: ResMut<SimRng>,
    mut next_id: ResMut<NextEntityId>,
    mut event_log: ResMut<EventLog>,
    mut leviathan_tracker: ResMut<LeviathanRepelTracker>,
    zones: Query<
        (
            &ZoneId,
            &Position,
            &ZoneBounds,
            &BiosphereActivity,
            &HarvestNoise,
        ),
        (With<ZoneBounds>, Without<AgentId>, Without<FaunaId>),
    >,
    mut fauna: Query<
        (
            Entity,
            &FaunaId,
            &mut Position,
            &mut Velocity,
            &CurrentZone,
            &FaunaType,
            &mut FaunaBehavior,
            &FaunaStats,
            &mut FaunaTarget,
            &FaunaHomeZone,
            &mut InterestTimer,
        ),
        (With<FaunaId>, Without<AgentId>, Without<ZoneBounds>),
    >,
    mut agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            &CurrentZone,
            &mut Energy,
            &ActionBuffer,
            &StationaryTicks,
            &PerceptionRange,
            &mut BiosphereExposure,
        ),
        (With<AgentId>, Without<FaunaId>, Without<ZoneBounds>),
    >,
    agent_locations: Query<(Entity, &AgentLocation), With<AgentId>>,
    mut structures: Query<
        (&StructureId, &Position, &CurrentZone, &mut Structure),
        (
            With<StructureId>,
            Without<AgentId>,
            Without<FaunaId>,
            Without<ZoneBounds>,
        ),
    >,
) {
    use rand::Rng;

    let fauna_cfg = &config.0.fauna;
    let base_speed = params.0.movement_speed;

    // Build zone lookup (BTreeMap for deterministic iteration with RNG).
    // Under point zones all fauna share a global `territory_radius` instead
    // of a per-zone radius.
    let territory_radius = fauna_cfg.territory_radius;
    let zone_map: std::collections::BTreeMap<u32, (Position2D, f32, f32, f32)> = zones
        .iter()
        .map(|(id, pos, _bounds, bio, noise)| {
            (id.0, (pos.0, territory_radius, bio.level, noise.level))
        })
        .collect();

    // Count existing leviathans
    let mut leviathan_count: usize = 0;
    for (_, _, _, _, _, ft, _, _, _, _, _) in fauna.iter() {
        if *ft == FaunaType::Leviathan {
            leviathan_count += 1;
        }
    }

    // Collect agent positions and stationary data for behavior AI
    let agent_data: Vec<(Entity, u32, Position2D, u32, u64, f32)> = agents
        .iter()
        .map(
            |(e, aid, pos, zone, energy, _action, stationary, _perc, _exposure)| {
                (e, aid.0, pos.0, zone.0.0, stationary.0, energy.current)
            },
        )
        .collect();

    // Agents in transit are not inside any zone. The leviathan area effects
    // below are scoped to "agents in the zone" (docs/rulebook.md), so they
    // must skip an agent that has stepped onto a route even though its
    // CurrentZone still names the zone it left (see occupied_zone).
    let agents_on_route: std::collections::HashSet<Entity> = agent_locations
        .iter()
        .filter(|(_, location)| location.route().is_some())
        .map(|(entity, _)| entity)
        .collect();

    // -- Fauna spawning --
    for (zone_id, zone_info) in &zone_map {
        let (_zone_pos, zone_radius, bio_activity, noise_level) = *zone_info;

        // Grazer spawning: noise exceeds threshold
        if noise_level > fauna_cfg.grazer_noise_threshold && bio_activity > 0.1 {
            // Only spawn if no grazers already in this zone
            let has_grazers = fauna.iter().any(|(_, _, _, _, cz, ft, _, _, _, _, _)| {
                cz.0.0 == *zone_id && *ft == FaunaType::Grazer
            });
            if !has_grazers {
                let activity_scale = bio_activity.clamp(0.0, 1.0);
                let min = fauna_cfg.grazer_pack_size_min;
                let max = fauna_cfg.grazer_pack_size_max;
                let range = max - min + 1;
                let scaled_max = min + ((range as f32 * activity_scale) as u32).min(range);
                let pack_size = rng.0.random_range(min..=scaled_max);

                for _ in 0..pack_size {
                    let fid = next_id.allocate();
                    let angle: f32 = rng.0.random_range(0.0..std::f32::consts::TAU);
                    let dist: f32 = rng.0.random_range(0.0..zone_radius * 0.8);
                    let spawn_pos = Position2D {
                        x: _zone_pos.x + angle.cos() * dist,
                        y: _zone_pos.y + angle.sin() * dist,
                    };

                    commands.spawn(crate::ecs::bundles::FaunaBundle {
                        fauna_id: FaunaId(fid),
                        position: Position(spawn_pos),
                        velocity: Velocity(Position2D::default()),
                        current_zone: CurrentZone(ZoneId(*zone_id)),
                        fauna_type: FaunaType::Grazer,
                        behavior: FaunaBehavior::Patrolling,
                        stats: FaunaStats {
                            speed_multiplier: 0.5,
                            damage: 5.0,
                            perception_range: 50.0,
                        },
                        target: FaunaTarget(None),
                        home_zone: FaunaHomeZone(ZoneId(*zone_id)),
                        interest_timer: InterestTimer(GRAZER_INTEREST_TIMEOUT),
                    });
                }
                event_log.events.push(SimEvent {
                    event_type: "fauna_spawned".to_string(),
                    zone: Some(*zone_id),
                    detail: format!("grazer pack of {} spawned", pack_size),
                });
            }
        }

        // Stalker spawning: biosphere threshold plus a stationary agent in the zone
        if bio_activity > fauna_cfg.stalker_biosphere_threshold {
            let has_stationary_agent =
                agent_data
                    .iter()
                    .any(|(_, _, _, agent_zone, stationary_ticks, _)| {
                        *agent_zone == *zone_id
                            && *stationary_ticks >= fauna_cfg.stalker_stationary_threshold
                    });
            let has_stalker = fauna.iter().any(|(_, _, _, _, cz, ft, _, _, _, _, _)| {
                cz.0.0 == *zone_id && *ft == FaunaType::Stalker
            });
            if has_stationary_agent && !has_stalker {
                let spawn_chance = (bio_activity - fauna_cfg.stalker_biosphere_threshold) * 0.01;
                if rng.0.random::<f32>() < spawn_chance {
                    let fid = next_id.allocate();
                    let angle: f32 = rng.0.random_range(0.0..std::f32::consts::TAU);
                    let dist: f32 = rng.0.random_range(0.0..zone_radius * 0.8);
                    let spawn_pos = Position2D {
                        x: _zone_pos.x + angle.cos() * dist,
                        y: _zone_pos.y + angle.sin() * dist,
                    };

                    commands.spawn(crate::ecs::bundles::FaunaBundle {
                        fauna_id: FaunaId(fid),
                        position: Position(spawn_pos),
                        velocity: Velocity(Position2D::default()),
                        current_zone: CurrentZone(ZoneId(*zone_id)),
                        fauna_type: FaunaType::Stalker,
                        behavior: FaunaBehavior::Lurking,
                        stats: FaunaStats {
                            speed_multiplier: fauna_cfg.stalker_speed_multiplier,
                            damage: 25.0,
                            perception_range: 80.0,
                        },
                        target: FaunaTarget(None),
                        home_zone: FaunaHomeZone(ZoneId(*zone_id)),
                        interest_timer: InterestTimer(0),
                    });
                    event_log.events.push(SimEvent {
                        event_type: "fauna_spawned".to_string(),
                        zone: Some(*zone_id),
                        detail: "stalker spawned".to_string(),
                    });
                }
            }
        }

        // Leviathan spawning: BiosphereActivity > threshold, very rare
        if bio_activity > fauna_cfg.leviathan_biosphere_threshold
            && leviathan_count < MAX_LEVIATHANS_PER_EPISODE
        {
            let has_leviathan = fauna.iter().any(|(_, _, _, _, cz, ft, _, _, _, _, _)| {
                cz.0.0 == *zone_id && *ft == FaunaType::Leviathan
            });
            if !has_leviathan && rng.0.random::<f32>() < fauna_cfg.leviathan_spawn_chance_per_tick {
                let fid = next_id.allocate();
                let mut entity_cmd = commands.spawn(crate::ecs::bundles::FaunaBundle {
                    fauna_id: FaunaId(fid),
                    position: Position(_zone_pos),
                    velocity: Velocity(Position2D::default()),
                    current_zone: CurrentZone(ZoneId(*zone_id)),
                    fauna_type: FaunaType::Leviathan,
                    behavior: FaunaBehavior::Patrolling,
                    stats: FaunaStats {
                        speed_multiplier: 0.0,
                        damage: 10.0,
                        perception_range: 0.0,
                    },
                    target: FaunaTarget(None),
                    home_zone: FaunaHomeZone(ZoneId(*zone_id)),
                    interest_timer: InterestTimer(fauna_cfg.leviathan_departure_ticks),
                });
                entity_cmd.insert(RepelAccumulator {
                    contributors: Vec::new(),
                    threshold: fauna_cfg.repel_threshold,
                    window: fauna_cfg.repel_window,
                });
                leviathan_count += 1;
                // Always update spawn_tick so the RepelLeviathan criterion
                // measures elapsed time from the most recent spawn.
                leviathan_tracker.spawn_tick = Some(clock.tick);
                event_log.events.push(SimEvent {
                    event_type: "fauna_spawned".to_string(),
                    zone: Some(*zone_id),
                    detail: "leviathan spawned".to_string(),
                });
            }
        }
    }

    // -- Fauna behavior and movement --
    for (
        fauna_entity,
        _fauna_id,
        mut fpos,
        mut fvel,
        fzone,
        ftype,
        mut fbehavior,
        fstats,
        mut ftarget,
        fhome,
        mut ftimer,
    ) in fauna.iter_mut()
    {
        let fauna_speed = base_speed * fstats.speed_multiplier;

        match *ftype {
            FaunaType::Grazer => {
                // Find nearest agent in zone within perception range
                let nearest_agent = agent_data
                    .iter()
                    .filter(|(_, _, apos, azone, _, _)| {
                        *azone == fzone.0.0 && distance(&fpos.0, apos) <= fstats.perception_range
                    })
                    .min_by(|(_, _, pa, _, _, _), (_, _, pb, _, _, _)| {
                        let da = distance(&fpos.0, pa);
                        let db = distance(&fpos.0, pb);
                        da.partial_cmp(&db).unwrap_or(std::cmp::Ordering::Equal)
                    });

                match *fbehavior {
                    FaunaBehavior::Patrolling => {
                        if let Some((agent_entity, _, _apos, _, _, _)) = nearest_agent {
                            *fbehavior = FaunaBehavior::Alert;
                            ftarget.0 = Some(*agent_entity);
                            ftimer.0 = GRAZER_INTEREST_TIMEOUT;
                        } else {
                            // Wander randomly in home zone
                            if let Some((zone_pos, zone_radius, _, _)) = zone_map.get(&fhome.0.0) {
                                let angle: f32 = rng.0.random_range(0.0..std::f32::consts::TAU);
                                let wander_dist = fauna_speed;
                                let new_x = fpos.0.x + angle.cos() * wander_dist;
                                let new_y = fpos.0.y + angle.sin() * wander_dist;
                                // Clamp to zone
                                let dx = new_x - zone_pos.x;
                                let dy = new_y - zone_pos.y;
                                let d = (dx * dx + dy * dy).sqrt();
                                if d <= zone_radius * 0.9 {
                                    fvel.0 = Position2D {
                                        x: angle.cos() * fauna_speed,
                                        y: angle.sin() * fauna_speed,
                                    };
                                    fpos.0.x = new_x;
                                    fpos.0.y = new_y;
                                }
                            }
                        }
                    }
                    FaunaBehavior::Alert | FaunaBehavior::Hunting => {
                        if let Some((agent_entity, _, apos, _, _, _)) = nearest_agent {
                            ftarget.0 = Some(*agent_entity);
                            ftimer.0 = GRAZER_INTEREST_TIMEOUT;

                            // Move toward target
                            let dx = apos.x - fpos.0.x;
                            let dy = apos.y - fpos.0.y;
                            let d = (dx * dx + dy * dy).sqrt();
                            if d > FAUNA_CONTACT_RANGE {
                                let move_dist = fauna_speed.min(d);
                                let nx = dx / d;
                                let ny = dy / d;
                                fpos.0.x += nx * move_dist;
                                fpos.0.y += ny * move_dist;
                                fvel.0 = Position2D {
                                    x: nx * fauna_speed,
                                    y: ny * fauna_speed,
                                };
                                *fbehavior = FaunaBehavior::Hunting;
                            } else {
                                *fbehavior = FaunaBehavior::Attacking;
                                fvel.0 = Position2D::default();
                            }
                        } else {
                            // Lose interest countdown
                            if ftimer.0 > 0 {
                                ftimer.0 -= 1;
                            } else {
                                *fbehavior = FaunaBehavior::Patrolling;
                                ftarget.0 = None;
                            }
                        }
                    }
                    FaunaBehavior::Attacking => {
                        // Check if target still in range
                        if let Some((_, _, apos, _, _, _)) = nearest_agent {
                            if distance(&fpos.0, apos) > FAUNA_CONTACT_RANGE * 2.0 {
                                *fbehavior = FaunaBehavior::Hunting;
                            }
                            // Damage is applied below
                        } else {
                            if ftimer.0 > 0 {
                                ftimer.0 -= 1;
                            } else {
                                *fbehavior = FaunaBehavior::Patrolling;
                                ftarget.0 = None;
                            }
                        }
                    }
                    _ => {}
                }
            }
            FaunaType::Stalker => {
                // Find stationary agents in zone
                // Fix 15: Use StationaryTicks (position-based) instead of ActionTimestamp
                let stationary_agents: Vec<&(Entity, u32, Position2D, u32, u64, f32)> = agent_data
                    .iter()
                    .filter(|(_, _, apos, azone, stationary_ticks, _)| {
                        *azone == fzone.0.0
                            && distance(&fpos.0, apos) <= fstats.perception_range
                            && *stationary_ticks >= fauna_cfg.stalker_stationary_threshold
                    })
                    .collect();

                let agents_nearby: usize = agent_data
                    .iter()
                    .filter(|(_, _, apos, azone, _, _)| {
                        *azone == fzone.0.0 && distance(&fpos.0, apos) <= STALKER_RETREAT_RADIUS
                    })
                    .count();

                match *fbehavior {
                    FaunaBehavior::Lurking => {
                        if let Some((agent_entity, _, apos, _, _, _)) = stationary_agents.first() {
                            ftarget.0 = Some(*agent_entity);
                            ftimer.0 = fauna_cfg.stalker_pursuit_grace_ticks;
                            *fbehavior = FaunaBehavior::Hunting;
                            // Move toward target
                            let dx = apos.x - fpos.0.x;
                            let dy = apos.y - fpos.0.y;
                            let d = (dx * dx + dy * dy).sqrt();
                            if d > FAUNA_CONTACT_RANGE {
                                let move_dist = fauna_speed.min(d);
                                let nx = dx / d;
                                let ny = dy / d;
                                fpos.0.x += nx * move_dist;
                                fpos.0.y += ny * move_dist;
                                fvel.0 = Position2D {
                                    x: nx * fauna_speed,
                                    y: ny * fauna_speed,
                                };
                            }
                        }
                    }
                    FaunaBehavior::Hunting => {
                        if agents_nearby >= STALKER_RETREAT_AGENT_COUNT {
                            *fbehavior = FaunaBehavior::Retreating;
                            ftarget.0 = None;
                        } else if let Some(target_entity) = ftarget.0 {
                            // Find target position
                            if let Some((_, _, apos, _, stationary_ticks, _)) = agent_data
                                .iter()
                                .find(|(e, _, _, _, _, _)| *e == target_entity)
                            {
                                let target_is_stationary =
                                    *stationary_ticks >= fauna_cfg.stalker_stationary_threshold;
                                if target_is_stationary {
                                    ftimer.0 = fauna_cfg.stalker_pursuit_grace_ticks;
                                } else if ftimer.0 > 0 {
                                    ftimer.0 -= 1;
                                } else {
                                    *fbehavior = FaunaBehavior::Retreating;
                                    ftarget.0 = None;
                                    fvel.0 = Position2D::default();
                                    continue;
                                }

                                let dx = apos.x - fpos.0.x;
                                let dy = apos.y - fpos.0.y;
                                let d = (dx * dx + dy * dy).sqrt();
                                if d <= FAUNA_CONTACT_RANGE {
                                    *fbehavior = FaunaBehavior::Attacking;
                                    fvel.0 = Position2D::default();
                                } else {
                                    let move_dist = fauna_speed.min(d);
                                    let nx = dx / d;
                                    let ny = dy / d;
                                    fpos.0.x += nx * move_dist;
                                    fpos.0.y += ny * move_dist;
                                    fvel.0 = Position2D {
                                        x: nx * fauna_speed,
                                        y: ny * fauna_speed,
                                    };
                                }
                            } else {
                                // Target gone, retreat
                                *fbehavior = FaunaBehavior::Retreating;
                                ftarget.0 = None;
                            }
                        } else {
                            *fbehavior = FaunaBehavior::Lurking;
                        }
                    }
                    FaunaBehavior::Attacking => {
                        if agents_nearby >= STALKER_RETREAT_AGENT_COUNT {
                            *fbehavior = FaunaBehavior::Retreating;
                            ftarget.0 = None;
                        }
                        // Damage applied below. After strike, retreat.
                        // (Stalkers strike once then retreat)
                        if *fbehavior == FaunaBehavior::Attacking {
                            // Will apply damage below, then transition to retreating
                        }
                    }
                    FaunaBehavior::Retreating => {
                        // Move away from agents, back toward zone center
                        if let Some((zone_pos, _, _, _)) = zone_map.get(&fhome.0.0) {
                            let dx = zone_pos.x - fpos.0.x;
                            let dy = zone_pos.y - fpos.0.y;
                            let d = (dx * dx + dy * dy).sqrt();
                            if d > 5.0 {
                                let move_dist = fauna_speed.min(d);
                                let nx = dx / d;
                                let ny = dy / d;
                                fpos.0.x += nx * move_dist;
                                fpos.0.y += ny * move_dist;
                                fvel.0 = Position2D {
                                    x: nx * fauna_speed,
                                    y: ny * fauna_speed,
                                };
                            } else {
                                *fbehavior = FaunaBehavior::Lurking;
                                fvel.0 = Position2D::default();
                            }
                        } else {
                            *fbehavior = FaunaBehavior::Lurking;
                            fvel.0 = Position2D::default();
                        }
                    }
                    _ => {}
                }
            }
            FaunaType::Leviathan => {
                // Departure countdown
                if ftimer.0 > 0 {
                    ftimer.0 -= 1;
                } else {
                    // Depart
                    commands.entity(fauna_entity).despawn();
                    continue;
                }
                // Leviathans don't move; damage is passive area effect applied below
            }
        }
    }

    // -- Fauna damage --
    // Re-query fauna after behavior updates (can't borrow both mutably).
    // Instead, collect fauna damage data from the fauna query above.
    // We need to iterate fauna again for damage. Since we already have the mutable
    // borrow, collect damage events into a vec and apply after.
    let mut damage_events: Vec<(Entity, f32)> = Vec::new();
    let mut stalker_post_attack: Vec<Entity> = Vec::new();

    for (
        fauna_entity,
        _fauna_id,
        fpos,
        _fvel,
        fzone,
        ftype,
        fbehavior,
        fstats,
        _ftarget,
        _fhome,
        _ftimer,
    ) in fauna.iter()
    {
        match *ftype {
            FaunaType::Grazer => {
                if *fbehavior == FaunaBehavior::Attacking {
                    // Damage all agents in contact range
                    for (agent_entity, _, apos, _, energy, _, _, _, _) in agents.iter() {
                        if distance(&fpos.0, &apos.0) <= FAUNA_CONTACT_RANGE {
                            // 5% of max energy
                            damage_events.push((agent_entity, energy.max * fstats.damage / 100.0));
                        }
                    }
                }
            }
            FaunaType::Stalker => {
                if *fbehavior == FaunaBehavior::Attacking {
                    // Damage target agent in contact range
                    for (agent_entity, _, apos, _, energy, _, _, _, _) in agents.iter() {
                        if distance(&fpos.0, &apos.0) <= FAUNA_CONTACT_RANGE {
                            damage_events.push((agent_entity, energy.max * fstats.damage / 100.0));
                        }
                    }
                    // After striking, retreat
                    stalker_post_attack.push(fauna_entity);
                }
            }
            FaunaType::Leviathan => {
                // Fix 13: Percentage-based passive area damage to ALL agents in the zone
                for (agent_entity, _, _, azone, energy, _, _, _, _) in agents.iter() {
                    if azone.0.0 == fzone.0.0 && !agents_on_route.contains(&agent_entity) {
                        // 10% of max energy per tick
                        damage_events.push((
                            agent_entity,
                            energy.max * LEVIATHAN_DAMAGE_FRACTION * params.0.tick_compression,
                        ));
                    }
                }
            }
        }
    }

    // Apply damage events
    for (agent_entity, damage) in &damage_events {
        if let Ok((_, _, _, _, mut energy, _, _, _, _)) = agents.get_mut(*agent_entity) {
            energy.current = (energy.current - damage).max(0.0);
        }
    }

    // Structure damage from fauna contact
    // Grazers: 1.0 damage, Stalkers: 5.0 damage when in contact range
    for (
        _fauna_entity,
        _fauna_id,
        fpos,
        _fvel,
        _fzone,
        ftype,
        _fbehavior,
        _fstats,
        _ftarget,
        _fhome,
        _ftimer,
    ) in fauna.iter()
    {
        let struct_damage = match *ftype {
            FaunaType::Grazer => GRAZER_STRUCT_DAMAGE,
            FaunaType::Stalker => STALKER_STRUCT_DAMAGE,
            FaunaType::Leviathan => 0.0, // Leviathans don't damage structures directly
        };
        if struct_damage <= 0.0 {
            continue;
        }
        for (_, spos, _, mut structure) in structures.iter_mut() {
            if distance(&fpos.0, &spos.0) <= FAUNA_CONTACT_RANGE {
                structure.health = (structure.health - struct_damage).max(0.0);
                if structure.health <= 0.0 {
                    structure.operational = false;
                }
            }
        }
    }

    // Fix 14: Leviathan 2x corruption exposure boost
    // Collect exposure events, then apply
    let mut exposure_events: Vec<(Entity, f32)> = Vec::new();
    for (
        _fauna_entity,
        _fauna_id,
        _fpos,
        _fvel,
        fzone,
        ftype,
        _fbehavior,
        _fstats,
        _ftarget,
        _fhome,
        _ftimer,
    ) in fauna.iter()
    {
        if *ftype != FaunaType::Leviathan {
            continue;
        }
        let zone_bio_activity = zone_map
            .get(&fzone.0.0)
            .map(|(_, _, bio, _)| *bio)
            .unwrap_or(0.0);
        let extra = zone_bio_activity * config.0.corruption.base_rate;
        for &(agent_entity, _, _, agent_zone, _, _) in &agent_data {
            if agent_zone == fzone.0.0 && !agents_on_route.contains(&agent_entity) {
                exposure_events.push((agent_entity, extra));
            }
        }
    }
    for (agent_entity, extra_exposure) in &exposure_events {
        if let Ok((_, _, _, _, _, _, _, _, mut exposure)) = agents.get_mut(*agent_entity) {
            exposure.level += extra_exposure;
        }
    }

    // Transition stalkers to retreating after attack
    for fauna_entity in stalker_post_attack {
        if let Ok((_, _, _, _, _, _, mut fbehavior, _, mut ftarget, _, _)) =
            fauna.get_mut(fauna_entity)
        {
            *fbehavior = FaunaBehavior::Retreating;
            ftarget.0 = None;
        }
    }
}

// -- Repel system --

#[allow(clippy::type_complexity)]
pub fn apply_repel(
    mut commands: Commands,
    clock: Res<SimClock>,
    params: Res<GameParamsRes>,
    config: Res<EpisodeConfigRes>,
    mut leviathan_tracker: ResMut<LeviathanRepelTracker>,
    mut agents: Query<
        (
            Entity,
            &AgentId,
            &CurrentZone,
            Option<&AgentLocation>,
            &mut Energy,
            &Exhausted,
            &mut ActionBuffer,
            &mut ActionOutcome,
            Option<&mut OngoingAction>,
            Option<&mut InterruptedPrior>,
        ),
        (With<AgentId>, Without<FaunaId>),
    >,
    mut fauna: Query<
        (
            Entity,
            &FaunaId,
            &CurrentZone,
            &FaunaType,
            &mut RepelAccumulator,
        ),
        (With<FaunaId>, Without<AgentId>),
    >,
) {
    let repel_duration = params.0.repel_duration;
    let base_repel_cost = params.0.base_repel_cost;
    let _fauna_cfg = &config.0.fauna;

    for (
        agent_entity,
        agent_id,
        agent_zone,
        agent_location,
        mut energy,
        exhausted,
        mut action_buffer,
        mut outcome,
        ongoing_opt,
        mut interrupted_prior,
    ) in agents.iter_mut()
    {
        let target_zone = match &action_buffer.0 {
            Action::Repel { zone } => *zone,
            _ => {
                // If agent has an ongoing repel but switched actions, cancel it
                if let Some(ongoing) = ongoing_opt
                    && matches!(ongoing.action, Action::Repel { .. })
                {
                    commands.entity(agent_entity).remove::<OngoingAction>();
                    note_interrupted_prior(
                        &mut interrupted_prior,
                        "repel",
                        ongoing.started_tick,
                        "redispatch",
                        clock.tick,
                    );
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: action_buffer.0.action_type_str().to_string(),
                            target: None,
                        },
                        action_executed: ActionSummary {
                            action_type: "repel".to_string(),
                            target: None,
                        },
                        result: ActionResult::Interrupted,
                        detail: Some("action changed".to_string()),
                        outcome_tick: clock.tick,
                    };
                }
                continue;
            }
        };

        // In-flight action of a different kind that a successful fresh
        // repel start would displace (#182).
        let displaced = displaced_ongoing_info(&ongoing_opt, |a| matches!(a, Action::Repel { .. }));

        // Check if we have an ongoing repel
        if let Some(mut ongoing) = ongoing_opt
            && let Action::Repel { zone: ongoing_zone } = &ongoing.action
        {
            if *ongoing_zone != target_zone {
                commands.entity(agent_entity).remove::<OngoingAction>();
                note_interrupted_prior(
                    &mut interrupted_prior,
                    "repel",
                    ongoing.started_tick,
                    "redispatch",
                    clock.tick,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "repel".to_string(),
                        target: Some(target_zone as u64),
                    },
                    action_executed: ActionSummary {
                        action_type: "repel".to_string(),
                        target: Some(*ongoing_zone as u64),
                    },
                    result: ActionResult::Interrupted,
                    detail: Some("target changed".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Tick down
            if ongoing.ticks_remaining > 1 {
                ongoing.ticks_remaining -= 1;

                // Energy cost per tick
                let tick_cost = base_repel_cost;
                energy.current = (energy.current - tick_cost).max(0.0);

                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "repel".to_string(),
                        target: Some(target_zone as u64),
                    },
                    action_executed: ActionSummary {
                        action_type: "repel".to_string(),
                        target: Some(target_zone as u64),
                    },
                    result: ActionResult::Pending,
                    detail: Some(format!("ticks_remaining={}", ongoing.ticks_remaining)),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Completion
            commands.entity(agent_entity).remove::<OngoingAction>();

            // Add repel contribution to the leviathan in this zone
            let mut repelled = false;
            for (leviathan_entity, _lev_id, lev_zone, lev_type, mut accumulator) in fauna.iter_mut()
            {
                if *lev_type != FaunaType::Leviathan || lev_zone.0.0 != target_zone {
                    continue;
                }

                // Prune expired contributions
                let window = accumulator.window;
                accumulator
                    .contributors
                    .retain(|(_, tick)| clock.tick.saturating_sub(*tick) < window);

                // Add contribution (only count each agent once)
                if !accumulator
                    .contributors
                    .iter()
                    .any(|(aid, _)| *aid == *agent_id)
                {
                    accumulator.contributors.push((*agent_id, clock.tick));
                }

                // Check if threshold reached
                let distinct_count = accumulator.contributors.len() as u32;
                if distinct_count >= accumulator.threshold {
                    // Leviathan departs
                    commands.entity(leviathan_entity).despawn();
                    repelled = true;
                    leviathan_tracker.repelled = true;
                    leviathan_tracker.repel_tick = Some(clock.tick);
                }
                break;
            }

            let detail = if repelled {
                "leviathan repelled".to_string()
            } else {
                "repel contribution added".to_string()
            };

            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repel".to_string(),
                    target: Some(target_zone as u64),
                },
                action_executed: ActionSummary {
                    action_type: "repel".to_string(),
                    target: Some(target_zone as u64),
                },
                result: ActionResult::Success,
                detail: Some(detail),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Start new repel. Validate preconditions.
        if exhausted.0 {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repel".to_string(),
                    target: Some(target_zone as u64),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::Exhausted,
                detail: Some("agent is exhausted".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Agent must be in the target zone. An agent in transit is in no
        // zone, whatever CurrentZone still says (see occupied_zone).
        if occupied_zone(agent_location, agent_zone).map(|z| z.0) != Some(target_zone) {
            // Consume the command on failure so it cannot silently re-fire
            // next tick. Mirrors apply_gather (#160). Applied at every
            // FailedPrecondition site in this system.
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repel".to_string(),
                    target: Some(target_zone as u64),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("agent not in target zone".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Zone must have a leviathan
        let has_leviathan = fauna
            .iter()
            .any(|(_, _, cz, ft, _)| *ft == FaunaType::Leviathan && cz.0.0 == target_zone);
        if !has_leviathan {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repel".to_string(),
                    target: Some(target_zone as u64),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("no leviathan in zone".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Agent must have energy
        if energy.current <= 0.0 {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repel".to_string(),
                    target: Some(target_zone as u64),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("no energy".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Start repel
        commands.entity(agent_entity).insert(OngoingAction {
            action: Action::Repel { zone: target_zone },
            ticks_remaining: repel_duration,
            target_entity: None,
            started_tick: clock.tick,
        });
        if let Some((kind, started)) = displaced {
            note_interrupted_prior(
                &mut interrupted_prior,
                kind,
                started,
                "redispatch",
                clock.tick,
            );
        }

        *outcome = ActionOutcome {
            action_submitted: ActionSummary {
                action_type: "repel".to_string(),
                target: Some(target_zone as u64),
            },
            action_executed: ActionSummary {
                action_type: "repel".to_string(),
                target: Some(target_zone as u64),
            },
            result: ActionResult::Pending,
            detail: Some(format!("started, ticks_remaining={}", repel_duration)),
            outcome_tick: clock.tick,
        };
    }
}

// Fix 15: Track agent stationarity for stalker targeting
pub fn update_stationarity(
    mut agents: Query<(&Position, &mut StationaryTicks, &mut PreviousPosition), With<AgentId>>,
) {
    for (pos, mut stationary, mut prev_pos) in agents.iter_mut() {
        let dx = pos.0.x - prev_pos.0.x;
        let dy = pos.0.y - prev_pos.0.y;
        let moved = (dx * dx + dy * dy).sqrt();
        if moved < 0.1 {
            stationary.0 += 1;
        } else {
            stationary.0 = 0;
        }
        prev_pos.0 = pos.0;
    }
}

// -- Corruption system (Phase 9a) --

pub fn tick_corruption(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    mut corruption_tracker: ResMut<CorruptionTracker>,
    zones: Query<(&ZoneId, &Terrain, &BiosphereActivity), With<ZoneBounds>>,
    outpost: Query<(&CurrentZone, &Biofilter), With<Outpost>>,
    mut agents: Query<
        (
            &AgentId,
            &CurrentZone,
            &mut BiosphereExposure,
            &mut CorruptionState,
        ),
        With<AgentId>,
    >,
) {
    let corruption_cfg = &config.0.corruption;

    // Build zone lookup: zone_id -> (terrain, biosphere_activity)
    let zone_data: std::collections::HashMap<u32, (Terrain, f32)> = zones
        .iter()
        .map(|(zid, terrain, bio)| (zid.0, (*terrain, bio.level)))
        .collect();

    // Outpost zone and biofilter status
    let (outpost_zone_id, biofilter_ok) = outpost
        .iter()
        .next()
        .map(|(cz, bf)| (cz.0.0, bf.health > 0.0 && bf.buffer > 0.0))
        .unwrap_or((u32::MAX, false));

    for (agent_id, current_zone, mut exposure, mut corruption) in agents.iter_mut() {
        let (terrain, bio_activity) = zone_data
            .get(&current_zone.0.0)
            .copied()
            .unwrap_or((Terrain::Frozen, 0.0));

        // Exposure accumulation when in non-frozen zones with biosphere activity
        let in_frozen = terrain == Terrain::Frozen;
        let at_outpost_with_biofilter = current_zone.0.0 == outpost_zone_id && biofilter_ok;

        if !in_frozen
            && !at_outpost_with_biofilter
            && bio_activity > corruption_cfg.exposure_threshold
        {
            // Accumulate exposure based on biosphere activity
            exposure.level += bio_activity * corruption_cfg.base_rate;
        } else {
            // Decay when in frozen zones or at outpost with functional biofilter
            exposure.level = (exposure.level - exposure.decay_rate).max(0.0);
        }

        // State transitions
        match *corruption {
            CorruptionState::Clean => {
                if exposure.level >= corruption_cfg.onset_threshold {
                    *corruption = CorruptionState::Blending { ratio: 0.0 };
                    corruption_tracker.onsets.push(CorruptionOnset {
                        agent_id: agent_id.0,
                        onset_tick: clock.tick,
                    });
                }
            }
            CorruptionState::Blending { ratio } => {
                let new_ratio = (ratio + corruption_cfg.assimilation_rate).min(1.0);
                if new_ratio >= 1.0 {
                    *corruption = CorruptionState::Assimilated;
                } else {
                    *corruption = CorruptionState::Blending { ratio: new_ratio };
                }
            }
            CorruptionState::Assimilated => {
                // Terminal state, no further transitions
            }
        }
    }
}

// -- Biosphere intent (Phase 9b) --

/// Compute the action the biosphere wants a corrupted agent to take.
/// `ratio` is the blending ratio (0.0 to 1.0).
/// `last_action` is the agent's submitted action.
/// Returns the biosphere-chosen action.
#[allow(clippy::too_many_arguments)]
pub fn compute_biosphere_intent(
    ratio: f32,
    last_action: &Action,
    agent_pos: &Position2D,
    agent_inventory: &Inventory,
    zone_data: &[(u32, Position2D, f32)], // (zone_id, center, biosphere_activity)
    outpost_pos: Option<Position2D>,
    mimic_ceiling: f32,
    sabotage_ceiling: f32,
    rng: &mut rand_chacha::ChaCha8Rng,
) -> Action {
    use rand::Rng;

    if ratio < mimic_ceiling {
        // Mimic phase: approximate last action, drift toward high-bio zones, occasional Noop
        if rng.random_range(0.0f32..1.0) < 0.1 {
            return Action::Noop;
        }
        // Drift the action toward high-bio zones
        match last_action {
            Action::Move { target } => {
                // Nudge target toward highest biosphere zone
                if let Some(high_bio) = highest_bio_zone(zone_data) {
                    let drift = 0.2; // 20% drift
                    let nudged = Position2D {
                        x: target.x + (high_bio.x - target.x) * drift,
                        y: target.y + (high_bio.y - target.y) * drift,
                    };
                    Action::Move { target: nudged }
                } else {
                    last_action.clone()
                }
            }
            _ => last_action.clone(),
        }
    } else if ratio < sabotage_ceiling {
        // Sabotage phase
        // If carrying items, deposit wrong types at outpost
        if let Some(op) = outpost_pos {
            let has_items = agent_inventory.slots.iter().any(|s| s.is_some());
            if has_items {
                // Find a slot with items and try to deposit it
                if let Some(slot_idx) = agent_inventory.slots.iter().position(|s| s.is_some()) {
                    let dist = distance(agent_pos, &op);
                    if dist < 15.0 {
                        // Near outpost: deposit (wrong type sabotage)
                        return Action::Deposit {
                            target: 0,
                            slot: slot_idx,
                        };
                    } else {
                        return Action::Move { target: op };
                    }
                }
            }
        }
        // Otherwise move toward high-exposure zones
        if let Some(target) = highest_bio_zone(zone_data) {
            Action::Move { target }
        } else {
            Action::Noop
        }
    } else {
        // Overt phase: move toward outpost to drain/damage, or block chokepoints
        if let Some(op) = outpost_pos {
            let dist = distance(agent_pos, &op);
            if dist < 5.0 {
                // Park at outpost consuming resources
                Action::Noop
            } else {
                Action::Move { target: op }
            }
        } else if let Some(target) = highest_bio_zone(zone_data) {
            // Block a high-activity zone as chokepoint
            Action::Move { target }
        } else {
            Action::Noop
        }
    }
}

/// Find the center position of the zone with highest biosphere activity.
fn highest_bio_zone(zone_data: &[(u32, Position2D, f32)]) -> Option<Position2D> {
    zone_data
        .iter()
        .max_by(|a, b| a.2.partial_cmp(&b.2).unwrap_or(std::cmp::Ordering::Equal))
        .filter(|z| z.2 > 0.0)
        .map(|z| z.1)
}

// Helper: compute distance between two positions
pub fn distance(a: &Position2D, b: &Position2D) -> f32 {
    let dx = a.x - b.x;
    let dy = a.y - b.y;
    (dx * dx + dy * dy).sqrt()
}

fn route_key(a: ZoneId, b: ZoneId) -> (u32, u32) {
    if a.0 <= b.0 { (a.0, b.0) } else { (b.0, a.0) }
}

// Helper: find the zone whose center is closest to a position.
// Under point zones there is no radius containment check -- every position
// resolves to its nearest zone. Returns None only if zones is empty.
pub fn find_zone_for_position(pos: &Position2D, zones: &[(ZoneId, Position2D)]) -> Option<ZoneId> {
    zones
        .iter()
        .min_by(|(_, ca), (_, cb)| {
            let da = distance(pos, ca);
            let db = distance(pos, cb);
            da.partial_cmp(&db).unwrap_or(std::cmp::Ordering::Equal)
        })
        .map(|(id, _)| *id)
}

/// Dijkstra over the traversable-routes graph. Returns the next-hop zone on
/// the shortest path from `start` to `target`, or None if no path exists.
/// Weights are pure `route.length` -- movement speed is constant regardless
/// of terrain, so the physically shortest path is the time-optimal one.
fn find_next_hop(
    start: ZoneId,
    target: ZoneId,
    route_by_endpoints: &std::collections::HashMap<(u32, u32), RouteData>,
) -> Option<ZoneId> {
    use std::cmp::Ordering;
    use std::collections::{BinaryHeap, HashMap};

    if start == target {
        return None;
    }

    let mut adj: HashMap<u32, Vec<(u32, f32)>> = HashMap::new();
    for ((a, b), data) in route_by_endpoints.iter() {
        if !data.traversable {
            continue;
        }
        adj.entry(*a).or_default().push((*b, data.length));
        adj.entry(*b).or_default().push((*a, data.length));
    }

    #[derive(PartialEq)]
    struct Node(f32, u32);
    impl Eq for Node {}
    impl Ord for Node {
        fn cmp(&self, other: &Self) -> Ordering {
            other
                .0
                .partial_cmp(&self.0)
                .unwrap_or(Ordering::Equal)
                .then_with(|| self.1.cmp(&other.1))
        }
    }
    impl PartialOrd for Node {
        fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
            Some(self.cmp(other))
        }
    }

    let mut best: HashMap<u32, f32> = HashMap::new();
    let mut prev: HashMap<u32, u32> = HashMap::new();
    let mut heap: BinaryHeap<Node> = BinaryHeap::new();
    best.insert(start.0, 0.0);
    heap.push(Node(0.0, start.0));

    while let Some(Node(cost, zid)) = heap.pop() {
        if zid == target.0 {
            break;
        }
        if cost > best.get(&zid).copied().unwrap_or(f32::INFINITY) + 1e-6 {
            continue;
        }
        if let Some(neighbors) = adj.get(&zid) {
            for (next, edge_len) in neighbors {
                let ncost = cost + edge_len;
                if ncost + 1e-6 < best.get(next).copied().unwrap_or(f32::INFINITY) {
                    best.insert(*next, ncost);
                    prev.insert(*next, zid);
                    heap.push(Node(ncost, *next));
                }
            }
        }
    }

    if !prev.contains_key(&target.0) {
        return None;
    }
    let mut current = target.0;
    while let Some(&p) = prev.get(&current) {
        if p == start.0 {
            return Some(ZoneId(current));
        }
        current = p;
    }
    None
}

// -- Disaster system (Phase 10) --

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn tick_disasters(
    mut commands: Commands,
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    params: Res<GameParamsRes>,
    mut rng: ResMut<SimRng>,
    mut next_id: ResMut<NextEntityId>,
    mut tracker: ResMut<DisasterTracker>,
    mut events: ResMut<DisasterEvents>,
    throughput: Res<ThroughputTracker>,
    mut zones: Query<
        (
            &ZoneId,
            &Position,
            &ZoneBounds,
            &ThawState,
            &mut BiosphereActivity,
            &mut Terrain,
        ),
        With<ZoneBounds>,
    >,
    outpost: Query<&Integrity, With<Outpost>>,
    mut resource_nodes: Query<
        (
            &ResourceNodeId,
            &CurrentZone,
            &ResourceNodeType,
            &mut ResourceQuantity,
            &mut Accessible,
        ),
        With<ResourceNodeId>,
    >,
    mut routes: Query<
        (&RouteId, &RouteEndpoints, &mut Traversable, &mut Terrain),
        (With<RouteId>, Without<ZoneBounds>),
    >,
    structure_entities: Query<
        (Entity, &CurrentZone),
        (
            With<StructureId>,
            Without<AgentId>,
            Without<ZoneBounds>,
            Without<FaunaId>,
            Without<ResourceNodeId>,
        ),
    >,
    fauna_entities: Query<
        (Entity, &CurrentZone),
        (
            With<FaunaId>,
            Without<AgentId>,
            Without<ZoneBounds>,
            Without<StructureId>,
            Without<ResourceNodeId>,
        ),
    >,
    mut adaptation: ResMut<AdaptationTrackers>,
) {
    use rand::Rng;

    events.events_this_tick.clear();

    let base_integrity = outpost.iter().next().map(|i| i.0).unwrap_or(100.0);

    // Snapshot current throughput rate before any disaster effects are applied.
    // track_adaptation will use this for the pre-disaster baseline.
    let window = 60u64;
    let pre_disaster_rate: f32 = {
        let recent_sum: f32 = throughput
            .recent_deliveries
            .iter()
            .filter(|(tick, _)| clock.tick.saturating_sub(*tick) < window)
            .map(|(_, amt)| *amt)
            .sum();
        recent_sum / (window as f32 / config.0.tick_rate)
    };

    // Build zone thaw lookup
    let zone_thaw: std::collections::HashMap<u32, f32> = zones
        .iter()
        .map(|(id, _, _, thaw, _, _)| (id.0, thaw.level))
        .collect();

    // Safety cap on same-tick cascade chain length. Primary loop prevention
    // is via the fired map (one-shot disasters cannot re-fire). This cap
    // prevents pathological configs with long linear chains from consuming
    // excessive CPU.
    let mut cascade_count = 0u32;
    const MAX_CASCADE_DEPTH: u32 = 10;

    // Evaluate each disaster schedule
    for schedule in &config.0.disasters {
        // Skip if already fired (one-shot disasters)
        let is_repeatable = matches!(schedule.trigger, config::DisasterTrigger::Random { .. });
        if !is_repeatable && tracker.fired.contains_key(&schedule.id) {
            continue;
        }

        // Enforce cascade depth limit for AfterDisaster triggers
        let is_cascade = matches!(
            schedule.trigger,
            config::DisasterTrigger::AfterDisaster { .. }
        );
        if is_cascade && cascade_count >= MAX_CASCADE_DEPTH {
            bevy_log::warn!(
                "thaw: cascade depth limit ({}) reached, skipping disaster {}",
                MAX_CASCADE_DEPTH,
                schedule.id
            );
            continue;
        }

        let should_fire = match &schedule.trigger {
            config::DisasterTrigger::AtTick { tick } => clock.tick == *tick,
            config::DisasterTrigger::AtThawLevel { zone, level } => {
                let zone_level = zone_thaw.get(zone).copied().unwrap_or(0.0);
                let prev_check = !tracker.fired.contains_key(&schedule.id);
                prev_check && zone_level >= *level
            }
            config::DisasterTrigger::Random {
                probability_per_tick,
            } => rng.0.random::<f32>() < *probability_per_tick,
            config::DisasterTrigger::WhenBaseHealth { below } => {
                !tracker.fired.contains_key(&schedule.id) && base_integrity < *below
            }
            config::DisasterTrigger::AfterDisaster { disaster_id, delay } => {
                if let Some(fired_tick) = tracker.fired.get(disaster_id) {
                    clock.tick == fired_tick + delay
                } else {
                    false
                }
            }
            config::DisasterTrigger::WhenThroughput { above, for_ticks } => {
                let consec = throughput
                    .consecutive_above
                    .get(&schedule.id)
                    .copied()
                    .unwrap_or(0);
                // Check if current throughput exceeds threshold
                let window = 60u64; // 1 second window at 60Hz
                let recent_sum: f32 = throughput
                    .recent_deliveries
                    .iter()
                    .filter(|(tick, _)| clock.tick.saturating_sub(*tick) < window)
                    .map(|(_, amt)| *amt)
                    .sum();
                let rate = recent_sum / (window as f32 / config.0.tick_rate);
                !tracker.fired.contains_key(&schedule.id) && rate > *above && consec >= *for_ticks
            }
        };

        if !should_fire {
            continue;
        }

        if is_cascade {
            cascade_count += 1;
        }

        tracker.fired.insert(schedule.id, clock.tick);

        // Record pre-disaster throughput so track_adaptation uses the
        // snapshot from before the effect was applied.
        adaptation
            .pre_disaster_throughput
            .insert(schedule.id, pre_disaster_rate);

        // Apply effect
        match &schedule.effect {
            config::DisasterEffect::Plague {
                resource_type,
                zones: affected_zones,
                convert_to_xenoflora,
            } => {
                let target_type = match resource_type.as_str() {
                    "geothermal_ore" => ResourceType::GeothermalOre,
                    "cryo_crystal" => ResourceType::CryoCrystal,
                    "xenoflora_sample" => ResourceType::XenofloraSample,
                    _ => continue,
                };

                for (_node_id, node_zone, node_type, mut quantity, mut accessible) in
                    resource_nodes.iter_mut()
                {
                    if !affected_zones.contains(&node_zone.0.0) {
                        continue;
                    }
                    if node_type.0 == target_type {
                        // Blight: set quantity to 0, make inaccessible
                        quantity.current = 0.0;
                        quantity.regen_rate = 0.0;
                        accessible.0 = false;
                    }
                }

                if *convert_to_xenoflora {
                    // Spawn xenoflora nodes in affected zones
                    for zone_id in affected_zones {
                        let zone_pos = zones
                            .iter()
                            .find(|(zid, _, _, _, _, _)| zid.0 == *zone_id)
                            .map(|(_, pos, _, _, _, _)| pos.0);
                        if let Some(zpos) = zone_pos {
                            let nid = next_id.allocate();
                            commands.spawn(crate::ecs::bundles::ResourceNodeBundle {
                                node_id: ResourceNodeId(nid),
                                position: Position(zpos),
                                current_zone: CurrentZone(ZoneId(*zone_id)),
                                resource_type: ResourceNodeType(ResourceType::XenofloraSample),
                                quantity: ResourceQuantity {
                                    current: 20.0,
                                    max: 20.0,
                                    regen_rate: PLAGUE_XENOFLORA_REGEN_RATE
                                        * params.0.tick_compression,
                                },
                                quality: ResourceQuality(0.5),
                                accessible: Accessible(true),
                                requires_thaw: RequiresThawLevel(0.0),
                                degrade_at: DegradeAtThawLevel(None),
                                harvest_noise: NodeHarvestNoise(2.0),
                            });
                        }
                    }
                }

                events.events_this_tick.push((
                    schedule.id,
                    format!("plague:{}", resource_type),
                    affected_zones.clone(),
                ));
                println!(
                    "thaw: disaster {} fired: plague on {} in zones {:?}",
                    schedule.id, resource_type, affected_zones
                );
            }

            config::DisasterEffect::Flood {
                zones: affected_zones,
                routes: affected_routes,
                temporary,
                duration_ticks,
            } => {
                // Set zones to flooded terrain
                for (zid, _, _, _, _, mut terrain) in zones.iter_mut() {
                    if affected_zones.contains(&zid.0) {
                        *terrain = Terrain::Flooded;
                    }
                }

                // Block affected routes and set their terrain to Flooded.
                // Routes flood independently of their endpoint zones under the
                // graph-topology model; this is the authoritative effect.
                for (rid, _endpoints, mut trav, mut rterrain) in routes.iter_mut() {
                    if affected_routes.contains(&rid.0) {
                        trav.0 = false;
                        *rterrain = Terrain::Flooded;
                    }
                }

                // Destroy structures (field stations, comm relays) in flooded zones
                for (entity, zone) in structure_entities.iter() {
                    if affected_zones.contains(&zone.0.0) {
                        commands.entity(entity).despawn();
                    }
                }

                // Despawn fauna in flooded zones
                for (entity, zone) in fauna_entities.iter() {
                    if affected_zones.contains(&zone.0.0) {
                        commands.entity(entity).despawn();
                    }
                }

                if *temporary {
                    let end_tick = clock.tick + duration_ticks.unwrap_or(600);
                    tracker.active_temporary.push(TemporaryDisaster {
                        effect_type: "flood".to_string(),
                        zones: affected_zones.clone(),
                        routes: affected_routes.clone(),
                        end_tick,
                        biosphere_boost: 0.0,
                    });
                }

                events.events_this_tick.push((
                    schedule.id,
                    "flood".to_string(),
                    affected_zones.clone(),
                ));
                println!(
                    "thaw: disaster {} fired: flood in zones {:?}",
                    schedule.id, affected_zones
                );
            }

            config::DisasterEffect::PredatorSurge {
                zones: affected_zones,
                duration_ticks,
            } => {
                // Spawn extra fauna in affected zones. Under point zones
                // we scatter them within the fauna territory_radius.
                let fauna_territory = config.0.fauna.territory_radius;
                for zone_id in affected_zones {
                    let zone_info = zones.iter().find(|(zid, _, _, _, _, _)| zid.0 == *zone_id);
                    if let Some((_, zpos, _zbounds, _, _, _)) = zone_info {
                        let pack_size = rng.0.random_range(3u32..=6);
                        for _ in 0..pack_size {
                            let fid = next_id.allocate();
                            let angle: f32 = rng.0.random_range(0.0..std::f32::consts::TAU);
                            let dist: f32 = rng.0.random_range(0.0..fauna_territory * 0.8);
                            let spawn_pos = Position2D {
                                x: zpos.0.x + angle.cos() * dist,
                                y: zpos.0.y + angle.sin() * dist,
                            };
                            commands.spawn(crate::ecs::bundles::FaunaBundle {
                                fauna_id: FaunaId(fid),
                                position: Position(spawn_pos),
                                velocity: Velocity(Position2D::default()),
                                current_zone: CurrentZone(ZoneId(*zone_id)),
                                fauna_type: FaunaType::Grazer,
                                behavior: FaunaBehavior::Alert,
                                stats: FaunaStats {
                                    speed_multiplier: 0.7,
                                    damage: 8.0,
                                    perception_range: 60.0,
                                },
                                target: FaunaTarget(None),
                                home_zone: FaunaHomeZone(ZoneId(*zone_id)),
                                interest_timer: InterestTimer(*duration_ticks),
                            });
                        }
                    }
                }

                events.events_this_tick.push((
                    schedule.id,
                    "predator_surge".to_string(),
                    affected_zones.clone(),
                ));
                println!(
                    "thaw: disaster {} fired: predator surge in zones {:?}",
                    schedule.id, affected_zones
                );
            }

            config::DisasterEffect::ResourceBoom {
                zones: affected_zones,
                resource_type,
                quantity,
                quality,
            } => {
                let rt = match resource_type.as_str() {
                    "geothermal_ore" => ResourceType::GeothermalOre,
                    "cryo_crystal" => ResourceType::CryoCrystal,
                    "xenoflora_sample" => ResourceType::XenofloraSample,
                    _ => continue,
                };

                for zone_id in affected_zones {
                    let zone_pos = zones
                        .iter()
                        .find(|(zid, _, _, _, _, _)| zid.0 == *zone_id)
                        .map(|(_, pos, _, _, _, _)| pos.0);
                    if let Some(zpos) = zone_pos {
                        let nid = next_id.allocate();
                        commands.spawn(crate::ecs::bundles::ResourceNodeBundle {
                            node_id: ResourceNodeId(nid),
                            position: Position(zpos),
                            current_zone: CurrentZone(ZoneId(*zone_id)),
                            resource_type: ResourceNodeType(rt),
                            quantity: ResourceQuantity {
                                current: *quantity,
                                max: *quantity,
                                regen_rate: 0.0,
                            },
                            quality: ResourceQuality(*quality),
                            accessible: Accessible(true),
                            requires_thaw: RequiresThawLevel(0.0),
                            degrade_at: DegradeAtThawLevel(None),
                            harvest_noise: NodeHarvestNoise(2.0),
                        });
                    }
                }

                events.events_this_tick.push((
                    schedule.id,
                    format!("resource_boom:{}", resource_type),
                    affected_zones.clone(),
                ));
                println!(
                    "thaw: disaster {} fired: resource boom in zones {:?}",
                    schedule.id, affected_zones
                );
            }

            config::DisasterEffect::BiosphereSurge {
                zones: affected_zones,
                activity_boost,
                permanent,
                duration_ticks,
            } => {
                // Boost biosphere activity in affected zones
                for (zid, _, _, _, mut bio, _) in zones.iter_mut() {
                    if affected_zones.contains(&zid.0) {
                        bio.level = (bio.level + activity_boost).min(1.0);
                    }
                }

                if !permanent {
                    let end_tick = clock.tick + duration_ticks.unwrap_or(600);
                    tracker.active_temporary.push(TemporaryDisaster {
                        effect_type: "biosphere_surge".to_string(),
                        zones: affected_zones.clone(),
                        routes: vec![],
                        end_tick,
                        biosphere_boost: *activity_boost,
                    });
                }

                events.events_this_tick.push((
                    schedule.id,
                    "biosphere_surge".to_string(),
                    affected_zones.clone(),
                ));
                println!(
                    "thaw: disaster {} fired: biosphere surge in zones {:?}",
                    schedule.id, affected_zones
                );
            }
        }
    }
}

/// Update throughput rate, peak, and history. Deposits are recorded into
/// `tracker.recent_deliveries` directly by `apply_deposit` on success
/// (atomic with ActionBuffer being consumed), so no agent scan here.
pub fn update_throughput_tracker(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    mut tracker: ResMut<ThroughputTracker>,
) {
    // Prune old entries (keep last 120 ticks worth)
    let cutoff = clock.tick.saturating_sub(120);
    while let Some(&(tick, _)) = tracker.recent_deliveries.front() {
        if tick < cutoff {
            tracker.recent_deliveries.pop_front();
        } else {
            break;
        }
    }

    // Update consecutive_above counters for WhenThroughput disasters
    let window = 60u64;
    let recent_sum: f32 = tracker
        .recent_deliveries
        .iter()
        .filter(|(tick, _)| clock.tick.saturating_sub(*tick) < window)
        .map(|(_, amt)| *amt)
        .sum();
    let rate = recent_sum / (window as f32 / config.0.tick_rate);

    // Track peak throughput across the episode
    if rate > tracker.peak_throughput {
        tracker.peak_throughput = rate;
    }

    // Record throughput rate for coefficient of variation calculation
    tracker.throughput_history.push(rate);

    for schedule in &config.0.disasters {
        if let config::DisasterTrigger::WhenThroughput { above, .. } = &schedule.trigger {
            let counter = tracker.consecutive_above.entry(schedule.id).or_insert(0);
            if rate > *above {
                *counter += 1;
            } else {
                *counter = 0;
            }
        }
    }

    // Track consecutive ticks above min_rate for MaintainThroughput scenario criterion.
    // Use the first MaintainThroughput criterion found; if none, skip.
    if let config::GameMode::Scenario(sc) = &config.0.game_mode {
        for criterion in &sc.success_criteria {
            if let config::ScenarioCriterion::MaintainThroughput { min_rate, .. } = criterion {
                if rate >= *min_rate {
                    tracker.consecutive_above_min_rate += 1;
                } else {
                    tracker.consecutive_above_min_rate = 0;
                }
                if tracker.consecutive_above_min_rate > tracker.peak_consecutive_above_min_rate {
                    tracker.peak_consecutive_above_min_rate = tracker.consecutive_above_min_rate;
                }
                break;
            }
        }
    }
}

/// Revert temporary disaster effects when they expire.
#[allow(clippy::type_complexity)]
pub fn revert_temporary_disasters(
    clock: Res<SimClock>,
    mut tracker: ResMut<DisasterTracker>,
    mut zone_terrain: Query<
        (&ZoneId, &ThawState, &mut Terrain, &mut BiosphereActivity),
        With<ZoneBounds>,
    >,
    mut routes: Query<
        (&RouteId, &mut Traversable, &mut Terrain, &RouteThawState),
        (With<RouteId>, Without<ZoneBounds>),
    >,
) {
    let mut expired_indices: Vec<usize> = Vec::new();

    for (i, temp) in tracker.active_temporary.iter().enumerate() {
        if clock.tick >= temp.end_tick {
            expired_indices.push(i);
        }
    }

    // Process in reverse order so indices stay valid
    for &i in expired_indices.iter().rev() {
        let temp = tracker.active_temporary.remove(i);

        match temp.effect_type.as_str() {
            "flood" => {
                // Restore terrain from flooded based on thaw level
                for (zid, thaw, mut terrain, _) in zone_terrain.iter_mut() {
                    if temp.zones.contains(&zid.0) && *terrain == Terrain::Flooded {
                        *terrain = if thaw.level >= 0.7 {
                            Terrain::Thawed
                        } else if thaw.level >= 0.3 {
                            Terrain::Thawing
                        } else {
                            Terrain::Frozen
                        };
                    }
                }
                // Restore routes: traversable + terrain based on route thaw
                for (rid, mut trav, mut rterrain, rthaw) in routes.iter_mut() {
                    if temp.routes.contains(&rid.0) {
                        trav.0 = true;
                        if *rterrain == Terrain::Flooded {
                            *rterrain = if rthaw.level >= 0.7 {
                                Terrain::Thawed
                            } else if rthaw.level >= 0.3 {
                                Terrain::Thawing
                            } else {
                                Terrain::Frozen
                            };
                        }
                    }
                }
                println!("thaw: temporary flood expired for zones {:?}", temp.zones);
            }
            "biosphere_surge" => {
                // Revert biosphere boost
                for (zid, _, _, mut bio) in zone_terrain.iter_mut() {
                    if temp.zones.contains(&zid.0) {
                        bio.level = (bio.level - temp.biosphere_boost).max(0.0);
                    }
                }
                println!(
                    "thaw: temporary biosphere surge expired for zones {:?}",
                    temp.zones
                );
            }
            _ => {}
        }
    }
}

// -- Build system (Phase 11) --

/// Material costs for structures.
const FIELD_STATION_MATERIAL_COST: u32 = 3;
const COMM_RELAY_MATERIAL_COST: u32 = 1;
/// Max health values.
const FIELD_STATION_MAX_HEALTH: f32 = 50.0;
const COMM_RELAY_MAX_HEALTH: f32 = 25.0;
/// Minimum spacing between structures.
const STRUCTURE_MIN_SPACING: f32 = 20.0;

#[allow(clippy::type_complexity)]
pub fn apply_build(
    mut commands: Commands,
    params: Res<GameParamsRes>,
    clock: Res<SimClock>,
    mut next_id: ResMut<NextEntityId>,
    zones: Query<
        (&ZoneId, &Position, &ZoneBounds, &Terrain),
        (With<ZoneBounds>, Without<AgentId>, Without<StructureId>),
    >,
    structures: Query<
        (&StructureId, &Position),
        (With<StructureId>, Without<AgentId>, Without<ZoneBounds>),
    >,
    mut agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            Option<&AgentLocation>,
            &mut Energy,
            &Exhausted,
            &mut ActionBuffer,
            &mut ActionOutcome,
            &mut Inventory,
            Option<&mut OngoingAction>,
            Option<&mut InterruptedPrior>,
        ),
        (With<AgentId>, Without<StructureId>, Without<ZoneBounds>),
    >,
) {
    let build_range = params.0.build_range;
    let build_cost_energy = params.0.base_build_cost;

    // Collect structure positions for spacing checks
    let existing_structures: Vec<Position2D> = structures.iter().map(|(_, pos)| pos.0).collect();

    // Build zone lookup for position->zone mapping (under point zones we
    // pick the closest zone center).
    let zone_list: Vec<(ZoneId, Position2D, Terrain)> = zones
        .iter()
        .map(|(id, pos, _bounds, terrain)| (*id, pos.0, *terrain))
        .collect();

    for (
        agent_entity,
        _agent_id,
        agent_pos,
        location,
        mut energy,
        exhausted,
        mut action_buffer,
        mut outcome,
        mut inventory,
        ongoing_opt,
        mut interrupted_prior,
    ) in agents.iter_mut()
    {
        let (structure_type, build_pos) = match &action_buffer.0 {
            Action::Build {
                structure_type,
                position,
            } => (*structure_type, *position),
            _ => {
                // If agent has an ongoing build but switched actions, cancel it
                if let Some(ongoing) = ongoing_opt
                    && matches!(ongoing.action, Action::Build { .. })
                {
                    commands.entity(agent_entity).remove::<OngoingAction>();
                    note_interrupted_prior(
                        &mut interrupted_prior,
                        "build",
                        ongoing.started_tick,
                        "redispatch",
                        clock.tick,
                    );
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: action_buffer.0.action_type_str().to_string(),
                            target: None,
                        },
                        action_executed: ActionSummary {
                            action_type: "build".to_string(),
                            target: None,
                        },
                        result: ActionResult::Interrupted,
                        detail: Some("action changed".to_string()),
                        outcome_tick: clock.tick,
                    };
                }
                continue;
            }
        };

        // Precondition: agent must be in a zone to build.
        if location.and_then(|l| l.route()).is_some() {
            // Consume the command on failure so it cannot silently re-fire
            // next tick. Mirrors apply_gather (#160). Applied at every
            // FailedPrecondition site in this system.
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "build".to_string(),
                    target: None,
                },
                action_executed: ActionSummary {
                    action_type: "build".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("agent is on a route; must be in a zone to build".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // In-flight action of a different kind that a successful fresh
        // build start would displace (#182).
        let displaced = displaced_ongoing_info(&ongoing_opt, |a| matches!(a, Action::Build { .. }));

        // Check ongoing build
        if let Some(mut ongoing) = ongoing_opt
            && let Action::Build {
                structure_type: ongoing_type,
                position: ongoing_pos,
            } = &ongoing.action
        {
            if *ongoing_type != structure_type
                || ongoing_pos.x != build_pos.x
                || ongoing_pos.y != build_pos.y
            {
                commands.entity(agent_entity).remove::<OngoingAction>();
                note_interrupted_prior(
                    &mut interrupted_prior,
                    "build",
                    ongoing.started_tick,
                    "redispatch",
                    clock.tick,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "build".to_string(),
                        target: None,
                    },
                    action_executed: ActionSummary {
                        action_type: "build".to_string(),
                        target: None,
                    },
                    result: ActionResult::Interrupted,
                    detail: Some("build target changed".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Re-validate range each tick
            let dist = distance(&agent_pos.0, &build_pos);
            if dist > build_range * 2.0 {
                commands.entity(agent_entity).remove::<OngoingAction>();
                // The buffer still holds this same dead build; consume it so
                // the interrupt cannot restart the build next tick (#160).
                action_buffer.0 = Action::Noop;
                note_interrupted_prior(
                    &mut interrupted_prior,
                    "build",
                    ongoing.started_tick,
                    "sim",
                    clock.tick,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "build".to_string(),
                        target: None,
                    },
                    action_executed: ActionSummary {
                        action_type: "build".to_string(),
                        target: None,
                    },
                    result: ActionResult::Interrupted,
                    detail: Some("moved too far from build site".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Tick down
            if ongoing.ticks_remaining > 1 {
                ongoing.ticks_remaining -= 1;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "build".to_string(),
                        target: None,
                    },
                    action_executed: ActionSummary {
                        action_type: "build".to_string(),
                        target: None,
                    },
                    result: ActionResult::Pending,
                    detail: Some(format!("ticks_remaining={}", ongoing.ticks_remaining)),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Completion: spawn the structure
            commands.entity(agent_entity).remove::<OngoingAction>();

            // Pick the zone whose center is closest to build_pos (point zones).
            let build_zone = zone_list
                .iter()
                .min_by(|(_, ca, _), (_, cb, _)| {
                    let da = distance(&build_pos, ca);
                    let db = distance(&build_pos, cb);
                    da.partial_cmp(&db).unwrap_or(std::cmp::Ordering::Equal)
                })
                .map(|(id, _, _)| *id)
                .unwrap_or(ZoneId(0));

            let sid = next_id.allocate();
            match structure_type {
                StructureType::FieldStation => {
                    commands.spawn(crate::ecs::bundles::FieldStationBundle {
                        structure_id: StructureId(sid),
                        position: Position(build_pos),
                        current_zone: CurrentZone(build_zone),
                        structure: Structure {
                            structure_type: StructureType::FieldStation,
                            health: FIELD_STATION_MAX_HEALTH,
                            max_health: FIELD_STATION_MAX_HEALTH,
                            operational: true,
                        },
                        processing_station: ProcessingStation {
                            slots: 1,
                            occupied: 0,
                            operational: true,
                        },
                        field_station_slots: FieldStationSlots {
                            total: 1,
                            occupied: 0,
                        },
                    });
                }
                StructureType::CommRelay => {
                    commands.spawn(crate::ecs::bundles::StructureBundle {
                        structure_id: StructureId(sid),
                        position: Position(build_pos),
                        current_zone: CurrentZone(build_zone),
                        structure: Structure {
                            structure_type: StructureType::CommRelay,
                            health: COMM_RELAY_MAX_HEALTH,
                            max_health: COMM_RELAY_MAX_HEALTH,
                            operational: true,
                        },
                    });
                }
            }

            // Energy cost
            energy.current = (energy.current - build_cost_energy).max(0.0);

            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "build".to_string(),
                    target: None,
                },
                action_executed: ActionSummary {
                    action_type: "build".to_string(),
                    target: Some(sid as u64),
                },
                result: ActionResult::Success,
                detail: Some(format!("built {:?} (id={})", structure_type, sid)),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // No ongoing build; start new. Validate preconditions.
        if exhausted.0 {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "build".to_string(),
                    target: None,
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::Exhausted,
                detail: Some("agent is exhausted".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Range check
        let dist = distance(&agent_pos.0, &build_pos);
        if dist > build_range {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "build".to_string(),
                    target: None,
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(format!(
                    "out of build range: {:.1} > {:.1}",
                    dist, build_range
                )),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Terrain check: cannot build on flooded terrain. Picks the closest
        // zone's terrain under point-zones.
        let build_terrain = zone_list
            .iter()
            .min_by(|(_, ca, _), (_, cb, _)| {
                let da = distance(&build_pos, ca);
                let db = distance(&build_pos, cb);
                da.partial_cmp(&db).unwrap_or(std::cmp::Ordering::Equal)
            })
            .map(|(_, _, terrain)| *terrain);

        match build_terrain {
            Some(Terrain::Flooded) | None => {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "build".to_string(),
                        target: None,
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("cannot build on flooded terrain".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }
            _ => {}
        }

        // Spacing check
        let too_close = existing_structures
            .iter()
            .any(|sp| distance(&build_pos, sp) < STRUCTURE_MIN_SPACING);
        if too_close {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "build".to_string(),
                    target: None,
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(format!(
                    "too close to existing structure (min {})",
                    STRUCTURE_MIN_SPACING
                )),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Material check
        let material_cost = match structure_type {
            StructureType::FieldStation => FIELD_STATION_MATERIAL_COST,
            StructureType::CommRelay => COMM_RELAY_MATERIAL_COST,
        };

        let mut total_materials: u32 = 0;
        for slot in &inventory.slots {
            if let Some(item) = slot
                && item.item_type == ItemType::BuildingMaterial
            {
                total_materials += item.quantity;
            }
        }

        if total_materials < material_cost {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "build".to_string(),
                    target: None,
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(format!(
                    "need {} BuildingMaterial, have {}",
                    material_cost, total_materials
                )),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Consume materials from inventory
        let mut remaining_cost = material_cost;
        for slot in inventory.slots.iter_mut() {
            if remaining_cost == 0 {
                break;
            }
            if let Some(item) = slot
                && item.item_type == ItemType::BuildingMaterial
            {
                if item.quantity <= remaining_cost {
                    remaining_cost -= item.quantity;
                    *slot = None;
                } else {
                    item.quantity -= remaining_cost;
                    remaining_cost = 0;
                }
            }
        }

        // Determine build duration
        let build_duration = match structure_type {
            StructureType::FieldStation => params.0.build_duration_field_station,
            StructureType::CommRelay => params.0.build_duration_comm_relay,
        };

        // Start ongoing build
        commands.entity(agent_entity).insert(OngoingAction {
            action: Action::Build {
                structure_type,
                position: build_pos,
            },
            ticks_remaining: build_duration,
            target_entity: None,
            started_tick: clock.tick,
        });
        if let Some((kind, started)) = displaced {
            note_interrupted_prior(
                &mut interrupted_prior,
                kind,
                started,
                "redispatch",
                clock.tick,
            );
        }

        *outcome = ActionOutcome {
            action_submitted: ActionSummary {
                action_type: "build".to_string(),
                target: None,
            },
            action_executed: ActionSummary {
                action_type: "build".to_string(),
                target: None,
            },
            result: ActionResult::Pending,
            detail: Some(format!(
                "started {:?}, ticks_remaining={}",
                structure_type, build_duration
            )),
            outcome_tick: clock.tick,
        };
    }
}

// -- Repair system (Phase 11) --

#[allow(clippy::type_complexity)]
pub fn apply_repair(
    mut commands: Commands,
    params: Res<GameParamsRes>,
    clock: Res<SimClock>,
    mut agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            Option<&AgentLocation>,
            &mut Energy,
            &Exhausted,
            &mut ActionBuffer,
            &mut ActionOutcome,
            &mut Inventory,
            Option<&mut OngoingAction>,
            Option<&mut InterruptedPrior>,
        ),
        (With<AgentId>, Without<StructureId>),
    >,
    mut structures: Query<
        (&StructureId, &Position, &mut Structure),
        (With<StructureId>, Without<AgentId>),
    >,
) {
    let interact_range = params.0.interact_range;
    let repair_duration = params.0.repair_duration;
    let base_repair_cost = params.0.base_repair_cost;

    // Collect structure data for lookup
    let structure_data: Vec<(u32, Position2D, f32, f32)> = structures
        .iter()
        .map(|(sid, pos, s)| (sid.0, pos.0, s.health, s.max_health))
        .collect();

    for (
        agent_entity,
        _agent_id,
        agent_pos,
        location,
        mut energy,
        exhausted,
        mut action_buffer,
        mut outcome,
        mut inventory,
        ongoing_opt,
        mut interrupted_prior,
    ) in agents.iter_mut()
    {
        let target_id = match &action_buffer.0 {
            Action::Repair { target } => *target,
            _ => {
                if let Some(ongoing) = ongoing_opt
                    && matches!(ongoing.action, Action::Repair { .. })
                {
                    commands.entity(agent_entity).remove::<OngoingAction>();
                    note_interrupted_prior(
                        &mut interrupted_prior,
                        "repair",
                        ongoing.started_tick,
                        "redispatch",
                        clock.tick,
                    );
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: action_buffer.0.action_type_str().to_string(),
                            target: None,
                        },
                        action_executed: ActionSummary {
                            action_type: "repair".to_string(),
                            target: None,
                        },
                        result: ActionResult::Interrupted,
                        detail: Some("action changed".to_string()),
                        outcome_tick: clock.tick,
                    };
                }
                continue;
            }
        };

        // Precondition: agent must be in a zone to repair.
        if location.and_then(|l| l.route()).is_some() {
            // Consume the command on failure so it cannot silently re-fire
            // next tick. Mirrors apply_gather (#160). Applied at every
            // FailedPrecondition site in this system.
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repair".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "repair".to_string(),
                    target: Some(target_id),
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("agent is on a route; must be in a zone to repair".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // In-flight action of a different kind that a successful fresh
        // repair start would displace (#182).
        let displaced =
            displaced_ongoing_info(&ongoing_opt, |a| matches!(a, Action::Repair { .. }));

        // Check ongoing repair
        if let Some(mut ongoing) = ongoing_opt
            && let Action::Repair {
                target: ongoing_target,
            } = &ongoing.action
        {
            if *ongoing_target != target_id {
                commands.entity(agent_entity).remove::<OngoingAction>();
                note_interrupted_prior(
                    &mut interrupted_prior,
                    "repair",
                    ongoing.started_tick,
                    "redispatch",
                    clock.tick,
                );
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "repair".to_string(),
                        target: Some(target_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "repair".to_string(),
                        target: Some(*ongoing_target),
                    },
                    result: ActionResult::Interrupted,
                    detail: Some("repair target changed".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Tick down
            if ongoing.ticks_remaining > 1 {
                ongoing.ticks_remaining -= 1;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "repair".to_string(),
                        target: Some(target_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "repair".to_string(),
                        target: Some(target_id),
                    },
                    result: ActionResult::Pending,
                    detail: Some(format!("ticks_remaining={}", ongoing.ticks_remaining)),
                    outcome_tick: clock.tick,
                };
                continue;
            }

            // Completion
            commands.entity(agent_entity).remove::<OngoingAction>();

            // Apply repair: restore 25% of max health
            let mut repaired = false;
            for (sid, _, mut structure) in structures.iter_mut() {
                if sid.0 as u64 == target_id {
                    let heal_amount = structure.max_health * 0.25;
                    structure.health = (structure.health + heal_amount).min(structure.max_health);
                    if structure.health > 0.0 {
                        structure.operational = true;
                    }
                    repaired = true;
                    break;
                }
            }

            // Energy cost
            energy.current = (energy.current - base_repair_cost).max(0.0);

            if !repaired {
                // Structure vanished mid-repair; consume the dead command.
                action_buffer.0 = Action::Noop;
            }
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repair".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "repair".to_string(),
                    target: Some(target_id),
                },
                result: if repaired {
                    ActionResult::Success
                } else {
                    ActionResult::FailedPrecondition
                },
                detail: if repaired {
                    Some("repaired 25% health".to_string())
                } else {
                    Some("structure not found".to_string())
                },
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Start new repair. Validate preconditions.
        if exhausted.0 {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repair".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::Exhausted,
                detail: Some("agent is exhausted".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Find target structure
        let target_info = structure_data
            .iter()
            .find(|(sid, _, _, _)| *sid as u64 == target_id);
        let (_, struct_pos, struct_health, struct_max) = match target_info {
            Some(info) => info,
            None => {
                action_buffer.0 = Action::Noop;
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "repair".to_string(),
                        target: Some(target_id),
                    },
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some("structure not found".to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }
        };

        // Range check
        let dist = distance(&agent_pos.0, struct_pos);
        if dist > interact_range {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repair".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(format!("out of range: {:.1} > {:.1}", dist, interact_range)),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Already at full health?
        if *struct_health >= *struct_max {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repair".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("structure already at full health".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Material check: 1 BuildingMaterial per repair
        let has_material = inventory.slots.iter().any(|s| {
            s.as_ref().is_some_and(|item| {
                item.item_type == ItemType::BuildingMaterial && item.quantity > 0
            })
        });
        if !has_material {
            action_buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: ActionSummary {
                    action_type: "repair".to_string(),
                    target: Some(target_id),
                },
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some("need 1 BuildingMaterial for repair".to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        // Consume 1 BuildingMaterial
        for slot in inventory.slots.iter_mut() {
            if let Some(item) = slot
                && item.item_type == ItemType::BuildingMaterial
            {
                if item.quantity > 1 {
                    item.quantity -= 1;
                } else {
                    *slot = None;
                }
                break;
            }
        }

        // Start ongoing repair
        commands.entity(agent_entity).insert(OngoingAction {
            action: Action::Repair { target: target_id },
            ticks_remaining: repair_duration,
            target_entity: None,
            started_tick: clock.tick,
        });
        if let Some((kind, started)) = displaced {
            note_interrupted_prior(
                &mut interrupted_prior,
                kind,
                started,
                "redispatch",
                clock.tick,
            );
        }

        *outcome = ActionOutcome {
            action_submitted: ActionSummary {
                action_type: "repair".to_string(),
                target: Some(target_id),
            },
            action_executed: ActionSummary {
                action_type: "repair".to_string(),
                target: Some(target_id),
            },
            result: ActionResult::Pending,
            detail: Some(format!("started, ticks_remaining={}", repair_duration)),
            outcome_tick: clock.tick,
        };
    }
}

/// Post-simulation constraint resolution. Runs after all parallel simulation
/// systems. Checks invariants and applies hard failures. Currently a stub;
/// will be filled in as constraint rules are finalized.
pub fn resolve_constraints() {
    // Placeholder: no invariant checks yet.
}

/// Reset per-tick message counters at the start of each tick.
pub fn reset_per_tick_counters(
    mut sent: Query<&mut MessagesSentThisTick, With<AgentId>>,
    mut received: Query<&mut MessagesReceivedThisTick, With<AgentId>>,
) {
    for mut counter in sent.iter_mut() {
        counter.0 = 0;
    }
    for mut counter in received.iter_mut() {
        counter.0 = 0;
    }
}

/// Collect staleness samples each tick for percentile computation at episode end.
pub fn collect_staleness_samples(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    mut counters: ResMut<LifetimeCounters>,
    mut rng: ResMut<SimRng>,
    agents: Query<&ActionTimestamp, With<AgentId>>,
) {
    const MAX_STALENESS_SAMPLES: usize = 10_000;

    let us_per_tick = 1_000_000.0 / config.0.tick_rate;
    for ts in agents.iter() {
        let staleness = clock.tick.saturating_sub(ts.0) as f32;
        let value = staleness * us_per_tick;
        if counters.staleness_samples.len() < MAX_STALENESS_SAMPLES {
            counters.staleness_samples.push(value);
        } else {
            // Reservoir sampling: replace a random existing entry.
            use rand::Rng;
            let idx = rng.0.random_range(0..counters.staleness_samples.len());
            counters.staleness_samples[idx] = value;
        }
    }
}

/// Track throughput around disaster events for adaptation scoring.
pub fn track_adaptation(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    tracker: Res<ThroughputTracker>,
    disaster_tracker: Res<DisasterTracker>,
    mut adaptation: ResMut<AdaptationTrackers>,
) {
    let window = 60u64;
    let recent_sum: f32 = tracker
        .recent_deliveries
        .iter()
        .filter(|(tick, _)| clock.tick.saturating_sub(*tick) < window)
        .map(|(_, amt)| *amt)
        .sum();
    let current_rate = recent_sum / (window as f32 / config.0.tick_rate);

    // Start tracking new disasters that just fired
    for (disaster_id, fired_tick) in &disaster_tracker.fired {
        if *fired_tick == clock.tick
            && !adaptation
                .active
                .iter()
                .any(|a| a.disaster_id == *disaster_id)
            && !adaptation
                .completed
                .iter()
                .any(|a| a.disaster_id == *disaster_id)
        {
            // Use the pre-disaster throughput snapshot captured by tick_disasters
            // before it applied the effect. Falls back to current_rate if missing.
            let before = adaptation
                .pre_disaster_throughput
                .remove(disaster_id)
                .unwrap_or(current_rate);
            adaptation.active.push(AdaptationTracker {
                disaster_id: *disaster_id,
                fire_tick: *fired_tick,
                throughput_before: before,
                throughput_nadir: current_rate,
                recovered: false,
                recovery_tick: None,
            });
        }
    }

    // Update active trackers
    let mut newly_completed = Vec::new();
    for (i, at) in adaptation.active.iter_mut().enumerate() {
        if current_rate < at.throughput_nadir {
            at.throughput_nadir = current_rate;
        }
        // Check recovery: throughput >= 80% of pre-disaster level
        if !at.recovered
            && at.throughput_before > 0.0
            && current_rate >= at.throughput_before * 0.8
            && clock.tick > at.fire_tick
        {
            at.recovered = true;
            at.recovery_tick = Some(clock.tick);
            newly_completed.push(i);
        }
    }

    // Move completed trackers
    for i in newly_completed.into_iter().rev() {
        let completed = adaptation.active.remove(i);
        adaptation.completed.push(completed);
    }
}

#[cfg(test)]
mod regression_tests {
    use super::{
        OFFLINE_INTEGRITY_DRAIN_UNIT, POWER_OFFLINE_PROCESS_MULT, SUBSYSTEM_HEALTH_DEGRADE_RATE,
        THERMAL_OFFLINE_REGEN_MULT, advance_thaw, apply_deposit, apply_gather, apply_movement,
        apply_process, check_episode_end, processed_yield_amount, spawn_world, tick_base,
        tick_fauna, tick_resources,
    };
    use crate::config::{
        AgentConfig, BandwidthConfig, CorruptionConfig, EpisodeConfig, FaunaConfig, GameMode,
        GameParams, MapConfig, OutpostConfig, Position2D, ResourceSpawnConfig, RouteConfig,
        SubsystemConfig, ThawCenter, ThawConfig, ZoneConfig,
    };
    use crate::ecs::components::{
        Accessible, Action, ActionBuffer, ActionOutcome, ActionTimestamp, AgentId, Biofilter,
        BiosphereActivity, BiosphereExposure, ContaminationLevel, CorruptionState, CurrentZone,
        Energy, Exhausted, ExtractionDepot, FaunaBehavior, FaunaHomeZone, FaunaId, FaunaStats,
        FaunaTarget, FaunaType, HarvestNoise, Integrity, InterestTimer, Inventory, InventorySlot,
        ItemType, OngoingAction, Outpost, PerceptionRange, Position, PowerGenerator,
        ProcessingStation, ResourceNodeId, StationaryTicks, ThawState, ThermalRegulator, Velocity,
        ZoneBounds, ZoneId,
    };
    use crate::ecs::resources::{
        AdaptationTrackers, CorruptionTracker, DisasterTracker, EpisodeConfigRes, EpisodeRunning,
        EventLog, GameParamsRes, LeviathanRepelTracker, LifetimeCounters, NextEntityId,
        PowerStatus, SimClock, SimRng, ThroughputTracker,
    };
    use bevy_ecs::prelude::*;

    #[test]
    fn processing_yield_uses_rust_rounding_quality_and_minimum_one() {
        let cryo_factor = ItemType::CryoCrystal.processing_yield_factor();
        assert_eq!(processed_yield_amount(5, 0.9, cryo_factor), 3);
        assert_eq!(processed_yield_amount(5, 0.8, cryo_factor), 2);

        let xeno_factor = ItemType::XenofloraSample.processing_yield_factor();
        assert_eq!(processed_yield_amount(5, 1.0, xeno_factor), 4);
        assert_eq!(processed_yield_amount(1, 0.01, xeno_factor), 1);
    }

    fn regression_config() -> EpisodeConfig {
        EpisodeConfig {
            seed: 42,
            tick_rate: 60.0,
            realtime_lock: false,
            max_ticks: Some(3600),
            game_mode: GameMode::Endurance,
            map: MapConfig {
                zones: vec![ZoneConfig {
                    zone_id: 2,
                    position: Position2D { x: 0.0, y: 0.0 },
                    initial_terrain: "thawed".to_string(),
                    initial_thaw_level: 1.0,
                }],
                routes: Vec::<RouteConfig>::new(),
            },
            thaw: ThawConfig {
                thaw_rate: 0.0,
                thaw_centers: vec![],
                acceleration: 0.0,
            },
            outpost: OutpostConfig {
                zone_id: 2,
                position: Position2D { x: 0.0, y: 0.0 },
                initial_integrity: 100.0,
                thermal: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.0,
                },
                power: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.0,
                },
                biofilter: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.0,
                },
                processing_slots: 2,
            },
            agents: AgentConfig {
                count: 2,
                spawn_zone: 2,
                initial_energy: 100.0,
                max_energy: 100.0,
                energy_regen_rate: 0.0,
                perception_range: 100.0,
                inventory_slots: 4,
                bandwidth: BandwidthConfig {
                    max: 10,
                    refill_per_tick: 1,
                },
            },
            resources: Vec::<ResourceSpawnConfig>::new(),
            fauna: FaunaConfig {
                grazer_noise_threshold: 5.0,
                grazer_pack_size_min: 2,
                grazer_pack_size_max: 6,
                stalker_stationary_threshold: 60,
                stalker_biosphere_threshold: 0.6,
                stalker_speed_multiplier: 1.2,
                stalker_pursuit_grace_ticks: 15,
                leviathan_biosphere_threshold: 0.9,
                leviathan_spawn_chance_per_tick: 0.0,
                leviathan_departure_ticks: 300,
                repel_threshold: 3,
                repel_window: 120,
                territory_radius: 30.0,
            },
            disasters: vec![],
            corruption: CorruptionConfig {
                exposure_threshold: 0.3,
                base_rate: 0.0,
                onset_threshold: 10.0,
                assimilation_rate: 0.0,
                decay_rate: 0.0,
                mimic_ceiling: 0.4,
                sabotage_ceiling: 0.8,
            },
            params: GameParams::default(),
        }
    }

    // Spawn a fresh world holding an agent that is mid-Gather (an in-flight
    // OngoingAction) but has just redispatched a Process action. No processing
    // station exists, so the Process dispatch fails its precondition. This is
    // the exact cancel-then-redispatch shape from issue #185 where two systems
    // (apply_gather cancelling the stale gather, apply_process resolving the
    // new process) both write the same agent's ActionOutcome. Returns the
    // world plus the agent entity so a caller can run the systems in a chosen
    // order and inspect the resulting outcome.
    fn cancel_then_redispatch_world() -> (World, Entity) {
        let mut world = World::new();
        world.insert_resource(GameParamsRes(GameParams::default()));
        let mut clock = SimClock::new(60.0, false);
        clock.tick = 7;
        world.insert_resource(clock);
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(PowerStatus {
            operational: true,
            comm_range_factor: 1.0,
            perception_factor: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                }),
                ActionOutcome::default(),
                crate::ecs::components::InterruptedPrior::default(),
                Inventory::new(4),
                OngoingAction {
                    action: Action::Gather { resource_node: 10 },
                    ticks_remaining: 5,
                    target_entity: None,
                    started_tick: 3,
                },
            ))
            .id();

        (world, agent)
    }

    // The observed ActionResult of a cancel-then-redispatch must be a
    // deterministic function of the declared system order, not Bevy's
    // topological tie-break (issue #185). With the production order
    // (movement, then gather, then process) apply_process runs last, so its
    // FailedPrecondition for the freshly submitted Process is what the agent
    // observes. Running the systems in the opposite order surfaces the stale
    // gather's Interrupted instead. This test pins both directions so the
    // outcome is provably order-determined and the chosen chain is locked in.
    #[test]
    fn cancel_then_redispatch_outcome_is_order_deterministic() {
        use crate::ecs::components::ActionResult;

        // Production order: movement -> gather -> process (as chained in main).
        let (mut world, agent) = cancel_then_redispatch_world();
        let mut schedule = Schedule::default();
        schedule.add_systems((apply_movement, apply_gather, apply_process).chain());
        schedule.run(&mut world);
        world.flush();
        let forward = world.get::<ActionOutcome>(agent).unwrap().result.clone();
        assert!(
            matches!(forward, ActionResult::FailedPrecondition),
            "movement->gather->process should observe the redispatched Process's \
             FailedPrecondition, got {:?}",
            forward,
        );

        // #182: even though apply_process overwrote the gather's Interrupted
        // outcome in the same tick, the interrupt survives in the
        // InterruptedPrior sidecar and is publishable for this tick.
        let prior = world
            .get::<crate::ecs::components::InterruptedPrior>(agent)
            .unwrap();
        let record = prior
            .0
            .as_ref()
            .expect("same-tick overwrite must not erase interrupted_prior");
        assert_eq!(record.kind, "gather");
        assert_eq!(record.cause, "redispatch");
        assert_eq!(
            record.ticks_elapsed, 4,
            "started tick 3, interrupted tick 7"
        );
        assert_eq!(record.recorded_tick, 7);
        assert!(
            prior.wire_for_tick(7).is_some(),
            "interrupt must be published on the tick it was recorded",
        );
        assert!(
            prior.wire_for_tick(8).is_none(),
            "interrupt must not leak into later ticks' observations",
        );

        // Reversed order surfaces a different, but equally deterministic,
        // outcome, proving the observed result depends on the declared order.
        let (mut world, agent) = cancel_then_redispatch_world();
        let mut schedule = Schedule::default();
        schedule.add_systems((apply_process, apply_gather, apply_movement).chain());
        schedule.run(&mut world);
        world.flush();
        let reversed = world.get::<ActionOutcome>(agent).unwrap().result.clone();
        assert!(
            matches!(reversed, ActionResult::Interrupted),
            "process->gather->movement should observe the cancelled gather's \
             Interrupted, got {:?}",
            reversed,
        );

        assert_ne!(
            forward.as_str(),
            reversed.as_str(),
            "the cancel-then-redispatch outcome must depend on system order; \
             the production chain pins it deterministically",
        );
    }

    #[test]
    fn power_buffer_zero_degrades_health_slowly_and_keeps_processing_online() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(tick_base);

        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(PowerStatus::default());
        world.insert_resource(EventLog::default());

        world.spawn((
            ZoneId(0),
            ThawState { level: 0.0 },
            BiosphereActivity { level: 0.0 },
        ));
        let outpost = world
            .spawn((
                Outpost,
                CurrentZone(ZoneId(0)),
                ThermalRegulator {
                    health: 100.0,
                    drain_rate: 0.0,
                    buffer: 100.0,
                    buffer_max: 100.0,
                },
                PowerGenerator {
                    health: 100.0,
                    drain_rate: 1.0,
                    buffer: 0.5,
                    buffer_max: 100.0,
                },
                Biofilter {
                    health: 100.0,
                    drain_rate: 0.0,
                    buffer: 100.0,
                    buffer_max: 100.0,
                },
                ProcessingStation {
                    slots: 2,
                    occupied: 0,
                    operational: true,
                },
                Integrity(100.0),
                ContaminationLevel(0.0),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        let power = world.get::<PowerGenerator>(outpost).unwrap();
        let station = world.get::<ProcessingStation>(outpost).unwrap();
        let power_status = world.resource::<PowerStatus>();

        assert_eq!(power.buffer, 0.0);
        // Power health degrades by SUBSYSTEM_HEALTH_DEGRADE_RATE = 1/60 per tick now,
        // not instantly to 0. After one tick of empty buffer, health should be near 100 - 1/60.
        let expected_health = 100.0 - SUBSYSTEM_HEALTH_DEGRADE_RATE;
        assert!((power.health - expected_health).abs() < 1e-5);
        assert!(power.health > 0.0);
        assert!(station.operational);
        assert!(!power_status.operational);
    }

    #[test]
    fn power_offline_still_allows_processing_but_doubles_duration() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_process);

        let params = GameParams::default();
        let base_duration = params.process_duration;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(PowerStatus {
            operational: false,
            comm_range_factor: 0.5,
            perception_factor: 0.75,
        });

        let mut inventory = Inventory::new(4);
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::CryoCrystal,
            quantity: 2,
            quality: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                }),
                ActionOutcome::default(),
                inventory,
            ))
            .id();

        world.spawn((
            Outpost,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ProcessingStation {
                slots: 2,
                occupied: 0,
                operational: true,
            },
        ));

        schedule.run(&mut world);
        world.flush();

        let ongoing = world.get::<OngoingAction>(agent).unwrap();
        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(
            ongoing.ticks_remaining,
            base_duration * POWER_OFFLINE_PROCESS_MULT
        );
        // Process dispatch tick now sets Started (was Pending pre-PR); the
        // remaining-ticks assertion above is the substantive check that the
        // power-offline duration multiplier is applied on dispatch.
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::Started
        ));
    }

    #[test]
    fn outcome_tick_is_populated_from_clock_for_apply_process() {
        // apply_process is one of the systems where outcome_tick was
        // previously hard-coded to 0 (reviewer flagged this on PR #159).
        // Drive the clock forward and assert outcome_tick reflects it.
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_process);

        world.insert_resource(GameParamsRes(GameParams::default()));
        let mut clock = SimClock::new(60.0, false);
        clock.tick = 99;
        world.insert_resource(clock);
        world.insert_resource(PowerStatus {
            operational: true,
            comm_range_factor: 1.0,
            perception_factor: 1.0,
        });

        let mut inventory = Inventory::new(4);
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::CryoCrystal,
            quantity: 2,
            quality: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                }),
                ActionOutcome::default(),
                inventory,
            ))
            .id();
        world.spawn((
            Outpost,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ProcessingStation {
                slots: 2,
                occupied: 0,
                operational: true,
            },
        ));

        schedule.run(&mut world);
        world.flush();

        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(
            outcome.outcome_tick, 99,
            "apply_process should set outcome_tick from clock.tick (was 0 before fix)",
        );
    }

    #[test]
    fn collapsed_power_rejects_outpost_fuelrod_deposit_but_depot_still_accepts_it() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_deposit);

        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(ThroughputTracker::default());

        let mut inventory = Inventory::new(2);
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::FuelRod,
            quantity: 3,
            quality: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Exhausted(false),
                ActionBuffer(Action::Deposit { target: 0, slot: 0 }),
                ActionOutcome::default(),
                inventory,
            ))
            .id();

        world.spawn((
            Outpost,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ThermalRegulator {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
            PowerGenerator {
                health: 0.0,
                drain_rate: 0.0,
                buffer: 0.0,
                buffer_max: 100.0,
            },
            Biofilter {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
            ExtractionDepot {
                heat_cells: 0,
                fuel_rods: 0,
                filter_compound: 0,
            },
        ));

        schedule.run(&mut world);
        world.flush();

        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        let inventory = world.get::<Inventory>(agent).unwrap();
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::FailedPrecondition
        ));
        assert_eq!(
            outcome.detail.as_deref(),
            Some("power subsystem permanently collapsed")
        );
        assert!(inventory.slots[0].is_some());

        world.get_mut::<ActionBuffer>(agent).unwrap().0 = Action::Deposit { target: 1, slot: 0 };
        schedule.run(&mut world);
        world.flush();

        let success = {
            let outcome = world.get::<ActionOutcome>(agent).unwrap();
            matches!(
                outcome.result,
                crate::ecs::components::ActionResult::Success
            )
        };
        let inventory_empty = {
            let inventory = world.get::<Inventory>(agent).unwrap();
            inventory.slots[0].is_none()
        };
        let depot_fuel_rods = {
            let mut depot_query = world.query::<&ExtractionDepot>();
            depot_query.single(&world).unwrap().fuel_rods
        };
        assert!(success);
        assert!(inventory_empty);
        assert_eq!(depot_fuel_rods, 3);
    }

    #[test]
    fn terminal_team_loss_triggers_when_all_agents_are_unrecoverable() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(check_episode_end);

        let config = regression_config();
        world.insert_resource(EpisodeConfigRes(config));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(ThroughputTracker::default());
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(CorruptionTracker::default());
        world.insert_resource(AdaptationTrackers::default());
        world.insert_resource(LeviathanRepelTracker::default());
        world.insert_resource(DisasterTracker::default());
        world.insert_resource(EpisodeRunning(true));

        world.spawn((
            Outpost,
            Integrity(100.0),
            ThermalRegulator {
                health: 0.0,
                drain_rate: 0.0,
                buffer: 0.0,
                buffer_max: 100.0,
            },
        ));

        world.spawn((
            AgentId(0),
            ActionTimestamp(0),
            Energy {
                current: 0.0,
                max: 100.0,
                regen_rate: 0.0,
            },
            CorruptionState::Clean,
        ));
        world.spawn((
            AgentId(1),
            ActionTimestamp(0),
            Energy {
                current: 50.0,
                max: 100.0,
                regen_rate: 0.0,
            },
            CorruptionState::Assimilated,
        ));

        schedule.run(&mut world);
        world.flush();

        assert!(!world.resource::<EpisodeRunning>().0);
        assert!(world.contains_resource::<crate::scoring::EpisodeOutcome>());
    }

    #[test]
    fn stalker_disengages_after_pursuit_grace_when_target_moves() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(tick_fauna);

        let mut config = regression_config();
        config.fauna.stalker_stationary_threshold = 3;
        config.fauna.stalker_pursuit_grace_ticks = 2;
        config.fauna.stalker_speed_multiplier = 1.2;
        let mut params = config.params.clone();
        params.movement_speed = 4.0;

        world.insert_resource(EpisodeConfigRes(config));
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(SimRng::new(42));
        world.insert_resource(NextEntityId(1));
        world.insert_resource(EventLog::default());
        world.insert_resource(LeviathanRepelTracker::default());

        let zone = ZoneId(2);
        world.spawn((
            zone,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ZoneBounds,
            BiosphereActivity { level: 1.0 },
            HarvestNoise { level: 0.0 },
        ));
        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 12.0, y: 0.0 }),
                CurrentZone(zone),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                ActionBuffer(Action::Noop),
                StationaryTicks(3),
                PerceptionRange(100.0),
                BiosphereExposure::default(),
            ))
            .id();
        let stalker = world
            .spawn((
                FaunaId(7),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Velocity(Position2D::default()),
                CurrentZone(zone),
                FaunaType::Stalker,
                FaunaBehavior::Hunting,
                FaunaStats {
                    speed_multiplier: 1.2,
                    damage: 25.0,
                    perception_range: 80.0,
                },
                FaunaTarget(Some(agent)),
                FaunaHomeZone(zone),
                InterestTimer(2),
            ))
            .id();

        for step in 0..4 {
            if step == 0 {
                world.get_mut::<StationaryTicks>(agent).unwrap().0 = 0;
            }
            world.get_mut::<Position>(agent).unwrap().0.x += 10.0;
            schedule.run(&mut world);
            world.flush();
        }

        let behavior = *world.get::<FaunaBehavior>(stalker).unwrap();
        let energy = world.get::<Energy>(agent).unwrap();
        assert!(matches!(
            behavior,
            FaunaBehavior::Retreating | FaunaBehavior::Lurking
        ));
        assert_eq!(energy.current, 100.0);
    }

    #[test]
    fn delayed_solo_reaction_still_allows_stalker_contact() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(tick_fauna);

        let mut config = regression_config();
        config.fauna.stalker_stationary_threshold = 3;
        config.fauna.stalker_pursuit_grace_ticks = 2;
        config.fauna.stalker_speed_multiplier = 1.2;
        let mut params = config.params.clone();
        params.movement_speed = 4.0;

        world.insert_resource(EpisodeConfigRes(config));
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(SimRng::new(42));
        world.insert_resource(NextEntityId(1));
        world.insert_resource(EventLog::default());
        world.insert_resource(LeviathanRepelTracker::default());

        let zone = ZoneId(2);
        world.spawn((
            zone,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ZoneBounds,
            BiosphereActivity { level: 1.0 },
            HarvestNoise { level: 0.0 },
        ));
        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 8.0, y: 0.0 }),
                CurrentZone(zone),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                ActionBuffer(Action::Noop),
                StationaryTicks(3),
                PerceptionRange(100.0),
                BiosphereExposure::default(),
            ))
            .id();
        world.spawn((
            FaunaId(8),
            Position(Position2D { x: 0.0, y: 0.0 }),
            Velocity(Position2D::default()),
            CurrentZone(zone),
            FaunaType::Stalker,
            FaunaBehavior::Hunting,
            FaunaStats {
                speed_multiplier: 1.2,
                damage: 25.0,
                perception_range: 80.0,
            },
            FaunaTarget(Some(agent)),
            FaunaHomeZone(zone),
            InterestTimer(2),
        ));

        schedule.run(&mut world);
        world.flush();
        schedule.run(&mut world);
        world.flush();

        let energy = world.get::<Energy>(agent).unwrap();
        assert!(energy.current < energy.max);
    }

    fn spawn_outpost_with_buffers(
        world: &mut World,
        thermal_buffer: f32,
        power_buffer: f32,
        biofilter_buffer: f32,
    ) -> Entity {
        world.spawn((
            ZoneId(0),
            ThawState { level: 0.0 },
            BiosphereActivity { level: 0.0 },
        ));
        world
            .spawn((
                Outpost,
                CurrentZone(ZoneId(0)),
                ThermalRegulator {
                    health: 100.0,
                    drain_rate: 0.0,
                    buffer: thermal_buffer,
                    buffer_max: 100.0,
                },
                PowerGenerator {
                    health: 100.0,
                    drain_rate: 0.0,
                    buffer: power_buffer,
                    buffer_max: 100.0,
                },
                Biofilter {
                    health: 100.0,
                    drain_rate: 0.0,
                    buffer: biofilter_buffer,
                    buffer_max: 100.0,
                },
                ProcessingStation {
                    slots: 2,
                    occupied: 0,
                    operational: true,
                },
                Integrity(100.0),
                ContaminationLevel(0.0),
            ))
            .id()
    }

    #[test]
    fn integrity_stable_when_all_subsystems_healthy() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(tick_base);
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(PowerStatus::default());
        world.insert_resource(EventLog::default());
        let outpost = spawn_outpost_with_buffers(&mut world, 100.0, 100.0, 100.0);

        for _ in 0..100 {
            schedule.run(&mut world);
            world.flush();
        }

        let integrity = world.get::<Integrity>(outpost).unwrap();
        assert!((integrity.0 - 100.0).abs() < 1e-4);
    }

    #[test]
    fn integrity_drain_is_quadratic_in_offline_count() {
        use crate::systems::simulation::{COLD_DAMAGE_RATE, OFFLINE_INTEGRITY_DRAIN_UNIT};

        // Each configuration: (thermal_buffer, power_buffer, biofilter_buffer, expected_drain_per_tick).
        // COLD_DAMAGE_RATE is added on top when thermal is offline. Contamination feedback is 0
        // on the first tick because contamination starts at 0.
        let cases = [
            (
                0.0,
                100.0,
                100.0,
                OFFLINE_INTEGRITY_DRAIN_UNIT + COLD_DAMAGE_RATE,
            ),
            (100.0, 0.0, 100.0, OFFLINE_INTEGRITY_DRAIN_UNIT),
            (100.0, 100.0, 0.0, OFFLINE_INTEGRITY_DRAIN_UNIT),
            (
                0.0,
                0.0,
                100.0,
                4.0 * OFFLINE_INTEGRITY_DRAIN_UNIT + COLD_DAMAGE_RATE,
            ),
            (
                0.0,
                100.0,
                0.0,
                4.0 * OFFLINE_INTEGRITY_DRAIN_UNIT + COLD_DAMAGE_RATE,
            ),
            (100.0, 0.0, 0.0, 4.0 * OFFLINE_INTEGRITY_DRAIN_UNIT),
            (
                0.0,
                0.0,
                0.0,
                9.0 * OFFLINE_INTEGRITY_DRAIN_UNIT + COLD_DAMAGE_RATE,
            ),
        ];

        for (thermal_buf, power_buf, biofilter_buf, expected_drain) in cases {
            let mut world = World::new();
            let mut schedule = Schedule::default();
            schedule.add_systems(tick_base);
            world.insert_resource(SimClock::new(60.0, false));
            world.insert_resource(GameParamsRes(GameParams::default()));
            world.insert_resource(PowerStatus::default());
            world.insert_resource(EventLog::default());
            let outpost =
                spawn_outpost_with_buffers(&mut world, thermal_buf, power_buf, biofilter_buf);

            schedule.run(&mut world);
            world.flush();

            let integrity = world.get::<Integrity>(outpost).unwrap();
            let actual_drain = 100.0 - integrity.0;
            assert!(
                (actual_drain - expected_drain).abs() < 1e-5,
                "buffers=({thermal_buf},{power_buf},{biofilter_buf}) expected drain {expected_drain} got {actual_drain}"
            );
        }
    }

    #[test]
    fn fuelrod_deposit_succeeds_while_power_health_is_recovering() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_deposit);

        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(ThroughputTracker::default());

        let mut inventory = Inventory::new(2);
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::FuelRod,
            quantity: 4,
            quality: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Exhausted(false),
                ActionBuffer(Action::Deposit { target: 0, slot: 0 }),
                ActionOutcome::default(),
                inventory,
            ))
            .id();

        let outpost = world
            .spawn((
                Outpost,
                Position(Position2D { x: 0.0, y: 0.0 }),
                ThermalRegulator {
                    health: 100.0,
                    drain_rate: 0.0,
                    buffer: 100.0,
                    buffer_max: 100.0,
                },
                PowerGenerator {
                    health: 50.0,
                    drain_rate: 0.0,
                    buffer: 0.0,
                    buffer_max: 100.0,
                },
                Biofilter {
                    health: 100.0,
                    drain_rate: 0.0,
                    buffer: 100.0,
                    buffer_max: 100.0,
                },
                ExtractionDepot {
                    heat_cells: 0,
                    fuel_rods: 0,
                    filter_compound: 0,
                },
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::Success
        ));
        let power = world.get::<PowerGenerator>(outpost).unwrap();
        assert!(power.buffer > 0.0);
        let inventory = world.get::<Inventory>(agent).unwrap();
        assert!(inventory.slots[0].is_none());
    }

    #[test]
    fn outcome_tick_is_populated_from_clock_for_apply_deposit() {
        // Drive clock forward to a distinctive non-zero value before
        // dispatching deposit. apply_deposit reads clock.tick when
        // setting outcome_tick; a regression to outcome_tick: 0 would
        // fail this assertion.
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_deposit);

        world.insert_resource(GameParamsRes(GameParams::default()));
        let mut clock = SimClock::new(60.0, false);
        clock.tick = 137;
        world.insert_resource(clock);
        world.insert_resource(ThroughputTracker::default());

        let mut inventory = Inventory::new(2);
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::FuelRod,
            quantity: 4,
            quality: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Exhausted(false),
                ActionBuffer(Action::Deposit { target: 0, slot: 0 }),
                ActionOutcome::default(),
                inventory,
            ))
            .id();
        world.spawn((
            Outpost,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ThermalRegulator {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
            PowerGenerator {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 0.0,
                buffer_max: 100.0,
            },
            Biofilter {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
            ExtractionDepot {
                heat_cells: 0,
                fuel_rods: 0,
                filter_compound: 0,
            },
        ));

        schedule.run(&mut world);
        world.flush();

        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert!(matches!(
            outcome.result,
            crate::ecs::components::ActionResult::Success
        ));
        assert_eq!(
            outcome.outcome_tick, 137,
            "apply_deposit should set outcome_tick from clock.tick (was 0 before fix)",
        );
    }

    #[test]
    fn energy_regen_runs_at_quarter_rate_when_thermal_offline() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(crate::systems::simulation::tick_energy);
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(GameParamsRes(GameParams::default()));

        let zone = ZoneId(0);
        world.spawn((
            Outpost,
            CurrentZone(zone),
            ThermalRegulator {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 0.0,
                buffer_max: 100.0,
            },
            ContaminationLevel(0.0),
        ));
        let regen_rate = 10.0;
        let agent = world
            .spawn((
                AgentId(0),
                CurrentZone(zone),
                Energy {
                    current: 50.0,
                    max: 100.0,
                    regen_rate,
                },
                Exhausted(false),
                BiosphereExposure::default(),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        let energy = world.get::<Energy>(agent).unwrap();
        let expected = 50.0 + regen_rate * THERMAL_OFFLINE_REGEN_MULT;
        assert!((energy.current - expected).abs() < 1e-5);
    }

    #[test]
    fn energy_regen_runs_at_full_rate_when_thermal_ok() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(crate::systems::simulation::tick_energy);
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(GameParamsRes(GameParams::default()));

        let zone = ZoneId(0);
        world.spawn((
            Outpost,
            CurrentZone(zone),
            ThermalRegulator {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
            ContaminationLevel(0.0),
        ));
        let regen_rate = 10.0;
        let agent = world
            .spawn((
                AgentId(0),
                CurrentZone(zone),
                Energy {
                    current: 50.0,
                    max: 100.0,
                    regen_rate,
                },
                Exhausted(false),
                BiosphereExposure::default(),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        let energy = world.get::<Energy>(agent).unwrap();
        let expected = 50.0 + regen_rate;
        assert!((energy.current - expected).abs() < 1e-5);
    }

    // Outpost energy regen is a property of being inside the outpost zone
    // (docs/rulebook.md, Energy). CurrentZone is the legacy zone tracker and
    // keeps the zone the agent most recently left while it is OnRoute, so a
    // regen check keyed on CurrentZone paid the outpost rate for the whole
    // outbound leg (rebuttal/runs/audit_model_v1, probe_move trace). The
    // agent below drives one round trip with the production movement ->
    // energy order and must lose exactly the movement cost on every route
    // tick and in the remote zone, then regain the outpost rate from the
    // tick it re-enters the outpost zone.
    #[test]
    fn energy_does_not_regenerate_while_agent_is_on_a_route() {
        use crate::ecs::components::{
            AgentLocation, BaseTraversalCost, RouteEndpoints, RouteId, RouteLength, Terrain,
            Traversable, TraversalCost,
        };

        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems((apply_movement, crate::systems::simulation::tick_energy).chain());

        // Route length 10 at speed 2.5: progress 0.25 per tick, 4 ticks per
        // leg, every intermediate progress value exactly representable.
        let mut params = GameParams::default();
        params.movement_speed = 2.5;
        params.base_move_cost = 1.0;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(SimClock::new(60.0, false));

        let outpost_zone = ZoneId(0);
        let remote_zone = ZoneId(1);
        let outpost_pos = Position2D { x: 0.0, y: 0.0 };
        let remote_pos = Position2D { x: 10.0, y: 0.0 };
        world.spawn((
            outpost_zone,
            Position(outpost_pos),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            remote_zone,
            Position(remote_pos),
            ZoneBounds,
            Terrain::Thawed,
        ));
        world.spawn((
            RouteId(1),
            RouteEndpoints(outpost_zone, remote_zone),
            Traversable(true),
            Terrain::Thawed,
            BaseTraversalCost(1.0),
            TraversalCost(1.0),
            RouteLength(10.0),
        ));
        world.spawn((
            Outpost,
            CurrentZone(outpost_zone),
            ThermalRegulator {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
            ContaminationLevel(0.0),
        ));

        let initial_energy = 50.0;
        let regen_rate = 10.0;
        let agent = world
            .spawn((
                AgentId(0),
                Position(outpost_pos),
                Velocity(Position2D::default()),
                CurrentZone(outpost_zone),
                AgentLocation::InZone(outpost_zone),
                Energy {
                    current: initial_energy,
                    max: 100.0,
                    regen_rate,
                },
                Exhausted(false),
                ActionBuffer(Action::Move { target: remote_pos }),
                ActionOutcome::default(),
                BiosphereExposure::default(),
            ))
            .id();

        let energy_of = |world: &World| world.get::<Energy>(agent).unwrap().current;
        let spent_of = |world: &World| world.resource::<LifetimeCounters>().total_energy_spent;
        let location_of = |world: &World| *world.get::<AgentLocation>(agent).unwrap();

        // Outbound leg: three ticks on the route, arrival on the fourth. None
        // of them is inside the outpost zone, so energy must track the
        // movement cost exactly with no regen credited.
        for tick in 1..=4 {
            schedule.run(&mut world);
            world.flush();
            let location = location_of(&world);
            if tick < 4 {
                assert!(
                    matches!(location, AgentLocation::OnRoute { .. }),
                    "tick {tick}: expected OnRoute, got {location:?}"
                );
            } else {
                assert!(
                    location.is_in_zone(remote_zone),
                    "tick {tick}: expected arrival in zone 1, got {location:?}"
                );
            }
            let expected = initial_energy - spent_of(&world);
            assert!(
                (energy_of(&world) - expected).abs() < 1e-4,
                "tick {tick} ({location:?}): energy {} but only {} spent from {}; \
                 regen must not apply outside the outpost zone",
                energy_of(&world),
                spent_of(&world),
                initial_energy
            );
        }
        assert!(
            energy_of(&world) < initial_energy - 1.0,
            "the outbound leg must cost energy: {} from {}",
            energy_of(&world),
            initial_energy
        );

        // Return leg: three route ticks with no regen, then arrival in the
        // outpost zone on the fourth tick, where the outpost rate applies
        // again in the same tick (tick_energy runs after apply_movement).
        world.get_mut::<ActionBuffer>(agent).unwrap().0 = Action::Move {
            target: outpost_pos,
        };
        for tick in 5..=7 {
            schedule.run(&mut world);
            world.flush();
            let location = location_of(&world);
            assert!(
                matches!(location, AgentLocation::OnRoute { .. }),
                "tick {tick}: expected OnRoute on the return leg, got {location:?}"
            );
            let expected = initial_energy - spent_of(&world);
            assert!(
                (energy_of(&world) - expected).abs() < 1e-4,
                "tick {tick} (return leg): energy {} but only {} spent from {}",
                energy_of(&world),
                spent_of(&world),
                initial_energy
            );
        }
        let before_arrival = energy_of(&world);
        schedule.run(&mut world);
        world.flush();
        assert!(
            location_of(&world).is_in_zone(outpost_zone),
            "tick 8: expected arrival in the outpost zone, got {:?}",
            location_of(&world)
        );
        let expected = initial_energy - spent_of(&world) + regen_rate;
        assert!(
            (energy_of(&world) - expected).abs() < 1e-4,
            "tick 8 (arrival at outpost): energy {} expected {}",
            energy_of(&world),
            expected
        );
        assert!(energy_of(&world) > before_arrival);

        // Idle in the outpost zone: full regen, no movement.
        world.get_mut::<ActionBuffer>(agent).unwrap().0 = Action::Noop;
        let before_idle = energy_of(&world);
        schedule.run(&mut world);
        world.flush();
        assert!((energy_of(&world) - (before_idle + regen_rate)).abs() < 1e-4);
    }

    #[test]
    fn process_tick_down_halves_when_power_offline_mid_action() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_process);

        let params = GameParams::default();
        let base_duration = params.process_duration;
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(PowerStatus::default());

        let mut inventory = Inventory::new(4);
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::CryoCrystal,
            quantity: 2,
            quality: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                }),
                ActionOutcome::default(),
                inventory,
            ))
            .id();

        world.spawn((
            Outpost,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ProcessingStation {
                slots: 2,
                occupied: 0,
                operational: true,
            },
        ));

        // Tick 0: start the process with power operational. Start uses the base duration.
        schedule.run(&mut world);
        world.flush();
        let ongoing = world.get::<OngoingAction>(agent).unwrap();
        assert_eq!(ongoing.ticks_remaining, base_duration);

        // Flip power to offline mid-process. Subsequent ticks should only decrement every
        // other tick (when clock.tick is even).
        world.resource_mut::<PowerStatus>().operational = false;

        for _ in 0..4 {
            let ticks_before = world.get::<OngoingAction>(agent).unwrap().ticks_remaining;
            let clock_tick = world.resource::<SimClock>().tick;
            schedule.run(&mut world);
            world.flush();
            world.resource_mut::<SimClock>().tick += 1;
            let ticks_after = world.get::<OngoingAction>(agent).unwrap().ticks_remaining;
            let expected_delta = if clock_tick.is_multiple_of(2) { 1 } else { 0 };
            assert_eq!(
                ticks_before - ticks_after,
                expected_delta,
                "at clock.tick={clock_tick}, ticks_remaining decrement should be {expected_delta}"
            );
        }
    }

    // #160: a failed action must be consumed from the ActionBuffer so it does
    // not silently re-fire on the next tick with a fresh (stale-looking)
    // failure outcome.
    #[test]
    fn failed_deposit_is_consumed_and_does_not_refire_next_tick() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_deposit);

        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(ThroughputTracker::default());

        // Empty inventory: the deposit fails its slot precondition.
        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Exhausted(false),
                ActionBuffer(Action::Deposit { target: 0, slot: 0 }),
                ActionOutcome::default(),
                Inventory::new(2),
            ))
            .id();

        world.spawn((
            Outpost,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ThermalRegulator {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
            PowerGenerator {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
            Biofilter {
                health: 100.0,
                drain_rate: 0.0,
                buffer: 100.0,
                buffer_max: 100.0,
            },
        ));

        schedule.run(&mut world);
        world.flush();

        {
            let outcome = world.get::<ActionOutcome>(agent).unwrap();
            assert_eq!(outcome.result.as_str(), "failed_precondition");
            let first_outcome_tick = outcome.outcome_tick;
            assert!(
                matches!(world.get::<ActionBuffer>(agent).unwrap().0, Action::Noop),
                "failed deposit must consume the action buffer",
            );

            // Next tick: nothing should re-execute; the outcome is untouched.
            world.resource_mut::<SimClock>().tick += 1;
            schedule.run(&mut world);
            world.flush();
            let outcome = world.get::<ActionOutcome>(agent).unwrap();
            assert_eq!(
                outcome.outcome_tick, first_outcome_tick,
                "consumed action re-fired on the tick after its failure",
            );
        }
    }

    // #40: the ProcessingStation occupied counter is live. With a single
    // slot, a second agent's Process is rejected with FailedPrecondition
    // while the first is in flight, and occupied returns to 0 once the
    // first completes.
    #[test]
    fn processing_slot_exhaustion_binds_and_occupancy_releases_on_completion() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_process);

        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(PowerStatus {
            operational: true,
            comm_range_factor: 1.0,
            perception_factor: 1.0,
        });

        let spawn_agent = |world: &mut World, id: u32| {
            let mut inventory = Inventory::new(4);
            inventory.slots[0] = Some(InventorySlot {
                item_type: ItemType::CryoCrystal,
                quantity: 2,
                quality: 1.0,
            });
            world
                .spawn((
                    AgentId(id),
                    Position(Position2D { x: 0.0, y: 0.0 }),
                    Energy {
                        current: 100.0,
                        max: 100.0,
                        regen_rate: 0.0,
                    },
                    Exhausted(false),
                    ActionBuffer(Action::Process {
                        input_slot: 0,
                        station: 0,
                        building_material: false,
                    }),
                    ActionOutcome::default(),
                    inventory,
                ))
                .id()
        };
        let first = spawn_agent(&mut world, 0);
        let second = spawn_agent(&mut world, 1);

        let outpost = world
            .spawn((
                Outpost,
                Position(Position2D { x: 0.0, y: 0.0 }),
                ProcessingStation {
                    slots: 1,
                    occupied: 0,
                    operational: true,
                },
            ))
            .id();

        // Tick 0: the first agent claims the only slot; the second is
        // rejected in the same tick.
        schedule.run(&mut world);
        world.flush();

        let first_result = world.get::<ActionOutcome>(first).unwrap().result.as_str();
        let second_result = world.get::<ActionOutcome>(second).unwrap().result.as_str();
        let (started, rejected) = match (first_result, second_result) {
            ("started", _) => (first, second),
            (_, "started") => (second, first),
            other => panic!("expected exactly one started process, got {:?}", other),
        };
        assert_eq!(
            world.get::<ActionOutcome>(started).unwrap().result.as_str(),
            "started"
        );
        assert_eq!(
            world
                .get::<ActionOutcome>(rejected)
                .unwrap()
                .result
                .as_str(),
            "failed_precondition",
        );
        assert_eq!(
            world
                .get::<ActionOutcome>(rejected)
                .unwrap()
                .detail
                .as_deref(),
            Some("all processing slots occupied"),
        );
        assert_eq!(world.get::<ProcessingStation>(outpost).unwrap().occupied, 1);

        // Run the process to completion.
        let duration = GameParams::default().process_duration;
        for _ in 0..duration {
            world.resource_mut::<SimClock>().tick += 1;
            schedule.run(&mut world);
            world.flush();
        }
        assert_eq!(
            world.get::<ActionOutcome>(started).unwrap().result.as_str(),
            "success",
        );
        assert!(world.get::<OngoingAction>(started).is_none());
        assert_eq!(
            world.get::<ProcessingStation>(outpost).unwrap().occupied,
            0,
            "occupied must return to 0 after completion",
        );
    }

    // #160: the Exhausted result is a failure path like any other; the
    // queued command must be consumed so it does not re-fire (and get
    // re-penalized) every tick of the exhaustion, nor auto-resume when
    // exhaustion ends.
    #[test]
    fn exhausted_process_is_consumed_and_does_not_refire_next_tick() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_process);

        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(PowerStatus {
            operational: true,
            comm_range_factor: 1.0,
            perception_factor: 1.0,
        });

        let mut inventory = Inventory::new(4);
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::CryoCrystal,
            quantity: 2,
            quality: 1.0,
        });
        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 0.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(true),
                ActionBuffer(Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                }),
                ActionOutcome::default(),
                inventory,
            ))
            .id();
        world.spawn((
            Outpost,
            Position(Position2D { x: 0.0, y: 0.0 }),
            ProcessingStation {
                slots: 2,
                occupied: 0,
                operational: true,
            },
        ));

        schedule.run(&mut world);
        world.flush();

        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(outcome.result.as_str(), "exhausted");
        let first_outcome_tick = outcome.outcome_tick;
        assert!(
            matches!(world.get::<ActionBuffer>(agent).unwrap().0, Action::Noop),
            "exhausted process must consume the action buffer",
        );

        world.resource_mut::<SimClock>().tick += 1;
        schedule.run(&mut world);
        world.flush();
        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(
            outcome.outcome_tick, first_outcome_tick,
            "exhausted process re-fired on the tick after its failure",
        );
    }

    // #182: a successfully starting Gather displaces an in-flight Process
    // whose own cancel arm never fires (by the time apply_process runs, the
    // OngoingAction is already Gather). The displacement must still record
    // interrupted_prior for the process on that tick, exactly once.
    #[test]
    fn displacing_gather_start_records_interrupted_prior_for_process() {
        use crate::ecs::components::{
            Accessible, InterruptedPrior, NodeHarvestNoise, ResourceNodeId, ResourceNodeType,
            ResourceQuality, ResourceQuantity, ResourceType,
        };
        use crate::systems::simulation::apply_gather;

        let mut world = World::new();
        let mut schedule = Schedule::default();
        // Production subset of the #185 chain order.
        schedule.add_systems((apply_gather, apply_process).chain());

        world.insert_resource(GameParamsRes(GameParams::default()));
        let mut clock = SimClock::new(60.0, false);
        clock.tick = 7;
        world.insert_resource(clock);
        world.insert_resource(PowerStatus {
            operational: true,
            comm_range_factor: 1.0,
            perception_factor: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                // Freshly dispatched gather whose preconditions all pass.
                ActionBuffer(Action::Gather { resource_node: 10 }),
                ActionOutcome::default(),
                InterruptedPrior::default(),
                Inventory::new(4),
                OngoingAction {
                    action: Action::Process {
                        input_slot: 0,
                        station: 0,
                        building_material: false,
                    },
                    ticks_remaining: 12,
                    target_entity: None,
                    started_tick: 2,
                },
            ))
            .id();
        world.spawn((
            ResourceNodeId(10),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ResourceNodeType(ResourceType::GeothermalOre),
            ResourceQuantity {
                current: 20.0,
                max: 20.0,
                regen_rate: 0.0,
            },
            ResourceQuality(0.8),
            Accessible(true),
            NodeHarvestNoise(1.0),
            CurrentZone(ZoneId(0)),
        ));

        schedule.run(&mut world);
        world.flush();

        // The published outcome is the new gather's Started result.
        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(outcome.result.as_str(), "started");
        assert_eq!(outcome.action_executed.action_type, "gather");
        let ongoing = world.get::<OngoingAction>(agent).unwrap();
        assert!(matches!(ongoing.action, Action::Gather { .. }));

        // The displaced process is recorded for this tick, exactly once.
        let prior = world.get::<InterruptedPrior>(agent).unwrap();
        let record = prior
            .0
            .as_ref()
            .expect("displacement must record interrupted_prior");
        assert_eq!(record.kind, "process");
        assert_eq!(record.cause, "redispatch");
        assert_eq!(record.ticks_elapsed, 5, "started tick 2, displaced tick 7");
        assert_eq!(record.recorded_tick, 7);
        assert!(prior.wire_for_tick(7).is_some());
        assert!(prior.wire_for_tick(8).is_none());
    }

    // #40: an interrupted process releases its slot.
    #[test]
    fn processing_slot_released_on_interrupt() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_process);

        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(PowerStatus {
            operational: true,
            comm_range_factor: 1.0,
            perception_factor: 1.0,
        });

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                // Redispatch: the buffer no longer holds the ongoing Process.
                ActionBuffer(Action::Noop),
                ActionOutcome::default(),
                Inventory::new(4),
                OngoingAction {
                    action: Action::Process {
                        input_slot: 0,
                        station: 0,
                        building_material: false,
                    },
                    ticks_remaining: 10,
                    target_entity: None,
                    started_tick: 0,
                },
            ))
            .id();
        let outpost = world
            .spawn((
                Outpost,
                Position(Position2D { x: 0.0, y: 0.0 }),
                ProcessingStation {
                    slots: 1,
                    occupied: 1,
                    operational: true,
                },
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        assert!(world.get::<OngoingAction>(agent).is_none());
        assert_eq!(
            world.get::<ProcessingStation>(outpost).unwrap().occupied,
            0,
            "occupied must be released when the process is interrupted",
        );
    }

    // #160: the movement helpers now receive the ActionBuffer and consume the
    // Move command on their failure paths.
    #[test]
    fn failed_move_is_consumed_and_does_not_refire_next_tick() {
        use crate::ecs::components::AgentLocation;

        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_movement);

        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(LifetimeCounters::default());
        world.insert_resource(SimClock::new(60.0, false));

        // Two zones with no route between them: the Move fails pathfinding.
        world.spawn((
            ZoneId(1),
            Position(Position2D { x: 0.0, y: 0.0 }),
            ZoneBounds,
            crate::ecs::components::Terrain::Thawed,
        ));
        world.spawn((
            ZoneId(2),
            Position(Position2D { x: 100.0, y: 0.0 }),
            ZoneBounds,
            crate::ecs::components::Terrain::Thawed,
        ));

        let agent = world
            .spawn((
                AgentId(0),
                Position(Position2D { x: 0.0, y: 0.0 }),
                Velocity(Position2D::default()),
                CurrentZone(ZoneId(1)),
                AgentLocation::InZone(ZoneId(1)),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Move {
                    target: Position2D { x: 100.0, y: 0.0 },
                }),
                ActionOutcome::default(),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(outcome.result.as_str(), "failed_precondition");
        let first_outcome_tick = outcome.outcome_tick;
        assert!(
            matches!(world.get::<ActionBuffer>(agent).unwrap().0, Action::Noop),
            "failed move must consume the action buffer",
        );

        world.resource_mut::<SimClock>().tick += 1;
        schedule.run(&mut world);
        world.flush();
        let outcome = world.get::<ActionOutcome>(agent).unwrap();
        assert_eq!(
            outcome.outcome_tick, first_outcome_tick,
            "consumed move re-fired on the tick after its failure",
        );
    }

    // Fixture for the thaw drain-ramp / zone-unlock regression test. Two point
    // zones both start frozen; a single thaw center sits at the outpost so both
    // zones ramp up over the run. One resource node in zone 2 is gated behind
    // requires_thaw_level 0.5, and zone 2 thaws past 0.5 during the run.
    fn thaw_ramp_config() -> EpisodeConfig {
        EpisodeConfig {
            seed: 42,
            tick_rate: 60.0,
            realtime_lock: false,
            max_ticks: Some(20000),
            game_mode: GameMode::Endurance,
            map: MapConfig {
                zones: vec![
                    ZoneConfig {
                        zone_id: 1,
                        position: Position2D { x: 0.0, y: 0.0 },
                        initial_terrain: "frozen".to_string(),
                        initial_thaw_level: 0.0,
                    },
                    ZoneConfig {
                        zone_id: 2,
                        position: Position2D { x: 10.0, y: 0.0 },
                        initial_terrain: "frozen".to_string(),
                        initial_thaw_level: 0.0,
                    },
                ],
                routes: Vec::<RouteConfig>::new(),
            },
            thaw: ThawConfig {
                // Production-scale ramp: a small base rate plus acceleration that
                // dominates late, matching the escalating-drain thaw episodes.
                thaw_rate: 8.3e-6,
                thaw_centers: vec![ThawCenter {
                    position: Position2D { x: 0.0, y: 0.0 },
                    intensity: 1.0,
                }],
                acceleration: 1.4e-8,
            },
            outpost: OutpostConfig {
                zone_id: 1,
                position: Position2D { x: 0.0, y: 0.0 },
                initial_integrity: 100.0,
                // Small drains against a full buffer so the buffer never clamps
                // at zero over the run and the per-tick drain equals
                // drain_rate * drain_multiplier exactly.
                thermal: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.002,
                },
                power: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.001,
                },
                biofilter: SubsystemConfig {
                    initial_buffer: 100.0,
                    buffer_max: 100.0,
                    drain_rate: 0.001,
                },
                processing_slots: 2,
            },
            agents: AgentConfig {
                count: 1,
                spawn_zone: 1,
                initial_energy: 100.0,
                max_energy: 100.0,
                energy_regen_rate: 0.0,
                perception_range: 100.0,
                inventory_slots: 4,
                bandwidth: BandwidthConfig {
                    max: 10,
                    refill_per_tick: 1,
                },
            },
            resources: vec![ResourceSpawnConfig {
                zone_id: 2,
                resource_type: "geothermal_ore".to_string(),
                quantity_max: 100.0,
                quality: 1.0,
                regen_rate: 0.0,
                requires_thaw_level: 0.5,
                degrade_at_thaw_level: None,
                harvest_noise: 0.0,
            }],
            fauna: FaunaConfig {
                grazer_noise_threshold: 5.0,
                grazer_pack_size_min: 2,
                grazer_pack_size_max: 6,
                stalker_stationary_threshold: 60,
                stalker_biosphere_threshold: 0.6,
                stalker_speed_multiplier: 1.2,
                stalker_pursuit_grace_ticks: 15,
                leviathan_biosphere_threshold: 0.9,
                leviathan_spawn_chance_per_tick: 0.0,
                leviathan_departure_ticks: 300,
                repel_threshold: 3,
                repel_window: 120,
                territory_radius: 30.0,
            },
            disasters: vec![],
            corruption: CorruptionConfig {
                exposure_threshold: 0.3,
                base_rate: 0.0,
                onset_threshold: 10.0,
                assimilation_rate: 0.0,
                decay_rate: 0.0,
                mimic_ceiling: 0.4,
                sabotage_ceiling: 0.8,
            },
            params: GameParams::default(),
        }
    }

    // Regression guard for the thaw ramp, which before this was only exercised at
    // the endpoints thaw 0.0 and thaw 1.0. It pins two intermediate behaviours:
    //   (a) tick_base scales subsystem-buffer drain by its
    //       `drain_multiplier = 1.0 + thaw_progress * 0.5` (see the `let
    //       drain_multiplier` line in tick_base) as mean zone thaw rises, and
    //   (b) tick_resources flips a requires_thaw_level-0.5 node from inaccessible
    //       to accessible on the tick its zone thaw first reaches 0.5 (see the
    //       `thaw_level >= requires_thaw.0` line in tick_resources).
    #[test]
    fn thaw_ramp_scales_drain_and_unlocks_gated_node() {
        let mut world = World::new();
        world.insert_resource(EpisodeConfigRes(thaw_ramp_config()));
        world.insert_resource(GameParamsRes(GameParams::default()));
        world.insert_resource(NextEntityId(1));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(EventLog::default());
        world.insert_resource(PowerStatus::default());

        let mut startup = Schedule::default();
        startup.add_systems(spawn_world);
        startup.run(&mut world);
        world.flush();

        // tick_base reads thaw AFTER advance_thaw has run this tick, so the
        // per-tick order is advance_thaw -> tick_resources -> tick_base.
        let mut schedule = Schedule::default();
        schedule.add_systems((advance_thaw, tick_resources, tick_base).chain());

        let outpost = world
            .query_filtered::<Entity, With<Outpost>>()
            .single(&world)
            .expect("exactly one outpost");
        let node = world
            .query_filtered::<Entity, With<ResourceNodeId>>()
            .single(&world)
            .expect("exactly one resource node");

        // Gate starts closed: zone 2 begins frozen (thaw 0.0 < 0.5).
        assert!(
            !world.get::<Accessible>(node).unwrap().0,
            "a requires_thaw_level 0.5 node must start inaccessible in a frozen zone",
        );

        // Mirror tick_base: mean thaw over all ZoneBounds zones. With two zones,
        // f32 addition order does not matter, so this matches the value tick_base
        // uses for the same tick exactly.
        fn mean_zone_thaw(world: &mut World) -> f32 {
            let mut q = world.query_filtered::<&ThawState, With<ZoneBounds>>();
            let levels: Vec<f32> = q.iter(&*world).map(|t| t.level).collect();
            levels.iter().sum::<f32>() / levels.len() as f32
        }
        fn zone2_thaw(world: &mut World) -> f32 {
            let mut q = world.query::<(&ZoneId, &ThawState)>();
            q.iter(&*world)
                .find_map(|(id, t)| (id.0 == 2).then_some(t.level))
                .expect("zone 2 exists")
        }

        // Mirror tick_base's drain_multiplier = 1.0 + thaw_progress * 0.5.
        let drain_multiplier = |mean: f32| 1.0 + mean * 0.5;

        let early_tick: u64 = 100;
        // 11000 ticks matches the escalating-drain episode length; zone 2 crosses
        // 0.5 near tick ~8300 and mean thaw reaches 0.40 near tick ~7000, both
        // well inside this bound.
        let total_ticks: u64 = 11000;

        let mut early: Option<(f32, f32)> = None; // (per-tick drain, mean thaw)
        let mut late: Option<(f32, f32)> = None;
        let mut unlock_before: Option<bool> = None;
        let mut unlock_after: Option<bool> = None;
        let mut crossed_tick: Option<u64> = None;

        for tick in 1..=total_ticks {
            world.resource_mut::<SimClock>().tick = tick;

            let z2_before = zone2_thaw(&mut world);
            let acc_before = world.get::<Accessible>(node).unwrap().0;
            let buf_before = world.get::<ThermalRegulator>(outpost).unwrap().buffer;

            schedule.run(&mut world);
            world.flush();

            let z2_after = zone2_thaw(&mut world);
            let acc_after = world.get::<Accessible>(node).unwrap().0;
            let buf_after = world.get::<ThermalRegulator>(outpost).unwrap().buffer;
            let drain = buf_before - buf_after;
            let mean = mean_zone_thaw(&mut world);

            if tick == early_tick {
                early = Some((drain, mean));
            }
            // First tick whose mean thaw gives a clear, still-sub-saturation
            // multiplier (~1.20). Threshold-based so it does not depend on the
            // exact ramp arithmetic.
            if late.is_none() && mean >= 0.40 {
                late = Some((drain, mean));
            }
            // Record the exact tick zone 2 crosses 0.5 and the node's unlock.
            if crossed_tick.is_none() && z2_before < 0.5 && z2_after >= 0.5 {
                crossed_tick = Some(tick);
                unlock_before = Some(acc_before);
                unlock_after = Some(acc_after);
            }
        }

        // (b) The gated node unlocks exactly as its zone crosses 0.5.
        assert!(
            crossed_tick.is_some(),
            "zone 2 must thaw past 0.5 within {total_ticks} ticks",
        );
        assert_eq!(
            unlock_before,
            Some(false),
            "node must still be inaccessible entering the tick zone 2 crosses 0.5",
        );
        assert_eq!(
            unlock_after,
            Some(true),
            "node must become accessible on the tick zone 2 thaw reaches 0.5",
        );

        // (a) Per-tick drain grows with the thaw ramp by the drain multiplier.
        let (early_drain, early_mean) = early.expect("early-tick drain captured");
        let (late_drain, late_mean) = late.expect("late-tick drain captured");
        assert!(
            late_drain > early_drain,
            "late-tick drain {late_drain} must exceed early-tick drain {early_drain}",
        );

        let measured_ratio = late_drain / early_drain;
        let expected_ratio = drain_multiplier(late_mean) / drain_multiplier(early_mean);
        // The ramp must be a real, substantial increase, not a rounding wobble:
        // late mean ~0.40 gives a multiplier ratio of about 1.20.
        assert!(
            expected_ratio > 1.15,
            "expected drain-multiplier ratio {expected_ratio} should reflect a \
             substantial thaw rise (early mean {early_mean}, late mean {late_mean})",
        );
        // The measured drain ratio must track the drain-multiplier ratio within a
        // tight band; while the buffer stays positive, drain == drain_rate *
        // multiplier, so the two ratios coincide up to f32 error.
        let rel_err = (measured_ratio - expected_ratio).abs() / expected_ratio;
        assert!(
            rel_err < 0.01,
            "late/early drain ratio {measured_ratio} must match the drain-multiplier \
             ratio {expected_ratio} within 1% (relative error {rel_err})",
        );

        // The buffer must stay positive so the ratio reflects the multiplier and
        // not a clamp at zero.
        assert!(
            world.get::<ThermalRegulator>(outpost).unwrap().buffer > 0.0,
            "thermal buffer must not deplete during the ramp",
        );
    }
}
