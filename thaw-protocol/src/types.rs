use serde::de::{self, Visitor};
use serde::{Deserialize, Deserializer, Serialize, Serializer};
use std::fmt;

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
    /// Registry goods the depot must also hold by the extraction tick, by
    /// item ID. Empty in every config written before it existed, which
    /// then serializes exactly as before.
    #[serde(default, skip_serializing_if = "std::collections::BTreeMap::is_empty")]
    pub required_goods: std::collections::BTreeMap<ItemType, u32>,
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
    #[serde(rename = "complete_research")]
    CompleteResearch { node_ids: Vec<String> },
    #[serde(rename = "complete_any_research")]
    CompleteAnyResearch { node_ids: Vec<String> },
    #[serde(rename = "deliver_item_quantity")]
    DeliverItemQuantity { item: ItemType, quantity: u32 },
    #[serde(rename = "build_structure")]
    BuildStructure {
        structure: StructureType,
        zone_id: u32,
    },
    #[serde(rename = "clean_zone_pollution")]
    CleanZonePollution { zone_id: u32, max_level: f32 },
    /// One of these goals is enough to satisfy the containing scenario goal.
    #[serde(rename = "any_of")]
    AnyOf { criteria: Vec<ScenarioCriterion> },
    #[serde(rename = "maintain_structure_health")]
    MaintainStructureHealth {
        structure: StructureType,
        zone_id: u32,
        min_health_fraction: f32,
    },
}

impl ScenarioCriterion {
    /// Visit each concrete goal inside this criterion, skipping choice groups.
    pub fn visit_leaves(&self, visitor: &mut impl FnMut(&ScenarioCriterion)) {
        match self {
            Self::AnyOf { criteria } => {
                for criterion in criteria {
                    criterion.visit_leaves(visitor);
                }
            }
            criterion => visitor(criterion),
        }
    }
}

// -- Resource and item types --

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ResourceType {
    GeothermalOre,
    CryoCrystal,
    XenofloraSample,
    /// A resource declared in the active content registry.
    Custom(String),
}

impl Serialize for ResourceType {
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: Serializer,
    {
        match self {
            Self::GeothermalOre => {
                serializer.serialize_unit_variant("ResourceType", 0, "GeothermalOre")
            }
            Self::CryoCrystal => {
                serializer.serialize_unit_variant("ResourceType", 1, "CryoCrystal")
            }
            Self::XenofloraSample => {
                serializer.serialize_unit_variant("ResourceType", 2, "XenofloraSample")
            }
            Self::Custom(id) => serializer.serialize_str(id),
        }
    }
}

impl<'de> Deserialize<'de> for ResourceType {
    fn deserialize<D>(deserializer: D) -> Result<Self, D::Error>
    where
        D: Deserializer<'de>,
    {
        struct ResourceVisitor;
        impl Visitor<'_> for ResourceVisitor {
            type Value = ResourceType;

            fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str("a built-in resource or a custom resource ID")
            }

            fn visit_str<E>(self, value: &str) -> Result<Self::Value, E>
            where
                E: de::Error,
            {
                Ok(match value {
                    "GeothermalOre" => ResourceType::GeothermalOre,
                    "CryoCrystal" => ResourceType::CryoCrystal,
                    "XenofloraSample" => ResourceType::XenofloraSample,
                    other => ResourceType::Custom(other.to_string()),
                })
            }

            fn visit_string<E>(self, value: String) -> Result<Self::Value, E>
            where
                E: de::Error,
            {
                self.visit_str(&value)
            }

            fn visit_u64<E>(self, value: u64) -> Result<Self::Value, E>
            where
                E: de::Error,
            {
                match value {
                    0 => Ok(ResourceType::GeothermalOre),
                    1 => Ok(ResourceType::CryoCrystal),
                    2 => Ok(ResourceType::XenofloraSample),
                    _ => Err(E::custom(format!(
                        "unknown built-in resource index {value}"
                    ))),
                }
            }
        }
        deserializer.deserialize_any(ResourceVisitor)
    }
}

#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord)]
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
    /// An item declared in the active content registry.
    Custom(String),
}

