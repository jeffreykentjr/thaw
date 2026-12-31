//! Moving parts of observed structures, route barriers and the research array.
//! The glTF scenes share materials and are rooted at their mechanical pivots.
//! Visibility and articulation come from the playhead, including on a rewind.

use std::any::Any;
use std::collections::{BTreeMap, HashMap};

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use super::iso_surface::visible_ground_height;
use super::presentation::{self, Site};
use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::{
    ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, ReplayRes, StructureFrame,
};
use crate::seat::SeatFrames;

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
#[repr(u8)]
enum Part {
    Mast,
    Dish,
    Fractured,
    Link,
    Warning,
    Lab,
    Collector,
    Damaged,
    Pivot,
    Barrier,
    Clear,
    Hold,
    Receiver,
    Wing,
    Rhizomes,
    Cups,
    Console,
    Signal,
    Ready,
}

impl Part {
    fn scene(self) -> String {
        match self {
            Self::Rhizomes => "embedded://mesh/thaw_moss_colony.glb#Scene1".into(),
            Self::Cups => "embedded://mesh/thaw_moss_colony.glb#Scene2".into(),
            _ => format!("embedded://mesh/thaw_fieldworks.glb#Scene{}", self as u8),
        }
    }
}

pub(super) fn base(kind: &str) -> String {
    match kind {
        "comm_relay" => Part::Mast.scene(),
        "field_station" => Part::Lab.scene(),
        _ => "embedded://mesh/thaw_transect_hub.glb#Scene0".into(),
    }
}

/// Do not manufacture a gate on an ordinary route or reveal a future
/// closure. Floods have their own standing water and foam.
#[derive(Clone, Default)]
struct Crossings(HashMap<u32, ChangeList<bool>>);

