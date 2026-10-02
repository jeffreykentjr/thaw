//! Development-only Lua mechanic hook for bounded node rules, route gates,
//! resource deposits, pollution adjustments, and local thaw changes.
//!
//! Each tick starts a fresh Lua state and calls
//! `tick(tick, nodes, state, routes, researched, zones, used_controls)` and
//! returns effects plus its next state. The mod sees stable, read-only world
//! views and sorted research and used-control IDs, owns one JSON value saved
//! in snapshots, and can change existing node properties, gate routes, add
//! bounded deposits, adjust pollution, or change local thaw. It has no ECS,
//! random, filesystem, network, or other host APIs.

use std::collections::BTreeMap;

use bevy_ecs::prelude::*;
use mlua::{HookTriggers, Lua, LuaOptions, LuaSerdeExt, StdLib};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use sha2::{Digest, Sha256};

use crate::ecs::components::{
    Accessible, CurrentZone, DegradeAtThawLevel, NodeHarvestNoise, Position, RequiresThawLevel,
    ResourceNodeId, ResourceNodeType, ResourceQuality, ResourceQuantity, RouteEndpoints, RouteId,
    Terrain, Traversable, ZoneId,
};
use crate::ecs::resources::{InteractionState, NextEntityId, SimClock};

const MAX_SCRIPT_BYTES: usize = 64 * 1024;
const MAX_LUA_MEMORY_BYTES: usize = 16 * 1024 * 1024;
const MAX_STATE_BYTES: usize = 16 * 1024;
const MAX_NODES: usize = 256;
const MAX_ROUTES: usize = 256;
const MAX_EFFECTS: usize = 256;
const MAX_REGEN_RATE: f32 = 100.0;
const MAX_DEPOSIT_QUANTITY: f32 = 100.0;
const MAX_POLLUTION_CHANGE: f32 = 0.25;
const MAX_THAW_CHANGE: f32 = 0.25;
const INSTRUCTIONS_PER_TICK: u32 = 10_000;

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct LuaModState {
    pub script_sha256: [u8; 32],
    pub continuation: Value,
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub route_gates: BTreeMap<u32, bool>,
}

#[derive(Debug, Clone, Serialize)]
struct NodeView {
    id: u32,
    resource: String,
    zone: u32,
    current: f32,
    max: f32,
    quality: f32,
    regen_rate: f32,
    accessible: bool,
}

#[derive(Debug, Clone, Serialize)]
struct RouteView {
    id: u32,
    zone_a: u32,
    zone_b: u32,
    traversable: bool,
    terrain: &'static str,
}

#[derive(Debug, Clone, Serialize)]
struct ZoneView {
    id: u32,
    thaw_level: f32,
    #[serde(skip_serializing_if = "Option::is_none")]
    pollution: Option<f32>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct Effect {
    kind: String,
    #[serde(default)]
    node_id: Option<u32>,
    #[serde(default)]
    route_id: Option<u32>,
    #[serde(default)]
    regen_rate: Option<f32>,
    #[serde(default)]
    quantity: Option<f32>,
    #[serde(default)]
    quality: Option<f32>,
    #[serde(default)]
    open: Option<bool>,
    #[serde(default)]
    zone_id: Option<u32>,
    #[serde(default)]
    resource: Option<String>,
    #[serde(default)]
    pollution_delta: Option<f32>,
    #[serde(default)]
    thaw_delta: Option<f32>,
}

#[derive(Resource)]
pub struct LuaModRuntime {
    source: String,
    pub state: LuaModState,
}

impl LuaModRuntime {
    pub fn new(source: &str) -> Result<Self, String> {
        if source.len() > MAX_SCRIPT_BYTES {
            return Err(format!("Lua mod exceeds {MAX_SCRIPT_BYTES} bytes"));
        }
        let runtime = Self {
            source: source.to_string(),
            state: LuaModState {
                script_sha256: Sha256::digest(source.as_bytes()).into(),
                continuation: Value::Null,
                route_gates: BTreeMap::new(),
            },
        };
        let lua = bounded_lua()?;
        lua.load(&runtime.source)
            .set_name("thaw mechanic")
            .exec()
            .map_err(|error| format!("Lua mod load: {error}"))?;
        lua.globals()
            .get::<mlua::Function>("tick")
            .map_err(|_| "Lua mod must define tick(tick, nodes, state)".to_string())?;
        Ok(runtime)
    }

    #[cfg(test)]
    fn call_tick(
        &mut self,
        tick: u64,
        nodes: &[NodeView],
        routes: &[RouteView],
        zones: &[ZoneView],
        researched: &[String],
    ) -> Result<Vec<Effect>, String> {
        self.call_tick_with_controls(tick, nodes, routes, zones, researched, &[])
    }

    fn call_tick_with_controls(
        &mut self,
        tick: u64,
        nodes: &[NodeView],
        routes: &[RouteView],
        zones: &[ZoneView],
        researched: &[String],
        used_controls: &[u32],
    ) -> Result<Vec<Effect>, String> {
        let tick = i64::try_from(tick).map_err(|_| "Lua mod tick exceeds i64".to_string())?;
        let lua = bounded_lua()?;
        lua.load(&self.source)
            .set_name("thaw mechanic")
            .exec()
            .map_err(|error| format!("Lua mod load: {error}"))?;
        let function = lua
            .globals()
            .get::<mlua::Function>("tick")
            .map_err(|_| "Lua mod must define tick(tick, nodes, state)".to_string())?;
        let nodes_value = lua
            .to_value(nodes)
            .map_err(|error| format!("Lua mod node view: {error}"))?;
        let state = json_to_lua(&lua, &self.state.continuation)?;
        let routes_value = lua
            .to_value(routes)
            .map_err(|error| format!("Lua mod route view: {error}"))?;
        // `to_value` serializes an empty sequence as nil in Lua. Build this
        // explicitly so scripts always receive a table, even without a tree
        // or a committed research choice.
        let researched_value = lua
            .create_table()
            .map_err(|error| format!("Lua mod research view: {error}"))?;
        for (index, node_id) in researched.iter().enumerate() {
            researched_value
                .set(index + 1, node_id.as_str())
                .map_err(|error| format!("Lua mod research view: {error}"))?;
        }
        let used_controls_value = lua
            .create_table()
            .map_err(|error| format!("Lua mod interaction view: {error}"))?;
        for (index, interaction_id) in used_controls.iter().enumerate() {
            used_controls_value
                .set(index + 1, *interaction_id)
                .map_err(|error| format!("Lua mod interaction view: {error}"))?;
        }
        let returned: mlua::MultiValue = function
            .call((
                tick,
                nodes_value,
                state,
                routes_value,
                researched_value,
                lua.to_value(zones)
                    .map_err(|error| format!("Lua mod zone view: {error}"))?,
                used_controls_value,
            ))
            .map_err(|error| {
            format!(
                "Lua mod tick {tick} failed (instruction limit {INSTRUCTIONS_PER_TICK}): {error}"
            )
        })?;
        let mut returned = returned.into_iter();
        let effects_value = returned
            .next()
            .ok_or_else(|| "Lua mod must return effects and next_state".to_string())?;
        let next_state_value = returned
            .next()
            .ok_or_else(|| "Lua mod must return effects and next_state".to_string())?;
        if returned.next().is_some() {
            return Err("Lua mod returned more than two values".to_string());
        }
        let effects: Vec<Effect> = lua
            .from_value(effects_value)
            .map_err(|error| format!("Lua mod returned invalid effects: {error}"))?;
        let effects = validate_effects(effects, nodes, routes, zones)?;
        let next_state = lua_to_json(next_state_value, 0)?;
        let state_len = serde_json::to_vec(&next_state)
            .map_err(|error| format!("Lua mod state is invalid: {error}"))?
            .len();
        if state_len > MAX_STATE_BYTES {
            return Err(format!("Lua mod state exceeds {MAX_STATE_BYTES} bytes"));
        }
        self.state.continuation = next_state;
        Ok(effects)
    }

