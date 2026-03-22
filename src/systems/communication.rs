use bevy_ecs::prelude::*;

use crate::config::Position2D;
use crate::ecs::components::{
    Action, ActionBuffer, ActionOutcome, ActionResult, ActionSummary, AgentId, BandwidthBudget,
    CommInterference, CurrentZone, Message, MessageInbox, MessageOutbox, MessageTarget, Position,
    ZoneBounds, ZoneId,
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
    mut inboxes: Query<(&AgentId, &Position, &mut MessageInbox), With<AgentId>>,
) {
    // Build zone interference lookup
    let zone_interference: std::collections::HashMap<u32, f32> = zones
        .iter()
        .map(|(zid, ci)| (zid.0, ci.factor))
        .collect();

    // Collect all messages to deliver (sender_id, message, target, effective_range)
    let mut to_deliver: Vec<(u32, Position2D, Message, MessageTarget, f32)> = Vec::new();

    for (sender_id, sender_pos, sender_zone, mut outbox) in outboxes.iter_mut() {
        if outbox.messages.is_empty() {
            continue;
        }

        let interference = zone_interference
            .get(&sender_zone.0 .0)
            .copied()
            .unwrap_or(0.0);
        let effective_range = params.0.comm_base_range
            * (1.0 - interference)
            * power_status.comm_range_factor;

        for (msg, target) in outbox.messages.drain(..) {
            to_deliver.push((sender_id.0, sender_pos.0, msg, target, effective_range));
        }
    }

    // Deliver each message
    for (sender_id, sender_pos, msg, target, effective_range) in to_deliver {
        match &target {
            MessageTarget::Agent(target_id) => {
                // Targeted: deliver only if target is within range
                for (aid, apos, mut inbox) in inboxes.iter_mut() {
                    if aid.0 == *target_id {
                        if distance(&sender_pos, &apos.0) <= effective_range {
                            inbox.messages.push(msg.clone());
                        }
                        break;
                    }
                }
            }
            MessageTarget::Broadcast => {
                // Broadcast: deliver to all agents within range (except sender)
                for (aid, apos, mut inbox) in inboxes.iter_mut() {
                    if aid.0 == sender_id {
                        continue;
                    }
                    if distance(&sender_pos, &apos.0) <= effective_range {
                        inbox.messages.push(msg.clone());
                    }
                }
            }
        }
    }
}

/// Handle SendMessage actions: move message from ActionBuffer into outbox,
/// set outcome to Success immediately.
pub fn handle_send_message(
    clock: Res<SimClock>,
    mut agents: Query<(
        &AgentId,
        &mut ActionBuffer,
        &mut ActionOutcome,
        &mut MessageOutbox,
    ), With<AgentId>>,
) {
    for (agent_id, mut buffer, mut outcome, mut outbox) in agents.iter_mut() {
        if let Action::SendMessage { ref message, ref target } = buffer.0 {
            // Stamp the message with sender and tick
            let mut msg = message.clone();
            msg.sender = agent_id.0;
            msg.tick = clock.tick;

            outbox.messages.push((msg, target.clone()));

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
