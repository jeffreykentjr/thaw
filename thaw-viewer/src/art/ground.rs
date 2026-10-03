//! The ground layer of the art theme (art_design.md sections 1.2 to 1.4
//! and 1.10): frozen ground, slush, soil and moss from the thaw field,
//! bioluminescent specks where the biosphere is active, flood water with
//! ripple lines, flooded routes as water bands, the thaw front as a
//! meltwater rim on the 0.3 contour (a fainter one on 0.7), the station's
//! warm light, the fog and analysis dim, and the fade into the night at the
//! map edge.
//!
//! The ground is one quad drawn by a fragment shader (`ground.wgsl`). The
//! CPU bakes a small noise texture once at load and, every frame, fills a
//! uniform block: the thaw scalar, the zones' levels and terrain, the
//! flooded routes and the fog factors. It does no per-texel work.
//!
//! The thaw field: the sim raises each zone's level by
//! `sum_c intensity_c / (1 + 0.01 d_c) * rate(t)` every tick
//! (`advance_thaw`), capped at 1, so at any tick
//! `level(p) = min(1, init(p) + g(p) * S(t))` with one scalar S shared by
//! every zone. S is solved from the zones below the cap against each zone's
//! start level from the header (review R1), so a recording that starts late
//! draws the same field as one that starts at tick 0. The field is exact at
//! every zone center; between centers it is the sim's formula with the start
//! level interpolated. Without thaw centers (replay.json files) the zone
//! levels are interpolated instead.

use bevy::asset::{RenderAssetUsages, uuid_handle};
use bevy::image::ImageSampler;
use bevy::prelude::*;
use bevy::render::render_resource::{
    AsBindGroup, Extent3d, ShaderType, TextureDimension, TextureFormat,
};
use bevy::shader::{Shader, ShaderRef};
use bevy::sprite_render::{Material2d, Material2dPlugin};

use crate::focus::Layers;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};

use super::tokens as tok;

pub const MAX_CENTERS: usize = 8;
// The block remains below WebGL2's 16 KiB minimum uniform-buffer capacity.
// Creator generation caps worlds here; IDs do not index these arrays.
pub const MAX_ZONES: usize = 128;
pub const MAX_ROUTES: usize = 256;

pub fn check_capacity(zones: usize, routes: usize, centers: usize) -> Result<(), String> {
    if zones > MAX_ZONES || routes > MAX_ROUTES || centers > MAX_CENTERS {
        return Err(format!(
            "viewer supports at most {MAX_ZONES} zones, {MAX_ROUTES} routes, and {MAX_CENTERS} thaw centers; received {zones}, {routes}, {centers}"
        ));
    }
    Ok(())
}

/// World units per noise texel.
const TEXEL: f32 = 1.25;
/// Radius of the disc a flood or overgrowth paints around its zone.
const ZONE_PAINT_RADIUS: f32 = 30.0;
/// Ground brightness with an analysis layer on (art_design.md rule 4).
const ANALYSIS_DIM: f32 = 0.78;

const GROUND_SHADER: Handle<Shader> = uuid_handle!("5b0c1f2e-7a43-4c8e-9a51-3f6d2b8e41a7");

/// The uniform block of `ground.wgsl`. Field order and sizes match the
/// shader's `Ground` struct.
#[derive(ShaderType, Clone, Debug, PartialEq)]
pub struct GroundUniform {
    pub frame: Vec4,
    pub thaw: Vec4,
    pub look: Vec4,
    pub station: Vec4,
    pub extra: Vec4,
    pub centers: [Vec4; MAX_CENTERS],
    pub zones: [Vec4; MAX_ZONES],
    pub zone_state: [Vec4; MAX_ZONES],
    pub routes: [Vec4; MAX_ROUTES],
    pub route_state: [Vec4; MAX_ROUTES / 4],
    /// Per zone: biome, region radius, depletion, plague wither
    /// (`regions.rs`).
    pub zone_look: [Vec4; MAX_ZONES],
}

impl Default for GroundUniform {
    fn default() -> Self {
        GroundUniform {
            frame: Vec4::ZERO,
            thaw: Vec4::ZERO,
            look: Vec4::new(1.0, 0.0, 1.0, 0.0),
            station: Vec4::ZERO,
            extra: Vec4::ZERO,
            centers: [Vec4::ZERO; MAX_CENTERS],
            zones: [Vec4::ZERO; MAX_ZONES],
            zone_state: [Vec4::ZERO; MAX_ZONES],
            routes: [Vec4::ZERO; MAX_ROUTES],
            route_state: [Vec4::ZERO; MAX_ROUTES / 4],
            zone_look: [Vec4::new(-1.0, 1.0, 0.0, 0.0); MAX_ZONES],
        }
    }
}

