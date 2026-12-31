//! Near-field ground detail inside the zones for the first-person eye:
//! pebbles, scree and crust plates, lichen tufts and moss cushions on the
//! warm ground, and ground marks (frost, lichen crust, meltwater and boot
//! scuffs). The stones also follow each route's verge out of the zone.
//!
//! The isometric cameras look down on a zone from far away, where the
//! terrain layers carry it, but the eye stands 16.5 units over the ground
//! and sees it a few units away, where it reads as a flat smear. This fills
//! the ground round the eye at the scale a person reads: stones a few
//! centimeters to a third of a meter across (about 10 units to the meter),
//! with a finer CC0 surface (`tools/viewer/build_near_surfaces.py`) than the
//! terrain's layers. It is drawn in first person only, so the isometric
//! frames do not change, and spawned the first time the camera is in first
//! person, after preparation. The camera gesture runs no mesh constructor.
//!
//! A piece stands only where the ground is drawn at one height in every
//! state of knowledge checked (`settled`), since the meshes are built once
//! and the drawn ground moves with what the view knows. On the sample map
//! that is a tenth to a half of a zone's ground, most of it along the
//! routes' public beds; filling the rest needs detail rebuilt for the known
//! set, which this module does not do.
//!
//! Seat honesty: the stones, crust and scuffs are a function of the public
//! map only (a fixed hash grid in each zone, kept off the routes' treads
//! and the station, and never shaped by where the nodes stand, which a view
//! may not have seen), and each zone's set shows only while the view
//! knows the zone, the rule `iso_dressing::update_dressing` uses. Frost and
//! meltwater follow the zone's thaw as the view knows it (`view_thaw`): the
//! frame's level while the zone is in view, and nothing new otherwise.

use bevy::asset::RenderAssetUsages;
use bevy::image::{CompressedImageFormats, ImageSampler, ImageType};
use bevy::mesh::PrimitiveTopology;
use bevy::prelude::*;

use crate::camera::CameraRig;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::{Frame, ReplayRes};

use super::iso_surface::visible_ground_height;
use super::regions::{self, Biome, Region};

/// What one zone entity draws, which decides when it shows.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Layer {
    /// Stones, scree and crust: public, shown while the zone is known.
    Stones,
    /// Boot scuffs along the routes: public, shown while the zone is known.
    Scuffs,
    /// Frost: while the zone is known and not seen thawed.
    Frost,
    /// Meltwater: while the zone is in view and thawing.
    Meltwater,
}

/// A zone's near-field detail in one layer.
#[derive(Component, Clone, Copy, Debug)]
pub struct EyeZone {
    pub zone: u32,
    pub layer: Layer,
}

/// The scatter's grid, world units: one placement a cell at most.
const CELL: f32 = 3.2;
/// Stones keep this far from a route's center line (its worn tread). They
/// keep no clearance round the nodes: a view that has not seen a node does
/// not draw it, and a bare circle in the scatter would mark where it is.
/// The one gap is where ore rocks would stand, which every zone keeps whether
/// it has ore or not, so it tells nothing.
const TREAD_CLEAR: f32 = 4.5;
/// Gravel kicked to the tread's edge lies between this and `TREAD_CLEAR`
/// from the center line: the routes' beds are public ground, drawn at one
/// height in every view, so the edge of the path can always carry it.
const GRAVEL_CLEAR: f32 = 2.9;
/// Stones stand only where the ground rises less than this per unit.
const MAX_SLOPE: f32 = 0.45;
/// The scatter reaches this share of the region's radius.
const REACH: f32 = 1.05;
/// Past the region, stones follow a route this far to either side of its
/// line, so the walk between two zones is not over bare ground.
const VERGE: f32 = 15.0;
/// The ground may differ by this much between states of knowledge where a
/// piece stands: the zone known alone or with every other zone.
const SEAM_TOLERANCE: f32 = 0.25;
/// Marks sit this far over the ground (with a depth bias on top).
const MARK_LIFT: f32 = 0.07;
/// World units per repeat of the near surface texture (about a meter).
const UV_SCALE: f32 = 10.0;
/// The mean linear value of the near albedo tile (`MEAN` in the bake
/// script): vertex colors are divided by it so a stone keeps its token.
const NEAR_ALBEDO_MEAN: f32 = 0.8;
/// A zone the view sees at this thaw level or more has no frost left, and
/// meltwater shows from `MELT_FROM`.
const FROST_UNTIL: f32 = 0.5;
const MELT_FROM: f32 = 0.35;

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

/// Linear albedo for a stone, before the near texture: the art bible's
/// rock tokens (warm rock 0.20 0.16 0.11 on warm ground, a cooler slate on
/// snow, charcoal basalt at the vents).
fn stone_color(biome: Biome, cold: bool, shade: f32) -> Vec3 {
    let base = match (biome, cold) {
        (Biome::VentField, _) => Vec3::new(0.075, 0.068, 0.062),
        (_, true) => Vec3::new(0.13, 0.145, 0.16),
        (_, false) => Vec3::new(0.20, 0.16, 0.11),
    };
    base * (0.75 + 0.5 * shade)
}

/// Snow on a stone's top faces on cold ground (`snow.lit` hint).
const SNOW: Vec3 = Vec3::new(0.80, 0.82, 0.85);
/// Thin ice plates on the ice sheet, vent crust at the vents.
const ICE_CRUST: Vec3 = Vec3::new(0.42, 0.58, 0.70);
const VENT_CRUST: Vec3 = Vec3::new(0.16, 0.085, 0.045);

/// Moss and lichen on warm ground (the art bible's `moss` and `lichen`
/// albedo hints): a dark foot, a gold-olive tip, a paler crust.
const MOSS_DARK: Vec3 = Vec3::new(0.085, 0.062, 0.016);
const MOSS_LIT: Vec3 = Vec3::new(0.30, 0.19, 0.03);
const LICHEN: Vec3 = Vec3::new(0.21, 0.17, 0.08);
const LICHEN_PALE: Vec3 = Vec3::new(0.36, 0.33, 0.19);
/// The pale mineral stain round a vent's spalled chips.
const SULFUR: Vec3 = Vec3::new(0.42, 0.35, 0.13);

/// Whether the ground at `p` is drawn cold (snow and ice) once the zones
/// round it are known: the terrain draws a warm ochre field round every
/// vent, moss and camp zone out to about 2.6 of its radii, and along the
/// valleys between them (`iso_terrain_splat`), even where the zone is a
/// crystal field. A function of the public map only.
fn cold_ground(p: Vec2, regions: &[Region]) -> bool {
    let warm = |r: &Region| matches!(r.biome, Biome::VentField | Biome::MossHollow | Biome::Camp);
    if regions
        .iter()
        .any(|r| warm(r) && p.distance(r.center) < r.radius * 2.6 + 12.0)
    {
        return false;
    }
    let Some(camp) = regions.iter().find(|r| r.biome == Biome::Camp) else {
        return true;
    };
    !regions
        .iter()
        .filter(|r| warm(r) && r.zone != camp.zone)
        .any(|r| {
            let ab = camp.center - r.center;
            let t = ((p - r.center).dot(ab) / ab.length_squared().max(1.0)).clamp(0.0, 1.0);
            p.distance(r.center + ab * t) < r.radius.max(camp.radius) * 1.6 + 12.0
        })
}

