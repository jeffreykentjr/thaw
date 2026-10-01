//! The fauna spawn schedule (`docs/reboot/p3_design.md` section 5): fixed
//! entries and leviathan arrivals drawn once per seed.
//!
//! `realize` turns the config into the list of spawns an episode will see.
//! It runs once, before tick 1, on the fauna stream (`insert_sim_resources`
//! in main.rs), and `--print-fauna-schedule` calls the same function, so the
//! printed schedule is the one the episode spawns. It draws only when the
//! config has a `schedule_draw` block; fixed entries draw nothing. A world
//! snapshot saves the realized list, and a restore takes it from there.

use bevy_ecs::prelude::*;
use rand::Rng;
use rand_chacha::ChaCha8Rng;
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

use crate::config::{FaunaConfig, FaunaKind, FaunaScheduleDraw};

/// The drawn leviathans' stay: the draw's `departure_ticks`, else the
/// config's `leviathan_departure_ticks`.
pub fn draw_stay(draw: &FaunaScheduleDraw, fauna: &FaunaConfig) -> u64 {
    draw.departure_ticks
        .unwrap_or(fauna.leviathan_departure_ticks)
}

/// The slack of a draw: the ticks left in `[first_tick, last_tick]` once
/// `count - 1` spans of stay plus `min_gap` are laid end to end. `None`
/// when that is negative, which config validation rejects.
pub fn draw_slack(draw: &FaunaScheduleDraw, fauna: &FaunaConfig) -> Option<u64> {
    let span = draw_stay(draw, fauna).checked_add(draw.min_gap)?;
    let needed = u64::from(draw.count.saturating_sub(1)).checked_mul(span)?;
    draw.last_tick
        .checked_sub(draw.first_tick)?
        .checked_sub(needed)
}

/// One spawn of the realized schedule.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ScheduledSpawn {
    pub kind: FaunaKind,
    pub zone: u32,
    pub at_tick: u64,
    /// Leviathans: the stay, resolved from the entry or the config.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub departure_ticks: Option<u64>,
    /// Stalkers and grazers: the index of the fixed entry, which places the
    /// spawn at angle `slot * 2.4` radians, `0.5 * territory_radius` from
    /// the zone center.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub slot: Option<u32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub species_id: Option<String>,
}

/// The realized schedule of the episode, in spawn order: by tick, fixed
/// entries in config order before drawn ones on the same tick. Empty
/// when the config has none, and then nothing about it serializes.
#[derive(Resource, Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct FaunaSchedule {
    pub spawns: Vec<ScheduledSpawn>,
    /// Runtime identity for configured forager species, keyed by fauna ID.
    /// Empty for existing episodes, so their saved resource shape is stable.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub species_by_fauna_id: BTreeMap<u32, String>,
}

impl FaunaSchedule {
    pub fn is_empty(&self) -> bool {
        self.spawns.is_empty()
    }

    /// The spawns due on `tick`, in order.
    pub fn due(&self, tick: u64) -> impl Iterator<Item = &ScheduledSpawn> {
        self.spawns.iter().filter(move |s| s.at_tick == tick)
    }
}

/// Realize the schedule of `fauna`. The fixed entries draw nothing. A
/// `schedule_draw` takes `count` integers uniformly in `[0, slack]` from
/// `rng`, sorts them, and puts arrival `i` at
/// `first_tick + u_i + i * (stay + min_gap)`: uniform over the feasible
/// schedules, with exactly `count` draws on every seed (review R1). With
/// more than one zone, a zone index follows per arrival, in arrival order.
pub fn realize(fauna: &FaunaConfig, rng: &mut ChaCha8Rng) -> FaunaSchedule {
    let mut spawns: Vec<ScheduledSpawn> = fauna
        .schedule
        .iter()
        .enumerate()
        .map(|(i, entry)| ScheduledSpawn {
            kind: entry.kind,
            species_id: entry.species_id.clone(),
            zone: entry.zone,
            at_tick: entry.at_tick,
            departure_ticks: (entry.kind == FaunaKind::Leviathan).then(|| {
                entry
                    .departure_ticks
                    .unwrap_or(fauna.leviathan_departure_ticks)
            }),
            slot: (entry.kind != FaunaKind::Leviathan).then_some(i as u32),
        })
        .collect();
    if let Some(draw) = &fauna.schedule_draw {
        let stay = draw_stay(draw, fauna);
        let span = stay + draw.min_gap;
        let slack = draw_slack(draw, fauna).expect("config validation rejects negative slack");
        let mut offsets: Vec<u64> = (0..draw.count)
            .map(|_| rng.random_range(0..=slack))
            .collect();
        offsets.sort_unstable();
        let zones: Vec<u32> = (0..draw.count)
            .map(|_| {
                if draw.zones.len() > 1 {
                    draw.zones[rng.random_range(0..draw.zones.len())]
                } else {
                    draw.zones[0]
                }
            })
            .collect();
        for (i, (offset, zone)) in offsets.into_iter().zip(zones).enumerate() {
            spawns.push(ScheduledSpawn {
                kind: draw.kind,
                species_id: None,
                zone,
                at_tick: draw.first_tick + offset + i as u64 * span,
                departure_ticks: Some(stay),
                slot: None,
            });
        }
    }
    // Stable: fixed entries keep config order, and precede drawn ones, on
    // one tick.
    spawns.sort_by_key(|s| s.at_tick);
    FaunaSchedule {
        spawns,
        species_by_fauna_id: BTreeMap::new(),
    }
}

