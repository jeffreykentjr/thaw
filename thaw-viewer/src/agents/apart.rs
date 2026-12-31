//! The last step that keeps two drawn suits out of each other.
//!
//! The spread at a shared spot and the sidestep of a passing pair
//! (`art::avoidance`) are each worked out from one moment, so a teammate who
//! overtakes on a bend, or who sets off just as another arrives, can still be
//! drawn through someone. Here each suit carries a step from its place that
//! holds from tick to tick: whoever is walking gives way to whoever stands,
//! goes round on the side they are already on, and comes back once there is
//! room. A suit at its work keeps its place. A suit that passes close under a
//! bank keeps far enough from it for its arms and load.
//!
//! Each tick's step depends on the frames up to that tick, never on a later
//! one, as `art::places` does for the animals. Only the drawing moves.

use std::any::Any;
use std::collections::BTreeMap;
use std::sync::{Mutex, MutexGuard, PoisonError};

use bevy::prelude::*;

use crate::art::iso_surface::visible_ground_height;
use crate::art::{avoidance, motion_plan, places::Solids, regions, station_layout};
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

/// The room between two suits' middles when both stand.
const GAP: f32 = avoidance::PAIR_GAP;
/// How much more a suit in a run needs before and behind it, and beside it.
const STRIDE: f32 = 1.6;
const SWING: f32 = 0.6;
/// The speed of a full run, units a tick.
const RUN: f32 = 3.0;
/// A suit slower than this has come to its work.
const SETTLED: f32 = 0.3;
/// A place that moves farther than this in a tick was jumped to.
const JUMP: f32 = 12.0;
/// The most a step grows in a tick, and how fast it is given back.
const ASIDE: f32 = 3.0;
const RETURN: f32 = 0.45;
/// The most ground a suit covers in a tick, going round something at a run.
const PACE: f32 = 6.5;
/// How many ticks before they meet two that run at each other start round.
const AHEAD: f32 = 2.0;
/// The most a standing suit shuffles in a tick.
const SHUFFLE: f32 = 0.25;
/// Room a suit keeps from what stands on the map.
const BODY: f32 = 5.0;

/// A suit's step at one tick, and the place it is a step from.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Step {
    tick: u64,
    off: Vec2,
    base: Vec2,
    /// The part of it that keeps the suit off a bank.
    bank: Vec2,
    /// That part with what the suit has yet to run to be there.
    shift: Vec2,
}

impl Step {
    /// Whether the suit is still running to where its way went.
    fn late(&self) -> bool {
        self.shift.distance_squared(self.bank) > 1e-4
    }
}

#[derive(Clone, Default)]
struct Inner {
    steps: BTreeMap<usize, ChangeList<Step>>,
    upto: Option<u64>,
    /// How this view reads the frames, and the scenery it was worked out in.
    view: (bool, bool, Option<usize>, u64),
    restarts: u64,
}

/// One suit while its step is worked out.
#[derive(Clone, Copy, Debug)]
struct Suit {
    k: usize,
    base: Vec2,
    bank: Vec2,
    shift: Vec2,
    off: Vec2,
    was: Vec2,
    moving: Vec2,
    free: bool,
    fresh: bool,
    /// How near the scenery its own place is.
    room: f32,
}

impl Suit {
    fn at(&self) -> Vec2 {
        self.base + self.off
    }
}

/// The step that keeps a suit's arms and load out of a bank beside `at`: away
/// from ground that stands higher than its thigh within its reach.
fn off_bank(at: Vec2, ground: &dyn Fn(Vec2) -> f32) -> Vec2 {
    const REACH: f32 = 5.8;
    const THIGH: f32 = 3.2;
    const MOST: f32 = 4.0;
    let mut off = Vec2::ZERO;
    for _ in 0..3 {
        let foot = ground(at + off);
        let push = (0..12)
            .map(|k| {
                let way = Vec2::from_angle(k as f32 * std::f32::consts::TAU / 12.0);
                let over = ground(at + off + way * REACH) - foot - THIGH;
                -way * over.clamp(0.0, 2.0 * MOST) * 0.5
            })
            .sum::<Vec2>();
        if push == Vec2::ZERO {
            break;
        }
        off = (off + push).clamp_length_max(MOST);
    }
    off
}

