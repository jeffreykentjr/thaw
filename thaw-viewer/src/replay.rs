//! Episode data model and time sampling.
//!
//! A bundled or exported replay.json fills the model at once, a spectator
//! recording or live stream appends frames as they come (see `adapter.rs`
//! and `live.rs`). A stream that goes back in time (a restored snapshot)
//! cuts the timeline back first. Frames may leave out slow-changing parts
//! (zones, buffers, nodes); `push_frame` carries the previous values forward
//! so every stored frame is complete.

use std::any::Any;
use std::collections::BTreeMap;
use std::sync::Arc;

use bevy::prelude::*;
use serde::Deserialize;

/// Replay compiled into the binary so the viewer runs without file access,
/// which is what the wasm build needs.
pub const SAMPLE_REPLAY: &str = include_str!("../assets/sample_replay.json");

#[derive(Debug, Clone, Default, Deserialize)]
pub struct Replay {
    pub episode: EpisodeInfo,
    #[serde(default)]
    pub subsystems: BTreeMap<String, SubsystemInfo>,
    #[serde(default)]
    pub has_buffers: bool,
    #[serde(default)]
    pub map: MapData,
    #[serde(default)]
    pub frames: Vec<Frame>,
    /// Frames still arriving (live stream). Not in replay.json.
    #[serde(skip)]
    pub live: bool,
    /// Bumped whenever the model is replaced, so views can rebuild.
    #[serde(skip)]
    pub generation: u64,
    /// How many of those generations only added a discovered resource to the
    /// shift in progress.
    #[serde(skip)]
    pub discoveries: u64,
    /// Bumped by every `push_frame`, and `rewinds` by every one that cut
    /// the timeline back, so a cache of values worked out from the frames
    /// knows what may have changed (`iso_world::ClipMemo`).
    #[serde(skip)]
    pub revision: u64,
    #[serde(skip)]
    pub rewinds: u64,
    /// Tables derived from the frames (visibility, memory), extended by
    /// `push_frame` as frames arrive. They survive a model reset, emptied.
    #[serde(skip)]
    pub derived: DerivedTables,
    /// Values of pure presentation functions that many systems ask for at
    /// the same tick (`memo_vec2`).
    #[serde(skip)]
    pub memo: Memo,
    /// Ground heights already worked out (`iso_surface::HeightMemo`).
    #[serde(skip)]
    pub height_memo: crate::art::iso_surface::HeightMemo,
    /// Visible ground heights already worked out
    /// (`iso_surface::GroundMemo`).
    #[serde(skip)]
    pub ground_memo: crate::art::iso_surface::GroundMemo,
    /// Eased body positions already worked out (`motion_plan::PathMemo`).
    #[serde(skip)]
    pub path_memo: crate::art::motion_plan::PathMemo,
    /// Suit headings already worked out (`ego::TurnMemo`).
    #[serde(skip)]
    pub turn_memo: crate::ego::TurnMemo,
    /// Spectator state beyond the model frames (weather, pollution,
    /// corruption stages), for the world rendering. Empty for a source that
    /// does not carry it.
    #[serde(skip)]
    pub world: crate::worldstate::WorldTrack,
}

/// What `Replay::memo_vec2` keys a value by: what it is, the scientist,
/// the tick's bits, the view's window and a fingerprint of the view.
pub type MemoKey = (u8, usize, u32, bool, u64);

/// A bounded store of values computed from the frames, so a function that
/// many systems call for the same scientist at the same tick (the drawn
/// position with its avoidance step) runs once. It is emptied whenever the
/// frames change and when it grows past `MEMO_LIMIT`, so it never answers
/// from frames it was not computed from, and it only stores what the
/// function would return: a capture with or without it draws the same.
#[derive(Default)]
pub struct Memo(std::sync::Mutex<MemoState>);

#[derive(Default)]
struct MemoState {
    frames: (usize, u64, u64),
    values: std::collections::HashMap<MemoKey, Vec2>,
    positions: std::collections::HashMap<u32, Arc<[Option<Vec2>]>>,
    /// What stands on the map that a walker goes round, as last drawn, and
    /// how many times the view started over with it.
    walls: Arc<crate::art::places::Solids>,
    restarts: u64,
}

impl Memo {
    /// The scenery now on the map (`art::places`). Drawn positions worked
    /// out against the old scenery are dropped.
    pub(crate) fn put_up(&self, walls: crate::art::places::Solids, restart: bool) {
        if let Ok(mut state) = self.0.lock() {
            state.clear();
            state.walls = Arc::new(walls);
            state.restarts += u64::from(restart);
        }
    }

    pub(crate) fn walls(&self) -> Arc<crate::art::places::Solids> {
        self.0.lock().map(|s| s.walls.clone()).unwrap_or_default()
    }

    pub(crate) fn restarts(&self) -> u64 {
        self.0.lock().map_or(0, |s| s.restarts)
    }
}

/// Entries the memo holds before it starts over.
const MEMO_LIMIT: usize = 8192;

impl MemoState {
    fn clear(&mut self) {
        self.values.clear();
        self.positions.clear();
    }

    fn for_frames(&mut self, frames: (usize, u64, u64)) {
        if self.frames != frames {
            self.clear();
            self.frames = frames;
        }
    }

    fn reserve_value(&mut self, agents: usize) {
        if self.values.len() + self.positions.len() * agents.max(1) + 1 > MEMO_LIMIT {
            self.positions.clear();
        }
        if self.values.len() >= MEMO_LIMIT {
            self.clear();
        }
    }

    fn reserve_positions(&mut self, agents: usize, additional: usize) -> bool {
        // Position arrays are cheap to rebuild. Their churn must not discard
        // the drawn positions that avoidance shares across a crowded frame.
        if self.values.len() + additional > MEMO_LIMIT {
            return false;
        }
        if self.values.len() + self.positions.len() * agents.max(1) + additional > MEMO_LIMIT {
            self.positions.clear();
        }
        true
    }
}

impl Memo {
    /// Forget every remembered value.
    pub fn clear(&self) {
        if let Ok(mut state) = self.0.lock() {
            state.clear();
        }
    }
}

impl Clone for Memo {
    fn clone(&self) -> Self {
        Memo::default()
    }
}

impl std::fmt::Debug for Memo {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("Memo")
    }
}

#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
#[derive(Debug, Clone, Default, Deserialize)]
pub struct EpisodeInfo {
    #[serde(default)]
    pub config: String,
    #[serde(default)]
    pub max_ticks: Option<u64>,
    #[serde(default)]
    pub agent_count: usize,
    #[serde(default = "default_max_energy")]
    pub max_energy: f32,
    #[serde(default = "default_integrity")]
    pub initial_integrity: f32,
    #[serde(default)]
    pub controller: Option<String>,
    #[serde(default)]
    pub seed: Option<u64>,
    #[serde(default)]
    pub outcome: Option<String>,
    #[serde(default)]
    pub tick_rate: Option<f32>,
    /// Ticks shown in a second of real time, when a live seat states it.
    #[serde(default)]
    pub pace: Option<f32>,
    /// Spectator header `run_id` of a live stream: which sim process.
    #[serde(default)]
    pub run_id: Option<String>,
    /// Header parameters the overlays derive from. None in replay.json
    /// files, which do not carry them.
    #[serde(default)]
    pub perception_range: Option<f32>,
    /// Distance at which estimate noise peaks, when the config sets it.
    #[serde(default)]
    pub perception_noise_range: Option<f32>,
    #[serde(default)]
    pub comm_base_range: Option<f32>,
    #[serde(default)]
    pub bandwidth: Option<Bandwidth>,
    /// Length of the shortest route: the floor of the comm range.
    #[serde(default)]
    pub shortest_route: Option<f32>,
    #[serde(default)]
    pub repel_threshold: Option<u32>,
    #[serde(default)]
    pub repel_window: Option<u64>,
    /// The sim published a frame every this many ticks.
    #[serde(default)]
    pub spectate_every: Option<u32>,
    /// Thaw centers from the header as [x, y, intensity], for the art
    /// theme's thaw field.
    #[serde(default)]
    pub thaw_centers: Vec<[f32; 3]>,
    /// Each zone's start thaw level from the header (zone id to level).
    /// Empty in replay.json files; the art field then uses the first frame.
    #[serde(default)]
    pub initial_thaw: BTreeMap<u32, f32>,
    /// The realized fauna schedule from the header: spectator truth, never
    /// drawn in a scientist's view.
    #[serde(default)]
    pub fauna_schedule: Vec<ScheduledSpawn>,
}

