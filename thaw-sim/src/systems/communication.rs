use bevy_ecs::prelude::*;
use rand::Rng;

use crate::config::{EpisodeConfig, GameParams, Position2D};
use crate::ecs::components::{
    AgentId, BandwidthBudget, BiosphereActivity, CommInterference, CorruptionState, CurrentZone,
    Message, MessageInbox, MessageOutbox, MessageTarget, MessagesReceivedThisTick,
    MessagesSentThisTick, PerceptionRange, Position, ResourceNodeId, ResourceNodeType, ZoneBounds,
    ZoneId,
};
use crate::ecs::resources::*;
use crate::systems::simulation::distance;
use thaw_protocol::{MessagePayload, MessageReceipt};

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
    effective_comm_range_with_pollution(
        config,
        params,
        power_status,
        zone_interference,
        0.0,
        has_comm_relay,
    )
}

pub fn effective_comm_range_with_pollution(
    config: &EpisodeConfig,
    params: &GameParams,
    power_status: &PowerStatus,
    zone_interference: f32,
    pollution_level: f32,
    has_comm_relay: bool,
) -> f32 {
    effective_comm_range_with_weather(
        config,
        params,
        power_status,
        zone_interference,
        pollution_level,
        1.0,
        has_comm_relay,
    )
}

pub fn effective_comm_range_with_weather(
    config: &EpisodeConfig,
    params: &GameParams,
    power_status: &PowerStatus,
    zone_interference: f32,
    pollution_level: f32,
    weather_multiplier: f32,
    has_comm_relay: bool,
) -> f32 {
    let signal_loss = params.pollution_signal_loss.map_or(0.0, |coefficient| {
        pollution_level.clamp(0.0, 1.0) * coefficient
    });
    // Independent interference sources compose as remaining signal strength.
    let combined_interference = 1.0 - (1.0 - zone_interference) * (1.0 - signal_loss);
    let mut effective_range = if params.pollution_signal_loss.is_none() {
        // Preserve the legacy floating-point operations exactly when disabled.
        params.comm_base_range * (1.0 - zone_interference) * power_status.comm_range_factor
    } else {
        params.comm_base_range * (1.0 - combined_interference) * power_status.comm_range_factor
    };

    if has_comm_relay {
        effective_range *= 1.5;
    }

    let effective_range = effective_range.max(min_route_center_distance(config));
    let effective_range = if weather_multiplier == 1.0 {
        effective_range
    } else {
        effective_range * weather_multiplier
    };
    config
        .agents
        .bandwidth
        .range_limit
        .map_or(effective_range, |limit| effective_range.min(limit))
}

/// Refill each agent's bandwidth budget by `refill_per_tick`, on ticks
/// divisible by `[agents.bandwidth] refill_every_ticks` (every tick by
/// default).
pub fn refill_bandwidth(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    mut agents: Query<&mut BandwidthBudget, With<AgentId>>,
) {
    let every = u64::from(config.0.agents.bandwidth.refill_every_ticks.max(1));
    if !clock.tick.is_multiple_of(every) {
        return;
    }
    for mut budget in agents.iter_mut() {
        budget.remaining = (budget.remaining + budget.refill_per_tick).min(budget.max);
    }
}

/// The zone a point lies in: the one whose center is nearest (the lower
/// id on a tie), as a scientist standing there would be placed.
pub fn zone_of_point(config: &EpisodeConfig, point: Position2D) -> Option<u32> {
    config
        .map
        .zones
        .iter()
        .min_by(|a, b| {
            distance(&a.position, &point)
                .total_cmp(&distance(&b.position, &point))
                .then(a.zone_id.cmp(&b.zone_id))
        })
        .map(|z| z.zone_id)
}

