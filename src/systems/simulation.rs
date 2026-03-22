use bevy_ecs::prelude::*;

use crate::config::{self, Position2D};
use crate::ecs::bundles::*;
use crate::ecs::components::*;
use crate::ecs::resources::*;

// -- World spawning (Startup system) --

pub fn spawn_world(mut commands: Commands, config: Res<EpisodeConfigRes>, mut next_id: ResMut<NextEntityId>) {
    let cfg = &config.0;

    // Spawn zones
    for zone_cfg in &cfg.map.zones {
        commands.spawn(ZoneBundle {
            zone_id: ZoneId(zone_cfg.zone_id),
            position: Position(zone_cfg.position),
            bounds: ZoneBounds { radius: zone_cfg.radius },
            thaw_state: ThawState { level: zone_cfg.initial_thaw_level },
            terrain: Terrain::from_str(&zone_cfg.initial_terrain),
            biosphere_activity: BiosphereActivity { level: 0.0 },
            comm_interference: CommInterference { factor: 0.0 },
            harvest_noise: HarvestNoise { level: 0.0 },
        });
    }

    // Spawn routes
    for route_cfg in &cfg.map.routes {
        commands.spawn(RouteBundle {
            route_id: RouteId(route_cfg.route_id),
            endpoints: RouteEndpoints(ZoneId(route_cfg.zone_a), ZoneId(route_cfg.zone_b)),
            traversable: Traversable(route_cfg.initial_traversable),
            base_traversal_cost: BaseTraversalCost(route_cfg.base_traversal_cost),
            traversal_cost: TraversalCost(route_cfg.base_traversal_cost),
            thaw_state: RouteThawState { level: 0.0 },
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
    let spawn_pos = cfg.map.zones.iter()
        .find(|z| z.zone_id == cfg.agents.spawn_zone)
        .map(|z| z.position)
        .unwrap_or_default();

    for i in 0..cfg.agents.count {
        commands.spawn(AgentBundle {
            agent_id: AgentId(i),
            position: Position(spawn_pos),
            velocity: Velocity(Position2D::default()),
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

        let node_id = next_id.next();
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
    mut zones: Query<(&ZoneId, &Position, &mut ThawState, &mut Terrain, &mut BiosphereActivity, &mut CommInterference)>,
) {
    let thaw_cfg = &config.0.thaw;
    let dt = clock.dt as f32;
    let elapsed = clock.sim_time as f32;

    // Effective thaw rate increases over time
    let effective_rate = thaw_cfg.thaw_rate + thaw_cfg.acceleration * elapsed;

    for (_zone_id, pos, mut thaw_state, mut terrain, mut bio_activity, mut comm_interference) in zones.iter_mut() {
        // Compute thaw contribution from all centers
        let mut thaw_increment = 0.0f32;
        for center in &thaw_cfg.thaw_centers {
            let dx = pos.0.x - center.position.x;
            let dy = pos.0.y - center.position.y;
            let dist_sq = dx * dx + dy * dy;
            let dist = dist_sq.sqrt().max(1.0);

            // Inverse distance falloff: closer zones thaw faster
            let influence = center.intensity / (1.0 + dist * 0.01);
            thaw_increment += influence * effective_rate * dt;
        }

        thaw_state.level = (thaw_state.level + thaw_increment).min(1.0);

        // Terrain transitions at thresholds
        let new_terrain = match *terrain {
            Terrain::Flooded => Terrain::Flooded,   // Floods persist until cleared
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

pub fn update_routes(
    zones: Query<(&ZoneId, &ThawState, &Terrain)>,
    mut routes: Query<(&RouteEndpoints, &mut Traversable, &BaseTraversalCost, &mut TraversalCost, &mut RouteThawState)>,
) {
    // Build a map of zone states for lookup
    let zone_states: std::collections::HashMap<u32, (f32, Terrain)> = zones
        .iter()
        .map(|(id, thaw, terrain)| (id.0, (thaw.level, *terrain)))
        .collect();

    for (endpoints, mut traversable, base_cost, mut cost, mut route_thaw) in routes.iter_mut() {
        let zone_a = zone_states.get(&endpoints.0 .0);
        let zone_b = zone_states.get(&endpoints.1 .0);

        if let (Some(&(thaw_a, terrain_a)), Some(&(thaw_b, terrain_b))) = (zone_a, zone_b) {
            // Route thaw is the average of its endpoint zones
            route_thaw.level = (thaw_a + thaw_b) / 2.0;

            // Route becomes impassable if either endpoint is flooded
            if terrain_a == Terrain::Flooded || terrain_b == Terrain::Flooded {
                traversable.0 = false;
            }

            // Flooded zones: 2x cost. Overgrown zones: 1.5x cost.
            let flood_penalty = match (terrain_a, terrain_b) {
                (Terrain::Flooded, _) | (_, Terrain::Flooded) => 2.0,
                _ => 1.0,
            };
            let overgrowth_penalty = match (terrain_a, terrain_b) {
                (Terrain::Overgrown, _) | (_, Terrain::Overgrown) => 1.5,
                _ => 1.0,
            };

            // Thawing terrain is slippery
            let thaw_penalty = if route_thaw.level > 0.3 {
                1.0 + (route_thaw.level - 0.3) * 0.5
            } else {
                1.0
            };

            cost.0 = base_cost.0 * thaw_penalty * flood_penalty * overgrowth_penalty;
        }
    }
}

// -- Harvest noise decay --

pub fn decay_harvest_noise(
    clock: Res<SimClock>,
    mut zones: Query<&mut HarvestNoise>,
) {
    let dt = clock.dt as f32;
    for mut noise in zones.iter_mut() {
        // Noise decays over time
        noise.level = (noise.level - 1.0 * dt).max(0.0);
    }
}

// -- Movement system --

pub fn apply_movement(
    clock: Res<SimClock>,
    params: Res<GameParamsRes>,
    zones: Query<(&ZoneId, &Position, &ZoneBounds, &Terrain), (With<ZoneBounds>, Without<AgentId>)>,
    mut agents: Query<(
        &AgentId,
        &mut Position,
        &mut Velocity,
        &mut CurrentZone,
        &mut Energy,
        &Exhausted,
        &ActionBuffer,
        &mut ActionOutcome,
        Option<&OngoingAction>,
    ), (With<AgentId>, Without<ZoneBounds>)>,
) {
    let dt = clock.dt as f32;
    let speed = params.0.movement_speed;

    // Build zone lookup for zone detection
    let zone_list: Vec<(ZoneId, Position2D, f32)> = zones
        .iter()
        .map(|(id, pos, bounds, _)| (*id, pos.0, bounds.radius))
        .collect();

    // Get zone terrain for movement cost
    let zone_terrains: std::collections::HashMap<u32, Terrain> = zones
        .iter()
        .map(|(id, _, _, terrain)| (id.0, *terrain))
        .collect();

    for (
        _agent_id,
        mut pos,
        mut vel,
        mut current_zone,
        mut energy,
        exhausted,
        action_buffer,
        mut outcome,
        ongoing,
    ) in agents.iter_mut()
    {
        // If agent has an ongoing multi-tick action, don't process movement
        if ongoing.is_some() {
            continue;
        }

        match &action_buffer.0 {
            Action::Move { target } => {
                // Exhausted agents with zero energy cannot start new actions,
                // but spec says agents can always move (exhausted = half speed).
                // However, if energy is depleted and agent is exhausted, report exhausted.
                if energy.current <= 0.0 && exhausted.0 {
                    vel.0 = Position2D { x: 0.0, y: 0.0 };
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: "move".to_string(),
                            target: None,
                        },
                        action_executed: ActionSummary {
                            action_type: "noop".to_string(),
                            target: None,
                        },
                        result: ActionResult::Exhausted,
                        detail: Some("agent is exhausted".to_string()),
                    };
                    continue;
                }

                let dx = target.x - pos.0.x;
                let dy = target.y - pos.0.y;
                let dist = (dx * dx + dy * dy).sqrt();

                if dist < 1.0 {
                    // Arrived at target
                    vel.0 = Position2D { x: 0.0, y: 0.0 };
                    *outcome = ActionOutcome {
                        action_submitted: ActionSummary {
                            action_type: "move".to_string(),
                            target: None,
                        },
                        action_executed: ActionSummary {
                            action_type: "move".to_string(),
                            target: None,
                        },
                        result: ActionResult::Success,
                        detail: None,
                    };
                    continue;
                }

                // Compute movement cost based on current zone terrain
                let terrain_cost = match zone_terrains.get(&current_zone.0 .0) {
                    Some(Terrain::Flooded) => 2.0,
                    Some(Terrain::Overgrown) => 1.5,
                    _ => 1.0,
                };

                let effective_speed = if exhausted.0 { speed * 0.5 } else { speed };
                let move_dist = (effective_speed * dt).min(dist);

                // Normalize direction
                let nx = dx / dist;
                let ny = dy / dist;

                // Update velocity and position
                vel.0 = Position2D {
                    x: nx * effective_speed,
                    y: ny * effective_speed,
                };
                pos.0.x += nx * move_dist;
                pos.0.y += ny * move_dist;

                // Energy drain
                let energy_cost = params.0.base_move_cost * move_dist * terrain_cost;
                energy.current = (energy.current - energy_cost).max(0.0);

                // Update zone
                if let Some(new_zone) = find_zone_for_position(&pos.0, &zone_list) {
                    current_zone.0 = new_zone;
                }

                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "move".to_string(),
                        target: None,
                    },
                    action_executed: ActionSummary {
                        action_type: "move".to_string(),
                        target: None,
                    },
                    result: ActionResult::Pending,
                    detail: None,
                };
            }
            Action::Noop => {
                // Maintain previous velocity (drift) or zero
                vel.0 = Position2D { x: 0.0, y: 0.0 };
            }
            _ => {
                // Other actions handled by their respective systems
            }
        }
    }
}

// -- Energy system --

pub fn tick_energy(
    clock: Res<SimClock>,
    outpost_query: Query<(&Outpost, &CurrentZone, &ThermalRegulator, &ContaminationLevel)>,
    mut agents: Query<(&AgentId, &CurrentZone, &mut Energy, &mut Exhausted, &mut BiosphereExposure), Without<Outpost>>,
) {
    let dt = clock.dt as f32;

    // Check if outpost thermal is operational, and get contamination
    let (outpost_zone, thermal_ok, contamination) = outpost_query
        .iter()
        .next()
        .map(|(_, zone, thermal, cont)| (zone.0, thermal.health > 0.0 && thermal.buffer > 0.0, cont.0))
        .unwrap_or((ZoneId(0), false, 0.0));

    for (_agent_id, zone, mut energy, mut exhausted, mut exposure) in agents.iter_mut() {
        // Regen energy at outpost if thermal is operational
        if zone.0 == outpost_zone && thermal_ok {
            energy.current = (energy.current + energy.regen_rate * dt).min(energy.max);
        }

        // Fix 10: Contamination causes corruption exposure for agents in the outpost zone
        if zone.0 == outpost_zone && contamination > 0.0 {
            exposure.level += contamination * 0.05 * dt;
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
pub fn check_episode_end(
    outpost: Query<&Integrity, With<Outpost>>,
    mut running: ResMut<EpisodeRunning>,
) {
    for integrity in outpost.iter() {
        if integrity.0 <= 0.0 {
            println!("thaw: episode ended -- outpost integrity reached 0");
            running.0 = false;
        }
    }
}

// -- Gather system --

/// Max units taken from a node per gather completion.
const GATHER_AMOUNT: f32 = 5.0;
/// Max items per inventory slot.
const MAX_STACK_SIZE: u32 = 20;

pub fn apply_gather(
    mut commands: Commands,
    params: Res<GameParamsRes>,
    mut agents: Query<(
        Entity,
        &AgentId,
        &Position,
        &mut Energy,
        &Exhausted,
        &ActionBuffer,
        &mut ActionOutcome,
        &mut Inventory,
        Option<&mut OngoingAction>,
    ), (With<AgentId>, Without<ResourceNodeId>)>,
    mut nodes: Query<(
        &ResourceNodeId,
        &Position,
        &ResourceNodeType,
        &mut ResourceQuantity,
        &ResourceQuality,
        &Accessible,
        &NodeHarvestNoise,
        &CurrentZone,
    ), (With<ResourceNodeId>, Without<AgentId>)>,
    mut zone_noise: Query<(&ZoneId, &mut HarvestNoise), (With<ZoneBounds>, Without<AgentId>, Without<ResourceNodeId>)>,
) {
    let gather_range = params.0.gather_range;
    let gather_duration = params.0.gather_duration;
    let base_gather_cost = params.0.base_gather_cost;

    for (
        agent_entity,
        _agent_id,
        agent_pos,
        mut energy,
        exhausted,
        action_buffer,
        mut outcome,
        mut inventory,
        ongoing_opt,
    ) in agents.iter_mut()
    {
        let target_node_id = match &action_buffer.0 {
            Action::Gather { resource_node } => *resource_node,
            _ => {
                // If agent has an ongoing gather but switched actions, cancel it
                if let Some(ongoing) = ongoing_opt {
                    if matches!(ongoing.action, Action::Gather { .. }) {
                        commands.entity(agent_entity).remove::<OngoingAction>();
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
                        };
                    }
                }
                continue;
            }
        };

        // Check if we already have an ongoing gather
        if let Some(mut ongoing) = ongoing_opt {
            if let Action::Gather { resource_node: ongoing_node } = &ongoing.action {
                if *ongoing_node != target_node_id {
                    // Target changed, cancel ongoing
                    commands.entity(agent_entity).remove::<OngoingAction>();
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
                    };
                    continue;
                }

                // Ongoing gather for same target. Re-validate range each tick.
                let mut out_of_range = false;
                for (node_id, node_pos, _, _, _, _, _, _) in nodes.iter() {
                    if (node_id.0 as u64) == target_node_id {
                        let dist = distance(&agent_pos.0, &node_pos.0);
                        if dist > gather_range {
                            out_of_range = true;
                        }
                        break;
                    }
                }
                if out_of_range {
                    commands.entity(agent_entity).remove::<OngoingAction>();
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
                    if !accessible.0 || quantity.current <= 0.0 {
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
                        };
                        completed = true;
                        break;
                    }

                    let slot_idx = match inventory.first_empty_slot() {
                        Some(idx) => idx,
                        None => {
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
                    };
                    completed = true;
                    break;
                }

                if !completed {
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
                    };
                }
                continue;
            }
        }

        // No ongoing gather; start a new one. Validate preconditions.
        if exhausted.0 {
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
            _node_zone,
        ) in nodes.iter()
        {
            if (node_id.0 as u64) != target_node_id {
                continue;
            }
            found_node = true;

            let dist = distance(&agent_pos.0, &node_pos.0);
            if dist > gather_range {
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
                    detail: Some(format!("out of range: {:.1} > {:.1}", dist, gather_range)),
                };
                break;
            }

            if !accessible.0 {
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
                    detail: Some("node not accessible".to_string()),
                };
                break;
            }

            if quantity.current <= 0.0 {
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
                };
                break;
            }

            if !inventory.has_empty_slot() {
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
                };
                break;
            }

            // All preconditions met. Start ongoing gather.
            commands.entity(agent_entity).insert(OngoingAction {
                action: Action::Gather { resource_node: target_node_id },
                ticks_remaining: gather_duration,
                target_entity: None,
            });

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
                detail: Some(format!("started, ticks_remaining={}", gather_duration)),
            };
            break;
        }

        if !found_node {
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
            };
        }
    }
}