/// The step that gives a suit standing at `at` the most room for its arms
/// from what is beside it, up to all they need.
fn arms_room(walls: &Solids, at: Vec2) -> Vec2 {
    const ROOM: f32 = 7.8;
    const RINGS: usize = 10;
    const RING: f32 = 0.25;
    let near = walls.along(at, at, ROOM + RINGS as f32 * RING);
    let room = |p: Vec2| {
        near.iter()
            .map(|(wall, r)| p.distance(*wall) - r)
            .fold(ROOM, f32::min)
    };
    let (mut best, mut most) = (Vec2::ZERO, room(at));
    for ring in 1..=RINGS {
        if most >= ROOM {
            break;
        }
        for k in 0..24 {
            let off =
                Vec2::from_angle(k as f32 * std::f32::consts::TAU / 24.0) * (ring as f32 * RING);
            let has = room(at + off);
            // Worth the walk, so that it settles.
            if has > most + 0.1 {
                (best, most) = (off, has);
            }
        }
    }
    best
}

/// Where a suit at `was` is after running at most `most` toward `to`, round
/// what stands between.
fn run(walls: &Solids, was: Vec2, to: Vec2, most: f32, room: f32) -> Vec2 {
    let step = to - was;
    if step.length() <= most {
        return to;
    }
    let way = step.normalize();
    let mut at = was + way * most;
    for _ in 0..4 {
        let mut clear = true;
        for (wall, r) in walls.along(was, at, room) {
            let along = (wall - was).dot(way).clamp(0.0, most);
            let out = was + way * along - wall;
            let deep = r + room - (at - wall).length().min(out.length());
            if deep > 0.01 {
                clear = false;
                // Round it on the side it is already nearer.
                let side = way.perp() * if out.dot(way.perp()) < 0.0 { -1.0 } else { 1.0 };
                at = was + (at + side * deep - was).clamp_length_max(most);
            }
        }
        if clear {
            break;
        }
    }
    // Never left inside one, even where that costs it ground.
    for (wall, r) in walls.along(at, at, room) {
        let out = at - wall;
        at += out.normalize_or(way.perp()) * (r + room - out.length()).max(0.0);
    }
    at
}

/// How far apart two suits must be along `way`.
fn need(a: &Suit, b: &Suit, way: Vec2) -> f32 {
    let reach = |s: &Suit| {
        let run = (s.moving.length() / RUN).min(1.0);
        let along = s.moving.normalize_or_zero().dot(way).abs();
        run * (SWING + (STRIDE - SWING) * along)
    };
    GAP + reach(a) + reach(b)
}

/// How much of its step a suit can keep with nothing solid between it and its
/// way. On the far side of a rock it could not get back.
fn same_side(walls: &Solids, s: &Suit) -> f32 {
    let far = s.off.length();
    let way = s.off.normalize_or_zero();
    let mut most = far;
    for (wall, r) in walls.along(s.base, s.at(), s.room) {
        let to = wall - s.base;
        let along = to.dot(way);
        let half = (r + s.room).powi(2) - to.perp_dot(way).powi(2);
        if along > 0.0 && along < far && half > 0.0 {
            most = most.min((along - half.sqrt()).max(0.0));
        }
    }
    if far > 0.0 { most / far } else { 1.0 }
}

