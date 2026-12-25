//! The answer to a `rules` control request, built from the resolved config
//! of the running episode.
//!
//! `thaw-rules.json` holds the prose that no config can supply (what an
//! action does, how a mechanic behaves). It is compiled into the binary, so
//! the answer does not depend on the directory the sim was started from.
//! This module selects from it the actions the episode accepts and the
//! mechanics the episode switches on, and attaches the episode's own
//! player-facing numbers as `parameters`.
//!
//! Nothing a scientist must not know leaves here. Left out on purpose: the
//! seed, the fauna schedule and its draw (arrival ticks, zones, counts), the
//! corruption schedule and its draw (victim, onset tick or window, count,
//! `dry_run`), every disaster (trigger, tick, zone, effect), the windows,
//! zones, routes and strengths of scheduled weather and route storms, the
//! season phase lengths and the seasonal multipliers of regrowth and spread,
//! per-scientist skill and perception values, hidden research effects, the
//! thaw rate, and the resource spawn table (which zone holds what, and how
//! much; a recurring site setting is given by resource type only). A null
//! twin and its member therefore answer the same.

use serde_json::{Map, Value, json};

use crate::config::{EpisodeConfig, GameMode, ResourceSpawnConfig};
use crate::net::protocol::{map_extent, scientist_registration_response_from_config};
use thaw_protocol::FaunaKind;

/// The file the prose comes from, at the repository root.
pub const RULES_FILE: &str = "thaw-rules.json";

/// The prose, compiled in.
const RULES_PROSE: &str = include_str!("../../../thaw-rules.json");

/// The version of the answer's shape. Version 1 was the static file.
pub const RULES_VERSION: u32 = 2;

/// Every action the protocol defines, by `Action::action_type_str`, in the
/// order the answer lists them.
pub const ALL_ACTIONS: [&str; 19] = [
    "noop",
    "move",
    "gather",
    "process",
    "deposit",
    "build",
    "repair",
    "repel",
    "send_message",
    "quarantine",
    "set_team_marker",
    "claim_team_task",
    "release_team_task",
    "store_raw",
    "take_raw",
    "maintenance",
    "publish_route",
    "give_raw",
    "interact",
];

/// Every key `mechanics` can carry, each with prose in the rules file
/// (`fauna` and the two corruption machines take theirs from the file's
/// `fauna` and `corruption` sections).
pub const ALL_MECHANICS: [&str; 28] = [
    "custom_content",
    "raw_cache",
    "outpost_maintenance",
    "direct_raw_handoff",
    "shared_routes",
    "team_markers",
    "message_range_limit",
    "message_payload_corruption",
    "message_drop",
    "message_delay",
    "message_channels",
    "carried_raw_decay",
    "pollution",
    "geothermal_fuel_recipe",
    "research",
    "interactions",
    "weather",
    "route_storms",
    "seasons",
    "scientist_skills",
    "restricted_perception",
    "resource_spread",
    "resource_recovery_pulse",
    "weather_sensitive_regrowth",
    "route_gates",
    "fauna",
    "corruption_scheduled_program",
    "corruption_exposure",
];

/// Whether the running episode accepts `action`. The core loop, building,
/// repel and messaging are accepted in every episode; the rest belong to an
/// opt-in mechanic.
pub fn action_available(config: &EpisodeConfig, action: &str) -> bool {
    match action {
        "quarantine" => config.corruption.has_quarantine(),
        "set_team_marker" | "claim_team_task" | "release_team_task" => {
            config.team_markers.is_some()
        }
        "store_raw" | "take_raw" => config.outpost.raw_cache_slots > 0,
        "maintenance" => config.outpost.maintenance_enabled,
        "publish_route" => config.shared_routes.is_some(),
        "give_raw" => config.params.direct_raw_handoff,
        "interact" => !config.map.interactions.is_empty(),
        _ => ALL_ACTIONS.contains(&action),
    }
}

/// The fauna kinds this episode can produce, as the prompt text names them:
/// a kind on the schedule (a draw of zero arrivals names none), or a kind
/// whose natural gate is set to something other than its off value.
fn fauna_kinds(config: &EpisodeConfig) -> Vec<&'static str> {
    let fauna = &config.fauna;
    let mut kinds: Vec<FaunaKind> = fauna.schedule.iter().map(|entry| entry.kind).collect();
    if let Some(draw) = &fauna.schedule_draw
        && draw.count > 0
    {
        kinds.push(draw.kind);
    }
    if fauna.natural_spawns {
        if fauna.leviathan_spawn_chance_per_tick > 0.0 {
            kinds.push(FaunaKind::Leviathan);
        }
        if fauna.stalker_biosphere_threshold < 1.0
            && fauna.stalker_stationary_threshold < 999_999_999
        {
            kinds.push(FaunaKind::Stalker);
        }
        if fauna.grazer_noise_threshold < 999_999.0 {
            kinds.push(FaunaKind::Grazer);
        }
    }
    [
        FaunaKind::Leviathan,
        FaunaKind::Stalker,
        FaunaKind::Grazer,
        FaunaKind::Forager,
        FaunaKind::SeedCarrier,
    ]
    .into_iter()
    .filter(|kind| kinds.contains(kind))
    .map(FaunaKind::as_str)
    .collect()
}

