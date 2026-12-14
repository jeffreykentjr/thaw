//! The probe takes one cartridge at a time. All moving parts share the
//! observed hand stroke, so seeking or pausing cannot run a second clock.
use super::{BeatKind, VM_TIP};
use crate::fx::beats::{HOLD_END, IMPACT};
use bevy::prelude::*;

#[derive(Component)]
pub struct Cartridge {
    part: Part,
    rest: Transform,
}

#[derive(Clone, Copy)]
enum Part {
    Bridge,
    Shoe(f32),
    Wheel,
    Cup,
    Piston,
    Survey,
}

impl Cartridge {
    pub(super) fn bind(name: &str, rest: Transform) -> Option<Self> {
        let part = match name {
            "ice bridge" => Part::Bridge,
            "ice shoe -1" => Part::Shoe(-1.),
            "ice shoe 1" => Part::Shoe(1.),
            "ore wheel" => Part::Wheel,
            "spore collector" => Part::Cup,
            "sample piston" => Part::Piston,
            "survey contact" => Part::Survey,
            _ => return None,
        };
        Some(Self { part, rest })
    }

    pub(super) fn pose(&self, kind: BeatKind, lane: &str, u: f32) -> (Transform, Visibility) {
        let lane = if kind == BeatKind::Gather { lane } else { "" };
        let selected = match self.part {
            Part::Bridge | Part::Shoe(_) => lane == "power",
            Part::Wheel => lane == "thermal",
            Part::Cup | Part::Piston => lane == "biofilter",
            Part::Survey => !matches!(lane, "power" | "thermal" | "biofilter"),
        };
        let mut t = self.rest;
        if !selected {
            return (t, Visibility::Hidden);
        }
        let axis = VM_TIP.normalize();
        let smooth = |v: f32| {
            let v = v.clamp(0., 1.);
            v * v * (3. - 2. * v)
        };
        let load = smooth((u - IMPACT) / (HOLD_END - IMPACT));
        match self.part {
            Part::Shoe(side) => {
                let across = axis.cross(Vec3::Y).normalize();
                let reopen = smooth((u - HOLD_END) / 0.32);
                t.translation -= across * (side * 0.042 * (load - reopen));
            }
            Part::Wheel => {
                let spin = smooth((u - 0.12) / 0.58);
                t.rotate_local_axis(
                    Dir3::new_unchecked(axis),
                    spin * std::f32::consts::TAU * 1.35,
                );
            }
            Part::Piston => {
                t.translation -= axis * (0.11 * load * (1. - smooth((u - 0.64) / 0.32)))
            }
            _ => {}
        }
        (t, Visibility::Inherited)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn exactly_one_contact_family_shows_and_it_stays_on_axis() {
        let names = [
            "ice bridge",
            "ore wheel",
            "spore collector",
            "survey contact",
        ];
        for (index, lane) in ["power", "thermal", "biofilter", ""].iter().enumerate() {
            for (i, name) in names.iter().enumerate() {
                let part = Cartridge::bind(name, Transform::default()).unwrap();
                let (pose, visible) = part.pose(BeatKind::Gather, lane, HOLD_END);
                assert_eq!(visible == Visibility::Inherited, i == index);
                assert!((pose.rotation * VM_TIP).distance(VM_TIP) < 1e-5);
            }
        }
    }
}
