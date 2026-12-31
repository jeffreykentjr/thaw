//! Ambient and state-driven particles: falling snow and spindrift, vent
//! steam, flood foam, footstep puffs and fauna impact dust.
//!
//! Snow is weather, not state, and falls everywhere. Everything else reads
//! replay state through the same checks as the object it belongs to: steam
//! needs its vent node in view, foam its flooded zone in view, footsteps a
//! visible scientist, and dust a visible animal or a strike this view saw.

use bevy::prelude::*;

use crate::art::iso_effects::{agent_visible, node_contact};
use crate::art::iso_surface::{flood_shore, visible_ground_height};
use crate::art::props::NodeLooks;
use crate::art::regions::{self, Biome, Region};
use crate::art::weather::vent_strength;
use crate::camera::CameraRig;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::seat::SeatRes;

use super::atlas;
use super::beats::dust_ring;
use super::particles::{FxBuffer, Particle, hash, hash3, stream};
use super::{FxClock, FxSettings, tick_rate};

/// Snow falls through a world-anchored lattice of tiles this wide.
const SNOW_TILE: f32 = 90.0;
/// First person: how far round the eye snow falls, and the flake size.
const EGO_SNOW_REACH: f32 = 130.0;
const EGO_SNOW_SIZE: f32 = 0.7;
/// First person: no flake falls within `EGO_SNOW_CLEAR` of the eye (on the
/// ground), and flakes fade in out to `EGO_SNOW_FULL`. A flake a unit from
/// the lens would be hundreds of pixels long, a streak across the frame.
const EGO_SNOW_CLEAR: f32 = 10.0;
const EGO_SNOW_FULL: f32 = 24.0;
/// Flakes per tile at density 1.
const SNOW_PER_TILE: u32 = 12;
/// At most this many flakes in view, however far the camera pulls back.
const SNOW_MAX: f32 = 1200.0;
/// The column the flakes fall through, world units.
const SNOW_TOP: f32 = 70.0;
const SNOW_BOTTOM: f32 = -12.0;
/// Wind across the map, world units a second.
pub(super) const WIND: Vec2 = Vec2::new(7.0, 3.0);

pub(super) fn known_regions(replay: &ReplayRes, fog: &FogView) -> Vec<Region> {
    regions::regions(replay)
        .into_iter()
        .filter(|r| regions::region_known(fog, r.zone))
        .collect()
}

pub(super) fn in_view(fog: &FogView, zone: u32) -> bool {
    !fog.on || fog.zones.get(&zone) == Some(&FogState::InView)
}

