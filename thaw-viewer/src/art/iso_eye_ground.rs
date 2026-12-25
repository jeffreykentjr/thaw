//! Ground detail for the first-person eye: wind-carved sastrugi, drifts,
//! scattered boulders and ice plates over the open snow between the zones,
//! and a few tall tors on the near foothills past the terrain edge.
//!
//! At eye level the open field between zones reads as plain snow: the
//! isometric cameras look down on it from far away, where the terrain
//! shading carries it, but the eye stands 16.5 units over it. This detail
//! fills it at a scale the eye reads, and the isometric cameras never draw
//! it (it is visible only in first person), so their frames do not change.
//!
//! It depends only on the public map layout: its places come from a fixed
//! hash of a grid over the terrain rectangle, kept clear of the zones, the
//! routes, the nodes, the station and the baked landform sections, and it
//! stands only where every state of knowledge draws the ground at the same
//! height (so it never floats over a ground a view has not seen, or sinks
//! into one it has). Only the current public map, never frames or hidden
//! terrain state.

use bevy::asset::RenderAssetUsages;
use bevy::mesh::PrimitiveTopology;
use bevy::prelude::*;

use crate::camera::CameraRig;
use crate::replay::ReplayRes;

use super::iso_surface::visible_ground_height;
use super::iso_thermal_material::{ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B};
use super::landform_patch;
use super::regions::{self, Region};

/// Detail visible only in first person.
#[derive(Component)]
pub struct EyeOnly;

/// The grid the detail is scattered over, world units: one piece a cell at
/// most.
const CELL: f32 = 17.0;
/// Clearances from the layout, world units.
const ZONE_CLEAR: f32 = 1.4;
const ZONE_CLEAR_MIN: f32 = 30.0;
const ROUTE_CLEAR: f32 = 11.0;
const NODE_CLEAR: f32 = 18.0;
const STATION_CLEAR: f32 = 110.0;
/// The ground may differ by this much between states of knowledge where a
/// piece stands.
const SEAM_TOLERANCE: f32 = 0.25;
/// The prevailing wind, which the sastrugi and drifts lie along.
const WIND: f32 = 0.55;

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

#[derive(Default)]
struct Kit {
    /// A point inside the piece being built: faces turn away from it.
    inside: Vec3,
    /// How far the shading normals lean to straight up (0 faceted, 1 flat):
    /// snow forms shade softly, like the terrain's snow, rock keeps facets.
    soft: f32,
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
}

impl Kit {
    fn triangle(&mut self, a: Vec3, b: Vec3, c: Vec3) {
        let mut n = (b - a).cross(c - a).normalize_or_zero();
        let (b, c) = if n.dot((a + b + c) / 3.0 - self.inside) < 0.0 {
            n = -n;
            (c, b)
        } else {
            (b, c)
        };
        let n = n.lerp(Vec3::Y, self.soft).normalize_or(Vec3::Y);
        for v in [a, b, c] {
            self.positions.push(v.to_array());
            self.normals.push(n.to_array());
        }
    }

    fn is_empty(&self) -> bool {
        self.positions.is_empty()
    }

