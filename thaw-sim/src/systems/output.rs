use bevy_ecs::prelude::*;

use crate::config::Position2D;
use crate::ecs::components::*;
use crate::ecs::resources::*;
use crate::net::protocol::*;
#[cfg(feature = "native-net")]
use crate::net::{self, ZmqSockets};
use crate::systems::simulation::{distance, effective_resource_regen_rate};

fn can_offer_zone_actions(location: &AgentLocation) -> bool {
    location.in_zone().is_some()
}

/// Snapshotted route state for a single tick, indexed by position for
/// proximity-based visibility filtering. Populated by `snapshot_routes`
/// and read by `export_observations`. Lives as a resource so the two
/// systems don't need to share a query.
#[derive(Resource, Default)]
pub struct RouteSnapshotCache {
    /// (zone_a_center, zone_b_center, VisibleRoute) tuples.
    pub entries: Vec<(Position2D, Position2D, VisibleRoute)>,
}

/// The route visibility rule shared by observations and route publication.
pub fn route_in_perception(
    position: &Position2D,
    zone_a: &Position2D,
    zone_b: &Position2D,
    perception: f32,
) -> bool {
    distance(position, zone_a) <= perception || distance(position, zone_b) <= perception
}

/// Keep zone-scoped event IDs within the same visible-zone boundary as the
/// observation's zone list. An event affecting both visible and hidden zones
/// is still useful, but must not reveal the hidden zone IDs.
fn visible_disaster_event(
    event: &serde_json::Value,
    visible_zone_ids: &std::collections::HashSet<u32>,
) -> Option<serde_json::Value> {
    if !matches!(
        event.get("effect").and_then(|v| v.as_str()),
        Some("pollution_cleanup" | "structure_damage")
    ) {
        return Some(event.clone());
    }
    let mut projected = event.clone();
    let zones = projected.get_mut("zones")?.as_array_mut()?;
    zones.retain(|zone| {
        zone.as_u64()
            .is_some_and(|id| visible_zone_ids.contains(&(id as u32)))
    });
    (!zones.is_empty()).then_some(projected)
}

fn forager_birth_is_visible(event: &serde_json::Value, visible_fauna: &[VisibleFauna]) -> bool {
    let parent_id = event
        .get("data")
        .and_then(|data| data.get("parent_id"))
        .and_then(|value| value.as_u64());
    visible_fauna
        .iter()
        .any(|fauna| Some(u64::from(fauna.fauna_id)) == parent_id)
}

/// Rebuild the route snapshot cache once per tick.
#[allow(clippy::type_complexity)]
pub fn snapshot_routes(
    mut cache: ResMut<RouteSnapshotCache>,
    lua_mod: Option<Res<crate::lua_mod::LuaModRuntime>>,
    interaction_state: Option<Res<InteractionState>>,
    config: Option<Res<EpisodeConfigRes>>,
    clock: Option<Res<SimClock>>,
    zones: Query<(&ZoneId, &Position), With<ZoneBounds>>,
    routes: Query<
        (
            &RouteId,
            &RouteEndpoints,
            &Traversable,
            &Terrain,
            &RouteThawState,
        ),
        (With<RouteId>, Without<ZoneBounds>),
    >,
) {
    let zone_center_by_id: std::collections::HashMap<u32, Position2D> =
        zones.iter().map(|(id, pos)| (id.0, pos.0)).collect();
    cache.entries.clear();
    for (rid, endpoints, trav, terrain, rthaw) in routes.iter() {
        let Some(pa) = zone_center_by_id.get(&endpoints.0.0).copied() else {
            continue;
        };
        let Some(pb) = zone_center_by_id.get(&endpoints.1.0).copied() else {
            continue;
        };
        cache.entries.push((
            pa,
            pb,
            VisibleRoute {
                route_id: rid.0,
                zone_a: endpoints.0.0,
                zone_b: endpoints.1.0,
                traversable: config.as_ref().map_or_else(
                    || {
                        lua_mod
                            .as_ref()
                            .map_or(trav.0, |runtime| runtime.route_traversable(rid.0, trav.0))
                    },
                    |config| {
                        crate::systems::interactions::route_is_open(
                            rid.0,
                            lua_mod
                                .as_ref()
                                .map_or(trav.0, |runtime| runtime.route_traversable(rid.0, trav.0)),
                            &config.0,
                            interaction_state.as_deref(),
                        )
                    },
                ),
                terrain: terrain.as_str().to_string(),
                thaw_level: rthaw.level,
                movement_speed_multiplier: config
                    .as_ref()
                    .and_then(|config| {
                        config.0.route_weather_effect(
                            rid.0,
                            clock.as_ref().map_or(0, |clock| clock.tick),
                        )
                    })
                    .map(|(speed_multiplier, _)| speed_multiplier),
                slowdown_ends_at_tick: config
                    .as_ref()
                    .and_then(|config| {
                        config.0.route_weather_effect(
                            rid.0,
                            clock.as_ref().map_or(0, |clock| clock.tick),
                        )
                    })
                    .map(|(_, end_tick)| end_tick),
            },
        ));
    }
}

/// The effective (visibility, noise) ranges of a scientist: its perception
/// range, and the distance at which estimate noise peaks, which is the
/// perception range unless the config sets `perception_noise_range`. Both
/// shrink by the power factor (0.75 while power is down).
pub fn effective_perception_ranges(
    perception_range: f32,
    noise_range: Option<f32>,
    perception_factor: f32,
) -> (f32, f32) {
    (
        perception_range * perception_factor,
        noise_range.unwrap_or(perception_range) * perception_factor,
    )
}

/// The relative noise on a node estimate at `dist`: 0 at distance 0, rising
/// linearly to 0.3 at `noise_range` (the effective perception noise range,
/// power factor applied).
pub fn estimate_noise_factor(dist: f32, noise_range: f32) -> f32 {
    if noise_range > 0.0 {
        (dist / noise_range) * 0.3
    } else {
        0.0
    }
}

/// The fields protocol 0.8.0 appends to `VisibleFauna` (p3_design.md
/// section 5.3), for one fauna: a leviathan's departure countdown and repel
/// progress as `can_repel` counts it, and a stalker's or grazer's
/// readiness to strike. The observation and the spectator frame both use
/// it.
pub struct FaunaExtras {
    pub departs_in_ticks: Option<u64>,
    pub repel_points: Option<u32>,
    pub repel_window_remaining: Option<u32>,
    pub strike_ready: Option<bool>,
}

pub fn fauna_extras(
    tick: u64,
    ftype: FaunaType,
    behavior: FaunaBehavior,
    timer: Option<&InterestTimer>,
    memory: Option<&FaunaMemory>,
    accumulator: Option<&RepelAccumulator>,
) -> FaunaExtras {
    let mut extras = FaunaExtras {
        departs_in_ticks: None,
        repel_points: None,
        repel_window_remaining: None,
        strike_ready: None,
    };
    match ftype {
        FaunaType::Leviathan => {
            // The countdown reaches 0 and the leviathan is gone on the tick
            // after, so it departs on tick `now + departs_in_ticks`.
            extras.departs_in_ticks = timer.map(|t| t.0 + 1);
            if let Some(accum) = accumulator {
                let valid: Vec<u64> = accum
                    .contributors
                    .iter()
                    .map(|(_, t)| *t)
                    .filter(|t| tick.saturating_sub(*t) < accum.window)
                    .collect();
                extras.repel_points = Some(valid.len() as u32);
                extras.repel_window_remaining = valid
                    .iter()
                    .min()
                    .map(|oldest| accum.window.saturating_sub(tick.saturating_sub(*oldest)) as u32);
            }
        }
        FaunaType::Stalker => {
            extras.strike_ready = Some(behavior != FaunaBehavior::Retreating);
        }
        FaunaType::Grazer => {
            extras.strike_ready = memory.map(|m| m.strike_cooldown == 0);
        }
        FaunaType::Forager | FaunaType::SeedCarrier => {}
    }
    extras
}

#[derive(bevy_ecs::system::SystemParam)]
pub struct ObservationSink<'w> {
    local: Option<ResMut<'w, crate::local::LocalIo>>,
    #[cfg(feature = "native-net")]
    sockets: Option<Res<'w, ZmqSockets>>,
}

