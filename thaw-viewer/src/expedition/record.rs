//! A local log of public goal transitions. Save replay reconstructs it from
//! the granted observations at each tick, including ticks skipped by fast play.
use super::campaign::{Best, Medal};
use crate::ui::{tokens, words};
use std::collections::{BTreeMap, BTreeSet};
use thaw_protocol::{
    FaunaKind, MessagePayload, Observation, SeatEpisode, SeatScenarioGoal as Goal, VisibleZone,
};
use thaw_sim::scoring::CorruptionEvent;

const LANES: [&str; 3] = ["thermal", "power", "biofilter"];
/// How long after a report the crew's own sight can still check it.
const CHECK_TICKS: u64 = 90;
/// Losing this share of a tank in one tick empties a full one within a few
/// hundred ticks. Only someone draining the station does that.
const DRAINED: f32 = 0.003;

/// Something a scientist did or said that the crew's own view did not bear
/// out. It names no culprit: anyone may be mistaken.
#[derive(Clone, Debug, PartialEq)]
pub(super) struct Doubt {
    pub about: u32,
    pub tick: u64,
    pub what: Doubted,
}

#[derive(Clone, Debug, PartialEq)]
pub(super) enum Doubted {
    /// A leviathan reported in a zone in plain sight, with none there.
    Report { zone: u32 },
    /// A public receipt whose delivery left the reserve no higher.
    Delivery { lane: String },
}

#[derive(Clone, Debug, Default, PartialEq)]
pub(super) struct Record {
    pub at: Vec<Option<u64>>,
    /// The branch of research a delivery paid for, where one closes another.
    pub funded: Option<String>,
    /// A trail that only opens by its control has been opened.
    pub opened: bool,
    /// The departure crew have their first assignments.
    pub dispatched: bool,
    /// Send the surplus to the depot above this reserve percentage.
    pub destination: Option<u32>,
    pub crossings: [bool; 2],
    pub responders: Vec<u32>,
    pub repelled: bool,
    pub signal_offer: Option<u32>,
    /// Approximate walk home for each scientist in sight on Three signals.
    pub walks: Vec<f64>,
    pub signal_cost: f64,
    /// Who received the call, according to the radio receipts.
    pub called: BTreeSet<u32>,
    /// Who gave the signal that drove a leviathan off.
    pub last_signal: Option<u32>,
    /// The last signals that came too far apart: when they stopped counting,
    /// and how many there were.
    pub missed: Option<(u64, u32)>,
    pub filings: Vec<(u32, u64)>,
    /// The player has asked the crew to hand over raw loads.
    pub hand_over: bool,
    /// First rise on each gauge, including deliveries short of a whole order.
    pub first_refill: [Option<u64>; 3],
    /// The lowest each gauge has read, as a share of its tank.
    pub lowest: [Option<f32>; 3],
    /// When each gauge reached zero, while it still stands there.
    pub empty: [Option<u64>; 3],
    /// The reserves have fallen far faster than the station uses them.
    pub drained: bool,
    /// The last order that stopped short, until that scientist gets another.
    pub stopped: Option<(u32, String)>,
    /// Deliveries by the player's scientists. A full pack is one trip.
    pub trips: u32,
    pub doubts: Vec<Doubt>,
    /// The player's scientists have seen a relay standing.
    pub relay: bool,
    /// The player's scientists have seen a field station standing.
    pub station: bool,
    /// The last strike by a stalker on the player's scientists.
    pub struck: Option<Strike>,
    /// Who the ground first turned, and when.
    pub turned: Option<(u32, u64)>,
    /// Exposure each load cost on the crew's last trip to active ground, for
    /// ground as active as it gets, and where that was.
    pub dose: Option<(u32, f32)>,
    /// When the crew first saw the blight. The recovery window starts here.
    pub blight: Option<u64>,
    /// The last rise in public delivery counts since the blight.
    pub post_blight_delivery: Option<u64>,
    /// The last tick on which something serious began.
    pub alarm: Option<u64>,
    pub alarm_reason: &'static str,
    /// Leviathans only pass over on this mission. The first is news, and the
    /// rest don't break into fast time.
    pub passing: bool,
    pub since: Since,
}

/// Someone a stalker hit, how long they had stood still by then, and the
/// energy it cost them.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(super) struct Strike {
    pub who: u32,
    pub tick: u64,
    pub still: u64,
    pub lost: f64,
}

/// Someone's time at one site: exposure and cargo on arrival and now, and how
/// active the ground has been.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Stay {
    zone: u32,
    level: [f32; 2],
    cargo: [usize; 2],
    ground: f32,
    ticks: f32,
}

impl Stay {
    /// Exposure for each load brought away, on ground as active as it gets.
    fn dose(&self) -> Option<(u32, f32)> {
        let gained = self.level[1] - self.level[0];
        let loads = self.cargo[1].saturating_sub(self.cargo[0]);
        (gained > 0. && loads > 0 && self.ground > 0.).then(|| {
            (
                self.zone,
                gained / loads as f32 / (self.ground / self.ticks),
            )
        })
    }
}

/// What the last view held, to tell a change from a standing state.
#[derive(Clone, Debug, Default, PartialEq)]
pub(super) struct Since {
    loaded: Vec<bool>,
    delivered: Option<u64>,
    /// Where each scientist was last seen to move to, and when.
    stood: Vec<((f32, f32), u64)>,
    levels: [Option<f32>; 3],
    /// Signals that count toward driving off the leviathan in sight.
    signals: u32,
    sighted: BTreeSet<u32>,
    /// Scientists the ground has turned, and the sites seen to surge.
    affected: BTreeSet<u32>,
    surging: BTreeSet<u32>,
    stays: BTreeMap<u32, Stay>,
    /// Routes seen, and whether each was flooded or shut.
    routes: BTreeMap<u32, bool>,
    /// The newest receipt already checked.
    receipts: u64,
    /// Reports the crew has not yet been in sight of.
    reports: Vec<Doubt>,
}

impl Record {
    pub(super) fn warn(&mut self, tick: u64, reason: &'static str) {
        self.alarm = Some(tick);
        self.alarm_reason = reason;
    }