    /// The mesh with plain vertex attributes (for the ice plates).
    fn finish(self) -> Mesh {
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        );
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals);
        mesh
    }

    /// A boulder: a faceted, leaning lump, sunk a little into the ground;
    /// the terrain material shows rock on its steep faces and snow on top.
    fn boulder(&mut self, foot: Vec3, size: f32, turn: f32, seed: (i32, i32)) {
        const SIDES: usize = 7;
        let (a, b) = seed;
        let lean = Vec2::from_angle(turn) * 0.25 * hash(a, b, 0x11);
        let ring = |level: usize, scale: f32, rise: f32| -> Vec<Vec3> {
            (0..SIDES)
                .map(|i| {
                    let angle = turn + i as f32 * std::f32::consts::TAU / SIDES as f32;
                    let r = scale * (0.7 + 0.45 * hash(a + i as i32, b + level as i32, 0x23));
                    let up = rise * (0.85 + 0.3 * hash(a - i as i32, b, 0x31 + level as u32));
                    foot + Vec3::new(
                        angle.cos() * r * size + lean.x * up * size,
                        (up - 0.25) * size,
                        angle.sin() * r * size * 0.8 + lean.y * up * size,
                    )
                })
                .collect()
        };
        self.inside = foot + Vec3::Y * size * 0.3;
        self.soft = 0.0;
        let rings = [
            ring(0, 1.0, 0.0),
            ring(1, 1.0, 0.4),
            ring(2, 0.85, 0.75),
            ring(3, 0.5, 0.98),
        ];
        let top = foot
            + Vec3::new(
                lean.x * size * 1.1,
                (0.95 + 0.15 * hash(a, b, 0x41)) * size,
                lean.y * size,
            );
        for level in 0..3 {
            for i in 0..SIDES {
                let j = (i + 1) % SIDES;
                let (p, q, r, s) = (
                    rings[level][i],
                    rings[level][j],
                    rings[level + 1][j],
                    rings[level + 1][i],
                );
                self.triangle(p, s, q);
                self.triangle(q, s, r);
            }
        }
        for i in 0..SIDES {
            let j = (i + 1) % SIDES;
            let (p, q) = (rings[3][i], rings[3][j]);
            self.triangle(p, top, q);
        }
    }

    /// A sastruga: a wind-cut snow ridge, steep on its upwind end and
    /// tapering downwind.
    fn sastruga(
        &mut self,
        ground: &impl Fn(Vec2) -> f32,
        at: Vec2,
        length: f32,
        rise: f32,
        wind: Vec2,
    ) {
        self.inside = Vec3::new(at.x, ground(at) - 60.0, at.y);
        self.soft = 0.7;
        let across = wind.perp();
        let steps = 6;
        let mut crest = Vec::new();
        let mut left = Vec::new();
        let mut right = Vec::new();
        for k in 0..=steps {
            let t = k as f32 / steps as f32;
            let p = at + wind * ((t - 0.15) * length) + across * (t * 3.1).sin() * length * 0.05;
            let h = rise * (1.0 - t).powf(1.4) * (t / 0.1).min(1.0);
            let w = length * 0.2 * (1.0 - t * 0.6) + 0.6;
            let l = p + across * w;
            let r = p - across * w * 0.55;
            left.push(Vec3::new(l.x, ground(l) - 0.1, l.y));
            right.push(Vec3::new(r.x, ground(r) - 0.1, r.y));
            crest.push(Vec3::new(p.x, ground(p) + h, p.y));
        }
        for k in 0..steps {
            // The broad flank shades softly; the narrow one is the cut
            // face, and keeps its edge against the crest.
            self.soft = 0.7;
            self.triangle(left[k], crest[k], left[k + 1]);
            self.triangle(left[k + 1], crest[k], crest[k + 1]);
            self.soft = 0.5;
            self.triangle(crest[k], right[k], crest[k + 1]);
            self.triangle(crest[k + 1], right[k], right[k + 1]);
        }
        self.soft = 0.6;
        // The upwind end: a short steep face.
        let back = at - wind * length * 0.18;
        let back = Vec3::new(back.x, ground(back) - 0.1, back.y);
        self.triangle(left[0], back, crest[0]);
        self.triangle(crest[0], back, right[0]);
    }

    /// A drift: a low dune drawn out along the wind. Its windward side is
    /// a long gentle ramp; its lee side drops from a crisp crest at the
    /// angle snow rests at, and the crest bows downwind toward its horns.
    fn drift(
        &mut self,
        ground: &impl Fn(Vec2) -> f32,
        at: Vec2,
        size: f32,
        rise: f32,
        wind: Vec2,
        seed: (i32, i32),
    ) {
        const SPAN: usize = 8;
        let across = wind.perp();
        self.inside = Vec3::new(at.x, ground(at) - 60.0, at.y);
        let lift = |p: Vec2, h: f32| Vec3::new(p.x, ground(p) + h, p.y);
        let mut toe = Vec::with_capacity(SPAN + 1);
        let mut mid = Vec::with_capacity(SPAN + 1);
        let mut crest = Vec::with_capacity(SPAN + 1);
        let mut lee = Vec::with_capacity(SPAN + 1);
        for i in 0..=SPAN {
            let x = i as f32 / SPAN as f32 * 2.0 - 1.0;
            let taper = (1.0 - x * x).max(0.0);
            let jitter = 0.85 + 0.3 * hash(seed.0 + i as i32, seed.1, 0x61);
            let h = rise * taper.powf(0.8) * jitter;
            let c = at + across * (x * size * 0.9) + wind * (x * x * size * 0.9);
            let run = size * 1.7 * taper.sqrt() * jitter;
            toe.push(lift(c - wind * (run + 0.4), -0.15));
            mid.push(lift(c - wind * (run * 0.38), h * 0.74));
            crest.push(lift(c, h));
            lee.push(lift(c + wind * (h * 2.0 + 0.15), -0.15));
        }
        for i in 0..SPAN {
            let j = i + 1;
            self.soft = 0.7;
            self.triangle(toe[i], mid[i], toe[j]);
            self.triangle(toe[j], mid[i], mid[j]);
            self.soft = 0.55;
            self.triangle(mid[i], crest[i], mid[j]);
            self.triangle(mid[j], crest[i], crest[j]);
            // The slip face: softened less than the ramp, so the crest reads
            // as an edge, but enough that the terrain material keeps it snow
            // (a steeper normal draws as rock).
            self.soft = 0.45;
            self.triangle(crest[i], lee[i], crest[j]);
            self.triangle(crest[j], lee[i], lee[j]);
        }
        self.soft = 0.7;
    }

    /// An ice plate: a flat irregular sheet of blue ice just proud of the
    /// snow.
    fn ice_plate(
        &mut self,
        ground: &impl Fn(Vec2) -> f32,
        at: Vec2,
        size: f32,
        turn: f32,
        seed: (i32, i32),
    ) {
        const SIDES: usize = 9;
        let pts: Vec<Vec2> = (0..SIDES)
            .map(|i| {
                let angle = turn + i as f32 * std::f32::consts::TAU / SIDES as f32;
                let r = size * (0.55 + 0.6 * hash(seed.0 + i as i32, seed.1, 0x71));
                at + Vec2::new(angle.cos() * r, angle.sin() * r * 0.7)
            })
            .collect();
        // Sheet ice lies level: on a slope a flat plate reads as a blue
        // cutout pasted on the hill, so a slope gets none.
        let level = ground(at);
        if pts.iter().any(|&p| (ground(p) - level).abs() > 0.4) {
            return;
        }
        self.inside = Vec3::new(at.x, ground(at) - 60.0, at.y);
        self.soft = 0.7;
        let center = Vec3::new(at.x, ground(at) + 0.22, at.y);
        let top: Vec<Vec3> = pts
            .iter()
            .map(|&p| Vec3::new(p.x, ground(p) + 0.2, p.y))
            .collect();
        let foot: Vec<Vec3> = pts
            .iter()
            .map(|&p| Vec3::new(p.x, ground(p) - 0.15, p.y))
            .collect();
        for i in 0..SIDES {
            let j = (i + 1) % SIDES;
            self.triangle(center, top[j], top[i]);
            self.triangle(top[i], top[j], foot[j]);
            self.triangle(top[i], foot[j], foot[i]);
        }
    }

    /// A few rocks breaking the snow together: a talus scatter.
    fn talus(&mut self, ground: &impl Fn(Vec2) -> f32, at: Vec2, seed: (i32, i32)) {
        let count = 3 + (hash(seed.0, seed.1, 0x81) * 4.0) as i32;
        for k in 0..count {
            let angle = hash(seed.0 + k, seed.1, 0x83) * std::f32::consts::TAU;
            let r = 1.0 + hash(seed.0, seed.1 + k, 0x85) * 4.5;
            let p = at + Vec2::from_angle(angle) * r;
            let size = 0.6 + 1.3 * hash(seed.0 + k, seed.1 + k, 0x87).powi(2);
            self.boulder(
                Vec3::new(p.x, ground(p), p.y),
                size,
                angle,
                (seed.0 * 7 + k, seed.1),
            );
        }
    }
}

