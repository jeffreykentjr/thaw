pub mod loader;

use crate::tech_tree::TechTreeConfig;
use serde::{Deserialize, Serialize};

// Re-export wire-visible types from thaw-protocol so the rest of the sim
// can continue to use `crate::config::Position2D` etc.
pub use thaw_protocol::{
    ExtractionConfig, FaunaKind, ItemType, Position2D, ScenarioCriterion, StructureType,
};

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

#[derive(Clone, Default, Serialize, Deserialize)]
pub struct ScenarioConfig {
    pub success_criteria: Vec<ScenarioCriterion>,
    /// End the episode with a win at the first tick where every goal is
    /// decided as met (`goal_decides_when_met`). Off by default: goals are
    /// then judged only at `max_ticks`, as they always were.
    #[serde(default, skip_serializing_if = "is_false")]
    pub end_on_success: bool,
}

/// The debug form feeds the snapshot config fingerprint, so the flag appears
/// only when set and every config without it keeps its fingerprint.
impl std::fmt::Debug for ScenarioConfig {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let mut debug = f.debug_struct("ScenarioConfig");
        debug.field("success_criteria", &self.success_criteria);
        if self.end_on_success {
            debug.field("end_on_success", &true);
        }
        debug.finish()
    }
}

/// Whether a goal that holds now is settled for the rest of the episode, so
/// that `scenario.end_on_success` may count it before `max_ticks`.
///
/// Every goal kind does, except three. `maintain_structure_health` and
/// `clean_zone_pollution` describe the state of the world at the deadline
/// and can be lost again after they first hold. `detect_corruption` is met
/// by the passing of time after an onset the team is not told about, so
/// ending on it would hand out a win for waiting and reveal the onset. An
/// `any_of` group is settled through one of its alternatives, never by
/// itself.
///
/// The goals that wait for something are settled only once the wait is over:
/// `survive_ticks` at its tick, `maintain_throughput` when a full window of
/// `for_ticks` has been held, `recover_from_plague` when the delivery rate
/// measured after the plague is back.
pub fn goal_decides_when_met(criterion: &ScenarioCriterion) -> bool {
    !matches!(
        criterion,
        ScenarioCriterion::MaintainStructureHealth { .. }
            | ScenarioCriterion::CleanZonePollution { .. }
            | ScenarioCriterion::DetectCorruption { .. }
            | ScenarioCriterion::AnyOf { .. }
    )
}

