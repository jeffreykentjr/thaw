//! Optional playthroughs. The script knows the map names, but can act only
//! through the player's seat, its enabled gestures and the host's command path.
use super::{Campaign, Host, LinkEvent, LinkQueue, Server, campaign::CHAPTERS};
use crate::seat::{
    input::{self, Gesture, Offer},
    state::SeatState,
};
use std::collections::BTreeSet;
use thaw_protocol::{SeatEpisode, SeatObservation};

fn slot(obs: &SeatObservation, item: &str) -> Option<u32> {
    obs.agent
        .inventory
        .iter()
        .find(|s| {
            s.quantity > 0.
                && s.item
                    .as_ref()
                    .is_some_and(|i| i.eq_ignore_ascii_case(item))
        })
        .map(|s| s.slot)
}

fn make(obs: &SeatObservation, home: u32, site: u32, raw: &str) -> Option<Gesture> {
    if let Some(input) = slot(obs, raw) {
        if obs.agent.zone != Some(home) {
            return Some(Gesture::MoveZone(home));
        }
        return input::process_options(Some(obs))
            .into_iter()
            .find_map(|(g, _)| match g {
                Gesture::Process { slot, .. } | Gesture::ProcessRecipe { slot, .. }
                    if slot == input =>
                {
                    Some(g)
                }
                _ => None,
            });
    }
    if obs.agent.zone != Some(site) {
        return Some(Gesture::MoveZone(site));
    }
    let node = obs.available_actions.can_gather.iter().find(|g| {
        g.resource_type
            .as_ref()
            .is_some_and(|r| r.eq_ignore_ascii_case(raw))
    })?;
    Some(Gesture::Gather(node.node_id?))
}

fn decide(mission: &str, obs: &SeatObservation, ep: &SeatEpisode, opened: bool) -> Option<Gesture> {
    if input::in_flight(Some(obs)) {
        return None;
    }
    let a = &obs.available_actions;
    let home = ep.outpost.zone_id;
    let zone = |name| {
        ep.zones
            .iter()
            .find(|z| z.name.as_deref() == Some(name))
            .unwrap()
            .zone_id
    };
    if let Some(id) = input::repel_zone(a) {
        return Some(Gesture::Repel(id));
    }
    if mission == "reconnect_expedition" {
        let relay = &obs.scenario_structure_progress.as_ref()?[0];
        if relay.built {
            return a
                .can_repair
                .first()
                .map(|b| Gesture::Repair(b.structure_id));
        }
        for (raw, good) in [("obsidian", "ceramic"), ("silica", "glass")] {
            if slot(obs, good).is_none() {
                return make(obs, home, home, raw);
            }
        }
        if obs.agent.zone != Some(relay.zone_id) {
            return Some(Gesture::MoveZone(relay.zone_id));
        }
        let position = &a.can_build.as_ref()?.position;
        return Some(Gesture::Build {
            structure_type: "CommRelay".into(),
            x: position.x,
            y: position.y,
        });
    }
    let goal = obs
        .scenario_item_progress
        .as_ref()?
        .iter()
        .find(|g| g.delivered < g.required)?;
    let item = goal.item.observation_id();
    if let Some(index) = slot(obs, &item) {
        return input::deposit_options(Some(obs))
            .into_iter()
            .find_map(|(g, _)| match g {
                Gesture::Deposit { slot, .. } if slot == index => Some(g),
                _ => None,
            });
    }
    if mission == "research_fieldwork" && item == "FuelRod" && !opened {
        let camp = zone("Gate camp");
        if obs.agent.zone != Some(camp) {
            return Some(Gesture::MoveZone(camp));
        }
        let control = a.can_interact.iter().find(|c| c.available)?;
        return Some(Gesture::Interact(control.interaction_id));
    }
    let raw = match item.as_str() {
        "HeatCell" => "GeothermalOre",
        "FuelRod" => "CryoCrystal",
        "FilterCompound" => "XenofloraSample",
        _ => panic!("Unexpected shipment {item}"),
    };
    let site = match (mission, item.as_str()) {
        ("living_colony", "HeatCell") => "Mineral ledge",
        ("living_colony", _) => "Trellis grove",
        ("research_fieldwork", "HeatCell") => "Gate camp",
        ("research_fieldwork", "FuelRod") => "Crystal crossing",
        ("research_fieldwork", _) => "Living basin",
        ("field_emergency", _) => "Basin Site 2",
        ("changing_habitat" | "conflicting_reports", _) => "Valley Site 1",
        _ => panic!("Unexpected chapter {mission}"),
    };
    make(obs, home, zone(site), raw)
}

