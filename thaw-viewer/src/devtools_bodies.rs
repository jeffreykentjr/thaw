//! Which drawn bodies are inside each other, measured on the frame's own
//! meshes.
//!
//! With `THAW_BODIES=OUT.jsonl`, each frame of a `--clip` writes one line:
//! every visible scientist, creature and carried load with its size as posed,
//! and every pair where one is inside another, inside a building, crystal,
//! rock, plant or piece of equipment, or under the ground. Nothing here uses
//! a radius or a recorded position. The triangles are the ones the frame
//! drew, skinned with the frame's own bones.
//!
//! A sample of one body's surface is inside another when, looking out from
//! it up and to four sides, it leaves the other's surface more often than it
//! enters it. That holds for closed shells that run through each other, and
//! for a rock with no underside, and does not hold under an open leaf. The
//! depth is how far the deepest such sample is from open air by the shortest of
//! those five ways, in world units (a suit is 18.6 tall). Plates and spines
//! set into a body do not make it look shallower.

use std::collections::HashMap;
use std::io::Write;

use bevy::mesh::VertexAttributeValues;
use bevy::mesh::skinning::{SkinnedMesh, SkinnedMeshInverseBindposes};
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;
use serde_json::json;

use crate::art::iso_world::{IsoAgent, IsoFauna, IsoFaunaModel, PrimaryTerrain};

/// A triangle with an edge longer than this is sampled inside as well.
const SPACING: f32 = 0.8;
/// Side of a cell in the triangle lookup, in world units.
const CELL: f32 = 1.0;
/// Shallower than this is touching.
const TOUCH: f32 = 0.15;

#[derive(Clone, Copy, Debug, PartialEq)]
struct Bounds {
    low: Vec3,
    high: Vec3,
}

impl Bounds {
    const EMPTY: Self = Self {
        low: Vec3::MAX,
        high: Vec3::MIN,
    };

    fn add(&mut self, p: Vec3) {
        self.low = self.low.min(p);
        self.high = self.high.max(p);
    }

    fn overlap(self, other: Self) -> Option<Self> {
        let both = Self {
            low: self.low.max(other.low),
            high: self.high.min(other.high),
        };
        both.low.cmple(both.high).all().then_some(both)
    }

    fn holds(&self, p: Vec3) -> bool {
        p.cmpge(self.low).all() && p.cmple(self.high).all()
    }

    /// Whether the segment passes through.
    fn crossed(&self, from: Vec3, to: Vec3) -> bool {
        let inverse = (to - from).recip();
        let (a, b) = ((self.low - from) * inverse, (self.high - from) * inverse);
        a.min(b).max_element().max(0.0) <= a.max(b).min_element().min(1.0)
    }
}

/// World triangles of one body, looked up along each axis.
#[derive(Clone)]
pub(crate) struct Shape {
    points: Vec<Vec3>,
    faces: Vec<[u32; 3]>,
    bounds: Bounds,
    /// For x, y and z: the faces over each cell of the plane across it.
    cells: std::sync::OnceLock<[Cells; 3]>,
}

#[derive(Clone)]
struct Cells {
    low: IVec2,
    size: IVec2,
    faces: Vec<Vec<u32>>,
}

/// The two coordinates across `axis`.
fn across(p: Vec3, axis: usize) -> Vec2 {
    match axis {
        0 => Vec2::new(p.y, p.z),
        1 => Vec2::new(p.z, p.x),
        _ => Vec2::new(p.x, p.y),
    }
}

impl Shape {
    pub(crate) fn new(points: Vec<Vec3>, faces: Vec<[u32; 3]>) -> Self {
        let mut bounds = Bounds::EMPTY;
        points.iter().for_each(|p| bounds.add(*p));
        Self {
            points,
            faces,
            bounds,
            cells: std::sync::OnceLock::new(),
        }
    }

