//! Scenario goal semantics: ending on success, goals about events that never
//! happened, per-leviathan repel timing and several throughput goals.

use super::*;
use thaw_sim::config::StructureType;
use thaw_sim::ecs::resources::{
    CorruptionOnset, CorruptionTracker, LeviathanRepel, LeviathanRepelTracker, MinRateRun,
    ThroughputTracker,
};

/// The alternate-goals episode with `criteria` as its goals.
fn scenario(
    criteria: Vec<ScenarioCriterion>,
    max_ticks: u64,
    end_on_success: bool,
) -> EpisodeConfig {
    let mut config = load_config("alternate_scenario_goals_dev");
    config.max_ticks = Some(max_ticks);
    let GameMode::Scenario(scenario) = &mut config.game_mode else {
        panic!("example episode must be a scenario");
    };
    scenario.success_criteria = criteria;
    scenario.end_on_success = end_on_success;
    config
}

fn deliver_fuel_rod() -> ScenarioCriterion {
    ScenarioCriterion::DeliverItemQuantity {
        item: ItemType::FuelRod,
        quantity: 1,
    }
}

fn give_fuel_rod(sim: &mut Sim) {
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &mut Inventory)>();
    let (_, mut inventory) = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap();
    inventory.slots[0] = Some(InventorySlot {
        item_type: ItemType::FuelRod,
        quantity: 1,
        quality: 1.0,
    });
}

/// The outcome, the tick it was scored at and whether each goal was met.
fn outcome(sim: &mut Sim) -> Option<(String, u64, Vec<bool>)> {
    let score = &sim
        .world()
        .get_resource::<thaw_sim::scoring::EpisodeOutcome>()?
        .score;
    let met = score.scenario_results.as_ref().unwrap();
    Some((
        score.outcome.clone(),
        score.survival_ticks,
        met.iter().map(|result| result.met).collect(),
    ))
}

fn deposit_at(tick: u64) -> Script {
    Script::from([(tick, vec![(0, Action::Deposit { target: 0, slot: 0 })])])
}

#[test]
fn end_on_success_ends_the_episode_at_the_tick_the_goal_is_met() {
    let mut sim = Sim::new(scenario(vec![deliver_fuel_rod()], 20, true));
    give_fuel_rod(&mut sim);
    sim.run(&deposit_at(3), 2);
    assert_eq!(outcome(&mut sim), None);
    sim.run(&deposit_at(3), 3);
    assert_eq!(outcome(&mut sim), Some(("win".to_string(), 3, vec![true])));
    assert!(!sim.world().resource::<EpisodeRunning>().0);

    // Without the flag the same delivery is judged at max_ticks, as before.
    let mut waits = Sim::new(scenario(vec![deliver_fuel_rod()], 20, false));
    give_fuel_rod(&mut waits);
    waits.run(&deposit_at(3), 19);
    assert_eq!(outcome(&mut waits), None);
    waits.run(&Script::new(), 20);
    assert_eq!(
        outcome(&mut waits),
        Some(("win".to_string(), 20, vec![true]))
    );

    // An unmet goal never ends the episode early; the deadline scores it.
    let mut unmet = Sim::new(scenario(vec![deliver_fuel_rod()], 5, true));
    unmet.run(&Script::new(), 4);
    assert_eq!(outcome(&mut unmet), None);
    unmet.run(&Script::new(), 5);
    assert_eq!(
        outcome(&mut unmet),
        Some(("partial".to_string(), 5, vec![false]))
    );
}

