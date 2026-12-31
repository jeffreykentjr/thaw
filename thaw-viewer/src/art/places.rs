//! Where each animal on the ground is drawn, so no body stands in another.
//!
//! The simulator moves points: a herd can stand on one spot, inside a
//! crystal, and run through the person it hunts. Here each animal has the
//! outline of its own model (`body_shapes.json`, measured from the models by
//! `tools/viewer/bake_body_shapes.py`) and a drawn place and heading that
//! carry over from tick to tick. It starts in the nearest free place, takes
//! the steps the recording takes, goes round what is solid, makes way for
//! people and stops where it touches the one it is after.
//!
//! Each tick's place depends on the frames up to that tick and the scenery on
//! the map, never on a later frame, so pause, seek and a second capture agree.
//! Only the drawing moves. A leviathan flies and keeps its recorded place.

use std::any::Any;
use std::collections::{BTreeMap, HashMap};
use std::sync::{Mutex, OnceLock};

use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use super::fauna_motion::TravelHistory;
use super::iso_world::{FAUNA_TILT, IsoAgent, IsoFauna, fauna_scale};
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{
    ChangeList, DerivedTable, EpisodeInfo, FaunaFrame, Frame, MapData, Replay, ReplayRes,
};

/// World units left between two bodies.
const GAP: f32 = 0.4;
/// Solid parts that hang higher than this are over an animal's back.
const HEADROOM: f32 = 14.0;
/// The same for a person.
const STANDING: f32 = 20.0;
/// What stands no higher than this is walked over.
const STEP: f32 = 1.6;
/// The same for a person, whose boots land flat.
const KERB: f32 = 1.0;
/// A suit's reach from its middle, with its arms and pack.
const SUIT: f32 = 4.9;
/// How far a running suit's legs and arms reach before and behind it.
const RUN_REACH: f32 = 3.6;
/// An animal that moves farther than this in a tick was put there.
const JUMP: f32 = 12.0;
/// Ticks unseen after which an animal is placed anew.
const FORGET: u64 = 6;
/// The most an animal turns in a tick, radians.
const TURN: f32 = 0.13;
/// The most it is moved aside in a tick.
const ASIDE: f32 = 3.0;
/// How far the ground may rise above the plane an animal stands on.
const BURIED: f32 = 1.2;
/// How far from its recorded place a standing animal may stay.
const HOLD: f32 = 30.0;
/// Recorded this near the one it hunts, an animal goes for the person drawn.
const CHARGE: f32 = 45.0;
/// An animal farther than this from its recorded place follows its trail.
const BEHIND: f32 = 34.0;

/// A round part of something: its middle and radius on the ground.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Disc {
    at: Vec2,
    r: f32,
}

type Cover = (f32, f32, f32, f32, f32);

#[derive(serde::Deserialize)]
struct Shapes {
    /// (along the way it faces, across it, radius), in model units.
    animals: HashMap<String, Vec<(f32, f32, f32)>>,
    /// The same with the head out to feed or strike.
    reaching: HashMap<String, Vec<(f32, f32, f32)>>,
    /// (x, z, radius, how high it hangs, how high it stands), in model units.
    scenery: HashMap<String, Vec<Cover>>,
}

fn shapes() -> &'static Shapes {
    static SHAPES: OnceLock<Shapes> = OnceLock::new();
    SHAPES.get_or_init(|| {
        serde_json::from_str(include_str!("body_shapes.json")).expect("body_shapes.json")
    })
}

/// The outline of `kind` as drawn, with its head out to strike or not.
fn outline(kind: &str, striking: bool) -> Vec<(Vec2, f32)> {
    let scale = fauna_scale(kind) * super::presentation::fauna_scene(kind, "").1;
    let kinds = if striking {
        &shapes().reaching
    } else {
        &shapes().animals
    };
    kinds
        .get(kind)
        .unwrap_or_else(|| &kinds["grazer"])
        .iter()
        .map(|(along, across, r)| (Vec2::new(*along, *across) * scale, r * scale))
        .collect()
}

/// What stands on the map, found by where it is.
#[derive(Clone, Default)]
pub(crate) struct Solids(HashMap<IVec2, Vec<Disc>>);

impl Solids {
    const CELL: f32 = 24.0;

    fn add(&mut self, disc: Disc) {
        let low = ((disc.at - disc.r) / Self::CELL).floor().as_ivec2();
        let high = ((disc.at + disc.r) / Self::CELL).floor().as_ivec2();
        for x in low.x..=high.x {
            for y in low.y..=high.y {
                self.0.entry(IVec2::new(x, y)).or_default().push(disc);
            }
        }
    }

