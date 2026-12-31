use super::*;

fn animal(id: u32, at: Vec2, state: &str) -> FaunaFrame {
    FaunaFrame {
        id,
        kind: "grazer".into(),
        x: at.x,
        y: at.y,
        state: state.into(),
        zone: Some(1),
        target: None,
        departs_in: None,
        repel_points: None,
        repel_left: None,
        strike_ready: None,
    }
}

struct Run {
    stands: HashMap<u32, Stand>,
    solids: Solids,
    /// Where each animal was recorded so far.
    ways: HashMap<u32, Vec<Vec2>>,
    ground: Box<dyn Fn(Vec2) -> f32>,
}

/// How deep any body goes into another, a person or a solid, past the gap.
fn deepest(run: &Run, people: &[Person]) -> f32 {
    let bodies: Vec<Vec<Disc>> = run
        .stands
        .values()
        .map(|s| {
            outline("grazer", false)
                .into_iter()
                .map(|(part, r)| Disc {
                    at: s.at + s.facing.rotate(part),
                    r,
                })
                .collect()
        })
        .collect();
    let mut worst = 0.0f32;
    for (i, body) in bodies.iter().enumerate() {
        for d in body {
            let others = bodies[i + 1..].iter().flatten().copied();
            let suits = people.iter().flat_map(|p| p.discs());
            for hit in others.chain(suits).filter_map(|o| into(*d, o)) {
                worst = worst.max(hit.0 - GAP);
            }
            if let Some(hit) = run.solids.worst(*d) {
                worst = worst.max(hit.0 - GAP);
            }
        }
    }
    worst
}

impl Run {
    fn new(solids: &[Disc]) -> Self {
        let mut all = Solids::default();
        solids.iter().for_each(|d| all.add(*d));
        Run {
            stands: HashMap::new(),
            solids: all,
            ways: HashMap::new(),
            ground: Box::new(|_| 0.0),
        }
    }

    fn tick(&mut self, tick: u64, fauna: Vec<FaunaFrame>, people: &[Person]) {
        let frame = Frame {
            tick,
            fauna,
            ..default()
        };
        self.stands = step(
            &frame,
            |id| self.stands.get(&id).copied(),
            people,
            &self.solids,
            &[],
            &*self.ground,
            |id, at| trail(self.ways.get(&id)?.iter().copied(), at),
            |_, _, facing| facing,
        )
        .into_iter()
        .collect();
        for (id, stand) in &self.stands {
            self.ways.entry(*id).or_default().push(stand.recorded);
        }
    }
}

const CRYSTAL: Disc = Disc {
    at: Vec2::new(0.0, 0.0),
    r: 12.0,
};

/// The herd clip: recorded nearly on one spot, beside a crystal and in it.
fn herd(state: &str, by: Vec2) -> Vec<FaunaFrame> {
    [(141, 5.0, -37.0), (142, -2.0, -11.0), (143, 6.6, -11.0)]
        .map(|(id, x, y)| animal(id, Vec2::new(x, y) + by, state))
        .into()
}

#[test]
fn a_standing_herd_is_first_drawn_apart_and_out_of_the_crystal_and_stays() {
    let mut run = Run::new(&[CRYSTAL]);
    run.tick(1, herd("alert", Vec2::ZERO), &[]);
    assert!(deepest(&run, &[]) <= 0.0);
    let first = run.stands.clone();
    for tick in 2..60 {
        run.tick(tick, herd("alert", Vec2::ZERO), &[]);
    }
    for (id, stand) in &run.stands {
        assert_eq!(stand.at, first[id].at, "{id} drifted");
    }
}

#[test]
fn a_herd_that_charges_stops_at_the_one_it_hunts_and_never_overlaps() {
    let mut run = Run::new(&[CRYSTAL]);
    let man = Person {
        id: 0,
        at: Vec2::new(-90.0, -30.0),
        moving: Vec2::ZERO,
    };
    run.tick(1, herd("alert", Vec2::ZERO), &[man]);
    let mut nearest = f32::MAX;
    for tick in 2..90u64 {
        // All three run straight at the person and strike one point.
        let t = ((tick as f32 - 10.0) * 0.03).clamp(0.0, 1.0);
        let fauna = herd("hunting", Vec2::ZERO)
            .into_iter()
            .map(|mut f| {
                let at = Vec2::new(f.x, f.y).lerp(man.at, t);
                (f.x, f.y) = at.into();
                f
            })
            .collect();
        let before = run.stands.clone();
        run.tick(tick, fauna, &[man]);
        assert!(
            deepest(&run, &[man]) < 0.5,
            "tick {tick}: {}",
            deepest(&run, &[man])
        );
        for (id, s) in &run.stands {
            assert!(s.at.distance(before[id].at) < 7.0, "{id} hopped at {tick}");
            nearest = nearest.min(s.at.distance(man.at));
        }
    }
    assert!(nearest < 30.0, "nobody reached them: {nearest}");
}

