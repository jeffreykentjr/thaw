use bevy_ecs::prelude::*;

use crate::config::{EpisodeConfig, GameParams, Position2D};
use crate::ecs::components::{
    Action, ActionBuffer, ActionOutcome, ActionResult, ActionSummary, AgentId, BandwidthBudget,
    BiosphereActivity, CommInterference, CorruptionState, CurrentZone, Message, MessageInbox,
    MessageOutbox, MessageTarget, MessagesReceivedThisTick, MessagesSentThisTick, Position,
    ResourceNodeId, ResourceNodeType, ZoneBounds, ZoneId,
};
use crate::ecs::resources::*;
use crate::systems::simulation::distance;

fn min_route_center_distance(config: &EpisodeConfig) -> f32 {
    let zone_positions: std::collections::HashMap<u32, Position2D> = config
        .map
        .zones
        .iter()
        .map(|zone| (zone.zone_id, zone.position))
        .collect();

    config
        .map
        .routes
        .iter()
        .filter_map(|route| {
            let a = zone_positions.get(&route.zone_a)?;
            let b = zone_positions.get(&route.zone_b)?;
            Some(distance(a, b))
        })
        .min_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal))
        .unwrap_or(0.0)
}

pub fn effective_comm_range(
    config: &EpisodeConfig,
    params: &GameParams,
    power_status: &PowerStatus,
    zone_interference: f32,
    has_comm_relay: bool,
) -> f32 {
    let mut effective_range =
        params.comm_base_range * (1.0 - zone_interference) * power_status.comm_range_factor;

    if has_comm_relay {
        effective_range *= 1.5;
    }

    effective_range.max(min_route_center_distance(config))
}

/// Each tick, refill each agent's bandwidth budget.
pub fn refill_bandwidth(mut agents: Query<&mut BandwidthBudget, With<AgentId>>) {
    for mut budget in agents.iter_mut() {
        budget.remaining = (budget.remaining + budget.refill_per_tick).min(budget.max);
    }
}

/// Process outbox messages: check bandwidth budget, drop messages that exceed it.
/// Messages that pass the budget check stay in the outbox for deliver_messages.
pub fn consume_messages(
    mut agents: Query<(&mut MessageOutbox, &mut BandwidthBudget), With<AgentId>>,
) {
    for (mut outbox, mut budget) in agents.iter_mut() {
        let mut kept = Vec::new();
        for (msg, target) in outbox.messages.drain(..) {
            let cost = msg.payload.bandwidth_cost();
            if budget.remaining >= cost {
                budget.remaining -= cost;
                kept.push((msg, target));
            }
            // else: message dropped silently (insufficient bandwidth)
        }
        outbox.messages = kept;
    }
}