#[derive(Asset, TypePath, AsBindGroup, Clone, Debug)]
pub struct GroundMaterial {
    #[uniform(0)]
    pub u: GroundUniform,
    #[texture(1)]
    #[sampler(2)]
    pub noise: Handle<Image>,
}

impl Material2d for GroundMaterial {
    fn fragment_shader() -> ShaderRef {
        ShaderRef::Handle(GROUND_SHADER)
    }
}

/// Register the ground material and its shader, compiled in so the web
/// build fetches nothing.
pub fn register(app: &mut App) {
    app.add_plugins(Material2dPlugin::<GroundMaterial>::default());
    crate::asset_source::internal_shader(
        app,
        GROUND_SHADER,
        "src/art/ground.wgsl",
        crate::asset_source::embed_str!("src/art/ground.wgsl"),
    );
}

/// The ground quad and its material.
#[derive(Component)]
pub struct Ground(Handle<GroundMaterial>);

fn hash(x: i32, y: i32, seed: u32) -> f32 {
    let mut h = (x as u32).wrapping_mul(374_761_393)
        ^ (y as u32).wrapping_mul(668_265_263)
        ^ seed.wrapping_mul(2_246_822_519);
    h = (h ^ (h >> 13)).wrapping_mul(1_274_126_177);
    h ^= h >> 16;
    (h & 0xffff) as f32 / 65535.0
}

fn value_noise(p: Vec2, seed: u32) -> f32 {
    let i = p.floor();
    let f = p - i;
    let s = f * f * (Vec2::splat(3.0) - 2.0 * f);
    let (x, y) = (i.x as i32, i.y as i32);
    let a = hash(x, y, seed);
    let b = hash(x + 1, y, seed);
    let c = hash(x, y + 1, seed);
    let d = hash(x + 1, y + 1, seed);
    let top = a + (b - a) * s.x;
    let bottom = c + (d - c) * s.x;
    top + (bottom - top) * s.y
}

fn fbm(p: Vec2, seed: u32) -> f32 {
    0.55 * value_noise(p / 14.0, seed)
        + 0.3 * value_noise(p / 5.0, seed + 1)
        + 0.15 * value_noise(p / 2.0, seed + 2)
}

/// The sim's thaw gain at `p`: the sum over centers of
/// `intensity / (1 + 0.01 d)`, with `d` at least 1 (`advance_thaw`).
pub fn thaw_gain(p: Vec2, centers: &[[f32; 3]]) -> f32 {
    centers
        .iter()
        .map(|c| {
            let d = p.distance(Vec2::new(c[0], c[1])).max(1.0);
            c[2] / (1.0 + d * 0.01)
        })
        .sum()
}

/// What the field needs besides the position: the thaw centers, and per
/// zone its position, start level and level now.
#[cfg(test)]
pub struct FieldInputs<'a> {
    pub centers: &'a [[f32; 3]],
    /// (position, start level, level now).
    pub zones: &'a [(Vec2, f32, f32)],
    pub s: Option<f32>,
}

/// The thaw level at `p`, as `ground.wgsl` computes it (kept in step with
/// the shader; the tests check this one).
#[cfg(test)]
pub fn field_at(p: Vec2, f: &FieldInputs) -> f32 {
    match f.s {
        Some(s) if !f.centers.is_empty() => {
            let (mut num, mut den) = (0.0, 0.0);
            for (c, init, _) in f.zones {
                let d2 = p.distance_squared(*c);
                let w = 1.0 / (d2 * d2 + 1e-6);
                num += w * init;
                den += w;
            }
            let init = if den > 0.0 { num / den } else { 0.0 };
            (init + thaw_gain(p, f.centers) * s).min(1.0)
        }
        _ => {
            let (mut num, mut den) = (0.0, 0.0);
            for (c, _, level) in f.zones {
                let w = 1.0 / (p.distance_squared(*c) + 400.0);
                num += w * level;
                den += w;
            }
            if den > 0.0 { num / den } else { 0.0 }
        }
    }
}

/// A zone's start level: the header's, else the first frame's (a
/// replay.json carries no header), else 0.
pub fn start_level(replay: &Replay, zone: u32) -> f32 {
    if let Some(v) = replay.episode.initial_thaw.get(&zone) {
        return *v;
    }
    replay
        .frames
        .first()
        .and_then(|f| f.zones.as_ref())
        .and_then(|zs| zs.iter().find(|z| z.id == zone))
        .map_or(0.0, |z| z.thaw)
}

