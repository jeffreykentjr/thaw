//! The particle buffer and its two batched meshes.
//!
//! Emitters do not keep particle state. Each frame they recompute every live
//! particle as a pure function of the presentation clock (`FxClock`, which
//! derives from the replay tick) and a hash of the particle's index, then
//! push it into `FxBuffer`. Pausing freezes the clock and seeking lands on
//! the same particles a straight playthrough would show, so a screenshot at
//! a tick is the same on every run.
//!
//! `build_meshes` turns the buffer into two meshes after the camera is
//! placed: camera-facing quads for the world particles and ground-conforming
//! patches for the decals. Both use one premultiplied-alpha material over
//! the atlas, so a particle's `glow` picks between alpha blending (0) and
//! pure additive light (1) without a second draw. Colors may exceed 1 so
//! that emissive sparks reach the bloom threshold of an HDR camera. Nothing
//! here needs compute shaders or storage buffers, so WebGL2 draws it too.

use bevy::asset::RenderAssetUsages;
use bevy::camera::primitives::Aabb;
use bevy::camera::visibility::{NoFrustumCulling, RenderLayers};
use bevy::image::ImageSampler;
use bevy::light::{NotShadowCaster, NotShadowReceiver};
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::prelude::*;

use crate::art::iso_surface::visible_ground_height;
use crate::art::regions::{self, Region};
use crate::camera::IsoCamera;
use crate::overlay_fog::FogView;
use crate::replay::ReplayRes;

use super::atlas::Cell;

/// One particle for this frame.
#[derive(Clone, Copy, Debug)]
pub struct Particle {
    pub pos: Vec3,
    /// World-space width and height.
    pub size: Vec2,
    /// Rotation about the view axis, radians.
    pub spin: f32,
    /// Linear color; values above 1 bloom.
    pub color: LinearRgba,
    /// 0 blends over the scene, 1 adds light.
    pub glow: f32,
    pub cell: Cell,
    /// When set, the quad stretches along this world direction (sparks and
    /// streaks) instead of facing the camera squarely.
    pub stretch: Option<Vec3>,
    /// Thin out near actors, so steam never swallows a scientist.
    pub clear_of_actors: bool,
}

impl Particle {
    pub fn new(pos: Vec3, size: f32, color: LinearRgba, cell: Cell) -> Self {
        Particle {
            pos,
            size: Vec2::splat(size),
            spin: 0.0,
            color,
            glow: 0.0,
            cell,
            stretch: None,
            clear_of_actors: false,
        }
    }

    pub fn clear_of_actors(mut self) -> Self {
        self.clear_of_actors = true;
        self
    }

    pub fn glow(mut self, glow: f32) -> Self {
        self.glow = glow;
        self
    }

    pub fn spin(mut self, spin: f32) -> Self {
        self.spin = spin;
        self
    }

    pub fn stretched(mut self, direction: Vec3, length: f32) -> Self {
        self.stretch = Some(direction);
        self.size.y = length;
        self
    }
}

/// A flat mark on the ground: a blob shadow, a ring, a telegraph.
#[derive(Clone, Copy, Debug)]
pub struct Decal {
    pub center: Vec2,
    pub radius: f32,
    pub rotation: f32,
    pub color: LinearRgba,
    pub glow: f32,
    pub cell: Cell,
    /// Lift above the sampled ground, world units.
    pub lift: f32,
    /// Only the rim is drawn, close to the ground, so the mark leaves the
    /// feet of whatever stands inside it alone.
    pub hollow: bool,
}

impl Decal {
    pub fn new(center: Vec2, radius: f32, color: LinearRgba, cell: Cell) -> Self {
        Decal {
            center,
            radius,
            rotation: 0.0,
            color,
            glow: 0.0,
            cell,
            lift: 0.35,
            hollow: false,
        }
    }
}

/// What the emitters produced this frame. Cleared by `clear_buffer`.
#[derive(Resource, Default)]
pub struct FxBuffer {
    pub particles: Vec<Particle>,
    pub decals: Vec<Decal>,
    /// Actors this view shows, for particles that keep clear of them.
    pub actors: Vec<Clearance>,
}

