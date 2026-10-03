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
        return None;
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
    // Where heat and xenoflora share a zone, a small established colony
    // occupies the opposite shoulder. It is a visible resource site, not
    // generic dressing, and follows the node's current-view gate.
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
    mut sites: Query<(&GeothermalSite, &mut Visibility)>,
    mut crevices: Query<(&WarmCrevice, &mut Visibility), Without<GeothermalSite>>,
) {
    if !fog.is_changed() {
        return;
    }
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
    for (site, mut visible) in &mut crevices {
        *visible = if node_current(&fog, site.0) {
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
