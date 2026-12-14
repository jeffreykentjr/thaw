//! Snapshot and restore of the whole simulated world.
//!
//! `save_world` reads every world entity and every world-state resource into
//! a `WorldSnapshot`; `load_world` replaces the world with one. Both take the
//! `World` exclusively and run between ticks.
//!
//! A restored world must run the next ticks exactly as the saved one would
//! have, so besides the values it keeps two orders that the systems depend on:
//!
//! - **Row order inside each archetype.** Queries visit entities in table row
//!   order, and some systems break ties or draw random numbers in that order.
//!   Entities are saved in row order and respawned in the same order.
//! - **The order in which archetypes were created.** A query visits the
//!   tables it matches in the order they were created. An agent with an
//!   action in progress lives in a different archetype from one without, and
//!   an archetype that is empty at the snapshot can fill up later. So the
//!   snapshot lists every world archetype in creation order, empty ones
//!   included, and `load_world` creates the missing ones in that order. In a
//!   fresh process that reproduces the order exactly. In a process that has
//!   already created archetypes the snapshot did not have, the order may not
//!   be reproducible, and `load_world` refuses. A query's order also depends
//!   on when it matched each archetype, so `load_world` first initializes
//!   the tick systems, as the saving process did before its first tick.
//!   Archetypes that the restore creates and that one query matches are
//!   still matched in one pass (in hash order), which reproduces the saving
//!   process only if it also matched them together. So the systems create
//!   the fauna shapes together and the structure shapes together (see
//!   `create_family`); agents with and without an action are not affected,
//!   since a spawned world always has agents.
//!
//! Entities are grouped by shape (the set of components on them), each shape
//! one of the spawn bundles, optionally with the one component the systems
//! add later. An entity whose component set is not one of these shapes makes
//! `save_world` fail, so a new component cannot be skipped silently.
//!
//! Two components hold an `Entity`: `OngoingAction::target_entity` and
//! `FaunaTarget`. The saved value is the old entity's bits; `load_world` maps
//! it to the respawned entity. A reference to an entity that no longer
//! existed when the snapshot was taken is mapped to a fresh entity that does
//! not exist either, one per distinct old entity.
//!
//! Resources that are rebuilt from the episode config (`EpisodeConfigRes`,
//! `GameParamsRes`), rebuilt every tick before use (`RouteSnapshotCache`),
//! filled and drained within one tick (`MessageReceipts`: the messages sent
//! this tick and their receipts, empty between ticks) or
//! belong to the process (sockets, agent registry, metrics log, Bevy time,
//! `ManualStepController`, `TerminalScoreDelivery`, `SpectatorSink`) are not
//! saved. `load_world`
//! restarts the spectator stream's per-episode state. The snapshot records a fingerprint
//! of the episode config, and `load_world` refuses a snapshot from another
//! config.

use std::collections::{BTreeMap, HashMap};

use bevy_app::FixedUpdate;
use bevy_ecs::component::ComponentId;
use bevy_ecs::prelude::*;
use bevy_ecs::resource::IsResource;
use bevy_ecs::world::EntityRef;
use serde::de::DeserializeOwned;
use serde::{Deserialize, Serialize};

use crate::config::EpisodeConfig;
use crate::corruption_program::CorruptionProgram;
use crate::ecs::bundles::*;
use crate::ecs::components::*;
use crate::ecs::resources::*;
use crate::fauna_schedule::FaunaSchedule;
use crate::scoring::{EpisodeOutcome, TerminalScoreDelivery};

/// Version of the `WorldSnapshot` layout. `load_world` refuses any other.
pub const FORMAT_VERSION: u32 = 1;

/// Every entity shape a world can hold, one archetype each.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
pub enum Shape {
    Zone,
    Route,
    Agent,
    /// An agent with an `OngoingAction`.
    ActingAgent,
    ResourceNode,
    Outpost,
    /// The outpost of an extraction episode, with its `ExtractionDepot`.
    OutpostWithDepot,
    Fauna,
    /// Fauna with a `RepelAccumulator` (leviathans).
    RepellableFauna,
    Structure,
    FieldStation,
}

impl Shape {
    pub const ALL: [Shape; 11] = [
        Shape::Zone,
        Shape::Route,
        Shape::Agent,
        Shape::ActingAgent,
        Shape::ResourceNode,
        Shape::Outpost,
        Shape::OutpostWithDepot,
        Shape::Fauna,
        Shape::RepellableFauna,
        Shape::Structure,
        Shape::FieldStation,
    ];

    /// Fauna with and without a `RepelAccumulator`: the fauna queries match
    /// both. See `create_family`.
    pub const FAUNA_FAMILY: [Shape; 2] = [Shape::Fauna, Shape::RepellableFauna];

    /// Comm relays and field stations: the structure queries match both.
    /// See `create_family`.
    pub const STRUCTURE_FAMILY: [Shape; 2] = [Shape::Structure, Shape::FieldStation];
}