/// Publish each agent's observation after the same visibility and noise filters.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn export_observations(
    environment: (
        Res<SimClock>,
        Option<Res<ExtractionPollution>>,
        Option<Res<crate::fauna_schedule::FaunaSchedule>>,
        Option<Res<InteractionState>>,
    ),
    mut sink: ObservationSink,
    params: Res<GameParamsRes>,
    config: Res<EpisodeConfigRes>,
    power_status: Res<PowerStatus>,
    mut rngs: ResMut<SimRngs>,
    agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            &Velocity,
            &CurrentZone,
            &AgentLocation,
            &Energy,
            &Exhausted,
            &PerceptionRange,
            &ActionBuffer,
            &ActionOutcome,
            &BandwidthBudget,
            &BiosphereExposure,
            &CorruptionState,
            // Nested to stay within the query tuple arity limit.
            (&Inventory, Option<&InterruptedPrior>),
        ),
        With<AgentId>,
    >,
    zones: Query<
        (
            &ZoneId,
            &Position,
            &Terrain,
            &ThawState,
            &BiosphereActivity,
            &HarvestNoise,
            &CommInterference,
        ),
        With<ZoneBounds>,
    >,
    resource_nodes: Query<
        (
            &ResourceNodeId,
            &Position,
            &CurrentZone,
            &ResourceNodeType,
            &ResourceQuantity,
            &ResourceQuality,
            &Accessible,
        ),
        (With<ResourceNodeId>, Without<AgentId>),
    >,
    outpost: Query<(
        &Outpost,
        &Position,
        &ThermalRegulator,
        &PowerGenerator,
        &Biofilter,
        &ProcessingStation,
        &Integrity,
        &ContaminationLevel,
        Option<&ExtractionDepot>,
    )>,
    gathering_agents: Query<(&AgentId, &ActionBuffer, Option<&OngoingAction>), With<AgentId>>,
    fauna_query: Query<
        (
            &FaunaId,
            &Position,
            &CurrentZone,
            &FaunaType,
            &FaunaBehavior,
            &FaunaTarget,
            Option<&RepelAccumulator>,
            (Option<&InterestTimer>, Option<&FaunaMemory>),
        ),
        (With<FaunaId>, Without<AgentId>),
    >,
    structure_query: Query<
        (&StructureId, &Position, &Structure, &CurrentZone),
        (With<StructureId>, Without<AgentId>, Without<FaunaId>),
    >,
    field_station_slots: Query<(&StructureId, &ProcessingStation), With<StructureId>>,
    event_resources: (
        Res<RouteSnapshotCache>,
        Res<DisasterEvents>,
        ResMut<EventLog>,
        ResMut<MessageReceipts>,
        Option<Res<crate::corruption_program::CorruptionProgram>>,
        Option<Res<TeamMarkers>>,
        Option<Res<SharedRoutes>>,
        Option<Res<RawCache>>,
        Option<Res<crate::tech_tree::TechState>>,
        Option<Res<ThroughputTracker>>,
        Option<Res<crate::ecs::resources::ManualStepController>>,
        Res<EpisodeRunning>,
    ),
    mut inboxes: Query<(&AgentId, &mut MessageInbox), With<AgentId>>,
) {
    use rand::Rng;
    let (clock, extraction_pollution, fauna_schedule, interaction_state) = environment;
    let (
        route_snapshot,
        disaster_events,
        mut event_log,
        mut sends,
        program,
        team_markers,
        shared_routes,
        raw_cache,
        tech_state,
        throughput,
        manual,
        running,
    ) = event_resources;
    let scenario_item_progress = match &config.0.game_mode {
        crate::config::GameMode::Scenario(scenario) => {
            let mut progress = Vec::new();
            for criterion in &scenario.success_criteria {
                criterion.visit_leaves(&mut |criterion| {
                    if let crate::config::ScenarioCriterion::DeliverItemQuantity {
                        item,
                        quantity,
                    } = criterion
                    {
                        progress.push(ScenarioItemProgress {
                            item: item.clone(),
                            delivered: throughput
                                .as_ref()
                                .and_then(|tracker| tracker.delivered_item_quantities.get(item))
                                .copied()
                                .unwrap_or(0),
                            required: *quantity,
                        });
                    }
                });
            }
            (!progress.is_empty()).then_some(progress)
        }
        // An extraction episode with opt-in registry goods reports their
        // depot stock in the same rows. Absent on every earlier config.
        crate::config::GameMode::Extraction(ext) if !ext.required_goods.is_empty() => Some(
            ext.required_goods
                .iter()
                .map(|(item, quantity)| ScenarioItemProgress {
                    item: item.clone(),
                    delivered: throughput
                        .as_ref()
                        .and_then(|tracker| tracker.delivered_item_quantities.get(item))
                        .copied()
                        .unwrap_or(0),
                    required: *quantity,
                })
                .collect(),
        ),
        _ => None,
    };
    let scenario_structure_progress = match &config.0.game_mode {
        crate::config::GameMode::Scenario(scenario) => {
            let mut progress = Vec::new();
            for criterion in &scenario.success_criteria {
                criterion.visit_leaves(&mut |criterion| {
                    if let crate::config::ScenarioCriterion::BuildStructure { structure, zone_id } =
                        criterion
                    {
                        progress.push(ScenarioStructureProgress {
                            structure: *structure,
                            zone_id: *zone_id,
                            built: structure_query.iter().any(|(_, _, built, zone)| {
                                built.structure_type == *structure && zone.0.0 == *zone_id
                            }),
                        });
                    }
                });
            }
            (!progress.is_empty()).then_some(progress)
        }
        _ => None,
    };
    let scenario_structure_health_progress = match &config.0.game_mode {
        crate::config::GameMode::Scenario(scenario) => {
            let mut progress = Vec::new();
            for criterion in &scenario.success_criteria {
                criterion.visit_leaves(&mut |criterion| {
                    if let crate::config::ScenarioCriterion::MaintainStructureHealth {
                        structure,
                        zone_id,
                        min_health_fraction,
                    } = criterion
                    {
                        let best = structure_query
                            .iter()
                            .filter(|(_, _, existing, zone)| {
                                existing.structure_type == *structure && zone.0.0 == *zone_id
                            })
                            .map(|(_, _, existing, _)| {
                                if existing.max_health > 0.0 {
                                    (existing.health / existing.max_health).clamp(0.0, 1.0)
                                } else {
                                    0.0
                                }
                            })
                            .max_by(f32::total_cmp);
                        progress.push(ScenarioStructureHealthProgress {
                            structure: *structure,
                            zone_id: *zone_id,
                            present: best.is_some(),
                            health_fraction: best.unwrap_or(0.0),
                            required_fraction: *min_health_fraction,
                        });
                    }
                });
            }
            (!progress.is_empty()).then_some(progress)
        }
        _ => None,
    };
    let research_regrowth_multipliers: std::collections::HashMap<&str, f32> = config
        .0
        .tech_tree
        .as_ref()
        .zip(tech_state.as_deref())
        .map(|(tree, state)| {
            config
                .0
                .resources
                .iter()
                .map(|resource| {
                    (
                        resource.resource_type.as_str(),
                        state.resource_regrowth_multiplier(tree, &resource.resource_type),
                    )
                })
                .collect()
        })
        .unwrap_or_default();
    let research_movement_speed_multiplier = config
        .0
        .tech_tree
        .as_ref()
        .zip(tech_state.as_deref())
        .map_or(1.0, |(tree, state)| state.movement_speed_multiplier(tree));
    let has_research_movement_speed = config
        .0
        .tech_tree
        .as_ref()
        .is_some_and(|tree| tree.has_movement_speed_effect());
    // A tick a stepping request marked quiet builds every observation (the
    // perception stream draws and the per-tick queues drain the same) and
    // publishes none. The tick the episode ends on, and any after it, always
    // publish.
    let publish = !running.0 || manual.is_none_or(|m| m.publishes_observations());
    // The outpost store is team-public even when its zone is outside a
    // scientist's perception range, as the subsystem status already is.
    let raw_cache_view = raw_cache.as_ref().map(|cache| RawCacheWire {
        slots: cache
            .slots
            .iter()
            .enumerate()
            .map(|(index, slot)| match slot {
                Some(item) => InventorySlotWire {
                    slot_index: index as u32,
                    item_type: Some(item.item_type.observation_id()),
                    quantity: item.quantity,
                    quality: item.quality,
                },
                None => InventorySlotWire {
                    slot_index: index as u32,
                    item_type: None,
                    quantity: 0,
                    quality: 0.0,
                },
            })
            .collect(),
    });
    let marker_views: Vec<TeamMarkerWire> = team_markers
        .as_ref()
        .map(|board| {
            board
                .by_owner
                .iter()
                .map(|(&owner, marker)| {
                    let age_ticks = clock.tick.saturating_sub(marker.updated_tick);
                    TeamMarkerWire {
                        owner,
                        zone_id: marker.zone_id,
                        text: marker.text.clone(),
                        updated_tick: marker.updated_tick,
                        age_ticks,
                        ticks_remaining: board.ttl_ticks.saturating_sub(age_ticks),
                        claimed_by: marker.claimed_by,
                    }
                })
                .collect()
        })
        .unwrap_or_default();
    let shared_route_views: Vec<SharedRouteWire> = shared_routes
        .as_ref()
        .map(|board| {
            board
                .by_route
                .values()
                .map(|entry| {
                    let age_ticks = clock.tick.saturating_sub(entry.updated_tick);
                    SharedRouteWire {
                        owner: entry.owner,
                        route: entry.route.clone(),
                        updated_tick: entry.updated_tick,
                        age_ticks,
                        ticks_remaining: board.ttl_ticks.saturating_sub(age_ticks),
                    }
                })
                .collect()
        })
        .unwrap_or_default();
    // P4 (p4_design.md section 7): on a config with a corruption schedule
    // no scientist is told its phase or exposure, and every observation
    // carries the public station log and quarantine list.
    let hidden = config.0.corruption.has_schedule();
    let station_log: Option<Vec<StationLogEntry>> = hidden.then(|| {
        let detail = config.0.corruption.program_or_default().station_log_detail;
        program
            .as_ref()
            .map(|p| p.station_log.iter().map(|r| r.to_wire(detail)).collect())
            .unwrap_or_default()
    });
    let mut all_ids: Vec<u32> = agents.iter().map(|row| row.1.0).collect();
    all_ids.sort_unstable();
    let until_of = |agent_id: u32| {
        program
            .as_ref()
            .and_then(|p| p.quarantines.get(&agent_id))
            .map(|q| q.until_tick)
    };
    let quarantined_until: Option<Vec<QuarantinedUntil>> = hidden.then(|| {
        all_ids
            .iter()
            .map(|agent_id| QuarantinedUntil {
                agent_id: *agent_id,
                until_tick: until_of(*agent_id),
            })
            .collect()
    });
    // The scientists a quarantine can be filed on: every one not already
    // quarantined, the filer included.
    let quarantine_targets: Vec<u32> = all_ids
        .iter()
        .copied()
        .filter(|id| until_of(*id).is_none())
        .collect();
    let quarantine_cfg = config.0.corruption.quarantine_or_default();

    // Receipts of the messages each agent sent this tick. Drained here every
    // tick, so the resource is empty between ticks.
    let mut receipts_by_agent: std::collections::HashMap<u32, Vec<MessageReceipt>> = sends
        .by_sender
        .iter_mut()
        .map(|(sender, sent)| {
            (
                *sender,
                sent.drain(..)
                    .filter_map(|message| message.receipt)
                    .collect(),
            )
        })
        .collect();
    sends.by_sender.clear();
    for (sender, mut results) in std::mem::take(&mut sends.delivery_results) {
        receipts_by_agent
            .entry(sender)
            .or_default()
            .append(&mut results);
    }
    // Records of injected messages are for the spectator stream only.
    sends.injected.clear();

    // Build set of zones containing a leviathan
    let leviathan_zones: std::collections::HashSet<u32> = fauna_query
        .iter()
        .filter(|(_, _, _, ft, _, _, _, _)| **ft == FaunaType::Leviathan)
        .map(|(_, _, cz, _, _, _, _, _)| cz.0.0)
        .collect();

    // Build Entity -> AgentId lookup for fauna target resolution
    let entity_to_agent: std::collections::HashMap<Entity, u32> = agents
        .iter()
        .map(|(entity, aid, _, _, _, _, _, _, _, _, _, _, _, _, _)| (entity, aid.0))
        // (last element is the nested (inventory, interrupted_prior) pair)
        .collect();

    // Collect all fauna data for visibility checks
    type FaunaRow<'a> = (
        u32,
        Position2D,
        u32,
        &'a FaunaType,
        &'a FaunaBehavior,
        Option<u32>,
        FaunaExtras,
    );
    let all_fauna: Vec<FaunaRow> = fauna_query
        .iter()
        .map(
            |(fid, fpos, fzone, ftype, fbehavior, ftarget, accum, (timer, memory))| {
                let apparent_target = ftarget
                    .0
                    .and_then(|target_entity| entity_to_agent.get(&target_entity).copied());
                let extras = fauna_extras(clock.tick, *ftype, *fbehavior, timer, memory, accum);
                (
                    fid.0,
                    fpos.0,
                    fzone.0.0,
                    ftype,
                    fbehavior,
                    apparent_target,
                    extras,
                )
            },
        )
        .collect();

    // Zones containing an operational CommRelay, for the comm-range
    // computation shared with message delivery (#30).
    let comm_relay_zones: std::collections::HashSet<u32> = structure_query
        .iter()
        .filter(|(_, _, s, _)| s.structure_type == StructureType::CommRelay && s.operational)
        .map(|(_, _, _, cz)| cz.0.0)
        .collect();

    // Collect all structure data for visibility and available actions
    let all_structures: Vec<(u32, Position2D, StructureType, f32, f32, bool)> = structure_query
        .iter()
        .map(|(sid, pos, s, _)| {
            let health_frac = if s.max_health > 0.0 {
                s.health / s.max_health
            } else {
                0.0
            };
            (
                sid.0,
                pos.0,
                s.structure_type,
                health_frac,
                s.max_health,
                s.operational,
            )
        })
        .collect();
    let configured_station_slots = crate::content_registry::builtin()
        .expect("validated content registry")
        .field_station_processing_slots();
    let station_open_slots: std::collections::HashMap<u32, u32> = if configured_station_slots > 1 {
        field_station_slots
            .iter()
            .map(|(id, station)| (id.0, station.slots.saturating_sub(station.occupied)))
            .collect()
    } else {
        std::collections::HashMap::new()
    };

    // Collect disaster events as JSON values
    let disaster_event_values: Vec<serde_json::Value> = disaster_events
        .events_this_tick
        .iter()
        .map(|(id, effect, zones)| {
            serde_json::json!({
                "disaster_id": id,
                "effect": effect,
                "zones": zones,
            })
        })
        .collect();

    // Drain non-disaster events from the EventLog
    let sim_event_values: Vec<serde_json::Value> =
        event_log.events.drain(..).map(|ev| ev.to_json()).collect();
    // Spectator-only events (P4) never reach an observation.
    event_log.spectator_only.clear();

    // Build zone interference lookup for comm range calculation
    let zone_interference: std::collections::HashMap<u32, f32> = zones
        .iter()
        .map(|(id, _, _, _, _, _, ci)| (id.0, ci.factor))
        .collect();

    // Collect all zone data; per-agent filtering applied below.
    let all_zone_data: Vec<(u32, Position2D, VisibleZone)> = zones
        .iter()
        .map(|(id, zpos, terrain, thaw, bio, noise, _ci)| {
            (
                id.0,
                zpos.0,
                VisibleZone {
                    zone_id: id.0,
                    terrain: terrain.as_str().to_string(),
                    thaw_level: thaw.level,
                    biosphere_activity: bio.level,
                    has_leviathan: leviathan_zones.contains(&id.0),
                    noise_level: noise.level,
                    extraction_pollution: extraction_pollution.as_ref().map(|p| p.level(id.0)),
                    weather_active: config
                        .0
                        .weather
                        .as_ref()
                        .is_some_and(|weather| {
                            weather.weather_active_in_zone(
                                clock.tick,
                                id.0,
                                config.0.outpost.zone_id,
                            )
                        })
                        .then_some(true),
                    weather_energy_drain_per_tick: config
                        .0
                        .weather
                        .as_ref()
                        .map(|weather| {
                            weather.energy_drain_per_tick_in_zone(
                                clock.tick,
                                id.0,
                                config.0.outpost.zone_id,
                            )
                        })
                        .filter(|drain| *drain > 0.0),
                },
            )
        })
        .collect();

    // Route snapshot is built each tick by snapshot_routes (runs before this
    // system); read the cached list directly for per-agent perception filtering.
    let all_route_data: &[(Position2D, Position2D, VisibleRoute)] = &route_snapshot.entries;

    // Collect outpost info for can_process / can_deposit checks
    let outpost_info: Option<(Position2D, u32, u32, bool, bool)> =
        outpost
            .iter()
            .next()
            .map(|(_, pos, _th, _pw, _bf, ps, _int, _cont, depot)| {
                (
                    pos.0,
                    ps.slots,
                    ps.occupied,
                    ps.operational,
                    depot.is_some(),
                )
            });

    let base_status = build_base_status(&outpost, &config.0, clock.tick);

    // Collect all agent positions for visible_agents computation
    let all_agents: Vec<(u32, Position2D, String, bool)> = agents
        .iter()
        .map(
            |(_, id, pos, _, _, _, _, exhausted, _, action, _, _, _, _, _)| {
                let action_str = match &action.0 {
                    Action::Noop => "idle",
                    Action::Move { .. } => "moving",
                    Action::Gather { .. } => "gathering",
                    Action::Process { .. } => "processing",
                    Action::Deposit { .. } => "depositing",
                    Action::StoreRaw { .. } | Action::TakeRaw { .. } => "at cache",
                    Action::GiveRaw { .. } => "giving raw",
                    Action::Interact { .. } => "interacting",
                    Action::Build { .. } => "building",
                    Action::Repair { .. } => "repairing",
                    Action::Maintenance { .. } => "maintaining",
                    Action::Repel { .. } => "repelling",
                    Action::SendMessage { .. } => "idle",
                    Action::SetTeamMarker { .. } => "idle",
                    Action::PublishRoute { .. } => "idle",
                    Action::ClaimTeamTask { .. } | Action::ReleaseTeamTask { .. } => "idle",
                    Action::Quarantine { .. } => "quarantining",
                };
                (id.0, pos.0, action_str.to_string(), exhausted.0)
            },
        )
        .collect();

    // Collect all resource node data for visibility checks
    let all_nodes: Vec<(
        u64,
        Position2D,
        u32,
        String,
        f32,
        f32,
        f32,
        f32,
        bool,
        Option<crate::config::ResourceRecoveryPulse>,
        Option<crate::config::SeasonalRegrowth>,
    )> = resource_nodes
        .iter()
        .map(|(id, pos, zone, rtype, qty, quality, accessible)| {
            let type_str = match &rtype.0 {
                ResourceType::GeothermalOre => "GeothermalOre".to_string(),
                ResourceType::CryoCrystal => "CryoCrystal".to_string(),
                ResourceType::XenofloraSample => "XenofloraSample".to_string(),
                ResourceType::Custom(id) => id.clone(),
            };
            (
                id.0 as u64,
                pos.0,
                zone.0.0,
                type_str,
                qty.current,
                qty.max,
                effective_resource_regen_rate(
                    qty,
                    &rtype.0,
                    zone.0.0,
                    clock.tick,
                    params.0.xenoflora_pollution_regen_penalty,
                    extraction_pollution.as_deref(),
                    research_regrowth_multipliers
                        .get(crate::systems::simulation::resource_type_id(&rtype.0))
                        .copied()
                        .unwrap_or(1.0),
                    config.0.weather.as_ref().and_then(|weather| {
                        weather.resource_regrowth_multiplier_in_zone(
                            clock.tick,
                            zone.0.0,
                            config.0.outpost.zone_id,
                        )
                    }),
                    config.0.world_seasons.as_ref(),
                ),
                quality.0,
                accessible.0,
                qty.recovery_pulse,
                qty.seasonal_regrowth.clone(),
            )
        })
        .collect();

    // Build map of which agent is gathering which node
    let mut node_gatherer: std::collections::HashMap<u64, u32> = std::collections::HashMap::new();
    for (aid, action_buf, ongoing) in gathering_agents.iter() {
        if let Action::Gather { resource_node } = &action_buf.0
            && ongoing.is_some()
        {
            node_gatherer.insert(*resource_node, aid.0);
        }
    }

    // Drain inbox messages per agent for inclusion in observations
    let mut inbox_messages: std::collections::HashMap<u32, Vec<MessageWire>> =
        std::collections::HashMap::new();
    for (aid, mut inbox) in inboxes.iter_mut() {
        if !inbox.messages.is_empty() {
            let wire_msgs: Vec<MessageWire> = inbox
                .messages
                .drain(..)
                .map(|m| MessageWire {
                    sender: m.sender,
                    tick: m.tick,
                    payload: serde_json::to_value(&m.payload).unwrap_or_default(),
                })
                .collect();
            inbox_messages.insert(aid.0, wire_msgs);
        }
    }

    let gather_range = params.0.gather_range;
    let registry = crate::content_registry::builtin()
        .expect("validated content registry available while exporting interactions");
    let interaction_nodes: Vec<(u32, String, f32, f32)> = resource_nodes
        .iter()
        .filter_map(|(_, _, zone, kind, quantity, _, _)| {
            registry
                .resource_id(&kind.0)
                .map(|id| (zone.0.0, id.to_string(), quantity.current, quantity.max))
        })
        .collect();
    for (
        _entity,
        agent_id,
        pos,
        vel,
        zone,
        location,
        energy,
        exhausted,
        perception,
        _action_buffer,
        action_outcome,
        bandwidth,
        exposure,
        corruption,
        (inventory, interrupted_prior),
    ) in agents.iter()
    {
        // Effective perception accounts for power status
        let (effective_perception, effective_noise_range) = effective_perception_ranges(
            perception.0,
            config.0.agents.perception_noise_range,
            power_status.perception_factor,
        );
        let can_interact = crate::systems::interactions::offers_for_scientist(
            &pos.0,
            location,
            effective_perception,
            1.0,
            hidden && quarantine_cfg.blocks_work && until_of(agent_id.0).is_some(),
            inventory,
            &config.0,
            interaction_state.as_deref(),
            tech_state.as_deref(),
            &interaction_nodes,
        );
        // Build inventory wire
        let inventory_wire: Vec<InventorySlotWire> = inventory
            .slots
            .iter()
            .enumerate()
            .map(|(i, slot)| match slot {
                Some(s) => InventorySlotWire {
                    slot_index: i as u32,
                    item_type: Some(s.item_type.observation_id()),
                    quantity: s.quantity,
                    quality: s.quality,
                },
                None => InventorySlotWire {
                    slot_index: i as u32,
                    item_type: None,
                    quantity: 0,
                    quality: 0.0,
                },
            })
            .collect();

        // Self state
        let location_info = match location {
            AgentLocation::InZone(z) => AgentLocationInfo::in_zone(z.0),
            AgentLocation::OnRoute {
                route, progress, ..
            } => AgentLocationInfo::on_route(route.0, *progress),
        };
        let self_state = SelfState {
            position: pos.0,
            velocity: vel.0,
            energy: energy.current,
            max_energy: energy.max,
            is_exhausted: exhausted.0,
            location: location_info,
            current_zone: zone.0.0,
            bandwidth_remaining: bandwidth.remaining,
            biosphere_exposure: if hidden { 0.0 } else { exposure.level },
            corruption_phase: if hidden {
                "hidden".to_string()
            } else {
                corruption.phase_name().to_string()
            },
            inventory: inventory_wire,
            zone_terrain: all_zone_data
                .iter()
                .find(|(zid, _, _)| *zid == zone.0.0)
                .map(|(_, _, vz)| vz.terrain.clone())
                .unwrap_or_else(|| "unknown".to_string()),
            zone_thaw_level: all_zone_data
                .iter()
                .find(|(zid, _, _)| *zid == zone.0.0)
                .map(|(_, _, vz)| vz.thaw_level)
                .unwrap_or(0.0),
            zone_biosphere_activity: all_zone_data
                .iter()
                .find(|(zid, _, _)| *zid == zone.0.0)
                .map(|(_, _, vz)| vz.biosphere_activity)
                .unwrap_or(0.0),
        };

        // Visible zones: only zones whose center is within effective perception range
        let visible_zones: Vec<VisibleZone> = all_zone_data
            .iter()
            .filter(|(_, zcenter, _)| distance(&pos.0, zcenter) <= effective_perception)
            .map(|(_, _, vz)| vz.clone())
            .collect();

        // Visible routes: routes where either endpoint zone's center is within
        // perception range. Agents on a route are close to their route's endpoints.
        let visible_routes: Vec<VisibleRoute> = all_route_data
            .iter()
            .filter(|(pa, pb, _)| route_in_perception(&pos.0, pa, pb, effective_perception))
            .map(|(_, _, vr)| vr.clone())
            .collect();

        // Visible agents: other agents within perception range
        let visible_agents: Vec<VisibleAgent> = all_agents
            .iter()
            .filter(|(id, other_pos, _, _)| {
                *id != agent_id.0 && distance(&pos.0, other_pos) <= effective_perception
            })
            .map(|(id, other_pos, action_str, is_exhausted)| VisibleAgent {
                agent_id: *id,
                position: *other_pos,
                apparent_action: action_str.clone(),
                is_exhausted: *is_exhausted,
            })
            .collect();

        // Visible resources: within perception range, with quantity noise
        let visible_resources: Vec<VisibleResource> = all_nodes
            .iter()
            .filter(|(_, node_pos, _, _, _, _, _, _, _, _, _)| {
                distance(&pos.0, node_pos) <= effective_perception
            })
            .map(
                |(
                    node_id,
                    node_pos,
                    zone_id,
                    rtype,
                    quantity,
                    quantity_max,
                    regen_rate,
                    quality,
                    accessible,
                    recovery_pulse,
                    season,
                )| {
                    let dist = distance(&pos.0, node_pos);
                    let noise_factor = estimate_noise_factor(dist, effective_noise_range);
                    // Apply noise to quantity and quality estimates
                    let noise_offset: f32 = if noise_factor > 0.0 {
                        rngs.perception().random_range(-noise_factor..noise_factor)
                    } else {
                        0.0
                    };
                    let est_quantity = (*quantity * (1.0 + noise_offset)).max(0.0);
                    let est_quality = (*quality * (1.0 + noise_offset * 0.5)).clamp(0.0, 1.0);

                    VisibleResource {
                        node_id: *node_id,
                        position: *node_pos,
                        resource_type: rtype.to_string(),
                        estimated_quantity: est_quantity,
                        estimated_quality: est_quality,
                        accessible: *accessible && !leviathan_zones.contains(zone_id),
                        being_gathered_by: node_gatherer.get(node_id).copied(),
                        zone_id: Some(*zone_id),
                        quantity_max: Some(*quantity_max),
                        regen_rate: Some(*regen_rate),
                        recovery_interval_ticks: recovery_pulse.map(|pulse| pulse.interval_ticks),
                        recovery_amount: recovery_pulse.map(|pulse| pulse.amount),
                        season_period_ticks: season.as_ref().and_then(|value| value.period_ticks),
                        season_multipliers: season
                            .as_ref()
                            .map(|value| [value.multipliers[0], value.multipliers[1]]),
                        season_cycle_multipliers: season.as_ref().and_then(|value| {
                            (value.multipliers.len() > 2).then(|| value.multipliers.clone())
                        }),
                        current_season: season.as_ref().and_then(|value| {
                            (value.calendar.as_deref() == Some("world"))
                                .then(|| config.0.world_seasons.as_ref())
                                .flatten()
                                .map(|calendar| {
                                    calendar.phases[calendar.phase_index_at(clock.tick)]
                                        .name
                                        .clone()
                                })
                        }),
                    }
                },
            )
            .collect();

        // Range alone is insufficient for zone-scoped actions: while an agent
        // is just outside an endpoint on a route it can still be within the
        // Euclidean gather/interact radius, but apply_gather/apply_deposit
        // correctly reject it until AgentLocation::InZone.  Keep the exported
        // affordances executable-now rather than advertising those doomed
        // calls near route endpoints.
        let in_zone = can_offer_zone_actions(location);

        // can_gather: in a zone, accessible node within range, quantity, empty slot
        let has_empty_slot = inventory.has_empty_slot();
        let can_gather: Vec<GatherTarget> = if in_zone && has_empty_slot && !exhausted.0 {
            all_nodes
                .iter()
                .filter(
                    |(_, node_pos, zone_id, _, quantity, _, _, _, accessible, _, _)| {
                        *accessible
                            && !leviathan_zones.contains(zone_id)
                            && *quantity > 0.0
                            && distance(&pos.0, node_pos) <= gather_range
                    },
                )
                .map(
                    |(node_id, node_pos, _, rtype, quantity, _, _, quality, _, _, _)| {
                        let dist = distance(&pos.0, node_pos);
                        let noise_factor = estimate_noise_factor(dist, effective_noise_range);
                        let noise_offset: f32 = if noise_factor > 0.0 {
                            rngs.perception().random_range(-noise_factor..noise_factor)
                        } else {
                            0.0
                        };

                        GatherTarget {
                            node_id: *node_id,
                            resource_type: rtype.to_string(),
                            position: *node_pos,
                            estimated_quantity: (*quantity * (1.0 + noise_offset)).max(0.0),
                            estimated_quality: (*quality * (1.0 + noise_offset * 0.5))
                                .clamp(0.0, 1.0),
                        }
                    },
                )
                .collect()
        } else {
            vec![]
        };

        // can_process: find processing stations in range with open slots, list inventory slots with raw resources
        let interact_range = params.0.interact_range;
        let recipe_choices: Vec<ProcessRecipeChoice> = {
            let tree = config.0.tech_tree.as_ref();
            let state = tech_state.as_deref();
            let built_in_recipes_enabled = params.0.geothermal_fuel_recipe;
            let registry = crate::content_registry::builtin()
                .expect("built-in content registry validated at episode loading");
            inventory
                .slots
                .iter()
                .enumerate()
                .filter_map(|(slot, item)| item.as_ref().map(|item| (slot, item.item_type.clone())))
                .flat_map(|(slot, item_type)| {
                    let custom_input = matches!(&item_type, ItemType::Custom(_));
                    registry
                        .processing_recipes(item_type.clone())
                        .filter(move |(recipe, _)| {
                            (built_in_recipes_enabled || custom_input)
                                && tree.is_none_or(|tree| tree.recipe_available(state, &recipe.id))
                        })
                        .map(move |(recipe, output)| {
                            let yield_multiplier = tree.zip(state).map_or(1.0, |(tree, state)| {
                                state.recipe_yield_multiplier(tree, &recipe.id)
                            });
                            let output_item = registry.item_name(&output);
                            ProcessRecipeChoice {
                                input_slot: slot as u32,
                                recipe_id: recipe.id.clone(),
                                output_item,
                                yield_factor: recipe.yield_factor * yield_multiplier,
                                additional_inputs: registry
                                    .processing_recipe_additional_inputs(&item_type, &recipe.id)
                                    .expect("validated recipe ingredients have item types")
                                    .into_iter()
                                    .map(|(item_type, quantity_per_input)| {
                                        ProcessRecipeIngredient {
                                            item_type: registry.item_name(&item_type),
                                            quantity_per_input,
                                        }
                                    })
                                    .collect(),
                            }
                        })
                })
                .collect()
        };
        let can_process: Vec<ProcessTarget> = if !exhausted.0 {
            if let Some((outpost_pos, total_slots, occupied, operational, _has_depot)) =
                outpost_info
            {
                if operational
                    && occupied < total_slots
                    && distance(&pos.0, &outpost_pos) <= interact_range
                {
                    let processable_slots: Vec<u32> = inventory
                        .slots
                        .iter()
                        .enumerate()
                        .filter(|(_, s)| {
                            s.as_ref().is_some_and(|item| {
                                crate::content_registry::item_is_raw(&item.item_type)
                            })
                        })
                        .map(|(i, _)| i as u32)
                        .collect();
                    if !processable_slots.is_empty() {
                        vec![ProcessTarget {
                            station_id: 0, // outpost station id
                            position: outpost_pos,
                            open_slots: total_slots - occupied,
                            processable_inventory_slots: processable_slots,
                            recipes: recipe_choices.clone(),
                        }]
                    } else {
                        vec![]
                    }
                } else {
                    vec![]
                }
            } else {
                vec![]
            }
        } else {
            vec![]
        };

        // can_deposit: find outpost/depot in range, list which inventory slots hold items the target accepts
        let can_deposit: Vec<DepositTarget> =
            if let Some((outpost_pos, _total, _occ, _op, has_depot)) = outpost_info {
                if in_zone && distance(&pos.0, &outpost_pos) <= interact_range {
                    let mut targets = vec![];

                    // Outpost subsystem buffers accept processed goods
                    let depositable_subsystem: Vec<u32> = inventory
                        .slots
                        .iter()
                        .enumerate()
                        .filter(|(_, s)| {
                            s.as_ref().is_some_and(|item| {
                                matches!(
                                    item.item_type,
                                    ItemType::HeatCell
                                        | ItemType::FuelRod
                                        | ItemType::FilterCompound
                                )
                            })
                        })
                        .map(|(i, _)| i as u32)
                        .collect();
                    let depositable_outpost: Vec<u32> = inventory
                        .slots
                        .iter()
                        .enumerate()
                        .filter(|(_, slot)| {
                            slot.as_ref().is_some_and(|item| {
                                let buffer = crate::content_registry::outpost_buffer_for_item(
                                    &item.item_type,
                                );
                                buffer.is_some_and(|buffer| {
                                    crate::content_registry::outpost_buffer_can_accept(
                                        buffer,
                                        base_status.power.health,
                                    )
                                }) || (buffer.is_none()
                                    && crate::systems::simulation::is_custom_delivery_goal(
                                        Some(&config.0),
                                        &item.item_type,
                                    ))
                            })
                        })
                        .map(|(i, _)| i as u32)
                        .collect();
                    if !depositable_outpost.is_empty() {
                        let mut accepts = vec![
                            "HeatCell".to_string(),
                            "FuelRod".to_string(),
                            "FilterCompound".to_string(),
                        ];
                        for id in depositable_outpost.iter().filter_map(|slot| {
                            inventory
                                .slots
                                .get(*slot as usize)
                                .and_then(Option::as_ref)
                                .and_then(|item| match &item.item_type {
                                    ItemType::Custom(id) => Some(id.clone()),
                                    _ => None,
                                })
                        }) {
                            if !accepts.contains(&id) {
                                accepts.push(id);
                            }
                        }
                        targets.push(DepositTarget {
                            target_id: 0, // outpost
                            target_type: "outpost".to_string(),
                            position: outpost_pos,
                            accepts,
                            depositable_inventory_slots: depositable_outpost,
                        });
                    }

                    // Extraction depot accepts processed goods for stockpiling,
                    // and the registry goods an opt-in config requires.
                    let mut depot_accepts = vec![
                        "HeatCell".to_string(),
                        "FuelRod".to_string(),
                        "FilterCompound".to_string(),
                    ];
                    let mut depositable_depot = depositable_subsystem;
                    if let crate::config::GameMode::Extraction(ext) = &config.0.game_mode
                        && !ext.required_goods.is_empty()
                    {
                        depot_accepts
                            .extend(ext.required_goods.keys().map(ItemType::observation_id));
                        depositable_depot = inventory
                            .slots
                            .iter()
                            .enumerate()
                            .filter(|(_, slot)| {
                                slot.as_ref().is_some_and(|item| {
                                    matches!(
                                        item.item_type,
                                        ItemType::HeatCell
                                            | ItemType::FuelRod
                                            | ItemType::FilterCompound
                                    ) || ext.required_goods.contains_key(&item.item_type)
                                })
                            })
                            .map(|(i, _)| i as u32)
                            .collect();
                    }
                    if has_depot && !depositable_depot.is_empty() {
                        targets.push(DepositTarget {
                            target_id: 1, // depot
                            target_type: "extraction_depot".to_string(),
                            position: outpost_pos,
                            accepts: depot_accepts,
                            depositable_inventory_slots: depositable_depot,
                        });
                    }

                    targets
                } else {
                    vec![]
                }
            } else {
                vec![]
            };

        let at_cache = location.in_zone().map(|zone| zone.0) == Some(config.0.outpost.zone_id)
            && !(hidden && quarantine_cfg.blocks_work && until_of(agent_id.0).is_some())
            && outpost_info.is_some_and(|(center, ..)| distance(&pos.0, &center) <= interact_range);
        let can_store_raw: Vec<u32> = if at_cache
            && raw_cache.as_ref().is_some_and(|c| {
                c.slots.iter().any(Option::is_none)
                    && config
                        .0
                        .outpost
                        .raw_cache_unit_capacity
                        .is_none_or(|limit| c.stored_units() < u64::from(limit))
            }) {
            inventory
                .slots
                .iter()
                .enumerate()
                .filter_map(|(i, slot)| {
                    slot.as_ref()
                        .is_some_and(|item| crate::content_registry::item_is_raw(&item.item_type))
                        .then_some(i as u32)
                })
                .collect()
        } else {
            Vec::new()
        };
        let can_take_raw: Vec<u32> = if at_cache && inventory.has_empty_slot() {
            raw_cache
                .as_ref()
                .map(|c| {
                    c.slots
                        .iter()
                        .enumerate()
                        .filter_map(|(i, slot)| slot.is_some().then_some(i as u32))
                        .collect()
                })
                .unwrap_or_default()
        } else {
            Vec::new()
        };
        let raw_slots: Vec<u32> = inventory
            .slots
            .iter()
            .enumerate()
            .filter_map(|(slot, item)| {
                item.as_ref()
                    .is_some_and(|item| crate::content_registry::item_is_raw(&item.item_type))
                    .then_some(slot as u32)
            })
            .collect();
        let mut can_give_raw: Vec<RawHandoffTarget> = if params.0.direct_raw_handoff
            && !raw_slots.is_empty()
            && !(hidden && quarantine_cfg.blocks_work && until_of(agent_id.0).is_some())
            && !gathering_agents
                .iter()
                .any(|(id, _, ongoing)| id.0 == agent_id.0 && ongoing.is_some())
        {
            all_agents
                .iter()
                .filter(|(id, other_pos, _, _)| {
                    *id != agent_id.0
                        && distance(&pos.0, other_pos)
                            <= params.0.interact_range.min(effective_perception)
                })
                .map(|(id, other_pos, _, _)| RawHandoffTarget {
                    agent_id: *id,
                    position: *other_pos,
                    raw_inventory_slots: raw_slots.clone(),
                })
                .collect()
        } else {
            Vec::new()
        };
        can_give_raw.sort_by_key(|target| target.agent_id);

        // Visible fauna: stalkers only visible if within 30% of perception range
        // or in Attacking/Retreating state
        let visible_fauna: Vec<VisibleFauna> = all_fauna
            .iter()
            .filter(|(_, fpos, _, ftype, fbehavior, _, _)| {
                let dist = distance(&pos.0, fpos);
                if dist > effective_perception {
                    return false;
                }
                match ftype {
                    FaunaType::Stalker => {
                        let visibility_range = effective_perception * 0.3;
                        dist <= visibility_range
                            || **fbehavior == FaunaBehavior::Attacking
                            || **fbehavior == FaunaBehavior::Retreating
                    }
                    _ => true,
                }
            })
            .map(|(fid, fpos, fzone, ftype, fbehavior, target, extras)| {
                let type_str = match ftype {
                    FaunaType::Forager => "forager",
                    FaunaType::SeedCarrier => "seed_carrier",
                    FaunaType::Grazer => "grazer",
                    FaunaType::Stalker => "stalker",
                    FaunaType::Leviathan => "leviathan",
                };
                let behavior_str = match fbehavior {
                    FaunaBehavior::Foraging => "foraging",
                    FaunaBehavior::Dormant => "dormant",
                    FaunaBehavior::Patrolling => "patrolling",
                    FaunaBehavior::Alert => "alert",
                    FaunaBehavior::Hunting => "hunting",
                    FaunaBehavior::Attacking => "attacking",
                    FaunaBehavior::Retreating => "retreating",
                    FaunaBehavior::Lurking => "lurking",
                };
                VisibleFauna {
                    fauna_id: *fid,
                    position: *fpos,
                    current_zone: *fzone,
                    fauna_type: fauna_schedule
                        .as_ref()
                        .and_then(|schedule| schedule.species_by_fauna_id.get(fid))
                        .cloned()
                        .unwrap_or_else(|| type_str.to_string()),
                    behavior_state: behavior_str.to_string(),
                    apparent_target: *target,
                    departs_in_ticks: extras.departs_in_ticks,
                    repel_points: extras.repel_points,
                    repel_window_remaining: extras.repel_window_remaining,
                    strike_ready: extras.strike_ready,
                }
            })
            .collect();

        // can_repel: check if agent is in a zone with a leviathan
        // The zone the scientist stands in: none on a route, whatever
        // CurrentZone still says, as apply_repel reads it (D15).
        let repel_zone = location
            .in_zone()
            .map(|z| z.0)
            .filter(|z| leviathan_zones.contains(z));
        let can_repel = if let Some(agent_zone_id) = repel_zone {
            let fauna_cfg = &config.0.fauna;
            // Find the leviathan's repel accumulator for this zone
            let mut current_points = 0u32;
            let mut ticks_remaining = None;
            for (_, _, cz, ft, _, _, accum_opt, _) in fauna_query.iter() {
                if *ft == FaunaType::Leviathan && cz.0.0 == agent_zone_id {
                    if let Some(accum) = accum_opt {
                        // Count distinct contributors within the window
                        let valid: Vec<_> = accum
                            .contributors
                            .iter()
                            .filter(|(_, tick)| clock.tick.saturating_sub(*tick) < accum.window)
                            .collect();
                        current_points = valid.len() as u32;
                        // Ticks remaining in oldest contribution's window
                        if let Some((_, oldest_tick)) = valid.first() {
                            let elapsed = clock.tick.saturating_sub(*oldest_tick);
                            ticks_remaining = Some((accum.window.saturating_sub(elapsed)) as u32);
                        }
                    }
                    break;
                }
            }
            Some(RepelInfo {
                in_leviathan_zone: true,
                leviathan_zone: Some(agent_zone_id),
                current_repel_points: current_points,
                repel_threshold: fauna_cfg.repel_threshold,
                ticks_remaining_in_window: ticks_remaining,
            })
        } else {
            None
        };

        // Compute can_send_message: bandwidth remaining and agents in comm
        // range. Uses the same effective-range computation as message
        // delivery (min-route-distance floor, relay bonus) so the
        // observation cannot report peers unreachable when delivery would
        // succeed (#30).
        let agent_zone_interference = zone_interference.get(&zone.0.0).copied().unwrap_or(0.0);
        let weather_comm_multiplier = config.0.weather.as_ref().map_or(1.0, |weather| {
            weather.comm_range_multiplier_in_zone(clock.tick, zone.0.0, config.0.outpost.zone_id)
        });
        let research_comm_multiplier = config
            .0
            .tech_tree
            .as_ref()
            .zip(tech_state.as_deref())
            .map_or(1.0, |(tree, state)| {
                state.communication_range_multiplier(tree)
            });
        let effective_comm_range = crate::systems::communication::effective_comm_range_with_weather(
            &config.0,
            &params.0,
            &power_status,
            agent_zone_interference,
            extraction_pollution
                .as_ref()
                .map_or(0.0, |pollution| pollution.level(zone.0.0)),
            weather_comm_multiplier * research_comm_multiplier,
            comm_relay_zones.contains(&zone.0.0),
        );
        let agents_in_comm_range: Vec<u32> = all_agents
            .iter()
            .filter(|(id, other_pos, _, _)| {
                *id != agent_id.0 && distance(&pos.0, other_pos) <= effective_comm_range
            })
            .map(|(id, _, _, _)| *id)
            .collect();
        let can_send_message = Some(SendMessageInfo {
            bandwidth_remaining: bandwidth.remaining,
            agents_in_comm_range,
        });

        // Visible structures: within perception range
        let visible_structures: Vec<VisibleStructure> = all_structures
            .iter()
            .filter(|(_, spos, _, _, _, _)| distance(&pos.0, spos) <= effective_perception)
            .map(
                |(sid, spos, stype, health_frac, _, operational)| VisibleStructure {
                    structure_id: *sid,
                    position: *spos,
                    structure_type: match stype {
                        StructureType::FieldStation => "FieldStation",
                        StructureType::CommRelay => "CommRelay",
                    }
                    .to_string(),
                    health_fraction: *health_frac,
                    operational: *operational,
                    repair_material_item: crate::content_registry::builtin()
                        .expect("validated content registry")
                        .repair_material_item_id(*stype)
                        .filter(|item| *item != "building_material")
                        .map(str::to_owned),
                },
            )
            .collect();

        // can_build: report the cost item and affordability for each structure
        let can_build = if !exhausted.0 {
            let registry = crate::content_registry::builtin().expect("validated content registry");
            let station_cost = registry
                .building_material_cost(StructureType::FieldStation)
                .expect("registered building");
            let relay_cost = registry
                .building_material_cost(StructureType::CommRelay)
                .expect("registered building");
            let station_item = registry
                .building_material_item(StructureType::FieldStation)
                .expect("registered building material");
            let relay_item = registry
                .building_material_item(StructureType::CommRelay)
                .expect("registered building material");
            let material_count = |item_type: &ItemType| -> u32 {
                inventory
                    .slots
                    .iter()
                    .filter_map(|slot| slot.as_ref())
                    .filter(|item| &item.item_type == item_type)
                    .map(|item| item.quantity)
                    .sum()
            };
            let station_materials = material_count(&station_item);
            let relay_materials = material_count(&relay_item);
            let all_materials = if station_item == relay_item {
                station_materials
            } else {
                station_materials.saturating_add(relay_materials)
            };
            let has_materials = all_materials > 0;
            let station_duration = registry
                .building_duration_override_ticks(StructureType::FieldStation)
                .map(|_| config.0.params.build_duration_field_station);
            let relay_duration = registry
                .building_duration_override_ticks(StructureType::CommRelay)
                .map(|_| config.0.params.build_duration_comm_relay);
            let buildable = vec![
                BuildableInfo {
                    structure_type: "FieldStation".to_string(),
                    material_cost: station_cost,
                    material_item: registry
                        .building_material_item_id(StructureType::FieldStation)
                        .expect("registered building")
                        .to_string(),
                    can_afford: station_materials >= station_cost,
                    unlocked: config.0.tech_tree.as_ref().is_none_or(|tree| {
                        tree.structure_available(tech_state.as_deref(), StructureType::FieldStation)
                    }),
                    duration_ticks: station_duration,
                },
                BuildableInfo {
                    structure_type: "CommRelay".to_string(),
                    material_cost: relay_cost,
                    material_item: registry
                        .building_material_item_id(StructureType::CommRelay)
                        .expect("registered building")
                        .to_string(),
                    can_afford: relay_materials >= relay_cost,
                    unlocked: config.0.tech_tree.as_ref().is_none_or(|tree| {
                        tree.structure_available(tech_state.as_deref(), StructureType::CommRelay)
                    }),
                    duration_ticks: relay_duration,
                },
            ];
            Some(BuildInfo {
                has_materials,
                material_quantity: all_materials,
                buildable,
            })
        } else {
            None
        };

        // can_repair: structures within interact_range with health < max
        let can_repair: Vec<RepairTarget> = if !exhausted.0 {
            let registry = crate::content_registry::builtin().expect("validated content registry");
            all_structures
                .iter()
                .filter(|(_, spos, stype, health_frac, _, _)| {
                    let repair_material = registry
                        .repair_material_item(*stype)
                        .expect("registered structure repair material");
                    distance(&pos.0, spos) <= interact_range
                        && *health_frac < 1.0
                        && inventory.slots.iter().any(|slot| {
                            slot.as_ref().is_some_and(|item| {
                                item.item_type == repair_material && item.quantity > 0
                            })
                        })
                })
                .map(|(sid, spos, stype, health_frac, _, _)| RepairTarget {
                    structure_id: *sid,
                    structure_type: match stype {
                        StructureType::FieldStation => "FieldStation",
                        StructureType::CommRelay => "CommRelay",
                    }
                    .to_string(),
                    material_item: registry
                        .repair_material_item_id(*stype)
                        .expect("registered structure repair material")
                        .to_string(),
                    position: *spos,
                    health_fraction: *health_frac,
                })
                .collect()
        } else {
            vec![]
        };

        let can_maintain: Vec<String> = if config.0.outpost.maintenance_enabled
            && !exhausted.0
            && location.in_zone().map(|zone| zone.0) == Some(config.0.outpost.zone_id)
            && outpost_info.is_some_and(|(center, ..)| distance(&pos.0, &center) <= interact_range)
            && inventory.slots.iter().any(|slot| {
                slot.as_ref().is_some_and(|item| {
                    item.item_type == ItemType::BuildingMaterial && item.quantity > 0
                })
            })
            && !(hidden && quarantine_cfg.blocks_work && until_of(agent_id.0).is_some())
        {
            [
                ("Thermal", base_status.thermal.health),
                ("Power", base_status.power.health),
                ("Biofilter", base_status.biofilter.health),
            ]
            .into_iter()
            .filter_map(|(name, health)| (health < 100.0).then_some(name.to_string()))
            .collect()
        } else {
            Vec::new()
        };

        // Add field stations to can_process
        let mut can_process_with_stations = can_process;
        if !exhausted.0 {
            let processable_slots: Vec<u32> = inventory
                .slots
                .iter()
                .enumerate()
                .filter(|(_, s)| {
                    s.as_ref()
                        .is_some_and(|item| crate::content_registry::item_is_raw(&item.item_type))
                })
                .map(|(i, _)| i as u32)
                .collect();
            if !processable_slots.is_empty() {
                for (sid, spos, stype, _health_frac, _, operational) in &all_structures {
                    if *stype == StructureType::FieldStation
                        && *operational
                        && distance(&pos.0, spos) <= interact_range
                    {
                        // Keep legacy one-slot offers unchanged; multi-slot
                        // candidates expose the live remaining capacity.
                        let open_slots = if configured_station_slots > 1 {
                            station_open_slots.get(sid).copied().unwrap_or(0)
                        } else {
                            1
                        };
                        if open_slots == 0 {
                            continue;
                        }
                        can_process_with_stations.push(ProcessTarget {
                            station_id: *sid as u64,
                            position: *spos,
                            open_slots,
                            processable_inventory_slots: processable_slots.clone(),
                            recipes: recipe_choices.clone(),
                        });
                    }
                }
            }
        }

        // Collect received messages for this agent
        let agent_messages = inbox_messages.remove(&agent_id.0).unwrap_or_default();

        // Filter disaster events by perception range
        let agent_zone_id = zone.0.0;
        let visible_zone_ids: std::collections::HashSet<u32> =
            visible_zones.iter().map(|zone| zone.zone_id).collect();
        let scenario_pollution_progress = match &config.0.game_mode {
            crate::config::GameMode::Scenario(scenario) => {
                // The field is present whenever the mission has such a goal,
                // listing only the target zones this seat can see.
                let mut has_goal = false;
                let mut progress = Vec::new();
                for criterion in &scenario.success_criteria {
                    criterion.visit_leaves(&mut |criterion| {
                        if let crate::config::ScenarioCriterion::CleanZonePollution {
                            zone_id,
                            max_level,
                        } = criterion
                        {
                            has_goal = true;
                            if visible_zone_ids.contains(zone_id) {
                                progress.push(ScenarioPollutionProgress {
                                    zone_id: *zone_id,
                                    current_level: extraction_pollution
                                        .as_deref()
                                        .map_or(0.0, |pollution| pollution.level(*zone_id)),
                                    max_level: *max_level,
                                });
                            }
                        }
                    });
                }
                has_goal.then_some(progress)
            }
            _ => None,
        };
        let mut filtered_events: Vec<serde_json::Value> = disaster_event_values
            .iter()
            .filter(|ev| {
                let event_zones = ev
                    .get("zones")
                    .and_then(|v| v.as_array())
                    .map(|arr| {
                        arr.iter()
                            .filter_map(|z| z.as_u64().map(|n| n as u32))
                            .collect::<Vec<_>>()
                    })
                    .unwrap_or_default();
                if event_zones.contains(&agent_zone_id) {
                    return true;
                }
                for (zid, zpos, _, _, _, _, _) in zones.iter() {
                    if event_zones.contains(&zid.0)
                        && distance(&pos.0, &zpos.0) <= effective_perception
                    {
                        return true;
                    }
                }
                false
            })
            .filter_map(|event| visible_disaster_event(event, &visible_zone_ids))
            .collect();

        // Include non-disaster sim events filtered by perception range
        for ev in &sim_event_values {
            // A zone can be wider than a seat's sight. Forager activity is
            // local to its body or food node, even for a seat in that zone.
            let event_type = ev.get("event_type").and_then(|v| v.as_str());
            if matches!(
                event_type,
                Some("forager_fed" | "seed_carrier_fed" | "seed_carrier_dispersed")
            ) {
                let node_id = ev
                    .get("data")
                    .and_then(|d| d.get("resource_node"))
                    .and_then(|v| v.as_u64());
                let source_node_id = ev
                    .get("data")
                    .and_then(|d| d.get("source_node"))
                    .and_then(|v| v.as_u64());
                let fauna_id = ev
                    .get("data")
                    .and_then(|d| d.get("fauna_id"))
                    .and_then(|v| v.as_u64());
                if !visible_resources
                    .iter()
                    .any(|node| Some(node.node_id) == node_id)
                    || (event_type == Some("seed_carrier_dispersed")
                        && !visible_resources
                            .iter()
                            .any(|node| Some(node.node_id) == source_node_id))
                    || !visible_fauna
                        .iter()
                        .any(|fauna| Some(u64::from(fauna.fauna_id)) == fauna_id)
                {
                    continue;
                }
            }
            if event_type == Some("fauna_spawned")
                && ev
                    .get("data")
                    .and_then(|d| d.get("fauna_type"))
                    .and_then(|v| v.as_str())
                    .is_some_and(|kind| {
                        matches!(kind, "forager" | "seed_carrier")
                            || config
                                .0
                                .fauna
                                .forager_species
                                .iter()
                                .any(|species| species.id == kind)
                    })
            {
                let fauna_id = ev
                    .get("data")
                    .and_then(|d| d.get("fauna_id"))
                    .and_then(|v| v.as_u64());
                if !visible_fauna
                    .iter()
                    .any(|fauna| Some(u64::from(fauna.fauna_id)) == fauna_id)
                {
                    continue;
                }
            }
            if ev.get("event_type").and_then(|v| v.as_str()) == Some("forager_born")
                && !forager_birth_is_visible(ev, &visible_fauna)
            {
                continue;
            }
            // Cargo loss reveals a private inventory slot. Only its owner
            // receives it, even when teammates share the same zone.
            if ev.get("event_type").and_then(|v| v.as_str()) == Some("inventory_decayed")
                && ev
                    .get("data")
                    .and_then(|data| data.get("agent"))
                    .and_then(|agent| agent.as_u64())
                    != Some(u64::from(agent_id.0))
            {
                continue;
            }
            let event_zone = ev.get("zone").and_then(|v| v.as_u64()).map(|n| n as u32);
            let visible = match event_zone {
                Some(ez) if ez == agent_zone_id => true,
                Some(ez) => {
                    // Check if the event's zone center is within perception range
                    all_zone_data.iter().any(|(zid, zcenter, _)| {
                        *zid == ez && distance(&pos.0, zcenter) <= effective_perception
                    })
                }
                None => true, // Events without a zone are always visible
            };
            if visible {
                filtered_events.push(ev.clone());
            }
        }

        let obs = Observation {
            tick: clock.tick,
            sim_time: clock.sim_time,
            self_state: Some(self_state),
            last_action_outcome: Some(ActionOutcomeWire {
                action_submitted: ActionSummaryWire {
                    action_type: action_outcome.action_submitted.action_type.clone(),
                    target: action_outcome.action_submitted.target,
                },
                action_executed: ActionSummaryWire {
                    action_type: action_outcome.action_executed.action_type.clone(),
                    target: action_outcome.action_executed.target,
                },
                result: action_outcome.result.as_str().to_string(),
                detail: action_outcome.detail.clone(),
                outcome_tick: action_outcome.outcome_tick,
                // Published only on the tick the interrupt was recorded; the
                // sidecar survives same-tick outcome overwrites (#182, #185).
                interrupted_prior: interrupted_prior
                    .and_then(|prior| prior.wire_for_tick(clock.tick)),
            }),
            available_actions: AvailableActions {
                can_move: true,
                can_interact,
                can_gather,
                can_process: can_process_with_stations,
                can_deposit,
                can_repel,
                can_send_message,
                can_build,
                can_repair,
                can_maintain,
                // P4: in the station zone, not quarantined, not exhausted.
                can_quarantine: (hidden
                    && location.in_zone().map(|z| z.0) == Some(config.0.outpost.zone_id)
                    && until_of(agent_id.0).is_none()
                    && !exhausted.0
                    && !quarantine_targets.is_empty())
                .then(|| QuarantineInfo {
                    targets: quarantine_targets.clone(),
                    file_ticks: quarantine_cfg.file_ticks,
                    duration_ticks: quarantine_cfg.duration_ticks,
                }),
                can_set_team_marker: team_markers.as_ref().and_then(|board| {
                    (location.in_zone().is_some() && until_of(agent_id.0).is_none()).then_some(
                        TeamMarkerInfo {
                            ttl_ticks: board.ttl_ticks,
                            max_text_bytes: 64,
                        },
                    )
                }),
                can_publish_route: shared_routes
                    .as_ref()
                    .map(|board| {
                        if until_of(agent_id.0).is_some() {
                            return Vec::new();
                        }
                        visible_routes
                            .iter()
                            .filter(|route| {
                                board.by_route.contains_key(&route.route_id)
                                    || board.by_route.len() < board.max_entries as usize
                            })
                            .map(|route| route.route_id)
                            .collect()
                    })
                    .unwrap_or_default(),
                can_store_raw,
                can_take_raw,
                can_give_raw,
            },
            visible_agents,
            visible_zones,
            visible_routes,
            visible_resources,
            visible_fauna,
            visible_structures,
            base_status: base_status.clone(),
            messages: agent_messages,
            events: filtered_events,
            message_receipts: receipts_by_agent.remove(&agent_id.0).unwrap_or_default(),
            station_log: station_log.clone(),
            quarantined_until: quarantined_until.clone(),
            team_markers: marker_views.clone(),
            raw_cache: raw_cache_view.clone(),
            shared_routes: shared_route_views.clone(),
            research_unlocked: tech_state
                .as_ref()
                .map(|state| state.unlocked.iter().cloned().collect()),
            research_revealed_effects: tech_state.as_ref().and_then(|state| {
                config
                    .0
                    .tech_tree
                    .as_ref()
                    .filter(|tree| tree.has_hidden_effects())
                    .map(|tree| tree.revealed_hidden_effects(state))
            }),
            own_movement_speed: (!config.0.agents.movement_speed_multipliers.is_empty()
                || has_research_movement_speed)
                .then(|| {
                    params.0.movement_speed
                        * config.0.agents.movement_speed_multiplier(agent_id.0)
                        * research_movement_speed_multiplier
                }),
            own_comm_range: (research_comm_multiplier > 1.0).then_some(effective_comm_range),
            own_perception_range: (!config.0.agents.perception_ranges.is_empty())
                .then_some(perception.0),
            own_gather_duration_ticks: (!config.0.agents.gather_speed_multipliers.is_empty()).then(
                || {
                    config
                        .0
                        .agents
                        .gather_duration_for(agent_id.0, params.0.gather_duration)
                },
            ),
            own_process_duration_ticks: (!config.0.agents.process_speed_multipliers.is_empty())
                .then(|| {
                    config
                        .0
                        .agents
                        .process_duration_for(agent_id.0, params.0.process_duration)
                }),
            scenario_item_progress: scenario_item_progress.clone(),
            scenario_structure_progress: scenario_structure_progress.clone(),
            scenario_structure_health_progress: scenario_structure_health_progress.clone(),
            scenario_pollution_progress,
        };

        if !publish {
            continue;
        }
        if let Some(local) = sink.local.as_mut() {
            local.observations.push((agent_id.0, obs));
            continue;
        }
        #[cfg(feature = "native-net")]
        if let Some(sockets) = sink.sockets.as_ref() {
            let payload = net::serialize_observation(
                &obs,
                sockets.use_json,
                config.0.outpost.maintenance_enabled,
                config.0.shared_routes.is_some(),
                params.0.direct_raw_handoff,
                !config.0.agents.movement_speed_multipliers.is_empty(),
                !config.0.map.interactions.is_empty(),
            );
            let msg = net::build_obs_message(agent_id.0, clock.tick, &payload);

            if let Err(e) = sockets.obs_pub.send(&msg, zmq::DONTWAIT)
                && e != zmq::Error::EAGAIN
            {
                eprintln!("thaw: obs pub send error: {}", e);
            }
        }
    }
}

