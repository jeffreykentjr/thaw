//! Growth that stands up during a biosphere surge. While a zone's observed
//! activity runs above what its thaw explains (`worldstate::View::surge`),
//! clutches of swollen pods rise out of its ground, some torn open, and low
//! blisters creep over the bare soil and roads between them, because the whole
//! zone is dangerous and not only the pods. They sink again as it fades.
//! `fx::world::surges` blows spores out of the open mouths. A zone that is out
//! of sight has none.
//!
//! The clutches are hashed from the zone id and their height follows the
//! playhead alone, so pausing and seeking agree.

use bevy::camera::visibility::RenderLayers;
use bevy::prelude::*;
use bevy::world_serialization::WorldAssetRoot;

use super::iso_world::{IsoAgent, IsoFauna};
use super::overgrowth::{Bed, hash, seat, standing};
use super::regions::Biome;
use crate::fx::FxClock;
use crate::live::ViewState;
use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::ReplayRes;
use crate::seat::SeatFrames;
use crate::worldstate::View;

const SCENE: &str = "embedded://mesh/thaw_surge_pods.glb";
/// Candidate clutches per zone, before roads, work and slopes clear theirs.
const CLUTCHES: u32 = 84;
/// Candidate patches of low creep, which also cross the roads.
const CREEP: u32 = 84;
/// Taller than any pod, so a sunk one is out of sight.
const DEPTH: f32 = 9.0;
/// Pods lie flat within x of a body and stand whole beyond y.
const CLEARED: Vec2 = Vec2::new(7.0, 13.0);
/// The same for the creep, which is ankle high.
const STEPPED: Vec2 = Vec2::new(2.5, 5.0);

/// One clutch, at its place when fully risen.
#[derive(Component)]
pub(crate) struct Clutch {
    zone: u32,
    at: Vec3,
    size: f32,
    /// Its distance from the zone's middle over the zone's radius.
    pub share: f32,
    /// Its scene in the model.
    scene: u32,
}

impl Clutch {
    /// Fixed for the clutch, however it rises and swells.
    pub fn seed(&self) -> u32 {
        self.at.x.to_bits() ^ self.at.z.to_bits().rotate_left(9)
    }

    /// Where spores leave the open pod of a clutch standing at `pose`.
    pub fn mouth(&self, pose: &Transform) -> Option<Vec3> {
        let tall = [7.2, 5.2].get(self.scene as usize)?;
        // The builder bows each open pod over along its own +X.
        Some(pose.transform_point(Vec3::new(0.35, 0.85, 0.0) * *tall))
    }
}

/// How far a surge of this strength has raised the pods. A slight surge
/// still has to be seen, and a strong one only makes them taller.
pub(crate) fn rise(surge: f32) -> f32 {
    let t = (surge / 0.05).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t) * (0.75 + 0.25 * (surge / 0.5).min(1.0))
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub(super) fn update(
    mut commands: Commands,
    server: Res<AssetServer>,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    fog: Res<FogView>,
    seats: Option<Res<SeatFrames>>,
    clock: Res<FxClock>,
    bodies: Query<
        (&Transform, &Visibility),
        (Or<(With<IsoFauna>, With<IsoAgent>)>, Without<Clutch>),
    >,
    mut pods: Query<(&Clutch, &mut Transform, &mut Visibility)>,
) {
    let view = View::new(&replay, seats.as_deref(), &fog);
    let regions = super::presentation::known_resource_regions(&replay, &fog);
    let surging: Vec<(u32, f32)> = regions
        .iter()
        .map(|r| (r.zone, view.surge(r.zone, playback.tick)))
        .filter(|(_, surge)| *surge > 0.01)
        .collect();
    let mut grown = Vec::new();
    if !pods.is_empty() {
        let bodies: Vec<Vec2> = bodies
            .iter()
            .filter(|(_, visible)| **visible != Visibility::Hidden)
            .map(|(at, _)| at.translation.xz())
            .collect();
        for (pod, mut pose, mut visible) in &mut pods {
            if !grown.contains(&pod.zone) {
                grown.push(pod.zone);
            }
            let surge = surging.iter().find(|(zone, _)| *zone == pod.zone);
            let clear = bodies
                .iter()
                .map(|body| {
                    standing(
                        body.distance(pod.at.xz()),
                        if pod.scene == 2 { STEPPED } else { CLEARED },
                    )
                })
                .fold(1.0, f32::min);
            let up = surge.map_or(0.0, |(_, s)| rise(*s)) * clear;
            if up <= 0.0 {
                visible.set_if_neq(Visibility::Hidden);
                continue;
            }
            visible.set_if_neq(Visibility::Inherited);
            // Each breath swells the pods it passes.
            let swell = 1.0 + 0.14 * crate::fx::world::surge_wave(pod.share, clock.t);
            // The low creep has less ground to clear, so it shows first.
            let depth = if pod.scene == 2 { 1.8 } else { DEPTH };
            let next = Transform {
                translation: pod.at - Vec3::Y * depth * (1.0 - up),
                scale: Vec3::new(swell, 1.0, swell) * pod.size,
                ..*pose
            };
            pose.set_if_neq(next);
        }
    }
    let home = regions.iter().find(|r| r.biome == Biome::Camp);
    let height = |p| super::iso_surface::visible_ground_height(p, &regions, &replay);
    for region in &regions {
        if grown.contains(&region.zone) || !surging.iter().any(|(zone, _)| *zone == region.zone) {
            continue;
        }
        let work: Vec<Vec2> = replay
            .map
            .resources
            .iter()
            .filter_map(|node| super::presentation::resource_position(&replay, node))
            .collect();
        let bed = Bed {
            region,
            map: &replay.map,
            work: &work,
            home: home
                .filter(|camp| camp.zone != region.zone)
                .map(|camp| camp.center),
        };
        let gear = super::iso_transect::public_transect(&replay, &regions);
        for clutch in clutches(&bed, height)
            .into_iter()
            .chain(creep(&bed, height))
        {
            if gear.is_some_and(|gear| gear.touches(clutch.at.xz(), 4.5)) {
                continue;
            }
            let salt = clutch.at.x.to_bits() ^ clutch.at.z.to_bits();
            commands.spawn((
                DespawnOnExit(ViewState::Ready),
                WorldAssetRoot(server.load(format!("{SCENE}#Scene{}", clutch.scene))),
                RenderLayers::layer(0),
                Transform::from_translation(clutch.at - Vec3::Y * DEPTH).with_rotation(
                    Quat::from_rotation_y(hash(region.zone, salt, 54) * std::f32::consts::TAU),
                ),
                Visibility::Hidden,
                clutch,
            ));
        }
    }
}

