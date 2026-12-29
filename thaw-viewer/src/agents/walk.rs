//! Footpaths for the bundled station and authored resource sites. Interpolate
//! distance *along* a clear path. Easing world coordinates after detouring can
//! cut straight through a corner, even when every waypoint clears the wall.

use std::{cell::RefCell, collections::VecDeque, sync::Arc};

use bevy::prelude::*;

use crate::{
    art::{
        iso_geothermal_site as rock, iso_resource_site as crystal, presentation, regions,
        station_layout::Layout,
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

#[derive(PartialEq)]
struct Course {
    a: Vec2,
    b: Vec2,
    solids: Vec<Solid>,
}

// Reuse the visibility graph result across frames and body/heading samples.
// The key is the actual endpoints and visible geometry, never a replay ID,
// playhead or prior body position. A rewind has the same result as a seek.
type Paths = VecDeque<(Course, Arc<[Vec2]>)>;
thread_local! {
    static PATHS: RefCell<Paths> = const { RefCell::new(VecDeque::new()) };
}

impl Course {
    fn path(&self) -> Arc<[Vec2]> {
        let clear = |a, b| clear(&self.solids, a, b);
        let (a, b) = (self.a, self.b);
        if clear(a, b) {
            return Arc::from([a, b]);
        }
        let mut points = vec![a, b];
        for solid in &self.solids {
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
                    return carry(&course.solids, w[0].lerp(w[1], left / len), offset);
                }
                left -= len;
            }
            carry(&course.solids, *path.last().unwrap(), offset)
        })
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
    Some(Course { a, b, solids }.sample(t, offset))
}

pub(super) fn sidestep(replay: &Replay, fog: &FogView, from: Vec2, step: Vec2) -> Vec2 {
    if step != Vec2::ZERO
        && !replay.map.routes.is_empty()
        && let Some(z) = replay.map.zones.iter().find(|z| z.is_outpost)
        && regions::region_known(fog, z.id)
    {
        let solids = obstacles(replay, fog, Vec2::new(z.x, z.y), from, from + step);
        return carry(&solids, from, step);
    }
    from + step
}

/// The step to side `side` of a shared spot `at` (`spots::steps`), so nobody is sent into a rock or a plant this view shows
/// and two sides never come to the same place.
pub(super) fn side(replay: &Replay, fog: &FogView, at: Vec2, side: u8) -> Vec2 {
    if side == 0 {
        return Vec2::ZERO;
    }
    let solids = replay
        .map
        .zones
        .iter()
        .find(|z| z.is_outpost && regions::region_known(fog, z.id))
        .map(|z| obstacles(replay, fog, Vec2::new(z.x, z.y), at, at))
        .unwrap_or_default();
    // A map can put the spot itself inside a solid. Walkers then stop beside
    // it, and only the place they step to can be checked.
    let inside = !clear(&solids, at, at);
    super::spots::steps(usize::from(side), |step| {
        clear(&solids, if inside { at + step } else { at }, at + step)
    })
    .pop()
    .unwrap_or_default()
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
            let sides: Vec<Vec2> = (0..4).map(|n| side(&replay, &fog, field, n)).collect();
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
            let start = Vec2::new(-18., 18.);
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
}