    pub fn watch(
        &mut self,
        episode: &SeatEpisode,
        granted: &[Observation],
        landing: Option<super::campaign::Landing>,
    ) {
        let Some(obs) = granted.first() else {
            return;
        };
        let tick = obs.tick;
        // The previous gauge reading is still available before watch_station.
        self.watch_doubts(granted);
        self.watch_station(obs);
        self.watch_field(granted);
        if self.blight.is_some() {
            self.watch_recovery(tick, obs.scenario_item_progress.as_deref());
        }
        self.watch_signals(granted);
        self.watch_trips(granted);
        self.watch_still(granted);
        if episode.exposure.is_some() {
            self.watch_exposure(granted);
        }
        self.relay |= granted
            .iter()
            .flat_map(|o| &o.visible_structures)
            .any(|s| s.structure_type == "CommRelay");
        self.station |= granted
            .iter()
            .flat_map(|o| &o.visible_structures)
            .any(|s| s.structure_type == "FieldStation");
        let funded = self.funded.is_some();
        let opened = self.opened;
        for goal in episode.scenario_goal_groups.iter().flat_map(|g| &g.goals) {
            if let Goal::CompleteAnyResearch { node_ids } = goal {
                let done = obs.research_unlocked.as_deref().unwrap_or_default();
                self.funded = node_ids.iter().find(|id| done.contains(id)).cloned();
            }
        }
        self.opened |= (obs.available_actions.can_interact.iter())
            .any(|c| c.unavailable_reason.as_deref() == Some("already used"));
        // Funding and opening are separate decisions. Give the player a
        // chance to send the next order before fast time reaches the snow.
        if self.funded.is_some() && (!funded || (!opened && self.opened)) {
            self.warn(
                tick,
                if opened != self.opened {
                    "Trail opened."
                } else {
                    "Research funded."
                },
            );
        }
        self.at.resize(episode.scenario_goal_groups.len(), None);
        if let Some(signal) = granted
            .iter()
            .find_map(|o| o.available_actions.can_repel.as_ref())
        {
            let expired = self
                .responders
                .len()
                .saturating_sub(signal.current_repel_points as usize);
            self.responders.drain(..expired);
        }
        for q in obs
            .quarantined_until
            .iter()
            .flatten()
            .filter(|q| q.until_tick.is_some())
        {
            if !self.filings.iter().any(|(id, _)| *id == q.agent_id) {
                self.filings.push((q.agent_id, tick));
            }
        }
        for (id, v) in granted.iter().enumerate() {
            super::basin::remember(&mut self.crossings, v);
            let id = id as u32;
            if v.last_action_outcome.as_ref().is_some_and(|r| {
                r.outcome_tick == tick
                    && r.action_executed.action_type == "repel"
                    && r.result == "success"
            }) && !self.responders.contains(&id)
            {
                self.responders.push(id);
            }
        }
        // Only the player's own seat in Crew, all controllable seats in
        // Commander. Prefer someone who has yet to answer the call.
        self.signal_offer = granted
            .iter()
            .enumerate()
            .filter(|(_, o)| o.available_actions.can_repel.is_some())
            .map(|(id, _)| id as u32)
            .min_by_key(|id| self.responders.contains(id));
        for (index, group) in episode.scenario_goal_groups.iter().enumerate() {
            // The authored missions all have one requirement per group. Never
            // invent an exact completion time for an unsupported criterion.
            let [goal] = group.goals.as_slice() else {
                continue;
            };
            let met = match goal {
                Goal::DeliverItemQuantity { item } => obs
                    .scenario_item_progress
                    .iter()
                    .flatten()
                    .any(|g| g.item == *item && g.delivered >= g.required),
                Goal::BuildStructure { structure, zone_id } => obs
                    .scenario_structure_progress
                    .iter()
                    .flatten()
                    .any(|g| g.structure == *structure && g.zone_id == *zone_id && g.built),
                Goal::CompleteResearch { node_ids } => obs
                    .research_unlocked
                    .as_ref()
                    .is_some_and(|ids| node_ids.iter().all(|n| ids.contains(n))),
                Goal::CompleteAnyResearch { node_ids } => obs
                    .research_unlocked
                    .as_ref()
                    .is_some_and(|ids| node_ids.iter().any(|n| ids.contains(n))),
                Goal::MaintainStructureHealth {
                    structure, zone_id, ..
                } => obs
                    .scenario_structure_health_progress
                    .iter()
                    .flatten()
                    .any(|g| {
                        g.structure == *structure
                            && g.zone_id == *zone_id
                            && g.present
                            && g.health_fraction >= g.required_fraction
                    }),
                Goal::CleanZonePollution { zone_id, .. } => obs
                    .scenario_pollution_progress
                    .iter()
                    .flatten()
                    .any(|g| g.zone_id == *zone_id && g.current_level <= g.max_level),
                Goal::SurviveTicks { ticks } => tick >= *ticks,
                Goal::RepelLeviathan { .. } => {
                    // A late response still moves the animal, but the
                    // simulator scores only responses within the deadline.
                    self.repelled |= granted
                        .iter()
                        .flat_map(|o| &o.events)
                        .any(|e| e["event_type"] == "leviathan_repelled");
                    self.at[index].is_some()
                        || (self.repelled && landing.is_none_or(|l| tick <= l.by))
                }
                _ => continue,
            };
            if met {
                self.at[index].get_or_insert(tick);
            } else {
                self.at[index] = None;
            }
        }
    }
}

impl Record {
    /// Ticks from each scientist's place on the map to Nansen.
    pub(super) fn walks(&mut self, obs: &Observation, info: &thaw_protocol::EpisodeInfo) {
        let (home, speed) = (info.outpost.position, info.params.movement_speed as f64);
        self.signal_cost = super::ear::signal_cost(info).into();
        for receipt in &obs.message_receipts {
            if receipt.kind == "Rally" {
                self.called.extend(&receipt.delivered_to);
            }
        }
        self.walks.clear();
        self.walks.resize(info.agent_count as usize, f64::MAX);
        let own = (obs.self_state.iter()).map(|s| (0, s.position));
        let seen = obs.visible_agents.iter().map(|a| (a.agent_id, a.position));
        for (k, at) in own.chain(seen) {
            let far = f64::from((at.x - home.x).hypot(at.y - home.y));
            // Trails bend, and a scientist stands a little way off the center.
            self.walks[k as usize] = if far < 20. { 0. } else { far * 1.05 / speed };
        }
    }

    /// A teammate can be nearest to Nansen and still be on the trail.
    pub fn gathered(&self, obs: &thaw_protocol::SeatObservation) -> usize {
        let here = |id: u32| self.walks.get(id as usize) == Some(&0.);
        let able = |a: &&thaw_protocol::SeatTeamEntry| {
            a.in_view == Some(true)
                && a.agent_id
                    .is_some_and(|id| self.called.contains(&id) && here(id))
                && a.is_exhausted != Some(true)
        };
        usize::from(here(obs.agent.id) && obs.agent.energy >= self.signal_cost)
            + obs.team.iter().filter(able).count()
    }

