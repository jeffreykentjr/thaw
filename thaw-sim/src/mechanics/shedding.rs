//! Opt-in fixed-tick loss from exposed resource veins.

use std::any::TypeId;

use bevy_ecs::prelude::*;

use crate::ecs::components::{ResourceNodeId, ResourceQuantity};
use crate::ecs::resources::SimClock;

use super::{MechanicDeclaration, access_type};

pub const DECLARATION: MechanicDeclaration = MechanicDeclaration {
    id: "vein_shedding",
    reads: &["SimClock", "ResourceNodeId"],
    writes: &["ResourceQuantity"],
    prepared_reads: &[],
    prepared_writes: &[],
    deferred_writes: &[],
    streams: &[],
    observations: &["Observation.visible_resources.estimated_quantity"],
    actions: &["Action::Gather"],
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

pub fn tick_shedding(
    clock: Res<SimClock>,
    mut nodes: Query<(&ResourceNodeId, &mut ResourceQuantity)>,
) {
    for (_node_id, mut quantity) in nodes.iter_mut() {
        if let Some(shedding) = quantity.vein_shedding
            && clock.tick.is_multiple_of(shedding.interval_ticks)
        {
            quantity.current = (quantity.current - shedding.amount).max(0.0);
        }
    }
}
