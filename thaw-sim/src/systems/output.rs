use bevy_ecs::prelude::*;

use crate::config::Position2D;
use crate::ecs::components::*;
use crate::ecs::resources::*;
use crate::net::protocol::*;
use crate::net::{self, ZmqSockets};
use crate::systems::simulation::distance;

fn can_offer_zone_actions(location: &AgentLocation) -> bool {
    location.in_zone().is_some()
}

/// Snapshotted route state for a single tick, indexed by position for
/// proximity-based visibility filtering. Populated by `snapshot_routes`
/// and read by `export_observations`. Lives as a resource so the two
/// systems don't need to share a query.
#[derive(Resource, Default)]
pub struct RouteSnapshotCache {
    /// (zone_a_center, zone_b_center, VisibleRoute) tuples.
    pub entries: Vec<(Position2D, Position2D, VisibleRoute)>,
}

/// Rebuild the route snapshot cache once per tick.
#[allow(clippy::type_complexity)]
pub fn snapshot_routes(
    mut cache: ResMut<RouteSnapshotCache>,
    zones: Query<(&ZoneId, &Position), With<ZoneBounds>>,
    routes: Query<
        (
            &RouteId,
            &RouteEndpoints,
            &Traversable,
            &Terrain,
            &RouteThawState,
        ),
        (With<RouteId>, Without<ZoneBounds>),
    >,
) {
    let zone_center_by_id: std::collections::HashMap<u32, Position2D> =
        zones.iter().map(|(id, pos)| (id.0, pos.0)).collect();
    cache.entries.clear();
    for (rid, endpoints, trav, terrain, rthaw) in routes.iter() {
        let Some(pa) = zone_center_by_id.get(&endpoints.0.0).copied() else {
            continue;
        };
        let Some(pb) = zone_center_by_id.get(&endpoints.1.0).copied() else {
            continue;
        };
        cache.entries.push((
            pa,
            pb,
            VisibleRoute {
                route_id: rid.0,
                zone_a: endpoints.0.0,
                zone_b: endpoints.1.0,
                traversable: trav.0,
                terrain: terrain.as_str().to_string(),
                thaw_level: rthaw.level,
            },
        ));
    }
}