    // The blight challenges report all three goods. The counts include
    // earlier deliveries, so take a baseline on the announcement tick.
    // Quantity cannot tell us how many separate deposits the crew made.
    fn watch_recovery(
        &mut self,
        tick: u64,
        progress: Option<&[thaw_protocol::wire::ScenarioItemProgress]>,
    ) {
        let total = progress
            .filter(|rows| !rows.is_empty())
            .map(|rows| rows.iter().map(|p| u64::from(p.delivered)).sum::<u64>());
        if let (Some(old), Some(new)) = (self.since.delivered, total)
            && new > old
        {
            self.post_blight_delivery = Some(tick);
        }
        self.since.delivered = total;
    }

    fn watch_station(&mut self, obs: &Observation) {
        let base = &obs.base_status;
        for (i, lane) in [&base.thermal, &base.power, &base.biofilter]
            .into_iter()
            .enumerate()
        {
            if lane.buffer_max <= 0. {
                continue;
            }
            let level = lane.buffer / lane.buffer_max;
            if self.since.levels[i].is_some_and(|old| level > old) {
                self.first_refill[i].get_or_insert(obs.tick);
            }
            let low = self.lowest[i].map_or(level, |l| l.min(level));
            self.lowest[i] = Some(low);
            if level > 0. {
                self.empty[i] = None;
            } else {
                self.empty[i].get_or_insert(obs.tick);
            }
            self.drained |= self.since.levels[i].is_some_and(|old| old - level > DRAINED);
            if self.since.levels[i].is_some_and(|old| {
                [tokens::LOW_FRACTION, 0.2, 0.]
                    .iter()
                    .any(|mark| old > *mark && level <= *mark)
            }) {
                self.warn(
                    obs.tick,
                    ["Heat warning.", "Power warning.", "Filter warning."][i],
                );
            }
            self.since.levels[i] = Some(level);
        }
    }

    /// Serious news from the field: a leviathan or a stalker comes into
    /// sight, a route seen open is seen flooded or shut, or blight is announced.
    fn watch_field(&mut self, granted: &[Observation]) {
        let tick = granted[0].tick;
        for o in granted {
            for f in &o.visible_fauna {
                let known = self.passing && !self.since.sighted.is_empty();
                if matches!(f.fauna_type.as_str(), "leviathan" | "stalker")
                    && self.since.sighted.insert(f.fauna_id)
                    && !known
                {
                    self.warn(
                        tick,
                        if f.fauna_type == "leviathan" {
                            "Leviathan sighted."
                        } else {
                            "Stalker sighted."
                        },
                    );
                }
            }
            for r in &o.visible_routes {
                let shut = r.terrain == "flooded" || !r.traversable;
                if self.since.routes.insert(r.route_id, shut) == Some(false) && shut {
                    self.warn(tick, "A trail just closed.");
                }
            }
            if o.events
                .iter()
                .any(|e| e["effect"].as_str().is_some_and(crate::replay::is_blight))
            {
                self.blight.get_or_insert(tick);
                self.warn(tick, "Blight reported.");
            }
        }
    }

    /// The crew's signals at a leviathan: the one that moved it, or the ones
    /// that ran out while it stayed.
    fn watch_signals(&mut self, granted: &[Observation]) {
        let mut events = granted.iter().flat_map(|o| &o.events);
        if let Some(e) = events.find(|e| e["event_type"] == "leviathan_repelled") {
            // The simulator lists them in the order they signaled.
            let last = e["data"]["contributors"].as_array().and_then(|c| c.last());
            self.last_signal = last.and_then(|k| k.as_u64()?.try_into().ok());
            self.since.signals = 0;
            return;
        }
        let mut seen = granted.iter().flat_map(|o| &o.visible_fauna);
        let animal = seen.find(|f| f.fauna_type == "leviathan");
        let now = animal.and_then(|f| f.repel_points);
        if let (Some(0), 1..) = (now, self.since.signals) {
            self.missed = Some((granted[0].tick, self.since.signals));
        }
        self.since.signals = now.unwrap_or_default();
    }

    /// Someone turns, or the ground in sight begins to surge.
    fn watch_exposure(&mut self, granted: &[Observation]) {
        let tick = granted[0].tick;
        self.watch_stays(granted);
        let mut affected = BTreeSet::new();
        let mut surging = BTreeSet::new();
        for (id, o) in granted.iter().enumerate() {
            if (o.self_state.as_ref()).is_some_and(|s| s.corruption_phase != "clean") {
                affected.insert(id as u32);
            }
            let active = |z: &&VisibleZone| {
                crate::worldstate::surging(z.biosphere_activity, z.thaw_level) > 0.
            };
            surging.extend(o.visible_zones.iter().filter(active).map(|z| z.zone_id));
        }
        if let Some(who) = affected.iter().find(|id| !self.since.affected.contains(id)) {
            self.turned.get_or_insert((*who, tick));
            self.warn(tick, "Someone needs treatment.");
        }
        if !surging.is_empty() && self.since.surging.is_empty() {
            self.warn(tick, "The ground is surging.");
        }
        (self.since.affected, self.since.surging) = (affected, surging);
    }

    fn watch_stays(&mut self, granted: &[Observation]) {
        for (id, own) in (0..).zip(granted.iter().map(|o| o.self_state.as_ref())) {
            let Some(own) = own else { continue };
            let level = own.biosphere_exposure;
            let cargo = own.inventory.iter().filter(|s| s.item_type.is_some());
            let cargo = cargo.count();
            let here = own.location.zone_id;
            let old = self.since.stays.remove(&id);
            if let Some(old) = old.filter(|s| Some(s.zone) != here) {
                self.dose = old.dose().or(self.dose);
            }
            let Some(zone) = here else { continue };
            // Treatment starts the count again.
            let mut stay = old
                .filter(|s| s.zone == zone && level >= s.level[1])
                .unwrap_or(Stay {
                    zone,
                    level: [level; 2],
                    cargo: [cargo; 2],
                    ground: 0.,
                    ticks: 0.,
                });
            stay.level[1] = level;
            stay.cargo[1] = cargo;
            stay.ground += own.zone_biosphere_activity;
            stay.ticks += 1.;
            self.since.stays.insert(id, stay);
        }
    }

