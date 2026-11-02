//! Spectator stream (`--zmq-spectate`): the full, unfogged world state on a
//! dedicated PUB socket for viewers and recorders.
//!
//! - `publish_spectator_frame` (FixedUpdate, every tick) collects the events
//!   and the messages of the tick and publishes a `SpectatorFrame` every
//!   `--spectate-every` ticks, plus one terminal frame. It runs before
//!   `export_observations`, which drains the EventLog and the tick's
//!   message receipts; this system only reads them.
//! - `spectator_housekeeping` (Update, ungated) republishes the header every
//!   couple of seconds of wall time for late joiners, including while a
//!   manual-step episode waits for its controller, and publishes `End` once
//!   the terminal score exists.
//! - `SpectatorSink::restart_after_restore` (called by `load_world`) drops
//!   the per-episode state of the stream and republishes the header, so a
//!   rewound world streams from the restored tick and can end again.
//!
//! Frames are raw `SpectatorMessage` payloads with no prefix, named-field
//! MessagePack or JSON under `--json-mode`.

use std::collections::HashMap;
use std::time::{Duration, Instant};

use bevy_ecs::prelude::*;
use thaw_protocol::{
    SPECTATOR_SCHEMA, ScheduledCorruptionOnset, ScheduledFaunaSpawn, SpectatorAgent, SpectatorEnd,
    SpectatorFrame, SpectatorHeader, SpectatorMessage, SpectatorMessageEvent, SpectatorNode,
    SpectatorNodeInfo,
};

use crate::config::Position2D;
use crate::ecs::components::*;
use crate::ecs::resources::*;
use crate::net::SpectateSocket;
use crate::net::protocol::*;
use crate::systems::output::{RouteSnapshotCache, build_base_status};

/// Republish the header at least this often in wall time.
const HEADER_INTERVAL: Duration = Duration::from_secs(2);
/// And at least every this many frames, for fast-forward runs where two
/// seconds covers the whole episode.
const HEADER_EVERY_FRAMES: u32 = 600;

#[derive(Resource)]
pub struct SpectatorSink {
    socket: Option<SpectateSocket>,
    use_json: bool,
    pub every: u32,
    pub config_name: String,
    /// Header `run_id`: wall clock and process id at startup. It never
    /// touches the random streams or the world.
    run_id: String,
    /// Header `restore_seq`: the number of restores served so far.
    restore_seq: u32,
    header: Option<SpectatorHeader>,
    last_header_at: Option<Instant>,
    frames_since_header: u32,
    pending_events: Vec<serde_json::Value>,
    pending_messages: Vec<SpectatorMessageEvent>,
    last_message: HashMap<u32, MessageWire>,
    final_frame_sent: bool,
    end_sent: bool,
    /// Messages kept when there is no socket (tests).
    pub captured: Vec<SpectatorMessage>,
}

impl SpectatorSink {
    pub fn new(
        socket: Option<SpectateSocket>,
        use_json: bool,
        every: u32,
        config_name: String,
    ) -> Self {
        Self {
            socket,
            use_json,
            every: every.max(1),
            config_name,
            run_id: fresh_run_id(),
            restore_seq: 0,
            header: None,
            last_header_at: None,
            frames_since_header: 0,
            pending_events: Vec::new(),
            pending_messages: Vec::new(),
            last_message: HashMap::new(),
            final_frame_sent: false,
            end_sent: false,
            captured: Vec::new(),
        }
    }

    pub fn run_id(&self) -> &str {
        &self.run_id
    }

    /// Forget what the stream has seen of the episode after the world was
    /// replaced by a snapshot: the events and messages waiting for the next
    /// frame, the last message per agent, the terminal frame and End flags and the
    /// frame count since the header. Then republish the header with its
    /// `restore_seq` incremented so subscribers can resync (a relay sees a
    /// different header and drops its cached frame and End); the next frame
    /// carries the restored tick.
    pub fn restart_after_restore(&mut self) {
        self.pending_events.clear();
        self.pending_messages.clear();
        self.last_message.clear();
        self.final_frame_sent = false;
        self.end_sent = false;
        self.frames_since_header = 0;
        self.restore_seq += 1;
        if let Some(header) = self.header.as_mut() {
            header.restore_seq = self.restore_seq;
        }
        self.send_header();
    }

    fn send(&mut self, msg: SpectatorMessage) {
        match &self.socket {
            Some(socket) => {
                let payload = msg.encode(self.use_json);
                if let Err(e) = socket.0.send(&payload, zmq::DONTWAIT)
                    && e != zmq::Error::EAGAIN
                {
                    eprintln!("thaw: spectate pub send error: {}", e);
                }
            }
            None => self.captured.push(msg),
        }
    }

    fn send_header(&mut self) {
        if let Some(header) = self.header.clone() {
            self.send(SpectatorMessage::Header(header));
            self.last_header_at = Some(Instant::now());
            self.frames_since_header = 0;
        }
    }
}

/// A run id that differs between two processes started with the same
/// config and seed: nanoseconds since the epoch and the process id.
fn fresh_run_id() -> String {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    format!("{nanos:x}-{}", std::process::id())
}

fn resource_type_str(rt: &ResourceType) -> String {
    match rt {
        ResourceType::GeothermalOre => "GeothermalOre".to_string(),
        ResourceType::CryoCrystal => "CryoCrystal".to_string(),
        ResourceType::XenofloraSample => "XenofloraSample".to_string(),
        ResourceType::Custom(id) => id.clone(),
    }
}

fn fauna_type_str(t: FaunaType) -> &'static str {
    match t {
        FaunaType::Forager => "forager",
        FaunaType::SeedCarrier => "seed_carrier",
        FaunaType::Grazer => "grazer",
        FaunaType::Stalker => "stalker",
        FaunaType::Leviathan => "leviathan",
    }
}

fn fauna_behavior_str(b: FaunaBehavior) -> &'static str {
    match b {
        FaunaBehavior::Foraging => "foraging",
        FaunaBehavior::Dormant => "dormant",
        FaunaBehavior::Patrolling => "patrolling",
        FaunaBehavior::Alert => "alert",
        FaunaBehavior::Hunting => "hunting",
        FaunaBehavior::Attacking => "attacking",
        FaunaBehavior::Retreating => "retreating",
        FaunaBehavior::Lurking => "lurking",
    }
}

