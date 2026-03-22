use bevy_ecs::prelude::*;

use crate::config::Position2D;
use crate::ecs::components::{
    Action, ActionBuffer, ActionOutcome, ActionResult, ActionSummary, AgentId, BandwidthBudget,
    BiosphereActivity, CommInterference, CorruptionState, CurrentZone, Message, MessageInbox,
    MessageOutbox, MessageTarget, MessagesReceivedThisTick, MessagesSentThisTick, Position,
    ResourceNodeId, ResourceNodeType, ZoneBounds, ZoneId,
};
use crate::ecs::resources::*;
use crate::systems::simulation::distance;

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
        let mut effective_range =
            params.0.comm_base_range * (1.0 - interference) * power_status.comm_range_factor;

        // CommRelay in sender's zone provides a 50% range bonus
        if comm_relay_zones.contains(&sender_zone.0.0) {
            effective_range *= 1.5;
        }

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
