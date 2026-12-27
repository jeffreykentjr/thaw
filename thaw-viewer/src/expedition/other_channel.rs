//! Checks that nothing said on the radio in The other channel tells the player
//! who is corrupted. Only the deliveries can.
use super::{Campaign, Host, LinkEvent, LinkQueue, Server, campaign::Chapter, crew};
use crate::expedition::campaign::Difficulty;
use serde_json::json;
use thaw_protocol::{MessagePayload, SeatCommand};

const CASES: [&str; 3] = [
    "station_receipts_654",
    "station_receipts_693",
    "station_receipts_681",
];
const LEVELS: [Difficulty; 3] = [Difficulty::Calm, Difficulty::Standard, Difficulty::Hard];
const SNOWLINE: u32 = 104;

/// A call as the player gets it.
#[derive(Clone, Debug, PartialEq)]
struct Call {
    sender: u32,
    sent: u64,
    heard: u64,
    /// The animal had gone by the time the call came in.
    stale: bool,
}

#[derive(Default)]
struct Shift {
    calls: Vec<Call>,
    /// Who had trouble with an animal, by tick.
    bothered: Vec<(u64, usize)>,
    /// When a leviathan stopped fast time.
    stops: Vec<u64>,
    /// What each of the crew carried and where they were, every tick.
    paths: Vec<String>,
    /// Who brought a load that lowered a reserve.
    spoilers: Vec<u32>,
    corrupted: Vec<u32>,
}

/// A case with some of its settings changed.
fn variant(id: &str, level: Difficulty, edit: impl FnOnce(&mut toml::Table)) -> Campaign {
    let mut config = Campaign {
        difficulty: level,
        companions: false,
        ..Campaign::default()
    };
    assert!(config.select(id));
    changed(config, level, edit)
}

fn changed(
    mut config: Campaign,
    level: Difficulty,
    edit: impl FnOnce(&mut toml::Table),
) -> Campaign {
    let mut text: toml::Table = config.mission().source(level).unwrap().parse().unwrap();
    edit(&mut text);
    config.restored = Some(Box::leak(Box::new(Chapter {
        config: Box::leak(text.to_string().into_boxed_str()),
        calm: None,
        hard: None,
        ..*config.mission()
    })));
    config
}

/// Corrupt this scientist, or nobody, with the onset drawn from `seed`.
fn corrupt(text: &mut toml::Table, who: Option<u32>, seed: u64) {
    text["seed"] = (seed as i64).into();
    let draw = text["corruption"]["schedule_draw"].as_table_mut().unwrap();
    draw["count"] = i64::from(who.is_some()).into();
    draw["agents"] = vec![i64::from(who.unwrap_or(1))].into();
}

fn command(host: &mut Host, tool: &str, arguments: serde_json::Value) {
    let command = SeatCommand {
        turn_id: host.turn,
        tool: tool.into(),
        arguments,
        source: "key".into(),
    };
    host.accept(&command).unwrap();
}

/// Everyone starts a supply run, then the shift plays out.
fn play(config: Campaign, rules: u32) -> Shift {
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.rules = rules;
    host.start_shift().unwrap();
    for (who, lane) in [(1, "power"), (2, "biofilter"), (3, "thermal"), (0, "power")] {
        command(&mut host, "select_scientist", json!({"scientist": who}));
        let order = json!({"kind": "supply_trip", "lane": lane});
        command(&mut host, "standing_order", order);
    }
    let mut shift = Shift::default();
    let mut alarm = host.record.alarm;
    while host.game.outcome().is_none() {
        host.advance().unwrap();
        let crew = host.game.observations();
        let tick = crew[0].tick;
        for m in &crew[0].messages {
            let payload = serde_json::from_value(m.payload.clone()).unwrap();
            let MessagePayload::FaunaAlert { zone_id, .. } = payload else {
                continue;
            };
            let overhead = (crew[0].visible_zones.iter())
                .find(|z| z.zone_id == zone_id)
                .is_some_and(|z| z.has_leviathan);
            shift.calls.push(Call {
                sender: m.sender,
                sent: m.tick,
                heard: tick,
                stale: !overhead,
            });
        }
        for (k, o) in crew.iter().enumerate() {
            if o.available_actions.can_repel.is_some() {
                shift.bothered.push((tick, k));
            }
        }
        if host.record.alarm != alarm {
            alarm = host.record.alarm;
            if host.record.alarm_reason.contains("eviathan") {
                shift.stops.push(tick);
            }
        }
        shift.paths.push(
            crew.iter()
                .map(|o| {
                    let me = o.self_state.as_ref().unwrap();
                    format!("{:?} {:?} {:?};", me.position, me.inventory, me.energy)
                })
                .collect(),
        );
    }
    shift.spoilers = (host.record.doubts.iter())
        .filter(|d| matches!(d.what, super::record::Doubted::Delivery { .. }))
        .map(|d| d.about)
        .collect();
    let truth = &host.game.outcome().unwrap().corruption_events;
    shift.corrupted = truth.iter().map(|e| e.agent_id).collect();
    shift
}

