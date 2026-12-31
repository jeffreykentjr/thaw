//! Continuous scientist motion from the replay's coarse positions.
//!
//! The sim moves a scientist in straight steps between frames: full speed
//! on the first tick of a move, a dead stop on arrival, and a corner taken
//! in one frame. Drawn as recorded, the suit starts and stops like a point
//! and turns on the spot. This module turns the recorded path into a body
//! path, a pure function of the replay's frames and the tick, with no wall
//! time:
//!
//! - The drawn position is the mean of the recorded path over a short
//!   window of world time (`AHEAD_WINDOW_SECONDS`, `CAUSAL_WINDOW_SECONDS`).
//!   A box mean of a piecewise linear path is continuous in its slope, so a
//!   start eases in, a stop eases out and a corner rounds, with the
//!   acceleration bounded by the speed change over the window. The mean
//!   never leaves the convex hull of the recorded points it covers, so the
//!   suit stays on ground the path crossed.
//! - Road detours use a longer stretch of past travel in spectator views.
//!   This keeps the suit by its work as the next journey starts. On an
//!   open map the spectator window stays centered. A focused seat's
//!   window and the first-person eye's window end at the tick. They read
//!   no frame beyond the one the playhead is interpolating toward, the same
//!   rule as `Replay::agent_position`, so a seat cannot see a scientist
//!   turn or stop before it has. That costs a lag of half the window.
//! - A held (snapped) position or an unknown one is a hard cut: the window
//!   stops at the jump, so a last-known teammate marker never glides along
//!   a path the seat did not see.
//! - The work reach (`reach_weight`) peaks at a beat's impact, the tick its
//!   effects land on, so the hand and the burst agree.
//!
//! The gait phase (`locomotion::cycle_in`) takes the same window over the
//! distance walked, so the stride matches the eased body speed.

use std::ops::{Add, Mul};

use bevy::prelude::*;

use crate::fx::beats::{BeatKind, BeatTable, HOLD_END, IMPACT};
use crate::overlay_fog::FogView;
use crate::replay::{Frame, Replay};

/// The width of a spectator's centered window, world seconds.
pub const AHEAD_WINDOW_SECONDS: f32 = 0.3;
/// The extra distance around a building needs more time to change speed.
/// Bias the spectator window toward the past to keep departures close
/// to the work that precedes them.
const ROAD_WINDOW_SECONDS: f32 = 0.5;
const ROAD_LAG_SECONDS: f32 = 0.12;
/// The width of a seat's or the eye's trailing window, world seconds. The
/// drawn suit trails the recorded one by half of it.
pub const CAUSAL_WINDOW_SECONDS: f32 = 0.2;
/// A spectator's body heading reads the path this far ahead, world seconds,
/// so the suit starts its turn before the corner instead of after it.
pub const HEADING_LEAD_SECONDS: f32 = 0.1;

/// Whether this view may read frames after the playhead: a spectator may, a
/// focused seat may not (the same rule as the scientist's heading had).
pub fn may_look_ahead(fog: &FogView) -> bool {
    !(fog.on && fog.focus.is_some())
}

/// The recorded value of one quantity of one scientist, frame by frame.
trait Track {
    type Value: Copy + PartialEq + Add<Output = Self::Value> + Mul<f32, Output = Self::Value>;
    fn at(&self, frame: &Frame) -> Option<Self::Value>;
    /// The value holds at `frame` until the next frame instead of moving
    /// toward it.
    fn holds(&self, frame: &Frame) -> bool;
    fn same(&self, a: Self::Value, b: Self::Value) -> bool;
}

struct Position(usize);

impl Track for Position {
    type Value = Vec2;
    fn at(&self, frame: &Frame) -> Option<Vec2> {
        let a = frame.agents.get(self.0)?;
        Some(Vec2::new(a.x?, a.y?))
    }
    fn holds(&self, frame: &Frame) -> bool {
        frame.agents.get(self.0).is_some_and(|a| a.snap)
    }
    fn same(&self, a: Vec2, b: Vec2) -> bool {
        a == b
    }
}

/// One stretch of a track between two frames: piece `p` runs from frame
/// `p` to frame `p + 1`; piece -1 is before the first frame and piece
/// `n - 1` after the last, both held.
struct Piece<V> {
    start: f32,
    end: f32,
    from: V,
    to: V,
}

fn piece<T: Track>(frames: &[Frame], track: &T, p: isize) -> Option<Piece<T::Value>> {
    let n = frames.len() as isize;
    if p < 0 {
        let v = track.at(&frames[0])?;
        return Some(Piece {
            start: f32::NEG_INFINITY,
            end: frames[0].tick as f32,
            from: v,
            to: v,
        });
    }
    let a = &frames[p as usize];
    let from = track.at(a)?;
    if p == n - 1 {
        return Some(Piece {
            start: a.tick as f32,
            end: f32::INFINITY,
            from,
            to: from,
        });
    }
    let b = &frames[p as usize + 1];
    let to = match track.at(b) {
        Some(to) if !track.holds(a) => to,
        _ => from,
    };
    Some(Piece {
        start: a.tick as f32,
        end: b.tick as f32,
        from,
        to,
    })
}

