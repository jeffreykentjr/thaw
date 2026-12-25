//! A stalker's warning: the longer one of the player's scientists stands
//! still in its zone, the closer it looks to springing.
//!
//! The model's Threat clip is a single build, head low, then crouched, then
//! coiled with its tail up. How far along it is comes only from what the seat
//! observes: the stalker, and how long a scientist has stayed in one place.
//! Nobody knows how long is too long until someone is struck, so the build
//! slows as it goes and never arrives.

use std::any::Any;
use std::collections::HashMap;

use bevy::prelude::*;

use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

/// The simulator's own measure of standing still, in world units.
const SAME_PLACE: f32 = 0.1;
/// A pause this short on the way through a zone is no reason to crouch.
const PAUSE_TICKS: u64 = 4;
/// Standing this long takes the build most of two thirds of the way. A player
/// at Standard needs three seconds between the crouch and the strike.
const BUILD_TICKS: f32 = 40.0;
/// The time it takes to settle once nobody is standing there.
const SETTLE_TICKS: f32 = 14.0;
/// How long after a charge the person it was for keeps looking at it.
const STRUCK_TICKS: f32 = 20.0;

/// What a stalker is doing about the people in its zone.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
struct Watch {
    /// The scientist who has stood longest, and since when.
    who: Option<(usize, u64)>,
    /// The build when this began, and the tick it began on.
    from: f32,
    at: u64,
    /// Whether it is charging, and whom it last left off waiting for.
    charging: bool,
    struck: Option<(usize, u64)>,
    /// The way from the scientist it last waited on to the animal.
    side: Vec2,
}

impl Watch {
    fn build(&self, tick: f32) -> f32 {
        let toward = self.who.map_or(0.0, |(_, since)| {
            1.0 - (-(tick - since as f32).max(0.0) / BUILD_TICKS).exp()
        });
        let t = ((tick - self.at as f32) / SETTLE_TICKS).clamp(0.0, 1.0);
        self.from + (toward - self.from) * t * t * (3.0 - 2.0 * t)
    }
}

#[derive(Clone, Default)]
pub(crate) struct Threats {
    /// Where each scientist was last seen to move to, and when.
    stood: HashMap<usize, ChangeList<Option<(Vec2, u64)>>>,
    stalkers: HashMap<u32, ChangeList<Option<Watch>>>,
}

impl DerivedTable for Threats {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, frame: &Frame) {
        let mut still = Vec::new();
        for (id, agent) in frame.agents.iter().enumerate() {
            let list = self.stood.entry(id).or_default();
            // A teammate is only known to be somewhere in a zone.
            let Some(here) = agent.x.zip(agent.y).filter(|_| !agent.snap) else {
                list.set(frame.tick, None);
                continue;
            };
            let here = Vec2::from(here);
            let since = match list.last().copied().flatten() {
                Some((spot, since)) if spot.distance(here) < SAME_PLACE => since,
                _ => {
                    list.set(frame.tick, Some((here, frame.tick)));
                    frame.tick
                }
            };
            if frame.tick - since >= PAUSE_TICKS
                && let Some(zone) = agent.zone
            {
                still.push((since, id, zone));
            }
        }
        still.sort_unstable();
        for (id, list) in &mut self.stalkers {
            if !frame.fauna.iter().any(|f| f.id == *id) {
                list.set(frame.tick, None);
            }
        }
        for animal in frame.fauna.iter().filter(|f| f.kind == "stalker") {
            // One that is charging, striking or backing off has stopped
            // waiting to see who stands still.
            let waiting = animal.strike_ready != Some(false)
                && !matches!(
                    animal.state.as_str(),
                    "hunting" | "attacking" | "retreating"
                );
            let charging = matches!(animal.state.as_str(), "hunting" | "attacking");
            let who = still
                .iter()
                .find(|(_, _, zone)| waiting && animal.zone == Some(*zone))
                .map(|(since, who, _)| (*who, *since));
            let list = self.stalkers.entry(animal.id).or_default();
            let last = list.last().copied().flatten();
            if last.is_some_and(|w| w.who == who && w.charging == charging) {
                continue;
            }
            let from = last.map_or(0.0, |w| w.build(frame.tick as f32));
            let at = frame.tick;
            let side = who
                .and_then(|(k, _)| self.stood.get(&k)?.last().copied().flatten())
                .and_then(|(spot, _)| (Vec2::new(animal.x, animal.y) - spot).try_normalize())
                .or(last.map(|w| w.side))
                .unwrap_or_default();
            list.set(
                frame.tick,
                Some(Watch {
                    who,
                    from,
                    at,
                    charging,
                    side,
                    struck: last.filter(|_| !waiting).and_then(|w| w.who.or(w.struck)),
                }),
            );
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        self.stood.values_mut().for_each(|l| l.truncate_from(tick));
        self.stalkers
            .values_mut()
            .for_each(|l| l.truncate_from(tick));
    }

