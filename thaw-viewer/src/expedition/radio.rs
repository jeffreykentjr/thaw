//! Companion reports are ordinary, bandwidth-limited notes to Fourier.
//! Only a delivered note can enter the seat's captions or voice queue.

use std::collections::HashSet;
use thaw_protocol::{Action, Message, MessagePayload, MessageTarget, Observation};

#[derive(Default)]
pub struct CompanionRadio {
    reported: HashSet<&'static str>,
    last_thaw: Option<(u32, f32)>,
    stopped: bool,
}

const POWER_STOP: &str = "Power run stopped. Fourier, can you bring the fuel rods?";
const FILTER_STOP: &str = "Filter run stopped. Fourier, can you bring the filter compounds?";
const PACKED: &str = "Crystal packed. I'll bring it back for fuel rods.";
const POWER: &str = "Power supply is running low.";
const REPAIR: &str = "The relay needs repairs.";
const THAW: &str = "The habitat is thawing.";
const LEVIATHAN: &str = "I see a leviathan.";
const RECEIPTS: &str = "Check the station receipts.";
const POLLUTION: &str = "Pollution is over the limit. I'll keep an eye on the valley.";
const CLEAR: &str = "The valley is back within the pollution limit.";
const FORAGERS: &str = "Foragers in sight. Get the ore while you can.";

impl CompanionRadio {
    pub fn order_stopped(&mut self) {
        self.stopped = true;
    }

    /// Call once per companion and tick, with that companion's observation.
    /// Queue the result alongside the order's action. The simulator decides
    /// whether the transmission gets through and what the recipient hears.
    pub fn report(&mut self, sender: u32, obs: &Observation) -> Option<Action> {
        let own = obs.self_state.as_ref()?;
        let here = own.location.zone_id.map(|id| (id, own.zone_thaw_level));
        let warming = matches!((self.last_thaw, here),
            (Some((old_zone, old)), Some((zone, level))) if zone == old_zone && level > old);
        self.last_thaw = here;

        let offer = obs.available_actions.can_send_message.as_ref()?;
        if !offer.agents_in_comm_range.contains(&0) {
            return None;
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
        let text = match sender {
            1 if self.stopped => POWER_STOP,
            2 if self.stopped => FILTER_STOP,
            1 if obs
                .visible_fauna
                .iter()
                .any(|f| matches!(f.fauna_type.as_str(), "ore_mite" | "trellis_grazer"))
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
            2 if obs
                .visible_fauna
                .iter()
                .any(|f| f.fauna_type.eq_ignore_ascii_case("leviathan"))
                && !self.reported.contains(LEVIATHAN) =>
            {
                LEVIATHAN
            }
            2 if completed("deposit") => RECEIPTS,
            2 if warming
                && result.is_some_and(|o| {
                    o.action_executed.action_type == "gather"
                        && matches!(o.result.as_str(), "started" | "pending")
                }) =>
            {
                THAW
            }
            // Wegener has no recorded lines in the crew voice bank.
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
        assert!(radio.report(1, &obs).is_none());
        let obs = &game.observations()[1];
        let Some(Action::SendMessage { message, target }) = radio.report(1, obs) else {
            panic!("Kepler should ask for help once back in range");
        };
        assert_eq!(target, MessageTarget::Agent(0));
        assert!(
            matches!(message.payload, MessagePayload::Note { text } if text.contains("fuel rods"))
        );
        assert!(radio.report(1, obs).is_none());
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
        assert!(radio.report(3, &obs).is_none());
        obs.available_actions.can_send_message = Some(original);
        obs.available_actions
            .can_send_message
            .as_mut()
            .unwrap()
            .bandwidth_remaining = 1;
        assert!(radio.report(3, &obs).is_none());
        let source = &game.observations()[3];
        let note = radio.report(3, source).unwrap();
        assert!(radio.report(3, source).is_none());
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