    fn append(&mut self, other: Shape) {
        let base = self.points.len() as u32;
        self.points.extend(other.points);
        self.faces
            .extend(other.faces.iter().map(|f| f.map(|i| i + base)));
        if other.bounds != Bounds::EMPTY {
            self.bounds.add(other.bounds.low);
            self.bounds.add(other.bounds.high);
        }
        self.cells = std::sync::OnceLock::new();
    }

    fn corners(&self, face: u32) -> [Vec3; 3] {
        self.faces[face as usize].map(|i| self.points[i as usize])
    }

    fn cells(&self) -> &[Cells; 3] {
        self.cells.get_or_init(|| {
            [0, 1, 2].map(|axis| {
                let low = (across(self.bounds.low, axis) / CELL).floor().as_ivec2();
                let size =
                    (across(self.bounds.high, axis) / CELL).floor().as_ivec2() - low + IVec2::ONE;
                let mut faces = vec![Vec::new(); (size.x.max(0) * size.y.max(0)) as usize];
                for face in 0..self.faces.len() as u32 {
                    let [a, b, c] = self.corners(face).map(|p| across(p, axis));
                    let from = (a.min(b).min(c) / CELL).floor().as_ivec2() - low;
                    let to = (a.max(b).max(c) / CELL).floor().as_ivec2() - low;
                    for y in from.y..=to.y {
                        for x in from.x..=to.x {
                            faces[(y * size.x + x) as usize].push(face);
                        }
                    }
                }
                Cells { low, size, faces }
            })
        })
    }

    /// Where the line through `p` along `axis` crosses the surface: how far
    /// ahead (behind is negative), and 1 where the high side is outside.
    fn crossings(&self, p: Vec3, axis: usize, out: &mut Vec<(f32, i32)>) {
        out.clear();
        let cells = &self.cells()[axis];
        let q = across(p, axis);
        let cell = (q / CELL).floor().as_ivec2() - cells.low;
        if cell.cmplt(IVec2::ZERO).any() || cell.cmpge(cells.size).any() {
            return;
        }
        for &face in &cells.faces[(cell.y * cells.size.x + cell.x) as usize] {
            let corners = self.corners(face);
            let [a, b, c] = corners.map(|v| across(v, axis));
            let area = (b - a).perp_dot(c - a);
            if area == 0.0 {
                continue;
            }
            // Each shared edge belongs to one of its two faces.
            let side = |u: Vec2, v: Vec2| {
                let (first, last, sign) = if (u.x, u.y) < (v.x, v.y) {
                    (u, v, 1.0)
                } else {
                    (v, u, -1.0)
                };
                let s = (last - first).perp_dot(q - first);
                (if s >= 0.0 { sign } else { -sign }, s.abs())
            };
            let [ab, bc, ca] = [side(a, b), side(b, c), side(c, a)];
            if ab.0 != bc.0 || bc.0 != ca.0 {
                continue;
            }
            let total = ab.1 + bc.1 + ca.1;
            if total <= 0.0 {
                continue;
            }
            let height =
                (corners[0][axis] * bc.1 + corners[1][axis] * ca.1 + corners[2][axis] * ab.1)
                    / total;
            // Counterclockwise across an axis faces its high side.
            out.push((height - p[axis], if area > 0.0 { 1 } else { -1 }));
        }
        out.sort_unstable_by(|a, b| a.0.total_cmp(&b.0));
    }

    /// The distance to open air from `p` toward the high (`up`) or low side
    /// of a line's crossings, or None from outside.
    fn way_out(line: &[(f32, i32)], up: bool) -> Option<f32> {
        // How many shells `p` is in, by what the line leaves on that side.
        let ahead = |c: &&(f32, i32)| (c.0 > 0.0) == up;
        let sign = if up { 1 } else { -1 };
        let mut within: i32 = line.iter().filter(ahead).map(|c| c.1 * sign).sum();
        if within <= 0 {
            return None;
        }
        let mut leave = |c: &(f32, i32)| {
            within -= c.1 * sign;
            (within <= 0).then_some(c.0.abs())
        };
        if up {
            line.iter().filter(ahead).find_map(&mut leave)
        } else {
            line.iter().rev().filter(ahead).find_map(&mut leave)
        }
    }