/// Publish per-agent observations to the ZMQ PUB socket.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn export_observations(
    clock: Res<SimClock>,
    sockets: Res<ZmqSockets>,
    params: Res<GameParamsRes>,
    config: Res<EpisodeConfigRes>,
    power_status: Res<PowerStatus>,
    mut rng: ResMut<SimRng>,
    agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            &Velocity,
            &CurrentZone,
            &AgentLocation,
            &Energy,
            &Exhausted,
            &PerceptionRange,
            &ActionBuffer,
            &ActionOutcome,
            &BandwidthBudget,
            &BiosphereExposure,
            &CorruptionState,
            // Nested to stay within the query tuple arity limit.
            (&Inventory, Option<&InterruptedPrior>),
        ),
        With<AgentId>,
    >,
    zones: Query<
        (
            &ZoneId,
            &Position,
            &Terrain,
            &ThawState,
            &BiosphereActivity,
            &HarvestNoise,
            &CommInterference,
        ),
        With<ZoneBounds>,
    >,
    resource_nodes: Query<
        (
            &ResourceNodeId,
            &Position,
            &CurrentZone,
            &ResourceNodeType,
            &ResourceQuantity,
            &ResourceQuality,
            &Accessible,
        ),
        (With<ResourceNodeId>, Without<AgentId>),
    >,
    outpost: Query<(
        &Outpost,
        &Position,
        &ThermalRegulator,
        &PowerGenerator,
        &Biofilter,
        &ProcessingStation,
        &Integrity,
        &ContaminationLevel,
        Option<&ExtractionDepot>,
    )>,
    gathering_agents: Query<(&AgentId, &ActionBuffer, Option<&OngoingAction>), With<AgentId>>,
    fauna_query: Query<
        (
            &FaunaId,
            &Position,
            &CurrentZone,
            &FaunaType,
            &FaunaBehavior,
            &FaunaTarget,
            Option<&RepelAccumulator>,
        ),
        (With<FaunaId>, Without<AgentId>),
    >,
    structure_query: Query<
        (&StructureId, &Position, &Structure, &CurrentZone),
        (With<StructureId>, Without<AgentId>, Without<FaunaId>),
    >,
    event_resources: (
        Res<RouteSnapshotCache>,
        Res<DisasterEvents>,
        ResMut<EventLog>,
    ),
    mut inboxes: Query<(&AgentId, &mut MessageInbox), With<AgentId>>,
) {
    use rand::Rng;
    let (route_snapshot, disaster_events, mut event_log) = event_resources;

    // Build set of zones containing a leviathan
    let leviathan_zones: std::collections::HashSet<u32> = fauna_query
        .iter()
        .filter(|(_, _, _, ft, _, _, _)| **ft == FaunaType::Leviathan)
        .map(|(_, _, cz, _, _, _, _)| cz.0.0)
        .collect();

    // Build Entity -> AgentId lookup for fauna target resolution
    let entity_to_agent: std::collections::HashMap<Entity, u32> = agents
        .iter()
        .map(|(entity, aid, _, _, _, _, _, _, _, _, _, _, _, _, _)| (entity, aid.0))
        // (last element is the nested (inventory, interrupted_prior) pair)
        .collect();

    // Collect all fauna data for visibility checks
    let all_fauna: Vec<(
        u32,
        Position2D,
        u32,
        &FaunaType,
        &FaunaBehavior,
        Option<u32>,
    )> = fauna_query
        .iter()
        .map(|(fid, fpos, fzone, ftype, fbehavior, ftarget, _)| {
            let apparent_target = ftarget
                .0
                .and_then(|target_entity| entity_to_agent.get(&target_entity).copied());
            (fid.0, fpos.0, fzone.0.0, ftype, fbehavior, apparent_target)
        })
        .collect();

    // Zones containing an operational CommRelay, for the comm-range
    // computation shared with message delivery (#30).
    let comm_relay_zones: std::collections::HashSet<u32> = structure_query
        .iter()
        .filter(|(_, _, s, _)| s.structure_type == StructureType::CommRelay && s.operational)
        .map(|(_, _, _, cz)| cz.0.0)
        .collect();

    // Collect all structure data for visibility and available actions
    let all_structures: Vec<(u32, Position2D, String, f32, f32, bool)> = structure_query
        .iter()
        .map(|(sid, pos, s, _)| {
            let type_str = match s.structure_type {
                StructureType::FieldStation => "FieldStation",
                StructureType::CommRelay => "CommRelay",
            };
            let health_frac = if s.max_health > 0.0 {
                s.health / s.max_health
            } else {
                0.0
            };
            (
                sid.0,
                pos.0,
                type_str.to_string(),
                health_frac,
                s.max_health,
                s.operational,
            )
        })
        .collect();

    // Collect disaster events as JSON values
    let disaster_event_values: Vec<serde_json::Value> = disaster_events
        .events_this_tick
        .iter()
        .map(|(id, effect, zones)| {
            serde_json::json!({
                "disaster_id": id,
                "effect": effect,
                "zones": zones,
            })
        })
        .collect();

    // Drain non-disaster events from the EventLog
    let sim_event_values: Vec<serde_json::Value> = event_log
        .events
        .drain(..)
        .map(|ev| {
            serde_json::json!({
                "event_type": ev.event_type,
                "zone": ev.zone,
                "detail": ev.detail,
            })
        })
        .collect();

    // Build zone interference lookup for comm range calculation
    let zone_interference: std::collections::HashMap<u32, f32> = zones
        .iter()
        .map(|(id, _, _, _, _, _, ci)| (id.0, ci.factor))
        .collect();

    // Collect all zone data; per-agent filtering applied below.
    let all_zone_data: Vec<(u32, Position2D, VisibleZone)> = zones
        .iter()
        .map(|(id, zpos, terrain, thaw, bio, noise, _ci)| {
            (
                id.0,
                zpos.0,
                VisibleZone {
                    zone_id: id.0,
                    terrain: terrain.as_str().to_string(),
                    thaw_level: thaw.level,
                    biosphere_activity: bio.level,
                    has_leviathan: leviathan_zones.contains(&id.0),
                    noise_level: noise.level,
                },
            )
        })
        .collect();

    // Route snapshot is built each tick by snapshot_routes (runs before this
    // system); read the cached list directly for per-agent perception filtering.
    let all_route_data: &[(Position2D, Position2D, VisibleRoute)] = &route_snapshot.entries;

    // Collect outpost info for can_process / can_deposit checks
    let outpost_info: Option<(Position2D, u32, u32, bool, bool)> =
        outpost
            .iter()
            .next()
            .map(|(_, pos, _th, _pw, _bf, ps, _int, _cont, depot)| {
                (
                    pos.0,
                    ps.slots,
                    ps.occupied,
                    ps.operational,
                    depot.is_some(),
                )
            });

    let base_status = build_base_status(&outpost, &config.0, clock.tick);

    // Collect all agent positions for visible_agents computation
    let all_agents: Vec<(u32, Position2D, String, bool)> = agents
        .iter()
        .map(
            |(_, id, pos, _, _, _, _, exhausted, _, action, _, _, _, _, _)| {
                let action_str = match &action.0 {
                    Action::Noop => "idle",
                    Action::Move { .. } => "moving",
                    Action::Gather { .. } => "gathering",
                    Action::Process { .. } => "processing",
                    Action::Deposit { .. } => "depositing",
                    Action::Build { .. } => "building",
                    Action::Repair { .. } => "repairing",
                    Action::Repel { .. } => "repelling",
                    Action::SendMessage { .. } => "idle",
                };
                (id.0, pos.0, action_str.to_string(), exhausted.0)
            },
        )
        .collect();

    // Collect all resource node data for visibility checks
    let all_nodes: Vec<(u64, Position2D, u32, &str, f32, f32, f32, f32, bool)> = resource_nodes
        .iter()
        .map(|(id, pos, zone, rtype, qty, quality, accessible)| {
            let type_str = match rtype.0 {
                ResourceType::GeothermalOre => "GeothermalOre",
                ResourceType::CryoCrystal => "CryoCrystal",
                ResourceType::XenofloraSample => "XenofloraSample",
            };
            (
                id.0 as u64,
                pos.0,
                zone.0.0,
                type_str,
                qty.current,
                qty.max,
                qty.regen_rate,
                quality.0,
                accessible.0,
            )
        })
        .collect();

    // Build map of which agent is gathering which node
    let mut node_gatherer: std::collections::HashMap<u64, u32> = std::collections::HashMap::new();
    for (aid, action_buf, ongoing) in gathering_agents.iter() {
        if let Action::Gather { resource_node } = &action_buf.0
            && ongoing.is_some()
        {
            node_gatherer.insert(*resource_node, aid.0);
        }
    }

    // Drain inbox messages per agent for inclusion in observations
    let mut inbox_messages: std::collections::HashMap<u32, Vec<MessageWire>> =
        std::collections::HashMap::new();
    for (aid, mut inbox) in inboxes.iter_mut() {
        if !inbox.messages.is_empty() {
            let wire_msgs: Vec<MessageWire> = inbox
                .messages
                .drain(..)
                .map(|m| MessageWire {
                    sender: m.sender,
                    tick: m.tick,
                    payload: serde_json::to_value(&m.payload).unwrap_or_default(),
                })
                .collect();
            inbox_messages.insert(aid.0, wire_msgs);
        }
    }

    let gather_range = params.0.gather_range;
    for (
        _entity,
        agent_id,
        pos,
        vel,
        zone,
        location,
        energy,
        exhausted,
        perception,
        _action_buffer,
        action_outcome,
        bandwidth,
        exposure,
        corruption,
        (inventory, interrupted_prior),
    ) in agents.iter()
    {
        // Effective perception accounts for power status
        let effective_perception = perception.0 * power_status.perception_factor;
        // Build inventory wire
        let inventory_wire: Vec<InventorySlotWire> = inventory
            .slots
            .iter()
            .enumerate()
            .map(|(i, slot)| match slot {
                Some(s) => InventorySlotWire {
                    slot_index: i as u32,
                    item_type: Some(format!("{:?}", s.item_type)),
                    quantity: s.quantity,
                    quality: s.quality,
                },
                None => InventorySlotWire {
                    slot_index: i as u32,
                    item_type: None,
                    quantity: 0,
                    quality: 0.0,
                },
            })
            .collect();

        // Self state
        let location_info = match location {
            AgentLocation::InZone(z) => AgentLocationInfo::in_zone(z.0),
            AgentLocation::OnRoute {
                route, progress, ..
            } => AgentLocationInfo::on_route(route.0, *progress),
        };
        let self_state = SelfState {
            position: pos.0,
            velocity: vel.0,
            energy: energy.current,
            max_energy: energy.max,
            is_exhausted: exhausted.0,
            location: location_info,
            current_zone: zone.0.0,
            bandwidth_remaining: bandwidth.remaining,
            biosphere_exposure: exposure.level,
            corruption_phase: corruption.phase_name().to_string(),
            inventory: inventory_wire,
            zone_terrain: all_zone_data
                .iter()
                .find(|(zid, _, _)| *zid == zone.0.0)
                .map(|(_, _, vz)| vz.terrain.clone())
                .unwrap_or_else(|| "unknown".to_string()),
            zone_thaw_level: all_zone_data
                .iter()
                .find(|(zid, _, _)| *zid == zone.0.0)
                .map(|(_, _, vz)| vz.thaw_level)
                .unwrap_or(0.0),
            zone_biosphere_activity: all_zone_data
                .iter()
                .find(|(zid, _, _)| *zid == zone.0.0)
                .map(|(_, _, vz)| vz.biosphere_activity)
                .unwrap_or(0.0),
        };

        // Visible zones: only zones whose center is within effective perception range
        let visible_zones: Vec<VisibleZone> = all_zone_data
            .iter()
            .filter(|(_, zcenter, _)| distance(&pos.0, zcenter) <= effective_perception)
            .map(|(_, _, vz)| vz.clone())
            .collect();

        // Visible routes: routes where either endpoint zone's center is within
        // perception range. Agents on a route are close to their route's endpoints.
        let visible_routes: Vec<VisibleRoute> = all_route_data
            .iter()
            .filter(|(pa, pb, _)| {
                distance(&pos.0, pa) <= effective_perception
                    || distance(&pos.0, pb) <= effective_perception
            })
            .map(|(_, _, vr)| vr.clone())
            .collect();

        // Visible agents: other agents within perception range
        let visible_agents: Vec<VisibleAgent> = all_agents
            .iter()
            .filter(|(id, other_pos, _, _)| {
                *id != agent_id.0 && distance(&pos.0, other_pos) <= effective_perception
            })
            .map(|(id, other_pos, action_str, is_exhausted)| VisibleAgent {
                agent_id: *id,
                position: *other_pos,
                apparent_action: action_str.clone(),
                is_exhausted: *is_exhausted,
            })
            .collect();

        // Visible resources: within perception range, with quantity noise
        let visible_resources: Vec<VisibleResource> = all_nodes
            .iter()
            .filter(|(_, node_pos, _, _, _, _, _, _, _)| {
                distance(&pos.0, node_pos) <= effective_perception
            })
            .map(
                |(
                    node_id,
                    node_pos,
                    zone_id,
                    rtype,
                    quantity,
                    quantity_max,
                    regen_rate,
                    quality,
                    accessible,
                )| {
                    let dist = distance(&pos.0, node_pos);
                    // Noise factor: 0 at distance 0, 0.3 at max perception range
                    let noise_factor = if effective_perception > 0.0 {
                        (dist / effective_perception) * 0.3
                    } else {
                        0.0
                    };
                    // Apply noise to quantity and quality estimates
                    let noise_offset: f32 = if noise_factor > 0.0 {
                        rng.0.random_range(-noise_factor..noise_factor)
                    } else {
                        0.0
                    };
                    let est_quantity = (*quantity * (1.0 + noise_offset)).max(0.0);
                    let est_quality = (*quality * (1.0 + noise_offset * 0.5)).clamp(0.0, 1.0);

                    VisibleResource {
                        node_id: *node_id,
                        position: *node_pos,
                        resource_type: rtype.to_string(),
                        estimated_quantity: est_quantity,
                        estimated_quality: est_quality,
                        accessible: *accessible && !leviathan_zones.contains(zone_id),
                        being_gathered_by: node_gatherer.get(node_id).copied(),
                        zone_id: Some(*zone_id),
                        quantity_max: Some(*quantity_max),
                        regen_rate: Some(*regen_rate),
                    }
                },
            )
            .collect();

        // Range alone is insufficient for zone-scoped actions: while an agent
        // is just outside an endpoint on a route it can still be within the
        // Euclidean gather/interact radius, but apply_gather/apply_deposit
        // correctly reject it until AgentLocation::InZone.  Keep the exported
        // affordances executable-now rather than advertising those doomed
        // calls near route endpoints.
        let in_zone = can_offer_zone_actions(location);

        // can_gather: in a zone, accessible node within range, quantity, empty slot
        let has_empty_slot = inventory.has_empty_slot();
        let can_gather: Vec<GatherTarget> = if in_zone && has_empty_slot && !exhausted.0 {
            all_nodes
                .iter()
                .filter(|(_, node_pos, zone_id, _, quantity, _, _, _, accessible)| {
                    *accessible
                        && !leviathan_zones.contains(zone_id)
                        && *quantity > 0.0
                        && distance(&pos.0, node_pos) <= gather_range
                })
                .map(
                    |(node_id, node_pos, _, rtype, quantity, _, _, quality, _)| {
                        let dist = distance(&pos.0, node_pos);
                        let noise_factor = if effective_perception > 0.0 {
                            (dist / effective_perception) * 0.3
                        } else {
                            0.0
                        };
                        let noise_offset: f32 = if noise_factor > 0.0 {
                            rng.0.random_range(-noise_factor..noise_factor)
                        } else {
                            0.0
                        };

                        GatherTarget {
                            node_id: *node_id,
                            resource_type: rtype.to_string(),
                            position: *node_pos,
                            estimated_quantity: (*quantity * (1.0 + noise_offset)).max(0.0),
                            estimated_quality: (*quality * (1.0 + noise_offset * 0.5))
                                .clamp(0.0, 1.0),
                        }
                    },
                )
                .collect()
        } else {
            vec![]
        };

        // can_process: find processing stations in range with open slots, list inventory slots with raw resources
        let interact_range = params.0.interact_range;
        let can_process: Vec<ProcessTarget> = if !exhausted.0 {
            if let Some((outpost_pos, total_slots, occupied, operational, _has_depot)) =
                outpost_info
            {
                if operational
                    && occupied < total_slots
                    && distance(&pos.0, &outpost_pos) <= interact_range
                {
                    let processable_slots: Vec<u32> = inventory
                        .slots
                        .iter()
                        .enumerate()
                        .filter(|(_, s)| s.as_ref().is_some_and(|item| item.item_type.is_raw()))
                        .map(|(i, _)| i as u32)
                        .collect();
                    if !processable_slots.is_empty() {
                        vec![ProcessTarget {
                            station_id: 0, // outpost station id
                            position: outpost_pos,
                            open_slots: total_slots - occupied,
                            processable_inventory_slots: processable_slots,
                        }]
                    } else {
                        vec![]
                    }
                } else {
                    vec![]
                }
            } else {
                vec![]
            }
        } else {
            vec![]
        };

        // can_deposit: find outpost/depot in range, list which inventory slots hold items the target accepts
        let can_deposit: Vec<DepositTarget> =
            if let Some((outpost_pos, _total, _occ, _op, has_depot)) = outpost_info {
                if in_zone && distance(&pos.0, &outpost_pos) <= interact_range {
                    let mut targets = vec![];

                    // Outpost subsystem buffers accept processed goods
                    let depositable_subsystem: Vec<u32> = inventory
                        .slots
                        .iter()
                        .enumerate()
                        .filter(|(_, s)| {
                            s.as_ref().is_some_and(|item| item.item_type.is_processed())
                        })
                        .map(|(i, _)| i as u32)
                        .collect();
                    if !depositable_subsystem.is_empty() {
                        targets.push(DepositTarget {
                            target_id: 0, // outpost
                            target_type: "outpost".to_string(),
                            position: outpost_pos,
                            accepts: vec![
                                "HeatCell".to_string(),
                                "FuelRod".to_string(),
                                "FilterCompound".to_string(),
                            ],
                            depositable_inventory_slots: depositable_subsystem.clone(),
                        });
                    }

                    // Extraction depot accepts processed goods for stockpiling
                    if has_depot && !depositable_subsystem.is_empty() {
                        targets.push(DepositTarget {
                            target_id: 1, // depot
                            target_type: "extraction_depot".to_string(),
                            position: outpost_pos,
                            accepts: vec![
                                "HeatCell".to_string(),
                                "FuelRod".to_string(),
                                "FilterCompound".to_string(),
                            ],
                            depositable_inventory_slots: depositable_subsystem,
                        });
                    }

                    targets
                } else {
                    vec![]
                }
            } else {
                vec![]
            };

        // Visible fauna: stalkers only visible if within 30% of perception range
        // or in Attacking/Retreating state
        let visible_fauna: Vec<VisibleFauna> = all_fauna
            .iter()
            .filter(|(_, fpos, _, ftype, fbehavior, _)| {
                let dist = distance(&pos.0, fpos);
                if dist > effective_perception {
                    return false;
                }
                match ftype {
                    FaunaType::Stalker => {
                        let visibility_range = effective_perception * 0.3;
                        dist <= visibility_range
                            || **fbehavior == FaunaBehavior::Attacking
                            || **fbehavior == FaunaBehavior::Retreating
                    }
                    _ => true,
                }
            })
            .map(|(fid, fpos, fzone, ftype, fbehavior, target)| {
                let type_str = match ftype {
                    FaunaType::Grazer => "grazer",
                    FaunaType::Stalker => "stalker",
                    FaunaType::Leviathan => "leviathan",
                };
                let behavior_str = match fbehavior {
                    FaunaBehavior::Dormant => "dormant",
                    FaunaBehavior::Patrolling => "patrolling",
                    FaunaBehavior::Alert => "alert",
                    FaunaBehavior::Hunting => "hunting",
                    FaunaBehavior::Attacking => "attacking",
                    FaunaBehavior::Retreating => "retreating",
                    FaunaBehavior::Lurking => "lurking",
                };
                VisibleFauna {
                    fauna_id: *fid,
                    position: *fpos,
                    current_zone: *fzone,
                    fauna_type: type_str.to_string(),
                    behavior_state: behavior_str.to_string(),
                    apparent_target: *target,
                }
            })
            .collect();

        // can_repel: check if agent is in a zone with a leviathan
        let agent_zone_id = zone.0.0;
        let can_repel = if leviathan_zones.contains(&agent_zone_id) {
            let fauna_cfg = &config.0.fauna;
            // Find the leviathan's repel accumulator for this zone
            let mut current_points = 0u32;
            let mut ticks_remaining = None;
            for (_, _, cz, ft, _, _, accum_opt) in fauna_query.iter() {
                if *ft == FaunaType::Leviathan && cz.0.0 == agent_zone_id {
                    if let Some(accum) = accum_opt {
                        // Count distinct contributors within the window
                        let valid: Vec<_> = accum
                            .contributors
                            .iter()
                            .filter(|(_, tick)| clock.tick.saturating_sub(*tick) < accum.window)
                            .collect();
                        current_points = valid.len() as u32;
                        // Ticks remaining in oldest contribution's window
                        if let Some((_, oldest_tick)) = valid.first() {
                            let elapsed = clock.tick.saturating_sub(*oldest_tick);
                            ticks_remaining = Some((accum.window.saturating_sub(elapsed)) as u32);
                        }
                    }
                    break;
                }
            }
            Some(RepelInfo {
                in_leviathan_zone: true,
                leviathan_zone: Some(agent_zone_id),
                current_repel_points: current_points,
                repel_threshold: fauna_cfg.repel_threshold,
                ticks_remaining_in_window: ticks_remaining,
            })
        } else {
            None
        };

        // Compute can_send_message: bandwidth remaining and agents in comm
        // range. Uses the same effective-range computation as message
        // delivery (min-route-distance floor, relay bonus) so the
        // observation cannot report peers unreachable when delivery would
        // succeed (#30).
        let agent_zone_interference = zone_interference.get(&zone.0.0).copied().unwrap_or(0.0);
        let effective_comm_range = crate::systems::communication::effective_comm_range(
            &config.0,
            &params.0,
            &power_status,
            agent_zone_interference,
            comm_relay_zones.contains(&zone.0.0),
        );
        let agents_in_comm_range: Vec<u32> = all_agents
            .iter()
            .filter(|(id, other_pos, _, _)| {
                *id != agent_id.0 && distance(&pos.0, other_pos) <= effective_comm_range
            })
            .map(|(id, _, _, _)| *id)
            .collect();
        let can_send_message = Some(SendMessageInfo {
            bandwidth_remaining: bandwidth.remaining,
            agents_in_comm_range,
        });

        // Visible structures: within perception range
        let visible_structures: Vec<VisibleStructure> = all_structures
            .iter()
            .filter(|(_, spos, _, _, _, _)| distance(&pos.0, spos) <= effective_perception)
            .map(
                |(sid, spos, stype, health_frac, _, operational)| VisibleStructure {
                    structure_id: *sid,
                    position: *spos,
                    structure_type: stype.clone(),
                    health_fraction: *health_frac,
                    operational: *operational,
                },
            )
            .collect();

        // can_build: check if agent has BuildingMaterial in inventory
        let can_build = if !exhausted.0 {
            let material_count: u32 = inventory
                .slots
                .iter()
                .filter_map(|s| s.as_ref())
                .filter(|item| item.item_type == ItemType::BuildingMaterial)
                .map(|item| item.quantity)
                .sum();
            let has_materials = material_count > 0;
            let buildable = vec![
                BuildableInfo {
                    structure_type: "FieldStation".to_string(),
                    material_cost: 3,
                    can_afford: material_count >= 3,
                },
                BuildableInfo {
                    structure_type: "CommRelay".to_string(),
                    material_cost: 1,
                    can_afford: material_count >= 1,
                },
            ];
            Some(BuildInfo {
                has_materials,
                material_quantity: material_count,
                buildable,
            })
        } else {
            None
        };

        // can_repair: structures within interact_range with health < max
        let can_repair: Vec<RepairTarget> = if !exhausted.0 {
            let has_repair_material = inventory.slots.iter().any(|s| {
                s.as_ref().is_some_and(|item| {
                    item.item_type == ItemType::BuildingMaterial && item.quantity > 0
                })
            });
            if has_repair_material {
                all_structures
                    .iter()
                    .filter(|(_, spos, _, health_frac, _, _)| {
                        distance(&pos.0, spos) <= interact_range && *health_frac < 1.0
                    })
                    .map(|(sid, spos, stype, health_frac, _, _)| RepairTarget {
                        structure_id: *sid,
                        structure_type: stype.clone(),
                        position: *spos,
                        health_fraction: *health_frac,
                    })
                    .collect()
            } else {
                vec![]
            }
        } else {
            vec![]
        };

        // Add field stations to can_process
        let mut can_process_with_stations = can_process;
        if !exhausted.0 {
            let processable_slots: Vec<u32> = inventory
                .slots
                .iter()
                .enumerate()
                .filter(|(_, s)| s.as_ref().is_some_and(|item| item.item_type.is_raw()))
                .map(|(i, _)| i as u32)
                .collect();
            if !processable_slots.is_empty() {
                for (sid, spos, stype, _health_frac, _, operational) in &all_structures {
                    if *stype == "FieldStation"
                        && *operational
                        && distance(&pos.0, spos) <= interact_range
                    {
                        // Check if station has open slots (we approximate from health_frac > 0)
                        can_process_with_stations.push(ProcessTarget {
                            station_id: *sid as u64,
                            position: *spos,
                            open_slots: 1,
                            processable_inventory_slots: processable_slots.clone(),
                        });
                    }
                }
            }
        }

        // Collect received messages for this agent
        let agent_messages = inbox_messages.remove(&agent_id.0).unwrap_or_default();

        // Filter disaster events by perception range
        let agent_zone_id = zone.0.0;
        let mut filtered_events: Vec<serde_json::Value> = disaster_event_values
            .iter()
            .filter(|ev| {
                let event_zones = ev
                    .get("zones")
                    .and_then(|v| v.as_array())
                    .map(|arr| {
                        arr.iter()
                            .filter_map(|z| z.as_u64().map(|n| n as u32))
                            .collect::<Vec<_>>()
                    })
                    .unwrap_or_default();
                if event_zones.contains(&agent_zone_id) {
                    return true;
                }
                for (zid, zpos, _, _, _, _, _) in zones.iter() {
                    if event_zones.contains(&zid.0)
                        && distance(&pos.0, &zpos.0) <= effective_perception
                    {
                        return true;
                    }
                }
                false
            })
            .cloned()
            .collect();

        // Include non-disaster sim events filtered by perception range
        for ev in &sim_event_values {
            let event_zone = ev.get("zone").and_then(|v| v.as_u64()).map(|n| n as u32);
            let visible = match event_zone {
                Some(ez) if ez == agent_zone_id => true,
                Some(ez) => {
                    // Check if the event's zone center is within perception range
                    all_zone_data.iter().any(|(zid, zcenter, _)| {
                        *zid == ez && distance(&pos.0, zcenter) <= effective_perception
                    })
                }
                None => true, // Events without a zone are always visible
            };
            if visible {
                filtered_events.push(ev.clone());
            }
        }

        let obs = Observation {
            tick: clock.tick,
            sim_time: clock.sim_time,
            self_state: Some(self_state),
            last_action_outcome: Some(ActionOutcomeWire {
                action_submitted: ActionSummaryWire {
                    action_type: action_outcome.action_submitted.action_type.clone(),
                    target: action_outcome.action_submitted.target,
                },
                action_executed: ActionSummaryWire {
                    action_type: action_outcome.action_executed.action_type.clone(),
                    target: action_outcome.action_executed.target,
                },
                result: action_outcome.result.as_str().to_string(),
                detail: action_outcome.detail.clone(),
                outcome_tick: action_outcome.outcome_tick,
                // Published only on the tick the interrupt was recorded; the
                // sidecar survives same-tick outcome overwrites (#182, #185).
                interrupted_prior: interrupted_prior
                    .and_then(|prior| prior.wire_for_tick(clock.tick)),
            }),
            available_actions: AvailableActions {
                can_move: true,
                can_gather,
                can_process: can_process_with_stations,
                can_deposit,
                can_repel,
                can_send_message,
                can_build,
                can_repair,
            },
            visible_agents,
            visible_zones,
            visible_routes,
            visible_resources,
            visible_fauna,
            visible_structures,
            base_status: base_status.clone(),
            messages: agent_messages,
            events: filtered_events,
        };

        let payload = net::serialize(&obs, sockets.use_json);
        let msg = net::build_obs_message(agent_id.0, clock.tick, &payload);

        if let Err(e) = sockets.obs_pub.send(&msg, zmq::DONTWAIT)
            && e != zmq::Error::EAGAIN
        {
            eprintln!("thaw: obs pub send error: {}", e);
        }
    }
}

