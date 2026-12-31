//! An optional station's occupied surfaces, taken from the scene we draw.
//! No coordinates are supplied by a second footprint registry. Scene labels
//! identify modules and four work bays; current meshes determine their shape.

use std::any::Any;
use std::collections::{BTreeMap, HashMap, HashSet};
use std::sync::{Arc, Mutex};

use bevy::asset::AssetId;
use bevy::prelude::*;
use bevy::world_serialization::{WorldAsset, WorldAssetRoot, WorldInstanceReady};
use serde::Deserialize;

use crate::fx::station::StationAnchors;
use crate::overlay_fog::FogView;
use crate::replay::{DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Appearance {
    pub scene: String,
    pub scale: f32,
    #[serde(default)]
    pub foundation: bool,
}

impl Appearance {
    pub(super) fn validate(&self) -> Result<(), String> {
        if !self.scene.ends_with(".glb#Scene0")
            || self.scene.starts_with('/')
            || self.scene.contains([':', '\\', '%', '?'])
            || self.scene.contains("..")
            || self.scene.trim_end_matches("#Scene0").contains('#')
            || self.scene.chars().any(char::is_control)
        {
            return Err(
                "station layout requires a literal relative GLB path ending in #Scene0".into(),
            );
        }
        if !self.scale.is_finite() || !(0.001..=100.0).contains(&self.scale) {
            return Err("station layout scale must be between 0.001 and 100".into());
        }
        Ok(())
    }
}

#[derive(Clone, Debug)]
struct Surface {
    owner: Entity,
    vertices: [Vec3; 3],
}

#[derive(Clone, Copy, Debug)]
pub(crate) struct Bay {
    /// Point on an actual visible mesh, rather than the empty anchor itself.
    pub(crate) contact: Vec3,
    pub(crate) outward: Vec2,
    pub(crate) approach: Vec2,
    pub(crate) owner: Entity,
    /// Center of the measured upper task assembly, separate from its contact.
    pub(crate) task_focus: Vec3,
}

/// Bounds are measured from all current module triangles. They grade ground
/// near buildings; camera and body clearance use their projected triangles.
#[derive(Clone, Debug, PartialEq)]
pub(crate) struct Footprint {
    pub(crate) lo: Vec2,
    pub(crate) hi: Vec2,
}

#[derive(Clone, Debug)]
pub(crate) struct Layout {
    pub(crate) zone: u32,
    pub(crate) root: Entity,
    center: Vec2,
    pub(crate) bays: [Bay; 4],
    /// Actual raised assembly vertices; bounds would invent near-floor
    /// corners when a cantilever panel projects forward from a taller body.
    pub(crate) task_vertices: [Arc<[Vec3]>; 4],
    pub(crate) footprints: Arc<[Footprint]>,
    pub(crate) foundation: Option<Arc<super::station_foundation::Foundation>>,
    surfaces: Arc<[Surface]>,
    pads: Arc<[Surface]>,
    cells: HashMap<(i32, i32), Vec<usize>>,
    route_surfaces: Arc<[Surface]>,
    /// Which of them stand taller than a step.
    route_tall: Arc<[bool]>,
    route_cells: HashMap<(i32, i32), Vec<usize>>,
    pub(crate) draw_meshes: Arc<[(Entity, AssetId<Mesh>)]>,
    anchor_entities: [Entity; 4],
    approach_entities: [Option<Entity>; 4],
    navigation: Arc<[Arc<[Vec2]>]>,
    paths: Arc<Mutex<PathCache>>,
    approach_radius: f32,
    /// How far a walking body keeps from what stands taller than a step.
    berth: f32,
    #[cfg(test)]
    held_paths: Arc<std::sync::atomic::AtomicUsize>,
}

type ClearPath = Arc<[Vec2]>;
type PathCache = HashMap<[u32; 5], Option<ClearPath>>;

const CELL: f32 = 16.0;
/// How far a walking body keeps from a deck's edge.
pub(crate) const DECK: f32 = 2.0;
/// How far a running suit with a full pack reaches from its middle. A layout
/// whose work bays are tighter than this gives what they have.
const BERTH: f32 = 6.0;

fn cell(p: Vec2) -> (i32, i32) {
    ((p.x / CELL).floor() as i32, (p.y / CELL).floor() as i32)
}

fn segment(p: Vec2, a: Vec2, b: Vec2) -> Vec2 {
    let delta = b - a;
    a + delta * ((p - a).dot(delta) / delta.length_squared().max(1e-12)).clamp(0.0, 1.0)
}

fn projected_closest(p: Vec2, [a, b, c]: [Vec3; 3]) -> Vec2 {
    let [a, b, c] = [a.xz(), b.xz(), c.xz()];
    let cross = |a: Vec2, b: Vec2| a.x * b.y - a.y * b.x;
    let sides = [
        cross(b - a, p - a),
        cross(c - b, p - b),
        cross(a - c, p - c),
    ];
    if cross(b - a, c - a).abs() > 1e-8
        && (sides.iter().all(|s| *s >= 0.0) || sides.iter().all(|s| *s <= 0.0))
    {
        return p;
    }
    [segment(p, a, b), segment(p, b, c), segment(p, c, a)]
        .into_iter()
        .min_by(|a, b| a.distance_squared(p).total_cmp(&b.distance_squared(p)))
        .unwrap()
}

fn segment_distance(a: Vec2, b: Vec2, c: Vec2, d: Vec2) -> f32 {
    let ab = b - a;
    let cd = d - c;
    let cross = ab.perp_dot(cd);
    if cross.abs() > 1e-8 {
        let u = (c - a).perp_dot(cd) / cross;
        let v = (c - a).perp_dot(ab) / cross;
        if (0.0..=1.0).contains(&u) && (0.0..=1.0).contains(&v) {
            return 0.0;
        }
    }
    [
        a.distance(segment(a, c, d)),
        b.distance(segment(b, c, d)),
        c.distance(segment(c, a, b)),
        d.distance(segment(d, a, b)),
    ]
    .into_iter()
    .fold(f32::MAX, f32::min)
}

fn segment_surface_distance(a: Vec2, b: Vec2, surface: &Surface) -> f32 {
    let [c, d, e] = surface.vertices.map(Vec3::xz);
    a.distance(projected_closest(a, surface.vertices))
        .min(b.distance(projected_closest(b, surface.vertices)))
        .min(segment_distance(a, b, c, d))
        .min(segment_distance(a, b, d, e))
        .min(segment_distance(a, b, e, c))
}

pub(super) fn convex_outline(mut points: Vec<Vec2>) -> Vec<Vec2> {
    points.sort_by(|a, b| a.x.total_cmp(&b.x).then(a.y.total_cmp(&b.y)));
    points.dedup();
    let mut lower: Vec<Vec2> = Vec::new();
    let mut upper: Vec<Vec2> = Vec::new();
    for point in &points {
        while lower.len() >= 2
            && (lower[lower.len() - 1] - lower[lower.len() - 2])
                .perp_dot(*point - lower[lower.len() - 1])
                <= 0.0
        {
            lower.pop();
        }
        lower.push(*point);
    }
    for point in points.iter().rev() {
        while upper.len() >= 2
            && (upper[upper.len() - 1] - upper[upper.len() - 2])
                .perp_dot(*point - upper[upper.len() - 1])
                <= 0.0
        {
            upper.pop();
        }
        upper.push(*point);
    }
    lower.pop();
    upper.pop();
    lower.extend(upper);
    lower
}

impl Layout {
    pub(crate) fn matches_map(&self, map: &MapData) -> bool {
        map.zones.iter().any(|z| {
            z.is_outpost && z.id == self.zone && Vec2::new(z.x, z.y).distance(self.center) < 0.01
        })
    }
    pub(crate) fn joint_work_stance(&self) -> bool {
        self.approach_entities.iter().all(Option::is_some)
    }
    /// An unconnectable observed path holds its last certified point. Every
    /// owned bay is checked against the same loaded triangles before this
    /// immutable layout can be published, so an absent/occupied start has
    /// a safe owned fallback without choosing another side of a building.
    pub(crate) fn certified_hold(&self, owner: usize, last: Option<Vec2>) -> Vec2 {
        #[cfg(test)]
        self.held_paths
            .fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        last.filter(|p| p.is_finite() && self.route_clear_at(*p, 2.0))
            .unwrap_or(self.bays[owner % 4].approach)
    }

    #[cfg(test)]
    pub(crate) fn held_path_count(&self) -> usize {
        self.held_paths.load(std::sync::atomic::Ordering::Relaxed)
    }
    /// Follow a fixed safe path between the owned bay and a public camp
    /// route. Nearest-side projection of an interior raw point can switch
    /// between opposite sides of a building. Observed route progress avoids
    /// that ambiguity; all routes meet this owner's bay at zero progress.
    pub(crate) fn approach(
        &self,
        map: &crate::replay::MapData,
        owner: usize,
        point: Vec2,
    ) -> Option<Vec2> {
        let delta = point - self.center;
        let radius = self.approach_radius;
        if delta.length() >= radius {
            return Some(self.clear_body(point));
        }
        let bay = self.bays[owner % 4].approach;
        if delta.length_squared() < 1e-8 {
            return Some(bay);
        }
        let end = map
            .routes
            .iter()
            .filter_map(|route| {
                let a = Vec2::from_array(route.a);
                let b = Vec2::from_array(route.b);
                let other = if a.distance(self.center) < 0.01 {
                    b
                } else if b.distance(self.center) < 0.01 {
                    a
                } else {
                    return None;
                };
                (other.distance(self.center) >= radius).then_some(other)
            })
            .min_by(|a, b| {
                point
                    .distance_squared(segment(point, self.center, *a))
                    .total_cmp(&point.distance_squared(segment(point, self.center, *b)))
                    .then(a.x.total_cmp(&b.x))
                    .then(a.y.total_cmp(&b.y))
            })?;
        let direction = (end - self.center).normalize();
        let along = delta.dot(direction).clamp(0.0, radius);
        let outer = self.center + direction * radius;
        let path = self.clear_path(bay, outer, DECK)?;
        let length: f32 = path.windows(2).map(|p| p[0].distance(p[1])).sum();
        let target = length * along / radius;
        let lateral = delta - direction * delta.dot(direction);
        let carry = lateral * (along / radius);
        let mut walked = 0.0;
        for edge in path.windows(2) {
            let distance = edge[0].distance(edge[1]);
            if walked + distance >= target && distance > 0.0 {
                return Some(self.carry_on_route(
                    edge[0].lerp(edge[1], ((target - walked) / distance).clamp(0.0, 1.0)),
                    carry,
                    DECK,
                ));
            }
            walked += distance;
        }
        Some(self.carry_on_route(outer, carry, DECK))
    }
    /// Carry the observed lateral offset only along a certified segment.
    /// Choosing the nearest exterior side could jump across a deck when
    /// the carried point enters it. Stop at the first obstruction instead.
    fn carry_on_route(&self, base: Vec2, carry: Vec2, clearance: f32) -> Vec2 {
        if self.segment_clear(base, base + carry, clearance) {
            return base + carry;
        }
        let (mut lo, mut hi) = (0.0, 1.0);
        for _ in 0..16 {
            let mid = (lo + hi) * 0.5;
            if self.segment_clear(base, base + carry * mid, clearance) {
                lo = mid;
            } else {
                hi = mid;
            }
        }
        base + carry * lo
    }

    /// Exact projected-triangle distance along the whole segment. Endpoints
    /// alone cannot validate a path through a wall or around a corner.
    pub(crate) fn segment_clear(&self, a: Vec2, b: Vec2, clearance: f32) -> bool {
        self.segment_clear_by(a, b, clearance, self.berth)
    }

    /// The same, keeping `berth` from what stands taller than a step.
    fn segment_clear_by(&self, a: Vec2, b: Vec2, clearance: f32, berth: f32) -> bool {
        let berth = berth.max(clearance);
        if !a.is_finite() || !b.is_finite() || !clearance.is_finite() || clearance < 0.0 {
            return false;
        }
        let (lx, ly) = cell(a.min(b) - Vec2::splat(berth));
        let (hx, hy) = cell(a.max(b) + Vec2::splat(berth));
        // Observed camp approaches occupy only a few cells. A malformed
        // endpoint must not turn this bounded local query into a huge scan.
        if i64::from(hx) - i64::from(lx) > 256 || i64::from(hy) - i64::from(ly) > 256 {
            return false;
        }
        let mut seen = HashSet::new();
        (lx..=hx).all(|x| {
            (ly..=hy).all(|y| {
                self.route_cells
                    .get(&(x, y))
                    .into_iter()
                    .flatten()
                    .all(|i| {
                        let keep = if self.route_tall[*i] {
                            berth
                        } else {
                            clearance
                        };
                        !seen.insert(*i)
                            || segment_surface_distance(a, b, &self.route_surfaces[*i])
                                >= keep - 1e-3
                    })
            })
        })
    }

    /// A bounded safe detour between two historical actual placements.
    /// Module outlines only propose candidates; every edge is checked
    /// against occupied loaded triangles. Vertex order, not runtime IDs,
    /// resolves equal distances. The cache belongs to this immutable loaded
    /// geometry and contains no previous rendered-frame state.
    pub(crate) fn clear_path(&self, a: Vec2, b: Vec2, clearance: f32) -> Option<Arc<[Vec2]>> {
        if !a.is_finite() || !b.is_finite() || !clearance.is_finite() || clearance < 0.0 {
            return None;
        }
        let key = [
            a.x.to_bits(),
            a.y.to_bits(),
            b.x.to_bits(),
            b.y.to_bits(),
            clearance.to_bits(),
        ];
        if let Some(path) = self
            .paths
            .lock()
            .unwrap_or_else(|e| e.into_inner())
            .get(&key)
        {
            return path.clone();
        }
        // Where an end is already nearer than the berth, or no way is that
        // wide, the narrower one still beats standing still.
        let path = self
            .find_clear_path(a, b, clearance, self.berth)
            .or_else(|| self.find_clear_path(a, b, clearance, clearance));
        let mut paths = self.paths.lock().unwrap_or_else(|e| e.into_inner());
        if paths.len() >= 4096 {
            paths.clear();
        }
        paths.insert(key, path.clone());
        path
    }

    fn find_clear_path(&self, a: Vec2, b: Vec2, clearance: f32, berth: f32) -> Option<Arc<[Vec2]>> {
        let clear = |from, to| self.segment_clear_by(from, to, clearance, berth);
        if clear(a, b) {
            return Some(Arc::from([a, b]));
        }
        if !clear(a, a) || !clear(b, b) {
            return None;
        }
        let mut points = vec![a, b];
        for hull in self.navigation.iter() {
            for i in 0..hull.len() {
                let prev = hull[(i + hull.len() - 1) % hull.len()];
                let next = hull[(i + 1) % hull.len()];
                let here = hull[i];
                let outward = |edge: Vec2| Vec2::new(edge.y, -edge.x).normalize_or_zero();
                let n1 = outward(here - prev);
                let n2 = outward(next - here);
                let bisector = (n1 + n2).normalize_or_zero();
                let den = bisector.dot(n1);
                if den > 1e-3 {
                    let corner = here + bisector * ((berth + 0.02) / den);
                    if corner.is_finite() && clear(corner, corner) {
                        points.push(corner);
                    }
                }
            }
        }
        // Near a projected vertex, clearance rounds the obstacle's
        // corner. Polygon miters alone cannot connect two close tangent
        // endpoints there. Add a circumscribed local ring: every chord
        // stays outside the requested radius before exact triangle checks.
        // Coordinates and angular order resolve ties, never runtime IDs.
        if a.distance(b) <= berth * 2.0 + 4.0 {
            let margin = berth + 0.05;
            let (lx, ly) = cell(a.min(b) - Vec2::splat(margin));
            let (hx, hy) = cell(a.max(b) + Vec2::splat(margin));
            let mut vertices: Vec<_> = (lx..=hx)
                .flat_map(|x| (ly..=hy).filter_map(move |y| self.route_cells.get(&(x, y))))
                .flatten()
                .map(|i| &self.route_surfaces[*i])
                .filter(|s| segment_surface_distance(a, b, s) < berth)
                .flat_map(|s| s.vertices.map(Vec3::xz))
                .filter(|v| v.distance(segment(*v, a, b)) <= margin)
                .collect();
            vertices.sort_by(|x, y| x.x.total_cmp(&y.x).then(x.y.total_cmp(&y.y)));
            vertices.dedup();
            vertices.sort_by(|x, y| {
                x.distance_squared(segment(*x, a, b))
                    .total_cmp(&y.distance_squared(segment(*y, a, b)))
                    .then(x.x.total_cmp(&y.x))
                    .then(x.y.total_cmp(&y.y))
            });
            // Only local, obstructing vertices propose candidates. A dense
            // scene keeps the existing graph rather than discarding a
            // certified long path because local augmentation is full.
            let radius = (berth + 0.02) / (std::f32::consts::PI / 16.0).cos();
            'vertices: for vertex in vertices.into_iter().take(16) {
                for spoke in 0..16 {
                    if points.len() >= 258 {
                        break 'vertices;
                    }
                    let candidate = vertex
                        + Vec2::from_angle(spoke as f32 * std::f32::consts::TAU / 16.0) * radius;
                    if clear(candidate, candidate) {
                        points.push(candidate);
                    }
                }
            }
        }
        Self::visibility_path(&points, clear)
    }

    /// Shortest route between the first two points, with the remaining
    /// points as optional waypoints. Both kits check entire edges against
    /// their own geometry and break equal-distance ties by vertex order.
    pub(crate) fn visibility_path(
        points: &[Vec2],
        clear: impl Fn(Vec2, Vec2) -> bool,
    ) -> Option<Arc<[Vec2]>> {
        if !(2..=258).contains(&points.len()) {
            return None;
        }
        let mut distances = vec![f32::INFINITY; points.len()];
        let mut previous = vec![None; points.len()];
        let mut done = vec![false; points.len()];
        distances[0] = 0.0;
        for _ in 0..points.len() {
            let at = (0..points.len())
                .filter(|i| !done[*i])
                .min_by(|a, b| distances[*a].total_cmp(&distances[*b]).then(a.cmp(b)))?;
            if !distances[at].is_finite() {
                return None;
            }
            if at == 1 {
                let mut path = vec![points[1]];
                let mut cursor = 1;
                while cursor != 0 {
                    cursor = previous[cursor]?;
                    path.push(points[cursor]);
                }
                path.reverse();
                return Some(path.into());
            }
            done[at] = true;
            for next in 0..points.len() {
                if done[next] {
                    continue;
                }
                let distance = distances[at] + points[at].distance(points[next]);
                if distance < distances[next] && clear(points[at], points[next]) {
                    distances[next] = distance;
                    previous[next] = Some(at);
                }
            }
        }
        None
    }
    /// Feet and eyes sample the actual low, upward-facing pad triangles.
    /// The terrain remains the ground wherever the scene supplies no pad.
    pub(crate) fn standing_height(&self, at: Vec2, ground: f32) -> f32 {
        self.pad_heights(at).map(|(_, h)| h).fold(ground, f32::max)
    }

    fn pad_heights(&self, at: Vec2) -> impl Iterator<Item = (&Surface, f32)> {
        self.pads.iter().filter_map(move |surface| {
            let [a, b, c] = surface.vertices;
            let area = (b.xz() - a.xz()).perp_dot(c.xz() - a.xz());
            if area.abs() < 1e-6 {
                return None;
            }
            let wb = (at - a.xz()).perp_dot(c.xz() - a.xz()) / area;
            let wc = (b.xz() - a.xz()).perp_dot(at - a.xz()) / area;
            let wa = 1.0 - wb - wc;
            (wa.min(wb).min(wc) >= -1e-4).then_some((surface, a.y * wa + b.y * wb + c.y * wc))
        })
    }

    #[cfg(test)]
    pub(crate) fn support_triangles(&self, at: Vec2) -> Vec<(Entity, [Vec3; 3], f32)> {
        self.pad_heights(at)
            .map(|(s, height)| (s.owner, s.vertices, height))
            .collect()
    }
    fn candidates(&self, p: Vec2, clearance: f32) -> impl Iterator<Item = &Surface> {
        let (lo_x, lo_y) = cell(p - Vec2::splat(clearance));
        let (hi_x, hi_y) = cell(p + Vec2::splat(clearance));
        let multiple = lo_x != hi_x || lo_y != hi_y;
        let mut seen = HashSet::new();
        (lo_x..=hi_x)
            .flat_map(move |x| {
                (lo_y..=hi_y).flat_map(move |y| self.cells.get(&(x, y)).into_iter().flatten())
            })
            .filter(move |i| !multiple || seen.insert(**i))
            .map(|i| &self.surfaces[*i])
    }

    pub(crate) fn clear_at(&self, at: Vec2, clearance: f32) -> bool {
        self.candidates(at, clearance)
            .all(|s| projected_closest(at, s.vertices).distance(at) >= clearance - 1e-3)
    }

    /// Resolve against actual projected tall surfaces, including rotated
    /// module parts. A finite radial fallback handles an interior roof point.
    pub(crate) fn clear(&self, at: Vec2, clearance: f32) -> Vec2 {
        if self.clear_at(at, clearance) {
            return at;
        }
        let mut best = None;
        for s in self.candidates(at, clearance) {
            let nearest = projected_closest(at, s.vertices);
            let dir = (at - nearest).try_normalize();
            let [a, b, c] = s.vertices.map(Vec3::xz);
            for candidate in dir
                .into_iter()
                .map(|dir| nearest + dir * clearance)
                .chain([a, b, c].map(|v| v + (v - at).normalize_or_zero() * clearance))
            {
                if self.clear_at(candidate, clearance)
                    && best.is_none_or(|old: Vec2| {
                        candidate.distance_squared(at) < old.distance_squared(at)
                    })
                {
                    best = Some(candidate);
                }
            }
        }
        if let Some(best) = best {
            return best;
        }
        for step in 1..=160 {
            for spoke in 0..32 {
                let q = at
                    + Vec2::from_angle(spoke as f32 * std::f32::consts::TAU / 32.0)
                        * step as f32
                        * 2.0;
                if self.clear_at(q, clearance) {
                    return q;
                }
            }
        }
        at
    }

    /// `clear` for a body: as far as it reaches when it walks.
    pub(crate) fn clear_body(&self, at: Vec2) -> Vec2 {
        self.clear(at, self.berth)
    }

    /// How far the nearest thing taller than a step is from `at`.
    pub(crate) fn room(&self, at: Vec2) -> f32 {
        self.surfaces
            .iter()
            .map(|s| projected_closest(at, s.vertices).distance(at))
            .fold(f32::MAX, f32::min)
    }

    /// Every way the crew walks between its bays and the roads.
    pub(crate) fn walks(&self, map: &MapData) -> Vec<Arc<[Vec2]>> {
        let ends = map.routes.iter().filter_map(|route| {
            let (a, b) = (Vec2::from_array(route.a), Vec2::from_array(route.b));
            let other = if a.distance(self.center) < 0.01 {
                b
            } else if b.distance(self.center) < 0.01 {
                a
            } else {
                return None;
            };
            let way = (other - self.center).normalize_or_zero();
            (other.distance(self.center) >= self.approach_radius)
                .then_some(self.center + way * self.approach_radius)
        });
        ends.flat_map(|end| self.bays.iter().map(move |bay| (bay.approach, end)))
            .filter_map(|(bay, end)| self.clear_path(bay, end, DECK))
            .collect()
    }

    fn route_clear_at(&self, at: Vec2, clearance: f32) -> bool {
        self.segment_clear(at, at, clearance)
    }

    /// The owned bay's outward working stance, reached without crossing
    /// another loaded module. The eye checks the same occupied triangles
    /// as its normal clearance, rather than the bundled station's boxes.
    pub(crate) fn work_stand(
        &self,
        owner: usize,
        at: Vec2,
        reach: f32,
        limit: f32,
    ) -> Option<Vec2> {
        let bay = self.bays[owner % 4];
        let spot = bay.contact.xz() + bay.outward * reach;
        let distance = spot.distance(at);
        if distance > limit {
            return None;
        }
        let count = (distance / 0.25).ceil().max(1.0) as usize;
        (0..=count)
            .all(|i| self.clear_at(at.lerp(spot, i as f32 / count as f32), 4.0))
            .then_some(spot)
    }

    pub(crate) fn owns(&self, entity: Entity) -> bool {
        entity == self.root || self.draw_meshes.iter().any(|(owner, _)| *owner == entity)
    }
}

