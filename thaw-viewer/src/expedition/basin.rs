//! The far shore. These destinations and crossing names are in the briefing.
//! Neither the guide nor the companions can read the event schedule.
use super::{
    Expedition, Order,
    crew::supply_run,
    guide::{cargo, missing},
    orders::needed,
};
use crate::seat::{
    desk::{Choice, Mode},
    input,
};
use serde_json::json;
use thaw_protocol::{Action, EpisodeInfo, MessagePayload, Observation, SeatObservation};

pub const RIME: u32 = 107;
pub const VENT: u32 = 114;
pub const GLASS: u32 = 121;
pub const OUTER: u32 = 128;
pub const MOSS: u32 = 135;
pub const MELTWATER: u32 = 142;
const GLASS_TRAIL: u32 = 2;
const MOSS_TRAIL: u32 = 4;

/// The shortest filter run that would get caught in the snow, or zero
/// when the trail is shut. The briefing sends everyone past the herd. A
/// trip to the nearest bank would miss the walk from Moss to the shore.
pub(super) fn cut_off(
    obs: &Observation,
    info: &EpisodeInfo,
    forecast: &[(u32, u64, u64)],
) -> Option<usize> {
    let (_, shut, _) = forecast
        .iter()
        .find(|&&(id, _, until)| id == MOSS_TRAIL && obs.tick < until)?;
    if obs.tick >= *shut {
        return Some(0);
    }
    let speed = obs.own_movement_speed.unwrap_or(info.params.movement_speed);
    let walk = |site| {
        info.routes
            .iter()
            .find(|r| {
                (r.zone_a == MOSS && r.zone_b == site) || (r.zone_b == MOSS && r.zone_a == site)
            })
            .map(|r| (r.length / speed).ceil() as u64)
    };
    let round_trip = 2 * (walk(info.outpost.zone_id)? + walk(MELTWATER)?);
    let mut work = obs
        .own_gather_duration_ticks
        .unwrap_or(info.params.gather_duration);
    if super::orders::station(obs, info) == Some(MOSS) {
        work += obs
            .own_process_duration_ticks
            .unwrap_or(info.params.process_duration);
    }
    (1..=info.inventory_slots as usize)
        .find(|&loads| obs.tick + round_trip + u64::from(work) * loads as u64 > *shut)
}

/// The supply runs that can't come home as they are: one whose trail nobody
/// has opened, then a filter run that snow would catch.
pub(super) fn shut_runs(open: [bool; 2], snow: Option<usize>) -> Vec<(&'static str, usize)> {
    let [glass, moss] = open.map(|open| (!open).then_some(0));
    [("power", glass), ("biofilter", moss.or(snow))]
        .into_iter()
        .filter_map(|(lane, loads)| Some((lane, loads?)))
        .collect()
}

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

/// Each companion remembers only calls delivered to their own radio and
/// whether they have seen the animal on the water.
#[derive(Default, Clone)]
pub(super) struct Party {
    called: bool,
    met: bool,
    returning: bool,
}