/// Faceted, textured stones: positions, flat normals, planar UVs and
/// tangents, and vertex colors.
#[derive(Default)]
struct Stones {
    /// Each stone's foot, for the tests.
    feet: Vec<Vec3>,
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    uvs: Vec<[f32; 2]>,
    tangents: Vec<[f32; 4]>,
    colors: Vec<[f32; 4]>,
}

impl Stones {
    /// One flat triangle facing away from `inside`, its texture projected
    /// along the axis nearest its normal.
    fn triangle(&mut self, a: Vec3, b: Vec3, c: Vec3, inside: Vec3, color: Vec3, snow: bool) {
        let mut n = (b - a).cross(c - a).normalize_or_zero();
        let (b, c) = if n.dot((a + b + c) / 3.0 - inside) < 0.0 {
            n = -n;
            (c, b)
        } else {
            (b, c)
        };
        let axis = n.abs();
        let project = |p: Vec3| -> Vec2 {
            let uv = if axis.y >= axis.x && axis.y >= axis.z {
                Vec2::new(p.x, p.z)
            } else if axis.x >= axis.z {
                Vec2::new(p.z, p.y)
            } else {
                Vec2::new(p.x, p.y)
            };
            uv / UV_SCALE
        };
        let (ua, ub, uc) = (project(a), project(b), project(c));
        // The tangent along +u and the bitangent along +v, from the
        // triangle's edges, then the handedness Bevy reads from w.
        let (e1, e2) = (b - a, c - a);
        let (d1, d2) = (ub - ua, uc - ua);
        let det = d1.x * d2.y - d2.x * d1.y;
        let r = if det.abs() < 1e-8 { 0.0 } else { 1.0 / det };
        let t = ((e1 * d2.y - e2 * d1.y) * r)
            .reject_from(n)
            .normalize_or(n.any_orthonormal_vector());
        let bt = (e2 * d1.x - e1 * d2.x) * r;
        let w = if n.cross(t).dot(bt) < 0.0 { -1.0 } else { 1.0 };
        let top = snow && n.y > 0.72;
        let tint = if top { SNOW } else { color } / NEAR_ALBEDO_MEAN;
        let tint = [tint.x, tint.y, tint.z, 1.0];
        for (p, uv) in [(a, ua), (b, ub), (c, uc)] {
            self.positions.push(p.to_array());
            self.normals.push(n.to_array());
            self.uvs.push(uv.to_array());
            self.tangents.push([t.x, t.y, t.z, w]);
            self.colors.push(tint);
        }
    }

    /// A stone: a low faceted lump sunk a little into the ground, wider
    /// than tall. `size` is its radius in world units.
    fn stone(
        &mut self,
        foot: Vec3,
        size: f32,
        turn: f32,
        seed: (i32, i32),
        color: Vec3,
        snow: bool,
    ) {
        self.feet.push(foot);
        let sides: usize = if size < 0.8 { 5 } else { 6 };
        let (a, b) = seed;
        let height = if size < 1.0 {
            0.35 + 0.20 * hash(a, b, 0x13)
        } else {
            0.45 + 0.4 * hash(a, b, 0x13)
        };
        let ring = |level: i32, scale: f32, rise: f32| -> Vec<Vec3> {
            (0..sides)
                .map(|i| {
                    let angle = turn + i as f32 * std::f32::consts::TAU / sides as f32;
                    let r = scale * (0.7 + 0.5 * hash(a + i as i32, b + level, 0x17));
                    foot + Vec3::new(
                        angle.cos() * r * size,
                        (rise * height - 0.2) * size,
                        angle.sin() * r * size * 0.8,
                    )
                })
                .collect()
        };
        let low = ring(0, 1.0, 0.0);
        let mid = ring(1, 0.85, 0.65);
        let top = foot
            + Vec3::new(
                (hash(a, b, 0x19) - 0.5) * size * 0.4,
                (height * (0.95 + 0.2 * hash(a, b, 0x1b)) - 0.2) * size,
                (hash(a, b, 0x1d) - 0.5) * size * 0.4,
            );
        let crown = ring(2, 0.52, 0.85);
        let inside = foot + Vec3::Y * size * height * 0.2;
        for i in 0..sides {
            let j = (i + 1) % sides;
            self.triangle(low[i], mid[i], low[j], inside, color, snow);
            self.triangle(low[j], mid[i], mid[j], inside, color, snow);
            if size < 1.0 {
                self.triangle(mid[i], crown[i], mid[j], inside, color, snow);
                self.triangle(mid[j], crown[i], crown[j], inside, color, snow);
                self.triangle(crown[i], top, crown[j], inside, color, snow);
            } else {
                self.triangle(mid[i], top, mid[j], inside, color, snow);
            }
        }
    }

    /// One blade of a tuft, drawn from both sides with a normal leaning up
    /// so the two faces shade alike: dark at the foot, `tip` at the top.
    fn blade(&mut self, left: Vec3, right: Vec3, top: Vec3, foot: Vec3, tip: Vec3) {
        let face = (right - left).cross(top - left).normalize_or(Vec3::Y);
        let face = if face.y < 0.0 { -face } else { face };
        let n = (face * 0.25 + Vec3::Y).normalize();
        let t = (right - left).reject_from(n).normalize_or(Vec3::X);
        let colors = [foot, foot, tip].map(|c| {
            let c = c / NEAR_ALBEDO_MEAN;
            [c.x, c.y, c.z, 1.0]
        });
        for order in [[0, 1, 2], [0, 2, 1]] {
            for k in order {
                let p = [left, right, top][k];
                self.positions.push(p.to_array());
                self.normals.push(n.to_array());
                self.uvs.push([p.x / UV_SCALE, p.z / UV_SCALE]);
                self.tangents.push([t.x, t.y, t.z, 1.0]);
                self.colors.push(colors[k]);
            }
        }
    }

