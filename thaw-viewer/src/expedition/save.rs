//! One offline save slot. Only accepted player commands are persisted.
//! Replaying through Host rebuilds the crew's orders, radio and map memory.
use super::{
    Campaign, Host, LinkQueue,
    campaign::{self, Difficulty},
};
use serde::{Deserialize, Serialize};
use std::{
    fs::{self, File},
    io::{Read, Write},
    path::{Path, PathBuf},
};
use thaw_protocol::{SeatCommand, SeatOrder};

// Bump this when controller changes invalidate earlier playthroughs. Mission
// changes are caught by the fingerprint. Older versions replay under the crew
// policy they were played with. Version 6 added the research choice, the
// treat order and a load count on supply orders, which older builds cannot
// replay.
const VERSION: u32 = 6;
const MAX_BYTES: usize = 4 * 1024 * 1024;
const MAX_COMMANDS: usize = 32_768;
const INVALID: &str = "This saved shift no longer matches the expedition.";
const CHANGED: &str =
    "This mission has changed since you saved. Start it again to play the new version.";
const TOO_LARGE: &str = "This shift exceeds the save limit.";

/// Missions as they were when saves began to carry a fingerprint. A save
/// without one resumes only while its mission is still this text. Never update
/// an entry: a changed mission is what it's there to catch.
const UNMARKED: &[(&str, &str)] = &[
    ("first_supply", "ed610ea367910bb2"),
    ("changing_habitat", "b9b0d9279f22e607"),
    ("living_colony", "845b1c8d223d5820"),
    ("field_emergency", "734e69581b0a1aba"),
    ("research_fieldwork", "8c8826462bd9197c"),
    ("reconnect_expedition", "3a7f13a66f120f13"),
    ("conflicting_reports", "0a84bd03be721d83"),
    ("far_shore", "8b90bfdac1235055"),
    ("flood_recovery_714", "3cf38660ceb0f954"),
    ("flood_recovery_733", "b238f23731751704"),
    ("station_receipts_654", "4d9ccee4fa3cb354"),
    ("station_receipts_693", "17f202a7cb8becae"),
];

#[derive(Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Input {
    tick: u64,
    scientist: u32,
    command: SeatCommand,
}

#[derive(Default)]
pub(super) struct Journal {
    inputs: Vec<Input>,
    /// A replay reads only the accepted inputs from the completed shift.
    playback: Option<std::collections::VecDeque<Input>>,
    // Only a resumed shift may retire its own slot. A fresh shift can finish
    // without erasing an earlier game, even on the same mission.
    original: Option<Vec<u8>>,
}

impl Journal {
    pub(super) fn watching(&self) -> bool {
        self.playback.is_some()
    }

    pub(super) fn record(&mut self, tick: u64, scientist: u32, command: &SeatCommand) {
        // Keep one excess entry as an overflow signal. Never save a prefix.
        if self.inputs.len() <= MAX_COMMANDS {
            self.inputs.push(Input {
                tick,
                scientist,
                command: command.clone(),
            });
        }
    }
}

/// Rebuild the shift on its original difficulty, mission variant and crew
/// rules. A replay never inherits the resumed save slot.
pub(super) fn watch(finished: &Host, generation: u64, link: LinkQueue) -> Result<Host, String> {
    if finished.game.outcome().is_none() || finished.journal.inputs.len() > MAX_COMMANDS {
        return Err("No complete shift to watch.".into());
    }
    let mut host = Host::new(finished.config.clone(), generation, link)?;
    host.rules = finished.rules;
    if let Some(number) = finished.report_shift {
        host.deal_reports(number)?;
    }
    host.journal.playback = Some(finished.journal.inputs.clone().into());
    play_inputs(&mut host)?;
    if !host.playing {
        return Err(INVALID.into());
    }
    Ok(host)
}

