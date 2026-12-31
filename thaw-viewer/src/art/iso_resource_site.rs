//! Authored cryo outcrops at each observed crystal resource site.
//!
//! One visual site is staged beside the first crystal-field node in each zone. It
//! shows the bare footwall when the observed stock is exhausted. Seat
//! views show it only while the node is in that seat's current observation.

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use crate::live::ViewState;
use crate::overlay_fog::{FogState, FogView};
use crate::playback::Playback;
use crate::replay::{ReplayRes, ResourceNode};
use crate::seat::model::SeatFrames;

use super::regions;
use super::seating::{self, Model, Stand};

const SCENE: &str = "embedded://mesh/thaw_cryo_outcrop.glb#Scene0";
const SPALLED: &str = "embedded://mesh/thaw_cryo_outcrop.glb#Scene1";
const SITE_SCALE: f32 = 0.78;
// The seam geometry in build_basin_ice.py is centered near (1.2, 5.7)
// in the scene's X/Z plane. Aim the Gather cue there, not at the empty aisle.
const SEAM_LOCAL: Vec2 = Vec2::new(1.2, 5.7);

#[derive(Component)]
pub(crate) struct CryoOutcrop {
    node: u64,
    zone: u32,
    stocked: bool,
}

impl CryoOutcrop {
    pub(super) fn node(&self) -> u64 {
        self.node
    }

    pub(super) fn zone(&self) -> u32 {
        self.zone
    }

    /// The eye's sampler and the rendered face must agree even on the
    /// first tick after the site melts or drops out of sight.
    pub(crate) fn drawn(
        &self,
        replay: &crate::replay::Replay,
        fog: &FogView,
        tick: f32,
        frames: Option<&SeatFrames>,
        melting: Option<&super::melt::Melting>,
    ) -> bool {
        melting.is_none_or(|m| m.left(self.zone) > 0.) && self.visible(replay, fog, tick, frames)
    }

    pub(super) fn visible(
        &self,
        replay: &crate::replay::Replay,
        fog: &FogView,
        tick: f32,
        frames: Option<&SeatFrames>,
    ) -> bool {
        let visible = if let Some(frames) = frames {
            frames
                .at(tick)
                .and_then(|frame| frame.nodes.get(&self.node))
                .is_some_and(|node| node.state == FogState::InView)
        } else {
            !fog.on
                || fog.node(self.node).is_some_and(|node| {
                    node.state == FogState::InView
                        || (fog.focus.is_none() && node.state == FogState::Remembered)
                })
        };
        if !visible || !regions::region_known(fog, self.zone) {
            return false;
        }
        // A remembered node keeps its last observed quantity even when
        // the recording includes more recent omniscient measurements.
        let stocked = if fog.on
            && let Some(node) = fog.node(self.node)
            && node.state == FogState::Remembered
        {
            node.remembered.is_none_or(|q| q > 0.)
        } else {
            replay
                .try_frame(tick)
                .is_none_or(|f| super::presentation::resource_stocked(f, self.node))
        };
        // A blighted face stands dead; an exhausted one is bare rock.
        (stocked || super::blight::struck(replay, self.node, tick)) == self.stocked
    }
}