/// Give every suit room, from its last step.
fn part(suits: &mut [Suit], walls: &Solids) {
    for s in suits.iter_mut().filter(|s| s.free && !s.fresh) {
        s.off -= s.off.clamp_length_max(RETURN);
    }
    for _ in 0..24 {
        let mut settled = true;
        for i in 0..suits.len() {
            for j in i + 1..suits.len() {
                let (a, b) = (suits[i], suits[j]);
                if !a.free && !b.free {
                    continue;
                }
                // Two that run at each other start round before they meet.
                let going = a.moving - b.moving;
                let now = a.at() - b.at();
                let both = a.moving.length().min(b.moving.length()) > RUN * 0.5;
                let soon = if both && going.length_squared() > 0.01 {
                    (-now.dot(going) / going.length_squared()).clamp(0.0, AHEAD)
                } else {
                    0.0
                };
                let between = now + going * soon;
                let apart = Vec2::splat(-std::f32::consts::FRAC_1_SQRT_2);
                let away = between.try_normalize().unwrap_or(apart);
                let short = need(&a, &b, away) - between.length();
                if short <= 0.01 {
                    continue;
                }
                settled = false;
                // One coming straight at the other slides round it, to the
                // side it is on, or to its right when it is on neither.
                let into = (-going.dot(away) / RUN).clamp(0.0, 1.0);
                let across = going.normalize_or_zero().perp();
                let side = if between.dot(across) > 0.5 { 1.0 } else { -1.0 };
                let way = (away + across * side * into).normalize_or(away);
                let step = way * short * 0.7;
                let faster = (0.5 + (a.moving.length() - b.moving.length()) / 1.2).clamp(0.0, 1.0);
                let share = match (a.free, b.free) {
                    (true, false) => 1.0,
                    (false, true) => 0.0,
                    _ => faster,
                };
                suits[i].off += step * share;
                suits[j].off -= step * (1.0 - share);
            }
        }
        for s in suits.iter_mut().filter(|s| s.free && s.off != Vec2::ZERO) {
            s.off *= same_side(walls, s);
            let at = s.at();
            for (wall, r) in walls.along(at, at, s.room) {
                let out = s.at() - wall;
                let deep = r + s.room - out.length();
                if deep > 0.01 {
                    s.off += out.normalize_or(Vec2::X) * deep;
                }
            }
        }
        if settled {
            break;
        }
    }
    for s in suits.iter_mut().filter(|s| !s.fresh) {
        let most = ASIDE.max(s.moving.length());
        s.off = s.was + (s.off - s.was).clamp_length_max(most);
    }
}

impl Inner {
    fn forget(&mut self) {
        self.steps.clear();
        self.upto = None;
    }

    fn last(&self, k: usize) -> Option<Step> {
        self.steps.get(&k)?.last().copied()
    }

    fn advance(
        &mut self,
        replay: &Replay,
        fog: &FogView,
        until: usize,
        ground: &dyn Fn(Vec2) -> f32,
    ) {
        let ahead = motion_plan::may_look_ahead(fog);
        // The crew's ways change once the station's own model is in.
        let layout = station_layout::revision(replay);
        let view = (ahead, fog.on, fog.focus, layout);
        let restarts = replay.memo.restarts();
        if self.view != view || self.restarts != restarts {
            self.forget();
            (self.view, self.restarts) = (view, restarts);
        }
        let from = self
            .upto
            .map_or(0, |t| replay.frames.partition_point(|f| f.tick <= t));
        let walls = replay.memo.walls();
        for index in from..=until.min(replay.frames.len().saturating_sub(1)) {
            let frame = &replay.frames[index];
            self.upto = Some(frame.tick);
            let tick = frame.tick as f32;
            let drawn: Vec<Option<Vec2>> = (0..frame.agents.len())
                .map(|k| {
                    let p = avoidance::takes_part(fog, k)
                        .then(|| replay.agent_position(k, tick))
                        .flatten()?;
                    Some(super::drawn_base(replay, fog, k, tick, p, ahead))
                })
                .collect();
            let mut suits: Vec<Suit> = Vec::new();
            for (k, base) in drawn.iter().enumerate() {
                let Some(base) = *base else { continue };
                let last = self.last(k).filter(|s| s.tick + 6 >= frame.tick);
                // One that has stopped also shuffles back to work with both arms.
                let bank = match last {
                    Some(s) if s.base.distance(base) < 0.05 => {
                        let more = arms_room(&walls, base + s.bank);
                        (s.bank + more.clamp_length_max(SHUFFLE)).clamp_length_max(4.0)
                    }
                    // It gives that back as it walks off.
                    Some(s) if s.base.distance(base) < JUMP => {
                        let bank = off_bank(base, ground);
                        let left = (s.bank - bank).length() - 2.0 * SHUFFLE;
                        bank + (s.bank - bank).clamp_length_max(left.max(0.0))
                    }
                    _ => off_bank(base, ground),
                };
                let ticks = last.map_or(1, |s| frame.tick - s.tick).max(1) as f32;
                let last = last.filter(|s| s.base.distance(base) < JUMP * 2.0 * ticks);
                // The way round a crowded spot can change sides in a tick.
                // The suit runs there.
                let room = walls
                    .along(base, base, BODY)
                    .iter()
                    .map(|(at, r)| at.distance(base) - r)
                    .fold(BODY, f32::min)
                    .max(0.0);
                let shift = last.map_or(bank, |s| {
                    let was = s.base + s.shift;
                    run(&walls, was, base + bank, PACE * ticks, room) - base
                });
                let moving = last.map_or(Vec2::ZERO, |s| (base + shift - s.base - s.shift) / ticks);
                suits.push(Suit {
                    k,
                    base: base + shift,
                    bank,
                    shift,
                    off: last.map_or(Vec2::ZERO, |s| s.off - s.shift),
                    was: last.map_or(Vec2::ZERO, |s| s.off - s.shift),
                    moving,
                    // The recording starts a job while the suit still walks up.
                    free: (avoidance::work_at(replay, k, tick) == 0.0 || moving.length() > SETTLED)
                        && !motion_plan::rising(replay, k, tick, ahead),
                    fresh: last.is_none(),
                    room,
                });
            }
            part(&mut suits, &walls);
            for s in suits {
                self.steps.entry(s.k).or_default().set(
                    frame.tick,
                    Step {
                        tick: frame.tick,
                        off: s.off + s.shift,
                        base: s.base - s.shift,
                        bank: s.bank,
                        shift: s.shift,
                    },
                );
            }
        }
    }
}