/// One scheduled fauna spawn: `kind` in `zone` on tick `at_tick`.
#[derive(Debug, Clone, PartialEq, Deserialize)]
pub struct ScheduledSpawn {
    pub kind: String,
    pub zone: u32,
    pub at_tick: u64,
}

/// Message bandwidth budget from the header.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
pub struct Bandwidth {
    pub max: u32,
    pub refill_per_tick: u32,
    pub refill_every_ticks: u32,
}

fn default_max_energy() -> f32 {
    100.0
}

fn default_integrity() -> f32 {
    100.0
}

fn default_true() -> bool {
    true
}

fn default_one() -> f32 {
    1.0
}

#[derive(Debug, Clone, Deserialize)]
pub struct SubsystemInfo {
    pub buffer_max: f32,
}

#[derive(Debug, Clone, Default, Deserialize, PartialEq)]
pub struct MapData {
    #[serde(default)]
    pub zones: Vec<Zone>,
    #[serde(default)]
    pub routes: Vec<Route>,
    #[serde(default)]
    pub resources: Vec<ResourceNode>,
}

#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct Zone {
    pub id: u32,
    pub name: String,
    pub x: f32,
    pub y: f32,
    #[serde(default)]
    pub is_outpost: bool,
    /// Terrain at the start of the episode.
    #[serde(default)]
    pub terrain: Option<String>,
}

#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct Route {
    /// Route id as frames name it. Missing in the oldest replays.
    #[serde(default)]
    pub id: Option<u32>,
    pub a: [f32; 2],
    pub b: [f32; 2],
    #[serde(default)]
    pub length: Option<f32>,
}

#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct ResourceNode {
    /// Node id as frames name it. Version 1 replays use the config index.
    #[serde(default)]
    pub id: u64,
    pub zone_id: u32,
    /// snake_case: geothermal_ore, cryo_crystal, xenoflora_sample.
    pub resource_type: String,
    #[serde(default)]
    pub quantity_max: Option<f32>,
    #[serde(default)]
    pub requires_thaw_level: f32,
    /// The node's own position. The sim tests visibility against it, not
    /// against the zone center, so the overlays do too. None in replay.json.
    #[serde(default)]
    pub x: Option<f32>,
    #[serde(default)]
    pub y: Option<f32>,
    /// Published regen per tick, for predicted quantities.
    #[serde(default)]
    pub regen_rate: Option<f32>,
    #[serde(default)]
    pub quality: Option<f32>,
}

#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
impl ResourceNode {
    /// The node's own position when the source carries it.
    pub fn position(&self) -> Option<Vec2> {
        Some(Vec2::new(self.x?, self.y?))
    }
}

#[derive(Debug, Clone, Default, Deserialize)]
pub struct Frame {
    pub tick: u64,
    #[serde(default)]
    pub base_health: Option<f32>,
    #[serde(default)]
    pub agents: Vec<AgentFrame>,
    #[serde(default)]
    pub buffers: Option<BTreeMap<String, f32>>,
    /// Mean thaw level in [0, 1].
    #[serde(default)]
    pub thaw: Option<f32>,
    #[serde(default)]
    pub nodes: Option<Vec<NodeFrame>>,
    #[serde(default)]
    pub zones: Option<Vec<ZoneFrame>>,
    /// Route state (floods, blocked routes), when the replay carries it.
    #[serde(default)]
    pub routes: Option<Vec<RouteFrame>>,
    /// Events since the previous frame.
    #[serde(default)]
    pub events: Vec<EventFrame>,
    /// Fauna in the world at this tick, fog ignored.
    #[serde(default)]
    pub fauna: Vec<FaunaFrame>,
    /// Built structures (field stations, comm relays).
    #[serde(default)]
    pub structures: Vec<StructureFrame>,
    /// Outpost power up (`power.health > 0 && power.buffer > 0`, the sim's
    /// rule). It sets the perception factor (1 or 0.75) and the comm factor
    /// (1 or 0.5). None when the source does not carry subsystem health.
    #[serde(default)]
    pub power_ok: Option<bool>,
    /// Every send since the previous frame with its receipt, and the
    /// messages corruption injected, from the spectator stream (UI-8).
    /// Empty from a source older than that; never carried forward.
    #[serde(default)]
    pub messages: Vec<crate::sidecar::MessageRow>,
}

/// Perception range multiplier while outpost power is down.
#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
pub const POWER_DOWN_PERCEPTION: f32 = 0.75;
/// Comm range multiplier while outpost power is down.
#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
pub const POWER_DOWN_COMM: f32 = 0.5;

#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
impl Frame {
    /// Perception range multiplier at this frame: 0.75 with power down,
    /// else 1 (also when power status is unknown).
    pub fn perception_factor(&self) -> f32 {
        if self.power_ok == Some(false) {
            POWER_DOWN_PERCEPTION
        } else {
            1.0
        }
    }

    /// Comm range multiplier at this frame: 0.5 with power down, else 1.
    pub fn comm_factor(&self) -> f32 {
        if self.power_ok == Some(false) {
            POWER_DOWN_COMM
        } else {
            1.0
        }
    }
}

/// A sim event: short text, plus the kind, tick and zones when the source
/// carries them. replay.json writes events as bare strings.
#[derive(Debug, Clone, Default, PartialEq, Deserialize)]
#[serde(from = "EventRepr")]
pub struct EventFrame {
    pub text: String,
    /// `event_type` ("subsystem_failed", "fauna_spawned", ...), or
    /// "disaster" for a disaster effect.
    pub kind: Option<String>,
    /// The observed disaster effect, independent of its display text.
    pub effect: Option<String>,
    /// Tick the event happened; the frame's tick when absent.
    pub tick: Option<u64>,
    /// Zones it concerns: one for a sim event, the affected ones for a
    /// disaster.
    pub zones: Vec<u32>,
    /// Structured fields of the fauna events (protocol 0.8.0 `data`):
    /// the fauna, the scientist struck and the energy lost.
    pub fauna: Option<EventFauna>,
}

/// A blight report can name the material, as in `plague:cryo_crystal`.
pub(crate) fn is_blight(effect: &str) -> bool {
    effect == "plague" || effect.starts_with("plague:")
}

/// The `data` of `fauna_struck` and `leviathan_repelled`.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct EventFauna {
    pub fauna_id: Option<u32>,
    /// The scientist struck (`fauna_struck`).
    pub agent: Option<u32>,
    pub energy_lost: Option<f32>,
    /// The scientists who repelled a leviathan (`leviathan_repelled`).
    pub contributors: Vec<u32>,
}

impl From<&str> for EventFrame {
    fn from(text: &str) -> Self {
        EventFrame {
            text: text.to_string(),
            ..Default::default()
        }
    }
}

#[derive(Deserialize)]
#[serde(untagged)]
enum EventRepr {
    Text(String),
    Full {
        text: String,
        #[serde(default)]
        kind: Option<String>,
        #[serde(default)]
        effect: Option<String>,
        #[serde(default)]
        tick: Option<u64>,
        #[serde(default)]
        zones: Vec<u32>,
    },
}

impl From<EventRepr> for EventFrame {
    fn from(repr: EventRepr) -> Self {
        match repr {
            EventRepr::Text(text) => EventFrame {
                text,
                ..Default::default()
            },
            EventRepr::Full {
                text,
                kind,
                effect,
                tick,
                zones,
            } => EventFrame {
                text,
                kind,
                effect,
                tick,
                zones,
                fauna: None,
            },
        }
    }
}