/// Publish global state to the ZMQ state PUB socket.
pub fn export_global_state(
    clock: Res<SimClock>,
    sockets: Res<ZmqSockets>,
    zones: Query<&ThawState, With<ZoneId>>,
    agents: Query<&AgentId>,
    outpost: Query<&Integrity, With<Outpost>>,
    fauna_query: Query<&FaunaId>,
    disaster_tracker: Res<DisasterTracker>,
) {
    let zone_count = zones.iter().count() as f32;
    let thaw_progress = if zone_count > 0.0 {
        zones.iter().map(|t| t.level).sum::<f32>() / zone_count
    } else {
        0.0
    };

    let base_integrity = outpost.iter().next().map(|i| i.0).unwrap_or(0.0);

    let active_disasters: Vec<String> = disaster_tracker
        .active_temporary
        .iter()
        .map(|d| format!("{} zones={:?}", d.effect_type, d.zones))
        .collect();

    let state = GlobalState {
        tick: clock.tick,
        sim_time: clock.sim_time,
        base_integrity,
        thaw_progress,
        agent_count: agents.iter().count() as u32,
        active_disasters,
        fauna_count: fauna_query.iter().count() as u32,
    };

    let payload = net::serialize(&state, sockets.use_json);
    let msg = net::build_state_message(clock.tick, &payload);

    if let Err(e) = sockets.state_pub.send(&msg, zmq::DONTWAIT)
        && e != zmq::Error::EAGAIN
    {
        eprintln!("thaw: state pub send error: {}", e);
    }
}

