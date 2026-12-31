//! Drawn scientists and creatures keep out of each other.
//!
//! The sim has no bodies: two scientists on one route pass through each
//! other, and a creature walks through a scientist it hunts. This module
//! moves only the drawing. Each push is a function of this tick's drawn
//! positions, which are themselves continuous functions of the replay tick
//! (`motion_plan`, `agents::placed_position`), so the push eases in and out
//! as bodies close and part, and pause, seek and a second capture agree.
//!
//! - Two scientists standing closer than `PAIR_GAP` step apart along the
//!   line between them, and two walking past each other sidestep to their
//!   right, sharing the overlap (`scientist_push`). A teammate that arrives
//!   by a jump (a held position) eases its push in over the body window.
//! - A scientist at its work (an action that works something, or a beat
//!   playing) never moves: it takes none of a step, and a step it took while
//!   walking up eases out before the work starts for a spectator and ends
//!   when it starts for a seat or the eye (`free_to_move`). Two at work side
//!   by side stay where they are.
//! - A creature on the ground closer to a scientist than its core plus a
//!   suit radius steps back from the scientist; the scientist stays. A
//!   leviathan hovers over the zone and is left where it is.
//! - Only bodies this view draws take part: in a seat, a teammate out of
//!   view (a last-known marker) and a hidden creature neither push nor are
//!   pushed.

use bevy::prelude::*;

use crate::fx::beats::BeatTable;
use crate::overlay_fog::FogView;
use crate::replay::Replay;

/// A suit's radius on the ground in world units: 0.3 suit meters at the
/// suit's root and shell scale.
pub const SUIT_RADIUS: f32 = 0.3
    * crate::art::iso_world::SCIENTIST_ROOT_SCALE
    * crate::art::iso_world::SCIENTIST_SHELL_SCALE;
/// Two scientists' centers keep at least this far apart: two suits as drawn,
/// elbows and packs included.
pub const PAIR_GAP: f32 = 9.5;
/// A creature keeps this share of its footprint radius clear of a suit.
pub const CORE: f32 = 0.5;
/// Actions that hold a scientist at its work.
const WORK_VERBS: [&str; 5] = ["gather", "process", "deposit", "build", "repair"];

/// Whether scientist `j` is at its work at `tick`, 1 or 0: while its
/// action works something (the action holds through a run of beats), or
/// while a work beat plays for it standing (a deposit resolves in one tick
/// and plays as a beat), and never while it walks.
pub fn work_at(replay: &Replay, j: usize, tick: f32) -> f32 {
    let verb = replay
        .try_frame(tick)
        .and_then(|f| f.agents.get(j))
        .map(|a| crate::art::actors::verb(&a.action));
    if verb.is_some_and(|v| WORK_VERBS.contains(&v)) {
        return 1.0;
    }
    // A beat queued behind a walk does not hold a walker (its pose stops
    // there too, `ego::work_beat`).
    if verb == Some("move") {
        return 0.0;
    }
    // A work beat playing holds it fully, from its first tick to its last;
    // the ease round the work is `free_to_move`'s, not the beat's ramp.
    let playing = replay
        .table::<BeatTable>()
        .is_some_and(|t| t.active(j, tick).is_some());
    if playing { 1.0 } else { 0.0 }
}

/// How long (world seconds) a step eases out round a scientist's work.
const WORK_CLEAR_SECONDS: f32 = 0.36;
/// Samples of the work state across `WORK_CLEAR_SECONDS`.
const WORK_CLEAR_SAMPLES: i32 = 16;

/// How far scientist `k` may be moved at `tick`, 0 to 1: 0 while it is at
/// its work, rising to 1 over `WORK_CLEAR_SECONDS` from the nearest moment
/// it is at work. A spectator reads both ways, so a step taken while walking
/// up eases out before the work starts; a seat or the eye reads only back,
/// so its step ends the tick the work starts. The work state is read on a
/// grid fixed to the tick, so the factor is continuous wherever it can be.
pub fn free_to_move(replay: &Replay, k: usize, tick: f32, ahead: bool) -> f32 {
    let now = 1.0 - work_at(replay, k, tick);
    if now <= 0.0 {
        return 0.0;
    }
    let span = WORK_CLEAR_SECONDS * crate::fx::tick_rate(&replay.episode);
    let step = span / WORK_CLEAR_SAMPLES as f32;
    let base = (tick / step).floor();
    let last = if ahead { WORK_CLEAR_SAMPLES + 1 } else { 0 };
    let mut free = now;
    for i in -WORK_CLEAR_SAMPLES..=last {
        let s = (base + i as f32) * step;
        if s > tick && !ahead {
            continue;
        }
        let near = smoother((s - tick).abs() / span);
        if near >= 1.0 || s < 0.0 {
            continue;
        }
        free = free.min((1.0 - work_at(replay, k, s)).max(near));
    }
    free
}

/// A fingerprint of what in the view changes a push: whether fog is on, its
/// focus, which teammates are out of view, and which solids can affect
/// their paths. Only visibility matters, never quantities or timestamps.
pub fn fog_key(fog: &FogView) -> u64 {
    use std::hash::{Hash, Hasher};
    let mut dimmed: Vec<usize> = fog.dimmed_agents.iter().copied().collect();
    dimmed.sort_unstable();
    let mut h = std::collections::hash_map::DefaultHasher::new();
    (fog.on, fog.focus, dimmed).hash(&mut h);
    if fog.on {
        use crate::overlay_fog::FogState;
        let mut visible: Vec<_> = fog
            .nodes
            .iter()
            .filter_map(|(&id, n)| (n.state == FogState::InView).then_some(id))
            .collect();
        let mut hidden: Vec<_> = fog
            .zones
            .iter()
            .filter_map(|(&id, &s)| (s == FogState::Never).then_some(id))
            .collect();
        visible.sort_unstable();
        hidden.sort_unstable();
        (visible, hidden).hash(&mut h);
    }
    h.finish()
}