    /// What one more load would add to someone's gauge, and the supply lane it
    /// is for. The briefing's figure, `told`, serves until the crew has made a
    /// trip. The ground is as the map shows it now, or twice as active if a
    /// surge the briefing gave a time for starts within `ahead` ticks.
    pub fn exposure_per_load(
        &self,
        episode: &SeatEpisode,
        granted: &[Observation],
        told: Option<(u32, f32)>,
        surges: &[(u64, Vec<u32>)],
        ahead: u64,
    ) -> Option<(&'static str, f32)> {
        let onset = episode.exposure.as_ref()?.onset as f32;
        let (zone, dose) = self.dose.or(told)?;
        let mut ground = (granted.iter().flat_map(|o| &o.visible_zones))
            .find(|z| z.zone_id == zone)?
            .biosphere_activity;
        let now = granted[0].tick;
        if (surges.iter())
            .any(|(at, zones)| (now + 1..=now + ahead).contains(at) && zones.contains(&zone))
        {
            ground = (2. * ground).min(1.);
        }
        let raw = (granted.iter().flat_map(|o| &o.visible_resources))
            .find(|n| n.zone_id == Some(zone))?;
        let lane = match raw.resource_type.as_str() {
            "GeothermalOre" => LANES[0],
            "CryoCrystal" => LANES[1],
            "XenofloraSample" => LANES[2],
            "moon_ice" => "ice",
            _ => return None,
        };
        Some((lane, dose * ground / onset))
    }

    /// How long this scientist has stood in one place.
    pub fn still(&self, id: u32, tick: u64) -> u64 {
        self.since
            .stood
            .get(id as usize)
            .map_or(0, |(_, since)| tick.saturating_sub(*since))
    }

    fn watch_still(&mut self, granted: &[Observation]) {
        for (id, o) in granted.iter().enumerate() {
            let Some(own) = &o.self_state else { continue };
            let here = (own.position.x, own.position.y);
            if self.since.stood.len() <= id {
                self.since.stood.resize(id + 1, (here, o.tick));
            }
            let id = id as u32;
            let hit = o.events.iter().find(|e| {
                e["event_type"] == "fauna_struck"
                    && e["data"]["fauna_type"] == "stalker"
                    && e["data"]["agent"] == id
            });
            if let Some(hit) = hit {
                self.struck = Some(Strike {
                    who: id,
                    tick: o.tick,
                    still: self.still(id, o.tick),
                    lost: hit["data"]["energy_lost"].as_f64().unwrap_or_default(),
                });
                self.warn(o.tick, "Stalker strike.");
            }
            // The stalker may have been visible across the map for a long
            // time. Slow down again once it is stalking a stationary worker.
            if self.still(id, o.tick) == 30
                && o.visible_fauna.iter().any(|f| {
                    f.fauna_type == "stalker" && Some(f.current_zone) == own.location.zone_id
                })
            {
                self.warn(o.tick, "Stalker nearby. Move now.");
            }
            let last = &mut self.since.stood[id as usize];
            // The simulator's own measure of standing still.
            if (here.0 - last.0.0).hypot(here.1 - last.0.1) >= 0.1 {
                *last = (here, o.tick);
            }
        }
    }

    fn watch_trips(&mut self, granted: &[Observation]) {
        self.since.loaded.resize(granted.len(), true);
        for (o, loaded) in granted.iter().zip(&mut self.since.loaded) {
            let Some(done) = o
                .last_action_outcome
                .as_ref()
                .filter(|r| r.outcome_tick == o.tick && r.result == "success")
            else {
                continue;
            };
            match done.action_executed.action_type.as_str() {
                "gather" => *loaded = true,
                // Handing the load to the bench ends a trip as well.
                "deposit" | "give_raw" if std::mem::take(loaded) => self.trips += 1,
                _ => {}
            }
        }
    }

    /// Check reports and receipts against what the crew could see for
    /// itself. A place out of sight proves nothing.
    fn watch_doubts(&mut self, granted: &[Observation]) {
        let tick = granted[0].tick;
        for m in granted.iter().flat_map(|o| &o.messages) {
            let Ok(MessagePayload::FaunaAlert {
                zone_id: zone,
                fauna_type: FaunaKind::Leviathan,
            }) = serde_json::from_value(m.payload.clone())
            else {
                continue;
            };
            let report = Doubt {
                about: m.sender,
                tick: m.tick,
                what: Doubted::Report { zone },
            };
            // A broadcast reaches several of the player's scientists.
            if !self.since.reports.contains(&report) && !self.doubts.contains(&report) {
                self.since.reports.push(report);
            }
        }
        for report in std::mem::take(&mut self.since.reports) {
            let Doubted::Report { zone } = report.what else {
                continue;
            };
            let sight = granted
                .iter()
                .flat_map(|o| &o.visible_zones)
                .filter(|z| z.zone_id == zone)
                .map(|z| z.has_leviathan)
                .reduce(|a, b| a || b);
            match sight {
                _ if tick > report.tick + CHECK_TICKS => {}
                Some(true) => {}
                Some(false) => self.doubts.push(report),
                None => self.since.reports.push(report),
            }
        }
        for r in granted[0].station_log.iter().flatten() {
            if r.tick <= self.since.receipts {
                continue;
            }
            // A delivery-only receipt can be paired with the public gauge
            // only if nobody else delivered to that reserve on this tick.
            let base = &granted[0].base_status;
            let fell = match (r.buffer_before, r.buffer_after, r.buffer_max) {
                (Some(before), Some(after), Some(max)) => after <= before && before < max,
                (None, None, _) if r.tick == tick => {
                    let alone = granted[0]
                        .station_log
                        .iter()
                        .flatten()
                        .filter(|e| e.tick == tick && e.subsystem == r.subsystem)
                        .count()
                        == 1;
                    alone
                        && LANES
                            .iter()
                            .position(|&name| name == r.subsystem)
                            .is_some_and(|i| {
                                let lane = [&base.thermal, &base.power, &base.biofilter][i];
                                self.since.levels[i].is_some_and(|before| {
                                    before * lane.buffer_max - lane.buffer > 1.
                                })
                            })
                }
                _ => false,
            };
            if fell {
                self.doubts.push(Doubt {
                    about: r.agent_id,
                    tick: r.tick,
                    what: Doubted::Delivery {
                        lane: r.subsystem.clone(),
                    },
                });
            }
        }
        if let Some(last) = granted[0]
            .station_log
            .iter()
            .flatten()
            .map(|r| r.tick)
            .max()
        {
            self.since.receipts = self.since.receipts.max(last);
        }
    }

