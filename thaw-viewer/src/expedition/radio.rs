//! Companion reports are ordinary, bandwidth-limited notes to Fourier.
//! Only a delivered note can enter the seat's captions or voice queue.

use std::collections::HashSet;
use thaw_protocol::{Action, Message, MessagePayload, MessageTarget, Observation};

#[derive(Default)]
pub struct CompanionRadio {
    sighting: Option<u64>,
    reported: HashSet<&'static str>,
    last_thaw: Option<(u32, f32)>,
    last_power: Option<f32>,
    stopped: bool,
    /// Heat and power are both the player's on this mission.
    both: bool,
    /// Carrying the delivery that needs a research choice first.
    held: bool,
    /// Snow is about to shut the trail for the rest of the shift.
    last_chance: bool,
    /// When the research was paid for, while its trail is still shut.
    paid_at: Option<u64>,
    /// The branch that was funded.
    funded: Option<String>,
    /// Water is about to cover the trail.
    rising: bool,
    /// A trail was under water when this companion last looked.
    wet: bool,
    /// The water has gone and they haven't said so yet.
    drained: bool,
}

const MELT: &str = "There's water running under the old face. If we're going, it's now.";
const DEPART: &str = "Who takes the ice, Fourier? Set Deliver to in Orders and we'll follow it.";
const POWER_STOP: &str = "Power run stopped. Fourier, can you bring the fuel rods?";
const GATED: &str = "Open a trail at Rime Shelf so I can haul crystal.";
const SNOWED_IN: &str = "The trail's snowed under. I'll go when it clears.";
const FILTER_STOP: &str = "Filter run stopped. Fourier, can you bring the filter compounds?";
const PACKED: &str = "Crystal packed. I'll bring it back for fuel rods.";
const POWER: &str = "Power supply is running low.";
const READING: &str = "This crystal has the boundary in it too. I need one more reading.";
const REPAIR: &str = "The relay needs repairs.";
const THAW: &str = "The habitat is thawing.";
const LEVIATHAN: &str = "I see a leviathan.";
const BENCHES: &str = "Margulis and I will work the benches. Hand us whatever you dig.";
const RISING: &str = "It's over the first markers. If you're coming home that way, come now.";
const DRAINED: &str = "Trail's clear. Wet, but clear.";
const LEVEL: &str = "It's level. Hand me the first one.";
const RECEIPTS: &str = "Check the station receipts.";
const POLLUTION: &str = "Pollution is over the limit. I'll keep an eye on the valley.";
const CLEAR: &str = "The valley is back within the pollution limit.";
const HABITAT_SUPPLIES: &str =
    "Kepler is gathering crystal. You’ll need to bring heat and filters home, Fourier.";
const YOUR_CALL: &str = "Kepler has power and Margulis has filters. The rest is your call.";
const YOUR_PATCH: &str = "Kepler has power. Heat and filters are yours, Fourier.";
const RIDGE: &str = "I'm at the ridge. Count on me being slow.";
const RIBS: &str = "That's the second rib. There are five, and I'd like to keep three.";
/// Outer Ridge, the long way out on Three signals.
const OUTER: u32 = 128;
const NO_WAY: &str =
    "Heat is yours, Fourier. Kepler can't reach any crystal until there's a trail open.";
const WHICH: &str = "I've got filters here. Which one are we funding?";
const BENCH: &str = "Thank you. Bring me the ugly ones too.";
const NOT_OPEN: &str = "We've paid for that trail. Somebody still has to go and open it.";
const LAST_CHANCE: &str =
    "Snow's coming in over the new trail. Whatever you want from out there, get it now.";
const HERD: &str = "The herd was here first. Leave them a row.";
const WATER: &str = "I can see the other side. I’d like somebody else to say so too.";
const PACKING: &str = "We could stay another hour. I know. I’m packing.";
const FORAGERS: &str = "Foragers in sight. Get the ore while you can.";

impl CompanionRadio {
    pub fn new(mission: &str) -> Self {
        Self {
            both: mission == "one_more_reading",
            ..Self::default()
        }
    }

    /// What this companion knows about the research: whether their own
    /// delivery waits on a choice, what was funded, whether its trail is still
    /// shut, and whether the forecast shuts it for good.
    pub fn research(
        &mut self,
        tick: u64,
        held: bool,
        funded: Option<&str>,
        opened: bool,
        last_chance: bool,
    ) {
        self.held = held;
        self.last_chance = last_chance && opened;
        self.funded = funded.map(Into::into);
        self.paid_at = match (funded, opened) {
            (Some(_), false) => self.paid_at.or(Some(tick)),
            _ => None,
        };
    }