fn structure_type_str(t: StructureType) -> &'static str {
    match t {
        StructureType::FieldStation => "FieldStation",
        StructureType::CommRelay => "CommRelay",
    }
}

/// Positions a spectator may want to point an action at.
struct Places {
    zones: HashMap<u32, Position2D>,
    nodes: HashMap<u64, Position2D>,
    structures: HashMap<u32, Position2D>,
    outpost: Option<Position2D>,
    interactions: HashMap<u32, (String, Position2D)>,
}

/// Short target description and target position for an action.
fn describe_target(action: &Action, places: &Places) -> (Option<String>, Option<Position2D>) {
    match action {
        Action::Noop
        | Action::SendMessage { .. }
        | Action::SetTeamMarker { .. }
        | Action::PublishRoute { .. }
        | Action::ClaimTeamTask { .. }
        | Action::ReleaseTeamTask { .. } => (None, None),
        Action::Move { target } => {
            let zone = places
                .zones
                .iter()
                .find(|(_, p)| (p.x - target.x).abs() < 0.01 && (p.y - target.y).abs() < 0.01)
                .map(|(id, _)| *id);
            let label = match zone {
                Some(id) => format!("zone {id}"),
                None => format!("({:.1}, {:.1})", target.x, target.y),
            };
            (Some(label), Some(*target))
        }
        Action::Gather { resource_node } => (
            Some(format!("node {resource_node}")),
            places.nodes.get(resource_node).copied(),
        ),
        Action::Process {
            input_slot,
            station,
            building_material,
            recipe_id,
        } => {
            let pos = if *station == 0 {
                places.outpost
            } else {
                places.structures.get(&(*station as u32)).copied()
            };
            let what = if *building_material {
                " to material"
            } else {
                ""
            };
            let recipe = recipe_id
                .as_ref()
                .map(|id| format!(" recipe {id}"))
                .unwrap_or_default();
            (
                Some(format!("station {station} slot {input_slot}{what}{recipe}")),
                pos,
            )
        }
        Action::Deposit { target, slot } => {
            let name = if *target == 1 {
                "extraction depot"
            } else {
                "outpost"
            };
            (Some(format!("{name} slot {slot}")), places.outpost)
        }
        Action::StoreRaw { slot } => (Some(format!("cache inventory slot {slot}")), places.outpost),
        Action::TakeRaw { cache_slot } => {
            (Some(format!("cache slot {cache_slot}")), places.outpost)
        }
        Action::GiveRaw { target, slot } => {
            (Some(format!("scientist {target} raw slot {slot}")), None)
        }
        Action::Interact { interaction_id } => places
            .interactions
            .get(interaction_id)
            .map(|(name, position)| (Some(name.clone()), Some(*position)))
            .unwrap_or_else(|| (Some(format!("control {interaction_id}")), None)),
        Action::Build {
            structure_type,
            position,
        } => (
            Some(structure_type_str(*structure_type).to_string()),
            Some(*position),
        ),
        Action::Repair { target } => (
            Some(format!("structure {target}")),
            places.structures.get(&(*target as u32)).copied(),
        ),
        Action::Maintenance { subsystem } => (Some(format!("outpost {subsystem}")), places.outpost),
        Action::Repel { zone } => (
            Some(format!("zone {zone}")),
            places.zones.get(zone).copied(),
        ),
        Action::Quarantine { target } => (Some(format!("scientist {target}")), places.outpost),
    }
}

type NodeQuery<'w, 's> = Query<
    'w,
    's,
    (
        &'static ResourceNodeId,
        &'static Position,
        &'static CurrentZone,
        &'static ResourceNodeType,
        &'static ResourceQuantity,
        &'static ResourceQuality,
        &'static Accessible,
        Option<&'static RequiresThawLevel>,
    ),
    (With<ResourceNodeId>, Without<AgentId>),
>;

fn build_header(
    config: &crate::config::EpisodeConfig,
    sink: &SpectatorSink,
    nodes: &NodeQuery,
    schedule: Option<&crate::fauna_schedule::FaunaSchedule>,
    corruption: Option<&crate::corruption_program::CorruptionProgram>,
) -> SpectatorHeader {
    let mut node_list: Vec<SpectatorNodeInfo> = nodes
        .iter()
        .map(
            |(id, pos, zone, rtype, qty, quality, _, requires)| SpectatorNodeInfo {
                node_id: id.0 as u64,
                zone_id: zone.0.0,
                position: pos.0,
                resource_type: resource_type_str(&rtype.0),
                quantity_max: qty.max,
                quality: quality.0,
                regen_rate: qty.regen_rate,
                requires_thaw_level: requires.map(|r| r.0).unwrap_or(0.0),
            },
        )
        .collect();
    node_list.sort_by_key(|n| n.node_id);
    SpectatorHeader {
        schema: SPECTATOR_SCHEMA,
        protocol_version: thaw_protocol::VERSION.to_string(),
        config_name: sink.config_name.clone(),
        seed: config.seed,
        spectate_every: sink.every,
        episode: registration_response_from_config(config).episode,
        nodes: node_list,
        run_id: sink.run_id.clone(),
        restore_seq: sink.restore_seq,
        corruption_schedule: corruption
            .map(|program| {
                program
                    .onsets
                    .iter()
                    .map(|onset| ScheduledCorruptionOnset {
                        agent: onset.agent,
                        tick: onset.tick,
                    })
                    .collect()
            })
            .unwrap_or_default(),
        corruption_dry_run: corruption.is_some_and(|program| program.dry_run),
        fauna_schedule: schedule
            .map(|schedule| {
                schedule
                    .spawns
                    .iter()
                    .map(|spawn| ScheduledFaunaSpawn {
                        kind: spawn.kind,
                        species_id: spawn.species_id.clone(),
                        zone: spawn.zone,
                        at_tick: spawn.at_tick,
                        departure_ticks: spawn.departure_ticks,
                    })
                    .collect()
            })
            .unwrap_or_default(),
    }
}