/// The shared thaw scalar S at `tick`, solved from the zones below the
/// cap; None without thaw centers or zone levels.
pub fn thaw_scalar(replay: &Replay, tick: f32) -> Option<f32> {
    let centers = &replay.episode.thaw_centers;
    if centers.is_empty() {
        return None;
    }
    let now = replay.try_frame(tick)?.zones.as_ref()?;
    let mut below = Vec::new();
    let mut capped: f32 = 0.0;
    for z in &replay.map.zones {
        let Some(zf) = now.iter().find(|f| f.id == z.id) else {
            continue;
        };
        let init = start_level(replay, z.id);
        let g = thaw_gain(Vec2::new(z.x, z.y), centers);
        if g <= 0.0 {
            continue;
        }
        if zf.thaw < 0.999 {
            below.push((zf.thaw - init) / g);
        } else {
            capped = capped.max((1.0 - init) / g);
        }
    }
    if below.is_empty() {
        return Some(capped);
    }
    below.sort_by(f32::total_cmp);
    Some(below[below.len() / 2].max(0.0))
}

/// The field's inputs at `tick`.
pub fn field_inputs(replay: &Replay, tick: f32) -> (Vec<(Vec2, f32, f32)>, Option<f32>) {
    let frame_zones = replay.try_frame(tick).and_then(|f| f.zones.as_ref());
    let zones = replay
        .map
        .zones
        .iter()
        .map(|z| {
            let level = frame_zones
                .and_then(|zs| zs.iter().find(|f| f.id == z.id))
                .map_or(0.0, |f| f.thaw);
            (Vec2::new(z.x, z.y), start_level(replay, z.id), level)
        })
        .collect();
    (zones, thaw_scalar(replay, tick))
}

/// The quad's extent: the zones' bounds plus a margin that fades to night.
fn extent(replay: &Replay) -> (Vec2, Vec2, f32) {
    let mut min = Vec2::splat(f32::MAX);
    let mut max = Vec2::splat(f32::MIN);
    for z in &replay.map.zones {
        min = min.min(Vec2::new(z.x, z.y));
        max = max.max(Vec2::new(z.x, z.y));
    }
    if min.x > max.x {
        min = Vec2::splat(-100.0);
        max = Vec2::splat(100.0);
    }
    let margin = (max - min).max_element() * 0.45 + 60.0;
    let origin = min - Vec2::splat(margin);
    let size = max - min + Vec2::splat(2.0 * margin);
    (origin, size, margin)
}

/// Bake the noise texture: detail, specks and clumps in R, G and B.
fn noise_image(origin: Vec2, size: Vec2) -> Image {
    let w = (size.x / TEXEL).ceil() as usize;
    let h = (size.y / TEXEL).ceil() as usize;
    let mut data = vec![0u8; w * h * 4];
    for row in 0..h {
        // Image rows run top to bottom; world y runs up.
        let y = origin.y + size.y - (row as f32 + 0.5) * TEXEL;
        for col in 0..w {
            let p = Vec2::new(origin.x + (col as f32 + 0.5) * TEXEL, y);
            let o = (row * w + col) * 4;
            let byte = |v: f32| (v.clamp(0.0, 1.0) * 255.0).round() as u8;
            data[o] = byte(fbm(p, 7));
            data[o + 1] = byte(value_noise(p / 1.6, 31));
            data[o + 2] = byte(0.65 * value_noise(p / 34.0, 53) + 0.35 * value_noise(p / 11.0, 59));
            data[o + 3] = 255;
        }
    }
    let mut image = Image::new(
        Extent3d {
            width: w as u32,
            height: h as u32,
            depth_or_array_layers: 1,
        },
        TextureDimension::D2,
        data,
        TextureFormat::Rgba8Unorm,
        RenderAssetUsages::RENDER_WORLD,
    );
    image.sampler = ImageSampler::linear();
    image
}

