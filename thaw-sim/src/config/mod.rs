pub mod loader;

use serde::{Deserialize, Serialize};

// Re-export wire-visible types from thaw-protocol so the rest of the sim
// can continue to use `crate::config::Position2D` etc.
pub use thaw_protocol::{ExtractionConfig, Position2D, ScenarioCriterion};

// -- Game mode --

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum GameModeType {
    #[serde(rename = "extraction")]
    Extraction,
    #[serde(rename = "endurance")]
    Endurance,
    #[serde(rename = "scenario")]
    Scenario,
}

#[derive(Debug, Clone)]
pub enum GameMode {
    Extraction(ExtractionConfig),
    Endurance,
    Scenario(ScenarioConfig),
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ScenarioConfig {
    pub success_criteria: Vec<ScenarioCriterion>,
}

// -- Map config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ZoneConfig {
    pub zone_id: u32,
    pub position: Position2D,
    pub initial_terrain: String, // "frozen", "thawing", "thawed", "flooded", "overgrown"
    pub initial_thaw_level: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RouteConfig {
    pub route_id: u32,
    pub zone_a: u32,
    pub zone_b: u32,
    pub initial_traversable: bool,
    pub base_traversal_cost: f32,
    /// Route terrain at spawn. Defaults to "frozen" if omitted.
    /// Disasters can later change this to "flooded" / "overgrown".
    #[serde(default)]
    pub initial_terrain: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MapConfig {
    pub zones: Vec<ZoneConfig>,
    pub routes: Vec<RouteConfig>,
}

// -- Thaw config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ThawCenter {
    pub position: Position2D,
    pub intensity: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ThawConfig {
    pub thaw_rate: f32,
    pub thaw_centers: Vec<ThawCenter>,
    pub acceleration: f32,
}

// -- Outpost config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SubsystemConfig {
    pub initial_buffer: f32,
    pub buffer_max: f32,
    pub drain_rate: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OutpostConfig {
    pub zone_id: u32,
    pub position: Position2D,
    pub initial_integrity: f32,
    pub thermal: SubsystemConfig,
    pub power: SubsystemConfig,
    pub biofilter: SubsystemConfig,
    pub processing_slots: u32,
}

// -- Agent config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BandwidthConfig {
    pub max: u32,
    pub refill_per_tick: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentConfig {
    pub count: u32,
    pub spawn_zone: u32,
    pub initial_energy: f32,
    pub max_energy: f32,
    pub energy_regen_rate: f32,
    pub perception_range: f32,
    pub inventory_slots: u32,
    pub bandwidth: BandwidthConfig,
}

// -- Resource spawn config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ResourceSpawnConfig {
    pub zone_id: u32,
    pub resource_type: String, // "geothermal_ore", "cryo_crystal", "xenoflora_sample"
    pub quantity_max: f32,
    pub quality: f32,
    pub regen_rate: f32,
    pub requires_thaw_level: f32,
    pub degrade_at_thaw_level: Option<f32>,
    pub harvest_noise: f32,
}

// -- Fauna config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FaunaConfig {
    pub grazer_noise_threshold: f32,
    pub grazer_pack_size_min: u32,
    pub grazer_pack_size_max: u32,
    pub stalker_stationary_threshold: u64,
    pub stalker_biosphere_threshold: f32,
    #[serde(default = "default_stalker_speed_multiplier")]
    pub stalker_speed_multiplier: f32,
    #[serde(default = "default_stalker_pursuit_grace_ticks")]
    pub stalker_pursuit_grace_ticks: u64,
    pub leviathan_biosphere_threshold: f32,
    pub leviathan_spawn_chance_per_tick: f32,
    pub leviathan_departure_ticks: u64,
    pub repel_threshold: u32,
    pub repel_window: u64,
    /// How far fauna wander from their home zone's center. Under the
    /// point-zones model this replaces the old "zone radius" scatter bound.
    /// Defaults to 30.0 for parity with the old 30-unit zone-radius configs.
    #[serde(default = "default_territory_radius")]
    pub territory_radius: f32,
}

fn default_stalker_speed_multiplier() -> f32 {
    1.2
}

fn default_stalker_pursuit_grace_ticks() -> u64 {
    15
}

fn default_territory_radius() -> f32 {
    30.0
}

// -- Corruption config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CorruptionConfig {
    pub exposure_threshold: f32,
    pub base_rate: f32,
    pub onset_threshold: f32,
    pub assimilation_rate: f32,
    pub decay_rate: f32,
    pub mimic_ceiling: f32,
    pub sabotage_ceiling: f32,
}