/// Commands land before the step from their recorded tick to the next.
/// Run this for every simulation tick, including each fast-forward step.
pub(super) fn play_inputs(host: &mut Host) -> Result<(), String> {
    let tick = host.game.tick();
    while let Some(row) = host
        .journal
        .playback
        .as_mut()
        .and_then(|queue| queue.pop_front_if(|row| row.tick <= tick))
    {
        if row.tick != tick || row.scientist != host.selected {
            return Err(INVALID.into());
        }
        let mut command = row.command;
        command.turn_id = host.turn;
        host.accept(&command).map_err(|_| INVALID)?;
        if command.tool == "send_message" {
            host.sends.push(super::Sent {
                scientist: row.scientist,
                tick: None,
                command,
            });
        }
    }
    Ok(())
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Shift {
    version: u32,
    mission: String,
    #[serde(default)]
    fingerprint: Option<String>,
    companions: bool,
    // Shifts from before difficulty.
    #[serde(default, skip_serializing)]
    slow: bool,
    #[serde(default)]
    difficulty: Option<Difficulty>,
    // Versions 2 and 3 marked a resumed version 1 shift this way.
    #[serde(default, skip_serializing)]
    classic: bool,
    #[serde(default)]
    rules: Option<u32>,
    #[serde(default)]
    guided: bool,
    #[serde(default)]
    night: usize,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    report_shift: Option<u64>,
    granted: usize,
    selected: u32,
    tick: u64,
    // Preserve the fractional tick exactly across JSON round trips.
    due_bits: u64,
    orders: Vec<SeatOrder>,
    inputs: Vec<Input>,
}

fn orders(host: &Host) -> Vec<SeatOrder> {
    host.orders[..host.granted]
        .iter()
        .enumerate()
        .filter_map(|(k, o)| o.as_ref().map(|o| o.status(k as u32)))
        .collect()
}

fn encode(host: &Host) -> Result<Vec<u8>, String> {
    if host.journal.watching() || !host.playing || host.game.outcome().is_some() {
        return Err("Start a shift before saving.".into());
    }
    if host.journal.inputs.len() > MAX_COMMANDS {
        return Err(TOO_LARGE.into());
    }
    let bytes = serde_json::to_vec(&Shift {
        version: VERSION,
        mission: host.config.mission().id.into(),
        fingerprint: Some(host.config.mission().fingerprint(host.config.level())),
        companions: host.config.companions,
        slow: false,
        difficulty: Some(host.config.level()),
        classic: false,
        rules: Some(host.rules),
        guided: host.config.guided,
        night: host.config.night,
        report_shift: host.report_shift,
        granted: host.granted,
        selected: host.selected,
        tick: host.game.tick(),
        due_bits: host.due.to_bits(),
        orders: orders(host),
        inputs: host.journal.inputs.clone(),
    })
    .map_err(|e| e.to_string())?;
    if bytes.len() > MAX_BYTES {
        return Err(TOO_LARGE.into());
    }
    Ok(bytes)
}

/// Every edition of a mission that an earlier release shipped and this one
/// changed. Add a row when a shipped mission file changes and never edit one:
/// saved shifts replay on the text they were played on. A mission may have
/// several. The files directly under `previous` are from 0.2.0.
fn editions() -> &'static [campaign::Chapter] {
    use campaign::{CHALLENGES, CHAPTERS, Chapter};
    use std::sync::LazyLock;

    fn now(id: &str) -> Chapter {
        *CHAPTERS
            .iter()
            .chain(CHALLENGES.iter().copied().flatten())
            .find(|c| c.id == id)
            .unwrap()
    }
    macro_rules! edition {
        ($folder:literal, $id:literal) => {
            Chapter {
                config: include_str!(concat!($folder, $id, ".toml")),
                calm: Some(include_str!(concat!($folder, $id, ".calm.toml"))),
                hard: Some(include_str!(concat!($folder, $id, ".hard.toml"))),
                ..now($id)
            }
        };
    }
    static EDITIONS: LazyLock<Vec<Chapter>> = LazyLock::new(|| {
        vec![
            edition!("previous/", "night_shift"),
            edition!("previous/", "basin_breathes"),
            // Its Hard file is the same today.
            Chapter {
                config: include_str!("previous/conflicting_reports.toml"),
                calm: Some(include_str!("previous/conflicting_reports.calm.toml")),
                ..now("conflicting_reports")
            },
            // The same in 0.2.0 and 0.3.0.
            edition!("previous/", "station_receipts_654"),
            edition!("previous/", "station_receipts_693"),
            edition!("previous/", "station_receipts_681"),
            edition!("previous/0.3.0/", "cut_road"),
            edition!("previous/0.3.0/", "three_signals"),
            edition!("previous/0.3.0/", "send_home"),
            edition!("previous/0.3.0/", "long_watch_412"),
        ]
    });
    &EDITIONS
}

#[cfg(test)]
pub(super) fn previous(id: &str) -> Option<&'static campaign::Chapter> {
    editions().iter().rfind(|c| c.id == id)
}

/// The edition a shift was saved on. The fingerprint covers the whole chapter,
/// including its difficulty and shift schedules.
fn edition<'a>(
    editions: &'a [campaign::Chapter],
    id: &str,
    level: Difficulty,
    saved: &str,
) -> Option<&'a campaign::Chapter> {
    editions
        .iter()
        .find(|c| c.id == id && c.fingerprint(level) == saved)
}

