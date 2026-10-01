use serde::{Deserialize, Serialize};
use std::fs::File;
use std::io::BufWriter;
use std::path::Path;

use bevy_ecs::prelude::*;

// -- TickMetrics: per-tick snapshot written to the binary log --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentMetrics {
    pub agent_id: u32,
    pub action_type: String,
    pub action_staleness: u64,
    pub position_x: f32,
    pub position_y: f32,
    pub energy: f32,
    pub exposure: f32,
    pub corruption_state: String,
    pub messages_sent: u32,
    pub messages_received: u32,
    pub bandwidth_used: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TickMetrics {
    pub tick: u64,
    pub sim_time: f64,
    pub wall_time_ms: u64,
    pub base_health: f32,
    pub throughput_rate: f32,
    pub per_agent: Vec<AgentMetrics>,
    pub thaw_progress: f32,
    pub fauna_count: u32,
    pub accessible_resource_nodes: u32,
    pub traversable_routes: u32,
    pub goods_delivered_this_tick: u32,
    /// Approximate decision latency in microseconds (staleness * us_per_tick).
    /// This is a proxy; true latency would require wall-clock timestamps at pub/recv.
    pub decision_latency_us: u64,
    pub active_disasters: Vec<String>,
}

// -- EpisodeScore: computed at episode end --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AdaptationEvent {
    pub disaster_id: u32,
    pub throughput_before: f32,
    pub throughput_nadir: f32,
    pub recovery_ticks: Option<u64>,
    pub recovery_fraction: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CorruptionEvent {
    pub agent_id: u32,
    pub onset_tick: u64,
    pub detection_tick: Option<u64>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EpisodeScore {
    pub outcome: String, // "win", "loss", "partial", "timeout"
    pub mode: String,
    pub survival_ticks: u64,
    pub extraction_completion: Option<f32>,
    pub peak_throughput: f32,
    pub mean_throughput: f32,
    pub throughput_stability: f32, // coefficient of variation (stddev / mean), 0.0 if no data
    /// Messages charged to a budget, including those whose target was out of
    /// range. Rejected sends are not counted.
    pub total_messages_sent: u64,
    pub total_energy_spent: f32,
    pub communication_efficiency: f32, // throughput / messages, or 0.0
    pub energy_efficiency: f32,        // throughput / energy, or 0.0
    pub action_staleness_mean: f32,
    pub decision_latency_p50: f64,
    pub decision_latency_p95: f64,
    pub decision_latency_p99: f64,
    pub adaptation_events: Vec<AdaptationEvent>,
    pub corruption_events: Vec<CorruptionEvent>,
    pub scenario_results: Option<Vec<CriterionResult>>,
    /// Every message the sim parsed, whatever became of it. Appended and
    /// skipped when zero, so the score of a run without messages encodes as
    /// before.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub total_messages_attempted: u64,
}

fn is_zero(value: &u64) -> bool {
    *value == 0
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CriterionResult {
    pub criterion: String,
    pub met: bool,
    pub detail: String,
}

// -- MetricsLog resource: holds the file writer --

#[derive(Resource)]
pub struct MetricsLog {
    pub writer: BufWriter<File>,
    pub start_wall: std::time::Instant,
    /// Set after the first write or flush error so an episode logs it once.
    pub io_error_logged: bool,
}

impl MetricsLog {
    pub fn new(path: &Path) -> Result<Self, String> {
        let file = File::create(path)
            .map_err(|e| format!("failed to create metrics log {}: {}", path.display(), e))?;
        Ok(Self {
            writer: BufWriter::new(file),
            start_wall: std::time::Instant::now(),
            io_error_logged: false,
        })
    }

    /// Append one length-prefixed msgpack record ([len:4 LE][payload]) and
    /// flush it to the OS. Flushing every record keeps the log complete up to
    /// the last tick when the process is killed by SIGTERM (wall or action
    /// cap), which never runs the buffered writer's drop. The cost is one
    /// small write syscall per tick, negligible against the per-tick query
    /// and serialization work. Errors are reported once per episode.
    pub fn append(&mut self, record: &TickMetrics) {
        use std::io::Write;
        let bytes = rmp_serde::to_vec(record).unwrap_or_default();
        let len = bytes.len() as u32;
        let result = self
            .writer
            .write_all(&len.to_le_bytes())
            .and_then(|_| self.writer.write_all(&bytes))
            .and_then(|_| self.writer.flush());
        if self.io_error_logged {
            return;
        }
        if let Err(e) = result {
            eprintln!("thaw: metrics log write error: {}", e);
            self.io_error_logged = true;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Read;

    fn record(tick: u64) -> TickMetrics {
        TickMetrics {
            tick,
            sim_time: tick as f64,
            wall_time_ms: tick * 10,
            base_health: 1.0,
            throughput_rate: 0.0,
            per_agent: vec![AgentMetrics {
                agent_id: 0,
                action_type: "idle".to_string(),
                action_staleness: 0,
                position_x: 0.0,
                position_y: 0.0,
                energy: 100.0,
                exposure: 0.0,
                corruption_state: "clean".to_string(),
                messages_sent: 0,
                messages_received: 0,
                bandwidth_used: 0,
            }],
            thaw_progress: 0.0,
            fauna_count: 0,
            accessible_resource_nodes: 5,
            traversable_routes: 7,
            goods_delivered_this_tick: (tick % 2) as u32,
            decision_latency_us: 0,
            active_disasters: Vec::new(),
        }
    }

    fn decode_all(bytes: &[u8]) -> Vec<TickMetrics> {
        let mut out = Vec::new();
        let mut cursor = 0usize;
        while cursor + 4 <= bytes.len() {
            let len = u32::from_le_bytes([
                bytes[cursor],
                bytes[cursor + 1],
                bytes[cursor + 2],
                bytes[cursor + 3],
            ]) as usize;
            cursor += 4;
            let payload = &bytes[cursor..cursor + len];
            out.push(rmp_serde::from_slice(payload).expect("record decodes"));
            cursor += len;
        }
        out
    }

    #[test]
    fn append_flushes_every_record_before_drop() {
        let path = std::env::temp_dir().join(format!(
            "thaw-metrics-test-{}-{}.bin",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        let mut log = MetricsLog::new(&path).expect("log created");
        assert_eq!(std::fs::metadata(&path).unwrap().len(), 0);

        log.append(&record(1));
        let after_one = std::fs::metadata(&path).unwrap().len();
        assert!(after_one > 4, "first record must be on disk before drop");

        log.append(&record(2));
        let after_two = std::fs::metadata(&path).unwrap().len();
        assert!(
            after_two > after_one,
            "second record must be on disk before drop"
        );
        assert!(!log.io_error_logged);

        // Decode while the writer is still alive: nothing may depend on drop.
        let mut bytes = Vec::new();
        File::open(&path).unwrap().read_to_end(&mut bytes).unwrap();
        let records = decode_all(&bytes);
        assert_eq!(records.len(), 2);
        assert_eq!(records[0].tick, 1);
        assert_eq!(records[1].tick, 2);
        assert_eq!(records[1].goods_delivered_this_tick, 0);

        drop(log);
        let _ = std::fs::remove_file(&path);
    }
}

// -- Scoring helper functions --

/// Compute the coefficient of variation (stddev / mean) for throughput history.
/// Returns 0.0 if there are fewer than 2 data points or mean is zero.
pub fn compute_throughput_stability(history: &[f32]) -> f32 {
    if history.len() < 2 {
        return 0.0;
    }
    let n = history.len() as f32;
    let mean = history.iter().sum::<f32>() / n;
    if mean <= 0.0 {
        return 0.0;
    }
    let variance = history.iter().map(|x| (x - mean).powi(2)).sum::<f32>() / n;
    variance.sqrt() / mean
}

/// Compute mean action staleness across all agents.
pub fn compute_action_staleness_mean(current_tick: u64, timestamps: Vec<u64>) -> f32 {
    if timestamps.is_empty() {
        return 0.0;
    }
    let total: u64 = timestamps
        .iter()
        .map(|ts| current_tick.saturating_sub(*ts))
        .sum();
    total as f32 / timestamps.len() as f32
}

/// Compute a percentile value from a sorted slice. `p` is in [0.0, 1.0].
pub fn percentile(sorted: &[f32], p: f64) -> f64 {
    if sorted.is_empty() {
        return 0.0;
    }
    if sorted.len() == 1 {
        return sorted[0] as f64;
    }
    let idx = p * (sorted.len() - 1) as f64;
    let lo = idx.floor() as usize;
    let hi = idx.ceil() as usize;
    let frac = idx - lo as f64;
    sorted[lo] as f64 * (1.0 - frac) + sorted[hi] as f64 * frac
}

/// Build an EpisodeScore from accumulated resources. Used by both
/// check_episode_end and check_max_ticks to avoid duplicating construction.
#[allow(clippy::too_many_arguments)]
pub fn build_episode_score(
    outcome: &str,
    tick: u64,
    tick_rate: f32,
    game_mode: &crate::config::GameMode,
    tracker: &crate::ecs::resources::ThroughputTracker,
    counters: &crate::ecs::resources::LifetimeCounters,
    adaptation_trackers: &crate::ecs::resources::AdaptationTrackers,
    corruption_tracker: &crate::ecs::resources::CorruptionTracker,
    agent_timestamps: Vec<u64>,
    extraction_completion: Option<f32>,
    scenario_results: Option<Vec<CriterionResult>>,
) -> EpisodeScore {
    let peak_throughput = tracker.peak_throughput;
    let mean_throughput = if tick > 0 {
        tracker.total_lifetime_deliveries / (tick as f32 / tick_rate)
    } else {
        0.0
    };
    let mode_str = match game_mode {
        crate::config::GameMode::Extraction(_) => "extraction",
        crate::config::GameMode::Endurance => "endurance",
        crate::config::GameMode::Scenario(_) => "scenario",
    };
    let throughput_stability = compute_throughput_stability(&tracker.throughput_history);
    let total_msgs = counters.total_messages_sent;
    let total_energy = counters.total_energy_spent;
    let comm_eff = if total_msgs > 0 {
        tracker.total_lifetime_deliveries / total_msgs as f32
    } else {
        0.0
    };
    let energy_eff = if total_energy > 0.0 {
        tracker.total_lifetime_deliveries / total_energy
    } else {
        0.0
    };
    let staleness_mean = compute_action_staleness_mean(tick, agent_timestamps);

    let mut sorted_staleness = counters.staleness_samples.clone();
    sorted_staleness.sort_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal));
    let latency_p50 = percentile(&sorted_staleness, 0.50);
    let latency_p95 = percentile(&sorted_staleness, 0.95);
    let latency_p99 = percentile(&sorted_staleness, 0.99);

    let adaptation_events: Vec<AdaptationEvent> = adaptation_trackers
        .completed
        .iter()
        .chain(adaptation_trackers.active.iter())
        .map(|at| {
            let recovery_ticks = at.recovery_tick.map(|rt| rt - at.fire_tick);
            let recovery_fraction = if at.throughput_before > 0.0 {
                let drop = at.throughput_before - at.throughput_nadir;
                if drop > 0.0 && at.recovered {
                    1.0
                } else if at.throughput_before > 0.0 {
                    at.throughput_nadir / at.throughput_before
                } else {
                    0.0
                }
            } else {
                0.0
            };
            AdaptationEvent {
                disaster_id: at.disaster_id,
                throughput_before: at.throughput_before,
                throughput_nadir: at.throughput_nadir,
                recovery_ticks,
                recovery_fraction,
            }
        })
        .collect();

    let corruption_events: Vec<CorruptionEvent> = corruption_tracker
        .onsets
        .iter()
        .map(|o| CorruptionEvent {
            agent_id: o.agent_id,
            onset_tick: o.onset_tick,
            detection_tick: o.detection_tick,
        })
        .collect();

    EpisodeScore {
        outcome: outcome.to_string(),
        mode: mode_str.to_string(),
        survival_ticks: tick,
        extraction_completion,
        peak_throughput,
        mean_throughput,
        throughput_stability,
        total_messages_sent: total_msgs,
        total_energy_spent: total_energy,
        communication_efficiency: comm_eff,
        energy_efficiency: energy_eff,
        action_staleness_mean: staleness_mean,
        decision_latency_p50: latency_p50,
        decision_latency_p95: latency_p95,
        decision_latency_p99: latency_p99,
        adaptation_events,
        corruption_events,
        scenario_results,
        total_messages_attempted: counters.total_messages_attempted,
    }
}

// -- EpisodeOutcome resource: set when episode ends --

#[derive(Debug, Clone, Resource, Serialize, Deserialize)]
pub struct EpisodeOutcome {
    pub score: EpisodeScore,
    pub published: bool,
    /// Kept at zero for the existing snapshot layout. Network delivery state
    /// lives in TerminalScoreDelivery, outside the saved world.
    pub republishes: u32,
}

/// Process-local delivery grace for the lossy terminal state socket.
/// Update frames can run between any two tick or snapshot requests, so this
/// counter must never enter a world snapshot.
#[derive(Debug, Default, Resource)]
pub struct TerminalScoreDelivery {
    pub republishes: u32,
}
