//! One basalt exposure per public geothermal zone. The node ids select work
//! contact points within the exposure; current node visibility gates the site.

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use crate::live::ViewState;
use crate::overlay_fog::{FogState, FogView};
use crate::replay::{ReplayRes, ResourceNode};

use super::regions;
use super::seating::{self, Model, Stand};

const SCENE: &str = "embedded://mesh/thaw_geothermal_site.glb#Scene0";
/// A full colony beside a scientist.
const COLONY_SCALE: f32 = 0.42;
const XENO_SCENE: &str = "embedded://mesh/thaw_moss_colony.glb#Scene0";

#[derive(Component)]
pub(crate) struct GeothermalSite(u32);

impl GeothermalSite {
    pub(crate) fn zone(&self) -> u32 {
        self.0
    }
}

#[derive(Component)]
pub(crate) struct WarmCrevice(pub(super) u64);
impl WarmCrevice {
    pub(crate) fn visible(&self, replay: &crate::replay::Replay, fog: &FogView, tick: f32) -> bool {
        let stocked = replay
            .try_frame(tick)
            .and_then(|frame| frame.nodes.as_ref())
            .and_then(|nodes| nodes.iter().find(|node| node.id == self.0))
            .is_none_or(|node| node.q > 0.0);
        node_current(fog, self.0) && (stocked || super::blight::struck(replay, self.0, tick))
    }
}

/// The size of the growth at a node, as a share of its full size. A patch that
/// doesn't regrow by itself is drawn as large as what is left in it. A blighted
/// one has no stock and still stands.
pub(super) fn growth(replay: &crate::replay::Replay, id: u64, tick: f32) -> f32 {
    let limit = replay
        .map
        .resources
        .iter()
        .find(|node| node.id == id && node.regen_rate == Some(0.))
        .and_then(|node| node.quantity_max)
        .filter(|q| *q > 0.);
    let left = replay
        .try_frame(tick)
        .and_then(|frame| frame.nodes.as_ref())
        .and_then(|nodes| nodes.iter().find(|node| node.id == id));
    match (limit, left) {
        (Some(limit), Some(left)) if !super::blight::struck(replay, id, tick) => {
            0.3 + 0.7 * (left.q / limit).clamp(0., 1.)
        }
        _ => 1.,
    }
}

pub(super) fn node_current(fog: &FogView, id: u64) -> bool {
    !fog.on
        || fog
            .node(id)
            .is_some_and(|known| known.state == FogState::InView)
}

fn layout(replay: &crate::replay::Replay, zone_id: u32) -> Option<(Vec2, Vec2, Vec2)> {
    layout_on_map(&replay.map, zone_id)
}

fn layout_on_map(map: &crate::replay::MapData, zone_id: u32) -> Option<(Vec2, Vec2, Vec2)> {
    let zone = map.zones.iter().find(|zone| zone.id == zone_id)?;
    let center = Vec2::new(zone.x, zone.y);
    let outpost = map.zones.iter().find(|zone| zone.is_outpost)?;
    let mut away = (center - Vec2::new(outpost.x, outpost.y)).normalize_or_zero();
    if away.length_squared() < 0.5 {
        away = Vec2::X;
    }
    let side = Vec2::new(-away.y, away.x);
    // Keep the large scan rocks on the far shoulder of the public route. The
    // small talus at the front remains within view from the scientist's seat.
    Some((center + side * 18.0, away, side))
}

/// The scan rocks' footprint in the site's own frame (along the road, out
/// from the zone's center), world units, from `thaw_geothermal_site.glb`.
pub(crate) const ROCKS_ALONG: (f32, f32) = (-8.6, 7.6);
pub(crate) const ROCKS_OUT: (f32, f32) = (-8.8, 5.6);

/// Whether `p` lies on the scan rocks of a geothermal site, or within
/// `margin` of them: a function of the public map only.
pub(crate) fn on_rocks(replay: &crate::replay::Replay, p: Vec2, margin: f32) -> bool {
    on_rocks_matching(replay, p, margin, |_| true)
}

