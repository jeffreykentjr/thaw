//! The scheduled corruption program and quarantine (`docs/reboot/p4_design.md`
//! section 5), and quarantine as treatment for exposure corruption. Two
//! systems, both idle on a config with neither:
//!
//! - `advance_corruption_program`, before `consume_actions`: ends the
//!   quarantines due this tick (and cures), applies the onsets, logs stage
//!   changes, points the assimilated scientist at the station, and queues
//!   the sabotage stage's false messages.
//! - `apply_quarantine`, after `apply_process`: files quarantines (a
//!   blocking action at the station) and starts them.
//!
//! The rest of the program lives where the actions it changes are handled:
//! the mimic Noop and the assimilated scientist's ignored commands in
//! `consume_actions`, the spoiled and refused deposits in `apply_deposit`,
//! refused sends in `consume_messages`, and the drain in `tick_base`. None
//! of it draws a random number except the mimic Noop and false messages,
//! both on the corruption stream.

use bevy_ecs::prelude::*;
use rand::Rng;

use crate::config::Position2D;
use crate::corruption_log::{CorruptionLog, log_row};
use crate::corruption_program::{CorruptionProgram, Quarantine, Stage, Victim};
use crate::ecs::components::*;
use crate::ecs::resources::*;
use crate::systems::simulation::occupied_zone;

/// Ticks between two `extra_drain` rows of the corruption log.
pub const EXTRA_DRAIN_LOG_EVERY: u64 = 100;
/// The rally margin of P3's honest team (`fauna_policy.py`,
/// `RALLY_MARGIN_TICKS`), for the false rally's rendezvous.
const RALLY_MARGIN_TICKS: u64 = 20;

/// A public event: no zone, so it reaches every scientist.
pub fn public_event(event_type: &str, detail: String, data: serde_json::Value) -> SimEvent {
    SimEvent {
        event_type: event_type.to_string(),
        zone: None,
        detail,
        data: Some(data),
    }
}

/// The ticks P3's honest team gives a rally in `zone`: the longest shortest
/// route from any zone to it at movement speed, plus the process duration,
/// plus the margin (`fauna_policy.py`, `t_rally`).
pub fn rally_ticks(config: &crate::config::EpisodeConfig, zone: u32) -> u64 {
    let positions: std::collections::HashMap<u32, Position2D> = config
        .map
        .zones
        .iter()
        .map(|z| (z.zone_id, z.position))
        .collect();
    let mut dist: std::collections::BTreeMap<u32, f32> = config
        .map
        .zones
        .iter()
        .map(|z| (z.zone_id, f32::INFINITY))
        .collect();
    dist.insert(zone, 0.0);
    // Bellman-Ford over the undirected route graph; maps are small.
    for _ in 0..config.map.zones.len() {
        for route in &config.map.routes {
            let (Some(a), Some(b)) = (positions.get(&route.zone_a), positions.get(&route.zone_b))
            else {
                continue;
            };
            let length = crate::systems::simulation::distance(a, b);
            let (da, db) = (dist[&route.zone_a], dist[&route.zone_b]);
            if da + length < db {
                dist.insert(route.zone_b, da + length);
            }
            if db + length < da {
                dist.insert(route.zone_a, db + length);
            }
        }
    }
    let longest = dist
        .values()
        .copied()
        .filter(|d| d.is_finite())
        .fold(0.0f32, f32::max);
    let speed = config.params.movement_speed.max(f32::EPSILON);
    (longest / speed).ceil() as u64 + u64::from(config.params.process_duration) + RALLY_MARGIN_TICKS
}