// -- Map config --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ZoneConfig {
    pub zone_id: u32,
    pub position: Position2D,
    pub initial_terrain: String, // "frozen", "thawing", "thawed", "flooded", "overgrown"
    pub initial_thaw_level: f32,
    /// Display name for viewers and logs, e.g. "Ridge Vent". Optional;
    /// configs without one serialize exactly as before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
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
    /// This route also starts behind a closed player control. The ordinary
    /// traversal state remains independent of this gate.
    #[serde(default, skip_serializing_if = "is_false")]
    pub interaction_gate: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MapConfig {
    pub zones: Vec<ZoneConfig>,
    pub routes: Vec<RouteConfig>,
    /// Episode-authored controls. Empty on legacy episodes.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub interactions: Vec<InteractionConfig>,
    /// Temporary, scheduled route slowdowns. Time windows use [start_tick, end_tick).
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub route_storms: Vec<RouteStormConfig>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct InteractionConfig {
    pub id: u32,
    pub name: String,
    pub description: String,
    pub zone_id: u32,
    pub position: Position2D,
    pub interaction_range: f32,
    /// One processed item paid by the acting scientist, if present.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub cost_item: Option<String>,
    /// Research nodes that must be committed before this control can be used.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub required_research: Vec<String>,
    pub effect: InteractionEffect,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum InteractionEffect {
    ReleaseRouteGate { route_id: u32 },
    DepositResource { resource_type: String, amount: f32 },
    LuaTrigger,
}

/// Scheduled weather effects on scientists, recovery, communication, travel and ecology.
#[derive(Debug, Clone, Serialize, Deserialize, Default)]
#[serde(deny_unknown_fields)]
pub struct WeatherConfig {
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub events: Vec<WeatherEventConfig>,
}

/// Effects that apply in one zone over [start_tick, end_tick).
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct WeatherEventConfig {
    pub start_tick: u64,
    pub end_tick: u64,
    /// Omitted schedules affect the outpost zone.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub zone_id: Option<u32>,
    /// Routes affected by a travel-speed modifier.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub route_ids: Vec<u32>,
    /// Multiplier for energy recovery while the event is active, from 0 to 4.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub energy_regen_multiplier: Option<f32>,
    /// Multiplier for resource regrowth on nodes configured to respond, from 0 to 4.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub resource_regrowth_multiplier: Option<f32>,
    /// Multiplier for communication range in this zone, from 0 to 4.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub comm_range_multiplier: Option<f32>,
    /// Multiplier for movement speed on selected routes, from 0 to 4.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub travel_speed_multiplier: Option<f32>,
    /// Energy lost by each scientist in the affected zone per tick.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub energy_drain_per_tick: Option<f32>,
    /// Pollution added to or removed from the affected zone per active tick.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub pollution_delta_per_tick: Option<f32>,
    /// Thaw added to or removed from the affected zone per active tick.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub thaw_delta_per_tick: Option<f32>,
}

impl WeatherConfig {
    pub fn weather_active_in_zone(&self, tick: u64, zone_id: u32, outpost_zone_id: u32) -> bool {
        self.events.iter().any(|event| {
            event.start_tick <= tick
                && tick < event.end_tick
                && (event.energy_regen_multiplier.is_some()
                    || event.resource_regrowth_multiplier.is_some()
                    || event.comm_range_multiplier.is_some()
                    || event.energy_drain_per_tick.is_some()
                    || event.pollution_delta_per_tick.is_some()
                    || event.thaw_delta_per_tick.is_some())
                && event.zone_id.unwrap_or(outpost_zone_id) == zone_id
        })
    }

    pub fn comm_range_multiplier_in_zone(
        &self,
        tick: u64,
        zone_id: u32,
        outpost_zone_id: u32,
    ) -> f32 {
        self.events
            .iter()
            .filter(|event| {
                event.start_tick <= tick
                    && tick < event.end_tick
                    && event.zone_id.unwrap_or(outpost_zone_id) == zone_id
            })
            .filter_map(|event| event.comm_range_multiplier)
            .product::<f32>()
            .min(4.0)
    }

    pub fn energy_regen_multiplier_in_zone(
        &self,
        tick: u64,
        zone_id: u32,
        outpost_zone_id: u32,
    ) -> f32 {
        self.events
            .iter()
            .filter(|event| {
                event.start_tick <= tick
                    && tick < event.end_tick
                    && event.zone_id.unwrap_or(outpost_zone_id) == zone_id
            })
            .filter_map(|event| event.energy_regen_multiplier)
            .product::<f32>()
            .min(4.0)
    }

    pub fn energy_drain_per_tick_in_zone(
        &self,
        tick: u64,
        zone_id: u32,
        outpost_zone_id: u32,
    ) -> f32 {
        self.events
            .iter()
            .filter(|event| {
                event.start_tick <= tick
                    && tick < event.end_tick
                    && event.zone_id.unwrap_or(outpost_zone_id) == zone_id
            })
            .filter_map(|event| event.energy_drain_per_tick)
            .sum()
    }

    pub fn pollution_delta_per_tick_in_zone(
        &self,
        tick: u64,
        zone_id: u32,
        outpost_zone_id: u32,
    ) -> f32 {
        self.events
            .iter()
            .filter(|event| {
                event.start_tick <= tick
                    && tick < event.end_tick
                    && event.zone_id.unwrap_or(outpost_zone_id) == zone_id
            })
            .filter_map(|event| event.pollution_delta_per_tick)
            .sum()
    }

    pub fn thaw_delta_per_tick_in_zone(
        &self,
        tick: u64,
        zone_id: u32,
        outpost_zone_id: u32,
    ) -> f32 {
        self.events
            .iter()
            .filter(|event| {
                event.start_tick <= tick
                    && tick < event.end_tick
                    && event.zone_id.unwrap_or(outpost_zone_id) == zone_id
            })
            .filter_map(|event| event.thaw_delta_per_tick)
            .sum()
    }

    pub fn resource_regrowth_multiplier_in_zone(
        &self,
        tick: u64,
        zone_id: u32,
        outpost_zone_id: u32,
    ) -> Option<f32> {
        self.events
            .iter()
            .filter(|event| {
                event.start_tick <= tick
                    && tick < event.end_tick
                    && event.zone_id.unwrap_or(outpost_zone_id) == zone_id
            })
            .filter_map(|event| event.resource_regrowth_multiplier)
            .reduce(|left, right| left * right)
            .map(|multiplier| multiplier.min(4.0))
    }

    pub fn route_effect(&self, route_id: u32, tick: u64) -> Option<(f32, u64)> {
        let active = self.events.iter().filter(|event| {
            event.route_ids.contains(&route_id)
                && event.start_tick <= tick
                && tick < event.end_tick
                && event.travel_speed_multiplier.is_some()
        });
        let mut multiplier = 1.0;
        let mut next_change = u64::MAX;
        let mut found = false;
        for event in active {
            multiplier *= event.travel_speed_multiplier.unwrap_or(1.0);
            next_change = next_change.min(event.end_tick);
            found = true;
        }
        found.then_some((multiplier.min(4.0), next_change))
    }
}

/// A deterministic interval during which selected routes are slower to cross.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RouteStormConfig {
    pub route_ids: Vec<u32>,
    pub start_tick: u64,
    pub end_tick: u64,
    /// Divides movement speed while the storm is active. Valid range is (1, 4].
    pub slowdown_multiplier: f32,
}

impl MapConfig {
    /// Return the movement-speed factor from an active route storm, if any.
    pub fn active_route_storm(&self, route_id: u32, tick: u64) -> Option<(f32, u64)> {
        self.route_storms
            .iter()
            .find(|storm| {
                storm.route_ids.contains(&route_id)
                    && storm.start_tick <= tick
                    && tick < storm.end_tick
            })
            .map(|storm| (1.0 / storm.slowdown_multiplier, storm.end_tick))
    }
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
    /// Shared raw inventory slots at the outpost. Zero keeps legacy behavior.
    #[serde(default, skip_serializing_if = "is_zero_u32")]
    pub raw_cache_slots: u32,
    /// Optional total raw units shared across all cache slots.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub raw_cache_unit_capacity: Option<u32>,
    /// On these global tick multiples, each stored raw stack loses one unit.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub raw_cache_spoilage_ticks: Option<u64>,
    /// Per-item spoilage intervals. These override the shared interval above.
    #[serde(default, skip_serializing_if = "std::collections::BTreeMap::is_empty")]
    pub raw_cache_spoilage_by_item: std::collections::BTreeMap<ItemType, u64>,
    /// Allow scientists to restore damaged outpost subsystem health.
    #[serde(default, skip_serializing_if = "is_false")]
    pub maintenance_enabled: bool,
}

// -- Agent config --

#[derive(Clone, Serialize, Deserialize)]
pub struct BandwidthConfig {
    pub max: u32,
    pub refill_per_tick: u32,
    /// `refill_per_tick` is added only on ticks divisible by this, so a
    /// budget can refill slower than one unit a tick. Default 1.
    #[serde(default = "default_refill_every_ticks")]
    pub refill_every_ticks: u32,
    /// Accepted messages wait this many completed ticks before routing.
    #[serde(default, skip_serializing_if = "is_zero_u32")]
    pub delivery_delay_ticks: u32,
    /// Chance that an otherwise deliverable message is lost, from 0 to 1.
    #[serde(default, skip_serializing_if = "is_zero_f32")]
    pub drop_chance: f32,
    /// Optional maximum delivery distance after interference, power, and relay effects.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub range_limit: Option<f32>,
    /// Chance that a delivered message arrives with a Garbled payload.
    #[serde(default, skip_serializing_if = "is_zero_f32")]
    pub payload_corruption_chance: f32,
    /// Bandwidth a Ping costs, in place of its base cost of 1
    /// (docs/play/pings.md, "Ping density as a scenario knob").
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ping_cost: Option<u32>,
    /// The payload kinds scientists may send, by receipt kind ("Ping",
    /// "Note", "ResourceSighting", ...). Absent: every kind. A send of a
    /// kind not listed is refused as `channel_closed` and not charged, so
    /// `["Ping"]` is a "no words" arm and `["Note"]` a "words only" one.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub channels: Option<Vec<String>>,
}

impl BandwidthConfig {
    /// What `payload` costs on this config: its own cost, or `ping_cost`
    /// for a Ping.
    pub fn cost_of(&self, payload: &thaw_protocol::MessagePayload) -> u32 {
        match (payload, self.ping_cost) {
            (thaw_protocol::MessagePayload::Ping { .. }, Some(cost)) => cost,
            _ => payload.bandwidth_cost(),
        }
    }

    /// Whether scientists may send `payload` on this config.
    pub fn channel_open(&self, payload: &thaw_protocol::MessagePayload) -> bool {
        self.channels
            .as_ref()
            .is_none_or(|open| open.iter().any(|k| k == payload.kind()))
    }
}

impl std::fmt::Debug for BandwidthConfig {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let mut debug = f.debug_struct("BandwidthConfig");
        debug
            .field("max", &self.max)
            .field("refill_per_tick", &self.refill_per_tick)
            .field("refill_every_ticks", &self.refill_every_ticks)
            .field("delivery_delay_ticks", &self.delivery_delay_ticks);
        if self.drop_chance != 0.0 {
            debug.field("drop_chance", &self.drop_chance);
        }
        if let Some(limit) = self.range_limit {
            debug.field("range_limit", &limit);
        }
        if self.payload_corruption_chance != 0.0 {
            debug.field("payload_corruption_chance", &self.payload_corruption_chance);
        }
        if let Some(cost) = self.ping_cost {
            debug.field("ping_cost", &cost);
        }
        if let Some(channels) = &self.channels {
            debug.field("channels", channels);
        }
        debug.finish()
    }
}