// -- Resource tick system --

pub fn tick_resources(
    clock: Res<SimClock>,
    zones: Query<(&ZoneId, &ThawState), With<ZoneBounds>>,
    mut nodes: Query<(
        &CurrentZone,
        &mut ResourceQuantity,
        &mut Accessible,
        &RequiresThawLevel,
        &DegradeAtThawLevel,
    ), With<ResourceNodeId>>,
) {
    let dt = clock.dt as f32;

    // Build zone thaw lookup
    let zone_thaw: std::collections::HashMap<u32, f32> = zones
        .iter()
        .map(|(id, thaw)| (id.0, thaw.level))
        .collect();

    for (zone, mut quantity, mut accessible, requires_thaw, degrade_at) in nodes.iter_mut() {
        let thaw_level = zone_thaw.get(&zone.0 .0).copied().unwrap_or(0.0);

        // Accessibility based on thaw level
        let mut is_accessible = thaw_level >= requires_thaw.0;

        // CryoCrystal degradation: becomes inaccessible when thaw exceeds threshold
        if let Some(degrade_level) = degrade_at.0 {
            if thaw_level >= degrade_level {
                is_accessible = false;
            }
        }

        accessible.0 = is_accessible;

        // Regeneration: only if node has some quantity and is below max
        if quantity.current > 0.0 && quantity.current < quantity.max {
            quantity.current = (quantity.current + quantity.regen_rate * dt).min(quantity.max);
        }

        // Depleted nodes stay at 0
        if quantity.current < 0.0 {
            quantity.current = 0.0;
        }
    }
}