impl Serialize for ItemType {
    fn serialize<S>(&self, serializer: S) -> Result<S::Ok, S::Error>
    where
        S: Serializer,
    {
        match self {
            Self::GeothermalOre => {
                serializer.serialize_unit_variant("ItemType", 0, "GeothermalOre")
            }
            Self::CryoCrystal => serializer.serialize_unit_variant("ItemType", 1, "CryoCrystal"),
            Self::XenofloraSample => {
                serializer.serialize_unit_variant("ItemType", 2, "XenofloraSample")
            }
            Self::HeatCell => serializer.serialize_unit_variant("ItemType", 3, "HeatCell"),
            Self::FuelRod => serializer.serialize_unit_variant("ItemType", 4, "FuelRod"),
            Self::FilterCompound => {
                serializer.serialize_unit_variant("ItemType", 5, "FilterCompound")
            }
            Self::BuildingMaterial => {
                serializer.serialize_unit_variant("ItemType", 6, "BuildingMaterial")
            }
            Self::Custom(id) => serializer.serialize_str(id),
        }
    }
}

impl<'de> Deserialize<'de> for ItemType {
    fn deserialize<D>(deserializer: D) -> Result<Self, D::Error>
    where
        D: Deserializer<'de>,
    {
        struct ItemVisitor;
        impl Visitor<'_> for ItemVisitor {
            type Value = ItemType;

            fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str("a built-in item or a custom item ID")
            }

            fn visit_str<E>(self, value: &str) -> Result<Self::Value, E>
            where
                E: de::Error,
            {
                Ok(match value {
                    "GeothermalOre" => ItemType::GeothermalOre,
                    "CryoCrystal" => ItemType::CryoCrystal,
                    "XenofloraSample" => ItemType::XenofloraSample,
                    "HeatCell" => ItemType::HeatCell,
                    "FuelRod" => ItemType::FuelRod,
                    "FilterCompound" => ItemType::FilterCompound,
                    "BuildingMaterial" => ItemType::BuildingMaterial,
                    other => ItemType::Custom(other.to_string()),
                })
            }

            fn visit_string<E>(self, value: String) -> Result<Self::Value, E>
            where
                E: de::Error,
            {
                self.visit_str(&value)
            }

            fn visit_u64<E>(self, value: u64) -> Result<Self::Value, E>
            where
                E: de::Error,
            {
                match value {
                    0 => Ok(ItemType::GeothermalOre),
                    1 => Ok(ItemType::CryoCrystal),
                    2 => Ok(ItemType::XenofloraSample),
                    3 => Ok(ItemType::HeatCell),
                    4 => Ok(ItemType::FuelRod),
                    5 => Ok(ItemType::FilterCompound),
                    6 => Ok(ItemType::BuildingMaterial),
                    _ => Err(E::custom(format!("unknown built-in item index {value}"))),
                }
            }
        }
        deserializer.deserialize_any(ItemVisitor)
    }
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

    /// Stable inventory label for wire observations. Built-in labels retain
    /// their historical enum names; authored goods use their registry IDs.
    pub fn observation_id(&self) -> String {
        match self {
            ItemType::Custom(id) => id.clone(),
            _ => format!("{self:?}"),
        }
    }

    pub fn from_resource_type(rt: &ResourceType) -> Self {
        match rt {
            ResourceType::GeothermalOre => ItemType::GeothermalOre,
            ResourceType::CryoCrystal => ItemType::CryoCrystal,
            ResourceType::XenofloraSample => ItemType::XenofloraSample,
            ResourceType::Custom(id) => ItemType::Custom(id.clone()),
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

#[derive(Debug, Clone, Serialize, Deserialize)]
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
        #[serde(default, skip_serializing_if = "Option::is_none")]
        recipe_id: Option<String>,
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
    /// File a quarantine on scientist `target` (P4, protocol 0.10.0). The
    /// filer must stand in the station zone; `target` may be the filer.
    Quarantine {
        target: u32,
    },
    /// Update this scientist's single shared note at its current zone.
    SetTeamMarker {
        text: String,
    },
    /// Claim the current note from `owner` as a task on the opt-in board.
    ClaimTeamTask {
        owner: u32,
        updated_tick: u64,
        text: String,
    },
    /// Release a task claimed by this scientist.
    ReleaseTeamTask {
        owner: u32,
        updated_tick: u64,
    },
    /// Transfer one raw inventory stack into the opt-in outpost cache.
    StoreRaw {
        slot: usize,
    },
    /// Transfer a cached raw stack into the first empty inventory slot.
    TakeRaw {
        cache_slot: usize,
    },
    /// Restore one damaged outpost subsystem with carried BuildingMaterial.
    Maintenance {
        subsystem: String,
    },
    /// Publish a route currently visible to this scientist to the team map.
    PublishRoute {
        route_id: u32,
    },
    /// Transfer a carried raw stack directly to a nearby scientist.
    GiveRaw {
        target: u32,
        slot: usize,
    },
    /// Use an episode-authored, visible world control.
    Interact {
        interaction_id: u32,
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
            Action::Maintenance { .. } => "maintenance",
            Action::PublishRoute { .. } => "publish_route",
            Action::Repel { .. } => "repel",
            Action::SendMessage { .. } => "send_message",
            Action::Quarantine { .. } => "quarantine",
            Action::SetTeamMarker { .. } => "set_team_marker",
            Action::ClaimTeamTask { .. } => "claim_team_task",
            Action::ReleaseTeamTask { .. } => "release_team_task",
            Action::StoreRaw { .. } => "store_raw",
            Action::TakeRaw { .. } => "take_raw",
            Action::GiveRaw { .. } => "give_raw",
            Action::Interact { .. } => "interact",
        }
    }
}

