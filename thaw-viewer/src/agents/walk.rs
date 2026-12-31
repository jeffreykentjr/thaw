//! Footpaths for the bundled station and authored resource sites. Interpolate
//! distance *along* a clear path. Easing world coordinates after detouring can
//! cut straight through a corner, even when every waypoint clears the wall.

use std::{
    cell::RefCell,
    collections::{BTreeSet, HashMap, VecDeque},
    sync::Arc,
};

use bevy::prelude::*;

use crate::{
    art::{
        iso_geothermal_site as rock, iso_resource_site as crystal, iso_transect, places::Solids,
        presentation, regions, station_layout::Layout,
    },
    ego::{STATION_HAB, STATION_SOLIDS},
    overlay_fog::{FogState, FogView},
    replay::Replay,
};

// Leave room for the suit, swinging arms and pack.
const MARGIN: f32 = super::HAB_CLEARANCE - STATION_HAB;

#[derive(Clone, Copy, Debug, PartialEq)]
enum Solid {
    Disc { at: Vec2, radius: f32 },
    Box { at: Vec2, axis: Vec2, half: Vec2 },
}

fn fraction(a: Vec2, b: Vec2, p: Vec2) -> f32 {
    let d = b - a;
    ((p - a).dot(d) / d.length_squared().max(1e-8)).clamp(0., 1.)
}

impl Solid {
    /// The nearest point just outside, to one inside.
    fn edge(self, p: Vec2) -> Vec2 {
        const OUT: f32 = 0.01;
        match self {
            Self::Disc { at, radius } => {
                at + (p - at).try_normalize().unwrap_or(Vec2::X) * (radius + OUT)
            }
            Self::Box { at, axis, half } => {
                let mut local = Vec2::new(axis.dot(p - at), axis.perp_dot(p - at));
                let gap = half - local.abs();
                if gap.x < gap.y {
                    local.x = (half.x + OUT).copysign(local.x);
                } else {
                    local.y = (half.y + OUT).copysign(local.y);
                }
                at + axis.rotate(local)
            }
        }
    }

    fn hit(self, a: Vec2, b: Vec2) -> bool {
        match self {
            Self::Disc { at, radius } => {
                at.distance_squared(a.lerp(b, fraction(a, b, at))) < radius * radius
            }
            Self::Box { at, axis, half } => {
                // Separating axes of a segment and an oriented rectangle.
                let local = |p: Vec2| Vec2::new(axis.dot(p - at), axis.perp_dot(p - at));
                let a = local(a);
                let b = local(b);
                let n = (b - a).perp();
                a.min(b).cmplt(half).all()
                    && a.max(b).cmpgt(-half).all()
                    && n.dot(a).abs() <= n.abs().dot(half)
            }
        }
    }

    fn corners(self, points: &mut Vec<Vec2>) {
        match self {
            Self::Disc { at, radius } => {
                // Circumscribe the disk so even adjacent chords clear it.
                let r = (radius + 0.45) / (std::f32::consts::PI / 16.).cos();
                for k in 0..16 {
                    points.push(at + Vec2::from_angle(k as f32 * std::f32::consts::TAU / 16.) * r);
                }
            }
            Self::Box { at, axis, half } => {
                let corner = half + Vec2::splat(3.);
                for x in [-corner.x, corner.x] {
                    for y in [-corner.y, corner.y] {
                        points.push(at + axis.rotate(Vec2::new(x, y)));
                    }
                }
            }
        }
    }
}

fn clear(solids: &[Solid], a: Vec2, b: Vec2) -> bool {
    !solids.iter().any(|s| s.hit(a, b))
}

/// Keep spread and passing steps on the same side of the obstacle as the
/// footpath. A nearest-face correction can switch sides through a wall.
fn carry(solids: &[Solid], from: Vec2, step: Vec2) -> Vec2 {
    if step == Vec2::ZERO || clear(solids, from, from + step) {
        return from + step;
    }
    let (mut lo, mut hi) = (0., 1.);
    for _ in 0..12 {
        let t = (lo + hi) * 0.5;
        if clear(solids, from, from + step * t) {
            lo = t;
        } else {
            hi = t;
        }
    }
    from + step * lo
}

/// Where a short `step` off the path at `from` ends, moved out to the edge of
/// a solid it would end in. `carry` cuts a step short the moment a corner
/// comes between, and a walker would jump back onto the path.
fn beside(solids: &[Solid], from: Vec2, step: Vec2) -> Vec2 {
    let mut end = from + step;
    for _ in 0..4 {
        let Some(solid) = solids.iter().find(|s| s.hit(end, end)) else {
            return end;
        };
        end = solid.edge(end);
    }
    carry(solids, from, step)
}

