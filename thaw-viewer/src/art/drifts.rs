//! Snow over a trail that has been shut. A trail the view has seen open and
//! then sees shut on frozen ground lies under a drift from one end to the
//! other, so the brown line is gone from every camera. The drift blows in
//! from the station outward and is dug out the same way.
//!
//! Its shape is hashed from the trail and its height from the playhead, so
//! pausing and seeking draw the same snow.

use std::any::Any;
use std::collections::HashMap;

use bevy::asset::RenderAssetUsages;
use bevy::camera::visibility::RenderLayers;
use bevy::light::NotShadowCaster;
use bevy::mesh::{Indices, PrimitiveTopology};
use bevy::prelude::*;
use bevy::render::render_resource::{Extent3d, TextureDimension, TextureFormat};

use super::fieldworks::{ARM_HEIGHT, PIVOT_DISTANCE};
use super::installed_terrain;
use super::iso_horizon::FrozenTerrain;
use super::iso_routes::{road_center, road_side};
use super::iso_surface::visible_ground_height;
use super::iso_thermal_material::{
    ATTRIBUTE_SPLAT_A, ATTRIBUTE_SPLAT_B, LAYER_SNOW, ThermalTerrainMaterial,
};
use super::iso_world::IsoRouteMaterials;
use super::presentation;
use crate::camera::CameraRig;
use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, ReplayRes};
use crate::seat::SeatFrames;

/// Ticks the snow takes to cover a trail, or to clear.
const SPAN: f32 = 45.0;
/// How much of the trail is on the move at once.
const FRONT: f32 = 0.35;
/// Half the width the drift may reach, and the vertex spacing along and
/// across the trail.
const REACH: f32 = 24.0;
const ALONG: f32 = 1.5;
const ACROSS: f32 = 1.2;
/// The snow stops short of the station's buildings and of a site's work.
const YARD: f32 = 52.0;
const SITE: f32 = 30.0;
/// Fresh snow's color over the old snow's.
const FRESH: f32 = 1.3;

/// What the view last saw happen to a trail's snow.
#[derive(Clone, Copy, PartialEq)]
enum Snow {
    Fell,
    Cleared,
    /// Water took the trail.
    Gone,
}

/// When each trail has been snowed in, as the view saw it.
#[derive(Clone, Default)]
struct Snowed {
    /// The first tick each trail was seen open. A crossing that starts locked
    /// is no drift.
    opened: HashMap<u32, u64>,
    trails: HashMap<u32, ChangeList<Snow>>,
}

impl DerivedTable for Snowed {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, frame: &Frame) {
        for route in frame.routes.iter().flatten() {
            if route.ok {
                self.opened.entry(route.id).or_insert(frame.tick);
            }
            let frozen = matches!(route.terrain.as_str(), "" | "frozen");
            let last = (self.trails.get(&route.id)).and_then(|h| h.at(frame.tick).copied());
            let next = match (route.ok, last) {
                (false, _) if frozen && self.opened.contains_key(&route.id) => Snow::Fell,
                (true, Some(Snow::Fell)) => Snow::Cleared,
                (false, Some(_)) => Snow::Gone,
                _ => continue,
            };
            self.trails
                .entry(route.id)
                .or_default()
                .set(frame.tick, next);
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        self.opened.retain(|_, first| *first < tick);
        self.trails.retain(|_, history| {
            history.truncate_from(tick);
            !history.is_empty()
        });
    }

    fn clear(&mut self) {
        *self = Self::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Snowed>();
}

/// A drift on the move or at rest: how far the front has run along the trail,
/// and whether it brings the snow or takes it.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Cover {
    front: f32,
    falling: bool,
}

impl Cover {
    /// The share of its full depth the snow has at `along`, 0 at the station
    /// end and 1 at the far end.
    fn at(self, along: f32) -> f32 {
        let run = self.front * (1.0 + FRONT);
        let done = smooth((run - along) / FRONT);
        if self.falling { done } else { 1.0 - done }
    }
}