/// Calls `$body` with `$B` bound to the bundle type of `$shape` and `$list`
/// bound to that shape's list in `$entities`.
macro_rules! with_shape {
    ($shape:expr, $entities:expr, |$B:ident, $list:ident| $body:block) => {
        match $shape {
            Shape::Zone => {
                type $B = ZoneBundle;
                let $list = &mut $entities.zones;
                $body
            }
            Shape::Route => {
                type $B = RouteBundle;
                let $list = &mut $entities.routes;
                $body
            }
            Shape::Agent => {
                type $B = AgentBundle;
                let $list = &mut $entities.agents;
                $body
            }
            Shape::ActingAgent => {
                type $B = (AgentBundle, OngoingAction);
                let $list = &mut $entities.acting_agents;
                $body
            }
            Shape::ResourceNode => {
                type $B = ResourceNodeBundle;
                let $list = &mut $entities.resource_nodes;
                $body
            }
            Shape::Outpost => {
                type $B = OutpostBundle;
                let $list = &mut $entities.outposts;
                $body
            }
            Shape::OutpostWithDepot => {
                type $B = (OutpostBundle, ExtractionDepot);
                let $list = &mut $entities.outposts_with_depot;
                $body
            }
            Shape::Fauna => {
                type $B = FaunaBundle;
                let $list = &mut $entities.fauna;
                $body
            }
            Shape::RepellableFauna => {
                type $B = (FaunaBundle, RepelAccumulator);
                let $list = &mut $entities.repellable_fauna;
                $body
            }
            Shape::Structure => {
                type $B = StructureBundle;
                let $list = &mut $entities.structures;
                $body
            }
            Shape::FieldStation => {
                type $B = FieldStationBundle;
                let $list = &mut $entities.field_stations;
                $body
            }
        }
    };
}

/// Create the archetypes of `shapes`, in that order, without spawning
/// anything. An archetype that exists already is left alone.
pub fn create_archetypes(world: &mut World, shapes: &[Shape]) {
    let mut scratch = SnapshotEntities::default();
    for shape in shapes {
        with_shape!(*shape, scratch, |B, _list| {
            world.spawn_batch(std::iter::empty::<B>());
        });
    }
}

/// Queue the creation of every archetype of `family`, in order, ahead of a
/// command that spawns an entity of one of them.
///
/// A query visits the tables it matches in the order it matched them, and
/// it matches all the archetypes that appeared since it last ran in one
/// pass, in hash order (Bevy's component index), not creation order. A
/// restore into a fresh process creates every archetype the snapshot has and
/// the fresh world lacks before the first tick, so each query matches all of
/// them in one pass. If the saving process had created two archetypes of one
/// family on different ticks (grazers first, a leviathan later), it matched
/// them in two passes, in creation order, and a restore whose hash put the
/// later one first visited them in another order. Creating a family at once
/// makes the saving process match it in one pass too. Both processes then
/// use the hash order of the same archetype ids, because a fresh restore
/// creates its missing archetypes in the saving process's creation order
/// after the same spawned world. Agents need no family: the spawned world
/// has the plain agent archetype, and `load_world` initializes the tick
/// systems before it creates the one for agents with an action.
pub fn create_family(commands: &mut Commands, family: &'static [Shape]) {
    commands.queue(move |world: &mut World| create_archetypes(world, family));
}

/// One saved entity: its entity bits in the world that wrote it, and its
/// components as the bundle it is spawned from.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Saved<B> {
    pub entity: u64,
    pub components: B,
}

/// The entities of a snapshot, one list per shape, each in table row order.
/// Each bundle carries the entity's sim id.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct SnapshotEntities {
    pub zones: Vec<Saved<ZoneBundle>>,
    pub routes: Vec<Saved<RouteBundle>>,
    pub agents: Vec<Saved<AgentBundle>>,
    pub acting_agents: Vec<Saved<(AgentBundle, OngoingAction)>>,
    pub resource_nodes: Vec<Saved<ResourceNodeBundle>>,
    pub outposts: Vec<Saved<OutpostBundle>>,
    pub outposts_with_depot: Vec<Saved<(OutpostBundle, ExtractionDepot)>>,
    pub fauna: Vec<Saved<FaunaBundle>>,
    pub repellable_fauna: Vec<Saved<(FaunaBundle, RepelAccumulator)>>,
    pub structures: Vec<Saved<StructureBundle>>,
    pub field_stations: Vec<Saved<FieldStationBundle>>,
}

