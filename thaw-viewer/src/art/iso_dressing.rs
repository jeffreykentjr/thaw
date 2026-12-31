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
use crate::replay::{Replay, ReplayRes};

use super::ground_swatch::GroundSwatch;
use super::iso_mass::{is_rime_glass_zone, moss_vent_sites, rime_glass_sites};
use super::iso_transect::{TransectPlacement, public_transect};
use super::iso_world::IsoTerrain;
use super::landform_patch;
use super::regions::{self, Biome, Region};
use super::seating::{self, Model, Piece, Plots, Stand, Want};

#[derive(Component)]
pub(crate) struct DressingZone(u32);

impl DressingZone {
    pub(crate) fn zone(&self) -> u32 {
        self.0
    }
}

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
            let spread = width * (t * std::f32::consts::PI).sin().max(0.0).powf(0.74);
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
                Vec3::new(p.x, footing(p, 1.4, &ground), p.y)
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

fn near_resource(p: Vec2, zone: u32, replay: &Replay, clearance: f32) -> bool {
    replay.map.resources.iter().any(|node| {
        node.zone_id == zone && node.position().is_some_and(|at| p.distance(at) < clearance)
    })
}

fn near_route(p: Vec2, replay: &Replay, clearance: f32) -> bool {
    replay.map.routes.iter().any(|route| {
        let a = Vec2::from_array(route.a);
        let b = Vec2::from_array(route.b);
        let d = b - a;
        let t = ((p - a).dot(d) / d.length_squared().max(0.01)).clamp(0.0, 1.0);
        p.distance(a + d * t) < clearance
    })
}

/// Low enough that a flat foot `reach` wide has no light under it.
fn footing(at: Vec2, reach: f32, ground: impl Fn(Vec2) -> f32) -> f32 {
    (0..8)
        .map(|k| ground(at + Vec2::from_angle(k as f32 * std::f32::consts::FRAC_PI_4) * reach))
        .fold(ground(at), f32::min)
        - 0.15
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
            {
                let at = p + shift;
                Vec3::new(at.x, footing(at.xz(), 2.5, ground), at.z)
            },
            Vec2::new(2.5, 1.9),
            Vec2::new(0.35, 0.28),
            rise,
            5,
            &blue,
        );
    }
}

fn cluster_scale(index: u32) -> f32 {
    0.55 + hash(index + 5, 0, 0x2c31) * 0.45
}

/// Crystal set on the ground so it stays in at either camera's size.
fn rooted(model: Model, stand: Stand, ground: impl Fn(Vec2) -> f32) -> Transform {
    seating::seat(
        model,
        stand,
        &[1.0, super::iso_eye_ground::EYE_CRYSTAL_SCALE],
        ground,
    )
}

/// Glass Basin growth: rooted crystal clusters (an authored GLB) over low
/// fractured talus in the kit mesh. Returns the cluster placement, if this
/// spot carries one; the caller spawns it under the region's fog gate.
fn crystal_formation(
    mesh: &mut KitMesh,
    p: Vec3,
    seed: f32,
    index: u32,
    (joined, plates): (bool, bool),
    ground: impl Fn(Vec2) -> f32,
    open: impl Fn(Vec2) -> bool,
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
        let at = p.xz() + Vec2::from_angle(a) * r;
        let floor = ground(at);
        // Sample each fragment, not its parent fan. On a steep cut even
        // the nearest fragment can be several meters downhill.
        if (floor - p.y).abs() > 2.2 || !open(at) {
            continue;
        }
        let width = 0.82 + (j % 3) as f32 * 0.3;
        // Its foot is flat, so the lowest ground round it sets its height.
        let floor = footing(at, width * 1.2, &ground).min(floor - 0.54);
        let base = Vec3::new(at.x, floor, at.y);
        mesh.mineral_plate(
            base,
            width,
            0.43 + (j % 4) as f32 * 0.17,
            a,
            hash(index + 47, j as u32, 0x6f41),
            &slate,
        );
    }
    // Clusters are about 1.5 scientists tall at scale 1; alternate spots
    // keep them apart and vary their size so the field reads as grown.
    index.is_multiple_of(2).then(|| {
        rooted(
            Model::Crystals,
            Stand {
                at: p.xz(),
                yaw: turn,
                scale: Vec3::splat(cluster_scale(index)),
                lift: -0.4,
            },
            ground,
        )
    })
}