/// Snow over the visible part of the map, and low spindrift over the ice.
pub(super) fn snow(
    rig: Res<CameraRig>,
    settings: Res<FxSettings>,
    clock: Res<FxClock>,
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    mut buffer: ResMut<FxBuffer>,
) {
    if settings.snow <= 0.0 {
        return;
    }
    let t = clock.t;
    // World extent of the view: the orthographic half size, projected on
    // the ground, with a margin for flakes that drift in.
    // First person: the snow falls round the eye (the rig's center is on
    // the followed scientist), out to where the flakes are too small to
    // see.
    let ego = rig.mode.is_ego();
    let half = if ego {
        Vec2::splat(EGO_SNOW_REACH)
    } else {
        rig.area_half * rig.scale * 1.9 + Vec2::splat(SNOW_TILE)
    };
    let reach = half.x.max(half.y);
    let center = if ego { rig.area_center() } else { rig.center };
    let lo = ((center - Vec2::splat(reach)) / SNOW_TILE).floor();
    let hi = ((center + Vec2::splat(reach)) / SNOW_TILE).ceil();
    // Keep the flake count bounded when the whole map is in view; flakes
    // grow with the zoom instead so the density still reads.
    let tiles = ((hi.x - lo.x) * (hi.y - lo.y)).max(1.0);
    let per_tile = ((SNOW_PER_TILE as f32 * settings.snow)
        .min(SNOW_MAX / tiles)
        .round() as u32)
        .max(2);
    let size = if ego {
        EGO_SNOW_SIZE
    } else {
        0.9 + rig.scale * 2.2
    };
    // Snow blows only over ice: not through vents, the moss hollow or the
    // camp. Zone regions are public map geometry.
    let bare: Vec<(Vec2, f32)> = regions::regions(&replay)
        .into_iter()
        .filter(|r| matches!(r.biome, Biome::VentField | Biome::MossHollow | Biome::Camp))
        .map(|r| (r.center, r.radius * 1.15))
        .collect();
    for ty in lo.y as i32..hi.y as i32 {
        for tx in lo.x as i32..hi.x as i32 {
            let tile = Vec2::new(tx as f32, ty as f32) * SNOW_TILE;
            let key = (tx as u32).wrapping_mul(73_856_093) ^ (ty as u32).wrapping_mul(19_349_663);
            for i in 0..per_tile {
                let fall = 5.0 + 4.0 * hash3(key, i, 1);
                let span = SNOW_TOP - SNOW_BOTTOM;
                let y = SNOW_TOP - (t * fall + hash3(key, i, 2) * span).rem_euclid(span);
                let wobble = (t * (0.7 + hash3(key, i, 3)) + i as f32).sin() * 2.2;
                let drift = WIND * t + Vec2::new(wobble, wobble * 0.4);
                let local = (Vec2::new(hash3(key, i, 4), hash3(key, i, 5)) * SNOW_TILE + drift)
                    .rem_euclid(Vec2::splat(SNOW_TILE));
                let p = tile + local;
                if bare.iter().any(|(c, r)| c.distance(p) < *r) {
                    continue;
                }
                let mut fade = ((y - SNOW_BOTTOM) / 10.0).clamp(0.0, 1.0);
                if ego {
                    fade *= ego_snow_fade(center.distance(p));
                    if fade <= 0.0 {
                        continue;
                    }
                }
                // Fine streaks blown along the wind, sparse and faint.
                let blow = Vec3::new(WIND.x * 2.6, -fall, WIND.y * 2.6);
                buffer.particles.push(
                    Particle::new(
                        Vec3::new(p.x, y, p.y),
                        size * (0.35 + 0.25 * hash3(key, i, 6)),
                        LinearRgba::rgb(0.94, 0.97, 1.0).with_alpha(0.14 * fade),
                        atlas::STREAK,
                    )
                    .stretched(blow, size * (0.8 + 0.5 * hash3(key, i, 7))),
                );
            }
        }
    }
    // Spindrift: wisps skimming the ice fields this view knows.
    let known = known_regions(&replay, &fog);
    for region in known
        .iter()
        .filter(|r| r.biome == Biome::IceSheet || r.biome == Biome::CrystalField)
    {
        let seed = region.zone.wrapping_mul(0x2545_f491);
        stream(1.3, 2.6, t + hash(seed) * 10.0, |i, age| {
            let angle = hash3(seed, i, 1) * std::f32::consts::TAU;
            let r = region.radius * hash3(seed, i, 2).sqrt();
            let start = region.center + Vec2::from_angle(angle) * r;
            let p = start + WIND.normalize() * 30.0 * age;
            let ground = visible_ground_height(start, &known, &replay);
            let alpha = (age * std::f32::consts::PI).sin() * 0.38;
            buffer.particles.push(
                Particle::new(
                    Vec3::new(p.x, ground + 1.2 + age * 1.5, p.y),
                    9.0 + 6.0 * age,
                    LinearRgba::rgb(0.9, 0.95, 1.0).with_alpha(alpha),
                    atlas::WISP,
                )
                .stretched(Vec3::new(WIND.x, 0.0, WIND.y), 4.0 + 2.0 * age),
            );
        });
    }
}