    /// Whether water is about to cover a trail. Wegener says so each time.
    pub fn water(&mut self, rising: bool) {
        if rising && !self.rising {
            self.reported.remove(RISING);
        }
        self.rising = rising;
    }

    pub fn order_stopped(&mut self) {
        self.stopped = true;
    }

    /// The runs are going again, so the call for help is out of date.
    pub fn resumed(&mut self) {
        self.stopped = false;
    }

    /// Call once per companion and tick, with that companion's observation.
    /// Queue the result alongside the order's action. The simulator decides
    /// whether the transmission gets through and what the recipient hears.
    /// `typed` missions report a leviathan as an alert that says where.
    pub fn report(
        &mut self,
        sender: u32,
        obs: &Observation,
        typed: bool,
        receipts: bool,
        mission: &str,
    ) -> Option<Action> {
        let own = obs.self_state.as_ref()?;
        let here = own.location.zone_id.map(|id| (id, own.zone_thaw_level));
        let warming = matches!((self.last_thaw, here),
            (Some((old_zone, old)), Some((zone, level))) if zone == old_zone && level > old);
        self.last_thaw = here;

        let offer = obs.available_actions.can_send_message.as_ref()?;
        if !offer.agents_in_comm_range.contains(&0) {
            return None;
        }
        if mission == "conflicting_reports" {
            if self.sighting.is_some_and(|at| obs.tick <= at + 300) {
                return None;
            }
            let zone = obs.visible_zones.iter().find(|z| z.has_leviathan)?;
            let payload = MessagePayload::FaunaAlert {
                zone_id: zone.zone_id,
                fauna_type: thaw_protocol::FaunaKind::Leviathan,
            };
            if payload.bandwidth_cost() > offer.bandwidth_remaining {
                return None;
            }
            self.sighting = Some(obs.tick);
            return Some(Action::SendMessage {
                message: Message {
                    sender,
                    tick: obs.tick,
                    payload,
                },
                target: MessageTarget::Broadcast,
            });
        }
        let result = obs
            .last_action_outcome
            .as_ref()
            .filter(|o| o.outcome_tick == obs.tick);
        let completed = |action: &str| {
            result.is_some_and(|o| o.action_executed.action_type == action && o.result == "success")
        };
        let power = &obs.base_status.power;
        let pollution = obs
            .scenario_pollution_progress
            .as_deref()
            .and_then(|goals| goals.first());
        let blocked = if mission == "research_fieldwork" {
            GATED
        } else {
            SNOWED_IN
        };
        let trail_shut = obs
            .visible_routes
            .iter()
            .filter(|r| !r.traversable && r.terrain != "flooded")
            .any(|r| {
                // Kepler's own trail, to the crystal.
                (obs.visible_resources.iter())
                    .filter(|n| n.resource_type == "CryoCrystal")
                    .filter_map(|n| n.zone_id)
                    .any(|zone| zone == r.zone_a || zone == r.zone_b)
            });
        let wet = (obs.visible_routes.iter()).any(|r| !r.traversable && r.terrain == "flooded");
        if wet && !self.wet {
            self.reported.remove(DRAINED);
        }
        let drained = !wet && (self.wet || self.drained);
        self.drained = drained && !self.reported.contains(DRAINED);
        self.wet = wet;
        if trail_shut {
            // Report the cause of the stop once.
            self.stopped = false;
        }
        // Nobody but the player hauls crystal where both runs are theirs.
        let crystal = self.both && self.last_power.is_some_and(|old| power.buffer > old);
        self.last_power = Some(power.buffer);
        let shore = mission == "far_shore";
        let water = shore && own.location.zone_id == Some(super::basin::MELTWATER);
        let three = mission == "three_signals";
        let called = || {
            obs.messages.iter().any(|m| {
                let payload = serde_json::from_value(m.payload.clone());
                m.sender != sender && matches!(payload, Ok(MessagePayload::Rally { .. }))
            })
        };
        let overhead = || obs.visible_zones.iter().any(|z| z.has_leviathan);
        let text = match sender {
            1 if mission == "send_home"
                && obs.tick >= 1050
                && obs.tick < 1400
                && obs.scenario_item_progress.iter().flatten().any(|g| {
                    g.item.observation_id() == "frostglass" && g.delivered < g.required
                })
                && !self.reported.contains(MELT) =>
            {
                MELT
            }
            3 if obs.tick == 1 && mission == "send_home" => DEPART,
            1 if three && own.location.zone_id == Some(OUTER) && called() => RIDGE,
            3 if three && overhead() && !self.reported.contains(RIBS) => RIBS,
            2 if shore
                && own.location.zone_id == Some(super::basin::MOSS)
                && !self.reported.contains(HERD) =>
            {
                HERD
            }
            3 if water && !self.reported.contains(WATER) => WATER,
            1 if water
                && own.inventory.iter().all(|i| i.item_type.is_some())
                && !self.reported.contains(PACKING) =>
            {
                PACKING
            }
            1 if crystal && !self.reported.contains(READING) => READING,
            1 if trail_shut && !self.reported.contains(blocked) => blocked,
            2 if self.held && !self.reported.contains(WHICH) => WHICH,
            2 if self.funded.as_deref() == Some("culture_bench")
                && !self.reported.contains(BENCH) =>
            {
                BENCH
            }
            3 if self.last_chance && !self.reported.contains(LAST_CHANCE) => LAST_CHANCE,
            3 if self.paid_at.is_some_and(|t| obs.tick >= t + 300)
                && !self.reported.contains(NOT_OPEN) =>
            {
                NOT_OPEN
            }
            3 if self.rising && !self.reported.contains(RISING) => RISING,
            3 if self.drained && !self.reported.contains(DRAINED) => DRAINED,
            2 if mission == "cut_road"
                && !self.reported.contains(LEVEL)
                && obs.visible_structures.iter().any(|s| {
                    s.operational
                        && s.structure_type == "FieldStation"
                        && (s.position.x - own.position.x).hypot(s.position.y - own.position.y)
                            <= 20.
                }) =>
            {
                LEVEL
            }
            1 if self.stopped => POWER_STOP,
            2 if self.stopped => FILTER_STOP,
            1 if !shore
                && obs.visible_fauna.iter().any(|f| f.fauna_type == "ore_mite")
                && !self.reported.contains(FORAGERS) =>
            {
                FORAGERS
            }
            2 if pollution.is_some_and(|p| p.current_level > p.max_level)
                && !self.reported.contains(POLLUTION) =>
            {
                POLLUTION
            }
            2 if pollution.is_some_and(|p| p.current_level <= p.max_level)
                && self.reported.contains(POLLUTION)
                && !self.reported.contains(CLEAR) =>
            {
                CLEAR
            }
            1 if power.buffer_max > 0.
                && power.buffer < 0.25 * power.buffer_max
                && !self.reported.contains(POWER) =>
            {
                POWER
            }
            1 if obs
                .visible_structures
                .iter()
                .any(|s| s.structure_type == "CommRelay" && s.health_fraction < 1.)
                && !self.reported.contains(REPAIR) =>
            {
                REPAIR
            }
            // Kepler's recorded processing take is about ore, not crystal.
            1 if completed("gather")
                && own
                    .inventory
                    .iter()
                    .any(|s| s.item_type.as_deref() == Some("CryoCrystal")) =>
            {
                PACKED
            }
            2 if !typed
                && obs
                    .visible_fauna
                    .iter()
                    .any(|f| f.fauna_type.eq_ignore_ascii_case("leviathan"))
                && !self.reported.contains(LEVIATHAN) =>
            {
                LEVIATHAN
            }
            2 if receipts && completed("deposit") => RECEIPTS,
            2 if warming
                && result.is_some_and(|o| {
                    o.action_executed.action_type == "gather"
                        && matches!(o.result.as_str(), "started" | "pending")
                }) =>
            {
                THAW
            }
            // Wegener has no recorded lines in the crew voice bank.
            // What to fetch first is the player's choice there.
            3 if obs.tick == 1 && mission == "changing_habitat" => HABITAT_SUPPLIES,
            3 if obs.tick == 1 && mission == "night_shift" => YOUR_CALL,
            3 if obs.tick == 1 && mission == "living_colony" => YOUR_PATCH,
            3 if obs.tick == 1 && mission == "cut_road" => BENCHES,
            3 if obs.tick == 1 && mission == "research_fieldwork" => NO_WAY,
            3 if obs.tick == 1 && self.both => "Fourier, take heat and power. I'll watch Nansen.",
            3 if obs.tick == 1 => "Fourier, take the thermal run. I'll watch Nansen.",
            _ => return None,
        };
        if self.reported.contains(text) {
            return None;
        }
        let payload = MessagePayload::Note { text: text.into() };
        if payload.bandwidth_cost() > offer.bandwidth_remaining {
            return None;
        }
        self.reported.insert(text);
        Some(Action::SendMessage {
            message: Message {
                sender,
                tick: obs.tick,
                payload,
            },
            target: MessageTarget::Agent(0),
        })
    }
}