#[allow(clippy::type_complexity)]
fn build_base_status(
    outpost: &Query<(
        &Outpost,
        &Position,
        &ThermalRegulator,
        &PowerGenerator,
        &Biofilter,
        &ProcessingStation,
        &Integrity,
        &ContaminationLevel,
        Option<&ExtractionDepot>,
    )>,
    config: &crate::config::EpisodeConfig,
    current_tick: u64,
) -> BaseStatus {
    if let Some((_, _, thermal, power, biofilter, station, integrity, contamination, depot)) =
        outpost.iter().next()
    {
        // Extract extraction requirements and ticks_until_extraction from config
        let (req_heat, req_fuel, req_filter, ticks_until) = match &config.game_mode {
            crate::config::GameMode::Extraction(ext) => (
                ext.required_heat_cells,
                ext.required_fuel_rods,
                ext.required_filter_compound,
                ext.extraction_tick.saturating_sub(current_tick),
            ),
            _ => (0, 0, 0, 0),
        };

        BaseStatus {
            integrity: integrity.0,
            thermal: SubsystemStatus {
                buffer: thermal.buffer,
                buffer_max: thermal.buffer_max,
                health: thermal.health,
                operational: thermal.health > 0.0 && thermal.buffer > 0.0,
            },
            power: SubsystemStatus {
                buffer: power.buffer,
                buffer_max: power.buffer_max,
                health: power.health,
                operational: power.health > 0.0 && power.buffer > 0.0,
            },
            biofilter: SubsystemStatus {
                buffer: biofilter.buffer,
                buffer_max: biofilter.buffer_max,
                health: biofilter.health,
                operational: biofilter.health > 0.0 && biofilter.buffer > 0.0,
            },
            contamination_level: contamination.0,
            processing_station: ProcessingStationStatus {
                total_slots: station.slots,
                occupied_slots: station.occupied,
                operational: station.operational,
            },
            extraction_depot: depot.map(|d| ExtractionDepotStatus {
                heat_cells: StoredVsRequired {
                    stored: d.heat_cells,
                    required: req_heat,
                },
                fuel_rods: StoredVsRequired {
                    stored: d.fuel_rods,
                    required: req_fuel,
                },
                filter_compound: StoredVsRequired {
                    stored: d.filter_compound,
                    required: req_filter,
                },
                ticks_until_extraction: ticks_until,
            }),
        }
    } else {
        BaseStatus {
            integrity: 0.0,
            thermal: SubsystemStatus {
                buffer: 0.0,
                buffer_max: 0.0,
                health: 0.0,
                operational: false,
            },
            power: SubsystemStatus {
                buffer: 0.0,
                buffer_max: 0.0,
                health: 0.0,
                operational: false,
            },
            biofilter: SubsystemStatus {
                buffer: 0.0,
                buffer_max: 0.0,
                health: 0.0,
                operational: false,
            },
            contamination_level: 0.0,
            processing_station: ProcessingStationStatus {
                total_slots: 0,
                occupied_slots: 0,
                operational: false,
            },
            extraction_depot: None,
        }
    }
}

