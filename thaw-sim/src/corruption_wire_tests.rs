//! Corruption and quarantine on the real schedule (P4 WP1,
//! `docs/reboot/p4_design.md` sections 4, 5 and 7), and the byte pins that
//! keep every corruption-off config as it was.
//!
//! Each test builds the app the binary builds (the `Wire` harness of the
//! fauna tests), sends actions over the real action socket and reads JSON
//! observations off the real observation socket.

use super::fauna_wire_tests::{Wire, fnv, load_config, zone_center};
use super::*;
use std::collections::BTreeMap;

use thaw_sim::config::EpisodeConfig;
use thaw_sim::ecs::components::*;
use thaw_sim::net::protocol::Observation;

// -- A small worker policy for the pins --

/// A deterministic worker for byte pins and program tests. On its turn
/// (every `every` ticks, staggered by id) each scientist deposits, else
/// processes, else carries goods home, else gathers, else walks to its
/// field zone (`field[id % len]`). It reads only its own observation.
pub(crate) fn worker_actions(
    config: &EpisodeConfig,
    observations: &BTreeMap<u32, Observation>,
    tick: u64,
    every: u64,
    field: &[u32],
) -> Vec<(u32, Action)> {
    let home = zone_center(config, config.outpost.zone_id);
    let mut actions = Vec::new();
    for (agent, obs) in observations {
        if !(tick + u64::from(*agent) * 7).is_multiple_of(every) {
            continue;
        }
        let me = obs.self_state.as_ref().expect("self state");
        let at_home =
            me.location.kind == "in_zone" && me.location.zone_id == Some(config.outpost.zone_id);
        let carrying = me.inventory.iter().any(|slot| slot.item_type.is_some());
        let options = &obs.available_actions;
        let action = if let Some(slot) = options
            .can_deposit
            .iter()
            .find(|d| d.target_id == 0)
            .and_then(|d| d.depositable_inventory_slots.first())
        {
            Some(Action::Deposit {
                target: 0,
                slot: *slot as usize,
            })
        } else if let Some((station, slot)) = options.can_process.first().and_then(|p| {
            p.processable_inventory_slots
                .first()
                .map(|s| (p.station_id, *s))
        }) {
            Some(Action::Process {
                input_slot: slot as usize,
                station,
                building_material: false,
                recipe_id: None,
            })
        } else if carrying && !at_home {
            Some(Action::Move { target: home })
        } else if carrying {
            None
        } else if let Some(node) = options.can_gather.first() {
            Some(Action::Gather {
                resource_node: node.node_id,
            })
        } else {
            let zone = field[*agent as usize % field.len()];
            Some(Action::Move {
                target: zone_center(config, zone),
            })
        };
        if let Some(action) = action {
            actions.push((*agent, action));
        }
    }
    actions
}

/// What a worker run leaves: every observation's JSON bytes (tick order,
/// then agent), the same observations re-encoded as positional
/// MessagePack, the spectator messages as named MessagePack (the first
/// header only, with its build fields blanked, as in the fauna pin), and
/// the successful deposits.
pub(crate) type WorkerRun = (Vec<Vec<u8>>, Vec<Vec<u8>>, Vec<Vec<u8>>, usize);

