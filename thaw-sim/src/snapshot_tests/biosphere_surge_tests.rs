//! `biosphere_surge` on the real schedule: activity stays raised for the whole
//! surge, the systems that read it see it, and it ends cleanly (issue #982).

use super::*;
use thaw_sim::config::{DisasterEffect, DisasterSchedule, DisasterTrigger};

/// Zones 0 and 3 sit at thaw 0.5 with no thaw front, so their activity
/// without a surge is this constant.
const RESTING: f32 = (0.5 - 0.3) * 0.1;

fn event(id: u32, tick: u64, effect: DisasterEffect) -> DisasterSchedule {
    DisasterSchedule {
        id,
        trigger: DisasterTrigger::AtTick { tick },
        effect,
        enabled: true,
    }
}

fn surge(id: u32, tick: u64, zones: &[u32], boost: f32, duration: Option<u64>) -> DisasterSchedule {
    event(
        id,
        tick,
        DisasterEffect::BiosphereSurge {
            zones: zones.to_vec(),
            activity_boost: boost,
            permanent: duration.is_none(),
            duration_ticks: duration,
        },
    )
}

/// level0_1x with zones 0 and 3 half thawed and the given events.
fn surge_config(disasters: Vec<DisasterSchedule>) -> EpisodeConfig {
    let mut config = load_config("level0_1x");
    for zone in &mut config.map.zones {
        if [0, 3].contains(&zone.zone_id) {
            zone.initial_terrain = "thawing".to_string();
            zone.initial_thaw_level = 0.5;
        }
    }
    config.disasters = disasters;
    config
}

/// Activity and radio interference of one zone.
fn zone_state(sim: &mut Sim, zone: u32) -> (f32, f32) {
    let world = sim.world();
    let mut zones = world.query::<(&ZoneId, &BiosphereActivity, &CommInterference)>();
    zones
        .iter(world)
        .find(|(id, ..)| id.0 == zone)
        .map(|(_, activity, interference)| (activity.level, interference.factor))
        .expect("zone exists")
}

/// Zone 0's activity after each tick up to `until`, indexed by tick.
fn activity_by_tick(sim: &mut Sim, until: u64) -> Vec<f32> {
    let mut levels = vec![f32::NAN];
    while sim.tick_now() < until {
        sim.tick(&[]);
        levels.push(zone_state(sim, 0).0);
    }
    levels
}

fn assert_close(actual: f32, expected: f32, what: &str) {
    assert!(
        (actual - expected).abs() < 1e-6,
        "{what}: {actual}, expected {expected}"
    );
}

/// Put scientist 1 in zone 3, 95 units from the station.
fn move_second_scientist(sim: &mut Sim) {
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
    zone.0 = ZoneId(3);
    *location = AgentLocation::InZone(ZoneId(3));
}

fn exposure(sim: &mut Sim, agent: u32) -> f32 {
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &BiosphereExposure)>();
    agents
        .iter(world)
        .find(|(id, _)| id.0 == agent)
        .map(|(_, exposure)| exposure.level)
        .expect("agent exists")
}

#[test]
fn a_temporary_surge_raises_activity_and_interference_until_it_ends() {
    let mut sim = Sim::new(surge_config(vec![surge(1, 5, &[0], 0.5, Some(10))]));
    for tick in 1..=20 {
        sim.tick(&[]);
        let (activity, interference) = zone_state(&mut sim, 0);
        let expected = if (5..15).contains(&tick) {
            RESTING + 0.5
        } else {
            RESTING
        };
        assert_close(activity, expected, &format!("activity at tick {tick}"));
        // The event fires after the radio factor is set, so interference
        // follows from the next tick.
        if tick != 5 {
            assert_close(
                interference,
                expected * 0.8,
                &format!("interference at tick {tick}"),
            );
        }
        assert_close(zone_state(&mut sim, 3).0, RESTING, "an unlisted zone");
    }
}

#[test]
fn overlapping_surges_add_clamp_and_end_separately() {
    let mut sim = Sim::new(surge_config(vec![
        surge(1, 3, &[0], 0.3, Some(9)),
        surge(2, 6, &[0], 0.4, Some(12)),
        surge(3, 8, &[0], 0.9, Some(2)),
    ]));
    let levels = activity_by_tick(&mut sim, 20);
    for (tick, level) in levels.iter().enumerate().skip(1) {
        let expected = match tick {
            3..=5 => RESTING + 0.3,
            6..=7 => RESTING + 0.7,
            8..=9 => 1.0,
            10..=11 => RESTING + 0.7,
            12..=17 => RESTING + 0.4,
            _ => RESTING,
        };
        assert_close(*level, expected, &format!("activity at tick {tick}"));
    }
}

#[test]
fn a_permanent_surge_outlasts_a_temporary_one() {
    let mut sim = Sim::new(surge_config(vec![
        surge(1, 3, &[0], 0.25, None),
        surge(2, 5, &[0], 0.5, Some(4)),
    ]));
    let levels = activity_by_tick(&mut sim, 700);
    for (tick, level) in levels.iter().enumerate().skip(1) {
        let expected = match tick {
            1..=2 => RESTING,
            5..=8 => RESTING + 0.75,
            _ => RESTING + 0.25,
        };
        assert_close(*level, expected, &format!("activity at tick {tick}"));
    }
}

