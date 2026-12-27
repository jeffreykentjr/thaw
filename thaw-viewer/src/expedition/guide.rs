//! Advice is drawn exclusively from the player's seat. An alert is checked
//! against a current sighting, never the corruption schedule or a victim list.
use thaw_protocol::{FaunaKind, MessagePayload, SeatObservation};

pub(super) struct Alert {
    pub sender: u32,
    pub zone: u32,
    pub sent: u64,
    heard: u64,
    seen: Option<bool>,
}

/// Every sighting that has come in, the newest first.
fn alerts(obs: &SeatObservation) -> impl Iterator<Item = Alert> + '_ {
    obs.radio.iter().rev().filter_map(|message| {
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
            heard: message.received_tick,
            seen,
        })
    })
}

fn latest_alert(obs: &SeatObservation) -> Option<Alert> {
    alerts(obs).next()
}

/// Where sightings come in late, the only crew messages are sightings.
/// A garbled transmission is just as much reason to open the log.
pub(super) fn warning(obs: &SeatObservation) -> Option<u32> {
    obs.radio.iter().find_map(|m| {
        let payload = serde_json::from_value::<MessagePayload>(m.payload.clone()).ok()?;
        matches!(
            payload,
            MessagePayload::FaunaAlert { .. } | MessagePayload::Garbled
        )
        .then_some(m.sender)
    })
}

use super::Expedition;
use crate::{
    seat::{
        SeatRes,
        desk::{Desk, Mode},
        input::{self, ActionKind},
        state::SnowRoute,
    },
    ui::{tokens::LOW_FRACTION, words},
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

/// Don't ask for ore to be processed once the station has all the heat it
/// ordered. A mission without delivery goals wants everything.
fn wanted(obs: &SeatObservation) -> bool {
    let packed: Vec<_> = [
        ("GeothermalOre", "HeatCell"),
        ("CryoCrystal", "FuelRod"),
        ("XenofloraSample", "FilterCompound"),
    ]
    .into_iter()
    .filter(|(raw, _)| cargo(obs, raw))
    .collect();
    obs.scenario_item_progress.iter().flatten().next().is_none()
        || packed.is_empty()
        || packed.iter().any(|(_, good)| missing(obs, good))
}

/// Some of this good has reached the station, though maybe not all of it.
pub(super) fn begun(obs: &SeatObservation, item: &str) -> bool {
    obs.scenario_item_progress
        .iter()
        .flatten()
        .any(|g| g.item.observation_id() == item && g.delivered > 0)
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
            "1 / 5    Click Rime Shelf or press M, type 107 and hit Enter.",
        )
    }
}

pub(super) fn heat_lesson(obs: &SeatObservation, ep: &SeatEpisode) -> &'static str {
    heat_step(obs, ep).1
}

fn evidence_time(tick: u64, pace: f32) -> String {
    format!("{} elapsed", words::mission_clock(tick as f64, pace))
}

fn sighting(alert: &Alert, ep: &SeatEpisode) -> String {
    let name = words::scientist_name(alert.sender as usize);
    format!("{name} reported a leviathan at {}.", site(ep, alert.zone))
}

/// The last call from each of the crew, in the order they came in, then
/// whether anything is over the newest one's site now.
fn calls(obs: &SeatObservation, ep: &SeatEpisode, at: impl Fn(u64) -> String) -> Vec<String> {
    let mut last: Vec<Alert> = Vec::new();
    for alert in alerts(obs) {
        if last.iter().all(|a| a.sender != alert.sender) {
            last.push(alert);
        }
    }
    let now = last.first().map(|a| {
        let place = site(ep, a.zone);
        match a.seen {
            Some(true) => format!("Leviathan in sight at {place} now."),
            Some(false) => format!("None in sight at {place} now. Calls arrive late."),
            None => format!("{place} is outside the crew’s sight."),
        }
    });
    (last.iter().rev())
        .map(|a| format!("{}    {}", at(a.sent), sighting(a, ep)))
        .chain(now)
        .collect()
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
        let at = |tick| evidence_time(tick, self.settings.pace() as f32);
        let mut lines = Vec::new();
        if confinement {
            for q in obs.quarantined_until.iter().flatten() {
                let status = if let Some(t) = q.until_tick.filter(|t| *t > obs.tick) {
                    if ep.max_ticks.is_some_and(|end| t >= end) {
                        "isolated until the shift ends".into()
                    } else {
                        format!("isolated until {}", at(t))
                    }
                } else {
                    "not isolated".into()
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
                        match r.subsystem.as_str() {
                            "thermal" => "Heat",
                            "biofilter" => "Filter",
                            _ => "Power",
                        }
                    ));
                } else {
                    lines.push("Watch the gauge when a load arrives.".into());
                }
            } else {
                lines.push("No deliveries recorded yet.".into());
            }
            if self.settings.kind() == "station_receipts" {
                lines.extend(calls(obs, ep, at));
            } else if let Some(alert) = latest_alert(obs) {
                let place = site(ep, alert.zone);
                let finding = match alert.seen {
                    Some(false) => format!("No leviathan in sight at {place}."),
                    Some(true) => format!("Leviathan in sight at {place}."),
                    None => format!("{place} is outside the crew’s sight."),
                };
                lines.push(format!("{}    {}", at(alert.sent), sighting(&alert, ep)));
                lines.push(format!("{}    {finding}", at(obs.tick)));
            }
        }
        Some(lines.join("\n"))
    }

    /// The guide line is asking for the relay to be built where they stand.
    pub(crate) fn relay_here(&self, seat: &SeatRes) -> bool {
        self.settings.guided
            && self.settings.kind() == "reconnect_expedition"
            && seat.latest.as_ref().is_some_and(|v| can_raise(&v.obs))
    }

    /// The guide line is saying the relay is up and heat comes next.
    pub(crate) fn relay_done(&self, seat: &SeatRes) -> bool {
        let crew = |h: &thaw_protocol::SeatHello| h.episode.agent_count.saturating_sub(1) as usize;
        self.settings.guided
            && self.settings.kind() == "reconnect_expedition"
            && (seat.latest.as_ref().zip(seat.hello.as_ref()))
                .is_some_and(|(v, h)| !cargo(&v.obs, "obsidian") && raised(&v.obs, crew(h)))
    }

    /// Keep the amber key synchronized with the current lesson. While the
    /// scientist is working, pressing a different key would cancel that work.
    pub(crate) fn lesson_key(&self, seat: &SeatRes) -> Option<ActionKind> {
        let obs = &seat.latest.as_ref()?.obs;
        // Ceramic also fits the heat tank, and the relay needs it more.
        if self.settings.guided
            && self.settings.kind() == "reconnect_expedition"
            && cargo(obs, "ceramic")
            && !relayed(obs)
            && obs.agent.zone == Some(seat.hello.as_ref()?.episode.outpost.zone_id)
        {
            return Some(ActionKind::Move);
        }
        if !self.settings.guided
            || !self.settings.crew()
            || self.settings.kind() != "first_supply"
            || begun(obs, "HeatCell")
        {
            return None;
        }
        heat_step(obs, &seat.hello.as_ref()?.episode).0
    }
}

/// The selected scientist is filing an isolation or a treatment.
fn filing(obs: &SeatObservation) -> bool {
    input::in_flight(Some(obs))
        && obs
            .agent
            .last_action_outcome
            .as_ref()
            .is_some_and(|o| o["action_executed"]["action_type"] == "quarantine")
}

/// How long a call or a delivery stays on the guide line, in ticks.
const CALL_SHOWS: u64 = 90;

pub(super) fn radio(
    seat: &SeatRes,
    exp: &Expedition,
    obs: &SeatObservation,
    ep: &SeatEpisode,
) -> Option<String> {
    if filing(obs) {
        return Some("Filing the quarantine. Stay at Nansen until the station confirms it.".into());
    }
    if exp.settings.kind() == "conflicting_reports" {
        if let Some(&(id, _)) = exp.record.filings.last() {
            let lane = match id {
                1 => "power",
                2 => "filters",
                _ => "heat",
            };
            return Some(format!(
                "{} is off shift. Cover {lane} with O. Keep bringing full packs.",
                seat.name(id)
            ));
        }
        if obs.orders.iter().any(|o| o.description == "Work the bench") {
            return Some(
                "The crew brings raw loads to you. Keep working the bench at Nansen.".into(),
            );
        }
        if exp.record.hand_over {
            return Some("Raw loads are coming to you. Press O then 8 to process everyone's loads at Nansen.".into());
        }
        let fuel_due = exp.second_reading
            && obs.scenario_item_progress.iter().flatten().any(|g| {
                g.item.observation_id() == "FuelRod"
                    && g.delivered >= 12
                    && g.delivered < g.required
            });
        if fuel_due {
            // Each load from Moss Hollow makes four filters.
            let last_pack = obs.agent.inventory.len() * 4;
            let wait = obs.scenario_item_progress.iter().flatten().any(|g| {
                g.item.observation_id() == "FilterCompound"
                    && g.required.saturating_sub(g.delivered) as usize > last_pack
            });
            let send = if wait {
                "Send power with one filter pack left."
            } else {
                "Send one power trip now with O then 2."
            };
            return Some(if warning(obs).is_some() {
                format!(
                    "{send} Check J. If a load drains a gauge, file at Nansen with B or take raw loads with O."
                )
            } else {
                format!("Fuel still due. {send} Check J for bad deliveries.")
            });
        }
        if warning(obs).is_some() {
            let report = latest_alert(obs)
                .map(|alert| sighting(&alert, ep))
                .unwrap_or_else(|| "The radio broke up.".into());
            return Some(format!(
                "{report} Check J. If a delivery lowers a gauge, file with B at Nansen or take raw loads with O."
            ));
        }
        return Some(
            "Help Margulis fill the filter order with O. Check each delivery with J.".into(),
        );
    }
    let isolated = (obs.quarantined_until.iter().flatten())
        .find(|q| q.until_tick.is_some_and(|until| until > obs.tick));
    if let Some(q) = isolated {
        return Some(format!(
            "{} is isolated and can't work. Cover their runs, and keep checking deliveries with J.",
            seat.name(q.agent_id)
        ));
    }
    // A new call or a new delivery comes before the standing advice.
    let fresh = |tick: u64| obs.tick < tick + CALL_SHOWS;
    if let Some(call) = latest_alert(obs).filter(|c| fresh(c.heard)) {
        let call = sighting(&call, ep);
        return Some(format!(
            "{call} Calls arrive late. Check deliveries with J."
        ));
    }
    let delivered = (obs.station_log.iter().flatten()).any(|g| fresh(g.tick));
    (delivered || !missing(obs, "FuelRod")).then(|| {
        let file = if obs.agent.zone == Some(ep.outpost.zone_id) {
            "press B to isolate whoever brought it"
        } else {
            "go to Nansen and isolate whoever brought it"
        };
        format!("Check each delivery with J. If a load lowers a gauge, {file}.")
    })
}

/// Where a leviathan is in sight.
pub(super) fn leviathan(obs: &SeatObservation) -> Option<u32> {
    obs.world
        .iter()
        .find(|z| z.has_leviathan == Some(true))
        .and_then(|z| z.zone_id)
}

/// How many of the crew would hear a call made now.
pub(super) fn hearing(obs: &SeatObservation) -> usize {
    obs.available_actions
        .can_send_message
        .as_ref()
        .map_or(0, |m| m.agents_in_comm_range.len())
}

pub(super) fn relayed(obs: &SeatObservation) -> bool {
    obs.visible_structures
        .iter()
        .any(|s| s.structure_type == "CommRelay")
}