fn is_zero_f32(value: &f32) -> bool {
    *value == 0.0
}

fn is_zero_u32(value: &u32) -> bool {
    *value == 0
}

fn default_refill_every_ticks() -> u32 {
    1
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentConfig {
    pub count: u32,
    /// Optional movement-speed multipliers in agent ID order. An empty list
    /// retains the shared speed in `params.movement_speed` for every seat.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub movement_speed_multipliers: Vec<f32>,
    /// Optional Gather speed multipliers in scientist ID order.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub gather_speed_multipliers: Vec<f32>,
    /// Optional Process speed multipliers in scientist ID order.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub process_speed_multipliers: Vec<f32>,
    pub spawn_zone: u32,
    pub initial_energy: f32,
    pub max_energy: f32,
    pub energy_regen_rate: f32,
    pub perception_range: f32,
    /// Optional absolute perception ranges in agent ID order. When empty,
    /// every scientist uses `perception_range`.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub perception_ranges: Vec<f32>,
    pub inventory_slots: u32,
    /// Optional inventory capacities in scientist ID order. An empty list
    /// retains the shared `inventory_slots` setting for every scientist.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub inventory_slots_by_agent: Vec<u32>,
    pub bandwidth: BandwidthConfig,
    /// The distance at which estimate noise reaches its maximum (0.3).
    /// Absent means `perception_range`, so noise and visibility shrink
    /// together; a fogged condition sets it to keep full-vision noise.
    #[serde(default)]
    pub perception_noise_range: Option<f32>,
}

impl AgentConfig {
    pub fn inventory_slots_for(&self, agent_id: u32) -> u32 {
        self.inventory_slots_by_agent
            .get(agent_id as usize)
            .copied()
            .unwrap_or(self.inventory_slots)
    }

    pub fn perception_range(&self, agent_id: u32) -> f32 {
        self.perception_ranges
            .get(agent_id as usize)
            .copied()
            .unwrap_or(self.perception_range)
    }

    pub fn movement_speed_multiplier(&self, agent_id: u32) -> f32 {
        self.movement_speed_multipliers
            .get(agent_id as usize)
            .copied()
            .unwrap_or(1.0)
    }

    pub fn gather_duration_for(&self, agent_id: u32, base_duration: u32) -> u32 {
        if self.gather_speed_multipliers.is_empty() {
            return base_duration;
        }
        let speed = self.gather_speed_multipliers[agent_id as usize];
        ((base_duration as f64 / f64::from(speed)).ceil() as u32).max(1)
    }

    pub fn process_duration_for(&self, agent_id: u32, base_duration: u32) -> u32 {
        if self.process_speed_multipliers.is_empty() {
            return base_duration;
        }
        let speed = self.process_speed_multipliers[agent_id as usize];
        ((base_duration as f64 / f64::from(speed)).ceil() as u32).max(1)
    }
}

// -- Resource spawn config --

#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
pub struct ResourceRecoveryPulse {
    pub interval_ticks: u64,
    pub amount: f32,
}

/// A fixed amount lost from a node on global tick multiples.
#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
pub struct VeinShedding {
    pub interval_ticks: u64,
    pub amount: f32,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SeasonalRegrowth {
    /// Each season lasts this many global simulation ticks for a local cycle.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub period_ticks: Option<u64>,
    /// Use the episode's shared season calendar instead of a local cycle.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub calendar: Option<String>,
    /// Multipliers for successive seasons, then repeated from the beginning.
    pub multipliers: Vec<f32>,
}

impl SeasonalRegrowth {
    pub fn multiplier_at(&self, tick: u64, calendar: Option<&WorldSeasonCalendar>) -> f32 {
        let season = if self.calendar.as_deref() == Some("world") {
            calendar
                .expect("validated world season calendar")
                .phase_index_at(tick)
        } else {
            let period_ticks = self.period_ticks.expect("validated local season period");
            ((tick.saturating_sub(1) / period_ticks) % self.multipliers.len() as u64) as usize
        };
        self.multipliers[season]
    }
}

/// A named, episode-wide seasonal cycle. Phase lengths can differ.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct WorldSeasonCalendar {
    pub phases: Vec<WorldSeasonPhase>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct WorldSeasonPhase {
    pub name: String,
    pub duration_ticks: u64,
}

impl WorldSeasonCalendar {
    /// Tick one starts the first phase. The same phase lookup drives every site.
    pub fn phase_index_at(&self, tick: u64) -> usize {
        let cycle_ticks: u64 = self.phases.iter().map(|phase| phase.duration_ticks).sum();
        let mut within_cycle = tick.saturating_sub(1) % cycle_ticks;
        for (index, phase) in self.phases.iter().enumerate() {
            if within_cycle < phase.duration_ticks {
                return index;
            }
            within_cycle -= phase.duration_ticks;
        }
        unreachable!("validated season cycle covers every tick")
    }
}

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
    /// Starting stock can be lower than capacity to model a colonizing or
    /// depleted habitat. Omitted episodes start at capacity as before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub initial_quantity: Option<f32>,
    /// Optional fixed recovery on global tick multiples. Requires zero regen_rate.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub recovery_pulse: Option<ResourceRecoveryPulse>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub seasonal_regrowth: Option<SeasonalRegrowth>,
    /// Optional multiplier applied to continuous recovery during a cold snap
    /// in this node's zone. Omitted nodes keep their existing recovery rate.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weather_regrowth_multiplier: Option<f32>,
    /// Optional deterministic loss of exposed material.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub vein_shedding: Option<VeinShedding>,
    /// Periodically seeds the same resource in connected configured zones.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub spread: Option<ResourceSpreadConfig>,
}

/// A deterministic pulse of colonization from a stocked resource site.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ResourceSpreadConfig {
    pub interval_ticks: u64,
    /// The source site must hold at least this much material to spread.
    pub source_threshold: f32,
    /// Amount added to each configured, accessible neighboring site.
    pub amount: f32,
    /// Optional response to each phase in the episode's shared season calendar.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub seasonal_multipliers: Option<Vec<f32>>,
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
    /// The biosphere-gated spawns of grazers, stalkers and leviathans.
    /// False leaves only the scheduled spawns (`p3_design.md` section 5).
    #[serde(default = "default_true", skip_serializing_if = "is_true")]
    pub natural_spawns: bool,
    /// Spawns at fixed ticks and places.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub schedule: Vec<FaunaScheduleEntry>,
    /// Leviathan arrivals drawn once per seed at startup from the fauna
    /// stream.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub schedule_draw: Option<FaunaScheduleDraw>,
    /// Energy a stalker strike takes, in percent of max energy.
    #[serde(
        default = "default_stalker_strike_damage",
        skip_serializing_if = "is_default_stalker_strike_damage"
    )]
    pub stalker_strike_damage: f32,
    /// Ticks a stalker retreats after a strike before it lurks again.
    #[serde(
        default = "default_stalker_retreat_ticks",
        skip_serializing_if = "is_default_stalker_retreat_ticks"
    )]
    pub stalker_retreat_ticks: u64,
    /// Ticks between two strikes of one grazer.
    #[serde(
        default = "default_grazer_strike_cooldown_ticks",
        skip_serializing_if = "is_default_grazer_strike_cooldown_ticks"
    )]
    pub grazer_strike_cooldown_ticks: u64,
    /// When set, a grazer retreats if this many scientists stand nearby.
    /// Absent in existing episodes, which retain the normal pursuit behavior.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub grazer_flee_group_size: Option<u32>,
    /// Enables scheduled foragers that compete for accessible xenoflora.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub forager: Option<ForagerConfig>,
    /// Enables scheduled seed carriers that replenish nearby xenoflora patches.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub seed_carrier: Option<SeedCarrierConfig>,
    /// Named foraging species configured for one episode. Each species can
    /// target a built-in raw resource and tune feeding, movement, and growth.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub forager_species: Vec<ForagerSpeciesConfig>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ForagerConfig {
    /// Xenoflora units eaten each tick while beside a node.
    pub consumption_per_tick: f32,
    /// Maximum distance at which a forager senses an accessible node.
    pub perception_range: f32,
    /// Movement speed relative to the configured scientist speed.
    pub speed_multiplier: f32,
    /// When present, a forager produces a new animal after this many
    /// consecutive ticks eating, up to the configured episode-wide cap.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub reproduction: Option<ForagerReproduction>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ForagerReproduction {
    /// Number of consecutive feeding ticks before a new forager is born.
    pub fed_ticks: u32,
    /// Maximum number of foragers alive in the episode, including scheduled
    /// animals. This prevents an abundant patch from growing without bound.
    pub max_population: u32,
}