/// The table: filled for the playhead by `keep_apart`, since what a view
/// shows and the scenery on the map are only known then.
#[derive(Default)]
pub(crate) struct Apart(Mutex<Inner>);

impl Apart {
    fn inner(&self) -> MutexGuard<'_, Inner> {
        self.0.lock().unwrap_or_else(PoisonError::into_inner)
    }
}

impl DerivedTable for Apart {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, _: &Frame) {}

    fn truncate_from(&mut self, tick: u64) {
        let mut inner = self.inner();
        for list in inner.steps.values_mut() {
            list.truncate_from(tick);
        }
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
        Box::new(Apart(Mutex::new(self.inner().clone())))
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(crate) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Apart>();
}

/// Work out the steps up to the playhead, before anything asks for a place.
pub(crate) fn keep_apart(replay: Res<ReplayRes>, pb: Res<Playback>, fog: Res<FogView>) {
    if !replay.frames.is_empty() {
        let known: Vec<_> = regions::regions(&replay)
            .into_iter()
            .filter(|r| regions::region_known(&fog, r.zone))
            .collect();
        fill(&replay, &fog, pb.tick, &|p| {
            visible_ground_height(p, &known, &replay)
        });
    }
}

fn fill(replay: &Replay, fog: &FogView, tick: f32, ground: &dyn Fn(Vec2) -> f32) {
    if let Some(table) = replay.table::<Apart>() {
        table
            .inner()
            .advance(replay, fog, replay.sample(tick).b, ground);
    }
}