/// The world-state resources.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SnapshotResources {
    /// `SimClock` without its wall-clock instant, tick rate and realtime flag,
    /// which belong to the process.
    pub tick: u64,
    pub sim_time: f64,
    pub rngs: SimRngsState,
    pub next_entity_id: NextEntityId,
    pub episode_running: EpisodeRunning,
    pub episode_outcome: Option<EpisodeOutcome>,
    pub power_status: PowerStatus,
    pub disaster_tracker: DisasterTracker,
    pub disaster_events: DisasterEvents,
    pub throughput_tracker: ThroughputTracker,
    pub lifetime_counters: LifetimeCounters,
    pub corruption_tracker: CorruptionTracker,
    pub adaptation_trackers: AdaptationTrackers,
    pub leviathan_repel_tracker: LeviathanRepelTracker,
    pub event_log: EventLog,
    /// The realized fauna schedule. A restore takes it from here and does
    /// not redraw. Left out when empty, so a world without one keeps its
    /// bytes.
    #[serde(default, skip_serializing_if = "FaunaSchedule::is_empty")]
    pub fauna_schedule: FaunaSchedule,
    /// The corruption program: the realized schedule, the station log and
    /// the program's per-scientist state. Left out when the config has no
    /// corruption schedule, so such a world keeps its bytes.
    #[serde(default, skip_serializing_if = "CorruptionProgram::is_off")]
    pub corruption_program: CorruptionProgram,
    /// Opt-in research commitments. Absent from legacy snapshots and bytes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub tech_state: Option<crate::tech_tree::TechState>,
    /// Opt-in shared notes. Legacy snapshots omit the field.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub team_markers: Option<crate::ecs::resources::TeamMarkers>,
    /// Opt-in shared map. Legacy snapshots omit the field.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub shared_routes: Option<crate::ecs::resources::SharedRoutes>,
    /// One-use controls and opened authored gates, only present for episodes
    /// that define interactions.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub interactions: Option<crate::ecs::resources::InteractionState>,
    /// Shared raw inventory; absent from disabled episodes and legacy bytes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub raw_cache: Option<crate::ecs::resources::RawCache>,
    /// Opt-in zone pollution; absent from old snapshot bytes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution: Option<ExtractionPollution>,
    /// Development-only WASM guest continuation and code identity.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub wasm_mod: Option<crate::wasm_mod::WasmModState>,
    /// Development-only Lua mechanic code identity and continuation.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub lua_mod: Option<crate::lua_mod::LuaModState>,
    /// Accepted messages still in transport. Omitted from legacy snapshots.
    #[serde(default, skip_serializing_if = "DelayedMessages::is_empty")]
    pub delayed_messages: DelayedMessages,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WorldSnapshot {
    pub format_version: u32,
    /// `thaw_protocol::VERSION` of the sim that wrote it.
    pub protocol_version: String,
    /// `config_fingerprint` of the episode config.
    pub config_fingerprint: u64,
    /// Present when the active content registry differs from the built-in
    /// registry. It lets restore reject worlds with different gameplay rules
    /// while leaving built-in snapshots byte-for-byte unchanged.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub custom_content_fingerprint: Option<u64>,
    pub seed: u64,
    /// The last completed tick.
    pub tick: u64,
    /// World archetypes in creation order, empty ones included.
    pub archetype_order: Vec<Shape>,
    pub resources: SnapshotResources,
    pub entities: SnapshotEntities,
}

impl WorldSnapshot {
    /// Named msgpack, so a client can read the header fields.
    pub fn to_bytes(&self) -> Vec<u8> {
        rmp_serde::to_vec_named(self).expect("world snapshot serializes")
    }

    pub fn from_bytes(bytes: &[u8]) -> Result<Self, String> {
        #[derive(Deserialize)]
        struct Header {
            format_version: u32,
        }
        let header: Header = rmp_serde::from_slice(bytes)
            .map_err(|e| format!("snapshot is not a thaw world snapshot: {e}"))?;
        if header.format_version != FORMAT_VERSION {
            return Err(format!(
                "snapshot format version {} is not supported (this sim reads {})",
                header.format_version, FORMAT_VERSION
            ));
        }
        rmp_serde::from_slice(bytes).map_err(|e| format!("snapshot does not decode: {e}"))
    }

    /// The snapshot bytes with every entity id replaced by the entity's
    /// position in the snapshot (shape order, then row order), so that two
    /// worlds with the same state give the same bytes even though Bevy gave
    /// their entities different ids. References to entities outside the
    /// snapshot are numbered after the saved entities in the order they
    /// appear.
    pub fn canonical_bytes(&self) -> Vec<u8> {
        let mut snapshot = self.clone();
        let mut ordinal: HashMap<u64, u64> = HashMap::new();
        let mut entities = std::mem::take(&mut snapshot.entities);
        for shape in Shape::ALL {
            with_shape!(shape, entities, |_B, list| {
                for saved in list.iter_mut() {
                    let next = ordinal.len() as u64;
                    saved.entity = *ordinal.entry(saved.entity).or_insert(next);
                }
            });
        }
        let mut canonical = |target: &mut Option<Entity>| {
            if let Some(old) = *target {
                let next = ordinal.len() as u64;
                let number = *ordinal.entry(old.to_bits()).or_insert(next);
                *target = Some(Entity::from_bits(number));
            }
        };
        for saved in &mut entities.acting_agents {
            canonical(&mut saved.components.1.target_entity);
        }
        for saved in &mut entities.fauna {
            canonical(&mut saved.components.target.0);
        }
        for saved in &mut entities.repellable_fauna {
            canonical(&mut saved.components.0.target.0);
        }
        snapshot.entities = entities;
        snapshot.to_bytes()
    }
}

