//! Spectator stream (thaw-protocol) to the viewer model (replay.rs).
//!
//! The one place that knows both vocabularies. The sim spells resources and
//! items in PascalCase ("GeothermalOre"); replay.json, the palette and the
//! icons use snake_case ("geothermal_ore"). Action names are already
//! snake_case in both.

use std::collections::BTreeMap;

use thaw_protocol::{
    SpectatorAgent, SpectatorFrame, SpectatorHeader, SpectatorMessage, SpectatorMessageEvent,
    SubsystemInfo as WireSub,
};

use crate::replay::{
    AgentFrame, Bandwidth, EpisodeInfo, EventFauna, EventFrame, FaunaFrame, Frame, MapData,
    MessageFrame, NodeFrame, Replay, ResourceNode, Route, RouteFrame, ScheduledSpawn,
    StructureFrame, SubsystemInfo, Zone, ZoneFrame,
};
use crate::sidecar::MessageRow;

/// "GeothermalOre" -> "geothermal_ore"; snake_case passes through.
pub fn snake_case(name: &str) -> String {
    let mut out = String::with_capacity(name.len() + 4);
    for (i, c) in name.chars().enumerate() {
        if c.is_ascii_uppercase() {
            if i > 0 {
                out.push('_');
            }
            out.push(c.to_ascii_lowercase());
        } else {
            out.push(c);
        }
    }
    out
}

/// Action names as the viewer shows them.
pub fn action_name(action: &str) -> String {
    match action {
        "" => "noop".to_string(),
        other => snake_case(other),
    }
}

/// An empty model holding the map and episode info from a header.
pub fn replay_from_header(h: &SpectatorHeader) -> Replay {
    let ep = &h.episode;
    let outpost_zone = ep.outpost.zone_id;
    let mut zones: Vec<Zone> = ep
        .zones
        .iter()
        .map(|z| Zone {
            id: z.zone_id,
            name: crate::ui::words::zone_name(z.name.as_deref(), z.zone_id, outpost_zone),
            x: z.position.x,
            y: z.position.y,
            is_outpost: z.zone_id == outpost_zone,
            terrain: Some(z.initial_terrain.clone()),
        })
        .collect();
    zones.sort_by_key(|z| z.id);
    let pos = |id: u32| {
        ep.zones
            .iter()
            .find(|z| z.zone_id == id)
            .map(|z| [z.position.x, z.position.y])
            .unwrap_or([0.0, 0.0])
    };
    let routes = ep
        .routes
        .iter()
        .map(|r| Route {
            id: Some(r.route_id),
            a: pos(r.zone_a),
            b: pos(r.zone_b),
            length: Some(r.length),
        })
        .collect();
    let resources = h
        .nodes
        .iter()
        .map(|n| ResourceNode {
            id: n.node_id,
            zone_id: n.zone_id,
            resource_type: snake_case(&n.resource_type),
            quantity_max: Some(n.quantity_max),
            requires_thaw_level: n.requires_thaw_level,
            x: Some(n.position.x),
            y: Some(n.position.y),
            regen_rate: Some(n.regen_rate),
            quality: Some(n.quality),
        })
        .collect();
    let sub = |s: &WireSub| SubsystemInfo {
        buffer_max: s.buffer_max,
    };
    Replay {
        episode: EpisodeInfo {
            config: h.config_name.clone(),
            max_ticks: ep.max_ticks,
            agent_count: ep.agent_count as usize,
            max_energy: ep.max_energy,
            initial_integrity: ep.outpost.initial_integrity,
            controller: None,
            seed: Some(h.seed),
            outcome: None,
            tick_rate: Some(ep.tick_rate),
            pace: None,
            run_id: Some(h.run_id.clone()),
            perception_range: Some(ep.perception_range),
            perception_noise_range: ep.perception_noise_range,
            comm_base_range: Some(ep.params.comm_base_range),
            bandwidth: Some(Bandwidth {
                max: ep.bandwidth_budget.max,
                refill_per_tick: ep.bandwidth_budget.refill_per_tick,
                refill_every_ticks: ep.bandwidth_budget.refill_every_ticks,
            }),
            shortest_route: ep
                .routes
                .iter()
                .map(|r| r.length)
                .filter(|l| l.is_finite())
                .reduce(f32::min),
            repel_threshold: Some(ep.params.repel_threshold),
            repel_window: Some(ep.params.repel_window),
            spectate_every: Some(h.spectate_every),
            thaw_centers: ep
                .thaw_centers
                .iter()
                .map(|c| [c.position.x, c.position.y, c.intensity])
                .collect(),
            initial_thaw: ep
                .zones
                .iter()
                .map(|z| (z.zone_id, z.initial_thaw_level))
                .collect(),
            fauna_schedule: h
                .fauna_schedule
                .iter()
                .map(|s| ScheduledSpawn {
                    kind: format!("{:?}", s.kind).to_lowercase(),
                    zone: s.zone,
                    at_tick: s.at_tick,
                })
                .collect(),
        },
        subsystems: BTreeMap::from([
            ("thermal".to_string(), sub(&ep.outpost.thermal)),
            ("power".to_string(), sub(&ep.outpost.power)),
            ("biofilter".to_string(), sub(&ep.outpost.biofilter)),
        ]),
        has_buffers: true,
        map: MapData {
            zones,
            routes,
            resources,
        },
        frames: Vec::new(),
        live: false,
        generation: 0,
        discoveries: 0,
        revision: 0,
        rewinds: 0,
        derived: Default::default(),
        memo: Default::default(),
        height_memo: Default::default(),
        ground_memo: Default::default(),
        path_memo: Default::default(),
        turn_memo: Default::default(),
        world: Default::default(),
    }
}

fn agent_frame(a: &SpectatorAgent) -> AgentFrame {
    let progress = match (a.action_ticks_remaining, a.action_ticks_total) {
        (Some(rem), Some(total)) if total > 0 => {
            Some((1.0 - rem as f32 / total as f32).clamp(0.0, 1.0))
        }
        _ => None,
    };
    AgentFrame {
        x: Some(a.position.x),
        y: Some(a.position.y),
        action: action_name(&a.action),
        energy: Some(a.energy),
        progress,
        target: a.action_target.clone(),
        carrying: a
            .inventory
            .iter()
            .filter_map(|slot| {
                let item = slot.item_type.as_deref()?;
                Some(format!("{} x{}", snake_case(item), slot.quantity))
            })
            .collect(),
        last: Some(action_name(&a.last_action)),
        last_result: Some(a.last_result.clone()),
        last_tick: Some(a.last_result_tick),
        own_action_observed: false,
        signal_observed: false,
        own_work_pending: false,
        own_inventory_complete: false,
        own_gather_support: None,
        gather_receipt: None,
        exhausted: a.is_exhausted,
        msg: a.last_message.as_ref().map(|m| {
            std::sync::Arc::new(MessageFrame {
                tick: m.tick,
                payload: m.payload.clone(),
                sender: Some(m.sender),
            })
        }),
        zone: Some(a.current_zone),
        corruption: Some(a.corruption_phase.clone()),
        bandwidth: a.bandwidth_remaining,
        snap: false,
    }
}

