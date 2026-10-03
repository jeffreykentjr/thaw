//! View checks the `fx` effects share: whether this view may draw a
//! scientist's action cue, and where work on a node touches it. The old
//! box lamps and masts for station distress are gone; the HUD's station
//! alerts carry that state.

use bevy::prelude::*;

use crate::overlay_fog::{FogState, FogView};
use crate::replay::{ReplayRes, ResourceNode};

use super::iso_geothermal_site;
use super::iso_resource_site;

/// An agent cue can be drawn only where this view can locate that agent.
/// Seat views further limit action cues to the owner of the seat, since the
/// team summary can contain a coarse action without showing its exact pose.
pub(crate) fn agent_visible(
    k: usize,
    seat: Option<usize>,
    fog: &FogView,
    position: Option<Vec2>,
) -> bool {
    position.is_some() && fog.agent_alpha(k) > 0.2 && seat.is_none_or(|s| s == k)
}

/// Where work on node `id` touches it, when this view has the node in sight.
/// A seat map contains only learned nodes and projects them to public zone
/// centers; its fog state must also say the node is in view right now.
pub(crate) fn node_contact<'a>(
    id: u64,
    replay: &'a ReplayRes,
    fog: &FogView,
) -> Option<(&'a ResourceNode, Vec2)> {
    let node = replay.map.resources.iter().find(|node| node.id == id)?;
    if fog.on
        && fog
            .node(id)
            .is_none_or(|known| known.state != FogState::InView)
    {
        return None;
    }
    Some((node, node_work_point(replay, node)?))
}

/// Where work on a node touches it, from the public layout alone (no fog
/// gate): the site's contact point, else the node, else its zone's center.
/// For aiming at a node the view already holds, such as the one its own
/// scientist gathers from.
pub(crate) fn node_work_point(replay: &crate::replay::Replay, node: &ResourceNode) -> Option<Vec2> {
    if super::presentation::replaces_resource(&node.resource_type) {
        return super::presentation::resource_position(replay, node);
    }
    (node.resource_type == "geothermal_ore")
        .then(|| iso_geothermal_site::contact(replay, node))
        .flatten()
        .or_else(|| {
            (node.resource_type == "xenoflora_sample")
                .then(|| iso_geothermal_site::xenoflora_contact(replay, node))
                .flatten()
        })
        .or_else(|| {
            (node.resource_type == "cryo_crystal")
                .then(|| iso_resource_site::contact(replay, node))
                .flatten()
        })
        .or_else(|| node.position())
        .or_else(|| {
            replay
                .map
                .zones
                .iter()
                .find(|zone| zone.id == node.zone_id)
                .map(|zone| Vec2::new(zone.x, zone.y))
        })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn action_cues_respect_seat_and_fog() {
        let mut fog = FogView::default();
        assert!(agent_visible(0, Some(0), &fog, Some(Vec2::ZERO)));
        assert!(!agent_visible(1, Some(0), &fog, Some(Vec2::ZERO)));
        assert!(!agent_visible(0, Some(0), &fog, None));
        fog.on = true;
        fog.dimmed_agents.insert(1);
        assert!(!agent_visible(1, None, &fog, Some(Vec2::ZERO)));
    }
}
