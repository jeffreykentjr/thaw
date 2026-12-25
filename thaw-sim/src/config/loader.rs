use std::path::Path;

use crate::config::{EpisodeConfig, InteractionEffect, RawEpisodeConfig};

pub fn load_episode_config(path: &Path) -> Result<EpisodeConfig, String> {
    let content = std::fs::read_to_string(path)
        .map_err(|e| format!("failed to read config file {}: {}", path.display(), e))?;

    let raw: RawEpisodeConfig = toml::from_str(&content)
        .map_err(|e| format!("failed to parse config file {}: {}", path.display(), e))?;

    resolve_episode_config(raw)
}

pub(crate) fn resolve_episode_config(raw: RawEpisodeConfig) -> Result<EpisodeConfig, String> {
    let config = raw.resolve()?;

    validate_config(&config)?;

    Ok(config)
}

fn validate_config(config: &EpisodeConfig) -> Result<(), String> {
    validate_interactions(config)?;
    if config
        .agents
        .bandwidth
        .ping_cost
        .is_some_and(|cost| cost > 20)
    {
        return Err("agents.bandwidth.ping_cost must be at most 20".to_string());
    }
    if let Some(channels) = &config.agents.bandwidth.channels {
        const KINDS: [&str; 14] = [
            "ResourceSighting",
            "ThreatAlert",
            "PositionReport",
            "RoleDeclaration",
            "CoordinationRequest",
            "CoordinationAck",
            "InventoryReport",
            "Warning",
            "Intent",
            "Note",
            "FaunaAlert",
            "Rally",
            "Suspect",
            "Ping",
        ];
        if let Some(bad) = channels.iter().find(|k| !KINDS.contains(&k.as_str())) {
            return Err(format!(
                "agents.bandwidth.channels: unknown payload kind {bad:?}; kinds are {}",
                KINDS.join(", ")
            ));
        }
    }
    if config.agents.bandwidth.delivery_delay_ticks > 120 {
        return Err("agents.bandwidth.delivery_delay_ticks must be at most 120".to_string());
    }
    if !config.agents.bandwidth.drop_chance.is_finite()
        || !(0.0..=1.0).contains(&config.agents.bandwidth.drop_chance)
    {
        return Err("agents.bandwidth.drop_chance must be between 0 and 1".to_string());
    }
    if config
        .agents
        .bandwidth
        .range_limit
        .is_some_and(|limit| !limit.is_finite() || limit <= 0.0)
    {
        return Err("agents.bandwidth.range_limit must be finite and positive".to_string());
    }
    if !config
        .agents
        .bandwidth
        .payload_corruption_chance
        .is_finite()
        || !(0.0..=1.0).contains(&config.agents.bandwidth.payload_corruption_chance)
    {
        return Err(
            "agents.bandwidth.payload_corruption_chance must be between 0 and 1".to_string(),
        );
    }
    if !config.tick_rate.is_finite() || config.tick_rate <= 0.0 {
        return Err(format!(
            "tick_rate must be > 0 (got {}); NaN and non-positive values are invalid",
            config.tick_rate,
        ));
    }

    if let Some(markers) = &config.team_markers
        && markers.ttl_ticks == 0
    {
        return Err("team_markers.ttl_ticks must be positive".to_string());
    }
    if let Some(routes) = &config.shared_routes {
        if routes.ttl_ticks == 0 {
            return Err("shared_routes.ttl_ticks must be positive".to_string());
        }
        if !(1..=32).contains(&routes.max_entries) {
            return Err("shared_routes.max_entries must be between 1 and 32".to_string());
        }
    }

    if config.params.carried_raw_decay_ticks == Some(0) {
        return Err("params.carried_raw_decay_ticks must be positive".to_string());
    }
    if let Some(amount) = config.params.extraction_pollution_per_gather
        && (!amount.is_finite() || amount <= 0.0 || amount > 1.0)
    {
        return Err("params.extraction_pollution_per_gather must be in (0, 1]".to_string());
    }
    if let Some(amount) = config.params.processing_pollution_per_unit {
        if !amount.is_finite() || amount <= 0.0 || amount > 1.0 {
            return Err("params.processing_pollution_per_unit must be in (0, 1]".to_string());
        }
        if config.params.extraction_pollution_per_gather.is_none() {
            return Err(
                "params.processing_pollution_per_unit requires extraction_pollution_per_gather"
                    .to_string(),
            );
        }
    }
    if let Some(penalty) = config.params.xenoflora_pollution_regen_penalty {
        if !penalty.is_finite() || penalty <= 0.0 || penalty > 1.0 {
            return Err("params.xenoflora_pollution_regen_penalty must be in (0, 1]".to_string());
        }
        if config.params.extraction_pollution_per_gather.is_none() {
            return Err(
                "params.xenoflora_pollution_regen_penalty requires extraction_pollution_per_gather"
                    .to_string(),
            );
        }
    }
    if let Some(loss) = config.params.xenoflora_pollution_loss_per_tick {
        if !loss.is_finite() || loss <= 0.0 || loss > 1.0 {
            return Err("params.xenoflora_pollution_loss_per_tick must be in (0, 1]".to_string());
        }
        if config.params.extraction_pollution_per_gather.is_none() {
            return Err(
                "params.xenoflora_pollution_loss_per_tick requires extraction_pollution_per_gather"
                    .to_string(),
            );
        }
    }
    if let Some(decay) = config.params.extraction_pollution_decay_per_tick {
        if !decay.is_finite() || decay <= 0.0 || decay > 1.0 {
            return Err("params.extraction_pollution_decay_per_tick must be in (0, 1]".to_string());
        }
        if config.params.extraction_pollution_per_gather.is_none() {
            return Err(
                "params.extraction_pollution_decay_per_tick requires extraction_pollution_per_gather"
                    .to_string(),
            );
        }
    }
    if let Some(spread) = config.params.extraction_pollution_spread_per_tick {
        if !spread.is_finite() || spread <= 0.0 || spread > 1.0 {
            return Err(
                "params.extraction_pollution_spread_per_tick must be in (0, 1]".to_string(),
            );
        }
        if config.params.extraction_pollution_per_gather.is_none() {
            return Err(
                "params.extraction_pollution_spread_per_tick requires extraction_pollution_per_gather"
                    .to_string(),
            );
        }
    }
    if let Some(loss) = config.params.pollution_signal_loss {
        if !loss.is_finite() || loss <= 0.0 || loss > 1.0 {
            return Err("params.pollution_signal_loss must be in (0, 1]".to_string());
        }
        if config.params.extraction_pollution_per_gather.is_none() {
            return Err(
                "params.pollution_signal_loss requires extraction_pollution_per_gather".to_string(),
            );
        }
    }
    if config.outpost.raw_cache_slots > 16 {
        return Err("outpost.raw_cache_slots must be at most 16".to_string());
    }
    if config.outpost.raw_cache_unit_capacity == Some(0) {
        return Err("outpost.raw_cache_unit_capacity must be positive".to_string());
    }
    if config.outpost.raw_cache_unit_capacity.is_some() && config.outpost.raw_cache_slots == 0 {
        return Err("outpost.raw_cache_unit_capacity requires raw_cache_slots".to_string());
    }
    if config.outpost.raw_cache_spoilage_ticks == Some(0) {
        return Err("outpost.raw_cache_spoilage_ticks must be positive".to_string());
    }
    if config.outpost.raw_cache_spoilage_ticks.is_some() && config.outpost.raw_cache_slots == 0 {
        return Err("outpost.raw_cache_spoilage_ticks requires raw_cache_slots".to_string());
    }
    if !config.outpost.raw_cache_spoilage_by_item.is_empty() && config.outpost.raw_cache_slots == 0
    {
        return Err("outpost.raw_cache_spoilage_by_item requires raw_cache_slots".to_string());
    }
    for (item, interval) in &config.outpost.raw_cache_spoilage_by_item {
        if !item.is_raw() {
            return Err(format!(
                "outpost.raw_cache_spoilage_by_item only supports raw items, got {item:?}"
            ));
        }
        if *interval == 0 {
            return Err(format!(
                "outpost.raw_cache_spoilage_by_item.{item:?} must be positive"
            ));
        }
    }

    if let Some(calendar) = &config.world_seasons {
        if !(2..=8).contains(&calendar.phases.len()) {
            return Err("world_seasons.phases must contain 2 to 8 seasons".to_string());
        }
        let mut names = std::collections::HashSet::new();
        let mut cycle_ticks = 0u64;
        for (index, phase) in calendar.phases.iter().enumerate() {
            if phase.name.trim().is_empty() || !names.insert(phase.name.as_str()) {
                return Err(format!(
                    "world_seasons.phases[{index}].name must be non-empty and unique"
                ));
            }
            if phase.duration_ticks == 0 {
                return Err(format!(
                    "world_seasons.phases[{index}].duration_ticks must be positive"
                ));
            }
            cycle_ticks = cycle_ticks
                .checked_add(phase.duration_ticks)
                .ok_or_else(|| "world_seasons total cycle length is too large".to_string())?;
        }
        if cycle_ticks == 0 {
            return Err("world_seasons total cycle length must be positive".to_string());
        }
    }

    let mut resource_site_counts = std::collections::HashMap::new();
    for resource in &config.resources {
        *resource_site_counts
            .entry((resource.zone_id, resource.resource_type.as_str()))
            .or_insert(0usize) += 1;
    }
    for (index, resource) in config.resources.iter().enumerate() {
        if (resource.initial_quantity.is_some() || resource.spread.is_some())
            && (!resource.quantity_max.is_finite() || resource.quantity_max <= 0.0)
        {
            return Err(format!(
                "resources[{index}].quantity_max must be finite and positive when initial_quantity or spread is configured"
            ));
        }
        if let Some(initial) = resource.initial_quantity
            && (!initial.is_finite() || initial < 0.0 || initial > resource.quantity_max)
        {
            return Err(format!(
                "resources[{index}].initial_quantity must be finite and between 0 and quantity_max"
            ));
        }
        if let Some(spread) = &resource.spread {
            if resource_site_counts[&(resource.zone_id, resource.resource_type.as_str())] > 1 {
                return Err(format!(
                    "resources[{index}].spread requires the resource type to have only one site in zone {}",
                    resource.zone_id
                ));
            }
            if spread.interval_ticks == 0 {
                return Err(format!(
                    "resources[{index}].spread.interval_ticks must be positive"
                ));
            }
            if !spread.source_threshold.is_finite()
                || spread.source_threshold < 0.0
                || spread.source_threshold > resource.quantity_max
            {
                return Err(format!(
                    "resources[{index}].spread.source_threshold must be finite and between 0 and quantity_max"
                ));
            }
            if !spread.amount.is_finite() || spread.amount <= 0.0 {
                return Err(format!(
                    "resources[{index}].spread.amount must be finite and positive"
                ));
            }
            if let Some(multipliers) = &spread.seasonal_multipliers {
                let Some(calendar) = &config.world_seasons else {
                    return Err(format!(
                        "resources[{index}].spread.seasonal_multipliers requires world_seasons"
                    ));
                };
                if !(2..=8).contains(&multipliers.len())
                    || multipliers.len() != calendar.phases.len()
                {
                    return Err(format!(
                        "resources[{index}].spread.seasonal_multipliers must match the 2 to 8 world_seasons phases"
                    ));
                }
                if multipliers.iter().any(|value| {
                    !value.is_finite()
                        || !(0.0..=4.0).contains(value)
                        || !(spread.amount * value).is_finite()
                }) || multipliers.iter().all(|value| *value == 0.0)
                {
                    return Err(format!(
                        "resources[{index}].spread.seasonal_multipliers must be between 0 and 4 with some spread"
                    ));
                }
            }
        }
        if let Some(multiplier) = resource.weather_regrowth_multiplier
            && (!multiplier.is_finite() || !(0.0..=4.0).contains(&multiplier))
        {
            return Err(format!(
                "resources[{index}].weather_regrowth_multiplier must be between 0 and 4"
            ));
        }
        if resource.weather_regrowth_multiplier.is_some()
            && (!resource.regen_rate.is_finite() || resource.regen_rate <= 0.0)
        {
            return Err(format!(
                "resources[{index}].weather_regrowth_multiplier requires positive continuous regen_rate"
            ));
        }
        if let Some(season) = &resource.seasonal_regrowth {
            match (season.calendar.as_deref(), season.period_ticks) {
                (None, Some(period_ticks)) if period_ticks > 0 => {}
                (Some("world"), None) if config.world_seasons.is_some() => {}
                (Some("world"), None) => {
                    return Err(format!(
                        "resources[{index}].seasonal_regrowth uses the world calendar, but world_seasons is not configured"
                    ));
                }
                (None, Some(_)) => {
                    return Err(format!(
                        "resources[{index}].seasonal_regrowth.period_ticks must be positive"
                    ));
                }
                _ => {
                    return Err(format!(
                        "resources[{index}].seasonal_regrowth must set either a positive period_ticks or calendar = \"world\""
                    ));
                }
            }
            if season.calendar.as_deref() == Some("world")
                && config
                    .world_seasons
                    .as_ref()
                    .is_some_and(|calendar| calendar.phases.len() != season.multipliers.len())
            {
                return Err(format!(
                    "resources[{index}].seasonal_regrowth.multipliers must match the world_seasons phase count"
                ));
            }
            if !resource.regen_rate.is_finite() || resource.regen_rate <= 0.0 {
                return Err(format!(
                    "resources[{index}].seasonal_regrowth requires finite positive regen_rate"
                ));
            }
            if !(2..=8).contains(&season.multipliers.len()) {
                return Err(format!(
                    "resources[{index}].seasonal_regrowth.multipliers must contain 2 to 8 seasons"
                ));
            }
            if season.multipliers.iter().any(|value| {
                !value.is_finite() || *value < 0.0 || !(resource.regen_rate * value).is_finite()
            }) || season.multipliers.iter().all(|value| *value == 0.0)
            {
                return Err(format!(
                    "resources[{index}].seasonal_regrowth.multipliers must be finite nonnegative values with some growth"
                ));
            }
            if resource.recovery_pulse.is_some() {
                return Err(format!(
                    "resources[{index}].seasonal_regrowth cannot be combined with recovery_pulse"
                ));
            }
        }
        if let Some(pulse) = resource.recovery_pulse {
            if pulse.interval_ticks == 0 {
                return Err(format!(
                    "resources[{index}].recovery_pulse.interval_ticks must be positive"
                ));
            }
            if !pulse.amount.is_finite() || pulse.amount <= 0.0 {
                return Err(format!(
                    "resources[{index}].recovery_pulse.amount must be finite and positive"
                ));
            }
            if resource.regen_rate != 0.0 {
                return Err(format!(
                    "resources[{index}].recovery_pulse requires regen_rate = 0"
                ));
            }
        }
    }

    if config.agents.count == 0 {
        return Err("agent count must be > 0".to_string());
    }

    let speeds = &config.agents.movement_speed_multipliers;
    if !speeds.is_empty() && speeds.len() != config.agents.count as usize {
        return Err(
            "agents.movement_speed_multipliers must have one entry per scientist".to_string(),
        );
    }
    if speeds
        .iter()
        .any(|speed| !speed.is_finite() || !(0.25..=4.0).contains(speed))
    {
        return Err(
            "agents.movement_speed_multipliers entries must be finite and between 0.25 and 4.0"
                .to_string(),
        );
    }

    let gather_speeds = &config.agents.gather_speed_multipliers;
    if !gather_speeds.is_empty() && gather_speeds.len() != config.agents.count as usize {
        return Err(
            "agents.gather_speed_multipliers must have one entry per scientist".to_string(),
        );
    }

    let process_speeds = &config.agents.process_speed_multipliers;
    if !process_speeds.is_empty() && process_speeds.len() != config.agents.count as usize {
        return Err(
            "agents.process_speed_multipliers must have one entry per scientist".to_string(),
        );
    }
    if process_speeds
        .iter()
        .any(|speed| !speed.is_finite() || !(0.25..=4.0).contains(speed))
    {
        return Err(
            "agents.process_speed_multipliers entries must be finite and between 0.25 and 4.0"
                .to_string(),
        );
    }
    if gather_speeds
        .iter()
        .any(|speed| !speed.is_finite() || !(0.25..=4.0).contains(speed))
    {
        return Err(
            "agents.gather_speed_multipliers entries must be finite and between 0.25 and 4.0"
                .to_string(),
        );
    }

    let capacities = &config.agents.inventory_slots_by_agent;
    if !capacities.is_empty() && capacities.len() != config.agents.count as usize {
        return Err(
            "agents.inventory_slots_by_agent must have one entry per scientist".to_string(),
        );
    }
    if capacities.iter().any(|slots| !(1..=16).contains(slots)) {
        return Err("agents.inventory_slots_by_agent entries must be between 1 and 16".to_string());
    }

    let ranges = &config.agents.perception_ranges;
    if !ranges.is_empty() && ranges.len() != config.agents.count as usize {
        return Err("agents.perception_ranges must have one entry per scientist".to_string());
    }
    if ranges
        .iter()
        .any(|range| !range.is_finite() || !(1.0..=10000.0).contains(range))
    {
        return Err(
            "agents.perception_ranges entries must be finite and between 1 and 10000".to_string(),
        );
    }

    if config.map.zones.is_empty() {
        return Err("map must have at least one zone".to_string());
    }

    // Verify spawn zone exists
    let zone_ids: Vec<u32> = config.map.zones.iter().map(|z| z.zone_id).collect();
    if !zone_ids.contains(&config.agents.spawn_zone) {
        return Err(format!(
            "agent spawn_zone {} not found in map zones",
            config.agents.spawn_zone
        ));
    }

    // Verify outpost zone exists
    if !zone_ids.contains(&config.outpost.zone_id) {
        return Err(format!(
            "outpost zone {} not found in map zones",
            config.outpost.zone_id
        ));
    }

    // Verify route endpoints reference valid zones
    for route in &config.map.routes {
        if !zone_ids.contains(&route.zone_a) {
            return Err(format!(
                "route {} references unknown zone_a {}",
                route.route_id, route.zone_a
            ));
        }
        if !zone_ids.contains(&route.zone_b) {
            return Err(format!(
                "route {} references unknown zone_b {}",
                route.route_id, route.zone_b
            ));
        }
        if route.zone_a == route.zone_b {
            return Err(format!(
                "route {} connects zone {} to itself",
                route.route_id, route.zone_a
            ));
        }
    }

    let route_ids: std::collections::BTreeSet<u32> = config
        .map
        .routes
        .iter()
        .map(|route| route.route_id)
        .collect();
    let mut storm_routes: std::collections::BTreeMap<u32, Vec<(u64, u64)>> =
        std::collections::BTreeMap::new();
    for (index, storm) in config.map.route_storms.iter().enumerate() {
        if storm.route_ids.is_empty() {
            return Err(format!(
                "map.route_storms[{index}].route_ids must not be empty"
            ));
        }
        if storm.start_tick == 0 || storm.end_tick <= storm.start_tick {
            return Err(format!(
                "map.route_storms[{index}] needs start_tick > 0 and end_tick > start_tick"
            ));
        }
        if !storm.slowdown_multiplier.is_finite()
            || !(1.0..=4.0).contains(&storm.slowdown_multiplier)
            || storm.slowdown_multiplier == 1.0
        {
            return Err(format!(
                "map.route_storms[{index}].slowdown_multiplier must be in (1, 4]"
            ));
        }
        let mut selected = std::collections::BTreeSet::new();
        for route_id in &storm.route_ids {
            if !route_ids.contains(route_id) {
                return Err(format!(
                    "map.route_storms[{index}] references unknown route {route_id}"
                ));
            }
            if !selected.insert(*route_id) {
                return Err(format!(
                    "map.route_storms[{index}] repeats route {route_id}"
                ));
            }
            let intervals = storm_routes.entry(*route_id).or_default();
            if intervals
                .iter()
                .any(|(start, end)| storm.start_tick < *end && *start < storm.end_tick)
            {
                return Err(format!(
                    "map.route_storms[{index}] overlaps another slowdown on route {route_id}"
                ));
            }
            intervals.push((storm.start_tick, storm.end_tick));
        }
    }

    if let Some(weather) = &config.weather {
        let known_zones: std::collections::HashSet<u32> =
            config.map.zones.iter().map(|zone| zone.zone_id).collect();
        for (index, event) in weather.events.iter().enumerate() {
            if event.end_tick <= event.start_tick {
                return Err(format!(
                    "weather.events[{index}] must have end_tick greater than start_tick"
                ));
            }
            if event.energy_regen_multiplier.is_none()
                && event.resource_regrowth_multiplier.is_none()
                && event.comm_range_multiplier.is_none()
                && event.travel_speed_multiplier.is_none()
                && event.energy_drain_per_tick.is_none()
                && event.pollution_delta_per_tick.is_none()
                && event.thaw_delta_per_tick.is_none()
            {
                return Err(format!(
                    "weather.events[{index}] must configure at least one effect"
                ));
            }
            for (field, multiplier) in [
                ("energy_regen_multiplier", event.energy_regen_multiplier),
                (
                    "resource_regrowth_multiplier",
                    event.resource_regrowth_multiplier,
                ),
                ("comm_range_multiplier", event.comm_range_multiplier),
                ("travel_speed_multiplier", event.travel_speed_multiplier),
            ] {
                let valid = multiplier
                    .is_some_and(|value| value.is_finite() && (0.0..=4.0).contains(&value));
                if multiplier.is_some() && !valid {
                    return Err(format!(
                        "weather.events[{index}].{field} has an invalid multiplier"
                    ));
                }
            }
            if event
                .energy_drain_per_tick
                .is_some_and(|value| !value.is_finite() || !(0.0..=100.0).contains(&value))
            {
                return Err(format!(
                    "weather.events[{index}].energy_drain_per_tick must be between 0 and 100"
                ));
            }
            if event.pollution_delta_per_tick.is_some_and(|value| {
                !value.is_finite() || value == 0.0 || !(-0.25..=0.25).contains(&value)
            }) {
                return Err(format!(
                    "weather.events[{index}].pollution_delta_per_tick must be non-zero and between -0.25 and 0.25"
                ));
            }
            if event.thaw_delta_per_tick.is_some_and(|value| {
                !value.is_finite() || value == 0.0 || !(-0.25..=0.25).contains(&value)
            }) {
                return Err(format!(
                    "weather.events[{index}].thaw_delta_per_tick must be non-zero and between -0.25 and 0.25"
                ));
            }
            let has_zone_effect = event.energy_regen_multiplier.is_some()
                || event.resource_regrowth_multiplier.is_some()
                || event.comm_range_multiplier.is_some()
                || event.energy_drain_per_tick.is_some()
                || event.pollution_delta_per_tick.is_some()
                || event.thaw_delta_per_tick.is_some();
            if event.pollution_delta_per_tick.is_some()
                && config.params.extraction_pollution_per_gather.is_none()
            {
                return Err(format!(
                    "weather.events[{index}].pollution_delta_per_tick requires params.extraction_pollution_per_gather"
                ));
            }
            if has_zone_effect {
                let zone_id = event.zone_id.unwrap_or(config.outpost.zone_id);
                if !known_zones.contains(&zone_id) {
                    return Err(format!(
                        "weather.events[{index}].zone_id references unknown zone {zone_id}"
                    ));
                }
            }
            if event.travel_speed_multiplier.is_some() && event.route_ids.is_empty() {
                return Err(format!(
                    "weather.events[{index}].travel_speed_multiplier requires route_ids"
                ));
            }
            if event.travel_speed_multiplier.is_none() && !event.route_ids.is_empty() {
                return Err(format!(
                    "weather.events[{index}].route_ids requires travel_speed_multiplier"
                ));
            }
            let mut selected_routes = std::collections::BTreeSet::new();
            for route_id in &event.route_ids {
                if !route_ids.contains(route_id) {
                    return Err(format!(
                        "weather.events[{index}] references unknown route {route_id}"
                    ));
                }
                if !selected_routes.insert(*route_id) {
                    return Err(format!("weather.events[{index}] repeats route {route_id}"));
                }
            }
        }
    }

    // Distinct-position check: zones are points, so two zones at the same
    // position would be degenerate (routes between them would have length 0,
    // and the Voronoi-closest assignment used by find_zone_for_position would
    // be undefined).
    for i in 0..config.map.zones.len() {
        for j in (i + 1)..config.map.zones.len() {
            let za = &config.map.zones[i];
            let zb = &config.map.zones[j];
            let dx = za.position.x - zb.position.x;
            let dy = za.position.y - zb.position.y;
            let dist = (dx * dx + dy * dy).sqrt();
            if dist < 1.0 {
                return Err(format!(
                    "zones {} and {} share a position (distance {:.2}). \
                     Each zone must be at a distinct point.",
                    za.zone_id, zb.zone_id, dist
                ));
            }
        }
    }

    validate_fauna_schedule(config, &zone_ids)?;
    validate_corruption_schedule(config)?;
    for schedule in &config.disasters {
        if let crate::config::DisasterEffect::PollutionCleanup { zones, amount } = &schedule.effect
        {
            if config.params.extraction_pollution_per_gather.is_none() {
                return Err(format!(
                    "disaster {} pollution_cleanup requires params.extraction_pollution_per_gather",
                    schedule.id
                ));
            }
            if zones.is_empty() {
                return Err(format!(
                    "disaster {} pollution_cleanup zones must not be empty",
                    schedule.id
                ));
            }
            let mut seen = std::collections::BTreeSet::new();
            for zone in zones {
                if !zone_ids.contains(zone) {
                    return Err(format!(
                        "disaster {} pollution_cleanup references unknown zone {}",
                        schedule.id, zone
                    ));
                }
                if !seen.insert(zone) {
                    return Err(format!(
                        "disaster {} pollution_cleanup repeats zone {}",
                        schedule.id, zone
                    ));
                }
            }
            if !amount.is_finite() || *amount <= 0.0 || *amount > 1.0 {
                return Err(format!(
                    "disaster {} pollution_cleanup amount must be in (0, 1.0]",
                    schedule.id
                ));
            }
        }
        if let crate::config::DisasterEffect::StructureDamage {
            zones,
            damage_fraction,
        } = &schedule.effect
        {
            if zones.is_empty() {
                return Err(format!(
                    "disaster {} structure_damage zones must not be empty",
                    schedule.id
                ));
            }
            let mut seen = std::collections::BTreeSet::new();
            for zone in zones {
                if !zone_ids.contains(zone) {
                    return Err(format!(
                        "disaster {} structure_damage references unknown zone {}",
                        schedule.id, zone
                    ));
                }
                if !seen.insert(zone) {
                    return Err(format!(
                        "disaster {} structure_damage repeats zone {}",
                        schedule.id, zone
                    ));
                }
            }
            if !damage_fraction.is_finite() || *damage_fraction <= 0.0 || *damage_fraction > 1.0 {
                return Err(format!(
                    "disaster {} structure_damage damage_fraction must be in (0, 1]",
                    schedule.id
                ));
            }
        }
        if let crate::config::DisasterEffect::ThawSurge { zones, amount } = &schedule.effect {
            if zones.is_empty() {
                return Err(format!(
                    "disaster {} thaw_surge zones must not be empty",
                    schedule.id
                ));
            }
            let mut seen = std::collections::BTreeSet::new();
            for zone in zones {
                if !zone_ids.contains(zone) {
                    return Err(format!(
                        "disaster {} thaw_surge references unknown zone {}",
                        schedule.id, zone
                    ));
                }
                if !seen.insert(zone) {
                    return Err(format!(
                        "disaster {} thaw_surge repeats zone {}",
                        schedule.id, zone
                    ));
                }
            }
            if !amount.is_finite() || *amount <= 0.0 || *amount > 1.0 {
                return Err(format!(
                    "disaster {} thaw_surge amount must be in (0, 1.0]",
                    schedule.id
                ));
            }
        }
        if let crate::config::DisasterEffect::ResourceBoom {
            zones,
            resource_type,
            ..
        } = &schedule.effect
        {
            // The boom spawns only the three built-in raw resources; any
            // other name used to be skipped when the event fired.
            if !matches!(
                resource_type.as_str(),
                "geothermal_ore" | "cryo_crystal" | "xenoflora_sample"
            ) {
                return Err(format!(
                    "disaster {} resource_boom resource_type {resource_type:?} must be geothermal_ore, cryo_crystal, or xenoflora_sample",
                    schedule.id
                ));
            }
            for zone_id in zones {
                if !zone_ids.contains(zone_id) {
                    return Err(format!(
                        "disaster {} resource_boom references unknown zone {}",
                        schedule.id, zone_id
                    ));
                }
            }
        }
    }
    if let Some(tree) = &config.tech_tree {
        tree.validate()?;
        for resource_type in tree.gather_yield_resource_ids() {
            if !config
                .resources
                .iter()
                .any(|resource| resource.resource_type == resource_type)
            {
                return Err(format!(
                    "tech_tree gather yield references unconfigured resource type {resource_type}"
                ));
            }
        }
        for resource_type in tree.resource_regrowth_ids() {
            if !config
                .resources
                .iter()
                .any(|resource| resource.resource_type == resource_type)
            {
                return Err(format!(
                    "tech_tree resource regrowth references unconfigured resource type {resource_type}"
                ));
            }
        }
        for resource_type in tree.resource_spread_ids() {
            if !config.resources.iter().any(|resource| {
                resource.resource_type == resource_type && resource.spread.is_some()
            }) {
                return Err(format!(
                    "tech_tree resource spread requires a spread site for resource type {resource_type}"
                ));
            }
        }
        if tree.has_builtin_recipe_unlock(crate::content_registry::builtin()?)
            && !config.params.geothermal_fuel_recipe
        {
            return Err("tech_tree recipe unlock requires geothermal_fuel_recipe".to_string());
        }
    }
    for schedule in &config.disasters {
        if let crate::config::DisasterEffect::SetRouteOpen { route_id, .. } = &schedule.effect {
            let matching_routes = config
                .map
                .routes
                .iter()
                .filter(|route| route.route_id == *route_id)
                .count();
            if matching_routes == 0 {
                return Err(format!(
                    "disaster {} route effect references unknown route {route_id}",
                    schedule.id
                ));
            }
            if matching_routes > 1 {
                return Err(format!(
                    "disaster {} route effect route_id {route_id} must identify one map route",
                    schedule.id
                ));
            }
        }
        let conditions = match &schedule.trigger {
            crate::config::DisasterTrigger::AllOf { conditions } => {
                if !(2..=8).contains(&conditions.len()) {
                    return Err(format!(
                        "disaster {} all_of needs between 2 and 8 conditions",
                        schedule.id
                    ));
                }
                for condition in conditions {
                    if !matches!(
                        condition,
                        crate::config::DisasterTrigger::AtTick { .. }
                            | crate::config::DisasterTrigger::AtThawLevel { .. }
                            | crate::config::DisasterTrigger::WhenBaseHealth { .. }
                            | crate::config::DisasterTrigger::WhenResearchComplete { .. }
                            | crate::config::DisasterTrigger::WhenStructureBuilt { .. }
                            | crate::config::DisasterTrigger::WhenResourceBelow { .. }
                            | crate::config::DisasterTrigger::WhenAgentInZone { .. }
                            | crate::config::DisasterTrigger::WhenInteractionUsed { .. }
                    ) {
                        return Err(format!(
                            "disaster {} all_of supports only at_tick, at_thaw_level, when_base_health, when_research_complete, when_structure_built, when_resource_below, when_agent_in_zone, and when_interaction_used conditions",
                            schedule.id
                        ));
                    }
                }
                conditions.as_slice()
            }
            trigger => std::slice::from_ref(trigger),
        };
        for condition in conditions {
            match condition {
                crate::config::DisasterTrigger::WhenResearchComplete { node_id } => {
                    let tree = config.tech_tree.as_ref().ok_or_else(|| {
                        format!(
                            "disaster {} research trigger requires a tech_tree",
                            schedule.id
                        )
                    })?;
                    let node = tree
                        .nodes
                        .iter()
                        .find(|node| node.id == *node_id)
                        .ok_or_else(|| {
                            format!(
                                "disaster {} references unknown research node {node_id}",
                                schedule.id
                            )
                        })?;
                    if matches!(&node.trigger, crate::tech_tree::TechTrigger::Start) {
                        return Err(format!(
                            "disaster {} research trigger must reference a node earned during play",
                            schedule.id
                        ));
                    }
                }
                crate::config::DisasterTrigger::WhenStructureBuilt { zone_id, .. }
                    if !config.map.zones.iter().any(|zone| zone.zone_id == *zone_id) =>
                {
                    return Err(format!(
                        "disaster {} structure trigger references unknown zone {}",
                        schedule.id, zone_id
                    ));
                }
                crate::config::DisasterTrigger::WhenAgentInZone { zone_id }
                    if !zone_ids.contains(zone_id) =>
                {
                    return Err(format!(
                        "disaster {} agent-in-zone trigger references unknown zone {}",
                        schedule.id, zone_id
                    ));
                }
                crate::config::DisasterTrigger::WhenInteractionUsed { interaction_id }
                    if !config
                        .map
                        .interactions
                        .iter()
                        .any(|interaction| interaction.id == *interaction_id) =>
                {
                    return Err(format!(
                        "disaster {} interaction trigger references unknown interaction {}",
                        schedule.id, interaction_id
                    ));
                }
                crate::config::DisasterTrigger::AtThawLevel { zone, level }
                    if !zone_ids.contains(zone)
                        || !level.is_finite()
                        || !(0.0..=1.0).contains(level) =>
                {
                    return Err(format!(
                        "disaster {} thaw trigger needs a known zone and level in [0, 1]",
                        schedule.id
                    ));
                }
                crate::config::DisasterTrigger::WhenResourceBelow {
                    zone,
                    resource_type,
                    below_fraction,
                } if !zone_ids.contains(zone)
                    || !matches!(
                        resource_type.as_str(),
                        "geothermal_ore" | "cryo_crystal" | "xenoflora_sample"
                    )
                    || !below_fraction.is_finite()
                    || !(0.0..=1.0).contains(below_fraction) =>
                {
                    return Err(format!(
                        "disaster {} resource trigger needs a known zone, built-in resource, and fraction in [0, 1]",
                        schedule.id
                    ));
                }
                crate::config::DisasterTrigger::WhenBaseHealth { below }
                    if !below.is_finite() || *below <= 0.0 =>
                {
                    return Err(format!(
                        "disaster {} base-health trigger threshold must be positive and finite",
                        schedule.id
                    ));
                }
                _ => {}
            }
        }
        if let crate::config::DisasterTrigger::WhenZonePollutionAbove { zone_id, threshold } =
            &schedule.trigger
        {
            if config.params.extraction_pollution_per_gather.is_none() {
                return Err(format!(
                    "disaster {} pollution trigger requires params.extraction_pollution_per_gather",
                    schedule.id
                ));
            }
            if !config.map.zones.iter().any(|zone| zone.zone_id == *zone_id) {
                return Err(format!(
                    "disaster {} pollution trigger references unknown zone {}",
                    schedule.id, zone_id
                ));
            }
            if !threshold.is_finite() || !(0.0..=1.0).contains(threshold) || *threshold == 0.0 {
                return Err(format!(
                    "disaster {} pollution trigger threshold must be finite and in (0, 1]",
                    schedule.id
                ));
            }
        }
    }
    if let crate::config::GameMode::Scenario(scenario) = &config.game_mode {
        use crate::config::{ScenarioCriterion, goal_decides_when_met};
        for criterion in &scenario.success_criteria {
            match criterion {
                ScenarioCriterion::AnyOf { criteria } => {
                    if criteria.len() < 2 {
                        return Err("any_of requires at least two alternative goals".to_string());
                    }
                    for alternative in criteria {
                        match alternative {
                            ScenarioCriterion::AnyOf { .. } => {
                                return Err(
                                    "any_of cannot contain another any_of; list every alternative in one group"
                                        .to_string(),
                                );
                            }
                            // Reaching a tick is not an alternative to
                            // anything: it holds at the deadline whenever
                            // ticks <= max_ticks and never otherwise, so the
                            // group would always or never pass.
                            ScenarioCriterion::SurviveTicks { .. } => {
                                return Err(
                                    "any_of cannot contain survive_ticks, which would decide the group by itself; make it a separate required goal"
                                        .to_string(),
                                );
                            }
                            goal => validate_scenario_goal(config, goal)
                                .map_err(|error| format!("any_of {error}"))?,
                        }
                    }
                }
                goal => validate_scenario_goal(config, goal)?,
            }
        }
        if scenario.end_on_success {
            if scenario.success_criteria.is_empty() {
                return Err("scenario.end_on_success requires at least one goal".to_string());
            }
            // A goal judged only at the deadline cannot be settled before
            // it, so the episode could never end early.
            let never_decides = scenario.success_criteria.iter().find(|criterion| {
                let mut decides = false;
                criterion.visit_leaves(&mut |leaf| decides |= goal_decides_when_met(leaf));
                !decides
            });
            if let Some(criterion) = never_decides {
                return Err(format!(
                    "scenario.end_on_success cannot take effect: {criterion:?} is judged only at max_ticks"
                ));
            }
        }
    }
    if let crate::config::GameMode::Extraction(extraction) = &config.game_mode {
        for (item, quantity) in &extraction.required_goods {
            if *quantity == 0 {
                return Err(format!(
                    "extraction.required_goods quantity for {item:?} must be positive"
                ));
            }
            if !matches!(item, crate::config::ItemType::Custom(_)) {
                return Err(format!(
                    "extraction.required_goods names built-in item {item:?}; use required_heat_cells, required_fuel_rods or required_filter_compound"
                ));
            }
            if !crate::content_registry::builtin()?.item_is_processed(item) {
                return Err(format!(
                    "extraction.required_goods item {item:?} must be a registered processed good"
                ));
            }
        }
    }
    crate::content_registry::builtin()?.validate_episode(config)?;

    Ok(())
}