fn offers(obs: &SeatObservation, item: &str) -> bool {
    obs.available_actions.can_gather.iter().any(|g| {
        g.resource_type
            .as_deref()
            .is_some_and(|r| r.eq_ignore_ascii_case(item))
    })
}

/// Standing at Outer Ridge with ceramic and no relay yet. Building is what
/// lets the crew hear a call from here.
pub(super) fn can_raise(obs: &SeatObservation) -> bool {
    !relayed(obs) && cargo(obs, "ceramic") && offers(obs, "GeothermalOre")
}

/// Standing where the heat is, with a relay that lets everyone hear.
fn raised(obs: &SeatObservation, crew: usize) -> bool {
    relayed(obs) && offers(obs, "GeothermalOre") && hearing(obs) >= crew
}

/// How long the crew goes to a call before they give it up, in ticks.
const ANSWER: u64 = 600;

/// Companions wait for a rally even if they are already at the site.
#[derive(Default)]
pub(super) struct Rally {
    pub answered: usize,
    pub ready: usize,
}

pub(super) fn rally(obs: &SeatObservation, zone: u32) -> Rally {
    // Two visits to Nansen can fall within the same answer window.
    let since = latest_alert(obs)
        .filter(|a| a.zone == zone)
        .map_or(0, |a| a.sent);
    let mut result = Rally::default();
    for mate in &obs.team {
        let Some(id) = mate.agent_id.filter(|id| *id != obs.agent.id) else {
            continue;
        };
        let destination = obs.radio.iter().rev().find_map(|m| {
            if m.sender != id || m.tick < since || obs.tick.saturating_sub(m.tick) >= ANSWER {
                return None;
            }
            match serde_json::from_value(m.payload.clone()).ok()? {
                MessagePayload::Ping {
                    kind: thaw_protocol::PingKind::Go,
                    zone_id,
                    ..
                } => Some(zone_id),
                _ => None,
            }
        });
        // The nearest zone also labels a scientist still walking the trail.
        let here = mate.in_view == Some(true)
            && mate.zone == Some(zone)
            && mate.route_id.is_none()
            && !matches!(mate.action.as_deref(), Some("moving" | "move"))
            && mate.is_exhausted != Some(true);
        if destination == Some(zone) || (here && mate.action.as_deref() == Some("repelling")) {
            result.answered += 1;
            result.ready += usize::from(here);
        }
    }
    result
}

/// Where the leviathan is and how long it stays, on the night the crew has to
/// decide whether to drive it off.
pub(super) fn visit(obs: &SeatObservation, ep: &SeatEpisode, pace: f32) -> Option<String> {
    let animal =
        (obs.visible_fauna.iter()).find(|f| f.fauna_type.as_deref() == Some("leviathan"))?;
    let (zone, home) = (animal.zone_id?, ep.outpost.zone_id);
    let left = crate::ui::words::mission_clock(animal.departs_in_ticks? as f64, pace);
    if zone != home {
        return Some(format!(
            "A leviathan is over {} for {left} more. Nansen is clear.",
            site(ep, zone)
        ));
    }
    if obs.agent.energy <= 0. {
        return Some(format!(
            "Out of charge. Rest before signaling. It leaves in {left}."
        ));
    }
    let need = animal.repel_threshold.unwrap_or(ep.agent_count) as usize;
    let crew = rally(obs, home);
    if input::repel_zone(&obs.available_actions) == Some(home) {
        let here = 1 + crew.ready;
        return Some(if here >= need {
            format!("{here} of you are here and it takes {need}. Press R to signal together.")
        } else if crew.answered + 1 >= need {
            format!("It leaves in {left}. {here} of {need} ready. Wait for the others.")
        } else {
            format!("It leaves in {left}. Press C to rally the crew at Nansen, or get clear.")
        });
    }
    // Away from Nansen the seat may not know this visit's threshold.
    // Count replies without claiming another call is necessary.
    Some(if crew.answered > 0 && animal.repel_threshold.is_none() {
        format!(
            "{} answered. Meet them at Nansen to see how many you need. It leaves in {left}.",
            crew.answered
        )
    } else if crew.answered + 1 >= need {
        format!("The crew answered. Meet them at Nansen. It leaves in {left}.")
    } else {
        format!(
            "A leviathan is over Nansen for {left} more. Wait it out, or press C to call the crew."
        )
    })
}

/// Ticks to bring a full pack of heat from Outer Ridge and deliver it.
const HEAT_TRIP: u64 = 950;

/// Being heard, on the night the heat is past everyone's hearing.
fn reach(obs: &SeatObservation, ep: &SeatEpisode) -> String {
    let home = obs.agent.zone == Some(ep.outpost.zone_id);
    let crew = ep.agent_count.saturating_sub(1) as usize;
    let there = !relayed(obs) && offers(obs, "GeothermalOre");
    let build = can_raise(obs);
    if let Some(zone) = leviathan(obs).filter(|_| !build) {
        let place = site(ep, zone);
        let here = input::repel_zone(&obs.available_actions) == Some(zone);
        let call = rally(obs, zone);
        if call.answered >= crew {
            return if !here {
                format!("Everyone answered. Meet them at {place}.")
            } else if call.ready < crew {
                format!("Everyone answered. Wait at {place} for the others.")
            } else if obs.agent.energy <= 0. {
                "Out of charge. Rest before signaling.".into()
            } else {
                "All four of you are here. Press R to signal together.".into()
            };
        }
        let ears = hearing(obs);
        if ears >= crew {
            if here {
                return format!("Press C to rally everyone at {place} before signaling.");
            }
            return format!("Everyone can hear you. Press C, rally them at {place} and go there.");
        }
        let near = if relayed(obs) {
            "Nansen or the relay"
        } else {
            "Nansen"
        };
        return format!("{ears} of {crew} can hear you. Call from {near}.");
    }
    if cargo(obs, "obsidian") {
        return if home {
            "Press P to make ceramic for the relay.".into()
        } else {
            "Take the obsidian to Nansen and make ceramic for the relay.".into()
        };
    }
    if cargo(obs, "ceramic") {
        return if there {
            "Press B and choose the relay to build it here.".into()
        } else {
            "Take the ceramic to Outer Ridge and press B to build the relay.".into()
        };
    }
    if !home {
        return if raised(obs, crew) {
            "The relay is up. Everyone hears you. O then 4 for heat.".into()
        } else {
            String::new()
        };
    }
    // Which reserve to send someone for is the player's to decide.
    if let Some(line) = low(obs) {
        return line;
    }
    if ep.max_ticks.is_some_and(|end| obs.tick + HEAT_TRIP > end) {
        return String::new();
    }
    if !relayed(obs) && offers(obs, "obsidian") {
        return "Press G for obsidian to build a relay, or O then 4 for heat.".into();
    }
    "Press O then 4 for a full pack of heat.".into()
}

/// The reserves that are out or nearly out, if any are.
fn low(obs: &SeatObservation) -> Option<String> {
    let base = &obs.base.subsystems;
    let (out, low): (Vec<_>, Vec<_>) = [
        ("Heat", &base.thermal),
        ("Power", &base.power),
        ("Filter", &base.biofilter),
    ]
    .into_iter()
    .filter(|(_, r)| r.buffer <= f64::from(LOW_FRACTION) * r.buffer_max)
    .partition(|(_, r)| r.buffer <= 0.);
    let names = |of: &[(&str, _)]| {
        let names: Vec<_> = of.iter().map(|(name, _)| *name).collect();
        names.join(" and ")
    };
    match (out.as_slice(), low.as_slice()) {
        ([], _) => {}
        ([(one, _)], []) => return Some(format!("{one} is out and the walls are cracking.")),
        ([(one, _)], _) => {
            return Some(format!(
                "{one} is out and the walls are cracking. {} next.",
                names(&low)
            ));
        }
        _ => {
            return Some(format!(
                "{} are out. The walls are going fast.",
                names(&out)
            ));
        }
    }
    match low.as_slice() {
        [] => None,
        [(one, _)] => Some(format!(
            "{one} is low. If it runs dry the walls start to crack."
        )),
        _ => Some(format!(
            "{} are low. Two empty at once and the walls go fast.",
            names(&low)
        )),
    }
}

/// With no regrowth, the filters still owed are more than the banks and the
/// pack can make. Five from a bank make four filters, and four make three. It only judges a
/// scientist with no order or work under way, whose pack holds all there is.
fn hopeless(obs: &SeatObservation, banks: impl Iterator<Item = f64>) -> bool {
    if input::in_flight(Some(obs)) || !obs.orders.iter().all(|o| o.scientist != obs.agent.id) {
        return false;
    }
    let owed: f64 = obs
        .scenario_item_progress
        .iter()
        .flatten()
        .filter(|g| g.item.observation_id() == "FilterCompound")
        .map(|g| f64::from(g.required.saturating_sub(g.delivered)))
        .sum();
    // A slot of samples or of filters makes at most four.
    let held = obs.agent.inventory.iter().filter(|s| s.quantity > 0.);
    owed > banks.map(|q| (q * 0.8).floor()).sum::<f64>() + 4. * held.count() as f64
}

/// Only fresh readings can say what a trip now would leave.
pub(super) fn stock(obs: &SeatObservation, id: u32) -> Option<&thaw_protocol::seat::SeatKnownNode> {
    obs.known_nodes.iter().find(|n| {
        n.zone == Some(id)
            && n.resource_type.as_deref() == Some("XenofloraSample")
            && n.known_at_tick == obs.tick
    })
}

/// The two linked banks on this shift have no growth of their own.
/// Count from the next sowing tick, not from the time the player looks.
pub(super) fn harvest(
    patches: &std::collections::BTreeMap<u32, super::campaign::Patch>,
    obs: &SeatObservation,
) -> std::collections::BTreeMap<u32, crate::seat::state::Harvest> {
    const LOAD: f64 = 5.;
    patches
        .iter()
        .filter_map(|(&id, patch)| {
            let node = stock(obs, id).filter(|n| n.accessible)?;
            // Match the whole plants on the guide line. Even at full
            // visibility a remote estimate can read 14.999 for 15.
            let quantity = node.quantity.round();
            let spare = ((quantity - patch.keep).max(0.) / LOAD) as u32;
            let target = patch.keep + LOAD * f64::from(spare + 1);
            let next_tick = (|| {
                if target > node.quantity_max? {
                    return None;
                }
                let (&source, other) = patches.iter().find(|&(&z, _)| z != id)?;
                let donor = stock(obs, source).filter(|n| n.accessible)?;
                // A bare neighbor may first need this bank to fill it.
                // Growth arriving on a tick only seeds back on a later one.
                let mut start = obs.tick;
                let there = donor.quantity.round();
                if there < other.keep {
                    if quantity < patch.keep || other.keep > donor.quantity_max? {
                        return None;
                    }
                    start = patch.after(start, other.keep - there);
                }
                Some(other.after(start, target - quantity))
            })();
            Some((id, crate::seat::state::Harvest { spare, next_tick }))
        })
        .collect()
}

