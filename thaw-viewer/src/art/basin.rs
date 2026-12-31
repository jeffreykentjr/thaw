//! The Far Shore. Its rock folds are public geography. Life and local
//! deposits enter through the same discovery path as other resource sites.
use super::regions::{Biome, Region};
use crate::replay::MapData;
use bevy::asset::RenderAssetUsages;
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::prelude::*;
use std::f32::consts::TAU;

const SITES: [(u32, f32, f32); 7] = [
    (100, 0., 0.),
    (107, -355., 0.),
    (114, -300., -320.),
    (121, 360., -100.),
    (128, 660., -330.),
    (135, 80., 345.),
    (142, 335., 640.),
];

pub(crate) fn matches(map: &MapData) -> bool {
    map.zones.len() == SITES.len()
        && SITES
            .iter()
            .all(|&(id, x, y)| map.zones.iter().any(|z| z.id == id && z.x == x && z.y == y))
}

fn fade(lo: f32, hi: f32, x: f32) -> f32 {
    let t = ((x - lo) / (hi - lo)).clamp(0., 1.);
    t * t * (3. - 2. * t)
}

const LAKE: Vec2 = Vec2::new(366., 738.);
const RADII: Vec2 = Vec2::new(141., 78.);

fn shore(p: Vec2) -> f32 {
    let q = (p - LAKE) / RADII;
    q.length() + 0.055 * (p.x * 0.067 + p.y * 0.048).sin() + 0.03 * (p.x * 0.13 - p.y * 0.16).sin()
}

// Keep the bed and both approaches to the station clear. The diagonal
// ridges separate sight lines. They break down into low dunes along the
// southern channel. These elevations also drive foot and helmet placement.
pub(super) fn relief(p: Vec2, map: &MapData, route: f32) -> f32 {
    let home = fade(119., 221., p.length());
    if home == 0. {
        return 0.;
    }
    let site = map
        .zones
        .iter()
        .map(|z| p.distance_squared(Vec2::new(z.x, z.y)))
        .fold(f32::INFINITY, f32::min)
        .sqrt();
    let x = p.x;
    let y = p.y;
    let channel = fade(23., 139., route) * fade(60., 164., site);
    let dip = (x * 0.017 - y * 0.008).sin();
    // Broad swells that bend and die out along their length. A steady wave
    // over a map this wide reads as corrugation from the overview, and its
    // stacked slopes shed the snow in brown stripes.
    let across = x * 0.0165 + y * 0.0105 + dip * 0.5 + 0.6 * (y * 0.0083 - x * 0.0049).sin();
    let folds = across.sin();
    let mass =
        0.71 + 0.29 * (x * 0.0091 - y * 0.0117 + 1.4 * (y * 0.0063 + x * 0.0038).sin()).sin();
    let bend = 1.3 * (x * 0.013 - y * 0.019).sin() + 0.9 * (y * 0.023 + x * 0.007 + 1.1).sin();
    let fluting = mass * (0.5 + 0.5 * (x * 0.058 + y * 0.034 + 2. * bend).sin());
    let serration = (x * 0.031 - y * 0.047 + bend).sin() * (y * 0.019 + x * 0.023).sin();
    let highlands = 1. - fade(25., 410., y);
    let ice = (0.48 + 0.52 * highlands)
        * (9. + 24. * folds * folds * mass + 6. * dip + 1.6 * fluting + 2.2 * serration);
    let saddle = fade(65., 154., site) * (1. - fade(154., 225., site));
    let shoulders = 3. * fade(10., 32., route) * fade(31., 64., site) * (0.7 + 0.3 * fluting);
    let wave = 4. * (0.012 * x + 0.009 * y).sin() + 2. * (0.024 * y).sin();
    let slope = fade(85., 510., -y) * 27. + fade(370., 685., x) * 19. * highlands;
    let height = (slope + wave + channel * ice + shoulders + saddle * (4. + 3. * dip)) * home;
    let bowl = 1. - fade(0.77, 1.19, shore(p));
    height * (1. - bowl) - bowl * 8.
}

