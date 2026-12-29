//! Project only granted observations into the same seat the browser renders.
use serde_json::json;
use std::collections::{BTreeMap, BTreeSet};
use thaw_protocol::*;

pub const TOOLS: &[&str] = &[
    "select_scientist",
    "standing_order",
    "cancel_order",
    "move_to",
    "gather",
    "process",
    "deposit",
    "build",
    "repair",
    "interact",
    "maintain",
    "repel",
    "quarantine",
    "send_message",
    "store_raw",
    "take_raw",
    "give_raw",
    "set_team_marker",
    "claim_team_task",
    "release_team_task",
    "publish_route",
];

fn point(p: Position2D) -> SeatPoint {
    SeatPoint {
        x: p.x.into(),
        y: p.y.into(),
    }
}

/// The exposure rules every agent can read in the `rules` answer, taken from
/// the same config. A hidden corruption schedule runs with exposure off, so
/// it yields nothing here.
pub fn exposure(config: &str) -> Result<Option<SeatExposure>, String> {
    let config: toml::Table = config.parse().map_err(|e| format!("{e}"))?;
    let Some(corruption) = config.get("corruption").and_then(|c| c.as_table()) else {
        return Ok(None);
    };
    let number = |key: &str| {
        let value = corruption.get(key)?;
        value.as_float().or(value.as_integer().map(|i| i as f64))
    };
    if number("base_rate").is_none_or(|rate| rate <= 0.) {
        return Ok(None);
    }
    let onset = number("onset_threshold").ok_or("exposure has no onset level")?;
    let treatment = corruption
        .get("quarantine")
        .map(|q| q.clone().try_into::<thaw_sim::config::QuarantineConfig>())
        .transpose()
        .map_err(|e| e.to_string())?
        .map(|q| SeatTreatment {
            file_ticks: q.file_ticks,
            duration_ticks: q.duration_ticks,
            cure: q.cure,
            blocks_work: q.blocks_work,
        });
    Ok(Some(SeatExposure { onset, treatment }))
}

/// The thaw levels at which a deposit opens and melts away.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
struct Gate {
    opens: Option<f64>,
    melts: Option<f64>,
}

/// Every deposit's gate, by zone and material. The seat gets one only for a
/// deposit in view, so a site nobody has seen gives nothing away. Two unlike
/// deposits of one material at a site cannot be told apart and get none.
fn gates(config: &str) -> Result<BTreeMap<(u32, String), Gate>, String> {
    let config: toml::Table = config.parse().map_err(|e| format!("{e}"))?;
    let mut gates = BTreeMap::new();
    for node in config
        .get("resources")
        .and_then(|r| r.as_array())
        .into_iter()
        .flatten()
    {
        let level = |key: &str| {
            let value = node.get(key)?;
            value.as_float().or(value.as_integer().map(|i| i as f64))
        };
        let (Some(zone), Some(kind)) = (
            node.get("zone_id").and_then(|z| z.as_integer()),
            node.get("resource_type").and_then(|k| k.as_str()),
        ) else {
            continue;
        };
        let gate = Gate {
            opens: level("requires_thaw_level").filter(|l| *l > 0.),
            melts: level("degrade_at_thaw_level"),
        };
        gates
            .entry((zone as u32, crate::adapter::snake_case(kind)))
            .and_modify(|g| {
                if *g != gate {
                    *g = Gate::default();
                }
            })
            .or_insert(gate);
    }
    Ok(gates)
}