/// Run the worker on `config` for `ticks` ticks with the spectator stream
/// on.
pub(crate) fn worker_run(
    config: EpisodeConfig,
    ticks: u64,
    every: u64,
    field: &[u32],
) -> WorkerRun {
    use thaw_protocol::SpectatorMessage;
    let mut wire = Wire::new(config.clone());
    add_spectator_systems(
        &mut wire.app,
        spectator::SpectatorSink::new(None, false, 1, "test".into()),
    );
    wire.world().run_schedule(Update);
    let mut json = Vec::new();
    let mut msgpack = Vec::new();
    let mut deposits = 0;
    let mut last: BTreeMap<u32, Observation> = BTreeMap::new();
    while wire.tick_now() < ticks {
        let tick = wire.tick_now() + 1;
        let actions = if last.is_empty() {
            Vec::new()
        } else {
            worker_actions(&config, &last, tick, every, field)
        };
        let bytes = wire.observe_bytes(&actions);
        wire.world().run_schedule(Update);
        last.clear();
        for (agent, raw) in bytes {
            let obs: Observation = serde_json::from_slice(&raw).expect("observation decodes");
            let outcome = obs.last_action_outcome.as_ref().unwrap();
            if outcome.result == "success"
                && outcome.action_executed.action_type == "deposit"
                && outcome.outcome_tick == obs.tick
            {
                deposits += 1;
            }
            msgpack.push(rmp_serde::to_vec(&obs).expect("msgpack"));
            json.push(raw);
            last.insert(agent, obs);
        }
    }
    let mut seen_header = false;
    let spectator = wire
        .world()
        .resource::<spectator::SpectatorSink>()
        .captured
        .iter()
        .filter_map(|message| {
            let mut message = message.clone();
            if let SpectatorMessage::Header(header) = &mut message {
                if seen_header {
                    return None;
                }
                seen_header = true;
                header.protocol_version.clear();
                header.run_id.clear();
            }
            Some(message.to_msgpack())
        })
        .collect();
    (json, msgpack, spectator, deposits)
}

// -- Corruption off: observations and the spectator stream keep their bytes --

/// The pinned runs: a full-vision three-scientist economy and a fogged
/// two-scientist one, each long enough for several gather, process and
/// deposit trips.
fn pinned_runs() -> Vec<(&'static str, u64, u64, u64, u64)> {
    let mut hashes = Vec::new();
    for (name, ticks, field) in [
        ("scalem3_1x", 2400u64, &[2u32, 1, 3][..]),
        ("fog_r60_1x", 1800, &[2, 3][..]),
    ] {
        let (json, msgpack, spectator, deposits) = worker_run(load_config(name), ticks, 20, field);
        assert!(deposits >= 3, "{name}: only {deposits} deposits");
        hashes.push((
            name,
            fnv(&json),
            fnv(&msgpack),
            fnv(&spectator),
            deposits as u64,
        ));
    }
    hashes
}

/// Recorded on `ea1a2e69`, the build before P4 WP1. On a config with no
/// corruption schedule every observation byte (JSON and positional
/// MessagePack) and every spectator byte stays as it was.
#[test]
fn corruption_off_bytes_match_the_build_before_p4() {
    let hashes = pinned_runs();
    let expected: Vec<(&str, u64, u64, u64, u64)> = vec![
        (
            "scalem3_1x",
            4_161_673_429_223_488_128,
            16_425_250_902_836_822_282,
            243_062_504_259_956_125,
            12,
        ),
        (
            "fog_r60_1x",
            329_799_286_773_484_284,
            16_119_423_362_492_011_321,
            9_927_610_962_988_612_422,
            7,
        ),
    ];
    assert_eq!(hashes, expected);
}

// -- The schedule and what a member tells its scientists (WP1a) --

use thaw_sim::config::CorruptionScheduleDraw;
use thaw_sim::corruption_program::CorruptionProgram;

/// `scalem3_1x` with one onset drawn per seed over all three scientists in
/// `[3000, 9000]`: the A3a member, or its null twin with `dry_run`.
pub(crate) fn member_config(dry_run: bool) -> EpisodeConfig {
    let mut config = load_config("scalem3_1x");
    config.corruption.schedule_draw = Some(CorruptionScheduleDraw {
        count: 1,
        agents: vec![0, 1, 2],
        window: [3000, 9000],
        dry_run,
    });
    config
}

/// The worker's actions on `config`, keyed by the tick they land on, as a
/// script the snapshot tests can replay.
pub(crate) fn worker_script(
    config: EpisodeConfig,
    ticks: u64,
    every: u64,
    field: &[u32],
) -> BTreeMap<u64, Vec<(u32, Action)>> {
    let mut wire = Wire::new(config.clone());
    let mut script = BTreeMap::new();
    let mut last: BTreeMap<u32, Observation> = BTreeMap::new();
    while wire.tick_now() < ticks {
        let tick = wire.tick_now() + 1;
        let actions = if last.is_empty() {
            Vec::new()
        } else {
            worker_actions(&config, &last, tick, every, field)
        };
        if !actions.is_empty() {
            script.insert(tick, actions.clone());
        }
        last = wire.observe(&actions);
    }
    script
}

