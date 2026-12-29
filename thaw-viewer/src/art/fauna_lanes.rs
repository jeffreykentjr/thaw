//! Room between animals of one kind that walk or chase close together.
//!
//! The simulator keeps none, so a herd after one scientist runs along one
//! line. Each animal here takes a lane across the way the herd is heading,
//! in the left-to-right order it already had. It moves over only as it
//! walks, so no hooves slide, and comes back to its recorded path as it
//! reaches a scientist or a building, so a strike lands where the simulator
//! says. The table uses frames up to its own tick and never a later one.

use std::any::Any;
use std::collections::BTreeMap;

use bevy::prelude::*;

use super::fauna_spacing::AXIS;
use crate::overlay_fog::FogView;
use crate::replay::{
    ChangeList, DerivedTable, EpisodeInfo, FaunaFrame, Frame, MapData, Replay, ReplayRes,
};

/// World units between two lanes: a body, 13 across, and a gap.
const LANE: f32 = 17.0;
/// Two animals this far apart along the way they head need no lanes.
const NOSE_TO_TAIL: f32 = 36.0;
/// World units an animal walks to cover most of the way to its lane.
const SETTLE: f32 = 25.0;
/// The most it moves over for each unit it walks, and the most it stands
/// off its path for each unit left to a scientist or a building.
const SLOPE: f32 = 0.35;
/// The simulator strikes anyone within this distance.
const CONTACT: f32 = 5.0;
/// With a scientist nearer than this, bodies touch: an animal takes no more
/// room then, so nobody running out of a herd sends one round to their other
/// side.
const AMONG: f32 = 26.0;
/// World units over which the herd's heading follows a turn.
const TURN: f32 = 30.0;
/// How much of its recent walking must be one way for a herd to be headed
/// anywhere. One that mills about keeps the room it has.
const HEADED: f32 = 0.5;
/// An animal that moves farther than this in a tick was put there.
const JUMP: f32 = 12.0;
/// Ticks in which an animal that stops to feed gives up its lane.
const FEED_EASE: f32 = 6.0;

#[derive(Clone, Copy, Debug, PartialEq)]
struct Lane {
    tick: u64,
    at: Vec2,
    way: Vec2,
    offset: Vec2,
}

#[derive(Clone, Default)]
pub(super) struct Lanes(BTreeMap<u32, ChangeList<Lane>>);

fn walks_with_others(f: &FaunaFrame) -> bool {
    !matches!(f.kind.as_str(), "leviathan" | "stalker")
}

fn feeding(f: &FaunaFrame) -> bool {
    matches!(f.state.as_str(), "feeding" | "foraging")
}

/// The places across the way for animals already in order, given as (along,
/// across): the least move that leaves each pair the room it needs.
fn spread(places: &[(f32, f32)]) -> Vec<f32> {
    let mut out: Vec<f32> = places.iter().map(|p| p.1).collect();
    for _ in 0..24 {
        for i in 0..places.len() {
            for j in i + 1..places.len() {
                let along = (places[i].0 - places[j].0) / NOSE_TO_TAIL;
                let short = LANE * (1.0 - along * along).max(0.0) - (out[j] - out[i]);
                if short > 0.0 {
                    out[i] -= short * 0.5;
                    out[j] += short * 0.5;
                }
            }
        }
    }
    out
}

fn scientists(frame: &Frame) -> impl Iterator<Item = Vec2> + '_ {
    let place = |a: &crate::replay::AgentFrame| Some(Vec2::new(a.x?, a.y?));
    frame.agents.iter().filter_map(place)
}

/// How far off its path an animal at `at` may stand: nothing within reach of
/// a scientist or a building.
fn allowed(frame: &Frame, at: Vec2) -> f32 {
    let buildings = frame.structures.iter().map(|s| Vec2::new(s.x, s.y));
    scientists(frame)
        .chain(buildings)
        .map(|p| (at.distance(p) - CONTACT).max(0.0) * SLOPE)
        .fold(f32::MAX, f32::min)
}

