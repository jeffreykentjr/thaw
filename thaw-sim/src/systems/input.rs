use bevy_ecs::prelude::*;
use rand::Rng;

use crate::config::Position2D;
use crate::corruption_program::{CorruptionProgram, Stage};
use crate::ecs::components::*;
use crate::ecs::resources::*;
#[cfg(feature = "native-net")]
use crate::net::{self, ZmqSockets};
use crate::systems::output::{effective_perception_ranges, route_in_perception};
use crate::systems::simulation::{compute_biosphere_intent, occupied_zone};
use thaw_protocol::VisibleRoute;

/// Both transports feed the same action validation and dispatch loop.
#[derive(bevy_ecs::system::SystemParam)]
pub struct ActionSource<'w> {
    local: Option<ResMut<'w, crate::local::LocalIo>>,
    #[cfg(feature = "native-net")]
    sockets: Option<Res<'w, ZmqSockets>>,
    #[cfg(feature = "native-net")]
    inbox: ResMut<'w, net::ActionInbox>,
}

impl ActionSource<'_> {
    fn next_action(&mut self) -> Option<(u32, Result<Action, String>)> {
        if let Some(local) = self.local.as_mut() {
            return local.actions.next().map(|(id, action)| (id, Ok(action)));
        }
        #[cfg(feature = "native-net")]
        if let Some(sockets) = self.sockets.as_ref() {
            while let Some(msg) = self.inbox.next(&sockets.act_pull) {
                if let Some((id, payload)) = net::parse_action_message(&msg) {
                    return Some((id, net::deserialize_action(payload, sockets.use_json)));
                }
                eprintln!("thaw: malformed action message (too short)");
            }
        }
        None
    }
}