fn restore(
    bytes: Vec<u8>,
    current: &Campaign,
    generation: u64,
    link: LinkQueue,
) -> Result<Host, String> {
    if bytes.len() > MAX_BYTES {
        return Err(TOO_LARGE.into());
    }
    let data: serde_json::Value = serde_json::from_slice(&bytes)
        .map_err(|_| "This save is incomplete or damaged. The file is unchanged.")?;
    if data["version"].as_u64().is_some_and(|v| v > VERSION as u64) {
        return Err("A newer build saved this shift. Open it in that build or later.".into());
    }
    let shift: Shift = serde_json::from_value(data).map_err(|_| INVALID)?;
    if !(1..=VERSION).contains(&shift.version) {
        return Err("This shift needs an older version of Thaw.".into());
    }
    let due = f64::from_bits(shift.due_bits);
    if !(0.0..1.0).contains(&due) || shift.inputs.len() > MAX_COMMANDS {
        return Err(INVALID.into());
    }
    let mut config = Campaign {
        companions: shift.companions,
        difficulty: shift
            .difficulty
            .unwrap_or_else(|| Difficulty::from_slow(shift.slow)),
        guided: shift.guided,
        night: shift.night,
        ..current.clone()
    };
    let rules = match (shift.version, shift.classic, shift.rules) {
        (1, ..) | (2 | 3, true, _) => 1,
        (2 | 3, ..) => super::crew::COUNTED,
        (_, _, Some(rules)) if (1..=super::crew::RULES).contains(&rules) => rules,
        _ => return Err(INVALID.into()),
    };
    if !config.select(&shift.mission) || (rules == 1 && config.challenge.is_some()) {
        return Err("This saved mission is missing from this build. The file is unchanged.".into());
    }
    let saved = shift.fingerprint.as_deref().or_else(|| {
        let entry = UNMARKED.iter().find(|(id, _)| *id == shift.mission)?;
        Some(entry.1)
    });
    let saved = saved.ok_or(CHANGED)?;
    if saved != config.mission().fingerprint(config.level()) {
        let prior = edition(editions(), &shift.mission, config.level(), saved);
        config.restored = Some(prior.ok_or(CHANGED)?);
    }
    // Keep all replay traffic, including selection changes, off the live link.
    let mut host = Host::new(config, generation, LinkQueue::default())?;
    host.rules = rules;
    if host.config.kind() == "conflicting_reports" {
        host.deal_reports(shift.report_shift.ok_or(INVALID)?)?;
    } else if shift.report_shift.is_some() {
        return Err(INVALID.into());
    }
    if shift.granted != host.granted
        || shift.tick < host.game.tick()
        || shift.tick > host.episode.max_ticks.ok_or(INVALID)?
    {
        return Err(INVALID.into());
    }
    let mut input = shift.inputs.into_iter().peekable();
    loop {
        let tick = host.game.tick();
        if host.game.outcome().is_some() {
            return Err(INVALID.into());
        }
        // A command decided on tick N affects the step to N+1. Include inputs
        // queued at the save tick even if the clock has not advanced yet.
        while let Some(mut row) = input.next_if(|r| r.tick == tick) {
            if row.scientist != host.selected {
                return Err(INVALID.into());
            }
            row.command.turn_id = host.turn;
            host.accept(&row.command).map_err(|_| INVALID)?;
            host.link.drain();
        }
        if !host.playing
            || input
                .peek()
                .is_some_and(|r| r.tick < tick || r.tick > shift.tick)
        {
            return Err(INVALID.into());
        }
        if tick == shift.tick {
            break;
        }
        host.advance()?;
    }
    if host.selected != shift.selected || orders(&host) != shift.orders {
        return Err(INVALID.into());
    }
    // Consume historical effects once so the new desk doesn't play the
    // entire shift's audio and animation cues on its first frame.
    host.publish();
    host.seq = 0;
    host.turn = 0;
    host.link = link;
    host.due = due;
    host.journal.original = Some(bytes);
    Ok(host)
}

fn path() -> Result<PathBuf, String> {
    campaign::profile()
        .map(|p| p.with_file_name("shift.json"))
        .ok_or_else(|| "Could not find the expedition save folder.".into())
}

pub(super) fn exists() -> bool {
    path().is_ok_and(|p| p.is_file())
}

fn read(path: &Path) -> Result<Vec<u8>, String> {
    let meta = fs::symlink_metadata(path).map_err(|e| e.to_string())?;
    if !meta.is_file() || meta.len() > MAX_BYTES as u64 {
        return Err(INVALID.into());
    }
    let mut bytes = Vec::new();
    File::open(path)
        .and_then(|file| file.take(MAX_BYTES as u64 + 1).read_to_end(&mut bytes))
        .map_err(|e| e.to_string())?;
    Ok(bytes)
}

pub(super) fn resume(current: &Campaign, generation: u64, link: LinkQueue) -> Result<Host, String> {
    restore(read(&path()?)?, current, generation, link)
}

fn write_slot(path: &Path, host: &Host) -> Result<(), String> {
    let bytes = encode(host)?;
    fs::create_dir_all(path.parent().ok_or(INVALID)?).map_err(|e| e.to_string())?;
    let tmp = path.with_extension(format!("{}.tmp", std::process::id()));
    let mut file = File::create_new(&tmp).map_err(|e| e.to_string())?;
    let result = file.write_all(&bytes).and_then(|_| file.sync_all());
    drop(file);
    if let Err(e) = result.and_then(|_| fs::rename(&tmp, path)) {
        let _ = fs::remove_file(tmp);
        return Err(e.to_string());
    }
    Ok(())
}

pub(super) fn write(host: &Host) -> Result<(), String> {
    write_slot(&path()?, host)
}

fn clear_matching(path: &Path, original: &[u8]) -> Result<(), String> {
    if path.try_exists().map_err(|e| e.to_string())? && read(path)? == original {
        fs::remove_file(path).map_err(|e| e.to_string())?;
    }
    Ok(())
}

pub(super) fn clear_if_resumed(host: &Host) -> Result<(), String> {
    if let Some(original) = &host.journal.original {
        clear_matching(&path()?, original)?;
    }
    Ok(())
}