pub fn episode(info: &EpisodeInfo) -> Result<SeatEpisode, String> {
    let mut groups = vec![];
    for criterion in info.scenario_criteria.iter().flatten() {
        let mut goals = Vec::new();
        criterion.visit_leaves(&mut |leaf| {
            let mut value = json!(leaf);
            // The seat gets delivery quantities through scenario_item_progress.
            value.as_object_mut().unwrap().remove("quantity");
            goals.push(serde_json::from_value(value));
        });
        groups.push(SeatScenarioGoalGroup {
            any_of: matches!(criterion, ScenarioCriterion::AnyOf { .. }),
            goals: goals
                .into_iter()
                .collect::<Result<_, _>>()
                .map_err(|e| e.to_string())?,
        });
    }
    let b = &info.bandwidth_budget;
    Ok(SeatEpisode {
        zones: info
            .zones
            .iter()
            .map(|z| SeatZone {
                zone_id: z.zone_id,
                name: z.name.clone(),
                position: point(z.position),
                initial_terrain: z.initial_terrain.clone(),
            })
            .collect(),
        routes: info
            .routes
            .iter()
            .map(|r| SeatRoute {
                route_id: r.route_id,
                zone_a: r.zone_a,
                zone_b: r.zone_b,
                initial_traversable: r.initial_traversable,
                initial_terrain: r.initial_terrain.clone(),
                length: r.length.into(),
            })
            .collect(),
        outpost: SeatOutpost {
            zone_id: info.outpost.zone_id,
            position: point(info.outpost.position),
        },
        agent_count: info.agent_count,
        max_ticks: info.max_ticks,
        perception_range: info.perception_range.into(),
        inventory_slots: info.inventory_slots,
        max_energy: info.max_energy.into(),
        scenario_goal_groups: groups,
        exposure: None,
        tech_tree: info.tech_tree.clone(),
        thaw_centers: info
            .thaw_centers
            .iter()
            .map(|c| SeatThawCenter {
                position: point(c.position),
                intensity: c.intensity,
            })
            .collect(),
        bandwidth_budget: SeatBandwidth {
            max: b.max,
            refill_per_tick: b.refill_per_tick,
            refill_every_ticks: b.refill_every_ticks,
            delivery_delay_ticks: b.delivery_delay_ticks,
            drop_chance: b.drop_chance,
            range_limit: b.range_limit,
            payload_corruption_chance: b.payload_corruption_chance,
            ping_cost: b.ping_cost,
            channels: b.channels.clone(),
        },
    })
}

fn offers(obs: &Observation, own: &SelfState, selected: u32) -> SeatAvailableActions {
    let a = &obs.available_actions;
    SeatAvailableActions {
        can_move: a.can_move,
        can_gather: a
            .can_gather
            .iter()
            .map(|g| SeatGatherOption {
                node_id: Some(g.node_id),
                resource_type: Some(g.resource_type.clone()),
                estimated_quantity: Some(g.estimated_quantity.into()),
                estimated_quality: Some(g.estimated_quality.into()),
            })
            .collect(),
        can_process: a.can_process.iter().map(|p| json!(p)).collect(),
        can_deposit: a.can_deposit.iter().map(|p| json!(p)).collect(),
        can_build: a.can_build.as_ref().map(|b| SeatBuildInfo {
            position: point(own.position),
            buildable: b
                .buildable
                .iter()
                .map(|s| SeatBuildOption {
                    structure_type: s.structure_type.clone(),
                    material_cost: s.material_cost,
                    material_item: s.material_item.clone(),
                    can_afford: s.can_afford,
                    unlocked: s.unlocked,
                    duration_ticks: s.duration_ticks.map(Into::into),
                })
                .collect(),
        }),
        can_repair: a
            .can_repair
            .iter()
            .map(|r| SeatRepairTarget {
                structure_id: r.structure_id,
                structure_type: r.structure_type.clone(),
                material_item: r.material_item.clone(),
            })
            .collect(),
        can_interact: a
            .can_interact
            .iter()
            .map(|i| SeatInteractionOffer {
                interaction_id: i.interaction_id,
                name: i.name.clone(),
                description: i.description.clone(),
                zone_id: i.zone_id,
                cost_item: i.cost_item.clone(),
                available: i.available,
                unavailable_reason: i.unavailable_reason.clone(),
            })
            .collect(),
        can_repel: a.can_repel.as_ref().map(|r| json!(r)),
        can_send_message: a.can_send_message.as_ref().map(|m| SeatSendInfo {
            bandwidth_remaining: Some(m.bandwidth_remaining.into()),
            agents_in_comm_range: m
                .agents_in_comm_range
                .iter()
                .copied()
                .filter(|k| *k != selected)
                .collect(),
        }),
        can_maintain: a.can_maintain.clone(),
        can_quarantine: a.can_quarantine.as_ref().map(|q| json!(q)),
        can_store_raw: a.can_store_raw.clone(),
        can_take_raw: a.can_take_raw.clone(),
        can_set_team_marker: a.can_set_team_marker.clone(),
        can_give_raw: a
            .can_give_raw
            .iter()
            .map(|target| SeatRawHandoffTarget {
                agent_id: target.agent_id,
                position: Some(point(target.position)),
                raw_inventory_slots: target.raw_inventory_slots.clone(),
            })
            .collect(),
        can_publish_route: a.can_publish_route.clone(),
    }
}

