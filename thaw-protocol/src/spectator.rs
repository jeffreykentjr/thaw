//! Spectator stream: the full, unfogged world state for viewers and
//! recorders.
//!
//! The sim publishes these on a dedicated PUB socket (`--zmq-spectate`), not
//! on the state socket, whose consumers treat any message with an `outcome`
//! key as the terminal score. A stream is self-describing: every message is a
//! `SpectatorMessage` tagged by `kind`:
//!
//! - `header` once at startup, again periodically so late joiners can draw
//!   the map, and right after a world restore: episode info, config name,
//!   seed, the static resource node list and a per-process run id.
//! - `frame` every N ticks: agents, nodes, zones, routes, base, fauna,
//!   structures and the events since the previous frame. A frame whose tick
//!   is below the previous one follows a world restore (a rewind).
//! - `end` when the episode finishes, with the outcome and the score. Once
//!   per run, and again whenever a restore rewinds the world and the
//!   episode ends once more.
//!
//! Encoding: MessagePack with named fields (`rmp_serde::to_vec_named`, see
//! `SpectatorMessage::to_msgpack`) or JSON. Named fields matter: several
//! embedded wire types skip `None` fields, which a positional encoding cannot
//! represent. Recordings (`.thawrec`) are a sequence of
//! `[len u32 LE][msgpack SpectatorMessage]` records.

use serde::{Deserialize, Serialize};

use crate::types::{MessageTarget, Position2D};
use crate::wire::{
    AgentLocationInfo, BaseStatus, EpisodeInfo, InventorySlotWire, MessageReceipt, MessageWire,
    VisibleFauna, VisibleRoute, VisibleStructure, VisibleZone,
};

/// Version of the spectator message layout. Appended fields carry
/// `#[serde(default)]` and do not bump it.
pub const SPECTATOR_SCHEMA: u32 = 1;

// A header is larger than a frame's inline part (a frame keeps its lists on
// the heap). Messages are decoded one at a time and not stored in bulk, so
// boxing the header would only complicate every match on it.
#[allow(clippy::large_enum_variant)]
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case")]
pub enum SpectatorMessage {
    Header(SpectatorHeader),
    Frame(SpectatorFrame),
    End(SpectatorEnd),
}

/// Static description of the episode. Everything a viewer needs to draw the
/// map before the first frame arrives.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectatorHeader {
    pub schema: u32,
    /// thaw-protocol version the sim was compiled with.
    pub protocol_version: String,
    /// Episode config name (file stem of the TOML).
    pub config_name: String,
    pub seed: u64,
    /// Frames are published every this many ticks.
    pub spectate_every: u32,
    /// Same payload agents receive at registration: tick rate, max ticks,
    /// agent count, zones, routes, outpost with subsystem maxima, params.
    pub episode: EpisodeInfo,
    /// Every resource node in the world, fog ignored.
    pub nodes: Vec<SpectatorNodeInfo>,
    /// Identifies one sim process, so a rerun of the same config and seed
    /// has a different header. Empty from a sim older than this field.
    #[serde(default)]
    pub run_id: String,
    /// Restores this sim process has served. A Restore republishes the
    /// header with this incremented, so the header differs from the one
    /// before it and a relay drops what it cached of the lost timeline (its
    /// latest frame and End) at once. 0 from a sim older than this field.
    #[serde(default)]
    pub restore_seq: u32,
    /// The episode's realized fauna schedule (0.8.0), for countdowns. World
    /// truth: no observation carries it. Empty and left out when the config
    /// has none.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub fauna_schedule: Vec<ScheduledFaunaSpawn>,
    /// The episode's realized corruption schedule (0.10.0): who is
    /// corrupted and when. World truth: no observation or seat message
    /// carries it. Left out when the config has none.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub corruption_schedule: Vec<ScheduledCorruptionOnset>,
    /// True on a null twin (`dry_run`): the schedule was drawn and nothing
    /// is applied.
    #[serde(default, skip_serializing_if = "is_false")]
    pub corruption_dry_run: bool,
}

/// One scheduled corruption onset: scientist `agent` on tick `tick`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ScheduledCorruptionOnset {
    pub agent: u32,
    pub tick: u64,
}

