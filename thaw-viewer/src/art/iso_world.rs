//! Orthographic mesh world for the art theme. The simulation still uses its
//! two-dimensional map; the mesh camera projects that ground plane onto the
//! same pixels as the analysis camera (camera.rs). Only seat-visible replay
//! data reaches this system in seat mode.

use std::collections::{HashMap, HashSet};

use bevy::animation::graph::AnimationGraphHandle;
use bevy::asset::RenderAssetUsages;
use bevy::camera::visibility::RenderLayers;
use bevy::gltf::{Gltf, GltfAssetLabel, GltfMesh, GltfSkin};
use bevy::image::{ImageLoaderSettings, ImageSampler, ImageSamplerDescriptor};
use bevy::math::Affine3A;
use bevy::mesh::skinning::SkinnedMeshInverseBindposes;
use bevy::mesh::{Indices, PrimitiveTopology, VertexAttributeValues};
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

#[cfg(all(test, not(target_arch = "wasm32")))]
#[path = "coupled_pose_fixture.rs"]
mod coupled_pose_fixture;

use crate::fauna::FAUNA_POOL;
use crate::focus::{Focus, Layers};
use crate::live::ViewState;
use crate::look::LookPointLight;
use crate::overlay_fog::{FogState, FogView, fog_view_at};
use crate::palette;
use crate::playback::Playback;
use crate::replay::{AgentFrame, FaunaFrame, INSTANT_ACTION_TICKS, MapData, Replay, ReplayRes};

use super::iso_corridor::{self, CorridorProfile};
use super::iso_mass::{
    glacial_strata, is_rime_glass_zone, mass_height, moss_vent_sites, rime_glass_sites,
    thermal_scar, vent_seam, vent_strata,
};
use super::iso_surface::rime_field_visible;
use super::iso_surface::visible_ground_height;
use super::iso_terrain_splat::{
    SplatField, SplatGeometry, SplatKnowledge, SplatLandform, SplatRules, cavity as splat_cavity,
    weights,
};
use super::iso_thermal_material::{
    ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B, LAYER_GRAVEL, LAYER_ICE, LAYER_MOSS, LAYER_ROCK,
    LAYER_SNOW, LAYER_VENT, LAYER_WET, TerrainParams, TerrainSite, TerrainUniform,
    ThermalExtension, ThermalTerrainMaterial, VENT_MOUTHS, site_mouths, terrain_textures,
};
use super::iso_thermal_mesh;
use super::iso_transect::{TransectPlacement, public_transect};
use super::landform_patch;
use super::regions::{self, Biome, Region};
use super::scientist_clips::{self, Clip, ClipSource, ClipState};
use super::seating::{self, Model, Piece, Plots, Stand, Want};

pub(crate) const SCIENTIST_SHELL_SCALE: f32 = 1.4;
/// The scientist root's modeled scale; `fx::readability` grows it with zoom.
pub(crate) const SCIENTIST_ROOT_SCALE: f32 = 7.3;
const SCIENTIST_HELMET_HEIGHT: f32 = 1.82;

#[derive(Component)]
pub(crate) struct IsoRegion(u32);

#[derive(Component)]
#[require(super::presence::Solid)]
pub(crate) struct IsoAgent(usize);

impl IsoAgent {
    pub(crate) fn index(&self) -> usize {
        self.0
    }

    #[cfg(test)]
    pub(crate) fn for_test(k: usize) -> Self {
        IsoAgent(k)
    }
}

#[derive(Clone, Copy)]
pub(super) enum AgentPartKind {
    Shell,
    GroundRing,
    FocusRingDark,
    FocusRingLight,
    FocusPointerDark,
    FocusPointerLight,
    CargoFrame,
    CargoSlot(usize),
    CargoSignal(usize),
}

#[derive(Component)]
pub(crate) struct IsoAgentPart {
    pub(super) agent: usize,
    pub(super) kind: AgentPartKind,
}

impl IsoAgentPart {
    /// The cone pointer over the selected suit, which `fx::decals` replaces
    /// with an ice pip.
    pub(crate) fn is_focus_pointer(&self) -> bool {
        matches!(
            self.kind,
            AgentPartKind::FocusPointerDark | AgentPartKind::FocusPointerLight
        )
    }

    /// The identity and focus rings, which `fx::decals` replaces.
    pub(crate) fn is_ground_ring(&self) -> bool {
        matches!(
            self.kind,
            AgentPartKind::GroundRing
                | AgentPartKind::FocusRingDark
                | AgentPartKind::FocusRingLight
        )
    }
}

#[derive(Component, Clone)]
pub(crate) struct RigAnimation {
    graph: Handle<AnimationGraph>,
    /// `scientist_clips::SLOTS` nodes per clip, in `Clip::ALL` order.
    nodes: Vec<AnimationNodeIndex>,
    clips: [Handle<AnimationClip>; 14],
    /// The library's own `scientist_clips::RESTING` clips.
    resting_sources: [Handle<AnimationClip>; 2],
}

/// Swap the library's resting clips for ones `build_resting_clips` fills in.
pub(super) fn with_resting_clips(
    mut clips: [Handle<AnimationClip>; 14],
    server: &AssetServer,
) -> ([Handle<AnimationClip>; 14], [Handle<AnimationClip>; 2]) {
    let sources = scientist_clips::RESTING.map(|clip| {
        let own = server.add(AnimationClip::default());
        std::mem::replace(&mut clips[clip.index()], own)
    });
    (clips, sources)
}

impl RigAnimation {
    pub(super) fn resting_sources(&self) -> &[Handle<AnimationClip>; 2] {
        &self.resting_sources
    }

    pub(crate) fn clip(&self, clip: Clip) -> &Handle<AnimationClip> {
        &self.clips[clip.index()]
    }

    #[cfg(test)]
    pub(super) fn for_test(
        graph: Handle<AnimationGraph>,
        nodes: &[AnimationNodeIndex],
        clips: [Handle<AnimationClip>; 14],
        resting_sources: [Handle<AnimationClip>; 2],
    ) -> Self {
        RigAnimation {
            graph,
            nodes: nodes.to_vec(),
            clips,
            resting_sources,
        }
    }
}

#[derive(Component)]
#[require(super::presence::Solid)]
pub(crate) struct IsoFauna(usize);

impl IsoFauna {
    pub(crate) fn index(&self) -> usize {
        self.0
    }

    #[cfg(test)]
    pub(crate) fn for_test(k: usize) -> Self {
        IsoFauna(k)
    }
}

#[derive(Component)]
pub(crate) struct IsoFaunaModel {
    slot: usize,
    kind: String,
    pack_scale: f32,
    feed_limit: f32,
}

impl IsoFaunaModel {
    pub(crate) fn kind(&self) -> &str {
        &self.kind
    }

    #[cfg(test)]
    pub(crate) fn for_test(kind: &str) -> Self {
        IsoFaunaModel {
            slot: 0,
            kind: kind.into(),
            pack_scale: 1.0,
            feed_limit: 1.0,
        }
    }
}

#[derive(Component, Clone)]
pub(crate) struct FaunaRigAnimation {
    graph: Handle<AnimationGraph>,
    nodes: [AnimationNodeIndex; 3],
    clips: [Handle<AnimationClip>; 3],
    /// A held build toward a strike, for an animal that gives a warning.
    threat: Option<(AnimationNodeIndex, Handle<AnimationClip>)>,
    stride: Option<f32>,
    positive_forward: bool,
    feed_clip: bool,
}

#[derive(Component)]
pub(crate) struct AuthoredFaunaRig(Handle<Gltf>);

/// A named rig has received its first replay pose before it is revealed.
#[derive(Component)]
pub(crate) struct FaunaPoseReady;

#[derive(Component, Clone)]
pub(crate) struct LeviathanRigAnimation {
    graph: Handle<AnimationGraph>,
    node: AnimationNodeIndex,
    clip: Handle<AnimationClip>,
}

fn material(store: &mut Assets<StandardMaterial>, color: Color) -> Handle<StandardMaterial> {
    store.add(StandardMaterial {
        base_color: color,
        perceptual_roughness: 0.82,
        ..default()
    })
}

fn emissive(store: &mut Assets<StandardMaterial>, color: Color) -> Handle<StandardMaterial> {
    store.add(StandardMaterial {
        base_color: color,
        emissive: color.to_linear() * 5.0,
        perceptual_roughness: 0.5,
        ..default()
    })
}

// Keep one evaluation of the relief across the sliced and direct builders.
// Inlining on Apple silicon can round the same vertex differently.
#[cfg_attr(target_vendor = "apple", inline(never))]
pub(super) fn height_at(p: Vec2) -> f32 {
    let broad = (p.x * 0.018).sin() * (p.y * 0.025).cos() * 3.2;
    let ridges = ((p.x * 0.077).sin() * (p.y * 0.063).sin()).abs() * 2.4;
    broad + ridges - 1.8
}

/// The public ground before any baked landform patch: the analytic relief,
/// the authored masses and the route bed. Patches are authored over this.
#[cfg(not(target_arch = "wasm32"))]
pub(crate) fn public_ground(p: Vec2, map: &MapData) -> f32 {
    height_at(p) + mass_height(p, map) + iso_corridor::height(p, map)
}

pub(super) fn terrain_normal(p: Vec2) -> Vec3 {
    let sx = (p.x * 0.018).sin();
    let cx = (p.x * 0.018).cos();
    let sy = (p.y * 0.025).sin();
    let cy = (p.y * 0.025).cos();
    let rx = (p.x * 0.077).sin();
    let crx = (p.x * 0.077).cos();
    let ry = (p.y * 0.063).sin();
    let cry = (p.y * 0.063).cos();
    let ridge_sign = (rx * ry).signum();
    let dx = cx * 0.018 * cy * 3.2 + ridge_sign * crx * 0.077 * ry * 2.4;
    let dz = -sx * sy * 0.025 * 3.2 + ridge_sign * rx * cry * 0.063 * 2.4;
    Vec3::new(-dx, 1.0, -dz).normalize()
}

fn snow_drift(p: Vec2) -> f32 {
    let drift_axis = p.x * 0.023 + p.y * 0.035 + (p.y * 0.019).sin() * 1.1;
    (drift_axis.sin() * 0.5 + 0.5).powf(3.0)
}

/// A low utility spine beside the public route. Both strips are one mesh
/// each, follow the heightfield, and leave the traversable road unobstructed.
fn transect_strip(
    a: Vec2,
    b: Vec2,
    side: Vec2,
    offset: f32,
    width: f32,
    lift: f32,
    ground_at: impl Fn(Vec2) -> f32,
) -> Mesh {
    let steps = 34;
    let mut positions = Vec::with_capacity(steps * 6);
    let mut normals = Vec::with_capacity(steps * 6);
    let mut emit = |p: Vec2| {
        positions.push([p.x, ground_at(p) + lift, p.y]);
        normals.push([0.0, 1.0, 0.0]);
    };
    for i in 0..steps {
        let t0 = 0.18 + i as f32 / steps as f32 * 0.76;
        let t1 = 0.18 + (i + 1) as f32 / steps as f32 * 0.76;
        let p0 = a.lerp(b, t0) + side * (offset + (t0 * 17.0).sin() * 0.42);
        let p1 = a.lerp(b, t1) + side * (offset + (t1 * 17.0).sin() * 0.42);
        let l0 = p0 - side * width * 0.5;
        let r0 = p0 + side * width * 0.5;
        let l1 = p1 - side * width * 0.5;
        let r1 = p1 + side * width * 0.5;
        for p in [l0, l1, r0, r0, l1, r1] {
            emit(p);
        }
    }
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh
}

/// A narrow shadow at each outer tread edge follows the visible terrain.
/// It grounds the rigid belts without changing actor or route heights.
fn crawler_track_marks(
    place: TransectPlacement,
    regions: &[Region],
    replay: &ReplayRes,
    construction: Option<&super::surface_layers::Construction>,
) -> Mesh {
    let mut positions = Vec::with_capacity(16 * 6 * 2);
    let mut normals = Vec::with_capacity(16 * 6 * 2);
    let mut emit = |p: Vec2| {
        positions.push([
            p.x,
            super::surface_layers::height(p, regions, replay, construction) + 0.065,
            p.y,
        ]);
        normals.push([0.0, 1.0, 0.0]);
    };
    for track_side in [-1.0, 1.0] {
        for i in 0..16 {
            let step = |index: usize| {
                let t = index as f32 / 16.0;
                let along = -8.7 + t * 17.4;
                let lateral = track_side * 6.05;
                place.crawler + place.direction * along + place.side * lateral
            };
            let p0 = step(i);
            let p1 = step(i + 1);
            let half_width = |index: usize| {
                let t = index as f32 / 16.0;
                0.62 + 0.34 * (t * std::f32::consts::PI).sin().max(0.0)
            };
            let l0 = p0 - place.side * half_width(i);
            let r0 = p0 + place.side * half_width(i);
            let l1 = p1 - place.side * half_width(i + 1);
            let r1 = p1 + place.side * half_width(i + 1);
            for p in [l0, l1, r0, r0, l1, r1] {
                emit(p);
            }
        }
    }
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh
}

#[derive(Clone)]
pub(super) struct TerrainField {
    pub(super) region: Region,
    pub(super) state: u8,
    thaw_step: u8,
    pollution_step: u8,
}