fn action(o: &Observation) -> String {
    if o.self_state
        .as_ref()
        .is_some_and(|s| s.location.kind == "on_route")
    {
        return "move".into();
    }
    o.last_action_outcome
        .as_ref()
        .filter(|x| matches!(x.result.as_str(), "started" | "pending" | "in_progress"))
        .map_or_else(|| "noop".into(), |x| x.action_executed.action_type.clone())
}

fn subsystem(s: &SubsystemStatus) -> SeatSubsystem {
    SeatSubsystem {
        buffer: s.buffer.into(),
        buffer_max: s.buffer_max.into(),
        health: s.health.into(),
        operational: s.operational,
        status: if !s.operational {
            "offline"
        } else if s.buffer < s.buffer_max * 0.25 {
            "low"
        } else {
            "online"
        }
        .into(),
        offline_effect: None,
    }
}

#[derive(Default)]
pub struct Memory {
    gates: BTreeMap<(u32, String), Gate>,
    seen: BTreeSet<u32>,
    nodes: BTreeMap<u64, SeatKnownNode>,
    radio: Vec<SeatRadioMessage>,
    pub events: Vec<String>,
    effects: Vec<SeatObservedEvent>,
}

impl Memory {
    pub fn new(config: &str) -> Result<Self, String> {
        Ok(Self {
            gates: gates(config)?,
            ..Self::default()
        })
    }

    pub fn remember(&mut self, granted: &[Observation]) {
        let visible: BTreeSet<_> = granted
            .iter()
            .flat_map(|o| o.visible_zones.iter().map(|z| z.zone_id))
            .collect();
        for obs in granted {
            for raw in &obs.events {
                if let Some(row) = event(raw, obs.tick, &visible)
                    && !self.effects.contains(&row)
                {
                    self.events.push(row.text.clone());
                    self.effects.push(row);
                }
            }
            self.seen
                .extend(obs.visible_zones.iter().map(|z| z.zone_id));
            for r in &obs.visible_resources {
                self.nodes.insert(
                    r.node_id,
                    SeatKnownNode {
                        node_id: Some(r.node_id),
                        zone: r.zone_id,
                        resource_type: Some(r.resource_type.clone()),
                        quantity: r.estimated_quantity.into(),
                        quantity_max: r.quantity_max.map(Into::into),
                        regen_rate: r.regen_rate.map(Into::into),
                        accessible: r.accessible,
                        known_at_tick: obs.tick,
                        source: "observed".into(),
                    },
                );
            }
            for m in &obs.messages {
                if !self
                    .radio
                    .iter()
                    .any(|r| r.sender == m.sender && r.tick == m.tick && r.payload == m.payload)
                {
                    self.radio.push(SeatRadioMessage {
                        sender: m.sender,
                        tick: m.tick,
                        received_tick: obs.tick,
                        payload: m.payload.clone(),
                    });
                }
            }
        }
        self.radio.drain(..self.radio.len().saturating_sub(32));
        self.events.drain(..self.events.len().saturating_sub(8));
    }

