//! Authored, deterministic set dressing for the mesh world.
//!
//! Faceted ground and rock shapes are assembled per known region into one
//! mesh. Authored foliage uses separate instances where its silhouette earns
//! the cost. Every piece belongs to a zone, so focused fog hides it until
//! that scientist knows the zone.

use bevy::asset::RenderAssetUsages;
use bevy::camera::visibility::RenderLayers;
use bevy::mesh::PrimitiveTopology;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::replay::ReplayRes;

use super::ground_swatch::GroundSwatch;
use super::iso_mass::{is_rime_glass_zone, moss_vent_sites, rime_glass_sites};
use super::iso_surface::visible_ground_height;
use super::iso_transect::public_transect;
use super::iso_world::IsoTerrain;
use super::landform_patch;
use super::regions::{self, Biome, Region};

#[derive(Component)]
pub(crate) struct DressingZone(u32);

/// Camp edge ridges stay outside the station GLB's modules (its footprint
/// is about 100 by 80 units round the camp center).
const STATION_CLEARANCE: f32 = 64.0;

#[derive(Default)]
struct KitMesh {
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    colors: Vec<[f32; 4]>,
}

impl KitMesh {
    fn triangle(&mut self, a: Vec3, b: Vec3, c: Vec3, color: Color) {
        let normal = (b - a).cross(c - a).normalize_or_zero().to_array();
        let tint = color.to_linear().to_f32_array();
        for vertex in [a, b, c] {
            self.positions.push(vertex.to_array());
            self.normals.push(normal);
            self.colors.push(tint);
        }
    }

    fn quad(&mut self, a: Vec3, b: Vec3, c: Vec3, d: Vec3, color: Color) {
        self.triangle(a, b, c, color);
        self.triangle(a, c, d, color);
    }

    fn quad_up(&mut self, a: Vec3, b: Vec3, c: Vec3, d: Vec3, color: Color) {
        if (b - a).cross(c - a).y < 0.0 {
            self.quad(d, c, b, a, color);
        } else {
            self.quad(a, b, c, d, color);
        }
    }

    fn ground_facet(
        &mut self,
        center: Vec2,
        radius: Vec2,
        seed: u32,
        colors: &[Color],
        ground: impl Fn(Vec2) -> f32,
        conform: bool,
    ) {
        let first = self.positions.len();
        let core = Vec3::new(center.x, ground(center) + 0.31, center.y);
        let turn = hash(seed, 0, 0x95ca) * std::f32::consts::TAU;
        for side in 0..8 {
            let edge = |step: usize| {
                let step = if conform { step % 8 } else { step };
                let angle = turn + step as f32 * std::f32::consts::TAU / 8.0;
                let warp = 0.72 + hash(seed, step as u32, 0xb4a1) * 0.35;
                let q = center + Vec2::new(angle.cos() * radius.x, angle.sin() * radius.y) * warp;
                Vec3::new(q.x, ground(q) + 0.29, q.y)
            };
            let a = edge(side);
            let b = edge(side + 1);
            let color = colors[side % colors.len()];
            if conform {
                // Broad eight-face fans cut through curved relief. Subdivide
                // the surface swatch and sample every vertex on the terrain.
                let steps = ((a.distance(b).max(a.distance(core)).max(b.distance(core)) / 2.0)
                    .ceil() as usize)
                    .max(1);
                let point = |i: usize, j: usize| {
                    let p = core
                        + (b - core) * (i as f32 / steps as f32)
                        + (a - core) * (j as f32 / steps as f32);
                    Vec3::new(p.x, ground(p.xz()) + 0.3, p.z)
                };
                for i in 0..steps {
                    for j in 0..steps - i {
                        self.triangle(point(i, j), point(i + 1, j), point(i, j + 1), color);
                        if i + j + 1 < steps {
                            self.triangle(
                                point(i + 1, j),
                                point(i + 1, j + 1),
                                point(i, j + 1),
                                color,
                            );
                        }
                    }
                }
            } else {
                self.triangle(core, b, a, color);
            }
        }
        if conform {
            for i in first..self.positions.len() {
                let p = Vec3::from_array(self.positions[i]).xz();
                let radial = ((p - center) / radius).length();
                // A little wind-scoured ice at the core, feathered into the
                // existing snow. The terrain's observed layer still owns it.
                self.colors[i][3] = 0.18 * (1.0 - radial).clamp(0.0, 1.0).powi(2);
            }
        }
    }