/// Publish global state to the ZMQ state PUB socket.
#[cfg(feature = "native-net")]
pub fn export_global_state(
    clock: Res<SimClock>,
    sockets: Option<Res<ZmqSockets>>,
    zones: Query<&ThawState, With<ZoneId>>,
    agents: Query<&AgentId>,
    outpost: Query<&Integrity, With<Outpost>>,
    fauna_query: Query<&FaunaId>,
    disaster_tracker: Res<DisasterTracker>,
) {
    let Some(sockets) = sockets else { return };
    let zone_count = zones.iter().count() as f32;
    let thaw_progress = if zone_count > 0.0 {
        zones.iter().map(|t| t.level).sum::<f32>() / zone_count
    } else {
        0.0
    };

    let base_integrity = outpost.iter().next().map(|i| i.0).unwrap_or(0.0);

    let active_disasters: Vec<String> = disaster_tracker
        .active_temporary
        .iter()
        .map(|d| format!("{} zones={:?}", d.effect_type, d.zones))
        .collect();

    let state = GlobalState {
        tick: clock.tick,
        sim_time: clock.sim_time,
        base_integrity,
        thaw_progress,
        agent_count: agents.iter().count() as u32,
        active_disasters,
        fauna_count: fauna_query.iter().count() as u32,
    };

    let payload = net::serialize(&state, sockets.use_json);
    let msg = net::build_state_message(clock.tick, &payload);

    if let Err(e) = sockets.state_pub.send(&msg, zmq::DONTWAIT)
        && e != zmq::Error::EAGAIN
    {
        eprintln!("thaw: state pub send error: {}", e);
    }
}

