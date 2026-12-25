use bevy_ecs::prelude::*;
use rand::SeedableRng;
use rand_chacha::ChaCha8Rng;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, VecDeque};
use std::time::Instant;

use crate::config::{EpisodeConfig, GameParams, Position2D};
use thaw_protocol::{InventorySlot, VisibleRoute};

/// Opt-in pollution in each zone touched by extraction. An empty entry means
/// clean; the bounded level is visible only through a seat's visible zones.
#[derive(Debug, Clone, Default, Resource, Serialize, Deserialize)]
pub struct ExtractionPollution {
    pub by_zone: BTreeMap<u32, f32>,
}

impl ExtractionPollution {
    pub fn level(&self, zone: u32) -> f32 {
        self.by_zone.get(&zone).copied().unwrap_or(0.0)
    }

    pub fn change(&mut self, zone: u32, amount: f32) {
        let level = (self.level(zone) + amount).clamp(0.0, 1.0);
        if level == 0.0 {
            self.by_zone.remove(&zone);
        } else {
            self.by_zone.insert(zone, level);
        }
    }

    pub fn dissipate(&mut self, amount: f32) {
        self.by_zone.retain(|_, level| {
            *level = (*level - amount).max(0.0);
            *level > 0.0
        });
    }

    /// Move a configured fraction of each polluted zone's level evenly to its
    /// route-connected neighbors. All transfers use the levels from the start
    /// of the step so map iteration order cannot affect the result.
    pub fn spread(&mut self, fraction: f32, routes: &[(u32, u32)]) {
        if fraction <= 0.0 || self.by_zone.is_empty() {
            return;
        }

        let mut neighbors = BTreeMap::<u32, BTreeSet<u32>>::new();
        for &(a, b) in routes {
            if a != b {
                neighbors.entry(a).or_default().insert(b);
                neighbors.entry(b).or_default().insert(a);
            }
        }

        let levels = self.by_zone.clone();
        let mut changes = BTreeMap::<u32, f32>::new();
        for (&source, &level) in &levels {
            let Some(destinations) = neighbors.get(&source).filter(|set| !set.is_empty()) else {
                continue;
            };
            let amount = level * fraction;
            if amount == 0.0 {
                continue;
            }
            *changes.entry(source).or_default() -= amount;
            let share = amount / destinations.len() as f32;
            for destination in destinations {
                *changes.entry(*destination).or_default() += share;
            }
        }

        for (zone, change) in changes {
            self.change(zone, change);
        }
    }

    pub fn total(&self) -> f32 {
        self.by_zone.values().sum()
    }
}

/// Optional shared raw material store at the outpost. Each slot preserves
/// the gathered stack's quantity and quality for a teammate to process.
#[derive(Debug, Clone, Resource, Serialize, Deserialize)]
pub struct RawCache {
    pub slots: Vec<Option<InventorySlot>>,
}

impl RawCache {
    pub fn new(capacity: u32) -> Self {
        Self {
            slots: vec![None; capacity as usize],
        }
    }

    pub fn stored_units(&self) -> u64 {
        self.slots
            .iter()
            .flatten()
            .map(|stack| u64::from(stack.quantity))
            .sum()
    }
}

#[derive(Resource)]
pub struct SimClock {
    pub tick: u64,
    pub sim_time: f64,
    pub wall_time: Instant,
    pub realtime_lock: bool,
    pub dt: f64,
}

impl SimClock {
    pub fn new(tick_rate: f32, realtime_lock: bool) -> Self {
        Self {
            tick: 0,
            sim_time: 0.0,
            wall_time: Instant::now(),
            realtime_lock,
            dt: 1.0 / f64::from(tick_rate),
        }
    }
}

/// Stepping on request: the ticks the control socket asked for and have not
/// run yet.
#[derive(Resource)]
pub struct ManualStepController {
    pub enabled: bool,
    pub pending_ticks: u32,
    /// The pending ticks grouped by the request that asked for them, oldest
    /// first: how many of each request's ticks are left, and which of them
    /// publish observations. Sums to pending_ticks.
    requests: VecDeque<(u32, thaw_protocol::ObserveTicks)>,
}

impl ManualStepController {
    pub fn new(enabled: bool) -> Self {
        Self {
            enabled,
            pending_ticks: 0,
            requests: VecDeque::new(),
        }
    }

    /// Queue `count` more ticks. `observe` (default every tick) says which of
    /// them publish the scientists' observations.
    pub fn request(&mut self, count: u32, observe: Option<thaw_protocol::ObserveTicks>) {
        let count = count.min(u32::MAX - self.pending_ticks);
        if count == 0 {
            return;
        }
        self.pending_ticks += count;
        let observe = observe.unwrap_or(thaw_protocol::ObserveTicks::Every);
        self.requests.push_back((count, observe));
    }

