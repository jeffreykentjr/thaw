//! Public-power station lighting. The station's steam is a particle effect
//! from the kit's stack anchor (`fx::station`).

use bevy::prelude::*;

use crate::playback::Playback;
use crate::replay::ReplayRes;

#[derive(Component)]
pub(super) struct StationPowerLight(f32);

pub(super) fn update_station_life(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    parents: Query<&ChildOf>,
    mut lights: Query<(
        Entity,
        &GlobalTransform,
        &mut PointLight,
        Option<&StationPowerLight>,
    )>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let integrity = frame
        .base_health
        .unwrap_or(replay.episode.initial_integrity)
        / replay.episode.initial_integrity.max(1e-6);
    let powered = frame.power_ok != Some(false) && integrity > 0.0;
    // Both the authored airlock lamp and the exterior task light are public
    // station cues. Dimming their original intensity follows the seat's
    // public power flag and leaves other zones' lighting alone.
    let Some(camp) = replay.map.zones.iter().find(|zone| zone.is_outpost) else {
        return;
    };
    let center = Vec2::new(camp.x, camp.y);
    let layout = super::station_layout::inputs(&replay);
    for (entity, transform, mut light, original) in &mut lights {
        let p = transform.translation();
        let c = light.color.to_linear();
        let warm = c.red > c.green * 1.2 && c.red > c.blue * 1.5;
        let station = layout.as_ref().map_or_else(
            || Vec2::new(p.x, p.z).distance(center) < 45.0,
            |layout| {
                layout.owns(entity)
                    || parents
                        .iter_ancestors(entity)
                        .any(|parent| parent == layout.root)
            },
        );
        if !warm || !station {
            continue;
        }
        let baseline = original.map_or(light.intensity, |saved| saved.0);
        if original.is_none() {
            commands.entity(entity).insert(StationPowerLight(baseline));
        }
        light.intensity = baseline * if powered { 1.0 } else { 0.07 };
    }
}