#[allow(clippy::type_complexity)]
pub(crate) fn build_base_status(
    outpost: &Query<(
        &Outpost,
        &Position,
        &ThermalRegulator,
        &PowerGenerator,
        &Biofilter,
        &ProcessingStation,
        &Integrity,
        &ContaminationLevel,
        Option<&ExtractionDepot>,
    )>,
    config: &crate::config::EpisodeConfig,
    current_tick: u64,
) -> BaseStatus {
    if let Some((_, _, thermal, power, biofilter, station, integrity, contamination, depot)) =
        outpost.iter().next()
    {
        // Extract extraction requirements and ticks_until_extraction from config
        let (req_heat, req_fuel, req_filter, ticks_until) = match &config.game_mode {
            crate::config::GameMode::Extraction(ext) => (
                ext.required_heat_cells,
                ext.required_fuel_rods,
                ext.required_filter_compound,
                ext.extraction_tick.saturating_sub(current_tick),
            ),
            _ => (0, 0, 0, 0),
        };

        BaseStatus {
            integrity: integrity.0,
            thermal: SubsystemStatus {
                buffer: thermal.buffer,
                buffer_max: thermal.buffer_max,
                health: thermal.health,
                operational: thermal.health > 0.0 && thermal.buffer > 0.0,
            },
            power: SubsystemStatus {
                buffer: power.buffer,
                buffer_max: power.buffer_max,
                health: power.health,
                operational: power.health > 0.0 && power.buffer > 0.0,
            },
            biofilter: SubsystemStatus {
                buffer: biofilter.buffer,
                buffer_max: biofilter.buffer_max,
                health: biofilter.health,
                operational: biofilter.health > 0.0 && biofilter.buffer > 0.0,
            },
            contamination_level: contamination.0,
            processing_station: ProcessingStationStatus {
                total_slots: station.slots,
                occupied_slots: station.occupied,
                operational: station.operational,
            },
            extraction_depot: depot.map(|d| ExtractionDepotStatus {
                heat_cells: StoredVsRequired {
                    stored: d.heat_cells,
                    required: req_heat,
                },
                fuel_rods: StoredVsRequired {
                    stored: d.fuel_rods,
                    required: req_fuel,
                },
                filter_compound: StoredVsRequired {
                    stored: d.filter_compound,
                    required: req_filter,
                },
                ticks_until_extraction: ticks_until,
            }),
        }
    } else {
        BaseStatus {
            integrity: 0.0,
            thermal: SubsystemStatus {
                buffer: 0.0,
                buffer_max: 0.0,
                health: 0.0,
                operational: false,
            },
            power: SubsystemStatus {
                buffer: 0.0,
                buffer_max: 0.0,
                health: 0.0,
                operational: false,
            },
            biofilter: SubsystemStatus {
                buffer: 0.0,
                buffer_max: 0.0,
                health: 0.0,
                operational: false,
            },
            contamination_level: 0.0,
            processing_station: ProcessingStationStatus {
                total_slots: 0,
                occupied_slots: 0,
                operational: false,
            },
            extraction_depot: None,
        }
    }
}