/// A receipt kind or payload variant as the readouts name it
/// (`fog_readouts.message_kind`): sighting, claim, note, or the variant in
/// words ("threat alert").
pub fn message_kind(kind: &str) -> String {
    match kind.trim().to_lowercase().replace('_', "").as_str() {
        "resourcesighting" | "sighting" => "sighting".into(),
        "intent" | "claim" => "claim".into(),
        "note" => "note".into(),
        _ => snake_case(kind).replace('_', " "),
    }
}

/// One spectator message record as a message row: the sim's receipt, its
/// payload, and the content the chips and markers show (kind, the zone of
/// a claim, the resource). The zone of a positioned payload is left to
/// `FrameSends`, which has the map.
pub fn message_row(m: &SpectatorMessageEvent) -> MessageRow {
    let mut content = serde_json::Map::new();
    content.insert("kind".into(), message_kind(&m.receipt.kind).into());
    if let Some(body) = m
        .payload
        .as_object()
        .and_then(|o| o.values().next())
        .and_then(|b| b.as_object())
    {
        if let Some(z) = body.get("zone_id").and_then(|z| z.as_u64()) {
            content.insert("zone".into(), z.into());
        }
        if let Some(r) = body.get("resource_type").filter(|r| r.is_string()) {
            content.insert("resource_type".into(), r.clone());
        }
    }
    MessageRow {
        agent: m.sender as usize,
        tick: m.tick,
        seq: m.seq,
        target: serde_json::to_value(&m.target).unwrap_or_default(),
        payload: Some(m.payload.clone()),
        content: content.into(),
        cost: Some(m.receipt.cost),
        status: Some(m.receipt.status.clone()),
        delivered_to: Some(m.receipt.delivered_to.iter().map(|&k| k as usize).collect()),
        injected: m.injected,
    }
}

fn xy_text(v: &serde_json::Value) -> String {
    let x = v.get("x").and_then(|x| x.as_f64()).unwrap_or(0.0);
    let y = v.get("y").and_then(|y| y.as_f64()).unwrap_or(0.0);
    format!("({x:.0}, {y:.0})")
}

/// A team message as one short line. Payloads are the sim's
/// `MessagePayload`, externally tagged: `{"PositionReport": {...}}`.
pub fn message_text(payload: &serde_json::Value) -> String {
    let Some((kind, body)) = payload.as_object().and_then(|o| o.iter().next()) else {
        return payload.as_str().map(str::to_string).unwrap_or_default();
    };
    let s = |key: &str| body.get(key).and_then(|v| v.as_str()).unwrap_or("");
    let n = |key: &str| body.get(key).and_then(|v| v.as_f64()).unwrap_or(0.0);
    let at = || body.get("position").map(xy_text).unwrap_or_default();
    match kind.as_str() {
        "Note" => s("text").to_string(),
        "PositionReport" if !s("current_action").is_empty() => s("current_action").to_string(),
        "PositionReport" => format!("at {}", at()),
        "RoleDeclaration" => format!("role: {}", s("role")),
        "ResourceSighting" => format!(
            "{} x{:.0} at {}",
            snake_case(s("resource_type")).replace('_', " "),
            n("quantity"),
            at()
        ),
        "ThreatAlert" => format!("threat: {:.0} fauna at {}", n("fauna_count"), at()),
        "CoordinationRequest" => format!(
            "need {:.0} for {} at {}",
            n("needed_agents"),
            s("task"),
            at()
        ),
        "CoordinationAck" => format!(
            "ack request {:.0}, eta {:.0} ticks",
            n("request_id"),
            n("eta_ticks")
        ),
        "InventoryReport" => {
            let items: Vec<String> = body
                .get("contents")
                .and_then(|c| c.as_array())
                .map(|items| {
                    items
                        .iter()
                        .filter_map(|pair| {
                            let name = pair.get(0)?.as_str()?;
                            let qty = pair.get(1)?.as_u64()?;
                            Some(format!("{} x{qty}", snake_case(name).replace('_', " ")))
                        })
                        .collect()
                })
                .unwrap_or_default();
            if items.is_empty() {
                "carrying nothing".to_string()
            } else {
                format!("carrying {}", items.join(", "))
            }
        }
        "Warning" => format!(
            "warning to {}: {}",
            crate::ui::words::scientist_name(n("target_agent") as usize),
            s("reason")
        ),
        // Without the map a zone reads as the HUD names an unnamed one.
        "Intent" => {
            let mut text = format!("heading to Zone {:.0}", n("zone_id"));
            if !s("resource_type").is_empty() {
                text.push_str(&format!(
                    " for {}",
                    crate::ui::words::resource(&snake_case(s("resource_type")))
                ));
            }
            text
        }
        "FaunaAlert" => format!("{} at Zone {:.0}", s("fauna_type"), n("zone_id")),
        "Rally" => format!("meet at Zone {:.0}", n("zone_id")),
        "Suspect" => format!(
            "suspects {}",
            crate::ui::words::scientist_name(n("agent") as usize)
        ),
        "Ping" => crate::pings::ping_words(s("kind"), Some(&format!("Zone {:.0}", n("zone_id")))),
        other => other.to_string(),
    }
}

/// A frame event with its kind, tick and zones kept beside the text.
fn event_frame(event: &serde_json::Value) -> EventFrame {
    let kind = match event.get("event_type").and_then(|v| v.as_str()) {
        Some(kind) => Some(kind.to_string()),
        None if event.get("effect").is_some() => Some("disaster".to_string()),
        None => None,
    };
    let zone_id = |v: &serde_json::Value| v.as_u64().and_then(|z| u32::try_from(z).ok());
    let mut zones: Vec<u32> = event.get("zone").and_then(zone_id).into_iter().collect();
    if let Some(list) = event.get("zones").and_then(|v| v.as_array()) {
        zones.extend(list.iter().filter_map(zone_id));
    }
    EventFrame {
        text: event_text(event),
        kind,
        effect: event
            .get("effect")
            .and_then(|v| v.as_str())
            .map(str::to_string),
        tick: event.get("tick").and_then(|v| v.as_u64()),
        zones,
        fauna: event.get("data").map(event_fauna),
    }
}