// -- Process system --

pub fn apply_process(
    mut commands: Commands,
    params: Res<GameParamsRes>,
    mut agents: Query<(
        Entity,
        &AgentId,
        &Position,
        &mut Energy,
        &Exhausted,
        &ActionBuffer,
        &mut ActionOutcome,
        &mut Inventory,
        Option<&mut OngoingAction>,
    ), (With<AgentId>, Without<Outpost>)>,
    outpost: Query<(
        Entity,
        &Position,
        &ProcessingStation,
    ), (With<Outpost>, Without<AgentId>)>,
) {
    let interact_range = params.0.interact_range;
    let process_duration = params.0.process_duration;
    let base_process_cost = params.0.base_process_cost;

    // Get outpost info (use entity index as station id for now)
    let outpost_info: Option<(Entity, Position2D, u32, u32, bool)> = outpost
        .iter()
        .next()
        .map(|(e, pos, ps)| (e, pos.0, ps.slots, ps.occupied, ps.operational));

    for (
        agent_entity,
        _agent_id,
        agent_pos,
        mut energy,
        exhausted,
        action_buffer,
        mut outcome,
        mut inventory,
        ongoing_opt,
    ) in agents.iter_mut()
    {
        let (target_slot, target_station, want_building_material) = match &action_buffer.0 {
            Action::Process { input_slot, station, building_material } => (*input_slot, *station, *building_material),
            _ => {
                // If agent has an ongoing process but switched actions, cancel it
                if let Some(ongoing) = ongoing_opt {
                    if matches!(ongoing.action, Action::Process { .. }) {
                        commands.entity(agent_entity).remove::<OngoingAction>();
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
                        };
                    }
                }
                continue;
            }
        };

        // Check if we already have an ongoing process
        if let Some(mut ongoing) = ongoing_opt {
            if let Action::Process { input_slot: ongoing_slot, station: ongoing_station, building_material: ongoing_bm } = &ongoing.action {
                if *ongoing_slot != target_slot || *ongoing_station != target_station {
                    // Target changed, cancel
                    commands.entity(agent_entity).remove::<OngoingAction>();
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
                    };
                    continue;
                }

                // Tick down
                if ongoing.ticks_remaining > 1 {
                    ongoing.ticks_remaining -= 1;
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
                    };
                    continue;
                }

                // Completion
                commands.entity(agent_entity).remove::<OngoingAction>();

                // Re-validate inventory slot at completion
                let slot_contents = inventory.slots.get(target_slot).cloned().flatten();
                let slot_item = match slot_contents {
                    Some(item) if item.item_type.is_raw() => item,
                    _ => {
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
                        };
                        continue;
                    }
                };

                let output_slot = match inventory.first_empty_slot() {
                    Some(idx) => idx,
                    None => {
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
                            detail: Some("no empty output slot".to_string()),
                        };
                        continue;
                    }
                };

                // Convert raw to processed (or BuildingMaterial if requested)
                let (processed_type, yield_factor) = if *ongoing_bm {
                    (ItemType::BuildingMaterial, 1.0)
                } else {
                    match slot_item.item_type.processed_form() {
                        Some(pt) => (pt, slot_item.item_type.processing_yield_factor()),
                        None => {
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
                            };
                            continue;
                        }
                    }
                };

                let yield_amount = ((slot_item.quantity as f32) * slot_item.quality * yield_factor).round() as u32;
                let yield_amount = yield_amount.max(1); // always produce at least 1

                // Remove input, place output
                inventory.slots[target_slot] = None;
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
                    detail: Some(format!("produced {} units of {:?}", yield_amount, processed_type)),
                };
                continue;
            }
        }

        // No ongoing process; start a new one. Validate preconditions.
        if exhausted.0 {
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
            };
            continue;
        }

        // Find the station
        let (_outpost_entity, outpost_pos, total_slots, occupied, operational) = match outpost_info {
            Some(info) => info,
            None => {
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
                };
                continue;
            }
        };

        // Range check
        let dist = distance(&agent_pos.0, &outpost_pos);
        if dist > interact_range {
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
            };
            continue;
        }

        if !operational {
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
            };
            continue;
        }

        if occupied >= total_slots {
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
            };
            continue;
        }

        // Validate input slot
        let slot_contents = inventory.slots.get(target_slot).cloned().flatten();
        match slot_contents {
            Some(item) if item.item_type.is_raw() => {}
            _ => {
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
                };
                continue;
            }
        }

        // Need an empty slot for output (that is not the input slot)
        let has_output_slot = inventory.slots.iter().enumerate().any(|(i, s)| i != target_slot && s.is_none());
        if !has_output_slot {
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
                detail: Some("no empty output slot".to_string()),
            };
            continue;
        }

        // All preconditions met. Start ongoing process.
        commands.entity(agent_entity).insert(OngoingAction {
            action: Action::Process { input_slot: target_slot, station: target_station, building_material: want_building_material },
            ticks_remaining: process_duration,
            target_entity: None,
        });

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
            detail: Some(format!("started, ticks_remaining={}", process_duration)),
        };
    }
}