#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
#[derive(Debug, Clone, Default, Deserialize)]
pub struct AgentFrame {
    #[serde(default)]
    pub x: Option<f32>,
    #[serde(default)]
    pub y: Option<f32>,
    #[serde(default)]
    pub action: String,
    #[serde(default)]
    pub energy: Option<f32>,
    /// Progress of a multi-tick action in [0, 1].
    #[serde(default)]
    pub progress: Option<f32>,
    #[serde(default)]
    pub target: Option<String>,
    #[serde(default)]
    pub carrying: Vec<String>,
    /// Last resolved action, its result and tick.
    #[serde(default)]
    pub last: Option<String>,
    #[serde(default)]
    pub last_result: Option<String>,
    #[serde(default)]
    pub last_tick: Option<u64>,
    /// Only this scientist's own action was projected from a filtered seat view.
    /// Finite gestures cannot appear before that view first observed the action.
    #[serde(skip)]
    pub own_action_observed: bool,
    /// A crewmate's signal that the player's view shows landing on a leviathan.
    #[serde(skip)]
    pub signal_observed: bool,
    /// The human seat currently observes its own long work in progress.
    /// Derived from filtered seat views, including offline seat captures.
    /// Spectator result events keep their existing presentation schedule.
    #[serde(skip)]
    pub own_work_pending: bool,
    /// Executed own gather evidence frozen from this filtered observation.
    #[serde(skip)]
    pub gather_receipt: Option<crate::fx::contact::GatherReceipt>,
    /// False when any own inventory slot has unknown occupied or malformed contents.
    #[serde(skip)]
    pub own_inventory_complete: bool,
    /// Own public physical support at this observation, independent of its last receipt.
    #[serde(skip)]
    pub own_gather_support: Option<crate::fx::contact::GatherSupport>,
    #[serde(default)]
    pub exhausted: bool,
    /// Most recent message this scientist sent that reached a teammate.
    #[serde(default)]
    /// Shared between the frames that repeat it (the spectator stream
    /// sends it every frame), so a long recording holds one copy.
    pub msg: Option<Arc<MessageFrame>>,
    /// Zone the scientist is in, or the zone it last left while on a route.
    #[serde(default)]
    pub zone: Option<u32>,
    /// Corruption phase: "clean", "mimic", "sabotage", "assimilated".
    /// Spectator-only truth.
    #[serde(default)]
    pub corruption: Option<String>,
    /// Bandwidth left after the tick's charges, from the spectator stream
    /// (UI-8). None from a source older than that.
    #[serde(default)]
    pub bandwidth: Option<u32>,
    /// Held at this frame's position until the next frame, never moved
    /// part of the way to it. The seat view places a teammate only at zone
    /// centers, so it must never be drawn between two of them.
    #[serde(skip)]
    pub snap: bool,
}

/// A team message: the tick it was sent and the sim's payload, e.g.
/// `{"PositionReport": {...}}`. Rendered to text by `message_text`.
#[derive(Debug, Clone, PartialEq, Deserialize)]
pub struct MessageFrame {
    pub tick: u64,
    pub payload: serde_json::Value,
    /// Sender id as the sim gave it.
    #[serde(default)]
    pub sender: Option<u32>,
}

#[derive(Debug, Clone, Default, PartialEq, Deserialize)]
pub struct FaunaFrame {
    pub id: u32,
    /// grazer, stalker or leviathan.
    #[serde(rename = "type")]
    pub kind: String,
    pub x: f32,
    pub y: f32,
    /// patrolling, hunting, attacking, lurking, ...
    #[serde(default)]
    pub state: String,
    #[serde(default)]
    pub zone: Option<u32>,
    /// The scientist it is after (`apparent_target`).
    #[serde(default)]
    pub target: Option<u32>,
    /// Leviathans (protocol 0.8.0): ticks until it departs on its own.
    #[serde(default)]
    pub departs_in: Option<u64>,
    /// Leviathans: repel completions counted inside the window.
    #[serde(default)]
    pub repel_points: Option<u32>,
    /// Leviathans: ticks left in the oldest counted completion's window.
    #[serde(default)]
    pub repel_left: Option<u32>,
    /// Stalkers and grazers: false while retreating or cooling down.
    #[serde(default)]
    pub strike_ready: Option<bool>,
}

#[derive(Debug, Clone, PartialEq, Deserialize)]
pub struct StructureFrame {
    pub id: u32,
    /// snake_case: field_station, comm_relay.
    #[serde(rename = "type")]
    pub kind: String,
    pub x: f32,
    pub y: f32,
    #[serde(default = "default_one")]
    pub hp: f32,
    #[serde(default = "default_true")]
    pub op: bool,
}

#[derive(Debug, Clone, PartialEq, Deserialize)]
pub struct RouteFrame {
    pub id: u32,
    pub terrain: String,
    #[serde(default = "default_true")]
    pub ok: bool,
}

#[derive(Debug, Clone, Deserialize)]
pub struct NodeFrame {
    pub id: u64,
    pub q: f32,
    #[serde(default = "default_true")]
    pub acc: bool,
    #[serde(default)]
    pub by: Option<u32>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct ZoneFrame {
    pub id: u32,
    pub terrain: String,
    #[serde(default)]
    pub thaw: f32,
    /// Biosphere activity in [0, 1].
    #[serde(default)]
    pub bio: f32,
}

/// Two frames around a tick and the blend factor between them.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Sample {
    pub a: usize,
    pub b: usize,
    pub alpha: f32,
}

/// Ticks a completed action stays visible before the next command.
pub const INSTANT_ACTION_TICKS: u64 = 45;
pub const GATHER_REACTION_TICKS: u64 = 12;

impl AgentFrame {
    /// What to show for this agent at `tick`: the current action, or a
    /// recent instant action such as a deposit, which never occupies a
    /// frame of its own.
    pub fn display_action(&self, tick: u64) -> &str {
        if let (Some(last), Some(at), Some("success")) =
            (&self.last, self.last_tick, self.last_result.as_deref())
        {
            if last == "deposit"
                && tick.saturating_sub(at) < INSTANT_ACTION_TICKS
                && matches!(self.action.as_str(), "noop" | "move" | "")
            {
                return "deposit";
            }
            if last == "gather"
                && tick.saturating_sub(at) < GATHER_REACTION_TICKS
                && matches!(self.action.as_str(), "noop" | "")
            {
                return "gather";
            }
        }
        &self.action
    }
}

impl Replay {
    /// Empty the model for a run the viewer refused, keeping its registered
    /// derived tables (emptied) so a later run still fills them.
    pub fn reset_keeping_tables(&mut self) {
        let derived = std::mem::take(&mut self.derived).emptied();
        let generation = self.generation + 1;
        *self = Replay::default();
        self.generation = generation;
        self.derived = derived;
    }

    /// Changes when the clock starts over, and not when the shift in progress
    /// reveals a resource. Sound follows this one.
    pub fn timeline(&self) -> u64 {
        self.generation - self.discoveries
    }

    pub fn from_json(text: &str) -> Result<Self, String> {
        let mut replay: Replay = serde_json::from_str(text).map_err(|e| e.to_string())?;
        crate::art::ground::check_capacity(
            replay.map.zones.len(),
            replay.map.routes.len(),
            replay.episode.thaw_centers.len(),
        )?;
        if replay.frames.is_empty() {
            return Err("replay has no frames".into());
        }
        for zone in &mut replay.map.zones {
            if zone.is_outpost {
                zone.name = crate::ui::words::zone_name(Some(&zone.name), zone.id, zone.id);
            }
        }
        let mut frames = std::mem::take(&mut replay.frames);
        frames.sort_by_key(|f| f.tick);
        for frame in frames {
            replay.push_frame(frame);
        }
        if replay.episode.agent_count == 0 {
            replay.episode.agent_count = replay
                .frames
                .iter()
                .map(|f| f.agents.len())
                .max()
                .unwrap_or(0);
        }
        Ok(replay)
    }

    /// An action target as shown: "zone 3" becomes the zone's name.
    pub fn target_label<'a>(&'a self, target: &'a str) -> &'a str {
        target
            .strip_prefix("zone ")
            .and_then(|id| id.parse::<u32>().ok())
            .and_then(|id| self.map.zones.iter().find(|z| z.id == id))
            .map(|z| z.name.as_str())
            .unwrap_or(target)
    }

    /// A zone's name, or "?" for an id the map does not have.
    pub fn target_label_zone(&self, zone: u32) -> &str {
        self.map
            .zones
            .iter()
            .find(|z| z.id == zone)
            .map(|z| z.name.as_str())
            .unwrap_or("?")
    }

    /// The map is known, so the views can be built.
    pub fn ready(&self) -> bool {
        !self.map.zones.is_empty()
    }

    /// Add a frame. Missing zones, buffers, nodes and health carry over
    /// from the previous frame. A frame at the last tick replaces it: the
    /// bridge resends its latest frame to a client that reconnects, and the
    /// copy must not add its events twice. A frame before the last tick
    /// means the stream went back in time (the sim restored a snapshot, or
    /// the same episode started over): the frames at or after its tick are
    /// dropped first. Returns whether that happened.
    pub fn push_frame(&mut self, frame: Frame) -> bool {
        let rewound = self
            .frames
            .last()
            .is_some_and(|prev| frame.tick < prev.tick);
        self.revision += 1;
        if rewound {
            self.rewinds += 1;
            let keep = self.frames.partition_point(|f| f.tick < frame.tick);
            self.frames.truncate(keep);
        }
        // Derived tables forget what came from a frame being replaced or
        // from the lost future, then take the new frame.
        if rewound
            || self
                .frames
                .last()
                .is_some_and(|prev| frame.tick == prev.tick)
        {
            self.derived.truncate_from(frame.tick);
            // A replaced frame can leave the frame count and the last tick as
            // they were, so the memo's own check would not see it.
            self.memo.clear();
        }
        self.push_or_replace(frame);
        if let Some(last) = self.frames.last() {
            self.derived.push(&self.episode, &self.map, last);
        }
        rewound
    }

