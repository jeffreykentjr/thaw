//! The scheduled program and quarantine on the real schedule (P4 WP1b,
//! `docs/reboot/p4_design.md` sections 5 and 7): onset, the stages, the
//! mimic Noop, the spoiled deposit, the assimilated walk and drain,
//! quarantine and its cure, the corruption log, and what the legacy
//! machine and the other streams do on a member.

use super::corruption_wire_tests::{member_config, worker_actions};
use super::fauna_wire_tests::{Wire, load_config, zone_center};
use super::*;
use std::collections::BTreeMap;

use thaw_sim::config::{
    CorruptionProgramConfig, CorruptionScheduleEntry, EpisodeConfig, QuarantineConfig,
};
use thaw_sim::corruption_program::{CorruptionProgram, Stage};
use thaw_sim::ecs::components::*;
use thaw_sim::net::protocol::Observation;

/// `scalem3_1x` with one fixed onset and short stages: quarantines are
/// filed in 30 ticks and last 300.
pub(crate) fn program_config(agent: u32, onset: u64, mimic: u64, sabotage: u64) -> EpisodeConfig {
    let mut config = load_config("scalem3_1x");
    config.corruption.schedule = vec![CorruptionScheduleEntry { agent, tick: onset }];
    config.corruption.program = Some(CorruptionProgramConfig {
        mimic_ticks: mimic,
        sabotage_ticks: sabotage,
        ..Default::default()
    });
    config.corruption.quarantine = Some(QuarantineConfig {
        file_ticks: 30,
        duration_ticks: 300,
        ..Default::default()
    });
    config
}

fn program(wire: &mut Wire) -> CorruptionProgram {
    wire.world().resource::<CorruptionProgram>().clone()
}

fn stage_of(wire: &mut Wire, agent: u32) -> Stage {
    let tick = wire.tick_now();
    let config = wire.world().resource::<EpisodeConfigRes>().0.clone();
    program(wire).stage(agent, tick, &config.corruption.program_or_default())
}

fn run(wire: &mut Wire, ticks: u64) -> BTreeMap<u32, Observation> {
    let mut last = BTreeMap::new();
    for _ in 0..ticks {
        last = wire.observe(&[]);
    }
    last
}

fn outcome(obs: &Observation) -> &thaw_sim::net::protocol::ActionOutcomeWire {
    obs.last_action_outcome.as_ref().unwrap()
}

fn in_zone(obs: &Observation, zone: u32) -> bool {
    let location = &obs.self_state.as_ref().unwrap().location;
    location.kind == "in_zone" && location.zone_id == Some(zone)
}

fn is_processed(item: &str) -> bool {
    matches!(item, "HeatCell" | "FuelRod" | "FilterCompound")
}

fn events(obs: &Observation, name: &str) -> Vec<serde_json::Value> {
    obs.events
        .iter()
        .filter(|e| e["event_type"] == name)
        .cloned()
        .collect()
}

/// A corruption log in a temp dir, attached to the wire's app.
fn with_log(wire: &mut Wire) -> (tempfile::TempDir, std::path::PathBuf) {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("corruption.jsonl");
    wire.app
        .insert_resource(thaw_sim::corruption_log::CorruptionLog::create(&path).unwrap());
    write_corruption_schedule_row(wire.world());
    (dir, path)
}

fn log_rows(path: &std::path::Path) -> Vec<serde_json::Value> {
    std::fs::read_to_string(path)
        .unwrap()
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect()
}

fn rows_named(rows: &[serde_json::Value], event: &str) -> Vec<serde_json::Value> {
    rows.iter()
        .filter(|r| r["event"] == event)
        .cloned()
        .collect()
}