// -- Deposit system --

pub fn apply_deposit(
    params: Res<GameParamsRes>,
    mut agents: Query<(
        &AgentId,
        &Position,
        &Exhausted,
        &ActionBuffer,
        &mut ActionOutcome,
        &mut Inventory,
        Option<&OngoingAction>,
    ), (With<AgentId>, Without<Outpost>)>,
    mut outpost: Query<(
        &Position,
        &mut ThermalRegulator,
        &mut PowerGenerator,
        &mut Biofilter,
        Option<&mut ExtractionDepot>,
    ), (With<Outpost>, Without<AgentId>)>,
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
        _exhausted,
        action_buffer,
        mut outcome,
        mut inventory,
        ongoing,
    ) in agents.iter_mut()
    {
        let (target_id, slot_idx) = match &action_buffer.0 {
            Action::Deposit { target, slot } => (*target, *slot),
            _ => continue,
        };

        // If agent has an ongoing multi-tick action, don't process deposit
        if ongoing.is_some() {
            continue;
        }

        // Range check to outpost
        let dist = distance(&agent_pos.0, &outpost_pos);
        if dist > interact_range {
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
            };
            continue;
        }

        // Validate slot
        let slot_contents = inventory.slots.get(slot_idx).cloned().flatten();
        let item = match slot_contents {
            Some(item) => item,
            None => {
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
                    let amount = item.quantity as f32;
                    power.buffer = (power.buffer + amount).min(power.buffer_max);
                    true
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
                    ItemType::HeatCell => { depot.heat_cells += item.quantity; true }
                    ItemType::FuelRod => { depot.fuel_rods += item.quantity; true }
                    ItemType::FilterCompound => { depot.filter_compound += item.quantity; true }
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
            };
        } else {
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
                detail: Some("target does not accept this item type".to_string()),
            };
        }
    }
}