    /// Shortest way to open air along any axis, or None from outside.
    fn inside(&self, p: Vec3, line: &mut Vec<(f32, i32)>) -> Option<f32> {
        if !self.bounds.holds(p) {
            return None;
        }
        self.crossings(p, 1, line);
        let mut least = Self::way_out(line, true)?;
        // A closed prop can sit just above a point. Open bottoms on scenery
        // supply no lower crossing, so retain the other distances there.
        if let Some(down) = Self::way_out(line, false) {
            least = least.min(down);
        }
        for axis in [0, 2] {
            self.crossings(p, axis, line);
            for up in [true, false] {
                least = least.min(Self::way_out(line, up)?);
            }
        }
        Some(least)
    }

    /// How far under this sheet of ground `p` is, straight up.
    fn buried(&self, p: Vec3, line: &mut Vec<(f32, i32)>) -> Option<f32> {
        self.crossings(p, 1, line);
        Self::way_out(line, true)
    }

    /// Points on this surface within `room`, close enough together that a
    /// horn cannot pass between them.
    fn samples(&self, room: Bounds) -> Vec<Vec3> {
        let mut out: Vec<Vec3> = Vec::new();
        for face in 0..self.faces.len() as u32 {
            let [a, b, c] = self.corners(face);
            let mut face = Bounds::EMPTY;
            [a, b, c].iter().for_each(|p| face.add(*p));
            if face.overlap(room).is_none() {
                continue;
            }
            let longest = a.distance(b).max(b.distance(c)).max(c.distance(a));
            let n = ((longest / SPACING).ceil() as i32).clamp(1, 64);
            for i in 0..=n {
                for j in 0..=n - i {
                    let p = a + (b - a) * (i as f32 / n as f32) + (c - a) * (j as f32 / n as f32);
                    if room.holds(p) {
                        out.push(p);
                    }
                }
            }
        }
        out.sort_unstable_by(|a, b| {
            (a.x, a.y, a.z)
                .partial_cmp(&(b.x, b.y, b.z))
                .unwrap_or(std::cmp::Ordering::Equal)
        });
        out.dedup();
        out
    }

    /// Whether anything of this body is between `eye` and just short of `p`.
    fn hides(&self, eye: Vec3, p: Vec3) -> bool {
        let to = p + (eye - p).normalize_or_zero() * 0.6;
        if !self.bounds.crossed(eye, to) {
            return false;
        }
        let way = to - eye;
        (0..self.faces.len() as u32).any(|face| {
            let [a, b, c] = self.corners(face);
            let (e1, e2) = (b - a, c - a);
            let h = way.cross(e2);
            let det = e1.dot(h);
            if det.abs() < 1e-9 {
                return false;
            }
            let s = (eye - a) / det;
            let u = s.dot(h);
            let q = s.cross(e1);
            let v = way.dot(q);
            let t = e2.dot(q);
            u >= 0.0 && v >= 0.0 && u + v <= 1.0 && (0.0..1.0).contains(&t)
        })
    }
}

/// Where two bodies are in each other.
#[derive(Clone, Debug, PartialEq)]
pub(crate) struct Hit {
    pub(crate) depth: f32,
    pub(crate) at: Vec3,
    /// Samples inside, both ways.
    count: usize,
    /// Points along the line where one surface goes into the other.
    seam: Vec<Vec3>,
}

fn collect(mut inside: Vec<(f32, Vec3)>, seam: Vec<Vec3>) -> Option<Hit> {
    inside.sort_unstable_by(|a, b| a.0.total_cmp(&b.0));
    let &(depth, at) = inside.last()?;
    let step = seam.len().div_ceil(80).max(1);
    (depth > TOUCH).then(|| Hit {
        depth,
        at,
        count: inside.len(),
        seam: seam.into_iter().step_by(step).collect(),
    })
}

