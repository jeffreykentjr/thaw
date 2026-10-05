use bevy_ecs::prelude::*;
use serde::{Deserialize, Serialize};

use super::components::*;

#[derive(Bundle, Debug, Clone, Serialize, Deserialize)]
pub struct ZoneBundle {
    pub zone_id: ZoneId,
    pub position: Position,
    pub bounds: ZoneBounds,
    pub thaw_state: ThawState,
    pub terrain: Terrain,
    pub biosphere_activity: BiosphereActivity,
    pub comm_interference: CommInterference,
    pub harvest_noise: HarvestNoise,
}

#[derive(Bundle, Debug, Clone, Serialize, Deserialize)]
pub struct RouteBundle {
    pub route_id: RouteId,
    pub endpoints: RouteEndpoints,
    pub traversable: Traversable,
    pub base_traversal_cost: BaseTraversalCost,
    pub traversal_cost: TraversalCost,
    pub thaw_state: RouteThawState,
    /// Route terrain (frozen/thawing/thawed/flooded/overgrown). Independent
    /// of endpoint-zone terrain; disasters can flood a route directly.
    pub terrain: Terrain,
    /// Straight-line travel distance on this route.
    /// Set at spawn from distance(zone_a, zone_b) (zones are points).
    pub length: RouteLength,
}

#[derive(Bundle, Debug, Clone, Serialize, Deserialize)]
pub struct AgentBundle {
    pub agent_id: AgentId,
    pub position: Position,
    pub velocity: Velocity,
    /// Graph-topology authoritative location (InZone or OnRoute).
    pub location: AgentLocation,
    /// Legacy zone tracker kept in sync with `location`. When `location` is
    /// `InZone(z)`, this is `z`. When `location` is `OnRoute { ... }`, this
    /// retains the zone the agent most recently left (so downstream code that
    /// only cares about "nearest zone" keeps working).
    pub current_zone: CurrentZone,
    pub energy: Energy,
    pub exhausted: Exhausted,
    pub inventory: Inventory,
    pub perception_range: PerceptionRange,
    pub perception_shape: PerceptionShape,
    pub action_buffer: ActionBuffer,
    pub action_timestamp: ActionTimestamp,
    pub action_outcome: ActionOutcome,
    pub interrupted_prior: InterruptedPrior,
    pub message_outbox: MessageOutbox,
    pub message_inbox: MessageInbox,
    pub bandwidth_budget: BandwidthBudget,
    pub biosphere_exposure: BiosphereExposure,
    pub corruption_state: CorruptionState,
    pub stationary_ticks: StationaryTicks,
    pub previous_position: PreviousPosition,
    pub messages_sent_this_tick: MessagesSentThisTick,
    pub messages_received_this_tick: MessagesReceivedThisTick,
}

#[derive(Bundle, Debug, Clone, Serialize, Deserialize)]
pub struct ResourceNodeBundle {
    pub node_id: ResourceNodeId,
    pub position: Position,
    pub current_zone: CurrentZone,
    pub resource_type: ResourceNodeType,
    pub quantity: ResourceQuantity,
    pub quality: ResourceQuality,
    pub accessible: Accessible,
    pub requires_thaw: RequiresThawLevel,
    pub degrade_at: DegradeAtThawLevel,
    pub harvest_noise: NodeHarvestNoise,
}

#[derive(Bundle, Debug, Clone, Serialize, Deserialize)]
pub struct OutpostBundle {
    pub outpost: Outpost,
    pub position: Position,
    pub current_zone: CurrentZone,
    pub thermal: ThermalRegulator,
    pub power: PowerGenerator,
    pub biofilter: Biofilter,
    pub processing_station: ProcessingStation,
    pub integrity: Integrity,
    pub contamination: ContaminationLevel,
}

#[derive(Bundle, Debug, Clone, Serialize, Deserialize)]
pub struct FaunaBundle {
    pub fauna_id: FaunaId,
    pub position: Position,
    pub velocity: Velocity,
    pub current_zone: CurrentZone,
    pub fauna_type: FaunaType,
    pub behavior: FaunaBehavior,
    pub stats: FaunaStats,
    pub target: FaunaTarget,
    pub home_zone: FaunaHomeZone,
    pub interest_timer: InterestTimer,
    pub memory: FaunaMemory,
    #[serde(default, skip_serializing_if = "ForagerFedTicks::is_zero")]
    pub forager_fed_ticks: ForagerFedTicks,
}

#[derive(Bundle, Debug, Clone, Serialize, Deserialize)]
pub struct StructureBundle {
    pub structure_id: StructureId,
    pub position: Position,
    pub current_zone: CurrentZone,
    pub structure: Structure,
}

#[derive(Bundle, Debug, Clone, Serialize, Deserialize)]
pub struct FieldStationBundle {
    pub structure_id: StructureId,
    pub position: Position,
    pub current_zone: CurrentZone,
    pub structure: Structure,
    pub processing_station: ProcessingStation,
    pub field_station_slots: FieldStationSlots,
}