/// Whether `p` is within `margin` of where a zone's ore rocks stand, or would
/// if it had any.
pub(super) fn on_ore_ground(
    replay: &crate::replay::Replay,
    zone: u32,
    p: Vec2,
    margin: f32,
) -> bool {
    layout(replay, zone).is_some_and(|(anchor, along, side)| {
        // The site's yaw turns its own +z to `side` and +x to `along`.
        let d = p - anchor;
        let (x, z) = (d.dot(along), d.dot(side));
        x > ROCKS_ALONG.0 - margin
            && x < ROCKS_ALONG.1 + margin
            && z > ROCKS_OUT.0 - margin
            && z < ROCKS_OUT.1 + margin
    })
}

pub(crate) fn on_rocks_matching(
    replay: &crate::replay::Replay,
    p: Vec2,
    margin: f32,
    visible: impl Fn(&ResourceNode) -> bool,
) -> bool {
    let mut zones: Vec<u32> = replay
        .map
        .resources
        .iter()
        .filter(|n| {
            n.resource_type == "geothermal_ore"
                && !super::presentation::replaces_resource(&n.resource_type)
        })
        .filter(|n| visible(n))
        .map(|n| n.zone_id)
        .collect();
    zones.dedup();
    zones
        .into_iter()
        .any(|zone| on_ore_ground(replay, zone, p, margin))
}

/// The point of the scan rocks' footprint in `zone` nearest `from` on the
/// ground: the rock face a scientist at `from` works. None where the zone
/// has no site, or `from` is on the rocks.
pub(crate) fn rock_face(replay: &crate::replay::Replay, zone: u32, from: Vec2) -> Option<Vec2> {
    let (anchor, along, side) = layout(replay, zone)?;
    let d = from - anchor;
    let (x, z) = (d.dot(along), d.dot(side));
    let (cx, cz) = (
        x.clamp(ROCKS_ALONG.0, ROCKS_ALONG.1),
        z.clamp(ROCKS_OUT.0, ROCKS_OUT.1),
    );
    ((cx, cz) != (x, z)).then(|| anchor + along * cx + side * cz)
}

/// A visible work point on this site's rock face. Its slight along-road shift
/// distinguishes nodes that share a zone without using hidden coordinates.
pub(crate) fn contact(replay: &crate::replay::Replay, node: &ResourceNode) -> Option<Vec2> {
    contact_on_map(&replay.map, node)
}

pub(super) fn contact_on_map(map: &crate::replay::MapData, node: &ResourceNode) -> Option<Vec2> {
    let (anchor, along, side) = layout_on_map(map, node.zone_id)?;
    let spread = match node.id % 3 {
        0 => -4.0,
        1 => 0.0,
        _ => 4.0,
    };
    Some(anchor + side * 2.5 + along * spread)
}

pub(crate) fn xenoflora_contact(
    replay: &crate::replay::Replay,
    node: &ResourceNode,
) -> Option<Vec2> {
    if !replay.map.resources.iter().any(|candidate| {
        candidate.zone_id == node.zone_id && candidate.resource_type == "geothermal_ore"
    }) {
        return node.position().or_else(|| replay.node_position(node));
    }
    let (_, away, side) = layout(replay, node.zone_id)?;
    let zone = replay
        .map
        .zones
        .iter()
        .find(|zone| zone.id == node.zone_id)?;
    let center = Vec2::new(zone.x, zone.y);
    let camp = replay.map.zones.iter().find(|zone| zone.is_outpost)?;
    // Beside the station the usual spot can be in its buildings.
    let places = [side * -14.5, side * -9.0, away * 13.0 - side * 9.0].map(|d| center + d);
    let open = places
        .into_iter()
        .find(|at| !super::seating::on_station(*at - Vec2::new(camp.x, camp.y), 5.0));
    Some(open.unwrap_or(places[0]))
}

fn xenoflora_colony_center(replay: &crate::replay::Replay, node: &ResourceNode) -> Option<Vec2> {
    let contact = xenoflora_contact(replay, node)?;
    if replay.map.resources.iter().any(|candidate| {
        candidate.zone_id == node.zone_id && candidate.resource_type == "geothermal_ore"
    }) {
        return Some(contact);
    }
    // Keep the large foliage beside the work stance. Moving its public
    // action target too would steer the first-person camera during a gather.
    let side = layout(replay, node.zone_id).map_or(Vec2::Y, |(_, _, side)| side);
    Some(contact - side * 10.0)
}

