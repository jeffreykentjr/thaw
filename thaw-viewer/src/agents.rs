//! Scientists: interpolated markers, action labels and short motion trails.
//! In a focused fog view a teammate out of the focused scientist's view is
//! drawn dimmed (`FogView::agent_alpha`).

use bevy::prelude::*;
use bevy::sprite::Anchor;

use crate::adapter;
use crate::art::{iso_surface::visible_ground_height, regions};
use crate::camera::{CameraMode, CameraRig, Grow, Grows};
use crate::live::ViewState;
use crate::map::{Icons, label_font};
use crate::overlay_fog::{FogCompute, FogView};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{AgentFrame, Frame, Replay, ReplayRes};
use crate::view::{ScreenScaled, ViewScale};

pub(crate) mod apart;
pub(crate) mod spots;
pub(crate) mod walk;

const PROGRESS_WIDTH: f32 = 24.0;

const TRAIL_DOTS: usize = 28;
/// Ticks between trail samples.
const TRAIL_SPACING: f32 = 5.0;
/// Pixel spread between scientists, so markers at the same spot stay apart.
const SPREAD_PX: f32 = 20.0;
const COLLOCATED_SPREAD: f32 = 10.5;
/// The stands round the compact station (`compact_apron_position`), and how
/// near the camp's center a scientist is put fully on its own.
const STANDS: usize = 4;
const STAND_REACH: f32 = 12.0;

fn apron_weight(p: Vec2, center: Vec2) -> f32 {
    (1.0 - ((p.distance(center) - STAND_REACH) / 42.0).clamp(0.0, 1.0)).powi(2)
}

/// The outpost position in a replay is a single zone center. Place visible
/// suits on its open service apron so roofs do not hide every station action.
/// The offset fades along the public approach as an agent leaves the zone.
pub(crate) fn apron_position(replay: &Replay, agent: usize, p: Vec2) -> Vec2 {
    if !replay.map.zones.iter().any(|zone| zone.is_outpost) {
        return p;
    }
    if let Some(layout) = crate::art::station_layout::inputs(replay) {
        if let Some(at) = layout.approach(&replay.map, agent, p) {
            return at;
        }
        return layout.certified_hold(agent, None);
    }
    compact_apron_position(replay, agent, p)
}

/// Scientist `agent`'s stand, from the camp's center.
fn stand_offset(agent: usize) -> Vec2 {
    match agent % STANDS {
        0 => Vec2::new(-21.5, 21.5),
        1 => Vec2::new(-45.0, 8.0),
        2 => Vec2::new(-21.5, -21.5),
        _ => Vec2::new(21.5, -21.5),
    }
}

pub(crate) fn compact_apron_position(replay: &Replay, agent: usize, p: Vec2) -> Vec2 {
    let Some(outpost) = replay.map.zones.iter().find(|zone| zone.is_outpost) else {
        return p;
    };
    let center = Vec2::new(outpost.x, outpost.y);
    let blend = apron_weight(p, center);
    let offset = stand_offset(agent);
    let q = p + offset * blend;
    // Walking between an apron spot and a road, keep the suit outside the
    // hab (the station GLB's dome and drum sit inside HAB_CLEARANCE).
    let from_center = q - center;
    if from_center.length() < HAB_CLEARANCE {
        let dir = from_center.try_normalize().unwrap_or(offset.normalize());
        return center + dir * HAB_CLEARANCE;
    }
    q
}

/// Public compact-kit stand reservations, including each possible co-located
/// spread. Camera work can keep clear of these areas without reading another
/// scientist's private position or future actions.
pub(crate) fn compact_camp_stands(replay: &Replay, agent: usize) -> Vec<Vec2> {
    let Some(outpost) = replay.map.zones.iter().find(|zone| zone.is_outpost) else {
        return Vec::new();
    };
    let count = replay.episode.agent_count.max(agent + 1);
    let center = Vec2::new(outpost.x, outpost.y);
    (0..count)
        .map(|rank| {
            let spread = (rank as f32 - (count - 1 - agent) as f32) * COLLOCATED_SPREAD * 0.5;
            compact_apron_position(
                replay,
                agent,
                center + Vec2::splat(spread * std::f32::consts::FRAC_1_SQRT_2),
            )
        })
        .collect()
}

/// Radius round the camp center that station actors never enter: the hab's
/// drum and pad in `thaw_station.glb` (tools/viewer/build_station_kit.py)
/// plus a scientist's half width.
const HAB_CLEARANCE: f32 = 25.0;

/// Ticks over which a change of side eases in or out, so a suit does not
/// jump sideways on the tick a teammate arrives on or leaves its spot.
const SPREAD_EASE_TICKS: f32 = 20.0;
/// Samples taken across `SPREAD_EASE_TICKS`: a quarter tick apart, fine
/// enough that the eased spread moves in steps of about one percent.
const SPREAD_EASE_SAMPLES: usize = 80;
/// How far out a newcomer starts toward its side of a shared spot.
const APPROACH: f32 = 48.0;

/// Keep a co-located model's 2D identity marks at the same displayed world
/// position as its 3D suit. Only teammates visible to this view take part.
/// Whoever stands on a spot first keeps it, and a newcomer walks to a side
/// of it on the way in (`spots`, `eased_spread`).
/// The point moves with the suit's eased body path
/// (`art::motion_plan`), which a focused seat takes from earlier frames
/// only.
pub(crate) fn visual_position(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    tick: f32,
    p: Vec2,
) -> Vec2 {
    let ahead = crate::art::motion_plan::may_look_ahead(fog);
    let base = drawn_base(replay, fog, agent, tick, p, ahead);
    base + apart::step(replay, fog, agent, tick, base)
}

/// `visual_position` before the step `apart` carries from tick to tick.
fn drawn_base(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    tick: f32,
    p: Vec2,
    ahead: bool,
) -> Vec2 {
    // A suit getting up from its work is drawn where it knelt.
    let drawn = crate::art::motion_plan::suit_tick(replay, agent, tick, ahead);
    if drawn < tick
        && let (Some(now), Some(then)) = (
            replay.agent_position(agent, tick),
            replay.agent_position(agent, drawn),
        )
    {
        // The recorded point itself, exactly, so it reads the memo.
        let p = if p == now { then } else { p + then - now };
        return placed_position(replay, fog, agent, drawn, p, ahead);
    }
    placed_position(replay, fog, agent, tick, p, ahead)
}

/// `visual_position` with the body path's window chosen by the caller:
/// the first-person eye never reads a later frame, in any view. Passing
/// teammates step aside (`art::avoidance`, then `apart`).
pub(crate) fn placed_position(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    tick: f32,
    p: Vec2,
    ahead: bool,
) -> Vec2 {
    let key = (
        MEMO_PUSH,
        agent,
        tick.to_bits(),
        ahead,
        crate::art::avoidance::fog_key(fog),
    );
    // The common call, at the scientist's own recorded position, reads the
    // memo; a point carried with it (a footprint, a target) is placed fresh.
    let recorded = replay.agent_position(agent, tick);
    let unpushed = if recorded == Some(p) {
        drawn_unpushed(replay, fog, agent, tick, ahead).unwrap_or(p)
    } else {
        unpushed_position(replay, fog, agent, tick, p, ahead)
    };
    let push = replay.memo_vec2(key, || {
        crate::art::avoidance::scientist_push(replay, fog, agent, tick, ahead)
    });
    let Some(layout) = crate::art::station_layout::inputs(replay) else {
        return walk::sidestep(replay, fog, unpushed, push);
    };
    let position = unpushed + push;
    if !regions::region_known(fog, layout.zone) {
        return position;
    }
    // The rig, camera and marks ask for the same final clearance against
    // the loaded station. Its geometry invalidates the memo on change.
    let resolve = || {
        if layout.joint_work_stance()
            && let Some(root) = joint_gap_position(replay, fog, &layout, agent, tick, ahead)
        {
            return layout.clear_body(root + p - recorded.unwrap_or(p));
        }
        layout.clear_body(position)
    };
    if recorded == Some(p) {
        let mut final_key = key;
        final_key.0 = MEMO_PLACED;
        replay.memo_vec2(final_key, resolve)
    } else {
        resolve()
    }
}

/// Averaging a passing sidestep can leave its final roots closer than the
/// existing suit gap. Resolve that residual for the supported loaded bays
/// only, using current visible placements. Every proposed segment still
/// clears the actual low decks and tall solids; a blocked proposal remains
/// visible as a failed gap rather than moving through a module.
fn joint_gap_position(
    replay: &Replay,
    fog: &FogView,
    layout: &crate::art::station_layout::Layout,
    agent: usize,
    tick: f32,
    ahead: bool,
) -> Option<Vec2> {
    let count = replay.episode.agent_count;
    if count > 16 {
        return None;
    }
    let mut speeds = vec![0.0; count];
    let mut free = vec![0.0; count];
    let mut positions: Vec<_> = (0..count)
        .map(|owner| {
            if !crate::art::avoidance::takes_part(fog, owner) {
                return None;
            }
            let at = drawn_unpushed(replay, fog, owner, tick, ahead)?;
            let before =
                drawn_unpushed(replay, fog, owner, (tick - 0.5).max(0.0), ahead).unwrap_or(at);
            speeds[owner] = at.distance(before) / 0.5;
            free[owner] = crate::art::avoidance::free_to_move(replay, owner, tick, ahead);
            let push = replay.memo_vec2(
                (
                    MEMO_PUSH,
                    owner,
                    tick.to_bits(),
                    ahead,
                    crate::art::avoidance::fog_key(fog),
                ),
                || crate::art::avoidance::scientist_push(replay, fog, owner, tick, ahead),
            );
            Some(layout.clear_body(at + push))
        })
        .collect();
    // Four crew use six pairs. Finite deterministic passes also handle a
    // third visible peer without keeping mutable rendered-frame history.
    for _ in 0..8 {
        let mut changed = false;
        for i in 0..count {
            for j in i + 1..count {
                let (Some(a), Some(b)) = (positions[i], positions[j]) else {
                    continue;
                };
                let distance = a.distance(b);
                let need = (crate::art::avoidance::PAIR_GAP - distance).max(0.0);
                if need < 1e-4 {
                    continue;
                }
                let faster = (0.5 + (speeds[i] - speeds[j]) / 0.6).clamp(0.0, 1.0);
                let mine = faster * free[i];
                let theirs = (1.0 - faster) * free[j];
                if mine + theirs <= 1e-4 {
                    continue;
                }
                let share = mine / (mine + theirs);
                let away = (a - b)
                    .try_normalize()
                    .unwrap_or(Vec2::splat(-std::f32::consts::FRAC_1_SQRT_2));
                let pa = a + away * need * share;
                let pb = b - away * need * (1.0 - share);
                if layout.segment_clear(a, pa, 2.0) && layout.segment_clear(b, pb, 2.0) {
                    positions[i] = Some(pa);
                    positions[j] = Some(pb);
                    changed = true;
                }
            }
        }
        if !changed {
            break;
        }
    }
    positions.get(agent).copied().flatten()
}

