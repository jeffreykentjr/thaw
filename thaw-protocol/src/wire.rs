use serde::ser::SerializeStruct;
use serde::{Deserialize, Serialize, Serializer};

use crate::types::{ItemType, MessageTarget, Position2D, ScenarioCriterion, StructureType};

// -- Control socket request/response types --

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum ControlRequest {
    #[serde(rename = "register")]
    Register {
        agent_id: u32,
        /// Capabilities this scientist's client can submit. Older clients may
        /// omit the list; interaction episodes require `interact` explicitly.
        #[serde(default, skip_serializing_if = "Option::is_none")]
        supported_actions: Option<Vec<String>>,
    },
    #[serde(rename = "ready")]
    Ready { agent_id: u32 },
    /// Run `count` more ticks (manual-step mode only).
    ///
    /// Actions travel on the PUSH/PULL action socket and this request on
    /// the REQ/REP control socket, so an action sent just before the request
    /// can still be in flight when the first requested tick drains the
    /// action socket, and land a tick late. A client that sets
    /// `actions_sent` to the number of action messages it has sent since it
    /// connected makes the sim wait, before it answers, until it has
    /// received at least that many action messages in total (from any
    /// sender). The reply is then an AdvanceTicksResponse. The wait is
    /// bounded; on timeout the sim answers with an error and runs no tick.
    /// Without the field the sim answers a StatusResponse and does not wait.
    ///
    /// `observe` says which of the requested ticks publish the scientists'
    /// observations; without it every tick does. See ObserveTicks.
    #[serde(rename = "advance_ticks")]
    AdvanceTicks {
        count: u32,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        actions_sent: Option<u64>,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        observe: Option<ObserveTicks>,
    },
    #[serde(rename = "info")]
    Info,
    #[serde(rename = "spectate")]
    Spectate,
    #[serde(rename = "rules")]
    Rules,
    /// Fetch the terminal EpisodeScore over the reliable REQ/REP control
    /// socket. The state PUB socket is lossy, so a dropped terminal score can
    /// make the harness mislabel a completed run; this lets the harness pull
    /// the exact same score payload on demand instead. Returns the serialized
    /// EpisodeScore once the episode has ended, or a pending status before.
    #[serde(rename = "final_score")]
    FinalScore,
    /// Serialize the whole world at the current tick, random streams
    /// included. Manual-step mode only, and only when no requested tick is
    /// still pending. Answered with a SnapshotResponse. The snapshot is opaque
    /// to this crate: only the sim binary that wrote it can read it.
    #[serde(rename = "snapshot")]
    Snapshot,
    /// Replace the world with a snapshot from `Snapshot`. The sim must run
    /// the same episode config. Manual-step mode only. Answered with a
    /// RestoreResponse; the next AdvanceTicks continues from the snapshot's
    /// tick.
    #[serde(rename = "restore")]
    Restore {
        #[serde(with = "snapshot_bytes")]
        snapshot: Vec<u8>,
    },
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RegistrationResponse {
    pub status: String,
    pub episode: EpisodeInfo,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EpisodeInfo {
    /// Sim clock rate in ticks per real-time second. Float so configs can
    /// run sub-Hz (e.g. 0.5 or 0.25) without protocol changes -- useful for
    /// experiments that want to give a slow LLM many decisions per episode.
    /// Integer rates (60, 2, 1) still work; existing TOML configs that
    /// declared tick_rate as an integer literal coerce cleanly.
    pub tick_rate: f32,
    pub realtime_lock: bool,
    pub max_ticks: Option<u64>,

    pub mode: String,
    pub extraction: Option<ExtractionInfo>,
    pub scenario_criteria: Option<Vec<ScenarioCriterion>>,

    pub zones: Vec<ZoneInfo>,
    pub routes: Vec<RouteInfo>,
    pub thaw_centers: Vec<ThawCenterInfo>,

    pub outpost: OutpostInfo,

    pub agent_count: u32,
    pub spawn_zone: u32,
    pub initial_energy: f32,
    pub max_energy: f32,
    pub energy_regen_rate: f32,
    pub perception_range: f32,
    pub inventory_slots: u32,
    pub bandwidth_budget: BandwidthInfo,

    pub resource_types: Vec<String>,
    pub params: ParamsInfo,
    /// The distance at which estimate noise reaches its maximum, when the
    /// config sets it apart from `perception_range`. Appended and skipped
    /// when absent, so existing configs encode as before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub perception_noise_range: Option<f32>,
    /// Versioned opt-in research graph. Appended and absent on legacy runs.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub tech_tree: Option<serde_json::Value>,
    /// Whether any scientist can be fogged by range on an opt-in per-seat
    /// config. No scientist's individual range is disclosed here.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub fogged_seat_present: Option<bool>,
    /// Required client capabilities. Absent for episodes with no authored
    /// controls, preserving the legacy info shape.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub required_actions: Option<Vec<String>>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExtractionInfo {
    pub extraction_tick: u64,
    pub required_heat_cells: u32,
    pub required_fuel_rods: u32,
    pub required_filter_compound: u32,
    /// Registry goods the depot must also hold, by item ID. Appended and
    /// skipped when empty, so earlier configs encode as before.
    #[serde(default, skip_serializing_if = "std::collections::BTreeMap::is_empty")]
    pub required_goods: std::collections::BTreeMap<String, u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ZoneInfo {
    pub zone_id: u32,
    pub position: Position2D,
    pub initial_terrain: String,
    pub initial_thaw_level: f32,
    /// Display name from the zone config, when it has one. Appended after
    /// the original fields and skipped when absent, so the encoding of a
    /// config without names (named or positional MessagePack, JSON) is
    /// unchanged and older readers still decode it.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RouteInfo {
    pub route_id: u32,
    pub zone_a: u32,
    pub zone_b: u32,
    pub initial_traversable: bool,
    pub base_traversal_cost: f32,
    /// Straight-line travel distance on this route. Equals
    /// `distance(zone_a.position, zone_b.position)` since zones are points.
    /// Computed at spawn.
    pub length: f32,
    pub initial_terrain: String,
    /// Whether this route starts behind an episode-authored gate.
    #[serde(default, skip_serializing_if = "is_false")]
    pub interaction_gate: bool,
}

fn is_false(value: &bool) -> bool {
    !*value
}

/// Dynamic route status in the wire observation.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct VisibleRoute {
    pub route_id: u32,
    pub zone_a: u32,
    pub zone_b: u32,
    pub traversable: bool,
    pub terrain: String,
    pub thaw_level: f32,
    /// Active route-storm movement multiplier, below 1 when the route is slow.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub movement_speed_multiplier: Option<f32>,
    /// Exclusive end tick of the active slowdown.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub slowdown_ends_at_tick: Option<u64>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ThawCenterInfo {
    pub position: Position2D,
    pub intensity: f32,
}

#[derive(Debug, Clone, Deserialize)]
pub struct OutpostInfo {
    pub zone_id: u32,
    pub position: Position2D,
    pub initial_integrity: f32,
    pub thermal: SubsystemInfo,
    pub power: SubsystemInfo,
    pub biofilter: SubsystemInfo,
    pub processing_slots: u32,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub raw_cache_slots: Option<u32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub maintenance_enabled: Option<bool>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub raw_cache_unit_capacity: Option<u32>,
}

#[derive(Serialize)]
struct OutpostInfoWithoutUnitCap<'a> {
    zone_id: u32,
    position: Position2D,
    initial_integrity: f32,
    thermal: &'a SubsystemInfo,
    power: &'a SubsystemInfo,
    biofilter: &'a SubsystemInfo,
    processing_slots: u32,
    #[serde(skip_serializing_if = "Option::is_none")]
    raw_cache_slots: Option<u32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    maintenance_enabled: Option<bool>,
}

impl Serialize for OutpostInfo {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        if let Some(limit) = self.raw_cache_unit_capacity {
            // Positional MessagePack needs both optional predecessors before the limit.
            let mut state = serializer.serialize_struct("OutpostInfo", 10)?;
            state.serialize_field("zone_id", &self.zone_id)?;
            state.serialize_field("position", &self.position)?;
            state.serialize_field("initial_integrity", &self.initial_integrity)?;
            state.serialize_field("thermal", &self.thermal)?;
            state.serialize_field("power", &self.power)?;
            state.serialize_field("biofilter", &self.biofilter)?;
            state.serialize_field("processing_slots", &self.processing_slots)?;
            state.serialize_field("raw_cache_slots", &self.raw_cache_slots)?;
            state.serialize_field("maintenance_enabled", &self.maintenance_enabled)?;
            state.serialize_field("raw_cache_unit_capacity", &limit)?;
            state.end()
        } else {
            OutpostInfoWithoutUnitCap {
                zone_id: self.zone_id,
                position: self.position,
                initial_integrity: self.initial_integrity,
                thermal: &self.thermal,
                power: &self.power,
                biofilter: &self.biofilter,
                processing_slots: self.processing_slots,
                raw_cache_slots: self.raw_cache_slots,
                maintenance_enabled: self.maintenance_enabled,
            }
            .serialize(serializer)
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SubsystemInfo {
    pub initial_buffer: f32,
    pub buffer_max: f32,
    pub drain_rate: f32,
}

#[derive(Debug, Clone, Deserialize)]
pub struct BandwidthInfo {
    pub max: u32,
    pub refill_per_tick: u32,
    /// The budget gains `refill_per_tick` on ticks divisible by this.
    /// Skipped when 1, the only value before it existed.
    #[serde(
        default = "default_refill_every_ticks",
        skip_serializing_if = "is_every_tick"
    )]
    pub refill_every_ticks: u32,
    /// Extra simulator ticks before an accepted message reaches an inbox.
    #[serde(default, skip_serializing_if = "is_zero_u32")]
    pub delivery_delay_ticks: u32,
    /// Chance of loss for an otherwise deliverable message.
    #[serde(default, skip_serializing_if = "is_zero_f32")]
    pub drop_chance: f32,
    /// Optional maximum effective message distance in world units.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub range_limit: Option<f32>,
    /// Chance a delivered payload becomes the recipient-only Garbled variant.
    #[serde(default, skip_serializing_if = "is_zero_f32")]
    pub payload_corruption_chance: f32,
    /// What a Ping costs when the config sets it (protocol 0.11.0,
    /// docs/play/pings.md). A config that sets it, or lists "Ping" in
    /// `channels`, opts its tools into offering pings.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ping_cost: Option<u32>,
    /// The payload kinds scientists may send, when the config limits them
    /// (receipt kinds: "Ping", "Note", ...). Absent: every kind.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub channels: Option<Vec<String>>,
}

#[derive(Serialize)]
struct BandwidthInfoWithoutOptionalChannel {
    max: u32,
    refill_per_tick: u32,
    #[serde(skip_serializing_if = "is_every_tick")]
    refill_every_ticks: u32,
    #[serde(skip_serializing_if = "is_zero_u32")]
    delivery_delay_ticks: u32,
    #[serde(skip_serializing_if = "is_zero_f32")]
    drop_chance: f32,
}

impl Serialize for BandwidthInfo {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        if self.ping_cost.is_some() || self.channels.is_some() {
            // Positional MessagePack: every earlier field, then both ping
            // fields.
            let mut state = serializer.serialize_struct("BandwidthInfo", 9)?;
            state.serialize_field("max", &self.max)?;
            state.serialize_field("refill_per_tick", &self.refill_per_tick)?;
            state.serialize_field("refill_every_ticks", &self.refill_every_ticks)?;
            state.serialize_field("delivery_delay_ticks", &self.delivery_delay_ticks)?;
            state.serialize_field("drop_chance", &self.drop_chance)?;
            state.serialize_field("range_limit", &self.range_limit)?;
            state.serialize_field("payload_corruption_chance", &self.payload_corruption_chance)?;
            state.serialize_field("ping_cost", &self.ping_cost)?;
            state.serialize_field("channels", &self.channels)?;
            state.end()
        } else if self.payload_corruption_chance > 0.0 {
            // MessagePack is positional: include every earlier optional field.
            let mut state = serializer.serialize_struct("BandwidthInfo", 7)?;
            state.serialize_field("max", &self.max)?;
            state.serialize_field("refill_per_tick", &self.refill_per_tick)?;
            state.serialize_field("refill_every_ticks", &self.refill_every_ticks)?;
            state.serialize_field("delivery_delay_ticks", &self.delivery_delay_ticks)?;
            state.serialize_field("drop_chance", &self.drop_chance)?;
            state.serialize_field("range_limit", &self.range_limit)?;
            state.serialize_field("payload_corruption_chance", &self.payload_corruption_chance)?;
            state.end()
        } else if let Some(limit) = self.range_limit {
            // Positional MessagePack needs every earlier field before the cap.
            let mut state = serializer.serialize_struct("BandwidthInfo", 6)?;
            state.serialize_field("max", &self.max)?;
            state.serialize_field("refill_per_tick", &self.refill_per_tick)?;
            state.serialize_field("refill_every_ticks", &self.refill_every_ticks)?;
            state.serialize_field("delivery_delay_ticks", &self.delivery_delay_ticks)?;
            state.serialize_field("drop_chance", &self.drop_chance)?;
            state.serialize_field("range_limit", &limit)?;
            state.end()
        } else {
            BandwidthInfoWithoutOptionalChannel {
                max: self.max,
                refill_per_tick: self.refill_per_tick,
                refill_every_ticks: self.refill_every_ticks,
                delivery_delay_ticks: self.delivery_delay_ticks,
                drop_chance: self.drop_chance,
            }
            .serialize(serializer)
        }
    }
}