    /// The tick the last goal was met, leaving out holding the station to
    /// the end. None while one is open, or when holding is the only goal.
    pub fn done(&self, episode: &SeatEpisode) -> Option<u64> {
        let mut last = None;
        for (index, group) in episode.scenario_goal_groups.iter().enumerate() {
            if matches!(group.goals.as_slice(), [Goal::SurviveTicks { .. }]) {
                continue;
            }
            last = last.max(Some((*self.at.get(index)?)?));
        }
        last
    }

    /// The goals are met and, while the shift still runs, only the clock is
    /// left. A structure that must stay sound can still be damaged, and
    /// exposure can still stop the supply lines, so those missions are not
    /// over until their clock is.
    pub fn only_time_left(&self, episode: &SeatEpisode) -> bool {
        self.done(episode).is_some()
            && episode.exposure.is_none()
            && !episode
                .scenario_goal_groups
                .iter()
                .flat_map(|g| &g.goals)
                .any(|g| matches!(g, Goal::MaintainStructureHealth { .. }))
    }

    fn lowest(&self) -> Option<(&'static str, f32)> {
        LANES
            .iter()
            .zip(self.lowest)
            .zip(self.empty)
            .filter_map(|((lane, level), empty)| Some((*lane, level?, empty.unwrap_or(u64::MAX))))
            // Of several empty tanks, name the one that failed first.
            .min_by(|a, b| a.1.total_cmp(&b.1).then(a.2.cmp(&b.2)))
            .map(|(lane, level, _)| (lane, level))
    }
}

/// A lane as the station's gauges name it.
fn gauge(lane: &str) -> &'static str {
    match lane {
        "thermal" => "Heat",
        "power" => "Power",
        _ => "Filter",
    }
}

/// How the shift went, in the player's own terms. A tab parts each name from
/// its value.
pub(super) fn result(
    record: &Record,
    done: Option<u64>,
    par: Option<u64>,
    best: Option<&Best>,
    pace: f32,
) -> String {
    let clock = |tick: u64| words::mission_clock(tick as f64, pace);
    let mut lines = Vec::new();
    if let Some(done) = done {
        lines.push(format!("Time to goals\t{}", clock(done)));
        if let Some(par) = par {
            lines.push(format!("Par\t{}", clock(par)));
        }
        match best {
            Some(b) if b.ticks < done => {
                lines.push(format!("Your best\t{}", clock(b.ticks)));
            }
            Some(_) => lines.push("Your best\tThis shift".into()),
            None => {}
        }
        if let Some(medal) = Medal::earned(done, par) {
            lines.push(format!("Medal\t{}", medal.name()));
        }
    }
    if let Some((lane, level)) = record.lowest() {
        lines.push(format!(
            "Lowest reserve\t{} {}",
            gauge(lane),
            words::percent(level)
        ));
    }
    lines.push(format!("Your supply trips\t{}", record.trips));
    lines.join("\n")
}

/// The line under a win whose only goal was to last. Every such win takes the
/// same time, so how close it came is what tells them apart.
pub(super) fn held(record: &Record, integrity: f32) -> Option<String> {
    let (lane, level) = record.lowest()?;
    Some(format!(
        "Lowest reserve was {} at {}. Integrity {integrity:.0}.",
        gauge(lane).to_lowercase(),
        words::percent(level)
    ))
}

/// The line under a win: when the goals were met, and how that compares.
pub(super) fn headline(
    done: u64,
    par: Option<u64>,
    best: Option<&Best>,
    pace: f32,
    integrity: f32,
) -> String {
    let mut line = format!("Goals met in {}.", words::mission_clock(done as f64, pace));
    if best.is_some_and(|b| b.ticks == done) {
        line += " Your best time.";
    }
    if let Some(medal) = Medal::earned(done, par) {
        line += &format!(" {} medal.", medal.name());
    }
    if integrity < 99.5 {
        line += &format!(" Integrity {integrity:.0}.");
    }
    line
}

/// Who was corrupted and what the player had to go on. Only the finished
/// shift's score holds this, so it can only be written after the end.
/// `false_calls` says whether this mission has false reports. Without them, a
/// sighting that was over when the call arrived is no evidence.
pub(super) fn reveal(
    episode: &SeatEpisode,
    record: &Record,
    truth: &[CorruptionEvent],
    false_calls: bool,
    pace: f32,
) -> String {
    let clock = |tick: u64| words::mission_clock(tick as f64, pace);
    let mut lines = Vec::new();
    for event in truth {
        let name = words::scientist_name(event.agent_id as usize);
        lines.push(format!(
            "{name} was corrupted from {}.",
            clock(event.onset_tick)
        ));
        let seen: Vec<_> = record
            .doubts
            .iter()
            .filter(|d| d.about == event.agent_id && d.tick >= event.onset_tick)
            .filter(|d| false_calls || matches!(d.what, Doubted::Delivery { .. }))
            .collect();
        for doubt in seen.iter().take(3) {
            let at = clock(doubt.tick);
            lines.push(match &doubt.what {
                Doubted::Report { zone } => {
                    let place = episode
                        .zones
                        .iter()
                        .find(|z| z.zone_id == *zone)
                        .and_then(|z| z.name.as_deref())
                        .unwrap_or("the field");
                    format!(
                        "At {at}, {name} reported a leviathan at {place}. Your crew could see none there."
                    )
                }
                Doubted::Delivery { lane } => format!(
                    "At {at}, {name} made a delivery and the {} reserve did not rise.",
                    gauge(lane).to_lowercase()
                ),
            });
        }
        if seen.is_empty() {
            lines.push(format!("Nothing your crew saw contradicted {name}."));
        }
    }
    if truth.is_empty() {
        lines.push("No one was corrupted.".into());
    }
    lines.join("\n")
}

fn label(goal: &Goal) -> String {
    match goal {
        Goal::DeliverItemQuantity { item } => format!(
            "{} shipment",
            crate::seat::state::resource_words(&item.observation_id())
        ),
        Goal::BuildStructure { .. } => "Relay construction".into(),
        Goal::CompleteResearch { .. } => "Thermal research".into(),
        Goal::CompleteAnyResearch { .. } => "Research".into(),
        Goal::MaintainStructureHealth { .. } => "Relay health".into(),
        Goal::CleanZonePollution { .. } => "Clear air at the work site".into(),
        Goal::RecoverFromPlague { .. } => "Delivery rate after blight".into(),
        Goal::SurviveTicks { .. } => "Station survival".into(),
        Goal::RepelLeviathan { .. } => "Leviathan response".into(),
        _ => "Field objective".into(),
    }
}