    fn frustum(
        &mut self,
        foot: Vec3,
        bottom: Vec2,
        top: Vec2,
        height: f32,
        sides: usize,
        colors: &[Color],
    ) {
        for side in 0..sides {
            let angle = side as f32 * std::f32::consts::TAU / sides as f32;
            let next = (side + 1) as f32 * std::f32::consts::TAU / sides as f32;
            let lower = |a: f32| foot + Vec3::new(a.cos() * bottom.x, 0.0, a.sin() * bottom.y);
            let upper = |a: f32| foot + Vec3::new(a.cos() * top.x, height, a.sin() * top.y);
            self.quad(
                lower(next),
                lower(angle),
                upper(angle),
                upper(next),
                colors[side % colors.len()],
            );
            self.triangle(
                foot + Vec3::Y * height,
                upper(next),
                upper(angle),
                colors[(side + 1) % colors.len()],
            );
        }
    }

    // Rounded, tapering stems make the warm growth read as living forms at the
    // follow camera. The geometry is kept in the zone's single dressing mesh.
    fn stem(&mut self, path: &[Vec3], radii: &[f32], colors: &[Color]) {
        const SIDES: usize = 9;
        debug_assert_eq!(path.len(), radii.len());
        for section in 0..path.len() - 1 {
            let rings = [section, section + 1].map(|i| {
                let tangent = (path[(i + 1).min(path.len() - 1)] - path[i.saturating_sub(1)])
                    .normalize_or_zero();
                let x = tangent.cross(Vec3::Z).normalize_or_zero();
                let z = tangent.cross(x).normalize_or_zero();
                (0..SIDES)
                    .map(|side| {
                        let angle = side as f32 * std::f32::consts::TAU / SIDES as f32;
                        path[i] + (x * angle.cos() + z * angle.sin()) * radii[i]
                    })
                    .collect::<Vec<_>>()
            });
            for side in 0..SIDES {
                let next = (side + 1) % SIDES;
                self.quad(
                    rings[0][side],
                    rings[0][next],
                    rings[1][next],
                    rings[1][side],
                    colors[(side + section) % colors.len()],
                );
            }
        }
    }

    // Wide, faulted mineral plates share an irregular footing. A broad crown
    // and offset upper ring prevent the old pointed-cone silhouette.
    fn mineral_plate(
        &mut self,
        foot: Vec3,
        width: f32,
        height: f32,
        turn: f32,
        grain: f32,
        colors: &[Color],
    ) {
        const SIDES: usize = 7;
        let axes = Vec2::from_angle(turn);
        let point = |side: usize, level: f32| {
            let a = side as f32 * std::f32::consts::TAU / SIDES as f32;
            let rough = 0.67 + ((side * 13 + (grain * 29.0) as usize + 7) % 11) as f32 * 0.05;
            let x = a.cos() * width * rough * (1.0 - level * (0.13 + grain * 0.17));
            let z = a.sin() * width * 0.43 * rough * (1.0 - level * (0.24 + grain * 0.18));
            foot + Vec3::new(
                axes.x * x - axes.y * z + level * width * (0.35 + grain * 0.34),
                level * height + ((side * 7 + (grain * 19.0) as usize) % 5) as f32 * level * 0.24,
                axes.y * x + axes.x * z - level * width * (0.16 + grain * 0.18),
            )
        };
        for side in 0..SIDES {
            let next = (side + 1) % SIDES;
            let mid_a = point(side, 0.42 + (side as f32 * 2.7 + grain * 8.0).sin() * 0.11);
            let mid_b = point(next, 0.42 + (next as f32 * 2.7 + grain * 8.0).sin() * 0.11);
            self.quad(
                point(next, 0.0),
                point(side, 0.0),
                mid_a,
                mid_b,
                colors[side % 3],
            );
            self.quad(
                mid_b,
                mid_a,
                point(side, 1.0),
                point(next, 1.0),
                colors[(side + 2) % 4],
            );
            self.triangle(
                foot + Vec3::Y * (height + 0.3)
                    + Vec3::new(
                        width * (0.35 + grain * 0.34),
                        0.0,
                        -width * (0.16 + grain * 0.18),
                    ),
                point(next, 1.0),
                point(side, 1.0),
                colors[4 + side % 2],
            );
        }
    }