/// Whether piece `p` runs into piece `p + 1` with no jump.
fn joins<T: Track>(frames: &[Frame], track: &T, p: isize) -> bool {
    match (piece(frames, track, p), piece(frames, track, p + 1)) {
        (Some(a), Some(b)) => track.same(a.to, b.from),
        _ => false,
    }
}

impl<V: Copy + Add<Output = V> + Mul<f32, Output = V>> Piece<V> {
    /// The track's share at `t` (inside the piece), 0 at its start.
    fn share(&self, t: f32) -> f32 {
        if self.start.is_finite() && self.end.is_finite() && self.end > self.start {
            ((t - self.start) / (self.end - self.start)).clamp(0.0, 1.0)
        } else {
            0.0
        }
    }

    fn value(&self, t: f32) -> V {
        let s = self.share(t);
        self.from * (1.0 - s) + self.to * s
    }

    /// The integral of the piece over `[lo, hi]` (inside it): the piece is
    /// linear, so its length times its middle value.
    fn integral(&self, lo: f32, hi: f32) -> V {
        self.value((lo + hi) * 0.5) * (hi - lo)
    }
}

/// The mean of a track over `[tick - behind, tick + ahead]`, cut short at
/// the nearest jump on either side. None where the track is unknown at
/// `tick`.
fn window_mean<T: Track>(
    replay: &Replay,
    track: &T,
    tick: f32,
    behind: f32,
    ahead: f32,
) -> Option<T::Value> {
    let frames = &replay.frames;
    if frames.is_empty() {
        return None;
    }
    let home = frames.partition_point(|f| f.tick as f32 <= tick) as isize - 1;
    let here = piece(frames, track, home)?;
    let (lo, hi) = (tick - behind, tick + ahead);
    if hi <= lo {
        return Some(here.value(tick));
    }
    let mut still_since = here.start;
    let mut sum = here.integral(here.start.max(lo), here.end.min(hi));
    let mut span = here.end.min(hi) - here.start.max(lo);
    let last = frames.len() as isize - 1;
    let mut p = home;
    while p < last && (frames[(p + 1) as usize].tick as f32) < hi && joins(frames, track, p) {
        p += 1;
        let next = piece(frames, track, p)?;
        let end = next.end.min(hi);
        sum = sum + next.integral(next.start, end);
        span += end - next.start;
    }
    let (forward_sum, forward_span) = (sum, span);
    let mut p = home;
    while p >= 0 && frames[p as usize].tick as f32 > lo && joins(frames, track, p - 1) {
        p -= 1;
        let prev = piece(frames, track, p)?;
        if prev.end == still_since && prev.from == prev.to {
            still_since = prev.start;
        }
        let start = prev.start.max(lo);
        sum = sum + prev.integral(start, prev.end);
        span += prev.end - start;
    }
    if span <= 1e-6 {
        return Some(here.value(tick));
    }
    let mean = sum * (1. / span);
    // At a road stop, ease out the tail of the previous step between a
    // quarter and a third of a second. Preserve the entire forward part
    // of the integral. Suppressing it here makes the next departure snap.
    // Both the suit and its gait use this, and a live seat stays causal.
    if ahead > 0. && behind > ahead && here.from == here.to && still_since > lo {
        let seconds = (tick - still_since) / crate::fx::tick_rate(&replay.episode);
        let u = ((seconds - 0.25) * 12.).clamp(0., 1.);
        let weight = u * u * (3. - 2. * u);
        let settled = (forward_sum + here.from * (span - forward_span)) * (1. / span);
        return Some(mean * (1. - weight) + settled * weight);
    }
    Some(mean)
}

/// The part of `[tick - behind, tick + ahead]` with no jump in the track,
/// as `window_mean` cuts it.
fn unbroken<T: Track>(
    replay: &Replay,
    track: &T,
    tick: f32,
    behind: f32,
    ahead: f32,
) -> Option<(f32, f32)> {
    let frames = &replay.frames;
    if frames.is_empty() {
        return None;
    }
    let home = frames.partition_point(|f| f.tick as f32 <= tick) as isize - 1;
    piece(frames, track, home)?;
    let (mut lo, mut hi) = (tick - behind, tick + ahead);
    let last = frames.len() as isize - 1;
    let mut p = home;
    while p < last && (frames[(p + 1) as usize].tick as f32) < hi {
        if !joins(frames, track, p) {
            hi = frames[(p + 1) as usize].tick as f32;
            break;
        }
        p += 1;
    }
    let mut p = home;
    while p >= 0 && frames[p as usize].tick as f32 > lo {
        if !joins(frames, track, p - 1) {
            lo = frames[p as usize].tick as f32;
            break;
        }
        p -= 1;
    }
    Some((lo, hi))
}

