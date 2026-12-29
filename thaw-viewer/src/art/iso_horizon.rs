//! The far terrain ring: low-detail ground from the edge of the detailed
//! terrain (`iso_world::terrain_bounds`) out past the first-person haze,
//! rising to a closed horizon of ice and rock massifs.
//!
//! In first person the eye stands on the map and looks out across it, so
//! whatever lies past the terrain edge is on screen. The ring keeps that
//! from being a void: its inner edge takes the detailed terrain's own edge
//! vertices and heights, so the two meet without a crack; its relief is the
//! public analytic ground (`height_at`, `mass_height` and the route bed)
//! plus large ridges that rise with the distance past the edge, so every
//! line of sight ends on ground above the horizon. The aerial fog of the
//! first-person look softens the massifs and covers the ring's outer rim.
//!
//! The ring depends only on the public map layout: no seat knowledge, no
//! terrain state, no frame. Its material is the terrain material with no
//! thaw state (no vent mouths, no field, no scanned face), its layer
//! weights the frozen ones a view that knows nothing gets. It is spawned
//! in every camera; the isometric cameras frame the detailed terrain, so
//! it only fills the corners of very wide viewports there. It casts no
//! shadow, so it can never darken the map.

use bevy::asset::RenderAssetUsages;
use bevy::camera::visibility::RenderLayers;
use bevy::light::NotShadowCaster;
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::prelude::*;

use crate::live::ViewState;
use crate::replay::{MapData, ReplayRes};

use super::iso_corridor;
use super::iso_mass::mass_height;
use super::iso_surface::ground_height_on_map;
use super::iso_thermal_material::{ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B, ThermalTerrainMaterial};
use super::iso_world::{height_at, landform_sample, terrain_colors, terrain_splats};
use super::landform_patch;

/// How far the ring runs past the detailed terrain's farthest corner. The
/// first-person haze is all but opaque there by day, and from 900 units at
/// night, and the eye can stand at the terrain edge.
pub(crate) const RING_REACH: f32 = 1600.0;
/// Rows from the terrain edge to the rim, spaced quadratically: about a
/// unit apart at the seam, where the eye can stand close, and tens of
/// units at the rim, deep in the haze.
const ROWS: usize = 72;
/// Foothills: they rise over this distance past the edge, to this height.
const FOOT_REACH: f32 = 380.0;
const FOOT_HEIGHT: f32 = 46.0;
/// The back wall: low ground that rises between these distances past the
/// edge to between 1.2 and 2.2 times `WALL_HEIGHT`, so every direction closes
/// even between massifs.
const MASSIF_FROM: f32 = 120.0;
const MASSIF_TO: f32 = 1300.0;
const WALL_HEIGHT: f32 = 80.0;
/// The massifs round the horizon (`MASSIFS` of them, spaced unevenly).
const MASSIFS: u32 = 26;

