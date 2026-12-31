//! Scientist gait phase from observed travel, independent of playback order.

use std::any::Any;

use bevy::prelude::*;

use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

/// One complete authored walk cycle covers about twice the foot's nine-unit
/// fore/aft excursion at the current scientist root and shell scales.
const STRIDE: f64 = 18.0;

#[derive(Clone, Copy, Debug, PartialEq)]
struct Step {
    position: Option<Vec2>,
    moving: bool,
    snapped: bool,
    distance: f64,
}

/// Incremental travel derived only from this replay's known positions. A
/// last-known teammate marker cannot supply a hidden path or a teleport gait.
#[derive(Clone, Default)]
pub(super) struct WalkHistory(Vec<ChangeList<Step>>);

impl DerivedTable for WalkHistory {
    fn push(&mut self, episode: &EpisodeInfo, _map: &MapData, frame: &Frame) {
        self.0.resize_with(
            self.0
                .len()
                .max(episode.agent_count)
                .max(frame.agents.len()),
            ChangeList::default,
        );
        for (index, history) in self.0.iter_mut().enumerate() {
            let agent = frame.agents.get(index);
            let position = agent.and_then(|a| Some(Vec2::new(a.x?, a.y?)));
            let moving =
                agent.is_some_and(|a| super::actors::verb(a.display_action(frame.tick)) == "move");
            let snapped = agent.is_none_or(|a| a.snap);
            let previous = history.last();
            let mut distance = previous.map_or(0.0, |old| old.distance);
            if let Some(old) = previous
                && !old.snapped
                && !snapped
                && (old.moving || moving)
                && let (Some(before), Some(now)) = (old.position, position)
            {
                distance += f64::from(now.distance(before));
            }
            history.set(
                frame.tick,
                Step {
                    position,
                    moving,
                    snapped,
                    distance,
                },
            );
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        for agent in &mut self.0 {
            agent.truncate_from(tick);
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

pub(crate) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<WalkHistory>();
}

/// The fraction of the walk cycle at the recorded ground position.
/// Stops hold their phase; changing speed changes cadence without a phase jump.
#[cfg(test)]
pub(super) fn cycle(replay: &Replay, agent: usize, tick: f32) -> f32 {
    let distance = || {
        let history = replay.table::<WalkHistory>()?.0.get(agent)?;
        let sample = replay.sample(tick);
        let a = history.at(replay.frames.get(sample.a)?.tick)?;
        let b = history.at(replay.frames.get(sample.b)?.tick)?;
        Some(a.distance + (b.distance - a.distance) * f64::from(sample.alpha))
    };
    phase(distance().unwrap_or(0.0), agent)
}

/// The distance walked at the drawn body position (`motion_plan::position`),
/// eased over the same window as the body. `ahead` is
/// `motion_plan::may_look_ahead` for the view.
fn travel_in(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> Option<f32> {
    let history = replay.table::<WalkHistory>()?.0.get(agent)?;
    let track = super::motion_plan::Scalar(|frame: &Frame| {
        history.at(frame.tick).map(|step| step.distance as f32)
    });
    let tick = super::motion_plan::suit_tick(replay, agent, tick, ahead);
    super::motion_plan::scalar_mean(replay, &track, tick, ahead)
}

/// The fraction of the walk cycle at the drawn body position, so the stride
/// slows and stops with the suit.
pub(super) fn cycle_in(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> f32 {
    cycle_over(replay, agent, tick, ahead, 1.0)
}

/// The fraction of a gait cycle whose stride is `scale` times the walk's, at
/// the drawn body position.
pub(crate) fn cycle_over(replay: &Replay, agent: usize, tick: f32, ahead: bool, scale: f64) -> f32 {
    let distance = f64::from(travel_in(replay, agent, tick, ahead).unwrap_or(0.0));
    phase(distance / scale, agent)
}

/// The drawn body's ground speed in world units per simulated second, over
/// the `span` ticks that end at `tick`.
pub(super) fn speed_in(
    replay: &Replay,
    agent: usize,
    tick: f32,
    ahead: bool,
    span: f32,
) -> Option<f32> {
    let rate = replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
    let span = span.max(1.0);
    let now = travel_in(replay, agent, tick, ahead)?;
    let then = travel_in(replay, agent, tick - span, ahead)?;
    Some(((now - then) * rate / span).max(0.0))
}

/// The way each suit is drawn along (`agents::visual_position`), kept across
/// frames. The recorded path is not that way: a walk is recorded in a
/// straight line and in long steps, and is drawn round what stands on it and
/// eased, so near a station the suit covers half the recorded distance and
/// arrives well after the recording. Legs that follow the recording skid
/// under it, and stop before it does.
///
/// Only a cache: `sync` empties it by whatever could change a place, and
/// drops what a new frame could change.
#[derive(Clone, Default)]
pub(crate) struct DrawnPaths {
    key: Option<(u64, u64, Option<u64>, u64, u64)>,
    fog: Option<crate::overlay_fog::FogView>,
    revision: u64,
    seen: usize,
    places: std::cell::RefCell<std::collections::HashMap<(usize, u32), Option<Vec2>>>,
}

/// A suit drawn in one place this long, in seconds, has finished its walk:
/// the next one is measured from there.
const WALK_ENDED: f32 = 0.5;

impl DrawnPaths {
    pub(crate) fn sync(&mut self, replay: &Replay, fog: &crate::overlay_fog::FogView) {
        let key = (
            replay.generation,
            replay.rewinds,
            replay.frames.first().map(|f| f.tick),
            super::avoidance::fog_key(fog),
            super::station_layout::revision(replay),
        );
        let places = self.places.get_mut();
        if self.key != Some(key) || replay.frames.len() < self.seen || places.len() > 1 << 17 {
            self.key = Some(key);
            self.fog = Some(fog.clone());
            places.clear();
        } else if replay.revision != self.revision {
            let stable = stable_tick(replay, self.seen, super::motion_plan::may_look_ahead(fog));
            places.retain(|(_, at), _| f32::from_bits(*at) < stable);
        }
        self.revision = replay.revision;
        self.seen = replay.frames.len();
    }

    /// Scientist `agent`'s drawn place at `tick`, held at where it appeared
    /// before that. None without a view (`sync`) to draw it in.
    fn place(&self, replay: &Replay, agent: usize, tick: f32, since: f32) -> Option<Vec2> {
        let fog = self.fog.as_ref()?;
        let tick = tick.max(since);
        let key = (agent, tick.to_bits());
        if let Some(known) = self.places.borrow().get(&key) {
            return *known;
        }
        let place = replay
            .agent_position(agent, tick)
            .map(|p| crate::agents::visual_position(replay, fog, agent, tick, p));
        self.places.borrow_mut().insert(key, place);
        place
    }

    /// The drawn ground speed over the `span` ticks to `tick`, in world units
    /// per simulated second.
    pub(super) fn speed(&self, replay: &Replay, agent: usize, tick: f32, span: f32) -> Option<f32> {
        let since = super::presence::since(replay, agent, tick).min(tick);
        let now = self.place(replay, agent, tick, since)?;
        let then = self.place(replay, agent, tick - span, since)?;
        let rate = replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
        Some(now.distance(then) * rate / span)
    }

    /// The fraction of its gait cycle scientist `agent`'s suit is at, by the
    /// ground it has covered since it set out. Its strides lengthen with its
    /// speed, and the walk and the run share them, so one passes into the
    /// other with the same foot ahead.
    pub(crate) fn cycle(&self, replay: &Replay, agent: usize, tick: f32) -> f32 {
        use super::scientist_clips::{FULL_RUN_SPEED, JOG_SPEED, RUN_STRIDE};
        let rate = replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
        let step = rate / 60.0;
        let since = super::presence::since(replay, agent, tick).min(tick);
        let mut strides = 0.0;
        let mut still = 0.0;
        let mut newer = self.place(replay, agent, tick, since);
        let mut i = (tick / step).ceil() as i64 - 1;
        let mut until = tick;
        while let Some(at) = newer {
            let earlier = i as f32 * step;
            let Some(before) = self.place(replay, agent, earlier, since) else {
                break;
            };
            let moved = at.distance(before);
            let speed = moved * rate / (until - earlier.max(since)).max(1e-3);
            let run = ((speed - JOG_SPEED) / (FULL_RUN_SPEED - JOG_SPEED)).clamp(0.0, 1.0);
            strides += f64::from(moved) / (1.0 + (RUN_STRIDE - 1.0) * f64::from(run));
            until = earlier;
            still = if moved < 1e-3 { still + step } else { 0.0 };
            if earlier <= since || still >= WALK_ENDED * rate {
                break;
            }
            newer = Some(before);
            i -= 1;
        }
        phase(strides, agent)
    }
}

/// The tick before which no newly arrived frame can change how a suit is
/// drawn, when `seen` frames had been read: what is drawn reads the frames a
/// little after its own tick where the view may look ahead.
pub(crate) fn stable_tick(replay: &Replay, seen: usize, ahead: bool) -> f32 {
    let lead = if ahead {
        0.75 * crate::fx::tick_rate(&replay.episode)
    } else {
        0.0
    };
    seen.checked_sub(3)
        .and_then(|i| replay.frames.get(i))
        .map_or(f32::NEG_INFINITY, |f| f.tick as f32 - lead)
}

fn phase(distance: f64, agent: usize) -> f32 {
    // A per-scientist offset retains distinct poses without changing stride.
    (distance / STRIDE + agent as f64 * 0.13).rem_euclid(1.0) as f32
}

/// Whether the drawn position advances through this observed interval. A Move
/// command can remain active after arrival; it must not hold a lifted walk pose.
pub(super) fn traveling(replay: &Replay, agent: usize, tick: f32) -> Option<bool> {
    let history = replay.table::<WalkHistory>()?.0.get(agent)?;
    let sample = replay.sample(tick);
    let before = if sample.a == sample.b {
        sample.a.checked_sub(1)?
    } else {
        sample.a
    };
    let a = history.at(replay.frames.get(before)?.tick)?;
    let b = history.at(replay.frames.get(sample.b)?.tick)?;
    Some(b.distance - a.distance > 0.001)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::AgentFrame;

    fn frame(tick: u64, x: Option<f32>, y: f32, action: &str, snap: bool) -> Frame {
        Frame {
            tick,
            agents: vec![AgentFrame {
                x,
                y: Some(y),
                action: action.into(),
                snap,
                ..default()
            }],
            ..default()
        }
    }

    fn replay() -> Replay {
        let mut replay = Replay::default();
        replay.register::<WalkHistory>();
        replay
    }

    #[test]
    fn gait_follows_distance_and_freezes_when_travel_stops() {
        let mut slow = replay();
        slow.push_frame(frame(0, Some(0.0), 0.0, "move", false));
        slow.push_frame(frame(20, Some(9.0), 0.0, "move", false));
        slow.push_frame(frame(40, Some(9.0), 0.0, "move", false));
        let mut fast = replay();
        fast.push_frame(frame(0, Some(0.0), 0.0, "move", false));
        fast.push_frame(frame(10, Some(9.0), 0.0, "move", false));
        assert_eq!(cycle(&slow, 0, 20.0), 0.5);
        assert_eq!(cycle(&fast, 0, 10.0), cycle(&slow, 0, 20.0));
        assert_eq!(cycle(&slow, 0, 10.0), 0.25);
        assert_eq!(cycle(&slow, 0, 40.0), cycle(&slow, 0, 20.0));
        // Asking for a later pose does not change an earlier paused sample.
        assert_eq!(cycle(&slow, 0, 10.0), 0.25);
    }

    #[test]
    fn gait_accounts_for_turns_and_replaced_frames() {
        let mut replay = replay();
        replay.push_frame(frame(0, Some(0.0), 0.0, "move", false));
        replay.push_frame(frame(10, Some(4.0), 0.0, "move", false));
        replay.push_frame(frame(20, Some(4.0), 5.0, "noop", false));
        assert_eq!(cycle(&replay, 0, 20.0), 0.5);
        replay.push_frame(frame(20, Some(4.0), 2.0, "noop", false));
        assert!((cycle(&replay, 0, 20.0) - 1.0 / 3.0).abs() < 1e-6);
        // Rewind and replay derive the same phase from the corrected path.
        replay.push_frame(frame(10, Some(3.0), 0.0, "move", false));
        replay.push_frame(frame(20, Some(3.0), 3.0, "noop", false));
        assert!((cycle(&replay, 0, 20.0) - 1.0 / 3.0).abs() < 1e-6);
    }

    #[test]
    fn an_active_move_with_no_displacement_has_no_walking_weight() {
        let mut replay = replay();
        replay.push_frame(frame(0, Some(0.0), 0.0, "move", false));
        replay.push_frame(frame(10, Some(9.0), 0.0, "move", false));
        replay.push_frame(frame(20, Some(9.0), 0.0, "move", false));
        assert_eq!(traveling(&replay, 0, 5.0), Some(true));
        assert_eq!(traveling(&replay, 0, 10.0), Some(false));
        assert_eq!(traveling(&replay, 0, 15.0), Some(false));
        assert_eq!(traveling(&replay, 0, 20.0), Some(false));
        assert_eq!(cycle(&replay, 0, 15.0), 0.5);
        assert_eq!(traveling(&replay, 0, 5.0), Some(true));
    }

    #[test]
    fn the_drawn_stride_eases_with_the_body() {
        let mut replay = replay();
        replay.episode.tick_rate = Some(60.0);
        for tick in (0..=60u64).step_by(2) {
            let x = tick.saturating_sub(20).min(24) as f32 * 1.5;
            replay.push_frame(frame(tick, Some(x), 0.0, "move", false));
        }
        // On a steady stretch the eased phase is the recorded one.
        for ahead in [true, false] {
            let lag = if ahead { 0.0 } else { 6.0 };
            assert!(
                (cycle_in(&replay, 0, 33.0, ahead) - cycle(&replay, 0, 33.0 - lag)).abs() < 1e-4
            );
        }
        // Through the start the phase moves with no step.
        let mut last = cycle_in(&replay, 0, 10.0, true);
        let mut tick = 10.0;
        while tick < 60.0 {
            tick += 0.25;
            let now = cycle_in(&replay, 0, tick, true);
            assert!((now - last).rem_euclid(1.0) < 0.03, "tick {tick}");
            last = now;
        }
    }

    #[test]
    fn unknown_and_snapped_positions_never_supply_a_hidden_stride() {
        let mut replay = replay();
        replay.push_frame(frame(0, Some(0.0), 0.0, "move", true));
        replay.push_frame(frame(10, Some(100.0), 0.0, "move", true));
        assert_eq!(cycle(&replay, 0, 5.0), 0.0);
        replay.push_frame(frame(20, None, 0.0, "move", false));
        replay.push_frame(frame(30, Some(200.0), 0.0, "move", false));
        assert_eq!(cycle(&replay, 0, 30.0), 0.0);
        replay.push_frame(frame(40, Some(209.0), 0.0, "move", false));
        assert_eq!(cycle(&replay, 0, 40.0), 0.5);
    }
}