/// The ticks the body path of scientist `agent` averages over at `tick`:
/// the view's window, cut at the nearest jump on either side.
pub fn body_window(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> Option<(f32, f32)> {
    let (behind, forward) = window_ticks(replay, ahead);
    unbroken(replay, &Position(agent), tick, behind, forward)
}

/// Whether scientist `agent` jumps in the recording after `from` and by
/// `to`: it appears, disappears, or leaves a held position in one frame.
pub fn jumps(replay: &Replay, agent: usize, from: f32, to: f32) -> bool {
    unbroken(replay, &Position(agent), to, to - from, 0.0).is_none_or(|(lo, _)| lo > from)
}

/// The window behind and ahead of the tick, in ticks, for a view.
pub fn window_ticks(replay: &Replay, ahead: bool) -> (f32, f32) {
    let hz = crate::fx::tick_rate(&replay.episode);
    if ahead {
        if replay.map.routes.is_empty() {
            let half = AHEAD_WINDOW_SECONDS * hz * 0.5;
            return (half, half);
        }
        let half = ROAD_WINDOW_SECONDS * hz * 0.5;
        let lag = ROAD_LAG_SECONDS * hz;
        (half + lag, half - lag)
    } else {
        (CAUSAL_WINDOW_SECONDS * hz, 0.0)
    }
}

/// Scientist `agent`'s body position at `tick` on the map: the recorded
/// path eased over the view's window. `ahead` is `may_look_ahead`.
pub fn position(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> Option<Vec2> {
    let (behind, forward) = window_ticks(replay, ahead);
    replay
        .path_memo
        .get(replay, (agent, tick.to_bits(), ahead), || {
            window_mean(replay, &Position(agent), tick, behind, forward)
        })
}

/// Body positions already worked out, kept across frames: a crowd asks for
/// each scientist's eased position many times a frame (the suit, its
/// heading over the turn's steps, the eye, marks and effects), and again at
/// the same grid times the next frame. A position is a function of the
/// frames round its tick, so when frames arrive the ones that could read a
/// changed or new frame (from the third last frame seen, less the window
/// ahead) are dropped; a replaced or rewound model empties it, and so does
/// growing past `PathMemo::MAX`. Only a cache: every value is the
/// computation's.
#[derive(Default)]
pub struct PathMemo(std::sync::Mutex<PathMemoInner>);

type PathKey = (usize, u32, bool);

#[derive(Default)]
struct PathMemoInner {
    model: (u64, u64, Option<u64>),
    revision: u64,
    seen: usize,
    last: Option<u64>,
    positions: std::collections::HashMap<PathKey, Option<Vec2>>,
}

impl PathMemo {
    const MAX: usize = 1 << 18;

    fn get(
        &self,
        replay: &Replay,
        key: PathKey,
        position: impl FnOnce() -> Option<Vec2>,
    ) -> Option<Vec2> {
        {
            let mut m = self.0.lock().unwrap_or_else(|e| e.into_inner());
            m.sync(replay);
            if let Some(p) = m.positions.get(&key) {
                return *p;
            }
        }
        let p = position();
        let mut m = self.0.lock().unwrap_or_else(|e| e.into_inner());
        m.sync(replay);
        if m.positions.len() >= Self::MAX {
            m.positions.clear();
        }
        m.positions.insert(key, p);
        p
    }
}

impl PathMemoInner {
    fn sync(&mut self, replay: &Replay) {
        let model = (
            replay.generation,
            replay.rewinds,
            replay.frames.first().map(|f| f.tick),
        );
        let last = replay.frames.last().map(|f| f.tick);
        if model != self.model || replay.frames.len() < self.seen {
            self.model = model;
            self.positions.clear();
        } else if replay.revision != self.revision
            || replay.frames.len() != self.seen
            || last != self.last
        {
            match self.seen.checked_sub(3).and_then(|i| replay.frames.get(i)) {
                // One mode can sync first while the other has cached values.
                // Invalidate for both actual windows at this episode's rate.
                Some(frame) => {
                    let reach = window_ticks(replay, true)
                        .1
                        .max(window_ticks(replay, false).1);
                    let stable = frame.tick as f32 - reach;
                    self.positions
                        .retain(|(_, tick, _), _| f32::from_bits(*tick) < stable);
                }
                None => self.positions.clear(),
            }
        }
        self.revision = replay.revision;
        self.seen = replay.frames.len();
        self.last = last;
    }
}

impl std::fmt::Debug for PathMemo {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("PathMemo")
    }
}

impl Clone for PathMemo {
    fn clone(&self) -> Self {
        PathMemo::default()
    }
}

/// How far the body stands from the recorded position at `tick`: added to
/// any point carried with the scientist (its markers, its effects).
pub fn offset(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> Vec2 {
    match (
        position(replay, agent, tick, ahead),
        replay.agent_position(agent, tick),
    ) {
        (Some(body), Some(recorded)) => body - recorded,
        _ => Vec2::ZERO,
    }
}

/// How long a kneeling suit takes to get up before it travels, seconds: the
/// rise at the speed the clips play it (`scientist_clips`).
pub const RISE_SECONDS: f32 = 0.21;
/// How long the suit then takes to draw level with its recorded travel.
const CATCH_UP_SECONDS: f32 = 0.7;
/// How shortly before setting off a gather still has the suit on its knee.
const KNEELING_SECONDS: f32 = 0.25;

/// How long ago in seconds scientist `agent`'s eased path left a gather, for
/// the latest departure whose rise or catching up is still under way at
/// `tick`, with the lag it leaves. The recording sets off from a gather in
/// one tick; a suit has to get off its knee first.
fn departure(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> Option<(f32, f32)> {
    let hz = crate::fx::tick_rate(&replay.episode);
    let (_, forward) = window_ticks(replay, ahead);
    let reach = (RISE_SECONDS + CATCH_UP_SECONDS) * hz;
    let track = Position(agent);
    let frames = &replay.frames;
    let mut worst: Option<(f32, f32)> = None;
    let mut p = frames.partition_point(|f| f.tick as f32 <= tick + forward) as isize - 1;
    while p > 0 && frames[p as usize].tick as f32 - forward > tick - reach {
        let left = frames[p as usize].tick;
        let sets_off = matches!(
            (piece(frames, &track, p - 1), piece(frames, &track, p)),
            (Some(rest), Some(go)) if rest.from == rest.to
                && rest.to == go.from
                && go.from.distance_squared(go.to) > 1e-4
        );
        if sets_off
            && frames[..=p as usize]
                .iter()
                .rev()
                .take_while(|f| (left - f.tick) as f32 <= KNEELING_SECONDS * hz)
                .filter_map(|f| Some((f.tick, f.agents.get(agent)?)))
                .any(|(at, a)| super::actors::verb(a.display_action(at)) == "gather")
        {
            let since = (tick + forward - left as f32) / hz;
            let u = ((since - RISE_SECONDS) / CATCH_UP_SECONDS).clamp(0.0, 1.0);
            let lag = since.min(RISE_SECONDS) * (1.0 - u * u * (3.0 - 2.0 * u));
            if worst.is_none_or(|(_, most)| lag > most) {
                worst = Some((since, lag));
            }
        }
        p -= 1;
    }
    worst
}

/// The tick whose place and facing scientist `agent`'s suit is drawn with at
/// `tick`: `tick` itself, but for the moments after a gather, when the suit
/// gets up where it knelt and then draws level with the recording. It never
/// runs ahead of `tick`, and the first-person eye does not use it.
pub fn suit_tick(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> f32 {
    let Some((_, lag)) = departure(replay, agent, tick, ahead) else {
        return tick;
    };
    let drawn = tick - lag * crate::fx::tick_rate(&replay.episode);
    drawn.max(super::presence::since(replay, agent, tick).min(tick))
}

/// Whether the suit is getting up from a gather to set off at `tick`.
pub fn rising(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> bool {
    departure(replay, agent, tick, ahead).is_some_and(|(since, _)| since <= RISE_SECONDS)
}

/// A scalar track sampled from the frames by a closure, linear between
/// frames and never jumping: the walked distance of `locomotion`.
pub(super) struct Scalar<F: Fn(&Frame) -> Option<f32>>(pub F);

impl<F: Fn(&Frame) -> Option<f32>> Track for Scalar<F> {
    type Value = f32;
    fn at(&self, frame: &Frame) -> Option<f32> {
        (self.0)(frame)
    }
    fn holds(&self, _frame: &Frame) -> bool {
        false
    }
    fn same(&self, _a: f32, _b: f32) -> bool {
        true
    }
}

/// The mean of a scalar track over the view's window.
pub(super) fn scalar_mean<F: Fn(&Frame) -> Option<f32>>(
    replay: &Replay,
    track: &Scalar<F>,
    tick: f32,
    ahead: bool,
) -> Option<f32> {
    let (behind, forward) = window_ticks(replay, ahead);
    window_mean(replay, track, tick, behind, forward)
}

/// How far a beat's reach has gone at progress `u`, 0 to 1: it builds
/// through the anticipation, peaks at the impact (`IMPACT`), holds to
/// `HOLD_END` and settles. The hand is on the work at the tick the beat's
/// effects land.
pub fn reach_weight(u: f32) -> f32 {
    let smooth = |a: f32| {
        let a = a.clamp(0.0, 1.0);
        a * a * (3.0 - 2.0 * a)
    };
    if u <= 0.0 || u >= 1.0 {
        0.0
    } else if u < IMPACT {
        smooth(u / IMPACT)
    } else if u < HOLD_END {
        1.0
    } else {
        1.0 - smooth((u - HOLD_END) / (1.0 - HOLD_END))
    }
}

/// Whether a beat of this kind reaches with the hands. A repel thrusts at
/// an animal with the beat's own bend, not a reach.
pub fn reaches(kind: BeatKind) -> bool {
    matches!(
        kind,
        BeatKind::Gather | BeatKind::Deposit | BeatKind::Process
    )
}

/// The cargo scientist `agent` shows at `tick`: during a deposit beat, up
/// to its impact, the cargo it carried before the deposit, which the hand
/// then passes into the station; otherwise the frame's. The earlier frame
/// is this scientist's own, so it shows nothing the frame at the deposit
/// did not already reveal.
pub fn shown_cargo(replay: &Replay, agent: usize, tick: f32) -> Option<&[String]> {
    let table = replay.table::<BeatTable>();
    if let Some((beat, u)) = table.and_then(|t| t.active(agent, tick))
        && beat.kind == BeatKind::Deposit
        && u < IMPACT
    {
        let before = replay.frame(beat.observed_tick() as f32 - 0.5);
        if before.tick < beat.observed_tick()
            && let Some(state) = before.agents.get(agent)
        {
            return Some(&state.carrying);
        }
    }
    Some(&replay.try_frame(tick)?.agents.get(agent)?.carrying)
}

/// Seconds a new piece of cargo takes to grow into its place on the pack.
const LOAD_SECONDS: f32 = 0.25;
/// The longest a gather waits its turn in the beat queue and reaches, seconds.
const LOAD_WAIT: f32 = 1.0;

/// The size of each slot's piece on the pack, 0 (just taken) to 1. A gathered piece is taken when the hand is on the node, or
/// when the scientist walks off before that; any other as it is first seen.
/// Reads no frame after `tick`.
pub fn loaded(replay: &Replay, agent: usize, tick: f32) -> [f32; 4] {
    let mut out = [1.0; 4];
    let (Some(shown), false) = (shown_cargo(replay, agent, tick), replay.frames.is_empty()) else {
        return out;
    };
    fn item(entry: &str) -> &str {
        entry.rsplit_once(" x").map_or(entry, |(item, _)| item)
    }
    let rate = crate::fx::tick_rate(&replay.episode);
    let oldest = tick - (LOAD_SECONDS + LOAD_WAIT) * rate;
    let frames = &replay.frames[..=replay.sample(tick).a];
    for (slot, out) in out.iter_mut().enumerate().take(shown.len()) {
        let name = item(&shown[slot]);
        let nth = shown[..=slot].iter().filter(|e| item(e) == name).count();
        let has = |frame: &Frame| {
            frame
                .agents
                .get(agent)
                .is_some_and(|a| a.carrying.iter().filter(|e| item(e) == name).count() >= nth)
        };
        // The first frame of the latest run that carries it.
        let run = frames
            .iter()
            .rev()
            .take_while(|f| has(f))
            .take_while(|f| f.tick as f32 >= oldest);
        let count = run.count();
        if count == 0 || count == frames.len() {
            continue;
        }
        let first = frames.len() - count;
        let seen = frames[first].tick;
        if has(&frames[first - 1]) {
            continue;
        }
        let mut taken = replay
            .table::<BeatTable>()
            .and_then(|table| table.gather_impact(agent, seen))
            .map_or(seen as f32, |impact| impact.max(seen as f32));
        // A gather cut short by a walk never puts the hand on the node.
        if let Some(left) = frames[first..]
            .iter()
            .take_while(|f| (f.tick as f32) < taken)
            .find(|f| {
                f.agents
                    .get(agent)
                    .is_some_and(|a| crate::art::actors::verb(&a.action) == "move")
            })
        {
            taken = left.tick as f32;
        }
        let grown = ((tick - taken) / (LOAD_SECONDS * rate)).clamp(0.0, 1.0);
        *out = grown * grown * (3.0 - 2.0 * grown);
    }
    out
}

/// How far the carried cargo has moved from the chest to the reaching
/// hand at deposit progress `u`, 0 to 1: all the way by the impact, where
/// it is handed over and leaves the suit.
pub fn cargo_to_hand(kind: BeatKind, u: f32) -> f32 {
    if kind != BeatKind::Deposit || !(0.0..IMPACT).contains(&u) {
        return 0.0;
    }
    reach_weight(u)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::AgentFrame;

    fn at(tick: u64, x: f32, y: f32) -> Frame {
        Frame {
            tick,
            agents: vec![AgentFrame {
                x: Some(x),
                y: Some(y),
                action: "move".into(),
                ..default()
            }],
            ..default()
        }
    }

    #[test]
    fn causal_lookup_invalidates_ahead_samples_at_the_episode_tick_rate() {
        let mut replay = Replay::default();
        replay.episode.tick_rate = Some(1000.0);
        for tick in [0, 990, 995, 1000] {
            replay.push_frame(at(tick, 0.0, 0.0));
        }
        let tick = 950.0;
        let old = position(&replay, 0, tick, true);
        replay.push_frame(at(1100, 100.0, 0.0));
        // A focused camera can synchronize the shared memo before a spectator.
        position(&replay, 0, 10.0, false);
        let (behind, forward) = window_ticks(&replay, true);
        let fresh = window_mean(&replay, &Position(0), tick, behind, forward);
        assert_ne!(old, fresh, "the appended movement must affect the sample");
        assert_eq!(position(&replay, 0, tick, true), fresh);
    }

    /// Remembered body positions are the computed ones while frames arrive
    /// live, one replaces the last, and the stream rewinds; a memo that
    /// kept everything would go stale.
    #[test]
    fn remembered_positions_match_the_computed_ones_as_frames_arrive() {
        let fresh = |r: &Replay, tick: f32, ahead: bool| {
            let (behind, forward) = window_ticks(r, ahead);
            window_mean(r, &Position(0), tick, behind, forward)
        };
        let source = corner();
        let mut pushes: Vec<Frame> = source.frames.clone();
        pushes.insert(30, at(58, 400.0, 0.0));
        pushes.push(at(150, 5.0, 5.0));
        pushes.push(at(152, 7.0, 5.0));
        let mut r = Replay {
            episode: source.episode.clone(),
            ..default()
        };
        let mut stale = 0;
        for f in pushes {
            let before: Vec<_> = (0..200)
                .map(|t| (t as f32, position(&r, 0, t as f32, true)))
                .collect();
            let rewinds = r.rewinds;
            r.push_frame(f);
            let last = r.frames.last().unwrap().tick as f32;
            for ahead in [false, true] {
                for back in [0.0, 0.5, 3.0, 9.0, 30.0] {
                    let t = (last - back).max(0.0);
                    assert_eq!(position(&r, 0, t, ahead), fresh(&r, t, ahead), "tick {t}");
                }
            }
            if r.rewinds == rewinds {
                stale += before
                    .iter()
                    .filter(|(t, p)| *p != fresh(&r, *t, true))
                    .count();
            }
        }
        assert!(stale > 0);
    }

    /// A sim-like walk at 60 ticks a second with a frame every 2 ticks:
    /// stand, walk east at 1.5 units a tick, turn north, stop.
    fn corner() -> Replay {
        let mut r = Replay::default();
        r.episode.tick_rate = Some(60.0);
        r.episode.agent_count = 1;
        for tick in (0..=200u64).step_by(2) {
            let t = tick as f32;
            let (x, y) = if t < 40.0 {
                (0.0, 0.0)
            } else if t < 100.0 {
                ((t - 40.0) * 1.5, 0.0)
            } else if t < 160.0 {
                (90.0, (t - 100.0) * 1.5)
            } else {
                (90.0, 90.0)
            };
            r.push_frame(at(tick, x, y));
        }
        r
    }

    fn path(r: &Replay, ahead: bool, from: f32, to: f32, step: f32) -> Vec<Vec2> {
        let mut out = Vec::new();
        let mut t = from;
        while t <= to {
            out.push(position(r, 0, t, ahead).unwrap());
            t += step;
        }
        out
    }

    #[test]
    fn the_body_path_has_a_bounded_second_difference() {
        let r = corner();
        let step = 0.25;
        for ahead in [true, false] {
            let p = path(&r, ahead, 0.0, 200.0, step);
            let raw: Vec<Vec2> = (0..p.len())
                .map(|i| r.agent_position(0, i as f32 * step).unwrap())
                .collect();
            let worst = |q: &[Vec2]| {
                q.windows(3)
                    .map(|w| (w[0] - 2.0 * w[1] + w[2]).length())
                    .fold(0.0, f32::max)
            };
            // The recorded path jumps from rest to 1.5 units a tick in one
            // step; the eased one changes speed over the window.
            let (smooth, recorded) = (worst(&p), worst(&raw));
            assert!(recorded > 0.3, "the fixture has a hard start");
            assert!(
                smooth < recorded * 0.1,
                "ahead {ahead}: eased {smooth} against recorded {recorded}"
            );
        }
    }

    #[test]
    fn a_spectator_sees_the_recorded_position_on_a_straight_run() {
        let r = corner();
        for t in [60.0, 70.5, 81.0, 120.0, 140.25] {
            let body = position(&r, 0, t, true).unwrap();
            let recorded = r.agent_position(0, t).unwrap();
            assert!((body - recorded).length() < 1e-3, "tick {t}");
        }
        // Standing still, every view is on the spot.
        assert_eq!(position(&r, 0, 10.0, false), Some(Vec2::ZERO));
        let end = position(&r, 0, 200.0, true).unwrap();
        assert!((end - Vec2::new(90.0, 90.0)).length() < 1e-3);
    }

    /// Ticks between a frame at `cut` and the next one at `cut + 2`, the
    /// playhead's interpolation span, and the frame tick itself.
    fn between(cut: u64) -> [f32; 4] {
        let t = cut as f32;
        [t, t + 0.5, t + 1.0, t + 1.75]
    }

    #[test]
    fn a_seat_reads_no_frame_past_the_one_it_interpolates_toward() {
        let r = corner();
        for cut in [38u64, 40, 98, 100, 158, 160] {
            // Everything after the frame the playhead interpolates toward
            // goes somewhere else entirely.
            let mut changed = corner();
            for f in changed.frames.iter_mut().filter(|f| f.tick > cut + 2) {
                f.agents[0].x = Some(-500.0);
                f.agents[0].y = Some(700.0);
                f.agents[0].snap = true;
            }
            for t in between(cut) {
                assert_eq!(
                    position(&r, 0, t, false),
                    position(&changed, 0, t, false),
                    "tick {t}"
                );
            }
        }
    }

    /// The walk of `corner`, then a gather at a node with its result at
    /// tick 172, recorded through the derived tables as a replay is. With
    /// `cut`, every frame after `cut + 2` is replaced by one elsewhere,
    /// repelling, with no cargo.
    fn worked(cut: Option<u64>) -> crate::replay::ReplayRes {
        let mut r = Replay::default();
        r.episode.tick_rate = Some(60.0);
        r.episode.agent_count = 1;
        r.map.resources.push(
            serde_json::from_str(
                r#"{"id": 3, "zone_id": 0, "resource_type": "cryo_crystal", "x": 120.0, "y": 110.0}"#,
            )
            .unwrap(),
        );
        r.register::<BeatTable>();
        r.register::<super::super::locomotion::WalkHistory>();
        let walk = corner();
        for tick in (0..=240u64).step_by(2) {
            let mut f = walk
                .frames
                .iter()
                .find(|f| f.tick == tick.min(200))
                .cloned()
                .unwrap();
            f.tick = tick;
            let a = &mut f.agents[0];
            a.zone = Some(0);
            a.carrying = vec!["cryo_crystal x2".into()];
            if tick >= 160 {
                a.action = "gather".into();
                a.target = Some("node 3".into());
            }
            if tick >= 172 {
                a.last = Some("gather".into());
                a.last_result = Some("success".into());
                a.last_tick = Some(172);
            }
            if cut.is_some_and(|c| tick > c + 2) {
                a.x = Some(-900.0);
                a.y = Some(700.0);
                a.action = "repel".into();
                a.target = None;
                a.carrying.clear();
                a.last = Some("repel".into());
                a.last_tick = Some(tick);
            }
            r.push_frame(f);
        }
        crate::replay::ReplayRes(r)
    }

    #[test]
    fn the_seat_body_turn_gait_reach_and_eye_read_no_later_frame() {
        use crate::ego::{EgoInputs, body_heading, eye_pose};
        let fog = FogView::default();
        let r = worked(None);
        for cut in [38u64, 98, 100, 158, 170, 172, 180] {
            let changed = worked(Some(cut));
            let both = [&r, &changed];
            for t in between(cut) {
                let [a, b] = both.map(|r| body_heading(r, EgoInputs::default(), 0, t, false));
                assert_eq!(a, b, "turn at {t}");
                let [a, b] = both.map(|r| {
                    let p = r.agent_position(0, t).unwrap();
                    crate::agents::placed_position(r, &fog, 0, t, p, false)
                });
                assert_eq!(a, b, "body at {t}");
                let [a, b] = both.map(|r| super::super::locomotion::cycle_in(r, 0, t, false));
                assert_eq!(a, b, "gait at {t}");
                let [a, b] = both.map(|r| {
                    r.table::<BeatTable>()
                        .and_then(|table| table.active(0, t))
                        .map(|(beat, u)| (beat.kind, reach_weight(u), cargo_to_hand(beat.kind, u)))
                });
                assert_eq!(a, b, "reach at {t}");
                let [a, b] = both.map(|r| shown_cargo(r, 0, t).map(<[String]>::to_vec));
                assert_eq!(a, b, "cargo at {t}");
                let [a, b] = both.map(|r| loaded(r, 0, t));
                assert_eq!(a, b, "load at {t}");
                let [a, b] = both
                    .map(|r| eye_pose(r, None, crate::ego::FogHistory::Off, None, 0, t, t / 60.0));
                assert_eq!(a, b, "eye at {t}");
            }
        }
        // The fixture reaches its work: the gather beat plays after 172.
        let table = r.table::<BeatTable>().unwrap();
        assert!(table.active(0, 180.0).is_some());
    }

    /// A shift that gathers ore at tick 100, and walks off at `leaves`.
    fn gathered(leaves: u64) -> Replay {
        let mut r = Replay::default();
        r.episode.tick_rate = Some(60.0);
        r.episode.agent_count = 1;
        r.register::<BeatTable>();
        for tick in 0..=260u64 {
            let mut f = at(tick, 0.0, 0.0);
            let a = &mut f.agents[0];
            a.zone = Some(0);
            a.action = if tick >= leaves { "move" } else { "gather" }.into();
            a.carrying = vec!["cryo_crystal x2".into()];
            if tick >= 100 {
                a.last = Some("gather".into());
                a.last_result = Some("success".into());
                a.last_tick = Some(100);
                a.carrying.push("geothermal_ore x1".into());
            }
            if tick >= 220 {
                a.carrying[1] = "geothermal_ore x2".into();
            }
            if tick >= 240 {
                a.carrying.remove(0);
            }
            r.push_frame(f);
        }
        r
    }

    #[test]
    fn a_gathered_piece_grows_on_the_pack_once_the_hand_has_it() {
        for (leaves, taken) in [(u64::MAX, 100.0 + IMPACT * 0.95 * 60.0), (108, 108.0)] {
            let r = gathered(leaves);
            assert_eq!(loaded(&r, 0, 99.0), [1.0; 4]);
            assert_eq!(
                loaded(&r, 0, 100.0),
                [1.0, 0.0, 1.0, 1.0],
                "not on the pack yet"
            );
            assert_eq!(
                loaded(&r, 0, taken)[1],
                0.0,
                "the hand has only now closed on it"
            );
            let mut last = 0.0;
            for i in 0..=400 {
                let p = loaded(&r, 0, 100.0 + i as f32 * 0.25);
                assert_eq!(p[0], 1.0, "what it already carried stays put");
                assert!(
                    (0.0..0.05).contains(&(p[1] - last)),
                    "from {last} to {}",
                    p[1]
                );
                last = p[1];
            }
            assert_eq!(last, 1.0);
            // More of the same, or a piece handed over, brings nothing new.
            for tick in [220.0, 221.0, 240.0, 241.0] {
                assert_eq!(loaded(&r, 0, tick), [1.0; 4], "at {tick}");
            }
        }
    }

    #[test]
    fn a_seat_trails_by_half_its_window() {
        let r = corner();
        let lag = CAUSAL_WINDOW_SECONDS * 60.0 * 0.5;
        let body = position(&r, 0, 80.0, false).unwrap();
        let recorded = r.agent_position(0, 80.0 - lag).unwrap();
        assert!((body - recorded).length() < 1e-3);
    }

    #[test]
    fn the_corner_rounds_inside_the_recorded_turn() {
        let r = corner();
        let at_corner = position(&r, 0, 100.0, true).unwrap();
        // Cut inside the corner at (90, 0), never outside the walked path.
        assert!(at_corner.x < 90.0 && at_corner.y > 0.0, "{at_corner}");
        assert!(at_corner.distance(Vec2::new(90.0, 0.0)) < 10.0);
    }

    #[test]
    fn a_held_position_cuts_instead_of_gliding() {
        let mut r = Replay::default();
        r.episode.tick_rate = Some(60.0);
        let mut first = at(0, 0.0, 0.0);
        first.agents[0].snap = true;
        r.push_frame(first);
        for tick in (2..=40u64).step_by(2) {
            let mut f = at(tick, 100.0, 0.0);
            f.agents[0].snap = true;
            r.push_frame(f);
        }
        for ahead in [true, false] {
            // Before the jump the suit is on the old spot, after it on the
            // new one, with nothing in between.
            assert_eq!(position(&r, 0, 1.9, ahead), Some(Vec2::ZERO));
            assert_eq!(position(&r, 0, 2.0, ahead), Some(Vec2::new(100.0, 0.0)));
        }
    }

    #[test]
    fn the_same_tick_gives_the_same_body_every_time() {
        let r = corner();
        let a = path(&r, true, 0.0, 200.0, 0.37);
        let b = path(&r, true, 0.0, 200.0, 0.37);
        assert_eq!(a, b);
        // Asking for a later pose first does not change an earlier one.
        let late = position(&r, 0, 150.0, false);
        let early = position(&r, 0, 50.0, false);
        assert_eq!(position(&r, 0, 50.0, false), early);
        assert_eq!(position(&r, 0, 150.0, false), late);
    }

    #[test]
    fn the_reach_peaks_at_the_impact_and_rests_outside_the_beat() {
        assert_eq!(reach_weight(0.0), 0.0);
        assert_eq!(reach_weight(1.0), 0.0);
        assert_eq!(reach_weight(IMPACT), 1.0);
        assert!(reach_weight(IMPACT - 0.01) < 1.0);
        assert!(reach_weight(IMPACT - 0.01) > 0.95);
        let peak = (1..100)
            .map(|i| i as f32 / 100.0)
            .find(|&u| reach_weight(u) >= 1.0)
            .unwrap();
        assert!((peak - IMPACT).abs() <= 0.01);
        assert_eq!(cargo_to_hand(BeatKind::Gather, 0.2), 0.0);
        assert!(cargo_to_hand(BeatKind::Deposit, IMPACT - 0.01) > 0.95);
        assert_eq!(cargo_to_hand(BeatKind::Deposit, IMPACT), 0.0);
    }
}