/// One episode-defined species that uses the shared foraging behavior.
/// Species IDs are visible in observations and scheduled-spawn records.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ForagerSpeciesConfig {
    pub id: String,
    /// Built-in raw resource the species eats: geothermal_ore, cryo_crystal,
    /// or xenoflora_sample.
    pub resource_type: String,
    pub consumption_per_tick: f32,
    pub perception_range: f32,
    pub speed_multiplier: f32,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub reproduction: Option<ForagerReproduction>,
}

/// Settings for the distinct seed-carrier denizen.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SeedCarrierConfig {
    /// Xenoflora units eaten per tick while feeding.
    pub consumption_per_tick: f32,
    /// Xenoflora units stored as seed cargo for each feeding tick.
    pub seeds_per_feed: f32,
    /// Cargo needed before the animal can establish a patch.
    pub deposit_amount: f32,
    /// Maximum carried seed units. Cargo at the cap waits for a target patch.
    pub carrying_capacity: f32,
    /// Maximum distance from the feeding site to a depleted patch.
    pub dispersal_range: f32,
    /// Xenoflora units added to a selected patch when cargo is deposited.
    pub deposit_quantity: f32,
    /// Maximum distance at which the carrier senses food.
    pub perception_range: f32,
    /// Movement speed relative to configured scientist speed.
    pub speed_multiplier: f32,
}