/// Wegener, Kepler and Margulis take turns to report the leviathans the crew
/// can see. Whose turn it is follows the count of visits and nothing else, so
/// neither the sender nor the time of a call says anything about them.
#[derive(Default)]
pub struct Lookouts {
    seen: HashSet<u32>,
    /// The visit waiting for its call, by animal.
    due: Option<u32>,
}

impl Lookouts {
    const REPORTERS: [u32; 3] = [3, 1, 2];

    /// Call once a tick with everyone's observations. The call goes out beside
    /// whatever its sender is doing. `sending` says who already has a
    /// transmission of their own to make this tick.
    pub fn report(
        &mut self,
        crew: &[Observation],
        sending: impl Fn(u32) -> bool,
    ) -> Option<(u32, Action)> {
        let overhead = |o: &Observation, id: Option<u32>| {
            (o.visible_fauna.iter())
                .find(|f| f.fauna_type == "leviathan" && id.is_none_or(|id| f.fauna_id == id))
                .map(|f| (f.fauna_id, f.current_zone))
        };
        for (id, _) in crew.iter().filter_map(|o| overhead(o, None)) {
            if self.seen.insert(id) {
                self.due = Some(id);
            }
        }
        let due = self.due?;
        let turn = self.seen.len() - 1;
        // Someone out of sight or out of range passes the turn on.
        let (sender, zone) = (0..Self::REPORTERS.len()).find_map(|n| {
            let id = Self::REPORTERS[(turn + n) % Self::REPORTERS.len()];
            let obs = crew.get(id as usize)?;
            let offer = obs.available_actions.can_send_message.as_ref()?;
            let (_, zone) = overhead(obs, Some(due))?;
            (!offer.agents_in_comm_range.is_empty()).then_some((id, zone))
        })?;
        let payload = MessagePayload::FaunaAlert {
            zone_id: zone,
            fauna_type: thaw_protocol::FaunaKind::Leviathan,
        };
        let obs = &crew[sender as usize];
        let offer = obs.available_actions.can_send_message.as_ref()?;
        if sending(sender) || payload.bandwidth_cost() > offer.bandwidth_remaining {
            return None;
        }
        self.due = None;
        Some((
            sender,
            Action::SendMessage {
                message: Message {
                    sender,
                    tick: obs.tick,
                    payload,
                },
                target: MessageTarget::Broadcast,
            },
        ))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use thaw_sim::local::LocalGame;

    const FIRST: &str = include_str!("../../../episodes/play/first_supply.toml");

    #[test]
    fn only_the_existing_cast_and_exact_phrases_are_voiced() {
        for (sender, text) in [
            (1, POWER_STOP),
            (2, FILTER_STOP),
            (1, FORAGERS),
            (2, POLLUTION),
            (2, CLEAR),
            (1, PACKED),
            (1, POWER),
            (1, REPAIR),
            (2, THAW),
            (2, LEVIATHAN),
            (2, RECEIPTS),
        ] {
            assert!(
                crate::audio::radio::phrases()
                    .iter()
                    .any(|p| p.sender == sender && p.text == text)
            );
        }
    }

    #[test]
    fn a_stopped_order_requests_help_once_when_in_range() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let mut obs = game.observations()[1].clone();
        let mut radio = CompanionRadio::default();
        radio.order_stopped();
        obs.available_actions
            .can_send_message
            .as_mut()
            .unwrap()
            .agents_in_comm_range
            .clear();
        assert!(radio.report(1, &obs, false, true, "").is_none());
        let obs = &game.observations()[1];
        let Some(Action::SendMessage { message, target }) = radio.report(1, obs, false, true, "")
        else {
            panic!("Kepler should ask for help once back in range");
        };
        assert_eq!(target, MessageTarget::Agent(0));
        assert!(
            matches!(message.payload, MessagePayload::Note { text } if text.contains("fuel rods"))
        );
        assert!(radio.report(1, obs, false, true, "").is_none());
    }