const MELT: &str =
    "Help Kepler before the good crystal melts. Press O then 2 for a power run to Glass Basin.";
const BENCH: &str = "Before the flood, press O then 7 to keep bringing raw samples to Margulis and Wegener at the bench. Press I to stop for a heat run.";
const COLD_CHAIN: &str = "Use M and G with Fourier or Margulis. At Nansen give the load to Kepler or Wegener with U. Switch with Tab, then P to process and D to deliver.";
const HIGH_ROAD: &str = "Start for Split vent early. When the causeway floods, use Ice bridge and the spur. Only one load can be processed at a time.";

/// What brought the station down, and the one thing to try next time. Losing
/// the station settles the shift, whatever was still on the list.
fn fall(record: &Record, kind: &str, corrupted: bool, pace: f32) -> Option<(String, &'static str)> {
    let mut empty: Vec<_> = (0..3).filter_map(|i| Some((record.empty[i]?, i))).collect();
    empty.sort();
    let (tick, first) = *empty.first()?;
    let name = gauge(LANES[first]);
    // Every time in the report counts up from the start of the shift.
    let clock = |tick: u64| words::mission_clock(tick as f64, pace);
    let at = clock(tick);
    if kind == "conflicting_reports" {
        return Some((
            format!("{name} ran out at {at}."),
            "Compare deliveries with the gauges. Isolate only after a reserve falls, or ask for raw loads and work the bench yourself.",
        ));
    }
    if record.drained && corrupted {
        return Some((
            format!("A corrupted scientist drained Nansen. {name} ran out first, at {at}."),
            "Check each delivery against the gauges. If a load lowers a reserve, press B at Nansen and quarantine whoever brought it.",
        ));
    }
    let cause = match empty.get(1) {
        Some((then, second)) => format!(
            "{name} ran out at {at} and {} at {}. Nansen could not run without them.",
            gauge(LANES[*second]).to_lowercase(),
            clock(*then)
        ),
        None => format!("{name} ran out at {at}. Nansen could not run without it."),
    };
    if let (1, "one_more_reading", Some(hit)) = (first, kind, record.struck) {
        return Some((
            format!(
                "{cause} The stalker struck {} after {} standing still.",
                words::scientist_name(hit.who as usize),
                words::span(hit.still, pace)
            ),
            "Dig less and leave sooner. Press O, set how many loads to bring, then pick an order that repeats.",
        ));
    }
    if let ("basin_breathes", Some((who, when))) = (kind, record.turned) {
        return Some((
            format!(
                "{cause} {} was affected at {}.",
                words::scientist_name(who as usize),
                clock(when)
            ),
            "Bring people home before the gauge under their name fills. At Nansen, press O and choose Treat.",
        ));
    }
    let tip = match (first, kind) {
        (_, "cold_chain") => COLD_CHAIN,
        (2, "cut_road") => BENCH,
        (_, "research_fieldwork") => branch(record, first),
        (_, "basin_breathes") => {
            "Send two people at a time, and have someone treated while the others are out. A trip should end before a surge starts."
        }
        (_, "field_emergency") => {
            "Deliveries slow while a leviathan is over Nansen. If a reserve won't last until it leaves, call the crew home with C and signal together."
        }
        (1, "far_shore") => {
            "Use the pump at Vent Ridge to open Glass Basin early. Then O and 2 brings power."
        }
        (2, "far_shore") => {
            "Use the radio on Outer Ridge to open Moss Hollow early. Then O and 3 brings filters."
        }
        (0, "reconnect_expedition") => {
            "Heat is a long walk. Press O then 4 for a full pack from Outer Ridge every time."
        }
        (1, "reconnect_expedition") => {
            "The power line stops while a leviathan sits at Glass Basin. Call where all three can hear you: Nansen, or a relay at Outer Ridge."
        }
        (1, "night_shift") => {
            "Snow shuts the power trail. Press O then 5 for full packs of power before it does."
        }
        (0 | 1, "changing_habitat") => MELT,
        (2, "changing_habitat") => {
            "Digging ore dirties the air, and dirty air drains the filters. Bring a filter load home between heat runs."
        }
        (0, _) => "Press O then 1 for a heat run before the gauge turns amber.",
        (1, _) => "Press O then 2 for a power run before the gauge turns amber.",
        _ => "Press O then 3 for a filter run before the gauge turns amber.",
    };
    Some((cause, tip))
}

/// What to try after losing the station with one branch of research funded.
fn branch(record: &Record, first: usize) -> &'static str {
    match (record.funded.as_deref(), record.opened, first) {
        (None, ..) => {
            "Press L early and choose. Nansen can't take the delivery that pays for either one until you do."
        }
        (Some(_), false, _) => {
            "The research was paid for, and nobody opened the trail. Press O and send someone to open it."
        }
        (Some("culture_bench"), _, 0) => {
            "The bench does nothing for heat. Press O then 1 for a heat run before the gauge turns amber."
        }
        (Some("pump"), _, 2) => {
            "The pump does nothing for filters. Press O then 3 and help Margulis with them."
        }
        (_, _, 1) => "Haul power beside Kepler. Press O then 2 as soon as the trail is open.",
        (_, _, 0) => "Press O then 1 for a heat run before the gauge turns amber.",
        _ => "Press O then 3 for a filter run before the gauge turns amber.",
    }
}

/// Why a shift that ran its full time still fell short.
fn short(goal: &Goal) -> String {
    match goal {
        Goal::DeliverItemQuantity { item } => format!(
            "Time ran out before the {} shipment was complete.",
            crate::seat::state::resource_words(&item.observation_id()).to_lowercase()
        ),
        Goal::BuildStructure { .. } => "Time ran out before the relay was built.".into(),
        Goal::CompleteResearch { .. } | Goal::CompleteAnyResearch { .. } => {
            "Time ran out before any research was funded.".into()
        }
        Goal::MaintainStructureHealth { .. } => {
            "The relay was damaged when the shift ended.".into()
        }
        Goal::CleanZonePollution { .. } => {
            "The site was still polluted when the shift ended.".into()
        }
        Goal::RepelLeviathan { .. } => "The leviathan was not driven off in time.".into(),
        Goal::RecoverFromPlague { .. } => {
            "Deliveries failed to recover in time after the blight.".into()
        }
        _ => "Time ran out before the last goal was met.".into(),
    }
}