/// Route messages from outboxes to inboxes based on range and interference.
pub fn deliver_messages(
    config: Res<EpisodeConfigRes>,
    params: Res<GameParamsRes>,
    power_status: Res<PowerStatus>,
    zones: Query<(&ZoneId, &CommInterference), With<ZoneBounds>>,
    mut outboxes: Query<(&AgentId, &Position, &CurrentZone, &mut MessageOutbox), With<AgentId>>,
    mut inboxes: Query<
        (
            &AgentId,
            &Position,
            &mut MessageInbox,
            &mut MessagesReceivedThisTick,
        ),
        With<AgentId>,
    >,
    structures: Query<
        (&CurrentZone, &crate::ecs::components::Structure),
        With<crate::ecs::components::StructureId>,
    >,
) {
    // Build zone interference lookup
    let zone_interference: std::collections::HashMap<u32, f32> =
        zones.iter().map(|(zid, ci)| (zid.0, ci.factor)).collect();

    // Build set of zones containing an operational CommRelay
    let comm_relay_zones: std::collections::HashSet<u32> = structures
        .iter()
        .filter(|(_, s)| {
            s.structure_type == crate::ecs::components::StructureType::CommRelay && s.operational
        })
        .map(|(cz, _)| cz.0.0)
        .collect();

    // Collect all messages to deliver (sender_id, message, target, effective_range)
    let mut to_deliver: Vec<(u32, Position2D, Message, MessageTarget, f32)> = Vec::new();

    for (sender_id, sender_pos, sender_zone, mut outbox) in outboxes.iter_mut() {
        if outbox.messages.is_empty() {
            continue;
        }

        let interference = zone_interference
            .get(&sender_zone.0.0)
            .copied()
            .unwrap_or(0.0);
        let effective_range = effective_comm_range(
            &config.0,
            &params.0,
            &power_status,
            interference,
            comm_relay_zones.contains(&sender_zone.0.0),
        );

        for (msg, target) in outbox.messages.drain(..) {
            to_deliver.push((sender_id.0, sender_pos.0, msg, target, effective_range));
        }
    }

    // Deliver each message
    for (sender_id, sender_pos, msg, target, effective_range) in to_deliver {
        match &target {
            MessageTarget::Agent(target_id) => {
                // Targeted: deliver only if target is within range
                for (aid, apos, mut inbox, mut recv_count) in inboxes.iter_mut() {
                    if aid.0 == *target_id {
                        if distance(&sender_pos, &apos.0) <= effective_range {
                            inbox.messages.push(msg.clone());
                            recv_count.0 += 1;
                        }
                        break;
                    }
                }
            }
            MessageTarget::Broadcast => {
                // Broadcast: deliver to all agents within range (except sender)
                for (aid, apos, mut inbox, mut recv_count) in inboxes.iter_mut() {
                    if aid.0 == sender_id {
                        continue;
                    }
                    if distance(&sender_pos, &apos.0) <= effective_range {
                        inbox.messages.push(msg.clone());
                        recv_count.0 += 1;
                    }
                }
            }
        }
    }
}