/// Whether `p` is open field: away from every zone, route, node and the
/// station, and outside the baked landform sections.
fn open_field(p: Vec2, replay: &ReplayRes, regions: &[Region]) -> bool {
    let map = &replay.map;
    if regions
        .iter()
        .any(|r| p.distance(r.center) < (r.radius * ZONE_CLEAR).max(ZONE_CLEAR_MIN))
    {
        return false;
    }
    if super::station_layout::inputs(replay).map_or_else(
        || {
            map.zones
                .iter()
                .any(|z| z.is_outpost && p.distance(Vec2::new(z.x, z.y)) < STATION_CLEAR)
        },
        |layout| !layout.clear_at(p, 18.0),
    ) {
        return false;
    }
    if map
        .resources
        .iter()
        .any(|n| n.position().is_some_and(|q| p.distance(q) < NODE_CLEAR))
    {
        return false;
    }
    let near_route = map.routes.iter().any(|route| {
        let a = Vec2::from_array(route.a);
        let b = Vec2::from_array(route.b);
        let d = b - a;
        let t = ((p - a).dot(d) / d.length_squared().max(0.01)).clamp(0.0, 1.0);
        p.distance(a + d * t) < ROUTE_CLEAR
    });
    !near_route && !landform_patch::in_section(p, map)
}