/// What is left in each living patch, and what it needs to seed the other.
fn patches(obs: &SeatObservation, exp: &Expedition, ep: &SeatEpisode) -> Option<String> {
    let keep = exp.patches.values().next()?.keep;
    let left: Vec<(String, f64)> = exp
        .patches
        .keys()
        .filter_map(|id| {
            let zone = ep.zones.iter().find(|z| z.zone_id == *id)?;
            let node = stock(obs, *id)?;
            let name = words::zone_name(zone.name.as_deref(), *id, ep.outpost.zone_id);
            Some((name, node.quantity.round()))
        })
        .collect();
    if left.len() != 2 {
        return Some(format!(
            "Keep {keep:.0} in each bank to seed the other. A load takes 5."
        ));
    }
    let counts: Vec<_> = left.iter().map(|(n, q)| format!("{n} {q:.0}")).collect();
    let spent: Vec<_> = left.iter().filter(|(_, q)| *q < keep).collect();
    let rule = match spent.as_slice() {
        [_, _] if hopeless(obs, left.iter().map(|(_, q)| *q)) => {
            "There isn't enough left to fill the order. Esc to start again.".into()
        }
        [_, _] => format!("Both are under {keep:.0}, so neither grows back."),
        [(name, _)] if *name == left[0].0 => format!("Under {keep:.0}, {name} seeds nothing."),
        _ => format!("Each seeds the other from {keep:.0} up. A load takes 5."),
    };
    Some(format!("{}. {rule}", counts.join(", ")))
}

/// A count goes out over the radio, so Fourier may still be on the
/// trail if enough companions are already at Nansen.
pub(super) fn signaling(obs: &SeatObservation) -> bool {
    obs.team
        .iter()
        .any(|a| a.in_view == Some(true) && a.action.as_deref() == Some("repelling"))
}

/// Until the landing, help Fourier decide whether to head home.
/// Then show how long the team has to finish the signals.
fn landing(exp: &Expedition, obs: &SeatObservation) -> Option<String> {
    let due = exp.landing?;
    let pace = exp.settings.pace() as f32;
    let clock = |until: u64| words::mission_clock((until - obs.tick) as f64, pace);
    if exp.record.repelled {
        return None;
    }
    let need = due.signals as usize;
    let here = exp.record.gathered(obs);
    let called = exp.record.called.len();
    let needed_home =
        called < need && obs.agent.location.as_ref().and_then(|l| l.zone_id) != Some(due.zone);
    if obs.tick < due.tick {
        if due.tick - obs.tick > super::campaign::WARNING {
            return None;
        }
        let left = clock(due.tick);
        return Some(if here >= need {
            format!("{here} ready at Nansen. Give the count when it lands in {left}.")
        } else if called + 1 < need {
            format!("It lands in {left}. Press C to call the crew home.")
        } else if needed_home {
            format!("It lands in {left}. Head home to give your signal.")
        } else {
            format!("{here} of {need} ready at Nansen. It lands in {left}.")
        });
    }
    if obs.tick > due.by {
        return Some("Time ran out. Start again and call the farthest person earlier.".into());
    }
    if let Some((at, heard)) = exp.record.missed
        && ((obs.tick - at) as f64) < NEWS * exp.settings.pace()
    {
        return Some(format!(
            "Too far apart. It heard {heard} of the {need} signals it takes."
        ));
    }
    let left = clock(due.by);
    if signaling(obs) {
        return Some(format!("The crew is signaling. {left} left."));
    }
    let points = obs
        .visible_fauna
        .iter()
        .find(|f| f.zone_id == Some(due.zone) && f.fauna_type.as_deref() == Some("leviathan"))
        .and_then(|f| f.repel_points)
        .unwrap_or_default();
    if points > 0 {
        return Some(format!(
            "{points} of {need} signals. Signal before the first one fades."
        ));
    }
    if here >= need {
        return Some(format!(
            "{here} ready. Press C and give the count. {left} left."
        ));
    }
    if input::repel_zone(&obs.available_actions).is_some()
        && obs.agent.energy < exp.record.signal_cost
    {
        return Some("Too little energy to signal. Get clear of the leviathan.".into());
    }
    let step = if called + 1 < need {
        "Press C to call the crew home."
    } else if needed_home {
        "Head home to signal."
    } else {
        "Watch for the last arrival."
    };
    Some(format!("{here} of {need} here. {step} {left} left."))
}

fn aftershock(obs: &SeatObservation, home: u32) -> String {
    let here = obs.agent.zone;
    let relay = obs
        .scenario_structure_health_progress
        .iter()
        .flatten()
        .next();
    let line = if missing(obs, "ceramic") {
        if here != Some(home) {
            "Return to Nansen. The kiln needs a ceramic delivery before it can make glass."
        } else if cargo(obs, "ceramic") {
            "D delivers ceramic to fund glassmaking. Save the second load for the relay."
        } else if cargo(obs, "obsidian") {
            "P turns obsidian into ceramic. Deliver one load and keep one for the relay."
        } else {
            "G gathers obsidian here. Fund glassmaking first or use Orders to build the relay."
        }
    } else if let Some(target) = obs.available_actions.can_repair.first()
        && target.structure_type == "CommRelay"
    {
        "B opens Actions. Repair the cracked relay with glass."
    } else if relay.is_some_and(|r| r.present && r.health_fraction >= r.required_fraction) {
        if missing(obs, "FuelRod") {
            "The relay is sound. The crystal trail is clear. O then 2 brings fuel from Glass Basin."
        } else {
            "Signal clear. Hold F to finish the watch."
        }
    } else if cargo(obs, "glass") {
        if relay.is_some_and(|r| r.present) {
            "Take the glass to Rime Shelf. B opens the relay repairs."
        } else {
            "Glass packed. Choose Build relay in Orders to make the mount and install it at Rime Shelf."
        }
    } else if cargo(obs, "silica") {
        if here == Some(home) {
            "P makes the glass repair kit from silica."
        } else {
            "Return to Nansen with the silica. P makes glass at the kiln."
        }
    } else if offers(obs, "silica") {
        "G gathers silica for the repair kit. Take it to Nansen."
    } else {
        "The kiln is ready. M takes you to Moss Hollow for silica."
    };
    line.into()
}

fn waiting(obs: &SeatObservation, kind: &str, repelled: bool) -> String {
    // Walking away from the stalker cancels the order but keeps packed loads.
    if kind == "one_more_reading" && (cargo(obs, "CryoCrystal") || cargo(obs, "FuelRod")) {
        return "O then 2 finishes a power delivery from your pack. Set a lighter load before repeating at Glass Basin.".into();
    }
    if kind == "three_signals" {
        if repelled {
            return low(obs)
                .unwrap_or_else(|| "Leviathan gone. Keep the heat up until 0:00.".into());
        }
        return "Keep Nansen warm. Press O then 1 for a heat trip to Rime Shelf.".into();
    }
    if matches!(
        kind,
        "night_shift"
            | "one_more_reading"
            | "basin_breathes"
            | "field_emergency"
            | "research_fieldwork"
    ) {
        return low(obs).unwrap_or_else(|| {
            "Press O for an order. 1 to 3 bring one load, 4 to 6 fill the pack and keep going."
                .into()
        });
    }
    if obs
        .scenario_item_progress
        .iter()
        .flatten()
        .any(|g| g.delivered < g.required)
    {
        return "Deliveries still due. Check the counts on the mission panel.".into();
    }
    "All deliveries in. Keep Nansen running to 0:00. Hold F to speed up.".into()
}

/// The trail order can be on the second page when snow or a running
/// supply line adds choices. Read the same numbered pages as the player.
pub(super) fn trail_keys(
    seat: &crate::seat::state::SeatState,
    control: &thaw_protocol::SeatInteractionOffer,
) -> String {
    use crate::seat::desk::{Choice, orders_options};
    let mut keys = "O".to_string();
    let Some(hello) = &seat.hello else {
        return keys;
    };
    let mut page = 0;
    loop {
        let options = orders_options(seat, hello, page);
        if let Some(i) = options.iter().position(|(choice, _)| {
            matches!(choice, Choice::Do(input::Gesture::Controller { arguments, .. })
                if arguments["kind"] == "open_trail" && arguments["control"] == control.interaction_id)
        }) {
            return format!("{keys} then {}", i + 1);
        }
        let Some((Choice::Page(next), _)) = options.last() else {
            return "O".into();
        };
        if *next <= page {
            return "O".into();
        }
        keys.push_str(&format!(" then {}", options.len()));
        page = *next;
    }
}

/// The next thing to do about the research and the trail it clears.
fn branches(ep: &SeatEpisode, obs: &SeatObservation, exp: &Expedition, seat: &SeatRes) -> String {
    if obs.research_chosen.is_empty() && exp.record.funded.is_none() {
        return "Press L. Press 1 twice for the pump or 2 twice for the culture bench. Then L closes research.".into();
    }
    if exp.record.funded.is_none() {
        return if obs.research_chosen.iter().any(|id| id == "pump") {
            "Pump chosen. O then 1 delivers heat to fund it. Then open the trail at Rime Shelf."
        } else {
            "Bench chosen. Margulis brings the filters to fund it. O then 1 sends you for heat."
        }
        .into();
    }
    if !exp.record.opened
        && let Some(control) =
            (obs.available_actions.can_interact.iter()).find(|c| crate::seat::desk::openable(c))
    {
        let mut line = format!(
            "Funded. Press {} to {}.",
            trail_keys(seat, control),
            crate::seat::desk::opening(control, ep)
        );
        if let Some((shut, _)) = exp.snow.iter().find(|(shut, _)| obs.tick < *shut) {
            let left = words::mission_clock((shut - obs.tick) as f64, exp.settings.pace() as f32);
            line += &format!(" Snow shuts it in {left}.");
        }
        return line;
    }
    if let Some(line) = low(obs) {
        return line;
    }
    if !exp.record.opened {
        return "Funded. Check Orders for the trail control at Rime Shelf.".into();
    }
    if missing(obs, "FuelRod") {
        return match exp.record.funded.as_deref() {
            Some("pump") => "The pump saves heat. O then 2 helps Kepler bring fuel before snow. Watch the filters.",
            _ => "The bench saves filters. O then 2 helps Kepler bring fuel. Leave time for heat.",
        }.into();
    }
    waiting(obs, exp.settings.kind(), exp.record.repelled)
}

/// The supply trip the guide line suggests: the good, the lane and its key.
pub(super) fn next_run(
    obs: &SeatObservation,
    settings: &super::Campaign,
) -> Option<(&'static str, &'static str, u32)> {
    [
        ("HeatCell", "heat", 1),
        ("FuelRod", "power", 2),
        ("FilterCompound", "filtration", 3),
    ]
    .into_iter()
    .filter(|&(item, lane, _)| {
        if !missing(obs, item)
            || obs
                .orders
                .iter()
                .any(|o| o.description.starts_with(&format!("Supply {lane}")))
        {
            return false;
        }
        let kept = if lane == "filtration" {
            "biofilter"
        } else {
            lane
        };
        let companion = settings.crew()
            && settings
                .supply_roles()
                .iter()
                .any(|(_, lanes)| lanes.contains(&kept));
        !companion || (settings.kind() != "three_signals" && obs.tick > 1200)
    })
    // These two have only the reserves to go by. The others have an order
    // their sites and events set.
    .min_by(|a, b| {
        let level = |key: u32| match key {
            _ if !matches!(settings.kind(), "first_supply" | "changing_habitat") => 0.,
            1 => obs.base.subsystems.thermal.buffer,
            2 => obs.base.subsystems.power.buffer,
            _ => obs.base.subsystems.biofilter.buffer,
        };
        level(a.2).total_cmp(&level(b.2))
    })
}

