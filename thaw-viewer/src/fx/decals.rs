//! Ground marks under actors: contact shadows, a thin ice selection ring
//! under the selected scientist, and Into-the-Breach
//! style threat telegraphs. They replace the black and white torus rings
//! and the cone pointer the suits carried. Each mark shows only where its
//! actor shows: a hidden suit or animal leaves no shadow, and a telegraph
//! needs both the animal and its target in this view.

use bevy::prelude::*;

use crate::art::iso_world::{IsoAgent, IsoAgentPart, IsoFauna};
use crate::art::presence::Solid;
use crate::focus::Focus;
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::ReplayRes;

use super::FxClock;
use super::atlas;
use super::particles::{Decal, FxBuffer};

/// Telegraphs run from amber #FFB547 while a threat is far to red #E0402A
/// as it lands.
const WARN: LinearRgba = LinearRgba::rgb(1.0, 0.463, 0.071);
const THREAT: LinearRgba = LinearRgba::rgb(1.0, 0.147, 0.102);
/// A telegraph ring's alpha; its fill is a fifth of that in the atlas.
const TELEGRAPH_ALPHA: f32 = 0.55;
/// A telegraph's radius: the threat's footprint, 1.5 su.
const TELEGRAPH_RADIUS: f32 = 1.5 * 18.6;
/// The mark under a stalker that is waiting: the length of its body.
const WAITING_RADIUS: f32 = 20.0;
/// The blob shadow: 0.45 su radius, in a deep cerulean like the snow's own
/// shadow rather than black. The bible's .55 is a screen value; the blob
/// blends in scene-linear light before the tonemapper compresses the bright
/// ground, where .55 darkens it only about 6 L*. At .78 the contact lands
/// about 15 L* below the ground beside it at the follow and seat cameras.
/// The blob's quad is larger than its visible core: the atlas blob is flat
/// to 45 percent of its cell and fades out by 90 percent, so the half-alpha
/// edge sits at 0.45 su.
const SHADOW_RADIUS: f32 = 0.45 * super::readability::SCIENTIST_HEIGHT / 0.675;
const SHADOW_ALPHA: f32 = 0.78;
/// The shadow's alpha at the full-map zoom, where a dark disc under every
/// actor would pull the frame's center down.
const SHADOW_ALPHA_FULL: f32 = 0.5;
const SHADOW_COLOR: LinearRgba = LinearRgba::rgb(0.01, 0.03, 0.06);
/// A hunter this far or farther from its target reads as a distant threat.
const DISTANT_RANGE: f32 = 90.0;
/// A hunter this close to its target reads as an imminent strike.
const IMMINENT_RANGE: f32 = 26.0;

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub(super) fn actor_decals(
    focus: Res<Focus>,
    hide_idle: Option<Res<super::HideIdleRings>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
    agents: Query<(&IsoAgent, &Transform, &Visibility, &Solid), Without<IsoAgentPart>>,
    fauna: Query<(&IsoFauna, &Transform, &Visibility, &Children, &Solid)>,
    models: Query<(
        &crate::art::iso_world::IsoFaunaModel,
        &Visibility,
        &Transform,
    )>,
    mut parts: Query<
        (&IsoAgentPart, &mut Visibility),
        (
            Without<IsoAgent>,
            Without<IsoFauna>,
            Without<crate::art::iso_world::IsoFaunaModel>,
        ),
    >,
) {
    for (part, mut vis) in &mut parts {
        if part.is_ground_ring() || part.is_focus_pointer() {
            *vis = Visibility::Hidden;
        }
    }
    let full = ((clock.pull_back - 1.0) / (super::MAX_PULL_BACK - 1.0)).clamp(0.0, 1.0);
    let shadow_alpha = SHADOW_ALPHA + (SHADOW_ALPHA_FULL - SHADOW_ALPHA) * full;
    for (agent, t, vis, solid) in &agents {
        if *vis == Visibility::Hidden {
            continue;
        }
        let k = agent.index();
        let s = t.scale.x / crate::art::iso_world::SCIENTIST_ROOT_SCALE;
        let at = Vec2::new(t.translation.x, t.translation.z);
        buffer.actors.push(super::particles::Clearance {
            at: t.translation,
            radius: super::particles::ACTOR_CLEARANCE,
            above: f32::MIN,
            keep: super::particles::NEAR_ACTOR_ALPHA,
        });
        buffer.decals.push(Decal::new(
            at,
            SHADOW_RADIUS * s,
            SHADOW_COLOR.with_alpha(shadow_alpha * solid.0),
            atlas::SHADOW,
        ));
        // Only the selected scientist gets a ring, in ice, thin, so the
        // suit's own color never merges with its mark.
        if focus.scientist() == Some(k) && !hide_idle.as_deref().is_some_and(|h| h.0) {
            buffer.decals.push(Decal {
                rotation: clock.t * 0.6,
                glow: 0.3,
                lift: 0.45,
                ..Decal::new(
                    at,
                    7.5 * s,
                    (super::beats::ICE * 1.4).with_alpha(0.9),
                    atlas::SELECT_RING,
                )
            });
        }
    }
    for (_, t, vis, children, solid) in &fauna {
        if *vis == Visibility::Hidden {
            continue;
        }
        let Some((kind, body)) = children.iter().find_map(|child| {
            models
                .get(child)
                .ok()
                .filter(|(_, v, _)| **v != Visibility::Hidden)
                .map(|(model, _, mt)| (model.kind(), mt))
        }) else {
            continue;
        };
        if kind == "leviathan" {
            air_column(&mut buffer, t, body, clock.t);
            continue;
        }
        let radius = if kind == "grazer" { 9.5 } else { 8.0 };
        buffer.decals.push(Decal::new(
            t.translation.xz(),
            radius * t.scale.x,
            SHADOW_COLOR.with_alpha(shadow_alpha * solid.0),
            atlas::SHADOW,
        ));
    }
}