/// Copy the tick's message records into the stream: by sender, the
/// injected messages (charged first by `consume_messages`) and then the
/// sends, each with its index in its list as `seq`. Records without a
/// receipt (none once `consume_messages` has run) are skipped.
fn collect_messages(sends: &MessageReceipts, out: &mut Vec<SpectatorMessageEvent>) {
    let senders: std::collections::BTreeSet<u32> = sends
        .by_sender
        .keys()
        .chain(sends.injected.keys())
        .copied()
        .collect();
    for sender in senders {
        let lists = [
            (true, sends.injected.get(&sender)),
            (false, sends.by_sender.get(&sender)),
        ];
        for (injected, list) in lists {
            for (seq, sent) in list.into_iter().flatten().enumerate() {
                let Some(receipt) = sent.receipt.clone() else {
                    continue;
                };
                out.push(SpectatorMessageEvent {
                    sender,
                    tick: sent.message.tick,
                    seq: seq as u32,
                    target: sent.target.clone(),
                    payload: serde_json::to_value(&sent.message.payload).unwrap_or_default(),
                    receipt,
                    injected,
                });
            }
        }
    }
}

/// C10: the exposure machine's state as a stage and its progress. `Clean`
/// gives nothing (the field stays absent); a blending ratio below the mimic
/// ceiling is mimic, below the sabotage ceiling sabotage, and above it (the
/// overt phase) or `Assimilated` is assimilated.
fn exposure_stage(
    state: &CorruptionState,
    config: &crate::config::CorruptionConfig,
) -> Option<(&'static str, f32)> {
    let band = |ratio: f32, from: f32, to: f32| {
        if to > from {
            ((ratio - from) / (to - from)).clamp(0.0, 1.0)
        } else {
            1.0
        }
    };
    match *state {
        CorruptionState::Clean => None,
        CorruptionState::Blending { ratio } if ratio < config.mimic_ceiling => {
            Some(("mimic", band(ratio, 0.0, config.mimic_ceiling)))
        }
        CorruptionState::Blending { ratio } if ratio < config.sabotage_ceiling => Some((
            "sabotage",
            band(ratio, config.mimic_ceiling, config.sabotage_ceiling),
        )),
        CorruptionState::Blending { .. } | CorruptionState::Assimilated => {
            Some(("assimilated", 1.0))
        }
    }
}

