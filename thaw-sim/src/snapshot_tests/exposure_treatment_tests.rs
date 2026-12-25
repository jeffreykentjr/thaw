//! Exposure corruption on the real schedule (issue #983): quarantine treats
//! it where the config opts in, and exposure follows the occupied zone.

use super::*;
use thaw_sim::config::QuarantineConfig;
use thaw_sim::corruption_program::CorruptionProgram;

const FIELD: u32 = 3;
const FILE_TICKS: u64 = 3;
const DURATION: u64 = 20;

/// level0_1x with the exposure machine on and zone 3 fully thawed: activity
/// 1.0, so a scientist there gains 0.01 a tick, is corrupted at 0.1 and
/// assimilated 100 ticks later. The station is frozen.
fn exposure_config(quarantine: Option<QuarantineConfig>) -> EpisodeConfig {
    let mut config = load_config("level0_1x");
    for zone in &mut config.map.zones {
        if zone.zone_id == FIELD {
            zone.initial_terrain = "thawed".to_string();
            zone.initial_thaw_level = 1.0;
        }
    }
    config.corruption.base_rate = 0.01;
    config.corruption.exposure_threshold = 0.3;
    config.corruption.onset_threshold = 0.1;
    config.corruption.assimilation_rate = 0.01;
    config.corruption.decay_rate = 0.001;
    config.corruption.quarantine = quarantine;
    config
}

fn treatment() -> QuarantineConfig {
    QuarantineConfig {
        file_ticks: FILE_TICKS as u32,
        duration_ticks: DURATION,
        ..Default::default()
    }
}

/// A run with scientist 1 standing in the field and JSON observations.
fn exposed_sim(config: EpisodeConfig) -> Sim {
    let mut sim = Sim::new(config);
    sim.world().resource_mut::<ZmqSockets>().use_json = true;
    let world = sim.world();
    let mut agents = world.query::<(
        &AgentId,
        &mut Position,
        &mut CurrentZone,
        &mut AgentLocation,
    )>();
    let (_, mut position, mut zone, mut location) = agents
        .iter_mut(world)
        .find(|(id, ..)| id.0 == 1)
        .expect("second scientist");
    position.0 = Position2D { x: 90.0, y: 30.0 };
    zone.0 = ZoneId(FIELD);
    *location = AgentLocation::InZone(ZoneId(FIELD));
    sim
}

fn state(sim: &mut Sim, agent: u32) -> (CorruptionState, f32) {
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &CorruptionState, &BiosphereExposure)>();
    agents
        .iter(world)
        .find(|(id, ..)| id.0 == agent)
        .map(|(_, state, exposure)| (*state, exposure.level))
        .expect("agent exists")
}

fn set_corruption(sim: &mut Sim, agent: u32, to: CorruptionState) {
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &mut CorruptionState)>();
    let (_, mut state) = agents
        .iter_mut(world)
        .find(|(id, _)| id.0 == agent)
        .expect("agent exists");
    *state = to;
}

fn run_to(sim: &mut Sim, tick: u64) {
    while sim.tick_now() < tick {
        sim.tick(&[]);
    }
}

fn observe(sim: &mut Sim, actions: &[(u32, Action)]) -> BTreeMap<u32, Observation> {
    sim.tick(actions)
        .iter()
        .map(|message| {
            (
                u32::from_le_bytes(message[..4].try_into().unwrap()),
                serde_json::from_slice(&message[12..]).expect("observation decodes"),
            )
        })
        .collect()
}

/// Scientist 0 quarantines scientist 1; returns the first tick it is free.
fn quarantine(sim: &mut Sim) -> u64 {
    observe(sim, &[(0, Action::Quarantine { target: 1 })]);
    let started = sim.tick_now() + FILE_TICKS;
    run_to(sim, started);
    let program = sim.world().resource::<CorruptionProgram>();
    let until = program.quarantines[&1].until_tick;
    assert_eq!(until, started + DURATION);
    until
}