/// The structured `data` of a fauna event (protocol 0.8.0).
fn event_fauna(data: &serde_json::Value) -> EventFauna {
    let id = |key: &str| {
        data.get(key)
            .and_then(|v| v.as_u64())
            .and_then(|v| u32::try_from(v).ok())
    };
    EventFauna {
        fauna_id: id("fauna_id"),
        agent: id("agent"),
        energy_lost: data
            .get("energy_lost")
            .and_then(|v| v.as_f64())
            .map(|v| v as f32),
        contributors: data
            .get("contributors")
            .and_then(|v| v.as_array())
            .map(|a| {
                a.iter()
                    .filter_map(|v| v.as_u64().and_then(|v| u32::try_from(v).ok()))
                    .collect()
            })
            .unwrap_or_default(),
    }
}

fn event_text(event: &serde_json::Value) -> String {
    if let Some(kind) = event.get("event_type").and_then(|v| v.as_str()) {
        return match event.get("detail").and_then(|v| v.as_str()) {
            Some(detail) if !detail.is_empty() => format!("{kind}: {detail}"),
            _ => kind.to_string(),
        };
    }
    if let Some(effect) = event.get("effect").and_then(|v| v.as_str()) {
        let id = event.get("disaster_id").cloned().unwrap_or_default();
        return format!("disaster {id}: {effect}");
    }
    event.to_string()
}

/// One stream frame as a model frame. Agents are indexed by position, so
/// they are ordered by id.
pub fn frame_from_spectator(f: &SpectatorFrame) -> Frame {
    let mut agents: Vec<&SpectatorAgent> = f.agents.iter().collect();
    agents.sort_by_key(|a| a.agent_id);
    let base = &f.base;
    Frame {
        tick: f.tick,
        base_health: Some(base.integrity),
        agents: agents.into_iter().map(agent_frame).collect(),
        buffers: Some(BTreeMap::from([
            ("thermal".to_string(), base.thermal.buffer),
            ("power".to_string(), base.power.buffer),
            ("biofilter".to_string(), base.biofilter.buffer),
        ])),
        thaw: Some(f.thaw_progress),
        nodes: Some(
            f.nodes
                .iter()
                .map(|n| NodeFrame {
                    id: n.node_id,
                    q: n.quantity,
                    acc: n.accessible,
                    by: n.being_gathered_by,
                })
                .collect(),
        ),
        zones: Some(
            f.zones
                .iter()
                .map(|z| ZoneFrame {
                    id: z.zone_id,
                    terrain: z.terrain.clone(),
                    thaw: z.thaw_level,
                    bio: z.biosphere_activity,
                })
                .collect(),
        ),
        routes: Some(
            f.routes
                .iter()
                .map(|r| RouteFrame {
                    id: r.route_id,
                    terrain: r.terrain.clone(),
                    ok: r.traversable,
                })
                .collect(),
        ),
        events: f.events.iter().map(event_frame).collect(),
        fauna: f
            .fauna
            .iter()
            .map(|a| FaunaFrame {
                id: a.fauna_id,
                kind: a.fauna_type.to_lowercase(),
                x: a.position.x,
                y: a.position.y,
                state: a.behavior_state.clone(),
                zone: Some(a.current_zone),
                target: a.apparent_target,
                departs_in: a.departs_in_ticks,
                repel_points: a.repel_points,
                repel_left: a.repel_window_remaining,
                strike_ready: a.strike_ready,
            })
            .collect(),
        structures: f
            .structures
            .iter()
            .map(|s| StructureFrame {
                id: s.structure_id,
                kind: snake_case(&s.structure_type),
                x: s.position.x,
                y: s.position.y,
                hp: s.health_fraction,
                op: s.operational,
            })
            .collect(),
        power_ok: Some(base.power.health > 0.0 && base.power.buffer > 0.0),
        messages: f.messages.iter().map(message_row).collect(),
    }
}

/// What applying a message did to the model.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Applied {
    /// A header for a new run replaced the model, or a frame from an
    /// earlier tick cut the timeline back.
    Reset,
    Header,
    Frame,
    End,
    Rejected,
    /// A frame before any header: there is no map to put it on.
    Dropped,
}

/// Feed one stream message into the model.
pub fn apply(replay: &mut Replay, msg: SpectatorMessage) -> Applied {
    match msg {
        SpectatorMessage::Header(h) => {
            if let Err(reason) = crate::art::ground::check_capacity(
                h.episode.zones.len(),
                h.episode.routes.len(),
                h.episode.thaw_centers.len(),
            ) {
                bevy::log::error!("{reason}");
                return Applied::Rejected;
            }
            let same = replay.ready()
                && replay.episode.config == h.config_name
                && replay.episode.seed == Some(h.seed)
                && replay.episode.run_id.as_deref() == Some(h.run_id.as_str())
                && replay.map.resources.len() == h.nodes.len();
            if same {
                return Applied::Header;
            }
            let live = replay.live;
            let generation = replay.generation + 1;
            let derived = std::mem::take(&mut replay.derived).emptied();
            *replay = replay_from_header(&h);
            replay.live = live;
            replay.generation = generation;
            replay.derived = derived;
            Applied::Reset
        }
        SpectatorMessage::Frame(f) => {
            if !replay.ready() {
                return Applied::Dropped;
            }
            // Ticks going backwards mean the sim restored an earlier
            // snapshot (or an old sim without run ids started the same
            // episode again): the timeline was cut back to the new tick, and
            // any outcome belongs to the lost future.
            let rewound = replay.push_frame(frame_from_spectator(&f));
            replay
                .world
                .push(f.tick, crate::worldstate::WorldExtras::from_spectator(&f));
            if rewound {
                replay.episode.outcome = None;
                replay.generation += 1;
                return Applied::Reset;
            }
            Applied::Frame
        }
        SpectatorMessage::End(e) => {
            replay.episode.outcome = Some(e.outcome);
            Applied::End
        }
    }
}

/// A finished model from a whole recording held in memory (tests; the
/// viewer streams the file with `replay_from_reader`).
#[cfg(test)]
pub fn replay_from_recording(bytes: &[u8]) -> Result<Replay, String> {
    replay_from_reader(bytes)
}