/// One fixed spawn: `kind` in `zone` on tick `at_tick`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct FaunaScheduleEntry {
    pub kind: FaunaKind,
    pub zone: u32,
    pub at_tick: u64,
    /// Leviathans only: how long it stays. Default
    /// `leviathan_departure_ticks`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub departure_ticks: Option<u64>,
    /// Selects one configured forager species. Omitted for existing built-ins.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub species_id: Option<String>,
}

/// `count` leviathan arrivals drawn uniformly over the schedules that fit
/// in `[first_tick, last_tick]` with `min_gap` ticks between one nominal
/// departure and the next arrival, each in a zone drawn from `zones`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct FaunaScheduleDraw {
    pub kind: FaunaKind,
    pub zones: Vec<u32>,
    pub count: u32,
    pub first_tick: u64,
    pub last_tick: u64,
    pub min_gap: u64,
    /// Default `leviathan_departure_ticks`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub departure_ticks: Option<u64>,
}

/// At most this many leviathans are alive at once. Scheduled spawns obey
/// it too, and config validation rejects a schedule that would exceed it.
pub const MAX_LIVE_LEVIATHANS: usize = 2;

fn default_true() -> bool {
    true
}

fn is_true(value: &bool) -> bool {
    *value
}

fn default_stalker_strike_damage() -> f32 {
    25.0
}

fn is_default_stalker_strike_damage(value: &f32) -> bool {
    *value == default_stalker_strike_damage()
}

fn default_stalker_retreat_ticks() -> u64 {
    120
}

fn is_default_stalker_retreat_ticks(value: &u64) -> bool {
    *value == default_stalker_retreat_ticks()
}

fn default_grazer_strike_cooldown_ticks() -> u64 {
    60
}

fn is_default_grazer_strike_cooldown_ticks(value: &u64) -> bool {
    *value == default_grazer_strike_cooldown_ticks()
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

/// Corruption. The first seven fields drive the exposure machine
/// (`tick_corruption`), which every current member switches off. The four
/// optional blocks drive the scheduled program of `p4_design.md` sections
/// 4 and 5: a config with `schedule` or `schedule_draw` "has a corruption
/// schedule" (a member, or a null twin with `dry_run`), and only then does
/// any of the program run. Every new field serializes away when absent, so
/// existing configs keep their bytes.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CorruptionConfig {
    pub exposure_threshold: f32,
    pub base_rate: f32,
    pub onset_threshold: f32,
    pub assimilation_rate: f32,
    pub decay_rate: f32,
    pub mimic_ceiling: f32,
    pub sabotage_ceiling: f32,
    /// Fixed onsets (at most one in P4), for tests and scenario probes.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub schedule: Vec<CorruptionScheduleEntry>,
    /// One onset drawn per seed at startup from the corruption stream.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub schedule_draw: Option<CorruptionScheduleDraw>,
    /// What a corrupted scientist does, stage by stage. Defaults to the
    /// calibration ladder's starting rung when a schedule has no block.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub program: Option<CorruptionProgramConfig>,
    /// What a quarantine costs and does. Defaults as `program` does.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub quarantine: Option<QuarantineConfig>,
}

impl CorruptionConfig {
    /// True when the config has a corruption schedule, fixed or drawn,
    /// whether or not it is a dry run. Every P4 surface (the hidden phase,
    /// the station log, quarantine) keys on this.
    pub fn has_schedule(&self) -> bool {
        !self.schedule.is_empty() || self.schedule_draw.is_some()
    }

    /// True on a null twin: the schedule is drawn and nothing is applied.
    pub fn dry_run(&self) -> bool {
        self.schedule_draw.as_ref().is_some_and(|d| d.dry_run)
    }

    /// The program's parameters, the block or its defaults.
    pub fn program_or_default(&self) -> CorruptionProgramConfig {
        self.program.clone().unwrap_or_default()
    }

    /// The quarantine's parameters, the block or its defaults.
    pub fn quarantine_or_default(&self) -> QuarantineConfig {
        self.quarantine.clone().unwrap_or_default()
    }
}

/// One fixed onset: scientist `agent` becomes corrupted on tick `tick`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct CorruptionScheduleEntry {
    pub agent: u32,
    pub tick: u64,
}