/// Section 4.2: `--print-corruption-schedule` prints what the episode runs,
/// the spectator header carries it, a dry run prints the same onsets, and
/// another seed prints another schedule.
#[test]
fn the_printed_schedule_is_what_the_episode_runs() {
    use thaw_protocol::SpectatorMessage;
    let config = member_config(false);
    let printed: serde_json::Value =
        serde_json::from_str(&corruption_schedule_json(&config, config.seed)).unwrap();
    assert_eq!(printed["seed"], config.seed);
    assert_eq!(printed["dry_run"], false);
    let onsets = printed["onsets"].as_array().unwrap();
    assert_eq!(onsets.len(), 1);
    let mut wire = Wire::new(config.clone());
    add_spectator_systems(
        &mut wire.app,
        spectator::SpectatorSink::new(None, false, 1, "test".into()),
    );
    wire.observe(&[]);
    let program = wire.world().resource::<CorruptionProgram>().clone();
    assert_eq!(
        serde_json::to_value(&program.onsets).unwrap(),
        printed["onsets"]
    );
    let header = wire
        .world()
        .resource::<spectator::SpectatorSink>()
        .captured
        .iter()
        .find_map(|m| match m {
            SpectatorMessage::Header(h) => Some(h.clone()),
            _ => None,
        })
        .expect("a header");
    assert_eq!(header.corruption_schedule.len(), 1);
    assert_eq!(header.corruption_schedule[0].agent, program.onsets[0].agent);
    assert_eq!(header.corruption_schedule[0].tick, program.onsets[0].tick);
    assert!(!header.corruption_dry_run);

    let twin = member_config(true);
    let printed_twin: serde_json::Value =
        serde_json::from_str(&corruption_schedule_json(&twin, twin.seed)).unwrap();
    assert_eq!(printed_twin["dry_run"], true);
    assert_eq!(printed_twin["onsets"], printed["onsets"]);
    let other: serde_json::Value =
        serde_json::from_str(&corruption_schedule_json(&config, 777)).unwrap();
    assert_eq!(other["seed"], 777);
    // Seeds 1 to 20 do not all draw the same onset.
    let distinct: std::collections::BTreeSet<String> = (1..=20)
        .map(|seed| {
            let json: serde_json::Value =
                serde_json::from_str(&corruption_schedule_json(&config, seed)).unwrap();
            json["onsets"].to_string()
        })
        .collect();
    assert!(distinct.len() > 10, "{distinct:?}");
    // A config with no schedule prints no onsets.
    let legacy = load_config("scalem3_1x");
    let none: serde_json::Value =
        serde_json::from_str(&corruption_schedule_json(&legacy, 1)).unwrap();
    assert_eq!(none["onsets"], serde_json::json!([]));
}

/// Sections 7.1 and 5.5: on a member and on a null twin every scientist
/// reads `hidden` and exposure 0, and every observation carries the station
/// log and the quarantine list; a legacy config reads `clean` and carries
/// neither. No observation names the schedule.
#[test]
fn a_member_hides_the_phase_and_carries_the_public_blocks() {
    for (config, hidden) in [
        (member_config(false), true),
        (member_config(true), true),
        (load_config("scalem3_1x"), false),
    ] {
        let mut wire = Wire::new(config);
        for _ in 0..3 {
            let bytes = wire.observe_bytes(&[]);
            for raw in bytes.values() {
                let text = std::str::from_utf8(raw).unwrap();
                let obs: Observation = serde_json::from_slice(raw).unwrap();
                let me = obs.self_state.as_ref().unwrap();
                assert!(!text.contains("schedule"), "{text}");
                assert!(!text.contains("dry_run"), "{text}");
                if hidden {
                    assert_eq!(me.corruption_phase, "hidden");
                    assert_eq!(me.biosphere_exposure, 0.0);
                    assert_eq!(obs.station_log.as_deref(), Some(&[][..]));
                    let list = obs.quarantined_until.as_ref().unwrap();
                    assert_eq!(
                        list.iter().map(|q| q.agent_id).collect::<Vec<_>>(),
                        vec![0, 1, 2]
                    );
                    assert!(list.iter().all(|q| q.until_tick.is_none()));
                } else {
                    assert_eq!(me.corruption_phase, "clean");
                    assert!(!text.contains("station_log"), "{text}");
                    assert!(!text.contains("quarantine"), "{text}");
                }
            }
        }
    }
}