fn is_zero_f32(value: &f32) -> bool {
    *value == 0.0
}

fn is_zero_u32(value: &u32) -> bool {
    *value == 0
}

fn default_refill_every_ticks() -> u32 {
    1
}

fn is_every_tick(value: &u32) -> bool {
    *value == 1
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ParamsInfo {
    pub gather_range: f32,
    pub interact_range: f32,
    pub build_range: f32,
    pub gather_duration: u32,
    pub process_duration: u32,
    pub build_duration_field_station: u32,
    pub build_duration_comm_relay: u32,
    pub repair_duration: u32,
    pub repel_duration: u32,
    pub base_move_cost: f32,
    pub base_gather_cost: f32,
    pub base_process_cost: f32,
    pub base_build_cost: f32,
    pub base_repair_cost: f32,
    pub base_repel_cost: f32,
    pub comm_base_range: f32,
    pub movement_speed: f32,
    pub stalker_speed_multiplier: f32,
    pub stalker_pursuit_grace_ticks: u64,
    pub exposure_threshold: f32,
    pub exposure_decay_rate: f32,
    pub repel_threshold: u32,
    pub repel_window: u64,
    /// Multiplier on the 11 hardcoded per-tick rate constants in the sim
    /// (subsystem health degrade, integrity drain, contamination, cold
    /// damage, leviathan damage, plague xenoflora regen, harvest noise
    /// decay, exposure). Mirrors GameParams.tick_compression. Default 1.0.
    /// Surfaced on the wire so observation rendering can scale numerics
    /// in the GAME_SUMMARY prompt to match the running config.
    #[serde(default = "default_tick_compression")]
    pub tick_compression: f32,
    /// Optional number of ticks between one-unit losses from carried raw stacks.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub carried_raw_decay_ticks: Option<u64>,
    /// Optional pollution added by each completed ore gather in its zone.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution_per_gather: Option<f32>,
    /// Fraction of continuous xenoflora recovery suppressed at pollution 1.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub xenoflora_pollution_regen_penalty: Option<f32>,
    /// Fraction of current xenoflora stock lost each tick at pollution 1.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub xenoflora_pollution_loss_per_tick: Option<f32>,
    /// Pollution removed from each affected zone per tick.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution_decay_per_tick: Option<f32>,
    /// Fraction of local pollution spread to route-connected neighbors per tick.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution_spread_per_tick: Option<f32>,
    /// Radio range fraction lost at full pollution, when enabled.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub pollution_signal_loss: Option<f32>,
    /// Pollution added in a scientist's zone for each unit successfully processed.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub processing_pollution_per_unit: Option<f32>,
}

fn default_tick_compression() -> f32 {
    1.0
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpectateResponse {
    pub obs_endpoint: String,
    pub state_endpoint: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StatusResponse {
    pub status: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ErrorResponse {
    pub status: String,
    pub error: String,
}

/// Which ticks of an AdvanceTicks request publish the scientists'
/// observations on the observation socket. Only publishing is skipped: the
/// sim builds every tick's observations, so the world, the random streams,
/// the spectator stream and the logs are the same either way.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum ObserveTicks {
    /// Every requested tick (the default).
    #[serde(rename = "every")]
    Every,
    /// Only the last requested tick, and every tick from the one the episode
    /// ends on. A controller that reads only the last tick's view uses it to
    /// save the cost of publishing the others.
    #[serde(rename = "last")]
    Last,
}

/// Reply to `ControlRequest::AdvanceTicks` when the request carried
/// `actions_sent`.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AdvanceTicksResponse {
    pub status: String,
    /// Action messages the sim has received since it started, from every
    /// sender. At least the request's `actions_sent`.
    pub actions_received: u64,
}

/// Reply to `ControlRequest::Snapshot`.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SnapshotResponse {
    pub status: String,
    /// The last completed tick. The snapshot holds the world after it.
    pub tick: u64,
    /// The sim's snapshot format version. A sim refuses other versions.
    pub format_version: u32,
    /// The world, as the sim serialized it. Binary in msgpack, base64 in
    /// JSON.
    #[serde(with = "snapshot_bytes")]
    pub snapshot: Vec<u8>,
}

/// Reply to `ControlRequest::Restore`.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RestoreResponse {
    pub status: String,
    /// The restored tick. The next tick the sim runs is `tick + 1`.
    pub tick: u64,
}