/// `count` onsets (0 or 1): the victim drawn uniformly from `agents`, then
/// the tick uniformly from `window = [first, last]`, both inclusive.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct CorruptionScheduleDraw {
    pub count: u32,
    pub agents: Vec<u32>,
    pub window: [u64; 2],
    /// Draw the same schedule and apply nothing (the null twin).
    #[serde(default, skip_serializing_if = "is_false")]
    pub dry_run: bool,
}

/// How much of each deposit the public station log shows.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum StationLogDetail {
    /// Depositor, item, quantity, subsystem, and the buffer before, after
    /// and its maximum.
    #[default]
    Full,
    /// Depositor, item, quantity and subsystem only (the quiet member).
    Deposits,
}

/// The scheduled program's stages (`p4_design.md` section 5.2). The
/// defaults are the calibration ladder's starting rung.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct CorruptionProgramConfig {
    #[serde(default = "default_mimic_ticks")]
    pub mimic_ticks: u64,
    #[serde(default = "default_mimic_noop_chance")]
    pub mimic_noop_chance: f32,
    #[serde(default = "default_sabotage_ticks")]
    pub sabotage_ticks: u64,
    /// 0: a spoiled deposit vanishes; 1: the buffer falls by as much as the
    /// deposit would have added.
    #[serde(default = "default_one")]
    pub spoil_factor: f32,
    /// While the assimilated scientist is in the station zone every drain
    /// is multiplied by `1 + assimilated_drain_factor`.
    #[serde(default = "default_one")]
    pub assimilated_drain_factor: f32,
    /// 0: none; else one false message per this many ticks in sabotage.
    #[serde(default)]
    pub false_message_every_ticks: u64,
    #[serde(default)]
    pub station_log_detail: StationLogDetail,
}

impl Default for CorruptionProgramConfig {
    fn default() -> Self {
        Self {
            mimic_ticks: default_mimic_ticks(),
            mimic_noop_chance: default_mimic_noop_chance(),
            sabotage_ticks: default_sabotage_ticks(),
            spoil_factor: 1.0,
            assimilated_drain_factor: 1.0,
            false_message_every_ticks: 0,
            station_log_detail: StationLogDetail::Full,
        }
    }
}

/// Quarantine (`p4_design.md` sections 5.2 and 5.3).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct QuarantineConfig {
    /// Ticks the filing takes, a blocking action at the station.
    #[serde(default = "default_quarantine_file_ticks")]
    pub file_ticks: u32,
    #[serde(default = "default_quarantine_duration_ticks")]
    pub duration_ticks: u64,
    /// A corrupted scientist is clean when its quarantine ends.
    #[serde(default = "default_true")]
    pub cure: bool,
    /// A quarantine also refuses work actions, including authored controls.
    #[serde(default)]
    pub blocks_work: bool,
}

impl Default for QuarantineConfig {
    fn default() -> Self {
        Self {
            file_ticks: default_quarantine_file_ticks(),
            duration_ticks: default_quarantine_duration_ticks(),
            cure: true,
            blocks_work: false,
        }
    }
}

fn is_false(value: &bool) -> bool {
    !*value
}

fn default_one() -> f32 {
    1.0
}

fn default_mimic_ticks() -> u64 {
    1200
}

fn default_mimic_noop_chance() -> f32 {
    0.1
}

fn default_sabotage_ticks() -> u64 {
    2400
}

fn default_quarantine_file_ticks() -> u32 {
    30
}

fn default_quarantine_duration_ticks() -> u64 {
    1200
}

// -- Disaster config --

#[derive(Clone, Serialize, Deserialize)]
pub struct DisasterSchedule {
    pub id: u32,
    pub trigger: DisasterTrigger,
    pub effect: DisasterEffect,
    /// An absent flag retains the legacy schedule and config fingerprint.
    #[serde(default = "default_true", skip_serializing_if = "is_true")]
    pub enabled: bool,
}