fn smooth(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// The public ground the detailed terrain is built from (before any baked
/// landform patch a view may know).
fn public(p: Vec2, map: &MapData) -> f32 {
    height_at(p) + mass_height(p, map) + iso_corridor::height(p, map)
}

/// Distance from `p` to the detailed terrain's rectangle, 0 inside it.
fn outside(p: Vec2, lo: Vec2, hi: Vec2) -> f32 {
    (lo - p).max(p - hi).max(Vec2::ZERO).length()
}

/// A fixed hash of two integers and a salt, 0 to 1. Layout only: no seed,
/// no frame.
fn hash(a: i32, b: i32, salt: u32) -> f32 {
    let mut v = (a as u32).wrapping_mul(0x9e37_79b9)
        ^ (b as u32).wrapping_mul(0x7feb_352d)
        ^ salt.wrapping_mul(0x846c_a68b);
    v ^= v >> 16;
    v = v.wrapping_mul(0x7feb_352d);
    v ^= v >> 15;
    v = v.wrapping_mul(0x846c_a68b);
    v ^= v >> 16;
    (v & 0x00ff_ffff) as f32 / 16_777_215.0
}

/// Smooth value noise over a lattice of `cell` units, 0 to 1.
fn value_noise(p: Vec2, cell: f32, salt: u32) -> f32 {
    let q = p / cell;
    let i = q.floor();
    let f = q - i;
    let u = f * f * (Vec2::splat(3.0) - 2.0 * f);
    let (x, y) = (i.x as i32, i.y as i32);
    let a = hash(x, y, salt);
    let b = hash(x + 1, y, salt);
    let c = hash(x, y + 1, salt);
    let d = hash(x + 1, y + 1, salt);
    let ab = a + (b - a) * u.x;
    let cd = c + (d - c) * u.x;
    ab + (cd - ab) * u.y
}

/// Ridged fractal noise: sharp crests where the noise crosses its middle,
/// over `octaves` halvings of `cell`. 0 to 1, irregular in every direction.
fn ridged(p: Vec2, cell: f32, octaves: u32, salt: u32) -> f32 {
    let mut sum = 0.0;
    let mut norm = 0.0;
    let mut amp = 1.0;
    let mut cell = cell;
    for octave in 0..octaves {
        let n = value_noise(p, cell, salt.wrapping_add(octave * 0x3c6e_f372));
        let r = 1.0 - (2.0 * n - 1.0).abs();
        sum += r * r * amp;
        norm += amp;
        amp *= 0.5;
        cell *= 0.5;
    }
    sum / norm
}

/// Plain fractal noise, 0 to 1.
fn fbm(p: Vec2, cell: f32, octaves: u32, salt: u32) -> f32 {
    let mut sum = 0.0;
    let mut norm = 0.0;
    let mut amp = 1.0;
    let mut cell = cell;
    for octave in 0..octaves {
        sum += value_noise(p, cell, salt.wrapping_add(octave * 0x6b43_a9b5)) * amp;
        norm += amp;
        amp *= 0.5;
        cell *= 0.5;
    }
    sum / norm
}

/// One massif on the horizon: its bearing from the map's middle, its half
/// width in radians, how far past the terrain edge its crest stands and how
/// deep it runs, its height, and its shape (0 a broad ice dome, 1 a sharp
/// rock peak).
#[derive(Clone, Copy, Debug)]
struct Massif {
    bearing: f32,
    half_width: f32,
    distance: f32,
    depth: f32,
    height: f32,
    sharp: f32,
}

/// The massifs: unevenly spaced bearings, layered at near, middle and far
/// distances, with heights that grow with distance so far ranges show over
/// near ones. The public footprint determines the profile and orientation
/// for all cameras and for both incremental and whole terrain preparation.
fn massifs(map: &MapData) -> Vec<Massif> {
    use super::iso_mass::{Landscape, landscape};
    let (turn, reach, scale, sharpness) = match landscape(map) {
        Landscape::Original => (0.0, 1.0, 1.0, 0.0),
        Landscape::Bowl => (0.61, 0.67, 1.31, 0.13),
        Landscape::Ridge => (1.4, 0.73, 1.47, 0.2),
        Landscape::Valley => (0.8, 0.83, 1.13, -0.12),
        Landscape::Sheltered => (2.56, 0.69, 1.19, -0.25),
        Landscape::Exposed => (-0.48, 0.81, 1.26, 0.12),
    };
    let gaps: Vec<f32> = (0..MASSIFS)
        .map(|i| 0.35 + 1.3 * hash(i as i32, 0, 0x51ed_270b))
        .collect();
    let total: f32 = gaps.iter().sum();
    let mut bearing = turn + hash(0, 1, 0x2a17_1c3d) * std::f32::consts::TAU;
    gaps.iter()
        .enumerate()
        .map(|(i, gap)| {
            let i = i as i32;
            bearing += gap / total * std::f32::consts::TAU;
            let layer = hash(i, 2, 0x7a3c_9d11);
            let distance = (320.0 + 880.0 * layer) * reach;
            let broad = hash(i, 3, 0x1b87_3a5f);
            let half_width = 0.11 + 0.30 * broad * broad + 0.05 * hash(i, 4, 0x6c1d_e4b3);
            // A narrow massif stands lower, so none reads as a lone spire.
            let stature = 0.45 + 0.55 * (half_width / 0.3).min(1.0);
            Massif {
                bearing,
                half_width,
                distance,
                depth: 160.0 + 260.0 * hash(i, 5, 0x0f3b_8c27),
                height: (50.0 + 120.0 * hash(i, 6, 0x4d2e_9a61))
                    * (0.55 + 0.9 * layer)
                    * stature
                    * scale,
                sharp: (if broad > 0.62 {
                    0.15 * hash(i, 7, 0x33a1_5e9d)
                } else {
                    0.35 + 0.45 * hash(i, 7, 0x33a1_5e9d)
                } + sharpness)
                    .clamp(0.0, 1.0),
            }
        })
        .collect()
}

/// The difference of two bearings, -pi to pi.
fn bearing_gap(a: f32, b: f32) -> f32 {
    let d = (a - b).rem_euclid(std::f32::consts::TAU);
    if d > std::f32::consts::PI {
        d - std::f32::consts::TAU
    } else {
        d
    }
}

/// A smooth maximum: `a` or `b`, rounded where they meet over `k`.
fn smax(a: f32, b: f32, k: f32) -> f32 {
    if k <= 0.0001 {
        return a.max(b);
    }
    let h = (0.5 + 0.5 * (a - b) / k).clamp(0.0, 1.0);
    b + (a - b) * h + k * h * (1.0 - h)
}

/// The horizon's relief past the edge at `p`, `s` past it: the back wall,
/// and the massifs that rise from it, with crags on their steep ones.
fn horizon_relief(p: Vec2, s: f32, middle: Vec2, ranges: &[Massif]) -> f32 {
    let bearing = (p - middle).to_angle();
    let rise = smooth(MASSIF_FROM, MASSIF_TO, s);
    // The back wall varies slowly round the horizon, so no two bearings
    // close the same way.
    let wall = rise * WALL_HEIGHT * (1.2 + fbm(p, 900.0, 3, 0x2c9b_51e3));
    let mut h = wall;
    for m in ranges {
        let x = bearing_gap(bearing, m.bearing) / m.half_width;
        if x.abs() >= 1.0 {
            continue;
        }
        // Across: a rounded cap for a dome, a steep cone for a peak, and
        // its shoulders wander so no crest is symmetric.
        let shoulder = 1.0 - x * x;
        let cone = 1.0 - x.abs();
        let across = shoulder.powf(0.7) * (1.0 - m.sharp)
            + (cone * (0.6 + 0.4 * shoulder)).powf(1.1) * m.sharp;
        // Along the line of sight: rising to the crest, then holding most
        // of it behind, so the massif reads as a range, not a wall.
        let r = (s - m.distance) / m.depth;
        let along = if r < 0.0 {
            (-(r * r) * 2.2).exp()
        } else {
            0.55 + 0.45 * (-(r * r) * 1.5).exp()
        };
        // Two octaves only: finer crags are smaller than the ring's far rows
        // and showed on the skyline as a row of teeth.
        let crag = 1.0 + (0.15 + 0.5 * m.sharp) * (ridged(p, 150.0, 2, 0x5f1e_a3c7) - 0.45);
        let peak = m.height * across * along * crag * smooth(MASSIF_FROM * 0.5, m.distance, s);
        // Fixed rounding adds k/4 even when a peak reaches zero. Switching
        // that contribution off at its bearing edge made radial cliff seams.
        // Fade the rounding together with the peak and its approach.
        let rounding = 30.0 * across * smooth(MASSIF_FROM * 0.5, m.distance, s);
        h = smax(h, wall + peak, rounding);
    }
    h
}

/// The ring's height at `p`: the public ground, plus foothills and massifs
/// that rise from nothing at the terrain edge.
pub(crate) fn ring_height(p: Vec2, lo: Vec2, hi: Vec2, map: &MapData) -> f32 {
    ring_height_with(p, lo, hi, map, &massifs(map))
}

fn ring_height_with(p: Vec2, lo: Vec2, hi: Vec2, map: &MapData, ranges: &[Massif]) -> f32 {
    let s = outside(p, lo, hi);
    let mut h = public(p, map);
    if s > 0.0 {
        // Foothills: irregular knolls and ridges, some broad, some sharp.
        let knolls = fbm(p, 210.0, 3, 0x6a09_e667);
        let ribs = ridged(p, 120.0, 3, 0x3c6e_f372);
        let foot =
            smooth(0.0, FOOT_REACH, s) * FOOT_HEIGHT * (0.15 + 0.55 * knolls + 0.5 * ribs * knolls);
        h += foot + horizon_relief(p, s, (lo + hi) * 0.5, ranges);
    }
    h
}

/// The detailed terrain's edge vertices, once round, counterclockwise from
/// its low corner: the ring's inner row.
fn edge_loop(lo: Vec2, hi: Vec2, map: &MapData) -> Vec<Vec2> {
    let axes = landform_patch::mesh_axes(lo, hi, map);
    let xs = axes.0.lines();
    let ys = axes.1.lines();
    let (x0, x1) = (xs[0], xs[xs.len() - 1]);
    let (y0, y1) = (ys[0], ys[ys.len() - 1]);
    let mut edge = Vec::with_capacity(2 * (xs.len() + ys.len()));
    edge.extend(xs[..xs.len() - 1].iter().map(|&x| Vec2::new(x, y0)));
    edge.extend(ys[..ys.len() - 1].iter().map(|&y| Vec2::new(x1, y)));
    edge.extend(xs[1..].iter().rev().map(|&x| Vec2::new(x, y1)));
    edge.extend(ys[1..].iter().rev().map(|&y| Vec2::new(x0, y)));
    edge
}

/// How far past the edge the ring eases from the seam's height back to its
/// own relief.
const SEAM_EASE: f32 = 220.0;

/// The heights the detailed terrain can be drawn at on its edge at `p`,
/// lowest and highest, over every state of knowledge: the public ground,
/// the glacier shelf a view that knows nothing draws, and the public
/// ground moved by any baked landform patch this map has. All of them are
/// functions of the public layout (the patches are baked public data), so
/// the range is too, though which one a view draws is not.
fn seam_range_on_map(p: Vec2, map: &MapData, patches: &[&landform_patch::Patch]) -> (f32, f32) {
    let base = public(p, map);
    let mut lo = base;
    let mut hi = base;
    let mut take = |h: f32| {
        lo = lo.min(h);
        hi = hi.max(h);
    };
    take(ground_height_on_map(p, &[], map));
    take(base + landform_patch::delta(p, patches));
    for patch in patches {
        take(base + patch.delta(p));
    }
    (lo, hi)
}

/// The ring mesh for the detailed terrain over `lo..hi`: rays from the
/// terrain's middle through each of its edge vertices, out to a circle
/// `RING_REACH` past its farthest corner. Its inner row stands at the
/// lowest height the terrain edge can be drawn at (`seam_range`) and eases
/// to the ring's relief over `SEAM_EASE`, so from the map the ground beyond
/// the edge is never above the edge and no line of sight passes under it.
/// A wall facing away from the map rises from the inner row to the highest
/// height the edge can be drawn at, so a camera outside the map looking in
/// (the isometric cameras' corners) never sees under a raised edge either;
/// from the map the wall faces away and is not drawn. Carries the terrain
/// material's attributes with the frozen layer weights.
pub(crate) fn ring_mesh(lo: Vec2, hi: Vec2, replay: &ReplayRes) -> Mesh {
    let map = &replay.map;
    let regions = super::regions::regions(replay);
    let patches: Vec<_> = landform_patch::visible(&regions, map).collect();
    let edge = edge_loop(lo, hi, map);
    let seams: Vec<(f32, f32)> = edge
        .iter()
        .map(|&p| seam_range_on_map(p, map, &patches))
        .collect();
    let ranges = massifs(map);
    let middle = (lo + hi) * 0.5;
    let rim = (hi - lo).length() * 0.5 + RING_REACH;
    let n = edge.len();
    let mut sources = Vec::with_capacity(n * (ROWS + 2));
    let mut positions = Vec::with_capacity(n * (ROWS + 2));
    for row in 0..=ROWS {
        let t = (row as f32 / ROWS as f32).powi(2);
        for (&at, &(low, _)) in edge.iter().zip(&seams) {
            let r = at.distance(middle);
            let dir = (at - middle) / r.max(1e-3);
            let p = if row == 0 {
                at
            } else {
                middle + dir * (r + (rim - r) * t)
            };
            let lift = (low - public(at, map)) * (1.0 - smooth(0.0, SEAM_EASE, outside(p, lo, hi)));
            sources.push(p);
            positions.push([p.x, ring_height_with(p, lo, hi, map, &ranges) + lift, p.y]);
        }
    }
    // Normals from the finished grid: across the ray and along the row.
    let at = |row: usize, i: usize| Vec3::from_array(positions[row * n + i]);
    let mut normals = Vec::with_capacity(positions.len());
    for row in 0..=ROWS {
        for i in 0..n {
            let along = at(row, (i + 1) % n) - at(row, (i + n - 1) % n);
            let out = at((row + 1).min(ROWS), i) - at(row.saturating_sub(1), i);
            let mut normal = out.cross(along).normalize_or(Vec3::Y);
            if normal.y < 0.0 {
                normal = -normal;
            }
            normals.push(normal.to_array());
        }
    }
    // End the wall exactly at the highest possible edge. Any extra height
    // leaves a dotted ridge in the map view even where both surfaces agree.
    for (&p, &(_, high)) in edge.iter().zip(&seams) {
        let outward = (p - middle).normalize_or_zero();
        sources.push(p);
        positions.push([p.x, high, p.y]);
        normals.push(Vec3::new(outward.x, 0.0, outward.y).to_array());
    }
    let height = |p: Vec2| ring_height_with(p, lo, hi, map, &ranges);
    let curvature: Vec<f32> = sources
        .iter()
        .zip(&positions)
        .map(|(&p, position)| {
            [4.5_f32, 11.0]
                .into_iter()
                .zip([0.6_f32, 0.4])
                .map(|(r, share)| {
                    let ring = (height(p + Vec2::X * r)
                        + height(p - Vec2::X * r)
                        + height(p + Vec2::Y * r)
                        + height(p - Vec2::Y * r))
                        / 4.0;
                    (position[1] - ring) * share
                })
                .sum::<f32>()
        })
        .collect();
    let (colors, splat_a, splat_b) =
        frozen_attributes(&sources, &positions, &normals, &curvature, map);
    let mut indices = Vec::with_capacity((ROWS + 1) * n * 6);
    for row in 0..ROWS {
        for i in 0..n {
            let j = (i + 1) % n;
            let a = (row * n + i) as u32;
            let b = (row * n + j) as u32;
            let c = ((row + 1) * n + j) as u32;
            let d = ((row + 1) * n + i) as u32;
            // Front faces up: along the edge, then out. Each quad splits
            // along the diagonal whose ends are closer in height, so a
            // crest running across the grid stays one crest instead of a
            // row of teeth.
            let y = |k: u32| positions[k as usize][1];
            if (y(a) - y(c)).abs() <= (y(b) - y(d)).abs() {
                indices.extend_from_slice(&[a, b, c, a, c, d]);
            } else {
                indices.extend_from_slice(&[a, b, d, b, c, d]);
            }
        }
    }
    let wall = (ROWS + 1) * n;
    for i in 0..n {
        let j = (i + 1) % n;
        let (a, b) = (i as u32, j as u32);
        let (ua, ub) = ((wall + i) as u32, (wall + j) as u32);
        // Front faces away from the map: up, then along the edge.
        indices.extend_from_slice(&[a, ua, b, b, ua, ub]);
    }
    let mut mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    );
    mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, positions);
    mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, normals);
    mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
    mesh.insert_attribute(ATTRIBUTE_SPLAT_A, splat_a);
    mesh.insert_attribute(ATTRIBUTE_SPLAT_B, splat_b);
    mesh.insert_indices(Indices::U32(indices));
    mesh
}