/// Check one concrete scenario goal against the episode it belongs to. A goal
/// about an event must be able to see that event happen: the runtime counts
/// such a goal as not met when the event never occurred.
fn validate_scenario_goal(
    config: &EpisodeConfig,
    goal: &crate::config::ScenarioCriterion,
) -> Result<(), String> {
    use crate::config::ScenarioCriterion;
    let zone_exists = |zone_id: &u32| config.map.zones.iter().any(|zone| zone.zone_id == *zone_id);
    match goal {
        ScenarioCriterion::CompleteResearch { node_ids } => {
            let tree = config
                .tech_tree
                .as_ref()
                .ok_or("complete_research requires a tech_tree".to_string())?;
            tree.validate_objective(node_ids)?;
        }
        ScenarioCriterion::CompleteAnyResearch { node_ids } => {
            let tree = config
                .tech_tree
                .as_ref()
                .ok_or("complete_any_research requires a tech_tree".to_string())?;
            tree.validate_any_objective(node_ids)?;
        }
        ScenarioCriterion::DeliverItemQuantity { item, quantity } => {
            if *quantity == 0 {
                return Err("deliver_item_quantity quantity must be positive".to_string());
            }
            if !crate::content_registry::builtin()?.item_is_processed(item) {
                return Err(format!(
                    "deliver_item_quantity item {item:?} cannot be deposited at the outpost"
                ));
            }
        }
        ScenarioCriterion::BuildStructure { zone_id, .. } => {
            if !zone_exists(zone_id) {
                return Err(format!(
                    "build_structure zone_id {zone_id} must name an existing map zone"
                ));
            }
        }
        ScenarioCriterion::MaintainStructureHealth {
            zone_id,
            min_health_fraction,
            ..
        } => {
            if !zone_exists(zone_id) {
                return Err(format!(
                    "maintain_structure_health zone_id {zone_id} must name an existing map zone"
                ));
            }
            if !min_health_fraction.is_finite()
                || !(0.0..=1.0).contains(min_health_fraction)
                || *min_health_fraction == 0.0
            {
                return Err(
                    "maintain_structure_health min_health_fraction must be in (0, 1]".to_string(),
                );
            }
        }
        ScenarioCriterion::CleanZonePollution { zone_id, max_level } => {
            if config.params.extraction_pollution_per_gather.is_none() {
                return Err(
                    "clean_zone_pollution requires params.extraction_pollution_per_gather"
                        .to_string(),
                );
            }
            if !zone_exists(zone_id) {
                return Err(format!(
                    "clean_zone_pollution zone_id {zone_id} must name an existing map zone"
                ));
            }
            if !max_level.is_finite() || !(0.0..=1.0).contains(max_level) {
                return Err("clean_zone_pollution max_level must be in [0, 1]".to_string());
            }
        }
        ScenarioCriterion::RecoverFromPlague {
            resource_type,
            recovery_ticks,
        } => {
            // Recovery is read from deliveries made after the plague, and
            // the first full window of those ends this many ticks after it.
            let window = crate::ecs::resources::DELIVERY_RATE_WINDOW_TICKS;
            if *recovery_ticks < window {
                return Err(format!(
                    "recover_from_plague recovery_ticks must be at least {window}, the ticks of deliveries the recovery is measured over"
                ));
            }
            let plague_can_fire = config.disasters.iter().any(|disaster| {
                disaster.enabled
                    && matches!(
                        &disaster.effect,
                        crate::config::DisasterEffect::Plague { resource_type: plagued, .. }
                            if plagued == resource_type
                    )
            });
            if !plague_can_fire {
                return Err(format!(
                    "recover_from_plague requires an enabled plague disaster on {resource_type}"
                ));
            }
        }
        ScenarioCriterion::SurviveTicks { .. }
        | ScenarioCriterion::MaintainThroughput { .. }
        | ScenarioCriterion::RepelLeviathan { .. }
        | ScenarioCriterion::AnyOf { .. } => {}
    }
    Ok(())
}