    #[cfg(test)]
    pub(crate) fn of(discs: &[(Vec2, f32)]) -> Self {
        let mut solids = Self::default();
        for &(at, r) in discs {
            solids.add(Disc { at, r });
        }
        solids
    }

    /// What stands within `reach` of the segment from `a` to `b`: the place
    /// and radius of each disc, in an order that does not depend on the map.
    pub(crate) fn along(&self, a: Vec2, b: Vec2, reach: f32) -> Vec<(Vec2, f32)> {
        let low = ((a.min(b) - reach) / Self::CELL).floor().as_ivec2();
        let high = ((a.max(b) + reach) / Self::CELL).floor().as_ivec2();
        let way = b - a;
        let mut found: Vec<(Vec2, f32)> = Vec::new();
        for x in low.x..=high.x {
            for y in low.y..=high.y {
                for d in self.0.get(&IVec2::new(x, y)).into_iter().flatten() {
                    let t = ((d.at - a).dot(way) / way.length_squared().max(1e-8)).clamp(0.0, 1.0);
                    let near = d.at.distance_squared(a + way * t) < (d.r + reach).powi(2);
                    if near && !found.contains(&(d.at, d.r)) {
                        found.push((d.at, d.r));
                    }
                }
            }
        }
        found.sort_by(|p, q| {
            (p.0.x.total_cmp(&q.0.x))
                .then(p.0.y.total_cmp(&q.0.y))
                .then(p.1.total_cmp(&q.1))
        });
        found
    }

    /// How deep a disc goes into the worst thing it touches, and the way out.
    fn worst(&self, disc: Disc) -> Option<(f32, Vec2)> {
        let low = ((disc.at - disc.r - GAP) / Self::CELL).floor().as_ivec2();
        let high = ((disc.at + disc.r + GAP) / Self::CELL).floor().as_ivec2();
        let mut worst: Option<(f32, Vec2)> = None;
        for x in low.x..=high.x {
            for y in low.y..=high.y {
                for solid in self.0.get(&IVec2::new(x, y)).into_iter().flatten() {
                    keep_worst(&mut worst, into(disc, *solid));
                }
            }
        }
        worst
    }
}

fn keep_worst(worst: &mut Option<(f32, Vec2)>, hit: Option<(f32, Vec2)>) {
    if let Some(hit) = hit
        && worst.is_none_or(|w| hit.0 > w.0)
    {
        *worst = Some(hit);
    }
}

/// How deep `a` is in `b`, with the gap to keep, and the way out of it.
fn into(a: Disc, b: Disc) -> Option<(f32, Vec2)> {
    let away = a.at - b.at;
    let reach = a.r + b.r + GAP;
    if away.length_squared() >= reach * reach {
        return None;
    }
    let d = away.length();
    Some((reach - d, away.try_normalize().unwrap_or(Vec2::X)))
}

/// Where an animal is drawn at one recorded tick.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Stand {
    tick: u64,
    at: Vec2,
    facing: Vec2,
    recorded: Vec2,
    speed: f32,
    /// Ticks in a row it has made no way toward where it is going.
    stuck: u16,
}

/// A drawn person: where, and how far they move in a tick.
#[derive(Clone, Copy, Debug)]
struct Person {
    id: u32,
    at: Vec2,
    moving: Vec2,
}

impl Person {
    fn discs(self) -> [Disc; 3] {
        let reach = self.moving.normalize_or_zero() * RUN_REACH;
        [Vec2::ZERO, reach, -reach].map(|o| Disc {
            at: self.at + o,
            r: SUIT,
        })
    }
}

#[derive(Clone)]
struct Animal<'a> {
    f: &'a FaunaFrame,
    body: Vec<(Vec2, f32)>,
    /// Nothing of it is farther from its middle, and how far its nose is.
    reach: f32,
    nose: f32,
    recorded: Vec2,
    moved: Vec2,
    ticks: f32,
    at: Vec2,
    facing: Vec2,
    from: Vec2,
    speed: f32,
    stuck: u16,
    known: bool,
}