impl DerivedTable for Lanes {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, frame: &Frame) {
        struct Walker<'a> {
            f: &'a FaunaFrame,
            at: Vec2,
            walked: f32,
            ticks: f32,
            old: Option<Lane>,
            way: Vec2,
            wanted: Option<Vec2>,
            herd: usize,
        }
        let mut herd: Vec<Walker> = frame
            .fauna
            .iter()
            .filter(|f| walks_with_others(f))
            .map(|f| {
                let at = Vec2::new(f.x, f.y);
                let old = self
                    .0
                    .get(&f.id)
                    .and_then(ChangeList::last)
                    .copied()
                    .filter(|l| {
                        let ticks = frame.tick.saturating_sub(l.tick).max(1) as f32;
                        ticks <= 6.0 && l.at.distance(at) <= JUMP * ticks
                    });
                let moved = old.map_or(Vec2::ZERO, |l| at - l.at);
                let walked = moved.length();
                let way = old.map_or(Vec2::ZERO, |l| l.way);
                let way = way.lerp(
                    moved.normalize_or_zero(),
                    if way == Vec2::ZERO {
                        1.0
                    } else {
                        1.0 - (-walked / TURN).exp()
                    },
                );
                Walker {
                    f,
                    at,
                    walked,
                    ticks: old.map_or(1.0, |l| (frame.tick - l.tick).max(1) as f32),
                    old,
                    way,
                    wanted: None,
                    herd: usize::MAX,
                }
            })
            .collect();
        herd.sort_unstable_by_key(|w| w.f.id);
        // Those of one kind within reach of each other, and of each other's
        // neighbors, are one herd.
        for i in 0..herd.len() {
            if herd[i].herd != usize::MAX || feeding(herd[i].f) {
                continue;
            }
            herd[i].herd = i;
            let mut members = vec![i];
            let mut next = 0;
            while next < members.len() {
                let a = members[next];
                next += 1;
                for b in 0..herd.len() {
                    if herd[b].herd == usize::MAX
                        && !feeding(herd[b].f)
                        && herd[b].f.kind == herd[a].f.kind
                        && herd[b].at.distance(herd[a].at) < NOSE_TO_TAIL
                    {
                        herd[b].herd = i;
                        members.push(b);
                    }
                }
            }
            let new = members.iter().all(|&k| herd[k].old.is_none());
            let sum: Vec2 = members.iter().map(|&k| herd[k].way).sum();
            let across = if new {
                // First seen together, before any of them has walked.
                AXIS
            } else if sum.length() > HEADED * members.len() as f32 {
                sum.normalize().perp()
            } else {
                continue;
            };
            let along = -across.perp();
            let drawn = |k: usize| {
                let w: &Walker = &herd[k];
                w.at + w.old.map_or(Vec2::ZERO, |l| l.offset)
            };
            let tie = if AXIS.dot(across) < 0.0 { -1.0 } else { 1.0 };
            members.sort_by(|&a, &b| {
                let apart = across.dot(drawn(a) - drawn(b));
                if apart.abs() > 0.01 {
                    apart.total_cmp(&0.0)
                } else {
                    (herd[a].f.id as f32 * tie).total_cmp(&(herd[b].f.id as f32 * tie))
                }
            });
            let places: Vec<(f32, f32)> = members
                .iter()
                .map(|&k| (along.dot(herd[k].at), across.dot(herd[k].at)))
                .collect();
            for (&k, (to, from)) in members.iter().zip(spread(&places).iter().zip(&places)) {
                herd[k].wanted = Some(across * (to - from.1));
            }
        }
        for w in &herd {
            let before = w.old.map_or(Vec2::ZERO, |l| l.offset);
            let wanted = w
                .wanted
                .unwrap_or(if feeding(w.f) { Vec2::ZERO } else { before });
            let offset = if w.old.is_none() {
                wanted
            } else if feeding(w.f) {
                before * (-w.ticks / FEED_EASE).exp()
            } else {
                let gain = 1.0 - (-w.walked / SETTLE).exp();
                before + ((wanted - before) * gain).clamp_length_max(w.walked * SLOPE)
            };
            let among = scientists(frame).any(|p| p.distance(w.at) < AMONG);
            let offset = if among && w.old.is_some() {
                offset.clamp_length_max(before.length())
            } else {
                offset
            };
            self.0.entry(w.f.id).or_default().set(
                frame.tick,
                Lane {
                    tick: frame.tick,
                    at: w.at,
                    way: w.way,
                    offset: offset.clamp_length_max(allowed(frame, w.at)),
                },
            );
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        for list in self.0.values_mut() {
            list.truncate_from(tick);
        }
    }

    fn clear(&mut self) {
        self.0.clear();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Lanes>();
}