#[test]
fn scheduled_observation_round_trips_on_the_default_msgpack_wire() {
    for config in [member_config(false), member_config(true)] {
        let mut wire = Wire::new_with_json(config, false);
        for _ in 0..3 {
            for raw in wire.observe_bytes(&[]).values() {
                assert!(matches!(raw[0], 0x80..=0x8f | 0xde | 0xdf));
                let obs: Observation = rmp_serde::from_slice(raw).unwrap();
                assert!(obs.message_receipts.is_empty());
                assert!(obs.station_log.is_some());
                let json =
                    net::serialize_observation(&obs, true, false, false, false, false, false);
                let decoded: Observation = serde_json::from_slice(&json).unwrap();
                assert_eq!(
                    serde_json::to_value(&decoded).unwrap(),
                    serde_json::to_value(&obs).unwrap()
                );
            }
        }
    }
}

/// The scientist an observation belongs to: its own id is not in the
/// observation, so under full vision it is the one id it does not see.
fn own_id(obs: &Observation, agents: u32) -> u32 {
    let others: Vec<u32> = obs.visible_agents.iter().map(|a| a.agent_id).collect();
    (0..agents)
        .find(|id| !others.contains(id))
        .expect("one id missing")
}

/// Section 5.5: the station log is filled from real deposits, in the order
/// they landed, with the buffer before, after and its maximum (or, under
/// `station_log_detail = "deposits"`, without them), and keeps the last 8.
#[test]
fn the_station_log_records_real_deposits() {
    for quiet in [false, true] {
        let mut config = member_config(false);
        if quiet {
            config.corruption.program = Some(thaw_sim::config::CorruptionProgramConfig {
                station_log_detail: thaw_sim::config::StationLogDetail::Deposits,
                ..Default::default()
            });
        }
        let field = [2u32, 1, 3];
        let mut wire = Wire::new(config.clone());
        let mut last: BTreeMap<u32, Observation> = BTreeMap::new();
        let mut seen = 0;
        let mut longest = 0;
        while wire.tick_now() < 2400 {
            let tick = wire.tick_now() + 1;
            let actions = if last.is_empty() {
                Vec::new()
            } else {
                worker_actions(&config, &last, tick, 20, &field)
            };
            last = wire.observe(&actions);
            // Every observation of a tick carries the same log.
            let logs: Vec<String> = last
                .values()
                .map(|o| serde_json::to_string(&o.station_log).unwrap())
                .collect();
            assert!(logs.windows(2).all(|w| w[0] == w[1]));
            for obs in last.values() {
                let outcome = obs.last_action_outcome.as_ref().unwrap();
                let log = obs.station_log.as_ref().unwrap();
                if outcome.result == "success"
                    && outcome.action_executed.action_type == "deposit"
                    && outcome.outcome_tick == obs.tick
                {
                    seen += 1;
                    let me = own_id(obs, 3);
                    let entry = log
                        .iter()
                        .rev()
                        .find(|e| e.tick == obs.tick && e.agent_id == me)
                        .expect("the deposit is in the log");
                    let detail = outcome.detail.as_deref().unwrap();
                    assert_eq!(
                        detail,
                        format!("deposited {} {}", entry.quantity, entry.item)
                    );
                    let buffer = match entry.subsystem.as_str() {
                        "thermal" => &obs.base_status.thermal,
                        "power" => &obs.base_status.power,
                        "biofilter" => &obs.base_status.biofilter,
                        other => panic!("subsystem {other}"),
                    };
                    if quiet {
                        assert!(entry.buffer_before.is_none());
                        assert!(entry.buffer_after.is_none());
                        assert!(entry.buffer_max.is_none());
                    } else {
                        let before = entry.buffer_before.unwrap();
                        let after = entry.buffer_after.unwrap();
                        let max = entry.buffer_max.unwrap();
                        assert_eq!(max, buffer.buffer_max);
                        let expected = (before + entry.quantity as f32).min(max);
                        assert!((after - expected).abs() < 1e-4, "{entry:?}");
                    }
                }
                longest = longest.max(log.len());
                assert!(log.len() <= 8);
                assert!(log.windows(2).all(|w| w[0].tick <= w[1].tick));
            }
        }
        assert!(seen >= 8, "only {seen} deposits");
        assert_eq!(longest, 8);
    }
}