fn moss_formation(
    mesh: &mut KitMesh,
    p: Vec3,
    seed: f32,
    index: u32,
    ground: impl Fn(Vec2) -> f32,
) {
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
    // Each root runs down the ground it lies on.
    let over = |offset: Vec3, lift: f32| {
        let q = (p + offset).xz();
        Vec3::new(q.x, ground(q) + 0.2 + lift, q.y)
    };
    for j in 0..7 {
        let angle = turn + j as f32 * 2.399_963;
        let dir = Vec3::new(angle.cos(), 0.0, angle.sin());
        let reach = 4.2 + hash(index + 19, j, 0x64bd) * 2.6;
        mesh.stem(
            &[
                p - Vec3::Y * 1.2,
                p + Vec3::Y * 0.75,
                over(dir * (reach * 0.43), 0.19),
                over(dir * reach, -0.5),
            ],
            &[0.5, 0.57, 0.28, 0.025],
            &root,
        );
        if j % 2 == 0 {
            let at = over(dir * (reach * 0.73), 0.03);
            mesh.blade(
                at,
                over(dir * (reach * 0.73 + 1.7), 0.55 + seed * 0.32),
                0.55,
                angle + 1.5,
                &lichen,
            );
        }
    }
}

/// How many formations a zone's own dressing has. The station GLB fills the
/// camp; free-standing camp props would poke through its modules.
fn formations(region: &Region, joined_glacier: bool) -> u32 {
    match region.biome {
        Biome::Camp | Biome::VentField => 0,
        Biome::IceSheet if joined_glacier => 3,
        Biome::IceSheet => 6,
        Biome::CrystalField if joined_glacier => 4,
        Biome::CrystalField => 9,
        Biome::MossHollow => 10,
    }
}

fn formation(biome: Biome) -> Piece {
    match biome {
        Biome::IceSheet => Piece::Ice,
        Biome::MossHollow => Piece::Roots,
        _ => Piece::Crystals,
    }
}

/// How many ridges stand round a zone's edge. The warm hollow keeps no ice
/// slabs: among the fungus they read as flat blue shards.
fn shelves_in(region: &Region, joined_glacier: bool) -> u32 {
    match region.biome {
        Biome::Camp => 10,
        Biome::CrystalField if !joined_glacier => 6,
        _ => 0,
    }
}

fn moss_rock_scale(zone: u32, index: u32) -> f32 {
    2.9 + hash(zone, index, 0x477a) * 0.6
}

/// A baked section's mineral beds that belong to `region`, and their sizes.
fn mineral_beds(replay: &Replay, regions: &[Region], region: &Region) -> Vec<(Vec2, f32)> {
    if region.biome != Biome::CrystalField {
        return Vec::new();
    }
    landform_patch::section_anchors(&replay.map, "mineral")
        .into_iter()
        .filter(|&(at, _)| {
            regions
                .iter()
                .min_by(|a, b| a.center.distance(at).total_cmp(&b.center.distance(at)))
                .is_some_and(|nearest| nearest.zone == region.zone)
        })
        .collect()
}

pub(super) fn place_beds(
    plots: &mut Plots,
    replay: &Replay,
    regions: &[Region],
    region: &Region,
    ground: &dyn Fn(Vec2) -> f32,
) {
    for (index, (at, size)) in mineral_beds(replay, regions, region)
        .into_iter()
        .enumerate()
    {
        plots.place(
            Want {
                key: (region.zone, Piece::Bed, index as u32),
                at,
                reach: Model::Crystals.reach() * (0.6 + 0.5 * size),
                round: None,
            },
            ground,
            |_| true,
        );
    }
}

/// Give a zone's crystals, ice, roots and edge ridges their places.
pub(super) fn place_formations(
    plots: &mut Plots,
    replay: &Replay,
    region: &Region,
    transect: Option<TransectPlacement>,
    ground: &dyn Fn(Vec2) -> f32,
) {
    let joined_glacier = is_rime_glass_zone(&replay.map, region.zone);
    let piece = formation(region.biome);
    let clearance = if piece == Piece::Ice { 20.0 } else { 13.0 };
    for index in 0..formations(region, joined_glacier) {
        let reach = match piece {
            Piece::Ice => 11.0,
            Piece::Roots => 8.0,
            // Alternate spots hold loose shards alone.
            _ if index % 2 == 1 => 2.0,
            _ => Model::Crystals.reach() * cluster_scale(index),
        };
        plots.place(
            Want {
                key: (region.zone, piece, index),
                at: spot(region, index, region.radius),
                reach,
                round: Some(region.center),
            },
            ground,
            |at| {
                !(piece == Piece::Roots && transect.is_some_and(|place| place.clears_crawler(at)))
                    && !near_route(at, replay, clearance)
                    && !near_resource(at, region.zone, replay, clearance + 2.0)
            },
        );
    }
    // Edge ridges stand in route-free pockets so road mouths and labels stay
    // legible.
    for index in 0..shelves_in(region, joined_glacier) {
        plots.place(
            Want {
                key: (region.zone, Piece::Shelf, index),
                at: spot(region, index + 15, region.radius * 1.05),
                reach: Model::Shelf.reach(),
                round: Some(region.center),
            },
            ground,
            |at| {
                !near_route(at, replay, 15.0)
                    && (region.biome != Biome::Camp
                        || at.distance(region.center) >= STATION_CLEARANCE)
            },
        );
    }
}