/// Section 5.1: onset on the scheduled tick, then mimic, sabotage and
/// assimilated on the configured boundaries, each logged once; the exposure
/// machine's `CorruptionState` stays `Clean` (review R6) and the phase
/// stays hidden.
#[test]
fn onset_and_stages_follow_the_schedule() {
    let mut wire = Wire::new(program_config(1, 50, 200, 400));
    let (_dir, path) = with_log(&mut wire);
    run(&mut wire, 49);
    assert!(program(&mut wire).victims.is_empty());
    assert_eq!(stage_of(&mut wire, 1), Stage::Clean);
    run(&mut wire, 1);
    assert_eq!(program(&mut wire).victims[&1].onset_tick, 50);
    assert_eq!(stage_of(&mut wire, 1), Stage::Mimic);
    run(&mut wire, 199);
    assert_eq!(wire.tick_now(), 249);
    assert_eq!(stage_of(&mut wire, 1), Stage::Mimic);
    run(&mut wire, 1);
    assert_eq!(stage_of(&mut wire, 1), Stage::Sabotage);
    run(&mut wire, 399);
    assert_eq!(stage_of(&mut wire, 1), Stage::Sabotage);
    let obs = run(&mut wire, 1);
    assert_eq!(stage_of(&mut wire, 1), Stage::Assimilated);
    for other in [0, 2] {
        assert_eq!(stage_of(&mut wire, other), Stage::Clean);
    }
    for o in obs.values() {
        assert_eq!(o.self_state.as_ref().unwrap().corruption_phase, "hidden");
    }
    let world = wire.world();
    let states: Vec<CorruptionState> = world
        .query::<&CorruptionState>()
        .iter(world)
        .copied()
        .collect();
    assert!(states.iter().all(|s| *s == CorruptionState::Clean));
    let rows = log_rows(&path);
    let onset = rows_named(&rows, "onset");
    assert_eq!(onset.len(), 1);
    assert_eq!(onset[0]["tick"], 50);
    assert_eq!(onset[0]["agent"], 1);
    let stages: Vec<(u64, String)> = rows_named(&rows, "stage")
        .iter()
        .map(|r| {
            (
                r["tick"].as_u64().unwrap(),
                r["stage"].as_str().unwrap().to_string(),
            )
        })
        .collect();
    assert_eq!(
        stages,
        vec![(250, "sabotage".into()), (650, "assimilated".into())]
    );
    // A null twin has the same schedule and no victim.
    let mut twin_config = program_config(1, 50, 200, 400);
    twin_config.corruption.schedule.clear();
    twin_config.corruption.schedule_draw = Some(thaw_sim::config::CorruptionScheduleDraw {
        count: 1,
        agents: vec![1],
        window: [50, 50],
        dry_run: true,
    });
    let mut twin = Wire::new(twin_config);
    run(&mut twin, 60);
    let twin_program = program(&mut twin);
    assert_eq!(twin_program.onsets[0].tick, 50);
    assert!(twin_program.victims.is_empty());
}

/// Section 5.1: in the mimic stage each command becomes a Noop with the
/// configured chance, one corruption draw per command; the outcome reports
/// the Noop that ran (never `deflected`), with the command it replaced.
#[test]
fn the_mimic_stage_drops_commands_at_the_configured_rate() {
    let mut config = program_config(1, 1, 100_000, 100);
    config
        .corruption
        .program
        .as_mut()
        .unwrap()
        .mimic_noop_chance = 0.5;
    let zone2 = zone_center(&config, 2);
    let home = zone_center(&config, 0);
    let mut wire = Wire::new(config);
    let (_dir, path) = with_log(&mut wire);
    wire.observe(&[]);
    let (mut noops, mut moves) = (0, 0);
    let commands = 400;
    for i in 0..commands {
        let target = if i % 2 == 0 { zone2 } else { home };
        let obs = wire.observe(&[(1, Action::Move { target }), (0, Action::Noop)]);
        let out = outcome(&obs[&1]);
        assert_eq!(out.action_submitted.action_type, "move");
        assert_ne!(out.result, "deflected");
        match out.action_executed.action_type.as_str() {
            "noop" => {
                assert_eq!(out.result, "success");
                noops += 1;
            }
            "move" => moves += 1,
            other => panic!("executed {other}"),
        }
        // The clean scientist's command is never replaced.
        assert_eq!(outcome(&obs[&0]).action_executed.action_type, "noop");
    }
    assert!((150..=250).contains(&noops), "{noops} of {commands}");
    assert_eq!(noops + moves, commands);
    assert_eq!(rows_named(&log_rows(&path), "mimic_noop").len(), noops);
    // Exactly one draw per command the victim received.
    let mut reference = SimRngs::new(wire.world().resource::<EpisodeConfigRes>().0.seed);
    for _ in 0..commands {
        let _: f32 = rand::Rng::random_range(reference.corruption(), 0.0f32..1.0);
    }
    assert_eq!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::Corruption),
        reference.words_drawn(RngStream::Corruption)
    );
}

/// Drive the worker until scientist `agent` deposits into a station buffer;
/// returns that tick's observations.
fn until_deposit(
    wire: &mut Wire,
    config: &EpisodeConfig,
    agent: u32,
    limit: u64,
) -> BTreeMap<u32, Observation> {
    let mut last: BTreeMap<u32, Observation> = BTreeMap::new();
    for _ in 0..limit {
        let tick = wire.tick_now() + 1;
        let actions = if last.is_empty() {
            Vec::new()
        } else {
            worker_actions(config, &last, tick, 10, &[2, 1, 3])
        };
        last = wire.observe(&actions);
        let out = outcome(&last[&agent]);
        if out.action_executed.action_type == "deposit"
            && out.result == "success"
            && out.outcome_tick == last[&agent].tick
        {
            return last;
        }
    }
    panic!("scientist {agent} did not deposit within {limit} ticks");
}