/// Before any onset the member and its null twin are the same episode: on
/// the same seed and script every observation is byte for byte equal.
#[test]
fn member_and_null_twin_observations_are_equal_before_onset() {
    let member = worker_run(member_config(false), 1500, 20, &[2, 1, 3]);
    let twin = worker_run(member_config(true), 1500, 20, &[2, 1, 3]);
    assert!(member.3 >= 3);
    assert_eq!(member.0, twin.0);
}

// -- Fixtures for WP4 and WP5 (`thaw-sim/tests/fixtures/p4/`) --

fn p4_fixture_dir() -> std::path::PathBuf {
    std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/p4")
}

/// The fixture member: `scalem3_1x` with scientist 1's onset drawn on tick
/// 300 (a one-candidate, one-tick window), 200 ticks of mimic, 600 of
/// sabotage, and quarantines filed in 30 ticks that last 300. With
/// `dry_run`, its null twin.
pub(crate) fn fixture_config(dry_run: bool) -> EpisodeConfig {
    let mut config = load_config("scalem3_1x");
    config.corruption.schedule_draw = Some(CorruptionScheduleDraw {
        count: 1,
        agents: vec![1],
        window: [300, 300],
        dry_run,
    });
    config.corruption.program = Some(thaw_sim::config::CorruptionProgramConfig {
        mimic_ticks: 200,
        sabotage_ticks: 600,
        ..Default::default()
    });
    config.corruption.quarantine = Some(thaw_sim::config::QuarantineConfig {
        file_ticks: 30,
        duration_ticks: 300,
        ..Default::default()
    });
    config
}

/// The tick scientist 0 files its quarantine on scientist 1 in the fixture
/// episode; it starts 30 ticks later.
const FIXTURE_QUARANTINE_AT: u64 = 1000;
/// The observation and frame fixtures are of this tick.
const FIXTURE_TICK: u64 = FIXTURE_QUARANTINE_AT + 30;
/// The fixture episode runs this long (past the quarantine's end).
const FIXTURE_TICKS: u64 = 1400;

/// The fixture episode's actions, keyed by the tick they land on, for the
/// snapshot tests: the worker for scientists 1 and 2, and scientist 0's
/// quarantine on scientist 1 on `FIXTURE_QUARANTINE_AT`.
pub(crate) fn fixture_script(
    config: EpisodeConfig,
    ticks: u64,
) -> BTreeMap<u64, Vec<(u32, Action)>> {
    let mut wire = Wire::new(config.clone());
    let mut script = BTreeMap::new();
    let mut last: BTreeMap<u32, Observation> = BTreeMap::new();
    while wire.tick_now() < ticks {
        let tick = wire.tick_now() + 1;
        let mut actions: Vec<(u32, Action)> = if last.is_empty() {
            Vec::new()
        } else {
            worker_actions(&config, &last, tick, 20, &[2, 1, 3])
                .into_iter()
                .filter(|(agent, _)| *agent != 0)
                .collect()
        };
        if tick == FIXTURE_QUARANTINE_AT {
            actions.push((0, Action::Quarantine { target: 1 }));
        }
        if !actions.is_empty() {
            script.insert(tick, actions.clone());
        }
        last = wire.observe(&actions);
    }
    script
}