/// Snapshot bytes on the wire: a msgpack bin in msgpack, a standard base64
/// string (with padding) in JSON. Deserializing also accepts an array of
/// integers.
pub mod snapshot_bytes {
    use serde::de::{self, SeqAccess, Visitor};
    use serde::{Deserializer, Serializer};
    use std::fmt;

    const ALPHABET: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

    pub fn encode_base64(bytes: &[u8]) -> String {
        let mut out = String::with_capacity(bytes.len().div_ceil(3) * 4);
        for chunk in bytes.chunks(3) {
            let b = [
                chunk[0],
                chunk.get(1).copied().unwrap_or(0),
                chunk.get(2).copied().unwrap_or(0),
            ];
            let n = (u32::from(b[0]) << 16) | (u32::from(b[1]) << 8) | u32::from(b[2]);
            for i in 0..4 {
                if i <= chunk.len() {
                    out.push(ALPHABET[((n >> (18 - 6 * i)) & 63) as usize] as char);
                } else {
                    out.push('=');
                }
            }
        }
        out
    }

    pub fn decode_base64(text: &str) -> Result<Vec<u8>, String> {
        let text = text.trim_end_matches('=');
        let mut out = Vec::with_capacity(text.len() * 3 / 4);
        let mut acc: u32 = 0;
        let mut bits = 0;
        for c in text.bytes() {
            let v = ALPHABET
                .iter()
                .position(|&a| a == c)
                .ok_or_else(|| format!("invalid base64 character {:?}", c as char))?;
            acc = (acc << 6) | v as u32;
            bits += 6;
            if bits >= 8 {
                bits -= 8;
                out.push((acc >> bits) as u8);
                acc &= (1 << bits) - 1;
            }
        }
        Ok(out)
    }

    pub fn serialize<S: Serializer>(bytes: &[u8], serializer: S) -> Result<S::Ok, S::Error> {
        if serializer.is_human_readable() {
            serializer.serialize_str(&encode_base64(bytes))
        } else {
            serializer.serialize_bytes(bytes)
        }
    }

    struct BytesVisitor;

    impl<'de> Visitor<'de> for BytesVisitor {
        type Value = Vec<u8>;

        fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
            f.write_str("bytes, a base64 string or an array of integers")
        }

        fn visit_bytes<E: de::Error>(self, v: &[u8]) -> Result<Vec<u8>, E> {
            Ok(v.to_vec())
        }

        fn visit_byte_buf<E: de::Error>(self, v: Vec<u8>) -> Result<Vec<u8>, E> {
            Ok(v)
        }

        fn visit_str<E: de::Error>(self, v: &str) -> Result<Vec<u8>, E> {
            decode_base64(v).map_err(E::custom)
        }

        fn visit_seq<A: SeqAccess<'de>>(self, mut seq: A) -> Result<Vec<u8>, A::Error> {
            let mut out = Vec::with_capacity(seq.size_hint().unwrap_or(0));
            while let Some(b) = seq.next_element::<u8>()? {
                out.push(b);
            }
            Ok(out)
        }
    }

    pub fn deserialize<'de, D: Deserializer<'de>>(deserializer: D) -> Result<Vec<u8>, D::Error> {
        if deserializer.is_human_readable() {
            deserializer.deserialize_any(BytesVisitor)
        } else {
            deserializer.deserialize_byte_buf(BytesVisitor)
        }
    }
}

#[cfg(test)]
mod snapshot_request_tests {
    use super::snapshot_bytes::{decode_base64, encode_base64};
    use super::*;

    #[test]
    fn base64_matches_rfc_4648_vectors() {
        let vectors = [
            ("", ""),
            ("f", "Zg=="),
            ("fo", "Zm8="),
            ("foo", "Zm9v"),
            ("foob", "Zm9vYg=="),
            ("fooba", "Zm9vYmE="),
            ("foobar", "Zm9vYmFy"),
        ];
        for (plain, encoded) in vectors {
            assert_eq!(encode_base64(plain.as_bytes()), encoded);
            assert_eq!(decode_base64(encoded).unwrap(), plain.as_bytes());
        }
        let all: Vec<u8> = (0..=255).collect();
        assert_eq!(decode_base64(&encode_base64(&all)).unwrap(), all);
        assert!(decode_base64("Zm9v!").is_err());
    }

    fn payload() -> Vec<u8> {
        (0..=255u8).chain([0, 1, 2]).collect()
    }

