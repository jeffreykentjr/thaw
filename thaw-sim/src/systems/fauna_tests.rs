//! Tests of the fauna and repel paths (P3 WP1, `docs/reboot/p3_design.md`
//! section 4). Each test drives the systems it names on a hand-built world.

use bevy_ecs::prelude::*;

use super::simulation::apply_repel;
use crate::config::loader::load_episode_config;
use crate::config::{EpisodeConfig, Position2D};
use crate::ecs::components::{
    Action, ActionBuffer, ActionOutcome, ActionResult, AgentId, AgentLocation, CurrentZone, Energy,
    Exhausted, FaunaId, FaunaType, ForagerFedTicks, InterruptedPrior, OngoingAction,
    RepelAccumulator, RouteId, ZoneId,
};
use crate::ecs::resources::{EpisodeConfigRes, GameParamsRes, LeviathanRepelTracker, SimClock};

fn load_config(name: &str) -> EpisodeConfig {
    let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../episodes")
        .join(format!("{name}.toml"));
    load_episode_config(&path).expect("episode config loads")
}

// -- The repel path --

const LEV_ZONE: u32 = 3;
const DURATION: u32 = 30;
const WINDOW: u64 = 120;

struct RepelWorld {
    world: World,
    schedule: Schedule,
}

impl RepelWorld {
    /// A world with `apply_repel` only, the Tight economy's repel
    /// parameters (duration 30, window 120, threshold 3, cost 0.025 a tick)
    /// and one leviathan in zone 3.
    fn new() -> (RepelWorld, Entity) {
        let config = load_config("econ_m133_b50_1x");
        assert_eq!(config.params.repel_duration, DURATION);
        assert_eq!(config.fauna.repel_window, WINDOW);
        assert_eq!(config.fauna.repel_threshold, 3);
        let mut world = World::new();
        world.insert_resource(GameParamsRes(config.params.clone()));
        world.insert_resource(EpisodeConfigRes(config));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(LeviathanRepelTracker::default());
        world.insert_resource(crate::ecs::resources::EventLog::default());
        let mut schedule = Schedule::default();
        schedule.add_systems(apply_repel);
        let mut repel = RepelWorld { world, schedule };
        let leviathan = repel.spawn_leviathan(LEV_ZONE);
        (repel, leviathan)
    }

    fn spawn_leviathan(&mut self, zone: u32) -> Entity {
        self.world
            .spawn((
                FaunaId(900 + zone),
                CurrentZone(ZoneId(zone)),
                FaunaType::Leviathan,
                RepelAccumulator {
                    contributors: Vec::new(),
                    threshold: 3,
                    window: WINDOW,
                },
            ))
            .id()
    }

    fn spawn_scientist(&mut self, id: u32, energy: f32) -> Entity {
        self.world
            .spawn((
                AgentId(id),
                CurrentZone(ZoneId(LEV_ZONE)),
                AgentLocation::InZone(ZoneId(LEV_ZONE)),
                Energy {
                    current: energy,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                Exhausted(false),
                ActionBuffer(Action::Noop),
                ActionOutcome::default(),
                InterruptedPrior::default(),
            ))
            .id()
    }

    fn tick(&self) -> u64 {
        self.world.resource::<SimClock>().tick
    }

    fn set_tick(&mut self, tick: u64) {
        self.world.resource_mut::<SimClock>().tick = tick;
    }

    /// Advance the clock one tick and run `apply_repel`.
    fn step(&mut self) {
        self.world.resource_mut::<SimClock>().tick += 1;
        self.schedule.run(&mut self.world);
        self.world.flush();
    }

    fn order(&mut self, agent: Entity, action: Action) {
        self.world.get_mut::<ActionBuffer>(agent).unwrap().0 = action;
    }

    fn outcome(&self, agent: Entity) -> ActionOutcome {
        self.world.get::<ActionOutcome>(agent).unwrap().clone()
    }

    /// Order `agent` to repel so that the repel completes on `tick`, run
    /// to that tick, then clear the order so it does not start again.
    fn complete_repel_at(&mut self, agent: Entity, tick: u64) -> ActionOutcome {
        let start = tick - u64::from(DURATION);
        assert!(start > self.tick(), "ticks must move forward");
        self.set_tick(start - 1);
        self.order(agent, Action::Repel { zone: LEV_ZONE });
        for _ in 0..=DURATION {
            self.step();
        }
        assert_eq!(self.tick(), tick);
        let outcome = self.outcome(agent);
        self.order(agent, Action::Noop);
        outcome
    }

    fn leviathan_alive(&self, leviathan: Entity) -> bool {
        self.world.get_entity(leviathan).is_ok()
    }

    fn contributors(&self, leviathan: Entity) -> Vec<(u32, u64)> {
        self.world
            .get::<RepelAccumulator>(leviathan)
            .map(|a| a.contributors.iter().map(|(id, t)| (id.0, *t)).collect())
            .unwrap_or_default()
    }
}

fn is(result: &ActionResult, expected: &str) -> bool {
    result.as_str() == expected
}

/// Three distinct completions inside the window repel the leviathan: it
/// despawns, the tracker records the tick, and the third scientist is told.
#[test]
fn three_completions_inside_the_window_repel() {
    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 100.0);
    let b = w.spawn_scientist(1, 100.0);
    let c = w.spawn_scientist(2, 100.0);
    let first = w.complete_repel_at(a, 1000);
    assert!(is(&first.result, "success"));
    assert_eq!(first.detail.as_deref(), Some("repel contribution added"));
    w.complete_repel_at(b, 1050);
    assert!(w.leviathan_alive(leviathan));
    let last = w.complete_repel_at(c, 1100);
    assert!(is(&last.result, "success"));
    assert_eq!(last.detail.as_deref(), Some("leviathan repelled"));
    assert!(!w.leviathan_alive(leviathan));
    let tracker = w.world.resource::<LeviathanRepelTracker>();
    assert!(tracker.repelled);
    assert_eq!(tracker.repel_tick, Some(1100));
}