fn smooth_step(a: f32, b: f32, value: f32) -> f32 {
    let t = ((value - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

#[derive(Clone, Copy)]
pub(super) struct LandformSample {
    vent_height: f32,
    vent_exposure: f32,
    vent_seam: f32,
    thermal_exposure: f32,
    thermal_fracture: f32,
    glacier_height: f32,
    pub(super) glacier_exposure: f32,
    glacier_cap: f32,
}

pub(super) fn landform_sample(p: Vec2, map: &MapData) -> LandformSample {
    let (vent_height, vent_exposure) = vent_strata(p, map);
    let (_, thermal_exposure, thermal_fracture) = thermal_scar(p, map);
    let (glacier_height, glacier_exposure, glacier_cap) = glacial_strata(p, map);
    LandformSample {
        vent_height,
        vent_exposure,
        vent_seam: vent_seam(p, map),
        thermal_exposure,
        thermal_fracture,
        glacier_height,
        glacier_exposure,
        glacier_cap,
    }
}

/// The built terrain surface and the per-vertex inputs its material and
/// the fog updates reuse.
pub(super) struct TerrainBuild {
    pub(super) mesh: Mesh,
    pub(super) sources: Vec<Vec2>,
    pub(super) profiles: Vec<CorridorProfile>,
    pub(super) landform_samples: Vec<LandformSample>,
    pub(super) curvature: Vec<f32>,
    /// Smooth heightfield normals for the slope rules. The mesh itself
    /// gives exposed rock and the thermal lattice flat face normals.
    pub(super) slope_normals: Vec<[f32; 3]>,
}

fn terrain_mesh(
    min: Vec2,
    max: Vec2,
    regions: &[Region],
    fields: &[TerrainField],
    map: &MapData,
) -> TerrainBuild {
    // A tensor grid at the ground spacing, finer across baked landform
    // patches that ask for it. `iso_surface::cell_triangle` locates cells on
    // the same axes.
    let axes = landform_patch::mesh_axes(min, max, map);
    let (x_axis, y_axis) = (&axes.0, &axes.1);
    let xs = x_axis.lines();
    let ys = y_axis.lines();
    let nx = x_axis.cells();
    let ny = y_axis.cells();
    let index = |x: usize, y: usize| y * (nx + 1) + x;
    let mut profiles: Vec<CorridorProfile> = (0..=ny)
        .flat_map(|iy| {
            let xs = &xs;
            let y = ys[iy];
            (0..=nx).map(move |ix| iso_corridor::profile(Vec2::new(xs[ix], y), map))
        })
        .collect();
    let mut heights = Vec::with_capacity(profiles.len());
    for iy in 0..=ny {
        for ix in 0..=nx {
            let p = Vec2::new(xs[ix], ys[iy]);
            heights.push(mass_height(p, map) + profiles[index(ix, iy)].height);
        }
    }
    let normal = |ix: usize, iy: usize, p: Vec2| {
        let base = terrain_normal(p);
        let left = ix.saturating_sub(1);
        let right = (ix + 1).min(nx);
        let bottom = iy.saturating_sub(1);
        let top = (iy + 1).min(ny);
        let sx = (heights[index(right, iy)] - heights[index(left, iy)]) / (xs[right] - xs[left]);
        let sy = (heights[index(ix, top)] - heights[index(ix, bottom)]) / (ys[top] - ys[bottom]);
        Vec3::new(base.x / base.y - sx, 1.0, base.z / base.y - sy).normalize()
    };
    let mut positions = Vec::with_capacity((nx + 1) * (ny + 1));
    let mut normals = Vec::with_capacity(positions.capacity());
    let mut sources = Vec::with_capacity(positions.capacity());
    for (iy, &y) in ys.iter().enumerate() {
        for (ix, &x) in xs.iter().enumerate() {
            let source = Vec2::new(x, y);
            let at = index(ix, iy);
            sources.push(source);
            positions.push([source.x, height_at(source) + heights[at], source.y]);
            normals.push(normal(ix, iy, source).to_array());
        }
    }
    // Bilinear lookup into the finished grid, for curvature at any point.
    let grid_heights: Vec<f32> = positions.iter().map(|position| position[1]).collect();
    let grid_height = |p: Vec2| {
        let (x0, left, dx) = x_axis.locate(p.x);
        let (y0, bottom, dy) = y_axis.locate(p.y);
        let tx = ((p.x - left) / dx).clamp(0.0, 1.0);
        let ty = ((p.y - bottom) / dy).clamp(0.0, 1.0);
        let h = |x: usize, y: usize| grid_heights[index(x, y)];
        let bottom = h(x0, y0) + (h(x0 + 1, y0) - h(x0, y0)) * tx;
        let top = h(x0, y0 + 1) + (h(x0 + 1, y0 + 1) - h(x0, y0 + 1)) * tx;
        bottom + (top - bottom) * ty
    };
    let curvature_at = |p: Vec2, height: f32| {
        [4.5_f32, 11.0]
            .into_iter()
            .zip([0.6_f32, 0.4])
            .map(|(r, share)| {
                let ring = (grid_height(p + Vec2::X * r)
                    + grid_height(p - Vec2::X * r)
                    + grid_height(p + Vec2::Y * r)
                    + grid_height(p - Vec2::Y * r))
                    / 4.0;
                (height - ring) * share
            })
            .sum::<f32>()
    };
    let grid_curvature: Vec<f32> = sources
        .iter()
        .zip(&positions)
        .map(|(&p, position)| curvature_at(p, position[1]))
        .collect();
    let mut indices = Vec::with_capacity(nx * ny * 6);
    let mut refined = Vec::new();
    for iy in 0..ny {
        for ix in 0..nx {
            let a = index(ix, iy) as u32;
            let b = index(ix + 1, iy) as u32;
            let c = index(ix + 1, iy + 1) as u32;
            let d = index(ix, iy + 1) as u32;
            for triangle in [[a, c, b], [a, d, c]] {
                let center = triangle
                    .iter()
                    .map(|&vertex| sources[vertex as usize])
                    .sum::<Vec2>()
                    / 3.0;
                if iso_thermal_mesh::refine_triangle(center, regions, map) {
                    let triangle_sources = triangle.map(|vertex| sources[vertex as usize]);
                    let triangle_heights = triangle.map(|vertex| positions[vertex as usize][1]);
                    let outer_edges = iso_thermal_mesh::outer_edges(triangle_sources, regions, map);
                    let mut emit = |micro: [(usize, usize); 3]| {
                        let corners = micro.map(|(i, j)| {
                            let source = iso_thermal_mesh::lattice_source(triangle_sources, i, j);
                            let height = iso_thermal_mesh::lattice_height(
                                triangle_sources,
                                triangle_heights,
                                outer_edges,
                                i,
                                j,
                                |at| {
                                    height_at(at)
                                        + mass_height(at, map)
                                        + iso_corridor::height(at, map)
                                },
                            );
                            (source, Vec3::new(source.x, height, source.y))
                        });
                        let face_normal = (corners[1].1 - corners[0].1)
                            .cross(corners[2].1 - corners[0].1)
                            .normalize_or_zero()
                            .to_array();
                        for (source, position) in corners {
                            indices.push(positions.len() as u32);
                            positions.push(position.to_array());
                            normals.push(face_normal);
                            sources.push(source);
                            refined.push((positions.len() - 1, position));
                            profiles.push(iso_corridor::profile(source, map));
                        }
                    };
                    let n = iso_thermal_mesh::SUBDIVISIONS;
                    for i in 0..n {
                        for j in 0..(n - i) {
                            emit([(i, j), (i + 1, j), (i, j + 1)]);
                            if i + j + 1 < n {
                                emit([(i + 1, j), (i + 1, j + 1), (i, j + 1)]);
                            }
                        }
                    }
                    continue;
                }
                // Exposed rock keeps the smooth grid normal; its faceting
                // now comes from the rock layer's normal map, which reads
                // at every zoom instead of as 3 m triangles.
                indices.extend_from_slice(&triangle);
            }
        }
    }
    let mut curvature = grid_curvature;
    curvature.resize(positions.len(), 0.0);
    let mut slope_normals = normals[..(nx + 1) * (ny + 1)].to_vec();
    slope_normals.resize(positions.len(), [0.0, 1.0, 0.0]);
    for (at, position) in refined {
        let p = Vec2::new(position.x, position.z);
        curvature[at] = curvature_at(p, position.y);
        let dx = x_axis.locate(p.x).2;
        let dy = y_axis.locate(p.y).2;
        let sx = (grid_height(p + Vec2::X * dx) - grid_height(p - Vec2::X * dx)) / (2.0 * dx);
        let sz = (grid_height(p + Vec2::Y * dy) - grid_height(p - Vec2::Y * dy)) / (2.0 * dy);
        slope_normals[at] = Vec3::new(-sx, 1.0, -sz).normalize().to_array();
    }
    let landform_samples: Vec<_> = sources.iter().map(|&p| landform_sample(p, map)).collect();
    let all: Vec<usize> = (0..sources.len()).collect();
    let (splat_a, splat_b) = terrain_splats(
        &all,
        &sources,
        &profiles,
        &landform_samples,
        &slope_normals,
        &positions,
        &curvature,
        regions,
        fields,
        map,
        &[],
        None,
    );
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(
        Mesh::ATTRIBUTE_COLOR,
        terrain_colors(&all, &sources, &profiles, &landform_samples, regions, &[]),
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh.insert_attribute(ATTRIBUTE_SPLAT_A, splat_a);
    mesh.insert_attribute(ATTRIBUTE_SPLAT_B, splat_b);
    mesh.insert_indices(Indices::U32(indices));
    TerrainBuild {
        mesh,
        sources,
        profiles,
        landform_samples,
        curvature,
        slope_normals,
    }
}

/// Vertex colors for the vertices in `indices`: vent heat in red and the
/// fissure ray field in blue (set here), a section's basin mask in green
/// (set in `vertex_attributes`), and in alpha the seat-known thermal
/// exposure for the scanned coastal face.
#[allow(clippy::too_many_arguments)]
pub(super) fn terrain_colors(
    indices: &[usize],
    sources: &[Vec2],
    profiles: &[CorridorProfile],
    landform_samples: &[LandformSample],
    regions: &[Region],
    vent_mouths: &[(u32, Vec2)],
) -> Vec<[f32; 4]> {
    // Only mouths in zones this view knows glow.
    let mouths: Vec<Vec2> = vent_mouths
        .iter()
        .filter(|(zone, _)| regions.iter().any(|region| region.zone == *zone))
        .map(|&(_, at)| at)
        .collect();
    indices
        .iter()
        .map(|&i| {
            let (source, profile, landform) = (sources[i], profiles[i], landform_samples[i]);
            let heat = super::iso_terrain_splat::heat(source, &mouths);
            let mut color = [heat, 0.0, 0.0, 0.0];
            let thermal_reach = regions
                .iter()
                .filter(|region| region.biome == Biome::VentField)
                .map(|region| {
                    1.0 - smooth_step(
                        region.radius * 1.10,
                        region.radius * 1.70,
                        source.distance(region.center),
                    )
                })
                .fold(0.0_f32, f32::max);
            color[3] = landform.thermal_exposure * thermal_reach * (1.0 - profile.tread).powi(2);
            color
        })
        .collect()
}

fn splat_landform(landform: LandformSample) -> SplatLandform {
    SplatLandform {
        vent_height: landform.vent_height,
        vent_exposure: landform.vent_exposure,
        vent_seam: landform.vent_seam,
        thermal_exposure: landform.thermal_exposure,
        thermal_fracture: landform.thermal_fracture,
        glacier_height: landform.glacier_height,
        glacier_exposure: landform.glacier_exposure,
        glacier_cap: landform.glacier_cap,
    }
}

/// Layer weights for the terrain material (`iso_terrain_splat`) from the
/// same restricted region and field lists as the vertex colors.
#[allow(clippy::too_many_arguments)]
pub(super) fn terrain_splats(
    indices: &[usize],
    sources: &[Vec2],
    profiles: &[CorridorProfile],
    landform_samples: &[LandformSample],
    normals: &[[f32; 3]],
    positions: &[[f32; 3]],
    curvature: &[f32],
    regions: &[Region],
    fields: &[TerrainField],
    map: &MapData,
    zone_floors: &[(u32, f32)],
    station: Option<&[super::station_layout::Footprint]>,
) -> (Vec<[f32; 4]>, Vec<[f32; 4]>) {
    let mut rules = SplatRules::default();
    if super::basin::matches(map) {
        // The long ridges stay frozen between pockets of heat. Joining
        // every new spring to camp repainted the ground under a traveler.
        rules.warm_valley = Vec2::ZERO;
    }
    let floors: Vec<f32> = regions
        .iter()
        .map(|region| {
            zone_floors
                .iter()
                .find(|(zone, _)| *zone == region.zone)
                .map_or(0.0, |&(_, floor)| floor)
        })
        .collect();
    let vent = moss_vent_sites(map)
        .is_some_and(|(_, vent)| regions.iter().any(|region| region.zone == vent.id));
    let glacier = regions
        .iter()
        .any(|region| is_rime_glass_zone(map, region.zone));
    let camp = regions.iter().find(|region| region.biome == Biome::Camp);
    let grove = regions
        .iter()
        .find(|region| region.biome == Biome::MossHollow)
        .and_then(|moss| {
            map.zones
                .iter()
                .find(|zone| zone.is_outpost)
                .map(|camp| (moss.center, Vec2::new(camp.x, camp.y)))
        });
    let fields: Vec<SplatField> = fields
        .iter()
        .map(|field| SplatField {
            region: field.region.clone(),
            state: field.state,
            thaw_step: field.thaw_step,
            pollution_step: field.pollution_step,
        })
        .collect();
    indices
        .iter()
        .map(|&i| {
            let p = sources[i];
            let landform = landform_samples[i];
            // The station wear and the grove floor keep their authored
            // shapes; their strength is read back from the color helpers.
            let precinct = camp.map_or(0.0, |camp| {
                (super::iso_station_site::grade(p, camp.center, Vec3::ZERO, station).y
                    / (0.355 * 0.84))
                    .clamp(0.0, 1.0)
            });
            let grove = grove.map_or(0.0, |(moss, camp)| {
                (super::iso_richness::grove_ground_color(p, moss, camp, Vec3::ZERO).y
                    / (0.34 * 0.31))
                    .clamp(0.0, 1.0)
            });
            weights(
                p,
                SplatGeometry {
                    normal: Vec3::from_array(normals[i]),
                    height: positions[i][1],
                    curvature: curvature[i],
                },
                profiles[i],
                splat_landform(landform),
                SplatKnowledge {
                    vent,
                    glacier,
                    grove,
                    precinct,
                },
                regions,
                &floors,
                &fields,
                &rules,
                splat_cavity(curvature[i], &rules),
            )
        })
        .unzip()
}

/// Rock exposed on the steep north faces of the baked Rime field once it is
/// visible to this view, from the visible patches' height and slope.
fn field_rock(source: Vec2, h: f32, slope: f32) -> f32 {
    let axis = 90.0
        + 0.12 * (source.x - 120.0)
        + 8.0 * (source.x * 0.020 + 0.4).sin()
        + 3.0 * (source.x * 0.057 - 0.9).sin();
    let north_face = smooth_step(-14.0, 28.0, source.y - axis);
    smooth_step(0.16, 0.78, slope) * smooth_step(6.0, 20.0, h) * north_face
}

/// Paint the Rime field's rock into the colors and layer weights of the
/// vertices in `indices` (the output slices run parallel to `indices`).
fn apply_field_rock(
    indices: &[usize],
    samples: &landform_patch::VertexSamples,
    patches: &[usize],
    sources: &[Vec2],
    colors: &mut [[f32; 4]],
    splat_a: &mut [[f32; 4]],
    splat_b: &mut [[f32; 4]],
) {
    for (k, &i) in indices.iter().enumerate() {
        let rock = field_rock(
            sources[i],
            samples.delta(i, patches),
            samples.slope(i, patches).length(),
        );
        colors[k][3] = colors[k][3].max(rock * 0.82);
        let keep = 1.0 - rock * 0.82;
        for weight in splat_a[k].iter_mut().chain(splat_b[k][..3].iter_mut()) {
            *weight *= keep;
        }
        splat_a[k][0] += rock * 0.82;
    }
}

/// View-wide knowledge the terrain attributes depend on. While it is
/// unchanged, a fog or terrain state change only alters ground near the
/// zones whose entry changed: region color and layer rules fall to zero
/// about 2.5 radii from a zone.
#[derive(Clone, Debug, Default, PartialEq)]
pub(crate) struct TerrainGlobals {
    pub(super) field: bool,
    pub(super) patches: Vec<usize>,
    vent: bool,
    glacier: bool,
    camp: Option<u32>,
    moss: Option<u32>,
    /// Known vent and moss zones: the warm valley joins each to the camp,
    /// which reaches past any single zone's reach.
    warm: Vec<u32>,
    station: Option<std::sync::Arc<[super::station_layout::Footprint]>>,
    foundation: Option<std::sync::Arc<super::station_foundation::Foundation>>,
}

pub(super) fn terrain_globals(known: &[Region], map: &MapData) -> TerrainGlobals {
    let zone_of = |biome| {
        known
            .iter()
            .find(|region| region.biome == biome)
            .map(|region| region.zone)
    };
    TerrainGlobals {
        field: rime_field_visible(known, map),
        patches: landform_patch::visible_indices(known, map),
        vent: moss_vent_sites(map)
            .is_some_and(|(_, vent)| known.iter().any(|region| region.zone == vent.id)),
        glacier: known
            .iter()
            .any(|region| is_rime_glass_zone(map, region.zone)),
        camp: zone_of(Biome::Camp),
        moss: zone_of(Biome::MossHollow),
        warm: known
            .iter()
            .filter(|region| matches!(region.biome, Biome::VentField | Biome::MossHollow))
            .map(|region| region.zone)
            .collect(),
        station: None,
        foundation: None,
    }
}

/// How far a zone's entry reaches into the ground attributes.
fn zone_reach(region: &Region) -> f32 {
    region.radius.max(1.0) * 2.6 + 6.0
}

/// The terrain vertices binned into square tiles, so a local change only
/// visits the vertices near it.
pub(crate) struct TerrainTiles {
    min: Vec2,
    size: f32,
    nx: usize,
    ny: usize,
    cells: Vec<Vec<u32>>,
}

impl TerrainTiles {
    fn new(sources: &[Vec2], size: f32) -> Self {
        let min = sources
            .iter()
            .copied()
            .fold(Vec2::splat(f32::MAX), Vec2::min);
        let max = sources
            .iter()
            .copied()
            .fold(Vec2::splat(f32::MIN), Vec2::max);
        let nx = (((max.x - min.x) / size).floor() as usize + 1).max(1);
        let ny = (((max.y - min.y) / size).floor() as usize + 1).max(1);
        let mut cells = vec![Vec::new(); nx * ny];
        for (i, &p) in sources.iter().enumerate() {
            let tx = (((p.x - min.x) / size) as usize).min(nx - 1);
            let ty = (((p.y - min.y) / size) as usize).min(ny - 1);
            cells[ty * nx + tx].push(i as u32);
        }
        Self {
            min,
            size,
            nx,
            ny,
            cells,
        }
    }

    pub(super) fn empty(min: Vec2, max: Vec2, size: f32) -> Self {
        let nx = (((max.x - min.x) / size).floor() as usize + 1).max(1);
        let ny = (((max.y - min.y) / size).floor() as usize + 1).max(1);
        Self {
            min,
            size,
            nx,
            ny,
            cells: vec![Vec::new(); nx * ny],
        }
    }

    pub(super) fn append(&mut self, sources: &[Vec2], start: usize, end: usize) {
        for (i, &p) in sources.iter().enumerate().take(end).skip(start) {
            let tx = (((p.x - self.min.x) / self.size) as usize).min(self.nx - 1);
            let ty = (((p.y - self.min.y) / self.size) as usize).min(self.ny - 1);
            self.cells[ty * self.nx + tx].push(i as u32);
        }
    }

    pub(super) fn complete(&self, count: usize) -> bool {
        self.cells.iter().map(Vec::len).sum::<usize>() == count
    }

    /// Vertices within `reach` of any of the centers, sorted and unique.
    fn near(&self, sources: &[Vec2], circles: &[(Vec2, f32)]) -> Vec<usize> {
        let mut out = Vec::new();
        for &(center, reach) in circles {
            let lo = ((center - Vec2::splat(reach) - self.min) / self.size).floor();
            let hi = ((center + Vec2::splat(reach) - self.min) / self.size).floor();
            let (x0, y0) = (lo.x.max(0.0) as usize, lo.y.max(0.0) as usize);
            let x1 = (hi.x.max(0.0) as usize).min(self.nx - 1);
            let y1 = (hi.y.max(0.0) as usize).min(self.ny - 1);
            for ty in y0..=y1 {
                for tx in x0..=x1 {
                    for &i in &self.cells[ty * self.nx + tx] {
                        if sources[i as usize].distance(center) < reach {
                            out.push(i as usize);
                        }
                    }
                }
            }
        }
        out.sort_unstable();
        out.dedup();
        out
    }
}

/// Colors and the two layer-weight attributes, parallel to an index list.
type VertexAttributes = (Vec<[f32; 4]>, Vec<[f32; 4]>, Vec<[f32; 4]>);

pub(super) struct TerrainAttributes<'a> {
    pub(super) sources: &'a [Vec2],
    pub(super) profiles: &'a [CorridorProfile],
    pub(super) landform_samples: &'a [LandformSample],
    pub(super) curvature: &'a [f32],
    pub(super) vent_mouths: &'a [(u32, Vec2)],
    pub(super) zone_floors: &'a [(u32, f32)],
    pub(super) patch_samples: &'a landform_patch::VertexSamples,
}

/// Colors and layer weights for the vertices in `indices`, in that order.
#[allow(clippy::too_many_arguments)]
pub(super) fn vertex_attributes(
    terrain: TerrainAttributes<'_>,
    indices: &[usize],
    positions: &[[f32; 3]],
    slope_normals: &[[f32; 3]],
    known: &[Region],
    fields: &[TerrainField],
    map: &MapData,
    globals: &TerrainGlobals,
) -> VertexAttributes {
    let mut colors = terrain_colors(
        indices,
        terrain.sources,
        terrain.profiles,
        terrain.landform_samples,
        known,
        terrain.vent_mouths,
    );
    let (mut splat_a, mut splat_b) = terrain_splats(
        indices,
        terrain.sources,
        terrain.profiles,
        terrain.landform_samples,
        slope_normals,
        positions,
        terrain.curvature,
        known,
        fields,
        map,
        terrain.zone_floors,
        globals.station.as_deref(),
    );
    let samples = terrain.patch_samples;
    if globals.field {
        apply_field_rock(
            indices,
            samples,
            &globals.patches,
            terrain.sources,
            &mut colors,
            &mut splat_a,
            &mut splat_b,
        );
    }
    apply_patch_layers(
        indices,
        samples,
        &globals.patches,
        &mut splat_a,
        &mut splat_b,
    );
    // Green carries a section's basin floor mask, for its darker, smoother
    // ice in the terrain material.
    if !globals.patches.is_empty() {
        for (color, &i) in colors.iter_mut().zip(indices) {
            color[1] = samples.regions(i, &globals.patches).x;
        }
    }
    (colors, splat_a, splat_b)
}

/// Recompute colors and layer weights only near the zones in `changed`
/// (added, removed or with a new terrain state). The view-wide knowledge is
/// unchanged, so positions and normals stay as they are. Returns false to
/// ask for a full rebuild instead.
#[allow(clippy::too_many_arguments)]
fn patch_terrain_near(
    terrain: &IsoTerrain,
    changed: &[Region],
    known_regions: &[Region],
    fields: &[TerrainField],
    map: &MapData,
    globals: &TerrainGlobals,
    meshes: &mut Assets<Mesh>,
) -> bool {
    let circles: Vec<(Vec2, f32)> = changed
        .iter()
        .map(|region| (region.center, zone_reach(region)))
        .collect();
    let indices = terrain.tiles.near(&terrain.sources, &circles);
    if indices.is_empty() {
        return true;
    }
    let Some(mut mesh) = meshes.get_mut(&terrain.surface) else {
        return false;
    };
    let Some(positions) = mesh
        .attribute(Mesh::ATTRIBUTE_POSITION)
        .and_then(VertexAttributeValues::as_float3)
        .map(<[[f32; 3]]>::to_vec)
    else {
        return false;
    };
    let (colors, splat_a, splat_b) = vertex_attributes(
        terrain.attributes(),
        &indices,
        &positions,
        &terrain.shown_slope_normals,
        known_regions,
        fields,
        map,
        globals,
    );
    for (attribute, values) in [
        (Mesh::ATTRIBUTE_COLOR, &colors),
        (ATTRIBUTE_SPLAT_A, &splat_a),
        (ATTRIBUTE_SPLAT_B, &splat_b),
    ] {
        let Some(VertexAttributeValues::Float32x4(target)) = mesh.attribute_mut(attribute) else {
            return false;
        };
        for (&i, value) in indices.iter().zip(values) {
            target[i] = *value;
        }
    }
    drop(mesh);
    // The rime bank's rock mesh copies the terrain colors and weights.
    if let Some(bank) = &terrain.rime_material
        && let Some(mut rock_mesh) = meshes.get_mut(&bank.rock_surface)
    {
        for (attribute, values) in [
            (Mesh::ATTRIBUTE_COLOR, &colors),
            (ATTRIBUTE_SPLAT_A, &splat_a),
            (ATTRIBUTE_SPLAT_B, &splat_b),
        ] {
            if let Some(VertexAttributeValues::Float32x4(target)) =
                rock_mesh.attribute_mut(attribute)
            {
                for (&i, value) in indices.iter().zip(values) {
                    if let Some(local) = bank.rock_local[i] {
                        target[local as usize] = *value;
                    }
                }
            }
        }
    }
    true
}

/// Split the rime bank for the known zone set: known rock triangles draw in
/// the rock mesh unless the baked field covers them.
fn split_rime_bank(
    bank: &RimeBankMaterial,
    surface: &Handle<Mesh>,
    known_regions: &[Region],
    field_visible: bool,
    meshes: &mut Assets<Mesh>,
    commands: &mut Commands,
) {
    let known_zone_ids: HashSet<u32> = known_regions.iter().map(|region| region.zone).collect();
    let mut plain_indices = Vec::with_capacity(bank.full_indices.len());
    let (triangles, remainder) = bank.full_indices.as_chunks::<3>();
    debug_assert!(remainder.is_empty());
    for (triangle, &zone) in triangles.iter().zip(&bank.triangle_zones) {
        let known = zone.is_some_and(|zone| known_zone_ids.contains(&zone));
        if field_visible || !known {
            plain_indices.extend_from_slice(triangle);
        }
    }
    let rock_indices: Vec<_> = bank
        .rock_triangles
        .iter()
        .filter(|(zone, _)| !field_visible && known_zone_ids.contains(zone))
        .flat_map(|(_, triangle)| triangle.iter().copied())
        .collect();
    let rock_active = !rock_indices.is_empty();
    if let Some(mut mesh) = meshes.get_mut(surface) {
        mesh.insert_indices(Indices::U32(plain_indices));
    }
    if let Some(mut rock_mesh) = meshes.get_mut(&bank.rock_surface) {
        rock_mesh.insert_indices(Indices::U32(rock_indices));
    }
    commands.entity(bank.rock_entity).insert(if rock_active {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    });
}

/// `THAW_TERRAIN_VERIFY=1` (native) checks every incremental terrain update
/// against a full recompute and prints the largest attribute difference.
pub(crate) fn verify_terrain() -> bool {
    #[cfg(not(target_arch = "wasm32"))]
    {
        static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
        *ON.get_or_init(|| std::env::var_os("THAW_TERRAIN_VERIFY").is_some_and(|v| v == "1"))
    }
    #[cfg(target_arch = "wasm32")]
    {
        false
    }
}

fn report_terrain_drift(
    terrain: &IsoTerrain,
    known_regions: &[Region],
    fields: &[TerrainField],
    map: &MapData,
    meshes: &Assets<Mesh>,
) {
    let Some(mesh) = meshes.get(&terrain.surface) else {
        return;
    };
    let Some(positions) = mesh
        .attribute(Mesh::ATTRIBUTE_POSITION)
        .and_then(VertexAttributeValues::as_float3)
    else {
        return;
    };
    let globals = terrain
        .globals
        .clone()
        .unwrap_or_else(|| terrain_globals(known_regions, map));
    let all: Vec<usize> = (0..terrain.sources.len()).collect();
    let full = vertex_attributes(
        terrain.attributes(),
        &all,
        positions,
        &terrain.shown_slope_normals,
        known_regions,
        fields,
        map,
        &globals,
    );
    let mut worst = 0.0_f32;
    for (attribute, values) in [
        (Mesh::ATTRIBUTE_COLOR, &full.0),
        (ATTRIBUTE_SPLAT_A, &full.1),
        (ATTRIBUTE_SPLAT_B, &full.2),
    ] {
        if let Some(VertexAttributeValues::Float32x4(shown)) = mesh.attribute(attribute) {
            for (a, b) in shown.iter().zip(values) {
                for k in 0..4 {
                    worst = worst.max((a[k] - b[k]).abs());
                }
            }
        }
    }
    println!("terrain-verify: incremental vs full, largest difference {worst:.6}");
}

/// A heightfield normal tilted by the visible patches' local gradient.
pub(super) fn patch_normal(
    samples: &landform_patch::VertexSamples,
    patches: &[usize],
    vertex: usize,
    base: [f32; 3],
) -> [f32; 3] {
    if patches.is_empty() {
        return base;
    }
    let slope = samples.slope(vertex, patches);
    let base = Vec3::from_array(base);
    Vec3::new(
        base.x / base.y.max(0.01) - slope.x,
        1.0,
        base.z / base.y.max(0.01) - slope.y,
    )
    .normalize_or_zero()
    .to_array()
}

/// Blend the layer weights a baked patch authored (snow, rock, gravel, ice)
/// over the rule weights: the rules keep `1 - sum` of their own.
fn apply_patch_layers(
    indices: &[usize],
    samples: &landform_patch::VertexSamples,
    patches: &[usize],
    splat_a: &mut [[f32; 4]],
    splat_b: &mut [[f32; 4]],
) {
    if patches.is_empty() {
        return;
    }
    for (k, &i) in indices.iter().enumerate() {
        let Some((w, layers)) = samples.authored(i, patches) else {
            continue;
        };
        let authored = w.element_sum().min(1.0);
        if authored <= 0.0 {
            continue;
        }
        // Splat B's last channel is baked cavity, not a layer weight.
        let keep = 1.0 - authored;
        for weight in splat_a[k].iter_mut().chain(splat_b[k][..3].iter_mut()) {
            *weight *= keep;
        }
        for (name, weight) in layers.iter().zip(w.to_array()) {
            let layer = match name.as_str() {
                "snow" => LAYER_SNOW,
                "rock" => LAYER_ROCK,
                "gravel" => LAYER_GRAVEL,
                "ice" => LAYER_ICE,
                "wet" => LAYER_WET,
                "moss" => LAYER_MOSS,
                "vent" => LAYER_VENT,
                _ => continue,
            };
            if layer < 4 {
                splat_a[k][layer] += weight;
            } else {
                splat_b[k][layer - 4] += weight;
            }
        }
    }
}

fn mark_noise(index: u32, salt: u32) -> f32 {
    let mut x = index.wrapping_mul(0x9e3779b9).wrapping_add(salt);
    x ^= x >> 16;
    x = x.wrapping_mul(0x7feb352d);
    x ^= x >> 15;
    x as f32 / u32::MAX as f32
}

/// A six-sided asymmetrical stone used for the Moss frontier's exposed shards.
fn rock_mesh() -> Mesh {
    let mut positions = Vec::new();
    let mut normals = Vec::new();
    let bottom = [
        Vec3::new(-0.70, 0.0, -0.62),
        Vec3::new(0.25, 0.0, -0.82),
        Vec3::new(0.83, 0.0, -0.27),
        Vec3::new(0.61, 0.0, 0.64),
        Vec3::new(-0.25, 0.0, 0.83),
        Vec3::new(-0.82, 0.0, 0.22),
    ];
    let top = [
        Vec3::new(-0.33, 0.86, -0.24),
        Vec3::new(0.18, 1.15, -0.47),
        Vec3::new(0.51, 0.93, -0.16),
        Vec3::new(0.42, 1.09, 0.38),
        Vec3::new(-0.04, 0.82, 0.51),
        Vec3::new(-0.46, 1.04, 0.18),
    ];
    let mut tri = |a: Vec3, b: Vec3, c: Vec3| {
        let n = (b - a).cross(c - a).normalize_or_zero().to_array();
        for p in [a, b, c] {
            positions.push(p.to_array());
            normals.push(n);
        }
    };
    for i in 0..6 {
        let j = (i + 1) % 6;
        tri(bottom[i], top[i], bottom[j]);
        tri(bottom[j], top[i], top[j]);
    }
    let peak = Vec3::new(0.02, 1.08, 0.0);
    for i in 0..6 {
        tri(top[i], peak, top[(i + 1) % 6]);
    }
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh
}

fn mesh_object(
    commands: &mut Commands,
    mesh: Handle<Mesh>,
    mat: Handle<StandardMaterial>,
    pos: Vec3,
    scale: Vec3,
    zone: Option<u32>,
    construction: Option<&super::surface_layers::Construction>,
) {
    let mut e = super::surface_layers::spawn(
        commands,
        construction,
        (
            DespawnOnExit(ViewState::Ready),
            Mesh3d(mesh),
            MeshMaterial3d(mat),
            RenderLayers::layer(0),
            Transform::from_translation(pos).with_scale(scale),
        ),
    );
    if let Some(z) = zone {
        e.insert((IsoRegion(z), PublicRegionScenery(z)));
    }
}

#[derive(Component)]
pub(crate) struct PublicRegionScenery(u32);
impl PublicRegionScenery {
    pub(super) fn zone(&self) -> u32 {
        self.0
    }
}

fn scree_scale(zone: u32, index: u32) -> f32 {
    let high = 4.0 + ((index * 13 + zone.wrapping_mul(5)) % 7) as f32;
    1.55 + high * 0.055
}

/// Give the ring of rocks round a warm hollow its places. A narrow opening
/// toward camp stays, so the route remains visually navigable.
pub(super) fn place_scree(
    plots: &mut Plots,
    replay: &crate::replay::Replay,
    regions: &[regions::Region],
    region: &regions::Region,
    ground: &dyn Fn(Vec2) -> f32,
) {
    if region.biome != Biome::MossHollow {
        return;
    }
    let p = region.center;
    let camp = regions
        .iter()
        .find(|r| r.biome == Biome::Camp)
        .map_or(Vec2::X, |r| (r.center - p).normalize_or_zero());
    let clear = |at: Vec2| {
        (at - p).normalize_or_zero().dot(camp) <= 0.75
            && replay.map.routes.iter().all(|route| {
                let a = Vec2::from_array(route.a);
                let b = Vec2::from_array(route.b);
                let d = b - a;
                let t = ((at - a).dot(d) / d.length_squared().max(0.01)).clamp(0.0, 1.0);
                at.distance(a + d * t) >= 18.0
            })
    };
    for j in 0..9u32 {
        let dir = Vec2::from_angle(j as f32 * std::f32::consts::TAU / 9.0);
        if dir.dot(camp) > 0.75 {
            continue;
        }
        let r = region.radius * (1.24 + (j as f32 * 1.83).sin() * 0.21);
        plots.place(
            Want {
                key: (region.zone, Piece::Scree, j),
                at: p + dir * r,
                reach: Model::Scree.reach() * scree_scale(region.zone, j),
                round: Some(p),
            },
            ground,
            clear,
        );
    }
}

#[allow(clippy::too_many_arguments)]
fn region_scenery(
    commands: &mut Commands,
    replay: &ReplayRes,
    asset_server: &AssetServer,
    look: &crate::look::LookConfig,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    scree: &Handle<bevy::world_serialization::WorldAsset>,
    refresh: Option<&super::discovery::DiscoveryRefresh>,
    construction: Option<&super::surface_layers::Construction>,
) {
    let regions = regions::regions(replay);
    let ground_at = |p| super::surface_layers::height(p, &regions, replay, construction);
    let plots = seating::plots(replay, &regions, construction);
    let basin = super::basin::matches(&replay.map);
    if basin {
        for region in &regions {
            if super::discovery::detail_zone(refresh, region.zone) {
                for (mesh, mut style) in super::basin::outcrops(region, &replay.map, ground_at) {
                    if style.perceptual_roughness > 0.5 {
                        style.base_color_texture = Some(
                            asset_server
                                .load_builder()
                                .with_settings(|settings: &mut ImageLoaderSettings| {
                                    let mut sampler = ImageSamplerDescriptor::linear();
                                    sampler.set_address_mode(bevy::image::ImageAddressMode::Repeat);
                                    settings.sampler = ImageSampler::Descriptor(sampler);
                                })
                                .load("embedded://materials/rock_face_04_albedo_neutral_512.png"),
                        );
                    }
                    mesh_object(
                        commands,
                        meshes.add(mesh),
                        materials.add(style),
                        Vec3::ZERO,
                        Vec3::ONE,
                        Some(region.zone),
                        construction,
                    );
                }
            }
        }
    }
    // One authored research transect joins the inhabited station to the
    // visible xenoflora frontier. Every part is gated by that region's fog;
    // a focused scientist cannot infer a hidden resource from its dressing.
    if !basin
        && let Some(transect) = public_transect(replay, &regions)
        && super::discovery::detail_zone(refresh, transect.frontier_zone)
    {
        let a = transect.camp;
        let b = transect.frontier;
        let side = transect.side;
        let angle = transect.angle;
        mesh_object(
            commands,
            meshes.add(crawler_track_marks(
                transect,
                &regions,
                replay,
                construction,
            )),
            material(materials, Color::srgb(0.16, 0.14, 0.11)),
            Vec3::ZERO,
            Vec3::ONE,
            Some(transect.frontier_zone),
            construction,
        );
        // The hub stands behind the station tanks; the station modules
        // cover its earlier spot beside the camp.
        for (scene, t, shoulder, _) in transect.props() {
            let p = a.lerp(b, t) + side * shoulder;
            let (ground, pitch, roll) = if scene == "thaw_transect_crawler.glb" {
                // Fit the rigid chassis to the two scaled tread footprints.
                // A center sample can sit above the lower near-side soil and
                // leave a visible gap beneath the belt at the play camera.
                let tread_height = |along: f32, lateral: f32| {
                    super::surface_layers::height(
                        p + transect.direction * along + side * lateral,
                        &regions,
                        replay,
                        construction,
                    )
                };
                let span_x = 8.5;
                let span_z = 6.1;
                let front = (tread_height(span_x, -span_z) + tread_height(span_x, span_z)) * 0.5;
                let rear = (tread_height(-span_x, -span_z) + tread_height(-span_x, span_z)) * 0.5;
                let left = (tread_height(-span_x, -span_z) + tread_height(span_x, -span_z)) * 0.5;
                let right = (tread_height(-span_x, span_z) + tread_height(span_x, span_z)) * 0.5;
                let pitch = ((front - rear) / (span_x * 2.0)).atan();
                let roll = ((left - right) / (span_z * 2.0)).atan();
                let ground_fit = Quat::from_rotation_z(pitch) * Quat::from_rotation_x(roll);
                let mut ground = f32::INFINITY;
                for along in [-span_x, 0.0, span_x] {
                    for lateral in [-span_z, span_z] {
                        let belt_bottom = (ground_fit * Vec3::new(along, 0.09 * 1.25, lateral)).y;
                        ground = ground.min(tread_height(along, lateral) - belt_bottom);
                    }
                }
                (ground - 0.08, pitch, roll)
            } else {
                (ground_at(p) + 0.23, 0.0, 0.0)
            };
            super::surface_layers::spawn(
                commands,
                construction,
                (
                    DespawnOnExit(ViewState::Ready),
                    PublicRegionScenery(transect.frontier_zone),
                    IsoRegion(transect.frontier_zone),
                    WorldAssetRoot(asset_server.load(format!("embedded://mesh/{scene}#Scene0"))),
                    RenderLayers::layer(0),
                    Transform::from_xyz(p.x, ground, p.y)
                        .with_rotation(
                            Quat::from_rotation_y(angle)
                                * Quat::from_rotation_z(pitch)
                                * Quat::from_rotation_x(roll),
                        )
                        .with_scale(if scene == "thaw_transect_crawler.glb" {
                            Vec3::splat(1.25)
                        } else {
                            Vec3::ONE
                        }),
                ),
            );
            let light = match scene {
                "thaw_transect_hub.glb" => Some(Color::srgb(1.0, 0.54, 0.23)),
                "thaw_transect_sampler.glb" => Some(Color::srgb(0.49, 0.95, 0.65)),
                _ => None,
            };
            if let Some(color) = light {
                let lamp = LookPointLight::Transect(color.to_linear(), 180_000.0);
                super::surface_layers::spawn(
                    commands,
                    construction,
                    (
                        DespawnOnExit(ViewState::Ready),
                        PublicRegionScenery(transect.frontier_zone),
                        IsoRegion(transect.frontier_zone),
                        lamp,
                        lamp.light(&look.look),
                        Transform::from_xyz(p.x, ground_at(p) + 6.5, p.y),
                    ),
                );
            }
        }
        let conduit = material(materials, Color::srgb(0.13, 0.22, 0.22));
        let signal = emissive(materials, Color::srgb(0.88, 0.43, 0.13));
        for (offset, width, lift, mat) in [(7.5, 3.3, 0.34, conduit), (6.0, 0.27, 0.37, signal)] {
            mesh_object(
                commands,
                meshes.add(transect_strip(a, b, side, offset, width, lift, ground_at)),
                mat,
                Vec3::ZERO,
                Vec3::ONE,
                Some(transect.frontier_zone),
                construction,
            );
        }
    }
    for region in regions
        .iter()
        .filter(|region| super::discovery::detail_zone(refresh, region.zone))
    {
        let zone = region.zone;
        let p = region.center;
        // The initial-only station group is retained across publication.
        // Other scenery follows the actual installed or future constructor.
        let h = if region.biome == Biome::Camp {
            height_at(p)
        } else {
            ground_at(p)
        };
        if region.biome == Biome::Camp {
            if super::discovery::refreshing(refresh) {
                continue;
            }
            let appearance = super::presentation::station_layout();
            let bench = super::basin::matches(&replay.map);
            let mut station = super::surface_layers::spawn(
                commands,
                construction,
                (
                    DespawnOnExit(ViewState::Ready),
                    IsoRegion(zone),
                    WorldAssetRoot(asset_server.load(appearance.map_or_else(
                        || {
                            if bench {
                                "embedded://mesh/nansen_bench.glb#Scene0".to_owned()
                            } else {
                                "embedded://mesh/thaw_station.glb#Scene0".to_owned()
                            }
                        },
                        |a| format!("pack://{}", a.scene),
                    ))),
                    RenderLayers::layer(0),
                    Transform::from_xyz(p.x, h + 0.5, p.y)
                        .with_scale(Vec3::splat(appearance.map_or(1.0, |a| a.scale))),
                ),
            );
            if appearance.is_some() || bench {
                station
                    .insert(super::station_layout::LayoutRoot::default())
                    .observe(super::station_layout::loaded);
            }
            super::surface_layers::spawn(
                commands,
                construction,
                (
                    DespawnOnExit(ViewState::Ready),
                    LookPointLight::Station,
                    LookPointLight::Station.light(&look.look),
                    RenderLayers::layer(0),
                    Transform::from_xyz(p.x, h + look.look.point_lights.station.height, p.y),
                ),
            );
            continue;
        }
        if region.biome == Biome::MossHollow {
            super::surface_layers::spawn(
                commands,
                construction,
                (
                    DespawnOnExit(ViewState::Ready),
                    PublicRegionScenery(zone),
                    IsoRegion(zone),
                    LookPointLight::Moss,
                    LookPointLight::Moss.light(&look.look),
                    Transform::from_xyz(p.x, h + look.look.point_lights.moss.height, p.y),
                ),
            );
            // Broken ice shelves frame the invasion front.
            for j in 0..9u32 {
                let Some(at) = plots.at(zone, Piece::Scree, j) else {
                    continue;
                };
                let angle = j as f32 * std::f32::consts::TAU / 9.0;
                let scale = scree_scale(zone, j);
                super::surface_layers::spawn(
                    commands,
                    construction,
                    (
                        DespawnOnExit(ViewState::Ready),
                        PublicRegionScenery(zone),
                        IsoRegion(zone),
                        WorldAssetRoot(scree.clone()),
                        RenderLayers::layer(0),
                        seating::seat(
                            Model::Scree,
                            Stand {
                                at,
                                yaw: angle + j as f32 * 0.73,
                                scale: Vec3::new(scale, scale * 2.55, scale * 0.85),
                                lift: scale * 0.65,
                            },
                            &[1.0],
                            ground_at,
                        ),
                    ),
                );
            }
        }
        // Regional dressing, including ice, is assembled by iso_dressing.
        // Duplicating it with box props crowded arbitrary generated worlds.
    }
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn refresh_region_scenery(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    construction: Option<Res<super::surface_layers::Construction>>,
    asset_server: Res<AssetServer>,
    look: Res<crate::look::LookConfig>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    refresh: Res<super::discovery::DiscoveryRefresh>,
    existing: Query<(
        Entity,
        &PublicRegionScenery,
        Option<&super::surface_layers::StagedLayer>,
    )>,
) {
    let construction = construction.as_deref();
    let replay = construction.map_or(&*replay, |construction| &construction.replay);
    for (entity, region, staged) in &existing {
        if !super::surface_layers::belongs(staged, construction) {
            continue;
        }
        if refresh.detail(region.0) {
            commands.entity(entity).despawn();
        }
    }
    let scree = asset_server.load("embedded://mesh/thaw_scree_cluster.glb#Scene0");
    region_scenery(
        &mut commands,
        replay,
        &asset_server,
        &look,
        &mut meshes,
        &mut materials,
        &scree,
        Some(&refresh),
        construction,
    );
}

/// The rectangle the detailed terrain mesh covers: the zone centers'
/// bounds, widened so terrain lies beneath the viewport corners when the
/// rotated map is fitted to zone centers. Past it lies the far ring
/// (`iso_horizon`). A function of the public map layout only.
pub(crate) fn terrain_bounds(map: &MapData) -> (Vec2, Vec2) {
    let (mut lo, mut hi) = (Vec2::splat(f32::MAX), Vec2::splat(f32::MIN));
    for z in &map.zones {
        let p = Vec2::new(z.x, z.y);
        lo = lo.min(p);
        hi = hi.max(p);
    }
    if !lo.is_finite() || lo.x > hi.x {
        lo = Vec2::splat(-100.0);
        hi = Vec2::splat(100.0);
    }
    (lo - Vec2::splat(240.0), hi + Vec2::splat(240.0))
}

/// The ground a view that knows nothing draws: the detailed terrain mesh
/// over `terrain_bounds` with no known region and no terrain state in
/// sight. Every never-seen region keeps this ground. A function of the
/// public map layout only.
#[cfg(test)]
pub(crate) fn public_baseline(map: &MapData) -> Mesh {
    let (lo, hi) = terrain_bounds(map);
    terrain_mesh(lo, hi, &[], &[], map).mesh
}

#[derive(Component)]
pub(crate) struct RetainedCrew(String);

pub(super) fn coastal_axes(map: &MapData) -> (Vec4, Vec4) {
    let thermal_site = |id| {
        map.zones.iter().find(|zone| {
            zone.id == id
                && map
                    .resources
                    .iter()
                    .any(|node| node.zone_id == zone.id && node.resource_type == "geothermal_ore")
        })
    };

    if let (Some(ember), Some(cinder)) = (thermal_site(1), thermal_site(2)) {
        let a = Vec2::new(ember.x, ember.y);
        let b = Vec2::new(cinder.x, cinder.y);
        let length = a.distance(b);
        if length > 20.0 {
            let forward = (b - a) / length;
            let mut side = Vec2::new(-forward.y, forward.x);
            if let Some(station) = map.zones.iter().find(|zone| zone.is_outpost)
                && (Vec2::new(station.x, station.y) - (a + b) * 0.5).dot(side) > 0.0
            {
                side = -side;
            }
            (
                Vec4::new(a.x, a.y, forward.x, forward.y),
                Vec4::new(side.x, side.y, length, 1.0),
            )
        } else {
            (Vec4::ZERO, Vec4::ZERO)
        }
    } else {
        (Vec4::ZERO, Vec4::ZERO)
    }
}

#[allow(clippy::too_many_arguments)]
pub fn spawn_world(
    mut commands: Commands,
    asset_server: Res<AssetServer>,
    replay: Res<ReplayRes>,
    seat_link: Option<Res<crate::seat::link::SeatLink>>,
    seat_state: Option<Res<crate::seat::SeatRes>>,
    existing_crew: Query<(Entity, &IsoAgent, Option<&RetainedCrew>)>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut images: ResMut<Assets<Image>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut thermal_materials: ResMut<Assets<ThermalTerrainMaterial>>,
    mut animation_graphs: ResMut<Assets<AnimationGraph>>,
    look: Res<crate::look::LookConfig>,
    mut ring_cache: ResMut<super::iso_horizon::RingCache>,
) {
    #[cfg(target_arch = "wasm32")]
    let _world_timing = crate::startup_timing::Scope::world(replay.generation);
    // The primary stamp records the exact public inputs to the constructor,
    // independently of later pending replacement metadata.
    let primary = PrimaryTerrain {
        map: std::sync::Arc::new(replay.map.clone()),
        key: super::geometry::LayoutKey::new(&replay),
        applied: std::sync::Arc::from([]),
        foundation: None,
    };
    // The sun, fill, ambient and sky light come from the look (look.rs).
    let regions = regions::regions(&replay);
    let (lo, hi) = terrain_bounds(&replay.map);
    // Begin with neutral ice. The first fog update fills in only biome
    // colors the selected view is allowed to know, before a frame renders.
    let TerrainBuild {
        mesh: terrain_mesh,
        sources: terrain_sources,
        profiles: corridor_profiles,
        landform_samples,
        curvature: terrain_curvature,
        slope_normals,
    } = {
        #[cfg(target_arch = "wasm32")]
        let _terrain_timing = crate::startup_timing::Scope::terrain(replay.generation);
        terrain_mesh(lo, hi, &[], &[], &replay.map)
    };
    // Split only the public exposed bank triangles. A known Rime or Glass
    // zone replaces its triangles with the compact scanned-material mesh;
    // unseen zones stay entirely in the original terrain draw.
    let rime_material = if let Some((rime, glass)) = rime_glass_sites(&replay.map) {
        let full_indices = match terrain_mesh.indices() {
            Some(Indices::U32(indices)) => indices.clone(),
            _ => unreachable!("the world terrain uses u32 indices"),
        };
        let mut triangle_zones = Vec::with_capacity(full_indices.len() / 3);
        let mut remap = vec![None; terrain_sources.len()];
        let mut rock_vertices = Vec::new();
        let mut rock_triangles = Vec::new();
        let (triangles, remainder) = full_indices.as_chunks::<3>();
        debug_assert!(remainder.is_empty());
        for triangle in triangles {
            let exposed = triangle
                .iter()
                .map(|&index| landform_samples[index as usize].glacier_exposure)
                .sum::<f32>()
                / 3.0;
            // Exposure is produced only by the reference public Rime-to-Glass
            // pressure front. At 0.08 the face is present but the route and
            // nearly flat contact remain on the existing ground material.
            let zone = if exposed > 0.08 {
                let center = triangle
                    .iter()
                    .map(|&index| terrain_sources[index as usize])
                    .sum::<Vec2>()
                    / 3.0;
                let a_distance = center.distance_squared(Vec2::new(rime.x, rime.y));
                let b_distance = center.distance_squared(Vec2::new(glass.x, glass.y));
                Some(if a_distance <= b_distance {
                    rime.id
                } else {
                    glass.id
                })
            } else {
                None
            };
            if let Some(zone) = zone {
                let mut remap_index = |index: u32| {
                    *remap[index as usize].get_or_insert_with(|| {
                        let next = rock_vertices.len() as u32;
                        rock_vertices.push(index as usize);
                        next
                    })
                };
                let local = [
                    remap_index(triangle[0]),
                    remap_index(triangle[1]),
                    remap_index(triangle[2]),
                ];
                rock_triangles.push((zone, local));
            }
            triangle_zones.push(zone);
        }
        let positions = match terrain_mesh.attribute(Mesh::ATTRIBUTE_POSITION) {
            Some(VertexAttributeValues::Float32x3(values)) => values,
            _ => unreachable!("the world terrain has vec3 positions"),
        };
        let normals = match terrain_mesh.attribute(Mesh::ATTRIBUTE_NORMAL) {
            Some(VertexAttributeValues::Float32x3(values)) => values,
            _ => unreachable!("the world terrain has vec3 normals"),
        };
        let colors = match terrain_mesh.attribute(Mesh::ATTRIBUTE_COLOR) {
            Some(VertexAttributeValues::Float32x4(values)) => values,
            _ => unreachable!("the world terrain has vec4 colors"),
        };
        let mut rock_mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        );
        rock_mesh.insert_attribute(
            Mesh::ATTRIBUTE_POSITION,
            rock_vertices
                .iter()
                .map(|&index| positions[index])
                .collect::<Vec<_>>(),
        );
        rock_mesh.insert_attribute(
            Mesh::ATTRIBUTE_NORMAL,
            rock_vertices
                .iter()
                .map(|&index| normals[index])
                .collect::<Vec<_>>(),
        );
        rock_mesh.insert_attribute(
            Mesh::ATTRIBUTE_COLOR,
            rock_vertices
                .iter()
                .map(|&index| colors[index])
                .collect::<Vec<_>>(),
        );
        for attribute in [ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B] {
            let Some(VertexAttributeValues::Float32x4(values)) = terrain_mesh.attribute(attribute)
            else {
                unreachable!("the world terrain has splat weights");
            };
            rock_mesh.insert_attribute(
                attribute,
                rock_vertices
                    .iter()
                    .map(|&index| values[index])
                    .collect::<Vec<_>>(),
            );
        }
        rock_mesh.insert_indices(Indices::U32(
            rock_triangles
                .iter()
                .flat_map(|(_, triangle)| triangle.iter().copied())
                .collect(),
        ));
        // The bank draws with the terrain material, inserted below once it
        // exists, and carries the same layer weights as the ground it cuts.
        let rock_surface = meshes.add(rock_mesh);
        let rock_entity = commands
            .spawn((
                DespawnOnExit(ViewState::Ready),
                Mesh3d(rock_surface.clone()),
                RenderLayers::layer(0),
                Transform::default(),
                Visibility::Hidden,
            ))
            .id();
        Some(RimeBankMaterial {
            rock_local: remap,
            full_indices,
            triangle_zones,
            rock_vertices,
            rock_triangles,
            rock_surface,
            rock_entity,
        })
    } else {
        None
    };
    let base_positions = terrain_mesh
        .attribute(Mesh::ATTRIBUTE_POSITION)
        .and_then(VertexAttributeValues::as_float3)
        .expect("terrain positions")
        .to_vec();
    let base_normals = terrain_mesh
        .attribute(Mesh::ATTRIBUTE_NORMAL)
        .and_then(VertexAttributeValues::as_float3)
        .expect("terrain normals")
        .to_vec();
    let terrain_surface = meshes.add(terrain_mesh);
    let coastal_face = asset_server
        .load_builder()
        .with_settings(|settings: &mut ImageLoaderSettings| {
            settings.sampler = ImageSampler::Descriptor(ImageSamplerDescriptor::linear());
        })
        .load("embedded://materials/coastal_thermal_projected_512x192.png");
    let route_distance = images.add(iso_corridor::material_distance_image(&replay.map, lo, hi));
    let (coastal_axis, coastal_side) = coastal_axes(&replay.map);
    let textures = terrain_textures(&mut images);
    let terrain_material = thermal_materials.add(ThermalTerrainMaterial {
        base: StandardMaterial {
            base_color: Color::WHITE,
            perceptual_roughness: 0.9,
            ..default()
        },
        extension: ThermalExtension {
            layers_albedo: textures.layers_albedo,
            layers_normal: textures.layers_normal,
            macro_noise: textures.macro_noise,
            route_distance,
            coastal_face,
            uniform: TerrainUniform {
                look: TerrainParams::for_map(&replay.map),
                site: TerrainSite {
                    coastal_axis,
                    coastal_side,
                    route_rect: Vec4::new(lo.x, lo.y, hi.x - lo.x, hi.y - lo.y),
                    field_enabled: Vec4::ZERO,
                    vent_mouths: [Vec4::ZERO; VENT_MOUTHS],
                },
            },
        },
    });
    if let Some(bank) = &rime_material {
        commands
            .entity(bank.rock_entity)
            .insert(MeshMaterial3d(terrain_material.clone()));
    }
    let terrain_sources_for_tiles = terrain_sources.clone();
    // Where the steam rises from each geothermal node (iso_geothermal_site);
    // the glowing cracks gather round these mouths.
    let vent_nodes: Vec<(u64, Vec2)> = replay
        .map
        .resources
        .iter()
        .filter(|node| node.resource_type == "geothermal_ore")
        .filter_map(|node| {
            super::iso_geothermal_site::contact(&replay, node).map(|at| (node.id, at))
        })
        .collect();
    let vent_mouths = replay
        .map
        .resources
        .iter()
        .filter(|node| node.resource_type == "geothermal_ore")
        .filter_map(|node| {
            super::iso_geothermal_site::contact(&replay, node).map(|at| (node.zone_id, at))
        })
        .collect();
    // Each zone's ground level: the median height within half its radius
    // of the center, from the public heightfield. Warm ground fades out
    // with height above this floor, so ridges round a vent keep snow caps.
    let zone_floors = regions
        .iter()
        .map(|region| {
            let mut near: Vec<f32> = terrain_sources
                .iter()
                .zip(&base_positions)
                .filter(|(p, _)| p.distance(region.center) < region.radius.max(4.0) * 0.5)
                .map(|(_, position)| position[1])
                .collect();
            near.sort_by(f32::total_cmp);
            (
                region.zone,
                near.get(near.len() / 2).copied().unwrap_or(0.0),
            )
        })
        .collect();
    commands.insert_resource(IsoTerrain {
        installed_map: primary.map.clone(),
        installed_key: primary.key.clone(),
        zone_floors,
        vent_mouths,
        vent_nodes,
        surface: terrain_surface.clone(),
        material: terrain_material.clone(),
        sources: terrain_sources,
        profiles: corridor_profiles,
        landform_samples,
        curvature: terrain_curvature,
        shown_slope_normals: slope_normals.clone(),
        slope_normals,
        base_positions,
        base_normals,
        known: Vec::new(),
        patch_samples: Default::default(),
        tiles: TerrainTiles::new(&terrain_sources_for_tiles, 32.0),
        globals: None,
        foundation: None,
        rime_material,
        revocation_hidden: false,
    });
    let terrain_material_for_ring = terrain_material.clone();
    commands.spawn((
        DespawnOnExit(ViewState::Ready),
        primary,
        Visibility::Inherited,
        Mesh3d(terrain_surface),
        MeshMaterial3d(terrain_material),
        RenderLayers::layer(0),
        Transform::default(),
    ));
    let box_mesh = meshes.add(Cuboid::default());
    let cargo_frame = material(&mut materials, Color::srgb(0.28, 0.31, 0.30));
    let stone = meshes.add(rock_mesh());
    let frost = material(&mut materials, Color::srgb(0.54, 0.72, 0.77));
    let ice_shard = material(&mut materials, Color::srgb(0.36, 0.56, 0.68));
    let scree = asset_server.load("embedded://mesh/thaw_scree_cluster.glb#Scene0");

    // Low glacier shards break up the outer field while leaving routes and
    // zone landmarks open. Their positions come from stable hashes, not a
    // shared simulation random stream.
    for i in 0..90 {
        let p = Vec2::new(
            lo.x + (hi.x - lo.x) * mark_noise(i, 0x5a13ac7b),
            lo.y + (hi.y - lo.y) * mark_noise(i, 0x746bc128),
        );
        if regions
            .iter()
            .any(|r| p.distance(r.center) < r.radius * 1.45)
        {
            continue;
        }
        if snow_drift(p) < 0.38 || landform_patch::in_section(p, &replay.map) {
            continue;
        }
        if replay.map.routes.iter().any(|r| {
            let a = Vec2::from_array(r.a);
            let b = Vec2::from_array(r.b);
            let d = b - a;
            let t = ((p - a).dot(d) / d.length_squared().max(0.01)).clamp(0.0, 1.0);
            p.distance(a + d * t) < 16.0
        }) {
            continue;
        }
        let wide = 4.0 + 5.0 * mark_noise(i, 0xe064db19);
        let tall = 1.8 + 3.7 * mark_noise(i, 0x996a21e5);
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            Mesh3d(stone.clone()),
            MeshMaterial3d(if i % 5 == 0 {
                frost.clone()
            } else {
                ice_shard.clone()
            }),
            RenderLayers::layer(0),
            Transform::from_xyz(p.x, height_at(p), p.y)
                .with_rotation(Quat::from_rotation_y(
                    mark_noise(i, 0x415c7e02) * std::f32::consts::TAU,
                ))
                .with_scale(Vec3::new(wide, tall, wide * 0.72)),
        ));
    }

    // Past the detailed terrain, the far ring runs the public relief out
    // to a closed horizon of ice and rock massifs (`iso_horizon`). It
    // replaces the dark plane that filled the corners of wide viewports, and
    // in first person it stands where the sky would otherwise show below
    // the horizon.
    super::iso_horizon::spawn_ring(
        &mut commands,
        &mut meshes,
        &mut thermal_materials,
        &terrain_material_for_ring,
        lo,
        hi,
        &replay,
        &mut ring_cache,
    );

    // Continuous packed trails follow the surface. A narrow guide inlay
    // carries the recorded flooded/blocked state.
    let mut route_mats = Vec::new();
    for (route_index, r) in replay.map.routes.iter().enumerate() {
        let a = Vec2::from(r.a);
        let b = Vec2::from(r.b);
        let lane = materials.add(StandardMaterial {
            // The packed track itself marks a healthy route. Reserve the
            // narrow inlay for disrupted or flooded routes, where it conveys
            // state without drawing a dark scratch over every normal path.
            base_color: palette::ISO_ROUTE_NORMAL.with_alpha(0.0),
            alpha_mode: AlphaMode::Blend,
            emissive: LinearRgba::BLACK,
            perceptual_roughness: 0.8,
            ..default()
        });
        route_mats.push((r.id, lane.clone()));
        mesh_object(
            &mut commands,
            meshes.add(super::iso_routes::trail_gravel(
                a,
                b,
                route_index,
                &replay.map,
            )),
            material(&mut materials, Color::WHITE),
            Vec3::ZERO,
            Vec3::ONE,
            None,
            None,
        );
        mesh_object(
            &mut commands,
            meshes.add(super::iso_routes::guide_inlay(
                a,
                b,
                route_index,
                &replay.map,
            )),
            lane,
            Vec3::ZERO,
            Vec3::ONE,
            None,
            None,
        );
    }
    commands.insert_resource(IsoRouteMaterials(route_mats));

    region_scenery(
        &mut commands,
        &replay,
        &asset_server,
        &look,
        &mut meshes,
        &mut materials,
        &scree,
        None,
        None,
    );
    let identity_ring = meshes.add(Torus::new(0.41, 0.46));
    // The selected seat has a double-value target, legible on pale ice and
    // dark soil without borrowing a scientist, route, heat, or hazard hue.
    let focus_dark = meshes.add(Torus::new(0.65, 0.74));
    let focus_light = meshes.add(Torus::new(0.60, 0.65));
    // A small downward locator remains visible if relief or fauna covers the
    // ground ring, while its neutral value leaves the suit colors distinct.
    let focus_pointer_dark = meshes.add(Cone::new(0.26, 0.36));
    let focus_pointer_light = meshes.add(Cone::new(0.17, 0.26));
    let focus_dark_material = materials.add(StandardMaterial {
        base_color: palette::ISO_FOCUS_DARK,
        unlit: true,
        ..default()
    });
    let focus_light_material = materials.add(StandardMaterial {
        base_color: palette::ISO_FOCUS_LIGHT,
        unlit: true,
        ..default()
    });
    let rig_paths = [
        "embedded://mesh/thaw_scientist_surveyor.glb",
        "embedded://mesh/thaw_scientist_engineer.glb",
        "embedded://mesh/thaw_scientist_biologist.glb",
        "embedded://mesh/thaw_scientist_cartographer.glb",
    ];
    let rig_graphs: Vec<_> = rig_paths
        .iter()
        .take(replay.episode.agent_count.min(rig_paths.len()))
        .map(|path| {
            // The suit's own five clips and the shared library clips, in
            // `Clip::ALL` order. The library plays on every suit by bone name.
            let clips = Clip::ALL.map(|clip| {
                let (index, file) = match clip.source() {
                    ClipSource::Suit(index) => (index, *path),
                    ClipSource::Library(index) => (index, scientist_clips::LIBRARY),
                };
                asset_server.load(GltfAssetLabel::Animation(index).from_asset(file))
            });
            let (clips, resting_sources) = with_resting_clips(clips, &asset_server);
            let mut graph = AnimationGraph::new();
            let nodes = clips
                .iter()
                .flat_map(|clip| std::iter::repeat_n(clip, scientist_clips::SLOTS))
                .map(|clip| graph.add_clip(clip.clone(), 1.0, graph.root))
                .collect();
            RigAnimation {
                graph: animation_graphs.add(graph),
                nodes,
                clips,
                resting_sources,
            }
        })
        .collect();
    let continuous_session = seat_state
        .as_ref()
        .and_then(|seat| seat.hello.as_ref())
        .filter(|hello| hello.controller.is_some())
        .map(|hello| hello.session_id.as_str());
    for (entity, _, retained) in &existing_crew {
        if retained.is_some_and(|r| Some(r.0.as_str()) != continuous_session) {
            commands.entity(entity).despawn();
        }
    }
    for k in 0..replay.episode.agent_count {
        if existing_crew.iter().any(|(_, agent, retained)| {
            agent.0 == k && retained.is_some_and(|r| Some(r.0.as_str()) == continuous_session)
        }) {
            continue;
        }
        let shell = rig_paths[k % rig_paths.len()];
        let accent = material(
            &mut materials,
            palette::AGENTS_ART[k % palette::AGENTS_ART.len()],
        );
        let mut crew_root = commands.spawn((
            IsoAgent(k),
            // Blender's glTF conversion puts the authored visor on +Z.
            Transform::from_rotation(Quat::from_rotation_y(-0.79))
                .with_scale(Vec3::splat(SCIENTIST_ROOT_SCALE)),
            Visibility::Hidden,
        ));
        if let Some(session) = continuous_session {
            crew_root.insert(RetainedCrew(session.to_string()));
        } else {
            crew_root.insert(DespawnOnExit(ViewState::Ready));
        }
        crew_root.with_children(|parent| {
            parent.spawn((
                LookPointLight::Suit,
                LookPointLight::Suit.light(&look.look),
                RenderLayers::layer(0),
                Transform::default(),
                Visibility::Hidden,
            ));
            parent.spawn((
                IsoAgentPart {
                    agent: k,
                    kind: AgentPartKind::Shell,
                },
                rig_graphs[k % rig_paths.len()].clone(),
                ShellRig(asset_server.load(shell)),
                WorldAssetRoot(asset_server.load(GltfAssetLabel::Scene(0).from_asset(shell))),
                RenderLayers::layer(0),
                // The role forms need to read at the native 900 px play
                // camera. Scale the visible rig about its ground origin;
                // keep the contact and selection rings at world size.
                Transform::from_scale(Vec3::splat(SCIENTIST_SHELL_SCALE)),
            ));
            parent.spawn((
                IsoAgentPart {
                    agent: k,
                    kind: AgentPartKind::GroundRing,
                },
                Mesh3d(identity_ring.clone()),
                MeshMaterial3d(accent.clone()),
                RenderLayers::layer(0),
                Transform::from_xyz(0.0, 0.01, 0.0),
            ));
            parent.spawn((
                IsoAgentPart {
                    agent: k,
                    kind: AgentPartKind::FocusRingDark,
                },
                Mesh3d(focus_dark.clone()),
                MeshMaterial3d(focus_dark_material.clone()),
                RenderLayers::layer(0),
                Transform::from_xyz(0.0, 0.01, 0.0),
                Visibility::Hidden,
            ));
            parent.spawn((
                IsoAgentPart {
                    agent: k,
                    kind: AgentPartKind::FocusRingLight,
                },
                Mesh3d(focus_light.clone()),
                MeshMaterial3d(focus_light_material.clone()),
                RenderLayers::layer(0),
                Transform::from_xyz(0.0, 0.011, 0.0),
                Visibility::Hidden,
            ));
            parent.spawn((
                IsoAgentPart {
                    agent: k,
                    kind: AgentPartKind::FocusPointerDark,
                },
                Mesh3d(focus_pointer_dark.clone()),
                MeshMaterial3d(focus_dark_material.clone()),
                RenderLayers::layer(0),
                Transform::from_xyz(
                    0.0,
                    SCIENTIST_HELMET_HEIGHT * SCIENTIST_SHELL_SCALE + 0.06,
                    0.0,
                )
                .with_rotation(Quat::from_rotation_z(std::f32::consts::PI)),
                Visibility::Hidden,
            ));
            parent.spawn((
                IsoAgentPart {
                    agent: k,
                    kind: AgentPartKind::FocusPointerLight,
                },
                Mesh3d(focus_pointer_light.clone()),
                MeshMaterial3d(focus_light_material.clone()),
                RenderLayers::layer(0),
                Transform::from_xyz(
                    0.0,
                    SCIENTIST_HELMET_HEIGHT * SCIENTIST_SHELL_SCALE + 0.12,
                    0.0,
                )
                .with_rotation(Quat::from_rotation_z(std::f32::consts::PI)),
                Visibility::Hidden,
            ));
            // A common carrier stays tied to the visible inventory. The
            // four detachable pieces below correspond to occupied slots.
            for (position, size) in rack_bars() {
                parent.spawn((
                    IsoAgentPart {
                        agent: k,
                        kind: AgentPartKind::CargoFrame,
                    },
                    Mesh3d(box_mesh.clone()),
                    MeshMaterial3d(cargo_frame.clone()),
                    RenderLayers::layer(0),
                    Transform::from_translation(position).with_scale(size),
                    Visibility::Hidden,
                ));
            }
            for slot in 0..4 {
                let base = cargo_slot(k, slot);
                // `cargo::dress` swaps in the model of what is carried.
                let scene = "embedded://mesh/thaw_cargo.glb#Scene0";
                parent.spawn((
                    IsoAgentPart {
                        agent: k,
                        kind: AgentPartKind::CargoSlot(slot),
                    },
                    WorldAssetRoot(asset_server.load(scene)),
                    RenderLayers::layer(0),
                    Transform::from_translation(base),
                    Visibility::Hidden,
                ));
                let tab = if slot >= 2 {
                    Vec3::new(0.12, 0.06, 0.018)
                } else {
                    Vec3::new(0.10, 0.06, 0.018)
                };
                parent.spawn((
                    IsoAgentPart {
                        agent: k,
                        kind: AgentPartKind::CargoSignal(slot),
                    },
                    Mesh3d(box_mesh.clone()),
                    MeshMaterial3d(material(&mut materials, palette::TEXT_MUTED)),
                    RenderLayers::layer(0),
                    Transform::from_translation(base + SIGNAL_AT).with_scale(tab),
                    Visibility::Hidden,
                ));
            }
        });
    }
    // Each recorded frame stores fauna densely in slot order: update_world
    // reads frame.fauna.get(slot). A complete recording therefore needs only
    // its largest frame length, not 48 copies of all three GLB scenes. Live
    // feeds and seat captures can grow after Ready, so retain the full pool.
    let fauna_slots = if replay.live || seat_link.is_some() || replay.frames.is_empty() {
        FAUNA_POOL
    } else {
        replay
            .frames
            .iter()
            .map(|frame| frame.fauna.len())
            .max()
            // One spare slot holds a repelled leviathan while it leaves.
            .map_or(FAUNA_POOL, |most| most + 1)
            .min(FAUNA_POOL)
    };
    let leviathan_clip = asset_server
        .load(GltfAssetLabel::Animation(0).from_asset("embedded://mesh/thaw_leviathan.glb"));
    let mut leviathan_graph = AnimationGraph::new();
    let leviathan_node =
        leviathan_graph.add_clip(leviathan_clip.clone(), 1.0, leviathan_graph.root);
    let leviathan_rig = LeviathanRigAnimation {
        graph: animation_graphs.add(leviathan_graph),
        node: leviathan_node,
        clip: leviathan_clip,
    };
    for k in 0..fauna_slots {
        commands
            .spawn((
                DespawnOnExit(ViewState::Ready),
                IsoFauna(k),
                RenderLayers::layer(0),
                Transform::default(),
                Visibility::Hidden,
            ))
            .with_children(|parent| {
                for (kind, scene) in [
                    ("leviathan", "embedded://mesh/thaw_leviathan.glb#Scene0"),
                    ("stalker", "embedded://mesh/thaw_stalker.glb#Scene0"),
                    ("grazer", "embedded://mesh/thaw_grazer_striking.glb#Scene0"),
                ] {
                    let (scene, scale) = super::presentation::fauna_scene(kind, scene);
                    let mut entity = parent.spawn((
                        IsoFaunaModel {
                            slot: k,
                            kind: kind.into(),
                            pack_scale: scale,
                            feed_limit: 1.0,
                        },
                        super::fauna_footprint::ModelBounds::new(
                            &asset_server,
                            &scene,
                            kind,
                            scale,
                        ),
                        WorldAssetRoot(asset_server.load(scene.clone())),
                        RenderLayers::layer(0),
                        Transform::from_scale(Vec3::splat(scale)),
                        Visibility::Hidden,
                    ));
                    if matches!(kind, "grazer" | "stalker") {
                        entity.insert(AuthoredFaunaRig(
                            asset_server.load(scene.split('#').next().unwrap_or(&scene).to_owned()),
                        ));
                    } else if kind == "leviathan" {
                        entity.insert(leviathan_rig.clone());
                    }
                }
            });
    }
}

/// A live slot may receive a newly observed authored species after Ready.
/// Keep only one custom scene per slot instead of cloning every pack entry.
pub fn sync_fauna_models(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    server: Res<AssetServer>,
    slots: Query<(Entity, &IsoFauna, &Children)>,
    models: Query<&IsoFaunaModel>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    for (entity, slot, children) in &slots {
        let Some(animal) = frame.fauna.get(slot.0).filter(|f| !fog.fauna_hidden(f.id)) else {
            continue;
        };
        let desired = super::presentation::custom_fauna_scene(&animal.kind);
        let mut present = false;
        for &child in children {
            let Ok(model) = models.get(child) else {
                continue;
            };
            if ["leviathan", "stalker", "grazer"].contains(&model.kind.as_str()) {
                continue;
            }
            if desired.is_some() && model.kind == animal.kind {
                present = true;
            } else {
                commands.entity(child).despawn();
            }
        }
        if !present && let Some((scene, scale)) = desired {
            commands.entity(entity).with_children(|parent| {
                parent.spawn((
                    IsoFaunaModel {
                        slot: slot.0,
                        kind: animal.kind.clone(),
                        pack_scale: scale,
                        feed_limit: 1.0,
                    },
                    AuthoredFaunaRig(
                        server.load(scene.split('#').next().unwrap_or(&scene).to_owned()),
                    ),
                    super::fauna_footprint::ModelBounds::new(&server, &scene, &animal.kind, scale),
                    WorldAssetRoot(server.load(scene)),
                    RenderLayers::layer(0),
                    Transform::from_scale(Vec3::splat(scale)),
                    Visibility::Hidden,
                ));
            });
        }
    }
}

/// A creator's named clips work without a per-species code branch. Static
/// GLBs remain static; the accepted predator clips keep their existing graph.
#[allow(clippy::type_complexity)]
pub fn attach_authored_fauna_rigs(
    mut commands: Commands,
    models: Query<(Entity, &AuthoredFaunaRig), Without<FaunaRigAnimation>>,
    gltfs: Res<Assets<Gltf>>,
    meshes: Res<Assets<GltfMesh>>,
    mut graphs: ResMut<Assets<AnimationGraph>>,
    mut cached: Local<HashMap<AssetId<Gltf>, Option<FaunaRigAnimation>>>,
) {
    for (entity, source) in &models {
        let Some(gltf) = gltfs.get(&source.0) else {
            continue;
        };
        if let std::collections::hash_map::Entry::Vacant(entry) = cached.entry(source.0.id()) {
            let clips = [
                "Idle",
                "Walk",
                if gltf.named_animations.contains_key("Feed") {
                    "Feed"
                } else {
                    "Attack"
                },
            ]
            .map(|name| gltf.named_animations.get(name).cloned());
            let rig = if let [Some(idle), Some(walk), Some(work)] = clips {
                if gltf.meshes.iter().any(|h| meshes.get(h).is_none()) {
                    continue;
                }
                let metadata = gltf
                    .meshes
                    .iter()
                    .filter_map(|h| meshes.get(h))
                    .filter_map(|m| m.extras.as_ref())
                    .find_map(|extra| super::fauna_motion::profile(&extra.value));
                let clips = [idle, walk, work];
                let mut graph = AnimationGraph::new();
                let nodes = clips
                    .each_ref()
                    .map(|clip| graph.add_clip(clip.clone(), 1.0, graph.root));
                let threat = gltf
                    .named_animations
                    .get("Threat")
                    .map(|clip| (graph.add_clip(clip.clone(), 1.0, graph.root), clip.clone()));
                Some(FaunaRigAnimation {
                    graph: graphs.add(graph),
                    nodes,
                    clips,
                    threat,
                    stride: metadata.map(|p| p.0),
                    positive_forward: metadata.is_some_and(|p| p.1),
                    feed_clip: gltf.named_animations.contains_key("Feed"),
                })
            } else {
                None
            };
            entry.insert(rig);
        }
        if let Some(rig) = cached.get(&source.0.id()).and_then(|r| r.clone()) {
            commands.entity(entity).insert(rig);
        }
        commands.entity(entity).remove::<AuthoredFaunaRig>();
    }
}

/// A place on the back of a suit's pack, on the scientist's root: `x` in the
/// root's units and the height `y` in the suit's own meters. The pack's back
/// is 0.35 to 0.44 m behind the suit's middle and 1.0 to 1.5 m up; lower than
/// that the load hangs loose behind the hips when the suit leans into a run.
fn on_pack(x: f32, y: f32) -> Vec3 {
    Vec3::new(x, y * SCIENTIST_SHELL_SCALE, -0.43 * SCIENTIST_SHELL_SCALE)
}

/// The two bars of the cargo rack, middle and size on the scientist's root.
/// They reach forward into the pack that holds them.
pub(crate) fn rack_bars() -> [(Vec3, Vec3); 2] {
    let forward = Vec3::Z * 0.06 * SCIENTIST_SHELL_SCALE;
    [1.51, 1.15].map(|y| {
        let size = Vec3::new(0.66, 0.07, 0.28);
        let below = Vec3::Y * (0.175 + size.y * 0.5 - 0.002);
        (on_pack(0.0, y) + forward - below, size)
    })
}

/// The middle of cargo slot `slot` on the pack: two low, then two high.
pub(crate) fn cargo_slot(agent: usize, slot: usize) -> Vec3 {
    // Depth of the pack under each crate, measured from the bind meshes.
    // The cartographer carries a thicker case on the left.
    let back = match agent % 4 {
        0 => 0.397,
        1 => 0.244,
        2 => 0.442,
        _ => [0.434, 0.369, 0.404, 0.382][slot],
    };
    // Only the front lip seats in the pack. The signal follows the crate.
    let z = (0.016 - back) * SCIENTIST_SHELL_SCALE - CRATE_DEPTH;
    let right = (slot % 2) as f32;
    // Each pair shares one level support. Seat the flat base of the
    // tub two millimetres into the top of the bar.
    let y = if slot >= 2 { 1.51 } else { 1.15 };
    Vec3::new(right * 0.62 - 0.31, y * SCIENTIST_SHELL_SCALE, z)
}

/// Half the depth of a crate, and where its signal is from its middle, on the
/// scientist's root.
const CRATE_DEPTH: f32 = 0.154;
const SIGNAL_AT: Vec3 = Vec3::new(0.0, 0.08, -0.15);

/// How much nearer the suit's middle than `on_pack` scientist `agent`'s pack
/// ends, in the suit's meters, in the order of the shells. The engineer's is
/// shallow and the surveyor's slopes away at the top, so cargo mounted behind
/// the other two hangs clear of them.
fn pack_inset(agent: usize) -> f32 {
    [0.04, 0.1, 0.0, 0.0][agent % 4]
}

/// The glTF behind a scientist shell, for its rest skeleton.
#[derive(Component)]
pub(crate) struct ShellRig(Handle<Gltf>);

impl ShellRig {
    pub(crate) fn gltf(&self) -> &Handle<Gltf> {
        &self.0
    }
}

/// Marks a shell whose cargo already rides its chest bone.
#[derive(Component)]
pub(crate) struct CargoMounted;

/// Carry the backpack cargo on the suit's chest bone.
///
/// The cargo parts are spawned on the scientist's root at the rest pose's
/// back. The shell then leans for work and the rig's clips bend the spine,
/// so root-held cargo floated away from the torso. Once a shell's rig is in
/// the world this moves each cargo part under its `Chest` bone, keeping the
/// bind-pose placement (from the skin, not the animated pose), so it follows
/// every lean and clip.
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub(crate) fn mount_cargo_on_spine(
    mut commands: Commands,
    gltfs: Res<Assets<Gltf>>,
    skins: Res<Assets<GltfSkin>>,
    bindposes: Res<Assets<SkinnedMeshInverseBindposes>>,
    shells: Query<(Entity, &IsoAgentPart, &ShellRig, &ChildOf), Without<CargoMounted>>,
    parts: Query<(Entity, &IsoAgentPart, &Transform, &ChildOf)>,
    children: Query<&Children>,
    names: Query<&Name>,
) {
    for (shell, shell_part, rig, shell_parent) in &shells {
        let Some(gltf) = gltfs.get(&rig.0) else {
            continue;
        };
        let Some(chest_node) = gltf.named_nodes.get("Chest") else {
            commands.entity(shell).insert(CargoMounted);
            continue;
        };
        let Some(chest) = children
            .iter_descendants(shell)
            .find(|e| names.get(*e).is_ok_and(|n| n.as_str() == "Chest"))
        else {
            continue;
        };
        // The skin's inverse bind matrix takes shell-space points (the
        // bind pose, which the cargo placement was authored against) into
        // the chest's frame, exactly as the skinned suit itself is bound.
        let Some(bind) = gltf.skins.iter().find_map(|skin| {
            let skin = skins.get(skin)?;
            let joint = skin.joints.iter().position(|j| j.id() == chest_node.id())?;
            bindposes
                .get(&skin.inverse_bind_matrices)
                .and_then(|m| m.get(joint).copied())
        }) else {
            continue;
        };
        // The shell rests at its scale on the root origin; leans come later.
        let shell_rest = Affine3A::from_scale(Vec3::splat(SCIENTIST_SHELL_SCALE));
        let into_chest = Affine3A::from_mat4(bind) * shell_rest.inverse();
        for (entity, part, transform, parent) in &parts {
            if part.agent != shell_part.agent
                || parent.parent() != shell_parent.parent()
                || !matches!(
                    part.kind,
                    AgentPartKind::CargoFrame
                        | AgentPartKind::CargoSlot(_)
                        | AgentPartKind::CargoSignal(_)
                )
            {
                continue;
            }
            let mut mount = *transform;
            if matches!(part.kind, AgentPartKind::CargoFrame) {
                mount.translation.z += pack_inset(part.agent) * SCIENTIST_SHELL_SCALE;
            }
            let local = Transform::from_matrix(Mat4::from(into_chest * mount.compute_affine()));
            let mut mounted = commands.entity(entity);
            mounted.insert((ChildOf(chest), local));
            if let AgentPartKind::CargoSlot(slot) | AgentPartKind::CargoSignal(slot) = part.kind {
                let front = match part.kind {
                    AgentPartKind::CargoSignal(_) => Vec3::Z * CRATE_DEPTH - SIGNAL_AT,
                    _ => Vec3::Z * CRATE_DEPTH,
                };
                mounted.insert(crate::fx::bones::CargoRest {
                    agent: part.agent,
                    slot,
                    rest: local,
                });
                mounted.insert(crate::fx::bones::CargoSeat(
                    into_chest.transform_vector3(front),
                ));
            } else {
                mounted.insert(crate::fx::bones::RackRest {
                    agent: part.agent,
                    rest: local,
                });
            }
        }
        commands.entity(shell).insert(CargoMounted);
    }
}

#[derive(Resource)]
pub(crate) struct IsoRouteMaterials(pub(super) Vec<(Option<u32>, Handle<StandardMaterial>)>);

impl IsoTerrain {
    /// Consume the worker's constructor inputs without recomputing the
    /// heightfield or copying its arrays on the main thread. The caller owns
    /// GPU validation and the same-frame drawable/stamp publication.
    pub(super) fn prepared(
        source: super::surface_prepare::PreparedSurface,
        key: super::geometry::LayoutKey,
        known: TerrainKnownKey,
        surface: Handle<Mesh>,
        material: Handle<ThermalTerrainMaterial>,
        bank: Option<(Entity, Handle<Mesh>)>,
    ) -> (Self, PrimaryTerrain) {
        let super::surface_prepare::PreparedSurface {
            map,
            primary,
            inputs,
            bank: partition,
            ..
        } = source;
        let super::terrain_prepare::KnownInputs {
            known: applied,
            base_positions,
            base_normals,
            shown_slopes,
            samples,
            zone_floors,
            vent_mouths,
            globals,
            tiles,
        } = inputs;
        let stamp = PrimaryTerrain {
            map: map.clone(),
            key: key.clone(),
            applied: applied.into(),
            foundation: None,
        };
        let rime_material =
            partition.zip(bank).map(
                |(partition, (rock_entity, rock_surface))| RimeBankMaterial {
                    rock_local: partition.rock_local,
                    full_indices: partition.full_indices,
                    triangle_zones: partition.triangle_zones,
                    rock_vertices: partition.rock_vertices,
                    rock_triangles: partition.rock_triangles,
                    rock_surface,
                    rock_entity,
                },
            );
        let vent_nodes = map
            .resources
            .iter()
            .filter(|node| node.resource_type == "geothermal_ore")
            .filter_map(|node| {
                super::iso_geothermal_site::contact_on_map(&map, node).map(|at| (node.id, at))
            })
            .collect();
        (
            Self {
                installed_map: map,
                installed_key: key,
                zone_floors,
                vent_mouths,
                vent_nodes,
                surface,
                material,
                sources: primary.sources,
                profiles: primary.profiles,
                landform_samples: primary.landform_samples,
                curvature: primary.curvature,
                slope_normals: primary.slope_normals,
                shown_slope_normals: shown_slopes,
                base_positions,
                base_normals,
                known,
                patch_samples: samples,
                tiles,
                globals: Some(globals),
                foundation: None,
                rime_material,
                revocation_hidden: false,
            },
            stamp,
        )
    }

    pub(super) fn bank(&self) -> Option<(Entity, Handle<Mesh>)> {
        self.rime_material
            .as_ref()
            .map(|bank| (bank.rock_entity, bank.rock_surface.clone()))
    }
    #[cfg(test)]
    pub(super) fn assert_prepared_bank(
        &self,
        bank: Option<&super::terrain_bank::PreparedBank>,
        meshes: &Assets<Mesh>,
    ) {
        match (bank, &self.rime_material) {
            (Some(bank), Some(original)) => {
                assert_eq!(bank.rock_local, original.rock_local);
                assert_eq!(bank.full_indices, original.full_indices);
                assert_eq!(bank.triangle_zones, original.triangle_zones);
                assert_eq!(bank.rock_vertices, original.rock_vertices);
                assert_eq!(bank.rock_triangles, original.rock_triangles);
                let old = meshes.get(&original.rock_surface).unwrap();
                if let Some(mesh) = &bank.mesh {
                    assert_eq!(
                        super::geometry::mesh_bytes(mesh),
                        super::geometry::mesh_bytes(old)
                    );
                    assert_eq!(bank.active, old.indices().is_some_and(|i| !i.is_empty()));
                } else {
                    assert_eq!(old.count_vertices(), 0);
                    assert!(!bank.active);
                }
            }
            (None, None) => {}
            _ => panic!("prepared bank must match original public bank availability"),
        }
    }

    #[cfg(test)]
    pub(super) fn assert_prepared_inputs(&self, inputs: &super::terrain_prepare::KnownInputs) {
        assert_eq!(inputs.tiles.min, self.tiles.min);
        assert_eq!(inputs.tiles.size, self.tiles.size);
        assert_eq!(inputs.tiles.nx, self.tiles.nx);
        assert_eq!(inputs.tiles.ny, self.tiles.ny);
        assert_eq!(inputs.tiles.cells, self.tiles.cells);
        assert_eq!(inputs.base_positions, self.base_positions);
        assert_eq!(inputs.base_normals, self.base_normals);
        assert_eq!(inputs.shown_slopes, self.shown_slope_normals);
        assert_eq!(inputs.zone_floors, self.zone_floors);
        assert_eq!(inputs.vent_mouths, self.vent_mouths);
        assert_eq!(Some(&inputs.globals), self.globals.as_ref());
        for vertex in 0..self.sources.len() {
            let patches = &inputs.globals.patches;
            assert_eq!(
                inputs.samples.delta(vertex, patches),
                self.patch_samples.delta(vertex, patches)
            );
            assert_eq!(
                inputs.samples.slope(vertex, patches),
                self.patch_samples.slope(vertex, patches)
            );
            assert_eq!(
                inputs.samples.authored(vertex, patches),
                self.patch_samples.authored(vertex, patches)
            );
            assert_eq!(
                inputs.samples.regions(vertex, patches),
                self.patch_samples.regions(vertex, patches)
            );
        }
    }

    fn attributes(&self) -> TerrainAttributes<'_> {
        TerrainAttributes {
            sources: &self.sources,
            profiles: &self.profiles,
            landform_samples: &self.landform_samples,
            curvature: &self.curvature,
            vent_mouths: &self.vent_mouths,
            zone_floors: &self.zone_floors,
            patch_samples: &self.patch_samples,
        }
    }

    pub(super) fn layout(&self) -> &super::geometry::LayoutKey {
        &self.installed_key
    }

    pub(crate) fn surface(&self) -> Handle<Mesh> {
        self.surface.clone()
    }

    /// The shared layered terrain material, for other ground meshes that
    /// carry splat attributes (the glacier shelf).
    pub(crate) fn material(&self) -> Handle<ThermalTerrainMaterial> {
        self.material.clone()
    }
}

