//! Opt-in, versioned research graph driven by successful station deposits.

use std::collections::{BTreeMap, BTreeSet};

use bevy_ecs::prelude::Resource;
use serde::{Deserialize, Serialize};
use thaw_protocol::{ItemType, StructureType};

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct TechTreeConfig {
    pub schema_version: u32,
    pub nodes: Vec<TechNode>,
}

#[derive(Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct TechNode {
    pub id: String,
    #[serde(default)]
    pub prerequisites: Vec<String>,
    pub trigger: TechTrigger,
    #[serde(default)]
    pub choice_group: Option<String>,
    /// Kept for schema 1 graphs written before nodes could grant more than one
    /// benefit. New graphs can use `effects` to combine unlocks and modifiers.
    #[serde(default)]
    pub effect: Option<TechEffect>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub effects: Vec<TechEffect>,
    /// Keep these benefits out of scientist registration until this node is committed.
    #[serde(default, skip_serializing_if = "is_false")]
    pub hide_effect_until_commit: bool,
}

impl std::fmt::Debug for TechNode {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let mut debug = f.debug_struct("TechNode");
        debug
            .field("id", &self.id)
            .field("prerequisites", &self.prerequisites)
            .field("trigger", &self.trigger)
            .field("choice_group", &self.choice_group)
            .field("effect", &self.effect)
            .field("effects", &self.effects);
        if self.hide_effect_until_commit {
            debug.field("hide_effect_until_commit", &true);
        }
        debug.finish()
    }
}

fn is_false(value: &bool) -> bool {
    !value
}