/// The ground at `p` if every state of knowledge draws it at one height
/// (none known, all known, the nearest region alone), else `None`.
fn settled_ground(p: Vec2, replay: &ReplayRes, regions: &[Region]) -> Option<f32> {
    let none = visible_ground_height(p, &[], replay);
    let all = visible_ground_height(p, regions, replay);
    if (none - all).abs() > SEAM_TOLERANCE {
        return None;
    }
    let nearest = regions
        .iter()
        .min_by(|a, b| a.center.distance(p).total_cmp(&b.center.distance(p)))?;
    let one = visible_ground_height(p, std::slice::from_ref(nearest), replay);
    ((none - one).abs() <= SEAM_TOLERANCE).then_some(none)
}

/// The eye-level detail mesh for this map: the scatter over the open field
/// and the tors past the terrain edge. A function of the map layout only.
#[cfg(test)]
pub(crate) fn eye_ground_mesh(replay: &ReplayRes) -> EyeGround {
    let mut builder = GroundBuilder::new(replay.map.clone());
    while !builder.step() {}
    builder.finish()
}

// One cell or vertex per step keeps browser preparation out of long frames.
pub(crate) struct GroundBuilder {
    replay: ReplayRes,
    regions: Vec<Region>,
    lo: Vec2,
    hi: Vec2,
    nx: usize,
    ny: usize,
    phase: u8,
    cursor: usize,
    kit: Kit,
    ice: Kit,
    colors: Vec<[f32; 4]>,
    splat_a: Vec<[f32; 4]>,
    splat_b: Vec<[f32; 4]>,
}

impl GroundBuilder {
    pub(crate) fn with_station(
        mut self,
        layout: Option<std::sync::Arc<super::station_layout::Layout>>,
    ) -> Self {
        super::station_layout::builder_inputs(layout, &mut self.replay);
        self
    }
    pub(crate) fn new(map: crate::replay::MapData) -> Self {
        let replay = ReplayRes(crate::replay::Replay { map, ..default() });
        let regions = regions::regions(&replay);
        let (lo, hi) = super::iso_world::terrain_bounds(&replay.map);
        Self {
            nx: ((hi.x - lo.x) / CELL) as usize,
            ny: ((hi.y - lo.y) / CELL) as usize,
            replay,
            regions,
            lo,
            hi,
            phase: 0,
            cursor: 0,
            kit: Kit::default(),
            ice: Kit::default(),
            colors: Vec::new(),
            splat_a: Vec::new(),
            splat_b: Vec::new(),
        }
    }

    pub(crate) fn step(&mut self) -> bool {
        match self.phase {
            0 if self.cursor < self.nx * self.ny => {
                let gx = (self.cursor % self.nx) as i32;
                let gy = (self.cursor / self.nx) as i32;
                ground_cell(
                    gx,
                    gy,
                    &self.replay,
                    &self.regions,
                    self.lo,
                    &mut self.kit,
                    &mut self.ice,
                );
                self.cursor += 1;
            }
            0 => {
                self.phase = 1;
                self.cursor = 0;
            }
            1 if self.cursor < 18 => {
                ground_tor(
                    self.cursor as i32,
                    &self.replay,
                    self.lo,
                    self.hi,
                    &mut self.kit,
                );
                self.cursor += 1;
            }
            1 => {
                self.phase = 2;
                self.cursor = 0;
            }
            2 if self.cursor < self.kit.positions.len() => {
                let position = self.kit.positions[self.cursor];
                let source = Vec2::new(position[0], position[2]);
                let curvature = ((position[1] - visible_ground_height(source, &[], &self.replay))
                    * 0.5)
                    .clamp(-1.0, 4.0);
                let (colors, a, b) = super::iso_horizon::frozen_attributes(
                    &[source],
                    &[position],
                    &[self.kit.normals[self.cursor]],
                    &[curvature],
                    &self.replay.map,
                );
                self.colors.push(colors[0]);
                self.splat_a.push(a[0]);
                self.splat_b.push(b[0]);
                self.cursor += 1;
            }
            _ => {
                self.phase = 3;
            }
        }
        self.phase == 3
    }