/// Two completions are not enough.
#[test]
fn two_completions_do_not_repel() {
    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 100.0);
    let b = w.spawn_scientist(1, 100.0);
    w.complete_repel_at(a, 1000);
    let second = w.complete_repel_at(b, 1040);
    assert_eq!(second.detail.as_deref(), Some("repel contribution added"));
    assert!(w.leviathan_alive(leviathan));
    assert_eq!(w.contributors(leviathan), vec![(0, 1000), (1, 1040)]);
    assert!(!w.world.resource::<LeviathanRepelTracker>().repelled);
}

/// The window is strict: a completion `WINDOW` ticks after the first is
/// outside it, one tick earlier is inside.
#[test]
fn a_completion_one_tick_outside_the_window_does_not_count() {
    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 100.0);
    let b = w.spawn_scientist(1, 100.0);
    let c = w.spawn_scientist(2, 100.0);
    w.complete_repel_at(a, 1000);
    w.complete_repel_at(b, 1050);
    w.complete_repel_at(c, 1000 + WINDOW);
    assert!(w.leviathan_alive(leviathan));
    assert_eq!(w.contributors(leviathan), vec![(1, 1050), (2, 1120)]);

    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 100.0);
    let b = w.spawn_scientist(1, 100.0);
    let c = w.spawn_scientist(2, 100.0);
    w.complete_repel_at(a, 1000);
    w.complete_repel_at(b, 1050);
    w.complete_repel_at(c, 1000 + WINDOW - 1);
    assert!(!w.leviathan_alive(leviathan));
}

/// A scientist that leaves (any other order replaces the repel) is
/// interrupted and leaves no entry.
#[test]
fn leaving_mid_repel_interrupts_and_adds_no_entry() {
    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 100.0);
    w.order(a, Action::Repel { zone: LEV_ZONE });
    for _ in 0..10 {
        w.step();
    }
    assert!(w.world.get::<OngoingAction>(a).is_some());
    w.order(
        a,
        Action::Move {
            target: Position2D { x: 0.0, y: 0.0 },
        },
    );
    w.step();
    let outcome = w.outcome(a);
    assert!(is(&outcome.result, "interrupted"));
    assert_eq!(outcome.detail.as_deref(), Some("action changed"));
    assert!(w.world.get::<OngoingAction>(a).is_none());
    for _ in 0..(DURATION + 5) {
        w.step();
    }
    assert!(w.contributors(leviathan).is_empty());
}