    /// Carry slow fields forward, then append the frame or replace the last
    /// one at the same tick.
    fn push_or_replace(&mut self, mut frame: Frame) {
        if let Some(prev) = self.frames.last() {
            if frame.buffers.is_none() {
                frame.buffers = prev.buffers.clone();
            }
            if frame.zones.is_none() {
                frame.zones = prev.zones.clone();
            }
            if frame.nodes.is_none() {
                frame.nodes = prev.nodes.clone();
            }
            if frame.base_health.is_none() {
                frame.base_health = prev.base_health;
            }
            if frame.thaw.is_none() {
                frame.thaw = prev.thaw;
            }
            if frame.routes.is_none() {
                frame.routes = prev.routes.clone();
            }
            if frame.power_ok.is_none() {
                frame.power_ok = prev.power_ok;
            }
            // Messages are sparse: a scientist's last message stays until
            // it sends another.
            for (agent, before) in frame.agents.iter_mut().zip(&prev.agents) {
                let same = match (&agent.msg, &before.msg) {
                    (None, _) => true,
                    (Some(a), Some(b)) => Arc::ptr_eq(a, b) || a == b,
                    _ => false,
                };
                if same {
                    agent.msg = before.msg.clone();
                }
            }
            if frame.tick == prev.tick {
                *self.frames.last_mut().unwrap() = frame;
                return;
            }
        }
        if frame.buffers.is_some() {
            self.has_buffers = true;
        }
        self.episode.agent_count = self.episode.agent_count.max(frame.agents.len());
        self.frames.push(frame);
    }

    /// Ticks between recorded frames: the header's `spectate_every` when the
    /// source is a spectator stream, else the median gap of the first frames
    /// (a replay.json export keeps every Nth frame). Derived layers are
    /// evaluated only at these ticks.
    pub fn stride(&self) -> u64 {
        if let Some(every) = self.episode.spectate_every.filter(|e| *e > 0) {
            return every as u64;
        }
        let mut gaps: Vec<u64> = self
            .frames
            .windows(2)
            .take(64)
            .map(|w| w[1].tick - w[0].tick)
            .collect();
        if gaps.is_empty() {
            return 1;
        }
        gaps.sort_unstable();
        gaps[gaps.len() / 2].max(1)
    }

    /// A node's own position, else its zone's center.
    #[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
    pub fn node_position(&self, node: &ResourceNode) -> Option<Vec2> {
        node.position().or_else(|| {
            self.map
                .zones
                .iter()
                .find(|z| z.id == node.zone_id)
                .map(|z| Vec2::new(z.x, z.y))
        })
    }

    /// Register a derived table. It is filled from the frames already in
    /// and extended by every later `push_frame`. Registering a type twice
    /// keeps the first.
    #[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
    pub fn register<T: DerivedTable + Default>(&mut self) {
        if self.derived.get::<T>().is_some() {
            return;
        }
        let mut table = T::default();
        for frame in &self.frames {
            table.push(&self.episode, &self.map, frame);
        }
        self.derived.0.push(Box::new(table));
    }

    /// A registered derived table.
    #[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
    pub fn table<T: DerivedTable>(&self) -> Option<&T> {
        self.derived.get::<T>()
    }

    pub fn first_tick(&self) -> f32 {
        self.frames.first().map(|f| f.tick as f32).unwrap_or(0.0)
    }

    pub fn last_tick(&self) -> f32 {
        self.frames.last().map(|f| f.tick as f32).unwrap_or(0.0)
    }

    /// Right end of the timeline: the last frame for a finished replay, the
    /// episode length while frames are still arriving.
    pub fn timeline_end(&self) -> f32 {
        let last = self.last_tick();
        match (self.live, self.episode.max_ticks) {
            (true, Some(max)) => last.max(max as f32),
            _ => last,
        }
    }

    pub fn sample(&self, tick: f32) -> Sample {
        let n = self.frames.len();
        if n == 0 {
            return Sample {
                a: 0,
                b: 0,
                alpha: 0.0,
            };
        }
        let i = self.frames.partition_point(|f| f.tick as f32 <= tick);
        if i == 0 {
            return Sample {
                a: 0,
                b: 0,
                alpha: 0.0,
            };
        }
        if i >= n {
            return Sample {
                a: n - 1,
                b: n - 1,
                alpha: 0.0,
            };
        }
        let (ta, tb) = (self.frames[i - 1].tick as f32, self.frames[i].tick as f32);
        let alpha = if tb > ta {
            ((tick - ta) / (tb - ta)).clamp(0.0, 1.0)
        } else {
            0.0
        };
        Sample {
            a: i - 1,
            b: i,
            alpha,
        }
    }

    /// The frame at or before `tick`. Panics on an empty model; views only
    /// run once the first frame is in.
    pub fn frame(&self, tick: f32) -> &Frame {
        &self.frames[self.sample(tick).a]
    }

    pub fn try_frame(&self, tick: f32) -> Option<&Frame> {
        if self.frames.is_empty() {
            None
        } else {
            Some(self.frame(tick))
        }
    }

    /// Scientist `agent`'s bandwidth left and the budget at the frame at or
    /// before `tick`, when the frames carry it (spectator stream, UI-8).
    pub fn bandwidth_at(&self, agent: usize, tick: u64) -> Option<(u32, u32)> {
        let left = self.try_frame(tick as f32)?.agents.get(agent)?.bandwidth?;
        let max = self.episode.bandwidth.as_ref()?.max;
        Some((left, max))
    }

    /// Whether the frames carry each scientist's bandwidth (UI-8).
    pub fn has_frame_bandwidth(&self) -> bool {
        self.frames
            .last()
            .is_some_and(|f| f.agents.iter().any(|a| a.bandwidth.is_some()))
    }

    /// `compute()`, remembered under `key` until the frames change. The
    /// store is unlocked while `compute` runs, so it may itself use the memo.
    pub fn memo_vec2(&self, key: MemoKey, compute: impl FnOnce() -> Vec2) -> Vec2 {
        let frames = (
            self.frames.len(),
            self.frames.last().map_or(0, |f| f.tick),
            self.generation,
        );
        if let Ok(mut state) = self.memo.0.lock() {
            state.for_frames(frames);
            if let Some(v) = state.values.get(&key) {
                return *v;
            }
        }
        let value = compute();
        if let Ok(mut state) = self.memo.0.lock()
            && state.frames == frames
        {
            state.reserve_value(self.episode.agent_count);
            state.values.insert(key, value);
        }
        value
    }

    /// Every scientist's recorded position at this sample. This shares the
    /// avoidance memo's model invalidation and bounds storage by positions,
    /// including the scientists held in each array.
    pub fn memo_positions(&self, tick: f32) -> Arc<[Option<Vec2>]> {
        let frames = (
            self.frames.len(),
            self.frames.last().map_or(0, |f| f.tick),
            self.generation,
        );
        if let Ok(mut state) = self.memo.0.lock() {
            state.for_frames(frames);
            if let Some(value) = state.positions.get(&tick.to_bits()) {
                return value.clone();
            }
        }
        let value: Arc<[Option<Vec2>]> = (0..self.episode.agent_count)
            .map(|agent| self.agent_position(agent, tick))
            .collect();
        if let Ok(mut state) = self.memo.0.lock()
            && state.frames == frames
            && state.reserve_positions(self.episode.agent_count, value.len().max(1))
        {
            state.positions.insert(tick.to_bits(), value.clone());
        }
        value
    }

    pub fn agent_position(&self, agent: usize, tick: f32) -> Option<Vec2> {
        if self.frames.is_empty() {
            return None;
        }
        let s = self.sample(tick);
        let a = self.frames[s.a].agents.get(agent)?;
        let pa = agent_xy(a)?;
        if a.snap {
            return Some(pa);
        }
        let pb = self.frames[s.b]
            .agents
            .get(agent)
            .and_then(agent_xy)
            .unwrap_or(pa);
        Some(pa.lerp(pb, s.alpha))
    }

