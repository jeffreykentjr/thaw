use bevy_ecs::prelude::*;
use rand::Rng;

use crate::config::Position2D;
use crate::ecs::components::*;
use crate::ecs::resources::*;
use crate::net::{self, ZmqSockets};
use crate::systems::simulation::compute_biosphere_intent;

/// Non-blocking drain of the PULL socket. Reads all pending action messages
/// and writes them to the corresponding agent's ActionBuffer.
/// Also applies corruption blending for corrupted agents.
pub fn consume_actions(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    sockets: Res<ZmqSockets>,
    mut rng: ResMut<SimRng>,
    zones: Query<(&ZoneId, &Position, &BiosphereActivity), With<ZoneBounds>>,
    outpost: Query<&Position, With<Outpost>>,
    mut agents: Query<(
        &AgentId,
        &Position,
        &Inventory,
        &CorruptionState,
        &mut ActionBuffer,
        &mut ActionTimestamp,
        &mut ActionOutcome,
    )>,
) {
    // Pre-compute zone biosphere data and outpost position for corruption blending
    let zone_bio_data: Vec<(u32, Position2D, f32)> = zones
        .iter()
        .map(|(zid, pos, bio)| (zid.0, pos.0, bio.level))
        .collect();
    let outpost_pos: Option<Position2D> = outpost.iter().next().map(|p| p.0);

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
                for (aid, _, _, _, _, _, mut outcome) in agents.iter_mut() {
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
                            outcome_tick: clock.tick,
                        };
                    }
                }
                continue;
            }
        };

        // Find the agent entity and update its action buffer
        for (aid, agent_pos, inventory, corruption, mut buffer, mut timestamp, mut outcome) in
            agents.iter_mut()
        {
            if aid.0 == agent_id {
                let submitted_summary = action_to_summary(&action);

                // Apply corruption blending
                let (final_action, deflected) = apply_corruption_blending(
                    &action,
                    corruption,
                    agent_pos,
                    inventory,
                    &zone_bio_data,
                    outpost_pos,
                    &config.0.corruption,
                    &mut rng.0,
                );

                buffer.0 = final_action;
                timestamp.0 = clock.tick;

                let (result, executed, detail) = validate_action_at_input(&buffer.0);

                if deflected {
                    *outcome = ActionOutcome {
                        action_submitted: submitted_summary,
                        action_executed: action_to_summary(&buffer.0),
                        result: ActionResult::Deflected,
                        detail: Some("action overridden by biosphere".to_string()),
                        outcome_tick: clock.tick,
                    };
                } else {
                    *outcome = ActionOutcome {
                        action_submitted: submitted_summary,
                        action_executed: executed,
                        result,
                        detail,
                        outcome_tick: clock.tick,
                    };
                }

                break;
            }
        }
    }
}

fn action_to_summary(action: &Action) -> ActionSummary {
    match action {
        Action::Noop => ActionSummary {
            action_type: "noop".to_string(),
            target: None,
        },
        Action::Move { .. } => ActionSummary {
            action_type: "move".to_string(),
            target: None,
        },
        Action::Gather { resource_node } => ActionSummary {
            action_type: "gather".to_string(),
            target: Some(*resource_node),
        },
        Action::Process { station, .. } => ActionSummary {
            action_type: "process".to_string(),
            target: Some(*station),
        },
        Action::Deposit { target, .. } => ActionSummary {
            action_type: "deposit".to_string(),
            target: Some(*target),
        },
        Action::Build { .. } => ActionSummary {
            action_type: "build".to_string(),
            target: None,
        },
        Action::Repair { target } => ActionSummary {
            action_type: "repair".to_string(),
            target: Some(*target),
        },
        Action::Repel { zone } => ActionSummary {
            action_type: "repel".to_string(),
            target: Some(*zone as u64),
        },
        Action::SendMessage { .. } => ActionSummary {
            action_type: "send_message".to_string(),
            target: None,
        },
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
            ActionSummary {
                action_type: "noop".to_string(),
                target: None,
            },
            None,
        ),
        Action::Move { .. } => (
            // Move is accepted into the buffer; movement system processes it
            ActionResult::Pending,
            ActionSummary {
                action_type: "move".to_string(),
                target: None,
            },
            None,
        ),
        Action::Gather { resource_node } => (
            // Gather is accepted into the buffer; gather system validates and processes
            ActionResult::Pending,
            ActionSummary {
                action_type: "gather".to_string(),
                target: Some(*resource_node),
            },
            None,
        ),
        Action::Process { station, .. } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "process".to_string(),
                target: Some(*station),
            },
            None,
        ),
        Action::Deposit { target, .. } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "deposit".to_string(),
                target: Some(*target),
            },
            None,
        ),
        Action::Repel { zone } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "repel".to_string(),
                target: Some(*zone as u64),
            },
            None,
        ),
        Action::SendMessage { .. } => (
            // SendMessage is accepted; handle_send_message system processes it
            ActionResult::Pending,
            ActionSummary {
                action_type: "send_message".to_string(),
                target: None,
            },
            None,
        ),
        Action::Build { .. } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "build".to_string(),
                target: None,
            },
            None,
        ),
        Action::Repair { target } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "repair".to_string(),
                target: Some(*target),
            },
            None,
        ),
    }
}

/// Apply corruption blending to an agent's action.
/// Returns (final_action, was_deflected).
#[allow(clippy::too_many_arguments)]
fn apply_corruption_blending(
    action: &Action,
    corruption: &CorruptionState,
    agent_pos: &Position,
    inventory: &Inventory,
    zone_bio_data: &[(u32, Position2D, f32)],
    outpost_pos: Option<Position2D>,
    corruption_cfg: &crate::config::CorruptionConfig,
    rng: &mut rand_chacha::ChaCha8Rng,
) -> (Action, bool) {
    match corruption {
        CorruptionState::Clean => (action.clone(), false),
        CorruptionState::Blending { ratio } => {
            let bio_action = compute_biosphere_intent(
                *ratio,
                action,
                &agent_pos.0,
                inventory,
                zone_bio_data,
                outpost_pos,
                corruption_cfg.mimic_ceiling,
                corruption_cfg.sabotage_ceiling,
                rng,
            );

            // For Move actions: vector interpolation (gradual drift)
            // For discrete actions: probabilistic override (coin flip)
            match (action, &bio_action) {
                (Action::Move { target: ext_target }, Action::Move { target: bio_target }) => {
                    let lerped = Position2D {
                        x: ext_target.x + (bio_target.x - ext_target.x) * ratio,
                        y: ext_target.y + (bio_target.y - ext_target.y) * ratio,
                    };
                    // Always deflected for move blending (drift is continuous)
                    (Action::Move { target: lerped }, *ratio > 0.01)
                }
                _ => {
                    // Discrete actions: probabilistic override
                    let roll: f32 = rng.random_range(0.0f32..1.0);
                    if roll < *ratio {
                        (bio_action, true)
                    } else {
                        (action.clone(), false)
                    }
                }
            }
        }
        CorruptionState::Assimilated => {
            // Always override with biosphere action
            let bio_action = compute_biosphere_intent(
                1.0,
                action,
                &agent_pos.0,
                inventory,
                zone_bio_data,
                outpost_pos,
                corruption_cfg.mimic_ceiling,
                corruption_cfg.sabotage_ceiling,
                rng,
            );
            (bio_action, true)
        }
    }
}