    #[test]
    fn a_shut_trail_is_not_a_call_for_help() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let mut obs = game.observations()[1].clone();
        // Snow on a trail Kepler doesn't use is no reason to stop.
        let crystal = (obs.visible_resources.iter())
            .find(|n| n.resource_type == "CryoCrystal")
            .and_then(|n| n.zone_id)
            .unwrap();
        let trail = |r: &thaw_protocol::VisibleRoute| r.zone_a == crystal || r.zone_b == crystal;
        let k = obs.visible_routes.iter().position(trail).unwrap();
        obs.visible_routes[k].traversable = false;
        let mut radio = CompanionRadio::default();
        radio.order_stopped();
        let Some(Action::SendMessage { message, .. }) = radio.report(1, &obs, false, true, "")
        else {
            panic!("Kepler should say the trail is shut");
        };
        assert!(matches!(&message.payload, MessagePayload::Note { text } if text == SNOWED_IN));
        // Research gates need the player to act. Preserve the cost and
        // timing of Kepler's first call when replaying an older shift.
        let mut gated = CompanionRadio::default();
        let mission = "research_fieldwork";
        let Some(Action::SendMessage { message: gate, .. }) =
            gated.report(1, &obs, false, true, mission)
        else {
            panic!("Kepler should point out the trail controls");
        };
        assert_eq!(
            gate.payload.bandwidth_cost(),
            message.payload.bandwidth_cost()
        );
        assert!(matches!(gate.payload, MessagePayload::Note { text } if text == GATED));
        assert!(gated.report(1, &obs, false, true, mission).is_none());
        // Once it clears there is nothing left to ask for.
        obs.visible_routes[k].traversable = true;
        assert!(radio.report(1, &obs, false, true, "").is_none());
    }

    #[test]
    fn wegener_calls_each_flood_and_each_time_it_drains() {
        let game = LocalGame::new(FIRST, None).unwrap();
        let mut obs = game.observations()[3].clone();
        obs.tick = 2;
        let mut radio = CompanionRadio::default();
        let mut said = |rising: bool, wet: bool| {
            obs.visible_routes[0].traversable = !wet;
            obs.visible_routes[0].terrain = if wet { "flooded" } else { "frozen" }.into();
            radio.water(rising);
            match radio.report(3, &obs, false, true, "cut_road") {
                Some(Action::SendMessage { message, .. }) => match message.payload {
                    MessagePayload::Note { text } => Some(text),
                    _ => None,
                },
                _ => None,
            }
        };
        assert_eq!(said(false, false), None);
        for _ in 0..2 {
            assert_eq!(said(true, false).as_deref(), Some(RISING));
            assert_eq!(said(true, false), None);
            assert_eq!(said(false, true), None);
            assert_eq!(said(false, false).as_deref(), Some(DRAINED));
            assert_eq!(said(false, false), None);
        }
    }

    #[test]
    fn radio_respects_the_offer_and_does_not_interrupt_a_move() {
        let mut game = LocalGame::new(FIRST, None).unwrap();
        let mut obs = game.observations()[3].clone();
        let mut radio = CompanionRadio::default();
        let original = obs.available_actions.can_send_message.clone().unwrap();
        obs.available_actions
            .can_send_message
            .as_mut()
            .unwrap()
            .agents_in_comm_range
            .clear();
        assert!(radio.report(3, &obs, false, true, "").is_none());
        obs.available_actions.can_send_message = Some(original);
        obs.available_actions
            .can_send_message
            .as_mut()
            .unwrap()
            .bandwidth_remaining = 1;
        assert!(radio.report(3, &obs, false, true, "").is_none());
        let source = &game.observations()[3];
        let note = radio.report(3, source, false, true, "").unwrap();
        assert!(radio.report(3, source, false, true, "").is_none());
        let target = game.metadata().zones[1].position;
        game.step(vec![(3, Action::Move { target }), (3, note)])
            .unwrap();
        let views = game.observations();
        assert_eq!(views[0].messages.len(), 1);
        assert_eq!(views[0].messages[0].sender, 3);
        assert!(views[1].messages.is_empty() && views[2].messages.is_empty());
        assert_eq!(
            views[3].self_state.as_ref().unwrap().location.kind,
            "on_route"
        );
    }
}