    /// A lichen tuft: a spray of short stiff blades leaning out from one
    /// foot, a few centimeters to a hand tall. `size` is its height.
    fn tuft(&mut self, foot: Vec3, size: f32, seed: (i32, i32), tip: Vec3) {
        let (a, b) = seed;
        let blades = 9 + (hash(a, b, 0xa1) * 6.0) as i32;
        for k in 0..blades {
            let angle = (k as f32 + hash(a + k, b, 0xa3)) / blades as f32 * std::f32::consts::TAU;
            let out = Vec3::new(angle.cos(), 0.0, angle.sin());
            let side = Vec3::new(-out.z, 0.0, out.x);
            let lean = 0.25 + 0.75 * hash(a, b + k, 0xa5);
            let tall = size * (0.55 + 0.45 * hash(a + k, b + k, 0xa7));
            let root = foot + out * size * 0.12 - Vec3::Y * 0.05;
            let width = size * 0.06 + 0.025;
            let top = root + out * tall * lean * 0.8 + Vec3::Y * tall;
            let shade = 0.8 + 0.4 * hash(a - k, b, 0xa9);
            self.blade(
                root - side * width,
                root + side * width,
                top,
                MOSS_DARK.lerp(tip, 0.35),
                tip * shade,
            );
        }
    }

    /// A crust plate: a thin flat polygon lying on the ground, tilted with
    /// it, its edge just proud of it.
    #[allow(clippy::too_many_arguments)]
    fn plate(
        &mut self,
        ground: &impl Fn(Vec2) -> f32,
        ok: &impl Fn(Vec2) -> bool,
        at: Vec2,
        size: f32,
        turn: f32,
        seed: (i32, i32),
        color: Vec3,
    ) {
        const SIDES: i32 = 7;
        let pts: Vec<Vec2> = (0..SIDES)
            .map(|i| {
                let angle = turn + i as f32 * std::f32::consts::TAU / SIDES as f32;
                let r = size * (0.55 + 0.55 * hash(seed.0 + i, seed.1, 0x21));
                at + Vec2::new(angle.cos() * r, angle.sin() * r * 0.75)
            })
            .collect();
        // Every corner must stand where the ground is settled.
        if !pts.iter().copied().all(ok) {
            return;
        }
        let rise = 0.12 + 0.1 * hash(seed.0, seed.1, 0x23);
        let center = Vec3::new(at.x, ground(at) + rise, at.y);
        let inside = center - Vec3::Y * 40.0;
        let top: Vec<Vec3> = pts
            .iter()
            .map(|&p| Vec3::new(p.x, ground(p) + rise, p.y))
            .collect();
        let foot: Vec<Vec3> = pts
            .iter()
            .map(|&p| Vec3::new(p.x, ground(p) - 0.1, p.y))
            .collect();
        for i in 0..SIDES as usize {
            let j = (i + 1) % SIDES as usize;
            self.triangle(center, top[j], top[i], inside, color, false);
            self.triangle(top[i], top[j], foot[j], inside, color * 0.8, false);
            self.triangle(top[i], foot[j], foot[i], inside, color * 0.8, false);
        }
    }

    fn finish(self) -> Option<Mesh> {
        if self.positions.is_empty() {
            return None;
        }
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        );
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals);
        mesh.insert_attribute(Mesh::ATTRIBUTE_UV_0, self.uvs);
        mesh.insert_attribute(Mesh::ATTRIBUTE_TANGENT, self.tangents);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
        Some(mesh)
    }
}

/// Flat ground marks: feathered fans that follow the ground, alpha in the
/// vertex color.
#[derive(Default)]
struct Marks {
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    colors: Vec<[f32; 4]>,
}

impl Marks {
    /// An irregular oval mark of radii `radius` turned by `turn`, opaque
    /// to `alpha` in the middle and fading to nothing at the rim.
    #[allow(clippy::too_many_arguments)]
    fn oval(
        &mut self,
        ground: &impl Fn(Vec2) -> f32,
        ok: &impl Fn(Vec2) -> bool,
        at: Vec2,
        radius: Vec2,
        turn: f32,
        seed: (i32, i32),
        color: Vec3,
        alpha: f32,
    ) -> bool {
        const SIDES: i32 = 10;
        let along = Vec2::from_angle(turn);
        let point = |i: i32, f: f32| -> Vec2 {
            let i = i % SIDES;
            let angle = i as f32 * std::f32::consts::TAU / SIDES as f32;
            let warp = 0.75 + 0.4 * hash(seed.0 + i, seed.1, 0x31);
            let local = Vec2::new(angle.cos() * radius.x, angle.sin() * radius.y) * warp * f;
            at + along * local.x + along.perp() * local.y
        };
        // Every vertex must stand where the ground is settled, or the mark
        // is not drawn at all.
        let inner: Vec<Vec2> = (0..SIDES).map(|i| point(i, 0.55)).collect();
        let rim: Vec<Vec2> = (0..SIDES).map(|i| point(i, 1.0)).collect();
        if !std::iter::once(at)
            .chain(inner.iter().copied())
            .chain(rim.iter().copied())
            .all(ok)
        {
            return false;
        }
        let lift = |p: Vec2| Vec3::new(p.x, ground(p) + MARK_LIFT, p.y);
        let c = |a: f32| [color.x, color.y, color.z, a];
        let center = lift(at);
        for i in 0..SIDES as usize {
            let j = (i + 1) % SIDES as usize;
            let (p, q) = (lift(inner[i]), lift(inner[j]));
            let (r, s) = (lift(rim[i]), lift(rim[j]));
            for (v, a) in [(center, alpha), (q, alpha), (p, alpha)] {
                self.push(v, c(a));
            }
            for (v, a) in [
                (p, alpha),
                (q, alpha),
                (s, 0.0),
                (p, alpha),
                (s, 0.0),
                (r, 0.0),
            ] {
                self.push(v, c(a));
            }
        }
        true
    }

    fn push(&mut self, at: Vec3, color: [f32; 4]) {
        self.positions.push(at.to_array());
        self.normals.push([0.0, 1.0, 0.0]);
        self.colors.push(color);
    }

    fn finish(self) -> Option<Mesh> {
        if self.positions.is_empty() {
            return None;
        }
        let mut mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        );
        mesh.insert_attribute(Mesh::ATTRIBUTE_POSITION, self.positions);
        mesh.insert_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals);
        mesh.insert_attribute(Mesh::ATTRIBUTE_COLOR, self.colors);
        Some(mesh)
    }
}