impl TechNode {
    /// The legacy single effect followed by any additional effects. Keeping a
    /// stable order makes stacked modifiers deterministic and old configs
    /// retain their original meaning.
    fn effects(&self) -> impl Iterator<Item = &TechEffect> {
        self.effect.iter().chain(self.effects.iter())
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case", deny_unknown_fields)]
pub enum TechTrigger {
    Start,
    StationDeposit { item: String },
}

fn item_id(item: &ItemType) -> Option<&str> {
    match item {
        ItemType::HeatCell => Some("heat_cell"),
        ItemType::FuelRod => Some("fuel_rod"),
        ItemType::FilterCompound => Some("filter_compound"),
        ItemType::Custom(id) => Some(id),
        _ => None,
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case", deny_unknown_fields)]
pub enum TechEffect {
    DrainMultiplier {
        subsystem: TechSubsystem,
        multiplier: f32,
    },
    XenofloraRegrowthMultiplier {
        multiplier: f32,
    },
    ResourceRegrowthMultiplier {
        resource_type: String,
        multiplier: f32,
    },
    ResourceSpreadMultiplier {
        resource_type: String,
        multiplier: f32,
    },
    RecipeYieldMultiplier {
        recipe_id: String,
        multiplier: f32,
    },
    MovementSpeedMultiplier {
        multiplier: f32,
    },
    CommunicationRangeMultiplier {
        multiplier: f32,
    },
    GatherYieldMultiplier {
        resource_type: String,
        multiplier: f32,
    },
    UnlockRecipe {
        recipe_id: String,
    },
    UnlockStructure {
        structure: StructureType,
    },
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum TechSubsystem {
    Thermal,
    Power,
    Biofilter,
}

impl TechTreeConfig {
    pub fn has_hidden_effects(&self) -> bool {
        self.nodes.iter().any(|node| node.hide_effect_until_commit)
    }

    pub fn revealed_hidden_effects(
        &self,
        state: &TechState,
    ) -> Vec<thaw_protocol::ResearchEffectReveal> {
        self.nodes
            .iter()
            .filter(|node| node.hide_effect_until_commit && state.unlocked.contains(&node.id))
            .map(|node| thaw_protocol::ResearchEffectReveal {
                node_id: node.id.clone(),
                effects: node
                    .effects()
                    .map(|effect| serde_json::to_value(effect).expect("research effect serializes"))
                    .collect(),
            })
            .collect()
    }

    pub fn has_movement_speed_effect(&self) -> bool {
        self.nodes.iter().any(|node| {
            node.effects()
                .any(|effect| matches!(effect, TechEffect::MovementSpeedMultiplier { .. }))
        })
    }

    pub fn gather_yield_resource_ids(&self) -> impl Iterator<Item = &str> {
        self.nodes
            .iter()
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::GatherYieldMultiplier { resource_type, .. } => {
                    Some(resource_type.as_str())
                }
                _ => None,
            })
    }

    pub fn resource_regrowth_ids(&self) -> impl Iterator<Item = &str> {
        self.nodes
            .iter()
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::ResourceRegrowthMultiplier { resource_type, .. } => {
                    Some(resource_type.as_str())
                }
                _ => None,
            })
    }

    pub fn resource_spread_ids(&self) -> impl Iterator<Item = &str> {
        self.nodes
            .iter()
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::ResourceSpreadMultiplier { resource_type, .. } => {
                    Some(resource_type.as_str())
                }
                _ => None,
            })
    }

    pub fn validate(&self) -> Result<(), String> {
        if self.schema_version != 1 || self.nodes.is_empty() {
            return Err("tech_tree requires schema_version 1 and nodes".to_string());
        }
        let mut ids = BTreeSet::new();
        let mut groups: BTreeMap<&str, usize> = BTreeMap::new();
        for node in &self.nodes {
            if !valid_id(&node.id) || !ids.insert(node.id.as_str()) {
                return Err(format!(
                    "tech_tree duplicate or invalid node id {:?}",
                    node.id
                ));
            }
            if let Some(group) = &node.choice_group {
                if !valid_id(group) || matches!(&node.trigger, TechTrigger::Start) {
                    return Err(format!(
                        "tech_tree node {} has invalid choice group",
                        node.id
                    ));
                }
                *groups.entry(group).or_default() += 1;
            }
            if let TechTrigger::StationDeposit { item } = &node.trigger
                && !valid_id(item)
            {
                return Err(format!(
                    "tech_tree node {} has invalid station deposit item {:?}",
                    node.id, item
                ));
            }
            if matches!(&node.trigger, TechTrigger::Start) && !node.prerequisites.is_empty() {
                return Err(format!(
                    "tech_tree start node {} cannot need prerequisites",
                    node.id
                ));
            }
            if node.hide_effect_until_commit
                && (matches!(&node.trigger, TechTrigger::Start) || node.effects().next().is_none())
            {
                return Err(format!(
                    "tech_tree node {} can hide effects only when it has a deposit trigger and at least one effect",
                    node.id
                ));
            }
            for effect in node.effects() {
                match effect {
                    TechEffect::UnlockStructure { .. } if node.hide_effect_until_commit => {
                        return Err(format!(
                            "tech_tree node {} cannot hide a structure unlock because build availability is visible",
                            node.id
                        ));
                    }
                    TechEffect::DrainMultiplier { multiplier, .. }
                        if !multiplier.is_finite() || *multiplier <= 0.0 || *multiplier > 1.0 =>
                    {
                        return Err(format!("tech_tree node {} has invalid multiplier", node.id));
                    }
                    TechEffect::XenofloraRegrowthMultiplier { multiplier }
                        if !multiplier.is_finite() || *multiplier <= 1.0 || *multiplier > 4.0 =>
                    {
                        return Err(format!(
                            "tech_tree node {} xenoflora multiplier must be in (1, 4]",
                            node.id
                        ));
                    }
                    TechEffect::ResourceRegrowthMultiplier {
                        resource_type,
                        multiplier,
                    } if !valid_id(resource_type)
                        || !multiplier.is_finite()
                        || *multiplier <= 1.0
                        || *multiplier > 4.0 =>
                    {
                        return Err(format!(
                            "tech_tree node {} has invalid resource regrowth effect",
                            node.id
                        ));
                    }
                    TechEffect::ResourceSpreadMultiplier {
                        resource_type,
                        multiplier,
                    } if !valid_id(resource_type)
                        || !multiplier.is_finite()
                        || *multiplier < 0.0
                        || *multiplier > 4.0 =>
                    {
                        return Err(format!(
                            "tech_tree node {} has invalid resource spread effect",
                            node.id
                        ));
                    }
                    TechEffect::MovementSpeedMultiplier { multiplier }
                        if !multiplier.is_finite() || *multiplier <= 1.0 || *multiplier > 2.0 =>
                    {
                        return Err(format!(
                            "tech_tree node {} movement speed multiplier must be in (1, 2]",
                            node.id
                        ));
                    }
                    TechEffect::CommunicationRangeMultiplier { multiplier }
                        if !multiplier.is_finite() || *multiplier <= 1.0 || *multiplier > 2.0 =>
                    {
                        return Err(format!(
                            "tech_tree node {} communication range multiplier must be in (1, 2]",
                            node.id
                        ));
                    }
                    TechEffect::GatherYieldMultiplier {
                        resource_type,
                        multiplier,
                    } if !valid_id(resource_type)
                        || !multiplier.is_finite()
                        || *multiplier <= 1.0
                        || *multiplier > 2.0 =>
                    {
                        return Err(format!(
                            "tech_tree node {} has invalid gather yield effect",
                            node.id
                        ));
                    }
                    TechEffect::RecipeYieldMultiplier {
                        recipe_id,
                        multiplier,
                    } if !multiplier.is_finite()
                        || *multiplier <= 1.0
                        || *multiplier > 2.0
                        || !crate::content_registry::builtin()?
                            .recipes
                            .iter()
                            .any(|recipe| recipe.id == *recipe_id) =>
                    {
                        return Err(format!(
                            "tech_tree node {} has invalid recipe yield effect for {}",
                            node.id, recipe_id
                        ));
                    }
                    TechEffect::UnlockRecipe { recipe_id }
                        if !crate::content_registry::builtin()?
                            .recipes
                            .iter()
                            .any(|recipe| recipe.id == *recipe_id) =>
                    {
                        return Err(format!(
                            "tech_tree node {} has invalid unlock recipe {}",
                            node.id, recipe_id
                        ));
                    }
                    _ => {}
                }
            }
        }
        if groups.values().any(|count| *count < 2) {
            return Err("tech_tree choice groups need at least two members".to_string());
        }
        if !self
            .nodes
            .iter()
            .any(|node| matches!(&node.trigger, TechTrigger::Start))
        {
            return Err("tech_tree needs a start node".to_string());
        }
        let by_id: BTreeMap<&str, &TechNode> =
            self.nodes.iter().map(|n| (n.id.as_str(), n)).collect();
        for node in &self.nodes {
            let mut unique = BTreeSet::new();
            for prerequisite in &node.prerequisites {
                if !by_id.contains_key(prerequisite.as_str()) || !unique.insert(prerequisite) {
                    return Err(format!(
                        "tech_tree node {} has unknown or duplicate prerequisite {}",
                        node.id, prerequisite
                    ));
                }
            }
        }
        fn visit<'a>(
            id: &'a str,
            nodes: &BTreeMap<&'a str, &'a TechNode>,
            visiting: &mut BTreeSet<&'a str>,
            done: &mut BTreeSet<&'a str>,
        ) -> Result<(), String> {
            if done.contains(id) {
                return Ok(());
            }
            if !visiting.insert(id) {
                return Err(format!("tech_tree prerequisite cycle at {id}"));
            }
            for prerequisite in &nodes[id].prerequisites {
                visit(prerequisite, nodes, visiting, done)?;
            }
            visiting.remove(id);
            done.insert(id);
            Ok(())
        }
        let mut visiting = BTreeSet::new();
        let mut done = BTreeSet::new();
        for node in &self.nodes {
            visit(&node.id, &by_id, &mut visiting, &mut done)?;
        }
        Ok(())
    }

    pub fn has_builtin_recipe_unlock(
        &self,
        registry: &crate::content_registry::ContentRegistry,
    ) -> bool {
        self.nodes.iter().any(|node| {
            node.effects().any(|effect| match effect {
                TechEffect::UnlockRecipe { recipe_id } => {
                    registry.recipe_uses_builtin_raw_input(recipe_id)
                }
                _ => false,
            })
        })
    }

    pub fn structure_available(&self, state: Option<&TechState>, structure: StructureType) -> bool {
        let mut gated = false;
        for node in &self.nodes {
            for effect in node.effects() {
                if let TechEffect::UnlockStructure { structure: target } = effect
                    && *target == structure
                {
                    gated = true;
                    if state.is_some_and(|state| state.unlocked.contains(&node.id)) {
                        return true;
                    }
                }
            }
        }
        !gated
    }

    pub fn validate_objective(&self, node_ids: &[String]) -> Result<(), String> {
        if node_ids.is_empty() {
            return Err("complete_research needs at least one node".to_string());
        }
        let by_id: BTreeMap<&str, &TechNode> = self
            .nodes
            .iter()
            .map(|node| (node.id.as_str(), node))
            .collect();
        let mut needed = BTreeSet::new();
        let mut requested = BTreeSet::new();
        for id in node_ids {
            if !requested.insert(id.as_str()) {
                return Err(format!("complete_research repeats node {id}"));
            }
            let Some(node) = by_id.get(id.as_str()) else {
                return Err(format!("complete_research references unknown node {id}"));
            };
            if matches!(&node.trigger, TechTrigger::Start) {
                return Err(format!("complete_research node {id} is granted at start"));
            }
            fn include<'a>(
                id: &'a str,
                by_id: &BTreeMap<&'a str, &'a TechNode>,
                needed: &mut BTreeSet<&'a str>,
            ) {
                if needed.insert(id) {
                    for parent in &by_id[id].prerequisites {
                        include(parent, by_id, needed);
                    }
                }
            }
            include(id, &by_id, &mut needed);
        }
        let mut choices = BTreeMap::new();
        for id in needed {
            if let Some(group) = &by_id[id].choice_group
                && let Some(previous) = choices.insert(group, id)
            {
                return Err(format!(
                    "complete_research requires incompatible choices {previous} and {id}"
                ));
            }
        }
        Ok(())
    }

    pub fn validate_any_objective(&self, node_ids: &[String]) -> Result<(), String> {
        if node_ids.len() < 2 {
            return Err("complete_any_research needs at least two alternatives".to_string());
        }
        let mut seen = BTreeSet::new();
        for id in node_ids {
            if !seen.insert(id) {
                return Err(format!("complete_any_research repeats node {id}"));
            }
            self.validate_objective(std::slice::from_ref(id))?;
        }
        Ok(())
    }

    /// A recipe without a graph gate keeps its existing availability.
    pub fn recipe_available(&self, state: Option<&TechState>, recipe_id: &str) -> bool {
        let mut gated = false;
        for node in &self.nodes {
            for effect in node.effects() {
                if let TechEffect::UnlockRecipe { recipe_id: target } = effect
                    && target == recipe_id
                {
                    gated = true;
                    if state.is_some_and(|state| state.unlocked.contains(&node.id)) {
                        return true;
                    }
                }
            }
        }
        !gated
    }
}