/// Scientist `k`'s step at `tick` from `base`, where it would be drawn; none
/// before the table reaches it.
pub(super) fn step(replay: &Replay, fog: &FogView, k: usize, tick: f32, base: Vec2) -> Vec2 {
    let Some(table) = replay.table::<Apart>() else {
        return Vec2::ZERO;
    };
    let sample = replay.sample(tick);
    let (a, b) = {
        let inner = table.inner();
        let Some(list) = inner.steps.get(&k) else {
            return Vec2::ZERO;
        };
        let at = |i: usize| {
            let tick = replay.frames.get(i)?.tick;
            list.at(tick).filter(|s| s.tick == tick).copied()
        };
        (at(sample.a), at(sample.b))
    };
    let Some(b) = b else {
        return a.map_or(Vec2::ZERO, |s| s.off);
    };
    let Some(a) = a else {
        return Vec2::ZERO.lerp(b.off, sample.alpha);
    };
    // Where the two ticks draw it now: what the view knows, and so its way,
    // may have changed since the step was worked out.
    let ahead = motion_plan::may_look_ahead(fog);
    let drawn = |tick: f32| {
        let p = replay.agent_position(k, tick)?;
        Some(super::drawn_base(replay, fog, k, tick, p, ahead))
    };
    let (Some(from), Some(to)) = (drawn(a.tick as f32), drawn(b.tick as f32)) else {
        return a.off.lerp(b.off, sample.alpha);
    };
    if from.distance(to) > JUMP * 6.0 {
        // A jump takes its step with it.
        a.off
    } else if a.late() || b.late() || from.distance(to) > PACE {
        // Its way changed sides somewhere in this tick. It runs straight from
        // the one place to the other, wherever between them `base` changes.
        (from + a.off).lerp(to + b.off, sample.alpha) - drawn(tick).unwrap_or(base)
    } else {
        a.off.lerp(b.off, sample.alpha)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::AgentFrame;

    /// Two suits on the paths `a` and `b`, a point a tick.
    fn two(a: impl Fn(u64) -> Vec2, b: impl Fn(u64) -> Vec2, ticks: u64) -> Replay {
        let mut r = Replay::default();
        r.episode.agent_count = 2;
        r.episode.tick_rate = Some(60.0);
        r.register::<crate::agents::spots::Spots>();
        r.register::<Apart>();
        for tick in 0..=ticks {
            let agents = [a(tick), b(tick)]
                .map(|p| AgentFrame {
                    x: Some(p.x),
                    y: Some(p.y),
                    ..default()
                })
                .to_vec();
            r.push_frame(Frame {
                tick,
                agents,
                ..default()
            });
        }
        r
    }

    fn shown(r: &Replay, fog: &FogView, k: usize, t: f32) -> Vec2 {
        let p = r.agent_position(k, t).unwrap();
        crate::agents::visual_position(r, fog, k, t, p)
    }

    /// Where two suits were drawn in the flood recovery, a tick a row from
    /// 124: one sets off as the other runs up, and they pass twice.
    const MET: [[[f32; 2]; 2]; 28] = [
        [[-122.0, -43.0], [-110.6, -11.4]],
        [[-122.0, -43.0], [-111.4, -15.3]],
        [[-122.0, -43.0], [-112.6, -19.4]],
        [[-122.0, -43.0], [-113.9, -23.6]],
        [[-122.1, -43.0], [-115.4, -27.6]],
        [[-122.3, -43.1], [-116.9, -31.6]],
        [[-122.8, -43.4], [-118.6, -35.5]],
        [[-123.6, -43.8], [-120.4, -39.3]],
        [[-124.7, -44.4], [-122.6, -42.7]],
        [[-126.1, -45.2], [-126.0, -44.7]],
        [[-128.0, -46.2], [-129.3, -46.7]],
        [[-130.2, -47.5], [-132.2, -49.1]],
        [[-132.0, -49.0], [-134.4, -52.0]],
        [[-134.1, -51.8], [-135.8, -55.5]],
        [[-135.6, -55.7], [-136.6, -59.2]],
        [[-136.4, -60.0], [-137.3, -62.9]],
        [[-137.2, -64.4], [-137.9, -66.5]],
        [[-137.9, -68.8], [-138.5, -70.0]],
        [[-138.7, -73.2], [-139.1, -73.4]],
        [[-139.6, -77.6], [-139.6, -76.6]],
        [[-140.3, -82.0], [-140.1, -79.7]],
        [[-141.2, -86.4], [-140.6, -82.7]],
        [[-142.0, -90.8], [-141.1, -85.8]],
        [[-142.7, -95.3], [-141.6, -88.8]],
        [[-143.6, -99.7], [-142.1, -91.9]],
        [[-144.4, -104.0], [-142.6, -94.9]],
        [[-144.8, -107.7], [-143.1, -98.0]],
        [[-144.6, -111.1], [-143.6, -101.1]],
    ];

    #[test]
    fn one_who_overtakes_on_a_bend_goes_round() {
        let walls = Solids::default();
        let place = |k: usize, i: usize| Vec2::from_array(MET[i][k]);
        let apart = |i: usize| place(0, i).distance(place(1, i));
        assert!((0..MET.len()).any(|i| apart(i) < 1.0), "they never met");
        let mut off = [Vec2::ZERO; 2];
        for i in 0..MET.len() {
            let mut suits = [0, 1].map(|k| Suit {
                k,
                base: place(k, i),
                bank: Vec2::ZERO,
                shift: Vec2::ZERO,
                off: off[k],
                was: off[k],
                moving: place(k, i) - place(k, i.saturating_sub(1)),
                free: true,
                fresh: i == 0,
                room: BODY,
            });
            part(&mut suits, &walls);
            let gap = suits[0].at().distance(suits[1].at());
            assert!(gap > 9.0, "{gap} apart at {i}");
            for (k, s) in suits.iter().enumerate() {
                assert!(s.off.distance(off[k]) < 5.0, "S{k} jumps at {i}");
                off[k] = s.off;
            }
        }
    }

    #[test]
    fn a_suit_runs_to_the_other_side_of_a_crowd() {
        // Its place on the way round something changes by 15 in one tick.
        let a = |t: u64| Vec2::new(4.0 * t as f32, if t < 30 { 0.0 } else { 15.0 });
        let far = |_: u64| Vec2::new(500.0, 500.0);
        let r = two(a, far, 80);
        let fog = FogView::default();
        fill(&r, &fog, 80.0, &|_| 0.0);
        let mut last = shown(&r, &fog, 0, 0.0);
        for i in 1..=320 {
            let t = i as f32 / 4.0;
            let at = shown(&r, &fog, 0, t);
            let step = at.distance(last);
            assert!(step < PACE / 4.0 + 0.01, "{at} from {last} at {t}");
            last = at;
        }
        assert!((last.y - 15.0).abs() < 0.1, "it never got there: {last}");
    }

    #[test]
    fn a_suit_late_on_its_way_runs_round_a_rock() {
        for aside in [-3.0, 0.5, 4.0] {
            let rock = (Vec2::new(20.0, aside), 6.0);
            let walls = Solids::of(&[rock]);
            let (mut at, to) = (Vec2::ZERO, Vec2::new(45.0, 0.0));
            let mut ticks = 0;
            while at != to {
                let next = run(&walls, at, to, PACE, BODY);
                for i in 0..=8 {
                    let gap = at.lerp(next, i as f32 / 8.0).distance(rock.0) - rock.1;
                    assert!(gap > BODY - 1.6, "{gap} from the rock at {at}");
                }
                at = next;
                ticks += 1;
                assert!(ticks < 16, "it never got round: {at}");
            }
        }
    }

    #[test]
    fn a_suit_that_stops_by_a_crystal_steps_back_for_its_arms() {
        let crystal = (Vec2::new(0.0, 0.0), 6.0);
        let walls = Solids::of(&[crystal]);
        let off = arms_room(&walls, Vec2::new(12.0, 0.0));
        assert!((off - Vec2::new(2.0, 0.0)).length() < 0.3, "{off}");
        assert_eq!(arms_room(&walls, Vec2::new(14.0, 0.0)), Vec2::ZERO);
        // Halfway between two of them it does what it can, and settles.
        let walls = Solids::of(&[crystal, (Vec2::new(23.0, 0.0), 6.0)]);
        let mut at = Vec2::new(10.5, 0.0);
        let gap = |p: Vec2| p.length().min(p.distance(Vec2::new(23.0, 0.0))) - 6.0;
        let before = gap(at);
        for _ in 0..60 {
            at += arms_room(&walls, at).clamp_length_max(SHUFFLE);
        }
        assert!(gap(at) > before + 0.5, "{at}");
        assert_eq!(arms_room(&walls, at), Vec2::ZERO, "it never settles: {at}");
    }

    #[test]
    fn a_suit_at_rest_keeps_its_step_while_it_settles_and_walks_off_smoothly() {
        // It drifts by a hair as it stops, as an eased path does.
        let a = |t: u64| match t {
            0..=40 => Vec2::new(20.0 + 1e-5 * t as f32, 0.0),
            _ => Vec2::new(20.0 + 3.0 * (t - 40) as f32, 0.0),
        };
        let far = |_: u64| Vec2::new(500.0, 500.0);
        let r = two(a, far, 60);
        let walls = Solids::of(&[(Vec2::new(8.0, 0.0), 6.0)]);
        r.memo.put_up(walls, false);
        let fog = FogView::default();
        fill(&r, &fog, 60.0, &|_| 0.0);
        let mut last = shown(&r, &fog, 0, 0.0);
        for t in 1..=60 {
            let at = shown(&r, &fog, 0, t as f32);
            // The drawn walk eases in ahead of the recorded one.
            let most = if t <= 28 {
                SHUFFLE
            } else {
                3.0 + 2.0 * SHUFFLE
            };
            assert!(at.distance(last) < most + 0.01, "{at} from {last} at {t}");
            if (20..=28).contains(&t) {
                assert!(at.x > 21.6, "{at} at {t}");
            }
            last = at;
        }
        let base = crate::agents::drawn_base(&r, &fog, 0, 60.0, a(60), true);
        assert!(last.distance(base) < 0.01, "{last}, not {base}");
    }

    #[test]
    fn a_step_aside_never_leaves_a_suit_behind_a_rock() {
        // A row of rocks begins beside the way just after a teammate pushed
        // this one to the far side of it.
        let row: Vec<_> = (0..20)
            .map(|k| (Vec2::new(6.0 + 2.0 * k as f32, 7.0), 1.0))
            .collect();
        let walls = Solids::of(&row);
        let place = |i: usize| Vec2::new(5.0 * i as f32, 0.0);
        let mut off = Vec2::new(0.0, 9.0);
        for i in 1..9 {
            let mut suits = [Suit {
                k: 0,
                base: place(i),
                bank: Vec2::ZERO,
                shift: Vec2::ZERO,
                off,
                was: off,
                moving: place(i) - place(i - 1),
                free: true,
                fresh: false,
                room: BODY,
            }];
            part(&mut suits, &walls);
            off = suits[0].off;
            if i >= 3 {
                let short = row.iter().map(|w| suits[0].at().distance(w.0) - w.1);
                assert!(short.fold(f32::MAX, f32::min) > BODY - 0.05, "{i}: {off}");
                assert!(off.length() < 3.0, "{i}: it is still {off} from its way");
            }
        }
    }

    /// The station's model arrives after the first frames are drawn, and moves
    /// everyone's place at it. A suit at work must not be drawn between the
    /// old place and the new, which would throw its boots off the ground.
    #[test]
    #[cfg(not(target_arch = "wasm32"))]
    fn a_suit_at_the_station_stays_put_when_the_bench_loads() {
        use crate::art::station_layout::tests::{bench_app, wait};
        let sample = Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
        let mut r = Replay::default();
        (r.episode, r.map) = (sample.episode.clone(), sample.map.clone());
        let camp = r.map.zones.iter_mut().find(|z| z.is_outpost).unwrap();
        (camp.x, camp.y) = (0.0, 0.0);
        let mut frame = sample.frames[0].clone();
        r.register::<crate::agents::spots::Spots>();
        r.register::<Apart>();
        for (k, agent) in frame.agents.iter_mut().enumerate() {
            (agent.x, agent.y) = (Some(if k == 0 { 0.0 } else { 900.0 * k as f32 }), Some(0.0));
        }
        for tick in 0..=40 {
            frame.tick = tick;
            r.push_frame(frame.clone());
        }
        let fog = FogView::default();
        fill(&r, &fog, 20.0, &|_| 0.0);
        let before = shown(&r, &fog, 0, 10.0);
        let mut app = bench_app(ReplayRes(r));
        wait(&mut app);
        let r = &app.world().resource::<ReplayRes>().0;
        fill(r, &fog, 40.0, &|_| 0.0);
        let after = shown(r, &fog, 0, 10.0);
        assert!(
            after.distance(before) > PACE,
            "the bench moved nobody: {before} {after}"
        );
        for i in 0..=160 {
            let at = shown(r, &fog, 0, i as f32 / 4.0);
            assert!(
                at.distance(after) < 0.01,
                "{at}, not {after}, at {}",
                i as f32 / 4.0
            );
        }
    }

    #[test]
    fn a_seek_and_a_play_through_give_the_same_places() {
        let a = |t: u64| Vec2::new(4.0 * t as f32, 0.0);
        let b = |t: u64| Vec2::new(200.0 - 4.0 * t as f32, 1.0);
        let (played, sought) = (two(a, b, 60), two(a, b, 60));
        let fog = FogView::default();
        for t in 0..=60 {
            fill(&played, &fog, t as f32, &|_| 0.0);
        }
        fill(&sought, &fog, 60.0, &|_| 0.0);
        for t in 0..=60 {
            for k in 0..2 {
                assert_eq!(
                    shown(&played, &fog, k, t as f32),
                    shown(&sought, &fog, k, t as f32)
                );
            }
        }
    }

    #[test]
    fn a_suit_beside_a_bank_keeps_its_load_out_of_it() {
        // Level ground, then a face that rises nearly a unit and a half a unit.
        let ground = |p: Vec2| ((p.x - 2.0) * 1.4).clamp(0.0, 30.0);
        assert!(ground(Vec2::new(5.8, 0.0)) > 5.0, "nothing to keep out of");
        let at = off_bank(Vec2::ZERO, &ground);
        assert!(at.x < -0.8 && at.y.abs() < 0.01, "{at}");
        assert!(ground(at + Vec2::X * 5.8) < 3.9, "{at}");
        // A path up an even slope is left alone.
        assert_eq!(off_bank(Vec2::ZERO, &|p| p.x * 0.5), Vec2::ZERO);
    }

    #[test]
    fn one_alone_or_at_work_is_left_where_it_is() {
        let walls = Solids::default();
        let suit = |k: usize, x: f32, free: bool| Suit {
            k,
            base: Vec2::new(x, 0.0),
            bank: Vec2::ZERO,
            shift: Vec2::ZERO,
            off: Vec2::ZERO,
            was: Vec2::ZERO,
            moving: Vec2::ZERO,
            free,
            fresh: true,
            room: BODY,
        };
        let mut pair = [suit(0, 0.0, false), suit(1, 3.0, true)];
        part(&mut pair, &walls);
        assert_eq!(pair[0].off, Vec2::ZERO);
        assert!(pair[1].at().distance(pair[0].at()) >= GAP - 0.02);
        let mut far = [suit(0, 0.0, true), suit(1, 20.0, true)];
        part(&mut far, &walls);
        assert!(far.iter().all(|s| s.off == Vec2::ZERO));
    }

    /// The nearest any two suits come in the recorded shifts in the folder
    /// `THAW_TURN_PLAYS`, away from the station, when one of them may move.
    #[test]
    #[cfg(not(target_arch = "wasm32"))]
    #[ignore = "reads recorded shifts from THAW_TURN_PLAYS"]
    fn no_suit_in_the_recorded_shifts_is_in_another() {
        use crate::seat::{link, model, state};
        let mut plays: Vec<_> = std::fs::read_dir(std::env::var("THAW_TURN_PLAYS").unwrap())
            .unwrap()
            .map(|e| e.unwrap().path())
            .filter(|p| p.extension().is_some_and(|e| e == "jsonl"))
            .collect();
        plays.sort();
        let mut bad = 0;
        for path in plays {
            let text = std::fs::read_to_string(&path).unwrap();
            let mut seat = state::SeatState::new(true);
            let mut replay = Replay::default();
            let mut world = model::SeatWorld::default();
            for message in link::parse_capture(&text).unwrap() {
                match seat.apply(message) {
                    state::Change::NewSession => {
                        (replay, world) = model::replay_from_hello(seat.hello.as_ref().unwrap());
                        replay.register::<crate::fx::beats::BeatTable>();
                        replay.register::<crate::art::presence::Cuts>();
                        replay.register::<crate::agents::spots::Spots>();
                        replay.register::<Apart>();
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
            let fog = FogView {
                on: true,
                focus: Some(0),
                ..default()
            };
            let camp = replay.map.zones.iter().find(|z| z.is_outpost).unwrap();
            let camp = Vec2::new(camp.x, camp.y);
            let end = replay.frames.last().map_or(0, |f| f.tick);
            let count = replay.episode.agent_count;
            let mut near: BTreeMap<(usize, usize), (f32, u64, u32)> = BTreeMap::new();
            for tick in 0..=end {
                let t = tick as f32;
                fill(&replay, &fog, t, &|_| 0.0);
                let at: Vec<_> = (0..count)
                    .map(|k| {
                        let p = replay.agent_position(k, t)?;
                        (p.distance(camp) > 70.0).then(|| shown(&replay, &fog, k, t))
                    })
                    .collect();
                for a in 0..count {
                    for b in a + 1..count {
                        let (Some(p), Some(q)) = (at[a], at[b]) else {
                            continue;
                        };
                        let busy = |k| avoidance::work_at(&replay, k, t) > 0.0;
                        if p.distance(q) < 8.5 {
                            let n = near.entry((a, b)).or_insert((f32::MAX, 0, 0));
                            n.2 += 1;
                            if p.distance(q) < n.0 {
                                (n.0, n.1) = (p.distance(q), tick);
                            }
                            if n.2 <= 3 {
                                println!(
                                    "  {a}+{b} {tick} {:.1} {} {}",
                                    p.distance(q),
                                    busy(a),
                                    busy(b)
                                );
                            }
                        }
                    }
                }
            }
            println!(
                "NEAR {} {near:?}",
                path.file_stem().unwrap().to_string_lossy()
            );
            bad += near.len();
        }
        assert_eq!(bad, 0, "pairs were drawn in each other");
    }
}