#[derive(Clone, Default)]
struct Snapshot {
    layout: Option<Arc<Layout>>,
    revision: u64,
}

#[derive(Default)]
struct InstalledLayout(Mutex<Snapshot>);

impl DerivedTable for InstalledLayout {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, _: &Frame) {}
    fn truncate_from(&mut self, _: u64) {}
    fn clear(&mut self) {
        let state = self.0.get_mut().unwrap_or_else(|e| e.into_inner());
        *state = Snapshot {
            revision: state.revision.wrapping_add(1),
            ..default()
        };
    }
    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(Self(Mutex::new(
            self.0.lock().unwrap_or_else(|e| e.into_inner()).clone(),
        )))
    }
    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(crate) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<InstalledLayout>();
}

pub(crate) fn inputs(replay: &Replay) -> Option<Arc<Layout>> {
    let layout = replay
        .table::<InstalledLayout>()?
        .0
        .lock()
        .unwrap_or_else(|e| e.into_inner())
        .layout
        .clone()?;
    replay
        .map
        .zones
        .iter()
        .any(|z| {
            z.is_outpost
                && z.id == layout.zone
                && Vec2::new(z.x, z.y).distance(layout.center) < 0.01
        })
        .then_some(layout)
}

/// Optional known camps settle only after the actual loaded draw owners and
/// four contacts have been validated. Hidden camps require no private scene.
pub(crate) fn drawable(
    required: bool,
    replay: &Replay,
    fog: &FogView,
    meshes: &Assets<Mesh>,
    parts: &Query<&Mesh3d>,
    anchors: &Query<&GlobalTransform>,
) -> bool {
    if !required
        || !replay
            .map
            .zones
            .iter()
            .any(|z| z.is_outpost && super::regions::region_known(fog, z.id))
    {
        return true;
    }
    inputs(replay).is_some_and(|layout| {
        let supported = layout.foundation.as_ref().is_none_or(|foundation| {
            super::installed_terrain::inputs(replay)
                .and_then(|s| s.foundation)
                .is_some_and(|s| s.foundation == *foundation)
        });
        supported
            && !layout.draw_meshes.is_empty()
            && layout.draw_meshes.iter().all(|(owner, id)| {
                parts.get(*owner).is_ok_and(|mesh| mesh.0.id() == *id)
                    && meshes
                        .get(*id)
                        .is_some_and(|mesh| mesh.count_vertices() > 0)
            })
            && layout
                .anchor_entities
                .iter()
                .all(|entity| anchors.get(*entity).is_ok())
            && layout
                .approach_entities
                .iter()
                .flatten()
                .all(|entity| anchors.get(*entity).is_ok())
    })
}