/// Room a clear-of-actors particle keeps around one actor.
#[derive(Clone, Copy, Debug)]
pub struct Clearance {
    pub at: Vec3,
    /// Horizontal reach.
    pub radius: f32,
    /// Only particles above this height thin: a hovering leviathan clears
    /// its wings, not the vent column rising beneath it.
    pub above: f32,
    /// The share of its alpha a particle keeps at the center.
    pub keep: f32,
}

/// A scientist's clearance: 1.5 su. A leviathan's covers its wingspan.
pub const ACTOR_CLEARANCE: f32 = 1.5 * 18.6;
pub const LEVIATHAN_CLEARANCE: f32 = 48.0 * crate::art::iso_world::LEVIATHAN_SIZE;
/// Inside a scientist's clearance a clear-of-actors particle fades to this
/// share of its alpha at the center. A leviathan keeps more: its vent's
/// plume should read around its wings, as long as the wings stay solid.
pub const NEAR_ACTOR_ALPHA: f32 = 0.3;
pub const NEAR_LEVIATHAN_ALPHA: f32 = 0.6;

/// The alpha factor for a clear-of-actors particle at `p`.
fn actor_clearance(p: Vec3, actors: &[Clearance]) -> f32 {
    actors.iter().fold(1.0f32, |f, c| {
        // Fade in over a few units below the floor of the clearance.
        let high = ((p.y - c.above) / 6.0 + 1.0).clamp(0.0, 1.0);
        let d = Vec2::new(p.x - c.at.x, p.z - c.at.z).length();
        let near = (d / c.radius).clamp(0.0, 1.0);
        let thinned = c.keep + (1.0 - c.keep) * near * near;
        f.min(1.0 + (thinned - 1.0) * high)
    })
}

/// In first person a broad particle (steam, smoke, dust) thins as it
/// nears the eye, so a vent the eye kneels beside does not fill the frame
/// with one puff: it keeps `NEAR_EYE_KEEP` of its alpha at the eye and all
/// of it from `NEAR_EYE_CLEAR` units. Small ones (sparks, snow) do not.
const NEAR_EYE_CLEAR: f32 = 14.0;
const NEAR_EYE_KEEP: f32 = 0.1;
pub(super) const NEAR_EYE_BROAD: f32 = 2.0;

fn near_eye(p: Vec3, size: Vec2, eye: Vec3) -> f32 {
    if size.max_element() < NEAR_EYE_BROAD {
        return 1.0;
    }
    let d = ((p.distance(eye) - size.max_element() * 0.5) / NEAR_EYE_CLEAR).clamp(0.0, 1.0);
    NEAR_EYE_KEEP + (1.0 - NEAR_EYE_KEEP) * d * d * (3.0 - 2.0 * d)
}

#[derive(Component, Clone, Copy, PartialEq, Eq)]
pub(super) enum Batch {
    Particles,
    Decals,
}

#[derive(Resource)]
pub(super) struct FxMeshes {
    particles: Handle<Mesh>,
    decals: Handle<Mesh>,
}

/// Deterministic 32-bit hash to [0, 1).
pub fn hash(mut n: u32) -> f32 {
    n ^= n >> 16;
    n = n.wrapping_mul(0x7feb_352d);
    n ^= n >> 15;
    n = n.wrapping_mul(0x846c_a68b);
    n ^= n >> 16;
    (n >> 8) as f32 / (1u32 << 24) as f32
}

/// A hash of several keys, to [0, 1).
pub fn hash3(a: u32, b: u32, c: u32) -> f32 {
    hash(a.wrapping_mul(0x9e37_79b9) ^ b.wrapping_mul(0x85eb_ca6b) ^ c.wrapping_mul(0xc2b2_ae35))
}

/// The art bible's per-emitter particle cap.
pub const MAX_PER_EMITTER: i64 = 256;