fn onsets(sim: &mut Sim) -> usize {
    sim.world()
        .resource::<thaw_sim::ecs::resources::CorruptionTracker>()
        .onsets
        .len()
}

fn phase(observation: &Observation) -> (String, f32) {
    let me = observation.self_state.as_ref().unwrap();
    (me.corruption_phase.clone(), me.biosphere_exposure)
}

#[test]
fn treatment_holds_corruption_then_clears_it_and_the_exposure_behind_it() {
    let mut sim = exposed_sim(exposure_config(Some(treatment())));
    run_to(&mut sim, 30);
    let until = quarantine(&mut sim);
    let held = state(&mut sim, 1);
    assert!(matches!(held.0, CorruptionState::Blending { .. }));

    sim.tick(&[]);
    let held = state(&mut sim, 1);
    run_to(&mut sim, until - 1);
    assert_eq!(state(&mut sim, 1), held, "nothing advances in treatment");

    // Released on `until`, still standing in the field: clean, and exposed
    // for that one tick only.
    sim.tick(&[]);
    let (corruption, exposure) = state(&mut sim, 1);
    assert_eq!(corruption, CorruptionState::Clean);
    assert!((exposure - 0.01).abs() < 1e-6, "{exposure}");
    run_to(&mut sim, until + 8);
    assert_eq!(state(&mut sim, 1).0, CorruptionState::Clean);
    assert_eq!(onsets(&mut sim), 1);

    // Staying in the field corrupts it again, from the start.
    run_to(&mut sim, until + 11);
    assert!(matches!(
        state(&mut sim, 1).0,
        CorruptionState::Blending { .. }
    ));
    assert_eq!(onsets(&mut sim), 2);
}

#[test]
fn an_untreated_scientist_still_progresses_to_assimilated() {
    for config in [exposure_config(None), exposure_config(Some(treatment()))] {
        let mut sim = exposed_sim(config);
        run_to(&mut sim, 9);
        assert_eq!(state(&mut sim, 1).0, CorruptionState::Clean);
        run_to(&mut sim, 12);
        assert!(matches!(
            state(&mut sim, 1).0,
            CorruptionState::Blending { .. }
        ));
        run_to(&mut sim, 115);
        assert_eq!(state(&mut sim, 1).0, CorruptionState::Assimilated);
        assert_eq!(state(&mut sim, 0).0, CorruptionState::Clean);
    }
}

#[test]
fn treatment_brings_back_an_assimilated_scientist() {
    let mut sim = exposed_sim(exposure_config(Some(treatment())));
    run_to(&mut sim, 115);
    assert_eq!(state(&mut sim, 1).0, CorruptionState::Assimilated);
    let until = quarantine(&mut sim);
    run_to(&mut sim, until);
    assert_eq!(state(&mut sim, 1).0, CorruptionState::Clean);
    let away = Position2D { x: 180.0, y: 30.0 };
    let after = observe(&mut sim, &[(1, Action::Move { target: away })]);
    let outcome = after[&1].last_action_outcome.as_ref().unwrap();
    assert_ne!(outcome.result, "deflected", "it answers commands again");
}

/// A blending patient obeys its own commands, so the end of its treatment
/// does not interrupt the one it is carrying out.
#[test]
fn the_end_of_treatment_leaves_a_patients_command_alone() {
    let mut sim = exposed_sim(exposure_config(Some(treatment())));
    run_to(&mut sim, 30);
    let until = quarantine(&mut sim);
    run_to(&mut sim, until - 2);
    let far = Position2D { x: 180.0, y: 30.0 };
    sim.tick(&[(1, Action::Move { target: far })]);
    run_to(&mut sim, until + 2);
    assert_eq!(state(&mut sim, 1).0, CorruptionState::Clean);
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &ActionBuffer)>();
    let (_, buffer) = agents.iter(world).find(|(id, _)| id.0 == 1).unwrap();
    assert!(matches!(buffer.0, Action::Move { .. }), "{:?}", buffer.0);
}

