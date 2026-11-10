//! Zones as places (art_design.md section 12): each zone is a region of
//! ground with its own biome, dressed with a cluster of props, rather than
//! a point with one prop.
//!
//! - The biome comes from what the sim says about the zone: the station's
//!   camp, a vent field for geothermal ore, a crystal field for cryo
//!   crystal, a moss hollow for xenoflora, an ice sheet for a zone with no
//!   resources. A zone with several kinds takes the kind it has most of.
//! - The region is a noisy disc round the zone's center, its radius a
//!   share of the distance to the nearest zone. The ground shader
//!   (`ground.wesl`) paints it from the uniform block (`zone_look`): biome,
//!   radius, depletion and plague, and the fog memory in `zone_state.w`.
//! - Each node gets satellites: smaller copies of its prop scattered in
//!   the region that thin out as the node is drawn down (depletion), take
//!   its ice while gated and wither with it (plague). Zones get dressing
//!   with no state of a node (seracs on ice, basalt rocks in a vent field)
//!   that sinks into the slush as the zone thaws.
//! - Fog: a region a focused scientist has never seen shows no biome and
//!   no props; a remembered one shows what it knew, hatched.
//!
//! Positions are hashed from the zone id, so every run draws the same
//! place.

use bevy::prelude::*;

use crate::camera::Grows;
use crate::focus::Layers;
use crate::live::ViewState;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::{MapData, Replay, ReplayRes};
use crate::view::ScreenScaled;

use super::props::{NodeLooks, PROP_SCALE};
use super::registry::Registry;

/// A region's biome, as the shader numbers it.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Biome {
    IceSheet = 0,
    VentField = 1,
    CrystalField = 2,
    MossHollow = 3,
    Camp = 4,
}

#[derive(Debug, Clone)]
pub struct Region {
    pub zone: u32,
    pub center: Vec2,
    /// World units.
    pub radius: f32,
    pub biome: Biome,
}

/// The regions, in the order of the map's zones.
#[derive(Resource, Default, Debug, Clone)]
pub struct Regions(pub Vec<Region>);

/// Region radius: this share of the distance to the nearest zone, within
/// bounds (world units).
const RADIUS_SHARE: f32 = 0.42;
const RADIUS_MIN: f32 = 14.0;
const RADIUS_MAX: f32 = 46.0;
/// Where a prop's foot is in its image (the shadow's middle, about 84 of
/// 96 source pixels down): the sprite anchor that stands it on its spot.
const PROP_FOOT: bevy::sprite::Anchor = bevy::sprite::Anchor(Vec2::new(0.0, -0.375));
/// Satellites per node.
const SATELLITES: usize = 3;
/// Dressing sprites per zone that has them.
const DRESSING: usize = 4;

/// The biome of a zone from its resources.
pub fn biome_for(outpost: bool, kinds: &[&str]) -> Biome {
    if outpost {
        return Biome::Camp;
    }
    let kinds: Vec<&str> = kinds
        .iter()
        .map(|kind| super::presentation::biome_kind(kind))
        .collect();
    let count = |k: &str| kinds.iter().filter(|x| **x == k).count();
    let options = [
        (count("geothermal_ore"), Biome::VentField),
        (count("cryo_crystal"), Biome::CrystalField),
        (count("xenoflora_sample"), Biome::MossHollow),
    ];
    let most = options.iter().map(|o| o.0).max().unwrap_or(0);
    if most == 0 {
        return Biome::IceSheet;
    }
    // Ties go to the kind the zone lists first.
    let first = kinds
        .iter()
        .find(|k| options.iter().any(|o| o.0 == most && kind_of(o.1) == **k));
    match first.copied() {
        Some("geothermal_ore") => Biome::VentField,
        Some("cryo_crystal") => Biome::CrystalField,
        _ => Biome::MossHollow,
    }
}

fn kind_of(b: Biome) -> &'static str {
    match b {
        Biome::VentField => "geothermal_ore",
        Biome::CrystalField => "cryo_crystal",
        _ => "xenoflora_sample",
    }
}

/// The regions of a map.
pub fn regions(replay: &Replay) -> Vec<Region> {
    on_map(&replay.map)
}

