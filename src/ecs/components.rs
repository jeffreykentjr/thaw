use bevy_ecs::prelude::*;
use serde::{Deserialize, Serialize};

use crate::config::Position2D;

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

#[derive(Debug, Clone, Copy, Component)]
pub struct ZoneBounds {
    pub radius: f32,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct ThawState {
    pub level: f32, // 0.0 = frozen, 1.0 = fully thawed
}

#[derive(Debug, Clone, Copy, Component)]
pub struct BiosphereActivity {
    pub level: f32,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct CommInterference {
    pub factor: f32,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct HarvestNoise {
    pub level: f32,
}

// -- Route components --

#[derive(Debug, Clone, Copy, Component)]
pub struct RouteEndpoints(pub ZoneId, pub ZoneId);

#[derive(Debug, Clone, Copy, Component)]
pub struct Traversable(pub bool);

#[derive(Debug, Clone, Copy, Component)]
pub struct BaseTraversalCost(pub f32);

#[derive(Debug, Clone, Copy, Component)]
pub struct TraversalCost(pub f32);

#[derive(Debug, Clone, Copy, Component)]
pub struct RouteThawState {
    pub level: f32,
}

// -- Agent components --

#[derive(Debug, Clone, Copy, Component)]
pub struct Energy {
    pub current: f32,
    pub max: f32,
    pub regen_rate: f32,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Component)]
pub struct Exhausted(pub bool);

#[derive(Debug, Clone, Copy, Component)]
pub struct PerceptionRange(pub f32);

#[derive(Debug, Clone, Copy, PartialEq, Component, Serialize, Deserialize)]
pub enum PerceptionShape {
    Circle,
    Cone { angle: f32, direction: f32 },
}

// -- Inventory --

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum ResourceType {
    GeothermalOre,
    CryoCrystal,
    XenofloraSample,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum ItemType {
    // Raw resources
    GeothermalOre,
    CryoCrystal,
    XenofloraSample,
    // Processed goods
    HeatCell,
    FuelRod,
    FilterCompound,
    // Construction
    BuildingMaterial,
}

impl ItemType {
    pub fn is_raw(&self) -> bool {
        matches!(
            self,
            ItemType::GeothermalOre | ItemType::CryoCrystal | ItemType::XenofloraSample
        )
    }

    pub fn is_processed(&self) -> bool {
        matches!(
            self,
            ItemType::HeatCell | ItemType::FuelRod | ItemType::FilterCompound
        )
    }

    pub fn from_resource_type(rt: ResourceType) -> Self {
        match rt {
            ResourceType::GeothermalOre => ItemType::GeothermalOre,
            ResourceType::CryoCrystal => ItemType::CryoCrystal,
            ResourceType::XenofloraSample => ItemType::XenofloraSample,
        }
    }

    pub fn processed_form(&self) -> Option<ItemType> {
        match self {
            ItemType::GeothermalOre => Some(ItemType::HeatCell),
            ItemType::CryoCrystal => Some(ItemType::FuelRod),
            ItemType::XenofloraSample => Some(ItemType::FilterCompound),
            _ => None,
        }
    }

    pub fn processing_yield_factor(&self) -> f32 {
        match self {
            ItemType::GeothermalOre => 0.8,
            ItemType::CryoCrystal => 0.6,
            ItemType::XenofloraSample => 0.7,
            _ => 1.0, // BuildingMaterial from any raw
        }
    }
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
pub struct InventorySlot {
    pub item_type: ItemType,
    pub quantity: u32,
    pub quality: f32,
}

#[derive(Debug, Clone, Component)]
pub struct Inventory {
    pub slots: Vec<Option<InventorySlot>>,
    pub capacity: usize,
}

impl Inventory {
    pub fn new(capacity: usize) -> Self {
        Self {
            slots: vec![None; capacity],
            capacity,
        }
    }

    pub fn has_empty_slot(&self) -> bool {
        self.slots.iter().any(|s| s.is_none())
    }

    pub fn first_empty_slot(&self) -> Option<usize> {
        self.slots.iter().position(|s| s.is_none())
    }
}

// -- Actions --

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub enum Action {
    #[default]
    Noop,
    Move {
        target: Position2D,
    },
    Gather {
        resource_node: u64,
    },
    Process {
        input_slot: usize,
        station: u64,
        #[serde(default)]
        building_material: bool,
    },
    Deposit {
        target: u64,
        slot: usize,
    },
    Build {
        structure_type: StructureType,
        position: Position2D,
    },
    Repair {
        target: u64,
    },
    Repel {
        zone: u32,
    },
    SendMessage {
        message: Message,
        target: MessageTarget,
    },
}

impl Action {
    pub fn action_type_str(&self) -> &'static str {
        match self {
            Action::Noop => "noop",
            Action::Move { .. } => "move",
            Action::Gather { .. } => "gather",
            Action::Process { .. } => "process",
            Action::Deposit { .. } => "deposit",
            Action::Build { .. } => "build",
            Action::Repair { .. } => "repair",
            Action::Repel { .. } => "repel",
            Action::SendMessage { .. } => "send_message",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum StructureType {
    FieldStation,
    CommRelay,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum MessageTarget {
    Agent(u32),
    Broadcast,
}

#[derive(Debug, Clone, Component)]
pub struct ActionBuffer(pub Action);

impl Default for ActionBuffer {
    fn default() -> Self {
        Self(Action::Noop)
    }
}

#[derive(Debug, Clone, Copy, Component, Default)]
pub struct ActionTimestamp(pub u64);

// -- Action outcome --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum ActionResult {
    Success,
    FailedPrecondition,
    Interrupted,
    Deflected,
    Invalid,
    Exhausted,
    Pending, // multi-tick action in progress
}

impl ActionResult {
    pub fn as_str(&self) -> &'static str {
        match self {
            ActionResult::Success => "success",
            ActionResult::FailedPrecondition => "failed_precondition",
            ActionResult::Interrupted => "interrupted",
            ActionResult::Deflected => "deflected",
            ActionResult::Invalid => "invalid",
            ActionResult::Exhausted => "exhausted",
            ActionResult::Pending => "pending",
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ActionSummary {
    pub action_type: String,
    pub target: Option<u64>,
}

#[derive(Debug, Clone, Component, Serialize, Deserialize)]
pub struct ActionOutcome {
    pub action_submitted: ActionSummary,
    pub action_executed: ActionSummary,
    pub result: ActionResult,
    pub detail: Option<String>,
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
        }
    }
}

// -- Multi-tick action tracking --

#[derive(Debug, Clone, Component)]
pub struct OngoingAction {
    pub action: Action,
    pub ticks_remaining: u32,
    pub target_entity: Option<Entity>,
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

#[derive(Debug, Clone, Copy, Component)]
pub struct BiosphereExposure {
    pub level: f32,
    pub decay_rate: f32,
}

impl Default for BiosphereExposure {
    fn default() -> Self {
        Self {
            level: 0.0,
            decay_rate: 0.01,
        }
    }
}

// -- Messages --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Message {
    pub sender: u32,
    pub tick: u64,
    pub payload: MessagePayload,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum MessagePayload {
    ResourceSighting {
        position: Position2D,
        resource_type: ResourceType,
        quantity: f32,
    },
    ThreatAlert {
        position: Position2D,
        fauna_count: u32,
    },
    PositionReport {
        position: Position2D,
        current_action: String,
    },
    RoleDeclaration {
        role: String,
    },
    CoordinationRequest {
        task: String,
        position: Position2D,
        needed_agents: u32,
    },
    CoordinationAck {
        request_id: u32,
        eta_ticks: u32,
    },
    InventoryReport {
        contents: Vec<(String, u32)>,
    },
    Warning {
        target_agent: u32,
        reason: String,
    },
}

impl MessagePayload {
    pub fn bandwidth_cost(&self) -> u32 {
        match self {
            MessagePayload::ResourceSighting { .. } => 2,
            MessagePayload::ThreatAlert { .. } => 2,
            MessagePayload::PositionReport { .. } => 1,
            MessagePayload::RoleDeclaration { .. } => 1,
            MessagePayload::CoordinationRequest { .. } => 3,
            MessagePayload::CoordinationAck { .. } => 1,
            MessagePayload::InventoryReport { .. } => 2,
            MessagePayload::Warning { .. } => 2,
        }
    }
}

#[derive(Debug, Clone, Component, Default)]
pub struct MessageOutbox {
    pub messages: Vec<(Message, MessageTarget)>,
}

#[derive(Debug, Clone, Component, Default)]
pub struct MessageInbox {
    pub messages: Vec<Message>,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct BandwidthBudget {
    pub remaining: u32,
    pub max: u32,
    pub refill_per_tick: u32,
}

// -- Resource node components --

#[derive(Debug, Clone, Copy, Component)]
pub struct ResourceNodeType(pub ResourceType);

#[derive(Debug, Clone, Copy, Component)]
pub struct ResourceQuantity {
    pub current: f32,
    pub max: f32,
    pub regen_rate: f32,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct ResourceQuality(pub f32);

#[derive(Debug, Clone, Copy, Component)]
pub struct Accessible(pub bool);

#[derive(Debug, Clone, Copy, Component)]
pub struct RequiresThawLevel(pub f32);

#[derive(Debug, Clone, Copy, Component)]
pub struct DegradeAtThawLevel(pub Option<f32>);

#[derive(Debug, Clone, Copy, Component)]
pub struct NodeHarvestNoise(pub f32);

// -- Fauna components --

#[derive(Debug, Clone, Copy, PartialEq, Eq, Component, Serialize, Deserialize)]
pub enum FaunaType {
    Grazer,
    Stalker,
    Leviathan,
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
}

#[derive(Debug, Clone, Copy, Component)]
pub struct FaunaStats {
    pub speed_multiplier: f32,
    pub damage: f32,
    pub perception_range: f32,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct FaunaTarget(pub Option<Entity>);

#[derive(Debug, Clone, Copy, Component)]
pub struct FaunaHomeZone(pub ZoneId);

#[derive(Debug, Clone, Copy, Component)]
pub struct InterestTimer(pub u64); // ticks of remaining interest/departure

// -- Outpost components --

#[derive(Debug, Clone, Copy, Component)]
pub struct Outpost;

#[derive(Debug, Clone, Copy, Component)]
pub struct ThermalRegulator {
    pub health: f32,
    pub drain_rate: f32,
    pub buffer: f32,
    pub buffer_max: f32,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct PowerGenerator {
    pub health: f32,
    pub drain_rate: f32,
    pub buffer: f32,
    pub buffer_max: f32,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct Biofilter {
    pub health: f32,
    pub drain_rate: f32,
    pub buffer: f32,
    pub buffer_max: f32,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct ProcessingStation {
    pub slots: u32,
    pub occupied: u32,
    pub operational: bool,
}

#[derive(Debug, Clone, Copy, Component)]
pub struct Integrity(pub f32);

#[derive(Debug, Clone, Copy, Component)]
pub struct ContaminationLevel(pub f32);

// -- Extraction depot --

#[derive(Debug, Clone, Copy, Component)]
pub struct ExtractionDepot {
    pub heat_cells: u32,
    pub fuel_rods: u32,
    pub filter_compound: u32,
}

// -- Structure components --

#[derive(Debug, Clone, Copy, Component)]
pub struct Structure {
    pub structure_type: StructureType,
    pub health: f32,
    pub max_health: f32,
    pub operational: bool,
}

// -- Field station processing --

#[derive(Debug, Clone, Copy, Component)]
pub struct FieldStationSlots {
    pub total: u32,
    pub occupied: u32,
}

// -- Repel tracking --

#[derive(Debug, Clone, Component)]
pub struct RepelAccumulator {
    pub contributors: Vec<(AgentId, u64)>, // (agent, tick of contribution)
    pub threshold: u32,
    pub window: u64,
}

// -- Agent stationarity tracking (for stalker targeting) --

#[derive(Debug, Clone, Copy, Component, Default)]
pub struct StationaryTicks(pub u64);

#[derive(Debug, Clone, Copy, Component, Default)]
pub struct PreviousPosition(pub Position2D);

/// Per-agent message send counter, reset each tick.
#[derive(Debug, Clone, Copy, Component, Default)]
pub struct MessagesSentThisTick(pub u32);

/// Per-agent message receive counter, reset each tick.
#[derive(Debug, Clone, Copy, Component, Default)]
pub struct MessagesReceivedThisTick(pub u32);