/// The step from the recorded place of animal `id` to its lane, narrowed
/// where a rock, a plant or the station leaves no room. Only for a view that
/// may follow every animal it has frames for: a seat's own, or one without
/// fog.
pub(crate) fn step(replay: &Replay, fog: &FogView, id: u32, tick: f32) -> Vec2 {
    let Some(list) = replay.table::<Lanes>().and_then(|t| t.0.get(&id)) else {
        return Vec2::ZERO;
    };
    let sample = replay.sample(tick);
    let at = |i: usize| {
        let tick = replay.frames.get(i)?.tick;
        list.at(tick).copied()
    };
    let Some(a) = at(sample.a) else {
        return Vec2::ZERO;
    };
    let b = at(sample.b)
        .filter(|b| b.tick > a.tick && b.at.distance(a.at) <= JUMP * (b.tick - a.tick) as f32)
        .unwrap_or(a);
    let offset = a.offset.lerp(b.offset, sample.alpha);
    if offset == Vec2::ZERO {
        return offset;
    }
    let at = a.at.lerp(b.at, sample.alpha);
    offset.clamp_length_max(crate::agents::walk::room_beside(
        replay,
        fog,
        at,
        offset.normalize(),
    ))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::AgentFrame;
    use serde_json::json;

    const BODY: Vec2 = Vec2::new(33.0, 13.0);

    /// Below 1, two bodies side by side and headed `way` are in each other.
    fn clearance(apart: Vec2, way: Vec2) -> f32 {
        (Vec2::new(apart.dot(way), apart.dot(way.perp())) / BODY).length()
    }

    /// The herd of the blight at Glass Basin, run by the simulator's rule:
    /// straight at the scientist, stopping within reach.
    fn chase(ticks: u64, scientist: impl Fn(u64) -> Vec2) -> Replay {
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        replay.register::<Lanes>();
        let mut herd = [
            Vec2::new(356.6, -102.0),
            Vec2::new(349.9, -95.5),
            Vec2::new(356.2, -94.4),
        ];
        for tick in 0..ticks {
            let to = scientist(tick);
            let mut attacking = [false; 3];
            for (at, near) in herd.iter_mut().zip(&mut attacking) {
                let left = to - *at;
                *near = left.length() <= CONTACT;
                if !*near && tick > 0 {
                    *at += left.clamp_length_max(2.8);
                }
            }
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    x: Some(to.x),
                    y: Some(to.y),
                    ..default()
                }],
                fauna: (0..3)
                    .map(|k| FaunaFrame {
                        id: 141 + k as u32,
                        kind: "grazer".into(),
                        state: if attacking[k] { "attacking" } else { "hunting" }.into(),
                        x: herd[k].x,
                        y: herd[k].y,
                        ..default()
                    })
                    .collect(),
                ..default()
            });
        }
        replay
    }

    fn drawn(replay: &Replay, tick: f32) -> Vec<Vec2> {
        let fog = FogView::default();
        replay
            .fauna_at(tick)
            .into_iter()
            .map(|(f, p)| p + step(replay, &fog, f.id, tick))
            .collect()
    }

    #[test]
    fn a_chasing_herd_runs_side_by_side_and_strikes_from_its_recorded_place() {
        // The scientist runs across their way, then stands.
        let route = |t: u64| Vec2::new(-150.0, -60.0) + Vec2::Y * t.min(120) as f32 * 2.0;
        let replay = chase(260, route);
        let mut order: Option<Vec<usize>> = None;
        let mut overlapped = false;
        let mut struck = 0;
        for half in 2..510 {
            let tick = half as f32 * 0.5;
            let (before, now) = (drawn(&replay, tick - 0.5), drawn(&replay, tick));
            let raw = replay.fauna_at(tick);
            let raw_before = replay.fauna_at(tick - 0.5);
            let person = replay.agent_position(0, tick).unwrap();
            let way = (person - raw[0].1).normalize_or_zero();
            let left = raw
                .iter()
                .map(|(_, p)| p.distance(person))
                .fold(f32::MAX, f32::min);
            for k in 0..3 {
                let walked = raw[k].1 - raw_before[k].1;
                let hop = (now[k] - before[k] - walked).length();
                assert!(hop <= 1.1, "{tick}: animal {k} hops {hop}");
                if raw[k].0.state == "attacking" {
                    struck += 1;
                    assert!(
                        now[k].distance(raw[k].1) < 1e-3,
                        "{tick}: strikes from off its place"
                    );
                }
            }
            if tick < 30.0 || left < 75.0 {
                continue;
            }
            for (a, b) in [(0, 1), (0, 2), (1, 2)] {
                overlapped |= clearance(raw[a].1 - raw[b].1, way) < 0.5;
                let gap = clearance(now[a] - now[b], way);
                assert!(gap > 0.95, "{tick}: {a} and {b} are in each other, {gap}");
            }
            let mut across: Vec<usize> = vec![0, 1, 2];
            across.sort_by(|&a, &b| way.perp().dot(now[a]).total_cmp(&way.perp().dot(now[b])));
            assert_eq!(
                *order.get_or_insert(across.clone()),
                across,
                "{tick}: crossed"
            );
        }
        assert!(overlapped, "the recorded paths leave them no room");
        assert!(struck > 0, "nobody was struck");
    }

    #[test]
    fn nobody_running_out_of_a_herd_sends_an_animal_round_them() {
        let start = Vec2::new(300.0, -90.0);
        // Struck where they stand, then off through the herd and away.
        let replay = chase(200, |t| start + Vec2::X * t.saturating_sub(60) as f32 * 4.0);
        let mut fanned = false;
        for tick in 60..200 {
            let person = replay.agent_position(0, tick as f32).unwrap();
            for ((f, p), shown) in replay
                .fauna_at(tick as f32)
                .iter()
                .zip(drawn(&replay, tick as f32))
            {
                let off = shown.distance(*p);
                fanned |= off > 10.0;
                assert!(
                    p.distance(person) > AMONG || off < 1e-3,
                    "{tick}: {} moves {off} aside in among them",
                    f.id
                );
            }
        }
        assert!(fanned, "they never took their lanes again");
    }

    #[test]
    fn lanes_come_from_frames_already_seen_and_survive_a_rewind() {
        let replay = chase(120, |_| Vec2::new(0.0, 0.0));
        let turned = chase(120, |t| Vec2::new(0.0, if t > 60 { 400.0 } else { 0.0 }));
        assert_eq!(drawn(&replay, 60.0), drawn(&turned, 60.0));
        assert_ne!(drawn(&replay, 100.0), drawn(&turned, 100.0));
        let mut again = replay.clone();
        let last = again.frames[80].clone();
        again.push_frame(last);
        assert_eq!(drawn(&again, 80.0), drawn(&replay, 80.0));
    }

    #[test]
    fn a_lane_narrows_past_a_plant_and_opens_again() {
        let mut replay = chase(130, |_| Vec2::new(0.0, 0.0));
        replay.map = serde_json::from_value(json!({
            "zones": [
                {"id": 100, "name": "Station Nansen", "x": -900.0, "y": 0.0, "is_outpost": true},
                {"id": 101, "name": "Glass Basin", "x": 200.0, "y": -40.0}
            ],
            "resources": [
                {"id": 1, "zone_id": 101, "resource_type": "xenoflora_sample", "x": 200.0, "y": -40.0}
            ]
        }))
        .unwrap();
        let node = &replay.map.resources[0];
        let plant = super::super::iso_geothermal_site::colony_placement(&replay, node, |_| 0.0)
            .unwrap()
            .translation
            .xz();
        let free = chase(130, |_| Vec2::new(0.0, 0.0));
        let mut narrowed = false;
        for half in 20..250 {
            let tick = half as f32 * 0.5;
            let now = drawn(&replay, tick);
            narrowed |= now != drawn(&free, tick);
            for (k, ((_, path), p)) in replay.fauna_at(tick).iter().zip(&now).enumerate() {
                let near = path.distance(plant).min(16.0);
                assert!(
                    p.distance(plant) >= near - 0.1,
                    "{tick}: {k} is pushed into the plant"
                );
            }
        }
        assert!(narrowed, "the plant is out of their way");
    }

    /// Follow every herd through the recorded shifts in the folder
    /// `THAW_TURN_PLAYS`. Fails on a hop, a strike from off the recorded
    /// place, or a lane that leads into something solid.
    #[test]
    #[cfg(not(target_arch = "wasm32"))]
    #[ignore = "reads recorded shifts from THAW_TURN_PLAYS"]
    fn no_herd_in_the_recorded_shifts_overlaps_or_hops() {
        let mut plays: Vec<_> = std::fs::read_dir(std::env::var("THAW_TURN_PLAYS").unwrap())
            .unwrap()
            .map(|e| e.unwrap().path())
            .filter(|p| p.extension().is_some_and(|e| e == "jsonl"))
            .collect();
        plays.sort();
        let next = std::sync::atomic::AtomicUsize::new(0);
        let total = std::sync::atomic::AtomicUsize::new(0);
        let order = std::sync::atomic::Ordering::Relaxed;
        std::thread::scope(|scope| {
            for _ in 0..8 {
                scope.spawn(|| {
                    while let Some(path) = plays.get(next.fetch_add(1, order)) {
                        total.fetch_add(follow(path), order);
                    }
                });
            }
        });
        assert_eq!(total.into_inner(), 0);
    }

    #[cfg(not(target_arch = "wasm32"))]
    fn follow(path: &std::path::Path) -> usize {
        use crate::seat::{link, model, state};
        {
            let text = std::fs::read_to_string(path).unwrap();
            let mut seat = state::SeatState::new(true);
            let mut replay = Replay::default();
            let mut world = model::SeatWorld::default();
            for message in link::parse_capture(&text).unwrap() {
                match seat.apply(message) {
                    state::Change::NewSession => {
                        (replay, world) = model::replay_from_hello(seat.hello.as_ref().unwrap());
                        replay.register::<Lanes>();
                        replay.register::<crate::fx::beats::BeatTable>();
                        replay.register::<crate::art::presence::Cuts>();
                        replay.register::<crate::agents::spots::Spots>();
                    }
                    state::Change::View(view) => {
                        model::grow_nodes(&mut replay, &view.obs);
                        let hello = seat.hello.as_ref().unwrap();
                        let (frame, _) = model::frames_from_view(
                            &replay, &mut world, hello, view.tick, &view.obs,
                        );
                        replay.push_frame(frame);
                    }
                    _ => {}
                }
            }
            let fog = FogView::default();
            let (mut hop, mut worst, mut strikes, mut inside) = ((0.0, 0.0), (9.0, 0.0), 0, 0);
            let (mut herd_ticks, mut tight, mut raw_tight) = (0, 0, 0);
            let mut previous: BTreeMap<u32, (Vec2, Vec2)> = BTreeMap::new();
            let end = replay.frames.last().map_or(0, |f| f.tick) * 2;
            for half in 0..=end {
                let tick = half as f32 * 0.5;
                let Some(frame) = replay.try_frame(tick) else {
                    continue;
                };
                let mut now = BTreeMap::new();
                let walkers: Vec<_> = replay
                    .fauna_at(tick)
                    .into_iter()
                    .filter(|(f, _)| walks_with_others(f) && !feeding(f))
                    .collect();
                for (f, p) in &walkers {
                    let off = step(&replay, &fog, f.id, tick);
                    if let Some((q, before)) = previous.get(&f.id)
                        && q.distance(*p) < JUMP
                    {
                        let moved = (off - *before).length();
                        if moved > hop.0 {
                            hop = (moved, tick);
                        }
                    }
                    if f.state == "attacking" && off.length() > 0.01 && allowed(frame, *p) < 0.01 {
                        strikes += 1;
                    }
                    if off.length() > 0.01 {
                        let side = off.normalize();
                        inside += usize::from(
                            crate::agents::walk::room_beside(&replay, &fog, *p, side)
                                < off.length() - 0.01,
                        );
                    }
                    now.insert(f.id, (*p, off));
                }
                for (i, (f, p)) in walkers.iter().enumerate() {
                    for (g, q) in &walkers[i + 1..] {
                        if f.kind != g.kind || p.distance(*q) >= NOSE_TO_TAIL {
                            continue;
                        }
                        let way = |id: u32| {
                            let list = &replay.table::<Lanes>().unwrap().0[&id];
                            list.at(frame.tick).map_or(Vec2::ZERO, |l| l.way)
                        };
                        let way = way(f.id) + way(g.id);
                        if way.length() <= 2.0 * HEADED {
                            continue;
                        }
                        let way = way.normalize();
                        let gap = clearance(p + now[&f.id].1 - q - now[&g.id].1, way);
                        herd_ticks += 1;
                        tight += usize::from(gap < 0.95);
                        raw_tight += usize::from(clearance(p - q, way) < 0.95);
                        let free = allowed(frame, *p).min(allowed(frame, *q)) > 20.0;
                        if free && gap < worst.0 {
                            worst = (gap, tick);
                        }
                    }
                }
                previous = now;
            }
            if herd_ticks > 0 {
                println!(
                    "{}: pairs {herd_ticks}, overlapping {raw_tight} -> {tight}, closest in the \
                     open {worst:?}, fastest shift {hop:?} in half a tick, off at a strike \
                     {strikes}, into something {inside}",
                    path.file_stem().unwrap().to_string_lossy()
                );
            }
            strikes + inside + usize::from(hop.0 > 1.6)
        }
    }
}
