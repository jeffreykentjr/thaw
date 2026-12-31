//! How scenery meets the ground, and where it stays clear of other scenery.
//!
//! A model of several rocks, crystals or stems is one rigid piece. Set by the
//! height under its middle, its downhill side hangs in the air. [`seat`] tilts
//! it to the ground its feet are over and lowers it until the last foot is in.
//!
//! Every zone is dressed by itself, and a neighbor's site can be nearer than
//! this one's edge. [`Plots`] gives each piece a place free of the station, the
//! vents, the ore, the equipment and the pieces before it, moves it round its
//! own zone when its first place is taken, and leaves it out when none is free.
//! It reads the public map only.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use bevy::prelude::*;

use crate::replay::{Replay, ReplayRes};

use super::iso_transect::TransectPlacement;
use super::regions::{Biome, Region};
use super::seating_feet::*;

/// How steep a piece may lean with the ground, radians.
const LEAN: f32 = 0.35;
/// How deep the last foot goes in.
const BED: f32 = 0.3;

/// A model set on the ground as one piece.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub(super) enum Model {
    Scree,
    MossRocks,
    Ore,
    Crystals,
    Shelf,
    Cryo,
    Colony,
    Adult,
    Juvenile,
    Spent,
    Frond,
}

impl Model {
    /// The highest points of its lower rims, all round it, in the model's own
    /// space. `scenery_check` holds them to the meshes.
    pub(super) fn feet(self) -> &'static [[f32; 3]] {
        match self {
            Self::Scree => SCREE,
            Self::MossRocks => MOSS_ROCKS,
            Self::Ore => ORE,
            Self::Crystals => CRYSTALS,
            Self::Shelf => SHELF,
            Self::Cryo => CRYO,
            Self::Colony => COLONY,
            Self::Adult => ADULT,
            Self::Juvenile => JUVENILE,
            Self::Spent => SPENT,
            Self::Frond => FROND,
        }
    }

    /// How far its feet and what grows from them reach from its middle.
    pub(super) fn reach(self) -> f32 {
        let cap = match self {
            Self::Adult => 13.0,
            Self::Frond => 9.0,
            _ => 0.0,
        };
        self.feet()
            .iter()
            .map(|f| Vec2::new(f[0], f[2]).length())
            .fold(cap, f32::max)
    }

    pub(super) fn plant(mesh: &str) -> Self {
        match mesh {
            "thaw_trellis_moss_adult.glb" => Self::Adult,
            "thaw_trellis_moss_juvenile.glb" => Self::Juvenile,
            "thaw_trellis_moss_spent.glb" => Self::Spent,
            _ => Self::Frond,
        }
    }
}

/// A piece on the ground: where, which way round, how large, and how far its
/// origin stands over the ground at the most.
#[derive(Clone, Copy, Debug)]
pub(super) struct Stand {
    pub(super) at: Vec2,
    pub(super) yaw: f32,
    pub(super) scale: Vec3,
    pub(super) lift: f32,
}

/// Where the pieces the crew work were seated, by the piece and the ground at
/// a spread of its feet. First person asks for the same rock many times a
/// frame, and the ground under a piece changes all together.
type Seats = HashMap<(Model, [u32; 7], Vec<u32>), Transform>;
static SEATS: Mutex<Option<Seats>> = Mutex::new(None);
/// One foot in this many is looked at.
const PROBE: usize = 14;
/// Seats kept before the store starts over.
const SEATS_LIMIT: usize = 1024;

/// [`seat`], remembered.
pub(super) fn seat_worked(
    model: Model,
    stand: Stand,
    sizes: &[f32],
    ground: impl Fn(Vec2) -> f32,
) -> Transform {
    let turn = Quat::from_rotation_y(stand.yaw);
    let piece = [
        stand.at.x,
        stand.at.y,
        stand.yaw,
        stand.scale.x,
        stand.scale.y,
        stand.scale.z,
        stand.lift,
    ];
    let heights = std::iter::once(stand.at)
        .chain(
            model
                .feet()
                .iter()
                .step_by(PROBE)
                .map(|f| stand.at + (turn * (Vec3::from_array(*f) * stand.scale)).xz()),
        )
        .map(|p| ground(p).to_bits())
        .collect();
    let key = (model, piece.map(f32::to_bits), heights);
    if let Ok(mut seats) = SEATS.lock()
        && let Some(set) = seats.get_or_insert_default().get(&key)
    {
        return *set;
    }
    let set = seat(model, stand, sizes, ground);
    if let Ok(mut seats) = SEATS.lock() {
        let seats = seats.get_or_insert_default();
        if seats.len() >= SEATS_LIMIT {
            seats.clear();
        }
        seats.insert(key, set);
    }
    set
}

