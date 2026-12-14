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