pub(super) fn on_map(map: &MapData) -> Vec<Region> {
    let zones = &map.zones;
    zones
        .iter()
        .map(|z| {
            let center = Vec2::new(z.x, z.y);
            let nearest = zones
                .iter()
                .filter(|o| o.id != z.id)
                .map(|o| center.distance(Vec2::new(o.x, o.y)))
                .fold(f32::MAX, f32::min);
            let radius = if nearest == f32::MAX {
                RADIUS_MAX
            } else {
                (nearest * RADIUS_SHARE).clamp(RADIUS_MIN, RADIUS_MAX)
            };
            let kinds: Vec<&str> = map
                .resources
                .iter()
                .filter(|n| n.zone_id == z.id)
                .map(|n| n.resource_type.as_str())
                .collect();
            Region {
                zone: z.id,
                center,
                radius,
                biome: biome_for(z.is_outpost, &kinds),
            }
        })
        .collect()
}

/// A stable pseudo-random number in [0, 1) from a zone and a counter.
fn hash01(zone: u32, k: u32) -> f32 {
    let mut h = zone
        .wrapping_mul(2_654_435_761)
        .wrapping_add(k.wrapping_mul(2_246_822_519))
        ^ 0x9E37_79B9;
    h = (h ^ (h >> 15)).wrapping_mul(2_246_822_519);
    h = (h ^ (h >> 13)).wrapping_mul(3_266_489_917);
    h ^= h >> 16;
    (h & 0xffff) as f32 / 65536.0
}

/// `n` spots in a region, as offsets from its center in world units: in a
/// ring between 45 and 88 percent of the radius, spread by the golden
/// angle, kept off the routes leaving the zone (`route_dirs`, unit
/// vectors) so trails stay clear.
pub fn prop_spots(region: &Region, route_dirs: &[Vec2], n: usize, salt: u32) -> Vec<Vec2> {
    let mut out = Vec::new();
    let golden = std::f32::consts::PI * (3.0 - 5f32.sqrt());
    let mut k = 0u32;
    while out.len() < n && k < 64 {
        let a = hash01(region.zone, salt) * std::f32::consts::TAU + k as f32 * golden;
        let dir = Vec2::from_angle(a);
        k += 1;
        if route_dirs.iter().any(|r| r.dot(dir) > 0.93) {
            continue;
        }
        let r = region.radius * (0.45 + 0.43 * hash01(region.zone, salt + 100 + k));
        let spot = dir * r;
        // Not over the zone's name plate, just below its center.
        if spot.y < -0.1 * region.radius
            && spot.y > -0.6 * region.radius
            && spot.x.abs() < 0.8 * region.radius
        {
            continue;
        }
        // Not on top of a spot already taken.
        if out
            .iter()
            .any(|o: &Vec2| o.distance(spot) < region.radius * 0.28)
        {
            continue;
        }
        out.push(spot);
    }
    out
}

