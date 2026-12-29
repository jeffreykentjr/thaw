//! Seat protocol: one person playing one scientist through the per-agent
//! runner (`docs/reboot/human_seat_design.md`, section 6.3).
//!
//! The runner is the server and the browser (through `thaw-bridge`) is the
//! client. Messages are JSON objects tagged by `type`:
//!
//! - `SeatServerMessage`, runner to browser: `hello`, `view`, `turn`,
//!   `result`, `clock`, `error`, `end`, `pong`. Every one carries `seq`,
//!   which increases by one per message the runner sends to the seat.
//! - `SeatClientMessage`, browser to runner: `command`, `queue`,
//!   `interrupt`, `settings`, `resume`, `ping`, `detach`.
//!
//! Every struct here refuses unknown fields, so these types are the
//! allowlist of what may reach a seat: a field added to the observation
//! later reaches no seat until it is added here, to the fixtures in
//! `tests/fixtures/seat/`, and to the Python allowlist pinned to them
//! (`tools/baselines/seat_protocol.py`).
//!
//! The view is the model's own JSON observation for the seat's scientist
//! (`openreward.observation.render_observation_json` over `fog_view`),
//! without the channel blocks and the mechanics block, plus the fog
//! tracker's memory blocks. It carries no coordinates: the model is not
//! given any, and nodes sit at zone centers. Messages reach the seat only in
//! `result.content`, the exact tool-result text the model would read.

use crate::types::{ItemType, StructureType};
use crate::wire::{
    ScenarioItemProgress, ScenarioStructureProgress, SharedRouteWire, TeamMarkerInfo,
    TeamMarkerWire,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;

/// Version of the seat message layout, sent in `hello`.
pub const SEAT_PROTOCOL_VERSION: u32 = 3;

/// Runner to browser.
// A hello is much larger than the other messages; they are decoded one at a
// time and never stored in bulk, so boxing it would only complicate matches.
#[allow(clippy::large_enum_variant)]
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum SeatServerMessage {
    Hello(SeatHello),
    View(SeatView),
    Turn(SeatTurn),
    Result(SeatResult),
    Clock(SeatClock),
    Error(SeatError),
    End(SeatEnd),
    Pong(SeatPong),
}

/// Browser to runner.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum SeatClientMessage {
    Command(SeatCommand),
    Queue(SeatQueue),
    Interrupt(SeatInterrupt),
    Settings(SeatSettings),
    Resume(SeatResume),
    Ping(SeatPing),
    Detach(SeatDetach),
}

impl SeatServerMessage {
    pub fn seq(&self) -> u64 {
        match self {
            SeatServerMessage::Hello(m) => m.seq,
            SeatServerMessage::View(m) => m.seq,
            SeatServerMessage::Turn(m) => m.seq,
            SeatServerMessage::Result(m) => m.seq,
            SeatServerMessage::Clock(m) => m.seq,
            SeatServerMessage::Error(m) => m.seq,
            SeatServerMessage::End(m) => m.seq,
            SeatServerMessage::Pong(m) => m.seq,
        }
    }
}

// ---------------------------------------------------------------------------
// hello
// ---------------------------------------------------------------------------

/// Sent on every `resume` (the first one included): everything static the
/// seat needs before its first view.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatHello {
    /// Present only on continuous controller sessions. Older seat recordings
    /// omit it and retain their original research-clock behavior.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub controller: Option<SeatController>,
    pub seq: u64,
    /// `SEAT_PROTOCOL_VERSION` of the runner.
    pub protocol: u32,
    /// The scientist this seat plays.
    pub seat: u32,
    pub session_id: String,
    pub arm: SeatArm,
    pub episode: SeatEpisode,
    pub teammates: Vec<SeatTeammate>,
    /// The seat's system prompt: the rules text and game summary a model in
    /// this seat receives.
    pub system_prompt: String,
    /// The tool schemas a model in this seat is offered.
    pub tools: Vec<SeatTool>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatController {
    pub name: String,
    pub scientists: Vec<u32>,
}

