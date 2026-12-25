//! World state as weather and ground marks: storms over a zone or a route,
//! and pollution's source, spread and cleanup.
//!
//! Every emitter reads state through `worldstate::View`, which answers only
//! for zones this view has in sight (and, in a human seat, only from the
//! seat's own observation), and every particle is a function of the replay
//! clock and a hash of stable ids.
//!
//! A storm is three things that move together: a cool ground shadow under
//! the cell, a thin veil of haze, and blown snow driven along the map's one
//! wind. The snow is flecks and short streaks that come in gusts, never a
//! ruled field of lines. Spindrift rolls along the cell's rim, so its edge
//! reads from outside. A slowed route gets gusts of the same snow and the
//! spindrift along its length, without the shadow.
//!
//! Pollution is dark sludge on the ground with a crust of sulfur crystals,
//! grown outward from where it comes from. A zone that makes it has a
//! black pool at its vent and a soot seep above it, a heavy plume while the
//! level climbs; a zone it spreads into is stained thinly from that side
//! with low wisps while it creeps. Pollution that decays by itself simply
//! thins. Only a cleanup event draws the cleanup beat: one pale ring sweeps
//! the zone once, the stain it passes lifts off as glints, and it is over.

use bevy::prelude::*;

use crate::art::iso_effects::node_contact;
use crate::art::iso_surface::visible_ground_height;
use crate::art::regions::Region;
use crate::camera::{CameraRig, IsoCamera};
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::seat::SeatFrames;
use crate::worldstate::View;

use super::ambient::{WIND, in_view, known_regions};
use super::atlas;
use super::particles::{Decal, FxBuffer, Particle, hash, hash3, stream};
use super::{FxClock, tick_rate};

/// Blown snow thick enough to hide the ground: lit snow's cool white,
/// lifted for the tonemapper.
const HAZE: LinearRgba = LinearRgba::rgb(0.80 * 1.3, 0.88 * 1.3, 0.95 * 1.3);
/// The storm's ground shadow: snow shadow (#3C6A8B), so the cell is blue
/// shade and never grey murk.
const STORM_SHADE: LinearRgba = LinearRgba::rgb(0.045, 0.145, 0.26);
/// Driven snow.
const STREAK: LinearRgba = LinearRgba::rgb(1.25, 1.3, 1.35);
/// Pollution: black sludge, a crust of sulfur crystals and dark soot.
const STAIN: LinearRgba = LinearRgba::rgb(0.016, 0.012, 0.011);
/// Sulfur crystal: a clear warm yellow, kept to small shaded chips so it
/// never reads as an olive wash.
const SULFUR: LinearRgba = LinearRgba::rgb(0.95, 0.66, 0.06);
/// The crust around a pool of sludge: sulfur dulled toward ochre.
const CRUST_RIM: LinearRgba = LinearRgba::rgb(0.72, 0.46, 0.03);
const SOOT: LinearRgba = LinearRgba::rgb(0.035, 0.030, 0.026);
/// Smog over stained ground: soot thinned toward warm grey.
const SMOG: LinearRgba = LinearRgba::rgb(0.11, 0.095, 0.075);
/// Smog puffs over a fully polluted zone.
const SMOG_PUFFS: u32 = 18;
/// Clean water and ice, for the cleanup sweep.
const CLEAN: LinearRgba = LinearRgba::rgb(0.56 * 1.4, 0.89 * 1.4, 1.4);

/// Storm speed along the wind, world units a second.
const STORM_SPEED: f32 = 110.0;
/// Streaks, haze and rim puffs together stay under the 256 a cell may emit.
const STORM_STREAKS: u32 = 150;
const STORM_HAZE: u32 = 46;
const STORM_RIM: u32 = 56;
/// A storm cell reaches this far past its zone's region.
const STORM_REACH: f32 = 1.2;
/// Shade blobs under a cell.
const STORM_SHADES: u32 = 7;

/// Snow falling in front of the eye, in first person on a slowed trail.
struct Fall {
    flakes: u32,
    /// Half the side of the box it falls in, the box's height, and how far
    /// ahead of the eye its middle stands.
    reach: f32,
    height: f32,
    ahead: f32,
    /// The smallest flake, and how much bigger the biggest is.
    size: (f32, f32),
}

/// A few flakes close by, and a curtain of small ones behind them.
const FALLS: [Fall; 2] = [
    Fall {
        flakes: 238,
        reach: 38.0,
        height: 40.0,
        ahead: 30.0,
        size: (0.26, 0.26),
    },
    Fall {
        flakes: 256,
        reach: 58.0,
        height: 56.0,
        ahead: 72.0,
        size: (0.42, 0.3),
    },
];
/// Broad soft puffs that close in the distance.
const FALL_HAZE: u32 = 18;
/// A flake against bright snow: the blue of snow in open shade. White ones
/// show against rock, trail and sky.
const FLAKE_SHADE: LinearRgba = LinearRgba::rgb(0.40, 0.66, 0.90);
const FLAKE_LIT: LinearRgba = LinearRgba::rgb(1.15, 1.5, 1.75);
/// How far off the trail the fall thins, and where it is gone.
const FALL_NEAR: f32 = 16.0;
const FALL_FAR: f32 = 40.0;

/// Spores of a surge, the sulfur of the open pods that throw them
/// (`art::surge`). Neither the teal of standing water nor a vent's orange.
const SPORE: LinearRgba = LinearRgba::rgb(1.70, 1.35, 0.18);
const BREATH: LinearRgba = LinearRgba::rgb(0.62, 0.55, 0.16);
/// The ground under a surge: dark and bruised.
const BRUISE: LinearRgba = LinearRgba::rgb(0.050, 0.010, 0.022);
const SURGE_STAINS: u32 = 170;
/// Low mist over a surging zone.
const SURGE_MIST: u32 = 30;
/// Motes a second from each open pod, and how long one lasts.
const MOTE_RATE: f32 = 6.0;
const MOTE_LIFE: f32 = 3.2;
/// Seconds between breaths. Each travels from the middle to the rim.
const BREATH_PERIOD: f32 = 5.0;

fn wind_dir() -> Vec2 {
    WIND.normalize()
}