fn obstacles(replay: &Replay, fog: &FogView, camp: Vec2, a: Vec2, b: Vec2) -> Vec<Solid> {
    let mut solids = vec![Solid::Disc {
        at: camp,
        radius: super::HAB_CLEARANCE,
    }];
    for (lo, hi) in STATION_SOLIDS {
        let lo = Vec2::from_array(lo);
        let hi = Vec2::from_array(hi);
        solids.push(Solid::Box {
            at: camp + (lo + hi) * 0.5,
            axis: Vec2::X,
            half: (hi - lo) * 0.5 + Vec2::splat(MARGIN),
        });
    }
    for node in &replay.map.resources {
        if (fog.on
            && fog
                .node(node.id)
                .is_none_or(|n| n.state != FogState::InView))
            || !regions::region_known(fog, node.zone_id)
            || presentation::replaces_resource(&node.resource_type)
        {
            continue;
        }
        let solid = match node.resource_type.as_str() {
            "cryo_crystal" => {
                crystal::placement(replay, node, |_| 0., false).map(|p| Solid::Disc {
                    at: p.translation.xz(),
                    radius: 19.4 * p.scale.x + MARGIN,
                })
            }
            "geothermal_ore" => rock::rock_placement(replay, node.zone_id, |_| 0.).map(|p| {
                let along = rock::ROCKS_ALONG;
                let out = rock::ROCKS_OUT;
                let lo = Vec2::new(along.0, out.0);
                let hi = Vec2::new(along.1, out.1);
                let axis = (p.rotation * Vec3::X).xz();
                Solid::Box {
                    at: p.translation.xz() + axis.rotate((lo + hi) * 0.5),
                    axis,
                    half: (hi - lo) * 0.5 + Vec2::splat(MARGIN),
                }
            }),
            "xenoflora_sample" => {
                rock::colony_placement(replay, node, |_| 0.).map(|p| Solid::Disc {
                    at: p.translation.xz(),
                    radius: 5.9 + MARGIN,
                })
            }
            _ => None,
        };
        if let Some(s) = solid {
            let (Solid::Disc { at, .. } | Solid::Box { at, .. }) = s;
            // Include both shoulders of the walk, including a detour around
            // an entire module, without routing through every distant zone.
            if at.distance_squared(a.lerp(b, fraction(a, b, at))) < 70. * 70.
                && !solids.contains(&s)
            {
                solids.push(s);
            }
        }
    }
    solids
}

struct Course {
    a: Vec2,
    b: Vec2,
    solids: Vec<Solid>,
    /// Everything else on the map, looked up where the walk comes near it.
    walls: Arc<Solids>,
}

impl PartialEq for Course {
    fn eq(&self, other: &Self) -> bool {
        (self.a, self.b) == (other.a, other.b)
            && Arc::ptr_eq(&self.walls, &other.walls)
            && self.solids == other.solids
    }
}

/// Half a suit across the way it walks, and a little air.
const BODY: f32 = 5.;

/// Room to kneel and dig at the end of a road, with both arms out.
const DIG: f32 = 9.4;

/// The drawn scenery a walk from `a` to `b` would brush.
fn walls(walls: &Solids, a: Vec2, b: Vec2) -> impl Iterator<Item = Solid> {
    walls
        .along(a, b, BODY)
        .into_iter()
        .map(|(at, r)| Solid::Disc {
            at,
            radius: r + BODY,
        })
}

// Reuse the visibility graph result across frames and body/heading samples.
// The key is the actual endpoints and visible geometry, never a replay ID,
// playhead or prior body position. A rewind has the same result as a seek.
type Paths = VecDeque<(Course, Arc<[Vec2]>)>;
thread_local! {
    static PATHS: RefCell<Paths> = const { RefCell::new(VecDeque::new()) };
}

/// `path` with its corners rounded.
fn bent(path: &[Vec2], clear: impl Fn(Vec2, Vec2) -> bool) -> Arc<[Vec2]> {
    // Round an approach only if every new chord still clears the solids.
    let mut rounded = vec![path[0]];
    for triple in path.windows(3) {
        let (a, b, c) = (triple[0], triple[1], triple[2]);
        // Try a broad, tangent turn first. Leave part of each edge for
        // the next bend, and tighten this one until all chords fit.
        let trim = (a.distance(b).min(b.distance(c)) * 0.49).min(36.);
        let mut added = false;
        for ratio in [1., 0.8, 0.6, 0.4, 0.25, 0.125] {
            let enter = b + (a - b).normalize_or_zero() * trim * ratio;
            let leave = b + (c - b).normalize_or_zero() * trim * ratio;
            let bend: [Vec2; 17] = std::array::from_fn(|i| {
                let t = i as f32 / 16.;
                enter.lerp(b, t).lerp(b.lerp(leave, t), t)
            });
            if bend.windows(2).all(|w| clear(w[0], w[1])) {
                rounded.extend(bend);
                added = true;
                break;
            }
        }
        if !added {
            rounded.push(b);
        }
    }
    rounded.push(*path.last().unwrap());
    rounded.into()
}

impl Course {
    /// The way round the authored solids first, then round whatever else the
    /// walk found so far would brush, until it brushes nothing.
    fn path(&self) -> Arc<[Vec2]> {
        let mut solids = self.solids.clone();
        // Out in the field every road into a site ends on the same open spot.
        if solids.is_empty()
            && let (Some(a), Some(b)) = (self.nearest(self.a), self.nearest(self.b))
            && (a, b) != (self.a, self.b)
        {
            let walls = self.walls.clone();
            return Course {
                a,
                b,
                solids,
                walls,
            }
            .path();
        }
        let mut path = self.round(&solids);
        let mut open = false;
        for _ in 0..8 {
            let known = solids.len();
            for pair in path.windows(2) {
                for wall in walls(&self.walls, pair[0], pair[1]) {
                    if !solids.contains(&wall) {
                        solids.push(wall);
                    }
                }
            }
            if solids.len() == known {
                open = path.len() > 1;
                break;
            }
            path = self.round(&solids);
        }
        // Tall growth is a thicket of small parts, too many to go round one
        // by one. Feel the way past it over the ground.
        if !open && let Some(way) = self.thread() {
            return way;
        }
        path
    }

    /// The nearest place to `p` where a suit has room to work.
    fn nearest(&self, p: Vec2) -> Option<Vec2> {
        (0..40)
            .flat_map(|ring| {
                let spokes = if ring == 0 { 1 } else { 32 };
                (0..spokes).map(move |k| {
                    let way = Vec2::from_angle(k as f32 * std::f32::consts::TAU / 32.);
                    p + way * ring as f32
                })
            })
            .find(|q| clear(&self.solids, *q, *q) && self.walls.along(*q, *q, DIG).is_empty())
    }

    fn free(&self, a: Vec2, b: Vec2) -> bool {
        clear(&self.solids, a, b) && walls(&self.walls, a, b).next().is_none()
    }