/// Whether a ping names a place its sender may name (docs/play/pings.md):
/// a zone of the map, and, when it carries a point, one inside that zone
/// that the sender can see from `sender` = (its position, its effective
/// perception range). A sender cannot probe hidden ground with a ping.
pub fn ping_placement_ok(
    config: &EpisodeConfig,
    zone_id: u32,
    point: Option<Position2D>,
    sender: Option<(Position2D, f32)>,
) -> bool {
    if !config.map.zones.iter().any(|z| z.zone_id == zone_id) {
        return false;
    }
    let Some(point) = point else {
        return true;
    };
    if !point.x.is_finite() || !point.y.is_finite() {
        return false;
    }
    let Some((at, sight)) = sender else {
        return false;
    };
    zone_of_point(config, point) == Some(zone_id) && distance(&at, &point) <= sight
}

/// A scientist's effective perception range, as its observation uses it.
fn sight(config: &EpisodeConfig, power: Option<&PowerStatus>, range: f32) -> f32 {
    crate::systems::output::effective_perception_ranges(
        range,
        config.agents.perception_noise_range,
        power.map_or(1.0, |p| p.perception_factor),
    )
    .0
}

/// The message as recipient `at` (its position and effective perception
/// range) receives it: a ping keeps its point only when the recipient can
/// see that point; otherwise it names the zone alone, so a ping never
/// shows a recipient ground it has not seen.
pub fn as_received(message: &Message, at: Option<(Position2D, f32)>) -> Message {
    let mut out = message.clone();
    if let MessagePayload::Ping { position, .. } = &mut out.payload
        && let Some(point) = *position
        && at.is_none_or(|(p, range)| distance(&p, &point) > range)
    {
        *position = None;
    }
    out
}

/// A receipt for a message sent this tick. `delivered_to` is filled by
/// `deliver_messages`.
fn receipt(sent: &SentMessage, cost: u32, status: &str) -> MessageReceipt {
    MessageReceipt {
        tick: sent.message.tick,
        target: sent.target.clone(),
        kind: sent.message.payload.kind().to_string(),
        cost,
        status: status.to_string(),
        delivered_to: Vec::new(),
        delivered_at_tick: None,
    }
}