/// Failed starts: an exhausted scientist, a zone with no leviathan and a
/// scientist on a route out of the zone. Each consumes the command.
#[test]
fn failed_repel_starts_consume_the_command() {
    let (mut w, _leviathan) = RepelWorld::new();
    let tired = w.spawn_scientist(0, 100.0);
    w.world.get_mut::<Exhausted>(tired).unwrap().0 = true;
    w.order(tired, Action::Repel { zone: LEV_ZONE });
    w.step();
    let outcome = w.outcome(tired);
    assert!(is(&outcome.result, "exhausted"));
    assert!(matches!(
        w.world.get::<ActionBuffer>(tired).unwrap().0,
        Action::Noop
    ));

    let elsewhere = w.spawn_scientist(1, 100.0);
    w.world.get_mut::<CurrentZone>(elsewhere).unwrap().0 = ZoneId(1);
    *w.world.get_mut::<AgentLocation>(elsewhere).unwrap() = AgentLocation::InZone(ZoneId(1));
    w.order(elsewhere, Action::Repel { zone: 1 });
    w.step();
    let outcome = w.outcome(elsewhere);
    assert!(is(&outcome.result, "failed_precondition"));
    assert_eq!(outcome.detail.as_deref(), Some("no leviathan in zone"));
    assert!(matches!(
        w.world.get::<ActionBuffer>(elsewhere).unwrap().0,
        Action::Noop
    ));

    let leaving = w.spawn_scientist(2, 100.0);
    *w.world.get_mut::<AgentLocation>(leaving).unwrap() = AgentLocation::OnRoute {
        route: RouteId(4),
        from_zone: ZoneId(LEV_ZONE),
        to_zone: ZoneId(0),
        progress: 0.01,
    };
    w.order(leaving, Action::Repel { zone: LEV_ZONE });
    w.step();
    let outcome = w.outcome(leaving);
    assert!(is(&outcome.result, "failed_precondition"));
    assert_eq!(outcome.detail.as_deref(), Some("agent not in target zone"));
    assert!(matches!(
        w.world.get::<ActionBuffer>(leaving).unwrap().0,
        Action::Noop
    ));
}

/// An in-flight repel does not check energy: a scientist whose energy
/// reaches 0 part way through still completes it (review R8; the rulebook
/// says so).
#[test]
fn a_repel_completes_when_energy_reaches_zero_on_the_way() {
    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 0.1);
    let outcome = w.complete_repel_at(a, 500);
    assert_eq!(w.world.get::<Energy>(a).unwrap().current, 0.0);
    assert!(is(&outcome.result, "success"));
    assert_eq!(w.contributors(leviathan), vec![(0, 500)]);
}

/// D6: a repeat completion inside the window replaces the scientist's
/// entry with the newer tick. A at 1000 and 1100, B at 1150, C at 1215: A's
/// entry is 1100, inside the window at 1215, so the leviathan is repelled.
/// Under the old keep-the-first rule A's 1000 is pruned at 1215 and it is
/// not.
#[test]
fn a_repeat_completion_refreshes_the_entry() {
    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 100.0);
    let b = w.spawn_scientist(1, 100.0);
    let c = w.spawn_scientist(2, 100.0);
    w.complete_repel_at(a, 1000);
    w.complete_repel_at(a, 1100);
    assert_eq!(w.contributors(leviathan), vec![(0, 1100)]);
    w.complete_repel_at(b, 1150);
    let last = w.complete_repel_at(c, 1215);
    assert_eq!(last.detail.as_deref(), Some("leviathan repelled"));
    assert!(!w.leviathan_alive(leviathan));
}

/// D14: a repel that completes after its leviathan left does not report
/// success.
#[test]
fn a_repel_completing_after_the_leviathan_left_fails() {
    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 100.0);
    w.order(a, Action::Repel { zone: LEV_ZONE });
    for _ in 0..10 {
        w.step();
    }
    w.world.despawn(leviathan);
    for _ in 0..DURATION {
        w.step();
        if !is(&w.outcome(a).result, "pending") {
            break;
        }
    }
    let outcome = w.outcome(a);
    assert!(is(&outcome.result, "failed_precondition"), "{outcome:?}");
    assert_eq!(outcome.detail.as_deref(), Some("no leviathan in zone"));
    assert!(w.world.get::<OngoingAction>(a).is_none());
    assert!(matches!(
        w.world.get::<ActionBuffer>(a).unwrap().0,
        Action::Noop
    ));
    assert!(!w.world.resource::<LeviathanRepelTracker>().repelled);
}