/// The middles of `body`'s faces, in `room`, with corners both inside and
/// outside the other body.
fn seam(body: &Shape, room: Bounds, mut inside: impl FnMut(Vec3) -> bool) -> Vec<Vec3> {
    let mut known: HashMap<u32, bool> = HashMap::new();
    let mut out = Vec::new();
    for (index, face) in body.faces.iter().enumerate() {
        let corners = body.corners(index as u32);
        let mut bounds = Bounds::EMPTY;
        corners.iter().for_each(|p| bounds.add(*p));
        if bounds.overlap(room).is_none() {
            continue;
        }
        let [a, b, c] =
            [0, 1, 2].map(|k| *known.entry(face[k]).or_insert_with(|| inside(corners[k])));
        if a != b || b != c {
            out.push((corners[0] + corners[1] + corners[2]) / 3.0);
        }
    }
    out
}

pub(crate) fn overlap(a: &Shape, b: &Shape) -> Option<Hit> {
    let room = a.bounds.overlap(b.bounds)?;
    let (mut inside, mut line, mut edge) = (Vec::new(), Vec::new(), Vec::new());
    for (from, into) in [(a, b), (b, a)] {
        for p in from.samples(room) {
            inside.extend(into.inside(p, &mut line).map(|depth| (depth, p)));
        }
        edge.extend(seam(from, room, |p| into.inside(p, &mut line).is_some()));
    }
    collect(inside, edge)
}