#[derive(Default)]
struct Rock {
    pos: Vec<[f32; 3]>,
    colors: Vec<[f32; 4]>,
    triangles: Vec<u32>,
}

fn tint(rgb: u32) -> Vec3 {
    let srgb = Vec3::new(
        (rgb >> 16) as f32,
        ((rgb >> 8) & 255) as f32,
        (rgb & 255) as f32,
    ) / 255.;
    srgb * srgb
}

struct Rng(u32);
impl Rng {
    fn f(&mut self) -> f32 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 17;
        self.0 ^= self.0 << 5;
        (self.0 >> 8) as f32 / 16777216.
    }
    fn between(&mut self, a: f32, b: f32) -> f32 {
        a + (b - a) * self.f()
    }
}

impl Rock {
    fn vertex(&mut self, p: Vec3, col: Vec3) {
        self.pos.push(p.to_array());
        self.colors.push(col.extend(1.).to_array());
    }
    fn join(&mut self, start: u32, sides: u32) {
        for i in 0..sides {
            let j = (i + 1) % sides;
            let (a, b) = (start + i, start + j);
            self.triangles
                .extend([a, a + sides, b, b, a + sides, b + sides]);
        }
    }
    fn mesh(self) -> Mesh {
        let mut m = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        );
        m.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.pos);
        m.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
        m.insert_indices(Indices::U32(self.triangles));
        m.duplicate_vertices();
        m.compute_flat_normals();
        let mut uv = Vec::new();
        for face in m
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .unwrap()
            .as_float3()
            .unwrap()
            .as_chunks::<3>()
            .0
        {
            let [a, b, c] = face.map(Vec3::from);
            let normal = (b - a).cross(c - a).abs();
            for q in [a, b, c] {
                let plane = if normal.y > normal.x.max(normal.z) {
                    q.xz()
                } else if normal.x > normal.z {
                    q.zy()
                } else {
                    q.xy()
                };
                uv.push((plane * Vec2::new(0.058, 0.077)).to_array());
            }
        }
        m.insert_attribute(Mesh::ATTRIBUTE_UV_0, uv);
        m
    }

    fn crown(&mut self, sides: u32, point: Vec3, color: Vec3) {
        let apex = self.pos.len() as u32;
        let rim = apex - sides;
        self.vertex(point, color);
        for i in 0..sides {
            self.triangles
                .extend([rim + i, apex, rim + (i + 1) % sides]);
        }
    }

    /// Draw the numbers a slab would, so the rest of the field stays put.
    fn skip_slab(&self, rng: &mut Rng) {
        Self::default().slab(rng, Vec3::ZERO, Vec3::ONE, Vec2::X, Stone::Slate);
    }

    // A split block, with a long axis along the local joint in the rock.
    // Flat and tilted profiles give scree and calved floes different silhouettes.
    fn slab(&mut self, rng: &mut Rng, base: Vec3, size: Vec3, axis: Vec2, stone: Stone) {
        let [low, body, mineral, top] = stone.palette();
        let sides = 7;
        let cut = rng.between(-0.55, 0.55);
        let lean = rng.between(-0.27, 0.42);
        let color = body.lerp(mineral, rng.between(0., 0.45)) * rng.between(0.55, 1.11);
        let cap = color.lerp(
            top,
            if matches!(stone, Stone::Drift) {
                0.89
            } else {
                rng.between(0.06, 0.55)
            },
        );
        let outline: [_; 7] = std::array::from_fn(|i| {
            let angle = (i as f32 + rng.between(-0.22, 0.22)) * TAU / sides as f32;
            Vec2::from_angle(angle) * rng.between(0.7, 1.2)
        });
        for (k, (t, radius, paint)) in [
            (-1.4, 1.23, low),
            (0.32, 1., color * 0.64),
            (0.79, 0.65, cap),
        ]
        .into_iter()
        .enumerate()
        {
            let start = self.pos.len() as u32;
            for v in outline {
                let q = v * radius * rng.between(0.85, 1.14);
                let p = axis * (q.x + t * lean) * size.x + axis.perp() * q.y * size.z;
                let y = t + cut * q.x + rng.between(-0.12, 0.12);
                self.vertex(
                    base + Vec3::new(p.x, y * size.y, p.y),
                    paint * rng.between(0.74, 1.13),
                );
            }
            if k != 0 {
                self.join(start - sides, sides);
            }
        }
        let p = axis * (lean - cut * 0.25) * size.x;
        self.crown(sides, base + Vec3::new(p.x, size.y, p.y), cap);
    }

    // A long conchoidal fracture, an off-axis termination and a thin
    // internal reflection where the two halves meet. Bake the light paths
    // into the facets so intersecting splinters need no alpha sorting.
    fn shard(&mut self, rng: &mut Rng, base: Vec3, height: f32, width: f32, lean: Vec2) {
        let sides = 10;
        let axis = Vec2::from_angle(rng.between(0., TAU));
        let depth = rng.between(0.28, 0.66);
        let blue = tint(0x103d67);
        let vein = tint(0xb1eeff);
        let core = tint(0x178f98).lerp(tint(0x395b9e), rng.f());
        let cleave = rng.between(0.28, 0.41);
        let edge = rng.between(-0.39, 0.39);
        // Narrow facets on the knife edges catch a different reflection
        // from the large planes on either side.
        let rim = [
            0.,
            0.12,
            0.72,
            1.85,
            2.95,
            std::f32::consts::PI,
            3.26,
            4.02,
            5.19,
            6.09,
        ]
        .map(|a| {
            let uv = Vec2::from_angle(a);
            let q = (axis * uv.x + axis.perp() * uv.y * depth) * width;
            let color = if uv.x.abs() > 0.999 {
                vein * rng.between(0.74, 1.08)
            } else if uv.x.abs() > 0.9 {
                blue * 0.64
            } else {
                core * rng.between(0.38, 1.31)
            };
            (q, uv.x, color)
        });
        for (k, (h, r)) in [
            (-0.28, 1.17),
            (0.09, 1.),
            (cleave, 0.93),
            (cleave + 0.013, 0.96),
            (cleave + 0.043, 0.95),
            (0.76, 0.83),
            (0.85, 0.54),
        ]
        .into_iter()
        .enumerate()
        {
            let start = self.pos.len() as u32;
            for (q, u, c) in rim {
                let t = h + u * if k < 2 {
                    0.
                } else if k <= 4 {
                    0.16
                } else {
                    -0.105
                };
                let p = lean * t + q * r;
                let paint = match k {
                    0 => blue * 0.22,
                    1 => c * 0.56,
                    2 => c * 0.8,
                    3 => c.lerp(vein, 0.72 * (1. - u.abs()) + 0.22),
                    4 => c.lerp(core, 0.15),
                    5 => c.lerp(vein, 0.12),
                    _ => {
                        if u > 0. {
                            vein * 0.93
                        } else {
                            c.lerp(blue, 0.32)
                        }
                    }
                };
                self.vertex(base + Vec3::new(p.x, t * height, p.y), paint);
            }
            if k != 0 {
                self.join(start - sides, sides);
            }
        }
        let point = lean + axis * width * edge;
        self.crown(sides, base + Vec3::new(point.x, height, point.y), vein);
    }
}