pub(super) fn place_moss_rocks(
    plots: &mut Plots,
    replay: &Replay,
    region: &Region,
    transect: Option<TransectPlacement>,
    ground: &dyn Fn(Vec2) -> f32,
) {
    if region.biome != Biome::MossHollow {
        return;
    }
    for index in 0..2 {
        plots.place(
            Want {
                key: (region.zone, Piece::MossRocks, index),
                at: spot(region, index + 40, region.radius * 1.22),
                reach: Model::MossRocks.reach() * moss_rock_scale(region.zone, index),
                round: Some(region.center),
            },
            ground,
            |at| {
                !transect.is_some_and(|place| place.clears_crawler(at))
                    && !near_route(at, replay, 14.0)
            },
        );
    }
}

#[allow(clippy::too_many_arguments)]
pub fn spawn_dressing(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    construction: Option<Res<super::surface_layers::Construction>>,
    terrain: Res<IsoTerrain>,
    refresh: Option<Res<super::discovery::DiscoveryRefresh>>,
    existing: Query<(
        Entity,
        &DressingZone,
        Option<&super::surface_layers::StagedLayer>,
    )>,
    asset_server: Res<AssetServer>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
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
    let surface_handle = construction.map_or_else(
        || terrain.surface(),
        |construction| construction.primary.clone(),
    );
    let terrain_material = construction.map_or_else(
        || terrain.material(),
        |construction| construction.material.clone(),
    );
    let material = materials.add(StandardMaterial {
        base_color: Color::WHITE,
        perceptual_roughness: 0.87,
        cull_mode: None,
        ..default()
    });
    let public_regions = regions::regions(replay);
    let transect = public_transect(replay, &public_regions);
    let plots = seating::plots(replay, &public_regions, construction);
    let drawn = |p| super::surface_layers::height(p, &public_regions, replay, construction);
    // Initial reference dressing retains its accepted authored policy.
    // A detached replacement follows its future constructor, as generated
    // maps do, including local relief and authored landform patches.
    let generated =
        rime_glass_sites(&replay.map).is_none() && moss_vent_sites(&replay.map).is_none();
    let ground_at = |p| {
        if generated || construction.is_some() {
            super::surface_layers::height(p, &public_regions, replay, construction)
        } else {
            height_at(p)
        }
    };
    for region in public_regions
        .iter()
        .filter(|region| super::discovery::detail_zone(refresh.as_deref(), region.zone))
    {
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
            if near_route(at, replay, 13.0) {
                continue;
            }
            let scale = if region.biome == Biome::MossHollow {
                3.5 + hash(region.zone, index, 0x31ac) * 3.5
            } else {
                5.0 + hash(region.zone, index, 0x31ac) * 5.5
            };
            if !generated && transect.is_some_and(|place| place.touches(at, scale * 1.4)) {
                continue;
            }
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
                    let rise =
                        super::surface_layers::height(q, &public_regions, replay, construction)
                            - height_at(q);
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
        let mut clusters = Vec::new();
        let mut shelves = Vec::new();
        let mineral_beds = mineral_beds(replay, &public_regions, region);
        for index in 0..formations(region, joined_glacier) {
            let piece = formation(region.biome);
            let Some(at) = plots.at(region.zone, piece, index) else {
                continue;
            };
            let p = Vec3::new(at.x, drawn(at) + 0.2, at.y);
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
                        (joined_glacier, plates),
                        drawn,
                        |at| plots.open(at, 1.5, piece),
                    ));
                }
                Biome::MossHollow => {
                    moss_formation(&mut kit, p, seed, index, drawn);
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
            for index in 0..shelves_in(region, joined_glacier) {
                let Some(at) = plots.at(region.zone, Piece::Shelf, index) else {
                    continue;
                };
                let p = Vec3::new(at.x, ground_at(at) + 0.2, at.y);
                let seed = hash(region.zone, index, 0x31b9);
                if generated {
                    // Calving shelves occupy the ridge footprint on the
                    // expedition maps. Sink both ends into the terrain.
                    shelves.push(rooted(
                        Model::Shelf,
                        Stand {
                            at,
                            yaw: seed * std::f32::consts::TAU,
                            scale: Vec3::new(1., 0.67 + seed * 0.51, 0.78),
                            lift: -0.62,
                        },
                        ground_at,
                    ));
                    continue;
                }
                let blue = [
                    Color::srgb(0.50, 0.69, 0.75),
                    Color::srgb(0.40, 0.60, 0.70),
                    Color::srgb(0.66, 0.79, 0.80),
                    Color::srgb(0.23, 0.39, 0.53),
                    Color::srgb(0.35, 0.52, 0.63),
                    Color::srgb(0.78, 0.87, 0.84),
                ];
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
            let turn =
                hash(region.zone, (at.x * 7.0 + at.y) as u32, 0x2c31) * std::f32::consts::TAU;
            clusters.push(rooted(
                Model::Crystals,
                Stand {
                    at,
                    yaw: turn,
                    scale: Vec3::splat(0.6 + 0.5 * size),
                    lift: -0.9,
                },
                drawn,
            ));
        }
        for (path, field) in [
            ("embedded://mesh/thaw_crystal_cluster.glb#Scene0", clusters),
            ("embedded://mesh/thaw_crystal_cluster.glb#Scene1", shelves),
        ] {
            for transform in field {
                super::surface_layers::spawn(
                    &mut commands,
                    construction,
                    (
                        DespawnOnExit(ViewState::Ready),
                        DressingZone(region.zone),
                        super::iso_eye_ground::EyeScale::new(
                            super::iso_eye_ground::EYE_CRYSTAL_SCALE,
                        ),
                        WorldAssetRoot(asset_server.load(path)),
                        RenderLayers::layer(0),
                        transform,
                        Visibility::Hidden,
                    ),
                );
            }
        }
        if !swatches.positions.is_empty() {
            let positions = swatches.positions.clone();
            let accents = swatches.colors.iter().map(|color| color[3]).collect();
            let mut surface = swatches.finish();
            let handle = meshes.reserve_handle();
            let swatch = GroundSwatch::new(handle.clone(), &positions, accents, replay);
            if let Some(source) = meshes.get(&surface_handle) {
                swatch.shade(source, &mut surface);
            }
            meshes
                .insert(handle.id(), surface)
                .expect("reserved swatch handle");
            super::surface_layers::spawn(
                &mut commands,
                construction,
                (
                    DespawnOnExit(ViewState::Ready),
                    DressingZone(region.zone),
                    Mesh3d(handle),
                    MeshMaterial3d(terrain_material.clone()),
                    swatch,
                    RenderLayers::layer(0),
                    Transform::default(),
                    Visibility::Hidden,
                ),
            );
        }
        if kit.positions.is_empty() {
            continue;
        }
        // Here the kit holds nothing but the loose shards round the clusters.
        let shards = generated && region.biome == Biome::CrystalField;
        super::surface_layers::spawn(
            &mut commands,
            construction,
            (
                DespawnOnExit(ViewState::Ready),
                DressingZone(region.zone),
                super::melt::Sinks(shards),
                Mesh3d(meshes.add(kit.finish())),
                MeshMaterial3d(material.clone()),
                RenderLayers::layer(0),
                Transform::default(),
                Visibility::Hidden,
            ),
        );
        if region.biome == Biome::MossHollow {
            for index in 0..2 {
                let Some(at) = plots.at(region.zone, Piece::MossRocks, index) else {
                    continue;
                };
                let scale = moss_rock_scale(region.zone, index);
                super::surface_layers::spawn(
                    &mut commands,
                    construction,
                    (
                        DespawnOnExit(ViewState::Ready),
                        DressingZone(region.zone),
                        WorldAssetRoot(
                            asset_server.load("embedded://mesh/thaw_moss_rocks.glb#Scene0"),
                        ),
                        RenderLayers::layer(0),
                        seating::seat(
                            Model::MossRocks,
                            Stand {
                                at,
                                yaw: hash(region.zone, index, 0x4cba) * std::f32::consts::TAU,
                                scale: Vec3::splat(scale),
                                lift: scale * 0.55,
                            },
                            &[1.0],
                            drawn,
                        ),
                        Visibility::Hidden,
                    ),
                );
            }
        }
    }
}

