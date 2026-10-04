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

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<WalkHistory>();
}

/// The fraction of the walk cycle at the current rendered ground position.
/// Stops hold their phase; changing speed changes cadence without a phase jump.
pub(super) fn cycle(replay: &Replay, agent: usize, tick: f32) -> f32 {
    let distance = || {
        let history = replay.table::<WalkHistory>()?.0.get(agent)?;
        let sample = replay.sample(tick);
        let a = history.at(replay.frames.get(sample.a)?.tick)?;
        let b = history.at(replay.frames.get(sample.b)?.tick)?;
        Some(a.distance + (b.distance - a.distance) * f64::from(sample.alpha))
    };
    // A per-scientist offset retains distinct poses without changing stride.
    (distance().unwrap_or(0.0) / STRIDE + agent as f64 * 0.13).rem_euclid(1.0) as f32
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