#[test]
fn end_on_success_waits_until_every_goal_is_decided() {
    // survive_ticks is decided at its tick, not before.
    let goals = vec![
        deliver_fuel_rod(),
        ScenarioCriterion::SurviveTicks { ticks: 6 },
    ];
    let mut sim = Sim::new(scenario(goals, 20, true));
    give_fuel_rod(&mut sim);
    sim.run(&deposit_at(1), 5);
    assert_eq!(outcome(&mut sim), None);
    sim.run(&Script::new(), 6);
    assert_eq!(
        outcome(&mut sim),
        Some(("win".to_string(), 6, vec![true, true]))
    );

    // A group met only through a goal about the state at the deadline is
    // not decided: pollution can still rise. A delivery decides it.
    let mut config = load_config("pollution_cleanup_goal_dev");
    config.max_ticks = Some(8);
    let GameMode::Scenario(scenario) = &mut config.game_mode else {
        panic!("example episode must be a scenario");
    };
    scenario.success_criteria = vec![ScenarioCriterion::AnyOf {
        criteria: vec![
            ScenarioCriterion::CleanZonePollution {
                zone_id: 0,
                max_level: 1.0,
            },
            deliver_fuel_rod(),
        ],
    }];
    scenario.end_on_success = true;
    let mut held = Sim::new(config.clone());
    let trace = held.run(&Script::new(), 7);
    assert_eq!(outcome(&mut held), None);
    // Progress is reported for a goal inside the group.
    let observation: Observation = rmp_serde::from_slice(&trace[0].2[0][12..]).unwrap();
    assert_eq!(observation.scenario_pollution_progress.unwrap().len(), 1);
    held.run(&Script::new(), 8);
    assert_eq!(outcome(&mut held), Some(("win".to_string(), 8, vec![true])));

    let mut delivered = Sim::new(config);
    give_fuel_rod(&mut delivered);
    delivered.run(&deposit_at(2), 2);
    assert_eq!(
        outcome(&mut delivered),
        Some(("win".to_string(), 2, vec![true]))
    );
}

#[test]
fn any_of_evaluates_every_goal_kind() {
    // The group passes through an alternative that used to be refused.
    let group = |max_ticks| ScenarioCriterion::AnyOf {
        criteria: vec![
            ScenarioCriterion::RepelLeviathan { max_ticks },
            ScenarioCriterion::MaintainStructureHealth {
                structure: StructureType::CommRelay,
                zone_id: 1,
                min_health_fraction: 0.5,
            },
        ],
    };
    let mut sim = Sim::new(scenario(vec![group(50)], 3, false));
    {
        let mut tracker = sim.world().resource_mut::<LeviathanRepelTracker>();
        tracker.record_spawn(4, 0);
        tracker.record_repel(4, 1);
    }
    sim.run(&Script::new(), 3);
    assert_eq!(outcome(&mut sim), Some(("win".to_string(), 3, vec![true])));

    let mut neither = Sim::new(scenario(vec![group(50)], 3, false));
    neither.run(&Script::new(), 3);
    assert_eq!(
        outcome(&mut neither),
        Some(("partial".to_string(), 3, vec![false]))
    );
}

#[test]
fn a_goal_about_an_event_that_never_happened_is_not_met() {
    let goals = vec![
        ScenarioCriterion::DetectCorruption {
            max_latency_ticks: 2,
        },
        ScenarioCriterion::RecoverFromPlague {
            resource_type: "cryo_crystal".to_string(),
            recovery_ticks: 10,
        },
    ];
    let mut quiet = Sim::new(scenario(goals.clone(), 4, false));
    quiet.run(&Script::new(), 4);
    assert_eq!(
        outcome(&mut quiet),
        Some(("partial".to_string(), 4, vec![false, false]))
    );

    // With an onset the corruption goal is met once the latency budget has
    // passed, and not before.
    let with_onset = |max_ticks, end_on_success| {
        let mut sim = Sim::new(scenario(goals[..1].to_vec(), max_ticks, end_on_success));
        sim.world()
            .resource_mut::<CorruptionTracker>()
            .onsets
            .push(CorruptionOnset {
                agent_id: 0,
                onset_tick: 1,
                detection_tick: None,
            });
        sim
    };
    let mut short = with_onset(2, false);
    short.run(&Script::new(), 2);
    assert_eq!(
        outcome(&mut short),
        Some(("partial".to_string(), 2, vec![false]))
    );

    // The goal measures no detection, only time since a hidden onset, so it
    // never ends the episode early: an idle team would win and learn of the
    // onset. It is judged at the deadline.
    let mut onset = with_onset(6, true);
    onset.run(&Script::new(), 5);
    assert_eq!(outcome(&mut onset), None);
    onset.run(&Script::new(), 6);
    assert_eq!(
        outcome(&mut onset),
        Some(("win".to_string(), 6, vec![true]))
    );
}