/// The same ring vertex/triangle order as `ring_mesh`, prepared in small
/// slices. No phase touches replay tables or installed scene state.
pub(super) struct RingBuilder {
    map: std::sync::Arc<MapData>,
    lo: Vec2,
    hi: Vec2,
    edge: Vec<Vec2>,
    patches: Vec<&'static landform_patch::Patch>,
    ranges: Vec<Massif>,
    seams: Vec<(f32, f32)>,
    sources: Vec<Vec2>,
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    curvature: Vec<f32>,
    colors: Attribute4,
    splat_a: Attribute4,
    splat_b: Attribute4,
    indices: Vec<u32>,
    phase: u8,
    cursor: usize,
}
impl RingBuilder {
    pub(super) fn new(map: std::sync::Arc<MapData>, regions: &[super::regions::Region]) -> Self {
        let (lo, hi) = super::iso_world::terrain_bounds(&map);
        let edge = edge_loop(lo, hi, &map);
        let patches = landform_patch::visible(regions, &map).collect();
        let ranges = massifs(&map);
        Self {
            map,
            lo,
            hi,
            edge,
            patches,
            ranges,
            seams: vec![],
            sources: vec![],
            positions: vec![],
            normals: vec![],
            curvature: vec![],
            colors: vec![],
            splat_a: vec![],
            splat_b: vec![],
            indices: vec![],
            phase: 0,
            cursor: 0,
        }
    }
    pub(super) fn step(&mut self) -> bool {
        if self.phase == 8 {
            return true;
        }
        let n = self.edge.len();
        let count = match self.phase {
            0 | 3 | 7 => n,
            1 | 2 => (ROWS + 1) * n,
            4 | 5 => (ROWS + 2) * n,
            6 => ROWS * n,
            _ => unreachable!(),
        };
        let end = (self.cursor + 16).min(count);
        let middle = (self.lo + self.hi) * 0.5;
        let rim = (self.hi - self.lo).length() * 0.5 + RING_REACH;
        for i in self.cursor..end {
            match self.phase {
                0 => self
                    .seams
                    .push(seam_range_on_map(self.edge[i], &self.map, &self.patches)),
                1 => {
                    let row = i / n;
                    let t = (row as f32 / ROWS as f32).powi(2);
                    let at = self.edge[i % n];
                    let low = self.seams[i % n].0;
                    let r = at.distance(middle);
                    let dir = (at - middle) / r.max(1e-3);
                    let p = if row == 0 {
                        at
                    } else {
                        middle + dir * (r + (rim - r) * t)
                    };
                    let lift = (low - public(at, &self.map))
                        * (1.0 - smooth(0.0, SEAM_EASE, outside(p, self.lo, self.hi)));
                    self.sources.push(p);
                    self.positions.push([
                        p.x,
                        ring_height_with(p, self.lo, self.hi, &self.map, &self.ranges) + lift,
                        p.y,
                    ]);
                }
                2 => {
                    let row = i / n;
                    let col = i % n;
                    let at =
                        |row: usize, col: usize| Vec3::from_array(self.positions[row * n + col]);
                    let along = at(row, (col + 1) % n) - at(row, (col + n - 1) % n);
                    let out = at((row + 1).min(ROWS), col) - at(row.saturating_sub(1), col);
                    let mut normal = out.cross(along).normalize_or(Vec3::Y);
                    if normal.y < 0.0 {
                        normal = -normal;
                    }
                    self.normals.push(normal.to_array());
                }
                3 => {
                    let p = self.edge[i];
                    let outward = (p - middle).normalize_or_zero();
                    self.sources.push(p);
                    self.positions.push([p.x, self.seams[i].1, p.y]);
                    self.normals
                        .push(Vec3::new(outward.x, 0.0, outward.y).to_array());
                }
                4 => {
                    let p = self.sources[i];
                    let height = |p| ring_height_with(p, self.lo, self.hi, &self.map, &self.ranges);
                    self.curvature.push(
                        [4.5_f32, 11.0]
                            .into_iter()
                            .zip([0.6_f32, 0.4])
                            .map(|(r, share)| {
                                let ring = (height(p + Vec2::X * r)
                                    + height(p - Vec2::X * r)
                                    + height(p + Vec2::Y * r)
                                    + height(p - Vec2::Y * r))
                                    / 4.0;
                                (self.positions[i][1] - ring) * share
                            })
                            .sum::<f32>(),
                    );
                }
                5 => {}
                6 => {
                    let row = i / n;
                    let col = i % n;
                    let j = (col + 1) % n;
                    let a = (row * n + col) as u32;
                    let b = (row * n + j) as u32;
                    let c = ((row + 1) * n + j) as u32;
                    let d = ((row + 1) * n + col) as u32;
                    let y = |k: u32| self.positions[k as usize][1];
                    if (y(a) - y(c)).abs() <= (y(b) - y(d)).abs() {
                        self.indices.extend_from_slice(&[a, b, c, a, c, d]);
                    } else {
                        self.indices.extend_from_slice(&[a, b, d, b, c, d]);
                    }
                }
                7 => {
                    let wall = (ROWS + 1) * n;
                    let j = (i + 1) % n;
                    let (a, b) = (i as u32, j as u32);
                    let (ua, ub) = ((wall + i) as u32, (wall + j) as u32);
                    self.indices.extend_from_slice(&[a, ua, b, b, ua, ub]);
                }
                _ => unreachable!(),
            }
        }
        if self.phase == 5 {
            let (colors, a, b) = frozen_attributes(
                &self.sources[self.cursor..end],
                &self.positions[self.cursor..end],
                &self.normals[self.cursor..end],
                &self.curvature[self.cursor..end],
                &self.map,
            );
            self.colors.extend(colors);
            self.splat_a.extend(a);
            self.splat_b.extend(b);
        }
        self.cursor = end;
        if end == count {
            self.cursor = 0;
            self.phase += 1;
        }
        self.phase == 8
    }
    pub(super) fn finish(self) -> Mesh {
        assert_eq!(self.phase, 8, "a partial horizon cannot install");
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        );
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
        mesh.insert_attribute(ATTRIBUTE_SPLAT_A, self.splat_a);
        mesh.insert_attribute(ATTRIBUTE_SPLAT_B, self.splat_b);
        mesh.insert_indices(Indices::U32(self.indices));
        mesh
    }
}