/// Collect this tick's events and publish a frame every N ticks.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn publish_spectator_frame(
    clock: Res<SimClock>,
    extraction_pollution: Option<Res<ExtractionPollution>>,
    config: Res<EpisodeConfigRes>,
    running: Res<EpisodeRunning>,
    mut sink: ResMut<SpectatorSink>,
    world_events: (
        Res<RouteSnapshotCache>,
        Res<DisasterEvents>,
        Res<EventLog>,
        Option<Res<MessageReceipts>>,
    ),
    agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            &CurrentZone,
            &AgentLocation,
            &Energy,
            &Exhausted,
            &ActionBuffer,
            &ActionOutcome,
            Option<&OngoingAction>,
            &Inventory,
            &CorruptionState,
            Option<&MessageInbox>,
            Option<&BandwidthBudget>,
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
        ),
        With<ZoneBounds>,
    >,
    nodes: NodeQuery,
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
    fauna: Query<
        (
            &FaunaId,
            &Position,
            &CurrentZone,
            &FaunaType,
            &FaunaBehavior,
            &FaunaTarget,
            (
                Option<&InterestTimer>,
                Option<&FaunaMemory>,
                Option<&RepelAccumulator>,
            ),
        ),
        (With<FaunaId>, Without<AgentId>),
    >,
    schedule: Option<Res<crate::fauna_schedule::FaunaSchedule>>,
    program: Option<Res<crate::corruption_program::CorruptionProgram>>,
    structures: Query<
        (&StructureId, &Position, &Structure),
        (With<StructureId>, Without<AgentId>, Without<FaunaId>),
    >,
) {
    let (route_snapshot, disaster_events, event_log, sends) = world_events;
    let program_cfg = config.0.corruption.program_or_default();
    if sink.final_frame_sent {
        return;
    }
    if sink.header.is_none() {
        let header = build_header(
            &config.0,
            &sink,
            &nodes,
            schedule.as_deref(),
            program.as_deref(),
        );
        sink.header = Some(header);
        sink.send_header();
    }

    // Events and messages accumulate every tick so a frame covers all ticks
    // since the previous one, whatever --spectate-every is.
    for (id, effect, zones) in &disaster_events.events_this_tick {
        sink.pending_events.push(serde_json::json!({
            "disaster_id": id,
            "effect": effect,
            "zones": zones,
            "tick": clock.tick,
        }));
    }
    for ev in event_log.events.iter().chain(&event_log.spectator_only) {
        let mut event = ev.to_json();
        event["tick"] = serde_json::json!(clock.tick);
        sink.pending_events.push(event);
    }
    if let Some(sends) = sends {
        collect_messages(&sends, &mut sink.pending_messages);
    }
    for (.., inbox, _) in agents.iter() {
        let Some(inbox) = inbox else { continue };
        for m in &inbox.messages {
            let newer = sink
                .last_message
                .get(&m.sender)
                .is_none_or(|prev| prev.tick <= m.tick);
            if newer {
                let wire = MessageWire {
                    sender: m.sender,
                    tick: m.tick,
                    payload: serde_json::to_value(&m.payload).unwrap_or_default(),
                };
                sink.last_message.insert(m.sender, wire);
            }
        }
    }

    let at_max_ticks = config.0.max_ticks.is_some_and(|m| clock.tick >= m);
    let terminal = !running.0 || at_max_ticks;
    if !terminal && !clock.tick.is_multiple_of(sink.every as u64) {
        return;
    }

    let places = Places {
        zones: zones.iter().map(|(id, pos, ..)| (id.0, pos.0)).collect(),
        nodes: nodes
            .iter()
            .map(|(id, pos, ..)| (id.0 as u64, pos.0))
            .collect(),
        structures: structures
            .iter()
            .map(|(id, pos, _)| (id.0, pos.0))
            .collect(),
        outpost: outpost.iter().next().map(|(_, pos, ..)| pos.0),
        interactions: config
            .0
            .map
            .interactions
            .iter()
            .map(|control| (control.id, (control.name.clone(), control.position)))
            .collect(),
    };

    let mut node_gatherer: HashMap<u64, u32> = HashMap::new();
    // Fauna targets are agent entities; the wire names agents by id.
    let mut agent_ids: HashMap<Entity, u32> = HashMap::new();
    let mut agent_list: Vec<SpectatorAgent> = Vec::new();
    for (
        entity,
        id,
        pos,
        zone,
        location,
        energy,
        exhausted,
        buffer,
        outcome,
        ongoing,
        inventory,
        corruption,
        _,
        budget,
    ) in agents.iter()
    {
        agent_ids.insert(entity, id.0);
        let action = ongoing.map(|o| &o.action).unwrap_or(&buffer.0);
        if let (Some(_), Action::Gather { resource_node }) = (ongoing, action) {
            node_gatherer.insert(*resource_node, id.0);
        }
        let (action_target, action_target_position) = describe_target(action, &places);
        let (remaining, total) = match ongoing {
            Some(o) => {
                let elapsed = clock.tick.saturating_sub(o.started_tick) as u32;
                (
                    Some(o.ticks_remaining),
                    Some((elapsed + o.ticks_remaining).max(1)),
                )
            }
            None => (None, None),
        };
        let location = match location {
            AgentLocation::InZone(z) => AgentLocationInfo::in_zone(z.0),
            AgentLocation::OnRoute {
                route, progress, ..
            } => AgentLocationInfo::on_route(route.0, *progress),
        };
        // The truth (p4_design.md sections 7.4 and 12): on a config with a
        // corruption schedule every scientist's program stage; elsewhere,
        // a scientist the exposure machine has corrupted, its ratio mapped
        // to a stage by the ceilings (C10). Absent otherwise, so a
        // corruption-off frame keeps its bytes.
        let stage: Option<(&str, f32)> = match program.as_ref().filter(|p| p.configured) {
            Some(p) => Some((
                p.stage(id.0, clock.tick, &program_cfg).as_str(),
                p.stage_progress(id.0, clock.tick, &program_cfg),
            )),
            None => exposure_stage(corruption, &config.0.corruption),
        };
        agent_list.push(SpectatorAgent {
            agent_id: id.0,
            position: pos.0,
            location,
            current_zone: zone.0.0,
            action: action.action_type_str().to_string(),
            action_target,
            action_target_position,
            action_ticks_remaining: remaining,
            action_ticks_total: total,
            last_action: outcome.action_submitted.action_type.clone(),
            last_result: outcome.result.as_str().to_string(),
            last_result_tick: outcome.outcome_tick,
            inventory: inventory
                .slots
                .iter()
                .enumerate()
                .map(|(i, slot)| InventorySlotWire {
                    slot_index: i as u32,
                    item_type: slot.as_ref().map(|s| s.item_type.observation_id()),
                    quantity: slot.as_ref().map(|s| s.quantity).unwrap_or(0),
                    quality: slot.as_ref().map(|s| s.quality).unwrap_or(0.0),
                })
                .collect(),
            energy: energy.current,
            max_energy: energy.max,
            is_exhausted: exhausted.0,
            corruption_phase: corruption.phase_name().to_string(),
            last_message: sink.last_message.get(&id.0).cloned(),
            bandwidth_remaining: budget.map(|b| b.remaining),
            corruption_stage: stage.map(|(s, _)| s.to_string()),
            corruption_progress: stage.map(|(_, p)| p),
            quarantined_until: program
                .as_ref()
                .and_then(|p| p.quarantines.get(&id.0))
                .map(|q| q.until_tick),
        });
    }
    agent_list.sort_by_key(|a| a.agent_id);

    let mut node_list: Vec<SpectatorNode> = nodes
        .iter()
        .map(|(id, _, _, _, qty, _, accessible, _)| SpectatorNode {
            node_id: id.0 as u64,
            quantity: qty.current,
            quantity_max: qty.max,
            accessible: accessible.0,
            being_gathered_by: node_gatherer.get(&(id.0 as u64)).copied(),
        })
        .collect();
    node_list.sort_by_key(|n| n.node_id);

    let leviathan_zones: Vec<u32> = fauna
        .iter()
        .filter(|(_, _, _, t, _, _, _)| **t == FaunaType::Leviathan)
        .map(|(_, _, z, ..)| z.0.0)
        .collect();
    let mut zone_list: Vec<VisibleZone> = zones
        .iter()
        .map(|(id, _, terrain, thaw, bio, noise)| VisibleZone {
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
                    weather.weather_active_in_zone(clock.tick, id.0, config.0.outpost.zone_id)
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
        })
        .collect();
    zone_list.sort_by_key(|z| z.zone_id);
    let thaw_progress = if zone_list.is_empty() {
        0.0
    } else {
        zone_list.iter().map(|z| z.thaw_level).sum::<f32>() / zone_list.len() as f32
    };

    let mut route_list: Vec<VisibleRoute> = route_snapshot
        .entries
        .iter()
        .map(|(_, _, r)| r.clone())
        .collect();
    route_list.sort_by_key(|r| r.route_id);

    let mut fauna_list: Vec<VisibleFauna> = fauna
        .iter()
        .map(
            |(fid, pos, zone, ftype, behavior, target, (timer, memory, accum))| {
                let extras = crate::systems::output::fauna_extras(
                    clock.tick, *ftype, *behavior, timer, memory, accum,
                );
                VisibleFauna {
                    fauna_id: fid.0,
                    position: pos.0,
                    current_zone: zone.0.0,
                    fauna_type: fauna_type_str(*ftype).to_string(),
                    behavior_state: fauna_behavior_str(*behavior).to_string(),
                    apparent_target: target.0.and_then(|e| agent_ids.get(&e).copied()),
                    departs_in_ticks: extras.departs_in_ticks,
                    repel_points: extras.repel_points,
                    repel_window_remaining: extras.repel_window_remaining,
                    strike_ready: extras.strike_ready,
                }
            },
        )
        .collect();
    fauna_list.sort_by_key(|f| f.fauna_id);

    let mut structure_list: Vec<VisibleStructure> = structures
        .iter()
        .map(|(sid, pos, s)| VisibleStructure {
            structure_id: sid.0,
            position: pos.0,
            structure_type: structure_type_str(s.structure_type).to_string(),
            health_fraction: if s.max_health > 0.0 {
                s.health / s.max_health
            } else {
                0.0
            },
            operational: s.operational,
            repair_material_item: crate::content_registry::builtin()
                .expect("validated content registry")
                .repair_material_item_id(s.structure_type)
                .filter(|item| *item != "building_material")
                .map(str::to_owned),
        })
        .collect();
    structure_list.sort_by_key(|s| s.structure_id);

    let frame = SpectatorFrame {
        tick: clock.tick,
        sim_time: clock.sim_time,
        thaw_progress,
        agents: agent_list,
        nodes: node_list,
        zones: zone_list,
        routes: route_list,
        base: build_base_status(&outpost, &config.0, clock.tick),
        fauna: fauna_list,
        structures: structure_list,
        events: std::mem::take(&mut sink.pending_events),
        messages: std::mem::take(&mut sink.pending_messages),
    };

    if sink.frames_since_header >= HEADER_EVERY_FRAMES {
        sink.send_header();
    }
    sink.send(SpectatorMessage::Frame(frame));
    sink.frames_since_header += 1;
    if terminal {
        sink.final_frame_sent = true;
    }
}