fn fade(lo: f32, hi: f32, v: f32) -> f32 {
    let t = ((v - lo) / (hi - lo)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// A point that crosses the square of half side `half` along `dir` at
/// `speed`, wrapping, from a hashed start: the same point for the same `t`.
fn blown(seed: u32, i: u32, half: f32, dir: Vec2, speed: f32, t: f32) -> Vec2 {
    let start = Vec2::new(hash3(seed, i, 1), hash3(seed, i, 2)) * 2.0 * half;
    let jitter = 0.75 + 0.5 * hash3(seed, i, 3);
    (start + dir * speed * jitter * t).rem_euclid(Vec2::splat(2.0 * half)) - Vec2::splat(half)
}

/// How hard the wind is blowing at `p`: gust fronts that travel with the
/// wind, so blown snow comes in bands with thin air between them.
fn gust(p: Vec2, dir: Vec2, t: f32) -> f32 {
    let across = Vec2::new(-dir.y, dir.x);
    let front = p.dot(dir) * 0.05 - t * 1.5 + 1.7 * (p.dot(across) * 0.035 + t * 0.2).sin();
    0.25 + 0.75 * fade(-0.2, 0.7, front.sin())
}

/// One piece of blown snow at `at`: two in three are small flecks, the
/// rest short streaks, each a little off the wind so no two lie parallel.
fn blown_snow(
    buffer: &mut FxBuffer,
    seed: u32,
    i: u32,
    at: Vec3,
    dir: Vec2,
    alpha: f32,
    grow: f32,
) {
    if alpha <= 0.01 {
        return;
    }
    // Every piece runs with the one wind and falls at the same slant, so
    // the direction reads at a glance; lengths and weights vary instead.
    let veer = (hash3(seed, i, 21) - 0.5) * 0.16;
    let heading = Vec2::from_angle(veer).rotate(dir);
    let blow = Vec3::new(heading.x, -0.3 - 0.06 * hash3(seed, i, 22), heading.y).normalize();
    let fleck = hash3(seed, i, 23) < 0.45;
    let (size, stretch, alpha) = if fleck {
        (
            1.4 + 1.0 * hash3(seed, i, 24),
            2.0 + 1.6 * hash3(seed, i, 25),
            alpha,
        )
    } else {
        // Short dashes of very different lengths: a long ruled line reads
        // as a speed line, not as snow.
        (
            0.9 + 0.8 * hash3(seed, i, 24),
            3.0 + 7.0 * hash3(seed, i, 25).powi(2),
            alpha,
        )
    };
    buffer.particles.push(
        Particle::new(
            at,
            size * grow,
            STREAK.with_alpha(alpha * (0.6 + 0.4 * hash3(seed, i, 26))),
            if fleck {
                atlas::dust(0.3)
            } else {
                atlas::STREAK
            },
        )
        .stretched(blow, stretch * grow.sqrt()),
    );
}

/// Storm cells over zones under weather, and blown snow along slowed
/// routes.
#[allow(clippy::too_many_arguments)]
pub(super) fn storms(
    rig: Option<Res<CameraRig>>,
    camera: Query<&Transform, With<IsoCamera>>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<SeatFrames>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
) {
    let view = View::new(&replay, seat_frames.as_deref(), &fog);
    let known = known_regions(&replay, &fog);
    let grow = clock.pull_back.max(1.0);
    for region in &known {
        let strength = view.weather_strength(region.zone, pb.tick);
        if strength <= 0.01 {
            continue;
        }
        storm_cell(&mut buffer, region, strength, &clock, grow, &known, &replay);
    }
    for route in &replay.map.routes {
        let Some(id) = route.id else {
            continue;
        };
        let (a, b) = (Vec2::from(route.a), Vec2::from(route.b));
        let end_in_view = |p: Vec2| {
            replay
                .map
                .zones
                .iter()
                .find(|z| Vec2::new(z.x, z.y).distance(p) < 1.0)
                .is_none_or(|z| in_view(&fog, z.id))
        };
        let seen = end_in_view(a) || end_in_view(b);
        let strength = view.route_slow_strength(id, seen, pb.tick);
        if strength <= 0.01 {
            continue;
        }
        route_storm(
            &mut buffer,
            id,
            a,
            b,
            strength,
            &clock,
            grow,
            &known,
            &replay,
        );
        if rig.as_ref().is_some_and(|rig| rig.mode.is_ego())
            && let Ok(camera) = camera.single()
        {
            let eye = camera.translation.xz();
            let strength = strength * on_trail(a, b, eye);
            if strength > 0.01 {
                let ground = visible_ground_height(eye, &known, &replay);
                trail_fall(
                    &mut buffer,
                    id,
                    Vec3::new(eye.x, ground, eye.y),
                    camera.forward().xz().normalize_or_zero(),
                    strength,
                    clock.t,
                );
            }
        }
    }
}

/// How far into the trail from `a` to `b` a point is: 1 out on it, 0 at the
/// sites it joins and well off to the side.
fn on_trail(a: Vec2, b: Vec2, p: Vec2) -> f32 {
    let run = b - a;
    let s = (p - a).dot(run) / run.length_squared().max(1.0);
    let off = p.distance(a.lerp(b, s.clamp(0.0, 1.0)));
    fade(0.02, 0.14, s) * fade(0.98, 0.86, s) * fade(FALL_FAR, FALL_NEAR, off)
}

/// Snow driven past the eye of a scientist caught on a slowed trail. The
/// flakes hang in the world and wrap at the edge of a box ahead of the eye,
/// so walking and turning pass through them.
fn trail_fall(buffer: &mut FxBuffer, id: u32, foot: Vec3, look: Vec2, strength: f32, t: f32) {
    let seed = id.wrapping_mul(0x1b87_3593) ^ 0x00fa_11ed;
    let dir = wind_dir();
    for (n, fall) in FALLS.iter().enumerate() {
        let seed = seed.wrapping_add(n as u32 * 7919);
        let middle = foot.xz() + look * fall.ahead;
        for i in 0..fall.flakes {
            let speed = 26.0 + 16.0 * hash3(seed, i, 1);
            let drop = 15.0 + 9.0 * hash3(seed, i, 2);
            let sway = Vec2::from_angle(hash3(seed, i, 3) * std::f32::consts::TAU)
                * 1.5
                * (t * (0.8 + hash3(seed, i, 4)) + i as f32).sin();
            let start = Vec2::new(hash3(seed, i, 5), hash3(seed, i, 6)) * 2.0 * fall.reach;
            let local = (start + dir * speed * t + sway - middle)
                .rem_euclid(Vec2::splat(2.0 * fall.reach))
                - Vec2::splat(fall.reach);
            let at = middle + local;
            // None against the lens, and none popping in at the rim.
            let alpha = strength
                * fade(8.0, 20.0, at.distance(foot.xz()))
                * fade(fall.reach, fall.reach * 0.8, local.length())
                * (0.8 + 0.2 * hash3(seed, i, 7));
            if alpha <= 0.01 {
                continue;
            }
            let y =
                fall.height - (hash3(seed, i, 8) * fall.height + t * drop).rem_euclid(fall.height);
            let size = fall.size.0 + fall.size.1 * hash3(seed, i, 9).powi(2);
            let color = if hash3(seed, i, 11) < 0.3 {
                FLAKE_SHADE
            } else {
                FLAKE_LIT
            };
            buffer.particles.push(
                Particle::new(
                    Vec3::new(at.x, foot.y + y, at.y),
                    size,
                    color.with_alpha(alpha),
                    atlas::smoke(0.0),
                )
                .stretched(
                    Vec3::new(dir.x * speed, -drop, dir.y * speed).normalize(),
                    size * (1.0 + 0.3 * hash3(seed, i, 10)),
                ),
            );
        }
    }
    for i in 0..FALL_HAZE {
        let angle = (i as f32 + hash3(seed, i, 12)) / FALL_HAZE as f32 * std::f32::consts::TAU;
        let away = Vec2::from_angle(angle + t * 0.05) * (52.0 + 26.0 * hash3(seed, i, 13));
        buffer.particles.push(
            Particle::new(
                Vec3::new(
                    foot.x + away.x,
                    foot.y + 10.0 + 8.0 * hash3(seed, i, 14),
                    foot.z + away.y,
                ),
                46.0 + 16.0 * hash3(seed, i, 15),
                HAZE.with_alpha(0.16 * strength),
                atlas::smoke(hash3(seed, i, 16)),
            )
            .spin(hash3(seed, i, 17) * std::f32::consts::TAU)
            .clear_of_actors(),
        );
    }
}

/// How lit a surge is `share` of the way from its middle to its rim at `t`
/// seconds: a wave leaves the middle each breath.
pub(crate) fn surge_wave(share: f32, t: f32) -> f32 {
    let phase = (t / BREATH_PERIOD - share * 0.8).rem_euclid(1.0);
    fade(0.0, 0.18, phase) * fade(0.75, 0.2, phase)
}

/// The mist and spores of a biosphere surge.
pub(super) fn surges(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<SeatFrames>>,
    clock: Res<FxClock>,
    pods: Query<(&crate::art::surge::Clutch, &Transform, &Visibility)>,
    mut buffer: ResMut<FxBuffer>,
) {
    for (pod, pose, visible) in &pods {
        if *visible != Visibility::Hidden
            && let Some(mouth) = pod.mouth(pose)
        {
            spore_motes(&mut buffer, mouth, pod.seed(), pod.share, &clock);
        }
    }
    let view = View::new(&replay, seat_frames.as_deref(), &fog);
    let known = known_regions(&replay, &fog);
    for region in &known {
        let surge = view.surge(region.zone, pb.tick);
        if surge > 0.01 {
            let strength = crate::art::surge::rise(surge);
            surge_cell(&mut buffer, region, strength, &clock, &known, &replay);
        }
    }
}

fn surge_cell(
    buffer: &mut FxBuffer,
    region: &Region,
    strength: f32,
    clock: &FxClock,
    known: &[Region],
    replay: &ReplayRes,
) {
    let seed = region.zone.wrapping_mul(0x2f6b_1c95) ^ 0x0b10_5e2e;
    let t = clock.t;
    // Spread by the golden angle, so patches never line up in rings.
    let spot = |i: u32, count: u32, salt: u32| {
        let share = ((i as f32 + 0.5) / count as f32).sqrt();
        let angle = i as f32 * 2.399_963 + hash3(seed, i, salt) * 1.1;
        (
            region.center + Vec2::from_angle(angle) * region.radius * share,
            share,
        )
    };
    // The stain covers all of the zone, roads and bare soil included, since
    // all of it is dangerous. Small marks bend with the ground and slide
    // under what stands on it.
    for i in 0..SURGE_STAINS {
        let (p, _) = spot(i, SURGE_STAINS, 1);
        buffer.decals.push(Decal {
            rotation: hash3(seed, i, 3) * std::f32::consts::TAU,
            lift: 0.04,
            ..Decal::new(
                p,
                region.radius * (0.06 + 0.07 * hash3(seed, i, 2)),
                BRUISE.with_alpha((0.35 + 0.4 * hash3(seed, i, 4)) * strength.sqrt()),
                atlas::SHADOW,
            )
        });
    }
    for i in 0..SURGE_MIST {
        let (p, share) = spot(i, SURGE_MIST, 11);
        let drift = Vec2::from_angle(hash3(seed, i, 12) * std::f32::consts::TAU)
            * 3.0
            * (t * 0.23 + hash3(seed, i, 13) * std::f32::consts::TAU).sin();
        let p = p + drift;
        let ground = visible_ground_height(p, known, replay);
        buffer.particles.push(
            Particle::new(
                Vec3::new(p.x, ground + 2.5 + 3.0 * hash3(seed, i, 14), p.y),
                region.radius * (0.22 + 0.16 * hash3(seed, i, 15)),
                BREATH.with_alpha(0.07 * strength * (0.5 + 0.5 * surge_wave(share, t))),
                atlas::dust(0.3 + 0.4 * hash3(seed, i, 16)),
            )
            .spin(hash3(seed, i, 17) * std::f32::consts::TAU)
            .glow(0.35)
            .clear_of_actors(),
        );
    }
}

/// Bright motes that leave one open pod and scatter downwind.
fn spore_motes(buffer: &mut FxBuffer, mouth: Vec3, seed: u32, share: f32, clock: &FxClock) {
    let wind = wind_dir();
    let grow = clock.pull_back.max(1.0).sqrt();
    let breath = 0.55 + 0.45 * surge_wave(share, clock.t);
    // Offset per pod, so neighbors never throw together.
    let t = clock.t + MOTE_LIFE * (1.0 + hash3(seed, 0, 1));
    stream(MOTE_RATE, MOTE_LIFE, t, |i, age| {
        let aside = Vec2::from_angle(hash3(seed, i, 2) * std::f32::consts::TAU);
        let spread = 0.7 + 3.2 * hash3(seed, i, 3) * age;
        let p = mouth.xz() + wind * 5.0 * age * age + aside * spread;
        let rise = (4.0 + 7.0 * hash3(seed, i, 4)) * (1.0 - (1.0 - age) * (1.0 - age));
        let size = 0.28 + 0.62 * hash3(seed, i, 5).powi(2);
        buffer.particles.push(
            Particle::new(
                Vec3::new(p.x, mouth.y + rise, p.y),
                size * grow,
                SPORE.with_alpha(breath * fade(0.0, 0.06, age) * fade(1.0, 0.5, age)),
                atlas::dust(0.1),
            )
            .glow(0.7),
        );
    });
}

fn storm_cell(
    buffer: &mut FxBuffer,
    region: &Region,
    strength: f32,
    clock: &FxClock,
    grow: f32,
    known: &[Region],
    replay: &ReplayRes,
) {
    let seed = region.zone.wrapping_mul(0x51ed_270b) ^ 0x0057_0a11;
    let reach = region.radius * STORM_REACH;
    let dir = wind_dir();
    let ground = visible_ground_height(region.center, known, replay);
    let t = clock.t;
    // The shadow under the cell: the first thing that reads at the full
    // map, and what gives the bright streaks something to show against.
    // One soft blob fades from its middle, so the cell's shade is seven
    // overlapping ones: the middle and a ring.
    for k in 0..STORM_SHADES {
        let offset = if k == 0 {
            Vec2::ZERO
        } else {
            Vec2::from_angle(k as f32 * std::f32::consts::TAU / (STORM_SHADES - 1) as f32)
                * reach
                * 0.6
        };
        buffer.decals.push(Decal {
            lift: 0.9,
            ..Decal::new(
                region.center + offset,
                reach * 0.72,
                STORM_SHADE.with_alpha(0.44 * strength),
                atlas::SHADOW,
            )
        });
    }
    // A thin veil inside the cell, drifting with the wind: many faint
    // wide puffs, so it reads as thick air and never as smoke.
    for i in 0..STORM_HAZE {
        let local = blown(seed, i, reach, dir, STORM_SPEED * 0.1, t);
        // The veil holds its weight almost to the rim and then stops, so
        // the cell is a body of white air with an edge, not a smudge.
        let edge = fade(0.98, 0.8, local.length() / reach);
        if edge <= 0.0 {
            continue;
        }
        let p = region.center + local;
        let roll = (t * 0.11 + hash3(seed, i, 5)).fract();
        buffer.particles.push(
            Particle::new(
                Vec3::new(p.x, ground + 4.0 + 12.0 * hash3(seed, i, 4), p.y),
                reach * (0.34 + 0.2 * hash3(seed, i, 6)),
                // The dust cells are plain soft white; the smoke cells
                // carry dark billows and turn the veil into a smoke cloud.
                HAZE.with_alpha(0.45 * strength * edge),
                atlas::dust(0.2 + 0.5 * roll),
            )
            .spin(hash3(seed, i, 7) * std::f32::consts::TAU)
            .clear_of_actors(),
        );
    }
    // Blown snow, in gusts.
    for i in 0..STORM_STREAKS {
        let local = blown(seed ^ 0x9e37, i, reach, dir, STORM_SPEED, t);
        let edge = fade(1.02, 0.9, local.length() / reach);
        if edge <= 0.0 {
            continue;
        }
        let p = region.center + local;
        let y = ground + 1.0 + 20.0 * hash3(seed, i, 8);
        blown_snow(
            buffer,
            seed,
            i,
            Vec3::new(p.x, y, p.y),
            dir,
            strength * edge * (0.45 + 0.55 * gust(p, dir, t)),
            grow,
        );
    }
    // Spindrift rolling along the rim, heaviest on the downwind side: the
    // cell's edge on the ground.
    for i in 0..STORM_RIM {
        let angle = (i as f32 + hash3(seed, i, 11)) / STORM_RIM as f32 * std::f32::consts::TAU;
        let out = Vec2::from_angle(angle);
        let age = (t * (0.22 + 0.1 * hash3(seed, i, 12)) + hash3(seed, i, 13)).fract();
        let p = region.center + out * reach * (0.9 + 0.06 * age) + dir * 6.0 * age;
        let lee = 0.8 + 0.2 * out.dot(dir).max(0.0);
        let rise = (age * std::f32::consts::PI).sin();
        buffer.particles.push(
            Particle::new(
                Vec3::new(
                    p.x,
                    visible_ground_height(p, known, replay) + 1.2 + 2.5 * age,
                    p.y,
                ),
                (reach * 0.2 + 6.0 * hash3(seed, i, 14)) * grow.sqrt(),
                STREAK.with_alpha(0.95 * strength * rise * lee),
                atlas::dust(age),
            )
            .spin(angle),
        );
    }
}

#[allow(clippy::too_many_arguments)]
fn route_storm(
    buffer: &mut FxBuffer,
    id: u32,
    a: Vec2,
    b: Vec2,
    strength: f32,
    clock: &FxClock,
    grow: f32,
    known: &[Region],
    replay: &ReplayRes,
) {
    const HALF_WIDTH: f32 = 10.0;
    let seed = id.wrapping_mul(0x2c1b_3c6d) ^ 0x000a_0b57;
    let length = a.distance(b);
    if length < 1.0 {
        return;
    }
    let along = (b - a) / length;
    let across = Vec2::new(-along.y, along.x);
    let dir = wind_dir();
    let t = clock.t;
    // The wind crosses the route: each piece of snow sweeps the corridor's
    // width and wraps. Sparse ground heights along the route carry them.
    const POSTS: usize = 9;
    let heights: Vec<f32> = (0..POSTS)
        .map(|k| {
            let p = a.lerp(b, k as f32 / (POSTS - 1) as f32);
            visible_ground_height(p, known, replay)
        })
        .collect();
    let ground = |s: f32| {
        let x = s.clamp(0.0, 1.0) * (POSTS - 1) as f32;
        let k = (x.floor() as usize).min(POSTS - 2);
        heights[k] + (heights[k + 1] - heights[k]) * (x - k as f32)
    };
    let pieces = ((length * 1.1) as u32).clamp(40, 180);
    for i in 0..pieces {
        let s = hash3(seed, i, 1);
        // Keep clear of the zones at either end: a slowed route is not a
        // storm over its zones.
        let ends = fade(0.0, 0.14, s) * fade(1.0, 0.86, s);
        let sweep = ((hash3(seed, i, 2) + t * (0.9 + 0.8 * hash3(seed, i, 3))).fract() - 0.5) * 2.0;
        let edge = 1.0 - sweep.abs().powi(2);
        let wander = 1.0 + 0.5 * (s * 9.0 + hash(seed) * 6.0).sin();
        let p = a
            + along * (s * length)
            + across * sweep * HALF_WIDTH * wander * across.dot(dir).signum();
        blown_snow(
            buffer,
            seed,
            i,
            Vec3::new(p.x, ground(s) + 0.6 + 5.0 * hash3(seed, i, 4).powi(2), p.y),
            dir,
            0.85 * strength * ends * edge * gust(p, dir, t),
            grow,
        );
    }
    let drifts = ((length * 0.28) as u32).clamp(10, 60);
    for i in 0..drifts {
        let s = (i as f32 + hash3(seed, i, 7)) / drifts as f32;
        let ends = fade(0.0, 0.14, s) * fade(1.0, 0.86, s);
        let age = (t * (0.3 + 0.12 * hash3(seed, i, 8)) + hash3(seed, i, 9)).fract();
        let p = a + along * (s * length) + dir * (age - 0.5) * HALF_WIDTH * 1.6;
        let rise = (age * std::f32::consts::PI).sin();
        buffer.particles.push(
            Particle::new(
                Vec3::new(p.x, ground(s) + 1.2 + 2.0 * age, p.y),
                (7.5 + 5.0 * hash3(seed, i, 10)) * grow.sqrt(),
                STREAK.with_alpha(0.55 * strength * ends * rise),
                atlas::dust(age),
            )
            .spin(hash3(seed, i, 11) * std::f32::consts::TAU),
        );
    }
}

/// Ticks over which a pollution trend is read.
const TREND_TICKS: f32 = 60.0;
/// A rise over `TREND_TICKS` beyond this is a source; a smaller rise is
/// spread from a neighbor.
const TREND_STRONG: f32 = 0.04;
/// Stain patches in a fully polluted zone.
const STAIN_PATCHES: u32 = 26;
/// Sulfur crystals on one patch.
const CRUST: u32 = 2;

/// Which way a zone's pollution is going.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Trend {
    Steady,
    /// Climbing fast: something here is making it.
    Source,
    /// Creeping up: it is arriving from next door.
    Spread,
}

/// Seconds the cleanup beat plays after its event.
pub const CLEANUP_BEAT: f32 = 1.5;

pub fn trend(now: f32, before: f32) -> Trend {
    let change = now - before;
    if change >= TREND_STRONG {
        Trend::Source
    } else if change > 0.002 {
        Trend::Spread
    } else {
        Trend::Steady
    }
}

/// A zone's pollution now and `TREND_TICKS` ago (None when the view did
/// not observe it then), and its cleanup beat when one is playing: the
/// beat's phase and the level the event swept away.
type ZoneLevel = (f32, Option<f32>, Option<(f32, f32)>);

/// How far out the cleanup ring has swept at `phase` of its beat, in zone
/// radii: fast off the middle, easing to the rim.
fn sweep(phase: f32) -> f32 {
    let p = phase.clamp(0.0, 1.0);
    1.15 * (1.0 - (1.0 - p) * (1.0 - p))
}

/// Pollution on the ground: the stain, and the cue for where it is going.
pub(super) fn pollution(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<SeatFrames>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
) {
    let view = View::new(&replay, seat_frames.as_deref(), &fog);
    let known = known_regions(&replay, &fog);
    let before_tick = (pb.tick - TREND_TICKS).max(0.0);
    let rate = tick_rate(&replay.episode);
    let history = replay.table::<crate::worldstate::History>();
    // A cleanup event this view saw land within the beat: how far through
    // the beat it is, and the level it swept away.
    let cleaning = |zone: u32| -> Option<(f32, f32)> {
        let at = history?.cleanup(zone, pb.tick)? as f32;
        let phase = (pb.tick - at) / rate / CLEANUP_BEAT;
        let was = view.pollution_seen(zone, (at - 2.0).max(0.0))?;
        ((0.0..1.0).contains(&phase)
            && was >= 0.02
            && view.zone_in_view(zone)
            && view.change_seen(zone, at))
        .then_some((phase, was))
    };
    let levels: Vec<ZoneLevel> = known
        .iter()
        .map(|r| {
            (
                view.pollution(r.zone, pb.tick),
                view.pollution_seen(r.zone, before_tick),
                cleaning(r.zone),
            )
        })
        .collect();
    if levels
        .iter()
        .all(|(now, _, cleaning)| *now < 0.02 && cleaning.is_none())
    {
        return;
    }
    // The dirtiest zone in sight: where a neighbor's stain comes from.
    let worst = known
        .iter()
        .zip(&levels)
        .max_by(|a, b| a.1.0.total_cmp(&b.1.0))
        .map(|(r, _)| (r.zone, r.center));
    for (region, (now, before, cleaning)) in known.iter().zip(&levels) {
        if *now < 0.02 && cleaning.is_none() {
            continue;
        }
        // A trend needs the zone observed at both ends: a zone first
        // sighted dirty is steady until the view has watched it change.
        let trend = before.map_or(Trend::Steady, |before| trend(*now, before));
        // Where the stain grows from: the zone's own vent, else the side
        // facing the dirtiest zone, else its middle.
        let vent = replay
            .map
            .resources
            .iter()
            .filter(|n| n.zone_id == region.zone && n.resource_type == "geothermal_ore")
            .find_map(|n| {
                node_contact(n.id, &replay, &fog)
                    .map(|(node, contact)| replay.node_position(node).unwrap_or(contact))
            });
        let origin = vent.unwrap_or_else(|| match worst {
            Some((zone, center)) if zone != region.zone => {
                region.center + (center - region.center).normalize_or_zero() * region.radius * 0.8
            }
            _ => region.center,
        });
        let seed = region.zone.wrapping_mul(0x7f4a_7c15) ^ 0x0001_0bad;
        let spot = |i: u32| -> Vec2 {
            let share = (i as f32 + 0.5) / STAIN_PATCHES as f32;
            let angle = hash3(seed, i, 1) * std::f32::consts::TAU;
            let p = origin + Vec2::from_angle(angle) * region.radius * 1.1 * share.sqrt();
            // Keep the stain on the zone's own ground.
            let out = p - region.center;
            region.center + out.clamp_length_max(region.radius * 0.95)
        };
        // The stain shows what the view saw at this tick. A cleanup's
        // ring sweeps outward over the beat, and the stain it has not yet
        // reached is still there.
        for i in 0..STAIN_PATCHES {
            let share = (i as f32 + 0.5) / STAIN_PATCHES as f32;
            let cover = fade(share - 0.06, share + 0.06, *now * 1.08);
            let lingering = cleaning.map_or(0.0, |(phase, was)| {
                let reached = spot(i).distance(region.center) / region.radius;
                fade(share - 0.06, share + 0.06, was * 1.08)
                    * fade(sweep(phase) - 0.12, sweep(phase) + 0.05, reached)
            });
            let alpha = cover.max(lingering);
            if alpha <= 0.01 {
                continue;
            }
            let p = spot(i);
            // Patches near the origin are the oldest and the widest.
            let size = (3.2 + 4.2 * hash3(seed, i, 2)) * (1.25 - 0.45 * share) * 1.2;
            let rotation = hash3(seed, i, 3) * std::f32::consts::TAU;
            // A sulfur crust rims the pool: a wider, thinner blot of the
            // same ragged shape under the sludge, so the stain has a
            // yellow edge that shows on dark rock, and one or two crystals
            // in it for the close camera.
            buffer.decals.push(Decal {
                rotation: rotation + 0.7,
                lift: 0.26,
                ..Decal::new(
                    p,
                    size * 1.15,
                    CRUST_RIM.with_alpha(0.5 * alpha),
                    atlas::smoke(0.3 + 0.55 * hash3(seed, i, 12)),
                )
            });
            // Two ragged blots make one irregular pool of sludge.
            for j in 0..2u32 {
                let off = Vec2::from_angle(rotation + 2.6 * j as f32)
                    * size
                    * (0.2 + 0.35 * hash3(seed, i, 4 + j));
                buffer.decals.push(Decal {
                    rotation: rotation + 1.9 * j as f32,
                    lift: 0.3 + 0.02 * j as f32,
                    ..Decal::new(
                        p + off,
                        size * (0.9 + 0.5 * hash3(seed, i, 8 + j)),
                        STAIN.with_alpha(0.9 * alpha),
                        atlas::smoke(0.3 + 0.55 * hash3(seed, i, 12 + j)),
                    )
                });
            }
            for j in 0..CRUST {
                if hash3(seed, i, 36 + j) < 0.45 {
                    continue;
                }
                let angle = rotation + hash3(seed, i, 16 + j) * std::f32::consts::TAU;
                let shade = 0.4 + 0.3 * hash3(seed, i, 24 + j);
                buffer.decals.push(Decal {
                    rotation: angle * 3.0,
                    lift: 0.4,
                    ..Decal::new(
                        p + Vec2::from_angle(angle) * size * (0.55 + 0.25 * hash3(seed, i, 20 + j)),
                        0.5 + 0.4 * hash3(seed, i, 28 + j),
                        (SULFUR * shade).with_alpha(alpha),
                        atlas::chip(seed.wrapping_add(i * 7 + j)),
                    )
                });
            }
        }
        // Where it is made: a black pool at the vent, whatever the trend.
        if vent.is_some() {
            let pool = fade(0.02, 0.3, *now);
            for j in 0..3u32 {
                buffer.decals.push(Decal {
                    rotation: 2.1 * j as f32 + hash(seed),
                    lift: 0.36,
                    ..Decal::new(
                        origin + Vec2::from_angle(2.1 * j as f32) * 2.5,
                        7.0 + 5.0 * *now,
                        STAIN.with_alpha(0.9 * pool),
                        atlas::smoke(0.35 + 0.2 * j as f32),
                    )
                });
            }
        }
        // Smog hanging low over the stained ground, thicker with the level.
        let smog_ground = visible_ground_height(region.center, &known, &replay);
        for i in 0..SMOG_PUFFS {
            let share = (i as f32 + 0.5) / SMOG_PUFFS as f32;
            let cover = fade(share - 0.1, share + 0.1, *now * 1.1);
            if cover <= 0.01 {
                continue;
            }
            let drift =
                Vec2::from_angle(clock.t * 0.07 + hash3(seed, i, 41) * std::f32::consts::TAU) * 3.0;
            let p = spot(i % STAIN_PATCHES) + drift;
            buffer.particles.push(
                Particle::new(
                    Vec3::new(p.x, smog_ground + 4.0 + 5.0 * hash3(seed, i, 42), p.y),
                    region.radius * (0.34 + 0.2 * hash3(seed, i, 43)),
                    SMOG.with_alpha(0.2 * cover),
                    atlas::smoke(0.2 + 0.4 * hash3(seed, i, 44)),
                )
                .spin(hash3(seed, i, 45) * std::f32::consts::TAU)
                .clear_of_actors(),
            );
        }
        if clock.fast {
            continue;
        }
        let grow = clock.pull_back.max(1.0).sqrt();
        let ground = visible_ground_height(origin, &known, &replay);
        if vent.is_some() && trend != Trend::Source && *now > 0.05 {
            // The source keeps seeping: a thin soot thread over its pool.
            let dir = wind_dir();
            stream(3.0, 3.0, clock.t + hash(seed) * 10.0, |i, age| {
                let p = origin
                    + Vec2::new(hash3(seed, i, 51) - 0.5, hash3(seed, i, 52) - 0.5) * 3.0
                    + dir * 9.0 * age * age;
                buffer.particles.push(
                    Particle::new(
                        Vec3::new(p.x, ground + 3.0 + 20.0 * age, p.y),
                        (3.5 + 6.0 * age) * grow,
                        SOOT.with_alpha(0.6 * fade(0.0, 0.15, age) * (1.0 - age)),
                        atlas::smoke(age),
                    )
                    .spin(hash3(seed, i, 53) * std::f32::consts::TAU + age),
                );
            });
        }
        match trend {
            Trend::Source => {
                // A sooty plume where it is being made, leaning downwind.
                let dir = wind_dir();
                stream(11.0, 3.6, clock.t + hash(seed) * 10.0, |i, age| {
                    let lateral = Vec2::new(hash3(seed, i, 11) - 0.5, hash3(seed, i, 12) - 0.5)
                        * (2.5 + 8.0 * age);
                    let p = origin + lateral + dir * 16.0 * age * age;
                    let alpha = 0.9 * fade(0.0, 0.1, age) * (1.0 - age).powf(1.1);
                    // Black at the mouth, thinning to smog as it spreads.
                    let color = SOOT.mix(&SMOG, fade(0.25, 0.9, age));
                    buffer.particles.push(
                        Particle::new(
                            Vec3::new(p.x, ground + 5.0 + 34.0 * age, p.y),
                            (6.0 + 12.0 * age) * grow,
                            color.with_alpha(alpha),
                            atlas::smoke(age),
                        )
                        .spin(hash3(seed, i, 13) * std::f32::consts::TAU + age),
                    );
                });
            }
            Trend::Spread => {
                // Low wisps creeping in from the origin toward the middle.
                let inward = (region.center - origin).normalize_or_zero();
                stream(2.5, 4.0, clock.t + hash(seed) * 10.0, |i, age| {
                    let side = Vec2::new(-inward.y, inward.x) * (hash3(seed, i, 21) - 0.5) * 16.0;
                    let p = origin + side + inward * region.radius * 0.7 * age;
                    let alpha = 0.6 * (age * std::f32::consts::PI).sin();
                    buffer.particles.push(Particle::new(
                        Vec3::new(p.x, visible_ground_height(p, &known, &replay) + 1.2, p.y),
                        (7.0 + 4.0 * hash3(seed, i, 22)) * grow,
                        SMOG.with_alpha(alpha),
                        atlas::WISP,
                    ));
                });
            }
            Trend::Steady => {}
        }
        if let Some((phase, was)) = *cleaning {
            // The one beat of a cleanup: a pale ring crosses the zone once
            // and the stain lifts off as glints just behind it.
            let out = sweep(phase);
            let calm = (1.0 - phase).powf(0.8) * fade(0.0, 0.08, phase);
            for (k, width) in [(0u32, 1.0f32), (1, 0.82)] {
                buffer.decals.push(Decal {
                    glow: 0.6,
                    lift: 0.5 + 0.02 * k as f32,
                    ..Decal::new(
                        region.center,
                        region.radius * out * width,
                        (CLEAN * (2.2 - 0.9 * k as f32)).with_alpha(calm * (1.0 - 0.45 * k as f32)),
                        atlas::SHOCK_RING,
                    )
                });
            }
            let lifted = (STAIN_PATCHES as f32 * (was * 1.08).min(1.0)).ceil() as u32;
            for i in 0..lifted.min(STAIN_PATCHES) {
                let at = spot(i);
                let reached = at.distance(region.center) / region.radius;
                // Seconds since the ring passed this patch.
                let since = (out - reached) * 1.6;
                if !(0.0..1.0).contains(&since) {
                    continue;
                }
                for j in 0..3u32 {
                    let p = at
                        + Vec2::new(hash3(seed, i, 31 + j) - 0.5, hash3(seed, i, 34 + j) - 0.5)
                            * 7.0;
                    buffer.particles.push(
                        Particle::new(
                            Vec3::new(
                                p.x,
                                visible_ground_height(p, &known, &replay) + 1.0 + 9.0 * since,
                                p.y,
                            ),
                            2.8 * grow * grow,
                            (CLEAN * 1.6).with_alpha((since * std::f32::consts::PI).sin() * calm),
                            atlas::GLINT,
                        )
                        .glow(1.0),
                    );
                }
            }
        }
    }
}

/// Corruption motes and the ring under a corrupted scientist: a muted
/// spore violet (the leviathan's family, #5A4A6A), never a glow.
const BLIGHT: LinearRgba = LinearRgba::rgb(0.2, 0.1, 0.3);
/// Quarantine cordon: the warning amber (#FFB547).
const CORDON: LinearRgba = LinearRgba::rgb(1.0, 0.46, 0.063);
/// Smoke off a damaged structure: charcoal, so it is never taken for
/// vent steam.
const SMOKE: LinearRgba = LinearRgba::rgb(0.075, 0.07, 0.068);
const SCORCH: LinearRgba = LinearRgba::rgb(0.03, 0.026, 0.024);
/// A change's one-off beat plays for this many seconds after it.
const CHANGE_BEAT: f32 = 0.7;

/// Damage, repair and completion on built structures. The damage itself is
/// on the model: it leans, sinks, soots over and its lamp dies
/// (`presentation::damage_lean`, `scorch_damaged`). Here one column of
/// smoke stands over it, heavier the lower its health, so the damage reads
/// from the full map. Finishing a build kicks one ring of dust; finishing
/// a repair draws one ice ring.
pub(super) fn structures(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<SeatFrames>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
) {
    let view = View::new(&replay, seat_frames.as_deref(), &fog);
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    if frame.structures.is_empty() {
        return;
    }
    let known = known_regions(&replay, &fog);
    let history = replay.table::<crate::worldstate::History>();
    let rate = tick_rate(&replay.episode);
    for s in &frame.structures {
        let logical = Vec2::new(s.x, s.y);
        if !crate::art::presentation::structure_shown(&replay, &fog, logical) {
            continue;
        }
        let at = crate::art::presentation::structure_position(&replay, logical, &s.kind);
        let seed = s.id.wrapping_mul(0x1b87_3593) ^ 0x000d_0a6e;
        let half = crate::art::presentation::structure_half_width(&s.kind);
        let ground = visible_ground_height(at, &known, &replay);
        let foot = Vec3::new(at.x, ground, at.y);
        let damage = 1.0 - s.hp.clamp(0.0, 1.0);
        if damage > 0.04 {
            buffer.decals.push(Decal {
                lift: 0.32,
                ..Decal::new(
                    at,
                    half * (2.0 + 1.4 * damage),
                    SCORCH.with_alpha(0.8 * fade(0.0, 0.5, damage)),
                    atlas::smoke(0.4),
                )
            });
            if !clock.fast {
                let dir = wind_dir();
                let grow = clock.pull_back.max(1.0).sqrt();
                let top = half * 2.2;
                // A standing column, taller than a scientist, that leans
                // only a little: it has to clear whoever is working on it.
                stream(
                    6.0 + 10.0 * damage,
                    3.4,
                    clock.t + hash(seed) * 10.0,
                    |i, age| {
                        let p = at
                            + Vec2::new(hash3(seed, i, 5) - 0.5, hash3(seed, i, 6) - 0.5) * 2.0
                            + dir * 7.0 * age * age;
                        buffer.particles.push(
                            Particle::new(
                                Vec3::new(p.x, ground + top + (22.0 + 34.0 * damage) * age, p.y),
                                (3.5 + (6.0 + 9.0 * damage) * age) * grow,
                                SMOKE.with_alpha(
                                    (0.75 + 0.25 * damage)
                                        * fade(0.0, 0.1, age)
                                        * (1.0 - age).sqrt(),
                                ),
                                atlas::smoke(age),
                            )
                            .spin(hash3(seed, i, 7) * 6.0 + age),
                        );
                    },
                );
                // Broken wiring arcs: a short shower of sparks off the top
                // every second or so, more often the worse the damage.
                let period = 1.7 - 0.9 * damage;
                let phase = clock.t + hash(seed) * period;
                let arc = (phase / period).floor();
                super::beats::sparks(
                    &mut buffer,
                    seed ^ (arc as u32).wrapping_mul(0x9e37_79b9),
                    phase - arc * period,
                    foot + Vec3::Y * top,
                    super::beats::AMBER * 5.0,
                    6 + (8.0 * damage) as u32,
                    0.55 * grow,
                );
            }
        }
        // One beat when the structure's state last changed, only for a
        // change this view saw happen: the structure observed in the frame
        // before and its place in sight at the change.
        let Some(history) = history else {
            continue;
        };
        let Some(now) = history.structure(s.id, pb.tick) else {
            continue;
        };
        let since = (pb.tick - now.tick as f32) / rate;
        if clock.fast || !(0.0..CHANGE_BEAT).contains(&since) {
            continue;
        }
        if !crate::art::presentation::structure_shown(
            &replay,
            &view.fog_at(now.tick as f32),
            logical,
        ) {
            continue;
        }
        let built = history.structure_built(s.id) == Some(now.tick);
        let before = history.structure_before(s.id, pb.tick);
        match (built, before, now.value) {
            // Just built, during the recording, by a builder in sight.
            (true, _, _) if now.tick as f32 > replay.first_tick() => {
                super::beats::dust_ring(
                    &mut buffer,
                    seed,
                    since,
                    foot,
                    12,
                    half / 3.0,
                    super::beats::OCHRE_DUST.with_alpha(0.6),
                );
            }
            // Health down: the blow itself, one burst of sparks and dust.
            (false, Some((was, _)), (is, _)) if is < was => {
                super::beats::sparks(
                    &mut buffer,
                    seed,
                    since,
                    foot + Vec3::Y * half * 1.5,
                    super::beats::AMBER * 6.0,
                    16,
                    1.1,
                );
                super::beats::dust_ring(
                    &mut buffer,
                    seed,
                    since,
                    foot,
                    14,
                    half / 2.0,
                    SMOKE.with_alpha(0.7),
                );
            }
            // Health back up to whole: the repair landed.
            (false, Some((was, _)), (is, _)) if is > was && is >= 10 => {
                super::beats::ring(
                    &mut buffer,
                    since,
                    foot,
                    super::beats::ICE,
                    half,
                    half * 4.0,
                );
            }
            _ => {}
        }
    }
}

/// Corruption and quarantine on a scientist. The stage is spectator truth
/// that no observation carries, so only a view with no fog draws it
/// (`View::open`); quarantine is public, so every view draws it, a seat
/// from its own observation. Staged and quiet: a faint ring and three slow
/// motes at mimic, more at sabotage, and rising wisps once assimilated. A
/// quarantined scientist stands inside an amber cordon. Both are readouts,
/// so a world-only frame carries neither.
#[allow(clippy::too_many_arguments)]
pub(super) fn scientist_status(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<SeatFrames>>,
    clock: Res<FxClock>,
    world_only: Option<Res<super::WorldOnlyFrame>>,
    mut buffer: ResMut<FxBuffer>,
    agents: Query<
        (&crate::art::iso_world::IsoAgent, &Transform, &Visibility),
        Without<crate::art::iso_world::IsoAgentPart>,
    >,
) {
    if world_only.is_some_and(|w| w.0) {
        return;
    }
    let view = View::new(&replay, seat_frames.as_deref(), &fog);
    let extras = view.open(pb.tick);
    for (agent, transform, visibility) in &agents {
        if *visibility == Visibility::Hidden {
            continue;
        }
        let k = agent.index();
        let stage = extras
            .and_then(|e| e.agents.get(k))
            .map_or(crate::worldstate::Stage::Clean, |extra| extra.stage);
        let scale = transform.scale.x / crate::art::iso_world::SCIENTIST_ROOT_SCALE;
        status_cues(
            &mut buffer,
            k,
            transform.translation,
            scale,
            stage,
            view.quarantined(k, pb.tick),
            clock.t,
        );
    }
}

/// The cues of `scientist_status` for one scientist standing at `foot`.
pub fn status_cues(
    buffer: &mut FxBuffer,
    k: usize,
    foot: Vec3,
    scale: f32,
    stage: crate::worldstate::Stage,
    quarantined: bool,
    t: f32,
) {
    let seed = (k as u32 + 1).wrapping_mul(0x6c8e_9cf5);
    let at = Vec2::new(foot.x, foot.z);
    let rank = stage.rank();
    if rank > 0.0 {
        buffer.decals.push(Decal {
            rotation: -t * 0.25,
            lift: 0.42,
            ..Decal::new(
                at,
                (7.0 + 2.5 * rank) * scale,
                BLIGHT.with_alpha(0.6 + 0.35 * rank),
                atlas::SELECT_RING,
            )
        });
        let motes = (3.0 + 8.0 * rank).round() as u32;
        for i in 0..motes {
            let turn =
                t * (0.5 + 0.3 * hash3(seed, i, 1)) + hash3(seed, i, 2) * std::f32::consts::TAU;
            let climb = (t * (0.16 + 0.1 * hash3(seed, i, 3)) + hash3(seed, i, 4)).fract();
            let p = foot
                + Vec3::new(turn.cos(), 0.0, turn.sin()) * (4.0 + 2.0 * hash3(seed, i, 5)) * scale
                + Vec3::Y * (1.0 + 17.0 * climb) * scale;
            buffer.particles.push(
                Particle::new(
                    p,
                    (1.1 + 0.9 * hash3(seed, i, 6)) * scale,
                    BLIGHT.with_alpha((0.55 + 0.4 * rank) * (climb * std::f32::consts::PI).sin()),
                    atlas::dust(0.2),
                )
                .spin(turn),
            );
        }
        if stage == crate::worldstate::Stage::Assimilated {
            stream(3.0, 2.2, t + hash(seed) * 10.0, |i, age| {
                let angle = hash3(seed, i, 7) * std::f32::consts::TAU;
                let p = foot
                    + Vec3::new(angle.cos(), 0.0, angle.sin()) * 2.5 * scale
                    + Vec3::Y * (2.0 + 20.0 * age) * scale;
                buffer.particles.push(Particle::new(
                    p,
                    (3.0 + 3.0 * age) * scale,
                    BLIGHT.with_alpha(0.6 * (age * std::f32::consts::PI).sin()),
                    atlas::WISP,
                ));
            });
        }
    }
    if quarantined {
        // The cordon: a steady amber ring with eight short posts, and a
        // slow pulse so it reads as held, not as an alarm.
        let pulse = 0.85 + 0.15 * (t * 1.6).sin();
        let radius = 11.0 * scale;
        buffer.decals.push(Decal {
            glow: 0.3,
            lift: 0.5,
            ..Decal::new(
                at,
                radius,
                (CORDON * 1.6).with_alpha(0.9 * pulse),
                atlas::SHOCK_RING,
            )
        });
        for i in 0..8 {
            let angle = i as f32 / 8.0 * std::f32::consts::TAU + 0.2;
            let p = foot + Vec3::new(angle.cos(), 0.0, angle.sin()) * radius * 0.86;
            buffer.particles.push(
                Particle::new(
                    p + Vec3::Y * 2.2 * scale,
                    0.8 * scale,
                    (CORDON * 2.0).with_alpha(0.9 * pulse),
                    atlas::STREAK,
                )
                .glow(0.4)
                .stretched(Vec3::Y, 4.4 * scale),
            );
        }
    }
}

/// Presence a zone's ground carries. Noise (the level fauna hear) is two
/// thin rings that travel a short way out from the zone's middle, closer
/// together the louder it is. A leviathan in the zone is one slow, wide
/// ring in its own violet-grey, so its zone reads before the animal does.
/// Both are readouts, so a world-only frame carries neither.
pub(super) fn zone_noise(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<SeatFrames>>,
    clock: Res<FxClock>,
    world_only: Option<Res<super::WorldOnlyFrame>>,
    mut buffer: ResMut<FxBuffer>,
) {
    if clock.fast || world_only.is_some_and(|w| w.0) {
        return;
    }
    let view = View::new(&replay, seat_frames.as_deref(), &fog);
    for region in known_regions(&replay, &fog) {
        let (leviathan, noise) = view.zone_presence(region.zone, pb.tick);
        if leviathan {
            let phase = (clock.t / 3.2).fract();
            buffer.decals.push(Decal {
                lift: 0.45,
                ..Decal::new(
                    region.center,
                    region.radius * (0.35 + 0.6 * phase),
                    LEVIATHAN.with_alpha(0.55 * (1.0 - phase) * fade(0.0, 0.2, phase)),
                    atlas::SHOCK_RING,
                )
            });
        }
        if noise < NOISE_FLOOR {
            continue;
        }
        let loud = fade(NOISE_FLOOR, 8.0, noise);
        let period = 1.6 - 0.8 * loud;
        for k in 0..2 {
            let phase = (clock.t / period + k as f32 * 0.5).fract();
            buffer.decals.push(Decal {
                lift: 0.45,
                ..Decal::new(
                    region.center,
                    region.radius * (0.08 + 0.3 * phase),
                    LinearRgba::rgb(0.9, 0.95, 1.0)
                        .with_alpha((0.12 + 0.2 * loud) * (1.0 - phase) * fade(0.0, 0.15, phase)),
                    atlas::SHOCK_RING,
                )
            });
        }
    }
}

/// A leviathan's zone ring: its violet-grey (#5A4A6A), lifted to show on
/// dark ground.
const LEVIATHAN: LinearRgba = LinearRgba::rgb(0.2, 0.14, 0.28);

/// Noise below this draws nothing: footsteps and one gather are not an
/// event.
pub const NOISE_FLOOR: f32 = 2.5;

#[cfg(test)]
mod tests {
    use bevy::ecs::system::RunSystemOnce;

    use super::*;
    use crate::overlay_fog::FogState;
    use crate::replay::{Frame, Replay, Zone};
    use crate::worldstate::{WorldExtras, ZoneExtra};

    fn world(fog: FogView, tick: f32) -> World {
        let mut replay = Replay::default();
        for (id, x) in [(0u32, 0.0f32), (1, 120.0)] {
            replay.map.zones.push(Zone {
                id,
                name: format!("Zone {id}"),
                x,
                y: 0.0,
                is_outpost: id == 0,
                terrain: None,
            });
        }
        replay.episode.agent_count = 0;
        let extras = |pollution: f32, weather: bool| {
            let mut e = WorldExtras::default();
            e.zones.insert(
                1,
                ZoneExtra {
                    pollution,
                    weather,
                    ..default()
                },
            );
            e
        };
        for (tick, pollution, weather) in [
            (0u64, 0.0, false),
            (100, 0.6, true),
            (400, 0.6, true),
            (500, 0.3, false),
            (698, 0.3, false),
            (700, 0.0, false),
            (800, 0.0, false),
        ] {
            let mut frame = Frame { tick, ..default() };
            if tick == 700 {
                // A cleanup event lands on zone 1.
                frame.events.push(crate::replay::EventFrame {
                    text: "disaster 2: pollution_cleanup".into(),
                    kind: Some("disaster".into()),
                    effect: Some("pollution_cleanup".into()),
                    tick: Some(700),
                    zones: vec![1],
                    fauna: None,
                });
            }
            replay.frames.push(frame);
            replay.world.push(tick, extras(pollution, weather));
        }
        replay.register::<crate::worldstate::History>();
        let mut world = World::new();
        world.insert_resource(ReplayRes(replay));
        world.insert_resource(Playback {
            tick,
            playing: false,
            speed_idx: 3,
            following: false,
        });
        world.insert_resource(fog);
        world.insert_resource(FxClock {
            t: tick / 60.0,
            rate: 60.0,
            fast: false,
            sun: Vec3::Y,
            pull_back: 1.0,
        });
        world.insert_resource(FxBuffer::default());
        world
    }

    fn restricted() -> FogView {
        let mut fog = FogView {
            on: true,
            focus: Some(0),
            ..default()
        };
        fog.zones.insert(0, FogState::InView);
        fog.zones.insert(1, FogState::Remembered);
        fog
    }

    fn counts(world: &World) -> (usize, usize) {
        let buffer = world.resource::<FxBuffer>();
        (buffer.particles.len(), buffer.decals.len())
    }

    #[test]
    fn snow_falls_round_the_eye_only_out_on_the_trail() {
        let (a, b) = (Vec2::ZERO, Vec2::new(300.0, 0.0));
        assert_eq!(on_trail(a, b, a), 0.0);
        assert_eq!(on_trail(a, b, b), 0.0);
        assert_eq!(on_trail(a, b, Vec2::new(150.0, 5.0)), 1.0);
        assert_eq!(on_trail(a, b, Vec2::new(150.0, 60.0)), 0.0);

        let flakes = |foot: Vec3, t: f32| {
            let mut buffer = FxBuffer::default();
            trail_fall(&mut buffer, 3, foot, Vec2::X, 1.0, t);
            buffer.particles
        };
        let foot = Vec3::new(150.0, 2.0, 5.0);
        let all = flakes(foot, 4.0);
        assert!(all.len() > 200 && all.len() <= 2 * 256, "{}", all.len());
        let here: Vec<Particle> = all.into_iter().filter(|p| p.stretch.is_some()).collect();
        for flake in &here {
            // Drawn with a solid shape, and never thinned near the eye the
            // way broad steam is.
            assert_eq!(flake.cell, atlas::smoke(0.0));
            assert!(flake.size.max_element() < super::super::particles::NEAR_EYE_BROAD);
            assert!(flake.pos.xz().distance(foot.xz()) > 8.0, "on the lens");
            assert!((0.0..=FALLS[1].height).contains(&(flake.pos.y - foot.y)));
        }
        let ahead = here.iter().filter(|f| f.pos.x > foot.x).count();
        assert!(ahead > here.len() * 8 / 10, "most of it is in view");
        // Some of it is above the eye, which stands about 17 up.
        assert!(here.iter().filter(|f| f.pos.y - foot.y > 20.0).count() > 40);
        // A step leaves the flakes where they hang.
        let mut step = flakes(foot + Vec3::X, 4.0);
        step.retain(|p| p.stretch.is_some());
        let stayed = |f: &&Particle| here.iter().any(|h| h.pos.distance(f.pos) < 1e-2);
        assert!(step.iter().filter(stayed).count() > step.len() * 8 / 10);
    }

    #[test]
    fn a_storm_needs_its_zone_in_view() {
        let mut open = world(FogView::default(), 300.0);
        open.run_system_once(storms).unwrap();
        let (particles, decals) = counts(&open);
        assert!(particles > 100, "a storm cell is dense: {particles}");
        assert_eq!(decals, STORM_SHADES as usize, "the cell's ground shade");
        assert!(particles <= (STORM_STREAKS + STORM_HAZE + STORM_RIM) as usize);
        assert!(particles <= 256, "one emitter's budget");

        let mut seat = world(restricted(), 300.0);
        seat.run_system_once(storms).unwrap();
        assert_eq!(counts(&seat), (0, 0));

        let mut clear = world(FogView::default(), 700.0);
        clear.run_system_once(storms).unwrap();
        assert_eq!(counts(&clear), (0, 0), "no weather, no storm");
    }

    #[test]
    fn a_seat_draws_only_the_weather_it_observed() {
        use crate::seat::model::SeatFrame;
        // The track has a storm over zone 1; the seat's own observation
        // does not, so the seat view draws none.
        let mut unseen = world(FogView::default(), 300.0);
        let mut frames = SeatFrames::default();
        frames.push(SeatFrame {
            tick: 100,
            ..default()
        });
        unseen.insert_resource(frames);
        unseen.run_system_once(storms).unwrap();
        assert_eq!(counts(&unseen), (0, 0));

        let mut seen = world(FogView::default(), 300.0);
        let mut frames = SeatFrames::default();
        let mut frame = SeatFrame {
            tick: 100,
            ..default()
        };
        frame.weather.insert(1);
        frames.push(frame);
        seen.insert_resource(frames);
        seen.run_system_once(storms).unwrap();
        assert!(counts(&seen).0 > 100, "the storm the seat stands in");
    }

    #[test]
    fn blown_snow_runs_with_one_wind_and_is_never_a_ruled_field() {
        // Every piece runs within a few degrees of the one wind, so its
        // direction reads; dashes vary widely in length and are mixed
        // with flecks, so they never hatch into speed lines.
        let mut w = world(FogView::default(), 300.0);
        w.run_system_once(storms).unwrap();
        let buffer = w.resource::<FxBuffer>();
        let dir = wind_dir();
        let blown: Vec<&Particle> = buffer
            .particles
            .iter()
            .filter(|p| p.stretch.is_some())
            .collect();
        assert!(blown.len() > 40);
        for p in &blown {
            let heading = p.stretch.unwrap();
            let flat = Vec2::new(heading.x, heading.z).normalize();
            assert!(flat.dot(dir) > 0.99, "off the wind: {flat:?}");
            assert!(heading.y < 0.0, "driven snow falls");
        }
        let dashes: Vec<f32> = blown
            .iter()
            .filter(|p| p.cell == atlas::STREAK)
            .map(|p| p.size.y)
            .collect();
        let flecks = blown.len() - dashes.len();
        assert!(flecks * 4 > blown.len(), "flecks among the dashes");
        let longest = dashes.iter().copied().fold(0.0, f32::max);
        let shortest = dashes.iter().copied().fold(f32::MAX, f32::min);
        assert!(longest > shortest * 2.5, "{shortest} to {longest}");
    }

    #[test]
    fn pollution_needs_its_zone_in_view() {
        let mut open = world(FogView::default(), 300.0);
        open.run_system_once(pollution).unwrap();
        assert!(counts(&open).1 >= 10, "a stained zone");

        let mut seat = world(restricted(), 300.0);
        seat.run_system_once(pollution).unwrap();
        assert_eq!(counts(&seat), (0, 0));
    }

    #[test]
    fn source_spread_and_cleanup_draw_differently() {
        assert_eq!(trend(0.6, 0.3), Trend::Source);
        assert_eq!(trend(0.21, 0.20), Trend::Spread);
        assert_eq!(trend(0.1, 0.6), Trend::Steady, "decay is not a cleanup");
        assert_eq!(trend(0.4, 0.4), Trend::Steady);
        // Rising fast at tick 130: a plume. Steady at tick 300: the stain
        // alone. Falling by itself at tick 520: still no ring. The cleanup
        // event at tick 700: one ring and glints, once.
        let rings = |tick: f32| {
            let mut w = world(FogView::default(), tick);
            w.run_system_once(pollution).unwrap();
            let rings = w
                .resource::<FxBuffer>()
                .decals
                .iter()
                .filter(|d| d.cell == atlas::SHOCK_RING)
                .count();
            let glints = w
                .resource::<FxBuffer>()
                .particles
                .iter()
                .filter(|p| p.cell == atlas::GLINT)
                .count();
            (rings, glints, counts(&w).0)
        };
        let (_, _, source) = rings(130.0);
        let (steady_rings, _, smog) = rings(300.0);
        assert!(
            smog > 0 && smog <= SMOG_PUFFS as usize,
            "a steady stain has only smog"
        );
        assert!(source > smog + 5, "a plume at the source");
        assert_eq!(steady_rings, 0);
        assert_eq!(rings(520.0).0, 0, "natural decay draws no cleanup ring");
        assert_eq!(rings(520.0).1, 0, "natural decay lifts no glints");
        assert_eq!(rings(698.0).0, 0, "nothing before the event");
        let (ring, glints, _) = rings(725.0);
        assert_eq!(ring, 2, "the cleanup ring and its trailing edge");
        assert!(glints > 3, "glints lift off the stain behind the ring");
        let after = 700.0 + CLEANUP_BEAT * 60.0 + 2.0;
        assert_eq!(rings(after), (0, 0, 0), "one beat, then it is over");
    }

    #[test]
    fn corruption_cues_grow_with_the_stage_and_a_cordon_marks_quarantine() {
        use crate::worldstate::Stage;
        let cues = |stage, quarantined| {
            let mut buffer = FxBuffer::default();
            status_cues(&mut buffer, 2, Vec3::ZERO, 1.0, stage, quarantined, 3.0);
            (buffer.particles.len(), buffer.decals.len())
        };
        assert_eq!(
            cues(Stage::Clean, false),
            (0, 0),
            "a clean scientist has no cue"
        );
        let mimic = cues(Stage::Mimic, false);
        let sabotage = cues(Stage::Sabotage, false);
        let assimilated = cues(Stage::Assimilated, false);
        assert_eq!(mimic.1, 1);
        assert!(0 < mimic.0 && mimic.0 < sabotage.0 && sabotage.0 < assimilated.0);
        let held = cues(Stage::Clean, true);
        assert_eq!(held, (8, 1), "a ring and its posts");
    }

    #[test]
    fn a_restricted_view_never_learns_a_stage_from_the_stream() {
        // The stream says scientist 0 is assimilated; `View::open` is what
        // the status emitter reads, and it answers only with no fog.
        let mut replay = Replay::default();
        let mut extras = WorldExtras::default();
        extras.agents.push(crate::worldstate::AgentExtra {
            stage: crate::worldstate::Stage::Assimilated,
            quarantined_until: Some(900),
            ..default()
        });
        replay.world.push(0, extras);
        let open = FogView::default();
        assert!(View::new(&replay, None, &open).open(10.0).is_some());
        let fog = restricted();
        assert!(View::new(&replay, None, &fog).open(10.0).is_none());
        let mut frames = SeatFrames::default();
        frames.push(crate::seat::model::SeatFrame::default());
        assert!(
            View::new(&replay, Some(&frames), &open)
                .open(10.0)
                .is_none()
        );
    }

    fn fogged_seat_view() -> FogView {
        let mut fog = FogView {
            on: true,
            focus: Some(0),
            ..default()
        };
        fog.zones.insert(0, FogState::InView);
        fog.zones.insert(1, FogState::InView);
        fog
    }

    fn seat_frame(tick: u64, zone_one: Option<f32>) -> crate::seat::model::SeatFrame {
        let mut f = crate::seat::model::SeatFrame {
            tick,
            fogged: true,
            ..default()
        };
        f.zones.insert(0, FogState::InView);
        match zone_one {
            Some(level) => {
                f.zones.insert(1, FogState::InView);
                f.pollution.insert(1, level);
            }
            None => {
                f.zones.insert(1, FogState::Remembered);
            }
        }
        f
    }

    #[test]
    fn a_surge_draws_only_where_observed_activity_outruns_the_thaw() {
        let draw = |thaw: f32, bio: f32, seen: bool| {
            let mut w = world(fogged_seat_view(), 200.0);
            if !seen {
                w.resource_mut::<FogView>()
                    .zones
                    .insert(1, FogState::Remembered);
            }
            let mut replay = Replay {
                map: w.resource::<ReplayRes>().map.clone(),
                ..default()
            };
            for tick in [0, 100, 200] {
                replay.push_frame(Frame {
                    tick,
                    zones: Some(vec![crate::replay::ZoneFrame {
                        id: 1,
                        terrain: "thawed".into(),
                        thaw,
                        bio,
                    }]),
                    ..default()
                });
            }
            w.insert_resource(ReplayRes(replay));
            w.insert_resource(SeatFrames(vec![seat_frame(0, seen.then_some(0.0))]));
            w.run_system_once(surges).unwrap();
            counts(&w)
        };
        // Full thaw is naturally lively, so that alone is no surge.
        assert_eq!(draw(1.0, 1.0, true), (0, 0));
        assert_eq!(draw(0.85, 0.5, true), (0, 0));
        assert_eq!(draw(0.5, 0.6, false), (0, 0), "out of sight");
        let (particles, decals) = draw(0.5, 0.6, true);
        assert_eq!(
            (particles, decals),
            (SURGE_MIST as usize, SURGE_STAINS as usize)
        );
    }

    #[test]
    fn a_seat_draws_no_plume_for_a_zone_it_has_just_sighted() {
        let plume = |frames: Vec<crate::seat::model::SeatFrame>| {
            let mut w = world(fogged_seat_view(), 130.0);
            w.insert_resource(SeatFrames(frames));
            w.run_system_once(pollution).unwrap();
            counts(&w).0
        };
        // First sighted at tick 100 already at 0.6: a stain and smog only.
        let sighted = plume(vec![seat_frame(0, None), seat_frame(100, Some(0.6))]);
        // Watched clean at tick 0 and dirty at 100: it is climbing.
        let watched = plume(vec![seat_frame(0, Some(0.0)), seat_frame(100, Some(0.6))]);
        assert!(
            sighted > 0 && sighted <= SMOG_PUFFS as usize,
            "a sighted stain has only smog: {sighted}"
        );
        assert!(watched > sighted + 5, "a watched rise plumes: {watched}");
    }

    #[test]
    fn cleanup_found_after_returning_has_no_transition_beat() {
        let render = |watched: bool, event: bool| {
            let mut w = world(fogged_seat_view(), 32.0);
            let mut replay = w.resource_mut::<ReplayRes>();
            replay.register::<crate::worldstate::History>();
            for tick in [0, 10, 20, 30] {
                replay.push_frame(Frame {
                    tick,
                    events: if event && tick == 20 {
                        vec![crate::replay::EventFrame {
                            tick: Some(20),
                            effect: Some("pollution_cleanup".into()),
                            zones: vec![1],
                            ..default()
                        }]
                    } else {
                        vec![]
                    },
                    ..default()
                });
            }
            w.insert_resource(SeatFrames(vec![
                seat_frame(0, Some(0.8)),
                seat_frame(10, if watched { Some(0.8) } else { None }),
                seat_frame(20, if watched { Some(0.1) } else { None }),
                seat_frame(30, Some(0.1)),
            ]));
            w.run_system_once(pollution).unwrap();
            counts(&w)
        };
        assert_eq!(render(false, true), render(false, false));
        assert_ne!(
            render(true, true),
            render(true, false),
            "a watched cleanup still plays"
        );
    }

    /// A world with one field station at (60, 0) whose recorded health is
    /// `hp` per frame tick, None where the frame does not list it.
    fn structure_world(hps: &[(u64, Option<f32>)], tick: f32, seat: bool) -> World {
        let mut w = world(FogView::default(), tick);
        let mut replay = Replay {
            map: w.resource::<ReplayRes>().map.clone(),
            ..default()
        };
        replay.register::<crate::worldstate::History>();
        for (t, hp) in hps {
            replay.push_frame(Frame {
                tick: *t,
                structures: hp
                    .map(|hp| crate::replay::StructureFrame {
                        id: 3,
                        kind: "field_station".into(),
                        x: 60.0,
                        y: 0.0,
                        hp,
                        op: true,
                    })
                    .into_iter()
                    .collect(),
                ..default()
            });
        }
        w.insert_resource(ReplayRes(replay));
        if seat {
            w.insert_resource(SeatFrames(vec![crate::seat::model::SeatFrame {
                tick: 0,
                ..default()
            }]));
        }
        w
    }

    fn structure_bits(mut w: World) -> Vec<u32> {
        w.run_system_once(structures).unwrap();
        let buffer = w.resource::<FxBuffer>();
        buffer
            .particles
            .iter()
            .flat_map(|p| [p.pos.x, p.pos.y, p.pos.z, p.color.alpha])
            .chain(buffer.decals.iter().flat_map(|d| [d.radius, d.color.alpha]))
            .map(f32::to_bits)
            .collect()
    }

    #[test]
    fn a_structure_back_in_range_plays_no_build_or_blow() {
        // Seen whole at 10, out of the seat's range from 20 to 40 while it
        // was hit, and seen again at 50: drawn as damaged, with no beat.
        let gap = [
            (0, None),
            (10, Some(1.0)),
            (20, None),
            (40, None),
            (50, Some(0.4)),
        ];
        // Always seen at 0.4: the same steady damage and nothing else.
        let steady = [
            (0, None),
            (10, Some(0.4)),
            (20, Some(0.4)),
            (40, Some(0.4)),
            (50, Some(0.4)),
        ];
        // Watched whole up to 40 and hit at 50: the blow plays.
        let watched = [
            (0, None),
            (10, Some(1.0)),
            (20, Some(1.0)),
            (40, Some(1.0)),
            (50, Some(0.4)),
        ];
        let at = 52.0;
        let came_back = structure_bits(structure_world(&gap, at, true));
        assert_eq!(
            came_back,
            structure_bits(structure_world(&steady, at, true))
        );
        assert!(structure_bits(structure_world(&watched, at, true)).len() > came_back.len() + 8);
        // First sighted at 10, mid-recording, with nobody building: no
        // dust ring.
        let sighted = [(0, None), (10, Some(1.0))];
        let whole = [(0, Some(1.0)), (10, Some(1.0))];
        assert_eq!(
            structure_bits(structure_world(&sighted, 12.0, true)),
            structure_bits(structure_world(&whole, 12.0, true)),
        );
    }

    #[test]
    fn world_only_frames_carry_no_readout_rings() {
        let mut replay = Replay {
            map: world(FogView::default(), 0.0)
                .resource::<ReplayRes>()
                .map
                .clone(),
            ..default()
        };
        let mut extras = WorldExtras::default();
        extras.zones.insert(
            1,
            ZoneExtra {
                leviathan: true,
                noise: 9.0,
                ..default()
            },
        );
        extras.agents.push(crate::worldstate::AgentExtra {
            stage: crate::worldstate::Stage::Sabotage,
            quarantined_until: Some(900),
            ..default()
        });
        replay.world.push(0, extras);
        let run = |world_only: bool| {
            let mut w = world(FogView::default(), 300.0);
            w.insert_resource(ReplayRes(replay.clone()));
            if world_only {
                // What `devtools::WorldOnlyPlugin` inserts.
                let mut app = App::new();
                app.add_plugins(crate::devtools::WorldOnlyPlugin);
                let flag = *app.world().resource::<super::super::WorldOnlyFrame>();
                assert!(flag.0);
                w.insert_resource(flag);
            }
            w.spawn((
                crate::art::iso_world::IsoAgent::for_test(0),
                Transform::from_scale(Vec3::splat(crate::art::iso_world::SCIENTIST_ROOT_SCALE)),
                Visibility::Inherited,
            ));
            w.run_system_once(zone_noise).unwrap();
            w.run_system_once(scientist_status).unwrap();
            counts(&w)
        };
        let (particles, decals) = run(false);
        assert!(particles > 0 && decals >= 3, "rings, blight and cordon");
        assert_eq!(run(true), (0, 0), "a world-only frame carries none");
    }

    #[test]
    fn a_fogged_view_draws_a_public_quarantine_but_no_stage() {
        let mut replay = Replay {
            map: world(FogView::default(), 0.0)
                .resource::<ReplayRes>()
                .map
                .clone(),
            ..default()
        };
        let mut extras = WorldExtras::default();
        extras.agents.push(crate::worldstate::AgentExtra {
            stage: crate::worldstate::Stage::Assimilated,
            quarantined_until: Some(900),
            ..default()
        });
        replay.world.push(0, extras);
        let mut w = world(restricted(), 300.0);
        w.insert_resource(ReplayRes(replay));
        w.spawn((
            crate::art::iso_world::IsoAgent::for_test(0),
            Transform::from_scale(Vec3::splat(crate::art::iso_world::SCIENTIST_ROOT_SCALE)),
            Visibility::Inherited,
        ));
        w.run_system_once(scientist_status).unwrap();
        assert_eq!(counts(&w), (8, 1), "the cordon alone");
    }

    #[test]
    fn playing_through_lands_where_a_jump_does() {
        // The emitters run every tick from 0 in one world, against a fresh
        // world jumped straight to the end: the same effects.
        let step = |w: &mut World, tick: f32| -> Vec<u32> {
            w.resource_mut::<Playback>().tick = tick;
            *w.resource_mut::<FxClock>() = FxClock {
                t: tick / 60.0,
                rate: 60.0,
                fast: false,
                sun: Vec3::Y,
                pull_back: 1.0,
            };
            w.run_system_once(super::super::particles::clear_buffer)
                .unwrap();
            w.run_system_once(storms).unwrap();
            w.run_system_once(pollution).unwrap();
            w.run_system_once(structures).unwrap();
            w.run_system_once(zone_noise).unwrap();
            let buffer = w.resource::<FxBuffer>();
            buffer
                .particles
                .iter()
                .flat_map(|p| [p.pos.x, p.pos.y, p.pos.z, p.size.x, p.color.alpha])
                .chain(
                    buffer
                        .decals
                        .iter()
                        .flat_map(|d| [d.center.x, d.center.y, d.radius, d.color.alpha]),
                )
                .map(f32::to_bits)
                .collect()
        };
        for end in [130.0, 725.0] {
            let mut played = world(FogView::default(), 0.0);
            let mut last = Vec::new();
            let mut tick = 0.0;
            while tick <= end {
                last = step(&mut played, tick);
                tick += 7.0;
            }
            let reached = tick - 7.0;
            let mut jumped = world(FogView::default(), 0.0);
            assert!(!last.is_empty());
            assert_eq!(step(&mut jumped, reached), last, "at tick {reached}");
        }
    }

    #[test]
    fn storms_and_stains_are_a_function_of_the_tick() {
        let bits = |tick: f32| {
            let mut w = world(FogView::default(), tick);
            w.run_system_once(storms).unwrap();
            w.run_system_once(pollution).unwrap();
            let buffer = w.resource::<FxBuffer>();
            buffer
                .particles
                .iter()
                .flat_map(|p| [p.pos.x, p.pos.y, p.pos.z, p.color.alpha])
                .chain(
                    buffer
                        .decals
                        .iter()
                        .flat_map(|d| [d.center.x, d.center.y, d.radius, d.color.alpha]),
                )
                .map(f32::to_bits)
                .collect::<Vec<_>>()
        };
        assert_eq!(bits(250.0), bits(250.0));
        assert_ne!(bits(250.0), bits(251.0));
    }
}
