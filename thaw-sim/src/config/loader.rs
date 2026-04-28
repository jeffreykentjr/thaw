use std::path::Path;

use crate::config::{EpisodeConfig, RawEpisodeConfig};

pub fn load_episode_config(path: &Path) -> Result<EpisodeConfig, String> {
    let content = std::fs::read_to_string(path)
        .map_err(|e| format!("failed to read config file {}: {}", path.display(), e))?;

    let raw: RawEpisodeConfig = toml::from_str(&content)
        .map_err(|e| format!("failed to parse config file {}: {}", path.display(), e))?;

    let config = raw.resolve()?;

    validate_config(&config)?;

    Ok(config)
}

fn validate_config(config: &EpisodeConfig) -> Result<(), String> {
    if !config.tick_rate.is_finite() || config.tick_rate <= 0.0 {
        return Err(format!(
            "tick_rate must be > 0 (got {}); NaN and non-positive values are invalid",
            config.tick_rate,
        ));
    }

    if config.agents.count == 0 {
        return Err("agent count must be > 0".to_string());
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
    }

    #[test]
    fn test_load_standard_toml() {
        let path = std::path::Path::new("episodes/old/standard.toml");
        if !path.exists() {
            return;
        }
        let config = load_episode_config(path);
        assert!(config.is_ok(), "standard.toml failed: {:?}", config.err());
        let config = config.unwrap();
        assert_eq!(config.map.zones.len(), 5);
        assert_eq!(config.map.routes.len(), 6);
        assert_eq!(config.agents.count, 4);
        assert_eq!(config.resources.len(), 4);
        assert_eq!(config.disasters.len(), 3);
    }

    fn load_episode_or_skip(filename: &str) -> Option<crate::config::EpisodeConfig> {
        let path = std::path::Path::new("episodes").join(filename);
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
            assert_eq!(config.resources.len(), 2);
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
            // High drain rates (5.0 / 60.0 after tick-based migration)
            assert!((config.outpost.thermal.drain_rate - 5.0 / 60.0).abs() < 1e-6);
            assert!((config.outpost.power.drain_rate - 5.0 / 60.0).abs() < 1e-6);
            assert!((config.outpost.biofilter.drain_rate - 5.0 / 60.0).abs() < 1e-6);
            // Low initial buffers
            assert_eq!(config.outpost.thermal.initial_buffer, 2.0);
        }
    }
}
