//! Episode-authored controls and their bounded world effects.

use std::any::TypeId;

use crate::ecs::components::{
    ActionBuffer, ActionOutcome, AgentId, AgentLocation, CurrentZone, Inventory, PerceptionRange,
    Position, ResourceNodeId, ResourceNodeType, ResourceQuantity, RouteId,
};
use crate::ecs::resources::{EpisodeConfigRes, EventLog, InteractionState, PowerStatus, SimClock};
pub use crate::systems::interactions::apply_interactions as access_probe;
use crate::tech_tree::TechState;

use super::{MechanicDeclaration, access_type};

pub const DECLARATION: MechanicDeclaration = MechanicDeclaration {
    id: "authored_player_interactions",
    reads: &[
        "SimClock",
        "EpisodeConfigRes",
        "PowerStatus",
        "TechState",
        "AgentId",
        "Position",
        "AgentLocation",
        "PerceptionRange",
        "ResourceNodeId",
        "ResourceNodeType",
        "CurrentZone",
        "RouteId",
    ],
    writes: &[
        "InteractionState",
        "EventLog",
        "Inventory",
        "ActionBuffer",
        "ActionOutcome",
        "ResourceQuantity",
    ],
    prepared_reads: &[],
    prepared_writes: &[],
    deferred_writes: &[],
    streams: &[],
    observations: &[
        "Observation.available_actions.can_interact",
        "Observation.routes[].traversable",
        "Spectator.interaction_used",
    ],
    actions: &["Interact"],
    events: &["interaction_used"],
    snapshot_version: 1,
    certification: None,
};

pub fn access_types() -> [(TypeId, &'static str); 18] {
    [
        access_type::<SimClock>(),
        access_type::<EpisodeConfigRes>(),
        access_type::<InteractionState>(),
        access_type::<EventLog>(),
        access_type::<PowerStatus>(),
        access_type::<TechState>(),
        access_type::<AgentId>(),
        access_type::<Position>(),
        access_type::<AgentLocation>(),
        access_type::<PerceptionRange>(),
        access_type::<Inventory>(),
        access_type::<ActionBuffer>(),
        access_type::<ActionOutcome>(),
        access_type::<CurrentZone>(),
        access_type::<ResourceNodeType>(),
        access_type::<ResourceQuantity>(),
        access_type::<ResourceNodeId>(),
        access_type::<RouteId>(),
    ]
}