    fn clear(&mut self) {
        *self = Threats::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Threats>();
}

/// How far this stalker's build has come, from 0 at rest toward 1. Only for a
/// seat's own record: a spectator's replay holds more than one view saw.
pub(crate) fn build(replay: &Replay, id: u32, tick: f32) -> f32 {
    watch(replay, id, tick).map_or(0.0, |w| w.build(tick))
}

/// When scientist `k` last came to a stop by a stalker that took notice.
pub(crate) fn stood_since(replay: &Replay, k: usize, tick: f32) -> Option<u64> {
    let fauna = &replay.try_frame(tick)?.fauna;
    fauna
        .iter()
        .filter_map(|f| watch(replay, f.id, tick))
        .filter_map(|w| w.who.or(w.struck).filter(|(who, _)| *who == k))
        .map(|(_, since)| since)
        .min()
}

/// How long a scientist has stood when the build first reaches `build`.
pub(crate) fn ticks_to(build: f32) -> f32 {
    -(1.0 - build).ln() * BUILD_TICKS
}

/// The side of the scientist it last waited on that this stalker was on.
pub(crate) fn side(replay: &Replay, id: u32, tick: f32) -> Vec2 {
    watch(replay, id, tick).map_or(Vec2::ZERO, |w| w.side)
}

/// The stalker watching scientist `k`, and how far its build has come. One
/// charging at them, or that has just struck, has come all the way.
pub(crate) fn watching(replay: &Replay, k: usize, tick: f32) -> Option<(u32, f32)> {
    replay
        .try_frame(tick)?
        .fauna
        .iter()
        .filter(|f| f.kind == "stalker")
        .filter_map(|f| {
            if matches!(f.state.as_str(), "hunting" | "attacking") {
                return (f.target == Some(k as u32)).then_some((f.id, 1.0));
            }
            let w = watch(replay, f.id, tick)?;
            if w.struck.is_some_and(|(who, _)| who == k) && tick - (w.at as f32) < STRUCK_TICKS {
                return Some((f.id, 1.0));
            }
            w.who.filter(|(who, _)| *who == k)?;
            Some((f.id, w.build(tick)))
        })
        .max_by(|a, b| a.1.total_cmp(&b.1))
}

/// Turn from the way it was facing toward the scientist it watches.
pub(super) fn facing(replay: &Replay, id: u32, tick: f32, at: Vec2, resting: Vec2) -> Vec2 {
    let Some((who, _)) = watch(replay, id, tick).and_then(|w| w.who) else {
        return resting;
    };
    let toward = replay
        .try_frame(tick)
        .and_then(|f| f.agents.get(who))
        .and_then(|a| Some(Vec2::new(a.x?, a.y?) - at))
        .and_then(Vec2::try_normalize);
    let Some((toward, from)) = toward.zip(resting.try_normalize()) else {
        return resting;
    };
    let turn = (build(replay, id, tick) / 0.35).clamp(0.0, 1.0);
    Vec2::from_angle(from.angle_to(toward) * turn * turn * (3.0 - 2.0 * turn)).rotate(from)
}

fn watch(replay: &Replay, id: u32, tick: f32) -> Option<Watch> {
    let at = replay.frames.get(replay.sample(tick).a)?.tick;
    *replay.table::<Threats>()?.stalkers.get(&id)?.at(at)?
}

/// Where in the clip to hold the pose, as a share of its length. A coiled
/// animal shifts its weight; the last sliver is left so it cannot wrap.
pub(super) fn pose(build: f32, seconds: f32) -> f32 {
    let coiled = ((build - 0.6) / 0.3).clamp(0.0, 1.0);
    let sway = 0.03 * coiled * (seconds * 26.0).sin();
    (build + sway).clamp(0.0, 0.999)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, FaunaFrame};

    fn frame(tick: u64, x: f32) -> Frame {
        Frame {
            tick,
            agents: vec![AgentFrame {
                x: Some(x),
                y: Some(0.0),
                zone: Some(7),
                ..default()
            }],
            fauna: vec![FaunaFrame {
                id: 3,
                kind: "stalker".into(),
                x: 0.0,
                y: 30.0,
                state: "lurking".into(),
                zone: Some(7),
                target: None,
                departs_in: None,
                repel_points: None,
                repel_left: None,
                strike_ready: Some(true),
            }],
            ..default()
        }
    }

    fn replay(frames: impl IntoIterator<Item = Frame>) -> Replay {
        let mut replay = Replay::default();
        replay.register::<Threats>();
        for f in frames {
            replay.push_frame(f);
        }
        replay
    }

