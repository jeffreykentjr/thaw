//! What a scientist carries, drawn as the thing it is, the station's raw
//! material cache and the departure depot. All read only the current
//! observation: a pack from the carried items, the cache from its public
//! slots, the depot from its loaded and required counts. Spectator recordings
//! do not include the cache, so they draw none.

use std::collections::BTreeMap;

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use super::iso_world::{AgentPartKind, IsoAgentPart};
use super::motion_plan::shown_cargo;
use super::station_layout::Layout;
use crate::focus::Focus;
use crate::fx::beats::{BeatKind, BeatTable};
use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{MapData, Replay, ReplayRes};
use crate::seat::SeatFrames;

/// The models of `thaw_cargo.glb`, in scene order (`build_cargo.py`).
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
#[repr(u8)]
pub(crate) enum Cargo {
    /// A closed tub: any item without a model of its own.
    Sealed,
    Ore,
    Crystal,
    Xenoflora,
    MoonIce,
    Obsidian,
    Silica,
    HeatCell,
    FuelRod,
    Filter,
    Building,
    Ceramic,
    Glass,
    Frostglass,
    Bay,
    /// `thaw_depot.glb`: the pod on its pad, and the mark of a unit owed.
    Pod,
    Cradle,
}

const COUNT: u8 = Cargo::Cradle as u8 + 1;

impl Cargo {
    /// The model of an item in either spelling, `HeatCell` or `heat_cell`.
    pub fn of(item: &str) -> Self {
        match crate::adapter::snake_case(item).as_str() {
            "geothermal_ore" => Self::Ore,
            "cryo_crystal" => Self::Crystal,
            "xenoflora_sample" => Self::Xenoflora,
            "moon_ice" => Self::MoonIce,
            "obsidian" => Self::Obsidian,
            "silica" => Self::Silica,
            "heat_cell" => Self::HeatCell,
            "fuel_rod" => Self::FuelRod,
            "filter_compound" => Self::Filter,
            "building_material" => Self::Building,
            "ceramic" => Self::Ceramic,
            "glass" => Self::Glass,
            "frostglass" => Self::Frostglass,
            _ => Self::Sealed,
        }
    }

    fn path(scene: u8) -> String {
        match scene.checked_sub(Self::Pod as u8) {
            Some(scene) => format!("embedded://mesh/thaw_depot.glb#Scene{scene}"),
            None => format!("embedded://mesh/thaw_cargo.glb#Scene{scene}"),
        }
    }
}

/// Every model, loaded once so a pack never waits for one mid-mission.
#[derive(Resource)]
pub(crate) struct CargoModels(Vec<Handle<bevy::world_serialization::WorldAsset>>);

pub(super) fn load(mut commands: Commands, server: Res<AssetServer>) {
    let models = (0..COUNT).map(|s| server.load(Cargo::path(s)));
    commands.insert_resource(CargoModels(models.collect()));
}

impl CargoModels {
    fn get(&self, cargo: Cargo) -> &Handle<bevy::world_serialization::WorldAsset> {
        &self.0[cargo as usize]
    }
}

/// The model for each occupied slot of a carried list such as
/// `["heat_cell x2"]`. A slot holds a stack of one item, so a full pack shows
/// four kinds at most and never hides one behind the size of another.
pub(crate) fn packed(carrying: &[String]) -> impl Iterator<Item = Cargo> {
    carrying.iter().take(4).map(|entry| {
        let item = entry.rsplit_once(" x").map_or(entry.as_str(), |(i, _)| i);
        Cargo::of(item)
    })
}

/// What the hand holds in the deposit under the playhead, or carries now.
/// After the impact the frame shows what is left, so look just before it.
fn in_hand(replay: &Replay, agent: usize, tick: f32) -> Option<Cargo> {
    if let Some((beat, _)) = replay
        .table::<BeatTable>()
        .and_then(|table| table.active(agent, tick))
        && beat.kind == BeatKind::Deposit
    {
        let before = replay.try_frame(beat.observed_tick() as f32 - 0.5)?;
        let carrying = &before.agents.get(agent)?.carrying;
        return Some(
            beat.handoff
                .and_then(|i| packed(carrying).nth(i))
                .unwrap_or(Cargo::Sealed),
        );
    }
    packed(shown_cargo(replay, agent, tick)?).next()
}