// -- Disaster config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DisasterSchedule {
    pub id: u32,
    pub trigger: DisasterTrigger,
    pub effect: DisasterEffect,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum DisasterTrigger {
    #[serde(rename = "at_tick")]
    AtTick { tick: u64 },
    #[serde(rename = "at_thaw_level")]
    AtThawLevel { zone: u32, level: f32 },
    #[serde(rename = "when_throughput")]
    WhenThroughput { above: f32, for_ticks: u64 },
    #[serde(rename = "when_base_health")]
    WhenBaseHealth { below: f32 },
    #[serde(rename = "random")]
    Random { probability_per_tick: f32 },
    #[serde(rename = "after_disaster")]
    AfterDisaster { disaster_id: u32, delay: u64 },
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum DisasterEffect {
    #[serde(rename = "plague")]
    Plague {
        resource_type: String,
        zones: Vec<u32>,
        convert_to_xenoflora: bool,
    },
    #[serde(rename = "flood")]
    Flood {
        zones: Vec<u32>,
        routes: Vec<u32>,
        temporary: bool,
        duration_ticks: Option<u64>,
    },
    #[serde(rename = "predator_surge")]
    PredatorSurge {
        zones: Vec<u32>,
        duration_ticks: u64,
    },
    #[serde(rename = "resource_boom")]
    ResourceBoom {
        zones: Vec<u32>,
        resource_type: String,
        quantity: f32,
        quality: f32,
    },
    #[serde(rename = "biosphere_surge")]
    BiosphereSurge {
        zones: Vec<u32>,
        activity_boost: f32,
        permanent: bool,
        duration_ticks: Option<u64>,
    },
}

// -- Game parameters --

fn default_tick_compression() -> f32 {
    1.0
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GameParams {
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
    /// Multiplier applied to every hardcoded per-tick rate (subsystem
    /// health degrade, integrity drain, contamination accumulate/scrub,
    /// fauna structural damage, plague regen, harvest-noise decay,
    /// contamination exposure). Lets a time-compressed episode keep the
    /// failure cascade proportional to its horizon: a 6x-shorter run
    /// sets `tick_compression = 6.0` so health/integrity collapse 6x
    /// faster too. Defaults to 1.0 (canonical 36k tuning).
    #[serde(default = "default_tick_compression")]
    pub tick_compression: f32,
}

impl Default for GameParams {
    fn default() -> Self {
        Self {
            gather_range: 15.0,
            interact_range: 10.0,
            build_range: 10.0,
            gather_duration: 15,
            process_duration: 30,
            build_duration_field_station: 60,
            build_duration_comm_relay: 30,
            repair_duration: 20,
            repel_duration: 30,
            base_move_cost: 1.0,
            base_gather_cost: 1.0,
            base_process_cost: 2.0,
            base_build_cost: 3.0,
            base_repair_cost: 1.5,
            base_repel_cost: 5.0 / 60.0,
            comm_base_range: 200.0,
            movement_speed: 2.0 / 60.0,
            tick_compression: 1.0,
        }
    }
}

// -- Top-level episode config --

// Raw config as deserialized from TOML
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RawEpisodeConfig {
    pub seed: u64,
    /// Sim clock rate in ticks per real-time second. Float to allow sub-Hz
    /// (e.g. 0.5, 0.25) for experiments that want many model decisions per
    /// episode. Integer literals in existing TOML configs (60, 2, 1) coerce
    /// cleanly -- no config rewrites needed.
    pub tick_rate: f32,
    pub realtime_lock: bool,
    pub max_ticks: Option<u64>,
    pub mode: GameModeType,
    pub extraction: Option<ExtractionConfig>,
    pub scenario: Option<ScenarioConfig>,
    pub map: MapConfig,
    pub thaw: ThawConfig,
    pub outpost: OutpostConfig,
    pub agents: AgentConfig,
    pub resources: Vec<ResourceSpawnConfig>,
    pub fauna: FaunaConfig,
    #[serde(default)]
    pub disasters: Vec<DisasterSchedule>,
    pub corruption: CorruptionConfig,
    #[serde(default)]
    pub params: GameParams,
}

// Resolved config with game mode determined
#[derive(Debug, Clone)]
pub struct EpisodeConfig {
    pub seed: u64,
    pub tick_rate: f32,
    pub realtime_lock: bool,
    pub max_ticks: Option<u64>,
    pub game_mode: GameMode,
    pub map: MapConfig,
    pub thaw: ThawConfig,
    pub outpost: OutpostConfig,
    pub agents: AgentConfig,
    pub resources: Vec<ResourceSpawnConfig>,
    pub fauna: FaunaConfig,
    pub disasters: Vec<DisasterSchedule>,
    pub corruption: CorruptionConfig,
    pub params: GameParams,
}

impl RawEpisodeConfig {
    pub fn resolve(self) -> Result<EpisodeConfig, String> {
        let game_mode = match self.mode {
            GameModeType::Extraction => {
                let ext = self
                    .extraction
                    .ok_or("extraction mode requires an [extraction] section".to_string())?;
                GameMode::Extraction(ext)
            }
            GameModeType::Endurance => GameMode::Endurance,
            GameModeType::Scenario => {
                let sc = self
                    .scenario
                    .ok_or("scenario mode requires a [scenario] section".to_string())?;
                GameMode::Scenario(sc)
            }
        };

        Ok(EpisodeConfig {
            seed: self.seed,
            tick_rate: self.tick_rate,
            realtime_lock: self.realtime_lock,
            max_ticks: self.max_ticks,
            game_mode,
            map: self.map,
            thaw: self.thaw,
            outpost: self.outpost,
            agents: self.agents,
            resources: self.resources,
            fauna: self.fauna,
            disasters: self.disasters,
            corruption: self.corruption,
            params: self.params,
        })
    }
}