// -- Base tick system --

pub fn tick_base(
    clock: Res<SimClock>,
    zones: Query<(&ZoneId, &ThawState, &BiosphereActivity), With<ZoneBounds>>,
    mut power_status: ResMut<PowerStatus>,
    mut outpost: Query<(
        &CurrentZone,
        &mut ThermalRegulator,
        &mut PowerGenerator,
        &mut Biofilter,
        &mut ProcessingStation,
        &mut Integrity,
        &mut ContaminationLevel,
    ), With<Outpost>>,
) {
    let dt = clock.dt as f32;

    // Compute global thaw progress for drain scaling
    let zone_count = zones.iter().count() as f32;
    let thaw_progress = if zone_count > 0.0 {
        zones.iter().map(|(_, t, _)| t.level).sum::<f32>() / zone_count
    } else {
        0.0
    };

    let drain_multiplier = 1.0 + thaw_progress * 0.5;

    // Build zone biosphere activity lookup
    let zone_bio: std::collections::HashMap<u32, f32> = zones
        .iter()
        .map(|(id, _, bio)| (id.0, bio.level))
        .collect();

    for (outpost_zone, mut thermal, mut power, mut biofilter, mut station, mut integrity, mut contamination) in outpost.iter_mut() {
        // Drain subsystem buffers
        thermal.buffer = (thermal.buffer - thermal.drain_rate * drain_multiplier * dt).max(0.0);
        power.buffer = (power.buffer - power.drain_rate * drain_multiplier * dt).max(0.0);
        biofilter.buffer = (biofilter.buffer - biofilter.drain_rate * drain_multiplier * dt).max(0.0);

        // If buffer hits 0, subsystem health decreases
        if thermal.buffer <= 0.0 {
            thermal.health = (thermal.health - 1.0 * dt).max(0.0);
        }
        if power.buffer <= 0.0 {
            power.health = (power.health - 1.0 * dt).max(0.0);
        }
        if biofilter.buffer <= 0.0 {
            biofilter.health = (biofilter.health - 1.0 * dt).max(0.0);
        }

        // Fix 7: Set ProcessingStation.operational based on power status
        let power_ok = power.health > 0.0 && power.buffer > 0.0;
        station.operational = power_ok;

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
            contamination.0 += zone_bio_activity * 0.1 * dt;
        } else {
            // Scrub contamination when biofilter is operational
            contamination.0 = (contamination.0 - 0.1 * dt).max(0.0);
        }

        // Base integrity drain
        let mut integrity_drain = 0.01 * dt;

        // Accelerated drain when subsystems offline
        let thermal_ok = thermal.health > 0.0 && thermal.buffer > 0.0;
        if !thermal_ok {
            integrity_drain += 0.05 * dt;
            // Fix 12: Cold damage to integrity
            integrity_drain += 0.02 * dt;
        }
        if !power_ok {
            integrity_drain += 0.05 * dt;
        }
        if !biofilter_ok {
            integrity_drain += 0.05 * dt;
            // Fix 12: Contamination damage to integrity
            integrity_drain += contamination.0 * 0.01 * dt;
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

pub fn tick_fauna(
    mut commands: Commands,
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    params: Res<GameParamsRes>,
    mut rng: ResMut<SimRng>,
    mut next_id: ResMut<NextEntityId>,
    zones: Query<(
        &ZoneId,
        &Position,
        &ZoneBounds,
        &BiosphereActivity,
        &HarvestNoise,
    ), (With<ZoneBounds>, Without<AgentId>, Without<FaunaId>)>,
    mut fauna: Query<(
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
    ), (With<FaunaId>, Without<AgentId>, Without<ZoneBounds>)>,
    mut agents: Query<(
        Entity,
        &AgentId,
        &Position,
        &CurrentZone,
        &mut Energy,
        &ActionBuffer,
        &StationaryTicks,
        &PerceptionRange,
        &mut BiosphereExposure,
    ), (With<AgentId>, Without<FaunaId>, Without<ZoneBounds>)>,
) {
    use rand::Rng;

    let fauna_cfg = &config.0.fauna;
    let base_speed = params.0.movement_speed;

    // Build zone lookup
    let zone_map: std::collections::HashMap<u32, (Position2D, f32, f32, f32)> = zones
        .iter()
        .map(|(id, pos, bounds, bio, noise)| {
            (id.0, (pos.0, bounds.radius, bio.level, noise.level))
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
        .map(|(e, aid, pos, zone, energy, _action, stationary, _perc, _exposure)| {
            (e, aid.0, pos.0, zone.0.0, stationary.0, energy.current)
        })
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
                    let fid = next_id.next();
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
            }
        }

        // Stalker spawning: BiosphereActivity > threshold
        if bio_activity > fauna_cfg.stalker_biosphere_threshold {
            let has_stalker = fauna.iter().any(|(_, _, _, _, cz, ft, _, _, _, _, _)| {
                cz.0.0 == *zone_id && *ft == FaunaType::Stalker
            });
            if !has_stalker {
                let spawn_chance = (bio_activity - fauna_cfg.stalker_biosphere_threshold) * 0.01;
                if rng.0.random::<f32>() < spawn_chance {
                    let fid = next_id.next();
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
                            speed_multiplier: 1.5,
                            damage: 25.0,
                            perception_range: 80.0,
                        },
                        target: FaunaTarget(None),
                        home_zone: FaunaHomeZone(ZoneId(*zone_id)),
                        interest_timer: InterestTimer(0),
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
            if !has_leviathan {
                if rng.0.random::<f32>() < fauna_cfg.leviathan_spawn_chance_per_tick {
                    let fid = next_id.next();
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
                }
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
        let dt = clock.dt as f32;
        let fauna_speed = base_speed * fstats.speed_multiplier;

        match *ftype {
            FaunaType::Grazer => {
                // Find nearest agent in zone within perception range
                let nearest_agent = agent_data
                    .iter()
                    .filter(|(_, _, apos, azone, _, _)| {
                        *azone == fzone.0.0
                            && distance(&fpos.0, apos) <= fstats.perception_range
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
                                let wander_dist = fauna_speed * dt;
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
                                let move_dist = (fauna_speed * dt).min(d);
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
                        *azone == fzone.0.0
                            && distance(&fpos.0, apos) <= STALKER_RETREAT_RADIUS
                    })
                    .count();

                match *fbehavior {
                    FaunaBehavior::Lurking => {
                        if let Some((agent_entity, _, apos, _, _, _)) = stationary_agents.first() {
                            ftarget.0 = Some(*agent_entity);
                            *fbehavior = FaunaBehavior::Hunting;
                            // Move toward target
                            let dx = apos.x - fpos.0.x;
                            let dy = apos.y - fpos.0.y;
                            let d = (dx * dx + dy * dy).sqrt();
                            if d > FAUNA_CONTACT_RANGE {
                                let move_dist = (fauna_speed * dt).min(d);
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
                            if let Some((_, _, apos, _, _, _)) = agent_data.iter().find(|(e, _, _, _, _, _)| *e == target_entity) {
                                let dx = apos.x - fpos.0.x;
                                let dy = apos.y - fpos.0.y;
                                let d = (dx * dx + dy * dy).sqrt();
                                if d <= FAUNA_CONTACT_RANGE {
                                    *fbehavior = FaunaBehavior::Attacking;
                                    fvel.0 = Position2D::default();
                                } else {
                                    let move_dist = (fauna_speed * dt).min(d);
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
                                let move_dist = (fauna_speed * dt).min(d);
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
                let dt = clock.dt as f32;
                for (agent_entity, _, _, azone, energy, _, _, _, _) in agents.iter() {
                    if azone.0.0 == fzone.0.0 {
                        // 10% of max energy per tick (scaled by dt)
                        damage_events.push((agent_entity, energy.max * 0.10 * dt));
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
        let dt = clock.dt as f32;
        let extra = zone_bio_activity * config.0.corruption.base_rate * dt;
        for &(agent_entity, _, _, agent_zone, _, _) in &agent_data {
            if agent_zone == fzone.0.0 {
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

pub fn apply_repel(
    mut commands: Commands,
    clock: Res<SimClock>,
    params: Res<GameParamsRes>,
    config: Res<EpisodeConfigRes>,
    mut agents: Query<(
        Entity,
        &AgentId,
        &CurrentZone,
        &mut Energy,
        &Exhausted,
        &ActionBuffer,
        &mut ActionOutcome,
        Option<&mut OngoingAction>,
    ), (With<AgentId>, Without<FaunaId>)>,
    mut fauna: Query<(
        Entity,
        &FaunaId,
        &CurrentZone,
        &FaunaType,
        &mut RepelAccumulator,
    ), (With<FaunaId>, Without<AgentId>)>,
) {
    let repel_duration = params.0.repel_duration;
    let base_repel_cost = params.0.base_repel_cost;
    let _fauna_cfg = &config.0.fauna;

    for (
        agent_entity,
        agent_id,
        agent_zone,
        mut energy,
        exhausted,
        action_buffer,
        mut outcome,
        ongoing_opt,
    ) in agents.iter_mut()
    {
        let target_zone = match &action_buffer.0 {
            Action::Repel { zone } => *zone,
            _ => {
                // If agent has an ongoing repel but switched actions, cancel it
                if let Some(ongoing) = ongoing_opt {
                    if matches!(ongoing.action, Action::Repel { .. }) {
                        commands.entity(agent_entity).remove::<OngoingAction>();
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
                        };
                    }
                }
                continue;
            }
        };

        // Check if we have an ongoing repel
        if let Some(mut ongoing) = ongoing_opt {
            if let Action::Repel { zone: ongoing_zone } = &ongoing.action {
                if *ongoing_zone != target_zone {
                    commands.entity(agent_entity).remove::<OngoingAction>();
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
                    };
                    continue;
                }

                // Tick down
                if ongoing.ticks_remaining > 1 {
                    ongoing.ticks_remaining -= 1;

                    // Energy cost per tick
                    let tick_cost = base_repel_cost * clock.dt as f32;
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
                    };
                    continue;
                }

                // Completion
                commands.entity(agent_entity).remove::<OngoingAction>();

                // Add repel contribution to the leviathan in this zone
                let mut repelled = false;
                for (
                    leviathan_entity,
                    _lev_id,
                    lev_zone,
                    lev_type,
                    mut accumulator,
                ) in fauna.iter_mut()
                {
                    if *lev_type != FaunaType::Leviathan || lev_zone.0.0 != target_zone {
                        continue;
                    }

                    // Prune expired contributions
                    let window = accumulator.window;
                    accumulator.contributors.retain(|(_, tick)| {
                        clock.tick.saturating_sub(*tick) < window
                    });

                    // Add contribution (only count each agent once)
                    if !accumulator.contributors.iter().any(|(aid, _)| *aid == *agent_id) {
                        accumulator.contributors.push((*agent_id, clock.tick));
                    }

                    // Check if threshold reached
                    let distinct_count = accumulator.contributors.len() as u32;
                    if distinct_count >= accumulator.threshold {
                        // Leviathan departs
                        commands.entity(leviathan_entity).despawn();
                        repelled = true;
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
                };
                continue;
            }
        }

        // Start new repel. Validate preconditions.
        if exhausted.0 {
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
            };
            continue;
        }

        // Agent must be in the target zone
        if agent_zone.0.0 != target_zone {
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
            };
            continue;
        }

        // Zone must have a leviathan
        let has_leviathan = fauna.iter().any(|(_, _, cz, ft, _)| {
            *ft == FaunaType::Leviathan && cz.0.0 == target_zone
        });
        if !has_leviathan {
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
            };
            continue;
        }

        // Agent must have energy
        if energy.current <= 0.0 {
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
            };
            continue;
        }

        // Start repel
        commands.entity(agent_entity).insert(OngoingAction {
            action: Action::Repel { zone: target_zone },
            ticks_remaining: repel_duration,
            target_entity: None,
        });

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
    zones: Query<(&ZoneId, &ThawState, &BiosphereActivity), With<ZoneBounds>>,
    mut agents: Query<(
        &AgentId,
        &CurrentZone,
        &mut BiosphereExposure,
        &mut CorruptionState,
    ), With<AgentId>>,
) {
    let dt = clock.dt as f32;
    let corruption_cfg = &config.0.corruption;

    // Build zone lookup: zone_id -> (thaw_level, biosphere_activity)
    let zone_data: std::collections::HashMap<u32, (f32, f32)> = zones
        .iter()
        .map(|(zid, thaw, bio)| (zid.0, (thaw.level, bio.level)))
        .collect();

    for (_agent_id, current_zone, mut exposure, mut corruption) in agents.iter_mut() {
        let (thaw_level, bio_activity) = zone_data
            .get(&current_zone.0 .0)
            .copied()
            .unwrap_or((0.0, 0.0));

        // Exposure accumulation or decay
        if thaw_level > corruption_cfg.exposure_threshold {
            exposure.level += bio_activity * corruption_cfg.base_rate * dt;
        } else {
            exposure.level = (exposure.level - corruption_cfg.decay_rate * dt).max(0.0);
        }

        // State transitions
        match *corruption {
            CorruptionState::Clean => {
                if exposure.level >= corruption_cfg.onset_threshold {
                    *corruption = CorruptionState::Blending { ratio: 0.0 };
                }
            }
            CorruptionState::Blending { ratio } => {
                let new_ratio = (ratio + corruption_cfg.assimilation_rate * dt).min(1.0);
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
                        return Action::Deposit { target: 0, slot: slot_idx };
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

// Helper: find which zone a position is in
pub fn find_zone_for_position(
    pos: &Position2D,
    zones: &[(ZoneId, Position2D, f32)], // (id, center, radius)
) -> Option<ZoneId> {
    zones
        .iter()
        .filter(|(_, center, radius)| distance(pos, center) <= *radius)
        .min_by(|(_, ca, _), (_, cb, _)| {
            let da = distance(pos, ca);
            let db = distance(pos, cb);
            da.partial_cmp(&db).unwrap_or(std::cmp::Ordering::Equal)
        })
        .map(|(id, _, _)| *id)
}