fn valid_id(value: &str) -> bool {
    !value.is_empty()
        && value.bytes().next().is_some_and(|c| c.is_ascii_lowercase())
        && value
            .bytes()
            .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == b'_')
}

#[derive(Resource, Debug, Clone, Default, Serialize, Deserialize)]
pub struct TechState {
    pub unlocked: BTreeSet<String>,
    pub choices: BTreeMap<String, String>,
}

impl TechState {
    pub fn new(tree: &TechTreeConfig) -> Self {
        Self {
            unlocked: tree
                .nodes
                .iter()
                .filter(|n| matches!(&n.trigger, TechTrigger::Start))
                .map(|n| n.id.clone())
                .collect(),
            choices: BTreeMap::new(),
        }
    }

    /// Commit all eligible nodes in declaration order. A choice group can be
    /// committed once, so later deposits cannot reverse a branch.
    pub fn on_station_deposit(
        &mut self,
        tree: &TechTreeConfig,
        deposited_item: ItemType,
    ) -> Vec<String> {
        let mut committed = Vec::new();
        let unlocked_before_deposit = self.unlocked.clone();
        for node in &tree.nodes {
            let TechTrigger::StationDeposit { item } = &node.trigger else {
                continue;
            };
            if item_id(&deposited_item).is_none_or(|deposited| deposited != item)
                || self.unlocked.contains(&node.id)
                || !node
                    .prerequisites
                    .iter()
                    .all(|p| unlocked_before_deposit.contains(p))
                || node
                    .choice_group
                    .as_ref()
                    .is_some_and(|g| self.choices.contains_key(g))
            {
                continue;
            }
            self.unlocked.insert(node.id.clone());
            if let Some(group) = &node.choice_group {
                self.choices.insert(group.clone(), node.id.clone());
            }
            committed.push(node.id.clone());
        }
        committed
    }