/// The alternate-goals episode with a cryo crystal plague at tick 20 and the
/// goal of recovering from it within 60 ticks, ending on success.
fn plague_recovery_sim() -> Sim {
    use thaw_sim::config::{DisasterEffect, DisasterSchedule, DisasterTrigger};
    let mut config = scenario(
        vec![ScenarioCriterion::RecoverFromPlague {
            resource_type: "cryo_crystal".to_string(),
            recovery_ticks: 60,
        }],
        100,
        true,
    );
    config.disasters = vec![DisasterSchedule {
        id: 7,
        trigger: DisasterTrigger::AtTick { tick: 20 },
        effect: DisasterEffect::Plague {
            resource_type: "cryo_crystal".to_string(),
            zones: vec![0],
            convert_to_xenoflora: false,
        },
        enabled: true,
    }];
    let mut sim = Sim::new(config);
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &mut Inventory)>();
    let (_, mut inventory) = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap();
    for slot in inventory.slots.iter_mut().take(2) {
        *slot = Some(InventorySlot {
            item_type: ItemType::FuelRod,
            quantity: 1,
            quality: 1.0,
        });
    }
    sim
}

#[test]
fn a_plague_is_recovered_from_only_by_deliveries_made_after_it() {
    // One delivery before the plague and none after: the rate before the
    // plague is still inside the 60-tick window when it fires, which is not
    // a recovery. The episode runs to its deadline unmet.
    let mut idle = plague_recovery_sim();
    idle.run(&deposit_at(3), 99);
    assert_eq!(outcome(&mut idle), None);
    idle.run(&Script::new(), 100);
    assert_eq!(
        outcome(&mut idle),
        Some(("partial".to_string(), 100, vec![false]))
    );

    // A delivery after the plague restores the rate. It is read at tick 80,
    // the first tick whose window lies after the plague, and the end check
    // of the next tick sees it.
    let mut script = deposit_at(3);
    script.insert(30, vec![(0, Action::Deposit { target: 0, slot: 1 })]);
    let mut recovered = plague_recovery_sim();
    recovered.run(&script, 80);
    assert_eq!(outcome(&mut recovered), None);
    let snapshot = save_world(recovered.world()).unwrap();
    recovered.run(&script, 81);
    assert_eq!(
        outcome(&mut recovered),
        Some(("win".to_string(), 81, vec![true]))
    );

    // The measurement round-trips through a snapshot.
    let mut restored = plague_recovery_sim();
    load_world(restored.world(), &snapshot).unwrap();
    restored.run(&Script::new(), 81);
    assert_eq!(
        outcome(&mut restored),
        Some(("win".to_string(), 81, vec![true]))
    );
}

/// latstress_1x as a repel mission: a leviathan in the outpost zone from
/// tick 5 and a second in zone 3 from tick 40, both there to stay.
fn two_leviathan_config(max_ticks: u64) -> EpisodeConfig {
    use thaw_sim::config::{FaunaKind, FaunaScheduleEntry, ScenarioConfig};
    let mut config = load_config("latstress_1x");
    config.fauna.natural_spawns = false;
    config.fauna.schedule = [(0, 5), (3, 40)]
        .map(|(zone, at_tick)| FaunaScheduleEntry {
            kind: FaunaKind::Leviathan,
            zone,
            at_tick,
            departure_ticks: Some(400),
            species_id: None,
        })
        .to_vec();
    config.fauna.repel_threshold = 2;
    config.params.repel_duration = 3;
    config.max_ticks = Some(70);
    config.game_mode = GameMode::Scenario(ScenarioConfig {
        success_criteria: vec![ScenarioCriterion::RepelLeviathan { max_ticks }],
        end_on_success: false,
    });
    config
}

