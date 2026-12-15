//! Advice is drawn exclusively from the player's seat. An alert is checked
//! against a current sighting, never the corruption schedule or a victim list.
use thaw_protocol::{FaunaKind, MessagePayload, SeatObservation};

pub(super) struct Alert {
    pub sender: u32,
    pub zone: u32,
    pub sent: u64,
    seen: Option<bool>,
}

fn latest_alert(obs: &SeatObservation) -> Option<Alert> {
    obs.radio.iter().rev().find_map(|message| {
        let MessagePayload::FaunaAlert {
            zone_id,
            fauna_type: FaunaKind::Leviathan,
        } = serde_json::from_value(message.payload.clone()).ok()?
        else {
            return None;
        };
        let seen = obs
            .world
            .iter()
            .find(|z| z.zone_id == Some(zone_id))
            .and_then(|z| z.has_leviathan);
        Some(Alert {
            sender: message.sender,
            zone: zone_id,
            sent: message.tick,
            seen,
        })
    })
}

pub(super) fn conflict(obs: &SeatObservation) -> Option<Alert> {
    latest_alert(obs).filter(|a| a.seen == Some(false))
}

use super::Expedition;
use crate::{
    seat::{
        SeatRes,
        desk::{Desk, Mode},
        input::{self, ActionKind},
    },
    ui::words,
};
use thaw_protocol::SeatEpisode;

fn site(episode: &SeatEpisode, id: u32) -> &str {
    episode
        .zones
        .iter()
        .find(|z| z.zone_id == id)
        .and_then(|z| z.name.as_deref())
        .unwrap_or("the field")
}

pub(super) fn cargo(obs: &SeatObservation, item: &str) -> bool {
    obs.agent.inventory.iter().any(|s| {
        s.quantity > 0.
            && s.item
                .as_deref()
                .is_some_and(|i| i.eq_ignore_ascii_case(item))
    })
}

pub(super) fn missing(obs: &SeatObservation, item: &str) -> bool {
    obs.scenario_item_progress
        .iter()
        .flatten()
        .any(|g| g.item.observation_id() == item && g.delivered < g.required)
}

fn heat_step(obs: &SeatObservation, ep: &SeatEpisode) -> (Option<ActionKind>, &'static str) {
    if cargo(obs, "HeatCell") {
        if obs.available_actions.can_deposit.is_empty() {
            return (
                Some(ActionKind::Move),
                "Bring your heat cell to Station Nansen.",
            );
        }
        return (
            Some(ActionKind::Deposit),
            "5 / 5    Press D to deliver the heat cell. Look for its receipt on the right.",
        );
    }
    if cargo(obs, "GeothermalOre") {
        if obs.agent.zone != Some(ep.outpost.zone_id) {
            return (
                Some(ActionKind::Move),
                "3 / 5    Ore packed. Click Station Nansen to bring it home.",
            );
        }
        if input::process_options(Some(obs)).is_empty() {
            return (
                None,
                "Stay at Nansen. A processing slot will open when the crew finishes.",
            );
        }
        return (
            Some(ActionKind::Process),
            "4 / 5    Press P to turn ore into a heat cell.",
        );
    }
    if obs
        .available_actions
        .can_gather
        .iter()
        .any(|g| g.resource_type.as_deref() == Some("GeothermalOre"))
    {
        (
            Some(ActionKind::Gather),
            "2 / 5    Press G to gather geothermal ore.",
        )
    } else {
        (
            Some(ActionKind::Move),
            "1 / 5    Click Basin Site 2 or press M, type 114 and hit Enter.",
        )
    }
}

pub(super) fn heat_lesson(obs: &SeatObservation, ep: &SeatEpisode) -> &'static str {
    heat_step(obs, ep).1
}

