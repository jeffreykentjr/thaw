//! The scheduled corruption program (`docs/reboot/p4_design.md` sections 4
//! and 5): the onset schedule, drawn once per seed, and the program's own
//! state.
//!
//! `realize` turns the config into the onsets an episode will see. It runs
//! once, before tick 1, on the corruption stream (`insert_sim_resources` in
//! main.rs), and `--print-corruption-schedule` calls the same function, so
//! the printed schedule is the one the episode runs. A `schedule_draw`
//! takes exactly two draw calls per onset (the victim, then the tick);
//! fixed entries and a config with no schedule draw nothing. A `dry_run`
//! draws the same schedule and applies nothing.
//!
//! The program keeps its state here, not in the exposure machine's
//! `CorruptionState` (review R6): that component stays `Clean` on a member,
//! so `apply_corruption_blending`, `inject_corrupt_messages` and the
//! all-assimilated loss rule never act on the victim. A world snapshot
//! saves the resource, and leaves it out when the config has no schedule.

use std::collections::{BTreeMap, VecDeque};

use bevy_ecs::prelude::*;
use rand::Rng;
use rand_chacha::ChaCha8Rng;
use serde::{Deserialize, Serialize};

use crate::config::{CorruptionConfig, CorruptionProgramConfig, StationLogDetail};
use crate::ecs::components::ItemType;

/// Deposits the public station log keeps.
pub const STATION_LOG_LEN: usize = 8;

/// One scheduled onset: scientist `agent` becomes corrupted on `tick`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct ScheduledOnset {
    pub agent: u32,
    pub tick: u64,
}

/// Realize the onsets of `corruption`: the fixed entries as given, or for a
/// `schedule_draw` with `count = 1` the victim (one draw over `agents`) and
/// then the tick (one draw over the window, both ends included). The draw
/// is the same whether or not it is a dry run.
pub fn realize(corruption: &CorruptionConfig, rng: &mut ChaCha8Rng) -> Vec<ScheduledOnset> {
    let mut onsets: Vec<ScheduledOnset> = corruption
        .schedule
        .iter()
        .map(|entry| ScheduledOnset {
            agent: entry.agent,
            tick: entry.tick,
        })
        .collect();
    if let Some(draw) = &corruption.schedule_draw {
        for _ in 0..draw.count {
            let agent = draw.agents[rng.random_range(0..draw.agents.len())];
            let [first, last] = draw.window;
            let tick = rng.random_range(first..=last);
            onsets.push(ScheduledOnset { agent, tick });
        }
    }
    onsets
}

/// One deposit into a station buffer, as the sim recorded it. `spoiled`
/// is world truth (the spectator stream and the corruption log); the
/// public log leaves it out.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct StationRecord {
    pub tick: u64,
    pub agent: u32,
    pub item: ItemType,
    pub quantity: u32,
    /// "thermal", "power" or "biofilter".
    pub subsystem: String,
    pub buffer_before: f32,
    pub buffer_after: f32,
    pub buffer_max: f32,
    #[serde(default, skip_serializing_if = "is_false")]
    pub spoiled: bool,
}

impl StationRecord {
    /// The public entry, at the config's level of detail.
    pub fn to_wire(&self, detail: StationLogDetail) -> thaw_protocol::StationLogEntry {
        let full = detail == StationLogDetail::Full;
        thaw_protocol::StationLogEntry {
            tick: self.tick,
            agent_id: self.agent,
            item: format!("{:?}", self.item),
            quantity: self.quantity,
            subsystem: self.subsystem.clone(),
            buffer_before: full.then_some(self.buffer_before),
            buffer_after: full.then_some(self.buffer_after),
            buffer_max: full.then_some(self.buffer_max),
        }
    }
}

fn is_false(value: &bool) -> bool {
    !*value
}

fn is_zero(value: &f32) -> bool {
    *value == 0.0
}

/// A scientist's corruption stage under the program (section 5.1).
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Stage {
    #[default]
    Clean,
    Mimic,
    Sabotage,
    Assimilated,
}