    // A twisted, creased blade. The spine and two lit facets provide detail
    // at follow scale without a texture or double-sided face overlap.
    fn blade(&mut self, root: Vec3, tip: Vec3, width: f32, turn: f32, colors: &[Color]) {
        let along = tip - root;
        let sideways = Vec3::new(turn.cos(), 0.0, turn.sin());
        let mut last = [root; 3];
        for step in 1..=6 {
            let t = step as f32 / 6.0;
            let spread = width * (t * std::f32::consts::PI).sin().powf(0.74);
            let center = root + along * t + Vec3::Y * (t * std::f32::consts::PI).sin() * 0.8;
            let curl = sideways * (t * std::f32::consts::TAU).sin() * width * 0.13;
            let next = [
                center - sideways * spread + curl,
                center + Vec3::Y * (spread * 0.19) + curl,
                center + sideways * spread + curl,
            ];
            for half in 0..2 {
                let color = colors[if half == 0 { 0 } else { 2 }];
                self.quad_up(
                    last[half],
                    last[half + 1],
                    next[half + 1],
                    next[half],
                    color,
                );
            }
            last = next;
        }
    }

    #[allow(clippy::too_many_arguments)]
    fn ridge(
        &mut self,
        center: Vec3,
        direction: Vec2,
        length: f32,
        rise: f32,
        colors: &[Color],
        ground: impl Fn(Vec2) -> f32,
        closed: bool,
    ) {
        let along = direction.normalize_or_zero();
        let across = Vec2::new(-along.y, along.x);
        let mut front = Vec::new();
        let mut back = Vec::new();
        let mut crest = Vec::new();
        for step in 0..=6 {
            let t = step as f32 / 6.0;
            let drift = (t * 11.0).sin() * 0.65;
            let at = center.xz() + along * ((t - 0.5) * length) + across * drift;
            let spread = 2.8 + (t * std::f32::consts::PI).sin() * 2.1;
            let lift = rise * (0.20 + (t * std::f32::consts::PI).sin() * 0.65)
                + if step % 2 == 0 { rise * 0.12 } else { 0.0 };
            let foot = |offset: f32| {
                let p = at + across * offset;
                Vec3::new(p.x, ground(p) + 0.23, p.y)
            };
            front.push(foot(spread));
            back.push(foot(-spread));
            crest.push(foot(-spread * 0.15) + Vec3::Y * lift);
        }
        for step in 0..6 {
            // The long light face and the dark reverse face create a readable
            // shelf edge without a separate material or draw call per shard.
            self.triangle(front[step], front[step + 1], crest[step], colors[step % 3]);
            self.triangle(
                front[step + 1],
                crest[step + 1],
                crest[step],
                colors[(step + 1) % 3],
            );
            self.triangle(back[step + 1], back[step], crest[step], colors[3]);
            self.triangle(back[step + 1], crest[step], crest[step + 1], colors[4]);
            if closed {
                self.quad(
                    front[step],
                    back[step],
                    back[step + 1],
                    front[step + 1],
                    colors[3],
                );
            }
        }
        if closed {
            self.triangle(front[0], crest[0], back[0], colors[4]);
            self.triangle(front[6], back[6], crest[6], colors[4]);
        }
    }

    fn finish(self) -> Mesh {
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        );
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
        mesh
    }
}

fn hash(zone: u32, index: u32, salt: u32) -> f32 {
    let mut value = zone.wrapping_mul(0x9e37_79b9)
        ^ index.wrapping_mul(0x7feb_352d)
        ^ salt.wrapping_mul(0x846c_a68b);
    value ^= value >> 16;
    value = value.wrapping_mul(0x7feb_352d);
    value ^= value >> 15;
    (value & 0xffff) as f32 / 65535.0
}

fn height_at(p: Vec2) -> f32 {
    let broad = (p.x * 0.018).sin() * (p.y * 0.025).cos() * 3.2;
    let ridges = ((p.x * 0.077).sin() * (p.y * 0.063).sin()).abs() * 2.4;
    broad + ridges - 1.8
}