// -- Metrics recording system --

/// Microseconds per simulated tick at a given tick rate.
///
/// `tick_rate` is f32 since the sub-Hz migration; an inline integer cast
/// (`tick_rate as u64`) truncates fractional rates (e.g. 0.5 -> 0) and
/// panics on the divide. We compute in f64 and cast once: the result fits
/// u64 for any tick rate the sim accepts (validation rejects <= 0 and
/// non-finite, so the smallest rate in practice is the smallest positive
/// f32, well above the u64::MAX boundary).
fn us_per_tick_from_rate(tick_rate: f32) -> u64 {
    (1_000_000.0 / f64::from(tick_rate)) as u64
}

/// Each tick, write a TickMetrics struct to the binary metrics log.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn record_metrics(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    tracker: Res<ThroughputTracker>,
    disaster_tracker: Res<DisasterTracker>,
    metrics_log: Option<ResMut<crate::scoring::MetricsLog>>,
    agents: Query<
        (
            &AgentId,
            &Position,
            &Energy,
            &BiosphereExposure,
            &CorruptionState,
            &ActionBuffer,
            &ActionTimestamp,
            &BandwidthBudget,
            &MessagesSentThisTick,
            &MessagesReceivedThisTick,
        ),
        With<AgentId>,
    >,
    outpost: Query<&Integrity, With<Outpost>>,
    zones: Query<&ThawState, With<ZoneId>>,
    fauna_query: Query<&FaunaId>,
    resource_nodes: Query<&Accessible, With<ResourceNodeId>>,
    routes: Query<&crate::ecs::components::Traversable, With<crate::ecs::components::RouteId>>,
) {
    use crate::scoring::{AgentMetrics, TickMetrics};

    let mut log = match metrics_log {
        Some(l) => l,
        None => return,
    };

    let base_health = outpost.iter().next().map(|i| i.0).unwrap_or(0.0);

    let zone_count = zones.iter().count() as f32;
    let thaw_progress = if zone_count > 0.0 {
        zones.iter().map(|t| t.level).sum::<f32>() / zone_count
    } else {
        0.0
    };

    // Compute throughput rate from tracker
    let window = 60u64;
    let recent_sum: f32 = tracker
        .recent_deliveries
        .iter()
        .filter(|(tick, _)| clock.tick.saturating_sub(*tick) < window)
        .map(|(_, amt)| *amt)
        .sum();
    let throughput_rate = recent_sum / (window as f32 / config.0.tick_rate);

    // Count goods delivered this tick
    let goods_delivered_this_tick = tracker
        .recent_deliveries
        .iter()
        .filter(|(tick, _)| *tick == clock.tick)
        .count() as u32;

    let us_per_tick = us_per_tick_from_rate(config.0.tick_rate);

    // Compute mean decision latency proxy across agents
    let mut total_latency_us = 0u64;
    let mut agent_count = 0u64;

    let per_agent: Vec<AgentMetrics> = agents
        .iter()
        .map(
            |(aid, pos, energy, exposure, corruption, action, ts, bw, msgs_sent, msgs_recv)| {
                let staleness = clock.tick.saturating_sub(ts.0);
                let latency = staleness * us_per_tick;
                total_latency_us += latency;
                agent_count += 1;
                AgentMetrics {
                    agent_id: aid.0,
                    action_type: action.0.action_type_str().to_string(),
                    action_staleness: staleness,
                    position_x: pos.0.x,
                    position_y: pos.0.y,
                    energy: energy.current,
                    exposure: exposure.level,
                    corruption_state: corruption.phase_name().to_string(),
                    messages_sent: msgs_sent.0,
                    messages_received: msgs_recv.0,
                    bandwidth_used: bw.max - bw.remaining,
                }
            },
        )
        .collect();

    // Approximate: uses staleness * us_per_tick as a proxy for decision latency.
    let decision_latency_us = total_latency_us.checked_div(agent_count).unwrap_or(0);

    let active_disasters: Vec<String> = disaster_tracker
        .active_temporary
        .iter()
        .map(|d| format!("{} zones={:?}", d.effect_type, d.zones))
        .collect();

    let wall_elapsed = log.start_wall.elapsed();
    let wall_time_ms = wall_elapsed.as_millis() as u64;

    let tick_metrics = TickMetrics {
        tick: clock.tick,
        sim_time: clock.sim_time,
        wall_time_ms,
        base_health,
        throughput_rate,
        per_agent,
        thaw_progress,
        fauna_count: fauna_query.iter().count() as u32,
        accessible_resource_nodes: resource_nodes.iter().filter(|a| a.0).count() as u32,
        traversable_routes: routes.iter().filter(|t| t.0).count() as u32,
        goods_delivered_this_tick,
        decision_latency_us,
        active_disasters,
    };

    // Length-prefixed msgpack, flushed per record (see MetricsLog::append).
    log.append(&tick_metrics);
}