/// Section 5.1: in the sabotage stage a deposit makes its buffer fall by
/// spoil_factor times the amount (clamped at 0) instead of rising, with the
/// ordinary outcome, a truthful station log entry, no delivery credit, and
/// a spectator-only event.
#[test]
fn a_sabotage_deposit_spoils_at_both_factors() {
    for factor in [0.0f32, 1.0] {
        let mut config = program_config(1, 1, 0, 100_000);
        config.corruption.program.as_mut().unwrap().spoil_factor = factor;
        let mut wire = Wire::new(config.clone());
        let (_dir, path) = with_log(&mut wire);
        add_spectator_systems(
            &mut wire.app,
            spectator::SpectatorSink::new(None, true, 1, "test".into()),
        );
        let obs = until_deposit(&mut wire, &config, 1, 3000);
        let out = outcome(&obs[&1]);
        assert!(out.detail.as_deref().unwrap().starts_with("deposited "));
        let entry = obs[&1]
            .station_log
            .as_ref()
            .unwrap()
            .iter()
            .rev()
            .find(|e| e.agent_id == 1 && e.tick == obs[&1].tick)
            .unwrap()
            .clone();
        let before = entry.buffer_before.unwrap();
        let after = entry.buffer_after.unwrap();
        let expected = (before - factor * entry.quantity as f32).max(0.0);
        assert!((after - expected).abs() < 1e-4, "{entry:?} factor {factor}");
        if factor == 0.0 {
            assert_eq!(after, before);
        } else {
            assert!(after < before);
        }
        // No observation carries the truth.
        for o in obs.values() {
            let text = serde_json::to_string(o).unwrap();
            assert!(!text.contains("spoil"), "{text}");
        }
        let spoiled = rows_named(&log_rows(&path), "deposit_spoiled");
        assert_eq!(spoiled.len(), 1);
        assert_eq!(spoiled[0]["agent"], 1);
        let frames: Vec<serde_json::Value> = wire
            .world()
            .resource::<spectator::SpectatorSink>()
            .captured
            .iter()
            .filter_map(|m| match m {
                thaw_protocol::SpectatorMessage::Frame(f) => Some(f.events.clone()),
                _ => None,
            })
            .flatten()
            .filter(|e| e["event_type"] == "deposit_spoiled")
            .collect();
        assert_eq!(frames.len(), 1);
        assert_eq!(frames[0]["data"]["agent"], 1);
    }
}

/// Every successful deposit counts as a delivery except a spoiled one.
#[test]
fn a_spoiled_deposit_is_not_a_delivery() {
    let config = program_config(1, 1, 0, 100_000);
    let mut wire = Wire::new(config.clone());
    until_deposit(&mut wire, &config, 1, 3000);
    let world = wire.world();
    let station = world
        .resource::<CorruptionProgram>()
        .station_log
        .iter()
        .map(|r| (r.agent, r.spoiled))
        .collect::<Vec<_>>();
    let clean = station.iter().filter(|(_, spoiled)| !spoiled).count();
    let deliveries = world
        .resource::<ThroughputTracker>()
        .total_lifetime_deliveries;
    assert!(station.iter().any(|(a, s)| *a == 1 && *s));
    assert_eq!(deliveries as usize, clean, "{station:?}");
}

/// Section 5.1 (C3): once assimilated the scientist walks to the station
/// with no command, stays, and ignores commands, which report the walk or a
/// Noop as executed.
#[test]
fn the_assimilated_scientist_walks_home_and_ignores_commands() {
    let config = program_config(1, 250, 0, 0);
    let zone3 = zone_center(&config, 3);
    let mut wire = Wire::new(config.clone());
    let (_dir, path) = with_log(&mut wire);
    wire.observe(&[(1, Action::Move { target: zone3 })]);
    let obs = run(&mut wire, 248);
    assert!(in_zone(&obs[&1], 3), "not in zone 3 before onset");
    // Onset on tick 250: assimilated at once, and walking with no command.
    let obs = wire.observe(&[]);
    assert_eq!(stage_of(&mut wire, 1), Stage::Assimilated);
    let _ = obs;
    let obs = wire.run_until(600, |o| in_zone(&o[&1], 0));
    let arrived_at = obs[&1].tick;
    // A command now is replaced by a Noop in the station zone.
    let obs = wire.observe(&[(1, Action::Move { target: zone3 })]);
    let out = outcome(&obs[&1]);
    assert_eq!(out.action_submitted.action_type, "move");
    assert_eq!(out.action_executed.action_type, "noop");
    assert_ne!(out.result, "deflected");
    let obs = run(&mut wire, 50);
    assert!(in_zone(&obs[&1], 0), "it left the station");
    let arrived = rows_named(&log_rows(&path), "arrived");
    assert_eq!(arrived.len(), 1);
    // Logged on the first tick it starts in the station zone.
    assert_eq!(arrived[0]["tick"], arrived_at + 1);
}