    /// Whether the tick running now publishes observations: every tick does
    /// unless it belongs to an `ObserveTicks::Last` request and is not that
    /// request's last. A tick run outside a request (continuous mode, or a
    /// test running the schedule directly) publishes.
    pub fn publishes_observations(&self) -> bool {
        match self.requests.front() {
            Some(&(left, thaw_protocol::ObserveTicks::Last)) => left <= 1,
            _ => true,
        }
    }

    /// Count one requested tick as run.
    pub fn finish_tick(&mut self) {
        if !self.enabled || self.pending_ticks == 0 {
            return;
        }
        self.pending_ticks -= 1;
        if let Some(front) = self.requests.front_mut() {
            front.0 -= 1;
            if front.0 == 0 {
                self.requests.pop_front();
            }
        }
    }
}

/// A named random stream. Each mechanic that draws random numbers draws from
/// its own stream, so turning one mechanic on or off does not shift the draws
/// of any other.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum RngStream {
    /// Fauna spawning and movement (tick_fauna).
    Fauna,
    /// Biosphere override of corrupted agents' actions (consume_actions) and
    /// the messages corrupted agents inject (inject_corrupt_messages).
    Corruption,
    /// Random disaster triggers and predator-surge spawns (tick_disasters).
    Disasters,
    /// Noise on resource estimates in observations (export_observations).
    Perception,
    /// Reservoir sampling of action staleness for the score
    /// (collect_staleness_samples). Touches no world state.
    Telemetry,
    /// Opt-in loss of otherwise deliverable messages (deliver_messages).
    MessageNoise,
    /// Opt-in corruption of delivered message payloads (deliver_messages).
    MessagePayloadNoise,
}

impl RngStream {
    pub const ALL: [RngStream; 7] = [
        RngStream::Fauna,
        RngStream::Corruption,
        RngStream::Disasters,
        RngStream::Perception,
        RngStream::Telemetry,
        RngStream::MessageNoise,
        RngStream::MessagePayloadNoise,
    ];

    pub fn name(self) -> &'static str {
        match self {
            RngStream::Fauna => "fauna",
            RngStream::Corruption => "corruption",
            RngStream::Disasters => "disasters",
            RngStream::Perception => "perception",
            RngStream::Telemetry => "telemetry",
            RngStream::MessageNoise => "message_noise",
            RngStream::MessagePayloadNoise => "message_payload_noise",
        }
    }

    /// The ChaCha stream id of this stream: 64-bit FNV-1a of the name's UTF-8
    /// bytes (offset basis 0xcbf29ce484222325, prime 0x100000001b3). Fixed
    /// here so it never depends on a std hasher or the Rust version.
    pub fn stream_id(self) -> u64 {
        fnv1a_64(self.name().as_bytes())
    }
}

/// 64-bit FNV-1a.
pub fn fnv1a_64(bytes: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf2_9ce4_8422_2325;
    for &byte in bytes {
        hash ^= u64::from(byte);
        hash = hash.wrapping_mul(0x0000_0100_0000_01b3);
    }
    hash
}

/// One ChaCha8 generator per named stream.
///
/// Every stream uses the key `ChaCha8Rng::seed_from_u64(episode seed)` gives,
/// which is the key the single `SimRng` used before, and selects its own
/// ChaCha stream with `set_stream(RngStream::stream_id())`. ChaCha streams
/// under one key are independent and never overlap, and none of the ids is 0,
/// the stream the old single generator drew from.
#[derive(Resource, Clone)]
pub struct SimRngs {
    streams: [ChaCha8Rng; 7],
}

impl SimRngs {
    pub fn new(seed: u64) -> Self {
        Self {
            streams: RngStream::ALL.map(|stream| {
                let mut rng = ChaCha8Rng::seed_from_u64(seed);
                rng.set_stream(stream.stream_id());
                rng
            }),
        }
    }

    fn index(stream: RngStream) -> usize {
        match stream {
            RngStream::Fauna => 0,
            RngStream::Corruption => 1,
            RngStream::Disasters => 2,
            RngStream::Perception => 3,
            RngStream::Telemetry => 4,
            RngStream::MessageNoise => 5,
            RngStream::MessagePayloadNoise => 6,
        }
    }

    pub fn get(&mut self, stream: RngStream) -> &mut ChaCha8Rng {
        &mut self.streams[Self::index(stream)]
    }

    pub fn fauna(&mut self) -> &mut ChaCha8Rng {
        self.get(RngStream::Fauna)
    }