#[test]
fn an_animal_goes_round_a_crystal_the_recording_runs_through() {
    let mut run = Run::new(&[CRYSTAL]);
    for tick in 0..160u64 {
        let x = -120.0 + tick as f32 * 1.5;
        run.tick(tick, vec![animal(1, Vec2::new(x, 1.0), "patrolling")], &[]);
        assert!(
            deepest(&run, &[]) < 0.5,
            "tick {tick}: {}",
            deepest(&run, &[])
        );
    }
    let left = run.stands[&1].at.distance(run.stands[&1].recorded);
    assert!(left < 30.0, "it was left {left} behind");
}

#[test]
fn a_herd_makes_way_for_somebody_running_through_it() {
    let mut run = Run::new(&[]);
    let man = |tick: u64| Person {
        id: 0,
        at: Vec2::new(-80.0 + tick as f32 * 2.4, -20.0),
        moving: Vec2::new(2.4, 0.0),
    };
    run.tick(0, herd("alert", Vec2::ZERO), &[man(0)]);
    for tick in 1..70 {
        run.tick(tick, herd("alert", Vec2::ZERO), &[man(tick)]);
        assert!(
            deepest(&run, &[man(tick)]) < 0.8,
            "tick {tick}: {}",
            deepest(&run, &[man(tick)])
        );
    }
}

#[test]
fn grazers_on_one_plant_stand_round_it_with_their_mouths_to_it() {
    let plant = Disc {
        at: Vec2::ZERO,
        r: 5.0,
    };
    let mut run = Run::new(&[plant]);
    run.tick(
        1,
        (1..4).map(|id| animal(id, Vec2::ZERO, "feeding")).collect(),
        &[],
    );
    assert!(deepest(&run, &[]) <= 0.0);
    for (id, s) in &run.stands {
        assert!(s.facing.dot(-s.at.normalize()) > 0.9, "{id} looks away");
        assert!(s.at.length() < 40.0, "{id} is too far to eat");
    }
}

/// Every outline is as long and wide as an animal, and nothing on the map is
/// left out by name.
#[test]
fn the_shapes_cover_every_animal_and_the_scenery_models() {
    for kind in [
        "grazer",
        "trellis_grazer",
        "stalker",
        "ore_mite",
        "seed_carrier",
    ] {
        assert!(shapes().animals.contains_key(kind), "{kind}");
        let long = outline(kind, true)
            .iter()
            .map(|(p, r)| p.length() + r)
            .fold(0.0, f32::max);
        assert!((8.0..26.0).contains(&long), "{kind} reaches {long}");
    }
    for scene in [
        "thaw_cryo_outcrop#0",
        "thaw_crystal_cluster#1",
        "thaw_moss_colony#0",
    ] {
        assert!(!shapes().scenery[scene].is_empty(), "{scene}");
    }
}

#[test]
fn an_animal_goes_round_a_mound_too_steep_to_stand_on() {
    let mut run = Run::new(&[]);
    run.ground = Box::new(|p| (14.0 - p.length() * 0.7).max(0.0));
    for tick in 0..160u64 {
        let x = -120.0 + tick as f32 * 1.5;
        run.tick(tick, vec![animal(1, Vec2::new(x, 1.0), "patrolling")], &[]);
        let at = run.stands[&1].at;
        assert!(at.length() > 12.0, "tick {tick}: it climbed to {at}");
    }
}

/// After a scare the herd ran up against a hill and stood there, far from the
/// road it was recorded to have run down.
#[test]
fn one_left_behind_comes_after_along_the_way_that_was_run() {
    // A long wall with the recorded way round its end.
    let wall: Vec<Disc> = (0..12)
        .map(|k| Disc {
            at: Vec2::new(0.0, k as f32 * 12.0),
            r: 9.0,
        })
        .collect();
    let mut run = Run::new(&wall);
    let corners = [
        Vec2::new(-60.0, 60.0),
        Vec2::new(-40.0, -45.0),
        Vec2::new(40.0, -45.0),
        Vec2::new(60.0, 60.0),
    ];
    let recorded = |tick: u64| {
        let mut left = tick as f32 * 3.0;
        for pair in corners.windows(2) {
            let long = pair[0].distance(pair[1]);
            if left < long {
                return pair[0].lerp(pair[1], left / long);
            }
            left -= long;
        }
        corners[3]
    };
    // Somebody on the far side to run at the whole time.
    let prey = [Person {
        id: 0,
        at: Vec2::new(40.0, 60.0),
        moving: Vec2::ZERO,
    }];
    for tick in 0..400u64 {
        run.tick(tick, vec![animal(1, recorded(tick), "hunting")], &prey);
        assert!(deepest(&run, &prey) <= 0.1, "tick {tick}");
    }
    let at = run.stands[&1].at;
    assert!(at.distance(corners[3]) < HOLD + 10.0, "left at {at}");
}