/// How long a leviathan of this episode stays, as the prompt text counts
/// it: the stay of each scheduled or drawn leviathan (its own
/// `departure_ticks`, else the default), and the default when a natural
/// leviathan can spawn. Sorted, each value once.
fn leviathan_departure_ticks(config: &EpisodeConfig) -> Vec<u64> {
    let fauna = &config.fauna;
    let default = fauna.leviathan_departure_ticks;
    let mut stays: Vec<u64> = fauna
        .schedule
        .iter()
        .filter(|entry| entry.kind == FaunaKind::Leviathan)
        .map(|entry| entry.departure_ticks.unwrap_or(default))
        .collect();
    if let Some(draw) = &fauna.schedule_draw
        && draw.kind == FaunaKind::Leviathan
        && draw.count > 0
    {
        stays.push(draw.departure_ticks.unwrap_or(default));
    }
    if fauna.natural_spawns && fauna.leviathan_spawn_chance_per_tick > 0.0 {
        stays.push(default);
    }
    stays.sort_unstable();
    stays.dedup();
    stays
}

/// The distinct values of one optional per-site setting, by resource type.
/// Zones and stock are left out: the spawn table is not part of the rules.
fn by_resource_type(
    config: &EpisodeConfig,
    setting: impl Fn(&ResourceSpawnConfig) -> Option<Value>,
) -> Map<String, Value> {
    let mut by_type: Map<String, Value> = Map::new();
    for resource in &config.resources {
        let Some(value) = setting(resource) else {
            continue;
        };
        let values = by_type
            .entry(resource.resource_type.clone())
            .or_insert_with(|| json!([]))
            .as_array_mut()
            .expect("inserted as an array");
        if !values.contains(&value) {
            values.push(value);
        }
    }
    by_type
}

/// This episode's numbers for one available action.
fn action_parameters(config: &EpisodeConfig, info: &Value, action: &str) -> Value {
    let p = &config.params;
    match action {
        "move" => json!({
            "movement_speed": p.movement_speed,
            "base_move_cost": p.base_move_cost,
        }),
        "gather" => json!({
            "gather_range": p.gather_range,
            "gather_duration": p.gather_duration,
            "base_gather_cost": p.base_gather_cost,
            "inventory_slots": config.agents.inventory_slots,
        }),
        "process" => json!({
            "interact_range": p.interact_range,
            "process_duration": p.process_duration,
            "base_process_cost": p.base_process_cost,
            "outpost_processing_slots": config.outpost.processing_slots,
        }),
        "deposit" | "give_raw" => json!({ "interact_range": p.interact_range }),
        "build" => json!({
            "build_range": p.build_range,
            "build_duration_field_station": p.build_duration_field_station,
            "build_duration_comm_relay": p.build_duration_comm_relay,
            "base_build_cost": p.base_build_cost,
        }),
        "repair" => json!({
            "interact_range": p.interact_range,
            "repair_duration": p.repair_duration,
            "base_repair_cost": p.base_repair_cost,
        }),
        "repel" => json!({
            "repel_duration": p.repel_duration,
            "base_repel_cost": p.base_repel_cost,
            "repel_threshold": config.fauna.repel_threshold,
            "repel_window": config.fauna.repel_window,
        }),
        "send_message" => json!({
            "comm_base_range": p.comm_base_range,
            "bandwidth": info["bandwidth_budget"],
        }),
        "quarantine" => {
            let quarantine = config.corruption.quarantine_or_default();
            json!({
                "file_ticks": quarantine.file_ticks,
                "file_energy": p.base_process_cost,
                "duration_ticks": quarantine.duration_ticks,
                "cure": quarantine.cure,
                "blocks_work": quarantine.blocks_work,
            })
        }
        "set_team_marker" | "claim_team_task" | "release_team_task" => json!({
            "ttl_ticks": config.team_markers.as_ref().map(|markers| markers.ttl_ticks),
            "max_text_bytes": 64,
        }),
        "store_raw" | "take_raw" => json!({
            "interact_range": p.interact_range,
            "raw_cache_slots": config.outpost.raw_cache_slots,
            "raw_cache_unit_capacity": config.outpost.raw_cache_unit_capacity,
        }),
        "maintenance" => json!({
            "interact_range": p.interact_range,
            "repair_duration": p.repair_duration,
            "base_repair_cost": p.base_repair_cost,
        }),
        "publish_route" => json!({
            "ttl_ticks": config.shared_routes.as_ref().map(|routes| routes.ttl_ticks),
            "max_entries": config.shared_routes.as_ref().map(|routes| routes.max_entries),
        }),
        _ => json!({}),
    }
}