impl Stage {
    pub fn as_str(self) -> &'static str {
        match self {
            Stage::Clean => "clean",
            Stage::Mimic => "mimic",
            Stage::Sabotage => "sabotage",
            Stage::Assimilated => "assimilated",
        }
    }
}

/// A scientist the program has corrupted.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Victim {
    pub onset_tick: u64,
    /// The stage last logged.
    pub stage: Stage,
    /// Cured by a quarantine: clean for the rest of the episode.
    #[serde(default, skip_serializing_if = "is_false")]
    pub cured: bool,
    /// The assimilated walk has reached the station zone once.
    #[serde(default, skip_serializing_if = "is_false")]
    pub arrived: bool,
}

/// A running quarantine, keyed by its target.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Quarantine {
    pub filer: u32,
    pub start_tick: u64,
    /// The first tick the target is free again.
    pub until_tick: u64,
    /// Started on the scheduled victim before its onset (section 5.3).
    #[serde(default, skip_serializing_if = "is_false")]
    pub pre_onset: bool,
}

/// A quarantine being filed, keyed by the filer.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Filing {
    pub target: u32,
    pub started_tick: u64,
}

/// The program's state and the quarantines. Default (and left out of a
/// snapshot) on a config with no corruption schedule and no treatment for
/// exposure.
#[derive(Resource, Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
pub struct CorruptionProgram {
    /// The config has a corruption schedule (a member or a null twin).
    #[serde(default, skip_serializing_if = "is_false")]
    pub configured: bool,
    /// No schedule: quarantine treats the exposure machine's corruption
    /// (`CorruptionConfig::treats_exposure`). Only `quarantines` and
    /// `filings` are used.
    #[serde(default, skip_serializing_if = "is_false")]
    pub treats_exposure: bool,
    /// A null twin: the schedule is drawn and nothing is applied.
    #[serde(default, skip_serializing_if = "is_false")]
    pub dry_run: bool,
    /// The realized onsets, in config order.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub onsets: Vec<ScheduledOnset>,
    /// The last `STATION_LOG_LEN` deposits at the station, oldest first.
    #[serde(default, skip_serializing_if = "VecDeque::is_empty")]
    pub station_log: VecDeque<StationRecord>,
    /// Scientists past their onset, by id.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub victims: BTreeMap<u32, Victim>,
    /// Running quarantines, by target.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub quarantines: BTreeMap<u32, Quarantine>,
    /// Quarantines being filed, by filer.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub filings: BTreeMap<u32, Filing>,
    /// Extra drain the assimilated scientist caused since the last
    /// `extra_drain` row of the corruption log.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub extra_drain: f32,
}

impl CorruptionProgram {
    /// The program of `corruption`, its onsets realized on `rng`. Draws
    /// nothing when the config has no `schedule_draw`.
    pub fn new(corruption: &CorruptionConfig, rng: &mut ChaCha8Rng) -> Self {
        Self {
            configured: corruption.has_schedule(),
            treats_exposure: corruption.treats_exposure(),
            dry_run: corruption.dry_run(),
            onsets: realize(corruption, rng),
            ..Default::default()
        }
    }

    /// True when the program acts: a schedule that is not a dry run.
    pub fn applies(&self) -> bool {
        self.configured && !self.dry_run
    }

    /// The stage of `agent` on `tick` by the time since its onset, whether
    /// or not a quarantine suspends it: `Clean` for a scientist the program
    /// has not corrupted or has cured.
    pub fn stage(&self, agent: u32, tick: u64, program: &CorruptionProgramConfig) -> Stage {
        match self.victims.get(&agent) {
            Some(victim) if !victim.cured => {
                let elapsed = tick.saturating_sub(victim.onset_tick);
                if elapsed < program.mimic_ticks {
                    Stage::Mimic
                } else if elapsed < program.mimic_ticks + program.sabotage_ticks {
                    Stage::Sabotage
                } else {
                    Stage::Assimilated
                }
            }
            _ => Stage::Clean,
        }
    }