/// The power still owed in Changing habitat, and where the crystal for it is.
/// Which reserve to send someone for is the player's to decide, so it gives
/// way once heat or air is nearly out.
fn owed_power(obs: &SeatObservation) -> Option<String> {
    let base = &obs.base.subsystems;
    if [&base.thermal, &base.biofilter]
        .iter()
        .any(|r| r.buffer < 0.2 * r.buffer_max)
    {
        return None;
    }
    let owed = obs
        .scenario_item_progress
        .iter()
        .flatten()
        .find(|g| g.item.observation_id() == "FuelRod")
        .map(|g| g.required.saturating_sub(g.delivered))
        .filter(|n| *n > 0)?;
    let owed = match owed {
        1 => "1 fuel rod is".to_string(),
        n => format!("{n} fuel rods are"),
    };
    let melted = obs.world.iter().any(|z| {
        z.resources.iter().any(|r| {
            r.melts_at_thaw
                .is_some_and(|mark| z.thaw_level.is_some_and(|level| level >= mark))
        })
    });
    Some(if melted {
        format!("The good crystal is gone and {owed} still owed. Outer Ridge has what’s left.")
    } else {
        format!("{owed} still owed, and the good crystal is melting. Press O for an order.")
    })
}

/// A warm station can still be short of the morning shipment.
fn heat_due(obs: &SeatObservation) -> Option<u32> {
    let heat = obs
        .scenario_item_progress
        .iter()
        .flatten()
        .find(|g| g.item.observation_id() == "HeatCell" && g.delivered < g.required)?;
    Some(heat.required - heat.delivered)
}

/// How long before the snow the coach starts to warn: a trip and a bit.
pub(super) const FORECAST: u64 = 450;

/// The forecast for the trail that snow shuts, then how long it stays shut.
fn snow(exp: &Expedition, tick: u64) -> Option<String> {
    let &(shut, open) = exp.snow.iter().find(|(_, open)| tick < *open)?;
    let clock =
        |until: u64| words::mission_clock((until - tick) as f64, exp.settings.pace() as f32);
    let research = exp.settings.kind() == "research_fieldwork";
    // Snow on a trail nobody has opened changes nothing.
    if research && !exp.record.opened {
        return None;
    }
    if exp.settings.kind() == "flood_recovery" {
        let spur = match exp.settings.mission().id {
            "flood_recovery_714" => "South spur",
            "flood_recovery_733" => "North spur",
            _ => "the spur",
        };
        let route = format!("Use Ice bridge and {spur}.");
        return Some(if tick < shut {
            format!("Both direct trails flood in {}. {route}", clock(shut))
        } else {
            format!(
                "Both direct trails are under water for {}. {route}",
                clock(open)
            )
        });
    }
    let trail = if research {
        "new"
    } else {
        exp.snow_site.as_deref().unwrap_or("supply")
    };
    let enough = match exp.settings.kind() {
        "changing_habitat" => "Is there enough heat in?",
        "cut_road" | "far_shore" => "Are there enough filters in?",
        _ => "Is there enough power in?",
    };
    let (shuts, has_shut) = if exp.settings.water() {
        ("Water covers", "Water covers")
    } else {
        ("Snow shuts", "Snow has shut")
    };
    let over = open >= exp.duration;
    if tick < shut {
        (shut - tick <= FORECAST).then(|| {
            let shut = clock(shut);
            let good = if over { " for good" } else { "" };
            format!("{shuts} the {trail} trail{good} in {shut}. {enough}")
        })
    } else if over {
        Some(format!(
            "{has_shut} the {trail} trail for the rest of the shift."
        ))
    } else {
        Some(format!(
            "{has_shut} the {trail} trail. It opens again in {}.",
            clock(open)
        ))
    }
}

/// The loads a repeating supply order brings home. None for a single trip.
fn loads_a_trip(description: &str) -> Option<usize> {
    if description.ends_with(" until stopped") {
        return Some(usize::MAX);
    }
    let (_, loads) = description.split_once(", ")?;
    loads.split(' ').next()?.parse().ok()
}

fn supply_name(lane: &str) -> &'static str {
    match lane {
        "thermal" => "Supply heat",
        "power" => "Supply power",
        _ => "Supply filtration",
    }
}

/// A repeating order whose shipment is complete while others are still owed.
fn filled(obs: &SeatObservation) -> Option<String> {
    let order = obs.orders.iter().find(|o| o.scientist == obs.agent.id)?;
    loads_a_trip(&order.description)?;
    let goals = obs.scenario_item_progress.as_deref()?;
    let base = &obs.base.subsystems;
    let (_, item, goods, tank) = [
        ("thermal", "HeatCell", "heat cells", &base.thermal),
        ("power", "FuelRod", "fuel rods", &base.power),
        ("biofilter", "FilterCompound", "filters", &base.biofilter),
    ]
    .into_iter()
    .find(|(lane, ..)| order.description.starts_with(supply_name(lane)))?;
    let done = |g: &thaw_protocol::wire::ScenarioItemProgress| g.delivered >= g.required;
    let mine = goals
        .iter()
        .any(|g| g.item.observation_id() == item && done(g));
    // A tank running down still needs the trips.
    let safe = tank.buffer >= 0.5 * tank.buffer_max;
    if !(mine && safe && goals.iter().any(|g| !done(g))) {
        return None;
    }
    // Name the reserve that needs the next trip, once the station panel warns of it.
    let worst = [
        ("Heat", 4, &base.thermal),
        ("Power", 5, &base.power),
        ("Filter", 6, &base.biofilter),
    ]
    .into_iter()
    .filter(|(_, _, r)| r.buffer < 0.3 * r.buffer_max)
    .min_by(|(_, _, a), (_, _, b)| (a.buffer / a.buffer_max).total_cmp(&(b.buffer / b.buffer_max)));
    Some(match worst {
        Some((reserve, key, r)) => {
            let state = if r.buffer <= 0. { "out" } else { "low" };
            format!("All the {goods} owed are in. {reserve} is {state}. Press O then {key}.")
        }
        None => {
            let name = words::scientist_name(obs.agent.id as usize);
            format!("All the {goods} owed are in. O gives {name} another job.")
        }
    })
}

/// Seconds a strike stays on the guide line.
const NEWS: f64 = 8.;

/// The selected scientist can see a stalker where they stand.
pub(super) fn stalked(obs: &SeatObservation) -> bool {
    // On a trail, the seat's zone still names the place we left.
    let here = obs
        .agent
        .location
        .as_ref()
        .map_or(obs.agent.zone, |l| l.zone_id);
    here.is_some()
        && obs
            .visible_fauna
            .iter()
            .any(|f| f.fauna_type.as_deref() == Some("stalker") && f.zone_id == here)
}

/// Only a strike the crew experienced gives them a time to compare against.
/// A load adjustment away from Nansen applies on the next trip. A move
/// leaves immediately, even with the Orders list open.
fn stalker_warning(
    obs: &SeatObservation,
    controls: Option<&Desk>,
    still: u64,
    last_strike: Option<super::record::Strike>,
    pace: f64,
) -> Option<String> {
    if let Some(hit) = last_strike
        && (obs.tick.saturating_sub(hit.tick) as f64) < NEWS * pace
    {
        return Some(format!(
            "A stalker struck {} after {:.1} s standing still. {:.0} energy lost.",
            words::scientist_name(hit.who as usize),
            hit.still as f64 / pace,
            hit.lost
        ));
    }
    if (still as f64) < pace || !stalked(obs) {
        return None;
    }
    let leave = match controls {
        Some(desk) if desk.mode == Mode::Compose => "Esc closes the radio. ",
        Some(desk) if desk.mode == Mode::Target => "Type 100 then Enter for Nansen. ",
        Some(desk) if desk.map_off => "Press M, 100, Enter to leave. ",
        Some(_) => "Click Nansen to leave. ",
        None => "",
    };
    let name = words::scientist_name(obs.agent.id as usize);
    let mut line = format!(
        "Stalker. {leave}{name} hasn’t moved for {:.1} s.",
        still as f64 / pace
    );
    if let Some(hit) = last_strike {
        let left = hit.still.saturating_sub(still) as f64 / pace;
        line.push_str(&format!(
            " Last strike at {:.1} s.",
            hit.still as f64 / pace
        ));
        if left < 1.0 {
            line.push_str(" Move now.");
        } else {
            line.push_str(&format!(" About {left:.1} s left."));
        }
    }
    if controls.is_some_and(|d| d.orders_open && matches!(d.mode, Mode::Pick(None, _))) {
        line.push_str(" Loads change next trip.");
    }
    Some(line)
}

/// The selected scientist stands partway along an open trail with nothing to
/// do, as they do after I.
fn halted(obs: &SeatObservation) -> bool {
    let Some(at) = obs.agent.location.as_ref().filter(|l| l.kind == "on_route") else {
        return false;
    };
    let result = obs.agent.last_action_outcome.as_ref();
    let moving =
        result.is_some_and(|o| matches!(o["result"].as_str(), Some("started" | "pending")));
    let open = obs
        .visible_routes
        .iter()
        .any(|r| r.route_id == at.route_id && r.traversable);
    !moving && open
}

/// What the player's own orders are doing that the map doesn't show: one that
/// follows this one, waits, or has stopped.
fn order_news(exp: &Expedition, obs: &SeatObservation) -> Option<String> {
    let snow = snow(exp, obs.tick);
    if let Some(next) = &exp.next {
        let active = obs.orders.iter().find(|o| o.scientist == obs.agent.id);
        let name = next.trim_end_matches(" until stopped");
        let snow = snow.map_or(String::new(), |line| format!(" {line}"));
        let after = if filing(obs) {
            "the isolation is filed"
        } else if active.is_some_and(|o| o.description.starts_with("Build ")) {
            "construction"
        } else {
            "this trip"
        };
        let job = name.to_lowercase();
        return Some(format!(
            "After {after}, {job}. Press I to cancel both orders.{snow}"
        ));
    }
    let left = exp
        .walk_left
        .map(|ticks| words::span(ticks, exp.settings.pace() as f32));
    held_up(obs, &exp.record, snow, left)
}

/// The selected scientist's order is waiting, or someone's has stopped.
fn held_up(
    obs: &SeatObservation,
    record: &super::record::Record,
    snow: Option<String>,
    left: Option<String>,
) -> Option<String> {
    let own = obs.orders.iter().find(|o| o.scientist == obs.agent.id);
    if let Some(order) = own.filter(|o| o.phase == super::orders::NEXT) {
        let name = words::order(&order.description);
        let name = name.trim_end_matches(" until stopped");
        // The countdown to the snow matters more than why.
        let why = snow.unwrap_or("No one can turn back on a trail.".into());
        return Some(match left {
            Some(left) => format!("{name} starts in {left}. {why}"),
            None => format!("{name} starts when this walk ends. {why}"),
        });
    }
    if own.is_some_and(|o| o.phase == super::orders::PART) {
        let loads = obs.agent.inventory.iter().filter(|s| s.item.is_some());
        let loads = match loads.count() {
            1 => "1 load".into(),
            n => format!("{n} loads"),
        };
        let name = words::scientist_name(obs.agent.id as usize);
        return Some(format!(
            "Nothing left to gather there. {name} is bringing home {loads}."
        ));
    }
    let waiting = obs
        .orders
        .iter()
        .find(|o| o.scientist == obs.agent.id && o.phase.starts_with("waiting"));
    if let Some(order) = waiting {
        let name = words::order(&order.description);
        let name = name.trim_end_matches(" until stopped");
        // The countdown matters more than a full reserve or a closed trail.
        if let Some(line) = snow {
            return Some(if order.phase == super::orders::SNOW {
                format!("{name} is {}. {line}", order.phase)
            } else {
                line
            });
        }
        if order.phase == super::orders::FULL
            && let Some(line) = filled(obs)
        {
            return Some(line);
        }
        if order.phase == "waiting for a station" {
            return Some(format!("{name} is waiting for a free processing line."));
        }
        return Some(format!("{name} is {}.", order.phase));
    }
    let (id, reason) = record.stopped.as_ref()?;
    let name = crate::ui::words::scientist_name(*id as usize);
    // Exposure or its treatment ended the order.
    let one = obs
        .controlled_scientists
        .iter()
        .find(|s| s.scientist == *id);
    if let Some(phase) = one.and_then(|s| s.corruption_phase.as_deref())
        && ["biosphere", "interrupted", "quarantined"]
            .iter()
            .any(|w| reason.contains(w))
    {
        return match phase {
            _ if crate::seat::treatment::away(obs, *id) => None,
            "clean" => Some(format!("{name} is ready for a new order.")),
            "blending" => Some(format!(
                "{name}'s order went astray. Anyone else at Nansen can treat them."
            )),
            _ => Some(format!(
                "{name} has stopped following orders. Anyone else at Nansen can treat them."
            )),
        };
    }
    let reason = match reason.trim_end_matches('.') {
        "conversion changed" => "The furnace switched recipes. Check the pack before restarting",
        "all processing slots occupied" => "Both processing lines were busy",
        reason => reason,
    };
    let mut letters = reason.chars();
    let first: String = letters
        .next()
        .into_iter()
        .flat_map(char::to_uppercase)
        .collect();
    Some(format!(
        "{name}'s order stopped. {first}{}.",
        letters.as_str()
    ))
}