/// What `Replay::memo_vec2` holds for the drawn scientists: the avoidance
/// step, body positions before and after it, and station path samples.
const MEMO_PUSH: u8 = 1;
const MEMO_UNPUSHED: u8 = 2;
const MEMO_STATION_SAMPLE: u8 = 3;
// The first-person tool heading uses key 4 in ego.rs.
const MEMO_PLACED: u8 = 5;

/// Scientist `agent`'s drawn position at `tick` before teammates step
/// apart (`unpushed_position` at its own recorded position), remembered for
/// the tick so every scientist's step reads it once.
pub(crate) fn drawn_unpushed(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    tick: f32,
    ahead: bool,
) -> Option<Vec2> {
    let p = replay.agent_position(agent, tick)?;
    let key = (
        MEMO_UNPUSHED,
        agent,
        tick.to_bits(),
        ahead,
        crate::art::avoidance::fog_key(fog),
    );
    Some(replay.memo_vec2(key, || {
        unpushed_position(replay, fog, agent, tick, p, ahead)
    }))
}

/// `placed_position` before teammates step aside: the eased body path, the
/// co-located spread and the station apron.
pub(crate) fn unpushed_position(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    tick: f32,
    p: Vec2,
    ahead: bool,
) -> Vec2 {
    body_or_eye(replay, fog, agent, tick, p, ahead, true)
}

/// A helmet has its own wider camera clearances and easing. Keep its
/// calibrated approach independent of the walking suit's narrower path.
pub(crate) fn helmet_position(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    tick: f32,
    p: Vec2,
) -> Vec2 {
    body_or_eye(replay, fog, agent, tick, p, false, false)
}

fn body_or_eye(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    tick: f32,
    p: Vec2,
    ahead: bool,
    route_body: bool,
) -> Vec2 {
    if crate::art::station_layout::inputs(replay)
        .is_some_and(|layout| regions::region_known(fog, layout.zone))
    {
        return compound_position(replay, fog, agent, tick, p, ahead);
    }
    let body = p + crate::art::motion_plan::offset(replay, agent, tick, ahead);
    let spread = eased_spread(replay, fog, agent, tick, body);
    if route_body
        && !replay.map.routes.is_empty()
        && let Some(now) = replay.agent_position(agent, tick)
        && let Some(body) = crate::art::motion_plan::position(replay, agent, tick, ahead)
        && let Some(root) = walk::position(replay, fog, agent, body, spread)
    {
        return root + (p - now);
    }
    let base = p + spread;
    let body = crate::art::motion_plan::offset(replay, agent, tick, ahead);
    base + body + eased_apron(replay, agent, tick, base, ahead)
}