    pub(crate) fn finish(self) -> EyeGround {
        assert_eq!(self.phase, 3, "ground geometry is incomplete");
        let forms = (!self.kit.is_empty()).then(|| {
            let mut mesh = self.kit.finish();
            mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
            mesh.insert_attribute(ATTRIBUTE_SPLAT_A, self.splat_a);
            mesh.insert_attribute(ATTRIBUTE_SPLAT_B, self.splat_b);
            mesh
        });
        EyeGround {
            forms,
            ice: (!self.ice.is_empty()).then(|| self.ice.finish()),
        }
    }
}

fn ground_cell(
    gx: i32,
    gy: i32,
    replay: &ReplayRes,
    regions: &[Region],
    lo: Vec2,
    kit: &mut Kit,
    ice: &mut Kit,
) {
    let ground = |p: Vec2| visible_ground_height(p, &[], replay);
    let wind = Vec2::from_angle(WIND);
    let roll = hash(gx, gy, 0x9a);
    // About half the cells stay plain, in irregular patches, so the
    // detail gathers in fields rather than covering the snow evenly.
    let patch = hash(gx / 4, gy / 3, 0x9c) * 0.6 + hash(gx / 2, gy / 2, 0x9e) * 0.4;
    if roll > patch * 1.3 {
        return;
    }
    let p = lo
        + Vec2::new(
            (gx as f32 + 0.15 + 0.7 * hash(gx, gy, 0xa1)) * CELL,
            (gy as f32 + 0.15 + 0.7 * hash(gx, gy, 0xa3)) * CELL,
        );
    if !open_field(p, replay, regions) || settled_ground(p, replay, regions).is_none() {
        return;
    }
    let kind = hash(gx, gy, 0xa5);
    let turn = hash(gx, gy, 0xa7) * std::f32::consts::TAU;
    let veer = Vec2::from_angle(WIND + (hash(gx, gy, 0xa9) - 0.5) * 0.35);
    let seed = (gx, gy);
    if kind < 0.36 {
        let length = 10.0 + 16.0 * hash(gx, gy, 0xab);
        kit.sastruga(&ground, p, length, 0.7 + 1.0 * hash(gx, gy, 0xad), veer);
        if hash(gx, gy, 0xaf) < 0.6 {
            let q = p + wind.perp() * (2.5 + 2.0 * hash(gx, gy, 0xb1)) + wind * 3.0;
            kit.sastruga(
                &ground,
                q,
                length * 0.6,
                0.5 + 0.6 * hash(gx, gy, 0xb3),
                veer,
            );
        }
    } else if kind < 0.56 {
        kit.drift(
            &ground,
            p,
            4.0 + 5.0 * hash(gx, gy, 0xb5),
            0.8 + 1.0 * hash(gx, gy, 0xb7),
            veer,
            seed,
        );
    } else if kind < 0.74 {
        kit.talus(&ground, p, seed);
    } else if kind < 0.86 {
        let size = 2.4 + 3.6 * hash(gx, gy, 0xb9);
        kit.boulder(Vec3::new(p.x, ground(p), p.y), size, turn, seed);
        if hash(gx, gy, 0xbb) < 0.5 {
            kit.drift(
                &ground,
                p + wind * size * 1.9,
                size * 0.9,
                size * 0.3,
                veer,
                (gx + 99, gy),
            );
        }
    } else {
        ice.ice_plate(&ground, p, 2.5 + 4.5 * hash(gx, gy, 0xbd), turn, seed);
    }
}

