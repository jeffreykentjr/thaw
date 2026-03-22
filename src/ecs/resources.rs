use bevy_ecs::prelude::*;
use rand::SeedableRng;
use rand_chacha::ChaCha8Rng;
use std::time::Instant;

use crate::config::{EpisodeConfig, GameParams};

#[derive(Resource)]
pub struct SimClock {
    pub tick: u64,
    pub sim_time: f64,
    pub wall_time: Instant,
    pub realtime_lock: bool,
    pub dt: f64,
}

impl SimClock {
    pub fn new(tick_rate: u32, realtime_lock: bool) -> Self {
        Self {
            tick: 0,
            sim_time: 0.0,
            wall_time: Instant::now(),
            realtime_lock,
            dt: 1.0 / f64::from(tick_rate),
        }
    }
}

#[derive(Resource)]
pub struct SimRng(pub ChaCha8Rng);

impl SimRng {
    pub fn new(seed: u64) -> Self {
        Self(ChaCha8Rng::seed_from_u64(seed))
    }
}

#[derive(Resource)]
pub struct EpisodeConfigRes(pub EpisodeConfig);

#[derive(Resource)]
pub struct GameParamsRes(pub GameParams);

#[derive(Resource)]
pub struct EpisodeRunning(pub bool);

#[derive(Resource)]
pub struct NextEntityId(pub u32);

impl NextEntityId {
    pub fn next(&mut self) -> u32 {
        let id = self.0;
        self.0 += 1;
        id
    }
}

#[derive(Resource)]
pub struct UseTcp(pub bool);

#[derive(Resource)]
pub struct PowerStatus {
    pub operational: bool,
    pub comm_range_factor: f32,   // 1.0 normal, 0.5 when power fails
    pub perception_factor: f32,   // 1.0 normal, 0.75 when power fails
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