fn field_weight(p: Vec2, q: Vec2) -> f32 {
    let t = (1.0 - p.distance(q) / 48.0).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Open the shared stance on approach, before the packs touch. A pair
/// keeps the same sides when the recorded positions coincide. Each sample
/// is already smoothed along the path by compound_position.
fn field_spread(fog: &FogView, positions: &[Option<Vec2>], agent: usize, p: Vec2) -> Vec2 {
    let mut spread = 0.0;
    for (other, q) in positions.iter().enumerate() {
        if other == agent || !crate::art::avoidance::takes_part(fog, other) {
            continue;
        }
        let Some(q) = q else { continue };
        let share = field_weight(p, *q);
        spread += if agent < other { -share } else { share };
    }
    Vec2::splat(std::f32::consts::FRAC_1_SQRT_2 * COLLOCATED_SPREAD * spread)
}

/// Apply field clearance before the suit takes a fixed work stance. A
/// second suit stepping out on the same side needs its own share of the
/// clear ground. A work beat can pin both roots, disabling later sidesteps.
fn field_offset(
    fog: &FogView,
    positions: &[Option<Vec2>],
    agent: usize,
    p: Vec2,
    walls: &crate::art::places::Solids,
) -> Vec2 {
    let spread = field_spread(fog, positions, agent, p);
    let step = walk::field_step(walls, p, spread);
    let Some(axis) = step.try_normalize() else {
        return step;
    };
    let length = step.length();
    let mut limit = length;
    for (other, q) in positions.iter().enumerate() {
        let Some(q) = q else { continue };
        // Only a teammate farther out on our side needs the next space.
        if other == agent
            || (other < agent) != (axis.x < 0.0)
            || !crate::art::avoidance::takes_part(fog, other)
        {
            continue;
        }
        let weight = field_weight(p, *q);
        if weight > 0.0 {
            // Measure from the neighbor's own recorded point. Shorten
            // only our already clear step, fading as the group parts.
            let reach = axis * (length + COLLOCATED_SPREAD);
            let room = walk::field_step(walls, *q, reach).length();
            let available = (room - COLLOCATED_SPREAD).max(0.0);
            limit = limit.min(length + (available - length) * weight);
        }
    }
    step.clamp_length_max(limit)
}

/// Loaded compounds can project an approach onto either side of a real
/// module. Integrate held samples on an absolute presentation-time grid:
/// a sample change enters with zero length at a cell boundary, so the
/// smoothed path distance stays continuous. Each sample uses its own recorded point
/// and spread, rather than moving all past samples with today's spread.
/// The compact station retains its existing adaptive apron integration.
fn compound_position(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    tick: f32,
    p: Vec2,
    ahead: bool,
) -> Vec2 {
    let layout = crate::art::station_layout::inputs(replay).unwrap();
    let Some(now) = replay.agent_position(agent, tick) else {
        return layout.certified_hold(agent, None);
    };
    let Some(samples) = compound_samples(replay, agent, tick, ahead) else {
        return layout.certified_hold(agent, None);
    };
    let center = replay
        .map
        .zones
        .iter()
        .find(|z| z.is_outpost)
        .map(|z| Vec2::new(z.x, z.y))
        .unwrap();
    let fog_key = crate::art::avoidance::fog_key(fog);
    let mut path = Vec::with_capacity(samples.len());
    let mut distance = 0.0;
    let mut distance_sum = 0.0;
    let mut weight = 0.0;
    for (at, w) in samples {
        let Some(recorded) = replay.agent_position(agent, at) else {
            return layout.certified_hold(agent, path.last().copied());
        };
        let placed = replay.memo_vec2(
            (MEMO_STATION_SAMPLE, agent, at.to_bits(), false, fog_key),
            || {
                // Inside the four assigned bays the spread is zero. Avoid
                // sampling every teammate's history for each such point.
                let spread_weight = 1.0 - apron_weight(recorded, center);
                let point = if spread_weight == 0.0 {
                    recorded
                } else {
                    // Away from the compound, leave room for both packs and
                    // extended arms at a shared field site. Fade in past the
                    // outer buildings to keep the calibrated approaches.
                    let field = ((recorded.distance(center) - 120.0) / 60.0).clamp(0.0, 1.0);
                    let near = || eased_spread(replay, fog, agent, at, recorded) * spread_weight;
                    if field == 0.0 {
                        recorded + near()
                    } else {
                        // Out there a road goes round what grows on it.
                        let walls = replay.memo.walls();
                        let open = |q| walk::field(replay, &walls, center, q);
                        let base = open(recorded);
                        let company: Vec<_> = replay
                            .memo_positions(at)
                            .iter()
                            .map(|q| q.map(open))
                            .collect();
                        let far = base + field_offset(fog, &company, agent, base, &walls);
                        if field == 1.0 {
                            far
                        } else {
                            (recorded + near()).lerp(far, field)
                        }
                    }
                };
                apron_position(replay, agent, point)
            },
        );
        if let Some(previous) = path.last().copied() {
            let Some(segment) = layout.clear_path(previous, placed, 2.0) else {
                return layout.certified_hold(agent, Some(previous));
            };
            for next in segment.iter().skip(1).copied() {
                distance += path.last().unwrap().distance(next);
                path.push(next);
            }
        } else {
            path.push(placed);
        }
        distance_sum += distance * w;
        weight += w;
    }
    if weight > 0.0 {
        let target = distance_sum / weight;
        let mut walked = 0.0;
        for segment in path.windows(2) {
            let length = segment[0].distance(segment[1]);
            if walked + length >= target && length > 0.0 {
                return p - now
                    + segment[0].lerp(segment[1], ((target - walked) / length).clamp(0.0, 1.0));
            }
            walked += length;
        }
        p - now + path.last().copied().unwrap_or(p)
    } else {
        layout.certified_hold(agent, path.last().copied())
    }
}

/// At most 75 cells for the supported 0.3 second window. Sampling before a
/// held-position cut would glide from an old/private position, so the first
/// sample is clamped to that actual cut when it falls inside a grid cell.
pub(crate) fn compound_samples(
    replay: &Replay,
    agent: usize,
    tick: f32,
    ahead: bool,
) -> Option<Vec<(f32, f32)>> {
    let (lo, hi) = crate::art::motion_plan::body_window(replay, agent, tick, ahead)?;
    // The loaded compound takes its own safe path samples. Keep its
    // bounded integration independent of easing on the public roads.
    let hz = crate::fx::tick_rate(&replay.episode);
    let half = crate::art::motion_plan::AHEAD_WINDOW_SECONDS * hz * 0.5;
    let (lo, hi) = if ahead {
        (lo.max(tick - half), hi.min(tick + half))
    } else {
        (lo, hi)
    };
    let step = hz / 240.0;
    if !lo.is_finite() || !hi.is_finite() || !step.is_finite() {
        return None;
    }
    if hi <= lo {
        return Some(vec![(lo, 1.0)]);
    }
    let first = (lo / step).floor() as i64;
    let last = (hi / step).ceil() as i64;
    if last.saturating_sub(first) > 75 {
        return None;
    }
    let cut = crate::art::motion_plan::body_window(replay, agent, lo, false)?.0;
    Some(
        (first..last)
            .filter_map(|i| {
                let start = i as f32 * step;
                let end = (i + 1) as f32 * step;
                let weight = end.min(hi) - start.max(lo);
                (weight > 0.0).then_some((start.max(cut), weight))
            })
            .collect(),
    )
}

/// Scientist `agent`'s step to its side of a spot it shares, at `body` on its
/// path. It comes in with the distance left to a teammate standing there, so
/// it is over when the walk is, and goes the same way on leaving. Who stands
/// where is averaged over the last `SPREAD_EASE_TICKS`, so a teammate coming
/// or going changes it smoothly. Only teammates this view shows count.
fn eased_spread(replay: &Replay, fog: &FogView, agent: usize, tick: f32, body: Vec2) -> Vec2 {
    let table = spots::spots(replay, tick);
    let seen = |k: usize| fog.agent_alpha(k) > 0.2;
    let near = |at: Vec2| {
        let t = (1.0 - body.distance(at) / APPROACH).clamp(0.0, 1.0);
        t * t * (3.0 - 2.0 * t)
    };
    let mut known: Vec<(Vec2, u8, Option<spots::Pair>, Vec2)> = Vec::new();
    let mut side_step = |at: Vec2, side: u8, pair: Option<spots::Pair>| {
        let found = known
            .iter()
            .find(|(p, s, t, _)| *p == at && *s == side && *t == pair);
        found.map(|(_, _, _, step)| *step).unwrap_or_else(|| {
            let step = walk::side(replay, fog, at, side, pair.as_ref());
            known.push((at, side, pair, step));
            step
        })
    };
    let mut step_at = |t: u64| {
        let Some(mine) = table.at(agent, t) else {
            return Vec2::ZERO;
        };
        let shares = |k: usize, s: &spots::Spot| {
            spots::share(&replay.map, k, agent, s.at) && s.at.distance(mine.at) < spots::SHARED
        };
        let others: Vec<(usize, spots::Spot)> = (0..table.count())
            .filter(|k| *k != agent)
            .filter_map(|k| Some((k, table.at(k, t)?)))
            .collect();
        let (mut hidden, mut shown) = (false, false);
        for (k, s) in &others {
            if shares(*k, s) {
                shown |= seen(*k);
                hidden |= !seen(*k);
            }
        }
        if shown || (table.standing(agent, t) && mine.side != 0) {
            // A teammate out of this view must not show in where I stand.
            return if hidden && !shown {
                Vec2::ZERO
            } else {
                {
                    let here = replay.agent_position(agent, t as f32).unwrap_or(mine.at);
                    side_step(here, mine.side, mine.pair)
                }
            };
        }
        // On the way to, or from, a spot where others stand: its next side.
        others
            .iter()
            .filter(|(k, s)| {
                seen(*k) && table.standing(*k, t) && spots::share(&replay.map, *k, agent, s.at)
            })
            .min_by(|(_, a), (_, b)| body.distance(a.at).total_cmp(&body.distance(b.at)))
            .map_or(Vec2::ZERO, |(_, spot)| {
                let side = spots::free(
                    others
                        .iter()
                        .filter(|(k, s)| seen(*k) && s.at.distance(spot.at) < spots::SHARED)
                        .map(|(_, s)| s.side),
                );
                side_step(spot.at, side, None) * near(spot.at)
            })
    };
    let mut sum = Vec2::ZERO;
    let mut weight = 0.0;
    let mut round = Vec::new();
    let pair_at = |t: u64| table.at(agent, t).and_then(|s| s.pair);
    let mut last: Option<(u64, Vec2)> = None;
    for k in 0..=SPREAD_EASE_SAMPLES {
        let t = tick - k as f32 * SPREAD_EASE_TICKS / SPREAD_EASE_SAMPLES as f32;
        if t < 0.0 && k > 0 {
            break;
        }
        let at = t.max(0.0) as u64;
        let step = match last {
            Some((then, step)) if then == at => step,
            _ => step_at(at),
        };
        last = Some((at, step));
        let w = (SPREAD_EASE_SAMPLES + 1 - k) as f32;
        sum += step * w;
        weight += w;
        if let Some(pair) = pair_at(at).filter(|_| step != Vec2::ZERO) {
            round.push((pair.across, step, w));
        }
    }
    let samples = |list: &[(Vec2, Vec2, f32)]| list.iter().map(|s| s.2).sum::<f32>();
    match pair_at(tick.max(0.0) as u64) {
        Some(pair) if samples(&round) >= weight => pair.round(&round),
        _ => sum / weight,
    }
}

/// Whether `a` and `b` are recorded on the same spot at `tick`.
pub(crate) fn on_one_spot(replay: &Replay, a: usize, b: usize, tick: f32) -> bool {
    let at = |k| replay.agent_position(k, tick);
    let went = |k, p: Vec2| {
        let before = replay.agent_position(k, (tick - 1.0).max(0.0));
        before.map_or(Vec2::ZERO, |q| p - q)
    };
    at(a).zip(at(b)).is_some_and(|(p, q)| {
        // Two on their way in different directions only cross there.
        let (mine, theirs) = (went(a, p), went(b, q));
        let crossing =
            mine.length().min(theirs.length()) > 0.3 && mine.distance(theirs) > mine.length();
        !crossing && p.distance(q) < spots::SHARED && spots::share(&replay.map, a, b, p)
    })
}

/// Samples of the apron step across the body path's window.
const APRON_SAMPLES: usize = 16;

/// The apron step (`apron_position`) at `base`, averaged over the body
/// path's window (cut at a jump) with the point carried along the recorded
/// path: the step swings a suit up to 45 units sideways within 42 units of
/// the station, and averaged it eases in and out like the walk. A standing
/// suit gets the step at `base` exactly.
fn eased_apron(replay: &Replay, agent: usize, tick: f32, base: Vec2, ahead: bool) -> Vec2 {
    let step = |q: Vec2| compact_apron_position(replay, agent, q) - q;
    let (Some(now), Some((lo, hi))) = (
        replay.agent_position(agent, tick),
        crate::art::motion_plan::body_window(replay, agent, tick, ahead),
    ) else {
        return step(base);
    };
    let sample = |t| {
        let then = replay.agent_position(agent, t).unwrap_or(now);
        step(base + then - now)
    };
    let mut sum = Vec2::ZERO;
    for i in 0..APRON_SAMPLES {
        let a = lo + (hi - lo) * i as f32 / APRON_SAMPLES as f32;
        let b = lo + (hi - lo) * (i + 1) as f32 / APRON_SAMPLES as f32;
        let t = lo + (hi - lo) * (i as f32 + 0.5) / APRON_SAMPLES as f32;
        let middle = sample(t);
        let left = sample(a);
        let right = sample(b);
        // The radial apron projection changes sides when an approach
        // crosses its center. One midpoint then contributes a whole
        // diameter in a single instant. Blend into the integrated estimate
        // as a cell spans a large turn; switching estimates at a hard
        // threshold would introduce a smaller jump on other approaches.
        let turn = left
            .distance(right)
            .max(left.distance(middle))
            .max(right.distance(middle));
        let t = ((turn - HAB_CLEARANCE * 0.5) / (HAB_CLEARANCE * 0.5)).clamp(0.0, 1.0);
        sum += if t > 0.0 {
            let blend = t * t * t * (10.0 + t * (-15.0 + 6.0 * t));
            middle.lerp(
                apron_cell_mean(&sample, a, b, [left, middle, right], 12),
                blend,
            )
        } else {
            middle
        };
    }
    sum / APRON_SAMPLES as f32
}

fn apron_cell_mean(
    sample: &impl Fn(f32) -> Vec2,
    a: f32,
    b: f32,
    values: [Vec2; 3],
    depth: u8,
) -> Vec2 {
    let [left, middle, right] = values;
    let midpoint = (a + b) * 0.5;
    let quarter = sample((a + midpoint) * 0.5);
    let three_quarters = sample((midpoint + b) * 0.5);
    let coarse = (left + middle * 4.0 + right) / 6.0;
    let fine = (left + quarter * 4.0 + middle * 2.0 + three_quarters * 4.0 + right) / 12.0;
    if depth == 0 || midpoint == a || midpoint == b || fine.distance(coarse) < 0.015 {
        return fine;
    }
    (apron_cell_mean(sample, a, midpoint, [left, quarter, middle], depth - 1)
        + apron_cell_mean(
            sample,
            midpoint,
            b,
            [middle, three_quarters, right],
            depth - 1,
        ))
        * 0.5
}

fn projected_art_anchor(
    rig: &CameraRig,
    replay: &ReplayRes,
    fog: &FogView,
    known: &[regions::Region],
    agent: usize,
    tick: f32,
    p: Vec2,
) -> Vec2 {
    if !palette::isometric() {
        return p;
    }
    let p = visual_position(replay, fog, agent, tick, p);
    let height = visible_ground_height(p, known, replay);
    let vertical_projection = (1.0 - rig.squash() * rig.squash()).sqrt();
    p + rig.unproject_delta(Vec2::Y * height * vertical_projection)
}

fn screen_offset_world(rig: &CameraRig, pixels: Vec2, world_units_per_pixel: f32) -> Vec2 {
    let offset = pixels * world_units_per_pixel;
    if palette::isometric() {
        rig.unproject_delta(offset)
    } else {
        offset
    }
}

#[derive(Component)]
pub struct AgentMarker(pub usize);

/// The parts of a scientist's classic marker, so a theme can hide or
/// replace one without depending on spawn order.
#[derive(Component, Clone, Copy, Debug, PartialEq, Eq)]
pub enum MarkerPart {
    /// The identity halo at the scientist's feet; the art keeps it.
    Halo,
    Ring,
    Disc,
    Icon,
}

#[derive(Component)]
pub struct AgentLabel(pub usize);

/// Fill of the progress bar under a scientist doing a multi-tick action.
#[derive(Component)]
pub struct ActionProgress(pub usize);

/// Speech bubble with a scientist's latest team message, shown for
/// `BUBBLE_TICKS` after it was sent.
#[derive(Component)]
pub struct AgentBubble(pub usize);

/// Ticks a message stays up as a bubble (4 s of sim time at 60 ticks/s).
pub const BUBBLE_TICKS: u64 = 240;
const BUBBLE_CHARS: usize = 42;

/// Height of an action label row and of a bubble row, in pixels.
const LABEL_ROW: f32 = 19.0;
const BUBBLE_ROW: f32 = 18.0;
/// Lift of a label that nothing pushes up.
const LABEL_LIFT: f32 = 19.0;
/// Width of one character of the 12 px label font, and the padding around
/// a label, used to size label boxes before their text is laid out.
const CHAR_PX: f32 = 7.2;
const LABEL_PAD_PX: f32 = 4.0;

/// One scientist's label and bubble to place, in screen pixels: the marker
/// position (y up) and the box widths.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct LabelBox {
    pub anchor: Vec2,
    pub width: f32,
    pub bubble_width: Option<f32>,
    pub bubble_x: f32,
}