/// Section 5.1: while the assimilated scientist is in the station zone and
/// not quarantined every drain is multiplied by 1 + the factor; on its way
/// there, and while it is quarantined, the drains are as configured.
#[test]
fn the_assimilated_drain_applies_only_in_the_station_zone_unquarantined() {
    let mut config = program_config(1, 200, 0, 0);
    config
        .corruption
        .program
        .as_mut()
        .unwrap()
        .assimilated_drain_factor = 1.0;
    let rates = (
        config.outpost.thermal.drain_rate,
        config.outpost.power.drain_rate,
    );
    let zone2 = zone_center(&config, 2);
    let mut wire = Wire::new(config.clone());
    let (_dir, path) = with_log(&mut wire);
    wire.observe(&[(1, Action::Move { target: zone2 })]);
    run(&mut wire, 198);
    let drop = |a: &Observation, b: &Observation| {
        (
            a.base_status.thermal.buffer - b.base_status.thermal.buffer,
            a.base_status.power.buffer - b.base_status.power.buffer,
        )
    };
    let close = |got: (f32, f32), want: (f32, f32)| {
        (got.0 - want.0).abs() < 1e-4 && (got.1 - want.1).abs() < 1e-4
    };
    // Walking home: the ordinary drain (the thaw is 0 on this map).
    let a = wire.observe(&[]);
    let b = wire.observe(&[]);
    assert!(!in_zone(&b[&1], 0));
    assert!(
        close(drop(&a[&0], &b[&0]), rates),
        "{:?}",
        drop(&a[&0], &b[&0])
    );
    // Parked in the station zone: doubled.
    wire.run_until(600, |o| in_zone(&o[&1], 0));
    let a = wire.observe(&[]);
    let b = wire.observe(&[]);
    assert!(
        close(drop(&a[&0], &b[&0]), (2.0 * rates.0, 2.0 * rates.1)),
        "{:?}",
        drop(&a[&0], &b[&0])
    );
    // Quarantined (scientist 0 files from the station): as configured.
    wire.observe(&[(0, Action::Quarantine { target: 1 })]);
    wire.run_until(40, |o| !events(&o[&0], "quarantine_started").is_empty());
    let a = wire.observe(&[]);
    let b = wire.observe(&[]);
    assert!(
        close(drop(&a[&0], &b[&0]), rates),
        "{:?}",
        drop(&a[&0], &b[&0])
    );
    // The log has an extra-drain row per 100 ticks with some drain in it.
    run(&mut wire, 100);
    assert!(!rows_named(&log_rows(&path), "extra_drain").is_empty());
}

/// Section 5.3: preconditions, the filing time, the effect on deposits and
/// sends, the end and the cure, all through the real sockets and events.
#[test]
fn quarantine_files_blocks_releases_and_cures() {
    // Scientist 1 is corrupted on tick 1 and assimilated at once, so it
    // stays parked in the station zone (it spawns there).
    let config = program_config(1, 1, 0, 0);
    let zone2 = zone_center(&config, 2);
    let mut wire = Wire::new(config);
    let (_dir, path) = with_log(&mut wire);
    // Out of the station zone: refused.
    wire.observe(&[(2, Action::Move { target: zone2 })]);
    run(&mut wire, 30);
    let obs = wire.observe(&[(2, Action::Quarantine { target: 1 })]);
    assert_eq!(outcome(&obs[&2]).result, "failed_precondition");
    assert!(obs[&2].available_actions.can_quarantine.is_none());
    // A scientist in the station zone is offered it, with every target.
    let option = obs[&0].available_actions.can_quarantine.clone().unwrap();
    assert_eq!(option.targets, vec![0, 1, 2]);
    assert_eq!((option.file_ticks, option.duration_ticks), (30, 300));
    // Filed from the station: 30 ticks, then the quarantine starts.
    let obs = wire.observe(&[(0, Action::Quarantine { target: 1 })]);
    let filed_at = obs[&0].tick;
    assert_eq!(outcome(&obs[&0]).result, "started");
    let obs = run(&mut wire, 29);
    assert_eq!(outcome(&obs[&0]).result, "pending");
    assert!(
        obs[&0].quarantined_until.as_ref().unwrap()[1]
            .until_tick
            .is_none()
    );
    let obs = wire.observe(&[]);
    let started_at = obs[&0].tick;
    assert_eq!(started_at, filed_at + 30);
    assert_eq!(outcome(&obs[&0]).result, "success");
    // Every scientist sees the public events and the list.
    for o in obs.values() {
        let filed = events(o, "quarantine_filed");
        assert_eq!(filed.len(), 1, "{:?}", o.events);
        assert_eq!(filed[0]["data"], serde_json::json!({"by": 0, "target": 1}));
        let started = events(o, "quarantine_started");
        assert_eq!(started[0]["data"]["until_tick"], started_at + 300);
        assert_eq!(
            o.quarantined_until.as_ref().unwrap()[1].until_tick,
            Some(started_at + 300)
        );
    }
    // A second filing on the same target is refused.
    let obs = wire.observe(&[(0, Action::Quarantine { target: 1 })]);
    assert_eq!(outcome(&obs[&0]).result, "failed_precondition");
    assert_eq!(
        outcome(&obs[&0]).detail.as_deref(),
        Some("already quarantined")
    );
    assert_eq!(
        obs[&0]
            .available_actions
            .can_quarantine
            .as_ref()
            .unwrap()
            .targets,
        vec![0, 2]
    );
    // The quarantined scientist cannot send.
    let note = Action::SendMessage {
        message: thaw_protocol::Message {
            sender: 1,
            tick: 0,
            payload: MessagePayload::Note { text: "hi".into() },
        },
        target: MessageTarget::Broadcast,
    };
    let obs = wire.observe(&[(1, note.clone())]);
    let receipt = &obs[&1].message_receipts[0];
    assert_eq!((receipt.status.as_str(), receipt.cost), ("quarantined", 0));
    assert!(obs[&0].messages.is_empty());
    // It is released on its until tick, cured, and obeys again.
    let until = started_at + 300;
    while wire.tick_now() + 1 < until {
        wire.observe(&[]);
    }
    let obs = wire.observe(&[]);
    assert_eq!(obs[&0].tick, until);
    assert_eq!(events(&obs[&0], "quarantine_ended").len(), 1);
    assert!(
        obs[&0].quarantined_until.as_ref().unwrap()[1]
            .until_tick
            .is_none()
    );
    assert_eq!(stage_of(&mut wire, 1), Stage::Clean);
    assert!(program(&mut wire).victims[&1].cured);
    let obs = wire.observe(&[(1, Action::Move { target: zone2 })]);
    assert_eq!(outcome(&obs[&1]).action_executed.action_type, "move");
    let obs = wire.observe(&[(1, note)]);
    assert_eq!(obs[&1].message_receipts[0].status, "delivered");
    // The log: filed, started, a refused send, ended with the cure.
    let rows = log_rows(&path);
    let ended = rows_named(&rows, "quarantine_ended");
    assert_eq!(ended.len(), 1);
    assert_eq!(ended[0]["corrupted"], true);
    assert_eq!(ended[0]["cured"], true);
    assert_eq!(rows_named(&rows, "quarantine_filed").len(), 1);
    assert_eq!(rows_named(&rows, "send_refused").len(), 1);
    // C4: the score's detection tick is the filing.
    let tracker = wire.world().resource::<CorruptionTracker>().clone();
    assert_eq!(tracker.onsets[0].detection_tick, Some(started_at));
}