/// One four-component vertex attribute, per vertex.
type Attribute4 = Vec<[f32; 4]>;

/// The terrain material's vertex attributes (colors and layer weights) for
/// ground a view that knows nothing draws: the frozen weights from each
/// vertex's place on the map, height, normal and curvature. Public layout
/// only.
pub(crate) fn frozen_attributes(
    sources: &[Vec2],
    positions: &[[f32; 3]],
    normals: &[[f32; 3]],
    curvature: &[f32],
    map: &MapData,
) -> (Attribute4, Attribute4, Attribute4) {
    let profiles: Vec<_> = sources
        .iter()
        .map(|&p| iso_corridor::profile(p, map))
        .collect();
    let landform: Vec<_> = sources.iter().map(|&p| landform_sample(p, map)).collect();
    let all: Vec<usize> = (0..sources.len()).collect();
    let (splat_a, splat_b) = terrain_splats(
        &all,
        sources,
        &profiles,
        &landform,
        normals,
        positions,
        curvature,
        &[],
        &[],
        map,
        &[],
        None,
    );
    let colors = terrain_colors(&all, sources, &profiles, &landform, &[], &[]);
    (colors, splat_a, splat_b)
}

/// The far ring's material (the terrain material with no thaw state), for
/// the eye-level ground detail (`iso_eye_ground`) to share.
#[derive(Resource, Clone)]
pub(crate) struct FrozenTerrain(pub Handle<ThermalTerrainMaterial>);

