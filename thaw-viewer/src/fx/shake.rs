//! Camera shake and a screen flash for big events: a quake, a flood, a subsystem
//! failure, a 10-point loss of station integrity, a strike on a scientist. Both decay over well under a second of
//! the presentation clock and are functions of the replay tick, so a pause
//! holds them and a seek lands on the same offset. Strength comes from
//! `FxSettings` (0 turns each off; stills default to off, clips to on).
//!
//! An event shakes the view only when this view saw it: a disaster needs
//! one of its zones in view, a failure the station known, and a strike its
//! scientist visible (and, as for every strike cue, no focused fog view).

use bevy::prelude::*;

use crate::camera::{CameraRig, IsoCamera};
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::seat::SeatRes;

use super::{FxClock, FxSettings, tick_rate};

/// How long a shake lasts, in seconds of the presentation clock.
const SHAKE_SECONDS: f32 = 0.25;
/// Peak shake at strength 1, in screen pixels (about 0.08 su at the follow
/// camera).
const SHAKE_PIXELS: f32 = 6.0;
/// The first-person eye's jitter, world units per shake pixel (a peak of
/// about 0.1 su, a centimeter of helmet).
const EGO_SHAKE_PER_PIXEL: f32 = 0.018;

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Jolt {
    pub tick: u64,
    pub strength: f32,
    pub color: LinearRgba,
}

/// The jolt in force this frame, found by `trigger` and applied by `apply`.
#[derive(Resource, Default)]
pub struct ShakeState {
    pub jolt: Option<Jolt>,
    /// Seconds since the jolt.
    pub since: f32,
}

#[derive(Component)]
pub(super) struct Flash;

pub(super) fn spawn_flash(mut commands: Commands) {
    commands.spawn((
        DespawnOnExit(crate::live::ViewState::Ready),
        Flash,
        Node {
            position_type: PositionType::Absolute,
            left: Val::Px(0.0),
            top: Val::Px(0.0),
            width: Val::Percent(100.0),
            height: Val::Percent(100.0),
            ..default()
        },
        BackgroundColor(Color::NONE),
        // Under the HUD panels, over the world.
        GlobalZIndex(-5),
        Visibility::Hidden,
    ));
}

fn zone_seen(fog: &FogView, zone: u32) -> bool {
    !fog.on || fog.zones.get(&zone) == Some(&FogState::InView)
}

fn disaster_jolt(event: &crate::replay::EventFrame, fog: &FogView, at: u64) -> Option<Jolt> {
    if event.kind.as_deref() != Some("disaster")
        || !event.zones.iter().any(|&zone| zone_seen(fog, zone))
    {
        return None;
    }
    let quake = event.effect.as_deref() == Some("structure_damage")
        || (event.effect.is_none() && event.text.contains("structure_damage"));
    let flood = event
        .effect
        .as_deref()
        .is_some_and(|e| e.starts_with("flood"))
        || (event.effect.is_none() && event.text.to_ascii_lowercase().contains("flood"));
    if !quake && !flood {
        return None;
    }
    Some(Jolt {
        tick: at,
        strength: 1.0,
        color: if quake {
            LinearRgba::rgb(0.65, 0.52, 0.35)
        } else {
            LinearRgba::rgb(0.55, 0.85, 1.0)
        },
    })
}

/// Find the latest big event this view saw within the shake window.
pub(super) fn trigger(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<SeatRes>>,
    history: Res<crate::art::beasts::FaunaHistory>,
    mut state: ResMut<ShakeState>,
) {
    let tick = pb.tick.max(0.0) as u64;
    let rate = tick_rate(&replay.episode);
    let window = (SHAKE_SECONDS * rate) as u64;
    let mut best: Option<Jolt> = None;
    let mut consider = |jolt: Jolt| {
        if jolt.tick <= tick && tick - jolt.tick < window && best.is_none_or(|b| jolt.tick > b.tick)
        {
            best = Some(jolt);
        }
    };
    if !replay.frames.is_empty() {
        let s = replay.sample(pb.tick);
        let outpost = replay.map.zones.iter().find(|z| z.is_outpost).map(|z| z.id);
        for frame in replay.frames[..=s.a].iter().rev() {
            if frame.tick + window < tick {
                break;
            }
            for event in &frame.events {
                let at = event.tick.unwrap_or(frame.tick);
                match event.kind.as_deref() {
                    Some("disaster") => {
                        if let Some(jolt) = disaster_jolt(event, &fog, at) {
                            consider(jolt);
                        }
                    }
                    Some("subsystem_failed")
                        if outpost.is_none_or(|z| {
                            !fog.on || fog.zones.get(&z) != Some(&FogState::Never)
                        }) =>
                    {
                        consider(Jolt {
                            tick: at,
                            strength: 0.8,
                            color: LinearRgba::rgb(1.0, 0.25, 0.1),
                        });
                    }
                    _ => {}
                }
            }
        }
        // A 10-point loss of station integrity, while the station is known
        // to this view: the biggest hits otherwise read only in the HUD.
        let station_known =
            outpost.is_none_or(|z| !fog.on || fog.zones.get(&z) != Some(&FogState::Never));
        if station_known && let Some(at) = station_jolt(&replay, s.a) {
            consider(Jolt {
                tick: at,
                strength: 0.8,
                color: LinearRgba::rgb(1.0, 0.25, 0.1),
            });
        }
    }
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    if !(fog.on && fog.focus.is_some()) {
        for strike in history.strikes.iter().rev() {
            if strike.tick + window < tick {
                break;
            }
            let visible = replay
                .agent_position(strike.agent, pb.tick)
                .is_some_and(|p| {
                    crate::art::iso_effects::agent_visible(strike.agent, seat, &fog, Some(p))
                });
            if visible {
                consider(Jolt {
                    tick: strike.tick,
                    strength: 0.55,
                    color: LinearRgba::rgb(1.0, 0.1, 0.05),
                });
            }
        }
    }
    state.since = best.map_or(0.0, |j| (pb.tick - j.tick as f32) / rate);
    state.jolt = best;
}

