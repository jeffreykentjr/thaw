//! Animal walk phase from observed travel, retained across pauses and seeks.
use std::any::Any;
use std::collections::HashMap;

use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};
use bevy::prelude::*;

#[derive(Clone, Copy, Debug, PartialEq)]
struct Step {
    tick: u64,
    position: Option<Vec2>,
    distance: f64,
    heading: Option<Vec2>,
    turn_from: Option<Vec2>,
    turn_since: u64,
    mode: usize,
    mode_since: u64,
    blend_from: [f32; 3],
}

#[derive(Clone, Default)]
pub(super) struct TravelHistory(HashMap<u32, ChangeList<Step>>);

impl DerivedTable for TravelHistory {
    fn push(&mut self, episode: &EpisodeInfo, _: &MapData, frame: &Frame) {
        for (id, history) in &mut self.0 {
            if !frame.fauna.iter().any(|f| f.id == *id) {
                let distance = history.last().map_or(0.0, |s| s.distance);
                history.set(
                    frame.tick,
                    Step {
                        tick: frame.tick,
                        position: None,
                        distance,
                        heading: None,
                        turn_from: None,
                        turn_since: frame.tick,
                        mode: 0,
                        mode_since: frame.tick,
                        blend_from: [1.0, 0.0, 0.0],
                    },
                );
            }
        }
        for animal in &frame.fauna {
            let position = Vec2::new(animal.x, animal.y);
            let history = self.0.entry(animal.id).or_default();
            let previous = history.last();
            let motion = previous.and_then(|s| s.position).map(|p| position - p);
            let elapsed = previous.map_or(1, |s| frame.tick.saturating_sub(s.tick).max(1));
            let traveling = motion.is_some_and(|v| v.length() / elapsed as f32 > 0.001);
            let feeding = matches!(animal.state.as_str(), "feeding" | "foraging") && !traveling;
            let mode = if feeding || animal.state == "attacking" {
                2
            } else if traveling {
                1
            } else {
                0
            };
            let last = previous.and_then(|s| s.heading);
            let direction = motion.filter(|_| traveling).map(Vec2::normalize);
            // A repelled ridgeback backs away, facing the source. Starting
            // a new forward cycle here would snap it through half a turn.
            let backing = animal.state == "retreating"
                && animal.kind == "stalker"
                && direction.zip(last).is_some_and(|(a, b)| a.dot(b) < -0.8);
            let heading = if feeding {
                Some(super::fauna_spacing::FeedingStep::facing())
            } else {
                direction.map(|v| if backing { -v } else { v }).or(last)
            };
            let (turn_from, turn_since) = match previous.filter(|s| s.position.is_some()) {
                Some(old) if last.zip(heading).is_some_and(|(a, b)| a.dot(b) > 0.9998) => {
                    (old.turn_from, old.turn_since)
                }
                Some(old) => (turned(old, frame.tick as f32, episode), frame.tick),
                None => (None, frame.tick),
            };
            let (mode_since, blend_from) =
                if let Some(old) = previous.filter(|s| s.position.is_some()) {
                    if old.mode == mode {
                        (old.mode_since, old.blend_from)
                    } else {
                        (frame.tick, weights(old, frame.tick as f32, episode))
                    }
                } else {
                    let mut initial = [0.0; 3];
                    initial[mode] = 1.0;
                    (frame.tick, initial)
                };
            let distance = previous.map_or(0.0, |s| s.distance)
                + previous.and_then(|s| s.position).map_or(0.0, |p| {
                    f64::from(p.distance(position)) * if backing { -1.0 } else { 1.0 }
                });
            history.set(
                frame.tick,
                Step {
                    tick: frame.tick,
                    position: Some(position),
                    distance,
                    heading,
                    turn_from,
                    turn_since,
                    mode,
                    mode_since,
                    blend_from,
                },
            );
        }
    }
    fn truncate_from(&mut self, tick: u64) {
        for history in self.0.values_mut() {
            history.truncate_from(tick);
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

fn weights(step: &Step, tick: f32, episode: &EpisodeInfo) -> [f32; 3] {
    // Start the walk promptly. A long idle crossfade would carry planted
    // paws forward for much of a short charge.
    let seconds = if step.mode == 1 { 0.065 } else { 0.25 };
    let duration = episode.tick_rate.unwrap_or(60.0).max(1.0) * seconds;
    let phase = ((tick - step.mode_since as f32) / duration).clamp(0.0, 1.0);
    let ease = phase * phase * (3.0 - 2.0 * phase);
    std::array::from_fn(|i| {
        step.blend_from[i] * (1.0 - ease) + if i == step.mode { ease } else { 0.0 }
    })
}

/// Smooth authored idle/walk/feed changes using observed ticks. Interrupted
/// changes start from the previous blend, so seeks and pauses need no clock.
pub(super) fn blend_weights(replay: &Replay, id: u32, tick: f32) -> Option<[f32; 3]> {
    let at = replay.frames.get(replay.sample(tick).a)?.tick;
    let step = replay.table::<TravelHistory>()?.0.get(&id)?.at(at)?;
    Some(weights(step, tick, &replay.episode))
}

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<TravelHistory>();
}

/// This may be used for restricted records or an unrestricted spectator.
/// A focused full-state spectator must use its separate visibility check.
pub(super) fn cycle(replay: &Replay, id: u32, tick: f32, stride: f32) -> f32 {
    let distance = || {
        let history = replay.table::<TravelHistory>()?.0.get(&id)?;
        let sample = replay.sample(tick);
        let a = history.at(replay.frames.get(sample.a)?.tick)?;
        let b = history.at(replay.frames.get(sample.b)?.tick)?;
        Some(a.distance + (b.distance - a.distance) * f64::from(sample.alpha))
    };
    (distance().unwrap_or(0.0) / f64::from(stride.max(0.01)) + f64::from(id) * 0.07).rem_euclid(1.0)
        as f32
}

fn turned(step: &Step, tick: f32, episode: &EpisodeInfo) -> Option<Vec2> {
    let to = step.heading?;
    let Some(from) = step.turn_from else {
        return Some(to);
    };
    let seconds = episode.tick_rate.unwrap_or(60.0).max(1.0);
    let t = ((tick - step.turn_since as f32) / (0.14 * seconds)).clamp(0., 1.);
    let angle = from.angle_to(to) * (t * t * (3. - 2. * t));
    Some(Vec2::from_angle(angle).rotate(from))
}

/// Preserve the last observed travel direction through a stationary interval.
/// Use this only for restricted records or an unrestricted spectator. A
/// focused full-state spectator needs its own past-visibility check.
pub(super) fn heading(replay: &Replay, id: u32, tick: f32) -> Option<Vec2> {
    let at = replay.frames.get(replay.sample(tick).a)?.tick;
    let step = replay.table::<TravelHistory>()?.0.get(&id)?.at(at)?;
    turned(step, tick, &replay.episode)
}

pub(super) fn profile(extras: &str) -> Option<(f32, bool)> {
    let data: serde_json::Value = serde_json::from_str(extras).ok()?;
    let motion = data.get("thaw_motion")?;
    let stride = motion.get("walk_stride")?.as_f64()? as f32;
    if !stride.is_finite() || stride <= 0.0 {
        return None;
    }
    let positive_forward = match motion.get("forward")?.as_str()? {
        "+Z" => true,
        "-Z" => false,
        _ => return None,
    };
    Some((stride, positive_forward))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::FaunaFrame;

    fn frame(tick: u64, x: Option<f32>) -> Frame {
        Frame {
            tick,
            fauna: x
                .map(|x| FaunaFrame {
                    id: 8,
                    kind: "grazer".into(),
                    x,
                    y: 0.0,
                    state: "patrolling".into(),
                    zone: Some(1),
                    target: None,
                    departs_in: None,
                    repel_points: None,
                    repel_left: None,
                    strike_ready: None,
                })
                .into_iter()
                .collect(),
            ..Default::default()
        }
    }

    #[test]
    fn stride_uses_travel_and_stops_without_hidden_gap_distance() {
        let mut replay = Replay::default();
        replay.register::<TravelHistory>();
        for f in [
            frame(0, Some(0.0)),
            frame(10, Some(4.0)),
            frame(20, Some(4.0)),
            frame(30, None),
            frame(40, Some(100.0)),
            frame(50, Some(102.0)),
        ] {
            replay.push_frame(f);
        }
        let at_ten = cycle(&replay, 8, 10.0, 10.0);
        assert!((cycle(&replay, 8, 5.0, 10.0) - 0.76).abs() < 1e-5);
        assert_eq!(at_ten, cycle(&replay, 8, 20.0, 10.0));
        assert_eq!(at_ten, cycle(&replay, 8, 40.0, 10.0));
        assert!((cycle(&replay, 8, 50.0, 10.0) - 0.16).abs() < 1e-5);
        assert_eq!(at_ten, cycle(&replay, 8, 10.0, 10.0));
        replay.push_frame(frame(10, Some(2.0)));
        assert!((cycle(&replay, 8, 10.0, 10.0) - 0.76).abs() < 1e-5);
    }

    #[test]
    fn only_valid_motion_profiles_supply_stride_and_axis() {
        assert_eq!(
            profile(r#"{"thaw_motion":{"walk_stride":4.2,"forward":"+Z"}}"#),
            Some((4.2, true))
        );
        for bad in [
            r#"{}"#,
            r#"{"thaw_motion":{"walk_stride":0,"forward":"+Z"}}"#,
            r#"{"thaw_motion":{"walk_stride":4,"forward":"+X"}}"#,
        ] {
            assert!(profile(bad).is_none());
        }
    }

    #[test]
    fn slow_walk_keeps_its_direction_at_stop_and_drops_it_across_hidden_gaps() {
        let mut replay = Replay::default();
        replay.register::<TravelHistory>();
        for f in [
            frame(0, Some(0.0)),
            frame(1, Some(-0.09)),
            frame(2, Some(-0.18)),
            frame(3, Some(-0.18)),
            frame(4, None),
            frame(5, Some(100.0)),
            frame(6, Some(100.09)),
        ] {
            replay.push_frame(f);
        }
        assert!(heading(&replay, 8, 0.0).is_none());
        for tick in [1.0, 2.0, 3.0, 1.0] {
            assert!(heading(&replay, 8, tick).unwrap().x < 0.0);
        }
        for tick in [4.0, 5.0] {
            assert!(heading(&replay, 8, tick).is_none());
        }
        assert!(heading(&replay, 8, 6.0).unwrap().x > 0.0);
        replay.push_frame(frame(1, Some(0.09)));
        assert!(heading(&replay, 8, 1.0).unwrap().x > 0.0);
    }

    #[test]
    fn a_repelled_stalker_backs_out_of_its_stride_then_settles() {
        let mut replay = Replay::default();
        replay.register::<TravelHistory>();
        for (t, x, state) in [
            (0, 0., "lurking"),
            (1, 0.6, "hunting"),
            (2, 1.2, "hunting"),
            (3, 0.6, "retreating"),
            (4, 0., "retreating"),
            (5, 0., "retreating"),
            (21, 0., "retreating"),
            (25, 0., "attacking"),
            (41, 0., "attacking"),
        ] {
            let mut f = frame(t, Some(x));
            f.fauna[0].kind = "stalker".into();
            f.fauna[0].state = state.into();
            replay.push_frame(f);
        }
        for t in [2., 3., 4., 21.] {
            assert_eq!(heading(&replay, 8, t), Some(Vec2::X));
        }
        for t in [0., 0.5, 1., 1.5, 2.] {
            assert!((cycle(&replay, 8, t, 8.4) - cycle(&replay, 8, 4. - t, 8.4)).abs() < 1e-5);
        }
        assert_eq!(blend_weights(&replay, 8, 21.), Some([1., 0., 0.]));
        assert_eq!(blend_weights(&replay, 8, 41.), Some([0., 0., 1.]));
    }

    #[test]
    fn feeding_changes_ease_without_a_pop_and_ignore_later_hidden_frames() {
        let mut replay = Replay::default();
        replay.register::<TravelHistory>();
        let feeding = |tick, x| {
            let mut f = frame(tick, Some(x));
            f.fauna[0].state = "foraging".into();
            f
        };
        for f in [
            frame(0, Some(0.0)),
            frame(20, Some(2.0)),
            feeding(40, 2.0),
            feeding(60, 2.0),
        ] {
            replay.push_frame(f);
        }
        assert_eq!(blend_weights(&replay, 8, 40.0), Some([0.0, 1.0, 0.0]));
        let halfway = blend_weights(&replay, 8, 47.5).unwrap();
        assert_eq!(halfway, [0.0, 0.5, 0.5]);
        assert_eq!(blend_weights(&replay, 8, 60.0), Some([0.0, 0.0, 1.0]));
        replay.push_frame(frame(80, None));
        assert_eq!(blend_weights(&replay, 8, 47.5), Some(halfway));
        // An interrupted transition starts from its current mixture.
        replay.push_frame(frame(47, Some(2.2)));
        let interrupted = blend_weights(&replay, 8, 47.0).unwrap();
        assert!(interrupted[1] > 0.5 && interrupted[2] > 0.4);
        assert!((interrupted.iter().sum::<f32>() - 1.0).abs() < 1e-6);
        assert_eq!(blend_weights(&replay, 8, 40.0), Some([0.0, 1.0, 0.0]));
    }
}