/// Non-blocking drain of the input stream. Reads all pending action messages
/// (first those an AdvanceTicks request read ahead into the ActionInbox, in
/// arrival order) and writes them to the corresponding agent's ActionBuffer.
/// Also applies corruption blending for corrupted agents.
///
/// A SendMessage is not an action on the scientist: it is stamped with the
/// sender and tick and queued in `MessageReceipts`, and the agent's buffer,
/// timestamp and outcome are left alone, so a move, gather or process in
/// flight continues. Every one is queued, in arrival order, and counted as
/// attempted; `consume_messages` decides which go. No corruption blending
/// and no random draw applies to a message.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn consume_actions(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    mut source: ActionSource,
    mut rngs: ResMut<SimRngs>,
    mut counters: ResMut<LifetimeCounters>,
    mut sends: ResMut<MessageReceipts>,
    mut team_markers: Option<ResMut<TeamMarkers>>,
    mut shared_routes: Option<ResMut<SharedRoutes>>,
    power_status: Res<PowerStatus>,
    zones: Query<(&ZoneId, &Position, &BiosphereActivity), With<ZoneBounds>>,
    perceptions: Query<(&AgentId, &PerceptionRange)>,
    routes: Query<(
        &RouteId,
        &RouteEndpoints,
        &Traversable,
        &Terrain,
        &RouteThawState,
    )>,
    outpost: Query<&Position, With<Outpost>>,
    mut agents: Query<(
        &AgentId,
        &Position,
        &Inventory,
        &CorruptionState,
        &mut ActionBuffer,
        &mut ActionTimestamp,
        &mut ActionOutcome,
        (&CurrentZone, &AgentLocation),
    )>,
    corruption: (
        Option<Res<CorruptionProgram>>,
        Option<ResMut<crate::corruption_log::CorruptionLog>>,
        ResMut<EventLog>,
        Option<Res<crate::lua_mod::LuaModRuntime>>,
        Option<Res<InteractionState>>,
    ),
) {
    let (program, mut corruption_log, mut event_log, lua_mod, interaction_state) = corruption;
    let program_cfg = config.0.corruption.program_or_default();
    let blocks_work = config.0.corruption.quarantine_or_default().blocks_work;
    let quarantine_on = program.as_ref().is_some_and(|p| p.configured);
    // Pre-compute zone biosphere data and outpost position for corruption blending
    let zone_bio_data: Vec<(u32, Position2D, f32)> = zones
        .iter()
        .map(|(zid, pos, bio)| (zid.0, pos.0, bio.level))
        .collect();
    let outpost_pos: Option<Position2D> = outpost.iter().next().map(|p| p.0);
    if let Some(markers) = team_markers.as_mut() {
        markers.expire(clock.tick);
    }
    if let Some(routes) = shared_routes.as_mut() {
        routes.expire(clock.tick);
    }

    while let Some((agent_id, action)) = source.next_action() {
        let action = match action {
            Ok(a) => a,
            Err(e) => {
                // Set invalid outcome for this agent
                for (aid, _, _, _, _, _, mut outcome, _) in agents.iter_mut() {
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

        if let Action::SendMessage { message, target } = action {
            if agents.iter().any(|(aid, ..)| aid.0 == agent_id) {
                let mut message = message;
                message.sender = agent_id;
                message.tick = clock.tick;
                counters.total_messages_attempted += 1;
                sends
                    .by_sender
                    .entry(agent_id)
                    .or_default()
                    .push(SentMessage {
                        message,
                        target,
                        receipt: None,
                        awaiting_delivery: false,
                    });
            }
            continue;
        }

        if let Action::SetTeamMarker { text } = action {
            for (aid, _, _, _, _, _, mut outcome, (_, location)) in agents.iter_mut() {
                if aid.0 != agent_id {
                    continue;
                }
                let detail = if team_markers.is_none() {
                    Some("team markers are disabled in this episode".to_string())
                } else if program
                    .as_ref()
                    .is_some_and(|p| p.configured && p.is_quarantined(agent_id))
                {
                    Some("quarantined scientists cannot set team markers".to_string())
                } else if text.trim().is_empty() || text.len() > 64 {
                    Some("team marker text needs 1 to 64 UTF-8 bytes".to_string())
                } else if location.in_zone().is_none() {
                    Some("team markers can only be placed in a zone".to_string())
                } else {
                    None
                };
                if let Some(markers) = team_markers.as_mut()
                    && let Some(zone) = location.in_zone()
                    && detail.is_none()
                {
                    markers.set(agent_id, zone.0, text.clone(), clock.tick);
                }
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "set_team_marker".to_string(),
                        target: None,
                    },
                    action_executed: ActionSummary {
                        action_type: if detail.is_none() {
                            "set_team_marker"
                        } else {
                            "noop"
                        }
                        .to_string(),
                        target: None,
                    },
                    result: if detail.is_none() {
                        ActionResult::Success
                    } else {
                        ActionResult::Invalid
                    },
                    detail,
                    outcome_tick: clock.tick,
                };
                break;
            }
            continue;
        }

        if let Action::PublishRoute { route_id } = action {
            for (aid, pos, _, _, _, _, mut outcome, _) in agents.iter_mut() {
                if aid.0 != agent_id {
                    continue;
                }
                let (perception, _) = effective_perception_ranges(
                    perceptions
                        .iter()
                        .find(|(id, _)| id.0 == agent_id)
                        .unwrap()
                        .1
                        .0,
                    config.0.agents.perception_noise_range,
                    power_status.perception_factor,
                );
                let visible =
                    routes
                        .iter()
                        .find_map(|(id, endpoints, traversable, terrain, thaw)| {
                            if id.0 != route_id {
                                return None;
                            }
                            let zone_a = zone_bio_data
                                .iter()
                                .find(|(zone, _, _)| *zone == endpoints.0.0)?
                                .1;
                            let zone_b = zone_bio_data
                                .iter()
                                .find(|(zone, _, _)| *zone == endpoints.1.0)?
                                .1;
                            route_in_perception(&pos.0, &zone_a, &zone_b, perception).then(|| {
                                VisibleRoute {
                                    route_id,
                                    zone_a: endpoints.0.0,
                                    zone_b: endpoints.1.0,
                                    traversable: crate::systems::interactions::route_is_open(
                                        route_id,
                                        lua_mod.as_ref().map_or(traversable.0, |runtime| {
                                            runtime.route_traversable(route_id, traversable.0)
                                        }),
                                        &config.0,
                                        interaction_state.as_deref(),
                                    ),
                                    terrain: terrain.as_str().to_string(),
                                    thaw_level: thaw.level,
                                    movement_speed_multiplier: config
                                        .0
                                        .route_weather_effect(route_id, clock.tick)
                                        .map(|(speed_multiplier, _)| speed_multiplier),
                                    slowdown_ends_at_tick: config
                                        .0
                                        .route_weather_effect(route_id, clock.tick)
                                        .map(|(_, end_tick)| end_tick),
                                }
                            })
                        });
                let quarantined = program
                    .as_ref()
                    .is_some_and(|p| p.configured && p.is_quarantined(agent_id));
                let detail = match (shared_routes.as_mut(), visible) {
                    (None, _) => Some("shared route board is disabled in this episode".to_string()),
                    (Some(_), _) if quarantined => {
                        Some("quarantined scientists cannot publish routes".to_string())
                    }
                    (Some(board), Some(route)) => board
                        .publish(agent_id, route, clock.tick)
                        .err()
                        .map(str::to_string),
                    (Some(_), None) => {
                        Some("route is not in this scientist's visible routes".to_string())
                    }
                };
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: "publish_route".to_string(),
                        target: Some(u64::from(route_id)),
                    },
                    action_executed: ActionSummary {
                        action_type: if detail.is_none() {
                            "publish_route"
                        } else {
                            "noop"
                        }
                        .to_string(),
                        target: detail.is_none().then_some(u64::from(route_id)),
                    },
                    result: if detail.is_none() {
                        ActionResult::Success
                    } else {
                        ActionResult::Invalid
                    },
                    detail,
                    outcome_tick: clock.tick,
                };
                break;
            }
            continue;
        }

        if let Action::ClaimTeamTask { .. } | Action::ReleaseTeamTask { .. } = action {
            let (owner, updated_tick, claim_text) = match &action {
                Action::ClaimTeamTask {
                    owner,
                    updated_tick,
                    text,
                } => (*owner, *updated_tick, Some(text.as_str())),
                Action::ReleaseTeamTask {
                    owner,
                    updated_tick,
                } => (*owner, *updated_tick, None),
                _ => unreachable!(),
            };
            let claim = claim_text.is_some();
            let action_type = if claim {
                "claim_team_task"
            } else {
                "release_team_task"
            };
            for (aid, _, _, _, _, _, mut outcome, _) in agents.iter_mut() {
                if aid.0 != agent_id {
                    continue;
                }
                let detail = if program
                    .as_ref()
                    .is_some_and(|p| p.configured && p.is_quarantined(agent_id))
                {
                    Some("quarantined scientists cannot change team tasks".to_string())
                } else if let Some(board) = team_markers.as_mut() {
                    let result = if claim {
                        board.claim(owner, agent_id, updated_tick, claim_text.unwrap())
                    } else {
                        board.release(owner, agent_id, updated_tick)
                    };
                    result.err().map(str::to_string)
                } else {
                    Some("team tasks are disabled in this episode".to_string())
                };
                *outcome = ActionOutcome {
                    action_submitted: ActionSummary {
                        action_type: action_type.to_string(),
                        target: Some(u64::from(owner)),
                    },
                    action_executed: ActionSummary {
                        action_type: if detail.is_none() {
                            action_type
                        } else {
                            "noop"
                        }
                        .to_string(),
                        target: detail.is_none().then_some(u64::from(owner)),
                    },
                    result: if detail.is_none() {
                        ActionResult::Success
                    } else {
                        ActionResult::Invalid
                    },
                    detail,
                    outcome_tick: clock.tick,
                };
                break;
            }
            continue;
        }

        // Find the agent entity and update its action buffer
        for (
            aid,
            agent_pos,
            inventory,
            corruption,
            mut buffer,
            mut timestamp,
            mut outcome,
            (zone, location),
        ) in agents.iter_mut()
        {
            if aid.0 == agent_id {
                let submitted_summary = action_to_summary(&action);

                // The scheduled program (p4_design.md section 5): the
                // assimilated scientist ignores its commands, a quarantine
                // with blocks_work refuses actions that change the world,
                // and in the mimic stage each command becomes a Noop with the
                // configured chance (one corruption draw per command). The
                // outcome reports what is executed, with its ordinary result
                // (section 7.1): never `deflected`.
                let mut action = action;
                let mut refused = false;
                if let Some(program) = program.as_ref().filter(|p| p.configured) {
                    let tick = clock.tick;
                    let quarantined = program.is_quarantined(aid.0);
                    let stage = if program.applies() {
                        program.stage(aid.0, tick, &program_cfg)
                    } else {
                        Stage::Clean
                    };
                    if stage == Stage::Assimilated {
                        let in_station = occupied_zone(Some(location), zone).map(|z| z.0)
                            == Some(config.0.outpost.zone_id);
                        action = match outpost_pos {
                            Some(target) if !in_station => Action::Move { target },
                            _ => Action::Noop,
                        };
                    } else if quarantined
                        && blocks_work
                        && matches!(
                            action,
                            Action::Gather { .. }
                                | Action::Process { .. }
                                | Action::StoreRaw { .. }
                                | Action::TakeRaw { .. }
                                | Action::GiveRaw { .. }
                                | Action::Maintenance { .. }
                                | Action::Interact { .. }
                        )
                    {
                        refused = true;
                        crate::corruption_log::log_row(
                            &mut corruption_log,
                            tick,
                            "action_refused",
                            serde_json::json!({
                                "agent": aid.0,
                                "action": action.action_type_str(),
                                "reason": "quarantined",
                            }),
                        );
                        event_log
                            .spectator_only
                            .push(action_refused_event(aid.0, action.action_type_str()));
                    } else if stage == Stage::Mimic && !quarantined {
                        let roll: f32 = rngs.corruption().random_range(0.0f32..1.0);
                        if roll < program_cfg.mimic_noop_chance {
                            crate::corruption_log::log_row(
                                &mut corruption_log,
                                tick,
                                "mimic_noop",
                                serde_json::json!({
                                    "agent": aid.0,
                                    "submitted": action.action_type_str(),
                                }),
                            );
                            action = Action::Noop;
                        }
                    }
                }

                // Apply corruption blending
                let (final_action, deflected) = apply_corruption_blending(
                    &action,
                    corruption,
                    agent_pos,
                    inventory,
                    &zone_bio_data,
                    outpost_pos,
                    &config.0.corruption,
                    rngs.corruption(),
                );

                buffer.0 = final_action;
                timestamp.0 = clock.tick;

                let (result, executed, detail) = if refused {
                    (
                        ActionResult::FailedPrecondition,
                        action_to_summary(&Action::Noop),
                        Some("quarantined".to_string()),
                    )
                } else {
                    validate_action_at_input(&buffer.0, quarantine_on)
                };
                if matches!(result, ActionResult::FailedPrecondition) {
                    buffer.0 = Action::Noop;
                }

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
        Action::StoreRaw { slot } | Action::TakeRaw { cache_slot: slot } => ActionSummary {
            action_type: action.action_type_str().to_string(),
            target: Some(*slot as u64),
        },
        Action::GiveRaw { target, .. } => ActionSummary {
            action_type: "give_raw".to_string(),
            target: Some(u64::from(*target)),
        },
        Action::Interact { interaction_id } => ActionSummary {
            action_type: "interact".to_string(),
            target: Some(u64::from(*interaction_id)),
        },
        Action::Build { .. } => ActionSummary {
            action_type: "build".to_string(),
            target: None,
        },
        Action::Repair { target } => ActionSummary {
            action_type: "repair".to_string(),
            target: Some(*target),
        },
        Action::Maintenance { .. } => ActionSummary {
            action_type: "maintenance".to_string(),
            target: Some(0),
        },
        Action::Repel { zone } => ActionSummary {
            action_type: "repel".to_string(),
            target: Some(*zone as u64),
        },
        Action::SendMessage { .. } => ActionSummary {
            action_type: "send_message".to_string(),
            target: None,
        },
        Action::SetTeamMarker { .. } => ActionSummary {
            action_type: "set_team_marker".to_string(),
            target: None,
        },
        Action::PublishRoute { route_id } => ActionSummary {
            action_type: "publish_route".to_string(),
            target: Some(u64::from(*route_id)),
        },
        Action::ClaimTeamTask { owner, .. } | Action::ReleaseTeamTask { owner, .. } => {
            ActionSummary {
                action_type: action.action_type_str().to_string(),
                target: Some(u64::from(*owner)),
            }
        }
        Action::Quarantine { target } => ActionSummary {
            action_type: "quarantine".to_string(),
            target: Some(u64::from(*target)),
        },
    }
}

/// Validate action at input time. Actions that need multi-tick processing
/// (Gather, Process, Build, Repair, Repel) are validated here for basic
/// structure and then validated again by their respective systems.
/// Move is always accepted into the buffer; the movement system handles it.
fn validate_action_at_input(
    action: &Action,
    quarantine_on: bool,
) -> (ActionResult, ActionSummary, Option<String>) {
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
        Action::StoreRaw { slot } | Action::TakeRaw { cache_slot: slot } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: action.action_type_str().to_string(),
                target: Some(*slot as u64),
            },
            None,
        ),
        Action::GiveRaw { target, .. } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "give_raw".to_string(),
                target: Some(u64::from(*target)),
            },
            None,
        ),
        Action::Interact { interaction_id } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "interact".to_string(),
                target: Some(u64::from(*interaction_id)),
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
            // Not reached: consume_actions queues a SendMessage without
            // touching the action buffer.
            ActionResult::Pending,
            ActionSummary {
                action_type: "send_message".to_string(),
                target: None,
            },
            None,
        ),
        Action::SetTeamMarker { .. } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "set_team_marker".to_string(),
                target: None,
            },
            None,
        ),
        Action::PublishRoute { route_id } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "publish_route".to_string(),
                target: Some(u64::from(*route_id)),
            },
            None,
        ),
        Action::ClaimTeamTask { owner, .. } | Action::ReleaseTeamTask { owner, .. } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: action.action_type_str().to_string(),
                target: Some(u64::from(*owner)),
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
        Action::Maintenance { .. } => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "maintenance".to_string(),
                target: Some(0),
            },
            None,
        ),
        // P4: apply_quarantine files it on a config with a corruption
        // schedule; anywhere else it is refused and consumed.
        Action::Quarantine { target } if quarantine_on => (
            ActionResult::Pending,
            ActionSummary {
                action_type: "quarantine".to_string(),
                target: Some(u64::from(*target)),
            },
            None,
        ),
        Action::Quarantine { .. } => (
            ActionResult::FailedPrecondition,
            ActionSummary {
                action_type: "noop".to_string(),
                target: None,
            },
            Some("quarantine is not part of this episode".to_string()),
        ),
    }
}

/// The spectator-only event for a command a quarantine refused.
pub fn action_refused_event(agent: u32, action: &str) -> SimEvent {
    SimEvent {
        event_type: "action_refused".to_string(),
        zone: None,
        detail: format!("scientist {agent}: {action} refused, quarantined"),
        data: Some(serde_json::json!({
            "agent": agent,
            "action": action,
            "reason": "quarantined",
        })),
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