#[derive(Copy, Clone)]
enum Stone {
    Glacier,
    Slate,
    Obsidian,
    Drift,
    Tufa,
}

impl Stone {
    fn palette(self) -> [Vec3; 4] {
        match self {
            Self::Glacier => [0x1b3043, 0x57788e, 0x79b1bc, 0xdaeef6],
            Self::Slate => [0x231e2c, 0x55423d, 0xa35b38, 0x947c69],
            Self::Obsidian => [0x1a1b29, 0x403839, 0x775342, 0xabc1cb],
            Self::Drift => [0x192c39, 0x4b6a7c, 0x8298a1, 0xe4f5fd],
            Self::Tufa => [0x21202e, 0x494133, 0x656131, 0x98884b],
        }
        .map(tint)
    }
}

// Traverse the ridge along strike. Each section runs from buried scree
// through the cliff to a wind-scoured crest and down the far slope. The
// dark seams dip across successive buttresses, cut by deeper joint planes.
struct Ridge {
    bearing: f32,
    spread: f32,
    radius: f32,
    height: f32,
    stone: Stone,
}

impl Ridge {
    fn for_zone(id: u32) -> Self {
        let (bearing, spread, radius, height, stone) = match id {
            107 => (2.76, 2.20, 71., 41., Stone::Glacier),
            114 => (-1.45, 2.17, 80., 47., Stone::Slate),
            121 => (1.3, 1.94, 76., 24., Stone::Glacier),
            128 => (-0.88, 2.42, 93., 61., Stone::Obsidian),
            135 => (2.67, 1.72, 79., 38., Stone::Tufa),
            _ => (-0.42, 1.53, 106., 31., Stone::Drift),
        };
        Self {
            bearing,
            spread,
            radius,
            height,
            stone,
        }
    }
    fn build(
        &self,
        c: Vec2,
        map: &MapData,
        ground: &impl Fn(Vec2) -> f32,
        rock: &mut Rock,
        rng: &mut Rng,
    ) {
        let [low, body, vein, snow] = self.stone.palette();
        let seed = rng.between(0., TAU);
        let span = self.radius * self.spread;
        let sections = (span / 1.35).ceil() as usize;
        let width = (self.height * 0.29).clamp(9., 15.);
        // Slate breaks along planes. Glacial channels deepen across
        // them, while tufa weathers into broad shoulders.
        let (joint, slope, bedding) = match self.stone {
            Stone::Slate => (1.04, 0.58, 0.92),
            Stone::Obsidian => (1.26, 0.93, 0.47),
            Stone::Glacier => (1.23, 0.65, 0.17),
            Stone::Drift => (0.72, 0.82, 0.58),
            Stone::Tufa => (0.54, 1.38, 0.35),
        };
        let mut previous = None;
        for i in 0..=sections {
            let t = i as f32 / sections as f32;
            let s = t * span;
            let n = Vec2::from_angle(self.bearing + self.spread * (t - 0.5));
            let strike = s * 0.15 + seed;
            let fold = (strike + (s * 0.097).sin()).sin();
            let fault = (1. - fade(0., 0.62, (s * 0.243 + seed + 0.85 * fold).sin().abs())) * joint;
            let rib = (s * 0.57 + seed).sin();
            let distance = self.radius + 3.9 * fold + 3.3 * fault - 1.6 * rib;
            let p = c + n * distance;
            let clearance = flank(map, p);
            if clearance < 36. {
                previous = None;
                continue;
            }
            let bed = ground(p);
            let end = fade(0., 0.13, t.min(1. - t)) * fade(36., 47., clearance);
            let mass = 0.43 + 0.43 * (t * TAU * 0.5).sin() + 0.11 * (s * 0.084 + seed).cos();
            let h = self.height
                * mass
                * (1. - 0.29 * fault + 0.13 * fold + 0.055 * rib + rng.between(-0.055, 0.055));
            let dip = 0.16 * (strike * 0.36).cos() + 0.048 * fold;
            let tint = body.lerp(vein, 0.29 + 0.23 * fold);
            let brightness = (1. - 0.55 * fault) * (0.88 + 0.12 * rib) * rng.between(0.88, 1.08);
            let cornice = if matches!(self.stone, Stone::Slate | Stone::Tufa) {
                0.38
            } else {
                0.83
            };
            let cap = tint.lerp(snow, cornice * (0.75 - 0.22 * fold));
            let toe = -width * 1.68;
            let foot = ground(p + n * toe);
            let cut = bedding * fade(-0.81, 0.45, (0.23 * s + seed).cos() + fold * 0.41);
            let lip = bedding * fade(-0.48, 0.63, (0.13 * s + 2.2 * seed).sin() - rib * 0.31);
            let start = rock.pos.len() as u32;
            // Radial displacement, fraction of the local relief, pigment.
            let section = [
                (toe, 0., low),
                (-width * 1.26, 0.07, body * 0.64),
                (-width * 0.87, 0.24 + 0.35 * dip, tint),
                (-width * 0.63, 0.34 + 0.49 * dip, body.lerp(low, cut)),
                (
                    -width * (0.58 + 0.22 * cut),
                    0.38 + 0.51 * dip,
                    body.lerp(vein, cut),
                ),
                (-width * 0.48, 0.58 + 0.66 * dip, tint),
                (-width * 0.26, 0.65 + 0.70 * dip, body.lerp(low, lip)),
                (-width * (0.22 + 0.2 * lip), 0.68 + 0.68 * dip, tint),
                (-width * 0.13, 0.79 + 0.47 * dip, body),
                (width * 0.21, 0.93 + 0.15 * dip, cap),
                (width * 0.62, 1., cap),
                (width * 1.01, 0.83 - 0.27 * dip, tint),
                (width * 1.35, 0.54, body),
                (width * 1.65, 0., low),
            ];
            for (j, (shift, v, col)) in section.into_iter().enumerate() {
                let groove = (2.4 * strike + v * 2.5).sin();
                let shift = shift * slope + 4. * (t * 10. + seed).sin() * v;
                let q = p + n * (shift + groove * 1.37 + rng.between(-0.51, 0.51));
                let y = if j == 0 {
                    foot - 10.
                } else if v == 0. {
                    ground(q) - 9.
                } else {
                    let base = foot + (bed - foot) * fade(0., 0.53, v);
                    base + h * v * end - (1. - end) * 14. + rng.between(-0.29, 0.29)
                };
                rock.vertex(
                    Vec3::new(q.x, y, q.y),
                    col * brightness * (0.93 + 0.11 * groove),
                );
                if let Some(last) = previous
                    && j != 0
                {
                    let a = last + j as u32 - 1;
                    let b = start + j as u32 - 1;
                    rock.triangles.extend([a, b, a + 1, a + 1, b, b + 1]);
                }
            }
            previous = Some(start);
            if i % 9 == 0 && end > 0.65 {
                let b = p - n * width * (0.48 + fault * 0.33);
                let axis = Vec2::from_angle(self.bearing + 0.78 + rng.between(-0.4, 0.91));
                let size = rng.between(0.29, 0.59) * width;
                let y = h * rng.between(0.37, 0.88);
                let block = Vec3::new(size, y, size * 0.5);
                rock.slab(
                    rng,
                    Vec3::new(b.x, sunk(ground, b, block, ground(b) - 0.73), b.y),
                    block,
                    axis,
                    self.stone,
                );
            }
            if i % 5 == 2 && end > 0.3 {
                let b = p + n * (toe + rng.between(-3., 5.));
                let size = rng.between(2.7, 7.2);
                let y = rng.between(0.58, 1.41) * size;
                let block = Vec3::new(size, y, size * 0.69);
                rock.slab(
                    rng,
                    Vec3::new(b.x, sunk(ground, b, block, ground(b) - 0.63), b.y),
                    block,
                    n.perp(),
                    self.stone,
                );
            }
        }
    }
}

