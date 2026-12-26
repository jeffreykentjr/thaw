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

fn previous_mission(id: &str, level: Difficulty) -> Option<&'static campaign::Chapter> {
    use campaign::{CHAPTERS, Chapter};
    use std::sync::LazyLock;

    // Only the files that changed since 0.2.0. The fingerprint must match
    // the entire chapter, including its difficulty and shift schedules.
    static NIGHT: LazyLock<Chapter> = LazyLock::new(|| Chapter {
        config: include_str!("previous/night_shift.toml"),
        calm: Some(include_str!("previous/night_shift.calm.toml")),
        hard: Some(include_str!("previous/night_shift.hard.toml")),
        ..*CHAPTERS.iter().find(|c| c.id == "night_shift").unwrap()
    });
    static BASIN: LazyLock<Chapter> = LazyLock::new(|| Chapter {
        config: include_str!("previous/basin_breathes.toml"),
        calm: Some(include_str!("previous/basin_breathes.calm.toml")),
        hard: Some(include_str!("previous/basin_breathes.hard.toml")),
        ..*CHAPTERS.iter().find(|c| c.id == "basin_breathes").unwrap()
    });
    static REPORTS: LazyLock<Chapter> = LazyLock::new(|| Chapter {
        config: include_str!("previous/conflicting_reports.toml"),
        calm: Some(include_str!("previous/conflicting_reports.calm.toml")),
        ..*CHAPTERS
            .iter()
            .find(|c| c.id == "conflicting_reports")
            .unwrap()
    });
    match (id, level) {
        ("night_shift", _) => Some(&NIGHT),
        ("basin_breathes", _) => Some(&BASIN),
        ("conflicting_reports", _) => Some(&REPORTS),
        _ => None,
    }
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
        let prior = previous_mission(&shift.mission, config.level()).ok_or(CHANGED)?;
        if saved != prior.fingerprint(config.level()) {
            return Err(CHANGED.into());
        }
        config.restored = Some(prior);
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
        for (id, level) in [
            ("night_shift", Difficulty::Hard),
            ("night_shift", Difficulty::Calm),
            ("night_shift", Difficulty::Standard),
            ("basin_breathes", Difficulty::Hard),
            ("basin_breathes", Difficulty::Calm),
            ("basin_breathes", Difficulty::Standard),
            ("conflicting_reports", Difficulty::Standard),
            ("conflicting_reports", Difficulty::Calm),
            ("conflicting_reports", Difficulty::Hard),
        ] {
            let mut config = Campaign {
                difficulty: level,
                ..Campaign::default()
            };
            assert!(config.select(id));
            let current = config.mission().fingerprint(level);
            assert_eq!(config.second_reading(), id == "conflicting_reports");
            config.restored = previous_mission(id, level);
            let expected = config.mission().fingerprint(level);
            assert_ne!(current, expected);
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