/// Visit every particle of a steady stream alive at time `t`: `rate` a
/// second, each living `life` seconds. The callback gets the particle's
/// index (a stable seed) and its age in [0, 1). Stateless: the same `t`
/// always yields the same particles.
pub fn stream(rate: f32, life: f32, t: f32, mut visit: impl FnMut(u32, f32)) {
    if rate <= 0.0 || life <= 0.0 {
        return;
    }
    let last = (t * rate).floor() as i64;
    // At most `MAX_PER_EMITTER` alive, the newest kept.
    let first = (((t - life) * rate).ceil().max(0.0) as i64).max(last - MAX_PER_EMITTER + 1);
    for i in first..=last {
        let birth = i as f32 / rate;
        let age = (t - birth) / life;
        if (0.0..1.0).contains(&age) {
            visit(i as u32, age);
        }
    }
}

/// Premultiply straight alpha and brighten the atlas's white shapes
/// into a premultiplied texture, so a particle's own color decides between
/// blending and adding light.
fn premultiply(image: &mut Image) {
    let Some(data) = image.data.as_mut() else {
        return;
    };
    for px in data.as_chunks_mut::<4>().0 {
        let a = px[3] as u32;
        for c in &mut px[..3] {
            *c = ((*c as u32 * a + 127) / 255) as u8;
        }
    }
}

pub(super) fn atlas_image() -> Image {
    let mut image = Image::from_buffer(
        include_bytes!("../../assets/fx/fx_atlas.png"),
        bevy::image::ImageType::Extension("png"),
        bevy::image::CompressedImageFormats::NONE,
        // The shapes are coverage masks, not colors: sample them linearly.
        false,
        ImageSampler::linear(),
        RenderAssetUsages::RENDER_WORLD,
    )
    .expect("the bundled fx atlas decodes");
    fade_ring_edges(&mut image);
    premultiply(&mut image);
    image
}

/// The shock ring cell's soft outer flank runs to the cell's border, so a
/// glowing ring showed the straight edges of its quad as a pale card.
/// Fade its coverage to zero well inside the cell, by distance from the
/// cell's center (r = 1 at the edge's middle): full to 0.84, none past 0.94.
fn fade_ring_edges(image: &mut Image) {
    let width = image.width() as usize;
    let Some(data) = image.data.as_mut() else {
        return;
    };
    let [u0, v0, u1, v1] = crate::fx::atlas::SHOCK_RING.uv();
    let span = |a: f32, b: f32| {
        (
            (a * width as f32) as usize,
            (b * width as f32).ceil() as usize,
        )
    };
    let (x0, x1) = span(u0, u1);
    let (y0, y1) = span(v0, v1);
    let center = Vec2::new((x0 + x1) as f32, (y0 + y1) as f32) * 0.5;
    let half = (x1 - x0) as f32 * 0.5;
    for y in y0..y1.min(width) {
        for x in x0..x1.min(width) {
            let r = (Vec2::new(x as f32 + 0.5, y as f32 + 0.5) - center).length() / half;
            let t = ((0.94 - r) / 0.1).clamp(0.0, 1.0);
            let keep = t * t * (3.0 - 2.0 * t);
            let a = &mut data[(y * width + x) * 4 + 3];
            *a = (*a as f32 * keep).round() as u8;
        }
    }
}

fn empty_mesh() -> Mesh {
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, vec![[0.0f32; 3]; 3]);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0f32, 1.0, 0.0]; 3]);
    mesh.insert_attribute(Mesh::ATTRIBUTE_UV_0, vec![[0.0f32; 2]; 3]);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, vec![[0.0f32; 4]; 3]);
    mesh.insert_indices(Indices::U32(vec![0, 1, 2]));
    mesh
}