/// The shadow travels with the hull. A rising wing casts a shorter, softer
/// patch. A climbing animal leaves the ground behind before leaving the sky.
fn air_column(buffer: &mut FxBuffer, root: &Transform, body: &Transform, seconds: f32) {
    use super::particles::{Clearance, Particle, hash3};
    use crate::art::iso_world::{LEVIATHAN_HOVER, LEVIATHAN_MODEL_SCALE, LEVIATHAN_UNDERSIDE};

    let rise = (body.translation.y - LEVIATHAN_HOVER).max(0.0);
    let shade = (1.0 - rise / 100.0).max(0.0).powi(2);
    if shade <= 0.0 {
        return;
    }
    let hull = root.translation + body.translation;
    let rotation = root.rotation * body.rotation;
    let size = body.scale.x / LEVIATHAN_MODEL_SCALE;
    let at = |x, z| rotation * Vec3::new(x, 0.0, z) * size;
    for (x, z, radius, alpha) in [
        (0.0, 0.0, 27.0, 0.28),
        (0.0, 23.0, 21.0, 0.23),
        (0.0, -22.0, 16.0, 0.17),
        (-24.0, 5.0, 18.0, 0.20),
        (24.0, 5.0, 18.0, 0.20),
    ] {
        let offset = at(x, z);
        let light = (1.0 + offset.y / LEVIATHAN_HOVER).max(0.6);
        buffer.decals.push(Decal::new(
            (hull + offset).xz(),
            radius * size * (1.0 + rise / 140.0) * light,
            SHADOW_COLOR.with_alpha(alpha * shade / light),
            atlas::SHADOW,
        ));
    }
    // Steam thins under the animal. Shed drops are deliberately local,
    // so they give away nothing about the path of a hidden animal.
    if rise > LEVIATHAN_UNDERSIDE {
        return;
    }
    buffer.actors.push(Clearance {
        at: root.translation,
        radius: super::particles::LEVIATHAN_CLEARANCE,
        above: hull.y - LEVIATHAN_UNDERSIDE,
        keep: super::particles::NEAR_LEVIATHAN_ALPHA,
    });
    let shed = (1.0 - rise / LEVIATHAN_UNDERSIDE).powi(2);
    for i in 0..38 {
        let t = seconds * 0.83 + hash3(i, 44, 7);
        let age = t.fract();
        let random = |k| hash3(i, t.floor() as u32, k);
        let side = if i % 2 == 0 { 1.0 } else { -1.0 };
        let edge = at(side * (6.2 + 3.7 * random(0)), random(1) * 34.0 - 14.0);
        let fall = Vec3::new(-1.9 * age, -7.0 - 51.0 * age * age, age);
        let alpha = shed * (age * 10.0).min(1.0) * ((1.0 - age) * 4.0).min(1.0);
        let drop = if i % 6 == 0 {
            Particle::new(
                hull + edge + fall,
                0.68 + random(2) * 0.6,
                LinearRgba::rgb(0.11, 0.065, 0.04).with_alpha(alpha * 0.7),
                atlas::chip(i),
            )
        } else {
            Particle::new(
                hull + edge + fall,
                0.38 + random(2) * 0.45,
                LinearRgba::rgb(0.78, 1.08, 1.25).with_alpha(alpha * 0.62),
                atlas::STREAK,
            )
            .stretched(Vec3::NEG_Y, 0.58 + age * 2.1)
        };
        buffer.particles.push(drop.clear_of_actors());
    }
}