/// New stock on the second bank is useful even during dormancy. Only
/// announce it while the player can see a harvestable sample there.
fn watch(obs: &SeatObservation, pace: f32, news: Option<String>) -> String {
    let (phase, remaining) =
        super::campaign::season("long_watch", obs.tick).expect("watch seasons");
    let (season, advice) = match phase {
        "dormancy" => (
            "Dormancy",
            "Moss Hollow stops growing. Stock up on crystal.",
        ),
        "recovery" => ("Recovery", "Bring crystal in before peak growth."),
        "peak_growth" => ("Peak growth", "No new crystal. Fill the filter tanks now."),
        _ => ("Slowdown", "Collect samples before dormancy."),
    };
    let seeded = obs.known_nodes.iter().any(|n| {
        n.zone == Some(super::basin::MELTWATER)
            && n.known_at_tick == obs.tick
            && n.accessible
            && n.quantity >= 1.
            && n.resource_type.as_deref() == Some("XenofloraSample")
    });
    let clock = words::mission_clock(remaining as f64, pace);
    if let Some(news) = news {
        return format!("{season} for {clock}. {news}");
    }
    let air = &obs.base.subsystems.biofilter;
    let stocked = air.buffer > 0.8 * air.buffer_max;
    let advice = if phase == "peak_growth" && stocked {
        "No new crystal. Filters are well stocked, so bring heat."
    } else {
        advice
    };
    if seeded && air.buffer <= f64::from(LOW_FRACTION) * air.buffer_max {
        return format!("{season} for {clock}. Filters are low. Meltwater Basin has samples.");
    }
    if let Some(warning) = low(obs) {
        return format!("{season} for {clock}. {warning}");
    }
    if seeded && phase == "dormancy" {
        return format!(
            "{season} for {clock}. Moss Hollow stops growing. Meltwater Basin has samples."
        );
    }
    format!("{season} for {clock}. {advice}")
}

/// The receipt of the blight, then the public recovery window. There
/// is no live score for the delivery rate, so never claim it was met.
fn blight(
    obs: &SeatObservation,
    ep: &SeatEpisode,
    at: u64,
    last: Option<u64>,
    pace: f32,
    news: Option<String>,
) -> Option<String> {
    let elapsed = obs.tick.checked_sub(at)?;
    if (elapsed as f32) < 6. * pace {
        return Some("Kepler: Blight took the crystal at Glass Basin. There's more at Outer Ridge. Watch for grazers in the new growth.".into());
    }
    let window = ep
        .scenario_goal_groups
        .iter()
        .flat_map(|group| &group.goals)
        .find_map(|goal| match goal {
            thaw_protocol::SeatScenarioGoal::RecoverFromPlague { recovery_ticks, .. } => {
                Some(*recovery_ticks)
            }
            _ => None,
        })?;
    if elapsed >= window {
        return None;
    }
    let left = words::mission_clock((window - elapsed) as f64, pace);
    if let Some(news) = news {
        return Some(format!("Recovery window closes in {left}. {news}"));
    }
    if let Some(warning) = low(obs) {
        return Some(format!("Recovery window closes in {left}. {warning}"));
    }
    let next = if missing(obs, "HeatCell") {
        "Bring heat from Rime Shelf."
    } else if missing(obs, "FilterCompound") {
        "Moss Hollow has samples away from the herd."
    } else if missing(obs, "FuelRod") {
        "Help Kepler get crystal from Outer Ridge."
    } else {
        "Keep deliveries coming, even after the orders are in."
    };
    let receipt = if let Some(tick) = last.filter(|&tick| at < tick && tick <= obs.tick) {
        let age = words::mission_clock((obs.tick - tick) as f64, pace);
        format!("Last delivery {age} ago.")
    } else {
        "No new deliveries yet.".into()
    };
    Some(format!("Recovery time left {left}. {receipt} {next}"))
}