/// First person: how much of a flake this far from the eye (on the ground)
/// draws, 0 inside `EGO_SNOW_CLEAR`, rising smoothly to 1 at `EGO_SNOW_FULL`.
fn ego_snow_fade(distance: f32) -> f32 {
    let t = ((distance - EGO_SNOW_CLEAR) / (EGO_SNOW_FULL - EGO_SNOW_CLEAR)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Steam from every vent node in view, stronger on a full vent.
pub(super) fn vent_steam(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    looks: Res<NodeLooks>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
) {
    if clock.fast {
        return;
    }
    let known = known_regions(&replay, &fog);
    for node in replay
        .map
        .resources
        .iter()
        .filter(|n| n.resource_type == "geothermal_ore")
    {
        let Some((_, p)) = node_contact(node.id, &replay, &fog) else {
            continue;
        };
        let strength = looks.0.get(&node.id).map_or(0.0, |(look, alpha)| {
            vent_strength(look.stage) * (1.0 - look.ice) * (1.0 - look.wither) * alpha
        });
        if strength < 0.08 {
            continue;
        }
        let origin = Vec3::new(p.x, ground_near(p, 4.0, &known, &replay) + 1.5, p.y);
        let seed = (node.id as u32).wrapping_mul(0x9e37_79b9);
        steam_column(&mut buffer, origin, seed, &clock, strength);
    }
}

/// One lit steam column (art bible section 8, vent): a narrow emitter
/// rising about 1.5 su at the follow and seat cameras and 2.2 su at the full
/// map, where a vent should be a landmark, 3-6 s particle life. The lower third is dense (alpha .5 to .58), so
/// the core reads as opaque white steam, and it thins to nothing at the top,
/// each puff widening no more than 1.5x. Lit from the key light: most of the
/// column lerps to #F5EEDD and adds light, the shade token only on the far
/// flank, so it reads as lit steam over dark rock and stays brighter than
/// the snow on its sun side. Pulled back, the column is a little wider so it
/// still reads. A fuller vent is a little denser, never wider.
pub(super) fn steam_column(
    buffer: &mut FxBuffer,
    origin: Vec3,
    seed: u32,
    clock: &FxClock,
    strength: f32,
) {
    const LIFE: f32 = 4.5;
    let (t, sun, grow) = (clock.t, clock.sun, clock.pull_back);
    let full = ((grow - 1.0) / (super::MAX_PULL_BACK - 1.0)).clamp(0.0, 1.0);
    let height = 18.6 * (1.5 + 0.7 * full);
    let wide = grow.sqrt();
    stream(
        8.0 + 4.0 * strength,
        LIFE,
        t + hash(seed) * 20.0,
        |i, age| {
            let lateral = Vec2::new(hash3(seed, i, 1) - 0.5, hash3(seed, i, 2) - 0.5)
                * (1.1 + 1.7 * age)
                * wide;
            let wind = WIND * 0.25 * age * LIFE;
            let offset = Vec3::new(
                lateral.x + wind.x,
                height * age.powf(0.85),
                lateral.y + wind.y,
            );
            // 0.6 to 1.4x per puff, so the column has a billowed edge.
            let size = 4.6 * (0.6 + 0.8 * hash3(seed, i, 4)) * (1.0 + 0.5 * age) * wide;
            let base = 0.5 + 0.08 * strength;
            // In fast, dense through the lower third, then gone by the top.
            let thin = 1.0 - ((age - 0.33) / 0.67).clamp(0.0, 1.0);
            let alpha = base * (age * 8.0).min(1.0) * thin * thin.sqrt();
            let across = Vec3::new(lateral.x, 0.0, lateral.y);
            let color = super::plume_color(across, sun);
            let lit = (0.5
                + 0.5
                    * across
                        .normalize_or_zero()
                        .dot(Vec3::new(sun.x, 0.0, sun.z).normalize_or_zero()))
            .clamp(0.0, 1.0);
            buffer.particles.push(
                Particle::new(
                    origin + offset,
                    size,
                    color.with_alpha(alpha),
                    atlas::smoke(age),
                )
                .glow(0.6 * lit)
                .spin(hash3(seed, i, 3) * 6.0 + age * 0.8)
                .clear_of_actors(),
            );
        },
    );
}

/// Foam breaking along the shore of each flooded zone in view.
pub(super) fn flood_foam(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
) {
    flooded_routes(&replay, pb.tick, &fog, clock.t, &mut buffer);
    let Some(zones) = replay.try_frame(pb.tick).and_then(|f| f.zones.as_ref()) else {
        return;
    };
    for region in regions::regions(&replay) {
        let flooded = zones
            .iter()
            .any(|z| z.id == region.zone && z.terrain == "flooded");
        if !flooded || !in_view(&fog, region.zone) {
            continue;
        }
        let seed = region.zone.wrapping_mul(0x68e3_1da4);
        let rate = region.radius * 0.45;
        stream(rate, 2.2, clock.t, |i, age| {
            let angle = hash3(seed, i, 1) * std::f32::consts::TAU;
            let inset = 0.86 + 0.12 * hash3(seed, i, 2);
            let shore = flood_shore(&region, angle, inset);
            let bob = (age * std::f32::consts::PI).sin();
            buffer.particles.push(
                Particle::new(
                    shore + Vec3::Y * (0.3 + 0.3 * bob),
                    3.5 + 3.0 * hash3(seed, i, 3),
                    LinearRgba::rgb(0.9, 0.97, 1.0).with_alpha(0.4 * bob),
                    atlas::foam(age),
                )
                .spin(angle),
            );
        });
        // Glints on the open water.
        stream(rate * 0.4, 0.8, clock.t, |i, age| {
            let angle = hash3(seed, i, 11) * std::f32::consts::TAU;
            let r = 0.75 * hash3(seed, i, 12).sqrt();
            let p = flood_shore(&region, angle, r);
            let a = (age * std::f32::consts::PI).sin();
            buffer.particles.push(
                Particle::new(
                    p + Vec3::Y * 0.4,
                    1.6,
                    LinearRgba::rgb(1.2, 1.4, 1.6).with_alpha(a),
                    atlas::GLINT,
                )
                .glow(1.0),
            );
        });
    }
}

/// Foam drifting along a flooded route, in view when either end's zone
/// is, as the sim's route visibility rule has it.
fn flooded_routes(replay: &ReplayRes, tick: f32, fog: &FogView, t: f32, buffer: &mut FxBuffer) {
    let Some(states) = replay.try_frame(tick).and_then(|f| f.routes.as_ref()) else {
        return;
    };
    let known = known_regions(replay, fog);
    let end_in_view = |p: Vec2| {
        replay
            .map
            .zones
            .iter()
            .find(|z| Vec2::new(z.x, z.y).distance(p) < 1.0)
            .is_none_or(|z| in_view(fog, z.id))
    };
    for route in &replay.map.routes {
        let Some(id) = route.id else {
            continue;
        };
        if !states.iter().any(|r| r.id == id && r.terrain == "flooded") {
            continue;
        }
        let (a, b) = (Vec2::from(route.a), Vec2::from(route.b));
        if !end_in_view(a) && !end_in_view(b) {
            continue;
        }
        let seed = id.wrapping_mul(0x3c6e_f372);
        let length = a.distance(b);
        stream(length * 0.08, 2.4, t, |i, age| {
            let along = hash3(seed, i, 1);
            let side = (hash3(seed, i, 2) - 0.5) * 5.0;
            let dir = (b - a).normalize_or_zero();
            let p = a.lerp(b, along) + Vec2::new(-dir.y, dir.x) * side + dir * 3.0 * age;
            let ground = visible_ground_height(p, &known, replay);
            let bob = (age * std::f32::consts::PI).sin();
            buffer.particles.push(
                Particle::new(
                    Vec3::new(p.x, ground + 0.6, p.y),
                    2.5 + 2.5 * hash3(seed, i, 3),
                    LinearRgba::rgb(0.9, 0.97, 1.0).with_alpha(0.3 * bob),
                    atlas::foam(age),
                )
                .spin(hash3(seed, i, 4) * 6.0),
            );
        });
    }
}

/// Puffs of snow at the feet of walking scientists this view can see.
pub(super) fn footsteps(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<SeatRes>>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
) {
    if clock.fast {
        return;
    }
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let known = known_regions(&replay, &fog);
    for k in 0..replay.episode.agent_count {
        let Some(now) = replay.agent_position(k, pb.tick) else {
            continue;
        };
        if !agent_visible(k, seat, &fog, Some(now)) {
            continue;
        }
        let seed = (k as u32 + 1).wrapping_mul(0x27d4_eb2d);
        stream(4.0, 0.8, clock.t, |i, age| {
            let birth = (clock.t - age * 0.8) * clock.rate;
            // Only steps taken while walking.
            let Some(frame) = replay.try_frame(birth) else {
                return;
            };
            let walking = frame
                .agents
                .get(k)
                .is_some_and(|a| crate::art::actors::verb(&a.action) == "move");
            let (Some(a), Some(b)) = (
                replay.agent_position(k, birth),
                replay.agent_position(k, (birth + 4.0).min(pb.tick)),
            ) else {
                return;
            };
            if !walking || a.distance(b) < 0.02 {
                return;
            }
            let at = crate::agents::visual_position(&replay, &fog, k, birth, a);
            let side = if i % 2 == 0 { 1.0 } else { -1.0 };
            let dir = (b - a).normalize_or_zero();
            let foot = at + Vec2::new(-dir.y, dir.x) * side * 1.2;
            let ground = visible_ground_height(foot, &known, &replay);
            buffer.particles.push(
                Particle::new(
                    Vec3::new(foot.x, ground + 0.8 + age * 1.2, foot.y),
                    2.2 + 3.0 * age,
                    super::beats::SNOW_DUST.with_alpha(0.5 * (1.0 - age)),
                    atlas::dust(age),
                )
                .spin(hash3(seed, i, 1) * 6.0),
            );
        });
    }
}

/// Dust where a visible animal charges, and a burst where a strike landed.
pub(super) fn fauna_dust(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<SeatRes>>,
    history: Res<crate::art::beasts::FaunaHistory>,
    clock: Res<FxClock>,
    mut buffer: ResMut<FxBuffer>,
) {
    if clock.fast {
        return;
    }
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let known = known_regions(&replay, &fog);
    for f in &frame.fauna {
        if fog.fauna_hidden(f.id) || f.kind == "leviathan" || f.state != "attacking" {
            continue;
        }
        let p = Vec2::new(f.x, f.y);
        let ground = visible_ground_height(p, &known, &replay);
        let seed = f.id.wrapping_mul(0x1656_67b1);
        stream(7.0, 0.6, clock.t, |i, age| {
            let angle = hash3(seed, i, 1) * std::f32::consts::TAU;
            let q = p + Vec2::from_angle(angle) * (2.0 + 5.0 * age);
            buffer.particles.push(
                Particle::new(
                    Vec3::new(q.x, ground + 1.0 + 2.0 * age, q.y),
                    3.0 + 4.0 * age,
                    LinearRgba::rgb(0.78, 0.76, 0.74).with_alpha(0.6 * (1.0 - age)),
                    atlas::dust(age),
                )
                .spin(angle),
            );
        });
    }
    // Strike history comes from the full log. A focused fog view cannot
    // prove the strike was in sight when it happened; the old impact ring
    // followed the same rule.
    if fog.on && fog.focus.is_some() {
        return;
    }
    let seat = seat.as_ref().and_then(|s| s.seat()).map(|s| s as usize);
    let tick = pb.tick.max(0.0) as u64;
    let rate = tick_rate(&replay.episode);
    for strike in history
        .strikes
        .iter()
        .rev()
        .take_while(|s| (tick.saturating_sub(s.tick) as f32) < rate)
        .filter(|s| s.tick <= tick)
    {
        let Some(p) = replay.agent_position(strike.agent, pb.tick) else {
            continue;
        };
        if !agent_visible(strike.agent, seat, &fog, Some(p)) {
            continue;
        }
        let at = crate::agents::visual_position(&replay, &fog, strike.agent, pb.tick, p);
        let since = (tick - strike.tick) as f32 / rate;
        let ground = visible_ground_height(at, &known, &replay);
        let foot = Vec3::new(at.x, ground, at.y);
        dust_ring(
            &mut buffer,
            strike.tick as u32,
            since,
            foot,
            8,
            1.3,
            super::beats::SNOW_DUST,
        );
        if since < 0.3 {
            let age = since / 0.3;
            buffer.particles.push(
                Particle::new(
                    foot + Vec3::Y * 8.0,
                    10.0 + 8.0 * age,
                    LinearRgba::rgb(4.0, 0.5, 0.25),
                    atlas::burst(age),
                )
                .glow(1.0),
            );
        }
    }
}

/// How long a repelled leviathan's departure plays, in ticks.
const DEPARTURE_TICKS: u64 = 90;

/// A repelled leviathan leaves in a burst of light: an expanding ring of
/// glints and a flash where it hovered. The full log records the exit, so
/// only an unfocused spectator view shows it, as the old ring did.
pub(super) fn departures(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat: Option<Res<SeatRes>>,
    history: Res<crate::art::beasts::FaunaHistory>,
    mut buffer: ResMut<FxBuffer>,
) {
    if seat.is_some() || (fog.on && fog.focus.is_some()) {
        return;
    }
    let tick = pb.tick.max(0.0) as u64;
    let known = known_regions(&replay, &fog);
    for exit in history
        .exits
        .iter()
        .filter(|e| e.repelled && e.tick <= tick && tick - e.tick < DEPARTURE_TICKS)
    {
        let since = (tick - exit.tick) as f32 / tick_rate(&replay.episode);
        let age = (tick - exit.tick) as f32 / DEPARTURE_TICKS as f32;
        let size = crate::art::iso_world::LEVIATHAN_SIZE;
        let at = Vec3::new(
            exit.pos.x,
            visible_ground_height(exit.pos, &known, &replay)
                + crate::art::iso_world::LEVIATHAN_HOVER
                + 10.0 * size * age,
            exit.pos.y,
        );
        let seed = exit.tick as u32 ^ 0x5bd1_e995;
        let cyan = LinearRgba::rgb(0.5, 0.95, 1.0);
        if since < 0.35 {
            buffer.particles.push(
                Particle::new(
                    at,
                    (26.0 + 30.0 * since) * size,
                    cyan * 3.0,
                    atlas::burst(since / 0.35),
                )
                .glow(1.0),
            );
        }
        for i in 0..18 {
            let angle = i as f32 / 18.0 * std::f32::consts::TAU + hash3(seed, i, 1) * 0.3;
            let r = (6.0 + 30.0 * (1.0 - (1.0 - age).powi(3))) * size;
            let p = at
                + Vec3::new(
                    angle.cos() * r,
                    (4.0 * hash3(seed, i, 2) - 6.0 * age) * size,
                    angle.sin() * r,
                );
            buffer.particles.push(
                Particle::new(p, 3.0, (cyan * 3.0).with_alpha(1.0 - age), atlas::GLINT)
                    .glow(1.0)
                    .spin(age * 3.0 + i as f32),
            );
        }
    }
}

/// The pool's reach stays well inside one station footprint, so it warms
/// the vent floor without washing the ridge orange.
const VENT_POOL_RANGE: f32 = 20.0;
const VENT_POOL_LUMENS: f32 = 500_000.0;

/// The warm light pool of one vent field.
#[derive(Component)]
pub(super) struct VentPool {
    zone: u32,
    at: Vec2,
}

pub(super) fn spawn_vent_pools(mut commands: Commands, replay: Res<ReplayRes>) {
    for region in regions::regions(&replay)
        .into_iter()
        .filter(|r| r.biome == Biome::VentField)
    {
        // One pool per vent mouth, where the terrain draws its cracks; a
        // field without a vent node gets one at its center.
        let mut spots: Vec<Vec2> = replay
            .map
            .resources
            .iter()
            .filter(|n| n.zone_id == region.zone && n.resource_type == "geothermal_ore")
            .filter_map(|n| crate::art::iso_geothermal_site::contact(&replay, n))
            .collect();
        if spots.is_empty() {
            spots.push(region.center);
        }
        for spot in spots {
            commands.spawn((
                DespawnOnExit(crate::live::ViewState::Ready),
                VentPool {
                    zone: region.zone,
                    at: spot,
                },
                PointLight {
                    color: Color::srgb_u8(0xFF, 0x8A, 0x3D),
                    intensity: VENT_POOL_LUMENS,
                    range: VENT_POOL_RANGE,
                    shadow_maps_enabled: false,
                    ..default()
                },
                Transform::from_xyz(spot.x, 0.0, spot.y),
                Visibility::Hidden,
            ));
        }
    }
}

/// The highest rendered ground within `reach` of `p`: vent mouths sit in
/// broken relief, and a column started below a lip would be hidden.
fn ground_near(p: Vec2, reach: f32, known: &[Region], replay: &ReplayRes) -> f32 {
    let mut h = visible_ground_height(p, known, replay);
    for k in 0..8 {
        let q = p + Vec2::from_angle(k as f32 * std::f32::consts::FRAC_PI_4) * reach;
        h = h.max(visible_ground_height(q, known, replay));
    }
    h
}

/// Where a vent field with a node of its own keeps its second steam column.
pub(crate) fn fumarole(region: &Region, camp: Vec2) -> Vec2 {
    let inward = (camp - region.center).normalize_or(Vec2::Y);
    let side = Vec2::new(-inward.y, inward.x);
    region.center + side * 0.6 * region.radius
}

/// The warm light pool of every vent field in view, and a steam column for
/// a field with no vent node of its own. The field is public map geometry; its activity shows
/// only while the zone is in view, as terrain state does.
pub(super) fn vent_fields(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    clock: Res<FxClock>,
    mut pools: Query<(&VentPool, &mut Transform, &mut Visibility)>,
    mut buffer: ResMut<FxBuffer>,
) {
    let known = known_regions(&replay, &fog);
    for (pool, mut t, mut vis) in &mut pools {
        let shown = in_view(&fog, pool.zone);
        *vis = if shown {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if shown {
            t.translation.y = ground_near(pool.at, 4.0, &known, &replay) + 6.0;
        }
    }
    if clock.fast {
        return;
    }
    for region in known
        .iter()
        .filter(|r| r.biome == Biome::VentField && in_view(&fog, r.zone))
    {
        // Vents with geothermal nodes steam from their mouths
        // (`vent_steam`, by the node's state); a field without one gets a
        // single column near its center. A field with one also gets a
        // weaker fumarole off to the side of the mouth, so the field reads
        // as two columns and stays a landmark when something hovers over
        // the mouth (a leviathan on Vent Ridge).
        let has_node = replay
            .map
            .resources
            .iter()
            .any(|n| n.zone_id == region.zone && n.resource_type == "geothermal_ore");
        let seed = region.zone.wrapping_mul(0x2f6b_4f1d);
        let spots = if has_node {
            // To one side of the way in from the camp, where scientists
            // walk up to the mouth and stand.
            let camp = replay
                .map
                .zones
                .iter()
                .find(|z| z.is_outpost)
                .map_or(Vec2::ZERO, |z| Vec2::new(z.x, z.y));
            let side = fumarole(region, camp);
            // A crystal face or a growth there leaves no room for it.
            if crate::art::seating::on_site(&replay, side, 3.0) {
                continue;
            }
            [(side, 0.45)]
        } else {
            [(region.center, 0.6)]
        };
        for (n, (spot, strength)) in spots.into_iter().enumerate() {
            let origin = Vec3::new(
                spot.x,
                ground_near(spot, 4.0, &known, &replay) + 1.5,
                spot.y,
            );
            steam_column(
                &mut buffer,
                origin,
                seed.wrapping_add(n as u32 * 0x9e37),
                &clock,
                strength,
            );
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn first_person_snow_clears_the_lens_and_fades_in() {
        assert_eq!(ego_snow_fade(0.0), 0.0);
        assert_eq!(ego_snow_fade(EGO_SNOW_CLEAR), 0.0);
        assert_eq!(ego_snow_fade(EGO_SNOW_FULL), 1.0);
        assert_eq!(ego_snow_fade(EGO_SNOW_REACH), 1.0);
        let mid = ego_snow_fade((EGO_SNOW_CLEAR + EGO_SNOW_FULL) * 0.5);
        assert!((mid - 0.5).abs() < 1e-6);
    }
}