    pub fn project(
        &mut self,
        granted: &[Observation],
        ep: &SeatEpisode,
        selected: u32,
        orders: Vec<SeatOrder>,
    ) -> SeatObservation {
        let o = &granted[selected as usize];
        let s = o
            .self_state
            .as_ref()
            .expect("a local game registers every scientist");
        let agent = SeatSelf {
            id: selected,
            position: Some(point(s.position)),
            zone: Some(s.current_zone),
            zone_terrain: Some(s.zone_terrain.clone()),
            zone_thaw_level: Some(s.zone_thaw_level.into()),
            energy: s.energy.into(),
            max_energy: s.max_energy.into(),
            perception_range: o.own_perception_range.map(Into::into),
            location: Some(SeatLocation {
                kind: s.location.kind.clone(),
                zone_id: s.location.zone_id,
                route_id: s.location.route_id,
                progress: s.location.progress.map(Into::into),
                heading_to_zone: s.location.route_id.and_then(|id| {
                    let route = ep.routes.iter().find(|r| r.route_id == id)?;
                    if route.zone_a == s.current_zone {
                        Some(route.zone_b)
                    } else if route.zone_b == s.current_zone {
                        Some(route.zone_a)
                    } else {
                        None
                    }
                }),
                commanded_target_zone: None,
            }),
            inventory: s
                .inventory
                .iter()
                .map(|i| SeatSlot {
                    slot: i.slot_index,
                    item: i.item_type.clone(),
                    quantity: i.quantity.into(),
                    quality: i.quality.into(),
                })
                .collect(),
            corruption_phase: Some(s.corruption_phase.clone()),
            biosphere_exposure: s.biosphere_exposure.into(),
            last_action_outcome: o.last_action_outcome.as_ref().map(|a| json!(a)),
        };
        let controlled_scientists = granted
            .iter()
            .enumerate()
            .filter_map(|(i, obs)| {
                let a = obs.self_state.as_ref()?;
                Some(SeatControlledScientist {
                    scientist: i as u32,
                    position: point(a.position),
                    zone: Some(a.current_zone),
                    energy: a.energy.into(),
                    action: action(obs),
                    build: (action(obs) == "build")
                        .then(|| obs.last_action_outcome.as_ref()?.detail.clone())
                        .flatten(),
                    exposure: ep.exposure.is_some().then(|| a.biosphere_exposure.into()),
                    corruption_phase: ep.exposure.is_some().then(|| a.corruption_phase.clone()),
                })
            })
            .collect();
        let team = (0..ep.agent_count)
            .filter(|k| *k != selected)
            .map(|k| {
                let visible = o.visible_agents.iter().find(|v| v.agent_id == k);
                let member = granted.get(k as usize);
                let a = member.and_then(|obs| obs.self_state.as_ref());
                let zone = a.map(|s| s.current_zone).or_else(|| {
                    visible.and_then(|v| {
                        ep.zones
                            .iter()
                            .min_by(|l, r| {
                                let d = |z: &SeatZone| {
                                    (z.position.x - v.position.x as f64).powi(2)
                                        + (z.position.y - v.position.y as f64).powi(2)
                                };
                                d(l).total_cmp(&d(r))
                            })
                            .map(|z| z.zone_id)
                    })
                });
                SeatTeamEntry {
                    agent_id: Some(k),
                    in_view: Some(visible.is_some() || a.is_some()),
                    zone,
                    route_id: a.and_then(|s| s.location.route_id),
                    action: member
                        .map(action)
                        .or_else(|| visible.map(|v| v.apparent_action.clone())),
                    is_exhausted: a
                        .map(|s| s.is_exhausted)
                        .or_else(|| visible.map(|v| v.is_exhausted)),
                    energy: a.map(|s| s.energy.into()),
                    max_energy: a.map(|s| s.max_energy.into()),
                    corruption_phase: None,
                    last_seen_zone: None,
                    last_seen_tick: None,
                }
            })
            .collect();
        macro_rules! observed {
            ($field:ident,$key:ident) => {
                granted
                    .iter()
                    .flat_map(|v| &v.$field)
                    .map(|r| (r.$key, r))
                    .collect::<BTreeMap<_, _>>()
                    .into_values()
            };
        }
        let nodes = observed!(visible_resources, node_id).collect::<Vec<_>>();
        let world = observed!(visible_zones, zone_id)
            .map(|z| SeatZoneView {
                zone_id: Some(z.zone_id),
                thaw_level: Some(z.thaw_level.into()),
                biosphere_activity: Some(z.biosphere_activity.into()),
                has_leviathan: Some(z.has_leviathan),
                noise_level: Some(z.noise_level.into()),
                terrain: Some(z.terrain.clone()),
                extraction_pollution: z.extraction_pollution.map(Into::into),
                weather_active: z.weather_active,
                weather_energy_drain_per_tick: z.weather_energy_drain_per_tick.map(Into::into),
                resources: nodes
                    .iter()
                    .filter(|r| r.zone_id == Some(z.zone_id))
                    .map(|r| {
                        let kind = crate::adapter::snake_case(&r.resource_type);
                        let gate = self.gates.get(&(z.zone_id, kind)).copied();
                        (r, gate.unwrap_or_default())
                    })
                    .map(|(r, gate)| SeatNodeView {
                        node_id: Some(r.node_id),
                        resource_type: Some(r.resource_type.clone()),
                        quantity: Some(r.estimated_quantity.into()),
                        quality: Some(r.estimated_quality.into()),
                        quantity_max: r.quantity_max.map(Into::into),
                        regen_rate: r.regen_rate.map(Into::into),
                        accessible: r.accessible,
                        gathered_by: r.being_gathered_by,
                        opens_at_thaw: gate.opens,
                        melts_at_thaw: gate.melts,
                    })
                    .collect(),
            })
            .collect();
        let b = &o.base_status;
        let offline = [&b.thermal, &b.power, &b.biofilter]
            .iter()
            .filter(|s| !s.operational)
            .count() as u32;
        SeatObservation {
            agent,
            tick: o.tick,
            sim_time: o.sim_time,
            team,
            controlled_scientists,
            orders,
            world,
            radio: self.radio.clone(),
            available_actions: offers(o, s, selected),
            base: SeatBase {
                integrity: b.integrity.into(),
                integrity_state: if b.integrity <= 0. { "cascade" } else { "ok" }.into(),
                subsystems: SeatSubsystems {
                    thermal: subsystem(&b.thermal),
                    power: subsystem(&b.power),
                    biofilter: subsystem(&b.biofilter),
                },
                n_offline: offline,
                integrity_drain_floor_when_offline_per_tick: None,
                integrity_drain_floor_is_lower_bound: true,
                processing: Some(SeatProcessing {
                    slots: o.base_status.processing_station.total_slots,
                    busy: o.base_status.processing_station.occupied_slots,
                }),
                power_recovery_window: b.power.buffer <= 0. && b.power.health > 0.,
            },
            visible_routes: observed!(visible_routes, route_id)
                .map(|r| SeatRouteView {
                    route_id: Some(r.route_id),
                    traversable: r.traversable,
                    terrain: Some(r.terrain.clone()),
                    movement_speed_multiplier: r.movement_speed_multiplier,
                    slowdown_ends_at_tick: r.slowdown_ends_at_tick,
                })
                .collect(),
            visible_fauna: observed!(visible_fauna, fauna_id)
                .map(|f| SeatFaunaView {
                    fauna_id: Some(f.fauna_id),
                    position: Some(point(f.position)),
                    zone_id: Some(f.current_zone),
                    fauna_type: Some(f.fauna_type.clone()),
                    behavior_state: Some(f.behavior_state.clone()),
                    apparent_target: f.apparent_target,
                    departs_in_ticks: f.departs_in_ticks,
                    repel_points: f.repel_points,
                    repel_window_remaining: f.repel_window_remaining.map(Into::into),
                    strike_ready: f.strike_ready,
                    repel_threshold: o
                        .available_actions
                        .can_repel
                        .as_ref()
                        .filter(|r| r.leviathan_zone == Some(f.current_zone))
                        .map(|r| r.repel_threshold),
                })
                .collect(),
            visible_structures: observed!(visible_structures, structure_id)
                .map(|r| SeatStructureView {
                    structure_id: r.structure_id,
                    position: point(r.position),
                    structure_type: r.structure_type.clone(),
                    health_fraction: r.health_fraction,
                    operational: r.operational,
                })
                .collect(),
            station_log: o.station_log.as_ref().map(|rows| {
                rows.iter()
                    .map(|r| SeatStationLogEntry {
                        tick: r.tick,
                        agent_id: r.agent_id,
                        item: r.item.clone(),
                        quantity: r.quantity,
                        subsystem: r.subsystem.clone(),
                        buffer_before: r.buffer_before.map(Into::into),
                        buffer_after: r.buffer_after.map(Into::into),
                        buffer_max: r.buffer_max.map(Into::into),
                    })
                    .collect()
            }),
            quarantined_until: o.quarantined_until.as_ref().map(|rows| {
                rows.iter()
                    .map(|r| SeatQuarantinedUntil {
                        agent_id: r.agent_id,
                        until_tick: r.until_tick,
                    })
                    .collect()
            }),
            known_nodes: self.nodes.values().cloned().collect(),
            unseen_zones: ep
                .zones
                .iter()
                .map(|z| z.zone_id)
                .filter(|id| !self.seen.contains(id))
                .collect(),
            events: self.events.clone(),
            observed_events: std::mem::take(&mut self.effects),
            extraction: b.extraction_depot.as_ref().map(|d| SeatExtraction {
                heat_cells: Some(json!(d.heat_cells)),
                fuel_rods: Some(json!(d.fuel_rods)),
                filter_compound: Some(json!(d.filter_compound)),
                ticks_until_extraction: Some(d.ticks_until_extraction),
            }),
            raw_cache: o.raw_cache.as_ref().map(|cache| SeatRawCache {
                slots: cache
                    .slots
                    .iter()
                    .map(|s| SeatRawSlot {
                        slot_index: s.slot_index,
                        item_type: s.item_type.clone(),
                        quantity: s.quantity,
                        quality: s.quality.into(),
                    })
                    .collect(),
            }),
            team_markers: o.team_markers.clone(),
            shared_routes: o.shared_routes.clone(),
            research_unlocked: o.research_unlocked.clone(),
            research_revealed_effects: o.research_revealed_effects.clone(),
            research_chosen: vec![],
            scenario_item_progress: o.scenario_item_progress.clone(),
            scenario_structure_progress: o.scenario_structure_progress.clone(),
            scenario_structure_health_progress: o.scenario_structure_health_progress.clone(),
            scenario_pollution_progress: o.scenario_pollution_progress.clone(),
        }
    }
}

