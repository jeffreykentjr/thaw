//! Living cover on overgrown ground. A zone the view can see right now as
//! overgrown carries one low mat of overlapping pads draped over its terrain,
//! with a few taller folds as accents. The mat is ankle high, so feet, threat
//! rings and roads show above it. It leaves with the state, and a zone that is
//! out of sight or unknown gets nothing.
//!
//! The pads are hashed from the zone id, so seeking or replaying draws the
//! same growth.

use bevy::asset::{RenderAssetUsages, uuid_handle};
use bevy::camera::visibility::RenderLayers;
use bevy::light::NotShadowCaster;
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::pbr::{ExtendedMaterial, MaterialExtension};
use bevy::prelude::*;
use bevy::render::render_resource::AsBindGroup;
use bevy::shader::{Shader, ShaderRef};
use bevy::world_serialization::WorldAssetRoot;

use super::iso_world::{IsoAgent, IsoFauna, TerrainKnownKey, terrain_view};
use super::regions::{Biome, Region};
use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{MapData, ReplayRes};

const SCENE: &str = "embedded://mesh/thaw_overgrowth.glb";
/// The terrain kind `terrain_view` gives overgrown ground.
const OVERGROWN: u8 = 4;
/// Taller folds per zone, before roads, work and actors clear their share.
const ACCENTS: u32 = 130;
/// Nothing grows on a road's tread, and leaves thin out over the verge beside
/// it. The accents keep farther back.
const TREAD: f32 = 3.2;
const VERGE: f32 = 4.5;
const ROADSIDE: f32 = 10.0;
/// Around a resource only scattered flat leaves grow, enough to join the cover
/// on either side.
const WORK_SPACE: f32 = 10.0;
const WORK_COVER: f32 = 0.42;
/// How far the zone's border takes to thin from closed to bare.
const BORDER: f32 = 14.0;
/// The radius of each accent's body, where its edge must meet the ground.
const REACH: [f32; 2] = [5.6, 3.8];
/// The station's own ground stays clear.
const PRECINCT: f32 = 64.0;
/// The mat's extent in zone radii, vertex spacing, pad width and thickness.
/// Ring decals start 0.6 above the ground (`fx::decals`).
const EXTENT: f32 = 1.45;
const STEP: f32 = 0.6;
const PAD: f32 = 5.5;
const THICK: f32 = 0.5;
/// Viewer units one repeat of the tissue maps spans.
const TISSUE: f32 = 16.0;
/// Accents lie flat under anyone drawn standing on them: gone inside x,
/// whole again at y.
const TRODDEN_BY_HUNTER: Vec2 = Vec2::new(17.0, 25.0);
const TRODDEN: Vec2 = Vec2::new(8.0, 15.0);
/// How far a trodden accent sinks. Taller than any fold.
const SINK: f32 = 5.0;

/// Everything grown for the current state.
#[derive(Component)]
pub(crate) struct Growth;

/// An accent, at its height when nobody is near.
#[derive(Component)]
pub(crate) struct Overgrowth {
    top: f32,
}

#[derive(Clone, Copy, Debug, PartialEq)]
struct Mat {
    at: Vec2,
    yaw: f32,
    scale: f32,
    scene: u8,
}

pub(super) fn hash(zone: u32, k: u32, salt: u32) -> f32 {
    let mut h = zone.wrapping_mul(0x9e37_79b9)
        ^ k.wrapping_mul(0x7feb_352d)
        ^ salt.wrapping_mul(0x846c_a68b);
    h ^= h >> 16;
    h = h.wrapping_mul(0x7feb_352d);
    h ^= h >> 15;
    (h & 0xffff) as f32 / 65536.0
}

fn road_distance(p: Vec2, map: &MapData) -> f32 {
    map.routes
        .iter()
        .map(|route| {
            let a = Vec2::from_array(route.a);
            let d = Vec2::from_array(route.b) - a;
            let t = ((p - a).dot(d) / d.length_squared().max(0.01)).clamp(0.0, 1.0);
            p.distance(a + d * t)
        })
        .fold(f32::MAX, f32::min)
}