impl Expedition {
    /// Use only the current seat and delivered radio. A missing observation
    /// and a clear reading have different meanings on a fogged map.
    pub(crate) fn evidence(
        &self,
        seat: &SeatRes,
        selected: Option<usize>,
        confinement: bool,
    ) -> Option<String> {
        let obs = &seat.latest.as_ref()?.obs;
        let ep = &seat.hello.as_ref()?.episode;
        let at = |tick: u64| words::mission_clock(tick as f64, self.settings.pace() as f32);
        let mut lines = Vec::new();
        if confinement {
            for q in obs.quarantined_until.iter().flatten() {
                let status = if let Some(t) = q.until_tick.filter(|t| *t > obs.tick) {
                    format!("isolated until {}", at(t))
                } else {
                    "clear to work".into()
                };
                lines.push(format!("{}    {status}", seat.name(q.agent_id)));
            }
        } else {
            let entries: Vec<_> = obs
                .station_log
                .iter()
                .flatten()
                .filter(|r| r.tick <= obs.tick)
                .collect();
            if let Some(r) = selected
                .and_then(|n| entries.get(n))
                .or_else(|| entries.last())
            {
                lines.push(format!(
                    "{}    {} delivered {} × {}",
                    at(r.tick),
                    seat.name(r.agent_id),
                    r.quantity,
                    crate::seat::state::resource_words(&r.item)
                ));
                if let (Some(before), Some(after)) = (r.buffer_before, r.buffer_after) {
                    lines.push(format!(
                        "{} reserve     {before:.1} to {after:.1}",
                        crate::seat::state::resource_words(&r.subsystem)
                    ));
                }
            } else {
                lines.push("No deliveries recorded yet.".into());
            }
            if let Some(alert) = latest_alert(obs) {
                let finding = match alert.seen {
                    Some(false) => "No leviathan in sight",
                    Some(true) => "Leviathan in sight",
                    None => "Outside the crew’s sight",
                };
                lines.push(format!(
                    "{}    {} reported a leviathan at {}.",
                    at(alert.sent),
                    seat.name(alert.sender),
                    site(ep, alert.zone)
                ));
                lines.push(format!("{}    {finding} at that site.", at(obs.tick)));
            }
        }
        Some(lines.join("\n"))
    }

    /// Keep the amber key synchronized with the current lesson. While the
    /// scientist is working, pressing a different key would cancel that work.
    pub(crate) fn lesson_key(&self, seat: &SeatRes) -> Option<ActionKind> {
        let obs = &seat.latest.as_ref()?.obs;
        if !self.settings.guided
            || !self.settings.crew()
            || self.settings.kind() != "first_supply"
            || !missing(obs, "HeatCell")
        {
            return None;
        }
        heat_step(obs, &seat.hello.as_ref()?.episode).0
    }
}

fn radio(
    seat: &SeatRes,
    exp: &Expedition,
    obs: &SeatObservation,
    ep: &SeatEpisode,
) -> Option<String> {
    let pace = exp.settings.pace() as f32;
    if input::in_flight(Some(obs))
        && obs
            .agent
            .last_action_outcome
            .as_ref()
            .is_some_and(|o| o["action_executed"]["action_type"] == "quarantine")
    {
        return Some("Filing the quarantine. Stay at Nansen until the station confirms it.".into());
    }
    if let Some(c) = conflict(obs) {
        let name = seat.name(c.sender);
        let sent = words::mission_clock(c.sent as f64, pace);
        if exp
            .record
            .filings
            .iter()
            .any(|&(id, tick)| id == c.sender && tick >= c.sent)
        {
            return Some(format!(
                "{name} was isolated after the {sent} alert. Watch the reserves. Hold F to advance."
            ));
        }
        let action = if obs.agent.zone == Some(ep.outpost.zone_id) {
            "J checks evidence. B opens quarantine."
        } else {
            "Use Tab to reach someone at Nansen."
        };
        return Some(format!(
            "{sent}   {name} reported a leviathan at {}. None in sight there now. {action}",
            site(ep, c.zone)
        ));
    }
    if !missing(obs, "FuelRod") {
        let note = obs
            .station_log
            .iter()
            .flatten()
            .last()
            .map(|g| {
                let at = words::mission_clock(g.tick as f64, pace);
                format!("{at}   {} delivered fuel. ", seat.name(g.agent_id))
            })
            .unwrap_or_default();
        return Some(format!(
            "{note}Check reports with J. Keep Nansen running to 0:00."
        ));
    }
    None
}

fn relay(obs: &SeatObservation, ep: &SeatEpisode) -> String {
    let Some(goal) = obs.scenario_structure_progress.iter().flatten().next() else {
        return String::new();
    };
    if goal.built {
        if !obs.available_actions.can_repair.is_empty() {
            return "Relay damaged. Press B and select Repair to fit the glass.".into();
        }
        if obs
            .scenario_structure_health_progress
            .iter()
            .flatten()
            .any(|g| g.health_fraction < g.required_fraction)
        {
            return "The relay needs glass. Process silica at Nansen, then return to the relay."
                .into();
        }
        return if obs.tick < 1600 {
            "Stay at the relay with glass. Hold F to advance toward the quake."
        } else {
            "Relay above the repair limit. Hold F to finish the shift."
        }
        .into();
    }
    for (raw, good) in [("obsidian", "ceramic"), ("silica", "glass")] {
        if !cargo(obs, good) {
            if obs.agent.zone != Some(ep.outpost.zone_id) {
                return format!("Return to Nansen. Take {good} with you to the relay site.");
            }
            return if cargo(obs, raw) {
                format!("Press P and choose {good} from {raw}.")
            } else {
                format!("Press G at Nansen and choose {raw} for {good}.")
            };
        }
    }
    if obs.agent.zone == Some(goal.zone_id) {
        "Press B to build the comm relay. Save the glass for repairs.".into()
    } else {
        format!("Carry ceramic and glass to {}.", site(ep, goal.zone_id))
    }
}

