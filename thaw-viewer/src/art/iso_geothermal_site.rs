//! One basalt exposure per public geothermal zone. The node ids select work
//! contact points within the exposure; current node visibility gates the site.

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use crate::live::ViewState;
use crate::overlay_fog::{FogState, FogView};
use crate::replay::{ReplayRes, ResourceNode};

use super::iso_surface::visible_ground_height;
use super::regions;

const SCENE: &str = "embedded://mesh/thaw_geothermal_site.glb#Scene0";
const XENO_SCENE: &str = "embedded://mesh/thaw_moss_colony.glb#Scene0";

#[derive(Component)]
pub(crate) struct GeothermalSite(u32);

#[derive(Component)]
pub(crate) struct WarmCrevice(u64);

fn node_current(fog: &FogView, id: u64) -> bool {
    !fog.on
        || fog
            .node(id)
            .is_some_and(|known| known.state == FogState::InView)
}

fn layout(replay: &crate::replay::Replay, zone_id: u32) -> Option<(Vec2, Vec2, Vec2)> {
    let zone = replay.map.zones.iter().find(|zone| zone.id == zone_id)?;
    let center = Vec2::new(zone.x, zone.y);
    let outpost = replay.map.zones.iter().find(|zone| zone.is_outpost)?;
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
const ROCKS_ALONG: (f32, f32) = (-8.6, 7.6);
const ROCKS_OUT: (f32, f32) = (-8.8, 5.6);

/// Whether `p` lies on the scan rocks of a geothermal site, or within
/// `margin` of them: a function of the public map only.
pub(crate) fn on_rocks(replay: &crate::replay::Replay, p: Vec2, margin: f32) -> bool {
    let mut zones: Vec<u32> = replay
        .map
        .resources
        .iter()
        .filter(|n| {
            n.resource_type == "geothermal_ore"
                && !super::presentation::replaces_resource(&n.resource_type)
        })
        .map(|n| n.zone_id)
        .collect();
    zones.dedup();
    zones.into_iter().any(|zone| {
        layout(replay, zone).is_some_and(|(anchor, along, side)| {
            // The site's yaw turns its own +z to `side` and +x to `along`.
            let d = p - anchor;
            let (x, z) = (d.dot(along), d.dot(side));
            x > ROCKS_ALONG.0 - margin
                && x < ROCKS_ALONG.1 + margin
                && z > ROCKS_OUT.0 - margin
                && z < ROCKS_OUT.1 + margin
        })
    })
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
    let (anchor, along, side) = layout(replay, node.zone_id)?;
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
    let (_, _, side) = layout(replay, node.zone_id)?;
    let zone = replay
        .map
        .zones
        .iter()
        .find(|zone| zone.id == node.zone_id)?;
    let center = Vec2::new(zone.x, zone.y);
    Some(center - side * 14.5)
}

pub(crate) fn spawn_sites(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    server: Res<AssetServer>,
) {
    let known_regions = regions::regions(&replay);
    let mut zones = Vec::new();
    for node in replay.map.resources.iter().filter(|node| {
        node.resource_type == "geothermal_ore"
            && !super::presentation::replaces_resource(&node.resource_type)
    }) {
        if zones.contains(&node.zone_id) {
            continue;
        }
        zones.push(node.zone_id);
        let Some((anchor, _, side)) = layout(&replay, node.zone_id) else {
            continue;
        };
        let yaw = side.x.atan2(side.y);
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            GeothermalSite(node.zone_id),
            WorldAssetRoot(server.load(SCENE)),
            RenderLayers::layer(0),
            Transform::from_xyz(
                anchor.x,
                visible_ground_height(anchor, &known_regions, &replay) + 1.4,
                anchor.y,
            )
            .with_rotation(Quat::from_rotation_y(yaw)),
            Visibility::Hidden,
        ));
    }
    // Shared heat and xenoflora sites keep the opposite shoulder placement.
    // A standalone observed biological node gets the same colony at its
    // node position. Current visibility and quantity gate this resource.
    for node in replay.map.resources.iter().filter(|node| {
        node.resource_type == "xenoflora_sample"
            && !super::presentation::replaces_resource(&node.resource_type)
    }) {
        let Some(at) = xenoflora_contact(&replay, node) else {
            continue;
        };
        commands.spawn((
            DespawnOnExit(ViewState::Ready),
            WarmCrevice(node.id),
            WorldAssetRoot(server.load(XENO_SCENE)),
            RenderLayers::layer(0),
            Transform::from_xyz(
                at.x,
                visible_ground_height(at, &known_regions, &replay) - 0.5,
                at.y,
            )
            .with_scale(Vec3::splat(0.42)),
            Visibility::Hidden,
        ));
    }
}

pub(crate) fn update_sites(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    playback: Res<crate::playback::Playback>,
    mut sites: Query<(&GeothermalSite, &mut Visibility)>,
    mut crevices: Query<(&WarmCrevice, &mut Visibility), Without<GeothermalSite>>,
) {
    if fog.is_changed() {
        for (site, mut visible) in &mut sites {
            let exposed = replay.map.resources.iter().any(|node| {
                node.zone_id == site.0
                    && node.resource_type == "geothermal_ore"
                    && node_current(&fog, node.id)
            });
            *visible = if exposed {
                Visibility::Inherited
            } else {
                Visibility::Hidden
            };
        }
    }
    for (site, mut visible) in &mut crevices {
        let stocked = replay
            .try_frame(playback.tick)
            .and_then(|frame| frame.nodes.as_ref())
            .and_then(|nodes| nodes.iter().find(|node| node.id == site.0))
            .is_none_or(|node| node.q > 0.0);
        *visible = if node_current(&fog, site.0) && stocked {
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