fn retry(goal: &Goal, kind: &str) -> &'static str {
    match goal {
        Goal::DeliverItemQuantity { .. } if kind == "cold_chain" => COLD_CHAIN,
        Goal::DeliverItemQuantity {
            item: thaw_protocol::ItemType::FilterCompound,
        } if kind == "cut_road" => BENCH,
        Goal::DeliverItemQuantity { item } if kind == "first_supply" => {
            match item.observation_id().as_str() {
                "HeatCell" => {
                    "Press O then 1 to bring four heat cells from Rime Shelf. Check the delivery count and repeat for eight."
                }
                "FuelRod" => {
                    "Press O then 2 for a power run to Glass Basin. Each load brings three fuel rods. Nansen needs six."
                }
                _ => {
                    "Press O then 3 to bring four filters from Moss Hollow. Check the delivery count and repeat for eight."
                }
            }
        }
        Goal::DeliverItemQuantity { item }
            if kind == "conflicting_reports" && item.observation_id() == "FuelRod" =>
        {
            "Kepler needs help with power. Press O then 2 to bring crystal from Glass Basin."
        }
        Goal::DeliverItemQuantity { .. } | Goal::CleanZonePollution { .. }
            if kind == "seed_reserve" =>
        {
            "Press O then 1 twice, waiting for each delivery. Then use O then 3 twice before the grazers eat the samples. Mining last leaves the air dirty."
        }
        Goal::DeliverItemQuantity { .. } if kind == "conflicting_reports" => {
            "Keep Margulis on filters unless her deliveries lower the gauge. If you file, take over that person's job."
        }
        Goal::RecoverFromPlague { .. } => {
            "Let Kepler bring the first crystal. Keep bringing heat and filters after the blight while he switches to Outer Ridge."
        }
        Goal::RepelLeviathan { .. } if kind == "far_shore" => {
            "Meet at Moss Hollow. Cross to Meltwater Basin together. Use R with each scientist. In Crew, Margulis answers automatically."
        }
        Goal::RepelLeviathan { .. } if kind == "three_signals" => {
            "Start with whoever has the longest walk home. Bring the others in to arrive with them, and signal together. Nobody has the energy to signal twice."
        }
        Goal::RepelLeviathan { .. } => {
            "Wait at Nansen after the heat run. Press R while the leviathan is overhead."
        }
        Goal::CleanZonePollution { .. } => {
            "Each harvest raises pollution. Leave Valley Site 1 alone after the shipment and give the weather time to clear the air."
        }
        Goal::MaintainStructureHealth { .. } => {
            "Gather silica at Moss Hollow. Process it into glass at Nansen, then take it to Rime Shelf and use B to repair the relay."
        }
        Goal::BuildStructure { .. } => {
            "Process obsidian into ceramic at Nansen. Use Build relay in Orders to install it on Rime Shelf."
        }
        Goal::CompleteResearch { .. } => {
            "Deliver heat from Gate camp first. That funds the crossing."
        }
        Goal::DeliverItemQuantity { item }
            if kind == "far_shore" && item.observation_id() == "FilterCompound" =>
        {
            "After the two signals, press O then 6 to bring full packs of filters back from the shore."
        }
        Goal::DeliverItemQuantity { item } if item.observation_id() == "HeatCell" => match kind {
            "night_shift" => {
                "Help Kepler early, then press O and 4 for a full pack of heat. Four loads make 16 cells."
            }
            "far_shore" => "Heat comes first here. Press O then 1 for a trip to Rime Shelf.",
            "flood_recovery" => HIGH_ROAD,
            "living_colony" => {
                "Heat is yours here. Press O then 4 for a full pack while the patches grow back."
            }
            _ => "Press O then 1 for one heat run. Only finished loads delivered at Nansen count.",
        },
        _ if kind == "far_shore" => {
            "Heat powers Vent Ridge. Fuel powers Outer Ridge. Use B at each control and take living samples from Meltwater Basin."
        }
        _ if kind == "flood_recovery" => HIGH_ROAD,
        Goal::DeliverItemQuantity { item }
            if kind == "changing_habitat" && item.observation_id() == "FuelRod" =>
        {
            MELT
        }
        Goal::DeliverItemQuantity { .. } if kind == "research_fieldwork" => {
            "Choose sooner, and open the trail as soon as it's paid for. Then haul power beside Kepler. One hauler can't bring it all."
        }
        _ if kind == "living_colony" => {
            "Leave half of Moss Hollow every time. Meltwater Basin then fills up and seeds it back. Press O and set loads with 7. Press 3 for one filter trip or 6 to repeat."
        }
        Goal::DeliverItemQuantity { item } => match item.observation_id().as_str() {
            "FuelRod" => {
                "Use O then 2 for power. Crystal must be processed and the fuel rod delivered at Nansen."
            }
            _ => "Use O then 3 for filters. Leave a free cargo slot for the sample.",
        },
        _ => "Try Calm for more time at the controls.",
    }
}