    pub fn health(&self, tick: f32) -> f32 {
        if self.frames.is_empty() {
            return 0.0;
        }
        let s = self.sample(tick);
        let ha = self.frames[s.a].base_health.unwrap_or(0.0);
        let hb = self.frames[s.b].base_health.unwrap_or(ha);
        ha + (hb - ha) * s.alpha
    }

    /// The most recent `limit` events at or before `tick`, newest first,
    /// each with its own tick, or the tick of the frame that carried it
    /// when the source has none.
    pub fn recent_events(&self, tick: f32, limit: usize) -> Vec<(u64, &str)> {
        let mut out = Vec::new();
        if self.frames.is_empty() {
            return out;
        }
        let end = self.sample(tick).a;
        for frame in self.frames[..=end].iter().rev() {
            for event in frame.events.iter().rev() {
                out.push((event.tick.unwrap_or(frame.tick), event.text.as_str()));
                if out.len() >= limit {
                    return out;
                }
            }
        }
        out
    }
}

/// One entry of the combined log: a team message or a sim event.
#[derive(Debug, Clone, PartialEq)]
pub enum LogEntry<'a> {
    Message {
        agent: usize,
        tick: u64,
        payload: &'a serde_json::Value,
    },
    Event {
        tick: u64,
        text: &'a str,
    },
}

impl LogEntry<'_> {
    pub fn tick(&self) -> u64 {
        match self {
            LogEntry::Message { tick, .. } | LogEntry::Event { tick, .. } => *tick,
        }
    }
}

impl Replay {
    /// Messages sent at or before `tick`, newest first, at most `limit`.
    /// Frames repeat each scientist's latest message, so a message counts
    /// once, at the first frame that carries it.
    pub fn recent_messages(
        &self,
        tick: f32,
        limit: usize,
    ) -> Vec<(usize, u64, &serde_json::Value)> {
        let mut out: Vec<(usize, u64, &serde_json::Value)> = Vec::new();
        if self.frames.is_empty() || limit == 0 {
            return out;
        }
        let end = self.sample(tick).a;
        for i in (0..=end).rev() {
            let prev = i.checked_sub(1).map(|p| &self.frames[p]);
            for (agent, a) in self.frames[i].agents.iter().enumerate() {
                let Some(m) = &a.msg else { continue };
                let repeated = prev
                    .and_then(|p| p.agents.get(agent))
                    .and_then(|p| p.msg.as_ref())
                    .is_some_and(|pm| pm.tick == m.tick);
                if !repeated {
                    out.push((agent, m.tick, &m.payload));
                }
            }
            if out.len() >= limit {
                out.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
                // A message first carried by an earlier frame was sent at
                // or before that frame's tick, so none can make the cut.
                if prev.is_none_or(|p| p.tick < out[limit - 1].1) {
                    break;
                }
            }
        }
        out.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
        out.truncate(limit);
        out
    }

    /// Messages and events at or before `tick`, newest first.
    pub fn recent_log(&self, tick: f32, limit: usize) -> Vec<LogEntry<'_>> {
        let mut out: Vec<LogEntry> = self
            .recent_messages(tick, limit)
            .into_iter()
            .map(|(agent, tick, payload)| LogEntry::Message {
                agent,
                tick,
                payload,
            })
            .chain(
                self.recent_events(tick, limit)
                    .into_iter()
                    .map(|(tick, text)| LogEntry::Event { tick, text }),
            )
            .collect();
        // Stable: at one tick, messages stay ahead of events.
        out.sort_by_key(|e| std::cmp::Reverse(e.tick()));
        out.truncate(limit);
        out
    }

    /// Fauna at `tick`, each moved part of the way to where it is in the
    /// next frame.
    pub fn fauna_at(&self, tick: f32) -> Vec<(&FaunaFrame, Vec2)> {
        if self.frames.is_empty() {
            return Vec::new();
        }
        let s = self.sample(tick);
        let next = &self.frames[s.b].fauna;
        self.frames[s.a]
            .fauna
            .iter()
            .map(|f| {
                let pa = Vec2::new(f.x, f.y);
                let pb = next
                    .iter()
                    .find(|n| n.id == f.id)
                    .map(|n| Vec2::new(n.x, n.y))
                    .unwrap_or(pa);
                (f, pa.lerp(pb, s.alpha))
            })
            .collect()
    }
}

fn agent_xy(agent: &AgentFrame) -> Option<Vec2> {
    Some(Vec2::new(agent.x?, agent.y?))
}

#[derive(Resource, Deref, DerefMut, Default)]
pub struct ReplayRes(pub Replay);

/// A value over time stored as its changes: an entry is written only when
/// the value differs from the one before, and the value at a tick is found
/// by binary search. Derived tables (first seen, memory) use it so a
/// stride-1 recording does not copy their state into every frame.
#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
#[derive(Debug, Clone, PartialEq)]
pub struct ChangeList<T> {
    entries: Vec<(u64, T)>,
}

impl<T> Default for ChangeList<T> {
    fn default() -> Self {
        ChangeList {
            entries: Vec::new(),
        }
    }
}

#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
impl<T: PartialEq> ChangeList<T> {
    /// Record the value at `tick`. Ticks must not go backwards; a second
    /// value at the same tick replaces the first. Returns whether an entry
    /// was written or replaced.
    pub fn set(&mut self, tick: u64, value: T) -> bool {
        if let Some((last_tick, _)) = self.entries.last() {
            debug_assert!(tick >= *last_tick, "ChangeList ticks go backwards");
            if *last_tick == tick {
                self.entries.pop();
            }
        }
        if self.entries.last().is_some_and(|(_, v)| *v == value) {
            return false;
        }
        self.entries.push((tick, value));
        true
    }

    /// The value in force at `tick`: the last one set at or before it.
    pub fn at(&self, tick: u64) -> Option<&T> {
        let i = self.entries.partition_point(|(t, _)| *t <= tick);
        i.checked_sub(1).map(|i| &self.entries[i].1)
    }

    /// The tick the value in force at `tick` was set.
    pub fn since(&self, tick: u64) -> Option<u64> {
        let i = self.entries.partition_point(|(t, _)| *t <= tick);
        i.checked_sub(1).map(|i| self.entries[i].0)
    }

    /// Forget every change at or after `tick` (a rewind, or a frame that
    /// replaces the one at `tick`).
    pub fn truncate_from(&mut self, tick: u64) {
        let keep = self.entries.partition_point(|(t, _)| *t < tick);
        self.entries.truncate(keep);
    }

    pub fn last(&self) -> Option<&T> {
        self.entries.last().map(|(_, v)| v)
    }

    /// Every change, oldest first.
    pub fn changes(&self) -> &[(u64, T)] {
        &self.entries
    }

    pub fn len(&self) -> usize {
        self.entries.len()
    }

    pub fn is_empty(&self) -> bool {
        self.entries.is_empty()
    }
}

/// A table computed from the frames as they are pushed: incremental,
/// never rebuilt from scratch. Implementations keep their state as
/// `ChangeList`s so a rewind is a truncation.
pub trait DerivedTable: Any + Send + Sync {
    /// Take the next frame. Its tick is above every tick pushed since the
    /// last `truncate_from`.
    fn push(&mut self, episode: &EpisodeInfo, map: &MapData, frame: &Frame);
    /// Forget everything derived from frames at or after `tick`.
    fn truncate_from(&mut self, tick: u64);
    /// Forget everything: the model was replaced by a new run.
    fn clear(&mut self);
    fn clone_box(&self) -> Box<dyn DerivedTable>;
    #[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
    fn as_any(&self) -> &dyn Any;
}

/// The registered derived tables of a model.
#[derive(Default)]
pub struct DerivedTables(Vec<Box<dyn DerivedTable>>);

#[allow(dead_code, reason = "read by the overlay packages that follow UI-1")]
impl DerivedTables {
    pub fn get<T: DerivedTable>(&self) -> Option<&T> {
        self.0.iter().find_map(|t| t.as_any().downcast_ref::<T>())
    }

    pub fn len(&self) -> usize {
        self.0.len()
    }

    pub fn is_empty(&self) -> bool {
        self.0.is_empty()
    }