// -- Suspicion --

/// Why a `Suspect` message names a teammate (P4, protocol 0.10.0):
/// `"spoiled_deposit"` (a deposit that did not raise its buffer),
/// `"drain_at_station"` (idling in the station zone while the drains run
/// fast), `"idle"` (standing idle away from the station) or `"other"`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SuspectReason {
    SpoiledDeposit,
    DrainAtStation,
    Idle,
    Other,
}

impl SuspectReason {
    pub fn as_str(self) -> &'static str {
        match self {
            SuspectReason::SpoiledDeposit => "spoiled_deposit",
            SuspectReason::DrainAtStation => "drain_at_station",
            SuspectReason::Idle => "idle",
            SuspectReason::Other => "other",
        }
    }
}

// -- Fauna --

/// A kind of fauna, as schedules, messages and the spectator header name it:
/// `"leviathan"`, `"stalker"`, `"grazer"`, `"forager"` or
/// `"seed_carrier"`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum FaunaKind {
    Leviathan,
    Stalker,
    Grazer,
    Forager,
    SeedCarrier,
}

impl FaunaKind {
    pub fn as_str(self) -> &'static str {
        match self {
            FaunaKind::Leviathan => "leviathan",
            FaunaKind::Stalker => "stalker",
            FaunaKind::Grazer => "grazer",
            FaunaKind::Forager => "forager",
            FaunaKind::SeedCarrier => "seed_carrier",
        }
    }
}

// -- Messages --

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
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
    /// A claim: the sender is heading to `zone_id`, for `resource_type` when
    /// given, and expects to arrive in `eta_ticks`.
    Intent {
        zone_id: u32,
        resource_type: Option<ResourceType>,
        eta_ticks: u32,
    },
    /// Free text, at most `TEXT_MAX_BYTES` bytes.
    Note {
        text: String,
    },
    /// A fauna sighting: `fauna_type` is in zone `zone_id` (P3, protocol
    /// 0.8.0).
    FaunaAlert {
        zone_id: u32,
        fauna_type: FaunaKind,
    },
    /// A rendezvous: meet in zone `zone_id` at tick `at_tick` (P3, protocol
    /// 0.8.0).
    Rally {
        zone_id: u32,
        at_tick: u64,
    },
    /// A suspicion voiced without acting on it: the sender suspects
    /// scientist `agent` of corruption, for `reason_code` (P4, protocol
    /// 0.10.0).
    Suspect {
        agent: u32,
        reason_code: SuspectReason,
    },
    /// Recipient-only result of opt-in channel corruption. Scientists cannot send it.
    Garbled,
    /// A placed signal from the shared ping vocabulary (protocol 0.11.0,
    /// docs/play/pings.md): `kind` in zone `zone_id`, at `position` when the
    /// sender places it on a point it can see. Appended after `Garbled` so
    /// every earlier variant keeps its encoding.
    Ping {
        kind: PingKind,
        zone_id: u32,
        #[serde(default)]
        position: Option<Position2D>,
    },
}

/// The closed ping vocabulary (protocol 0.11.0): each kind has one plain
/// meaning, shared by people and models.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum PingKind {
    /// Look here.
    Look,
    /// I am going here.
    Go,
    /// Need help here.
    Help,
    /// Danger here.
    Danger,
    /// Done here.
    Done,
    /// Do not come here.
    No,
}

impl PingKind {
    pub const ALL: [PingKind; 6] = [
        PingKind::Look,
        PingKind::Go,
        PingKind::Help,
        PingKind::Danger,
        PingKind::Done,
        PingKind::No,
    ];