/// The model from a `.thawrec` stream (`[len u32 LE][payload]` records),
/// read one record at a time: reading the whole file first would hold the
/// recording's bytes (69 MB for 18000 ticks) next to the model while it
/// loads, and the allocator keeps freed pages that large. A truncated
/// trailing record (a recorder killed mid-write) is dropped, as
/// `split_records` does. Native only: the web build has no file access.
#[cfg_attr(target_arch = "wasm32", allow(dead_code))]
pub fn replay_from_reader(mut reader: impl std::io::Read) -> Result<Replay, String> {
    let mut replay = Replay::default();
    let mut record = Vec::new();
    loop {
        let mut len = [0u8; 4];
        if read_full(&mut reader, &mut len)? < 4 {
            break;
        }
        record.resize(u32::from_le_bytes(len) as usize, 0);
        if read_full(&mut reader, &mut record)? < record.len() {
            break;
        }
        if apply(&mut replay, SpectatorMessage::decode(&record)?) == Applied::Rejected {
            return Err("recording exceeds viewer world capacity".into());
        }
    }
    if !replay.ready() {
        return Err("recording has no header".into());
    }
    if replay.frames.is_empty() {
        return Err("recording has no frames".into());
    }
    Ok(replay)
}

/// Read until `buf` is full or the stream ends; the count read.
fn read_full(reader: &mut impl std::io::Read, buf: &mut [u8]) -> Result<usize, String> {
    let mut at = 0;
    while at < buf.len() {
        match reader.read(&mut buf[at..]) {
            Ok(0) => break,
            Ok(n) => at += n,
            Err(e) if e.kind() == std::io::ErrorKind::Interrupted => {}
            Err(e) => return Err(e.to_string()),
        }
    }
    Ok(at)
}

#[cfg(test)]
pub mod tests {
    use super::*;
    use thaw_protocol::EpisodeInfo;
    use thaw_protocol::*;

    fn sub() -> WireSub {
        WireSub {
            initial_buffer: 20.0,
            buffer_max: 30.0,
            drain_rate: 0.01,
        }
    }

    pub fn header(name: &str) -> SpectatorHeader {
        SpectatorHeader {
            fauna_schedule: Vec::new(),
            corruption_schedule: Vec::new(),
            corruption_dry_run: false,
            schema: SPECTATOR_SCHEMA,
            protocol_version: VERSION.into(),
            config_name: name.into(),
            seed: 42,
            spectate_every: 1,
            episode: EpisodeInfo {
                tick_rate: 60.0,
                realtime_lock: false,
                max_ticks: Some(100),
                mode: "endurance".into(),
                extraction: None,
                scenario_criteria: None,
                required_actions: None,
                zones: vec![
                    ZoneInfo {
                        zone_id: 1,
                        position: Position2D { x: 40.0, y: 0.0 },
                        initial_terrain: "frozen".into(),
                        initial_thaw_level: 0.0,
                        name: None,
                    },
                    ZoneInfo {
                        zone_id: 0,
                        position: Position2D { x: 0.0, y: 0.0 },
                        initial_terrain: "frozen".into(),
                        initial_thaw_level: 0.0,
                        name: None,
                    },
                ],
                routes: vec![RouteInfo {
                    route_id: 0,
                    zone_a: 0,
                    zone_b: 1,
                    initial_traversable: true,
                    base_traversal_cost: 1.0,
                    length: 40.0,
                    initial_terrain: "frozen".into(),
                    interaction_gate: false,
                }],
                thaw_centers: vec![],
                outpost: OutpostInfo {
                    zone_id: 0,
                    position: Position2D { x: 0.0, y: 0.0 },
                    initial_integrity: 100.0,
                    thermal: sub(),
                    power: sub(),
                    biofilter: sub(),
                    processing_slots: 2,
                    raw_cache_slots: None,
                    raw_cache_unit_capacity: None,
                    maintenance_enabled: None,
                },
                agent_count: 2,
                spawn_zone: 0,
                initial_energy: 100.0,
                max_energy: 100.0,
                energy_regen_rate: 0.1,
                perception_range: 50.0,
                fogged_seat_present: None,
                inventory_slots: 2,
                bandwidth_budget: BandwidthInfo {
                    max: 10,
                    refill_per_tick: 1,
                    refill_every_ticks: 1,
                    delivery_delay_ticks: 0,
                    drop_chance: 0.0,
                    range_limit: None,
                    payload_corruption_chance: 0.0,
                    ping_cost: None,
                    channels: None,
                },
                resource_types: vec![],
                params: ParamsInfo {
                    gather_range: 5.0,
                    interact_range: 5.0,
                    build_range: 5.0,
                    gather_duration: 3,
                    process_duration: 5,
                    build_duration_field_station: 10,
                    build_duration_comm_relay: 10,
                    repair_duration: 5,
                    repel_duration: 5,
                    base_move_cost: 0.1,
                    base_gather_cost: 1.0,
                    base_process_cost: 1.0,
                    base_build_cost: 1.0,
                    base_repair_cost: 1.0,
                    base_repel_cost: 1.0,
                    comm_base_range: 50.0,
                    movement_speed: 9.0,
                    stalker_speed_multiplier: 1.0,
                    stalker_pursuit_grace_ticks: 10,
                    exposure_threshold: 1.0,
                    exposure_decay_rate: 0.1,
                    repel_threshold: 2,
                    repel_window: 60,
                    tick_compression: 1.0,
                    carried_raw_decay_ticks: None,
                    extraction_pollution_per_gather: None,
                    xenoflora_pollution_regen_penalty: None,
                    xenoflora_pollution_loss_per_tick: None,
                    extraction_pollution_decay_per_tick: None,
                    extraction_pollution_spread_per_tick: None,
                    pollution_signal_loss: None,
                    processing_pollution_per_unit: None,
                },
                perception_noise_range: None,
                tech_tree: None,
            },
            nodes: vec![SpectatorNodeInfo {
                node_id: 5,
                zone_id: 1,
                position: Position2D { x: 40.0, y: 0.0 },
                resource_type: "CryoCrystal".into(),
                quantity_max: 80.0,
                quality: 0.9,
                regen_rate: 0.01,
                requires_thaw_level: 0.2,
            }],
            run_id: "run-1".into(),
            restore_seq: 0,
        }
    }

    fn status(buffer: f32) -> SubsystemStatus {
        SubsystemStatus {
            buffer,
            buffer_max: 30.0,
            health: 100.0,
            operational: true,
        }
    }