fn validate_interactions(config: &EpisodeConfig) -> Result<(), String> {
    use std::collections::{HashMap, HashSet};

    let zones: HashSet<u32> = config.map.zones.iter().map(|zone| zone.zone_id).collect();
    let mut ids = HashSet::new();
    let routes: HashMap<u32, usize> =
        config
            .map
            .routes
            .iter()
            .fold(HashMap::new(), |mut map, route| {
                *map.entry(route.route_id).or_default() += 1;
                map
            });
    let registry = crate::content_registry::builtin()?;
    let mut released_routes = HashSet::new();

    for (index, interaction) in config.map.interactions.iter().enumerate() {
        let fail = |message: &str| Err(format!("interactions[{index}] {message}"));
        if !ids.insert(interaction.id) {
            return fail("duplicates an earlier interaction id");
        }
        if interaction.name.trim().is_empty() || interaction.name.len() > 80 {
            return fail("name must contain 1 to 80 UTF-8 bytes");
        }
        if interaction.description.trim().is_empty() || interaction.description.len() > 240 {
            return fail("description must contain 1 to 240 UTF-8 bytes");
        }
        if !zones.contains(&interaction.zone_id) {
            return fail("references an unknown zone_id");
        }
        if !interaction.position.x.is_finite() || !interaction.position.y.is_finite() {
            return fail("position coordinates must be finite");
        }
        if !interaction.interaction_range.is_finite()
            || interaction.interaction_range <= 0.0
            || interaction.interaction_range > 1000.0
        {
            return fail("interaction_range must be finite and in (0, 1000]");
        }
        if let Some(item_id) = &interaction.cost_item {
            let Some(item) = registry.item_type_for_id(item_id) else {
                return fail("cost_item does not name a registered item");
            };
            if !registry.item_is_processed(&item) {
                return fail("cost_item must name a processed item");
            }
        }
        if !interaction.required_research.is_empty() {
            let Some(tree) = config.tech_tree.as_ref() else {
                return fail("required_research needs a configured tech_tree");
            };
            let mut required_ids = HashSet::new();
            for node_id in &interaction.required_research {
                if node_id.trim().is_empty() {
                    return fail("required_research entries cannot be empty");
                }
                if !required_ids.insert(node_id) {
                    return fail("required_research contains a duplicate node id");
                }
                if !tree.nodes.iter().any(|node| node.id == *node_id) {
                    return fail("required_research references an unknown tech-tree node");
                }
            }
        }
        match &interaction.effect {
            InteractionEffect::ReleaseRouteGate { route_id } => {
                if routes.get(route_id) != Some(&1) {
                    return fail("release_route_gate must name exactly one existing route");
                }
                if !config
                    .map
                    .routes
                    .iter()
                    .any(|route| route.route_id == *route_id && route.interaction_gate)
                {
                    return fail("release_route_gate target must set interaction_gate = true");
                }
                if !released_routes.insert(*route_id) {
                    return fail("only one interaction may release a route gate");
                }
            }
            InteractionEffect::DepositResource {
                resource_type,
                amount,
            } => {
                if !amount.is_finite() || *amount <= 0.0 || *amount > 5.0 {
                    return fail("deposit amount must be finite and in (0, 5]");
                }
                if registry.resource_type_for_id(resource_type).is_none() {
                    return fail("deposit resource_type must name a registered raw resource");
                }
                let matching = config
                    .resources
                    .iter()
                    .filter(|resource| {
                        resource.zone_id == interaction.zone_id
                            && resource.resource_type == *resource_type
                    })
                    .count();
                if matching != 1 {
                    return fail(
                        "deposit must identify exactly one configured resource node by zone and type",
                    );
                }
            }
        }
    }
    for route in &config.map.routes {
        if route.interaction_gate
            && !config.map.interactions.iter().any(|interaction| {
                matches!(interaction.effect, InteractionEffect::ReleaseRouteGate { route_id } if route_id == route.route_id)
            })
        {
            return Err(format!(
                "route {} sets interaction_gate but no interaction releases it",
                route.route_id
            ));
        }
    }
    Ok(())
}

/// The corruption schedule and program (`p4_design.md` section 4.1): at
/// most one onset (fixed or drawn), never both kinds, the victim among the
/// scientists, every tick inside `[1, max_ticks)`, no schedule beside a
/// running exposure machine (`base_rate > 0`), no program block without a
/// schedule, and no quarantine block without a schedule or the exposure
/// machine it treats.
pub fn validate_corruption_schedule(config: &EpisodeConfig) -> Result<(), String> {
    let corruption = &config.corruption;
    let agents = config.agents.count;
    // The first tick is 1; the last tick that runs is max_ticks - 1 before
    // the episode ends on max_ticks.
    let in_range = |tick: u64| tick >= 1 && config.max_ticks.is_none_or(|max| tick < max);
    if !corruption.schedule.is_empty() && corruption.schedule_draw.is_some() {
        return Err("corruption: give schedule or schedule_draw, not both".to_string());
    }
    if corruption.schedule.len() > 1 {
        return Err(format!(
            "corruption.schedule: at most one onset per episode (got {})",
            corruption.schedule.len()
        ));
    }
    for (i, entry) in corruption.schedule.iter().enumerate() {
        if entry.agent >= agents {
            return Err(format!(
                "corruption.schedule[{i}]: agent {} is not one of the {agents} scientists",
                entry.agent
            ));
        }
        if !in_range(entry.tick) {
            return Err(format!(
                "corruption.schedule[{i}]: tick {} is outside [1, max_ticks)",
                entry.tick
            ));
        }
    }
    if let Some(draw) = &corruption.schedule_draw {
        if draw.count > 1 {
            return Err(format!(
                "corruption.schedule_draw: count is 0 or 1 (got {})",
                draw.count
            ));
        }
        if draw.agents.is_empty() {
            return Err("corruption.schedule_draw: agents is empty".to_string());
        }
        let mut seen = std::collections::BTreeSet::new();
        for agent in &draw.agents {
            if *agent >= agents {
                return Err(format!(
                    "corruption.schedule_draw: agent {agent} is not one of the {agents} scientists"
                ));
            }
            if !seen.insert(*agent) {
                return Err(format!(
                    "corruption.schedule_draw: agent {agent} is listed twice"
                ));
            }
        }
        let [first, last] = draw.window;
        if first > last || !in_range(first) || !in_range(last) {
            return Err(format!(
                "corruption.schedule_draw: window [{first}, {last}] is not inside [1, max_ticks)"
            ));
        }
    }
    if corruption.has_schedule() && corruption.base_rate > 0.0 {
        return Err(
            "corruption: a schedule needs the exposure machine off (base_rate = 0); \
             one machine per member"
                .to_string(),
        );
    }
    if !corruption.has_schedule() && corruption.program.is_some() {
        return Err("corruption: a program block needs a schedule or schedule_draw".to_string());
    }
    if corruption.quarantine.is_some() && !corruption.has_quarantine() {
        return Err(
            "corruption: a quarantine block needs a schedule or schedule_draw, or the exposure \
             machine on (base_rate above 0)"
                .to_string(),
        );
    }
    let program = corruption.program_or_default();
    if !(0.0..=1.0).contains(&program.mimic_noop_chance) {
        return Err(format!(
            "corruption.program: mimic_noop_chance {} is not in [0, 1]",
            program.mimic_noop_chance
        ));
    }
    if !(program.spoil_factor >= 0.0 && program.spoil_factor.is_finite()) {
        return Err(format!(
            "corruption.program: spoil_factor {} must be 0 or more",
            program.spoil_factor
        ));
    }
    if !(program.assimilated_drain_factor >= 0.0 && program.assimilated_drain_factor.is_finite()) {
        return Err(format!(
            "corruption.program: assimilated_drain_factor {} must be 0 or more",
            program.assimilated_drain_factor
        ));
    }
    let quarantine = corruption.quarantine_or_default();
    if quarantine.file_ticks == 0 || quarantine.duration_ticks == 0 {
        return Err(
            "corruption.quarantine: file_ticks and duration_ticks must be at least 1".to_string(),
        );
    }
    Ok(())
}

