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

                // Check exhaustion
                if exhausted.0 {
                    // Exhausted agents move at half speed but can still move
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
                let energy_cost = params.0.base_move_cost * move_dist * terrain_cost * dt;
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
    outpost_query: Query<(&Outpost, &CurrentZone, &ThermalRegulator)>,
    mut agents: Query<(&AgentId, &CurrentZone, &mut Energy, &mut Exhausted), Without<Outpost>>,
) {
    let dt = clock.dt as f32;

    // Check if outpost thermal is operational
    let (outpost_zone, thermal_ok) = outpost_query
        .iter()
        .next()
        .map(|(_, zone, thermal)| (zone.0, thermal.health > 0.0 && thermal.buffer > 0.0))
        .unwrap_or((ZoneId(0), false));

    for (_agent_id, zone, mut energy, mut exhausted) in agents.iter_mut() {
        // Regen energy at outpost if thermal is operational
        if zone.0 == outpost_zone && thermal_ok {
            energy.current = (energy.current + energy.regen_rate * dt).min(energy.max);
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

                // Ongoing gather for same target. Tick it down.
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