/// Publish the final EpisodeScore on the state PUB socket when the episode ends.
pub fn publish_final_score(
    sockets: Res<ZmqSockets>,
    clock: Res<SimClock>,
    mut outcome: Option<ResMut<crate::scoring::EpisodeOutcome>>,
    running: Res<EpisodeRunning>,
    metrics_log: Option<ResMut<crate::scoring::MetricsLog>>,
) {
    if running.0 {
        return;
    }
    let outcome = match outcome.as_mut() {
        Some(o) => o,
        None => return,
    };
    if outcome.published {
        return;
    }
    outcome.published = true;

    // Flush metrics log before publishing final score
    if let Some(mut log) = metrics_log {
        use std::io::Write;
        if let Err(e) = log.writer.flush() {
            eprintln!("thaw: metrics log flush error: {}", e);
        }
    }

    let payload = net::serialize(&outcome.score, sockets.use_json);
    let msg = net::build_state_message(clock.tick, &payload);

    if let Err(e) = sockets.state_pub.send(&msg, zmq::DONTWAIT)
        && e != zmq::Error::EAGAIN
    {
        eprintln!("thaw: final score pub send error: {}", e);
    }
    println!(
        "thaw: final score published: outcome={}",
        outcome.score.outcome
    );
}

/// Number of ungated Update frames over which the terminal EpisodeScore is
/// re-published on the state SUB socket after the episode ends in manual-step
/// mode. The state socket is lossy, so a single publish can be dropped; re-
/// sending for a short grace lets the client's background drain (which polls at
/// ~100 ms) reliably observe the terminal. In manual mode the app updates at
/// ~1 kHz, so this is roughly a 0.24 s grace. The control-socket final_score
/// request remains the authoritative on-demand fallback (A1/#181).
pub const TERMINAL_REPUBLISH_FRAMES: u32 = 240;

