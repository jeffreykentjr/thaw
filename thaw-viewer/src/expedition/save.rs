//! One offline save slot. Only accepted player commands are persisted.
//! Replaying through Host rebuilds the crew's orders, radio and map memory.
use super::{Campaign, Host, LinkQueue, campaign};
use serde::{Deserialize, Serialize};
use std::{
    fs::{self, File},
    io::{Read, Write},
    path::{Path, PathBuf},
};
use thaw_protocol::{SeatCommand, SeatOrder};

// Bump this when mission or controller changes invalidate earlier playthroughs.
const VERSION: u32 = 2;
const MAX_BYTES: usize = 4 * 1024 * 1024;
const MAX_COMMANDS: usize = 32_768;
const INVALID: &str = "This saved shift no longer matches the expedition.";
const TOO_LARGE: &str = "This shift exceeds the save limit.";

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
    // Only a resumed shift may retire its own slot. A fresh shift can finish
    // without erasing an earlier game, even on the same mission.
    original: Option<Vec<u8>>,
}

impl Journal {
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

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Shift {
    version: u32,
    mission: String,
    companions: bool,
    slow: bool,
    #[serde(default)]
    classic: bool,
    #[serde(default)]
    guided: bool,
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
    if !host.playing || host.game.outcome().is_some() {
        return Err("Start a shift before saving.".into());
    }
    if host.journal.inputs.len() > MAX_COMMANDS {
        return Err(TOO_LARGE.into());
    }
    let bytes = serde_json::to_vec(&Shift {
        version: VERSION,
        mission: host.config.mission().id.into(),
        companions: host.config.companions,
        slow: host.config.slow,
        classic: host.classic,
        guided: host.config.guided,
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
        slow: shift.slow,
        guided: shift.guided,
        ..current.clone()
    };
    let classic = shift.version == 1 || shift.classic;
    if !config.select(&shift.mission) || (classic && config.challenge.is_some()) {
        return Err("This saved mission is missing from this build. The file is unchanged.".into());
    }
    // Keep all replay traffic, including selection changes, off the live link.
    let mut host = Host::new(config, generation, LinkQueue::default())?;
    host.classic = classic;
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
        let mut host = Host::new(
            Campaign {
                companions,
                slow: false,
                ..Campaign::default()
            },
            1,
            LinkQueue::default(),
        )
        .unwrap();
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
            completed: vec!["living_colony".into()],
            ..Campaign::default()
        };
        let mut resumed =
            restore(encode(&host).unwrap(), &current, 2, LinkQueue::default()).unwrap();
        assert_eq!(resumed.config.completed, current.completed);
        assert_eq!(resumed.config.chapter, 0);
        assert!(!resumed.config.companions && !resumed.config.slow);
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
        host.classic = true;
        for _ in 0..7 {
            host.advance().unwrap();
        }
        let mut old: Value = serde_json::from_slice(&encode(&host).unwrap()).unwrap();
        old["version"] = json!(1);
        for k in ["classic", "guided"] {
            old.as_object_mut().unwrap().remove(k);
        }
        let mut bytes = serde_json::to_vec(&old).unwrap();
        for generation in 2..=3 {
            let resumed = restore(bytes, &host.config, generation, LinkQueue::default()).unwrap();
            assert!(resumed.classic);
            assert!(!resumed.config.guided);
            same_state(&host, &resumed);
            bytes = encode(&resumed).unwrap();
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
