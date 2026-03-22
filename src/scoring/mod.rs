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
    pub survival_ticks: u64,
    pub extraction_completion: Option<f32>,
    pub peak_throughput: f32,
    pub mean_throughput: f32,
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

// -- EpisodeOutcome resource: set when episode ends --

#[derive(Debug, Clone, Resource)]
pub struct EpisodeOutcome {
    pub score: EpisodeScore,
    pub published: bool,
}