/// The calendar is public. Only a current sighting can add a stock estimate
/// or confirm that the grazers have arrived.
fn reserve(
    obs: &SeatObservation,
    phase: &str,
    remaining: u64,
    pace: f32,
    news: Option<String>,
) -> String {
    use super::basin::MOSS;
    let clock = words::mission_clock(remaining as f64, pace);
    let season = match phase {
        "dormancy" => format!("Growth in {clock}"),
        "recovery" => format!("Frost in {clock}"),
        _ => "Growth stopped".into(),
    };
    let patch = stock(obs, MOSS);
    let samples = patch.map_or_else(String::new, |n| {
        format!(", about {:.0} samples", n.quantity)
    });
    let grazing = obs
        .visible_fauna
        .iter()
        .any(|f| f.zone_id == Some(MOSS) && f.fauna_type.as_deref() == Some("trellis_grazer"));
    let target = obs
        .scenario_pollution_progress
        .iter()
        .flatten()
        .find(|g| g.zone_id == MOSS);
    let dirty = target.is_some_and(|g| g.current_level > g.max_level);
    let active = obs.orders.iter().find(|o| o.scientist == obs.agent.id);
    let advice = if active.is_some_and(|o| o.description.starts_with("Supply heat")) {
        "Each ore load adds 20% pollution. Stop after two."
    } else if active.is_some_and(|o| o.description.starts_with("Supply filtration")) {
        "Each load of samples removes 20% pollution."
    } else if missing(obs, "HeatCell") {
        "O then 1 for heat. Stop after two loads."
    } else if missing(obs, "FilterCompound") || dirty {
        if patch.is_none() {
            "Check the patch at Moss Hollow."
        } else if patch.is_some_and(|n| n.quantity < 1.) {
            if phase == "frost" {
                "No more growth this shift. Take samples sooner next time."
            } else {
                "Wait for samples to clean Moss Hollow."
            }
        } else if grazing {
            "Grazers at Moss Hollow. O then 3 for samples now."
        } else {
            "O then 3 for filters. Each load cleans the patch."
        }
    } else if target.is_some() {
        "Air clear. Leave the ore and hold F to finish."
    } else {
        "Check the air at Moss Hollow before shift end."
    };
    let advice = news.as_deref().unwrap_or(advice);
    format!("{season}{samples}. {advice}")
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
        return "Enter starts the shift. V switches between helmet and map. Esc pauses.".into();
    }
    let obs = &v.obs;
    let ep = &hello.episode;
    let kind = exp.settings.kind();
    if exp.watching {
        return "Watching your shift. Hold F to fast-forward. Esc pauses.".into();
    }
    // Keep the warning visible while the player changes the next trip or
    // holds F through the slowdown at the dig site.
    if let Some(line) = stalker_warning(
        obs,
        (kind == "one_more_reading" && exp.settings.guided).then_some(desk),
        exp.record.still(obs.agent.id, obs.tick),
        exp.record.struck,
        exp.settings.pace(),
    ) {
        return if exp.fast || exp.slowed.is_some() {
            format!("Release F. {line}")
        } else {
            line
        };
    }
    if let Some(news) = exp.slowed {
        return format!("{news} Back at normal speed. Release F.");
    }
    if kind == "seed_reserve"
        && let Some((phase, remaining)) = super::campaign::season(kind, obs.tick)
    {
        return reserve(
            obs,
            phase,
            remaining,
            exp.settings.pace() as f32,
            order_news(exp, obs),
        );
    }
    if exp.fast {
        let times = (super::FAST_RATE / exp.settings.pace()).round();
        return format!("Time is running {times}x faster. Release F to slow down.");
    }
    if kind == "cold_chain" {
        return super::cold_chain::guide(obs, exp.settings.pace() as f32, exp.settings.guided);
    }
    if kind == "long_watch" {
        return watch(obs, exp.settings.pace() as f32, order_news(exp, obs));
    }
    if kind == "blight"
        && let Some(at) = exp.record.blight
        && let Some(line) = blight(
            obs,
            ep,
            at,
            exp.record.post_blight_delivery,
            exp.settings.pace() as f32,
            order_news(exp, obs),
        )
    {
        return line;
    }
    if kind == "send_home" {
        let hold = crate::seat::hud::hold_counts(obs);
        let ice = hold.iter().find(|(item, ..)| item == "Frostglass");
        let full = !hold.is_empty() && hold.iter().all(|(_, have, need)| have >= need);
        let worn = obs
            .controlled_scientists
            .iter()
            .any(|c| c.exposure.is_some_and(|level| level > 0.6));
        return if worn
            && obs.agent.zone == Some(ep.outpost.zone_id)
            && !crate::seat::treatment::away(obs, obs.agent.id)
        {
            "Curie: You’ve had a heavy dose. Choose treatment in Orders before going out again."
                .into()
        } else if !exp.record.dispatched && !seat.ice_melted && desk.orders_open {
            "Set Deliver to first. Then send this person for ice, or on a supply run.".into()
        } else if !exp.record.dispatched && !seat.ice_melted {
            "O opens Orders. Set Deliver to for everyone, then send all four to the ice or take two full packs yourself.".into()
        } else if let Some(line) = order_news(exp, obs) {
            line
        } else if let Some(warning) = low(obs) {
            let next = if full {
                "Hold full. Feed Nansen now."
            } else {
                "Check Deliver to in Orders."
            };
            format!("Dewar: {warning} {next}")
        } else if full {
            "Dewar: Hold’s full. The rest is ours. Keep the reserves up until departure.".into()
        } else if seat.ice_melted && ice.is_some_and(|(_, have, need)| have < need) {
            "The ridge has thawed. Only ice already collected can still go aboard. Process it at Nansen.".into()
        } else if seat.hold.is_none() {
            "Only frostglass goes aboard. In Orders, change Deliver to so the crew can load other goods.".into()
        } else if let Some((_, have, need)) = ice
            && have < need
        {
            format!(
                "Frostglass {have}/{need}. Every load needs processing at Nansen. Keep an eye on the reserves."
            )
        } else {
            let owed = hold
                .iter()
                .filter(|(_, have, need)| have < need)
                .map(|(name, have, need)| format!("{name} {}", need - have))
                .collect::<Vec<_>>()
                .join(", ");
            format!("Ice aboard. Still due in the hold: {owed}. Press O to help a supply run.")
        };
    }
    // At a site the snow will cut off, how long is left matters most.
    if let Some(left) = exp.leave_by
        && let Some((shut, open)) = exp.snow.iter().find(|(shut, _)| obs.tick < *shut)
        && shut - obs.tick <= FORECAST
    {
        let name = |id: Option<u32>| {
            let zone = ep.zones.iter().find(|z| Some(z.zone_id) == id)?;
            let name = zone.name.as_deref();
            Some(words::zone_name(name, zone.zone_id, ep.outpost.zone_id))
        };
        let site = name(obs.agent.zone).unwrap_or("this site".into());
        let round = name(exp.way_round);
        let weather = if exp.settings.water() {
            "water"
        } else {
            "snow"
        };
        let pace = exp.settings.pace() as f32;
        return if left >= 0 {
            let left = words::mission_clock(left as f64, pace);
            let other = match round {
                Some(by) => format!(" to beat the {weather}, or walk home by {by}."),
                None if *open >= exp.duration => {
                    format!(". The trail won't open again after the {weather}.")
                }
                None => format!(" to beat the {weather}, or stay until the trail opens."),
            };
            format!("Leave {site} within {left}{other}")
        } else if let Some(by) = round {
            format!("Too late to beat the {weather}. The way home is by {by}.")
        } else {
            let shut = words::mission_clock((shut - obs.tick) as f64, pace);
            format!(
                "Too late to beat the {weather}. The trail shuts in {shut} and holds anyone on it."
            )
        };
    }
    // A repeating order sets off again by itself. Say so while there is time
    // to give another.
    let home = Some(ep.outpost.zone_id);
    let location = obs.agent.location.as_ref();
    let returning = obs.agent.zone == home || location.is_some_and(|l| l.heading_to_zone == home);
    let active = obs.orders.iter().find(|o| o.scientist == obs.agent.id);
    if returning
        && kind == "living_colony"
        && matches!(mode, Mode::Idle)
        && (cargo(obs, "XenofloraSample") || cargo(obs, "FilterCompound"))
        && exp.next.is_none()
        && let Some(order) = active
        && order.description.starts_with(supply_name("biofilter"))
        && loads_a_trip(&order.description).is_some()
    {
        return "Filters repeat as soon as you deliver. Press O then 1 to queue heat instead."
            .into();
    }
    if returning
        && let Some(order) = active
        && ![super::orders::SNOW, super::orders::WATER].contains(&order.phase.as_str())
        && exp.next.is_none()
        && let Some(loads) = loads_a_trip(&order.description)
        && let Some((lane, _)) = exp.cut_off.iter().find(|(lane, fewest)| {
            (1..=loads).contains(fewest)
                && exp.sets_out.contains(lane)
                && order.description.starts_with(supply_name(lane))
        })
        && let Some((shut, _)) = exp.snow.iter().find(|(shut, _)| obs.tick < *shut)
    {
        let left = words::mission_clock((shut - obs.tick) as f64, exp.settings.pace() as f32);
        let (covers, site) = (
            if exp.settings.water() {
                "Water covers"
            } else {
                "Snow shuts"
            },
            exp.snow_site.as_deref().unwrap_or("supply"),
        );
        if seat.snow_route != Some(SnowRoute::Wait)
            && let Some((_, by)) = exp.rounds.iter().find(|(l, _)| l == lane)
        {
            let by = self::site(ep, *by);
            return format!(
                "{covers} the {site} trail in {left}. The next trip comes home by {by}."
            );
        }
        return format!(
            "{covers} the {site} trail in {left}. {} may have to wait out there until it opens. Order something else to avoid that.",
            words::order(supply_name(lane))
        );
    }
    // Until it is gone, a leviathan matters more than what an order waits for.
    if matches!(mode, Mode::Idle)
        && let Some(line) = landing(exp, obs)
    {
        return line;
    }
    // An order that is held up is news, so it shows with the guide off too.
    if let Some(line) = order_news(exp, obs) {
        return line;
    }
    if matches!(mode, Mode::Idle)
        && let Some(line) = snow(exp, obs.tick)
    {
        if kind == "night_shift"
            && exp.settings.guided
            && let Some(owed) = heat_due(obs)
        {
            return format!("{line} Heat cells due by morning: {owed}.");
        }
        return line;
    }
    if !exp.settings.guided {
        return patches(obs, exp, ep).unwrap_or_default();
    }
    let busy = input::in_flight(Some(obs));
    if matches!(kind, "field_emergency" | "reconnect_expedition")
        && busy
        && obs.agent.last_action_outcome.as_ref().is_some_and(|o| {
            o["action_executed"]["action_type"] == "repel"
                || o["action_submitted"]["action_type"] == "repel"
        })
    {
        return "Hold position while your signal goes out.".into();
    }
    if kind == "field_emergency"
        && let Some(line) = visit(obs, ep, exp.settings.pace() as f32)
    {
        return line;
    }
    if exp.landing.is_none()
        && input::repel_zone(&obs.available_actions).is_some()
        && !exp.record.repelled
    {
        if kind == "reconnect_expedition" {
            return reach(obs, ep);
        }
        if kind == "far_shore" {
            return super::basin::signal(exp, obs);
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
    let spare =
        active.is_none() && !busy && cargo(obs, "BuildingMaterial") && matches!(mode, Mode::Idle);
    if spare && let Some((_, site)) = &seat.field_site {
        return format!(
            "Building material stays in your pack. Open Orders to finish the field station at {site}."
        );
    }
    let run = next_run(obs, &exp.settings);
    match mode {
        Mode::Pick(None, _) if desk.orders_open => {
            if kind == "living_colony" && active.is_some() {
                return "A different supply starts after this trip. Stop the order first to switch now.".into();
            }
            if let Some(line) = patches(obs, exp, ep) {
                return line;
            }
            if let Some(order) = active {
                return if order.description.starts_with("Supply ") {
                    "A different supply starts after this trip. Press I to stop the trip first."
                        .into()
                } else if order.description.starts_with("Build ") {
                    "Let construction finish to use the kit. Press I to stop work.".into()
                } else {
                    "Choose a replacement order. Esc keeps the current one.".into()
                };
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
                    return if missing(obs, "FilterCompound") {
                        "Press 6 for full packs of filters, or 3 for one load."
                    } else {
                        "The shipment is in. Choose a trip for the lowest reserve."
                    }
                    .into();
                }
                if seat.field_site.is_some() {
                    return "Choose Build a field station to process filters at Moss Hollow."
                        .into();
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
            return "Choose the ore. One load makes four heat cells.".into();
        }
        Mode::Pick(Some(_), _) => {
            return "Choose an item by number or click. Esc closes this list.".into();
        }
        Mode::Target
            if kind == "first_supply" && exp.settings.crew() && !begun(obs, "HeatCell") =>
        {
            return if cargo(obs, "GeothermalOre") || cargo(obs, "HeatCell") {
                "Click Station Nansen, or type 100 and press Enter."
            } else {
                "Click Rime Shelf, or type 107 and press Enter."
            }
            .into();
        }
        _ => {}
    }
    if active.is_some() && run.is_some() && super::can_switch_scientists(obs) {
        return "Order underway. Press Tab to switch to a free scientist.".into();
    }
    if let Some(order) = active {
        if matches!(mode, Mode::Idle) {
            if kind == "far_shore"
                && cargo(obs, "XenofloraSample")
                && obs.agent.location.as_ref().and_then(|l| l.heading_to_zone)
                    == Some(super::basin::MOSS)
            {
                return "Carrying shore samples home through Moss Hollow. A field station there can process them.".into();
            }
            if kind == "reconnect_expedition" {
                if leviathan(obs).is_some() {
                    return reach(obs, ep);
                }
                let heard = hearing(obs);
                let crew = ep.agent_count.saturating_sub(1) as usize;
                if heard < crew {
                    return format!(
                        "{heard} of {crew} can hear a call. Return to Nansen or use a relay."
                    );
                }
                return "Everyone can hear you. Hold F until the next delivery or warning.".into();
            }
            if kind == "one_more_reading" {
                return low(obs).unwrap_or_else(|| "Hold F until the next delivery or warning. Check heat and power before repeating.".into());
            }
        }
        // A repeating supply order must not hide the newly funded control.
        if kind == "research_fieldwork"
            && exp.record.funded.is_some()
            && !exp.record.opened
            && matches!(mode, Mode::Idle)
        {
            if order.description.starts_with("Open the trail") {
                return "Opening the trail at Rime Shelf. Kepler will head for crystal when it opens.".into();
            }
            return branches(ep, obs, exp, seat);
        }
        if kind == "flood_recovery" && obs.visible_routes.iter().any(|r| !r.traversable) {
            return "Causeway flooded. The order follows the detour over Ice bridge and the spur."
                .into();
        }
        if let Some(line) = filled(obs) {
            return line;
        }
        // The scientist's card names an order that runs normally.
        return patches(obs, exp, ep).unwrap_or_default();
    }
    if busy {
        if let Some(line) = patches(obs, exp, ep) {
            return line;
        }
        if halted(obs) {
            return "Stopped on the trail. Press M to walk on.".into();
        }
        if let Some(id) = obs.agent.location.as_ref().and_then(|l| l.heading_to_zone) {
            return format!(
                "Walking to {}. V switches between helmet and map.",
                site(ep, id)
            );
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
            Some("build") if seat.field_site.is_some() => "Building the field station.",
            Some("build") => "Assembling the relay.",
            _ => "Work underway. Wait for it to finish before the next command.",
        }
        .into();
    }
    if kind == "far_shore" {
        return super::basin::coach(exp, obs, mode);
    }
    if kind == "reconnect_expedition" {
        return reach(obs, ep);
    }
    if kind == "aftershock" {
        return aftershock(obs, ep.outpost.zone_id);
    }
    if kind == "research_fieldwork" {
        return branches(ep, obs, exp, seat);
    }
    let Some((item, lane, key)) = run else {
        let spare = spare
            .then(|| "Building material stays in your pack for construction or repairs.".into());
        return patches(obs, exp, ep)
            .or(spare)
            .unwrap_or_else(|| waiting(obs, exp.settings.kind(), exp.record.repelled));
    };
    if kind == "first_supply" && !begun(obs, "HeatCell") && exp.settings.crew() {
        return heat_lesson(obs, ep).into();
    }
    // The card says how long treatment lasts.
    if kind == "basin_breathes" && crate::seat::treatment::away(obs, obs.agent.id) {
        return "Tab to someone who can work.".into();
    }
    if !input::deposit_options(Some(obs)).is_empty() {
        return "Press D to deliver the finished shipment.".into();
    }
    if !input::process_options(Some(obs)).is_empty() && wanted(obs) {
        return "Press P to process your cargo at Nansen.".into();
    }
    if let Some(line) = patches(obs, exp, ep) {
        return line;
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
    if kind == "night_shift"
        && let Some(owed) = heat_due(obs)
    {
        return format!(
            "Heat cells due by morning: {owed}. O then 1 brings four. O then 2 helps Kepler with power."
        );
    }
    if kind == "changing_habitat"
        && let Some(line) = owed_power(obs)
    {
        return line;
    }
    // Who goes out next, and for what, is the mission.
    if kind == "basin_breathes" {
        return waiting(obs, exp.settings.kind(), exp.record.repelled);
    }
    let trip = match (kind, item) {
        ("flood_recovery", _) if obs.visible_routes.iter().any(|r| !r.traversable) => {
            "Use the high route. "
        }
        ("flood_recovery", _) if exp.snow.iter().any(|(at, _)| obs.tick < *at) => {
            "Send supplies before the flood. "
        }
        _ => "",
    };
    format!("{trip}Press O then {key} to assign a {lane} trip.")
}

#[cfg(test)]
mod tests {
    use super::*;

    fn first_view() -> SeatObservation {
        crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::View(v) => Some(v.obs),
                _ => None,
            })
            .unwrap()
    }

    fn playing(id: &str) -> (SeatRes, Expedition) {
        let mut seat = crate::seat::state::SeatState::new(false);
        for message in crate::seat::fixtures::capture() {
            seat.apply(message);
        }
        seat.end = None;
        seat.clock = Some(thaw_protocol::SeatClock {
            seq: 1,
            tick: 100,
            state: "running".into(),
            pace_tps: 15.,
        });
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.orders.clear();
        obs.base.subsystems.biofilter.buffer = obs.base.subsystems.biofilter.buffer_max;
        let mut exp = Expedition::sample();
        assert!(exp.settings.select(id), "{id}");
        (SeatRes(seat), exp)
    }

    #[test]
    fn missions_with_their_own_line_still_say_what_your_order_does() {
        for id in [
            "long_watch_412",
            "seed_reserve_913",
            "send_home",
            "night_shift",
        ] {
            let (mut seat, mut exp) = playing(id);
            exp.record.dispatched = true;
            let desk = Desk::default();
            let quiet = coach(&seat, &exp, &desk);
            assert!(!quiet.contains("Press I to cancel"), "{id}: {quiet}");
            exp.next = Some("Supply power until stopped".into());
            let line = coach(&seat, &exp, &desk);
            let next = "After this trip, supply power. Press I to cancel both orders.";
            assert!(line.contains(next), "{id}: {line}");
            exp.next = None;
            let me = seat.latest.as_ref().unwrap().obs.agent.id;
            exp.record.stopped = Some((me, "no supplies in reach".into()));
            let line = coach(&seat, &exp, &desk);
            assert!(line.contains("order stopped. No supplies"), "{id}: {line}");
            exp.record.stopped = None;
            let obs = &mut seat.latest.as_mut().unwrap().obs;
            obs.orders = vec![thaw_protocol::SeatOrder {
                scientist: me,
                description: "Supply filtration until stopped".into(),
                phase: "waiting for a station".into(),
                started_tick: 1,
            }];
            let line = coach(&seat, &exp, &desk);
            let wait = "Supply filters is waiting for a free processing line.";
            assert!(line.contains(wait), "{id}: {line}");
        }
    }

    #[test]
    fn the_watch_only_asks_for_filters_there_is_room_for() {
        let mut obs = first_view();
        obs.tick = (1..5000)
            .find(|t| super::super::campaign::season("long_watch", *t).unwrap().0 == "peak_growth")
            .unwrap();
        let tanks = &mut obs.base.subsystems;
        for tank in [&mut tanks.thermal, &mut tanks.power, &mut tanks.biofilter] {
            tank.buffer = 0.5 * tank.buffer_max;
        }
        assert!(watch(&obs, 30., None).contains("Fill the filter tanks now."));
        let tank = &mut obs.base.subsystems.biofilter;
        tank.buffer = 0.84 * tank.buffer_max;
        assert!(watch(&obs, 30., None).contains("bring heat"));
        // The panel turns amber at the same level.
        let tank = &mut obs.base.subsystems.power;
        tank.buffer = 0.27 * tank.buffer_max;
        assert!(watch(&obs, 30., None).contains("Power is low."));
    }

    #[test]
    fn leftover_building_material_does_not_hide_the_next_step() {
        let (mut seat, exp) = playing("far_shore");
        let desk = Desk::default();
        let home = seat.hello.as_ref().unwrap().episode.outpost.zone_id;
        let agent = &mut seat.latest.as_mut().unwrap().obs.agent;
        (agent.zone, agent.location, agent.last_action_outcome) = (Some(home), None, None);
        let before = coach(&seat, &exp, &desk);
        let obs = &mut seat.latest.as_mut().unwrap().obs;
        obs.agent.inventory[0].item = Some("BuildingMaterial".into());
        obs.agent.inventory[0].quantity = 2.;
        assert!(
            !before.is_empty() && !before.starts_with("Walking"),
            "{before}"
        );
        assert_eq!(coach(&seat, &exp, &desk), before);
        seat.field_site = Some((135, "Moss Hollow".into()));
        let line = coach(&seat, &exp, &desk);
        assert!(
            line.contains("finish the field station at Moss Hollow"),
            "{line} / {before}"
        );
    }

    #[test]
    fn the_stalker_clock_stays_in_orders_and_learns_only_from_an_observed_strike() {
        let mut obs = first_view();
        obs.tick = 600;
        obs.agent.zone = Some(121);
        obs.agent.location = None;
        obs.visible_fauna = serde_json::from_value(serde_json::json!([
            {"fauna_type": "stalker", "zone_id": 121}
        ]))
        .unwrap();
        let mut desk = Desk::new();
        desk.mode = Mode::Pick(None, vec![]);
        desk.orders_open = true;
        assert_eq!(stalker_warning(&obs, Some(&desk), 29, None, 30.), None);
        let first = stalker_warning(&obs, Some(&desk), 45, None, 30.).unwrap();
        assert!(first.contains("1.5 s"));
        assert!(first.contains("next trip") && first.contains("Click Nansen"));
        assert!(!first.contains("strike") && !first.contains("left"));
        let mut hit = super::super::record::Strike {
            who: obs.agent.id,
            tick: obs.tick,
            still: 135,
            lost: 156.,
        };
        let news = stalker_warning(&obs, None, 135, Some(hit), 30.).unwrap();
        assert!(news.contains("4.5 s") && news.contains("156 energy lost"));
        hit.tick = 300;
        desk.map_off = true;
        for (pace, left) in [(30., "3.0 s left"), (15., "6.0 s left")] {
            let next = stalker_warning(&obs, Some(&desk), 45, Some(hit), pace).unwrap();
            assert!(next.contains(left) && next.contains("M, 100, Enter"));
        }
        let urgent = stalker_warning(&obs, None, 120, Some(hit), 30.).unwrap();
        assert!(urgent.contains("Move now") && !urgent.contains("Nansen"));
        obs.agent.location = Some(
            serde_json::from_value(serde_json::json!({
                "kind": "on_route", "route_id": 2
            }))
            .unwrap(),
        );
        assert_eq!(stalker_warning(&obs, Some(&desk), 45, Some(hit), 30.), None);
        obs.agent.location = None;
        obs.visible_fauna.clear();
        assert_eq!(stalker_warning(&obs, Some(&desk), 45, Some(hit), 30.), None);
        obs.agent.inventory = vec![thaw_protocol::SeatSlot {
            slot: 0,
            item: Some("CryoCrystal".into()),
            quantity: 1.,
            quality: 0.75,
        }];
        assert!(waiting(&obs, "one_more_reading", false).contains("O then 2"));
    }

    #[test]
    fn assigning_every_supply_trip_does_not_count_as_delivery() {
        let mut settings = crate::expedition::Campaign::default();
        assert!(settings.select("station_receipts_654"));
        let mut obs = first_view();
        obs.orders = [(0, "heat"), (3, "power")]
            .into_iter()
            .map(|(scientist, lane)| thaw_protocol::SeatOrder {
                scientist,
                description: format!("Supply {lane}"),
                phase: "processing".into(),
                started_tick: 0,
            })
            .collect();
        for (heat, fuel) in [(0, 0), (1, 0), (1, 1)] {
            obs.scenario_item_progress = serde_json::from_value(serde_json::json!([
                {"item": "HeatCell", "delivered": heat, "required": 1},
                {"item": "FuelRod", "delivered": fuel, "required": 1}
            ]))
            .unwrap();
            assert!(next_run(&obs, &settings).is_none());
            let line = waiting(&obs, settings.kind(), false);
            if heat + fuel < 2 {
                assert!(line.starts_with("Deliveries still due"));
            } else {
                assert!(line.starts_with("All deliveries in"));
            }
        }
    }

    #[test]
    fn evidence_uses_elapsed_time_and_names_the_reported_site() {
        let mut ep = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::Hello(h) => Some(h.episode),
                _ => None,
            })
            .unwrap();
        ep.zones[0].name = Some("Rime Shelf".into());
        let warning = Alert {
            sender: 3,
            zone: ep.zones[0].zone_id,
            sent: 1860,
            heard: 1905,
            seen: None,
        };
        assert_eq!(evidence_time(warning.sent, 30.), "1:02 elapsed");
        assert_eq!(
            sighting(&warning, &ep),
            "Wegener reported a leviathan at Rime Shelf."
        );
    }

    #[test]
    fn reconnect_waits_for_distinct_replies_and_arrivals_before_signaling() {
        use serde_json::json;
        let mut ep = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::Hello(h) => Some(h.episode),
                _ => None,
            })
            .unwrap();
        ep.agent_count = 4;
        let mut obs = first_view();
        obs.tick = ANSWER;
        obs.agent.id = 0;
        obs.agent.energy = 100.;
        obs.agent.inventory.clear();
        obs.world = serde_json::from_value(json!([
            {"zone_id": 121, "has_leviathan": true, "resources": []}
        ]))
        .unwrap();
        obs.team = serde_json::from_value(json!([
            {"agent_id": 1, "zone": 121, "in_view": true},
            {"agent_id": 2, "zone": 121, "in_view": true},
            {"agent_id": 3, "zone": 121, "in_view": true, "action": "moving"}
        ]))
        .unwrap();
        obs.available_actions.can_repel = Some(json!({
            "in_leviathan_zone": true, "leviathan_zone": 121, "repel_threshold": 4
        }));
        obs.available_actions.can_send_message = Some(thaw_protocol::SeatSendInfo {
            bandwidth_remaining: None,
            agents_in_comm_range: vec![1, 2, 3],
        });
        let reply = |sender, zone, tick| thaw_protocol::SeatRadioMessage {
            sender,
            tick,
            received_tick: tick,
            payload: json!({"Ping": {"kind": "go", "zone_id": zone}}),
        };
        obs.radio = vec![
            reply(1, 121, 10),
            reply(1, 121, 20),
            reply(2, 121, 0),
            reply(3, 121, 10),
            reply(3, 100, 20),
        ];
        assert_eq!(rally(&obs, 121).answered, 1);
        assert!(reach(&obs, &ep).contains("Press C"));
        obs.available_actions.can_send_message = None;
        assert!(reach(&obs, &ep).contains("Call from"));
        obs.radio.extend([reply(2, 121, 30), reply(3, 121, 30)]);
        assert!(reach(&obs, &ep).contains("Wait at"));
        obs.team[2].action = Some("idle".into());
        assert!(reach(&obs, &ep).contains("Press R"));
        obs.available_actions.can_repel = None;
        assert!(reach(&obs, &ep).contains("Meet them"));
    }

    /// A cold player was told to fetch heat with the power nearly out, and
    /// again six seconds before the end.
    #[test]
    fn the_heat_hint_gives_way_to_a_low_reserve_and_to_the_clock() {
        let (mut ep, mut obs) = (None, None);
        for m in crate::seat::fixtures::session() {
            match m {
                thaw_protocol::SeatServerMessage::Hello(h) => ep = Some(h.episode),
                thaw_protocol::SeatServerMessage::View(v) => obs = Some(v.obs),
                _ => {}
            }
        }
        let (mut ep, mut obs) = (ep.unwrap(), obs.unwrap());
        obs.agent.zone = Some(ep.outpost.zone_id);
        obs.agent.inventory.clear();
        obs.world.clear();
        let base = &mut obs.base.subsystems;
        for r in [&mut base.thermal, &mut base.power, &mut base.biofilter] {
            r.buffer = r.buffer_max;
        }
        ep.max_ticks = Some(obs.tick + HEAT_TRIP);
        assert_eq!(reach(&obs, &ep), "Press O then 4 for a full pack of heat.");
        ep.max_ticks = Some(obs.tick + HEAT_TRIP - 1);
        assert_eq!(reach(&obs, &ep), "");
        let max = obs.base.subsystems.power.buffer_max;
        obs.base.subsystems.power.buffer = 0.2 * max;
        assert_eq!(
            reach(&obs, &ep),
            "Power is low. If it runs dry the walls start to crack."
        );
        obs.base.subsystems.power.buffer = 0.;
        assert_eq!(reach(&obs, &ep), "Power is out and the walls are cracking.");
        obs.base.subsystems.thermal.buffer = 0.1;
        assert_eq!(
            reach(&obs, &ep),
            "Power is out and the walls are cracking. Heat next."
        );
        obs.base.subsystems.thermal.buffer = 0.;
        assert_eq!(
            reach(&obs, &ep),
            "Heat and Power are out. The walls are going fast."
        );
    }

    #[test]
    fn the_reserve_clock_does_not_imply_visible_stock_or_grazers() {
        use super::super::{basin::MOSS, campaign::season};
        use thaw_protocol::{ScenarioPollutionProgress, seat::SeatKnownNode};
        let phase = |tick| season("seed_reserve", tick).unwrap();
        assert_eq!(phase(419), ("dormancy", 1));
        assert_eq!(phase(420), ("recovery", 620));
        assert_eq!(phase(1040).0, "frost");
        let mut obs = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::View(v) => Some(v.obs),
                _ => None,
            })
            .unwrap();
        obs.tick = 1042;
        obs.orders.clear();
        obs.visible_fauna.clear();
        obs.scenario_item_progress = None;
        obs.scenario_pollution_progress = Some(vec![ScenarioPollutionProgress {
            zone_id: MOSS,
            current_level: 0.2,
            max_level: 0.,
        }]);
        obs.known_nodes = vec![SeatKnownNode {
            node_id: None,
            zone: Some(MOSS),
            resource_type: Some("XenofloraSample".into()),
            quantity: 9.1,
            quantity_max: Some(22.),
            regen_rate: Some(0.),
            accessible: true,
            known_at_tick: 1041,
            source: "observed".into(),
        }];
        let read = |obs: &SeatObservation| reserve(obs, "frost", 300, 30., None);
        assert_eq!(
            read(&obs),
            "Growth stopped. Check the patch at Moss Hollow."
        );
        obs.known_nodes[0].known_at_tick = obs.tick;
        assert!(read(&obs).contains("about 9 samples"));
        assert!(!read(&obs).contains("Grazers"));
        obs.visible_fauna.push(
            serde_json::from_value(serde_json::json!({
                "zone_id": MOSS, "fauna_type": "trellis_grazer"
            }))
            .unwrap(),
        );
        assert!(read(&obs).contains("Grazers"));
        obs.scenario_pollution_progress.as_mut().unwrap()[0].current_level = 0.;
        assert!(read(&obs).contains("Air clear"));
    }

    #[test]
    fn a_safe_load_waits_for_the_neighbor_to_seed_it_on_schedule() {
        use super::super::campaign::{Campaign, Difficulty};
        use crate::seat::state::Harvest;
        let mut campaign = Campaign::default();
        assert!(campaign.select("living_colony"));
        campaign.difficulty = Difficulty::Standard;
        let patches = campaign.patches();
        let mut obs = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::View(v) => Some(v.obs),
                _ => None,
            })
            .unwrap();
        obs.tick = 119;
        let bank = |id, quantity| thaw_protocol::seat::SeatKnownNode {
            node_id: None,
            zone: Some(id),
            resource_type: Some("XenofloraSample".into()),
            quantity,
            quantity_max: Some(30.),
            regen_rate: Some(0.),
            accessible: true,
            known_at_tick: 119,
            source: "observed".into(),
        };
        obs.known_nodes = vec![bank(135, 29.999), bank(142, 14.)];
        let now = harvest(&patches, &obs);
        assert_eq!(
            now[&135],
            Harvest {
                spare: 3,
                next_tick: None
            }
        );
        assert_eq!(
            now[&142],
            Harvest {
                spare: 0,
                next_tick: Some(420)
            }
        );
        obs.known_nodes = vec![bank(135, 18.), bank(142, 14.999)];
        assert_eq!(harvest(&patches, &obs)[&135].next_tick, Some(140));
        obs.known_nodes[1].quantity = 14.;
        assert_eq!(harvest(&patches, &obs)[&135].next_tick, Some(160));
        obs.known_nodes[0].quantity = 14.;
        assert_eq!(harvest(&patches, &obs)[&135].next_tick, None);
        obs.known_nodes[1].known_at_tick = 118;
        assert!(!harvest(&patches, &obs).contains_key(&142));
    }

    #[test]
    fn a_shipment_is_out_of_reach_only_when_the_banks_and_the_pack_fall_short() {
        let mut obs = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::View(v) => Some(v.obs),
                _ => None,
            })
            .unwrap();
        obs.orders.clear();
        obs.agent.inventory.clear();
        obs.agent.last_action_outcome = None;
        obs.scenario_item_progress = serde_json::from_value(serde_json::json!([
            {"item": "FilterCompound", "delivered": 16, "required": 24}
        ]))
        .unwrap();
        assert!(!input::in_flight(Some(&obs)));
        // Two full loads make the eight still owed. Four samples make three.
        assert!(!hopeless(&obs, [5., 5.].into_iter()));
        assert!(hopeless(&obs, [4., 4.].into_iter()));
    }

    #[test]
    fn three_signals_opens_with_heat_even_though_only_the_crew_owe_shipments() {
        let mut obs = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::View(v) => Some(v.obs),
                _ => None,
            })
            .unwrap();
        obs.scenario_item_progress = serde_json::from_value(serde_json::json!([
            {"item": "FuelRod", "delivered": 0, "required": 16},
            {"item": "FilterCompound", "delivered": 0, "required": 16}
        ]))
        .unwrap();
        let mut settings = crate::expedition::Campaign::default();
        assert!(settings.select("three_signals"));
        for tick in [0, 1500] {
            obs.tick = tick;
            assert!(next_run(&obs, &settings).is_none());
        }
        assert!(waiting(&obs, settings.kind(), false).contains("heat trip"));
    }

    #[test]
    fn dormancy_only_points_to_samples_the_seat_can_still_see() {
        let mut obs = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::View(v) => Some(v.obs),
                _ => None,
            })
            .unwrap();
        obs.tick = 120;
        obs.base.subsystems.biofilter.buffer = 1.;
        obs.known_nodes = vec![thaw_protocol::SeatKnownNode {
            node_id: Some(1),
            zone: Some(super::super::basin::MELTWATER),
            resource_type: Some("XenofloraSample".into()),
            quantity: 4.,
            quantity_max: Some(25.),
            regen_rate: Some(0.),
            accessible: true,
            known_at_tick: obs.tick,
            source: "observed".into(),
        }];
        let line = watch(&obs, 30., None);
        assert!(line.contains("Dormancy") && line.contains("Meltwater Basin"));
        obs.tick += 1;
        assert!(!watch(&obs, 30., None).contains("Meltwater Basin"));
        obs.known_nodes[0].known_at_tick = obs.tick;
        obs.known_nodes[0].quantity = 0.;
        assert!(!watch(&obs, 30., None).contains("Meltwater Basin"));
    }

    #[test]
    fn a_repeating_order_says_when_its_shipment_is_in() {
        let mut obs = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::View(v) => Some(v.obs),
                _ => None,
            })
            .unwrap();
        obs.orders = vec![thaw_protocol::SeatOrder {
            scientist: obs.agent.id,
            description: "Supply power until stopped".into(),
            phase: "traveling".into(),
            started_tick: 0,
        }];
        for r in [
            &mut obs.base.subsystems.thermal,
            &mut obs.base.subsystems.biofilter,
        ] {
            r.buffer = r.buffer_max;
        }
        let mut owed = |fuel, heat, tank: f64| {
            obs.scenario_item_progress = serde_json::from_value(serde_json::json!([
                {"item": "FuelRod", "delivered": fuel, "required": 24},
                {"item": "HeatCell", "delivered": heat, "required": 16}
            ]))
            .unwrap();
            let power = &mut obs.base.subsystems.power;
            power.buffer = tank * power.buffer_max;
            filled(&obs)
        };
        assert_eq!(owed(21, 0, 1.), None);
        assert_eq!(owed(24, 0, 0.3), None);
        assert_eq!(owed(24, 16, 1.), None);
        assert!(owed(24, 0, 1.).unwrap().ends_with("another job."));
        // The reserve in most trouble gets the next trip.
        let air = &mut obs.base.subsystems.biofilter;
        air.buffer = 0.2 * air.buffer_max;
        assert!(
            filled(&obs)
                .unwrap()
                .ends_with("Filter is low. Press O then 6.")
        );
        obs.base.subsystems.thermal.buffer = 0.;
        assert!(
            filled(&obs)
                .unwrap()
                .ends_with("Heat is out. Press O then 4.")
        );
        obs.orders[0].description = "Supply power".into();
        assert_eq!(filled(&obs), None);
    }

    #[test]
    fn an_order_speaks_up_only_when_it_is_held_up() {
        let mut obs = crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::View(v) => Some(v.obs),
                _ => None,
            })
            .unwrap();
        let mut record = super::super::record::Record::default();
        let order = |phase: &str| thaw_protocol::SeatOrder {
            scientist: obs.agent.id,
            description: "Supply heat until stopped".into(),
            phase: phase.into(),
            started_tick: 0,
        };
        let (running, waiting) = (order("traveling"), order("waiting for an open route"));
        obs.orders = vec![running];
        assert_eq!(held_up(&obs, &record, None, None), None);
        obs.orders = vec![waiting];
        assert_eq!(
            held_up(&obs, &record, None, None).as_deref(),
            Some("Supply heat is waiting for an open route.")
        );
        // The countdown to the snow outranks a full reserve.
        let snow = || Some("Snow shuts the trail in 0:05. Is there enough power in?".into());
        obs.orders[0].phase = "waiting while the reserve is full".into();
        assert_eq!(held_up(&obs, &record, snow(), None), snow());
        // An order given partway along a trail says when it takes over.
        obs.orders[0].phase = super::super::orders::NEXT.into();
        assert_eq!(
            held_up(&obs, &record, None, Some("6 s".into())).as_deref(),
            Some("Supply heat starts in 6 s. No one can turn back on a trail.")
        );
        obs.orders.clear();
        record.stopped = Some((1, "No open route".into()));
        assert_eq!(
            held_up(&obs, &record, None, None).as_deref(),
            Some("Kepler's order stopped. No open route.")
        );
        record.stopped = Some((1, "conversion changed".into()));
        assert!(
            held_up(&obs, &record, None, None)
                .unwrap()
                .contains("furnace switched recipes")
        );
        // The ground, or the treatment for it, can end an order too.
        record.stopped = Some((1, "action overridden by biosphere".into()));
        obs.controlled_scientists = serde_json::from_value(serde_json::json!([{
            "scientist": 1, "position": {"x": 0, "y": 0}, "zone": 100, "energy": 260,
            "action": "Idle", "exposure": 1, "corruption_phase": "blending",
        }]))
        .unwrap();
        obs.quarantined_until = None;
        assert_eq!(
            held_up(&obs, &record, None, None).as_deref(),
            Some("Kepler's order went astray. Anyone else at Nansen can treat them.")
        );
        obs.controlled_scientists[0].corruption_phase = Some("assimilated".into());
        assert_eq!(
            held_up(&obs, &record, None, None).as_deref(),
            Some("Kepler has stopped following orders. Anyone else at Nansen can treat them.")
        );
        obs.controlled_scientists[0].corruption_phase = Some("clean".into());
        assert_eq!(
            held_up(&obs, &record, None, None).as_deref(),
            Some("Kepler is ready for a new order.")
        );
    }
}