fn spot(region: &Region, index: u32, radius: f32) -> Vec2 {
    let angle = index as f32 * 2.399_963_1 + hash(region.zone, index, 2) * 1.5;
    let distance = radius * (0.58 + 0.34 * hash(region.zone, index, 3));
    region.center + Vec2::from_angle(angle) * distance
}

fn near_resource(p: Vec2, zone: u32, replay: &ReplayRes, clearance: f32) -> bool {
    replay.map.resources.iter().any(|node| {
        node.zone_id == zone && node.position().is_some_and(|at| p.distance(at) < clearance)
    })
}

fn near_route(p: Vec2, replay: &ReplayRes, clearance: f32) -> bool {
    replay.map.routes.iter().any(|route| {
        let a = Vec2::from_array(route.a);
        let b = Vec2::from_array(route.b);
        let d = b - a;
        let t = ((p - a).dot(d) / d.length_squared().max(0.01)).clamp(0.0, 1.0);
        p.distance(a + d * t) < clearance
    })
}

fn ice_formation(
    mesh: &mut KitMesh,
    p: Vec3,
    seed: f32,
    joined: bool,
    ground: impl Fn(Vec2) -> f32 + Copy,
    closed: bool,
) {
    let blue = [
        Color::srgb(0.53, 0.73, 0.78),
        Color::srgb(0.42, 0.62, 0.70),
        Color::srgb(0.67, 0.82, 0.82),
        Color::srgb(0.23, 0.41, 0.54),
        Color::srgb(0.35, 0.54, 0.64),
        Color::srgb(0.83, 0.89, 0.84),
    ];
    let direction = Vec2::from_angle(seed * std::f32::consts::TAU);
    mesh.ridge(
        p,
        direction,
        15.0 + seed * 8.0,
        7.0 + seed * 6.0,
        &blue,
        ground,
        closed,
    );
    for j in 0..if joined { 0 } else { 2 } {
        let shift = Vec3::new((j as f32 - 0.5) * 7.0, 0.0, (j as f32 - 0.5) * 3.0);
        let rise = (4.0 + j as f32 * 2.0) * (0.75 + seed * 0.5);
        mesh.frustum(
            if closed {
                let at = p + shift;
                Vec3::new(at.x, ground(at.xz()) + 0.2, at.z)
            } else {
                p + shift
            },
            Vec2::new(2.5, 1.9),
            Vec2::new(0.35, 0.28),
            rise,
            5,
            &blue,
        );
    }
}

/// Glass Basin growth: rooted crystal clusters (an authored GLB) over low
/// fractured talus in the kit mesh. Returns the cluster placement, if this
/// spot carries one; the caller spawns it under the region's fog gate.
fn crystal_formation(
    mesh: &mut KitMesh,
    p: Vec3,
    seed: f32,
    index: u32,
    joined: bool,
    plates: bool,
) -> Option<Transform> {
    let slate = [
        Color::srgb(0.22, 0.34, 0.39),
        Color::srgb(0.33, 0.47, 0.53),
        Color::srgb(0.41, 0.54, 0.58),
        Color::srgb(0.19, 0.30, 0.40),
        Color::srgb(0.49, 0.62, 0.63),
        Color::srgb(0.60, 0.66, 0.64),
    ];
    let turn = seed * std::f32::consts::TAU;
    let plate_count = match (plates, joined) {
        (false, _) => 0,
        (true, true) => 5,
        (true, false) => 8,
    };
    for j in 0..plate_count {
        let a = turn + j as f32 * 2.399_963;
        let r = 7.0 + (j % 3) as f32 * 2.0;
        let base = p + Vec3::new(a.cos() * r, 0.0, a.sin() * r);
        mesh.mineral_plate(
            base,
            1.0 + (j % 3) as f32 * 0.4,
            0.7 + (j % 4) as f32 * 0.33,
            a,
            hash(index + 47, j as u32, 0x6f41),
            &slate,
        );
    }
    // Clusters are about 1.5 scientists tall at scale 1; alternate spots
    // keep them apart and vary their size so the field reads as grown.
    index.is_multiple_of(2).then(|| {
        Transform::from_translation(p - Vec3::Y * 0.6)
            .with_rotation(Quat::from_rotation_y(turn))
            .with_scale(Vec3::splat(0.55 + hash(index + 5, 0, 0x2c31) * 0.45))
    })
}