/// The goals in order, then what went wrong and what to try, if anything did.
pub(super) fn summary(
    episode: &SeatEpisode,
    record: &Record,
    results: &[bool],
    (kind, lost, corrupted): (&str, bool, bool),
    pace: f32,
) -> (String, Option<(String, &'static str)>) {
    let mut lines = Vec::new();
    let mut missed = None;
    for (index, group) in episode.scenario_goal_groups.iter().enumerate() {
        let [goal] = group.goals.as_slice() else {
            continue;
        };
        let met = results
            .get(index)
            .copied()
            .unwrap_or_else(|| record.at[index].is_some());
        let status = if met {
            record.at[index]
                .map(|t| words::mission_clock(t as f64, pace))
                .unwrap_or_else(|| "Done".into())
        } else {
            missed.get_or_insert_with(|| (short(goal), retry(goal, kind)));
            "Missed".into()
        };
        let title = label(goal);
        let mut name = title;
        if let Some(first) = name.get_mut(..1) {
            first.make_ascii_uppercase();
        }
        let time = if met {
            record.at[index].unwrap_or(u64::MAX - 1)
        } else {
            u64::MAX
        };
        lines.push((time, format!("{name}\t{status}")));
    }
    for &(id, tick) in &record.filings {
        let name = words::scientist_name(id as usize);
        let at = words::mission_clock(tick as f64, pace);
        let what = if episode.exposure.is_some() {
            "treated"
        } else {
            "isolated"
        };
        lines.push((tick, format!("{name} {what}\t{at}")));
    }
    lines.sort_by_key(|(time, _)| *time);
    (
        lines
            .into_iter()
            .map(|(_, row)| row)
            .collect::<Vec<_>>()
            .join("\n"),
        lost.then(|| fall(record, kind, corrupted, pace))
            .flatten()
            .or(missed),
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_recovery_receipt_needs_an_observed_increase_after_the_blight() {
        let mut log = Record::default();
        let mut items = [thaw_protocol::wire::ScenarioItemProgress {
            item: thaw_protocol::types::ItemType::FuelRod,
            delivered: 4,
            required: 12,
        }];
        log.watch_recovery(305, Some(&items));
        log.watch_recovery(306, Some(&items));
        assert_eq!(log.post_blight_delivery, None);
        items[0].delivered = 8;
        log.watch_recovery(400, Some(&items));
        log.watch_recovery(401, Some(&items));
        assert_eq!(log.post_blight_delivery, Some(400));
        log.watch_recovery(402, None);
        items[0].delivered = 12;
        log.watch_recovery(403, Some(&items));
        assert_eq!(log.post_blight_delivery, Some(400));
    }

    #[test]
    fn a_result_shows_par_and_medal_only_when_a_par_is_recorded() {
        let record = Record {
            lowest: [Some(0.5), Some(0.31), None],
            trips: 4,
            ..Default::default()
        };
        let best = Best {
            ticks: 600,
            medal: None,
            fingerprint: String::new(),
            pace: None,
        };
        let plain = result(&record, Some(900), None, Some(&best), 10.);
        assert_eq!(
            plain,
            "Time to goals\t1:30\nYour best\t1:00\nLowest reserve\tPower 31%\nYour supply trips\t4"
        );
        let par = result(&record, Some(600), Some(500), Some(&best), 10.);
        assert!(par.contains("Par\t0:50\nYour best\tThis shift\nMedal\tSilver"));
        // A shift that was not won has no time to compare.
        assert!(!result(&record, None, Some(500), None, 10.).contains("Par"));
    }

    #[test]
    fn a_lost_station_names_the_reserve_that_failed_before_any_goal() {
        let mut record = Record {
            empty: [Some(600), None, Some(900)],
            ..Default::default()
        };
        let (cause, tip) = fall(&record, "station_receipts", false, 10.).unwrap();
        assert_eq!(
            cause,
            "Heat ran out at 1:00 and filter at 1:30. Nansen could not run without them."
        );
        assert!(tip.contains("O then 1"));
        // A fast drain is told as one only when someone was corrupted.
        record.drained = true;
        let told = |corrupted| fall(&record, "station_receipts", corrupted, 10.).unwrap();
        assert!(!told(false).0.contains("corrupted"));
        assert!(told(true).0.contains("Heat ran out first, at 1:00."));
        let tip = told(true).1;
        assert!(tip.contains("delivery") && tip.contains("quarantine whoever brought it"));
        // With every reserve up, the goals explain the result.
        assert_eq!(fall(&Record::default(), "first_supply", false, 10.), None);
    }

    #[test]
    fn both_filter_failures_on_the_cut_road_point_to_the_bench_order() {
        let goal = Goal::DeliverItemQuantity {
            item: thaw_protocol::ItemType::FilterCompound,
        };
        let tip = retry(&goal, "cut_road");
        assert!(tip.contains("O then 7") && tip.contains("bench"));
        assert_ne!(tip, retry(&goal, "first_supply"));
        let record = Record {
            empty: [None, None, Some(1500)],
            ..Default::default()
        };
        assert_eq!(fall(&record, "cut_road", false, 30.).unwrap().1, tip);
    }

    #[test]
    fn a_loss_to_exposure_names_who_turned_first() {
        let mut record = Record {
            empty: [None, None, Some(2100)],
            ..Default::default()
        };
        let told = |r: &Record| fall(r, "basin_breathes", false, 30.).unwrap();
        assert!(told(&record).1.contains("before a surge starts"));
        record.turned = Some((2, 1500));
        let (cause, tip) = told(&record);
        assert_eq!(
            cause,
            "Filter ran out at 1:10. Nansen could not run without it. Margulis was affected at 0:50."
        );
        assert!(tip.contains("choose Treat"));
    }

    #[test]
    fn a_win_by_lasting_says_how_close_it_came() {
        let record = Record {
            lowest: [Some(0.5), Some(0.31), None],
            ..Default::default()
        };
        assert_eq!(
            held(&record, 84.4).unwrap(),
            "Lowest reserve was power at 31%. Integrity 84."
        );
        assert_eq!(held(&Record::default(), 84.4), None);
    }

    #[test]
    fn medals_follow_the_par() {
        for (ticks, medal) in [
            (500, Medal::Gold),
            (501, Medal::Silver),
            (750, Medal::Silver),
            (751, Medal::Bronze),
        ] {
            assert_eq!(Medal::earned(ticks, Some(500)), Some(medal));
        }
        assert_eq!(Medal::earned(1, None), None);
    }

    #[test]
    fn the_reveal_leaves_out_doubts_about_anyone_else() {
        let doubt = |about, tick| Doubt {
            about,
            tick,
            what: Doubted::Delivery {
                lane: "power".into(),
            },
        };
        let episode = blank();
        let mut record = Record {
            doubts: vec![doubt(1, 50), doubt(2, 400)],
            ..Default::default()
        };
        let truth = [CorruptionEvent {
            agent_id: 1,
            onset_tick: 300,
            detection_tick: None,
        }];
        let words = reveal(&episode, &record, &truth, true, 10.);
        assert_eq!(
            words,
            "Kepler was corrupted from 0:30.\nNothing your crew saw contradicted Kepler."
        );
        record.doubts.push(doubt(1, 450));
        assert!(
            reveal(&episode, &record, &truth, true, 10.)
                .ends_with("At 0:45, Kepler made a delivery and the power reserve did not rise.")
        );
        assert_eq!(
            reveal(&episode, &record, &[], true, 10.),
            "No one was corrupted."
        );
        // An honest call about an animal that has since left is no evidence.
        record.doubts = vec![Doubt {
            about: 1,
            tick: 500,
            what: Doubted::Report { zone: 135 },
        }];
        assert!(reveal(&episode, &record, &truth, true, 10.).contains("reported a leviathan"));
        assert!(
            reveal(&episode, &record, &truth, false, 10.)
                .ends_with("Nothing your crew saw contradicted Kepler.")
        );
    }

    fn blank() -> SeatEpisode {
        crate::seat::fixtures::session()
            .into_iter()
            .find_map(|m| match m {
                thaw_protocol::SeatServerMessage::Hello(h) => Some(h.episode),
                _ => None,
            })
            .unwrap()
    }
}