    pub fn corruption(&mut self) -> &mut ChaCha8Rng {
        self.get(RngStream::Corruption)
    }

    pub fn disasters(&mut self) -> &mut ChaCha8Rng {
        self.get(RngStream::Disasters)
    }

    pub fn perception(&mut self) -> &mut ChaCha8Rng {
        self.get(RngStream::Perception)
    }

    pub fn telemetry(&mut self) -> &mut ChaCha8Rng {
        self.get(RngStream::Telemetry)
    }

    pub fn message_noise(&mut self) -> &mut ChaCha8Rng {
        self.get(RngStream::MessageNoise)
    }

    pub fn message_payload_noise(&mut self) -> &mut ChaCha8Rng {
        self.get(RngStream::MessagePayloadNoise)
    }

    /// How far a stream has advanced, in 32-bit words. Zero means it has
    /// never been drawn from.
    pub fn words_drawn(&self, stream: RngStream) -> u128 {
        self.streams[Self::index(stream)].get_word_pos()
    }

    /// The exact position of every active stream, for a world snapshot.
    /// Omit untouched optional message streams so default snapshot bytes stay stable.
    pub fn state(&self) -> SimRngsState {
        SimRngsState {
            seed: self.streams[0].get_seed(),
            streams: RngStream::ALL
                .iter()
                .filter(|stream| {
                    !matches!(
                        **stream,
                        RngStream::MessageNoise | RngStream::MessagePayloadNoise
                    ) || self.words_drawn(**stream) > 0
                })
                .map(|stream| {
                    let rng = &self.streams[Self::index(*stream)];
                    let word_pos = rng.get_word_pos();
                    RngStreamState {
                        name: stream.name().to_string(),
                        stream_id: rng.get_stream(),
                        word_pos_hi: (word_pos >> 64) as u64,
                        word_pos_lo: word_pos as u64,
                    }
                })
                .collect(),
        }
    }

    /// Rebuild the streams from `state()`. Fails when a stream is missing or
    /// unknown, or when its ChaCha stream id is not the one its name gives.
    pub fn from_state(state: &SimRngsState) -> Result<Self, String> {
        // The first five streams are required. Either optional message stream
        // may be absent in an older snapshot or when no draw used it.
        if !(RngStream::ALL.len() - 2..=RngStream::ALL.len()).contains(&state.streams.len()) {
            return Err(format!(
                "snapshot has {} random streams, the sim has {}",
                state.streams.len(),
                RngStream::ALL.len()
            ));
        }
        let mut rngs = Self {
            streams: RngStream::ALL.map(|_| ChaCha8Rng::from_seed(state.seed)),
        };
        let mut seen = BTreeSet::new();
        for saved in &state.streams {
            if !seen.insert(saved.name.as_str()) {
                return Err(format!(
                    "snapshot has duplicate random stream {}",
                    saved.name
                ));
            }
            let stream = RngStream::ALL
                .into_iter()
                .find(|s| s.name() == saved.name)
                .ok_or_else(|| format!("unknown random stream {:?}", saved.name))?;
            if saved.stream_id != stream.stream_id() {
                return Err(format!(
                    "random stream {} has id {:#x}, expected {:#x}",
                    saved.name,
                    saved.stream_id,
                    stream.stream_id()
                ));
            }
            let rng = rngs.get(stream);
            rng.set_stream(saved.stream_id);
            rng.set_word_pos((u128::from(saved.word_pos_hi) << 64) | u128::from(saved.word_pos_lo));
        }
        for stream in RngStream::ALL {
            if !state
                .streams
                .iter()
                .any(|saved| saved.name == stream.name())
            {
                if matches!(
                    stream,
                    RngStream::MessageNoise | RngStream::MessagePayloadNoise
                ) {
                    rngs.get(stream).set_stream(stream.stream_id());
                } else {
                    return Err(format!("snapshot missing random stream {}", stream.name()));
                }
            }
        }
        Ok(rngs)
    }
}

/// Serializable position of every random stream: the shared ChaCha key and,
/// per stream, its ChaCha stream id and how many 32-bit words it has used.
/// The word position is split in two because msgpack has no 128-bit integer.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct SimRngsState {
    pub seed: [u8; 32],
    pub streams: Vec<RngStreamState>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct RngStreamState {
    pub name: String,
    pub stream_id: u64,
    pub word_pos_hi: u64,
    pub word_pos_lo: u64,
}

#[cfg(test)]
mod sim_rngs_tests {
    use super::*;
    use rand::Rng;