/// Ground telegraphs: an amber-to-red ring around a hunting animal, and a
/// strike mark under the scientist it is about to hit.
/// The scientist a hunting animal is after, when this view can see it (the
/// same rule as the stalker's pose in `update_world`).
fn visible_target(
    frame: &crate::replay::Frame,
    f: &crate::replay::FaunaFrame,
    fog: &FogView,
) -> Option<(usize, Vec2)> {
    f.target
        .map(|id| id as usize)
        .filter(|id| !(fog.on && fog.dimmed_agents.contains(id)))
        .and_then(|id| frame.agents.get(id).map(|a| (id, a)))
        .and_then(|(id, a)| Some((id, Vec2::new(a.x?, a.y?))))
}

/// Whether an animal is a threat this view should mark: a leviathan that is
/// not leaving, or a hunting, attacking or alert animal, never one this view
/// cannot see.
pub fn is_threat(f: &crate::replay::FaunaFrame, fog: &FogView) -> bool {
    !fog.fauna_hidden(f.id)
        && if f.kind == "leviathan" {
            f.state != "retreating"
        } else {
            matches!(f.state.as_str(), "hunting" | "attacking" | "alert")
        }
}

/// How close a threat is to landing, 0 to 1: 1 while attacking, rising as a
/// hunter closes on a visible target; a leviathan sits halfway.
pub fn danger(frame: &crate::replay::Frame, f: &crate::replay::FaunaFrame, fog: &FogView) -> f32 {
    if f.kind == "leviathan" {
        return 0.5;
    }
    if f.state == "attacking" {
        return 1.0;
    }
    let at = Vec2::new(f.x, f.y);
    visible_target(frame, f, fog).map_or(0.0, |(_, t)| {
        1.0 - ((at.distance(t) - IMMINENT_RANGE) / (DISTANT_RANGE - IMMINENT_RANGE)).clamp(0.0, 1.0)
    })
}

/// A threat's color at `danger`, amber #FFB547 to red #E0402A, as an sRGB
/// color for UI and 2D marks.
pub fn threat_color(danger: f32) -> Color {
    Color::srgb_u8(0xFF, 0xB5, 0x47).mix(&Color::srgb_u8(0xE0, 0x40, 0x2A), danger.clamp(0.0, 1.0))
}

pub(super) fn threat_telegraphs(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    clock: Res<FxClock>,
    seat: Option<Res<crate::seat::model::SeatFrames>>,
    mut buffer: ResMut<FxBuffer>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    for f in &frame.fauna {
        if fog.fauna_hidden(f.id) {
            continue;
        }
        let mut at = Vec2::new(f.x, f.y);
        if !fog.on || seat.is_some() {
            at += crate::art::fauna_lanes::step(&replay, &fog, f.id, pb.tick);
        }
        let menacing = matches!(f.state.as_str(), "hunting" | "attacking" | "alert");
        if f.kind == "leviathan" {
            if f.state != "retreating" {
                let pulse = 0.5 + 0.5 * (clock.t * 2.2 + f.id as f32).sin();
                buffer.decals.push(Decal {
                    rotation: clock.t * 0.08,
                    ..Decal::new(
                        at,
                        TELEGRAPH_RADIUS,
                        WARN.mix(&THREAT, 0.5)
                            .with_alpha(TELEGRAPH_ALPHA * (0.8 + 0.2 * pulse)),
                        atlas::THREAT_ZONE,
                    )
                });
            }
            continue;
        }
        let build = seat
            .as_ref()
            .map_or(0.0, |_| crate::art::threat::build(&replay, f.id, pb.tick));
        if !menacing {
            // A stalker waiting on someone who stands still. Its mark comes
            // up with its crouch, and steadies the pulse until it charges.
            if build > 0.0 {
                let grow = clock.pull_back.max(1.0);
                let shown = ((build - 0.15) / 0.35).clamp(0.0, 1.0);
                buffer.decals.push(Decal {
                    rotation: clock.t * 0.4,
                    hollow: true,
                    ..Decal::new(
                        at,
                        WAITING_RADIUS * grow,
                        WARN.mix(&THREAT, ((build - 0.4) / 0.45).clamp(0.0, 1.0))
                            .with_alpha((TELEGRAPH_ALPHA * grow).min(0.85) * shown),
                        atlas::THREAT_ZONE,
                    )
                });
            }
            continue;
        }
        let target = visible_target(frame, f, &fog);
        let pulse = 0.5 + 0.5 * (clock.t * 5.0 + f.id as f32).sin();
        // A charge starts no calmer than the crouch it came from.
        let danger = danger(frame, f, &fog).max(build);
        buffer.decals.push(Decal {
            rotation: clock.t * 0.4,
            hollow: true,
            ..Decal::new(
                at,
                14.0,
                WARN.mix(&THREAT, danger)
                    .with_alpha(TELEGRAPH_ALPHA * (0.8 + 0.2 * pulse)),
                atlas::THREAT_ZONE,
            )
        });
        let Some((k, target_at)) = target else {
            continue;
        };
        let render = crate::agents::visual_position(&replay, &fog, k, pb.tick, target_at);
        let imminent = f.state == "attacking" || at.distance(target_at) < IMMINENT_RANGE;
        if imminent {
            let fast = 0.5 + 0.5 * (clock.t * 11.0).sin();
            buffer.decals.push(Decal {
                rotation: -clock.t * 1.2,
                glow: 0.5,
                lift: 0.55,
                ..Decal::new(
                    render,
                    9.0 + 1.5 * fast,
                    (THREAT * 1.6).with_alpha(0.55 + 0.3 * fast),
                    atlas::STRIKE_MARK,
                )
            });
        }
    }
}