/// Whether scientist `k` takes part in this view: drawn, and not a seat's
/// last-known marker.
pub fn takes_part(fog: &FogView, k: usize) -> bool {
    !(fog.on && fog.dimmed_agents.contains(&k))
}

/// A speed difference, units a tick, over which the step passes wholly to
/// the faster of a pair.
const OVERTAKE_SPEED: f32 = 0.3;

/// How much of a pair's overlap scientist `k` takes, from each one's work
/// weight (the beat table's) and walking speed (units a tick). The faster
/// one goes round the slower, as people do: a walker round one who stands,
/// so a standing suit is not slid across the ground with its feet planted,
/// and one catching up round the one ahead. One at its work takes none of
/// it, so its hand stays on the work. Two at the same pace share it.
fn share(work_k: f32, speed_k: f32, work_other: f32, speed_other: f32) -> f32 {
    let faster = (0.5 + (speed_k - speed_other) / (2.0 * OVERTAKE_SPEED)).clamp(0.0, 1.0);
    let mine = faster * (1.0 - work_k);
    let theirs = (1.0 - faster) * (1.0 - work_other);
    let sum = mine + theirs;
    if sum > 1e-4 {
        mine / sum
    } else if work_k < work_other {
        1.0
    } else if work_k > work_other || work_k > 0.5 {
        // Both at work: neither moves; overlapping workers are a matter for
        // the layout (the spread and the station apron).
        0.0
    } else {
        0.5
    }
}

/// How far apart two bodies `d` apart are pushed to keep `gap` between
/// them: the overlap, `gap - d`, rounded off over `SOFT` either side of
/// contact so the push starts with no jump in speed.
fn overlap(gap: f32, d: f32) -> f32 {
    if d <= gap - SOFT {
        gap - d
    } else if d < gap + SOFT {
        (gap + SOFT - d).powi(2) / (4.0 * SOFT)
    } else {
        0.0
    }
}

/// The width, world units, over which `overlap` rounds off contact.
const SOFT: f32 = 1.0;

/// 0 at 0 and 1 at 1 with no jump in speed or acceleration at either end.
fn smoother(x: f32) -> f32 {
    let x = x.clamp(0.0, 1.0);
    x * x * x * (x * (x * 6.0 - 15.0) + 10.0)
}

/// The way `k` steps from `other` when their drawn positions coincide: the
/// diagonal the co-located spread uses, the lower index to the low side.
fn apart(k: usize, other: usize) -> Vec2 {
    let side = if k < other { -1.0 } else { 1.0 };
    Vec2::splat(std::f32::consts::FRAC_1_SQRT_2 * side)
}

/// Relative speed, units a tick, at which a pair counts as walking past
/// each other rather than standing together.
const PASSING_SPEED: f32 = 0.3;
/// A passing pair sidesteps to its right unless it is already this far
/// (world units) to the left of the other's line.
const KEEP_RIGHT: f32 = SIDE_FADE;
/// Extra berth, world units, a passing pair keeps beyond its gap.
const PASS_MARGIN: f32 = 3.0;
/// The sidestep fades out as the side offset falls below this (world
/// units), so a side that turns over does so through zero.
const SIDE_FADE: f32 = 1.0;
/// A passing pair starts its sidestep this long (world seconds) before it
/// comes within a gap of drawing level, or `RUN_UP_GAPS` gaps before when
/// that is nearer.
const SIDESTEP_SECONDS: f32 = 0.70;
const RUN_UP_GAPS: f32 = 4.0;

/// The step of body `me`, moving `velocity` (units a tick) relative to
/// `other`, before any share is taken, to keep their centers `gap` apart.
/// A standing pair steps apart along the line between them. A passing pair steps sideways,
/// each to its own right of the way it passes, building over
/// `SIDESTEP_SECONDS` before they draw level and easing out the same way
/// after, so the gap holds while they pass. `lead` is `SIDESTEP_SECONDS`
/// in ticks.
fn pair_step(
    me: Vec2,
    other: Vec2,
    velocity: Vec2,
    fallback: Vec2,
    gap: f32,
    lead: f32,
) -> (Vec2, Vec2) {
    let away = me - other;
    let d = away.length();
    let standing = (if d > 1e-3 { away / d } else { fallback }) * overlap(gap, d);
    let speed = velocity.length();
    let passing = (speed / PASSING_SPEED).clamp(0.0, 1.0);
    if passing == 0.0 {
        return (standing, Vec2::ZERO);
    }
    let ahead = velocity / speed;
    let along = away.dot(ahead);
    let lateral = away - ahead * along;
    let right = -ahead.perp();
    // The side is the pair's offset across the way it passes, biased to
    // the right. Where a curving path carries that offset through zero the
    // side turns over; the step fades through the turn so it never flips.
    let across = lateral + right * KEEP_RIGHT;
    let side = across.try_normalize().unwrap_or(right) * (across.length() / SIDE_FADE).min(1.0);
    // Ticks until (or since) the pair comes within a gap of drawing level.
    // The run-up is `lead` ticks at this speed, but at most four gaps, so a
    // fast body does not start stepping aside from one far away.
    let run_up = (speed * lead).clamp(1e-3, RUN_UP_GAPS * gap);
    let until = (along.abs() - gap).max(0.0) / run_up;
    let hold = 1.0 - smoother(until);
    // The average over the push window flattens a short sidestep's peak;
    // a wider berth for passing keeps the averaged step clear.
    let need = overlap(gap + PASS_MARGIN, lateral.length()) * hold;
    (standing * (1.0 - passing), side * need * passing)
}