    fn agent(id: u32, x: f32) -> SpectatorAgent {
        SpectatorAgent {
            agent_id: id,
            position: Position2D { x, y: 0.0 },
            location: AgentLocationInfo::in_zone(1),
            current_zone: 1,
            action: "gather".into(),
            action_target: Some("node 5".into()),
            action_target_position: None,
            action_ticks_remaining: Some(1),
            action_ticks_total: Some(4),
            last_action: "gather".into(),
            last_result: "pending".into(),
            last_result_tick: 3,
            inventory: vec![
                InventorySlotWire {
                    slot_index: 0,
                    item_type: Some("CryoCrystal".into()),
                    quantity: 2,
                    quality: 0.9,
                },
                InventorySlotWire {
                    slot_index: 1,
                    item_type: None,
                    quantity: 0,
                    quality: 0.0,
                },
            ],
            energy: 50.0,
            max_energy: 100.0,
            is_exhausted: false,
            corruption_phase: "clean".into(),
            last_message: None,
            bandwidth_remaining: None,
            corruption_stage: None,
            corruption_progress: None,
            quarantined_until: None,
        }
    }

    pub fn frame(tick: u64) -> SpectatorFrame {
        SpectatorFrame {
            tick,
            sim_time: 0.0,
            thaw_progress: 0.1,
            // Out of order on purpose: the model indexes agents by id.
            agents: vec![agent(1, 10.0), agent(0, 40.0)],
            nodes: vec![SpectatorNode {
                node_id: 5,
                quantity: 70.0,
                quantity_max: 80.0,
                accessible: false,
                being_gathered_by: Some(0),
            }],
            zones: vec![VisibleZone {
                zone_id: 1,
                terrain: "thawing".into(),
                thaw_level: 0.3,
                biosphere_activity: 0.0,
                has_leviathan: false,
                noise_level: 0.0,
                extraction_pollution: None,
                weather_active: None,
                weather_energy_drain_per_tick: None,
            }],
            routes: vec![],
            base: BaseStatus {
                integrity: 90.0,
                thermal: status(10.0),
                power: status(11.0),
                biofilter: status(12.0),
                contamination_level: 0.0,
                processing_station: ProcessingStationStatus {
                    total_slots: 2,
                    occupied_slots: 0,
                    operational: true,
                },
                extraction_depot: None,
            },
            fauna: vec![],
            structures: vec![],
            events: vec![
                serde_json::json!({"event_type": "subsystem_failed", "zone": 0,
                                   "detail": "power buffer depleted"}),
                serde_json::json!({"disaster_id": 2, "effect": "flood", "zones": [1]}),
            ],
            messages: vec![],
        }
    }

    fn event(
        sender: u32,
        tick: u64,
        seq: u32,
        payload: serde_json::Value,
        status: &str,
        injected: bool,
    ) -> SpectatorMessageEvent {
        let kind = payload
            .as_object()
            .and_then(|o| o.keys().next().cloned())
            .unwrap_or_default();
        let delivered = status == "delivered";
        SpectatorMessageEvent {
            sender,
            tick,
            seq,
            target: MessageTarget::Broadcast,
            payload,
            receipt: MessageReceipt {
                tick,
                target: MessageTarget::Broadcast,
                kind,
                cost: if delivered { 2 } else { 0 },
                status: status.into(),
                delivered_to: if delivered { vec![1] } else { vec![] },
                delivered_at_tick: None,
            },
            injected,
        }
    }

    #[test]
    fn frame_keeps_every_send_and_the_bandwidth() {
        let mut f = frame(9);
        f.agents[1].bandwidth_remaining = Some(4);
        f.messages = vec![
            event(
                0,
                8,
                0,
                serde_json::json!({"Intent": {"zone_id": 3, "resource_type": "CryoCrystal", "eta_ticks": 40}}),
                "delivered",
                false,
            ),
            event(
                0,
                9,
                1,
                serde_json::json!({"Note": {"text": "x"}}),
                "no_bandwidth",
                false,
            ),
            event(
                1,
                8,
                0,
                serde_json::json!({"ThreatAlert": {"position": {"x": 1.0, "y": 2.0}, "fauna_count": 3}}),
                "delivered",
                true,
            ),
        ];
        let m = frame_from_spectator(&f);
        assert_eq!(m.agents[0].bandwidth, Some(4), "sorted by id");
        assert_eq!(m.agents[1].bandwidth, None);
        assert_eq!(m.messages.len(), 3);
        let claim = &m.messages[0];
        assert_eq!(claim.key(), (0, 8, 0));
        assert_eq!(claim.target, serde_json::json!("Broadcast"));
        assert_eq!(claim.status.as_deref(), Some("delivered"));
        assert_eq!(claim.cost, Some(2));
        assert_eq!(claim.delivered_to, Some(vec![1]));
        assert_eq!(
            claim.content,
            serde_json::json!({"kind": "claim", "zone": 3, "resource_type": "CryoCrystal"})
        );
        assert!(!claim.injected);
        assert_eq!(m.messages[1].content["kind"], "note");
        assert_eq!(m.messages[1].delivered_to, Some(vec![]));
        let threat = &m.messages[2];
        assert!(threat.injected);
        assert_eq!(threat.content["kind"], "threat alert");
        assert!(threat.content.get("zone").is_none(), "filled with the map");
        assert_eq!(message_kind("ResourceSighting"), "sighting");
    }

    #[test]
    fn a_recording_without_the_message_fields_loads() {
        // Frames from a sim older than UI-8: no `messages`, no
        // `bandwidth_remaining`.
        let old = |msg: SpectatorMessage| {
            let mut v: serde_json::Value = serde_json::from_slice(&msg.to_json()).unwrap();
            if let Some(o) = v.as_object_mut() {
                o.remove("messages");
            }
            if let Some(agents) = v.get_mut("agents").and_then(|a| a.as_array_mut()) {
                for a in agents {
                    a.as_object_mut().unwrap().remove("bandwidth_remaining");
                }
            }
            let back: SpectatorMessage = serde_json::from_value(v).unwrap();
            back.to_msgpack()
        };
        let mut bytes = Vec::new();
        write_record(&mut bytes, &old(SpectatorMessage::Header(header("old"))));
        for t in [2, 4] {
            let mut f = frame(t);
            f.agents[0].bandwidth_remaining = Some(3);
            write_record(&mut bytes, &old(SpectatorMessage::Frame(f)));
        }
        let r = replay_from_recording(&bytes).unwrap();
        assert_eq!(r.frames.len(), 2);
        assert!(r.frames.iter().all(|f| f.messages.is_empty()));
        assert!(!r.has_frame_bandwidth());
        assert_eq!(r.bandwidth_at(0, 4), None);
        // The same frames from a new sim carry both.
        let mut bytes = Vec::new();
        write_record(
            &mut bytes,
            &SpectatorMessage::Header(header("new")).to_msgpack(),
        );
        let mut f = frame(2);
        f.agents[0].bandwidth_remaining = Some(3);
        f.agents[1].bandwidth_remaining = Some(9);
        write_record(&mut bytes, &SpectatorMessage::Frame(f).to_msgpack());
        let r = replay_from_recording(&bytes).unwrap();
        assert!(r.has_frame_bandwidth());
        assert_eq!(r.bandwidth_at(0, 2), Some((9, 10)));
        assert_eq!(r.bandwidth_at(1, 2), Some((3, 10)));
    }