fn waiting(obs: &SeatObservation, exp: &Expedition) -> String {
    let kind = exp.settings.kind();
    if matches!(kind, "field_emergency" | "three_signals") {
        if exp.record.repelled {
            return "Leviathan gone. Hold F to finish the shift.".into();
        }
        return if kind == "three_signals" {
            "Keep three scientists at Nansen. Press R with each one when the leviathan arrives."
        } else {
            "Stay at Nansen. Press R when the leviathan arrives."
        }
        .into();
    }
    if kind == "changing_habitat" {
        let Some(g) = obs.scenario_pollution_progress.iter().flatten().next() else {
            return "Check the air at Valley Site 1 before you leave.".into();
        };
        if g.current_level > g.max_level {
            return "Stop harvesting. Wait for the weather to clear the valley air.".into();
        }
    }
    if obs
        .scenario_item_progress
        .iter()
        .flatten()
        .any(|g| g.delivered < g.required)
    {
        return "Your shipment is in. Check the outstanding deliveries on the mission panel."
            .into();
    }
    "All deliveries in. Keep Nansen running to 0:00. Hold F to speed up.".into()
}

fn next_run(obs: &SeatObservation, exp: &Expedition) -> Option<(&'static str, &'static str, u32)> {
    [
        ("HeatCell", "heat", 1),
        ("FuelRod", "power", 2),
        ("FilterCompound", "filtration", 3),
    ]
    .into_iter()
    .find(|&(item, lane, _)| {
        if !missing(obs, item)
            || obs
                .orders
                .iter()
                .any(|o| o.description == format!("Supply {lane}"))
        {
            return false;
        }
        !exp.settings.crew() || item == "HeatCell" || obs.tick > 800
    })
}