    /// The shortest way over open ground on a grid laid from the start, drawn
    /// tight. None when there is no way within reach.
    fn thread(&self) -> Option<Arc<[Vec2]>> {
        const CELL: f32 = 2.5;
        const TRIED: usize = 30_000;
        let (from, to) = (self.nearest(self.a)?, self.nearest(self.b)?);
        let place = |c: IVec2| from + c.as_vec2() * CELL;
        let left = |c: IVec2| (place(c).distance(to) * 100.) as u32;
        let mut open = BTreeSet::from([(left(IVec2::ZERO), 0u32, 0, 0)]);
        let mut best = HashMap::from([(IVec2::ZERO, (0u32, IVec2::ZERO))]);
        let mut end = None;
        while let Some((_, walked, x, y)) = open.pop_first() {
            let here = IVec2::new(x, y);
            if best[&here].0 < walked {
                continue;
            }
            let at = place(here);
            if at.distance(to) < CELL * 1.5 && self.free(at, to) {
                end = Some(here);
                break;
            }
            if best.len() > TRIED {
                return None;
            }
            for (dx, dy) in [
                (1, 0),
                (0, 1),
                (-1, 0),
                (0, -1),
                (1, 1),
                (-1, 1),
                (-1, -1),
                (1, -1),
            ] {
                let next = here + IVec2::new(dx, dy);
                let there = place(next);
                let walked = walked + (at.distance(there) * 100.) as u32;
                if best.get(&next).is_some_and(|(w, _)| *w <= walked) || !self.free(at, there) {
                    continue;
                }
                best.insert(next, (walked, here));
                open.insert((walked + left(next), walked, next.x, next.y));
            }
        }
        let mut cursor = end?;
        let mut way = vec![to, place(cursor)];
        while cursor != IVec2::ZERO {
            cursor = best[&cursor].1;
            way.push(place(cursor));
        }
        way.reverse();
        // Drop each corner the next one can be reached without.
        let mut tight = vec![way[0]];
        let mut at = 0;
        while at + 1 < way.len() {
            let next = (at + 1..way.len())
                .rev()
                .find(|k| self.free(way[at], way[*k]))
                .unwrap_or(at + 1);
            tight.push(way[next]);
            at = next;
        }
        Some(bent(&tight, |a, b| self.free(a, b)))
    }

    fn round(&self, solids: &[Solid]) -> Arc<[Vec2]> {
        let clear = |a, b| clear(solids, a, b);
        let (a, b) = (self.a, self.b);
        if clear(a, b) {
            return Arc::from([a, b]);
        }
        let mut points = vec![a, b];
        for solid in solids {
            solid.corners(&mut points);
        }
        // Some generated maps place a zone center under an outbuilding.
        // All incident roads use the same nearest open stance at that end.
        for i in 0..2 {
            if !clear(points[i], points[i]) {
                let origin = points[i];
                if let Some(stance) = points[2..]
                    .iter()
                    .copied()
                    .filter(|p| clear(*p, *p))
                    .min_by(|p, q| {
                        p.distance_squared(origin)
                            .total_cmp(&q.distance_squared(origin))
                    })
                {
                    points[i] = stance;
                }
            }
        }
        let Some(path) = Layout::visibility_path(&points, clear) else {
            return Arc::from([points[0]]);
        };
        bent(&path, clear)
    }

    fn sample(self, t: f32, offset: Vec2) -> Vec2 {
        PATHS.with_borrow_mut(|cache| {
            let index = cache
                .iter()
                .position(|(course, _)| *course == self)
                .unwrap_or_else(|| {
                    let path = self.path();
                    if cache.len() >= 32 {
                        cache.pop_front();
                    }
                    cache.push_back((self, path));
                    cache.len() - 1
                });
            let (course, path) = &cache[index];
            let total: f32 = path.windows(2).map(|w| w[0].distance(w[1])).sum();
            let mut left = total * t;
            for w in path.windows(2) {
                let len = w[0].distance(w[1]);
                if left < len {
                    return course.beside(w[0].lerp(w[1], left / len), offset);
                }
                left -= len;
            }
            course.beside(*path.last().unwrap(), offset)
        })
    }

    fn beside(&self, at: Vec2, offset: Vec2) -> Vec2 {
        let mut solids = self.solids.clone();
        solids.extend(walls(&self.walls, at, at + offset));
        beside(&solids, at, offset)
    }
}

/// Read progress on the public road from the already eased body track.
/// The seat's trailing window remains causal. No hidden route intent or
/// future scientist position participates in choosing an approach.
pub(crate) fn position(
    replay: &Replay,
    fog: &FogView,
    agent: usize,
    p: Vec2,
    spread: Vec2,
) -> Option<Vec2> {
    let station = replay.map.zones.iter().find(|z| z.is_outpost)?;
    if !regions::region_known(fog, station.id) {
        return None;
    }
    let camp = Vec2::new(station.x, station.y);
    let (a, b, t, delta) = replay
        .map
        .routes
        .iter()
        .filter_map(|r| {
            let a = Vec2::from_array(r.a);
            let b = Vec2::from_array(r.b);
            let t = fraction(a, b, p);
            let delta = p - a.lerp(b, t);
            (a != b && delta.length_squared() < 16. * 16.).then_some((a, b, t, delta))
        })
        .min_by(|l, r| l.3.length_squared().total_cmp(&r.3.length_squared()))?;
    let stand = |at: Vec2| {
        if at.distance_squared(camp) < 1e-4 {
            super::compact_apron_position(replay, agent, camp)
        } else {
            at
        }
    };
    let (a, b) = (stand(a), stand(b));
    let mut solids = obstacles(replay, fog, camp, a, b);
    // Teammates wait on the other stands. Go round them too, whether or not
    // one is there now: a path that changed as they came and went would jump.
    let own = super::compact_apron_position(replay, agent, camp);
    if a == own || b == own {
        solids.extend(
            (0..replay.episode.agent_count.min(super::STANDS))
                .map(|k| super::compact_apron_position(replay, k, camp))
                .filter(|at| at.distance_squared(own) > 1.)
                .map(|at| Solid::Disc {
                    at,
                    radius: crate::art::avoidance::PAIR_GAP,
                }),
        );
    }
    let offset = spread * (1. - super::apron_weight(p, camp)) + delta;
    let walls = replay.memo.walls();
    Some(
        Course {
            a,
            b,
            solids,
            walls,
        }
        .sample(t, offset),
    )
}