pub fn spawn_ground(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    mut images: ResMut<Assets<Image>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<GroundMaterial>>,
    mut clear: ResMut<ClearColor>,
) {
    if crate::palette::isometric() {
        return;
    }
    clear.0 = tok::NIGHT.color();
    let (origin, size, margin) = extent(&replay);
    let noise = images.add(noise_image(origin, size));
    let mut u = GroundUniform {
        frame: Vec4::new(origin.x, origin.y, size.x, size.y),
        extra: Vec4::new(margin, ZONE_PAINT_RADIUS, 0.0, 1.0),
        ..default()
    };
    let centers = &replay.episode.thaw_centers;
    if let Err(reason) = check_capacity(
        replay.map.zones.len(),
        replay.map.routes.len(),
        centers.len(),
    ) {
        error!("{reason}");
        return;
    }
    for (i, c) in centers.iter().take(MAX_CENTERS).enumerate() {
        u.centers[i] = Vec4::new(c[0], c[1], c[2], 0.0);
    }
    if let Some(o) = replay.map.zones.iter().find(|z| z.is_outpost) {
        u.station = Vec4::new(o.x, o.y, 1.0, 0.0);
    }
    for (i, r) in replay.map.routes.iter().take(MAX_ROUTES).enumerate() {
        u.routes[i] = Vec4::new(r.a[0], r.a[1], r.b[0], r.b[1]);
    }
    let material = materials.add(GroundMaterial { u, noise });
    commands.spawn((
        DespawnOnExit(crate::live::ViewState::Ready),
        Ground(material.clone()),
        Mesh2d(meshes.add(Rectangle::new(size.x, size.y))),
        MeshMaterial2d(material),
        Transform::from_translation((origin + size / 2.0).extend(-5.0)),
    ));
}

fn terrain_code(terrain: &str) -> f32 {
    match terrain {
        "flooded" => 1.0,
        "overgrown" => 2.0,
        _ => 0.0,
    }
}