/// Lean `model` with the ground under its feet and sink it until every foot is
/// in. `sizes` are the shares of its scale it is ever drawn at: a crystal is
/// smaller in first person, and a plant grows.
pub(super) fn seat(
    model: Model,
    stand: Stand,
    sizes: &[f32],
    ground: impl Fn(Vec2) -> f32,
) -> Transform {
    let Stand {
        at,
        yaw,
        scale,
        lift,
    } = stand;
    let turn = Quat::from_rotation_y(yaw);
    let feet: Vec<Vec3> = model
        .feet()
        .iter()
        .map(|f| Vec3::from_array(*f) * scale)
        .collect();
    let under: Vec<Vec3> = feet
        .iter()
        .map(|f| {
            let p = (turn * *f).xz();
            Vec3::new(p.x, ground(at + p), p.y)
        })
        .collect();
    // The crew's hands, stances and paths are set by where the faces they work
    // stand, so those only go down.
    let worked = matches!(model, Model::Cryo | Model::Colony);
    let rotation = if worked {
        turn
    } else {
        Quat::from_rotation_arc(Vec3::Y, slope(&under)) * turn
    };
    let mut y = ground(at) + lift;
    for size in sizes {
        for foot in &feet {
            let foot = rotation * (*foot * *size);
            y = y.min(ground(at + foot.xz()) - BED - foot.y);
        }
    }
    Transform {
        translation: Vec3::new(at.x, y, at.y),
        rotation,
        scale,
    }
}

/// The upward normal of the plane nearest `points`, no steeper than `LEAN`.
fn slope(points: &[Vec3]) -> Vec3 {
    let mean = points.iter().sum::<Vec3>() / points.len().max(1) as f32;
    let (mut xx, mut xz, mut zz, mut xy, mut zy) = (0., 0., 0., 0., 0.);
    for p in points {
        let d = *p - mean;
        xx += d.x * d.x;
        xz += d.x * d.z;
        zz += d.z * d.z;
        xy += d.x * d.y;
        zy += d.z * d.y;
    }
    let det = xx * zz - xz * xz;
    if det < 1e-3 {
        return Vec3::Y;
    }
    let rise = Vec2::new(xy * zz - zy * xz, zy * xx - xy * xz) / det;
    let rise = rise.clamp_length_max(LEAN.tan());
    Vec3::new(-rise.x, 1.0, -rise.y).normalize()
}

/// What a zone's dressing is made of, in the order the places are given out.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub(super) enum Piece {
    /// A baked section's mineral bed, which never moves.
    Bed,
    Plant,
    Scree,
    MossRocks,
    Crystals,
    Ice,
    Roots,
    Shelf,
}

impl Piece {
    /// Pieces that grow together, and look right run into each other.
    fn joins(self, other: Self) -> bool {
        let kin = |p| match p {
            Self::Bed | Self::Crystals | Self::Ice | Self::Shelf => 0,
            Self::Plant | Self::Roots => 1,
            Self::Scree | Self::MossRocks => 2,
        };
        kin(self) == kin(other) && kin(self) != 2
    }
}

#[derive(Clone, Copy, Debug)]
enum Solid {
    Disc(Vec2, f32),
    Box(Vec2, Vec2),
}

impl Solid {
    fn within(self, p: Vec2, reach: f32) -> bool {
        match self {
            Self::Disc(at, radius) => p.distance_squared(at) < (radius + reach).powi(2),
            Self::Box(lo, hi) => p.distance_squared(p.clamp(lo, hi)) < reach * reach,
        }
    }
}