impl Animal<'_> {
    fn discs_at(&self, at: Vec2, facing: Vec2) -> impl Iterator<Item = Disc> + '_ {
        self.body.iter().map(move |(part, r)| Disc {
            at: at + facing.rotate(*part),
            r: *r,
        })
    }

    fn discs(&self) -> impl Iterator<Item = Disc> + '_ {
        self.discs_at(self.at, self.facing)
    }

    fn hunting(&self) -> bool {
        matches!(self.f.state.as_str(), "hunting" | "attacking")
    }

    fn feeding(&self) -> bool {
        matches!(self.f.state.as_str(), "feeding" | "foraging")
    }
}

/// Whether the ground is too steep or broken for an animal standing at `at`:
/// it stands on the plane of its feet (`iso_world::hoof_plane`), and here its
/// head, tail or flanks would be in the slope.
fn too_steep(animal: &Animal, at: Vec2, facing: Vec2, ground: &dyn Fn(Vec2) -> f32) -> bool {
    const FEET: f32 = 6.0;
    let side = facing.perp();
    let [fore, hind, left, right] = [facing, -facing, side, -side].map(|w| ground(at + w * FEET));
    let middle = (fore + hind) * 0.5;
    let climb = ((fore - hind) / (2.0 * FEET)).clamp(-FAUNA_TILT, FAUNA_TILT);
    let bank = ((left - right) / (2.0 * FEET)).clamp(-FAUNA_TILT, FAUNA_TILT);
    let over = |along: f32, across: f32| {
        ground(at + facing * along + side * across) - middle - climb * along - bank * across
    };
    let nose = animal.nose;
    [
        (nose, 0.0),
        (nose * 0.7, 5.0),
        (nose * 0.7, -5.0),
        (-nose * 0.7, 0.0),
        (0.0, FEET),
        (0.0, -FEET),
    ]
    .into_iter()
    .any(|(along, across)| over(along, across) > BURIED)
}

/// Where an animal at `at` makes for on its own recorded way: a little past
/// the nearest point of it. One that fell behind comes after along the path
/// that was run, not straight across whatever lies between.
fn trail(way: impl DoubleEndedIterator<Item = Vec2>, at: Vec2) -> Option<Vec2> {
    const PAST: f32 = 24.0;
    // Newest first.
    let way: Vec<Vec2> = way.rev().take(900).collect();
    let nearest = way
        .iter()
        .map(|p| p.distance(at))
        .fold(f32::INFINITY, f32::min);
    let mut k = way.iter().position(|p| p.distance(at) < nearest + 4.0)?;
    let mut left = PAST;
    while k > 0 && left > 0.0 {
        left -= way[k].distance(way[k - 1]);
        k -= 1;
    }
    Some(way[k])
}

fn near(a: &Animal, b: &Animal) -> bool {
    a.at.distance(b.at) < a.reach + b.reach + GAP
}

/// The way an animal faces when nothing has shown it yet.
fn resting(id: u32) -> Vec2 {
    let yaw = (id as f32 * 2.399_963).sin() * 0.35;
    -Vec2::new(yaw.sin(), yaw.cos())
}

fn turn(from: Vec2, to: Vec2, most: f32) -> Vec2 {
    let Some(to) = to.try_normalize() else {
        return from;
    };
    Vec2::from_angle(from.angle_to(to).clamp(-most, most))
        .rotate(from)
        .normalize_or(from)
}

/// The nearest place to its recorded one where an animal first seen fits.
fn settle(
    animal: &Animal,
    wanted: Vec2,
    others: &[Animal],
    people: &[Person],
    solids: &Solids,
    paths: &[(Vec2, Vec2)],
    ground: &dyn Fn(Vec2) -> f32,
) -> (Vec2, Vec2) {
    let mut best = (f32::MAX, animal.recorded, wanted);
    for ring in 0..36 {
        let out = ring as f32 * 2.0;
        if out >= best.0 {
            break;
        }
        let spokes = if ring == 0 { 1 } else { 24 };
        for spoke in 0..spokes {
            let way = Vec2::from_angle(spoke as f32 * std::f32::consts::TAU / spokes as f32);
            let at = animal.recorded + way * out;
            for turned in [0.0f32, 0.4, -0.4, 0.8, -0.8, 1.6, -1.6, 2.4, -2.4, 3.1] {
                let toward = if animal.feeding() && ring > 0 {
                    -way
                } else {
                    wanted
                };
                let facing = Vec2::from_angle(turned).rotate(toward);
                let mut cost = out + turned.abs() * if animal.feeding() { 20.0 } else { 4.0 };
                if cost >= best.0 {
                    continue;
                }
                // Somebody will come along the paths and stand at their ends.
                if !animal.feeding()
                    && animal.discs_at(at, facing).any(|d| {
                        paths.iter().any(|(a, b)| {
                            let along = (*b - *a).normalize_or_zero();
                            let t = (d.at - *a).dot(along).clamp(0.0, a.distance(*b));
                            (*a + along * t).distance(d.at) < d.r + SUIT
                        })
                    })
                {
                    cost += 24.0;
                }
                if cost >= best.0 {
                    continue;
                }
                let free = animal.discs_at(at, facing).all(|d| {
                    solids.worst(d).is_none()
                        && !people
                            .iter()
                            .any(|p| p.discs().iter().any(|q| into(d, *q).is_some()))
                        && !others
                            .iter()
                            .any(|o| o.discs().any(|q| into(d, q).is_some()))
                });
                if free && !too_steep(animal, at, facing, ground) {
                    best = (cost, at, facing);
                }
            }
        }
    }
    (best.1, best.2)
}