    #[test]
    fn it_builds_while_someone_stands_and_settles_when_they_move() {
        let r = replay((0..160).map(|t| frame(t, if t < 120 { 0. } else { (t - 119) as f32 })));
        let at = |t| build(&r, 3, t);
        assert_eq!(at(2.0), 0.0, "a pause is not standing");
        for pair in [5., 20., 45., 90., 119.].windows(2) {
            assert!(at(pair[0]) < at(pair[1]), "{pair:?}");
        }
        assert!(at(30.0) < 0.6 && at(90.0) > 0.7 && at(119.0) < 1.0);
        assert!(at(140.0) < 0.01, "it relaxes: {}", at(140.0));
        // No jump from one tick to the next, on the way up or down.
        for t in 0..158 {
            let (a, b) = (at(t as f32), at(t as f32 + 1.0));
            assert!((a - b).abs() < 0.12, "tick {t}: {a} to {b}");
        }
    }

    /// One more reading's stalker strikes after 130 ticks, at 30 a second on
    /// Standard and Hard.
    #[test]
    fn the_crouch_leaves_three_seconds_to_walk_away() {
        let mission = include_str!("../../missions/one_more_reading.toml");
        assert!(mission.contains("stalker_stationary_threshold = 130\n"));
        for obvious in [0.5, 0.6] {
            assert!((130.0 - ticks_to(obvious)) / 30.0 >= 3.0, "{obvious}");
        }
    }

    #[test]
    fn only_people_it_waits_for_in_its_own_zone_set_it_off() {
        let change = |edit: fn(&mut Frame)| {
            let r = replay((0..100).map(|t| {
                let mut f = frame(t, 0.0);
                edit(&mut f);
                f
            }));
            build(&r, 3, 99.0)
        };
        assert!(change(|_| ()) > 0.7);
        assert_eq!(change(|f| f.agents[0].zone = Some(8)), 0.0);
        assert_eq!(change(|f| f.agents[0].zone = None), 0.0);
        assert_eq!(change(|f| f.agents[0].snap = true), 0.0);
        assert_eq!(change(|f| f.fauna[0].strike_ready = Some(false)), 0.0);
        assert_eq!(change(|f| f.fauna[0].state = "retreating".into()), 0.0);
        assert_eq!(change(|f| f.fauna[0].kind = "grazer".into()), 0.0);
    }

    #[test]
    fn a_rewind_and_a_lost_sighting_leave_nothing_behind() {
        let mut r = replay((0..100).map(|t| frame(t, 0.0)));
        let before = build(&r, 3, 60.0);
        r.push_frame(frame(61, 9.0));
        assert_eq!(build(&r, 3, 60.0), before);
        for t in 62..100 {
            let mut f = frame(t, 9.0);
            if t == 90 {
                f.fauna.clear();
            }
            r.push_frame(f);
        }
        assert_eq!(build(&r, 3, 90.0), 0.0);
        assert!(build(&r, 3, 91.0) < 0.05, "it starts again from rest");
    }

    #[test]
    fn it_turns_to_face_the_one_standing() {
        let r = replay((0..100).map(|t| frame(t, 0.0)));
        let at = Vec2::new(0.0, 30.0);
        assert_eq!(facing(&r, 3, 2.0, at, Vec2::X), Vec2::X);
        assert!(facing(&r, 3, 90.0, at, Vec2::X).distance(Vec2::NEG_Y) < 1e-3);
        assert_eq!(watching(&r, 0, 90.0), Some((3, build(&r, 3, 90.0))));
        assert_eq!(watching(&r, 1, 90.0), None);
        let mut charge = frame(100, 0.0);
        charge.fauna[0].state = "hunting".into();
        charge.fauna[0].target = Some(0);
        let r = replay([charge]);
        assert_eq!(watching(&r, 0, 100.0), Some((3, 1.0)));
        assert_eq!(watching(&r, 1, 100.0), None);
        // It keeps their attention for a moment after it lands.
        let mut charge = frame(100, 0.0);
        charge.fauna[0].state = "hunting".into();
        charge.fauna[0].target = Some(0);
        let after = (101..=140).map(|t| {
            let mut spent = frame(t, 0.0);
            spent.fauna[0].strike_ready = Some(false);
            spent
        });
        let r = replay((0..100).map(|t| frame(t, 0.0)).chain([charge]).chain(after));
        assert_eq!(watching(&r, 0, 110.0), Some((3, 1.0)));
        assert_eq!(side(&r, 3, 110.0), Vec2::Y);
        assert_eq!(stood_since(&r, 0, 110.0), Some(0));
        assert_eq!(stood_since(&r, 1, 110.0), None);
        assert_eq!(watching(&r, 0, 130.0), None);
    }

    #[test]
    fn the_pose_stays_inside_the_clip() {
        for i in 0..200 {
            let p = pose(i as f32 / 199.0, i as f32 * 0.037);
            assert!((0.0..1.0).contains(&p));
        }
    }
}
