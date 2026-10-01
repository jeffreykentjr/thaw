//! The thaw front in the HUD (art_design.md section 1.3), art theme only:
//! the thaw line gains the drain multiplier (`1 + 0.5 x thaw`, p2_design.md
//! section 9) and, for spectators, the tick the front is expected to unlock
//! the next thaw-gated node. The estimate is spectator truth, derived from
//! the thaw scalar's trend over the last 600 ticks.

use bevy::prelude::*;

use crate::replay::Replay;

use super::ground::{start_level, thaw_gain, thaw_scalar};

/// Ticks over which the thaw scalar's rate is measured.
const TREND_TICKS: f32 = 600.0;

/// The next gated node's unlock tick and its zone name, when the front is
/// moving and some node still waits for it.
pub fn next_unlock(replay: &Replay, tick: f32) -> Option<(u64, String)> {
    let centers = &replay.episode.thaw_centers;
    let s_now = thaw_scalar(replay, tick)?;
    // S grows by thaw_rate + acceleration x tick each tick, so its trend is
    // a parabola: fit its slope and curvature over two windows.
    let first = replay.first_tick();
    let window = TREND_TICKS.min((tick - first) / 2.0);
    if window < 60.0 {
        return None;
    }
    let s_mid = thaw_scalar(replay, tick - window)?;
    let s_old = thaw_scalar(replay, tick - 2.0 * window)?;
    let slope_new = (s_now - s_mid) / window;
    let slope_old = (s_mid - s_old) / window;
    let accel = ((slope_new - slope_old) / window).max(0.0);
    let rate = slope_new + accel * window / 2.0;
    if rate <= 0.0 {
        return None;
    }
    // Ticks until S has grown by `ds`: the root of rate t + accel t^2 / 2.
    let ticks_until = |ds: f32| -> f32 {
        if ds <= 0.0 {
            0.0
        } else if accel <= 0.0 {
            ds / rate
        } else {
            ((rate * rate + 2.0 * accel * ds).sqrt() - rate) / accel
        }
    };
    let frame = replay.try_frame(tick)?;
    let nodes = frame.nodes.as_ref();
    replay
        .map
        .resources
        .iter()
        .filter(|n| n.requires_thaw_level > 0.0)
        .filter(|n| {
            !nodes
                .and_then(|ns| ns.iter().find(|f| f.id == n.id))
                .is_some_and(|f| f.acc)
        })
        .filter_map(|n| {
            let z = replay.map.zones.iter().find(|z| z.id == n.zone_id)?;
            let g = thaw_gain(Vec2::new(z.x, z.y), centers);
            if g <= 0.0 {
                return None;
            }
            // level = init + g * S reaches the requirement at this S.
            let s_needed = (n.requires_thaw_level - start_level(replay, z.id)) / g;
            let eta = tick + ticks_until(s_needed - s_now);
            Some((eta.round() as u64, z.name.clone()))
        })
        .min_by_key(|(eta, _)| *eta)
}

/// The HUD thaw lines: "thaw 34%  drain x1.17" and, when a node waits
/// for the front, "Zone 5 unlocks ~t11112".
pub fn hud_line(replay: &Replay, tick: f32, thaw: f32) -> String {
    let mut line = format!("thaw {:.0}%  drain x{:.2}", thaw * 100.0, 1.0 + 0.5 * thaw);
    if let Some((eta, zone)) = next_unlock(replay, tick) {
        line.push_str(&format!("\n{zone} unlocks ~t{eta}"));
    }
    line
}