/// The way to go for `goal` that is open: straight there, or the least turn
/// off that goes round what is solid.
fn steer(
    animal: &Animal,
    goal: Vec2,
    solids: &Solids,
    others: &[Disc],
    ground: &dyn Fn(Vec2) -> f32,
) -> Vec2 {
    const LOOK: f32 = 26.0;
    // The level way round a hill rather than the short way over it.
    let here = ground(animal.at);
    let climb = |way: Vec2| {
        let up = [0.5, 1.0].map(|k| ground(animal.at + way * LOOK * k) - here);
        ((up[0].max(up[1]) - 4.0) * 0.2).clamp(0.0, 3.0)
    };
    let mut best = (f32::MAX, goal);
    for turned in [
        0.0f32, 0.25, -0.25, 0.5, -0.5, 0.8, -0.8, 1.1, -1.1, 1.5, -1.5, 2.0, -2.0, 2.6, -2.6,
    ] {
        let way = Vec2::from_angle(turned).rotate(goal);
        let mut open = LOOK;
        for k in 1..=6 {
            let ahead = LOOK * k as f32 / 6.0;
            let there = animal.at + way * ahead;
            let blocked = animal.discs_at(there, way).any(|d| {
                solids.worst(d).is_some_and(|(deep, _)| deep > GAP)
                    || (ahead < 14.0 && others.iter().any(|o| into(d, *o).is_some()))
            }) || too_steep(animal, there, way, ground);
            if blocked {
                open = ahead - LOOK / 6.0;
                break;
            }
        }
        let cost = turned.abs()
            + 0.35 * animal.facing.angle_to(way).abs()
            + (1.0 - open / LOOK) * 3.0
            + climb(way);
        if cost < best.0 - 1e-4 {
            best = (cost, way);
        }
        if turned == 0.0 && open >= LOOK && climb(way) == 0.0 {
            break;
        }
    }
    best.1
}