/// Put the authored crystal face beside the route instead of underneath the
/// scientist standing at the resource node. A seat without a precise node
/// coordinate uses its published zone center.
fn site_origin(replay: &crate::replay::Replay, node: &ResourceNode) -> Option<(Vec2, Vec2)> {
    let zone = node.zone_id;
    let first = replay
        .map
        .resources
        .iter()
        .filter(|candidate| candidate.zone_id == zone && candidate.resource_type == "cryo_crystal")
        .min_by_key(|candidate| candidate.id)?;
    if node.resource_type != "cryo_crystal" || node.id != first.id {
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
    let mut outward = (p - Vec2::new(camp.x, camp.y)).normalize_or_zero();
    if outward.length_squared() < 0.5 {
        outward = Vec2::X;
    }
    if zone == camp.id {
        let camp = Vec2::new(camp.x, camp.y);
        return Some((camp + station_plot(replay, camp), p));
    }
    let shoulder = Vec2::new(-outward.y, outward.x);
    // Ore in the same zone takes the near shoulder, and beside the station one
    // of the two can be in its buildings.
    let camp = Vec2::new(camp.x, camp.y);
    let blocked = |at: Vec2| {
        super::seating::on_station(at - camp, 15.0)
            || super::iso_geothermal_site::on_rocks_matching(replay, at, 15.0, |ore| {
                ore.zone_id == zone
            })
    };
    let places = [
        shoulder,
        -shoulder,
        (outward - shoulder).normalize(),
        (outward + shoulder).normalize(),
        (outward - shoulder * 0.5).normalize(),
    ]
    .map(|way| p + way * 25.0);
    let open = places.into_iter().find(|at| !blocked(*at));
    Some((open.unwrap_or(places[0]), p))
}

/// Where an outcrop at the station stands, from its middle: past the drum,
/// clear of the buildings, and farthest from the door and the trails.
fn station_plot(replay: &crate::replay::Replay, camp: Vec2) -> Vec2 {
    let door = super::work_surface::STATION_DOOR;
    let door = Vec2::new(door[0], door[2]) * 3.0;
    let room = |at: Vec2| {
        let to = |a: Vec2, b: Vec2| {
            let d = b - a;
            let t = ((at - a).dot(d) / d.length_squared().max(0.01)).clamp(0.0, 1.0);
            at.distance(a + d * t)
        };
        replay
            .map
            .routes
            .iter()
            .map(|route| to(Vec2::from(route.a) - camp, Vec2::from(route.b) - camp))
            .fold(to(Vec2::ZERO, door), f32::min)
    };
    (0..24)
        .map(|k| Vec2::from_angle(k as f32 * std::f32::consts::TAU / 24.0) * 40.0)
        .filter(|&at| !super::seating::on_station(at, 15.0))
        .max_by(|a, b| room(*a).total_cmp(&room(*b)))
        .unwrap_or(Vec2::NEG_X * 40.0)
}

pub(crate) fn placement(
    replay: &crate::replay::Replay,
    node: &ResourceNode,
    ground: impl Fn(Vec2) -> f32,
    ego: bool,
) -> Option<Transform> {
    let (origin, p) = site_origin(replay, node)?;
    let mut set = seating::seat_worked(
        Model::Cryo,
        Stand {
            at: origin,
            yaw: route_yaw(replay, p),
            scale: Vec3::splat(SITE_SCALE),
            lift: 0.12,
        },
        &[1.0, super::iso_eye_ground::EYE_CRYSTAL_SCALE],
        ground,
    );
    if ego {
        set.scale *= super::iso_eye_ground::EYE_CRYSTAL_SCALE;
    }
    Some(set)
}

/// The ground an outcrop stands on: its middle and how far its foot reaches.
pub(super) fn plot(replay: &crate::replay::Replay, node: &ResourceNode) -> Option<(Vec2, f32)> {
    let (origin, _) = site_origin(replay, node)?;
    Some((origin, Model::Cryo.reach() * SITE_SCALE + 1.0))
}

/// The cryo outcrops' footprints on the ground in first person, where they
/// stand at `iso_eye_ground::EYE_CRYSTAL_SCALE` of their size: center and
/// radius (the model reaches about 19.4 units from its origin at scale 1).
/// A function of the public map only.
pub(crate) fn eye_footprints(replay: &crate::replay::Replay) -> Vec<(Vec2, f32)> {
    eye_footprints_matching(replay, |_| true)
}

pub(crate) fn eye_footprints_matching(
    replay: &crate::replay::Replay,
    visible: impl Fn(&ResourceNode) -> bool,
) -> Vec<(Vec2, f32)> {
    let radius = 19.4 * SITE_SCALE * super::iso_eye_ground::EYE_CRYSTAL_SCALE;
    replay
        .map
        .resources
        .iter()
        .filter(|n| !super::presentation::replaces_resource(&n.resource_type))
        .filter(|n| visible(n))
        .filter_map(|n| site_origin(replay, n))
        .map(|(origin, _)| (origin, radius))
        .collect()
}

/// The cryo outcrop a gather at `node` works, if it has one: its center on
/// the ground and the radius of its crystal mass in first person, where it
/// stands at `iso_eye_ground::EYE_CRYSTAL_SCALE` of its size (the spires
/// stand within about 0.6 of the model's reach of 19.4 units).
pub(crate) fn eye_mass(replay: &crate::replay::Replay, node: &ResourceNode) -> Option<(Vec2, f32)> {
    let (origin, _) = site_origin(replay, node)?;
    Some((
        origin,
        0.6 * 19.4 * SITE_SCALE * super::iso_eye_ground::EYE_CRYSTAL_SCALE,
    ))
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

pub fn spawn_sites(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    construction: Option<Res<super::surface_layers::Construction>>,
    server: Res<AssetServer>,
    refresh: Option<Res<super::discovery::DiscoveryRefresh>>,
    existing: Query<(
        Entity,
        &CryoOutcrop,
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
            if super::discovery::site_zone(refresh.as_deref(), site.zone) {
                commands.entity(entity).despawn();
            }
        }
    }
    for node in replay.map.resources.iter().filter(|node| {
        super::discovery::site_zone(refresh.as_deref(), node.zone_id)
            && node.resource_type == "cryo_crystal"
            && !super::presentation::replaces_resource(&node.resource_type)
    }) {
        let zone = node.zone_id;
        // Seat messages omit exact node coordinates. Use only the published
        // zone center there, and keep the scene hidden until the seat's own
        // current observation includes this resource (see update_sites).
        let public_regions = regions::regions(replay);
        let Some(transform) = placement(
            replay,
            node,
            |p| super::surface_layers::height(p, &public_regions, replay, construction),
            false,
        ) else {
            continue;
        };
        for (stocked, scene) in [(true, SCENE), (false, SPALLED)] {
            super::surface_layers::spawn(
                &mut commands,
                construction,
                (
                    DespawnOnExit(ViewState::Ready),
                    CryoOutcrop {
                        node: node.id,
                        zone,
                        stocked,
                    },
                    super::iso_eye_ground::EyeScale::new(super::iso_eye_ground::EYE_CRYSTAL_SCALE),
                    WorldAssetRoot(server.load(scene)),
                    RenderLayers::layer(0),
                    transform,
                    Visibility::Hidden,
                ),
            );
        }
    }
}

pub fn update_sites(
    replay: Res<ReplayRes>,
    fog: Res<FogView>,
    playback: Res<Playback>,
    seat_frames: Option<Res<SeatFrames>>,
    melting: Option<Res<super::melt::Melting>>,
    mut sites: Query<(&CryoOutcrop, &mut Visibility)>,
) {
    for (site, mut visibility) in &mut sites {
        *visibility = if site.drawn(
            &replay,
            &fog,
            playback.tick,
            seat_frames.as_deref(),
            melting.as_deref(),
        ) {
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
    use crate::replay::{Frame, NodeFrame, Replay};

    #[test]
    fn the_sampler_loses_the_face_on_melt_or_loss_of_sight() {
        let replay = Replay::default();
        let fog = FogView::default();
        let site = CryoOutcrop {
            node: 7,
            zone: 4,
            stocked: true,
        };
        assert!(site.drawn(&replay, &fog, 0., None, None));
        let melting = super::super::melt::Melting([(4, 1.)].into());
        assert!(!site.drawn(&replay, &fog, 0., None, Some(&melting)));
        let frames = SeatFrames(Vec::new());
        assert!(!site.drawn(&replay, &fog, 0., Some(&frames), None));
    }

    #[test]
    fn exhaustion_and_regrowth_cannot_change_a_remembered_face() {
        let mut replay = Replay::default();
        for (tick, q) in [(1, 10.), (2, 0.), (3, 1.)] {
            replay.frames.push(Frame {
                tick,
                nodes: Some(vec![NodeFrame {
                    id: 7,
                    q,
                    acc: true,
                    by: None,
                }]),
                ..default()
            });
        }
        let selected = |fog: &FogView, tick| {
            [true, false].map(|stocked| {
                CryoOutcrop {
                    node: 7,
                    zone: 4,
                    stocked,
                }
                .visible(&replay, fog, tick, None)
            })
        };
        let mut fog = FogView::default();
        assert_eq!(selected(&fog, 1.), [true, false]);
        assert_eq!(selected(&fog, 2.), [false, true]);
        assert_eq!(selected(&fog, 3.), [true, false]);
        fog.on = true;
        assert_eq!(selected(&fog, 3.), [false, false]);
        fog.zones.insert(4, FogState::Remembered);
        fog.nodes.insert(
            7,
            NodeFog {
                state: FogState::Remembered,
                remembered: Some(0.),
                seen: Some(2),
            },
        );
        assert_eq!(selected(&fog, 3.), [false, true]);
    }
}