/// Only this scene's actual primary drawable can publish height inputs.
#[derive(Component)]
pub(crate) struct PrimaryTerrain {
    pub(super) map: std::sync::Arc<MapData>,
    pub(super) key: super::geometry::LayoutKey,
    /// Written only after successful actual height attribute application.
    pub(super) applied: std::sync::Arc<[Region]>,
    pub(super) foundation: Option<std::sync::Arc<super::station_foundation::Installed>>,
}

#[derive(Resource)]
pub(crate) struct IsoTerrain {
    installed_map: std::sync::Arc<MapData>,
    installed_key: super::geometry::LayoutKey,
    /// Geothermal vent mouths by zone, for the crack heat.
    vent_mouths: Vec<(u32, Vec2)>,
    /// Each geothermal node's id and vent mouth, for the crack slots.
    vent_nodes: Vec<(u64, Vec2)>,
    /// Each zone's ground level, for the warm-ground height limit.
    zone_floors: Vec<(u32, f32)>,
    surface: Handle<Mesh>,
    material: Handle<ThermalTerrainMaterial>,
    sources: Vec<Vec2>,
    profiles: Vec<CorridorProfile>,
    landform_samples: Vec<LandformSample>,
    curvature: Vec<f32>,
    slope_normals: Vec<[f32; 3]>,
    /// `slope_normals` with the Rime field applied when it is visible.
    shown_slope_normals: Vec<[f32; 3]>,
    base_positions: Vec<[f32; 3]>,
    base_normals: Vec<[f32; 3]>,
    known: Vec<(u32, Biome, u8, u8, u8)>,
    patch_samples: landform_patch::VertexSamples,
    tiles: TerrainTiles,
    globals: Option<TerrainGlobals>,
    foundation: Option<std::sync::Arc<super::station_foundation::Installed>>,
    revocation_hidden: bool,
    rime_material: Option<RimeBankMaterial>,
}