#[cfg(test)]
pub(super) fn check_checkpoint(host: &Host) -> Vec<u8> {
    let bytes = encode(host).unwrap();
    let resumed = restore(bytes.clone(), &Campaign::default(), 2, LinkQueue::default()).unwrap();
    assert_eq!(host.config.mission().id, resumed.config.mission().id);
    tests::same_state(host, &resumed);
    bytes
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::{Value, json};
    use thaw_protocol::{SeatClientMessage, SeatInterrupt};

    fn command(host: &mut Host, tool: &str, arguments: Value) {
        host.accept(&SeatCommand {
            turn_id: host.turn,
            tool: tool.into(),
            arguments,
            source: "key".into(),
        })
        .unwrap();
    }

    fn start(companions: bool) -> Host {
        let mut config = Campaign {
            companions,
            difficulty: Difficulty::Standard,
            ..Campaign::default()
        };
        assert!(config.select("far_shore"));
        let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
        command(&mut host, "start_game", json!({}));
        host
    }

    pub(super) fn same_state(a: &Host, b: &Host) {
        assert_eq!(a.game.tick(), b.game.tick());
        assert_eq!(a.selected, b.selected);
        assert_eq!(a.granted, b.granted);
        assert_eq!(a.record, b.record);
        assert_eq!(a.due.to_bits(), b.due.to_bits());
        assert_eq!(json!(a.pending), json!(b.pending));
        // In the test only, compare every scientist, including companions.
        assert_eq!(json!(a.game.observations()), json!(b.game.observations()));
        let phases = |h: &Host| {
            h.orders
                .iter()
                .enumerate()
                .map(|(k, o)| o.as_ref().map(|o| o.status(k as u32)))
                .collect::<Vec<_>>()
        };
        assert_eq!(phases(a), phases(b));
    }

    #[test]
    fn watching_plays_every_command_on_its_tick_and_refuses_live_input() {
        let mut live = start(false);
        command(
            &mut live,
            "standing_order",
            json!({"kind":"supply_trip","lane":"thermal"}),
        );
        for _ in 0..3 {
            live.advance().unwrap();
        }
        command(&mut live, "select_scientist", json!({"scientist":2}));
        command(&mut live, "standing_order", json!({"kind":"maintain"}));
        command(&mut live, "cancel_order", json!({}));
        live.advance().unwrap();
        assert!(watch(&live, 2, LinkQueue::default()).is_err());

        let mut replay = Host::new(live.config.clone(), 2, LinkQueue::default()).unwrap();
        replay.journal.playback = Some(live.journal.inputs.clone().into());
        play_inputs(&mut replay).unwrap();
        assert!(replay.playing);
        assert!(encode(&replay).is_err());
        assert!(!replay.request(SeatClientMessage::Interrupt(SeatInterrupt {})));
        replay.due = 4.;
        replay.advance_due(false).unwrap();
        same_state(&live, &replay);
        assert!(replay.journal.playback.unwrap().is_empty());
    }

    #[test]
    #[ignore = "offline full shift playback"]
    fn watch_a_completed_shift_twice_without_inheriting_a_save_slot() {
        let mut c = Campaign::default();
        assert!(c.select("field_emergency"));
        let mut host = Host::new(c, 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        host.advance().unwrap();
        command(
            &mut host,
            "standing_order",
            json!({"kind":"supply_trip","lane":"thermal"}),
        );
        let bytes = encode(&host).unwrap();
        let mut live = restore(bytes, &host.config, 2, LinkQueue::default()).unwrap();
        while live.game.outcome().is_none() {
            live.advance().unwrap();
        }
        for generation in 3..=4 {
            let mut replay = watch(&live, generation, LinkQueue::default()).unwrap();
            assert!(replay.journal.original.is_none());
            assert_eq!(live.config.night, replay.config.night);
            while replay.game.outcome().is_none() {
                replay.advance().unwrap();
            }
            same_state(&live, &replay);
            assert_eq!(
                live.game.outcome().unwrap().outcome,
                replay.game.outcome().unwrap().outcome
            );
            live = replay;
        }
    }

    #[test]
    fn same_tick_selection_orders_interrupt_and_queued_action_survive_two_resumes() {
        let mut host = start(false);
        command(
            &mut host,
            "standing_order",
            json!({"kind":"supply_trip","lane":"thermal"}),
        );
        host.advance().unwrap();
        host.publish();
        host.due = 0.12345678901234567;
        command(&mut host, "select_scientist", json!({"scientist":2}));
        command(&mut host, "standing_order", json!({"kind":"maintain"}));
        host.request(SeatClientMessage::Interrupt(SeatInterrupt {}));
        command(&mut host, "select_scientist", json!({"scientist":1}));
        command(&mut host, "move_to", json!({"target_zone":107}));
        let current = Campaign {
            chapter: 3,
            completed: vec!["far_shore".into()],
            ..Campaign::default()
        };
        let mut resumed =
            restore(encode(&host).unwrap(), &current, 2, LinkQueue::default()).unwrap();
        assert_eq!(resumed.config.completed, current.completed);
        assert_eq!(resumed.config.mission().id, host.config.mission().id);
        assert!(!resumed.config.companions && resumed.config.level() == Difficulty::Standard);
        assert!(resumed.link.drain().is_empty());
        same_state(&host, &resumed);
        for h in [&mut host, &mut resumed] {
            h.advance().unwrap();
            command(h, "select_scientist", json!({"scientist":3}));
        }
        let again = restore(encode(&resumed).unwrap(), &current, 3, LinkQueue::default()).unwrap();
        same_state(&host, &again);
    }

    #[test]
    fn saved_shifts_keep_their_original_targets_and_treatment_rules() {
        // An edition can share a difficulty with the current mission, which
        // then needs no lookup.
        let same = [
            ("cut_road", Difficulty::Standard),
            ("three_signals", Difficulty::Standard),
            ("three_signals", Difficulty::Calm),
        ];
        let mut checked = Vec::new();
        for (id, level) in editions()
            .iter()
            .flat_map(|c| Difficulty::ALL.map(|level| (c.id, level)))
            .filter(|row| !same.contains(row))
        {
            checked.push(id);
            let mut config = Campaign {
                difficulty: level,
                ..Campaign::default()
            };
            assert!(config.select(id));
            let current = config.mission().fingerprint(level);
            assert_eq!(config.second_reading(), id == "conflicting_reports");
            config.restored = editions()
                .iter()
                .find(|c| c.id == id && c.fingerprint(level) != current);
            let expected = config.mission().fingerprint(level);
            assert_ne!(current, expected, "{id} {level:?}");
            let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
            if id == "conflicting_reports" {
                host.deal_reports(5).unwrap();
            }
            host.start_shift().unwrap();
            for generation in 2..=3 {
                host.advance().unwrap();
                let next = restore(
                    encode(&host).unwrap(),
                    &Campaign::default(),
                    generation,
                    LinkQueue::default(),
                )
                .unwrap();
                same_state(&host, &next);
                assert_eq!(next.config.mission().fingerprint(level), expected);
                assert!(!next.config.second_reading());
                assert_eq!(next.report_shift, host.report_shift);
                host = next;
            }
            let mut profile = host.config;
            assert!(profile.select(id));
            assert_eq!(profile.mission().fingerprint(level), current);
        }
        assert_eq!(checked.len(), editions().len() * 3 - same.len());
    }

    /// The long watch changed after 0.3.0. A watch resumed from before then
    /// keeps its own best and leaves today's alone.
    #[test]
    fn a_resumed_older_watch_leaves_the_current_best_alone() {
        let mut config = Campaign {
            difficulty: Difficulty::Hard,
            ..Campaign::default()
        };
        assert!(config.select("long_watch_412"));
        config.restored = editions().iter().find(|c| c.id == "long_watch_412");
        let mut old = Host::new(config, 1, LinkQueue::default()).unwrap();
        old.start_shift().unwrap();
        old.advance().unwrap();
        let profile = Campaign::default();
        let mut old = restore(encode(&old).unwrap(), &profile, 2, LinkQueue::default()).unwrap();
        let mut settings = Campaign {
            restored: None,
            ..old.config.clone()
        };
        assert!(!crate::expedition::keep_result(&mut settings, &old));
        while old.game.outcome().is_none() {
            old.advance().unwrap();
        }
        assert!(crate::expedition::keep_result(&mut settings, &old));
        assert!(settings.best().is_none());

        settings.keep_best(1);
        assert!(crate::expedition::keep_result(&mut settings, &old));
        assert_eq!(settings.best().unwrap().ticks, 1);
        settings.restored = old.config.restored;
        assert_eq!(settings.best().unwrap().ticks, old.game.tick());

        // A watch on today's settings still counts.
        settings.restored = None;
        let mut new = Host::new(settings.clone(), 3, LinkQueue::default()).unwrap();
        new.start_shift().unwrap();
        while new.game.outcome().is_none() {
            new.advance().unwrap();
        }
        assert!(crate::expedition::keep_result(&mut settings, &new));
        assert_eq!(settings.best().unwrap().ticks, new.game.tick());
    }

    /// Calm, Standard and Hard, from the files tagged game-0.2.0 and game-0.3.0.
    const RELEASED: &[(&str, &str, &str, &str)] = &[
        (
            "blight_527",
            "5f9c4f5c7c384a70",
            "b19a967c18bb2c8b",
            "8fc7e98ee64484b2",
        ),
        (
            "flood_recovery_714",
            "008bfc323168c823",
            "655e3139501c8c38",
            "09e93b549a5c5e95",
        ),
        (
            "flood_recovery_733",
            "8b97baa22db833d5",
            "d1c94496f368737a",
            "40614b934c8c514b",
        ),
        (
            "long_watch_412",
            "d61718ac1c6024ab",
            "c57c5d719f0a3bca",
            "15227fb82c5d0ef3",
        ),
        (
            "station_receipts_654",
            "1e3a9086d748c061",
            "7ddecf84e4c20fa0",
            "51af71854c7963d3",
        ),
        (
            "station_receipts_681",
            "4878a131cf54c2be",
            "88c7c41e9ce45a3b",
            "e212fe65f1afe2d2",
        ),
        (
            "station_receipts_693",
            "c4eb9d6896d65121",
            "5ce1d4c47d90f520",
            "1ea7d50f96340c53",
        ),
        (
            "basin_breathes",
            "bdcfe8d9f1f89076",
            "8c5ad48a1e8fe3f2",
            "d3f36d9785c2f444",
        ),
        (
            "changing_habitat",
            "8e7ca7568ee43156",
            "8c8440d87ace2229",
            "96f205a5b618fe70",
        ),
        (
            "conflicting_reports",
            "524e5cbf03bf8465",
            "c57b9e0edaf2b1ad",
            "715883fd6491be0b",
        ),
        (
            "cut_road",
            "025be758c949f74a",
            "de2a340c46e620c9",
            "7fa57a794ebf5ced",
        ),
        (
            "far_shore",
            "242ac8a6541773c6",
            "48e062ad848b8c67",
            "e91f8eacdafb6d55",
        ),
        (
            "field_emergency",
            "b084166dd0ce5ddd",
            "701653a5ca1c7f32",
            "e2a91694511569a6",
        ),
        (
            "first_supply",
            "0b6e6ab637d9585c",
            "d9093abfc5785b3d",
            "966195f250d82921",
        ),
        (
            "living_colony",
            "3bb13e1636c25e42",
            "7d9a442a2d75ca0e",
            "b26ab53a726b61b2",
        ),
        (
            "night_shift",
            "aad694fab28bbfd3",
            "6709631fe7b0379d",
            "0fa1f3479be800a5",
        ),
        (
            "one_more_reading",
            "09794015c5540d8c",
            "ac931de6af159e9d",
            "54900cbca9e1cf8a",
        ),
        (
            "reconnect_expedition",
            "4ea6505bb757f0bd",
            "8f2cb43c3ca92415",
            "fece8fc755a905ad",
        ),
        (
            "research_fieldwork",
            "5a713d1622d0d68a",
            "ede064d6d3f706b3",
            "df18fff86f9e8f31",
        ),
        (
            "send_home",
            "83d341c289e5fa40",
            "c932f6ee2d7bb6d0",
            "7f7adbf02ade8dcb",
        ),
        (
            "three_signals",
            "29196d2c3e034b76",
            "d5e31266bcf3b670",
            "c52e42a27dcb0f6a",
        ),
        (
            "aftershock_919",
            "79b6397f82c2cf24",
            "eeb010ed76b322b2",
            "8c1db9dc945a2f42",
        ),
        (
            "cold_chain_806",
            "c0a7fe0a5df652e5",
            "5c5177da7b74ad43",
            "7bc1678d6fdb8256",
        ),
        (
            "seed_reserve_913",
            "a13f8d18e21f3666",
            "7899652b8589be42",
            "fd57f305230730fc",
        ),
        (
            "basin_breathes",
            "68dee91a5f5d2d01",
            "2dec2c665a00f0f7",
            "69bd57e475e3d727",
        ),
        (
            "conflicting_reports",
            "b9aacaac6632ec8c",
            "0930b25837b9976d",
            "3394acb2ec8599cb",
        ),
        (
            "night_shift",
            "eb1bd0e9a9307e4c",
            "b0d9bdb5266fc15e",
            "71e211d4829c6a2f",
        ),
    ];

    /// Fingerprints from the two releases, so an edited copy can't go unseen.
    #[test]
    fn shifts_saved_in_0_2_0_and_0_3_0_still_find_their_mission() {
        for (id, calm, standard, hard) in RELEASED {
            for (level, saved) in Difficulty::ALL.into_iter().zip([calm, standard, hard]) {
                let now = campaign::CHAPTERS
                    .iter()
                    .chain(campaign::CHALLENGES.iter().copied().flatten())
                    .any(|c| c.id == *id && c.fingerprint(level) == *saved);
                assert!(
                    now || edition(editions(), id, level, saved).is_some(),
                    "{id} {level:?} {saved}"
                );
            }
        }
        assert!(edition(editions(), "cut_road", Difficulty::Hard, "0000000000000000").is_none());
    }

    #[test]
    fn a_mission_can_have_several_earlier_editions() {
        let id = "night_shift";
        let level = Difficulty::Standard;
        let first = *editions().iter().find(|c| c.id == id).unwrap();
        let second = campaign::Chapter {
            config: "seed = 2",
            ..first
        };
        let kept = [first, second];
        for chapter in &kept {
            let saved = chapter.fingerprint(level);
            let found = edition(&kept, id, level, &saved).unwrap();
            assert_eq!(found.config, chapter.config);
        }
        assert!(edition(&kept, "cut_road", level, &second.fingerprint(level)).is_none());
    }

    /// The season clock reads the calendar in the current file, so an older
    /// watch needs the same one.
    #[test]
    fn earlier_watches_keep_the_same_calendar() {
        let calendar = |c: &campaign::Chapter| {
            let config: toml::Table = c.config.parse().unwrap();
            config["world_seasons"].clone()
        };
        let mut now = Campaign::default();
        assert!(now.select("long_watch_412"));
        for old in editions().iter().filter(|c| c.id == "long_watch_412") {
            assert_eq!(calendar(old), calendar(now.mission()));
        }
    }

    #[test]
    fn the_ice_party_resumes_with_the_shared_destination() {
        let mut config = Campaign::default();
        assert!(config.select("send_home"));
        let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
        command(&mut host, "start_game", json!({}));
        command(
            &mut host,
            "standing_order",
            json!({
                "kind":"supply_trip", "lane":"ice", "loads":2, "fill":true,
                "crew_ice":true, "hold_above":35
            }),
        );
        for _ in 0..10 {
            host.advance().unwrap();
        }
        let resumed = restore(
            encode(&host).unwrap(),
            &host.config,
            2,
            LinkQueue::default(),
        )
        .unwrap();
        assert_eq!(resumed.record.destination, Some(35));
        same_state(&host, &resumed);
    }

    #[test]
    fn companions_resume_in_motion_without_doubling_the_first_report() {
        let mut host = start(true);
        for _ in 0..4 {
            host.advance().unwrap();
        }
        assert!(
            host.accept(&SeatCommand {
                turn_id: host.turn,
                tool: "select_scientist".into(),
                arguments: json!({"scientist":1}),
                source: "key".into(),
            })
            .is_err()
        );
        let mut resumed = restore(
            encode(&host).unwrap(),
            &host.config,
            2,
            LinkQueue::default(),
        )
        .unwrap();
        same_state(&host, &resumed);
        for _ in 0..3 {
            host.advance().unwrap();
            resumed.advance().unwrap();
            same_state(&host, &resumed);
        }
    }

    #[test]
    fn previous_version_uses_its_original_crew_and_routes_even_after_resaving() {
        let mut host = start(true);
        host.rules = 1;
        for _ in 0..7 {
            host.advance().unwrap();
        }
        let mut old: Value = serde_json::from_slice(&encode(&host).unwrap()).unwrap();
        old["version"] = json!(1);
        for k in ["rules", "guided"] {
            old.as_object_mut().unwrap().remove(k);
        }
        let mut bytes = serde_json::to_vec(&old).unwrap();
        for generation in 2..=3 {
            let resumed = restore(bytes, &host.config, generation, LinkQueue::default()).unwrap();
            assert_eq!(resumed.rules, 1);
            assert!(!resumed.config.guided);
            same_state(&host, &resumed);
            bytes = encode(&resumed).unwrap();
        }
    }

    #[test]
    fn versions_two_and_three_keep_companions_that_stop_at_the_goal() {
        let mut host = start(true);
        host.rules = super::super::crew::COUNTED;
        for _ in 0..7 {
            host.advance().unwrap();
        }
        let mut old: Value = serde_json::from_slice(&encode(&host).unwrap()).unwrap();
        old["classic"] = json!(false);
        old.as_object_mut().unwrap().remove("rules");
        let mut bytes = Vec::new();
        for version in [2, 3] {
            old["version"] = json!(version);
            bytes = serde_json::to_vec(&old).unwrap();
            for generation in 2..=3 {
                let resumed =
                    restore(bytes, &host.config, generation, LinkQueue::default()).unwrap();
                assert_eq!(resumed.rules, super::super::crew::COUNTED);
                same_state(&host, &resumed);
                bytes = encode(&resumed).unwrap();
            }
        }
        // A current save has to say which policy it was played under.
        let mut current: Value = serde_json::from_slice(&bytes).unwrap();
        for bad in [Value::Null, json!(0), json!(99)] {
            current["rules"] = bad;
            let bytes = serde_json::to_vec(&current).unwrap();
            assert!(restore(bytes, &host.config, 4, LinkQueue::default()).is_err());
        }
    }

    #[test]
    fn challenge_save_restores_the_case_even_after_switching_boards() {
        let mut config = Campaign::default();
        assert!(config.select("flood_recovery_733"));
        let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
        command(&mut host, "start_game", json!({}));
        host.advance().unwrap();
        let resumed = restore(
            encode(&host).unwrap(),
            &Campaign::default(),
            2,
            LinkQueue::default(),
        )
        .unwrap();
        same_state(&host, &resumed);
        assert_eq!(resumed.config.seed(), Some("733"));
        assert!(resumed.config.guided);
    }

    /// A shift of The other channel saved in 0.2.0 or 0.3.0 keeps its false
    /// calls, and nobody else starts to call in. A new one resumes with the
    /// same turn to call.
    #[test]
    fn the_other_channel_resumes_with_the_calls_it_was_played_with() {
        use crate::expedition::crew::{FILE_FIRST, RULES};
        for id in [
            "station_receipts_654",
            "station_receipts_693",
            "station_receipts_681",
        ] {
            for (rules, prior) in [(FILE_FIRST, previous(id)), (RULES, None)] {
                let mut config = Campaign {
                    difficulty: Difficulty::Standard,
                    ..Campaign::default()
                };
                assert!(config.select(id));
                config.restored = prior;
                let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
                host.rules = rules;
                command(&mut host, "start_game", json!({}));
                let order = json!({"kind":"supply_trip","lane":"thermal"});
                command(&mut host, "standing_order", order);
                let mut callers = std::collections::BTreeSet::new();
                let mut hear = |host: &Host| {
                    callers.extend(
                        (host.game.observations()[0].messages.iter())
                            .filter(|m| m.payload.to_string().contains("eviathan"))
                            .map(|m| m.sender),
                    )
                };
                // The second visit's call is on the air at the save.
                for _ in 0..330 {
                    host.advance().unwrap();
                    hear(&host);
                }
                let mut next = restore(
                    encode(&host).unwrap(),
                    &Campaign::default(),
                    2,
                    LinkQueue::default(),
                )
                .unwrap();
                assert_eq!(next.rules, rules);
                same_state(&host, &next);
                for _ in 0..400 {
                    host.advance().unwrap();
                    next.advance().unwrap();
                    hear(&next);
                }
                same_state(&host, &next);
                let honest = prior.is_none();
                let corrupted = id != "station_receipts_681";
                assert_eq!(
                    callers.len(),
                    if honest { 3 } else { usize::from(corrupted) },
                    "{id} {rules}"
                );
            }
        }
    }

    #[test]
    fn reports_resume_the_same_draw_without_recording_a_name_or_schedule() {
        let mut config = Campaign::default();
        assert!(config.select("conflicting_reports"));
        for number in [3, 4, 5] {
            let mut host = Host::new(config.clone(), 1, LinkQueue::default()).unwrap();
            host.deal_reports(number).unwrap();
            host.start_shift().unwrap();
            for _ in 0..1076 {
                host.advance().unwrap();
            }
            let bytes = encode(&host).unwrap();
            let mut data: Value = serde_json::from_slice(&bytes).unwrap();
            assert_eq!(data["report_shift"], number);
            for tell in ["schedule_draw", "dry_run", "onset", "affected", "victim"] {
                assert!(!data.to_string().contains(tell));
            }
            let restored = restore(bytes, &config, 2, LinkQueue::default()).unwrap();
            same_state(&host, &restored);
            assert_eq!(restored.report_shift, host.report_shift);
            data.as_object_mut().unwrap().remove("report_shift");
            assert!(
                restore(
                    serde_json::to_vec(&data).unwrap(),
                    &config,
                    2,
                    LinkQueue::default()
                )
                .is_err()
            );
        }
    }

    #[test]
    fn a_shift_resumes_on_the_night_it_was_played_on() {
        let mut config = Campaign::default();
        assert!(config.select("field_emergency"));
        config.night = 3;
        let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        // The fourth Calm night has a long first visit, still over Nansen.
        for _ in 0..700 {
            host.advance().unwrap();
        }
        let current = Campaign::default();
        let bytes = encode(&host).unwrap();
        let resumed = restore(bytes, &current, 2, LinkQueue::default()).unwrap();
        same_state(&host, &resumed);
        assert_eq!(resumed.config.night, 3);
    }

    #[test]
    fn a_shift_resumes_only_on_the_mission_text_it_was_played_on() {
        let host = start(true);
        let mut saved: Value = serde_json::from_slice(&encode(&host).unwrap()).unwrap();
        let resume = |data: &Value| {
            restore(
                serde_json::to_vec(data).unwrap(),
                &host.config,
                2,
                LinkQueue::default(),
            )
            .map(|_| ())
        };
        assert_eq!(resume(&saved), Ok(()));
        saved["fingerprint"] = json!("0000000000000000");
        assert_eq!(resume(&saved), Err(CHANGED.into()));
        // The old, unmarked Far shore had a smaller shipment.
        saved.as_object_mut().unwrap().remove("fingerprint");
        saved["version"] = json!(2);
        assert_eq!(resume(&saved), Err(CHANGED.into()));

        // The new flood timings and filter quota also changed this challenge.
        // A matching fingerprint works even with the older crew rules.
        let mut config = Campaign::default();
        assert!(config.select("flood_recovery_714"));
        let mut old = Host::new(config, 1, LinkQueue::default()).unwrap();
        command(&mut old, "start_game", json!({}));
        let mut challenge: Value = serde_json::from_slice(&encode(&old).unwrap()).unwrap();
        assert_eq!(resume(&challenge), Ok(()));
        challenge["version"] = json!(2);
        assert_eq!(resume(&challenge), Ok(()));
        challenge.as_object_mut().unwrap().remove("fingerprint");
        assert_eq!(resume(&challenge), Err(CHANGED.into()));
    }

    #[test]
    fn a_fingerprint_ignores_line_endings_and_nothing_else() {
        let print = |config| {
            campaign::Chapter {
                config,
                ..campaign::CHAPTERS[0]
            }
            .fingerprint(Difficulty::Standard)
        };
        assert_eq!(print("seed = 1\r\n"), print("seed = 1\n"));
        assert_ne!(print("seed = 1\n"), print("seed = 2\n"));
        assert_eq!(print(""), "cbf29ce484222325");
    }

    #[test]
    fn invalid_saves_cannot_lengthen_the_shift_or_change_crew_access() {
        let host = start(true);
        let saved: Value = serde_json::from_slice(&encode(&host).unwrap()).unwrap();
        let invalid = |data| restore(data, &host.config, 2, LinkQueue::default()).is_err();
        assert!(invalid(Vec::new()));
        assert!(invalid(vec![0; MAX_BYTES + 1]));
        for (key, value) in [
            ("version", json!(VERSION + 1)),
            ("tick", json!(u64::MAX)),
            ("due_bits", json!(f64::NAN.to_bits())),
            ("mission", json!("unknown")),
            ("companions", json!(false)),
            ("selected", json!(2)),
        ] {
            let mut bad = saved.clone();
            bad[key] = value;
            assert!(invalid(serde_json::to_vec(&bad).unwrap()), "{key}");
        }
        let mut bad = saved;
        bad["inputs"][0]["scientist"] = json!(1);
        assert!(invalid(serde_json::to_vec(&bad).unwrap()));
    }

    #[test]
    fn completing_an_older_shift_preserves_a_newer_save() {
        let path = std::env::temp_dir().join(format!("thaw-save-test-{}.json", std::process::id()));
        let mut host = start(true);
        write_slot(&path, &host).unwrap();
        let previous = read(&path).unwrap();
        host.advance().unwrap();
        write_slot(&path, &host).unwrap();
        clear_matching(&path, &previous).unwrap();
        let current = read(&path).unwrap();
        assert_eq!(current, encode(&host).unwrap());
        clear_matching(&path, &current).unwrap();
        assert!(!path.exists());
    }
}