/// 64-bit FNV-1a of the resolved episode config's debug form. Two configs
/// with the same fingerprint spawn the same world and run the same rules.
pub fn config_fingerprint(config: &EpisodeConfig) -> u64 {
    let mut debug = format!("{config:?}");
    if config.world_seasons.is_none() {
        // Keep episodes without the opt-in calendar compatible with snapshots
        // made before shared seasons were added.
        debug = debug.replace(", world_seasons: None", "");
    }
    // Keep resource spread schedules without seasonal response compatible
    // with snapshots made before colony timing could follow world seasons.
    debug = debug.replace(", seasonal_multipliers: None", "");
    for resource in &config.resources {
        if let Some(season) = &resource.seasonal_regrowth
            && season.calendar.is_none()
            && let Some(period_ticks) = season.period_ticks
        {
            // Preserve the old local-cycle fingerprint while the config field
            // now also supports the shared calendar form.
            debug = debug.replace(
                &format!("period_ticks: Some({period_ticks}), calendar: None"),
                &format!("period_ticks: {period_ticks}"),
            );
        }
    }
    if config.map.interactions.is_empty() {
        debug = debug.replace(", interactions: []", "");
    }
    debug = debug.replace(", interaction_gate: false", "");
    if config
        .fauna
        .forager
        .as_ref()
        .is_some_and(|forager| forager.reproduction.is_none())
    {
        // Preserve snapshots made before optional forager reproduction was
        // part of the configured fauna.
        debug = debug.replace(", reproduction: None", "");
    }
    if config.fauna.seed_carrier.is_none() {
        // Keep episodes without the opt-in species compatible with snapshots
        // written before seed carriers were added.
        debug = debug.replace(", seed_carrier: None", "");
    }
    if config.fauna.forager_species.is_empty() {
        // Preserve episode snapshots from before authored foraging species.
        debug = debug.replace(", forager_species: []", "");
    }
    // Existing schedules have no authored species ID.
    debug = debug.replace(", species_id: None", "");
    if config.outpost.raw_cache_spoilage_by_item.is_empty() {
        // Preserve snapshots from before item-specific cache shelf lives.
        debug = debug.replace(", raw_cache_spoilage_by_item: {}", "");
    }
    if config.params.processing_pollution_per_unit.is_none() {
        debug = debug.replace(", processing_pollution_per_unit: None }", " }");
    }
    // Omitted ecology fields keep configs and snapshots written before
    // configurable starting stock and colony spread compatible.
    debug = debug.replace(", initial_quantity: None", "");
    debug = debug.replace(", spread: None", "");
    // Keep configs without the opt-in field compatible with snapshots made
    // before vein shedding was added to ResourceSpawnConfig.
    let absent_shedding = config
        .resources
        .iter()
        .filter(|resource| resource.vein_shedding.is_none() && resource.spread.is_none())
        .count();
    let old_resource_end = ", vein_shedding: None }";
    assert_eq!(debug.matches(old_resource_end).count(), absent_shedding);
    debug = debug.replace(old_resource_end, " }");
    let absent_cold_snap_multiplier = config
        .resources
        .iter()
        .filter(|resource| resource.weather_regrowth_multiplier.is_none())
        .count();
    let old_cold_snap_multiplier = ", weather_regrowth_multiplier: None";
    assert_eq!(
        debug.matches(old_cold_snap_multiplier).count(),
        absent_cold_snap_multiplier
    );
    debug = debug.replace(old_cold_snap_multiplier, "");
    if config.params.pollution_signal_loss.is_none() {
        debug = debug.replace(", pollution_signal_loss: None", "");
    }
    if config.params.extraction_pollution_spread_per_tick.is_none() {
        debug = debug.replace(", extraction_pollution_spread_per_tick: None }", " }");
    }
    if config.params.extraction_pollution_decay_per_tick.is_none() {
        debug = debug.replace(", extraction_pollution_decay_per_tick: None }", " }");
    }
    if config.params.xenoflora_pollution_loss_per_tick.is_none() {
        debug = debug.replace(", xenoflora_pollution_loss_per_tick: None }", " }");
    }
    if config.params.xenoflora_pollution_regen_penalty.is_none() {
        debug = debug.replace(", xenoflora_pollution_regen_penalty: None }", " }");
    }
    if config.params.extraction_pollution_per_gather.is_none() {
        debug = debug.replace(", extraction_pollution_per_gather: None }", " }");
    }
    if config.map.route_storms.is_empty() {
        // Keep the default map fingerprint stable for snapshots created
        // before scheduled route slowdowns were added.
        debug = debug.replace(", route_storms: []", "");
    }
    let weather_fingerprint = config.weather.as_ref().map(|weather| {
        // Keep schedules that omit a zone identical to the original
        // outpost-only weather config fingerprint.
        format!("{weather:?}").replace("zone_id: None, ", "")
    });
    let weather_suffix = format!(", weather: {:?} }}", config.weather);
    assert!(debug.ends_with(&weather_suffix));
    debug.truncate(debug.len() - weather_suffix.len());
    debug.push_str(" }");
    if config.shared_routes.is_none() {
        let ending = ", shared_routes: None }";
        assert!(debug.ends_with(ending));
        debug.truncate(debug.len() - ending.len());
        debug.push_str(" }");
    }
    if config.shared_routes.is_none() && config.team_markers.is_none() {
        let ending = ", team_markers: None }";
        assert!(debug.ends_with(ending));
        debug.truncate(debug.len() - ending.len());
        debug.push_str(" }");
    }
    if config.shared_routes.is_none() && config.team_markers.is_none() && config.tech_tree.is_none()
    {
        // Preserve the fingerprint of every pre-E2 episode and snapshot.
        let ending = ", tech_tree: None }";
        assert!(debug.ends_with(ending));
        debug.truncate(debug.len() - ending.len());
        debug.push_str(" }");
    }
    if let Some(weather) = weather_fingerprint {
        assert!(debug.ends_with(" }"));
        debug.truncate(debug.len() - 2);
        debug.push_str(&format!(", weather: {weather} }}"));
    }
    fnv1a_64(debug.as_bytes())
}

// -- Shapes and bundles --

