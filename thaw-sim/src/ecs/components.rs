use bevy_ecs::prelude::*;
use serde::{Deserialize, Serialize};

use crate::config::Position2D;

// Re-export wire-visible types from thaw-protocol so the rest of the sim
// can continue to use `use crate::ecs::components::*`.
pub use thaw_protocol::{
    Action, ActionResult, ActionSummary, InventorySlot, ItemType, Message, MessagePayload,
    MessageTarget, ResourceType, StructureType,
};

// -- ID newtypes --

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Component, Serialize, Deserialize)]
pub struct ZoneId(pub u32);

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Component, Serialize, Deserialize)]
pub struct RouteId(pub u32);

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Component, Serialize, Deserialize)]
pub struct AgentId(pub u32);

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Component, Serialize, Deserialize)]
pub struct ResourceNodeId(pub u32);

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Component, Serialize, Deserialize)]
pub struct FaunaId(pub u32);

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Component, Serialize, Deserialize)]
pub struct StructureId(pub u32);

// -- Spatial components --

#[derive(Debug, Clone, Copy, Component, Default, Serialize, Deserialize)]
pub struct Position(pub Position2D);

#[derive(Debug, Clone, Copy, Component, Default, Serialize, Deserialize)]
pub struct Velocity(pub Position2D);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct CurrentZone(pub ZoneId);

// -- Terrain --

#[derive(Debug, Clone, Copy, PartialEq, Eq, Component, Serialize, Deserialize)]
pub enum Terrain {
    Frozen,
    Thawing,
    Thawed,
    Flooded,
    Overgrown,
}

impl Terrain {
    pub fn parse(s: &str) -> Self {
        match s {
            "frozen" => Terrain::Frozen,
            "thawing" => Terrain::Thawing,
            "thawed" => Terrain::Thawed,
            "flooded" => Terrain::Flooded,
            "overgrown" => Terrain::Overgrown,
            _ => Terrain::Frozen,
        }
    }

    pub fn as_str(&self) -> &'static str {
        match self {
            Terrain::Frozen => "frozen",
            Terrain::Thawing => "thawing",
            Terrain::Thawed => "thawed",
            Terrain::Flooded => "flooded",
            Terrain::Overgrown => "overgrown",
        }
    }
}

// -- Zone components --