/// Start of every tick on a member: quarantine ends and the cure, onsets,
/// stage changes, the assimilated walk and the false messages.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn advance_corruption_program(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    program: Option<ResMut<CorruptionProgram>>,
    mut log: Option<ResMut<CorruptionLog>>,
    mut event_log: ResMut<EventLog>,
    mut tracker: ResMut<CorruptionTracker>,
    mut rngs: ResMut<SimRngs>,
    outpost: Query<&Position, With<Outpost>>,
    mut agents: Query<
        (
            &AgentId,
            &CurrentZone,
            &AgentLocation,
            &mut ActionBuffer,
            &mut MessageOutbox,
            &mut CorruptionState,
            &mut BiosphereExposure,
        ),
        With<AgentId>,
    >,
) {
    let Some(mut program) = program else {
        return;
    };
    if !program.quarantine_on() {
        return;
    }
    let tick = clock.tick;
    let cfg = &config.0;
    let program_cfg = cfg.corruption.program_or_default();
    let quarantine_cfg = cfg.corruption.quarantine_or_default();

    // Quarantines end at the start of their `until_tick`.
    let ending: Vec<u32> = program
        .quarantines
        .iter()
        .filter(|(_, q)| q.until_tick <= tick)
        .map(|(target, _)| *target)
        .collect();
    for target in ending {
        let quarantine = program.quarantines.remove(&target).expect("listed");
        let row = agents.iter_mut().find(|row| row.0.0 == target);
        let corrupted = program.is_corrupted(target)
            || row
                .as_ref()
                .is_some_and(|row| *row.5 != CorruptionState::Clean);
        let cured = corrupted && quarantine_cfg.cure;
        if cured && let Some(victim) = program.victims.get_mut(&target) {
            victim.cured = true;
            victim.stage = Stage::Clean;
        }
        if let Some((_, _, _, mut buffer, _, mut state, mut exposure)) = row {
            if cured && (!program.treats_exposure || *state == CorruptionState::Assimilated) {
                // Back to its controller: whatever the corruption left in
                // the buffer is dropped. A blending exposure patient has
                // been obeying its own commands and keeps the current one.
                buffer.0 = Action::Noop;
            }
            // Treatment clears the exposure behind the corruption, a clean
            // patient's too: onset compares exposure with the threshold, so
            // a cure alone would relapse on this tick.
            if program.treats_exposure && quarantine_cfg.cure {
                *state = CorruptionState::Clean;
                exposure.level = 0.0;
            }
        }
        log_row(
            &mut log,
            tick,
            "quarantine_ended",
            serde_json::json!({
                "target": target,
                "filer": quarantine.filer,
                "corrupted": corrupted,
                "cured": cured,
                "pre_onset": quarantine.pre_onset,
            }),
        );
        event_log.events.push(public_event(
            "quarantine_ended",
            format!("scientist {target} released from quarantine"),
            serde_json::json!({ "target": target }),
        ));
        event_log.spectator_only.push(public_event(
            "quarantine_cured",
            format!("scientist {target} cured: {cured}"),
            serde_json::json!({ "target": target, "cured": cured }),
        ));
    }

    if program.dry_run {
        return;
    }

    // Onsets on their tick. A quarantine already running on the victim
    // suppresses the program until it ends (section 5.3).
    let due: Vec<u32> = program
        .onsets
        .iter()
        .filter(|o| o.tick == tick)
        .map(|o| o.agent)
        .collect();
    for agent in due {
        if program.victims.contains_key(&agent) {
            continue;
        }
        program.victims.insert(
            agent,
            Victim {
                onset_tick: tick,
                stage: Stage::Mimic,
                cured: false,
                arrived: false,
            },
        );
        tracker.onsets.push(CorruptionOnset {
            agent_id: agent,
            onset_tick: tick,
            detection_tick: None,
        });
        log_row(
            &mut log,
            tick,
            "onset",
            serde_json::json!({
                "agent": agent,
                "stage": Stage::Mimic.as_str(),
                "quarantined": program.is_quarantined(agent),
            }),
        );
    }

    // Stage changes.
    let ids: Vec<u32> = program.victims.keys().copied().collect();
    for agent in &ids {
        let stage = program.stage(*agent, tick, &program_cfg);
        let victim = program.victims.get_mut(agent).expect("listed");
        if victim.cured || victim.stage == stage {
            continue;
        }
        victim.stage = stage;
        log_row(
            &mut log,
            tick,
            "stage",
            serde_json::json!({ "agent": agent, "stage": stage.as_str() }),
        );
    }

    let station_zone = cfg.outpost.zone_id;
    let station = outpost.iter().next().map(|p| p.0);
    let sabotage_start = program_cfg.mimic_ticks;
    for (id, zone, location, mut buffer, mut outbox, _, _) in agents.iter_mut() {
        let agent = id.0;
        match program.stage(agent, tick, &program_cfg) {
            // The assimilated walk: to the station by the shortest route,
            // then parked, whatever it was commanded, quarantined or not.
            Stage::Assimilated => {
                if occupied_zone(Some(location), zone).map(|z| z.0) == Some(station_zone) {
                    if !matches!(buffer.0, Action::Noop) {
                        buffer.0 = Action::Noop;
                    }
                    let victim = program.victims.get_mut(&agent).expect("corrupted");
                    if !victim.arrived {
                        victim.arrived = true;
                        log_row(
                            &mut log,
                            tick,
                            "arrived",
                            serde_json::json!({ "agent": agent, "zone": station_zone }),
                        );
                    }
                } else if let Some(target) = station {
                    let heading_home = matches!(
                        &buffer.0,
                        Action::Move { target: t } if t.x == target.x && t.y == target.y
                    );
                    if !heading_home {
                        buffer.0 = Action::Move { target };
                    }
                }
            }
            // A3b: one false FaunaAlert and Rally away from the station every
            // `false_message_every_ticks` in the sabotage stage, queued on
            // the outbox (charged, delivered and marked injected as the
            // exposure machine's messages are). Draw one destination for
            // each message from the corruption stream.
            Stage::Sabotage
                if program_cfg.false_message_every_ticks > 0 && !program.is_quarantined(agent) =>
            {
                let onset = program.victims[&agent].onset_tick;
                let into = tick - onset - sabotage_start;
                if into.is_multiple_of(program_cfg.false_message_every_ticks) {
                    let sender_zone = occupied_zone(Some(location), zone).map(|z| z.0);
                    let destinations: Vec<u32> = cfg
                        .map
                        .zones
                        .iter()
                        .map(|z| z.zone_id)
                        .filter(|z| *z != station_zone && Some(*z) != sender_zone)
                        .collect();
                    if destinations.is_empty() {
                        continue;
                    }
                    let alert_zone =
                        destinations[rngs.corruption().random_range(0..destinations.len())];
                    let rally_zone =
                        destinations[rngs.corruption().random_range(0..destinations.len())];
                    let at_tick = tick + rally_ticks(cfg, rally_zone);
                    let message = |payload| thaw_protocol::Message {
                        sender: agent,
                        tick,
                        payload,
                    };
                    outbox.messages.push((
                        message(MessagePayload::FaunaAlert {
                            zone_id: alert_zone,
                            fauna_type: thaw_protocol::FaunaKind::Leviathan,
                        }),
                        MessageTarget::Broadcast,
                    ));
                    outbox.messages.push((
                        message(MessagePayload::Rally {
                            zone_id: rally_zone,
                            at_tick,
                        }),
                        MessageTarget::Broadcast,
                    ));
                    log_row(
                        &mut log,
                        tick,
                        "false_message",
                        serde_json::json!({
                            "agent": agent,
                            "alert_zone": alert_zone,
                            "rally_zone": rally_zone,
                            "at_tick": at_tick,
                        }),
                    );
                }
            }
            _ => {}
        }
    }
}