struct RimeBankMaterial {
    /// Each terrain vertex's index in the rock mesh, if it has one.
    rock_local: Vec<Option<u32>>,
    full_indices: Vec<u32>,
    triangle_zones: Vec<Option<u32>>,
    rock_vertices: Vec<usize>,
    rock_triangles: Vec<(u32, [u32; 3])>,
    rock_surface: Handle<Mesh>,
    rock_entity: Entity,
}

#[derive(Clone, Copy, Default)]
pub(crate) enum AgentMotion {
    Walk,
    Gather,
    Process,
    Deposit,
    Build,
    Repair,
    Repel,
    Quarantine,
    Message,
    Exhausted,
    #[default]
    Idle,
}

fn is_work(motion: AgentMotion) -> bool {
    matches!(
        motion,
        AgentMotion::Gather
            | AgentMotion::Process
            | AgentMotion::Deposit
            | AgentMotion::Build
            | AgentMotion::Repair
    )
}

fn agent_bob(motion: AgentMotion, phase: f32) -> f32 {
    match motion {
        AgentMotion::Walk => phase.sin().abs() * 0.22,
        motion if is_work(motion) => (phase * 0.54).sin().abs() * 0.10,
        AgentMotion::Repel => 0.10,
        AgentMotion::Exhausted => -0.36,
        _ => (phase * 0.18).sin() * 0.055,
    }
}