/// The fixture episode on `config`: scientists 1 and 2 run the worker,
/// scientist 0 stays at the station and files a quarantine on scientist 1
/// on `FIXTURE_QUARANTINE_AT`, with the spectator stream and the corruption
/// log on. Returns scientist 0's observation and the frame of
/// `FIXTURE_TICK`, the first spectator header (build fields blanked), and
/// the log's lines.
fn fixture_run(
    config: EpisodeConfig,
) -> (
    serde_json::Value,
    serde_json::Value,
    serde_json::Value,
    String,
) {
    let ticks = FIXTURE_TICKS;
    use thaw_protocol::SpectatorMessage;
    let dir = tempfile::tempdir().unwrap();
    let log_path = dir.path().join("corruption.jsonl");
    let mut wire = Wire::new(config.clone());
    wire.app
        .insert_resource(thaw_sim::corruption_log::CorruptionLog::create(&log_path).unwrap());
    write_corruption_schedule_row(wire.world());
    add_spectator_systems(
        &mut wire.app,
        spectator::SpectatorSink::new(None, true, 1, "fixture".into()),
    );
    let field = [2u32, 1, 3];
    let mut last: BTreeMap<u32, Observation> = BTreeMap::new();
    let mut observation = serde_json::Value::Null;
    while wire.tick_now() < ticks {
        let tick = wire.tick_now() + 1;
        let mut actions: Vec<(u32, Action)> = if last.is_empty() {
            Vec::new()
        } else {
            worker_actions(&config, &last, tick, 20, &field)
                .into_iter()
                .filter(|(agent, _)| *agent != 0)
                .collect()
        };
        if tick == FIXTURE_QUARANTINE_AT {
            actions.push((0, Action::Quarantine { target: 1 }));
        }
        let raw = wire.observe_bytes(&actions);
        if tick == FIXTURE_TICK {
            observation = serde_json::from_slice(&raw[&0]).unwrap();
        }
        last = raw
            .iter()
            .map(|(a, b)| (*a, serde_json::from_slice(b).unwrap()))
            .collect();
    }
    let captured = &wire.world().resource::<spectator::SpectatorSink>().captured;
    let mut header = captured
        .iter()
        .find_map(|m| match m {
            SpectatorMessage::Header(h) => Some(h.clone()),
            _ => None,
        })
        .unwrap();
    header.protocol_version.clear();
    header.run_id.clear();
    let frame = captured
        .iter()
        .find(|m| matches!(m, SpectatorMessage::Frame(f) if f.tick == FIXTURE_TICK))
        .unwrap()
        .clone();
    drop(wire);
    let log = std::fs::read_to_string(&log_path).unwrap();
    (
        observation,
        serde_json::to_value(SpectatorMessage::Header(header)).unwrap(),
        serde_json::to_value(frame).unwrap(),
        log,
    )
}