#[derive(Component)]
pub(super) struct HorizonTerrain;

/// The terrain material with no thaw state: no vent mouth, no Rime field,
/// no scanned coastal face. Built once from the terrain material; nothing
/// updates it.
pub(super) fn frozen_material(terrain: &ThermalTerrainMaterial) -> ThermalTerrainMaterial {
    let mut frozen = terrain.clone();
    let site = &mut frozen.extension.uniform.site;
    site.field_enabled = Vec4::ZERO;
    site.coastal_side.w = 0.0;
    site.vent_mouths.fill(Vec4::ZERO);
    frozen
}

/// One public layout's ring handle survives a Ready scene rebuild. Material
/// handles are recreated from that scene's terrain, whose textures can change.
#[derive(Resource, Default)]
pub(crate) struct RingCache {
    entry: Option<(super::geometry::LayoutKey, [u32; 4], Handle<Mesh>)>,
}
impl RingCache {
    pub(super) fn install(
        &mut self,
        key: super::geometry::LayoutKey,
        map: &crate::replay::MapData,
        handle: Handle<Mesh>,
    ) {
        let (lo, hi) = super::iso_world::terrain_bounds(map);
        self.entry = Some((
            key,
            [
                lo.x.to_bits(),
                lo.y.to_bits(),
                hi.x.to_bits(),
                hi.y.to_bits(),
            ],
            handle,
        ));
    }
    fn mesh(
        &mut self,
        lo: Vec2,
        hi: Vec2,
        replay: &ReplayRes,
        meshes: &mut Assets<Mesh>,
    ) -> Handle<Mesh> {
        let key = super::geometry::LayoutKey::new(replay);
        let bounds = [
            lo.x.to_bits(),
            lo.y.to_bits(),
            hi.x.to_bits(),
            hi.y.to_bits(),
        ];
        if let Some((old, old_bounds, handle)) = &self.entry
            && *old == key
            && *old_bounds == bounds
            && meshes.contains(handle)
        {
            return handle.clone();
        }
        let mesh = meshes.add(ring_mesh(lo, hi, replay));
        self.entry = Some((key, bounds, mesh.clone()));
        mesh
    }
}