/// How long a move marker takes to pulse in, in seconds.
const MOVE_IN: f32 = 0.25;

/// When scientist `k`'s current move to `target` began: the first frame of
/// the run of frames that show it, looking back at most `limit` frames.
fn move_start(replay: &ReplayRes, k: usize, target: &str, at: usize, limit: usize) -> u64 {
    let frames = &replay.frames[..=at];
    let mut start = frames[at].tick;
    for frame in frames.iter().rev().take(limit) {
        let same = frame.agents.get(k).is_some_and(|a| {
            crate::art::actors::verb(&a.action) == "move" && a.target.as_deref() == Some(target)
        });
        if !same {
            break;
        }
        start = frame.tick;
    }
    start
}

/// A move command marks its destination with one ice ring that pulses in,
/// holds while the scientist travels, and fades as it arrives. Only a
/// scientist this view can see shows where it is going.
pub(super) fn move_markers(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<crate::seat::SeatRes>>,
    seat_frames: Option<Res<crate::seat::model::SeatFrames>>,
    hide_idle: Option<Res<super::HideIdleRings>>,
    mut buffer: ResMut<FxBuffer>,
) {
    if replay.frames.is_empty() || hide_idle.is_some_and(|h| h.0) {
        return;
    }
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let at = replay.sample(pb.tick).a;
    let frame = &replay.frames[at];
    // The move's own recorded target, where an open replay has it; a seat
    // and a focused view fall back to the named zone's center.
    let view = crate::worldstate::View::new(&replay, seat_frames.as_deref(), &fog);
    let extras = view.open(pb.tick);
    for (k, agent) in frame.agents.iter().enumerate() {
        if crate::art::actors::verb(&agent.action) != "move" {
            continue;
        }
        let Some(target) = agent.target.as_deref() else {
            continue;
        };
        let recorded = extras
            .and_then(|e| e.agents.get(k))
            .and_then(|extra| extra.target);
        let zone = target
            .strip_prefix("zone ")
            .and_then(|id| id.parse::<u32>().ok())
            .and_then(|id| replay.map.zones.iter().find(|z| z.id == id))
            .map(|zone| Vec2::new(zone.x, zone.y));
        let Some(dest) = recorded.or(zone) else {
            continue;
        };
        let here = replay.agent_position(k, pb.tick);
        if !crate::art::iso_effects::agent_visible(k, seat, &fog, here) {
            continue;
        }
        let since = (pb.tick - move_start(&replay, k, target, at, 400) as f32)
            / super::tick_rate(&replay.episode);
        let appear = (since / MOVE_IN).clamp(0.0, 1.0);
        // Fade out over the last stretch of the approach.
        let left = here.map_or(0.0, |p| p.distance(dest));
        let fade = (left / 30.0).clamp(0.3, 1.0);
        let pulse = 1.0 + 0.25 * (1.0 - appear) * (appear * std::f32::consts::PI).sin();
        buffer.decals.push(Decal {
            glow: 0.4,
            lift: 0.45,
            ..Decal::new(
                dest,
                9.0 * pulse,
                (super::beats::ICE * 1.5).with_alpha(0.8 * appear * fade),
                atlas::SHOCK_RING,
            )
        });
    }
}

/// The flat art theme's hunt lines, repel beams, effect sprites and
/// steam and mist puffs draw in the 2D overlay camera. Over the mesh world
/// they read as thin colored lines (the art bible bans line cues) and flat
/// translucent squares, and the beats, telegraphs and particles show the
/// same events, so they stay hidden here.
#[allow(clippy::type_complexity)]
pub(super) fn hide_flat_cues(
    mut cues: Query<
        &mut Visibility,
        Or<(
            With<crate::art::beasts::HuntLine>,
            With<crate::art::beasts::RepelBeam>,
            With<crate::art::beasts::EffectSlot>,
            With<crate::art::weather::Puff>,
        )>,
    >,
) {
    for mut vis in &mut cues {
        if *vis != Visibility::Hidden {
            *vis = Visibility::Hidden;
        }
    }
}