/// Charge the bandwidth budget for outgoing messages.
///
/// First the outbox, which holds only messages `inject_corrupt_messages`
/// queued on the previous tick: those that fit are kept for delivery and the
/// rest are dropped, with no receipt and no count, as before. Each is
/// recorded in `MessageReceipts::injected` for the spectator stream, which
/// no observation reads.
///
/// Then the messages each scientist sent this tick, in the order the sim read
/// them. Each gets a receipt. A target that is not another agent is
/// `invalid_target` and a payload whose text is over `TEXT_MAX_BYTES` is
/// `too_long`; neither is charged. A message the remaining budget cannot
/// cover is `no_bandwidth` and is not charged. The rest are charged, counted
/// as sent, and left for `deliver_messages`.
///
/// P4: a message from a quarantined scientist is `quarantined` and is not
/// charged (`p4_design.md` section 5.3).
#[allow(clippy::too_many_arguments)]
pub fn consume_messages(
    mut counters: ResMut<LifetimeCounters>,
    mut sends: ResMut<MessageReceipts>,
    mut agents: Query<
        (
            &AgentId,
            &mut MessageOutbox,
            &mut BandwidthBudget,
            &mut MessagesSentThisTick,
        ),
        With<AgentId>,
    >,
    program: Option<Res<crate::corruption_program::CorruptionProgram>>,
    mut corruption_log: Option<ResMut<crate::corruption_log::CorruptionLog>>,
    config: Option<Res<EpisodeConfigRes>>,
    power_status: Option<Res<PowerStatus>>,
    places: Query<(&AgentId, &Position, Option<&PerceptionRange>)>,
) {
    let quarantined = |agent: u32| program.as_ref().is_some_and(|p| p.is_quarantined(agent));
    let agent_ids: std::collections::BTreeSet<u32> =
        agents.iter().map(|(aid, _, _, _)| aid.0).collect();
    for (agent_id, mut outbox, mut budget, mut msgs_sent) in agents.iter_mut() {
        let mut kept = Vec::new();
        let mut injected = Vec::new();
        let cost_of = |payload: &MessagePayload| {
            config.as_ref().map_or(payload.bandwidth_cost(), |c| {
                c.0.agents.bandwidth.cost_of(payload)
            })
        };
        for (msg, target) in outbox.messages.drain(..) {
            let cost = cost_of(&msg.payload);
            let mut record = SentMessage {
                message: msg.clone(),
                target: target.clone(),
                receipt: None,
                awaiting_delivery: false,
            };
            if budget.remaining >= cost {
                budget.remaining -= cost;
                record.awaiting_delivery = true;
                record.receipt = Some(receipt(&record, cost, "delivered"));
                kept.push((msg, target));
            } else {
                // Dropped: no observation hears of it.
                record.receipt = Some(receipt(&record, 0, "no_bandwidth"));
            }
            injected.push(record);
        }
        outbox.messages = kept;
        if !injected.is_empty() {
            sends.injected.insert(agent_id.0, injected);
        }

        let Some(sent) = sends.by_sender.get_mut(&agent_id.0) else {
            continue;
        };
        for message in sent.iter_mut() {
            let valid_target = match message.target {
                MessageTarget::Agent(target) => target != agent_id.0 && agent_ids.contains(&target),
                MessageTarget::Broadcast => true,
            };
            let cost = cost_of(&message.message.payload);
            let channel_open = config
                .as_ref()
                .is_none_or(|c| c.0.agents.bandwidth.channel_open(&message.message.payload));
            let placed = match (&message.message.payload, config.as_ref()) {
                (
                    MessagePayload::Ping {
                        zone_id, position, ..
                    },
                    Some(c),
                ) => {
                    let sender = places.iter().find(|(aid, ..)| aid.0 == agent_id.0).map(
                        |(_, pos, range)| {
                            let range = range.map_or(c.0.agents.perception_range, |r| r.0);
                            (pos.0, sight(&c.0, power_status.as_deref(), range))
                        },
                    );
                    ping_placement_ok(&c.0, *zone_id, *position, sender)
                }
                _ => true,
            };
            let (charged, status) = if quarantined(agent_id.0) {
                crate::corruption_log::log_row(
                    &mut corruption_log,
                    message.message.tick,
                    "send_refused",
                    serde_json::json!({
                        "agent": agent_id.0,
                        "kind": message.message.payload.kind(),
                    }),
                );
                (0, "quarantined")
            } else if !valid_target || !placed {
                (0, "invalid_target")
            } else if !channel_open {
                (0, "channel_closed")
            } else if matches!(message.message.payload, MessagePayload::Garbled) {
                (0, "invalid_payload")
            } else if message.message.payload.is_too_long() {
                (0, "too_long")
            } else if budget.remaining < cost {
                (0, "no_bandwidth")
            } else {
                budget.remaining -= cost;
                counters.total_messages_sent += 1;
                msgs_sent.0 += 1;
                message.awaiting_delivery = true;
                (cost, "delivered")
            };
            message.receipt = Some(receipt(message, charged, status));
        }
    }
}

/// Where a delivered message's record is: the sender's list of sends or of
/// injected messages, and its index there.
#[derive(Clone, Copy)]
enum Record {
    Sent(usize),
    Injected(usize),
}

/// Messages to deliver, in order: (sender id, sender position, message,
/// target, effective range, the sender's record of the message when it has
/// one).
type Delivery = (u32, Position2D, Message, MessageTarget, f32, Option<Record>);