#[test]
fn the_fauna_systems_pair_each_repel_with_its_own_leviathan() {
    // Both scientists repel the outpost leviathan from tick 50, after the
    // second leviathan has spawned in zone 3.
    let script = Script::from([(
        50,
        vec![
            (0, Action::Repel { zone: 0 }),
            (1, Action::Repel { zone: 0 }),
        ],
    )]);
    let mut sim = Sim::new(two_leviathan_config(30));
    sim.run(&script, 45);
    let mut snapshot = save_world(sim.world()).unwrap();
    sim.run(&script, 70);
    let tracker = sim.world().resource::<LeviathanRepelTracker>().clone();
    let [repel] = tracker.repels[..] else {
        panic!("one leviathan repelled, got {:?}", tracker.repels);
    };
    assert_eq!(repel.spawn_tick, 5);
    assert!((50..60).contains(&repel.repel_tick), "{repel:?}");
    // The zone 3 leviathan is still there, recorded under its own id.
    assert_eq!(
        tracker.spawn_ticks.values().copied().collect::<Vec<_>>(),
        [40]
    );
    assert!(!tracker.spawn_ticks.contains_key(&repel.fauna_id));
    // Measured from the latest spawn the repel would have taken under 20
    // ticks and met the goal.
    assert_eq!(
        outcome(&mut sim),
        Some(("partial".to_string(), 70, vec![false]))
    );

    let mut in_time = Sim::new(two_leviathan_config(60));
    in_time.run(&script, 70);
    assert_eq!(
        outcome(&mut in_time),
        Some(("win".to_string(), 70, vec![true]))
    );

    // A snapshot from before spawns were tracked one by one holds only the
    // latest spawn tick. A leviathan it cannot place is measured from the
    // start of the episode, never from another leviathan's spawn.
    let saved = &mut snapshot.resources.leviathan_repel_tracker;
    assert_eq!(saved.spawn_tick, Some(40));
    saved.spawn_ticks.clear();
    let mut old = Sim::new(two_leviathan_config(30));
    load_world(old.world(), &snapshot).unwrap();
    old.run(&script, 70);
    let [repel] = old.world().resource::<LeviathanRepelTracker>().repels[..] else {
        panic!("one leviathan repelled");
    };
    assert_eq!(repel.spawn_tick, 0);
    assert_eq!(
        outcome(&mut old),
        Some(("partial".to_string(), 70, vec![false]))
    );
}

#[test]
fn a_restored_tracker_keeps_the_repel_an_older_snapshot_recorded() {
    let config = scenario(
        vec![ScenarioCriterion::RepelLeviathan { max_ticks: 100 }],
        3,
        false,
    );
    // An older snapshot: latest spawn 100, latest repel 150, no pairs.
    let older = |spawn_tick, repel_tick| {
        let mut sim = Sim::new(config.clone());
        *sim.world().resource_mut::<LeviathanRepelTracker>() = LeviathanRepelTracker {
            repelled: true,
            repel_tick: Some(repel_tick),
            spawn_tick: Some(spawn_tick),
            ..Default::default()
        };
        let snapshot = save_world(sim.world()).unwrap();
        let mut restored = Sim::new(config.clone());
        load_world(restored.world(), &snapshot).unwrap();
        restored
    };

    // The pair survives a later repel of a leviathan with no known spawn.
    let mut kept = older(100, 150);
    kept.world()
        .resource_mut::<LeviathanRepelTracker>()
        .record_repel(9, 900);
    kept.run(&Script::new(), 3);
    assert_eq!(outcome(&mut kept), Some(("win".to_string(), 3, vec![true])));

    // A spawn after the last repel describes another leviathan: no pair.
    let mut unpaired = older(500, 150);
    assert!(
        unpaired
            .world()
            .resource::<LeviathanRepelTracker>()
            .repels
            .is_empty()
    );
    unpaired.run(&Script::new(), 3);
    assert_eq!(
        outcome(&mut unpaired),
        Some(("partial".to_string(), 3, vec![false]))
    );
}