/// One scheduled spawn: `kind` in `zone` on tick `at_tick`, a leviathan
/// staying `departure_ticks`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ScheduledFaunaSpawn {
    pub kind: crate::types::FaunaKind,
    pub zone: u32,
    pub at_tick: u64,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub departure_ticks: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub species_id: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectatorNodeInfo {
    pub node_id: u64,
    pub zone_id: u32,
    pub position: Position2D,
    /// Sim spelling: "GeothermalOre", "CryoCrystal", "XenofloraSample".
    pub resource_type: String,
    pub quantity_max: f32,
    pub quality: f32,
    pub regen_rate: f32,
    pub requires_thaw_level: f32,
}

/// True world state at one tick.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectatorFrame {
    pub tick: u64,
    pub sim_time: f64,
    /// Mean zone thaw level in [0, 1].
    pub thaw_progress: f32,
    pub agents: Vec<SpectatorAgent>,
    pub nodes: Vec<SpectatorNode>,
    pub zones: Vec<VisibleZone>,
    pub routes: Vec<VisibleRoute>,
    pub base: BaseStatus,
    pub fauna: Vec<VisibleFauna>,
    pub structures: Vec<VisibleStructure>,
    /// Disaster and sim events since the previous frame, in the same JSON
    /// shape agents see in `Observation::events`.
    pub events: Vec<serde_json::Value>,
    /// Every message sent since the previous frame, rejected ones included,
    /// with its receipt, plus the messages corruption injected. In the
    /// order the sim handled them: by the tick it charged them, then by
    /// sender, then injected before sent, then by `seq`. Empty (and left out) from a sim older
    /// than this field and on frames with no message.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub messages: Vec<SpectatorMessageEvent>,
}

/// One message on the spectator stream: the sim's own record of it,
/// copied before `export_observations` drains the tick's receipts.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectatorMessageEvent {
    pub sender: u32,
    /// The message's own tick: the tick the sim read it, or for an
    /// injected message the tick corruption queued it. An injected message
    /// is charged and delivered on the next tick and appears in the frame
    /// that covers that one.
    pub tick: u64,
    /// Index of the message in the sender's list for the tick: its sends,
    /// or, for an injected message, its injected messages.
    pub seq: u32,
    pub target: MessageTarget,
    /// The payload in the JSON shape of `MessageWire::payload`.
    pub payload: serde_json::Value,
    /// The receipt the sender's observation carries. An injected message
    /// gets a receipt of the same shape that no observation carries:
    /// `delivered` with its recipients when charged, else `no_bandwidth`.
    pub receipt: MessageReceipt,
    /// Queued by corruption (`inject_corrupt_messages`), not by the
    /// scientist's controller.
    #[serde(default, skip_serializing_if = "is_false")]
    pub injected: bool,
}

fn is_false(value: &bool) -> bool {
    !*value
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectatorAgent {
    pub agent_id: u32,
    pub position: Position2D,
    pub location: AgentLocationInfo,
    /// Zone the agent is in, or the zone it last left while on a route.
    pub current_zone: u32,
    /// Action type as in `Action::action_type_str`: "noop", "move",
    /// "gather", "process", "deposit", "build", "repair", "maintenance", "repel",
    /// "send_message".
    pub action: String,
    /// Short human-readable target, e.g. "node 3", "zone 2",
    /// "station 0 slot 1".
    pub action_target: Option<String>,
    /// Where the target is, when it has a position.
    pub action_target_position: Option<Position2D>,
    /// Multi-tick actions only (gather, process, build, repair, maintenance, repel).
    pub action_ticks_remaining: Option<u32>,
    pub action_ticks_total: Option<u32>,
    /// Last resolved action: its type, result ("success", "started",
    /// "failed_precondition", ...) and the tick it resolved. Instant actions
    /// such as deposit never show in `action`, only here.
    #[serde(default)]
    pub last_action: String,
    pub last_result: String,
    #[serde(default)]
    pub last_result_tick: u64,
    pub inventory: Vec<InventorySlotWire>,
    pub energy: f32,
    pub max_energy: f32,
    pub is_exhausted: bool,
    pub corruption_phase: String,
    /// Most recent message from this agent that reached any inbox.
    pub last_message: Option<MessageWire>,
    /// Bandwidth left after every charge of the tick, injected messages
    /// included. `None` from a sim older than this field.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub bandwidth_remaining: Option<u32>,
    /// The scientist's corruption stage (0.10.0): `clean`, `mimic`,
    /// `sabotage` or `assimilated`. Present on configs with a corruption
    /// schedule, and for a scientist the exposure machine has corrupted.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub corruption_stage: Option<String>,
    /// Progress through the current stage, 0 to 1, for a gradual tint.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub corruption_progress: Option<f32>,
    /// The first tick the scientist is free of its quarantine, while one
    /// runs.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub quarantined_until: Option<u64>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectatorNode {
    pub node_id: u64,
    pub quantity: f32,
    pub quantity_max: f32,
    pub accessible: bool,
    pub being_gathered_by: Option<u32>,
}

/// Terminal message. The score is the same EpisodeScore the state socket
/// carries, as a JSON value so this crate does not depend on the sim's
/// scoring types.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectatorEnd {
    pub tick: u64,
    pub outcome: String,
    pub score: serde_json::Value,
}