/// Spawn the far ring round the detailed terrain over `lo..hi`.
#[allow(clippy::too_many_arguments)]
pub(crate) fn spawn_ring(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<ThermalTerrainMaterial>,
    terrain: &Handle<ThermalTerrainMaterial>,
    lo: Vec2,
    hi: Vec2,
    replay: &ReplayRes,
    cache: &mut RingCache,
) {
    let Some(material) = materials.get(terrain).map(frozen_material) else {
        return;
    };
    let material = materials.add(material);
    commands.insert_resource(FrozenTerrain(material.clone()));
    commands.spawn((
        DespawnOnExit(ViewState::Ready),
        HorizonTerrain,
        Mesh3d(cache.mesh(lo, hi, replay, meshes)),
        MeshMaterial3d(material),
        RenderLayers::layer(0),
        NotShadowCaster,
        Transform::default(),
    ));
}

#[cfg(test)]
mod tests {
    use super::super::iso_surface::visible_ground_height;
    use super::*;

    #[test]
    fn ring_cache_key_matches_original_builder_dependencies() {
        let replay =
            ReplayRes(crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        let (lo, hi) = super::super::iso_world::terrain_bounds(&replay.map);
        let mut cache = RingCache::default();
        let mut meshes = Assets::<Mesh>::default();
        let first = cache.mesh(lo, hi, &replay, &mut meshes);
        let original = super::super::geometry::mesh_bytes(&ring_mesh(lo, hi, &replay));
        assert_eq!(
            super::super::geometry::mesh_bytes(meshes.get(&first).unwrap()),
            original
        );
        // Search omitted data for a counterexample against the unchanged
        // original builder, including public quantities, seed and node places.
        let mut variant = ReplayRes(replay.0.clone());
        variant.episode.seed = Some(999);
        variant.frames.clear();
        for zone in &mut variant.map.zones {
            zone.name = "renamed".into();
            zone.terrain = Some("flooded".into());
        }
        for route in &mut variant.map.routes {
            route.length = Some(19.0);
        }
        for node in &mut variant.map.resources {
            node.id += 900;
            node.x = Some(70.0);
            node.y = Some(92.0);
            node.quantity_max = Some(12.0);
            node.requires_thaw_level = 0.8;
            node.regen_rate = Some(0.9);
            node.quality = Some(0.4);
            if node.zone_id > 2 {
                node.resource_type = "cryo_crystal".into();
            }
        }
        assert_eq!(
            super::super::geometry::LayoutKey::new(&replay),
            super::super::geometry::LayoutKey::new(&variant)
        );
        assert!(
            original == super::super::geometry::mesh_bytes(&ring_mesh(lo, hi, &variant)),
            "omitted inputs do not alter the old builder"
        );
        assert_eq!(first, cache.mesh(lo, hi, &variant, &mut meshes));
        variant
            .map
            .resources
            .retain(|node| !(node.zone_id == 2 && node.resource_type == "geothermal_ore"));
        assert_ne!(
            super::super::geometry::LayoutKey::new(&replay),
            super::super::geometry::LayoutKey::new(&variant)
        );
        let changed = cache.mesh(lo, hi, &variant, &mut meshes);
        let changed_original = super::super::geometry::mesh_bytes(&ring_mesh(lo, hi, &variant));
        let near_lo = Vec2::new(-150.0, -20.0);
        let near_hi = Vec2::new(-40.0, 80.0);
        assert!(
            super::super::geometry::mesh_bytes(&ring_mesh(near_lo, near_hi, &replay))
                != super::super::geometry::mesh_bytes(&ring_mesh(near_lo, near_hi, &variant)),
            "a seam near the public vents exercises their height dependency"
        );
        assert_ne!(first, changed);
        assert_eq!(
            changed_original,
            super::super::geometry::mesh_bytes(meshes.get(&changed).unwrap())
        );
        assert_ne!(
            changed,
            cache.mesh(lo - Vec2::ONE, hi, &variant, &mut meshes),
            "explicit ring bounds also invalidate"
        );
    }

    #[test]
    fn a_massif_blends_continuously_at_its_bearing_edge() {
        let massif = Massif {
            bearing: 0.,
            half_width: 0.4,
            distance: 400.,
            depth: 300.,
            height: 100.,
            sharp: 0.5,
        };
        let before = Vec2::from_angle(0.4 - 0.000001) * 1000.;
        let after = Vec2::from_angle(0.4 + 0.000001) * 1000.;
        let a = horizon_relief(before, 600., Vec2::ZERO, &[massif]);
        let b = horizon_relief(after, 600., Vec2::ZERO, &[massif]);
        assert!((a - b).abs() < 0.1, "horizon jumped from {a} to {b}");
    }

    #[test]
    fn a_long_world_has_no_folded_horizon_triangles() {
        let replay = ReplayRes::default();
        let mesh = ring_mesh(Vec2::new(-200.0, -200.0), Vec2::new(2000.0, 200.0), &replay);
        let Some(bevy::mesh::VertexAttributeValues::Float32x3(points)) =
            mesh.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!("positions");
        };
        let Some(Indices::U32(indices)) = mesh.indices() else {
            panic!("indices");
        };
        let n = points.len() / (ROWS + 2);
        for triangle in indices[..ROWS * n * 6].as_chunks::<3>().0.iter() {
            let [a, b, c] = [triangle[0], triangle[1], triangle[2]]
                .map(|i| Vec3::from_array(points[i as usize]));
            assert!(
                (b - a).cross(c - a).y >= -0.01,
                "folded horizon triangle {a} {b} {c}"
            );
        }
    }
    use crate::replay::{FaunaFrame, Replay, RouteFrame, SAMPLE_REPLAY, Zone, ZoneFrame};