/// The snow on a trail at `tick`, or None when it is bare. `seen` tells
/// whether the view had the trail in sight at a tick: a change it did not
/// watch is found already done.
fn cover(replay: &ReplayRes, id: u32, tick: f32, seen: impl Fn(f32) -> bool) -> Option<Cover> {
    let now = replay.try_frame(tick)?.tick;
    let history = replay.table::<Snowed>()?.trails.get(&id)?;
    let falling = match history.at(now)? {
        Snow::Fell => true,
        Snow::Cleared => false,
        Snow::Gone => return None,
    };
    let since = history.since(now)?;
    let before = replay.frames[..replay.frames.partition_point(|f| f.tick < since)].last();
    let front = if before.is_some_and(|f| seen(f.tick as f32)) {
        ((tick - since as f32) / SPAN).clamp(0.0, 1.0)
    } else {
        1.0
    };
    (falling || front < 1.0).then_some(Cover { front, falling })
}

fn smooth(t: f32) -> f32 {
    let t = t.clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

fn hash(x: i32, y: i32, salt: u32) -> f32 {
    let mut h = (x as u32).wrapping_mul(0x9e37_79b9)
        ^ (y as u32).wrapping_mul(0x7feb_352d)
        ^ salt.wrapping_mul(0x846c_a68b);
    h ^= h >> 16;
    h = h.wrapping_mul(0x7feb_352d);
    h ^= h >> 15;
    (h & 0xffff) as f32 / 65536.0
}

fn noise(p: Vec2, salt: u32) -> f32 {
    let cell = p.floor();
    let f = p - cell;
    let (x, y) = (cell.x as i32, cell.y as i32);
    let (u, v) = (smooth(f.x), smooth(f.y));
    let top = hash(x, y, salt).lerp(hash(x + 1, y, salt), u);
    let low = hash(x, y + 1, salt).lerp(hash(x + 1, y + 1, salt), u);
    top.lerp(low, v)
}

/// Depth of settled snow `along` units down a trail and `side` units off its
/// middle, and how much of the drift is there at all.
fn drift(along: f32, side: f32, length: f32, ends: [f32; 2], salt: u32) -> (f32, f32) {
    // Wind rows lie across the trail at a slant, unevenly spaced and of
    // uneven size, steep on the lee side.
    let bend = noise(Vec2::new(along / 37.0, side / 11.0), salt + 1);
    let place = (along + side * 0.6) / 27.0 + 1.3 * bend;
    let (index, row) = (place.floor() as i32, place.fract());
    let size = 0.15 + 0.85 * hash(index, 1, salt + 2);
    let crest = size * smooth(row / 0.7) * (1.0 - smooth((row - 0.7) / 0.3));
    // The big rows trail off well to the side.
    let half = side.signum() * 3.0;
    let edge = 11.0 + 6.0 * noise(Vec2::new(along / 12.0, half), salt) + 6.0 * crest * bend;
    let across = 1.0 - smooth((side.abs() - (edge - 10.0)) / 10.0);
    // The ends thin out raggedly.
    let ragged = 8.0 * noise(Vec2::new(side / 6.0, along / 14.0), salt + 4);
    let start = smooth((along - ends[0] - ragged) / 20.0);
    let end = smooth((length - ends[1] - along - ragged) / 20.0);
    let grain = 0.5 * noise(Vec2::new(along / 4.0, side / 3.0), salt + 3);
    // Shallow at the barrier, which stays in sight.
    let barrier = 1.0 - 0.65 * (-((along - length * 0.5) / 11.0).powi(2)).exp();
    // And low at both ends, so it does not stop as a wall.
    let run = (along - ends[0]).min(length - ends[1] - along);
    let taper = 0.35 + 0.65 * smooth(run / 45.0);
    let depth = (3.0 + 6.0 * crest) * barrier * taper + grain;
    (depth, across * start * end)
}

/// The barrier across the middle of a trail (`fieldworks`), whose arms swing
/// up from their pivots when the trail opens.
struct Gate {
    middle: Vec2,
    road: Vec2,
    /// The height of each arm's hinge.
    hinges: [f32; 2],
}

/// The arm's own depth, its sign and the crew's hands under it.
const ARM_ROOM: f32 = 3.6;
/// How far from the barrier the snow is held down, and where it is let go.
const DUG: f32 = 16.0;
const DEEP: f32 = 42.0;

impl Gate {
    fn new(a: Vec2, b: Vec2, height: impl Fn(Vec2) -> f32) -> Self {
        let middle = a.lerp(b, 0.5);
        let road = (b - a).normalize_or(Vec2::X);
        let side = Vec2::new(-road.y, road.x) * PIVOT_DISTANCE;
        Self {
            middle,
            road,
            hinges: [middle - side, middle + side].map(|p| height(p) + ARM_HEIGHT),
        }
    }

    /// `depth` of snow at `ground`, no deeper than leaves the arms free to
    /// swing and in sight from along the trail.
    fn under(&self, ground: Vec3, depth: f32) -> f32 {
        let q = ground.xz() - self.middle;
        let along = q.dot(self.road).abs();
        let across = q.dot(Vec2::new(-self.road.y, self.road.x));
        let t = (across / PIVOT_DISTANCE * 0.5 + 0.5).clamp(0.0, 1.0);
        let arm = self.hinges[0].lerp(self.hinges[1], t);
        let room = (arm - ARM_ROOM - ground.y).max(0.4);
        let free = smooth((along - DUG) / (DEEP - DUG));
        depth.min(room).lerp(depth, free)
    }
}

/// One trail's drift, resting on the ground it was laid over.
struct Bed {
    row: usize,
    /// The ground under each vertex.
    ground: Vec<Vec3>,
    /// Depth, presence and place along the trail of each vertex.
    snow: Vec<(f32, f32, f32)>,
}

impl Bed {
    fn lay(
        a: Vec2,
        b: Vec2,
        index: usize,
        ends: [f32; 2],
        from_b: bool,
        height: impl Fn(Vec2) -> f32,
    ) -> Self {
        let length = a.distance(b);
        let salt = index as f32 * 2.19 + 0.73;
        let rows = (length / ALONG).ceil() as usize + 1;
        let row = (2.0 * REACH / ACROSS).ceil() as usize + 1;
        let gate = Gate::new(a, b, &height);
        let mut ground = Vec::with_capacity(rows * row);
        let mut snow = Vec::with_capacity(rows * row);
        for i in 0..rows {
            let t = i as f32 / (rows - 1) as f32;
            let (center, side) = (road_center(a, b, t, salt), road_side(a, b, t, salt));
            for k in 0..row {
                let off = k as f32 * ACROSS - REACH;
                let p = center + side * off;
                let (depth, share) = drift(t * length, off, length, ends, index as u32);
                let at = Vec3::new(p.x, height(p), p.y);
                ground.push(at);
                snow.push((
                    gate.under(at, depth),
                    share,
                    if from_b { 1.0 - t } else { t },
                ));
            }
        }
        Self { row, ground, snow }
    }

    /// How much of its settled depth each vertex has, and where it lies.
    fn raise(&self, cover: Cover) -> (Vec<f32>, Vec<Vec3>) {
        let shares: Vec<f32> = self
            .snow
            .iter()
            // Thin snow goes first, so none is left behind in islands.
            .map(|&(_, share, along)| (share + cover.at(along) - 1.0).max(0.0))
            .collect();
        // The rim runs under the ground, so the drift has no open edge.
        let points: Vec<Vec3> = (self.ground.iter().zip(&self.snow).zip(&shares))
            .map(|((at, &(depth, ..)), &share)| {
                at + Vec3::Y * (depth * share - 1.0 * (1.0 - smooth(share / 0.12)))
            })
            .collect();
        (shares, points)
    }

    /// The shut trail's red line, on top of the snow that hides the one on
    /// the trail.
    fn line(&self, cover: Cover) -> Mesh {
        let (shares, points) = self.raise(cover);
        // The two columns either side of the trail's own line.
        let left = ((REACH + 1.8) / ACROSS) as usize;
        let mut positions = Vec::new();
        let mut indices = Vec::new();
        for i in 0..points.len() / self.row - 1 {
            let corners = [i, i + 1].map(|i| i * self.row + left);
            if corners.iter().any(|&v| shares[v].min(shares[v + 1]) < 0.05) {
                continue;
            }
            let first = positions.len() as u32;
            for v in corners {
                positions.extend(
                    [0.2, 0.8]
                        .map(|t| (points[v].lerp(points[v + 1], t) + Vec3::Y * 0.3).to_array()),
                );
            }
            indices.extend([0, 1, 2, 1, 3, 2].map(|n| first + n));
        }
        let normals = vec![[0.0f32, 1.0, 0.0]; positions.len()];
        Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::RENDER_WORLD,
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
        .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
        .with_inserted_indices(Indices::U32(indices))
    }

    fn mesh(&self, cover: Cover) -> Mesh {
        let (shares, points) = self.raise(cover);
        let rows = points.len() / self.row;
        let at = |i: usize, k: usize| points[i * self.row + k];
        let mut normals = Vec::with_capacity(points.len());
        for i in 0..rows {
            for k in 0..self.row {
                let along = at((i + 1).min(rows - 1), k) - at(i.saturating_sub(1), k);
                let across = at(i, (k + 1).min(self.row - 1)) - at(i, k.saturating_sub(1));
                let n = along.cross(across).normalize_or(Vec3::Y);
                // Softened, since the terrain draws steep ground as rock.
                let n = (n * n.y.signum()).lerp(Vec3::Y, 0.35).normalize();
                normals.push(n.to_array());
            }
        }
        let mut indices = Vec::new();
        for i in 0..rows - 1 {
            for k in 0..self.row - 1 {
                let [p, q] = [i * self.row + k, (i + 1) * self.row + k];
                if [p, p + 1, q, q + 1].iter().all(|&v| shares[v] <= 0.0) {
                    continue;
                }
                let up = (points[q] - points[p]).cross(points[p + 1] - points[p]).y > 0.0;
                let [p, q, r, s] = [p, p + 1, q, q + 1].map(|v| v as u32);
                indices.extend(if up {
                    [p, r, q, q, r, s]
                } else {
                    [p, q, r, q, s, r]
                });
            }
        }
        Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::RENDER_WORLD,
        )
        .with_inserted_attribute(
            Mesh::ATTRIBUTE_POSITION,
            points.iter().map(|p| p.to_array()).collect::<Vec<_>>(),
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
        .with_inserted_attribute(
            Mesh::ATTRIBUTE_COLOR,
            vec![[0.0f32, 0.0, 0.0, 1.0]; points.len()],
        )
        .with_inserted_attribute(
            ATTRIBUTE_SPLAT_A,
            vec![[0.0f32, 0.0, 1.0, 0.0]; points.len()],
        )
        .with_inserted_attribute(
            ATTRIBUTE_SPLAT_B,
            vec![[0.0f32, 0.0, 0.0, 1.0]; points.len()],
        )
        .with_inserted_indices(Indices::U32(indices))
    }
}

/// The terrain paints each trail's tread by its distance map. This one puts
/// every point out of reach, so no tread shows on top of the snow.
fn far_from_trails() -> Image {
    Image::new_fill(
        Extent3d::default(),
        TextureDimension::D2,
        &[255],
        TextureFormat::R8Unorm,
        RenderAssetUsages::RENDER_WORLD,
    )
}

/// The snow over one trail.
#[derive(Component)]
pub(super) struct Drift {
    route: u32,
    cover: Cover,
    /// Its red line, or the snow itself.
    line: bool,
}

#[derive(Default)]
pub(super) struct Laid {
    /// The ground the beds were laid on: the replay's generation, the terrain
    /// installed, and the regions the view knows.
    source: (u64, u64, Vec<u32>),
    beds: HashMap<u32, Bed>,
    /// The scene's snow and the copy of it with no trail.
    snow: Option<(
        AssetId<ThermalTerrainMaterial>,
        Handle<ThermalTerrainMaterial>,
    )>,
}

/// Draw the snow the view knows of at the playhead.
#[allow(clippy::too_many_arguments)]
pub(super) fn update(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    seats: Option<Res<SeatFrames>>,
    mut meshes: ResMut<Assets<Mesh>>,
    terrain: Option<Res<FrozenTerrain>>,
    mut materials: ResMut<Assets<ThermalTerrainMaterial>>,
    mut images: ResMut<Assets<Image>>,
    lines: Option<Res<IsoRouteMaterials>>,
    rig: Res<CameraRig>,
    mut drawn: Query<(Entity, &mut Drift, &mut Mesh3d, &mut Visibility)>,
    mut laid: Local<Laid>,
) {
    let mut wanted: HashMap<u32, (usize, Cover)> = HashMap::new();
    let view = crate::worldstate::View::new(&replay, seats.as_deref(), &fog);
    for (index, route) in replay.map.routes.iter().enumerate() {
        let Some(id) = route.id else { continue };
        // A seat's frames hold what it last saw of each trail. A
        // spectator's focus shows a trail only from a zone in sight.
        let near = |t| {
            !fog.on
                || replay.map.zones.iter().any(|z| {
                    let zone = Vec2::new(z.x, z.y);
                    [route.a, route.b]
                        .iter()
                        .any(|end| zone.distance_squared(Vec2::from(*end)) < 0.1)
                        && view.zone_seen_at(z.id, t)
                })
        };
        let seen = |t| match seats.as_deref() {
            Some(frames) => frames.at(t).is_some_and(|s| s.routes_seen.contains(&id)),
            None => near(t),
        };
        if (seats.is_some() || near(playback.tick))
            && let Some(cover) = cover(&replay, id, playback.tick, seen)
        {
            wanted.insert(id, (index, cover));
        }
    }
    if wanted.is_empty() && drawn.is_empty() {
        return;
    }
    // Ground the view comes to know can change shape, so snow is laid again.
    let regions = presentation::known_resource_regions(&replay, &fog);
    let source = (
        replay.generation,
        installed_terrain::revision(&replay),
        regions.iter().map(|r| r.zone).collect(),
    );
    let moved = laid.source != source;
    if moved {
        laid.source = source;
        laid.beds.clear();
    }
    let mut there = Vec::new();
    // At eye height the line is a band across the view, and the snow says it.
    let line_shows = if rig.mode.is_ego() {
        Visibility::Hidden
    } else {
        Visibility::Inherited
    };
    for (entity, mut drift, mut mesh, mut visibility) in &mut drawn {
        if drift.line {
            visibility.set_if_neq(line_shows);
        }
        let Some(&(_, cover)) = wanted.get(&drift.route).filter(|_| !moved) else {
            commands.entity(entity).despawn();
            continue;
        };
        there.push(drift.route);
        if cover != drift.cover
            && let Some(bed) = laid.beds.get(&drift.route)
        {
            mesh.0 = meshes.add(if drift.line {
                bed.line(cover)
            } else {
                bed.mesh(cover)
            });
            drift.cover = cover;
        }
    }
    wanted.retain(|id, _| !there.contains(id));
    let Some(terrain) = terrain.filter(|_| !wanted.is_empty()) else {
        return;
    };
    let source = terrain.0.id();
    if laid.snow.as_ref().is_none_or(|(id, _)| *id != source) {
        let Some(mut snow) = materials.get(source).cloned() else {
            return;
        };
        snow.extension.route_distance = images.add(far_from_trails());
        let look = &mut snow.extension.uniform.look;
        // All snow, so no rock shows on its steep side.
        look.slope_edge.x = -2.0;
        look.slope_edge.y = -1.5;
        // Fresh snow is paler than the field it lies on.
        let tint = &mut look.tint[LAYER_SNOW];
        *tint = (tint.truncate() * FRESH).extend(tint.w);
        laid.snow = Some((source, materials.add(snow)));
    }
    let Some((_, snow)) = laid.snow.clone() else {
        return;
    };
    let camp = replay.map.zones.iter().find(|z| z.is_outpost);
    for (id, (index, cover)) in wanted {
        let route = &replay.map.routes[index];
        let [a, b] = [Vec2::from(route.a), Vec2::from(route.b)];
        if a.distance(b) < YARD + SITE + 30.0 {
            continue;
        }
        let home =
            |end: Vec2| camp.is_some_and(|c| end.distance_squared(Vec2::new(c.x, c.y)) < 0.1);
        let ends = [a, b].map(|end| if home(end) { YARD } else { SITE });
        let bed = laid.beds.entry(id).or_insert_with(|| {
            Bed::lay(a, b, index, ends, home(b), |p| {
                visible_ground_height(p, &regions, &replay)
            })
        });
        let [mesh, red] = [bed.mesh(cover), bed.line(cover)].map(|m| meshes.add(m));
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            Drift {
                route: id,
                cover,
                line: false,
            },
            Mesh3d(mesh),
            MeshMaterial3d(snow.clone()),
            Visibility::Inherited,
            NotShadowCaster,
            RenderLayers::layer(0),
            Transform::default(),
        ));
        // The trail's own line, so both change color together.
        let Some((_, red_paint)) = (lines.iter())
            .flat_map(|l| &l.0)
            .find(|(of, _)| *of == Some(id))
        else {
            continue;
        };
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            Drift {
                route: id,
                cover,
                line: true,
            },
            Mesh3d(red),
            MeshMaterial3d(red_paint.clone()),
            line_shows,
            NotShadowCaster,
            RenderLayers::layer(0),
            Transform::default(),
        ));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Replay, RouteFrame};

    /// Snow over a trail that crosses rolling ground lies clear of the arms
    /// from shut to open.
    #[test]
    fn the_barrier_swings_clear_of_the_snow() {
        for index in 0..24 {
            let turn = index as f32 * 0.7;
            let ground =
                |p: Vec2| 4.0 * (p.x * 0.05 + turn).sin() * (p.y * 0.07).cos() + 0.12 * (p.x - p.y);
            let b = Vec2::from_angle(turn) * 210.0;
            let bed = Bed::lay(Vec2::ZERO, b, index, [YARD, SITE], false, ground);
            let (_, snow) = bed.raise(Cover {
                front: 1.0,
                falling: true,
            });
            let middle = b * 0.5;
            let road = b.normalize();
            let side = Vec2::new(-road.y, road.x);
            let hinges = [-1.0, 1.0].map(|way| {
                let p = middle + side * way * PIVOT_DISTANCE;
                Vec3::new(p.x, ground(p) + ARM_HEIGHT, p.y)
            });
            let near: Vec<_> = snow
                .iter()
                .filter(|p| (p.xz() - middle).dot(road).abs() < 3.0)
                .collect();
            assert!(near.len() > 40);
            for p in near {
                let t = (p.xz() - middle).dot(side) / PIVOT_DISTANCE * 0.5 + 0.5;
                if !(0.0..=1.0).contains(&t) {
                    continue;
                }
                let arm = hinges[0].y.lerp(hinges[1].y, t);
                // The crown of the ground itself may be this high.
                let bare = ground(p.xz()) + 0.5;
                assert!(p.y <= (arm - 1.5).max(bare), "{index}: {p} under {arm}");
            }
        }
    }

    fn seen(tick: u64, ok: bool, terrain: &str) -> Frame {
        Frame {
            tick,
            routes: Some(vec![RouteFrame {
                id: 2,
                ok,
                terrain: terrain.into(),
            }]),
            ..default()
        }
    }

    fn played(frames: Vec<Frame>) -> ReplayRes {
        let mut replay = ReplayRes(Replay {
            frames,
            ..default()
        });
        replay.register::<Snowed>();
        replay
    }

    #[test]
    fn a_trail_that_shuts_is_buried_and_clears_when_it_opens() {
        let replay = played(vec![
            seen(0, true, "frozen"),
            seen(100, false, "frozen"),
            seen(400, true, "frozen"),
        ]);
        let depth = |tick, along| cover(&replay, 2, tick, |_| true).map_or(0.0, |c| c.at(along));
        assert_eq!(cover(&replay, 2, 99.0, |_| true), None);
        // The snow comes from the station end.
        assert!(depth(115.0, 0.0) > depth(115.0, 0.8));
        for along in [0.0, 0.5, 1.0] {
            assert_eq!(depth(100.0 + SPAN, along), 1.0);
            assert_eq!(depth(399.0, along), 1.0);
        }
        // And is cleared from it.
        assert!(depth(415.0, 0.0) < depth(415.0, 0.8));
        assert_eq!(cover(&replay, 2, 400.0 + SPAN, |_| true), None);
    }

    #[test]
    fn a_locked_crossing_and_a_flood_are_not_snow() {
        let locked = played(vec![seen(0, false, "frozen"), seen(50, false, "frozen")]);
        assert_eq!(cover(&locked, 2, 60.0, |_| true), None);
        let flooded = played(vec![seen(0, true, "frozen"), seen(50, false, "flooded")]);
        assert_eq!(cover(&flooded, 2, 60.0, |_| true), None);
    }

    #[test]
    fn a_flood_takes_the_snow_at_once_and_leaves_none_to_clear() {
        let replay = played(vec![
            seen(0, true, "frozen"),
            seen(50, false, "frozen"),
            seen(200, false, "flooded"),
            seen(300, true, "frozen"),
        ]);
        let at = |tick| cover(&replay, 2, tick, |_| true);
        assert!(at(199.0).is_some());
        assert_eq!(at(200.0), None);
        assert_eq!(at(301.0), None);
    }

    #[test]
    fn snow_that_fell_out_of_sight_is_found_lying() {
        let replay = played(vec![
            seen(0, true, "frozen"),
            seen(100, false, "frozen"),
            seen(400, true, "frozen"),
        ]);
        let found = cover(&replay, 2, 100.0, |_| false).unwrap();
        assert_eq!((found.at(0.0), found.at(1.0)), (1.0, 1.0));
        assert_eq!(cover(&replay, 2, 400.0, |_| false), None);
    }

    #[test]
    fn a_rewind_forgets_the_snow() {
        let mut table = Snowed::default();
        for frame in [seen(0, true, "frozen"), seen(100, false, "frozen")] {
            table.push(&EpisodeInfo::default(), &MapData::default(), &frame);
        }
        table.truncate_from(100);
        assert!(table.trails.is_empty());
        assert!(table.opened.contains_key(&2));
        table.truncate_from(0);
        assert!(table.opened.is_empty());
    }

    #[test]
    fn settled_snow_hides_the_whole_tread_and_leaves_no_open_edge() {
        let (a, b) = (Vec2::ZERO, Vec2::new(210.0, -160.0));
        let dip = |p: Vec2| 3.0 * (p.x * 0.05).sin() - 3.0;
        let bed = Bed::lay(a, b, 2, [YARD, SITE], false, dip);
        let length = a.distance(b);
        let points = bed.mesh(Cover {
            front: 1.0,
            falling: true,
        });
        let points = points
            .attribute(Mesh::ATTRIBUTE_POSITION)
            .and_then(|v| v.as_float3())
            .unwrap();
        for (i, row) in points.chunks(bed.row).enumerate() {
            let along = i as f32 / (points.len() / bed.row - 1) as f32 * length;
            // Measured from where the point is, not from what the bed holds.
            let above = |point: &[f32; 3]| point[1] - dip(Vec2::new(point[0], point[2]));
            for edge in [&row[0], &row[bed.row - 1]] {
                assert!((above(edge) + 1.0).abs() < 1e-3, "open edge at {along}");
            }
            if along < YARD + 20.0 || along > length - SITE - 20.0 {
                continue;
            }
            for (k, point) in row.iter().enumerate() {
                if (k as f32 * ACROSS - REACH).abs() < 4.5 {
                    assert!(above(point) > 0.4, "bare at {along}: {point:?}");
                }
            }
        }
    }

    #[test]
    fn every_snowed_trail_keeps_moving_when_the_known_ground_changes() {
        let both = |tick, two: bool, three: bool| Frame {
            tick,
            routes: Some(
                [(2, two), (3, three)]
                    .map(|(id, ok)| RouteFrame {
                        id,
                        ok,
                        terrain: "frozen".into(),
                    })
                    .into(),
            ),
            ..default()
        };
        let mut replay = played(vec![
            both(0, true, true),
            both(100, false, true),
            both(200, false, false),
            both(300, true, false),
        ]);
        let trail = |id, b| crate::replay::Route {
            id: Some(id),
            a: (0.0, 0.0).into(),
            b,
            length: None,
        };
        replay.map.routes = vec![trail(2, (260.0, 0.0).into()), trail(3, (0.0, 260.0).into())];
        let mut terrain = Assets::<ThermalTerrainMaterial>::default();
        let image = Handle::<Image>::default();
        let frozen = terrain.add(ThermalTerrainMaterial {
            base: default(),
            extension: super::super::iso_thermal_material::ThermalExtension {
                layers_albedo: image.clone(),
                layers_normal: image.clone(),
                macro_noise: image.clone(),
                route_distance: image.clone(),
                coastal_face: image,
                uniform: default(),
            },
        });
        let mut app = App::new();
        app.insert_resource(replay)
            .insert_resource(Playback {
                tick: 150.0,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .init_resource::<FogView>()
            .init_resource::<CameraRig>()
            .init_resource::<Assets<Mesh>>()
            .init_resource::<Assets<Image>>()
            .insert_resource(terrain)
            .insert_resource(FrozenTerrain(frozen))
            .insert_resource(IsoRouteMaterials(vec![
                (Some(2), default()),
                (Some(3), default()),
            ]))
            .add_systems(Update, update);
        let fronts = |app: &mut App| {
            let mut drifts: Vec<_> = (app.world_mut().query::<&Drift>())
                .iter(app.world())
                .map(|d| (d.route, d.line, d.cover.front, d.cover.falling))
                .collect();
            drifts.sort_by_key(|d| (d.0, d.1));
            drifts
        };
        app.update();
        assert_eq!(
            fronts(&mut app),
            [(2, false, 1.0, true), (2, true, 1.0, true)]
        );
        // The ground changes while the first drift lies there.
        let before: Vec<_> = (app.world_mut().query_filtered::<Entity, With<Drift>>())
            .iter(app.world())
            .collect();
        installed_terrain::redraw(&mut app.world_mut().resource_mut::<ReplayRes>());
        app.world_mut().resource_mut::<Playback>().tick = 250.0;
        app.update();
        // Laid again on the new ground.
        assert!(
            before
                .iter()
                .all(|e| app.world().get::<Drift>(*e).is_none())
        );
        let now = fronts(&mut app);
        assert_eq!(now.len(), 4, "{now:?}");
        // Halfway through clearing, the first moves and the second lies still.
        app.world_mut().resource_mut::<Playback>().tick = 300.0 + SPAN / 2.0;
        app.update();
        let now = fronts(&mut app);
        assert_eq!(now[0], (2, false, 0.5, false));
        assert_eq!(now[1], (2, true, 0.5, false));
        assert_eq!(now[2], (3, false, 1.0, true));
        app.world_mut().resource_mut::<Playback>().tick = 300.0 + SPAN;
        app.update();
        assert_eq!(fronts(&mut app).len(), 2);
    }
}