    pub fn as_str(self) -> &'static str {
        match self {
            PingKind::Look => "look",
            PingKind::Go => "go",
            PingKind::Help => "help",
            PingKind::Danger => "danger",
            PingKind::Done => "done",
            PingKind::No => "no",
        }
    }
}

/// Text bytes a payload carries at its base cost. Each started block of 16
/// bytes past these costs one more bandwidth unit.
pub const TEXT_FREE_BYTES: usize = 16;

/// The most text bytes a payload may carry. The sim rejects a longer one as
/// `too_long` and charges nothing; it never truncates a message.
pub const TEXT_MAX_BYTES: usize = 120;

impl MessagePayload {
    /// The cost of the payload's kind, before any charge for its text.
    pub fn base_cost(&self) -> u32 {
        match self {
            MessagePayload::ResourceSighting { .. } => 2,
            MessagePayload::ThreatAlert { .. } => 2,
            MessagePayload::PositionReport { .. } => 1,
            MessagePayload::RoleDeclaration { .. } => 1,
            MessagePayload::CoordinationRequest { .. } => 3,
            MessagePayload::CoordinationAck { .. } => 1,
            MessagePayload::InventoryReport { .. } => 2,
            MessagePayload::Warning { .. } => 2,
            MessagePayload::Intent { .. } => 1,
            MessagePayload::Note { .. } => 1,
            MessagePayload::FaunaAlert { .. } => 1,
            MessagePayload::Rally { .. } => 2,
            MessagePayload::Suspect { .. } => 1,
            MessagePayload::Garbled => 0,
            MessagePayload::Ping { .. } => 1,
        }
    }

    /// The UTF-8 bytes of all the payload's string fields together.
    pub fn text_bytes(&self) -> usize {
        match self {
            MessagePayload::ResourceSighting { .. }
            | MessagePayload::ThreatAlert { .. }
            | MessagePayload::CoordinationAck { .. }
            | MessagePayload::Intent { .. }
            | MessagePayload::FaunaAlert { .. }
            | MessagePayload::Rally { .. }
            | MessagePayload::Suspect { .. }
            | MessagePayload::Ping { .. } => 0,
            MessagePayload::Garbled => 0,
            MessagePayload::PositionReport { current_action, .. } => current_action.len(),
            MessagePayload::RoleDeclaration { role } => role.len(),
            MessagePayload::CoordinationRequest { task, .. } => task.len(),
            MessagePayload::InventoryReport { contents } => {
                contents.iter().map(|(item, _)| item.len()).sum()
            }
            MessagePayload::Warning { reason, .. } => reason.len(),
            MessagePayload::Note { text } => text.len(),
        }
    }

    /// True when the text exceeds `TEXT_MAX_BYTES`.
    pub fn is_too_long(&self) -> bool {
        self.text_bytes() > TEXT_MAX_BYTES
    }

    /// Bandwidth charged for the payload: the base cost plus one unit per
    /// started 16 bytes of text beyond the first 16.
    pub fn bandwidth_cost(&self) -> u32 {
        let extra = self.text_bytes().saturating_sub(TEXT_FREE_BYTES);
        self.base_cost() + extra.div_ceil(TEXT_FREE_BYTES) as u32
    }