/// Move every animal from its last place to this tick's.
#[allow(clippy::too_many_arguments)]
fn step(
    frame: &Frame,
    before: impl Fn(u32) -> Option<Stand>,
    people: &[Person],
    solids: &Solids,
    paths: &[(Vec2, Vec2)],
    ground: &dyn Fn(Vec2) -> f32,
    trail: impl Fn(u32, Vec2) -> Option<Vec2>,
    watched: impl Fn(&FaunaFrame, Vec2, Vec2) -> Vec2,
) -> Vec<(u32, Stand)> {
    let mut herd: Vec<Animal> = frame
        .fauna
        .iter()
        .filter(|f| f.kind != "leviathan")
        .map(|f| {
            let recorded = Vec2::new(f.x, f.y);
            let old = before(f.id).filter(|s| {
                let ticks = frame.tick.saturating_sub(s.tick);
                ticks <= FORGET && s.recorded.distance(recorded) <= JUMP * ticks.max(1) as f32
            });
            let at = old.map_or(recorded, |s| s.at);
            let body = outline(&f.kind, matches!(f.state.as_str(), "hunting" | "attacking"));
            Animal {
                f,
                reach: body.iter().map(|(p, r)| p.length() + r).fold(0.0, f32::max),
                nose: body.iter().map(|(p, r)| p.x + r).fold(0.0, f32::max),
                body,
                recorded,
                moved: old.map_or(Vec2::ZERO, |s| recorded - s.recorded),
                ticks: old.map_or(1.0, |s| frame.tick.saturating_sub(s.tick).max(1) as f32),
                at,
                facing: old.map_or(resting(f.id), |s| s.facing),
                from: at,
                speed: old.map_or(0.0, |s| s.speed),
                stuck: old.map_or(0, |s| s.stuck),
                known: old.is_some(),
            }
        })
        .collect();
    herd.sort_unstable_by_key(|a| (!a.known, a.f.id));

    let prey = |a: &Animal| {
        a.hunting()
            .then(|| {
                people
                    .iter()
                    .filter(|p| a.f.target.is_none_or(|t| t == p.id))
                    .min_by(|p, q| {
                        p.at.distance_squared(a.recorded)
                            .total_cmp(&q.at.distance_squared(a.recorded))
                    })
            })
            .flatten()
            .filter(|p| p.at.distance(a.recorded) < CHARGE)
            .copied()
    };

    // Everybody takes a step of their own.
    for i in 0..herd.len() {
        if !herd[i].known {
            let wanted = match prey(&herd[i]) {
                Some(p) => (p.at - herd[i].recorded).normalize_or(herd[i].facing),
                None => watched(herd[i].f, herd[i].recorded, herd[i].facing),
            };
            let wanted = wanted.normalize_or(Vec2::Y);
            let (at, facing) = settle(&herd[i], wanted, &herd[..i], people, solids, paths, ground);
            let a = &mut herd[i];
            (a.at, a.facing, a.from) = (at, facing, at);
            continue;
        }
        let prey = prey(&herd[i]).filter(|p| p.at.distance(herd[i].at) < CHARGE);
        let a = &herd[i];
        let pace = a.moved.length() / a.ticks;
        let off = a.recorded - a.at;
        // Too far behind to go beside the recorded path.
        let behind = (off.length() > BEHIND)
            .then(|| trail(a.f.id, a.at))
            .flatten()
            .map(|to| to - a.at);
        // A repelled stalker backs away with its face to the source.
        let backing = a.f.state == "retreating"
            && a.f.kind == "stalker"
            && a.moved.normalize_or_zero().dot(a.facing) < -0.3;
        let (goal, speed) = if let Some(p) = prey {
            let to = p.at - a.at;
            let left = (to.length() - a.nose - SUIT - GAP).max(0.0);
            (to, (pace * 1.35 + 0.6).min(left / a.ticks))
        } else if let Some(way) = behind {
            (way, (pace * 1.35 + 0.6).max(1.6))
        } else if pace > 0.001 {
            // The recorded step, and back toward the recorded path as it goes.
            let pull = off.normalize_or_zero() * ((off.length() - 4.0).max(0.0) / 30.0).min(0.9);
            let way = a.moved / a.ticks + pull * pace;
            (way, way.length().min(pace * 1.4 + 0.2))
        } else {
            let close = if a.feeding() { a.nose + 8.0 } else { HOLD };
            if off.length() > close && a.stuck < 12 {
                (off, 1.0f32.min(off.length() - close))
            } else {
                (Vec2::ZERO, 0.0)
            }
        };
        let speed = speed.min(a.speed + 0.7 * a.ticks);
        let facing;
        let mut moved = Vec2::ZERO;
        if speed > 0.01
            && let Some(goal) = goal.try_normalize()
        {
            let others: Vec<Disc> = herd
                .iter()
                .enumerate()
                .filter(|(k, o)| *k != i && o.known && near(a, o))
                .filter(|(_, o)| (o.at - a.at).dot(goal) > 0.0)
                .flat_map(|(_, o)| o.discs())
                .collect();
            let way = if backing {
                goal
            } else {
                steer(a, goal, solids, &others, ground)
            };
            facing = turn(a.facing, if backing { -way } else { way }, TURN * a.ticks);
            // It walks the way it faces, and only as fast as it has turned.
            let along = if backing { -facing } else { facing };
            let turned = along.dot(way).max(0.25);
            moved = along.lerp(way, 0.35).normalize_or(way) * speed * turned * a.ticks;
        } else if let Some(p) = prey {
            facing = turn(a.facing, p.at - a.at, TURN * a.ticks);
        } else if a.feeding() {
            facing = turn(a.facing, a.recorded - a.at, 0.05 * a.ticks);
        } else {
            let to = watched(a.f, a.at, a.facing);
            facing = turn(a.facing, to, 0.09 * a.ticks);
        }
        let a = &mut herd[i];
        a.speed = speed;
        a.facing = facing;
        a.at += moved;
    }

    // Then they make room: worst first, scenery and people never give.
    let aside: Vec<Disc> = people
        .iter()
        .filter(|p| p.moving.length() > 0.5)
        .flat_map(|p| {
            [3.0, 6.0].map(|t| Disc {
                at: p.at + p.moving * t,
                r: SUIT,
            })
        })
        .collect();
    let suits: Vec<Disc> = people.iter().flat_map(|p| p.discs()).collect();
    for _ in 0..40 {
        let mut moved = false;
        for i in 0..herd.len() {
            let a = &herd[i];
            let mut worst: Option<(f32, Vec2, Vec2, Option<usize>)> = None;
            let mut keep = |hit: Option<(f32, Vec2)>, arm: Vec2, other: Option<usize>| {
                if let Some((deep, out)) = hit
                    && worst.is_none_or(|w| deep > w.0)
                {
                    worst = Some((deep, out, arm, other));
                }
            };
            for d in a.discs() {
                let arm = d.at - a.at;
                keep(solids.worst(d), arm, None);
                for s in &suits {
                    keep(into(d, *s), arm, None);
                }
                if !a.hunting() {
                    for s in &aside {
                        keep(into(d, *s), arm, None);
                    }
                }
            }
            for (k, o) in herd.iter().enumerate() {
                if k != i && near(a, o) {
                    for d in a.discs() {
                        for q in o.discs() {
                            keep(into(d, q), d.at - a.at, Some(k));
                        }
                    }
                }
            }
            let Some((deep, out, arm, other)) = worst.filter(|w| w.0 > 0.02) else {
                continue;
            };
            moved = true;
            let share = if other.is_some() { 0.55 } else { 1.0 };
            let reach = a.reach;
            let swing = arm.perp_dot(out) * deep * share / (reach * reach);
            let a = &mut herd[i];
            a.at += out * deep * share * 0.8;
            if a.known {
                a.facing = Vec2::from_angle(swing.clamp(-0.03, 0.03)).rotate(a.facing);
            }
            if let Some(k) = other {
                herd[k].at -= out * deep * 0.45 * 0.8;
            }
        }
        if !moved {
            break;
        }
    }

    herd.into_iter()
        .map(|mut a| {
            if a.known {
                let most = (a.speed + ASIDE) * a.ticks;
                a.at = a.from + (a.at - a.from).clamp_length_max(most);
            }
            let went = a.at.distance(a.from) / a.ticks;
            let stuck = if a.speed > 0.2 && went < 0.25 * a.speed {
                a.stuck.saturating_add(1)
            } else if a.moved.length() > 0.001 {
                0
            } else {
                a.stuck
            };
            (
                a.f.id,
                Stand {
                    tick: frame.tick,
                    at: a.at,
                    facing: a.facing.normalize_or(Vec2::Y),
                    recorded: a.recorded,
                    speed: went.min(a.speed.max(0.0)),
                    stuck,
                },
            )
        })
        .collect()
}