/// A place asked for: the first choice, how far the piece reaches, and the
/// zone's middle it may move round.
#[derive(Clone, Copy, Debug)]
pub(super) struct Want {
    pub(super) key: (u32, Piece, u32),
    pub(super) at: Vec2,
    pub(super) reach: f32,
    pub(super) round: Option<Vec2>,
}

/// A rigid piece looks for ground no steeper than this, rise over run, and
/// is left out where all its ground is steeper than `CLIFF`.
const LEVEL: f32 = 0.3;
const CLIFF: f32 = 0.6;

/// Where each piece of dressing stands.
#[derive(Default)]
pub(super) struct Plots {
    solids: Vec<Solid>,
    taken: Vec<(Vec2, f32, Piece)>,
    places: HashMap<(u32, Piece, u32), Vec2>,
}

/// Whether something `reach` wide, `q` from the station's middle, would stand
/// in its buildings.
pub(super) fn on_station(q: Vec2, reach: f32) -> bool {
    q.length() < crate::ego::STATION_HAB + reach
        || crate::ego::STATION_SOLIDS.iter().any(|&(lo, hi)| {
            Solid::Box(Vec2::from_array(lo), Vec2::from_array(hi)).within(q, reach)
        })
}

/// Whether something `reach` wide at `p` would stand in the ore, crystal or
/// growth the crew work.
pub(crate) fn on_site(replay: &Replay, p: Vec2, reach: f32) -> bool {
    replay
        .map
        .resources
        .iter()
        .filter_map(|node| site(replay, node))
        .any(|(at, radius)| p.distance(at) < radius + reach)
}

fn site(replay: &Replay, node: &crate::replay::ResourceNode) -> Option<(Vec2, f32)> {
    match node.resource_type.as_str() {
        "geothermal_ore" => super::iso_geothermal_site::rocks_plot(replay, node.zone_id),
        "cryo_crystal" => super::iso_resource_site::plot(replay, node),
        "xenoflora_sample" => super::iso_geothermal_site::colony_plot(replay, node),
        _ => None,
    }
}

/// How far a leaning piece may stick out past its feet.
const ROOM: f32 = 2.0;
/// The station's yard stays open, with a clear view of its doors.
const APRON: f32 = 16.0;
/// The foot of a steam column.
const STEAM: f32 = 7.0;
/// Room for the crew to work at a node.
const WORK: f32 = 9.0;

impl Plots {
    pub(super) fn new(
        replay: &Replay,
        regions: &[Region],
        transect: Option<TransectPlacement>,
    ) -> Self {
        let mut solids = Vec::new();
        let camp = regions.iter().find(|r| r.biome == Biome::Camp);
        if let Some(camp) = camp {
            solids.push(Solid::Disc(camp.center, crate::ego::STATION_HAB + APRON));
            solids.extend(crate::ego::STATION_SOLIDS.iter().map(|&(lo, hi)| {
                Solid::Box(
                    camp.center + Vec2::from_array(lo) - APRON,
                    camp.center + Vec2::from_array(hi) + APRON,
                )
            }));
        }
        let center = camp.map_or(Vec2::ZERO, |camp| camp.center);
        for region in regions.iter().filter(|r| r.biome == Biome::VentField) {
            solids.push(Solid::Disc(region.center, STEAM));
            solids.push(Solid::Disc(
                crate::fx::ambient::fumarole(region, center),
                STEAM,
            ));
        }
        for node in &replay.map.resources {
            solids.extend(replay.node_position(node).map(|at| Solid::Disc(at, WORK)));
            solids.extend(site(replay, node).map(|(at, reach)| Solid::Disc(at, reach)));
        }
        if let Some(transect) = transect {
            solids.extend(
                transect
                    .decks(0.0)
                    .map(|(at, radius)| Solid::Disc(at, radius)),
            );
        }
        Self {
            solids,
            ..default()
        }
    }

    /// Whether something `reach` wide at `p` clears the station, the sites and
    /// every piece placed so far that `piece` does not grow into.
    pub(super) fn open(&self, p: Vec2, reach: f32, piece: Piece) -> bool {
        self.solids.iter().all(|solid| !solid.within(p, reach))
            && self.taken.iter().all(|&(at, radius, other)| {
                piece.joins(other) || p.distance_squared(at) >= (radius + reach).powi(2)
            })
    }