    /// The variant name, as a receipt reports it.
    pub fn kind(&self) -> &'static str {
        match self {
            MessagePayload::ResourceSighting { .. } => "ResourceSighting",
            MessagePayload::ThreatAlert { .. } => "ThreatAlert",
            MessagePayload::PositionReport { .. } => "PositionReport",
            MessagePayload::RoleDeclaration { .. } => "RoleDeclaration",
            MessagePayload::CoordinationRequest { .. } => "CoordinationRequest",
            MessagePayload::CoordinationAck { .. } => "CoordinationAck",
            MessagePayload::InventoryReport { .. } => "InventoryReport",
            MessagePayload::Warning { .. } => "Warning",
            MessagePayload::Intent { .. } => "Intent",
            MessagePayload::Note { .. } => "Note",
            MessagePayload::FaunaAlert { .. } => "FaunaAlert",
            MessagePayload::Rally { .. } => "Rally",
            MessagePayload::Suspect { .. } => "Suspect",
            MessagePayload::Garbled => "Garbled",
            MessagePayload::Ping { .. } => "Ping",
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

#[cfg(test)]
mod tests {
    use super::*;

    /// An extraction config without registry goods keeps its earlier
    /// bytes, and an earlier config still parses.
    #[test]
    fn extraction_without_registry_goods_encodes_as_before() {
        let plain = ExtractionConfig {
            extraction_tick: 500,
            required_heat_cells: 3,
            required_fuel_rods: 2,
            required_filter_compound: 1,
            required_goods: Default::default(),
        };
        // A four-element positional array, as before the field existed.
        assert_eq!(
            rmp_serde::to_vec(&plain).unwrap(),
            vec![0x94, 0xcd, 0x01, 0xf4, 0x03, 0x02, 0x01]
        );
        assert_eq!(
            serde_json::to_string(&plain).unwrap(),
            r#"{"extraction_tick":500,"required_heat_cells":3,"required_fuel_rods":2,"required_filter_compound":1}"#
        );
        let old: ExtractionConfig = serde_json::from_str(
            r#"{"extraction_tick":500,"required_heat_cells":3,"required_fuel_rods":2,"required_filter_compound":1}"#,
        )
        .unwrap();
        assert!(old.required_goods.is_empty());
        let with_goods: ExtractionConfig = serde_json::from_str(
            r#"{"extraction_tick":500,"required_heat_cells":0,"required_fuel_rods":0,"required_filter_compound":0,"required_goods":{"ceramic":2}}"#,
        )
        .unwrap();
        assert_eq!(
            with_goods
                .required_goods
                .get(&ItemType::Custom("ceramic".to_string())),
            Some(&2)
        );
    }

    #[test]
    fn a_ping_round_trips_in_json_and_messagepack_and_costs_one() {
        let parsed: MessagePayload =
            serde_json::from_str(r#"{"Ping":{"kind":"danger","zone_id":2}}"#).unwrap();
        let MessagePayload::Ping {
            kind,
            zone_id,
            position,
        } = &parsed
        else {
            panic!("not a ping: {parsed:?}");
        };
        assert_eq!((*kind, *zone_id), (PingKind::Danger, 2));
        assert!(position.is_none(), "the point is optional");
        assert_eq!(parsed.kind(), "Ping");
        assert_eq!(parsed.bandwidth_cost(), 1);
        let placed = MessagePayload::Ping {
            kind: PingKind::Go,
            zone_id: 3,
            position: Some(Position2D { x: 90.0, y: 30.0 }),
        };
        let json = serde_json::to_value(&placed).unwrap();
        assert_eq!(json["Ping"]["kind"], "go");
        let back: MessagePayload =
            rmp_serde::from_slice(&rmp_serde::to_vec(&placed).unwrap()).unwrap();
        assert!(matches!(
            back,
            MessagePayload::Ping { kind: PingKind::Go, zone_id: 3, position: Some(p) } if p.x == 90.0
        ));
        for k in PingKind::ALL {
            assert_eq!(serde_json::to_value(k).unwrap(), k.as_str());
        }
    }

    /// Appending Ping kept every earlier variant's encoding.
    #[test]
    fn earlier_payloads_encode_as_before() {
        let note = MessagePayload::Note { text: "hi".into() };
        let garbled = MessagePayload::Garbled;
        assert_eq!(
            rmp_serde::to_vec(&note).unwrap(),
            vec![0x81, 0xa4, b'N', b'o', b't', b'e', 0x91, 0xa2, b'h', b'i']
        );
        assert_eq!(serde_json::to_string(&garbled).unwrap(), "\"Garbled\"");
    }

    fn note(bytes: usize) -> MessagePayload {
        MessagePayload::Note {
            text: "x".repeat(bytes),
        }
    }

    #[test]
    fn custom_goods_are_plain_ids_and_builtin_item_wire_values_stay_unchanged() {
        assert_eq!(
            serde_json::to_string(&ItemType::FuelRod).unwrap(),
            "\"FuelRod\""
        );
        assert_eq!(
            rmp_serde::to_vec(&ItemType::FuelRod).unwrap(),
            b"\xa7FuelRod"
        );
        assert_eq!(ItemType::GeothermalOre.observation_id(), "GeothermalOre");
        assert_eq!(
            ItemType::Custom("obsidian".to_string()).observation_id(),
            "obsidian"
        );
        assert_eq!(
            serde_json::to_string(&ResourceType::CryoCrystal).unwrap(),
            "\"CryoCrystal\""
        );
        assert_eq!(
            rmp_serde::to_vec(&ResourceType::CryoCrystal).unwrap(),
            b"\xabCryoCrystal"
        );

        let custom = ItemType::Custom("ceramic".to_string());
        assert_eq!(serde_json::to_string(&custom).unwrap(), "\"ceramic\"");
        assert_eq!(
            serde_json::from_str::<ItemType>("\"ceramic\"").unwrap(),
            custom
        );
        let custom = ResourceType::Custom("obsidian".to_string());
        assert_eq!(serde_json::to_string(&custom).unwrap(), "\"obsidian\"");
        assert_eq!(
            rmp_serde::from_slice::<ResourceType>(&rmp_serde::to_vec(&custom).unwrap()).unwrap(),
            custom
        );

        let inventory = InventorySlot {
            item_type: ItemType::Custom("ceramic".to_string()),
            quantity: 3,
            quality: 0.75,
        };
        let json = serde_json::to_string(&inventory).unwrap();
        assert_eq!(
            json,
            r#"{"item_type":"ceramic","quantity":3,"quality":0.75}"#
        );
        let decoded: InventorySlot = serde_json::from_str(&json).unwrap();
        assert_eq!(decoded.item_type, inventory.item_type);
        assert_eq!(decoded.quantity, inventory.quantity);
        assert_eq!(decoded.quality, inventory.quality);

        let builtin_inventory = InventorySlot {
            item_type: ItemType::FuelRod,
            quantity: 1,
            quality: 1.0,
        };
        assert_eq!(
            serde_json::to_string(&builtin_inventory).unwrap(),
            r#"{"item_type":"FuelRod","quantity":1,"quality":1.0}"#
        );
        let decoded: InventorySlot =
            rmp_serde::from_slice(&rmp_serde::to_vec(&inventory).unwrap()).unwrap();
        assert_eq!(decoded.item_type, inventory.item_type);
        assert_eq!(decoded.quantity, inventory.quantity);
        assert_eq!(decoded.quality, inventory.quality);

        let action = Action::Process {
            input_slot: 1,
            station: 0,
            building_material: false,
            recipe_id: Some("obsidian_to_ceramic".to_string()),
        };
        let json = serde_json::to_string(&action).unwrap();
        assert_eq!(
            json,
            r#"{"Process":{"input_slot":1,"station":0,"building_material":false,"recipe_id":"obsidian_to_ceramic"}}"#
        );
        let decoded: Action = serde_json::from_str(&json).unwrap();
        assert!(
            matches!(decoded, Action::Process { recipe_id: Some(id), .. } if id == "obsidian_to_ceramic")
        );
        let legacy_action = Action::Process {
            input_slot: 1,
            station: 0,
            building_material: false,
            recipe_id: None,
        };
        assert_eq!(
            serde_json::to_string(&legacy_action).unwrap(),
            r#"{"Process":{"input_slot":1,"station":0,"building_material":false}}"#
        );
        let decoded: Action = rmp_serde::from_slice(&rmp_serde::to_vec(&action).unwrap()).unwrap();
        assert!(
            matches!(decoded, Action::Process { recipe_id: Some(id), .. } if id == "obsidian_to_ceramic")
        );
    }

    #[test]
    fn text_is_charged_per_started_block_past_the_free_bytes() {
        assert_eq!(note(0).bandwidth_cost(), 1);
        assert_eq!(note(16).bandwidth_cost(), 1);
        assert_eq!(note(17).bandwidth_cost(), 2);
        assert_eq!(note(32).bandwidth_cost(), 2);
        assert_eq!(note(40).bandwidth_cost(), 3);
        assert_eq!(note(64).bandwidth_cost(), 4);
        assert_eq!(note(120).bandwidth_cost(), 8);
        assert!(!note(120).is_too_long());
        assert!(note(121).is_too_long());
    }

    #[test]
    fn short_strings_keep_the_old_costs() {
        let position = Position2D { x: 1.0, y: 2.0 };
        let old = [
            (
                MessagePayload::ResourceSighting {
                    position,
                    resource_type: ResourceType::CryoCrystal,
                    quantity: 3.0,
                },
                2,
            ),
            (
                MessagePayload::ThreatAlert {
                    position,
                    fauna_count: 2,
                },
                2,
            ),
            (
                MessagePayload::PositionReport {
                    position,
                    current_action: "gathering".into(),
                },
                1,
            ),
            (
                MessagePayload::RoleDeclaration {
                    role: "scout".into(),
                },
                1,
            ),
            (
                MessagePayload::CoordinationRequest {
                    task: "haul ore".into(),
                    position,
                    needed_agents: 1,
                },
                3,
            ),
            (
                MessagePayload::CoordinationAck {
                    request_id: 1,
                    eta_ticks: 4,
                },
                1,
            ),
            (
                MessagePayload::InventoryReport {
                    contents: vec![("HeatCell".into(), 2)],
                },
                2,
            ),
            (
                MessagePayload::Warning {
                    target_agent: 1,
                    reason: "stalker".into(),
                },
                2,
            ),
            (
                MessagePayload::Intent {
                    zone_id: 3,
                    resource_type: Some(ResourceType::GeothermalOre),
                    eta_ticks: 40,
                },
                1,
            ),
        ];
        for (payload, cost) in old {
            assert_eq!(payload.bandwidth_cost(), cost, "{}", payload.kind());
        }
        let long_role = MessagePayload::RoleDeclaration {
            role: "r".repeat(17),
        };
        assert_eq!(long_role.bandwidth_cost(), 2);
    }

    #[test]
    fn appended_variants_keep_the_existing_encodings() {
        let payload = MessagePayload::RoleDeclaration {
            role: "scout".into(),
        };
        assert_eq!(
            serde_json::to_string(&payload).unwrap(),
            r#"{"RoleDeclaration":{"role":"scout"}}"#
        );
        let intent = MessagePayload::Intent {
            zone_id: 4,
            resource_type: None,
            eta_ticks: 9,
        };
        let back: MessagePayload =
            rmp_serde::from_slice(&rmp_serde::to_vec(&intent).unwrap()).unwrap();
        assert_eq!(back.kind(), "Intent");
        let back: MessagePayload =
            serde_json::from_str(r#"{"Note":{"text":"zone 4 dry"}}"#).unwrap();
        assert_eq!(back.text_bytes(), 10);
    }

    #[test]
    fn delivery_scenario_criterion_round_trips() {
        let criterion = ScenarioCriterion::DeliverItemQuantity {
            item: ItemType::FuelRod,
            quantity: 3,
        };
        assert_eq!(
            serde_json::to_string(&criterion).unwrap(),
            r#"{"type":"deliver_item_quantity","item":"FuelRod","quantity":3}"#
        );
        let back: ScenarioCriterion =
            rmp_serde::from_slice(&rmp_serde::to_vec(&criterion).unwrap()).unwrap();
        assert!(matches!(
            back,
            ScenarioCriterion::DeliverItemQuantity {
                item: ItemType::FuelRod,
                quantity: 3
            }
        ));
    }

    #[test]
    fn alternate_scenario_goal_round_trips() {
        let criterion = ScenarioCriterion::AnyOf {
            criteria: vec![
                ScenarioCriterion::BuildStructure {
                    structure: StructureType::CommRelay,
                    zone_id: 1,
                },
                ScenarioCriterion::DeliverItemQuantity {
                    item: ItemType::FuelRod,
                    quantity: 1,
                },
            ],
        };
        let json = serde_json::to_string(&criterion).unwrap();
        assert!(json.contains(r#""type":"any_of""#));
        let decoded: ScenarioCriterion = serde_json::from_str(&json).unwrap();
        assert!(matches!(decoded, ScenarioCriterion::AnyOf { criteria } if criteria.len() == 2));
    }

    #[test]
    fn build_structure_scenario_criterion_round_trips() {
        let criterion = ScenarioCriterion::BuildStructure {
            structure: StructureType::CommRelay,
            zone_id: 4,
        };
        assert_eq!(
            serde_json::to_string(&criterion).unwrap(),
            r#"{"type":"build_structure","structure":"CommRelay","zone_id":4}"#
        );
        let back: ScenarioCriterion =
            rmp_serde::from_slice(&rmp_serde::to_vec(&criterion).unwrap()).unwrap();
        assert!(matches!(
            back,
            ScenarioCriterion::BuildStructure {
                structure: StructureType::CommRelay,
                zone_id: 4
            }
        ));
    }

    #[test]
    fn maintain_structure_health_scenario_criterion_round_trips() {
        let criterion = ScenarioCriterion::MaintainStructureHealth {
            structure: StructureType::CommRelay,
            zone_id: 4,
            min_health_fraction: 0.8,
        };
        let json = serde_json::to_value(&criterion).unwrap();
        assert_eq!(json["type"], "maintain_structure_health");
        assert_eq!(json["structure"], "CommRelay");
        assert_eq!(json["zone_id"], 4);
        assert!((json["min_health_fraction"].as_f64().unwrap() - 0.8).abs() < 1e-7);
        let back: ScenarioCriterion =
            rmp_serde::from_slice(&rmp_serde::to_vec(&criterion).unwrap()).unwrap();
        assert!(matches!(
            back,
            ScenarioCriterion::MaintainStructureHealth {
                structure: StructureType::CommRelay,
                zone_id: 4,
                min_health_fraction
            } if (min_health_fraction - 0.8).abs() < f32::EPSILON
        ));
    }

    /// The P3 kinds (0.8.0): their JSON shape, costs, and a msgpack round
    /// trip.
    #[test]
    fn fauna_alert_and_rally() {
        let alert: MessagePayload =
            serde_json::from_str(r#"{"FaunaAlert":{"zone_id":3,"fauna_type":"leviathan"}}"#)
                .unwrap();
        assert_eq!(alert.kind(), "FaunaAlert");
        assert_eq!(alert.bandwidth_cost(), 1);
        assert_eq!(
            serde_json::to_string(&alert).unwrap(),
            r#"{"FaunaAlert":{"zone_id":3,"fauna_type":"leviathan"}}"#
        );
        let rally = MessagePayload::Rally {
            zone_id: 3,
            at_tick: 4200,
        };
        assert_eq!(rally.bandwidth_cost(), 2);
        assert_eq!(
            serde_json::to_string(&rally).unwrap(),
            r#"{"Rally":{"zone_id":3,"at_tick":4200}}"#
        );
        let back: MessagePayload =
            rmp_serde::from_slice(&rmp_serde::to_vec(&rally).unwrap()).unwrap();
        assert_eq!(back.kind(), "Rally");
        assert!(
            serde_json::from_str::<MessagePayload>(
                r#"{"FaunaAlert":{"zone_id":3,"fauna_type":"kraken"}}"#
            )
            .is_err()
        );
    }

    /// The P4 additions (0.10.0): the quarantine action and the suspect
    /// kind, their JSON shape, cost and a msgpack round trip.
    #[test]
    fn quarantine_and_suspect() {
        let action: Action = serde_json::from_str(r#"{"Quarantine":{"target":2}}"#).unwrap();
        assert_eq!(action.action_type_str(), "quarantine");
        assert_eq!(
            serde_json::to_string(&action).unwrap(),
            r#"{"Quarantine":{"target":2}}"#
        );
        let back: Action = rmp_serde::from_slice(&rmp_serde::to_vec(&action).unwrap()).unwrap();
        assert!(matches!(back, Action::Quarantine { target: 2 }));
        let suspect: MessagePayload =
            serde_json::from_str(r#"{"Suspect":{"agent":1,"reason_code":"spoiled_deposit"}}"#)
                .unwrap();
        assert_eq!(suspect.kind(), "Suspect");
        assert_eq!(suspect.bandwidth_cost(), 1);
        let back: MessagePayload =
            rmp_serde::from_slice(&rmp_serde::to_vec(&suspect).unwrap()).unwrap();
        assert_eq!(back.kind(), "Suspect");
        assert!(
            serde_json::from_str::<MessagePayload>(
                r#"{"Suspect":{"agent":1,"reason_code":"vibes"}}"#
            )
            .is_err()
        );
        // The older variants keep their encodings.
        let noop = serde_json::to_string(&Action::Noop).unwrap();
        assert_eq!(noop, r#""Noop""#);
    }

    #[test]
    fn interact_action_round_trips_through_json_and_messagepack() {
        let json = r#"{"Interact":{"interaction_id":4294967295}}"#;
        let action: Action = serde_json::from_str(json).unwrap();
        assert_eq!(action.action_type_str(), "interact");
        assert_eq!(serde_json::to_string(&action).unwrap(), json);
        let back: Action = rmp_serde::from_slice(&rmp_serde::to_vec(&action).unwrap()).unwrap();
        assert!(matches!(
            back,
            Action::Interact {
                interaction_id: u32::MAX
            }
        ));
    }

    #[test]
    fn garbled_is_a_distinct_recipient_payload() {
        let payload = MessagePayload::Garbled;
        assert_eq!(payload.kind(), "Garbled");
        assert_eq!(serde_json::to_string(&payload).unwrap(), r#""Garbled""#);
        let back: MessagePayload =
            rmp_serde::from_slice(&rmp_serde::to_vec(&payload).unwrap()).unwrap();
        assert!(matches!(back, MessagePayload::Garbled));
    }
}