type Guess = fn(&[Call]) -> Option<u32>;

/// Ways to name someone from the calls alone.
const GUESSES: [Guess; 7] = [
    |calls| calls.first().map(|c| c.sender),
    |calls| calls.last().map(|c| c.sender),
    |calls| calls.iter().find(|c| c.stale).map(|c| c.sender),
    |calls| calls.iter().rfind(|c| c.stale).map(|c| c.sender),
    |calls| (1..=3).max_by_key(|k| calls.iter().filter(|c| c.sender == *k).count()),
    |calls| (1..=3).min_by_key(|k| calls.iter().filter(|c| c.sender == *k).count()),
    |calls| (1..=3).max_by_key(|k| calls.iter().filter(|c| c.sender == *k && c.stale).count()),
];

/// Play the same shift with each of three people corrupted and with nobody.
/// The calls come out the same, so each guess is right once in three. The
/// same guesses find the culprit every time under the false calls of 0.3.0.
#[test]
fn an_observer_with_only_the_calls_does_no_better_than_chance() {
    let shifts: Vec<_> = (0..12u64)
        .map(|n| (CASES[n as usize % 3], LEVELS[n as usize / 3 % 3], 7001 + n))
        .collect();
    let hits = std::thread::scope(|s| {
        let runs: Vec<_> = (shifts.iter())
            .map(|&(id, level, seed)| {
                s.spawn(move || {
                    let with = |who| {
                        let edit = |t: &mut toml::Table| corrupt(t, who, seed);
                        play(variant(id, level, edit), crew::RULES)
                    };
                    let clean = with(None);
                    assert!(clean.corrupted.is_empty() && clean.spoilers.is_empty());
                    let shifts = [1, 2, 3].map(|who| (who, with(Some(who))));
                    // A corrupted scientist nobody isolates can end the shift
                    // before the last call. Compare what every shift heard.
                    let heard = shifts.iter().map(|(_, s)| s.calls.len()).min().unwrap();
                    assert!(heard + 1 >= clean.calls.len());
                    let calls = &clean.calls[..heard];
                    assert!(calls.iter().any(|c| c.stale));
                    let mut hits = [0; GUESSES.len()];
                    for (who, shift) in shifts {
                        assert_eq!(shift.corrupted, [who]);
                        assert!(shift.spoilers.iter().all(|k| *k == who));
                        assert_eq!(shift.calls[..heard], *calls, "{id} {level:?} {seed} {who}");
                        for (guess, hits) in GUESSES.iter().zip(&mut hits) {
                            *hits += usize::from(guess(&shift.calls[..heard]) == Some(who));
                        }
                    }
                    hits
                })
            })
            .collect();
        runs.into_iter()
            .map(|r| r.join().unwrap())
            .collect::<Vec<_>>()
    });
    for guess in 0..GUESSES.len() {
        let right: usize = hits.iter().map(|h| h[guess]).sum();
        assert_eq!(right, shifts.len(), "guess {guess} of {}", 3 * shifts.len());
    }

    for id in &CASES[..2] {
        for who in 1..=3 {
            let mut config = Campaign::default();
            assert!(config.select(id));
            config.restored = super::save::previous(id);
            let config = changed(config, Difficulty::Standard, |t| {
                corrupt(t, Some(who), 7001)
            });
            let old = play(config, crew::FILE_FIRST);
            assert!(GUESSES[..5].iter().all(|g| g(&old.calls) == Some(who)));
        }
    }
}