    /// Give `want` the first level place that is open and `fits`, or the
    /// most level of them.
    pub(super) fn place(
        &mut self,
        want: Want,
        ground: &dyn Fn(Vec2) -> f32,
        fits: impl Fn(Vec2) -> bool,
    ) {
        let Want {
            key,
            at,
            reach,
            round,
        } = want;
        // Its own bearing first, then either way round the zone.
        let steps = if round.is_some() { 14 } else { 0 };
        let turns = (0..=2 * steps).map(|k: u32| {
            let turn = 0.2 * k.div_ceil(2) as f32;
            if k.is_multiple_of(2) { -turn } else { turn }
        });
        let reach = reach + ROOM;
        // Ice and roots are built on the ground they cross.
        let rigid = !matches!(key.1, Piece::Bed | Piece::Ice | Piece::Roots);
        let mut best: Option<(f32, Vec2)> = None;
        for p in turns
            .map(|turn| {
                let middle = round.unwrap_or(at);
                middle + Vec2::from_angle(turn).rotate(at - middle)
            })
            .filter(|&p| (key.1 == Piece::Bed || self.open(p, reach, key.1)) && fits(p))
        {
            let steep = if rigid {
                steepness(p, reach, ground)
            } else {
                0.0
            };
            if best.is_none_or(|(least, _)| steep < least) {
                best = Some((steep, p));
            }
            if steep <= LEVEL {
                break;
            }
        }
        if let Some((steep, p)) = best
            && steep <= CLIFF
        {
            self.taken.push((p, reach, key.1));
            self.places.insert(key, p);
        }
    }

    /// Where piece `index` of a zone stands, or None when it has no room.
    pub(super) fn at(&self, zone: u32, piece: Piece, index: u32) -> Option<Vec2> {
        self.places.get(&(zone, piece, index)).copied()
    }
}

/// The steepest rise across a round of ground.
fn steepness(p: Vec2, reach: f32, ground: &dyn Fn(Vec2) -> f32) -> f32 {
    (0..4)
        .map(|k| {
            let d = Vec2::from_angle(k as f32 * std::f32::consts::FRAC_PI_4) * reach * 0.8;
            (ground(p + d) - ground(p - d)).abs() / (1.6 * reach)
        })
        .fold(0.0, f32::max)
}

/// The places of every zone's dressing, given out kind by kind. Each spawner
/// asks for them, a zone at a time, so the last answer is kept.
pub(super) fn plots(
    replay: &ReplayRes,
    regions: &[Region],
    construction: Option<&super::surface_layers::Construction>,
) -> Arc<Plots> {
    use std::hash::{Hash, Hasher};
    static LAST: Mutex<Option<(u64, Arc<Plots>)>> = Mutex::new(None);
    let mut key = std::hash::DefaultHasher::new();
    let point = |key: &mut _, p: Vec2| (p.x.to_bits(), p.y.to_bits()).hash(key);
    for region in regions {
        point(&mut key, region.center);
        point(
            &mut key,
            Vec2::new(region.radius, region.biome as u8 as f32),
        );
        point(&mut key, Vec2::new(f32::from_bits(region.zone), 0.0));
    }
    for route in &replay.map.routes {
        point(&mut key, Vec2::from(route.a));
        point(&mut key, Vec2::from(route.b));
    }
    for node in &replay.map.resources {
        point(&mut key, node.position().unwrap_or(Vec2::MAX));
        (node.id, node.zone_id, &node.resource_type).hash(&mut key);
    }
    (
        replay.generation,
        construction.map(|c| c.root),
        super::installed_terrain::revision(replay),
    )
        .hash(&mut key);
    let key = key.finish();
    if let Some((held, plots)) = &*LAST.lock().unwrap()
        && *held == key
    {
        return plots.clone();
    }
    let ground = |p| super::surface_layers::height(p, regions, replay, construction);
    let plots = Arc::new(give(replay, regions, &ground));
    *LAST.lock().unwrap() = Some((key, plots.clone()));
    plots
}