pub(crate) fn rock_placement(
    replay: &crate::replay::Replay,
    zone: u32,
    ground: impl Fn(Vec2) -> f32,
) -> Option<Transform> {
    let (anchor, _, side) = layout(replay, zone)?;
    Some(seating::seat_worked(
        Model::Ore,
        Stand {
            at: anchor,
            yaw: side.x.atan2(side.y),
            scale: Vec3::ONE,
            lift: 1.4,
        },
        &[1.0],
        ground,
    ))
}

/// The ground a zone's ore rocks stand on, with the vent among them.
pub(super) fn rocks_plot(replay: &crate::replay::Replay, zone: u32) -> Option<(Vec2, f32)> {
    let (anchor, _, _) = layout(replay, zone)?;
    Some((anchor, Model::Ore.reach() + 3.0))
}

/// The ground the growth at a node stands on.
pub(super) fn colony_plot(
    replay: &crate::replay::Replay,
    node: &ResourceNode,
) -> Option<(Vec2, f32)> {
    let at = xenoflora_colony_center(replay, node)?;
    Some((at, Model::Colony.reach() * COLONY_SCALE))
}

pub(crate) fn colony_placement(
    replay: &crate::replay::Replay,
    node: &ResourceNode,
    ground: impl Fn(Vec2) -> f32,
) -> Option<Transform> {
    let at = xenoflora_colony_center(replay, node)?;
    Some(seating::seat_worked(
        Model::Colony,
        Stand {
            at,
            yaw: 0.0,
            scale: Vec3::splat(COLONY_SCALE),
            lift: -0.5,
        },
        // A patch that is picked over shrinks to this share.
        &[1.0, 0.3],
        ground,
    ))
}

pub(crate) fn spawn_sites(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    construction: Option<Res<super::surface_layers::Construction>>,
    server: Res<AssetServer>,
    refresh: Option<Res<super::discovery::DiscoveryRefresh>>,
    existing: Query<(
        Entity,
        &GeothermalSite,
        Option<&super::surface_layers::StagedLayer>,
    )>,
    crevices: Query<(
        Entity,
        &WarmCrevice,
        Option<&super::surface_layers::StagedLayer>,
    )>,
) {
    let construction = construction.as_deref();
    let replay = construction.map_or(&*replay, |construction| &construction.replay);

    if super::discovery::refreshing(refresh.as_deref()) {
        for (entity, site, staged) in &existing {
            if !super::surface_layers::belongs(staged, construction) {
                continue;
            }
            if super::discovery::site_zone(refresh.as_deref(), site.0) {
                commands.entity(entity).despawn();
            }
        }
        for (entity, site, staged) in &crevices {
            if !super::surface_layers::belongs(staged, construction) {
                continue;
            }
            if replay
                .map
                .resources
                .iter()
                .find(|node| node.id == site.0)
                .is_none_or(|node| super::discovery::site_zone(refresh.as_deref(), node.zone_id))
            {
                commands.entity(entity).despawn();
            }
        }
    }
    let known_regions = regions::regions(replay);
    let mut zones = Vec::new();
    for node in replay.map.resources.iter().filter(|node| {
        super::discovery::site_zone(refresh.as_deref(), node.zone_id)
            && node.resource_type == "geothermal_ore"
            && !super::presentation::replaces_resource(&node.resource_type)
    }) {
        if zones.contains(&node.zone_id) {
            continue;
        }
        zones.push(node.zone_id);
        let Some(transform) = rock_placement(replay, node.zone_id, |p| {
            super::surface_layers::height(p, &known_regions, replay, construction)
        }) else {
            continue;
        };
        super::surface_layers::spawn(
            &mut commands,
            construction,
            (
                DespawnOnExit(ViewState::Ready),
                GeothermalSite(node.zone_id),
                WorldAssetRoot(server.load(SCENE)),
                RenderLayers::layer(0),
                transform,
                Visibility::Hidden,
            ),
        );
    }
    // Shared heat and xenoflora sites keep the opposite shoulder placement.
    // A standalone observed biological node keeps its large colony beside
    // the work stance. Current visibility and quantity gate this resource.
    for node in replay.map.resources.iter().filter(|node| {
        super::discovery::site_zone(refresh.as_deref(), node.zone_id)
            && node.resource_type == "xenoflora_sample"
            && !super::presentation::replaces_resource(&node.resource_type)
    }) {
        let Some(transform) = colony_placement(replay, node, |p| {
            super::surface_layers::height(p, &known_regions, replay, construction)
        }) else {
            continue;
        };
        super::surface_layers::spawn(
            &mut commands,
            construction,
            (
                DespawnOnExit(ViewState::Ready),
                WarmCrevice(node.id),
                WorldAssetRoot(server.load(XENO_SCENE)),
                RenderLayers::layer(0),
                transform,
                Visibility::Hidden,
            ),
        );
    }
}