/// The actual actor root, shared by the renderer and recorded loaded-mesh
/// controls. Clip motion and the visible installed ground determine its
/// vertical position; horizontal placement is supplied by the body path.
pub(crate) fn scientist_root_position(
    replay: &ReplayRes,
    known: &[Region],
    agent: usize,
    tick: f32,
    render: Vec2,
    ahead: bool,
    motion: AgentMotion,
) -> Vec3 {
    let phase = if matches!(motion, AgentMotion::Walk) {
        super::locomotion::cycle_in(replay, agent, tick, ahead) * std::f32::consts::TAU
    } else {
        tick * 0.24 + agent as f32 * 0.71
    };
    Vec3::new(
        render.x,
        visible_ground_height(render, known, replay) + agent_bob(motion, phase),
        render.y,
    )
}

/// Whether scientist `state` is standing at rest at `tick` (idle or
/// exhausted, no action under way), and if so whether exhausted: the
/// effects breathe a resting suit, since the idle clip barely moves.
pub(crate) fn resting(state: &AgentFrame, tick: u64) -> Option<bool> {
    match agent_motion(state, tick) {
        AgentMotion::Idle => Some(false),
        AgentMotion::Exhausted => Some(true),
        _ => None,
    }
}

fn agent_motion(state: &AgentFrame, tick: u64) -> AgentMotion {
    if state.exhausted {
        return AgentMotion::Exhausted;
    }
    let action = state.display_action(tick);
    // Quarantine and messaging are instant actions. Use the seat's own
    // recorded outcome for a brief gesture when there is no ongoing action.
    let recent_instant = state.last_result.as_deref() == Some("success")
        && state
            .last_tick
            .is_some_and(|at| tick >= at && tick - at < INSTANT_ACTION_TICKS)
        && matches!(action, "" | "noop");
    if recent_instant {
        match state.last.as_deref() {
            Some("quarantine") => return AgentMotion::Quarantine,
            Some("send_message") => return AgentMotion::Message,
            _ => {}
        }
    }
    if action.starts_with("quarantine") {
        return AgentMotion::Quarantine;
    }
    if action.starts_with("send_message") {
        return AgentMotion::Message;
    }
    match super::actors::verb(action) {
        "move" => AgentMotion::Walk,
        "gather" => AgentMotion::Gather,
        "process" => AgentMotion::Process,
        "deposit" => AgentMotion::Deposit,
        "build" => AgentMotion::Build,
        "repair" => AgentMotion::Repair,
        "repel" => AgentMotion::Repel,
        _ => AgentMotion::Idle,
    }
}

pub(crate) fn observed_motion(
    replay: &Replay,
    state: &AgentFrame,
    tick: f32,
    agent: usize,
) -> AgentMotion {
    let mode = agent_motion(state, tick.max(0.0) as u64);
    if matches!(mode, AgentMotion::Walk)
        && super::locomotion::traveling(replay, agent, tick) == Some(false)
    {
        AgentMotion::Idle
    } else {
        mode
    }
}

/// The suit's steady lean for an action, in radians about its left-right and
/// front-back axes.
fn shell_lean(mode: AgentMotion, agent: usize, tick: f32) -> Vec2 {
    let phase = tick * 0.24 + agent as f32 * 0.71;
    let work = (phase * 0.63).sin();
    match mode {
        AgentMotion::Walk => Vec2::new(0.075, 0.0),
        // The kneel bends the back itself. Leaning the whole suit about its
        // feet as well would lift the knee and the foot behind it.
        AgentMotion::Gather => Vec2::ZERO,
        AgentMotion::Process | AgentMotion::Deposit => Vec2::new(0.12 + work * 0.025, 0.0),
        // Over the rail the hands are on.
        AgentMotion::Build => Vec2::new(0.10 + work * 0.018, 0.0),
        AgentMotion::Repair => Vec2::new(0.02 + work * 0.018, 0.0),
        AgentMotion::Repel => Vec2::new(-0.14, 0.0),
        AgentMotion::Quarantine => Vec2::new(0.0, -0.08),
        AgentMotion::Message => Vec2::new(0.0, 0.04),
        AgentMotion::Exhausted => Vec2::new(0.30, 0.0),
        AgentMotion::Idle => Vec2::new(0.0, (phase * 0.18).sin() * 0.018),
    }
}

/// The lean drawn at `tick`: the mean over the last moments since the suit
/// appeared, so it eases from one action to the next and a tick between two
/// actions hardly shows. Reads no later frame.
fn eased_shell_lean(replay: &Replay, agent: usize, tick: f32) -> Quat {
    use crate::fx::bones::{EASE_SECONDS, EASE_STEPS};
    let now = super::presence::shown(replay, agent, tick).map_or(tick, |s| s.tick);
    let first = super::presence::since(replay, agent, now);
    let step = EASE_SECONDS * crate::fx::tick_rate(&replay.episode) / EASE_STEPS as f32;
    let sum: Vec2 = (0..EASE_STEPS)
        .map(|i| {
            let at = (now - i as f32 * step).max(first);
            let mode = replay
                .try_frame(at)
                .and_then(|f| f.agents.get(agent))
                .map_or(AgentMotion::Idle, |state| {
                    observed_motion(replay, state, at, agent)
                });
            shell_lean(mode, agent, at)
        })
        .sum();
    let lean = sum / EASE_STEPS as f32;
    Quat::from_rotation_x(lean.x) * Quat::from_rotation_z(lean.y)
}

/// Whether scientist `agent` stands building at `tick`, as its legs show it.
pub(crate) fn building(replay: &Replay, agent: usize, tick: f32, ahead: bool) -> bool {
    replay
        .try_frame(tick)
        .and_then(|f| f.agents.get(agent))
        .is_some_and(|state| {
            clip_state(replay, state, tick, agent, ahead, None) == ClipState::Build
        })
}

/// The clip state of scientist `agent` in `state` at `tick`: its recorded
/// action, its own recorded cargo, and the speed of its drawn body
/// (`motion_plan::position`, eased over the view's window), so the legs
/// start and stop with the suit rather than with the recorded path.
/// `ahead` is `motion_plan::may_look_ahead` for the view. With `paths` the
/// speed is that of the suit as this view draws it.
fn clip_state(
    replay: &Replay,
    state: &AgentFrame,
    tick: f32,
    agent: usize,
    ahead: bool,
    paths: Option<&super::locomotion::DrawnPaths>,
) -> ClipState {
    let mut motion = agent_motion(state, tick.max(0.0) as u64);
    // The suit gets up from a gather before it travels.
    let rising = super::motion_plan::rising(replay, agent, tick, ahead);
    let span = scientist_clips::SPEED_SPAN * replay.episode.tick_rate.unwrap_or(60.0);
    // Center the speed sample on the visible step in spectator footage.
    // A player can only see speeds observed up to the current tick.
    let tick = if ahead { tick + span * 0.5 } else { tick };
    let speed_at = |tick: f32| match paths {
        Some(paths) => paths.speed(replay, agent, tick, span),
        None => super::locomotion::speed_in(replay, agent, tick, ahead, span),
    };
    let (start, stop) = if paths.is_some() {
        (scientist_clips::STRIDE_SPEED, scientist_clips::STRIDE_STOP)
    } else {
        (scientist_clips::START_SPEED, scientist_clips::STOP_SPEED)
    };
    let speed = speed_at(tick);
    // Legs start as soon as the eased body sets off, and stop while it is
    // still coasting in, so neither end drags planted feet. A runner's come
    // down just before the body halts, or they would hang in the last stride.
    let lost = speed_at(tick - span)
        .zip(speed)
        .map_or(0.0, |(before, now)| before - now);
    let moving = match speed {
        Some(v) if lost > 0.0 => {
            let halts_in = v / lost * scientist_clips::SPEED_SPAN;
            v > stop && halts_in > scientist_clips::STOP_LEAD
        }
        Some(v) => v > start,
        None => super::locomotion::traveling(replay, agent, tick) != Some(false),
    };
    let moving = moving || rising;
    match motion {
        AgentMotion::Idle if rising => motion = AgentMotion::Walk,
        // The drawn suit is still on its way when the recorded one is there.
        AgentMotion::Idle if moving && paths.is_some() => motion = AgentMotion::Walk,
        // A Move command can remain active after arrival.
        AgentMotion::Walk if !moving => motion = AgentMotion::Idle,
        // A gather or deposit is shown for a moment after it resolves, often
        // while the scientist already walks on, and a work action can start
        // before the drawn body arrives. A moving body keeps its gait rather
        // than kneeling or working on the move.
        AgentMotion::Gather
        | AgentMotion::Deposit
        | AgentMotion::Process
        | AgentMotion::Build
        | AgentMotion::Repair
            if moving && speed.is_some() =>
        {
            motion = AgentMotion::Walk
        }
        _ => {}
    }
    let speed = if matches!(motion, AgentMotion::Walk) {
        speed.unwrap_or(0.0)
    } else {
        0.0
    };
    let speed = if paths.is_some() && speed < scientist_clips::JOG_SPEED {
        speed.min(scientist_clips::RUN_SPEED)
    } else {
        speed
    };
    ClipState::from_motion(motion, !state.carrying.is_empty(), speed)
}

/// The recent clip states of `agent`, newest first: the current one at
/// `tick`, then one every `scientist_clips::GRID` seconds on a grid fixed to
/// the replay clock, back through the blend's lookback and one step past
/// it. A fixed grid rather than the recorded frames means a state that
/// changes between two sparse frames still begins at one fixed time, so the
/// blend neither jumps when the change is first seen nor moves when the next
/// frame arrives.
#[cfg(test)]
fn recent_states(replay: &Replay, tick: f32, agent: usize, ahead: bool) -> Vec<(f32, ClipState)> {
    recent_states_with(replay, tick, agent, ahead, None)
}

/// `recent_states`, taking the grid times' states from `memo` where it has
/// them. The current state is always worked out.
fn recent_states_with(
    replay: &Replay,
    tick: f32,
    agent: usize,
    ahead: bool,
    memo: Option<&mut ClipMemo>,
) -> Vec<(f32, ClipState)> {
    let rate = replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
    let span = scientist_clips::LOOKBACK * rate;
    let step = (scientist_clips::GRID * rate).max(1.0);
    let first = replay
        .frames
        .first()
        .map_or(f32::INFINITY, |f| f.tick as f32);
    let (mut memo, paths) = match memo {
        Some(ClipMemo { states, paths, .. }) => (Some(states), paths.as_ref()),
        None => (None, None),
    };
    let state_at = |at: f32| {
        let i = replay.frames.partition_point(|f| f.tick as f32 <= at);
        let frame = replay.frames.get(i.checked_sub(1)?)?;
        let state = frame.agents.get(agent)?;
        Some(clip_state(replay, state, at, agent, ahead, paths))
    };
    let mut states = Vec::new();
    let Some(now) = state_at(tick) else {
        return states;
    };
    states.push((tick, now));
    let mut at = (tick / step).floor() * step;
    if at >= tick {
        at -= step;
    }
    while at >= first && tick - at <= span + step {
        let state = match memo.as_deref_mut() {
            Some(states) => *states
                .entry((agent, at.to_bits()))
                .or_insert_with(|| state_at(at)),
            None => state_at(at),
        };
        let Some(state) = state else {
            break;
        };
        states.push((at, state));
        at -= step;
    }
    states
}

/// The clip states at `recent_states`' grid times, kept across frames: a
/// time's state is a function of the frames round it, and every frame asks
/// again for the lookback's 150 or so, each one easing the body path over a
/// window. When frames arrive, the states that could read a changed or new
/// frame (from the third last frame seen, less the window ahead) are
/// dropped; a replaced or rewound model, or another window, empties it.
/// Only a cache: every state is the computation's.
#[derive(Default, Clone)]
pub struct ClipMemo {
    model: (u64, u64, Option<u64>, bool),
    revision: u64,
    seen: usize,
    states: HashMap<(usize, u32), Option<ClipState>>,
    /// The way the suits are drawn in the view the states are for.
    paths: Option<super::locomotion::DrawnPaths>,
    view: (u64, u64),
}

impl ClipMemo {
    /// Follow the suits as the view `fog` draws them.
    pub(crate) fn sync_drawn(&mut self, replay: &Replay, fog: &FogView) {
        let view = (
            super::avoidance::fog_key(fog),
            super::station_layout::revision(replay),
        );
        if self.view != view || self.paths.is_none() {
            self.view = view;
            self.states.clear();
        }
        self.paths.get_or_insert_default().sync(replay, fog);
        let ahead = super::motion_plan::may_look_ahead(fog);
        if replay.revision != self.revision {
            let stable = super::locomotion::stable_tick(replay, self.seen, ahead);
            self.states
                .retain(|(_, at), _| f32::from_bits(*at) < stable);
        }
        self.sync(replay, ahead);
    }

    /// The fraction of its gait cycle that the suit is drawn at.
    pub(crate) fn cycle(&self, replay: &Replay, agent: usize, tick: f32) -> f32 {
        self.paths
            .as_ref()
            .map_or(0.0, |paths| paths.cycle(replay, agent, tick))
    }

    fn sync(&mut self, replay: &Replay, ahead: bool) {
        let model = (
            replay.generation,
            replay.rewinds,
            replay.frames.first().map(|f| f.tick),
            ahead,
        );
        if model != self.model || replay.frames.len() < self.seen {
            self.model = model;
            self.states.clear();
        } else if replay.revision != self.revision {
            match self.seen.checked_sub(3).and_then(|i| replay.frames.get(i)) {
                Some(frame) => {
                    let (_, forward) = super::motion_plan::window_ticks(replay, ahead);
                    let lead = if ahead {
                        scientist_clips::SPEED_SPAN * replay.episode.tick_rate.unwrap_or(60.) * 0.5
                    } else {
                        0.
                    };
                    let stable = frame.tick as f32 - forward - lead;
                    self.states
                        .retain(|(_, at), _| f32::from_bits(*at) < stable);
                }
                None => self.states.clear(),
            }
        }
        // A long replay seeks through more grid times than it needs again.
        if self.states.len() > 1 << 18 {
            self.states.clear();
        }
        self.revision = replay.revision;
        self.seen = replay.frames.len();
    }
}

/// The blend of clips `agent`'s suit plays at `tick`.
pub(crate) fn rig_layers(
    replay: &Replay,
    tick: f32,
    agent: usize,
    ahead: bool,
    memo: &mut ClipMemo,
) -> Vec<scientist_clips::Layer> {
    let rate = replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
    let states = recent_states_with(replay, tick, agent, ahead, Some(memo));
    scientist_clips::blend(&states, tick, rate)
}

/// Sample rig clips from replay time, so pause, seek, and a second capture of
/// the same tick all produce the same pose. The model never advances a pose
/// from wall-clock time. Which clips play, and their blend, come from the
/// recent recorded states (`scientist_clips::blend`).
#[allow(clippy::type_complexity, clippy::too_many_arguments)]
pub fn update_rig_animations(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    shells: Query<(Entity, &IsoAgentPart, &RigAnimation)>,
    children: Query<&Children>,
    mut players: Query<(Entity, &mut AnimationPlayer, Option<&AnimationGraphHandle>)>,
    clips: Res<Assets<AnimationClip>>,
    mut memo: Local<ClipMemo>,
) {
    let rate = replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
    let ahead = super::motion_plan::may_look_ahead(&fog);
    memo.sync_drawn(&replay, &fog);
    for (shell, part, rig) in &shells {
        let tick = super::presence::shown(&replay, part.agent, pb.tick).map_or(pb.tick, |s| s.tick);
        let seconds = tick / rate;
        let layers = rig_layers(&replay, tick, part.agent, ahead, &mut memo);
        let assigned = scientist_clips::assign_nodes(&layers);
        for entity in children.iter_descendants(shell) {
            let Ok((player_entity, mut player, graph)) = players.get_mut(entity) else {
                continue;
            };
            if graph.is_none() {
                commands
                    .entity(player_entity)
                    .insert(AnimationGraphHandle(rig.graph.clone()));
            }
            for (index, node) in rig.nodes.iter().enumerate() {
                let Some(&(_, layer)) = assigned.iter().find(|(n, _)| *n == index) else {
                    player.stop(*node);
                    continue;
                };
                let Some(asset) = clips.get(&rig.clips[layer.clip.index()]) else {
                    continue;
                };
                let time = scientist_clips::sample_time(
                    layer.phase,
                    asset.duration(),
                    seconds,
                    part.agent,
                    |_| memo.cycle(&replay, part.agent, tick),
                );
                if !player.is_playing_animation(*node) {
                    player.play(*node).repeat().set_speed(0.0);
                }
                if let Some(active) = player.animation_mut(*node) {
                    active.set_seek_time(time).set_weight(layer.weight);
                }
            }
        }
    }
}

/// Sample the authored predator gait from the recorded playhead. A focused
/// seat only uses a displacement when this animal was visible in both source
/// frames, so its pose cannot reveal motion along a hidden earlier path.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn update_fauna_rig_animations(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    focus: Res<Focus>,
    layers: Res<Layers>,
    fog: Res<FogView>,
    rigs: Query<(
        Entity,
        &IsoFaunaModel,
        &FaunaRigAnimation,
        Option<&FaunaPoseReady>,
    )>,
    children: Query<&Children>,
    mut players: Query<(Entity, &mut AnimationPlayer, Option<&AnimationGraphHandle>)>,
    clips: Res<Assets<AnimationClip>>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let sample = replay.sample(pb.tick);
    let previous = sample
        .a
        .checked_sub(1)
        .and_then(|index| replay.frames.get(index));
    let previous_fog = previous
        .filter(|_| fog.on && fog.focus.is_some())
        .map(|old| fog_view_at(&replay, old.tick as f32, *focus, &layers));
    let seconds = pb.tick / replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
    for (shell, model, rig, ready) in &rigs {
        let Some(animal) = frame.fauna.get(model.slot).filter(|f| f.kind == model.kind) else {
            continue;
        };
        if fog.fauna_hidden(animal.id) {
            continue;
        }
        let displacement = previous
            .and_then(|old| {
                old.fauna
                    .iter()
                    .find(|f| f.id == animal.id)
                    .map(|f| (old, f))
            })
            .filter(|(_, old)| {
                !previous_fog
                    .as_ref()
                    .is_some_and(|view| view.fauna_hidden(old.id))
            })
            .map(|(old_frame, old)| {
                let ticks = frame.tick.saturating_sub(old_frame.tick).max(1) as f32;
                Vec2::new(animal.x - old.x, animal.y - old.y).length() / ticks
            })
            .unwrap_or(0.0);
        let movement_floor = if rig.stride.is_some() || rig.feed_clip {
            0.001
        } else {
            0.015
        };
        let clip_index = if (!rig.feed_clip && animal.state == "attacking")
            || (rig.feed_clip
                && matches!(animal.state.as_str(), "feeding" | "foraging")
                && displacement <= movement_floor)
        {
            2 // A recorded strike or stationary feeding pose.
        } else if displacement > movement_floor {
            1 // Walk
        } else {
            0 // Idle, including the first visible frame
        };
        if clips.get(&rig.clips[clip_index]).is_none() {
            continue;
        }
        let blend = if (rig.stride.is_some() || rig.feed_clip) && (!fog.on || seat_frames.is_some())
        {
            super::places::gait(&replay, animal.id, pb.tick)
        } else {
            None
        };
        let weights = blend
            .unwrap_or_else(|| std::array::from_fn(|i| if i == clip_index { 1.0 } else { 0.0 }));
        let weights = if rig.feed_clip {
            limit_feeding(weights, model.feed_limit)
        } else {
            weights
        };
        // The warning takes over from the idle early, then only its pose moves.
        let build = if rig.threat.is_some() && seat_frames.is_some() {
            super::threat::build(&replay, animal.id, pb.tick)
        } else {
            0.0
        };
        // A charge takes over from it as soon as the animal moves.
        let warning = (build / 0.12).clamp(0.0, 1.0) * (1.0 - weights[1]);
        let weights = weights.map(|w| w * (1.0 - warning));
        let mut posed = false;
        for entity in children.iter_descendants(shell) {
            let Ok((player_entity, mut player, graph)) = players.get_mut(entity) else {
                continue;
            };
            if graph.is_none() {
                commands
                    .entity(player_entity)
                    .insert(AnimationGraphHandle(rig.graph.clone()));
            }
            if let Some((node, clip)) = &rig.threat {
                if warning <= 0.0 {
                    player.stop(*node);
                } else if let Some(clip) = clips.get(clip) {
                    if !player.is_playing_animation(*node) {
                        player.play(*node).repeat().set_speed(0.0);
                    }
                    if let Some(active) = player.animation_mut(*node) {
                        let pose = super::threat::pose(build, seconds);
                        active
                            .set_weight(warning)
                            .set_seek_time(pose * clip.duration());
                        posed = true;
                    }
                }
            }
            for (index, weight) in weights.iter().enumerate() {
                let node = rig.nodes[index];
                if *weight <= 0.0 {
                    player.stop(node);
                    continue;
                }
                let Some(clip) = clips.get(&rig.clips[index]) else {
                    continue;
                };
                let phase = if index == 1
                    && let Some(stride) = rig.stride
                    && (!fog.on || seat_frames.is_some())
                {
                    let stride = stride * model.pack_scale * fauna_scale(&animal.kind);
                    let cycle = super::places::cycle(&replay, animal.id, pb.tick, stride);
                    cycle * clip.duration()
                } else {
                    (seconds * 0.8 + animal.id as f32 * 0.07).rem_euclid(clip.duration().max(0.01))
                };
                if !player.is_playing_animation(node) {
                    player.play(node).repeat().set_speed(0.0);
                }
                if let Some(active) = player.animation_mut(node) {
                    active.set_weight(*weight).set_seek_time(phase);
                    posed = true;
                }
            }
        }
        if posed && ready.is_none() {
            commands.entity(shell).insert(FaunaPoseReady);
        }
    }
}

/// The visible flight lasts just under three seconds at 60 ticks per
/// second. The game has already lifted the zone restriction. Only the
/// absence and the observed signal authorize this animation.
pub(crate) const EXIT_BODY_TICKS: f32 = 174.0;
const EXIT_BODY_RISE: f32 = 213.0;

/// Between one and two dome heights. Leave room below a loaded wing for
/// the station's taller stacks as the animal rolls into a turn.
pub(crate) const LEVIATHAN_HOVER: f32 = 57.0;
pub(crate) const LEVIATHAN_SIZE: f32 = 1.5;
pub(crate) const LEVIATHAN_UNDERSIDE: f32 = 12.0 * LEVIATHAN_SIZE;
pub(crate) const LEVIATHAN_MODEL_SCALE: f32 = 0.49 * LEVIATHAN_SIZE;

/// All parts of the flight use one clock, including while the borrowed
/// model slot changes. The first stroke out of the hold is a little faster.
fn wing_cycles(id: u32, tick: f32, age: f32) -> f32 {
    let stroke = (age / 0.60).clamp(0.0, 1.0);
    tick / 107.0 + (id % 17) as f32 * 0.23 + 0.43 * stroke * stroke * (3.0 - 2.0 * stroke)
}

#[derive(Clone, Copy, Debug, PartialEq)]
struct Flight {
    displacement: Vec2,
    altitude: f32,
    yaw: f32,
    pitch: f32,
    roll: f32,
}

impl Flight {
    /// The open-air path is a banked cubic, in the animal's local frame
    /// (+Z forward). Its derivative gives both heading and slope. Use only
    /// the visible animal and playhead, never an unseen destination.
    fn at(id: u32, tick: f32, age: f32) -> Self {
        let a = age.clamp(0.0, 1.0);
        let q = a * a * (2.0 - a);
        let v = 1.0 - q;
        let side = if id.is_multiple_of(2) { 1.0 } else { -1.0 };
        let p1 = Vec2::new(0.0, 75.0);
        let p2 = Vec2::new(side * 222.0, 132.0);
        let p3 = Vec2::new(side * 452.0, -236.0);
        let path = q * (3.0 * v * v * p1 + 3.0 * v * q * p2 + q * q * p3);
        let tangent = 3.0 * (v * v * p1 + 2.0 * q * v * (p2 - p1) + q * q * (p3 - p2));
        let rise = EXIT_BODY_RISE * q * (0.54 + 0.46 * q);
        let slope = (EXIT_BODY_RISE * (0.54 + 0.92 * q)).atan2(tangent.length());
        let trim = (a / 0.24).clamp(0.0, 1.0);
        let trim = trim * trim * (3.0 - 2.0 * trim);
        let bank = (std::f32::consts::PI * a).sin().powi(2);
        let phase = wing_cycles(id, tick, a) * std::f32::consts::TAU;
        let tide = tick * 0.024 + (id % 13) as f32 * 1.47;
        let start = 0.28 * ((id % 97) as f32 * 2.399_963).sin();
        let yaw = start + tangent.x.atan2(tangent.y) + 0.13 * tide.sin() * (1.0 - trim);
        let displacement = Vec2::from_angle(-start).rotate(path);
        Self {
            displacement,
            altitude: LEVIATHAN_HOVER + rise + 1.32 * tide.cos() - 0.82 * (phase - 0.5).cos(),
            yaw,
            pitch: 0.045 * (phase - 0.35).sin() + 0.056 * tide.sin() - trim * slope,
            roll: 0.056 * (phase * 0.5).cos() - side * 0.54 * bank,
        }
    }
}