/// Re-publish the terminal EpisodeScore for a bounded grace after finalization
/// (manual-step mode only). publish_final_score does the first publish inside
/// the gated FixedUpdate tick that ends the episode; this ungated Update system
/// keeps re-sending it while the app stays alive during the exit grace, so a
/// dropped state-SUB terminal message is re-delivered instead of mislabelling
/// a completed run (A1/#181).
pub fn republish_terminal_score(
    sockets: Res<ZmqSockets>,
    clock: Res<SimClock>,
    running: Res<EpisodeRunning>,
    manual: Res<crate::ecs::resources::ManualStepController>,
    outcome: Option<ResMut<crate::scoring::EpisodeOutcome>>,
) {
    if running.0 || !manual.enabled {
        return;
    }
    let Some(mut outcome) = outcome else {
        return;
    };
    // Wait for publish_final_score to do the first publish, then re-send.
    if !outcome.published || outcome.republishes >= TERMINAL_REPUBLISH_FRAMES {
        return;
    }
    outcome.republishes += 1;
    let payload = net::serialize(&outcome.score, sockets.use_json);
    let msg = net::build_state_message(clock.tick, &payload);
    if let Err(e) = sockets.state_pub.send(&msg, zmq::DONTWAIT)
        && e != zmq::Error::EAGAIN
    {
        eprintln!("thaw: terminal re-publish send error: {}", e);
    }
}