/// Two scientists completing on the tick the leviathan is repelled: the
/// other finds it gone and is told so, and it is despawned once.
#[test]
fn completions_after_the_repelling_one_in_the_same_tick_fail() {
    let (mut w, leviathan) = RepelWorld::new();
    let a = w.spawn_scientist(0, 100.0);
    let b = w.spawn_scientist(1, 100.0);
    let c = w.spawn_scientist(2, 100.0);
    let d = w.spawn_scientist(3, 100.0);
    w.complete_repel_at(a, 1000);
    w.complete_repel_at(b, 1040);
    // c and d start on the same tick and complete on the same tick.
    w.set_tick(1049);
    w.order(c, Action::Repel { zone: LEV_ZONE });
    w.order(d, Action::Repel { zone: LEV_ZONE });
    for _ in 0..=DURATION {
        w.step();
    }
    assert!(!w.leviathan_alive(leviathan));
    // Which of the two completes first is the query's row order.
    let mut details: Vec<String> = [c, d]
        .iter()
        .map(|e| {
            let outcome = w.outcome(*e);
            format!("{} {}", outcome.result.as_str(), outcome.detail.unwrap())
        })
        .collect();
    details.sort();
    assert_eq!(
        details,
        vec![
            "failed_precondition no leviathan in zone".to_string(),
            "success leviathan repelled".to_string(),
        ]
    );
}

// -- Fauna behavior (D1, D4, review R8) --

mod behavior {
    use super::*;
    use crate::ecs::bundles::FaunaBundle;
    use crate::ecs::components::{
        BiosphereActivity, BiosphereExposure, FaunaBehavior, FaunaHomeZone, FaunaMemory,
        FaunaStats, FaunaTarget, HarvestNoise, InterestTimer, PerceptionRange, Position,
        StationaryTicks, Velocity, ZoneBounds,
    };
    use crate::ecs::resources::{EventLog, NextEntityId, SimRngs};
    use crate::systems::simulation::tick_fauna;

    /// A world with `tick_fauna` only: zone 1 at (0, 0) and zone 2 at
    /// (100, 0), both at full biosphere activity and no harvest noise, on
    /// the Tight economy's fauna block with grazers able to spawn.
    fn fauna_world() -> (World, Schedule) {
        let mut config = load_config("econ_m133_b50_1x");
        config.fauna.grazer_noise_threshold = 5.0;
        config.fauna.grazer_pack_size_min = 1;
        config.fauna.grazer_pack_size_max = 1;
        let mut world = World::new();
        world.insert_resource(GameParamsRes(config.params.clone()));
        world.insert_resource(EpisodeConfigRes(config));
        world.insert_resource(SimClock::new(60.0, false));
        world.insert_resource(SimRngs::new(3));
        world.insert_resource(NextEntityId(100));
        world.insert_resource(EventLog::default());
        world.insert_resource(LeviathanRepelTracker::default());
        for (id, x) in [(1, 0.0), (2, 100.0)] {
            world.spawn((
                ZoneId(id),
                Position(Position2D { x, y: 0.0 }),
                ZoneBounds,
                BiosphereActivity { level: 1.0 },
                HarvestNoise { level: 0.0 },
            ));
        }
        let mut schedule = Schedule::default();
        schedule.add_systems(tick_fauna);
        (world, schedule)
    }

    fn step(world: &mut World, schedule: &mut Schedule) {
        world.resource_mut::<SimClock>().tick += 1;
        schedule.run(world);
        world.flush();
    }

    fn fauna(kind: FaunaType, zone: u32, at: Position2D, behavior: FaunaBehavior) -> FaunaBundle {
        FaunaBundle {
            fauna_id: FaunaId(zone * 10 + kind as u32),
            position: Position(at),
            velocity: Velocity(Position2D::default()),
            current_zone: CurrentZone(ZoneId(zone)),
            fauna_type: kind,
            behavior,
            stats: FaunaStats {
                speed_multiplier: 0.5,
                damage: 5.0,
                perception_range: 50.0,
            },
            target: FaunaTarget(None),
            home_zone: FaunaHomeZone(ZoneId(zone)),
            interest_timer: InterestTimer(300),
            memory: FaunaMemory::at(at),
            forager_fed_ticks: ForagerFedTicks::default(),
        }
    }

    fn spawn_scientist(world: &mut World, zone: u32, at: Position2D) -> Entity {
        world
            .spawn((
                AgentId(zone),
                Position(at),
                CurrentZone(ZoneId(zone)),
                AgentLocation::InZone(ZoneId(zone)),
                Energy {
                    current: 100.0,
                    max: 100.0,
                    regen_rate: 0.0,
                },
                ActionBuffer(Action::Noop),
                StationaryTicks(0),
                PerceptionRange(100.0),
                BiosphereExposure::default(),
            ))
            .id()
    }