/// Give each occupied pack slot, and the glove, the model of its item.
#[allow(clippy::type_complexity)]
pub(super) fn dress(
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    focus: Res<Focus>,
    models: Res<CargoModels>,
    mut slots: Query<(&IsoAgentPart, &mut WorldAssetRoot), Without<crate::ego::HeldCargo>>,
    mut held: Query<&mut WorldAssetRoot, With<crate::ego::HeldCargo>>,
) {
    let mut packs: BTreeMap<usize, Vec<Cargo>> = BTreeMap::new();
    for (part, mut root) in &mut slots {
        let AgentPartKind::CargoSlot(slot) = part.kind else {
            continue;
        };
        let pack = packs.entry(part.agent).or_insert_with(|| {
            shown_cargo(&replay, part.agent, playback.tick)
                .map_or_else(Vec::new, |carrying| packed(carrying).collect())
        });
        // An empty slot is hidden; it keeps its last model.
        if let Some(cargo) = pack.get(slot) {
            root.set_if_neq(WorldAssetRoot(models.get(*cargo).clone()));
        }
    }
    let agent = crate::ego::ego_scientist(&replay, *focus);
    if let Some(cargo) = in_hand(&replay, agent, playback.tick) {
        for mut root in &mut held {
            root.set_if_neq(WorldAssetRoot(models.get(cargo).clone()));
        }
    }
}

/// Tub size on the stand, in viewer units per meter, near what a pack shows.
const TUB: f32 = 8.7;
/// Between the middles of neighboring stands, and of rows.
const STAND: Vec2 = Vec2::new(9.4, 9.5);

/// Stands in a row. A compact block finds room in the yard.
fn per_row(slots: usize) -> usize {
    (slots as f32).sqrt().ceil().max(1.) as usize
}
/// Tubs on each of the stand's two steps, front first. A usual stack is five.
const PER_STEP: usize = 3;

fn place(i: usize) -> Vec3 {
    let x = (i % PER_STEP) as f32 - 1.;
    let (y, z) = [(2.64, 1.75), (5.24, -1.75)][i / PER_STEP];
    Vec3::new(x * 2.75, y, z)
}

/// The depot pod's steps, front first: height and depth of each top. They
/// and the places match `build_depot.py`.
const STEPS: [(f32, f32); 3] = [(5.5, 3.5), (7.6, 0.), (10.6, -3.5)];
const COLUMNS: usize = 6;
const PAD: Vec2 = Vec2::new(27., 21.);
/// The pad's top above its origin.
const PAD_TOP: f32 = 0.8;
/// The depot's slot among the pieces, past any cache slot.
const DEPOT: usize = usize::MAX;

/// What stands on each place of the pod: a loaded good, or a cradle for one
/// still owed. Goods that need more places than there are share them out, and
/// a good's last place fills only when all of it is loaded.
fn hold(goods: &[(Cargo, u32, u32)]) -> Vec<(usize, Cargo)> {
    let places = STEPS.len() * COLUMNS;
    let goods: Vec<_> = goods.iter().filter(|g| g.1.max(g.2) > 0).collect();
    let units = |g: &(Cargo, u32, u32)| g.1.max(g.2) as usize;
    let total: usize = goods.iter().map(|g| units(g)).sum();
    // Leave each good a place before sharing out the rest.
    let spare = places.saturating_sub(goods.len());
    let shares: Vec<usize> = goods
        .iter()
        .map(|g| {
            if total <= places {
                units(g)
            } else {
                1 + (units(g) - 1) * spare / (total - goods.len()).max(1)
            }
        })
        .collect();
    // A step to each good reads best, when they fit that way.
    let stepped = goods.len() <= STEPS.len() && shares.iter().all(|n| *n <= COLUMNS);
    let mut out = Vec::new();
    let mut next = 0;
    for (k, (good, share)) in goods.iter().zip(&shares).enumerate() {
        let start = if stepped { k * COLUMNS } else { next };
        let loaded = if good.1 >= good.2 {
            *share
        } else {
            (good.1 as usize * share)
                .div_ceil(units(good))
                .min(share - 1)
        };
        for i in 0..*share {
            let model = if i < loaded { good.0 } else { Cargo::Cradle };
            out.push((start + i, model));
        }
        next = start + share;
    }
    out.retain(|(place, _)| *place < places);
    out
}