    /// Progress through the current stage, 0 to 1 (1 once assimilated, 0
    /// when clean).
    pub fn stage_progress(&self, agent: u32, tick: u64, program: &CorruptionProgramConfig) -> f32 {
        let Some(victim) = self.victims.get(&agent).filter(|v| !v.cured) else {
            return 0.0;
        };
        let elapsed = tick.saturating_sub(victim.onset_tick);
        let fraction = |from: u64, len: u64| {
            if len == 0 {
                1.0
            } else {
                ((elapsed - from) as f64 / len as f64).clamp(0.0, 1.0) as f32
            }
        };
        match self.stage(agent, tick, program) {
            Stage::Mimic => fraction(0, program.mimic_ticks),
            Stage::Sabotage => fraction(program.mimic_ticks, program.sabotage_ticks),
            Stage::Assimilated => 1.0,
            Stage::Clean => 0.0,
        }
    }

    /// The stage whose effects apply to `agent` now: its stage, unless a
    /// quarantine suspends the program (section 5.3).
    pub fn active_stage(&self, agent: u32, tick: u64, program: &CorruptionProgramConfig) -> Stage {
        if self.is_quarantined(agent) {
            Stage::Clean
        } else {
            self.stage(agent, tick, program)
        }
    }

    pub fn is_quarantined(&self, agent: u32) -> bool {
        self.quarantines.contains_key(&agent)
    }

    /// The scheduled onset of `agent`, when it has one.
    pub fn onset_of(&self, agent: u32) -> Option<u64> {
        self.onsets
            .iter()
            .find(|o| o.agent == agent)
            .map(|o| o.tick)
    }

    /// True when `agent` is corrupted now: past its onset and not cured.
    pub fn is_corrupted(&self, agent: u32) -> bool {
        self.victims.get(&agent).is_some_and(|v| !v.cured)
    }

    /// True when scientists can file quarantines: a schedule, or treatment
    /// for exposure.
    pub fn quarantine_on(&self) -> bool {
        self.configured || self.treats_exposure
    }

    /// True when the config has no corruption schedule and no treatment for
    /// exposure: nothing runs and nothing is saved.
    pub fn is_off(&self) -> bool {
        !self.quarantine_on()
    }

    /// Append a deposit, dropping the oldest past `STATION_LOG_LEN`.
    pub fn record_deposit(&mut self, record: StationRecord) {
        self.station_log.push_back(record);
        while self.station_log.len() > STATION_LOG_LEN {
            self.station_log.pop_front();
        }
    }

