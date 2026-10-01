//! One-shot cleanup of pollution in configured zones.

use std::any::TypeId;

use bevy_ecs::prelude::*;

use crate::ecs::resources::ExtractionPollution;

use super::{MechanicDeclaration, access_type};

pub const DECLARATION: MechanicDeclaration = MechanicDeclaration {
    id: "scheduled_pollution_cleanup",
    reads: &[],
    writes: &["ExtractionPollution"],
    prepared_reads: &[],
    prepared_writes: &[],
    deferred_writes: &[],
    streams: &[],
    observations: &["Observation.visible_zones[].extraction_pollution"],
    actions: &[],
    events: &["pollution_cleanup"],
    snapshot_version: 1,
    certification: None,
};

pub fn access_types() -> [(TypeId, &'static str); 1] {
    [access_type::<ExtractionPollution>()]
}

pub fn access_probe(_pollution: ResMut<ExtractionPollution>) {}

/// Apply a validated cleanup amount to each configured zone.
pub fn apply(pollution: &mut ExtractionPollution, zones: &[u32], amount: f32) {
    for zone in zones {
        pollution.change(*zone, -amount);
    }
}