pub(super) fn spawn_batches(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut images: ResMut<Assets<Image>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    let atlas = images.add(atlas_image());
    let particles = meshes.add(empty_mesh());
    let decals = meshes.add(empty_mesh());
    let particle_material = materials.add(StandardMaterial {
        base_color: Color::WHITE,
        base_color_texture: Some(atlas.clone()),
        alpha_mode: AlphaMode::Premultiplied,
        unlit: true,
        double_sided: true,
        cull_mode: None,
        // Distance fog adds its color to every fragment, transparent texels
        // included, which would show each quad's square outline.
        fog_enabled: false,
        ..default()
    });
    let decal_material = materials.add(StandardMaterial {
        base_color: Color::WHITE,
        base_color_texture: Some(atlas),
        alpha_mode: AlphaMode::Premultiplied,
        unlit: true,
        double_sided: true,
        cull_mode: None,
        // A small pull toward the camera keeps the terrain they follow from
        // poking through them; a larger one painted them over the station.
        depth_bias: 4.0,
        fog_enabled: false,
        ..default()
    });
    for (batch, mesh, material) in [
        (Batch::Decals, decals.clone(), decal_material),
        (Batch::Particles, particles.clone(), particle_material),
    ] {
        commands.spawn((
            DespawnOnExit(crate::live::ViewState::Ready),
            batch,
            Mesh3d(mesh),
            MeshMaterial3d(material),
            RenderLayers::layer(0),
            Transform::default(),
            Visibility::Hidden,
            NoFrustumCulling,
            NotShadowCaster,
            NotShadowReceiver,
        ));
    }
    commands.insert_resource(FxMeshes { particles, decals });
}

pub(super) fn clear_buffer(mut buffer: ResMut<FxBuffer>) {
    buffer.particles.clear();
    buffer.decals.clear();
    buffer.actors.clear();
}

#[derive(Default)]
struct Arrays {
    positions: Vec<[f32; 3]>,
    uvs: Vec<[f32; 2]>,
    colors: Vec<[f32; 4]>,
    indices: Vec<u32>,
}

impl Arrays {
    fn premultiplied(color: LinearRgba, glow: f32) -> [f32; 4] {
        let a = color.alpha.clamp(0.0, 1.0);
        [
            color.red * a,
            color.green * a,
            color.blue * a,
            a * (1.0 - glow.clamp(0.0, 1.0)),
        ]
    }

    /// Write the arrays into `mesh`, with two unindexed sentinel vertices
    /// that pin its bounding box to a fixed center. The transparent phase
    /// sorts by that center plus the material's depth bias; a center that
    /// moved with the particles let the two batches swap draw order from
    /// run to run, so a capture was not reproducible where they overlap.
    fn into_mesh(mut self, mesh: &mut Mesh) {
        for sentinel in [Vec3::splat(-SENTINEL), Vec3::splat(SENTINEL)] {
            self.positions.push(sentinel.to_array());
            self.uvs.push([0.0, 0.0]);
            self.colors.push([0.0; 4]);
        }
        let n = self.positions.len();
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0f32, 1.0, 0.0]; n]);
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_UV_0, self.uvs);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
        mesh.insert_indices(Indices::U32(self.indices));
    }
}

/// The sentinel vertices' distance from the origin along each axis.
const SENTINEL: f32 = 1.0e4;

/// Grid cells per decal side: enough to follow the terrain's relief.
const DECAL_GRID: usize = 6;

