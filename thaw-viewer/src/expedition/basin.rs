//! The far shore. These destinations and crossing names are in the briefing.
//! Neither the guide nor the companions can read the event schedule.
use super::{
    Expedition, Order,
    guide::{cargo, missing},
};
use crate::seat::{desk::Mode, input};
use serde_json::json;
use thaw_protocol::{Action, EpisodeInfo, Observation, SeatObservation};

pub const RIME: u32 = 107;
pub const VENT: u32 = 114;
pub const GLASS: u32 = 121;
pub const OUTER: u32 = 128;
pub const MOSS: u32 = 135;
pub const MELTWATER: u32 = 142;
const GLASS_TRAIL: u32 = 2;
const MOSS_TRAIL: u32 = 4;

pub fn remember(open: &mut [bool; 2], o: &Observation) {
    for (i, (route, switch)) in [(GLASS_TRAIL, 41), (MOSS_TRAIL, 42)]
        .into_iter()
        .enumerate()
    {
        open[i] |= o
            .visible_routes
            .iter()
            .any(|r| r.route_id == route && r.traversable)
            || o.last_action_outcome.as_ref().is_some_and(|a| {
                a.result == "success"
                    && a.action_executed.action_type == "interact"
                    && a.action_executed.target == Some(switch)
            });
    }
}

/// Kepler watches the first crossing from Nansen. Margulis takes the second
/// when it opens and answers a completed signal at the far shore. Both use
/// their own visible routes and interaction offers.
pub fn support(
    id: usize,
    obs: &Observation,
    info: &EpisodeInfo,
    order: &mut Option<Order>,
) -> Option<Action> {
    let own = obs.self_state.as_ref()?;
    let here = own.location.zone_id?;
    if order.is_some()
        || own.is_exhausted
        || obs
            .last_action_outcome
            .as_ref()
            .is_some_and(|r| matches!(r.result.as_str(), "pending" | "started"))
    {
        return None;
    }
    let open = |route| {
        obs.visible_routes
            .iter()
            .any(|r| r.route_id == route && r.traversable)
    };
    match id {
        1 if (open(GLASS_TRAIL) || here == GLASS)
            && obs
                .scenario_item_progress
                .iter()
                .flatten()
                .any(|g| g.item.observation_id() == "FuelRod" && g.delivered < g.required) =>
        {
            let mut run = Order::new(&json!({"kind":"supply_trip","lane":"power"}), obs.tick)?;
            run.basin_supply();
            *order = Some(run);
            None
        }
        2 if here == MELTWATER => {
            let signal = obs.available_actions.can_repel.as_ref()?;
            (signal.current_repel_points > 0 && signal.leviathan_zone == Some(here))
                .then_some(Action::Repel { zone: here })
        }
        2 if (open(MOSS_TRAIL) || here == MOSS) && obs.available_actions.can_move => {
            // The leviathan drains every suit on the shore. Wait with the
            // herd until Fourier is actually walking along the last trail.
            let at = |id| {
                info.zones
                    .iter()
                    .find(|z| z.zone_id == id)
                    .map(|z| z.position)
            };
            let target = if here == MOSS {
                let leader = obs
                    .visible_agents
                    .iter()
                    .find(|a| a.agent_id == 0)?
                    .position;
                let shore = at(MELTWATER)?;
                let ahead = (leader.x - own.position.x) * (shore.x - own.position.x)
                    + (leader.y - own.position.y) * (shore.y - own.position.y);
                if ahead <= 0. {
                    return None;
                }
                shore
            } else {
                at(MOSS)?
            };
            Some(Action::Move { target })
        }
        _ => None,
    }
}