/// Which stage a satellite shows: the node's own, until the node is drawn
/// below the satellite's share, when it shows the empty stage. So the
/// cluster thins as the node is used up: with three satellites they empty
/// at 3/4, 1/2 and 1/4 of the maximum.
pub fn satellite_stage(stage: &'static str, frac: f32, rank: usize, of: usize) -> &'static str {
    if stage == "ashen" {
        return stage;
    }
    let share = (of - rank) as f32 / (of + 1) as f32;
    if frac < share { "empty" } else { stage }
}

#[derive(Component)]
pub struct Satellite {
    pub node: u64,
    pub zone: u32,
    rank: usize,
    kind: String,
}

impl Satellite {
    pub fn rank(&self) -> usize {
        self.rank
    }
}

#[derive(Component)]
pub struct SatelliteIce(u64);

/// Dressing with no node state: it takes the zone's fog and sinks with the
/// thaw.
#[derive(Component)]
pub struct Dressing {
    pub zone: u32,
    height: f32,
}

/// Unit vectors from a zone's center along its routes.
fn route_dirs(replay: &Replay, center: Vec2) -> Vec<Vec2> {
    replay
        .map
        .routes
        .iter()
        .filter_map(|r| {
            let (a, b) = (Vec2::from(r.a), Vec2::from(r.b));
            if a.distance(center) < 1.0 {
                Some((b - a).normalize_or_zero())
            } else if b.distance(center) < 1.0 {
                Some((a - b).normalize_or_zero())
            } else {
                None
            }
        })
        .collect()
}

/// Depth among the world's props: lower on the map draws in front.
fn prop_z(y: f32) -> f32 {
    0.6 - (y * 0.0004).clamp(-0.3, 0.3)
}

pub fn spawn_regions(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    registry: Res<Registry>,
    refresh: Option<Res<super::discovery::DiscoveryRefresh>>,
    satellites: Query<(Entity, &Satellite)>,
    dressing: Query<(Entity, &Dressing)>,
) {
    if super::discovery::refreshing(refresh.as_deref()) {
        for (entity, satellite) in &satellites {
            if super::discovery::site_zone(refresh.as_deref(), satellite.zone) {
                commands.entity(entity).despawn();
            }
        }
        for (entity, dressing) in &dressing {
            if super::discovery::site_zone(refresh.as_deref(), dressing.zone) {
                commands.entity(entity).despawn();
            }
        }
    }
    let scope = DespawnOnExit(ViewState::Ready);
    let regions = regions(&replay);
    if crate::palette::isometric() {
        commands.insert_resource(Regions(regions));
        return;
    }
    for region in regions
        .iter()
        .filter(|region| super::discovery::site_zone(refresh.as_deref(), region.zone))
    {
        let dirs = route_dirs(&replay, region.center);
        let nodes: Vec<_> = replay
            .map
            .resources
            .iter()
            .filter(|n| n.zone_id == region.zone)
            .collect();
        let dress = match region.biome {
            Biome::IceSheet => Some(("dress/serac", DRESSING + 1)),
            Biome::VentField => Some(("dress/rocks", 2)),
            Biome::CrystalField => Some(("dress/serac", 2)),
            _ => None,
        };
        let total = nodes.len() * SATELLITES + dress.map_or(0, |d| d.1);
        let spots = prop_spots(region, &dirs, total, 7);
        let mut spot = spots.into_iter();
        for n in &nodes {
            for rank in 0..SATELLITES {
                let Some(at) = spot.next() else { break };
                let size = 0.55 + 0.2 * hash01(region.zone, 300 + rank as u32 + n.id as u32);
                let key = format!("node/{}/full", n.resource_type);
                let Some(sprite) = registry.sprite(&key, PROP_SCALE * size, Color::WHITE) else {
                    continue;
                };
                let world = region.center + at;
                let mut e = commands.spawn((
                    scope.clone(),
                    Satellite {
                        node: n.id,
                        zone: region.zone,
                        rank,
                        kind: n.resource_type.clone(),
                    },
                    sprite,
                    Transform::from_translation(world.extend(prop_z(world.y))),
                    ScreenScaled,
                    Grows,
                ));
                e.insert(PROP_FOOT);
                if let Some(ice) = registry.sprite("node/ice", PROP_SCALE * size, Color::WHITE) {
                    e.with_children(|c| {
                        c.spawn((
                            SatelliteIce(n.id),
                            ice,
                            PROP_FOOT,
                            Transform::from_xyz(0.0, 0.0, 0.01),
                            Visibility::Hidden,
                        ));
                    });
                }
            }
        }
        if let Some((key, count)) = dress {
            for k in 0..count {
                let Some(at) = spot.next() else { break };
                let size = 0.5 + 0.25 * hash01(region.zone, 400 + k as u32);
                let Some(sprite) = registry.sprite(key, PROP_SCALE * size, Color::WHITE) else {
                    continue;
                };
                let world = region.center + at;
                commands.spawn((
                    scope.clone(),
                    Dressing {
                        zone: region.zone,
                        height: 96.0 * PROP_SCALE * size,
                    },
                    sprite,
                    PROP_FOOT,
                    Transform::from_translation(world.extend(prop_z(world.y) - 0.01)),
                    ScreenScaled,
                    Grows,
                ));
            }
        }
    }
    commands.insert_resource(Regions(regions));
}

/// A zone's thaw level in the frame.
fn zone_level(replay: &Replay, tick: f32, zone: u32) -> f32 {
    replay
        .try_frame(tick)
        .and_then(|f| f.zones.as_ref())
        .and_then(|zs| zs.iter().find(|z| z.id == zone))
        .map_or(0.0, |z| z.thaw)
}

/// Whether a zone's region shows at all: not when the fog view has never
/// seen it.
pub fn region_known(fog: &FogView, zone: u32) -> bool {
    !(fog.on && fog.zones.get(&zone) == Some(&FogState::Never))
}

#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub fn update_regions(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    registry: Res<Registry>,
    looks: Res<NodeLooks>,
    fog: Res<FogView>,
    layers: Res<Layers>,
    mut sats: Query<(&Satellite, &mut Sprite, &mut Visibility), Without<Dressing>>,
    mut ices: Query<
        (&SatelliteIce, &mut Sprite, &mut Visibility),
        (Without<Satellite>, Without<Dressing>),
    >,
    mut dress: Query<
        (&Dressing, &mut Sprite, &mut Visibility),
        (Without<Satellite>, Without<SatelliteIce>),
    >,
) {
    // Behind the analysis marks the world recedes a little, as the ground
    // does (art_design.md rule 4).
    let dim = if layers.analysis { 0.8 } else { 1.0 };
    for (sat, mut sprite, mut vis) in &mut sats {
        let known = region_known(&fog, sat.zone);
        let Some((look, alpha)) = looks.0.get(&sat.node) else {
            continue;
        };
        set_vis(&mut vis, known);
        let stage = satellite_stage(look.stage, look.frac, sat.rank, SATELLITES);
        let key = format!("node/{}/{}", sat.kind, stage);
        if let (Some(index), Some(atlas)) = (registry.index(&key), sprite.texture_atlas.as_mut())
            && atlas.index != index
        {
            atlas.index = index;
        }
        let k = (1.0 - 0.55 * look.wither) * dim;
        let color = if stage == "ashen" {
            let g = if look.plagued { 1.0 } else { 0.8 } * dim;
            Color::srgba(g, g, g, *alpha)
        } else {
            Color::srgba(k, k * 0.92, k, *alpha)
        };
        if sprite.color != color {
            sprite.color = color;
        }
    }
    for (ice, mut sprite, mut vis) in &mut ices {
        let a = looks.0.get(&ice.0).map_or(0.0, |(l, alpha)| l.ice * alpha);
        set_vis(&mut vis, a > 0.0);
        let c = Color::WHITE.with_alpha(a);
        if sprite.color != c {
            sprite.color = c;
        }
    }
    for (d, mut sprite, mut vis) in &mut dress {
        let known = region_known(&fog, d.zone);
        set_vis(&mut vis, known);
        // Thaw sinks the dressing into the slush: full height while frozen,
        // 45 percent once thawed, and greyer.
        let level = zone_level(&replay, pb.tick, d.zone);
        let melt = ((level - 0.25) / 0.5).clamp(0.0, 1.0);
        let h = 1.0 - 0.55 * melt;
        // ScreenScaled owns the scale, so the height goes in the size.
        if let Some(size) = sprite.custom_size {
            let want = Vec2::new(size.x, d.height * h);
            if size != want {
                sprite.custom_size = Some(want);
            }
        }
        let alpha = fog.zone_alpha(d.zone).line;
        let g = (1.0 - 0.3 * melt) * dim;
        let c = Color::srgba(g, g, g * (1.0 + 0.05 * melt), alpha);
        if sprite.color != c {
            sprite.color = c;
        }
    }
}

