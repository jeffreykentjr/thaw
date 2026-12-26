//! Limit the first-person sampler to the near side of visible cups and ice.
//! Run in instrument space so the same stroke works at every camera pitch.

use bevy::prelude::*;

use super::VM_TIP;
use crate::art::iso_geothermal_site::{GeothermalSite, WarmCrevice, site_visible};
use crate::art::iso_resource_site::CryoOutcrop;
use crate::art::melt::Melting;
use crate::overlay_fog::FogView;
use crate::replay::Replay;
use crate::seat::model::SeatFrames;

#[derive(bevy::ecs::system::SystemParam)]
pub struct SamplerContact<'w, 's> {
    roots: Query<
        'w,
        's,
        (
            Entity,
            &'static WarmCrevice,
            &'static GlobalTransform,
            &'static InheritedVisibility,
        ),
    >,
    basalt: Query<
        'w,
        's,
        (
            Entity,
            &'static GeothermalSite,
            &'static GlobalTransform,
            &'static InheritedVisibility,
        ),
    >,
    crystals: Query<
        'w,
        's,
        (
            Entity,
            &'static CryoOutcrop,
            &'static GlobalTransform,
            &'static InheritedVisibility,
        ),
    >,
    frames: Option<Res<'w, SeatFrames>>,
    melting: Option<Res<'w, Melting>>,
    children: Query<'w, 's, &'static Children>,
    parts: Query<'w, 's, (&'static Mesh3d, &'static GlobalTransform)>,
    meshes: Option<Res<'w, Assets<Mesh>>>,
}

impl SamplerContact<'_, '_> {
    pub(super) fn constrain(
        &self,
        replay: &Replay,
        fog: &FogView,
        tick: f32,
        eye: &Transform,
        pose: &mut Transform,
    ) {
        let Some(meshes) = self.meshes.as_ref() else {
            return;
        };
        let axis = pose.rotation * VM_TIP.normalize();
        let tip = eye.transform_point(pose.transform_point(VM_TIP));
        let frame = Transform::from_translation(tip).with_rotation(
            eye.rotation * pose.rotation * Quat::from_rotation_arc(Vec3::NEG_Z, VM_TIP.normalize()),
        );
        let local = frame.compute_affine().inverse();
        let mut retreat = 0.0_f32;
        let near = |at: &GlobalTransform, visible: &InheritedVisibility| {
            visible.get() && at.translation().distance_squared(tip) <= 18.0 * 18.0
        };
        let cups = self.roots.iter().filter_map(|(root, site, at, visible)| {
            (near(at, visible) && site.visible(replay, fog, tick)).then_some(root)
        });
        // A shoe can catch the side of a crystal even when the center of
        // the instrument reaches the intended point on the seam.
        let ice = self
            .crystals
            .iter()
            .filter_map(|(root, site, at, visible)| {
                (near(at, visible)
                    && site.drawn(
                        replay,
                        fog,
                        tick,
                        self.frames.as_deref(),
                        self.melting.as_deref(),
                    ))
                .then_some(root)
            });
        let basalt = self.basalt.iter().filter_map(|(root, site, at, visible)| {
            (near(at, visible) && site_visible(&replay.map, fog, site.zone())).then_some(root)
        });
        for root in cups.chain(ice).chain(basalt) {
            for part in self.children.iter_descendants(root) {
                let Ok((id, world)) = self.parts.get(part) else {
                    continue;
                };
                let Some(mesh) = meshes.get(&id.0) else {
                    continue;
                };
                let Ok(triangles) = mesh.triangles() else {
                    continue;
                };
                let to_tool = local * world.affine();
                for face in triangles {
                    let tri = face.vertices.map(|p| to_tool.transform_point3(p));
                    retreat = retreat.max(clearance(tri));
                }
            }
        }
        pose.translation -= axis * retreat;
    }
}

// Sweep the shoes, neck and wider housing from the wrist out to the tip.
// Clipping the face to each section catches even a sliver of rim that
// crosses the casing without hitting the center line. Positive Z points
// back up the shaft. Ignore surfaces behind the wrist.
fn clearance([a, b, c]: [Vec3; 3]) -> f32 {
    let low = a.min(b).min(c);
    let high = a.max(b).max(c);
    if high.z < -0.05
        || low.z > VM_TIP.length()
        || low.x > 0.31
        || low.y > 0.31
        || high.x < -0.31
        || high.y < -0.31
    {
        return 0.0;
    }
    let mut result = 0.0_f32;
    for (width, front) in [(0.16, -0.045), (0.23, 0.14), (0.31, 0.42)] {
        if high.z <= front + result {
            continue;
        }
        // Clipping a triangle by five planes produces at most eight vertices.
        let mut polygon = [Vec3::ZERO; 8];
        polygon[..3].copy_from_slice(&[a, b, c]);
        let mut count = 3;
        for (normal, limit) in [
            (Vec3::X, width),
            (Vec3::NEG_X, width),
            (Vec3::Y, width),
            (Vec3::NEG_Y, width),
            (Vec3::Z, VM_TIP.length()),
        ] {
            if count == 0 {
                break;
            }
            let input = polygon;
            let mut prev = input[count - 1];
            let mut d = prev.dot(normal) - limit;
            let mut written = 0;
            for &next in &input[..count] {
                let e = next.dot(normal) - limit;
                if (d < 0.0 && e > 0.0) || (e < 0.0 && d > 0.0) {
                    polygon[written] = prev.lerp(next, d / (d - e));
                    written += 1;
                }
                if e <= 0.0 {
                    polygon[written] = next;
                    written += 1;
                }
                prev = next;
                d = e;
            }
            count = written;
        }
        for p in &polygon[..count] {
            result = result.max(p.z - front);
        }
    }
    result
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn stop_at_the_near_rim_even_when_the_center_ray_misses() {
        for (x, expected) in [(0.12, 0.545), (0.19, 0.36), (0.26, 0.08), (0.36, 0.0)] {
            let face = [
                Vec3::new(x, -1.0, 0.5),
                Vec3::new(x, 1.0, 0.5),
                Vec3::new(1.0, 0.0, 0.5),
            ];
            let distance = clearance(face);
            assert!((distance - expected).abs() < 1e-5);
            assert!(clearance(face.map(|v| v - Vec3::Z * distance)) < 1e-5);
            assert_eq!(clearance(face.map(|v| v + Vec3::Z * 3.0)), 0.0);
        }
    }
}