/// The shake offset in pixels `since` seconds after a jolt of `strength`.
/// The shortest time between two station-damage shakes, in seconds, so a
/// station losing integrity steadily jolts now and then, not constantly.
const STATION_REARM: f32 = 1.0;

/// The tick of the latest station-damage shake at or before frame `a`:
/// each drop across a 10-point mark of integrity, at least
/// `STATION_REARM` after the one before it. Scans the recorded history
/// from the start, so the answer at a frame never depends on playback.
fn station_jolt(replay: &ReplayRes, a: usize) -> Option<u64> {
    let rate = tick_rate(&replay.episode);
    let mut last: Option<u64> = None;
    for pair in replay.frames[..=a].windows(2) {
        let (Some(b), Some(c)) = (pair[0].base_health, pair[1].base_health) else {
            continue;
        };
        let at = pair[1].tick;
        if (c / 10.0).floor() < (b / 10.0).floor()
            && last.is_none_or(|l| (at - l) as f32 >= STATION_REARM * rate)
        {
            last = Some(at);
        }
    }
    last
}

pub fn offset(strength: f32, seed: u64, since: f32) -> Vec2 {
    if !(0.0..SHAKE_SECONDS).contains(&since) {
        return Vec2::ZERO;
    }
    // An exponential decay, cut to zero by the end of the window.
    let decay = (-since / 0.07).exp() * (1.0 - since / SHAKE_SECONDS);
    let s = seed as f32 * 0.37;
    // One 12 Hz swing on each axis, a quarter turn apart, so the view
    // jolts and settles rather than rattling; faster than that a 30 fps
    // clip cannot show it.
    let w = std::f32::consts::TAU * 12.0 * since;
    let x = (w + s).sin();
    let y = (w * 0.9 + s * 1.7).cos();
    Vec2::new(x, y) * SHAKE_PIXELS * strength * decay
}

pub(super) fn apply(
    settings: Res<FxSettings>,
    state: Res<ShakeState>,
    clock: Res<FxClock>,
    rig: Res<CameraRig>,
    mut camera: Query<&mut Transform, With<IsoCamera>>,
    mut flash: Query<(&mut BackgroundColor, &mut Visibility), With<Flash>>,
) {
    let Some(jolt) = state.jolt.filter(|_| !clock.fast) else {
        for (_, mut vis) in &mut flash {
            *vis = Visibility::Hidden;
        }
        return;
    };
    if settings.shake > 0.0
        && let Ok(mut t) = camera.single_mut()
    {
        let px = offset(jolt.strength * settings.shake, jolt.tick, state.since);
        let right = t.right().as_vec3();
        let up = t.up().as_vec3();
        // In first person the jolt is a small jitter of the eye, in world
        // units, not a pan of the orthographic frame.
        let per_px = if rig.mode.is_ego() {
            EGO_SHAKE_PER_PIXEL
        } else {
            rig.scale
        };
        t.translation += (right * px.x + up * px.y) * per_px;
    }
    for (mut color, mut vis) in &mut flash {
        let a = settings.flash * jolt.strength * 0.14 * (1.0 - state.since / 0.25).max(0.0).powi(2);
        if a <= 0.001 {
            *vis = Visibility::Hidden;
            continue;
        }
        *vis = Visibility::Inherited;
        color.0 = Color::from(jolt.color.with_alpha(a));
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn quake_needs_observed_zones_and_keeps_original_event_time() {
        let mut event = crate::replay::EventFrame {
            kind: Some("disaster".into()),
            effect: Some("structure_damage".into()),
            zones: vec![1],
            ..default()
        };
        let mut fog = FogView {
            on: true,
            ..default()
        };
        assert!(disaster_jolt(&event, &fog, 6).is_none());
        fog.zones.insert(1, FogState::Remembered);
        assert!(disaster_jolt(&event, &fog, 6).is_none());
        fog.zones.insert(1, FogState::InView);
        assert_eq!(disaster_jolt(&event, &fog, 6).unwrap().tick, 6);
        event.effect = Some("pollution_cleanup".into());
        assert!(disaster_jolt(&event, &fog, 6).is_none());
    }

    #[test]
    fn the_shake_decays_to_rest() {
        assert_eq!(offset(1.0, 7, -0.1), Vec2::ZERO);
        assert_eq!(offset(1.0, 7, SHAKE_SECONDS), Vec2::ZERO);
        let peak = |from: f32, to: f32| {
            (0..50)
                .map(|i| offset(1.0, 7, from + (to - from) * i as f32 / 50.0).length())
                .fold(0.0, f32::max)
        };
        assert!(peak(0.0, 0.1) > 2.0, "a jolt of a few pixels");
        assert!(peak(0.15, 0.25) < peak(0.0, 0.1) * 0.3, "then it settles");
        assert_eq!(offset(0.0, 7, 0.05), Vec2::ZERO);
        // The same inputs give the same offset.
        assert_eq!(offset(1.0, 7, 0.2), offset(1.0, 7, 0.2));
    }
}