    #[test]
    fn fnv1a_matches_reference_vectors() {
        assert_eq!(fnv1a_64(b""), 0xcbf2_9ce4_8422_2325);
        assert_eq!(fnv1a_64(b"a"), 0xaf63_dc4c_8601_ec8c);
        assert_eq!(fnv1a_64(b"foobar"), 0x8594_4171_f739_67e8);
    }

    #[test]
    fn stream_ids_are_distinct_and_nonzero() {
        let ids: Vec<u64> = RngStream::ALL.iter().map(|s| s.stream_id()).collect();
        for (i, a) in ids.iter().enumerate() {
            assert_ne!(*a, 0);
            for b in &ids[i + 1..] {
                assert_ne!(a, b);
            }
        }
    }

    #[test]
    fn streams_are_independent() {
        let mut quiet = SimRngs::new(7);
        let mut busy = SimRngs::new(7);
        for _ in 0..1000 {
            let _: f32 = busy.fauna().random();
        }
        let a: Vec<u32> = (0..16).map(|_| quiet.corruption().random()).collect();
        let b: Vec<u32> = (0..16).map(|_| busy.corruption().random()).collect();
        assert_eq!(a, b);
        assert_eq!(busy.words_drawn(RngStream::Fauna), 1000);
        assert_eq!(quiet.words_drawn(RngStream::Fauna), 0);
    }

    /// A stream rebuilt from its saved state continues with the same draws,
    /// including from the middle of a ChaCha block.
    #[test]
    fn state_round_trip_continues_every_stream() {
        let mut rngs = SimRngs::new(99);
        for (i, stream) in RngStream::ALL.iter().enumerate() {
            for _ in 0..(3 * i + 5) {
                let _: u32 = rngs.get(*stream).random();
            }
        }
        let bytes = rmp_serde::to_vec_named(&rngs.state()).unwrap();
        let state: SimRngsState = rmp_serde::from_slice(&bytes).unwrap();
        let mut restored = SimRngs::from_state(&state).unwrap();
        assert_eq!(restored.state(), rngs.state());
        for stream in RngStream::ALL {
            let a: Vec<u64> = (0..40).map(|_| rngs.get(stream).random()).collect();
            let b: Vec<u64> = (0..40).map(|_| restored.get(stream).random()).collect();
            assert_eq!(a, b, "{} diverged", stream.name());
        }
    }

    #[test]
    fn state_with_a_wrong_stream_id_is_rejected() {
        let mut state = SimRngs::new(1).state();
        state.streams[2].stream_id ^= 1;
        assert!(SimRngs::from_state(&state).is_err());
    }

    #[test]
    fn old_snapshot_initializes_message_noise_stream() {
        let state = SimRngs::new(7).state();
        assert_eq!(state.streams.len(), 5);
        let mut restored = SimRngs::from_state(&state).unwrap();
        let mut fresh = SimRngs::new(7);
        let a: u32 = restored.message_noise().random();
        let b: u32 = fresh.message_noise().random();
        assert_eq!(a, b);
        let a: u32 = restored.message_payload_noise().random();
        let b: u32 = fresh.message_payload_noise().random();
        assert_eq!(a, b);

        let mut old_loss_only = SimRngs::new(7);
        let _: u32 = old_loss_only.message_noise().random();
        let state = old_loss_only.state();
        assert_eq!(state.streams.len(), 6);
        let mut restored = SimRngs::from_state(&state).unwrap();
        let mut fresh = SimRngs::new(7);
        assert_eq!(
            restored.message_payload_noise().random::<u32>(),
            fresh.message_payload_noise().random::<u32>()
        );
    }

    #[test]
    fn streams_differ_from_each_other_and_from_the_seed_stream() {
        let mut rngs = SimRngs::new(1);
        let mut old = ChaCha8Rng::seed_from_u64(1);
        let old_first: u64 = old.random();
        let firsts: Vec<u64> = RngStream::ALL
            .iter()
            .map(|s| rngs.get(*s).random())
            .collect();
        for (i, a) in firsts.iter().enumerate() {
            assert_ne!(*a, old_first);
            for b in &firsts[i + 1..] {
                assert_ne!(a, b);
            }
        }
    }
}

#[derive(Resource)]
pub struct EpisodeConfigRes(pub EpisodeConfig);

#[derive(Resource)]
pub struct GameParamsRes(pub GameParams);

#[derive(Resource, Debug, Clone, Serialize, Deserialize)]
pub struct EpisodeRunning(pub bool);

#[derive(Resource, Debug, Clone, Serialize, Deserialize)]
pub struct NextEntityId(pub u32);

impl NextEntityId {
    pub fn allocate(&mut self) -> u32 {
        let id = self.0;
        self.0 += 1;
        id
    }
}