    pub fn drain_multiplier(&self, tree: &TechTreeConfig, subsystem: TechSubsystem) -> f32 {
        tree.nodes
            .iter()
            .filter(|node| self.unlocked.contains(&node.id))
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::DrainMultiplier {
                    subsystem: target,
                    multiplier,
                } if *target == subsystem => Some(*multiplier),
                _ => None,
            })
            .product()
    }

    pub fn xenoflora_regrowth_multiplier(&self, tree: &TechTreeConfig) -> f32 {
        self.resource_regrowth_multiplier(tree, "xenoflora_sample")
    }

    pub fn resource_regrowth_multiplier(&self, tree: &TechTreeConfig, resource_type: &str) -> f32 {
        tree.nodes
            .iter()
            .filter(|node| self.unlocked.contains(&node.id))
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::XenofloraRegrowthMultiplier { multiplier }
                    if resource_type == "xenoflora_sample" =>
                {
                    Some(*multiplier)
                }
                TechEffect::ResourceRegrowthMultiplier {
                    resource_type: target,
                    multiplier,
                } if target == resource_type => Some(*multiplier),
                _ => None,
            })
            .fold(1.0, |total, multiplier| (total * multiplier).min(4.0))
    }

    pub fn resource_spread_multiplier(&self, tree: &TechTreeConfig, resource_type: &str) -> f32 {
        tree.nodes
            .iter()
            .filter(|node| self.unlocked.contains(&node.id))
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::ResourceSpreadMultiplier {
                    resource_type: target,
                    multiplier,
                } if target == resource_type => Some(*multiplier),
                _ => None,
            })
            .fold(1.0, |total, multiplier| (total * multiplier).min(4.0))
    }

    pub fn recipe_yield_multiplier(&self, tree: &TechTreeConfig, recipe_id: &str) -> f32 {
        tree.nodes
            .iter()
            .filter(|node| self.unlocked.contains(&node.id))
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::RecipeYieldMultiplier {
                    recipe_id: target,
                    multiplier,
                } if target == recipe_id => Some(*multiplier),
                _ => None,
            })
            .fold(1.0, |total, multiplier| (total * multiplier).min(4.0))
    }

    pub fn movement_speed_multiplier(&self, tree: &TechTreeConfig) -> f32 {
        tree.nodes
            .iter()
            .filter(|node| self.unlocked.contains(&node.id))
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::MovementSpeedMultiplier { multiplier } => Some(*multiplier),
                _ => None,
            })
            .fold(1.0, |total, multiplier| (total * multiplier).min(2.0))
    }

    pub fn communication_range_multiplier(&self, tree: &TechTreeConfig) -> f32 {
        tree.nodes
            .iter()
            .filter(|node| self.unlocked.contains(&node.id))
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::CommunicationRangeMultiplier { multiplier } => Some(*multiplier),
                _ => None,
            })
            .fold(1.0, |total, multiplier| (total * multiplier).min(2.0))
    }

    pub fn gather_yield_multiplier(&self, tree: &TechTreeConfig, resource_type: &str) -> f32 {
        tree.nodes
            .iter()
            .filter(|node| self.unlocked.contains(&node.id))
            .flat_map(TechNode::effects)
            .filter_map(|effect| match effect {
                TechEffect::GatherYieldMultiplier {
                    resource_type: target,
                    multiplier,
                } if target == resource_type => Some(*multiplier),
                _ => None,
            })
            .fold(1.0, |total, multiplier| (total * multiplier).min(2.0))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn graph_validation_and_irreversible_branch() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert!(state.unlocked.contains("survey"));
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert!(
            state
                .on_station_deposit(&tree, ItemType::FuelRod)
                .is_empty()
        );
        assert_eq!(state.choices["focus"], "thermal_focus");
        assert_eq!(state.drain_multiplier(&tree, TechSubsystem::Thermal), 0.5);
        assert_eq!(state.drain_multiplier(&tree, TechSubsystem::Power), 1.0);
    }

    #[test]
    fn research_movement_speed_only_applies_after_unlock_and_is_bounded() {
        let episode: toml::Value = toml::from_str(include_str!(
            "../../episodes/research_travel_speed_dev.toml"
        ))
        .unwrap();
        let tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert_eq!(state.movement_speed_multiplier(&tree), 1.0);
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert_eq!(state.movement_speed_multiplier(&tree), 1.5);

        let mut invalid = tree;
        invalid.nodes[1].effects[0] = TechEffect::MovementSpeedMultiplier { multiplier: 2.01 };
        assert!(invalid.validate().unwrap_err().contains("in (1, 2]"));
    }

    #[test]
    fn research_communication_range_starts_on_commit_and_caps_stacked_bonuses() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/research_radio_range_dev.toml")).unwrap();
        let tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert_eq!(state.communication_range_multiplier(&tree), 1.0);
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["radio_focus"]
        );
        assert_eq!(state.communication_range_multiplier(&tree), 1.75);

        let mut stacked = tree.clone();
        stacked.nodes[0]
            .effects
            .push(TechEffect::CommunicationRangeMultiplier { multiplier: 1.5 });
        stacked.validate().unwrap();
        let mut stacked_state = TechState::new(&stacked);
        assert_eq!(stacked_state.communication_range_multiplier(&stacked), 1.5);
        stacked_state.on_station_deposit(&stacked, ItemType::HeatCell);
        assert_eq!(stacked_state.communication_range_multiplier(&stacked), 2.0);

        for multiplier in [0.0, 1.0, 2.01, f32::NAN, f32::INFINITY] {
            let mut invalid = tree.clone();
            invalid.nodes[1].effects[0] = TechEffect::CommunicationRangeMultiplier { multiplier };
            assert!(
                invalid
                    .validate()
                    .unwrap_err()
                    .contains("communication range multiplier must be in (1, 2]")
            );
        }
    }

    #[test]
    fn research_gather_yield_starts_on_commit_and_caps_stacked_bonuses() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert_eq!(state.gather_yield_multiplier(&tree, "cryo_crystal"), 1.0);
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert_eq!(state.gather_yield_multiplier(&tree, "cryo_crystal"), 1.5);
        assert_eq!(state.gather_yield_multiplier(&tree, "geothermal_ore"), 1.0);

        let mut stacked = tree.clone();
        stacked.nodes[0]
            .effects
            .push(TechEffect::GatherYieldMultiplier {
                resource_type: "cryo_crystal".to_string(),
                multiplier: 1.5,
            });
        stacked.validate().unwrap();
        let mut stacked_state = TechState::new(&stacked);
        stacked_state.on_station_deposit(&stacked, ItemType::HeatCell);
        assert_eq!(
            stacked_state.gather_yield_multiplier(&stacked, "cryo_crystal"),
            2.0
        );

        for multiplier in [1.0, 2.01, f32::NAN, f32::INFINITY] {
            let mut invalid = tree.clone();
            invalid.nodes[1].effects[0] = TechEffect::GatherYieldMultiplier {
                resource_type: "cryo_crystal".to_string(),
                multiplier,
            };
            assert!(
                invalid
                    .validate()
                    .unwrap_err()
                    .contains("invalid gather yield effect")
            );
        }
    }

    #[test]
    fn resource_regrowth_starts_on_commit_and_only_affects_its_named_resource() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert_eq!(
            state.resource_regrowth_multiplier(&tree, "cryo_crystal"),
            1.0
        );
        assert_eq!(
            state.resource_regrowth_multiplier(&tree, "geothermal_ore"),
            1.0
        );
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert_eq!(
            state.resource_regrowth_multiplier(&tree, "cryo_crystal"),
            1.5
        );
        assert_eq!(
            state.resource_regrowth_multiplier(&tree, "geothermal_ore"),
            1.0
        );
        assert_eq!(
            state.xenoflora_regrowth_multiplier(&tree),
            1.0,
            "the legacy xenoflora-only effect remains separate"
        );

        let mut stacked = tree.clone();
        stacked.nodes[0]
            .effects
            .push(TechEffect::ResourceRegrowthMultiplier {
                resource_type: "cryo_crystal".into(),
                multiplier: 3.0,
            });
        stacked.validate().unwrap();
        let mut stacked_state = TechState::new(&stacked);
        assert_eq!(
            stacked_state.resource_regrowth_multiplier(&stacked, "cryo_crystal"),
            3.0
        );
        stacked_state.on_station_deposit(&stacked, ItemType::HeatCell);
        assert_eq!(
            stacked_state.resource_regrowth_multiplier(&stacked, "cryo_crystal"),
            4.0
        );

        for multiplier in [1.0, 4.01, f32::NAN, f32::INFINITY] {
            let mut invalid = tree.clone();
            invalid.nodes[1].effects[1] = TechEffect::ResourceRegrowthMultiplier {
                resource_type: "cryo_crystal".into(),
                multiplier,
            };
            assert!(
                invalid
                    .validate()
                    .unwrap_err()
                    .contains("invalid resource regrowth effect")
            );
        }
    }

    #[test]
    fn research_objective_rejects_empty_unknown_and_incompatible_goals() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        assert!(
            tree.validate_objective(&["thermal_focus".to_string()])
                .is_ok()
        );
        assert!(
            tree.validate_objective(&[])
                .unwrap_err()
                .contains("at least one")
        );
        assert!(
            tree.validate_objective(&["missing".to_string()])
                .unwrap_err()
                .contains("unknown")
        );
        assert!(
            tree.validate_objective(&["survey".to_string()])
                .unwrap_err()
                .contains("granted at start")
        );
        assert!(
            tree.validate_objective(&["thermal_focus".to_string(), "thermal_focus".to_string(),])
                .unwrap_err()
                .contains("repeats")
        );
        assert!(
            tree.validate_objective(&["thermal_focus".to_string(), "power_focus".to_string(),])
                .unwrap_err()
                .contains("incompatible choices")
        );
        assert!(
            tree.validate_any_objective(&["thermal_focus".to_string(), "power_focus".to_string()])
                .is_ok()
        );
        assert!(
            tree.validate_any_objective(&["thermal_focus".to_string()])
                .unwrap_err()
                .contains("at least two")
        );
        assert!(
            tree.validate_any_objective(&["survey".to_string(), "power_focus".to_string()])
                .unwrap_err()
                .contains("granted at start")
        );
        assert!(
            tree.validate_any_objective(&[
                "thermal_focus".to_string(),
                "thermal_focus".to_string()
            ])
            .unwrap_err()
            .contains("repeats")
        );
    }

    #[test]
    fn resource_spread_starts_on_commit_and_only_affects_its_named_resource() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let mut tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.nodes[1]
            .effects
            .push(TechEffect::ResourceSpreadMultiplier {
                resource_type: "xenoflora_sample".into(),
                multiplier: 2.0,
            });
        tree.nodes[2]
            .effects
            .push(TechEffect::ResourceSpreadMultiplier {
                resource_type: "geothermal_ore".into(),
                multiplier: 1.5,
            });
        tree.validate().unwrap();

        let mut thermal = TechState::new(&tree);
        assert_eq!(
            thermal.resource_spread_multiplier(&tree, "xenoflora_sample"),
            1.0
        );
        assert_eq!(
            thermal.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert_eq!(
            thermal.resource_spread_multiplier(&tree, "xenoflora_sample"),
            2.0
        );
        assert_eq!(
            thermal.resource_spread_multiplier(&tree, "geothermal_ore"),
            1.0
        );

        let mut power = TechState::new(&tree);
        assert_eq!(
            power.on_station_deposit(&tree, ItemType::FuelRod),
            ["power_focus"]
        );
        assert_eq!(
            power.resource_spread_multiplier(&tree, "xenoflora_sample"),
            1.0
        );
        assert_eq!(
            power.resource_spread_multiplier(&tree, "geothermal_ore"),
            1.5
        );

        for multiplier in [-0.1, 4.01, f32::NAN, f32::INFINITY] {
            let mut invalid = tree.clone();
            invalid.nodes[1].effects[2] = TechEffect::ResourceSpreadMultiplier {
                resource_type: "xenoflora_sample".into(),
                multiplier,
            };
            assert!(
                invalid
                    .validate()
                    .unwrap_err()
                    .contains("invalid resource spread effect")
            );
        }
    }

    #[test]
    fn rejects_cycle_unknown_prerequisite_and_bad_multiplier() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        let mut cycle = tree.clone();
        cycle.nodes[1].prerequisites = vec!["power_focus".to_string()];
        cycle.nodes[2].prerequisites = vec!["thermal_focus".to_string()];
        assert!(cycle.validate().unwrap_err().contains("cycle"));
        let mut unknown = tree.clone();
        unknown.nodes[1].prerequisites = vec!["missing".to_string()];
        assert!(unknown.validate().unwrap_err().contains("unknown"));
        let mut bad = tree;
        bad.nodes[1].effect = Some(TechEffect::DrainMultiplier {
            subsystem: TechSubsystem::Thermal,
            multiplier: f32::NAN,
        });
        assert!(bad.validate().unwrap_err().contains("multiplier"));
    }

    #[test]
    fn xenoflora_research_is_bounded_and_only_applies_after_unlock() {
        let episode: toml::Value = toml::from_str(include_str!(
            "../../episodes/ecology_research_regrowth_dev.toml"
        ))
        .unwrap();
        let mut tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert_eq!(state.xenoflora_regrowth_multiplier(&tree), 1.0);
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::FilterCompound),
            ["xenoflora_recovery"]
        );
        assert_eq!(state.xenoflora_regrowth_multiplier(&tree), 2.0);

        let mut legacy_effect = tree.clone();
        legacy_effect.nodes[2].effects.clear();
        legacy_effect.nodes[2].effect =
            Some(TechEffect::XenofloraRegrowthMultiplier { multiplier: 2.5 });
        legacy_effect.validate().unwrap();
        let mut legacy_state = TechState::new(&legacy_effect);
        legacy_state.on_station_deposit(&legacy_effect, ItemType::FilterCompound);
        assert_eq!(
            legacy_state.xenoflora_regrowth_multiplier(&legacy_effect),
            2.5
        );

        tree.nodes.push(TechNode {
            id: "flora_second_wind".to_string(),
            prerequisites: vec![],
            trigger: TechTrigger::Start,
            choice_group: None,
            effect: Some(TechEffect::XenofloraRegrowthMultiplier { multiplier: 3.0 }),
            effects: vec![],
            hide_effect_until_commit: false,
        });
        tree.validate().unwrap();
        let mut stacked = TechState::new(&tree);
        assert_eq!(stacked.xenoflora_regrowth_multiplier(&tree), 3.0);
        stacked.on_station_deposit(&tree, ItemType::FilterCompound);
        assert_eq!(stacked.xenoflora_regrowth_multiplier(&tree), 4.0);

        for multiplier in [0.5, 1.0, 4.01, f32::NAN, f32::INFINITY] {
            let mut invalid = tree.clone();
            invalid.nodes[2].effect = Some(TechEffect::XenofloraRegrowthMultiplier { multiplier });
            assert!(invalid.validate().unwrap_err().contains("in (1, 4]"));
        }
    }

    #[test]
    fn recipe_yield_research_is_bounded_and_only_applies_after_unlock() {
        let episode: toml::Value = toml::from_str(include_str!(
            "../../episodes/processing_yield_research_dev.toml"
        ))
        .unwrap();
        let tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert_eq!(
            state.recipe_yield_multiplier(&tree, "cryo_crystal_to_filter_compound"),
            1.0
        );
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert_eq!(
            state.recipe_yield_multiplier(&tree, "cryo_crystal_to_filter_compound"),
            1.5
        );
        assert_eq!(
            state.recipe_yield_multiplier(&tree, "cryo_crystal_to_fuel_rod"),
            1.0
        );

        let mut invalid = tree;
        invalid.nodes[1].effects[0] = TechEffect::RecipeYieldMultiplier {
            recipe_id: "missing_recipe".to_string(),
            multiplier: 1.5,
        };
        assert!(
            invalid
                .validate()
                .unwrap_err()
                .contains("invalid recipe yield")
        );
    }

    #[test]
    fn one_deposit_does_not_skip_a_prerequisite_level() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let mut tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.nodes.push(TechNode {
            id: "thermal_followup".to_string(),
            prerequisites: vec!["thermal_focus".to_string()],
            trigger: TechTrigger::StationDeposit {
                item: "heat_cell".to_string(),
            },
            choice_group: None,
            effect: None,
            effects: Vec::new(),
            hide_effect_until_commit: false,
        });
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_followup"]
        );
    }

    #[test]
    fn a_creator_good_can_commit_research_by_registry_id() {
        let tree = TechTreeConfig {
            schema_version: 1,
            nodes: vec![
                TechNode {
                    id: "survey".to_string(),
                    prerequisites: Vec::new(),
                    trigger: TechTrigger::Start,
                    choice_group: None,
                    effect: None,
                    effects: Vec::new(),
                    hide_effect_until_commit: false,
                },
                TechNode {
                    id: "glass_study".to_string(),
                    prerequisites: vec!["survey".to_string()],
                    trigger: TechTrigger::StationDeposit {
                        item: "ceramic".to_string(),
                    },
                    choice_group: None,
                    effect: None,
                    effects: Vec::new(),
                    hide_effect_until_commit: false,
                },
            ],
        };
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert!(
            state
                .on_station_deposit(&tree, ItemType::Custom("glass".to_string()))
                .is_empty()
        );
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::Custom("ceramic".to_string())),
            ["glass_study"]
        );
    }

    #[test]
    fn fuel_recipe_unlock_requires_its_committed_node() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let mut tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.nodes.push(TechNode {
            id: "fuel_process".to_string(),
            prerequisites: vec!["thermal_focus".to_string()],
            trigger: TechTrigger::StationDeposit {
                item: "heat_cell".to_string(),
            },
            choice_group: None,
            effect: Some(TechEffect::UnlockRecipe {
                recipe_id: "geothermal_ore_to_fuel_rod".to_string(),
            }),
            effects: Vec::new(),
            hide_effect_until_commit: false,
        });
        tree.validate().unwrap();
        let mut state = TechState::new(&tree);
        assert!(!tree.recipe_available(Some(&state), "geothermal_ore_to_fuel_rod"));
        assert!(tree.recipe_available(Some(&state), "geothermal_ore_to_heat_cell"));
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert!(!tree.recipe_available(Some(&state), "geothermal_ore_to_fuel_rod"));
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["fuel_process"]
        );
        assert!(tree.recipe_available(Some(&state), "geothermal_ore_to_fuel_rod"));

        tree.nodes.last_mut().unwrap().effect = Some(TechEffect::UnlockRecipe {
            recipe_id: "cryo_crystal_to_filter_compound".to_string(),
        });
        tree.validate().unwrap();

        tree.nodes.last_mut().unwrap().effect = Some(TechEffect::UnlockRecipe {
            recipe_id: "unknown_recipe".to_string(),
        });
        assert!(
            tree.validate()
                .unwrap_err()
                .contains("invalid unlock recipe")
        );
    }

    #[test]
    fn research_can_gate_a_structure_until_its_node_commits() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let mut tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.nodes[1].effects.push(TechEffect::UnlockStructure {
            structure: StructureType::CommRelay,
        });
        tree.nodes[2].effects.push(TechEffect::UnlockStructure {
            structure: StructureType::FieldStation,
        });
        tree.validate().unwrap();

        let mut thermal_state = TechState::new(&tree);
        assert!(!tree.structure_available(Some(&thermal_state), StructureType::CommRelay));
        assert!(!tree.structure_available(Some(&thermal_state), StructureType::FieldStation));
        assert!(!tree.structure_available(None, StructureType::CommRelay));

        assert_eq!(
            thermal_state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert!(tree.structure_available(Some(&thermal_state), StructureType::CommRelay));
        assert!(!tree.structure_available(Some(&thermal_state), StructureType::FieldStation));

        let mut power_state = TechState::new(&tree);
        assert_eq!(
            power_state.on_station_deposit(&tree, ItemType::FuelRod),
            ["power_focus"]
        );
        assert!(tree.structure_available(Some(&power_state), StructureType::FieldStation));
        assert!(!tree.structure_available(Some(&power_state), StructureType::CommRelay));
    }

    #[test]
    fn structure_unlock_example_loads_with_both_research_branches() {
        let config = crate::config::loader::load_episode_config(
            std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
                .join("../episodes/research_structure_unlock_dev.toml")
                .as_path(),
        )
        .unwrap();
        let tree = config.tech_tree.as_ref().unwrap();
        tree.validate().unwrap();
        let thermal = tree
            .nodes
            .iter()
            .find(|node| node.id == "thermal_focus")
            .unwrap();
        let power = tree
            .nodes
            .iter()
            .find(|node| node.id == "power_focus")
            .unwrap();
        assert!(thermal.effects().any(|effect| matches!(
            effect,
            TechEffect::UnlockStructure {
                structure: StructureType::CommRelay
            }
        )));
        assert!(power.effects().any(|effect| matches!(
            effect,
            TechEffect::UnlockStructure {
                structure: StructureType::FieldStation
            }
        )));
    }

    #[test]
    fn hidden_research_cannot_leak_a_structure_unlock_through_build_offers() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let mut tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.nodes[1].effects.push(TechEffect::UnlockStructure {
            structure: StructureType::CommRelay,
        });
        tree.nodes[1].hide_effect_until_commit = true;
        assert!(
            tree.validate()
                .unwrap_err()
                .contains("cannot hide a structure unlock because build availability is visible")
        );
    }

    #[test]
    fn one_research_choice_can_grant_multiple_benefits() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let mut tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.nodes[1].effects.push(TechEffect::UnlockRecipe {
            recipe_id: "geothermal_ore_to_fuel_rod".to_string(),
        });
        let encoded = toml::to_string(&tree).unwrap();
        let tree: TechTreeConfig = toml::from_str(&encoded).unwrap();
        tree.validate().unwrap();

        let mut state = TechState::new(&tree);
        assert!(!tree.recipe_available(Some(&state), "geothermal_ore_to_fuel_rod"));
        assert_eq!(
            state.on_station_deposit(&tree, ItemType::HeatCell),
            ["thermal_focus"]
        );
        assert_eq!(state.drain_multiplier(&tree, TechSubsystem::Thermal), 0.5);
        assert!(tree.recipe_available(Some(&state), "geothermal_ore_to_fuel_rod"));
    }

    #[test]
    fn unknown_schema_fields_fail_loudly() {
        let episode = include_str!("../../episodes/tech_choice_dev.toml");
        let with_typo = episode.replace("choice_group = \"focus\"", "choice_gruop = \"focus\"");
        assert!(toml::from_str::<crate::config::RawEpisodeConfig>(&with_typo).is_err());
    }

    #[test]
    fn graph_is_advertised_only_for_opt_in_registration() {
        let mut config = crate::config::loader::load_episode_config(
            std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
                .join("../episodes/tech_choice_dev.toml")
                .as_path(),
        )
        .unwrap();
        let response = crate::net::protocol::registration_response_from_config(&config);
        let graph = response.episode.tech_tree.unwrap();
        assert_eq!(graph["schema_version"], 1);
        assert_eq!(graph["nodes"].as_array().unwrap().len(), 3);
        config.tech_tree = None;
        let legacy = crate::net::protocol::registration_response_from_config(&config);
        assert!(legacy.episode.tech_tree.is_none());
        assert!(
            serde_json::to_value(legacy.episode)
                .unwrap()
                .get("tech_tree")
                .is_none()
        );
    }

    #[test]
    fn hidden_research_effects_are_redacted_from_scientist_registration() {
        let mut config = crate::config::loader::load_episode_config(
            std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
                .join("../episodes/tech_choice_dev.toml")
                .as_path(),
        )
        .unwrap();
        for node in &mut config.tech_tree.as_mut().unwrap().nodes {
            if node.choice_group.is_some() {
                node.hide_effect_until_commit = true;
            }
        }
        config.tech_tree.as_ref().unwrap().validate().unwrap();

        let public = crate::net::protocol::scientist_registration_response_from_config(&config)
            .episode
            .tech_tree
            .unwrap();
        let truth = crate::net::protocol::registration_response_from_config(&config)
            .episode
            .tech_tree
            .unwrap();
        let public_nodes = public["nodes"].as_array().unwrap();
        let truth_nodes = truth["nodes"].as_array().unwrap();
        for id in ["thermal_focus", "power_focus"] {
            let public_node = public_nodes.iter().find(|node| node["id"] == id).unwrap();
            let truth_node = truth_nodes.iter().find(|node| node["id"] == id).unwrap();
            assert_eq!(public_node["hide_effect_until_commit"], true);
            assert!(public_node.get("effect").is_none());
            assert!(public_node.get("effects").is_none());
            assert!(truth_node.get("effect").is_some());
        }
    }

    #[test]
    fn hidden_effects_require_an_uncommitted_node_with_a_benefit() {
        let episode: toml::Value =
            toml::from_str(include_str!("../../episodes/tech_choice_dev.toml")).unwrap();
        let mut tree: TechTreeConfig = episode["tech_tree"].clone().try_into().unwrap();
        tree.nodes[1].hide_effect_until_commit = true;
        tree.validate().unwrap();

        let mut empty = tree.clone();
        empty.nodes[1].effect = None;
        empty.nodes[1].effects.clear();
        assert!(
            empty
                .validate()
                .unwrap_err()
                .contains("at least one effect")
        );

        let mut start = tree;
        start.nodes[0].hide_effect_until_commit = true;
        assert!(start.validate().unwrap_err().contains("deposit trigger"));
    }
}