/// Header republish for late joiners and the End message. Runs in Update so
/// it keeps going while a manual-step episode is paused and after the last
/// tick.
pub fn spectator_housekeeping(
    clock: Res<SimClock>,
    running: Res<EpisodeRunning>,
    outcome: Option<Res<crate::scoring::EpisodeOutcome>>,
    mut sink: ResMut<SpectatorSink>,
) {
    let due = sink
        .last_header_at
        .is_none_or(|at| at.elapsed() >= HEADER_INTERVAL);
    if due {
        sink.send_header();
    }
    if running.0 || sink.end_sent {
        return;
    }
    let Some(outcome) = outcome else {
        return;
    };
    sink.end_sent = true;
    sink.send(SpectatorMessage::End(SpectatorEnd {
        tick: clock.tick,
        outcome: outcome.score.outcome.clone(),
        score: serde_json::to_value(&outcome.score).unwrap_or_default(),
    }));
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::config::loader::load_episode_config;
    use crate::systems::{output, simulation};
    use std::path::Path;

    fn world_for(config: &str, every: u32) -> World {
        let path = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("..")
            .join("episodes")
            .join(config);
        let cfg = load_episode_config(&path).expect("episode config loads");
        let mut world = World::new();
        world.insert_resource(SimClock::new(cfg.tick_rate, false));
        world.insert_resource(GameParamsRes(cfg.params.clone()));
        world.insert_resource(EpisodeConfigRes(cfg));
        world.insert_resource(EpisodeRunning(true));
        world.insert_resource(NextEntityId(0));
        world.insert_resource(DisasterEvents::default());
        world.insert_resource(EventLog::default());
        world.insert_resource(output::RouteSnapshotCache::default());
        world.insert_resource(SpectatorSink::new(None, false, every, "test".into()));
        let mut startup = Schedule::default();
        startup.add_systems(simulation::spawn_world);
        startup.run(&mut world);
        world
    }

    fn tick_schedule() -> Schedule {
        let mut schedule = Schedule::default();
        schedule.add_systems((output::snapshot_routes, publish_spectator_frame).chain());
        schedule
    }

    fn advance(world: &mut World) {
        let mut clock = world.resource_mut::<SimClock>();
        clock.tick += 1;
        clock.sim_time += clock.dt;
    }

    #[test]
    fn frame_mirrors_the_world() {
        let mut world = world_for("latstress_1x.toml", 1);
        world
            .resource_mut::<EventLog>()
            .events
            .push(crate::ecs::resources::SimEvent {
                event_type: "terrain_change".into(),
                zone: Some(1),
                detail: "test".into(),
                data: None,
            });
        advance(&mut world);
        tick_schedule().run(&mut world);

        let sink = world.resource::<SpectatorSink>();
        assert_eq!(sink.captured.len(), 2, "header then one frame");
        let SpectatorMessage::Header(header) = &sink.captured[0] else {
            panic!("first message is the header");
        };
        let cfg = &world.resource::<EpisodeConfigRes>().0;
        assert_eq!(header.config_name, "test");
        assert_eq!(header.seed, cfg.seed);
        assert_eq!(header.nodes.len(), cfg.resources.len());
        assert_eq!(header.episode.zones.len(), cfg.map.zones.len());
        assert_eq!(header.episode.agent_count, cfg.agents.count);

        let SpectatorMessage::Frame(frame) = &sink.captured[1] else {
            panic!("second message is a frame");
        };
        assert_eq!(frame.tick, 1);
        assert_eq!(frame.agents.len() as u32, cfg.agents.count);
        assert!(
            frame
                .agents
                .windows(2)
                .all(|w| w[0].agent_id < w[1].agent_id)
        );
        assert_eq!(frame.nodes.len(), header.nodes.len());
        assert_eq!(frame.zones.len(), cfg.map.zones.len());
        assert_eq!(frame.routes.len(), cfg.map.routes.len());
        assert_eq!(
            frame.base.thermal.buffer_max,
            cfg.outpost.thermal.buffer_max
        );
        assert_eq!(frame.events.len(), 1);
        assert_eq!(frame.events[0]["event_type"], "terrain_change");
        assert_eq!(frame.agents[0].action, "noop");
        // The event log is read, never drained: export_observations owns it.
        assert_eq!(world.resource::<EventLog>().events.len(), 1);
    }

    #[test]
    fn frames_follow_spectate_every_and_carry_skipped_events() {
        let mut world = world_for("latstress_1x.toml", 3);
        let mut schedule = tick_schedule();
        for t in 1..=7u64 {
            advance(&mut world);
            let mut log = world.resource_mut::<EventLog>();
            log.events.clear();
            log.events.push(crate::ecs::resources::SimEvent {
                event_type: format!("e{t}"),
                zone: None,
                detail: String::new(),
                data: None,
            });
            schedule.run(&mut world);
        }
        let sink = world.resource::<SpectatorSink>();
        let frames: Vec<&SpectatorFrame> = sink
            .captured
            .iter()
            .filter_map(|m| match m {
                SpectatorMessage::Frame(f) => Some(f),
                _ => None,
            })
            .collect();
        assert_eq!(
            frames.iter().map(|f| f.tick).collect::<Vec<_>>(),
            vec![3, 6]
        );
        // Frame 6 covers ticks 4, 5 and 6.
        let names: Vec<&str> = frames[1]
            .events
            .iter()
            .map(|e| e["event_type"].as_str().unwrap())
            .collect();
        assert_eq!(names, vec!["e4", "e5", "e6"]);
    }

    #[test]
    fn terminal_frame_is_sent_once_off_cadence() {
        let mut world = world_for("latstress_1x.toml", 100);
        let mut schedule = tick_schedule();
        advance(&mut world);
        world.resource_mut::<EpisodeRunning>().0 = false;
        schedule.run(&mut world);
        advance(&mut world);
        schedule.run(&mut world);
        let sink = world.resource::<SpectatorSink>();
        let ticks: Vec<u64> = sink.captured.iter().filter_map(|m| m.tick()).collect();
        assert_eq!(ticks, vec![1]);
    }

    #[test]
    fn restart_after_restore_forgets_the_episode() {
        let mut world = world_for("latstress_1x.toml", 1);
        advance(&mut world);
        tick_schedule().run(&mut world);
        let mut sink = world.resource_mut::<SpectatorSink>();
        sink.pending_events
            .push(serde_json::json!({"event_type": "stale"}));
        sink.last_message.insert(
            0,
            MessageWire {
                sender: 0,
                tick: 900,
                payload: serde_json::Value::Null,
            },
        );
        sink.final_frame_sent = true;
        sink.end_sent = true;
        sink.frames_since_header = 5;
        sink.captured.clear();
        let run_id = sink.run_id().to_string();

        sink.restart_after_restore();
        assert!(sink.pending_events.is_empty());
        assert!(sink.last_message.is_empty());
        assert!(!sink.final_frame_sent && !sink.end_sent);
        assert_eq!(sink.frames_since_header, 0);
        let [SpectatorMessage::Header(header)] = sink.captured.as_slice() else {
            panic!("the header is republished: {:?}", sink.captured);
        };
        assert_eq!(header.run_id, run_id, "a restore keeps the run");
    }

    #[test]
    fn run_ids_differ_between_sinks() {
        let a = SpectatorSink::new(None, false, 1, "a".into());
        std::thread::sleep(std::time::Duration::from_millis(1));
        let b = SpectatorSink::new(None, false, 1, "a".into());
        assert!(!a.run_id().is_empty());
        assert_ne!(a.run_id(), b.run_id());
    }

    // ------------------------------------------------------------------ //
    // Visibility parity fixture (docs/reboot/ui_design.md section 3.5)
    // ------------------------------------------------------------------ //

    /// Where the viewer's copy of the observation filter is pinned.
    const FOG_FIXTURE: &str = "../thaw-viewer/tests/fixtures/fog_visibility.json";
    const FOG_FIXTURE_CONFIG: &str = "fog_r60_1x";
    const FOG_FIXTURE_TICKS: u64 = 52;

    /// One tick of the scripted path: where the two scientists stand,
    /// whether outpost power is down, the fauna in the world, and a node
    /// quantity to set (a gather or regrowth the script stands in for).
    struct FogStep {
        at: [Position2D; 2],
        power_down: bool,
        fauna: Vec<(u32, FaunaType, FaunaBehavior, Position2D)>,
        set_quantity: Option<(u32, &'static str, f32)>,
    }

    const BEHAVIORS: [FaunaBehavior; 7] = [
        FaunaBehavior::Dormant,
        FaunaBehavior::Patrolling,
        FaunaBehavior::Alert,
        FaunaBehavior::Hunting,
        FaunaBehavior::Attacking,
        FaunaBehavior::Retreating,
        FaunaBehavior::Lurking,
    ];

    fn p(x: f32, y: f32) -> Position2D {
        Position2D { x, y }
    }

    /// The path on fog_r60_1x (R = 60; zone 0 at the origin, 2 at (-80, 0),
    /// 3 at (90, 30), 1 at (-120, 60)). Zone 1's ore node is moved to
    /// (-90, 60) before the first frame, off its zone center.
    fn fog_step(t: u64) -> FogStep {
        let mut step = FogStep {
            at: [p(0.0, 0.0), p(0.0, 0.0)],
            power_down: false,
            fauna: Vec::new(),
            set_quantity: None,
        };
        match t {
            // At the outpost together.
            1..=4 => {}
            // Zone 2 and zone 3 exactly at R: the edge is inclusive.
            5..=8 => step.at = [p(-20.0, 0.0), p(30.0, 30.0)],
            // Just beyond R.
            9..=12 => step.at = [p(-19.5, 0.0), p(29.5, 30.0)],
            // S0 sees zone 1's moved node (50 away) but not zone 1's
            // center (80 away); the two scientists are exactly R apart.
            13..=16 => step.at = [p(-40.0, 60.0), p(20.0, 60.0)],
            // Now just more than R apart.
            17..=20 => step.at = [p(-40.0, 60.0), p(20.5, 60.0)],
            // On routes: S0 between zones 0 and 1, S1 between 3 and 4.
            21..=24 => step.at = [p(-100.0, 50.0), p(135.0, 30.0)],
            // Zone 3 and zone 5 50 away: in view at R, out at 0.75 R.
            // Power is down from 27 to 30, and zone 3's node drops while
            // S0 cannot see it.
            25..=32 => {
                step.at = [p(40.0, 30.0), p(0.0, -40.0)];
                step.power_down = (27..=30).contains(&t);
                if t == 25 {
                    step.set_quantity = Some((3, "CryoCrystal", 40.0));
                }
                if t == 28 {
                    step.set_quantity = Some((3, "CryoCrystal", 10.0));
                }
            }
            // Stalkers at 25 and 35 percent of R from S0 and a grazer at
            // 50, through every behavior state, with power up (33-39) and
            // down (40-46). At 0.75 R the stalker 15 away is past 30
            // percent of range and the grazer past the range.
            33..=46 => {
                step.at = [p(0.0, 0.0), p(-80.0, 0.0)];
                step.power_down = t >= 40;
                let state = BEHAVIORS[((t - 33) % 7) as usize];
                step.fauna = vec![
                    (1, FaunaType::Stalker, state, p(15.0, 0.0)),
                    (2, FaunaType::Stalker, state, p(0.0, 21.0)),
                    (3, FaunaType::Grazer, state, p(0.0, -50.0)),
                ];
                if t == 33 {
                    step.set_quantity = Some((2, "GeothermalOre", 5.0));
                }
            }
            // S1 steps just out of range of zone 2, whose node then regrows
            // out of its view: the memory goes stale.
            _ => {
                step.at = [p(0.0, 0.0), p(-19.5, 0.0)];
                if t == 48 {
                    step.set_quantity = Some((2, "GeothermalOre", 30.0));
                }
            }
        }
        step
    }

    fn resource_name(rtype: &ResourceType) -> String {
        match rtype {
            ResourceType::GeothermalOre => "GeothermalOre".to_string(),
            ResourceType::CryoCrystal => "CryoCrystal".to_string(),
            ResourceType::XenofloraSample => "XenofloraSample".to_string(),
            ResourceType::Custom(id) => id.clone(),
        }
    }

    fn apply_fog_step(world: &mut World, step: &FogStep) {
        let mut agents = world.query::<(&AgentId, &mut Position)>();
        for (id, mut pos) in agents.iter_mut(world) {
            pos.0 = step.at[id.0 as usize];
        }
        let mut outpost = world.query::<&mut PowerGenerator>();
        for mut power in outpost.iter_mut(world) {
            power.buffer = if step.power_down { 0.0 } else { 25.0 };
        }
        // The sim's rule (simulation.rs, power status): 0.75 of the range
        // while power.health > 0 && power.buffer > 0 fails.
        let mut status = world.resource_mut::<PowerStatus>();
        status.operational = !step.power_down;
        status.perception_factor = if step.power_down { 0.75 } else { 1.0 };
        status.comm_range_factor = if step.power_down { 0.5 } else { 1.0 };

        let mut fauna = world.query_filtered::<Entity, With<FaunaId>>();
        let old: Vec<Entity> = fauna.iter(world).collect();
        for e in old {
            world.despawn(e);
        }
        for (id, ftype, behavior, pos) in &step.fauna {
            world.spawn(crate::ecs::bundles::FaunaBundle {
                fauna_id: FaunaId(*id),
                position: Position(*pos),
                velocity: Velocity(Position2D::default()),
                current_zone: CurrentZone(ZoneId(0)),
                fauna_type: *ftype,
                behavior: *behavior,
                stats: FaunaStats {
                    speed_multiplier: 0.5,
                    damage: 5.0,
                    perception_range: 50.0,
                },
                target: FaunaTarget(None),
                home_zone: FaunaHomeZone(ZoneId(0)),
                interest_timer: InterestTimer(0),
                memory: FaunaMemory::at(*pos),
                forager_fed_ticks: ForagerFedTicks::default(),
            });
        }

        if let Some((zone, rtype, q)) = step.set_quantity {
            let mut nodes =
                world.query::<(&CurrentZone, &ResourceNodeType, &mut ResourceQuantity)>();
            for (z, t, mut qty) in nodes.iter_mut(world) {
                if z.0.0 == zone && resource_name(&t.0) == rtype {
                    qty.current = q;
                }
            }
        }
    }

    /// What the fixture keeps of one observation: the ids of everything in
    /// view and the visible nodes as the scripted memory reads them.
    fn observation_record(obs: &serde_json::Value) -> serde_json::Value {
        let ids = |list: &str, key: &str| -> Vec<u64> {
            let mut out: Vec<u64> = obs[list]
                .as_array()
                .map(|a| a.iter().filter_map(|v| v[key].as_u64()).collect())
                .unwrap_or_default();
            out.sort_unstable();
            out
        };
        let mut resources: Vec<serde_json::Value> = obs["visible_resources"]
            .as_array()
            .cloned()
            .unwrap_or_default()
            .into_iter()
            .map(|r| {
                serde_json::json!({
                    "node_id": r["node_id"],
                    "zone_id": r["zone_id"],
                    "resource_type": r["resource_type"],
                    "estimated_quantity": r["estimated_quantity"],
                    "quantity_max": r["quantity_max"],
                    "regen_rate": r["regen_rate"],
                    "accessible": r["accessible"],
                    "position": r["position"],
                })
            })
            .collect();
        resources.sort_by_key(|r| r["node_id"].as_u64());
        serde_json::json!({
            "tick": obs["tick"],
            "zones": ids("visible_zones", "zone_id"),
            "nodes": ids("visible_resources", "node_id"),
            "routes": ids("visible_routes", "route_id"),
            "agents": ids("visible_agents", "agent_id"),
            "fauna": ids("visible_fauna", "fauna_id"),
            "visible_resources": resources,
        })
    }

    /// Run the scripted path through `publish_spectator_frame` and
    /// `export_observations` and render the fixture: the spectator messages
    /// (header then one frame per tick) and, per tick and scientist, what
    /// its observation held. One JSON value per line.
    fn render_fog_fixture() -> String {
        let mut world = world_for(&format!("{FOG_FIXTURE_CONFIG}.toml"), 1);
        let seed = world.resource::<EpisodeConfigRes>().0.seed;
        world.insert_resource(PowerStatus::default());
        world.insert_resource(SimRngs::new(seed));
        world.insert_resource(MessageReceipts::default());
        world.resource_mut::<SpectatorSink>().config_name = FOG_FIXTURE_CONFIG.into();

        // Observations in JSON mode on a loopback port the OS picks.
        let (sockets, endpoints) = crate::net::create_zmq_sockets(
            crate::net::EndpointMode::Auto,
            true,
            &crate::net::EndpointOverrides {
                obs: None,
                act: None,
                state: None,
                ctrl: None,
            },
        )
        .expect("sockets bind");
        world.insert_resource(sockets);
        let ctx = zmq::Context::new();
        let sub = ctx.socket(zmq::SUB).expect("sub");
        sub.connect(&endpoints.obs).expect("connect obs");
        sub.set_subscribe(b"").expect("subscribe");
        sub.set_rcvtimeo(5000).expect("rcvtimeo");
        // Let the subscription reach the publisher before the first tick.
        std::thread::sleep(Duration::from_millis(300));

        // Move zone 1's ore node off its zone center, before the header.
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &mut Position)>();
        for (z, t, mut pos) in nodes.iter_mut(&mut world) {
            if z.0.0 == 1 && t.0 == ResourceType::GeothermalOre {
                pos.0 = p(-90.0, 60.0);
            }
        }

        let mut schedule = Schedule::default();
        schedule.add_systems(
            (
                output::snapshot_routes,
                publish_spectator_frame,
                output::export_observations,
            )
                .chain(),
        );
        let agents = world.resource::<EpisodeConfigRes>().0.agents.count as usize;
        let mut observations = Vec::new();
        for t in 1..=FOG_FIXTURE_TICKS {
            advance(&mut world);
            apply_fog_step(&mut world, &fog_step(t));
            schedule.run(&mut world);
            let mut got: Vec<(u32, serde_json::Value)> = Vec::new();
            while got.len() < agents {
                let msg = sub.recv_bytes(0).expect("observation arrives");
                let agent = u32::from_le_bytes(msg[0..4].try_into().unwrap());
                let tick = u64::from_le_bytes(msg[4..12].try_into().unwrap());
                assert_eq!(tick, t, "observation of another tick");
                let obs: serde_json::Value = serde_json::from_slice(&msg[12..]).unwrap();
                got.push((agent, obs));
            }
            got.sort_by_key(|(a, _)| *a);
            for (agent, obs) in got {
                let mut rec = observation_record(&obs);
                rec["agent"] = agent.into();
                rec["power_down"] = fog_step(t).power_down.into();
                observations.push(rec);
            }
        }

        let sink = world.resource::<SpectatorSink>();
        let mut lines = Vec::new();
        for msg in &sink.captured {
            let mut msg = msg.clone();
            if let SpectatorMessage::Header(h) = &mut msg {
                // Per process, and per release: neither is about visibility.
                h.run_id = "fixture".into();
                h.protocol_version = "fixture".into();
            }
            lines.push(serde_json::to_string(&msg).unwrap());
        }
        let obs_lines: Vec<String> = observations
            .iter()
            .map(|o| serde_json::to_string(o).unwrap())
            .collect();
        format!(
            "{{\n\"about\": \"Generated by the thaw-sim test fog_visibility_fixture_is_current \
             (thaw-sim/src/systems/spectator.rs) on {FOG_FIXTURE_CONFIG}. Do not hand-edit: \
             rerun it with THAW_UPDATE_FIXTURES=1. See docs/reboot/ui_design.md section 3.5.\",\n\
             \"config\": \"{FOG_FIXTURE_CONFIG}\",\n\
             \"messages\": [\n{}\n],\n\
             \"observations\": [\n{}\n]\n}}\n",
            lines.join(",\n"),
            obs_lines.join(",\n")
        )
    }

    /// The viewer's visibility rule is a copy of the observation filter.
    /// This fixture pins it: with THAW_UPDATE_FIXTURES=1 the test writes
    /// it, otherwise it fails when the checked-in file differs from what the
    /// sim produces now. After regenerating, run the viewer's parity test
    /// (`cd thaw-viewer && cargo test fog_parity`) and
    /// `tools/viewer/fog_parity_memory.py`.
    #[test]
    fn fog_visibility_fixture_is_current() {
        let rendered = render_fog_fixture();
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join(FOG_FIXTURE);
        if std::env::var("THAW_UPDATE_FIXTURES").as_deref() == Ok("1") {
            std::fs::create_dir_all(path.parent().unwrap()).unwrap();
            std::fs::write(&path, &rendered).unwrap();
            return;
        }
        let current = std::fs::read_to_string(&path).unwrap_or_default();
        assert!(
            current == rendered,
            "{} is stale: the sim's observations or spectator frames changed. \
             Regenerate it with `THAW_UPDATE_FIXTURES=1 cargo test -p thaw-sim \
             fog_visibility_fixture`, then run `.venv/bin/python \
             tools/viewer/fog_parity_memory.py` and the viewer's tests.",
            path.display()
        );
    }

    #[test]
    fn target_description() {
        let places = Places {
            zones: HashMap::from([(2, Position2D { x: 10.0, y: 5.0 })]),
            nodes: HashMap::from([(4, Position2D { x: 10.0, y: 5.0 })]),
            structures: HashMap::new(),
            outpost: Some(Position2D { x: 0.0, y: 0.0 }),
            interactions: HashMap::new(),
        };
        let (label, pos) = describe_target(
            &Action::Move {
                target: Position2D { x: 10.0, y: 5.0 },
            },
            &places,
        );
        assert_eq!(label.as_deref(), Some("zone 2"));
        assert_eq!(pos.map(|p| p.x), Some(10.0));
        let (label, _) = describe_target(&Action::Gather { resource_node: 4 }, &places);
        assert_eq!(label.as_deref(), Some("node 4"));
        let (label, pos) = describe_target(&Action::Deposit { target: 0, slot: 1 }, &places);
        assert_eq!(label.as_deref(), Some("outpost slot 1"));
        assert_eq!(pos.map(|p| p.x), Some(0.0));
        let (label, pos) = describe_target(&Action::Noop, &places);
        assert!(label.is_none() && pos.is_none());
    }
}