fn smooth(a: f32, b: f32, v: f32) -> f32 {
    let t = ((v - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Cover from a border's 0 to 1 ramp. Leaves show only above a cover of .5, so
/// nearly the whole ramp goes to thinning them.
fn thin(t: f32) -> f32 {
    if t < 0.08 {
        t / 0.16
    } else {
        0.5 + 0.5 * (t - 0.08) / 0.92
    }
}

/// Where one zone's growth may stand.
pub(super) struct Bed<'a> {
    pub region: &'a Region,
    pub map: &'a MapData,
    /// The drawn resource spots.
    pub work: &'a [Vec2],
    /// The station, when it is another zone.
    pub home: Option<Vec2>,
}

impl Bed<'_> {
    /// Cover at a point, 0 bare to 1 closed. The border wanders in lobes a few
    /// leaves wide, and the tissue map thins it leaf by leaf below 1.
    pub fn cover(&self, p: Vec2) -> f32 {
        let lobe = 1.6 * (p.x * 0.61 + 1.3 * (p.y * 0.37).sin()).sin()
            + 1.6 * (p.y * 0.53 + 1.7 * (p.x * 0.29).cos()).sin();
        let offset = p - self.region.center;
        let turn = offset.to_angle();
        let phase = hash(self.region.zone, 7, 7) * std::f32::consts::TAU;
        let wander = 0.07 * (3.0 * turn + phase).sin() + 0.04 * (7.0 * turn - 2.0 * phase).sin();
        let edge = self.region.radius * (EXTENT - 0.11 + wander);
        let mut cover = 1.0 - smooth(edge - BORDER, edge, offset.length() + lobe);
        cover *= smooth(
            TREAD,
            TREAD + VERGE,
            road_distance(p, self.map) + 0.6 * lobe.min(0.0),
        );
        for spot in self.work {
            let open = smooth(WORK_SPACE - 6.0, WORK_SPACE, spot.distance(p) + 0.6 * lobe);
            cover *= WORK_COVER + (1.0 - WORK_COVER) * open;
        }
        if let Some(home) = self.home {
            cover *= smooth(PRECINCT - 12.0, PRECINCT, home.distance(p) + lobe);
        } else if self.region.biome == Biome::Camp {
            let yard = self.region.radius * 0.8;
            cover *= smooth(yard, yard + 8.0, offset.length() + lobe);
        }
        thin(cover)
    }

    /// Whether a point is clear of the station's yard.
    pub fn outside_station(&self, p: Vec2) -> bool {
        match self.home {
            Some(home) => home.distance(p) > PRECINCT,
            None => {
                self.region.biome != Biome::Camp
                    || self.region.center.distance(p) > self.region.radius * 0.8 + 8.0
            }
        }
    }

    fn accents(&self) -> Vec<Mat> {
        let Region {
            zone,
            center,
            radius,
            ..
        } = *self.region;
        (0..ACCENTS)
            .filter_map(|k| {
                let share = (k as f32 + 0.5) / ACCENTS as f32;
                let turn = k as f32 * 2.399_963 + hash(zone, k, 1) * 0.9;
                let at = center + Vec2::from_angle(turn) * radius * 1.1 * share.sqrt();
                if self.cover(at) < 0.85 || road_distance(at, self.map) < ROADSIDE {
                    return None;
                }
                Some(Mat {
                    at,
                    yaw: hash(zone, k, 3) * std::f32::consts::TAU,
                    scale: 0.8 + 0.3 * hash(zone, k, 4),
                    scene: u8::from(hash(zone, k, 2) < 0.6),
                })
            })
            .collect()
    }
}

/// One pad of the mat at a point: its center's hash, how far the point is
/// from the seam with the next pad (0 at the seam), and the offset from the
/// pad's middle.
fn pad(p: Vec2) -> (f32, f32, Vec2) {
    let cell = (p / PAD).floor();
    let (mut near, mut next) = ((f32::MAX, 0.0, Vec2::ZERO), f32::MAX);
    for x in -1..=1 {
        for y in -1..=1 {
            let c = cell + Vec2::new(x as f32, y as f32);
            let (i, j) = (c.x as i32 as u32, c.y as i32 as u32);
            let jitter = Vec2::new(hash(i, j, 11), hash(i, j, 12)) * 0.7 + 0.15;
            let offset = p - (c + jitter) * PAD;
            let d = offset.length();
            if d < near.0 {
                next = near.0;
                near = (d, hash(i, j, 13), offset);
            } else {
                next = next.min(d);
            }
        }
    }
    (near.1, (next - near.0) / PAD, near.2)
}

/// The draped mat: thickness above the ground and color at a point.
fn tissue(p: Vec2, cover: f32) -> (f32, Vec3) {
    let (seed, seam, offset) = pad(p);
    let turn = seed * std::f32::consts::TAU;
    // Each pad leans, so its far lip rides over the neighbor's heel.
    let lean = (offset.dot(Vec2::from_angle(turn)) / PAD).clamp(-0.7, 0.7);
    let pleat = (offset.to_angle() * 6.0 + turn).cos() * smooth(0.6, 2.0, offset.length());
    let body = smooth(0.0, 0.28, seam);
    let rise = body * (0.62 + 0.45 * lean + 0.13 * pleat);
    // The last leaves lie on the soil, and the bare rim is under it.
    let y = THICK * (0.3 + 0.7 * rise.clamp(0.0, 1.0)) * smooth(0.6, 1.0, cover) + 0.03
        - 0.4 * (1.0 - smooth(0.0, 0.4, cover));
    // Multiplied by the tissue map, whose scales average about .7.
    let crease = Vec3::new(0.022, 0.050, 0.020);
    let back = Vec3::new(0.062, 0.165, 0.045);
    let crown = Vec3::new(0.200, 0.345, 0.085);
    let light = (0.45 + 0.55 * lean + 0.22 * pleat + 0.35 * (seed - 0.5)).clamp(0.0, 1.0);
    let color = crease.lerp(back.lerp(crown, light), smooth(0.02, 0.20, seam));
    (y, color)
}

/// Map coordinates for the tissue that keep a leaf's size on a steep face,
/// where a plan projection would stretch it. Each edge asks for its true
/// length, and a few relaxation sweeps share out what cannot fit.
fn lay_flat(grid: &[Vec3], row: usize, covers: &[f32]) -> Vec<Vec2> {
    let mut laid: Vec<Vec2> = grid.iter().map(|p| p.xz()).collect();
    let grown: Vec<usize> = (0..grid.len()).filter(|&k| covers[k] >= 0.05).collect();
    for _ in 0..90 {
        for &k in &grown {
            let (ix, iz) = (k % row, k / row);
            let (mut sum, mut count) = (Vec2::ZERO, 0.0);
            let mut ask = |other: usize, along: Vec2| {
                if covers[other] >= 0.05 {
                    sum += laid[other] + along * grid[k].distance(grid[other]);
                    count += 1.0;
                }
            };
            if ix > 0 {
                ask(k - 1, Vec2::X);
            }
            if ix + 1 < row {
                ask(k + 1, Vec2::NEG_X);
            }
            if iz > 0 {
                ask(k - row, Vec2::Y);
            }
            if iz + 1 < row {
                ask(k + row, Vec2::NEG_Y);
            }
            if count > 0.0 {
                let at = laid[k];
                laid[k] = at + (sum / count - at) * 1.7;
            }
        }
    }
    laid
}

/// One zone's cover, following `height`. None where nothing can grow.
fn cover_mesh(bed: &Bed, height: impl Fn(Vec2) -> f32) -> Option<Mesh> {
    let half = bed.region.radius * EXTENT;
    let cells = (2.0 * half / STEP).ceil() as usize;
    let origin = bed.region.center - Vec2::splat(half);
    let row = cells + 1;
    let at = |k: usize| origin + Vec2::new((k % row) as f32, (k / row) as f32) * STEP;
    let covers: Vec<f32> = (0..row * row).map(|k| bed.cover(at(k))).collect();
    let bare = |k: usize| covers[k] < 0.05;
    // Read the drawn ground only near the cover: it is the slow part.
    let ground: Vec<f32> = (0..row * row)
        .map(|k| {
            let (ix, iz) = (k % row, k / row);
            let near = (iz.saturating_sub(2)..=(iz + 2).min(cells))
                .any(|z| (ix.saturating_sub(2)..=(ix + 2).min(cells)).any(|x| !bare(z * row + x)));
            if near { height(at(k)) } else { f32::MIN }
        })
        .collect();
    // The terrain's ridges fall between vertices, so rest on the highest
    // neighbor's share rather than cutting through.
    let ground_at = |ix: usize, iz: usize| {
        let g = |x: usize, z: usize| ground[z.min(cells) * row + x.min(cells)];
        let here = g(ix, iz);
        let (w, e) = (g(ix.saturating_sub(1), iz), g(ix + 1, iz));
        let (n, s) = (g(ix, iz.saturating_sub(1)), g(ix, iz + 1));
        let ridge = here.max(0.5 * (w + e)).max(0.5 * (n + s));
        let slope = Vec2::new(e - w, s - n) / (2.0 * STEP);
        (ridge, (1.0 + slope.length_squared().min(3.0)).sqrt())
    };
    let mut grid = Vec::with_capacity(row * row);
    let mut tones = Vec::with_capacity(row * row);
    for iz in 0..row {
        for ix in 0..row {
            let p = origin + Vec2::new(ix as f32, iz as f32) * STEP;
            let (y, tone) = tissue(p, covers[iz * row + ix]);
            // Thickness is measured off the slope, not straight up.
            let (ground, steep) = ground_at(ix, iz);
            grid.push(Vec3::new(p.x, ground + y * steep, p.y));
            tones.push(tone);
        }
    }
    let laid = lay_flat(&grid, row, &covers);
    let mut slots = vec![u32::MAX; row * row];
    let (mut positions, mut normals, mut colors) = (Vec::new(), Vec::new(), Vec::new());
    let (mut uvs, mut tangents) = (Vec::new(), Vec::new());
    let mut indices = Vec::new();
    let mut slot = |k: usize| {
        if slots[k] == u32::MAX {
            slots[k] = positions.len() as u32;
            let (ix, iz) = (k % row, k / row);
            let across =
                grid[iz * row + (ix + 1).min(cells)] - grid[iz * row + ix.saturating_sub(1)];
            let along =
                grid[(iz + 1).min(cells) * row + ix] - grid[iz.saturating_sub(1) * row + ix];
            positions.push(grid[k].to_array());
            normals.push(along.cross(across).normalize_or(Vec3::Y).to_array());
            uvs.push([laid[k].x / TISSUE, laid[k].y / TISSUE]);
            tangents.push(across.normalize_or(Vec3::X).extend(1.0).to_array());
            colors.push(tones[k].extend(covers[k]).to_array());
        }
        slots[k]
    };
    for iz in 0..cells {
        for ix in 0..cells {
            let [a, b, c, d] = [
                iz * row + ix,
                iz * row + ix + 1,
                (iz + 1) * row + ix,
                (iz + 1) * row + ix + 1,
            ];
            if [a, b, c, d].iter().all(|&k| bare(k)) {
                continue;
            }
            let [a, b, c, d] = [a, b, c, d].map(&mut slot);
            indices.extend_from_slice(&[a, c, b, b, c, d]);
        }
    }
    if indices.is_empty() {
        return None;
    }
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
    mesh.insert_attribute(Mesh::ATTRIBUTE_UV_0, uvs);
    mesh.insert_attribute(Mesh::ATTRIBUTE_TANGENT, tangents);
    mesh.insert_indices(Indices::U32(indices));
    Some(mesh)
}

/// The height and slope an accent lies on, or None where the ground is too steep
/// or too sharply bent to hold one without an edge hanging in the air.
pub(super) fn seat(at: Vec2, reach: f32, height: impl Fn(Vec2) -> f32) -> Option<(f32, Vec3)> {
    let ground = height(at);
    let [e, w, s, n] =
        [Vec2::X, Vec2::NEG_X, Vec2::Y, Vec2::NEG_Y].map(|d| height(at + d * reach) - ground);
    let slope = Vec2::new(e - w, s - n) / (2.0 * reach);
    let bend = (e + w).abs().max((s + n).abs()) * 0.5;
    (slope.length() < 0.8 && bend < 1.0).then(|| {
        (
            ground - bend * 0.3,
            Vec3::new(-slope.x, 1.0, -slope.y).normalize(),
        )
    })
}

/// Match the growth to the overgrown zones in sight at the playhead.
#[allow(clippy::too_many_arguments)]
pub(crate) fn update_overgrowth(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
    assets: Res<AssetServer>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<CoverMaterial>>,
    mut images: ResMut<Assets<Image>>,
    mut skin: Local<Option<Handle<CoverMaterial>>>,
    drawn: Query<Entity, With<Growth>>,
    mut last: Local<Option<TerrainKnownKey>>,
) {
    let view = terrain_view(&replay, &playback, &fog, seat_frames.as_deref());
    // Pollution and thaw steps change often and never move a mat.
    let key: TerrainKnownKey = view
        .key
        .iter()
        .map(|&(zone, biome, kind, _, _)| (zone, biome, u8::from(kind == OVERGROWN), 0, 0))
        .collect();
    let wanted = key.iter().any(|zone| zone.2 == 1);
    if last.as_ref() == Some(&key) && wanted != drawn.is_empty() {
        return;
    }
    for entity in &drawn {
        commands.entity(entity).despawn();
    }
    let home = view.regions.iter().find(|r| r.biome == Biome::Camp);
    let work: Vec<Vec2> = replay
        .map
        .resources
        .iter()
        .filter_map(|node| super::presentation::resource_position(&replay, node))
        .collect();
    let height = |p| super::iso_surface::visible_ground_height(p, &view.regions, &replay);
    for field in view.fields.iter().filter(|f| f.state == OVERGROWN) {
        let bed = Bed {
            region: &field.region,
            map: &replay.map,
            work: &work,
            home: home
                .filter(|camp| camp.zone != field.region.zone)
                .map(|camp| camp.center),
        };
        if let Some(mesh) = cover_mesh(&bed, height) {
            commands.spawn((
                DespawnOnExit(ViewState::Ready),
                Growth,
                Mesh3d(meshes.add(mesh)),
                MeshMaterial3d(
                    skin.get_or_insert_with(|| materials.add(surface(&mut images)))
                        .clone(),
                ),
                // Too low to throw a shadow worth its own acne.
                NotShadowCaster,
                RenderLayers::layer(0),
                Transform::default(),
            ));
        }
        for mat in bed.accents() {
            let Some((ground, up)) = seat(mat.at, REACH[mat.scene as usize] * mat.scale, height)
            else {
                continue;
            };
            let tilt = Quat::from_rotation_arc(Vec3::Y, up);
            commands.spawn((
                DespawnOnExit(ViewState::Ready),
                Growth,
                Overgrowth { top: ground },
                WorldAssetRoot(assets.load(format!("{SCENE}#Scene{}", mat.scene))),
                RenderLayers::layer(0),
                Transform::from_xyz(mat.at.x, ground, mat.at.y)
                    .with_rotation(tilt * Quat::from_rotation_y(mat.yaw))
                    .with_scale(Vec3::splat(mat.scale)),
            ));
        }
    }
    *last = Some(key);
}

const PREPASS: Handle<Shader> = uuid_handle!("5e85fa6d-87be-48d2-bd33-a9508e044e0d");

/// The standard surface with a prepass that also cuts by the cover in the
/// vertex color. Bevy's reads the texture's alpha alone and would fill the
/// bare border with depth.
#[derive(Asset, AsBindGroup, Reflect, Debug, Clone)]
pub(crate) struct Cover {}

impl MaterialExtension for Cover {
    fn prepass_fragment_shader() -> ShaderRef {
        PREPASS.into()
    }
}

type CoverMaterial = ExtendedMaterial<StandardMaterial, Cover>;

pub(crate) fn register(app: &mut App) {
    app.add_plugins(MaterialPlugin::<CoverMaterial>::default());
    crate::asset_source::internal_shader(
        app,
        PREPASS,
        "src/art/overgrowth_prepass.wesl",
        crate::asset_source::embed_str!("src/art/overgrowth_prepass.wesl"),
    );
}

/// The cover's living surface.
fn surface(images: &mut Assets<Image>) -> CoverMaterial {
    let mut map = |name: &'static str, srgb| {
        images.add(super::iso_eye_zone::near_tile(
            crate::asset_source::raw(name),
            srgb,
        ))
    };
    let base = StandardMaterial {
        base_color_texture: Some(map("assets/materials/overgrowth_albedo_512.png", true)),
        normal_map_texture: Some(map("assets/materials/overgrowth_normal_512.png", false)),
        alpha_mode: AlphaMode::Mask(0.5),
        perceptual_roughness: 0.72,
        ..default()
    };
    CoverMaterial {
        base,
        extension: Cover {},
    }
}