fn moss_formation(mesh: &mut KitMesh, p: Vec3, seed: f32, index: u32) {
    // Low exposed root webs and lichen tie each frond stand to the public
    // ground. The taller leaf silhouette lives in the authored GLB.
    let root = [
        Color::srgb(0.19, 0.24, 0.18),
        Color::srgb(0.25, 0.29, 0.20),
        Color::srgb(0.32, 0.31, 0.22),
        Color::srgb(0.21, 0.28, 0.22),
    ];
    let lichen = [
        Color::srgb(0.32, 0.39, 0.27),
        Color::srgb(0.43, 0.45, 0.30),
        Color::srgb(0.37, 0.43, 0.29),
    ];
    let turn = seed * std::f32::consts::TAU + index as f32 * 0.38;
    for j in 0..7 {
        let angle = turn + j as f32 * 2.399_963;
        let dir = Vec3::new(angle.cos(), 0.0, angle.sin());
        let reach = 4.2 + hash(index + 19, j, 0x64bd) * 2.6;
        mesh.stem(
            &[
                p + Vec3::Y * 0.75,
                p + dir * (reach * 0.43) + Vec3::Y * 0.19,
                p + dir * reach - Vec3::Y * 0.12,
            ],
            &[0.57, 0.28, 0.025],
            &root,
        );
        if j % 2 == 0 {
            let at = p + dir * (reach * 0.73) + Vec3::Y * 0.03;
            mesh.blade(
                at,
                at + dir * 1.7 + Vec3::Y * (0.52 + seed * 0.32),
                0.55,
                angle + 1.5,
                &lichen,
            );
        }
    }
}