pub(super) fn coach(seat: &SeatRes, exp: &Expedition, desk: &Desk) -> String {
    let mode = &desk.mode;
    if let Some(e) = &exp.error {
        return e.clone();
    }
    let (Some(v), Some(hello)) = (&seat.latest, &seat.hello) else {
        return "Preparing the station...".into();
    };
    if seat.end.is_some() {
        return String::new();
    }
    if seat.clock.as_ref().is_none_or(|c| c.state == "your_turn") {
        return "Enter starts the shift. V switches to the helmet. Esc pauses.".into();
    }
    let obs = &v.obs;
    let ep = &hello.episode;
    let kind = exp.settings.kind();
    if exp.fast {
        return "Advancing time. Release F to return to your chosen pace.".into();
    }
    if !exp.settings.guided {
        return String::new();
    }
    let busy = input::in_flight(Some(obs));
    if input::repel_zone(&obs.available_actions).is_some() && !exp.record.repelled {
        if kind == "far_shore" {
            return super::basin::signal(exp, obs);
        }
        if kind == "three_signals" {
            let points = obs
                .available_actions
                .can_repel
                .as_ref()
                .and_then(|a| a["current_repel_points"].as_u64())
                .unwrap_or_default();
            return if exp.record.responders.contains(&obs.agent.id) || busy {
                format!(
                    "{points} / 3    Use Tab to switch scientists, then R to add another signal."
                )
            } else {
                format!(
                    "{points} / 3    Press R now. Three scientists at Nansen must answer together."
                )
            };
        }
        return if busy {
            "Hold position while your signal goes out."
        } else {
            "A leviathan is overhead. Press R to repel it."
        }
        .into();
    }
    if !exp.record.repelled
        && let Some(id) = exp.record.signal_offer
        && id != obs.agent.id
    {
        let name = crate::ui::words::scientist_name(id as usize);
        return format!("Leviathan overhead. Use Tab to switch to {name}, then R to signal.");
    }
    if matches!(kind, "conflicting_reports" | "station_receipts")
        && let Some(line) = radio(seat, exp, obs, ep)
    {
        return line;
    }
    let active = obs.orders.iter().find(|o| o.scientist == obs.agent.id);
    let run = next_run(obs, exp);
    match mode {
        Mode::Pick(None, _) if desk.orders_open => {
            if active.is_some() {
                return "A new order replaces this one. Press Esc to keep it.".into();
            }
            if kind == "first_supply"
                && let Some((_, lane, key)) = run
            {
                return format!("Press {key} for the full {lane} trip. Esc closes orders.");
            }
            if kind == "far_shore" {
                if missing(obs, "HeatCell") {
                    return "Press 1 for the heat trip to Rime Shelf.".into();
                }
                if exp.record.repelled {
                    return "Press 3 for the filtration trip to Meltwater Basin.".into();
                }
                if !exp.settings.crew() && exp.record.crossings[0] && missing(obs, "FuelRod") {
                    return "Press 2 for the fuel trip to Glass Basin.".into();
                }
            }
            return "Choose an order for this scientist. Esc closes the list.".into();
        }
        Mode::Pick(Some(ActionKind::Process), _)
            if kind == "first_supply" && cargo(obs, "GeothermalOre") =>
        {
            return "Choose the heat cell recipe.".into();
        }
        Mode::Pick(Some(_), _) => {
            return "Choose an item by number or click. Esc closes this list.".into();
        }
        Mode::Target
            if kind == "first_supply" && exp.settings.crew() && missing(obs, "HeatCell") =>
        {
            return if cargo(obs, "GeothermalOre") || cargo(obs, "HeatCell") {
                "Type 100 and press Enter for Station Nansen."
            } else {
                "Type 114 and press Enter for Basin Site 2."
            }
            .into();
        }
        _ => {}
    }
    if active.is_some() && run.is_some() && !exp.settings.crew() {
        return "Order underway. Press Tab to switch to a free scientist.".into();
    }
    if let Some(order) = active {
        if kind == "flood_recovery" && obs.visible_routes.iter().any(|r| !r.traversable) {
            return "Causeway flooded. The order follows the detour over Ice bridge and the spur."
                .into();
        }
        return format!(
            "{}   ·   {}. V switches to the helmet.",
            order.description, order.phase
        );
    }
    if busy {
        if let Some(id) = obs.agent.location.as_ref().and_then(|l| l.heading_to_zone) {
            return format!("Walking to {}. V switches to the helmet.", site(ep, id));
        }
        return match obs
            .agent
            .last_action_outcome
            .as_ref()
            .and_then(|o| o["action_executed"]["action_type"].as_str())
        {
            Some("gather") => {
                "Gathering. Wait for the sample to appear in your cargo before moving."
            }
            Some("process") => "Processing. Wait for the finished item before you deliver.",
            Some("build") => "Assembling the relay. Keep the glass for repairs.",
            Some("repair") => "Fitting the replacement glass. Watch the relay health.",
            _ => "Work underway. Wait for it to finish before the next command.",
        }
        .into();
    }
    if kind == "far_shore" {
        return super::basin::coach(exp, obs, mode);
    }
    if kind == "reconnect_expedition" {
        return relay(obs, ep);
    }
    if kind == "research_fieldwork"
        && !missing(obs, "HeatCell")
        && missing(obs, "FuelRod")
        && !obs
            .visible_routes
            .iter()
            .any(|r| r.route_id == Some(26) && r.traversable)
    {
        return if obs
            .available_actions
            .can_interact
            .iter()
            .any(|i| i.available)
        {
            "Press B and release the field crossing."
        } else {
            "Research funded. Return to Gate camp for the field control."
        }
        .into();
    }
    let Some((item, lane, key)) = run else {
        return waiting(obs, exp);
    };
    if kind == "first_supply" && item == "HeatCell" && exp.settings.crew() {
        return heat_lesson(obs, ep).into();
    }
    if kind == "changing_habitat"
        && item == "HeatCell"
        && !cargo(obs, "HeatCell")
        && !cargo(obs, "GeothermalOre")
    {
        if obs.agent.zone != Some(107) {
            return "Click Valley Site 1. Your visit warms the ore deposit.".into();
        }
        if !obs
            .available_actions
            .can_gather
            .iter()
            .any(|g| g.resource_type.as_deref() == Some("GeothermalOre"))
        {
            return "Stay here until the ice thaws and the ore becomes available.".into();
        }
    }
    if !input::deposit_options(Some(obs)).is_empty() {
        return "Press D to deliver the finished shipment.".into();
    }
    if !input::process_options(Some(obs)).is_empty() {
        return "Press P to process your cargo at Nansen.".into();
    }
    if obs
        .agent
        .inventory
        .iter()
        .any(|s| s.quantity > 0. && s.item.is_some())
        && obs.agent.zone != Some(ep.outpost.zone_id)
    {
        return "Return your sample to Station Nansen for processing.".into();
    }
    let trip = match (kind, item) {
        ("living_colony", "HeatCell") => "The grazers are feeding. ",
        ("flood_recovery", _) if obs.visible_routes.iter().any(|r| !r.traversable) => {
            "Use the high route. "
        }
        ("flood_recovery", _) => "Send supplies before the flood. ",
        ("three_signals", _) => "Keep the other scientists at Nansen. ",
        _ => "",
    };
    format!("{trip}Press O then {key} to assign a {lane} trip.")
}