// -- Metrics recording system --

/// Microseconds per simulated tick at a given tick rate.
///
/// `tick_rate` is f32 since the sub-Hz migration; an inline integer cast
/// (`tick_rate as u64`) truncates fractional rates (e.g. 0.5 -> 0) and
/// panics on the divide. We compute in f64 and cast once: the result fits
/// u64 for any tick rate the sim accepts (validation rejects <= 0 and
/// non-finite, so the smallest rate in practice is the smallest positive
/// f32, well above the u64::MAX boundary).
fn us_per_tick_from_rate(tick_rate: f32) -> u64 {
    (1_000_000.0 / f64::from(tick_rate)) as u64
}

/// Each tick, write a TickMetrics struct to the binary metrics log.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn record_metrics(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    tracker: Res<ThroughputTracker>,
    disaster_tracker: Res<DisasterTracker>,
    metrics_log: Option<ResMut<crate::scoring::MetricsLog>>,
    agents: Query<
        (
            &AgentId,
            &Position,
            &Energy,
            &BiosphereExposure,
            &CorruptionState,
            &ActionBuffer,
            &ActionTimestamp,
            &BandwidthBudget,
            &MessagesSentThisTick,
            &MessagesReceivedThisTick,
        ),
        With<AgentId>,
    >,
    outpost: Query<&Integrity, With<Outpost>>,
    zones: Query<&ThawState, With<ZoneId>>,
    fauna_query: Query<&FaunaId>,
    resource_nodes: Query<&Accessible, With<ResourceNodeId>>,
    lua_mod: Option<Res<crate::lua_mod::LuaModRuntime>>,
    routes: Query<
        (
            &crate::ecs::components::RouteId,
            &crate::ecs::components::Traversable,
        ),
        With<crate::ecs::components::RouteId>,
    >,
) {
    use crate::scoring::{AgentMetrics, TickMetrics};

    let mut log = match metrics_log {
        Some(l) => l,
        None => return,
    };

    let base_health = outpost.iter().next().map(|i| i.0).unwrap_or(0.0);

    let zone_count = zones.iter().count() as f32;
    let thaw_progress = if zone_count > 0.0 {
        zones.iter().map(|t| t.level).sum::<f32>() / zone_count
    } else {
        0.0
    };

    // Compute throughput rate from tracker
    let window = 60u64;
    let recent_sum: f32 = tracker
        .recent_deliveries
        .iter()
        .filter(|(tick, _)| clock.tick.saturating_sub(*tick) < window)
        .map(|(_, amt)| *amt)
        .sum();
    let throughput_rate = recent_sum / (window as f32 / config.0.tick_rate);

    // Count goods delivered this tick
    let goods_delivered_this_tick = tracker
        .recent_deliveries
        .iter()
        .filter(|(tick, _)| *tick == clock.tick)
        .count() as u32;

    let us_per_tick = us_per_tick_from_rate(config.0.tick_rate);

    // Compute mean decision latency proxy across agents
    let mut total_latency_us = 0u64;
    let mut agent_count = 0u64;

    let per_agent: Vec<AgentMetrics> = agents
        .iter()
        .map(
            |(aid, pos, energy, exposure, corruption, action, ts, bw, msgs_sent, msgs_recv)| {
                let staleness = clock.tick.saturating_sub(ts.0);
                let latency = staleness * us_per_tick;
                total_latency_us += latency;
                agent_count += 1;
                AgentMetrics {
                    agent_id: aid.0,
                    action_type: action.0.action_type_str().to_string(),
                    action_staleness: staleness,
                    position_x: pos.0.x,
                    position_y: pos.0.y,
                    energy: energy.current,
                    exposure: exposure.level,
                    corruption_state: corruption.phase_name().to_string(),
                    messages_sent: msgs_sent.0,
                    messages_received: msgs_recv.0,
                    bandwidth_used: bw.max - bw.remaining,
                }
            },
        )
        .collect();

    // Approximate: uses staleness * us_per_tick as a proxy for decision latency.
    let decision_latency_us = total_latency_us.checked_div(agent_count).unwrap_or(0);

    let active_disasters: Vec<String> = disaster_tracker
        .active_temporary
        .iter()
        .map(|d| format!("{} zones={:?}", d.effect_type, d.zones))
        .collect();

    let wall_elapsed = log.start_wall.elapsed();
    let wall_time_ms = wall_elapsed.as_millis() as u64;

    let tick_metrics = TickMetrics {
        tick: clock.tick,
        sim_time: clock.sim_time,
        wall_time_ms,
        base_health,
        throughput_rate,
        per_agent,
        thaw_progress,
        fauna_count: fauna_query.iter().count() as u32,
        accessible_resource_nodes: resource_nodes.iter().filter(|a| a.0).count() as u32,
        traversable_routes: routes
            .iter()
            .filter(|(id, traversable)| {
                lua_mod.as_ref().map_or(traversable.0, |runtime| {
                    runtime.route_traversable(id.0, traversable.0)
                })
            })
            .count() as u32,
        goods_delivered_this_tick,
        decision_latency_us,
        active_disasters,
    };

    // Length-prefixed msgpack, flushed per record (see MetricsLog::append).
    log.append(&tick_metrics);
}

