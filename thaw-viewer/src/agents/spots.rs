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

use super::{COLLOCATED_SPREAD, STAND_REACH, STANDS, stand_offset};
use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

/// World units within which two scientists share a spot, and within which
/// one has not left it.
pub(super) const SHARED: f32 = 2.0;
/// World units between two sides of a spot, at the least.
pub(super) const SIDES_APART: f32 = 9.5;
/// Frames read back when no app has set the table up.
const LOOKBACK: usize = 600;

/// Where a scientist stands, or is just passing, and its side of the spot.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(super) struct Spot {
    pub at: Vec2,
    pub side: u8,
    /// Where it was last seen, never far from `at`.
    pub last: Vec2,
    /// How it came with a teammate, while they share the spot.
    pub pair: Option<Pair>,
}

/// Two on their way together, or standing where they came to together.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(super) struct Pair {
    /// The way they go, or came.
    pub way: Vec2,
    /// The line across it that they run on (`swing`).
    pub across: Vec2,
    pub walking: bool,
}

impl Pair {
    /// Which way round from its place beside the other is behind it.
    fn back(&self) -> f32 {
        if self.across.perp_dot(self.way) > 0.0 {
            -1.0
        } else {
            1.0
        }
    }

    /// The mean of weighted `steps`, each with the line it was taken from and
    /// in order of time, going round the other and never through it: the
    /// short way, or behind where the two ways are much the same.
    pub(super) fn round(&self, steps: &[(Vec2, Vec2, f32)]) -> Vec2 {
        use std::f32::consts::{PI, TAU};
        let (mut line, mut angle, mut out, mut total) = (Vec2::ZERO, 0.0, 0.0, 0.0);
        let mut last: Option<(f32, f32)> = None;
        for (across, step, weight) in steps {
            // Counted from square ahead of the other, by way of behind.
            let place = (self.back() * across.angle_to(*step) + 0.5 * PI).rem_euclid(TAU);
            let turn = last.map_or(place - 0.5 * PI, |(before, turn)| {
                let behind = place - before;
                let short = (behind + PI).rem_euclid(TAU) - PI;
                turn + if short.abs() < 0.6 * PI {
                    short
                } else {
                    behind
                }
            });
            last = Some((place, turn));
            angle += weight * turn;
            line += *across * *weight;
            out += step.length() * weight;
            total += weight;
        }
        let turn = Vec2::from_angle(self.back() * angle / total);
        turn.rotate(line.normalize_or(self.across)) * out / total
    }

    /// Turns from its place beside the other, in halves of a circle: back
    /// behind the other first, where the road is clear, then ahead of it.
    fn turns(&self) -> [f32; 8] {
        let back = self.back();
        [0.0, 0.25, 0.5, -0.25, -0.5, 0.75, -0.75, 1.0].map(|turn| turn * back)
    }
}

/// World units a pair walks to swing most of the way round after a turn.
const SWING: f32 = 30.0;
/// A scientist who moves farther than this in a tick was put there.
const PLACED: f32 = 24.0;
/// The most it swings in one tick, in radians.
const SWING_RATE: f32 = 0.08;

/// Side `side` of a pair, or of more who came together, on the line `across`.
fn along(across: Vec2, side: usize) -> Vec2 {
    let out = COLLOCATED_SPREAD * side.div_ceil(2) as f32;
    across * if side % 2 == 1 { out } else { -out }
}

/// How near the camp's center two set off together from their stands.
const SETTING_OFF: f32 = 40.0;

/// `across` swung toward the line across `moved`, to whichever end of that
/// line is nearer, so a teammate never passes through the other. Two just
/// setting off take the end nearest `from`.
fn swing(across: Option<Vec2>, from: Vec2, moved: Vec2) -> Vec2 {
    let line = moved.normalize().perp();
    let from = across.unwrap_or(from);
    let to = if line.dot(from) < 0.0 { -line } else { line };
    let Some(across) = across else {
        return to;
    };
    let gain = 1.0 - (-moved.length() / SWING).exp();
    let turn = (across.angle_to(to) * gain).clamp(-SWING_RATE, SWING_RATE);
    Vec2::from_angle(turn).rotate(across)
}

#[derive(Clone, Default)]
pub(crate) struct Spots(Vec<ChangeList<Option<Spot>>>);

