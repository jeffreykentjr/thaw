//! Optional playthroughs. The script knows the map names, but can act only
//! through the player's seat, its enabled gestures and the host's command path.
use super::{
    Campaign, Host, LinkEvent, LinkQueue, Server,
    campaign::CHAPTERS,
    playtest::{Desk, select, supply},
};
use crate::seat::input::{self, Gesture};
use std::collections::BTreeSet;
use thaw_protocol::SeatObservation;

/// The renderer, desk, captions and voice cues consume the same seat stream.
/// The mission panel also reads the public record kept by the local host.
#[test]
fn conflicting_reports_shows_the_same_shift_up_to_the_first_possible_onset() {
    let mut desks = [3, 4, 5].map(|number| {
        let mut host = seated("conflicting_reports");
        assert!(host.report_shift.is_none());
        host.deal_reports(number).unwrap();
        host.start_shift().unwrap();
        Desk::new(host)
    });
    let mut first = None;
    let mut lines: [super::reports::Lines; 3] = Default::default();
    loop {
        let tick = desks[0].host.game.tick();
        let messages = desks.each_mut().map(|desk| {
            let mut stream = Vec::new();
            desk.sync(|message| stream.push(serde_json::to_value(message).unwrap()))
                .unwrap();
            stream
        });
        let captions = [0, 1, 2].map(|k| {
            let desk = &desks[k];
            lines[k].read(
                &desk.seat,
                &desk.host.record,
                tick == 250,
                desk.host.config.pace() as f32,
                false,
            )
        });
        for k in 1..3 {
            assert_eq!(captions[0], captions[k], "radio at {tick}");
            assert_eq!(messages[0], messages[k], "public messages at {tick}");
            assert_eq!(
                desks[0].host.record, desks[k].host.record,
                "panel at {tick}"
            );
        }
        let obs = &desks[0].seat.latest.as_ref().unwrap().obs;
        first = first.or_else(|| super::guide::warning(obs));
        if tick >= 975 {
            break;
        }
        for desk in &mut desks {
            if tick == 2 {
                desk.issue(&Gesture::Controller {
                    tool: "standing_order".into(),
                    arguments: serde_json::json!({"kind":"supply_trip","lane":"biofilter","fill":true}),
                }).unwrap();
            }
            desk.host.advance().unwrap();
        }
    }
    assert_eq!(first, Some(2), "Margulis reports first");
}

#[test]
fn kepler_requests_a_second_reading_only_when_fourier_is_free_to_help() {
    let host = seated("conflicting_reports");
    let mut obs = host.game.observations()[1].clone();
    obs.base_status.power.buffer = 20.;
    let goes = |obs: &thaw_protocol::Observation, handing| {
        let mut order = None;
        super::reports::support(1, "power", 100, obs, handing, true, &mut order);
        order.is_some()
    };
    let deliver = |obs: &mut thaw_protocol::Observation, count| {
        obs.scenario_item_progress
            .iter_mut()
            .flatten()
            .find(|g| g.item.observation_id() == "FuelRod")
            .unwrap()
            .delivered = count;
    };
    assert!(goes(&obs, false));
    deliver(&mut obs, 9);
    obs.base_status.power.buffer = 41.;
    assert!(!goes(&obs, false));
    obs.base_status.power.buffer = 40.;
    assert!(goes(&obs, false));
    deliver(&mut obs, 12);
    assert!(!goes(&obs, false));
    assert!(goes(&obs, true));
    let mut previous = None;
    super::reports::support(1, "power", 100, &obs, false, false, &mut previous);
    assert!(previous.is_some(), "saved shifts still send Kepler");
    obs.quarantined_until = Some(vec![thaw_protocol::QuarantinedUntil {
        agent_id: 2,
        until_tick: Some(obs.tick + 1),
    }]);
    assert!(goes(&obs, false));
    obs.tick += 1;
    assert!(!goes(&obs, false));
    deliver(&mut obs, 15);
    assert!(goes(&obs, false));
}

#[test]
fn reports_pair_a_falling_gauge_with_only_one_delivery() {
    let host = seated("conflicting_reports");
    let first = &host.game.observations()[0];
    let mut obs = first.clone();
    obs.tick += 1;
    let entry = |agent_id| thaw_protocol::StationLogEntry {
        tick: obs.tick,
        agent_id,
        item: "FuelRod".into(),
        quantity: 3,
        subsystem: "power".into(),
        buffer_before: None,
        buffer_after: None,
        buffer_max: None,
    };
    let evidence = |now: &thaw_protocol::Observation| {
        let mut record = host.record.clone();
        record.watch(&host.episode, std::slice::from_ref(now), None);
        record.doubts
    };
    obs.station_log = Some(vec![entry(1)]);
    obs.base_status.power.buffer -= 0.02;
    assert!(evidence(&obs).is_empty());
    obs.base_status.power.buffer -= 4.;
    let doubts = evidence(&obs);
    assert_eq!(doubts.len(), 1);
    assert_eq!(doubts[0].about, 1);
    obs.station_log = Some(vec![entry(1), entry(2)]);
    assert!(evidence(&obs).is_empty());
}

#[test]
#[ignore = "offline full mission playthrough"]
fn conflicting_reports() {
    for number in [3, 4, 5] {
        let mut host = seated("conflicting_reports");
        host.deal_reports(number).unwrap();
        host.start_shift().unwrap();
        let mut desk = Desk::new(host);
        let mut asked = false;
        loop {
            desk.sync(|_| {}).unwrap();
            if let Some(end) = &desk.seat.end {
                assert_eq!(end.outcome, "win", "shift {number}");
                assert_eq!(
                    end.score["reveal"]
                        .as_str()
                        .unwrap()
                        .contains("No one was corrupted"),
                    number == 5
                );
                assert!(asked && desk.host.record.filings.is_empty());
                let mut replay = super::save::watch(&desk.host, 2, LinkQueue::default()).unwrap();
                assert_eq!(replay.report_shift, Some(number));
                while replay.game.outcome().is_none() {
                    replay.advance().unwrap();
                }
                assert_eq!(replay.record, desk.host.record);
                assert_eq!(
                    serde_json::json!(replay.game.observations()),
                    serde_json::json!(desk.host.game.observations())
                );
                break;
            }
            let obs = &desk.seat.latest.as_ref().unwrap().obs;
            if !desk.host.record.hand_over && super::guide::warning(obs).is_some() {
                desk.issue(&Gesture::Controller {
                    tool: "standing_order".into(),
                    arguments: serde_json::json!({"kind":"hand_over", "on":true}),
                })
                .unwrap();
            } else if desk.host.record.hand_over && !asked {
                desk.issue(&Gesture::Controller {
                    tool: "standing_order".into(),
                    arguments: serde_json::json!({"kind":"work_bench"}),
                })
                .unwrap();
                asked = true;
            }
            desk.host.advance().unwrap();
        }
    }
}

#[test]
fn every_authored_case_starts_on_the_selected_board() {
    for chapter in CHAPTERS
        .iter()
        .chain(super::campaign::CHALLENGES.iter().copied().flatten())
    {
        assert!(!chapter.dispatch().opening.is_empty());
        if CHAPTERS.iter().any(|c| c.id == chapter.id) {
            continue;
        }
        let mut config = Campaign::default();
        assert!(config.select(chapter.id));
        let host = Host::new(config, 1, LinkQueue::default())
            .unwrap_or_else(|e| panic!("{}: {e}", chapter.id));
        assert_eq!(host.config.mission().id, chapter.id);
        let team = if chapter.id == "aftershock_919" { 1 } else { 4 };
        assert_eq!(host.episode.agent_count as usize, team, "{}", chapter.id);
        assert_eq!(host.granted, if host.config.crew() { 1 } else { team });
    }
}

/// The first of the crew whose delivery failed to raise its reserve, from the
/// player's own log.
fn spoiler(host: &Host) -> Option<u32> {
    use super::record::Doubted;
    (host.record.doubts.iter())
        .find(|d| matches!(d.what, Doubted::Delivery { .. }))
        .map(|d| d.about)
}

fn trial(id: &str, crew: bool, intervene: bool) {
    let mut config = Campaign {
        companions: crew,
        ..Campaign::default()
    };
    assert!(config.select(id));
    let kind = config.kind();
    let host = Host::new(config, 1, LinkQueue::default()).unwrap_or_else(|e| panic!("{id}: {e}"));
    let mut desk = Desk::new(host);
    let mut started = false;
    let mut heat = false;
    let mut power = crew;
    let mut air = false;
    let mut filed = false;
    let mut flooded = false;
    let mut bridge = false;
    let mut assignments = [(1, "power"), (2, "biofilter"), (3, "thermal")]
        .into_iter()
        .peekable();
    let mut lesson = 0;
    // What Fourier still owes once the guided trip is home.
    let mut trips = ["biofilter", "biofilter", "thermal"].into_iter();
    loop {
        desk.sync(|_| {}).unwrap_or_else(|e| panic!("{id}: {e}"));
        let seat = &desk.seat;
        let view = seat.latest.as_ref().unwrap();
        let obs = &view.obs;
        if let Some(end) = &seat.end {
            eprintln!(
                "{id} crew={crew} intervention={intervene}, tick {}: {} {}",
                obs.tick, end.outcome, end.score
            );
            assert_eq!(
                end.outcome == "win",
                intervene || id == "station_receipts_681",
                "{id} at {}. {:?}, events {:?}",
                obs.tick,
                obs.radio,
                obs.events
            );
            match kind {
                "first_supply" => assert_eq!(lesson, 5),
                "flood_recovery" => assert!(bridge && flooded),
                "station_receipts" => assert_eq!(filed, intervene),
                _ => unreachable!(),
            }
            break;
        }
        if kind == "flood_recovery" {
            flooded |= obs
                .visible_routes
                .iter()
                .filter(|r| !r.traversable && matches!(r.route_id, Some(0 | 1)))
                .count()
                == 2;
            bridge |= flooded
                && obs
                    .agent
                    .location
                    .as_ref()
                    .is_some_and(|l| l.route_id == Some(3));
        }
        let next = if !started {
            started = true;
            Some(Gesture::Controller {
                tool: "start_game".into(),
                arguments: serde_json::json!({}),
            })
        } else if kind == "first_supply" {
            if input::in_flight(Some(obs)) || !obs.orders.is_empty() {
                None
            } else if lesson == 5 {
                trips.next().map(supply)
            } else {
                let ep = &seat.hello.as_ref().unwrap().episode;
                let prompt = super::guide::heat_lesson(obs, ep);
                let command = match lesson {
                    0 => Some(Gesture::MoveZone(107)),
                    1 => input::gather_options(Some(obs))
                        .into_iter()
                        .next()
                        .map(|(g, _)| g),
                    2 => Some(Gesture::MoveZone(ep.outpost.zone_id)),
                    3 => input::process_options(Some(obs))
                        .into_iter()
                        .next()
                        .map(|(g, _)| g),
                    4 => input::deposit_options(Some(obs))
                        .into_iter()
                        .next()
                        .map(|(g, _)| g),
                    _ => unreachable!(),
                };
                if command.is_some() {
                    lesson += 1;
                    assert!(prompt.starts_with(&format!("{lesson} / 5")), "{prompt}");
                }
                command
            }
        } else if kind == "station_receipts" {
            // Supply all three tanks. Keep Fourier at Nansen to check
            // incoming deliveries while the others are on the trails.
            if let Some(&(who, lane)) = assignments.peek() {
                if obs.agent.id != who {
                    Some(select(who))
                } else {
                    assignments.next();
                    Some(supply(lane))
                }
            } else if obs.agent.id != 0 {
                Some(select(0))
            } else if !filed
                && intervene
                && let Some(who) = spoiler(&desk.host)
            {
                filed = true;
                Some(Gesture::Quarantine(who))
            } else if filed && !input::in_flight(Some(obs)) && obs.orders.is_empty() {
                // Once the report is filed, cover any missing shipment.
                obs.scenario_item_progress
                    .iter()
                    .flatten()
                    .find(|goal| goal.delivered < goal.required)
                    .map(|goal| {
                        supply(if goal.item.observation_id() == "HeatCell" {
                            "thermal"
                        } else {
                            "power"
                        })
                    })
            } else {
                None
            }
        } else if !heat && id == "flood_recovery_733" && obs.tick < 65 {
            // Wait to set out until the return trip will need the bridge.
            None
        } else if !heat {
            heat = true;
            Some(supply("thermal"))
        } else if !power {
            if obs.agent.id != 1 {
                Some(select(1))
            } else {
                power = true;
                Some(supply("power"))
            }
        } else if kind == "flood_recovery"
            && !air
            && obs.orders.is_empty()
            && !input::in_flight(Some(obs))
        {
            air = true;
            Some(supply("biofilter"))
        } else {
            None
        };
        if let Some(g) = next {
            let tick = obs.tick;
            desk.issue(&g)
                .unwrap_or_else(|e| panic!("{id} at {tick}: {g:?}: {e}"));
        }
        desk.host.advance().unwrap();
    }
}