/// The pod on its pad at `at`, with its load.
fn pod(goods: &[(Cargo, u32, u32)], at: Vec3) -> BTreeMap<Stock, Transform> {
    let root = Transform::from_translation(at).with_rotation(facing());
    let mut out = BTreeMap::from([(Stock(DEPOT, 0, Cargo::Pod), root)]);
    for (place, model) in hold(goods) {
        let (top, z) = STEPS[place / COLUMNS];
        let x = ((place % COLUMNS) as f32 - 2.5) * 2.9;
        let on = if model == Cargo::Cradle {
            Transform::from_xyz(x, top, z)
        } else {
            let turn = 0.12 * (place as f32 * 2.4).sin();
            Transform::from_xyz(x, top + 1.72, z)
                .with_rotation(Quat::from_rotation_y(turn))
                .with_scale(Vec3::splat(TUB))
        };
        out.insert(Stock(DEPOT, place + 1, model), root.mul_transform(on));
    }
    out
}

/// One piece of the cache or depot: its slot, its place in the slot (0 the
/// stand itself) and its model.
#[derive(Component, Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub(super) struct Stock(usize, usize, Cargo);

/// The station's door and the map camera both look this way.
const FRONT: Vec2 = Vec2::new(
    -std::f32::consts::FRAC_1_SQRT_2,
    std::f32::consts::FRAC_1_SQRT_2,
);

/// Turns the stands' +Z to `FRONT`.
fn facing() -> Quat {
    Quat::from_rotation_y(-std::f32::consts::FRAC_PI_4)
}

/// Clear ground in the station's yard for a block of `size`, from public map
/// data alone. The observation says the cache and the depot are at the
/// station and no more. `taken` is ground another block already holds.
fn yard(
    map: &MapData,
    camp: Vec2,
    size: Vec2,
    taken: Option<(Vec2, f32)>,
    station: Option<&Layout>,
    ground: impl Fn(Vec2) -> f32,
) -> Vec2 {
    let reach = size.length() * 0.5;
    let walks: Vec<Vec<Vec2>> = station.map_or_else(Vec::new, |station| {
        let dense = |walk: &[Vec2]| {
            let legs = walk.windows(2);
            legs.flat_map(|l| (0..=16).map(|k| l[0].lerp(l[1], k as f32 / 16.)))
                .collect()
        };
        station.walks(map).iter().map(|walk| dense(walk)).collect()
    });
    let clearance = |at: Vec2| {
        let p = camp + at;
        let straight = if station.is_some() {
            &[]
        } else {
            &map.routes[..]
        };
        let roads = straight.iter().map(|route| {
            let a = Vec2::from(route.a);
            let d = Vec2::from(route.b) - a;
            let t = ((p - a).dot(d) / d.length_squared().max(0.01)).clamp(0., 1.);
            p.distance(a + d * t) - 4.0
        });
        let boxes: &[_] = match station {
            Some(_) => &[],
            None => &crate::ego::STATION_SOLIDS,
        };
        let walls = boxes.iter().map(|&(lo, hi)| {
            let near = at.clamp(Vec2::from(lo), Vec2::from(hi));
            at.distance(near)
        });
        let modules = station.map_or(f32::MAX, |station| station.room(p));
        // Round measured modules the crew leaves the straight roads.
        let crew = walks.iter().flatten().map(|step| {
            let local = (facing().inverse() * (*step - p).extend(0.).xzy()).xz();
            let off = (local.abs() - size * 0.5).max(Vec2::ZERO).length();
            off - 6.0 + reach
        });
        let hab = at.length() - crate::ego::STATION_HAB;
        // Leave the crew room at the door.
        let door = at.distance(FRONT * 32.) - 14.;
        let taken = taken.map_or(f32::MAX, |(other, radius)| p.distance(other) - radius);
        roads
            .chain(walls)
            .chain(crew)
            .chain([hab, door, taken, modules])
            .fold(f32::MAX, f32::min)
            - reach
    };
    let rings = if station.is_some() { 7 } else { 5 };
    let spots = (0..rings).flat_map(|ring| {
        (0..32).map(move |k| {
            Vec2::from_angle(k as f32 * std::f32::consts::TAU / 32.) * (34. + 7. * ring as f32)
        })
    });
    let bumps = |at: Vec2| {
        let (low, high) = levels(camp + at, size, &ground);
        high - low
    };
    // Enough room is enough: past that, prefer level ground, then the front
    // yard, close in, where the station does not hide the stock from the map.
    let score = |at: Vec2| {
        clearance(at).min(1.5) * 8. - bumps(at) * 1.5 + at.dot(FRONT) * 0.25 - at.length() * 0.1
    };
    camp + spots
        .max_by(|a, b| score(*a).total_cmp(&score(*b)))
        .unwrap_or(Vec2::Y * 60.)
}