/// The clock arm and the seat's own rules for this session.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatArm {
    /// `paused`, `assigned` or `replay`.
    pub clock: String,
    /// Ticks charged per command on the assigned clock.
    pub assigned_latency_ticks: Option<u32>,
    /// Ticks per wall second charged on the replay clock.
    pub latency_replay_rate: Option<f64>,
    /// Display pace in ticks per wall second (0: unpaced).
    pub pace_tps: f64,
    pub pace_adjustable: bool,
    pub interrupts: bool,
    /// Commands the seat may queue (0: no queue).
    pub queue_max: u32,
    pub auto_wait_default: bool,
    pub messaging: bool,
    pub wake_on_message: bool,
    pub wake_on_threat: bool,
    pub fogged: bool,
    /// Seconds after a turn opens before a reminder, before the runner
    /// answers it with `wait_for` (source `timeout`), and without any client
    /// message before the session is abandoned.
    pub reminder_s: f64,
    pub timeout_s: f64,
    pub abandon_s: f64,
}

/// The map as the seat may know it: an allowlisted subset of `EpisodeInfo`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatEpisode {
    pub zones: Vec<SeatZone>,
    pub routes: Vec<SeatRoute>,
    pub outpost: SeatOutpost,
    pub agent_count: u32,
    pub max_ticks: Option<u64>,
    pub perception_range: f64,
    pub inventory_slots: u32,
    pub max_energy: f64,
    pub bandwidth_budget: SeatBandwidth,
    /// Supported public mission goals, copied from registration. Goal content
    /// is limited to objectives that the seat can explain from its filtered view.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub scenario_goal_groups: Vec<SeatScenarioGoalGroup>,
    /// The public exposure rules, from the `rules` answer. Absent when the
    /// episode has no exposure machine, so also in every episode whose
    /// corruption is scheduled and hidden.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub exposure: Option<SeatExposure>,
    /// The research graph exactly as agents get it at registration, with
    /// hidden effects already left out.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub tech_tree: Option<serde_json::Value>,
    /// The thaw centers, as in the registration answer.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub thaw_centers: Vec<SeatThawCenter>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatThawCenter {
    pub position: SeatPoint,
    pub intensity: f32,
}