/// How far a pair's push has come in since either body's latest cut (a
/// held position's jump), 0 to 1 over the body window: a teammate that
/// arrives by a jump does not jolt the one it lands beside.
fn since_cut(replay: &Replay, j: usize, tick: f32, ahead: bool) -> f32 {
    let (behind, _) = crate::art::motion_plan::window_ticks(replay, ahead);
    match crate::art::motion_plan::body_window(replay, j, tick, ahead) {
        Some((lo, _)) if behind > 1e-3 => ((tick - lo) / behind).clamp(0.0, 1.0),
        Some(_) => 1.0,
        None => 0.0,
    }
}

/// How long (world seconds) a push is averaged over, so it builds and
/// releases at a bounded rate however fast the bodies close.
pub const PUSH_EASE_SECONDS: f32 = 0.26;
/// World units: a teammate farther than this at a tick takes no part in a
/// scientist's push, nor in when it eases (the pair cutoff in `push_at` is
/// `8 * PAIR_GAP` on the drawn positions, with room for the spread).
const REACH: f32 = 8.0 * PAIR_GAP + 10.0;
/// World units beyond its gap at which a creature can be deflected within
/// the averaging window.
pub const CREATURE_REACH: f32 = 60.0;
/// How long (world seconds) the push between two scientists standing or
/// walking together is averaged over.
pub const STANDING_EASE_SECONDS: f32 = 0.26;
/// Samples across an average.
const PUSH_EASE_SAMPLES: usize = 6;

/// The sample ticks and weights of a push's average at `tick`: a triangle
/// centered on the tick for a spectator, and one that ends at it for a seat
/// or the eye, which never read a later frame.
pub fn ease_samples(replay: &Replay, tick: f32, ahead: bool, seconds: f32) -> Vec<(f32, f32)> {
    let span = seconds * crate::fx::tick_rate(&replay.episode);
    let n = PUSH_EASE_SAMPLES;
    (0..n)
        .map(|i| {
            let u = (i as f32 + 0.5) / n as f32;
            if ahead {
                let x = (u - 0.5) * span;
                (tick + x, 1.0 - (2.0 * u - 1.0).abs() + 0.5 / n as f32)
            } else {
                (tick - (1.0 - u) * span, u)
            }
        })
        .map(|(t, w)| (t.max(0.0), w))
        .collect()
}

/// Scientist `k`'s step at `tick` away from the teammates this view draws,
/// averaged over `PUSH_EASE_SECONDS` (`ease_samples`).
pub fn scientist_push(replay: &Replay, fog: &FogView, k: usize, tick: f32, ahead: bool) -> Vec2 {
    // A causal body can still be finishing its approach when station work
    // starts. Dropping its existing sidestep on that exact action frame
    // teleports it. Loaded bays take the actual pre-work displacement back
    // to zero before the slower hand approach finishes. The centered
    // spectator window and the compact station keep their existing policy.
    if !ahead
        && let Some(layout) = super::station_layout::inputs(replay)
        && super::regions::region_known(fog, layout.zone)
        && replay
            .try_frame(tick)
            .and_then(|f| f.agents.get(k))
            .is_some_and(|a| {
                a.zone == Some(layout.zone)
                    && matches!(crate::art::actors::verb(&a.action), "process" | "deposit")
            })
    {
        let span = WORK_CLEAR_SECONDS * crate::fx::tick_rate(&replay.episode);
        let start = replay
            .frames
            .iter()
            .rev()
            .filter(|f| f.tick as f32 <= tick)
            .take_while(|f| tick - (f.tick as f32) < span)
            .map(|f| f.tick as f32)
            .find(|t| work_at(replay, k, *t) > 0.0 && work_at(replay, k, *t - 0.001) == 0.0);
        if let Some(start) = start {
            return scientist_push_original(replay, fog, k, start - 0.001, false)
                * (1.0 - smoother((tick - start) / span));
        }
    }
    scientist_push_original(replay, fog, k, tick, ahead)
}

fn scientist_push_original(
    replay: &Replay,
    fog: &FogView,
    k: usize,
    tick: f32,
    ahead: bool,
) -> Vec2 {
    if !takes_part(fog, k) {
        return Vec2::ZERO;
    }
    // Far from every teammate: nothing to average.
    let Some(here) = replay.agent_position(k, tick) else {
        return Vec2::ZERO;
    };
    let near: Vec<usize> = (0..replay.episode.agent_count)
        .filter(|&j| {
            j != k
                && takes_part(fog, j)
                && replay
                    .agent_position(j, tick)
                    .is_some_and(|q| q.distance(here) < REACH)
        })
        .collect();
    if near.is_empty() {
        return Vec2::ZERO;
    }
    let free = free_to_move(replay, k, tick, ahead);
    if free <= 0.0 {
        return Vec2::ZERO;
    }
    // The average stops at a held position's jump of this scientist or a
    // teammate within reach of it, so a teammate that arrives by a jump does
    // not move this one early, and eases in after that jump, read at this
    // tick: a spectator's average reaches past the jump, where the push has
    // built. A teammate out of reach plays no part, so its jump moves no one.
    let (mut lo, mut hi) = (f32::NEG_INFINITY, f32::INFINITY);
    let mut since = 1.0f32;
    for j in near.into_iter().chain([k]) {
        if let Some((a, b)) = crate::art::motion_plan::body_window(replay, j, tick, ahead) {
            lo = lo.max(a);
            hi = hi.min(b);
        }
        since = since.min(since_cut(replay, j, tick, ahead));
    }
    // The standing part averages over a longer window than the sidestep:
    // a pair walking together drifts closer and apart as the station apron
    // steers each, and the step need not chase every drift.
    let average = |seconds: f32, part: fn((Vec2, Vec2)) -> Vec2| {
        let mut sum = Vec2::ZERO;
        let mut weight = 0.0;
        for (t, w) in ease_samples(replay, tick, ahead, seconds) {
            let t = t.clamp(lo, (hi - 1e-3).max(lo));
            sum += part(push_at(replay, fog, k, t, ahead)) * w;
            weight += w;
        }
        sum / weight
    };
    let standing = average(STANDING_EASE_SECONDS, |(standing, _)| standing);
    let passing = average(PUSH_EASE_SECONDS, |(_, passing)| passing);
    (standing + passing) * since * free
}