/// How far each wing bone turns out about its own Z axis after the clip is
/// sampled, in degrees (negative spreads outward). The authored pose curls
/// the near wing down across the dome's face, which read as the body
/// resting on the roof; spread, both wings ride level with the body.
const LEVIATHAN_WING_SPREAD_DEG: f32 = -65.0;

/// Remembers the rotation `lift_leviathan_wings` last wrote to a wing bone,
/// so a frame where the animation did not rewrite it is not lifted twice.
#[derive(Component)]
pub(crate) struct WingLift(Quat);

/// Spread the leviathan's wings after its clip is sampled, so the curled
/// wing tips ride level with the body instead of hanging toward the roof
/// beneath it. A fixed offset on the sampled pose: a pure function of
/// replay time like the clip itself.
#[allow(clippy::type_complexity)]
pub fn lift_leviathan_wings(
    mut commands: Commands,
    models: Query<(Entity, &IsoFaunaModel)>,
    children: Query<&Children>,
    mut bones: Query<(&Name, &mut Transform, Option<&mut WingLift>)>,
) {
    let angle = LEVIATHAN_WING_SPREAD_DEG.to_radians();
    for (root, model) in &models {
        if model.kind != "leviathan" {
            continue;
        }
        for entity in children.iter_descendants(root) {
            let Ok((name, mut t, written)) = bones.get_mut(entity) else {
                continue;
            };
            let side = match name.as_str() {
                "Wing_L" => 1.0,
                "Wing_R" => -1.0,
                _ => continue,
            };
            if written.as_ref().is_some_and(|w| w.0 == t.rotation) {
                continue;
            }
            t.rotation *= Quat::from_rotation_z(side * angle);
            match written {
                Some(mut w) => w.0 = t.rotation,
                None => {
                    commands.entity(entity).insert(WingLift(t.rotation));
                }
            }
        }
    }
}

/// A repelled leviathan still drawn after the last frame that carries it.
pub(crate) struct ExitGhost {
    /// The fauna slot it borrows: one past the frame's own fauna.
    pub slot: usize,
    /// Its last recorded state.
    pub fauna: FaunaFrame,
    /// 0 on the exit tick, rising toward 1.
    pub age: f32,
}

/// The repelled leviathans leaving at `tick`, each in a free slot below
/// `slots`. A pure function of replay time, so captures stay deterministic.
/// A focused spectator sees no exits. A restricted human recording needs
/// an explicit observed repel ID and the last seen zone still in view.
pub(crate) fn exit_ghosts(
    history: &super::beasts::FaunaHistory,
    replay: &Replay,
    fog: &FogView,
    tick: f32,
    slots: usize,
    restricted_seat: bool,
) -> Vec<ExitGhost> {
    if fog.on && fog.focus.is_some() && !restricted_seat {
        return Vec::new();
    }
    let Some(frame) = replay.try_frame(tick) else {
        return Vec::new();
    };
    let mut next = frame.fauna.len();
    let mut out = Vec::new();
    for exit in history.exits.iter().filter(|e| e.repelled) {
        let age = tick - exit.tick as f32;
        if !(0.0..EXIT_BODY_TICKS).contains(&age) || next >= slots {
            continue;
        }
        let Some(last) = replay
            .try_frame(exit.tick as f32 - 1.0)
            .and_then(|f| f.fauna.iter().find(|l| l.id == exit.id))
        else {
            continue;
        };
        if fog.fauna_hidden(last.id) {
            continue;
        }
        if restricted_seat {
            let Some(previous) = replay.try_frame(exit.tick as f32 - 1.0) else {
                continue;
            };
            let witnessed = replay.try_frame(exit.tick as f32).is_some_and(|departure| {
                departure.events.iter().any(|event| {
                    event.fauna.as_ref().and_then(|data| data.fauna_id) == Some(last.id)
                        && super::beasts::repel_matches(event, last, previous.tick, departure.tick)
                })
            });
            let zone_visible = !fog.on
                || last
                    .zone
                    .is_some_and(|zone| fog.zones.get(&zone) == Some(&FogState::InView));
            if !witnessed || !zone_visible {
                continue;
            }
        }
        out.push(ExitGhost {
            slot: next,
            fauna: last.clone(),
            age: age / EXIT_BODY_TICKS,
        });
        next += 1;
    }
    out
}

/// Sample the Leviathan's authored hover pose at the recorded playhead.
/// Only a creature visible in the current seat frame can drive this rig.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn update_leviathan_rig_animations(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    rigs: Query<(Entity, &IsoFaunaModel, &LeviathanRigAnimation)>,
    children: Query<&Children>,
    mut players: Query<(Entity, &mut AnimationPlayer, Option<&AnimationGraphHandle>)>,
    clips: Res<Assets<AnimationClip>>,
    history: Res<super::beasts::FaunaHistory>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let ghosts = exit_ghosts(
        &history,
        &replay,
        &fog,
        pb.tick,
        FAUNA_POOL,
        seat_frames.is_some(),
    );
    for (shell, model, rig) in &rigs {
        let Some(animal) = frame
            .fauna
            .get(model.slot)
            .or_else(|| {
                ghosts
                    .iter()
                    .find(|g| g.slot == model.slot)
                    .map(|g| &g.fauna)
            })
            .filter(|f| f.kind == "leviathan")
        else {
            continue;
        };
        if fog.fauna_hidden(animal.id) {
            continue;
        }
        let Some(clip) = clips.get(&rig.clip) else {
            continue;
        };
        let age = ghosts
            .iter()
            .find(|g| g.slot == model.slot)
            .map_or(0.0, |g| g.age);
        let phase = wing_cycles(animal.id, pb.tick, age).rem_euclid(1.0) * clip.duration();
        for entity in children.iter_descendants(shell) {
            let Ok((player_entity, mut player, graph)) = players.get_mut(entity) else {
                continue;
            };
            if graph.is_none() {
                commands
                    .entity(player_entity)
                    .insert(AnimationGraphHandle(rig.graph.clone()));
            }
            if !player.is_playing_animation(rig.node) {
                player.stop_all();
                player.play(rig.node).repeat().set_speed(0.0);
            }
            if let Some(active) = player.animation_mut(rig.node) {
                active.set_seek_time(phase);
            }
        }
    }
}

pub(super) type TerrainKnownKey = Vec<(u32, Biome, u8, u8, u8)>;

/// The current public fog and observed terrain fields. Geometry preparation
/// and the installed surface use the same quantized attributes.
pub(super) struct TerrainView {
    pub(super) regions: Vec<Region>,
    pub(super) key: TerrainKnownKey,
    pub(super) fields: Vec<TerrainField>,
}
pub(super) fn terrain_view(
    replay: &ReplayRes,
    pb: &Playback,
    fog: &FogView,
    seat_frames: Option<&crate::seat::SeatFrames>,
) -> TerrainView {
    let known_regions: Vec<_> = regions::regions(replay)
        .into_iter()
        .filter(|r| regions::region_known(fog, r.zone))
        .collect();
    let frame = replay.try_frame(pb.tick);
    let mut fields = Vec::new();
    let mut known_key = Vec::with_capacity(known_regions.len());
    for region in &known_regions {
        let visible = !fog.on || fog.zones.get(&region.zone) == Some(&FogState::InView);
        let state = frame
            .filter(|_| visible)
            .and_then(|f| f.zones.as_ref())
            .and_then(|zones| zones.iter().find(|z| z.id == region.zone));
        let (kind, thaw_step) = state.map_or((0, 0), |zone| {
            let kind = match zone.terrain.as_str() {
                "thawing" => 1,
                "thawed" => 2,
                "flooded" => 3,
                "overgrown" => 4,
                _ => 0,
            };
            let thaw_step = if kind == 1 {
                (zone.thaw.clamp(0.0, 1.0) * 10.0).floor() as u8
            } else {
                0
            };
            (kind, thaw_step)
        });
        // The seat's own observation in a seat, the stream's value in a
        // replay, and nothing for a zone out of this view's sight.
        let pollution_step = if visible {
            let level = crate::worldstate::View::new(replay, seat_frames, fog)
                .pollution(region.zone, pb.tick);
            (level * 10.0).floor() as u8
        } else {
            0
        };
        known_key.push((region.zone, region.biome, kind, thaw_step, pollution_step));
        if kind != 0 || pollution_step != 0 {
            fields.push(TerrainField {
                region: region.clone(),
                state: kind,
                thaw_step,
                pollution_step,
            });
        }
    }
    TerrainView {
        regions: known_regions,
        key: known_key,
        fields,
    }
}