/// Inject false messages from corrupted agents into their outboxes.
/// Runs after deliver_messages to add fake comms for the next tick.
#[allow(clippy::type_complexity)]
pub fn inject_corrupt_messages(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    mut rng: ResMut<SimRng>,
    mut agents: Query<(&AgentId, &Position, &CorruptionState, &mut MessageOutbox), With<AgentId>>,
    zones: Query<(&ZoneId, &Position, &BiosphereActivity), With<ZoneBounds>>,
    resource_nodes: Query<
        (&ResourceNodeId, &Position, &ResourceNodeType),
        (With<ResourceNodeId>, Without<AgentId>, Without<ZoneBounds>),
    >,
) {
    use crate::ecs::components::{Message, MessagePayload, MessageTarget, ResourceType};
    use rand::Rng;

    let corruption_cfg = &config.0.corruption;

    // Collect resource node positions for false sightings
    let nodes: Vec<(u32, Position2D, ResourceType)> = resource_nodes
        .iter()
        .map(|(nid, pos, rt)| (nid.0, pos.0, rt.0))
        .collect();

    // Collect zone centers for offset calculations
    let zone_centers: Vec<Position2D> = zones.iter().map(|(_, pos, _)| pos.0).collect();

    for (agent_id, agent_pos, corruption, mut outbox) in agents.iter_mut() {
        let ratio = match corruption {
            CorruptionState::Blending { ratio } => *ratio,
            CorruptionState::Assimilated => 1.0,
            CorruptionState::Clean => continue,
        };

        if ratio >= corruption_cfg.sabotage_ceiling {
            // Overt phase: go silent, no injected messages
            continue;
        }

        if ratio < corruption_cfg.mimic_ceiling {
            // Mimic phase: occasionally send slightly inaccurate ResourceSighting
            // ~5% chance per tick
            if rng.0.random_range(0.0f32..1.0) < 0.05 {
                let node_idx = if nodes.is_empty() {
                    0
                } else {
                    rng.0.random_range(0..nodes.len() as u32) as usize
                };
                if let Some((_nid, npos, rtype)) = nodes.get(node_idx) {
                    let offset_x = rng.0.random_range(-50.0f32..50.0);
                    let offset_y = rng.0.random_range(-50.0f32..50.0);
                    // Clamp offset to 20-50 unit range
                    let offset_mag = (offset_x * offset_x + offset_y * offset_y).sqrt();
                    let (ox, oy) = if offset_mag < 20.0 && offset_mag > 0.0 {
                        (offset_x * 20.0 / offset_mag, offset_y * 20.0 / offset_mag)
                    } else {
                        (offset_x, offset_y)
                    };
                    let fake_pos = Position2D {
                        x: npos.x + ox,
                        y: npos.y + oy,
                    };
                    let msg = Message {
                        sender: agent_id.0,
                        tick: clock.tick,
                        payload: MessagePayload::ResourceSighting {
                            position: fake_pos,
                            resource_type: *rtype,
                            quantity: rng.0.random_range(5.0f32..30.0),
                        },
                    };
                    outbox.messages.push((msg, MessageTarget::Broadcast));
                }
            }
        } else {
            // Sabotage phase: send false ResourceSightings and ThreatAlerts
            // ~15% chance per tick for ResourceSighting
            if rng.0.random_range(0.0f32..1.0) < 0.15 {
                let fake_pos = if !zone_centers.is_empty() {
                    let idx = rng.0.random_range(0..zone_centers.len());
                    let center = zone_centers[idx];
                    Position2D {
                        x: center.x + rng.0.random_range(-100.0f32..100.0),
                        y: center.y + rng.0.random_range(-100.0f32..100.0),
                    }
                } else {
                    Position2D {
                        x: agent_pos.0.x + rng.0.random_range(-200.0f32..200.0),
                        y: agent_pos.0.y + rng.0.random_range(-200.0f32..200.0),
                    }
                };

                let resource_types = [
                    ResourceType::GeothermalOre,
                    ResourceType::CryoCrystal,
                    ResourceType::XenofloraSample,
                ];
                let rtype = resource_types[rng.0.random_range(0..3)];

                let msg = Message {
                    sender: agent_id.0,
                    tick: clock.tick,
                    payload: MessagePayload::ResourceSighting {
                        position: fake_pos,
                        resource_type: rtype,
                        quantity: rng.0.random_range(10.0f32..50.0),
                    },
                };
                outbox.messages.push((msg, MessageTarget::Broadcast));
            }

            // ~10% chance per tick for false ThreatAlert
            if rng.0.random_range(0.0f32..1.0) < 0.10 {
                let fake_pos = Position2D {
                    x: agent_pos.0.x + rng.0.random_range(-150.0f32..150.0),
                    y: agent_pos.0.y + rng.0.random_range(-150.0f32..150.0),
                };
                let msg = Message {
                    sender: agent_id.0,
                    tick: clock.tick,
                    payload: MessagePayload::ThreatAlert {
                        position: fake_pos,
                        fauna_count: rng.0.random_range(2..8),
                    },
                };
                outbox.messages.push((msg, MessageTarget::Broadcast));
            }
        }
    }
}

