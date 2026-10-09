//! Weather and ambience that carry state (art_design.md section 12):
//!
//! - Steam over every geothermal vent, the node's main prop and its
//!   satellites: puffs rise and fade on the playhead, as many and as thick
//!   as the vent is full (full, partial, nearly empty), none from a vent
//!   run dry, iced over or withered. The amount of steam is the cue, so it
//!   reads without color.
//! - Mist over a thawing zone: soft puffs across its region while its
//!   level is between frozen and thawed, thickest halfway (0.5), gone once
//!   frozen or thawed.
//! - Drifting snow is drawn by the ground shader (`ground.wgsl`): streaks
//!   blow across frozen ground and die away as it thaws.
//!
//! Everything runs on the playhead, so a screenshot at a tick is stable,
//! and holds still above 480 ticks a second. In a focused fog view steam
//! and mist take what the scientist knows (the node looks of `props.rs`
//! and the zone's fog).

use bevy::prelude::*;

use crate::camera::{Grow, Grows};
use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::playback::{PULSE_MAX_SPEED, Playback};
use crate::replay::ReplayRes;
use crate::view::{ScreenScaled, ViewScale};

use super::props::{NodeLooks, NodeProp};
use super::regions::{Biome, Regions, Satellite, region_known, satellite_stage};
use super::registry::Registry;

/// Puffs per vent and per thawing zone.
const VENT_PUFFS: usize = 3;
const MIST_PUFFS: usize = 6;
/// Ticks one puff takes to rise and fade.
const VENT_PERIOD: f32 = 150.0;
const MIST_PERIOD: f32 = 320.0;

#[derive(Component, Debug, Clone, Copy)]
pub enum PuffSource {
    /// A vent: the node, and the satellite rank (None for the main prop).
    Vent { node: u64, rank: Option<usize> },
    /// A thawing zone's region: the zone, and the puff's spot as a share
    /// of the region's radius.
    Mist { zone: u32, spot: Vec2 },
}

#[derive(Component, Debug, Clone, Copy)]
pub struct Puff {
    source: PuffSource,
    k: usize,
    /// Where the puff starts, in its parent's pixels.
    base: Vec2,
    phase: f32,
}

#[derive(Component)]
pub(crate) struct MistZone(u32);

/// How thick a vent's steam is for its stage.
pub fn vent_strength(stage: &str) -> f32 {
    match stage {
        "full" => 1.0,
        "partial" => 0.6,
        "empty" => 0.2,
        _ => 0.0,
    }
}

/// How thick a zone's mist is at thaw `level`: none while frozen or
/// thawed, most at 0.5.
pub fn mist_strength(level: f32) -> f32 {
    let m = ((level - 0.2) / 0.6).clamp(0.0, 1.0);
    4.0 * m * (1.0 - m)
}

/// A puff's rise (0 to 1) at `tick`.
pub fn puff_phase(tick: f32, period: f32, k: usize, n: usize, offset: f32) -> f32 {
    (tick / period + k as f32 / n as f32 + offset).fract()
}