fn get<T: Component + Clone>(entity: &EntityRef) -> Result<T, String> {
    entity.get::<T>().cloned().ok_or_else(|| {
        format!(
            "entity {} has no {}",
            entity.id(),
            std::any::type_name::<T>()
        )
    })
}

/// A bundle that spawns one shape, read back from a live entity.
trait ShapeBundle: Bundle + Clone + Serialize + DeserializeOwned {
    fn read(entity: &EntityRef) -> Result<Self, String>;
}

impl ShapeBundle for ZoneBundle {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok(ZoneBundle {
            zone_id: get(e)?,
            position: get(e)?,
            bounds: get(e)?,
            thaw_state: get(e)?,
            terrain: get(e)?,
            biosphere_activity: get(e)?,
            comm_interference: get(e)?,
            harvest_noise: get(e)?,
        })
    }
}

impl ShapeBundle for RouteBundle {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok(RouteBundle {
            route_id: get(e)?,
            endpoints: get(e)?,
            traversable: get(e)?,
            base_traversal_cost: get(e)?,
            traversal_cost: get(e)?,
            thaw_state: get(e)?,
            terrain: get(e)?,
            length: get(e)?,
        })
    }
}

impl ShapeBundle for AgentBundle {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok(AgentBundle {
            agent_id: get(e)?,
            position: get(e)?,
            velocity: get(e)?,
            location: get(e)?,
            current_zone: get(e)?,
            energy: get(e)?,
            exhausted: get(e)?,
            inventory: get(e)?,
            perception_range: get(e)?,
            perception_shape: get(e)?,
            action_buffer: get(e)?,
            action_timestamp: get(e)?,
            action_outcome: get(e)?,
            interrupted_prior: get(e)?,
            message_outbox: get(e)?,
            message_inbox: get(e)?,
            bandwidth_budget: get(e)?,
            biosphere_exposure: get(e)?,
            corruption_state: get(e)?,
            stationary_ticks: get(e)?,
            previous_position: get(e)?,
            messages_sent_this_tick: get(e)?,
            messages_received_this_tick: get(e)?,
        })
    }
}

impl ShapeBundle for (AgentBundle, OngoingAction) {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok((AgentBundle::read(e)?, get(e)?))
    }
}

impl ShapeBundle for ResourceNodeBundle {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok(ResourceNodeBundle {
            node_id: get(e)?,
            position: get(e)?,
            current_zone: get(e)?,
            resource_type: get(e)?,
            quantity: get(e)?,
            quality: get(e)?,
            accessible: get(e)?,
            requires_thaw: get(e)?,
            degrade_at: get(e)?,
            harvest_noise: get(e)?,
        })
    }
}

impl ShapeBundle for OutpostBundle {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok(OutpostBundle {
            outpost: get(e)?,
            position: get(e)?,
            current_zone: get(e)?,
            thermal: get(e)?,
            power: get(e)?,
            biofilter: get(e)?,
            processing_station: get(e)?,
            integrity: get(e)?,
            contamination: get(e)?,
        })
    }
}

impl ShapeBundle for (OutpostBundle, ExtractionDepot) {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok((OutpostBundle::read(e)?, get(e)?))
    }
}

impl ShapeBundle for FaunaBundle {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok(FaunaBundle {
            fauna_id: get(e)?,
            position: get(e)?,
            velocity: get(e)?,
            current_zone: get(e)?,
            fauna_type: get(e)?,
            behavior: get(e)?,
            stats: get(e)?,
            target: get(e)?,
            home_zone: get(e)?,
            interest_timer: get(e)?,
            memory: get(e)?,
            forager_fed_ticks: get(e)?,
        })
    }
}

impl ShapeBundle for (FaunaBundle, RepelAccumulator) {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok((FaunaBundle::read(e)?, get(e)?))
    }
}

impl ShapeBundle for StructureBundle {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok(StructureBundle {
            structure_id: get(e)?,
            position: get(e)?,
            current_zone: get(e)?,
            structure: get(e)?,
        })
    }
}

impl ShapeBundle for FieldStationBundle {
    fn read(e: &EntityRef) -> Result<Self, String> {
        Ok(FieldStationBundle {
            structure_id: get(e)?,
            position: get(e)?,
            current_zone: get(e)?,
            structure: get(e)?,
            processing_station: get(e)?,
            field_station_slots: get(e)?,
        })
    }
}

/// The sorted component ids of every shape.
fn shape_components(world: &mut World) -> BTreeMap<Shape, Vec<ComponentId>> {
    let mut scratch = SnapshotEntities::default();
    Shape::ALL
        .iter()
        .map(|shape| {
            let mut ids: Vec<ComponentId> = with_shape!(*shape, scratch, |B, _list| {
                world
                    .register_bundle::<B>()
                    .contributed_components()
                    .to_vec()
            });
            ids.sort();
            (*shape, ids)
        })
        .collect()
}