/// Where someone recorded at `p`, out past the station's yard round `camp`,
/// is drawn on the road: as far along it, but round what stands on it.
pub(super) fn field(replay: &Replay, wall: &Arc<Solids>, camp: Vec2, p: Vec2) -> Vec2 {
    /// Roads out of the station are taken from here on.
    const YARD: f32 = 110.;
    let road = replay.map.routes.iter().filter_map(|r| {
        let (a, b) = (Vec2::from_array(r.a), Vec2::from_array(r.b));
        let outside = |end: Vec2, other: Vec2| {
            if end.distance(camp) < YARD && other.distance(camp) > YARD {
                end + (other - end).normalize_or_zero() * YARD
            } else {
                end
            }
        };
        let (a, b) = (outside(a, b), outside(b, a));
        let t = fraction(a, b, p);
        let delta = p - a.lerp(b, t);
        (a != b && delta.length_squared() < 16. * 16.).then_some((a, b, t, delta))
    });
    let Some((a, b, t, delta)) =
        road.min_by(|l, r| l.3.length_squared().total_cmp(&r.3.length_squared()))
    else {
        return p;
    };
    Course {
        a,
        b,
        solids: Vec::new(),
        walls: wall.clone(),
    }
    .sample(t, delta)
}

/// A wide field formation can reach well beyond the road. Keep its outer
/// members on the near side of rocks, crystal and equipment just as on a walk.
pub(super) fn field_step(wall: &Solids, at: Vec2, step: Vec2) -> Vec2 {
    if step == Vec2::ZERO {
        return step;
    }
    let obstacles = walls(wall, at, at + step).collect::<Vec<_>>();
    carry(&obstacles, at, step) - at
}

pub(super) fn sidestep(replay: &Replay, fog: &FogView, from: Vec2, step: Vec2) -> Vec2 {
    if step != Vec2::ZERO
        && !replay.map.routes.is_empty()
        && let Some(z) = replay.map.zones.iter().find(|z| z.is_outpost)
        && regions::region_known(fog, z.id)
    {
        let mut solids = obstacles(replay, fog, Vec2::new(z.x, z.y), from, from + step);
        solids.extend(walls(&replay.memo.walls(), from, from + step));
        return carry(&solids, from, step);
    }
    from + step
}

/// The field equipment beside the road to the moss, once this view shows it.
/// The road itself runs clear of it, so only a second walker needs to know.
fn gear(replay: &Replay, fog: &FogView) -> Vec<Solid> {
    iso_transect::public_transect(replay, &regions::regions(replay))
        .filter(|t| regions::region_known(fog, t.frontier_zone))
        .map(|t| {
            t.decks(MARGIN)
                .map(|(at, radius)| Solid::Disc { at, radius })
                .collect()
        })
        .unwrap_or_default()
}

/// How far down the road a pair looks for room to run side by side.
const LOOK: f32 = 80.;

/// How far the drawn walk trails the recorded one: a pair keeps in line until
/// what it passed is this far behind.
const TRAIL: f32 = 24.;