#[derive(Resource, Clone)]
pub struct ZmqEndpoints {
    pub obs: String,
    pub act: String,
    pub state: String,
    pub ctrl: String,
}

#[derive(Resource, Debug, Clone, Serialize, Deserialize)]
pub struct PowerStatus {
    pub operational: bool,
    pub comm_range_factor: f32, // 1.0 normal, 0.5 when power fails
    pub perception_factor: f32, // 1.0 normal, 0.75 when power fails
}

impl Default for PowerStatus {
    fn default() -> Self {
        Self {
            operational: true,
            comm_range_factor: 1.0,
            perception_factor: 1.0,
        }
    }
}

// -- Disaster tracking --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TemporaryDisaster {
    pub effect_type: String,
    pub zones: Vec<u32>,
    pub routes: Vec<u32>,
    pub end_tick: u64,
    /// Activity a `biosphere_surge` adds in `zones` until `end_tick`.
    pub biosphere_boost: f32,
}

#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct DisasterTracker {
    /// Maps disaster_id -> tick when it fired.
    pub fired: BTreeMap<u32, u64>,
    /// Active temporary effects that need reverting.
    pub active_temporary: Vec<TemporaryDisaster>,
    /// Activity added to each zone by permanent biosphere surges.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub permanent_biosphere_boost: BTreeMap<u32, f32>,
}

impl DisasterTracker {
    /// Biosphere activity that active surges add to `zone` at `tick`, on top
    /// of the level its thaw gives. A temporary surge lasts until, and not
    /// including, its end tick.
    pub fn biosphere_boost(&self, zone: u32, tick: u64) -> f32 {
        let temporary: f32 = self
            .active_temporary
            .iter()
            .filter(|effect| tick < effect.end_tick && effect.zones.contains(&zone))
            .map(|effect| effect.biosphere_boost)
            .sum();
        let permanent = self
            .permanent_biosphere_boost
            .get(&zone)
            .copied()
            .unwrap_or(0.0);
        temporary + permanent
    }
}

/// Events generated by the disaster system this tick, consumed by the observation exporter.
#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct DisasterEvents {
    /// (disaster_id, effect_description, affected_zones)
    pub events_this_tick: Vec<(u32, String, Vec<u32>)>,
}

// -- Throughput tracking --

#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct ThroughputTracker {
    /// (tick, amount) for each deposit to the outpost.
    pub recent_deliveries: VecDeque<(u64, f32)>,
    /// Number of consecutive ticks where throughput exceeded a given threshold.
    /// Keyed by disaster_id so each WhenThroughput trigger tracks independently.
    pub consecutive_above: BTreeMap<u32, u64>,
    /// Highest throughput rate observed across the entire episode.
    pub peak_throughput: f32,
    /// Cumulative deliveries across the entire episode (for mean calculation).
    pub total_lifetime_deliveries: f32,
    /// Cumulative quantities delivered to outpost buffers by item type.
    /// Empty in legacy episodes, so their snapshots keep the prior shape.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub delivered_item_quantities: BTreeMap<crate::ecs::components::ItemType, u32>,
    /// Per-tick throughput rates for coefficient of variation calculation.
    pub throughput_history: Vec<f32>,
    /// Consecutive ticks where throughput >= min_rate (for MaintainThroughput criterion).
    pub consecutive_above_min_rate: u64,
    /// Peak consecutive ticks above min_rate seen so far.
    pub peak_consecutive_above_min_rate: u64,
    /// The same two counters for the second and later MaintainThroughput
    /// goals, in goal order. The two fields above belong to the first goal,
    /// so an episode with at most one such goal keeps its snapshot shape.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub more_min_rate_runs: Vec<MinRateRun>,
}

/// Consecutive ticks at or above one MaintainThroughput goal's `min_rate`.
#[derive(Default, Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct MinRateRun {
    pub current: u64,
    pub peak: u64,
}

impl ThroughputTracker {
    /// Peak run of the `index`-th MaintainThroughput goal, counting the
    /// scenario's goals in order with `any_of` alternatives in place.
    pub fn peak_min_rate_run(&self, index: usize) -> u64 {
        match index.checked_sub(1) {
            None => self.peak_consecutive_above_min_rate,
            Some(more) => self.more_min_rate_runs.get(more).map_or(0, |run| run.peak),
        }
    }
}

/// Lifetime counters for scoring fields that accumulate over the episode.
#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct LifetimeCounters {
    /// Messages that passed the length and budget checks and were charged,
    /// including those that then found their target out of range.
    pub total_messages_sent: u64,
    pub total_energy_spent: f32,
    /// Per-tick action staleness values for percentile computation at episode end.
    pub staleness_samples: Vec<f32>,
    /// Every SendMessage the sim parsed, whatever became of it. Skipped
    /// when zero, so a snapshot of a run without messages keeps its bytes.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub total_messages_attempted: u64,
}