fn under(body: &Shape, ground: &Shape) -> Option<Hit> {
    let mut line = Vec::new();
    let inside: Vec<_> = body
        .samples(body.bounds)
        .into_iter()
        .filter_map(|p| Some((ground.buried(p, &mut line)?, p)))
        .collect();
    let edge = seam(body, body.bounds, |p| ground.buried(p, &mut line).is_some());
    collect(inside, edge)
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
enum Kind {
    Scientist(usize),
    Load(usize),
    Creature(usize),
    Scenery(Entity),
}

struct Body {
    name: String,
    kind: Kind,
    solid: f32,
    root: GlobalTransform,
    shape: Shape,
}

/// The world triangles of one mesh, posed by its bones if it has any.
fn posed(
    mesh: &Mesh,
    at: &GlobalTransform,
    skin: Option<(&SkinnedMesh, &SkinnedMeshInverseBindposes)>,
    joints: &Query<&GlobalTransform>,
) -> Option<Shape> {
    let points = mesh
        .try_attribute(Mesh::ATTRIBUTE_POSITION)
        .ok()?
        .as_float3()?;
    let faces: Vec<u32> = match mesh.try_indices_option().ok()? {
        Some(indices) => indices.iter().map(|i| i as u32).collect(),
        None => (0..points.len() as u32).collect(),
    };
    let world: Vec<Vec3> = if let Some((skin, binds)) = skin {
        let bones: Vec<Mat4> = skin
            .joints
            .iter()
            .zip(binds.iter())
            .map(|(joint, bind)| Some(joints.get(*joint).ok()?.to_matrix() * *bind))
            .collect::<Option<_>>()?;
        let VertexAttributeValues::Uint16x4(index) =
            mesh.try_attribute(Mesh::ATTRIBUTE_JOINT_INDEX).ok()?
        else {
            return None;
        };
        let VertexAttributeValues::Float32x4(weight) =
            mesh.try_attribute(Mesh::ATTRIBUTE_JOINT_WEIGHT).ok()?
        else {
            return None;
        };
        points
            .iter()
            .zip(index.iter().zip(weight))
            .map(|(p, (index, weight))| {
                let p = Vec3::from(*p);
                (0..4)
                    .map(|k| bones[index[k] as usize].transform_point3(p) * weight[k])
                    .sum()
            })
            .collect()
    } else {
        points
            .iter()
            .map(|p| at.transform_point((*p).into()))
            .collect()
    };
    // A mirrored transform turns every face inside out.
    let flip = skin.is_none() && at.to_matrix().determinant() < 0.0;
    let faces = faces
        .as_chunks::<3>()
        .0
        .iter()
        .map(|f| {
            if flip {
                [f[0], f[2], f[1]]
            } else {
                [f[0], f[1], f[2]]
            }
        })
        .collect();
    Some(Shape::new(world, faces))
}

/// Things drawn but not solid.
fn passes_through(asset: &str) -> bool {
    asset.contains("fog") || asset.contains("mist")
}

#[derive(Default)]
pub(super) struct Log {
    frames: u32,
    file: Option<std::io::BufWriter<std::fs::File>>,
    /// Scenery stands still: its posed triangles, by entity and place.
    still: HashMap<Entity, (GlobalTransform, Shape)>,
    unread: std::collections::HashSet<String>,
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(super) fn log_bodies(
    state: Res<super::ClipState>,
    pb: Res<crate::playback::Playback>,
    replay: Res<crate::replay::ReplayRes>,
    rig: Option<Res<crate::camera::CameraRig>>,
    camera: Query<(&Camera, &GlobalTransform), With<crate::camera::IsoCamera>>,
    meshes: Res<Assets<Mesh>>,
    binds: Res<Assets<SkinnedMeshInverseBindposes>>,
    server: Res<AssetServer>,
    parts: Query<(
        Entity,
        &Mesh3d,
        &GlobalTransform,
        &InheritedVisibility,
        Option<&SkinnedMesh>,
        Has<PrimaryTerrain>,
    )>,
    parents: Query<&ChildOf>,
    scenes: Query<&WorldAssetRoot>,
    (agents, creatures, models, hands): (
        Query<(&IsoAgent, &crate::art::presence::Solid)>,
        Query<(&IsoFauna, &crate::art::presence::Solid)>,
        Query<&IsoFaunaModel>,
        Query<(), With<crate::ego::ViewModel>>,
    ),
    transforms: Query<&GlobalTransform>,
    mut log: Local<Log>,
) {
    let Some(path) = std::env::var_os("THAW_BODIES") else {
        return;
    };
    if log.frames >= state.requested {
        return;
    }
    log.frames = state.requested;
    let Ok((view, eye)) = camera.single() else {
        return;
    };
    let mut bodies: HashMap<Kind, Body> = HashMap::new();
    let mut scenery: HashMap<Entity, (String, Vec<Entity>)> = HashMap::new();
    let mut ground: Option<Entity> = None;
    for (entity, mesh, at, visible, skin, terrain) in &parts {
        if !visible.get() {
            continue;
        }
        if terrain {
            ground = Some(entity);
            continue;
        }
        let up: Vec<Entity> = std::iter::once(entity)
            .chain(parents.iter_ancestors(entity))
            .collect();
        let Some((scene, asset)) = up.iter().find_map(|e| {
            let asset = server.get_path(scenes.get(*e).ok()?.0.id())?;
            Some((*e, asset.path().file_stem()?.to_string_lossy().into_owned()))
        }) else {
            continue;
        };
        if up.iter().any(|e| hands.contains(*e)) || passes_through(&asset) {
            continue;
        }
        let owner = up
            .iter()
            .find_map(|e| agents.get(*e).ok().map(|(a, s)| (a.index(), s.0, *e)));
        let creature = up
            .iter()
            .find_map(|e| creatures.get(*e).ok().map(|(f, s)| (f.index(), s.0, *e)));
        let short = asset.trim_start_matches("thaw_");
        let (kind, name, solid, root) = if let Some((k, solid, root)) = owner {
            if short == "cargo" {
                (Kind::Load(k), format!("load {k}"), solid, root)
            } else if short.starts_with("scientist") {
                (Kind::Scientist(k), format!("scientist {k}"), solid, root)
            } else {
                (Kind::Load(k), format!("{short} of {k}"), solid, root)
            }
        } else if let Some((slot, solid, root)) = creature {
            let kind = up
                .iter()
                .find_map(|e| models.get(*e).ok())
                .map_or(short, |m| m.kind());
            let id = replay
                .try_frame(pb.tick)
                .and_then(|f| f.fauna.get(slot))
                .map_or(slot as u32, |f| f.id);
            (Kind::Creature(slot), format!("{kind} {id}"), solid, root)
        } else {
            let entry = scenery
                .entry(scene)
                .or_insert_with(|| (short.to_owned(), Vec::new()));
            entry.1.push(entity);
            continue;
        };
        if solid < 0.02 {
            continue;
        }
        let skin = skin.and_then(|s| Some((s, binds.get(&s.inverse_bindposes)?)));
        let Some(shape) = meshes
            .get(&mesh.0)
            .and_then(|m| posed(m, at, skin, &transforms))
        else {
            log.unread.insert(name);
            continue;
        };
        bodies
            .entry(kind)
            .or_insert_with(|| Body {
                name,
                kind,
                solid,
                root: transforms.get(root).copied().unwrap_or_default(),
                shape: Shape::new(Vec::new(), Vec::new()),
            })
            .shape
            .append(shape);
    }
    let mut still = std::mem::take(&mut log.still);
    let mut fixed: Vec<Body> = Vec::new();
    let movers = bodies.values().fold(Bounds::EMPTY, |mut b, body| {
        b.add(body.shape.bounds.low);
        b.add(body.shape.bounds.high);
        b
    });
    let mut names = Vec::new();
    for (scene, (name, entities)) in &scenery {
        let place = transforms.get(*scene).copied().unwrap_or_default();
        let known = still.get(scene).is_some_and(|(at, _)| *at == place);
        if !known {
            let mut whole = Shape::new(Vec::new(), Vec::new());
            for entity in entities {
                let Ok((_, mesh, at, _, _, _)) = parts.get(*entity) else {
                    continue;
                };
                match meshes
                    .get(&mesh.0)
                    .and_then(|m| posed(m, at, None, &transforms))
                {
                    Some(shape) => whole.append(shape),
                    None => {
                        log.unread.insert(name.clone());
                    }
                }
            }
            still.insert(*scene, (place, whole));
        }
        let shape = &still[scene].1;
        let at = place.translation();
        names.push(format!("{name} {:.0},{:.0}", at.x, at.z));
        if shape.bounds.overlap(movers).is_some() {
            fixed.push(Body {
                name: names.last().unwrap().clone(),
                kind: Kind::Scenery(*scene),
                solid: 1.0,
                root: place,
                shape: shape.clone(),
            });
        }
    }
    if let Some(entity) = ground
        && !still.contains_key(&entity)
        && let Ok((_, mesh, at, _, _, _)) = parts.get(entity)
        && let Some(shape) = meshes
            .get(&mesh.0)
            .and_then(|m| posed(m, at, None, &transforms))
    {
        still.insert(entity, (*at, shape));
    }
    let mut movers: Vec<Body> = bodies.into_values().collect();
    movers.sort_unstable_by_key(|b| b.kind);
    // How much of the seam the picture shows, and how far across the picture
    // that part reaches, as a share of its height.
    let seen = |hit: &Hit| {
        let (looking, eye) = (eye, eye.translation());
        let aspect = view.logical_viewport_size().map_or(1.0, |s| s.x / s.y);
        let shown = hit.seam.iter().filter_map(|p| {
            let n = view.world_to_ndc(looking, *p)?;
            (n.x.abs() < 1.0
                && n.y.abs() < 1.0
                && (0.0..1.0).contains(&n.z)
                && !movers.iter().chain(&fixed).any(|b| b.shape.hides(eye, *p)))
            .then_some(Vec2::new(n.x * aspect, n.y) * 0.5)
        });
        let (mut count, mut low, mut high) = (0, Vec2::MAX, Vec2::MIN);
        for p in shown {
            count += 1;
            low = low.min(p);
            high = high.max(p);
        }
        let share = count as f32 / hit.seam.len().max(1) as f32;
        (share, if count > 0 { low.distance(high) } else { 0.0 })
    };
    let tall = |hit: &Hit| {
        // The depth as a share of the picture's height, seen from the side.
        let side = eye.up() * hit.depth;
        let ndc = |p| view.world_to_ndc(eye, p);
        ndc(hit.at)
            .zip(ndc(hit.at + side))
            .map_or(0.0, |(a, b)| (b.y - a.y).abs() * 0.5)
    };
    let record = |a: &Body, b: &str, solid: f32, hit: Hit| {
        let (seen, span) = seen(&hit);
        json!({
            "a": a.name, "b": b, "depth": hit.depth, "at": hit.at.to_array(),
            "samples": hit.count, "seen": seen, "span": span, "tall": tall(&hit),
            "solid": a.solid.min(solid),
        })
    };
    let sheet = ground.and_then(|e| still.get(&e)).map(|(_, shape)| shape);
    let mut pairs: Vec<(usize, Option<&Body>)> = Vec::new();
    for (i, a) in movers.iter().enumerate() {
        let others = movers[i + 1..].iter().chain(&fixed);
        pairs.extend(
            others
                .filter(|b| a.shape.bounds.overlap(b.shape.bounds).is_some())
                .map(|b| (i, Some(b))),
        );
        if !matches!(a.kind, Kind::Load(_)) {
            pairs.push((i, None));
        }
    }
    let next = std::sync::atomic::AtomicUsize::new(0);
    let found = std::sync::Mutex::new(Vec::new());
    std::thread::scope(|scope| {
        for _ in 0..8 {
            scope.spawn(|| {
                while let Some(&(i, b)) =
                    pairs.get(next.fetch_add(1, std::sync::atomic::Ordering::Relaxed))
                {
                    let a = &movers[i];
                    let (hit, name, solid) = match b {
                        Some(b) => (overlap(&a.shape, &b.shape), b.name.as_str(), b.solid),
                        None => (sheet.and_then(|s| under(&a.shape, s)), "ground", 1.0),
                    };
                    if let Some(hit) = hit {
                        let line = record(a, name, solid, hit);
                        found.lock().unwrap().push(line);
                    }
                }
            });
        }
    });
    let mut hits = found.into_inner().unwrap();
    hits.sort_by_key(|h: &serde_json::Value| (h["a"].to_string(), h["b"].to_string()));
    let ego = rig.as_ref().is_some_and(|r| r.mode.is_ego());
    if ego {
        for b in movers.iter().chain(&fixed) {
            if let Some(depth) = b.shape.inside(eye.translation(), &mut Vec::new()) {
                hits.push(json!({"a": "the player's eyes", "b": b.name,
                    "depth": depth,
                    "at": eye.translation().to_array(), "samples": 1, "seen": 1.0, "span": 1.0,
                    "tall": 1.0, "solid": b.solid}));
            }
        }
    }
    let sizes: Vec<_> = movers
        .iter()
        .map(|b| {
            let (_, turn, at) = b.root.to_scale_rotation_translation();
            let back = turn.inverse();
            let mut size = Bounds::EMPTY;
            b.shape
                .points
                .iter()
                .for_each(|p| size.add(back * (*p - at)));
            json!({"name": b.name, "at": at.to_array(), "low": size.low.to_array(),
                "high": size.high.to_array(), "faces": b.shape.faces.len(), "solid": b.solid})
        })
        .collect();
    let line = json!({"frame": log.frames - 1, "tick": pb.tick,
        "camera": rig.map(|r| format!("{:?}", r.mode)), "bodies": sizes, "hits": hits,
        "ground": ground.is_some_and(|e| still.contains_key(&e)),
        "scenery": (log.frames == 1).then_some(names), "unread": log.unread});
    log.still = still;
    let file = log.file.get_or_insert_with(|| {
        std::io::BufWriter::new(std::fs::File::create(path).expect("THAW_BODIES cannot be written"))
    });
    writeln!(file, "{line}").expect("THAW_BODIES cannot be written");
    file.flush().expect("THAW_BODIES cannot be written");
}

#[cfg(test)]
mod tests {
    use super::*;

    fn cube(at: Vec3, half: Vec3) -> Shape {
        let mesh = Mesh::from(Cuboid { half_size: half });
        let points = mesh
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .unwrap()
            .as_float3()
            .unwrap();
        let faces: Vec<u32> = mesh.indices().unwrap().iter().map(|i| i as u32).collect();
        Shape::new(
            points.iter().map(|p| Vec3::from(*p) + at).collect(),
            faces.chunks(3).map(|f| [f[0], f[1], f[2]]).collect(),
        )
    }

    #[test]
    fn a_box_inside_another_reports_how_far_in_it_is() {
        let a = cube(Vec3::ZERO, Vec3::splat(5.0));
        for by in [1.0, 3.0] {
            let hit = overlap(&a, &cube(Vec3::X * (10.0 - by), Vec3::splat(5.0))).unwrap();
            assert!((hit.depth - by).abs() < 0.05, "{by}: {}", hit.depth);
        }
        assert_eq!(overlap(&a, &cube(Vec3::X * 10.1, Vec3::splat(5.0))), None);
    }

    #[test]
    fn a_point_just_inside_the_bottom_is_close_to_open_air() {
        let body = cube(Vec3::ZERO, Vec3::splat(5.0));
        for axis in [Vec3::X, Vec3::Y, Vec3::Z] {
            for side in [-1.0, 1.0] {
                let point = axis * (4.75 * side);
                let depth = body.inside(point, &mut Vec::new()).unwrap();
                assert!((depth - 0.25).abs() < 1e-4, "{point}: {depth}");
            }
        }
    }

    #[test]
    fn a_thin_spike_through_a_wide_side_is_found() {
        let wall = cube(Vec3::ZERO, Vec3::splat(20.0));
        let spike = cube(Vec3::new(21.3, 3.3, 1.7), Vec3::new(4.0, 0.1, 0.1));
        let hit = overlap(&wall, &spike).unwrap();
        assert!((hit.depth - 2.7).abs() < 0.1, "{}", hit.depth);
    }

    #[test]
    fn two_shells_through_each_other_count_as_one_body() {
        let mut both = cube(Vec3::ZERO, Vec3::splat(3.0));
        both.append(cube(Vec3::X * 2.0, Vec3::splat(3.0)));
        for x in [-2.0, 1.0, 4.0] {
            assert!(
                both.inside(Vec3::new(x, 0.1, 0.2), &mut Vec::new())
                    .is_some()
            );
        }
        let at = |x| both.inside(Vec3::new(x, 0.1, 0.2), &mut Vec::new());
        assert_eq!(at(5.2), None);
        // The side of one box inside the other is not a way out.
        assert!((at(1.0).unwrap() - 2.8).abs() < 1e-3);
    }

    #[test]
    fn an_open_underside_is_solid_and_a_leaf_is_not() {
        let mut rock = cube(Vec3::ZERO, Vec3::splat(5.0));
        let points = rock.points.clone();
        rock.faces
            .retain(|f| !f.iter().all(|i| points[*i as usize].y < -4.0));
        assert_eq!(rock.faces.len(), 10);
        let line = &mut Vec::new();
        assert!(rock.inside(Vec3::new(0.3, -2.0, 0.4), line).is_some());
        let leaf = Shape::new(
            vec![
                Vec3::new(-5.0, 3.0, -5.0),
                Vec3::new(0.0, 3.0, 5.0),
                Vec3::new(5.0, 3.0, -5.0),
            ],
            vec![[0, 1, 2]],
        );
        assert_eq!(leaf.inside(Vec3::ZERO, line), None);
        assert_eq!(leaf.buried(Vec3::ZERO, line), Some(3.0));
    }

    #[test]
    fn a_body_in_front_hides_the_seam() {
        let wall = cube(Vec3::ZERO, Vec3::new(1.0, 5.0, 5.0));
        let eye = Vec3::new(20.0, 0.3, 0.2);
        assert!(wall.hides(eye, Vec3::new(-10.0, 0.0, 0.0)));
        assert!(!wall.hides(eye, Vec3::new(1.0, 0.0, 0.0)));
        assert!(!wall.hides(eye, Vec3::new(-10.0, 30.0, 0.0)));
    }
}