fn ground_tor(k: i32, replay: &ReplayRes, lo: Vec2, hi: Vec2, kit: &mut Kit) {
    let middle = (lo + hi) * 0.5;
    let bearing = (k as f32 + 0.8 * hash(k, 0, 0xc1)) / 18.0 * std::f32::consts::TAU;
    let dir = Vec2::from_angle(bearing);
    // From the middle to the rectangle's edge along the bearing.
    let half = (hi - lo) * 0.5;
    let to_edge = (half.x / dir.x.abs().max(1e-3)).min(half.y / dir.y.abs().max(1e-3));
    let s = 240.0 + 200.0 * hash(k, 1, 0xc3);
    let p = middle + dir * (to_edge + s);
    let h = super::iso_horizon::ring_height(p, lo, hi, &replay.map);
    let size = 10.0 + 16.0 * hash(k, 2, 0xc5);
    kit.boulder(
        Vec3::new(p.x, h - size * 0.1, p.y),
        size,
        bearing,
        (k * 31, 5),
    );
    if hash(k, 3, 0xc7) < 0.6 {
        let q = p + dir.perp() * size * 1.4;
        let hq = super::iso_horizon::ring_height(q, lo, hi, &replay.map);
        kit.boulder(
            Vec3::new(q.x, hq - size * 0.1, q.y),
            size * 0.6,
            bearing + 1.0,
            (k * 31, 6),
        );
    }
}

/// The eye-level detail: the snow and rock forms (in the terrain material)
/// and the ice plates.
pub(crate) struct EyeGround {
    pub forms: Option<Mesh>,
    pub ice: Option<Mesh>,
}