fn is_zero(value: &u64) -> bool {
    *value == 0
}

/// The messages scientists sent this tick and their receipts, by sender, in
/// the order the sim read them. `consume_actions` queues each parsed
/// SendMessage here, beside the sender's action rather than in its action
/// buffer. `consume_messages` checks and charges each one and writes its
/// receipt, `deliver_messages` routes the charged ones and completes their
/// receipts, and `export_observations` drains the receipts into the senders'
/// observations the same tick. Empty between ticks, so snapshots leave it
/// out.
///
/// `injected` holds, by sender, the messages corruption queued that
/// `consume_messages` took from the outbox this tick, each with a
/// receipt-shaped record (`delivered` or `no_bandwidth`) that no
/// observation carries: only the spectator stream reads it, and
/// `export_observations` clears it with the rest.
#[derive(Resource, Default, Debug, Clone)]
pub struct MessageReceipts {
    pub by_sender: BTreeMap<u32, Vec<SentMessage>>,
    pub injected: BTreeMap<u32, Vec<SentMessage>>,
    /// Final receipts emitted when delayed messages route on a later tick.
    pub delivery_results: BTreeMap<u32, Vec<thaw_protocol::MessageReceipt>>,
}

/// One sent message on its way through the tick.
#[derive(Debug, Clone)]
pub struct SentMessage {
    pub message: thaw_protocol::Message,
    pub target: thaw_protocol::MessageTarget,
    /// Written by `consume_messages`; `None` until then.
    pub receipt: Option<thaw_protocol::MessageReceipt>,
    /// Charged and not yet routed by `deliver_messages`.
    pub awaiting_delivery: bool,
}

impl MessageReceipts {
    pub fn is_empty(&self) -> bool {
        self.by_sender
            .values()
            .chain(self.injected.values())
            .all(|sent| sent.is_empty())
            && self.delivery_results.values().all(Vec::is_empty)
    }
}

/// Accepted messages waiting for the opt-in transport delay. The sender's
/// position and effective range are fixed when the message is charged;
/// recipient positions are checked when it arrives.
#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct DelayedMessages {
    pub pending: Vec<DelayedMessage>,
}

impl DelayedMessages {
    pub fn is_empty(&self) -> bool {
        self.pending.is_empty()
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DelayedMessage {
    pub due_tick: u64,
    pub sender: u32,
    pub sender_position: Position2D,
    pub message: thaw_protocol::Message,
    pub target: thaw_protocol::MessageTarget,
    pub effective_range: f32,
    pub injected: bool,
}

/// Opt-in team board. One bounded note per owner, ordered by scientist id.
/// The zone is the author's own location when it wrote the note, not a
/// reported resource or another seat's observation.
#[derive(Resource, Debug, Clone, Serialize, Deserialize)]
pub struct TeamMarkers {
    pub ttl_ticks: u64,
    pub by_owner: BTreeMap<u32, TeamMarker>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TeamMarker {
    pub zone_id: u32,
    pub text: String,
    pub updated_tick: u64,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub claimed_by: Option<u32>,
}

impl TeamMarkers {
    pub fn new(ttl_ticks: u64) -> Self {
        Self {
            ttl_ticks,
            by_owner: BTreeMap::new(),
        }
    }

    pub fn expire(&mut self, tick: u64) {
        self.by_owner
            .retain(|_, marker| tick < marker.updated_tick.saturating_add(self.ttl_ticks));
    }

    pub fn set(&mut self, owner: u32, zone_id: u32, text: String, tick: u64) {
        self.by_owner.insert(
            owner,
            TeamMarker {
                zone_id,
                text,
                updated_tick: tick,
                claimed_by: None,
            },
        );
    }

    pub fn claim(
        &mut self,
        owner: u32,
        agent: u32,
        updated_tick: u64,
        text: &str,
    ) -> Result<(), &'static str> {
        let marker = self
            .by_owner
            .get_mut(&owner)
            .ok_or("team task has expired or is missing")?;
        if marker.updated_tick != updated_tick || marker.text != text {
            return Err("team task changed since it was observed");
        }
        if marker.claimed_by.is_some() {
            return Err("team task is already claimed");
        }
        marker.claimed_by = Some(agent);
        Ok(())
    }

    pub fn release(
        &mut self,
        owner: u32,
        agent: u32,
        updated_tick: u64,
    ) -> Result<(), &'static str> {
        let marker = self
            .by_owner
            .get_mut(&owner)
            .ok_or("team task has expired or is missing")?;
        if marker.updated_tick != updated_tick {
            return Err("team task changed since it was observed");
        }
        if marker.claimed_by != Some(agent) {
            return Err("only the claiming scientist can release this team task");
        }
        marker.claimed_by = None;
        Ok(())
    }
}

/// Route observations explicitly published by scientists, keyed by route id.
#[derive(Resource, Debug, Clone, Serialize, Deserialize)]
pub struct SharedRoutes {
    pub ttl_ticks: u64,
    pub max_entries: u32,
    pub by_route: BTreeMap<u32, PublishedRoute>,
}

/// One-use interaction state for the controls configured in an episode.
/// Stored separately from route traversal so a released gate never overrides
/// a flood or another ordinary route closure.
#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct InteractionState {
    pub used_controls: std::collections::BTreeSet<u32>,
    pub released_route_gates: std::collections::BTreeSet<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PublishedRoute {
    pub owner: u32,
    pub route: VisibleRoute,
    pub updated_tick: u64,
}

impl SharedRoutes {
    pub fn new(ttl_ticks: u64, max_entries: u32) -> Self {
        Self {
            ttl_ticks,
            max_entries,
            by_route: BTreeMap::new(),
        }
    }