/// Build both meshes from the buffer. Runs after the iso camera is placed
/// for this frame, so billboards face the camera that draws them.
#[allow(clippy::too_many_arguments)]
pub(super) fn build_meshes(
    mut buffer: ResMut<FxBuffer>,
    handles: Option<Res<FxMeshes>>,
    replay: Option<Res<ReplayRes>>,
    fog: Option<Res<FogView>>,
    camera: Query<&Transform, With<IsoCamera>>,
    rig: Option<Res<crate::camera::CameraRig>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut batches: Query<(&Batch, &mut Visibility, Option<&mut Aabb>)>,
) {
    let ego = rig.is_some_and(|r| r.mode.is_ego());
    let (Some(handles), Some(replay), Some(fog)) = (handles, replay, fog) else {
        return;
    };
    let Ok(camera) = camera.single() else {
        return;
    };
    let right = camera.right().as_vec3();
    let up = camera.up().as_vec3();
    let forward = camera.forward().as_vec3();

    // Back to front along the view axis, so blended smoke layers correctly.
    buffer
        .particles
        .sort_by(|a, b| a.pos.dot(forward).total_cmp(&b.pos.dot(forward)).reverse());
    let mut arrays = Arrays::default();
    for p in &buffer.particles {
        let mut p = *p;
        if p.clear_of_actors {
            p.color.alpha *= actor_clearance(p.pos, &buffer.actors);
        }
        if ego {
            p.color.alpha *= near_eye(p.pos, p.size, camera.translation);
        }
        if p.color.alpha <= 0.002 {
            continue;
        }
        let (axis_x, axis_y) = match p.stretch {
            Some(dir) => {
                // Stretch along the screen projection of `dir`.
                let screen = Vec2::new(dir.dot(right), dir.dot(up));
                let along = screen.try_normalize().unwrap_or(Vec2::Y);
                let y = right * along.x + up * along.y;
                let x = right * along.y - up * along.x;
                (x, y)
            }
            None => {
                let (s, c) = p.spin.sin_cos();
                (right * c + up * s, up * c - right * s)
            }
        };
        let hx = axis_x * p.size.x * 0.5;
        let hy = axis_y * p.size.y * 0.5;
        let base = arrays.positions.len() as u32;
        for corner in [
            p.pos - hx - hy,
            p.pos + hx - hy,
            p.pos + hx + hy,
            p.pos - hx + hy,
        ] {
            arrays.positions.push(corner.to_array());
        }
        let [u0, v0, u1, v1] = p.cell.uv();
        arrays
            .uvs
            .extend_from_slice(&[[u0, v1], [u1, v1], [u1, v0], [u0, v0]]);
        let color = Arrays::premultiplied(p.color, p.glow);
        arrays.colors.extend_from_slice(&[color; 4]);
        arrays
            .indices
            .extend_from_slice(&[base, base + 1, base + 2, base, base + 2, base + 3]);
    }
    let particle_count = arrays.indices.len();
    if let Some(mut mesh) = meshes.get_mut(&handles.particles) {
        arrays.into_mesh(&mut mesh);
    }

    let known: Vec<Region> = if buffer.decals.is_empty() {
        Vec::new()
    } else {
        regions::regions(&replay)
            .into_iter()
            .filter(|r| regions::region_known(&fog, r.zone))
            .collect()
    };
    let mut arrays = Arrays::default();
    for d in &buffer.decals {
        if d.color.alpha <= 0.002 {
            continue;
        }
        let [u0, v0, u1, v1] = d.cell.uv();
        let color = Arrays::premultiplied(d.color, d.glow);
        let base = arrays.positions.len() as u32;
        let (s, c) = d.rotation.sin_cos();
        // Finer grids for wide marks, so they follow ridges and hollows.
        let n = if d.hollow {
            24
        } else {
            ((d.radius / 3.0) as usize).clamp(DECAL_GRID, 24)
        };
        let rise = if d.hollow { 0.0 } else { d.radius * 0.03 };
        for row in 0..=n {
            for col in 0..=n {
                let fu = col as f32 / n as f32;
                let fv = row as f32 / n as f32;
                let local = Vec2::new(fu * 2.0 - 1.0, fv * 2.0 - 1.0) * d.radius;
                let p = d.center + Vec2::new(local.x * c - local.y * s, local.x * s + local.y * c);
                let h = visible_ground_height(p, &known, &replay) + d.lift + rise;
                arrays.positions.push([p.x, h, p.y]);
                arrays.uvs.push([u0 + (u1 - u0) * fu, v0 + (v1 - v0) * fv]);
                let shown = if d.hollow {
                    ((local.length() / d.radius - 0.62) / 0.12).clamp(0.0, 1.0)
                } else {
                    1.0
                };
                arrays.colors.push(color.map(|c| c * shown));
            }
        }
        let stride = (n + 1) as u32;
        for row in 0..n as u32 {
            for col in 0..n as u32 {
                let a = base + row * stride + col;
                let b = a + 1;
                let c = a + stride;
                let d = c + 1;
                arrays.indices.extend_from_slice(&[a, c, b, b, c, d]);
            }
        }
    }
    let decal_count = arrays.indices.len();
    if let Some(mut mesh) = meshes.get_mut(&handles.decals) {
        arrays.into_mesh(&mut mesh);
    }
    for (batch, mut visibility, aabb) in &mut batches {
        let count = match batch {
            Batch::Particles => particle_count,
            Batch::Decals => decal_count,
        };
        *visibility = if count > 0 {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        // Frustum culling is off; keep any stale bounds from hiding it.
        if let Some(mut aabb) = aabb {
            *aabb = Aabb::from_min_max(Vec3::splat(-1.0e5), Vec3::splat(1.0e5));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_stream_is_a_function_of_time() {
        let collect = |t: f32| {
            let mut out = Vec::new();
            stream(4.0, 1.5, t, |i, age| out.push((i, age)));
            out
        };
        let a = collect(10.0);
        let b = collect(10.0);
        assert_eq!(a, b);
        // Rate times life particles are alive, give or take one.
        assert!((5..=7).contains(&a.len()));
        assert!(a.iter().all(|(_, age)| (0.0..1.0).contains(age)));
        // Nothing before time zero.
        assert!(collect(-1.0).is_empty());
    }

    #[test]
    fn hash_is_in_unit_range() {
        for n in 0..10_000 {
            let h = hash(n);
            assert!((0.0..1.0).contains(&h));
        }
    }

    #[test]
    fn a_batch_mesh_sorts_from_a_fixed_center() {
        use bevy::camera::primitives::MeshAabb;
        let centers: Vec<Vec3> = [vec![[3.0f32, 4.0, 5.0]], vec![[-80.0, 2.0, 60.0]; 4]]
            .into_iter()
            .map(|positions| {
                let n = positions.len();
                let arrays = Arrays {
                    positions,
                    uvs: vec![[0.0; 2]; n],
                    colors: vec![[1.0; 4]; n],
                    indices: vec![0, 0, 0],
                };
                let mut mesh = empty_mesh();
                arrays.into_mesh(&mut mesh);
                mesh.get_aabb().unwrap().center.into()
            })
            .collect();
        assert_eq!(centers[0], Vec3::ZERO);
        assert_eq!(centers[1], Vec3::ZERO);
    }

    #[test]
    fn the_shock_ring_fades_out_inside_its_cell() {
        let image = atlas_image();
        let width = image.width() as usize;
        let data = image.data.as_ref().unwrap();
        let [u0, v0, u1, v1] = crate::fx::atlas::SHOCK_RING.uv();
        let (x0, x1) = ((u0 * width as f32) as usize, (u1 * width as f32) as usize);
        let (y0, y1) = ((v0 * width as f32) as usize, (v1 * width as f32) as usize);
        let alpha = |x: usize, y: usize| data[(y * width + x) * 4 + 3];
        let (cx, cy) = ((x0 + x1) / 2, (y0 + y1) / 2);
        // Nothing on the border, nothing just inside it, and the ring
        // itself still there.
        for k in x0..=x1 {
            assert_eq!(alpha(k, y0), 0);
            assert_eq!(alpha(k, y1), 0);
            assert_eq!(alpha(x0, k - x0 + y0), 0);
            assert_eq!(alpha(x1, k - x0 + y0), 0);
        }
        let inside = (x1 - x0) * 3 / 100;
        assert_eq!(alpha(x0 + inside, cy), 0, "a margin inside the edge");
        let ring = cx + ((x1 - x0) as f32 * 0.5 * 0.82) as usize;
        assert!(alpha(ring, cy) > 200, "the ring stays: {}", alpha(ring, cy));
    }

    #[test]
    fn premultiplied_glow_drops_coverage() {
        let c = Arrays::premultiplied(LinearRgba::new(2.0, 1.0, 0.5, 0.5), 1.0);
        assert_eq!(c, [1.0, 0.5, 0.25, 0.0]);
        let c = Arrays::premultiplied(LinearRgba::new(1.0, 1.0, 1.0, 0.5), 0.0);
        assert_eq!(c[3], 0.5);
    }
}