/// The distance from `p` to the nearest route's center line.
fn route_distance(p: Vec2, replay: &ReplayRes) -> f32 {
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

/// The scatter thins out over the apron: the ground past the region that
/// the terrain draws with it (the warm field round a vent, moss or camp
/// zone runs to about 2.6 radii), to this share of the radius.
const APRON: f32 = 1.9;

/// Whether `p` lies inside the region or its apron (not only on a route's
/// verge).
fn within(p: Vec2, region: &Region) -> bool {
    p.distance(region.center) < region.radius * APRON
}

/// How much of the scatter stands at `p`: all of it inside the region,
/// thinning to a third at the apron's rim.
fn thinning(p: Vec2, region: &Region) -> f32 {
    let t = ((p.distance(region.center) / region.radius - REACH) / (APRON - REACH)).clamp(0.0, 1.0);
    1.0 - 0.67 * t * t * (3.0 - 2.0 * t)
}

/// How far from the region's center its scatter can reach: the region, and
/// half of each route that starts in it (the far half is the other zone's).
fn reach(region: &Region, replay: &ReplayRes) -> f32 {
    replay
        .map
        .routes
        .iter()
        .filter_map(|route| {
            let a = Vec2::from_array(route.a);
            let b = Vec2::from_array(route.b);
            let near = a.distance(region.center).min(b.distance(region.center));
            (near < region.radius).then(|| near + a.distance(b) * 0.5 + VERGE)
        })
        .fold(region.radius * APRON, f32::max)
}

/// Whether a piece may stand at `p` in `region`: inside it or on the verge
/// of a route, nearer its center than any other zone's, off the station
/// (which every view draws) and off the ground ore rocks would stand on.
fn free(p: Vec2, region: &Region, regions: &[Region], replay: &ReplayRes) -> bool {
    (within(p, region) || route_distance(p, replay) < VERGE)
        && regions
            .iter()
            .all(|r| r.zone == region.zone || p.distance(r.center) > p.distance(region.center))
        && !super::iso_geothermal_site::on_ore_ground(replay, region.zone, p, 1.5)
        && crate::ego::clear_of_drawn_station(replay, p).distance(p) < 1e-3
}

/// The ground at `p` if it is drawn at one height (within `SEAM_TOLERANCE`)
/// whether the zone is known alone, with any one other zone, or with every
/// other zone, else `None`. Larger partial sets are not checked.
fn settled(p: Vec2, region: &Region, regions: &[Region], replay: &ReplayRes) -> Option<f32> {
    let one = visible_ground_height(p, std::slice::from_ref(region), replay);
    let near = |h: f32| (h - one).abs() <= SEAM_TOLERANCE;
    if !near(visible_ground_height(p, regions, replay)) {
        return None;
    }
    regions
        .iter()
        .filter(|r| r.zone != region.zone)
        .all(|other| {
            near(visible_ground_height(
                p,
                &[region.clone(), other.clone()],
                replay,
            ))
        })
        .then_some(one)
}

/// One zone's near-field detail: stones, scuffs, frost and meltwater.
pub(crate) struct ZoneDetail {
    /// Where each stone stands (its foot on the ground); the tests read it.
    #[cfg_attr(not(test), allow(dead_code))]
    pub feet: Vec<Vec3>,
    pub stones: Option<Mesh>,
    pub scuffs: Option<Mesh>,
    pub frost: Option<Mesh>,
    pub meltwater: Option<Mesh>,
}

/// The near-field detail of one region. A function of the map only.
#[cfg(test)]
pub(crate) fn zone_detail(region: &Region, regions: &[Region], replay: &ReplayRes) -> ZoneDetail {
    let mut builder = ZoneBuilder::new(region.clone(), regions.to_vec(), replay.map.clone());
    while !builder.step() {}
    builder.finish()
}

pub(crate) struct ZoneBuilder {
    replay: ReplayRes,
    region: Region,
    regions: Vec<Region>,
    cells: i32,
    cursor: usize,
    route: usize,
    walker: i32,
    print: i32,
    phase: u8,
    stones: Stones,
    frost: Marks,
    melt: Marks,
    scuffs: Marks,
}

impl ZoneBuilder {
    pub(crate) fn with_station(
        mut self,
        layout: Option<std::sync::Arc<super::station_layout::Layout>>,
    ) -> Self {
        super::station_layout::builder_inputs(layout, &mut self.replay);
        self
    }
    pub(crate) fn new(region: Region, regions: Vec<Region>, map: crate::replay::MapData) -> Self {
        let replay = ReplayRes(crate::replay::Replay { map, ..default() });
        Self {
            cells: (reach(&region, &replay) / CELL).ceil() as i32,
            replay,
            region,
            regions,
            cursor: 0,
            route: 0,
            walker: 0,
            print: 0,
            phase: 0,
            stones: Stones::default(),
            frost: Marks::default(),
            melt: Marks::default(),
            scuffs: Marks::default(),
        }
    }

    pub(crate) fn step(&mut self) -> bool {
        let width = (2 * self.cells + 1) as usize;
        match self.phase {
            0 if self.cursor < width * width => {
                let gx = (self.cursor % width) as i32 - self.cells;
                let gy = (self.cursor / width) as i32 - self.cells;
                zone_cell(
                    gx,
                    gy,
                    &self.region,
                    &self.regions,
                    &self.replay,
                    &mut self.stones,
                    &mut self.frost,
                    &mut self.melt,
                    &mut self.scuffs,
                );
                self.cursor += 1;
            }
            0 => {
                self.phase = 1;
            }
            1 if self.route < self.replay.map.routes.len() => {
                let route = &self.replay.map.routes[self.route];
                let length = Vec2::from_array(route.a).distance(Vec2::from_array(route.b));
                let stride = 3.4 + 0.5 * hash(self.route as i32, self.walker, 0x73);
                if length < 1.0 || self.print >= (length / stride) as i32 {
                    self.print = 0;
                    self.walker += 1;
                    if self.walker == 2 {
                        self.walker = 0;
                        self.route += 1;
                    }
                } else {
                    zone_print(
                        self.route as i32,
                        self.walker,
                        self.print,
                        &self.region,
                        &self.regions,
                        &self.replay,
                        &mut self.scuffs,
                    );
                    self.print += 1;
                }
            }
            _ => {
                self.phase = 2;
            }
        }
        self.phase == 2
    }

    pub(crate) fn finish(mut self) -> ZoneDetail {
        assert_eq!(self.phase, 2, "zone geometry is incomplete");
        ZoneDetail {
            feet: std::mem::take(&mut self.stones.feet),
            stones: self.stones.finish(),
            scuffs: self.scuffs.finish(),
            frost: self.frost.finish(),
            meltwater: self.melt.finish(),
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn zone_cell(
    gx: i32,
    gy: i32,
    region: &Region,
    regions: &[Region],
    replay: &ReplayRes,
    stones: &mut Stones,
    frost: &mut Marks,
    melt: &mut Marks,
    crust: &mut Marks,
) {
    let ground = |p: Vec2| visible_ground_height(p, std::slice::from_ref(region), replay);
    let z = region.zone as i32;
    let spot = |q: Vec2| -> Option<f32> {
        (free(q, region, regions, replay) && route_distance(q, replay) > TREAD_CLEAR)
            .then(|| settled(q, region, regions, replay))
            .flatten()
    };
    let level = |q: Vec2| settled(q, region, regions, replay).is_some();
    let (a, b) = (gx + z * 1013, gy - z * 787);
    // Pieces gather in patches, so the ground reads as weathered in
    // places rather than evenly strewn.
    let patch = hash(a.div_euclid(5), b.div_euclid(4), 0x41) * 0.65
        + hash(a.div_euclid(2), b.div_euclid(2), 0x43) * 0.35;
    let roll = hash(a, b, 0x45);
    let p = region.center
        + Vec2::new(
            (gx as f32 + hash(a, b, 0x47) - 0.5) * CELL,
            (gy as f32 + hash(a, b, 0x49) - 0.5) * CELL,
        );
    if !free(p, region, regions, replay) {
        return;
    }
    let Some(h) = settled(p, region, regions, replay) else {
        return;
    };
    let tread = route_distance(p, replay);
    let cold = cold_ground(p, regions);
    let turn = hash(a, b, 0x4b) * std::f32::consts::TAU;
    let kind = hash(a, b, 0x4d);
    // Stones keep off steep ground, where one would stand proud of
    // the slope on its downhill side.
    let steep = [Vec2::X, Vec2::Y, Vec2::NEG_X, Vec2::NEG_Y]
        .into_iter()
        .any(|d| (ground(p + d * 2.5) - h).abs() > 2.5 * MAX_SLOPE);
    let thin = thinning(p, region);
    if roll < patch * 1.1 * thin && tread > TREAD_CLEAR && !steep {
        if kind < 0.62 {
            // A pebble or a small stone, mostly small.
            let size = 0.3 + 1.3 * hash(a, b, 0x51).powi(2);
            let color = stone_color(region.biome, cold, hash(a, b, 0x53));
            stones.stone(Vec3::new(p.x, h, p.y), size, turn, (a, b), color, cold);
            if hash(a, b, 0x55) < 0.5 {
                // A second, smaller one beside it.
                let q = p + Vec2::from_angle(turn + 1.3) * (size + 0.6);
                if let Some(hq) = spot(q) {
                    stones.stone(
                        Vec3::new(q.x, hq, q.y),
                        size * 0.55,
                        turn + 2.0,
                        (a + 7, b),
                        color * 0.9,
                        cold,
                    );
                }
            }
        } else if kind < 0.8 {
            // Scree: a few angular stones together, one large.
            let count = 3 + (hash(a, b, 0x57) * 4.0) as i32;
            for k in 0..count {
                let angle = hash(a + k, b, 0x59) * std::f32::consts::TAU;
                let q = p + Vec2::from_angle(angle) * (0.4 + hash(a, b + k, 0x5b) * 1.8);
                let size = 0.3 + 1.6 * hash(a + k, b + k, 0x5d).powi(2);
                let color = stone_color(region.biome, cold, hash(a + k, b, 0x5f));
                let Some(hq) = spot(q) else {
                    continue;
                };
                stones.stone(
                    Vec3::new(q.x, hq, q.y),
                    size,
                    angle,
                    (a * 3 + k, b),
                    color,
                    cold,
                );
            }
        } else {
            // A crust plate: ice on the ice sheet's snow, vent crust
            // at the vents; elsewhere a flat stone would read as a
            // scrap of paper, so nothing.
            let crust = match region.biome {
                Biome::VentField => Some(VENT_CRUST),
                Biome::IceSheet if cold => Some(ICE_CRUST),
                _ => None,
            };
            if let Some(color) = crust {
                let size = 1.0 + 2.0 * hash(a, b, 0x61);
                stones.plate(&ground, &level, p, size, turn, (a, b), color);
            }
        }
    }
    // Gravel along the tread's edge: a few small stones, in runs.
    if (GRAVEL_CLEAR + 0.3..=TREAD_CLEAR).contains(&tread)
        && !steep
        && hash(a.div_euclid(3), b.div_euclid(3), 0xc1) > 0.35
        && hash(a, b, 0xc3) < 0.6
    {
        let count = 2 + (hash(a, b, 0xc5) * 3.0) as i32;
        for k in 0..count {
            let angle = hash(a + k, b, 0xc7) * std::f32::consts::TAU;
            let q = p + Vec2::from_angle(angle) * (hash(a, b + k, 0xc9) * 1.2);
            if !free(q, region, regions, replay) || route_distance(q, replay) <= GRAVEL_CLEAR {
                continue;
            }
            let Some(hq) = settled(q, region, regions, replay) else {
                continue;
            };
            let size = 0.16 + 0.3 * hash(a + k, b + k, 0xcb);
            let color = stone_color(region.biome, cold, hash(a + k, b, 0xcd));
            stones.stone(
                Vec3::new(q.x, hq, q.y),
                size,
                angle,
                (a * 7 + k, b),
                color,
                cold,
            );
        }
    }
    // Growth on the warm ground inside the zone, gathered in colonies with
    // bare ground between: a moss cushion or two with lichen tufts round
    // it, and a paler crust on the ground under them. Not on a route's
    // verge outside the region, where the ground is not this zone's to
    // color.
    let colony = hash(a.div_euclid(4), b.div_euclid(4), 0x91) * 0.6
        + hash(a.div_euclid(2), b.div_euclid(2), 0x93) * 0.4;
    // Only a warm zone grows anything, on its own apron: a cold zone's
    // neighbor may warm this ground, but only once that neighbor is known.
    let warm = matches!(
        region.biome,
        Biome::VentField | Biome::MossHollow | Biome::Camp
    );
    let grows = warm && !cold && within(p, region) && tread > TREAD_CLEAR && !steep;
    let chance = if colony > 0.5 { 0.75 } else { 0.05 } * thin;
    if grows && hash(a, b, 0x95) < chance {
        let vent = region.biome == Biome::VentField;
        if !vent && hash(a, b, 0x97) < 0.4 {
            let size = 0.5 + 0.7 * hash(a, b, 0x99);
            let tint = MOSS_LIT.lerp(LICHEN, hash(a, b, 0x9b)) * (0.8 + 0.4 * hash(a, b, 0x9d));
            stones.stone(Vec3::new(p.x, h, p.y), size, turn, (a + 31, b), tint, false);
        }
        let count = 2 + (hash(a, b, 0x9f) * 5.0) as i32;
        for k in 0..count {
            let angle = hash(a + k, b, 0xb1) * std::f32::consts::TAU;
            let q = p + Vec2::from_angle(angle) * (0.3 + hash(a, b + k, 0xb3) * 1.5);
            let Some(hq) = spot(q) else {
                continue;
            };
            if vent {
                // Nothing grows on the vent field: spalled basalt chips
                // lie where a colony would, on a sulfur stain.
                let size = 0.25 + 0.5 * hash(a + k, b + k, 0xb5);
                let color = stone_color(region.biome, false, hash(a + k, b, 0xb7));
                stones.stone(
                    Vec3::new(q.x, hq, q.y),
                    size,
                    angle,
                    (a * 5 + k, b),
                    color,
                    false,
                );
            } else {
                let size = 0.4 + 0.7 * hash(a + k, b + k, 0xb5).powi(2);
                let tip = MOSS_LIT.lerp(LICHEN_PALE, hash(a + k, b - k, 0xb7));
                stones.tuft(Vec3::new(q.x, hq, q.y), size, (a * 5 + k, b), tip);
            }
        }
        let r = 1.2 + 1.8 * hash(a, b, 0xb9);
        let pale = hash(a, b, 0xbb) < 0.55;
        let (tint, alpha) = match (vent, pale) {
            (true, true) => (SULFUR, 0.4),
            (true, false) => (VENT_CRUST * 0.5, 0.5),
            (false, true) => (LICHEN_PALE, 0.5),
            (false, false) => (MOSS_DARK, 0.55),
        };
        crust.oval(
            &ground,
            &level,
            p,
            Vec2::new(r * 1.3, r),
            turn,
            (a + 13, b),
            tint,
            alpha,
        );
    }
    // Frost lies on cold ground, and as thin rime in the hollows of the
    // warm ground; meltwater pools in the warm biomes, and on the ice sheet
    // as it thaws.
    let mark = hash(a, b, 0x63);
    if warm
        && !cold
        && !steep
        && within(p, region)
        && colony < 0.3
        && mark < 0.3
        && tread > TREAD_CLEAR * 0.6
    {
        let r = 0.7 + 1.1 * hash(a, b, 0x65);
        frost.oval(
            &ground,
            &level,
            p,
            Vec2::new(r * 1.6, r),
            turn,
            (a + 17, b),
            Vec3::new(0.86, 0.91, 0.96),
            0.2,
        );
    }
    if cold && mark < 0.12 && tread > TREAD_CLEAR * 0.6 {
        let r = 1.6 + 2.6 * hash(a, b, 0x65);
        frost.oval(
            &ground,
            &level,
            p,
            Vec2::new(r * 1.4, r),
            turn,
            (a, b),
            Vec3::new(0.86, 0.91, 0.96),
            0.45,
        );
    }
    let wet = match region.biome {
        Biome::VentField | Biome::MossHollow => 0.06,
        Biome::IceSheet => 0.04,
        _ => 0.0,
    };
    if (0.9..0.9 + wet).contains(&mark) && tread > TREAD_CLEAR {
        let r = 1.0 + 1.6 * hash(a, b, 0x67);
        // Dark standing water: the art bible's meltwater lands at
        // #137B6E once the sky's reflection is on it.
        melt.oval(
            &ground,
            &level,
            p,
            Vec2::new(r * 1.5, r),
            turn,
            (a, b),
            Vec3::new(0.004, 0.05, 0.045),
            0.7,
        );
    }
}

fn zone_print(
    index: i32,
    walker: i32,
    k: i32,
    region: &Region,
    regions: &[Region],
    replay: &ReplayRes,
    scuffs: &mut Marks,
) {
    let route = &replay.map.routes[index as usize];
    let a = Vec2::from_array(route.a);
    let b = Vec2::from_array(route.b);
    let length = a.distance(b);
    let dir = (b - a) / length;
    let side = dir.perp();
    let phase = hash(index, walker, 0x71) * std::f32::consts::TAU;
    let lane = (walker as f32 - 0.5) * 2.6;
    let stride = 3.4 + 0.5 * hash(index, walker, 0x73);
    let ground = |p: Vec2| visible_ground_height(p, std::slice::from_ref(region), replay);
    let level = |q: Vec2| settled(q, region, regions, replay).is_some();
    let along = k as f32 * stride;
    let wander = (along * 0.045 + phase).sin() * 1.4;
    let foot = if k % 2 == 0 { 0.5 } else { -0.5 };
    let jitter = hash(index * 31 + walker, k, 0x75) - 0.5;
    let p = a + dir * (along + jitter * 0.6) + side * (lane + wander + foot);
    // Prints come in runs: whole stretches took none.
    let run = hash(index * 17 + walker, k.div_euclid(6), 0x77);
    if run < 0.45
        || hash(index * 13 + walker, k, 0x79) < 0.2
        || !free(p, region, regions, replay)
        || settled(p, region, regions, replay).is_none()
    {
        return;
    }
    let color = if cold_ground(p, regions) {
        Vec3::new(0.40, 0.52, 0.64)
    } else {
        Vec3::new(0.19, 0.145, 0.09)
    };
    scuffs.oval(
        &ground,
        &level,
        p,
        Vec2::new(1.15, 0.45),
        dir.to_angle() + jitter * 0.25,
        (index * 97 + walker, k),
        color,
        0.3,
    );
}

/// A square near-surface tile as a mipmapped, repeating texture.
pub(crate) fn near_tile(png: &[u8], srgb: bool) -> Image {
    let decoded = Image::from_buffer(
        png,
        ImageType::Extension("png"),
        CompressedImageFormats::NONE,
        srgb,
        ImageSampler::Default,
        RenderAssetUsages::RENDER_WORLD,
    )
    .expect("embedded near surface tile decodes");
    super::iso_thermal_material::mipmapped_tile(&decoded, srgb)
}

/// Materials remain unchanged; mesh preparation does not touch GPU assets.
pub(crate) fn detail_materials(
    materials: &mut Assets<StandardMaterial>,
    images: &mut Assets<Image>,
) -> [Handle<StandardMaterial>; 4] {
    let albedo = images.add(near_tile(
        crate::asset_source::raw("assets/terrain/near_rock_albedo_512.png"),
        true,
    ));
    let normal = images.add(near_tile(
        crate::asset_source::raw("assets/terrain/near_rock_normal_512.png"),
        false,
    ));
    let stone = materials.add(StandardMaterial {
        base_color_texture: Some(albedo),
        normal_map_texture: Some(normal),
        perceptual_roughness: 0.86,
        ..default()
    });
    let mark = |color: Color, roughness: f32| StandardMaterial {
        base_color: color,
        perceptual_roughness: roughness,
        alpha_mode: AlphaMode::Blend,
        depth_bias: 40.0,
        ..default()
    };
    let scuff = materials.add(mark(Color::WHITE, 0.95));
    let frost = materials.add(mark(Color::WHITE, 0.6));
    let water = materials.add(StandardMaterial {
        reflectance: 0.35,
        ..mark(Color::WHITE, 0.12)
    });
    [stone, scuff, frost, water]
}

/// The zone's thaw level as the view knows it: the frame's while the zone
/// is in view (or the view has no fog), else `None`.
pub fn view_thaw<'a>(
    fog: &FogView,
    frame: Option<&'a Frame>,
    zone: u32,
) -> Option<&'a crate::replay::ZoneFrame> {
    if fog.on && fog.zones.get(&zone) != Some(&FogState::InView) {
        return None;
    }
    frame?.zones.as_ref()?.iter().find(|z| z.id == zone)
}

/// Whether a zone's layer shows in a first-person view.
pub fn layer_shows(fog: &FogView, frame: Option<&Frame>, zone: EyeZone) -> bool {
    if !regions::region_known(fog, zone.zone) {
        return false;
    }
    let seen = view_thaw(fog, frame, zone.zone);
    match zone.layer {
        Layer::Stones | Layer::Scuffs => true,
        Layer::Frost => seen.is_none_or(|z| z.thaw < FROST_UNTIL),
        Layer::Meltwater => seen.is_some_and(|z| z.thaw >= MELT_FROM && z.terrain != "flooded"),
    }
}

/// Show each zone's near-field detail in first person, as the view knows
/// the zone (`layer_shows`).
pub fn show_eye_zones(
    rig: Res<CameraRig>,
    fog: Res<FogView>,
    replay: Res<ReplayRes>,
    pb: Option<Res<Playback>>,
    mut detail: Query<(&EyeZone, &mut Visibility)>,
) {
    let ego = rig.mode.is_ego();
    let frame = pb.and_then(|pb| replay.try_frame(pb.tick));
    for (zone, mut vis) in &mut detail {
        let want = if ego && layer_shows(&fog, frame, *zone) {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
        if *vis != want {
            *vis = want;
        }
    }
}

/// The whole grid in one pass, as the detail was first built: the stepped
/// builder must give the same meshes.
#[cfg(test)]
fn original_zone_detail(region: &Region, regions: &[Region], replay: &ReplayRes) -> ZoneDetail {
    let mut stones = Stones::default();
    let mut frost = Marks::default();
    let mut melt = Marks::default();
    let mut scuffs = Marks::default();
    let cells = (reach(region, replay) / CELL).ceil() as i32;
    for gy in -cells..=cells {
        for gx in -cells..=cells {
            zone_cell(
                gx,
                gy,
                region,
                regions,
                replay,
                &mut stones,
                &mut frost,
                &mut melt,
                &mut scuffs,
            );
        }
    }
    // Boot scuffs: the prints of a walker or two along each route through
    // the zone, wandering a little about the route's line and broken where
    // the ground took no print.
    for (index, route) in replay.map.routes.iter().enumerate() {
        let length = Vec2::from_array(route.a).distance(Vec2::from_array(route.b));
        if length < 1.0 {
            continue;
        }
        for walker in 0..2 {
            let stride = 3.4 + 0.5 * hash(index as i32, walker, 0x73);
            for k in 0..(length / stride) as i32 {
                zone_print(
                    index as i32,
                    walker,
                    k,
                    region,
                    regions,
                    replay,
                    &mut scuffs,
                );
            }
        }
    }
    ZoneDetail {
        feet: std::mem::take(&mut stones.feet),
        stones: stones.finish(),
        scuffs: scuffs.finish(),
        frost: frost.finish(),
        meltwater: melt.finish(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::camera::CameraMode;
    use crate::replay::{Replay, SAMPLE_REPLAY, ZoneFrame};

    fn sample() -> ReplayRes {
        ReplayRes(Replay::from_json(SAMPLE_REPLAY).expect("sample replay"))
    }

    fn positions(mesh: &Mesh) -> Vec<Vec3> {
        let Some(bevy::mesh::VertexAttributeValues::Float32x3(points)) =
            mesh.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!("positions");
        };
        points.iter().map(|p| Vec3::from_array(*p)).collect()
    }

    #[test]
    fn incremental_zones_preserve_original_mesh_bytes_in_each_biome() {
        let mut replay = sample();
        for generated in [false, true] {
            if generated {
                for zone in &mut replay.map.zones {
                    zone.id += 100;
                }
                for node in &mut replay.map.resources {
                    node.zone_id += 100;
                }
            }
            let regions = regions::regions(&replay);
            for region in &regions {
                let old = original_zone_detail(region, &regions, &replay);
                let actual = zone_detail(region, &regions, &replay);
                assert_eq!(old.feet, actual.feet);
                let dump = |detail: ZoneDetail| {
                    [detail.stones, detail.scuffs, detail.frost, detail.meltwater]
                        .map(|m| m.map(|m| super::super::geometry::mesh_bytes(&m)))
                };
                assert_eq!(
                    dump(old),
                    dump(actual),
                    "zone {}, generated={generated}",
                    region.zone
                );
            }
        }
    }

    /// Every zone of the sample map gets stones, and they stand where the
    /// zone's ground is drawn: each foot inside the zone's region, off the
    /// treads and the station's clearance, and where the ground
    /// is drawn at one height whether the zone is known alone or with every
    /// zone round it; none taller than a few units (a third of a meter or
    /// so, under a quarter of the eye's height).
    #[test]
    fn stones_lie_on_the_zone_ground_off_the_treads_and_station() {
        let replay = sample();
        let regions = regions::regions(&replay);
        let mut zones_with_stones = 0;
        let mut total = 0;
        for region in &regions {
            let detail = zone_detail(region, &regions, &replay);
            let Some(stones) = detail.stones else {
                continue;
            };
            zones_with_stones += 1;
            // The camp's ground is mostly the station's, and the vent
            // fields are rugged (no stones on steep ground), but every zone
            // gets some.
            assert!(
                region.biome == Biome::Camp || detail.feet.len() >= 5,
                "zone {} has a sparse field: {} stones",
                region.zone,
                detail.feet.len()
            );
            total += detail.feet.len();
            for foot in &detail.feet {
                let q = foot.xz();
                assert!(
                    free(q, region, &regions, &replay),
                    "stone off its ground at {q}"
                );
                assert!(
                    !super::super::iso_geothermal_site::on_ore_ground(&replay, region.zone, q, 0.0),
                    "stone in the ore rocks at {q}"
                );
                assert!(
                    route_distance(q, &replay) > GRAVEL_CLEAR,
                    "stone on a tread at {q}"
                );
                assert!(
                    crate::ego::clear_of_station(&replay.map, q).distance(q) < 1e-3,
                    "stone in the station's clearance at {q}"
                );
                let alone = visible_ground_height(q, std::slice::from_ref(region), &replay);
                let all = visible_ground_height(q, &regions, &replay);
                assert_eq!(foot.y, alone);
                assert!(
                    (all - alone).abs() <= SEAM_TOLERANCE,
                    "stone at {q} on a seam: {alone} alone, {all} known"
                );
            }
            // No stone is larger than a few units.
            for p in positions(&stones) {
                let q = p.xz();
                assert!(
                    q.distance(region.center) < region.radius * APRON + 6.0
                        || route_distance(q, &replay) < VERGE + 6.0,
                    "zone {} piece at {q} outside its region and its verges",
                    region.zone
                );
                let ground = visible_ground_height(q, std::slice::from_ref(region), &replay);
                assert!(
                    p.y > ground - 2.0 && p.y < ground + 4.0,
                    "zone {} piece at {p} over ground {ground}",
                    region.zone
                );
            }
        }
        assert!(zones_with_stones >= regions.len() / 2);
        assert!(total > 300, "{total} stones on the sample map");
    }

    /// Two worlds that differ only in where nodes stand (nodes a view may
    /// never have seen) give the same near field: the scatter leaves no
    /// trace of a node.
    #[test]
    fn the_near_field_holds_no_trace_of_the_nodes() {
        let replay = sample();
        let mut moved = sample();
        for node in &mut moved.0.map.resources {
            node.x = node.x.map(|x| x + 7.0);
            node.y = node.y.map(|y| y - 5.0);
        }
        let regions = regions::regions(&replay);
        let dump = |replay: &ReplayRes| -> Vec<String> {
            regions
                .iter()
                .map(|region| {
                    let detail = zone_detail(region, &regions, replay);
                    format!(
                        "{:?} {:?} {:?} {:?}",
                        detail.feet,
                        detail.scuffs.map(|m| positions(&m)),
                        detail.frost.map(|m| positions(&m)),
                        detail.meltwater.map(|m| positions(&m))
                    )
                })
                .collect()
        };
        assert_eq!(dump(&replay), dump(&moved));
    }

    #[test]
    fn marks_lie_on_the_ground_and_fade_at_the_rim() {
        let replay = sample();
        let regions = regions::regions(&replay);
        let mut seen = 0;
        for region in &regions {
            let detail = zone_detail(region, &regions, &replay);
            for mesh in [detail.scuffs, detail.frost, detail.meltwater]
                .into_iter()
                .flatten()
            {
                seen += 1;
                let Some(bevy::mesh::VertexAttributeValues::Float32x4(colors)) =
                    mesh.attribute(Mesh::ATTRIBUTE_COLOR)
                else {
                    panic!("colors");
                };
                assert!(colors.iter().any(|c| c[3] == 0.0));
                assert!(colors.iter().all(|c| (0.0..=0.8).contains(&c[3])));
                for p in positions(&mesh) {
                    // On the zone's ground, and on the ground drawn once
                    // every zone round it is known (or with no fog).
                    let alone =
                        visible_ground_height(p.xz(), std::slice::from_ref(region), &replay);
                    let all = visible_ground_height(p.xz(), &regions, &replay);
                    assert!((p.y - alone - MARK_LIFT).abs() < 1e-3);
                    assert!(
                        (p.y - all - MARK_LIFT).abs() <= SEAM_TOLERANCE + 1e-3,
                        "zone {} mark at {p} off the known ground {all}",
                        region.zone
                    );
                }
            }
        }
        assert!(seen > 0);
    }

    fn fog(zone: u32, state: FogState) -> FogView {
        let mut fog = FogView {
            on: true,
            ..default()
        };
        fog.zones.insert(zone, state);
        fog
    }

    fn frame(zone: u32, thaw: f32, terrain: &str) -> Frame {
        Frame {
            zones: Some(vec![ZoneFrame {
                id: zone,
                terrain: terrain.into(),
                thaw,
                bio: 0.0,
            }]),
            ..default()
        }
    }

    /// A zone the view has never seen shows nothing; one it knows shows its
    /// public stones and scuffs. Frost and meltwater follow the thaw only
    /// while the zone is in view: a remembered zone shows no meltwater (its
    /// current thaw is not the view's to know) and keeps its frost.
    #[test]
    fn each_layer_shows_only_as_the_view_knows_the_zone() {
        let at = |layer| EyeZone { zone: 4, layer };
        let thawed = frame(4, 0.8, "thawed");
        let frozen = frame(4, 0.1, "frozen");
        let flooded = frame(4, 0.9, "flooded");
        let never = fog(4, FogState::Never);
        for layer in [Layer::Stones, Layer::Scuffs, Layer::Frost, Layer::Meltwater] {
            assert!(!layer_shows(&never, Some(&thawed), at(layer)));
        }
        let seen = fog(4, FogState::InView);
        assert!(layer_shows(&seen, Some(&thawed), at(Layer::Stones)));
        assert!(layer_shows(&seen, Some(&thawed), at(Layer::Scuffs)));
        assert!(!layer_shows(&seen, Some(&thawed), at(Layer::Frost)));
        assert!(layer_shows(&seen, Some(&thawed), at(Layer::Meltwater)));
        assert!(layer_shows(&seen, Some(&frozen), at(Layer::Frost)));
        assert!(!layer_shows(&seen, Some(&frozen), at(Layer::Meltwater)));
        assert!(!layer_shows(&seen, Some(&flooded), at(Layer::Meltwater)));
        let remembered = fog(4, FogState::Remembered);
        assert!(layer_shows(&remembered, Some(&thawed), at(Layer::Stones)));
        assert!(layer_shows(&remembered, Some(&thawed), at(Layer::Frost)));
        assert!(!layer_shows(
            &remembered,
            Some(&thawed),
            at(Layer::Meltwater)
        ));
        // No fog: the frame's thaw.
        let open = FogView::default();
        assert!(layer_shows(&open, Some(&thawed), at(Layer::Meltwater)));
        assert!(!layer_shows(&open, Some(&thawed), at(Layer::Frost)));
    }

    #[test]
    fn the_zone_detail_shows_only_in_first_person() {
        for (mode, want) in [
            (CameraMode::Ego, Visibility::Inherited),
            (CameraMode::Follow, Visibility::Hidden),
            (CameraMode::Full, Visibility::Hidden),
        ] {
            let mut app = App::new();
            let mut rig = CameraRig::default();
            rig.mode = mode;
            app.insert_resource(rig)
                .insert_resource(FogView::default())
                .insert_resource(sample())
                .add_systems(Update, show_eye_zones);
            let detail = app
                .world_mut()
                .spawn((
                    EyeZone {
                        zone: 1,
                        layer: Layer::Stones,
                    },
                    Visibility::Hidden,
                ))
                .id();
            app.update();
            assert_eq!(
                *app.world().get::<Visibility>(detail).unwrap(),
                want,
                "{mode:?}"
            );
        }
    }

    #[test]
    fn the_near_surface_tiles_decode_with_mips() {
        for (path, srgb) in [
            ("assets/terrain/near_rock_albedo_512.png", true),
            ("assets/terrain/near_rock_normal_512.png", false),
        ] {
            let image = near_tile(crate::asset_source::raw(path), srgb);
            assert_eq!(image.width(), 512);
            assert_eq!(image.texture_descriptor.mip_level_count, 10);
        }
    }
}