impl SpectatorMessage {
    pub fn tick(&self) -> Option<u64> {
        match self {
            SpectatorMessage::Header(_) => None,
            SpectatorMessage::Frame(f) => Some(f.tick),
            SpectatorMessage::End(e) => Some(e.tick),
        }
    }

    /// MessagePack with named fields.
    pub fn to_msgpack(&self) -> Vec<u8> {
        rmp_serde::to_vec_named(self).expect("spectator msgpack serialization failed")
    }

    pub fn to_json(&self) -> Vec<u8> {
        serde_json::to_vec(self).expect("spectator json serialization failed")
    }

    pub fn encode(&self, json: bool) -> Vec<u8> {
        if json {
            self.to_json()
        } else {
            self.to_msgpack()
        }
    }

    /// Decode either encoding. A JSON message starts with `{`; a MessagePack
    /// message is a map, whose first byte is never `{` (0x7b is a positive
    /// fixint in MessagePack).
    pub fn decode(bytes: &[u8]) -> Result<Self, String> {
        match bytes.iter().find(|b| !b.is_ascii_whitespace()) {
            Some(b'{') => serde_json::from_slice(bytes).map_err(|e| format!("json: {e}")),
            Some(_) => rmp_serde::from_slice(bytes).map_err(|e| format!("msgpack: {e}")),
            None => Err("empty spectator message".into()),
        }
    }
}

/// Append one `.thawrec` record: `[len u32 LE][payload]`.
pub fn write_record(out: &mut Vec<u8>, payload: &[u8]) {
    out.extend_from_slice(&(payload.len() as u32).to_le_bytes());
    out.extend_from_slice(payload);
}

/// Split a `.thawrec` byte buffer into its payloads. A truncated trailing
/// record (a recorder killed mid-write) is dropped, not an error.
pub fn split_records(bytes: &[u8]) -> Vec<&[u8]> {
    let mut out = Vec::new();
    let mut at = 0usize;
    while at + 4 <= bytes.len() {
        let len =
            u32::from_le_bytes([bytes[at], bytes[at + 1], bytes[at + 2], bytes[at + 3]]) as usize;
        let start = at + 4;
        let Some(end) = start.checked_add(len) else {
            break;
        };
        if end > bytes.len() {
            break;
        }
        out.push(&bytes[start..end]);
        at = end;
    }
    out
}