/// Scientist `k`'s step at one tick, before the average: the part that
/// keeps a standing pair apart and the part that sidesteps a passing one.
fn push_at(replay: &Replay, fog: &FogView, k: usize, tick: f32, ahead: bool) -> (Vec2, Vec2) {
    let drawn = |j: usize| crate::agents::drawn_unpushed(replay, fog, j, tick, ahead);
    let Some(me) = drawn(k) else {
        return (Vec2::ZERO, Vec2::ZERO);
    };
    // Passing is read from the walk alone (the eased body path), so a
    // spread or apron step easing in does not count as walking past. The
    // step is a tick, or half the body window when that is shorter (a slow
    // dataset episode).
    let (behind, _) = crate::art::motion_plan::window_ticks(replay, ahead);
    let before = (tick - (behind * 0.5).min(1.0)).max(0.0);
    let step = tick - before;
    let velocity_of = |j: usize| {
        let now = crate::art::motion_plan::position(replay, j, tick, ahead);
        let then = crate::art::motion_plan::position(replay, j, before, ahead);
        // A held position's jump (a teleport) is not a walk.
        let unbroken = crate::art::motion_plan::body_window(replay, j, tick, ahead)
            .is_some_and(|(lo, _)| lo <= before);
        match (now, then) {
            (Some(now), Some(then)) if step > 0.0 && unbroken => (now - then) / step,
            _ => Vec2::ZERO,
        }
    };
    let my_velocity = velocity_of(k);
    let my_cut = since_cut(replay, k, tick, ahead);
    let lead = sidestep_lead(replay);
    let work = |j: usize| work_at(replay, j, tick);
    let mut push = (Vec2::ZERO, Vec2::ZERO);
    for j in (0..replay.episode.agent_count).filter(|&j| j != k && takes_part(fog, j)) {
        let Some(other) = drawn(j) else {
            continue;
        };
        if me.distance(other) >= 8.0 * PAIR_GAP {
            continue;
        }
        let eased = my_cut.min(since_cut(replay, j, tick, ahead));
        if eased == 0.0 {
            continue;
        }
        let theirs = velocity_of(j);
        let velocity = my_velocity - theirs;
        let (standing, passing) = pair_step(me, other, velocity, apart(k, j), PAIR_GAP, lead);
        let part = share(work(k), my_velocity.length(), work(j), theirs.length()) * eased;
        push.0 += standing * part;
        // One who has come to a teammate's spot is not passing it: its own
        // side of the spot keeps them apart, and a sidestep would have to
        // be taken back once it stands.
        if !crate::agents::on_one_spot(replay, k, j, tick) {
            push.1 += passing * part;
        }
    }
    push
}

/// How far a creature of footprint radius `radius` keeps its center from
/// a suit's: its core, a suit radius and a quarter unit to spare.
pub fn creature_gap(radius: f32) -> f32 {
    CORE * radius + SUIT_RADIUS + 0.25
}

/// Opposite pushes can leave an animal between two suits, inside both.
/// The nearest clear place is on a single suit's rim or at the intersection
/// of two rims. Only consider suits already drawn by this view.
fn clear_group(at: Vec2, gap: f32, suits: &[Vec2]) -> Vec2 {
    let clear = |p: Vec2| {
        suits
            .iter()
            .all(|s| p.distance_squared(*s) >= (gap - 0.001).powi(2))
    };
    if suits.len() < 2 || clear(at) {
        return at;
    }
    let mut nearest = at;
    let mut distance = f32::INFINITY;
    let mut consider = |p: Vec2| {
        let d = at.distance_squared(p);
        if d < distance && clear(p) {
            nearest = p;
            distance = d;
        }
    };
    for (i, &a) in suits.iter().enumerate() {
        let direction = (at - a).try_normalize().unwrap_or(Vec2::X);
        consider(a + direction * gap);
        for &b in &suits[i + 1..] {
            let half = (b - a) * 0.5;
            let height_squared = gap * gap - half.length_squared();
            if height_squared < 0. {
                continue;
            }
            let Some(normal) = half.perp().try_normalize() else {
                continue;
            };
            let side = normal * height_squared.sqrt();
            consider(a + half + side);
            consider(a + half - side);
        }
    }
    nearest
}

/// A ground creature's step back from the drawn scientists, for a
/// footprint radius `radius` in world units: straight back from each suit
/// it comes within its core of, so one walking through a suit is deflected
/// round it. It is not sidestepped like a passing scientist: a creature
/// running past at full speed would swing aside in a few frames.
pub fn creature_push(at: Vec2, radius: f32, scientists: &[Vec2]) -> Vec2 {
    let gap = creature_gap(radius);
    let mut push = Vec2::ZERO;
    let mut deepest = 0.0_f32;
    for (i, s) in scientists.iter().enumerate() {
        let away = at - *s;
        let d = away.length();
        if d >= gap + SOFT {
            continue;
        }
        let dir = if d > 1e-3 {
            away / d
        } else {
            Vec2::from_angle(i as f32 * 2.399_963)
        };
        let step = overlap(gap, d);
        deepest = deepest.max(step);
        push += dir * step;
    }
    // Two teammates sharing a stand must not double the animal's step.
    if deepest == 0. || scientists.len() < 2 {
        return push;
    }
    let step = push.clamp_length_max(deepest);
    let candidate = at + step;
    step + (clear_group(candidate, gap, scientists) - candidate)
}

