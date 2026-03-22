use serde::{Deserialize, Serialize};

use crate::config::Position2D;

// -- Control socket request/response types --

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum ControlRequest {
    #[serde(rename = "register")]
    Register { agent_id: u32 },
    #[serde(rename = "ready")]
    Ready { agent_id: u32 },
    #[serde(rename = "info")]
    Info,
    #[serde(rename = "spectate")]
    Spectate,
    #[serde(rename = "rules")]
    Rules,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RegistrationResponse {
    pub status: String,
    pub episode: EpisodeInfo,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EpisodeInfo {
    pub tick_rate: u32,
    pub realtime_lock: bool,
    pub max_ticks: Option<u64>,

    pub mode: String,
    pub extraction: Option<ExtractionInfo>,
    pub scenario_criteria: Option<Vec<serde_json::Value>>,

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
    pub radius: f32,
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
    pub exposure_threshold: f32,
    pub exposure_decay_rate: f32,
    pub repel_threshold: u32,
    pub repel_window: u64,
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

// -- Minimal observation (phase 3: just tick, sim_time, base_status, visible_zones) --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Observation {
    pub tick: u64,
    pub sim_time: f64,
    pub self_state: Option<SelfState>,
    pub last_action_outcome: Option<ActionOutcomeWire>,
    pub available_actions: AvailableActions,
    pub visible_agents: Vec<VisibleAgent>,
    pub visible_zones: Vec<VisibleZone>,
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
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SelfState {
    pub position: Position2D,
    pub velocity: Position2D,
    pub energy: f32,
    pub max_energy: f32,
    pub is_exhausted: bool,
    pub current_zone: u32,
    pub zone_terrain: String,
    pub zone_thaw_level: f32,
    pub zone_biosphere_activity: f32,
    pub bandwidth_remaining: u32,
    pub biosphere_exposure: f32,
    pub corruption_phase: String,
    pub inventory: Vec<InventorySlotWire>,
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

// -- Helper: build RegistrationResponse from EpisodeConfig --

impl RegistrationResponse {
    pub fn from_config(config: &crate::config::EpisodeConfig) -> Self {
        let mode_str = match &config.game_mode {
            crate::config::GameMode::Extraction(_) => "extraction",
            crate::config::GameMode::Endurance => "endurance",
            crate::config::GameMode::Scenario(_) => "scenario",
        };

        let extraction = match &config.game_mode {
            crate::config::GameMode::Extraction(ext) => Some(ExtractionInfo {
                extraction_tick: ext.extraction_tick,
                required_heat_cells: ext.required_heat_cells,
                required_fuel_rods: ext.required_fuel_rods,
                required_filter_compound: ext.required_filter_compound,
            }),
            _ => None,
        };

        let zones = config
            .map
            .zones
            .iter()
            .map(|z| ZoneInfo {
                zone_id: z.zone_id,
                position: z.position,
                radius: z.radius,
                initial_terrain: z.initial_terrain.clone(),
                initial_thaw_level: z.initial_thaw_level,
            })
            .collect();

        let routes = config
            .map
            .routes
            .iter()
            .map(|r| RouteInfo {
                route_id: r.route_id,
                zone_a: r.zone_a,
                zone_b: r.zone_b,
                initial_traversable: r.initial_traversable,
                base_traversal_cost: r.base_traversal_cost,
            })
            .collect();

        let thaw_centers = config
            .thaw
            .thaw_centers
            .iter()
            .map(|c| ThawCenterInfo {
                position: c.position,
                intensity: c.intensity,
            })
            .collect();

        let resource_types = vec![
            "GeothermalOre".to_string(),
            "CryoCrystal".to_string(),
            "XenofloraSample".to_string(),
        ];

        let p = &config.params;

        RegistrationResponse {
            status: "ok".to_string(),
            episode: EpisodeInfo {
                tick_rate: config.tick_rate,
                realtime_lock: config.realtime_lock,
                max_ticks: config.max_ticks,
                mode: mode_str.to_string(),
                extraction,
                scenario_criteria: match &config.game_mode {
                    crate::config::GameMode::Scenario(sc) => {
                        let values: Vec<serde_json::Value> = sc
                            .success_criteria
                            .iter()
                            .filter_map(|c| serde_json::to_value(c).ok())
                            .collect();
                        Some(values)
                    }
                    _ => None,
                },
                zones,
                routes,
                thaw_centers,
                outpost: OutpostInfo {
                    zone_id: config.outpost.zone_id,
                    position: config.outpost.position,
                    initial_integrity: config.outpost.initial_integrity,
                    thermal: SubsystemInfo {
                        initial_buffer: config.outpost.thermal.initial_buffer,
                        buffer_max: config.outpost.thermal.buffer_max,
                        drain_rate: config.outpost.thermal.drain_rate,
                    },
                    power: SubsystemInfo {
                        initial_buffer: config.outpost.power.initial_buffer,
                        buffer_max: config.outpost.power.buffer_max,
                        drain_rate: config.outpost.power.drain_rate,
                    },
                    biofilter: SubsystemInfo {
                        initial_buffer: config.outpost.biofilter.initial_buffer,
                        buffer_max: config.outpost.biofilter.buffer_max,
                        drain_rate: config.outpost.biofilter.drain_rate,
                    },
                    processing_slots: config.outpost.processing_slots,
                },
                agent_count: config.agents.count,
                spawn_zone: config.agents.spawn_zone,
                initial_energy: config.agents.initial_energy,
                max_energy: config.agents.max_energy,
                energy_regen_rate: config.agents.energy_regen_rate,
                perception_range: config.agents.perception_range,
                inventory_slots: config.agents.inventory_slots,
                bandwidth_budget: BandwidthInfo {
                    max: config.agents.bandwidth.max,
                    refill_per_tick: config.agents.bandwidth.refill_per_tick,
                },
                resource_types,
                params: ParamsInfo {
                    gather_range: p.gather_range,
                    interact_range: p.interact_range,
                    build_range: p.build_range,
                    gather_duration: p.gather_duration,
                    process_duration: p.process_duration,
                    build_duration_field_station: p.build_duration_field_station,
                    build_duration_comm_relay: p.build_duration_comm_relay,
                    repair_duration: p.repair_duration,
                    repel_duration: p.repel_duration,
                    base_move_cost: p.base_move_cost,
                    base_gather_cost: p.base_gather_cost,
                    base_process_cost: p.base_process_cost,
                    base_build_cost: p.base_build_cost,
                    base_repair_cost: p.base_repair_cost,
                    base_repel_cost: p.base_repel_cost,
                    comm_base_range: p.comm_base_range,
                    movement_speed: p.movement_speed,
                    exposure_threshold: config.corruption.exposure_threshold,
                    exposure_decay_rate: config.corruption.decay_rate,
                    repel_threshold: config.fauna.repel_threshold,
                    repel_window: config.fauna.repel_window,
                },
            },
        }
    }
}