    fn push(&mut self, episode: &EpisodeInfo, map: &MapData, frame: &Frame) {
        for t in &mut self.0 {
            t.push(episode, map, frame);
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        for t in &mut self.0 {
            t.truncate_from(tick);
        }
    }

    /// The same tables, emptied, for a model that replaces this one.
    pub fn emptied(mut self) -> Self {
        for t in &mut self.0 {
            t.clear();
        }
        self
    }
}

impl Clone for DerivedTables {
    fn clone(&self) -> Self {
        DerivedTables(self.0.iter().map(|t| t.clone_box()).collect())
    }
}

impl std::fmt::Debug for DerivedTables {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "DerivedTables({} tables)", self.0.len())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_replaced_frame_is_not_answered_from_the_memo() {
        let at = |tick: u64, x: f32| Frame {
            tick,
            agents: vec![AgentFrame {
                x: Some(x),
                y: Some(0.0),
                ..default()
            }],
            ..default()
        };
        let mut r = Replay {
            episode: EpisodeInfo {
                agent_count: 1,
                ..default()
            },
            ..default()
        };
        r.push_frame(at(0, 0.0));
        r.push_frame(at(10, 5.0));
        let key = (9, 0, 10.0f32.to_bits(), true, 0);
        let read = |r: &Replay| {
            let direct = r.agent_position(0, 10.0).unwrap();
            assert_eq!(r.memo_positions(10.0)[0], Some(direct));
            r.memo_vec2(key, || direct)
        };
        assert_eq!(read(&r), Vec2::new(5.0, 0.0));
        // The same tick again with a corrected position: the count, the
        // last tick and the generation are as they were.
        r.push_frame(at(10, 7.0));
        assert_eq!(read(&r), Vec2::new(7.0, 0.0));
        // A rewind forgets too.
        r.push_frame(at(20, 9.0));
        assert_eq!(r.memo_positions(20.0)[0], Some(Vec2::new(9.0, 0.0)));
        let later = (9, 0, 20.0f32.to_bits(), true, 0);
        assert_eq!(
            r.memo_vec2(later, || r.agent_position(0, 20.0).unwrap()),
            Vec2::new(9.0, 0.0)
        );
        r.push_frame(at(10, 1.0));
        r.push_frame(at(20, 2.0));
        assert_eq!(r.memo_positions(20.0)[0], Some(Vec2::new(2.0, 0.0)));
        r.generation += 1;
        r.frames.last_mut().unwrap().agents[0].x = Some(3.0);
        assert_eq!(r.memo_positions(20.0)[0], Some(Vec2::new(3.0, 0.0)));
        assert_eq!(
            r.memo_vec2(later, || r.agent_position(0, 20.0).unwrap()),
            Vec2::new(3.0, 0.0)
        );
    }

    #[test]
    fn sampled_position_churn_keeps_valid_drawn_values() {
        let mut replay = tiny();
        replay.episode.agent_count = 48;
        let calls = std::cell::Cell::new(0);
        let key = (9, 0, 0, false, 0);
        let compute = || {
            calls.set(calls.get() + 1);
            Vec2::new(12.0, 34.0)
        };
        let expected = replay.memo_vec2(key, compute);
        for tick in 0..MEMO_LIMIT {
            replay.memo_positions(tick as f32 * 0.25);
        }
        assert_eq!(replay.memo_vec2(key, compute), expected);
        assert_eq!(
            calls.get(),
            1,
            "position samples evicted a valid drawn value"
        );
    }

    #[test]
    fn sampled_positions_do_not_replace_a_full_drawn_value_cache() {
        let mut replay = tiny();
        replay.episode.agent_count = 48;
        let key = |tick| (9, 0, tick, false, 0);
        for tick in 0..MEMO_LIMIT {
            replay.memo_vec2(key(tick as u32), || Vec2::splat(tick as f32));
        }
        for tick in [0.25, 1.25, 2.25] {
            let positions = replay.memo_positions(tick);
            for (agent, actual) in positions.iter().enumerate() {
                assert_eq!(*actual, replay.agent_position(agent, tick));
            }
        }
        let calls = std::cell::Cell::new(0);
        assert_eq!(
            replay.memo_vec2(key(0), || {
                calls.set(calls.get() + 1);
                Vec2::ZERO
            }),
            Vec2::ZERO
        );
        assert_eq!(calls.get(), 0, "position samples replaced the full cache");
        let state = replay.memo.0.lock().unwrap();
        assert!(state.values.len() + state.positions.len() * 48 <= MEMO_LIMIT);
    }

    #[test]
    fn memo_storage_is_bounded_for_crowds_and_seeks() {
        let mut r = tiny();
        r.episode.agent_count = 48;
        for tick in 0..MEMO_LIMIT {
            r.memo_positions(tick as f32 * 0.25);
            r.memo_vec2((9, 0, tick as u32, false, 0), || Vec2::ZERO);
            let state = r.memo.0.lock().unwrap();
            assert!(state.values.len() + state.positions.len() * 48 <= MEMO_LIMIT);
        }
    }

    #[test]
    fn legacy_json_station_labels_use_nansen_and_preserve_authored_names() {
        for (name, expected) in [
            ("Outpost", "Station Nansen"),
            ("Kappa Station", "Station Nansen"),
            ("North Camp", "North Camp"),
        ] {
            let json = format!(
                r#"{{"episode":{{}},"map":{{"zones":[{{"id":7,"name":"{name}","x":0,"y":0,"is_outpost":true}}]}},"frames":[{{"tick":1,"base_health":100,"agents":[]}}]}}"#
            );
            let replay = Replay::from_json(&json).unwrap();
            assert_eq!(replay.target_label_zone(7), expected);
        }
    }