pub(crate) fn revision(replay: &Replay) -> u64 {
    replay.table::<InstalledLayout>().map_or(0, |t| {
        t.0.lock().unwrap_or_else(|e| e.into_inner()).revision
    })
}

pub(crate) fn carry_into_prefix(source: &Replay, prefix: &mut Replay) {
    let Some(table) = source.table::<InstalledLayout>() else {
        return;
    };
    let state = table.0.lock().unwrap_or_else(|e| e.into_inner()).clone();
    prefix.register::<InstalledLayout>();
    *prefix
        .table::<InstalledLayout>()
        .unwrap()
        .0
        .lock()
        .unwrap_or_else(|e| e.into_inner()) = state;
}

/// Bounded geometry workers receive the same actual loaded snapshot as their
/// input key. They neither load another scene nor consult a later live replay.
pub(super) fn builder_inputs(layout: Option<Arc<Layout>>, replay: &mut Replay) {
    if let Some(layout) = layout {
        replay.register::<InstalledLayout>();
        replay
            .table::<InstalledLayout>()
            .unwrap()
            .0
            .lock()
            .unwrap_or_else(|e| e.into_inner())
            .layout = Some(layout);
    }
}

fn publish(replay: &Replay, layout: Option<Arc<Layout>>) {
    let Some(table) = replay.table::<InstalledLayout>() else {
        return;
    };
    let mut state = table.0.lock().unwrap_or_else(|e| e.into_inner());
    if match (&state.layout, &layout) {
        (None, None) => true,
        (Some(a), Some(b)) => Arc::ptr_eq(a, b),
        _ => false,
    } {
        return;
    }
    state.revision = state.revision.wrapping_add(1);
    state.layout = layout;
    if let Some(layout) = &state.layout {
        info!(
            "Loaded optional station {:?}: {} measured modules, {} occupied triangles",
            layout.root,
            layout.footprints.len(),
            layout.surfaces.len()
        );
        for (slot, bay) in layout.bays.iter().enumerate() {
            info!(
                "Station work bay {slot}: mesh {:?}, contact {:?}, outward {:?}, approach {:?}",
                bay.owner, bay.contact, bay.outward, bay.approach
            );
        }
    }
    replay.memo.clear();
}

pub(crate) fn clear(replay: Res<ReplayRes>) {
    publish(&replay, None);
}

#[derive(Component, Default)]
pub(crate) struct LayoutRoot {
    stamp: Vec<(Entity, AssetId<Mesh>, [u32; 12], String)>,
    anchor_stamp: [[u32; 3]; 4],
    approach_stamp: [Option<[u32; 3]>; 4],
    layout: Option<Arc<Layout>>,
    warned: bool,
}

#[derive(Component)]
pub(crate) struct Loaded(AssetId<WorldAsset>);

pub(super) fn loaded(
    event: On<WorldInstanceReady>,
    mut commands: Commands,
    roots: Query<&WorldAssetRoot, With<LayoutRoot>>,
) {
    if let Ok(scene) = roots.get(event.entity) {
        commands.entity(event.entity).insert(Loaded(scene.0.id()));
    }
}

fn module(name: &str) -> Option<&str> {
    [
        "habitat",
        "west_hut",
        "east_hut",
        "utilities",
        "storage",
        "communications",
        "service_bay_0",
        "service_bay_1",
        "service_bay_2",
        "service_bay_3",
    ]
    .into_iter()
    .find(|prefix| name.starts_with(&format!("{prefix}_")))
}

/// Actual anchor-to-surface attachment. Reject absent/remote/inward targets.
fn triangle_closest(p: Vec3, [a, b, c]: [Vec3; 3]) -> Vec3 {
    let ab = b - a;
    let ac = c - a;
    let ap = p - a;
    let d1 = ab.dot(ap);
    let d2 = ac.dot(ap);
    if d1 <= 0.0 && d2 <= 0.0 {
        return a;
    }
    let bp = p - b;
    let d3 = ab.dot(bp);
    let d4 = ac.dot(bp);
    if d3 >= 0.0 && d4 <= d3 {
        return b;
    }
    let vc = d1 * d4 - d3 * d2;
    if vc <= 0.0 && d1 >= 0.0 && d3 <= 0.0 {
        return a + ab * (d1 / (d1 - d3));
    }
    let cp = p - c;
    let d5 = ab.dot(cp);
    let d6 = ac.dot(cp);
    if d6 >= 0.0 && d5 <= d6 {
        return c;
    }
    let vb = d5 * d2 - d1 * d6;
    if vb <= 0.0 && d2 >= 0.0 && d6 <= 0.0 {
        return a + ac * (d2 / (d2 - d6));
    }
    let va = d3 * d6 - d5 * d4;
    if va <= 0.0 && d4 - d3 >= 0.0 && d5 - d6 >= 0.0 {
        return b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)));
    }
    let sum = va + vb + vc;
    if sum.abs() < 1e-12 {
        return a;
    }
    a + ab * (vb / sum) + ac * (vc / sum)
}