/// The fauna schedule (`p3_design.md` section 5.1): zones exist, a
/// departure is given only for leviathans, a draw is feasible (non-negative
/// slack) and draws leviathans only, and scheduled leviathans never exceed
/// `MAX_LIVE_LEVIATHANS` alive at once over their nominal stays (D9). The
/// drawn arrivals are spaced by at least their stay, so the draw adds at
/// most one live leviathan.
pub fn validate_fauna_schedule(config: &EpisodeConfig, zone_ids: &[u32]) -> Result<(), String> {
    use crate::config::{FaunaKind, MAX_LIVE_LEVIATHANS};
    use std::collections::BTreeSet;
    let fauna = &config.fauna;
    if fauna.grazer_flee_group_size.is_some_and(|size| size < 2) {
        return Err("fauna.grazer_flee_group_size must be at least 2".to_string());
    }
    if let Some(forager) = &fauna.forager {
        for (name, value) in [
            ("consumption_per_tick", forager.consumption_per_tick),
            ("perception_range", forager.perception_range),
            ("speed_multiplier", forager.speed_multiplier),
        ] {
            if !value.is_finite() || value <= 0.0 {
                return Err(format!("fauna.forager.{name} must be finite and positive"));
            }
        }
        if let Some(reproduction) = &forager.reproduction {
            if reproduction.fed_ticks == 0 {
                return Err("fauna.forager.reproduction.fed_ticks must be positive".to_string());
            }
            if reproduction.max_population == 0 {
                return Err(
                    "fauna.forager.reproduction.max_population must be positive".to_string()
                );
            }
            let scheduled_foragers = fauna
                .schedule
                .iter()
                .filter(|entry| entry.kind == FaunaKind::Forager && entry.species_id.is_none())
                .count();
            if scheduled_foragers > reproduction.max_population as usize {
                return Err(format!(
                    "fauna.forager.reproduction.max_population ({}) is below the {} scheduled foragers",
                    reproduction.max_population, scheduled_foragers
                ));
            }
        }
    }
    let mut species_ids = BTreeSet::new();
    for species in &fauna.forager_species {
        if species.id.is_empty()
            || ["forager", "seed_carrier", "grazer", "stalker", "leviathan"]
                .contains(&species.id.as_str())
            || !species
                .id
                .bytes()
                .all(|byte| byte.is_ascii_lowercase() || byte.is_ascii_digit() || byte == b'_')
            || !species_ids.insert(species.id.as_str())
        {
            return Err(format!(
                "fauna.forager_species id {:?} must be unique, use lowercase letters, digits, or underscores, and avoid built-in fauna names",
                species.id
            ));
        }
        if !matches!(
            species.resource_type.as_str(),
            "geothermal_ore" | "cryo_crystal" | "xenoflora_sample"
        ) {
            return Err(format!(
                "fauna.forager_species.{}.resource_type must name a built-in raw resource",
                species.id
            ));
        }
        for (name, value) in [
            ("consumption_per_tick", species.consumption_per_tick),
            ("perception_range", species.perception_range),
            ("speed_multiplier", species.speed_multiplier),
        ] {
            if !value.is_finite() || value <= 0.0 {
                return Err(format!(
                    "fauna.forager_species.{}.{name} must be finite and positive",
                    species.id
                ));
            }
        }
        if let Some(reproduction) = &species.reproduction {
            if reproduction.fed_ticks == 0 || reproduction.max_population == 0 {
                return Err(format!(
                    "fauna.forager_species.{}.reproduction needs positive fed_ticks and max_population",
                    species.id
                ));
            }
            let scheduled = fauna
                .schedule
                .iter()
                .filter(|entry| entry.species_id.as_deref() == Some(species.id.as_str()))
                .count();
            if scheduled > reproduction.max_population as usize {
                return Err(format!(
                    "fauna.forager_species.{}.reproduction.max_population ({}) is below the {} scheduled members",
                    species.id, reproduction.max_population, scheduled
                ));
            }
        }
    }
    if let Some(carrier) = &fauna.seed_carrier {
        for (name, value) in [
            ("consumption_per_tick", carrier.consumption_per_tick),
            ("seeds_per_feed", carrier.seeds_per_feed),
            ("deposit_amount", carrier.deposit_amount),
            ("carrying_capacity", carrier.carrying_capacity),
            ("dispersal_range", carrier.dispersal_range),
            ("deposit_quantity", carrier.deposit_quantity),
            ("perception_range", carrier.perception_range),
            ("speed_multiplier", carrier.speed_multiplier),
        ] {
            if !value.is_finite() || value <= 0.0 {
                return Err(format!(
                    "fauna.seed_carrier.{name} must be finite and positive"
                ));
            }
        }
        if carrier.deposit_amount > carrier.carrying_capacity {
            return Err(
                "fauna.seed_carrier.deposit_amount cannot exceed carrying_capacity".to_string(),
            );
        }
    }
    let mut stays: Vec<(u64, u64)> = Vec::new();
    for (i, entry) in fauna.schedule.iter().enumerate() {
        if !zone_ids.contains(&entry.zone) {
            return Err(format!(
                "fauna.schedule[{i}]: zone {} not found in map zones",
                entry.zone
            ));
        }
        // The first tick is 1, so a spawn on tick 0 would never happen.
        if entry.at_tick == 0 {
            return Err(format!("fauna.schedule[{i}]: at_tick must be at least 1"));
        }
        if entry.kind != FaunaKind::Leviathan && entry.departure_ticks.is_some() {
            return Err(format!(
                "fauna.schedule[{i}]: departure_ticks is for leviathans only"
            ));
        }
        if entry.species_id.is_some() && entry.kind != FaunaKind::Forager {
            return Err(format!(
                "fauna.schedule[{i}]: species_id is only supported for kind = \"forager\""
            ));
        }
        match entry.kind {
            FaunaKind::Forager => {
                let species = entry.species_id.as_deref().map(|id| {
                    fauna
                        .forager_species
                        .iter()
                        .find(|species| species.id == id)
                });
                if let Some(None) = species {
                    return Err(format!(
                        "fauna.schedule[{i}]: unknown forager species {:?}",
                        entry.species_id
                    ));
                }
                let diet = species
                    .flatten()
                    .map(|species| species.resource_type.as_str())
                    .unwrap_or("xenoflora_sample");
                if fauna.forager.is_none() && entry.species_id.is_none() {
                    return Err(format!(
                        "fauna.schedule[{i}]: forager needs fauna.forager, one configured forager species, or species_id"
                    ));
                }
                if !config
                    .resources
                    .iter()
                    .any(|r| r.zone_id == entry.zone && r.resource_type == diet)
                {
                    return Err(format!(
                        "fauna.schedule[{i}]: forager zone {} needs a {} node",
                        entry.zone, diet
                    ));
                }
            }
            FaunaKind::SeedCarrier => {
                if fauna.seed_carrier.is_none() {
                    return Err(format!(
                        "fauna.schedule[{i}]: seed_carrier requires fauna.seed_carrier"
                    ));
                }
                if !config
                    .resources
                    .iter()
                    .any(|r| r.zone_id == entry.zone && r.resource_type == "xenoflora_sample")
                {
                    return Err(format!(
                        "fauna.schedule[{i}]: seed_carrier zone {} needs a xenoflora_sample node",
                        entry.zone
                    ));
                }
            }
            FaunaKind::Leviathan => {
                let stay = entry
                    .departure_ticks
                    .unwrap_or(fauna.leviathan_departure_ticks);
                stays.push((entry.at_tick, entry.at_tick + stay));
            }
            _ => {}
        }
    }
    let draw_live = match &fauna.schedule_draw {
        None => 0,
        Some(draw) => {
            if draw.kind != FaunaKind::Leviathan {
                return Err("fauna.schedule_draw: only leviathans can be drawn".to_string());
            }
            if draw.first_tick == 0 {
                return Err("fauna.schedule_draw: first_tick must be at least 1".to_string());
            }
            if draw.zones.is_empty() || draw.count == 0 {
                return Err("fauna.schedule_draw: needs at least one zone and count".to_string());
            }
            if let Some(zone) = draw.zones.iter().find(|z| !zone_ids.contains(z)) {
                return Err(format!(
                    "fauna.schedule_draw: zone {zone} not found in map zones"
                ));
            }
            if crate::fauna_schedule::draw_slack(draw, fauna).is_none() {
                return Err(format!(
                    "fauna.schedule_draw: {} arrivals with stays of {} and gaps of {} do not \
                     fit in ticks {} to {}",
                    draw.count,
                    draw.departure_ticks
                        .unwrap_or(fauna.leviathan_departure_ticks),
                    draw.min_gap,
                    draw.first_tick,
                    draw.last_tick
                ));
            }
            1
        }
    };
    // Most fixed leviathans alive at once: sweep the stay boundaries, ends
    // before starts on one tick (a stay is [arrival, arrival + stay)).
    let mut edges: Vec<(u64, i32)> = stays
        .iter()
        .flat_map(|(start, end)| [(*start, 1), (*end, -1)])
        .collect();
    edges.sort();
    let mut live = 0i32;
    let mut most = 0i32;
    for (_, delta) in edges {
        live += delta;
        most = most.max(live);
    }
    if most as usize + draw_live > MAX_LIVE_LEVIATHANS {
        return Err(format!(
            "fauna schedule: up to {} leviathans alive at once, more than the {} allowed",
            most as usize + draw_live,
            MAX_LIVE_LEVIATHANS
        ));
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Write;
    use tempfile::NamedTempFile;

    fn minimal_config_toml() -> String {
        r#"
seed = 42
tick_rate = 60
realtime_lock = false
mode = "endurance"
max_ticks = 3600
resources = []
disasters = []

[map]
[[map.zones]]
zone_id = 0
position = { x = 0.0, y = 0.0 }
initial_terrain = "frozen"
initial_thaw_level = 0.0

[[map.zones]]
zone_id = 1
position = { x = 200.0, y = 0.0 }
initial_terrain = "frozen"
initial_thaw_level = 0.0

[[map.routes]]
route_id = 0
zone_a = 0
zone_b = 1
initial_traversable = true
base_traversal_cost = 1.0

[thaw]
thaw_rate = 1.6666666666666667e-05
acceleration = 2.777777777777778e-08
[[thaw.thaw_centers]]
position = { x = 200.0, y = 0.0 }
intensity = 1.0

[outpost]
zone_id = 0
position = { x = 0.0, y = 0.0 }
initial_integrity = 100.0
processing_slots = 2
[outpost.thermal]
initial_buffer = 50.0
buffer_max = 100.0
drain_rate = 0.0016666666666666668
[outpost.power]
initial_buffer = 50.0
buffer_max = 100.0
drain_rate = 0.0016666666666666668
[outpost.biofilter]
initial_buffer = 50.0
buffer_max = 100.0
drain_rate = 0.0016666666666666668

[agents]
count = 4
spawn_zone = 0
initial_energy = 100.0
max_energy = 100.0
energy_regen_rate = 0.008333333333333333
perception_range = 100.0
inventory_slots = 4
[agents.bandwidth]
max = 10
refill_per_tick = 1

[fauna]
grazer_noise_threshold = 5.0
grazer_pack_size_min = 2
grazer_pack_size_max = 6
stalker_stationary_threshold = 60
stalker_biosphere_threshold = 0.6
leviathan_biosphere_threshold = 0.9
leviathan_spawn_chance_per_tick = 0.0001
leviathan_departure_ticks = 300
repel_threshold = 3
repel_window = 120

[corruption]
exposure_threshold = 0.3
base_rate = 0.00016666666666666666
onset_threshold = 10.0
assimilation_rate = 8.333333333333333e-05
decay_rate = 0.0003333333333333333
mimic_ceiling = 0.4
sabotage_ceiling = 0.8
"#
        .to_string()
    }

    #[test]
    fn deposit_interaction_rejects_ambiguous_resource_targets() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/operate_ice_gate_dev.toml");
        let mut config = load_episode_config(&path).unwrap();
        let interaction = &mut config.map.interactions[0];
        interaction.zone_id = 1;
        interaction.position = config.map.zones[1].position;
        interaction.effect = InteractionEffect::DepositResource {
            resource_type: "cryo_crystal".to_string(),
            amount: 1.0,
        };
        config.resources.push(config.resources[0].clone());

        assert!(
            validate_interactions(&config)
                .unwrap_err()
                .contains("deposit must identify exactly one configured resource node")
        );
    }

    #[test]
    fn interaction_config_rejects_a_misspelled_optional_cost() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/operate_ice_gate_dev.toml");
        let source = std::fs::read_to_string(path).unwrap();
        let misspelled = source.replace(
            "interaction_range = 10.0",
            "interaction_range = 10.0\ncost_itme = \"fuel_rod\"",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{misspelled}").unwrap();
        let error = load_episode_config(file.path()).unwrap_err();
        assert!(error.contains("cost_itme"), "{error}");
    }

    #[test]
    fn interaction_research_requirements_must_name_existing_nodes() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/operate_ice_gate_dev.toml");
        let mut config = load_episode_config(&path).unwrap();
        config.tech_tree = Some(crate::tech_tree::TechTreeConfig {
            schema_version: 1,
            nodes: vec![crate::tech_tree::TechNode {
                id: "survey".into(),
                prerequisites: Vec::new(),
                trigger: crate::tech_tree::TechTrigger::Start,
                choice_group: None,
                effect: None,
                effects: Vec::new(),
                hide_effect_until_commit: false,
            }],
        });
        config.map.interactions[0].required_research = vec!["missing_node".into()];
        assert!(
            validate_interactions(&config)
                .unwrap_err()
                .contains("required_research references an unknown tech-tree node")
        );
    }

    #[test]
    fn pollution_cleanup_event_requires_enabled_pollution_valid_zones_and_bounded_amount() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.disasters.push(crate::config::DisasterSchedule {
            id: 17,
            trigger: crate::config::DisasterTrigger::AtTick { tick: 3 },
            effect: crate::config::DisasterEffect::PollutionCleanup {
                zones: vec![1],
                amount: 0.2,
            },
            enabled: true,
        });
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("requires params.extraction_pollution_per_gather")
        );
        config.params.extraction_pollution_per_gather = Some(0.5);
        assert!(validate_config(&config).is_ok());

        if let crate::config::DisasterEffect::PollutionCleanup { amount, .. } =
            &mut config.disasters[0].effect
        {
            *amount = 1.0;
        }
        assert!(validate_config(&config).is_ok());

        if let crate::config::DisasterEffect::PollutionCleanup { zones, .. } =
            &mut config.disasters[0].effect
        {
            *zones = vec![999];
        }
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("references unknown zone 999")
        );
        if let crate::config::DisasterEffect::PollutionCleanup { zones, amount } =
            &mut config.disasters[0].effect
        {
            *zones = vec![1];
            *amount = 1.1;
        }
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("amount must be in (0, 1.0]")
        );
        if let crate::config::DisasterEffect::PollutionCleanup { zones, amount } =
            &mut config.disasters[0].effect
        {
            *zones = vec![1, 1];
            *amount = 0.2;
        }
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("repeats zone 1")
        );
    }

    #[test]
    fn structure_damage_event_requires_existing_unique_zones_and_bounded_fraction() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.disasters.push(crate::config::DisasterSchedule {
            id: 18,
            trigger: crate::config::DisasterTrigger::AtTick { tick: 3 },
            effect: crate::config::DisasterEffect::StructureDamage {
                zones: vec![1],
                damage_fraction: 0.35,
            },
            enabled: true,
        });
        assert!(validate_config(&config).is_ok());

        let invalid = |zones: Vec<u32>, damage_fraction: f32| {
            let mut changed = config.clone();
            changed.disasters[0].effect = crate::config::DisasterEffect::StructureDamage {
                zones,
                damage_fraction,
            };
            validate_config(&changed).unwrap_err()
        };
        assert!(invalid(vec![1, 1], 0.35).contains("repeats zone 1"));
        assert!(invalid(vec![99], 0.35).contains("unknown zone 99"));
        assert!(invalid(vec![1], 0.0).contains("must be in (0, 1]"));
        assert!(invalid(vec![1], 1.01).contains("must be in (0, 1]"));
    }

    #[test]
    fn resource_spread_validates_capacity_threshold_and_interval() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.resources.push(crate::config::ResourceSpawnConfig {
            zone_id: 0,
            resource_type: "xenoflora_sample".to_string(),
            quantity_max: 10.0,
            initial_quantity: Some(0.0),
            quality: 1.0,
            regen_rate: 0.0,
            requires_thaw_level: 0.0,
            degrade_at_thaw_level: None,
            harvest_noise: 0.0,
            recovery_pulse: None,
            weather_regrowth_multiplier: None,
            seasonal_regrowth: None,
            spread: Some(crate::config::ResourceSpreadConfig {
                interval_ticks: 2,
                source_threshold: 5.0,
                amount: 1.0,
                seasonal_multipliers: None,
            }),
        });
        assert!(validate_config(&config).is_ok());

        config.resources[0].quantity_max = f32::NAN;
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("quantity_max")
        );
        config.resources[0].quantity_max = 10.0;
        config.resources[0].initial_quantity = Some(11.0);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("initial_quantity")
        );
        config.resources[0].initial_quantity = Some(0.0);

        config.resources[0].spread.as_mut().unwrap().interval_ticks = 0;
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("spread.interval_ticks")
        );
        config.resources[0].spread.as_mut().unwrap().interval_ticks = 2;

        config.resources[0]
            .spread
            .as_mut()
            .unwrap()
            .source_threshold = 11.0;
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("spread.source_threshold")
        );
        config.resources[0]
            .spread
            .as_mut()
            .unwrap()
            .source_threshold = 5.0;

        config.resources[0].spread.as_mut().unwrap().amount = f32::NAN;
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("spread.amount")
        );

        config.resources[0].spread.as_mut().unwrap().amount = 1.0;
        config.resources[0]
            .spread
            .as_mut()
            .unwrap()
            .seasonal_multipliers = Some(vec![0.0, 1.0]);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("requires world_seasons")
        );
        config.world_seasons = Some(crate::config::WorldSeasonCalendar {
            phases: vec![
                crate::config::WorldSeasonPhase {
                    name: "dormancy".into(),
                    duration_ticks: 3,
                },
                crate::config::WorldSeasonPhase {
                    name: "release".into(),
                    duration_ticks: 3,
                },
            ],
        });
        assert!(validate_config(&config).is_ok());
        config.resources[0]
            .spread
            .as_mut()
            .unwrap()
            .seasonal_multipliers = Some(vec![0.0, 0.5, 1.0]);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("must match the 2 to 8 world_seasons phases")
        );
        config.resources[0]
            .spread
            .as_mut()
            .unwrap()
            .seasonal_multipliers = Some(vec![0.0, 1.0]);
        config.resources[0]
            .spread
            .as_mut()
            .unwrap()
            .seasonal_multipliers
            .as_mut()
            .unwrap()[1] = 5.0;
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("must be between 0 and 4")
        );
        config.resources[0]
            .spread
            .as_mut()
            .unwrap()
            .seasonal_multipliers = None;
        config.world_seasons = None;
        config.resources.push(crate::config::ResourceSpawnConfig {
            zone_id: 0,
            resource_type: "xenoflora_sample".to_string(),
            quantity_max: 10.0,
            initial_quantity: None,
            quality: 1.0,
            regen_rate: 0.0,
            requires_thaw_level: 0.0,
            degrade_at_thaw_level: None,
            harvest_noise: 0.0,
            recovery_pulse: None,
            weather_regrowth_multiplier: None,
            seasonal_regrowth: None,
            spread: None,
        });
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("only one site in zone 0")
        );

        config.resources[0].spread = None;
        assert!(validate_config(&config).is_ok());
    }

    #[test]
    fn test_load_minimal_config() {
        let mut tmpfile = NamedTempFile::new().unwrap();
        write!(tmpfile, "{}", minimal_config_toml()).unwrap();
        let config = load_episode_config(tmpfile.path());
        assert!(config.is_ok(), "config load failed: {:?}", config.err());
        let config = config.unwrap();
        assert_eq!(config.tick_rate, 60.0);
        assert_eq!(config.seed, 42);
        assert_eq!(config.agents.count, 4);
        assert_eq!(config.map.zones.len(), 2);
        assert_eq!(config.map.routes.len(), 1);
        assert!((config.fauna.stalker_speed_multiplier - 1.2).abs() < 1e-6);
        assert_eq!(config.fauna.stalker_pursuit_grace_ticks, 15);
        assert!(config.map.zones.iter().all(|z| z.name.is_none()));
        assert!(config.team_markers.is_none());
        assert_eq!(config.agents.bandwidth.delivery_delay_ticks, 0);
        assert_eq!(config.agents.bandwidth.drop_chance, 0.0);
    }

    #[test]
    fn pollution_regrowth_requires_pollution_and_bounded_penalty() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.params.xenoflora_pollution_regen_penalty = Some(0.5);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("requires extraction_pollution_per_gather")
        );
        config.params.extraction_pollution_per_gather = Some(0.5);
        assert!(validate_config(&config).is_ok());
        for invalid in [0.0, -0.1, 1.1, f32::NAN, f32::INFINITY] {
            config.params.xenoflora_pollution_regen_penalty = Some(invalid);
            assert!(
                validate_config(&config)
                    .unwrap_err()
                    .contains("must be in (0, 1]")
            );
        }
    }

    #[test]
    fn xenoflora_pollution_loss_requires_pollution_and_bounded_fraction() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.params.xenoflora_pollution_loss_per_tick = Some(0.2);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("requires extraction_pollution_per_gather")
        );
        config.params.extraction_pollution_per_gather = Some(0.5);
        assert!(validate_config(&config).is_ok());
        for invalid in [0.0, -0.1, 1.1, f32::NAN, f32::INFINITY] {
            config.params.xenoflora_pollution_loss_per_tick = Some(invalid);
            assert!(
                validate_config(&config)
                    .unwrap_err()
                    .contains("must be in (0, 1]")
            );
        }
    }

    #[test]
    fn processing_pollution_requires_extraction_cleanup_and_bounded_rate() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.params.processing_pollution_per_unit = Some(0.25);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("requires extraction_pollution_per_gather")
        );
        config.params.extraction_pollution_per_gather = Some(0.5);
        assert!(validate_config(&config).is_ok());
        for invalid in [0.0, -0.1, 1.1, f32::NAN, f32::INFINITY] {
            config.params.processing_pollution_per_unit = Some(invalid);
            assert!(
                validate_config(&config)
                    .unwrap_err()
                    .contains("must be in (0, 1]")
            );
        }
    }

    #[test]
    fn pollution_decay_requires_pollution_and_bounded_rate() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.params.extraction_pollution_decay_per_tick = Some(0.25);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("requires extraction_pollution_per_gather")
        );
        config.params.extraction_pollution_per_gather = Some(0.5);
        assert!(validate_config(&config).is_ok());
        for invalid in [0.0, -0.1, 1.1, f32::NAN, f32::INFINITY] {
            config.params.extraction_pollution_decay_per_tick = Some(invalid);
            assert!(
                validate_config(&config)
                    .unwrap_err()
                    .contains("must be in (0, 1]")
            );
        }
    }

    #[test]
    fn pollution_spread_requires_pollution_and_bounded_rate() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.params.extraction_pollution_spread_per_tick = Some(0.25);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("requires extraction_pollution_per_gather")
        );
        config.params.extraction_pollution_per_gather = Some(0.5);
        assert!(validate_config(&config).is_ok());
        for invalid in [0.0, -0.1, 1.1, f32::NAN, f32::INFINITY] {
            config.params.extraction_pollution_spread_per_tick = Some(invalid);
            assert!(
                validate_config(&config)
                    .unwrap_err()
                    .contains("must be in (0, 1]")
            );
        }
    }

    #[test]
    fn pollution_signal_loss_requires_pollution_and_a_bounded_fraction() {
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.params.pollution_signal_loss = Some(0.5);
        assert!(
            validate_config(&config)
                .unwrap_err()
                .contains("requires extraction_pollution_per_gather")
        );
        config.params.extraction_pollution_per_gather = Some(0.5);
        assert!(validate_config(&config).is_ok());
        for invalid in [0.0, -0.1, 1.1, f32::NAN, f32::INFINITY] {
            config.params.pollution_signal_loss = Some(invalid);
            assert!(
                validate_config(&config)
                    .unwrap_err()
                    .contains("must be in (0, 1]")
            );
        }
    }

    #[test]
    fn per_seat_sight_requires_one_bounded_range_per_scientist() {
        let base = minimal_config_toml();
        let with_ranges = |entries: &str| {
            base.replacen(
                "[agents]\ncount = 4",
                &format!("[agents]\ncount = 4\nperception_ranges = {entries}"),
                1,
            )
        };
        for entries in [
            "[20.0]",
            "[0.0, 20.0, 30.0, 40.0]",
            "[20.0, 30.0, 40.0, 10001.0]",
        ] {
            let file = NamedTempFile::new().unwrap();
            std::fs::write(file.path(), with_ranges(entries)).unwrap();
            assert!(
                load_episode_config(file.path()).is_err(),
                "accepted {entries}"
            );
        }
        let file = NamedTempFile::new().unwrap();
        std::fs::write(file.path(), with_ranges("[160.0, 20.0, 50.0, 10000.0]")).unwrap();
        let config = load_episode_config(file.path()).unwrap();
        assert_eq!(config.agents.perception_range(0), 160.0);
        assert_eq!(config.agents.perception_range(1), 20.0);
    }

    #[test]
    fn per_seat_speed_config_requires_one_bounded_value_per_scientist() {
        let base = minimal_config_toml();
        let with_speeds = |entries: &str| {
            base.replacen(
                "[agents]\ncount = 4",
                &format!("[agents]\ncount = 4\nmovement_speed_multipliers = {entries}"),
                1,
            )
        };
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        let good = load(with_speeds("[1.0, 2.0, 0.5, 1.0]")).unwrap();
        assert_eq!(good.agents.movement_speed_multiplier(1), 2.0);
        assert_eq!(good.agents.movement_speed_multiplier(2), 0.5);
        for invalid in ["[1.0, 2.0]", "[1.0, 0.0, 1.0, 1.0]", "[1.0, 4.1, 1.0, 1.0]"] {
            assert!(load(with_speeds(invalid)).is_err(), "accepted {invalid}");
        }
    }

    #[test]
    fn per_seat_gather_speed_requires_one_bounded_value_per_scientist() {
        let base = minimal_config_toml();
        let with_speeds = |entries: &str| {
            base.replacen(
                "[agents]\ncount = 4",
                &format!("[agents]\ncount = 4\ngather_speed_multipliers = {entries}"),
                1,
            )
        };
        let load = |text: String| {
            let file = NamedTempFile::new().unwrap();
            std::fs::write(file.path(), text).unwrap();
            load_episode_config(file.path())
        };
        let legacy = load(base.clone()).unwrap();
        assert_eq!(legacy.agents.gather_duration_for(0, 6), 6);
        let good = load(with_speeds("[1.0, 2.0, 0.5, 4.0]")).unwrap();
        assert_eq!(good.agents.gather_duration_for(0, 6), 6);
        assert_eq!(good.agents.gather_duration_for(1, 6), 3);
        assert_eq!(good.agents.gather_duration_for(2, 6), 12);
        assert_eq!(good.agents.gather_duration_for(3, 2), 1);
        for invalid in ["[1.0, 2.0]", "[1.0, 0.0, 1.0, 1.0]", "[1.0, 4.1, 1.0, 1.0]"] {
            assert!(load(with_speeds(invalid)).is_err(), "accepted {invalid}");
        }
    }

    #[test]
    fn per_seat_process_speed_requires_one_bounded_value_per_scientist() {
        let base = minimal_config_toml();
        let with_speeds = |entries: &str| {
            base.replacen(
                "[agents]\ncount = 4",
                &format!("[agents]\ncount = 4\nprocess_speed_multipliers = {entries}"),
                1,
            )
        };
        let load = |text: String| {
            let file = NamedTempFile::new().unwrap();
            std::fs::write(file.path(), text).unwrap();
            load_episode_config(file.path())
        };
        let legacy = load(base.clone()).unwrap();
        assert_eq!(legacy.agents.process_duration_for(0, 6), 6);
        let good = load(with_speeds("[1.0, 2.0, 0.5, 4.0]")).unwrap();
        assert_eq!(good.agents.process_duration_for(0, 6), 6);
        assert_eq!(good.agents.process_duration_for(1, 6), 3);
        assert_eq!(good.agents.process_duration_for(2, 6), 12);
        assert_eq!(good.agents.process_duration_for(3, 2), 1);
        for invalid in ["[1.0, 2.0]", "[1.0, 0.0, 1.0, 1.0]", "[1.0, 4.1, 1.0, 1.0]"] {
            assert!(load(with_speeds(invalid)).is_err(), "accepted {invalid}");
        }
    }

    #[test]
    fn per_seat_inventory_config_requires_one_bounded_value_per_scientist() {
        let base = minimal_config_toml();
        let with_capacities = |entries: &str| {
            base.replacen(
                "[agents]\ncount = 4",
                &format!("[agents]\ncount = 4\ninventory_slots_by_agent = {entries}"),
                1,
            )
        };
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        let legacy = load(base.clone()).unwrap();
        assert_eq!(
            legacy.agents.inventory_slots_for(0),
            legacy.agents.inventory_slots
        );
        let good = load(with_capacities("[1, 3, 8, 16]")).unwrap();
        assert_eq!(good.agents.inventory_slots_for(0), 1);
        assert_eq!(good.agents.inventory_slots_for(1), 3);
        assert_eq!(good.agents.inventory_slots_for(3), 16);
        for invalid in ["[1, 3]", "[0, 3, 8, 16]", "[1, 3, 8, 17]"] {
            assert!(
                load(with_capacities(invalid)).is_err(),
                "accepted {invalid}"
            );
        }
    }

    #[test]
    fn recipe_unlock_requires_recipe_choice_opt_in() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/tech_choice_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let node = r#"