impl DerivedTable for Crossings {
    fn push(&mut self, _: &EpisodeInfo, _: &MapData, frame: &Frame) {
        for route in frame.routes.iter().flatten() {
            let blocked = !route.ok && route.terrain != "flooded";
            if blocked || self.0.contains_key(&route.id) {
                self.0.entry(route.id).or_default().set(frame.tick, blocked);
            }
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        self.0.retain(|_, history| {
            history.truncate_from(tick);
            !history.is_empty()
        });
    }

    fn clear(&mut self) {
        self.0.clear();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Crossings>();
}

fn ease(value: f32) -> f32 {
    let x = value.clamp(0., 1.);
    x * x * (3. - 2. * x)
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
enum Mount {
    Building(u32),
    /// A building still going up, by its site.
    Raising(u64),
    Route(u32, u8),
    Roof(u8),
    Colony(u64),
    Control(u32),
}

#[derive(Component, Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub(super) struct Fitting(Mount, Part);

impl Fitting {
    /// The living node this belongs to, if it is part of one.
    pub(super) fn colony(&self) -> Option<u64> {
        match self.0 {
            Mount::Colony(node) => Some(node),
            _ => None,
        }
    }
}

/// Retain hidden variants so a repair never waits on a second GLB load.
type Layout = BTreeMap<Fitting, Option<Transform>>;

/// How a dish and a collector rest without power, as they go up.
const DISH_REST: f32 = -0.61;
const COLLECTOR_REST: f32 = -0.34;
/// How high each sits on its building.
const DISH_HEIGHT: f32 = 13.84;
const COLLECTOR_HEIGHT: f32 = 13.72;

/// The head of a building going up rides on the model rising under it, so
/// a relay is seen to be one from the start. The root's height is the
/// share built so far; the head keeps its own shape.
fn raise(parts: &mut Layout, id: u64, kind: &str, root: &Transform) {
    let (part, height, rest) = match kind {
        "comm_relay" => (Part::Dish, DISH_HEIGHT, Quat::from_rotation_y(DISH_REST)),
        "field_station" => (
            Part::Collector,
            COLLECTOR_HEIGHT,
            Quat::from_rotation_z(COLLECTOR_REST),
        ),
        _ => return,
    };
    let head = Transform {
        translation: root.transform_point(Vec3::Y * height),
        rotation: root.rotation * rest,
        scale: Vec3::splat(root.scale.x),
    };
    parts.insert(Fitting(Mount::Raising(id), part), Some(head));
}

/// `awake` is how far a building just finished has come to life, 0 to 1:
/// its head starts to turn from where it rested while going up.
fn machinery(
    parts: &mut Layout,
    structure: &StructureFrame,
    root: &Transform,
    tick: f32,
    awake: f32,
) {
    let mounted = Mount::Building(structure.id);
    let mut set = |part, active: bool, height, rotation| {
        let local = Transform::from_xyz(0., height, 0.).with_rotation(rotation);
        parts.insert(
            Fitting(mounted, part),
            active.then(|| root.mul_transform(local)),
        );
    };
    let damaged = structure.hp < 0.75;
    let powered = structure.op && structure.hp > 0.;
    match structure.kind.as_str() {
        "comm_relay" => {
            // Link availability and the repair state are independent. A hit
            // can tear a reflector sector away without taking the relay down.
            let yaw = if powered {
                let sweep = if damaged { 0.18 } else { 0.65 };
                let turn = 0.39 + (tick * 0.014 + structure.id as f32 * 0.31).sin() * sweep;
                DISH_REST + (turn - DISH_REST) * awake
            } else {
                DISH_REST
            };
            let heading = Quat::from_rotation_y(yaw);
            set(Part::Dish, !damaged, DISH_HEIGHT, heading);
            set(Part::Fractured, damaged, DISH_HEIGHT, heading);
            set(Part::Link, powered, 10.08, Quat::IDENTITY);
            set(
                Part::Warning,
                structure.hp < 0.99 || !powered,
                5.22,
                Quat::from_rotation_y(tick * 0.037),
            );
        }
        "field_station" => {
            let tilt = if powered {
                COLLECTOR_REST + ((tick * 0.012).sin() * 0.14 - COLLECTOR_REST) * awake
            } else {
                COLLECTOR_REST
            };
            let axis = Quat::from_rotation_z(tilt);
            set(Part::Collector, !damaged && powered, COLLECTOR_HEIGHT, axis);
            set(Part::Damaged, damaged || !powered, COLLECTOR_HEIGHT, axis);
        }
        _ => {}
    }
}

/// The inspection collar sits above the link lamp and below the dish bearing.
/// Face one bank toward the build site, where the crew stands for repairs.
fn console_pose(root: &Transform, site: &StructureFrame) -> Transform {
    let toward = Vec2::new(site.x, site.y) - root.translation.xz();
    root.mul_transform(
        Transform::from_xyz(0., 12.42, 0.)
            .with_rotation(Quat::from_rotation_y(toward.x.atan2(toward.y))),
    )
}

/// One repair restores a quarter. Keep the partial cell so the last ten
/// percent of damage still reads after a repair at Rime Shelf.
fn cells(hp: f32) -> [f32; 4] {
    std::array::from_fn(|i| (hp * 4. - i as f32).clamp(0., 1.))
}

/// A sealed four-sided console. The face tilts up toward the helmet. Tall
/// enamel bars show intact sections, short amber dashes show missing ones.
fn relay_console(hp: f32) -> Mesh {
    use bevy::asset::RenderAssetUsages;
    use bevy::mesh::PrimitiveTopology;
    let mut positions = Vec::new();
    let mut normals = Vec::new();
    let mut colors = Vec::new();
    let steel = [0.21, 0.32, 0.37, 1.];
    let enamel = [0.72, 0.86, 0.84, 1.];
    let seal = [0.009, 0.018, 0.028, 1.];
    let intact = [0.27, 1., 0.93, 1.];
    let damage = [1., 0.34, 0.035, 1.];
    for side in 0..4 {
        let turn = Quat::from_rotation_y(side as f32 * std::f32::consts::FRAC_PI_2);
        let mut quad = |a: Vec3, b: Vec3, c: Vec3, d: Vec3, color: [f32; 4]| {
            let normal = turn * (b - a).cross(c - a).normalize();
            for p in [a, b, c, a, c, d] {
                positions.push((turn * p).to_array());
                normals.push(normal.to_array());
                colors.push(color);
            }
        };
        // The rolled edges tuck into the mast. Each side meets the next at
        // the corners, including the sloped face between the two lips.
        let profile: [(f32, f32, [f32; 4]); 6] = [
            (-0.77, 0.7, steel),
            (-0.69, 2.08, enamel),
            (-0.58, 2.08, seal),
            (0.58, 1.79, steel),
            (0.71, 1.73, enamel),
            (0.78, 0.7, steel),
        ];
        for span in profile.windows(2) {
            let (y, r, color) = span[0];
            let (top, end, _) = span[1];
            quad(
                Vec3::new(-r, y, r),
                Vec3::new(r, y, r),
                Vec3::new(end, top, end),
                Vec3::new(-end, top, end),
                color,
            );
        }
        let mut mark = |left: f32, right: f32, half: f32, color| {
            let p = |x, y| Vec3::new(x, y, 1.96 - y * 0.25);
            quad(
                p(left, -half),
                p(right, -half),
                p(right, half),
                p(left, half),
                color,
            );
        };
        for x in [-1.7, 1.7] {
            mark(x - 0.045, x + 0.045, 0.42, steel);
        }
        for (i, fill) in cells(hp).into_iter().enumerate() {
            let left = -1.47 + 0.76 * i as f32;
            let edge = left + fill * 0.66;
            if edge > left {
                mark(left, edge, 0.44, intact);
            }
            if edge < left + 0.66 {
                mark(edge, left + 0.66, 0.13, damage);
            }
        }
    }
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::default(),
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
    .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, colors)
}

#[derive(Component)]
pub(super) struct RelayConsole {
    id: u32,
    hp: f32,
}

type ConsoleParts = (
    Entity,
    &'static mut RelayConsole,
    &'static Mesh3d,
    &'static Transform,
);

#[derive(bevy::ecs::system::SystemParam)]
pub(super) struct Consoles<'w, 's> {
    meshes: ResMut<'w, Assets<Mesh>>,
    materials: ResMut<'w, Assets<StandardMaterial>>,
    shown: Query<'w, 's, ConsoleParts, Without<Fitting>>,
}

impl Consoles<'_, '_> {
    fn draw(&mut self, commands: &mut Commands, mut wanted: BTreeMap<u32, (Transform, f32)>) {
        for (entity, mut panel, mesh, pose) in &mut self.shown {
            let Some((at, hp)) = wanted.remove(&panel.id) else {
                commands.entity(entity).despawn();
                continue;
            };
            if *pose != at {
                commands.entity(entity).insert(at);
            }
            if panel.hp != hp
                && let Some(mut current) = self.meshes.get_mut(&mesh.0)
            {
                *current = relay_console(hp);
                panel.hp = hp;
            }
        }
        for (id, (pose, hp)) in wanted {
            commands.spawn((
                DespawnOnExit(ViewState::Ready),
                RenderLayers::layer(0),
                RelayConsole { id, hp },
                Mesh3d(self.meshes.add(relay_console(hp))),
                MeshMaterial3d(self.materials.add(StandardMaterial {
                    unlit: true,
                    ..default()
                })),
                pose,
            ));
        }
    }
}

pub(super) const PIVOT_DISTANCE: f32 = 8.65;
pub(super) const ARM_HEIGHT: f32 = 5.61;

fn gates(
    layout: &mut Layout,
    id: u32,
    endpoints: [Vec2; 2],
    open: bool,
    travel: f32,
    ground: impl Fn(Vec2) -> f32,
) {
    let [a, b] = endpoints;
    let road = b - a;
    if !road.is_finite() || road.length_squared() < 1.0 {
        return;
    }
    let center = a.lerp(b, 0.5);
    let side = Vec2::new(-road.y, road.x).normalize();
    let left = center - side * PIVOT_DISTANCE;
    let right = center + side * PIVOT_DISTANCE;
    // Both ends of a closed barrier meet at one height on a side slope.
    let heights = [ground(left), ground(right)];
    let rise = (heights[1] - heights[0]).atan2(PIVOT_DISTANCE * 2.);
    for (k, position) in [left, right].into_iter().enumerate() {
        let sign = if k == 0 { 1.0 } else { -1.0 };
        let angle = -(side.y * sign).atan2(side.x * sign);
        let root = Transform::from_xyz(position.x, heights[k], position.y)
            .with_rotation(Quat::from_rotation_y(angle));
        let hinge = Transform::from_xyz(0., ARM_HEIGHT, 0.).with_rotation(Quat::from_rotation_z(
            (1. - travel) * sign * rise + travel * 1.46,
        ));
        let mount = Mount::Route(id, k as u8);
        layout.insert(Fitting(mount, Part::Pivot), Some(root));
        layout.insert(
            Fitting(mount, Part::Barrier),
            Some(root.mul_transform(hinge)),
        );
        layout.insert(Fitting(mount, Part::Clear), open.then_some(root));
        layout.insert(Fitting(mount, Part::Hold), (!open).then_some(root));
    }
}

fn research(layout: &mut Layout, camp: Vec2, count: usize, tick: f32, deployment: f32) {
    if count == 0 {
        return;
    }
    // Top of polar_station's pressure dome, including its half-unit mount.
    let base = Transform::from_xyz(camp.x, super::iso_world::height_at(camp) + 32.72, camp.y);
    layout.insert(Fitting(Mount::Roof(0), Part::Receiver), Some(base));
    let pairs = count.min(3);
    for i in 0..2 * pairs {
        let angle = tick * 0.003
            + (i / 2) as f32 * std::f32::consts::FRAC_PI_3
            + (i % 2) as f32 * std::f32::consts::PI;
        let yaw = Quat::from_rotation_y(angle);
        let tilt = if i / 2 + 1 == pairs {
            1.12 * (1. - deployment)
        } else {
            0.0
        };
        let hinge = Transform::from_translation(Vec3::Y * 3.68 + yaw * Vec3::X * 0.94)
            .with_rotation(yaw * Quat::from_rotation_z(tilt + 0.13));
        layout.insert(
            Fitting(Mount::Roof(i as u8), Part::Wing),
            Some(base.mul_transform(hinge)),
        );
    }
}

/// Where a zone's `slot`th control stands. Offers carry no position, so this
/// is the clearest spot beside the zone's marker, from public map data alone.
fn control_spot(
    map: &MapData,
    avoid: &[(Vec2, f32)],
    zone: &crate::replay::Zone,
    slot: usize,
) -> Vec2 {
    let center = Vec2::new(zone.x, zone.y);
    let reach = if zone.is_outpost { 60. } else { 17. };
    let clearance = |p: Vec2| {
        let road = map.routes.iter().map(|route| {
            let a = Vec2::from(route.a);
            let d = Vec2::from(route.b) - a;
            let t = ((p - a).dot(d) / d.length_squared().max(0.01)).clamp(0., 1.);
            p.distance(a + d * t)
        });
        let near = avoid.iter().map(|(at, reach)| p.distance(*at) - reach);
        // Prefer the far side of the marker, where the front faces the map camera.
        road.chain(near).fold(24., f32::min) - (p.y - center.y) * 0.4
    };
    let mut spots: Vec<Vec2> = (0..24)
        .map(|k| center + Vec2::from_angle(k as f32 * std::f32::consts::TAU / 24.) * reach)
        .collect();
    spots.sort_by(|a, b| clearance(*b).total_cmp(&clearance(*a)));
    let mut chosen: Vec<Vec2> = Vec::new();
    for spot in &spots {
        if chosen.iter().all(|other| other.distance(*spot) > 14.) {
            chosen.push(*spot);
        }
    }
    chosen
        .get(slot)
        .copied()
        .unwrap_or(spots[slot % spots.len()])
}

/// A console with its signal arm up and lamps lit while the control is
/// unused. The arm drops when it is used and stays down.
fn control(layout: &mut Layout, id: u32, root: Transform, used: f32) {
    let mount = Mount::Control(id);
    let arm = Transform::from_xyz(0., 16.6, -1.1)
        .with_rotation(Quat::from_rotation_z(0.62 - 2.02 * used));
    layout.insert(Fitting(mount, Part::Console), Some(root));
    layout.insert(Fitting(mount, Part::Signal), Some(root.mul_transform(arm)));
    layout.insert(Fitting(mount, Part::Ready), (used <= 0.).then_some(root));
}

/// Every control the seat has been offered by `tick`: its zone, and the tick
/// it was first seen used with whether the seat watched it happen.
fn known_controls(frames: &SeatFrames, tick: f32) -> BTreeMap<u32, (u32, Option<(u64, bool)>)> {
    let mut known = BTreeMap::new();
    let mut before: &[crate::seat::model::SeatControl] = &[];
    for frame in frames.0.iter().take_while(|f| f.tick as f32 <= tick) {
        for offer in &frame.controls {
            let (_, used) = known.entry(offer.id).or_insert((offer.zone, None));
            if offer.used && used.is_none() {
                let watched = before.iter().any(|b| b.id == offer.id);
                *used = Some((frame.tick, watched));
            }
        }
        before = &frame.controls;
    }
    known
}

/// A cut colony keeps its rhizomes. Only current, observed stock can
/// inflate the fertile cups. The central work surface never moves.
fn colony(layout: &mut Layout, id: u64, root: Transform, stock: f32, tick: f32) {
    let stage = Mount::Colony(id);
    layout.insert(Fitting(stage, Part::Rhizomes), Some(root));
    let growth = ease(stock);
    let sway = (tick * 0.071 + (id % 13) as f32).sin() * 0.038 * growth;
    let pose = Transform::from_rotation(Quat::from_rotation_z(sway)).with_scale(Vec3::new(
        1.,
        0.08 + 0.92 * growth,
        1.,
    ));
    layout.insert(
        Fitting(stage, Part::Cups),
        (stock > 0.).then(|| root.mul_transform(pose)),
    );
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(super) fn update(
    mut commands: Commands,
    server: Res<AssetServer>,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    seats: Option<Res<SeatFrames>>,
    sites: Query<(&Site, &Transform, &Visibility), Without<Fitting>>,
    colonies: Query<
        (&super::iso_geothermal_site::WarmCrevice, &Transform),
        (
            Without<Fitting>,
            Without<super::surface_layers::StagedLayer>,
        ),
    >,
    mut parts: Query<(&Fitting, &mut Transform, &mut Visibility)>,
    mut consoles: Consoles,
) {
    let tick = playback.tick;
    let mut layout = Layout::new();
    let mut panels = BTreeMap::new();
    if let Some(frame) = replay.try_frame(tick) {
        for (plant, root) in &colonies {
            let id = plant.0;
            if !super::iso_geothermal_site::node_current(&fog, id) {
                continue;
            }
            let Some(node) = replay.map.resources.iter().find(|n| n.id == id) else {
                continue;
            };
            if !super::regions::region_known(&fog, node.zone_id) {
                continue;
            }
            let Some(limit) = node.quantity_max.filter(|q| *q > 0.) else {
                continue;
            };
            let Some(observed) = frame.nodes.iter().flatten().find(|n| n.id == id) else {
                continue;
            };
            // A seat's last count can predate the blight it was told of.
            let stock = observed.q / limit * super::blight::alive(&replay, id, tick);
            colony(&mut layout, id, *root, stock, tick);
        }
        let built = replay.table::<crate::worldstate::History>();
        for (site, root, visible) in &sites {
            if *visible != Visibility::Hidden
                && let Some((id, kind)) = site.raising()
            {
                raise(&mut layout, id, kind, root);
            }
            if *visible != Visibility::Hidden
                && let Some(structure) = site.mechanism(frame)
            {
                let awake = built
                    .and_then(|h| h.structure_built(structure.id))
                    .map_or(1., |since| ease((tick - since as f32) / 60.));
                machinery(&mut layout, structure, root, tick, awake);
                if structure.kind == "comm_relay" && structure.hp.is_finite() {
                    panels.insert(structure.id, (console_pose(root, structure), structure.hp));
                }
            }
        }
        let seats = seats.as_deref();
        let seat = seats.and_then(|frames| frames.at(tick));
        let view = crate::worldstate::View::new(&replay, seats, &fog);
        if let Some(snapshot) = seat
            && snapshot.research_count != 0
            && presentation::station_layout().is_none()
            && !super::basin::matches(&replay.map)
            && let Some(camp) = replay
                .map
                .zones
                .iter()
                .find(|z| z.is_outpost && view.zone_in_view(z.id))
        {
            let then = seats.and_then(|frames| frames.at(tick - 45.));
            let start = if then.is_some_and(|prev| prev.research_count < snapshot.research_count) {
                seats
                    .and_then(|frames| {
                        let i = frames.0.partition_point(|f| f.tick as f32 <= tick);
                        frames.0[..i]
                            .iter()
                            .rev()
                            .take_while(|f| f.research_count == snapshot.research_count)
                            .last()
                    })
                    .map_or(tick, |f| f.tick as f32)
            } else {
                tick - 45.
            };
            research(
                &mut layout,
                Vec2::new(camp.x, camp.y),
                snapshot.research_count,
                tick,
                ease((tick - start) / 45.),
            );
        }
        if let Some(frames) = seats {
            let regions = presentation::known_resource_regions(&replay, &fog);
            let known = known_controls(frames, tick);
            let avoid: Vec<(Vec2, f32)> = if known.is_empty() {
                Vec::new()
            } else {
                let place = |n| presentation::resource_position(&replay, n);
                let camp = replay.map.zones.iter().find(|z| z.is_outpost);
                let camp = camp.map_or(Vec2::ZERO, |z| Vec2::new(z.x, z.y));
                // Steam drifts, and would hide the arm.
                let steam = regions
                    .iter()
                    .filter(|r| r.biome == super::regions::Biome::VentField)
                    .map(|r| (crate::fx::ambient::fumarole(r, camp), 14.));
                let nodes = replay
                    .map
                    .resources
                    .iter()
                    .filter_map(place)
                    .map(|p| (p, 6.));
                nodes.chain(steam).collect()
            };
            for (id, (zone_id, used)) in &known {
                let Some(zone) = replay.map.zones.iter().find(|z| z.id == *zone_id) else {
                    continue;
                };
                let slot = known.range(..id).filter(|(_, c)| c.0 == *zone_id).count();
                let at = control_spot(&replay.map, &avoid, zone, slot);
                let front = Vec2::new(zone.x, zone.y) - at;
                let root =
                    Transform::from_xyz(at.x, visible_ground_height(at, &regions, &replay), at.y)
                        .with_rotation(Quat::from_rotation_y(front.x.atan2(front.y)));
                let used = used.map_or(0., |(since, watched)| {
                    if watched {
                        ease((tick - since as f32) / 24.).max(0.001)
                    } else {
                        1.
                    }
                });
                control(&mut layout, *id, root, used);
            }
        }
        if let Some(history) = replay.table::<Crossings>()
            && !history.0.is_empty()
        {
            let regions = presentation::known_resource_regions(&replay, &fog);
            for route in &replay.map.routes {
                let Some(id) = route.id else { continue };
                let Some(states) = history.0.get(&id) else {
                    continue;
                };
                let Some(closed) = states.at(frame.tick).copied() else {
                    continue;
                };
                let Some(current) = frame.routes.iter().flatten().find(|state| state.id == id)
                else {
                    continue;
                };
                if current.terrain == "flooded" {
                    continue;
                }
                // In a seat, visible_routes is the authority even when both
                // endpoints are hidden. An unobserved old blockade must not
                // leave a gate behind in a focused spectator view.
                let ends = [Vec2::from(route.a), Vec2::from(route.b)];
                let seen = |t| {
                    if let Some(frames) = seats {
                        return frames.at(t).is_some_and(|s| s.routes_seen.contains(&id));
                    }
                    !fog.on
                        || ends.iter().any(|p| {
                            replay.map.zones.iter().any(|z| {
                                Vec2::new(z.x, z.y).distance_squared(*p) < 0.1
                                    && view.zone_seen_at(z.id, t)
                            })
                        })
                };
                if !seen(tick) {
                    continue;
                }
                let mut travel = 0.;
                if !closed {
                    let since = states.since(frame.tick).unwrap_or(frame.tick);
                    let Some(before) =
                        replay.frames[..replay.frames.partition_point(|f| f.tick < since)].last()
                    else {
                        continue;
                    };
                    if states.at(before.tick) != Some(&true) || !seen(before.tick as f32) {
                        continue;
                    }
                    travel = if seen(since as f32) {
                        ease((tick - since as f32) / 24.)
                    } else {
                        1.
                    };
                }
                gates(&mut layout, id, ends, !closed, travel, |p| {
                    visible_ground_height(p, &regions, &replay)
                });
            }
        }
    }
    consoles.draw(&mut commands, panels);
    for (part, mut pose, mut visibility) in &mut parts {
        let active = layout.remove(part).flatten();
        if let Some(at) = active {
            pose.set_if_neq(at);
        }
        visibility.set_if_neq(if active.is_some() {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        });
    }
    for (part, pose) in layout {
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            RenderLayers::layer(0),
            part,
            WorldAssetRoot(server.load(part.1.scene())),
            pose.unwrap_or_default(),
            if pose.is_some() {
                Visibility::Inherited
            } else {
                Visibility::Hidden
            },
        ));
    }
}

#[derive(Component)]
pub(super) struct ServiceLead(usize);

/// A hanging insulated jumper with a taper, strain relief and brass coupler
/// at each end. The curve lives in world space to follow the animated hand.
fn jumper(hand: Vec3, socket: Vec3) -> Mesh {
    use bevy::asset::RenderAssetUsages;
    use bevy::mesh::{Indices, PrimitiveTopology};
    const N: u32 = 10;
    let axis = socket - hand;
    let across = axis.cross(Vec3::Y).try_normalize().unwrap_or(Vec3::X);
    let sag = (axis.length() * 0.27).min(2.6);
    let mut positions = Vec::new();
    let mut normals = Vec::new();
    let mut colors = Vec::new();
    let mut indices = Vec::new();
    let seal = [0.022, 0.047, 0.064, 1.];
    let brass = [0.89, 0.44, 0.09, 1.];
    let heat = [0.98, 0.19, 0.04, 1.];
    let steel = [0.25, 0.35, 0.43, 1.];
    let rings = [
        (0., 0.28, steel),
        (0.06, 0.34, seal),
        (0.12, 0.34, brass),
        (0.15, 0.24, seal),
        (0.18, 0.24, steel),
        (0.21, 0.16, seal),
        (0.25, 0.15, heat),
        (0.31, 0.15, heat),
        (0.38, 0.15, heat),
        (0.44, 0.15, heat),
        (0.5, 0.15, heat),
        (0.56, 0.15, heat),
        (0.62, 0.15, heat),
        (0.68, 0.15, heat),
        (0.74, 0.15, heat),
        (0.78, 0.15, seal),
        (0.80, 0.24, steel),
        (0.84, 0.24, seal),
        (0.86, 0.35, brass),
        (0.91, 0.35, brass),
        (0.92, 0.42, seal),
        (1., 0.42, steel),
    ];
    for (i, (t, radius, color)) in rings.into_iter().enumerate() {
        let center = hand.lerp(socket, t) - Vec3::Y * (4. * sag * t * (1. - t));
        let tangent = (axis - Vec3::Y * (4. * sag * (1. - 2. * t))).normalize_or_zero();
        let up = tangent.cross(across);
        for j in 0..N {
            let (s, c) = (std::f32::consts::TAU * j as f32 / N as f32).sin_cos();
            let normal = across * c + up * s;
            positions.push((center + normal * radius).to_array());
            normals.push(normal.to_array());
            colors.push(color);
            if i > 0 {
                let a = (i as u32 - 1) * N + j;
                let b = (i as u32 - 1) * N + (j + 1) % N;
                indices.extend_from_slice(&[a, b, b + N, a, b + N, a + N]);
            }
        }
    }
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::default(),
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
    .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, colors)
    .with_inserted_indices(Indices::U32(indices))
}

