//! Authored Moss Hollow colonies for follow-scale environmental storytelling.
//!
//! Three source-controlled fungal-coral growth ages share one palette and
//! route-free public-zone placement. Every instance obeys the same focused
//! seat knowledge boundary as the rest of the dressing.

use bevy::asset::RenderAssetUsages;
use bevy::camera::visibility::RenderLayers;
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::replay::{Replay, ReplayRes};

use super::iso_transect::TransectPlacement;
use super::regions::{self, Biome, Region};
use super::seating::{self, Model, Piece, Plots, Stand, Want};

#[derive(Component)]
pub(crate) struct ColonyZone(u32);

/// A plant in a grove, with its scale when the patch is full.
#[derive(Component)]
pub(crate) struct Plant(f32);

impl ColonyZone {
    pub(crate) fn zone(&self) -> u32 {
        self.0
    }
}

fn smooth(a: f32, b: f32, v: f32) -> f32 {
    let t = ((v - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

fn grove_cover(local: Vec2, ripple: f32) -> f32 {
    let mut cover: f32 = 0.0;
    for (cx, cz, rx, rz) in [
        (43.0, 12.0, 25.0, 21.0),
        (59.0, 29.0, 19.0, 18.0),
        (59.0, -10.0, 21.0, 19.0),
    ] {
        let d = Vec2::new((local.x - cx) / rx, (local.y - cz) / rz).length();
        cover = cover.max(1.0 - smooth(0.55, 1.28, d + ripple * 0.16));
    }
    cover
}

/// Grade the existing public terrain mesh under the connected grove. Three
/// feathered lobes follow the cup roots, so there is no raised biome slab.
pub(super) fn grove_ground_color(
    p: Vec2,
    moss_center: Vec2,
    camp_center: Vec2,
    color: Vec3,
) -> Vec3 {
    let toward = (camp_center - moss_center).normalize_or_zero();
    let side = Vec2::new(-toward.y, toward.x);
    let local = p - moss_center;
    let (x, z) = (local.dot(side), local.dot(toward));
    let ripple = (p.x * 0.31 + p.y * 0.17).sin() * (p.y * 0.27 - p.x * 0.14).cos()
        + (p.x * 0.13 - p.y * 0.23).sin() * 0.65;
    let cover = grove_cover(Vec2::new(x, z), ripple);
    let texture = (p.x * 0.73 + p.y * 0.31).sin() * (p.y * 0.58 - p.x * 0.27).sin();
    let understory = Vec3::new(0.33, 0.34, 0.26) + Vec3::splat(texture * 0.034);
    color.lerp(understory, cover * 0.31)
}

fn grove_floor_mesh(
    moss: &Region,
    toward: Vec2,
    regions: &[Region],
    replay: &ReplayRes,
    construction: Option<&super::surface_layers::Construction>,
) -> Mesh {
    let side = Vec2::new(-toward.y, toward.x);
    let at = |x: f32, z: f32| moss.center + side * x + toward * z;
    let cells_x = 56u32;
    let cells_z = 48u32;
    let dx = 1.55;
    let dz = 1.8;
    let mut positions = Vec::new();
    let mut normals = Vec::new();
    let mut colors = Vec::new();
    let mut indices = Vec::new();
    let mut accepted = Vec::new();
    for iz in 0..=cells_z {
        for ix in 0..=cells_x {
            let x = 17.0 + ix as f32 * dx;
            let z = -40.0 + iz as f32 * dz;
            let p = at(x, z);
            let ripple = (p.x * 0.31 + p.y * 0.17).sin() * (p.y * 0.27 - p.x * 0.14).cos()
                + (p.x * 0.13 - p.y * 0.23).sin() * 0.65;
            let cover = grove_cover(Vec2::new(x, z), ripple);
            let clear = smooth(13.0, 22.0, route_distance(p, replay))
                * smooth(14.0, 22.0, resource_distance(p, moss.zone, replay));
            let weight = cover * clear;
            accepted.push(weight);
            let relief = (p.x * 0.19 + p.y * 0.11).sin() * (p.y * 0.17 - p.x * 0.13).cos();
            let mut buttress: f32 = 0.0;
            for (center, phase) in [
                (Vec2::new(43.0, 12.0), 0.4),
                (Vec2::new(59.0, 29.0), 1.7),
                (Vec2::new(59.0, -10.0), 2.6),
            ] {
                let d = Vec2::new(x, z) - center;
                let reach = 1.0 - smooth(2.0, 15.0, d.length());
                let ray = (d.y.atan2(d.x) * 5.0 + phase).cos().max(0.0).powi(4);
                buttress = buttress.max(reach * ray * 0.95);
            }
            let y = super::surface_layers::height(p, regions, replay, construction)
                + 0.03
                + weight * (0.25 + relief * 0.13 + buttress);
            positions.push([p.x, y, p.y]);
            normals.push([0.0, 1.0, 0.0]);
            let grain = (p.x * 0.41 + p.y * 0.23).sin() * (p.y * 0.35 - p.x * 0.16).cos();
            let brown = Vec3::new(0.36, 0.30, 0.22);
            let olive = Vec3::new(0.30, 0.34, 0.25);
            let tone = brown.lerp(
                olive,
                (0.5 + relief * 0.3 + grain * 0.25 - buttress * 0.45).clamp(0.0, 1.0),
            );
            let alpha =
                smooth(0.07, 0.68, weight) * (0.18 + buttress * 0.46 + (grain * 0.5 + 0.5) * 0.08);
            colors.push(
                Color::srgba(tone.x, tone.y, tone.z, alpha)
                    .to_linear()
                    .to_f32_array(),
            );
        }
    }
    let row = cells_x + 1;
    for iz in 0..=cells_z {
        for ix in 0..=cells_x {
            let index = (iz * row + ix) as usize;
            let left = (iz * row + ix.saturating_sub(1)) as usize;
            let right = (iz * row + (ix + 1).min(cells_x)) as usize;
            let back = (iz.saturating_sub(1) * row + ix) as usize;
            let front = ((iz + 1).min(cells_z) * row + ix) as usize;
            let dx = Vec3::from_array(positions[right]) - Vec3::from_array(positions[left]);
            let dz = Vec3::from_array(positions[front]) - Vec3::from_array(positions[back]);
            normals[index] = dx.cross(dz).normalize_or_zero().to_array();
        }
    }
    for iz in 0..cells_z {
        for ix in 0..cells_x {
            let a = iz * row + ix;
            let b = a + 1;
            let c = a + row;
            let d = c + 1;
            if [a, b, c, d]
                .into_iter()
                .map(|i| accepted[i as usize])
                .fold(0.0, f32::max)
                < 0.16
            {
                continue;
            }
            indices.extend_from_slice(&[a, c, b, b, c, d]);
        }
    }
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
    mesh.insert_indices(Indices::U32(indices));
    mesh
}

fn route_distance(p: Vec2, replay: &Replay) -> f32 {
    replay
        .map
        .routes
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

fn resource_distance(p: Vec2, zone: u32, replay: &Replay) -> f32 {
    replay
        .map
        .resources
        .iter()
        .filter(|resource| resource.zone_id == zone)
        .filter_map(|resource| resource.position())
        .map(|at| p.distance(at))
        .fold(f32::MAX, f32::min)
}

/// The grove of a warm hollow: offset from its middle, size, turn and model.
fn grove(region: &Region, replay: &Replay, toward: Vec2) -> Vec<(Vec2, f32, f32, &'static str)> {
    let side = Vec2::new(-toward.y, toward.x);
    // Colonies trace the receding thaw line beside the public road. The
    // adult anchors the follow camera, with juvenile and spent satellites
    // that make the hollow a biome rather than a lone specimen.
    let composed = [
        // Kept off the camera's line to the gathering scientist at the
        // xenoflora node: at side 43 the adult stood in front of the
        // surveyor in the seat view (seq 1040). Here it stays in the
        // seat's center, beside rather than in front of the scientist.
        (
            side * 36.0 - toward * 10.0,
            1.55,
            0.15,
            "thaw_trellis_moss_adult.glb",
        ),
        (
            side * 59.0 + toward * 29.0,
            1.28,
            2.48,
            "thaw_trellis_moss_adult.glb",
        ),
        (
            side * 59.0 - toward * 10.0,
            1.16,
            4.73,
            "thaw_trellis_moss_adult.glb",
        ),
        (
            side * 31.0 + toward * 26.0,
            1.06,
            1.35,
            "thaw_trellis_moss_juvenile.glb",
        ),
        (
            side * 53.0 + toward * 7.0,
            0.91,
            3.74,
            "thaw_trellis_moss_juvenile.glb",
        ),
        (
            side * 68.0 + toward * 11.0,
            0.86,
            2.36,
            "thaw_trellis_moss_juvenile.glb",
        ),
        (
            side * 36.0 - toward * 17.0,
            1.12,
            4.73,
            "thaw_trellis_moss_spent.glb",
        ),
        (
            side * 48.0 + toward * 36.0,
            0.88,
            3.16,
            "thaw_trellis_moss_spent.glb",
        ),
        (
            side * 35.0 - toward * 37.0,
            0.83,
            1.78,
            "thaw_trellis_moss_spent.glb",
        ),
    ];
    let understory = [
        (
            side * 34.0 + toward * 10.0,
            0.38,
            0.7,
            "thaw_trellis_moss_juvenile.glb",
        ),
        (
            side * 39.0 - toward * 6.0,
            0.33,
            2.2,
            "thaw_trellis_moss_spent.glb",
        ),
        (
            side * 48.0 - toward * 20.0,
            0.42,
            4.1,
            "thaw_trellis_moss_juvenile.glb",
        ),
        (
            side * 67.0 - toward * 18.0,
            0.37,
            1.6,
            "thaw_trellis_moss_spent.glb",
        ),
        (
            side * 74.0 + toward * 1.0,
            0.41,
            3.0,
            "thaw_trellis_moss_juvenile.glb",
        ),
        (
            side * 69.0 + toward * 23.0,
            0.36,
            5.2,
            "thaw_trellis_moss_spent.glb",
        ),
        (
            side * 54.0 + toward * 39.0,
            0.44,
            0.3,
            "thaw_trellis_moss_juvenile.glb",
        ),
        (
            side * 38.0 + toward * 32.0,
            0.35,
            3.4,
            "thaw_trellis_moss_spent.glb",
        ),
    ];
    // Two mature colonies meet at the saddle in Moss Hollow. Beyond
    // the outflow the spray gives way to small, wind-bent fronds.
    let mut banks = Vec::new();
    if super::basin::matches(&replay.map) {
        let deep = region.zone == 135;
        for i in 0..if deep { 26 } else { 13 } {
            let t = i as f32;
            let age = (i * 7) % 11;
            let direction = Vec2::from_angle(t * 2.39996 + 0.11);
            let p = direction * (67. + 32. * (t * 1.63).sin());
            if !deep && p.y > 5. {
                continue;
            }
            let (name, size) = match age {
                0..=2 if deep => (
                    "thaw_trellis_moss_adult.glb",
                    1.2 + 0.8 * (t * 1.7).cos().abs(),
                ),
                3..=6 => ("thaw_trellis_moss_juvenile.glb", 1.2),
                _ => ("thaw_trellis_moss_frond.glb", 0.87),
            };
            banks.push((p, size, t * 1.86, name));
        }
    }
    composed
        .into_iter()
        .chain(understory)
        .chain(banks)
        .collect()
}

/// The way from a hollow to the station.
fn homeward(region: &Region, regions: &[Region]) -> Vec2 {
    regions
        .iter()
        .find(|region| region.biome == Biome::Camp)
        .map(|station| (station.center - region.center).normalize_or_zero())
        .unwrap_or(Vec2::Y)
}

/// Give each plant of a hollow its place.
pub(super) fn place_plants(
    plots: &mut Plots,
    replay: &Replay,
    regions: &[Region],
    region: &Region,
    transect: Option<TransectPlacement>,
    ground: &dyn Fn(Vec2) -> f32,
) {
    if region.biome != Biome::MossHollow {
        return;
    }
    let plants = grove(region, replay, homeward(region, regions));
    for (index, (offset, scale, _, mesh)) in plants.into_iter().enumerate() {
        plots.place(
            Want {
                key: (region.zone, Piece::Plant, index as u32),
                at: region.center + offset,
                reach: Model::plant(mesh).reach() * scale,
                round: Some(region.center),
            },
            ground,
            |at| {
                !transect.is_some_and(|place| place.clears_crawler(at))
                    && route_distance(at, replay) >= 27.0
                    && resource_distance(at, region.zone, replay) >= 21.0
            },
        );
    }
}

pub fn spawn_richness(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    construction: Option<Res<super::surface_layers::Construction>>,
    refresh: Option<Res<super::discovery::DiscoveryRefresh>>,
    existing: Query<(
        Entity,
        &ColonyZone,
        Option<&super::surface_layers::StagedLayer>,
    )>,
    assets: (
        Res<AssetServer>,
        ResMut<Assets<Mesh>>,
        ResMut<Assets<StandardMaterial>>,
    ),
) {
    let (asset_server, mut meshes, mut materials) = assets;
    let construction = construction.as_deref();
    let replay = construction.map_or(&*replay, |construction| &construction.replay);

    if super::discovery::refreshing(refresh.as_deref()) {
        for (entity, zone, staged) in &existing {
            if !super::surface_layers::belongs(staged, construction) {
                continue;
            }
            if super::discovery::detail_zone(refresh.as_deref(), zone.0) {
                commands.entity(entity).despawn();
            }
        }
    }
    let regions = regions::regions(replay);
    let plots = seating::plots(replay, &regions, construction);
    for region in regions.iter().filter(|region| {
        region.biome == Biome::MossHollow
            && super::discovery::detail_zone(refresh.as_deref(), region.zone)
    }) {
        let toward = homeward(region, &regions);
        super::surface_layers::spawn(
            &mut commands,
            construction,
            (
                DespawnOnExit(ViewState::Ready),
                ColonyZone(region.zone),
                Mesh3d(meshes.add(grove_floor_mesh(
                    region,
                    toward,
                    &regions,
                    replay,
                    construction,
                ))),
                MeshMaterial3d(materials.add(StandardMaterial {
                    alpha_mode: AlphaMode::Blend,
                    perceptual_roughness: 0.94,
                    cull_mode: None,
                    ..default()
                })),
                RenderLayers::layer(0),
                Transform::default(),
                Visibility::Hidden,
            ),
        );
        for (index, (_, scale, yaw, mesh)) in grove(region, replay, toward).into_iter().enumerate()
        {
            let Some(at) = plots.at(region.zone, Piece::Plant, index as u32) else {
                continue;
            };
            let scene = format!("embedded://mesh/{mesh}#Scene0");
            super::surface_layers::spawn(
                &mut commands,
                construction,
                (
                    DespawnOnExit(ViewState::Ready),
                    ColonyZone(region.zone),
                    Plant(scale),
                    WorldAssetRoot(asset_server.load(scene)),
                    RenderLayers::layer(0),
                    seating::seat(
                        Model::plant(mesh),
                        Stand {
                            at,
                            yaw,
                            scale: Vec3::splat(scale),
                            lift: -0.18,
                        },
                        // A picked patch draws them down to this size.
                        &[1.0, 0.6, 0.3],
                        |p| super::surface_layers::height(p, &regions, replay, construction),
                    ),
                    Visibility::Hidden,
                ),
            );
        }
    }
}

/// Size a grove by the patch it grows around. A patch out of sight keeps the
/// size it was last seen at.
pub fn update_plants(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    playback: Res<crate::playback::Playback>,
    mut plants: Query<(&ColonyZone, &Plant, &mut Transform)>,
) {
    let mut sizes = std::collections::HashMap::new();
    for node in &replay.map.resources {
        if node.resource_type == "xenoflora_sample"
            && super::iso_geothermal_site::node_current(&fog, node.id)
        {
            let size = super::iso_geothermal_site::growth(&replay, node.id, playback.tick);
            let largest = sizes.entry(node.zone_id).or_insert(size);
            *largest = size.max(*largest);
        }
    }
    for (zone, plant, mut transform) in &mut plants {
        if let Some(size) = sizes.get(&zone.zone()) {
            let scale = Vec3::splat(plant.0 * size);
            if transform.scale != scale {
                transform.scale = scale;
            }
        }
    }
}

pub fn update_richness(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    preparation: Option<Res<super::surface_prepare::SurfacePreparation>>,
    construction: Option<Res<super::surface_layers::Construction>>,
    mut last: Local<super::surface_layers::SceneryVisibilityState>,
    mut query: Query<(
        Ref<ColonyZone>,
        Option<&super::surface_layers::StagedLayer>,
        &mut Visibility,
    )>,
) {
    let changed = last.refresh(&replay, preparation.as_deref(), construction.as_deref());
    let policy = super::surface_layers::SceneryVisibility::new(
        &replay,
        preparation.as_deref(),
        construction.as_deref(),
    );
    for (zone, staged, mut visible) in &mut query {
        if !fog.is_changed() && !zone.is_added() && !changed {
            continue;
        }
        *visible = if regions::region_known(&fog, zone.zone()) && policy.allows(zone.zone(), staged)
        {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
}