    /// D1 (#120): a grazer past the midpoint between zones 1 and 2 is in
    /// zone 2 after the tick, so the one-pack-per-zone gate then reads it
    /// there: zone 1 gets a new pack and zone 2 does not. A leviathan at the
    /// same place stays in its zone.
    #[test]
    fn fauna_zones_follow_their_positions_except_leviathans() {
        let (mut world, mut schedule) = fauna_world();
        let past_midpoint = Position2D { x: 60.0, y: 0.0 };
        let grazer = world
            .spawn(fauna(
                FaunaType::Grazer,
                1,
                past_midpoint,
                FaunaBehavior::Patrolling,
            ))
            .id();
        let leviathan = world
            .spawn(fauna(
                FaunaType::Leviathan,
                1,
                past_midpoint,
                FaunaBehavior::Patrolling,
            ))
            .id();
        step(&mut world, &mut schedule);
        assert_eq!(world.get::<CurrentZone>(grazer).unwrap().0, ZoneId(2));
        assert_eq!(world.get::<CurrentZone>(leviathan).unwrap().0, ZoneId(1));

        let mut noise = world.query::<&mut HarvestNoise>();
        for mut n in noise.iter_mut(&mut world) {
            n.level = 10.0;
        }
        step(&mut world, &mut schedule);
        let mut query = world.query::<(&FaunaType, &FaunaHomeZone)>();
        let homes: Vec<u32> = query
            .iter(&world)
            .filter(|(t, _)| **t == FaunaType::Grazer)
            .map(|(_, h)| h.0.0)
            .collect();
        assert_eq!(homes.iter().filter(|h| **h == 1).count(), 2, "{homes:?}");
        assert_eq!(homes.iter().filter(|h| **h == 2).count(), 0, "{homes:?}");
    }

    /// D4: a grazer in contact strikes once per
    /// `grazer_strike_cooldown_ticks` (60), 5 percent a strike: ten ticks of
    /// contact cost one strike, and the second comes 60 ticks after the
    /// first.
    #[test]
    fn a_grazer_strikes_once_per_cooldown() {
        let (mut world, mut schedule) = fauna_world();
        let at = Position2D { x: 2.0, y: 0.0 };
        let scientist = spawn_scientist(&mut world, 1, Position2D { x: 0.0, y: 0.0 });
        world.spawn(fauna(FaunaType::Grazer, 1, at, FaunaBehavior::Attacking));
        let energy = |world: &World| world.get::<Energy>(scientist).unwrap().current;
        let mut strikes = Vec::new();
        let mut last = energy(&world);
        for tick in 1..=130 {
            step(&mut world, &mut schedule);
            let now = energy(&world);
            if now < last {
                strikes.push((tick, last - now));
            }
            last = now;
            if tick == 10 {
                assert_eq!(strikes.len(), 1, "ten ticks of contact: {strikes:?}");
            }
        }
        assert_eq!(
            strikes.iter().map(|(t, _)| *t).collect::<Vec<_>>(),
            vec![1, 61, 121]
        );
        assert!(strikes.iter().all(|(_, lost)| (*lost - 5.0).abs() < 1e-4));
    }

    /// Review R8: a leviathan deals its area damage on the tick it departs
    /// (its despawn is deferred), and is gone after it.
    #[test]
    fn a_departing_leviathan_still_hits_on_its_last_tick() {
        let (mut world, mut schedule) = fauna_world();
        let center = Position2D { x: 0.0, y: 0.0 };
        let scientist = spawn_scientist(&mut world, 1, center);
        let mut bundle = fauna(FaunaType::Leviathan, 1, center, FaunaBehavior::Patrolling);
        bundle.interest_timer = InterestTimer(0);
        let leviathan = world.spawn(bundle).id();
        step(&mut world, &mut schedule);
        assert!(world.get_entity(leviathan).is_err(), "departed");
        let config = world.resource::<EpisodeConfigRes>().0.clone();
        let hit = 100.0 * 0.10 / 60.0 * config.params.tick_compression;
        let lost = 100.0 - world.get::<Energy>(scientist).unwrap().current;
        assert!((lost - hit).abs() < 1e-4, "lost {lost}, expected {hit}");
    }
}