pub(super) const WATER: f32 = -2.6;

#[cfg(test)]
pub(super) fn on_water(p: Vec2) -> bool {
    shore(p) < 1.05
}

/// The lowest ground under a block `reach` wide.
fn footing(ground: &impl Fn(Vec2) -> f32, p: Vec2, reach: f32) -> f32 {
    (0..8)
        .map(|k| ground(p + Vec2::from_angle(k as f32 * TAU / 8.) * reach))
        .fold(ground(p), f32::min)
}

/// How high a slab `size` may stand at `p` with its whole broken underside in
/// the ground, `y` at the most.
fn sunk(ground: &impl Fn(Vec2) -> f32, p: Vec2, size: Vec3, y: f32) -> f32 {
    let low = footing(ground, p, size.x.max(size.z) * 1.3);
    y.min(low + 0.3 * size.y - 0.15)
}

fn lagoon() -> Mesh {
    // Slope the outside margin below the bed. The terrain cuts the visible
    // shoreline through this continuous sheet, including the small inlets.
    let mut water = Rock::default();
    let (w, h) = (166u32, 92u32);
    for j in 0..=h {
        for i in 0..=w {
            let uv = Vec2::new(i as f32 / w as f32, j as f32 / h as f32) * 2.48 - Vec2::splat(1.24);
            let p = LAKE + uv * RADII;
            let d = shore(p);
            let crest = (p.x * 0.102 + p.y * 0.19).sin();
            let swell = (p.x * 0.052 - p.y * 0.39 + crest * 1.67).sin();
            let chop =
                (p.x * 0.16 + p.y * 0.81 + swell * 0.63 + (p.x * 0.06 - p.y * 0.13).sin() * 2.42)
                    .sin();
            let rim = fade(0.84, 1.01, d);
            let foam = fade(0.87, 0.93, d) * (1. - fade(0.94, 1.03, d)) * (0.61 + 0.35 * crest);
            let color = tint(0x092d49)
                .lerp(tint(0x146578), fade(0.30, 0.91, d + crest * 0.064))
                .lerp(tint(0x579b9e), rim)
                .lerp(tint(0xbbdfdf), foam);
            let gust = (p.x * 0.073 + p.y * 0.049 + crest * 1.52).cos();
            let glint = fade(0.78, 1., chop) * fade(0.21, 0.98, gust) * fade(-0.34, 0.94, swell);
            let y =
                WATER + (swell * 0.093 + chop * 0.055) * (1. - rim) - 10. * fade(0.975, 1.16, d);
            water.vertex(
                Vec3::new(p.x, y, p.y),
                color * (0.89 + 0.08 * swell + 0.12 * chop + 0.14 * gust)
                    + Vec3::splat(glint * 0.128),
            );
            let k = i + j * (w + 1);
            if i < w && j < h && d < 1.17 {
                water
                    .triangles
                    .extend([k, k + w + 1, k + 1, k + 1, k + w + 1, k + w + 2]);
            }
        }
    }
    water.mesh()
}