    fn map() -> MapData {
        let zone = |id, x, y| Zone {
            id,
            name: format!("Z{id}"),
            x,
            y,
            is_outpost: id == 0,
            terrain: None,
        };
        MapData {
            zones: vec![
                zone(0, 0.0, 0.0),
                zone(1, 120.0, 40.0),
                zone(2, -60.0, 150.0),
            ],
            ..default()
        }
    }

    #[test]
    fn the_ring_meets_the_terrain_edge_and_rises_to_a_closed_horizon() {
        let map = map();
        let (lo, hi) = super::super::iso_world::terrain_bounds(&map);
        let edge = edge_loop(lo, hi, &map);
        for &p in &edge {
            // The ring's relief starts from the detailed terrain's own
            // public ground at the edge.
            assert_eq!(ring_height(p, lo, hi, &map), public(p, &map));
        }
        // Every ray ends on a rim well above any eye on the map.
        let middle = (lo + hi) * 0.5;
        let rim = (hi - lo).length() * 0.5 + RING_REACH;
        for k in 0..64 {
            let dir = Vec2::from_angle(k as f32 * std::f32::consts::TAU / 64.0);
            let p = middle + dir * rim;
            assert!(ring_height(p, lo, hi, &map) > 90.0, "rim at {p} too low");
        }
    }

    fn attributes(mesh: &Mesh) -> Vec<String> {
        let mut out: Vec<String> = [
            Mesh::ATTRIBUTE_POSITION,
            Mesh::ATTRIBUTE_NORMAL,
            Mesh::ATTRIBUTE_COLOR,
            ATTRIBUTE_SPLAT_A,
            ATTRIBUTE_SPLAT_B,
        ]
        .into_iter()
        .map(|attribute| format!("{:?}", mesh.attribute(attribute).expect("attribute")))
        .collect();
        out.push(format!("{:?}", mesh.indices().expect("indices")));
        out
    }

    /// The same public layout with different hidden truth: other scientist
    /// positions and actions, flooded and blocked routes, thawed zones,
    /// fauna, and other node quantities and regrowth.
    fn hidden_variant(replay: &Replay) -> Replay {
        let mut other = replay.clone();
        for node in &mut other.map.resources {
            node.quantity_max = Some(node.quantity_max.unwrap_or(10.0) * 3.0 + 1.0);
            node.regen_rate = Some(0.5);
        }
        for (k, frame) in other.frames.iter_mut().enumerate() {
            for agent in &mut frame.agents {
                agent.x = agent.x.map(|x| x + 37.0);
                agent.y = agent.y.map(|y| y - 21.0);
                agent.action = "gather".into();
            }
            frame.routes = Some(
                (0..other.map.routes.len() as u32)
                    .map(|id| RouteFrame {
                        id,
                        terrain: "flooded".into(),
                        ok: false,
                    })
                    .collect(),
            );
            frame.zones = Some(
                other
                    .map
                    .zones
                    .iter()
                    .map(|zone| ZoneFrame {
                        id: zone.id,
                        terrain: "thawed".into(),
                        thaw: 0.8,
                        bio: 0.5,
                    })
                    .collect(),
            );
            frame.fauna = vec![FaunaFrame {
                id: 9,
                kind: "leviathan".into(),
                x: 10.0 + k as f32 * 0.1,
                y: 20.0,
                ..FaunaFrame::default()
            }];
        }
        other
    }

    #[test]
    fn the_ring_and_the_public_baseline_depend_only_on_the_map_layout() {
        let replay = Replay::from_json(SAMPLE_REPLAY).expect("sample replay");
        let other = hidden_variant(&replay);
        let (lo, hi) = super::super::iso_world::terrain_bounds(&replay.map);
        assert_eq!(
            (lo, hi),
            super::super::iso_world::terrain_bounds(&other.map)
        );
        let a = ReplayRes(replay);
        let b = ReplayRes(other);
        assert_eq!(
            attributes(&ring_mesh(lo, hi, &a)),
            attributes(&ring_mesh(lo, hi, &b)),
            "the far ring changed with hidden truth"
        );
        assert_eq!(
            attributes(&super::super::iso_world::public_baseline(&a.map)),
            attributes(&super::super::iso_world::public_baseline(&b.map)),
            "the never-seen ground changed with hidden truth"
        );
    }