#[derive(Clone, Default)]
struct Inner {
    stands: BTreeMap<u32, ChangeList<Stand>>,
    travel: TravelHistory,
    /// The last tick worked out.
    upto: Option<u64>,
    solids: Solids,
    /// What `solids` were made of.
    scenery: u64,
    /// The playhead when they were last read.
    seen: f32,
}

impl Inner {
    fn forget(&mut self) {
        self.stands.clear();
        self.travel.clear();
        self.upto = None;
    }

    fn advance(
        &mut self,
        replay: &Replay,
        fog: &FogView,
        until: usize,
        ground: &dyn Fn(Vec2) -> f32,
    ) {
        let from = self
            .upto
            .map_or(0, |t| replay.frames.partition_point(|f| f.tick <= t));
        let paths: Vec<(Vec2, Vec2)> = replay
            .map
            .routes
            .iter()
            .map(|r| (Vec2::from_array(r.a), Vec2::from_array(r.b)))
            .collect();
        for index in from..=until.min(replay.frames.len().saturating_sub(1)) {
            let frame = &replay.frames[index];
            let people = people(replay, fog, frame, index);
            let placed = step(
                frame,
                |id| self.stands.get(&id).and_then(ChangeList::last).copied(),
                &people,
                &self.solids,
                &paths,
                ground,
                |id, at| {
                    let way = self.stands.get(&id)?.changes().iter();
                    trail(way.map(|(_, s)| s.recorded), at)
                },
                |f, at, facing| {
                    if f.kind == "stalker" {
                        super::threat::facing(replay, f.id, frame.tick as f32, at, facing)
                    } else {
                        facing
                    }
                },
            );
            let mut drawn = Frame {
                tick: frame.tick,
                fauna: frame.fauna.clone(),
                ..default()
            };
            for (id, stand) in placed {
                if let Some(f) = drawn.fauna.iter_mut().find(|f| f.id == id) {
                    (f.x, f.y) = stand.at.into();
                }
                self.stands.entry(id).or_default().set(frame.tick, stand);
            }
            self.travel.push(&replay.episode, &replay.map, &drawn);
            self.upto = Some(frame.tick);
        }
    }
}