#[test]
fn treatment_also_clears_a_scientist_that_was_only_exposed() {
    let mut config = exposure_config(Some(treatment()));
    config.corruption.onset_threshold = 0.3;
    let mut sim = exposed_sim(config);
    run_to(&mut sim, 25);
    let until = quarantine(&mut sim);
    assert!(state(&mut sim, 1).1 > 0.25);
    run_to(&mut sim, until);
    let (corruption, exposure) = state(&mut sim, 1);
    assert_eq!(corruption, CorruptionState::Clean);
    assert!((exposure - 0.01).abs() < 1e-6, "{exposure}");
    assert_eq!(onsets(&mut sim), 0);
}

#[test]
fn quarantine_without_a_cure_only_isolates() {
    let mut sim = exposed_sim(exposure_config(Some(QuarantineConfig {
        cure: false,
        ..treatment()
    })));
    run_to(&mut sim, 30);
    let before = state(&mut sim, 1);
    let until = quarantine(&mut sim);
    run_to(&mut sim, until);
    let after = state(&mut sim, 1);
    let ratio = |state: &CorruptionState| match state {
        CorruptionState::Blending { ratio } => *ratio,
        other => panic!("expected blending, got {other:?}"),
    };
    assert!(ratio(&after.0) > ratio(&before.0) + 0.2);
    assert!(after.1 > before.1);
}

/// A patient obeys its commands and sends no false messages, so the
/// corruption stream does not move; its deposits and messages are refused.
#[test]
fn quarantine_suspends_what_blending_does() {
    let mut config = exposure_config(Some(treatment()));
    config.corruption.assimilation_rate = 0.0;
    config.corruption.mimic_ceiling = 0.1;
    config.corruption.sabotage_ceiling = 1.0;
    let mut sim = exposed_sim(config);
    set_corruption(&mut sim, 1, CorruptionState::Blending { ratio: 0.95 });
    let until = quarantine(&mut sim);
    let drawn = |sim: &mut Sim| {
        sim.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::Corruption)
    };
    let before = drawn(&mut sim);
    assert!(before > 0, "blending draws before the quarantine");
    while sim.tick_now() < until - 1 {
        let deposit = sim.tick_now().is_multiple_of(2);
        let command = if deposit {
            Action::Deposit { target: 0, slot: 0 }
        } else {
            Action::Noop
        };
        let message = Action::SendMessage {
            message: thaw_protocol::Message {
                sender: 1,
                tick: 0,
                payload: thaw_protocol::MessagePayload::RoleDeclaration {
                    role: "patient".to_string(),
                },
            },
            target: MessageTarget::Broadcast,
        };
        let seen = observe(&mut sim, &[(1, command), (1, message)]);
        let outcome = seen[&1].last_action_outcome.as_ref().unwrap();
        if deposit {
            assert_eq!(outcome.detail.as_deref(), Some("quarantined"));
        } else {
            assert_eq!(outcome.result, "success");
        }
        assert_eq!(seen[&1].message_receipts[0].status, "quarantined");
        assert!(seen[&0].messages.is_empty());
    }
    assert_eq!(drawn(&mut sim), before);
    let seen = observe(&mut sim, &[]);
    assert_eq!(phase(&seen[&1]).0, "clean");
}