/// After pose and transform propagation the end of the cable can sit
/// inside the glove, without an extra frame of lag on a seek or pause.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(super) fn connect_repairs(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    agents: Query<(Entity, &super::iso_world::IsoAgent, &Visibility)>,
    sites: Query<(&Site, &Transform, &Visibility)>,
    children: Query<&Children>,
    joints: Query<(&Name, &GlobalTransform)>,
    leads: Query<(Entity, &ServiceLead, &Mesh3d)>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut meshes: ResMut<Assets<Mesh>>,
) {
    let mut active = Vec::new();
    if let Some(frame) = replay.try_frame(playback.tick) {
        for (entity, actor, visible) in &agents {
            let k = actor.index();
            if *visible == Visibility::Hidden {
                continue;
            }
            let Some(action) = frame.agents.get(k) else {
                continue;
            };
            let Some(repair) = presentation::repair_site(&replay, frame, &fog, action) else {
                continue;
            };
            let Some(root) = sites.iter().find_map(|(site, root, shown)| {
                let s = site.mechanism(frame)?;
                (s.id == repair.id && s.kind == "comm_relay" && *shown != Visibility::Hidden)
                    .then_some(root)
            }) else {
                continue;
            };
            let Some(hand) = children.iter_descendants(entity).find_map(|e| {
                let (name, joint) = joints.get(e).ok()?;
                (name.as_str() == "Middle1.R").then(|| joint.translation())
            }) else {
                continue;
            };
            // Plug into the lower service band, on the side facing the worker.
            let band = root.transform_point(Vec3::Y * 5.22);
            let Some(out) = (hand - band).xz().try_normalize() else {
                continue;
            };
            let socket = band + Vec3::new(out.x, 0., out.y) * 1.38;
            if !(0.7..=22.).contains(&hand.distance(socket)) {
                continue;
            }
            let mesh = jumper(hand, socket);
            if let Some((_, _, old)) = leads.iter().find(|(_, lead, _)| lead.0 == k) {
                if let Some(mut current) = meshes.get_mut(&old.0) {
                    *current = mesh;
                }
            } else {
                commands.spawn((
                    DespawnOnExit(ViewState::Ready),
                    ServiceLead(k),
                    bevy::camera::visibility::NoFrustumCulling,
                    RenderLayers::layer(0),
                    Mesh3d(meshes.add(mesh)),
                    MeshMaterial3d(materials.add(StandardMaterial {
                        perceptual_roughness: 0.43,
                        metallic: 0.26,
                        ..default()
                    })),
                ));
            }
            active.push(k);
        }
    }
    for (entity, lead, _) in &leads {
        if !active.contains(&lead.0) {
            commands.entity(entity).despawn();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{Replay, RouteFrame, Zone};

    /// The head a building goes up with is the one it finishes with, at the
    /// same place and turned the same way.
    #[test]
    fn a_building_finishes_as_it_went_up() {
        for (kind, part) in [
            ("comm_relay", Part::Dish),
            ("field_station", Part::Collector),
        ] {
            let scale = presentation::default_scale(kind);
            let root = Transform::from_xyz(5., 2., 9.).with_scale(Vec3::splat(scale));
            let mut parts = Layout::new();
            raise(&mut parts, 4, kind, &root);
            let last = parts[&Fitting(Mount::Raising(4), part)].unwrap();
            let s = StructureFrame {
                id: 9,
                kind: kind.into(),
                hp: 1.,
                op: true,
                x: 0.,
                y: 0.,
            };
            machinery(&mut parts, &s, &root, 700., 0.);
            let first = parts[&Fitting(Mount::Building(9), part)].unwrap();
            assert!(first.translation.distance(last.translation) < 1e-3);
            assert!(first.rotation.angle_between(last.rotation) < 1e-3);
            assert!(first.scale.distance(last.scale) < 1e-3);
        }
    }

    #[test]
    fn depleted_colony_retains_the_mat_without_fertile_cups() {
        let mut parts = Layout::default();
        let cups = Fitting(Mount::Colony(9), Part::Cups);
        colony(&mut parts, 9, Transform::IDENTITY, 1., 100.);
        let tall = parts[&cups].unwrap();
        colony(&mut parts, 9, Transform::IDENTITY, 0.21, 110.);
        assert!(parts[&cups].unwrap().scale.y < tall.scale.y);
        colony(&mut parts, 9, Transform::IDENTITY, 0., 120.);
        assert!(parts[&cups].is_none());
        assert!(parts[&Fitting(Mount::Colony(9), Part::Rhizomes)].is_some());
    }

    #[test]
    fn observing_a_closure_later_does_not_add_a_gate_to_the_past() {
        let mut changes = Crossings::default();
        let route = |tick, ok, terrain: &str| Frame {
            tick,
            routes: Some(vec![RouteFrame {
                id: 2,
                ok,
                terrain: terrain.into(),
            }]),
            ..default()
        };
        for frame in [
            route(2, true, "frozen"),
            route(4, false, "flooded"),
            route(9, false, "frozen"),
            route(13, true, "frozen"),
        ] {
            changes.push(&EpisodeInfo::default(), &MapData::default(), &frame);
        }
        let history = &changes.0[&2];
        assert_eq!(history.at(8), None);
        assert_eq!(history.at(12), Some(&true));
        assert_eq!(history.since(17), Some(13));
        assert_eq!(history.at(17), Some(&false));
        changes.truncate_from(13);
        assert_eq!(changes.0[&2].at(17), Some(&true));
        changes.truncate_from(9);
        assert!(changes.0.is_empty());
    }

    #[test]
    fn both_booms_lift_away_from_each_other_on_a_cross_slope() {
        let tips = |open, travel| {
            let mut layout = Layout::default();
            gates(
                &mut layout,
                7,
                [Vec2::ZERO, Vec2::X * 60.],
                open,
                travel,
                |at| at.y * 0.14,
            );
            [0, 1].map(|side| {
                let part = |part| layout[&Fitting(Mount::Route(7, side), part)];
                assert_eq!(part(Part::Clear).is_some(), open);
                assert_eq!(part(Part::Hold).is_some(), !open);
                part(Part::Barrier)
                    .unwrap()
                    .transform_point(Vec3::X * PIVOT_DISTANCE)
            })
        };
        let closed = tips(false, 0.);
        assert!(closed[0].distance(closed[1]) < 0.2);
        let half = tips(true, 0.5);
        let open = tips(true, 1.);
        assert!(open[0].distance(open[1]) > 14.);
        for i in 0..2 {
            assert!(closed[i].y < half[i].y && half[i].y < open[i].y);
        }
    }

    #[test]
    fn a_working_relay_can_be_damaged_and_then_repaired() {
        let test = |hp, op| {
            let mut parts = Layout::default();
            let s = StructureFrame {
                id: 9,
                kind: "comm_relay".into(),
                x: 0.,
                y: 0.,
                hp,
                op,
            };
            machinery(&mut parts, &s, &Transform::IDENTITY, 12., 1.);
            [Part::Link, Part::Warning, Part::Dish, Part::Fractured]
                .map(|p| parts[&Fitting(Mount::Building(9), p)].is_some())
        };
        assert_eq!(test(0.65, true), [true, true, false, true]);
        assert_eq!(test(0.9, true), [true, true, true, false]);
        assert_eq!(test(1., true), [true, false, true, false]);
        assert_eq!(test(0., false), [false, true, false, true]);
    }

    #[test]
    fn repair_fills_one_cell_and_keeps_the_fractional_damage() {
        assert_eq!(cells(0.), [0.; 4]);
        let before = cells(0.65);
        let after = cells(0.9);
        assert_eq!(&before[..2], &[1., 1.]);
        assert!((before[2] - 0.6).abs() < 1e-5);
        assert_eq!(before[3], 0.);
        assert_eq!(&after[..3], &[1.; 3]);
        assert!((after[3] - 0.6).abs() < 1e-5);
        assert_eq!(cells(1.), [1.; 4]);
    }

    fn zone(id: u32, p: Vec2) -> Zone {
        Zone {
            id,
            name: String::new(),
            x: p.x,
            y: p.y,
            is_outpost: id == 100,
            terrain: None,
        }
    }

    #[test]
    fn shelf_console_faces_the_helmet_and_clears_the_lamps_and_bearing() {
        let mut replay = Replay::default();
        let at = Vec2::new(-355., 0.);
        replay.map.zones = vec![zone(100, Vec2::ZERO), zone(107, at)];
        let mast = presentation::structure_position(&replay, at, "comm_relay");
        let mesh = relay_console(0.65);
        let Some(bevy::mesh::VertexAttributeValues::Float32x3(points)) =
            mesh.attribute(Mesh::ATTRIBUTE_POSITION)
        else {
            panic!("console positions");
        };
        for hp in [0.65, 0.9, 1.] {
            let s = StructureFrame {
                id: 3,
                kind: "comm_relay".into(),
                x: at.x,
                y: at.y,
                hp,
                op: true,
            };
            let root = Transform::from_xyz(mast.x, 0.2 - presentation::damage_sink(hp), mast.y)
                .with_rotation(presentation::damage_lean(s.id, hp));
            let panel = console_pose(&root, &s);
            let eye = Vec3::new(at.x, crate::ego::EYE_HEIGHT, at.y);
            let front = panel.rotation * Vec3::Z;
            assert!(front.dot((eye - panel.translation).normalize()) > 0.7);
            for p in points {
                let v = Vec3::from_array(*p);
                let local =
                    (root.rotation.inverse() * (panel.transform_point(v) - root.translation)).y;
                assert!((10.67..13.3).contains(&local));
                assert!(v.xz().length() < presentation::structure_half_width(&s.kind));
                let ray = panel.transform_point(v) - eye;
                let down = (-ray.y).atan2(ray.xz().length());
                let limit =
                    crate::ego::PITCH_DEG.to_radians() + crate::ego::vertical_fov(16. / 9.) * 0.5;
                assert!(down < limit);
            }
        }
    }

    #[test]
    fn console_updates_in_place_on_repair_and_rewind_then_leaves_with_the_mast() {
        #[derive(Resource)]
        struct Reading(Option<f32>);
        let mut app = App::new();
        app.init_resource::<Assets<Mesh>>()
            .init_resource::<Assets<StandardMaterial>>()
            .insert_resource(Reading(Some(0.65)))
            .add_systems(
                Update,
                |mut commands: Commands, reading: Res<Reading>, mut panels: Consoles| {
                    let visible = reading
                        .0
                        .into_iter()
                        .map(|hp| (3, (Transform::from_xyz(1., hp, 3.), hp)));
                    panels.draw(&mut commands, visible.collect());
                },
            );
        app.update();
        let mut shown = app
            .world_mut()
            .query_filtered::<Entity, With<RelayConsole>>();
        let entity = shown.single(app.world()).unwrap();
        let handle = app.world().get::<Mesh3d>(entity).unwrap().0.clone();
        for hp in [0.9, 0.65] {
            app.world_mut().resource_mut::<Reading>().0 = Some(hp);
            app.update();
            assert_eq!(shown.single(app.world()).unwrap(), entity);
            assert_eq!(
                app.world().get::<Transform>(entity).unwrap().translation.y,
                hp
            );
            let meshes = app.world().resource::<Assets<Mesh>>();
            let actual = meshes.get(&handle).unwrap();
            assert_eq!(
                actual
                    .attribute(Mesh::ATTRIBUTE_POSITION)
                    .and_then(bevy::mesh::VertexAttributeValues::as_float3),
                relay_console(hp)
                    .attribute(Mesh::ATTRIBUTE_POSITION)
                    .and_then(bevy::mesh::VertexAttributeValues::as_float3)
            );
        }
        app.world_mut().resource_mut::<Reading>().0 = None;
        app.update();
        assert_eq!(shown.iter(app.world()).count(), 0);
    }

    #[test]
    fn reconnect_foundation_clears_builder_and_workshop() {
        let mut replay = Replay::default();
        let at = Vec2::new(76.369, -31.055);
        replay.map.zones = vec![zone(100, Vec2::ZERO), zone(107, at)];
        for kind in ["comm_relay", "field_station"] {
            let center = presentation::structure_position(&replay, at, kind);
            let radius = presentation::structure_half_width(kind);
            assert!(center.distance(at) > radius + 7.);
            assert_eq!(
                center,
                presentation::build_position(&replay, None, at, kind)
            );
            for (lo, hi) in crate::ego::STATION_SOLIDS {
                assert!(
                    center.distance(center.clamp(Vec2::from_array(lo), Vec2::from_array(hi)))
                        > radius
                );
            }
            let offset = at + Vec2::new(20., 0.);
            assert_eq!(
                presentation::structure_position(&replay, offset, kind),
                offset
            );
        }
    }

    #[test]
    fn a_console_drops_its_arm_once_used_and_only_after_an_offer() {
        use crate::seat::model::{SeatControl, SeatFrame};
        let frame = |tick, controls| SeatFrame {
            tick,
            controls,
            ..default()
        };
        let offer = |used| SeatControl {
            id: 41,
            zone: 7,
            used,
        };
        let frames = SeatFrames(vec![
            frame(0, vec![]),
            frame(10, vec![offer(false)]),
            frame(20, vec![offer(true)]),
            // Quarantine hides the reason, and the zone may leave sight.
            frame(30, vec![offer(false)]),
            frame(40, vec![]),
        ]);
        assert!(known_controls(&frames, 5.).is_empty());
        assert_eq!(known_controls(&frames, 15.)[&41], (7, None));
        for tick in [20., 35., 60.] {
            assert_eq!(known_controls(&frames, tick)[&41], (7, Some((20, true))));
        }
        let unseen = SeatFrames(vec![frame(0, vec![]), frame(50, vec![offer(true)])]);
        assert_eq!(known_controls(&unseen, 50.)[&41], (7, Some((50, false))));
        let tip = |used| {
            let mut layout = Layout::default();
            control(&mut layout, 41, Transform::IDENTITY, used);
            let lit = layout[&Fitting(Mount::Control(41), Part::Ready)].is_some();
            let arm = layout[&Fitting(Mount::Control(41), Part::Signal)].unwrap();
            (arm.transform_point(Vec3::X * 8.).y, lit)
        };
        let (up, lit) = tip(0.);
        let (down, dark) = tip(1.);
        assert!(up > down + 10. && lit && !dark);
    }

    #[test]
    fn consoles_in_one_zone_stand_apart_and_off_the_road() {
        let mut map = MapData::default();
        let zone = Zone {
            id: 7,
            name: String::new(),
            x: 10.,
            y: 0.,
            is_outpost: false,
            terrain: None,
        };
        map.routes.push(crate::replay::Route {
            id: Some(1),
            a: [-80., 0.],
            b: [120., 0.],
            length: None,
        });
        let spots = [0, 1].map(|slot| control_spot(&map, &[], &zone, slot));
        assert!(spots[0].distance(spots[1]) > 14.);
        // Half the plinth and half the road.
        assert!(spots.iter().all(|p| p.y.abs() > 3.8 + 3.2));
    }

    #[test]
    fn collector_wings_follow_only_unlocked_research() {
        let count = |n| {
            let mut parts = Layout::default();
            research(&mut parts, Vec2::ZERO, n, 120., 1.);
            parts.keys().filter(|f| f.1 == Part::Wing).count()
        };
        assert_eq!([count(0), count(1), count(2), count(4)], [0, 2, 4, 6]);
    }
}