/// Handle SendMessage actions: move message from ActionBuffer into outbox,
/// set outcome to Success immediately.
pub fn handle_send_message(
    clock: Res<SimClock>,
    mut counters: ResMut<LifetimeCounters>,
    mut agents: Query<
        (
            &AgentId,
            &mut ActionBuffer,
            &mut ActionOutcome,
            &mut MessageOutbox,
            &mut MessagesSentThisTick,
        ),
        With<AgentId>,
    >,
) {
    for (agent_id, mut buffer, mut outcome, mut outbox, mut msgs_sent) in agents.iter_mut() {
        if let Action::SendMessage {
            ref message,
            ref target,
        } = buffer.0
        {
            // Stamp the message with sender and tick
            let mut msg = message.clone();
            msg.sender = agent_id.0;
            msg.tick = clock.tick;

            outbox.messages.push((msg, target.clone()));
            counters.total_messages_sent += 1;
            msgs_sent.0 += 1;

            let summary = ActionSummary {
                action_type: "send_message".to_string(),
                target: None,
            };
            *outcome = ActionOutcome {
                action_submitted: summary.clone(),
                action_executed: summary,
                result: ActionResult::Success,
                detail: None,
            };

            // Reset buffer to Noop so it doesn't re-trigger
            buffer.0 = Action::Noop;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::{deliver_messages, effective_comm_range};
    use crate::config::{
        AgentConfig, BandwidthConfig, CorruptionConfig, EpisodeConfig, FaunaConfig, GameMode,
        GameParams, MapConfig, OutpostConfig, Position2D, RouteConfig, SubsystemConfig, ThawConfig,
        ZoneConfig,
    };
    use crate::ecs::components::{
        AgentId, CommInterference, CurrentZone, Message, MessageInbox, MessageOutbox,
        MessagePayload, MessageTarget, MessagesReceivedThisTick, Position, ZoneBounds, ZoneId,
    };
    use crate::ecs::resources::{EpisodeConfigRes, GameParamsRes, PowerStatus};
    use bevy_ecs::prelude::*;

    fn comm_test_config(route_distance: f32) -> EpisodeConfig {
        EpisodeConfig {
            seed: 1,
            tick_rate: 60,
            realtime_lock: false,
            max_ticks: Some(60),
            game_mode: GameMode::Endurance,
            map: MapConfig {
                zones: vec![
                    ZoneConfig {
                        zone_id: 0,
                        position: Position2D { x: 0.0, y: 0.0 },
                        radius: 20.0,
                        initial_terrain: "frozen".to_string(),
                        initial_thaw_level: 0.0,
                    },
                    ZoneConfig {
                        zone_id: 1,
                        position: Position2D {
                            x: route_distance,
                            y: 0.0,
                        },
                        radius: 20.0,
                        initial_terrain: "frozen".to_string(),
                        initial_thaw_level: 0.0,
                    },
                ],
                routes: if route_distance > 0.0 {
                    vec![RouteConfig {
                        route_id: 0,
                        zone_a: 0,
                        zone_b: 1,
                        initial_traversable: true,
                        base_traversal_cost: 1.0,
                    }]
                } else {
                    vec![]
                },
            },
            thaw: ThawConfig {
                thaw_rate: 0.0,
                thaw_centers: vec![],
                acceleration: 0.0,
            },
            outpost: OutpostConfig {
                zone_id: 0,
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
                spawn_zone: 0,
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
            resources: vec![],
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

    #[test]
    fn effective_comm_range_clamps_to_shortest_route_and_applies_relay_bonus() {
        let config = comm_test_config(25.0);
        let params = GameParams::default();
        let power_status = PowerStatus {
            operational: false,
            comm_range_factor: 0.5,
            perception_factor: 0.75,
        };

        let without_relay = effective_comm_range(&config, &params, &power_status, 0.8, false);
        let with_relay = effective_comm_range(&config, &params, &power_status, 0.8, true);

        assert!((without_relay - 25.0).abs() < 1e-4);
        assert!((with_relay - 30.0).abs() < 1e-4);
    }

    #[test]
    fn deliver_messages_silently_drops_out_of_range_messages() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(deliver_messages);

        let mut params = GameParams::default();
        params.comm_base_range = 10.0;

        world.insert_resource(EpisodeConfigRes(comm_test_config(0.0)));
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(PowerStatus::default());

        world.spawn((
            ZoneId(0),
            CommInterference { factor: 0.0 },
            ZoneBounds { radius: 20.0 },
        ));
        world.spawn((
            ZoneId(1),
            CommInterference { factor: 0.0 },
            ZoneBounds { radius: 20.0 },
        ));

        world.spawn((
            AgentId(0),
            Position(Position2D { x: 0.0, y: 0.0 }),
            CurrentZone(ZoneId(0)),
            MessageOutbox {
                messages: vec![(
                    Message {
                        sender: 0,
                        tick: 0,
                        payload: MessagePayload::RoleDeclaration {
                            role: "scout".to_string(),
                        },
                    },
                    MessageTarget::Agent(1),
                )],
            },
        ));

        let receiver = world
            .spawn((
                AgentId(1),
                Position(Position2D { x: 50.0, y: 0.0 }),
                CurrentZone(ZoneId(1)),
                MessageInbox::default(),
                MessagesReceivedThisTick(0),
            ))
            .id();

        schedule.run(&mut world);
        world.flush();

        let inbox = world.get::<MessageInbox>(receiver).unwrap();
        let received = world.get::<MessagesReceivedThisTick>(receiver).unwrap();
        assert!(inbox.messages.is_empty());
        assert_eq!(received.0, 0);
    }
}