#[test]
fn a_repel_is_measured_from_its_own_leviathans_spawn() {
    let config = scenario(
        vec![ScenarioCriterion::RepelLeviathan { max_ticks: 100 }],
        3,
        false,
    );

    // A slow repel followed by a second spawn: the second spawn must not
    // shorten the first leviathan's repel.
    let mut slow = Sim::new(config.clone());
    {
        let mut tracker = slow.world().resource_mut::<LeviathanRepelTracker>();
        tracker.record_spawn(7, 0);
        tracker.record_repel(7, 400);
        tracker.record_spawn(8, 500);
        assert_eq!(tracker.spawn_ticks, BTreeMap::from([(8, 500)]));
    }
    let snapshot = save_world(slow.world()).unwrap();
    slow.run(&Script::new(), 3);
    assert_eq!(
        outcome(&mut slow),
        Some(("partial".to_string(), 3, vec![false]))
    );

    // The tracker round-trips, and the second leviathan repelled in time
    // meets the goal from its own spawn.
    let mut fast = Sim::new(config.clone());
    load_world(fast.world(), &snapshot).unwrap();
    {
        let mut tracker = fast.world().resource_mut::<LeviathanRepelTracker>();
        assert_eq!(tracker.spawn_ticks, BTreeMap::from([(8, 500)]));
        tracker.record_repel(8, 560);
        assert_eq!(
            tracker.repels,
            vec![
                LeviathanRepel {
                    fauna_id: 7,
                    spawn_tick: 0,
                    repel_tick: 400
                },
                LeviathanRepel {
                    fauna_id: 8,
                    spawn_tick: 500,
                    repel_tick: 560
                },
            ]
        );
        assert!(tracker.spawn_ticks.is_empty());
    }
    fast.run(&Script::new(), 3);
    assert_eq!(outcome(&mut fast), Some(("win".to_string(), 3, vec![true])));

    // A quick repel still counts after a later leviathan arrives and stays.
    let mut early = Sim::new(config);
    {
        let mut tracker = early.world().resource_mut::<LeviathanRepelTracker>();
        tracker.record_spawn(7, 0);
        tracker.record_repel(7, 40);
        tracker.record_spawn(8, 500);
    }
    early.run(&Script::new(), 3);
    assert_eq!(
        outcome(&mut early),
        Some(("win".to_string(), 3, vec![true]))
    );
}

#[test]
fn every_maintain_throughput_goal_keeps_its_own_run() {
    let goals = vec![
        ScenarioCriterion::MaintainThroughput {
            min_rate: 0.0,
            for_ticks: 3,
        },
        ScenarioCriterion::MaintainThroughput {
            min_rate: 1000.0,
            for_ticks: 3,
        },
    ];
    let config = scenario(goals.clone(), 5, false);
    let mut sim = Sim::new(config.clone());
    sim.run(&Script::new(), 2);
    let snapshot = save_world(sim.world()).unwrap();
    sim.run(&Script::new(), 5);
    assert_eq!(
        outcome(&mut sim),
        Some(("partial".to_string(), 5, vec![true, false]))
    );
    let tracker = sim.world().resource::<ThroughputTracker>();
    assert_eq!(tracker.peak_consecutive_above_min_rate, 5);
    assert_eq!(tracker.more_min_rate_runs, vec![MinRateRun::default()]);

    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    restored.run(&Script::new(), 5);
    assert_eq!(
        outcome(&mut restored),
        Some(("partial".to_string(), 5, vec![true, false]))
    );

    // Alone, the first goal ends the episode once its window is complete.
    // The tracker counts a tick after that tick's end check has run, so the
    // third tick of the window is seen at tick 4.
    let mut first_only = Sim::new(scenario(goals[..1].to_vec(), 5, true));
    first_only.run(&Script::new(), 5);
    assert_eq!(
        outcome(&mut first_only),
        Some(("win".to_string(), 4, vec![true]))
    );
}