    #[test]
    fn the_eye_level_ground_detail_depends_only_on_the_map_layout() {
        let replay = Replay::from_json(SAMPLE_REPLAY).expect("sample replay");
        let other = hidden_variant(&replay);
        let dump = |detail: super::super::iso_eye_ground::EyeGround| {
            let forms = detail.forms.expect("the sample map has open field");
            let mut out: Vec<String> = [
                Mesh::ATTRIBUTE_POSITION,
                Mesh::ATTRIBUTE_NORMAL,
                Mesh::ATTRIBUTE_COLOR,
                ATTRIBUTE_SPLAT_A,
                ATTRIBUTE_SPLAT_B,
            ]
            .into_iter()
            .map(|attribute| format!("{:?}", forms.attribute(attribute).expect("attribute")))
            .collect();
            if let Some(ice) = detail.ice {
                out.push(format!("{:?}", ice.attribute(Mesh::ATTRIBUTE_POSITION)));
            }
            out
        };
        assert_eq!(
            dump(super::super::iso_eye_ground::eye_ground_mesh(&ReplayRes(
                replay
            ))),
            dump(super::super::iso_eye_ground::eye_ground_mesh(&ReplayRes(
                other
            ))),
            "the eye-level detail changed with hidden truth"
        );
    }

    #[test]
    fn the_zones_near_field_depends_only_on_the_map_layout() {
        let replay = ReplayRes(Replay::from_json(SAMPLE_REPLAY).expect("sample replay"));
        let other = ReplayRes(hidden_variant(&replay));
        let regions = super::super::regions::regions(&replay);
        let dump = |replay: &ReplayRes| -> Vec<String> {
            regions
                .iter()
                .flat_map(|region| {
                    let detail = super::super::iso_eye_zone::zone_detail(region, &regions, replay);
                    [detail.stones, detail.scuffs, detail.frost, detail.meltwater]
                        .into_iter()
                        .map(|mesh| {
                            mesh.map(|mesh| {
                                format!(
                                    "{:?} {:?}",
                                    mesh.attribute(Mesh::ATTRIBUTE_POSITION),
                                    mesh.attribute(Mesh::ATTRIBUTE_COLOR)
                                )
                            })
                            .unwrap_or_default()
                        })
                })
                .collect()
        };
        assert_eq!(
            dump(&replay),
            dump(&other),
            "the zones' near field changed with hidden truth"
        );
    }

    #[test]
    fn the_horizon_is_irregular() {
        // Round the rim the crest heights vary widely and unevenly: no
        // repeating sawtooth.
        let map = map();
        let (lo, hi) = super::super::iso_world::terrain_bounds(&map);
        let middle = (lo + hi) * 0.5;
        let reach = (hi - lo).length() * 0.5 + 900.0;
        let crest: Vec<f32> = (0..720)
            .map(|k| {
                let dir = Vec2::from_angle(k as f32 * std::f32::consts::TAU / 720.0);
                ring_height(middle + dir * reach, lo, hi, &map)
            })
            .collect();
        let (min, max) = crest
            .iter()
            .fold((f32::MAX, f32::MIN), |(a, b), &h| (a.min(h), b.max(h)));
        assert!(max - min > 80.0, "crest range {min}..{max}");
        // Gaps between local peaks are uneven.
        let peaks: Vec<usize> = (0..720)
            .filter(|&k| {
                let h = crest[k];
                h > crest[(k + 719) % 720] && h >= crest[(k + 1) % 720] && h > min + 40.0
            })
            .collect();
        assert!(peaks.len() >= 6, "{} peaks", peaks.len());
        let gaps: Vec<f32> = peaks.windows(2).map(|w| (w[1] - w[0]) as f32).collect();
        let mean = gaps.iter().sum::<f32>() / gaps.len() as f32;
        let spread =
            (gaps.iter().map(|g| (g - mean).powi(2)).sum::<f32>() / gaps.len() as f32).sqrt();
        assert!(
            spread > 0.3 * mean,
            "peak spacing too regular: mean {mean} spread {spread}"
        );
    }

    #[test]
    fn the_seam_never_lets_a_line_of_sight_under_the_terrain_edge() {
        let replay = ReplayRes(Replay::from_json(SAMPLE_REPLAY).expect("sample replay"));
        let (lo, hi) = super::super::iso_world::terrain_bounds(&replay.map);
        let regions = crate::art::regions::regions(&replay);
        let patches: Vec<_> = landform_patch::visible(&regions, &replay.map).collect();
        let mesh = ring_mesh(lo, hi, &replay);
        let Some(bevy::mesh::VertexAttributeValues::Float32x3(positions)) =
            mesh.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!("ring positions");
        };
        let edge = edge_loop(lo, hi, &replay.map);
        let n = edge.len();
        let wall = (ROWS + 1) * n;
        // Every way of knowing the edge: nothing, each region alone, all.
        // The sample map's glacier shelf and baked field both reach the edge,
        // so the range is not trivial.
        assert!(
            edge.iter()
                .any(|&p| seam_range_on_map(p, &replay.map, &patches).1
                    > seam_range_on_map(p, &replay.map, &patches).0 + 5.0)
        );
        let mut views: Vec<Vec<crate::art::regions::Region>> = vec![Vec::new(), regions.clone()];
        views.extend(regions.iter().map(|r| vec![r.clone()]));
        for (i, &p) in edge.iter().enumerate() {
            let (low, high) = seam_range_on_map(p, &replay.map, &patches);
            // The inner row is at the lowest, the wall reaches the highest.
            assert_eq!(positions[i][1], low);
            assert_eq!(positions[wall + i][1], high);
            for known in &views {
                let drawn = visible_ground_height(p, known, &replay);
                assert!(
                    drawn >= low - 1e-3 && drawn <= high + 1e-3,
                    "edge at {p} drawn at {drawn}, outside {low}..{high}"
                );
            }
        }
    }
}