/// Marker component for zone entities. Under the point-zones model zones
/// have no spatial extent; this struct exists solely as a `With<ZoneBounds>`
/// query filter so zone entities are identifiable without ambiguity with
/// other entities that also carry `ZoneId` (e.g. route endpoints — if any
/// future subsystem needs that).
#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct ZoneBounds;

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct ThawState {
    pub level: f32, // 0.0 = frozen, 1.0 = fully thawed
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct BiosphereActivity {
    pub level: f32,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct CommInterference {
    pub factor: f32,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct HarvestNoise {
    pub level: f32,
}

// -- Route components --

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct RouteEndpoints(pub ZoneId, pub ZoneId);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct Traversable(pub bool);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct BaseTraversalCost(pub f32);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct TraversalCost(pub f32);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct RouteThawState {
    pub level: f32,
}

/// Straight-line travel distance along a route, set at spawn.
/// Equals `distance(zone_a.position, zone_b.position)` since zones are points.
#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct RouteLength(pub f32);

// -- Agent components --

/// Agent location in the graph-style topology. An agent is either inside a zone
/// (and can gather/deposit/build) or in transit on a route (and can only move).
///
/// For `OnRoute`, `progress` advances from 0.0 (at `from_zone` center) to 1.0
/// (at `to_zone` center). At progress >= 1.0 the movement system transitions
/// the agent to `InZone(to_zone)`. The `from`/`to` pair is always a subset of
/// the route's endpoints, but the direction depends on which zone the agent
/// was in when the traversal started.
#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub enum AgentLocation {
    InZone(ZoneId),
    OnRoute {
        route: RouteId,
        from_zone: ZoneId,
        to_zone: ZoneId,
        progress: f32,
    },
}

impl AgentLocation {
    pub fn in_zone(&self) -> Option<ZoneId> {
        match self {
            AgentLocation::InZone(z) => Some(*z),
            _ => None,
        }
    }

    pub fn route(&self) -> Option<RouteId> {
        match self {
            AgentLocation::OnRoute { route, .. } => Some(*route),
            _ => None,
        }
    }

    pub fn is_in_zone(&self, zone: ZoneId) -> bool {
        matches!(self, AgentLocation::InZone(z) if *z == zone)
    }
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct Energy {
    pub current: f32,
    pub max: f32,
    pub regen_rate: f32,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Component, Serialize, Deserialize)]
pub struct Exhausted(pub bool);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct PerceptionRange(pub f32);

#[derive(Debug, Clone, Copy, PartialEq, Component, Serialize, Deserialize)]
pub enum PerceptionShape {
    Circle,
    Cone { angle: f32, direction: f32 },
}

// -- Inventory --

#[derive(Debug, Clone, Component, Serialize, Deserialize)]
pub struct Inventory {
    pub slots: Vec<Option<InventorySlot>>,
    pub capacity: usize,
    /// Last acquisition or decay tick for each carried stack. Kept in the
    /// snapshot so restoring midway through a trip preserves its shelf life.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub last_decay_tick: Vec<Option<u64>>,
}

impl Inventory {
    pub fn new(capacity: usize) -> Self {
        Self {
            slots: vec![None; capacity],
            capacity,
            last_decay_tick: Vec::new(),
        }
    }

    pub fn put(&mut self, slot: usize, item: InventorySlot, tick: u64) {
        self.slots[slot] = Some(item);
        if self.last_decay_tick.len() < self.slots.len() {
            self.last_decay_tick.resize(self.slots.len(), None);
        }
        self.last_decay_tick[slot] = Some(tick);
    }

    pub fn has_empty_slot(&self) -> bool {
        self.slots.iter().any(|s| s.is_none())
    }

    pub fn first_empty_slot(&self) -> Option<usize> {
        self.slots.iter().position(|s| s.is_none())
    }
}

// -- Actions --

#[derive(Debug, Clone, Component, Serialize, Deserialize)]
pub struct ActionBuffer(pub Action);

impl Default for ActionBuffer {
    fn default() -> Self {
        Self(Action::Noop)
    }
}

#[derive(Debug, Clone, Copy, Component, Default, Serialize, Deserialize)]
pub struct ActionTimestamp(pub u64);

// -- Action outcome --

#[derive(Debug, Clone, Component, Serialize, Deserialize)]
pub struct ActionOutcome {
    pub action_submitted: ActionSummary,
    pub action_executed: ActionSummary,
    pub result: ActionResult,
    pub detail: Option<String>,
    /// Tick at which this outcome was last set. Distinguishes byte-identical
    /// retries -- prior to this field, an agent re-submitting the same action
    /// with the same params and same failure produced an indistinguishable
    /// outcome on the wire, and the Python reward layer's dict-equality stale
    /// gate would silently drop the second failure. Setting this to the
    /// current sim tick whenever the outcome is updated gives a reliable
    /// monotonic differentiator. Default 0 only matters for Default::default()
    /// callers (tests etc.); production code paths set this from clock.tick.
    pub outcome_tick: u64,
}

impl Default for ActionOutcome {
    fn default() -> Self {
        let noop_summary = ActionSummary {
            action_type: "noop".to_string(),
            target: None,
        };
        Self {
            action_submitted: noop_summary.clone(),
            action_executed: noop_summary,
            result: ActionResult::Success,
            detail: None,
            outcome_tick: 0,
        }
    }
}

// -- Multi-tick action tracking --

#[derive(Debug, Clone, Component, Serialize, Deserialize)]
pub struct OngoingAction {
    pub action: Action,
    pub ticks_remaining: u32,
    #[serde(with = "entity_bits::option")]
    pub target_entity: Option<Entity>,
    /// Tick the action was accepted (its Started outcome). Used to report
    /// ticks_elapsed when the action is interrupted (issue #182).
    pub started_tick: u64,
}

/// Sidecar record of an ActionResult::Interrupted written this tick. Lives
/// outside ActionOutcome so a later system in the deterministically ordered
/// apply_* chain (issue #185) overwriting the outcome in the same tick
/// cannot erase the interrupt. Output publishes it on the wire outcome only
/// for the tick it was recorded (recorded_tick), which also implements the
/// next-tick clear. (issue #182)
#[derive(Debug, Clone, Component, Default, Serialize, Deserialize)]
pub struct InterruptedPrior(pub Option<InterruptedPriorRecord>);

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InterruptedPriorRecord {
    pub kind: String,
    pub ticks_elapsed: u32,
    /// "redispatch" or "sim"; see InterruptedPriorWire.
    pub cause: String,
    /// Tick the interrupt was recorded; gates wire publication.
    pub recorded_tick: u64,
}

impl InterruptedPrior {
    /// Wire form of the record if it was written on `tick`, None otherwise.
    /// Interrupts are published exactly once, on the tick they occurred.
    pub fn wire_for_tick(&self, tick: u64) -> Option<thaw_protocol::InterruptedPriorWire> {
        self.0
            .as_ref()
            .filter(|r| r.recorded_tick == tick)
            .map(|r| thaw_protocol::InterruptedPriorWire {
                kind: r.kind.clone(),
                ticks_elapsed: r.ticks_elapsed,
                cause: r.cause.clone(),
            })
    }
}

// -- Corruption --

#[derive(Debug, Clone, Copy, Default, PartialEq, Component, Serialize, Deserialize)]
pub enum CorruptionState {
    #[default]
    Clean,
    Blending {
        ratio: f32,
    },
    Assimilated,
}

impl CorruptionState {
    pub fn phase_name(&self) -> &'static str {
        match self {
            CorruptionState::Clean => "clean",
            CorruptionState::Blending { .. } => "blending",
            CorruptionState::Assimilated => "assimilated",
        }
    }
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct BiosphereExposure {
    pub level: f32,
    pub decay_rate: f32,
}

impl Default for BiosphereExposure {
    fn default() -> Self {
        Self {
            level: 0.0,
            decay_rate: 0.01 / 60.0,
        }
    }
}

// -- Messages --

#[derive(Debug, Clone, Component, Default, Serialize, Deserialize)]
pub struct MessageOutbox {
    pub messages: Vec<(Message, MessageTarget)>,
}

#[derive(Debug, Clone, Component, Default, Serialize, Deserialize)]
pub struct MessageInbox {
    pub messages: Vec<Message>,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct BandwidthBudget {
    pub remaining: u32,
    pub max: u32,
    pub refill_per_tick: u32,
}

// -- Resource node components --

#[derive(Debug, Clone, Component, Serialize, Deserialize)]
pub struct ResourceNodeType(pub ResourceType);

#[derive(Debug, Clone, Component, Serialize, Deserialize)]
pub struct ResourceQuantity {
    pub current: f32,
    pub max: f32,
    pub regen_rate: f32,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub recovery_pulse: Option<crate::config::ResourceRecoveryPulse>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub seasonal_regrowth: Option<crate::config::SeasonalRegrowth>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weather_regrowth_multiplier: Option<f32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub vein_shedding: Option<crate::config::VeinShedding>,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct ResourceQuality(pub f32);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct Accessible(pub bool);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct RequiresThawLevel(pub f32);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct DegradeAtThawLevel(pub Option<f32>);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct NodeHarvestNoise(pub f32);

// -- Fauna components --

#[derive(Debug, Clone, Copy, PartialEq, Eq, Component, Serialize, Deserialize)]
pub enum FaunaType {
    Grazer,
    Stalker,
    Leviathan,
    Forager,
    SeedCarrier,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Component, Serialize, Deserialize)]
pub enum FaunaBehavior {
    Dormant,
    Patrolling,
    Alert,
    Hunting,
    Attacking,
    Retreating,
    Lurking, // stalker-specific
    Foraging,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct FaunaStats {
    pub speed_multiplier: f32,
    pub damage: f32,
    pub perception_range: f32,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct FaunaTarget(#[serde(with = "entity_bits::option")] pub Option<Entity>);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct FaunaHomeZone(pub ZoneId);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct InterestTimer(pub u64); // ticks of remaining interest/departure; a stalker's retreat

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize, Default)]
pub struct ForagerFedTicks(pub u32);

impl ForagerFedTicks {
    /// Whether a snapshot can leave the count out: zero is the default it
    /// loads as, so a world without foragers keeps its snapshot bytes.
    pub fn is_zero(&self) -> bool {
        self.0 == 0
    }
}

/// Per-fauna state added in P3 (`p3_design.md` section 4, D3 and D4).
#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct FaunaMemory {
    /// Where a stalker lurks and returns to after a retreat: its spawn
    /// position, off the zone center where scientists stand (review R13).
    pub lurk_point: Position2D,
    /// Ticks until a grazer can strike again (D4); 0 when ready.
    pub strike_cooldown: u64,
    /// Seed units carried by a seed carrier while searching for a patch.
    /// Skipped when it is exactly +0.0, so a world without seed carriers
    /// keeps its snapshot bytes; -0.0 is kept so it round-trips.
    #[serde(default, skip_serializing_if = "is_positive_zero")]
    pub seed_cargo: f32,
}

fn is_positive_zero(value: &f32) -> bool {
    value.to_bits() == 0
}

impl FaunaMemory {
    pub fn at(lurk_point: Position2D) -> Self {
        Self {
            lurk_point,
            strike_cooldown: 0,
            seed_cargo: 0.0,
        }
    }
}

// -- Outpost components --

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct Outpost;

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct ThermalRegulator {
    pub health: f32,
    pub drain_rate: f32,
    pub buffer: f32,
    pub buffer_max: f32,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct PowerGenerator {
    pub health: f32,
    pub drain_rate: f32,
    pub buffer: f32,
    pub buffer_max: f32,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct Biofilter {
    pub health: f32,
    pub drain_rate: f32,
    pub buffer: f32,
    pub buffer_max: f32,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct ProcessingStation {
    pub slots: u32,
    pub occupied: u32,
    pub operational: bool,
}

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct Integrity(pub f32);

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct ContaminationLevel(pub f32);

// -- Extraction depot --

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct ExtractionDepot {
    pub heat_cells: u32,
    pub fuel_rods: u32,
    pub filter_compound: u32,
}

// -- Structure components --

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct Structure {
    pub structure_type: StructureType,
    pub health: f32,
    pub max_health: f32,
    pub operational: bool,
}

// -- Field station processing --

#[derive(Debug, Clone, Copy, Component, Serialize, Deserialize)]
pub struct FieldStationSlots {
    pub total: u32,
    pub occupied: u32,
}

// -- Repel tracking --

#[derive(Debug, Clone, Component, Serialize, Deserialize)]
pub struct RepelAccumulator {
    pub contributors: Vec<(AgentId, u64)>, // (agent, tick of contribution)
    pub threshold: u32,
    pub window: u64,
}

// -- Agent stationarity tracking (for stalker targeting) --

#[derive(Debug, Clone, Copy, Component, Default, Serialize, Deserialize)]
pub struct StationaryTicks(pub u64);

#[derive(Debug, Clone, Copy, Component, Default, Serialize, Deserialize)]
pub struct PreviousPosition(pub Position2D);

/// Per-agent message send counter, reset each tick.
#[derive(Debug, Clone, Copy, Component, Default, Serialize, Deserialize)]
pub struct MessagesSentThisTick(pub u32);

/// Per-agent message receive counter, reset each tick.
#[derive(Debug, Clone, Copy, Component, Default, Serialize, Deserialize)]
pub struct MessagesReceivedThisTick(pub u32);

/// Serde for the two components that hold an `Entity`. The entity is written
/// as its 64-bit form. The number means nothing outside the world that wrote
/// it: `snapshot::load_world` maps it to the respawned entity through the sim
/// id recorded for every saved entity.
pub mod entity_bits {
    pub mod option {
        use bevy_ecs::entity::Entity;
        use serde::{Deserialize, Deserializer, Serialize, Serializer};

        pub fn serialize<S: Serializer>(
            value: &Option<Entity>,
            serializer: S,
        ) -> Result<S::Ok, S::Error> {
            value.map(Entity::to_bits).serialize(serializer)
        }

        pub fn deserialize<'de, D: Deserializer<'de>>(
            deserializer: D,
        ) -> Result<Option<Entity>, D::Error> {
            match Option::<u64>::deserialize(deserializer)? {
                None => Ok(None),
                Some(bits) => Entity::try_from_bits(bits)
                    .map(Some)
                    .ok_or_else(|| serde::de::Error::custom(format!("invalid entity bits {bits}"))),
            }
        }
    }
}