    pub fn route_traversable(&self, route_id: u32, world_traversable: bool) -> bool {
        world_traversable
            && self
                .state
                .route_gates
                .get(&route_id)
                .copied()
                .unwrap_or(true)
    }
}

fn bounded_lua() -> Result<Lua, String> {
    let lua = Lua::new_with(StdLib::TABLE | StdLib::STRING, LuaOptions::default())
        .map_err(|error| format!("Lua mod setup: {error}"))?;
    lua.set_memory_limit(MAX_LUA_MEMORY_BYTES)
        .map_err(|error| format!("Lua mod memory limit setup: {error}"))?;
    lua.set_hook(
        HookTriggers::new().every_nth_instruction(INSTRUCTIONS_PER_TICK),
        |_, _| {
            Err(mlua::Error::RuntimeError(
                "instruction limit exceeded".into(),
            ))
        },
    )
    .map_err(|error| format!("Lua mod hook setup: {error}"))?;
    Ok(lua)
}

fn json_to_lua(lua: &Lua, value: &Value) -> Result<mlua::Value, String> {
    match value {
        Value::Null => Ok(mlua::Value::Nil),
        Value::Bool(value) => Ok(mlua::Value::Boolean(*value)),
        Value::Number(value) => value
            .as_i64()
            .map(mlua::Value::Integer)
            .or_else(|| value.as_f64().map(mlua::Value::Number))
            .ok_or_else(|| "Lua mod state has an unsupported number".to_string()),
        Value::String(value) => lua
            .create_string(value.as_str())
            .map(mlua::Value::String)
            .map_err(|error| format!("Lua mod state input: {error}")),
        Value::Array(values) => {
            let table = lua
                .create_table()
                .map_err(|error| format!("Lua mod state input: {error}"))?;
            for (index, value) in values.iter().enumerate() {
                table
                    .set(index + 1, json_to_lua(lua, value)?)
                    .map_err(|error| format!("Lua mod state input: {error}"))?;
            }
            Ok(mlua::Value::Table(table))
        }
        Value::Object(values) => {
            let table = lua
                .create_table()
                .map_err(|error| format!("Lua mod state input: {error}"))?;
            for (key, value) in values {
                table
                    .set(key.as_str(), json_to_lua(lua, value)?)
                    .map_err(|error| format!("Lua mod state input: {error}"))?;
            }
            Ok(mlua::Value::Table(table))
        }
    }
}

fn lua_to_json(value: mlua::Value, depth: usize) -> Result<Value, String> {
    if depth > 16 {
        return Err("Lua mod state exceeds nesting limit 16".to_string());
    }
    match value {
        mlua::Value::Nil => Ok(Value::Null),
        mlua::Value::Boolean(value) => Ok(Value::Bool(value)),
        mlua::Value::Integer(value) => Ok(Value::Number(value.into())),
        mlua::Value::Number(value) if value.is_finite() => serde_json::Number::from_f64(value)
            .map(Value::Number)
            .ok_or_else(|| "Lua mod state contains an invalid number".to_string()),
        mlua::Value::String(value) => value
            .to_str()
            .map(|value| Value::String(value.to_string()))
            .map_err(|error| format!("Lua mod state string is not UTF-8: {error}")),
        mlua::Value::Table(table) => {
            let mut object = serde_json::Map::new();
            let mut array = std::collections::BTreeMap::new();
            let mut table_kind: Option<&str> = None;
            for pair in table.pairs::<mlua::Value, mlua::Value>() {
                let (key, value) = pair.map_err(|error| format!("Lua mod state: {error}"))?;
                match key {
                    mlua::Value::String(key) => {
                        if table_kind.is_some_and(|previous| previous != "object") {
                            return Err(
                                "Lua mod state cannot mix object and array keys".to_string()
                            );
                        }
                        table_kind = Some("object");
                        let key = key
                            .to_str()
                            .map_err(|error| format!("Lua mod state key is not UTF-8: {error}"))?
                            .to_string();
                        object.insert(key, lua_to_json(value, depth + 1)?);
                    }
                    mlua::Value::Integer(key) if key > 0 => {
                        if table_kind.is_some_and(|previous| previous != "array") {
                            return Err(
                                "Lua mod state cannot mix object and array keys".to_string()
                            );
                        }
                        table_kind = Some("array");
                        array.insert(key as usize, lua_to_json(value, depth + 1)?);
                    }
                    _ => {
                        return Err(
                            "Lua mod state table keys must be strings or positive integers"
                                .to_string(),
                        );
                    }
                }
                if object.len() + array.len() > 4096 {
                    return Err("Lua mod state exceeds 4096 fields".to_string());
                }
            }
            if table_kind == Some("array") {
                if array.keys().copied().ne(1..=array.len()) {
                    return Err("Lua mod state array indices must be contiguous from 1".to_string());
                }
                Ok(Value::Array(array.into_values().collect()))
            } else {
                Ok(Value::Object(object))
            }
        }
        _ => Err("Lua mod state must contain only JSON values in an object".to_string()),
    }
}

fn validate_effects(
    mut effects: Vec<Effect>,
    nodes: &[NodeView],
    routes: &[RouteView],
    zones: &[ZoneView],
) -> Result<Vec<Effect>, String> {
    if effects.len() > MAX_EFFECTS {
        return Err(format!("Lua mod returned more than {MAX_EFFECTS} effects"));
    }
    let mut pending_deposits = 0;
    let mut adjusted_pollution_zones = std::collections::BTreeSet::new();
    let mut adjusted_thaw_zones = std::collections::BTreeSet::new();
    for effect in &effects {
        if !matches!(
            effect.kind.as_str(),
            "set_node_regen_rate"
                | "set_node_quantity"
                | "set_node_quality"
                | "set_route_open"
                | "add_resource_deposit"
                | "adjust_zone_pollution"
                | "adjust_zone_thaw"
        ) {
            return Err(format!(
                "Lua mod requested unknown effect {:?}",
                effect.kind
            ));
        }
        match effect.kind.as_str() {
            "set_node_regen_rate" => {
                validate_node_target(effect, nodes)?;
                if effect.quantity.is_some()
                    || effect.quality.is_some()
                    || effect.zone_id.is_some()
                    || effect.resource.is_some()
                    || effect.pollution_delta.is_some()
                    || effect.thaw_delta.is_some()
                {
                    return Err(
                        "Lua mod regen-rate effect cannot include quantity or quality".to_string(),
                    );
                }
                let Some(regen_rate) = effect.regen_rate else {
                    return Err("Lua mod regen-rate effect is missing regen_rate".to_string());
                };
                if !regen_rate.is_finite() || !(0.0..=MAX_REGEN_RATE).contains(&regen_rate) {
                    return Err(format!(
                        "Lua mod requested invalid node regen rate {regen_rate}"
                    ));
                }
            }
            "set_node_quantity" => {
                let node_id = validate_node_target(effect, nodes)?;
                let node = nodes.iter().find(|node| node.id == node_id).unwrap();
                if effect.regen_rate.is_some()
                    || effect.quality.is_some()
                    || effect.zone_id.is_some()
                    || effect.resource.is_some()
                    || effect.pollution_delta.is_some()
                    || effect.thaw_delta.is_some()
                {
                    return Err(
                        "Lua mod quantity effect cannot include regen_rate or quality".to_string(),
                    );
                }
                let Some(current) = effect.quantity else {
                    return Err("Lua mod quantity effect is missing quantity".to_string());
                };
                if !current.is_finite() || !(0.0..=node.max).contains(&current) {
                    return Err(format!(
                        "Lua mod requested invalid node quantity {current} for node {node_id} with maximum {}",
                        node.max
                    ));
                }
            }
            "set_node_quality" => {
                let node_id = validate_node_target(effect, nodes)?;
                if effect.regen_rate.is_some()
                    || effect.quantity.is_some()
                    || effect.zone_id.is_some()
                    || effect.resource.is_some()
                    || effect.pollution_delta.is_some()
                    || effect.thaw_delta.is_some()
                {
                    return Err(
                        "Lua mod quality effect cannot include regen_rate or quantity".to_string(),
                    );
                }
                let Some(quality) = effect.quality else {
                    return Err("Lua mod quality effect is missing quality".to_string());
                };
                if !quality.is_finite() || !(0.0..=1.0).contains(&quality) {
                    return Err(format!(
                        "Lua mod requested invalid node quality {quality} for node {node_id}"
                    ));
                }
            }
            "set_route_open" => {
                if effect.node_id.is_some()
                    || effect.regen_rate.is_some()
                    || effect.quantity.is_some()
                    || effect.quality.is_some()
                    || effect.zone_id.is_some()
                    || effect.resource.is_some()
                    || effect.pollution_delta.is_some()
                    || effect.thaw_delta.is_some()
                {
                    return Err("Lua mod route effect cannot include node fields".to_string());
                }
                let route_id = effect
                    .route_id
                    .ok_or_else(|| "Lua mod route effect is missing route_id".to_string())?;
                if !routes.iter().any(|route| route.id == route_id) {
                    return Err(format!(
                        "Lua mod effect references unknown route {route_id}"
                    ));
                }
                if effect.open.is_none() {
                    return Err("Lua mod route effect is missing open".to_string());
                }
            }
            "add_resource_deposit" => {
                if effect.node_id.is_some()
                    || effect.route_id.is_some()
                    || effect.open.is_some()
                    || effect.pollution_delta.is_some()
                    || effect.thaw_delta.is_some()
                {
                    return Err(
                        "Lua mod deposit effect cannot include node or route fields".to_string()
                    );
                }
                let zone_id = effect
                    .zone_id
                    .ok_or_else(|| "Lua mod deposit effect is missing zone_id".to_string())?;
                if !zones.iter().any(|zone| zone.id == zone_id) {
                    return Err(format!("Lua mod deposit references unknown zone {zone_id}"));
                }
                match effect.resource.as_deref() {
                    Some(resource)
                        if crate::content_registry::builtin()
                            .expect("validated content registry available while running Lua mods")
                            .resource_type_for_id(resource)
                            .is_some() => {}
                    Some(resource) => {
                        return Err(format!(
                            "Lua mod deposit requested unknown resource or a resource that is not raw: {resource:?}"
                        ));
                    }
                    None => return Err("Lua mod deposit effect is missing resource".to_string()),
                }
                let quantity = effect
                    .quantity
                    .ok_or_else(|| "Lua mod deposit effect is missing quantity".to_string())?;
                if !quantity.is_finite() || quantity <= 0.0 || quantity > MAX_DEPOSIT_QUANTITY {
                    return Err(format!(
                        "Lua mod requested invalid deposit quantity {quantity}"
                    ));
                }
                let quality = effect
                    .quality
                    .ok_or_else(|| "Lua mod deposit effect is missing quality".to_string())?;
                if !quality.is_finite() || !(0.0..=1.0).contains(&quality) {
                    return Err(format!(
                        "Lua mod requested invalid deposit quality {quality}"
                    ));
                }
                let regen_rate = effect
                    .regen_rate
                    .ok_or_else(|| "Lua mod deposit effect is missing regen_rate".to_string())?;
                if !regen_rate.is_finite() || !(0.0..=MAX_REGEN_RATE).contains(&regen_rate) {
                    return Err(format!(
                        "Lua mod requested invalid deposit regen rate {regen_rate}"
                    ));
                }
                pending_deposits += 1;
                if nodes.len() + pending_deposits > MAX_NODES {
                    return Err(format!(
                        "Lua mod deposits exceed the {MAX_NODES}-node world limit"
                    ));
                }
            }
            "adjust_zone_pollution" => {
                if effect.node_id.is_some()
                    || effect.route_id.is_some()
                    || effect.regen_rate.is_some()
                    || effect.quantity.is_some()
                    || effect.quality.is_some()
                    || effect.open.is_some()
                    || effect.resource.is_some()
                    || effect.thaw_delta.is_some()
                {
                    return Err(
                        "Lua pollution effect cannot include node, route, or deposit fields"
                            .to_string(),
                    );
                }
                let zone_id = effect
                    .zone_id
                    .ok_or_else(|| "Lua pollution effect is missing zone_id".to_string())?;
                let zone = zones
                    .iter()
                    .find(|zone| zone.id == zone_id)
                    .ok_or_else(|| {
                        format!("Lua pollution effect references unknown zone {zone_id}")
                    })?;
                if zone.pollution.is_none() {
                    return Err(
                        "Lua pollution effect requires extraction_pollution_per_gather".to_string(),
                    );
                }
                let delta = effect
                    .pollution_delta
                    .ok_or_else(|| "Lua pollution effect is missing pollution_delta".to_string())?;
                if !delta.is_finite() || delta == 0.0 || delta.abs() > MAX_POLLUTION_CHANGE {
                    return Err(format!(
                        "Lua mod requested pollution change {delta}; each change must be nonzero and at most {MAX_POLLUTION_CHANGE} in magnitude"
                    ));
                }
                if !adjusted_pollution_zones.insert(zone_id) {
                    return Err(format!(
                        "Lua mod returned more than one pollution adjustment for zone {zone_id}"
                    ));
                }
            }
            "adjust_zone_thaw" => {
                if effect.node_id.is_some()
                    || effect.route_id.is_some()
                    || effect.regen_rate.is_some()
                    || effect.quantity.is_some()
                    || effect.quality.is_some()
                    || effect.open.is_some()
                    || effect.resource.is_some()
                    || effect.pollution_delta.is_some()
                {
                    return Err(
                        "Lua thaw effect cannot include node, route, deposit, or pollution fields"
                            .to_string(),
                    );
                }
                let zone_id = effect
                    .zone_id
                    .ok_or_else(|| "Lua thaw effect is missing zone_id".to_string())?;
                if !zones.iter().any(|zone| zone.id == zone_id) {
                    return Err(format!("Lua thaw effect references unknown zone {zone_id}"));
                }
                let delta = effect
                    .thaw_delta
                    .ok_or_else(|| "Lua thaw effect is missing thaw_delta".to_string())?;
                if !delta.is_finite() || delta == 0.0 || delta.abs() > MAX_THAW_CHANGE {
                    return Err(format!(
                        "Lua mod requested thaw change {delta}; each change must be nonzero and at most {MAX_THAW_CHANGE} in magnitude"
                    ));
                }
                if !adjusted_thaw_zones.insert(zone_id) {
                    return Err(format!(
                        "Lua mod returned more than one thaw adjustment for zone {zone_id}"
                    ));
                }
            }
            kind => return Err(format!("Lua mod requested unknown effect {kind:?}")),
        }
    }
    effects.sort_by(|left, right| {
        (
            left.node_id,
            left.route_id,
            left.zone_id,
            left.resource.as_deref(),
            left.quantity.map(f32::to_bits),
            left.quality.map(f32::to_bits),
            left.regen_rate.map(f32::to_bits),
            left.open,
            left.pollution_delta.map(f32::to_bits),
            left.thaw_delta.map(f32::to_bits),
            left.kind.as_str(),
        )
            .cmp(&(
                right.node_id,
                right.route_id,
                right.zone_id,
                right.resource.as_deref(),
                right.quantity.map(f32::to_bits),
                right.quality.map(f32::to_bits),
                right.regen_rate.map(f32::to_bits),
                right.open,
                right.pollution_delta.map(f32::to_bits),
                right.thaw_delta.map(f32::to_bits),
                right.kind.as_str(),
            ))
    });
    Ok(effects)
}

fn validate_node_target(effect: &Effect, nodes: &[NodeView]) -> Result<u32, String> {
    if effect.route_id.is_some() || effect.open.is_some() {
        return Err("Lua mod node effect cannot include route fields".to_string());
    }
    let node_id = effect
        .node_id
        .ok_or_else(|| "Lua mod node effect is missing node_id".to_string())?;
    if !nodes.iter().any(|node| node.id == node_id) {
        return Err(format!("Lua mod effect references unknown node {node_id}"));
    }
    Ok(node_id)
}

/// Apply user-authored world rules before the built-in resource and thaw ticks.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn tick_lua_mod(
    mut commands: Commands,
    runtime: Option<ResMut<LuaModRuntime>>,
    clock: Res<SimClock>,
    mut next_id: ResMut<NextEntityId>,
    mut nodes: Query<
        (
            &ResourceNodeId,
            &ResourceNodeType,
            &CurrentZone,
            &mut ResourceQuantity,
            &mut ResourceQuality,
            &Accessible,
        ),
        With<RequiresThawLevel>,
    >,
    routes: Query<(&RouteId, &RouteEndpoints, &Traversable, &Terrain), With<RouteId>>,
    mut zones: Query<(&ZoneId, &Position, &mut crate::ecs::components::ThawState)>,
    interaction_state: Option<Res<InteractionState>>,
    mut pollution: Option<ResMut<crate::ecs::resources::ExtractionPollution>>,
    tech_state: Option<Res<crate::tech_tree::TechState>>,
) {
    let Some(mut runtime) = runtime else {
        return;
    };
    let mut views = Vec::new();
    for (id, resource, zone, quantity, quality, accessible) in &mut nodes {
        if views.len() == MAX_NODES {
            panic!("Lua mod world exceeds the {MAX_NODES}-node read limit");
        }
        views.push(NodeView {
            id: id.0,
            resource: crate::content_registry::builtin()
                .expect("content registry validated at episode loading")
                .resource_id(&resource.0)
                .unwrap_or("unknown")
                .to_string(),
            zone: zone.0.0,
            current: quantity.current,
            max: quantity.max,
            quality: quality.0,
            regen_rate: quantity.regen_rate,
            accessible: accessible.0,
        });
    }
    views.sort_by_key(|node| node.id);
    let mut route_views = Vec::new();
    for (id, endpoints, traversable, terrain) in &routes {
        if route_views.len() == MAX_ROUTES {
            panic!("Lua mod world exceeds the {MAX_ROUTES}-route read limit");
        }
        route_views.push(RouteView {
            id: id.0,
            zone_a: endpoints.0.0,
            zone_b: endpoints.1.0,
            traversable: runtime.route_traversable(id.0, traversable.0),
            terrain: terrain.as_str(),
        });
    }
    route_views.sort_by_key(|route| route.id);
    let mut zone_data = std::collections::BTreeMap::new();
    for (zone_id, position, thaw) in &mut zones {
        zone_data.insert(zone_id.0, (position.0, thaw.level));
    }
    let zone_ids: Vec<_> = zone_data.keys().copied().collect();
    let zone_views: Vec<_> = zone_ids
        .iter()
        .map(|&id| ZoneView {
            id,
            thaw_level: zone_data[&id].1,
            pollution: pollution.as_deref().map(|state| state.level(id)),
        })
        .collect();
    let researched: Vec<String> = tech_state
        .as_ref()
        .map(|state| state.unlocked.iter().cloned().collect())
        .unwrap_or_default();
    let effects = runtime
        .call_tick_with_controls(
            clock.tick,
            &views,
            &route_views,
            &zone_views,
            &researched,
            &interaction_state
                .as_deref()
                .map(|state| state.used_controls.iter().copied().collect::<Vec<_>>())
                .unwrap_or_default(),
        )
        .unwrap_or_else(|error| panic!("{error}"));
    let registry = crate::content_registry::builtin()
        .expect("validated content registry available while applying Lua effects");
    let mut by_id = std::collections::BTreeMap::new();
    for (id, _, _, quantity, quality, _) in &mut nodes {
        by_id.insert(id.0, (quantity, quality));
    }
    for effect in effects {
        match effect.kind.as_str() {
            "set_route_open" => {
                runtime
                    .state
                    .route_gates
                    .insert(effect.route_id.unwrap(), effect.open.unwrap());
            }
            "adjust_zone_pollution" => {
                pollution
                    .as_deref_mut()
                    .expect("Lua pollution effects were validated against enabled state")
                    .change(effect.zone_id.unwrap(), effect.pollution_delta.unwrap());
            }
            "adjust_zone_thaw" => {
                let zone_id = effect.zone_id.unwrap();
                let delta = effect.thaw_delta.unwrap();
                let (_, _, mut thaw) = zones
                    .iter_mut()
                    .find(|(id, _, _)| id.0 == zone_id)
                    .expect("thaw effect references were checked against the same zone view");
                thaw.level = (thaw.level + delta).clamp(0.0, 1.0);
            }
            "set_node_regen_rate" | "set_node_quantity" | "set_node_quality" => {
                let Some((quantity, quality)) = by_id.get_mut(&effect.node_id.unwrap()) else {
                    unreachable!("effect references were checked against the same node view");
                };
                match effect.kind.as_str() {
                    "set_node_regen_rate" => quantity.regen_rate = effect.regen_rate.unwrap(),
                    "set_node_quantity" => quantity.current = effect.quantity.unwrap(),
                    "set_node_quality" => quality.0 = effect.quality.unwrap(),
                    _ => unreachable!("node effect kind was validated before application"),
                }
            }
            "add_resource_deposit" => {
                let zone_id = effect.zone_id.unwrap();
                let position = zone_data[&zone_id].0;
                let resource_type = registry
                    .resource_type_for_id(effect.resource.as_deref().unwrap())
                    .expect("deposit resource was validated before application");
                let quantity = effect.quantity.unwrap();
                let node_id = next_id.allocate();
                commands.spawn(crate::ecs::bundles::ResourceNodeBundle {
                    node_id: ResourceNodeId(node_id),
                    position: Position(position),
                    current_zone: CurrentZone(ZoneId(zone_id)),
                    resource_type: ResourceNodeType(resource_type),
                    quantity: ResourceQuantity {
                        current: quantity,
                        max: quantity,
                        regen_rate: effect.regen_rate.unwrap(),
                        recovery_pulse: None,
                        seasonal_regrowth: None,
                        weather_regrowth_multiplier: None,
                        vein_shedding: None,
                    },
                    quality: ResourceQuality(effect.quality.unwrap()),
                    accessible: Accessible(true),
                    requires_thaw: RequiresThawLevel(0.0),
                    degrade_at: DegradeAtThawLevel(None),
                    harvest_noise: NodeHarvestNoise(2.0),
                });
            }
            _ => unreachable!("effect kind was validated before application"),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const SCRIPT: &str = include_str!("../content/lua_xenoflora_regrowth.lua");

    fn zone_views(ids: &[u32], pollution: Option<f32>) -> Vec<ZoneView> {
        ids.iter()
            .map(|&id| ZoneView {
                id,
                thaw_level: 0.4,
                pollution,
            })
            .collect()
    }

    #[test]
    fn lua_receives_committed_research_ids_after_the_route_input() {
        let script = r#"function tick(tick, nodes, state, routes, researched)
            if researched[1] ~= "power_focus" or researched[2] ~= "survey" then
                error("research IDs were missing or out of order")
            end
            return {}, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        let researched = vec!["power_focus".to_string(), "survey".to_string()];
        runtime
            .call_tick(1, &[], &[], &[], &researched)
            .expect("Lua should receive the research list after routes");
    }

    #[test]
    fn lua_can_adjust_enabled_pollution_by_a_bounded_amount() {
        let script = r#"function tick(tick, nodes, state, routes, researched, zones)
            if zones[1].id ~= 4 or zones[1].pollution < 0.59
                or zones[1].pollution > 0.61 then
                error("zone pollution view was missing")
            end
            return {{kind="adjust_zone_pollution", zone_id=4,
                pollution_delta=-0.2}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        let effects = runtime
            .call_tick(1, &[], &[], &zone_views(&[4], Some(0.6)), &[])
            .unwrap();
        assert_eq!(effects[0].kind, "adjust_zone_pollution");
        assert_eq!(effects[0].zone_id, Some(4));
        assert_eq!(effects[0].pollution_delta, Some(-0.2));

        let script = r#"function tick(tick, nodes, state, routes, researched, zones)
            if zones[1].pollution ~= nil then error("clean-zone pollution must be absent") end
            return {}, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        runtime
            .call_tick(1, &[], &[], &zone_views(&[4], None), &[])
            .unwrap();

        for (effect, zones, expected) in [
            (
                r#"{kind="adjust_zone_pollution", zone_id=9, pollution_delta=0.1}"#,
                zone_views(&[4], Some(0.6)),
                "unknown zone 9",
            ),
            (
                r#"{kind="adjust_zone_pollution", zone_id=4, pollution_delta=0.1}"#,
                zone_views(&[4], None),
                "requires extraction_pollution_per_gather",
            ),
            (
                r#"{kind="adjust_zone_pollution", zone_id=4, pollution_delta=0.3}"#,
                zone_views(&[4], Some(0.6)),
                "at most 0.25",
            ),
            (
                r#"{kind="adjust_zone_pollution", zone_id=4, pollution_delta=0}"#,
                zone_views(&[4], Some(0.6)),
                "must be nonzero",
            ),
        ] {
            let script =
                format!("function tick(tick, nodes, state) return {{{effect}}}, state end");
            let mut runtime = LuaModRuntime::new(&script).unwrap();
            let error = runtime.call_tick(1, &[], &[], &zones, &[]).unwrap_err();
            assert!(error.contains(expected), "{error}");
        }

        let duplicate = r#"function tick(tick, nodes, state)
            return {
                {kind="adjust_zone_pollution", zone_id=4, pollution_delta=0.1},
                {kind="adjust_zone_pollution", zone_id=4, pollution_delta=-0.1}
            }, state
        end"#;
        let mut runtime = LuaModRuntime::new(duplicate).unwrap();
        let error = runtime
            .call_tick(1, &[], &[], &zone_views(&[4], Some(0.6)), &[])
            .unwrap_err();
        assert!(error.contains("more than one pollution adjustment"));
    }

    #[test]
    fn lua_can_adjust_existing_zone_thaw_by_a_bounded_amount() {
        let script = r#"function tick(tick, nodes, state, routes, researched, zones)
            if zones[1].id ~= 4 or zones[1].thaw_level < 0.39
                or zones[1].thaw_level > 0.41 then
                error("zone thaw view was missing")
            end
            return {{kind="adjust_zone_thaw", zone_id=4, thaw_delta=0.2}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        let effects = runtime
            .call_tick(1, &[], &[], &zone_views(&[4], Some(0.6)), &[])
            .unwrap();
        assert_eq!(effects[0].kind, "adjust_zone_thaw");
        assert_eq!(effects[0].zone_id, Some(4));
        assert_eq!(effects[0].thaw_delta, Some(0.2));

        for (effect, zones, expected) in [
            (
                r#"{kind="adjust_zone_thaw", zone_id=9, thaw_delta=0.1}"#,
                zone_views(&[4], None),
                "unknown zone 9",
            ),
            (
                r#"{kind="adjust_zone_thaw", zone_id=4}"#,
                zone_views(&[4], None),
                "missing thaw_delta",
            ),
            (
                r#"{kind="adjust_zone_thaw", zone_id=4, thaw_delta=0.3}"#,
                zone_views(&[4], None),
                "at most 0.25",
            ),
            (
                r#"{kind="adjust_zone_thaw", zone_id=4, thaw_delta=0}"#,
                zone_views(&[4], None),
                "must be nonzero",
            ),
        ] {
            let script =
                format!("function tick(tick, nodes, state) return {{{effect}}}, state end");
            let mut runtime = LuaModRuntime::new(&script).unwrap();
            let error = runtime.call_tick(1, &[], &[], &zones, &[]).unwrap_err();
            assert!(error.contains(expected), "{error}");
        }

        let duplicate = r#"function tick(tick, nodes, state)
            return {
                {kind="adjust_zone_thaw", zone_id=4, thaw_delta=0.1},
                {kind="adjust_zone_thaw", zone_id=4, thaw_delta=-0.1}
            }, state
        end"#;
        let mut runtime = LuaModRuntime::new(duplicate).unwrap();
        let error = runtime
            .call_tick(1, &[], &[], &zone_views(&[4], None), &[])
            .unwrap_err();
        assert!(error.contains("more than one thaw adjustment"));
    }

    #[test]
    fn research_thaw_example_waits_for_a_committed_focus_and_selects_its_zone() {
        let script = include_str!("../content/lua_research_thaw.lua");
        let zones = [
            ZoneView {
                id: 5,
                thaw_level: 0.0,
                pollution: None,
            },
            ZoneView {
                id: 6,
                thaw_level: 0.0,
                pollution: None,
            },
        ];
        let mut runtime = LuaModRuntime::new(script).unwrap();
        let no_research = runtime.call_tick(1, &[], &[], &zones, &[]).unwrap();
        assert!(no_research.is_empty());

        let thermal = runtime
            .call_tick(2, &[], &[], &zones, &["thermal_focus".to_string()])
            .unwrap();
        assert_eq!(thermal.len(), 1);
        assert_eq!(thermal[0].zone_id, Some(5));

        let power = runtime
            .call_tick(3, &[], &[], &zones, &["power_focus".to_string()])
            .unwrap();
        assert_eq!(power.len(), 1);
        assert_eq!(power[0].zone_id, Some(6));
    }

    #[test]
    fn lua_returns_a_typed_resource_effect_and_persisted_state() {
        let mut runtime = LuaModRuntime::new(SCRIPT).unwrap();
        let nodes = [NodeView {
            id: 3,
            resource: "xenoflora_sample".into(),
            zone: 1,
            current: 2.0,
            max: 10.0,
            quality: 0.7,
            regen_rate: 0.5,
            accessible: true,
        }];
        let effects = runtime.call_tick(1, &nodes, &[], &[], &[]).unwrap();
        assert_eq!(effects.len(), 1);
        assert_eq!(effects[0].kind, "set_node_regen_rate");
        assert_eq!(effects[0].node_id, Some(3));
        assert_eq!(effects[0].regen_rate, Some(2.0));
        assert_eq!(runtime.state.continuation["ticks"], 1);
    }

    #[test]
    fn lua_instruction_budget_and_effect_validation_are_enforced() {
        let looping = "function tick(tick, nodes, state) while true do end end";
        let mut runtime = LuaModRuntime::new(looping).unwrap();
        assert!(
            runtime
                .call_tick(1, &[], &[], &[], &[])
                .unwrap_err()
                .contains("instruction limit")
        );

        let invalid = r#"function tick(tick, nodes, state)
            return {{kind="unknown", node_id=1, regen_rate=1}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(invalid).unwrap();
        let err = runtime.call_tick(1, &[], &[], &[], &[]).unwrap_err();
        assert!(err.contains("unknown effect"));

        let unknown_node = r#"function tick(tick, nodes, state)
            return {{kind="set_node_regen_rate", node_id=7, regen_rate=1}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(unknown_node).unwrap();
        let err = runtime.call_tick(1, &[], &[], &[], &[]).unwrap_err();
        assert!(err.contains("unknown node 7"));

        let invalid_rate = r#"function tick(tick, nodes, state)
            return {{kind="set_node_regen_rate", node_id=1, regen_rate=101}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(invalid_rate).unwrap();
        let nodes = [NodeView {
            id: 1,
            resource: "cryo_crystal".into(),
            zone: 0,
            current: 1.0,
            max: 10.0,
            quality: 0.8,
            regen_rate: 0.0,
            accessible: true,
        }];
        let err = runtime.call_tick(1, &nodes, &[], &[], &[]).unwrap_err();
        assert!(err.contains("invalid node regen rate"));
    }

    #[test]
    fn lua_quantity_effects_are_bounded_to_existing_nodes_and_sorted() {
        let nodes = [
            NodeView {
                id: 9,
                resource: "cryo_crystal".into(),
                zone: 0,
                current: 1.0,
                max: 3.0,
                quality: 0.8,
                regen_rate: 0.0,
                accessible: true,
            },
            NodeView {
                id: 2,
                resource: "xenoflora_sample".into(),
                zone: 1,
                current: 2.0,
                max: 10.0,
                quality: 0.7,
                regen_rate: 0.0,
                accessible: true,
            },
        ];
        let script = r#"function tick(tick, nodes, state)
            return {
                {kind="set_node_quantity", node_id=9, quantity=0},
                {kind="set_node_quantity", node_id=2, quantity=10}
            }, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        let effects = runtime.call_tick(1, &nodes, &[], &[], &[]).unwrap();
        assert_eq!(effects[0].node_id, Some(2));
        assert_eq!(effects[0].quantity, Some(10.0));
        assert_eq!(effects[1].node_id, Some(9));
        assert_eq!(effects[1].quantity, Some(0.0));

        for invalid_quantity in ["-0.1", "10.1", "0/0", "1/0"] {
            let script = format!(
                "function tick(tick, nodes, state) return {{{{kind=\"set_node_quantity\", node_id=2, quantity={invalid_quantity}}}}}, state end"
            );
            let mut runtime = LuaModRuntime::new(&script).unwrap();
            let error = runtime.call_tick(1, &nodes, &[], &[], &[]).unwrap_err();
            assert!(
                error.contains("invalid node quantity"),
                "{invalid_quantity}: {error}"
            );
        }

        let unknown_node = r#"function tick(tick, nodes, state)
            return {{kind="set_node_quantity", node_id=77, quantity=1}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(unknown_node).unwrap();
        assert!(
            runtime
                .call_tick(1, &nodes, &[], &[], &[])
                .unwrap_err()
                .contains("unknown node 77")
        );
    }

    #[test]
    fn lua_quantity_effect_rejects_missing_or_conflicting_values() {
        for effect in [
            r#"{kind="set_node_quantity", node_id=1}"#,
            r#"{kind="set_node_quantity", node_id=1, quantity=1, regen_rate=1}"#,
        ] {
            let script =
                format!("function tick(tick, nodes, state) return {{{effect}}}, state end");
            let mut runtime = LuaModRuntime::new(&script).unwrap();
            let nodes = [NodeView {
                id: 1,
                resource: "cryo_crystal".into(),
                zone: 0,
                current: 1.0,
                max: 2.0,
                quality: 0.5,
                regen_rate: 0.0,
                accessible: true,
            }];
            assert!(runtime.call_tick(1, &nodes, &[], &[], &[]).is_err());
        }
    }

    #[test]
    fn lua_quality_effect_is_bounded_to_resource_grade_range() {
        let nodes = [NodeView {
            id: 4,
            resource: "cryo_crystal".into(),
            zone: 0,
            current: 5.0,
            max: 10.0,
            quality: 0.3,
            regen_rate: 0.0,
            accessible: true,
        }];
        let script = r#"function tick(tick, nodes, state)
            return {{kind="set_node_quality", node_id=4, quality=1}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        let effects = runtime.call_tick(1, &nodes, &[], &[], &[]).unwrap();
        assert_eq!(effects[0].kind, "set_node_quality");
        assert_eq!(effects[0].quality, Some(1.0));

        for invalid_quality in ["-0.1", "1.1", "0/0", "1/0"] {
            let script = format!(
                "function tick(tick, nodes, state) return {{{{kind=\"set_node_quality\", node_id=4, quality={invalid_quality}}}}}, state end"
            );
            let mut runtime = LuaModRuntime::new(&script).unwrap();
            let error = runtime.call_tick(1, &nodes, &[], &[], &[]).unwrap_err();
            assert!(
                error.contains("invalid node quality"),
                "{invalid_quality}: {error}"
            );
        }
    }

    #[test]
    fn lua_can_add_a_bounded_deposit_in_an_existing_zone() {
        let script = r#"function tick(tick, nodes, state)
            if tick == 3 then
                return {{kind="add_resource_deposit", zone_id=2,
                    resource="cryo_crystal", quantity=12, quality=0.8,
                    regen_rate=0.25}}, state
            end
            return {}, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        assert!(
            runtime
                .call_tick(2, &[], &[], &zone_views(&[1, 2], None), &[])
                .unwrap()
                .is_empty()
        );
        let effects = runtime
            .call_tick(3, &[], &[], &zone_views(&[1, 2], None), &[])
            .unwrap();
        assert_eq!(effects.len(), 1);
        assert_eq!(effects[0].kind, "add_resource_deposit");
        assert_eq!(effects[0].zone_id, Some(2));
        assert_eq!(effects[0].resource.as_deref(), Some("cryo_crystal"));
        assert_eq!(effects[0].quantity, Some(12.0));
        assert_eq!(effects[0].quality, Some(0.8));
        assert_eq!(effects[0].regen_rate, Some(0.25));

        for (effect, expected_error) in [
            (
                r#"{kind="add_resource_deposit", zone_id=99, resource="cryo_crystal", quantity=2, quality=0.5, regen_rate=0}"#,
                "unknown zone 99",
            ),
            (
                r#"{kind="add_resource_deposit", zone_id=2, resource="new_resource", quantity=2, quality=0.5, regen_rate=0}"#,
                "unknown resource",
            ),
            (
                r#"{kind="add_resource_deposit", zone_id=2, resource="cryo_crystal", quantity=101, quality=0.5, regen_rate=0}"#,
                "invalid deposit quantity",
            ),
            (
                r#"{kind="add_resource_deposit", zone_id=2, resource="cryo_crystal", quantity=0, quality=0.5, regen_rate=0}"#,
                "invalid deposit quantity",
            ),
            (
                r#"{kind="add_resource_deposit", zone_id=2, resource="cryo_crystal", quantity=1/0, quality=0.5, regen_rate=0}"#,
                "invalid deposit quantity",
            ),
            (
                r#"{kind="add_resource_deposit", zone_id=2, resource="cryo_crystal", quantity=2, quality=1/0, regen_rate=0}"#,
                "invalid deposit quality",
            ),
            (
                r#"{kind="add_resource_deposit", zone_id=2, resource="cryo_crystal", quantity=2, quality=0.5, regen_rate=101}"#,
                "invalid deposit regen rate",
            ),
            (
                r#"{kind="add_resource_deposit", zone_id=2, resource="cryo_crystal", quantity=2, quality=0.5, regen_rate=1/0}"#,
                "invalid deposit regen rate",
            ),
            (
                r#"{kind="add_resource_deposit", zone_id=2, resource="cryo_crystal", quantity=2, quality=0.5, regen_rate=0, node_id=1}"#,
                "cannot include node or route fields",
            ),
        ] {
            let source =
                format!("function tick(tick, nodes, state) return {{{effect}}}, state end");
            let mut runtime = LuaModRuntime::new(source.as_str()).unwrap();
            let error = runtime
                .call_tick(1, &[], &[], &zone_views(&[1, 2], None), &[])
                .unwrap_err();
            assert!(error.contains(expected_error), "{error}");
        }

        let source = r#"function tick(tick, nodes, state)
            return {{kind="add_resource_deposit", zone_id=1,
                resource="cryo_crystal", quantity=1, quality=0.5,
                regen_rate=0}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(source).unwrap();
        let existing_nodes = (0..MAX_NODES)
            .map(|id| NodeView {
                id: id as u32,
                resource: "cryo_crystal".into(),
                zone: 1,
                current: 1.0,
                max: 1.0,
                quality: 0.5,
                regen_rate: 0.0,
                accessible: true,
            })
            .collect::<Vec<_>>();
        assert!(
            runtime
                .call_tick(1, &existing_nodes, &[], &zone_views(&[1, 2], None), &[])
                .unwrap_err()
                .contains("node world limit")
        );
    }

    #[test]
    fn lua_route_gates_are_bounded_and_cannot_reopen_a_world_closed_route() {
        let routes = [RouteView {
            id: 12,
            zone_a: 1,
            zone_b: 2,
            traversable: true,
            terrain: "frozen",
        }];
        let script = r#"function tick(tick, nodes, state, routes)
            return {{kind="set_route_open", route_id=12, open=true}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        let effects = runtime.call_tick(1, &[], &routes, &[], &[]).unwrap();
        assert_eq!(effects[0].route_id, Some(12));
        assert_eq!(effects[0].open, Some(true));
        runtime.state.route_gates.insert(12, true);
        assert!(runtime.route_traversable(12, true));
        assert!(!runtime.route_traversable(12, false));

        let unknown_route = r#"function tick(tick, nodes, state)
            return {{kind="set_route_open", route_id=13, open=false}}, state
        end"#;
        let mut runtime = LuaModRuntime::new(unknown_route).unwrap();
        assert!(
            runtime
                .call_tick(1, &[], &routes, &[], &[])
                .unwrap_err()
                .contains("unknown route 13")
        );

        for effect in [
            r#"{kind="set_route_open", route_id=12}"#,
            r#"{kind="set_route_open", route_id=12, open=false, quantity=3}"#,
        ] {
            let script =
                format!("function tick(tick, nodes, state) return {{{effect}}}, state end");
            let mut runtime = LuaModRuntime::new(&script).unwrap();
            assert!(runtime.call_tick(1, &[], &routes, &[], &[]).is_err());
        }
    }

    #[test]
    fn lua_rules_can_react_once_to_a_used_control() {
        let route = RouteView {
            id: 12,
            zone_a: 1,
            zone_b: 2,
            traversable: true,
            terrain: "frozen",
        };
        let script = r#"function tick(tick, nodes, state, routes, researched, zones, used_controls)
            state = state or {}
            local effects = {}
            if not state.gate_released then
                for _, interaction_id in ipairs(used_controls) do
                    if interaction_id == 7 then
                        table.insert(effects, {
                            kind="set_route_open", route_id=12, open=true
                        })
                        state.gate_released = true
                    end
                end
            end
            return effects, state
        end"#;
        let mut runtime = LuaModRuntime::new(script).unwrap();
        assert!(
            runtime
                .call_tick_with_controls(1, &[], std::slice::from_ref(&route), &[], &[], &[])
                .unwrap()
                .is_empty()
        );
        let effects = runtime
            .call_tick_with_controls(2, &[], std::slice::from_ref(&route), &[], &[], &[7])
            .unwrap();
        assert_eq!(effects.len(), 1);
        assert_eq!(effects[0].kind, "set_route_open");
        assert_eq!(effects[0].route_id, Some(12));
        assert!(
            runtime.state.continuation["gate_released"]
                .as_bool()
                .unwrap()
        );
        assert!(
            runtime
                .call_tick_with_controls(3, &[], std::slice::from_ref(&route), &[], &[], &[7])
                .unwrap()
                .is_empty(),
            "the continuation prevents the cumulative used-control list from firing twice"
        );
    }
}