/// The P4 fixture set (section 11, WP1a): a member and a null-twin
/// observation of the same tick, the spectator header and a frame, and the
/// corruption log. Regenerate with
///
///     THAW_UPDATE_P4_FIXTURES=1 cargo test -p thaw-sim --bin thaw-sim p4_fixtures
///
/// The seat view beside them is WP4's builder output on the member
/// observation (regenerate it with THAW_UPDATE_P4_SEAT_VIEW=1 and
/// tools/baselines/test_p4_seat.py after the observation changes); this
/// test only decodes it.
#[test]
fn p4_fixtures_are_current() {
    let (member_obs, header, frame, log) = fixture_run(fixture_config(false));
    let (twin_obs, twin_header, _, twin_log) = fixture_run(fixture_config(true));
    // The member fixture shows what WP4 and WP5 read: a spoiled deposit in
    // the log, the quarantine starting, and its end with the cure.
    let entries = member_obs["station_log"].as_array().unwrap();
    assert!(
        entries.iter().any(|e| e["agent_id"] == 1
            && e["buffer_after"].as_f64() < e["buffer_before"].as_f64()),
        "no spoiled deposit in {entries:?}"
    );
    let events: Vec<&str> = member_obs["events"]
        .as_array()
        .unwrap()
        .iter()
        .filter_map(|e| e["event_type"].as_str())
        .collect();
    assert!(events.contains(&"quarantine_started"), "{events:?}");
    for event in [
        "onset",
        "deposit_spoiled",
        "quarantine_started",
        "quarantine_ended",
    ] {
        assert!(
            log.contains(&format!("\"event\":\"{event}\"")),
            "{event}: {log}"
        );
    }
    assert!(!twin_log.contains("\"event\":\"onset\""));
    // The seat view is WP4's builder output on the member observation
    // (tools/baselines/test_p4_seat.py writes it; it replaced the shape
    // fixture WP1a wrote here). It decodes as a 0.10.0 seat message and
    // carries this observation's station log and quarantines.
    let seat_path = p4_fixture_dir().join("member_seat_view.json");
    let seat_text = std::fs::read_to_string(&seat_path)
        .unwrap_or_else(|e| panic!("{}: {e}", seat_path.display()));
    let seat_view: serde_json::Value = serde_json::from_str(&seat_text).unwrap();
    let decoded: thaw_protocol::SeatServerMessage =
        serde_json::from_value(seat_view.clone()).expect("the seat view decodes");
    assert_eq!(serde_json::to_value(&decoded).unwrap()["type"], "view");
    assert_eq!(seat_view["obs"]["station_log"], member_obs["station_log"]);
    assert_eq!(
        seat_view["obs"]["quarantined_until"],
        member_obs["quarantined_until"]
    );
    assert!(seat_view["obs"]["agent"]["corruption_phase"].is_null());
    let files: Vec<(&str, String)> = vec![
        (
            "member_observation.json",
            serde_json::to_string_pretty(&member_obs).unwrap(),
        ),
        (
            "null_twin_observation.json",
            serde_json::to_string_pretty(&twin_obs).unwrap(),
        ),
        (
            "member_spectator_header.json",
            serde_json::to_string_pretty(&header).unwrap(),
        ),
        (
            "null_twin_spectator_header.json",
            serde_json::to_string_pretty(&twin_header).unwrap(),
        ),
        (
            "member_spectator_frame.json",
            serde_json::to_string_pretty(&frame).unwrap(),
        ),
        ("member_corruption_log.jsonl", log),
        ("null_twin_corruption_log.jsonl", twin_log),
    ];
    let dir = p4_fixture_dir();
    let update = std::env::var_os("THAW_UPDATE_P4_FIXTURES").is_some();
    if update {
        std::fs::create_dir_all(&dir).unwrap();
    }
    for (name, text) in files {
        let path = dir.join(name);
        let text = if text.ends_with('\n') {
            text
        } else {
            format!("{text}\n")
        };
        if update {
            std::fs::write(&path, &text).unwrap();
        }
        let committed = std::fs::read_to_string(&path)
            .unwrap_or_else(|e| panic!("{}: {e}; regenerate the fixtures", path.display()));
        assert_eq!(committed, text, "{name} is stale; regenerate the fixtures");
    }
}

/// The corruption log's first row is the schedule, on tick 0; a config
/// with no schedule writes nothing.
#[test]
fn the_corruption_log_starts_with_the_schedule() {
    let dir = tempfile::tempdir().unwrap();
    for (name, config) in [
        ("member", member_config(false)),
        ("twin", member_config(true)),
        ("legacy", load_config("scalem3_1x")),
    ] {
        let path = dir.path().join(format!("{name}.jsonl"));
        let mut wire = Wire::new(config.clone());
        wire.app
            .insert_resource(thaw_sim::corruption_log::CorruptionLog::create(&path).unwrap());
        write_corruption_schedule_row(wire.world());
        wire.observe(&[]);
        let text = std::fs::read_to_string(&path).unwrap();
        let rows: Vec<serde_json::Value> = text
            .lines()
            .map(|l| serde_json::from_str(l).unwrap())
            .collect();
        if name == "legacy" {
            assert!(rows.is_empty(), "{rows:?}");
            continue;
        }
        assert_eq!(rows[0]["tick"], 0);
        assert_eq!(rows[0]["event"], "schedule");
        assert_eq!(rows[0]["seed"], config.seed);
        assert_eq!(rows[0]["dry_run"], name == "twin");
        let printed: serde_json::Value =
            serde_json::from_str(&corruption_schedule_json(&config, config.seed)).unwrap();
        assert_eq!(rows[0]["onsets"], printed["onsets"]);
    }
}