fn clutches(bed: &Bed, height: impl Fn(Vec2) -> f32) -> Vec<Clutch> {
    let region = bed.region;
    (0..CLUTCHES)
        .filter_map(|k| {
            let share = ((k as f32 + 0.5) / CLUTCHES as f32).sqrt();
            let turn = k as f32 * 2.399_963 + hash(region.zone, k, 51) * 1.2;
            let at = region.center + Vec2::from_angle(turn) * region.radius * share;
            if bed.cover(at) < 0.8 {
                return None;
            }
            let (ground, _) = seat(at, 4.5, &height)?;
            Some(Clutch {
                zone: region.zone,
                at: Vec3::new(at.x, ground, at.y),
                size: 0.75 + 0.45 * hash(region.zone, k, 52),
                share,
                scene: u32::from(hash(region.zone, k, 53) < 0.45),
            })
        })
        .collect()
}

/// Low growth over the whole zone up to the station's yard, roads included.
fn creep(bed: &Bed, height: impl Fn(Vec2) -> f32) -> Vec<Clutch> {
    let region = bed.region;
    (0..CREEP)
        .filter_map(|k| {
            let share = ((k as f32 + 0.5) / CREEP as f32).sqrt();
            let turn = k as f32 * 2.399_963 + 0.7 + hash(region.zone, k, 61) * 0.8;
            let at = region.center + Vec2::from_angle(turn) * region.radius * share * 0.96;
            if !bed.outside_station(at) {
                return None;
            }
            let (ground, _) = seat(at, 4.5, &height)?;
            Some(Clutch {
                zone: region.zone,
                at: Vec3::new(at.x, ground, at.y),
                size: 0.8 + 0.4 * hash(region.zone, k, 62),
                share,
                scene: 2,
            })
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::art::regions::Region;
    use crate::replay::{MapData, Route};

    #[test]
    fn pods_keep_off_the_road_and_work_and_repeat_exactly() {
        let region = Region {
            zone: 3,
            center: Vec2::new(20.0, -10.0),
            radius: 46.0,
            biome: Biome::MossHollow,
        };
        let mut map = MapData::default();
        map.routes.push(Route {
            id: Some(0),
            a: [-80.0, -10.0],
            b: [120.0, -10.0],
            length: None,
        });
        let work = [Vec2::new(32.0, 8.0)];
        let bed = Bed {
            region: &region,
            map: &map,
            work: &work,
            home: None,
        };
        let places = || -> Vec<Vec3> { clutches(&bed, |_| 0.0).iter().map(|c| c.at).collect() };
        let grown = places();
        assert_eq!(grown, places());
        assert!(grown.len() > 30, "{}", grown.len());
        for at in grown {
            assert!((at.z + 10.0).abs() > 5.0, "on the road at {at}");
            assert!(at.xz().distance(work[0]) > 5.0, "on the resource at {at}");
        }
        // The creep does cross the road, so the road never looks safe.
        let low = creep(&bed, |_| 0.0);
        assert!(low.iter().any(|c| (c.at.z + 10.0).abs() < 4.0));
    }

    #[test]
    fn a_slight_surge_already_raises_the_pods() {
        assert_eq!(rise(0.0), 0.0);
        assert!(rise(0.06) > 0.7);
        assert!(rise(0.6) > rise(0.06) && rise(1.0) <= 1.0);
    }
}