fn give(replay: &Replay, regions: &[Region], ground: &dyn Fn(Vec2) -> f32) -> Plots {
    let transect = super::iso_transect::public_transect(replay, regions);
    let equipment = transect.filter(|_| !super::basin::matches(&replay.map));
    let mut plots = Plots::new(replay, regions, equipment);
    for region in regions {
        super::iso_dressing::place_beds(&mut plots, replay, regions, region, ground);
    }
    for region in regions {
        super::iso_richness::place_plants(&mut plots, replay, regions, region, transect, ground);
    }
    for region in regions {
        super::iso_world::place_scree(&mut plots, replay, regions, region, ground);
        super::iso_dressing::place_moss_rocks(&mut plots, replay, region, transect, ground);
    }
    for region in regions {
        super::iso_dressing::place_formations(&mut plots, replay, region, transect, ground);
    }
    plots
}

#[cfg(test)]
pub(super) mod tests {
    use super::*;

    /// Whether `set` stands at `lift` with its last foot `BED` deep in
    /// `ground`, or higher only as far as `lift` lets it.
    pub(crate) fn rests(model: Model, set: &Transform, lift: f32, ground: impl Fn(Vec2) -> f32) {
        let highest = model
            .feet()
            .iter()
            .map(|f| set.transform_point(Vec3::from_array(*f)))
            .map(|p| p.y - ground(p.xz()))
            .fold(f32::MIN, f32::max);
        let over = set.translation.y - ground(set.translation.xz()) - lift;
        assert!(highest <= -BED + 1e-3, "{model:?} hangs {highest}");
        assert!(over <= 1e-3, "{model:?} stands {over} too high");
        assert!(
            highest > -BED - 1e-3 || over > -1e-3,
            "{model:?} is {highest} deep and {over} from its height"
        );
    }

    #[test]
    fn a_piece_leans_with_a_slope_and_every_foot_goes_in() {
        // Stay uphill even where the ripple has its steepest downslope.
        let ground = |p: Vec2| 0.35 * p.x - 0.1 * p.y + (p.x * 0.7).sin() * 0.2;
        for model in [Model::Scree, Model::Crystals, Model::Shelf, Model::Adult] {
            let stand = Stand {
                at: Vec2::new(31.0, -12.0),
                yaw: 1.2,
                scale: Vec3::new(1.4, 2.1, 1.1),
                lift: 3.0,
            };
            let set = seat(model, stand, &[1.0, 0.5], ground);
            for size in [1.0, 0.5] {
                let drawn = set.with_scale(set.scale * size);
                for foot in model.feet() {
                    let p = drawn.transform_point(Vec3::from_array(*foot));
                    assert!(p.y <= ground(p.xz()) - BED + 1e-3, "{model:?} {p}");
                }
            }
            assert!(set.up().x < -0.15, "{model:?} leans away from the rise");
        }
    }

    #[test]
    fn a_taken_place_moves_a_piece_round_its_zone_or_leaves_it_out() {
        let mut plots = Plots::default();
        let want = |index, round| Want {
            key: (4, Piece::Scree, index),
            at: Vec2::new(40.0, 0.0),
            reach: 5.0,
            round,
        };
        plots.place(want(0, Some(Vec2::ZERO)), &|_| 0.0, |_| true);
        plots.place(want(1, Some(Vec2::ZERO)), &|_| 0.0, |_| true);
        plots.place(want(2, None), &|_| 0.0, |_| true);
        assert_eq!(plots.at(4, Piece::Scree, 0), Some(Vec2::new(40.0, 0.0)));
        let moved = plots.at(4, Piece::Scree, 1).unwrap();
        assert!((moved.length() - 40.0).abs() < 1e-3);
        assert!(moved.distance(Vec2::new(40.0, 0.0)) >= 10.0);
        assert_eq!(plots.at(4, Piece::Scree, 2), None);

        // A cliff at the first choice sends it on, and one all round keeps
        // it off the map.
        let cliff = |p: Vec2| if p.y.abs() < 12.0 { p.y * 2.0 } else { 24.0 };
        let mut plots = Plots::default();
        plots.place(want(3, Some(Vec2::ZERO)), &cliff, |_| true);
        assert!(plots.at(4, Piece::Scree, 3).unwrap().y.abs() > 12.0);
        plots.place(want(4, Some(Vec2::ZERO)), &|p| p.x * 2.0, |_| true);
        assert_eq!(plots.at(4, Piece::Scree, 4), None);
    }
}