/// The world archetypes of `world` in creation order, with the table of each,
/// or an error naming an archetype that holds a sim component but matches no
/// shape.
fn world_archetypes(
    world: &World,
    shapes: &BTreeMap<Shape, Vec<ComponentId>>,
) -> Result<Vec<(Shape, bevy_ecs::storage::TableId)>, String> {
    let sim_components: std::collections::HashSet<ComponentId> =
        shapes.values().flatten().copied().collect();
    let is_resource = world.component_id::<IsResource>();
    let mut out = Vec::new();
    for archetype in world.archetypes().iter() {
        if is_resource.is_some_and(|id| archetype.contains(id)) {
            continue;
        }
        if !archetype
            .components()
            .iter()
            .any(|id| sim_components.contains(id))
        {
            continue;
        }
        let mut ids = archetype.components().to_vec();
        ids.sort();
        match shapes.iter().find(|(_, shape_ids)| **shape_ids == ids) {
            Some((shape, _)) => out.push((*shape, archetype.table_id())),
            None => {
                let names: Vec<String> = ids
                    .iter()
                    .map(|id| {
                        world
                            .components()
                            .get_name(*id)
                            .map(|n| n.to_string())
                            .unwrap_or_else(|| format!("{id:?}"))
                    })
                    .collect();
                return Err(format!(
                    "an archetype with components [{}] is not a snapshot shape",
                    names.join(", ")
                ));
            }
        }
    }
    Ok(out)
}

// -- Save --

/// Read the whole world. Fails when an entity has a component set that is
/// not a known shape.
pub fn save_world(world: &mut World) -> Result<WorldSnapshot, String> {
    let shapes = shape_components(world);
    let archetypes = world_archetypes(world, &shapes)?;
    let mut entities = SnapshotEntities::default();
    for (shape, table_id) in &archetypes {
        let table = world
            .storages()
            .tables
            .get(*table_id)
            .ok_or_else(|| format!("{shape:?}: missing table"))?;
        for entity in table.entities() {
            let entity_ref = world.entity(*entity);
            with_shape!(*shape, entities, |B, list| {
                list.push(Saved {
                    entity: entity.to_bits(),
                    components: B::read(&entity_ref)?,
                });
            });
        }
    }

    let config = &world.resource::<EpisodeConfigRes>().0;
    let clock = world.resource::<SimClock>();
    let resources = SnapshotResources {
        tick: clock.tick,
        sim_time: clock.sim_time,
        rngs: world.resource::<SimRngs>().state(),
        next_entity_id: world.resource::<NextEntityId>().clone(),
        episode_running: world.resource::<EpisodeRunning>().clone(),
        episode_outcome: world.get_resource::<EpisodeOutcome>().cloned(),
        power_status: world.resource::<PowerStatus>().clone(),
        disaster_tracker: world.resource::<DisasterTracker>().clone(),
        disaster_events: world.resource::<DisasterEvents>().clone(),
        throughput_tracker: world.resource::<ThroughputTracker>().clone(),
        lifetime_counters: world.resource::<LifetimeCounters>().clone(),
        corruption_tracker: world.resource::<CorruptionTracker>().clone(),
        adaptation_trackers: world.resource::<AdaptationTrackers>().clone(),
        leviathan_repel_tracker: world.resource::<LeviathanRepelTracker>().clone(),
        event_log: world.resource::<EventLog>().clone(),
        fauna_schedule: world
            .get_resource::<FaunaSchedule>()
            .cloned()
            .unwrap_or_default(),
        corruption_program: world
            .get_resource::<CorruptionProgram>()
            .cloned()
            .unwrap_or_default(),
        tech_state: world.get_resource::<crate::tech_tree::TechState>().cloned(),
        team_markers: world
            .get_resource::<crate::ecs::resources::TeamMarkers>()
            .cloned(),
        shared_routes: world
            .get_resource::<crate::ecs::resources::SharedRoutes>()
            .cloned(),
        interactions: (!config.map.interactions.is_empty()).then(|| {
            world
                .resource::<crate::ecs::resources::InteractionState>()
                .clone()
        }),
        raw_cache: world
            .get_resource::<crate::ecs::resources::RawCache>()
            .cloned(),
        extraction_pollution: world.get_resource::<ExtractionPollution>().cloned(),
        wasm_mod: world
            .get_resource::<crate::wasm_mod::WasmModRuntime>()
            .map(|runtime| runtime.state.clone()),
        lua_mod: world
            .get_resource::<crate::lua_mod::LuaModRuntime>()
            .map(|runtime| runtime.state.clone()),
        delayed_messages: world.resource::<DelayedMessages>().clone(),
    };
    Ok(WorldSnapshot {
        format_version: FORMAT_VERSION,
        protocol_version: thaw_protocol::VERSION.to_string(),
        config_fingerprint: config_fingerprint(config),
        custom_content_fingerprint: crate::content_registry::active_custom_content_fingerprint(),
        seed: config.seed,
        tick: clock.tick,
        archetype_order: archetypes.iter().map(|(shape, _)| *shape).collect(),
        resources,
        entities,
    })
}

// -- Load --