/// When exposure turns into corruption, and what treatment does.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatExposure {
    /// The exposure level at which a scientist becomes corrupted.
    pub onset: f64,
    /// Present when quarantine treats exposure in this episode.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub treatment: Option<SeatTreatment>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatTreatment {
    pub file_ticks: u32,
    pub duration_ticks: u64,
    /// The patient ends clean, with no exposure.
    pub cure: bool,
    /// The patient can neither gather nor process meanwhile. Deliveries and
    /// messages are always refused.
    pub blocks_work: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatScenarioGoalGroup {
    /// True when any listed goal completes this group; false means all listed
    /// goals are required. Ordinary top-level goals are single-goal groups.
    pub any_of: bool,
    pub goals: Vec<SeatScenarioGoal>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case", deny_unknown_fields)]
pub enum SeatScenarioGoal {
    DeliverItemQuantity {
        item: ItemType,
    },
    BuildStructure {
        structure: StructureType,
        zone_id: u32,
    },
    CompleteResearch {
        node_ids: Vec<String>,
    },
    CompleteAnyResearch {
        node_ids: Vec<String>,
    },
    MaintainThroughput {
        min_rate: f32,
        for_ticks: u64,
    },
    RecoverFromPlague {
        resource_type: String,
        recovery_ticks: u64,
    },
    CleanZonePollution {
        zone_id: u32,
        max_level: f32,
    },
    MaintainStructureHealth {
        structure: StructureType,
        zone_id: u32,
        min_health_fraction: f32,
    },
    SurviveTicks {
        ticks: u64,
    },
    RepelLeviathan {
        max_ticks: u64,
    },
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatPoint {
    pub x: f64,
    pub y: f64,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatZone {
    pub zone_id: u32,
    pub name: Option<String>,
    pub position: SeatPoint,
    pub initial_terrain: String,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatRoute {
    pub route_id: u32,
    pub zone_a: u32,
    pub zone_b: u32,
    pub length: f64,
    pub initial_terrain: String,
    pub initial_traversable: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatOutpost {
    pub zone_id: u32,
    pub position: SeatPoint,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatBandwidth {
    pub max: u32,
    pub refill_per_tick: u32,
    pub refill_every_ticks: u32,
    #[serde(default, skip_serializing_if = "is_zero_u32")]
    pub delivery_delay_ticks: u32,
    #[serde(default, skip_serializing_if = "is_zero_f32")]
    pub drop_chance: f32,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub range_limit: Option<f32>,
    #[serde(default, skip_serializing_if = "is_zero_f32")]
    pub payload_corruption_chance: f32,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ping_cost: Option<u32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub channels: Option<Vec<String>>,
}

fn is_zero_f32(value: &f32) -> bool {
    *value == 0.0
}

fn is_zero_u32(value: &u32) -> bool {
    *value == 0
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatTeammate {
    pub agent_id: u32,
    /// Persistent name ("Survey-1", "Luna-A").
    pub name: String,
    /// `scripted`, `model` or `human` when the arm discloses it (D10).
    pub kind: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatTool {
    pub name: String,
    pub description: String,
    /// The tool's JSON Schema, as the model receives it.
    pub parameters: Value,
}

// ---------------------------------------------------------------------------
// view
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatView {
    pub seq: u64,
    pub tick: u64,
    pub obs: SeatObservation,
}

/// The model's JSON observation for the seat's scientist, allowlisted.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatObservation {
    /// Actual delivered payloads on continuous sessions, never send intentions.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub radio: Vec<SeatRadioMessage>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub orders: Vec<SeatOrder>,
    /// Exact self positions from explicitly granted scientists only.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub controlled_scientists: Vec<SeatControlledScientist>,
    pub tick: u64,
    pub sim_time: f64,
    pub agent: SeatSelf,
    pub available_actions: SeatAvailableActions,
    pub base: SeatBase,
    pub team: Vec<SeatTeamEntry>,
    #[serde(default)]
    pub world: Vec<SeatZoneView>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub visible_structures: Vec<SeatStructureView>,
    pub extraction: Option<SeatExtraction>,
    #[serde(default)]
    pub visible_routes: Vec<SeatRouteView>,
    #[serde(default)]
    pub visible_fauna: Vec<SeatFaunaView>,
    #[serde(default)]
    pub events: Vec<String>,
    /// Bounded history from granted observations, retaining event-time data
    /// for presentation between UI refreshes. Never sourced from a spectator.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub observed_events: Vec<SeatObservedEvent>,
    /// The memory affordance (fog arms): every node the scientist has seen
    /// or been told about.
    #[serde(default)]
    pub known_nodes: Vec<SeatKnownNode>,
    /// Zones the scientist has never seen (fog arms).
    #[serde(default)]
    pub unseen_zones: Vec<u32>,
    /// The public station log (P4, 0.10.0): only on configs with a
    /// corruption schedule.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub station_log: Option<Vec<SeatStationLogEntry>>,
    /// Every scientist's quarantine (P4, 0.10.0): only on configs with a
    /// corruption schedule or where quarantine treats exposure corruption.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub quarantined_until: Option<Vec<SeatQuarantinedUntil>>,
    /// Opt-in team board copied from this scientist's filtered observation.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub team_markers: Vec<TeamMarkerWire>,
    /// Public outpost stock on episodes with the raw cache enabled.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub raw_cache: Option<SeatRawCache>,
    /// Team progress for configured delivered-goods goals, from this
    /// scientist's already filtered observation.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scenario_item_progress: Option<Vec<ScenarioItemProgress>>,
    /// Team progress for configured structure-building goals, from this
    /// scientist's already filtered observation.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scenario_structure_progress: Option<Vec<ScenarioStructureProgress>>,
    /// Team-public research choices already committed in this episode.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub research_unlocked: Option<Vec<String>>,
    /// Hidden effects of committed research, revealed to the team.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub research_revealed_effects: Option<Vec<crate::wire::ResearchEffectReveal>>,
    /// Branches the player has chosen, committed or not. Only a host that
    /// holds deliveries until a choice is made fills it.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub research_chosen: Vec<String>,
    /// Pollution goal progress for target zones visible in this scientist's
    /// already filtered observation. Hidden target zones are omitted.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scenario_pollution_progress: Option<Vec<crate::wire::ScenarioPollutionProgress>>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scenario_structure_health_progress:
        Option<Vec<crate::wire::ScenarioStructureHealthProgress>>,
    /// Deliberately published route observations, not current hidden route truth.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub shared_routes: Vec<SharedRouteWire>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatObservedEvent {
    pub text: String,
    pub kind: String,
    pub tick: u64,
    pub zones: Vec<u32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub effect: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub fauna: Option<SeatEventFauna>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatEventFauna {
    pub fauna_id: Option<u32>,
    pub agent: Option<u32>,
    pub energy_lost: Option<f32>,
    #[serde(default)]
    pub contributors: Vec<u32>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatControlledScientist {
    pub scientist: u32,
    pub position: SeatPoint,
    pub zone: Option<u32>,
    pub energy: f64,
    pub action: String,
    /// While it builds, its own progress report: "started CommRelay,
    /// ticks_remaining=120", then "ticks_remaining=119" and so on.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub build: Option<String>,
    /// This scientist's own exposure and phase, only in an episode with
    /// `SeatEpisode::exposure`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub exposure: Option<f64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub corruption_phase: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatOrder {
    pub scientist: u32,
    pub description: String,
    pub phase: String,
    pub started_tick: u64,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatRadioMessage {
    pub sender: u32,
    pub tick: u64,
    pub received_tick: u64,
    pub payload: Value,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatRawCache {
    pub slots: Vec<SeatRawSlot>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatRawSlot {
    pub slot_index: u32,
    pub item_type: Option<String>,
    pub quantity: u32,
    pub quality: f64,
}

/// One deposit at the station, as the model's observation shows it. The
/// buffer fields are null under `station_log_detail = "deposits"`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatStationLogEntry {
    pub tick: u64,
    pub agent_id: u32,
    pub item: String,
    pub quantity: u32,
    pub subsystem: String,
    pub buffer_before: Option<f64>,
    pub buffer_after: Option<f64>,
    pub buffer_max: Option<f64>,
}

/// One scientist's quarantine: the first tick it is free again, or null.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatQuarantinedUntil {
    pub agent_id: u32,
    pub until_tick: Option<u64>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatSelf {
    /// The scientist's own observed location; never another seat's position.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub position: Option<SeatPoint>,
    pub id: u32,
    pub zone: Option<u32>,
    pub zone_terrain: Option<String>,
    pub zone_thaw_level: Option<f64>,
    pub energy: f64,
    pub max_energy: f64,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub perception_range: Option<f64>,
    pub location: Option<SeatLocation>,
    pub inventory: Vec<SeatSlot>,
    /// Passed because the model's renderer shows it (D15). On a config
    /// with a corruption schedule it is null and the exposure 0
    /// (`p4_design.md` section 7.3); legacy configs are unchanged.
    pub corruption_phase: Option<String>,
    #[serde(default)]
    pub biosphere_exposure: f64,
    /// The sim's latched outcome of the scientist's own last action, as the
    /// model reads it.
    pub last_action_outcome: Option<Value>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatLocation {
    /// `in_zone` or `on_route`.
    pub kind: String,
    pub zone_id: Option<u32>,
    pub route_id: Option<u32>,
    pub progress: Option<f64>,
    pub heading_to_zone: Option<u32>,
    pub commanded_target_zone: Option<u32>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatSlot {
    pub slot: u32,
    pub item: Option<String>,
    pub quantity: f64,
    pub quality: f64,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatAvailableActions {
    pub can_gather: Vec<SeatGatherOption>,
    /// The sim's own process options for the scientist.
    pub can_process: Vec<Value>,
    /// The sim's own deposit options for the scientist.
    pub can_deposit: Vec<Value>,
    /// Placement candidate is the acting scientist's own observed position.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub can_build: Option<SeatBuildInfo>,
    /// Structures this scientist may repair, with the material the repair consumes.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_repair: Vec<SeatRepairTarget>,
    pub can_move: bool,
    pub can_repel: Option<Value>,
    /// Messaging arms: the budget left and the teammates in comm range.
    pub can_send_message: Option<SeatSendInfo>,
    /// The sim's own quarantine option (P4, 0.10.0): only on configs with a
    /// corruption schedule or where quarantine treats exposure corruption,
    /// when the scientist can file one now.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub can_quarantine: Option<Value>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub can_set_team_marker: Option<TeamMarkerInfo>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_store_raw: Vec<u32>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_take_raw: Vec<u32>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_maintain: Vec<String>,
    /// Routes in this scientist's filtered view that it may publish to the
    /// team route board now.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_publish_route: Vec<u32>,
    /// Teammates in sight and reach who can take one of this scientist's
    /// raw stacks now (episodes with direct raw handoff). Absent on older
    /// recordings, which decode as no offer.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_give_raw: Vec<SeatRawHandoffTarget>,
    /// World controls currently offered to this scientist.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_interact: Vec<SeatInteractionOffer>,
}

/// One teammate this scientist may hand a raw stack to, as the model's
/// observation offers it: the sim lists only teammates inside both the
/// handoff reach and this scientist's own sight.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatRawHandoffTarget {
    pub agent_id: u32,
    /// The teammate's position, which this scientist sees.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub position: Option<SeatPoint>,
    /// This scientist's own inventory slots that hold raw material.
    pub raw_inventory_slots: Vec<u32>,
}

/// A legal repair target in this scientist's filtered view.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatRepairTarget {
    pub structure_id: u32,
    pub structure_type: String,
    #[serde(default = "seat_build_material")]
    pub material_item: String,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatBuildInfo {
    pub position: SeatPoint,
    pub buildable: Vec<SeatBuildOption>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatBuildOption {
    pub structure_type: String,
    pub material_cost: u32,
    #[serde(default = "seat_build_material")]
    pub material_item: String,
    pub can_afford: bool,
    #[serde(default = "seat_build_unlocked")]
    pub unlocked: bool,
    pub duration_ticks: Option<u64>,
}

fn seat_build_material() -> String {
    "building_material".into()
}

fn seat_build_unlocked() -> bool {
    true
}

/// An episode-authored control shown only to the scientist who can use it.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatInteractionOffer {
    pub interaction_id: u32,
    pub name: String,
    pub description: String,
    pub zone_id: u32,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub cost_item: Option<String>,
    pub available: bool,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub unavailable_reason: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatGatherOption {
    pub node_id: Option<u64>,
    pub resource_type: Option<String>,
    pub estimated_quantity: Option<f64>,
    pub estimated_quality: Option<f64>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatSendInfo {
    pub bandwidth_remaining: Option<f64>,
    pub agents_in_comm_range: Vec<u32>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatBase {
    pub integrity: f64,
    pub integrity_state: String,
    pub subsystems: SeatSubsystems,
    pub n_offline: u32,
    pub integrity_drain_floor_when_offline_per_tick: Option<f64>,
    pub integrity_drain_floor_is_lower_bound: bool,
    pub power_recovery_window: bool,
    /// How many processing lines the station has and how many are in use.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub processing: Option<SeatProcessing>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatProcessing {
    pub slots: u32,
    pub busy: u32,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatSubsystems {
    pub thermal: SeatSubsystem,
    pub power: SeatSubsystem,
    pub biofilter: SeatSubsystem,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatSubsystem {
    pub buffer: f64,
    pub buffer_max: f64,
    pub health: f64,
    pub operational: bool,
    pub status: String,
    pub offline_effect: Option<String>,
}

/// One teammate as the model's team block shows it. Under fog: in view (by
/// zone) or last seen (zone and tick). Under full vision: the model's full
/// team entry. Fields a variant does not use are absent.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatTeamEntry {
    pub agent_id: Option<u32>,
    pub in_view: Option<bool>,
    pub zone: Option<u32>,
    pub route_id: Option<u32>,
    pub action: Option<String>,
    pub is_exhausted: Option<bool>,
    pub last_seen_zone: Option<u32>,
    pub last_seen_tick: Option<u64>,
    pub energy: Option<f64>,
    pub max_energy: Option<f64>,
    pub corruption_phase: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatZoneView {
    pub zone_id: Option<u32>,
    pub thaw_level: Option<f64>,
    pub biosphere_activity: Option<f64>,
    pub has_leviathan: Option<bool>,
    pub noise_level: Option<f64>,
    pub resources: Vec<SeatNodeView>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub terrain: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution: Option<f64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weather_active: Option<bool>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weather_energy_drain_per_tick: Option<f64>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatStructureView {
    pub structure_id: u32,
    pub position: SeatPoint,
    pub structure_type: String,
    pub health_fraction: f32,
    pub operational: bool,
}

/// A node in view, with the sim's noisy estimates.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatNodeView {
    pub node_id: Option<u64>,
    #[serde(rename = "type")]
    pub resource_type: Option<String>,
    pub quantity: Option<f64>,
    pub quality: Option<f64>,
    pub quantity_max: Option<f64>,
    pub regen_rate: Option<f64>,
    pub accessible: bool,
    pub gathered_by: Option<u32>,
    /// The zone thaw level at which this deposit opens, when it needs one.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub opens_at_thaw: Option<f64>,
    /// The zone thaw level at which this deposit melts away.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub melts_at_thaw: Option<f64>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatExtraction {
    pub heat_cells: Option<Value>,
    pub fuel_rods: Option<Value>,
    pub filter_compound: Option<Value>,
    pub ticks_until_extraction: Option<u64>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatRouteView {
    pub route_id: Option<u32>,
    pub traversable: bool,
    pub terrain: Option<String>,
    /// Active route-storm movement multiplier, below 1 when the route is slow.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub movement_speed_multiplier: Option<f32>,
    /// Exclusive end tick of the active slowdown.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub slowdown_ends_at_tick: Option<u64>,
}

/// A fauna in view, as the model's observation shows it.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatFaunaView {
    pub fauna_id: Option<u32>,
    pub zone_id: Option<u32>,
    /// Current observed position. Older recordings provide only a zone.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub position: Option<SeatPoint>,
    pub fauna_type: Option<String>,
    pub behavior_state: Option<String>,
    pub apparent_target: Option<u32>,
    pub departs_in_ticks: Option<u64>,
    pub repel_points: Option<u32>,
    pub repel_window_remaining: Option<u64>,
    pub strike_ready: Option<bool>,
    pub repel_threshold: Option<u32>,
}

/// One entry of the memory affordance, as the model reads it.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatKnownNode {
    pub node_id: Option<u64>,
    pub zone: Option<u32>,
    #[serde(rename = "type")]
    pub resource_type: Option<String>,
    pub quantity: f64,
    pub quantity_max: Option<f64>,
    pub regen_rate: Option<f64>,
    pub accessible: bool,
    pub known_at_tick: u64,
    /// `seen` or `told by <agent> at tick <t>`.
    pub source: String,
}

// ---------------------------------------------------------------------------
// turns, results, clock
// ---------------------------------------------------------------------------

/// The seat must decide. The world does not move on the paused and
/// assigned clocks until it does.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatTurn {
    pub seq: u64,
    /// Unique per session; a command must name the open turn.
    pub turn_id: u64,
    pub tick: u64,
    /// `start`, `command_landed`, `wait_ended`, `answered`, `refused`.
    pub reason: String,
    /// The tools a model in this seat may call on this turn.
    pub tools: Vec<String>,
    pub queue_len: u32,
    pub reminder_in_s: f64,
    pub timeout_in_s: f64,
    /// True when this resends an open turn as a reminder.
    pub reminded: bool,
}

/// What became of a turn's call. Sent when the tool result exists, which is
/// the seat's next turn (the moment a model reads it).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatResult {
    pub seq: u64,
    pub turn_id: u64,
    pub tool: String,
    pub arguments: Value,
    /// `click`, `key`, `composer` (the client's), `queue`, `auto`,
    /// `timeout` (the runner's), `bot`.
    pub source: String,
    /// The tool-result text the model would read: an observation JSON with
    /// the inbox and receipts, or an error.
    pub content: String,
    pub charge_ticks: Option<u64>,
    pub decided_tick: Option<u64>,
    pub land_tick: Option<u64>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatClock {
    pub seq: u64,
    pub tick: u64,
    /// `your_turn`, `running`, `waiting_on_team`, `paused_disconnected`,
    /// `ended`. Never names a teammate.
    pub state: String,
    pub pace_tps: f64,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatError {
    pub seq: u64,
    /// `stale_turn`, `no_open_turn`, `tool_not_offered`, `queue_full`,
    /// `not_in_this_arm`, `bad_message`.
    pub code: String,
    pub message_type: Option<String>,
    pub turn_id: Option<u64>,
    pub text: String,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatEnd {
    pub seq: u64,
    /// The runner's outcome (`win`, `loss`, `abandoned`, ...).
    pub outcome: String,
    pub survival_ticks: Option<u64>,
    /// The episode's score summary (after the end, nothing is hidden).
    pub score: Value,
    /// Filled by the launcher for the spectator reveal; the runner leaves it
    /// empty.
    pub reveal_token: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatPong {
    pub seq: u64,
    pub nonce: u64,
}

// ---------------------------------------------------------------------------
// client messages
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatCommand {
    pub turn_id: u64,
    pub tool: String,
    /// The tool's arguments in the model's shape (a JSON object).
    pub arguments: Value,
    /// `click`, `key`, `composer`, or `bot` for a headless client.
    pub source: String,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatQueuedCommand {
    pub tool: String,
    pub arguments: Value,
    pub source: String,
}

/// Replaces the seat's queue (an empty list clears it).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatQueue {
    pub commands: Vec<SeatQueuedCommand>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatInterrupt {}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatSettings {
    pub auto_wait: Option<bool>,
    pub pace_tps: Option<f64>,
}

/// Attach or reattach; the runner answers with `hello`, the results after
/// `last_seq`, the latest view and the open turn.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatResume {
    pub last_seq: u64,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatPing {
    pub nonce: u64,
}

/// Sent by the bridge when the seat's WebSocket closes.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SeatDetach {}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_tagged_message_refuses_an_unknown_field() {
        let ok = r#"{"type":"ping","nonce":7}"#;
        let msg: SeatClientMessage = serde_json::from_str(ok).unwrap();
        assert_eq!(msg, SeatClientMessage::Ping(SeatPing { nonce: 7 }));
        let extra = r#"{"type":"ping","nonce":7,"agent_id":1}"#;
        assert!(serde_json::from_str::<SeatClientMessage>(extra).is_err());
        let unknown = r#"{"type":"spectate"}"#;
        assert!(serde_json::from_str::<SeatClientMessage>(unknown).is_err());
    }

    #[test]
    fn new_mission_goals_round_trip_and_refuse_private_fields() {
        for text in [
            r#"{"type":"maintain_throughput","min_rate":0.5,"for_ticks":20}"#,
            r#"{"type":"recover_from_plague","resource_type":"XenofloraSample","recovery_ticks":60}"#,
            r#"{"type":"complete_any_research","node_ids":["survey","power_focus"]}"#,
        ] {
            let goal: SeatScenarioGoal = serde_json::from_str(text).unwrap();
            assert_eq!(
                serde_json::from_str::<SeatScenarioGoal>(&serde_json::to_string(&goal).unwrap())
                    .unwrap(),
                goal
            );
            let mut value: serde_json::Value = serde_json::from_str(text).unwrap();
            value["hidden_schedule"] = serde_json::json!([7200]);
            assert!(serde_json::from_value::<SeatScenarioGoal>(value).is_err());
        }
    }

    #[test]
    fn an_empty_variant_round_trips() {
        let msg = SeatClientMessage::Detach(SeatDetach {});
        let text = serde_json::to_string(&msg).unwrap();
        assert_eq!(text, r#"{"type":"detach"}"#);
        assert_eq!(
            serde_json::from_str::<SeatClientMessage>(&text).unwrap(),
            msg
        );
    }

    #[test]
    fn repair_offers_are_optional_and_keep_custom_material_names() {
        let legacy: SeatAvailableActions = serde_json::from_value(serde_json::json!({
            "can_gather": [],
            "can_process": [],
            "can_deposit": [],
            "can_move": false,
            "can_repel": null,
            "can_send_message": null
        }))
        .unwrap();
        assert!(legacy.can_repair.is_empty());

        let offered: SeatAvailableActions = serde_json::from_value(serde_json::json!({
            "can_gather": [],
            "can_process": [],
            "can_deposit": [],
            "can_repair": [{
                "structure_id": 12,
                "structure_type": "CommRelay",
                "material_item": "glass"
            }],
            "can_move": false,
            "can_repel": null,
            "can_send_message": null
        }))
        .unwrap();
        assert_eq!(offered.can_repair[0].material_item, "glass");
    }
}