/// The scientists a creature steps back from, at each sample of the push
/// average: built once a frame, on the first creature near a suit, and
/// shared by every creature.
pub struct CreatureSamples<'a> {
    replay: &'a Replay,
    fog: &'a FogView,
    tick: f32,
    ahead: bool,
    interpolate: bool,
    drawn: &'a [usize],
    /// Each scientist's avoidance step at the tick itself.
    steps: Vec<Vec2>,
    /// Where the scientists are drawn at the tick itself.
    now: Vec<Vec2>,
    samples: std::cell::OnceCell<Vec<Sample>>,
}

struct Sample {
    weight: f32,
    suits: Vec<Vec2>,
    /// Each creature's recorded position at the sample, where this view
    /// interpolates a creature's path; None where it holds the path still.
    fauna: Option<Vec<(u32, Vec2)>>,
}

impl<'a> CreatureSamples<'a> {
    /// The samples at `tick` for the scientists `drawn` (the ones this view
    /// draws and that take part), with the view's window (`ahead`). With
    /// `interpolate` false (a focused spectator, which does not interpolate
    /// a creature toward a hidden later point) each creature holds its
    /// recorded position over the whole average.
    pub fn new(
        replay: &'a Replay,
        fog: &'a FogView,
        tick: f32,
        ahead: bool,
        interpolate: bool,
        drawn: &'a [usize],
    ) -> Self {
        let mut samples = CreatureSamples {
            replay,
            fog,
            tick,
            ahead,
            interpolate,
            drawn,
            steps: Vec::new(),
            now: Vec::new(),
            samples: std::cell::OnceCell::new(),
        };
        samples.steps = drawn
            .iter()
            .map(|&k| {
                let Some(q) = replay.agent_position(k, tick) else {
                    return Vec2::ZERO;
                };
                crate::agents::placed_position(replay, fog, k, tick, q, ahead)
                    - crate::agents::unpushed_position(replay, fog, k, tick, q, ahead)
            })
            .collect();
        samples.now = samples.suits_at(tick);
        samples
    }

    /// The suits at sample tick `t`: each drawn before its own step, moved
    /// by the step it takes at the playhead. A step changes little over the
    /// average, and reading it at each sample would average averages.
    fn suits_at(&self, t: f32) -> Vec<Vec2> {
        self.drawn
            .iter()
            .zip(&self.steps)
            .filter_map(|(&k, step)| {
                Some(
                    crate::agents::drawn_unpushed(self.replay, self.fog, k, t, self.ahead)? + *step,
                )
            })
            .collect()
    }

    fn samples(&self) -> &[Sample] {
        self.samples.get_or_init(|| {
            ease_samples(self.replay, self.tick, self.ahead, PUSH_EASE_SECONDS)
                .into_iter()
                .map(|(t, weight)| Sample {
                    weight,
                    suits: self.suits_at(t),
                    fauna: self.interpolate.then(|| {
                        self.replay
                            .fauna_at(t)
                            .into_iter()
                            .map(|(f, p)| (f.id, p))
                            .collect()
                    }),
                })
                .collect()
        })
    }

    /// The long projecting beak needs the whole ridgeback footprint. Draw
    /// its approach in compressed space instead of freezing it in place
    /// the instant the point-sized simulator actor comes inside that gap.
    pub fn ridgeback(&self, at: Vec2, radius: f32, side: Vec2) -> Option<(Vec2, Vec2)> {
        let target = self
            .now
            .iter()
            .copied()
            .min_by(|a, b| at.distance_squared(*a).total_cmp(&at.distance_squared(*b)))?;
        let (mut offset, towards) = stalking_step(at, target, radius, side)?;
        // Approaching a group, also leave room for any other visible suit.
        for &other in &self.now {
            if other == target {
                continue;
            }
            let away = at + offset - other;
            offset += away.normalize_or_zero() * overlap(radius + SUIT_RADIUS, away.length());
        }
        let candidate = at + offset;
        let clear = clear_group(candidate, radius + SUIT_RADIUS, &self.now);
        Some((offset + (clear - candidate), towards))
    }

    /// The step back of creature `id`, recorded at `recorded` and drawn at
    /// `shown` before the step, for a drawn footprint radius `radius` (the
    /// footprint times the creature's pose scale): averaged over the push
    /// window like a scientist's step.
    pub fn push(&self, id: u32, recorded: Vec2, shown: Vec2, radius: f32) -> Vec2 {
        let gap = creature_gap(radius);
        if !self
            .now
            .iter()
            .any(|s| s.distance(shown) < gap + CREATURE_REACH)
        {
            return Vec2::ZERO;
        }
        let mut sum = Vec2::ZERO;
        let mut weight = 0.0;
        for sample in self.samples() {
            let at = sample
                .fauna
                .as_ref()
                .and_then(|fauna| fauna.iter().find(|(f, _)| *f == id))
                .map_or(recorded, |(_, p)| *p)
                + (shown - recorded);
            sum += creature_push(at, radius, &sample.suits) * sample.weight;
            weight += sample.weight;
        }
        sum / weight.max(1e-6)
    }
}