fn play(mission: &str, required: &[&str], helper: Option<usize>) {
    let config = Campaign {
        chapter: CHAPTERS.iter().position(|c| c.id == mission).unwrap(),
        companions: helper.is_some(),
        ..Campaign::default()
    };
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    let mut seat = SeatState::new(false);
    let mut used = BTreeSet::new();
    let mut companion_delivered = false;
    host.hello();
    loop {
        host.publish();
        for part in host.link.drain() {
            if let LinkEvent::Message(msg) = part {
                if let Server::Error(e) = &*msg {
                    panic!("{mission}: {}", e.text);
                }
                seat.apply(*msg);
            }
        }
        if let Some(end) = &seat.end {
            assert_eq!(end.outcome, "win", "{mission}, tools used {used:?}");
            if let Some(k) = helper {
                assert_eq!(host.granted, 1);
                assert!(
                    companion_delivered,
                    "{mission}: scientist {k} never delivered"
                );
                let messages = &seat.latest.as_ref().unwrap().obs.radio;
                let observer = (3 - k) as u32;
                assert!(
                    messages.iter().any(|m| m.sender == observer),
                    "{mission}: no field report"
                );
            }
            for &tool in required {
                assert!(used.contains(tool), "{mission} skipped {tool}");
            }
            break;
        }
        let hello = seat.hello.as_ref().unwrap();
        let view = seat.latest.as_ref().unwrap();
        let turn = seat.open_turn().unwrap();
        assert!(view.tick <= hello.episode.max_ticks.unwrap(), "{mission}");
        let next = if used.is_empty() {
            Some(Gesture::Controller {
                tool: "start_game".into(),
                arguments: serde_json::json!({}),
            })
        } else if helper.is_some() {
            // Fourier gets a single heat order. In the valley the site first
            // needs a visit to thaw the ore. Leave the other shipment to the crew.
            if used.contains("standing_order") || input::in_flight(Some(&view.obs)) {
                None
            } else if mission == "changing_habitat" && !used.contains("move_to") {
                decide(mission, &view.obs, &hello.episode, false)
            } else if mission == "changing_habitat"
                && !view
                    .obs
                    .available_actions
                    .can_gather
                    .iter()
                    .any(|g| g.resource_type.as_deref() == Some("GeothermalOre"))
            {
                None
            } else {
                Some(Gesture::Controller {
                    tool: "standing_order".into(),
                    arguments: serde_json::json!({"kind":"supply_trip","lane":"thermal"}),
                })
            }
        } else {
            decide(
                mission,
                &view.obs,
                &hello.episode,
                used.contains("interact"),
            )
        };
        if let Some(g) = next {
            let offer = Offer {
                tools: &turn.tools,
                arm: &hello.arm,
                obs: Some(&view.obs),
            };
            offer.gesture(&g, &hello.episode).unwrap_or_else(|e| {
                panic!("{mission} at tick {}: {g:?}: {}", view.tick, e.words())
            });
            let call = g.call();
            let message = seat
                .answer(turn.turn_id, &call.tool, call.arguments, g.source(false))
                .unwrap();
            used.insert(call.tool);
            assert!(host.request(message));
        }
        host.advance().unwrap();
        if let Some(k) = helper {
            // This assertion is independent of the player's decision path.
            let obs = &host.game.observations()[k];
            companion_delivered |= obs.last_action_outcome.as_ref().is_some_and(|o| {
                o.outcome_tick == obs.tick
                    && o.result == "success"
                    && o.action_executed.action_type == "deposit"
            });
        }
    }
}

macro_rules! playthrough {
    ($mission:ident, $($tool:literal),+) => {
        #[test]
        #[ignore = "offline full mission playthrough"]
        fn $mission() {
            play(stringify!($mission), &[$($tool),+], None);
        }
    };
}

playthrough!(changing_habitat, "deposit");
playthrough!(living_colony, "deposit");
playthrough!(field_emergency, "deposit", "repel");
playthrough!(research_fieldwork, "interact", "deposit");
playthrough!(reconnect_expedition, "process", "build", "repair");
playthrough!(conflicting_reports, "deposit");

#[test]
#[ignore = "offline full mission playthrough"]
fn companions_complete_the_valley_and_colony_shipments() {
    play("changing_habitat", &["move_to", "standing_order"], Some(1));
    play("living_colony", &["standing_order"], Some(2));
}

#[test]
fn every_authored_case_starts_on_the_selected_board() {
    for chapter in CHAPTERS
        .iter()
        .chain(super::campaign::CHALLENGES.iter().flatten())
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
        assert_eq!(
            host.granted,
            if host.config.kind() == "flood_recovery" {
                1
            } else {
                4
            }
        );
    }
}