pub fn spawn_dressing(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    terrain: Res<IsoTerrain>,
    asset_server: Res<AssetServer>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    let material = materials.add(StandardMaterial {
        base_color: Color::WHITE,
        perceptual_roughness: 0.87,
        cull_mode: None,
        ..default()
    });
    let public_regions = regions::regions(&replay);
    let transect = public_transect(&replay, &public_regions);
    // The reference map retains its accepted authored placements. Generated
    // maps need the same mesh surface that supports the player, including
    // their local relief and optional authored landform patches.
    let generated =
        rime_glass_sites(&replay.map).is_none() && moss_vent_sites(&replay.map).is_none();
    let ground_at = |p| {
        if generated {
            visible_ground_height(p, &public_regions, &replay)
        } else {
            height_at(p)
        }
    };
    for region in &public_regions {
        let joined_glacier = is_rime_glass_zone(&replay.map, region.zone);
        let mut kit = KitMesh::default();
        let mut swatches = KitMesh::default();
        let ground_colors: &[Color] = match region.biome {
            Biome::Camp => &[
                Color::srgb(0.50, 0.58, 0.57),
                Color::srgb(0.39, 0.49, 0.50),
                Color::srgb(0.58, 0.65, 0.63),
            ],
            Biome::IceSheet => &[
                Color::srgb(0.58, 0.75, 0.76),
                Color::srgb(0.38, 0.60, 0.67),
                Color::srgb(0.49, 0.68, 0.72),
            ],
            Biome::VentField => &[
                Color::srgb(0.27, 0.27, 0.28),
                Color::srgb(0.37, 0.34, 0.31),
                Color::srgb(0.46, 0.30, 0.23),
            ],
            Biome::CrystalField => &[
                Color::srgb(0.29, 0.43, 0.53),
                Color::srgb(0.41, 0.57, 0.65),
                Color::srgb(0.34, 0.42, 0.57),
            ],
            Biome::MossHollow => &[
                Color::srgb(0.30, 0.36, 0.25),
                Color::srgb(0.38, 0.36, 0.25),
                Color::srgb(0.27, 0.34, 0.29),
            ],
        };
        let facet_count = match region.biome {
            Biome::MossHollow => 20,
            // The station's own ground wear covers the camp; the pale facet
            // fans read as stray primitives beside its modules.
            Biome::VentField | Biome::Camp => 0,
            _ => 12,
        };
        for index in 0..facet_count {
            let at = spot(region, index + 71, region.radius * 0.86);
            if region.biome == Biome::MossHollow
                && transect.is_some_and(|place| place.clears_crawler(at))
            {
                continue;
            }
            if near_route(at, &replay, 13.0) {
                continue;
            }
            let scale = if region.biome == Biome::MossHollow {
                3.5 + hash(region.zone, index, 0x31ac) * 3.5
            } else {
                5.0 + hash(region.zone, index, 0x31ac) * 5.5
            };
            let facet_seed = region.zone.wrapping_mul(31).wrapping_add(index);
            if joined_glacier {
                let turn = hash(facet_seed, 0, 0x95ca) * std::f32::consts::TAU;
                let supported = std::iter::once(at).chain((0..8).map(|step| {
                    let angle = turn + step as f32 * std::f32::consts::TAU / 8.0;
                    let warp = 0.72 + hash(facet_seed, step, 0xb4a1) * 0.35;
                    at + Vec2::new(angle.cos() * scale * 1.4, angle.sin() * scale) * warp
                }));
                if supported.into_iter().any(|q| {
                    // A flat facet sits 0.3 m over the analytic height. It
                    // is skipped where the ground buries it, or where a
                    // baked landform drops the ground and it would float.
                    let rise = visible_ground_height(q, &public_regions, &replay) - height_at(q);
                    !(-0.15..=0.5).contains(&rise)
                }) {
                    continue;
                }
            }
            let ground_mesh = if generated { &mut swatches } else { &mut kit };
            ground_mesh.ground_facet(
                at,
                Vec2::new(scale * 1.4, scale),
                facet_seed,
                ground_colors,
                ground_at,
                generated,
            );
        }
        // The station GLB fills the camp; free-standing camp props would
        // poke through its modules.
        let count = match region.biome {
            Biome::Camp => 0,
            Biome::IceSheet if joined_glacier => 3,
            Biome::IceSheet => 6,
            Biome::VentField => 0,
            Biome::CrystalField if joined_glacier => 4,
            Biome::CrystalField => 9,
            Biome::MossHollow => 10,
        };
        let mut clusters = Vec::new();
        let mineral_beds: Vec<(Vec2, f32)> = if region.biome == Biome::CrystalField {
            landform_patch::section_anchors(&replay.map, "mineral")
                .into_iter()
                .filter(|&(at, _)| {
                    public_regions
                        .iter()
                        .min_by(|a, b| a.center.distance(at).total_cmp(&b.center.distance(at)))
                        .is_some_and(|nearest| nearest.zone == region.zone)
                })
                .collect()
        } else {
            Vec::new()
        };
        for index in 0..count {
            let at = spot(region, index, region.radius);
            if region.biome == Biome::MossHollow
                && transect.is_some_and(|place| place.clears_crawler(at))
            {
                continue;
            }
            let clearance = if region.biome == Biome::IceSheet {
                20.0
            } else {
                13.0
            };
            if near_route(at, &replay, clearance)
                || near_resource(at, region.zone, &replay, clearance + 2.0)
            {
                continue;
            }
            let ground = if generated || region.biome == Biome::VentField || joined_glacier {
                visible_ground_height(at, &public_regions, &replay)
            } else {
                height_at(at)
            };
            let p = Vec3::new(at.x, ground + 0.2, at.y);
            let seed = hash(region.zone, index, 5);
            match region.biome {
                Biome::Camp => unreachable!("the station GLB is the camp"),
                Biome::IceSheet => {
                    ice_formation(&mut kit, p, seed, joined_glacier, ground_at, generated)
                }
                Biome::VentField => unreachable!("thermal scars are terrain geometry"),
                Biome::CrystalField if !mineral_beds.is_empty() => {}
                Biome::CrystalField => {
                    // Inside an authored section the landform is the talus;
                    // loose flat plates there read as stray shards.
                    let plates = !landform_patch::in_section(at, &replay.map);
                    clusters.extend(crystal_formation(
                        &mut kit,
                        p,
                        seed,
                        index,
                        joined_glacier,
                        plates,
                    ));
                }
                Biome::MossHollow => {
                    moss_formation(&mut kit, p, seed, index);
                }
            }
        }
        if matches!(
            region.biome,
            Biome::Camp | Biome::CrystalField | Biome::MossHollow
        ) {
            // Edge ridges make the station and the warm hollow feel cut into
            // the same glacier that surrounds the crystal sites. Place each
            // in a route-free pocket so road mouths and labels stay legible.
            // The warm hollow keeps no ice slabs: among the fungus they read
            // as flat blue shards.
            let ridge_count = match region.biome {
                Biome::Camp => 10,
                Biome::CrystalField if !joined_glacier => 6,
                _ => 0,
            };
            for index in 0..ridge_count {
                let at = spot(region, index + 15, region.radius * 1.05);
                if near_route(at, &replay, 15.0)
                    || (region.biome == Biome::Camp
                        && at.distance(region.center) < STATION_CLEARANCE)
                {
                    continue;
                }
                let p = Vec3::new(at.x, ground_at(at) + 0.2, at.y);
                let blue = [
                    Color::srgb(0.50, 0.69, 0.75),
                    Color::srgb(0.40, 0.60, 0.70),
                    Color::srgb(0.66, 0.79, 0.80),
                    Color::srgb(0.23, 0.39, 0.53),
                    Color::srgb(0.35, 0.52, 0.63),
                    Color::srgb(0.78, 0.87, 0.84),
                ];
                let seed = hash(region.zone, index, 0x31b9);
                kit.ridge(
                    p,
                    Vec2::from_angle(seed * std::f32::consts::TAU),
                    15.0,
                    6.5 + seed * 2.0,
                    &blue,
                    ground_at,
                    generated,
                );
            }
        }
        // A baked section's mineral beds take the clusters instead of the
        // hashed spots and their loose plates, so each is rooted.
        for &(at, size) in &mineral_beds {
            let ground = visible_ground_height(at, &public_regions, &replay);
            let turn =
                hash(region.zone, (at.x * 7.0 + at.y) as u32, 0x2c31) * std::f32::consts::TAU;
            clusters.push(
                Transform::from_xyz(at.x, ground - 0.9, at.y)
                    .with_rotation(Quat::from_rotation_y(turn))
                    .with_scale(Vec3::splat(0.6 + 0.5 * size)),
            );
        }
        for transform in clusters {
            commands.spawn((
                DespawnOnExit(ViewState::Ready),
                DressingZone(region.zone),
                super::iso_eye_ground::EyeScale::new(super::iso_eye_ground::EYE_CRYSTAL_SCALE),
                WorldAssetRoot(
                    asset_server.load("embedded://mesh/thaw_crystal_cluster.glb#Scene0"),
                ),
                RenderLayers::layer(0),
                transform,
                Visibility::Hidden,
            ));
        }
        if !swatches.positions.is_empty() {
            let positions = swatches.positions.clone();
            let accents = swatches.colors.iter().map(|color| color[3]).collect();
            let mut surface = swatches.finish();
            let handle = meshes.reserve_handle();
            let swatch = GroundSwatch::new(handle.clone(), &positions, accents, &replay);
            if let Some(source) = meshes.get(&terrain.surface()) {
                swatch.shade(source, &mut surface);
            }
            meshes
                .insert(handle.id(), surface)
                .expect("reserved swatch handle");
            commands.spawn((
                DespawnOnExit(ViewState::Ready),
                DressingZone(region.zone),
                Mesh3d(handle),
                MeshMaterial3d(terrain.material()),
                swatch,
                RenderLayers::layer(0),
                Transform::default(),
                Visibility::Hidden,
            ));
        }
        if kit.positions.is_empty() {
            continue;
        }
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            DressingZone(region.zone),
            Mesh3d(meshes.add(kit.finish())),
            MeshMaterial3d(material.clone()),
            RenderLayers::layer(0),
            Transform::default(),
            Visibility::Hidden,
        ));
        if region.biome == Biome::MossHollow {
            for index in 0..2 {
                let at = spot(region, index + 40, region.radius * 1.22);
                if transect.is_some_and(|place| place.clears_crawler(at)) {
                    continue;
                }
                if near_route(at, &replay, 14.0) {
                    continue;
                }
                let scale = 2.9 + hash(region.zone, index, 0x477a) * 0.6;
                commands.spawn((
                    DespawnOnExit(ViewState::Ready),
                    DressingZone(region.zone),
                    WorldAssetRoot(asset_server.load("embedded://mesh/thaw_moss_rocks.glb#Scene0")),
                    RenderLayers::layer(0),
                    Transform::from_xyz(at.x, height_at(at) + scale * 0.55, at.y)
                        .with_rotation(Quat::from_rotation_y(
                            hash(region.zone, index, 0x4cba) * std::f32::consts::TAU,
                        ))
                        .with_scale(Vec3::splat(scale)),
                    Visibility::Hidden,
                ));
            }
        }
    }
}