impl Party {
    /// Kepler watches the first crossing from Nansen. Margulis takes the second
    /// when it opens and answers a completed signal at the far shore. Both use
    /// their own visible routes and interaction offers.
    pub fn support(
        &mut self,
        id: usize,
        obs: &Observation,
        info: &EpisodeInfo,
        order: &mut Option<Order>,
        keep_supplying: bool,
    ) -> Option<Action> {
        let own = obs.self_state.as_ref()?;
        if obs.messages.iter().any(|m| {
            m.sender == 0
                && matches!(
                    serde_json::from_value::<MessagePayload>(m.payload.clone()),
                    Ok(MessagePayload::Rally {
                        zone_id: MELTWATER,
                        ..
                    })
                )
        }) {
            self.called = true;
        }
        self.met |= obs
            .events
            .iter()
            .any(|e| e["event_type"] == "leviathan_repelled");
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
        let position = |id| {
            info.zones
                .iter()
                .find(|z| z.zone_id == id)
                .map(|z| z.position)
        };
        // Finish the current load before leaving Nansen. A call can reach
        // scientists on the trail as well as those already back.
        if id != 2 && self.called && here != MELTWATER && obs.available_actions.can_move {
            return Some(Action::Move {
                target: position(MELTWATER)?,
            });
        }
        if here == MELTWATER {
            let animal = obs
                .visible_zones
                .iter()
                .find(|z| z.zone_id == here)?
                .has_leviathan;
            self.met |= animal;
            // Someone who was still walking when the animal left can also
            // see the shipment counter go up on the station panel.
            let shipped = obs
                .scenario_item_progress
                .iter()
                .flatten()
                .any(|g| g.item.observation_id() == "FilterCompound" && g.delivered > 0);
            if (self.met || shipped) && !animal {
                self.called = false;
                self.met = false;
                self.returning = true;
                let mut run = Order::new(
                    &json!({"kind":"supply_trip","lane":"biofilter","fill":true}),
                    obs.tick,
                )?;
                run.basin_supply();
                *order = Some(run);
            } else if (id == 2 || self.called)
                && obs
                    .available_actions
                    .can_repel
                    .as_ref()
                    .is_some_and(|o| o.current_repel_points > 0 && o.leviathan_zone == Some(here))
            {
                return Some(Action::Repel { zone: here });
            }
            return None;
        }
        match id {
            3 if !self.returning
                && obs.scenario_item_progress.iter().flatten().any(|g| {
                    g.item.observation_id() == "HeatCell" && g.delivered >= g.required
                })
                && needed(obs, "thermal", "HeatCell") =>
            {
                let mut run = supply_run(obs, "thermal")?;
                run.basin_supply();
                *order = Some(run);
                None
            }

            1 if (open(GLASS_TRAIL) || here == GLASS)
                && (keep_supplying && needed(obs, "power", "FuelRod")
                    || obs.scenario_item_progress.iter().flatten().any(|g| {
                        g.item.observation_id() == "FuelRod" && g.delivered < g.required
                    })) =>
            {
                let mut run = if keep_supplying {
                    Order::new(
                        &json!({"kind":"supply_trip","lane":"power","fill":true}),
                        obs.tick,
                    )?
                } else {
                    Order::new(&json!({"kind":"supply_trip","lane":"power"}), obs.tick)?
                };
                run.basin_supply();
                *order = Some(run);
                None
            }
            2 if !self.returning
                && (open(MOSS_TRAIL) || here == MOSS)
                && obs.available_actions.can_move =>
            {
                // The leviathan drains every suit on the shore. Wait with the
                // herd until Fourier is actually walking along the last trail.
                let target = if here == MOSS {
                    let leader = obs
                        .visible_agents
                        .iter()
                        .find(|a| a.agent_id == 0)?
                        .position;
                    let shore = position(MELTWATER)?;
                    let ahead = (leader.x - own.position.x) * (shore.x - own.position.x)
                        + (leader.y - own.position.y) * (shore.y - own.position.y);
                    if ahead <= 0. {
                        return None;
                    }
                    shore
                } else {
                    position(MOSS)?
                };
                Some(Action::Move { target })
            }
            _ => None,
        }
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
        } else if obs
            .orders
            .iter()
            .any(|o| o.description.starts_with("Supply power"))
        {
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
                "Meet Margulis at Moss Hollow (135), or press O to build a field station there.",
                MOSS,
            )
        } else if crew {
            (
                if obs
                    .visible_structures
                    .iter()
                    .any(|s| s.structure_type == "FieldStation")
                {
                    "The camp is up. Head for Meltwater Basin (142) with Margulis."
                } else {
                    "Go to Meltwater Basin (142) with Margulis. Press C and choose Call everyone."
                },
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
    if missing(obs, "FilterCompound") {
        return (
            "Press O then 6 to bring full packs of filters home from the shore.",
            if here == Some(MELTWATER) {
                100
            } else {
                MELTWATER
            },
        );
    }
    (
        "The shipment is in. Keep all three reserves up until morning.",
        100,
    )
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
        return crossing_key(mode, control.interaction_id, &control.name);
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

/// The open action list keeps its bindings while the scientist walks.
/// Never recommend a number from a newer observation than that list.
fn crossing_key(mode: &Mode, id: u32, name: &str) -> String {
    let Mode::Pick(None, choices) = mode else {
        return format!("Press B and choose {name}.");
    };
    let target = Choice::Do(input::Gesture::Interact(id));
    if let Some(i) = choices.iter().position(|(c, _)| *c == target) {
        return format!("Press {} for {name}.", i + 1);
    }
    format!("Press Esc, then B to refresh Actions and choose {name}.")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn arrival_does_not_change_an_action_key_under_the_player() {
        let old = (Choice::Do(input::Gesture::Interact(2)), "First pump".into());
        let new = (
            Choice::Do(input::Gesture::Interact(7)),
            "Second pump".into(),
        );
        let shown = Mode::Pick(None, vec![old.clone()]);
        assert!(crossing_key(&shown, 7, "Second pump").contains("Esc"));
        let refreshed = Mode::Pick(None, vec![old, new]);
        assert_eq!(
            crossing_key(&refreshed, 7, "Second pump"),
            "Press 2 for Second pump."
        );
    }
}