/// Replace the world with `snapshot`. Checks everything that can fail before
/// it changes the world, so an error leaves the world as it was.
pub fn load_world(world: &mut World, snapshot: &WorldSnapshot) -> Result<(), String> {
    if snapshot.format_version != FORMAT_VERSION {
        return Err(format!(
            "snapshot format version {} is not supported (this sim reads {})",
            snapshot.format_version, FORMAT_VERSION
        ));
    }
    let fingerprint = config_fingerprint(&world.resource::<EpisodeConfigRes>().0);
    if snapshot.config_fingerprint != fingerprint {
        return Err(format!(
            "snapshot was taken under another episode config (fingerprint {:#018x}, \
             this sim runs {:#018x})",
            snapshot.config_fingerprint, fingerprint
        ));
    }
    let content_fingerprint = crate::content_registry::active_custom_content_fingerprint();
    if snapshot.custom_content_fingerprint != content_fingerprint {
        return Err("snapshot gameplay rules differ from the active content registry".to_string());
    }
    match (
        &snapshot.resources.wasm_mod,
        world.get_resource::<crate::wasm_mod::WasmModRuntime>(),
    ) {
        (Some(saved), Some(runtime))
            if saved.module_sha256 == runtime.state.module_sha256
                && saved.lane == runtime.state.lane => {}
        (None, None) => {}
        _ => return Err("snapshot WASM mod differs from the running episode".to_string()),
    }
    match (
        &snapshot.resources.lua_mod,
        world.get_resource::<crate::lua_mod::LuaModRuntime>(),
    ) {
        (Some(saved), Some(runtime)) if saved.script_sha256 == runtime.state.script_sha256 => {}
        (None, None) => {}
        _ => return Err("snapshot Lua mod differs from the running episode".to_string()),
    }
    let rngs = SimRngs::from_state(&snapshot.resources.rngs)?;

    // A query visits tables in the order it matched their archetypes. It
    // matches the archetypes that exist when its system is initialized, then
    // each new one as it runs; several new archetypes matched in one pass
    // come in hash order, not creation order (Bevy's component index). The
    // saving process initialized its tick systems before its first tick,
    // when only the archetypes of the spawned world existed, and matched
    // each later archetype as it appeared. A fresh process that restores
    // before its first tick would initialize them after the restore and
    // match, say, the agents with and without an action in progress in one
    // pass, in the wrong order. So initialize the tick systems now, before
    // the restore creates any archetype.
    if let Ok(Err(e)) =
        world.try_schedule_scope(FixedUpdate, |world, schedule| schedule.initialize(world))
    {
        return Err(format!("initialize the tick systems: {e:?}"));
    }

    // The archetype order after the missing ones are created must start with
    // the snapshot's order.
    let shapes = shape_components(world);
    let existing = world_archetypes(world, &shapes)?;
    let mut order: Vec<Shape> = existing.iter().map(|(shape, _)| *shape).collect();
    let missing: Vec<Shape> = snapshot
        .archetype_order
        .iter()
        .copied()
        .filter(|shape| !order.contains(shape))
        .collect();
    order.extend(&missing);
    if !order.starts_with(&snapshot.archetype_order) {
        return Err(format!(
            "this process created its archetypes in the order {order:?}, which does not \
             begin with the snapshot's order {:?}; restore into a fresh sim process",
            snapshot.archetype_order
        ));
    }

    // Despawn the current world entities.
    let mut current = Vec::new();
    for (_, table_id) in &existing {
        if let Some(table) = world.storages().tables.get(*table_id) {
            current.extend_from_slice(table.entities());
        }
    }
    for entity in current {
        world.despawn(entity);
    }

    // Create the missing archetypes in order without spawning anything.
    create_archetypes(world, &missing);

    // Respawn every entity in row order and remember where each went.
    let mut spawned: HashMap<u64, Entity> = HashMap::new();
    let mut respawned: Vec<Entity> = Vec::new();
    let mut entities = snapshot.entities.clone();
    for shape in Shape::ALL {
        with_shape!(shape, entities, |B, list| {
            for saved in list.drain(..) {
                let entity = world.spawn::<B>(saved.components).id();
                spawned.insert(saved.entity, entity);
                respawned.push(entity);
            }
        });
    }

    // Point the entity references at the respawned entities. A reference
    // to an entity that no longer exists gets a freshly allocated, despawned
    // placeholder. The references are visited in snapshot order, so the
    // placeholders are allocated in the same order on every restore.
    let mut dead: HashMap<u64, Entity> = HashMap::new();
    let mut remap = |world: &mut World, old: Entity| -> Entity {
        if let Some(new) = spawned.get(&old.to_bits()) {
            return *new;
        }
        *dead.entry(old.to_bits()).or_insert_with(|| {
            let placeholder = world.spawn_empty().id();
            world.despawn(placeholder);
            placeholder
        })
    };
    for entity in respawned {
        let ongoing_target = world
            .get::<OngoingAction>(entity)
            .and_then(|ongoing| ongoing.target_entity);
        if let Some(old) = ongoing_target {
            let new = remap(world, old);
            if let Some(mut ongoing) = world.get_mut::<OngoingAction>(entity) {
                ongoing.target_entity = Some(new);
            }
        }
        let fauna_target = world.get::<FaunaTarget>(entity).and_then(|target| target.0);
        if let Some(old) = fauna_target {
            let new = remap(world, old);
            if let Some(mut target) = world.get_mut::<FaunaTarget>(entity) {
                target.0 = Some(new);
            }
        }
    }

    // Resources.
    let saved = snapshot.resources.clone();
    {
        let mut clock = world.resource_mut::<SimClock>();
        clock.tick = saved.tick;
        clock.sim_time = saved.sim_time;
    }
    world.insert_resource(rngs);
    world.insert_resource(saved.next_entity_id);
    world.insert_resource(saved.episode_running);
    // A restore starts a fresh delivery grace. The network resend count is
    // process state and never changes the captured world bytes.
    if let Some(mut delivery) = world.get_resource_mut::<TerminalScoreDelivery>() {
        *delivery = TerminalScoreDelivery::default();
    }
    match saved.episode_outcome {
        Some(outcome) => world.insert_resource(outcome),
        None => {
            world.remove_resource::<EpisodeOutcome>();
        }
    }
    world.insert_resource(saved.power_status);
    world.insert_resource(saved.disaster_tracker);
    world.insert_resource(saved.disaster_events);
    world.insert_resource(saved.throughput_tracker);
    world.insert_resource(saved.lifetime_counters);
    world.insert_resource(saved.corruption_tracker);
    world.insert_resource(saved.adaptation_trackers);
    let mut leviathan_repel_tracker = saved.leviathan_repel_tracker;
    leviathan_repel_tracker.adopt_unpaired_repel();
    world.insert_resource(leviathan_repel_tracker);
    world.insert_resource(saved.event_log);
    world.insert_resource(saved.fauna_schedule);
    world.insert_resource(saved.corruption_program);
    match saved.tech_state {
        Some(state) => world.insert_resource(state),
        None => {
            world.remove_resource::<crate::tech_tree::TechState>();
        }
    }
    match saved.team_markers {
        Some(markers) => world.insert_resource(markers),
        None => {
            world.remove_resource::<crate::ecs::resources::TeamMarkers>();
        }
    }
    match saved.shared_routes {
        Some(routes) => world.insert_resource(routes),
        None => {
            world.remove_resource::<crate::ecs::resources::SharedRoutes>();
        }
    }
    match saved.interactions {
        Some(state) => world.insert_resource(state),
        None => {
            world.insert_resource(crate::ecs::resources::InteractionState::default());
        }
    }
    match saved.raw_cache {
        Some(cache) => world.insert_resource(cache),
        None => {
            world.remove_resource::<crate::ecs::resources::RawCache>();
        }
    }
    match saved.extraction_pollution {
        Some(pollution) => world.insert_resource(pollution),
        None => {
            world.remove_resource::<ExtractionPollution>();
        }
    }
    if let Some(state) = saved.wasm_mod {
        world
            .resource_mut::<crate::wasm_mod::WasmModRuntime>()
            .state = state;
    }
    if let Some(state) = saved.lua_mod {
        world.resource_mut::<crate::lua_mod::LuaModRuntime>().state = state;
    }
    world.insert_resource(saved.delayed_messages);
    if let Some(mut cache) = world.get_resource_mut::<crate::systems::output::RouteSnapshotCache>()
    {
        cache.entries.clear();
    }
    // The spectator stream belongs to the process, but what it has sent is
    // about the world it just lost.
    #[cfg(feature = "native-net")]
    if let Some(mut sink) = world.get_resource_mut::<crate::systems::spectator::SpectatorSink>() {
        sink.restart_after_restore();
    }
    Ok(())
}

