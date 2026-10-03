//! One authored cryo outcrop, located at its playable resource node.
//!
//! The visual site is staged on the first crystal-field node in a map. It
//! has no simulation state. Seat views show it only while the node is in
//! that seat's current observation.

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use crate::live::ViewState;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::{ReplayRes, ResourceNode};
use crate::seat::model::SeatFrames;

use super::iso_surface::visible_ground_height;
use super::regions::{self, Biome};

const SCENE: &str = "embedded://mesh/thaw_cryo_outcrop.glb#Scene0";
const SITE_SCALE: f32 = 0.78;
// The seam geometry in build_cryo_outcrop.py is centered near (1.2, 5.7)
// in the scene's X/Z plane. Aim the Gather cue there, not at the empty aisle.
const SEAM_LOCAL: Vec2 = Vec2::new(1.2, 5.7);

#[derive(Component)]
pub(crate) struct CryoOutcrop {
    node: u64,
    zone: u32,
}

pub fn showcase_zone(replay: &crate::replay::Replay) -> Option<u32> {
    regions::regions(replay)
        .into_iter()
        .filter(|region| region.biome == Biome::CrystalField)
        .filter(|region| {
            replay
                .map
                .resources
                .iter()
                .any(|node| node.zone_id == region.zone && node.resource_type == "cryo_crystal")
        })
        .map(|region| region.zone)
        .min()
}

/// Put the authored crystal face beside the route instead of underneath the
/// scientist standing at the resource node. A seat without a precise node
/// coordinate uses its published zone center.
fn site_origin(replay: &crate::replay::Replay, node: &ResourceNode) -> Option<(Vec2, Vec2)> {
    let zone = showcase_zone(replay)?;
    let first = replay
        .map
        .resources
        .iter()
        .filter(|candidate| candidate.zone_id == zone && candidate.resource_type == "cryo_crystal")
        .min_by_key(|candidate| candidate.id)?;
    if node.id != first.id {
        return None;
    }
    let center = replay
        .map
        .zones
        .iter()
        .find(|candidate| candidate.id == zone)?;
    let p = node.position().unwrap_or(Vec2::new(center.x, center.y));
    let camp = replay
        .map
        .zones
        .iter()
        .find(|candidate| candidate.is_outpost)?;
    let outward = (p - Vec2::new(camp.x, camp.y)).normalize_or_zero();
    if outward.length_squared() < 0.5 {
        return None;
    }
    let shoulder = Vec2::new(-outward.y, outward.x);
    Some((p + shoulder * 25.0, p))
}

/// The Gather effect and the authored scene use the same transform, so the
/// beam lands on the exposed seam. Both coordinates come from seat-public
/// map data when this is a restricted view.
pub(crate) fn contact(replay: &crate::replay::Replay, node: &ResourceNode) -> Option<Vec2> {
    let (origin, p) = site_origin(replay, node)?;
    let yaw = route_yaw(replay, p);
    let local = SEAM_LOCAL * SITE_SCALE;
    Some(
        origin
            + Vec2::new(
                local.x * yaw.cos() + local.y * yaw.sin(),
                -local.x * yaw.sin() + local.y * yaw.cos(),
            ),
    )
}

fn route_yaw(replay: &crate::replay::Replay, p: Vec2) -> f32 {
    let mut tangent = Vec2::ZERO;
    let mut first = Vec2::ZERO;
    for route in &replay.map.routes {
        let a = Vec2::from_array(route.a);
        let b = Vec2::from_array(route.b);
        if p.distance(a) > 1.0 && p.distance(b) > 1.0 {
            continue;
        }
        let mut dir = (b - a).normalize_or_zero();
        if first == Vec2::ZERO {
            first = dir;
        } else if dir.dot(first) < 0.0 {
            dir = -dir;
        }
        tangent += dir;
    }
    let tangent = tangent.normalize_or_zero();
    -tangent.y.atan2(tangent.x)
}

pub fn spawn_sites(mut commands: Commands, replay: Res<ReplayRes>, server: Res<AssetServer>) {
    let Some(zone) = showcase_zone(&replay) else {
        return;
    };
    let Some(node) = replay
        .map
        .resources
        .iter()
        .filter(|node| node.zone_id == zone && node.resource_type == "cryo_crystal")
        .min_by_key(|node| node.id)
    else {
        return;
    };
    // Seat messages omit exact node coordinates. Use only the published
    // zone center there, and keep the scene hidden until the seat's own
    // current observation includes this resource (see update_sites).
    let Some(p) = node.position().or_else(|| {
        replay
            .map
            .zones
            .iter()
            .find(|candidate| candidate.id == zone)
            .map(|zone| Vec2::new(zone.x, zone.y))
    }) else {
        return;
    };
    let Some((site_origin, _)) = site_origin(&replay, node) else {
        return;
    };
    let public_regions = regions::regions(&replay);
    commands.spawn((
        DespawnOnExit(ViewState::Ready),
        CryoOutcrop {
            node: node.id,
            zone,
        },
        WorldAssetRoot(server.load(SCENE)),
        RenderLayers::layer(0),
        Transform::from_xyz(
            site_origin.x,
            visible_ground_height(site_origin, &public_regions, &replay) + 0.12,
            site_origin.y,
        )
        .with_rotation(Quat::from_rotation_y(route_yaw(&replay, p)))
        .with_scale(Vec3::splat(SITE_SCALE)),
        Visibility::Hidden,
    ));
}

pub fn update_sites(
    fog: Res<FogView>,
    playback: Res<Playback>,
    seat_frames: Option<Res<SeatFrames>>,
    mut sites: Query<(&CryoOutcrop, &mut Visibility)>,
) {
    for (site, mut visibility) in &mut sites {
        let known_zone = regions::region_known(&fog, site.zone);
        // A seat frame marks InView only for resources in its current
        // obs.world payload. known_nodes and remembered fog never reveal
        // this mesh, even when their zone center is available.
        let visible_node = if let Some(frames) = &seat_frames {
            frames
                .at(playback.tick)
                .and_then(|frame| frame.nodes.get(&site.node))
                .is_some_and(|node| node.state == FogState::InView)
        } else {
            !fog.on
                || fog.node(site.node).is_some_and(|node| {
                    node.state == FogState::InView
                        || (fog.focus.is_none() && node.state == FogState::Remembered)
                })
        };
        *visibility = if known_zone && visible_node {
            Visibility::Inherited
        } else {
            Visibility::Hidden
        };
    }
}