pub(crate) fn site_visible(map: &crate::replay::MapData, fog: &FogView, zone: u32) -> bool {
    map.resources.iter().any(|node| {
        node.zone_id == zone && node.resource_type == "geothermal_ore" && node_current(fog, node.id)
    })
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(crate) fn update_sites(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    playback: Res<crate::playback::Playback>,
    preparation: Option<Res<super::surface_prepare::SurfacePreparation>>,
    construction: Option<Res<super::surface_layers::Construction>>,
    mut last: Local<super::surface_layers::SceneryVisibilityState>,
    mut sites: Query<(
        Ref<GeothermalSite>,
        Option<&super::surface_layers::StagedLayer>,
        &mut Visibility,
    )>,
    mut crevices: Query<
        (
            &WarmCrevice,
            Option<&super::surface_layers::StagedLayer>,
            &mut Visibility,
            Option<&mut Transform>,
        ),
        Without<GeothermalSite>,
    >,
) {
    let changed = last.refresh(&replay, preparation.as_deref(), construction.as_deref());
    let policy = super::surface_layers::SceneryVisibility::new(
        &replay,
        preparation.as_deref(),
        construction.as_deref(),
    );
    for (site, staged, mut visible) in &mut sites {
        if !fog.is_changed() && !site.is_added() && !changed {
            continue;
        }
        let exposed =
            site_visible(&replay.map, &fog, site.zone()) && policy.allows(site.zone(), staged);
        *visible = if exposed {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
    for (site, staged, mut visible, transform) in &mut crevices {
        if node_current(&fog, site.0)
            && let Some(mut transform) = transform
        {
            let scale = Vec3::splat(COLONY_SCALE * growth(&replay, site.0, playback.tick));
            if transform.scale != scale {
                transform.scale = scale;
            }
        }
        *visible = if site.visible(&replay, &fog, playback.tick)
            && policy.allows_node(&replay.map, site.0, staged)
        {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::overlay_fog::NodeFog;

    #[test]
    fn a_standalone_colony_leaves_a_suit_clear_of_its_loaded_footprint() {
        let bytes = include_bytes!("../../tests/art_fixtures/art_fauna.thawrec");
        let replay = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        let node = replay
            .map
            .resources
            .iter()
            .find(|node| {
                node.resource_type == "xenoflora_sample"
                    && !replay.map.resources.iter().any(|other| {
                        other.zone_id == node.zone_id && other.resource_type == "geothermal_ore"
                    })
            })
            .unwrap();
        let recorded = node
            .position()
            .or_else(|| replay.node_position(node))
            .unwrap();
        let center = xenoflora_colony_center(&replay, node).unwrap();
        let glb = include_bytes!("../../assets/mesh/thaw_moss_colony.glb");
        let n = u32::from_le_bytes(glb[12..16].try_into().unwrap()) as usize;
        let doc: serde_json::Value = serde_json::from_slice(&glb[20..20 + n]).unwrap();
        let mut radius = 0.0_f32;
        for mesh in doc["meshes"].as_array().unwrap() {
            for primitive in mesh["primitives"].as_array().unwrap() {
                let index = primitive["attributes"]["POSITION"].as_u64().unwrap() as usize;
                let a = &doc["accessors"][index];
                let extent = |axis: usize| {
                    a["min"][axis]
                        .as_f64()
                        .unwrap()
                        .abs()
                        .max(a["max"][axis].as_f64().unwrap().abs()) as f32
                };
                radius = radius.max(Vec2::new(extent(0), extent(2)).length() * 0.42);
            }
        }
        assert!(
            center.distance(recorded) > radius + 4.0,
            "colony radius {radius}"
        );
        assert_eq!(
            super::super::iso_effects::node_work_point(&replay, node),
            Some(recorded)
        );
        assert_eq!(xenoflora_contact(&replay, node), Some(recorded));
        assert_eq!(
            node.position().or_else(|| replay.node_position(node)),
            Some(recorded)
        );
    }

    #[test]
    fn a_patch_that_cannot_regrow_by_itself_is_drawn_as_large_as_its_stock() {
        let bytes = include_bytes!("../../tests/art_fixtures/art_fauna.thawrec");
        let mut replay = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        let node = replay
            .map
            .resources
            .iter_mut()
            .find(|n| n.resource_type == "xenoflora_sample")
            .unwrap();
        let (id, limit) = (node.id, node.quantity_max.unwrap());
        node.regen_rate = Some(0.);
        let size = |replay: &mut crate::replay::Replay, left: f32| {
            let nodes = replay.frames[0].nodes.as_mut().unwrap();
            nodes.iter_mut().find(|n| n.id == id).unwrap().q = left;
            growth(replay, id, replay.frames[0].tick as f32)
        };
        assert_eq!(size(&mut replay, limit), 1.);
        assert!(size(&mut replay, limit / 2.) < 0.7);
        assert!(size(&mut replay, 0.) < 0.31);
        let nodes = &mut replay.map.resources;
        nodes.iter_mut().find(|n| n.id == id).unwrap().regen_rate = Some(0.1);
        assert_eq!(size(&mut replay, 0.), 1.);
    }

    #[test]
    fn colonies_added_after_a_paused_frame_obey_current_stock_and_rewinds() {
        use crate::replay::{Frame, NodeFrame, Replay};
        let mut app = App::new();
        app.insert_resource(FogView::default())
            .insert_resource(crate::playback::Playback {
                tick: 0.0,
                playing: false,
                speed_idx: 0,
                following: false,
            })
            .insert_resource(ReplayRes(Replay {
                frames: vec![
                    Frame {
                        tick: 0,
                        nodes: Some(vec![NodeFrame {
                            id: 8,
                            q: 1.0,
                            acc: true,
                            by: None,
                        }]),
                        ..default()
                    },
                    Frame {
                        tick: 1,
                        nodes: Some(vec![NodeFrame {
                            id: 8,
                            q: 0.0,
                            acc: true,
                            by: None,
                        }]),
                        ..default()
                    },
                ],
                ..default()
            }))
            .add_systems(Update, update_sites);
        app.update();
        // A scene can attach after the paused playback resource last changed.
        let entity = app
            .world_mut()
            .spawn((WarmCrevice(8), Visibility::Hidden))
            .id();
        app.update();
        assert_eq!(
            *app.world().get::<Visibility>(entity).unwrap(),
            Visibility::Inherited
        );
        app.world_mut()
            .resource_mut::<crate::playback::Playback>()
            .tick = 1.0;
        app.update();
        assert_eq!(
            *app.world().get::<Visibility>(entity).unwrap(),
            Visibility::Hidden
        );
        app.world_mut()
            .resource_mut::<crate::playback::Playback>()
            .tick = 0.0;
        app.update();
        assert_eq!(
            *app.world().get::<Visibility>(entity).unwrap(),
            Visibility::Inherited
        );
        app.world_mut().resource_mut::<FogView>().on = true;
        app.update();
        assert_eq!(
            *app.world().get::<Visibility>(entity).unwrap(),
            Visibility::Hidden
        );
    }

    #[test]
    fn site_requires_current_node_visibility_in_a_seat() {
        let mut fog = FogView::default();
        assert!(node_current(&fog, 8));
        fog.on = true;
        assert!(!node_current(&fog, 8));
        for state in [FogState::Never, FogState::Remembered, FogState::InView] {
            fog.nodes.insert(
                8,
                NodeFog {
                    state,
                    remembered: None,
                    seen: None,
                },
            );
            assert_eq!(node_current(&fog, 8), state == FogState::InView);
        }
    }
}
