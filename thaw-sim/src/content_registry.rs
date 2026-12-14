//! Versioned declarations for built-in gameplay hooks and data-defined goods.
//!
//! New raw and processed item IDs and their recipes are registry data. Plague,
//! recovery, construction, and outpost effects still use compiled handlers.

use std::collections::BTreeSet;
use std::sync::OnceLock;

use serde::{Deserialize, Serialize};

use crate::config::{DisasterEffect, DisasterTrigger, EpisodeConfig, GameMode, ScenarioCriterion};
use crate::ecs::components::{ItemType, ResourceType, StructureType};
use crate::mechanics::DECLARATIONS;

pub const SCHEMA_VERSION: u32 = 1;
static ACTIVE_REGISTRY: OnceLock<ContentRegistry> = OnceLock::new();

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ContentRegistry {
    pub schema_version: u32,
    pub events: Vec<EventDefinition>,
    pub conditions: Vec<ConditionDefinition>,
    #[serde(default)]
    pub items: Vec<ItemDefinition>,
    #[serde(default)]
    pub recipes: Vec<RecipeDefinition>,
    #[serde(default)]
    pub buildings: Vec<BuildingDefinition>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scoring: Option<ScoringDefinition>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ScoringDefinition {
    /// Minimum extraction completion that earns a partial outcome. Zero
    /// preserves the original rule: every incomplete extraction is partial.
    pub extraction_partial_threshold: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct BuildingDefinition {
    pub id: String,
    pub material_cost: u32,
    /// Processed item consumed for construction. Missing keeps the legacy
    /// BuildingMaterial requirement.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub material_item: Option<String>,
    /// Processed item consumed to repair this structure. Missing keeps the
    /// legacy BuildingMaterial requirement.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub repair_material_item: Option<String>,
    /// A newly built field station's concurrent processing capacity.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub processing_slots: Option<u32>,
    /// Optional so older candidate registries retain episode-config timing.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub duration_ticks: Option<u32>,
    /// Only an explicit development override replaces an episode's build time.
    #[serde(default)]
    pub override_episode_duration: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ItemDefinition {
    pub id: String,
    pub kind: String,
    /// Optional label for recipe offers. Inventory and resource observations
    /// keep the stable item ID. Built-in declarations may omit this field.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub display_name: Option<String>,
    /// Optional outpost buffer refilled when this processed good is deposited.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub outpost_buffer: Option<String>,
    /// Buffer points restored by one unit of this processed good.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub outpost_buffer_amount: Option<f32>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum OutpostBuffer {
    Thermal,
    Power,
    Biofilter,
}

/// A buffer can accept deposits only while the subsystem it belongs to is
/// usable. Power-bound goods share the built-in FuelRod health requirement.
pub fn outpost_buffer_can_accept(buffer: OutpostBuffer, power_health: f32) -> bool {
    buffer != OutpostBuffer::Power || power_health > 0.0
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RecipeDefinition {
    pub id: String,
    pub input: String,
    /// Extra raw ingredients required for each unit processed from `input`.
    /// Older recipe declarations omit this field and retain one-input behavior.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub additional_inputs: Vec<RecipeIngredientDefinition>,
    pub output: String,
    pub yield_factor: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RecipeIngredientDefinition {
    pub item: String,
    pub quantity_per_input: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct EventDefinition {
    pub id: String,
    pub kind: String,
    pub mechanic: String,
    pub resource_types: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ConditionDefinition {
    pub id: String,
    pub kind: String,
    pub requires_event: String,
}

impl ContentRegistry {
    pub fn parse(text: &str) -> Result<Self, String> {
        let registry: Self =
            toml::from_str(text).map_err(|error| format!("content registry TOML: {error}"))?;
        registry.validate()?;
        Ok(registry)
    }

    pub fn validate(&self) -> Result<(), String> {
        if self.schema_version != SCHEMA_VERSION {
            return Err(format!(
                "content registry schema_version {} is unsupported (expected {})",
                self.schema_version, SCHEMA_VERSION
            ));
        }
        let mut event_ids = BTreeSet::new();
        let mut event_kinds = BTreeSet::new();
        for event in &self.events {
            if event.id.is_empty() || !event_ids.insert(event.id.as_str()) {
                return Err(format!(
                    "content event id {:?} is empty or duplicated",
                    event.id
                ));
            }
            if event.kind != "plague" || !event_kinds.insert(event.kind.as_str()) {
                return Err(format!(
                    "content event {} has unsupported or duplicated kind {:?}",
                    event.id, event.kind
                ));
            }
            if !DECLARATIONS.iter().any(|item| item.id == event.mechanic) {
                return Err(format!(
                    "content event {} refers to undeclared mechanic {:?}",
                    event.id, event.mechanic
                ));
            }
            if event.mechanic != "resource_plague" {
                return Err(format!(
                    "content event {} plague kind requires resource_plague mechanic",
                    event.id
                ));
            }
            if event.resource_types.is_empty() {
                return Err(format!("content event {} has no resource_types", event.id));
            }
            let mut resources = BTreeSet::new();
            for resource in &event.resource_types {
                if !matches!(
                    resource.as_str(),
                    "geothermal_ore" | "cryo_crystal" | "xenoflora_sample"
                ) || !resources.insert(resource.as_str())
                {
                    return Err(format!(
                        "content event {} has unsupported or duplicated resource_type {:?}",
                        event.id, resource
                    ));
                }
            }
        }
        if !event_kinds.contains("plague") {
            return Err("content registry is missing the plague event".to_string());
        }

        let mut condition_ids = BTreeSet::new();
        let mut condition_kinds = BTreeSet::new();
        for condition in &self.conditions {
            if condition.id.is_empty() || !condition_ids.insert(condition.id.as_str()) {
                return Err(format!(
                    "content condition id {:?} is empty or duplicated",
                    condition.id
                ));
            }
            if condition.kind != "recover_from_plague"
                || !condition_kinds.insert(condition.kind.as_str())
            {
                return Err(format!(
                    "content condition {} has unsupported or duplicated kind {:?}",
                    condition.id, condition.kind
                ));
            }
            if !event_ids.contains(condition.requires_event.as_str()) {
                return Err(format!(
                    "content condition {} refers to unknown event {:?}",
                    condition.id, condition.requires_event
                ));
            }
            let event = self
                .events
                .iter()
                .find(|event| event.id == condition.requires_event)
                .expect("validated event id exists");
            if event.kind != "plague" {
                return Err(format!(
                    "content condition {} requires a plague event",
                    condition.id
                ));
            }
        }
        if !condition_kinds.contains("recover_from_plague") {
            return Err(
                "content registry is missing the recover_from_plague condition".to_string(),
            );
        }

        let mut item_ids = BTreeSet::new();
        for item in &self.items {
            if item.id.is_empty() || !item_ids.insert(item.id.as_str()) {
                return Err(format!(
                    "content item id {:?} is empty or duplicated",
                    item.id
                ));
            }
            if !valid_content_id(&item.id) || !matches!(item.kind.as_str(), "raw" | "processed") {
                return Err(format!(
                    "content item {:?} needs a lowercase ID using letters, digits, and underscores and kind raw or processed",
                    item.id
                ));
            }
            if item
                .display_name
                .as_ref()
                .is_some_and(|name| name.trim().is_empty())
            {
                return Err(format!(
                    "content item {} display_name cannot be empty",
                    item.id
                ));
            }
            if item.outpost_buffer.is_some() != item.outpost_buffer_amount.is_some()
                || item
                    .outpost_buffer_amount
                    .is_some_and(|amount| !amount.is_finite() || amount <= 0.0)
                || item.outpost_buffer.as_ref().is_some_and(|buffer| {
                    item.kind != "processed"
                        || !matches!(buffer.as_str(), "thermal" | "power" | "biofilter")
                })
            {
                return Err(format!(
                    "content item {} must pair a processed-item outpost_buffer (thermal, power, or biofilter) with a positive finite outpost_buffer_amount",
                    item.id
                ));
            }
            let expected_kind = match item.id.as_str() {
                "geothermal_ore" | "cryo_crystal" | "xenoflora_sample" => Some("raw"),
                "heat_cell" | "fuel_rod" | "filter_compound" => Some("processed"),
                _ => None,
            };
            if expected_kind.is_some_and(|expected| item.kind != expected) {
                return Err(format!(
                    "built-in item {} must keep kind {}",
                    item.id,
                    expected_kind.expect("checked as some")
                ));
            }
        }
        let mut recipe_ids = BTreeSet::new();
        for recipe in &self.recipes {
            if recipe.id.is_empty() || !recipe_ids.insert(recipe.id.as_str()) {
                return Err(format!(
                    "content recipe id {:?} is empty or duplicated",
                    recipe.id
                ));
            }
            if !item_ids.contains(recipe.input.as_str())
                || !item_ids.contains(recipe.output.as_str())
            {
                return Err(format!(
                    "content recipe {} refers to an unregistered input or output item",
                    recipe.id
                ));
            }
            let input_kind = self
                .items
                .iter()
                .find(|item| item.id == recipe.input)
                .map(|item| item.kind.as_str());
            let output_kind = self
                .items
                .iter()
                .find(|item| item.id == recipe.output)
                .map(|item| item.kind.as_str());
            if input_kind != Some("raw") || output_kind != Some("processed") {
                return Err(format!(
                    "content recipe {} must convert a registered raw item into a registered processed item",
                    recipe.id
                ));
            }
            let mut ingredient_ids = BTreeSet::from([recipe.input.as_str()]);
            for ingredient in &recipe.additional_inputs {
                if !item_ids.contains(ingredient.item.as_str())
                    || !ingredient_ids.insert(ingredient.item.as_str())
                {
                    return Err(format!(
                        "content recipe {} has an unregistered or repeated ingredient {}",
                        recipe.id, ingredient.item
                    ));
                }
                let kind = self
                    .items
                    .iter()
                    .find(|item| item.id == ingredient.item)
                    .map(|item| item.kind.as_str());
                if kind != Some("raw") || ingredient.quantity_per_input == 0 {
                    return Err(format!(
                        "content recipe {} extra ingredient {} must be raw with positive quantity_per_input",
                        recipe.id, ingredient.item
                    ));
                }
            }
            if !recipe.yield_factor.is_finite()
                || recipe.yield_factor <= 0.0
                || recipe.yield_factor > 1.0
            {
                return Err(format!(
                    "content recipe {} yield_factor must be finite and in (0, 1]",
                    recipe.id
                ));
            }
        }
        let mut building_ids = BTreeSet::new();
        for building in &self.buildings {
            if !matches!(building.id.as_str(), "field_station" | "comm_relay") {
                return Err(format!(
                    "content building {} has no compiled construction handler",
                    building.id
                ));
            }
            if !building_ids.insert(building.id.as_str()) {
                return Err(format!("content building {} is duplicated", building.id));
            }
            if building.material_cost == 0 {
                return Err(format!(
                    "content building {} material_cost must be positive",
                    building.id
                ));
            }
            for (field, item_id) in [
                ("material_item", building.material_item.as_ref()),
                (
                    "repair_material_item",
                    building.repair_material_item.as_ref(),
                ),
            ] {
                let Some(item_id) = item_id else { continue };
                let item = self.registry_item_type(item_id).ok_or_else(|| {
                    format!(
                        "content building {} {field} {:?} is not registered",
                        building.id, item_id,
                    )
                })?;
                if !self.item_is_processed(&item) {
                    return Err(format!(
                        "content building {} {field} {:?} must be a processed item",
                        building.id, item_id,
                    ));
                }
            }
            if let Some(slots) = building.processing_slots {
                if building.id != "field_station" {
                    return Err(format!(
                        "content building {} cannot declare processing_slots",
                        building.id
                    ));
                }
                if !(1..=16).contains(&slots) {
                    return Err(format!(
                        "content building {} processing_slots must be in [1, 16]",
                        building.id
                    ));
                }
            }
            if building.duration_ticks == Some(0) {
                return Err(format!(
                    "content building {} duration_ticks must be positive",
                    building.id
                ));
            }
            if building.override_episode_duration && building.duration_ticks.is_none() {
                return Err(format!(
                    "content building {} override_episode_duration requires duration_ticks",
                    building.id
                ));
            }
        }
        if let Some(scoring) = &self.scoring
            && (!scoring.extraction_partial_threshold.is_finite()
                || !(0.0..=1.0).contains(&scoring.extraction_partial_threshold))
        {
            return Err(
                "content scoring extraction_partial_threshold must be finite and in [0, 1]"
                    .to_string(),
            );
        }
        Ok(())
    }

    pub fn extraction_partial_threshold(&self) -> f32 {
        self.scoring
            .as_ref()
            .map_or(0.0, |scoring| scoring.extraction_partial_threshold)
    }

    pub fn building_material_cost(&self, structure_type: StructureType) -> Option<u32> {
        let id = match structure_type {
            StructureType::FieldStation => "field_station",
            StructureType::CommRelay => "comm_relay",
        };
        self.buildings
            .iter()
            .find(|building| building.id == id)
            .map(|building| building.material_cost)
    }

    pub fn building_material_item(&self, structure_type: StructureType) -> Option<ItemType> {
        let id = match structure_type {
            StructureType::FieldStation => "field_station",
            StructureType::CommRelay => "comm_relay",
        };
        let building = self.buildings.iter().find(|building| building.id == id)?;
        building
            .material_item
            .as_deref()
            .map(|item_id| self.registry_item_type(item_id))
            .unwrap_or(Some(ItemType::BuildingMaterial))
    }

    pub fn building_material_item_id(&self, structure_type: StructureType) -> Option<&str> {
        let id = match structure_type {
            StructureType::FieldStation => "field_station",
            StructureType::CommRelay => "comm_relay",
        };
        let building = self.buildings.iter().find(|building| building.id == id)?;
        Some(
            building
                .material_item
                .as_deref()
                .unwrap_or("building_material"),
        )
    }

    pub fn repair_material_item(&self, structure_type: StructureType) -> Option<ItemType> {
        let id = match structure_type {
            StructureType::FieldStation => "field_station",
            StructureType::CommRelay => "comm_relay",
        };
        let building = self.buildings.iter().find(|building| building.id == id)?;
        building
            .repair_material_item
            .as_deref()
            .map(|item_id| self.registry_item_type(item_id))
            .unwrap_or(Some(ItemType::BuildingMaterial))
    }

    pub fn repair_material_item_id(&self, structure_type: StructureType) -> Option<&str> {
        let id = match structure_type {
            StructureType::FieldStation => "field_station",
            StructureType::CommRelay => "comm_relay",
        };
        let building = self.buildings.iter().find(|building| building.id == id)?;
        Some(
            building
                .repair_material_item
                .as_deref()
                .unwrap_or("building_material"),
        )
    }

    pub fn field_station_processing_slots(&self) -> u32 {
        self.buildings
            .iter()
            .find(|building| building.id == "field_station")
            .and_then(|building| building.processing_slots)
            .unwrap_or(1)
    }

    pub fn building_duration_ticks(&self, structure_type: StructureType) -> Option<u32> {
        let id = match structure_type {
            StructureType::FieldStation => "field_station",
            StructureType::CommRelay => "comm_relay",
        };
        self.buildings
            .iter()
            .find(|building| building.id == id)
            .and_then(|building| building.duration_ticks)
    }

    pub fn building_duration_override_ticks(&self, structure_type: StructureType) -> Option<u32> {
        let id = match structure_type {
            StructureType::FieldStation => "field_station",
            StructureType::CommRelay => "comm_relay",
        };
        self.buildings
            .iter()
            .find(|building| building.id == id && building.override_episode_duration)
            .and_then(|building| building.duration_ticks)
    }

    /// A development candidate may override the episode's existing build times.
    pub fn apply_building_durations(&self, config: &mut EpisodeConfig) {
        if let Some(duration) = self.building_duration_override_ticks(StructureType::FieldStation) {
            config.params.build_duration_field_station = duration;
        }
        if let Some(duration) = self.building_duration_override_ticks(StructureType::CommRelay) {
            config.params.build_duration_comm_relay = duration;
        }
    }

    pub fn validate_runtime(&self) -> Result<(), String> {
        for structure_type in [StructureType::FieldStation, StructureType::CommRelay] {
            if self.building_material_cost(structure_type).is_none() {
                return Err(format!(
                    "content registry is missing {:?} building",
                    structure_type
                ));
            }
        }
        if self.processing_recipe(&ItemType::GeothermalOre).is_none()
            || self
                .processing_recipe_by_id(&ItemType::GeothermalOre, "geothermal_ore_to_fuel_rod")
                .is_none()
        {
            return Err("content registry is missing geothermal_ore processing recipe".to_string());
        }
        if self.processing_recipe(&ItemType::CryoCrystal).is_none() {
            return Err("content registry is missing cryo_crystal processing recipe".to_string());
        }
        if self
            .processing_recipe_by_id(&ItemType::CryoCrystal, "cryo_crystal_to_filter_compound")
            .is_none()
        {
            return Err("content registry is missing cryo_crystal filter recipe".to_string());
        }
        Ok(())
    }

    /// Default conversions backed by the registry. Xenoflora keeps its legacy conversion.
    pub fn processing_recipe(&self, input: &ItemType) -> Option<(ItemType, f32)> {
        let id = match input {
            ItemType::GeothermalOre => "geothermal_ore_to_heat_cell",
            ItemType::CryoCrystal => "cryo_crystal_to_fuel_rod",
            _ => return None,
        };
        self.processing_recipe_by_id(input, id)
    }

    pub fn processing_recipe_by_id(&self, input: &ItemType, id: &str) -> Option<(ItemType, f32)> {
        let input_id = self.registry_item_id(input)?;
        self.recipes
            .iter()
            .find(|recipe| recipe.input == input_id && recipe.id == id)
            .and_then(|recipe| {
                Some((
                    self.registry_item_type(&recipe.output)?,
                    recipe.yield_factor,
                ))
            })
    }

    /// The complete recipe, including any extra ingredients.
    pub fn processing_recipe_definition_by_id(
        &self,
        input: &ItemType,
        id: &str,
    ) -> Option<(&RecipeDefinition, ItemType)> {
        let input_id = self.registry_item_id(input)?;
        self.recipes
            .iter()
            .find(|recipe| recipe.input == input_id && recipe.id == id)
            .and_then(|recipe| Some((recipe, self.registry_item_type(&recipe.output)?)))
    }

    /// Extra ingredients as simulator item types, paired with their per-primary-unit amounts.
    pub fn processing_recipe_additional_inputs(
        &self,
        input: &ItemType,
        id: &str,
    ) -> Option<Vec<(ItemType, u32)>> {
        let (recipe, _) = self.processing_recipe_definition_by_id(input, id)?;
        recipe
            .additional_inputs
            .iter()
            .map(|ingredient| {
                Some((
                    self.registry_item_type(&ingredient.item)?,
                    ingredient.quantity_per_input,
                ))
            })
            .collect()
    }

    /// Every declared recipe for a raw item, in registry order.
    pub fn processing_recipes(
        &self,
        input: ItemType,
    ) -> impl Iterator<Item = (&RecipeDefinition, ItemType)> {
        let input_id = self.registry_item_id(&input).map(str::to_string);
        self.recipes.iter().filter_map(move |recipe| {
            if Some(recipe.input.as_str()) != input_id.as_deref() {
                return None;
            }
            Some((recipe, self.registry_item_type(&recipe.output)?))
        })
    }

    /// Whether choosing this recipe uses one of the built-in raw goods whose
    /// alternate conversions are controlled by the legacy recipe option.
    pub fn recipe_uses_builtin_raw_input(&self, id: &str) -> bool {
        self.recipes.iter().any(|recipe| {
            recipe.id == id && matches!(recipe.input.as_str(), "geothermal_ore" | "cryo_crystal")
        })
    }

    pub fn item_is_raw(&self, item: &ItemType) -> bool {
        self.registry_item_id(item)
            .and_then(|id| self.items.iter().find(|definition| definition.id == id))
            .is_some_and(|definition| definition.kind == "raw")
    }

    pub fn item_is_processed(&self, item: &ItemType) -> bool {
        self.registry_item_id(item)
            .and_then(|id| self.items.iter().find(|definition| definition.id == id))
            .is_some_and(|definition| definition.kind == "processed")
    }

    pub fn outpost_buffer_for_item(&self, item: &ItemType) -> Option<OutpostBuffer> {
        match item {
            ItemType::HeatCell => Some(OutpostBuffer::Thermal),
            ItemType::FuelRod => Some(OutpostBuffer::Power),
            ItemType::FilterCompound => Some(OutpostBuffer::Biofilter),
            ItemType::Custom(id) => self
                .items
                .iter()
                .find(|definition| definition.id == *id)
                .and_then(|definition| definition.outpost_buffer.as_deref())
                .and_then(|buffer| match buffer {
                    "thermal" => Some(OutpostBuffer::Thermal),
                    "power" => Some(OutpostBuffer::Power),
                    "biofilter" => Some(OutpostBuffer::Biofilter),
                    _ => None,
                }),
            _ => None,
        }
    }

    pub fn outpost_buffer_amount_for_item(&self, item: &ItemType) -> Option<f32> {
        match item {
            ItemType::HeatCell | ItemType::FuelRod | ItemType::FilterCompound => Some(1.0),
            ItemType::Custom(id) => self
                .items
                .iter()
                .find(|definition| definition.id == *id)
                .and_then(|definition| definition.outpost_buffer_amount),
            _ => None,
        }
    }

    pub fn item_name(&self, item: &ItemType) -> String {
        match item {
            ItemType::GeothermalOre => "GeothermalOre".to_string(),
            ItemType::CryoCrystal => "CryoCrystal".to_string(),
            ItemType::XenofloraSample => "XenofloraSample".to_string(),
            ItemType::HeatCell => "HeatCell".to_string(),
            ItemType::FuelRod => "FuelRod".to_string(),
            ItemType::FilterCompound => "FilterCompound".to_string(),
            ItemType::BuildingMaterial => "BuildingMaterial".to_string(),
            ItemType::Custom(id) => self
                .items
                .iter()
                .find(|definition| definition.id == *id)
                .and_then(|definition| definition.display_name.clone())
                .unwrap_or_else(|| id.clone()),
        }
    }

    pub fn resource_type_for_id(&self, id: &str) -> Option<ResourceType> {
        let definition = self.items.iter().find(|definition| definition.id == id)?;
        if definition.kind != "raw" {
            return None;
        }
        Some(match id {
            "geothermal_ore" => ResourceType::GeothermalOre,
            "cryo_crystal" => ResourceType::CryoCrystal,
            "xenoflora_sample" => ResourceType::XenofloraSample,
            _ => ResourceType::Custom(id.to_string()),
        })
    }

    pub fn resource_id<'a>(&self, resource: &'a ResourceType) -> Option<&'a str> {
        match resource {
            ResourceType::GeothermalOre => Some("geothermal_ore"),
            ResourceType::CryoCrystal => Some("cryo_crystal"),
            ResourceType::XenofloraSample => Some("xenoflora_sample"),
            ResourceType::Custom(id) => self
                .items
                .iter()
                .any(|item| item.id == *id && item.kind == "raw")
                .then_some(id),
        }
    }

    fn registry_item_id<'a>(&self, item: &'a ItemType) -> Option<&'a str> {
        match item {
            ItemType::GeothermalOre => Some("geothermal_ore"),
            ItemType::CryoCrystal => Some("cryo_crystal"),
            ItemType::XenofloraSample => Some("xenoflora_sample"),
            ItemType::HeatCell => Some("heat_cell"),
            ItemType::FuelRod => Some("fuel_rod"),
            ItemType::FilterCompound => Some("filter_compound"),
            ItemType::BuildingMaterial => None,
            ItemType::Custom(id) => self
                .items
                .iter()
                .any(|definition| definition.id == *id)
                .then_some(id),
        }
    }

    fn registry_item_type(&self, id: &str) -> Option<ItemType> {
        let item = self.items.iter().find(|item| item.id == id)?;
        Some(match id {
            "geothermal_ore" => ItemType::GeothermalOre,
            "cryo_crystal" => ItemType::CryoCrystal,
            "xenoflora_sample" => ItemType::XenofloraSample,
            "heat_cell" => ItemType::HeatCell,
            "fuel_rod" => ItemType::FuelRod,
            "filter_compound" => ItemType::FilterCompound,
            _ => ItemType::Custom(item.id.clone()),
        })
    }

    /// Resolve a stable item ID from episode data to its runtime inventory
    /// type. Used by authored controls that optionally charge one item.
    pub fn item_type_for_id(&self, id: &str) -> Option<ItemType> {
        self.registry_item_type(id)
    }

    pub fn validate_episode(&self, config: &EpisodeConfig) -> Result<(), String> {
        if let Some(tree) = &config.tech_tree {
            for node in &tree.nodes {
                let crate::tech_tree::TechTrigger::StationDeposit { item } = &node.trigger else {
                    continue;
                };
                if matches!(item.as_str(), "heat_cell" | "fuel_rod" | "filter_compound") {
                    continue;
                }
                let custom_item = ItemType::Custom(item.clone());
                if !self.item_is_processed(&custom_item) {
                    return Err(format!(
                        "tech_tree node {} station deposit item {item:?} must be a registered processed good",
                        node.id
                    ));
                }
                let is_delivery_goal = matches!(
                    &config.game_mode,
                    GameMode::Scenario(scenario)
                        if scenario.success_criteria.iter().any(|criterion| {
                            let mut found = false;
                            criterion.visit_leaves(&mut |leaf| {
                                found |= matches!(
                                    leaf,
                                    ScenarioCriterion::DeliverItemQuantity { item: goal, .. }
                                        if goal == &custom_item
                                );
                            });
                            found
                        })
                );
                if !is_delivery_goal {
                    return Err(format!(
                        "tech_tree node {} custom station deposit item {item:?} must be named by a deliver_item_quantity goal",
                        node.id
                    ));
                }
            }
        }
        for (index, resource) in config.resources.iter().enumerate() {
            if self.resource_type_for_id(&resource.resource_type).is_none() {
                return Err(format!(
                    "resources[{index}] resource_type {:?} is not a registered raw item",
                    resource.resource_type
                ));
            }
        }
        let plague = self
            .events
            .iter()
            .find(|event| event.kind == "plague")
            .ok_or("content registry is missing the plague event")?;
        let zones: BTreeSet<u32> = config.map.zones.iter().map(|zone| zone.zone_id).collect();
        for (index, schedule) in config.disasters.iter().enumerate() {
            let conditions = match &schedule.trigger {
                DisasterTrigger::AllOf { conditions } => conditions.as_slice(),
                trigger => std::slice::from_ref(trigger),
            };
            for condition in conditions {
                if let DisasterTrigger::WhenResourceBelow {
                    zone,
                    resource_type,
                    below_fraction,
                } = condition
                {
                    if !below_fraction.is_finite()
                        || *below_fraction <= 0.0
                        || *below_fraction >= 1.0
                    {
                        return Err(format!(
                            "disasters[{index}] when_resource_below below_fraction must be finite and in (0, 1)"
                        ));
                    }
                    let matching: Vec<_> = config
                        .resources
                        .iter()
                        .filter(|resource| {
                            resource.zone_id == *zone && resource.resource_type == *resource_type
                        })
                        .collect();
                    if matching.is_empty()
                        || matching.iter().any(|resource| {
                            !resource.quantity_max.is_finite() || resource.quantity_max <= 0.0
                        })
                    {
                        return Err(format!(
                            "disasters[{index}] when_resource_below needs a positive configured {:?} resource in zone {}",
                            resource_type, zone
                        ));
                    }
                }
            }
            if let DisasterEffect::Plague {
                resource_type,
                zones: affected,
                ..
            } = &schedule.effect
            {
                if !plague.resource_types.contains(resource_type) {
                    return Err(format!(
                        "disasters[{index}] plague resource_type {:?} is not registered",
                        resource_type
                    ));
                }
                if affected.is_empty() {
                    return Err(format!("disasters[{index}] plague zones is empty"));
                }
                for zone in affected {
                    if !zones.contains(zone) {
                        return Err(format!(
                            "disasters[{index}] plague references unknown zone {zone}"
                        ));
                    }
                }
            }
        }
        if let GameMode::Scenario(scenario) = &config.game_mode {
            for (index, criterion) in scenario.success_criteria.iter().enumerate() {
                if let ScenarioCriterion::RecoverFromPlague { resource_type, .. } = criterion {
                    if !self
                        .conditions
                        .iter()
                        .any(|condition| condition.kind == "recover_from_plague")
                    {
                        return Err(
                            "content registry is missing the recover_from_plague condition"
                                .to_string(),
                        );
                    }
                    if !plague.resource_types.contains(resource_type) {
                        return Err(format!(
                            "scenario.success_criteria[{index}] recovery resource_type {:?} is not registered",
                            resource_type
                        ));
                    }
                }
            }
        }
        Ok(())
    }

    pub fn summary(&self) -> serde_json::Value {
        serde_json::json!({
            "schema_version": self.schema_version,
            "compiled_mechanics": DECLARATIONS.iter().map(|declaration| declaration.id).collect::<Vec<_>>(),
            "events": self.events.iter().map(|event| &event.id).collect::<Vec<_>>(),
            "conditions": self.conditions.iter().map(|condition| &condition.id).collect::<Vec<_>>(),
            "items": self.items.iter().map(|item| &item.id).collect::<Vec<_>>(),
            "recipes": self.recipes.iter().map(|recipe| &recipe.id).collect::<Vec<_>>(),
            "buildings": self.buildings.iter().map(|building| &building.id).collect::<Vec<_>>(),
            "scoring": self.scoring,
        })
    }

    /// Registry meaning that snapshots depend on. The built-in registry keeps
    /// its historical snapshot bytes; any changed registry is included so a
    /// restore cannot silently use different gameplay rules.
    pub fn custom_content_fingerprint(&self) -> Option<u64> {
        static BUILTIN_REGISTRY: OnceLock<Vec<u8>> = OnceLock::new();
        let builtin = BUILTIN_REGISTRY.get_or_init(|| {
            let registry = ContentRegistry::parse(include_str!("../content/registry_v1.toml"))
                .expect("built-in content registry parses");
            serde_json::to_vec(&registry).expect("built-in content registry serializes")
        });
        let encoded = serde_json::to_vec(self).expect("validated content registry serializes");
        (encoded != *builtin).then(|| crate::ecs::resources::fnv1a_64(&encoded))
    }
}

fn valid_content_id(id: &str) -> bool {
    let mut bytes = id.bytes();
    bytes.next().is_some_and(|first| first.is_ascii_lowercase())
        && bytes.all(|byte| byte.is_ascii_lowercase() || byte.is_ascii_digit() || byte == b'_')
}

// A local game can alternate missions in one process. Its two schedules
// execute on the calling thread. Scope the choice to those calls so even
// interleaved games cannot change the CLI's process-wide registry.
thread_local! {
    static LOCAL_REGISTRY: std::cell::Cell<Option<&'static ContentRegistry>> = const { std::cell::Cell::new(None) };
}

pub(crate) fn with_registry<T>(registry: &'static ContentRegistry, run: impl FnOnce() -> T) -> T {
    struct Restore(Option<&'static ContentRegistry>);
    impl Drop for Restore {
        fn drop(&mut self) {
            LOCAL_REGISTRY.set(self.0);
        }
    }
    let _restore = Restore(LOCAL_REGISTRY.replace(Some(registry)));
    run()
}

pub(crate) fn bundled_registry(source: Option<&str>) -> Result<&'static ContentRegistry, String> {
    const STOCK: &str = include_str!("../content/registry_v1.toml");
    const MATERIALS: &str = include_str!("../content/registry_custom_materials.toml");
    static STANDARD: OnceLock<Result<ContentRegistry, String>> = OnceLock::new();
    static CUSTOM: OnceLock<Result<ContentRegistry, String>> = OnceLock::new();
    let (cache, text) = match source {
        None | Some(STOCK) => (&STANDARD, STOCK),
        Some(MATERIALS) => (&CUSTOM, MATERIALS),
        Some(_) => return Err("local play supports only the bundled registries".into()),
    };
    cache
        .get_or_init(|| {
            let registry = ContentRegistry::parse(text)?;
            registry.validate_runtime()?;
            Ok(registry)
        })
        .as_ref()
        .map_err(Clone::clone)
}

pub fn builtin() -> Result<&'static ContentRegistry, String> {
    if let Some(registry) = LOCAL_REGISTRY.get().or_else(|| ACTIVE_REGISTRY.get()) {
        return Ok(registry);
    }
    bundled_registry(None)
}

pub fn item_is_raw(item: &ItemType) -> bool {
    builtin()
        .expect("built-in content registry validated at episode loading")
        .item_is_raw(item)
}

pub fn item_is_processed(item: &ItemType) -> bool {
    builtin()
        .expect("built-in content registry validated at episode loading")
        .item_is_processed(item)
}

pub fn outpost_buffer_for_item(item: &ItemType) -> Option<OutpostBuffer> {
    builtin()
        .expect("built-in content registry validated at episode loading")
        .outpost_buffer_for_item(item)
}

pub fn outpost_buffer_amount_for_item(item: &ItemType) -> Option<f32> {
    builtin()
        .expect("built-in content registry validated at episode loading")
        .outpost_buffer_amount_for_item(item)
}

pub fn active_custom_content_fingerprint() -> Option<u64> {
    builtin()
        .expect("built-in content registry validated at episode loading")
        .custom_content_fingerprint()
}

/// Select a validated registry before loading an episode in this process.
pub fn install_for_episode(registry: ContentRegistry) -> Result<(), String> {
    registry.validate_runtime()?;
    ACTIVE_REGISTRY
        .set(registry)
        .map_err(|_| "content registry was already installed".to_string())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::Path;

    #[test]
    fn creator_registry_adds_a_raw_good_and_processes_it_into_a_new_product() {
        let registry =
            ContentRegistry::parse(include_str!("../content/registry_custom_materials.toml"))
                .unwrap();
        registry.validate_runtime().unwrap();
        let raw = registry.resource_type_for_id("obsidian").unwrap();
        assert_eq!(raw, ResourceType::Custom("obsidian".to_string()));
        let raw_item = ItemType::from_resource_type(&raw);
        let product = ItemType::Custom("ceramic".to_string());
        assert!(registry.item_is_raw(&raw_item));
        assert!(registry.item_is_processed(&product));
        assert_eq!(registry.item_name(&product), "Ceramic");
        assert_eq!(
            registry.outpost_buffer_for_item(&product),
            Some(OutpostBuffer::Thermal)
        );
        assert_eq!(
            registry.outpost_buffer_amount_for_item(&product),
            Some(10.0)
        );
        assert_eq!(
            registry.building_material_item(StructureType::FieldStation),
            Some(ItemType::BuildingMaterial)
        );
        assert_eq!(
            registry.building_material_item(StructureType::CommRelay),
            Some(product.clone())
        );
        assert_eq!(
            registry.building_material_item_id(StructureType::CommRelay),
            Some("ceramic")
        );
        assert_eq!(
            registry.repair_material_item(StructureType::CommRelay),
            Some(ItemType::Custom("glass".to_string()))
        );
        assert_eq!(
            registry.repair_material_item_id(StructureType::CommRelay),
            Some("glass")
        );
        assert_eq!(
            registry.processing_recipes(raw_item).collect::<Vec<_>>()[0].1,
            product
        );
        let config_path = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/custom_material_economy_dev.toml");
        let raw: crate::config::RawEpisodeConfig =
            toml::from_str(&std::fs::read_to_string(config_path).unwrap()).unwrap();
        let config = raw.resolve().unwrap();
        registry.validate_episode(&config).unwrap();
        assert!(registry.custom_content_fingerprint().is_some());

        let builtin = ContentRegistry::parse(include_str!("../content/registry_v1.toml")).unwrap();
        assert_eq!(builtin.custom_content_fingerprint(), None);
    }

    #[test]
    fn built_in_items_with_custom_repair_rules_affect_snapshot_fingerprint() {
        let mut registry =
            ContentRegistry::parse(include_str!("../content/registry_v1.toml")).unwrap();
        let relay = registry
            .buildings
            .iter_mut()
            .find(|building| building.id == "comm_relay")
            .unwrap();
        relay.repair_material_item = Some("fuel_rod".to_string());
        registry.validate_runtime().unwrap();

        assert!(registry.custom_content_fingerprint().is_some());
    }

    #[test]
    fn building_materials_must_be_registered_processed_goods() {
        let source = include_str!("../content/registry_custom_materials.toml");
        for (field, current, replacement, expected) in [
            ("material_item", "ceramic", "unknown", "not registered"),
            (
                "material_item",
                "ceramic",
                "obsidian",
                "must be a processed item",
            ),
            ("repair_material_item", "glass", "unknown", "not registered"),
            (
                "repair_material_item",
                "glass",
                "obsidian",
                "must be a processed item",
            ),
        ] {
            let candidate = source.replace(
                &format!("{field} = \"{current}\""),
                &format!("{field} = \"{replacement}\""),
            );
            assert_ne!(candidate, source);
            let error = ContentRegistry::parse(&candidate).unwrap_err();
            assert!(error.contains(expected), "expected {expected:?}: {error}");
        }
    }

    #[test]
    fn custom_outpost_buffer_requires_a_processed_item_and_known_buffer() {
        let source = include_str!("../content/registry_custom_materials.toml");
        for (buffer, expected) in [
            ("thermal", OutpostBuffer::Thermal),
            ("power", OutpostBuffer::Power),
            ("biofilter", OutpostBuffer::Biofilter),
        ] {
            let candidate = source.replace(
                "outpost_buffer = \"thermal\"",
                &format!("outpost_buffer = \"{buffer}\""),
            );
            let registry = ContentRegistry::parse(&candidate).unwrap();
            assert_eq!(
                registry.outpost_buffer_for_item(&ItemType::Custom("ceramic".to_string())),
                Some(expected)
            );
            assert_eq!(
                registry.outpost_buffer_amount_for_item(&ItemType::Custom("ceramic".to_string())),
                Some(10.0)
            );
        }

        let unknown = source.replace(
            "outpost_buffer = \"thermal\"",
            "outpost_buffer = \"oxygen\"",
        );
        assert!(
            ContentRegistry::parse(&unknown)
                .unwrap_err()
                .contains("outpost_buffer")
        );

        let raw = source.replace(
            "id = \"obsidian\"\nkind = \"raw\"\ndisplay_name = \"Obsidian\"",
            "id = \"obsidian\"\nkind = \"raw\"\ndisplay_name = \"Obsidian\"\noutpost_buffer = \"thermal\"",
        );
        assert!(
            ContentRegistry::parse(&raw)
                .unwrap_err()
                .contains("outpost_buffer")
        );

        for invalid_amount in ["0.0", "-1.0", "nan"] {
            let invalid = source.replace(
                "outpost_buffer_amount = 10.0",
                &format!("outpost_buffer_amount = {invalid_amount}"),
            );
            assert!(
                ContentRegistry::parse(&invalid)
                    .unwrap_err()
                    .contains("outpost_buffer_amount")
            );
        }
    }

    #[test]
    fn custom_goods_reject_unregistered_resources_and_invalid_ids() {
        let source = include_str!("../content/registry_custom_materials.toml");
        let registry = ContentRegistry::parse(source).unwrap();
        let config_path = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/custom_material_economy_dev.toml");
        let raw: crate::config::RawEpisodeConfig =
            toml::from_str(&std::fs::read_to_string(config_path).unwrap()).unwrap();
        let mut config = raw.resolve().unwrap();
        config.resources[0].resource_type = "unobtainium".to_string();
        assert!(
            registry
                .validate_episode(&config)
                .unwrap_err()
                .contains("not a registered raw item")
        );

        for bad_id in ["Obsidian", "obsidian-ore", "obsidian ore"] {
            let changed = source.replace("id = \"obsidian\"", &format!("id = \"{bad_id}\""));
            assert!(
                ContentRegistry::parse(&changed)
                    .unwrap_err()
                    .contains("lowercase ID")
            );
        }
    }

    #[test]
    fn optional_scoring_keeps_old_candidate_rule() {
        let source = include_str!("../content/registry_v1.toml");
        let old = source.replace("[scoring]\nextraction_partial_threshold = 0.0", "");
        let registry = ContentRegistry::parse(&old).unwrap();
        assert_eq!(registry.extraction_partial_threshold(), 0.0);
    }

    #[test]
    fn power_buffer_deposits_require_positive_power_health() {
        assert!(!outpost_buffer_can_accept(OutpostBuffer::Power, 0.0));
        assert!(!outpost_buffer_can_accept(OutpostBuffer::Power, -1.0));
        assert!(outpost_buffer_can_accept(OutpostBuffer::Power, 0.001));
        assert!(outpost_buffer_can_accept(OutpostBuffer::Thermal, 0.0));
        assert!(outpost_buffer_can_accept(OutpostBuffer::Biofilter, 0.0));
    }

    #[test]
    fn resource_trigger_requires_a_real_stock_and_valid_fraction() {
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/level0_1x.toml");
        let mut config = crate::config::loader::load_episode_config(&path).unwrap();
        config.disasters.push(crate::config::DisasterSchedule {
            id: 70,
            trigger: DisasterTrigger::AllOf {
                conditions: vec![
                    DisasterTrigger::AtTick { tick: 12 },
                    DisasterTrigger::WhenResourceBelow {
                        zone: 1,
                        resource_type: "geothermal_ore".into(),
                        below_fraction: 0.5,
                    },
                ],
            },
            effect: DisasterEffect::ResourceBoom {
                zones: vec![1],
                resource_type: "cryo_crystal".into(),
                quantity: 25.0,
                quality: 0.8,
            },
            enabled: true,
        });
        let registry = builtin().unwrap();
        registry.validate_episode(&config).unwrap();
        let DisasterTrigger::AllOf { conditions } = &mut config.disasters[0].trigger else {
            unreachable!();
        };
        let DisasterTrigger::WhenResourceBelow { below_fraction, .. } = &mut conditions[1] else {
            unreachable!();
        };
        *below_fraction = f32::NAN;
        assert!(
            registry
                .validate_episode(&config)
                .unwrap_err()
                .contains("below_fraction")
        );
        let DisasterTrigger::AllOf { conditions } = &mut config.disasters[0].trigger else {
            unreachable!();
        };
        if let DisasterTrigger::WhenResourceBelow {
            zone,
            below_fraction,
            ..
        } = &mut conditions[1]
        {
            *below_fraction = 0.5;
            *zone = 999;
        }
        assert!(
            registry
                .validate_episode(&config)
                .unwrap_err()
                .contains("positive configured")
        );
    }

    #[test]
    fn built_in_registry_accepts_the_b1a_episode() {
        let registry = builtin().unwrap();
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/deplete_1x.toml");
        let config = crate::config::loader::load_episode_config(&path).unwrap();
        registry.validate_episode(&config).unwrap();
        assert_eq!(registry.summary()["schema_version"], SCHEMA_VERSION);
        assert_eq!(
            registry.summary()["items"],
            serde_json::json!([
                "geothermal_ore",
                "heat_cell",
                "fuel_rod",
                "cryo_crystal",
                "xenoflora_sample",
                "filter_compound"
            ])
        );
        assert_eq!(
            registry.summary()["recipes"],
            serde_json::json!([
                "geothermal_ore_to_heat_cell",
                "geothermal_ore_to_fuel_rod",
                "cryo_crystal_to_fuel_rod",
                "cryo_crystal_to_filter_compound",
                "cryo_xenoflora_to_filter_compound",
            ])
        );
        assert_eq!(
            registry.building_material_cost(StructureType::FieldStation),
            Some(3)
        );
        assert_eq!(
            registry.building_material_cost(StructureType::CommRelay),
            Some(1)
        );
        assert_eq!(
            registry.building_duration_ticks(StructureType::FieldStation),
            Some(60)
        );
        assert_eq!(
            registry.building_duration_ticks(StructureType::CommRelay),
            Some(30)
        );
        let recipe = registry
            .processing_recipe(&ItemType::GeothermalOre)
            .unwrap();
        assert_eq!(recipe, (ItemType::HeatCell, 0.8));
        assert_eq!(
            recipe.1.to_bits(),
            ItemType::GeothermalOre.processing_yield_factor().to_bits()
        );
        let cryo_recipe = registry.processing_recipe(&ItemType::CryoCrystal).unwrap();
        assert_eq!(cryo_recipe, (ItemType::FuelRod, 0.6));
        assert_eq!(
            cryo_recipe.1.to_bits(),
            ItemType::CryoCrystal.processing_yield_factor().to_bits()
        );
        assert_eq!(
            registry
                .processing_recipe_by_id(&ItemType::CryoCrystal, "cryo_crystal_to_filter_compound"),
            Some((ItemType::FilterCompound, 0.35))
        );
        assert_eq!(
            registry
                .processing_recipe_by_id(&ItemType::GeothermalOre, "geothermal_ore_to_fuel_rod"),
            Some((ItemType::FuelRod, 0.4))
        );
        assert_eq!(
            registry.processing_recipe_by_id(&ItemType::GeothermalOre, "unknown"),
            None
        );
        let (blend, output) = registry
            .processing_recipe_definition_by_id(
                &ItemType::CryoCrystal,
                "cryo_xenoflora_to_filter_compound",
            )
            .unwrap();
        assert_eq!(output, ItemType::FilterCompound);
        assert_eq!(blend.additional_inputs.len(), 1);
        assert_eq!(blend.additional_inputs[0].item, "xenoflora_sample");
        assert_eq!(blend.additional_inputs[0].quantity_per_input, 1);
    }

    #[test]
    fn recipe_registry_is_additive_and_changes_the_data_only_yield() {
        let source = include_str!("../content/registry_v1.toml");
        let mut old: toml::Value = toml::from_str(source).unwrap();
        old.as_table_mut().unwrap().remove("items");
        old.as_table_mut().unwrap().remove("recipes");
        let old_registry = ContentRegistry::parse(&toml::to_string(&old).unwrap()).unwrap();
        assert!(old_registry.items.is_empty() && old_registry.recipes.is_empty());

        let altered = source.replace("yield_factor = 0.8", "yield_factor = 0.6");
        assert_ne!(altered, source);
        let registry = ContentRegistry::parse(&altered).unwrap();
        assert_eq!(
            registry.processing_recipe(&ItemType::GeothermalOre),
            Some((ItemType::HeatCell, 0.6))
        );
    }

    #[test]
    fn recipe_registry_accepts_new_combinations_of_existing_goods() {
        let source = include_str!("../content/registry_v1.toml");
        let candidate = format!(
            "{source}\n[[recipes]]\nid = \"cryo_crystal_to_heat_cell\"\ninput = \"cryo_crystal\"\noutput = \"heat_cell\"\nyield_factor = 0.45\n"
        );
        let registry = ContentRegistry::parse(&candidate).unwrap();
        registry.validate_runtime().unwrap();
        let recipes: Vec<_> = registry
            .processing_recipes(ItemType::CryoCrystal)
            .map(|(recipe, output)| (recipe.id.as_str(), output, recipe.yield_factor))
            .collect();
        assert!(recipes.contains(&("cryo_crystal_to_heat_cell", ItemType::HeatCell, 0.45)));
        assert_eq!(
            registry.processing_recipe(&ItemType::CryoCrystal),
            Some((ItemType::FuelRod, 0.6))
        );
    }

    #[test]
    fn cryo_recipe_validates_its_handler_and_is_required_at_runtime() {
        let source = include_str!("../content/registry_v1.toml");
        let changed = source.replace(
            "id = \"cryo_crystal_to_fuel_rod\"\ninput = \"cryo_crystal\"\noutput = \"fuel_rod\"\nyield_factor = 0.6",
            "id = \"cryo_crystal_to_fuel_rod\"\ninput = \"cryo_crystal\"\noutput = \"fuel_rod\"\nyield_factor = 0.2",
        );
        assert_ne!(changed, source);
        let registry = ContentRegistry::parse(&changed).unwrap();
        assert_eq!(
            registry.processing_recipe(&ItemType::CryoCrystal),
            Some((ItemType::FuelRod, 0.2))
        );
        registry.validate_runtime().unwrap();

        for (candidate, expected) in [
            (
                source.replace("input = \"cryo_crystal\"", "input = \"heat_cell\""),
                "raw item into a registered processed item",
            ),
            (
                source.replace("yield_factor = 0.6", "yield_factor = 0.0"),
                "yield_factor",
            ),
            (
                source.replace(
                    "output = \"fuel_rod\"\nyield_factor = 0.6",
                    "output = \"missing\"\nyield_factor = 0.6",
                ),
                "unregistered input or output",
            ),
        ] {
            let error = ContentRegistry::parse(&candidate).unwrap_err();
            assert!(error.contains(expected), "expected {expected:?}: {error}");
        }

        let missing = source.replace(
            "\n[[recipes]]\nid = \"cryo_crystal_to_fuel_rod\"\ninput = \"cryo_crystal\"\noutput = \"fuel_rod\"\nyield_factor = 0.6\n",
            "\n",
        );
        assert_ne!(missing, source);
        let registry = ContentRegistry::parse(&missing).unwrap();
        assert!(
            registry
                .validate_runtime()
                .unwrap_err()
                .contains("cryo_crystal")
        );
    }

    #[test]
    fn cryo_filter_choice_accepts_another_declared_processed_good() {
        let source = include_str!("../content/registry_v1.toml");
        let missing = source.replace(
            "\n[[recipes]]\nid = \"cryo_crystal_to_filter_compound\"\ninput = \"cryo_crystal\"\noutput = \"filter_compound\"\nyield_factor = 0.35\n",
            "\n",
        );
        assert_ne!(missing, source);
        let registry = ContentRegistry::parse(&missing).unwrap();
        assert!(
            registry
                .validate_runtime()
                .unwrap_err()
                .contains("filter recipe")
        );

        let alternate = source.replace(
            "output = \"filter_compound\"\nyield_factor = 0.35",
            "output = \"heat_cell\"\nyield_factor = 0.35",
        );
        assert_ne!(alternate, source);
        let registry = ContentRegistry::parse(&alternate).unwrap();
        assert_eq!(
            registry
                .processing_recipe_by_id(&ItemType::CryoCrystal, "cryo_crystal_to_filter_compound"),
            Some((ItemType::HeatCell, 0.35))
        );

        let invalid_yield = source.replace("yield_factor = 0.35", "yield_factor = 0.0");
        assert!(
            ContentRegistry::parse(&invalid_yield)
                .unwrap_err()
                .contains("yield_factor")
        );
    }

    #[test]
    fn recipe_registry_rejects_bad_items_links_yields_and_duplicates() {
        let source = include_str!("../content/registry_v1.toml");
        for (candidate, expected) in [
            (
                source.replace("kind = \"raw\"", "kind = \"processed\""),
                "must keep kind",
            ),
            (
                source.replace("input = \"geothermal_ore\"", "input = \"missing\""),
                "unregistered input",
            ),
            (
                source.replace("output = \"heat_cell\"", "output = \"geothermal_ore\""),
                "raw item into a registered processed item",
            ),
            (
                source.replace("yield_factor = 0.8", "yield_factor = 0.0"),
                "yield_factor",
            ),
            (
                source.replace("yield_factor = 0.8", "yield_factor = nan"),
                "yield_factor",
            ),
            (
                format!("{source}\n[[items]]\nid = \"heat_cell\"\nkind = \"processed\"\n"),
                "duplicated",
            ),
            (
                format!(
                    "{source}\n[[recipes]]\nid = \"geothermal_ore_to_heat_cell\"\ninput = \"geothermal_ore\"\noutput = \"heat_cell\"\nyield_factor = 0.8\n"
                ),
                "duplicated",
            ),
        ] {
            let error = ContentRegistry::parse(&candidate).unwrap_err();
            assert!(error.contains(expected), "expected {expected:?}: {error}");
        }
    }

    #[test]
    fn building_cost_variant_and_invalid_declarations() {
        let source = include_str!("../content/registry_v1.toml");
        let variant = source.replace("material_cost = 3", "material_cost = 4");
        let registry = ContentRegistry::parse(&variant).unwrap();
        registry.validate_runtime().unwrap();
        assert_eq!(
            registry.building_material_cost(StructureType::FieldStation),
            Some(4)
        );
        assert_eq!(registry.field_station_processing_slots(), 1);
        let slots_variant = source.replace("processing_slots = 1", "processing_slots = 2");
        let registry = ContentRegistry::parse(&slots_variant).unwrap();
        assert_eq!(registry.field_station_processing_slots(), 2);
        let old_slots_candidate = source.replace("processing_slots = 1\n", "");
        let registry = ContentRegistry::parse(&old_slots_candidate).unwrap();
        assert_eq!(registry.field_station_processing_slots(), 1);
        let duration_variant = source.replace(
            "duration_ticks = 60",
            "duration_ticks = 7\noverride_episode_duration = true",
        );
        let registry = ContentRegistry::parse(&duration_variant).unwrap();
        let mut config = crate::config::loader::load_episode_config(
            &Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/test_viewer_fauna.toml"),
        )
        .unwrap();
        assert_eq!(config.params.build_duration_field_station, 10);
        registry.apply_building_durations(&mut config);
        assert_eq!(config.params.build_duration_field_station, 7);
        assert_eq!(config.params.build_duration_comm_relay, 5);

        let canonical_override = source.replace(
            "duration_ticks = 60",
            "duration_ticks = 60\noverride_episode_duration = true",
        );
        let registry = ContentRegistry::parse(&canonical_override).unwrap();
        let mut config = crate::config::loader::load_episode_config(
            &Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/test_viewer_fauna.toml"),
        )
        .unwrap();
        registry.apply_building_durations(&mut config);
        assert_eq!(config.params.build_duration_field_station, 60);
        assert_eq!(config.params.build_duration_comm_relay, 5);

        let registry = ContentRegistry::parse(source).unwrap();
        let mut config = crate::config::loader::load_episode_config(
            &Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/test_viewer_fauna.toml"),
        )
        .unwrap();
        registry.apply_building_durations(&mut config);
        assert_eq!(config.params.build_duration_field_station, 10);
        assert_eq!(config.params.build_duration_comm_relay, 5);

        let old_candidate = source
            .replace("duration_ticks = 60\n", "")
            .replace("duration_ticks = 30\n", "");
        let registry = ContentRegistry::parse(&old_candidate).unwrap();
        registry.validate_runtime().unwrap();
        assert_eq!(
            registry.building_duration_ticks(StructureType::FieldStation),
            None
        );
        let mut config = crate::config::loader::load_episode_config(
            &Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/test_viewer_fauna.toml"),
        )
        .unwrap();
        registry.apply_building_durations(&mut config);
        assert_eq!(config.params.build_duration_field_station, 10);
        assert_eq!(config.params.build_duration_comm_relay, 5);

        for (candidate, expected) in [
            (
                source.replace("processing_slots = 1", "processing_slots = 0"),
                "processing_slots must be in [1, 16]",
            ),
            (
                source.replace("processing_slots = 1", "processing_slots = 17"),
                "processing_slots must be in [1, 16]",
            ),
            (
                source.replace(
                    "duration_ticks = 30",
                    "processing_slots = 2\nduration_ticks = 30",
                ),
                "cannot declare processing_slots",
            ),
            (
                source.replace("material_cost = 3", "material_cost = 0"),
                "material_cost",
            ),
            (
                source.replace("duration_ticks = 60", "duration_ticks = 0"),
                "duration_ticks",
            ),
            (
                source.replace("duration_ticks = 60", "override_episode_duration = true"),
                "requires duration_ticks",
            ),
            (
                source.replace("id = \"field_station\"", "id = \"unknown\""),
                "no compiled construction handler",
            ),
            (
                format!("{source}\n[[buildings]]\nid = \"field_station\"\nmaterial_cost = 2\n"),
                "duplicated",
            ),
        ] {
            assert!(
                ContentRegistry::parse(&candidate)
                    .unwrap_err()
                    .contains(expected)
            );
        }
        let incomplete = source.replace(
            "\n[[buildings]]\nid = \"comm_relay\"\nmaterial_cost = 1\nduration_ticks = 30",
            "",
        );
        assert!(
            ContentRegistry::parse(&incomplete)
                .unwrap()
                .validate_runtime()
                .unwrap_err()
                .contains("CommRelay")
        );
    }

    #[test]
    fn registry_rejects_bad_version_link_and_resource() {
        let source = include_str!("../content/registry_v1.toml");
        assert!(
            ContentRegistry::parse(&source.replace("schema_version = 1", "schema_version = 2"))
                .unwrap_err()
                .contains("schema_version")
        );
        assert!(
            ContentRegistry::parse(&source.replace(
                "requires_event = \"plague\"",
                "requires_event = \"missing\""
            ))
            .unwrap_err()
            .contains("unknown event")
        );
        assert!(
            ContentRegistry::parse(&source.replace("\"cryo_crystal\"", "\"unknown\""))
                .unwrap_err()
                .contains("resource_type")
        );
        let duplicate = format!(
            "{source}\n[[events]]\nid = \"plague\"\nkind = \"plague\"\nmechanic = \"resource_plague\"\nresource_types = [\"cryo_crystal\"]\n"
        );
        assert!(
            ContentRegistry::parse(&duplicate)
                .unwrap_err()
                .contains("duplicated")
        );
        let extra = source.replace("schema_version = 1", "schema_version = 1\nextra = 1");
        assert!(
            ContentRegistry::parse(&extra)
                .unwrap_err()
                .contains("unknown field")
        );
        let mechanic = source.replace("mechanic = \"resource_plague\"", "mechanic = \"missing\"");
        assert!(
            ContentRegistry::parse(&mechanic)
                .unwrap_err()
                .contains("undeclared mechanic")
        );
    }

    #[test]
    fn data_only_resource_limit_changes_episode_validation() {
        let source = include_str!("../content/registry_v1.toml");
        let limited = source.replace(
            "[\"geothermal_ore\", \"cryo_crystal\", \"xenoflora_sample\"]",
            "[\"cryo_crystal\"]",
        );
        assert_ne!(limited, source);
        let registry = ContentRegistry::parse(&limited).unwrap();
        let b1a = Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/deplete_1x.toml");
        registry
            .validate_episode(&crate::config::loader::load_episode_config(&b1a).unwrap())
            .unwrap();
        let human =
            Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/demand/or_human_demand.toml");
        let config = crate::config::loader::load_episode_config(&human).unwrap();
        assert!(
            registry
                .validate_episode(&config)
                .unwrap_err()
                .contains("not registered")
        );
    }

    #[test]
    fn episode_consumer_rejects_unregistered_plague_resource_and_zone() {
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/deplete_1x.toml");
        let mut config = crate::config::loader::load_episode_config(&path).unwrap();
        if let DisasterEffect::Plague { resource_type, .. } = &mut config.disasters[0].effect {
            *resource_type = "unregistered".to_string();
        }
        assert!(
            builtin()
                .unwrap()
                .validate_episode(&config)
                .unwrap_err()
                .contains("not registered")
        );
        if let DisasterEffect::Plague {
            resource_type,
            zones,
            ..
        } = &mut config.disasters[0].effect
        {
            *resource_type = "cryo_crystal".to_string();
            *zones = vec![999];
        }
        assert!(
            builtin()
                .unwrap()
                .validate_episode(&config)
                .unwrap_err()
                .contains("unknown zone")
        );

        config.game_mode = GameMode::Scenario(crate::config::ScenarioConfig {
            success_criteria: vec![ScenarioCriterion::RecoverFromPlague {
                resource_type: "unregistered".to_string(),
                recovery_ticks: 10,
            }],
            end_on_success: false,
        });
        if let DisasterEffect::Plague { zones, .. } = &mut config.disasters[0].effect {
            *zones = vec![3];
        }
        assert!(
            builtin()
                .unwrap()
                .validate_episode(&config)
                .unwrap_err()
                .contains("recovery resource_type")
        );
    }

    #[test]
    fn episode_loader_uses_the_registry() {
        let source = include_str!("../../episodes/deplete_1x.toml");
        let changed = source.replacen(
            "[disasters.effect]\ntype = \"plague\"\nresource_type = \"cryo_crystal\"",
            "[disasters.effect]\ntype = \"plague\"\nresource_type = \"unregistered\"",
            1,
        );
        assert_ne!(changed, source);
        let file = tempfile::NamedTempFile::new().unwrap();
        std::fs::write(file.path(), changed).unwrap();
        let error = crate::config::loader::load_episode_config(file.path()).unwrap_err();
        assert!(error.contains("plague resource_type"), "{error}");
    }

    #[test]
    fn committed_episode_plague_data_uses_registered_resources_and_zones() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes");
        let custom_registry =
            ContentRegistry::parse(include_str!("../content/registry_custom_materials.toml"))
                .unwrap();
        let mut dirs = vec![root];
        let mut checked = 0;
        while let Some(dir) = dirs.pop() {
            for entry in std::fs::read_dir(dir).unwrap() {
                let path = entry.unwrap().path();
                if path.is_dir() {
                    dirs.push(path);
                } else if path.extension().is_some_and(|ext| ext == "toml") {
                    let text = std::fs::read_to_string(&path).unwrap();
                    if let Ok(raw) = toml::from_str::<crate::config::RawEpisodeConfig>(&text)
                        && let Ok(config) = raw.resolve()
                    {
                        let registry = if path.file_name().is_some_and(|name| {
                            name == "reconnect_expedition.toml"
                                || name == "custom_material_economy_dev.toml"
                                || name == "custom_material_delivery_dev.toml"
                                || name == "custom_material_extraction_dev.toml"
                                || name == "custom_material_research_dev.toml"
                                || name == "custom_material_relay_dev.toml"
                                || name == "custom_material_buffer_dev.toml"
                                || name == "custom_material_repair_dev.toml"
                                || name == "custom_raw_delivery_dev.toml"
                                || name == "lua_custom_material_delivery_dev.toml"
                        }) {
                            &custom_registry
                        } else {
                            builtin().unwrap()
                        };
                        registry
                            .validate_episode(&config)
                            .unwrap_or_else(|error| panic!("{}: {error}", path.display()));
                        checked += 1;
                    }
                }
            }
        }
        assert!(checked >= 100, "only {checked} configs checked");
    }
}
