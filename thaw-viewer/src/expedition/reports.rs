//! A shift of Conflicting reports has one private draw. The player's seat sees
//! the same map, goals and radio conditions no matter which schedule it picks.
use super::{Host, LocalGame, Order, orders};
use serde_json::json;
use std::hash::{BuildHasher, RandomState};
use thaw_protocol::Observation;

pub(super) const SHIFTS: &str = include_str!("../../missions/conflicting_reports.shifts.toml");

pub(super) fn draw() -> u64 {
    RandomState::new().hash_one("Conflicting reports")
}

/// Consecutive triples use one simulation seed for the three schedules. This
/// also lets the lab compare the same radio noise and map before the onset.
pub(super) fn resolve(text: &str, number: u64) -> Result<String, String> {
    let mut config: toml::Table = text
        .parse()
        .map_err(|e| format!("Conflicting reports: {e}"))?;
    let draw = config
        .get_mut("corruption")
        .and_then(|c| c.get_mut("schedule_draw"))
        .and_then(toml::Value::as_table_mut)
        .ok_or("Missing shift schedule")?;
    if let Some(key) = [None, Some("late"), Some("unaffected")][(number % 3) as usize] {
        let mut shifts: std::collections::BTreeMap<String, toml::Table> =
            toml::from_str(SHIFTS).map_err(|e| format!("Conflicting reports shifts: {e}"))?;
        draw.extend(shifts.remove(key).ok_or("Missing shift override")?);
    }
    config.insert("seed".into(), ((number / 3) as i64).into());
    toml::to_string(&config).map_err(|e| e.to_string())
}

impl Host {
    /// The title preview never draws a shift. A fresh launch and a resume
    /// both replace that preview before the first command is played.
    pub(super) fn deal_reports(&mut self, number: u64) -> Result<(), String> {
        let source = self.config.mission().source(self.config.level())?;
        self.game = LocalGame::new(&resolve(&source, number)?, None)?;
        self.report_shift = Some(number);
        Ok(())
    }
}

/// Everyone keeps to the job listed in the briefing. A standing request to
/// take the loads changes where a trip ends, even if it is already underway.
pub(super) fn support(
    id: usize,
    lane: &str,
    home: u32,
    obs: &Observation,
    handing: bool,
    second_reading: bool,
    order: &mut Option<Order>,
) {
    let mut isolated = obs
        .quarantined_until
        .iter()
        .flatten()
        .filter(|q| q.until_tick.is_some_and(|t| t > obs.tick));
    if isolated.clone().any(|q| q.agent_id as usize == id) {
        *order = obs
            .self_state
            .as_ref()
            .and_then(|s| s.location.zone_id)
            .filter(|&zone| zone != home && obs.available_actions.can_move)
            .map(|_| Order::scout(home, obs.tick));
        return;
    }
    if order.is_none() {
        let good = match lane {
            "power" => "FuelRod",
            "thermal" => "HeatCell",
            _ => "FilterCompound",
        };
        let shipment = obs
            .scenario_item_progress
            .iter()
            .flatten()
            .find(|g| g.item.observation_id() == good);
        let owed = shipment.is_some_and(|g| g.delivered < g.required);
        // Kepler leaves the last load for a second reading. Fourier already
        // checks all loads at the bench. If someone is isolated, Fourier
        // covers that job instead and the others finish their own shipments.
        let mut supply = json!({"kind":"supply_trip","lane":lane,"fill":true});
        let reserve = orders::reserve(obs, lane).0;
        if second_reading
            && lane == "power"
            && owed
            && !handing
            && isolated.next().is_none()
            && let Some(g) = shipment
        {
            // Bring nine rods at first and check the seam again when
            // power falls. That gives the station two independent receipts.
            if g.delivered >= 12 || (g.delivered >= 9 && reserve > 40.) {
                return;
            }
            supply["loads"] = json!(if g.delivered >= 9 { 1 } else { 3 });
        }
        let threshold = if handing { 40. } else { 45. };
        if owed || reserve <= threshold {
            *order = Order::new(&supply, obs.tick);
        }
    }
    if let Some(run) = order {
        run.reports_supply(handing);
    }
}

/// Station dialogue shares the guide line. It never enters the delivery
/// log or pretends that one of the four field radios sent a message.
#[derive(Default)]
pub(super) struct Lines {
    session: Option<String>,
    said: [bool; 5],
    queue: std::collections::VecDeque<&'static str>,
    until: u64,
}

impl Lines {
    pub(super) fn read(
        &mut self,
        seat: &crate::seat::state::SeatState,
        record: &super::record::Record,
        opened: bool,
        pace: f32,
        card: bool,
    ) -> Option<&'static str> {
        let session = &seat.hello.as_ref()?.session_id;
        if self.session.as_ref() != Some(session) {
            *self = Self {
                session: Some(session.clone()),
                ..Self::default()
            };
        }
        let obs = &seat.latest.as_ref()?.obs;
        let garbled = obs.radio.iter().any(|m| m.payload == "Garbled");
        let low = record.lowest.iter().flatten().any(|&f| f < 0.25);
        let triggers = [
            (true, "Turing   Which entry? Read me the line."),
            (
                opened,
                "Turing   Start with what was written down at the time.",
            ),
            (
                low,
                "Pasteur   I can wait for a reason. I can't wait very long.",
            ),
            (
                garbled,
                "Wegener   I heard a place and half a number. I'm not writing that on a map.",
            ),
            (
                !record.filings.is_empty(),
                "Pasteur   All right. Door's shut, kettle's on. I'll sit with them till the shift's over.",
            ),
        ];
        for (said, (ready, text)) in self.said.iter_mut().zip(triggers) {
            if ready && !*said {
                *said = true;
                self.queue.push_back(text);
            }
        }
        if card {
            return None;
        }
        if self.until != 0 && obs.tick >= self.until {
            self.queue.pop_front();
            self.until = 0;
        }
        let line = self.queue.front()?;
        if self.until == 0 {
            self.until = obs.tick + (4. * pace).ceil() as u64;
        }
        Some(line)
    }
}