fn trial(id: &str, crew: bool, intervene: bool) {
    let mut config = Campaign {
        companions: crew,
        ..Campaign::default()
    };
    assert!(config.select(id));
    let kind = config.kind();
    let mut host =
        Host::new(config, 1, LinkQueue::default()).unwrap_or_else(|e| panic!("{id}: {e}"));
    let mut seat = SeatState::new(false);
    let mut started = false;
    let mut heat = false;
    let mut power = crew;
    let mut filed = false;
    let mut responders = BTreeSet::new();
    let mut flooded = false;
    let mut bridge = false;
    let mut lesson = 0;
    host.hello();
    loop {
        host.publish();
        for part in host.link.drain() {
            if let LinkEvent::Message(msg) = part {
                if let Server::Error(e) = &*msg {
                    panic!("{id}: {}", e.text);
                }
                seat.apply(*msg);
            }
        }
        let view = seat.latest.as_ref().unwrap();
        let obs = &view.obs;
        if let Some(end) = &seat.end {
            eprintln!(
                "{id} crew={crew} intervention={intervene}, tick {}: {} {}",
                obs.tick, end.outcome, end.score
            );
            assert_eq!(
                end.outcome == "win",
                intervene,
                "{id} at {}. {:?}, events {:?}",
                obs.tick,
                obs.radio,
                obs.events
            );
            match kind {
                "first_supply" => assert_eq!(lesson, 5),
                "flood_recovery" => assert!(bridge && flooded),
                "station_receipts" => assert_eq!(filed, intervene),
                "three_signals" => assert_eq!(responders.len(), if intervene { 3 } else { 2 }),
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
        let select = |n: u32| Gesture::Controller {
            tool: "select_scientist".into(),
            arguments: serde_json::json!({"scientist":n}),
        };
        let supply = |lane: &str| Gesture::Controller {
            tool: "standing_order".into(),
            arguments: serde_json::json!({"kind":"supply_trip","lane":lane}),
        };
        let next = if !started {
            started = true;
            Some(Gesture::Controller {
                tool: "start_game".into(),
                arguments: serde_json::json!({}),
            })
        } else if kind == "first_supply" {
            if lesson == 5 || input::in_flight(Some(obs)) {
                None
            } else {
                let ep = &seat.hello.as_ref().unwrap().episode;
                let prompt = super::guide::heat_lesson(obs, ep);
                let command = match lesson {
                    0 => Some(Gesture::MoveZone(114)),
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
        } else if kind != "station_receipts" && !heat {
            heat = true;
            Some(supply("thermal"))
        } else if !power {
            if kind != "station_receipts" && obs.agent.id != 1 {
                Some(select(1))
            } else {
                power = true;
                Some(supply("power"))
            }
        } else if kind == "three_signals"
            && responders.len() < if intervene { 3 } else { 2 }
            && let Some(zone) = input::repel_zone(&obs.available_actions)
        {
            if responders.contains(&obs.agent.id) {
                Some(select((obs.agent.id + 1) % 4))
            } else if !input::in_flight(Some(obs))
                && obs.orders.iter().all(|o| o.scientist != obs.agent.id)
            {
                responders.insert(obs.agent.id);
                Some(Gesture::Repel(zone))
            } else {
                None
            }
        } else if kind == "station_receipts"
            && !filed
            && intervene
            && let Some(report) = super::guide::conflict(obs)
        {
            filed = true;
            eprintln!(
                "{id}: alert {} from {} at {}, no leviathan seen in {}",
                report.sent, report.sender, obs.tick, report.zone
            );
            Some(Gesture::Quarantine(report.sender))
        } else {
            None
        };
        if let Some(g) = next {
            let hello = seat.hello.as_ref().unwrap();
            let turn = seat.open_turn().unwrap();
            Offer {
                tools: &turn.tools,
                arm: &hello.arm,
                obs: Some(obs),
            }
            .gesture(&g, &hello.episode)
            .unwrap_or_else(|e| panic!("{id} at {}: {g:?}: {}", obs.tick, e.words()));
            let call = g.call();
            let message = seat
                .answer(turn.turn_id, &call.tool, call.arguments, g.source(false))
                .unwrap();
            assert!(host.request(message));
        }
        host.advance().unwrap();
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
fn three_signals_needs_three_distinct_responders() {
    for id in ["three_signals_229", "three_signals_251"] {
        trial(id, false, true);
        trial(id, false, false);
    }
}

#[test]
#[ignore = "offline full mission playthrough"]
fn compare_the_claim_to_direct_observation_or_lose_the_station() {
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
fn lack_of_sight_does_not_contradict_a_radio_alert() {
    use thaw_protocol::{FaunaKind, MessagePayload, SeatRadioMessage};
    let mut config = Campaign::default();
    assert!(config.select("station_receipts_654"));
    let mut host = Host::new(config, 1, LinkQueue::default()).unwrap();
    host.hello();
    host.publish();
    let mut obs = host
        .link
        .drain()
        .into_iter()
        .find_map(|part| {
            if let LinkEvent::Message(msg) = part
                && let Server::View(v) = *msg
            {
                Some(v.obs)
            } else {
                None
            }
        })
        .unwrap();
    let zone = obs.world[0].zone_id.unwrap();
    obs.radio.push(SeatRadioMessage {
        sender: 1,
        tick: obs.tick,
        received_tick: obs.tick,
        payload: serde_json::json!(MessagePayload::FaunaAlert {
            zone_id: zone,
            fauna_type: FaunaKind::Leviathan
        }),
    });
    assert!(super::guide::conflict(&obs).is_some());
    obs.world[0].has_leviathan = Some(true);
    assert!(super::guide::conflict(&obs).is_none());
    obs.world.clear();
    assert!(super::guide::conflict(&obs).is_none());
}