fn bubble_side_offset(rig: &CameraRig, anchor: Vec2, width: f32) -> f32 {
    if !palette::isometric() || rig.mode == CameraMode::Full {
        return 0.0;
    }
    let x = rig.project_delta(anchor - rig.area_center()).x / rig.scale;
    let side = if x >= 0.0 { -1.0 } else { 1.0 };
    let half = rig.area_half.x;
    let min_x = -half + width * 0.5 + 8.0;
    let max_x = half - width * 0.5 - 8.0;
    let desired = if min_x <= max_x {
        (x + side * (width * 0.5 + 24.0)).clamp(min_x, max_x)
    } else {
        0.0
    };
    desired - x
}

/// Extra lift of labels and bubbles in the art theme, whose figure stands
/// taller than the classic marker (`art/actors.rs`), and grows with the
/// zoom (`camera::Grow`; 1 on the full map and always in classic).
fn figure_lift(grow: f32) -> f32 {
    let base = if palette::art() { 12.0 } else { 0.0 };
    base + (LABEL_LIFT + base) * (grow - 1.0)
}

/// The width in pixels of a label or bubble showing `text`.
pub fn text_width(text: &str) -> f32 {
    text.chars().count() as f32 * CHAR_PX + LABEL_PAD_PX
}

/// Rect of a box of `width` and `height` whose bottom center sits `lift`
/// pixels above `anchor`.
fn label_rect(anchor: Vec2, width: f32, lift: f32, height: f32) -> Rect {
    Rect::new(
        anchor.x - width / 2.0,
        anchor.y + lift,
        anchor.x + width / 2.0,
        anchor.y + lift + height,
    )
}

fn overlaps(a: &Rect, b: &Rect) -> bool {
    a.min.x < b.max.x && b.min.x < a.max.x && a.min.y < b.max.y && b.min.y < a.max.y
}

/// The lowest lift at or above `lift` at which a box clears every placed
/// box: each time it hits one, it moves to just above that one's top.
fn lift_clear(anchor: Vec2, width: f32, mut lift: f32, height: f32, placed: &[Rect]) -> f32 {
    // Each round clears at least one placed box, so it ends within
    // placed.len() + 1 rounds; the bound also stops it when float rounding
    // (anchors far from the origin) keeps the lift from growing, which hung
    // the 18000-tick playback.
    for _ in 0..=placed.len() + 1 {
        let r = label_rect(anchor, width, lift, height);
        let top = placed
            .iter()
            .filter(|p| overlaps(p, &r))
            .map(|p| p.max.y)
            .max_by(f32::total_cmp);
        match top {
            // An overlapping box's top is above this box's bottom, so the
            // lift grows every round and the loop ends.
            Some(top) => lift = top - anchor.y,
            None => return lift,
        }
    }
    lift
}

/// Height above its marker of each scientist's label and, when it has one
/// up, its bubble, placed by screen proximity. In id order, each label
/// starts one row above its marker and rises until it clears every label
/// and bubble placed before it; a bubble starts right above its own label.
/// Scientists far apart on screen keep the plain lift, and labels whose
/// markers are close (on one spot, or a few pixels apart on a route) never
/// overprint.
pub fn place_labels(items: &[LabelBox]) -> Vec<(f32, Option<f32>)> {
    let mut placed: Vec<Rect> = Vec::with_capacity(items.len() * 2);
    items
        .iter()
        .map(|item| {
            let label = lift_clear(item.anchor, item.width, LABEL_LIFT, LABEL_ROW, &placed);
            placed.push(label_rect(item.anchor, item.width, label, LABEL_ROW));
            let bubble = item.bubble_width.map(|w| {
                let anchor = item.anchor + Vec2::X * item.bubble_x;
                let start = label + LABEL_ROW;
                let at = lift_clear(anchor, w, start, BUBBLE_ROW, &placed);
                placed.push(label_rect(anchor, w, at, BUBBLE_ROW));
                at
            });
            (label, bubble)
        })
        .collect()
}

fn bubble_for(replay: &Replay, agent: &AgentFrame, now: u64) -> Option<String> {
    let m = agent.msg.as_ref()?;
    bubble_text(&bubble_words(replay, &m.payload), m.tick, now)
}

/// A message as its bubble says it: a placed message names its zone by the
/// map's name ("look at Station Nansen", "cryo crystal at Ember Flats") and
/// a note is its own text, as the first-person caption reads it; anything
/// else keeps the feed's wording.
fn bubble_words(replay: &Replay, payload: &serde_json::Value) -> String {
    let body = payload
        .as_object()
        .and_then(|o| o.values().next())
        .and_then(serde_json::Value::as_object);
    let placed = body.is_some_and(|b| {
        b.contains_key("zone_id") || b.contains_key("position") || b.contains_key("text")
    });
    if placed {
        crate::intent::message_words(replay, &serde_json::Value::Null, Some(payload))
    } else {
        adapter::message_text(payload)
    }
}

/// The action label of scientist `i`: " Fourier  move Ember Flats ", or with
/// `compact` (the art theme without the analysis layer, where the figure's
/// pose and action icon carry the verb) the name as a world marker,
/// "FOURIER".
fn label_text(replay: &Replay, frame: &Frame, i: usize, tick: u64, compact: bool) -> String {
    let name = crate::ui::words::scientist_name(i);
    if compact {
        return name.to_uppercase();
    }
    match frame.agents.get(i) {
        Some(a) => {
            let action = a.display_action(tick);
            match (&a.target, action == a.action) {
                (Some(target), true) if action != "noop" => {
                    format!(" {name}  {} {} ", action, replay.target_label(target))
                }
                _ => format!(" {name}  {} ", action),
            }
        }
        None => format!(" {name} "),
    }
}

/// Label and bubble lifts of every scientist at `tick`, from their marker
/// positions on screen (`scale` world units per pixel).
fn frame_lifts(
    rig: &CameraRig,
    replay: &ReplayRes,
    fog: &FogView,
    known: &[regions::Region],
    tick: f32,
    grow: f32,
    compact: bool,
) -> Vec<(f32, Option<f32>)> {
    let count = replay.episode.agent_count;
    let Some(frame) = replay.try_frame(tick) else {
        return Vec::new();
    };
    let now = tick.max(0.0) as u64;
    let scale = rig.scale.max(f32::EPSILON);
    let items: Vec<LabelBox> = (0..count)
        .map(|i| {
            // A scientist with no position is placed far away, so it
            // pushes no one.
            let anchor = replay
                .agent_position(i, tick)
                .map(|p| {
                    let at = projected_art_anchor(rig, replay, fog, known, i, tick, p);
                    if palette::isometric() {
                        rig.project_delta(at) / scale + spread(i, count) * grow
                    } else {
                        at / scale + spread(i, count) * grow
                    }
                })
                .unwrap_or(Vec2::new(1.0e7 * (i as f32 + 1.0), 1.0e7));
            let bubble_width = frame
                .agents
                .get(i)
                .and_then(|a| bubble_for(replay, a, now))
                .map(|b| text_width(&b));
            let bubble_x = replay
                .agent_position(i, tick)
                .zip(bubble_width)
                .map(|(p, width)| {
                    bubble_side_offset(
                        rig,
                        projected_art_anchor(rig, replay, fog, known, i, tick, p),
                        width,
                    )
                })
                .unwrap_or(0.0);
            LabelBox {
                anchor,
                width: text_width(&label_text(replay, frame, i, now, compact)),
                bubble_width,
                bubble_x,
            }
        })
        .collect();
    place_labels(&items)
}

