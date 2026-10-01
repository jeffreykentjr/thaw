//! Fixed-interval recovery of resource nodes that opt in through episode config.

use bevy_ecs::prelude::*;

use crate::ecs::components::{ResourceNodeId, ResourceQuantity};
use crate::ecs::resources::SimClock;

use super::{MechanicDeclaration, access_type};
use std::any::TypeId;

pub const DECLARATION: MechanicDeclaration = MechanicDeclaration {
    id: "resource_recovery_pulse",
    reads: &["SimClock", "ResourceNodeId"],
    writes: &["ResourceQuantity"],
    prepared_reads: &[],
    prepared_writes: &[],
    deferred_writes: &[],
    streams: &[],
    observations: &["Observation.visible_resources"],
    actions: &[],
    events: &[],
    snapshot_version: 1,
    certification: None,
};

pub fn access_types() -> [(TypeId, &'static str); 3] {
    [
        access_type::<SimClock>(),
        access_type::<ResourceNodeId>(),
        access_type::<ResourceQuantity>(),
    ]
}

/// Runs immediately after continuous regeneration in the same FixedUpdate.
/// The actual system is the access probe, so its Bevy parameters cannot drift
/// independently of the checked declaration.
pub fn tick_recovery(
    clock: Res<SimClock>,
    mut nodes: Query<(&ResourceNodeId, &mut ResourceQuantity)>,
) {
    for (_node_id, mut quantity) in nodes.iter_mut() {
        if quantity.current < quantity.max
            && let Some(pulse) = quantity.recovery_pulse
            && clock.tick.is_multiple_of(pulse.interval_ticks)
        {
            quantity.current = (quantity.current + pulse.amount).min(quantity.max);
        }
    }
}