fn cargo_visibility(count: usize, slot: usize, preparing: bool, seat: bool) -> Visibility {
    if count > slot || (preparing && !seat) {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    }
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn update_world(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    focus: Res<Focus>,
    fog: Res<FogView>,
    routes: Res<IsoRouteMaterials>,
    mut terrain: ResMut<IsoTerrain>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut thermal_materials: ResMut<Assets<ThermalTerrainMaterial>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut regions: Query<
        (
            &IsoRegion,
            Option<&PublicRegionScenery>,
            Option<&super::surface_layers::StagedLayer>,
            &mut Visibility,
        ),
        (Without<IsoAgent>, Without<IsoFauna>),
    >,
    mut agents: Query<
        (
            &IsoAgent,
            &mut Transform,
            &mut Visibility,
            &mut super::presence::Solid,
        ),
        (Without<IsoRegion>, Without<IsoFauna>, Without<IsoAgentPart>),
    >,
    mut agent_parts: Query<
        (&IsoAgentPart, &mut Transform, &mut Visibility),
        (
            Without<IsoAgent>,
            Without<IsoRegion>,
            Without<IsoFauna>,
            Without<IsoFaunaModel>,
        ),
    >,
    mut fauna: Query<
        (
            &IsoFauna,
            &mut Transform,
            &mut Visibility,
            &mut super::presence::Solid,
        ),
        (
            Without<IsoRegion>,
            Without<IsoAgent>,
            Without<IsoFaunaModel>,
        ),
    >,
    mut fauna_models: Query<
        (
            &mut IsoFaunaModel,
            &mut Transform,
            &mut Visibility,
            Option<&FaunaRigAnimation>,
            Option<&AuthoredFaunaRig>,
            Option<&FaunaPoseReady>,
        ),
        (Without<IsoRegion>, Without<IsoAgent>, Without<IsoFauna>),
    >,
    histories: (
        Res<super::beasts::FaunaHistory>,
        Option<Res<crate::seat::SeatFrames>>,
        Res<super::fauna_footprint::Footprints>,
        Option<Res<crate::fx::station::StationAnchors>>,
        Query<(Entity, &mut Mesh3d, &mut PrimaryTerrain)>,
        Option<Res<super::surface_prepare::SurfacePreparation>>,
        Option<Res<super::surface_layers::Construction>>,
        Option<Res<crate::stats::FrameStats>>,
    ),
) {
    let (history, seat_frames, footprints, anchors, mut primary, preparation, construction, stats) =
        histories;
    let prepare_cargo = stats
        .as_ref()
        .is_some_and(|stats| stats.prepares_drawables());
    let TerrainView {
        regions: known_regions,
        key: known_key,
        fields,
    } = terrain_view(&replay, &pb, &fog, seat_frames.as_deref());
    let frame = replay.try_frame(pb.tick);
    let surface_map = terrain.installed_map.clone();
    let previous_surface = terrain.surface.clone();
    let mut height_applied = false;
    // Vent cracks follow the geothermal site: only a mouth whose node is in
    // current view cracks and glows, so no crack shows where no site does.
    let mouths = site_mouths(
        terrain
            .vent_nodes
            .iter()
            .filter(|(id, _)| {
                !fog.on
                    || fog
                        .node(*id)
                        .is_some_and(|known| known.state == FogState::InView)
            })
            .map(|&(_, at)| at),
    );
    if thermal_materials
        .get(&terrain.material)
        .is_some_and(|material| material.extension.uniform.site.vent_mouths != mouths)
        && let Some(mut material) = thermal_materials.get_mut(&terrain.material)
    {
        material.extension.uniform.site.vent_mouths = mouths;
    }
    let mut globals = terrain_globals(&known_regions, &surface_map);
    globals.station = super::station_layout::inputs(&replay)
        .filter(|layout| globals.camp == Some(layout.zone))
        .map(|layout| layout.footprints.clone());
    let loaded_layout = super::station_layout::inputs(&replay)
        .filter(|layout| globals.camp == Some(layout.zone) && layout.matches_map(&surface_map));
    globals.foundation = loaded_layout
        .as_ref()
        .and_then(|layout| layout.foundation.clone());
    let support_requested = globals.foundation.is_some();
    if terrain.known != known_key || terrain.globals.as_ref() != Some(&globals) {
        // Zones whose entry was added, removed or changed. While the
        // view-wide knowledge holds, only the ground near them changes.
        let changed: Vec<Region> = {
            let old: std::collections::HashMap<u32, _> = terrain
                .known
                .iter()
                .map(|entry| (entry.0, *entry))
                .collect();
            let new: std::collections::HashMap<u32, _> =
                known_key.iter().map(|entry| (entry.0, *entry)).collect();
            regions::regions(&replay)
                .into_iter()
                .filter(|region| old.get(&region.zone) != new.get(&region.zone))
                .collect()
        };
        let zones_changed = terrain.known.len() != known_key.len()
            || terrain
                .known
                .iter()
                .zip(&known_key)
                .any(|(old, new)| old.0 != new.0);
        if terrain.globals.as_ref() == Some(&globals)
            && patch_terrain_near(
                &terrain,
                &changed,
                &known_regions,
                &fields,
                &surface_map,
                &globals,
                &mut meshes,
            )
        {
            if zones_changed && let Some(bank) = &terrain.rime_material {
                split_rime_bank(
                    bank,
                    &terrain.surface,
                    &known_regions,
                    globals.field,
                    &mut meshes,
                    &mut commands,
                );
            }
            terrain.known = known_key.clone();
            height_applied = true;
            if verify_terrain() {
                report_terrain_drift(&terrain, &known_regions, &fields, &surface_map, &meshes);
            }
        }
    }
    if terrain.known != known_key || terrain.globals.as_ref() != Some(&globals) {
        let field_visible = globals.field;
        if let Some(mut material) = thermal_materials.get_mut(&terrain.material) {
            material.extension.uniform.site.field_enabled.x = if field_visible { 1.0 } else { 0.0 };
        }
        // Baked landform patches the seat may see move the ground. The
        // normal adds the patch slope at the patch's own scale.
        let terrain = &mut *terrain;
        terrain
            .patch_samples
            .ensure(&globals.patches, &terrain.sources);
        let samples = &terrain.patch_samples;
        let patches = &globals.patches;
        let mut positions: Vec<[f32; 3]> = terrain
            .base_positions
            .iter()
            .enumerate()
            .map(|(vertex, &base)| [base[0], base[1] + samples.delta(vertex, patches), base[2]])
            .collect();
        let with_patches = |normals: &[[f32; 3]]| -> Vec<[f32; 3]> {
            normals
                .iter()
                .enumerate()
                .map(|(vertex, &base)| patch_normal(samples, patches, vertex, base))
                .collect()
        };
        let mut normals = with_patches(&terrain.base_normals);
        let shown_slope_normals = with_patches(&terrain.slope_normals);
        // Workers and the original constructor retain a neutral immutable
        // basis. Apply loaded support only to the currently installed primary
        // topology; replacements repeat this before this frame's extraction.
        let foundation = globals.foundation.as_ref().and_then(|foundation| {
            let mesh = meshes.get(&terrain.surface)?;
            let reach = match foundation.reach(mesh) {
                Ok(reach) => reach,
                Err(reason) => { warn!("Station foundation refused: {reason}"); return None; }
            };
            // Legacy shelves are independently clipped drawables. This first
            // primary-only path refuses them, including possible overlap.
            let bank_overlap = terrain.rime_material.as_ref().is_some_and(|bank| {
                meshes.get(&bank.rock_surface).is_none_or(|rock| {
                    match rock.triangles() {
                        Ok(triangles) => triangles.into_iter().any(|t| foundation.overlaps(t.vertices, reach + 12.0)),
                        Err(_) => true,
                    }
                })
            });
            if super::iso_surface::legacy_shelf(&surface_map) || bank_overlap {
                warn!("Station foundation refused: independently drawn shelf or bank overlaps local support");
                return None;
            }
            let graded: Vec<_> = positions.iter().zip(&normals).map(|(p,n)| {
                foundation.grade(Vec3::from_array(*p), Vec3::from_array(*n), reach)
            }).collect();
            let mut proposed = mesh.clone();
            proposed.insert_attribute(Mesh::ATTRIBUTE_POSITION, graded.iter().map(|(p,_)| p.to_array()).collect::<Vec<_>>());
            let installed = match super::station_foundation::Installed::from_mesh(foundation.clone(), reach, &proposed) {
                Ok(installed) => installed,
                Err(reason) => { warn!("Station foundation refused: {reason}"); return None; }
            };
            positions = graded.iter().map(|(p,_)| p.to_array()).collect();
            normals = graded.iter().map(|(_,n)| n.to_array()).collect();
            Some(std::sync::Arc::new(installed))
        });
        let all: Vec<usize> = (0..terrain.sources.len()).collect();
        let (colors, splat_a, splat_b) = vertex_attributes(
            terrain.attributes(),
            &all,
            &positions,
            &shown_slope_normals,
            &known_regions,
            &fields,
            &surface_map,
            &globals,
        );
        if let Some(bank) = &terrain.rime_material {
            if let Some(mut rock_mesh) = meshes.get_mut(&bank.rock_surface) {
                for (attribute, values) in [
                    (Mesh::ATTRIBUTE_COLOR, &colors),
                    (ATTRIBUTE_SPLAT_A, &splat_a),
                    (ATTRIBUTE_SPLAT_B, &splat_b),
                ] {
                    rock_mesh.insert_attribute(
                        attribute,
                        bank.rock_vertices
                            .iter()
                            .map(|&index| values[index])
                            .collect::<Vec<_>>(),
                    );
                }
            }
            split_rime_bank(
                bank,
                &terrain.surface,
                &known_regions,
                field_visible,
                &mut meshes,
                &mut commands,
            );
        }
        // Private height content receives a new immutable mesh identity on
        // activation, change and revocation. A renderer cannot mistake old
        // uploaded grade data for this frame's restored neutral positions.
        let replace_support = terrain.foundation.is_some() || foundation.is_some();
        let replacement = replace_support
            .then(|| meshes.get(&terrain.surface).cloned())
            .flatten();
        let mut replacement = replacement;
        {
            let mut current = if replace_support {
                None
            } else {
                meshes.get_mut(&terrain.surface)
            };
            let mesh = replacement.as_mut().or(current.as_deref_mut());
            if let Some(mesh) = mesh {
                mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
                mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
                mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
                mesh.insert_attribute(ATTRIBUTE_SPLAT_A, splat_a);
                mesh.insert_attribute(ATTRIBUTE_SPLAT_B, splat_b);
                terrain.shown_slope_normals = shown_slope_normals;
                terrain.globals = Some(globals);
                terrain.known = known_key.clone();
                terrain.foundation = foundation;
                height_applied = true;
            }
        }
        if height_applied && let Some(mesh) = replacement {
            terrain.surface = meshes.add(mesh);
        }
    }
    // Validate the actual drawable even when a fog change could not patch
    // a missing mesh. Pending applied inputs cannot retain a removed asset.
    if let Ok((entity, mut mesh, mut source)) = primary.single_mut() {
        if height_applied && mesh.0 == previous_surface && source.key == terrain.installed_key {
            mesh.0 = terrain.surface.clone();
            source.applied = std::sync::Arc::from(known_regions.as_slice());
            source.foundation = terrain.foundation.clone();
            if terrain.revocation_hidden {
                commands.entity(entity).insert(Visibility::Inherited);
                terrain.revocation_hidden = false;
            }
        }
        let revoke_failed = !support_requested && source.foundation.is_some();
        if revoke_failed {
            commands.entity(entity).insert(Visibility::Hidden);
            terrain.revocation_hidden = true;
        }
        super::installed_terrain::publish(
            &replay,
            &terrain.surface,
            (!revoke_failed).then_some((&*mesh, &source)),
            &meshes,
            terrain.installed_key.clone(),
            &known_regions,
        );
    } else {
        super::installed_terrain::publish(
            &replay,
            &terrain.surface,
            None,
            &meshes,
            terrain.installed_key.clone(),
            &known_regions,
        );
    }
    // Refused optional support cannot masquerade as a ready, grounded camp.
    // Permission loss restores actual positions/normals above, then publishes
    // the matching neutral triangle snapshot before actors sample this frame.
    if let Some(layout) = loaded_layout
        .as_ref()
        .filter(|layout| layout.foundation.is_some())
    {
        let supported = terrain.foundation.as_ref().is_some_and(|installed| {
            layout.foundation.as_ref() == Some(&installed.foundation)
                && meshes.contains(&terrain.surface)
        });
        if !supported {
            commands.entity(layout.root).insert(Visibility::Hidden);
        }
    }
    let policy = super::surface_layers::SceneryVisibility::new(
        &replay,
        preparation.as_deref(),
        construction.as_deref(),
    );
    for (region, scenery, staged, mut vis) in &mut regions {
        *vis = if regions::region_known(&fog, region.0)
            && scenery.is_none_or(|scenery| policy.allows(scenery.zone(), staged))
        {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
    let mut motions = vec![AgentMotion::Idle; replay.episode.agent_count];
    // Where this view draws each scientist that takes part in avoidance;
    // creatures on the ground step back from these.
    let mut drawn_scientists = Vec::new();
    let mut carrying = vec![0usize; replay.episode.agent_count];
    let mut sealed = vec![[false; 4]; replay.episode.agent_count];
    // A spectator's suits move on a centered window; a seat's never read a
    // later frame (`motion_plan`).
    let ahead = super::motion_plan::may_look_ahead(&fog);
    let view = crate::ego::EgoInputs {
        fog: Some(&fog),
        anchors: anchors.as_deref(),
    };
    for (agent, mut t, mut vis, mut solid) in &mut agents {
        // A suit fading out stays as it was when this view last saw it.
        let shown = super::presence::shown(&replay, agent.0, pb.tick);
        let tick = shown.map_or(pb.tick, |s| s.tick);
        solid.set_if_neq(super::presence::Solid(shown.map_or(0.0, |s| s.solid)));
        if let Some(state) = replay.try_frame(tick).and_then(|f| f.agents.get(agent.0)) {
            motions[agent.0] = observed_motion(&replay, state, tick, agent.0);
            // A dimmed teammate is a last-known marker. Its current cargo
            // comes from spectator state and must not appear in a seat view.
            // A deposit keeps showing the cargo until the hand passes it in.
            let cargo =
                super::motion_plan::shown_cargo(&replay, agent.0, tick).unwrap_or(&state.carrying);
            if !fog.on || !fog.dimmed_agents.contains(&agent.0) {
                for (slot, good) in super::cargo::packed(cargo).enumerate() {
                    sealed[agent.0][slot] = good == super::cargo::Cargo::Sealed;
                    carrying[agent.0] += 1;
                }
            }
        }
        if let Some(p) = shown.and_then(|s| replay.agent_position(agent.0, s.tick)) {
            // Keep co-located teammates separately readable, as the 2D
            // markers already do. The offset is visual and only counts
            // scientists visible to this view.
            let render_p = crate::agents::visual_position(&replay, &fog, agent.0, tick, p);
            if fog.agent_alpha(agent.0) > 0.2 && super::avoidance::takes_part(&fog, agent.0) {
                drawn_scientists.push(agent.0);
            }
            t.translation = scientist_root_position(
                &replay,
                &known_regions,
                agent.0,
                tick,
                render_p,
                ahead,
                motions[agent.0],
            );
            // The suit turns as the first-person eye does, at a bounded
            // rate toward its walk or its work. A focused seat cannot use a
            // later replay frame to reveal a turn before that scientist has
            // observed it; a spectator's suit leads into the turn.
            let heading = crate::ego::body_heading(&replay, view, agent.0, tick, ahead);
            t.rotation = Quat::from_rotation_y(heading.x.atan2(heading.y));
            *vis = if fog.agent_alpha(agent.0) > 0.2 {
                Visibility::Inherited
            } else {
                Visibility::Hidden
            };
        } else {
            *vis = Visibility::Hidden;
        }
    }
    for (part, mut t, mut vis) in &mut agent_parts {
        let mode = motions
            .get(part.agent)
            .copied()
            .unwrap_or(AgentMotion::Idle);
        let phase = pb.tick * 0.24 + part.agent as f32 * 0.71;
        let bob_phase = if matches!(mode, AgentMotion::Walk) {
            super::locomotion::cycle_in(&replay, part.agent, pb.tick, ahead) * std::f32::consts::TAU
        } else {
            phase
        };
        match part.kind {
            AgentPartKind::Shell => {
                t.translation.y = 0.0;
                t.rotation = eased_shell_lean(&replay, part.agent, pb.tick);
            }
            AgentPartKind::GroundRing => {
                // The actor root bobs for motion. Keep the identity ring at
                // the actual ground contact instead of bobbing with the suit.
                // The mesh terrain interpolates a coarse height grid; a
                // slight lift keeps the thin ring from disappearing into a
                // triangle even where the actor's sampled height differs.
                t.translation.y = (0.45 - agent_bob(mode, bob_phase)) / 7.3;
            }
            AgentPartKind::FocusRingDark | AgentPartKind::FocusRingLight => {
                *vis = if focus.scientist() == Some(part.agent) {
                    Visibility::Inherited
                } else {
                    Visibility::Hidden
                };
                t.translation.y = (0.48 - agent_bob(mode, bob_phase)) / 7.3;
            }
            AgentPartKind::FocusPointerDark | AgentPartKind::FocusPointerLight => {
                *vis = if focus.scientist() == Some(part.agent) {
                    Visibility::Inherited
                } else {
                    Visibility::Hidden
                };
            }
            AgentPartKind::CargoFrame => {
                *vis = cargo_visibility(
                    carrying.get(part.agent).copied().unwrap_or(0),
                    0,
                    prepare_cargo,
                    seat_frames.is_some(),
                );
            }
            AgentPartKind::CargoSlot(slot) | AgentPartKind::CargoSignal(slot) => {
                *vis = cargo_visibility(
                    carrying.get(part.agent).copied().unwrap_or(0),
                    slot,
                    prepare_cargo,
                    seat_frames.is_some(),
                );
                if matches!(part.kind, AgentPartKind::CargoSignal(_))
                    && !sealed.get(part.agent).is_some_and(|s| s[slot])
                {
                    // A good with a model of its own needs no colored tab.
                    *vis = Visibility::Hidden;
                }
            }
        }
    }
    let Some(frame) = frame else {
        return;
    };
    if let Some(states) = &frame.routes {
        for (id, handle) in &routes.0 {
            let Some(state) = id.and_then(|id| states.iter().find(|r| r.id == id)) else {
                continue;
            };
            if let Some(mut mat) = materials.get_mut(handle) {
                // A flooded route reads as standing meltwater (#137B6E),
                // not a glowing line; `fx::ambient` adds its foam.
                let c = if state.terrain == "flooded" {
                    Color::srgb_u8(0x13, 0x7B, 0x6E)
                } else if !state.ok {
                    Color::srgb(1.0, 0.22, 0.14)
                } else {
                    palette::ISO_ROUTE_NORMAL.with_alpha(0.0)
                };
                mat.base_color = c;
                mat.emissive = if state.terrain != "flooded" && !state.ok {
                    c.to_linear() * 1.2
                } else {
                    LinearRgba::BLACK
                };
            }
        }
    }
    let mut hoof_scale = [0.0; FAUNA_POOL];
    for (model, _, _, rig, _, _) in &fauna_models {
        if rig.is_some_and(|r| r.stride.is_some() || r.feed_clip)
            && frame
                .fauna
                .get(model.slot)
                .is_some_and(|f| f.kind == model.kind)
        {
            hoof_scale[model.slot] = model.pack_scale * fauna_scale(&model.kind);
        }
    }
    let mut feed_limits = [1.0; FAUNA_POOL];
    let mut plant = |slot: usize, kind: &str, t: &mut Transform| {
        let scale = hoof_scale[slot];
        if scale <= 0.0 {
            return;
        }
        let ground = |p| visible_ground_height(p, &known_regions, &replay);
        let (y, tilt) = fauna_plane(t.translation.xz(), t.rotation, kind, scale, ground);
        t.translation.y = y;
        t.rotation = tilt * t.rotation;
        if kind == "trellis_grazer" {
            feed_limits[slot] = feeding_limit(t, scale, ground);
        }
    };
    let mut active = [None; FAUNA_POOL];
    let sample = replay.sample(pb.tick);
    let previous_fauna = sample
        .a
        .checked_sub(1)
        .and_then(|index| replay.frames.get(index))
        .map(|frame| frame.fauna.as_slice())
        .unwrap_or(&[]);
    let ghosts = exit_ghosts(
        &history,
        &replay,
        &fog,
        pb.tick,
        FAUNA_POOL,
        seat_frames.is_some(),
    );
    let mut flights = [None; FAUNA_POOL];
    // Restricted seat recordings already contain only observed positions.
    // A focused spectator must not interpolate toward a hidden future point.
    let positions = if !fog.on || seat_frames.is_some() {
        replay.fauna_at(pb.tick)
    } else {
        Vec::new()
    };
    // Built on the first creature that needs it, once a frame.
    let mut creature_samples = None;
    for (slot, mut t, mut vis, mut solid) in &mut fauna {
        let ghost = ghosts.iter().find(|g| g.slot == slot.0);
        let Some(f) = frame.fauna.get(slot.0).or_else(|| ghost.map(|g| &g.fauna)) else {
            *vis = Visibility::Hidden;
            continue;
        };
        if fog.fauna_hidden(f.id) {
            *vis = Visibility::Hidden;
            continue;
        }
        solid.set_if_neq(super::presence::Solid(if ghost.is_some() {
            1.0
        } else {
            super::presence::animal(&replay, f.id, pb.tick)
        }));
        let p = positions
            .iter()
            .find(|(animal, _)| animal.id == f.id)
            .map_or(Vec2::new(f.x, f.y), |(_, p)| *p);
        if f.kind == "leviathan" {
            let flight = Flight::at(f.id, pb.tick, ghost.map_or(0.0, |g| g.age));
            let shown = p + flight.displacement;
            // Keep the departure relative to the last known air column.
            // Flying over a ridge does not snap the animal up to its peak.
            t.translation = Vec3::new(
                shown.x,
                visible_ground_height(p, &known_regions, &replay),
                shown.y,
            );
            t.rotation = Quat::from_rotation_y(flight.yaw);
            flights[slot.0] = Some(flight);
            active[slot.0] = Some(f);
            *vis = Visibility::Inherited;
            continue;
        }
        // This view may follow it, so it is drawn where it has room
        // (`places`), facing the way it is drawn to go.
        let placed = super::places::followed(&fog, seat_frames.is_some())
            .then(|| super::places::at(&replay, f.id, pb.tick))
            .flatten();
        if let Some((at, facing)) = placed {
            t.translation = Vec3::new(
                at.x,
                visible_ground_height(at, &known_regions, &replay),
                at.y,
            );
            t.rotation = Quat::from_rotation_y((-facing.x).atan2(-facing.y));
            plant(slot.0, &f.kind, &mut t);
            active[slot.0] = Some(f);
            *vis = Visibility::Inherited;
            continue;
        }
        let mut shown = p;
        // A creature on the ground steps back from a suit it would walk through.
        let mut stalk = None;
        let offset = {
            let scale = fauna_scale(&f.kind);
            let radius = footprints.radius(&f.kind) * scale;
            let samples = creature_samples.get_or_insert_with(|| {
                super::avoidance::CreatureSamples::new(
                    &replay,
                    &fog,
                    pb.tick,
                    ahead,
                    !positions.is_empty(),
                    &drawn_scientists,
                )
            });
            if f.kind == "stalker" {
                stalk = samples.ridgeback(shown, radius, Vec2::ZERO);
                stalk.map_or(Vec2::ZERO, |(offset, _)| offset)
            } else {
                samples.push(f.id, p, shown, radius)
            }
        };
        shown += offset;
        t.translation = Vec3::new(
            shown.x,
            visible_ground_height(shown, &known_regions, &replay),
            shown.y,
        );
        let motion = previous_fauna
            .iter()
            .find(|prior| prior.id == f.id)
            .map(|prior| p - Vec2::new(prior.x, prior.y))
            .unwrap_or(Vec2::ZERO);
        let heading = if let Some((_, direction)) = stalk {
            direction
        } else if seat_frames.is_some() && motion.length_squared() > 0.01 {
            motion
        } else if fog.on && fog.focus.is_some() {
            // A focused seat may face a currently visible target, but must
            // not infer a creature's earlier hidden path from spectator data.
            f.target
                .map(|id| id as usize)
                .filter(|id| !fog.dimmed_agents.contains(id))
                .and_then(|id| frame.agents.get(id))
                .and_then(|agent| Some(Vec2::new(agent.x?, agent.y?) - p))
                .unwrap_or(Vec2::ZERO)
        } else {
            motion
        };
        let heading_floor = if hoof_scale[slot.0] > 0.0 {
            0.000_001
        } else {
            0.01
        };
        let heading = if heading.length_squared() > heading_floor {
            heading
        } else {
            let yaw = (f.id as f32 * 2.399_963).sin() * 0.35;
            -Vec2::new(yaw.sin(), yaw.cos())
        };
        t.rotation = Quat::from_rotation_y((-heading.x).atan2(-heading.y));
        plant(slot.0, &f.kind, &mut t);
        active[slot.0] = Some(f);
        *vis = Visibility::Inherited;
    }
    for (mut model, mut t, mut vis, rig, pending, ready) in &mut fauna_models {
        model.feed_limit = feed_limits[model.slot];
        let shown = active[model.slot].filter(|f| f.kind == model.kind);
        *vis = if shown.is_some() && pending.is_none() && (rig.is_none() || ready.is_some()) {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if let Some(f) = shown {
            // The animated bones supply weight transfer, recoil and breathing.
            // Never add a second root bob or a sudden turn on attack.
            let (pitch, roll, altitude) = flights[model.slot].map_or((0., 0., 0.), |flight| {
                (flight.pitch, flight.roll, flight.altitude)
            });
            t.translation.y = altitude;
            let forward = if rig.is_some_and(|r| r.positive_forward) {
                std::f32::consts::PI
            } else {
                0.0
            };
            t.rotation = Quat::from_rotation_y(forward)
                * Quat::from_rotation_z(roll)
                * Quat::from_rotation_x(pitch);
            t.scale = Vec3::splat(fauna_scale(&f.kind) * model.pack_scale);
        }
    }
}

/// The feeding combs reach 14.2 model units in front of the feet's
/// midpoint. At the low point of Feed they brush the hoof plane, while
/// Idle holds them at least 2.64 units above it (build_trellis_grazer.py).
/// A bank under the muzzle shortens the reach without lifting the feet.
fn feeding_limit(root: &Transform, scale: f32, ground: impl Fn(Vec2) -> f32) -> f32 {
    let rise = [-1.4, 0.0, 1.4]
        .map(|side| {
            let tip = root.translation + root.rotation * Vec3::new(side, 0.0, -14.2) * scale;
            ground(tip.xz()) - tip.y
        })
        .into_iter()
        .fold(0.0_f32, f32::max);
    (1.0 - rise / (2.64 * scale)).max(0.0)
}

fn limit_feeding([idle, walk, feed]: [f32; 3], limit: f32) -> [f32; 3] {
    let feeding = feed.min(limit);
    [idle + (feed - feeding), walk, feeding]
}

/// The steepest ground an animal's body lies along, as rise over run.
pub(super) const FAUNA_TILT: f32 = 0.7;

fn fauna_plane(
    at: Vec2,
    yaw: Quat,
    kind: &str,
    scale: f32,
    height: impl Fn(Vec2) -> f32,
) -> (f32, Quat) {
    let contacts = hoof_rectangle(kind) * scale;
    let (y, tilt) = hoof_plane(at, yaw, contacts, &height);
    if kind != "stalker" {
        return (y, tilt);
    }
    // The ridgeback's pads slide 8.4 * 0.575 / 2 model units on
    // either side of rest during stance. The toes add another 0.796
    // (tools/viewer/build_basin_ridgeback.py). Fit both rectangles
    // continuously so a footfall does not change the body's pitch.
    let stride = (8.4 * 0.575 * 0.5 + 0.796) * scale;
    let (reach_y, reach_tilt) = hoof_plane(at, yaw, contacts + Vec2::Y * stride, height);
    let rise = ((reach_y - y) * 0.5).clamp(-0.25, 0.25);
    (y + rise, tilt.slerp(reach_tilt, 0.5))
}

/// Fit the resting hoof rectangle to the visible slope. The skinned
/// animation supplies the lift and plant, so the body adds no extra bob.
fn hoof_plane(at: Vec2, yaw: Quat, contacts: Vec2, height: impl Fn(Vec2) -> f32) -> (f32, Quat) {
    let side = (yaw * Vec3::X).xz();
    let fore = (yaw * Vec3::NEG_Z).xz();
    let [width, length] = contacts.to_array();
    let sample = |x: f32, z: f32| height(at + side * x * width + fore * z * length);
    let [a, b, c, d] = [
        sample(-1., 1.),
        sample(1., 1.),
        sample(-1., -1.),
        sample(1., -1.),
    ];
    let slope = (side * ((b + d - a - c) / (4. * width))
        + fore * ((a + b - c - d) / (4. * length)))
        .clamp_length_max(FAUNA_TILT);
    let up = Vec3::new(-slope.x, 1., -slope.y).normalize();
    // On ground that bends under the animal the four feet cannot all touch.
    // Settle until none hangs clear, but never past the ankles.
    let mean = (a + b + c + d) * 0.25;
    let gap = [(a, -1., 1.), (b, 1., 1.), (c, -1., -1.), (d, 1., -1.)]
        .map(|(ground, x, z)| mean + slope.dot(side * x * width + fore * z * length) - ground)
        .into_iter()
        .fold(0., f32::max);
    (mean - gap.min(0.6), Quat::from_rotation_arc(Vec3::Y, up))
}

/// Half-extents of the four planted pads before presentation scaling.
fn hoof_rectangle(kind: &str) -> Vec2 {
    match kind {
        "stalker" => Vec2::new(2.43, 4.95),
        "ore_mite" => Vec2::new(4.75, 4.70),
        "seed_carrier" => Vec2::new(3.55, 3.60),
        _ => Vec2::new(3.64, 4.97),
    }
}

pub(super) fn fauna_scale(kind: &str) -> f32 {
    match crate::fauna::shape_kind(kind) {
        "leviathan" => LEVIATHAN_MODEL_SCALE,
        "stalker" => 0.89,
        _ => 1.20,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A stalker first drawn while it is already winding up is shown at once,
    /// though none of its idle, walk and strike clips play then.
    #[test]
    fn a_stalker_first_seen_winding_up_is_shown() {
        use crate::replay::{AgentFrame, FaunaFrame, Frame};
        for (tick, winding_up) in [(2, false), (90, true)] {
            let mut replay = crate::replay::Replay::default();
            replay.register::<crate::art::threat::Threats>();
            for tick in 0..=tick {
                replay.push_frame(Frame {
                    tick,
                    agents: vec![AgentFrame {
                        x: Some(0.0),
                        y: Some(0.0),
                        zone: Some(7),
                        ..default()
                    }],
                    fauna: vec![FaunaFrame {
                        id: 3,
                        kind: "stalker".into(),
                        x: 0.0,
                        y: 30.0,
                        state: "lurking".into(),
                        zone: Some(7),
                        target: None,
                        departs_in: None,
                        repel_points: None,
                        repel_left: None,
                        strike_ready: Some(true),
                    }],
                    ..default()
                });
            }
            let build = crate::art::threat::build(&replay, 3, tick as f32);
            assert_eq!(build > 0.12, winding_up, "{build}");
            let mut app = App::new();
            app.insert_resource(ReplayRes(replay))
                .insert_resource(Playback {
                    tick: tick as f32,
                    playing: false,
                    speed_idx: 0,
                    following: false,
                })
                .init_resource::<Focus>()
                .init_resource::<Layers>()
                .init_resource::<FogView>()
                .init_resource::<crate::seat::SeatFrames>()
                .init_resource::<Assets<AnimationClip>>()
                .init_resource::<Assets<AnimationGraph>>()
                .add_systems(Update, update_fauna_rig_animations);
            let mut graph = AnimationGraph::new();
            let mut clips = app.world_mut().resource_mut::<Assets<AnimationClip>>();
            let clips: [_; 4] = std::array::from_fn(|_| {
                let mut clip = AnimationClip::default();
                clip.set_duration(1.0);
                clips.add(clip)
            });
            let [idle, walk, work, threat] =
                clips.map(|clip| (graph.add_clip(clip.clone(), 1.0, graph.root), clip));
            let graph = app
                .world_mut()
                .resource_mut::<Assets<AnimationGraph>>()
                .add(graph);
            let rig = FaunaRigAnimation {
                graph,
                nodes: [idle.0, walk.0, work.0],
                clips: [idle.1, walk.1, work.1],
                threat: Some(threat),
                stride: None,
                positive_forward: false,
                feed_clip: false,
            };
            let model = app
                .world_mut()
                .spawn((IsoFaunaModel::for_test("stalker"), rig))
                .with_child(AnimationPlayer::default())
                .id();
            app.update();
            assert!(
                app.world().get::<FaunaPoseReady>(model).is_some(),
                "hidden at tick {tick}"
            );
        }
    }

    /// The snow shader takes the regular ridges back out of the normal. Its
    /// numbers have to stay the ones the ground is built with.
    #[test]
    fn the_snow_shader_levels_the_ridges_the_ground_is_built_with() {
        let shader = include_str!("iso_thermal_material.wesl");
        assert!(shader.contains("let k = vec2<f32>(0.077, 0.063);"));
        assert!(shader.contains("return side * 2.4 * k * vec2<f32>(c.x * s.y, s.x * c.y);"));
        for step in 0..400 {
            let p = Vec2::new(step as f32 * 3.7 - 700.0, step as f32 * -2.9 + 500.0);
            let k = Vec2::new(0.077, 0.063);
            let (sx, cx) = (p.x * k.x).sin_cos();
            let (sy, cy) = (p.y * k.y).sin_cos();
            let side = if (sx < 0.0) == (sy < 0.0) { 1.0 } else { -1.0 };
            let ridge = Vec2::new(cx * sy, sx * cy) * k * side * 2.4;
            let normal = terrain_normal(p);
            let level = Vec2::new(normal.x, normal.z) / normal.y + ridge;
            // What is left is the broad swell alone: no creases.
            let broad = Vec2::new(
                (p.x * 0.018).cos() * 0.018 * (p.y * 0.025).cos() * 3.2,
                -(p.x * 0.018).sin() * (p.y * 0.025).sin() * 0.025 * 3.2,
            );
            assert!((level + broad).length() < 1e-4, "{p}: {level} {broad}");
        }
    }
    use crate::replay::{EventFrame, Frame};

    #[test]
    fn a_stalker_reaches_over_a_bend_without_burying_the_front_pads() {
        let scale = fauna_scale("stalker");
        let yaw = Quat::from_rotation_y(0.83);
        let forward = (yaw * Vec3::NEG_Z).xz();
        let feet = hoof_rectangle("stalker") * scale;
        let ground = |p: Vec2| ((p.dot(forward) - feet.y).max(0.) * 0.23).min(0.61);
        let (y, tilt) = fauna_plane(Vec2::ZERO, yaw, "stalker", scale, ground);
        for x in [-feet.x, feet.x] {
            for z in [-feet.y, feet.y, feet.y + 3.2 * scale] {
                let toe = y * Vec3::Y + tilt * yaw * Vec3::new(x, 0., -z);
                let gap = toe.y - ground(toe.xz());
                assert!(gap.abs() < 0.35, "pad {x} {z} gap {gap}");
            }
        }
    }

    #[test]
    fn the_grazer_reaches_the_bank_without_burying_its_mouth() {
        let scale = 0.96;
        let root = Transform::from_rotation(Quat::from_rotation_y(-std::f32::consts::FRAC_PI_2));
        let bank = |p: Vec2| if p.x > 12.0 { 1.24 } else { 0.0 };
        let limit = feeding_limit(&root, scale, bank);
        let [idle, walk, feed] = limit_feeding([0.0, 0.1, 0.9], limit);
        assert!((2.64 * scale * (1.0 - feed) - 1.24).abs() < 0.01);
        assert_eq!(walk, 0.1);
        assert!((idle + walk + feed - 1.0).abs() < 1e-6);
        assert_eq!(limit_feeding([0.8, 0.0, 0.2], limit), [0.8, 0.0, 0.2]);
        assert_eq!(feeding_limit(&root, scale, |_| 0.0), 1.0);
        let tilted = Transform::from_rotation(Quat::from_rotation_x(0.2));
        let slope = |p: Vec2| -p.y * 0.2_f32.tan();
        assert!(feeding_limit(&tilted, scale, slope) > 0.999);
    }

    #[test]
    fn four_hooves_share_a_slope_after_a_turn() {
        let ground = |p: Vec2| 0.14 * p.x - 0.08 * p.y + 1.2;
        let p = Vec2::new(5.0, -2.0);
        let yaw = Quat::from_rotation_y(1.3);
        for kind in ["grazer", "stalker", "ore_mite", "seed_carrier"] {
            let contacts = hoof_rectangle(kind) * fauna_scale(kind);
            let (y, tilt) = fauna_plane(p, yaw, kind, fauna_scale(kind), ground);
            for x in [-contacts.x, contacts.x] {
                for z in [-contacts.y, contacts.y] {
                    let foot = Vec3::new(p.x, y, p.y) + tilt * yaw * Vec3::new(x, 0., z);
                    assert!((foot.y - ground(foot.xz())).abs() < 0.001);
                }
            }
        }
    }

    #[test]
    fn statistics_cargo_preparation_restores_observed_slots_and_never_overrides_seats() {
        for count in 0..=4 {
            for slot in 0..4 {
                let observed = if count > slot {
                    Visibility::Inherited
                } else {
                    Visibility::Hidden
                };
                assert_eq!(
                    cargo_visibility(count, slot, true, false),
                    Visibility::Inherited
                );
                assert_eq!(cargo_visibility(count, slot, false, false), observed);
                assert_eq!(cargo_visibility(count, slot, true, true), observed);
                assert_eq!(cargo_visibility(count, slot, false, true), observed);
            }
        }
    }

    #[test]
    fn an_arrived_move_blends_to_idle_and_settles_after_seek() {
        let mut replay = Replay::default();
        replay.register::<super::super::locomotion::WalkHistory>();
        for (tick, x) in [(0, 0.0), (10, 9.0), (20, 9.0), (30, 9.0)] {
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    action: "move".into(),
                    x: Some(x),
                    y: Some(0.0),
                    ..default()
                }],
                ..default()
            });
        }
        let state = &replay.frames[1].agents[0];
        assert!(matches!(
            observed_motion(&replay, state, 5.0, 0),
            AgentMotion::Walk
        ));
        assert!(matches!(
            observed_motion(&replay, state, 11.0, 0),
            AgentMotion::Idle
        ));
        // The legs keep moving while the eased body still drifts in (nine
        // units in ten ticks is a run), then settle as it halts at tick 22.
        let gait =
            |l: &[scientist_clips::Layer]| clip_weight(l, Clip::Walk) + clip_weight(l, Clip::Run);
        assert_eq!(gait(&rig_layers(&replay, 20.0)), 1.0);
        let blending = (20..55)
            .find(|&t| {
                let g = gait(&rig_layers(&replay, t as f32));
                g > 0.0 && g < 1.0
            })
            .expect("the gait blends into the idle") as f32;
        let early = rig_layers(&replay, blending);
        assert!(early.iter().any(|l| l.clip == Clip::Idle));
        assert_eq!(clip_weight(&rig_layers(&replay, 55.0), Clip::Idle), 1.0);
        assert_eq!(rig_layers(&replay, blending), early);
    }

    #[test]
    fn rig_blend_is_reconstructed_after_seek() {
        let idle = AgentFrame {
            action: "noop".into(),
            ..default()
        };
        let walk = AgentFrame {
            action: "move".into(),
            ..default()
        };
        let replay = Replay {
            frames: vec![
                Frame {
                    tick: 0,
                    agents: vec![idle],
                    ..default()
                },
                Frame {
                    tick: 10,
                    agents: vec![walk],
                    ..default()
                },
            ],
            ..default()
        };
        let early = rig_layers(&replay, 11.0);
        let walk = clip_weight(&early, Clip::Walk);
        assert!(walk > 0.0 && walk < 1.0);
        assert_eq!(clip_weight(&rig_layers(&replay, 23.0), Clip::Walk), 1.0);
        assert_eq!(rig_layers(&replay, 11.0), early);
    }

    #[test]
    fn remembered_clips_preserve_observed_pending_work_and_late_receipt_prefix() {
        let mut replay = Replay::default();
        replay.episode.tick_rate = Some(120.0);
        replay.register::<super::super::locomotion::WalkHistory>();
        replay.register::<crate::fx::beats::BeatTable>();
        let observed = |tick, action: &str, pending: bool, outcome| Frame {
            tick,
            agents: vec![AgentFrame {
                x: Some(0.0),
                y: Some(0.0),
                action: action.into(),
                own_action_observed: true,
                own_work_pending: pending,
                last: Some(if action == "idle" { "deposit" } else { action }.into()),
                last_tick: Some(outcome),
                last_result: Some(if pending { "pending" } else { "success" }.into()),
                ..default()
            }],
            ..default()
        };
        let mut memo = ClipMemo::default();
        for frame in [
            observed(100, "process", true, 100),
            observed(300, "process", true, 100),
        ] {
            replay.push_frame(frame);
            memo.sync(&replay, false);
            assert_eq!(
                recent_states_with(&replay, 300.0, 0, false, Some(&mut memo)),
                recent_states(&replay, 300.0, 0, false)
            );
        }
        let prefix = recent_states(&replay, 299.0, 0, false);
        assert_eq!(prefix[0].1, ClipState::StandWork);
        // A receipt for an earlier outcome first arrives at 310. The owned
        // observed-prefix flags must survive cache synchronization and seek.
        replay.push_frame(observed(310, "idle", false, 301));
        for ahead in [true, false, true, false] {
            memo.sync(&replay, ahead);
            for tick in [299.0, 305.0, 311.0] {
                assert_eq!(
                    recent_states_with(&replay, tick, 0, ahead, Some(&mut memo)),
                    recent_states(&replay, tick, 0, ahead)
                );
            }
        }
        assert_eq!(recent_states(&replay, 299.0, 0, false), prefix);
        assert!(
            replay
                .table::<crate::fx::beats::BeatTable>()
                .unwrap()
                .active(0, 299.0)
                .is_some()
        );
        // Correcting that frame and then rewinding must evict its clip history.
        for frame in [
            observed(310, "gather", true, 310),
            observed(150, "repair", true, 150),
        ] {
            replay.push_frame(frame);
            memo.sync(&replay, false);
            let tick = replay.frames.last().unwrap().tick as f32 + 1.0;
            assert_eq!(
                recent_states_with(&replay, tick, 0, false, Some(&mut memo)),
                recent_states(&replay, tick, 0, false)
            );
        }
    }

    /// The clip memo gives what working every state out gives, while frames
    /// arrive live, one replaces the last, and the stream rewinds.
    #[test]
    fn remembered_clip_states_match_the_computed_ones_as_frames_arrive() {
        let frame = |tick: u64, x: f32, action: &str| Frame {
            tick,
            agents: vec![AgentFrame {
                action: action.into(),
                x: Some(x),
                y: Some(0.0),
                carrying: if tick > 120 {
                    vec!["ice".into()]
                } else {
                    vec![]
                },
                ..default()
            }],
            ..default()
        };
        let mut replay = Replay::default();
        replay.register::<super::super::locomotion::WalkHistory>();
        let mut x = 0.0;
        let mut pushes: Vec<Frame> = Vec::new();
        // Bursts of walking and short stops, so a new frame changes the
        // speed eased over the window ahead of states already asked for.
        for tick in (0..400u64).step_by(2) {
            let walking = (tick / 6) % 3 != 2;
            x += if walking { 4.0 } else { 0.0 };
            pushes.push(frame(
                tick,
                x,
                if tick % 120 < 90 { "move" } else { "gather" },
            ));
        }
        // A resend of a frame at the same tick with other content, and a
        // restored snapshot that goes back in time.
        pushes.insert(99, frame(196, 999.0, "move"));
        pushes.push(frame(300, 5.0, "gather"));
        pushes.push(frame(304, 9.0, "move"));
        // One memo per window, as a view keeps one; and copies that skip the
        // drop on every new frame, to show the drop matters.
        let mut memos = [ClipMemo::default(), ClipMemo::default()];
        let mut stale = 0;
        for f in pushes {
            let rewinds = replay.rewinds;
            let mut kept = memos.clone();
            replay.push_frame(f);
            let tick = replay.frames.last().unwrap().tick as f32;
            for (i, ahead) in [false, true].into_iter().enumerate() {
                memos[i].sync(&replay, ahead);
                for back in [0.0, 1.0, 9.0, 37.5, 120.0] {
                    let t = (tick - back).max(0.0);
                    let fresh = recent_states(&replay, t, 0, ahead);
                    let remembered = recent_states_with(&replay, t, 0, ahead, Some(&mut memos[i]));
                    assert_eq!(remembered, fresh, "tick {t}");
                    let old = recent_states_with(&replay, t, 0, ahead, Some(&mut kept[i]));
                    if replay.rewinds == rewinds {
                        stale += usize::from(old != fresh);
                    }
                }
            }
        }
        // New frames do change states already asked for.
        assert!(stale > 0, "{stale}");
    }

    #[test]
    fn a_rejected_run_cannot_reuse_clip_states_from_the_previous_model() {
        let fill = |replay: &mut Replay, action: &str| {
            for tick in (0..400).step_by(2) {
                replay.push_frame(Frame {
                    tick,
                    agents: vec![AgentFrame {
                        action: action.into(),
                        x: Some(0.0),
                        y: Some(0.0),
                        ..default()
                    }],
                    ..default()
                });
            }
        };
        let mut replay = Replay::default();
        replay.register::<super::super::locomotion::WalkHistory>();
        crate::adapter::apply(
            &mut replay,
            thaw_protocol::SpectatorMessage::Header(crate::adapter::tests::header("old")),
        );
        fill(&mut replay, "noop");
        let mut memo = ClipMemo::default();
        memo.sync(&replay, false);
        let old = recent_states_with(&replay, 50.0, 0, false, Some(&mut memo));
        // A rejected hello and a valid hello can be drained in one update,
        // so the local memo never sees the empty model between them.
        replay.reset_keeping_tables();
        crate::adapter::apply(
            &mut replay,
            thaw_protocol::SpectatorMessage::Header(crate::adapter::tests::header("new")),
        );
        fill(&mut replay, "gather");
        let fresh = recent_states(&replay, 50.0, 0, false);
        assert_ne!(old, fresh, "the replacement must actually change the clip");
        // Reproduce the old reset's generation reuse: the memo really does
        // answer from the previous model when the generation is reused.
        let mut reused = replay.clone();
        reused.generation = 1;
        let mut stale = memo.clone();
        stale.sync(&reused, false);
        assert_ne!(
            recent_states_with(&reused, 50.0, 0, false, Some(&mut stale)),
            fresh
        );
        memo.sync(&replay, false);
        assert_eq!(
            recent_states_with(&replay, 50.0, 0, false, Some(&mut memo)),
            fresh
        );
    }

    fn rig_layers(replay: &Replay, tick: f32) -> Vec<scientist_clips::Layer> {
        scientist_clips::blend(&recent_states(replay, tick, 0, false), tick, 60.0)
    }

    /// The height of each foot above the ground through every clip, in the
    /// suit's own meters, from the shipped files. The rig's feet hang from its
    /// root, so a blend's foot is the mean of its clips' feet.
    #[cfg(not(target_arch = "wasm32"))]
    struct FootTracks(HashMap<usize, (f32, [FootTrack; 2])>);

    /// Seconds and heights.
    #[cfg(not(target_arch = "wasm32"))]
    type FootTrack = Vec<(f32, f32)>;

    #[cfg(not(target_arch = "wasm32"))]
    impl FootTracks {
        fn load() -> Self {
            let open = |name: &str| {
                let folder = concat!(env!("CARGO_MANIFEST_DIR"), "/assets/mesh/");
                let bytes = std::fs::read(format!("{folder}{name}")).unwrap();
                let size = u32::from_le_bytes(bytes[12..16].try_into().unwrap()) as usize;
                let doc: serde_json::Value = serde_json::from_slice(&bytes[20..20 + size]).unwrap();
                (doc, bytes[28 + size..].to_vec())
            };
            let files = [
                open("thaw_scientist_engineer.glb"),
                open("thaw_scientist_clips.glb"),
            ];
            let clips = Clip::ALL.iter().map(|clip| {
                let ((doc, blob), index) = match clip.source() {
                    scientist_clips::ClipSource::Suit(i) => (&files[0], i),
                    scientist_clips::ClipSource::Library(i) => (&files[1], i),
                };
                let floats = |accessor: &serde_json::Value| -> Vec<f32> {
                    let accessor = &doc["accessors"][accessor.as_u64().unwrap() as usize];
                    assert_eq!(accessor["componentType"], 5126);
                    let view =
                        &doc["bufferViews"][accessor["bufferView"].as_u64().unwrap() as usize];
                    let start = view["byteOffset"].as_u64().unwrap_or(0)
                        + accessor["byteOffset"].as_u64().unwrap_or(0);
                    let width = if accessor["type"] == "SCALAR" { 1 } else { 3 };
                    let count = accessor["count"].as_u64().unwrap() as usize * width;
                    blob[start as usize..]
                        .as_chunks::<4>()
                        .0
                        .iter()
                        .take(count)
                        .map(|b| f32::from_le_bytes(*b))
                        .collect()
                };
                let nodes = doc["nodes"].as_array().unwrap();
                let node = |name: &str| nodes.iter().position(|n| n["name"] == name).unwrap();
                let vec = |v: &serde_json::Value, rest: &[f32]| -> Vec<f32> {
                    v.as_array().map_or(rest.to_vec(), |v| {
                        v.iter().map(|x| x.as_f64().unwrap() as f32).collect()
                    })
                };
                let local = |i: usize| {
                    let n = &nodes[i];
                    Transform {
                        translation: Vec3::from_slice(&vec(&n["translation"], &[0.0; 3])),
                        rotation: Quat::from_slice(&vec(&n["rotation"], &[0.0, 0.0, 0.0, 1.0])),
                        scale: Vec3::from_slice(&vec(&n["scale"], &[1.0; 3])),
                    }
                };
                let holds = |i: usize, child: usize| {
                    nodes[i]["children"]
                        .as_array()
                        .is_some_and(|c| c.iter().any(|c| c.as_u64() == Some(child as u64)))
                };
                let animation = &doc["animations"][index];
                let mut length = 0.0f32;
                let tracks = ["Foot.L", "Foot.R"].map(|name| {
                    let foot = node(name);
                    let mut above = Transform::IDENTITY;
                    let mut at = foot;
                    while let Some(parent) = (0..nodes.len()).find(|&i| holds(i, at)) {
                        above = local(parent) * above;
                        at = parent;
                    }
                    let channel = animation["channels"]
                        .as_array()
                        .unwrap()
                        .iter()
                        .find(|c| {
                            c["target"]["node"] == foot && c["target"]["path"] == "translation"
                        })
                        .unwrap();
                    let sampler =
                        &animation["samplers"][channel["sampler"].as_u64().unwrap() as usize];
                    let times = floats(&sampler["input"]);
                    length = length.max(*times.last().unwrap());
                    let places = floats(&sampler["output"]);
                    times
                        .into_iter()
                        .zip(places.as_chunks::<3>().0)
                        .map(|(t, p)| (t, above.transform_point(Vec3::from_slice(p)).y))
                        .collect()
                });
                (clip.index(), (length, tracks))
            });
            FootTracks(clips.collect())
        }

        /// The height of the left and right foot of scientist 0 at `tick`.
        fn heights(&self, replay: &Replay, tick: f32, ahead: bool) -> [f32; 2] {
            let layers = scientist_clips::blend(&recent_states(replay, tick, 0, ahead), tick, 60.0);
            [0, 1].map(|side| {
                layers
                    .iter()
                    .map(|layer| {
                        let (length, tracks) = &self.0[&layer.clip.index()];
                        let time = scientist_clips::sample_time(
                            layer.phase,
                            *length,
                            tick / 60.0,
                            0,
                            |stride| {
                                super::super::locomotion::cycle_over(replay, 0, tick, ahead, stride)
                            },
                        );
                        let track = &tracks[side];
                        let next = track.partition_point(|(t, _)| *t <= time);
                        let (b, a) = (track[next.min(track.len() - 1)], track[next.max(1) - 1]);
                        let u = ((time - a.0) / (b.0 - a.0).max(1e-6)).clamp(0.0, 1.0);
                        layer.weight * (a.1 + (b.1 - a.1) * u)
                    })
                    .sum()
            })
        }
    }

    /// A shift that runs from tick 30, stops at `stop` and then does `action`.
    #[cfg(not(target_arch = "wasm32"))]
    fn run_then(action: &str, stop: u64) -> Replay {
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        replay.episode.tick_rate = Some(60.0);
        replay.register::<super::super::locomotion::WalkHistory>();
        for tick in 0..=stop + 120 {
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    x: Some(tick.clamp(30, stop) as f32 * 1.5),
                    y: Some(0.0),
                    action: if (30..stop).contains(&tick) {
                        "move"
                    } else {
                        action
                    }
                    .into(),
                    ..default()
                }],
                ..default()
            });
        }
        replay
    }

    /// Whatever the stride a run ends in, both feet are down within 6 ticks
    /// (a fifth of a second at the standard pace) of the body coming to rest,
    /// and a scientist who stopped to gather is on the way to its knee.
    #[test]
    #[cfg(not(target_arch = "wasm32"))]
    fn a_runner_who_stops_puts_both_feet_down() {
        let feet = FootTracks::load();
        for (action, stop) in ["noop", "process", "gather"]
            .into_iter()
            .flat_map(|a| (100..124u64).map(move |s| (a, s)))
        {
            let replay = run_then(action, stop);
            for ahead in [false, true] {
                let body = |t: f32| super::super::motion_plan::position(&replay, 0, t, ahead);
                let end = stop as f32 * 1.5;
                let rest = (stop - 20..stop + 40)
                    .map(|t| t as f32)
                    .find(|&t| end - body(t).unwrap().x < 0.05)
                    .unwrap();
                // It is still running a fifth of a second before.
                let running = feet.heights(&replay, stop as f32 - 20.0, ahead);
                assert!(running[0].max(running[1]) > 0.1);
                let what = format!("{action} at {stop}, ahead {ahead}, at rest from {rest}");
                for later in 6..90 {
                    let tick = rest + later as f32;
                    let [left, right] = feet.heights(&replay, tick, ahead);
                    // The heel behind a kneel lifts on its toes.
                    let most = if action == "gather" { 0.14 } else { 0.05 };
                    assert!(
                        left < 0.05 && right < most,
                        "{what}: feet {left} and {right} up at {tick}"
                    );
                }
                if action == "gather" {
                    let layers = |t: f32| {
                        scientist_clips::blend(&recent_states(&replay, t, 0, ahead), t, 60.0)
                    };
                    assert_eq!(clip_weight(&layers(rest + 10.0), Clip::Run), 0.0, "{what}");
                    let down = layers(rest + 36.0);
                    assert_eq!(clip_weight(&down, Clip::KneelWork), 1.0, "{what}");
                }
            }
        }
    }

    /// Leaning the whole suit over a kneel lifts its back knee and foot.
    #[test]
    fn a_gather_keeps_the_whole_suit_upright() {
        for tick in 0..200 {
            assert_eq!(shell_lean(AgentMotion::Gather, 0, tick as f32), Vec2::ZERO);
        }
    }

    fn clip_weight(layers: &[scientist_clips::Layer], clip: Clip) -> f32 {
        layers
            .iter()
            .filter(|l| l.clip == clip)
            .map(|l| l.weight)
            .sum()
    }

    /// With sparse recorded frames the walk still fades out and back in
    /// smoothly: the blend never jumps between consecutive ticks, including
    /// when a new frame arrives.
    #[test]
    fn sparse_frames_blend_without_jumps() {
        let mut replay = Replay::default();
        replay.register::<super::super::locomotion::WalkHistory>();
        for (tick, x, action) in [
            (0, 0.0, "noop"),
            (16, 0.0, "move"),
            (32, 4.0, "move"),
            (48, 8.0, "move"),
            (64, 8.0, "move"),
            (80, 8.0, "noop"),
            (96, 8.0, "move"),
            (112, 12.0, "move"),
        ] {
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    action: action.into(),
                    x: Some(x),
                    y: Some(0.0),
                    ..default()
                }],
                ..default()
            });
        }
        let gait = |t: f32| {
            let l = rig_layers(&replay, t);
            clip_weight(&l, Clip::Walk) + clip_weight(&l, Clip::Run)
        };
        let mut previous = gait(0.0);
        let mut moved = false;
        for i in 1..=480 {
            let t = i as f32 * 0.25;
            let now = gait(t);
            moved |= now == 1.0;
            assert!(
                (now - previous).abs() <= 0.05,
                "tick {t}: {previous} to {now}"
            );
            previous = now;
        }
        assert!(moved);
    }

    /// A seat's clip blend and gait phase at a tick do not change when the
    /// frames after it change.
    #[test]
    fn seat_clips_never_read_a_later_frame() {
        let build = |later: bool| {
            let mut replay = Replay::default();
            replay.register::<super::super::locomotion::WalkHistory>();
            for i in 0..40u64 {
                let tick = i * 4;
                let (x, action) = if later && tick > 80 {
                    (-900.0, "repel")
                } else if tick < 40 {
                    (0.0, "gather")
                } else {
                    ((tick - 40) as f32, "move")
                };
                replay.push_frame(Frame {
                    tick,
                    agents: vec![AgentFrame {
                        action: action.into(),
                        x: Some(x),
                        y: Some(0.0),
                        carrying: if later && tick > 80 {
                            vec![]
                        } else {
                            vec!["ice".into()]
                        },
                        ..default()
                    }],
                    ..default()
                });
            }
            replay
        };
        let (a, b) = (build(false), build(true));
        for i in 0..=320 {
            let t = i as f32 * 0.25;
            let blend =
                |r: &Replay| scientist_clips::blend(&recent_states(r, t, 0, false), t, 60.0);
            assert_eq!(blend(&a), blend(&b), "tick {t}");
            for stride in [1.0, scientist_clips::RUN_STRIDE] {
                assert_eq!(
                    super::super::locomotion::cycle_over(&a, 0, t, false, stride),
                    super::super::locomotion::cycle_over(&b, 0, t, false, stride),
                    "tick {t}"
                );
            }
        }
    }

    /// A gather kneels, cargo changes the walk, and a fast move runs, all
    /// read from the scientist's own recorded frames.
    #[test]
    fn library_clips_follow_the_recorded_frames() {
        let mut replay = Replay::default();
        replay.register::<super::super::locomotion::WalkHistory>();
        let frames: [(u64, &str, f32, bool); 8] = [
            (0, "noop", 0.0, false),
            (60, "gather", 0.0, false),
            (240, "move", 0.0, true),
            (300, "move", 10.0, true),
            (360, "move", 20.0, true),
            (420, "move", 60.0, true),
            (480, "move", 100.0, true),
            (540, "move", 140.0, true),
        ];
        for (tick, action, x, carrying) in frames {
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    action: action.into(),
                    x: Some(x),
                    y: Some(0.0),
                    carrying: if carrying { vec!["ice".into()] } else { vec![] },
                    ..default()
                }],
                ..default()
            });
        }
        assert_eq!(
            clip_weight(&rig_layers(&replay, 200.0), Clip::KneelWork),
            1.0
        );
        // Ten units a second with cargo: the carry walk.
        assert_eq!(
            clip_weight(&rig_layers(&replay, 359.0), Clip::CarryWalk),
            1.0
        );
        // Forty units a second: a run.
        assert_eq!(clip_weight(&rig_layers(&replay, 539.0), Clip::Run), 1.0);
    }

    fn lev(id: u32, zone: u32, x: f32) -> FaunaFrame {
        FaunaFrame {
            id,
            kind: "leviathan".into(),
            x,
            y: 0.0,
            state: "patrolling".into(),
            zone: Some(zone),
            target: None,
            departs_in: Some(900),
            repel_points: Some(0),
            repel_left: None,
            strike_ready: None,
        }
    }

    /// Leviathan 1 is repelled off zone 0 at tick 131; leviathan 2 stays.
    fn repelled() -> (Replay, super::super::beasts::FaunaHistory) {
        let mut r = Replay::default();
        r.episode.agent_count = 1;
        r.push_frame(Frame {
            tick: 100,
            fauna: vec![lev(1, 0, 40.0), lev(2, 4, -40.0)],
            ..Default::default()
        });
        r.push_frame(Frame {
            tick: 131,
            fauna: vec![lev(2, 4, -40.0)],
            events: vec![EventFrame {
                text: "leviathan_repelled".into(),
                kind: Some("leviathan_repelled".into()),
                tick: Some(131),
                zones: vec![0],
                fauna: None,
                effect: None,
            }],
            ..Default::default()
        });
        r.push_frame(Frame {
            tick: 300,
            fauna: vec![lev(2, 4, -40.0)],
            ..Default::default()
        });
        let mut h = super::super::beasts::FaunaHistory::default();
        h.update(&r);
        (r, h)
    }

    #[test]
    fn a_repelled_leviathan_banks_and_climbs_away_at_full_size() {
        let (r, h) = repelled();
        let fog = FogView::default();
        assert!(exit_ghosts(&h, &r, &fog, 130.0, FAUNA_POOL, false).is_empty());
        let mut last: Option<Flight> = None;
        for step in 0..(EXIT_BODY_TICKS as usize * 4) {
            let tick = 131.0 + step as f32 * 0.25;
            let ghosts = exit_ghosts(&h, &r, &fog, tick, FAUNA_POOL, false);
            assert_eq!(ghosts.len(), 1, "tick {tick}");
            let g = &ghosts[0];
            // It borrows the slot past the frame's own fauna and keeps its
            // last recorded pose.
            assert_eq!(g.slot, 1);
            assert_eq!((g.fauna.id, g.fauna.x), (1, 40.0));
            let flight = Flight::at(g.fauna.id, tick, g.age);
            assert_eq!(fauna_scale(&g.fauna.kind), LEVIATHAN_MODEL_SCALE);
            if let Some(before) = last {
                let step = flight.displacement - before.displacement;
                assert!(step.length() < 2.5);
                assert!(step.dot(Vec2::new(flight.yaw.sin(), flight.yaw.cos())) > 0.0);
                assert!((flight.altitude - before.altitude).abs() < 0.75);
                assert!((flight.roll - before.roll).abs() < 0.02);
                if g.age > 0.20 {
                    assert!(flight.altitude > before.altitude);
                }
            } else {
                assert_eq!(flight.displacement, Vec2::ZERO);
                assert_eq!(flight, Flight::at(g.fauna.id, tick, 0.0));
            }
            last = Some(flight);
        }
        let last = last.unwrap();
        assert!(last.altitude > LEVIATHAN_HOVER + 0.96 * EXIT_BODY_RISE);
        assert!(last.displacement.length() > 490.0);
        assert!(Flight::at(1, 218.0, 0.5).roll > 0.45);
        assert!(exit_ghosts(&h, &r, &fog, 131.0 + EXIT_BODY_TICKS, FAUNA_POOL, false).is_empty());
    }

    #[test]
    fn no_exit_ghost_without_a_spare_slot_or_for_a_focused_seat() {
        let (r, h) = repelled();
        // The frame holds one animal; with one slot there is no room.
        assert!(exit_ghosts(&h, &r, &FogView::default(), 140.0, 1, false).is_empty());
        let seat = FogView {
            on: true,
            focus: Some(0),
            ..Default::default()
        };
        assert!(exit_ghosts(&h, &r, &seat, 140.0, FAUNA_POOL, false).is_empty());
    }

    #[test]
    fn restricted_retreat_requires_an_observed_id_and_current_visibility() {
        let (mut replay, _) = repelled();
        let mut fog = FogView {
            on: true,
            focus: Some(0),
            zones: [(0, FogState::InView)].into_iter().collect(),
            ..default()
        };
        let history = |r: &Replay| {
            let mut h = super::super::beasts::FaunaHistory::default();
            h.update(r);
            h
        };
        // A zone-only spectator event must not authorize a human-seat effect.
        assert!(exit_ghosts(&history(&replay), &replay, &fog, 140.0, FAUNA_POOL, true).is_empty());
        replay.frames[1].events[0].fauna = Some(crate::replay::EventFauna {
            fauna_id: Some(1),
            ..default()
        });
        let h = history(&replay);
        let a = exit_ghosts(&h, &replay, &fog, 140.0, FAUNA_POOL, true);
        assert_eq!(a.len(), 1);
        assert_eq!(
            a[0].fauna.x, 40.0,
            "last observed position, no inferred destination"
        );
        let later = exit_ghosts(&h, &replay, &fog, 150.0, FAUNA_POOL, true);
        assert!(later[0].age > a[0].age);
        let seek = exit_ghosts(&h, &replay, &fog, 140.0, FAUNA_POOL, true);
        assert_eq!(
            Flight::at(1, 140.0, seek[0].age),
            Flight::at(1, 140.0, a[0].age)
        );
        assert!(
            exit_ghosts(&h, &replay, &fog, 131.0 + EXIT_BODY_TICKS, FAUNA_POOL, true).is_empty()
        );
        assert!(exit_ghosts(&h, &replay, &fog, 130.0, FAUNA_POOL, true).is_empty());
        assert!(exit_ghosts(&h, &replay, &fog, 140.0, FAUNA_POOL, false).is_empty());
        fog.zones.insert(0, FogState::Remembered);
        assert!(exit_ghosts(&h, &replay, &fog, 140.0, FAUNA_POOL, true).is_empty());
        fog.zones.insert(0, FogState::InView);
        fog.hidden_fauna.insert(1);
        assert!(exit_ghosts(&h, &replay, &fog, 140.0, FAUNA_POOL, true).is_empty());
        fog.hidden_fauna.clear();
        replay.frames[1].events[0].fauna.as_mut().unwrap().fauna_id = Some(99);
        assert!(exit_ghosts(&history(&replay), &replay, &fog, 140.0, FAUNA_POOL, true).is_empty());
        replay.frames[1].events[0].fauna.as_mut().unwrap().fauna_id = Some(1);
        replay.frames[1].events[0].tick = Some(100);
        assert!(exit_ghosts(&history(&replay), &replay, &fog, 140.0, FAUNA_POOL, true).is_empty());
    }
}