/// The lowest and highest ground under a block.
fn levels(at: Vec2, size: Vec2, ground: impl Fn(Vec2) -> f32) -> (f32, f32) {
    (0..35)
        .map(|k| Vec2::new((k % 7) as f32 / 6. - 0.5, (k / 7) as f32 / 4. - 0.5))
        .map(|share| ground(at + (facing() * (share * size).extend(0.).xzy()).xz()))
        .fold((f32::MAX, f32::MIN), |(low, high), h| {
            (low.min(h), high.max(h))
        })
}

/// The stands share one level, since their legs reach below the ground.
fn shelves(slots: &[(Option<Cargo>, u32)], at: Vec3) -> BTreeMap<Stock, Transform> {
    let mut out = BTreeMap::new();
    let per_row = per_row(slots.len());
    for (k, (cargo, quantity)) in slots.iter().enumerate() {
        let column = (k % per_row) as f32 - (per_row as f32 - 1.) * 0.5;
        let row = (k / per_row) as f32 - ((slots.len() - 1) / per_row) as f32 * 0.5;
        let root = Transform::from_translation(
            at + facing() * Vec3::new(column * STAND.x, 0., -row * STAND.y),
        )
        .with_rotation(facing());
        out.insert(Stock(k, 0, Cargo::Bay), root);
        let Some(cargo) = cargo else { continue };
        for i in 0..(*quantity as usize).min(2 * PER_STEP) {
            // Set down by hand, so no two stand quite square.
            let turn = 0.16 * ((k * 7 + i) as f32 * 2.4).sin();
            let tub = Transform::from_translation(place(i))
                .with_rotation(Quat::from_rotation_y(turn))
                .with_scale(Vec3::splat(TUB));
            out.insert(Stock(k, i + 1, *cargo), root.mul_transform(tub));
        }
    }
    out
}

/// What the yard was last laid out for: the station, the cache's size,
/// whether there is a depot, the number of known roads and the modules drawn.
type Sited = (Vec2, Vec2, bool, usize, u64);