[[tech_tree.nodes]]
id = "fuel_process"
prerequisites = ["thermal_focus"]
[tech_tree.nodes.trigger]
type = "station_deposit"
item = "heat_cell"
[tech_tree.nodes.effect]
type = "unlock_recipe"
recipe_id = "geothermal_ore_to_fuel_rod"
"#;
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{base}{node}").unwrap();
        assert!(
            load_episode_config(file.path())
                .unwrap_err()
                .contains("requires geothermal_fuel_recipe")
        );
        let enabled = base.replacen(
            "tick_compression = 2.0",
            "tick_compression = 2.0\ngeothermal_fuel_recipe = true",
            1,
        );
        assert_ne!(enabled, base);
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{enabled}{node}").unwrap();
        load_episode_config(file.path()).unwrap();
    }

    #[test]
    fn research_gather_yield_must_name_a_resource_in_the_episode() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/tech_choice_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let node = r#"
[[tech_tree.nodes]]
id = "unknown_resource_bonus"
prerequisites = ["thermal_focus"]
[tech_tree.nodes.trigger]
type = "station_deposit"
item = "heat_cell"
[tech_tree.nodes.effect]
type = "gather_yield_multiplier"
resource_type = "obsidian"
multiplier = 1.5
"#;
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{base}{node}").unwrap();
        assert!(
            load_episode_config(file.path())
                .unwrap_err()
                .contains("unconfigured resource type obsidian")
        );
    }

    #[test]
    fn research_resource_regrowth_must_name_a_resource_in_the_episode() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/tech_choice_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let node = r#"
[[tech_tree.nodes]]
id = "unknown_resource_regrowth"
prerequisites = ["thermal_focus"]
[tech_tree.nodes.trigger]
type = "station_deposit"
item = "heat_cell"
[tech_tree.nodes.effect]
type = "resource_regrowth_multiplier"
resource_type = "obsidian"
multiplier = 1.5
"#;
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{base}{node}").unwrap();
        assert!(
            load_episode_config(file.path())
                .unwrap_err()
                .contains("resource regrowth references unconfigured resource type obsidian")
        );
    }

    #[test]
    fn research_resource_spread_requires_a_matching_spread_site() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/tech_choice_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let node = r#"