    #[test]
    fn restore_round_trips_in_msgpack_and_json() {
        let request = ControlRequest::Restore {
            snapshot: payload(),
        };
        let json = serde_json::to_value(&request).unwrap();
        assert_eq!(json["type"], "restore");
        assert!(json["snapshot"].is_string());
        for decoded in [
            serde_json::from_value::<ControlRequest>(json).unwrap(),
            rmp_serde::from_slice::<ControlRequest>(&rmp_serde::to_vec_named(&request).unwrap())
                .unwrap(),
        ] {
            match decoded {
                ControlRequest::Restore { snapshot } => assert_eq!(snapshot, payload()),
                other => panic!("decoded {other:?}"),
            }
        }
        let snapshot: ControlRequest = serde_json::from_str(r#"{"type": "snapshot"}"#).unwrap();
        assert!(matches!(snapshot, ControlRequest::Snapshot));
    }

    #[test]
    fn advance_ticks_actions_sent_is_optional() {
        // An old client's request, without the field.
        let old: ControlRequest =
            serde_json::from_str(r#"{"type": "advance_ticks", "count": 3}"#).unwrap();
        assert!(matches!(
            old,
            ControlRequest::AdvanceTicks {
                count: 3,
                actions_sent: None,
                observe: None
            }
        ));
        // Without the field the request serializes as it always did.
        let bare = ControlRequest::AdvanceTicks {
            count: 3,
            actions_sent: None,
            observe: None,
        };
        assert_eq!(
            serde_json::to_value(&bare).unwrap(),
            serde_json::json!({"type": "advance_ticks", "count": 3})
        );
        let counted = ControlRequest::AdvanceTicks {
            count: 1,
            actions_sent: Some(42),
            observe: None,
        };
        let json = serde_json::to_value(&counted).unwrap();
        assert_eq!(json["actions_sent"], 42);
        for decoded in [
            serde_json::from_value::<ControlRequest>(json).unwrap(),
            rmp_serde::from_slice::<ControlRequest>(&rmp_serde::to_vec_named(&counted).unwrap())
                .unwrap(),
        ] {
            assert!(matches!(
                decoded,
                ControlRequest::AdvanceTicks {
                    count: 1,
                    actions_sent: Some(42),
                    observe: None
                }
            ));
        }
    }

    #[test]
    fn advance_ticks_observe_is_optional() {
        let last: ControlRequest = serde_json::from_str(
            r#"{"type": "advance_ticks", "count": 16, "actions_sent": 2, "observe": "last"}"#,
        )
        .unwrap();
        assert!(matches!(
            last,
            ControlRequest::AdvanceTicks {
                count: 16,
                actions_sent: Some(2),
                observe: Some(ObserveTicks::Last)
            }
        ));
        let every = ControlRequest::AdvanceTicks {
            count: 4,
            actions_sent: None,
            observe: Some(ObserveTicks::Every),
        };
        assert_eq!(
            serde_json::to_value(&every).unwrap(),
            serde_json::json!({"type": "advance_ticks", "count": 4, "observe": "every"})
        );
        let decoded: ControlRequest =
            rmp_serde::from_slice(&rmp_serde::to_vec_named(&every).unwrap()).unwrap();
        assert!(matches!(
            decoded,
            ControlRequest::AdvanceTicks {
                observe: Some(ObserveTicks::Every),
                ..
            }
        ));
        assert!(
            serde_json::from_str::<ControlRequest>(
                r#"{"type": "advance_ticks", "count": 1, "observe": "some"}"#
            )
            .is_err()
        );
    }

    #[test]
    fn restore_accepts_an_integer_array() {
        let decoded: ControlRequest =
            serde_json::from_str(r#"{"type": "restore", "snapshot": [1, 2, 255]}"#).unwrap();
        match decoded {
            ControlRequest::Restore { snapshot } => assert_eq!(snapshot, vec![1, 2, 255]),
            other => panic!("decoded {other:?}"),
        }
    }

    #[test]
    fn snapshot_response_is_bin_in_msgpack() {
        let response = SnapshotResponse {
            status: "ok".to_string(),
            tick: 7,
            format_version: 1,
            snapshot: payload(),
        };
        let bytes = rmp_serde::to_vec_named(&response).unwrap();
        // A msgpack bin 16 header (0xc5) and the 259-byte length precede
        // the payload.
        let needle = [0xc5, 0x01, 0x03];
        assert!(bytes.windows(3).any(|w| w == needle));
        let back: SnapshotResponse = rmp_serde::from_slice(&bytes).unwrap();
        assert_eq!(back.snapshot, payload());
        let json = serde_json::to_string(&response).unwrap();
        let back: SnapshotResponse = serde_json::from_str(&json).unwrap();
        assert_eq!(back.snapshot, payload());
        assert_eq!(back.tick, 7);
    }
}

// -- Observation --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Observation {
    pub tick: u64,
    pub sim_time: f64,
    pub self_state: Option<SelfState>,
    pub last_action_outcome: Option<ActionOutcomeWire>,
    pub available_actions: AvailableActions,
    pub visible_agents: Vec<VisibleAgent>,
    pub visible_zones: Vec<VisibleZone>,
    #[serde(default)]
    pub visible_routes: Vec<VisibleRoute>,
    pub visible_resources: Vec<VisibleResource>,
    #[serde(default)]
    pub visible_fauna: Vec<VisibleFauna>,
    #[serde(default)]
    pub visible_structures: Vec<VisibleStructure>,
    pub base_status: BaseStatus,
    pub messages: Vec<MessageWire>,
    pub events: Vec<serde_json::Value>,
    /// One receipt per message this agent sent this tick, in the order the
    /// sim read them. Skipped when empty, so an observation of a run that
    /// sends no message encodes as before.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub message_receipts: Vec<MessageReceipt>,
    // Appended in 0.10.0 (P4). Present only on configs with a corruption
    // schedule, so every other observation encodes as before. Scheduled
    // observations use named MessagePack maps because a positional array
    // cannot skip `message_receipts` before these fields.
    /// The last deposits at the station, oldest first. Public: not fogged.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub station_log: Option<Vec<StationLogEntry>>,
    /// Every scientist's quarantine, by agent id. Public: not fogged. Also
    /// present where quarantine treats exposure corruption.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub quarantined_until: Option<Vec<QuarantinedUntil>>,
    /// The opt-in shared board, already scoped to this team by the sim.
    /// Empty legacy observations keep their wire bytes.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub team_markers: Vec<TeamMarkerWire>,
    /// Public outpost stock, present only when the raw cache is enabled.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub raw_cache: Option<RawCacheWire>,
    /// Routes deliberately shared by scientists, with the state seen at publication.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub shared_routes: Vec<SharedRouteWire>,
    /// Team-public committed research nodes, present only with an opt-in tree.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub research_unlocked: Option<Vec<String>>,
    /// Effects from research nodes that the episode kept secret until commitment.
    /// The list remains present for every team seat after the node is unlocked.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub research_revealed_effects: Option<Vec<ResearchEffectReveal>>,
    /// This seat's configured movement speed before exhaustion. Only present
    /// when per-seat movement speed is enabled.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub own_movement_speed: Option<f32>,
    /// Current effective message range in meters after research when enabled.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub own_comm_range: Option<f32>,
    /// This scientist's configured sight range before the power modifier.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub own_perception_range: Option<f32>,
    /// This scientist's Gather duration in ticks, including its configured
    /// speed modifier. Present only on per-scientist Gather speed episodes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub own_gather_duration_ticks: Option<u32>,
    /// This scientist's Process duration at normal power, after its
    /// configured speed modifier. Present only on per-scientist episodes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub own_process_duration_ticks: Option<u32>,
    /// Team-wide progress for configured delivered-goods scenario goals.
    /// Absent on episodes without these goals.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scenario_item_progress: Option<Vec<ScenarioItemProgress>>,
    /// Team-wide progress for configured structure-building scenario goals.
    /// Absent on episodes without these goals.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scenario_structure_progress: Option<Vec<ScenarioStructureProgress>>,
    /// Team-wide progress for configured structure-condition scenario goals.
    /// Absent on episodes without these goals.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scenario_structure_health_progress: Option<Vec<ScenarioStructureHealthProgress>>,
    /// Pollution-goal progress for target zones visible to this seat.
    /// Hidden target zones are omitted, and episodes without these goals omit
    /// the field.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub scenario_pollution_progress: Option<Vec<ScenarioPollutionProgress>>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ScenarioItemProgress {
    pub item: ItemType,
    pub delivered: u32,
    pub required: u32,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ScenarioStructureProgress {
    pub structure: StructureType,
    pub zone_id: u32,
    pub built: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ScenarioStructureHealthProgress {
    pub structure: StructureType,
    pub zone_id: u32,
    pub present: bool,
    pub health_fraction: f32,
    pub required_fraction: f32,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ScenarioPollutionProgress {
    pub zone_id: u32,
    pub current_level: f32,
    pub max_level: f32,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ResearchEffectReveal {
    pub node_id: String,
    pub effects: Vec<serde_json::Value>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SharedRouteWire {
    pub owner: u32,
    pub route: VisibleRoute,
    pub updated_tick: u64,
    pub age_ticks: u64,
    pub ticks_remaining: u64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RawCacheWire {
    pub slots: Vec<InventorySlotWire>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct TeamMarkerWire {
    pub owner: u32,
    pub zone_id: u32,
    pub text: String,
    pub updated_tick: u64,
    pub age_ticks: u64,
    pub ticks_remaining: u64,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub claimed_by: Option<u32>,
}

/// One deposit into a station buffer (P4, protocol 0.10.0). The buffer
/// fields are absent under `station_log_detail = "deposits"`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct StationLogEntry {
    pub tick: u64,
    /// The depositor.
    pub agent_id: u32,
    /// The item as the inventory names it: "HeatCell", "FuelRod",
    /// "FilterCompound".
    pub item: String,
    pub quantity: u32,
    /// "thermal", "power" or "biofilter".
    pub subsystem: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub buffer_before: Option<f32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub buffer_after: Option<f32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub buffer_max: Option<f32>,
}

/// One scientist's quarantine: `until_tick` is the first tick it is free
/// again, or null when it is not quarantined.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct QuarantinedUntil {
    pub agent_id: u32,
    pub until_tick: Option<u64>,
}

/// A quarantine the scientist can file now: it stands in the station zone
/// and is not quarantined (P4, protocol 0.10.0).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct QuarantineInfo {
    /// Scientists that are not quarantined, the filer included.
    pub targets: Vec<u32>,
    /// Ticks the filing takes.
    pub file_ticks: u32,
    /// Ticks the quarantine lasts once it starts.
    pub duration_ticks: u64,
}

/// What became of one sent message. `status` is one of `queued`, `delivered`,
/// `out_of_range`, `corrupted`, `no_bandwidth`, `too_long`, `invalid_target`,
/// `invalid_payload` or (P4, a
/// quarantined sender) `quarantined`. `cost` is
/// the bandwidth charged: 0 for a message rejected before charging
/// (`no_bandwidth`, `too_long`, `invalid_target`, `invalid_payload`, `quarantined`).
/// `corrupted` means the listed recipients received `Garbled` instead of the
/// original kind. A targeted message to an
/// agent out of comm range is `out_of_range` and is charged. A broadcast
/// that reaches nobody is `delivered` with an empty `delivered_to`. With an
/// opt-in transport delay, the send tick reports `queued` and charges the
/// cost; the final receipt arrives on `delivered_at_tick` with cost 0.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct MessageReceipt {
    pub tick: u64,
    pub target: MessageTarget,
    pub kind: String,
    pub cost: u32,
    pub status: String,
    pub delivered_to: Vec<u32>,
    /// Present on the final receipt of an opt-in delayed delivery.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub delivered_at_tick: Option<u64>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleStructure {
    pub structure_id: u32,
    pub position: Position2D,
    pub structure_type: String,
    pub health_fraction: f32,
    pub operational: bool,
    /// Custom repair material, visible before the scientist can afford a repair.
    /// Omitted for the default BuildingMaterial requirement.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub repair_material_item: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleFauna {
    pub fauna_id: u32,
    pub position: Position2D,
    pub current_zone: u32,
    pub fauna_type: String,
    pub behavior_state: String,
    pub apparent_target: Option<u32>,
    // Appended in 0.8.0 (P3); absent from older observations and frames.
    /// Leviathans: it departs on tick `observation tick + departs_in_ticks`
    /// unless repelled first.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub departs_in_ticks: Option<u64>,
    /// Leviathans: distinct scientists whose repel completions are inside
    /// the window, as `can_repel` counts them.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub repel_points: Option<u32>,
    /// Leviathans: ticks left in the oldest counted completion's window;
    /// absent with no completion counted.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub repel_window_remaining: Option<u32>,
    /// Stalkers and grazers: false while it retreats (stalker) or waits
    /// out its strike cooldown (grazer).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub strike_ready: Option<bool>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleAgent {
    pub agent_id: u32,
    pub position: Position2D,
    pub apparent_action: String,
    pub is_exhausted: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleResource {
    pub node_id: u64,
    pub position: Position2D,
    pub resource_type: String,
    pub estimated_quantity: f32,
    pub estimated_quality: f32,
    pub accessible: bool,
    pub being_gathered_by: Option<u32>,
    // Appended optional fields keep older JSON/MessagePack observations
    // deserializable while current simulators always publish Some(...).
    #[serde(default)]
    pub zone_id: Option<u32>,
    #[serde(default)]
    pub quantity_max: Option<f32>,
    #[serde(default)]
    pub regen_rate: Option<f32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub recovery_interval_ticks: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub recovery_amount: Option<f32>,
    /// Effective continuous growth this tick remains in regen_rate.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub season_period_ticks: Option<u64>,
    /// The first two values, kept in the original wire representation.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub season_multipliers: Option<[f32; 2]>,
    /// Full ordered cycle for schedules with more than two seasons.
    /// Appended so older positional observations keep their existing fields.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub season_cycle_multipliers: Option<Vec<f32>>,
    /// Current named phase when this node follows the episode-wide calendar.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub current_season: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SelfState {
    pub position: Position2D,
    pub velocity: Position2D,
    pub energy: f32,
    pub max_energy: f32,
    pub is_exhausted: bool,
    /// Agent's location in the graph topology. Tagged enum: kind = "in_zone" or "on_route".
    pub location: AgentLocationInfo,
    /// Zone-scoped environment fields. When `location.kind == "on_route"` these reflect
    /// the zone the agent most recently left (same-zone and leaving-zone cases both
    /// populate these from that zone's state). For route traversal, consumers should
    /// inspect `location` to know the agent is between zones.
    pub current_zone: u32,
    pub zone_terrain: String,
    pub zone_thaw_level: f32,
    pub zone_biosphere_activity: f32,
    pub bandwidth_remaining: u32,
    pub biosphere_exposure: f32,
    pub corruption_phase: String,
    pub inventory: Vec<InventorySlotWire>,
}

/// Tagged-union wire representation of AgentLocation. `kind` determines which
/// optional fields are populated. For `kind == "in_zone"`, `zone_id` is set.
/// For `kind == "on_route"`, `route_id` and `progress` (in [0.0, 1.0]) are set.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentLocationInfo {
    pub kind: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub zone_id: Option<u32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub route_id: Option<u32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub progress: Option<f32>,
}

impl AgentLocationInfo {
    pub fn in_zone(zone_id: u32) -> Self {
        Self {
            kind: "in_zone".to_string(),
            zone_id: Some(zone_id),
            route_id: None,
            progress: None,
        }
    }

    pub fn on_route(route_id: u32, progress: f32) -> Self {
        Self {
            kind: "on_route".to_string(),
            zone_id: None,
            route_id: Some(route_id),
            progress: Some(progress),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InventorySlotWire {
    pub slot_index: u32,
    pub item_type: Option<String>,
    pub quantity: u32,
    pub quality: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ActionOutcomeWire {
    pub action_submitted: ActionSummaryWire,
    pub action_executed: ActionSummaryWire,
    pub result: String,
    pub detail: Option<String>,
    /// Tick at which this outcome was last updated. Distinguishes byte-
    /// identical retries -- when an agent re-submits the same action with the
    /// same params and gets the same failure, prior outcome dicts were
    /// indistinguishable on the wire (no monotonic differentiator), so
    /// dict-equality stale-detection downstream silently dropped the second
    /// failure. Setting this to clock.tick whenever the outcome resolves
    /// gives consumers a reliable transition signal. Defaults to 0 for
    /// backward compatibility with rollouts predating this field.
    #[serde(default)]
    pub outcome_tick: u64,
    /// Present only on the tick an in-flight action was interrupted. The
    /// apply_* system chain is deterministically ordered (issue #185), so a
    /// redispatch that cancels an in-flight action of a different type can
    /// have its Interrupted result overwritten in the same tick by the
    /// system handling the new action; without this field that interrupt is
    /// never published (issue #182). Cleared again on the following tick.
    /// Absent on rollouts predating this field.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub interrupted_prior: Option<InterruptedPriorWire>,
}

/// Description of an action interrupted mid-flight, published alongside the
/// outcome that displaced it (see ActionOutcomeWire::interrupted_prior).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InterruptedPriorWire {
    /// Action type that was interrupted ("gather", "process", ...).
    pub kind: String,
    /// Ticks between the interrupted action's start and the interrupt.
    pub ticks_elapsed: u32,
    /// "redispatch" when a newly dispatched action cancelled the in-flight
    /// one; "sim" when the environment cancelled it (e.g. the agent was
    /// pushed out of range or the target became blocked).
    pub cause: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ActionSummaryWire {
    pub action_type: String,
    pub target: Option<u64>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct AvailableActions {
    pub can_move: bool,
    /// Visible episode-authored controls. Omitted when the scientist sees no
    /// controls, so episodes without interactions keep their old wire shape.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_interact: Vec<InteractionOffer>,
    #[serde(default)]
    pub can_gather: Vec<GatherTarget>,
    #[serde(default)]
    pub can_process: Vec<ProcessTarget>,
    #[serde(default)]
    pub can_deposit: Vec<DepositTarget>,
    #[serde(default)]
    pub can_repel: Option<RepelInfo>,
    #[serde(default)]
    pub can_send_message: Option<SendMessageInfo>,
    #[serde(default)]
    pub can_build: Option<BuildInfo>,
    #[serde(default)]
    pub can_repair: Vec<RepairTarget>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_maintain: Vec<String>,
    /// P4 (0.10.0): present only on configs with a corruption schedule or
    /// where quarantine treats exposure corruption, when a quarantine can be
    /// filed now.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub can_quarantine: Option<QuarantineInfo>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub can_set_team_marker: Option<TeamMarkerInfo>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_store_raw: Vec<u32>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_take_raw: Vec<u32>,
    /// Route ids from this scientist's filtered view that may be published now.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_publish_route: Vec<u32>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub can_give_raw: Vec<RawHandoffTarget>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InteractionOffer {
    pub interaction_id: u32,
    pub name: String,
    pub description: String,
    pub zone_id: u32,
    pub position: Position2D,
    pub interaction_range: f32,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub cost_item: Option<String>,
    pub available: bool,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub unavailable_reason: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RawHandoffTarget {
    pub agent_id: u32,
    pub position: Position2D,
    pub raw_inventory_slots: Vec<u32>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct TeamMarkerInfo {
    pub ttl_ticks: u64,
    pub max_text_bytes: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SendMessageInfo {
    pub bandwidth_remaining: u32,
    pub agents_in_comm_range: Vec<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BuildInfo {
    pub has_materials: bool,
    pub material_quantity: u32,
    pub buildable: Vec<BuildableInfo>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BuildableInfo {
    pub structure_type: String,
    pub material_cost: u32,
    /// Stable ID of the processed item this structure consumes to build.
    #[serde(
        default = "buildable_material_default",
        skip_serializing_if = "is_building_material"
    )]
    pub material_item: String,
    pub can_afford: bool,
    /// False until a configured research effect unlocks this structure.
    #[serde(
        default = "buildable_unlocked_by_default",
        skip_serializing_if = "is_true"
    )]
    pub unlocked: bool,
    /// Effective build time in development content-override episodes.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub duration_ticks: Option<u32>,
}

fn buildable_material_default() -> String {
    "building_material".to_string()
}

fn is_building_material(item: &String) -> bool {
    item == "building_material"
}

fn buildable_unlocked_by_default() -> bool {
    true
}

fn is_true(value: &bool) -> bool {
    *value
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RepairTarget {
    pub structure_id: u32,
    pub structure_type: String,
    pub position: Position2D,
    pub health_fraction: f32,
    /// Stable ID of the processed item consumed to repair this structure.
    /// Appended to preserve the existing positional MessagePack fields.
    #[serde(
        default = "repair_material_default",
        skip_serializing_if = "is_building_material"
    )]
    pub material_item: String,
}

fn repair_material_default() -> String {
    "building_material".to_string()
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MessageWire {
    pub sender: u32,
    pub tick: u64,
    pub payload: serde_json::Value,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RepelInfo {
    pub in_leviathan_zone: bool,
    pub leviathan_zone: Option<u32>,
    pub current_repel_points: u32,
    pub repel_threshold: u32,
    pub ticks_remaining_in_window: Option<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GatherTarget {
    pub node_id: u64,
    pub resource_type: String,
    pub position: Position2D,
    pub estimated_quantity: f32,
    pub estimated_quality: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProcessTarget {
    pub station_id: u64,
    pub position: Position2D,
    pub open_slots: u32,
    pub processable_inventory_slots: Vec<u32>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub recipes: Vec<ProcessRecipeChoice>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProcessRecipeChoice {
    pub input_slot: u32,
    pub recipe_id: String,
    pub output_item: String,
    pub yield_factor: f32,
    /// Extra raw ingredients required for each unit in the selected input slot.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub additional_inputs: Vec<ProcessRecipeIngredient>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProcessRecipeIngredient {
    /// Same item label used by inventory, for example `XenofloraSample`.
    pub item_type: String,
    pub quantity_per_input: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DepositTarget {
    pub target_id: u64,
    pub target_type: String,
    pub position: Position2D,
    pub accepts: Vec<String>,
    pub depositable_inventory_slots: Vec<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VisibleZone {
    pub zone_id: u32,
    pub terrain: String,
    pub thaw_level: f32,
    pub biosphere_activity: f32,
    pub has_leviathan: bool,
    pub noise_level: f32,
    /// Present only in episodes with the extraction-pollution rule enabled.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub extraction_pollution: Option<f32>,
    /// Present only while an episode-configured weather event affects this zone.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weather_active: Option<bool>,
    /// Current summed energy lost per tick to weather in this zone. Present
    /// only for a visible zone with an active positive drain.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weather_energy_drain_per_tick: Option<f32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BaseStatus {
    pub integrity: f32,
    pub thermal: SubsystemStatus,
    pub power: SubsystemStatus,
    pub biofilter: SubsystemStatus,
    pub contamination_level: f32,
    pub processing_station: ProcessingStationStatus,
    pub extraction_depot: Option<ExtractionDepotStatus>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SubsystemStatus {
    pub buffer: f32,
    pub buffer_max: f32,
    pub health: f32,
    pub operational: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProcessingStationStatus {
    pub total_slots: u32,
    pub occupied_slots: u32,
    pub operational: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExtractionDepotStatus {
    pub heat_cells: StoredVsRequired,
    pub fuel_rods: StoredVsRequired,
    pub filter_compound: StoredVsRequired,
    pub ticks_until_extraction: u64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StoredVsRequired {
    pub stored: u32,
    pub required: u32,
}

// -- Global state (published on state PUB socket) --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GlobalState {
    pub tick: u64,
    pub sim_time: f64,
    pub base_integrity: f32,
    pub thaw_progress: f32,
    pub agent_count: u32,
    pub active_disasters: Vec<String>,
    pub fauna_count: u32,
}

#[cfg(test)]
mod tests {
    use super::{
        BuildableInfo, Position2D, ProcessRecipeChoice, RepairTarget, VisibleResource,
        VisibleStructure, VisibleZone,
    };
    use serde::Serialize;

    #[test]
    fn visible_repair_material_preserves_legacy_structures() {
        let legacy = serde_json::json!({
            "structure_id": 17,
            "structure_type": "CommRelay",
            "position": { "x": 1.0, "y": 2.0 },
            "health_fraction": 0.5,
            "operational": true
        });
        let bytes = rmp_serde::to_vec_named(&legacy).unwrap();
        let mut decoded: VisibleStructure = rmp_serde::from_slice(&bytes).unwrap();
        assert!(decoded.repair_material_item.is_none());
        assert_eq!(serde_json::to_value(&decoded).unwrap(), legacy);
        decoded.repair_material_item = Some("glass".to_string());
        let bytes = rmp_serde::to_vec_named(&decoded).unwrap();
        let custom: VisibleStructure = rmp_serde::from_slice(&bytes).unwrap();
        assert_eq!(custom.repair_material_item.as_deref(), Some("glass"));
    }

    #[test]
    fn buildable_unlock_field_preserves_legacy_shape() {
        #[derive(Serialize)]
        struct LegacyBuildableInfo {
            structure_type: String,
            material_cost: u32,
            can_afford: bool,
        }

        let legacy = LegacyBuildableInfo {
            structure_type: "CommRelay".to_string(),
            material_cost: 2,
            can_afford: true,
        };
        let old_msgpack = rmp_serde::to_vec_named(&legacy).unwrap();
        let decoded: BuildableInfo = rmp_serde::from_slice(&old_msgpack).unwrap();
        assert!(decoded.unlocked);
        assert_eq!(
            rmp_serde::to_vec_named(&decoded).unwrap(),
            old_msgpack,
            "available build offers keep the existing named MessagePack shape"
        );

        let old: BuildableInfo = serde_json::from_value(serde_json::json!({
            "structure_type": "CommRelay",
            "material_cost": 2,
            "can_afford": true
        }))
        .unwrap();
        assert!(old.unlocked);
        let encoded = serde_json::to_value(&old).unwrap();
        assert!(encoded.get("unlocked").is_none());

        let locked = BuildableInfo {
            structure_type: "CommRelay".to_string(),
            material_cost: 2,
            material_item: "building_material".to_string(),
            can_afford: false,
            unlocked: false,
            duration_ticks: None,
        };
        assert_eq!(serde_json::to_value(locked).unwrap()["unlocked"], false);
    }

    #[test]
    fn repair_material_defaults_to_the_existing_building_material() {
        let legacy = serde_json::json!({
            "structure_id": 17,
            "structure_type": "CommRelay",
            "position": { "x": 1.0, "y": 2.0 },
            "health_fraction": 0.5
        });
        let decoded: RepairTarget = serde_json::from_value(legacy).unwrap();
        assert_eq!(decoded.material_item, "building_material");
        assert!(
            serde_json::to_value(&decoded)
                .unwrap()
                .get("material_item")
                .is_none()
        );

        let custom: RepairTarget = serde_json::from_value(serde_json::json!({
            "structure_id": 17,
            "structure_type": "CommRelay",
            "material_item": "glass",
            "position": { "x": 1.0, "y": 2.0 },
            "health_fraction": 0.5
        }))
        .unwrap();
        assert_eq!(
            serde_json::to_value(custom).unwrap()["material_item"],
            "glass"
        );
    }

    #[test]
    fn repair_target_keeps_legacy_positional_msgpack_shape() {
        #[derive(Serialize)]
        struct LegacyRepairTarget {
            structure_id: u32,
            structure_type: String,
            position: Position2D,
            health_fraction: f32,
        }

        let legacy = LegacyRepairTarget {
            structure_id: 17,
            structure_type: "CommRelay".to_string(),
            position: Position2D { x: 1.0, y: 2.0 },
            health_fraction: 0.5,
        };
        let old_msgpack = rmp_serde::to_vec(&legacy).unwrap();
        let decoded: RepairTarget = rmp_serde::from_slice(&old_msgpack).unwrap();
        assert_eq!(decoded.material_item, "building_material");
        assert_eq!(decoded.position.x, 1.0);
        assert_eq!(decoded.position.y, 2.0);
        assert_eq!(decoded.health_fraction, 0.5);
        assert_eq!(rmp_serde::to_vec(&decoded).unwrap(), old_msgpack);
    }

    #[test]
    fn single_input_recipe_keeps_its_existing_wire_shape() {
        #[derive(Serialize)]
        struct LegacyProcessRecipeChoice {
            input_slot: u32,
            recipe_id: String,
            output_item: String,
            yield_factor: f32,
        }

        let choice = ProcessRecipeChoice {
            input_slot: 2,
            recipe_id: "cryo_crystal_to_fuel_rod".into(),
            output_item: "FuelRod".into(),
            yield_factor: 0.6,
            additional_inputs: vec![],
        };
        let json = serde_json::to_value(&choice).unwrap();
        assert_eq!(json.as_object().unwrap().len(), 4);
        assert_eq!(json["input_slot"], 2);
        assert_eq!(json["recipe_id"], "cryo_crystal_to_fuel_rod");
        assert_eq!(json["output_item"], "FuelRod");
        assert!((json["yield_factor"].as_f64().unwrap() - 0.6).abs() < 0.000001);
        let legacy: ProcessRecipeChoice = serde_json::from_value(json).unwrap();
        assert!(legacy.additional_inputs.is_empty());

        let old_shape = LegacyProcessRecipeChoice {
            input_slot: choice.input_slot,
            recipe_id: choice.recipe_id.clone(),
            output_item: choice.output_item.clone(),
            yield_factor: choice.yield_factor,
        };
        assert_eq!(
            rmp_serde::to_vec(&choice).unwrap(),
            rmp_serde::to_vec(&old_shape).unwrap()
        );
    }

    #[derive(Serialize)]
    struct LegacyVisibleResource {
        node_id: u64,
        position: Position2D,
        resource_type: String,
        estimated_quantity: f32,
        estimated_quality: f32,
        accessible: bool,
        being_gathered_by: Option<u32>,
    }

    #[derive(Serialize)]
    struct LegacyTwoSeasonVisibleResource {
        node_id: u64,
        position: Position2D,
        resource_type: String,
        estimated_quantity: f32,
        estimated_quality: f32,
        accessible: bool,
        being_gathered_by: Option<u32>,
        #[serde(skip_serializing_if = "Option::is_none")]
        zone_id: Option<u32>,
        #[serde(skip_serializing_if = "Option::is_none")]
        quantity_max: Option<f32>,
        #[serde(skip_serializing_if = "Option::is_none")]
        regen_rate: Option<f32>,
        #[serde(skip_serializing_if = "Option::is_none")]
        recovery_interval_ticks: Option<u64>,
        #[serde(skip_serializing_if = "Option::is_none")]
        recovery_amount: Option<f32>,
        #[serde(skip_serializing_if = "Option::is_none")]
        season_period_ticks: Option<u64>,
        #[serde(skip_serializing_if = "Option::is_none")]
        season_multipliers: Option<[f32; 2]>,
    }

    #[test]
    fn visible_resource_accepts_legacy_payload_without_appended_fields() {
        let legacy = serde_json::json!({
            "node_id": 7,
            "position": {"x": 1.0, "y": 2.0},
            "resource_type": "CryoCrystal",
            "estimated_quantity": 5.0,
            "estimated_quality": 0.9,
            "accessible": true,
            "being_gathered_by": null
        });

        let resource: VisibleResource = serde_json::from_value(legacy).unwrap();
        assert_eq!(resource.zone_id, None);
        assert_eq!(resource.quantity_max, None);
        assert_eq!(resource.regen_rate, None);
        assert_eq!(resource.recovery_interval_ticks, None);
        assert_eq!(resource.recovery_amount, None);
        assert_eq!(resource.season_period_ticks, None);
        assert_eq!(resource.season_multipliers, None);
        assert_eq!(resource.current_season, None);
    }

    #[test]
    fn visible_resource_accepts_legacy_msgpack_sequence() {
        let legacy = LegacyVisibleResource {
            node_id: 7,
            position: Position2D { x: 1.0, y: 2.0 },
            resource_type: "CryoCrystal".to_string(),
            estimated_quantity: 5.0,
            estimated_quality: 0.9,
            accessible: true,
            being_gathered_by: None,
        };
        let encoded = rmp_serde::to_vec(&legacy).unwrap();
        let resource: VisibleResource = rmp_serde::from_slice(&encoded).unwrap();

        assert_eq!(resource.node_id, 7);
        assert_eq!(resource.zone_id, None);
        assert_eq!(resource.quantity_max, None);
        assert_eq!(resource.regen_rate, None);
        assert_eq!(resource.recovery_interval_ticks, None);
        assert_eq!(resource.recovery_amount, None);
        assert_eq!(resource.season_period_ticks, None);
        assert_eq!(resource.season_multipliers, None);
        assert_eq!(resource.season_cycle_multipliers, None);
        assert_eq!(resource.current_season, None);
    }

    #[test]
    fn two_season_resource_keeps_its_existing_msgpack_shape() {
        let current = VisibleResource {
            node_id: 7,
            position: Position2D { x: 1.0, y: 2.0 },
            resource_type: "XenofloraSample".to_string(),
            estimated_quantity: 5.0,
            estimated_quality: 0.9,
            accessible: true,
            being_gathered_by: None,
            zone_id: Some(1),
            quantity_max: Some(8.0),
            regen_rate: Some(0.003),
            recovery_interval_ticks: None,
            recovery_amount: None,
            season_period_ticks: Some(20),
            season_multipliers: Some([0.5, 1.5]),
            season_cycle_multipliers: None,
            current_season: None,
        };
        let legacy = LegacyTwoSeasonVisibleResource {
            node_id: current.node_id,
            position: current.position,
            resource_type: current.resource_type.clone(),
            estimated_quantity: current.estimated_quantity,
            estimated_quality: current.estimated_quality,
            accessible: current.accessible,
            being_gathered_by: current.being_gathered_by,
            zone_id: current.zone_id,
            quantity_max: current.quantity_max,
            regen_rate: current.regen_rate,
            recovery_interval_ticks: current.recovery_interval_ticks,
            recovery_amount: current.recovery_amount,
            season_period_ticks: current.season_period_ticks,
            season_multipliers: current.season_multipliers,
        };
        assert_eq!(
            rmp_serde::to_vec(&current).unwrap(),
            rmp_serde::to_vec(&legacy).unwrap()
        );
    }

    #[test]
    fn visible_zone_keeps_legacy_shape_when_cold_snap_is_inactive() {
        let legacy = (1u32, "frozen", 0.2f32, 0.1f32, false, 0.0f32, None::<f32>);
        let bytes = rmp_serde::to_vec(&legacy).unwrap();
        let zone: VisibleZone = rmp_serde::from_slice(&bytes).unwrap();
        assert_eq!(zone.zone_id, 1);
        assert_eq!(zone.weather_active, None);

        let json = serde_json::to_value(&zone).unwrap();
        assert!(!json.as_object().unwrap().contains_key("weather_active"));
    }

    fn zone(name: Option<&str>) -> super::ZoneInfo {
        super::ZoneInfo {
            zone_id: 3,
            position: Position2D { x: 1.0, y: -2.0 },
            initial_terrain: "frozen".into(),
            initial_thaw_level: 0.25,
            name: name.map(String::from),
        }
    }

    #[derive(Serialize)]
    struct LegacyZoneInfo {
        zone_id: u32,
        position: Position2D,
        initial_terrain: String,
        initial_thaw_level: f32,
    }

    #[test]
    fn unnamed_zone_encodes_as_before() {
        let legacy = LegacyZoneInfo {
            zone_id: 3,
            position: Position2D { x: 1.0, y: -2.0 },
            initial_terrain: "frozen".into(),
            initial_thaw_level: 0.25,
        };
        let z = zone(None);
        assert_eq!(
            rmp_serde::to_vec(&z).unwrap(),
            rmp_serde::to_vec(&legacy).unwrap()
        );
        assert_eq!(
            rmp_serde::to_vec_named(&z).unwrap(),
            rmp_serde::to_vec_named(&legacy).unwrap()
        );
        assert_eq!(
            serde_json::to_string(&z).unwrap(),
            serde_json::to_string(&legacy).unwrap()
        );
        // And the old layout decodes, with no name.
        let back: super::ZoneInfo =
            rmp_serde::from_slice(&rmp_serde::to_vec(&legacy).unwrap()).unwrap();
        assert_eq!(back.name, None);
    }

    #[test]
    fn zone_name_round_trips() {
        let z = zone(Some("Ridge Vent"));
        for bytes in [
            rmp_serde::to_vec(&z).unwrap(),
            rmp_serde::to_vec_named(&z).unwrap(),
            serde_json::to_vec(&z).unwrap(),
        ] {
            let back: super::ZoneInfo = if bytes[0] == b'{' {
                serde_json::from_slice(&bytes).unwrap()
            } else {
                rmp_serde::from_slice(&bytes).unwrap()
            };
            assert_eq!(back.name.as_deref(), Some("Ridge Vent"));
        }
    }

    #[derive(Serialize)]
    struct LegacyBandwidthInfo {
        max: u32,
        refill_per_tick: u32,
    }

    #[test]
    fn refill_every_tick_encodes_as_before() {
        let legacy = LegacyBandwidthInfo {
            max: 10,
            refill_per_tick: 1,
        };
        let info = super::BandwidthInfo {
            max: 10,
            refill_per_tick: 1,
            refill_every_ticks: 1,
            delivery_delay_ticks: 0,
            drop_chance: 0.0,
            range_limit: None,
            payload_corruption_chance: 0.0,
            ping_cost: None,
            channels: None,
        };
        assert_eq!(
            rmp_serde::to_vec(&info).unwrap(),
            rmp_serde::to_vec(&legacy).unwrap()
        );
        assert_eq!(
            serde_json::to_string(&info).unwrap(),
            serde_json::to_string(&legacy).unwrap()
        );
        let back: super::BandwidthInfo =
            rmp_serde::from_slice(&rmp_serde::to_vec(&legacy).unwrap()).unwrap();
        assert_eq!(back.refill_every_ticks, 1);
        assert_eq!(back.range_limit, None);
        assert_eq!(back.payload_corruption_chance, 0.0);
        let slow = super::BandwidthInfo {
            refill_every_ticks: 10,
            ..info.clone()
        };
        let back: super::BandwidthInfo =
            serde_json::from_str(&serde_json::to_string(&slow).unwrap()).unwrap();
        assert_eq!(back.refill_every_ticks, 10);
        let limited = super::BandwidthInfo {
            range_limit: Some(30.0),
            ..slow.clone()
        };
        let back: super::BandwidthInfo =
            rmp_serde::from_slice(&rmp_serde::to_vec(&limited).unwrap()).unwrap();
        assert_eq!(back.range_limit, Some(30.0));
        let corrupted = super::BandwidthInfo {
            payload_corruption_chance: 0.5,
            ..slow.clone()
        };
        let back: super::BandwidthInfo =
            rmp_serde::from_slice(&rmp_serde::to_vec(&corrupted).unwrap()).unwrap();
        assert_eq!(back.payload_corruption_chance, 0.5);
        let both = super::BandwidthInfo {
            payload_corruption_chance: 0.5,
            ..limited.clone()
        };
        let back: super::BandwidthInfo =
            rmp_serde::from_slice(&rmp_serde::to_vec(&both).unwrap()).unwrap();
        assert_eq!(back.range_limit, Some(30.0));
        assert_eq!(back.payload_corruption_chance, 0.5);
        let pinged = super::BandwidthInfo {
            ping_cost: Some(2),
            channels: Some(vec!["Ping".into()]),
            ..slow.clone()
        };
        for bytes in [
            rmp_serde::to_vec(&pinged).unwrap(),
            serde_json::to_vec(&pinged).unwrap(),
        ] {
            let back: super::BandwidthInfo = rmp_serde::from_slice(&bytes)
                .or_else(|_| serde_json::from_slice(&bytes))
                .unwrap();
            assert_eq!(back.ping_cost, Some(2));
            assert_eq!(back.channels.as_deref(), Some(&["Ping".to_string()][..]));
            assert_eq!(back.refill_every_ticks, 10);
        }
    }

    #[derive(Serialize)]
    struct LegacyOutpostInfo {
        zone_id: u32,
        position: Position2D,
        initial_integrity: f32,
        thermal: super::SubsystemInfo,
        power: super::SubsystemInfo,
        biofilter: super::SubsystemInfo,
        processing_slots: u32,
        #[serde(skip_serializing_if = "Option::is_none")]
        raw_cache_slots: Option<u32>,
        #[serde(skip_serializing_if = "Option::is_none")]
        maintenance_enabled: Option<bool>,
    }

    fn outpost_info(
        slots: Option<u32>,
        maintenance: Option<bool>,
        units: Option<u32>,
    ) -> super::OutpostInfo {
        let subsystem = super::SubsystemInfo {
            initial_buffer: 10.0,
            buffer_max: 20.0,
            drain_rate: 0.5,
        };
        super::OutpostInfo {
            zone_id: 1,
            position: Position2D { x: 2.0, y: 3.0 },
            initial_integrity: 100.0,
            thermal: subsystem.clone(),
            power: subsystem.clone(),
            biofilter: subsystem,
            processing_slots: 2,
            raw_cache_slots: slots,
            maintenance_enabled: maintenance,
            raw_cache_unit_capacity: units,
        }
    }

    #[test]
    fn outpost_unit_cap_preserves_old_msgpack_and_round_trips_with_maintenance() {
        for (slots, maintenance) in [
            (None, None),
            (None, Some(true)),
            (Some(2), None),
            (Some(2), Some(true)),
        ] {
            let info = outpost_info(slots, maintenance, None);
            let old = LegacyOutpostInfo {
                zone_id: info.zone_id,
                position: info.position,
                initial_integrity: info.initial_integrity,
                thermal: info.thermal.clone(),
                power: info.power.clone(),
                biofilter: info.biofilter.clone(),
                processing_slots: info.processing_slots,
                raw_cache_slots: slots,
                maintenance_enabled: maintenance,
            };
            assert_eq!(
                rmp_serde::to_vec(&info).unwrap(),
                rmp_serde::to_vec(&old).unwrap()
            );
        }

        for maintenance in [None, Some(true)] {
            let info = outpost_info(Some(2), maintenance, Some(3));
            let bytes = rmp_serde::to_vec(&info).unwrap();
            let back: super::OutpostInfo = rmp_serde::from_slice(&bytes).unwrap();
            assert_eq!(back.raw_cache_slots, Some(2));
            assert_eq!(back.maintenance_enabled, maintenance);
            assert_eq!(back.raw_cache_unit_capacity, Some(3));
        }
    }

    #[test]
    fn message_receipt_round_trips() {
        let receipt = super::MessageReceipt {
            tick: 12,
            target: crate::types::MessageTarget::Agent(1),
            kind: "Note".into(),
            cost: 0,
            status: "too_long".into(),
            delivered_to: vec![],
            delivered_at_tick: None,
        };
        let json = serde_json::to_string(&receipt).unwrap();
        assert_eq!(
            json,
            r#"{"tick":12,"target":{"Agent":1},"kind":"Note","cost":0,"status":"too_long","delivered_to":[]}"#
        );
        let back: super::MessageReceipt = serde_json::from_str(&json).unwrap();
        assert_eq!(back, receipt);
        let back: super::MessageReceipt =
            rmp_serde::from_slice(&rmp_serde::to_vec(&receipt).unwrap()).unwrap();
        assert_eq!(back, receipt);
    }

    #[test]
    fn empty_interaction_offers_and_legacy_registration_keep_their_shapes() {
        let actions = super::AvailableActions::default();
        let json = serde_json::to_value(&actions).unwrap();
        assert!(json.get("can_interact").is_none());

        let legacy = serde_json::json!({ "type": "register", "agent_id": 2 });
        let decoded: super::ControlRequest = serde_json::from_value(legacy.clone()).unwrap();
        let encoded = serde_json::to_value(decoded).unwrap();
        assert_eq!(encoded, legacy);
    }

    #[test]
    fn interaction_offer_round_trips() {
        let offer = super::InteractionOffer {
            interaction_id: 17,
            name: "Open the gate".into(),
            description: "Release the route into the next zone.".into(),
            zone_id: 3,
            position: Position2D { x: 1.0, y: 2.0 },
            interaction_range: 4.0,
            cost_item: Some("FuelRod".into()),
            available: false,
            unavailable_reason: Some("out of interaction range".into()),
        };
        let json = serde_json::to_vec(&offer).unwrap();
        let from_json: super::InteractionOffer = serde_json::from_slice(&json).unwrap();
        assert_eq!(from_json.interaction_id, offer.interaction_id);
        assert_eq!(from_json.unavailable_reason, offer.unavailable_reason);
        let msgpack = rmp_serde::to_vec_named(&offer).unwrap();
        let from_msgpack: super::InteractionOffer = rmp_serde::from_slice(&msgpack).unwrap();
        assert_eq!(from_msgpack.interaction_id, offer.interaction_id);
        assert_eq!(from_msgpack.cost_item, offer.cost_item);
    }
}