fn flank(map: &MapData, p: Vec2) -> f32 {
    map.routes
        .iter()
        .map(|edge| {
            let a = Vec2::from(edge.a);
            let d = Vec2::from(edge.b) - a;
            let t = ((p - a).dot(d) / d.length_squared().max(0.1)).clamp(0., 1.);
            p.distance(a + t * d)
        })
        .fold(f32::INFINITY, f32::min)
}

pub(super) fn outcrops(
    region: &Region,
    map: &MapData,
    ground: impl Fn(Vec2) -> f32,
) -> Vec<(Mesh, StandardMaterial)> {
    let id = region.zone;
    if id == 100 {
        return vec![];
    }
    let mut rng = Rng(id * 9419);
    let mut stone = Rock::default();
    let mut ice = Rock::default();
    let mut layers = Vec::new();
    let c = region.center;
    let ridge = Ridge::for_zone(id);
    ridge.build(c, map, &ground, &mut stone, &mut rng);
    // Keep the clearing and the team's approach distinct from the glass.
    // A few taller blades break in fans, with short splinters in their lee.
    if region.biome == Biome::CrystalField {
        let mut rng = Rng(id * 9437);
        for j in 0..8 {
            let a = j as f32 * 2.4 + 0.8;
            let p = c + Vec2::from_angle(a) * rng.between(41., 72.);
            if flank(map, p) < 35. {
                continue;
            }
            let scale = rng.between(0.61, 1.);
            let base = ground(p);
            let fan = Vec2::from_angle(a * 0.65);
            let block = Vec3::new(7.3, 2.8, 5.4);
            stone.slab(
                &mut rng,
                Vec3::new(p.x, sunk(&ground, p, block, base - 0.6), p.y),
                block,
                fan,
                ridge.stone,
            );
            for i in 0..18 {
                let side = Vec2::from_angle(i as f32 * 2.4 + a);
                let t = (i as f32 / 18.).sqrt();
                let b = p + side * t * 6.2;
                let height = scale * rng.between(25., 38.) * (1. - 0.84 * t);
                let width = rng.between(0.079, 0.163) * height;
                let lean = (side * t * 0.81 + fan * 0.27) * height;
                let y = if t > 0.65 {
                    ground(b)
                } else {
                    base.min(ground(b))
                };
                ice.shard(&mut rng, Vec3::new(b.x, y - 0.88, b.y), height, width, lean);
            }
        }
    }
    if id == 142 {
        layers.push((
            lagoon(),
            StandardMaterial {
                perceptual_roughness: 0.19,
                reflectance: 0.52,
                ..default()
            },
        ));
        // Rafted ice catches against the upwind bank. A separate train of
        // chips follows each plate, leaving the dark open channel legible.
        let mut rng = Rng(id * 9439);
        for i in 0..17 {
            let a = if i < 2 {
                rng.between(-2.24, -1.42)
            } else {
                rng.between(-1.3, 2.5)
            };
            let shoreward = Vec2::from_angle(a);
            let p = LAKE + shoreward * RADII * rng.between(0.69, 0.98);
            let size = if i < 5 {
                rng.between(7., 15.)
            } else {
                rng.between(2., 6.)
            };
            for j in 0..5 {
                let s = if j == 0 {
                    size
                } else {
                    size * rng.between(0.12, 0.54)
                };
                let off = Vec2::new(rng.between(0.94, 2.6), rng.between(-1.1, 1.1));
                let b = if j == 0 { p } else { p + off * size };
                let y = ground(b);
                if y > WATER {
                    continue;
                }
                let axis = Vec2::from_angle(a + 1.27 + rng.between(-0.43, 0.43));
                let depth = s * rng.between(0.31, 0.76);
                let floe = Vec3::new(s, 0.46 + s * 0.104, depth);
                // One caught on the bank lies on the bed.
                let float = if shore(b) > 0.9 {
                    sunk(&ground, b, floe, WATER - 0.19)
                } else {
                    WATER - 0.19
                };
                ice.slab(
                    &mut rng,
                    Vec3::new(b.x, float, b.y),
                    floe,
                    axis,
                    Stone::Drift,
                );
            }
        }
    }
    // Talus under the scarp, iron-stained fins above the fissure and
    // tide-worn shingles along the meltwater. Keep travel lines clear.
    let mut rng = Rng(id * 9441);
    for i in 0..106 {
        let n = Vec2::from_angle(rng.between(0., TAU));
        let p = c + n * rng.between(34., 115.);
        if flank(map, p) < 22. || (id == 142 && shore(p) < 1.01) {
            continue;
        }
        let fin = id == 114 && i % 7 == 0;
        let s = if fin {
            rng.between(2.1, 4.4)
        } else {
            rng.between(0.59, 3.72)
        };
        let height = if fin {
            rng.between(6., 15.)
        } else {
            s * rng.between(0.39, 0.87)
        };
        let cut = Vec2::from_angle(ridge.bearing + 1.4 + rng.between(-0.39, 0.39));
        let depth = rng.between(0.44, 0.88) * s;
        // Loose rock lies where the ground would hold it. On a bare snow
        // slope behind the crew it reads as hanging in the air.
        let slope = Vec2::new(
            ground(p + Vec2::X * 6.) - ground(p - Vec2::X * 6.),
            ground(p + Vec2::Y * 6.) - ground(p - Vec2::Y * 6.),
        ) / 12.;
        if !fin && slope.length() > 0.2 {
            stone.skip_slab(&mut rng);
            continue;
        }
        let block = Vec3::new(s, height, depth);
        let y = sunk(&ground, p, block, ground(p) - height * 0.17);
        stone.slab(&mut rng, Vec3::new(p.x, y, p.y), block, cut, ridge.stone);
    }
    if !stone.pos.is_empty() {
        layers.push((
            stone.mesh(),
            StandardMaterial {
                perceptual_roughness: 0.84,
                ..default()
            },
        ));
    }
    if !ice.pos.is_empty() {
        layers.push((
            ice.mesh(),
            StandardMaterial {
                // Frost on the larger shards takes the same mineral texture as
                // the scarp. The sheet ice on the lake retains a polished finish.
                perceptual_roughness: if region.biome == Biome::CrystalField {
                    0.51
                } else {
                    0.28
                },
                reflectance: 0.64,
                ..default()
            },
        ));
    }
    layers
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Route, Zone};

    fn geography() -> MapData {
        MapData {
            zones: SITES
                .iter()
                .map(|&(id, x, y)| Zone {
                    id,
                    x,
                    y,
                    name: String::new(),
                    is_outpost: id == 100,
                    terrain: None,
                })
                .collect(),
            ..default()
        }
    }

    #[test]
    fn far_shore_identified_from_public_coordinates_only() {
        let mut map = geography();
        map.zones.reverse();
        assert!(matches(&map));
        map.zones[0].x += 1.;
        assert!(!matches(&map));
        map.zones[0].x -= 1.;
        map.zones.pop();
        assert!(!matches(&map));
    }

    /// From the overview the open ground is snow: slopes steep enough to
    /// shed it (`SplatRules::snow_hold`) stay rare.
    #[test]
    fn open_relief_stays_gentle_enough_to_hold_snow() {
        let map = geography();
        let slope = |p: Vec2| {
            // Far from every trail, where the ridges stand at full height.
            let at = |q| relief(q, &map, 1000.);
            Vec2::new(
                at(p + Vec2::X * 2.) - at(p - Vec2::X * 2.),
                at(p + Vec2::Y * 2.) - at(p - Vec2::Y * 2.),
            )
            .length()
                / 4.
        };
        let points: Vec<_> = (-60..90)
            .flat_map(|x| (-56..88).map(move |y| Vec2::new(x as f32, y as f32) * 10.))
            .filter(|&p| shore(p) > 1.3)
            .collect();
        // A normal of 0.75 up is a slope of 0.88.
        let bare = points.iter().filter(|&&p| slope(p) > 0.88).count();
        assert!(bare * 100 < points.len(), "{bare} of {}", points.len());
    }

    #[test]
    fn cliffs_glass_and_lagoon_have_finite_nonzero_faces() {
        let mut map = geography();
        let xy = |i: usize| [SITES[i].1, SITES[i].2];
        for (a, b) in [(0, 1), (1, 2), (0, 3), (3, 4), (0, 5), (5, 6)] {
            map.routes.push(Route {
                id: None,
                a: xy(a),
                b: xy(b),
                length: None,
            });
        }
        for &(zone, x, y) in &SITES {
            let region = Region {
                zone,
                center: Vec2::new(x, y),
                radius: 46.,
                biome: if matches!(zone, 121 | 128) {
                    Biome::CrystalField
                } else {
                    Biome::IceSheet
                },
            };
            let layers = outcrops(&region, &map, |p| relief(p, &map, flank(&map, p)));
            assert_eq!(
                layers.len(),
                match zone {
                    100 => 0,
                    121 | 128 => 2,
                    142 => 3,
                    _ => 1,
                }
            );
            for (mesh, _) in layers {
                let positions = mesh
                    .attribute(Mesh::ATTRIBUTE_POSITION)
                    .unwrap()
                    .as_float3()
                    .unwrap();
                assert!(!positions.is_empty());
                assert_eq!(positions.len() % 3, 0);
                for tri in positions.as_chunks::<3>().0 {
                    let [a, b, c] = tri.map(Vec3::from);
                    assert!(a.is_finite() && b.is_finite() && c.is_finite());
                    assert!(
                        (b - a).cross(c - a).length_squared() > 1e-10,
                        "zero area at {zone}: {tri:?}"
                    );
                }
            }
        }
    }
}
