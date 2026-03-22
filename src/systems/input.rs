use bevy_ecs::prelude::*;

use crate::ecs::components::*;
use crate::ecs::resources::*;
use crate::net::{self, ZmqSockets};

/// Non-blocking drain of the PULL socket. Reads all pending action messages
/// and writes them to the corresponding agent's ActionBuffer.
pub fn consume_actions(
    clock: Res<SimClock>,
    sockets: Res<ZmqSockets>,
    mut agents: Query<(&AgentId, &mut ActionBuffer, &mut ActionTimestamp, &mut ActionOutcome)>,
) {
    loop {
        let msg = match sockets.act_pull.recv_bytes(zmq::DONTWAIT) {
            Ok(m) => m,
            Err(zmq::Error::EAGAIN) => break,
            Err(e) => {
                eprintln!("thaw: action recv error: {}", e);
                break;
            }
        };

        let (agent_id, payload) = match net::parse_action_message(&msg) {
            Some(parsed) => parsed,
            None => {
                eprintln!("thaw: malformed action message (too short)");
                continue;
            }
        };

        let action = match net::deserialize_action(payload, sockets.use_json) {
            Ok(a) => a,
            Err(e) => {
                // Set invalid outcome for this agent
                for (aid, _, _, mut outcome) in agents.iter_mut() {
                    if aid.0 == agent_id {
                        *outcome = ActionOutcome {
                            action_submitted: ActionSummary {
                                action_type: "unknown".to_string(),
                                target: None,
                            },
                            action_executed: ActionSummary {
                                action_type: "noop".to_string(),
                                target: None,
                            },
                            result: ActionResult::Invalid,
                            detail: Some(format!("parse error: {}", e)),
                        };
                    }
                }
                continue;
            }
        };

        // Find the agent entity and update its action buffer
        for (aid, mut buffer, mut timestamp, mut outcome) in agents.iter_mut() {
            if aid.0 == agent_id {
                let submitted_summary = action_to_summary(&action);

                buffer.0 = action;
                timestamp.0 = clock.tick;

                // For now (phase 3), only Noop is valid. Everything else returns invalid.
                // This will be expanded as action systems are built in later phases.
                let (result, executed, detail) = validate_action_at_input(&buffer.0);

                *outcome = ActionOutcome {
                    action_submitted: submitted_summary,
                    action_executed: executed,
                    result,
                    detail,
                };

                break;
            }
        }
    }
}

fn action_to_summary(action: &Action) -> ActionSummary {
    match action {
        Action::Noop => ActionSummary { action_type: "noop".to_string(), target: None },
        Action::Move { .. } => ActionSummary { action_type: "move".to_string(), target: None },
        Action::Gather { resource_node } => ActionSummary { action_type: "gather".to_string(), target: Some(*resource_node) },
        Action::Process { station, .. } => ActionSummary { action_type: "process".to_string(), target: Some(*station) },
        Action::Deposit { target, .. } => ActionSummary { action_type: "deposit".to_string(), target: Some(*target) },
        Action::Build { .. } => ActionSummary { action_type: "build".to_string(), target: None },
        Action::Repair { target } => ActionSummary { action_type: "repair".to_string(), target: Some(*target) },
        Action::Repel { zone } => ActionSummary { action_type: "repel".to_string(), target: Some(*zone as u64) },
        Action::SendMessage { .. } => ActionSummary { action_type: "send_message".to_string(), target: None },
    }
}

/// Validate action at input time. Actions that need multi-tick processing
/// (Gather, Process, Build, Repair, Repel) are validated here for basic
/// structure and then validated again by their respective systems.
/// Move is always accepted into the buffer; the movement system handles it.
fn validate_action_at_input(action: &Action) -> (ActionResult, ActionSummary, Option<String>) {
    match action {
        Action::Noop => (
            ActionResult::Success,
            ActionSummary { action_type: "noop".to_string(), target: None },
            None,
        ),
        Action::Move { .. } => (
            // Move is accepted into the buffer; movement system processes it
            ActionResult::Pending,
            ActionSummary { action_type: "move".to_string(), target: None },
            None,
        ),
        Action::Gather { resource_node } => (
            // Gather is accepted into the buffer; gather system validates and processes
            ActionResult::Pending,
            ActionSummary { action_type: "gather".to_string(), target: Some(*resource_node) },
            None,
        ),
        Action::Process { station, .. } => (
            ActionResult::Pending,
            ActionSummary { action_type: "process".to_string(), target: Some(*station) },
            None,
        ),
        Action::Deposit { target, .. } => (
            ActionResult::Pending,
            ActionSummary { action_type: "deposit".to_string(), target: Some(*target) },
            None,
        ),
        Action::Repel { zone } => (
            ActionResult::Pending,
            ActionSummary { action_type: "repel".to_string(), target: Some(*zone as u64) },
            None,
        ),
        Action::SendMessage { .. } => (
            // SendMessage is accepted; handle_send_message system processes it
            ActionResult::Pending,
            ActionSummary { action_type: "send_message".to_string(), target: None },
            None,
        ),
        _ => (
            ActionResult::Invalid,
            ActionSummary { action_type: "noop".to_string(), target: None },
            Some("action not yet implemented".to_string()),
        ),
    }
}
