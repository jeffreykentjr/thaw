use serde::{Deserialize, Serialize};

use crate::types::{Position2D, ScenarioCriterion};

// -- Control socket request/response types --

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum ControlRequest {
    #[serde(rename = "register")]
    Register { agent_id: u32 },
    #[serde(rename = "ready")]
    Ready { agent_id: u32 },
    #[serde(rename = "advance_ticks")]
    AdvanceTicks { count: u32 },
    #[serde(rename = "info")]
    Info,
    #[serde(rename = "spectate")]
    Spectate,
    #[serde(rename = "rules")]
    Rules,
    /// Fetch the terminal EpisodeScore over the reliable REQ/REP control
    /// socket. The state PUB socket is lossy, so a dropped terminal score can
    /// make the harness mislabel a completed run; this lets the harness pull
    /// the exact same score payload on demand instead. Returns the serialized
    /// EpisodeScore once the episode has ended, or a pending status before.
    #[serde(rename = "final_score")]
    FinalScore,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RegistrationResponse {
    pub status: String,
    pub episode: EpisodeInfo,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EpisodeInfo {
    /// Sim clock rate in ticks per real-time second. Float so configs can
    /// run sub-Hz (e.g. 0.5 or 0.25) without protocol changes -- useful for
    /// experiments that want to give a slow LLM many decisions per episode.
    /// Integer rates (60, 2, 1) still work; existing TOML configs that
    /// declared tick_rate as an integer literal coerce cleanly.
    pub tick_rate: f32,
    pub realtime_lock: bool,
    pub max_ticks: Option<u64>,

    pub mode: String,
    pub extraction: Option<ExtractionInfo>,
    pub scenario_criteria: Option<Vec<ScenarioCriterion>>,

    pub zones: Vec<ZoneInfo>,
    pub routes: Vec<RouteInfo>,
    pub thaw_centers: Vec<ThawCenterInfo>,

    pub outpost: OutpostInfo,

    pub agent_count: u32,
    pub spawn_zone: u32,
    pub initial_energy: f32,
    pub max_energy: f32,
    pub energy_regen_rate: f32,
    pub perception_range: f32,
    pub inventory_slots: u32,
    pub bandwidth_budget: BandwidthInfo,

    pub resource_types: Vec<String>,
    pub params: ParamsInfo,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExtractionInfo {
    pub extraction_tick: u64,
    pub required_heat_cells: u32,
    pub required_fuel_rods: u32,
    pub required_filter_compound: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ZoneInfo {
    pub zone_id: u32,
    pub position: Position2D,
    pub initial_terrain: String,
    pub initial_thaw_level: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RouteInfo {
    pub route_id: u32,
    pub zone_a: u32,
    pub zone_b: u32,
    pub initial_traversable: bool,
    pub base_traversal_cost: f32,
    /// Straight-line travel distance on this route. Equals
    /// `distance(zone_a.position, zone_b.position)` since zones are points.
    /// Computed at spawn.
    pub length: f32,
    pub initial_terrain: String,
}

/// Dynamic route status in the wire observation.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleRoute {
    pub route_id: u32,
    pub zone_a: u32,
    pub zone_b: u32,
    pub traversable: bool,
    pub terrain: String,
    pub thaw_level: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ThawCenterInfo {
    pub position: Position2D,
    pub intensity: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OutpostInfo {
    pub zone_id: u32,
    pub position: Position2D,
    pub initial_integrity: f32,
    pub thermal: SubsystemInfo,
    pub power: SubsystemInfo,
    pub biofilter: SubsystemInfo,
    pub processing_slots: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SubsystemInfo {
    pub initial_buffer: f32,
    pub buffer_max: f32,
    pub drain_rate: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BandwidthInfo {
    pub max: u32,
    pub refill_per_tick: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ParamsInfo {
    pub gather_range: f32,
    pub interact_range: f32,
    pub build_range: f32,
    pub gather_duration: u32,
    pub process_duration: u32,
    pub build_duration_field_station: u32,
    pub build_duration_comm_relay: u32,
    pub repair_duration: u32,
    pub repel_duration: u32,
    pub base_move_cost: f32,
    pub base_gather_cost: f32,
    pub base_process_cost: f32,
    pub base_build_cost: f32,
    pub base_repair_cost: f32,
    pub base_repel_cost: f32,
    pub comm_base_range: f32,
    pub movement_speed: f32,
    pub stalker_speed_multiplier: f32,
    pub stalker_pursuit_grace_ticks: u64,
    pub exposure_threshold: f32,
    pub exposure_decay_rate: f32,
    pub repel_threshold: u32,
    pub repel_window: u64,
    /// Multiplier on the 11 hardcoded per-tick rate constants in the sim
    /// (subsystem health degrade, integrity drain, contamination, cold
    /// damage, leviathan damage, plague xenoflora regen, harvest noise
    /// decay, exposure). Mirrors GameParams.tick_compression. Default 1.0.
    /// Surfaced on the wire so observation rendering can scale numerics
    /// in the GAME_SUMMARY prompt to match the running config.
    #[serde(default = "default_tick_compression")]
    pub tick_compression: f32,
}

fn default_tick_compression() -> f32 {
    1.0
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectateResponse {
    pub obs_endpoint: String,
    pub state_endpoint: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StatusResponse {
    pub status: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ErrorResponse {
    pub status: String,
    pub error: String,
}

// -- Observation --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Observation {
    pub tick: u64,
    pub sim_time: f64,
    pub self_state: Option<SelfState>,
    pub last_action_outcome: Option<ActionOutcomeWire>,
    pub available_actions: AvailableActions,
    pub visible_agents: Vec<VisibleAgent>,
    pub visible_zones: Vec<VisibleZone>,
    #[serde(default)]
    pub visible_routes: Vec<VisibleRoute>,
    pub visible_resources: Vec<VisibleResource>,
    #[serde(default)]
    pub visible_fauna: Vec<VisibleFauna>,
    #[serde(default)]
    pub visible_structures: Vec<VisibleStructure>,
    pub base_status: BaseStatus,
    pub messages: Vec<MessageWire>,
    pub events: Vec<serde_json::Value>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleStructure {
    pub structure_id: u32,
    pub position: Position2D,
    pub structure_type: String,
    pub health_fraction: f32,
    pub operational: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleFauna {
    pub fauna_id: u32,
    pub position: Position2D,
    pub current_zone: u32,
    pub fauna_type: String,
    pub behavior_state: String,
    pub apparent_target: Option<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleAgent {
    pub agent_id: u32,
    pub position: Position2D,
    pub apparent_action: String,
    pub is_exhausted: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleResource {
    pub node_id: u64,
    pub position: Position2D,
    pub resource_type: String,
    pub estimated_quantity: f32,
    pub estimated_quality: f32,
    pub accessible: bool,
    pub being_gathered_by: Option<u32>,
    // Appended optional fields keep older JSON/MessagePack observations
    // deserializable while current simulators always publish Some(...).
    #[serde(default)]
    pub zone_id: Option<u32>,
    #[serde(default)]
    pub quantity_max: Option<f32>,
    #[serde(default)]
    pub regen_rate: Option<f32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SelfState {
    pub position: Position2D,
    pub velocity: Position2D,
    pub energy: f32,
    pub max_energy: f32,
    pub is_exhausted: bool,
    /// Agent's location in the graph topology. Tagged enum: kind = "in_zone" or "on_route".
    pub location: AgentLocationInfo,
    /// Zone-scoped environment fields. When `location.kind == "on_route"` these reflect
    /// the zone the agent most recently left (same-zone and leaving-zone cases both
    /// populate these from that zone's state). For route traversal, consumers should
    /// inspect `location` to know the agent is between zones.
    pub current_zone: u32,
    pub zone_terrain: String,
    pub zone_thaw_level: f32,
    pub zone_biosphere_activity: f32,
    pub bandwidth_remaining: u32,
    pub biosphere_exposure: f32,
    pub corruption_phase: String,
    pub inventory: Vec<InventorySlotWire>,
}

/// Tagged-union wire representation of AgentLocation. `kind` determines which
/// optional fields are populated. For `kind == "in_zone"`, `zone_id` is set.
/// For `kind == "on_route"`, `route_id` and `progress` (in [0.0, 1.0]) are set.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentLocationInfo {
    pub kind: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub zone_id: Option<u32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub route_id: Option<u32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub progress: Option<f32>,
}

impl AgentLocationInfo {
    pub fn in_zone(zone_id: u32) -> Self {
        Self {
            kind: "in_zone".to_string(),
            zone_id: Some(zone_id),
            route_id: None,
            progress: None,
        }
    }

    pub fn on_route(route_id: u32, progress: f32) -> Self {
        Self {
            kind: "on_route".to_string(),
            zone_id: None,
            route_id: Some(route_id),
            progress: Some(progress),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InventorySlotWire {
    pub slot_index: u32,
    pub item_type: Option<String>,
    pub quantity: u32,
    pub quality: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ActionOutcomeWire {
    pub action_submitted: ActionSummaryWire,
    pub action_executed: ActionSummaryWire,
    pub result: String,
    pub detail: Option<String>,
    /// Tick at which this outcome was last updated. Distinguishes byte-
    /// identical retries -- when an agent re-submits the same action with the
    /// same params and gets the same failure, prior outcome dicts were
    /// indistinguishable on the wire (no monotonic differentiator), so
    /// dict-equality stale-detection downstream silently dropped the second
    /// failure. Setting this to clock.tick whenever the outcome resolves
    /// gives consumers a reliable transition signal. Defaults to 0 for
    /// backward compatibility with rollouts predating this field.
    #[serde(default)]
    pub outcome_tick: u64,
    /// Present only on the tick an in-flight action was interrupted. The
    /// apply_* system chain is deterministically ordered (issue #185), so a
    /// redispatch that cancels an in-flight action of a different type can
    /// have its Interrupted result overwritten in the same tick by the
    /// system handling the new action; without this field that interrupt is
    /// never published (issue #182). Cleared again on the following tick.
    /// Absent on rollouts predating this field.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub interrupted_prior: Option<InterruptedPriorWire>,
}

/// Description of an action interrupted mid-flight, published alongside the
/// outcome that displaced it (see ActionOutcomeWire::interrupted_prior).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InterruptedPriorWire {
    /// Action type that was interrupted ("gather", "process", ...).
    pub kind: String,
    /// Ticks between the interrupted action's start and the interrupt.
    pub ticks_elapsed: u32,
    /// "redispatch" when a newly dispatched action cancelled the in-flight
    /// one; "sim" when the environment cancelled it (e.g. the agent was
    /// pushed out of range or the target became blocked).
    pub cause: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ActionSummaryWire {
    pub action_type: String,
    pub target: Option<u64>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct AvailableActions {
    pub can_move: bool,
    #[serde(default)]
    pub can_gather: Vec<GatherTarget>,
    #[serde(default)]
    pub can_process: Vec<ProcessTarget>,
    #[serde(default)]
    pub can_deposit: Vec<DepositTarget>,
    #[serde(default)]
    pub can_repel: Option<RepelInfo>,
    #[serde(default)]
    pub can_send_message: Option<SendMessageInfo>,
    #[serde(default)]
    pub can_build: Option<BuildInfo>,
    #[serde(default)]
    pub can_repair: Vec<RepairTarget>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SendMessageInfo {
    pub bandwidth_remaining: u32,
    pub agents_in_comm_range: Vec<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BuildInfo {
    pub has_materials: bool,
    pub material_quantity: u32,
    pub buildable: Vec<BuildableInfo>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BuildableInfo {
    pub structure_type: String,
    pub material_cost: u32,
    pub can_afford: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RepairTarget {
    pub structure_id: u32,
    pub structure_type: String,
    pub position: Position2D,
    pub health_fraction: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MessageWire {
    pub sender: u32,
    pub tick: u64,
    pub payload: serde_json::Value,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RepelInfo {
    pub in_leviathan_zone: bool,
    pub leviathan_zone: Option<u32>,
    pub current_repel_points: u32,
    pub repel_threshold: u32,
    pub ticks_remaining_in_window: Option<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GatherTarget {
    pub node_id: u64,
    pub resource_type: String,
    pub position: Position2D,
    pub estimated_quantity: f32,
    pub estimated_quality: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProcessTarget {
    pub station_id: u64,
    pub position: Position2D,
    pub open_slots: u32,
    pub processable_inventory_slots: Vec<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DepositTarget {
    pub target_id: u64,
    pub target_type: String,
    pub position: Position2D,
    pub accepts: Vec<String>,
    pub depositable_inventory_slots: Vec<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleZone {
    pub zone_id: u32,
    pub terrain: String,
    pub thaw_level: f32,
    pub biosphere_activity: f32,
    pub has_leviathan: bool,
    pub noise_level: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BaseStatus {
    pub integrity: f32,
    pub thermal: SubsystemStatus,
    pub power: SubsystemStatus,
    pub biofilter: SubsystemStatus,
    pub contamination_level: f32,
    pub processing_station: ProcessingStationStatus,
    pub extraction_depot: Option<ExtractionDepotStatus>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SubsystemStatus {
    pub buffer: f32,
    pub buffer_max: f32,
    pub health: f32,
    pub operational: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProcessingStationStatus {
    pub total_slots: u32,
    pub occupied_slots: u32,
    pub operational: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExtractionDepotStatus {
    pub heat_cells: StoredVsRequired,
    pub fuel_rods: StoredVsRequired,
    pub filter_compound: StoredVsRequired,
    pub ticks_until_extraction: u64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StoredVsRequired {
    pub stored: u32,
    pub required: u32,
}

// -- Global state (published on state PUB socket) --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GlobalState {
    pub tick: u64,
    pub sim_time: f64,
    pub base_integrity: f32,
    pub thaw_progress: f32,
    pub agent_count: u32,
    pub active_disasters: Vec<String>,
    pub fauna_count: u32,
}

#[cfg(test)]
mod tests {
    use super::{Position2D, VisibleResource};
    use serde::Serialize;

    #[derive(Serialize)]
    struct LegacyVisibleResource {
        node_id: u64,
        position: Position2D,
        resource_type: String,
        estimated_quantity: f32,
        estimated_quality: f32,
        accessible: bool,
        being_gathered_by: Option<u32>,
    }

    #[test]
    fn visible_resource_accepts_legacy_payload_without_appended_fields() {
        let legacy = serde_json::json!({
            "node_id": 7,
            "position": {"x": 1.0, "y": 2.0},
            "resource_type": "CryoCrystal",
            "estimated_quantity": 5.0,
            "estimated_quality": 0.9,
            "accessible": true,
            "being_gathered_by": null
        });

        let resource: VisibleResource = serde_json::from_value(legacy).unwrap();
        assert_eq!(resource.zone_id, None);
        assert_eq!(resource.quantity_max, None);
        assert_eq!(resource.regen_rate, None);
    }

    #[test]
    fn visible_resource_accepts_legacy_msgpack_sequence() {
        let legacy = LegacyVisibleResource {
            node_id: 7,
            position: Position2D { x: 1.0, y: 2.0 },
            resource_type: "CryoCrystal".to_string(),
            estimated_quantity: 5.0,
            estimated_quality: 0.9,
            accessible: true,
            being_gathered_by: None,
        };
        let encoded = rmp_serde::to_vec(&legacy).unwrap();
        let resource: VisibleResource = rmp_serde::from_slice(&encoded).unwrap();

        assert_eq!(resource.node_id, 7);
        assert_eq!(resource.zone_id, None);
        assert_eq!(resource.quantity_max, None);
        assert_eq!(resource.regen_rate, None);
    }
}