fn set_vis(vis: &mut Visibility, on: bool) {
    let target = if on {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if *vis != target {
        *vis = target;
    }
}

/// Depletion (0 full to 1 used up) and plague wither (0 to 1) of a zone,
/// from its nodes' looks.
pub fn zone_wear(replay: &Replay, looks: &NodeLooks, zone: u32) -> (f32, f32) {
    let mut n = 0;
    let mut used = 0.0;
    let mut wither: f32 = 0.0;
    for node in replay.map.resources.iter().filter(|r| r.zone_id == zone) {
        if let Some((l, _)) = looks.0.get(&node.id) {
            n += 1;
            used += if l.stage == "ashen" {
                1.0
            } else {
                1.0 - l.frac
            };
            wither = wither.max(if l.plagued { l.wither } else { 0.0 });
        }
    }
    let depletion = if n > 0 { used / n as f32 } else { 0.0 };
    (depletion, wither)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn biomes_follow_the_zone_resources() {
        assert_eq!(biome_for(true, &["cryo_crystal"]), Biome::Camp);
        assert_eq!(biome_for(false, &[]), Biome::IceSheet);
        assert_eq!(biome_for(false, &["geothermal_ore"]), Biome::VentField);
        assert_eq!(
            biome_for(false, &["xenoflora_sample", "cryo_crystal", "cryo_crystal"]),
            Biome::CrystalField
        );
        // A tie goes to the kind listed first.
        assert_eq!(
            biome_for(false, &["xenoflora_sample", "cryo_crystal"]),
            Biome::MossHollow
        );
    }

    #[test]
    fn zone_wear_reads_depletion_and_plague_from_the_node_looks() {
        use super::super::props::{NodeLook, NodeLooks};
        let mut r = Replay::default();
        for (id, zone) in [(1u64, 5u32), (2, 5), (3, 6)] {
            r.map.resources.push(crate::replay::ResourceNode {
                id,
                zone_id: zone,
                resource_type: "cryo_crystal".into(),
                quantity_max: Some(80.0),
                requires_thaw_level: 0.0,
                x: None,
                y: None,
                regen_rate: Some(0.01),
                quality: None,
            });
        }
        let look = |frac: f32, wither: f32, plagued: bool| NodeLook {
            stage: "partial",
            ice: 0.0,
            wither,
            plagued,
            frac,
        };
        let mut looks = NodeLooks::default();
        looks.0.insert(1, (look(1.0, 0.0, false), 1.0));
        looks.0.insert(2, (look(0.5, 0.0, false), 1.0));
        looks.0.insert(3, (look(0.0, 0.5, true), 1.0));
        let (dep, wither) = zone_wear(&r, &looks, 5);
        assert!((dep - 0.25).abs() < 1e-6 && wither == 0.0);
        let (dep, wither) = zone_wear(&r, &looks, 6);
        assert!((dep - 1.0).abs() < 1e-6 && (wither - 0.5).abs() < 1e-6);
        assert_eq!(zone_wear(&r, &looks, 9), (0.0, 0.0));
    }

    #[test]
    fn satellites_thin_out_as_the_node_is_drawn_down() {
        let shown = |frac: f32| {
            (0..3)
                .filter(|r| satellite_stage("partial", frac, *r, 3) != "empty")
                .count()
        };
        assert_eq!(shown(1.0), 3);
        assert_eq!(shown(0.6), 2);
        assert_eq!(shown(0.3), 1);
        assert_eq!(shown(0.1), 0);
        assert_eq!(satellite_stage("ashen", 1.0, 0, 3), "ashen");
    }

    #[test]
    fn prop_spots_stay_in_the_region_and_off_the_routes() {
        let region = Region {
            zone: 3,
            center: Vec2::ZERO,
            radius: 40.0,
            biome: Biome::IceSheet,
        };
        let routes = [Vec2::X, Vec2::Y];
        let spots = prop_spots(&region, &routes, 6, 7);
        assert_eq!(spots.len(), 6);
        for s in &spots {
            assert!(s.length() <= 40.0 && s.length() >= 40.0 * 0.45 - 1e-3);
            for r in &routes {
                assert!(r.dot(s.normalize()) <= 0.93);
            }
        }
        // Stable: the same zone gives the same spots.
        assert_eq!(spots, prop_spots(&region, &routes, 6, 7));
    }

    #[test]
    fn regions_on_the_fixture_do_not_overlap() {
        let bytes = std::fs::read(concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/tests/art_fixtures/art_fauna.thawrec"
        ))
        .unwrap();
        let r = crate::adapter::replay_from_recording(&bytes).unwrap();
        let rs = regions(&r);
        assert_eq!(rs.len(), r.map.zones.len());
        for a in &rs {
            for b in &rs {
                if a.zone != b.zone {
                    assert!(a.radius + b.radius <= a.center.distance(b.center) * 0.85);
                }
            }
        }
        assert!(rs.iter().any(|g| g.biome == Biome::Camp));
    }
}