fn offset(seed: u64) -> f32 {
    ((seed.wrapping_mul(2_654_435_761) >> 7) % 1000) as f32 / 1000.0
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub fn spawn_weather(
    mut commands: Commands,
    registry: Res<Registry>,
    replay: Res<ReplayRes>,
    regions: Res<Regions>,
    props: Query<(Entity, &NodeProp)>,
    sats: Query<(Entity, &Satellite)>,
    refresh: Option<Res<super::discovery::DiscoveryRefresh>>,
    puffs: Query<(Entity, &Puff)>,
    mist: Query<(Entity, &MistZone)>,
) {
    if crate::palette::isometric() {
        return;
    }
    if super::discovery::refreshing(refresh.as_deref()) {
        for (entity, puff) in &puffs {
            let zone = match puff.source {
                PuffSource::Vent { node, .. } => replay
                    .map
                    .resources
                    .iter()
                    .find(|n| n.id == node)
                    .map(|n| n.zone_id),
                PuffSource::Mist { zone, .. } => Some(zone),
            };
            if zone.is_none_or(|zone| super::discovery::site_zone(refresh.as_deref(), zone)) {
                commands.entity(entity).despawn();
            }
        }
        for (entity, zone) in &mist {
            if super::discovery::site_zone(refresh.as_deref(), zone.0) {
                commands.entity(entity).despawn();
            }
        }
    }
    let scope = DespawnOnExit(ViewState::Ready);
    let is_vent = |node: u64| {
        replay.map.resources.iter().any(|n| {
            n.id == node
                && n.resource_type == "geothermal_ore"
                && super::discovery::site_zone(refresh.as_deref(), n.zone_id)
        })
    };
    let puff = |registry: &Registry, size: f32| registry.sprite("fx/steam", size, Color::NONE);
    for (entity, prop) in &props {
        if !is_vent(prop.node) {
            continue;
        }
        commands.entity(entity).with_children(|c| {
            for k in 0..VENT_PUFFS {
                if let Some(sprite) = puff(&registry, 0.34) {
                    c.spawn((
                        Puff {
                            source: PuffSource::Vent {
                                node: prop.node,
                                rank: None,
                            },
                            k,
                            base: Vec2::new(0.0, 14.0),
                            phase: offset(prop.node),
                        },
                        sprite,
                        Transform::from_xyz(0.0, 14.0, 0.05),
                    ));
                }
            }
        });
    }
    for (entity, sat) in &sats {
        if !is_vent(sat.node) {
            continue;
        }
        commands.entity(entity).with_children(|c| {
            for k in 0..VENT_PUFFS {
                if let Some(sprite) = puff(&registry, 0.24) {
                    c.spawn((
                        Puff {
                            source: PuffSource::Vent {
                                node: sat.node,
                                rank: Some(sat.rank()),
                            },
                            k,
                            base: Vec2::new(0.0, 22.0),
                            phase: offset(sat.node * 7 + sat.rank() as u64 + 3),
                        },
                        sprite,
                        Transform::from_xyz(0.0, 22.0, 0.05),
                    ));
                }
            }
        });
    }
    for region in regions
        .0
        .iter()
        .filter(|region| super::discovery::site_zone(refresh.as_deref(), region.zone))
    {
        if region.biome == Biome::Camp {
            continue;
        }
        commands
            .spawn((
                scope.clone(),
                MistZone(region.zone),
                Transform::from_translation(region.center.extend(11.4)),
                Visibility::default(),
                ScreenScaled,
                Grows,
            ))
            .with_children(|c| {
                for k in 0..MIST_PUFFS {
                    let a = k as f32 / MIST_PUFFS as f32 * std::f32::consts::TAU
                        + offset(region.zone as u64 + 11) * 3.0;
                    let r = 0.25 + 0.5 * offset(region.zone as u64 * 13 + k as u64);
                    let spot = Vec2::from_angle(a) * r;
                    if let Some(sprite) = puff(&registry, 0.7) {
                        c.spawn((
                            Puff {
                                source: PuffSource::Mist {
                                    zone: region.zone,
                                    spot,
                                },
                                k,
                                base: Vec2::ZERO,
                                phase: offset(region.zone as u64 * 5 + k as u64),
                            },
                            sprite,
                            Transform::from_xyz(0.0, 0.0, 0.0),
                        ));
                    }
                }
            });
    }
}

#[allow(clippy::too_many_arguments)]
pub fn update_weather(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    looks: Res<NodeLooks>,
    regions: Res<Regions>,
    fog: Res<FogView>,
    view: Res<ViewScale>,
    grow: Res<Grow>,
    mut puffs: Query<(&Puff, &mut Sprite, &mut Transform)>,
) {
    let still = pb.playing && pb.speed() > PULSE_MAX_SPEED;
    let tick = if still { 0.0 } else { pb.tick };
    let frame_zones = replay.try_frame(pb.tick).and_then(|f| f.zones.as_ref());
    for (puff, mut sprite, mut t) in &mut puffs {
        let (strength, period, n, rise, base) = match puff.source {
            PuffSource::Vent { node, rank } => {
                let s = looks.0.get(&node).map_or(0.0, |(l, alpha)| {
                    let stage = match rank {
                        Some(r) => satellite_stage(l.stage, l.frac, r, 3),
                        None => l.stage,
                    };
                    vent_strength(stage) * (1.0 - l.ice) * (1.0 - l.wither) * alpha
                });
                (s * 0.8, VENT_PERIOD, VENT_PUFFS, 30.0, puff.base)
            }
            PuffSource::Mist { zone, spot } => {
                let level = frame_zones
                    .and_then(|zs| zs.iter().find(|z| z.id == zone))
                    .map_or(0.0, |z| z.thaw);
                let known = region_known(&fog, zone);
                let s = if known {
                    mist_strength(level) * fog.zone_alpha(zone).line
                } else {
                    0.0
                };
                // The spot is a share of the region's radius (world units),
                // in the root's pixels, which grow with the zoom.
                let radius = regions
                    .0
                    .iter()
                    .find(|r| r.zone == zone)
                    .map_or(30.0, |r| r.radius);
                let px = spot * radius / (view.0 * grow.0).max(1e-6);
                (s * 0.26, MIST_PERIOD, MIST_PUFFS, 14.0, px)
            }
        };
        let phase = puff_phase(tick, period, puff.k, n, puff.phase);
        let alpha = strength * (std::f32::consts::PI * phase).sin();
        let color = Color::srgba(0.93, 0.96, 1.0, alpha.clamp(0.0, 1.0));
        if sprite.color != color {
            sprite.color = color;
        }
        let at = base + Vec2::new(6.0 * phase, rise * phase);
        let scale = 0.55 + 0.8 * phase;
        t.translation.x = at.x;
        t.translation.y = at.y;
        t.scale = Vec3::new(scale, scale, 1.0);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn steam_follows_the_vent_and_mist_the_thaw() {
        assert!(vent_strength("full") > vent_strength("partial"));
        assert!(vent_strength("partial") > vent_strength("empty"));
        assert_eq!(vent_strength("ashen"), 0.0);
        assert_eq!(mist_strength(0.1), 0.0);
        assert_eq!(mist_strength(0.9), 0.0);
        assert!((mist_strength(0.5) - 1.0).abs() < 1e-6);
    }

    #[test]
    fn puffs_run_on_the_playhead_in_turn() {
        let a = puff_phase(75.0, 150.0, 0, 3, 0.0);
        assert!((a - 0.5).abs() < 1e-6);
        let b = puff_phase(75.0, 150.0, 1, 3, 0.0);
        assert!((b - (0.5 + 1.0 / 3.0)).abs() < 1e-5);
        assert_eq!(puff_phase(75.0, 150.0, 0, 3, 0.0), a);
    }
}