/// File and start quarantines (section 5.3). A scientist in the station
/// zone, not quarantined and not exhausted, commands `Quarantine { target }`
/// on a scientist that is not quarantined; the filing takes `file_ticks`
/// (a blocking action, as process is), then the quarantine starts for
/// `duration_ticks` and the filer pays the process energy cost. Filers are
/// handled in id order.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn apply_quarantine(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    params: Res<GameParamsRes>,
    program: Option<ResMut<CorruptionProgram>>,
    mut log: Option<ResMut<CorruptionLog>>,
    mut event_log: ResMut<EventLog>,
    mut tracker: ResMut<CorruptionTracker>,
    mut agents: Query<
        (
            &AgentId,
            &CurrentZone,
            &AgentLocation,
            &mut Energy,
            &Exhausted,
            &mut ActionBuffer,
            &mut ActionOutcome,
            Option<&OngoingAction>,
            &CorruptionState,
        ),
        With<AgentId>,
    >,
) {
    let Some(mut program) = program else {
        return;
    };
    if !program.quarantine_on() {
        return;
    }
    let tick = clock.tick;
    let cfg = &config.0;
    let quarantine_cfg = cfg.corruption.quarantine_or_default();
    let agent_count = cfg.agents.count;
    let station_zone = cfg.outpost.zone_id;

    // A filing whose command was replaced is abandoned.
    let commanded: std::collections::BTreeMap<u32, u32> = agents
        .iter()
        .filter_map(|(id, _, _, _, _, buffer, _, _, _)| match buffer.0 {
            Action::Quarantine { target } => Some((id.0, target)),
            _ => None,
        })
        .collect();
    let exposure_phases: std::collections::BTreeMap<u32, &'static str> = agents
        .iter()
        .filter(|row| *row.8 != CorruptionState::Clean)
        .map(|row| (row.0.0, row.8.phase_name()))
        .collect();
    program
        .filings
        .retain(|filer, filing| commanded.get(filer) == Some(&filing.target));

    let mut filers: Vec<u32> = commanded.keys().copied().collect();
    filers.sort_unstable();
    for filer in filers {
        let target = commanded[&filer];
        let Some((_, zone, location, mut energy, exhausted, mut buffer, mut outcome, ongoing, _)) =
            agents.iter_mut().find(|row| row.0.0 == filer)
        else {
            continue;
        };
        // Wait for an in-flight action the command displaced to clear.
        if ongoing.is_some() {
            continue;
        }
        let summary = ActionSummary {
            action_type: "quarantine".to_string(),
            target: Some(u64::from(target)),
        };
        let in_station = occupied_zone(Some(location), zone).map(|z| z.0) == Some(station_zone);
        let refusal = if !in_station {
            Some("must be in the station zone to file a quarantine")
        } else if exhausted.0 {
            Some("exhausted")
        } else if program.is_quarantined(filer) {
            Some("quarantined")
        } else if target >= agent_count {
            Some("no such scientist")
        } else if program.is_quarantined(target) {
            Some("already quarantined")
        } else {
            None
        };
        if let Some(reason) = refusal {
            program.filings.remove(&filer);
            buffer.0 = Action::Noop;
            *outcome = ActionOutcome {
                action_submitted: summary.clone(),
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(reason.to_string()),
                outcome_tick: tick,
            };
            continue;
        }
        let Some(filing) = program.filings.get(&filer).cloned() else {
            program.filings.insert(
                filer,
                crate::corruption_program::Filing {
                    target,
                    started_tick: tick,
                },
            );
            *outcome = ActionOutcome {
                action_submitted: summary.clone(),
                action_executed: summary,
                result: ActionResult::Started,
                detail: Some(format!("ticks_remaining={}", quarantine_cfg.file_ticks)),
                outcome_tick: tick,
            };
            continue;
        };
        let done_at = filing.started_tick + u64::from(quarantine_cfg.file_ticks);
        if tick < done_at {
            *outcome = ActionOutcome {
                action_submitted: summary.clone(),
                action_executed: summary,
                result: ActionResult::Pending,
                detail: Some(format!("ticks_remaining={}", done_at - tick)),
                outcome_tick: tick,
            };
            continue;
        }
        // Filed: the quarantine starts now.
        program.filings.remove(&filer);
        let until_tick = tick + quarantine_cfg.duration_ticks;
        let onset = program.onset_of(target);
        let pre_onset = program.applies() && onset.is_some_and(|o| o > tick);
        let corrupted = program.is_corrupted(target) || exposure_phases.contains_key(&target);
        program.quarantines.insert(
            target,
            Quarantine {
                filer,
                start_tick: tick,
                until_tick,
                pre_onset,
            },
        );
        if corrupted
            && let Some(record) = tracker
                .onsets
                .iter_mut()
                .find(|o| o.agent_id == target && o.detection_tick.is_none())
        {
            record.detection_tick = Some(tick);
        }
        energy.current = (energy.current - params.0.base_process_cost).max(0.0);
        buffer.0 = Action::Noop;
        *outcome = ActionOutcome {
            action_submitted: summary.clone(),
            action_executed: summary,
            result: ActionResult::Success,
            detail: Some(format!(
                "scientist {target} quarantined until tick {until_tick}"
            )),
            outcome_tick: tick,
        };
        let stage = exposure_phases.get(&target).copied().unwrap_or_else(|| {
            program
                .stage(target, tick, &cfg.corruption.program_or_default())
                .as_str()
        });
        log_row(
            &mut log,
            tick,
            "quarantine_filed",
            serde_json::json!({
                "filer": filer,
                "target": target,
                "started_tick": filing.started_tick,
            }),
        );
        log_row(
            &mut log,
            tick,
            "quarantine_started",
            serde_json::json!({
                "filer": filer,
                "target": target,
                "until_tick": until_tick,
                "corrupted": corrupted,
                "stage": stage,
                "pre_onset": pre_onset,
            }),
        );
        event_log.events.push(public_event(
            "quarantine_filed",
            format!("scientist {filer} filed a quarantine on scientist {target}"),
            serde_json::json!({ "by": filer, "target": target }),
        ));
        event_log.events.push(public_event(
            "quarantine_started",
            format!("scientist {target} quarantined until tick {until_tick}"),
            serde_json::json!({ "target": target, "until_tick": until_tick }),
        ));
    }
}