pub(super) fn instruction(
    record: &super::record::Record,
    crew: bool,
    obs: &SeatObservation,
) -> (&'static str, u32) {
    let here = obs.agent.zone;
    if missing(obs, "HeatCell") {
        return if here == Some(RIME) {
            ("Press G for ore, then head to Station Nansen (100).", 100)
        } else {
            (
                "Rime Shelf (107) lies west. Press O then 1 for a heat trip.",
                RIME,
            )
        };
    }
    if !record.crossings[0] {
        return (
            "Heat powers the pump. Go to Vent Ridge (114) and use B to open Glass Basin.",
            VENT,
        );
    }
    if missing(obs, "FuelRod") {
        return if crew && here == Some(OUTER) {
            (
                "Wait for Kepler's fuel delivery. It powers the control on Outer Ridge.",
                OUTER,
            )
        } else if crew {
            (
                "Kepler has the fuel run. Head through Glass Basin to Outer Ridge (128).",
                OUTER,
            )
        } else if obs.orders.iter().any(|o| o.description == "Supply power") {
            (
                "While the fuel is on its way, send a scientist to Outer Ridge (128).",
                OUTER,
            )
        } else {
            (
                "Glass Basin is open. Send a scientist for crystal with O then 2.",
                GLASS,
            )
        };
    }
    if !record.crossings[1] {
        return (
            "Fuel online. Use B on Outer Ridge (128) to open Moss Hollow.",
            OUTER,
        );
    }
    if !record.repelled {
        return if here == Some(MELTWATER) {
            (
                "Stay at the shore. Signal with R when the leviathan appears.",
                MELTWATER,
            )
        } else if crew && here != Some(MOSS) {
            (
                "Meet Margulis at Moss Hollow (135). Leave the colony for the herd.",
                MOSS,
            )
        } else if crew {
            (
                "Go to Meltwater Basin (142). Margulis follows you to the shore.",
                MELTWATER,
            )
        } else if obs
            .controlled_scientists
            .iter()
            .filter(|c| c.zone == Some(MOSS) || c.zone == Some(MELTWATER))
            .count()
            >= 2
        {
            (
                "Send both to Meltwater Basin (142). Signal quickly. The shore drains energy.",
                MELTWATER,
            )
        } else {
            (
                "Gather two at Moss Hollow (135). Use Tab to switch scientists.",
                MOSS,
            )
        };
    }
    if here == Some(MELTWATER) {
        ("Press O then 3 to bring home three filter compounds.", 100)
    } else {
        (
            "Nansen needs three filter compounds. O then 3 sends a trip to the shore.",
            MELTWATER,
        )
    }
}

pub fn coach(exp: &Expedition, obs: &SeatObservation, mode: &Mode) -> String {
    let (line, destination) = if ["HeatCell", "FuelRod", "FilterCompound"]
        .iter()
        .any(|i| cargo(obs, i))
    {
        (
            "Press D at Station Nansen (100) to deliver your cargo.",
            100,
        )
    } else if ["GeothermalOre", "CryoCrystal", "XenofloraSample"]
        .iter()
        .any(|i| cargo(obs, i))
    {
        (
            "Return to Station Nansen (100) and press P to process your sample.",
            100,
        )
    } else {
        instruction(&exp.record, exp.settings.crew(), obs)
    };
    if matches!(mode, Mode::Target) {
        return format!("Type {destination} for the next stop, then press Enter.");
    }
    if let Some(control) = obs
        .available_actions
        .can_interact
        .iter()
        .find(|c| c.available)
    {
        return format!("Press B and choose {}.", control.name);
    }
    line.into()
}

pub fn signal(exp: &Expedition, obs: &SeatObservation) -> String {
    let sent = obs
        .available_actions
        .can_repel
        .as_ref()
        .and_then(|o| o["current_repel_points"].as_u64())
        .unwrap_or_default();
    let waiting = exp.record.responders.contains(&obs.agent.id) || input::in_flight(Some(obs));
    let action = match (waiting, exp.settings.crew()) {
        (true, true) => "Stay on the shore while Margulis answers.",
        (true, false) => "Use Tab and send the second signal with R from Meltwater Basin.",
        (false, true) => "Press R. Margulis will answer your signal at the shore.",
        (false, false) => "Press R. Two scientists must signal here in quick succession.",
    };
    format!("{sent} / 2    {action}")
}
