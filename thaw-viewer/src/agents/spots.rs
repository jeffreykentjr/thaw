//! Which side of a shared spot each scientist takes.
//!
//! The sim stands scientists on one point. Whoever is there first keeps it
//! and never moves for a newcomer. Each newcomer takes the nearest free side
//! and walks to it on the way in (`super::eased_spread`), so no suit slides
//! with its feet planted. A side is kept until its scientist leaves, whoever
//! else leaves first. Built from the frames in order, so a tick shows the
//! same sides after a pause, a seek or a rewind.

use std::any::Any;
use std::borrow::Cow;

use bevy::prelude::*;

use super::{COLLOCATED_SPREAD, STAND_REACH, STANDS};
use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

/// World units within which two scientists share a spot, and within which
/// one has not left it.
pub(super) const SHARED: f32 = 2.0;
/// World units between two sides of a spot, at the least.
pub(super) const SIDES_APART: f32 = 5.5;
/// Frames read back when no app has set the table up.
const LOOKBACK: usize = 600;

/// Where a scientist stands, or is just passing, and its side of the spot.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(super) struct Spot {
    pub at: Vec2,
    pub side: u8,
}

#[derive(Clone, Default)]
pub(crate) struct Spots(Vec<ChangeList<Option<Spot>>>);

/// The steps to the first `count` sides of a spot. Sides one and two lie
/// along the diagonal that leaves a herd's feeding line clear
/// (`art::fauna_spacing`), three and four across it, and more a step farther
/// out. A side with something in the way (`clear`) turns to the nearest open
/// place, so two who walk in together do not cross over at the end.
pub(super) fn steps(count: usize, clear: impl Fn(Vec2) -> bool) -> Vec<Vec2> {
    let ring = |side: usize| 1.0 + (side / 4) as f32;
    let step = |side: usize, turn: f32| {
        let angle = [0.25, 1.25, 0.75, 1.75][side % 4] + turn;
        Vec2::from_angle(angle * std::f32::consts::PI) * COLLOCATED_SPREAD * ring(side)
    };
    let mut steps: Vec<Vec2> = Vec::with_capacity(count);
    for side in 0..count {
        let open = [0.0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75, 1.0]
            .into_iter()
            .map(|turn| step(side, turn))
            .find(|s| clear(*s) && steps.iter().all(|t| s.distance(*t) > SIDES_APART));
        steps.push(open.unwrap_or_else(|| step(side, 0.0)));
    }
    steps
}

/// Whether `a` and `b` share the spot `at`. At the camp each scientist has
/// a stand of its own, so only those on the same stand do.
pub(super) fn share(map: &MapData, a: usize, b: usize, at: Vec2) -> bool {
    a % STANDS == b % STANDS
        || !map
            .zones
            .iter()
            .any(|z| z.is_outpost && at.distance(Vec2::new(z.x, z.y)) < STAND_REACH)
}

/// The lowest side not in `taken`.
pub(super) fn free(taken: impl Iterator<Item = u8>) -> u8 {
    let taken: Vec<u8> = taken.collect();
    (0..=u8::MAX).find(|s| !taken.contains(s)).unwrap_or(0)
}

impl Spots {
    pub(super) fn at(&self, agent: usize, tick: u64) -> Option<Spot> {
        *self.0.get(agent)?.at(tick)?
    }

    /// Whether `agent` has kept its spot since before `tick`.
    pub(super) fn standing(&self, agent: usize, tick: u64) -> bool {
        self.0
            .get(agent)
            .and_then(|list| list.since(tick))
            .is_some_and(|since| since < tick)
    }

    pub(super) fn count(&self) -> usize {
        self.0.len()
    }
}

impl DerivedTable for Spots {
    fn push(&mut self, episode: &EpisodeInfo, map: &MapData, frame: &Frame) {
        let count = self
            .0
            .len()
            .max(episode.agent_count)
            .max(frame.agents.len());
        self.0.resize_with(count, ChangeList::default);
        let before: Vec<Option<Spot>> =
            self.0.iter().map(|l| l.last().copied().flatten()).collect();
        let here: Vec<Option<Vec2>> = (0..count)
            .map(|k| {
                let a = frame.agents.get(k)?;
                Some(Vec2::new(a.x?, a.y?))
            })
            .collect();
        // Those who stay keep their sides, and the rest choose after them.
        let mut now: Vec<Option<Spot>> = before
            .iter()
            .zip(&here)
            .map(|(spot, p)| spot.filter(|s| p.is_some_and(|p| p.distance(s.at) < SHARED)))
            .collect();
        for k in 0..count {
            let (None, Some(at)) = (now[k], here[k]) else {
                continue;
            };
            let taken: Vec<u8> = (0..count)
                .filter(|&j| j != k && share(map, j, k, at))
                .filter_map(|j| now[j])
                .filter(|s| s.at.distance(at) < SHARED)
                .map(|s| s.side)
                .collect();
            // Two walking together keep their sides of each other.
            let together = (0..count).any(|j| {
                j != k && share(map, j, k, at) && here[j].is_some_and(|q| q.distance(at) < SHARED)
            });
            let side = before[k]
                .map(|s| s.side)
                .filter(|s| together && !taken.contains(s))
                .unwrap_or_else(|| free(taken.iter().copied()));
            now[k] = Some(Spot { at, side });
        }
        for (list, spot) in self.0.iter_mut().zip(now) {
            list.set(frame.tick, spot);
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        for list in &mut self.0 {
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

pub(crate) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Spots>();
}

/// The table, or without one the sides worked out from the last frames.
pub(super) fn spots(replay: &Replay, tick: f32) -> Cow<'_, Spots> {
    if let Some(table) = replay.table::<Spots>() {
        return Cow::Borrowed(table);
    }
    let end = replay.frames.partition_point(|f| f.tick as f32 <= tick);
    let mut table = Spots::default();
    for frame in &replay.frames[end.saturating_sub(LOOKBACK)..end] {
        table.push(&replay.episode, &replay.map, frame);
    }
    Cow::Owned(table)
}
