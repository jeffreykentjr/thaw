//! One-shot structure damage from a declared environmental event.

use crate::ecs::components::{CurrentZone, Structure};
use bevy_ecs::prelude::*;
use std::any::TypeId;
use std::ops::DerefMut;

use super::{MechanicDeclaration, access_type};

pub const DECLARATION: MechanicDeclaration = MechanicDeclaration {
    id: "scheduled_structure_damage",
    reads: &["CurrentZone", "Structure"],
    writes: &["Structure"],
    prepared_reads: &["CurrentZone"],
    prepared_writes: &["Structure"],
    deferred_writes: &[],
    streams: &[],
    observations: &["Observation.events", "Observation.visible_structures"],
    actions: &["Repair"],
    events: &["structure_damage"],
    snapshot_version: 1,
    certification: None,
};

pub fn access_types() -> [(TypeId, &'static str); 2] {
    [access_type::<CurrentZone>(), access_type::<Structure>()]
}

pub fn access_probe(_structures: Query<(&CurrentZone, &mut Structure)>) {}

/// Damage every structure in a zone by a fraction of its maximum health.
/// Destroyed structures become non-operational; repairs use the normal action.
pub fn apply<'a, S>(
    structures: impl IntoIterator<Item = (&'a CurrentZone, S)>,
    zones: &[u32],
    damage_fraction: f32,
) where
    S: DerefMut<Target = Structure>,
{
    for (zone, mut structure) in structures {
        if zones.contains(&zone.0.0) {
            structure.health = (structure.health - structure.max_health * damage_fraction).max(0.0);
            if structure.health <= 0.0 {
                structure.operational = false;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::ecs::components::{StructureType, ZoneId};

    #[test]
    fn damage_is_zone_scoped_and_uses_max_health() {
        let in_zone = CurrentZone(ZoneId(3));
        let elsewhere = CurrentZone(ZoneId(4));
        let mut relay = Structure {
            structure_type: StructureType::CommRelay,
            health: 20.0,
            max_health: 100.0,
            operational: true,
        };
        let mut untouched = relay;
        apply(
            [(&in_zone, &mut relay), (&elsewhere, &mut untouched)],
            &[3],
            0.35,
        );
        assert_eq!(relay.health, 0.0);
        assert!(!relay.operational);
        assert_eq!(untouched.health, 20.0);
        assert!(untouched.operational);
    }
}