/// The step to side `side` of a shared spot `at` (`spots::steps`), so nobody
/// is sent into a rock or a plant this view shows and two sides never come to
/// the same place. A pair on its way looks as far as the next place on the
/// road, so one of them drops in behind before something narrows it.
pub(super) fn side(
    replay: &Replay,
    fog: &FogView,
    at: Vec2,
    side: u8,
    pair: Option<&super::spots::Pair>,
) -> Vec2 {
    if side == 0 {
        return Vec2::ZERO;
    }
    let next = pair.filter(|p| p.walking).map_or(0., |p| {
        let zones = replay.map.zones.iter().filter_map(|z| {
            let to = Vec2::new(z.x, z.y) - at;
            (p.way.dot(to) > 0. && p.way.perp_dot(to).abs() < 4.).then_some(p.way.dot(to))
        });
        zones.min_by(f32::total_cmp).unwrap_or(0.)
    });
    let ahead = pair.map_or(Vec2::ZERO, |p| p.way * next.min(LOOK));
    let back = pair.map_or(Vec2::ZERO, |p| p.way * TRAIL);
    let camp = replay
        .map
        .zones
        .iter()
        .find(|z| z.is_outpost && regions::region_known(fog, z.id))
        .map(|z| Vec2::new(z.x, z.y));
    let mut solids = camp
        .map(|camp| obstacles(replay, fog, camp, at - back, at + ahead))
        .unwrap_or_default();
    if pair.is_some() {
        solids.extend(gear(replay, fog));
    }
    let known = replay.memo.walls();
    solids.extend(walls(&known, at - back, at + ahead));
    // Every side it may be sent to.
    solids.extend(
        known
            .along(at, at, super::COLLOCATED_SPREAD * 2. + BODY)
            .into_iter()
            .map(|(at, r)| Solid::Disc {
                at,
                radius: r + BODY,
            }),
    );
    // A map can put the spot itself inside a solid. Walkers then stop beside
    // it, and only the place they step to can be checked.
    let inside = !clear(&solids, at, at);
    let open = |back: Vec2, ahead: Vec2| {
        super::spots::steps(usize::from(side), pair, |step| {
            clear(&solids, if inside { at + step } else { at }, at + step)
                && clear(&solids, at + step - back, at + step + ahead)
        })
        .pop()
        .unwrap_or_default()
    };
    // Where the road bends there may be no way through on one side. What they
    // are passing then counts before what is still to come.
    for (back, ahead) in [(back, ahead), (back, Vec2::ZERO)] {
        let step = open(back, ahead);
        if clear(&solids, at + step - back, at + step + ahead) {
            return step;
        }
    }
    open(Vec2::ZERO, Vec2::ZERO)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        agents::placed_position,
        art::{
            iso_surface::visible_ground_height,
            iso_world::{AgentMotion, scientist_root_position},
        },
        overlay_fog::NodeFog,
        replay::{AgentFrame, Frame, ReplayRes},
    };
    use serde_json::json;

    fn roundtrip(a: Vec2, b: Vec2, nodes: serde_json::Value) -> ReplayRes {
        let mut replay = Replay::default();
        replay.episode.tick_rate = Some(60.);
        replay.episode.agent_count = 1;
        replay.map = serde_json::from_value(json!({
            "zones":[
                {"id":100,"name":"Station Nansen","x":0.,"y":0.,"is_outpost":true},
                {"id":101,"name":"Crossing","x":a.x,"y":a.y},
                {"id":102,"name":"Field site","x":b.x,"y":b.y}
            ],
            "routes":[{"a":a.to_array(),"b":b.to_array()}],
            "resources":nodes,
        }))
        .unwrap();
        for tick in 0..=136u64 {
            let progress = ((tick as f32 - 12.).min(116. - tick as f32) / 32.).clamp(0., 1.);
            let p = a.lerp(b, progress);
            replay.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    x: Some(p.x),
                    y: Some(p.y),
                    action: "move".into(),
                    ..default()
                }],
                ..default()
            });
        }
        ReplayRes(replay)
    }

    #[test]
    fn a_fast_round_trip_cannot_snap_at_the_mast() {
        let replay = crate::adapter::replay_from_reader(
            include_bytes!("../../tests/art_fixtures/art_fauna.thawrec").as_slice(),
        )
        .unwrap();
        let fog = FogView::default();
        // The trips out and back both used to turn by more than a suit
        // meter in one frame of a 30 fps replay.
        let sample = |tick: u32| {
            let at = tick as f32;
            let raw = replay.agent_position(0, at).unwrap();
            placed_position(&replay, &fog, 0, at, raw, true)
        };
        for tick in (2100..=2160).step_by(2) {
            let turn = sample(tick + 2) - 2. * sample(tick) + sample(tick - 2);
            assert!(turn.length() < 10., "sudden turn at {tick}: {turn}");
        }
    }

    #[test]
    fn four_in_the_field_leave_the_outer_suit_room_at_the_crystal() {
        let at = Vec2::new(360., -100.);
        let crystal = Vec2::new(340., -127.);
        let radius = 6.;
        let rocks = Solids::of(&[(crystal, radius)]);
        let fog = FogView::default();
        let line = [Some(at); 4];
        let mut placed = Vec::new();
        for agent in 0..line.len() {
            let shown = at + super::super::field_offset(&fog, &line, agent, at, &rocks);
            assert!(shown.distance(crystal) >= radius + BODY - 0.01);
            for other in &placed {
                assert!(shown.distance(*other) >= crate::art::avoidance::PAIR_GAP);
            }
            placed.push(shown);
        }
    }

    #[test]
    fn pinned_field_workers_keep_their_gap_on_both_sides_of_the_line() {
        let at = Vec2::new(360., -100.);
        let axis = Vec2::splat(std::f32::consts::FRAC_1_SQRT_2);
        let radius = 6.;
        let fog = FogView::default();
        let line = [Some(at); 4];
        // The nearer face leaves 11.17 units for two suits on one
        // side. A clipped outer step used to put them 0.67 units apart.
        for sign in [-1., 1.] {
            let rock = at + axis * (sign * (11.17 + radius + BODY));
            let walls = Solids::of(&[(rock, radius)]);
            let mut previous = None;
            for agent in 0..line.len() {
                let step = super::super::field_offset(&fog, &line, agent, at, &walls);
                assert!((at + step).distance(rock) >= radius + BODY - 0.01);
                let along = step.dot(axis);
                if let Some(last) = previous {
                    let gap = along - last;
                    assert!(gap >= crate::art::avoidance::PAIR_GAP, "gap {gap}");
                }
                previous = Some(along);
            }
        }
    }

    /// Storage tanks, pylons and the like stand on the map without being in
    /// it. A walk that led through one used to be drawn through it.
    #[test]
    fn a_walk_goes_round_whatever_is_drawn_on_the_map() {
        let field = Vec2::new(240., 0.);
        let replay = roundtrip(Vec2::ZERO, field, json!([]));
        let tanks = [(Vec2::new(120., 2.), 10.), (Vec2::new(128., -9.), 6.)];
        replay.memo.put_up(Solids::of(&tanks), true);
        let fog = FogView::default();
        for ahead in [false, true] {
            let mut last: Option<Vec2> = None;
            for step in 0..=544 {
                let tick = step as f32 * 0.25;
                let p = replay.agent_position(0, tick).unwrap();
                let shown = placed_position(&replay, &fog, 0, tick, p, ahead);
                for (at, r) in tanks {
                    let gap = shown.distance(at) - r;
                    assert!(gap > BODY - 0.1, "{gap} from a tank at {tick}");
                }
                if let Some(last) = last {
                    assert!(shown.distance(last) < 3., "jump at {tick}");
                }
                last = Some(shown);
            }
        }
    }

    /// A plant beside the shared spot used to block the step to a side, and
    /// left both scientists on the spot.
    #[test]
    fn a_shared_spot_by_a_plant_has_clear_sides() {
        let field = Vec2::new(80., 345.);
        for angle in 0..16 {
            let out = Vec2::from_angle(angle as f32 * std::f32::consts::TAU / 16.);
            let plant = field + out * 16.;
            let replay = roundtrip(
                Vec2::ZERO,
                field,
                json!([{"id":1,"zone_id":102,"resource_type":"xenoflora_sample",
                        "x":plant.x,"y":plant.y}]),
            );
            let fog = FogView::default();
            let solids = obstacles(&replay, &fog, Vec2::ZERO, field, field);
            assert_eq!(solids.len(), 7, "the plant is by the spot");
            let sides: Vec<Vec2> = (0..4)
                .map(|n| side(&replay, &fog, field, n, None))
                .collect();
            for (n, step) in sides.iter().enumerate() {
                assert!(n == 0 || clear(&solids, field + *step, field + *step));
                assert!(
                    n != 1 || step.dot(Vec2::ONE) > -0.1,
                    "{angle}: swings right round"
                );
                for other in &sides[..n] {
                    assert!(
                        step.distance(*other) > crate::agents::spots::SIDES_APART,
                        "{angle}: {sides:?}"
                    );
                }
            }
        }
    }

    /// Two who run up to a plant part round it on the way in. Neither is
    /// drawn in the other, and nobody jumps to the open side at the end.
    #[test]
    fn a_pair_running_up_to_a_plant_stays_apart_and_never_jumps() {
        let (mut bad, mut tried) = (Vec::new(), 0);
        for angle in 0..16 {
            for road in [
                Vec2::new(80., 345.),
                Vec2::new(-300., 120.),
                Vec2::new(250., -260.),
            ] {
                let out = Vec2::from_angle(angle as f32 * std::f32::consts::TAU / 16.);
                let plant = road + out * 16.;
                let mut replay = roundtrip(
                    Vec2::ZERO,
                    road,
                    json!([{"id":1,"zone_id":102,"resource_type":"xenoflora_sample",
                            "x":plant.x,"y":plant.y}]),
                );
                let fog = FogView::default();
                let solids = obstacles(&replay, &fog, Vec2::ZERO, road, road);
                if !clear(&solids, road * 0.7, road) {
                    continue; // In the road itself, which then bends.
                }
                tried += 1;
                replay.0.frames.clear();
                replay.0.episode.agent_count = 2;
                replay.0.register::<crate::agents::spots::Spots>();
                let ticks = (road.length() / 4.) as u64;
                for tick in 0..=ticks + 40 {
                    let at = road * (tick as f32 / ticks as f32).min(1.);
                    let one = AgentFrame {
                        x: Some(at.x),
                        y: Some(at.y),
                        ..Default::default()
                    };
                    replay.0.push_frame(Frame {
                        tick,
                        agents: vec![one; 2],
                        ..Default::default()
                    });
                }
                let apart = |t: f32| {
                    let shown = |k| {
                        let p = replay.agent_position(k, t).unwrap();
                        placed_position(&replay, &fog, k, t, p, false)
                    };
                    shown(1) - shown(0)
                };
                let from = ticks as f32 - 30.;
                let (mut last, mut least, mut hop) = (apart(from), f32::MAX, 0f32);
                for half in 1..=130 {
                    let now = apart(from + half as f32 * 0.5);
                    least = least.min(now.length());
                    hop = hop.max(now.distance(last));
                    last = now;
                }
                if least < 5. || hop > 1.2 {
                    bad.push(format!("{road} {angle}: {least:.1} apart, moves {hop:.1}"));
                }
            }
        }
        assert!(tried > 20, "{tried}");
        assert!(bad.is_empty(), "{} of {tried}: {bad:#?}", bad.len());
    }

    /// Whoever runs beside a teammate between the camp and the moss, either
    /// way, keeps out of the sampler and the pylon that stand by that road.
    #[test]
    fn a_pair_keeps_out_of_the_equipment_beside_the_road() {
        let mut checked = 0;
        for angle in 0..8 {
            let moss = Vec2::from_angle(angle as f32 * std::f32::consts::TAU / 8.) * 354.;
            for homeward in [false, true] {
                let mut replay = roundtrip(
                    Vec2::ZERO,
                    moss,
                    json!([{"id":1,"zone_id":102,"resource_type":"xenoflora_sample",
                            "x":moss.x,"y":moss.y}]),
                );
                let fog = FogView::default();
                let decks: Vec<_> =
                    iso_transect::public_transect(&replay, &regions::regions(&replay))
                        .unwrap()
                        .decks(0.)
                        .collect();
                let stand = crate::agents::compact_apron_position(&replay, 1, Vec2::ZERO);
                replay.0.frames.clear();
                replay.0.episode.agent_count = 2;
                replay.0.register::<crate::agents::spots::Spots>();
                for tick in 0..=100 {
                    let along = tick as f32 / 88.;
                    let along = if homeward { 1. - along } else { along };
                    let at = moss * along.clamp(0., 1.);
                    let one = AgentFrame {
                        x: Some(at.x),
                        y: Some(at.y),
                        ..Default::default()
                    };
                    replay.0.push_frame(Frame {
                        tick,
                        agents: vec![one; 2],
                        ..Default::default()
                    });
                }
                for tick in 0..=100 {
                    let t = tick as f32;
                    let p = replay.agent_position(1, t).unwrap();
                    let shown = placed_position(&replay, &fog, 1, t, p, false);
                    for (deck, radius) in &decks[2..] {
                        // Some ways from a stand cross one, alone or not.
                        let way = stand.lerp(moss, fraction(stand, moss, *deck));
                        if way.distance(*deck) < *radius {
                            continue;
                        }
                        checked += 1;
                        assert!(
                            deck.distance(shown) > *radius,
                            "{moss} homeward {homeward}: in the one at {deck} at {tick}"
                        );
                    }
                }
            }
        }
        assert!(checked > 2000, "{checked}");
    }

    /// Follow every two scientists who go somewhere together, once they are
    /// clear of the station and have been in step for as long as a side takes
    /// to ease in, through the recorded shifts in the folder `THAW_TURN_PLAYS`.
    #[test]
    #[cfg(not(target_arch = "wasm32"))]
    #[ignore = "reads recorded shifts from THAW_TURN_PLAYS"]
    fn no_pair_in_the_recorded_shifts_touches_or_jumps() {
        use crate::seat::{link, model, state};
        use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
        let mut plays: Vec<_> = std::fs::read_dir(std::env::var("THAW_TURN_PLAYS").unwrap())
            .unwrap()
            .map(|e| e.unwrap().path())
            .filter(|p| p.extension().is_some_and(|e| e == "jsonl"))
            .collect();
        plays.sort();
        let (next, bad) = (AtomicUsize::new(0), AtomicUsize::new(0));
        let follow = |path: &std::path::Path| {
            let text = std::fs::read_to_string(path).unwrap();
            let mut seat = state::SeatState::new(true);
            let mut replay = Replay::default();
            let mut world = model::SeatWorld::default();
            for message in link::parse_capture(&text).unwrap() {
                match seat.apply(message) {
                    state::Change::NewSession => {
                        (replay, world) = model::replay_from_hello(seat.hello.as_ref().unwrap());
                        replay.register::<crate::fx::beats::BeatTable>();
                        replay.register::<crate::art::presence::Cuts>();
                        replay.register::<crate::agents::spots::Spots>();
                    }
                    state::Change::View(view) => {
                        model::grow_nodes(&mut replay, &view.obs);
                        let hello = seat.hello.as_ref().unwrap();
                        let (frame, _) = model::frames_from_view(
                            &replay, &mut world, hello, view.tick, &view.obs,
                        );
                        replay.push_frame(frame);
                    }
                    _ => {}
                }
            }
            let fog = FogView::default();
            let count = replay.episode.agent_count;
            let camp = replay.map.zones.iter().find(|z| z.is_outpost).unwrap();
            let camp = Vec2::new(camp.x, camp.y);
            let end = replay.frames.last().map_or(0, |f| f.tick) * 2;
            for (a, b) in (0..count).flat_map(|a| (a + 1..count).map(move |b| (a, b))) {
                let mut last: Option<Vec2> = None;
                let mut since = None;
                let (mut together, mut least, mut hop) = (0, (f32::MAX, 0.), (0f32, 0.));
                for half in 0..=end {
                    let t = half as f32 * 0.5;
                    let at = |k| replay.agent_position(k, t);
                    let far = at(a).is_some_and(|p| p.distance(camp) > 100.);
                    let table = replay.table::<crate::agents::spots::Spots>().unwrap();
                    let paired = |k| table.at(k, t as u64).is_some_and(|s| s.pair.is_some());
                    let going = far
                        && paired(a)
                        && paired(b)
                        && crate::agents::on_one_spot(&replay, a, b, t);
                    since = since.filter(|_| going).or(going.then_some(t));
                    if since.is_none_or(|s| t < s + 20.) {
                        last = None;
                        continue;
                    }
                    let shown = |k| placed_position(&replay, &fog, k, t, at(k).unwrap(), false);
                    let now = shown(b) - shown(a);
                    together += 1;
                    if now.length() < least.0 {
                        least = (now.length(), t);
                    }
                    if let Some(last) = last
                        && now.distance(last) > hop.0
                    {
                        hop = (now.distance(last), t);
                    }
                    last = Some(now);
                }
                if together > 0 {
                    println!(
                        "PAIR {} {a}+{b}: {together} half ticks, closest {:.1} at {}, moves {:.2} at {}",
                        path.file_stem().unwrap().to_string_lossy(),
                        least.0,
                        least.1,
                        hop.0,
                        hop.1
                    );
                    // Two units in half a tick is walking pace.
                    bad.fetch_add(usize::from(least.0 < 4.5 || hop.0 > 2.0), Relaxed);
                }
            }
        };
        std::thread::scope(|scope| {
            for _ in 0..8 {
                scope.spawn(|| {
                    while let Some(path) = plays.get(next.fetch_add(1, Relaxed)) {
                        follow(path);
                    }
                });
            }
        });
        assert_eq!(bad.into_inner(), 0);
    }

    /// Kepler used to run through Margulis, who waits where the path round
    /// the station bends.
    #[test]
    fn a_walk_home_goes_round_teammates_on_their_stands() {
        for i in 0..24 {
            let end = Vec2::from_angle(i as f32 * std::f32::consts::TAU / 24.) * 150.;
            let mut replay = roundtrip(Vec2::ZERO, end, json!([]));
            replay.0.episode.agent_count = 4;
            for agent in 0..4 {
                let stand = |k| crate::agents::compact_apron_position(&replay, k, Vec2::ZERO);
                let fog = FogView::default();
                let mut last = position(&replay, &fog, agent, Vec2::ZERO, Vec2::ZERO).unwrap();
                assert!(last.distance(stand(agent)) < 0.01, "{i} {agent} {last}");
                for step in 0..=300 {
                    let p = end * (step as f32 / 300.);
                    let at = position(&replay, &fog, agent, p, Vec2::ZERO).unwrap();
                    for other in (0..4).filter(|k| *k != agent) {
                        let gap = at.distance(stand(other));
                        assert!(
                            gap > crate::art::avoidance::PAIR_GAP - 0.05,
                            "{agent} from {end} passes {gap} from {other}"
                        );
                    }
                    assert!(at.distance(last) < 3., "{agent} from {end}: {last} to {at}");
                    last = at;
                }
                assert!(last.distance(end) < 0.01, "{agent} never reaches {end}");
            }
        }
    }

    #[test]
    fn launch_walks_clear_the_station_in_both_directions_and_follow_visible_ground() {
        // First Supply's trip to Basin Site 4 and the Field Emergency ore
        // trip. The latter also has a crystal mass beside the camp door.
        for (end, nodes) in [
            (
                Vec2::new(56.688, 72.199),
                json!([{"id":1,"zone_id":102,"resource_type":"cryo_crystal"}]),
            ),
            (
                Vec2::new(88.72, 33.84),
                json!([
                    {"id":1,"zone_id":100,"resource_type":"cryo_crystal"},
                    {"id":2,"zone_id":102,"resource_type":"geothermal_ore"}
                ]),
            ),
        ] {
            let replay = roundtrip(Vec2::ZERO, end, nodes);
            let known = regions::regions(&replay);
            let fog = FogView::default();
            let start = crate::agents::stand_offset(0);
            let solids = obstacles(&replay, &fog, Vec2::ZERO, start, end);
            assert!(!clear(&solids, start, end));
            for ahead in [false, true] {
                let mut last = start;
                for step in 0..=544 {
                    let tick = step as f32 * 0.25;
                    let p = replay.agent_position(0, tick).unwrap();
                    let shown = placed_position(&replay, &fog, 0, tick, p, ahead);
                    assert!(
                        clear(&solids, last, shown),
                        "wall crossing at {tick}: {last} to {shown}"
                    );
                    assert!(
                        shown.distance(last) < 2.,
                        "jump at {tick}: {last} to {shown}"
                    );
                    if step == 256 {
                        assert!(
                            shown.distance(end) < 0.001,
                            "did not reach work site: {shown}"
                        );
                    }
                    if step % 32 == 0 {
                        let root = scientist_root_position(
                            &replay,
                            &known,
                            0,
                            tick,
                            shown,
                            ahead,
                            AgentMotion::Walk,
                        );
                        assert_eq!(root.xz(), shown);
                        let height = root.y - visible_ground_height(shown, &known, &replay);
                        assert!((-0.001..=0.221).contains(&height));
                    }
                    last = shown;
                }
                assert!(last.distance(start) < 0.001);
            }
        }
    }

    #[test]
    fn resource_detours_follow_visibility_even_when_seeking_at_the_same_tick() {
        let a = Vec2::new(120., 0.);
        for (kind, distance) in [
            ("cryo_crystal", 25.0_f32),
            ("geothermal_ore", 18.),
            ("xenoflora_sample", -10.),
        ] {
            let b = a + Vec2::Y * distance.signum() * 80.;
            let replay = roundtrip(a, b, json!([{"id":42,"zone_id":101,"resource_type":kind}]));
            let mut fog = FogView {
                on: true,
                focus: Some(0),
                ..default()
            };
            let tick = 18. + distance.abs() * 0.4;
            let p = replay.agent_position(0, tick).unwrap();
            let shown = |fog: &FogView| placed_position(&replay, fog, 0, tick, p, false);
            let hidden = shown(&fog);
            let straight = crate::art::motion_plan::position(&replay, 0, tick, false).unwrap();
            assert!(hidden.distance(straight) < 0.01);
            fog.nodes.insert(
                42,
                NodeFog {
                    state: FogState::InView,
                    remembered: None,
                    seen: None,
                },
            );
            let visible = shown(&fog);
            let solids = obstacles(&replay, &fog, Vec2::ZERO, a, b);
            assert!(!clear(&solids, hidden, hidden), "expected {kind} on road");
            assert!(clear(&solids, visible, visible), "inside {kind}: {visible}");
            fog.nodes.clear();
            assert_eq!(shown(&fog), hidden);
        }
    }

    #[test]
    fn a_walk_finds_its_way_past_a_thicket() {
        // A band of small stems across the road, open at one end only.
        let stems: Vec<_> = (0..40)
            .flat_map(|i| (0..6).map(move |j| (i, j)))
            .map(|(i, j)| {
                let at = Vec2::new(60. + 3.1 * j as f32, -90. + 3. * i as f32);
                (at, 0.6 + 0.2 * ((i + j) % 3) as f32)
            })
            .collect();
        let course = Course {
            a: Vec2::ZERO,
            b: Vec2::new(140., 0.),
            solids: Vec::new(),
            walls: Arc::new(Solids::of(&stems)),
        };
        let path = course.path();
        assert!(path.len() > 2);
        assert!(path[0].distance(course.a) < 0.1 && path.last().unwrap().distance(course.b) < 0.1);
        for leg in path.windows(2) {
            assert!(course.free(leg[0], leg[1]), "through a stem at {leg:?}");
        }
        let length: f32 = path.windows(2).map(|p| p[0].distance(p[1])).sum();
        assert!(length < 190., "{length} is a long way round");
    }

    #[test]
    fn a_field_road_goes_round_what_grows_on_it() {
        let mut replay = Replay::default();
        replay.map.routes = vec![crate::replay::Route {
            id: None,
            a: [0., 0.],
            b: [400., 0.],
            length: None,
        }];
        // A thicket across the road, and a crystal at the end of it.
        let mut stand: Vec<_> = (0..90)
            .map(|i| {
                let at = Vec2::new(236. + 3. * (i % 9) as f32, -9. + 3. * (i / 9) as f32);
                (at, 1.2)
            })
            .collect();
        stand.push((Vec2::new(407., 5.), 6.));
        let walls = Arc::new(Solids::of(&stand));
        let mut last = Vec2::new(120., 0.);
        for x in 120..=400 {
            let at = field(&replay, &walls, Vec2::ZERO, Vec2::new(x as f32, 0.));
            for (stem, r) in &stand {
                let gap = at.distance(*stem) - r;
                assert!(gap > BODY - 0.05, "{gap} from {stem} at {x}");
            }
            assert!(at.distance(last) < 2., "a jump to {at} at {x}");
            last = at;
        }
        assert!(last.distance(Vec2::new(400., 0.)) < 8., "{last}");
    }
}