// Match the live seat's visibility filter even when one disaster hits both
// a known and a hidden zone. Keep only the fields the effects layer reads.
fn event(raw: &serde_json::Value, tick: u64, visible: &BTreeSet<u32>) -> Option<SeatObservedEvent> {
    let number = |v: &serde_json::Value| u32::try_from(v.as_u64()?).ok();
    let effect = raw["effect"].as_str();
    let kind = raw["event_type"].as_str().or(effect.map(|_| "disaster"))?;
    let mut zones: Vec<_> = raw["zones"].as_array().map_or_else(
        || number(&raw["zone"]).into_iter().collect(),
        |a| a.iter().filter_map(number).collect(),
    );
    if kind == "disaster" {
        zones.retain(|id| visible.contains(id));
        if zones.is_empty() {
            return None;
        }
    }
    zones.sort_unstable();
    zones.dedup();
    let detail = raw["detail"]
        .as_str()
        .filter(|s| !s.is_empty())
        .or_else(|| effect.filter(|_| kind == "disaster"));
    let text = detail.map_or_else(|| kind.to_string(), |d| format!("{kind}: {d}"));
    let fauna = matches!(kind, "fauna_struck" | "leviathan_repelled").then(|| {
        let data = &raw["data"];
        SeatEventFauna {
            fauna_id: number(&data["fauna_id"]),
            agent: number(&data["agent"]),
            energy_lost: data["energy_lost"]
                .as_f64()
                .map(|x| x as f32)
                .filter(|x| x.is_finite() && *x >= 0.),
            contributors: data["contributors"]
                .as_array()
                .into_iter()
                .flatten()
                .filter_map(number)
                .collect::<BTreeSet<_>>()
                .into_iter()
                .collect(),
        }
    });
    Some(SeatObservedEvent {
        text,
        kind: kind.into(),
        tick,
        zones,
        effect: effect.map(str::to_owned),
        fauna,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn disaster_zones_require_current_sight() {
        let raw = json!({"effect": "quake", "zones":[3,5,7]});
        assert!(event(&raw, 1, &BTreeSet::new()).is_none());
        assert_eq!(event(&raw, 1, &BTreeSet::from([5])).unwrap().zones, [5]);
    }

    /// Every mission but the one about exposure, and one with a hidden schedule
    /// among them: none runs exposure, so none may carry a word about it.
    #[test]
    fn missions_without_exposure_pass_no_exposure_facts() {
        use super::super::campaign::{CHALLENGES, CHAPTERS};
        let hidden = "[corruption.schedule";
        let mut scheduled = 0;
        for mission in CHAPTERS
            .iter()
            .chain(CHALLENGES.iter().flat_map(|c| c.iter()))
        {
            if matches!(mission.id, "basin_breathes" | "send_home") {
                assert!(exposure(mission.config).unwrap().is_some());
                continue;
            }
            scheduled += usize::from(mission.config.contains(hidden));
            assert_eq!(exposure(mission.config).unwrap(), None, "{}", mission.id);
        }
        assert!(scheduled > 0, "no hidden-corruption mission was checked");
    }

    #[test]
    fn thaw_limits_arrive_only_with_a_deposit_in_view() {
        let limits = |sight: &str| {
            let text = include_str!("../../../episodes/play/first_supply.toml")
                .replace(
                    "quality = 1.0",
                    "quality = 1.0\ndegrade_at_thaw_level = 0.5",
                )
                .replace("perception_range = 130.0", sight);
            let mut game = thaw_sim::local::LocalGame::new(&text, None).unwrap();
            game.step(vec![]).unwrap();
            let ep = episode(game.metadata()).unwrap();
            let mut memory = Memory::new(&text).unwrap();
            memory.remember(game.observations());
            let seen = memory.project(game.observations(), &ep, 0, vec![]);
            let sent = json!([ep, seen]).to_string();
            (sent.matches("melts_at_thaw").count(), seen.world)
        };
        let (near, world) = limits("perception_range = 130.0");
        assert_eq!(near, 4);
        let nodes = world.iter().flat_map(|z| &z.resources);
        assert!(nodes.map(|n| n.melts_at_thaw).all(|m| m == Some(0.5)));
        assert_eq!(limits("perception_range = 20.0").0, 0);
    }

    #[test]
    fn an_exposure_mission_passes_the_public_rules_and_each_own_gauge() {
        let text = include_str!("../../../episodes/exposure_treatment_1x_dev.toml");
        let rules = exposure(text).unwrap().unwrap();
        assert!((rules.onset - 0.4).abs() < 1e-6);
        let treatment = rules.treatment.unwrap();
        assert_eq!((treatment.duration_ticks, treatment.cure), (120, true));
        let mut game = thaw_sim::local::LocalGame::new(text, None).unwrap();
        game.step(vec![]).unwrap();
        let mut ep = episode(game.metadata()).unwrap();
        let project = |ep: &SeatEpisode| {
            let mut memory = Memory::default();
            memory.remember(game.observations());
            memory.project(game.observations(), ep, 0, vec![])
        };
        assert!(
            project(&ep)
                .controlled_scientists
                .iter()
                .all(|s| s.exposure.is_none() && s.corruption_phase.is_none())
        );
        ep.exposure = exposure(text).unwrap();
        let obs = project(&ep);
        assert!(crate::seat::treatment::treats(&obs));
        assert!(
            obs.controlled_scientists
                .iter()
                .all(|s| s.exposure == Some(0.) && s.corruption_phase.as_deref() == Some("clean"))
        );
        // An order can treat those with something to clear, once each.
        use crate::seat::treatment::patients;
        assert!(patients(&ep, &obs).is_empty(), "everyone is well");
        let mut ill = obs.clone();
        for s in &mut ill.controlled_scientists {
            s.exposure = Some(0.2 * f64::from(s.scientist.min(1)));
        }
        assert_eq!(patients(&ep, &ill), [1, 2]);
        for row in ill.quarantined_until.iter_mut().flatten() {
            row.until_tick = (row.agent_id == 2).then_some(ill.tick + 60);
        }
        assert_eq!(patients(&ep, &ill), [1]);
        // A hidden schedule offers no treatment.
        ep.exposure = None;
        assert!(patients(&ep, &ill).is_empty());
    }
}