/// Publish the final EpisodeScore on the state PUB socket when the episode ends.
#[cfg(feature = "native-net")]
pub fn publish_final_score(
    sockets: Option<Res<ZmqSockets>>,
    clock: Res<SimClock>,
    mut outcome: Option<ResMut<crate::scoring::EpisodeOutcome>>,
    running: Res<EpisodeRunning>,
    metrics_log: Option<ResMut<crate::scoring::MetricsLog>>,
) {
    let Some(sockets) = sockets else { return };
    if running.0 {
        return;
    }
    let outcome = match outcome.as_mut() {
        Some(o) => o,
        None => return,
    };
    if outcome.published {
        return;
    }
    outcome.published = true;

    // Flush metrics log before publishing final score
    if let Some(mut log) = metrics_log {
        use std::io::Write;
        if let Err(e) = log.writer.flush() {
            eprintln!("thaw: metrics log flush error: {}", e);
        }
    }

    let payload = net::serialize(&outcome.score, sockets.use_json);
    let msg = net::build_state_message(clock.tick, &payload);

    if let Err(e) = sockets.state_pub.send(&msg, zmq::DONTWAIT)
        && e != zmq::Error::EAGAIN
    {
        eprintln!("thaw: final score pub send error: {}", e);
    }
    println!(
        "thaw: final score published: outcome={}",
        outcome.score.outcome
    );
}