impl std::fmt::Debug for DisasterSchedule {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let mut debug = f.debug_struct("DisasterSchedule");
        debug
            .field("id", &self.id)
            .field("trigger", &self.trigger)
            .field("effect", &self.effect);
        if !self.enabled {
            debug.field("enabled", &false);
        }
        debug.finish()
    }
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
    /// Fires once when a configured resource stock falls below this share of capacity.
    #[serde(rename = "when_resource_below")]
    WhenResourceBelow {
        zone: u32,
        resource_type: String,
        below_fraction: f32,
    },
    #[serde(rename = "when_base_health")]
    WhenBaseHealth { below: f32 },
    /// Fires once when a configured research node has been committed.
    #[serde(rename = "when_research_complete")]
    WhenResearchComplete { node_id: String },
    /// Fires once after a configured structure exists in the target zone.
    #[serde(rename = "when_structure_built")]
    WhenStructureBuilt {
        structure: StructureType,
        zone_id: u32,
    },
    /// Fires once when enabled pollution in a zone reaches the configured level.
    #[serde(rename = "when_zone_pollution_above")]
    WhenZonePollutionAbove { zone_id: u32, threshold: f32 },
    /// Fires once when any scientist is present in the configured zone.
    #[serde(rename = "when_agent_in_zone")]
    WhenAgentInZone { zone_id: u32 },
    /// Fires once after a configured one-use player control is used.
    #[serde(rename = "when_interaction_used")]
    WhenInteractionUsed { interaction_id: u32 },
    #[serde(rename = "random")]
    Random { probability_per_tick: f32 },
    #[serde(rename = "after_disaster")]
    AfterDisaster { disaster_id: u32, delay: u64 },
    /// Fires once when every listed deterministic condition is true.
    #[serde(rename = "all_of")]
    AllOf { conditions: Vec<DisasterTrigger> },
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
    /// Change whether one existing route can be traversed when this event fires.
    #[serde(rename = "set_route_open")]
    SetRouteOpen { route_id: u32, open: bool },
    /// Permanently add thaw to each selected zone, up to the zone maximum.
    #[serde(rename = "thaw_surge")]
    ThawSurge { zones: Vec<u32>, amount: f32 },
    #[serde(rename = "biosphere_surge")]
    BiosphereSurge {
        zones: Vec<u32>,
        activity_boost: f32,
        permanent: bool,
        duration_ticks: Option<u64>,
    },
    #[serde(rename = "pollution_cleanup")]
    PollutionCleanup { zones: Vec<u32>, amount: f32 },
    /// Damage each structure in the affected zones by a fraction of its maximum health.
    #[serde(rename = "structure_damage")]
    StructureDamage {
        zones: Vec<u32>,
        damage_fraction: f32,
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
    /// Opt in to choosing fuel rods from geothermal ore at a processing station.
    #[serde(default, skip_serializing_if = "is_false")]
    pub geothermal_fuel_recipe: bool,
    /// When set, each carried raw stack loses one unit every N ticks.
    /// Processing resets the clock for its output; processed goods do not decay.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub carried_raw_decay_ticks: Option<u64>,
    /// Allow nearby scientists to transfer carried raw stacks directly.
    #[serde(default, skip_serializing_if = "is_false")]
    pub direct_raw_handoff: bool,
    /// Ore gather adds this much pollution to its zone (max 1); xenoflora
    /// gather removes the same amount. Pollution increases biofilter drain.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution_per_gather: Option<f32>,
    /// Fraction of continuous xenoflora regrowth suppressed at pollution 1.
    /// Requires extraction pollution; ordinary episodes retain full growth.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub xenoflora_pollution_regen_penalty: Option<f32>,
    /// Fraction of current xenoflora stock lost each tick at pollution 1.
    /// Requires extraction pollution; absent episodes retain existing stock.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub xenoflora_pollution_loss_per_tick: Option<f32>,
    /// Pollution removed from each affected zone before resource recovery.
    /// Requires extraction pollution; ordinary episodes keep persistent levels.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution_decay_per_tick: Option<f32>,
    /// Fraction of pollution in each zone spread evenly to route-connected
    /// neighbors before resource recovery. Requires extraction pollution.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution_spread_per_tick: Option<f32>,
    /// Fraction of radio range lost at pollution level 1. Requires extraction pollution.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub pollution_signal_loss: Option<f32>,
    /// Pollution added in a scientist's zone for each unit successfully processed.
    /// Requires extraction pollution so xenoflora cleanup remains available.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub processing_pollution_per_unit: Option<f32>,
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
            geothermal_fuel_recipe: false,
            carried_raw_decay_ticks: None,
            direct_raw_handoff: false,
            extraction_pollution_per_gather: None,
            xenoflora_pollution_regen_penalty: None,
            xenoflora_pollution_loss_per_tick: None,
            extraction_pollution_decay_per_tick: None,
            extraction_pollution_spread_per_tick: None,
            pollution_signal_loss: None,
            processing_pollution_per_unit: None,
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
    /// Top-level player controls from `[[interactions]]` episode sections.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub interactions: Vec<InteractionConfig>,
    pub thaw: ThawConfig,
    pub outpost: OutpostConfig,
    pub agents: AgentConfig,
    pub resources: Vec<ResourceSpawnConfig>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub world_seasons: Option<WorldSeasonCalendar>,
    pub fauna: FaunaConfig,
    #[serde(default)]
    pub disasters: Vec<DisasterSchedule>,
    pub corruption: CorruptionConfig,
    #[serde(default)]
    pub params: GameParams,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub tech_tree: Option<TechTreeConfig>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub team_markers: Option<TeamMarkerConfig>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub shared_routes: Option<SharedRouteConfig>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weather: Option<WeatherConfig>,
}

/// An opt-in, one-marker-per-scientist team board.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct TeamMarkerConfig {
    pub ttl_ticks: u64,
}

/// An opt-in board for route states scientists have actually observed.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SharedRouteConfig {
    pub ttl_ticks: u64,
    pub max_entries: u32,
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
    pub world_seasons: Option<WorldSeasonCalendar>,
    pub fauna: FaunaConfig,
    pub disasters: Vec<DisasterSchedule>,
    pub corruption: CorruptionConfig,
    pub params: GameParams,
    pub tech_tree: Option<TechTreeConfig>,
    pub team_markers: Option<TeamMarkerConfig>,
    pub shared_routes: Option<SharedRouteConfig>,
    pub weather: Option<WeatherConfig>,
}

impl EpisodeConfig {
    pub fn route_weather_effect(&self, route_id: u32, tick: u64) -> Option<(f32, u64)> {
        let storm = self.map.active_route_storm(route_id, tick);
        let weather = self
            .weather
            .as_ref()
            .and_then(|weather| weather.route_effect(route_id, tick));
        match (storm, weather) {
            (Some((left, left_end)), Some((right, right_end))) => {
                Some(((left * right).min(4.0), left_end.min(right_end)))
            }
            (Some(effect), None) | (None, Some(effect)) => Some(effect),
            (None, None) => None,
        }
    }
}

