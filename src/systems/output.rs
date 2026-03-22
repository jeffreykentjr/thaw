use bevy_ecs::prelude::*;

use crate::config::Position2D;
use crate::ecs::components::*;
use crate::ecs::resources::*;
use crate::net::{self, ZmqSockets};
use crate::net::protocol::*;
use crate::systems::simulation::distance;

/// Publish per-agent observations to the ZMQ PUB socket.
pub fn export_observations(
    clock: Res<SimClock>,
    sockets: Res<ZmqSockets>,
    params: Res<GameParamsRes>,
    mut rng: ResMut<SimRng>,
    agents: Query<(
        &AgentId,
        &Position,
        &Velocity,
        &CurrentZone,
        &Energy,
        &Exhausted,
        &PerceptionRange,
        &ActionBuffer,
        &ActionOutcome,
        &BandwidthBudget,
        &BiosphereExposure,
        &CorruptionState,
        &Inventory,
    ), With<AgentId>>,
    zones: Query<(&ZoneId, &Terrain, &ThawState, &BiosphereActivity, &HarvestNoise), With<ZoneBounds>>,
    resource_nodes: Query<(
        &ResourceNodeId,
        &Position,
        &ResourceNodeType,
        &ResourceQuantity,
        &ResourceQuality,
        &Accessible,
    ), (With<ResourceNodeId>, Without<AgentId>)>,
    outpost: Query<(
        &Outpost,
        &ThermalRegulator,
        &PowerGenerator,
        &Biofilter,
        &ProcessingStation,
        &Integrity,
        &ContaminationLevel,
        Option<&ExtractionDepot>,
    )>,
    gathering_agents: Query<(&AgentId, &ActionBuffer, Option<&OngoingAction>), With<AgentId>>,
) {
    use rand::Rng;

    let visible_zones: Vec<VisibleZone> = zones
        .iter()
        .map(|(id, terrain, thaw, bio, noise)| VisibleZone {
            zone_id: id.0,
            terrain: format!("{:?}", terrain),
            thaw_level: thaw.level,
            biosphere_activity: bio.level,
            has_leviathan: false,
            noise_level: noise.level,
        })
        .collect();

    let base_status = build_base_status(&outpost);

    // Collect all agent positions for visible_agents computation
    let all_agents: Vec<(u32, Position2D, String, bool)> = agents
        .iter()
        .map(|(id, pos, _, _, _, exhausted, _, action, _, _, _, _, _)| {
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
        })
        .collect();

    // Collect all resource node data for visibility checks
    let all_nodes: Vec<(u64, Position2D, &str, f32, f32, bool)> = resource_nodes
        .iter()
        .map(|(id, pos, rtype, qty, quality, accessible)| {
            let type_str = match rtype.0 {
                ResourceType::GeothermalOre => "GeothermalOre",
                ResourceType::CryoCrystal => "CryoCrystal",
                ResourceType::XenofloraSample => "XenofloraSample",
            };
            (id.0 as u64, pos.0, type_str, qty.current, quality.0, accessible.0)
        })
        .collect();

    // Build map of which agent is gathering which node
    let mut node_gatherer: std::collections::HashMap<u64, u32> = std::collections::HashMap::new();
    for (aid, action_buf, ongoing) in gathering_agents.iter() {
        if let Action::Gather { resource_node } = &action_buf.0 {
            if ongoing.is_some() {
                node_gatherer.insert(*resource_node, aid.0);
            }
        }
    }

    let gather_range = params.0.gather_range;
    for (
        agent_id,
        pos,
        vel,
        zone,
        energy,
        exhausted,
        perception,
        _action_buffer,
        action_outcome,
        bandwidth,
        exposure,
        corruption,
        inventory,
    ) in agents.iter()
    {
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
        let self_state = SelfState {
            position: pos.0,
            velocity: vel.0,
            energy: energy.current,
            max_energy: energy.max,
            is_exhausted: exhausted.0,
            current_zone: zone.0 .0,
            bandwidth_remaining: bandwidth.remaining,
            biosphere_exposure: exposure.level,
            corruption_phase: corruption.phase_name().to_string(),
            inventory: inventory_wire,
        };

        // Visible agents: other agents within perception range
        let visible_agents: Vec<VisibleAgent> = all_agents
            .iter()
            .filter(|(id, other_pos, _, _)| {
                *id != agent_id.0
                    && distance(&pos.0, other_pos) <= perception.0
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
            .filter(|(_, node_pos, _, _, _, _)| {
                distance(&pos.0, node_pos) <= perception.0
            })
            .map(|(node_id, node_pos, rtype, quantity, quality, accessible)| {
                let dist = distance(&pos.0, node_pos);
                // Noise factor: 0 at distance 0, 0.3 at max perception range
                let noise_factor = if perception.0 > 0.0 {
                    (dist / perception.0) * 0.3
                } else {
                    0.0
                };
                // Apply noise to quantity and quality estimates
                let noise_offset: f32 = rng.0.random_range(-noise_factor..noise_factor);
                let est_quantity = (*quantity * (1.0 + noise_offset)).max(0.0);
                let est_quality = (*quality * (1.0 + noise_offset * 0.5)).clamp(0.0, 1.0);

                VisibleResource {
                    node_id: *node_id,
                    position: *node_pos,
                    resource_type: rtype.to_string(),
                    estimated_quantity: est_quantity,
                    estimated_quality: est_quality,
                    accessible: *accessible,
                    being_gathered_by: node_gatherer.get(node_id).copied(),
                }
            })
            .collect();

        // can_gather: accessible nodes within gather_range with quantity, agent has empty slot
        let has_empty_slot = inventory.has_empty_slot();
        let can_gather: Vec<GatherTarget> = if has_empty_slot && !exhausted.0 {
            all_nodes
                .iter()
                .filter(|(_, node_pos, _, quantity, _, accessible)| {
                    *accessible
                        && *quantity > 0.0
                        && distance(&pos.0, node_pos) <= gather_range
                })
                .map(|(node_id, node_pos, rtype, quantity, quality, _)| {
                    let dist = distance(&pos.0, node_pos);
                    let noise_factor = if perception.0 > 0.0 {
                        (dist / perception.0) * 0.3
                    } else {
                        0.0
                    };
                    let noise_offset: f32 = rng.0.random_range(-noise_factor..noise_factor);

                    GatherTarget {
                        node_id: *node_id,
                        resource_type: rtype.to_string(),
                        position: *node_pos,
                        estimated_quantity: (*quantity * (1.0 + noise_offset)).max(0.0),
                        estimated_quality: (*quality * (1.0 + noise_offset * 0.5)).clamp(0.0, 1.0),
                    }
                })
                .collect()
        } else {
            vec![]
        };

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
                result: format!("{:?}", action_outcome.result),
                detail: action_outcome.detail.clone(),
            }),
            available_actions: AvailableActions {
                can_move: !exhausted.0 || energy.current > 0.0,
                can_gather,
            },
            visible_agents,
            visible_zones: visible_zones.clone(),
            visible_resources,
            base_status: base_status.clone(),
            messages: vec![],
            events: vec![],
        };

        let payload = net::serialize(&obs, sockets.use_json);
        let msg = net::build_obs_message(agent_id.0, clock.tick, &payload);

        if let Err(e) = sockets.obs_pub.send(&msg, zmq::DONTWAIT) {
            if e != zmq::Error::EAGAIN {
                eprintln!("thaw: obs pub send error: {}", e);
            }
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
) {
    let zone_count = zones.iter().count() as f32;
    let thaw_progress = if zone_count > 0.0 {
        zones.iter().map(|t| t.level).sum::<f32>() / zone_count
    } else {
        0.0
    };

    let base_integrity = outpost.iter().next().map(|i| i.0).unwrap_or(0.0);

    let state = GlobalState {
        tick: clock.tick,
        sim_time: clock.sim_time,
        base_integrity,
        thaw_progress,
        agent_count: agents.iter().count() as u32,
        active_disasters: vec![],
        fauna_count: 0,
    };

    let payload = net::serialize(&state, sockets.use_json);
    let msg = net::build_state_message(clock.tick, &payload);

    if let Err(e) = sockets.state_pub.send(&msg, zmq::DONTWAIT) {
        if e != zmq::Error::EAGAIN {
            eprintln!("thaw: state pub send error: {}", e);
        }
    }
}

fn build_base_status(
    outpost: &Query<(
        &Outpost,
        &ThermalRegulator,
        &PowerGenerator,
        &Biofilter,
        &ProcessingStation,
        &Integrity,
        &ContaminationLevel,
        Option<&ExtractionDepot>,
    )>,
) -> BaseStatus {
    if let Some((_, thermal, power, biofilter, station, integrity, contamination, depot)) =
        outpost.iter().next()
    {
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
                heat_cells: StoredVsRequired { stored: d.heat_cells, required: 0 },
                fuel_rods: StoredVsRequired { stored: d.fuel_rods, required: 0 },
                filter_compound: StoredVsRequired { stored: d.filter_compound, required: 0 },
                ticks_until_extraction: 0,
            }),
        }
    } else {
        BaseStatus {
            integrity: 0.0,
            thermal: SubsystemStatus { buffer: 0.0, buffer_max: 0.0, health: 0.0, operational: false },
            power: SubsystemStatus { buffer: 0.0, buffer_max: 0.0, health: 0.0, operational: false },
            biofilter: SubsystemStatus { buffer: 0.0, buffer_max: 0.0, health: 0.0, operational: false },
            contamination_level: 0.0,
            processing_station: ProcessingStationStatus { total_slots: 0, occupied_slots: 0, operational: false },
            extraction_depot: None,
        }
    }
}

// -- Handshake system (runs in Update, not FixedUpdate, for responsiveness) --

pub fn handle_control_messages(
    sockets: Res<ZmqSockets>,
    config: Res<EpisodeConfigRes>,
    mut registry: ResMut<crate::net::AgentRegistry>,
    use_tcp: Res<UseTcp>,
) {
    crate::net::process_control_messages(&sockets, &mut registry, &config.0, use_tcp.0);
}
