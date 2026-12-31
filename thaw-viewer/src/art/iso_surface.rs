//! State-driven surface treatment for the isometric world.
//!
//! Each visible zone has one small radial mesh. The color, shore and surface
//! structure respond to its recorded terrain state without changing the
//! simulation or requiring a texture. A focused fog view only shows current
//! state where that scientist can see it; the neutral heightfield remains in
//! remembered regions.

use bevy::asset::RenderAssetUsages;
use bevy::camera::visibility::RenderLayers;
use bevy::mesh::PrimitiveTopology;
use bevy::prelude::*;

use crate::live::ViewState;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::ReplayRes;

use super::iso_corridor;
use super::iso_mass::{glacial_strata, is_rime_glass_zone, mass_height, rime_glass_sites};
use super::iso_rime_region;
use super::iso_thermal_material::{ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B};
use super::iso_world::IsoTerrain;
use super::landform_patch;
use super::regions::{self, Biome, Region};

const SECTORS: usize = 96;

// The first baked landform patch is the continuous Rime/Glass field. The
// glacier shelf and the rock material key on it; every patch's height comes
// from `landform_patch`.
const RIME_FIELD: &str = "rime_field_v1";

fn rime_field() -> Option<&'static landform_patch::Patch> {
    landform_patch::patches()
        .iter()
        .find(|patch| patch.meta.name == RIME_FIELD)
}

pub(crate) fn rime_field_visible(known: &[Region], map: &crate::replay::MapData) -> bool {
    rime_glass_sites(map).is_some() && rime_field().is_some_and(|patch| patch.visible(known, map))
}

#[derive(Component)]
pub(crate) struct SurfaceZone {
    zone: u32,
    region: Region,
    appearance: Option<Appearance>,
}

#[derive(Resource)]
pub(crate) struct SurfaceMaterials {
    water: Handle<StandardMaterial>,
}

#[derive(Resource)]
pub(crate) struct GlacierMeshes {
    shelf: Handle<Mesh>,
    plates: Handle<Mesh>,
    shelf_entity: Entity,
    plates_entity: Entity,
    known: Vec<u32>,
    /// Each shelf cell's triangles for the known set they were built for,
    /// so a fog change rebuilds only the cells near the zones it touched.
    cells: Vec<ShelfCell>,
    glacier_known: Option<bool>,
}