    fn tiny() -> Replay {
        Replay::from_json(
            r#"{"episode":{},"map":{"zones":[{"id":0,"name":"Outpost","x":0,"y":0}]},
            "frames":[
              {"tick":1,"base_health":100,"agents":[{"x":0,"y":0,"action":"move","energy":100}]},
              {"tick":3,"base_health":90,"agents":[{"x":10,"y":-10,"action":"gather","energy":90}]}
            ]}"#,
        )
        .unwrap()
    }

    fn frame(tick: u64) -> Frame {
        Frame { tick, ..default() }
    }

    #[test]
    fn sample_interpolates_and_clamps() {
        let r = tiny();
        assert_eq!(r.episode.agent_count, 1);
        assert_eq!(
            r.sample(0.0),
            Sample {
                a: 0,
                b: 0,
                alpha: 0.0
            }
        );
        assert_eq!(
            r.sample(2.0),
            Sample {
                a: 0,
                b: 1,
                alpha: 0.5
            }
        );
        assert_eq!(
            r.sample(9.0),
            Sample {
                a: 1,
                b: 1,
                alpha: 0.0
            }
        );
        assert_eq!(r.agent_position(0, 2.0), Some(Vec2::new(5.0, -5.0)));
        assert!((r.health(2.0) - 95.0).abs() < 1e-4);
        assert_eq!(r.frame(2.5).agents[0].action, "move");
    }

    #[test]
    fn bundled_sample_parses() {
        let r = Replay::from_json(SAMPLE_REPLAY).unwrap();
        assert!(r.frames.len() > 10);
        assert!(r.episode.agent_count >= 1);
        assert!(r.frames.windows(2).all(|w| w[0].tick < w[1].tick));
        assert!(r.ready());
    }

    #[test]
    fn empty_model_is_safe() {
        let r = Replay::default();
        assert!(!r.ready());
        assert_eq!(r.first_tick(), 0.0);
        assert_eq!(r.last_tick(), 0.0);
        assert!(r.try_frame(5.0).is_none());
        assert_eq!(r.agent_position(0, 5.0), None);
        assert_eq!(r.health(5.0), 0.0);
        assert!(r.recent_events(5.0, 3).is_empty());
    }

    #[test]
    fn push_carries_forward_and_grows() {
        let mut r = Replay::default();
        let mut f = frame(2);
        f.buffers = Some(BTreeMap::from([("thermal".to_string(), 5.0)]));
        f.zones = Some(vec![ZoneFrame {
            id: 1,
            terrain: "frozen".into(),
            thaw: 0.0,
            bio: 0.0,
        }]);
        f.base_health = Some(100.0);
        r.push_frame(f);
        assert!(r.has_buffers);
        r.push_frame(frame(4));
        let last = r.frames.last().unwrap();
        assert_eq!(last.buffers.as_ref().unwrap()["thermal"], 5.0);
        assert_eq!(last.zones.as_ref().unwrap()[0].terrain, "frozen");
        assert_eq!(last.base_health, Some(100.0));
        assert_eq!(r.last_tick(), 4.0);
    }

    fn events(names: &[&str]) -> Vec<EventFrame> {
        names.iter().map(|n| EventFrame::from(*n)).collect()
    }

    #[test]
    fn repeated_frame_replaces_without_duplicating_events() {
        let mut r = Replay::default();
        let mut a = frame(2);
        a.events = events(&["x"]);
        a.base_health = Some(90.0);
        assert!(!r.push_frame(a.clone()));
        let mut b = frame(4);
        b.events = events(&["y"]);
        assert!(!r.push_frame(b.clone()));
        // The bridge resends its latest frame on reconnect.
        assert!(!r.push_frame(b));
        assert_eq!(r.frames.len(), 2);
        assert_eq!(r.frames[1].events, events(&["y"]));
        assert_eq!(r.frames[1].base_health, Some(90.0));
        assert_eq!(r.recent_events(4.0, 10), vec![(4, "y"), (2, "x")]);
    }

    #[test]
    fn earlier_frame_rewinds_the_timeline() {
        let mut r = Replay::default();
        for t in [2, 4, 6, 8] {
            let mut f = frame(t);
            f.events = vec![EventFrame::from(format!("e{t}").as_str())];
            r.push_frame(f);
        }
        // Restored to tick 4: the frame at 4 and everything after it goes.
        let mut f = frame(4);
        f.events = events(&["again"]);
        assert!(r.push_frame(f));
        assert_eq!(
            r.frames.iter().map(|f| f.tick).collect::<Vec<_>>(),
            vec![2, 4]
        );
        assert_eq!(r.recent_events(10.0, 10), vec![(4, "again"), (2, "e2")]);
        // Back before the first frame: a fresh timeline.
        assert!(r.push_frame(frame(1)));
        assert_eq!(r.frames.len(), 1);
        assert_eq!(r.last_tick(), 1.0);
    }

    #[test]
    fn timeline_end_uses_max_ticks_while_live() {
        let mut r = tiny();
        r.episode.max_ticks = Some(100);
        assert_eq!(r.timeline_end(), 3.0);
        r.live = true;
        assert_eq!(r.timeline_end(), 100.0);
    }

    #[test]
    fn recent_events_newest_first() {
        let mut r = Replay::default();
        for (t, evs) in [(1, vec!["a"]), (2, vec![]), (3, vec!["b", "c"])] {
            let mut f = frame(t);
            f.events = evs.into_iter().map(EventFrame::from).collect();
            r.push_frame(f);
        }
        assert_eq!(r.recent_events(3.0, 2), vec![(3, "c"), (3, "b")]);
        assert_eq!(r.recent_events(2.5, 5), vec![(1, "a")]);
    }

    #[test]
    fn deposit_shows_briefly() {
        let agent = AgentFrame {
            action: "move".into(),
            last: Some("deposit".into()),
            last_result: Some("success".into()),
            last_tick: Some(100),
            ..default()
        };
        assert_eq!(agent.display_action(110), "deposit");
        assert_eq!(agent.display_action(100 + INSTANT_ACTION_TICKS), "move");
        let busy = AgentFrame {
            action: "gather".into(),
            ..agent.clone()
        };
        assert_eq!(busy.display_action(110), "gather");
    }

    #[test]
    fn completed_gather_reacts_only_while_idle() {
        let agent = AgentFrame {
            action: "noop".into(),
            last: Some("gather".into()),
            last_result: Some("success".into()),
            last_tick: Some(100),
            ..default()
        };
        assert_eq!(agent.display_action(100), "gather");
        assert_eq!(agent.display_action(100 + GATHER_REACTION_TICKS), "noop");
        let moving = AgentFrame {
            action: "move".into(),
            ..agent
        };
        assert_eq!(moving.display_action(101), "move");
    }

    fn msg(tick: u64, text: &str) -> Option<Arc<MessageFrame>> {
        Some(Arc::new(MessageFrame {
            tick,
            payload: serde_json::json!({"RoleDeclaration": {"role": text}}),
            sender: None,
        }))
    }

    fn with_agents(tick: u64, msgs: Vec<Option<Arc<MessageFrame>>>) -> Frame {
        Frame {
            tick,
            agents: msgs
                .into_iter()
                .map(|msg| AgentFrame { msg, ..default() })
                .collect(),
            ..default()
        }
    }

    #[test]
    fn a_message_repeated_every_frame_is_stored_once() {
        // The spectator stream sends each scientist's last message on every
        // frame; the model keeps one shared copy (memory on long replays).
        let mut r = Replay::default();
        for t in 0..3 {
            r.push_frame(with_agents(10 + t, vec![msg(9, "a")]));
        }
        r.push_frame(with_agents(13, vec![msg(12, "b")]));
        let m = |i: usize| r.frames[i].agents[0].msg.clone().unwrap();
        assert!(Arc::ptr_eq(&m(0), &m(1)) && Arc::ptr_eq(&m(1), &m(2)));
        assert!(!Arc::ptr_eq(&m(2), &m(3)));
        assert_eq!(m(3).tick, 12);
    }

    #[test]
    fn a_recording_streams_and_drops_a_truncated_last_record() {
        use thaw_protocol::{SpectatorMessage, write_record};
        let mut bytes = Vec::new();
        let header = crate::adapter::tests::header("stream");
        write_record(&mut bytes, &SpectatorMessage::Header(header).encode(false));
        let frame = crate::adapter::tests::frame(5);
        write_record(
            &mut bytes,
            &SpectatorMessage::Frame(frame.clone()).encode(false),
        );
        let whole = bytes.len();
        write_record(&mut bytes, &SpectatorMessage::Frame(frame).encode(false));
        bytes.truncate(whole + 7);
        let r = crate::adapter::replay_from_reader(&bytes[..]).unwrap();
        assert_eq!(r.frames.len(), 1);
    }

    #[test]
    fn messages_carry_forward_and_count_once() {
        let mut r = Replay::default();
        r.push_frame(with_agents(10, vec![msg(9, "a"), None]));
        // Sparse frames (replay.json) leave the message out; it carries.
        r.push_frame(with_agents(20, vec![None, msg(15, "b")]));
        r.push_frame(with_agents(30, vec![msg(25, "c"), None]));
        r.push_frame(with_agents(40, vec![None, None]));
        assert_eq!(r.frames[3].agents[1].msg, msg(15, "b"));
        let ticks = |r: &Replay, at: f32, n: usize| -> Vec<(usize, u64)> {
            r.recent_messages(at, n)
                .into_iter()
                .map(|(a, t, _)| (a, t))
                .collect()
        };
        assert_eq!(ticks(&r, 40.0, 10), vec![(0, 25), (1, 15), (0, 9)]);
        assert_eq!(ticks(&r, 40.0, 2), vec![(0, 25), (1, 15)]);
        assert_eq!(ticks(&r, 20.0, 10), vec![(1, 15), (0, 9)]);
        assert!(r.recent_messages(40.0, 0).is_empty());
    }

    #[test]
    fn log_merges_messages_and_events_newest_first() {
        let mut r = Replay::default();
        let mut f = with_agents(10, vec![msg(10, "a")]);
        f.events = events(&["flood"]);
        r.push_frame(f);
        let mut f = with_agents(20, vec![None]);
        f.events = events(&["spawn"]);
        r.push_frame(f);
        let log = r.recent_log(20.0, 3);
        assert_eq!(log.len(), 3);
        assert_eq!(
            log[0],
            LogEntry::Event {
                tick: 20,
                text: "spawn"
            }
        );
        // Same tick: the message comes before the event.
        assert!(matches!(
            log[1],
            LogEntry::Message {
                tick: 10,
                agent: 0,
                ..
            }
        ));
        assert_eq!(
            log[2],
            LogEntry::Event {
                tick: 10,
                text: "flood"
            }
        );
    }

    #[test]
    fn fauna_moves_between_frames_and_routes_carry() {
        let mut r = Replay::default();
        let beast = |x: f32| FaunaFrame {
            id: 1,
            kind: "grazer".into(),
            x,
            y: 0.0,
            state: "patrolling".into(),
            zone: None,
            ..Default::default()
        };
        let mut a = frame(0);
        a.fauna = vec![beast(0.0)];
        a.routes = Some(vec![RouteFrame {
            id: 3,
            terrain: "flooded".into(),
            ok: false,
        }]);
        let mut b = frame(10);
        b.fauna = vec![beast(10.0)];
        r.push_frame(a);
        r.push_frame(b);
        let at = r.fauna_at(5.0);
        assert_eq!(at.len(), 1);
        assert_eq!(at[0].1, Vec2::new(5.0, 0.0));
        assert_eq!(r.frames[1].routes.as_ref().unwrap()[0].terrain, "flooded");
        assert!(Replay::default().fauna_at(1.0).is_empty());
    }

    #[test]
    fn change_list_stores_changes_and_finds_by_binary_search() {
        let mut c = ChangeList::default();
        assert_eq!(c.at(5), None);
        assert!(c.set(10, 'a'));
        assert!(!c.set(12, 'a'), "an unchanged value writes nothing");
        assert!(c.set(20, 'b'));
        assert!(c.set(30, 'c'));
        assert_eq!(c.len(), 3);
        assert_eq!(c.at(9), None);
        assert_eq!(c.at(10), Some(&'a'));
        assert_eq!(c.at(19), Some(&'a'));
        assert_eq!(c.at(25), Some(&'b'));
        assert_eq!(c.since(25), Some(20));
        assert_eq!(c.at(1000), Some(&'c'));
        // A second value at the same tick replaces the first, and one that
        // equals the value before collapses into it.
        assert!(c.set(30, 'd'));
        assert_eq!(c.at(30), Some(&'d'));
        assert!(!c.set(30, 'b'));
        assert_eq!(c.changes(), &[(10, 'a'), (20, 'b')]);
        c.truncate_from(20);
        assert_eq!(c.last(), Some(&'a'));
        assert_eq!(c.at(1000), Some(&'a'));
        c.truncate_from(0);
        assert!(c.is_empty());
    }

    /// A derived table for the tests: the first tick each zone showed a
    /// thaw above zero, and how many frames it saw.
    #[derive(Default, Clone)]
    struct FirstThaw {
        first: BTreeMap<u32, u64>,
        frames: ChangeList<usize>,
    }

    impl DerivedTable for FirstThaw {
        fn push(&mut self, _: &EpisodeInfo, _: &MapData, frame: &Frame) {
            for z in frame.zones.iter().flatten() {
                if z.thaw > 0.0 {
                    self.first.entry(z.id).or_insert(frame.tick);
                }
            }
            let n = self.frames.last().copied().unwrap_or(0) + 1;
            self.frames.set(frame.tick, n);
        }
        fn truncate_from(&mut self, tick: u64) {
            self.first.retain(|_, t| *t < tick);
            self.frames.truncate_from(tick);
        }
        fn clear(&mut self) {
            *self = FirstThaw::default();
        }
        fn clone_box(&self) -> Box<dyn DerivedTable> {
            Box::new(self.clone())
        }
        fn as_any(&self) -> &dyn Any {
            self
        }
    }

    fn thawing(tick: u64, zone: u32) -> Frame {
        Frame {
            tick,
            zones: Some(vec![ZoneFrame {
                id: zone,
                terrain: "thawing".into(),
                thaw: 0.5,
                bio: 0.0,
            }]),
            ..default()
        }
    }

    /// A refused run empties the model but keeps its tables registered, so
    /// the next run's frames fill them (found in review: a capacity
    /// rejection dropped the tables, and the views that read them).
    #[test]
    fn a_reset_keeps_the_tables_registered_and_empty() {
        let mut r = Replay::default();
        r.register::<FirstThaw>();
        r.push_frame(thawing(1, 3));
        r.reset_keeping_tables();
        assert!(r.frames.is_empty());
        let t = r.table::<FirstThaw>().expect("still registered");
        assert!(t.first.is_empty());
        r.push_frame(thawing(5, 4));
        assert_eq!(r.table::<FirstThaw>().unwrap().first[&4], 5);
    }

    #[test]
    fn derived_tables_grow_with_pushes_and_follow_rewinds() {
        let mut r = Replay::default();
        r.push_frame(thawing(1, 3));
        // Registered late: it catches up on the frames already in.
        r.register::<FirstThaw>();
        r.register::<FirstThaw>();
        assert_eq!(r.derived.len(), 1, "registering twice keeps one");
        assert_eq!(r.table::<FirstThaw>().unwrap().first[&3], 1);
        r.push_frame(thawing(2, 4));
        r.push_frame(thawing(3, 5));
        let t = r.table::<FirstThaw>().unwrap();
        assert_eq!(t.first.len(), 3);
        assert_eq!(t.frames.at(3), Some(&3));
        // The bridge resends the frame at tick 3, now with zone 6.
        r.push_frame(thawing(3, 6));
        let t = r.table::<FirstThaw>().unwrap();
        assert_eq!(t.first.get(&5), None, "the replaced frame's entry went");
        assert_eq!(t.first[&6], 3);
        assert_eq!(t.frames.at(3), Some(&3));
        // A restore back to tick 2 drops what the lost future derived.
        assert!(r.push_frame(thawing(2, 7)));
        let t = r.table::<FirstThaw>().unwrap();
        assert_eq!(t.first.keys().copied().collect::<Vec<_>>(), vec![3, 7]);
        assert_eq!(t.frames.at(100), Some(&2));
        // A copy of the model copies its tables.
        let copy = r.clone();
        assert_eq!(copy.table::<FirstThaw>().unwrap().first.len(), 2);
        // Emptied for a new run, still registered.
        let emptied = std::mem::take(&mut r.derived).emptied();
        assert_eq!(emptied.len(), 1);
        assert!(emptied.get::<FirstThaw>().unwrap().first.is_empty());
        assert!(Replay::default().table::<FirstThaw>().is_none());
    }

    #[test]
    fn power_carries_forward_and_sets_the_factors() {
        let mut r = Replay::default();
        r.push_frame(Frame {
            tick: 1,
            power_ok: Some(false),
            ..default()
        });
        r.push_frame(frame(2));
        let f = &r.frames[1];
        assert_eq!(f.power_ok, Some(false));
        assert_eq!(f.perception_factor(), POWER_DOWN_PERCEPTION);
        assert_eq!(f.comm_factor(), POWER_DOWN_COMM);
        // Unknown power (replay.json) means no penalty.
        assert_eq!(frame(3).perception_factor(), 1.0);
    }

    #[test]
    fn stride_comes_from_the_header_or_the_frame_gaps() {
        let mut r = Replay::default();
        assert_eq!(r.stride(), 1);
        for t in [0, 2, 4, 6, 9] {
            r.push_frame(frame(t));
        }
        assert_eq!(r.stride(), 2);
        r.episode.spectate_every = Some(4);
        assert_eq!(r.stride(), 4);
        let bundled = Replay::from_json(SAMPLE_REPLAY).unwrap();
        assert_eq!(bundled.stride(), 2);
    }

    #[test]
    fn events_parse_as_text_or_with_tick_and_zones() {
        let r = Replay::from_json(
            r#"{"episode":{},"map":{"zones":[{"id":0,"name":"Outpost","x":0,"y":0}]},
            "frames":[{"tick":10,"events":["plain",
                {"text":"flood","kind":"disaster","tick":8,"zones":[2,3]}]}]}"#,
        )
        .unwrap();
        let e = &r.frames[0].events;
        assert_eq!(e[0], EventFrame::from("plain"));
        assert_eq!(e[1].tick, Some(8));
        assert_eq!(e[1].zones, vec![2, 3]);
        assert_eq!(r.recent_events(10.0, 5), vec![(8, "flood"), (10, "plain")]);
    }

    #[test]
    fn replay_json_carries_the_new_fields() {
        // The shape tools/viewer/export_replay.py writes.
        let r = Replay::from_json(
            r#"{"episode":{},"map":{"zones":[{"id":0,"name":"Ridge Vent","x":0,"y":0}],
               "routes":[{"id":0,"a":[0,0],"b":[1,1]}]},
            "frames":[{"tick":1,"agents":[{"x":0,"y":0,
                 "msg":{"tick":1,"payload":{"RoleDeclaration":{"role":"hauler"}}}}],
               "zones":[{"id":0,"terrain":"thawed","thaw":0.8,"bio":0.3}],
               "routes":[{"id":0,"terrain":"flooded","ok":false}],
               "fauna":[{"id":5,"type":"leviathan","x":0,"y":0,"state":"patrolling","zone":0}],
               "structures":[{"id":2,"type":"comm_relay","x":1,"y":1,"hp":0.5,"op":true}]},
              {"tick":2,"agents":[{"x":1,"y":1}]}]}"#,
        )
        .unwrap();
        let f = &r.frames[1];
        assert_eq!(f.agents[0].msg.as_ref().unwrap().tick, 1, "carried forward");
        assert!(!f.routes.as_ref().unwrap()[0].ok);
        assert!(f.fauna.is_empty(), "fauna are per frame, not carried");
        let first = &r.frames[0];
        assert_eq!(first.fauna[0].kind, "leviathan");
        assert_eq!(first.structures[0].hp, 0.5);
        assert_eq!(first.zones.as_ref().unwrap()[0].bio, 0.3);
        assert_eq!(r.map.routes[0].id, Some(0));
    }
}