/// Bubble text for a message sent at `sent`, or None once it has expired.
pub fn bubble_text(text: &str, sent: u64, now: u64) -> Option<String> {
    if now < sent || now - sent >= BUBBLE_TICKS || text.is_empty() {
        return None;
    }
    let short: String = text.chars().take(BUBBLE_CHARS).collect();
    let ellipsis = if short.len() < text.len() { "..." } else { "" };
    Some(format!(" \"{short}{ellipsis}\" "))
}

/// Depth of a trail dot. Every dot gets its own depth in [10, 11), so
/// overlapping translucent dots draw in a fixed order (no ties for the
/// sorter to break differently between frames): a later scientist's trail
/// above an earlier one's, and within a trail the newer dot on top.
pub fn trail_z(agent: usize, step: usize) -> f32 {
    let per_agent = 1.0 / 16.0;
    let slot = (agent % 16) as f32 * per_agent;
    let within = (TRAIL_DOTS - step.min(TRAIL_DOTS)) as f32 / (TRAIL_DOTS as f32 + 1.0);
    10.0 + slot + within * per_agent * 0.9
}

#[derive(Component)]
pub struct TrailDot {
    agent: usize,
    step: usize,
    /// Its undimmed color.
    base: Color,
}

/// A scientist marker's materials with their undimmed colors, so the fog
/// view can dim the marker and restore it.
#[derive(Component)]
struct AgentLook {
    agent: usize,
    materials: Vec<(Handle<ColorMaterial>, Color)>,
}

/// The icon sprite of scientist `agent`, with its undimmed color.
#[derive(Component)]
struct AgentIcon {
    agent: usize,
    color: Color,
}

/// A label or bubble text of scientist `agent`, with its undimmed text and
/// background colors.
#[derive(Component)]
struct AgentTextLook {
    agent: usize,
    text: Color,
    background: Color,
}

/// `color` at `factor` of its alpha.
pub fn dimmed(color: Color, factor: f32) -> Color {
    color.with_alpha(color.alpha() * factor)
}

pub struct AgentsPlugin;

