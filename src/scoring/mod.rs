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
}

// -- EpisodeScore: computed at episode end --

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EpisodeScore {
    pub outcome: String, // "win", "loss", "partial", "timeout"
    pub mode: String,
    pub survival_ticks: u64,
    pub extraction_completion: Option<f32>,
    pub peak_throughput: f32,
    pub mean_throughput: f32,
    pub throughput_stability: f32, // coefficient of variation (stddev / mean), 0.0 if no data
    pub total_messages_sent: u64,
    pub total_energy_spent: f32,
    pub communication_efficiency: f32, // throughput / messages, or 0.0
    pub energy_efficiency: f32,        // throughput / energy, or 0.0
    pub action_staleness_mean: f32,
    pub scenario_results: Option<Vec<CriterionResult>>,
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
}

impl MetricsLog {
    pub fn new(path: &Path) -> Result<Self, String> {
        let file = File::create(path)
            .map_err(|e| format!("failed to create metrics log {}: {}", path.display(), e))?;
        Ok(Self {
            writer: BufWriter::new(file),
            start_wall: std::time::Instant::now(),
        })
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

// -- EpisodeOutcome resource: set when episode ends --

#[derive(Debug, Clone, Resource)]
pub struct EpisodeOutcome {
    pub score: EpisodeScore,
    pub published: bool,
}