/// Number of ungated Update frames over which the terminal EpisodeScore is
/// re-published on the state SUB socket after the episode ends in manual-step
/// mode. The state socket is lossy, so a single publish can be dropped; re-
/// sending for a short grace lets the client's background drain (which polls at
/// ~100 ms) reliably observe the terminal. In manual mode the app updates at
/// ~1 kHz, so this is roughly a 0.24 s grace. The control-socket final_score
/// request remains the authoritative on-demand fallback (A1/#181).
pub const TERMINAL_REPUBLISH_FRAMES: u32 = 240;

/// Re-publish the terminal EpisodeScore for a bounded grace after finalization
/// (manual-step mode only). publish_final_score does the first publish inside
/// the gated FixedUpdate tick that ends the episode; this ungated Update system
/// keeps re-sending it while the app stays alive during the exit grace, so a
/// dropped state-SUB terminal message is re-delivered instead of mislabelling
/// a completed run (A1/#181).
#[cfg(feature = "native-net")]
pub fn republish_terminal_score(
    sockets: Res<ZmqSockets>,
    clock: Res<SimClock>,
    running: Res<EpisodeRunning>,
    manual: Res<crate::ecs::resources::ManualStepController>,
    outcome: Option<Res<crate::scoring::EpisodeOutcome>>,
    mut delivery: ResMut<crate::scoring::TerminalScoreDelivery>,
) {
    if running.0 || !manual.enabled {
        return;
    }
    let Some(outcome) = outcome else {
        return;
    };
    // Wait for publish_final_score to do the first publish, then re-send.
    if !outcome.published || delivery.republishes >= TERMINAL_REPUBLISH_FRAMES {
        return;
    }
    delivery.republishes += 1;
    let payload = net::serialize(&outcome.score, sockets.use_json);
    let msg = net::build_state_message(clock.tick, &payload);
    if let Err(e) = sockets.state_pub.send(&msg, zmq::DONTWAIT)
        && e != zmq::Error::EAGAIN
    {
        eprintln!("thaw: terminal re-publish send error: {}", e);
    }
}