/// Route messages to inboxes by comm range: the outbox (injected messages)
/// and then the charged messages each scientist sent this tick. A targeted
/// message reaches its target when it is in range; otherwise its receipt
/// says `out_of_range` (it was charged all the same). A broadcast reaches
/// every other agent in range, and its receipt lists them, possibly none.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn deliver_messages(
    clock: Res<SimClock>,
    running: Res<EpisodeRunning>,
    config: Res<EpisodeConfigRes>,
    params: Res<GameParamsRes>,
    power_status: Res<PowerStatus>,
    tech_state: Option<Res<crate::tech_tree::TechState>>,
    pollution: Option<Res<ExtractionPollution>>,
    mut sends: ResMut<MessageReceipts>,
    mut delayed: ResMut<DelayedMessages>,
    mut rngs: ResMut<SimRngs>,
    mut event_log: ResMut<EventLog>,
    zones: Query<(&ZoneId, &CommInterference), With<ZoneBounds>>,
    mut outboxes: Query<(&AgentId, &Position, &CurrentZone, &mut MessageOutbox), With<AgentId>>,
    mut inboxes: Query<
        (
            &AgentId,
            &Position,
            &mut MessageInbox,
            &mut MessagesReceivedThisTick,
            Option<&PerceptionRange>,
        ),
        With<AgentId>,
    >,
    structures: Query<
        (&CurrentZone, &crate::ecs::components::Structure),
        With<crate::ecs::components::StructureId>,
    >,
) {
    // A message due after the episode's final tick has no recipient
    // observation to enter. The terminal tick itself still routes normally.
    if config.0.agents.bandwidth.delivery_delay_ticks > 0 && !running.0 {
        return;
    }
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

    let mut to_deliver: Vec<Delivery> = Vec::new();

    for (sender_id, sender_pos, sender_zone, mut outbox) in outboxes.iter_mut() {
        let sent = sends.by_sender.get(&sender_id.0);
        let has_sent = sent.is_some_and(|s| s.iter().any(|m| m.awaiting_delivery));
        if outbox.messages.is_empty() && !has_sent {
            continue;
        }

        let interference = zone_interference
            .get(&sender_zone.0.0)
            .copied()
            .unwrap_or(0.0);
        let weather_multiplier = config.0.weather.as_ref().map_or(1.0, |weather| {
            weather.comm_range_multiplier_in_zone(
                clock.tick,
                sender_zone.0.0,
                config.0.outpost.zone_id,
            )
        });
        let research_multiplier = config
            .0
            .tech_tree
            .as_ref()
            .zip(tech_state.as_deref())
            .map_or(1.0, |(tree, state)| {
                state.communication_range_multiplier(tree)
            });
        let effective_range = effective_comm_range_with_weather(
            &config.0,
            &params.0,
            &power_status,
            interference,
            pollution.as_ref().map_or(0.0, |p| p.level(sender_zone.0.0)),
            weather_multiplier * research_multiplier,
            comm_relay_zones.contains(&sender_zone.0.0),
        );

        // The outbox holds the injected messages consume_messages kept, in
        // the order of their records there.
        let mut injected_records = sends
            .injected
            .get(&sender_id.0)
            .map(|records| {
                records
                    .iter()
                    .enumerate()
                    .filter(|(_, r)| r.awaiting_delivery)
                    .map(|(i, _)| i)
                    .collect::<Vec<_>>()
            })
            .unwrap_or_default()
            .into_iter();
        for (msg, target) in outbox.messages.drain(..) {
            to_deliver.push((
                sender_id.0,
                sender_pos.0,
                msg,
                target,
                effective_range,
                injected_records.next().map(Record::Injected),
            ));
        }
        if let Some(sent) = sent {
            for (index, message) in sent.iter().enumerate() {
                if message.awaiting_delivery {
                    to_deliver.push((
                        sender_id.0,
                        sender_pos.0,
                        message.message.clone(),
                        message.target.clone(),
                        effective_range,
                        Some(Record::Sent(index)),
                    ));
                }
            }
        }
    }

    let delay = u64::from(config.0.agents.bandwidth.delivery_delay_ticks);
    let ready: Vec<(Delivery, Option<bool>)> = if delay == 0 {
        to_deliver
            .into_iter()
            .map(|delivery| (delivery, None))
            .collect()
    } else {
        for (sender, sender_position, message, target, effective_range, index) in to_deliver {
            let injected = matches!(index, Some(Record::Injected(_)));
            delayed.pending.push(DelayedMessage {
                due_tick: clock.tick + delay,
                sender,
                sender_position,
                message,
                target,
                effective_range,
                injected,
            });
            let record = match index {
                Some(Record::Sent(i)) => sends
                    .by_sender
                    .get_mut(&sender)
                    .and_then(|items| items.get_mut(i)),
                Some(Record::Injected(i)) => sends
                    .injected
                    .get_mut(&sender)
                    .and_then(|items| items.get_mut(i)),
                None => None,
            };
            if let Some(record) = record {
                record.awaiting_delivery = false;
                if let Some(receipt) = record.receipt.as_mut() {
                    receipt.status = "queued".to_string();
                }
            }
        }
        let mut pending = Vec::new();
        let mut ready = Vec::new();
        for item in std::mem::take(&mut delayed.pending) {
            if item.due_tick <= clock.tick {
                ready.push((
                    (
                        item.sender,
                        item.sender_position,
                        item.message,
                        item.target,
                        item.effective_range,
                        None,
                    ),
                    Some(item.injected),
                ));
            } else {
                pending.push(item);
            }
        }
        delayed.pending = pending;
        ready
    };

    // Route current messages or messages whose configured delay elapsed.
    for ((sender_id, sender_pos, msg, target, effective_range, index), delayed_injected) in ready {
        let mut in_range = Vec::new();
        match &target {
            MessageTarget::Agent(target_id) => {
                for (aid, apos, ..) in inboxes.iter_mut() {
                    if aid.0 == *target_id {
                        if distance(&sender_pos, &apos.0) <= effective_range {
                            in_range.push(aid.0);
                        }
                        break;
                    }
                }
            }
            MessageTarget::Broadcast => {
                for (aid, apos, ..) in inboxes.iter_mut() {
                    if aid.0 == sender_id {
                        continue;
                    }
                    if distance(&sender_pos, &apos.0) <= effective_range {
                        in_range.push(aid.0);
                    }
                }
            }
        }
        let dropped = !in_range.is_empty()
            && config.0.agents.bandwidth.drop_chance > 0.0
            && rngs.message_noise().random::<f32>() < config.0.agents.bandwidth.drop_chance;
        let corrupted = !dropped
            && !in_range.is_empty()
            && config.0.agents.bandwidth.payload_corruption_chance > 0.0
            && rngs.message_payload_noise().random::<f32>()
                < config.0.agents.bandwidth.payload_corruption_chance;
        let mut received_message = msg.clone();
        if corrupted {
            received_message.payload = MessagePayload::Garbled;
        }
        let mut delivered_to = Vec::new();
        if !dropped {
            for (aid, apos, mut inbox, mut recv_count, range) in inboxes.iter_mut() {
                if in_range.contains(&aid.0) {
                    let range = range.map_or(config.0.agents.perception_range, |r| r.0);
                    let at = (apos.0, sight(&config.0, Some(&power_status), range));
                    inbox
                        .messages
                        .push(as_received(&received_message, Some(at)));
                    recv_count.0 += 1;
                    delivered_to.push(aid.0);
                }
            }
        }
        let status = if dropped {
            "dropped"
        } else if matches!(target, MessageTarget::Agent(_)) && delivered_to.is_empty() {
            "out_of_range"
        } else if corrupted {
            "corrupted"
        } else {
            "delivered"
        };
        if let Some(injected) = delayed_injected {
            if !injected {
                sends
                    .delivery_results
                    .entry(sender_id)
                    .or_default()
                    .push(MessageReceipt {
                        tick: msg.tick,
                        target: target.clone(),
                        kind: msg.payload.kind().to_string(),
                        cost: 0,
                        status: status.to_string(),
                        delivered_to: delivered_to.clone(),
                        delivered_at_tick: Some(clock.tick),
                    });
            }
            event_log.spectator_only.push(SimEvent {
                event_type: "message_delivery".to_string(),
                zone: None,
                detail: format!("scientist {sender_id} message {status}"),
                data: Some(serde_json::json!({
                    "sender": sender_id,
                    "sent_tick": msg.tick,
                    "target": target,
                    "status": status,
                    "delivered_to": delivered_to,
                    "injected": injected,
                })),
            });
            continue;
        }
        let record = match index {
            Some(Record::Sent(i)) => sends
                .by_sender
                .get_mut(&sender_id)
                .and_then(|sent| sent.get_mut(i)),
            Some(Record::Injected(i)) => sends
                .injected
                .get_mut(&sender_id)
                .and_then(|sent| sent.get_mut(i)),
            None => None,
        };
        if let Some(message) = record {
            message.awaiting_delivery = false;
            if let Some(receipt) = message.receipt.as_mut() {
                receipt.status = status.to_string();
                receipt.delivered_to = delivered_to;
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
    mut rngs: ResMut<SimRngs>,
    mut agents: Query<(&AgentId, &Position, &CorruptionState, &mut MessageOutbox), With<AgentId>>,
    zones: Query<(&ZoneId, &Position, &BiosphereActivity), With<ZoneBounds>>,
    resource_nodes: Query<
        (&ResourceNodeId, &Position, &ResourceNodeType),
        (With<ResourceNodeId>, Without<AgentId>, Without<ZoneBounds>),
    >,
    program: Option<Res<crate::corruption_program::CorruptionProgram>>,
) {
    use crate::ecs::components::{Message, MessagePayload, MessageTarget, ResourceType};
    use rand::Rng;

    let corruption_cfg = &config.0.corruption;

    // Collect resource node positions for false sightings
    let nodes: Vec<(u32, Position2D, ResourceType)> = resource_nodes
        .iter()
        .map(|(nid, pos, rt)| (nid.0, pos.0, rt.0.clone()))
        .collect();

    // Collect zone centers for offset calculations
    let zone_centers: Vec<Position2D> = zones.iter().map(|(_, pos, _)| pos.0).collect();

    for (agent_id, agent_pos, corruption, mut outbox) in agents.iter_mut() {
        let ratio = match corruption {
            CorruptionState::Blending { ratio } => *ratio,
            CorruptionState::Assimilated => 1.0,
            CorruptionState::Clean => continue,
        };
        // A quarantined scientist sends nothing, false messages included.
        if program
            .as_ref()
            .is_some_and(|p| p.is_quarantined(agent_id.0))
        {
            continue;
        }

        if ratio >= corruption_cfg.sabotage_ceiling {
            // Overt phase: go silent, no injected messages
            continue;
        }

        if ratio < corruption_cfg.mimic_ceiling {
            // Mimic phase: occasionally send slightly inaccurate ResourceSighting
            // ~5% chance per tick
            if rngs.corruption().random_range(0.0f32..1.0) < 0.05 {
                let node_idx = if nodes.is_empty() {
                    0
                } else {
                    rngs.corruption().random_range(0..nodes.len() as u32) as usize
                };
                if let Some((_nid, npos, rtype)) = nodes.get(node_idx) {
                    let offset_x = rngs.corruption().random_range(-50.0f32..50.0);
                    let offset_y = rngs.corruption().random_range(-50.0f32..50.0);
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
                            resource_type: rtype.clone(),
                            quantity: rngs.corruption().random_range(5.0f32..30.0),
                        },
                    };
                    outbox.messages.push((msg, MessageTarget::Broadcast));
                }
            }
        } else {
            // Sabotage phase: send false ResourceSightings and ThreatAlerts
            // ~15% chance per tick for ResourceSighting
            if rngs.corruption().random_range(0.0f32..1.0) < 0.15 {
                let fake_pos = if !zone_centers.is_empty() {
                    let idx = rngs.corruption().random_range(0..zone_centers.len());
                    let center = zone_centers[idx];
                    Position2D {
                        x: center.x + rngs.corruption().random_range(-100.0f32..100.0),
                        y: center.y + rngs.corruption().random_range(-100.0f32..100.0),
                    }
                } else {
                    Position2D {
                        x: agent_pos.0.x + rngs.corruption().random_range(-200.0f32..200.0),
                        y: agent_pos.0.y + rngs.corruption().random_range(-200.0f32..200.0),
                    }
                };

                let resource_types = [
                    ResourceType::GeothermalOre,
                    ResourceType::CryoCrystal,
                    ResourceType::XenofloraSample,
                ];
                let rtype = resource_types[rngs.corruption().random_range(0..3)].clone();

                let msg = Message {
                    sender: agent_id.0,
                    tick: clock.tick,
                    payload: MessagePayload::ResourceSighting {
                        position: fake_pos,
                        resource_type: rtype,
                        quantity: rngs.corruption().random_range(10.0f32..50.0),
                    },
                };
                outbox.messages.push((msg, MessageTarget::Broadcast));
            }

            // ~10% chance per tick for false ThreatAlert
            if rngs.corruption().random_range(0.0f32..1.0) < 0.10 {
                let fake_pos = Position2D {
                    x: agent_pos.0.x + rngs.corruption().random_range(-150.0f32..150.0),
                    y: agent_pos.0.y + rngs.corruption().random_range(-150.0f32..150.0),
                };
                let msg = Message {
                    sender: agent_id.0,
                    tick: clock.tick,
                    payload: MessagePayload::ThreatAlert {
                        position: fake_pos,
                        fauna_count: rngs.corruption().random_range(2..8),
                    },
                };
                outbox.messages.push((msg, MessageTarget::Broadcast));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::{deliver_messages, effective_comm_range, refill_bandwidth};
    use crate::config::{
        AgentConfig, BandwidthConfig, CorruptionConfig, EpisodeConfig, FaunaConfig, GameMode,
        GameParams, MapConfig, OutpostConfig, Position2D, RouteConfig, SubsystemConfig, ThawConfig,
        ZoneConfig,
    };
    use crate::ecs::components::{
        AgentId, CommInterference, CurrentZone, Message, MessageInbox, MessageOutbox,
        MessagePayload, MessageTarget, MessagesReceivedThisTick, Position, ZoneBounds, ZoneId,
    };
    use crate::ecs::resources::{
        DelayedMessages, EpisodeConfigRes, EpisodeRunning, EventLog, GameParamsRes,
        MessageReceipts, PowerStatus, SimClock, SimRngs,
    };
    use bevy_ecs::prelude::*;

    fn comm_test_config(route_distance: f32) -> EpisodeConfig {
        EpisodeConfig {
            seed: 1,
            tick_rate: 60.0,
            realtime_lock: false,
            max_ticks: Some(60),
            game_mode: GameMode::Endurance,
            map: MapConfig {
                zones: vec![
                    ZoneConfig {
                        zone_id: 0,
                        position: Position2D { x: 0.0, y: 0.0 },
                        initial_terrain: "frozen".to_string(),
                        initial_thaw_level: 0.0,
                        name: None,
                    },
                    ZoneConfig {
                        zone_id: 1,
                        position: Position2D {
                            x: route_distance,
                            y: 0.0,
                        },
                        initial_terrain: "frozen".to_string(),
                        initial_thaw_level: 0.0,
                        name: None,
                    },
                ],
                routes: if route_distance > 0.0 {
                    vec![RouteConfig {
                        route_id: 0,
                        zone_a: 0,
                        zone_b: 1,
                        initial_traversable: true,
                        base_traversal_cost: 1.0,
                        initial_terrain: None,
                        interaction_gate: false,
                    }]
                } else {
                    vec![]
                },
                interactions: vec![],
                route_storms: vec![],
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
                raw_cache_slots: 0,
                raw_cache_unit_capacity: None,
                raw_cache_spoilage_ticks: None,
                raw_cache_spoilage_by_item: Default::default(),
                maintenance_enabled: false,
            },
            agents: AgentConfig {
                movement_speed_multipliers: vec![],
                gather_speed_multipliers: vec![],
                process_speed_multipliers: vec![],
                perception_ranges: vec![],
                count: 2,
                spawn_zone: 0,
                initial_energy: 100.0,
                max_energy: 100.0,
                energy_regen_rate: 0.0,
                perception_range: 100.0,
                inventory_slots: 4,
                inventory_slots_by_agent: vec![],
                bandwidth: BandwidthConfig {
                    max: 10,
                    refill_per_tick: 1,
                    refill_every_ticks: 1,
                    delivery_delay_ticks: 0,
                    drop_chance: 0.0,
                    range_limit: None,
                    payload_corruption_chance: 0.0,
                    ping_cost: None,
                    channels: None,
                },
                perception_noise_range: None,
            },
            resources: vec![],
            world_seasons: None,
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
                natural_spawns: true,
                schedule: Vec::new(),
                schedule_draw: None,
                stalker_strike_damage: 25.0,
                stalker_retreat_ticks: 120,
                grazer_strike_cooldown_ticks: 60,
                grazer_flee_group_size: None,
                forager: None,
                seed_carrier: None,
                forager_species: Vec::new(),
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
                schedule: Vec::new(),
                schedule_draw: None,
                program: None,
                quarantine: None,
            },
            params: GameParams::default(),
            tech_tree: None,
            team_markers: None,
            shared_routes: None,
            weather: None,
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

        let mut limited = config;
        limited.agents.bandwidth.range_limit = Some(12.0);
        assert!(
            (effective_comm_range(&limited, &params, &power_status, 0.8, false) - 12.0).abs()
                < 1e-4
        );
        assert!(
            (effective_comm_range(&limited, &params, &power_status, 0.8, true) - 12.0).abs() < 1e-4
        );
    }

    #[test]
    fn deliver_messages_silently_drops_out_of_range_messages() {
        let mut world = World::new();
        let mut schedule = Schedule::default();
        schedule.add_systems(deliver_messages);

        let params = GameParams {
            comm_base_range: 10.0,
            ..Default::default()
        };

        world.insert_resource(EpisodeConfigRes(comm_test_config(0.0)));
        world.insert_resource(GameParamsRes(params));
        world.insert_resource(PowerStatus::default());
        world.insert_resource(MessageReceipts::default());
        world.insert_resource(DelayedMessages::default());
        world.insert_resource(SimRngs::new(1));
        world.insert_resource(EventLog::default());
        world.insert_resource(EpisodeRunning(true));
        world.insert_resource(SimClock::new(60.0, false));

        world.spawn((ZoneId(0), CommInterference { factor: 0.0 }, ZoneBounds));
        world.spawn((ZoneId(1), CommInterference { factor: 0.0 }, ZoneBounds));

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

    /// With `refill_every_ticks = 10` the budget gains `refill_per_tick` on
    /// ticks 10, 20, ... and on no other tick.
    #[test]
    fn refill_every_ticks_refills_on_multiples_only() {
        use crate::ecs::components::BandwidthBudget;
        let mut config = comm_test_config(0.0);
        config.agents.bandwidth.refill_every_ticks = 10;
        let mut world = World::new();
        world.insert_resource(EpisodeConfigRes(config));
        world.insert_resource(SimClock::new(60.0, false));
        let agent = world
            .spawn((
                AgentId(0),
                BandwidthBudget {
                    remaining: 0,
                    max: 10,
                    refill_per_tick: 1,
                },
            ))
            .id();
        let mut schedule = Schedule::default();
        schedule.add_systems(refill_bandwidth);
        let mut refilled_on = Vec::new();
        for tick in 1..=35 {
            world.resource_mut::<SimClock>().tick = tick;
            let before = world.get::<BandwidthBudget>(agent).unwrap().remaining;
            schedule.run(&mut world);
            let after = world.get::<BandwidthBudget>(agent).unwrap().remaining;
            if after != before {
                refilled_on.push(tick);
            }
        }
        assert_eq!(refilled_on, vec![10, 20, 30]);
        assert_eq!(world.get::<BandwidthBudget>(agent).unwrap().remaining, 3);
    }
}