pub fn update_dressing(fog: Res<FogView>, mut dressing: Query<(&DressingZone, &mut Visibility)>) {
    if !fog.is_changed() {
        return;
    }
    for (zone, mut visible) in &mut dressing {
        *visible = if regions::region_known(&fog, zone.0) {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn set_dressing_faces_the_light() {
        let mut column = KitMesh::default();
        column.frustum(Vec3::ZERO, Vec2::ONE, Vec2::ONE, 1.0, 4, &[Color::WHITE]);
        let first_side = Vec3::from_array(column.normals[0]);
        assert!(first_side.dot(Vec3::X + Vec3::Z) > 0.0);

        let mut ridge = KitMesh::default();
        ridge.ridge(
            Vec3::ZERO,
            Vec2::X,
            15.0,
            7.0,
            &[Color::WHITE; 5],
            height_at,
            false,
        );
        assert_eq!(ridge.positions.len(), 6 * 4 * 3);
        assert!(ridge.normals.iter().all(|n| n[1] > 0.0));

        let mut plate = KitMesh::default();
        plate.mineral_plate(Vec3::ZERO, 3.0, 6.0, 0.0, 0.3, &[Color::WHITE; 6]);
        assert!(Vec3::from_array(plate.normals[0]).x > 0.4);

        let mut blade = KitMesh::default();
        blade.blade(
            Vec3::ZERO,
            Vec3::new(3.0, 2.0, 0.0),
            1.0,
            std::f32::consts::FRAC_PI_2,
            &[Color::WHITE; 5],
        );
        assert!(blade.normals.iter().all(|n| n[1] >= 0.0));
    }
}

#[cfg(test)]
mod mesh_tests {
    use super::*;

    #[test]
    fn generated_surface_swatches_sample_every_vertex_over_curved_ground() {
        let mut kit = KitMesh::default();
        let ground = |p: Vec2| (p.x * p.x + p.y * p.y) * 0.08;
        kit.ground_facet(
            Vec2::ZERO,
            Vec2::new(12.0, 8.0),
            42,
            &[Color::WHITE],
            ground,
            true,
        );
        assert!(kit.positions.len() > 24);
        for p in &kit.positions {
            assert!((p[1] - ground(Vec2::new(p[0], p[2])) - 0.3).abs() < 1e-5);
        }
        assert!(kit.normals.iter().all(|n| n[1] > 0.0));
        for triangle in kit.positions.chunks_exact(3) {
            for side in 0..3 {
                let a = Vec3::from_array(triangle[side]).xz();
                let b = Vec3::from_array(triangle[(side + 1) % 3]).xz();
                assert!(a.distance(b) < 2.01);
            }
        }
    }

    #[test]
    fn generated_ridges_follow_the_mesh_surface_and_close_every_edge() {
        let mut kit = KitMesh::default();
        let colors = [Color::WHITE; 6];
        kit.ridge(Vec3::ZERO, Vec2::X, 18.0, 10.0, &colors, |_| 42.0, true);
        assert!(kit.positions.iter().all(|p| p[1] >= 42.0));
        let mut edges = std::collections::BTreeMap::new();
        for triangle in kit.positions.chunks_exact(3) {
            for (a, b) in [(0, 1), (1, 2), (2, 0)] {
                let mut edge = [triangle[a].map(f32::to_bits), triangle[b].map(f32::to_bits)];
                edge.sort_unstable();
                *edges.entry(edge).or_insert(0) += 1;
            }
        }
        assert!(
            edges.values().all(|count| *count == 2),
            "open or duplicate edges: {edges:?}"
        );
    }
}