/// The mechanics this episode switches on, each with its player-facing
/// numbers. A mechanic that is off has no entry.
fn enabled_mechanics(config: &EpisodeConfig, info: &Value) -> Vec<(&'static str, Value)> {
    let p = &config.params;
    let outpost = &config.outpost;
    let bandwidth = &config.agents.bandwidth;
    let agents = &config.agents;
    let mut on: Vec<(&'static str, Value)> = Vec::new();

    if crate::content_registry::active_custom_content_fingerprint().is_some() {
        on.push(("custom_content", json!({})));
    }
    if outpost.raw_cache_slots > 0 {
        let by_item: Map<String, Value> = outpost
            .raw_cache_spoilage_by_item
            .iter()
            .map(|(item, ticks)| (item.observation_id(), json!(ticks)))
            .collect();
        on.push((
            "raw_cache",
            json!({
                "raw_cache_slots": outpost.raw_cache_slots,
                "raw_cache_unit_capacity": outpost.raw_cache_unit_capacity,
                "raw_cache_spoilage_ticks": outpost.raw_cache_spoilage_ticks,
                "raw_cache_spoilage_by_item": by_item,
            }),
        ));
    }
    if outpost.maintenance_enabled {
        on.push((
            "outpost_maintenance",
            json!({ "repair_duration": p.repair_duration, "health_restored": 25.0 }),
        ));
    }
    if p.direct_raw_handoff {
        on.push((
            "direct_raw_handoff",
            json!({ "interact_range": p.interact_range }),
        ));
    }
    if let Some(routes) = &config.shared_routes {
        on.push((
            "shared_routes",
            json!({ "ttl_ticks": routes.ttl_ticks, "max_entries": routes.max_entries }),
        ));
    }
    if let Some(markers) = &config.team_markers {
        on.push((
            "team_markers",
            json!({ "ttl_ticks": markers.ttl_ticks, "max_text_bytes": 64 }),
        ));
    }
    if let Some(limit) = bandwidth.range_limit {
        on.push(("message_range_limit", json!({ "range_limit": limit })));
    }
    if bandwidth.payload_corruption_chance > 0.0 {
        on.push((
            "message_payload_corruption",
            json!({ "payload_corruption_chance": bandwidth.payload_corruption_chance }),
        ));
    }
    if bandwidth.drop_chance > 0.0 {
        on.push((
            "message_drop",
            json!({ "drop_chance": bandwidth.drop_chance }),
        ));
    }
    if bandwidth.delivery_delay_ticks > 0 {
        on.push((
            "message_delay",
            json!({ "delivery_delay_ticks": bandwidth.delivery_delay_ticks }),
        ));
    }
    if bandwidth.channels.is_some() || bandwidth.ping_cost.is_some() {
        on.push((
            "message_channels",
            json!({ "channels": bandwidth.channels, "ping_cost": bandwidth.ping_cost }),
        ));
    }
    if let Some(ticks) = p.carried_raw_decay_ticks {
        on.push((
            "carried_raw_decay",
            json!({ "carried_raw_decay_ticks": ticks }),
        ));
    }
    if p.extraction_pollution_per_gather.is_some() {
        on.push((
            "pollution",
            json!({
                "extraction_pollution_per_gather": p.extraction_pollution_per_gather,
                "processing_pollution_per_unit": p.processing_pollution_per_unit,
                "extraction_pollution_decay_per_tick": p.extraction_pollution_decay_per_tick,
                "extraction_pollution_spread_per_tick": p.extraction_pollution_spread_per_tick,
                "xenoflora_pollution_regen_penalty": p.xenoflora_pollution_regen_penalty,
                "xenoflora_pollution_loss_per_tick": p.xenoflora_pollution_loss_per_tick,
                "pollution_signal_loss": p.pollution_signal_loss,
            }),
        ));
    }
    if p.geothermal_fuel_recipe {
        on.push(("geothermal_fuel_recipe", json!({})));
    }
    if config.tech_tree.is_some() {
        // The registration answer's graph, hidden effects already removed.
        on.push(("research", json!({ "tech_tree": info["tech_tree"] })));
    }
    if !config.map.interactions.is_empty() {
        on.push(("interactions", json!({ "required_actions": ["interact"] })));
    }
    if let Some(weather) = &config.weather
        && !weather.events.is_empty()
    {
        let effects: Vec<&str> = [
            (
                "energy_regen",
                weather
                    .events
                    .iter()
                    .any(|e| e.energy_regen_multiplier.is_some()),
            ),
            (
                "energy_drain",
                weather
                    .events
                    .iter()
                    .any(|e| e.energy_drain_per_tick.is_some()),
            ),
            (
                "resource_regrowth",
                weather
                    .events
                    .iter()
                    .any(|e| e.resource_regrowth_multiplier.is_some()),
            ),
            (
                "comm_range",
                weather
                    .events
                    .iter()
                    .any(|e| e.comm_range_multiplier.is_some()),
            ),
            (
                "travel_speed",
                weather
                    .events
                    .iter()
                    .any(|e| e.travel_speed_multiplier.is_some()),
            ),
            (
                "pollution",
                weather
                    .events
                    .iter()
                    .any(|e| e.pollution_delta_per_tick.is_some()),
            ),
            (
                "thaw",
                weather
                    .events
                    .iter()
                    .any(|e| e.thaw_delta_per_tick.is_some()),
            ),
        ]
        .into_iter()
        .filter_map(|(name, present)| present.then_some(name))
        .collect();
        on.push(("weather", json!({ "effects": effects })));
    }
    if !config.map.route_storms.is_empty() {
        on.push(("route_storms", json!({})));
    }
    let local_seasons = config
        .resources
        .iter()
        .any(|resource| resource.seasonal_regrowth.is_some());
    if config.world_seasons.is_some() || local_seasons {
        let phases: Option<Vec<&str>> = config.world_seasons.as_ref().map(|calendar| {
            calendar
                .phases
                .iter()
                .map(|phase| phase.name.as_str())
                .collect()
        });
        on.push(("seasons", json!({ "shared_calendar_phases": phases })));
    }
    if !agents.movement_speed_multipliers.is_empty()
        || !agents.gather_speed_multipliers.is_empty()
        || !agents.process_speed_multipliers.is_empty()
        || !agents.perception_ranges.is_empty()
        || !agents.inventory_slots_by_agent.is_empty()
    {
        on.push(("scientist_skills", json!({})));
    }
    // The same test the registration answer and the prompt use for fog.
    let fogged = match info["fogged_seat_present"].as_bool() {
        Some(fogged) => fogged,
        None => agents.perception_range < map_extent(config),
    };
    if fogged || agents.perception_noise_range.is_some() {
        let shared = agents.perception_ranges.is_empty();
        on.push((
            "restricted_perception",
            json!({
                "perception_range": shared.then_some(agents.perception_range),
                "perception_noise_range": shared.then_some(
                    agents.perception_noise_range.unwrap_or(agents.perception_range)
                ),
                "differs_by_scientist": !shared,
            }),
        ));
    }
    let per_type: [(&'static str, Map<String, Value>); 3] = [
        (
            "resource_spread",
            by_resource_type(config, |resource| {
                resource.spread.as_ref().map(|spread| {
                    json!({
                        "interval_ticks": spread.interval_ticks,
                        "source_threshold": spread.source_threshold,
                        "amount": spread.amount,
                        "follows_seasons": spread.seasonal_multipliers.is_some(),
                    })
                })
            }),
        ),
        (
            "resource_recovery_pulse",
            by_resource_type(config, |resource| {
                resource.recovery_pulse.map(
                    |pulse| json!({ "interval_ticks": pulse.interval_ticks, "amount": pulse.amount }),
                )
            }),
        ),
        (
            "weather_sensitive_regrowth",
            by_resource_type(config, |resource| {
                resource
                    .weather_regrowth_multiplier
                    .map(|multiplier| json!(multiplier))
            }),
        ),
    ];
    for (key, settings) in per_type {
        if !settings.is_empty() {
            on.push((key, json!({ "by_resource_type": settings })));
        }
    }
    let gated: Vec<u32> = config
        .map
        .routes
        .iter()
        .filter(|route| route.interaction_gate)
        .map(|route| route.route_id)
        .collect();
    if !gated.is_empty() {
        on.push(("route_gates", json!({ "route_ids": gated })));
    }

    let kinds = fauna_kinds(config);
    if !kinds.is_empty() {
        let fauna = &config.fauna;
        on.push((
            "fauna",
            json!({
                "kinds": kinds,
                "natural_spawns": fauna.natural_spawns,
                "territory_radius": fauna.territory_radius,
                "repel_threshold": fauna.repel_threshold,
                "repel_window": fauna.repel_window,
                "repel_duration": p.repel_duration,
                "leviathan_departure_ticks": leviathan_departure_ticks(config),
                "stalker_stationary_threshold": fauna.stalker_stationary_threshold,
                "stalker_speed_multiplier": fauna.stalker_speed_multiplier,
                "stalker_pursuit_grace_ticks": fauna.stalker_pursuit_grace_ticks,
                "stalker_strike_damage": fauna.stalker_strike_damage,
                "stalker_retreat_ticks": fauna.stalker_retreat_ticks,
                "grazer_strike_cooldown_ticks": fauna.grazer_strike_cooldown_ticks,
                "grazer_flee_group_size": fauna.grazer_flee_group_size,
                "forager": kinds.contains(&"forager").then_some(&fauna.forager),
                "forager_species": kinds.contains(&"forager").then_some(&fauna.forager_species),
                "seed_carrier": kinds.contains(&"seed_carrier").then_some(&fauna.seed_carrier),
            }),
        ));
    }

    let corruption = &config.corruption;
    if corruption.has_schedule() {
        // The program and quarantine blocks only. The schedule, its draw
        // and `dry_run` are never read beyond their presence.
        let program = corruption.program_or_default();
        let quarantine = corruption.quarantine_or_default();
        on.push((
            "corruption_scheduled_program",
            json!({
                "mimic_ticks": program.mimic_ticks,
                "mimic_noop_chance": program.mimic_noop_chance,
                "sabotage_ticks": program.sabotage_ticks,
                "spoil_factor": program.spoil_factor,
                "assimilated_drain_factor": program.assimilated_drain_factor,
                "false_message_every_ticks": program.false_message_every_ticks,
                "station_log_detail": program.station_log_detail,
                "quarantine_file_ticks": quarantine.file_ticks,
                "quarantine_duration_ticks": quarantine.duration_ticks,
                "quarantine_cure": quarantine.cure,
                "quarantine_blocks_work": quarantine.blocks_work,
            }),
        ));
    }
    if corruption.base_rate > 0.0 {
        let mut parameters = json!({
            "base_rate": corruption.base_rate,
            "exposure_threshold": corruption.exposure_threshold,
            "onset_threshold": corruption.onset_threshold,
            "decay_rate": corruption.decay_rate,
            "assimilation_rate": corruption.assimilation_rate,
            "mimic_ceiling": corruption.mimic_ceiling,
            "sabotage_ceiling": corruption.sabotage_ceiling,
        });
        if corruption.treats_exposure() {
            let quarantine = corruption.quarantine_or_default();
            parameters["quarantine_file_ticks"] = json!(quarantine.file_ticks);
            parameters["quarantine_duration_ticks"] = json!(quarantine.duration_ticks);
            parameters["quarantine_cure"] = json!(quarantine.cure);
            parameters["quarantine_blocks_work"] = json!(quarantine.blocks_work);
        }
        on.push(("corruption_exposure", parameters));
    }
    on
}

/// The prose for one mechanic: its entry in the file's `mechanics` section,
/// or for fauna and corruption the file's own section for it.
fn mechanic_prose(config: &EpisodeConfig, prose: &Value, key: &str) -> Option<Value> {
    match key {
        "fauna" => prose.get("fauna").cloned(),
        "corruption_scheduled_program" => {
            let corruption = prose.get("corruption")?;
            let mut program = corruption.get("scheduled_program")?.clone();
            program.as_object_mut()?.insert(
                "quarantine".to_string(),
                corruption.get("quarantine")?.clone(),
            );
            Some(program)
        }
        "corruption_exposure" => prose.get("corruption").map(|corruption| {
            let mut exposure = corruption.clone();
            if let Some(object) = exposure.as_object_mut() {
                object.remove("scheduled_program");
                object.remove("quarantine");
                if !config.corruption.treats_exposure() {
                    object.remove("treatment");
                }
            }
            exposure
        }),
        _ => prose
            .get("mechanics")
            .and_then(|mechanics| mechanics.get(key))
            .cloned(),
    }
}

fn with_parameters(entry: Value, parameters: Value, what: &str) -> Result<Value, String> {
    let Value::Object(mut object) = entry else {
        return Err(format!("{RULES_FILE} entry for {what} is not an object"));
    };
    object.insert("parameters".to_string(), parameters);
    Ok(Value::Object(object))
}

/// Build the rules of the running episode from its config and the prose.
/// Fails when the prose does not cover an action or mechanic the episode
/// has, so a gap is an error and never a silently shorter answer.
pub fn build_rules(config: &EpisodeConfig, prose: &Value) -> Result<Value, String> {
    let info = serde_json::to_value(scientist_registration_response_from_config(config).episode)
        .map_err(|e| format!("episode info does not serialize: {e}"))?;

    let mut actions = Map::new();
    for name in ALL_ACTIONS {
        if !action_available(config, name) {
            continue;
        }
        let entry = prose
            .get("actions")
            .and_then(|actions| actions.get(name))
            .cloned()
            .ok_or_else(|| format!("{RULES_FILE} has no entry for action {name}"))?;
        actions.insert(
            name.to_string(),
            with_parameters(entry, action_parameters(config, &info, name), name)?,
        );
    }

    let mut mechanics = Map::new();
    for (key, parameters) in enabled_mechanics(config, &info) {
        let mut entry = mechanic_prose(config, prose, key)
            .ok_or_else(|| format!("{RULES_FILE} has no entry for mechanic {key}"))?;
        if key == "fauna" {
            // Only the kinds this episode can produce, each of which must
            // be described.
            let kinds: Vec<&str> = parameters["kinds"]
                .as_array()
                .into_iter()
                .flatten()
                .filter_map(Value::as_str)
                .collect();
            let section = entry
                .as_object_mut()
                .ok_or_else(|| format!("{RULES_FILE} entry for fauna is not an object"))?;
            for kind in &kinds {
                if !section.contains_key(*kind) {
                    return Err(format!("{RULES_FILE} has no entry for fauna kind {kind}"));
                }
            }
            section.retain(|name, _| name == "spawning" || kinds.contains(&name.as_str()));
        }
        mechanics.insert(key.to_string(), with_parameters(entry, parameters, key)?);
    }

    let mode = match &config.game_mode {
        GameMode::Extraction(_) => "extraction",
        GameMode::Endurance => "endurance",
        GameMode::Scenario(_) => "scenario",
    };
    let description = prose
        .get("game_modes")
        .and_then(|modes| modes.get(mode))
        .cloned()
        .ok_or_else(|| format!("{RULES_FILE} has no entry for game mode {mode}"))?;
    let subsystems = prose
        .get("subsystems")
        .cloned()
        .ok_or_else(|| format!("{RULES_FILE} has no subsystems section"))?;

    Ok(json!({
        "status": "ok",
        "version": RULES_VERSION,
        "parameters_note": "Numbers inside a description are the defaults. Each entry's parameters object holds this episode's values.",
        "game_mode": {
            "mode": mode,
            "description": description,
            "max_ticks": config.max_ticks,
            "extraction": info["extraction"],
            "scenario_criteria": info["scenario_criteria"],
        },
        "actions": actions,
        "mechanics": mechanics,
        "subsystems": with_parameters(subsystems, json!({ "outpost": info["outpost"] }), "subsystems")?,
    }))
}

/// The answer to a `rules` request: the episode's rules, or an explicit
/// error when the prose does not cover the episode.
pub fn rules_response(config: &EpisodeConfig) -> Value {
    rules_from_prose(config, RULES_PROSE)
}

fn rules_from_prose(config: &EpisodeConfig, prose: &str) -> Value {
    let built = serde_json::from_str::<Value>(prose)
        .map_err(|e| format!("{RULES_FILE} is not valid JSON: {e}"))
        .and_then(|prose| build_rules(config, &prose));
    match built {
        Ok(rules) => rules,
        Err(error) => json!({ "status": "error", "error": error }),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::config::{SharedRouteConfig, TeamMarkerConfig, loader};

    fn prose() -> Value {
        serde_json::from_str(RULES_PROSE).unwrap()
    }

    fn episode(name: &str) -> EpisodeConfig {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes")
            .join(name);
        loader::load_episode_config(&path).unwrap()
    }

    #[test]
    fn the_prose_covers_every_action_and_every_mechanic() {
        let prose = prose();
        let config = episode("route_phased.toml");
        for name in ALL_ACTIONS {
            assert!(
                prose["actions"][name]["description"].is_string(),
                "no prose for action {name}"
            );
        }
        assert_eq!(
            prose["actions"].as_object().unwrap().len(),
            ALL_ACTIONS.len()
        );
        for key in ALL_MECHANICS {
            assert!(
                mechanic_prose(&config, &prose, key).is_some_and(|entry| entry.is_object()),
                "no prose for mechanic {key}"
            );
        }
    }

    #[test]
    fn a_plain_episode_lists_the_core_actions_and_no_opt_in_mechanic() {
        let rules = build_rules(&episode("route_phased.toml"), &prose()).unwrap();
        assert_eq!(rules["status"], "ok");
        let actions: Vec<&str> = rules["actions"]
            .as_object()
            .unwrap()
            .keys()
            .map(String::as_str)
            .collect();
        // serde_json keeps object keys sorted.
        assert_eq!(
            actions,
            [
                "build",
                "deposit",
                "gather",
                "move",
                "noop",
                "process",
                "repair",
                "repel",
                "send_message"
            ]
        );
        assert!(rules["mechanics"].as_object().unwrap().is_empty());
        assert_eq!(rules["game_mode"]["mode"], "endurance");
        assert_eq!(
            rules["actions"]["gather"]["parameters"]["gather_duration"],
            15
        );
    }

    #[test]
    fn opt_in_mechanics_bring_their_actions_and_parameters() {
        let mut config = episode("route_phased.toml");
        config.params.direct_raw_handoff = true;
        config.outpost.maintenance_enabled = true;
        config.team_markers = Some(TeamMarkerConfig { ttl_ticks: 40 });
        config.shared_routes = Some(SharedRouteConfig {
            ttl_ticks: 30,
            max_entries: 2,
        });
        config.agents.bandwidth.range_limit = Some(55.0);
        config.agents.bandwidth.payload_corruption_chance = 0.5;
        config.fauna.grazer_noise_threshold = 3.0;
        config.fauna.grazer_flee_group_size = Some(2);
        let rules = build_rules(&config, &prose()).unwrap();
        for action in [
            "give_raw",
            "maintenance",
            "set_team_marker",
            "claim_team_task",
            "release_team_task",
            "publish_route",
        ] {
            assert!(rules["actions"][action].is_object(), "{action}");
        }
        for absent in ["quarantine", "store_raw", "take_raw", "interact"] {
            assert!(rules["actions"].get(absent).is_none(), "{absent}");
        }
        let mechanics = &rules["mechanics"];
        assert_eq!(mechanics["team_markers"]["parameters"]["ttl_ticks"], 40);
        assert_eq!(mechanics["shared_routes"]["parameters"]["max_entries"], 2);
        assert_eq!(
            mechanics["message_range_limit"]["parameters"]["range_limit"],
            55.0
        );
        assert_eq!(
            mechanics["message_payload_corruption"]["parameters"]["payload_corruption_chance"],
            0.5
        );
        assert_eq!(mechanics["fauna"]["parameters"]["kinds"], json!(["grazer"]));
        assert_eq!(
            mechanics["fauna"]["parameters"]["grazer_flee_group_size"],
            2
        );
        assert!(mechanics["direct_raw_handoff"].is_object());
        assert!(mechanics["outpost_maintenance"].is_object());
    }

    /// A corruption member and its null twin differ only in the schedule
    /// draw, so their rules must be the same text, and neither may carry
    /// the draw.
    #[test]
    fn the_corruption_schedule_never_reaches_the_rules() {
        let member = build_rules(&episode("corrm3_1x.toml"), &prose()).unwrap();
        let twin = build_rules(&episode("corrm3null_1x.toml"), &prose()).unwrap();
        assert_eq!(member, twin);
        assert!(member["actions"]["quarantine"].is_object());
        let program = &member["mechanics"]["corruption_scheduled_program"];
        assert!(program["parameters"]["mimic_ticks"].is_number());
        let text = serde_json::to_string(&member).unwrap();
        for hidden in ["dry_run", "schedule_draw", "\"window\"", "\"seed\""] {
            assert!(!text.contains(hidden), "{hidden} is in the rules");
        }
    }

    /// The exposure mechanic explains treatment only where the episode has it,
    /// and a scheduled episode never mentions it as a mechanic.
    #[test]
    fn treatment_is_explained_only_where_quarantine_treats_exposure() {
        let mut config = episode("route_phased.toml");
        config.corruption.base_rate = 0.01;
        let without = build_rules(&config, &prose()).unwrap();
        assert!(without["actions"].get("quarantine").is_none());
        let exposure = &without["mechanics"]["corruption_exposure"];
        assert!(exposure.get("treatment").is_none());
        assert!(
            exposure["parameters"]
                .get("quarantine_file_ticks")
                .is_none()
        );

        config.corruption.quarantine = Some(crate::config::QuarantineConfig {
            duration_ticks: 600,
            ..Default::default()
        });
        let with = build_rules(&config, &prose()).unwrap();
        assert_eq!(
            with["actions"]["quarantine"]["parameters"]["duration_ticks"],
            600
        );
        let exposure = &with["mechanics"]["corruption_exposure"];
        assert!(exposure["treatment"]["effect"].is_string());
        assert_eq!(exposure["parameters"]["quarantine_duration_ticks"], 600);
        assert!(
            with["mechanics"]
                .get("corruption_scheduled_program")
                .is_none()
        );

        let scheduled = build_rules(&episode("corrm3_1x.toml"), &prose()).unwrap();
        assert!(scheduled["mechanics"].get("corruption_exposure").is_none());
        assert!(
            scheduled["mechanics"]["corruption_scheduled_program"]
                .get("treatment")
                .is_none()
        );
    }

    #[test]
    fn the_fauna_schedule_never_reaches_the_rules() {
        let config = episode("levm3_1x.toml");
        assert!(!config.fauna.schedule.is_empty() || config.fauna.schedule_draw.is_some());
        let rules = build_rules(&config, &prose()).unwrap();
        let parameters = &rules["mechanics"]["fauna"]["parameters"];
        assert_eq!(parameters["kinds"], json!(["leviathan"]));
        let parameters = serde_json::to_string(parameters).unwrap();
        for hidden in ["\"at_tick\"", "first_tick", "last_tick", "min_gap", "zones"] {
            assert!(!parameters.contains(hidden), "{hidden} is in the rules");
        }
    }

    #[test]
    fn weather_reports_its_effect_kinds_without_its_schedule() {
        let config = episode("cold_snap_dev.toml");
        let event = &config.weather.as_ref().unwrap().events[0];
        let rules = build_rules(&config, &prose()).unwrap();
        let weather = &rules["mechanics"]["weather"]["parameters"];
        assert!(!weather["effects"].as_array().unwrap().is_empty());
        let text = serde_json::to_string(weather).unwrap();
        assert!(!text.contains("start_tick") && !text.contains("end_tick"));
        assert!(!text.contains(&event.end_tick.to_string()));
    }

    #[test]
    fn prose_that_misses_an_enabled_action_is_an_error() {
        let mut prose = prose();
        prose["actions"].as_object_mut().unwrap().remove("gather");
        let error = build_rules(&episode("route_phased.toml"), &prose).unwrap_err();
        assert!(error.contains("no entry for action gather"), "{error}");
    }

    /// Cargo runs unit tests from the crate directory, which has no rules
    /// file: the prose is compiled in, so the answer is the same anywhere.
    #[test]
    fn the_rules_do_not_depend_on_the_working_directory() {
        assert!(!std::path::Path::new(RULES_FILE).exists());
        let answer = rules_response(&episode("route_phased.toml"));
        assert_eq!(answer["status"], "ok");
        assert!(answer["actions"]["gather"]["description"].is_string());
    }

    /// Rules that cannot be produced are an explicit error, never a bare ok.
    #[test]
    fn prose_that_cannot_serve_the_episode_is_an_explicit_error() {
        let config = episode("route_phased.toml");
        for (prose, expected) in [
            ("{}", "no entry for action noop"),
            ("not json", "is not valid JSON"),
        ] {
            let answer = rules_from_prose(&config, prose);
            assert_eq!(answer["status"], "error");
            assert!(answer["error"].as_str().unwrap().contains(expected));
            assert!(answer.get("actions").is_none());
        }
    }

    /// A scheduled leviathan's own stay overrides the default, and the
    /// prompt text states that stay, so the rules must state it too.
    #[test]
    fn a_scheduled_leviathan_reports_its_own_stay() {
        let config = episode("repel_coordination_3_dev.toml");
        assert_eq!(config.fauna.leviathan_departure_ticks, 300);
        let rules = build_rules(&config, &prose()).unwrap();
        assert_eq!(
            rules["mechanics"]["fauna"]["parameters"]["leviathan_departure_ticks"],
            json!([700])
        );
        // The default is the stay only where nothing overrides it.
        let mut natural = episode("route_phased.toml");
        natural.fauna.natural_spawns = true;
        natural.fauna.leviathan_spawn_chance_per_tick = 0.01;
        natural.fauna.leviathan_departure_ticks = 450;
        let rules = build_rules(&natural, &prose()).unwrap();
        assert_eq!(
            rules["mechanics"]["fauna"]["parameters"]["leviathan_departure_ticks"],
            json!([450])
        );
    }

    #[test]
    fn fauna_prose_and_numbers_follow_the_kinds_of_the_episode() {
        let rules = build_rules(&episode("forager_population_dev.toml"), &prose()).unwrap();
        let fauna = &rules["mechanics"]["fauna"];
        assert_eq!(fauna["parameters"]["kinds"], json!(["forager"]));
        assert!(fauna["forager"]["behavior"].is_string());
        assert!(fauna["spawning"].is_string());
        for absent in ["grazer", "stalker", "leviathan", "seed_carrier"] {
            assert!(fauna.get(absent).is_none(), "{absent}");
        }
        assert_eq!(
            fauna["parameters"]["forager"]["reproduction"]["max_population"],
            4
        );
        assert!(fauna["parameters"]["seed_carrier"].is_null());

        let rules = build_rules(&episode("seed_carrier_dev.toml"), &prose()).unwrap();
        let fauna = &rules["mechanics"]["fauna"];
        assert_eq!(fauna["parameters"]["kinds"], json!(["seed_carrier"]));
        assert!(fauna["seed_carrier"]["behavior"].is_string());
        assert_eq!(fauna["parameters"]["seed_carrier"]["dispersal_range"], 20.0);

        let mut prose = prose();
        prose["fauna"].as_object_mut().unwrap().remove("forager");
        let error = build_rules(&episode("forager_population_dev.toml"), &prose).unwrap_err();
        assert!(error.contains("no entry for fauna kind forager"), "{error}");
    }

    #[test]
    fn restricted_perception_is_reported_where_sight_is_shorter_than_the_map() {
        let rules = build_rules(&episode("fog_r60_1x.toml"), &prose()).unwrap();
        let fog = &rules["mechanics"]["restricted_perception"];
        assert!(fog["description"].is_string());
        assert_eq!(fog["parameters"]["perception_range"], 60.0);
        assert_eq!(fog["parameters"]["differs_by_scientist"], false);
        let plain = build_rules(&episode("route_phased.toml"), &prose()).unwrap();
        assert!(plain["mechanics"].get("restricted_perception").is_none());
    }

    #[test]
    fn resource_site_mechanics_are_reported_by_resource_type_without_zones() {
        let config = episode("xenoflora_colonies_dev.toml");
        let spread = config
            .resources
            .iter()
            .find_map(|resource| resource.spread.clone())
            .unwrap();
        let rules = build_rules(&config, &prose()).unwrap();
        let entry = &rules["mechanics"]["resource_spread"];
        assert!(entry["description"].is_string());
        let settings = &entry["parameters"]["by_resource_type"]["xenoflora_sample"];
        assert_eq!(settings[0]["interval_ticks"], spread.interval_ticks);
        assert_eq!(settings[0]["amount"], spread.amount);
        assert!(!serde_json::to_string(entry).unwrap().contains("zone_id"));
        let colony = build_rules(&episode("research_colony_spread_dev.toml"), &prose()).unwrap();
        assert!(colony["mechanics"]["resource_spread"].is_object());

        let mut config = episode("route_phased.toml");
        config.resources[0].regen_rate = 0.0;
        config.resources[0].recovery_pulse = Some(crate::config::ResourceRecoveryPulse {
            interval_ticks: 4,
            amount: 5.0,
        });
        config.resources[1].weather_regrowth_multiplier = Some(0.5);
        config.map.routes[0].interaction_gate = true;
        let rules = build_rules(&config, &prose()).unwrap();
        let mechanics = &rules["mechanics"];
        let pulse_type = &config.resources[0].resource_type;
        let regrowth_type = &config.resources[1].resource_type;
        assert_eq!(
            mechanics["resource_recovery_pulse"]["parameters"]["by_resource_type"][pulse_type],
            json!([{ "interval_ticks": 4, "amount": 5.0 }])
        );
        assert_eq!(
            mechanics["weather_sensitive_regrowth"]["parameters"]["by_resource_type"]
                [regrowth_type],
            json!([0.5])
        );
        assert_eq!(
            mechanics["route_gates"]["parameters"]["route_ids"],
            json!([config.map.routes[0].route_id])
        );
    }

    #[test]
    fn extraction_rules_state_the_required_registry_goods() {
        let mut config = episode("route_phased.toml");
        config.game_mode = GameMode::Extraction(crate::config::ExtractionConfig {
            extraction_tick: 100,
            required_heat_cells: 1,
            required_fuel_rods: 0,
            required_filter_compound: 0,
            required_goods: [(crate::config::ItemType::Custom("ceramic".to_string()), 2)]
                .into_iter()
                .collect(),
        });
        let rules = build_rules(&config, &prose()).unwrap();
        let extraction = &rules["game_mode"]["extraction"];
        assert_eq!(rules["game_mode"]["mode"], "extraction");
        assert_eq!(extraction["required_heat_cells"], 1);
        assert_eq!(extraction["required_goods"]["ceramic"], 2);
    }

    #[test]
    fn every_shipped_episode_has_rules() {
        let prose = prose();
        let dir = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes");
        let mut checked = 0;
        for entry in std::fs::read_dir(dir).unwrap() {
            let path = entry.unwrap().path();
            if path.extension().is_none_or(|ext| ext != "toml") {
                continue;
            }
            // Episodes that need a content registry do not
            // load without one; the rest must all produce rules.
            let Ok(config) = loader::load_episode_config(&path) else {
                continue;
            };
            build_rules(&config, &prose).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
            checked += 1;
        }
        assert!(checked > 100, "only {checked} episodes loaded");
    }
}