pub fn update_dressing(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    preparation: Option<Res<super::surface_prepare::SurfacePreparation>>,
    construction: Option<Res<super::surface_layers::Construction>>,
    mut last: Local<super::surface_layers::SceneryVisibilityState>,
    mut dressing: Query<(
        Ref<DressingZone>,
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
    for (zone, staged, mut visible) in &mut dressing {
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

#[cfg(test)]
pub(crate) mod tests {
    use super::*;
    use crate::art::{discovery, iso_geothermal_site, iso_richness};
    use crate::overlay_fog::{FogState, FogView, NodeFog};
    use crate::replay::{Frame, NodeFrame, Replay, ReplayRes};

    pub(crate) fn visibility_app(update_before_builders: bool) -> App {
        visibility_app_inner(update_before_builders, false)
    }
    pub(crate) fn visibility_app_with_propagation(update_before_builders: bool) -> App {
        visibility_app_inner(update_before_builders, true)
    }
    fn visibility_app_inner(update_before_builders: bool, propagate: bool) -> App {
        let mut replay = Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
        let mut node = replay.map.resources[0].clone();
        node.id = 9001;
        node.zone_id = 3;
        node.resource_type = "geothermal_ore".into();
        node.x = None;
        node.y = None;
        let mut moss = node.clone();
        moss.id = 9002;
        moss.zone_id = 4;
        moss.resource_type = "xenoflora_sample".into();
        replay.map.resources = vec![node, moss];
        dressed_app(replay, update_before_builders, propagate)
    }
    /// The scenery's own spawn systems over `replay`, without a GPU.
    pub(crate) fn dressed_app(
        replay: Replay,
        update_before_builders: bool,
        propagate: bool,
    ) -> App {
        let mut app = App::new();
        app.add_plugins((
            MinimalPlugins,
            bevy::asset::AssetPlugin::default(),
            bevy::state::app::StatesPlugin,
        ))
        .init_asset::<bevy::world_serialization::WorldAsset>()
        .init_asset::<bevy::gltf::Gltf>()
        .init_asset::<Image>()
        .init_asset::<Mesh>()
        .init_asset::<StandardMaterial>()
        .init_asset::<AnimationGraph>()
        .init_asset::<AnimationClip>()
        .init_asset::<super::super::iso_thermal_material::ThermalTerrainMaterial>()
        .init_resource::<super::super::iso_horizon::RingCache>()
        .init_resource::<discovery::DiscoveryRefresh>()
        .init_state::<ViewState>()
        .insert_resource(ReplayRes(replay))
        .insert_resource(FogView::default())
        .insert_resource(crate::playback::Playback {
            tick: 0.0,
            playing: false,
            speed_idx: 0,
            following: false,
        })
        .insert_resource(crate::look::parse(crate::look::EMBEDDED, "full").unwrap())
        .add_systems(
            OnEnter(ViewState::Ready),
            (
                super::super::iso_world::spawn_world,
                discovery::initial,
                spawn_dressing,
                iso_richness::spawn_richness,
                iso_geothermal_site::spawn_sites,
            )
                .chain(),
        )
        .add_systems(OnExit(ViewState::Ready), discovery::clear);
        let builders = (
            discovery::begin,
            spawn_dressing.run_if(discovery::active),
            iso_richness::spawn_richness.run_if(discovery::active),
            iso_geothermal_site::spawn_sites.run_if(discovery::active),
            discovery::finish,
        )
            .chain();
        let updates = (
            update_dressing,
            iso_richness::update_richness,
            iso_geothermal_site::update_sites,
        )
            .chain();
        if update_before_builders {
            app.add_systems(
                Update,
                (updates, builders)
                    .chain()
                    .run_if(in_state(ViewState::Ready)),
            );
        } else {
            app.add_systems(
                Update,
                (builders, updates)
                    .chain()
                    .run_if(in_state(ViewState::Ready)),
            );
        }
        if propagate {
            app.init_asset::<bevy::mesh::skinning::SkinnedMeshInverseBindposes>()
                .add_plugins(bevy::camera::visibility::VisibilityPlugin);
        }
        app.world_mut()
            .resource_mut::<NextState<ViewState>>()
            .set(ViewState::Ready);
        app.update();
        app.update();
        app
    }

    #[test]
    fn authored_blade_endpoints_are_finite_and_keep_old_finite_bytes() {
        let mut repaired_positions = 0;
        let mut repaired_normals = 0;
        for index in 0..10 {
            let seed = hash(4, index, 5);
            for j in [0, 2, 4, 6] {
                let angle =
                    seed * std::f32::consts::TAU + index as f32 * 0.38 + j as f32 * 2.399_963;
                let dir = Vec3::new(angle.cos(), 0.0, angle.sin());
                let reach = 4.2 + hash(index + 19, j, 0x64bd) * 2.6;
                let root = Vec3::new(-132.0, 23.0, -11.0) + dir * (reach * 0.73) + Vec3::Y * 0.03;
                let tip = root + dir * 1.7 + Vec3::Y * (0.52 + seed * 0.32);
                let width = 0.55;
                let turn = angle + 1.5;
                let colors = [
                    Color::srgb(0.32, 0.39, 0.27),
                    Color::srgb(0.43, 0.45, 0.30),
                    Color::srgb(0.37, 0.43, 0.29),
                ];
                let mut current = KitMesh::default();
                current.blade(root, tip, width, turn, &colors);
                // Independently reproduce the original author, including
                // its fractional power at the f32 sine endpoint.
                let mut original = KitMesh::default();
                let along = tip - root;
                let sideways = Vec3::new(turn.cos(), 0.0, turn.sin());
                let mut last = [root; 3];
                for step in 1..=6 {
                    let t = step as f32 / 6.0;
                    let spread = width * (t * std::f32::consts::PI).sin().powf(0.74);
                    let center =
                        root + along * t + Vec3::Y * (t * std::f32::consts::PI).sin() * 0.8;
                    let curl = sideways * (t * std::f32::consts::TAU).sin() * width * 0.13;
                    let next = [
                        center - sideways * spread + curl,
                        center + Vec3::Y * (spread * 0.19) + curl,
                        center + sideways * spread + curl,
                    ];
                    for half in 0..2 {
                        original.quad_up(
                            last[half],
                            last[half + 1],
                            next[half + 1],
                            next[half],
                            colors[if half == 0 { 0 } else { 2 }],
                        );
                    }
                    last = next;
                }
                assert_eq!(current.positions.len(), original.positions.len());
                for (old, new) in original.positions.iter().zip(&current.positions) {
                    assert!(Vec3::from_array(*new).is_finite());
                    if Vec3::from_array(*old).is_finite() {
                        assert_eq!(old.map(f32::to_bits), new.map(f32::to_bits));
                    } else {
                        repaired_positions += 1;
                    }
                }
                for (vertex, (old, new)) in
                    original.normals.iter().zip(&current.normals).enumerate()
                {
                    assert!(Vec3::from_array(*new).is_finite());
                    let triangle = vertex / 3 * 3;
                    if original.positions[triangle..triangle + 3]
                        .iter()
                        .all(|p| Vec3::from_array(*p).is_finite())
                    {
                        assert_eq!(old.map(f32::to_bits), new.map(f32::to_bits));
                    } else {
                        repaired_normals += 1;
                    }
                }
                assert_eq!(original.colors, current.colors);
                assert!(
                    current
                        .positions
                        .iter()
                        .any(|p| Vec3::from_array(*p).distance(tip) < 0.00001)
                );
            }
        }
        println!(
            "authored 40 blades: repaired positions={repaired_positions}, normals={repaired_normals}; old finite positions and valid-triangle normal bytes unchanged"
        );
        assert!(repaired_positions > 0 && repaired_normals > 0);
    }

    #[test]
    fn staged_procedural_moss_roots_use_prepared_terrain() {
        use super::super::surface_layers::{Construction, StagedLayer};
        use bevy::ecs::system::RunSystemOnce;
        use bevy::mesh::VertexAttributeValues;
        let (mut app, author) = super::super::surface_layers::tests::future_terrain_fixture(true);
        for _ in 0..author.map.zones.len() {
            app.world_mut().run_system_once(discovery::begin).unwrap();
            app.world_mut().run_system_once(spawn_dressing).unwrap();
            app.world_mut().run_system_once(discovery::finish).unwrap();
        }
        let meshes: Vec<_> = app
            .world_mut()
            .query::<(&DressingZone, &StagedLayer, &Mesh3d)>()
            .iter(app.world())
            .filter(|(zone, _, _)| zone.zone() == 4)
            .map(|(_, _, mesh)| mesh.0.clone())
            .collect();
        assert_eq!(
            meshes.len(),
            1,
            "actual selected-zone queue must emit the moss kit"
        );
        let Some(VertexAttributeValues::Float32x3(actual)) = app
            .world()
            .resource::<Assets<Mesh>>()
            .get(&meshes[0])
            .unwrap()
            .attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!("production kit positions missing");
        };
        assert!(
            actual
                .iter()
                .all(|position| Vec3::from_array(*position).is_finite())
        );
        let construction = app.world().resource::<Construction>();
        let replay = &construction.replay;
        let public = regions::regions(replay);
        let region = public.iter().find(|region| region.zone == 4).unwrap();
        assert_eq!(region.biome, Biome::MossHollow);
        assert!(rime_glass_sites(&replay.map).is_some() || moss_vent_sites(&replay.map).is_some());
        assert!(!is_rime_glass_zone(&replay.map, 4));
        let plots = seating::plots(replay, &public, Some(construction));
        let mut sensitive_roots = 0;
        for index in 0..10 {
            let Some(at) = plots.at(4, Piece::Roots, index) else {
                continue;
            };
            let future =
                super::super::surface_layers::height(at, &public, replay, Some(construction));
            if (future - height_at(at)).abs() < 5.0 {
                continue;
            }
            sensitive_roots += 1;
            // Keep the authored shape as the reference. This assertion tests
            // its actual production placement against the future surface,
            // not a replacement geometry author or an expected root count.
            let mut shape = KitMesh::default();
            moss_formation(
                &mut shape,
                Vec3::new(at.x, future + 0.2, at.y),
                hash(4, index, 5),
                index,
                |p| super::super::surface_layers::height(p, &public, replay, Some(construction)),
            );
            assert!(
                shape
                    .positions
                    .iter()
                    .all(|position| Vec3::from_array(*position).is_finite())
            );
            for expected in &shape.positions {
                assert!(
                    actual.iter().any(|vertex| (Vec3::from_array(*vertex)
                        - Vec3::from_array(*expected))
                    .abs()
                    .max_element()
                        < 0.00001),
                    "prepared moss root missing at {at:?}, expected={expected:?}, future={future}, legacy={}",
                    height_at(at)
                );
            }
        }
        assert!(
            sensitive_roots > 0,
            "fixture must expose a changed support height"
        );
    }

    fn layer_visibility(app: &mut App) -> Vec<(u8, u32, bool)> {
        let mut values = Vec::new();
        for (zone, visibility) in app
            .world_mut()
            .query::<(&DressingZone, &Visibility)>()
            .iter(app.world())
        {
            values.push((0, zone.zone(), *visibility != Visibility::Hidden));
        }
        for (zone, visibility) in app
            .world_mut()
            .query::<(&iso_richness::ColonyZone, &Visibility)>()
            .iter(app.world())
        {
            values.push((1, zone.zone(), *visibility != Visibility::Hidden));
        }
        for (zone, visibility) in app
            .world_mut()
            .query::<(&iso_geothermal_site::GeothermalSite, &Visibility)>()
            .iter(app.world())
        {
            values.push((2, zone.zone(), *visibility != Visibility::Hidden));
        }
        values.sort_unstable();
        values
    }

    fn discover(app: &mut App, id: u64, zone: u32, kind: &str) {
        let mut replay = app.world_mut().resource_mut::<ReplayRes>();
        let mut node = replay.map.resources[0].clone();
        node.id = id;
        node.zone_id = zone;
        node.resource_type = kind.into();
        replay.map.resources.push(node);
        replay.generation += 1;
    }

    fn drain(app: &mut App) {
        let frames = app.world().resource::<ReplayRes>().map.zones.len() + 2;
        for _ in 0..frames {
            app.update();
        }
        assert!(
            !app.world()
                .resource::<discovery::DiscoveryRefresh>()
                .pending()
        );
    }

    fn assert_existing_layers_survive_refresh(update_before_builders: bool) {
        let mut app = visibility_app(update_before_builders);
        let baseline: Vec<_> = layer_visibility(&mut app)
            .into_iter()
            .filter(|(_, zone, _)| [3, 4].contains(zone))
            .collect();
        for layer in [0, 1, 2] {
            assert!(
                baseline
                    .iter()
                    .any(|(kind, _, shown)| *kind == layer && *shown)
            );
        }
        assert!(baseline.iter().all(|(_, _, shown)| *shown));
        discover(&mut app, 9003, 5, "cryo_crystal");
        drain(&mut app);
        let refreshed: Vec<_> = layer_visibility(&mut app)
            .into_iter()
            .filter(|(_, zone, _)| [3, 4].contains(zone))
            .collect();
        assert!(
            layer_visibility(&mut app)
                .iter()
                .all(|(_, _, shown)| *shown)
        );
        assert_eq!(
            refreshed, baseline,
            "production replacements must initialize current fog visibility"
        );
        let settled = layer_visibility(&mut app);
        drain(&mut app);
        assert_eq!(
            layer_visibility(&mut app),
            settled,
            "no duplicate layers after the queue drains"
        );
    }

    #[test]
    fn queued_layers_keep_current_visibility_after_builders() {
        assert_existing_layers_survive_refresh(false);
    }

    #[test]
    fn queued_layers_keep_current_visibility_before_deferred_builders() {
        assert_existing_layers_survive_refresh(true);
    }

    #[test]
    fn queued_layers_keep_unknown_and_remembered_fog_honest() {
        let mut app = visibility_app(true);
        {
            let zones: Vec<_> = app
                .world()
                .resource::<ReplayRes>()
                .map
                .zones
                .iter()
                .map(|zone| zone.id)
                .collect();
            let mut fog = app.world_mut().resource_mut::<FogView>();
            fog.on = true;
            fog.focus = Some(0);
            for zone in zones {
                fog.zones.insert(zone, FogState::Never);
            }
            fog.zones.insert(4, FogState::Remembered);
            fog.nodes.insert(
                9001,
                NodeFog {
                    state: FogState::Remembered,
                    remembered: Some(12.0),
                    seen: Some(1),
                },
            );
        }
        app.update();
        discover(&mut app, 9003, 5, "cryo_crystal");
        drain(&mut app);
        let layers = layer_visibility(&mut app);
        assert!(layers.iter().any(|(_, zone, shown)| *zone == 4 && *shown));
        assert!(
            layers
                .iter()
                .filter(|(_, zone, _)| *zone != 4)
                .all(|(_, _, shown)| !*shown)
        );
        {
            let mut fog = app.world_mut().resource_mut::<FogView>();
            fog.zones.insert(3, FogState::InView);
            fog.nodes.get_mut(&9001).unwrap().state = FogState::InView;
        }
        app.update();
        discover(&mut app, 9004, 5, "xenoflora_sample");
        drain(&mut app);
        assert!(
            layer_visibility(&mut app)
                .iter()
                .filter(|(_, zone, _)| [3, 4].contains(zone))
                .all(|(_, _, shown)| *shown)
        );
        {
            let mut fog = app.world_mut().resource_mut::<FogView>();
            fog.zones.insert(6, FogState::InView);
            fog.nodes.insert(
                9005,
                NodeFog {
                    state: FogState::InView,
                    remembered: None,
                    seen: Some(2),
                },
            );
        }
        discover(&mut app, 9005, 6, "geothermal_ore");
        drain(&mut app);
        assert!(
            layer_visibility(&mut app).contains(&(2, 6, true)),
            "a newly required resource site uses current node fog after the queue drains"
        );
    }

    #[test]
    fn queued_layers_obey_current_stock_after_refill_and_reset() {
        let mut app = visibility_app(false);
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            replay.frames = [0.0, 0.0, 8.0]
                .into_iter()
                .enumerate()
                .map(|(tick, q)| Frame {
                    tick: tick as u64,
                    nodes: Some(vec![NodeFrame {
                        id: 9002,
                        q,
                        acc: true,
                        by: None,
                    }]),
                    ..default()
                })
                .collect();
        }
        let colony_count = |app: &mut App| {
            app.world_mut()
                .query_filtered::<&Visibility, With<iso_geothermal_site::WarmCrevice>>()
                .iter(app.world())
                .filter(|visibility| **visibility != Visibility::Hidden)
                .count()
        };
        app.update();
        assert_eq!(colony_count(&mut app), 0);
        discover(&mut app, 9003, 5, "cryo_crystal");
        drain(&mut app);
        assert_eq!(
            colony_count(&mut app),
            0,
            "new resource root uses depleted public stock"
        );
        app.world_mut()
            .resource_mut::<crate::playback::Playback>()
            .tick = 2.0;
        app.update();
        assert_eq!(
            colony_count(&mut app),
            1,
            "refill is visible without a fog change"
        );
        app.world_mut()
            .resource_mut::<crate::playback::Playback>()
            .tick = 1.0;
        app.update();
        assert_eq!(colony_count(&mut app), 0, "rewind uses that frame's stock");
        discover(&mut app, 9004, 6, "xenoflora_sample");
        app.update();
        assert!(
            app.world()
                .resource::<discovery::DiscoveryRefresh>()
                .pending()
        );
        app.world_mut()
            .resource_mut::<NextState<ViewState>>()
            .set(ViewState::Waiting);
        app.update();
        assert!(
            !app.world()
                .resource::<discovery::DiscoveryRefresh>()
                .pending()
        );
        assert!(layer_visibility(&mut app).is_empty());
        app.world_mut()
            .resource_mut::<NextState<ViewState>>()
            .set(ViewState::Ready);
        app.update();
        drain(&mut app);
        assert!(!layer_visibility(&mut app).is_empty());
        assert!(
            layer_visibility(&mut app)
                .iter()
                .all(|(_, _, shown)| *shown)
        );
    }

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
        for triangle in kit.positions.as_chunks::<3>().0.iter() {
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
        // Its feet go in and nothing else does.
        let (feet, rest): (Vec<f32>, Vec<f32>) =
            kit.positions.iter().map(|p| p[1]).partition(|y| *y < 42.0);
        assert!(!feet.is_empty() && feet.iter().all(|y| *y > 41.8));
        assert!(!rest.is_empty() && rest.iter().all(|y| *y > 42.5));
        let mut edges = std::collections::BTreeMap::new();
        for triangle in kit.positions.as_chunks::<3>().0.iter() {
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