/// Decode every record of a `.thawrec` buffer.
pub fn read_recording(bytes: &[u8]) -> Result<Vec<SpectatorMessage>, String> {
    split_records(bytes)
        .into_iter()
        .map(SpectatorMessage::decode)
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::wire::{
        BandwidthInfo, OutpostInfo, ParamsInfo, ProcessingStationStatus, RouteInfo, SubsystemInfo,
        SubsystemStatus, ZoneInfo,
    };

    fn subsystem(buffer: f32) -> SubsystemStatus {
        SubsystemStatus {
            buffer,
            buffer_max: 30.0,
            health: 1.0,
            operational: true,
        }
    }

    fn sub_info() -> SubsystemInfo {
        SubsystemInfo {
            initial_buffer: 20.0,
            buffer_max: 30.0,
            drain_rate: 0.01,
        }
    }

    pub(crate) fn sample_header() -> SpectatorHeader {
        SpectatorHeader {
            fauna_schedule: Vec::new(),
            corruption_schedule: Vec::new(),
            corruption_dry_run: false,
            schema: SPECTATOR_SCHEMA,
            protocol_version: crate::VERSION.to_string(),
            config_name: "latstress_1x".into(),
            seed: 42,
            spectate_every: 2,
            episode: EpisodeInfo {
                tick_rate: 60.0,
                realtime_lock: false,
                max_ticks: Some(3500),
                required_actions: None,
                mode: "endurance".into(),
                extraction: None,
                scenario_criteria: None,
                zones: vec![
                    ZoneInfo {
                        zone_id: 0,
                        position: Position2D { x: 0.0, y: 0.0 },
                        initial_terrain: "frozen".into(),
                        initial_thaw_level: 0.0,
                        name: None,
                    },
                    ZoneInfo {
                        zone_id: 1,
                        position: Position2D { x: 40.0, y: 10.0 },
                        initial_terrain: "thawing".into(),
                        initial_thaw_level: 0.3,
                        name: None,
                    },
                ],
                routes: vec![RouteInfo {
                    route_id: 0,
                    zone_a: 0,
                    zone_b: 1,
                    initial_traversable: true,
                    interaction_gate: false,
                    base_traversal_cost: 1.0,
                    length: 41.2,
                    initial_terrain: "frozen".into(),
                }],
                thaw_centers: vec![],
                outpost: OutpostInfo {
                    zone_id: 0,
                    position: Position2D { x: 0.0, y: 0.0 },
                    initial_integrity: 100.0,
                    thermal: sub_info(),
                    power: sub_info(),
                    biofilter: sub_info(),
                    processing_slots: 2,
                    raw_cache_slots: None,
                    raw_cache_unit_capacity: None,
                    maintenance_enabled: None,
                },
                agent_count: 1,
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
                resource_types: vec!["GeothermalOre".into()],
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
                    tick_compression: 3.0,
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
                node_id: 7,
                zone_id: 1,
                position: Position2D { x: 40.0, y: 10.0 },
                resource_type: "GeothermalOre".into(),
                quantity_max: 80.0,
                quality: 0.7,
                regen_rate: 0.018,
                requires_thaw_level: 0.0,
            }],
            run_id: "run-1".into(),
            restore_seq: 0,
        }
    }

    pub(crate) fn sample_frame(tick: u64) -> SpectatorFrame {
        SpectatorFrame {
            tick,
            sim_time: tick as f64 / 60.0,
            thaw_progress: 0.15,
            agents: vec![
                SpectatorAgent {
                    agent_id: 0,
                    position: Position2D { x: 20.0, y: 5.0 },
                    location: AgentLocationInfo::on_route(0, 0.5),
                    current_zone: 0,
                    action: "move".into(),
                    action_target: Some("zone 1".into()),
                    action_target_position: Some(Position2D { x: 40.0, y: 10.0 }),
                    action_ticks_remaining: None,
                    action_ticks_total: None,
                    last_action: "move".into(),
                    last_result: "pending".into(),
                    last_result_tick: tick,
                    inventory: vec![InventorySlotWire {
                        slot_index: 0,
                        item_type: Some("GeothermalOre".into()),
                        quantity: 3,
                        quality: 0.7,
                    }],
                    energy: 88.5,
                    max_energy: 100.0,
                    is_exhausted: false,
                    corruption_phase: "clean".into(),
                    last_message: Some(MessageWire {
                        sender: 0,
                        tick: tick - 1,
                        payload: serde_json::json!({"RoleDeclaration": {"role": "hauler"}}),
                    }),
                    bandwidth_remaining: Some(6),
                    corruption_stage: None,
                    corruption_progress: None,
                    quarantined_until: None,
                },
                SpectatorAgent {
                    agent_id: 1,
                    position: Position2D { x: 40.0, y: 10.0 },
                    location: AgentLocationInfo::in_zone(1),
                    current_zone: 1,
                    action: "gather".into(),
                    action_target: Some("node 7".into()),
                    action_target_position: Some(Position2D { x: 40.0, y: 10.0 }),
                    action_ticks_remaining: Some(2),
                    action_ticks_total: Some(3),
                    last_action: "gather".into(),
                    last_result: "started".into(),
                    last_result_tick: tick - 1,
                    inventory: vec![],
                    energy: 70.0,
                    max_energy: 100.0,
                    is_exhausted: false,
                    corruption_phase: "clean".into(),
                    last_message: None,
                    bandwidth_remaining: None,
                    corruption_stage: None,
                    corruption_progress: None,
                    quarantined_until: None,
                },
            ],
            nodes: vec![SpectatorNode {
                node_id: 7,
                quantity: 61.5,
                quantity_max: 80.0,
                accessible: true,
                being_gathered_by: Some(1),
            }],
            zones: vec![VisibleZone {
                zone_id: 1,
                terrain: "thawing".into(),
                thaw_level: 0.31,
                biosphere_activity: 0.1,
                has_leviathan: false,
                noise_level: 0.0,
                extraction_pollution: None,
                weather_active: None,
                weather_energy_drain_per_tick: None,
            }],
            routes: vec![VisibleRoute {
                route_id: 0,
                zone_a: 0,
                zone_b: 1,
                traversable: true,
                terrain: "frozen".into(),
                thaw_level: 0.0,
                movement_speed_multiplier: None,
                slowdown_ends_at_tick: None,
            }],
            base: BaseStatus {
                integrity: 97.0,
                thermal: subsystem(18.0),
                power: subsystem(22.5),
                biofilter: subsystem(12.25),
                contamination_level: 0.0,
                processing_station: ProcessingStationStatus {
                    total_slots: 2,
                    occupied_slots: 1,
                    operational: true,
                },
                extraction_depot: None,
            },
            fauna: vec![],
            structures: vec![],
            events: vec![serde_json::json!({"event_type": "terrain_change", "zone": 1})],
            messages: vec![
                sample_message(tick, 0, false, "delivered", vec![1]),
                sample_message(tick, 1, false, "no_bandwidth", vec![]),
                sample_message(tick, 0, true, "delivered", vec![1]),
            ],
        }
    }

    fn sample_message(
        tick: u64,
        seq: u32,
        injected: bool,
        status: &str,
        delivered_to: Vec<u32>,
    ) -> SpectatorMessageEvent {
        let cost = if status == "delivered" { 2 } else { 0 };
        SpectatorMessageEvent {
            sender: 0,
            tick,
            seq,
            target: MessageTarget::Broadcast,
            payload: serde_json::json!({"Note": {"text": "claim z3"}}),
            receipt: MessageReceipt {
                tick,
                target: MessageTarget::Broadcast,
                kind: "note".into(),
                cost,
                status: status.into(),
                delivered_to,
                delivered_at_tick: None,
            },
            injected,
        }
    }

    fn sample_end() -> SpectatorEnd {
        SpectatorEnd {
            tick: 3500,
            outcome: "win".into(),
            score: serde_json::json!({"outcome": "win", "survival_ticks": 3500}),
        }
    }

    fn check_frame(f: &SpectatorFrame) {
        assert_eq!(f.tick, 12);
        assert_eq!(f.agents.len(), 2);
        let a0 = &f.agents[0];
        assert_eq!(a0.location.kind, "on_route");
        assert_eq!(a0.location.progress, Some(0.5));
        assert_eq!(a0.location.zone_id, None);
        assert_eq!(a0.inventory[0].quantity, 3);
        assert!(a0.last_message.is_some());
        let a1 = &f.agents[1];
        assert_eq!(a1.location.zone_id, Some(1));
        assert_eq!(a1.action_ticks_total, Some(3));
        assert_eq!(f.nodes[0].being_gathered_by, Some(1));
        assert_eq!(f.base.biofilter.buffer, 12.25);
        assert_eq!(f.events.len(), 1);
        assert_eq!(a0.bandwidth_remaining, Some(6));
        assert_eq!(a1.bandwidth_remaining, None);
        let m: Vec<(u32, bool, &str, u32, &[u32])> = f
            .messages
            .iter()
            .map(|m| {
                (
                    m.seq,
                    m.injected,
                    m.receipt.status.as_str(),
                    m.receipt.cost,
                    m.receipt.delivered_to.as_slice(),
                )
            })
            .collect();
        assert_eq!(
            m,
            vec![
                (0, false, "delivered", 2, &[1][..]),
                (1, false, "no_bandwidth", 0, &[][..]),
                (0, true, "delivered", 2, &[1][..]),
            ]
        );
        assert_eq!(f.messages[0].payload["Note"]["text"], "claim z3");
        assert_eq!(f.messages[0].target, MessageTarget::Broadcast);
    }

    fn roundtrip_all(encode: impl Fn(&SpectatorMessage) -> Vec<u8>) {
        let msgs = [
            SpectatorMessage::Header(sample_header()),
            SpectatorMessage::Frame(sample_frame(12)),
            SpectatorMessage::End(sample_end()),
        ];
        for msg in &msgs {
            let bytes = encode(msg);
            let back = SpectatorMessage::decode(&bytes).unwrap();
            match (msg, &back) {
                (SpectatorMessage::Header(a), SpectatorMessage::Header(b)) => {
                    assert_eq!(a.config_name, b.config_name);
                    assert_eq!(b.run_id, "run-1");
                    assert_eq!(b.nodes.len(), 1);
                    assert_eq!(b.episode.max_ticks, Some(3500));
                    assert_eq!(b.episode.outpost.thermal.buffer_max, 30.0);
                }
                (SpectatorMessage::Frame(_), SpectatorMessage::Frame(b)) => check_frame(b),
                (SpectatorMessage::End(a), SpectatorMessage::End(b)) => {
                    assert_eq!(a.outcome, b.outcome);
                    assert_eq!(b.score["survival_ticks"], 3500);
                }
                _ => panic!("variant changed in round trip"),
            }
        }
    }

    #[test]
    fn roundtrip_json() {
        roundtrip_all(|m| m.to_json());
    }

    #[test]
    fn roundtrip_msgpack() {
        roundtrip_all(|m| m.to_msgpack());
    }

    #[test]
    fn stream_is_self_describing() {
        let v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Frame(sample_frame(12)).to_json()).unwrap();
        assert_eq!(v["kind"], "frame");
        // State-socket consumers treat a top-level `outcome` as the terminal
        // score; a frame must never carry one.
        assert!(v.get("outcome").is_none());
        let v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Header(sample_header()).to_json()).unwrap();
        assert_eq!(v["kind"], "header");
    }

    #[test]
    fn frame_ignores_unknown_fields() {
        // A newer writer may append fields; an older reader must skip them.
        let mut v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Frame(sample_frame(12)).to_json()).unwrap();
        v["some_future_field"] = serde_json::json!(1);
        let back: SpectatorMessage = serde_json::from_value(v).unwrap();
        assert!(matches!(back, SpectatorMessage::Frame(_)));
    }

    #[test]
    fn frame_without_message_fields_decodes() {
        // A frame from a sim older than `messages` and
        // `bandwidth_remaining`, in both encodings.
        let mut v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Frame(sample_frame(12)).to_json()).unwrap();
        v.as_object_mut().unwrap().remove("messages");
        for agent in v["agents"].as_array_mut().unwrap() {
            agent.as_object_mut().unwrap().remove("bandwidth_remaining");
        }
        let old: SpectatorMessage = serde_json::from_value(v).unwrap();
        for bytes in [old.to_json(), old.to_msgpack()] {
            let SpectatorMessage::Frame(f) = SpectatorMessage::decode(&bytes).unwrap() else {
                panic!("not a frame");
            };
            assert!(f.messages.is_empty());
            assert!(f.agents.iter().all(|a| a.bandwidth_remaining.is_none()));
            assert_eq!(f.agents[0].inventory[0].quantity, 3);
        }
    }

    #[test]
    fn empty_message_fields_are_left_out() {
        // A frame with no message and no budget writes neither key, so it
        // carries the bytes an older sim wrote; a sent message writes no
        // `injected` key.
        let mut frame = sample_frame(12);
        frame.messages.clear();
        for agent in &mut frame.agents {
            agent.bandwidth_remaining = None;
        }
        let v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Frame(frame).to_json()).unwrap();
        assert!(v.get("messages").is_none());
        assert!(v["agents"][0].get("bandwidth_remaining").is_none());
        let v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Frame(sample_frame(12)).to_json()).unwrap();
        assert!(v["messages"][0].get("injected").is_none());
        assert_eq!(v["messages"][2]["injected"], true);
        assert_eq!(v["agents"][0]["bandwidth_remaining"], 6);
    }

    #[test]
    fn header_without_run_id_decodes() {
        // A sim older than the run_id field.
        let mut v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Header(sample_header()).to_json()).unwrap();
        v.as_object_mut().unwrap().remove("run_id");
        let back: SpectatorMessage = serde_json::from_value(v).unwrap();
        let SpectatorMessage::Header(h) = back else {
            panic!("not a header");
        };
        assert_eq!(h.run_id, "");
    }

    /// 0.8.0 (P3): a frame with fauna from an older sim (no departure,
    /// repel or strike fields) decodes, a header without a schedule decodes
    /// and writes none, and a header with one round-trips.
    #[test]
    fn fauna_fields_before_and_after_0_8_0() {
        let mut v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Frame(sample_frame(12)).to_json()).unwrap();
        v["fauna"] = serde_json::json!([{
            "fauna_id": 7, "position": {"x": 1.0, "y": 2.0}, "current_zone": 3,
            "fauna_type": "leviathan", "behavior_state": "patrolling", "apparent_target": null
        }]);
        let old: SpectatorMessage = serde_json::from_value(v).unwrap();
        for bytes in [old.to_json(), old.to_msgpack()] {
            let SpectatorMessage::Frame(f) = SpectatorMessage::decode(&bytes).unwrap() else {
                panic!("not a frame");
            };
            assert_eq!(f.fauna[0].departs_in_ticks, None);
            assert_eq!(f.fauna[0].strike_ready, None);
        }
        let v: serde_json::Value = serde_json::from_slice(&old.to_json()).unwrap();
        assert!(v["fauna"][0].get("departs_in_ticks").is_none());

        let v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Header(sample_header()).to_json()).unwrap();
        assert!(v.get("fauna_schedule").is_none());
        let mut header = sample_header();
        header.fauna_schedule = vec![ScheduledFaunaSpawn {
            kind: crate::types::FaunaKind::Leviathan,
            zone: 3,
            at_tick: 4000,
            departure_ticks: Some(1800),
            species_id: None,
        }];
        let SpectatorMessage::Header(h) =
            SpectatorMessage::decode(&SpectatorMessage::Header(header.clone()).to_msgpack())
                .unwrap()
        else {
            panic!("not a header");
        };
        assert_eq!(h.fauna_schedule, header.fauna_schedule);
        let v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Header(header).to_json()).unwrap();
        assert_eq!(v["fauna_schedule"][0]["kind"], "leviathan");
    }

    #[test]
    fn header_without_restore_seq_decodes() {
        // A sim older than the restore_seq field.
        let mut v: serde_json::Value =
            serde_json::from_slice(&SpectatorMessage::Header(sample_header()).to_json()).unwrap();
        v.as_object_mut().unwrap().remove("restore_seq");
        let back: SpectatorMessage = serde_json::from_value(v).unwrap();
        let SpectatorMessage::Header(h) = back else {
            panic!("not a header");
        };
        assert_eq!(h.restore_seq, 0);
        let mut restored = sample_header();
        restored.restore_seq = 2;
        let SpectatorMessage::Header(h) =
            SpectatorMessage::decode(&SpectatorMessage::Header(restored).to_msgpack()).unwrap()
        else {
            panic!("not a header");
        };
        assert_eq!(h.restore_seq, 2);
    }

    #[test]
    fn recording_roundtrip_and_truncation() {
        let mut buf = Vec::new();
        write_record(
            &mut buf,
            &SpectatorMessage::Header(sample_header()).to_msgpack(),
        );
        for t in [2, 4, 6] {
            write_record(
                &mut buf,
                &SpectatorMessage::Frame(sample_frame(t)).to_msgpack(),
            );
        }
        let msgs = read_recording(&buf).unwrap();
        assert_eq!(msgs.len(), 4);
        assert_eq!(msgs[3].tick(), Some(6));
        // A record cut off mid-write is dropped.
        let cut = &buf[..buf.len() - 5];
        assert_eq!(read_recording(cut).unwrap().len(), 3);
    }

    #[test]
    fn decode_rejects_empty() {
        assert!(SpectatorMessage::decode(b"").is_err());
        assert!(SpectatorMessage::decode(b"  ").is_err());
    }
}
