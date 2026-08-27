// Re-export all wire types from thaw-protocol so the rest of the sim
// can continue to use `use crate::net::protocol::*`.
pub use thaw_protocol::{
    ActionOutcomeWire, ActionSummaryWire, AgentLocationInfo, AvailableActions, BandwidthInfo,
    BaseStatus, BuildInfo, BuildableInfo, ControlRequest, DepositTarget, EpisodeInfo,
    ErrorResponse, ExtractionDepotStatus, ExtractionInfo, GatherTarget, GlobalState,
    InterruptedPriorWire, InventorySlotWire, MessageWire, Observation, OutpostInfo, ParamsInfo,
    ProcessTarget, ProcessingStationStatus, RegistrationResponse, RepairTarget, RepelInfo,
    RouteInfo, SelfState, SendMessageInfo, SpectateResponse, StatusResponse, StoredVsRequired,
    SubsystemInfo, SubsystemStatus, ThawCenterInfo, VisibleAgent, VisibleFauna, VisibleResource,
    VisibleRoute, VisibleStructure, VisibleZone, ZoneInfo,
};

// -- Helper: build RegistrationResponse from EpisodeConfig --

pub fn registration_response_from_config(
    config: &crate::config::EpisodeConfig,
) -> RegistrationResponse {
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
            initial_terrain: z.initial_terrain.clone(),
            initial_thaw_level: z.initial_thaw_level,
        })
        .collect();

    let zone_positions: std::collections::HashMap<u32, crate::config::Position2D> = config
        .map
        .zones
        .iter()
        .map(|z| (z.zone_id, z.position))
        .collect();

    let routes = config
        .map
        .routes
        .iter()
        .map(|r| {
            let length = match (zone_positions.get(&r.zone_a), zone_positions.get(&r.zone_b)) {
                (Some(pa), Some(pb)) => {
                    let dx = pa.x - pb.x;
                    let dy = pa.y - pb.y;
                    (dx * dx + dy * dy).sqrt()
                }
                _ => 0.0,
            };
            RouteInfo {
                route_id: r.route_id,
                zone_a: r.zone_a,
                zone_b: r.zone_b,
                initial_traversable: r.initial_traversable,
                base_traversal_cost: r.base_traversal_cost,
                length,
                initial_terrain: r
                    .initial_terrain
                    .clone()
                    .unwrap_or_else(|| "frozen".to_string()),
            }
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
                crate::config::GameMode::Scenario(sc) => Some(sc.success_criteria.clone()),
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
                stalker_speed_multiplier: config.fauna.stalker_speed_multiplier,
                stalker_pursuit_grace_ticks: config.fauna.stalker_pursuit_grace_ticks,
                exposure_threshold: config.corruption.exposure_threshold,
                exposure_decay_rate: config.corruption.decay_rate,
                repel_threshold: config.fauna.repel_threshold,
                repel_window: config.fauna.repel_window,
                tick_compression: p.tick_compression,
            },
        },
    }
}