/// The people drawn near an animal at a recorded frame.
fn people(replay: &Replay, fog: &FogView, frame: &Frame, index: usize) -> Vec<Person> {
    let animals: Vec<Vec2> = frame
        .fauna
        .iter()
        .filter(|f| f.kind != "leviathan")
        .map(|f| Vec2::new(f.x, f.y))
        .collect();
    let tick = frame.tick as f32;
    (0..frame.agents.len())
        .filter(|&k| super::avoidance::takes_part(fog, k))
        .filter_map(|k| {
            let p = replay.agent_position(k, tick)?;
            if !animals.iter().any(|a| a.distance(p) < 110.0) {
                return None;
            }
            let at = crate::agents::visual_position(replay, fog, k, tick, p);
            let prior = index
                .checked_sub(1)
                .and_then(|i| replay.frames.get(i))
                .map(|f| f.tick as f32)
                .filter(|t| tick - t <= FORGET as f32);
            let moving = prior
                .and_then(|t| {
                    let p = replay.agent_position(k, t)?;
                    let was = crate::agents::visual_position(replay, fog, k, t, p);
                    Some((at - was) / (tick - t))
                })
                .filter(|v| v.length() < JUMP)
                .unwrap_or_default();
            Some(Person {
                id: k as u32,
                at,
                moving,
            })
        })
        .collect()
}

/// The table: filled by `keep_places` for the playhead, not frame by frame,
/// since the scenery is only known once it is on the map.
#[derive(Default)]
pub(crate) struct Places(Mutex<Inner>);

impl Places {
    fn inner(&self) -> std::sync::MutexGuard<'_, Inner> {
        self.0
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner)
    }
}

impl DerivedTable for Places {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, _: &Frame) {}

    fn truncate_from(&mut self, tick: u64) {
        let mut inner = self.inner();
        for list in inner.stands.values_mut() {
            list.truncate_from(tick);
        }
        inner.travel.truncate_from(tick);
        inner.upto = inner.upto.and_then(|t| {
            if t < tick {
                Some(t)
            } else {
                tick.checked_sub(1)
            }
        });
    }

    fn clear(&mut self) {
        *self.inner() = Inner::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(Places(Mutex::new(self.inner().clone())))
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Places>();
}

/// Whether this view may follow every animal it has frames for: a seat's own
/// record, or a spectator without fog.
pub(crate) fn followed(fog: &FogView, seat: bool) -> bool {
    !fog.on || seat
}

type MovingBody = Or<(With<IsoAgent>, With<IsoFauna>, With<crate::ego::ViewModel>)>;