#[derive(Default)]
struct ShelfCell {
    center: Vec2,
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    colors: Vec<[f32; 4]>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum SurfaceState {
    Frozen,
    Thawing,
    Thawed,
    Flooded,
    Overgrown,
}

impl SurfaceState {
    fn from_terrain(terrain: &str) -> Self {
        match terrain {
            "thawing" => Self::Thawing,
            "thawed" => Self::Thawed,
            "flooded" => Self::Flooded,
            "overgrown" => Self::Overgrown,
            _ => Self::Frozen,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Appearance {
    state: SurfaceState,
    thaw_step: u8,
}

fn hash(zone: u32, sector: u32, salt: u32) -> f32 {
    let mut h = zone.wrapping_mul(0x9e37_79b9)
        ^ sector.wrapping_mul(0x7feb_352d)
        ^ salt.wrapping_mul(0x846c_a68b);
    h ^= h >> 16;
    h = h.wrapping_mul(0x7feb_352d);
    h ^= h >> 15;
    (h & 0xffff) as f32 / 65535.0
}

// This is the height function of the underlying isometric terrain. Keep its
// values in sync so a state patch follows the existing surface.
fn height_at(p: Vec2) -> f32 {
    let broad = (p.x * 0.018).sin() * (p.y * 0.025).cos() * 3.2;
    let ridges = ((p.x * 0.077).sin() * (p.y * 0.063).sin()).abs() * 2.4;
    broad + ridges - 1.8
}

const RADII: [f32; 22] = [
    0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.68, 0.75, 0.80, 0.84, 0.88, 0.91, 0.94, 0.97, 1.0,
    1.025, 1.05, 1.075, 1.10, 1.125, 1.15,
];

fn snow_drift(p: Vec2) -> f32 {
    let axis = p.x * 0.023 + p.y * 0.035 + (p.y * 0.019).sin() * 1.1;
    (axis.sin() * 0.5 + 0.5).powf(3.0)
}

fn base_rgb(region: &Region, p: Vec2) -> Vec3 {
    let ice = Vec3::new(0.25, 0.35, 0.40) + Vec3::new(0.12, 0.13, 0.12) * snow_drift(p);
    let biome = match region.biome {
        Biome::Camp => Vec3::new(0.47, 0.51, 0.50),
        Biome::VentField => Vec3::new(0.43, 0.29, 0.23),
        Biome::CrystalField => Vec3::new(0.31, 0.46, 0.50),
        Biome::MossHollow => Vec3::new(0.39, 0.39, 0.27),
        Biome::IceSheet => Vec3::new(0.52, 0.65, 0.66),
    };
    let boundary =
        (p.x * 0.038 + p.y * 0.014).sin() * 0.13 + (p.y * 0.067 - p.x * 0.021).cos() * 0.085;
    let d = p.distance(region.center) / region.radius.max(1.0) + boundary;
    let influence = ((2.25 - d) / 1.45).clamp(0.0, 1.0).powi(2);
    ice.lerp(biome, influence)
}

fn smooth(a: f32, b: f32, v: f32) -> f32 {
    let t = ((v - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

fn surface_rgb(region: &Region, state: SurfaceState, p: Vec2, ring: f32) -> Vec3 {
    let grain = (p.x * 0.41 + p.y * 0.13).sin() * (p.y * 0.37 - p.x * 0.11).cos();
    let broad = (p.x * 0.15 - p.y * 0.19).sin() * (p.y * 0.12 + p.x * 0.09).cos();
    let variance = grain * 0.035 + broad * 0.06;
    let painted = match state {
        SurfaceState::Frozen => Vec3::new(0.61, 0.72, 0.71),
        SurfaceState::Thawing => Vec3::new(0.62, 0.43, 0.28),
        SurfaceState::Thawed => match region.biome {
            Biome::VentField => Vec3::new(0.58, 0.37, 0.23),
            Biome::CrystalField => Vec3::new(0.44, 0.50, 0.47),
            Biome::MossHollow => Vec3::new(0.44, 0.52, 0.31),
            _ => Vec3::new(0.55, 0.46, 0.34),
        },
        SurfaceState::Flooded => {
            let depth = smooth(0.15, 0.85, ring);
            Vec3::new(0.06, 0.25, 0.31).lerp(Vec3::new(0.16, 0.43, 0.44), depth)
        }
        SurfaceState::Overgrown => Vec3::new(0.30, 0.52, 0.28),
    } + Vec3::splat(variance);
    let fade = if state == SurfaceState::Flooded {
        1.0 - smooth(0.97, 1.12, ring)
    } else {
        1.0 - smooth(0.78, 1.12, ring)
    };
    let mut color = base_rgb(region, p).lerp(painted, fade);
    if state == SurfaceState::Flooded {
        let shore = (-((ring - (0.91 + broad * 0.035)) / 0.055).powi(2)).exp();
        let break_up = smooth(-0.30, 0.35, grain + broad * 0.7);
        color = color.lerp(Vec3::new(0.72, 0.82, 0.73), shore * break_up * 0.78);
    }
    if state == SurfaceState::Thawing {
        let wet_edge = (-((ring - (0.80 + broad * 0.05)) / 0.075).powi(2)).exp();
        color = color.lerp(Vec3::new(0.67, 0.75, 0.70), wet_edge * 0.50);
    }
    if matches!(state, SurfaceState::Thawed | SurfaceState::Overgrown) {
        let edge = (-((ring - (0.87 + broad * 0.05)) / 0.07).powi(2)).exp();
        color = color.lerp(Vec3::new(0.54, 0.66, 0.60), edge * 0.34);
    }
    color.clamp(Vec3::ZERO, Vec3::ONE)
}

fn radius(region: &Region, appearance: Appearance) -> f32 {
    let share = match appearance.state {
        SurfaceState::Frozen => 0.75,
        SurfaceState::Thawing => 0.93 + appearance.thaw_step as f32 * 0.024,
        SurfaceState::Thawed => 1.17,
        SurfaceState::Flooded => 1.18,
        SurfaceState::Overgrown => 1.17,
    };
    region.radius * share
}

fn point(region: &Region, state: Appearance, sector: usize, ring: f32) -> Vec3 {
    let angle = sector as f32 * std::f32::consts::TAU / SECTORS as f32;
    point_at(region, state, angle, ring)
}

/// A point on a flooded zone's water surface at `angle` and `ring` (1 is
/// the drawn shore), for the foam along its edge (`fx::ambient`).
pub(crate) fn flood_shore(region: &Region, angle: f32, ring: f32) -> Vec3 {
    let state = Appearance {
        state: SurfaceState::Flooded,
        thaw_step: 0,
    };
    point_at(region, state, angle, ring)
}

fn point_at(region: &Region, state: Appearance, angle: f32, ring: f32) -> Vec3 {
    let broad = (angle * 5.0 + region.zone as f32 * 0.73).sin() * 0.10
        + (angle * 9.0 - region.zone as f32 * 0.31).cos() * 0.055;
    // Coherent high-frequency ripples retain an irregular shore without the
    // disconnected sawtooth edges made by one random displacement per sector.
    let fine = (angle * 17.0 + region.zone as f32 * 0.41).sin() * 0.025
        + (angle * 29.0 - region.zone as f32 * 0.63).cos() * 0.014;
    let shore = 1.0 + broad + fine * ring;
    let p = region.center + Vec2::from_angle(angle) * radius(region, state) * ring * shore;
    let lift = 0.36 * (1.0 - smooth(0.80, 1.12, ring));
    Vec3::new(p.x, height_at(p) + lift, p.y)
}

fn surface_mesh(region: &Region, appearance: Appearance) -> Mesh {
    let mut positions = Vec::with_capacity(SECTORS * (RADII.len() - 1) * 6);
    let mut normals = Vec::with_capacity(positions.capacity());
    let mut vertex_colors = Vec::with_capacity(positions.capacity());
    for layer in 0..RADII.len() - 1 {
        for sector in 0..SECTORS {
            let a = point(region, appearance, sector, RADII[layer]);
            let b = point(region, appearance, sector + 1, RADII[layer]);
            let c = point(region, appearance, sector, RADII[layer + 1]);
            let d = point(region, appearance, sector + 1, RADII[layer + 1]);
            for tri in [[a, d, c], [a, b, d]] {
                for p in tri {
                    positions.push(p.to_array());
                    let slope_x = (height_at(Vec2::new(p.x + 0.7, p.z))
                        - height_at(Vec2::new(p.x - 0.7, p.z)))
                        / 1.4;
                    let slope_z = (height_at(Vec2::new(p.x, p.z + 0.7))
                        - height_at(Vec2::new(p.x, p.z - 0.7)))
                        / 1.4;
                    normals.push(Vec3::new(-slope_x, 1.0, -slope_z).normalize().to_array());
                    let pos = Vec2::new(p.x, p.z);
                    let r = pos.distance(region.center) / radius(region, appearance);
                    let rgb = surface_rgb(region, appearance.state, pos, r);
                    vertex_colors.push(Color::srgb(rgb.x, rgb.y, rgb.z).to_linear().to_f32_array());
                }
            }
        }
    }
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, vertex_colors);
    mesh
}

fn append_triangle(
    positions: &mut Vec<[f32; 3]>,
    normals: &mut Vec<[f32; 3]>,
    colors: &mut Vec<[f32; 4]>,
    mut triangle: [Vec3; 3],
    color: Color,
) {
    let mut normal = (triangle[1] - triangle[0]).cross(triangle[2] - triangle[0]);
    if normal.y < 0.0 {
        triangle.swap(1, 2);
        normal = -normal;
    }
    let normal = normal.normalize_or_zero().to_array();
    let tint = color.to_linear().to_f32_array();
    for p in triangle {
        positions.push(p.to_array());
        normals.push(normal);
        colors.push(tint);
    }
}

fn append_contact_triangle(
    positions: &mut Vec<[f32; 3]>,
    normals: &mut Vec<[f32; 3]>,
    colors: &mut Vec<[f32; 4]>,
    mut triangle: [Vec3; 3],
    toward: Vec3,
    color: Color,
) {
    let mut normal = (triangle[1] - triangle[0]).cross(triangle[2] - triangle[0]);
    if normal.dot(toward) < 0.0 {
        triangle.swap(1, 2);
        normal = -normal;
    }
    let normal = normal.normalize_or_zero().to_array();
    let tint = color.to_linear().to_f32_array();
    for p in triangle {
        positions.push(p.to_array());
        normals.push(normal);
        colors.push(tint);
    }
}

/// Layer weights for the glacier shelf from its authored vertex value:
/// pale tops are snow, the mid blue faces ice and the dark frontage rock,
/// with snow sliding off steep faces as on the terrain.
fn shelf_splat(color: [f32; 4], normal: [f32; 3]) -> ([f32; 4], [f32; 4]) {
    let srgb = Color::linear_rgb(color[0], color[1], color[2]).to_srgba();
    let value = srgb.red * 0.3 + srgb.green * 0.59 + srgb.blue * 0.11;
    let rock = 1.0 - smooth(0.30, 0.42, value);
    let ice = (1.0 - smooth(0.50, 0.68, value)) * (1.0 - rock);
    let mut snow = 1.0 - rock - ice;
    // The shelf is ice: snow holds on its tops and its steep faces show
    // blue ice rather than rock.
    let shed = 1.0 - smooth(0.55, 0.8, normal[1]);
    let ice = ice + snow * shed;
    snow *= 1.0 - shed;
    let face = 1.0 - smooth(0.35, 0.5, normal[1]);
    let ice = ice + rock * face;
    let rock = rock * (1.0 - face);
    ([rock, 0.0, snow, ice], [0.0, 0.0, 0.0, 1.0])
}

fn mesh_from_vertices(
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    colors: Vec<[f32; 4]>,
    _lo: Vec2,
    _hi: Vec2,
) -> Mesh {
    let (splat_a, splat_b): (Vec<_>, Vec<_>) = colors
        .iter()
        .zip(&normals)
        .map(|(&color, &normal)| shelf_splat(color, normal))
        .unzip();
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
    mesh.insert_attribute(ATTRIBUTE_SPLAT_A, splat_a);
    mesh.insert_attribute(ATTRIBUTE_SPLAT_B, splat_b);
    mesh
}

fn world_bounds(map: &crate::replay::MapData) -> (Vec2, Vec2) {
    let (mut lo, mut hi) = (Vec2::splat(f32::MAX), Vec2::splat(f32::MIN));
    for zone in &map.zones {
        let p = Vec2::new(zone.x, zone.y);
        lo = lo.min(p);
        hi = hi.max(p);
    }
    if !lo.is_finite() {
        lo = Vec2::splat(-100.0);
        hi = Vec2::splat(100.0);
    }
    // Match the base terrain grid exactly. A differently tessellated shelf
    // lets the curved heightfield poke through as long dark triangles.
    lo -= Vec2::splat(240.0);
    hi += Vec2::splat(240.0);
    (lo, hi)
}

fn shelf_axis(p: Vec2) -> f32 {
    let old = p.x * 0.42 + p.y * 0.65 - 15.0
        + (p.x * 0.020 + p.y * 0.017).sin() * 17.0
        + (p.x * 0.041 - p.y * 0.013).cos() * 6.0;
    // Erosion exposes staggered shoulders along the public glacier front.
    let reach = smooth(52.0, 87.0, p.x) * (1.0 - smooth(205.0, 270.0, p.x));
    let scallop =
        (p.x * 0.039 + p.y * 0.061).sin() * 13.0 + (p.x * 0.087 - p.y * 0.026).sin() * 7.0;
    old + scallop * reach
}

fn shelf_value(p: Vec2, known: &[Region]) -> f32 {
    let mut value = shelf_axis(p);
    for region in known {
        value = value.min(p.distance(region.center) - region.radius * 1.37);
    }
    value
}

/// The cold side rises as one continuous glacier instead of carrying a ring
/// of scenery meshes. The falloff reaches zero at every known region cut, so
/// the existing road and work sites remain on their original ground plane.
fn route_distance(p: Vec2, map: &crate::replay::MapData) -> f32 {
    map.routes
        .iter()
        .map(|route| {
            let a = Vec2::from_array(route.a);
            let b = Vec2::from_array(route.b);
            let d = b - a;
            let t = ((p - a).dot(d) / d.length_squared().max(0.01)).clamp(0.0, 1.0);
            p.distance(a + d * t)
        })
        .fold(f32::MAX, f32::min)
}

/// Broad pressure folds and three interrupted shear belts. The same field
/// drives relief and color, so blue ice belongs to steep exposed faces.
/// This depends only on world coordinates, not on hidden zone state.
fn ice_structure(p: Vec2) -> (f32, f32, f32, f32) {
    let axis = shelf_axis(p);
    let flow = (p.x * 0.019).sin() * 7.0 + (p.x * 0.047 + p.y * 0.006).sin() * 3.0;
    let broad_folds = (axis * 0.035 + flow * 0.026).sin() * 2.6;
    let mut cut = 0.0_f32;
    let mut lip = 0.0_f32;
    let mut scarp = 0.0_f32;
    for (center, tilt, phase, start, end) in [
        (49.0, -0.26, 0.0, -30.0, 350.0),
        (113.0, 0.19, 1.7, 80.0, 435.0),
        (168.0, -0.12, 3.1, 155.0, 480.0),
    ] {
        let reach = smooth(start, start + 35.0, p.x) * (1.0 - smooth(end - 42.0, end, p.x));
        let warp = flow + (p.x * 0.031 + phase).cos() * 3.0;
        let signed = axis - center - p.x * tilt - warp;
        let distance = signed.abs();
        let channel = 1.0 - smooth(2.0, 10.0, distance);
        let bank = (1.0 - smooth(13.0, 28.0, distance)) * smooth(6.0, 12.0, distance);
        let broken_face = smooth(-3.0, 5.0, signed) * (1.0 - smooth(10.0, 41.0, signed));
        cut = cut.max(channel * reach);
        lip = lip.max(bank * reach);
        scarp = scarp.max(broken_face * reach);
    }
    (broad_folds, cut, lip, scarp)
}

pub(super) fn legacy_shelf(map: &crate::replay::MapData) -> bool {
    rime_glass_sites(map).is_some() || super::iso_mass::moss_vent_sites(map).is_some()
}

fn glacier_relief(p: Vec2, known: &[Region], map: &crate::replay::MapData) -> f32 {
    if !legacy_shelf(map) {
        return 0.0;
    }
    let frontier = smooth(-30.0, 25.0, shelf_axis(p));
    let reach = smooth(52.0, 87.0, p.x);
    // Above the vent crater the shelf breaks off in a near-vertical ice
    // cliff rather than a 16 m ramp. The crater is placed by the public
    // positions of the two vent-pass zones, never by what a seat knows.
    let cliff = vent_cliff(p, map);
    let ramp = (16.0 + reach * 55.0) * (1.0 - cliff) + cliff_ramp() * cliff;
    let edge = smooth(0.0, ramp, shelf_value(p, known));
    let road = smooth(12.0, 42.0, route_distance(p, map));
    let far_slope = 1.0 - smooth(135.0, 225.0, shelf_axis(p));
    let long_ridge = (p.x * 0.026 - p.y * 0.018).sin() * 7.0;
    let cross_ridge = (p.x * 0.014 + p.y * 0.037).cos() * 3.4;
    let (folds, cut, lip, scarp) = ice_structure(p);
    (22.0 + long_ridge + cross_ridge + folds + lip * 2.2 + scarp * 10.0 - cut * 6.0)
        * frontier
        * edge
        * road
        * far_slope
}

/// Rise of the shelf's crater cliff, meters of ramp (native tunable
/// `THAW_CLIFF_RAMP` for review).
fn cliff_ramp() -> f32 {
    #[cfg(not(target_arch = "wasm32"))]
    {
        static RAMP: std::sync::OnceLock<f32> = std::sync::OnceLock::new();
        *RAMP.get_or_init(|| {
            std::env::var("THAW_CLIFF_RAMP")
                .ok()
                .and_then(|v| v.parse().ok())
                .unwrap_or(CLIFF_RAMP)
        })
    }
    #[cfg(target_arch = "wasm32")]
    {
        CLIFF_RAMP
    }
}

const CLIFF_RAMP: f32 = 7.0;

/// 1 near the vent pass (Cinder Gap and Ember Flats), easing to 0 by 130 m.
fn vent_cliff(p: Vec2, map: &crate::replay::MapData) -> f32 {
    let near = [(1, Vec2::new(-120.0, 60.0)), (2, Vec2::new(-80.0, 0.0))]
        .into_iter()
        .filter_map(|(id, at)| {
            map.zones
                .iter()
                .find(|zone| zone.id == id && Vec2::new(zone.x, zone.y).distance(at) < 0.25)
                .map(|_| p.distance(at))
        })
        .fold(f32::MAX, f32::min);
    1.0 - smooth(90.0, 130.0, near)
}

fn glacier_height(p: Vec2, known: &[Region], map: &crate::replay::MapData) -> f32 {
    height_at(p) + glacier_relief(p, known, map).max(glacial_strata(p, map).0)
}

/// Bounded pure ground samples for one public surface. The exact map inputs
/// and installed revision distinguish deferred replacements, including ones
/// whose zone and node counts stay the same. Clones start with empty caches.
#[derive(Default)]
pub struct HeightMemo<K = (u32, u32)>(std::sync::Mutex<HeightMemoInner<K>>);

#[derive(Default)]
struct HeightMemoInner<K> {
    source: Option<(u64, Option<u64>, crate::replay::MapData)>,
    values: std::collections::HashMap<K, f32>,
}

type RegionKey = (u32, [u32; 3], u8);
pub type GroundMemo = HeightMemo<(u32, u32, Vec<RegionKey>)>;

impl<K: std::hash::Hash + Eq> HeightMemo<K> {
    const MAX: usize = 1 << 18;

    fn get(
        &self,
        source: (u64, Option<u64>, &crate::replay::MapData),
        key: K,
        compute: impl FnOnce() -> f32,
    ) -> f32 {
        {
            let mut memo = self.0.lock().unwrap_or_else(|e| e.into_inner());
            if memo
                .source
                .as_ref()
                .is_none_or(|(generation, revision, map)| {
                    (*generation, *revision) != (source.0, source.1) || map != source.2
                })
            {
                memo.source = Some((source.0, source.1, source.2.clone()));
                memo.values.clear();
            }
            if let Some(height) = memo.values.get(&key) {
                return *height;
            }
        }
        // Computing outside the lock also permits nested vertex-cache reads.
        let height = compute();
        let mut memo = self.0.lock().unwrap_or_else(|e| e.into_inner());
        if memo
            .source
            .as_ref()
            .is_some_and(|(generation, revision, map)| {
                (*generation, *revision) == (source.0, source.1) && map == source.2
            })
        {
            if memo.values.len() >= Self::MAX {
                memo.values.clear();
            }
            memo.values.insert(key, height);
        }
        height
    }
}

impl<K> std::fmt::Debug for HeightMemo<K> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("HeightMemo")
    }
}

impl<K: Default> Clone for HeightMemo<K> {
    fn clone(&self) -> Self {
        Self::default()
    }
}

fn base_vertex_height(p: Vec2, map: &crate::replay::MapData) -> f32 {
    height_at(p) + mass_height(p, map) + iso_corridor::height(p, map)
}

fn base_planar_height(p: Vec2, map: &crate::replay::MapData) -> f32 {
    let (triangle, weights) = cell_triangle(p, map, GROUND_SPACING);
    triangle
        .into_iter()
        .zip(weights)
        .map(|(v, w)| base_vertex_height(v, map) * w)
        .sum()
}

// Used only while building shelf vertices. Dynamic actors sample the planar
// triangles below, rather than this analytic field between grid points.
fn shelf_vertex_height(p: Vec2, known: &[Region], map: &crate::replay::MapData) -> f32 {
    let base = base_vertex_height(p, map);
    if shelf_value(p, known) >= 0.0 {
        let shelf = glacier_height(p, known, map);
        let old = if shelf > base {
            shelf + 0.25
        } else if glacial_strata(p, map).0 > 0.0 {
            base + 0.25
        } else {
            base
        };
        let reach = smooth(52.0, 87.0, p.x);
        if reach > 0.0 {
            let joined = base_planar_height(p, map).max(shelf) + 0.25;
            return old + (joined - old) * reach + iso_rime_region::ice_delta(p, map);
        }
        return old + iso_rime_region::ice_delta(p, map);
    }
    base
}

fn cell_triangle(p: Vec2, map: &crate::replay::MapData, spacing: f32) -> ([Vec2; 3], [f32; 3]) {
    let (lo, hi) = world_bounds(map);
    // The ground grid uses the terrain mesh's own axes, refined over baked
    // landform patches, so feet sample the triangles the GPU draws.
    let axes =
        landform_patch::grid_axes(lo, hi, map, (spacing != GROUND_SPACING).then_some(spacing));
    let (_, x0, dx) = axes.0.locate(p.x);
    let (_, y0, dy) = axes.1.locate(p.y);
    let fx = ((p.x - x0) / dx).clamp(0.0, 1.0);
    let fy = ((p.y - y0) / dy).clamp(0.0, 1.0);
    let p00 = Vec2::new(x0, y0);
    let p11 = Vec2::new(x0 + dx, y0 + dy);
    if fy <= fx {
        ([p00, p11, Vec2::new(x0 + dx, y0)], [1.0 - fx, fy, fx - fy])
    } else {
        ([p00, Vec2::new(x0, y0 + dy), p11], [1.0 - fy, fy - fx, fx])
    }
}

fn clip_polygon(polygon: &[Vec2], signed: impl Fn(Vec2) -> f32) -> Vec<Vec2> {
    let mut clipped = Vec::with_capacity(4);
    for i in 0..polygon.len() {
        let a = polygon[i];
        let b = polygon[(i + 1) % polygon.len()];
        let va = signed(a);
        let vb = signed(b);
        if va >= 0.0 {
            clipped.push(a);
        }
        if (va >= 0.0) != (vb >= 0.0) {
            clipped.push(a.lerp(b, va / (va - vb)));
        }
    }
    clipped
}

fn clip_shelf_triangle(
    triangle: [Vec2; 3],
    known: &[Region],
    map: &crate::replay::MapData,
) -> Vec<Vec2> {
    let outside_regions = clip_polygon(&triangle, |p| shelf_value(p, known));
    // The shelf's coarser triangles otherwise interpolate across the public
    // road cut and reveal the terrain below as broken islands. Cut its mesh
    // at the same public corridor before sampling actor ground contact.
    // The centerline bends at most 1.8 m off its chord, so a 16 m chord cut
    // covers the entire road and shoulder without the profile's full search.
    clip_polygon(&outside_regions, |p| route_distance(p, map) - 16.0)
}

fn barycentric(p: Vec2, a: Vec2, b: Vec2, c: Vec2) -> Option<[f32; 3]> {
    let area = (b - a).perp_dot(c - a);
    if area.abs() < 1e-6 {
        return None;
    }
    let wb = (p - a).perp_dot(c - a) / area;
    let wc = (b - a).perp_dot(p - a) / area;
    let wa = 1.0 - wb - wc;
    (wa.min(wb).min(wc) >= -1e-4).then_some([wa, wb, wc])
}

/// Sample the same planar terrain and clipped shelf triangles that the GPU
/// draws. Analytic relief at an arbitrary point can sit several meters above
/// a mesh cell, leaving an actor visibly suspended in midair.
pub(crate) fn visible_ground_height(p: Vec2, known: &[Region], replay: &ReplayRes) -> f32 {
    sample_visible_ground(p, known, replay, &replay.map)
}

/// The seat map grows as observations arrive. A node first reported after
/// the playhead must not raise a thermal ridge under an earlier footstep.
/// A seat frame includes remembered nodes as well as those still in sight.
pub(crate) fn seat_ground_height(
    p: Vec2,
    replay: &ReplayRes,
    fog: &crate::overlay_fog::FogView,
) -> f32 {
    let mut earlier;
    let map = if replay
        .map
        .resources
        .iter()
        .all(|n| fog.nodes.contains_key(&n.id))
    {
        &replay.map
    } else {
        earlier = replay.map.clone();
        earlier.resources.retain(|n| fog.nodes.contains_key(&n.id));
        &earlier
    };
    let known: Vec<_> = super::regions::on_map(map)
        .into_iter()
        .filter(|r| super::regions::region_known(fog, r.zone))
        .collect();
    sample_visible_ground(p, &known, replay, map)
}

fn sample_visible_ground(
    p: Vec2,
    known: &[Region],
    replay: &ReplayRes,
    fallback: &crate::replay::MapData,
) -> f32 {
    let installed = super::installed_terrain::inputs(replay);
    let map = installed
        .as_ref()
        .map_or(fallback, |snapshot| &snapshot.map);
    let applied = installed.as_ref().map(|snapshot| {
        snapshot
            .known
            .iter()
            .filter(|region| known.iter().any(|allowed| allowed.zone == region.zone))
            .cloned()
            .collect::<Vec<_>>()
    });
    let known = applied.as_deref().unwrap_or(known);
    let source = (
        replay.generation,
        installed.as_ref().map(|s| s.revision),
        map,
    );
    let regions = known
        .iter()
        .map(|r| {
            (
                r.zone,
                [
                    r.center.x.to_bits(),
                    r.center.y.to_bits(),
                    r.radius.to_bits(),
                ],
                r.biome as u8,
            )
        })
        .collect();
    let height = replay
        .ground_memo
        .get(source, (p.x.to_bits(), p.y.to_bits(), regions), || {
            installed
                .as_ref()
                .and_then(|snapshot| snapshot.foundation.as_ref())
                .and_then(|foundation| foundation.sample(p))
                .unwrap_or_else(|| {
                    ground_height_with(p, known, map, |vertex| {
                        replay.height_memo.get(
                            source,
                            (vertex.x.to_bits(), vertex.y.to_bits()),
                            || base_vertex_height(vertex, map),
                        )
                    })
                })
        });
    super::station_layout::inputs(replay)
        .filter(|layout| known.iter().any(|r| r.zone == layout.zone))
        .filter(|layout| {
            layout.foundation.as_ref().is_none_or(|foundation| {
                installed
                    .as_ref()
                    .and_then(|s| s.foundation.as_ref())
                    .is_some_and(|s| s.foundation == *foundation)
            })
        })
        .map_or(height, |layout| layout.standing_height(p, height))
}

/// The same pure math for offline builders and the installed public surface.
/// A live replacement never makes the sampler read a map the primary mesh
/// has not installed. Applied known regions are intersected with the caller's current permission.
pub(crate) fn ground_height_on_map(p: Vec2, known: &[Region], map: &crate::replay::MapData) -> f32 {
    ground_height_with(p, known, map, |vertex| base_vertex_height(vertex, map))
}

fn ground_height_with(
    p: Vec2,
    known: &[Region],
    map: &crate::replay::MapData,
    vertex_height: impl Fn(Vec2) -> f32 + Copy,
) -> f32 {
    let (base_triangle, weights) = cell_triangle(p, map, GROUND_SPACING);
    let corner_heights = base_triangle.map(&vertex_height);
    let center = base_triangle.into_iter().sum::<Vec2>() / 3.0;
    let base = if super::iso_thermal_mesh::refine_triangle(center, known, map) {
        let outer_edges = super::iso_thermal_mesh::outer_edges(base_triangle, known, map);
        super::iso_thermal_mesh::height_within(
            base_triangle,
            weights,
            corner_heights,
            outer_edges,
            vertex_height,
        )
    } else {
        corner_heights
            .into_iter()
            .zip(weights)
            .map(|(h, w)| h * w)
            .sum()
    };
    // Baked patches move the base triangle's corners, as the mesh does.
    let active: Vec<_> = landform_patch::visible(known, map).collect();
    let base = base
        + base_triangle
            .into_iter()
            .zip(weights)
            .map(|(vertex, weight)| landform_patch::delta(vertex, &active) * weight)
            .sum::<f32>();
    if !legacy_shelf(map) || rime_field_visible(known, map) {
        return base;
    }
    if shelf_value(p, known) < 0.0 {
        return base;
    }
    let (shelf_triangle, _) = cell_triangle(p, map, 6.0);
    let clipped = clip_shelf_triangle(shelf_triangle, known, map);
    if clipped.len() >= 3 {
        for i in 1..clipped.len() - 1 {
            let vertices = [clipped[0], clipped[i], clipped[i + 1]];
            if let Some(weights) = barycentric(p, vertices[0], vertices[1], vertices[2]) {
                return vertices
                    .into_iter()
                    .zip(weights)
                    .map(|(v, w)| shelf_vertex_height(v, known, map) * w)
                    .sum();
            }
        }
    }
    base
}

fn glacier_color(p: Vec2, known: &[Region], replay: &ReplayRes, slope: f32) -> [f32; 4] {
    let tone = smooth(0.0, 90.0, shelf_axis(p));
    let shade = 0.02 * ((p.x * 0.10).sin() + (p.y * 0.08).cos());
    let eroded =
        smooth(0.16, 0.65, slope) * smooth(2.0, 12.0, glacier_relief(p, known, &replay.map));
    let weathering = (shelf_axis(p) * 0.12 + (p.x * 0.05).sin()).sin() * 0.025;
    let (_, cut, lip, scarp) = ice_structure(p);
    let structure = smooth(2.0, 12.0, glacier_relief(p, known, &replay.map))
        * smooth(12.0, 42.0, route_distance(p, &replay.map));
    let mut rgb = Vec3::new(0.57, 0.67, 0.68)
        .lerp(Vec3::new(0.76, 0.83, 0.80), tone)
        .lerp(Vec3::new(0.30, 0.43, 0.47), eroded * 0.72)
        .lerp(
            Vec3::new(0.24, 0.38, 0.42),
            (cut * 0.7 + scarp * 0.45) * structure,
        )
        .lerp(Vec3::new(0.82, 0.87, 0.82), lip * structure * 0.42)
        + Vec3::splat(shade + weathering);
    if known
        .iter()
        .any(|region| is_rime_glass_zone(&replay.map, region.zone))
    {
        let (height, exposure, cap) = glacial_strata(p, &replay.map);
        if height > 0.0 {
            let mineral = Vec3::new(0.30, 0.43, 0.47).lerp(Vec3::new(0.62, 0.77, 0.79), cap * 0.79);
            rgb = rgb.lerp(mineral, (exposure * 0.74 + cap * 0.24).clamp(0.0, 0.85));
        }
    }
    // Snow and exposed mineral share a weathered shoulder at the front.
    let shoulder = smooth(0.0, 96.0, shelf_value(p, known));
    let ground = Vec3::new(0.29, 0.39, 0.41) + Vec3::splat(shade * 0.5);
    let frontage = smooth(52.0, 87.0, p.x) * (1.0 - smooth(220.0, 275.0, p.x));
    rgb = rgb.lerp(ground.lerp(rgb, shoulder), frontage);
    Color::srgb(rgb.x, rgb.y, rgb.z).to_linear().to_f32_array()
}

fn shelf_triangle(
    triangle: [Vec2; 3],
    known: &[Region],
    replay: &ReplayRes,
    positions: &mut Vec<[f32; 3]>,
    normals: &mut Vec<[f32; 3]>,
    colors: &mut Vec<[f32; 4]>,
) {
    let clipped = clip_shelf_triangle(triangle, known, &replay.map);
    if clipped.len() < 3 {
        return;
    }
    let make = |p: Vec2| Vec3::new(p.x, shelf_vertex_height(p, known, &replay.map), p.y);
    for i in 1..clipped.len() - 1 {
        let a = clipped[0];
        let b = clipped[i];
        let c = clipped[i + 1];
        let mut triangle = [make(a), make(b), make(c)];
        if (triangle[1] - triangle[0])
            .cross(triangle[2] - triangle[0])
            .y
            < 0.0
        {
            triangle.swap(1, 2);
        }
        for vertex in triangle {
            let q = vertex.xz();
            let dx = (shelf_vertex_height(q + Vec2::X, known, &replay.map)
                - shelf_vertex_height(q - Vec2::X, known, &replay.map))
                * 0.5;
            let dz = (shelf_vertex_height(q + Vec2::Y, known, &replay.map)
                - shelf_vertex_height(q - Vec2::Y, known, &replay.map))
                * 0.5;
            positions.push(vertex.to_array());
            normals.push(Vec3::new(-dx, 1.0, -dz).normalize().to_array());
            colors.push(glacier_color(q, known, replay, dx.abs() + dz.abs()));
        }
    }
    // The shelf top is clipped around known work sites. Give the Rime and
    // Glass cut a true exposed side face down to the same public terrain,
    // rather than leaving an open edge that looks like a torn overlay.
    for i in 0..clipped.len() {
        let a = clipped[i];
        let b = clipped[(i + 1) % clipped.len()];
        if shelf_value(a, known).abs() > 0.2 || shelf_value(b, known).abs() > 0.2 {
            continue;
        }
        let middle = (a + b) * 0.5;
        let Some(site) = known.iter().find(|region| {
            is_rime_glass_zone(&replay.map, region.zone)
                && (middle.distance(region.center) - region.radius * 1.37).abs() < 3.0
        }) else {
            continue;
        };
        let toward = (site.center - middle).normalize_or_zero();
        let facing = Vec3::new(toward.x, 0.0, toward.y);
        let level = |q: Vec2, t: f32| {
            let foot = base_vertex_height(q, &replay.map);
            let top = shelf_vertex_height(q, known, &replay.map);
            let lip = if (0.70..0.95).contains(&t) { 1.1 } else { 0.0 };
            Vec3::new(
                q.x + toward.x * lip,
                foot + (top - foot) * t,
                q.y + toward.y * lip,
            )
        };
        if (shelf_vertex_height(a, known, &replay.map) - base_vertex_height(a, &replay.map))
            .min(shelf_vertex_height(b, known, &replay.map) - base_vertex_height(b, &replay.map))
            < 2.0
        {
            continue;
        }
        for (j, (bottom, top, color)) in [
            (0.0, 0.42, Color::srgb(0.27, 0.37, 0.39)),
            (0.42, 0.82, Color::srgb(0.36, 0.52, 0.56)),
            (0.82, 1.0, Color::srgb(0.58, 0.73, 0.75)),
        ]
        .into_iter()
        .enumerate()
        {
            let tint = if j == 1 && (middle.x * 0.13 + middle.y * 0.07).sin() > 0.3 {
                Color::srgb(0.31, 0.45, 0.49)
            } else {
                color
            };
            let lo_a = level(a, bottom);
            let lo_b = level(b, bottom);
            let hi_a = level(a, top);
            let hi_b = level(b, top);
            append_contact_triangle(positions, normals, colors, [lo_a, hi_a, hi_b], facing, tint);
            append_contact_triangle(positions, normals, colors, [lo_a, hi_b, lo_b], facing, tint);
        }
    }
}

/// The shelf's 6 m cells over the world bounds.
fn shelf_grid(replay: &ReplayRes) -> (Vec2, Vec2, usize, usize) {
    let (lo, hi) = world_bounds(&replay.map);
    let width = hi - lo;
    let nx = (width.x / 6.0).ceil().max(2.0) as usize;
    let ny = (width.y / 6.0).ceil().max(2.0) as usize;
    (lo, width, nx, ny)
}

/// One shelf cell's two triangles, cut back where this view knows a biome.
fn shelf_cell(replay: &ReplayRes, known: &[Region], ix: usize, iy: usize) -> ShelfCell {
    let (lo, width, nx, ny) = shelf_grid(replay);
    let x0 = lo.x + width.x * ix as f32 / nx as f32;
    let x1 = lo.x + width.x * (ix + 1) as f32 / nx as f32;
    let y0 = lo.y + width.y * iy as f32 / ny as f32;
    let y1 = lo.y + width.y * (iy + 1) as f32 / ny as f32;
    let corners = [
        Vec2::new(x0, y0),
        Vec2::new(x1, y0),
        Vec2::new(x1, y1),
        Vec2::new(x0, y1),
    ];
    let mut cell = ShelfCell {
        center: (corners[0] + corners[2]) * 0.5,
        ..default()
    };
    for triangle in [
        [corners[0], corners[2], corners[1]],
        [corners[0], corners[3], corners[2]],
    ] {
        shelf_triangle(
            triangle,
            known,
            replay,
            &mut cell.positions,
            &mut cell.normals,
            &mut cell.colors,
        );
    }
    cell
}

/// How far a known zone reaches into the shelf: its cut (1.37 radii), the
/// relief falloff beyond the cut (at most 71 m) and a cell's half diagonal.
fn shelf_reach(region: &Region) -> f32 {
    region.radius * 1.37 + 71.0 + 6.0
}

/// Rebuild the shelf cells the known set affects: all of them the first
/// time or when the glacier becomes known (its color reads that), else
/// only cells near zones that entered or left the known set.
fn update_shelf_cells(
    cells: &mut Vec<ShelfCell>,
    replay: &ReplayRes,
    known: &[Region],
    changed: &[Region],
    rebuild_all: bool,
) {
    let (_, _, nx, ny) = shelf_grid(replay);
    if rebuild_all || cells.len() != nx * ny {
        *cells = (0..ny)
            .flat_map(|iy| (0..nx).map(move |ix| (ix, iy)))
            .map(|(ix, iy)| shelf_cell(replay, known, ix, iy))
            .collect();
        return;
    }
    for (at, cell) in cells.iter_mut().enumerate() {
        if changed
            .iter()
            .any(|region| cell.center.distance(region.center) < shelf_reach(region))
        {
            *cell = shelf_cell(replay, known, at % nx, at / nx);
        }
    }
}

/// One irregular pale ice shelf, cut back only where this view knows a
/// biome. Unknown zone positions never affect its shape.
fn glacier_shelf(replay: &ReplayRes, cells: &[ShelfCell]) -> Mesh {
    let (lo, width, _, _) = shelf_grid(replay);
    let count: usize = cells.iter().map(|cell| cell.positions.len()).sum();
    let mut positions = Vec::with_capacity(count);
    let mut normals = Vec::with_capacity(count);
    let mut colors = Vec::with_capacity(count);
    for cell in cells {
        positions.extend_from_slice(&cell.positions);
        normals.extend_from_slice(&cell.normals);
        colors.extend_from_slice(&cell.colors);
    }
    mesh_from_vertices(positions, normals, colors, lo, lo + width)
}

/// Minimum relief between a fracture piece and the drawn shelf. The
/// original vertices add 0.42 world units, while shelf vertices add 0.25.
const FRACTURE_RELIEF: f64 = 0.17;

/// The height gap is linear on the intersection of two triangle planes,
/// so its minimum lies at an intersection polygon vertex. Work in f64
/// from the actual f32 mesh vertices to retain narrow edge intersections.
fn fracture_triangle_lift(plate: [Vec3; 3], shelf: [Vec3; 3]) -> f64 {
    use bevy::math::DVec2;
    let xz = |v: Vec3| DVec2::new(f64::from(v.x), f64::from(v.z));
    let a = plate.map(xz);
    let b = shelf.map(xz);
    let area_a = (a[1] - a[0]).perp_dot(a[2] - a[0]);
    let area_b = (b[1] - b[0]).perp_dot(b[2] - b[0]);
    if area_a == 0.0 || area_b == 0.0 {
        return 0.0;
    }
    let mut polygon = a.to_vec();
    for edge in 0..3 {
        let origin = b[edge];
        let direction = b[(edge + 1) % 3] - origin;
        let side = |point: DVec2| direction.perp_dot(point - origin) * area_b.signum();
        let mut clipped = Vec::with_capacity(6);
        for i in 0..polygon.len() {
            let start = polygon[i];
            let end = polygon[(i + 1) % polygon.len()];
            let ds = side(start);
            let de = side(end);
            if ds >= 0.0 {
                clipped.push(start);
            }
            if (ds < 0.0) != (de < 0.0) {
                clipped.push(start + (end - start) * (ds / (ds - de)));
            }
        }
        polygon = clipped;
        if polygon.is_empty() {
            return 0.0;
        }
    }
    let height = |point: DVec2, vertices: [Vec3; 3], projected: [DVec2; 3], area: f64| {
        let wb = (point - projected[0]).perp_dot(projected[2] - projected[0]) / area;
        let wc = (projected[1] - projected[0]).perp_dot(point - projected[0]) / area;
        f64::from(vertices[0].y) * (1.0 - wb - wc)
            + f64::from(vertices[1].y) * wb
            + f64::from(vertices[2].y) * wc
    };
    polygon.into_iter().fold(0.0_f64, |lift, point| {
        lift.max(
            FRACTURE_RELIEF + height(point, shelf, b, area_b) - height(point, plate, a, area_a),
        )
    })
}

/// Visit only the cells beneath this rigid piece, plus one cell for the
/// clipped shelf's 1.1 world unit side lip and floating-point boundaries.
fn fracture_cell_range(replay: &ReplayRes, vertices: &[[f32; 3]]) -> [usize; 4] {
    let (lo, width, nx, ny) = shelf_grid(replay);
    let mut min = Vec2::splat(f32::INFINITY);
    let mut max = Vec2::splat(f32::NEG_INFINITY);
    for vertex in vertices {
        let point = Vec2::new(vertex[0], vertex[2]);
        min = min.min(point);
        max = max.max(point);
    }
    let range = |low: f32, high: f32, origin: f32, width: f32, count: usize| {
        let cell = f64::from(width) / count as f64;
        let first = ((f64::from(low) - f64::from(origin)) / cell).floor() as isize - 1;
        let last = ((f64::from(high) - f64::from(origin)) / cell).floor() as isize + 1;
        [
            first.clamp(0, count as isize - 1) as usize,
            last.clamp(0, count as isize - 1) as usize,
        ]
    };
    let x = range(min.x, max.x, lo.x, width.x, nx);
    let y = range(min.y, max.y, lo.y, width.y, ny);
    [x[0], x[1], y[0], y[1]]
}

fn fracture_lift(replay: &ReplayRes, cells: &[ShelfCell], vertices: &[[f32; 3]]) -> f32 {
    // Startup has not published any shelf triangles yet. The first fog
    // update rebuilds the shelf and its pieces together from current cells.
    if cells.is_empty() {
        return 0.0;
    }
    let (_, _, nx, ny) = shelf_grid(replay);
    assert_eq!(cells.len(), nx * ny);
    let [x0, x1, y0, y1] = fracture_cell_range(replay, vertices);
    let mut lift = 0.0_f64;
    for iy in y0..=y1 {
        for ix in x0..=x1 {
            for shelf in cells[iy * nx + ix].positions.as_chunks::<3>().0 {
                let shelf = std::array::from_fn(|i| Vec3::from_array(shelf[i]));
                for plate in vertices.as_chunks::<3>().0 {
                    let plate = std::array::from_fn(|i| Vec3::from_array(plate[i]));
                    lift = lift.max(fracture_triangle_lift(plate, shelf));
                }
            }
        }
    }
    if lift > 0.0 {
        (lift as f32).next_up()
    } else {
        0.0
    }
}

/// Shallow fracture pieces add physical relief along the ice shelf.
fn glacier_plates(replay: &ReplayRes, known: &[Region], cells: &[ShelfCell]) -> Mesh {
    let (lo, hi) = world_bounds(&replay.map);
    let area = (hi.x - lo.x) * (hi.y - lo.y);
    let attempts = (area / 900.0).clamp(55.0, 200.0) as u32;
    let mut positions = Vec::new();
    let mut normals = Vec::new();
    let mut colors = Vec::new();
    for i in 0..attempts {
        let p = Vec2::new(
            lo.x + (hi.x - lo.x) * hash(i, 19, 0x813a),
            lo.y + (hi.y - lo.y) * hash(i, 31, 0x5c71),
        );
        if known.iter().any(|region| {
            is_rime_glass_zone(&replay.map, region.zone)
                && p.distance(region.center) < region.radius * 2.7 + 25.0
        }) {
            // Small detached plates cut across the new public scarp. Its
            // strata now provide the relief here, so omit these old pieces.
            continue;
        }
        if shelf_value(p, known) < 13.0 {
            continue;
        }
        let broad = 3.0 + 3.0 * hash(i, 7, 0x772e);
        let long = broad * (1.5 + hash(i, 11, 0x49e2) * 0.5);
        let angle = -0.55 + hash(i, 13, 0x8b22) * 0.6;
        let direction = Vec2::from_angle(angle);
        let across = Vec2::new(-direction.y, direction.x);
        let top = Color::srgb(0.56, 0.68, 0.70);
        let lit = Color::srgb(0.66, 0.76, 0.76);
        let center = Vec3::new(p.x, glacier_height(p, known, &replay.map) + 0.46, p.y);
        let mut inner = [Vec3::ZERO; 6];
        for (j, vertex) in inner.iter_mut().enumerate() {
            let a = j as f32 * std::f32::consts::TAU / 6.0;
            let offset = direction * a.cos() * long + across * a.sin() * broad;
            let q = p + offset;
            let y = glacier_height(q, known, &replay.map);
            *vertex = Vec3::new(q.x, y + 0.42, q.y);
        }
        let start = positions.len();
        for j in 0..6 {
            let next = (j + 1) % 6;
            append_triangle(
                &mut positions,
                &mut normals,
                &mut colors,
                [center, inner[j], inner[next]],
                if j % 3 == 0 { lit } else { top },
            );
        }
        // Lift the complete piece against the triangles currently drawn
        // beneath it. Keep its shape, normals, colors and triangle order;
        // changing material bias would leave intersecting physical faces.
        let lift = fracture_lift(replay, cells, &positions[start..]);
        for vertex in &mut positions[start..] {
            vertex[1] += lift;
        }
    }
    mesh_from_vertices(positions, normals, colors, lo, hi)
}

/// Target spacing in meters of the terrain vertex grid. `iso_world` builds
/// the mesh on it and actor contact samples the same triangles.
pub(crate) const GROUND_SPACING: f32 = 2.0;

fn state_visible(fog: &FogView, zone: u32) -> bool {
    !fog.on || fog.zones.get(&zone) == Some(&FogState::InView)
}

pub fn spawn_surfaces(
    mut commands: Commands,
    terrain: Res<IsoTerrain>,
    replay: Res<ReplayRes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    let regions = regions::regions(&replay);
    let land = materials.add(StandardMaterial {
        base_color: Color::WHITE,
        perceptual_roughness: 0.88,
        ..default()
    });
    let water = materials.add(StandardMaterial {
        base_color: Color::WHITE,
        metallic: 0.08,
        perceptual_roughness: 0.27,
        ..default()
    });
    // The shelf shares the layered terrain material, so ice, snow and rock
    // continue across its seam with the ground.
    let snow = terrain.material();
    commands.insert_resource(SurfaceMaterials { water });
    let glacier = spawn_glacier(&mut commands, &replay, &mut meshes, snow);
    commands.insert_resource(glacier);
    for region in regions {
        if region.biome == Biome::Camp {
            continue;
        }
        let appearance = Appearance {
            state: SurfaceState::Frozen,
            thaw_step: 0,
        };
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            SurfaceZone {
                zone: region.zone,
                region: region.clone(),
                appearance: None,
            },
            Mesh3d(meshes.add(surface_mesh(&region, appearance))),
            MeshMaterial3d(land.clone()),
            RenderLayers::layer(0),
            Visibility::Hidden,
        ));
    }
}

fn spawn_glacier(
    commands: &mut Commands,
    replay: &ReplayRes,
    meshes: &mut Assets<Mesh>,
    snow: Handle<super::iso_thermal_material::ThermalTerrainMaterial>,
) -> GlacierMeshes {
    let legacy = legacy_shelf(&replay.map);
    // An empty hidden mesh still reaches the render allocator. Generated maps
    // have no shelf to fill, so retain lifecycle slots without publishing one.
    let (shelf, plates) = if legacy {
        (
            meshes.add(glacier_shelf(replay, &[])),
            meshes.add(glacier_plates(replay, &[], &[])),
        )
    } else {
        (Handle::default(), Handle::default())
    };
    let shelf_visibility = if legacy {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    let shelf_entity = commands
        .spawn((
            DespawnOnExit(ViewState::Ready),
            shelf_visibility,
            MeshMaterial3d(snow.clone()),
            RenderLayers::layer(0),
        ))
        .id();
    let plates_entity = commands
        .spawn((
            DespawnOnExit(ViewState::Ready),
            shelf_visibility,
            MeshMaterial3d(snow),
            RenderLayers::layer(0),
        ))
        .id();
    if legacy {
        commands.entity(shelf_entity).insert(Mesh3d(shelf.clone()));
        commands
            .entity(plates_entity)
            .insert(Mesh3d(plates.clone()));
    }
    GlacierMeshes {
        shelf,
        plates,
        shelf_entity,
        plates_entity,
        known: Vec::new(),
        cells: Vec::new(),
        glacier_known: None,
    }
}

#[allow(clippy::too_many_arguments)]
pub fn update_surfaces(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    materials: Res<SurfaceMaterials>,
    sheets: Option<Res<super::water::Sheets>>,
    mut glacier: ResMut<GlacierMeshes>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut zones: Query<(
        &mut SurfaceZone,
        &Mesh3d,
        &mut MeshMaterial3d<StandardMaterial>,
        &mut Visibility,
    )>,
) {
    let known: Vec<_> = regions::regions(&replay)
        .into_iter()
        .filter(|region| regions::region_known(&fog, region.zone))
        .collect();
    let known_ids: Vec<_> = known.iter().map(|region| region.zone).collect();
    // Generated maps never draw the reference glacier. Keep their flood
    // surfaces below, without rebuilding the hidden shelf on discoveries.
    if legacy_shelf(&replay.map) && glacier.known != known_ids {
        let visibility = if !legacy_shelf(&replay.map) || rime_field_visible(&known, &replay.map) {
            Visibility::Hidden
        } else {
            Visibility::Visible
        };
        commands.entity(glacier.shelf_entity).insert(visibility);
        commands.entity(glacier.plates_entity).insert(visibility);
        let glacier_known = known
            .iter()
            .any(|region| is_rime_glass_zone(&replay.map, region.zone));
        let changed: Vec<Region> = regions::regions(&replay)
            .into_iter()
            .filter(|region| {
                glacier.known.contains(&region.zone) != known_ids.contains(&region.zone)
            })
            .collect();
        let rebuild_all = glacier.glacier_known != Some(glacier_known);
        let glacier = &mut *glacier;
        update_shelf_cells(&mut glacier.cells, &replay, &known, &changed, rebuild_all);
        if !rebuild_all && super::iso_world::verify_terrain() {
            let mut full = Vec::new();
            update_shelf_cells(&mut full, &replay, &known, &[], true);
            let same = full.iter().zip(&glacier.cells).all(|(a, b)| {
                a.positions == b.positions && a.colors == b.colors && a.normals == b.normals
            });
            println!("shelf-verify: incremental matches full: {same}");
        }
        glacier.glacier_known = Some(glacier_known);
        if let Some(mut mesh) = meshes.get_mut(&glacier.shelf) {
            *mesh = glacier_shelf(&replay, &glacier.cells);
        }
        if let Some(mut mesh) = meshes.get_mut(&glacier.plates) {
            *mesh = glacier_plates(&replay, &known, &glacier.cells);
        }
        glacier.known = known_ids;
    }
    let Some(frame) = replay.try_frame(playback.tick) else {
        return;
    };
    for (mut zone, mesh_handle, mut material, mut visibility) in &mut zones {
        let current = state_visible(&fog, zone.zone);
        let Some(state) = frame
            .zones
            .as_ref()
            .and_then(|states| states.iter().find(|z| z.id == zone.zone))
        else {
            *visibility = Visibility::Hidden;
            continue;
        };
        if !current {
            *visibility = Visibility::Hidden;
            continue;
        }
        let next = Appearance {
            state: SurfaceState::from_terrain(&state.terrain),
            thaw_step: (state.thaw.clamp(0.0, 1.0) * 10.0).floor() as u8,
        };
        // Dry terrain states are vertex colors on the continuous terrain
        // mesh. Only flooded ground needs a separate reflective surface.
        // A zone under a water sheet (`water.rs`) shows that water alone.
        let sheet = sheets.as_ref().is_some_and(|s| s.0.contains(&zone.zone));
        if next.state != SurfaceState::Flooded || sheet {
            *visibility = Visibility::Hidden;
            zone.appearance = None;
            continue;
        }
        *visibility = Visibility::Inherited;
        if zone.appearance == Some(next) {
            continue;
        }
        if let Some(mut mesh) = meshes.get_mut(&mesh_handle.0) {
            *mesh = surface_mesh(&zone.region, next);
        }
        material.0 = materials.water.clone();
        zone.appearance = Some(next);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn recorded_shelf_view() -> (ReplayRes, Vec<Region>) {
        use crate::seat::{model, state};
        let mut seat = state::SeatState::default();
        let mut replay = crate::replay::Replay::default();
        let mut world = model::SeatWorld::default();
        let mut frames = model::SeatFrames::default();
        for message in crate::seat::fixtures::session()
            .into_iter()
            .take_while(|message| message.seq() <= 3244)
        {
            match seat.apply(message) {
                state::Change::NewSession => {
                    (replay, world) = model::replay_from_hello(seat.hello.as_ref().unwrap());
                    frames.0.clear();
                }
                state::Change::View(view) => {
                    if replay.subsystems.is_empty() {
                        replay.subsystems = model::subsystems(&view.obs);
                    }
                    model::grow_nodes(&mut replay, &view.obs);
                    let (frame, seat_frame) = model::frames_from_view(
                        &replay,
                        &mut world,
                        seat.hello.as_ref().unwrap(),
                        view.tick,
                        &view.obs,
                    );
                    replay.push_frame(frame);
                    frames.push(seat_frame);
                }
                _ => {}
            }
        }
        assert_eq!(replay.frames.last().unwrap().tick, 3273);
        let fog = frames.fog_view(3273.0, seat.hello.as_ref().unwrap().seat as usize);
        let replay = ReplayRes(replay);
        let known = regions::regions(&replay)
            .into_iter()
            .filter(|region| regions::region_known(&fog, region.zone))
            .collect();
        (replay, known)
    }

    #[test]
    fn recorded_fracture_piece_clears_actual_clipped_shelf() {
        let (replay, known) = recorded_shelf_view();
        let mut cells = Vec::new();
        update_shelf_cells(&mut cells, &replay, &known, &[], true);
        let plates = glacier_plates(&replay, &known, &cells);
        let Some(bevy::mesh::VertexAttributeValues::Float32x3(vertices)) =
            plates.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!("fracture positions");
        };
        // This vertex belongs to the fracture face intersecting the snow
        // pixel in the recorded direct/returned camera pair. Query the
        // real clipped triangles rather than the analytic height function.
        let vertex = vertices
            .iter()
            .find(|vertex| {
                (vertex[0] + 146.04416).abs() < 0.0001 && (vertex[2] - 199.69409).abs() < 0.0001
            })
            .expect("recorded fracture vertex");
        let point = Vec2::new(vertex[0], vertex[2]);
        let shelf_height = cells
            .iter()
            .flat_map(|cell| cell.positions.as_chunks::<3>().0)
            .filter_map(|triangle| {
                let weights = barycentric(
                    point,
                    Vec2::new(triangle[0][0], triangle[0][2]),
                    Vec2::new(triangle[1][0], triangle[1][2]),
                    Vec2::new(triangle[2][0], triangle[2][2]),
                )?;
                Some((0..3).map(|i| triangle[i][1] * weights[i]).sum::<f32>())
            })
            .reduce(f32::max)
            .expect("actual shelf under fracture");
        let gap = vertex[1] - shelf_height;
        assert!(gap >= 0.17 - 0.0001, "fracture/shelf gap {gap}");
    }

    #[test]
    fn fracture_overlap_handles_slope_edges_and_disjoint_triangles() {
        let plate = [
            Vec3::ZERO,
            Vec3::new(4.0, 0.0, 0.0),
            Vec3::new(0.0, 0.0, 4.0),
        ];
        // No plate vertex lies in this shelf face. Its highest overlap
        // occurs at a crossing edge, which vertex-only sampling misses.
        let shelf = [
            Vec3::new(1.0, 1.0, -1.0),
            Vec3::new(3.0, 3.0, 1.0),
            Vec3::new(1.0, 1.0, 3.0),
        ];
        assert!((fracture_triangle_lift(plate, shelf) - 3.17).abs() < 1e-10);
        let mut reversed = shelf;
        reversed.swap(1, 2);
        assert_eq!(
            fracture_triangle_lift(plate, shelf),
            fracture_triangle_lift(plate, reversed)
        );
        let disjoint = shelf.map(|p| p + Vec3::X * 10.0);
        assert_eq!(fracture_triangle_lift(plate, disjoint), 0.0);
        let edge = [
            Vec3::new(4.0, 2.0, 0.0),
            Vec3::new(6.0, 2.0, 0.0),
            Vec3::new(4.0, 2.0, 2.0),
        ];
        assert!((fracture_triangle_lift(plate, edge) - 2.17).abs() < 1e-10);
        assert_eq!(fracture_triangle_lift(plate, [Vec3::ZERO; 3]), 0.0);
        let lifted = plate.map(|p| p + Vec3::Y * 4.0);
        assert_eq!(fracture_triangle_lift(lifted, shelf), 0.0);
    }

    fn mesh_positions(mesh: &Mesh) -> &[[f32; 3]] {
        match mesh.attribute(Mesh::ATTRIBUTE_POSITION).unwrap() {
            bevy::mesh::VertexAttributeValues::Float32x3(vertices) => vertices,
            _ => panic!("mesh positions"),
        }
    }

    #[test]
    fn fracture_translation_preserves_faces_and_bounds_local_work() {
        let (replay, known) = recorded_shelf_view();
        let mut cells = Vec::new();
        update_shelf_cells(&mut cells, &replay, &known, &[], true);
        let original = glacier_plates(&replay, &known, &[]);
        let separated = glacier_plates(&replay, &known, &cells);
        for attribute in [
            Mesh::ATTRIBUTE_NORMAL,
            Mesh::ATTRIBUTE_COLOR,
            Mesh::ATTRIBUTE_UV_0,
        ] {
            assert_eq!(
                original.attribute(attribute),
                separated.attribute(attribute)
            );
        }
        assert_eq!(original.indices(), separated.indices());
        assert_eq!(original.count_vertices(), separated.count_vertices());
        let mut moved = 0;
        for (before, after) in mesh_positions(&original)
            .as_chunks::<18>()
            .0
            .iter()
            .zip(mesh_positions(&separated).as_chunks::<18>().0)
        {
            let lift = after[0][1] - before[0][1];
            moved += usize::from(lift > 0.0);
            for (a, b) in before.iter().zip(after) {
                assert_eq!([a[0], a[2]], [b[0], b[2]]);
                assert!(((b[1] - a[1]) - lift).abs() < 0.00001);
            }
            let [x0, x1, y0, y1] = fracture_cell_range(&replay, after);
            assert!((x1 - x0 + 1) * (y1 - y0 + 1) <= 64);
            // Check every face against the same current local triangles,
            // including intersections away from the recorded witness.
            assert!(fracture_lift(&replay, &cells, after) < 0.00001);
        }
        assert!(moved > 0);
    }

    #[test]
    fn fracture_clearance_tracks_current_public_shelf_after_fog_changes() {
        let (replay, known) = recorded_shelf_view();
        assert!(known.len() > 1);
        let mut cells = Vec::new();
        update_shelf_cells(&mut cells, &replay, &known, &[], true);
        let original = glacier_plates(&replay, &known, &cells);
        let removed = known.last().unwrap().clone();
        let reduced = &known[..known.len() - 1];
        update_shelf_cells(
            &mut cells,
            &replay,
            reduced,
            std::slice::from_ref(&removed),
            false,
        );
        let mut rebuilt = Vec::new();
        update_shelf_cells(&mut rebuilt, &replay, reduced, &[], true);
        assert_eq!(
            mesh_positions(&glacier_plates(&replay, reduced, &cells)),
            mesh_positions(&glacier_plates(&replay, reduced, &rebuilt)),
        );
        // A changed region absent from current public knowledge must not
        // become a support surface or influence the fracture translation.
        let before = glacier_plates(&replay, reduced, &cells);
        let mut unseen = removed.clone();
        unseen.center += Vec2::splat(37.0);
        unseen.radius *= 1.2;
        update_shelf_cells(&mut cells, &replay, reduced, &[unseen], false);
        assert_eq!(
            mesh_positions(&before),
            mesh_positions(&glacier_plates(&replay, reduced, &cells))
        );
        update_shelf_cells(&mut cells, &replay, &known, &[removed], false);
        assert_eq!(
            mesh_positions(&original),
            mesh_positions(&glacier_plates(&replay, &known, &cells))
        );
    }

    #[test]
    fn remembered_ground_uses_same_count_map_and_full_region_inputs() {
        let mut replay =
            ReplayRes(crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        let p = Vec2::new(-132.0, -11.0);
        let known = regions::regions(&replay);
        let old = visible_ground_height(p, &known, &replay);
        for node in &mut replay.map.resources {
            if [1, 2].contains(&node.zone_id) && node.resource_type == "geothermal_ore" {
                node.resource_type = "unresolved".into();
            }
        }
        let fresh = ground_height_on_map(p, &known, &replay.map);
        assert!((fresh - old).abs() > 16.5);
        assert_eq!(visible_ground_height(p, &known, &replay), fresh);
        // The reference shelf needs a region-sensitive sample. Keep the
        // same zone IDs while changing its shape, and require a finite
        // production oracle to demonstrate that the input change matters.
        let mut known = known[..1].to_vec();
        known[0].center = Vec2::new(260.0, 100.0);
        known[0].radius = 80.0;
        let mut changed = known.clone();
        for region in &mut changed {
            region.center += Vec2::splat(1000.0);
            region.radius *= 0.5;
            region.biome = Biome::IceSheet;
        }
        let (point, original, different) = [
            Vec2::new(260.0, 100.0),
            Vec2::new(100.0, 0.0),
            Vec2::new(0.0, 0.0),
            Vec2::new(290.0, 140.0),
        ]
        .into_iter()
        .find_map(|point| {
            let a = ground_height_on_map(point, &known, &replay.map);
            let b = ground_height_on_map(point, &changed, &replay.map);
            (a != b).then_some((point, a, b))
        })
        .expect("the region shape must change at least one real shelf sample");
        assert_eq!(visible_ground_height(point, &known, &replay), original);
        assert_eq!(visible_ground_height(point, &changed, &replay), different);
        let clone = ReplayRes(replay.0.clone());
        assert_eq!(visible_ground_height(point, &changed, &clone), different);
    }

    #[test]
    fn arbitrary_maps_use_their_own_ground_without_the_reference_glacier() {
        let replay = ReplayRes(crate::replay::Replay {
            map: crate::replay::MapData {
                zones: vec![
                    crate::replay::Zone {
                        id: 100,
                        x: 0.0,
                        y: 0.0,
                        is_outpost: true,
                        name: "Station".into(),
                        terrain: None,
                    },
                    crate::replay::Zone {
                        id: 107,
                        x: 180.0,
                        y: 30.0,
                        name: "Remote site".into(),
                        is_outpost: false,
                        terrain: None,
                    },
                ],
                ..default()
            },
            ..default()
        });
        assert!(!legacy_shelf(&replay.map));
        for p in [Vec2::new(110.0, 20.0), Vec2::new(290.0, 140.0)] {
            assert_eq!(glacier_relief(p, &[], &replay.map), 0.0);
            assert!(
                (visible_ground_height(p, &[], &replay) - base_planar_height(p, &replay.map)).abs()
                    < 0.001
            );
        }
    }

    #[test]
    fn generated_shelf_slots_publish_no_empty_mesh_before_or_after_discovery() {
        fn spawn(mut commands: Commands, replay: Res<ReplayRes>, mut meshes: ResMut<Assets<Mesh>>) {
            let glacier = spawn_glacier(&mut commands, &replay, &mut meshes, Handle::default());
            commands.insert_resource(glacier);
        }
        let mut replay =
            ReplayRes(crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        // The old generated spawn published this empty mesh, while the update
        // now intentionally never fills a reference shelf on generated maps.
        assert_eq!(glacier_shelf(&replay, &[]).count_vertices(), 0);
        for zone in &mut replay.map.zones {
            zone.id += 100;
        }
        for node in &mut replay.map.resources {
            node.zone_id += 100;
        }
        let zone = replay.map.zones[1].id;
        let mut app = App::new();
        app.init_resource::<Assets<Mesh>>()
            .insert_resource(replay)
            .insert_resource(Playback {
                tick: 0.0,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .insert_resource(FogView::default())
            .insert_resource(SurfaceMaterials {
                water: Handle::default(),
            })
            .add_systems(Startup, spawn)
            .add_systems(Update, update_surfaces);
        for discovery in [false, true] {
            if discovery {
                app.world_mut()
                    .resource_mut::<FogView>()
                    .zones
                    .insert(zone, FogState::InView);
            }
            app.update();
            assert_eq!(app.world().resource::<Assets<Mesh>>().len(), 0);
            let glacier = app.world().resource::<GlacierMeshes>();
            assert!(glacier.cells.is_empty());
            for entity in [glacier.shelf_entity, glacier.plates_entity] {
                assert!(app.world().get::<Mesh3d>(entity).is_none());
                assert_eq!(
                    *app.world().get::<Visibility>(entity).unwrap(),
                    Visibility::Hidden
                );
            }
        }
    }

    #[test]
    fn generated_discoveries_skip_shelf_work_and_keep_public_flood_updates() {
        for generated in [false, true] {
            let mut replay =
                ReplayRes(crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
            if generated {
                for zone in &mut replay.map.zones {
                    zone.id += 100;
                }
                for node in &mut replay.map.resources {
                    node.zone_id += 100;
                }
            }
            let region = regions::regions(&replay)[1].clone();
            replay.frames = vec![crate::replay::Frame {
                tick: 0,
                zones: Some(vec![crate::replay::ZoneFrame {
                    id: region.zone,
                    terrain: "flooded".into(),
                    thaw: 0.6,
                    bio: 0.0,
                }]),
                ..default()
            }];
            let mut app = App::new();
            app.init_resource::<Assets<Mesh>>();
            let shelf_entity = app.world_mut().spawn(Visibility::Hidden).id();
            let plates_entity = app.world_mut().spawn(Visibility::Hidden).id();
            let empty = || {
                Mesh::new(
                    PrimitiveTopology::TriangleList,
                    RenderAssetUsages::default(),
                )
            };
            let shelf = app.world_mut().resource_mut::<Assets<Mesh>>().add(empty());
            let plates = app.world_mut().resource_mut::<Assets<Mesh>>().add(empty());
            let flood = app.world_mut().resource_mut::<Assets<Mesh>>().add(empty());
            let sentinel = Vec2::new(99_999.0, 99_999.0);
            app.insert_resource(GlacierMeshes {
                shelf,
                plates,
                shelf_entity,
                plates_entity,
                known: Vec::new(),
                cells: vec![ShelfCell {
                    center: sentinel,
                    ..default()
                }],
                glacier_known: None,
            });
            let water = bevy::asset::uuid_handle!("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa");
            app.insert_resource(SurfaceMaterials {
                water: water.clone(),
            });
            let entity = app
                .world_mut()
                .spawn((
                    SurfaceZone {
                        zone: region.zone,
                        region: region.clone(),
                        appearance: None,
                    },
                    Mesh3d(flood.clone()),
                    MeshMaterial3d::<StandardMaterial>(Handle::default()),
                    Visibility::Hidden,
                ))
                .id();
            let mut fog = FogView {
                on: true,
                ..default()
            };
            for zone in &replay.map.zones {
                fog.zones.insert(zone.id, FogState::Never);
            }
            fog.zones.insert(region.zone, FogState::InView);
            app.insert_resource(fog)
                .insert_resource(replay)
                .insert_resource(Playback {
                    tick: 0.0,
                    playing: false,
                    speed_idx: 0,
                    following: false,
                })
                .add_systems(Update, update_surfaces);
            app.update();
            assert_eq!(
                *app.world().get::<Visibility>(entity).unwrap(),
                Visibility::Inherited
            );
            assert_eq!(
                app.world()
                    .get::<MeshMaterial3d<StandardMaterial>>(entity)
                    .unwrap()
                    .0,
                water
            );
            assert!(
                app.world()
                    .resource::<Assets<Mesh>>()
                    .get(&flood)
                    .unwrap()
                    .count_vertices()
                    > 0
            );
            let glacier = app.world().resource::<GlacierMeshes>();
            assert_eq!(
                glacier.cells.iter().any(|cell| cell.center == sentinel),
                generated,
                "only reference maps regenerate their shelf"
            );
            if generated {
                assert!(glacier.known.is_empty());
                assert_eq!(glacier.glacier_known, None);
            } else {
                assert_eq!(glacier.known, vec![region.zone]);
            }
            app.world_mut()
                .resource_mut::<FogView>()
                .zones
                .insert(region.zone, FogState::Remembered);
            app.update();
            assert_eq!(
                *app.world().get::<Visibility>(entity).unwrap(),
                Visibility::Hidden
            );
            app.world_mut()
                .resource_mut::<FogView>()
                .zones
                .insert(region.zone, FogState::InView);
            app.world_mut().resource_mut::<ReplayRes>().frames[0]
                .zones
                .as_mut()
                .unwrap()[0]
                .terrain = "thawed".into();
            app.update();
            assert_eq!(
                *app.world().get::<Visibility>(entity).unwrap(),
                Visibility::Hidden
            );
        }
    }

    #[test]
    fn terrain_state_only_appears_in_current_sight() {
        let mut fog = FogView {
            on: true,
            ..default()
        };
        fog.zones.insert(1, FogState::InView);
        fog.zones.insert(2, FogState::Remembered);
        fog.zones.insert(3, FogState::Never);
        assert!(state_visible(&fog, 1));
        assert!(!state_visible(&fog, 2));
        assert!(!state_visible(&fog, 3));
        fog.on = false;
        assert!(state_visible(&fog, 3));
    }

    #[test]
    fn glacier_shelf_cuts_out_only_known_ground() {
        let place = Vec2::new(180.0, 30.0);
        let region = Region {
            zone: 4,
            center: place,
            radius: 28.0,
            biome: Biome::CrystalField,
        };
        assert!(shelf_value(place, &[]) > 0.0);
        assert!(shelf_value(place, &[region]) < 0.0);
    }
}