/// Fill the uniform block from the frame at the playhead. The material is
/// touched only when a value changed, so a paused view uploads nothing.
#[allow(clippy::too_many_arguments)]
pub fn update_ground(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    layers: Res<Layers>,
    regions: Res<super::regions::Regions>,
    looks: Res<super::props::NodeLooks>,
    grow: Res<crate::camera::Grow>,
    ground: Query<&Ground>,
    mut materials: ResMut<Assets<GroundMaterial>>,
) {
    let Ok(ground) = ground.single() else {
        return;
    };
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let Some(current) = materials.get(&ground.0) else {
        return;
    };
    let mut u = current.u.clone();
    let (zones, s) = field_inputs(&replay, pb.tick);
    let n = zones.len().min(MAX_ZONES);
    u.thaw = Vec4::new(
        s.unwrap_or(0.0),
        if s.is_some() { 1.0 } else { 0.0 },
        replay.episode.thaw_centers.len().min(MAX_CENTERS) as f32,
        n as f32,
    );
    let frame_zones = frame.zones.as_ref();
    let mut floor: f32 = 1.0;
    for (i, (z, (pos, init, level))) in replay.map.zones.iter().zip(&zones).take(n).enumerate() {
        u.zones[i] = Vec4::new(pos.x, pos.y, *init, *level);
        let zf = frame_zones.and_then(|zs| zs.iter().find(|f| f.id == z.id));
        let fog_mult = if !fog.on {
            1.0
        } else {
            match (fog.zones.get(&z.id), fog.focus.is_some()) {
                (Some(FogState::Never), true) => 0.30,
                (Some(FogState::Remembered), true) => 0.62,
                (Some(FogState::Never), false) => 0.5,
                _ => 1.0,
            }
        };
        floor = floor.min(fog_mult);
        // The fog memory of the zone's region: 2 never seen (no biome), 1
        // remembered by the focused scientist (hatched).
        let memory = match (fog.on, fog.zones.get(&z.id), fog.focus.is_some()) {
            (true, Some(FogState::Never), _) => 2.0,
            (true, Some(FogState::Remembered), true) => 1.0,
            _ => 0.0,
        };
        u.zone_state[i] = Vec4::new(
            zf.map_or(0.0, |f| terrain_code(&f.terrain)),
            zf.map_or(0.0, |f| f.bio),
            fog_mult,
            memory,
        );
        if let Some(r) = regions.0.iter().find(|r| r.zone == z.id) {
            let (depletion, wither) = super::regions::zone_wear(&replay, &looks, z.id);
            u.zone_look[i] = Vec4::new(r.biome as u8 as f32, r.radius, depletion, wither);
        }
    }
    let analysis = fog.on || layers.messages || layers.decisions || layers.analysis;
    u.look = Vec4::new(
        if analysis { ANALYSIS_DIM } else { 1.0 },
        if fog.on { 1.0 } else { 0.0 },
        floor,
        pb.tick.floor(),
    );
    let routes = frame.routes.as_ref();
    let mut count = 0;
    for (i, r) in replay.map.routes.iter().take(MAX_ROUTES).enumerate() {
        let flooded =
            r.id.and_then(|id| routes.and_then(|rs| rs.iter().find(|f| f.id == id)))
                .is_some_and(|f| f.terrain == "flooded");
        u.route_state[i / 4][i % 4] = if flooded { 1.0 } else { 0.0 };
        count = i + 1;
    }
    u.station.w = count as f32;
    // Weather runs on the playhead and holds still at high speed
    // (art_design.md section 4); marks sized in pixels grow with the zoom.
    let still = pb.playing && pb.speed() > crate::playback::PULSE_MAX_SPEED;
    u.extra.z = if still { 0.0 } else { pb.tick.floor() };
    u.extra.w = grow.0;
    if u.station.z > 0.0 {
        // Power down shrinks the station's light pool (section 1.5).
        u.station.z = if frame.power_ok == Some(false) {
            0.75
        } else {
            1.0
        };
    }
    if u != current.u
        && let Some(mut m) = materials.get_mut(&ground.0)
    {
        m.u = u;
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::adapter;

    #[test]
    fn gain_falls_with_distance() {
        let c = [[0.0, 0.0, 1.0]];
        assert!(thaw_gain(Vec2::ZERO, &c) > thaw_gain(Vec2::new(100.0, 0.0), &c));
        assert!((thaw_gain(Vec2::new(100.0, 0.0), &c) - 0.5).abs() < 1e-6);
    }

    #[test]
    fn noise_is_bounded() {
        for i in 0..200 {
            let v = fbm(Vec2::new(i as f32 * 3.7, i as f32 * -1.3), 7);
            assert!((0.0..=1.0).contains(&v));
        }
    }

    #[test]
    fn the_uniform_block_fits_webgl2() {
        // WebGL2 guarantees 16 KB per uniform block.
        assert!(GroundUniform::min_size().get() <= 16 * 1024);
    }

    /// The field at every zone center equals the frame's zone level, over
    /// every frame of a fixture (art_design.md section 5, ART-1).
    fn check_fixture(path: &str) {
        let bytes = std::fs::read(path).unwrap();
        let replay = adapter::replay_from_recording(&bytes).unwrap();
        assert!(
            !replay.episode.thaw_centers.is_empty(),
            "{path}: no centers"
        );
        let mut worst: f32 = 0.0;
        for f in &replay.frames {
            let tick = f.tick as f32;
            let (zones, s) = field_inputs(&replay, tick);
            let inputs = FieldInputs {
                centers: &replay.episode.thaw_centers,
                zones: &zones,
                s,
            };
            for (pos, _, level) in &zones {
                worst = worst.max((field_at(*pos, &inputs) - level).abs());
            }
        }
        println!("{path}: worst zone-center error {worst}");
        assert!(worst < 1e-3, "{path}: worst zone-center error {worst}");
    }

    #[test]
    fn the_field_is_exact_at_zone_centers_on_the_fixtures() {
        let dir = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/art_fixtures");
        check_fixture(&format!("{dir}/art_fauna.thawrec"));
        // Starts at tick 6000: S must be solved against the header's start
        // levels, not the first frame's (review R1).
        check_fixture(&format!("{dir}/art_thaw.thawrec"));
    }

    #[test]
    fn start_levels_between_zones_are_exact_at_centers() {
        let centers = [[0.0, 0.0, 1.0]];
        let zones = [
            (Vec2::new(0.0, 0.0), 0.0, 0.2),
            (Vec2::new(100.0, 0.0), 0.8, 1.0),
        ];
        let inputs = FieldInputs {
            centers: &centers,
            zones: &zones,
            s: Some(0.2),
        };
        // At the center the gain is 1 / 1.01 (d is at least 1).
        assert!((field_at(Vec2::ZERO, &inputs) - 0.2 / 1.01).abs() < 1e-4);
        assert!((field_at(Vec2::new(100.0, 0.0), &inputs) - 0.9).abs() < 1e-4);
    }
}

#[cfg(test)]
mod capacity_tests {
    use super::*;
    #[test]
    fn full_supported_map_fits_browser_uniform_limit_and_oversize_is_rejected() {
        assert!(check_capacity(128, 256, 8).is_ok());
        assert!(check_capacity(129, 1, 1).is_err());
        assert!(check_capacity(1, 257, 1).is_err());
        assert!(check_capacity(1, 1, 9).is_err());
        assert!(std::mem::size_of::<GroundUniform>() <= 16 * 1024);
    }
}