    pub fn expire(&mut self, tick: u64) {
        self.by_route
            .retain(|_, entry| tick < entry.updated_tick.saturating_add(self.ttl_ticks));
    }

    pub fn publish(
        &mut self,
        owner: u32,
        route: VisibleRoute,
        tick: u64,
    ) -> Result<(), &'static str> {
        if !self.by_route.contains_key(&route.route_id)
            && self.by_route.len() >= self.max_entries as usize
        {
            return Err("shared route board is full");
        }
        self.by_route.insert(
            route.route_id,
            PublishedRoute {
                owner,
                route,
                updated_tick: tick,
            },
        );
        Ok(())
    }
}

/// Tracks corruption onset events for scoring.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CorruptionOnset {
    pub agent_id: u32,
    pub onset_tick: u64,
    /// P4 (C4): the tick the first quarantine on the scientist was filed
    /// at or after its onset. None for the exposure machine, and left out
    /// of a snapshot then.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub detection_tick: Option<u64>,
}

#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct CorruptionTracker {
    pub onsets: Vec<CorruptionOnset>,
}

/// Ticks of deliveries behind the delivery rate that adaptation tracking
/// compares before and after a disaster.
pub const DELIVERY_RATE_WINDOW_TICKS: u64 = 60;

/// Tracks throughput snapshots around disaster events for adaptation scoring.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AdaptationTracker {
    pub disaster_id: u32,
    pub fire_tick: u64,
    pub throughput_before: f32,
    pub throughput_nadir: f32,
    pub recovered: bool,
    pub recovery_tick: Option<u64>,
    /// First tick at which the delivery rate, taken only from deliveries
    /// made after the disaster fired, was back at 80% of the rate before
    /// it. `recovery_tick` cannot serve the RecoverFromPlague goal: its
    /// window still holds deliveries from before the disaster, so it is set
    /// one tick after the disaster whatever the team does. Recorded only in
    /// a scenario with that goal and skipped while unset, so every other
    /// snapshot keeps its shape.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub post_disaster_recovery_tick: Option<u64>,
}

#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct AdaptationTrackers {
    pub active: Vec<AdaptationTracker>,
    pub completed: Vec<AdaptationTracker>,
    /// Pre-disaster throughput snapshots captured by tick_disasters before
    /// applying effects. Keyed by disaster_id. Consumed by track_adaptation.
    pub pre_disaster_throughput: BTreeMap<u32, f32>,
}

/// Leviathan spawns and repels, for the RepelLeviathan goal.
#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct LeviathanRepelTracker {
    /// True once any leviathan has been repelled.
    pub repelled: bool,
    /// Tick of the most recent repel.
    pub repel_tick: Option<u64>,
    /// Tick of the most recent spawn.
    pub spawn_tick: Option<u64>,
    /// Spawn tick of each leviathan that spawned and has not been repelled,
    /// by fauna id. Skipped while empty, as `repels` is, so a snapshot of an
    /// episode without leviathans keeps its shape.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub spawn_ticks: BTreeMap<u32, u64>,
    /// Every repel, paired with the spawn of the leviathan it drove off.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub repels: Vec<LeviathanRepel>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct LeviathanRepel {
    pub fauna_id: u32,
    pub spawn_tick: u64,
    pub repel_tick: u64,
}