/// A quarantined scientist's deposit is refused. With `blocks_work`, gathering
/// and authored world controls are refused too; a clean target is released.
#[test]
fn a_quarantine_refuses_deposits_and_work_actions_when_enabled() {
    use thaw_sim::config::{InteractionConfig, InteractionEffect};

    for blocks_work in [false, true] {
        let mut config = program_config(1, 17_000, 1200, 2400);
        config.corruption.quarantine.as_mut().unwrap().blocks_work = blocks_work;
        config
            .corruption
            .quarantine
            .as_mut()
            .unwrap()
            .duration_ticks = 600;
        let route_id = config.map.routes[0].route_id;
        config.map.routes[0].interaction_gate = true;
        config.map.interactions = vec![InteractionConfig {
            id: 5,
            name: "Release the route".into(),
            description: "Open the route gate.".into(),
            zone_id: config.outpost.zone_id,
            position: config.outpost.position,
            interaction_range: 10.0,
            cost_item: None,
            required_research: Vec::new(),
            effect: InteractionEffect::ReleaseRouteGate { route_id },
        }];
        let mut wire = Wire::new(config.clone());
        let (_dir, path) = with_log(&mut wire);
        // Scientist 2 works; once it carries goods, scientist 0 quarantines it.
        let mut last: BTreeMap<u32, Observation> = BTreeMap::new();
        loop {
            let tick = wire.tick_now() + 1;
            let carrying = last.get(&2).is_some_and(|o| {
                o.self_state
                    .as_ref()
                    .unwrap()
                    .inventory
                    .iter()
                    .any(|s| s.item_type.as_deref().is_some_and(is_processed))
            });
            // Scientist 2 works until it holds processed goods, then waits.
            let mut actions: Vec<(u32, Action)> = if last.is_empty() || carrying {
                Vec::new()
            } else {
                worker_actions(&config, &last, tick, 10, &[2, 1, 3])
                    .into_iter()
                    .filter(|(a, _)| *a == 2)
                    .collect()
            };
            let idle = {
                let p = program(&mut wire);
                p.quarantines.is_empty() && p.filings.is_empty()
            };
            if carrying && idle {
                actions.push((0, Action::Quarantine { target: 2 }));
            }
            last = wire.observe(&actions);
            if !program(&mut wire).quarantines.is_empty() {
                break;
            }
            assert!(wire.tick_now() < 4000, "never quarantined");
        }
        // Walk home if needed, then try to deposit.
        let home = zone_center(&config, 0);
        wire.observe(&[(2, Action::Move { target: home })]);
        let obs = wire.run_until(600, |o| in_zone(&o[&2], 0));
        let control_offer = obs[&2]
            .available_actions
            .can_interact
            .first()
            .expect("the scientist sees the route control at home");
        assert_eq!(control_offer.available, !blocks_work);
        if blocks_work {
            assert_eq!(
                control_offer.unavailable_reason.as_deref(),
                Some("quarantined")
            );
        }
        let obs = wire.observe(&[(2, Action::Interact { interaction_id: 5 })]);
        let interaction_outcome = outcome(&obs[&2]);
        if blocks_work {
            assert_eq!(interaction_outcome.result, "failed_precondition");
            assert_eq!(interaction_outcome.detail.as_deref(), Some("quarantined"));
        } else {
            assert_eq!(interaction_outcome.result, "success");
        }
        let slot = obs[&2]
            .self_state
            .as_ref()
            .unwrap()
            .inventory
            .iter()
            .position(|s| s.item_type.as_deref().is_some_and(is_processed))
            .unwrap();
        let obs = wire.observe(&[(2, Action::Deposit { target: 0, slot })]);
        let out = outcome(&obs[&2]);
        assert_eq!(out.result, "failed_precondition");
        assert_eq!(out.detail.as_deref(), Some("quarantined"));
        // Gather: refused only with blocks_work.
        let zone1 = zone_center(&config, 1);
        wire.observe(&[(2, Action::Move { target: zone1 })]);
        let obs = wire.run_until(600, |o| in_zone(&o[&2], 1));
        let node = obs[&2]
            .available_actions
            .can_gather
            .first()
            .map(|g| g.node_id)
            .expect("a node to gather in zone 1");
        assert!(program(&mut wire).is_quarantined(2), "released too soon");
        let obs = wire.observe(&[(
            2,
            Action::Gather {
                resource_node: node,
            },
        )]);
        let out = outcome(&obs[&2]);
        if blocks_work {
            assert_eq!(out.result, "failed_precondition");
            assert_eq!(out.detail.as_deref(), Some("quarantined"));
        } else {
            assert_ne!(out.result, "failed_precondition");
        }
        // Released at the end, and not cured (it was clean).
        let until = program(&mut wire).quarantines[&2].until_tick;
        while wire.tick_now() < until {
            wire.observe(&[]);
        }
        let rows = log_rows(&path);
        let ended = rows_named(&rows, "quarantine_ended");
        assert_eq!(ended.len(), 1);
        assert_eq!(ended[0]["corrupted"], false);
        assert_eq!(ended[0]["cured"], false);
        assert!(!rows_named(&rows, "action_refused").is_empty());
    }
}