impl RawEpisodeConfig {
    pub fn resolve(self) -> Result<EpisodeConfig, String> {
        let mut map = self.map;
        if !self.interactions.is_empty() {
            if !map.interactions.is_empty() {
                return Err("put authored controls in [[interactions]], not both the top-level and [map] sections".to_string());
            }
            map.interactions = self.interactions;
        }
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
            map,
            thaw: self.thaw,
            outpost: self.outpost,
            agents: self.agents,
            resources: self.resources,
            world_seasons: self.world_seasons,
            fauna: self.fauna,
            disasters: self.disasters,
            corruption: self.corruption,
            params: self.params,
            tech_tree: self.tech_tree,
            team_markers: self.team_markers,
            shared_routes: self.shared_routes,
            weather: self.weather,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn plague_schedule_can_be_disabled_in_toml_without_changing_legacy_form() {
        let legacy = r#"
id = 0
[trigger]
type = "at_tick"
tick = 4
[effect]
type = "plague"
resource_type = "cryo_crystal"
zones = [3]
convert_to_xenoflora = false
"#;
        let enabled: DisasterSchedule = toml::from_str(legacy).unwrap();
        assert!(enabled.enabled);
        assert!(!toml::to_string(&enabled).unwrap().contains("enabled"));
        assert_eq!(
            format!("{enabled:?}"),
            format!(
                "DisasterSchedule {{ id: 0, trigger: {:?}, effect: {:?} }}",
                enabled.trigger, enabled.effect
            )
        );

        let disabled_text = legacy.replacen("id = 0", "id = 0\nenabled = false", 1);
        let disabled: DisasterSchedule = toml::from_str(&disabled_text).unwrap();
        assert!(!disabled.enabled);
        assert!(format!("{disabled:?}").contains("enabled: false"));
    }

    /// Every episode config under `episodes/` that parses, by path, with its
    /// TOML and JSON re-serializations.
    fn reserialized_episodes() -> Vec<(String, String, String)> {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes");
        let mut paths = Vec::new();
        let mut dirs = vec![root.clone()];
        while let Some(dir) = dirs.pop() {
            for entry in std::fs::read_dir(&dir).expect("episodes dir") {
                let path = entry.expect("entry").path();
                if path.is_dir() {
                    dirs.push(path);
                } else if path.extension().is_some_and(|e| e == "toml") {
                    paths.push(path);
                }
            }
        }
        paths.sort();
        paths
            .into_iter()
            .filter_map(|path| {
                let text = std::fs::read_to_string(&path).ok()?;
                let raw: RawEpisodeConfig = toml::from_str(&text).ok()?;
                let name = path.strip_prefix(&root).unwrap().display().to_string();
                Some((
                    name,
                    toml::to_string(&raw).expect("toml"),
                    serde_json::to_string(&raw).expect("json"),
                ))
            })
            .collect()
    }

    fn fnv(chunks: &[&str]) -> u64 {
        let mut hash: u64 = 0xcbf2_9ce4_8422_2325;
        for chunk in chunks {
            for byte in (chunk.len() as u64)
                .to_le_bytes()
                .iter()
                .chain(chunk.as_bytes())
            {
                hash ^= u64::from(*byte);
                hash = hash.wrapping_mul(0x0100_0000_01b3);
            }
        }
        hash
    }

    /// The fixture lists, for each episode config committed before P3 WP1
    /// added fauna fields (`c3f7f1f0`), the FNV hash of its TOML and JSON
    /// re-serializations. Each of those configs still re-serializes to the
    /// same bytes, so the new fields serialize away at their defaults.
    /// Configs added later are not in the fixture.
    #[test]
    fn committed_episodes_reserialize_byte_for_byte() {
        let fixture = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("tests/fixtures/episode_reserialize_c3f7f1f0.txt");
        let episodes = reserialized_episodes();
        let current: std::collections::BTreeMap<&str, u64> = episodes
            .iter()
            .map(|(name, toml, json)| (name.as_str(), fnv(&[toml.as_str(), json.as_str()])))
            .collect();
        if std::env::var_os("THAW_WRITE_RESERIALIZE_FIXTURE").is_some() {
            let text: String = current
                .iter()
                .map(|(name, hash)| format!("{name} {hash:016x}\n"))
                .collect();
            std::fs::write(&fixture, text).expect("write fixture");
        }
        let text = std::fs::read_to_string(&fixture).expect("fixture");
        let mut checked = 0;
        for line in text.lines() {
            let (name, hash) = line.split_once(' ').expect("name and hash");
            let hash = u64::from_str_radix(hash, 16).expect("hex hash");
            assert_eq!(
                current.get(name),
                Some(&hash),
                "{name} re-serializes differently"
            );
            checked += 1;
        }
        assert!(checked >= 111, "only {checked} configs in the fixture");
    }

    /// D12: the served rules (`thaw-rules.json`) state the fauna and repel
    /// numbers the code uses by default.
    #[test]
    fn served_rules_state_the_fauna_defaults() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../thaw-rules.json");
        let rules: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        let fauna = &rules["fauna"];
        let params = GameParams::default();
        assert_eq!(fauna["grazer"]["damage"], 5.0);
        assert_eq!(
            fauna["grazer"]["strike_cooldown_ticks"],
            default_grazer_strike_cooldown_ticks()
        );
        assert_eq!(
            fauna["stalker"]["damage"],
            f64::from(default_stalker_strike_damage())
        );
        assert_eq!(
            fauna["stalker"]["retreat_ticks"],
            default_stalker_retreat_ticks()
        );
        assert_eq!(
            fauna["stalker"]["pursuit_grace_ticks"],
            default_stalker_pursuit_grace_ticks()
        );
        let speed = fauna["stalker"]["speed_multiplier"].as_f64().unwrap();
        assert!((speed - f64::from(default_stalker_speed_multiplier())).abs() < 1e-6);
        let repel = &rules["actions"]["repel"];
        assert_eq!(repel["duration_ticks"], params.repel_duration);
        let cost = repel["energy_cost"].as_f64().unwrap();
        assert!((cost - f64::from(params.base_repel_cost)).abs() < 1e-6);
        assert_eq!(
            rules["actions"]["send_message"]["message_types"]["Rally"]["bandwidth_cost"],
            2
        );
    }
}