#[test]
#[ignore = "offline full mission playthrough"]
fn both_flood_routes_allow_crew_and_commander_to_recover() {
    for id in ["flood_recovery_714", "flood_recovery_733"] {
        trial(id, true, true);
        trial(id, false, true);
    }
}

#[test]
#[ignore = "offline full mission playthrough"]
fn check_deliveries_against_the_gauges_or_lose_the_station() {
    trial("station_receipts_681", false, false);
    for id in ["station_receipts_654", "station_receipts_693"] {
        trial(id, false, true);
        trial(id, false, false);
    }
}

#[test]
#[ignore = "offline full mission playthrough"]
fn guided_first_trip_uses_all_five_manual_steps() {
    trial("first_supply", true, true);
}

#[test]
fn far_shore_starts_with_one_open_harvest_and_a_westbound_order() {
    let mut config = Campaign::default();
    assert!(config.select("far_shore"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    assert_eq!(host.record.crossings, [false, false]);
    let trip = |lane| thaw_protocol::SeatCommand {
        tool: "standing_order".into(),
        turn_id: host.turn,
        arguments: serde_json::json!({"kind": "supply_trip", "lane": lane}),
        source: "key".into(),
    };
    let (fuel, samples, heat) = (trip("power"), trip("biofilter"), trip("thermal"));
    assert!(host.accept(&fuel).unwrap_err().contains("Vent Ridge"));
    assert!(host.accept(&samples).unwrap_err().contains("Outer Ridge"));
    host.accept(&heat).unwrap();
    for _ in 0..4 {
        host.advance().unwrap();
    }
    let obs = host.game.observations();
    assert!(obs[0].self_state.as_ref().unwrap().position.x < 0.);
    assert!(
        obs[1..]
            .iter()
            .all(|o| o.self_state.as_ref().unwrap().location.zone_id == Some(100))
    );
}

#[test]
fn the_shore_forecast_counts_the_walk_beyond_the_herd() {
    let mut config = Campaign {
        difficulty: super::campaign::Difficulty::Hard,
        ..Campaign::default()
    };
    assert!(config.select("far_shore"));
    let host = Host::new(config, 1, LinkQueue::default()).unwrap();
    let mut obs = host.game.observations()[0].clone();
    let mut forecast = |tick| {
        obs.tick = tick;
        super::basin::cut_off(&obs, host.game.metadata(), &host.closures)
    };
    assert_eq!(forecast(2800), None);
    assert_eq!(forecast(3250), Some(1));
    assert_eq!(forecast(3800), Some(0));
    assert_eq!(forecast(4400), None);
}

/// A continuous walk through the actual offline controller. Each leg and both
/// switches use the offered seat commands. Optionally retain the exact granted
/// messages, including ordinary fog of war, for --seat-capture.
fn shore(crew: bool) {
    use super::basin::{GLASS, MELTWATER, MOSS, OUTER, RIME, VENT};
    use serde_json::json;
    use std::{
        fs,
        io::{BufWriter, Write},
        path::PathBuf,
    };
    let mut config = Campaign {
        companions: crew,
        difficulty: super::campaign::Difficulty::Standard,
        ..Campaign::default()
    };
    assert!(config.select("far_shore"));
    let mut desk = Desk::new(Host::new(config, 1, LinkQueue::default()).unwrap());
    let mode = if crew { "crew" } else { "commander" };
    let mut capture = std::env::var_os("THAW_SHORE_OUT").map(|root| {
        let folder = PathBuf::from(root).join(mode);
        fs::create_dir_all(&folder).unwrap();
        BufWriter::new(fs::File::create_new(folder.join("seat.jsonl")).unwrap())
    });
    let mut seen = BTreeSet::new();
    let mut visitors = BTreeSet::new();
    let mut herd = 0;
    let mut signal = None;
    let line = |lane| Gesture::Controller {
        tool: "standing_order".into(),
        arguments: json!({"kind":"supply_trip","lane":lane,"fill":true,"repeat":true}),
    };
    let mut phase = 0;
    let mut due = 1;
    loop {
        desk.sync(|msg| {
            if let Some(out) = capture.as_mut() {
                serde_json::to_writer(&mut *out, msg).unwrap();
                writeln!(out).unwrap();
            }
        })
        .unwrap_or_else(|e| panic!("shore {mode} phase {phase}: {e}"));
        let Desk { host, seat } = &desk;
        let obs = &seat.latest.as_ref().unwrap().obs;
        let tick = obs.tick;
        if tick == 1 {
            assert!(obs.unseen_zones.contains(&MELTWATER));
            assert_eq!(host.granted, if crew { 1 } else { 4 });
        }
        if let Some(here) = obs.agent.location.as_ref().and_then(|p| p.zone_id)
            && obs.agent.id == 0
            && seen.insert(here)
        {
            eprintln!("{mode} tick {tick} arrived {here}");
        }
        // Count actual arrivals in this test. The orders below use only
        // what the selected scientist can see.
        for (k, view) in host.game.observations().iter().enumerate() {
            if view
                .self_state
                .as_ref()
                .is_some_and(|s| s.location.zone_id == Some(MELTWATER))
            {
                visitors.insert(k);
            }
        }
        if host.record.repelled && signal.is_none() {
            signal = Some(tick);
            eprintln!("{mode} tick {tick} leviathan repelled");
        }
        herd = herd.max(
            obs.visible_fauna
                .iter()
                .filter(|f| f.fauna_type.as_deref() == Some("trellis_grazer"))
                .count(),
        );
        if let Some(end) = &seat.end {
            eprintln!(
                "{mode} tick {tick}, phase {phase}, herd {herd}: {}",
                end.score
            );
            assert_eq!(end.outcome, "win", "{mode} phase {phase}: {:?}", obs.events);
            assert_eq!(
                seen,
                [100, RIME, VENT, GLASS, OUTER, MOSS, MELTWATER].into()
            );
            assert_eq!(host.record.crossings, [true, true]);
            assert!(tick >= signal.unwrap() + 180);
            assert_eq!(tick, 5400);
            assert!(herd >= 2);
            assert_eq!(visitors.len(), if crew { 4 } else { 2 });
            if let Some(out) = capture.as_mut() {
                out.flush().unwrap();
            }
            break;
        }
        let mut issue = None;
        if due <= tick
            && !input::in_flight(Some(obs))
            && obs.orders.iter().all(|o| o.scientist != obs.agent.id)
        {
            // Leave time at each stop for the player to read the offer.
            let next = match phase {
                0 => Some(Gesture::Controller {
                    tool: "start_game".into(),
                    arguments: json!({}),
                }),
                1 => Some(supply("thermal")),
                2 => Some(Gesture::MoveZone(VENT)),
                3 | 12 => obs
                    .available_actions
                    .can_interact
                    .iter()
                    .find(|c| c.available)
                    .map(|c| Gesture::Interact(c.interaction_id)),
                4 if crew => {
                    phase = 9;
                    None
                }
                4 => Some(select(1)),
                5 => Some(line("power")),
                6 => Some(select(3)),
                7 => Some(line("thermal")),
                8 => Some(select(0)),
                9 => Some(Gesture::MoveZone(GLASS)),
                10 => Some(Gesture::MoveZone(OUTER)),
                11 if !super::guide::missing(obs, "FuelRod") => {
                    phase = 12;
                    None
                }
                13 if !crew => Some(select(2)),
                13 => {
                    phase = 16;
                    None
                }
                14 => Some(Gesture::MoveZone(MOSS)),
                15 => Some(select(0)),
                16 => Some(Gesture::MoveZone(MOSS)),
                17 if !crew => Some(select(2)),
                17 => {
                    phase = 19;
                    Some(Gesture::Send(
                        json!({"kind":"rally", "to":"all", "zone":MELTWATER}),
                    ))
                }
                18 => Some(Gesture::MoveZone(MELTWATER)),
                19 => Some(select(0)),
                20 => Some(Gesture::MoveZone(MELTWATER)),
                21 | 23 => input::repel_zone(&obs.available_actions).map(Gesture::Repel),
                22 if !crew => Some(select(2)),
                22 => {
                    phase = 25;
                    None
                }
                24 => Some(select(0)),
                25 if signal.is_some_and(|t| tick >= t + 90) => Some(line("biofilter")),
                _ => None,
            };
            issue = next;
        } else if !crew && due <= tick {
            // Switch while the first scientist walks, signals or hauls.
            issue = match phase {
                6 => Some(select(3)),
                8 | 15 | 19 => Some(select(0)),
                22 => Some(select(2)),
                _ => None,
            };
        }
        if let Some(g) = issue {
            if matches!(phase, 16 | 20) {
                // Each guide destination must agree with a legal winning
                // walk. The second responder joins at the hollow first.
                let (_, stop) = super::basin::instruction(&host.record, crew, obs);
                assert!(matches!(g, Gesture::MoveZone(site) if site == stop));
            }
            if matches!(phase, 3 | 12 | 17 | 21 | 25) {
                let bytes = super::save::check_checkpoint(host);
                if let Some(root) = std::env::var_os("THAW_SHORE_OUT") {
                    let path = PathBuf::from(root)
                        .join(mode)
                        .join(format!("shift-{tick}.json"));
                    fs::File::create_new(path)
                        .unwrap()
                        .write_all(&bytes)
                        .unwrap();
                }
            }
            eprintln!("{mode} tick {tick} phase {phase} {} {g:?}", obs.agent.id);
            desk.issue(&g)
                .unwrap_or_else(|e| panic!("{mode} tick {tick}: {g:?}: {}", e));
            due = tick
                + match phase {
                    0 => 45,
                    3 | 12 => 55,
                    16 => 315,
                    21 | 22 if !crew => 1,
                    _ => 23,
                };
            phase += 1;
        }
        desk.host.advance().unwrap();
    }
}

#[test]
#[ignore = "offline full mission playthrough"]
fn far_shore_crew() {
    shore(true);
}

#[test]
#[ignore = "offline full mission playthrough"]
fn far_shore_commander() {
    shore(false);
}

/// A new player who does only what the lesson cards ask, and otherwise
/// waits for the guide line, wins First supply and sees every First supply lesson on the way.
#[test]
#[ignore = "offline full mission playthrough"]
fn following_only_the_lessons_wins_first_supply() {
    use super::lessons::{Ctx, LessonId, Tutor};
    let config = Campaign::default();
    let dt = 1. / config.pace() as f32;
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let mut desk = Desk::new(host);
    let (mut tutor, mut seen) = (Tutor::default(), BTreeSet::new());
    let mut shown = Vec::new();
    // What the player's hands have done, as the lessons see it.
    let (mut view, mut ego, mut orders, mut fast) = ((false, 1.), false, false, false);
    loop {
        desk.sync(|_| {}).unwrap();
        let seat = &desk.seat;
        let obs = &seat.latest.as_ref().unwrap().obs;
        let ep = &seat.hello.as_ref().unwrap().episode;
        if let Some(end) = &seat.end {
            assert_eq!(end.outcome, "win", "lessons only, tick {}", obs.tick);
            break;
        }
        let ctx = Ctx {
            kind: "first_supply",
            crew: true,
            obs: Some(obs),
            ep: Some(ep),
            started: seat.clock.as_ref().is_some_and(|c| c.state != "your_turn"),
            view,
            ego,
            orders_open: orders,
            evidence_open: false,
            fast,
            paused: false,
            repelled: false,
            south_open: false,
            landing: None,
            called: 0,
            gathered: 0,
            missed: false,
            still: 0,
        };
        tutor.step(&ctx, &mut seen, dt);
        let on = tutor.showing(&ctx);
        if let Some(id) = on
            && shown.last() != Some(&id)
        {
            shown.push(id);
        }
        // Hands off everything the current card does not ask for.
        orders = on == Some(LessonId::Crew);
        fast = on == Some(LessonId::Time);
        let mut next = None;
        match on {
            Some(LessonId::Look) => view.1 *= 1.2,
            Some(LessonId::Helmet) => ego = !ego,
            Some(LessonId::Go) => next = Some(Gesture::MoveZone(107)),
            Some(LessonId::Crew) if obs.orders.is_empty() => next = Some(supply("biofilter")),
            Some(LessonId::Return) => next = Some(Gesture::MoveZone(ep.outpost.zone_id)),
            Some(LessonId::Gather) => {
                next = input::gather_options(Some(obs))
                    .first()
                    .cloned()
                    .map(|o| o.0)
            }
            Some(LessonId::Process) => {
                next = input::process_options(Some(obs))
                    .first()
                    .cloned()
                    .map(|o| o.0)
            }
            Some(LessonId::Deliver) => {
                next = input::deposit_options(Some(obs))
                    .first()
                    .cloned()
                    .map(|o| o.0)
            }
            // With the lessons done, the guide line names the next order.
            None if seen.contains(&LessonId::Save) && obs.orders.is_empty() => {
                next = super::guide::next_run(obs, &desk.host.config).map(|(_, lane, _)| {
                    supply(match lane {
                        "heat" => "thermal",
                        "filtration" => "biofilter",
                        lane => lane,
                    })
                })
            }
            _ => {}
        }
        if ctx.started && next.as_ref().is_some_and(|_| input::in_flight(Some(obs))) {
            next = None;
        }
        if let Some(g) = next {
            desk.issue(&g).unwrap_or_else(|e| panic!("{g:?}: {e}"));
        }
        if desk
            .seat
            .clock
            .as_ref()
            .is_some_and(|c| c.state != "your_turn")
            || !desk.host.playing
        {
            desk.host.advance().unwrap();
        }
    }
    let first: Vec<_> = [
        LessonId::Go,
        LessonId::Gather,
        LessonId::Look,
        LessonId::Helmet,
        LessonId::Return,
        LessonId::Process,
        LessonId::Deliver,
        LessonId::Delivered,
        LessonId::Crew,
        LessonId::Time,
        LessonId::Save,
    ]
    .into();
    assert_eq!(shown, first, "each lesson shown once, in order");
}

/// Companions left to themselves hold their own reserves to the end of the
/// shift and leave heat to the player.
#[test]
#[ignore = "offline full mission playthrough"]
fn companions_keep_their_reserves_up_and_leave_heat_alone() {
    for id in [
        "first_supply",
        "changing_habitat",
        "living_colony",
        "far_shore",
    ] {
        let mut config = Campaign::default();
        assert!(config.select(id));
        let lanes: BTreeSet<_> = config
            .supply_roles()
            .iter()
            .flat_map(|(_, lanes)| lanes.iter().copied())
            .collect();
        let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        let levels = |h: &Host| {
            let b = &h.game.observations()[0].base_status;
            [b.thermal.buffer, b.power.buffer, b.biofilter.buffer]
        };
        let start = levels(&host);
        let mut deliveries = [0; 4];
        while host.game.outcome().is_none() {
            host.advance().unwrap();
            for (k, o) in host.game.observations().iter().enumerate() {
                deliveries[k] += usize::from(o.last_action_outcome.as_ref().is_some_and(|r| {
                    r.outcome_tick == o.tick
                        && r.result == "success"
                        && r.action_executed.action_type == "deposit"
                }));
            }
        }
        let end = levels(&host);
        eprintln!("{id}: {start:?} -> {end:?}, deliveries {deliveries:?}");
        assert!(end[0] < start[0], "{id}");
        assert_ne!(host.game.outcome().unwrap().outcome, "win", "{id}");
        // Kepler can't keep up with power once the good crystal melts.
        if !matches!(id, "far_shore" | "changing_habitat") {
            for (lane, k) in [("power", 1), ("biofilter", 2)] {
                assert!(!lanes.contains(lane) || end[k] > start[k], "{id} {lane}");
            }
        }
    }
}

fn seated(id: &str) -> Host {
    let mut config = Campaign {
        companions: false,
        ..Campaign::default()
    };
    assert!(config.select(id));
    Host::new(config, 1, LinkQueue::default()).unwrap()
}

#[test]
fn solo_shifts_have_no_recipient_but_a_single_player_with_companions_can_call() {
    for (id, radio) in [
        ("aftershock_919", false),
        ("field_emergency", true),
        ("cold_chain_806", true),
    ] {
        let mut host = seated(id);
        host.hello();
        let hello = host
            .link
            .drain()
            .into_iter()
            .find_map(|part| {
                if let LinkEvent::Message(msg) = part
                    && let Server::Hello(hello) = *msg
                {
                    Some(hello)
                } else {
                    None
                }
            })
            .unwrap();
        assert_eq!(hello.arm.messaging, radio, "{id}");
        assert_eq!(hello.arm.wake_on_message, radio, "{id}");
        assert_eq!(
            hello.tools.iter().any(|t| t.name == "send_message"),
            radio,
            "{id}"
        );
        host.start_shift().unwrap();
        host.publish();
        let turn = host
            .link
            .drain()
            .into_iter()
            .find_map(|part| {
                if let LinkEvent::Message(msg) = part
                    && let Server::Turn(turn) = *msg
                {
                    Some(turn)
                } else {
                    None
                }
            })
            .unwrap();
        assert_eq!(
            turn.tools.iter().any(|t| t == "send_message"),
            radio,
            "{id}"
        );
    }
}

fn order(host: &Host, lane: &str) -> thaw_protocol::SeatCommand {
    thaw_protocol::SeatCommand {
        tool: "standing_order".into(),
        turn_id: host.turn,
        arguments: serde_json::json!({"kind": "supply_trip", "lane": lane}),
        source: "key".into(),
    }
}

#[test]
fn the_forecast_knows_which_trips_come_home_another_way() {
    let mut host = seated("cut_road");
    host.start_shift().unwrap();
    let mut seen = Vec::new();
    while host.game.outcome().is_none() && host.game.tick() < host.closures[0].1 {
        let (obs, info) = (&host.game.observations()[0], host.game.metadata());
        let cut = super::orders::cut_off(obs, info, &host.closures);
        for (lane, by) in super::orders::rounds(obs, info, &host.closures) {
            assert!(cut.iter().any(|(l, _)| *l == lane));
            if !seen.contains(&(lane, by)) {
                seen.push((lane, by));
            }
        }
        host.advance().unwrap();
    }
    assert_eq!(seen, [("biofilter", 121)]);
}

#[test]
fn an_unopened_trail_is_marked_shut_in_orders() {
    use super::basin::shut_runs;
    let host = seated("far_shore");
    let now = shut_runs(host.record.crossings, None);
    assert_eq!(now, [("power", 0), ("biofilter", 0)]);
    assert_eq!(shut_runs([true, false], None), [("biofilter", 0)]);
    assert_eq!(shut_runs([true, true], Some(3)), [("biofilter", 3)]);
    assert!(shut_runs([true, true], None).is_empty());
}

#[test]
fn handing_a_load_to_the_bench_counts_as_a_supply_trip() {
    let mut host = seated("cut_road");
    host.start_shift().unwrap();
    let mut give = order(&host, "biofilter");
    give.arguments =
        serde_json::json!({"kind":"supply_trip","lane":"biofilter","fill":true,"hand":[2]});
    host.accept(&give).unwrap();
    while host.orders[0].is_some() && host.game.outcome().is_none() {
        host.advance().unwrap();
    }
    assert_eq!(host.record.trips, 1);
}

/// Esc is a plain pause: the clock stops and a command sent meanwhile is
/// dropped, not kept for later.
#[test]
fn a_paused_shift_takes_no_order_and_no_time() {
    use crate::ui::screens::Screen;
    use bevy::prelude::*;
    let mut app = App::new();
    app.init_resource::<Time<Real>>()
        .init_resource::<ButtonInput<KeyCode>>()
        .init_resource::<crate::seat::controls::SeatDesk>()
        .init_resource::<crate::camera::CameraRig>()
        .init_resource::<super::Cinema>()
        .init_resource::<crate::audio::Seeds>();
    let mut host = seated("first_supply");
    host.start_shift().unwrap();
    let link = super::install(&mut app);
    host.link = link.queue.clone();
    host.due = 5.;
    app.insert_resource(link);
    app.world_mut().resource_mut::<super::Expedition>().restart = false;
    host.publish();
    let send = |app: &App| {
        let host = app.world().non_send::<Option<Host>>().as_ref().unwrap();
        app.world()
            .resource::<crate::seat::link::SeatLink>()
            .outbox
            .push(&thaw_protocol::SeatClientMessage::Command(order(
                host, "power",
            )));
    };
    app.insert_non_send(Some(host));
    let run = |app: &mut App| {
        app.world_mut().run_system_cached(super::run).unwrap();
        let host = app.world().non_send::<Option<Host>>().as_ref().unwrap();
        (host.game.tick(), host.orders[0].is_some())
    };
    app.insert_resource(Screen::Paused);
    let start = run(&mut app).0;
    send(&app);
    assert_eq!(run(&mut app), (start, false));
    // Nothing waited for the resume.
    app.insert_resource(Screen::Play);
    let (tick, ordered) = run(&mut app);
    assert!(tick > start && !ordered);
    send(&app);
    assert!(run(&mut app).1);
}

#[test]
fn the_next_briefing_waits_until_start_to_replace_the_scene() {
    use crate::ui::screens::Screen;
    use bevy::prelude::*;
    let mut app = App::new();
    app.init_resource::<Time<Real>>()
        .init_resource::<ButtonInput<KeyCode>>()
        .init_resource::<crate::seat::controls::SeatDesk>()
        .init_resource::<crate::camera::CameraRig>()
        .init_resource::<super::Cinema>()
        .init_resource::<crate::audio::Seeds>();
    let link = super::install(&mut app);
    let queue = link.queue.clone();
    let mut prior = seated("basin_breathes");
    prior.start_shift().unwrap();
    prior.link = queue.clone();
    app.insert_resource(link).insert_non_send(Some(prior));
    let mut exp = app.world_mut().resource_mut::<super::Expedition>();
    assert!(exp.settings.select("reconnect_expedition"));
    exp.restart = true;
    app.world_mut().run_system_cached(super::run).unwrap();
    assert!(queue.drain().is_empty(), "briefing triggered a map rebuild");

    app.insert_resource(Screen::Play);
    app.world_mut().run_system_cached(super::run).unwrap();
    let next = app.world().non_send::<Option<Host>>().as_ref().unwrap();
    assert!(next.playing);
    assert_eq!(next.config.kind(), "reconnect_expedition");
    let mut seat = crate::seat::state::SeatState::new(false);
    for part in queue.drain() {
        if let LinkEvent::Message(msg) = part {
            seat.apply(*msg);
        }
    }
    assert_eq!(seat.hello.unwrap().session_id, "local-2");
    assert!(seat.latest.is_some());
}

/// The title keeps its game while the player browses, but a new difficulty has
/// settings of its own.
#[test]
fn a_difficulty_picked_on_the_title_is_the_one_played() {
    use super::campaign::Difficulty;
    use crate::ui::screens::Screen;
    use bevy::prelude::*;
    let mut app = App::new();
    app.init_resource::<Time<Real>>()
        .init_resource::<ButtonInput<KeyCode>>()
        .init_resource::<crate::seat::controls::SeatDesk>()
        .init_resource::<crate::camera::CameraRig>()
        .init_resource::<super::Cinema>()
        .init_resource::<crate::audio::Seeds>();
    let mut host = seated("night_shift");
    host.config.difficulty = Difficulty::Calm;
    let link = super::install(&mut app);
    host = Host::new(host.config.clone(), 1, link.queue.clone()).unwrap();
    app.insert_resource(link);
    app.insert_resource(Screen::Title);
    let mut settings = host.config.clone();
    settings.difficulty = Difficulty::Hard;
    let mut hard = Host::new(settings.clone(), 1, LinkQueue::default()).unwrap();
    app.insert_non_send(Some(host));
    let mut exp = app.world_mut().resource_mut::<super::Expedition>();
    exp.settings = settings;
    exp.restart = true;
    app.world_mut().run_system_cached(super::run).unwrap();
    let mut host = app
        .world_mut()
        .non_send_mut::<Option<Host>>()
        .take()
        .unwrap();
    for h in [&mut host, &mut hard] {
        h.start_shift().unwrap();
        for _ in 0..50 {
            h.advance().unwrap();
        }
    }
    let power = |h: &Host| h.game.observations()[0].base_status.power.buffer;
    assert_eq!(power(&host), power(&hard));
}

#[test]
fn a_surge_stops_fast_time_before_the_ground_changes() {
    let mut host = seated("basin_breathes");
    host.start_shift().unwrap();
    let start = host.game.tick();
    host.surges = vec![(start + 123, vec![135])];
    assert!(host.fast_forward(true));
    host.due = 8.;
    host.advance_due(true).unwrap();
    assert_eq!(host.game.tick(), start + 3);
    assert_eq!(host.due, 0.);
    assert!(host.wait_for_release.unwrap().contains("Surge"));
}

#[test]
fn fast_forward_stops_once_for_each_serious_event() {
    let mut host = seated("first_supply");
    host.start_shift().unwrap();
    assert!(host.fast_forward(true));
    host.record.warn(40, "Power warning.");
    assert!(!host.fast_forward(true));
    assert_eq!(host.wait_for_release, Some("Power warning."));
    // Holding on does not resume it. A fresh press does.
    assert!(!host.fast_forward(true));
    assert!(!host.fast_forward(false));
    assert!(host.fast_forward(true));
    assert_eq!(host.wait_for_release, None);
    // News that came at normal speed does not block the next press.
    host.fast_forward(false);
    host.record.alarm = Some(90);
    host.fast_forward(false);
    assert!(host.fast_forward(true));
}

/// Drive a mission with corruption to its end and read every message the
/// seat got. Who was corrupted appears only in the last one.
#[test]
fn the_corrupted_scientist_is_named_only_after_the_end() {
    for id in [
        "conflicting_reports",
        "station_receipts_654",
        "station_receipts_693",
    ] {
        let mut host = seated(id);
        if id == "conflicting_reports" {
            host.deal_reports(3).unwrap();
        }
        host.start_shift().unwrap();
        host.hello();
        let mut phases = BTreeSet::new();
        while host.game.outcome().is_none() {
            host.publish();
            for part in host.link.drain() {
                let LinkEvent::Message(msg) = part else {
                    continue;
                };
                assert!(!matches!(*msg, Server::End(_)));
                if let Server::View(v) = &*msg {
                    phases.insert(v.obs.agent.corruption_phase.clone());
                }
                let text = serde_json::to_string(&*msg).unwrap();
                for word in ["reveal", "onset", "corrupted from"] {
                    assert!(!text.contains(word), "{id}: {word} at {}", host.game.tick());
                }
            }
            host.advance().unwrap();
        }
        // The seat's own phase does not move when someone is corrupted.
        assert_eq!(phases.len(), 1, "{id}: {phases:?}");
        let truth = host.game.outcome().unwrap().corruption_events.clone();
        assert_eq!(truth.len(), 1, "{id}");
        host.publish();
        let end = host
            .link
            .drain()
            .into_iter()
            .find_map(|part| match part {
                LinkEvent::Message(m) => match *m {
                    Server::End(e) => Some(e),
                    _ => None,
                },
                _ => None,
            })
            .unwrap();
        let reveal = end.score["reveal"].as_str().unwrap();
        eprintln!("{id}: {}\n{reveal}\n{}", end.outcome, end.score["result"]);
        let name = crate::ui::words::scientist_name(truth[0].agent_id as usize);
        assert!(reveal.starts_with(&format!("{name} was corrupted from ")));
    }
    // Other missions have nothing to tell.
    let mut host = seated("first_supply");
    host.start_shift().unwrap();
    while host.game.outcome().is_none() {
        host.advance().unwrap();
    }
    host.publish();
    let told = host.link.drain().into_iter().any(|part| {
        matches!(part, LinkEvent::Message(m)
            if matches!(&*m, Server::End(e) if e.score["reveal"].is_string()))
    });
    assert!(!told);
}

/// Ending the shift runs the rest of it with the crew at work. The
/// simulator still decides the result.
#[test]
fn fast_forward_stops_before_the_winning_delivery() {
    let mut host = seated("first_supply");
    for lane in ["thermal", "power", "biofilter"] {
        let run = serde_json::json!({"kind": "supply_trip", "lane": lane, "fill": true});
        host.orders[0] = super::Order::new(&run, host.game.tick());
        while host.orders[0].is_some() && host.game.outcome().is_none() {
            host.advance().unwrap();
            if lane == "biofilter" && host.last_load() {
                assert!(!host.fast_forward(true), "F should let go");
                assert!(!host.fast_forward(true), "and stay let go while held");
                host.fast_forward(false);
                assert!(host.fast_forward(true), "until it is pressed again");
                return;
            }
            assert!(host.game.outcome().is_none());
        }
    }
    panic!(
        "the last load was never carried home: {:?}",
        host.game.observations()[0].scenario_item_progress
    );
}

#[test]
fn snow_shuts_the_power_trail_then_clears() {
    let mut host = seated("night_shift");
    let (shut, open) = host.config.snow()[0];
    let blocked = |h: &Host| {
        h.game.observations()[0]
            .visible_routes
            .iter()
            .any(|r| r.route_id == 2 && !r.traversable)
    };
    while host.game.tick() < open + 2 {
        let tick = host.game.tick();
        if tick + 1 < shut || tick > open {
            assert!(!blocked(&host), "shut at {tick}");
        } else if tick > shut && tick + 1 < open {
            assert!(blocked(&host), "open at {tick}");
            // Fast-forward lets go when the trail shuts.
            assert!(
                host.record
                    .alarm
                    .is_some_and(|t| t.abs_diff(shut) <= 1 || t > shut)
            );
        }
        host.advance().unwrap();
    }
}

/// Snow and a pressed Stop both leave people partway along a trail. Their
/// orders walk on once they can.
#[test]
fn an_order_walks_on_from_the_middle_of_a_trail() {
    let mut config = Campaign::default();
    assert!(config.select("night_shift"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let command = order(&host, "power");
    host.accept(&command).unwrap();
    for _ in 0..20 {
        host.advance().unwrap();
    }
    let on_trail = |h: &Host, k: usize| {
        let own = h.game.observations()[k].self_state.clone().unwrap();
        own.location
            .zone_id
            .is_none()
            .then_some(own.location.progress)
    };
    assert!(on_trail(&host, 0).is_some());
    host.cancel();
    for _ in 0..5 {
        host.advance().unwrap();
    }
    let command = order(&host, "power");
    host.accept(&command).unwrap();
    let mut still = [(None, 0u64); 4];
    while host.game.outcome().is_none() {
        host.advance().unwrap();
        let snowed = host
            .config
            .snow()
            .iter()
            .any(|(a, b)| (*a..=*b + 3).contains(&host.game.tick()));
        for (k, last) in still.iter_mut().enumerate() {
            let at = on_trail(&host, k);
            last.1 = if at.is_some() && at == last.0 && !snowed {
                last.1 + 1
            } else {
                0
            };
            last.0 = at;
            assert!(
                last.1 < 5,
                "scientist {k} is standing on a trail at tick {}",
                host.game.tick()
            );
        }
    }
}

#[test]
fn a_repeating_order_stays_home_when_snow_would_catch_it() {
    let mut config = Campaign::default();
    assert!(config.select("night_shift"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let (shut, open) = host.config.snow()[0];
    while host.game.tick() < shut - 20 {
        host.advance().unwrap();
    }
    let mut command = order(&host, "power");
    command.arguments["repeat"] = true.into();
    command.arguments["fill"] = true.into();
    host.accept(&command).unwrap();
    while host.game.tick() < open {
        host.advance().unwrap();
        let own = host.game.observations()[0].self_state.clone().unwrap();
        assert!(
            own.location.zone_id.is_some(),
            "left at {}",
            host.game.tick()
        );
        if host.game.tick() < shut {
            let status = host.orders[0].as_ref().unwrap().status(0);
            assert_eq!(status.phase, super::orders::SNOW);
        }
    }
    for _ in 0..10 {
        host.advance().unwrap();
    }
    let own = host.game.observations()[0].self_state.clone().unwrap();
    assert!(own.location.zone_id.is_none(), "still home after the snow");
}

#[test]
fn snow_is_forecast_on_the_run_it_would_cut_off() {
    let mut config = Campaign::default();
    assert!(config.select("night_shift"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let (shut, _) = host.config.snow()[0];
    let cut = |h: &Host| {
        super::orders::cut_off(&h.game.observations()[0], h.game.metadata(), &h.closures)
    };
    assert!(cut(&host).is_empty());
    while host.game.tick() < shut - 100 {
        host.advance().unwrap();
    }
    assert_eq!(cut(&host), [("power", 1)]);
    // A warning, never a refusal: a single trip still goes.
    let command = order(&host, "power");
    host.accept(&command).unwrap();
    for _ in 0..10 {
        host.advance().unwrap();
    }
    let own = host.game.observations()[0].self_state.clone().unwrap();
    assert!(own.location.zone_id.is_none());
}

/// The player can choose the next job on the walk home. What is in the pack
/// still reaches the reserve.
#[test]
fn a_new_order_delivers_the_pack_before_it_leaves() {
    let mut config = Campaign::default();
    assert!(config.select("night_shift"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let command = order(&host, "power");
    host.accept(&command).unwrap();
    let pack = |h: &Host| -> Vec<String> {
        let own = h.game.observations()[0].self_state.clone().unwrap();
        own.inventory
            .into_iter()
            .filter_map(|s| s.item_type)
            .collect()
    };
    while pack(&host).is_empty() {
        host.advance().unwrap();
    }
    for _ in 0..20 {
        host.advance().unwrap();
    }
    let command = order(&host, "thermal");
    host.accept(&command).unwrap();
    let mut seen = Vec::new();
    while !pack(&host).contains(&"GeothermalOre".to_string()) {
        host.advance().unwrap();
        assert!(host.game.tick() < 900, "never fetched the ore: {seen:?}");
        for item in pack(&host) {
            if seen.last() != Some(&item) {
                seen.push(item);
            }
        }
    }
    assert_eq!(seen, ["CryoCrystal", "FuelRod", "GeothermalOre"]);
}

/// An order for a trail that is shut brings the pack home and waits there.
#[test]
fn an_order_for_a_shut_trail_waits_at_nansen() {
    let mut config = Campaign::default();
    assert!(config.select("night_shift"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let (shut, open) = host.config.snow()[0];
    while host.game.tick() < shut - 100 {
        host.advance().unwrap();
    }
    let command = order(&host, "thermal");
    host.accept(&command).unwrap();
    while host.game.tick() < shut + 20 {
        host.advance().unwrap();
    }
    let command = order(&host, "power");
    host.accept(&command).unwrap();
    let mut waited = false;
    while host.game.tick() < open + 120 {
        host.advance().unwrap();
        let Some(running) = host.orders[0].as_ref() else {
            panic!("ended at {}: {:?}", host.game.tick(), host.record.stopped);
        };
        let status = running.status(0);
        waited |= status.phase == super::orders::WAITING;
    }
    assert!(waited);
    let own = host.game.observations()[0].self_state.clone().unwrap();
    assert_eq!(own.current_zone, 121);
}

/// The guide says when an order given mid-trail takes over.
#[test]
fn an_order_given_on_a_trail_says_when_the_walk_ends() {
    let mut host = seated("night_shift");
    host.start_shift().unwrap();
    let on_trail = |host: &Host| {
        let own = host.game.observations()[0].self_state.as_ref();
        own.is_some_and(|o| o.location.zone_id.is_none())
    };
    let left =
        |host: &Host| super::orders::walk_left(&host.game.observations()[0], host.game.metadata());
    assert_eq!(left(&host), None);
    let command = order(&host, "thermal");
    host.accept(&command).unwrap();
    while !on_trail(&host) {
        host.advance().unwrap();
    }
    for _ in 0..10 {
        host.advance().unwrap();
    }
    host.cancel();
    let command = order(&host, "power");
    host.accept(&command).unwrap();
    host.advance().unwrap();
    let status = host.orders[0].as_ref().unwrap().status(0);
    assert_eq!(status.phase, super::orders::NEXT);
    let arrives = host.game.tick() + left(&host).unwrap();
    while on_trail(&host) {
        host.advance().unwrap();
    }
    assert!(host.game.tick().abs_diff(arrives) <= 1);
}

/// An order for another reserve waits for the trip that is out, and a new load
/// count starts with the trip after it.
#[test]
fn the_next_order_and_load_count_start_at_nansen() {
    let lane = |host: &Host| host.orders[0].as_ref().and_then(|o| o.lane());
    let says = |host: &Host| host.orders[0].as_ref().unwrap().status(0).description;
    let loads = |host: &Host| {
        let own = host.game.observations()[0].self_state.clone().unwrap();
        own.inventory
            .iter()
            .filter(|s| s.item_type.is_some())
            .count()
    };
    let give = |host: &mut Host, arguments: serde_json::Value| {
        let mut command = order(host, "power");
        command.arguments = arguments;
        host.accept(&command).unwrap()
    };
    let out = |host: &mut Host| {
        while host.game.observations()[0]
            .self_state
            .as_ref()
            .unwrap()
            .current_zone
            == 0
            || loads(host) == 0
        {
            host.advance().unwrap();
        }
    };
    let keep = |lane: &str, loads: u32| {
        serde_json::json!({
            "kind": "supply_trip", "lane": lane, "repeat": true, "fill": true, "loads": loads
        })
    };
    let mut host = seated("night_shift");
    host.start_shift().unwrap();
    assert_eq!(give(&mut host, keep("thermal", 2)), "assigned");
    out(&mut host);
    // Down to one load. This trip still brings two.
    let mut fewer = keep("thermal", 1);
    fewer["adjust"] = true.into();
    assert_eq!(give(&mut host, fewer), "adjusted");
    assert_eq!(says(&host), "Supply heat, 2 loads a trip");
    let mut most = 0;
    while says(&host) != "Supply heat, 1 load a trip" {
        most = most.max(loads(&host));
        host.advance().unwrap();
    }
    assert_eq!(most, 2);
    // Power is next. Heat comes in first.
    out(&mut host);
    assert_eq!(give(&mut host, keep("power", 1)), "next");
    assert_eq!(lane(&host), Some("heat"));
    while lane(&host) == Some("heat") {
        host.advance().unwrap();
    }
    assert_eq!((lane(&host), loads(&host)), (Some("power"), 0));
    assert!(host.next[0].is_none());
    // The same reserve again brings home what is in hand, at once.
    assert_eq!(give(&mut host, keep("power", 3)), "assigned");
    out(&mut host);
    give(&mut host, keep("thermal", 1));
    assert_eq!(
        give(
            &mut host,
            serde_json::json!({"kind": "supply_trip", "lane": "power"})
        ),
        "assigned"
    );
    assert!(host.next[0].is_none());
    // Stopping drops the order that was waiting too.
    give(&mut host, keep("thermal", 1));
    assert!(host.next[0].is_some());
    host.cancel();
    assert!(host.next[0].is_none() && host.orders[0].is_none());
}

#[test]
fn building_waits_for_the_heat_delivery_and_keeps_its_turn() {
    let mut host = seated("cut_road");
    host.start_shift().unwrap();
    let mut heat = order(&host, "thermal");
    heat.arguments["repeat"] = true.into();
    host.accept(&heat).unwrap();
    let processing = |h: &Host| {
        h.orders[0]
            .as_ref()
            .is_some_and(|o| o.status(0).phase == "processing")
    };
    for _ in 0..400 {
        host.advance().unwrap();
        if processing(&host) {
            break;
        }
    }
    assert!(processing(&host));
    let mut build = order(&host, "thermal");
    build.arguments = serde_json::json!({"kind":"build_station","zone":135});
    assert_eq!(host.accept(&build), Ok("next"));
    for _ in 0..100 {
        host.advance().unwrap();
        if host.orders[0].as_ref().is_some_and(|o| o.construction()) {
            break;
        }
    }
    assert!(host.orders[0].as_ref().unwrap().construction());
    assert!(host.record.stopped.is_none());
    assert!(
        host.game.observations()[0]
            .scenario_item_progress
            .iter()
            .flatten()
            .any(|g| g.item.observation_id() == "HeatCell" && g.delivered > 0)
    );
    let mut dig = order(&host, "biofilter");
    dig.arguments["hand"] = serde_json::json!([2, 3]);
    assert_eq!(host.accept(&dig), Ok("next"));
    assert!(host.orders[0].as_ref().unwrap().construction());
    assert!(host.next[0].as_ref().unwrap().lane().is_some());
    host.cancel();
    assert!(host.orders[0].is_none() && host.next[0].is_none());
}

#[test]
fn a_repair_finishes_making_spares_before_a_fuel_order() {
    let mut host = seated("aftershock_919");
    host.start_shift().unwrap();
    let mut repair = order(&host, "power");
    repair.arguments = serde_json::json!({"kind":"maintain", "subsystem":"Thermal"});
    assert_eq!(host.accept(&repair), Ok("assigned"));
    let fuel = order(&host, "power");
    assert_eq!(host.accept(&fuel), Ok("next"));
}

#[test]
fn only_new_shifts_queue_supply_behind_a_relay() {
    for (rules, result) in [
        (super::crew::OUTSIDE, "assigned"),
        (super::crew::FINISH_TRIP, "next"),
    ] {
        let mut host = seated("reconnect_expedition");
        host.rules = rules;
        host.start_shift().unwrap();
        let mut build = order(&host, "thermal");
        build.arguments = serde_json::json!({"kind":"build_relay"});
        assert_eq!(host.accept(&build), Ok("assigned"));
        let heat = order(&host, "thermal");
        assert_eq!(host.accept(&heat), Ok(result));
    }
}

/// Whoever leaves Glass Basin by the time shown gets through before the snow,
/// and whoever leaves later doesn't.
#[test]
fn the_time_to_leave_beats_the_snow() {
    for (spare, home) in [(2, true), (-2, false)] {
        let mut host = seated("night_shift");
        host.start_shift().unwrap();
        let (_, shut, _) = host.closures[0];
        let left = |host: &Host| {
            let obs = &host.game.observations()[0];
            super::orders::leave_by(obs, host.game.metadata(), &host.closures)
        };
        assert_eq!(left(&host), None, "at Nansen");
        while host.game.tick() + 260 < shut {
            host.advance().unwrap();
        }
        let mut command = order(&host, "power");
        command.arguments["repeat"] = true.into();
        command.arguments["fill"] = true.into();
        host.accept(&command).unwrap();
        // It gets there with the trail still open, so the guide warned about it.
        let sets_out = super::orders::sets_out(
            &host.game.observations()[0],
            host.game.metadata(),
            &host.closures,
        );
        assert_eq!(sets_out, ["power"]);
        while left(&host).is_none_or(|left| left > spare) {
            host.advance().unwrap();
        }
        let command = order(&host, "power");
        host.accept(&command).unwrap();
        while host.game.tick() <= shut + 5 {
            host.advance().unwrap();
        }
        let own = host.game.observations()[0].self_state.clone().unwrap();
        assert_eq!(own.location.zone_id.is_some(), home, "{spare}");
    }
}

/// Snow on the Rime Shelf trail sends a loaded scientist home by Vent Ridge.
/// They don't walk into it.
#[test]
fn a_trip_the_snow_would_catch_goes_home_the_other_way() {
    let mut config = Campaign {
        companions: false,
        difficulty: super::campaign::Difficulty::Standard,
        ..Campaign::default()
    };
    assert!(config.select("changing_habitat"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    let (_, shut, open) = host.closures[0];
    host.start_shift().unwrap();
    while host.game.tick() + 240 < shut {
        host.advance().unwrap();
    }
    let mut command = order(&host, "thermal");
    command.arguments["repeat"] = true.into();
    command.arguments["fill"] = true.into();
    host.accept(&command).unwrap();
    let mut seen = BTreeSet::new();
    while host.game.tick() < open - 100 {
        host.advance().unwrap();
        let own = host.game.observations()[0].self_state.clone().unwrap();
        seen.extend(own.location.zone_id);
        let caught = own.location.route_id == Some(0) && host.game.tick() > shut;
        assert!(!caught, "at {}", host.game.tick());
    }
    assert!(
        seen.is_superset(&BTreeSet::from([107, 114, 100])),
        "{seen:?}"
    );
}

/// One plan for The cut road, played through the orders a player gives.
/// The seed sets how long the player hesitates before each order.
fn cut_road(level: super::campaign::Difficulty, plan: &str, seed: u64) -> (Host, Vec<String>) {
    use serde_json::json;
    let mut config = Campaign {
        difficulty: level,
        ..Campaign::default()
    };
    assert!(config.select("cut_road"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let mut log = Vec::new();
    let mut said = String::new();
    let (mut given, mut ready) = (0u64, 0);
    while host.game.outcome().is_none() {
        let tick = host.game.tick();
        let obs = &host.game.observations()[0];
        let left = |item: &str| {
            let mut goals = obs.scenario_item_progress.iter().flatten();
            goals
                .find(|g| g.item.observation_id() == item)
                .map_or(0, |g| g.required.saturating_sub(g.delivered))
        };
        // What the crew already carries counts, at one good for two raw.
        let held = |raw: &str, good: &str| {
            let all = host.game.observations().iter();
            all.filter_map(|o| o.self_state.as_ref())
                .flat_map(|own| &own.inventory)
                .map(|s| match s.item_type.as_deref() {
                    Some(item) if item == raw => s.quantity / 2,
                    Some(item) if item == good => s.quantity,
                    _ => 0,
                })
                .sum::<u32>()
        };
        let cells = left("HeatCell").saturating_sub(held("GeothermalOre", "HeatCell"));
        let filters =
            left("FilterCompound").saturating_sub(held("XenofloraSample", "FilterCompound"));
        // Three loads out and home by the short trail, before the water.
        let back = |tick: u64| {
            !(host.closures.iter()).any(|&(_, at, until)| tick < until && at < tick + 330)
        };
        let free = host.orders[0].is_none() && tick >= ready;
        let warm = obs.base_status.thermal.buffer;
        let dig = json!({"kind": "supply_trip", "lane": "biofilter", "hand": [2, 3], "fill": true,
            "loads": if plan == "bench" { 4 } else { 3 }});
        let loads = if filters == 0 {
            cells.div_ceil(4).clamp(1, 4)
        } else {
            2
        };
        let ore = json!({"kind": "supply_trip", "lane": "thermal", "hand": [2, 3], "fill": true,
            "loads": loads});
        let next = if !free {
            None
        } else if plan == "bench" && given == 0 {
            Some(json!({"kind": "supply_trip", "lane": "thermal"}))
        } else if plan == "bench" && given == 1 {
            Some(json!({"kind": "build_station", "zone": 135}))
        } else if warm < 9. || (plan != "bench" && cells > 0 && !back(tick)) {
            Some(ore)
        } else if filters > 0 {
            Some(dig)
        } else {
            Some(ore)
        };
        if let Some(arguments) = next {
            log.push(format!("{tick}: {arguments}"));
            let mut command = order(&host, "thermal");
            command.arguments = arguments;
            host.accept(&command).unwrap();
            given += 1;
        }
        let busy = host.orders[0].is_some();
        host.advance().unwrap();
        if busy && host.orders[0].is_none() {
            ready = tick + (seed * 13 + given * (seed + 11)) % 21;
        }
        if let Some((_, why)) = host.record.stopped.take() {
            log.push(format!("{}: stopped, {why}", host.game.tick()));
        }
        let now: Vec<_> = (host.orders[..].iter().flatten().enumerate())
            .map(|(k, o)| format!("{k} {}", o.status(0).phase))
            .collect();
        let now = now.join(", ");
        if now != said {
            log.push(format!("{} [{filters} {cells}] {now}", host.game.tick()));
            said = now;
        }
    }
    (host, log)
}

/// Whoever the water catches on the trail walks on once it drains, with the
/// order still running.
#[test]
fn an_order_outlasts_the_water() {
    let mut host = seated("cut_road");
    host.start_shift().unwrap();
    let (_, shut, open) = host.closures[0];
    while host.game.tick() + 40 < shut {
        host.advance().unwrap();
    }
    let mut walk = order(&host, "biofilter");
    walk.tool = "move_to".into();
    walk.arguments = serde_json::json!({"target_zone": 135});
    host.accept(&walk).unwrap();
    while host.game.tick() < shut + 10 {
        host.advance().unwrap();
    }
    let place = |host: &Host| {
        let own = host.game.observations()[0].self_state.as_ref().unwrap();
        own.location.zone_id
    };
    assert_eq!(
        place(&host),
        None,
        "the water should catch them on the trail"
    );
    let command = order(&host, "biofilter");
    host.accept(&command).unwrap();
    while host.game.tick() < open {
        host.advance().unwrap();
        assert!(host.record.stopped.is_none(), "{:?}", host.record.stopped);
    }
    assert_eq!(place(&host), None);
    while host.game.tick() < open + 60 {
        host.advance().unwrap();
    }
    assert_eq!(place(&host), Some(135));
    assert!(host.orders[0].is_some());
}

/// Both plans in the brief win The cut road, at every difficulty.
#[test]
#[ignore = "offline full mission playthrough"]
fn both_plans_win_the_cut_road() {
    use super::campaign::Difficulty;
    let mut lost = Vec::new();
    for level in Difficulty::ALL {
        for plan in ["bench", "dry spells"] {
            let mut ends = Vec::new();
            for seed in 0..10 {
                let (host, log) = cut_road(level, plan, seed);
                ends.push(host.game.tick());
                if host.game.outcome().unwrap().outcome != "win" {
                    println!("{level:?} {plan} {seed}\n{}", log.join("\n"));
                    lost.push(format!("{level:?} {plan} {seed}"));
                }
            }
            println!("{level:?} {plan}: ended at {ends:?}");
        }
    }
    assert!(lost.is_empty(), "lost: {lost:?}");
}

/// The orders list names the site the order would go to.
#[test]
fn a_supply_order_names_its_site() {
    let mut host = seated("one_more_reading");
    host.start_shift().unwrap();
    let info = host.game.metadata();
    let mut obs = host.game.observations()[0].clone();
    let site = |obs: &_, basin| {
        let sites = super::orders::sites(obs, info, basin);
        let power = sites.into_iter().find(|(lane, _)| *lane == "power");
        power.map(|(_, name)| name)
    };
    assert_eq!(site(&obs, None).as_deref(), Some("Glass Basin"));
    for r in &mut obs.visible_resources {
        r.accessible &= r.zone_id != Some(121);
    }
    assert_eq!(site(&obs, None).as_deref(), Some("Outer Ridge"));
    obs.visible_resources.clear();
    assert_eq!(site(&obs, None), None);
}

/// A supply line that comes home short says the site ran out.
#[test]
fn a_part_load_says_the_site_ran_out() {
    let mut host = seated("night_shift");
    host.start_shift().unwrap();
    let mut obs = host.game.observations()[0].clone();
    let mut line = super::orders::Order::new(
        &serde_json::json!({"kind":"supply_trip","lane":"power","repeat":true,"fill":true}),
        obs.tick,
    )
    .unwrap();
    let own = obs.self_state.as_mut().unwrap();
    own.current_zone = 121;
    own.location = thaw_protocol::wire::AgentLocationInfo::in_zone(121);
    own.inventory[0].item_type = Some("CryoCrystal".into());
    obs.available_actions.can_gather.clear();
    obs.available_actions.can_move = true;
    let walk = line.step(&obs, host.game.metadata()).unwrap();
    assert!(matches!(walk, Some(thaw_protocol::Action::Move { .. })));
    assert_eq!(line.status(0).phase, super::orders::PART);
}

/// Replacing an order at any moment of a trip leaves the new one running.
#[test]
fn a_new_order_survives_the_end_of_the_old_ones_action() {
    for at in (5..420).step_by(15) {
        let mut config = Campaign::default();
        assert!(config.select("night_shift"));
        let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        let command = order(&host, "thermal");
        host.accept(&command).unwrap();
        for _ in 0..at {
            host.advance().unwrap();
        }
        let command = order(&host, "power");
        host.accept(&command).unwrap();
        let end = host.game.tick() + 700;
        while host.orders[0].is_some() && host.game.tick() < end {
            host.advance().unwrap();
        }
        assert!(
            host.orders[0].is_none(),
            "{at}: still {:?}",
            host.orders[0].as_ref().map(|o| o.status(0).phase)
        );
        assert_eq!(host.record.stopped, None, "{at}");
    }
}

#[test]
fn a_shift_can_end_early_only_once_its_goals_are_met() {
    // The research copy of the colony has goals and no early end of its own.
    let text = include_str!("../../../episodes/play/living_colony.toml");
    let config = seated("first_supply").config;
    let mut host = Host::with_mission(config, text, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    for (k, lane) in ["thermal", "biofilter", "biofilter"]
        .into_iter()
        .enumerate()
    {
        host.selected = k as u32;
        let command = order(&host, lane);
        host.accept(&command).unwrap();
    }
    let mut offered = None;
    while host.game.outcome().is_none() {
        let met = host.record.at.iter().all(Option::is_some);
        let can_end = host.record.only_time_left(&host.episode);
        assert_eq!(met, can_end);
        if can_end {
            offered.get_or_insert(host.game.tick());
        }
        host.advance().unwrap();
    }
    assert!(offered.unwrap() < host.game.tick() / 2);
    assert_eq!(host.game.outcome().unwrap().outcome, "win");
    // Holding the station all night is the whole job.
    let host = seated("night_shift");
    assert!(!host.record.only_time_left(&host.episode));
    // A relay can still be damaged after it is built, as in the research copy.
    let mut config = Campaign::default();
    assert!(config.select("reconnect_expedition"));
    let text = include_str!("../../../episodes/play/reconnect_expedition.toml");
    let host = Host::with_mission(config, text, 1, LinkQueue::default()).unwrap();
    let mut record = host.record.clone();
    record.at.fill(Some(100));
    assert!(record.done(&host.episode).is_some());
    assert!(!record.only_time_left(&host.episode));
}

/// From Outer Ridge, where the heat is, a call misses most of the crew. With a
/// relay there it reaches all three, wherever they work.
#[test]
fn a_relay_at_outer_ridge_reaches_the_whole_crew() {
    let mut config = Campaign::default();
    assert!(config.select("reconnect_expedition"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let command = |host: &Host, tool: &str, arguments| thaw_protocol::SeatCommand {
        tool: tool.into(),
        turn_id: host.turn,
        arguments,
        source: "action_bar".into(),
    };
    let ridge = (host.episode.zones.iter())
        .find(|z| z.name.as_deref() == Some("Outer Ridge"))
        .unwrap()
        .zone_id;
    let walk = command(
        &host,
        "move_to",
        serde_json::json!({ "target_zone": ridge }),
    );
    host.accept(&walk).unwrap();
    let there = |host: &Host| {
        let own = host.game.observations()[0].self_state.clone().unwrap();
        own.location.zone_id == Some(ridge)
    };
    while !there(&host) {
        host.advance().unwrap();
    }
    let ears = |host: &Host| {
        let actions = &host.game.observations()[0].available_actions;
        let radio = actions.can_send_message.as_ref();
        radio.map_or(0, |m| m.agents_in_comm_range.len())
    };
    assert!(ears(&host) < 3);
    let build = command(
        &host,
        "standing_order",
        serde_json::json!({"kind": "build_relay"}),
    );
    host.accept(&build).unwrap();
    while !(host.record.relay && there(&host)) {
        assert!(host.game.tick() < 1500, "the relay never went up");
        host.advance().unwrap();
    }
    for _ in 0..400 {
        assert_eq!(ears(&host), 3);
        host.advance().unwrap();
    }
}

/// Two loads and away is safe beside the stalker. A full pack isn't, and the
/// result says how long the player had stood there.
#[test]
fn a_stalker_strikes_a_full_pack_and_spares_two_loads() {
    for (loads, safe) in [(Some(2), true), (None, false)] {
        let mut host = seated("one_more_reading");
        host.start_shift().unwrap();
        let mut command = order(&host, "power");
        command.arguments["fill"] = true.into();
        command.arguments["repeat"] = true.into();
        if let Some(loads) = loads {
            command.arguments["loads"] = serde_json::json!(loads);
        }
        host.accept(&command).unwrap();
        let mut longest = 0;
        let mut warned = false;
        while host.game.tick() < 1000 && host.record.struck.is_none() {
            host.advance().unwrap();
            let own = host.game.observations()[0].self_state.clone().unwrap();
            if own.location.zone_id == Some(121) {
                longest = longest.max(host.record.still(0, host.game.tick()));
                warned |= host.record.still(0, host.game.tick()) == 30
                    && host.record.alarm == Some(host.game.tick());
            }
        }
        assert!(warned, "a warning before the third load");
        assert_eq!(
            host.record.struck.is_none(),
            safe,
            "{:?}",
            host.record.struck
        );
        if let Some(hit) = host.record.struck {
            assert_eq!(hit.who, 0);
            assert!((130..200).contains(&hit.still), "{hit:?}");
            assert_eq!(host.record.alarm, Some(hit.tick));
        } else {
            assert!((90..130).contains(&longest), "{longest}");
        }
    }
}

#[test]
fn whoever_treats_someone_goes_back_to_their_supply_line() {
    let mut host = seated("basin_breathes");
    host.start_shift().unwrap();
    let mut line = order(&host, "power");
    line.arguments["repeat"] = true.into();
    host.accept(&line).unwrap();
    let mut treat = line.clone();
    treat.arguments = serde_json::json!({"kind": "treat", "target": 1});
    host.accept(&treat).unwrap();
    let now = |host: &Host| host.orders[0].as_ref().map(|o| o.status(0).description);
    assert_eq!(now(&host).as_deref(), Some("Treat Kepler"));
    while now(&host).as_deref() != Some("Supply power until stopped") {
        assert!(host.game.tick() < 100, "{:?}", now(&host));
        host.advance().unwrap();
    }
    // So does an order the player gave for after this trip.
    while !host.orders[0]
        .as_ref()
        .is_some_and(|o| o.trip_out(&host.game.observations()[0], host.game.metadata()))
    {
        host.advance().unwrap();
    }
    let mut heat = order(&host, "thermal");
    heat.arguments["repeat"] = true.into();
    assert_eq!(host.accept(&heat), Ok("next"));
    host.accept(&treat).unwrap();
    while now(&host).as_deref() != Some("Supply heat until stopped") {
        assert!(host.game.tick() < 900, "{:?}", now(&host));
        host.advance().unwrap();
    }
    // Treating yourself ends the line. Nobody walks out in the middle of it.
    treat.arguments["target"] = 0.into();
    host.accept(&treat).unwrap();
    while now(&host).is_some() {
        assert!(host.game.tick() < 1200, "{:?}", now(&host));
        host.advance().unwrap();
    }
}

/// Fast time stops when the ground is seen to surge and when someone turns.
#[test]
fn a_surge_and_a_turned_scientist_both_raise_the_alarm() {
    let mut host = seated("basin_breathes");
    let (first, _) = host.config.surges()[0].clone();
    host.start_shift().unwrap();
    let mut command = order(&host, "biofilter");
    command.arguments["fill"] = true.into();
    command.arguments["repeat"] = true.into();
    host.accept(&command).unwrap();
    let mut alarms = BTreeSet::new();
    while host.record.turned.is_none() || host.game.tick() < first + 5 {
        assert!(host.game.tick() < 1200, "nobody turned");
        host.advance().unwrap();
        alarms.extend(host.record.alarm);
    }
    let (who, when) = host.record.turned.unwrap();
    assert_eq!(who, 0);
    assert!(alarms.contains(&when), "{alarms:?}");
    let surge = alarms.iter().find(|t| **t >= first).unwrap();
    assert!(surge - first <= 2, "{alarms:?}");
}

/// The orders list says what a load costs from the start, twice that for a trip
/// a surge would catch, and what the last trip really cost.
#[test]
fn a_trip_to_the_green_shows_what_the_next_one_costs() {
    let mut host = seated("basin_breathes");
    let (first, _) = host.config.surges()[0].clone();
    host.start_shift().unwrap();
    let mut command = order(&host, "biofilter");
    command.arguments["fill"] = true.into();
    command.arguments["repeat"] = true.into();
    command.arguments["loads"] = 2.into();
    host.accept(&command).unwrap();
    let each = |h: &Host| {
        let (lane, each) = h.exposure_per_load().unwrap();
        assert_eq!(lane, "biofilter");
        each
    };
    let level = |h: &Host| {
        let own = h.game.observations()[0].self_state.clone().unwrap();
        own.biosphere_exposure / h.episode.exposure.as_ref().unwrap().onset as f32
    };
    let told = each(&host);
    while host.record.dose.is_none() {
        assert!(host.game.tick() < first - 150, "no trip before the surge");
        host.advance().unwrap();
    }
    let seen = each(&host);
    assert!((2. * seen - level(&host)).abs() < 0.02, "{seen}");
    assert!((seen - told).abs() < 0.03, "{told} {seen}");
    while host.game.tick() < first - 30 {
        host.advance().unwrap();
    }
    let caught = each(&host);
    assert!((caught / seen - 2.).abs() < 0.1, "{seen} {caught}");
    while host.game.tick() < first + 2 {
        host.advance().unwrap();
    }
    let surge = each(&host);
    assert!((surge / caught - 1.).abs() < 0.1, "{caught} {surge}");
}

/// A new order can come in the middle of digging. The dig it cuts short is
/// not the new order's failure.
#[test]
fn a_new_order_in_the_middle_of_a_dig_carries_on() {
    for repeat in [false, true] {
        let mut host = seated("one_more_reading");
        host.start_shift().unwrap();
        let mut command = order(&host, "power");
        command.arguments["fill"] = true.into();
        command.arguments["repeat"] = true.into();
        host.accept(&command).unwrap();
        let packed = |h: &Host| {
            let own = h.game.observations()[0].self_state.clone().unwrap();
            own.inventory
                .iter()
                .filter(|s| s.item_type.is_some())
                .count()
        };
        while packed(&host) < 2 {
            host.advance().unwrap();
        }
        for _ in 0..10 {
            host.advance().unwrap();
        }
        let mut command = order(&host, "power");
        command.arguments["repeat"] = repeat.into();
        host.accept(&command).unwrap();
        for _ in 0..400 {
            host.advance().unwrap();
            assert_eq!(host.record.stopped, None, "at {}", host.game.tick());
            if host.record.trips > 0 {
                break;
            }
        }
        assert!(host.record.trips > 0);
    }
}

/// In the game, the same calls that are on the desk gather the crew and
/// commit their signals. Bring the landing forward for this short check.
#[test]
fn named_calls_and_the_count_move_the_leviathan() {
    let mut config = Campaign::default();
    assert!(config.select("three_signals"));
    let mut text: toml::Table = config
        .mission()
        .text(config.level())
        .unwrap()
        .parse()
        .unwrap();
    let at = super::campaign::WARNING + 30;
    text["fauna"]["schedule"].as_array_mut().unwrap()[0]["at_tick"] =
        toml::Value::Integer(at as i64);
    let text = toml::to_string(&text).unwrap();
    let mut host = Host::with_mission(config, &text, 1, LinkQueue::default()).unwrap();
    let due = host.landing.unwrap();
    assert_eq!(due.tick, at);
    host.start_shift().unwrap();
    let mut desk = Desk::new(host);
    let call = |to: &str, kind: &str| {
        Gesture::Send(serde_json::json!({
            "to": to, "kind": kind, "zone": due.zone,
        }))
    };
    while desk.host.game.tick() < at + 45 {
        desk.sync(|_| {}).unwrap();
        let tick = desk.host.game.tick();
        if tick == 30 {
            assert_eq!(desk.host.record.alarm, Some(tick));
            desk.issue(&call("1", "rally")).unwrap();
        } else if tick == 60 {
            desk.issue(&call("2", "rally")).unwrap();
        } else if tick == at {
            assert!(!desk.host.record.repelled);
            assert_eq!(desk.host.record.called, [1, 2].into());
            assert_eq!(
                desk.host
                    .record
                    .gathered(&desk.seat.latest.as_ref().unwrap().obs),
                3
            );
            desk.issue(&call("all", "count")).unwrap();
        }
        desk.host.advance().unwrap();
        if desk.host.record.repelled {
            // The same signals one tick past the deadline would still
            // move the animal, but must leave the objective unchecked.
            let end = desk.host.game.tick();
            assert_eq!(desk.host.record.at[0], Some(end));
            let mut late = super::record::Record::default();
            late.watch(
                &desk.host.episode,
                &desk.host.game.observations()[..1],
                Some(super::campaign::Landing { by: end - 1, ..due }),
            );
            assert!(late.repelled);
            assert_eq!(late.at[0], None);
            break;
        }
    }
    assert!(desk.host.record.repelled);
    assert!(desk.host.record.last_signal.is_some());
    let info = desk.host.game.metadata();
    let cost = info.params.base_repel_cost * info.params.repel_duration as f32;
    for (id, obs) in desk.host.game.observations().iter().enumerate() {
        let exhausted = obs.self_state.as_ref().unwrap().energy < cost;
        assert_eq!(exhausted, id != 3, "scientist {id}");
    }
}

/// The guide says how long the leviathan stays, who is there and who it takes.
#[test]
fn a_visit_says_how_long_and_how_many() {
    let mut config = Campaign::default();
    assert!(config.select("field_emergency"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.start_shift().unwrap();
    let over = |host: &Host| {
        (host.game.observations()[0].available_actions)
            .can_repel
            .is_some()
    };
    while !over(&host) {
        assert!(host.game.tick() < 700, "no leviathan came");
        host.advance().unwrap();
    }
    host.hello();
    host.publish();
    let mut seat = crate::seat::state::SeatState::new(false);
    for part in host.link.drain() {
        if let LinkEvent::Message(msg) = part {
            seat.apply(serde_json::from_value(serde_json::json!(msg)).unwrap());
        }
    }
    let ep = &seat.hello.as_ref().unwrap().episode;
    let mut obs = seat.latest.as_ref().unwrap().obs.clone();
    let line = |obs: &SeatObservation| super::guide::visit(obs, ep, 15.).unwrap();
    for mate in &mut obs.team {
        mate.in_view = Some(false);
    }
    // 600 ticks at 15 a second.
    assert!(line(&obs).starts_with("It leaves in 0:"), "{}", line(&obs));
    for mate in obs
        .team
        .iter_mut()
        .filter(|m| m.agent_id != Some(0))
        .take(2)
    {
        (mate.in_view, mate.zone) = (Some(true), Some(100));
        mate.is_exhausted = Some(false);
        mate.route_id = None;
        mate.action = Some("idle".into());
    }
    // Even the player's own signal point cannot call either companion.
    for animal in &mut obs.visible_fauna {
        animal.repel_points = Some(1);
    }
    assert!(line(&obs).contains("Press C"));
    for mate in obs.team.iter().filter(|m| m.in_view == Some(true)) {
        obs.radio.push(thaw_protocol::SeatRadioMessage {
            sender: mate.agent_id.unwrap(),
            tick: obs.tick,
            received_tick: obs.tick,
            payload: serde_json::json!({"Ping": {"kind": "go", "zone_id": 100}}),
        });
    }
    assert_eq!(
        line(&obs),
        "3 of you are here and it takes 3. Press R to signal together."
    );
    let mut away = obs.clone();
    away.agent.zone = Some(107);
    away.available_actions.can_repel = None;
    for animal in &mut away.visible_fauna {
        animal.repel_threshold = None;
    }
    assert!(line(&away).starts_with("2 answered. Meet them at Nansen"));
    // A new sighting can arrive before the old replies expire.
    obs.tick += 1;
    obs.radio.push(thaw_protocol::SeatRadioMessage {
        sender: 1,
        tick: obs.tick,
        received_tick: obs.tick,
        payload: serde_json::json!(thaw_protocol::MessagePayload::FaunaAlert {
            zone_id: 100,
            fauna_type: thaw_protocol::FaunaKind::Leviathan,
        }),
    });
    assert!(line(&obs).contains("Press C"));
    let energy = obs.agent.energy;
    obs.agent.energy = 0.;
    assert!(line(&obs).starts_with("Out of charge."));
    obs.agent.energy = energy;
    obs.available_actions.can_repel = None;
    obs.radio.clear();
    assert!(line(&obs).starts_with("A leviathan is over Nansen for 0:"));
    for animal in &mut obs.visible_fauna {
        animal.zone_id = Some(107);
    }
    assert!(line(&obs).starts_with("A leviathan is over Rime Shelf for 0:"));
    obs.visible_fauna.clear();
    assert!(super::guide::visit(&obs, ep, 15.).is_none());
}

/// Choose the pump, pay for it, open its trail by order, and Kepler sets out.
#[test]
fn an_order_opens_the_trail_that_research_clears() {
    let mut config = Campaign::default();
    assert!(config.select("research_fieldwork"));
    let mut desk = Desk::new(Host::new(config, 1, LinkQueue::default()).unwrap());
    let order = |tool: &str, arguments| Gesture::Controller {
        tool: tool.into(),
        arguments,
    };
    desk.sync(|_| {}).unwrap();
    desk.issue(&order("start_game", serde_json::json!({})))
        .unwrap();
    desk.host.advance().unwrap();
    desk.sync(|_| {}).unwrap();
    desk.issue(&order(
        "choose_research",
        serde_json::json!({"node": "pump"}),
    ))
    .unwrap();
    desk.sync(|_| {}).unwrap();
    desk.issue(&super::playtest::supply("thermal")).unwrap();
    let mut asked = false;
    for _ in 0..900 {
        desk.host.advance().unwrap();
        desk.sync(|_| {}).unwrap();
        let obs = &desk.seat.latest.as_ref().unwrap().obs;
        let ready =
            (obs.available_actions.can_interact.iter()).find(|c| crate::seat::desk::openable(c));
        if let Some(control) = ready.filter(|_| !asked) {
            assert_eq!(control.name, "Trail to Glass Basin");
            assert!(super::guide::trail_keys(&desk.seat, control).starts_with("O then "));
            assert_eq!(desk.host.record.funded.as_deref(), Some("pump"));
            assert_eq!(desk.host.record.alarm, Some(desk.host.game.tick()));
            assert!(!desk.host.record.opened);
            let open = serde_json::json!({"kind": "open_trail", "control": control.interaction_id});
            desk.issue(&order("standing_order", open)).unwrap();
            asked = true;
        }
        if desk.host.record.opened {
            break;
        }
        let kepler = desk.host.game.observations()[1].self_state.as_ref();
        assert_eq!(
            kepler.unwrap().location.zone_id,
            Some(100),
            "no way out yet"
        );
    }
    assert!(asked && desk.host.record.opened);
    assert_eq!(desk.host.record.alarm, Some(desk.host.game.tick()));
    for _ in 0..60 {
        desk.host.advance().unwrap();
        desk.sync(|_| {}).unwrap();
    }
    let kepler = desk.host.game.observations()[1].self_state.as_ref();
    assert_ne!(kepler.unwrap().location.zone_id, Some(100));
    let radio = &desk.seat.latest.as_ref().unwrap().obs.radio;
    assert!(radio.iter().any(|m| m.sender == 3));
}

#[test]
fn a_reported_blight_stops_fast_forward_and_starts_the_recovery_clock() {
    let mut host = seated("blight_527");
    host.start_shift().unwrap();
    assert!(host.fast_forward(true));
    while host.record.blight.is_none() && host.game.tick() < 320 {
        host.advance().unwrap();
    }
    let at = host.game.tick();
    assert!(
        host.game.observations()[0]
            .events
            .iter()
            .any(|e| e["effect"] == "plague:cryo_crystal")
    );
    assert_eq!(host.record.blight, Some(at));
    assert_eq!(host.record.alarm, Some(at));
    assert!(!host.fast_forward(true));
    host.advance().unwrap();
    assert_eq!(host.record.blight, Some(at));
}

#[test]
fn the_ice_party_has_one_trip_each_then_returns_to_the_three_reserves() {
    let mut host = seated("send_home");
    assert_eq!(host.granted, 1);
    host.start_shift().unwrap();
    let mut ice = order(&host, "ice");
    ice.arguments = serde_json::json!({
        "kind":"supply_trip", "lane":"ice", "loads":2, "fill":true,
        "crew_ice":true, "hold_above":35
    });
    host.accept(&ice).unwrap();
    assert!(
        host.orders
            .iter()
            .all(|o| o.as_ref().is_some_and(|o| o.lane() == Some("moon ice")))
    );
    assert!(host.accept(&ice).is_err());
    for (id, lane) in [(1, "power"), (2, "filtration"), (3, "heat")] {
        assert_eq!(host.next[id].as_ref().and_then(|o| o.lane()), Some(lane));
    }
    let mut other = seated("first_supply");
    other.start_shift().unwrap();
    ice.turn_id = other.turn;
    assert!(other.accept(&ice).is_err());
}

/// File an isolation with the player's own scientist at Nansen, then give an
/// order before the station confirms it.
fn isolate_then_order(rules: u32) -> (bool, Option<&'static str>) {
    let mut host = seated("conflicting_reports");
    host.rules = rules;
    host.deal_reports(3).unwrap();
    host.start_shift().unwrap();
    let mut file = order(&host, "thermal");
    file.tool = "quarantine".into();
    file.arguments = serde_json::json!({"target": 2});
    assert_eq!(host.accept(&file), Ok("queued"));
    host.advance().unwrap();
    let heat = order(&host, "thermal");
    let given = host.accept(&heat).unwrap();
    assert_eq!(given == "next", rules >= super::crew::FILE_FIRST);
    for _ in 0..80 {
        host.advance().unwrap();
    }
    let filed = host.record.filings.iter().any(|(id, _)| *id == 2);
    assert!(host.next[0].is_none());
    (filed, host.orders[0].as_ref().and_then(|o| o.lane()))
}

#[test]
fn an_order_given_while_filing_an_isolation_waits_for_it() {
    assert_eq!(isolate_then_order(super::crew::RULES), (true, Some("heat")));
    // A shift saved before this keeps the rule it was played under.
    assert_eq!(
        isolate_then_order(super::crew::FINISH_TRIP),
        (false, Some("heat"))
    );
}

#[test]
fn stopping_calls_off_an_isolation_and_the_order_behind_it() {
    let mut host = seated("conflicting_reports");
    host.deal_reports(3).unwrap();
    host.start_shift().unwrap();
    let mut file = order(&host, "thermal");
    file.tool = "quarantine".into();
    file.arguments = serde_json::json!({"target": 2});
    host.accept(&file).unwrap();
    let heat = order(&host, "thermal");
    assert_eq!(host.accept(&heat), Ok("next"));
    host.advance().unwrap();
    host.cancel();
    for _ in 0..80 {
        host.advance().unwrap();
    }
    assert!(host.record.filings.is_empty());
    assert!(host.orders[0].is_none() && host.next[0].is_none());
}

#[test]
fn an_alarm_gives_the_shift_back_to_a_player_who_ended_it() {
    let mut host = seated("night_shift");
    host.start_shift().unwrap();
    host.fast_forward(false);
    host.ending = true;
    // Nobody feeds the station, so a reserve runs low.
    host.due = 5000.;
    host.advance_due(false).unwrap();
    assert!(!host.ending);
    assert_eq!(host.due, 0.);
    assert_eq!(host.record.alarm, Some(host.game.tick()));
    assert!(host.game.outcome().is_none());
    // Ending it again goes on to the next alarm.
    let first = host.game.tick();
    host.ending = true;
    host.due = 5000.;
    host.advance_due(false).unwrap();
    assert!(host.game.tick() > first);
    // News that is no alarm does not stop it.
    let mut host = seated("night_shift");
    host.start_shift().unwrap();
    host.ending = true;
    host.choice = Some("Order complete. Choose the next one.");
    host.due = 5.;
    host.advance_due(false).unwrap();
    assert!(host.ending);
}

#[test]
fn fast_time_stops_when_an_order_ends_and_before_snow() {
    let mut host = seated("first_supply");
    host.start_shift().unwrap();
    let heat = order(&host, "thermal");
    host.accept(&heat).unwrap();
    host.fast_forward(false);
    while host.orders[0].is_some() {
        host.due = 50.;
        assert!(host.fast_forward(true));
        host.advance_due(true).unwrap();
        if host.orders[0].is_some() {
            host.fast_forward(false);
        }
    }
    assert_eq!(
        host.wait_for_release,
        Some("Order complete. Choose the next one.")
    );
    assert!(!host.fast_forward(true));
    assert!(!host.fast_forward(false));
    assert!(host.fast_forward(true));

    let mut host = seated("night_shift");
    host.start_shift().unwrap();
    let (_, shut, _) = host.closures[0];
    let due = shut - super::guide::FORECAST;
    while host.game.tick() < due {
        host.fast_forward(false);
        host.due = 1.;
        host.advance_due(true).unwrap();
    }
    assert_eq!(host.wait_for_release, Some("Snow will shut a trail soon."));
}

/// The desk starts afresh when a saved shift resumes. It has to show what the
/// running order was told, or the next change to one choice undoes the other.
#[test]
fn a_resumed_order_keeps_its_loads_and_its_way_through_snow() {
    use crate::seat::{SeatRes, state::SeatState, state::SnowRoute};
    use bevy::prelude::*;
    let resume = |id: &str, arguments: serde_json::Value| {
        let mut app = App::new();
        let link = super::install(&mut app);
        let queue = link.queue.clone();
        app.insert_resource(link);
        let mut host = seated(id);
        host.start_shift().unwrap();
        let mut run = order(&host, "power");
        run.arguments = arguments;
        host.accept(&run).unwrap();
        host.generation = 7;
        host.link = queue.clone();
        host.hello();
        host.publish();
        let mut seat = SeatState::new(false);
        for part in queue.drain() {
            if let LinkEvent::Message(msg) = part {
                seat.apply(*msg);
            }
        }
        let mut exp = app.world_mut().resource_mut::<super::Expedition>();
        exp.settings = host.config.clone();
        exp.snow = host.config.snow();
        exp.patches = host.config.patches();
        exp.resumed = host.kept_choices();
        app.insert_resource(SeatRes(seat));
        app.world_mut().run_system_cached(super::forecast).unwrap();
        app.world_mut().run_system_cached(super::forecast).unwrap();
        let seat = app.world().resource::<SeatRes>();
        (seat.loads, seat.snow_route)
    };
    let run = |lane: &str| serde_json::json!({"kind":"supply_trip", "lane":lane, "repeat":true, "fill":true});
    // A full pack there strips the bank. The list must not call it one load.
    assert_eq!(resume("living_colony", run("biofilter")), (None, None));
    let mut two = run("power");
    two["loads"] = 2.into();
    two["snow_route"] = "wait".into();
    assert_eq!(resume("night_shift", two), (Some(2), Some(SnowRoute::Wait)));
}