impl Plugin for AgentsPlugin {
    fn build(&self, app: &mut App) {
        app.add_plugins(crate::intent::IntentPlugin)
            .add_systems(OnEnter(ViewState::Ready), spawn_agents)
            .add_systems(
                Update,
                (
                    update_agents,
                    update_bubbles,
                    update_progress,
                    update_trails,
                    dim_out_of_view.after(FogCompute),
                )
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

/// Screen offset in pixels for the flat view. Isometric suits already separate
/// co-located scientists in `visual_position`, so another offset would detach
/// labels, message bubbles, trails, and analysis cues from their 3D speaker.
pub fn spread(index: usize, count: usize) -> Vec2 {
    if palette::isometric() {
        Vec2::ZERO
    } else {
        Vec2::new((index as f32 - (count as f32 - 1.0) / 2.0) * SPREAD_PX, 0.0)
    }
}

pub fn spawn_agents(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    icons: Res<Icons>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
    fonts: Option<Res<crate::ui::UiFonts>>,
) {
    let scope = DespawnOnExit(ViewState::Ready);
    let disc = meshes.add(Circle::new(1.0));
    let quad = meshes.add(Rectangle::new(1.0, 1.0));
    let count = replay.episode.agent_count;
    for i in 0..count {
        let color = palette::agent_color(i);
        // Each scientist owns its materials, so one can dim alone.
        let look: Vec<(Handle<ColorMaterial>, Color)> = [
            color.with_alpha(0.22),
            color,
            palette::BACKGROUND,
            palette::TRACK,
            color,
        ]
        .into_iter()
        .map(|c| (materials.add(c), c))
        .collect();
        let [halo, ring, dark, track, fill] = std::array::from_fn(|n| look[n].0.clone());
        // The art theme names actors with a world marker (art bible 9):
        // the role in Condensed capitals with a hard shadow, no plate.
        let art = palette::art();
        let label_bg = if art {
            Color::NONE
        } else {
            palette::BACKGROUND.with_alpha(0.8)
        };
        commands.spawn((
            scope.clone(),
            AgentMarker(i),
            AgentLook {
                agent: i,
                materials: look,
            },
            Transform::from_xyz(0.0, 0.0, 20.0 + i as f32),
            Visibility::default(),
            ScreenScaled,
            Grows,
            children![
                (
                    Mesh2d(disc.clone()),
                    MeshMaterial2d(halo),
                    MarkerPart::Halo,
                    Transform::from_xyz(0.0, 0.0, 0.0).with_scale(Vec3::splat(15.0)),
                ),
                (
                    Mesh2d(disc.clone()),
                    MeshMaterial2d(ring),
                    MarkerPart::Ring,
                    Transform::from_xyz(0.0, 0.0, 0.1).with_scale(Vec3::splat(11.5)),
                ),
                (
                    Mesh2d(disc.clone()),
                    MeshMaterial2d(dark),
                    MarkerPart::Disc,
                    Transform::from_xyz(0.0, 0.0, 0.2).with_scale(Vec3::splat(9.5)),
                ),
                (
                    Sprite {
                        image: icons.scientist.clone(),
                        color,
                        custom_size: Some(Vec2::splat(15.0)),
                        ..default()
                    },
                    AgentIcon { agent: i, color },
                    MarkerPart::Icon,
                    Transform::from_xyz(0.0, 0.0, 0.3),
                ),
                (
                    Mesh2d(quad.clone()),
                    MeshMaterial2d(track),
                    Transform::from_xyz(0.0, -17.0, 0.3).with_scale(Vec3::new(
                        PROGRESS_WIDTH,
                        4.0,
                        1.0
                    )),
                    Visibility::Hidden,
                    ActionProgress(usize::MAX - i),
                ),
                (
                    Mesh2d(quad.clone()),
                    MeshMaterial2d(fill),
                    Transform::from_xyz(0.0, -17.0, 0.4).with_scale(Vec3::new(
                        PROGRESS_WIDTH,
                        4.0,
                        1.0
                    )),
                    Visibility::Hidden,
                    ActionProgress(i),
                ),
            ],
        ));
        commands.spawn((
            scope.clone(),
            AgentLabel(i),
            Transform::from_xyz(0.0, 0.0, 30.0 + i as f32),
            Visibility::default(),
            ScreenScaled,
            children![(
                Text2d::new(""),
                match (&fonts, art) {
                    (Some(f), true) => f.font(crate::ui::Face::Caption, 14.0),
                    _ => label_font(12.0),
                },
                bevy::text::LetterSpacing::Rem(if art { 0.14 } else { 0.0 }),
                bevy::sprite::Text2dShadow {
                    offset: Vec2::new(1.0, -1.0),
                    color: if art {
                        Color::srgba(0.0, 0.0, 0.0, 0.65)
                    } else {
                        Color::NONE
                    },
                },
                TextColor(color),
                TextBackgroundColor(label_bg),
                AgentTextLook {
                    agent: i,
                    text: color,
                    background: label_bg,
                },
                Anchor::BOTTOM_CENTER,
                Transform::from_xyz(0.0, 0.0, 0.0),
            )],
        ));
        commands.spawn((
            scope.clone(),
            AgentBubble(i),
            Transform::from_xyz(0.0, 0.0, 32.0 + i as f32),
            Visibility::Hidden,
            ScreenScaled,
            children![(
                Text2d::new(""),
                label_font(12.0),
                TextColor(color),
                TextBackgroundColor(palette::BUBBLE),
                AgentTextLook {
                    agent: i,
                    text: color,
                    background: palette::BUBBLE,
                },
                Anchor::BOTTOM_CENTER,
                Transform::from_xyz(0.0, 0.0, 0.0),
            )],
        ));
        for step in 0..TRAIL_DOTS {
            let fade = 1.0 - step as f32 / TRAIL_DOTS as f32;
            let base = color.with_alpha(0.45 * fade);
            commands.spawn((
                scope.clone(),
                TrailDot {
                    agent: i,
                    step,
                    base,
                },
                Mesh2d(disc.clone()),
                MeshMaterial2d(materials.add(base)),
                Transform::from_xyz(0.0, 0.0, trail_z(i, step)),
                Visibility::Hidden,
            ));
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn update_agents(
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    view: Res<ViewScale>,
    grow: Res<Grow>,
    layers: Res<crate::focus::Layers>,
    fog: Res<FogView>,
    mut markers: Query<(&AgentMarker, &mut Transform, &mut Visibility), Without<AgentLabel>>,
    mut labels: Query<
        (&AgentLabel, &mut Transform, &mut Visibility, &Children),
        Without<AgentMarker>,
    >,
    mut texts: Query<&mut Text2d>,
    seat: Option<Res<crate::seat::SeatRes>>,
) {
    let count = replay.episode.agent_count;
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let tick = pb.tick.max(0.0) as u64;
    let compact = !crate::art::analysis_shown(&layers);
    // A seat's own scientist is named by its card and its ring; in the
    // replay the Team panel names everyone, so the art camera shows no
    // crew names at all.
    let own = seat.as_ref().and_then(|s| s.seat()).map(|k| k as usize);
    // In the isometric art camera the intent tags (`intent.rs`) carry the
    // name with the task, over the helmet, so the flat marker stands down.
    let tagged = compact && palette::isometric();
    let named = |i: usize| !tagged && (!compact || (own.is_some() && own != Some(i)));
    let known: Vec<_> = regions::regions(&replay)
        .into_iter()
        .filter(|region| regions::region_known(&fog, region.zone))
        .collect();
    let lifts = frame_lifts(&rig, &replay, &fog, &known, pb.tick, grow.0, compact);
    for (marker, mut t, mut vis) in &mut markers {
        match replay.agent_position(marker.0, pb.tick) {
            Some(p) => {
                let p = projected_art_anchor(&rig, &replay, &fog, &known, marker.0, pb.tick, p)
                    + screen_offset_world(&rig, spread(marker.0, count) * grow.0, view.0);
                t.translation.x = p.x;
                t.translation.y = p.y;
                *vis = Visibility::Inherited;
            }
            None => *vis = Visibility::Hidden,
        }
    }
    for (label, mut t, mut vis, children) in &mut labels {
        let Some(p) = replay
            .agent_position(label.0, pb.tick)
            .filter(|_| named(label.0))
        else {
            *vis = Visibility::Hidden;
            continue;
        };
        *vis = Visibility::Inherited;
        // Labels stack by screen proximity, so markers close together
        // never overprint their labels.
        let lift = lifts.get(label.0).map(|l| l.0).unwrap_or(LABEL_LIFT);
        let p = projected_art_anchor(&rig, &replay, &fog, &known, label.0, pb.tick, p)
            + screen_offset_world(
                &rig,
                spread(label.0, count) * grow.0 + Vec2::new(0.0, lift + figure_lift(grow.0)),
                view.0,
            );
        t.translation.x = p.x;
        t.translation.y = p.y;
        let value = label_text(&replay, frame, label.0, tick, compact);
        for child in children.iter() {
            if let Ok(mut text) = texts.get_mut(child)
                && text.0 != value
            {
                text.0 = value.clone();
            }
        }
    }
}

/// Bubbles sit above the stack of action labels, one row per scientist.
#[allow(clippy::too_many_arguments)]
fn update_bubbles(
    rig: Res<CameraRig>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    view: Res<ViewScale>,
    grow: Res<Grow>,
    layers: Res<crate::focus::Layers>,
    fog: Res<FogView>,
    mut bubbles: Query<(&AgentBubble, &mut Transform, &mut Visibility, &Children)>,
    mut texts: Query<&mut Text2d>,
) {
    let count = replay.episode.agent_count;
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let now = pb.tick.max(0.0) as u64;
    let compact = !crate::art::analysis_shown(&layers);
    let known: Vec<_> = regions::regions(&replay)
        .into_iter()
        .filter(|region| regions::region_known(&fog, region.zone))
        .collect();
    let lifts = frame_lifts(&rig, &replay, &fog, &known, pb.tick, grow.0, compact);
    for (bubble, mut t, mut vis, children) in &mut bubbles {
        let text = frame
            .agents
            .get(bubble.0)
            .and_then(|a| bubble_for(&replay, a, now));
        let (Some(text), Some(p)) = (text, replay.agent_position(bubble.0, pb.tick)) else {
            if *vis != Visibility::Hidden {
                *vis = Visibility::Hidden;
            }
            continue;
        };
        *vis = Visibility::Inherited;
        let Some(lift) = lifts.get(bubble.0).and_then(|l| l.1) else {
            continue;
        };
        let anchor = projected_art_anchor(&rig, &replay, &fog, &known, bubble.0, pb.tick, p);
        // A full message hovering across the workface hides both the task
        // and its effects. In a close art camera, put it beside the speaker
        // on the roomier side of the map.
        let bubble_x = bubble_side_offset(&rig, anchor, text_width(&text));
        let p = anchor
            + screen_offset_world(
                &rig,
                spread(bubble.0, count) * grow.0 + Vec2::new(bubble_x, lift + figure_lift(grow.0)),
                view.0,
            );
        t.translation.x = p.x;
        t.translation.y = p.y;
        for child in children.iter() {
            if let Ok(mut t2) = texts.get_mut(child)
                && t2.0 != text
            {
                t2.0 = text.clone();
            }
        }
    }
}

/// Progress bars for multi-tick actions. Index `usize::MAX - i` is agent
/// `i`'s track, shown and hidden with its fill.
fn update_progress(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    layers: Option<Res<crate::focus::Layers>>,
    mut bars: Query<(&ActionProgress, &mut Transform, &mut Visibility)>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    // The mesh world shows work as action beats (`fx::beats`); the flat bar
    // would project into a colored stick at the suit's feet, so it waits
    // for the analysis layer there.
    let shown = !palette::isometric() || layers.as_deref().is_some_and(crate::art::analysis_shown);
    let count = replay.episode.agent_count;
    for (bar, mut t, mut vis) in &mut bars {
        let (agent, is_track) = if bar.0 >= count && bar.0 > usize::MAX / 2 {
            (usize::MAX - bar.0, true)
        } else {
            (bar.0, false)
        };
        let progress = frame.agents.get(agent).and_then(|a| a.progress);
        let target = match progress.filter(|_| shown) {
            Some(p) => {
                if !is_track {
                    let p = p.clamp(0.02, 1.0);
                    t.scale.x = PROGRESS_WIDTH * p;
                    t.translation.x = -PROGRESS_WIDTH / 2.0 * (1.0 - p);
                }
                Visibility::Inherited
            }
            None => Visibility::Hidden,
        };
        if *vis != target {
            *vis = target;
        }
    }
}

/// Dim the true marker, label, bubble and trail of each teammate out of
/// the focused scientist's view; restore them when it comes back into
/// view or the focus or fog layer changes. Writes only on a change.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
fn dim_out_of_view(
    fog: Res<FogView>,
    looks: Query<&AgentLook>,
    added: Query<(), Added<AgentLook>>,
    mut icons: Query<(&AgentIcon, &mut Sprite)>,
    mut texts: Query<(&AgentTextLook, &mut TextColor, &mut TextBackgroundColor)>,
    trails: Query<(&TrailDot, &MeshMaterial2d<ColorMaterial>)>,
    mut materials: ResMut<Assets<ColorMaterial>>,
    mut applied: Local<Vec<f32>>,
) {
    let count = looks.iter().map(|l| l.agent + 1).max().unwrap_or(0);
    let factors: Vec<f32> = (0..count).map(|k| fog.agent_alpha(k)).collect();
    // Freshly spawned views start undimmed, whatever was applied before.
    if !added.is_empty() {
        applied.clear();
    }
    if *applied == factors {
        return;
    }
    let changed = |k: usize| applied.get(k) != factors.get(k);
    for look in &looks {
        if !changed(look.agent) {
            continue;
        }
        for (handle, base) in &look.materials {
            if let Some(mut m) = materials.get_mut(handle) {
                m.color = dimmed(*base, factors[look.agent]);
            }
        }
    }
    for (icon, mut sprite) in &mut icons {
        if changed(icon.agent) {
            sprite.color = dimmed(icon.color, factors[icon.agent]);
        }
    }
    for (look, mut color, mut background) in &mut texts {
        if changed(look.agent) {
            color.0 = dimmed(look.text, factors[look.agent]);
            background.0 = dimmed(look.background, factors[look.agent]);
        }
    }
    for (dot, material) in &trails {
        if changed(dot.agent)
            && let Some(mut m) = materials.get_mut(&material.0)
        {
            m.color = dimmed(dot.base, factors[dot.agent]);
        }
    }
    *applied = factors;
}

fn update_trails(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    view: Res<ViewScale>,
    grow: Res<Grow>,
    mut dots: Query<(&TrailDot, &mut Transform, &mut Visibility)>,
) {
    let count = replay.episode.agent_count;
    let first = replay.first_tick();
    for (dot, mut t, mut vis) in &mut dots {
        let tick = pb.tick - (dot.step as f32 + 1.0) * TRAIL_SPACING;
        let pos = if tick >= first {
            replay.agent_position(dot.agent, tick)
        } else {
            None
        };
        match pos {
            Some(p) => {
                let p = p + spread(dot.agent, count) * view.0 * grow.0;
                let r = (3.2 - dot.step as f32 * 0.07) * view.0;
                t.translation.x = p.x;
                t.translation.y = p.y;
                t.scale = Vec3::new(r, r, 1.0);
                *vis = Visibility::Inherited;
            }
            None => *vis = Visibility::Hidden,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn apron_roundtrip(agent: usize, bearing: usize, together: bool) -> Replay {
        let mut r = Replay::default();
        r.episode.agent_count = 4;
        r.episode.tick_rate = Some(60.0);
        r.map.zones = vec![crate::replay::Zone {
            id: 0,
            name: "Outpost".into(),
            x: 0.0,
            y: 0.0,
            is_outpost: true,
            terrain: None,
        }];
        let direction = Vec2::from_angle(bearing as f32 * std::f32::consts::TAU / 64.0);
        for tick in 0..=300 {
            let progress = if tick < 35 {
                0.0
            } else if tick < 65 {
                (tick - 35) as f32 / 30.0
            } else if tick < 175 {
                1.0
            } else {
                (1.0 - (tick - 175) as f32 / 30.0).max(0.0)
            };
            r.push_frame(Frame {
                tick,
                agents: (0..4)
                    .map(|k| {
                        let p = if k == agent {
                            direction * (93.214 * progress)
                        } else if together {
                            Vec2::ZERO
                        } else {
                            Vec2::new(1000.0 + k as f32 * 100.0, 1000.0)
                        };
                        AgentFrame {
                            x: Some(p.x),
                            y: Some(p.y),
                            zone: Some(0),
                            action: if k == agent && progress > 0.0 && progress < 1.0 {
                                "move"
                            } else {
                                "noop"
                            }
                            .into(),
                            ..default()
                        }
                    })
                    .collect(),
                ..default()
            });
        }
        r
    }

    #[test]
    fn an_opposite_apron_approach_has_no_subtick_body_jump() {
        let r = apron_roundtrip(0, 56, true);
        for delta in [0.25, 0.01, 0.001] {
            let mut worst = (0.0f32, 0.0f32);
            for i in 0..=5000 {
                let t = 197.0 + i as f32 * 0.001;
                let position = |t| {
                    let p = r.agent_position(0, t).unwrap();
                    unpushed_position(&r, &FogView::default(), 0, t, p, false)
                };
                let step = position(t).distance(position(t + delta));
                if step > worst.0 {
                    worst = (step, t);
                }
            }
            // A midpoint changing sides used to move the body 3.125 units
            // even as delta approached zero. Movement must scale with time.
            assert!(worst.0 < delta * 8.0 + 0.002, "delta={delta}: {worst:?}");
        }
    }

    #[test]
    fn nearby_apron_approaches_do_not_jump_when_the_sampling_method_changes() {
        for (agent, bearing, lo, hi) in [(2, 7, 200.61, 200.63), (1, 63, 201.14, 201.16)] {
            let r = apron_roundtrip(agent, bearing, false);
            let position = |t| {
                let p = r.agent_position(agent, t).unwrap();
                unpushed_position(&r, &FogView::default(), agent, t, p, false)
            };
            for i in 0..=1000 {
                let t = lo + (hi - lo) * i as f32 / 1000.0;
                let step = position(t).distance(position(t + 0.00005));
                assert!(step < 0.003, "agent={agent} tick={t}: step={step}");
            }
        }
    }

    #[test]
    fn station_actors_walk_around_the_hab() {
        let mut r = Replay::default();
        r.map.zones = vec![crate::replay::Zone {
            id: 0,
            name: "Outpost".into(),
            x: 0.0,
            y: 0.0,
            is_outpost: true,
            terrain: None,
        }];
        // Resting at the camp, each spot is outside the hab.
        for agent in 0..4 {
            let rest = apron_position(&r, agent, Vec2::ZERO);
            assert!(rest.length() >= HAB_CLEARANCE - 1e-3, "{agent}: {rest}");
        }
        // Walking out toward a road on the far side never crosses it.
        for step in 0..=60 {
            let p = Vec2::new(90.0, 30.0) * step as f32 / 60.0;
            for agent in 0..4 {
                assert!(apron_position(&r, agent, p).length() >= HAB_CLEARANCE - 1e-3);
            }
        }
    }

    /// Two scientists: S0 stands at the origin throughout, S1 waits 100
    /// units away and steps onto S0's spot at tick 30, then leaves at 90.
    fn meeting() -> Replay {
        let mut r = Replay::default();
        r.episode.agent_count = 2;
        for tick in 0..=140u64 {
            let away = !(30..90).contains(&tick);
            let at = |x: f32| crate::replay::AgentFrame {
                x: Some(x),
                y: Some(0.0),
                snap: true,
                ..default()
            };
            r.push_frame(crate::replay::Frame {
                tick,
                agents: vec![at(0.0), at(if away { 100.0 } else { 0.0 })],
                ..default()
            });
        }
        r
    }

    #[test]
    fn remembered_placement_respects_focused_permissions_and_shared_windows() {
        let replay = meeting();
        let spectator = FogView::default();
        let mut focused = FogView {
            on: true,
            focus: Some(1),
            ..default()
        };
        focused.dimmed_agents.insert(0);
        let tick = 60.0;
        let p = replay.agent_position(1, tick).unwrap();
        let crowded = placed_position(&replay, &spectator, 1, tick, p, true);
        let private = placed_position(&replay, &focused, 1, tick, p, false);
        assert_ne!(
            crowded, private,
            "hidden teammate must not spread the focused scientist"
        );
        for fog in [&spectator, &focused, &spectator, &focused] {
            let ahead = crate::art::motion_plan::may_look_ahead(fog);
            let clean = replay.clone();
            assert_eq!(
                placed_position(&replay, fog, 1, tick, p, ahead),
                placed_position(&clean, fog, 1, tick, p, ahead)
            );
        }
        focused.dimmed_agents.clear();
        let visible = placed_position(&replay, &focused, 1, tick, p, false);
        assert_eq!(visible, crowded);
        assert_ne!(visible, private);
    }

    /// Two who run together stay side by side: across their way on every
    /// straight, and round each corner without a hop or a touch.
    #[test]
    fn a_pair_runs_side_by_side_and_swings_round_with_its_way() {
        for lead in [Vec2::X, Vec2::Y, Vec2::new(1.0, 1.0), Vec2::new(0.23, 1.0)] {
            let lead = lead.normalize();
            // Along, square to the left, back the way it came, then a stop.
            let way = |tick: u64| match tick {
                0..=99 => lead,
                100..=199 => lead.perp(),
                200..=299 => -lead.perp(),
                _ => Vec2::ZERO,
            };
            let mut r = Replay::default();
            r.episode.agent_count = 2;
            r.episode.tick_rate = Some(60.0);
            r.register::<spots::Spots>();
            let mut at = Vec2::ZERO;
            for tick in 0..=340u64 {
                r.push_frame(crate::replay::Frame {
                    tick,
                    agents: vec![
                        crate::replay::AgentFrame {
                            x: Some(at.x),
                            y: Some(at.y),
                            ..default()
                        };
                        2
                    ],
                    ..default()
                });
                at += way(tick) * 4.0;
            }
            let fog = FogView::default();
            let apart = |t: f32| {
                let shown =
                    |k| placed_position(&r, &fog, k, t, r.agent_position(k, t).unwrap(), false);
                shown(1) - shown(0)
            };
            let mut last = apart(20.0);
            for half in 41..=680 {
                let t = half as f32 * 0.5;
                let now = apart(t);
                assert!(now.length() > 5.5, "{lead} at {t}: touching, {now}");
                assert!(
                    now.distance(last) < 0.6,
                    "{lead} at {t}: hops {}",
                    now.distance(last)
                );
                last = now;
                let settled = [60..=99, 160..=199, 260..=299]
                    .iter()
                    .any(|run| run.contains(&(t as u64)));
                if settled {
                    let ahead = now.normalize().dot(way(t as u64)).abs();
                    assert!(ahead < 0.15, "{lead} at {t}: one is in front, {ahead}");
                }
            }
        }
    }

    /// The first on a spot used to slide aside for each newcomer.
    #[test]
    fn whoever_is_there_first_stands_still_and_a_newcomer_walks_to_its_side() {
        // S1 walks in at 4 units a tick, stops at tick 60 on S0's spot, and
        // S0 walks off at 120.
        let mut r = Replay::default();
        r.episode.agent_count = 2;
        r.episode.tick_rate = Some(60.0);
        for tick in 0..=200u64 {
            let at = |x: f32| crate::replay::AgentFrame {
                x: Some(x),
                y: Some(0.0),
                ..default()
            };
            let out = tick.saturating_sub(120) as f32 * -4.0;
            let into = 60u64.saturating_sub(tick) as f32 * 4.0;
            r.push_frame(crate::replay::Frame {
                tick,
                agents: vec![at(out), at(into)],
                ..default()
            });
        }
        let fog = FogView::default();
        for ahead in [false, true] {
            let shown = |k: usize, t: f32| {
                placed_position(&r, &fog, k, t, r.agent_position(k, t).unwrap(), ahead)
            };
            let body =
                |k: usize, t: f32| crate::art::motion_plan::position(&r, k, t, ahead).unwrap();
            for t in 0..=110 {
                assert!(shown(0, t as f32).length() < 1e-3, "S0 moved at {t}");
            }
            let side = shown(1, 110.0);
            assert!(side.length() >= crate::art::avoidance::PAIR_GAP, "{side}");
            for t in 60..=200 {
                // Once its walk is over it does not slide, nor when S0 goes.
                if body(1, t as f32).length() < 0.05 {
                    assert!(shown(1, t as f32).distance(side) < 0.3, "slid at {t}");
                }
            }
            let mut last = [shown(0, 0.0), shown(1, 0.0)];
            for i in 1..=800 {
                let now = [shown(0, i as f32 * 0.25), shown(1, i as f32 * 0.25)];
                for k in 0..2 {
                    assert!(now[k].distance(last[k]) < 2.0, "S{k} jumps at {i}");
                }
                assert!(now[0].distance(now[1]) > 6.0, "touching at {i}");
                last = now;
            }
        }
    }

    #[test]
    fn a_live_camp_holds_still_when_a_teammate_comes_home() {
        // The visitor takes another stand, then the same one.
        for visitor in [1, 4] {
            let mut r = Replay::default();
            r.episode.agent_count = 5;
            r.episode.pace = Some(30.0);
            r.map.zones.push(crate::replay::Zone {
                id: 0,
                name: "Outpost".into(),
                x: 0.0,
                y: 0.0,
                is_outpost: true,
                terrain: None,
            });
            for tick in 0..=140u64 {
                let agents = (0..5)
                    .map(|k| {
                        let home = k == 0 || (k == visitor && (30..90).contains(&tick));
                        crate::replay::AgentFrame {
                            x: Some(if home { 0.0 } else { 200.0 * (k + 1) as f32 }),
                            y: Some(0.0),
                            snap: true,
                            ..default()
                        }
                    })
                    .collect();
                r.push_frame(crate::replay::Frame {
                    tick,
                    agents,
                    ..default()
                });
            }
            let fog = FogView::default();
            let shown = |tick: f32| visual_position(&r, &fog, 0, tick, Vec2::ZERO);
            let moved = shown(80.0).distance(shown(20.0));
            assert!(moved < 0.01, "visitor {visitor}: moved {moved}");
            let at = |k| visual_position(&r, &fog, k, 80.0, Vec2::ZERO);
            assert!(at(0).distance(at(visitor)) > 7.0, "visitor {visitor}");
        }
    }

    #[test]
    fn field_partners_make_room_before_their_centers_meet() {
        let mut fog = FogView::default();
        let end = Vec2::new(100.0, 300.0);
        for distance in 0..=48 {
            let start = end - Vec2::Y * distance as f32;
            let positions = [Some(start), Some(end)];
            let a = field_spread(&fog, &positions, 0, start);
            let b = field_spread(&fog, &positions, 1, end);
            assert_eq!(a, -b);
            assert!((start + a).distance(end + b) >= 15.9);
        }
        fog.on = true;
        fog.dimmed_agents.insert(1);
        assert_eq!(field_spread(&fog, &[Some(end); 2], 0, end), Vec2::ZERO);
    }

    #[test]
    fn the_eased_spread_moves_with_a_walking_pair() {
        // Two suits walking together stay spread by the full amount: the
        // samples follow the agent back along its path.
        let mut r = Replay::default();
        r.episode.agent_count = 2;
        for tick in 0..=60u64 {
            let at = || crate::replay::AgentFrame {
                x: Some(tick as f32 * 3.0),
                y: Some(0.0),
                ..default()
            };
            r.push_frame(crate::replay::Frame {
                tick,
                agents: vec![at(), at()],
                ..default()
            });
        }
        let fog = FogView::default();
        let p = r.agent_position(1, 45.0).unwrap();
        let apart = visual_position(&r, &fog, 1, 45.0, p) - visual_position(&r, &fog, 0, 45.0, p);
        assert!((apart.length() - COLLOCATED_SPREAD).abs() < 1e-3, "{apart}");
    }

    fn boxed(x: f32, y: f32, bubble: bool) -> LabelBox {
        LabelBox {
            anchor: Vec2::new(x, y),
            width: 120.0,
            bubble_width: bubble.then_some(160.0),
            bubble_x: 0.0,
        }
    }

    fn rects(items: &[LabelBox], lifts: &[(f32, Option<f32>)]) -> Vec<Rect> {
        let mut out = Vec::new();
        for (item, (label, bubble)) in items.iter().zip(lifts) {
            out.push(label_rect(item.anchor, item.width, *label, LABEL_ROW));
            if let (Some(w), Some(b)) = (item.bubble_width, bubble) {
                out.push(label_rect(
                    item.anchor + Vec2::X * item.bubble_x,
                    w,
                    *b,
                    BUBBLE_ROW,
                ));
            }
        }
        out
    }

    fn no_overlaps(rects: &[Rect]) -> bool {
        rects
            .iter()
            .enumerate()
            .all(|(i, a)| rects[i + 1..].iter().all(|b| !overlaps(a, b)))
    }

    #[test]
    fn a_bubble_pushes_later_labels_up() {
        // Two scientists on one spot, spread 20 px apart as the markers are.
        let items = [boxed(-10.0, 0.0, false), boxed(10.0, 0.0, false)];
        assert_eq!(place_labels(&items), vec![(19.0, None), (38.0, None)]);
        let items = [boxed(-10.0, 0.0, true), boxed(10.0, 0.0, false)];
        assert_eq!(place_labels(&items), vec![(19.0, Some(38.0)), (56.0, None)]);
    }

    #[test]
    fn close_markers_get_distinct_lifts_and_far_ones_keep_theirs() {
        // Markers a few pixels apart on a route, each within one label
        // height of the other: the plain lift would put S1's label on S0's.
        for dy in [-18.0, -10.0, -5.0, 0.0, 5.0, 10.0, 18.0] {
            for dx in [-30.0, 0.0, 12.0] {
                let items = [boxed(0.0, 0.0, false), boxed(dx, dy, false)];
                let lifts = place_labels(&items);
                let (a, b) = (lifts[0].0, lifts[1].0);
                let label_a = 0.0 + a;
                let label_b = dy + b;
                assert!(
                    (label_a - label_b).abs() >= LABEL_ROW,
                    "labels overprint at dx {dx}, dy {dy}: {lifts:?}"
                );
                assert!(no_overlaps(&rects(&items, &lifts)));
            }
        }
        // Far apart on screen: nobody is pushed.
        let items = [boxed(0.0, 0.0, true), boxed(400.0, 0.0, true)];
        assert_eq!(
            place_labels(&items),
            vec![(19.0, Some(38.0)), (19.0, Some(38.0))]
        );
        // Three on one spot with bubbles: all clear of each other.
        let items = [
            boxed(-20.0, 0.0, true),
            boxed(0.0, 3.0, false),
            boxed(20.0, -4.0, true),
        ];
        let lifts = place_labels(&items);
        assert!(no_overlaps(&rects(&items, &lifts)), "{lifts:?}");
    }

    #[test]
    fn trail_dots_have_distinct_depths_between_trails_and_structures() {
        let mut depths: Vec<f32> = (0..9)
            .flat_map(|a| (0..TRAIL_DOTS).map(move |s| trail_z(a, s)))
            .collect();
        assert!(depths.iter().all(|z| (10.0..11.0).contains(z)));
        // Newer dots (lower step) draw above older ones of the same trail.
        assert!(trail_z(0, 0) > trail_z(0, 1));
        // Every trail of scientist 1 is above all of scientist 0's.
        assert!(trail_z(1, TRAIL_DOTS - 1) > trail_z(0, 0));
        let n = depths.len();
        depths.sort_by(f32::total_cmp);
        depths.dedup();
        assert_eq!(depths.len(), n, "no two dots share a depth");
    }

    #[test]
    fn out_of_view_teammates_dim_and_come_back() {
        use crate::overlay_fog::{OUT_OF_VIEW, perceived};
        use std::collections::HashSet;
        let mut app = App::new();
        app.init_resource::<Assets<ColorMaterial>>()
            .init_resource::<FogView>()
            .add_systems(Update, dim_out_of_view);
        let color = palette::agent_color(1);
        let ring = app
            .world_mut()
            .resource_mut::<Assets<ColorMaterial>>()
            .add(color);
        let own = app
            .world_mut()
            .resource_mut::<Assets<ColorMaterial>>()
            .add(palette::agent_color(0));
        app.world_mut().spawn(AgentLook {
            agent: 1,
            materials: vec![(ring.clone(), color)],
        });
        app.world_mut().spawn(AgentLook {
            agent: 0,
            materials: vec![(own.clone(), palette::agent_color(0))],
        });
        let label = app
            .world_mut()
            .spawn((
                AgentTextLook {
                    agent: 1,
                    text: color,
                    background: palette::BUBBLE,
                },
                TextColor(color),
                TextBackgroundColor(palette::BUBBLE),
            ))
            .id();
        let alpha = |app: &App, h: &Handle<ColorMaterial>| {
            app.world()
                .resource::<Assets<ColorMaterial>>()
                .get(h)
                .unwrap()
                .color
                .alpha()
        };
        let text_alpha = |app: &App| app.world().get::<TextColor>(label).unwrap().0.alpha();
        app.update();
        assert_eq!(alpha(&app, &ring), 1.0);

        // S0 focused, S1 out of its view: S1 dims, S0 does not.
        *app.world_mut().resource_mut::<FogView>() = FogView {
            on: true,
            focus: Some(0),
            dimmed_agents: HashSet::from([1]),
            ..default()
        };
        app.update();
        let dim = perceived(OUT_OF_VIEW);
        assert!((alpha(&app, &ring) - dim).abs() < 1e-6);
        assert!((text_alpha(&app) - dim).abs() < 1e-6);
        let bg = app.world().get::<TextBackgroundColor>(label).unwrap().0;
        assert!((bg.alpha() - palette::BUBBLE.alpha() * dim).abs() < 1e-6);
        assert_eq!(alpha(&app, &own), 1.0);

        // Back in view: restored to the undimmed colors.
        app.world_mut()
            .resource_mut::<FogView>()
            .dimmed_agents
            .clear();
        app.update();
        assert_eq!(alpha(&app, &ring), 1.0);
        assert_eq!(text_alpha(&app), 1.0);
    }

    #[test]
    fn a_placed_bubble_names_its_zone_from_the_map() {
        let mut r = Replay::default();
        r.map.zones = vec![crate::replay::Zone {
            id: 0,
            name: "Outpost".into(),
            x: 0.0,
            y: 0.0,
            is_outpost: true,
            terrain: None,
        }];
        let ping = serde_json::json!({"Ping": {"kind": "look", "zone_id": 0, "position": null}});
        assert_eq!(bubble_words(&r, &ping), "look at Station Nansen");
        let note = serde_json::json!({"Note": {"text": "on my way"}});
        assert_eq!(bubble_words(&r, &note), "on my way");
        let role = serde_json::json!({"RoleDeclaration": {"role": "scout"}});
        assert_eq!(bubble_words(&r, &role), adapter::message_text(&role));
    }

    #[test]
    fn bubbles_expire_and_truncate() {
        assert_eq!(
            bubble_text("heading to Ember Flats", 100, 150).as_deref(),
            Some(" \"heading to Ember Flats\" ")
        );
        assert_eq!(bubble_text("hi", 100, 100 + BUBBLE_TICKS), None);
        assert_eq!(bubble_text("hi", 100, 99), None);
        assert_eq!(bubble_text("", 100, 101), None);
        let long = "x".repeat(60);
        assert!(bubble_text(&long, 0, 1).unwrap().contains("..."));
    }
}