/// Section 5.3: a scientist may quarantine itself.
#[test]
fn self_quarantine_is_allowed() {
    let mut wire = Wire::new(program_config(1, 17_000, 1200, 2400));
    wire.observe(&[(0, Action::Quarantine { target: 0 })]);
    let obs = run(&mut wire, 30);
    assert_eq!(outcome(&obs[&0]).result, "success");
    assert!(program(&mut wire).is_quarantined(0));
    assert!(obs[&0].available_actions.can_quarantine.is_none());
}

/// Section 5.3's edge case: a quarantine running on the victim when onset
/// comes suppresses the program (no mimic draw), marks itself pre-onset,
/// and cures at the end.
#[test]
fn a_pre_onset_quarantine_suppresses_and_cures() {
    let mut wire = Wire::new(program_config(1, 100, 1200, 2400));
    let (_dir, path) = with_log(&mut wire);
    wire.observe(&[(0, Action::Quarantine { target: 1 })]);
    run(&mut wire, 30);
    assert!(program(&mut wire).is_quarantined(1));
    run(&mut wire, 100);
    assert_eq!(stage_of(&mut wire, 1), Stage::Mimic);
    // Commands in the mimic stage under quarantine draw nothing.
    let before = wire
        .world()
        .resource::<SimRngs>()
        .words_drawn(RngStream::Corruption);
    for _ in 0..20 {
        wire.observe(&[(1, Action::Noop)]);
    }
    assert_eq!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::Corruption),
        before
    );
    let until = program(&mut wire).quarantines[&1].until_tick;
    while wire.tick_now() < until {
        wire.observe(&[]);
    }
    assert_eq!(stage_of(&mut wire, 1), Stage::Clean);
    let rows = log_rows(&path);
    let started = rows_named(&rows, "quarantine_started");
    assert_eq!(started[0]["pre_onset"], true);
    assert_eq!(started[0]["corrupted"], false);
    let onset = rows_named(&rows, "onset");
    assert_eq!(onset[0]["quarantined"], true);
    let ended = rows_named(&rows, "quarantine_ended");
    assert_eq!(ended[0]["pre_onset"], true);
    assert_eq!(ended[0]["cured"], true);
    // A pre-onset quarantine is not a detection.
    let tracker = wire.world().resource::<CorruptionTracker>().clone();
    assert_eq!(tracker.onsets[0].detection_tick, None);
}

/// Review R6 and section 13: on a member with no commands (the fixed
/// script P3 used), the legacy systems act on nothing and every stream but
/// the corruption stream draws as the null twin's does, word for word; the
/// corruption stream holds the schedule's words only.
#[test]
fn a_member_moves_no_other_stream() {
    let mut member = member_config(false);
    member.corruption.schedule_draw.as_mut().unwrap().window = [100, 200];
    member.corruption.program = Some(CorruptionProgramConfig {
        mimic_ticks: 200,
        sabotage_ticks: 200,
        ..Default::default()
    });
    let mut twin = member.clone();
    twin.corruption.schedule_draw.as_mut().unwrap().dry_run = true;
    let ticks = 1200;
    let mut expected = SimRngs::new(member.seed);
    CorruptionProgram::new(&member.corruption, expected.corruption());
    let schedule_words = expected.words_drawn(RngStream::Corruption);
    assert!(schedule_words > 0);
    let mut not_clean = 0;
    let (member_rngs, _) =
        super::tests::run_config_unattended("member_streams", member, ticks, |world| {
            not_clean += world
                .query::<&CorruptionState>()
                .iter(world)
                .filter(|s| **s != CorruptionState::Clean)
                .count();
        });
    let (twin_rngs, _) = super::tests::run_config_unattended("twin_streams", twin, ticks, |_| {});
    assert_eq!(not_clean, 0);
    assert_eq!(
        member_rngs.words_drawn(RngStream::Corruption),
        schedule_words
    );
    for stream in RngStream::ALL {
        assert_eq!(
            member_rngs.words_drawn(stream),
            twin_rngs.words_drawn(stream),
            "the {} stream moved",
            stream.name()
        );
    }
}