    /// The schedule as `--print-corruption-schedule`, the spectator header
    /// and the corruption log give it.
    pub fn schedule_json(&self) -> serde_json::Value {
        serde_json::json!({
            "dry_run": self.dry_run,
            "onsets": self.onsets,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::config::{CorruptionScheduleDraw, CorruptionScheduleEntry};
    use crate::ecs::resources::{RngStream, SimRngs};

    fn corruption() -> CorruptionConfig {
        let path =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/scalem3_1x.toml");
        crate::config::loader::load_episode_config(&path)
            .expect("config loads")
            .corruption
    }

    fn draw(dry_run: bool) -> CorruptionScheduleDraw {
        CorruptionScheduleDraw {
            count: 1,
            agents: vec![0, 1, 2],
            window: [3000, 9000],
            dry_run,
        }
    }

    #[test]
    fn no_schedule_draws_nothing() {
        let mut rngs = SimRngs::new(7);
        let program = CorruptionProgram::new(&corruption(), rngs.corruption());
        assert!(program.is_off());
        assert!(program.onsets.is_empty());
        assert_eq!(program, CorruptionProgram::default());
        assert_eq!(rngs.words_drawn(RngStream::Corruption), 0);
    }

    #[test]
    fn fixed_entries_draw_nothing() {
        let mut config = corruption();
        config.schedule = vec![CorruptionScheduleEntry {
            agent: 1,
            tick: 4000,
        }];
        let mut rngs = SimRngs::new(7);
        let program = CorruptionProgram::new(&config, rngs.corruption());
        assert!(!program.is_off() && !program.dry_run);
        assert_eq!(
            program.onsets,
            vec![ScheduledOnset {
                agent: 1,
                tick: 4000
            }]
        );
        assert_eq!(rngs.words_drawn(RngStream::Corruption), 0);
    }

    /// Exactly two draw calls, the victim then the tick, the same on a dry
    /// run; `random_range` may take a varying number of words, so the
    /// reference makes the same calls.
    #[test]
    fn a_draw_makes_two_calls_and_a_dry_run_the_same_two() {
        for seed in 1..200 {
            let mut member = corruption();
            member.schedule_draw = Some(draw(false));
            let mut twin = corruption();
            twin.schedule_draw = Some(draw(true));
            let mut member_rngs = SimRngs::new(seed);
            let mut twin_rngs = SimRngs::new(seed);
            let a = CorruptionProgram::new(&member, member_rngs.corruption());
            let b = CorruptionProgram::new(&twin, twin_rngs.corruption());
            assert!(!a.dry_run && b.dry_run);
            assert_eq!(a.onsets, b.onsets);
            let mut reference = SimRngs::new(seed);
            let agent = [0u32, 1, 2][reference.corruption().random_range(0..3usize)];
            let tick = reference.corruption().random_range(3000u64..=9000);
            assert_eq!(a.onsets, vec![ScheduledOnset { agent, tick }]);
            for rngs in [&member_rngs, &twin_rngs] {
                assert_eq!(
                    rngs.words_drawn(RngStream::Corruption),
                    reference.words_drawn(RngStream::Corruption)
                );
            }
        }
    }

    /// Over many seeds every candidate is drawn and the ticks spread over
    /// the window, both ends inside it.
    #[test]
    fn the_draw_covers_the_candidates_and_the_window() {
        let mut config = corruption();
        config.schedule_draw = Some(draw(false));
        let mut agents = std::collections::BTreeSet::new();
        let (mut earliest, mut latest) = (u64::MAX, 0);
        for seed in 1..400 {
            let onsets = realize(&config, SimRngs::new(seed).corruption());
            assert_eq!(onsets.len(), 1);
            let onset = onsets[0];
            assert!((3000..=9000).contains(&onset.tick));
            agents.insert(onset.agent);
            earliest = earliest.min(onset.tick);
            latest = latest.max(onset.tick);
        }
        assert_eq!(agents.into_iter().collect::<Vec<_>>(), vec![0, 1, 2]);
        assert!(earliest < 3300 && latest > 8700, "{earliest} {latest}");
    }

    #[test]
    fn a_draw_of_zero_onsets_draws_nothing() {
        let mut config = corruption();
        let mut zero = draw(false);
        zero.count = 0;
        config.schedule_draw = Some(zero);
        let mut rngs = SimRngs::new(3);
        let program = CorruptionProgram::new(&config, rngs.corruption());
        assert!(!program.is_off());
        assert!(program.onsets.is_empty());
        assert_eq!(rngs.words_drawn(RngStream::Corruption), 0);
    }

    #[test]
    fn the_station_log_keeps_the_last_eight() {
        let mut program = CorruptionProgram::default();
        for tick in 1..=12u64 {
            program.record_deposit(StationRecord {
                tick,
                agent: 0,
                item: ItemType::HeatCell,
                quantity: 2,
                subsystem: "thermal".into(),
                buffer_before: 10.0,
                buffer_after: 12.0,
                buffer_max: 75.0,
                spoiled: false,
            });
        }
        let ticks: Vec<u64> = program.station_log.iter().map(|r| r.tick).collect();
        assert_eq!(ticks, (5..=12).collect::<Vec<_>>());
        let full = program.station_log[0].to_wire(StationLogDetail::Full);
        assert_eq!(full.buffer_before, Some(10.0));
        assert_eq!(full.item, "HeatCell");
        let quiet = program.station_log[0].to_wire(StationLogDetail::Deposits);
        assert_eq!(quiet.buffer_before, None);
        assert_eq!(quiet.buffer_after, None);
        assert_eq!(quiet.buffer_max, None);
        assert_eq!(quiet.subsystem, "thermal");
    }
}