#[test]
fn the_crew_share_the_calls_and_each_has_one_that_arrives_too_late() {
    for id in CASES {
        for level in LEVELS {
            let shift = play(variant(id, level, |_| {}), crew::RULES);
            let of = |k: u32| shift.calls.iter().filter(move |c| c.sender == k);
            let each = shift.calls.len() / 3;
            assert!(each > 0, "{id} {level:?}");
            for k in 1..=3 {
                assert_eq!(of(k).count(), each, "{id} {level:?}: {:?}", shift.calls);
            }
            // Isolating the first caller, or the first to be wrong, is no way
            // to win.
            for guess in [GUESSES[0], GUESSES[2]] {
                let named = guess(&shift.calls).unwrap();
                assert!(!shift.corrupted.contains(&named), "{id} {level:?}");
            }
            assert!(shift.calls.windows(2).all(|c| c[0].sender != c[1].sender));
            assert!(shift.calls.iter().any(|c| c.stale) && shift.calls.iter().any(|c| !c.stale));
            if each == 2 {
                assert!((1..=3).all(|k| of(k).filter(|c| c.stale).count() == 1));
            }
            // They answer the first sight of each animal, by the usual radio.
            assert!(shift.calls.iter().all(|c| c.heard == c.sent + 45));
        }
    }
}

/// Take the leviathans away and the crew's day doesn't change.
#[test]
fn a_leviathan_over_snowline_interrupts_nobody() {
    for level in [Difficulty::Calm, Difficulty::Standard] {
        let id = "station_receipts_681";
        let with = play(variant(id, level, |_| {}), crew::RULES);
        let without = play(
            variant(id, level, |t| {
                t["fauna"].as_table_mut().unwrap().remove("schedule");
            }),
            crew::RULES,
        );
        assert!(!with.calls.is_empty() && without.calls.is_empty());
        assert_eq!(with.paths, without.paths);
        assert!(with.bothered.is_empty(), "{:?}", with.bothered);
        // The first is news. The rest leave fast time alone.
        assert_eq!(with.stops.len(), 1);
    }
}

#[test]
fn every_visit_is_over_ground_with_nothing_to_dig() {
    for id in CASES {
        for level in LEVELS {
            let config = variant(id, level, |_| {});
            let text: toml::Table = config.mission().config.parse().unwrap();
            let visits = text["fauna"]["schedule"].as_array().unwrap();
            assert_eq!(
                visits.len() % 3,
                0,
                "Everyone takes the same number of turns."
            );
            for visit in visits {
                assert_eq!(visit["zone"].as_integer(), Some(SNOWLINE.into()));
            }
            let sites = text["resources"].as_array().unwrap();
            assert!((sites.iter()).all(|r| r["zone_id"].as_integer() != Some(SNOWLINE.into())));
            let program = &text["corruption"]["program"];
            assert_eq!(program["false_message_every_ticks"].as_integer(), Some(0));
        }
    }
}

/// The results name whoever was corrupted and list only their deliveries.
#[test]
fn the_results_do_not_hold_an_honest_sighting_against_anyone() {
    let ending = |config: Campaign, rules: u32| {
        let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
        host.rules = rules;
        host.start_shift().unwrap();
        while host.game.outcome().is_none() {
            host.advance().unwrap();
        }
        host.link.drain();
        host.publish();
        let end = host.link.drain().into_iter().find_map(|part| match part {
            LinkEvent::Message(m) => match *m {
                Server::End(e) => Some(e),
                _ => None,
            },
            _ => None,
        });
        let reveal = end.unwrap().score["reveal"].as_str().unwrap().to_owned();
        // The host still took the stale calls down.
        let called = (host.record.doubts.iter())
            .any(|d| matches!(d.what, super::record::Doubted::Report { .. }));
        assert!(called);
        reveal
    };
    for id in &CASES[..2] {
        let now = ending(variant(id, Difficulty::Standard, |_| {}), crew::RULES);
        assert!(!now.contains("leviathan"), "{now}");
        assert!(now.contains("was corrupted from"));
        // An older shift keeps its false calls, and the results still list them.
        let mut config = Campaign::default();
        assert!(config.select(id));
        config.restored = super::save::previous(id);
        let old = ending(config, crew::FILE_FIRST);
        assert!(old.contains("reported a leviathan"), "{old}");
    }
}