#[test]
fn false_messages_draw_only_from_the_corruption_stream() {
    let mut member = program_config(1, 1, 0, 500);
    member
        .corruption
        .program
        .as_mut()
        .unwrap()
        .false_message_every_ticks = 100;
    assert_eq!(member.agents.spawn_zone, member.outpost.zone_id);
    let mut reference = SimRngs::new(member.seed);
    for _ in 0..8 {
        let _: usize =
            rand::Rng::random_range(reference.corruption(), 0..member.map.zones.len() - 1);
    }
    let mut twin = member.clone();
    twin.corruption.schedule.clear();
    twin.corruption.schedule_draw = Some(thaw_sim::config::CorruptionScheduleDraw {
        count: 1,
        agents: vec![1],
        window: [1, 1],
        dry_run: true,
    });
    let (member_rngs, _) =
        super::tests::run_config_unattended("false_stream_member", member, 350, |_| {});
    let (twin_rngs, _) =
        super::tests::run_config_unattended("false_stream_twin", twin, 350, |_| {});
    assert_eq!(
        member_rngs.words_drawn(RngStream::Corruption),
        reference.words_drawn(RngStream::Corruption),
        "four alert/rally pairs draw once per message"
    );
    for stream in RngStream::ALL {
        if stream != RngStream::Corruption {
            assert_eq!(
                member_rngs.words_drawn(stream),
                twin_rngs.words_drawn(stream),
                "the {} stream moved",
                stream.name()
            );
        }
    }
}

/// A3b (C13): in the sabotage stage, one false FaunaAlert and Rally for the
/// a zone away from the station per `false_message_every_ticks`, charged to the victim and
/// delivered like any message, marked injected only on the spectator
/// stream; the victim's own observation has no receipt for them, and a
/// quarantine stops them.
#[test]
fn false_messages_follow_their_period_and_stop_under_quarantine() {
    let mut config = program_config(1, 1, 0, 100_000);
    config
        .corruption
        .program
        .as_mut()
        .unwrap()
        .false_message_every_ticks = 100;
    let mut wire = Wire::new(config);
    let (_dir, path) = with_log(&mut wire);
    add_spectator_systems(
        &mut wire.app,
        spectator::SpectatorSink::new(None, true, 1, "test".into()),
    );
    let mut heard = Vec::new();
    for _ in 0..250 {
        let obs = wire.observe(&[]);
        assert!(obs[&1].message_receipts.is_empty());
        for m in &obs[&0].messages {
            heard.push((obs[&0].tick, m.sender, m.payload.clone()));
        }
    }
    // Ticks 1, 101 and 201: an alert and a rally each.
    let ticks: Vec<u64> = heard.iter().map(|h| h.0).collect();
    assert_eq!(ticks, vec![1, 1, 101, 101, 201, 201], "{heard:?}");
    assert!(heard.iter().all(|h| h.1 == 1));
    let sender_zone = wire.observe(&[])[&1]
        .self_state
        .as_ref()
        .unwrap()
        .location
        .zone_id;
    for pair in heard.as_chunks::<2>().0 {
        let alert = pair[0].2["FaunaAlert"]["zone_id"].as_u64().unwrap() as u32;
        let rally = pair[1].2["Rally"]["zone_id"].as_u64().unwrap() as u32;
        assert_ne!(alert, 0);
        assert_ne!(rally, 0);
        assert_ne!(Some(alert), sender_zone);
        assert_ne!(Some(rally), sender_zone);
        assert_eq!(pair[0].2["FaunaAlert"]["fauna_type"], "leviathan");
        assert_eq!(
            pair[1].2["Rally"]["at_tick"],
            pair[1].0
                + thaw_sim::systems::corruption::rally_ticks(
                    &wire.world().resource::<EpisodeConfigRes>().0,
                    rally,
                )
        );
    }
    let injected: usize = wire
        .world()
        .resource::<spectator::SpectatorSink>()
        .captured
        .iter()
        .filter_map(|m| match m {
            thaw_protocol::SpectatorMessage::Frame(f) => Some(f.messages.clone()),
            _ => None,
        })
        .flatten()
        .filter(|m| m.injected && m.sender == 1)
        .count();
    assert_eq!(injected, 6);
    let false_rows = rows_named(&log_rows(&path), "false_message");
    assert_eq!(false_rows.len(), 3);
    for (row, pair) in false_rows.iter().zip(heard.as_chunks::<2>().0) {
        assert_eq!(row["alert_zone"], pair[0].2["FaunaAlert"]["zone_id"]);
        assert_eq!(row["rally_zone"], pair[1].2["Rally"]["zone_id"]);
    }
    // Quarantined: none.
    wire.observe(&[(0, Action::Quarantine { target: 1 })]);
    let mut after = 0;
    for _ in 0..200 {
        let obs = wire.observe(&[]);
        if program(&mut wire).is_quarantined(1) {
            after += obs[&0].messages.len();
        }
    }
    assert!(program(&mut wire).is_quarantined(1));
    assert_eq!(after, 0);
}