/// The spawn position of a scheduled stalker or grazer: `slot * 2.4`
/// radians, half the territory radius from the zone center.
pub fn slot_offset(slot: u32, territory_radius: f32) -> (f32, f32) {
    let angle = slot as f32 * 2.4;
    let dist = 0.5 * territory_radius;
    (angle.cos() * dist, angle.sin() * dist)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::config::FaunaScheduleEntry;
    use crate::ecs::resources::{RngStream, SimRngs};

    fn fauna() -> FaunaConfig {
        let path =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/scalem3_1x.toml");
        crate::config::loader::load_episode_config(&path)
            .expect("config loads")
            .fauna
    }

    fn draw(count: u32, zones: Vec<u32>) -> FaunaScheduleDraw {
        FaunaScheduleDraw {
            kind: FaunaKind::Leviathan,
            zones,
            count,
            first_tick: 2000,
            last_tick: 14000,
            min_gap: 3000,
            departure_ticks: Some(1800),
        }
    }

    #[test]
    fn no_schedule_draws_nothing() {
        let mut rngs = SimRngs::new(7);
        let schedule = realize(&fauna(), rngs.fauna());
        assert!(schedule.is_empty());
        assert_eq!(rngs.words_drawn(RngStream::Fauna), 0);
    }

    #[test]
    fn fixed_entries_draw_nothing_and_keep_their_ticks() {
        let mut config = fauna();
        config.schedule = vec![
            FaunaScheduleEntry {
                kind: FaunaKind::Stalker,
                zone: 3,
                at_tick: 1,
                departure_ticks: None,
                species_id: None,
            },
            FaunaScheduleEntry {
                kind: FaunaKind::Leviathan,
                zone: 3,
                at_tick: 400,
                departure_ticks: None,
                species_id: None,
            },
        ];
        let mut rngs = SimRngs::new(7);
        let schedule = realize(&config, rngs.fauna());
        assert_eq!(rngs.words_drawn(RngStream::Fauna), 0);
        assert_eq!(schedule.spawns.len(), 2);
        assert_eq!(schedule.spawns[0].slot, Some(0));
        assert_eq!(
            schedule.spawns[1].departure_ticks,
            Some(config.leviathan_departure_ticks)
        );
    }

    /// Over many seeds: the right count, every arrival inside the range,
    /// `min_gap` between one nominal departure and the next arrival, and
    /// the same schedule for the same seed.
    #[test]
    fn drawn_arrivals_respect_the_range_and_the_gap() {
        let mut config = fauna();
        config.schedule_draw = Some(draw(3, vec![3, 4]));
        let d = config.schedule_draw.clone().unwrap();
        let mut earliest = u64::MAX;
        let mut latest = 0;
        for seed in 1..300 {
            let mut rngs = SimRngs::new(seed);
            let schedule = realize(&config, rngs.fauna());
            let again = realize(&config, SimRngs::new(seed).fauna());
            assert_eq!(schedule, again);
            assert_eq!(schedule.spawns.len(), 3);
            for pair in schedule.spawns.windows(2) {
                assert!(pair[1].at_tick >= pair[0].at_tick + 1800 + d.min_gap);
            }
            for spawn in &schedule.spawns {
                assert!(spawn.at_tick >= d.first_tick && spawn.at_tick <= d.last_tick);
                assert!(d.zones.contains(&spawn.zone));
                assert_eq!(spawn.departure_ticks, Some(1800));
                earliest = earliest.min(spawn.at_tick);
                latest = latest.max(spawn.at_tick);
            }
        }
        // The draw spreads over the range, not a fixed schedule.
        assert!(earliest < d.first_tick + 300, "{earliest}");
        assert!(latest > d.last_tick - 300, "{latest}");
    }

    /// One zone: the zone is not drawn, so the draw takes exactly the
    /// words of `count` integers.
    #[test]
    fn a_single_zone_draw_takes_only_the_tick_draws() {
        let mut config = fauna();
        config.schedule_draw = Some(draw(2, vec![3]));
        let mut rngs = SimRngs::new(11);
        realize(&config, rngs.fauna());
        let mut reference = SimRngs::new(11);
        let slack = draw_slack(config.schedule_draw.as_ref().unwrap(), &config).unwrap();
        for _ in 0..2 {
            let _: u64 = reference.fauna().random_range(0..=slack);
        }
        assert_eq!(
            rngs.words_drawn(RngStream::Fauna),
            reference.words_drawn(RngStream::Fauna)
        );
    }
}
