//! Fixed-interval recovery of resource nodes that opt in through episode config.

use bevy_ecs::prelude::*;

use crate::ecs::components::{ResourceNodeId, ResourceQuantity};
use crate::ecs::resources::SimClock;

/// Runs immediately after continuous regeneration in the same FixedUpdate.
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