fn bay(anchor: Vec3, surfaces: &[Surface]) -> Option<Bay> {
    surfaces
        .iter()
        .filter_map(|surface| {
            let [a, b, c] = surface.vertices;
            let normal = (b - a).cross(c - a).try_normalize()?;
            if normal.y.abs() > 0.4 {
                return None;
            }
            let closest = triangle_closest(anchor, surface.vertices);
            let gap = closest.distance(anchor);
            (gap < 2.0 && normal.z < -0.5).then_some((
                gap,
                surface.owner,
                closest,
                normal.xz().normalize(),
            ))
        })
        .min_by(|a, b| a.0.total_cmp(&b.0))
        .map(|(_, owner, contact, outward)| {
            let (lo, hi) = surfaces
                .iter()
                .flat_map(|s| s.vertices)
                .filter(|v| v.y >= contact.y)
                .fold((contact, contact), |(lo, hi), v| (lo.min(v), hi.max(v)));
            Bay {
                contact,
                outward,
                approach: contact.xz() + outward * 12.0,
                owner,
                task_focus: (lo + hi) * 0.5,
            }
        })
}

fn derive(
    zone: u32,
    root: Entity,
    center: Vec2,
    parts: &[(String, Surface)],
    anchors: [Vec3; 4],
    approaches: [Option<(Entity, Vec3)>; 4],
    floor: f32,
) -> Option<Layout> {
    let mut bounds: BTreeMap<String, Footprint> = BTreeMap::new();
    let mut surfaces = Vec::new();
    let mut pads = Vec::new();
    let mut route_surfaces = Vec::new();
    let mut route_tall = Vec::new();
    let mut navigation: BTreeMap<String, Vec<Vec2>> = BTreeMap::new();
    let mut bays = [None; 4];
    let mut task_vertices: [Arc<[Vec3]>; 4] = std::array::from_fn(|_| Arc::from([]));
    for slot in 0..4 {
        let name = format!("service_bay_{slot}");
        let work: Vec<_> = parts
            .iter()
            .filter(|(m, _)| *m == name)
            .map(|(_, s)| s.clone())
            .collect();
        bays[slot] = bay(anchors[slot], &work);
        let mut vertices: Vec<_> = work
            .iter()
            .filter(|surface| surface.vertices.iter().any(|v| v.y > floor + 2.0))
            .flat_map(|surface| surface.vertices)
            .collect();
        vertices.sort_by(|a, b| {
            a.x.total_cmp(&b.x)
                .then(a.y.total_cmp(&b.y))
                .then(a.z.total_cmp(&b.z))
        });
        vertices.dedup();
        if vertices.is_empty() || vertices.len() > 8192 {
            return None;
        }
        task_vertices[slot] = vertices.into();
    }
    for (name, surface) in parts {
        if surface.vertices.iter().any(|v| !v.is_finite()) {
            return None;
        }
        let footprint = bounds.entry(name.clone()).or_insert(Footprint {
            lo: Vec2::splat(f32::MAX),
            hi: Vec2::splat(f32::MIN),
        });
        for v in surface.vertices {
            footprint.lo = footprint.lo.min(v.xz());
            footprint.hi = footprint.hi.max(v.xz());
        }
        let [a, b, c] = surface.vertices;
        let pad = surface
            .vertices
            .iter()
            .all(|v| v.y <= floor + 2.0 && v.y >= floor - 0.5)
            && (b - a)
                .cross(c - a)
                .try_normalize()
                .is_some_and(|n| n.y > 0.7);
        if pad {
            pads.push(surface.clone());
        }
        // A real floor within a small step of the scene datum supports
        // feet without becoming a route obstacle. Raised deck skirts keep
        // their existing clearance; material and owner names do not opt out.
        let flush = pad
            && surface
                .vertices
                .iter()
                .all(|v| v.y >= floor - 1e-4 && v.y <= floor + 0.05)
            && surface
                .vertices
                .windows(2)
                .all(|pair| (pair[0].y - pair[1].y).abs() <= 1e-4);
        let tall = surface.vertices.iter().any(|v| v.y > floor + 3.0);
        if tall {
            surfaces.push(surface.clone());
        }
        // Approach paths stay off low deck skirts: their installed support
        // can be several units above the neighboring terrain. Working eyes
        // still use the deck height and tall-solid clearance separately.
        if tall || (pad && !flush) {
            route_surfaces.push(surface.clone());
            route_tall.push(tall);
            navigation
                .entry(name.clone())
                .or_default()
                .extend(surface.vertices.map(Vec3::xz));
        }
    }
    if bounds.len() != 10 || surfaces.is_empty() {
        return None;
    }
    let index = |surfaces: &[Surface]| -> Option<HashMap<(i32, i32), Vec<usize>>> {
        let mut cells: HashMap<_, Vec<_>> = HashMap::new();
        for (i, s) in surfaces.iter().enumerate() {
            let lo = s
                .vertices
                .iter()
                .map(|v| v.xz())
                .fold(Vec2::splat(f32::MAX), Vec2::min);
            let hi = s
                .vertices
                .iter()
                .map(|v| v.xz())
                .fold(Vec2::splat(f32::MIN), Vec2::max);
            let (lx, ly) = cell(lo);
            let (hx, hy) = cell(hi);
            if i64::from(hx) - i64::from(lx) > 128 || i64::from(hy) - i64::from(ly) > 128 {
                return None;
            }
            for x in lx..=hx {
                for y in ly..=hy {
                    cells.entry((x, y)).or_default().push(i);
                }
            }
        }
        Some(cells)
    };
    let cells = index(&surfaces)?;
    let route_cells = index(&route_surfaces)?;
    let navigation: Vec<Arc<[Vec2]>> = navigation
        .into_values()
        .map(convex_outline)
        .map(Arc::from)
        .collect();
    if navigation.iter().any(|h| h.len() < 3)
        || navigation.iter().map(|h| h.len()).sum::<usize>() > 256
    {
        return None;
    }
    let approach_radius = route_surfaces
        .iter()
        .flat_map(|s| s.vertices)
        .map(|v| v.xz().distance(center))
        .fold(0.0, f32::max)
        + BERTH
        + 0.02;
    if !approach_radius.is_finite() || approach_radius > CELL * 128.0 {
        return None;
    }
    let mut layout = Layout {
        zone,
        root,
        center,
        bays: [bays[0]?, bays[1]?, bays[2]?, bays[3]?],
        task_vertices,
        footprints: bounds.into_values().collect(),
        foundation: None,
        surfaces: surfaces.into(),
        pads: pads.into(),
        cells,
        route_surfaces: route_surfaces.into(),
        route_tall: route_tall.into(),
        route_cells,
        draw_meshes: Arc::from([]),
        anchor_entities: [Entity::PLACEHOLDER; 4],
        approach_entities: approaches.map(|a| a.map(|(entity, _)| entity)),
        navigation: navigation.into(),
        paths: default(),
        approach_radius,
        berth: DECK,
        #[cfg(test)]
        held_paths: default(),
    };
    // Certify a bounded outward extension of each measured work bay.
    // This changes the approach only; contact and work stance stay owned
    // by the same loaded mesh. A scene without a safe approach fails closed.
    for (slot, marker) in approaches.into_iter().enumerate() {
        let bay = layout.bays[slot];
        if let Some((_, marker)) = marker {
            let direction = marker.xz() - bay.contact.xz();
            if !marker.is_finite()
                || direction.dot(bay.outward) <= 0.0
                || direction.perp_dot(bay.outward).abs() > 0.01
                || direction.length() > 24.0
                || !layout.route_clear_at(marker.xz(), 2.0)
                || !layout.clear_at(marker.xz(), 4.0)
            {
                return None;
            }
            layout.bays[slot].approach = marker.xz();
            continue;
        }
        let approach = (0..=32)
            .map(|step| bay.approach + bay.outward * (step as f32 * 0.5))
            .find(|point| layout.route_clear_at(*point, 2.0) && layout.clear_at(*point, 2.0))?;
        layout.bays[slot].approach = approach;
    }
    layout.berth = layout
        .bays
        .iter()
        .map(|bay| layout.room(bay.approach) - 0.01)
        .fold(BERTH, f32::min)
        .max(DECK);
    Some(layout)
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(crate) fn update_layout(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    meshes: Res<Assets<Mesh>>,
    scenes: Res<Assets<WorldAsset>>,
    mut mesh_events: MessageReader<AssetEvent<Mesh>>,
    mut scene_events: MessageReader<AssetEvent<WorldAsset>>,
    mut anchors: ResMut<StationAnchors>,
    mut roots: Query<(
        Entity,
        &mut LayoutRoot,
        Ref<WorldAssetRoot>,
        Option<&Loaded>,
        &GlobalTransform,
        &mut Visibility,
    )>,
    parts: Query<(&Mesh3d, &GlobalTransform, &Name)>,
    named: Query<(&Name, &GlobalTransform)>,
    children: Query<&Children>,
    parents: Query<&ChildOf>,
    transforms: Query<&Transform>,
    visibility: Query<&Visibility, Without<LayoutRoot>>,
) {
    let changed: Vec<_> = mesh_events
        .read()
        .filter_map(|e| match e {
            AssetEvent::Modified { id } | AssetEvent::Removed { id } => Some(*id),
            _ => None,
        })
        .collect();
    let scene_changed: Vec<_> = scene_events
        .read()
        .filter_map(|e| match e {
            AssetEvent::Modified { id } | AssetEvent::Removed { id } => Some(*id),
            _ => None,
        })
        .collect();
    if roots.is_empty() {
        publish(&replay, None);
        return;
    }
    // These optional scene anchors are published together with their geometry,
    // never from stale transform names left by a removed or hidden scene.
    anchors.stack_top = None;
    anchors.exhaust_plant = None;
    anchors.exhaust_hab = None;
    anchors.door = None;
    let Some(zone) = replay.map.zones.iter().find(|z| z.is_outpost) else {
        publish(&replay, None);
        return;
    };
    let known = super::regions::region_known(&fog, zone.id);
    let mut installed = None;
    for (entity, mut root, scene, loaded, world, mut shown) in &mut roots {
        *shown = Visibility::Hidden;
        if scene.is_changed() {
            root.approach_stamp = [None; 4];
        }
        if scene.is_changed()
            || scene_changed.contains(&scene.0.id())
            || root.stamp.iter().any(|(_, id, _, _)| changed.contains(id))
        {
            root.layout = None;
        }
        let scene_ready = !scene.is_changed()
            && !scene_changed.contains(&scene.0.id())
            && scenes.contains(scene.0.id())
            && loaded.is_some_and(|loaded| loaded.0 == scene.0.id());
        if !known || !scene_ready {
            continue;
        }
        let descendants: Vec<_> = children.iter_descendants(entity).collect();
        let visible = |mut e: Entity| {
            let mut reached = false;
            loop {
                reached |= e == entity;
                if e != entity && !visibility.get(e).is_ok_and(|v| *v != Visibility::Hidden) {
                    return false;
                }
                let Ok(parent) = parents.get(e) else {
                    return reached;
                };
                e = parent.parent();
            }
        };
        let current = |mut e: Entity| {
            let mut affine = bevy::math::Affine3A::IDENTITY;
            loop {
                affine = transforms.get(e).ok()?.compute_affine() * affine;
                let Ok(parent) = parents.get(e) else {
                    return Some(affine);
                };
                e = parent.parent();
            }
        };
        let mut stamp = Vec::new();
        let mut anchor_points = [None; 4];
        let mut anchor_entities = [Entity::PLACEHOLDER; 4];
        let mut approaches = [None; 4];
        let mut approach_labels = [false; 4];
        let mut effects = Vec::new();
        let mut complete = current(entity).is_some_and(|a| a.abs_diff_eq(world.affine(), 1e-4));
        for &part in &descendants {
            if let Ok((name, transform)) = named.get(part) {
                if let Some(slot) =
                    (0..4).find(|slot| name.as_str() == format!("fx_service_approach_{slot}"))
                {
                    if approach_labels[slot] {
                        complete = false;
                        break;
                    }
                    approach_labels[slot] = true;
                    if visible(part)
                        && current(part).is_some_and(|a| a.abs_diff_eq(transform.affine(), 1e-4))
                    {
                        approaches[slot] = Some((part, transform.translation()));
                    }
                }
                if let Some(slot) =
                    (0..4).find(|slot| name.as_str() == format!("fx_service_contact_{slot}"))
                    && visible(part)
                    && current(part).is_some_and(|a| a.abs_diff_eq(transform.affine(), 1e-4))
                {
                    anchor_points[slot] = Some(transform.translation());
                    anchor_entities[slot] = part;
                }
                if [
                    "fx_stack_top",
                    "fx_exhaust_plant",
                    "fx_exhaust_hab",
                    "fx_door",
                ]
                .contains(&name.as_str())
                    && visible(part)
                {
                    effects.push((name.as_str().to_owned(), transform.translation()));
                }
            }
            let Ok((mesh, transform, name)) = parts.get(part) else {
                continue;
            };
            if !visible(part)
                || !meshes.contains(mesh.0.id())
                || current(part).is_none_or(|a| !a.abs_diff_eq(transform.affine(), 1e-4))
            {
                complete = false;
                break;
            }
            let mut owner = part;
            let mut label = module(name.as_str());
            while label.is_none() && owner != entity {
                let Ok(parent) = parents.get(owner) else {
                    break;
                };
                owner = parent.parent();
                label = named
                    .get(owner)
                    .ok()
                    .and_then(|(name, _)| module(name.as_str()));
            }
            let Some(label) = label else {
                complete = false;
                break;
            };
            stamp.push((
                part,
                mesh.0.id(),
                transform.affine().to_cols_array().map(f32::to_bits),
                label.to_owned(),
            ));
        }
        if !complete
            || anchor_points.iter().any(Option::is_none)
            || stamp.is_empty()
            || ((approach_labels.iter().any(|seen| *seen)
                || (!scene.is_changed() && root.approach_stamp.iter().any(Option::is_some)))
                && approaches.iter().any(Option::is_none))
        {
            root.layout = None;
            continue;
        }
        let mesh_changed = stamp.iter().any(|(_, id, _, _)| changed.contains(id));
        // Anchor changes are part of the actual placement, not pack metadata.
        let anchor_stamp = anchor_points.map(|p| p.unwrap().to_array().map(f32::to_bits));
        let approach_stamp = approaches.map(|p| p.map(|(_, at)| at.to_array().map(f32::to_bits)));
        let anchor_changed = root.anchor_stamp != anchor_stamp
            || root.approach_stamp != approach_stamp
            || root.layout.as_ref().is_some_and(|layout| {
                layout.anchor_entities != anchor_entities
                    || layout.approach_entities != approaches.map(|a| a.map(|(entity, _)| entity))
            });
        if root.layout.is_none() || root.stamp != stamp || mesh_changed || anchor_changed {
            let mut surfaces = Vec::new();
            for (owner, _, _, module) in &stamp {
                let (handle, transform, _) = parts.get(*owner).unwrap();
                let Ok(triangles) = meshes.get(&handle.0).unwrap().triangles() else {
                    complete = false;
                    break;
                };
                surfaces.extend(triangles.map(|tri| {
                    (
                        module.clone(),
                        Surface {
                            owner: *owner,
                            vertices: tri.vertices.map(|p| transform.transform_point(p)),
                        },
                    )
                }));
            }
            root.layout = complete
                .then(|| {
                    derive(
                        zone.id,
                        entity,
                        Vec2::new(zone.x, zone.y),
                        &surfaces,
                        anchor_points.map(Option::unwrap),
                        approaches,
                        world.translation().y,
                    )
                })
                .flatten()
                .map(|mut layout| {
                    layout.draw_meshes = stamp.iter().map(|(e, id, _, _)| (*e, *id)).collect();
                    layout.anchor_entities = anchor_entities;
                    layout
                })
                .and_then(|mut layout| {
                    if super::presentation::station_layout()
                        .map_or_else(|| super::basin::matches(&replay.map), |a| a.foundation)
                    {
                        layout.foundation = Some(Arc::new(
                            super::station_foundation::Foundation::derive(
                                zone.id,
                                world.translation().y,
                                surfaces
                                    .iter()
                                    .map(|(module, s)| (module.as_str(), s.owner, s.vertices)),
                            )
                            .map_err(|reason| warn!("Station foundation refused: {reason}"))
                            .ok()?,
                        ));
                    }
                    Some(layout)
                })
                .map(Arc::new);
            root.stamp = stamp;
            root.anchor_stamp = anchor_stamp;
            root.approach_stamp = approach_stamp;
        }
        if let Some(layout) = &root.layout {
            *shown = Visibility::Inherited;
            installed = Some(layout.clone());
            for (name, at) in effects {
                match name.as_str() {
                    "fx_stack_top" => anchors.stack_top = Some(at),
                    "fx_exhaust_plant" => anchors.exhaust_plant = Some(at),
                    "fx_exhaust_hab" => anchors.exhaust_hab = Some(at),
                    _ => anchors.door = Some(at),
                }
            }
        } else if !root.warned {
            warn!(
                "Optional station layout has no complete loaded surfaces and four usable work bays; keeping it hidden"
            );
            root.warned = true;
        }
    }
    publish(&replay, installed);
}

#[cfg(test)]
pub(crate) mod tests {
    use super::*;
    use bevy::mesh::VertexAttributeValues;

    #[test]
    fn loaded_departure_tangent_endpoints_take_a_local_safe_path() {
        let mut app = candidate_app();
        let layout = wait(&mut app);
        // Actual failed historical apron samples. Their direct chord clips
        // a rounded clearance corner; walking across the compound to join
        // adjacent samples amplifies movement and teammate avoidance.
        for (a, b) in [
            (
                Vec2::new(-1.0331208, 21.711205),
                Vec2::new(0.14724793, 21.727503),
            ),
            (
                Vec2::new(0.14724793, 21.727503),
                Vec2::new(1.3150946, 21.62553),
            ),
        ] {
            assert!(!layout.segment_clear(a, b, 2.0));
            let blockers: Vec<_> = layout
                .route_surfaces
                .iter()
                .filter(|s| segment_surface_distance(a, b, s) < 1.999)
                .map(|s| {
                    (
                        s.owner,
                        app.world().get::<Name>(s.owner).map(Name::as_str),
                        s.vertices,
                        segment_surface_distance(a, b, s),
                    )
                })
                .collect();
            println!("actual tangent blockers={blockers:?}");
            assert!(!blockers.is_empty());
            let path = layout.clear_path(a, b, 2.0).unwrap();
            let length: f32 = path.windows(2).map(|p| p[0].distance(p[1])).sum();
            assert!(
                length < 5.0,
                "adjacent placements must connect locally: {length}, {path:?}"
            );
            assert!(
                path.windows(2)
                    .all(|p| layout.segment_clear_by(p[0], p[1], 2.0, 2.0))
            );
            assert_eq!(&*layout.clear_path(a, b, 2.0).unwrap(), &*path);
        }
    }

    #[test]
    fn loaded_decks_block_routes_but_keep_work_contacts_and_tall_clearance() {
        let mut app = candidate_app();
        let layout = wait(&mut app);
        assert!(!layout.pads.is_empty());
        for pad in layout.pads.iter() {
            let center = pad.vertices.iter().copied().sum::<Vec3>() / 3.0;
            assert!(!layout.segment_clear(center.xz(), center.xz(), 2.0));
            assert!(
                layout
                    .route_surfaces
                    .iter()
                    .any(|s| s.owner == pad.owner && s.vertices == pad.vertices)
            );
        }
        for bay in layout.bays {
            assert!(layout.segment_clear(bay.approach, bay.approach, 2.0));
            assert!(layout.clear_at(bay.approach, 2.0));
            let original = bay.contact.xz() + bay.outward * 12.0;
            assert!(bay.approach.distance(original) <= 16.0);
            assert!((bay.approach - original).dot(bay.outward) >= 0.0);
            assert!(layout.draw_meshes.iter().any(|(e, _)| *e == bay.owner));
        }
        let base = layout.bays[0].approach;
        let target = layout.pads[0].vertices.iter().copied().sum::<Vec3>() / 3.0;
        let carry = target.xz() - base;
        let clipped = layout.carry_on_route(base, carry, 2.0);
        assert!(layout.segment_clear(base, clipped, 2.0));
        assert!((clipped - base).perp_dot(carry).abs() < 0.001);
        assert!(clipped.distance(base) < carry.length());
        assert_eq!(layout.carry_on_route(base, Vec2::ZERO, 2.0), base);
        // Low supporting pads remain distinct from tall actor/eye solids.
        // Routing cannot silently change the standing-height consumer.
        let pad = &layout.pads[0];
        let center = pad.vertices.iter().copied().sum::<Vec3>() / 3.0;
        assert!((layout.standing_height(center.xz(), -10.0) - center.y).abs() < 0.001);
    }

    #[test]
    fn projected_segment_clearance_handles_degenerate_parallel_and_crossing_segments() {
        let surface = Surface {
            owner: Entity::PLACEHOLDER,
            vertices: [
                Vec3::ZERO,
                Vec3::new(10.0, 0.0, 0.0),
                Vec3::new(0.0, 0.0, 10.0),
            ],
        };
        let distance = |a: Vec2, b: Vec2| segment_surface_distance(a, b, &surface);
        assert_eq!(distance(Vec2::new(2.0, 2.0), Vec2::new(2.0, 2.0)), 0.0);
        assert_eq!(distance(Vec2::new(2.0, 2.0), Vec2::new(-2.0, -2.0)), 0.0);
        assert_eq!(distance(Vec2::new(-1.0, 5.0), Vec2::new(5.0, -1.0)), 0.0);
        assert_eq!(distance(Vec2::new(1.0, -2.0), Vec2::new(9.0, -2.0)), 2.0);
        assert_eq!(distance(Vec2::new(5.0, -2.0), Vec2::new(5.0, -2.0)), 2.0);
        assert!(distance(Vec2::new(1.0, -1.99), Vec2::new(9.0, -1.99)) < 2.0);
        assert_eq!(
            distance(Vec2::new(-2.0, 0.0), Vec2::new(0.0, -2.0)),
            2.0_f32.sqrt()
        );
    }
    use bevy::ecs::system::RunSystemOnce;

    #[test]
    fn loaded_safe_paths_use_actual_solids_and_stable_public_routes() {
        let replay = crate::adapter::replay_from_recording(include_bytes!(
            "../../tests/station_fixtures/ice_station_intervals.thawrec"
        ))
        .unwrap();
        let mut app = candidate_app_with_replay(ReplayRes(replay));
        let layout = wait(&mut app);
        let replay = app.world().resource::<ReplayRes>();
        let bay = layout.bays[0].approach;
        let zero = layout.clear_path(bay, bay, 2.0).unwrap();
        assert_eq!(&*zero, &[bay, bay]);
        let occupied = layout.surfaces[0]
            .vertices
            .into_iter()
            .map(|p| p.xz())
            .sum::<Vec2>()
            / 3.0;
        assert!(!layout.clear_at(occupied, 2.0));
        assert!(layout.clear_path(bay, occupied, 2.0).is_none());
        assert!(layout.clear_path(occupied, bay, 2.0).is_none());
        assert_eq!(layout.certified_hold(0, Some(occupied)), bay);
        assert_eq!(layout.certified_hold(0, None), bay);
        assert_eq!(layout.certified_hold(0, Some(bay)), bay);
        for invalid in [Vec2::NAN, Vec2::splat(f32::INFINITY)] {
            assert!(layout.clear_path(bay, invalid, 2.0).is_none());
        }
        assert!(layout.clear_path(bay, bay, -1.0).is_none());
        assert!(layout.clear_path(bay, bay, f32::NAN).is_none());
        assert!(!layout.segment_clear(bay, bay + Vec2::splat(100_000.0), 2.0));

        let mut map = replay.map.clone();
        // Nonincident routes were not observed at this camp. Removing them
        // cannot influence the actual camp approach chosen by the owner.
        map.routes.retain(|route| {
            Vec2::from_array(route.a).distance(layout.center) < 0.01
                || Vec2::from_array(route.b).distance(layout.center) < 0.01
        });
        assert!(!map.routes.is_empty());
        let mut disconnected_controls = 0;
        for route in &map.routes {
            let a = Vec2::from_array(route.a);
            let b = Vec2::from_array(route.b);
            let end = if a.distance(layout.center) < 0.01 {
                b
            } else {
                a
            };
            let direction = (end - layout.center).normalize();
            for owner in 0..4 {
                for progress in [0.0, 0.25, 0.5, 0.9] {
                    let at = layout.center + direction * layout.approach_radius * progress;
                    let expected = layout.approach(&map, owner, at).unwrap();
                    assert!(layout.clear_at(expected, 2.0));
                    assert_eq!(layout.approach(&replay.map, owner, at), Some(expected));
                    let mut reversed = map.clone();
                    reversed.routes.reverse();
                    for route in &mut reversed.routes {
                        std::mem::swap(&mut route.a, &mut route.b);
                    }
                    assert_eq!(layout.approach(&reversed, owner, at), Some(expected));
                }
                let outer = layout.center + direction * layout.approach_radius;
                let path = layout
                    .clear_path(layout.bays[owner].approach, outer, 2.0)
                    .unwrap();
                assert!(path.len() <= 258);
                assert!(
                    path.windows(2)
                        .all(|p| layout.segment_clear(p[0], p[1], 2.0))
                );
                let again = layout
                    .clear_path(layout.bays[owner].approach, outer, 2.0)
                    .unwrap();
                assert_eq!(path, again, "cache cannot change deterministic geometry");
                if path.len() > 2 {
                    disconnected_controls += 1;
                    // Remove candidate detours while keeping every actual
                    // loaded solid. The disconnected direct path must fail;
                    // its occupied corner cannot trigger a nearest-side jump.
                    let mut disconnected = (*layout).clone();
                    disconnected.navigation = Arc::from([]);
                    disconnected.paths = default();
                    let last = layout.bays[owner].approach;
                    assert!(disconnected.clear_path(last, outer, 2.0).is_none());
                    assert_eq!(disconnected.certified_hold(owner, Some(last)), last);
                    assert!(disconnected.clear_at(last, 2.0));
                }
            }
        }
        assert!(
            disconnected_controls > 0,
            "actual loaded detour is exercised"
        );
        let no_routes = crate::replay::MapData {
            routes: vec![],
            ..map
        };
        assert!(
            layout
                .approach(&no_routes, 0, layout.center + Vec2::X)
                .is_none()
        );
        let mut no_public_route = replay.0.clone();
        no_public_route.map.routes.clear();
        assert_eq!(
            crate::agents::apron_position(&no_public_route, 0, layout.center + Vec2::X),
            bay
        );
    }

    #[test]
    fn layout_pack_consumes_only_scene_scale_and_keeps_action_sounds() {
        let text = r#"{"version":1,"station_layout":{"scene":"station.glb#Scene0","scale":1},"action_sounds":{"repel":"audio/repel.ogg"}}"#;
        let pack = super::super::presentation::parse(text).unwrap();
        assert_eq!(pack.station_layout.unwrap().scale, 1.0);
        assert_eq!(pack.action_sounds["repel"], "audio/repel.ogg");
        for scene in [
            "../station.glb#Scene0",
            "station%20.glb#Scene0",
            "station#alias.glb#Scene0",
            "x.glb#Scene1",
            "x\n.glb#Scene0",
        ] {
            let mut value: serde_json::Value = serde_json::from_str(text).unwrap();
            value["station_layout"]["scene"] = scene.into();
            assert!(super::super::presentation::parse(&value.to_string()).is_err());
        }
        let mut value: serde_json::Value = serde_json::from_str(text).unwrap();
        value["station_layout"]["footprint"] = serde_json::json!([[0, 0], [10, 10]]);
        assert!(
            super::super::presentation::parse(&value.to_string()).is_err(),
            "unconsumed hand-entered solids are rejected"
        );
    }

    pub(crate) fn candidate_app() -> App {
        let mut replay = ReplayRes(Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        let zone = replay.map.zones.iter_mut().find(|z| z.is_outpost).unwrap();
        zone.x = 0.0;
        zone.y = 0.0;
        candidate_app_with_replay(replay)
    }

    pub(crate) fn without_layout(source: &Replay) -> ReplayRes {
        let replay = ReplayRes(source.clone());
        publish(&replay, None);
        assert!(inputs(&replay).is_none());
        replay
    }

    #[test]
    fn rear_service_markers_are_owned_exterior_and_fail_closed() {
        let replay = ReplayRes(Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap());
        let mut app = rear_candidate_app_with_replay(replay);
        let layout = wait(&mut app);
        assert!(layout.joint_work_stance());
        for (slot, marker) in layout.approach_entities.iter().enumerate() {
            let marker = marker.unwrap();
            assert_eq!(
                app.world().get::<Name>(marker).unwrap().as_str(),
                format!("fx_service_approach_{slot}")
            );
            assert_eq!(
                app.world()
                    .get::<GlobalTransform>(marker)
                    .unwrap()
                    .translation()
                    .xz(),
                layout.bays[slot].approach
            );
            assert!(layout.route_clear_at(layout.bays[slot].approach, 2.0));
            assert!(layout.clear_at(layout.bays[slot].approach, 4.0));
            assert!(
                layout
                    .pad_heights(layout.bays[slot].approach)
                    .next()
                    .is_none()
            );
        }
        let foreign = app
            .world_mut()
            .spawn((
                Name::new("fx_service_approach_0"),
                Transform::from_xyz(999.0, 0.0, 999.0),
                Visibility::Inherited,
            ))
            .id();
        for _ in 0..3 {
            app.update();
        }
        assert!(Arc::ptr_eq(
            &layout,
            &inputs(app.world().resource::<ReplayRes>()).unwrap()
        ));
        app.world_mut().despawn(foreign);
        let marker = layout.approach_entities[0].unwrap();
        app.world_mut()
            .entity_mut(marker)
            .insert(Visibility::Hidden);
        for _ in 0..3 {
            app.update();
        }
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        assert!(!app.world_mut().run_system_once(loaded_drawable).unwrap());
        app.world_mut()
            .entity_mut(marker)
            .insert(Visibility::Inherited);
        let layout = wait(&mut app);
        let original = *app.world().get::<Transform>(marker).unwrap();
        app.world_mut()
            .get_mut::<Transform>(marker)
            .unwrap()
            .translation
            .x += 10.0;
        for _ in 0..3 {
            app.update();
        }
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        app.world_mut().entity_mut(marker).insert(original);
        wait(&mut app);
        let duplicate = app
            .world_mut()
            .spawn((
                Name::new("fx_service_approach_0"),
                Transform::default(),
                Visibility::Inherited,
                ChildOf(layout.root),
            ))
            .id();
        for _ in 0..3 {
            app.update();
        }
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        app.world_mut().despawn(duplicate);
        wait(&mut app);
        app.world_mut().despawn(marker);
        for _ in 0..3 {
            app.update();
        }
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        for marker in layout.approach_entities.iter().skip(1).flatten() {
            app.world_mut().despawn(*marker);
        }
        for _ in 0..3 {
            app.update();
        }
        assert!(
            inputs(app.world().resource::<ReplayRes>()).is_none(),
            "removing all markers cannot silently restore legacy placement"
        );
    }

    /// The station the game itself ships.
    pub(crate) fn bench_app(replay: ReplayRes) -> App {
        candidate_app_with_scene(replay, "mesh/nansen_bench.glb#Scene0")
    }

    pub(crate) fn candidate_app_with_replay(replay: ReplayRes) -> App {
        candidate_app_with_scene(replay, "pack://mesh/station.glb#Scene0")
    }

    pub(crate) fn rear_candidate_app_with_replay(replay: ReplayRes) -> App {
        candidate_app_with_scene(replay, "pack://mesh/station-rear-pads.glb#Scene0")
    }

    pub(crate) fn rear_runtime_candidate_app_with_replay(replay: ReplayRes) -> App {
        runtime_candidate_app_with_scene(replay, "pack://mesh/station-rear-pads.glb#Scene0")
    }

    pub(crate) fn stable_apron_runtime_candidate_app_with_replay(replay: ReplayRes) -> App {
        runtime_candidate_app_with_scene(
            replay,
            "pack://mesh/station-ice-six-console-aprons.glb#Scene0",
        )
    }

    pub(crate) fn work_assembly_runtime_candidate_app_with_replay(replay: ReplayRes) -> App {
        runtime_candidate_app_with_scene(replay, "pack://mesh/station-work-assembly.glb#Scene0")
    }

    pub(crate) fn front_console_runtime_candidate_app_with_replay(replay: ReplayRes) -> App {
        runtime_candidate_app_with_scene(replay, "pack://mesh/station-front-console.glb#Scene0")
    }

    pub(crate) fn front_console_six_runtime_candidate_app_with_replay(replay: ReplayRes) -> App {
        runtime_candidate_app_with_scene(replay, "pack://mesh/station-front-console-six.glb#Scene0")
    }

    fn runtime_candidate_app_with_scene(replay: ReplayRes, scene: &'static str) -> App {
        let camp = super::super::regions::regions(&replay)
            .into_iter()
            .find(|region| region.biome == super::super::regions::Biome::Camp)
            .unwrap();
        let mut app = candidate_app_with_scene(replay, scene);
        let mut roots = app
            .world_mut()
            .query_filtered::<&mut Transform, With<LayoutRoot>>();
        *roots.single_mut(app.world_mut()).unwrap() = Transform::from_xyz(
            camp.center.x,
            super::super::iso_world::height_at(camp.center) + 0.5,
            camp.center.y,
        );
        app
    }

    fn candidate_app_with_scene(replay: ReplayRes, path: &'static str) -> App {
        let directory = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../tools/viewer/spacious_station/candidate/assets");
        let mut app = App::new();
        app.register_asset_source(
            "pack",
            bevy::asset::io::AssetSourceBuilder::platform_default(
                &directory.to_string_lossy(),
                None,
            ),
        );
        app.add_plugins((
            MinimalPlugins,
            AssetPlugin::default(),
            bevy::world_serialization::WorldSerializationPlugin,
            bevy::transform::TransformPlugin,
            bevy::image::ImagePlugin::default(),
            bevy::mesh::MeshPlugin,
            bevy::gltf::GltfPlugin::default(),
            bevy::camera::visibility::VisibilityPlugin,
        ))
        .init_asset::<bevy::shader::Shader>()
        .init_asset_loader::<bevy::shader::ShaderLoader>()
        .add_plugins(bevy::pbr::PbrPlugin::default())
        .init_asset::<StandardMaterial>()
        .init_asset::<AnimationClip>()
        .insert_resource(replay)
        .insert_resource(FogView::default())
        .init_resource::<StationAnchors>()
        .add_systems(Update, update_layout);
        app.world_mut().run_system_once(register).unwrap();
        app.finish();
        app.cleanup();
        let scene = app.world().resource::<AssetServer>().load(path);
        app.world_mut()
            .spawn((
                LayoutRoot::default(),
                WorldAssetRoot(scene),
                Transform::IDENTITY,
                Visibility::Inherited,
            ))
            .observe(loaded);
        app
    }

    pub(crate) fn wait(app: &mut App) -> Arc<Layout> {
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(120);
        while std::time::Instant::now() < deadline {
            app.update();
            if let Some(layout) = inputs(app.world().resource::<ReplayRes>()) {
                return layout;
            }
            std::thread::sleep(std::time::Duration::from_millis(5));
        }
        let world = app.world_mut();
        let count = world.query::<&Mesh3d>().iter(world).count();
        panic!("loaded candidate did not publish: {count} actual mesh instances");
    }

    #[test]
    fn flush_aprons_support_owned_approaches_without_blocking_paths() {
        let mut app = stable_apron_runtime_candidate_app_with_replay(ReplayRes(
            crate::adapter::replay_from_recording(include_bytes!(
                "../../tests/station_fixtures/ice_station_intervals.thawrec"
            ))
            .unwrap(),
        ));
        let layout = wait(&mut app);
        let floor = app
            .world()
            .get::<GlobalTransform>(layout.root)
            .unwrap()
            .translation()
            .y;
        for bay in &layout.bays {
            assert!(layout.route_clear_at(bay.approach, 2.0));
            assert!(layout.clear_at(bay.approach, 4.0));
            assert!(layout.segment_clear(
                bay.approach - Vec2::X * 4.0,
                bay.approach + Vec2::X * 4.0,
                2.0,
            ));
            let supports = layout.support_triangles(bay.approach);
            assert!(!supports.is_empty());
            assert!(
                supports
                    .iter()
                    .all(|(_, _, y)| (*y - floor - 0.02).abs() < 1e-4)
            );
            assert!((layout.standing_height(bay.approach, floor) - floor - 0.02).abs() < 1e-4);
        }
        // A walkable new floor must not remove the old raised deck skirts
        // from exact segment clearance.
        let raised = layout
            .pads
            .iter()
            .find(|s| {
                let [a, b, c] = s.vertices.map(Vec3::xz);
                s.vertices.iter().all(|v| v.y > floor + 0.4) && (b - a).perp_dot(c - a).abs() > 1e-3
            })
            .unwrap();
        let middle = raised.vertices.into_iter().sum::<Vec3>() / 3.0;
        assert!(!layout.route_clear_at(middle.xz(), 0.01));
    }

    #[test]
    fn raised_or_sloping_aprons_cannot_bypass_route_clearance() {
        for sloping in [false, true] {
            let mut app = stable_apron_runtime_candidate_app_with_replay(ReplayRes(
                crate::adapter::replay_from_recording(include_bytes!(
                    "../../tests/station_fixtures/ice_station_intervals.thawrec"
                ))
                .unwrap(),
            ));
            let layout = wait(&mut app);
            let support = layout.support_triangles(layout.bays[0].approach)[0].0;
            let handle = app.world().get::<Mesh3d>(support).unwrap().0.clone();
            {
                let mut meshes = app.world_mut().resource_mut::<Assets<Mesh>>();
                let mut mesh = meshes.get_mut(&handle).unwrap();
                let Some(VertexAttributeValues::Float32x3(positions)) =
                    mesh.attribute_mut(Mesh::ATTRIBUTE_POSITION)
                else {
                    panic!("actual apron positions missing");
                };
                for p in positions {
                    if p[1] > 0.01 && (!sloping || p[0] > 0.0) {
                        p[1] = if sloping { 0.04 } else { 0.10 };
                    }
                }
            }
            for _ in 0..8 {
                app.update();
            }
            assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        }
    }

    pub(crate) fn enable_foundation(app: &mut App) -> Arc<Layout> {
        let source = inputs(app.world().resource::<ReplayRes>()).unwrap();
        let datum = app
            .world()
            .get::<GlobalTransform>(source.root)
            .unwrap()
            .translation()
            .y;
        let mut triangles = Vec::new();
        for (owner, id) in source.draw_meshes.iter() {
            let mut named = *owner;
            let module = loop {
                if let Some(name) = app.world().get::<Name>(named)
                    && let Some(module) = module(name.as_str())
                {
                    break module.to_owned();
                }
                named = app.world().get::<ChildOf>(named).unwrap().parent();
            };
            let transform = app.world().get::<GlobalTransform>(*owner).unwrap();
            let meshes = app.world().resource::<Assets<Mesh>>();
            triangles.extend(meshes.get(*id).unwrap().triangles().unwrap().map(|t| {
                (
                    module.to_owned(),
                    *owner,
                    t.vertices.map(|p| transform.transform_point(p)),
                )
            }));
        }
        let mut layout = (*source).clone();
        layout.foundation = Some(Arc::new(
            super::super::station_foundation::Foundation::derive(layout.zone, datum, triangles)
                .unwrap(),
        ));
        let layout = Arc::new(layout);
        app.world_mut()
            .get_mut::<LayoutRoot>(layout.root)
            .unwrap()
            .layout = Some(layout.clone());
        publish(app.world().resource::<ReplayRes>(), Some(layout.clone()));
        layout
    }

    /// Construct and publish the same primary inputs consumed by the camera.
    pub(crate) fn install_camera_primary(app: &mut App, tick: f32, fog: &FogView) {
        use std::sync::Arc;
        app.world_mut()
            .run_system_once(super::super::installed_terrain::register)
            .unwrap();
        let replay = app.world().resource::<ReplayRes>();
        let regions = super::super::regions::regions(replay);
        let mut baseline =
            super::super::terrain_prepare::BaselineBuilder::new(Arc::new(replay.map.clone()));
        while !baseline.step() {}
        let pb = crate::playback::Playback {
            tick,
            playing: false,
            speed_idx: 0,
            following: false,
        };
        let view = super::super::iso_world::terrain_view(replay, &pb, fog, None);
        let mut builder = super::super::terrain_prepare::KnownBuilder::new(
            Arc::new(baseline.finish()),
            Arc::new(replay.map.clone()),
            &regions,
            view.regions,
            view.fields,
        );
        while !builder.step() {}
        let prepared = builder.finish();
        let key = super::super::geometry::LayoutKey::new(replay);
        let known = prepared.inputs.known.clone();
        let stamp = super::super::iso_world::PrimaryTerrain {
            map: Arc::new(replay.map.clone()),
            key: key.clone(),
            applied: Arc::from(known.clone()),
            foundation: None,
        };
        let handle = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .add(prepared.build.mesh);
        let entity = app
            .world_mut()
            .spawn((
                Mesh3d(handle.clone()),
                stamp,
                Transform::IDENTITY,
                Visibility::Inherited,
            ))
            .id();
        super::super::installed_terrain::publish(
            app.world().resource::<ReplayRes>(),
            &handle,
            app.world().get::<Mesh3d>(entity).zip(
                app.world()
                    .get::<super::super::iso_world::PrimaryTerrain>(entity),
            ),
            app.world().resource::<Assets<Mesh>>(),
            key,
            &known,
        );
        assert!(
            super::super::installed_terrain::inputs(app.world().resource::<ReplayRes>()).is_some()
        );
    }

    fn loaded_drawable(
        replay: Res<ReplayRes>,
        fog: Res<FogView>,
        meshes: Res<Assets<Mesh>>,
        parts: Query<&Mesh3d>,
        anchors: Query<&GlobalTransform>,
    ) -> bool {
        drawable(true, &replay, &fog, &meshes, &parts, &anchors)
    }

    fn legacy_drawable(
        replay: Res<ReplayRes>,
        fog: Res<FogView>,
        meshes: Res<Assets<Mesh>>,
        parts: Query<&Mesh3d>,
        anchors: Query<&GlobalTransform>,
    ) -> bool {
        drawable(false, &replay, &fog, &meshes, &parts, &anchors)
    }

    #[test]
    fn optional_known_camp_readiness_requires_current_draw_meshes_and_anchors() {
        let mut app = candidate_app();
        assert!(!app.world_mut().run_system_once(loaded_drawable).unwrap());
        assert!(app.world_mut().run_system_once(legacy_drawable).unwrap());
        let layout = wait(&mut app);
        assert!(app.world_mut().run_system_once(loaded_drawable).unwrap());
        let (owner, id) = layout.draw_meshes[0];
        let removed = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(id)
            .unwrap();
        assert!(
            !app.world_mut().run_system_once(loaded_drawable).unwrap(),
            "an existing snapshot cannot mask a missing actual asset"
        );
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .insert(id, removed)
            .unwrap();
        let saved_mesh = app.world().get::<Mesh3d>(owner).unwrap().clone();
        app.world_mut().entity_mut(owner).remove::<Mesh3d>();
        assert!(!app.world_mut().run_system_once(loaded_drawable).unwrap());
        app.world_mut().entity_mut(owner).insert(saved_mesh);
        let anchor = layout.anchor_entities[0];
        let saved = *app.world().get::<GlobalTransform>(anchor).unwrap();
        app.world_mut()
            .entity_mut(anchor)
            .remove::<GlobalTransform>();
        assert!(!app.world_mut().run_system_once(loaded_drawable).unwrap());
        app.world_mut().entity_mut(anchor).insert(saved);
        assert!(app.world_mut().run_system_once(loaded_drawable).unwrap());
        app.world_mut().resource_mut::<FogView>().on = true;
        app.world_mut()
            .resource_mut::<FogView>()
            .zones
            .insert(layout.zone, crate::overlay_fog::FogState::Never);
        app.update();
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        assert!(
            app.world_mut().run_system_once(loaded_drawable).unwrap(),
            "hidden camp must not require private unloaded scene"
        );
        app.world_mut().resource_mut::<FogView>().on = false;
        wait(&mut app);
        assert!(app.world_mut().run_system_once(loaded_drawable).unwrap());
    }

    #[test]
    fn actual_candidate_surfaces_drive_four_actors_work_camera_and_ground() {
        let mut app = candidate_app();
        let layout = wait(&mut app);
        assert_eq!(layout.footprints.len(), 10);
        let replay = app.world().resource::<ReplayRes>();
        assert!(!layout.pads.is_empty());
        let pad = &layout.pads[0];
        let pad_center = pad.vertices.into_iter().sum::<Vec3>() / 3.0;
        assert!((layout.standing_height(pad_center.xz(), -10.0) - pad_center.y).abs() < 0.001);
        let camp = super::super::regions::regions(replay)
            .into_iter()
            .find(|r| r.zone == layout.zone)
            .unwrap();
        assert!(
            (super::super::iso_surface::visible_ground_height(pad_center.xz(), &[camp], replay)
                - pad_center.y)
                .abs()
                < 0.001
        );
        let mut table = crate::fx::beats::BeatTable::default();
        let frame = Frame {
            tick: 10,
            agents: (0..4)
                .map(|_| crate::replay::AgentFrame {
                    x: Some(0.0),
                    y: Some(0.0),
                    zone: Some(layout.zone),
                    last: Some("deposit".into()),
                    last_tick: Some(10),
                    last_result: Some("success".into()),
                    ..default()
                })
                .collect(),
            ..default()
        };
        table.push(&replay.episode, &replay.map, &frame);
        for (slot, bay) in layout.bays.iter().enumerate() {
            let actual_mesh = &app.world().get::<Mesh3d>(bay.owner).unwrap().0;
            let actual_world = app.world().get::<GlobalTransform>(bay.owner).unwrap();
            let meshes = app.world().resource::<Assets<Mesh>>();
            assert!(
                meshes
                    .get(actual_mesh)
                    .unwrap()
                    .triangles()
                    .unwrap()
                    .any(|tri| {
                        triangle_closest(
                            bay.contact,
                            tri.vertices.map(|p| actual_world.transform_point(p)),
                        )
                        .distance(bay.contact)
                            < 0.001
                    })
            );
            assert_eq!(
                crate::agents::apron_position(replay, slot, Vec2::ZERO),
                bay.approach
            );
            let eye = crate::ego::clear_of_drawn_station(replay, bay.approach);
            assert_eq!(eye, bay.approach);
            assert!(layout.clear_at(eye, 4.0));
            let beat = table
                .active(slot, 10.1)
                .expect("each real queue owns a deposit")
                .0;
            assert_eq!(beat.agent, slot);
            assert_eq!(
                crate::ego::work_site(
                    replay,
                    None,
                    None,
                    beat,
                    10.1,
                    Vec3::new(eye.x, crate::ego::EYE_HEIGHT, eye.y)
                ),
                Some(bay.contact)
            );
            assert_eq!(
                crate::fx::beats::observed_work_site(
                    replay,
                    &FogView::default(),
                    &StationAnchors::default(),
                    beat,
                    10.1,
                    Vec3::ZERO,
                    false
                ),
                Some(bay.contact)
            );
            for other in &layout.bays[slot + 1..] {
                assert!(bay.approach.distance(other.approach) > 24.0);
            }
        }
        let footprint = layout
            .footprints
            .iter()
            .max_by(|a, b| a.hi.length().total_cmp(&b.hi.length()))
            .unwrap();
        let occupied = (footprint.lo + footprint.hi) * 0.5;
        assert!(occupied.length() > 68.0);
        let baseline = Vec3::ONE;
        assert_ne!(
            super::super::iso_station_site::grade(
                occupied,
                Vec2::ZERO,
                baseline,
                Some(&layout.footprints)
            ),
            baseline
        );
        assert_eq!(
            super::super::iso_station_site::grade(occupied, Vec2::ZERO, baseline, None),
            baseline
        );
        let mut prefix = Replay {
            map: replay.map.clone(),
            ..default()
        };
        carry_into_prefix(replay, &mut prefix);
        assert_eq!(
            inputs(&prefix).unwrap().bays[2].contact,
            layout.bays[2].contact
        );
        prefix.map.zones.clear();
        assert!(
            inputs(&prefix).is_none(),
            "a private causal projection cannot acquire an absent station"
        );
    }

    #[test]
    fn authored_candidate_keeps_generated_eye_detail_out_of_loaded_solids() {
        let mut app = candidate_app();
        let layout = wait(&mut app);
        let replay = app.world().resource::<ReplayRes>();
        let mut builder = super::super::iso_eye_ground::GroundBuilder::new(replay.map.clone())
            .with_station(Some(layout.clone()));
        while !builder.step() {}
        let detail = builder.finish();
        let mut count = 0;
        for mesh in detail.forms.iter().chain(detail.ice.iter()) {
            let vertices = mesh
                .attribute(Mesh::ATTRIBUTE_POSITION)
                .unwrap()
                .as_float3()
                .unwrap();
            for vertex in vertices {
                count += 1;
                assert!(
                    layout.clear_at(Vec3::from_array(*vertex).xz(), 1.0),
                    "eye-level ground detail intersects an actual occupied module"
                );
            }
        }
        assert!(
            count > 0,
            "the terrain still has eye-level detail outside camp"
        );
    }

    #[test]
    fn missing_hidden_changed_and_private_loaded_surfaces_fail_closed_and_recover() {
        let mut app = candidate_app();
        let original = wait(&mut app);
        let owner = original.bays[0].owner;
        let handle = app.world().get::<Mesh3d>(owner).unwrap().0.clone();
        let removed = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(handle.id())
            .unwrap();
        app.update();
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        assert_eq!(
            *app.world().get::<Visibility>(original.root).unwrap(),
            Visibility::Hidden
        );
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .insert(handle.id(), removed)
            .unwrap();
        wait(&mut app);
        let parent = app
            .world_mut()
            .spawn((Transform::IDENTITY, Visibility::Hidden))
            .id();
        app.world_mut()
            .entity_mut(original.root)
            .insert(ChildOf(parent));
        app.update();
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        app.world_mut()
            .entity_mut(parent)
            .insert(Visibility::Inherited);
        wait(&mut app);
        let anchor = {
            let world = app.world_mut();
            world
                .query::<(Entity, &Name)>()
                .iter(world)
                .find(|(_, name)| name.as_str() == "fx_service_contact_0")
                .unwrap()
                .0
        };
        let saved = *app.world().get::<Transform>(anchor).unwrap();
        app.world_mut()
            .entity_mut(anchor)
            .insert(Visibility::Hidden);
        app.update();
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        app.world_mut()
            .entity_mut(anchor)
            .insert(Visibility::Inherited);
        wait(&mut app);
        let mut changed = saved;
        changed.translation += Vec3::X * 40.0;
        app.world_mut().entity_mut(anchor).insert(changed);
        app.update();
        app.update();
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        app.world_mut().entity_mut(anchor).insert(saved);
        wait(&mut app);
        let mut fog = app.world_mut().resource_mut::<FogView>();
        fog.on = true;
        fog.zones
            .insert(original.zone, crate::overlay_fog::FogState::Never);
        app.update();
        assert!(inputs(app.world().resource::<ReplayRes>()).is_none());
        let anchors = app.world().resource::<StationAnchors>();
        assert!(anchors.door.is_none() && anchors.stack_top.is_none());
        app.world_mut().resource_mut::<FogView>().on = false;
        wait(&mut app);
        assert!(revision(app.world().resource::<ReplayRes>()) > 1);
    }

    #[test]
    fn actual_loaded_triangle_candidates_are_unique_and_complete() {
        let mut app = candidate_app();
        let layout = wait(&mut app);
        // Use actual loaded triangle edges and bay approaches, on both
        // single-cell and multi-cell queries. Deduplication must keep the
        // first occurrence's order and every possible collision candidate.
        let points = layout
            .surfaces
            .iter()
            .step_by(17)
            .map(|s| s.vertices[0].xz())
            .chain(layout.bays.iter().map(|b| b.approach));
        for point in points {
            for clearance in [0.1, 2.0, 4.0, 20.0] {
                let got: Vec<_> = layout.candidates(point, clearance).collect();
                let pointers: HashSet<_> = got.iter().map(|s| *s as *const Surface).collect();
                assert_eq!(got.len(), pointers.len());
                let (lx, ly) = cell(point - Vec2::splat(clearance));
                let (hx, hy) = cell(point + Vec2::splat(clearance));
                let mut expected = Vec::new();
                for x in lx..=hx {
                    for y in ly..=hy {
                        for id in layout.cells.get(&(x, y)).into_iter().flatten() {
                            if !expected.contains(id) {
                                expected.push(*id);
                            }
                        }
                    }
                }
                assert_eq!(
                    got.iter().map(|s| *s as *const Surface).collect::<Vec<_>>(),
                    expected
                        .iter()
                        .map(|i| &layout.surfaces[*i] as *const Surface)
                        .collect::<Vec<_>>()
                );
                let brute_clear = layout.surfaces.iter().all(|s| {
                    projected_closest(point, s.vertices).distance(point) >= clearance - 1e-3
                });
                assert_eq!(layout.clear_at(point, clearance), brute_clear);
            }
        }
        let mut replay = app.world().resource::<ReplayRes>().0.clone();
        let fog = FogView::default();
        let placed =
            |replay: &Replay| crate::agents::drawn_unpushed(replay, &fog, 0, 10.0, false).unwrap();
        let installed = placed(&replay);
        let before = revision(&replay);
        publish(&replay, None);
        assert!(inputs(&replay).is_none() && revision(&replay) > before);
        assert_ne!(placed(&replay), installed);
        assert_eq!(placed(&replay), placed(&replay.clone()));
        publish(&replay, Some(layout));
        assert!(inputs(&replay).is_some());
        assert_eq!(placed(&replay), installed);
        replay.reset_keeping_tables();
        assert!(inputs(&replay).is_none());
    }
}