impl LeviathanRepelTracker {
    pub fn record_spawn(&mut self, fauna_id: u32, tick: u64) {
        self.spawn_tick = Some(tick);
        self.spawn_ticks.insert(fauna_id, tick);
    }

    /// Record the repel of `fauna_id`. A leviathan with no recorded spawn
    /// (one alive in a snapshot from before spawns were tracked one by one)
    /// is measured from tick 0, the longest it can have stood: the latest
    /// spawn tick may belong to another leviathan.
    pub fn record_repel(&mut self, fauna_id: u32, tick: u64) {
        let spawn_tick = self.spawn_ticks.remove(&fauna_id).unwrap_or(0);
        self.repelled = true;
        self.repel_tick = Some(tick);
        self.repels.push(LeviathanRepel {
            fauna_id,
            spawn_tick,
            repel_tick: tick,
        });
    }

    /// Bring a restored tracker up to date. A snapshot from before repels
    /// were paired with spawns holds only the latest spawn and the latest
    /// repel, which describe one leviathan only when the repel came after
    /// the spawn. That pair is kept as a repel so that later repels do not
    /// replace it.
    pub fn adopt_unpaired_repel(&mut self) {
        if !self.repelled || !self.repels.is_empty() {
            return;
        }
        let spawn_tick = self.spawn_tick.unwrap_or(0);
        if let Some(repel_tick) = self.repel_tick.filter(|tick| *tick >= spawn_tick) {
            self.repels.push(LeviathanRepel {
                fauna_id: 0,
                spawn_tick,
                repel_tick,
            });
        }
    }

    /// The repel that took the fewest ticks from its own leviathan's spawn.
    pub fn fastest_repel(&self) -> Option<LeviathanRepel> {
        self.repels
            .iter()
            .copied()
            .min_by_key(|repel| repel.repel_tick.saturating_sub(repel.spawn_tick))
    }
}

/// Generic event log for non-disaster events (fauna spawns, subsystem failures,
/// terrain changes). Systems push events here; export_observations drains them.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SimEvent {
    pub event_type: String,
    pub zone: Option<u32>,
    pub detail: String,
    /// Structured fields, including fauna outcomes and the research
    /// commitment's Deposit cause, sent as the event's `data` when present.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub data: Option<serde_json::Value>,
}

impl SimEvent {
    /// The event as the observation and the spectator frame carry it:
    /// `event_type`, `zone` and `detail`, plus `data` when it has some.
    pub fn to_json(&self) -> serde_json::Value {
        let mut value = serde_json::json!({
            "event_type": self.event_type,
            "zone": self.zone,
            "detail": self.detail,
        });
        if let Some(data) = &self.data {
            value["data"] = data.clone();
        }
        value
    }
}

#[derive(Resource, Default, Debug, Clone, Serialize, Deserialize)]
pub struct EventLog {
    pub events: Vec<SimEvent>,
    /// Events for the spectator stream only (P4: `deposit_spoiled`,
    /// `action_refused`, `quarantine_cured`), world truth that no
    /// observation carries. `export_observations` clears them with the
    /// rest. Left out when empty, so a snapshot keeps its bytes.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub spectator_only: Vec<SimEvent>,
}

#[cfg(test)]
mod manual_step_tests {
    use super::ManualStepController;
    use thaw_protocol::ObserveTicks;

    /// Which of the queued ticks publish, in the order they run.
    fn publishing(manual: &mut ManualStepController) -> Vec<bool> {
        let mut out = Vec::new();
        while manual.pending_ticks > 0 {
            out.push(manual.publishes_observations());
            manual.finish_tick();
        }
        out
    }

    #[test]
    fn requests_publish_every_tick_or_only_their_last() {
        let mut manual = ManualStepController::new(true);
        manual.request(2, None);
        manual.request(3, Some(ObserveTicks::Last));
        manual.request(0, Some(ObserveTicks::Last));
        manual.request(1, Some(ObserveTicks::Last));
        manual.request(2, Some(ObserveTicks::Every));
        assert_eq!(manual.pending_ticks, 8);
        assert_eq!(
            publishing(&mut manual),
            [true, true, false, false, true, true, true, true]
        );
        // With nothing queued, a tick publishes.
        assert!(manual.publishes_observations());
    }

    #[test]
    fn a_request_past_the_counter_limit_is_clipped() {
        let mut manual = ManualStepController::new(true);
        manual.request(u32::MAX - 1, None);
        manual.request(5, Some(ObserveTicks::Last));
        assert_eq!(manual.pending_ticks, u32::MAX);
        manual.request(5, None);
        assert_eq!(manual.pending_ticks, u32::MAX);
    }
}
