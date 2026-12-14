//! Actor readability: the art bible's size floor (section 7). A scientist
//! is at least `FxSettings::actor_floor` of the viewport height (5.5%,
//! the full-map target; the floor is 4.5%). At the follow zoom scientists
//! are already about 11% tall and keep their modeled size; as the camera
//! pulls back far enough to break the floor, scientists and small fauna
//! grow just enough to hold it. Presentation only: the recorded position
//! is the actor's ground contact at every scale.

use bevy::prelude::*;

use crate::art::iso_world::{IsoAgent, IsoFauna, SCIENTIST_ROOT_SCALE};
use crate::camera::IsoCamera;
use crate::playback::Playback;
use crate::replay::ReplayRes;

use super::FxSettings;

/// A scientist's modeled height in world units (one scale unit, "su").
pub const SCIENTIST_HEIGHT: f32 = 18.6;
/// Actors never grow past this factor, however far the camera pulls back.
const MAX_GROWTH: f32 = 2.0;

/// The growth that lifts an actor `px` pixels tall in a viewport `height`
/// pixels tall to the `floor` fraction of it.
pub fn floor_factor(px: f32, height: f32, floor: f32) -> f32 {
    if px <= 0.0 || height <= 0.0 {
        return 1.0;
    }
    (floor * height / px).clamp(1.0, MAX_GROWTH)
}

/// A modeled scientist's height on screen at `at`, in logical pixels, and
/// the viewport height.
fn projected_height(camera: &Camera, transform: &GlobalTransform, at: Vec3) -> Option<(f32, f32)> {
    let foot = camera.world_to_viewport(transform, at).ok()?;
    let head = camera
        .world_to_viewport(transform, at + Vec3::Y * SCIENTIST_HEIGHT)
        .ok()?;
    let height = camera.logical_viewport_size()?.y;
    Some(((foot - head).length(), height))
}

#[allow(clippy::type_complexity)]
pub(super) fn scale_actors(
    camera: Query<(&Camera, &GlobalTransform, &Projection), With<IsoCamera>>,
    rig: Option<Res<crate::camera::CameraRig>>,
    settings: Res<FxSettings>,
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    mut agents: Query<&mut Transform, (With<IsoAgent>, Without<IsoFauna>)>,
    mut fauna: Query<(&IsoFauna, &mut Transform), Without<IsoAgent>>,
) {
    // Measured at the view center: an orthographic camera draws the same
    // height anywhere in the frame.
    // A perspective shot has no single pixel scale. Measuring a distant
    // point would inflate nearby actors, sometimes to twice their height.
    let ego = rig.is_some_and(|r| r.mode.is_ego());
    let f = camera
        .single()
        .ok()
        .filter(|(_, _, lens)| !ego && matches!(lens, Projection::Orthographic(_)))
        .and_then(|(camera, transform, _)| {
            let center = transform.translation() + transform.forward().as_vec3() * 640.0;
            projected_height(camera, transform, center)
        })
        .map_or(1.0, |(px, height)| {
            floor_factor(px, height, settings.actor_floor)
        });
    for mut t in &mut agents {
        t.scale = Vec3::splat(SCIENTIST_ROOT_SCALE * f);
    }
    let frame = replay.try_frame(pb.tick);
    for (slot, mut t) in &mut fauna {
        // A leviathan already fills its zone; only the small kinds grow. A
        // slot past the frame's fauna can only hold a repelled leviathan
        // leaving (`iso_world::exit_ghosts`), so it keeps full size too.
        let large = frame
            .and_then(|frame| frame.fauna.get(slot.index()).map(|a| a.kind == "leviathan"))
            .unwrap_or(true);
        t.scale = Vec3::splat(if large { 1.0 } else { f });
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn actors_grow_only_below_the_floor() {
        // 11% tall at the follow camera: unchanged.
        assert_eq!(floor_factor(119.0, 1080.0, 0.055), 1.0);
        // 3% tall: grown to 5.5%.
        let f = floor_factor(32.4, 1080.0, 0.055);
        assert!((32.4 * f / 1080.0 - 0.055).abs() < 1e-4);
        // Never more than the cap.
        assert_eq!(floor_factor(1.0, 1080.0, 0.055), MAX_GROWTH);
    }
}