#[test]
fn an_exposure_episode_with_treatment_hides_nothing() {
    let mut sim = exposed_sim(exposure_config(Some(treatment())));
    run_to(&mut sim, 30);
    let seen = observe(&mut sim, &[]);
    let (name, exposure) = phase(&seen[&1]);
    assert_eq!(name, "blending");
    assert!(exposure > 0.1);
    assert!(seen[&0].station_log.is_none());
    let offer = seen[&0].available_actions.can_quarantine.as_ref().unwrap();
    assert_eq!(offer.targets, vec![0, 1]);
    assert_eq!(offer.duration_ticks, DURATION);
    assert!(
        seen[&1].available_actions.can_quarantine.is_none(),
        "only a scientist in the station zone files"
    );
    let until = quarantine(&mut sim);

    // The default MessagePack observations carry the same fields.
    sim.world().resource_mut::<ZmqSockets>().use_json = false;
    for message in sim.tick(&[]) {
        let observation: Observation =
            rmp_serde::from_slice(&message[12..]).expect("MessagePack decodes");
        let listed: Vec<_> = observation
            .quarantined_until
            .unwrap()
            .iter()
            .map(|row| (row.agent_id, row.until_tick))
            .collect();
        assert_eq!(listed, vec![(0, None), (1, Some(until))]);
    }
}

#[test]
fn without_the_block_there_is_no_quarantine() {
    let config = exposure_config(None);
    let value = serde_json::to_value(&config.corruption).unwrap();
    assert!(value.get("quarantine").is_none());
    let mut sim = exposed_sim(config);
    let seen = observe(&mut sim, &[(0, Action::Quarantine { target: 1 })]);
    let outcome = seen[&0].last_action_outcome.as_ref().unwrap();
    assert_eq!(outcome.result, "failed_precondition");
    assert!(seen[&0].quarantined_until.is_none());
    assert!(seen[&0].available_actions.can_quarantine.is_none());
    let saved = save_world(sim.world()).unwrap();
    let value: serde_json::Value = rmp_serde::from_slice(&saved.to_bytes()).unwrap();
    assert!(value["resources"].get("corruption_program").is_none());
}

#[test]
fn exposure_stops_when_a_scientist_steps_onto_a_route() {
    let mut config = exposure_config(None);
    config.corruption.onset_threshold = 10.0;
    let mut sim = exposed_sim(config);
    run_to(&mut sim, 20);
    let home = Position2D { x: 0.0, y: 0.0 };
    sim.tick(&[(1, Action::Move { target: home })]);
    let mut last = state(&mut sim, 1).1;
    assert!(last > 0.15);
    let mut on_route = 0;
    for _ in 0..60 {
        sim.tick(&[]);
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &CurrentZone, &AgentLocation)>();
        let (_, zone, location) = agents.iter(world).find(|(id, ..)| id.0 == 1).unwrap();
        let traveling = location.route().is_some();
        let named = zone.0.0;
        let exposure = state(&mut sim, 1).1;
        if traveling {
            on_route += 1;
            assert_eq!(named, FIELD, "CurrentZone still names the field");
            assert!((last - 0.001 - exposure).abs() < 1e-6, "{last} {exposure}");
        }
        last = exposure;
    }
    assert!(on_route > 50, "only {on_route} ticks on the route");
}

/// Both scientists at a thawed station without a working biofilter, so the
/// script needs no walking: 0 files on 1 just after both are corrupted.
fn restore_config() -> EpisodeConfig {
    let mut config = exposure_config(Some(treatment()));
    let station = config.outpost.zone_id;
    for zone in &mut config.map.zones {
        if zone.zone_id == station {
            zone.initial_terrain = "thawed".to_string();
            zone.initial_thaw_level = 1.0;
        }
    }
    config.outpost.biofilter.initial_buffer = 0.0;
    config
}

#[test]
fn restore_continues_mid_filing_and_mid_treatment_exactly() {
    let script = |_: &mut Sim| Script::from([(13, vec![(0, Action::Quarantine { target: 1 })])]);
    for n in [14, 25] {
        let mut probe = Sim::new(restore_config());
        let actions = script(&mut probe);
        probe.run(&actions, n);
        assert!(matches!(
            state(&mut probe, 1).0,
            CorruptionState::Blending { .. }
        ));
        let program = probe.world().resource::<CorruptionProgram>();
        assert_eq!(program.filings.contains_key(&0), n == 14);
        assert_eq!(program.quarantines.contains_key(&1), n == 25);
        check_restore(restore_config(), n, 40, script);
    }
}