#[allow(clippy::too_many_arguments)]
pub(super) fn stock(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    seats: Option<Res<SeatFrames>>,
    models: Res<CargoModels>,
    mut spot: Local<Option<(Sited, [Vec2; 2])>>,
    mut pieces: Query<(&Stock, &mut Transform, &mut Visibility)>,
) {
    let mut wanted = BTreeMap::new();
    let seat = seats.as_deref().map(|frames| frames.at(playback.tick));
    let cache: Option<Vec<_>> =
        seat.flatten()
            .and_then(|frame| frame.cache.as_deref())
            .map(|slots| {
                let model = |item: &Option<String>| item.as_deref().map(Cargo::of);
                slots.iter().map(|(item, n)| (model(item), *n)).collect()
            });
    let depot: Option<Vec<_>> = match seat {
        Some(frame) => frame.and_then(|frame| frame.depot.as_deref()).map(|goods| {
            let good = |(item, n, need): &(String, u32, u32)| (Cargo::of(item), *n, *need);
            goods.iter().map(good).collect()
        }),
        None => replay
            .world
            .at(playback.tick)
            .and_then(|world| world.base.depot)
            .map(|counts| {
                [Cargo::HeatCell, Cargo::FuelRod, Cargo::Filter]
                    .into_iter()
                    .zip(counts)
                    .map(|(good, (n, need))| (good, n, need))
                    .collect()
            }),
    };
    if (cache.is_some() || depot.is_some())
        && let Some(camp) = replay.map.zones.iter().find(|z| z.is_outpost)
    {
        let regions = super::presentation::known_resource_regions(&replay, &fog);
        let ground = |p| super::iso_surface::visible_ground_height(p, &regions, &replay);
        let camp = Vec2::new(camp.x, camp.y);
        let slots = cache.as_ref().map_or(0, Vec::len);
        let across = per_row(slots);
        let size = STAND * Vec2::new(across as f32, slots.div_ceil(across) as f32);
        let key = (
            camp,
            size,
            depot.is_some(),
            replay.map.routes.len(),
            super::station_layout::revision(&replay),
        );
        let station = super::station_layout::inputs(&replay);
        let station = station.as_deref();
        let at = match *spot {
            Some((last, at)) if last == key => at,
            _ => {
                // The depot is what its mission is about: it chooses first.
                let pad = depot
                    .is_some()
                    .then(|| yard(&replay.map, camp, PAD, None, station, ground));
                let taken = pad.map(|pad| (pad, PAD.length() * 0.5 + 3.));
                let at = yard(&replay.map, camp, size, taken, station, ground);
                [at, pad.unwrap_or(camp)]
            }
        };
        *spot = Some((key, at));
        if let Some(slots) = cache.filter(|slots| !slots.is_empty()) {
            let (_, top) = levels(at[0], size, ground);
            wanted = shelves(&slots, Vec3::new(at[0].x, top - 0.3, at[0].y));
        }
        if let Some(goods) = depot {
            let (_, top) = levels(at[1], PAD, ground);
            wanted.extend(pod(
                &goods,
                Vec3::new(at[1].x, top - PAD_TOP * 0.5, at[1].y),
            ));
        }
    }
    for (piece, mut pose, mut visible) in &mut pieces {
        let place = wanted.remove(piece);
        if let Some(place) = place {
            pose.set_if_neq(place);
        }
        visible.set_if_neq(if place.is_some() {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        });
    }
    for (piece, pose) in wanted {
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            RenderLayers::layer(0),
            WorldAssetRoot(models.get(piece.2).clone()),
            pose,
            Visibility::Inherited,
            piece,
        ));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::Route;

    #[test]
    fn a_pack_shows_every_kind_of_good_in_it() {
        let list = |items: &[&str]| -> Vec<Cargo> {
            packed(&items.iter().map(|s| s.to_string()).collect::<Vec<_>>()).collect()
        };
        assert_eq!(
            list(&["geothermal_ore x5", "fuel_rod x1", "glass"]),
            [Cargo::Ore, Cargo::FuelRod, Cargo::Glass]
        );
        assert_eq!(Cargo::of("GeothermalOre"), Cargo::of("geothermal_ore"));
        // An unknown good is a closed tub, never a guess.
        assert_eq!(Cargo::of("amber_resin"), Cargo::Sealed);
    }

    #[test]
    fn a_delivery_keeps_its_model_even_with_spare_material_in_front() {
        use crate::fx::beats::IMPACT;
        use crate::replay::{AgentFrame, Frame};
        let mut replay = Replay::default();
        replay.episode.agent_count = 1;
        replay.episode.tick_rate = Some(60.);
        replay.register::<BeatTable>();
        let mut me = AgentFrame {
            action: "noop".into(),
            own_action_observed: true,
            own_inventory_complete: true,
            carrying: vec![
                "building_material x2".into(),
                "filter_compound x3".into(),
                "geothermal_ore x5".into(),
            ],
            ..default()
        };
        replay.push_frame(Frame {
            tick: 90,
            agents: vec![me.clone()],
            ..default()
        });
        me.last = Some("deposit".into());
        me.last_result = Some("success".into());
        me.last_tick = Some(100);
        me.carrying.remove(1);
        replay.push_frame(Frame {
            tick: 101,
            agents: vec![me.clone()],
            ..default()
        });
        let table = replay.table::<BeatTable>().unwrap();
        assert!(table.active(0, 100.).is_none());
        let (beat, _) = table.active(0, 101.).unwrap();
        assert_eq!((beat.handoff, beat.lane), (Some(1), "biofilter"));
        let contact = beat.start + IMPACT * beat.length;
        for t in [contact - 1., contact + 1.] {
            assert_eq!(in_hand(&replay, 0, t), Some(Cargo::Filter));
        }
        assert_eq!(shown_cargo(&replay, 0, contact - 1.).unwrap().len(), 3);
        assert_eq!(shown_cargo(&replay, 0, contact + 1.).unwrap().len(), 2);

        // A correction with an incomplete inventory must remove the inference.
        me.own_inventory_complete = false;
        replay.push_frame(Frame {
            tick: 101,
            agents: vec![me],
            ..default()
        });
        assert_eq!(in_hand(&replay, 0, contact), Some(Cargo::Sealed));
    }

    #[test]
    fn the_cache_shelves_one_tub_per_observed_unit() {
        let slots = [(Some(Cargo::Ore), 5), (None, 0), (Some(Cargo::Crystal), 1)];
        let out = shelves(&slots, Vec3::ZERO);
        let count = |slot, cargo| out.keys().filter(|s| s.0 == slot && s.2 == cargo).count();
        assert_eq!([0, 1, 2].map(|slot| count(slot, Cargo::Bay)), [1, 1, 1]);
        assert_eq!((count(0, Cargo::Ore), count(2, Cargo::Crystal)), (5, 1));
        assert_eq!(out.len(), 9);
    }

    #[test]
    fn the_cache_stands_clear_of_the_station_and_its_roads() {
        let camp = Vec2::new(100., -40.);
        let mut map = MapData::default();
        for (k, end) in [[400., -40.], [100., 260.], [-200., -40.]]
            .iter()
            .enumerate()
        {
            map.routes.push(Route {
                id: Some(k as u32),
                a: camp.into(),
                b: *end,
                length: None,
            });
        }
        let size = STAND * 2.;
        let cache = yard(&map, camp, size, None, None, |_| 0.);
        let at = cache - camp;
        let reach = size.y * 0.5;
        assert!(at.length() > crate::ego::STATION_HAB + reach, "{at}");
        for (lo, hi) in crate::ego::STATION_SOLIDS {
            assert!(at.distance(at.clamp(lo.into(), hi.into())) > reach, "{at}");
        }
        assert!(at.distance(FRONT * 32.) > 14., "in the doorway at {at}");
        let near = size.length() * 0.5;
        let pad = yard(&map, camp, PAD, Some((cache, near)), None, |_| 0.);
        assert!(pad.distance(cache) > near + PAD.length() * 0.5, "{pad}");
    }

    #[test]
    fn the_hold_shows_what_is_loaded_and_what_is_owed() {
        let count = |load: &[(usize, Cargo)], good| load.iter().filter(|p| p.1 == good).count();
        // Two of three heat cells, no rods of two, and nothing asked of the
        // filter compound: a step each for the two goods.
        let load = hold(&[
            (Cargo::HeatCell, 2, 3),
            (Cargo::FuelRod, 0, 2),
            (Cargo::Filter, 0, 0),
        ]);
        assert_eq!(count(&load, Cargo::HeatCell), 2);
        assert_eq!(count(&load, Cargo::Cradle), 3);
        assert!(load.contains(&(COLUMNS, Cargo::Cradle)));
        // Forty units share eighteen places; one short is not full.
        let load = hold(&[(Cargo::HeatCell, 19, 20), (Cargo::Frostglass, 20, 20)]);
        assert!(load.len() <= 18 && load.iter().all(|p| p.0 < 18));
        assert_eq!(count(&load, Cargo::Cradle), 1);
        // More goods than steps still give each its own places.
        let load = hold(&[
            (Cargo::HeatCell, 1, 4),
            (Cargo::FuelRod, 1, 4),
            (Cargo::Filter, 1, 4),
            (Cargo::Ceramic, 1, 4),
        ]);
        assert_eq!((load.len(), count(&load, Cargo::Cradle)), (16, 12));
    }

    #[test]
    fn the_crew_walks_clear_of_the_bench_and_the_depot() {
        let mut replay = Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap();
        let zone = replay.map.zones.iter_mut().find(|z| z.is_outpost).unwrap();
        (zone.x, zone.y) = (0., 0.);
        let to = |b| Route {
            id: None,
            a: [0., 0.],
            b,
            length: None,
        };
        replay.map.routes = [[-355., 0.], [-300., -320.], [360., -100.], [80., 345.]]
            .map(to)
            .into();
        let mut app = super::super::station_layout::tests::bench_app(ReplayRes(replay));
        let layout = super::super::station_layout::tests::wait(&mut app);
        let map = &app.world().resource::<ReplayRes>().map;
        let walks = layout.walks(map);
        assert_eq!(walks.len(), 16);
        let pad = yard(map, Vec2::ZERO, PAD, None, Some(&layout), |_| 0.);
        assert!(
            pad.dot(FRONT) > 20.,
            "the depot is behind the station, at {pad}"
        );
        for leg in walks.iter().flat_map(|walk| walk.windows(2)) {
            for k in 0..=40 {
                let at = leg[0].lerp(leg[1], k as f32 / 40.);
                let room = layout.room(at);
                assert!(room > 5.5, "a suit at {at} is {room} from the bench");
                let local = facing().inverse() * (at - pad).extend(0.).xzy();
                let off = (local.xz().abs() - PAD * 0.5).max(Vec2::ZERO).length();
                assert!(off > 5.5, "a suit at {at} is {off} from the depot at {pad}");
            }
        }
    }
}