/// A `thaw_surge` recomputes activity from the new thaw level when it fires.
#[test]
fn a_thaw_surge_keeps_an_active_biosphere_surge() {
    let mut sim = Sim::new(surge_config(vec![
        surge(1, 3, &[0], 0.25, Some(6)),
        event(
            2,
            5,
            DisasterEffect::ThawSurge {
                zones: vec![0],
                amount: 0.1,
            },
        ),
    ]));
    let levels = activity_by_tick(&mut sim, 12);
    let thawed = RESTING + 0.01;
    assert_close(levels[4], RESTING + 0.25, "before the thaw surge");
    assert_close(levels[5], thawed + 0.25, "on the thaw surge's tick");
    assert_close(levels[8], thawed + 0.25, "last surged tick");
    assert_close(levels[9], thawed, "after the biosphere surge");
}

#[test]
fn a_surge_lets_fauna_spawn_only_while_it_lasts() {
    let spawned = |disasters| {
        let mut config = surge_config(disasters);
        config.fauna.leviathan_biosphere_threshold = 0.4;
        config.fauna.leviathan_spawn_chance_per_tick = 1.0;
        let mut sim = Sim::new(config);
        let mut first = None;
        for tick in 1..=12u64 {
            sim.tick(&[]);
            let world = sim.world();
            let mut fauna = world.query::<&FaunaId>();
            if first.is_none() && fauna.iter(world).next().is_some() {
                first = Some(tick);
            }
        }
        first
    };
    assert_eq!(spawned(vec![]), None);
    assert_eq!(spawned(vec![surge(1, 5, &[0], 0.5, Some(5))]), Some(6));
}

#[test]
fn a_surge_exposes_scientists_until_it_ends() {
    let mut config = surge_config(vec![surge(1, 5, &[3], 0.5, Some(10))]);
    config.corruption.base_rate = 0.01;
    config.corruption.exposure_threshold = 0.3;
    config.corruption.decay_rate = 0.001;
    let mut sim = Sim::new(config);
    move_second_scientist(&mut sim);
    let mut levels = vec![0.0];
    for _ in 1..=20 {
        sim.tick(&[]);
        levels.push(exposure(&mut sim, 1));
    }
    let gain = (RESTING + 0.5) * 0.01;
    assert_eq!(levels[5], 0.0, "exposure is read before the event fires");
    assert_close(levels[14], 9.0 * gain, "exposure on the last surged tick");
    assert_close(levels[15], 9.0 * gain - 0.001, "exposure decays afterward");
    assert_eq!(exposure(&mut sim, 0), 0.0, "the station was not surged");
}

#[test]
fn a_surge_shortens_radio_range_until_it_ends() {
    let mut config = surge_config(vec![surge(1, 5, &[0], 0.5, Some(10))]);
    config.params.comm_base_range = 100.0;
    let mut sim = Sim::new(config);
    sim.world().resource_mut::<ZmqSockets>().use_json = true;
    move_second_scientist(&mut sim);
    let mut reachable = Vec::new();
    for tick in 1..=20u64 {
        let messages = sim.tick(&[]);
        let message = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let observation: Observation = serde_json::from_slice(&message[12..]).unwrap();
        if observation
            .available_actions
            .can_send_message
            .is_some_and(|offer| offer.agents_in_comm_range.contains(&1))
        {
            reachable.push(tick);
        }
    }
    assert_eq!(reachable, (1..=5).chain(15..=20).collect::<Vec<_>>());
}

#[test]
fn surges_restore_while_active() {
    let config = surge_config(vec![
        surge(1, 3, &[0], 0.25, None),
        surge(2, 5, &[0, 3], 0.5, Some(10)),
    ]);
    check_restore(config.clone(), 8, 14, |_| Script::new());

    let mut sim = Sim::new(config.clone());
    sim.run(&Script::new(), 8);
    let saved = save_world(sim.world()).unwrap();
    let mut restored = Sim::new(config);
    load_world(restored.world(), &saved).unwrap();
    let levels = activity_by_tick(&mut restored, 16);
    assert_close(levels[1], RESTING + 0.75, "tick 9, both surges");
    assert_close(levels[6], RESTING + 0.75, "tick 14, both surges");
    assert_close(levels[7], RESTING + 0.25, "tick 15, the permanent surge");
}

/// Snapshots of episodes without a permanent surge keep their bytes.
#[test]
fn the_permanent_boost_is_saved_only_when_there_is_one() {
    let saved_with = |duration| {
        let mut sim = Sim::new(surge_config(vec![surge(1, 2, &[0], 0.25, duration)]));
        sim.run(&Script::new(), 3);
        let snapshot = save_world(sim.world()).unwrap();
        let tracker = serde_json::to_value(&snapshot.resources.disaster_tracker).unwrap();
        tracker.get("permanent_biosphere_boost").cloned()
    };
    assert_eq!(saved_with(Some(10)), None);
    assert_eq!(saved_with(None), Some(serde_json::json!({ "0": 0.25 })));
}