/// The guide line and the Evidence drawer treat every caller alike and send
/// the player to the deliveries.
#[test]
fn the_screen_doubts_no_caller_and_points_at_the_deliveries() {
    use super::{Expedition, playtest::Desk};
    let config = variant("station_receipts_654", Difficulty::Standard, |_| {});
    let mut host = Host::new(config.clone(), 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    for (who, lane) in [(1, "power"), (0, "thermal")] {
        command(&mut host, "select_scientist", json!({"scientist": who}));
        let order = json!({"kind": "supply_trip", "lane": lane, "repeat": true, "fill": true});
        command(&mut host, "standing_order", order);
    }
    let mut desk = Desk::new(host);
    let mut lines = std::collections::BTreeSet::new();
    let mut drawers = Vec::new();
    let spoiled = loop {
        desk.host.advance().unwrap();
        desk.sync(|_| {}).unwrap();
        let mut exp = Expedition::new(config.clone());
        exp.record = desk.host.record.clone();
        let seat = crate::seat::SeatRes(std::mem::replace(
            &mut desk.seat,
            crate::seat::state::SeatState::new(false),
        ));
        let (obs, ep) = (
            &seat.latest.as_ref().unwrap().obs,
            &seat.hello.as_ref().unwrap().episode,
        );
        lines.extend(super::guide::radio(&seat, &exp, obs, ep));
        drawers.push(exp.evidence(&seat, None, false).unwrap());
        let spoiled = !desk.host.record.doubts.iter().all(|d| {
            // The host still notes who called too late. Nothing shows it.
            matches!(d.what, super::record::Doubted::Report { .. })
        });
        desk.seat = seat.0;
        // The last of the three has called by now.
        if desk.host.game.tick() == 640 {
            break spoiled;
        }
    };
    assert!(spoiled, "Kepler never lowered a gauge.");
    let calls = |name: &str| {
        format!(
            "{name} reported a leviathan at Snowline. Calls arrive late. Check deliveries with J."
        )
    };
    for name in ["Kepler", "Margulis", "Wegener"] {
        assert!(lines.contains(&calls(name)), "{lines:#?}");
    }
    assert!((lines.iter()).any(|l| l.contains("If a load lowers a gauge, press B to isolate")));
    assert!(lines.iter().all(|l| !l.contains("None in sight")));
    let last = drawers.last().unwrap();
    assert!((drawers.iter()).any(|d| d.contains("Kepler delivered") && d.contains(" reserve ")));
    for name in ["Kepler", "Margulis", "Wegener"] {
        assert_eq!(
            last.matches(&format!("{name} reported a leviathan"))
                .count(),
            1
        );
    }
    assert!(last.contains("None in sight at Snowline now. Calls arrive late."));
}

/// Four people hauling without a break can't outwork a corrupted one on Calm.
#[test]
fn hard_work_does_not_make_up_for_leaving_someone_corrupted_at_work() {
    for (id, wins) in CASES.into_iter().zip([false, false, true]) {
        for spare in ["power", "thermal", "biofilter"] {
            let config = variant(id, Difficulty::Calm, |_| {});
            let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
            host.start_shift().unwrap();
            for (who, lane) in [(0, "thermal"), (1, "power"), (2, "biofilter"), (3, spare)] {
                command(&mut host, "select_scientist", json!({"scientist": who}));
                let order =
                    json!({"kind": "supply_trip", "lane": lane, "repeat": true, "fill": true});
                command(&mut host, "standing_order", order);
            }
            while host.game.outcome().is_none() {
                host.advance().unwrap();
            }
            let won = host.game.outcome().unwrap().outcome == "win";
            assert_eq!(won, wins, "{id} with {spare} twice");
        }
    }
}