/// The steps to the first `count` sides of a spot. Sides one and two lie
/// along the diagonal that leaves a herd's feeding line clear
/// (`art::fauna_spacing`), three and four across it, and more a step farther
/// out. A side with something in the way (`clear`) turns to the nearest open
/// place, so two who walk in together do not cross over at the end. Those
/// who came together keep the line across their way that they came in on.
pub(super) fn steps(count: usize, pair: Option<&Pair>, clear: impl Fn(Vec2) -> bool) -> Vec<Vec2> {
    let ring = |side: usize| 1.0 + (side / 4) as f32;
    let step = |side: usize, turn: f32| {
        if let Some(pair) = pair {
            let turn = Vec2::from_angle(turn * std::f32::consts::PI);
            return turn.rotate(along(pair.across, side + 1));
        }
        let angle = [0.25, 1.25, 0.75, 1.75][side % 4] + turn;
        Vec2::from_angle(angle * std::f32::consts::PI) * COLLOCATED_SPREAD * ring(side)
    };
    let mut steps: Vec<Vec2> = Vec::with_capacity(count);
    for side in 0..count {
        let turns = pair.map_or_else(
            || {
                let eighths = (1..8).flat_map(|k| [k as f32 / 8.0, k as f32 / -8.0]);
                std::iter::once(0.0).chain(eighths).chain([1.0]).collect()
            },
            |pair| pair.turns().to_vec(),
        );
        // In the ring where it belongs, else a little farther out.
        let open = [1.0, 1.4, 1.8]
            .into_iter()
            .flat_map(|out| turns.iter().map(move |turn| (out, *turn)))
            .map(|(out, turn)| step(side, turn) * out)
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
        // Those who stay keep their sides. Then those who walk on together
        // keep theirs, and whoever has none left chooses last.
        let mut now: Vec<Option<Spot>> = before
            .iter()
            .zip(&here)
            .map(|(spot, p)| spot.filter(|s| p.is_some_and(|p| p.distance(s.at) < SHARED)))
            .collect();
        for (keeping, k) in [true, false]
            .into_iter()
            .flat_map(|keeping| (0..count).map(move |k| (keeping, k)))
        {
            let (None, Some(at)) = (now[k], here[k]) else {
                continue;
            };
            let taken: Vec<u8> = (0..count)
                .filter(|&j| j != k && share(map, j, k, at))
                .filter_map(|j| now[j])
                .filter(|s| s.at.distance(at) < SHARED)
                .map(|s| s.side)
                .collect();
            let others: Vec<u8> = (0..count)
                .filter(|&j| {
                    j != k
                        && share(map, j, k, at)
                        && here[j].is_some_and(|q| q.distance(at) < SHARED)
                })
                .map(|j| before[j].map_or(0, |s| s.side))
                .collect();
            let kept = before[k]
                .map(|s| s.side)
                .filter(|_| !others.is_empty())
                // Whoever had the middle is gone, so the outermost takes it.
                .map(|s| {
                    if others.iter().all(|&o| 0 < o && o < s) {
                        0
                    } else {
                        s
                    }
                })
                .filter(|s| !taken.contains(s));
            let side = match kept {
                Some(side) => side,
                None if keeping => continue,
                None => free(taken.iter().copied()),
            };
            now[k] = Some(Spot {
                at,
                side,
                last: at,
                pair: None,
            });
        }
        for k in 0..count {
            let (Some(at), Some(mut spot)) = (here[k], now[k]) else {
                continue;
            };
            let moved = |k: usize| {
                before[k]
                    .zip(here[k])
                    .map_or(Vec2::ZERO, |(s, p)| p - s.last)
            };
            let near = |j: &usize| {
                *j != k
                    && share(map, *j, k, at)
                    && here[*j].is_some_and(|q| q.distance(at) < SHARED)
            };
            let mine = moved(k);
            let walks = |v: Vec2| v.length() > 0.01 && v.length() < PLACED;
            spot.last = at;
            spot.pair = before[k]
                .and_then(|s| s.pair)
                .filter(|_| (0..count).any(|j| near(&j)))
                .map(|pair| Pair {
                    walking: false,
                    ..pair
                });
            // In step: one coming in on somebody who stands there is not.
            let mut company = (0..count)
                .filter(|j| near(j) && walks(moved(*j)) && moved(*j).distance(mine) < 1.0)
                .peekable();
            if walks(mine) && company.peek().is_some() {
                let mut across = spot.pair.map(|p| p.across);
                let mut sides = [(spot.side == 0).then_some(k), (spot.side == 1).then_some(k)];
                let mut others = 0;
                for j in company {
                    others += 1;
                    let known = before[j].and_then(|s| s.pair).map(|p| p.across);
                    across = across.or(known);
                    if let Some(side) = now[j].and_then(|s| sides.get_mut(usize::from(s.side))) {
                        *side = Some(j);
                    }
                }
                // Side one of a standing pair lies this way (`steps`). Two
                // who leave the camp each keep to the side their stand is on.
                let camp = map.zones.iter().find(|z| z.is_outpost);
                let from = camp
                    .filter(|z| at.distance(Vec2::new(z.x, z.y)) < SETTING_OFF)
                    .and(sides[0].zip(sides[1]).filter(|_| others == 1))
                    .map_or(Vec2::ONE, |(a, b)| stand_offset(b) - stand_offset(a));
                spot.pair = Some(Pair {
                    way: mine.normalize(),
                    across: swing(across, from, mine),
                    walking: true,
                });
            }
            now[k] = Some(spot);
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

#[cfg(test)]
mod tests {
    use super::*;

    /// From one end of the line to the other a step goes round behind, and
    /// from there on to a place ahead it takes the short way.
    #[test]
    fn a_changing_step_goes_round_the_other_and_never_through() {
        let pair = Pair {
            way: Vec2::X,
            across: Vec2::Y,
            walking: true,
        };
        let out = COLLOCATED_SPREAD;
        for (from, to, by) in [
            (Vec2::Y, Vec2::NEG_Y, Vec2::NEG_X),
            (Vec2::NEG_Y, Vec2::Y, Vec2::NEG_X),
            (Vec2::NEG_Y, Vec2::X, Vec2::new(1.0, -1.0).normalize()),
        ] {
            let at = |w: f32| pair.round(&[(Vec2::Y, to * out, w), (Vec2::Y, from * out, 1.0 - w)]);
            assert!(
                at(0.5).distance(by * out) < 0.1,
                "{from} to {to}: {}",
                at(0.5)
            );
            for w in 0..100 {
                let (a, b) = (at(w as f32 / 100.0), at((w + 1) as f32 / 100.0));
                assert!((a.length() - out).abs() < 0.01 && a.distance(b) < 0.5);
            }
        }
    }
}