    #[test]
    fn names_normalize() {
        assert_eq!(snake_case("GeothermalOre"), "geothermal_ore");
        assert_eq!(snake_case("XenofloraSample"), "xenoflora_sample");
        assert_eq!(snake_case("cryo_crystal"), "cryo_crystal");
        assert_eq!(snake_case("HeatCell"), "heat_cell");
        assert_eq!(action_name("send_message"), "send_message");
        assert_eq!(action_name(""), "noop");
    }

    #[test]
    fn header_builds_the_map() {
        let r = replay_from_header(&header("h"));
        assert!(r.ready());
        assert_eq!(r.map.zones[0].id, 0);
        assert!(r.map.zones[0].is_outpost);
        assert_eq!(r.map.zones[1].name, "Zone 1");
        assert_eq!(r.map.routes[0].b, [40.0, 0.0]);
        assert_eq!(r.map.resources[0].resource_type, "cryo_crystal");
        assert_eq!(r.map.resources[0].id, 5);
        assert_eq!(r.subsystems["power"].buffer_max, 30.0);
        assert_eq!(r.episode.agent_count, 2);
        assert_eq!(r.episode.tick_rate, Some(60.0));
    }

    #[test]
    fn frame_converts() {
        let f = frame_from_spectator(&frame(7));
        assert_eq!(f.tick, 7);
        assert_eq!(f.agents[0].x, Some(40.0), "sorted by agent id");
        assert_eq!(f.agents[0].progress, Some(0.75));
        assert_eq!(f.agents[0].carrying, vec!["cryo_crystal x2"]);
        assert_eq!(f.buffers.as_ref().unwrap()["biofilter"], 12.0);
        let node = &f.nodes.as_ref().unwrap()[0];
        assert!(!node.acc);
        assert_eq!(node.by, Some(0));
        assert_eq!(f.zones.as_ref().unwrap()[0].terrain, "thawing");
        let texts: Vec<&str> = f.events.iter().map(|e| e.text.as_str()).collect();
        assert_eq!(
            texts,
            vec![
                "subsystem_failed: power buffer depleted",
                "disaster 2: flood"
            ]
        );
    }

    #[test]
    fn header_keeps_what_the_overlays_derive_from() {
        let mut h = header("fog");
        h.spectate_every = 4;
        h.episode.perception_noise_range = Some(10000.0);
        h.episode.bandwidth_budget.refill_every_ticks = 10;
        h.episode.routes.push(RouteInfo {
            route_id: 1,
            zone_a: 1,
            zone_b: 0,
            initial_traversable: true,
            base_traversal_cost: 1.0,
            length: 25.5,
            initial_terrain: "frozen".into(),
            interaction_gate: false,
        });
        // A node away from its zone center: the rule tests the node's own
        // position.
        h.nodes[0].position = Position2D { x: 43.0, y: -2.0 };
        let r = replay_from_header(&h);
        let ep = &r.episode;
        assert_eq!(ep.perception_range, Some(50.0));
        assert_eq!(ep.perception_noise_range, Some(10000.0));
        assert_eq!(ep.comm_base_range, Some(50.0));
        assert_eq!(
            ep.bandwidth,
            Some(Bandwidth {
                max: 10,
                refill_per_tick: 1,
                refill_every_ticks: 10
            })
        );
        assert_eq!(ep.shortest_route, Some(25.5));
        assert_eq!(ep.repel_threshold, Some(2));
        assert_eq!(ep.repel_window, Some(60));
        assert_eq!(ep.spectate_every, Some(4));
        assert_eq!(r.stride(), 4);
        let node = &r.map.resources[0];
        assert_eq!(node.position(), Some(bevy::math::Vec2::new(43.0, -2.0)));
        assert_eq!(r.node_position(node), node.position());
        assert_eq!(node.regen_rate, Some(0.01));
        assert_eq!(node.quality, Some(0.9));
    }

    #[test]
    fn frame_keeps_power_zone_corruption_sender_and_event_ticks() {
        let mut f = frame(7);
        f.agents[0].current_zone = 0;
        f.agents[0].corruption_phase = "mimic".into();
        f.agents[0].last_message = Some(MessageWire {
            sender: 1,
            tick: 6,
            payload: serde_json::json!({"RoleDeclaration": {"role": "scout"}}),
        });
        f.events = vec![
            serde_json::json!({"event_type": "subsystem_failed", "zone": 0,
                               "detail": "power buffer depleted", "tick": 5}),
            serde_json::json!({"disaster_id": 2, "effect": "flood", "zones": [1, 3],
                               "tick": 6}),
            serde_json::json!({"event_type": "old_sim_event"}),
        ];
        let out = frame_from_spectator(&f);
        assert_eq!(out.power_ok, Some(true));
        assert_eq!(out.perception_factor(), 1.0);
        // Agent 1 in the stream sorts second.
        assert_eq!(out.agents[1].zone, Some(0));
        assert_eq!(out.agents[1].corruption.as_deref(), Some("mimic"));
        assert_eq!(out.agents[0].corruption.as_deref(), Some("clean"));
        assert_eq!(out.agents[0].zone, Some(1));
        assert_eq!(out.agents[1].msg.as_ref().unwrap().sender, Some(1));
        let e = &out.events;
        assert_eq!(e[0].kind.as_deref(), Some("subsystem_failed"));
        assert_eq!((e[0].tick, e[0].zones.as_slice()), (Some(5), &[0][..]));
        assert_eq!(e[1].kind.as_deref(), Some("disaster"));
        assert_eq!((e[1].tick, e[1].zones.as_slice()), (Some(6), &[1, 3][..]));
        assert_eq!((e[2].tick, e[2].zones.len()), (None, 0));

        // Power is down when the buffer is empty or the subsystem is dead.
        let mut dark = frame(8);
        dark.base.power.buffer = 0.0;
        let dark = frame_from_spectator(&dark);
        assert_eq!(dark.power_ok, Some(false));
        assert_eq!(dark.perception_factor(), 0.75);
        assert_eq!(dark.comm_factor(), 0.5);
        let mut dead = frame(9);
        dead.base.power.health = 0.0;
        assert_eq!(frame_from_spectator(&dead).power_ok, Some(false));

        // In the model, events carry their own tick, not the frame's.
        let mut r = replay_from_header(&header("a"));
        r.push_frame(out);
        assert_eq!(
            r.recent_events(7.0, 3),
            vec![
                (7, "old_sim_event"),
                (6, "disaster 2: flood"),
                (5, "subsystem_failed: power buffer depleted")
            ]
        );
    }