/// `side` is the direction it came from, which decides where it stands once
/// it has reached the very spot of its target.
fn stalking_step(at: Vec2, target: Vec2, radius: f32, side: Vec2) -> Option<(Vec2, Vec2)> {
    let gap = radius + SUIT_RADIUS + 0.25;
    let delta = target - at;
    let offset = overlap(2.0 * gap, delta.length()) * 0.5;
    let towards = (delta - side * 4.0).try_normalize().unwrap_or(Vec2::X);
    (offset > 0.).then_some((-towards * offset, towards))
}

/// `SIDESTEP_SECONDS` in ticks for this replay.
pub fn sidestep_lead(replay: &Replay) -> f32 {
    SIDESTEP_SECONDS * crate::fx::tick_rate(&replay.episode)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, Frame};

    /// Two scientists walking toward each other on one line, passing at
    /// tick 50, 60 ticks a second, a frame every 2 ticks.
    fn crossing() -> Replay {
        let mut r = Replay::default();
        r.episode.tick_rate = Some(60.0);
        r.episode.agent_count = 2;
        for tick in (0..=100u64).step_by(2) {
            let x = tick as f32 * 1.5 - 75.0;
            let at = |x: f32| AgentFrame {
                x: Some(x),
                y: Some(0.3),
                action: "move".into(),
                ..default()
            };
            r.push_frame(Frame {
                tick,
                agents: vec![at(x), at(-x)],
                ..default()
            });
        }
        r
    }

    fn shown(r: &Replay, fog: &FogView, k: usize, t: f32) -> Vec2 {
        let p = r.agent_position(k, t).unwrap();
        crate::agents::placed_position(r, fog, k, t, p, true)
    }

    #[test]
    fn passing_scientists_keep_a_suit_apart_and_ease_back() {
        let r = crossing();
        let fog = FogView::default();
        let mut last = [shown(&r, &fog, 0, 0.0), shown(&r, &fog, 1, 0.0)];
        let mut t = 0.0;
        while t <= 100.0 {
            let now = [shown(&r, &fog, 0, t), shown(&r, &fog, 1, t)];
            // The average lets the pair close a little inside the gap's
            // margin, never to touching suits.
            assert!(
                now[0].distance(now[1]) >= 2.0 * SUIT_RADIUS,
                "tick {t}: {}",
                now[0].distance(now[1])
            );
            // No jump: a quarter tick moves a suit about its walk and the
            // sidestep, never more.
            for k in 0..2 {
                let went = now[k].distance(last[k]);
                assert!(went < 1.5, "tick {t}: {went}, {} to {}", last[k], now[k]);
            }
            last = now;
            t += 0.25;
        }
        // Apart again, the suits are back on their recorded path.
        let p = r.agent_position(0, 90.0).unwrap();
        assert!((shown(&r, &fog, 0, 90.0) - p).length() < 1e-3);
    }

    #[test]
    fn a_seat_neither_pushes_nor_moves_a_teammate_out_of_view() {
        let r = crossing();
        let fog = FogView {
            on: true,
            focus: Some(0),
            dimmed_agents: [1].into_iter().collect(),
            ..default()
        };
        assert_eq!(scientist_push(&r, &fog, 0, 50.0, false), Vec2::ZERO);
        assert_eq!(scientist_push(&r, &fog, 1, 50.0, false), Vec2::ZERO);
        let open = FogView::default();
        assert!(scientist_push(&r, &open, 0, 50.0, true).length() > 1.0);
    }

    #[test]
    fn a_seat_push_reads_no_frame_past_the_one_it_interpolates_toward() {
        let r = crossing();
        let fog = FogView::default();
        for cut in [40u64, 46, 50, 54] {
            let mut changed = crossing();
            for f in changed.frames.iter_mut().filter(|f| f.tick > cut + 2) {
                f.agents[1].x = Some(f.agents[0].x.unwrap() + 0.5);
                f.agents[1].y = Some(-0.4);
            }
            for t in [cut as f32, cut as f32 + 0.5, cut as f32 + 1.75] {
                for k in 0..2 {
                    assert_eq!(
                        scientist_push(&r, &fog, k, t, false),
                        scientist_push(&changed, &fog, k, t, false),
                        "scientist {k} at {t}"
                    );
                }
            }
        }
    }

    /// Scientists on a line, a frame every 2 ticks at 60 ticks a second:
    /// each frame gives each scientist's x and action.
    fn line(ticks: u64, at: impl Fn(u64) -> Vec<(f32, &'static str)>) -> Replay {
        let mut r = Replay::default();
        r.episode.tick_rate = Some(60.0);
        r.register::<BeatTable>();
        for tick in (0..=ticks).step_by(2) {
            let agents: Vec<AgentFrame> = at(tick)
                .into_iter()
                .map(|(x, action)| AgentFrame {
                    x: Some(x),
                    y: Some(0.0),
                    action: action.into(),
                    target: (action == "gather").then(|| "node 1".into()),
                    ..default()
                })
                .collect();
            r.episode.agent_count = agents.len();
            r.push_frame(Frame {
                tick,
                agents,
                ..default()
            });
        }
        r
    }

    #[test]
    fn two_at_work_side_by_side_keep_their_places() {
        let r = line(100, |_| vec![(0.0, "gather"), (4.0, "gather")]);
        let fog = FogView::default();
        for ahead in [true, false] {
            for k in 0..2 {
                assert_eq!(scientist_push(&r, &fog, k, 50.0, ahead), Vec2::ZERO);
            }
        }
        // Standing idle the same distance apart, they do step apart.
        let idle = line(100, |_| vec![(0.0, ""), (4.0, "")]);
        assert!(scientist_push(&idle, &fog, 0, 50.0, true).length() > 0.5);
    }

    #[test]
    fn a_scientist_that_walks_up_and_starts_work_is_not_pushed_off_it() {
        // Scientist 1 walks past scientist 0 and stops beside it to gather
        // from tick 60.
        let r = line(120, |t| {
            let x = (t.min(60) as f32 * 1.5) - 86.0;
            let action = if t < 60 { "move" } else { "gather" };
            vec![(0.0, ""), (x, action)]
        });
        let fog = FogView::default();
        for ahead in [true, false] {
            let mut t = 60.0;
            while t <= 120.0 {
                let push = scientist_push(&r, &fog, 1, t, ahead);
                assert!(push.length() < 0.05, "ahead {ahead} tick {t}: {push}");
                t += 0.5;
            }
        }
        // A spectator's step eases out before the work starts instead of
        // ending in a frame.
        let mut last = scientist_push(&r, &fog, 1, 40.0, true);
        let mut t = 40.0;
        while t <= 60.0 {
            t += 0.25;
            let now = scientist_push(&r, &fog, 1, t, true);
            assert!(now.distance(last) < 0.6, "tick {t}: {last} to {now}");
            last = now;
        }
    }

    #[test]
    fn a_far_teammate_jumping_moves_no_one() {
        let still = |jump: bool| {
            let mut r = line(100, move |t| {
                let far = if jump && t >= 50 { 130.0 } else { 100.0 };
                vec![(0.0, ""), (4.0, ""), (far, "")]
            });
            for f in &mut r.frames {
                f.agents[2].snap = true;
            }
            r
        };
        let fog = FogView::default();
        for ahead in [true, false] {
            let (calm, jumped) = (still(false), still(true));
            let mut t = 40.0;
            while t <= 60.0 {
                assert_eq!(
                    scientist_push(&calm, &fog, 0, t, ahead),
                    scientist_push(&jumped, &fog, 0, t, ahead),
                    "ahead {ahead} tick {t}"
                );
                t += 0.05;
            }
        }
    }

    #[test]
    fn no_recorded_scientist_at_work_is_pushed_off_it() {
        for name in ["art_fauna", "art_pacing", "art_pacing3"] {
            let path = format!(
                "{}/tests/art_fixtures/{name}.thawrec",
                env!("CARGO_MANIFEST_DIR")
            );
            let bytes = std::fs::read(path).unwrap();
            let mut r = crate::adapter::replay_from_recording(&bytes).unwrap();
            r.register::<BeatTable>();
            let fog = FogView::default();
            let end = r.frames.last().unwrap().tick;
            let mut checked = 0;
            for tick in 0..end {
                let t = tick as f32;
                for k in 0..r.episode.agent_count {
                    // At work by its action, or with a work beat playing
                    // as the eye and the pose see it (`ego::work_beat`).
                    let beat = crate::ego::work_beat(&r, k, t).is_some();
                    if work_at(&r, k, t) < 0.999 && !beat {
                        continue;
                    }
                    for ahead in [true, false] {
                        let push = scientist_push(&r, &fog, k, t, ahead);
                        assert!(push.length() < 0.05, "{name} scientist {k} at {t}: {push}");
                    }
                    checked += 1;
                }
            }
            assert!(checked > 50, "{name}: only {checked} working samples");
        }
    }

    fn grazers(ticks: u64, at: impl Fn(u64) -> f32) -> Replay {
        let mut r = line(ticks, |_| vec![(0.0, "")]);
        for f in &mut r.frames {
            f.fauna = vec![crate::replay::FaunaFrame {
                id: 7,
                kind: "grazer".into(),
                x: at(f.tick),
                y: 0.0,
                state: "foraging".into(),
                ..default()
            }];
        }
        r
    }

    fn creature_step(r: &Replay, t: f32, ahead: bool, interpolate: bool) -> Vec2 {
        let drawn = [0usize];
        let fog = FogView::default();
        let samples = CreatureSamples::new(r, &fog, t, ahead, interpolate, &drawn);
        let recorded = if interpolate {
            r.fauna_at(t)
                .into_iter()
                .find(|(f, _)| f.id == 7)
                .map(|(_, p)| p)
                .unwrap()
        } else {
            let f = &r.frame(t).fauna[0];
            Vec2::new(f.x, f.y)
        };
        samples.push(7, recorded, recorded, 17.0)
    }

    #[test]
    fn a_focused_spectator_holds_the_creature_path_still() {
        // A grazer walking through the scientist. Where the view does not
        // interpolate, its later frames never move the step.
        let r = grazers(100, |t| t as f32 - 50.0);
        for cut in [40u64, 48, 52] {
            let mut changed = r.clone();
            for f in changed.frames.iter_mut().filter(|f| f.tick > cut) {
                f.fauna[0].x = 300.0;
            }
            let t = cut as f32;
            assert_eq!(
                creature_step(&r, t, false, false),
                creature_step(&changed, t, false, false),
                "tick {t}"
            );
        }
        assert!(creature_step(&r, 50.0, false, false).length() > 1.0);
    }

    #[test]
    fn a_seat_creature_step_reads_no_frame_past_the_one_it_interpolates_toward() {
        let r = grazers(100, |t| t as f32 - 50.0);
        for cut in [40u64, 48, 52] {
            let mut changed = r.clone();
            for f in changed.frames.iter_mut().filter(|f| f.tick > cut + 2) {
                f.fauna[0].x = 300.0;
                f.agents[0].x = Some(-200.0);
            }
            for t in [cut as f32, cut as f32 + 0.5, cut as f32 + 1.75] {
                assert_eq!(
                    creature_step(&r, t, false, true),
                    creature_step(&changed, t, false, true),
                    "tick {t}"
                );
            }
        }
    }

    /// The cost of the drawn positions a frame asks for, on art_fauna:
    /// every scientist's position ten times (the systems that read it), and
    /// every ground creature's step. Run with
    /// `cargo test --release frame_cost -- --ignored --nocapture`.
    #[test]
    #[ignore]
    fn frame_cost() {
        let path = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/tests/art_fixtures/art_fauna.thawrec"
        );
        let bytes = std::fs::read(path).unwrap();
        let mut r = crate::adapter::replay_from_recording(&bytes).unwrap();
        r.register::<BeatTable>();
        r.register::<crate::agents::spots::Spots>();
        let fog = FogView::default();
        let drawn: Vec<usize> = (0..r.episode.agent_count).collect();
        let ticks: Vec<f32> = (1870..2990).step_by(4).map(|t| t as f32).collect();
        let run = |pushed: bool| {
            let start = std::time::Instant::now();
            let mut worst = std::time::Duration::ZERO;
            for &t in &ticks {
                let frame_start = std::time::Instant::now();
                for _ in 0..10 {
                    for &k in &drawn {
                        let Some(p) = r.agent_position(k, t) else {
                            continue;
                        };
                        if pushed {
                            std::hint::black_box(crate::agents::visual_position(&r, &fog, k, t, p));
                        } else {
                            std::hint::black_box(crate::agents::unpushed_position(
                                &r, &fog, k, t, p, true,
                            ));
                        }
                    }
                }
                if pushed {
                    let samples = CreatureSamples::new(&r, &fog, t, true, true, &drawn);
                    for (f, p) in r.fauna_at(t) {
                        std::hint::black_box(samples.push(f.id, p, p, 17.0));
                    }
                }
                worst = worst.max(frame_start.elapsed());
            }
            (start.elapsed() / ticks.len() as u32, worst)
        };
        let (base, base_worst) = run(false);
        let (now, now_worst) = run(true);
        eprintln!(
            "per frame: positions alone mean {base:?} worst {base_worst:?}; with avoidance mean {now:?} worst {now_worst:?}"
        );
    }

    #[test]
    fn a_scientist_at_work_keeps_its_place() {
        // At its work it takes none of the step, whoever the other is.
        assert_eq!(share(1.0, 1.5, 0.0, 0.0), 0.0);
        assert_eq!(share(1.0, 0.0, 0.0, 1.5), 0.0);
        assert_eq!(share(0.0, 0.0, 1.0, 1.5), 1.0);
        // A walker goes round one who stands, one catching up round the
        // one ahead, and a pair at one pace shares the step.
        assert_eq!(share(0.0, 1.5, 0.0, 0.0), 1.0);
        assert_eq!(share(0.0, 1.7, 0.0, 1.15), 1.0);
        assert_eq!(share(0.0, 1.5, 0.0, 1.5), 0.5);
        assert_eq!(share(0.0, 0.0, 0.0, 0.0), 0.5);
        assert_eq!(share(1.0, 0.0, 1.0, 0.0), 0.0);
    }

    #[test]
    fn ridgeback_closes_without_putting_its_beak_through_the_suit() {
        let radius = 13.4;
        let mut previous = f32::MAX;
        for step in (0..=60).rev() {
            let distance = step as f32 * 0.25;
            let (offset, toward) =
                stalking_step(-Vec2::X * distance, Vec2::ZERO, radius, Vec2::ZERO).unwrap();
            let separation = distance - offset.dot(toward);
            assert!(separation < previous);
            assert!(separation > radius + SUIT_RADIUS);
            previous = separation;
        }
        let (offset, toward) = stalking_step(Vec2::ZERO, Vec2::ZERO, radius, Vec2::Y).unwrap();
        assert_eq!(toward, -Vec2::Y);
        assert!(offset.y > radius + SUIT_RADIUS);
        assert_eq!(
            stalking_step(Vec2::X * 50., Vec2::ZERO, radius, Vec2::ZERO),
            None
        );
    }

    #[test]
    fn an_animal_steps_out_of_a_group_even_when_opposite_pushes_cancel() {
        let radius = 17.1;
        let gap = creature_gap(radius);
        let a = Vec2::X * (gap * 0.5);
        let pair = [a, -a];
        let shown = creature_push(Vec2::ZERO, radius, &pair);
        assert!(shown.length() < gap);
        assert!(pair.iter().all(|p| shown.distance(*p) >= gap - 0.001));
        // A third suit occupies one exit. The other exit stays open.
        let group = [a, -a, shown];
        let again = clear_group(Vec2::ZERO, gap, &group);
        assert!(group.iter().all(|p| again.distance(*p) >= gap - 0.001));
        assert!(again.dot(shown) < 0.);
        let same = creature_push(Vec2::ZERO, radius, &[a, a]);
        assert!((same.distance(a) - gap).abs() < 0.001);
    }

    #[test]
    fn a_creature_steps_back_from_a_suit_and_not_from_one_far_off() {
        let s = [Vec2::ZERO];
        let gap = creature_gap(17.1);
        let at = Vec2::new(4.0, 0.0);
        assert!(((at + creature_push(at, 17.1, &s)).length() - gap).abs() < 1e-4);
        assert_eq!(creature_push(Vec2::new(40.0, 0.0), 17.1, &s), Vec2::ZERO);
        assert!((creature_push(Vec2::ZERO, 17.1, &s).length() - gap).abs() < 1e-4);
        // Walking through a suit, it is deflected round it, never inside.
        let mut x = -60.0;
        while x <= 60.0 {
            let at = Vec2::new(x, 0.5);
            let shown = at + creature_push(at, 17.1, &s);
            assert!(shown.length() >= gap - 1e-3, "x {x}: {shown}");
            x += 0.5;
        }
    }
}