/// How much of a mat stands with someone `distance` away.
pub(super) fn standing(distance: f32, trodden: Vec2) -> f32 {
    let t = ((distance - trodden.x) / (trodden.y - trodden.x)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Lay the growth down under the bodies this view is drawing. Hidden ones
/// never move a leaf. The result depends only on the drawn positions, so it
/// holds under pause and seek.
#[allow(clippy::type_complexity)]
pub(crate) fn tread_overgrowth(
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    bodies: Query<
        (&Transform, &Visibility, Option<&IsoFauna>),
        (Or<(With<IsoFauna>, With<IsoAgent>)>, Without<Overgrowth>),
    >,
    mut mats: Query<(&Overgrowth, &mut Transform)>,
) {
    if mats.is_empty() {
        return;
    }
    let frame = replay.try_frame(playback.tick);
    let bodies: Vec<_> = bodies
        .iter()
        .filter(|(_, visible, _)| **visible != Visibility::Hidden)
        .map(|(at, _, animal)| {
            let hunter = animal
                .and_then(|slot| frame?.fauna.get(slot.index()))
                .is_some_and(|f| matches!(f.kind.as_str(), "grazer" | "stalker"));
            let trodden = if hunter { TRODDEN_BY_HUNTER } else { TRODDEN };
            (at.translation.xz(), trodden)
        })
        .collect();
    for (mat, mut transform) in &mut mats {
        let at = transform.translation.xz();
        let whole = bodies
            .iter()
            .map(|(body, trodden)| standing(body.distance(at), *trodden))
            .fold(1.0, f32::min);
        let y = mat.top - SINK * (1.0 - whole);
        if transform.translation.y != y {
            transform.translation.y = y;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::Route;

    fn region(biome: Biome) -> Region {
        Region {
            zone: 3,
            center: Vec2::new(20.0, -10.0),
            radius: 46.0,
            biome,
        }
    }

    fn bed<'a>(region: &'a Region, map: &'a MapData) -> Bed<'a> {
        Bed {
            region,
            map,
            work: &[],
            home: None,
        }
    }

    #[test]
    fn growth_covers_the_zone_and_leaves_the_road_open() {
        let mut map = MapData::default();
        let ground = region(Biome::MossHollow);
        assert!(bed(&ground, &map).cover(ground.center) > 0.99);
        assert_eq!(
            bed(&ground, &map).cover(ground.center + Vec2::X * 70.0),
            0.0
        );
        let open = bed(&ground, &map).accents();
        assert_eq!(open, bed(&ground, &map).accents());
        map.routes.push(Route {
            id: Some(0),
            a: [-80.0, -10.0],
            b: [120.0, -10.0],
            length: None,
        });
        let crossed = bed(&ground, &map);
        assert_eq!(crossed.cover(ground.center), 0.0);
        assert!(crossed.accents().len() < open.len());
        for mat in crossed.accents() {
            assert!((mat.at.y + 10.0).abs() >= ROADSIDE);
        }
    }

    #[test]
    fn the_mat_stays_under_the_ground_rings_and_sinks_at_its_border() {
        for k in 0..4000 {
            let p = Vec2::new((k % 80) as f32, (k / 80) as f32) * 0.37;
            let (y, _) = tissue(p, 1.0);
            assert!((0.0..0.57).contains(&y), "{y} at {p}");
            assert!(tissue(p, 0.0).0 < 0.0);
        }
    }

    #[test]
    fn the_mat_faces_up_and_follows_the_slope() {
        let ground = region(Biome::MossHollow);
        let map = MapData::default();
        let mesh = cover_mesh(&bed(&ground, &map), |p| 0.3 * p.x).unwrap();
        let read = |id| mesh.attribute(id).unwrap().as_float3().unwrap().to_vec();
        let positions = read(Mesh::ATTRIBUTE_POSITION);
        assert!(positions.iter().all(|p| (p[1] - 0.3 * p[0]).abs() < 1.0));
        assert!(read(Mesh::ATTRIBUTE_NORMAL).iter().all(|n| n[1] > 0.0));
        let indices: Vec<_> = mesh.indices().unwrap().iter().collect();
        for t in indices.chunks(3) {
            let [a, b, c] = [t[0], t[1], t[2]].map(|i| Vec3::from(positions[i]));
            assert!((b - a).cross(c - a).y > 0.0);
        }
    }

    #[test]
    fn growth_lies_on_a_slope_and_refuses_a_cliff_or_a_knoll() {
        let (_, up) = seat(Vec2::ZERO, 7.0, |p| 0.3 * p.x).unwrap();
        assert!(up.x < -0.2 && up.z.abs() < 0.001);
        assert!(seat(Vec2::ZERO, 7.0, |p| 1.2 * p.x).is_none());
        assert!(seat(Vec2::ZERO, 7.0, |p| -0.05 * p.length_squared()).is_none());
    }

    #[test]
    fn growth_lies_down_only_under_a_body_the_view_draws() {
        let mut app = App::new();
        app.insert_resource(ReplayRes(crate::replay::Replay::default()))
            .insert_resource(Playback {
                tick: 0.0,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .add_systems(Update, tread_overgrowth);
        let mat = app
            .world_mut()
            .spawn((Overgrowth { top: 2.0 }, Transform::from_xyz(5.0, 2.0, 0.0)))
            .id();
        let animal = app
            .world_mut()
            .spawn((
                IsoFauna::for_test(0),
                Transform::default(),
                Visibility::Hidden,
            ))
            .id();
        let height = |app: &App| app.world().get::<Transform>(mat).unwrap().translation.y;
        app.update();
        assert_eq!(height(&app), 2.0, "an unseen animal leaves no trace");
        *app.world_mut().get_mut::<Visibility>(animal).unwrap() = Visibility::Inherited;
        app.update();
        assert_eq!(height(&app), 2.0 - SINK);
        let mut moved = app.world_mut().get_mut::<Transform>(animal).unwrap();
        moved.translation.x = 60.0;
        app.update();
        assert_eq!(height(&app), 2.0);
    }

    #[test]
    fn a_camp_keeps_its_yard() {
        let camp = region(Biome::Camp);
        let map = MapData::default();
        assert_eq!(bed(&camp, &map).cover(camp.center + Vec2::X * 30.0), 0.0);
    }
}