/// Work out the places up to the playhead, with the scenery on the map now.
pub(super) fn keep_places(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<crate::seat::model::SeatFrames>>,
    server: Res<AssetServer>,
    scenes: Query<(
        Entity,
        &WorldAssetRoot,
        &GlobalTransform,
        &InheritedVisibility,
    )>,
    (parents, actors): (Query<&ChildOf>, Query<(), MovingBody>),
) {
    let Some(places) = replay.table::<Places>() else {
        return;
    };
    if replay.frames.is_empty() {
        return;
    }
    let mut parts: Vec<(&'static [Cover], Mat4)> = Vec::new();
    let mut scenery = 0u64;
    for (entity, scene, at, visible) in &scenes {
        if !visible.get() {
            continue;
        }
        let Some(path) = server.get_path(scene.0.id()) else {
            continue;
        };
        // Growth that lies down under whoever comes near it is in nobody's way.
        let soft = path.path().file_stem().and_then(|s| s.to_str());
        if matches!(soft, Some("thaw_surge_pods" | "thaw_overgrowth")) {
            continue;
        }
        let Some(discs) = scene_shape(&path) else {
            continue;
        };
        if std::iter::once(entity)
            .chain(parents.iter_ancestors(entity))
            .any(|e| actors.contains(e))
        {
            continue;
        }
        let at = at.to_matrix();
        // The order the query gives them in does not matter.
        scenery = scenery.wrapping_add(fingerprint(discs, at));
        parts.push((discs, at));
    }
    let mut inner = places.inner();
    if scenery != inner.scenery {
        // Something is still loading, or this is a jump: work it all out with
        // what is there now. In play, what appears or goes counts from now on,
        // so nothing already on screen moves for it.
        let playing = (pb.tick - inner.seen).abs();
        if inner.upto.is_none() || playing == 0.0 || playing > 30.0 {
            inner.forget();
        }
        inner.scenery = scenery;
        inner.solids = Solids::default();
        let mut walls = Solids::default();
        for (discs, at) in parts {
            let scale = at.x_axis.truncate().length();
            for (x, z, r, low, high) in discs {
                if high * scale < KERB {
                    continue;
                }
                let p = at.transform_point3(Vec3::new(*x, 0.0, *z));
                let disc = Disc {
                    at: p.xz(),
                    r: r * scale,
                };
                if high * scale >= STEP && low * scale < HEADROOM {
                    inner.solids.add(disc);
                }
                if low * scale < STANDING {
                    walls.add(disc);
                }
            }
        }
        replay.memo.put_up(walls, inner.upto.is_none());
    }
    inner.seen = pb.tick;
    if !followed(&fog, seat.is_some()) {
        return;
    }
    let until = replay.sample(pb.tick).b;
    let known: Vec<_> = super::regions::regions(&replay)
        .into_iter()
        .filter(|r| super::regions::region_known(&fog, r.zone))
        .collect();
    inner.advance(&replay, &fog, until, &|p| {
        super::iso_surface::visible_ground_height(p, &known, &replay)
    });
}

fn scene_shape(path: &bevy::asset::AssetPath) -> Option<&'static [Cover]> {
    let stem = path.path().file_stem()?.to_str()?;
    let scene = path.label()?.strip_prefix("Scene")?;
    shapes()
        .scenery
        .get(&format!("{stem}#{scene}"))
        .map(Vec::as_slice)
}

fn fingerprint(discs: &[Cover], at: Mat4) -> u64 {
    use std::hash::{Hash, Hasher};
    let mut h = std::collections::hash_map::DefaultHasher::new();
    (discs.as_ptr() as usize).hash(&mut h);
    at.to_cols_array().map(f32::to_bits).hash(&mut h);
    h.finish()
}

/// Where animal `id` is drawn at `tick`, and the way it faces.
pub(crate) fn at(replay: &Replay, id: u32, tick: f32) -> Option<(Vec2, Vec2)> {
    let inner = replay.table::<Places>()?.inner();
    let list = inner.stands.get(&id)?;
    let sample = replay.sample(tick);
    let at = |i: usize| {
        let tick = replay.frames.get(i)?.tick;
        list.at(tick).copied().filter(|s| s.tick == tick)
    };
    let a = at(sample.a)?;
    let b = at(sample.b)
        .filter(|b| b.recorded.distance(a.recorded) <= JUMP * (b.tick - a.tick).max(1) as f32)
        .unwrap_or(a);
    let facing = Vec2::from_angle(a.facing.angle_to(b.facing) * sample.alpha).rotate(a.facing);
    Some((a.at.lerp(b.at, sample.alpha), facing))
}

/// The step from the recorded place of animal `id` to where it is drawn.
pub(crate) fn offset(replay: &Replay, id: u32, recorded: Vec2, tick: f32) -> Vec2 {
    at(replay, id, tick).map_or(Vec2::ZERO, |(p, _)| p - recorded)
}

/// How its gait blends and where in the stride it is, from the way it is
/// drawn to go, so its hooves keep to the ground it covers.
pub(super) fn gait(replay: &Replay, id: u32, tick: f32) -> Option<[f32; 3]> {
    let inner = replay.table::<Places>()?.inner();
    super::fauna_motion::blend_weights(&inner.travel, replay, id, tick)
}

pub(super) fn cycle(replay: &Replay, id: u32, tick: f32, stride: f32) -> f32 {
    let Some(places) = replay.table::<Places>() else {
        return 0.0;
    };
    super::fauna_motion::cycle(&places.inner().travel, replay, id, tick, stride)
}

#[cfg(test)]
#[path = "places_tests.rs"]
mod tests;