#[cfg(test)]
mod shell_lean_tests {
    use super::*;
    use crate::replay::Frame;

    #[test]
    fn the_suit_eases_from_one_lean_to_the_next() {
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        for tick in 0..120u64 {
            // One idle tick between two signals, then a gather.
            let action = match tick {
                0..30 | 50 => "noop",
                30..80 => "repel",
                _ => "gather",
            };
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    zone: Some(0),
                    action: action.into(),
                    ..default()
                }],
                ..default()
            });
        }
        let at = |tick: f32| eased_shell_lean(&replay, 0, tick);
        for half in 0..236 {
            let tick = half as f32 * 0.5;
            let step = at(tick).angle_between(at(tick + 0.5));
            assert!(step < 0.06, "tips {step} at tick {tick}");
        }
        assert!(
            at(49.0).angle_between(at(51.0)) < 0.03,
            "the idle tick shows"
        );
        assert!(at(70.0).angle_between(Quat::from_rotation_x(-0.14)) < 1e-3);
    }
}

#[cfg(test)]
mod cargo_slot_tests {
    use super::*;

    /// A tub spans its support bar, even on the shallower packs.
    #[test]
    fn cargo_sits_against_the_rack() {
        for agent in 0..4 {
            for slot in 0..4 {
                let at = cargo_slot(agent, slot);
                let (mut bar, size) = rack_bars()[1 - slot / 2];
                bar.z += pack_inset(agent) * SCIENTIST_SHELL_SCALE;
                // All seven tub meshes have their flat base at -0.175. The
                // tapered sides only reach 0.1025 forward at that height.
                let gap = (at - bar).abs() - size * 0.5 - Vec3::new(0.151, 0.175, 0.1025);
                assert!(
                    gap.x < 0.0 && gap.z < 0.0,
                    "agent {agent} slot {slot}: {gap}"
                );
                assert!(
                    (-0.005..=0.0).contains(&gap.y),
                    "agent {agent} slot {slot} base off its bar by {}",
                    gap.y
                );
            }
        }
    }

    /// The drawn suits' own packs: behind every crate, the suit's mesh comes
    /// out to meet the crate's front.
    #[cfg(not(target_arch = "wasm32"))]
    #[test]
    fn every_suits_crates_touch_its_own_pack() {
        let half = CRATE_DEPTH / SCIENTIST_SHELL_SCALE;
        for (agent, role) in ["surveyor", "engineer", "biologist", "cartographer"]
            .iter()
            .enumerate()
        {
            let bytes = std::fs::read(format!(
                "{}/assets/mesh/thaw_scientist_{role}.glb",
                env!("CARGO_MANIFEST_DIR")
            ))
            .unwrap();
            let size = u32::from_le_bytes(bytes[12..16].try_into().unwrap()) as usize;
            let doc: serde_json::Value = serde_json::from_slice(&bytes[20..20 + size]).unwrap();
            let blob = &bytes[28 + size..];
            let number = |v: &serde_json::Value| v.as_u64().unwrap_or(0) as usize;
            let mut points = Vec::new();
            for mesh in doc["meshes"].as_array().unwrap() {
                for part in mesh["primitives"].as_array().unwrap() {
                    let at = &doc["accessors"][number(&part["attributes"]["POSITION"])];
                    let view = &doc["bufferViews"][number(&at["bufferView"])];
                    let start = number(&view["byteOffset"]) + number(&at["byteOffset"]);
                    let stride = number(&view["byteStride"]).max(12);
                    for i in 0..number(&at["count"]) {
                        let p = &blob[start + i * stride..];
                        let float =
                            |k: usize| f32::from_le_bytes(p[4 * k..4 * k + 4].try_into().unwrap());
                        points.push(Vec3::new(float(0), float(1), float(2)));
                    }
                }
            }
            for slot in 0..4 {
                let crate_at = cargo_slot(agent, slot) / SCIENTIST_SHELL_SCALE;
                let front = crate_at.z + half;
                let back = points
                    .iter()
                    .filter(|p| (p.xy() - crate_at.xy()).abs().max_element() < half)
                    .map(|p| p.z)
                    .fold(f32::INFINITY, f32::min);
                assert!(front > back, "{role} slot {slot}: {front} behind {back}");
                // Seat the lip, leaving the body of the crate clear of the pack.
                assert!(
                    front - back < 0.025,
                    "{role} slot {slot} is {:.3} m inside the pack",
                    front - back
                );
            }
        }
    }
}