/// Show the eye-level detail in first person only.
/// The zones' near-field detail (`iso_eye_zone`) is also `EyeOnly`, and
/// `iso_eye_zone::show_eye_zones` shows it as the view knows each zone.
#[allow(clippy::type_complexity)]
pub fn show_eye_ground(
    rig: Res<CameraRig>,
    mut detail: Query<&mut Visibility, (With<EyeOnly>, Without<super::iso_eye_zone::EyeZone>)>,
) {
    let want = if rig.mode.is_ego() {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    for mut vis in &mut detail {
        if *vis != want {
            *vis = want;
        }
    }
}

/// A per-camera scale for a piece the isometric cameras draw larger than
/// life so it reads from far away: in first person it is drawn at `factor`
/// of the scale it would otherwise have, about its origin (its foot), so it
/// stands at a person's scale beside the eye. The scale it would otherwise
/// have is whatever its own systems last set, so this composes with them.
#[derive(Component, Clone, Copy, Debug)]
pub struct EyeScale {
    factor: f32,
    /// The scale without this rule, and the scale this rule last wrote.
    base: Vec3,
    written: Option<Vec3>,
}

impl EyeScale {
    pub fn new(factor: f32) -> Self {
        Self {
            factor,
            base: Vec3::ONE,
            written: None,
        }
    }
}

/// First person draws crystals at this share of their isometric size: the
/// cryo outcrop stands about a scientist tall (16 units by the scale chart)
/// and the dressing clusters up to about 20, at or over the eye's 16.5,
/// and at the eye they fill the frame as towers. At 0.65 the outcrop
/// stands chest high to the eye, the size a person reads as a large
/// crystal growth.
pub const EYE_CRYSTAL_SCALE: f32 = 0.65;

/// Apply each `EyeScale` for the current camera.
/// Dressing at a site whose crystal is melting slumps with it.
pub fn apply_eye_scale(
    rig: Res<CameraRig>,
    melting: Option<Res<super::melt::Melting>>,
    mut pieces: Query<(
        &mut EyeScale,
        &mut Transform,
        Option<&super::iso_dressing::DressingZone>,
        Option<&super::iso_resource_site::CryoOutcrop>,
    )>,
) {
    let ego = rig.mode.is_ego();
    for (mut rule, mut t, dressing, outcrop) in &mut pieces {
        let zone = dressing
            .map(|d| d.zone())
            .or_else(|| outcrop.map(|face| face.zone()));
        let left = zone
            .zip(melting.as_ref())
            .map_or(1.0, |(zone, melting)| melting.left(zone));
        if rule.written != Some(t.scale) {
            // First seen, or another system set the scale since.
            rule.base = t.scale;
        }
        let want = if ego {
            rule.base * rule.factor
        } else {
            rule.base
        } * super::melt::slump(left);
        if t.scale != want {
            t.scale = want;
        }
        rule.written = Some(want);
    }
}

#[cfg(test)]
fn original_eye_ground_mesh(replay: &ReplayRes) -> EyeGround {
    let regions = regions::regions(replay);
    let (lo, hi) = super::iso_world::terrain_bounds(&replay.map);
    let ground = |p: Vec2| visible_ground_height(p, &[], replay);
    let wind = Vec2::from_angle(WIND);
    let mut kit = Kit::default();
    let mut ice = Kit::default();
    let (nx, ny) = (((hi.x - lo.x) / CELL) as i32, ((hi.y - lo.y) / CELL) as i32);
    for gy in 0..ny {
        for gx in 0..nx {
            let roll = hash(gx, gy, 0x9a);
            // About half the cells stay plain, in irregular patches, so the
            // detail gathers in fields rather than covering the snow evenly.
            let patch = hash(gx / 4, gy / 3, 0x9c) * 0.6 + hash(gx / 2, gy / 2, 0x9e) * 0.4;
            if roll > patch * 1.3 {
                continue;
            }
            let p = lo
                + Vec2::new(
                    (gx as f32 + 0.15 + 0.7 * hash(gx, gy, 0xa1)) * CELL,
                    (gy as f32 + 0.15 + 0.7 * hash(gx, gy, 0xa3)) * CELL,
                );
            if !open_field(p, replay, &regions) || settled_ground(p, replay, &regions).is_none() {
                continue;
            }
            let kind = hash(gx, gy, 0xa5);
            let turn = hash(gx, gy, 0xa7) * std::f32::consts::TAU;
            let veer = Vec2::from_angle(WIND + (hash(gx, gy, 0xa9) - 0.5) * 0.35);
            let seed = (gx, gy);
            if kind < 0.36 {
                let length = 10.0 + 16.0 * hash(gx, gy, 0xab);
                kit.sastruga(&ground, p, length, 0.7 + 1.0 * hash(gx, gy, 0xad), veer);
                if hash(gx, gy, 0xaf) < 0.6 {
                    let q = p + wind.perp() * (2.5 + 2.0 * hash(gx, gy, 0xb1)) + wind * 3.0;
                    kit.sastruga(
                        &ground,
                        q,
                        length * 0.6,
                        0.5 + 0.6 * hash(gx, gy, 0xb3),
                        veer,
                    );
                }
            } else if kind < 0.56 {
                kit.drift(
                    &ground,
                    p,
                    4.0 + 5.0 * hash(gx, gy, 0xb5),
                    0.8 + 1.0 * hash(gx, gy, 0xb7),
                    veer,
                    seed,
                );
            } else if kind < 0.74 {
                kit.talus(&ground, p, seed);
            } else if kind < 0.86 {
                let size = 2.4 + 3.6 * hash(gx, gy, 0xb9);
                kit.boulder(Vec3::new(p.x, ground(p), p.y), size, turn, seed);
                if hash(gx, gy, 0xbb) < 0.5 {
                    kit.drift(
                        &ground,
                        p + wind * size * 1.9,
                        size * 0.9,
                        size * 0.3,
                        veer,
                        (gx + 99, gy),
                    );
                }
            } else {
                ice.ice_plate(&ground, p, 2.5 + 4.5 * hash(gx, gy, 0xbd), turn, seed);
            }
        }
    }
    // Tors past the edge: landmarks on the near foothills, where the far
    // ring's ground is its own relief (past the seam's ease).
    let middle = (lo + hi) * 0.5;
    for k in 0..18 {
        let bearing = (k as f32 + 0.8 * hash(k, 0, 0xc1)) / 18.0 * std::f32::consts::TAU;
        let dir = Vec2::from_angle(bearing);
        // From the middle to the rectangle's edge along the bearing.
        let half = (hi - lo) * 0.5;
        let to_edge = (half.x / dir.x.abs().max(1e-3)).min(half.y / dir.y.abs().max(1e-3));
        let s = 240.0 + 200.0 * hash(k, 1, 0xc3);
        let p = middle + dir * (to_edge + s);
        let h = super::iso_horizon::ring_height(p, lo, hi, &replay.map);
        let size = 10.0 + 16.0 * hash(k, 2, 0xc5);
        kit.boulder(
            Vec3::new(p.x, h - size * 0.1, p.y),
            size,
            bearing,
            (k * 31, 5),
        );
        if hash(k, 3, 0xc7) < 0.6 {
            let q = p + dir.perp() * size * 1.4;
            let hq = super::iso_horizon::ring_height(q, lo, hi, &replay.map);
            kit.boulder(
                Vec3::new(q.x, hq - size * 0.1, q.y),
                size * 0.6,
                bearing + 1.0,
                (k * 31, 6),
            );
        }
    }
    let forms = (!kit.is_empty()).then(|| {
        let sources: Vec<Vec2> = kit
            .positions
            .iter()
            .map(|p| Vec2::new(p[0], p[2]))
            .collect();
        // Height over the ground stands in for curvature: the forms are
        // bumps, their crests the most convex.
        let curvature: Vec<f32> = kit
            .positions
            .iter()
            .zip(&sources)
            .map(|(p, &q)| ((p[1] - ground(q)) * 0.5).clamp(-1.0, 4.0))
            .collect();
        let (colors, splat_a, splat_b) = super::iso_horizon::frozen_attributes(
            &sources,
            &kit.positions,
            &kit.normals,
            &curvature,
            &replay.map,
        );
        let mut mesh = kit.finish();
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, colors);
        mesh.insert_attribute(ATTRIBUTE_SPLAT_A, splat_a);
        mesh.insert_attribute(ATTRIBUTE_SPLAT_B, splat_b);
        mesh
    });
    EyeGround {
        forms,
        ice: (!ice.is_empty()).then(|| ice.finish()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::camera::CameraMode;

    #[test]
    fn incremental_ground_preserves_original_attribute_and_index_bytes() {
        let mut replay =
            ReplayRes(crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        for generated in [false, true] {
            if generated {
                for zone in &mut replay.map.zones {
                    zone.id += 100;
                }
                for node in &mut replay.map.resources {
                    node.zone_id += 100;
                    node.x = Some(35.0 + node.zone_id as f32);
                    node.y = Some(24.0);
                }
            }
            let original = original_eye_ground_mesh(&replay);
            let actual = eye_ground_mesh(&replay);
            let bytes = |mesh: Option<Mesh>| mesh.map(|m| super::super::geometry::mesh_bytes(&m));
            assert_eq!(
                bytes(original.forms),
                bytes(actual.forms),
                "ground forms, generated={generated}"
            );
            assert_eq!(
                bytes(original.ice),
                bytes(actual.ice),
                "ice, generated={generated}"
            );
        }
    }

    #[test]
    fn crystals_shrink_about_their_foot_in_first_person_only() {
        let mut app = App::new();
        app.insert_resource(CameraRig::default());
        app.add_systems(Update, apply_eye_scale);
        let at = Vec3::new(4.0, 2.0, 9.0);
        let piece = app
            .world_mut()
            .spawn((
                EyeScale::new(0.5),
                Transform::from_translation(at).with_scale(Vec3::splat(0.8)),
            ))
            .id();
        let scale = |app: &App| app.world().get::<Transform>(piece).unwrap().scale;
        app.update();
        assert_eq!(scale(&app), Vec3::splat(0.8));
        app.world_mut().resource_mut::<CameraRig>().mode = CameraMode::Ego;
        app.update();
        assert_eq!(scale(&app), Vec3::splat(0.4));
        app.update();
        assert_eq!(scale(&app), Vec3::splat(0.4), "the rule does not compound");
        // Another system sets the piece's own scale: the rule applies to it.
        app.world_mut().get_mut::<Transform>(piece).unwrap().scale = Vec3::splat(1.0);
        app.update();
        assert_eq!(scale(&app), Vec3::splat(0.5));
        app.world_mut().resource_mut::<CameraRig>().mode = CameraMode::Follow;
        app.update();
        assert_eq!(scale(&app), Vec3::ONE);
        assert_eq!(app.world().get::<Transform>(piece).unwrap().translation, at);
    }

    #[test]
    fn the_eye_level_detail_shows_only_in_first_person() {
        for (mode, want) in [
            (CameraMode::Ego, Visibility::Inherited),
            (CameraMode::Follow, Visibility::Hidden),
            (CameraMode::Full, Visibility::Hidden),
        ] {
            let mut app = App::new();
            let mut rig = CameraRig::default();
            rig.mode = mode;
            app.insert_resource(rig);
            app.add_systems(Update, show_eye_ground);
            let detail = app.world_mut().spawn((EyeOnly, Visibility::Hidden)).id();
            app.update();
            assert_eq!(
                *app.world().get::<Visibility>(detail).unwrap(),
                want,
                "{mode:?}"
            );
        }
    }
}