// -- Control requests --

/// A control request that needs the whole world, handed from
/// `process_control_messages` to `serve_world_requests`.
#[derive(Debug, Clone)]
pub enum WorldRequest {
    Snapshot,
    Restore(Vec<u8>),
}

/// The world request received this frame and not answered yet. The control
/// socket is a REP socket, so at most one is outstanding.
#[derive(Resource, Default)]
pub struct PendingWorldRequest(pub Option<WorldRequest>);

/// Answer a pending Snapshot or Restore request. Runs in Update right after
/// the control handler, between ticks.
#[cfg(feature = "native-net")]
pub fn serve_world_requests(world: &mut World) {
    let Some(request) = world
        .get_resource_mut::<PendingWorldRequest>()
        .and_then(|mut pending| pending.0.take())
    else {
        return;
    };
    let use_json = world.resource::<crate::net::ZmqSockets>().use_json;
    let manual = world.resource::<ManualStepController>();
    let checked = if !manual.enabled {
        Err("snapshot and restore need --manual-step".to_string())
    } else if manual.pending_ticks > 0 {
        Err(format!(
            "{} requested ticks have not run yet; wait for the last observation",
            manual.pending_ticks
        ))
    } else {
        match request {
            WorldRequest::Snapshot => save_world(world).map(|snapshot| {
                let bytes = snapshot.to_bytes();
                crate::net::serialize(
                    &thaw_protocol::SnapshotResponse {
                        status: "ok".to_string(),
                        tick: snapshot.tick,
                        format_version: FORMAT_VERSION,
                        snapshot: bytes,
                    },
                    use_json,
                )
            }),
            WorldRequest::Restore(bytes) => {
                WorldSnapshot::from_bytes(&bytes).and_then(|snapshot| {
                    load_world(world, &snapshot)?;
                    println!("thaw: world restored to tick {}", snapshot.tick);
                    Ok(crate::net::serialize(
                        &thaw_protocol::RestoreResponse {
                            status: "ok".to_string(),
                            tick: snapshot.tick,
                        },
                        use_json,
                    ))
                })
            }
        }
    };
    let response = checked.unwrap_or_else(|error| {
        crate::net::serialize(
            &thaw_protocol::ErrorResponse {
                status: "error".to_string(),
                error,
            },
            use_json,
        )
    });
    let sockets = world.resource::<crate::net::ZmqSockets>();
    if let Err(e) = sockets.ctrl_rep.send(&response, 0) {
        eprintln!("thaw: ctrl send error: {}", e);
    }
}