    #[test]
    fn the_stream_fields_the_world_draws_reach_the_track() {
        use crate::worldstate::Stage;
        let mut r = Replay::default();
        apply(&mut r, SpectatorMessage::Header(header("a")));
        let mut f = frame(10);
        f.zones[0].extraction_pollution = Some(0.4);
        f.zones[0].weather_active = Some(true);
        f.zones[0].noise_level = 2.5;
        f.routes.push(thaw_protocol::wire::VisibleRoute {
            route_id: 3,
            zone_a: 0,
            zone_b: 1,
            traversable: true,
            terrain: "frozen".into(),
            thaw_level: 0.2,
            movement_speed_multiplier: Some(0.5),
            slowdown_ends_at_tick: Some(800),
        });
        // Agents arrive out of order; the track indexes them by id.
        f.agents[1].action_target_position = Some(Position2D { x: 3.0, y: 4.0 });
        f.agents[1].corruption_stage = Some("sabotage".into());
        f.agents[1].quarantined_until = Some(99);
        f.base.thermal.operational = false;
        apply(&mut r, SpectatorMessage::Frame(f));
        apply(&mut r, SpectatorMessage::Frame(frame(20)));
        let at = r.world.at(10.0).expect("the frame's extras");
        let zone = at.zones[&1];
        assert_eq!(zone.pollution, 0.4);
        assert!(zone.weather);
        assert_eq!(zone.noise, 2.5);
        assert_eq!(at.routes[&3].speed, Some(0.5));
        assert_eq!(at.routes[&3].slow_until, Some(800));
        assert_eq!(at.agents[0].target, Some(bevy::math::Vec2::new(3.0, 4.0)));
        assert_eq!(at.agents[0].stage, Stage::Sabotage);
        assert_eq!(at.agents[0].quarantined_until, Some(99));
        assert_eq!(at.agents[1].stage, Stage::Clean);
        assert!(!at.base.thermal.operational && at.base.power.operational);
        assert_eq!((at.base.slots_total, at.base.slots_occupied), (2, 0));
        // The next frame carries none of it.
        let later = r.world.at(20.0).unwrap();
        assert!(!later.zones[&1].weather && later.base.thermal.operational);
        // A restore back to tick 5 drops the lost future from the track too.
        assert_eq!(
            apply(&mut r, SpectatorMessage::Frame(frame(5))),
            Applied::Reset
        );
        assert!(!r.world.at(10.0).unwrap().zones[&1].weather);
    }

    #[test]
    fn apply_stream() {
        let mut r = Replay {
            live: true,
            ..Default::default()
        };
        // A frame before the header has nowhere to go.
        assert_eq!(
            apply(&mut r, SpectatorMessage::Frame(frame(1))),
            Applied::Dropped
        );
        assert_eq!(
            apply(&mut r, SpectatorMessage::Header(header("a"))),
            Applied::Reset
        );
        assert!(r.live, "reset keeps the live flag");
        let generation = r.generation;
        for t in 1..=3 {
            assert_eq!(
                apply(&mut r, SpectatorMessage::Frame(frame(t))),
                Applied::Frame
            );
        }
        // The periodic header republish leaves the frames alone.
        assert_eq!(
            apply(&mut r, SpectatorMessage::Header(header("a"))),
            Applied::Header
        );
        assert_eq!(r.frames.len(), 3);
        assert_eq!(r.generation, generation);
        let end = SpectatorEnd {
            tick: 3,
            outcome: "loss".into(),
            score: serde_json::json!({}),
        };
        assert_eq!(apply(&mut r, SpectatorMessage::End(end)), Applied::End);
        assert_eq!(r.episode.outcome.as_deref(), Some("loss"));
        // A new episode resets the model.
        assert_eq!(
            apply(&mut r, SpectatorMessage::Header(header("b"))),
            Applied::Reset
        );
        assert!(r.frames.is_empty());
        assert_eq!(r.generation, generation + 1);
    }

    #[test]
    fn live_restart_with_same_header_starts_over() {
        let mut r = Replay {
            live: true,
            ..Default::default()
        };
        apply(&mut r, SpectatorMessage::Header(header("a")));
        for t in [10, 20] {
            apply(&mut r, SpectatorMessage::Frame(frame(t)));
        }
        assert_eq!(
            apply(&mut r, SpectatorMessage::Frame(frame(1))),
            Applied::Reset
        );
        assert_eq!(r.frames.len(), 1);
        assert_eq!(r.last_tick(), 1.0);
    }

    #[test]
    fn rerun_with_a_new_run_id_resets() {
        let mut r = Replay {
            live: true,
            ..Default::default()
        };
        apply(&mut r, SpectatorMessage::Header(header("a")));
        apply(&mut r, SpectatorMessage::Frame(frame(3)));
        let mut rerun = header("a");
        rerun.run_id = "run-2".into();
        assert_eq!(
            apply(&mut r, SpectatorMessage::Header(rerun)),
            Applied::Reset
        );
        assert!(r.frames.is_empty());
    }

    #[test]
    fn reconnect_and_rewind() {
        let mut r = Replay {
            live: true,
            ..Default::default()
        };
        apply(&mut r, SpectatorMessage::Header(header("a")));
        let with_event = |t: u64, name: &str| {
            let mut f = frame(t);
            f.events = vec![serde_json::json!({"event_type": name})];
            SpectatorMessage::Frame(f)
        };
        for t in [2, 4, 6] {
            apply(&mut r, with_event(t, &format!("e{t}")));
        }
        apply(
            &mut r,
            SpectatorMessage::End(SpectatorEnd {
                tick: 6,
                outcome: "win".into(),
                score: serde_json::json!({}),
            }),
        );
        // Reconnect: the bridge sends its header, latest frame and end again.
        let generation = r.generation;
        assert_eq!(
            apply(&mut r, SpectatorMessage::Header(header("a"))),
            Applied::Header
        );
        assert_eq!(apply(&mut r, with_event(6, "e6")), Applied::Frame);
        assert_eq!(r.frames.len(), 3);
        assert_eq!(r.recent_events(6.0, 10).len(), 3, "no duplicate events");
        assert_eq!(r.generation, generation);
        // Rewind to tick 4: later frames and the outcome go.
        assert_eq!(apply(&mut r, with_event(4, "r4")), Applied::Reset);
        assert_eq!(
            r.frames.iter().map(|f| f.tick).collect::<Vec<_>>(),
            vec![2, 4]
        );
        assert_eq!(r.episode.outcome, None);
        assert_eq!(r.generation, generation + 1);
        assert_eq!(apply(&mut r, with_event(6, "r6")), Applied::Frame);
        assert_eq!(r.frames.len(), 3);
    }