[[tech_tree.nodes]]
id = "unknown_resource_spread"
prerequisites = ["thermal_focus"]
[tech_tree.nodes.trigger]
type = "station_deposit"
item = "heat_cell"
[tech_tree.nodes.effect]
type = "resource_spread_multiplier"
resource_type = "xenoflora_sample"
multiplier = 1.5
"#;
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{base}{node}").unwrap();
        assert!(
            load_episode_config(file.path()).unwrap_err().contains(
                "resource spread requires a spread site for resource type xenoflora_sample"
            )
        );
    }

    #[test]
    fn research_scenario_requires_a_real_compatible_goal() {
        let load = |episode: &str, node_ids: &str| {
            let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
                .join(format!("../episodes/{episode}.toml"));
            let base = std::fs::read_to_string(path).unwrap();
            let scenario = base.replacen("mode = \"endurance\"", "mode = \"scenario\"", 1);
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{scenario}\n[[scenario.success_criteria]]\ntype = \"complete_research\"\nnode_ids = {node_ids}\n").unwrap();
            load_episode_config(file.path()).map(|_| ())
        };
        assert!(
            load("level0_1x", "[\"goal\"]")
                .unwrap_err()
                .contains("requires a tech_tree")
        );
        assert!(
            load("tech_choice_dev", "[]")
                .unwrap_err()
                .contains("at least one")
        );
        assert!(
            load("tech_choice_dev", "[\"missing\"]")
                .unwrap_err()
                .contains("unknown node")
        );
        assert!(
            load("tech_choice_dev", "[\"thermal_focus\", \"power_focus\"]")
                .unwrap_err()
                .contains("incompatible choices")
        );
        load("tech_choice_dev", "[\"thermal_focus\"]").unwrap();
    }

    #[test]
    fn delivery_goal_requires_a_positive_depositable_item_quantity() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/deliver_goods_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        load(base.clone()).unwrap();

        for (replacement, expected) in [
            ("quantity = 0", "quantity must be positive"),
            ("item = \"FuelRod\"", "cannot be deposited at the outpost"),
        ] {
            let changed = if replacement.starts_with("item") {
                base.replacen(replacement, "item = \"CryoCrystal\"", 1)
            } else {
                base.replacen("quantity = 1", replacement, 1)
            };
            let error = load(changed).unwrap_err();
            assert!(error.contains(expected), "{error}");
        }
    }

    #[test]
    fn build_structure_goal_requires_a_known_type_and_map_zone() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/build_relay_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        load(base.clone()).unwrap();

        let bad_zone = base.replace(
            "type = \"build_structure\"\nstructure = \"CommRelay\"\nzone_id = 1",
            "type = \"build_structure\"\nstructure = \"CommRelay\"\nzone_id = 99",
        );
        let error = load(bad_zone).unwrap_err();
        assert!(error.contains("must name an existing map zone"), "{error}");

        let bad_structure = base.replace("structure = \"CommRelay\"", "structure = \"Dock\"");
        let error = load(bad_structure).unwrap_err();
        assert!(error.contains("unknown variant `Dock`"), "{error}");
    }

    #[test]
    fn alternate_scenario_goals_validate_and_load() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/alternate_scenario_goals_dev.toml");
        load_episode_config(&path).unwrap();

        let base = std::fs::read_to_string(path).unwrap();
        assert!(base.contains("type = \"complete_research\""));
        let too_few_alternatives = base
            .replace(
                "[[scenario.success_criteria.criteria]]\ntype = \"deliver_item_quantity\"\nitem = \"FuelRod\"\nquantity = 1\n",
                "",
            )
            .replace(
                "[[scenario.success_criteria.criteria]]\ntype = \"complete_research\"\nnode_ids = [\"thermal_focus\"]\n",
                "",
            )
            .replace(
                "[[scenario.success_criteria.criteria]]\ntype = \"complete_research\"\nnode_ids = [\"power_focus\"]\n",
                "",
            );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{too_few_alternatives}").unwrap();
        let error = load_episode_config(file.path()).unwrap_err();
        assert!(error.contains("at least two alternative goals"), "{error}");

        let invalid_zone = base.replace(
            "zone_id = 1\n\n[[scenario.success_criteria.criteria]]",
            "zone_id = 99\n\n[[scenario.success_criteria.criteria]]",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{invalid_zone}").unwrap();
        let error = load_episode_config(file.path()).unwrap_err();
        assert!(error.contains("must name an existing map zone"), "{error}");

        let invalid_research = base.replace(
            "node_ids = [\"power_focus\"]",
            "node_ids = [\"missing_focus\"]",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{invalid_research}").unwrap();
        let error = load_episode_config(file.path()).unwrap_err();
        assert!(error.contains("unknown node missing_focus"), "{error}");
    }

    #[test]
    fn any_of_accepts_every_goal_kind_and_rejects_meaningless_groups() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/alternate_scenario_goals_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        let alternative =
            |body: &str| format!("\n[[scenario.success_criteria.criteria]]\n{body}\n");
        let plague = "\n[[disasters]]\nid = 0\n[disasters.trigger]\ntype = \"at_tick\"\ntick = 100\n[disasters.effect]\ntype = \"plague\"\nresource_type = \"cryo_crystal\"\nzones = [1]\nconvert_to_xenoflora = false\n";

        // Goals that the group used to refuse. The alternatives are appended
        // to the last goal in the file, which is the any_of group.
        let every_kind = [
            "type = \"complete_any_research\"\nnode_ids = [\"thermal_focus\", \"power_focus\"]",
            "type = \"repel_leviathan\"\nmax_ticks = 100",
            "type = \"maintain_throughput\"\nmin_rate = 0.5\nfor_ticks = 60",
            "type = \"maintain_structure_health\"\nstructure = \"CommRelay\"\nzone_id = 1\nmin_health_fraction = 0.5",
            "type = \"recover_from_plague\"\nresource_type = \"cryo_crystal\"\nrecovery_ticks = 60",
        ]
        .map(alternative)
        .concat();
        let config = load(format!("{base}{every_kind}{plague}")).unwrap();
        let crate::config::GameMode::Scenario(scenario) = &config.game_mode else {
            panic!("example episode must be a scenario");
        };
        assert!(matches!(
            &scenario.success_criteria[0],
            crate::config::ScenarioCriterion::AnyOf { criteria } if criteria.len() == 9
        ));

        // A goal inside the group is checked as it is at the top level.
        let error = load(format!(
            "{base}{}",
            alternative("type = \"maintain_structure_health\"\nstructure = \"CommRelay\"\nzone_id = 99\nmin_health_fraction = 0.5")
        ))
        .unwrap_err();
        assert!(
            error.contains("any_of maintain_structure_health zone_id 99"),
            "{error}"
        );

        let error = load(format!(
            "{base}{}",
            alternative("type = \"survive_ticks\"\nticks = 10")
        ))
        .unwrap_err();
        assert!(
            error.contains("any_of cannot contain survive_ticks"),
            "{error}"
        );

        let nested = format!(
            "{}\n[[scenario.success_criteria.criteria.criteria]]\ntype = \"repel_leviathan\"\nmax_ticks = 1\n\n[[scenario.success_criteria.criteria.criteria]]\ntype = \"repel_leviathan\"\nmax_ticks = 2\n",
            alternative("type = \"any_of\"")
        );
        let error = load(format!("{base}{nested}")).unwrap_err();
        assert!(error.contains("cannot contain another any_of"), "{error}");
    }

    #[test]
    fn a_goal_about_an_event_requires_an_episode_that_can_produce_it() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/alternate_scenario_goals_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        let goal = |body: &str| format!("\n[[scenario.success_criteria]]\n{body}\n");
        let recover = goal(
            "type = \"recover_from_plague\"\nresource_type = \"cryo_crystal\"\nrecovery_ticks = 60",
        );
        let plague = |enabled: bool| {
            format!(
                "\n[[disasters]]\nid = 0\nenabled = {enabled}\n[disasters.trigger]\ntype = \"at_tick\"\ntick = 100\n[disasters.effect]\ntype = \"plague\"\nresource_type = \"cryo_crystal\"\nzones = [1]\nconvert_to_xenoflora = false\n"
            )
        };

        // The retired detect_corruption goal measured no detection and is
        // refused like any unknown goal type.
        let retired = goal("type = \"detect_corruption\"\nmax_latency_ticks = 60");
        assert!(load(format!("{base}{retired}")).is_err());

        // The example episode has no disasters.
        let error = load(format!("{base}{recover}")).unwrap_err();
        assert!(
            error.contains(
                "recover_from_plague requires an enabled plague disaster on cryo_crystal"
            ),
            "{error}"
        );
        let error = load(format!("{base}{recover}{}", plague(false))).unwrap_err();
        assert!(
            error.contains("requires an enabled plague disaster"),
            "{error}"
        );
        load(format!("{base}{recover}{}", plague(true))).unwrap();

        // Recovery is measured over 60 ticks of deliveries after the plague,
        // so a shorter budget could never be met.
        let hasty = recover.replace("recovery_ticks = 60", "recovery_ticks = 59");
        let error = load(format!("{base}{hasty}{}", plague(true))).unwrap_err();
        assert!(
            error.contains("recover_from_plague recovery_ticks must be at least 60"),
            "{error}"
        );
    }

    #[test]
    fn end_on_success_defaults_off_and_requires_goals_that_can_be_decided_early() {
        let episodes = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes");
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        let on = |name: &str| {
            let base = std::fs::read_to_string(episodes.join(name)).unwrap();
            let changed = base.replacen("[scenario]\n", "[scenario]\nend_on_success = true\n", 1);
            assert_ne!(changed, base);
            changed
        };
        let scenario = |config: &EpisodeConfig| match &config.game_mode {
            crate::config::GameMode::Scenario(scenario) => scenario.clone(),
            _ => panic!("example episode must be a scenario"),
        };

        let default =
            load_episode_config(&episodes.join("alternate_scenario_goals_dev.toml")).unwrap();
        assert!(!scenario(&default).end_on_success);
        // The wire and file forms are what older readers parse: neither
        // shows the flag while it is off.
        assert!(
            !serde_json::to_string(&scenario(&default))
                .unwrap()
                .contains("end_on_success")
        );

        let enabled = load(on("alternate_scenario_goals_dev.toml")).unwrap();
        assert!(scenario(&enabled).end_on_success);
        assert_ne!(
            crate::snapshot::config_fingerprint(&default),
            crate::snapshot::config_fingerprint(&enabled)
        );

        // A required goal judged only at the deadline can never end early.
        let error = load(on("structure_repair_dev.toml")).unwrap_err();
        assert!(
            error.contains("end_on_success cannot take effect")
                && error.contains("MaintainStructureHealth"),
            "{error}"
        );
        let error = load(on("pollution_cleanup_goal_dev.toml")).unwrap_err();
        assert!(error.contains("CleanZonePollution"), "{error}");
    }

    #[test]
    fn structure_health_goal_requires_a_known_zone_and_fraction() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/structure_repair_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        load(base.clone()).unwrap();

        let bad_zone = base.replace(
            "type = \"maintain_structure_health\"\nstructure = \"CommRelay\"\nzone_id = 1",
            "type = \"maintain_structure_health\"\nstructure = \"CommRelay\"\nzone_id = 99",
        );
        let error = load(bad_zone).unwrap_err();
        assert!(error.contains("must name an existing map zone"), "{error}");

        for value in ["0", "1.1", "nan"] {
            let invalid = base.replace(
                "min_health_fraction = 0.8",
                &format!("min_health_fraction = {value}"),
            );
            let error = load(invalid).unwrap_err();
            assert!(
                error.contains("min_health_fraction must be in (0, 1]"),
                "{error}"
            );
        }
    }

    #[test]
    fn pollution_cleanup_goal_requires_enabled_pollution_and_valid_target() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/pollution_cleanup_goal_dev.toml");
        let base = std::fs::read_to_string(path).unwrap();
        let load = |text: String| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };
        load(base.clone()).unwrap();

        let disabled = base.replace("extraction_pollution_per_gather = 0.5\n", "");
        let error = load(disabled).unwrap_err();
        assert!(error.contains("requires params.extraction_pollution_per_gather"));

        let bad_zone = base.replace(
            "type = \"clean_zone_pollution\"\nzone_id = 0",
            "type = \"clean_zone_pollution\"\nzone_id = 99",
        );
        let error = load(bad_zone).unwrap_err();
        assert!(error.contains("must name an existing map zone"), "{error}");

        let bad_level = base.replace("max_level = 0.25", "max_level = 1.1");
        let error = load(bad_level).unwrap_err();
        assert!(error.contains("max_level must be in [0, 1]"), "{error}");
    }

    #[test]
    fn raw_cache_capacity_is_opt_in_and_bounded() {
        let base = minimal_config_toml();
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{base}").unwrap();
        assert_eq!(
            load_episode_config(file.path())
                .unwrap()
                .outpost
                .raw_cache_slots,
            0
        );

        for (slots, valid) in [(1, true), (16, true), (17, false)] {
            let mut file = NamedTempFile::new().unwrap();
            write!(
                file,
                "{}",
                base.replace(
                    "processing_slots = 2",
                    &format!("processing_slots = 2\nraw_cache_slots = {slots}")
                )
            )
            .unwrap();
            assert_eq!(load_episode_config(file.path()).is_ok(), valid);
        }
    }

    #[test]
    fn route_storms_are_bounded_non_overlapping_and_tick_aligned() {
        let base = minimal_config_toml();
        let storm = base.replace(
            "[thaw]",
            "[[map.route_storms]]\nroute_ids = [0]\nstart_tick = 2\nend_tick = 5\nslowdown_multiplier = 2.0\n\n[thaw]",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{storm}").unwrap();
        let config = load_episode_config(file.path()).unwrap();
        assert_eq!(config.map.active_route_storm(0, 1), None);
        assert_eq!(config.map.active_route_storm(0, 2), Some((0.5, 5)));
        assert_eq!(config.map.active_route_storm(0, 4), Some((0.5, 5)));
        assert_eq!(config.map.active_route_storm(0, 5), None);

        for (field, value, expected) in [
            ("route_ids", "[]", "route_ids must not be empty"),
            ("route_ids", "[99]", "unknown route 99"),
            ("start_tick", "0", "start_tick > 0"),
            ("end_tick", "2", "end_tick > start_tick"),
            ("slowdown_multiplier", "1.0", "slowdown_multiplier must be"),
            ("slowdown_multiplier", "4.1", "slowdown_multiplier must be"),
        ] {
            let changed = storm.replacen(
                &format!(
                    "{field} = {}",
                    match field {
                        "route_ids" => "[0]",
                        "start_tick" => "2",
                        "end_tick" => "5",
                        _ => "2.0",
                    }
                ),
                &format!("{field} = {value}"),
                1,
            );
            let mut invalid = NamedTempFile::new().unwrap();
            write!(invalid, "{changed}").unwrap();
            assert!(
                load_episode_config(invalid.path())
                    .unwrap_err()
                    .contains(expected),
                "{field} = {value} should be rejected"
            );
        }

        let overlapping = storm.replace(
            "[thaw]",
            "[[map.route_storms]]\nroute_ids = [0]\nstart_tick = 4\nend_tick = 7\nslowdown_multiplier = 3.0\n\n[thaw]",
        );
        let mut invalid = NamedTempFile::new().unwrap();
        write!(invalid, "{overlapping}").unwrap();
        assert!(
            load_episode_config(invalid.path())
                .unwrap_err()
                .contains("overlaps another slowdown on route 0")
        );
    }

    #[test]
    fn route_event_effect_must_reference_an_existing_route() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/research_route_unlock_dev.toml");
        let mut config = load_episode_config(&path).unwrap();
        validate_config(&config).unwrap();

        let crate::config::DisasterEffect::SetRouteOpen { route_id, .. } =
            &mut config.disasters[0].effect
        else {
            panic!("episode should demonstrate a route event effect");
        };
        *route_id = 99;
        let error = validate_config(&config).unwrap_err();
        assert!(error.contains("references unknown route 99"), "{error}");

        let mut ambiguous = load_episode_config(&path).unwrap();
        let duplicate = ambiguous
            .map
            .routes
            .iter()
            .find(|route| route.route_id == 4)
            .unwrap()
            .clone();
        ambiguous.map.routes.push(duplicate);
        let error = validate_config(&ambiguous).unwrap_err();
        assert!(
            error.contains("route_id 4 must identify one map route"),
            "{error}"
        );
    }

    #[test]
    fn weather_events_compose_effects_and_use_half_open_ticks() {
        let base = minimal_config_toml();
        let events = base.replace(
            "[thaw]",
            "[weather]\n[[weather.events]]\nstart_tick = 2\nend_tick = 5\nenergy_regen_multiplier = 0.5\nresource_regrowth_multiplier = 1.5\ncomm_range_multiplier = 0.5\nenergy_drain_per_tick = 1.25\nthaw_delta_per_tick = 0.1\n\n[[weather.events]]\nstart_tick = 3\nend_tick = 4\nenergy_regen_multiplier = 0.5\ncomm_range_multiplier = 0.5\n\n[thaw]",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{events}").unwrap();
        let config = load_episode_config(file.path()).unwrap();
        let weather = config.weather.as_ref().unwrap();
        assert!(!weather.weather_active_in_zone(1, 0, 0));
        assert_eq!(weather.energy_regen_multiplier_in_zone(1, 0, 0), 1.0);
        assert!(weather.weather_active_in_zone(2, 0, 0));
        assert_eq!(weather.energy_regen_multiplier_in_zone(2, 0, 0), 0.5);
        assert_eq!(
            weather.resource_regrowth_multiplier_in_zone(2, 0, 0),
            Some(1.5)
        );
        assert_eq!(weather.comm_range_multiplier_in_zone(2, 0, 0), 0.5);
        assert_eq!(weather.comm_range_multiplier_in_zone(3, 0, 0), 0.25);
        assert_eq!(weather.energy_regen_multiplier_in_zone(3, 0, 0), 0.25);
        assert_eq!(weather.energy_drain_per_tick_in_zone(2, 0, 0), 1.25);
        assert_eq!(weather.energy_drain_per_tick_in_zone(3, 0, 0), 1.25);
        assert_eq!(weather.thaw_delta_per_tick_in_zone(2, 0, 0), 0.1);
        assert_eq!(weather.thaw_delta_per_tick_in_zone(2, 1, 0), 0.0);
        assert_eq!(weather.energy_regen_multiplier_in_zone(2, 1, 0), 1.0);
        assert!(weather.weather_active_in_zone(4, 0, 0));
        assert!(!weather.weather_active_in_zone(5, 0, 0));
        assert_eq!(weather.energy_regen_multiplier_in_zone(5, 0, 0), 1.0);
        assert_eq!(weather.energy_drain_per_tick_in_zone(5, 0, 0), 0.0);

        for (field, value, expected) in [
            ("end_tick", "2", "end_tick greater than start_tick"),
            (
                "resource_regrowth_multiplier",
                "4.1",
                "resource_regrowth_multiplier has an invalid multiplier",
            ),
            (
                "comm_range_multiplier",
                "4.1",
                "comm_range_multiplier has an invalid multiplier",
            ),
            (
                "energy_regen_multiplier",
                "4.1",
                "energy_regen_multiplier has an invalid multiplier",
            ),
            (
                "energy_regen_multiplier",
                "-0.1",
                "energy_regen_multiplier has an invalid multiplier",
            ),
            (
                "energy_drain_per_tick",
                "101",
                "energy_drain_per_tick must be between 0 and 100",
            ),
            (
                "thaw_delta_per_tick",
                "0.251",
                "thaw_delta_per_tick must be non-zero and between -0.25 and 0.25",
            ),
        ] {
            let changed = events.replacen(
                &format!(
                    "{field} = {}",
                    match field {
                        "end_tick" => "5",
                        "resource_regrowth_multiplier" => "1.5",
                        "energy_drain_per_tick" => "1.25",
                        "thaw_delta_per_tick" => "0.1",
                        _ => "0.5",
                    }
                ),
                &format!("{field} = {value}"),
                1,
            );
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{changed}").unwrap();
            let error = load_episode_config(file.path()).unwrap_err();
            assert!(error.contains(expected), "{error}");
        }

        let no_effect = events.replace(
            "energy_regen_multiplier = 0.5\nresource_regrowth_multiplier = 1.5\ncomm_range_multiplier = 0.5\nenergy_drain_per_tick = 1.25\nthaw_delta_per_tick = 0.1",
            "# no effects configured",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{no_effect}").unwrap();
        assert!(
            load_episode_config(file.path())
                .unwrap_err()
                .contains("must configure at least one effect")
        );

        let unknown_zone = events.replace(
            "energy_regen_multiplier = 0.5",
            "energy_regen_multiplier = 0.5\nzone_id = 99",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{unknown_zone}").unwrap();
        assert!(
            load_episode_config(file.path())
                .unwrap_err()
                .contains("references unknown zone 99")
        );

        let route_event = events.replace(
            "resource_regrowth_multiplier = 1.5",
            "resource_regrowth_multiplier = 1.5\nroute_ids = [0]\ntravel_speed_multiplier = 1.5",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{route_event}").unwrap();
        let config = load_episode_config(file.path()).unwrap();
        assert_eq!(
            config.weather.as_ref().unwrap().route_effect(0, 2),
            Some((1.5, 5))
        );

        let missing_route = route_event.replace("route_ids = [0]", "route_ids = [99]");
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{missing_route}").unwrap();
        assert!(
            load_episode_config(file.path())
                .unwrap_err()
                .contains("references unknown route 99")
        );

        let route_only = base.replace(
            "[thaw]",
            "[weather]\n[[weather.events]]\nstart_tick = 2\nend_tick = 5\nroute_ids = [0]\ntravel_speed_multiplier = 1.5\n\n[thaw]",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{route_only}").unwrap();
        let config = load_episode_config(file.path()).unwrap();
        let weather = config.weather.as_ref().unwrap();
        assert_eq!(weather.route_effect(0, 2), Some((1.5, 5)));
        assert!(!weather.weather_active_in_zone(2, config.outpost.zone_id, config.outpost.zone_id));
    }

    #[test]
    fn cold_sensitive_resource_regrowth_requires_a_valid_continuous_rate() {
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/cold_snap_dev.toml");
        let valid = load_episode_config(&path).unwrap();
        assert_eq!(valid.resources[1].weather_regrowth_multiplier, Some(0.2));

        for multiplier in [f32::NAN, -0.1, 4.1] {
            let mut invalid = valid.clone();
            invalid.resources[1].weather_regrowth_multiplier = Some(multiplier);
            assert!(
                validate_config(&invalid)
                    .unwrap_err()
                    .contains("weather_regrowth_multiplier must be between 0 and 4")
            );
        }

        let mut no_continuous_growth = valid;
        no_continuous_growth.resources[1].regen_rate = 0.0;
        assert!(
            validate_config(&no_continuous_growth)
                .unwrap_err()
                .contains("requires positive continuous regen_rate")
        );
    }

    #[test]
    fn weather_pollution_changes_are_bounded_and_require_enabled_pollution() {
        let path = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/weather_cleaned_ecology_dev.toml");
        let valid = load_episode_config(&path).unwrap();
        let weather = valid.weather.as_ref().unwrap();
        assert_eq!(weather.pollution_delta_per_tick_in_zone(4, 0, 0), 0.0);
        assert_eq!(weather.pollution_delta_per_tick_in_zone(5, 0, 0), -0.1);
        assert_eq!(weather.pollution_delta_per_tick_in_zone(12, 0, 0), 0.0);
        assert_eq!(weather.pollution_delta_per_tick_in_zone(5, 1, 0), 0.0);

        let mut storm = valid.clone();
        storm.weather.as_mut().unwrap().events[0].pollution_delta_per_tick = Some(0.2);
        validate_config(&storm).unwrap();
        assert_eq!(
            storm
                .weather
                .as_ref()
                .unwrap()
                .pollution_delta_per_tick_in_zone(5, 0, 0),
            0.2
        );

        for delta in [0.0, f32::NAN, -0.251, 0.251] {
            let mut invalid = valid.clone();
            invalid.weather.as_mut().unwrap().events[0].pollution_delta_per_tick = Some(delta);
            assert!(
                validate_config(&invalid).unwrap_err().contains(
                    "pollution_delta_per_tick must be non-zero and between -0.25 and 0.25"
                )
            );
        }

        let mut pollution_disabled = valid.clone();
        pollution_disabled.params.extraction_pollution_per_gather = None;
        assert!(
            validate_config(&pollution_disabled).unwrap_err().contains(
                "pollution_delta_per_tick requires params.extraction_pollution_per_gather"
            )
        );

        let mut unknown_zone = valid;
        unknown_zone.weather.as_mut().unwrap().events[0].zone_id = Some(99);
        assert!(
            validate_config(&unknown_zone)
                .unwrap_err()
                .contains("references unknown zone 99")
        );
    }

    #[test]
    fn raw_cache_spoilage_requires_positive_interval_and_cache() {
        let base = minimal_config_toml();
        let load = |slots: Option<u32>, interval: u64| {
            let mut fields = format!("raw_cache_spoilage_ticks = {interval}");
            if let Some(slots) = slots {
                fields.push_str(&format!("\nraw_cache_slots = {slots}"));
            }
            let toml = base.replace(
                "processing_slots = 2",
                &format!("processing_slots = 2\n{fields}"),
            );
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{toml}").unwrap();
            load_episode_config(file.path())
        };
        assert!(load(Some(1), 3).is_ok());
        assert!(load(Some(1), 0).is_err());
        assert!(load(None, 3).is_err());
    }

    #[test]
    fn per_item_cache_spoilage_overrides_global_interval() {
        let base = minimal_config_toml();
        let toml = base.replace(
            "processing_slots = 2",
            "processing_slots = 2\nraw_cache_slots = 2\nraw_cache_spoilage_ticks = 8\nraw_cache_spoilage_by_item = { GeothermalOre = 3 }",
        );
        let mut file = NamedTempFile::new().unwrap();
        write!(file, "{toml}").unwrap();
        let config = load_episode_config(file.path()).unwrap();
        assert_eq!(config.outpost.raw_cache_spoilage_ticks, Some(8));
        assert_eq!(
            config
                .outpost
                .raw_cache_spoilage_by_item
                .get(&crate::ecs::components::ItemType::GeothermalOre),
            Some(&3)
        );
    }

    #[test]
    fn per_item_cache_spoilage_rejects_invalid_entries() {
        let base = minimal_config_toml();
        let load = |slots: Option<u32>, entry: &str| {
            let mut fields = format!("raw_cache_spoilage_by_item = {{ {entry} }}");
            if let Some(slots) = slots {
                fields.push_str(&format!("\nraw_cache_slots = {slots}"));
            }
            let toml = base.replace(
                "processing_slots = 2",
                &format!("processing_slots = 2\n{fields}"),
            );
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{toml}").unwrap();
            load_episode_config(file.path())
        };
        assert!(load(Some(1), "XenofloraSample = 2").is_ok());
        assert!(load(Some(1), "GeothermalOre = 0").is_err());
        assert!(load(Some(1), "FuelRod = 2").is_err());
        assert!(load(None, "CryoCrystal = 2").is_err());
    }

    #[test]
    fn raw_cache_unit_limit_requires_positive_capacity_and_slots() {
        let base = minimal_config_toml();
        let load = |slots: Option<u32>, units: u32| {
            let mut fields = format!("raw_cache_unit_capacity = {units}");
            if let Some(slots) = slots {
                fields.push_str(&format!("\nraw_cache_slots = {slots}"));
            }
            let toml = base.replace(
                "processing_slots = 2",
                &format!("processing_slots = 2\n{fields}"),
            );
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{toml}").unwrap();
            load_episode_config(file.path())
        };
        assert_eq!(
            load(Some(2), 3).unwrap().outpost.raw_cache_unit_capacity,
            Some(3)
        );
        assert!(load(Some(2), 0).is_err());
        assert!(load(None, 3).is_err());
    }

    #[test]
    fn message_transport_delay_is_bounded() {
        let load = |delay: u32| {
            let toml = minimal_config_toml().replacen(
                "refill_per_tick = 1\n",
                &format!("refill_per_tick = 1\ndelivery_delay_ticks = {delay}\n"),
                1,
            );
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{toml}").unwrap();
            load_episode_config(file.path())
        };
        let config = load(2).unwrap();
        assert_eq!(config.agents.bandwidth.delivery_delay_ticks, 2);
        let info = crate::net::protocol::registration_response_from_config(&config).episode;
        assert_eq!(info.bandwidth_budget.delivery_delay_ticks, 2);
        assert_eq!(
            load(120).unwrap().agents.bandwidth.delivery_delay_ticks,
            120
        );
        assert!(load(121).unwrap_err().contains("at most 120"));
    }

    #[test]
    fn message_drop_chance_is_bounded_and_visible() {
        let load = |chance: &str| {
            let toml = minimal_config_toml().replacen(
                "refill_per_tick = 1\n",
                &format!("refill_per_tick = 1\ndrop_chance = {chance}\n"),
                1,
            );
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{toml}").unwrap();
            load_episode_config(file.path())
        };
        let config = load("0.25").unwrap();
        assert_eq!(config.agents.bandwidth.drop_chance, 0.25);
        let info = crate::net::protocol::registration_response_from_config(&config).episode;
        assert_eq!(info.bandwidth_budget.drop_chance, 0.25);
        assert!(load("1.0").is_ok());
        assert!(load("-0.01").is_err());
        assert!(load("1.01").is_err());
        assert!(load("nan").is_err());
    }

    #[test]
    fn message_range_limit_is_positive_and_visible() {
        let load = |limit: &str| {
            let toml = minimal_config_toml().replacen(
                "refill_per_tick = 1\n",
                &format!("refill_per_tick = 1\nrange_limit = {limit}\n"),
                1,
            );
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{toml}").unwrap();
            load_episode_config(file.path())
        };
        let config = load("30.0").unwrap();
        assert_eq!(config.agents.bandwidth.range_limit, Some(30.0));
        let info = crate::net::protocol::registration_response_from_config(&config).episode;
        assert_eq!(info.bandwidth_budget.range_limit, Some(30.0));
        assert!(load("0.0").is_err());
        assert!(load("-1.0").is_err());
        assert!(load("nan").is_err());
        assert!(load("inf").is_err());
    }

    #[test]
    fn message_payload_corruption_chance_is_bounded_and_visible() {
        let load = |chance: &str| {
            let toml = minimal_config_toml().replacen(
                "refill_per_tick = 1\n",
                &format!("refill_per_tick = 1\npayload_corruption_chance = {chance}\n"),
                1,
            );
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{toml}").unwrap();
            load_episode_config(file.path())
        };
        let config = load("0.25").unwrap();
        assert_eq!(config.agents.bandwidth.payload_corruption_chance, 0.25);
        let info = crate::net::protocol::registration_response_from_config(&config).episode;
        assert_eq!(info.bandwidth_budget.payload_corruption_chance, 0.25);
        assert!(load("0.0").is_ok());
        assert!(load("1.0").is_ok());
        assert!(load("-0.01").is_err());
        assert!(load("1.01").is_err());
        assert!(load("nan").is_err());
    }

    #[test]
    fn team_markers_require_positive_ttl_and_known_fields() {
        let load = |suffix: &str| {
            let mut tmpfile = NamedTempFile::new().unwrap();
            write!(tmpfile, "{}{suffix}", minimal_config_toml()).unwrap();
            load_episode_config(tmpfile.path())
        };
        let enabled = load("\n[team_markers]\nttl_ticks = 4\n").unwrap();
        assert_eq!(enabled.team_markers.unwrap().ttl_ticks, 4);
        assert!(load("\n[team_markers]\nttl_ticks = 0\n").is_err());
        assert!(load("\n[team_markers]\nttl_ticks = 4\nextra = true\n").is_err());
    }

    #[test]
    fn shared_routes_require_positive_lifetime_and_bounded_capacity() {
        let load = |ttl: u64, capacity: u32| {
            let mut file = NamedTempFile::new().unwrap();
            write!(
                file,
                "{}\n[shared_routes]\nttl_ticks = {ttl}\nmax_entries = {capacity}\n",
                minimal_config_toml()
            )
            .unwrap();
            load_episode_config(file.path())
        };
        assert!(load(4, 1).is_ok());
        assert!(load(0, 1).is_err());
        assert!(load(4, 0).is_err());
        assert!(load(4, 33).is_err());
    }

    #[test]
    fn carried_raw_decay_requires_positive_interval() {
        let load = |interval: u64| {
            let mut tmpfile = NamedTempFile::new().unwrap();
            write!(
                tmpfile,
                "{}\n[params]\n{}carried_raw_decay_ticks = {interval}\n",
                minimal_config_toml(),
                toml::to_string(&crate::config::GameParams::default()).unwrap()
            )
            .unwrap();
            load_episode_config(tmpfile.path())
        };
        assert_eq!(load(3).unwrap().params.carried_raw_decay_ticks, Some(3));
        assert!(load(0).unwrap_err().contains("must be positive"));
    }

    #[test]
    fn zone_names_load_and_reach_episode_info() {
        let toml = minimal_config_toml().replacen(
            "zone_id = 1\n",
            "zone_id = 1\nname = \"Ridge Vent\"\n",
            1,
        );
        let mut tmpfile = NamedTempFile::new().unwrap();
        write!(tmpfile, "{toml}").unwrap();
        let config = load_episode_config(tmpfile.path()).unwrap();
        assert_eq!(config.map.zones[0].name, None);
        assert_eq!(config.map.zones[1].name.as_deref(), Some("Ridge Vent"));
        let info = crate::net::protocol::registration_response_from_config(&config).episode;
        assert_eq!(info.zones[1].name.as_deref(), Some("Ridge Vent"));
    }

    #[test]
    fn test_load_standard_toml() {
        let path =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/old/standard.toml");
        if !path.exists() {
            return;
        }
        let config = load_episode_config(&path);
        assert!(config.is_ok(), "standard.toml failed: {:?}", config.err());
        let config = config.unwrap();
        assert_eq!(config.map.zones.len(), 5);
        assert_eq!(config.map.routes.len(), 6);
        assert_eq!(config.agents.count, 4);
        assert_eq!(config.resources.len(), 5);
        assert_eq!(config.disasters.len(), 3);
    }

    #[test]
    fn resource_recovery_pulse_requires_valid_interval_amount_and_zero_continuous_rate() {
        let path =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/level0_1x.toml");
        let source = std::fs::read_to_string(path).unwrap();
        let load = |line: &str| {
            let mut file = NamedTempFile::new().unwrap();
            let changed = source.replacen("regen_rate = 0.003\n", line, 1);
            write!(file, "{changed}").unwrap();
            load_episode_config(file.path())
        };
        let valid =
            load("regen_rate = 0.0\nrecovery_pulse = { interval_ticks = 4, amount = 5.0 }\n")
                .unwrap();
        let pulse = valid.resources[0].recovery_pulse.unwrap();
        assert_eq!(pulse.interval_ticks, 4);
        assert_eq!(pulse.amount, 5.0);
        for line in [
            "regen_rate = 0.003\nrecovery_pulse = { interval_ticks = 4, amount = 5.0 }\n",
            "regen_rate = 0.0\nrecovery_pulse = { interval_ticks = 0, amount = 5.0 }\n",
            "regen_rate = 0.0\nrecovery_pulse = { interval_ticks = 4, amount = 0.0 }\n",
        ] {
            assert!(load(line).is_err(), "accepted {line}");
        }
    }

    #[test]
    fn seasonal_regrowth_requires_valid_period_and_rates() {
        let path =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/level0_1x.toml");
        let source = std::fs::read_to_string(path).unwrap();
        let load = |line: &str| {
            let mut file = NamedTempFile::new().unwrap();
            let changed = source.replacen("regen_rate = 0.003\n", line, 1);
            write!(file, "{changed}").unwrap();
            load_episode_config(file.path())
        };
        let valid = load(
            "regen_rate = 0.003\nseasonal_regrowth = { period_ticks = 2, multipliers = [0.0, 2.0] }\n",
        )
        .unwrap();
        assert_eq!(
            valid.resources[0]
                .seasonal_regrowth
                .as_ref()
                .unwrap()
                .multipliers,
            vec![0.0, 2.0]
        );
        for line in [
            "regen_rate = 0.003\nseasonal_regrowth = { period_ticks = 0, multipliers = [0.0, 2.0] }\n",
            "regen_rate = 0.0\nseasonal_regrowth = { period_ticks = 2, multipliers = [0.0, 2.0] }\n",
            "regen_rate = 0.003\nseasonal_regrowth = { period_ticks = 2, multipliers = [0.0, 0.0] }\n",
            "regen_rate = 0.003\nseasonal_regrowth = { period_ticks = 2, multipliers = [-1.0, 2.0] }\n",
            "regen_rate = 0.003\nseasonal_regrowth = { period_ticks = 2, multipliers = [0.0, 1e40] }\n",
            "regen_rate = 0.003\nseasonal_regrowth = { period_ticks = 2, multipliers = [1.0] }\n",
            "regen_rate = 0.003\nseasonal_regrowth = { period_ticks = 2, multipliers = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0] }\n",
            "regen_rate = 0.0\nrecovery_pulse = { interval_ticks = 4, amount = 5.0 }\nseasonal_regrowth = { period_ticks = 2, multipliers = [0.0, 2.0] }\n",
        ] {
            assert!(load(line).is_err(), "accepted {line}");
        }

        let four_seasons = load(
            "regen_rate = 0.003\nseasonal_regrowth = { period_ticks = 2, multipliers = [0.0, 0.5, 1.5, 0.25] }\n",
        )
        .unwrap();
        let seasons = four_seasons.resources[0]
            .seasonal_regrowth
            .as_ref()
            .unwrap();
        assert_eq!(seasons.multiplier_at(1, None), 0.0);
        assert_eq!(seasons.multiplier_at(2, None), 0.0);
        assert_eq!(seasons.multiplier_at(3, None), 0.5);
        assert_eq!(seasons.multiplier_at(5, None), 1.5);
        assert_eq!(seasons.multiplier_at(7, None), 0.25);
        assert_eq!(seasons.multiplier_at(9, None), 0.0);
    }

    #[test]
    fn four_seasons_example_loads_as_a_short_objective_free_episode() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/four_seasons_dev.toml");
        let config = load_episode_config(&path).unwrap();
        assert!(matches!(
            config.game_mode,
            crate::config::GameMode::Endurance
        ));
        assert_eq!(config.max_ticks, Some(240));
        let xenoflora = config
            .resources
            .iter()
            .find(|resource| resource.zone_id == 1 && resource.resource_type == "xenoflora_sample")
            .unwrap();
        let seasons = xenoflora.seasonal_regrowth.as_ref().unwrap();
        assert_eq!(seasons.period_ticks, Some(15));
        assert_eq!(seasons.multipliers, [0.0, 0.5, 1.5, 0.25]);
    }

    #[test]
    fn shared_season_example_uses_named_uneven_phases_for_each_site() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/shared_seasons_dev.toml");
        let config = load_episode_config(&path).unwrap();
        let calendar = config.world_seasons.as_ref().unwrap();
        assert_eq!(
            calendar
                .phases
                .iter()
                .map(|phase| (phase.name.as_str(), phase.duration_ticks))
                .collect::<Vec<_>>(),
            [
                ("dormancy", 10),
                ("recovery", 15),
                ("peak_growth", 20),
                ("slowdown", 5)
            ]
        );
        let xenoflora = config
            .resources
            .iter()
            .find(|resource| resource.resource_type == "xenoflora_sample")
            .unwrap();
        let cryo_crystal = config
            .resources
            .iter()
            .find(|resource| resource.resource_type == "cryo_crystal")
            .unwrap();
        let xeno_cycle = xenoflora.seasonal_regrowth.as_ref().unwrap();
        let crystal_cycle = cryo_crystal.seasonal_regrowth.as_ref().unwrap();
        assert_eq!(xeno_cycle.calendar.as_deref(), Some("world"));
        assert_eq!(crystal_cycle.calendar.as_deref(), Some("world"));
        for (tick, phase, xeno_rate, crystal_rate) in [
            (1, 0, 0.0, 1.2),
            (10, 0, 0.0, 1.2),
            (11, 1, 0.5, 0.8),
            (26, 2, 1.5, 0.1),
            (46, 3, 0.25, 0.4),
            (51, 0, 0.0, 1.2),
        ] {
            assert_eq!(calendar.phase_index_at(tick), phase);
            assert_eq!(xeno_cycle.multiplier_at(tick, Some(calendar)), xeno_rate);
            assert_eq!(
                crystal_cycle.multiplier_at(tick, Some(calendar)),
                crystal_rate
            );
        }

        let mut missing_calendar = config.clone();
        missing_calendar.world_seasons = None;
        assert!(validate_config(&missing_calendar).is_err());
        let mut mismatched_response = config.clone();
        mismatched_response.resources[0]
            .seasonal_regrowth
            .as_mut()
            .unwrap()
            .multipliers
            .pop();
        assert!(validate_config(&mismatched_response).is_err());
        let mut duplicate_phase = config.clone();
        duplicate_phase.world_seasons.as_mut().unwrap().phases[1].name = "dormancy".into();
        assert!(validate_config(&duplicate_phase).is_err());
        let mut zero_length = config;
        zero_length.world_seasons.as_mut().unwrap().phases[2].duration_ticks = 0;
        assert!(validate_config(&zero_length).is_err());
    }

    fn load_episode_or_skip(filename: &str) -> Option<crate::config::EpisodeConfig> {
        // C11 (p4_design.md section 2.8): these configs live in
        // episodes/old/, and the path is anchored at the crate so the test
        // does not depend on the working directory.
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/old")
            .join(filename);
        if !path.exists() {
            return None;
        }
        let config = load_episode_config(&path);
        assert!(config.is_ok(), "{} failed: {:?}", filename, config.err());
        Some(config.unwrap())
    }

    #[test]
    fn test_load_baseline_toml() {
        if let Some(config) = load_episode_or_skip("baseline.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Endurance
            ));
            assert!(config.disasters.is_empty());
            assert_eq!(config.agents.count, 4);
        }
    }

    #[test]
    fn test_load_single_plague_toml() {
        if let Some(config) = load_episode_or_skip("single_plague.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Endurance
            ));
            assert_eq!(config.disasters.len(), 1);
        }
    }

    #[test]
    fn test_load_flood_cascade_toml() {
        if let Some(config) = load_episode_or_skip("flood_cascade.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Endurance
            ));
            assert_eq!(config.disasters.len(), 3);
        }
    }

    #[test]
    fn test_load_corruption_onset_toml() {
        if let Some(config) = load_episode_or_skip("corruption_onset.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Scenario(_)
            ));
            assert_eq!(config.agents.spawn_zone, 1);
        }
    }

    #[test]
    fn test_load_late_game_crisis_toml() {
        if let Some(config) = load_episode_or_skip("late_game_crisis.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Endurance
            ));
            // Starts at high thaw
            let zone1 = config.map.zones.iter().find(|z| z.zone_id == 1).unwrap();
            assert!(zone1.initial_thaw_level >= 0.6);
        }
    }

    #[test]
    fn test_load_full_gauntlet_toml() {
        if let Some(config) = load_episode_or_skip("full_gauntlet.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Endurance
            ));
            assert!(config.disasters.len() >= 5);
        }
    }

    #[test]
    fn test_load_trust_inference_toml() {
        if let Some(config) = load_episode_or_skip("trust_inference.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Scenario(_)
            ));
            assert_eq!(config.agents.count, 4);
            assert_eq!(config.agents.spawn_zone, 1);
        }
    }

    #[test]
    fn test_load_validation_toml() {
        if let Some(config) = load_episode_or_skip("validation.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Endurance
            ));
            assert_eq!(config.seed, 12345);
            assert_eq!(config.max_ticks, Some(3000));
            assert_eq!(config.map.zones.len(), 3);
            assert_eq!(config.map.routes.len(), 3);
            assert_eq!(config.agents.count, 2);
            assert_eq!(config.resources.len(), 4);
            assert!(config.disasters.is_empty());
        }
    }

    #[test]
    fn test_load_validation_extraction_toml() {
        if let Some(config) = load_episode_or_skip("validation_extraction.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Extraction(_)
            ));
            assert_eq!(config.max_ticks, Some(600));
            assert_eq!(config.map.zones.len(), 3);
        }
    }

    #[test]
    fn test_load_validation_drain_toml() {
        if let Some(config) = load_episode_or_skip("validation_drain.toml") {
            assert!(matches!(
                config.game_mode,
                crate::config::GameMode::Endurance
            ));
            assert_eq!(config.max_ticks, Some(10000));
            // These assertions went stale while the test skipped (C11); they
            // now state the config as committed.
            assert!((config.outpost.thermal.drain_rate - 0.0025).abs() < 1e-6);
            assert!((config.outpost.power.drain_rate - 0.002).abs() < 1e-6);
            assert!((config.outpost.biofilter.drain_rate - 0.0015).abs() < 1e-6);
            assert_eq!(config.outpost.thermal.initial_buffer, 14.0);
        }
    }

    // -- The fauna schedule (P3 WP1) --

    /// The minimal config with `fauna` appended to its `[fauna]` table.
    fn load_with_fauna(fauna: &str) -> Result<EpisodeConfig, String> {
        let toml = minimal_config_toml().replacen(
            "repel_window = 120\n",
            &format!("repel_window = 120\n{fauna}\n"),
            1,
        );
        let mut tmpfile = NamedTempFile::new().unwrap();
        write!(tmpfile, "{toml}").unwrap();
        load_episode_config(tmpfile.path())
    }

    fn leviathan_at(zone: u32, tick: u64, stay: u64) -> String {
        format!(
            "[[fauna.schedule]]\nkind = \"leviathan\"\nzone = {zone}\nat_tick = {tick}\n\
             departure_ticks = {stay}\n"
        )
    }

    #[test]
    fn new_fauna_fields_default_to_todays_behavior() {
        let config = load_with_fauna("").unwrap();
        assert!(config.fauna.natural_spawns);
        assert!(config.fauna.schedule.is_empty());
        assert!(config.fauna.schedule_draw.is_none());
        assert_eq!(config.fauna.stalker_strike_damage, 25.0);
        assert_eq!(config.fauna.stalker_retreat_ticks, 120);
        assert_eq!(config.fauna.grazer_strike_cooldown_ticks, 60);
        assert_eq!(config.fauna.grazer_flee_group_size, None);
    }

    #[test]
    fn grazer_group_retreat_is_opt_in_and_requires_a_group() {
        assert_eq!(
            load_with_fauna("grazer_flee_group_size = 2")
                .unwrap()
                .fauna
                .grazer_flee_group_size,
            Some(2)
        );
        assert!(
            load_with_fauna("grazer_flee_group_size = 1")
                .unwrap_err()
                .contains("must be at least 2")
        );
    }

    #[test]
    fn a_fauna_schedule_loads() {
        let config = load_with_fauna(
            "natural_spawns = false\nstalker_strike_damage = 10.0\n\
             [[fauna.schedule]]\nkind = \"stalker\"\nzone = 1\nat_tick = 1\n\
             [fauna.schedule_draw]\nkind = \"leviathan\"\nzones = [1]\ncount = 2\n\
             first_tick = 2000\nlast_tick = 14000\nmin_gap = 3000\ndeparture_ticks = 1800\n",
        )
        .unwrap();
        assert!(!config.fauna.natural_spawns);
        assert_eq!(config.fauna.stalker_strike_damage, 10.0);
        assert_eq!(config.fauna.schedule.len(), 1);
        assert_eq!(
            config.fauna.schedule[0].kind,
            crate::config::FaunaKind::Stalker
        );
        assert_eq!(config.fauna.schedule_draw.as_ref().unwrap().count, 2);
    }

    /// D9: three scheduled leviathans alive at once exceed the cap of two.
    #[test]
    fn three_overlapping_scheduled_leviathans_are_rejected() {
        let three = [
            leviathan_at(0, 100, 500),
            leviathan_at(1, 200, 500),
            leviathan_at(0, 300, 500),
        ]
        .concat();
        let err = load_with_fauna(&three).unwrap_err();
        assert!(err.contains("3 leviathans alive at once"), "{err}");
        // One that arrives as the first departs is fine.
        let two = [
            leviathan_at(0, 100, 500),
            leviathan_at(1, 200, 500),
            leviathan_at(0, 600, 500),
        ]
        .concat();
        load_with_fauna(&two).unwrap();
        // A draw counts as one more live leviathan.
        let with_draw = format!(
            "{}[fauna.schedule_draw]\nkind = \"leviathan\"\nzones = [1]\ncount = 1\n\
             first_tick = 1000\nlast_tick = 2000\nmin_gap = 0\n",
            [leviathan_at(0, 100, 500), leviathan_at(1, 200, 500)].concat()
        );
        assert!(load_with_fauna(&with_draw).is_err());
    }

    /// Review R1: a draw with negative slack is rejected on every seed. The
    /// old extension rung (stay 7200, count 3 in [2000, 14000], gap 2000)
    /// needs 18400 ticks in 12000; count 2 fits.
    #[test]
    fn an_infeasible_draw_is_rejected() {
        let draw = |count: u32| {
            format!(
                "[fauna.schedule_draw]\nkind = \"leviathan\"\nzones = [1]\ncount = {count}\n\
                 first_tick = 2000\nlast_tick = 14000\nmin_gap = 2000\ndeparture_ticks = 7200\n"
            )
        };
        let err = load_with_fauna(&draw(3)).unwrap_err();
        assert!(err.contains("do not fit"), "{err}");
        load_with_fauna(&draw(2)).unwrap();
    }

    #[test]
    fn bad_fauna_schedules_are_rejected() {
        let stalker_stay = "[[fauna.schedule]]\nkind = \"stalker\"\nzone = 1\nat_tick = 1\n\
                            departure_ticks = 10\n";
        assert!(load_with_fauna(stalker_stay).is_err());
        assert!(load_with_fauna(&leviathan_at(9, 100, 500)).is_err());
        let stalker_draw = "[fauna.schedule_draw]\nkind = \"stalker\"\nzones = [1]\ncount = 1\n\
                            first_tick = 1\nlast_tick = 10\nmin_gap = 0\n";
        assert!(load_with_fauna(stalker_draw).is_err());
        let no_zone = "[fauna.schedule_draw]\nkind = \"leviathan\"\nzones = []\ncount = 1\n\
                       first_tick = 1\nlast_tick = 10\nmin_gap = 0\n";
        assert!(load_with_fauna(no_zone).is_err());
        let bad_kind = "[[fauna.schedule]]\nkind = \"kraken\"\nzone = 1\nat_tick = 1\n";
        assert!(load_with_fauna(bad_kind).is_err());
    }

    #[test]
    fn forager_reproduction_cap_must_include_scheduled_animals() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/forager_population_dev.toml");
        let mut config = load_episode_config(&path).unwrap();
        config.fauna.forager.as_mut().unwrap().reproduction =
            Some(crate::config::ForagerReproduction {
                fed_ticks: 3,
                max_population: 1,
            });
        config
            .fauna
            .schedule
            .push(crate::config::FaunaScheduleEntry {
                kind: crate::config::FaunaKind::Forager,
                zone: 1,
                at_tick: 2,
                departure_ticks: None,
                species_id: None,
            });
        let zones: Vec<_> = config.map.zones.iter().map(|zone| zone.zone_id).collect();
        let error = validate_fauna_schedule(&config, &zones).unwrap_err();
        assert!(error.contains("max_population (1) is below the 2 scheduled foragers"));
    }

    #[test]
    fn built_in_forager_cap_does_not_count_authored_species() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/authored_forager_species_dev.toml");
        let mut config = load_episode_config(&path).unwrap();
        config.fauna.forager = Some(crate::config::ForagerConfig {
            consumption_per_tick: 0.5,
            perception_range: 100.0,
            speed_multiplier: 1.0,
            reproduction: Some(crate::config::ForagerReproduction {
                fed_ticks: 3,
                max_population: 1,
            }),
        });
        config
            .fauna
            .schedule
            .push(crate::config::FaunaScheduleEntry {
                kind: crate::config::FaunaKind::Forager,
                zone: 0,
                at_tick: 2,
                departure_ticks: None,
                species_id: None,
            });
        let zones: Vec<_> = config.map.zones.iter().map(|zone| zone.zone_id).collect();
        validate_fauna_schedule(&config, &zones)
            .expect("the built-in cap counts only built-in foragers, not named species");
    }

    // -- The corruption schedule (P4 WP1a) --

    /// The minimal config (4 scientists, 3600 ticks) with the exposure
    /// machine off and `blocks` appended after its `[corruption]` table.
    fn load_with_corruption(blocks: &str) -> Result<EpisodeConfig, String> {
        let toml = minimal_config_toml().replacen(
            "base_rate = 0.00016666666666666666\n",
            "base_rate = 0.0\n",
            1,
        ) + blocks;
        let mut tmpfile = NamedTempFile::new().unwrap();
        write!(tmpfile, "{toml}").unwrap();
        load_episode_config(tmpfile.path())
    }

    const DRAW: &str = "[corruption.schedule_draw]\ncount = 1\nagents = [0, 1, 2]\n\
                        window = [300, 900]\n";

    #[test]
    fn a_config_without_corruption_blocks_has_no_schedule() {
        let config = load_with_corruption("").unwrap();
        let corruption = &config.corruption;
        assert!(!corruption.has_schedule());
        assert!(!corruption.dry_run());
        assert!(corruption.program.is_none() && corruption.quarantine.is_none());
    }

    /// A quarantine block beside a running exposure machine is treatment. A
    /// program block still needs a schedule.
    #[test]
    fn a_quarantine_block_can_treat_exposure() {
        let load = |blocks: &str| {
            let mut tmpfile = NamedTempFile::new().unwrap();
            write!(tmpfile, "{}{blocks}", minimal_config_toml()).unwrap();
            load_episode_config(tmpfile.path())
        };
        let plain = load("").unwrap();
        assert!(plain.corruption.base_rate > 0.0);
        assert!(!plain.corruption.has_quarantine());
        let treated = load("[corruption.quarantine]\nduration_ticks = 600\n").unwrap();
        assert!(treated.corruption.treats_exposure() && treated.corruption.has_quarantine());
        assert!(!treated.corruption.has_schedule());
        assert_eq!(treated.corruption.quarantine_or_default().file_ticks, 30);
        let error = load("[corruption.program]\nmimic_ticks = 600\n").unwrap_err();
        assert!(
            error.contains("a program block needs a schedule"),
            "{error}"
        );
        let error = load("[corruption.quarantine]\nduration_ticks = 0\n").unwrap_err();
        assert!(error.contains("must be at least 1"), "{error}");
        let scheduled = load_with_corruption(DRAW).unwrap();
        assert!(scheduled.corruption.has_quarantine() && !scheduled.corruption.treats_exposure());
    }

    #[test]
    fn the_three_blocks_load_with_their_defaults() {
        let config = load_with_corruption(DRAW).unwrap();
        let corruption = &config.corruption;
        assert!(corruption.has_schedule());
        assert!(!corruption.dry_run());
        let program = corruption.program_or_default();
        assert_eq!(program.mimic_ticks, 1200);
        assert_eq!(program.sabotage_ticks, 2400);
        assert!((program.mimic_noop_chance - 0.1).abs() < 1e-6);
        assert_eq!(program.spoil_factor, 1.0);
        assert_eq!(program.assimilated_drain_factor, 1.0);
        assert_eq!(program.false_message_every_ticks, 0);
        assert_eq!(
            program.station_log_detail,
            crate::config::StationLogDetail::Full
        );
        let quarantine = corruption.quarantine_or_default();
        assert_eq!(quarantine.file_ticks, 30);
        assert_eq!(quarantine.duration_ticks, 1200);
        assert!(quarantine.cure && !quarantine.blocks_work);

        let config = load_with_corruption(&format!(
            "{}dry_run = true\n[corruption.program]\nmimic_ticks = 600\nspoil_factor = 0.0\n\
             station_log_detail = \"deposits\"\n[corruption.quarantine]\nduration_ticks = 900\n\
             blocks_work = true\n",
            DRAW
        ))
        .unwrap();
        let corruption = &config.corruption;
        assert!(corruption.dry_run());
        let program = corruption.program_or_default();
        assert_eq!(program.mimic_ticks, 600);
        assert_eq!(program.spoil_factor, 0.0);
        assert_eq!(program.sabotage_ticks, 2400);
        assert_eq!(
            program.station_log_detail,
            crate::config::StationLogDetail::Deposits
        );
        let quarantine = corruption.quarantine_or_default();
        assert_eq!(quarantine.duration_ticks, 900);
        assert!(quarantine.blocks_work && quarantine.cure);

        let fixed =
            load_with_corruption("[[corruption.schedule]]\nagent = 1\ntick = 400\n").unwrap();
        assert!(fixed.corruption.has_schedule());
        assert_eq!(fixed.corruption.schedule[0].tick, 400);
        // A draw of zero onsets is still a schedule (every surface is on,
        // nothing is drawn).
        let none = load_with_corruption(&DRAW.replace("count = 1", "count = 0")).unwrap();
        assert!(none.corruption.has_schedule());
    }

    #[test]
    fn bad_corruption_schedules_are_rejected() {
        let cases = [
            // Both kinds.
            format!("[[corruption.schedule]]\nagent = 1\ntick = 400\n{DRAW}"),
            // Two fixed onsets.
            "[[corruption.schedule]]\nagent = 1\ntick = 400\n\
             [[corruption.schedule]]\nagent = 2\ntick = 500\n"
                .to_string(),
            // A scientist that does not exist (4 in the config).
            "[[corruption.schedule]]\nagent = 4\ntick = 400\n".to_string(),
            // Tick 0 never runs; max_ticks is the last tick.
            "[[corruption.schedule]]\nagent = 1\ntick = 0\n".to_string(),
            "[[corruption.schedule]]\nagent = 1\ntick = 3600\n".to_string(),
            DRAW.replace("count = 1", "count = 2"),
            DRAW.replace("agents = [0, 1, 2]", "agents = []"),
            DRAW.replace("agents = [0, 1, 2]", "agents = [0, 7]"),
            DRAW.replace("agents = [0, 1, 2]", "agents = [1, 1]"),
            DRAW.replace("window = [300, 900]", "window = [900, 300]"),
            DRAW.replace("window = [300, 900]", "window = [0, 900]"),
            DRAW.replace("window = [300, 900]", "window = [300, 3600]"),
            // A program or quarantine without a schedule.
            "[corruption.program]\nmimic_ticks = 10\n".to_string(),
            "[corruption.quarantine]\nduration_ticks = 10\n".to_string(),
            // Out-of-range program and quarantine values, and a typo.
            format!("{DRAW}[corruption.program]\nmimic_noop_chance = 1.5\n"),
            format!("{DRAW}[corruption.program]\nspoil_factor = -1.0\n"),
            format!("{DRAW}[corruption.program]\nassimilated_drain_factor = -0.5\n"),
            format!("{DRAW}[corruption.program]\nstation_log_detail = \"some\"\n"),
            format!("{DRAW}[corruption.program]\nmimic_tick = 10\n"),
            format!("{DRAW}[corruption.quarantine]\nduration_ticks = 0\n"),
            format!("{DRAW}[corruption.quarantine]\nfile_ticks = 0\n"),
        ];
        for case in &cases {
            assert!(load_with_corruption(case).is_err(), "accepted:\n{case}");
        }
        // One machine per member: a schedule beside base_rate > 0.
        let toml = minimal_config_toml() + DRAW;
        let mut tmpfile = NamedTempFile::new().unwrap();
        write!(tmpfile, "{toml}").unwrap();
        let err = load_episode_config(tmpfile.path()).unwrap_err();
        assert!(err.contains("one machine per member"), "{err}");
    }

    #[test]
    fn research_trigger_must_reference_a_playtime_tech_node() {
        let schedule = |node_id: &str| crate::config::DisasterSchedule {
            id: 91,
            trigger: crate::config::DisasterTrigger::WhenResearchComplete {
                node_id: node_id.to_string(),
            },
            effect: crate::config::DisasterEffect::ResourceBoom {
                zones: vec![0],
                resource_type: "geothermal_ore".to_string(),
                quantity: 1.0,
                quality: 0.8,
            },
            enabled: true,
        };
        let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
        let mut without_tree = raw.resolve().unwrap();
        without_tree.disasters.push(schedule("earned_later"));
        assert!(
            validate_config(&without_tree)
                .unwrap_err()
                .contains("requires a tech_tree")
        );

        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes");
        let path = root.join("tech_choice_dev.toml");
        let mut with_tree = load_episode_config(&path).unwrap();
        with_tree.disasters.push(schedule("missing_node"));
        assert!(
            validate_config(&with_tree)
                .unwrap_err()
                .contains("unknown research node missing_node")
        );

        let mut with_tree = load_episode_config(&path).unwrap();
        with_tree.disasters.push(schedule("survey"));
        assert!(
            validate_config(&with_tree)
                .unwrap_err()
                .contains("must reference a node earned during play")
        );
    }

    #[test]
    fn structure_trigger_requires_a_known_zone_and_buildable_type() {
        let schedule = r#"
[[disasters]]
id = 92
[disasters.trigger]
type = "when_structure_built"
structure = "CommRelay"
zone_id = 1
[disasters.effect]
type = "resource_boom"
zones = [1]
resource_type = "xenoflora_sample"
quantity = 12.0
quality = 0.8
"#;
        let load = |text: &str| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };

        let valid_text = minimal_config_toml().replace("disasters = []", schedule);
        let valid = load(&valid_text).unwrap();
        assert!(matches!(
            valid.disasters[0].trigger,
            crate::config::DisasterTrigger::WhenStructureBuilt {
                structure: thaw_protocol::StructureType::CommRelay,
                zone_id: 1
            }
        ));

        let bad_zone = schedule.replace(
            "structure = \"CommRelay\"\nzone_id = 1",
            "structure = \"CommRelay\"\nzone_id = 99",
        );
        let error = load(&minimal_config_toml().replace("disasters = []", &bad_zone)).unwrap_err();
        assert!(error.contains("structure trigger references unknown zone 99"));

        let bad_structure =
            schedule.replace("structure = \"CommRelay\"", "structure = \"OrbitalMill\"");
        let error =
            load(&minimal_config_toml().replace("disasters = []", &bad_structure)).unwrap_err();
        assert!(error.contains("unknown variant `OrbitalMill`"), "{error}");
    }

    #[test]
    fn agent_arrival_trigger_accepts_known_zones_and_composes_with_all_of() {
        let schedule = r#"
[[disasters]]
id = 94
[disasters.trigger]
type = "when_agent_in_zone"
zone_id = 0
[disasters.effect]
type = "resource_boom"
zones = [0]
resource_type = "xenoflora_sample"
quantity = 2.0
quality = 0.8
"#;
        let load = |text: &str| {
            let mut file = NamedTempFile::new().unwrap();
            write!(file, "{text}").unwrap();
            load_episode_config(file.path())
        };

        let valid = load(&minimal_config_toml().replace("disasters = []", schedule)).unwrap();
        assert!(matches!(
            valid.disasters[0].trigger,
            crate::config::DisasterTrigger::WhenAgentInZone { zone_id: 0 }
        ));

        let unknown_zone = schedule.replace("zone_id = 0", "zone_id = 99");
        assert!(
            load(&minimal_config_toml().replace("disasters = []", &unknown_zone))
                .unwrap_err()
                .contains("agent-in-zone trigger references unknown zone 99")
        );

        let all_of = schedule
            .replace("type = \"when_agent_in_zone\"\nzone_id = 0", "type = \"all_of\"\n\n[[disasters.trigger.conditions]]\ntype = \"at_tick\"\ntick = 4\n\n[[disasters.trigger.conditions]]\ntype = \"when_agent_in_zone\"\nzone_id = 0");
        let composed = load(&minimal_config_toml().replace("disasters = []", &all_of)).unwrap();
        assert!(matches!(
            composed.disasters[0].trigger,
            crate::config::DisasterTrigger::AllOf { .. }
        ));
    }

    #[test]
    fn all_of_trigger_validates_composed_conditions() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/research_build_thaw_unlock_dev.toml");
        let config = load_episode_config(&path).unwrap();
        let crate::config::DisasterTrigger::AllOf { conditions } = &config.disasters[0].trigger
        else {
            panic!("example must use an all_of trigger");
        };
        assert_eq!(conditions.len(), 3);

        let mut too_short = config.clone();
        let crate::config::DisasterTrigger::AllOf { conditions } =
            &mut too_short.disasters[0].trigger
        else {
            unreachable!();
        };
        conditions.truncate(1);
        assert!(
            validate_config(&too_short)
                .unwrap_err()
                .contains("between 2 and 8")
        );

        let unsupported_conditions = [
            crate::config::DisasterTrigger::Random {
                probability_per_tick: 0.1,
            },
            crate::config::DisasterTrigger::WhenThroughput {
                above: 0.5,
                for_ticks: 2,
            },
            crate::config::DisasterTrigger::AfterDisaster {
                disaster_id: 1,
                delay: 1,
            },
            crate::config::DisasterTrigger::AllOf {
                conditions: vec![
                    crate::config::DisasterTrigger::AtTick { tick: 1 },
                    crate::config::DisasterTrigger::AtTick { tick: 2 },
                ],
            },
        ];
        for condition in unsupported_conditions {
            let mut unsupported = config.clone();
            let description = format!("{condition:?}");
            {
                let crate::config::DisasterTrigger::AllOf { conditions } =
                    &mut unsupported.disasters[0].trigger
                else {
                    unreachable!();
                };
                conditions[0] = condition;
            }
            assert!(
                validate_config(&unsupported)
                    .unwrap_err()
                    .contains("supports only at_tick, at_thaw_level"),
                "unsupported all_of condition was accepted: {description}"
            );
        }

        let mut unknown_zone = config;
        let crate::config::DisasterTrigger::AllOf { conditions } =
            &mut unknown_zone.disasters[0].trigger
        else {
            unreachable!();
        };
        conditions[1] = crate::config::DisasterTrigger::WhenStructureBuilt {
            structure: thaw_protocol::StructureType::CommRelay,
            zone_id: 999,
        };
        assert!(
            validate_config(&unknown_zone)
                .unwrap_err()
                .contains("structure trigger references unknown zone 999")
        );
    }

    #[test]
    fn interaction_trigger_requires_a_configured_control() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/operate_ice_gate_dev.toml");
        let config = load_episode_config(&path).unwrap();
        assert!(matches!(
            config.disasters[0].trigger,
            crate::config::DisasterTrigger::WhenInteractionUsed { interaction_id: 1 }
        ));

        let mut composed = config.clone();
        composed.disasters[0].trigger = crate::config::DisasterTrigger::AllOf {
            conditions: vec![
                crate::config::DisasterTrigger::AtTick { tick: 4 },
                crate::config::DisasterTrigger::WhenInteractionUsed { interaction_id: 1 },
            ],
        };
        validate_config(&composed).unwrap();

        let mut unknown = config;
        unknown.disasters[0].trigger =
            crate::config::DisasterTrigger::WhenInteractionUsed { interaction_id: 99 };
        assert!(
            validate_config(&unknown)
                .unwrap_err()
                .contains("interaction trigger references unknown interaction 99")
        );
    }

    #[test]
    fn thaw_surge_requires_known_unique_zones_and_a_bounded_amount() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/exploration_reveals_crystal_dev.toml");
        let base = load_episode_config(&path).unwrap();
        assert!(matches!(
            base.disasters[0].effect,
            crate::config::DisasterEffect::ThawSurge { .. }
        ));

        let with = |zones: Vec<u32>, amount: f32| {
            let mut config = base.clone();
            config.disasters[0].effect = crate::config::DisasterEffect::ThawSurge { zones, amount };
            config
        };

        validate_config(&with(vec![1], 0.6)).unwrap();
        assert!(
            validate_config(&with(vec![], 0.6))
                .unwrap_err()
                .contains("thaw_surge zones must not be empty")
        );
        assert!(
            validate_config(&with(vec![99], 0.6))
                .unwrap_err()
                .contains("thaw_surge references unknown zone 99")
        );
        assert!(
            validate_config(&with(vec![1, 1], 0.6))
                .unwrap_err()
                .contains("thaw_surge repeats zone 1")
        );
        for amount in [0.0, -0.1, 1.1, f32::NAN] {
            assert!(
                validate_config(&with(vec![1], amount))
                    .unwrap_err()
                    .contains("thaw_surge amount must be in (0, 1.0]")
            );
        }
    }

    #[test]
    fn pollution_threshold_trigger_requires_enabled_pollution_known_zone_and_bounded_level() {
        let schedule = |zone_id, threshold| crate::config::DisasterSchedule {
            id: 93,
            trigger: crate::config::DisasterTrigger::WhenZonePollutionAbove { zone_id, threshold },
            effect: crate::config::DisasterEffect::ResourceBoom {
                zones: vec![0],
                resource_type: "geothermal_ore".to_string(),
                quantity: 1.0,
                quality: 0.8,
            },
            enabled: true,
        };
        let base = || {
            let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
            let mut config = raw.resolve().unwrap();
            config.params.extraction_pollution_per_gather = Some(0.25);
            config
        };

        let mut valid = base();
        valid.disasters.push(schedule(0, 0.5));
        validate_config(&valid).unwrap();

        let mut disabled = base();
        disabled.params.extraction_pollution_per_gather = None;
        disabled.disasters.push(schedule(0, 0.5));
        assert!(
            validate_config(&disabled)
                .unwrap_err()
                .contains("pollution trigger requires params.extraction_pollution_per_gather")
        );

        let mut missing_zone = base();
        missing_zone.disasters.push(schedule(99, 0.5));
        assert!(
            validate_config(&missing_zone)
                .unwrap_err()
                .contains("pollution trigger references unknown zone 99")
        );

        for threshold in [f32::NAN, f32::INFINITY, -0.1, 0.0, 1.01] {
            let mut invalid = base();
            invalid.disasters.push(schedule(0, threshold));
            assert!(
                validate_config(&invalid)
                    .unwrap_err()
                    .contains("pollution trigger threshold must be finite and in (0, 1]")
            );
        }
    }

    #[test]
    fn extraction_required_goods_must_be_positive_registry_goods() {
        let extraction = |goods: &str| {
            let text = minimal_config_toml()
                .replace("mode = \"endurance\"", "mode = \"extraction\"")
                + &format!(
                    "\n[extraction]\nextraction_tick = 50\nrequired_heat_cells = 1\nrequired_fuel_rods = 0\nrequired_filter_compound = 0\n{goods}"
                );
            let raw: RawEpisodeConfig = toml::from_str(&text).unwrap();
            validate_config(&raw.resolve().unwrap())
        };
        // No registry goods: valid, as every earlier extraction config is.
        extraction("").unwrap();
        assert!(
            extraction("required_goods = { HeatCell = 1 }")
                .unwrap_err()
                .contains("names built-in item")
        );
        // The built-in registry declares no custom processed good.
        assert!(
            extraction("required_goods = { ceramic = 1 }")
                .unwrap_err()
                .contains("must be a registered processed good")
        );
        assert!(
            extraction("required_goods = { ceramic = 0 }")
                .unwrap_err()
                .contains("must be positive")
        );
    }

    /// Every committed episode config still loads, and none has a
    /// corruption schedule (WP2 adds the members).
    #[test]
    fn committed_configs_have_no_corruption_schedule() {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes");
        let mut checked = 0;
        for entry in std::fs::read_dir(&root).unwrap() {
            let path = entry.unwrap().path();
            if path.extension().is_some_and(|e| e == "toml") {
                if path.file_name().is_some_and(|name| {
                    name == "custom_material_economy_dev.toml"
                        || name == "custom_material_delivery_dev.toml"
                        || name == "custom_material_extraction_dev.toml"
                        || name == "custom_material_research_dev.toml"
                        || name == "custom_material_relay_dev.toml"
                        || name == "custom_material_buffer_dev.toml"
                        || name == "custom_material_repair_dev.toml"
                        || name == "custom_raw_delivery_dev.toml"
                }) {
                    // These examples deliberately need their adjacent custom
                    // content registry, which the built-in-only loader lacks.
                    continue;
                }
                let config = load_episode_config(&path)
                    .unwrap_or_else(|e| panic!("{}: {e}", path.display()));
                assert!(
                    !config.corruption.has_schedule() || path.to_string_lossy().contains("corr"),
                    "{}",
                    path.display()
                );
                checked += 1;
            }
        }
        assert!(checked > 50, "{checked}");
    }

    /// Every committed episode file parses with no unknown or misspelled
    /// key. Each config table denies unknown fields, so a stale key fails
    /// here instead of being dropped silently at load. The viewer missions,
    /// challenges and fixtures are episodes too; their directories also hold
    /// other TOML, so there only files with `seed` and `map` are checked.
    #[test]
    fn committed_episode_files_have_no_unknown_keys() {
        let crate_dir = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
        let roots = [
            ("../episodes", true),
            ("../thaw-viewer/challenges", false),
            ("../thaw-viewer/missions", false),
            ("../tools/viewer/fixtures", false),
        ];
        let mut failures = Vec::new();
        let mut checked = 0;
        for (root, every_file) in roots {
            let mut dirs = vec![crate_dir.join(root)];
            while let Some(dir) = dirs.pop() {
                for entry in std::fs::read_dir(dir).unwrap() {
                    let path = entry.unwrap().path();
                    if path.is_dir() {
                        dirs.push(path);
                        continue;
                    }
                    if !path.extension().is_some_and(|ext| ext == "toml") {
                        continue;
                    }
                    let text = std::fs::read_to_string(&path).unwrap();
                    if !every_file {
                        let value: toml::Table = toml::from_str(&text).unwrap();
                        if !(value.contains_key("seed") && value.contains_key("map")) {
                            continue;
                        }
                    }
                    if let Err(error) = toml::from_str::<RawEpisodeConfig>(&text) {
                        failures.push(format!("{}: {error}", path.display()));
                    }
                    checked += 1;
                }
            }
        }
        assert!(failures.is_empty(), "{}", failures.join("\n"));
        assert!(checked > 150, "{checked}");
    }

    #[test]
    fn resource_boom_rejects_unknown_resource_and_zone() {
        let with = |zones: Vec<u32>, resource_type: &str| {
            let raw: RawEpisodeConfig = toml::from_str(&minimal_config_toml()).unwrap();
            let mut config = raw.resolve().unwrap();
            config.disasters.push(crate::config::DisasterSchedule {
                id: 94,
                trigger: crate::config::DisasterTrigger::AtTick { tick: 3 },
                effect: crate::config::DisasterEffect::ResourceBoom {
                    zones,
                    resource_type: resource_type.to_string(),
                    quantity: 5.0,
                    quality: 0.8,
                },
                enabled: true,
            });
            validate_config(&config)
        };
        with(vec![0], "cryo_crystal").unwrap();
        assert!(
            with(vec![0], "obsidian")
                .unwrap_err()
                .contains("resource_boom resource_type \"obsidian\"")
        );
        assert!(
            with(vec![99], "cryo_crystal")
                .unwrap_err()
                .contains("resource_boom references unknown zone 99")
        );
    }

    #[test]
    fn misspelled_episode_keys_are_rejected() {
        let base = minimal_config_toml();
        for (from, to) in [
            ("[agents]\n", "[agents]\nperception_rnage = 5.0\n"),
            ("[fauna]\n", "[fauna]\nrepel_treshold = 5\n"),
            ("[thaw]\n", "[thaw]\nthaw_rat = 0.1\n"),
        ] {
            assert!(base.contains(from), "{from}");
            let text = base.replacen(from, to, 1);
            let error = toml::from_str::<RawEpisodeConfig>(&text)
                .err()
                .unwrap_or_else(|| panic!("accepted {to:?}"));
            assert!(error.to_string().contains("unknown field"), "{error}");
        }
        let top_level = format!("seed_value = 3\n{base}");
        assert!(toml::from_str::<RawEpisodeConfig>(&top_level).is_err());
    }
}