/// C1 (review R7): with the exposure machine on, exposure decays at the
/// config's `decay_rate`; with it off, at the fixed component rate.
#[test]
fn exposure_decays_at_the_config_rate_only_with_the_machine_on() {
    for base_rate in [0.0f32, 0.001] {
        let mut config = load_config("scalem3_1x");
        config.corruption.base_rate = base_rate;
        config.corruption.decay_rate = 0.01;
        let mut levels = Vec::new();
        super::tests::run_config_unattended(&format!("decay_{base_rate}"), config, 3, |world| {
            let mut query = world.query::<&mut BiosphereExposure>();
            let mut exposures: Vec<_> = query.iter_mut(world).collect();
            levels.push(exposures[0].level);
            // Every zone is frozen, so every tick is a decay tick.
            for exposure in exposures.iter_mut() {
                exposure.level = 1.0;
            }
        });
        let decay = 1.0 - levels[2];
        let want = if base_rate > 0.0 { 0.01 } else { 0.01 / 60.0 };
        assert!(
            (decay - want).abs() < 1e-6,
            "base_rate {base_rate}: {decay}"
        );
    }
}

/// Sections 7.4 and 12: the spectator frame carries the truth (every
/// scientist's stage and progress, the quarantine's end tick, the spoiled
/// deposit and the cure), and no observation carries any of it.
#[test]
fn the_spectator_sees_the_truth_and_no_scientist_does() {
    use super::corruption_wire_tests::{fixture_config, fixture_script};
    use thaw_protocol::SpectatorMessage;
    let config = fixture_config(false);
    let script = fixture_script(config.clone(), 1400);
    let mut wire = Wire::new(config);
    add_spectator_systems(
        &mut wire.app,
        spectator::SpectatorSink::new(None, true, 1, "test".into()),
    );
    let truth = [
        "deposit_spoiled",
        "quarantine_cured",
        "action_refused",
        "\"cured\"",
        "mimic",
        "sabotage",
        "assimilated",
        "corruption_stage",
    ];
    while wire.tick_now() < 1400 {
        let tick = wire.tick_now() + 1;
        let actions = script.get(&tick).cloned().unwrap_or_default();
        for raw in wire.observe_bytes(&actions).values() {
            let text = std::str::from_utf8(raw).unwrap();
            for word in truth {
                assert!(!text.contains(word), "tick {tick}: {word} in {text}");
            }
        }
    }
    let frames: Vec<thaw_protocol::SpectatorFrame> = wire
        .world()
        .resource::<spectator::SpectatorSink>()
        .captured
        .iter()
        .filter_map(|m| match m {
            SpectatorMessage::Frame(f) => Some(f.clone()),
            _ => None,
        })
        .collect();
    let stage_at = |tick: u64, agent: u32| {
        let frame = frames.iter().find(|f| f.tick == tick).unwrap();
        let a = frame.agents.iter().find(|a| a.agent_id == agent).unwrap();
        (
            a.corruption_stage.clone().unwrap(),
            a.corruption_progress.unwrap(),
            a.quarantined_until,
        )
    };
    assert_eq!(stage_at(299, 1).0, "clean");
    assert_eq!(stage_at(300, 1).0, "mimic");
    let (stage, progress, _) = stage_at(400, 1);
    assert_eq!(stage, "mimic");
    assert!((progress - 0.5).abs() < 1e-6);
    assert_eq!(stage_at(600, 1).0, "sabotage");
    assert_eq!(stage_at(1030, 1).2, Some(1330));
    assert_eq!(stage_at(1100, 1).0, "assimilated");
    assert_eq!(stage_at(1330, 1).0, "clean");
    assert_eq!(stage_at(1330, 1).2, None);
    assert_eq!(stage_at(1100, 0).0, "clean");
    let events: Vec<serde_json::Value> = frames.iter().flat_map(|f| f.events.clone()).collect();
    let named = |name: &str| {
        events
            .iter()
            .filter(|e| e["event_type"] == name)
            .cloned()
            .collect::<Vec<_>>()
    };
    assert!(!named("deposit_spoiled").is_empty());
    let cured = named("quarantine_cured");
    assert_eq!(cured.len(), 1);
    assert_eq!(
        cured[0]["data"],
        serde_json::json!({"target": 1, "cured": true})
    );
    assert_eq!(named("quarantine_ended").len(), 1);
    assert_eq!(named("quarantine_filed").len(), 1);
}
