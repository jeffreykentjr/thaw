use serde::{Deserialize, Serialize};

// -- Position --

#[derive(Debug, Clone, Copy, Serialize, Deserialize, Default)]
pub struct Position2D {
    pub x: f32,
    pub y: f32,
}

// -- Game mode config types (wire-visible) --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExtractionConfig {
    pub extraction_tick: u64,
    pub required_heat_cells: u32,
    pub required_fuel_rods: u32,
    pub required_filter_compound: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum ScenarioCriterion {
    #[serde(rename = "survive_ticks")]
    SurviveTicks { ticks: u64 },
    #[serde(rename = "maintain_throughput")]
    MaintainThroughput { min_rate: f32, for_ticks: u64 },
    #[serde(rename = "detect_corruption")]
    DetectCorruption { max_latency_ticks: u64 },
    #[serde(rename = "recover_from_plague")]
    RecoverFromPlague {
        resource_type: String,
        recovery_ticks: u64,
    },
    #[serde(rename = "repel_leviathan")]
    RepelLeviathan { max_ticks: u64 },
}

// -- Resource and item types --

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

// -- Inventory --

#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
pub struct InventorySlot {
    pub item_type: ItemType,
    pub quantity: u32,
    pub quality: f32,
}

// -- Structure type --

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum StructureType {
    FieldStation,
    CommRelay,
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

// -- Messages --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum MessageTarget {
    Agent(u32),
    Broadcast,
}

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

// -- Action results --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum ActionResult {
    Success,
    Started, // multi-tick action accepted on the dispatch tick
    Pending, // multi-tick action continuing past its dispatch tick
    FailedPrecondition,
    Interrupted,
    Deflected,
    Invalid,
    Exhausted,
}

impl ActionResult {
    pub fn as_str(&self) -> &'static str {
        match self {
            ActionResult::Success => "success",
            ActionResult::Started => "started",
            ActionResult::Pending => "pending",
            ActionResult::FailedPrecondition => "failed_precondition",
            ActionResult::Interrupted => "interrupted",
            ActionResult::Deflected => "deflected",
            ActionResult::Invalid => "invalid",
            ActionResult::Exhausted => "exhausted",
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ActionSummary {
    pub action_type: String,
    pub target: Option<u64>,
}