    #[test]
    fn recording_roundtrip() {
        let mut bytes = Vec::new();
        write_record(
            &mut bytes,
            &SpectatorMessage::Header(header("rec")).to_msgpack(),
        );
        for t in [2, 4] {
            write_record(&mut bytes, &SpectatorMessage::Frame(frame(t)).to_msgpack());
        }
        let r = replay_from_recording(&bytes).unwrap();
        assert_eq!(r.episode.config, "rec");
        assert_eq!(r.frames.len(), 2);
        assert!(!r.live);
        assert!(replay_from_recording(&[]).is_err());
    }

    #[test]
    fn zone_names_come_from_the_header_when_present() {
        let mut h = header("named");
        h.episode.zones[0].name = Some("Ridge Vent".into());
        h.episode.zones[1].name = Some("  ".into());
        let r = replay_from_header(&h);
        // Zone 1 is first in the header, zone 0 (the outpost) second.
        assert_eq!(
            r.map.zones[0].name, "Station Nansen",
            "blank name falls back"
        );
        assert_eq!(r.map.zones[1].name, "Ridge Vent");
        assert_eq!(r.target_label("zone 1"), "Ridge Vent");
        assert_eq!(r.target_label("zone 0"), "Station Nansen");
        assert_eq!(r.target_label("node 5"), "node 5");
        assert_eq!(r.map.routes[0].id, Some(0));
    }

    #[test]
    fn fauna_structures_routes_and_messages_convert() {
        let mut f = frame(9);
        f.fauna = vec![VisibleFauna {
            fauna_id: 4,
            position: Position2D { x: 3.0, y: 4.0 },
            current_zone: 1,
            fauna_type: "stalker".into(),
            behavior_state: "hunting".into(),
            apparent_target: Some(0),
            departs_in_ticks: None,
            repel_points: None,
            repel_window_remaining: None,
            strike_ready: None,
        }];
        f.structures = vec![VisibleStructure {
            structure_id: 2,
            position: Position2D { x: 5.0, y: 6.0 },
            structure_type: "CommRelay".into(),
            health_fraction: 0.5,
            operational: false,
            repair_material_item: None,
        }];
        f.routes = vec![VisibleRoute {
            route_id: 0,
            zone_a: 0,
            zone_b: 1,
            traversable: false,
            terrain: "flooded".into(),
            thaw_level: 0.0,
            movement_speed_multiplier: None,
            slowdown_ends_at_tick: None,
        }];
        f.zones[0].biosphere_activity = 0.4;
        f.agents[0].last_message = Some(MessageWire {
            sender: 1,
            tick: 8,
            payload: serde_json::json!({"RoleDeclaration": {"role": "hauler"}}),
        });
        let out = frame_from_spectator(&f);
        assert_eq!(out.fauna[0].kind, "stalker");
        assert_eq!(out.fauna[0].state, "hunting");
        assert_eq!(out.fauna[0].zone, Some(1));
        assert_eq!(out.structures[0].kind, "comm_relay");
        assert!(!out.structures[0].op);
        let route = &out.routes.as_ref().unwrap()[0];
        assert_eq!((route.terrain.as_str(), route.ok), ("flooded", false));
        assert_eq!(out.zones.as_ref().unwrap()[0].bio, 0.4);
        // Agent 1 in the stream is agent index 1 once sorted by id.
        let msg = out.agents[1].msg.as_ref().unwrap();
        assert_eq!(msg.tick, 8);
        assert_eq!(message_text(&msg.payload), "role: hauler");
    }

    #[test]
    fn messages_render_as_one_line() {
        let cases = [
            (
                serde_json::json!({"Note": {"text": "Check the station receipts."}}),
                "Check the station receipts.",
            ),
            (
                serde_json::json!({"PositionReport": {"position": {"x": 1.0, "y": 2.0},
                                   "current_action": "heading to Ember Flats"}}),
                "heading to Ember Flats",
            ),
            (
                serde_json::json!({"PositionReport": {"position": {"x": 1.4, "y": -2.0},
                                   "current_action": ""}}),
                "at (1, -2)",
            ),
            (
                serde_json::json!({"ResourceSighting": {"position": {"x": 0.0, "y": 0.0},
                                   "resource_type": "CryoCrystal", "quantity": 12.2}}),
                "cryo crystal x12 at (0, 0)",
            ),
            (
                serde_json::json!({"ThreatAlert": {"position": {"x": 5.0, "y": 5.0},
                                   "fauna_count": 3}}),
                "threat: 3 fauna at (5, 5)",
            ),
            (
                serde_json::json!({"CoordinationRequest": {"task": "repel",
                                   "position": {"x": 0.0, "y": 0.0}, "needed_agents": 2}}),
                "need 2 for repel at (0, 0)",
            ),
            (
                serde_json::json!({"CoordinationAck": {"request_id": 7, "eta_ticks": 40}}),
                "ack request 7, eta 40 ticks",
            ),
            (
                serde_json::json!({"InventoryReport": {"contents": [["GeothermalOre", 2]]}}),
                "carrying geothermal ore x2",
            ),
            (
                serde_json::json!({"InventoryReport": {"contents": []}}),
                "carrying nothing",
            ),
            (
                serde_json::json!({"Warning": {"target_agent": 1, "reason": "stalker"}}),
                "warning to Kepler: stalker",
            ),
            (
                serde_json::json!({"Intent": {"zone_id": 3, "resource_type": "CryoCrystal", "eta_ticks": 40}}),
                "heading to Zone 3 for cryo crystal",
            ),
            (
                serde_json::json!({"Rally": {"zone_id": 2, "at_tick": 900}}),
                "meet at Zone 2",
            ),
            (
                serde_json::json!({"Ping": {"kind": "danger", "zone_id": 2, "position": null}}),
                "danger at Zone 2",
            ),
            (serde_json::json!({"SomethingNew": {}}), "SomethingNew"),
            (serde_json::json!("plain"), "plain"),
        ];
        for (payload, want) in cases {
            assert_eq!(message_text(&payload), want, "{payload}");
        }
    }
}