// -- Handshake system (runs in Update, not FixedUpdate, for responsiveness) --

pub fn handle_control_messages(
    sockets: Res<ZmqSockets>,
    config: Res<EpisodeConfigRes>,
    mut registry: ResMut<crate::net::AgentRegistry>,
    endpoints: Res<crate::ecs::resources::ZmqEndpoints>,
    mut manual_step: ResMut<crate::ecs::resources::ManualStepController>,
    outcome: Option<Res<crate::scoring::EpisodeOutcome>>,
) {
    // The terminal EpisodeScore is retained in the EpisodeOutcome resource at
    // finalization (see check_episode_end / check_max_ticks). Thread it into
    // the control handler so a `FinalScore` request can fetch the exact same
    // score over the reliable REQ/REP socket even if the lossy state PUB
    // publish was dropped.
    crate::net::process_control_messages(
        &sockets,
        &mut registry,
        &config.0,
        &endpoints,
        Some(&mut manual_step),
        outcome.as_ref().map(|o| &o.score),
    );
}

#[cfg(test)]
mod tests {
    use super::{can_offer_zone_actions, us_per_tick_from_rate};
    use crate::ecs::components::{AgentLocation, RouteId, ZoneId};

    /// Regression: pre-fix this used `tick_rate as u64`, which truncated
    /// fractional rates to 0 and panicked on the subsequent division.
    /// The current formula must produce a sane microseconds/tick value
    /// for every tick rate the sim is configured to accept.
    #[test]
    fn us_per_tick_handles_sub_hz_without_panicking() {
        // Standard sim clock: 60 ticks per second.
        assert_eq!(us_per_tick_from_rate(60.0), 16_666);
        // 1 Hz: one second per tick.
        assert_eq!(us_per_tick_from_rate(1.0), 1_000_000);
        // 0.5 Hz: pre-fix this panicked because 0.5_f32 as u64 == 0.
        assert_eq!(us_per_tick_from_rate(0.5), 2_000_000);
        // 0.25 Hz: same regression class.
        assert_eq!(us_per_tick_from_rate(0.25), 4_000_000);
    }

    #[test]
    fn zone_scoped_affordances_can_distinguish_route_transit() {
        let in_zone = AgentLocation::InZone(ZoneId(0));
        let on_route = AgentLocation::OnRoute {
            route: RouteId(0),
            from_zone: ZoneId(0),
            to_zone: ZoneId(1),
            progress: 0.01,
        };

        assert!(can_offer_zone_actions(&in_zone));
        assert!(!can_offer_zone_actions(&on_route));
    }
}