// -- Handshake system (runs in Update, not FixedUpdate, for responsiveness) --

#[allow(clippy::too_many_arguments)]
#[cfg(feature = "native-net")]
pub fn handle_control_messages(
    sockets: Res<ZmqSockets>,
    config: Res<EpisodeConfigRes>,
    mut registry: ResMut<crate::net::AgentRegistry>,
    endpoints: Res<crate::ecs::resources::ZmqEndpoints>,
    mut manual_step: ResMut<crate::ecs::resources::ManualStepController>,
    mut inbox: ResMut<crate::net::ActionInbox>,
    outcome: Option<Res<crate::scoring::EpisodeOutcome>>,
    mut world_request: ResMut<crate::snapshot::PendingWorldRequest>,
) {
    // The terminal EpisodeScore is retained in the EpisodeOutcome resource at
    // finalization (see check_episode_end / check_max_ticks). Thread it into
    // the control handler so a `FinalScore` request can fetch the exact same
    // score over the reliable REQ/REP socket even if the lossy state PUB
    // publish was dropped.
    //
    // A Snapshot or Restore request comes back unanswered and is served by
    // snapshot::serve_world_requests, which runs next with the whole world.
    world_request.0 = crate::net::process_control_messages(
        &sockets,
        &mut registry,
        &config.0,
        &endpoints,
        Some(&mut manual_step),
        Some(&mut inbox),
        outcome.as_ref().map(|o| &o.score),
    );
}

#[cfg(test)]
mod tests {
    use super::{
        can_offer_zone_actions, effective_perception_ranges, estimate_noise_factor,
        forager_birth_is_visible, us_per_tick_from_rate, visible_disaster_event,
    };
    use crate::config::Position2D;
    use crate::ecs::components::{AgentLocation, RouteId, ZoneId};
    use thaw_protocol::VisibleFauna;

    #[test]
    fn forager_birth_event_requires_the_parent_to_be_visible() {
        let event = serde_json::json!({
            "event_type": "forager_born",
            "data": { "fauna_id": 9, "parent_id": 4, "zone": 2 }
        });
        assert!(!forager_birth_is_visible(&event, &[]));

        let visible = [VisibleFauna {
            fauna_id: 4,
            position: Position2D { x: 0.0, y: 0.0 },
            current_zone: 2,
            fauna_type: "forager".to_string(),
            behavior_state: "foraging".to_string(),
            apparent_target: None,
            departs_in_ticks: None,
            repel_points: None,
            repel_window_remaining: None,
            strike_ready: None,
        }];
        assert!(forager_birth_is_visible(&event, &visible));
    }

    #[test]
    fn zone_scoped_disaster_events_hide_unseen_zone_ids() {
        let visible = [0].into_iter().collect();
        let hidden = std::collections::HashSet::new();
        for effect in ["pollution_cleanup", "structure_damage"] {
            let event = serde_json::json!({
                "disaster_id": 17,
                "effect": effect,
                "zones": [0, 2]
            });
            let projected = visible_disaster_event(&event, &visible).unwrap();
            assert_eq!(projected["zones"], serde_json::json!([0]));
            assert!(visible_disaster_event(&event, &hidden).is_none());
        }
    }

    /// Regression: pre-fix this used `tick_rate as u64`, which truncated
    /// fractional rates to 0 and panicked on the subsequent division.
    /// The current formula must produce a sane microseconds/tick value
    /// for every tick rate the sim is configured to accept.
    #[test]
    fn us_per_tick_handles_sub_hz_without_panicking() {
        // Standard sim clock: 60 ticks per second.
        assert_eq!(us_per_tick_from_rate(60.0), 16_666);
        // 1 Hz: one second per tick.
        assert_eq!(us_per_tick_from_rate(1.0), 1_000_000);
        // 0.5 Hz: pre-fix this panicked because 0.5_f32 as u64 == 0.
        assert_eq!(us_per_tick_from_rate(0.5), 2_000_000);
        // 0.25 Hz: same regression class.
        assert_eq!(us_per_tick_from_rate(0.25), 4_000_000);
    }

    #[test]
    fn zone_scoped_affordances_can_distinguish_route_transit() {
        let in_zone = AgentLocation::InZone(ZoneId(0));
        let on_route = AgentLocation::OnRoute {
            route: RouteId(0),
            from_zone: ZoneId(0),
            to_zone: ZoneId(1),
            progress: 0.01,
        };

        assert!(can_offer_zone_actions(&in_zone));
        assert!(!can_offer_zone_actions(&on_route));
    }

    /// Without `perception_noise_range` noise peaks at the perception range,
    /// as before. With it, noise follows that range and visibility follows
    /// the perception range, and power down shrinks both by 0.75.
    #[test]
    fn noise_range_is_separate_from_visibility_and_both_follow_power() {
        for factor in [1.0_f32, 0.75] {
            let (seen, noise) = effective_perception_ranges(10000.0, None, factor);
            assert_eq!(seen.to_bits(), (10000.0_f32 * factor).to_bits());
            assert_eq!(noise.to_bits(), seen.to_bits());
            // The old formula, bit for bit, at any distance.
            for dist in [0.0_f32, 17.3, 95.0, 182.4] {
                let old = if seen > 0.0 { (dist / seen) * 0.3 } else { 0.0 };
                assert_eq!(estimate_noise_factor(dist, noise).to_bits(), old.to_bits());
            }
        }

        let (seen, noise) = effective_perception_ranges(60.0, Some(10000.0), 1.0);
        assert_eq!((seen, noise), (60.0, 10000.0));
        let (seen, noise) = effective_perception_ranges(60.0, Some(10000.0), 0.75);
        assert_eq!((seen, noise), (45.0, 7500.0));
        assert!((estimate_noise_factor(45.0, noise) - 0.0018).abs() < 1e-6);
        // Had noise followed the fogged range, the edge of view would be at 0.3.
        assert!((estimate_noise_factor(45.0, seen) - 0.3).abs() < 1e-6);
        assert_eq!(estimate_noise_factor(10.0, 0.0), 0.0);
    }
}
