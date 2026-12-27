//! Offline desktop game. The headless simulation owns a separate ECS world.
//! Only the selected controller's seat goes to the renderer.
mod basin;
mod campaign;
mod cinema;
mod cold_chain;
mod commands;
mod crew;
mod ear;
mod guide;
pub(crate) mod lessons;
mod menu;
mod orders;
#[cfg(test)]
mod other_channel;
pub(crate) mod playtest;
#[cfg(test)]
mod proofs;
mod radio;
mod record;
mod reports;
mod save;
pub mod sound;
mod story;
mod view;

use crate::playback::LocalTickFraction;
use crate::seat::link::{LinkEvent, LinkQueue, SeatLink};
use crate::seat::research::{self, Tree};
use crate::ui::screens::Screen;
use bevy::prelude::*;
use campaign::Campaign;
use cinema::Cinema;
pub use menu::{MENU_WIDTH, briefing, debrief_buttons, pause_buttons};
use orders::Order;
use serde_json::json;
use thaw_protocol::{SeatServerMessage as Server, *};
use thaw_sim::local::LocalGame;

#[derive(Resource)]
pub struct Expedition {
    pub settings: Campaign,
    /// A resumed shift can use older fuel orders than the next briefing.
    second_reading: bool,
    pub restart: bool,
    /// The session in play, or the one the title screen has ready.
    session: String,
    pub saving: bool,
    pub watching: bool,
    pub loading: bool,
    pub has_save: bool,
    pub fast: bool,
    slowed: Option<&'static str>,
    duration: u64,
    /// When snow shuts a trail, from the mission file.
    snow: Vec<(u64, u64)>,
    /// The surges the briefing gave a time for: when each starts, and where.
    surges: Vec<(u64, Vec<u32>)>,
    /// The leviathan the briefing gave a time for.
    landing: Option<campaign::Landing>,
    /// The time the transport briefing gives for the ice to melt.
    ice_melt: Option<u64>,
    /// What each living patch must keep to seed its neighbors, by zone.
    patches: std::collections::BTreeMap<u32, campaign::Patch>,
    /// Supply runs that snow stops, as `orders::cut_off` gives them.
    cut_off: Vec<(&'static str, usize)>,
    /// Where each supply order would go, as `orders::sites` gives them.
    sites: Vec<(&'static str, String)>,
    /// Where the player can call people to by name, on a mission with that call.
    calls: Option<u32>,
    /// What a load costs in exposure, as `Record::exposure_per_load` gives it.
    dose: Option<(&'static str, f32)>,
    /// Those a repeating order would still set out on.
    sets_out: Vec<&'static str>,
    /// The first stop on the way home those take instead, as `orders::rounds`.
    rounds: Vec<(&'static str, u32)>,
    /// Ticks until the selected scientist reaches the end of this trail.
    walk_left: Option<u64>,
    /// Ticks left to leave this site and beat the snow, as `orders::leave_by`.
    leave_by: Option<i64>,
    /// The first stop on another way home from here, as `orders::way_round`.
    way_round: Option<u32>,
    /// The site whose trail snow shuts.
    snow_site: Option<String>,
    /// The session a saved shift resumed in, and what the running order there
    /// was told about loads and snow, until the orders list shows it.
    resumed: Option<(String, Option<u32>, crate::seat::state::SnowRoute)>,
    /// The order that starts when the selected scientist's trip is in.
    next: Option<String>,
    pub error: Option<String>,
    record: record::Record,
    /// The goals are met and only the clock is left.
    pub(crate) can_end: bool,
    /// The player asked to end the shift.
    ending: bool,
}

impl Expedition {
    /// Before the first shift is dealt.
    fn new(settings: Campaign) -> Self {
        Self {
            settings,
            second_reading: false,
            restart: true,
            session: String::new(),
            saving: false,
            watching: false,
            loading: false,
            has_save: false,
            fast: false,
            slowed: None,
            duration: 0,
            snow: Vec::new(),
            surges: Vec::new(),
            landing: None,
            ice_melt: None,
            patches: Default::default(),
            cut_off: Vec::new(),
            sites: Vec::new(),
            calls: None,
            dose: None,
            sets_out: Vec::new(),
            rounds: Vec::new(),
            walk_left: None,
            leave_by: None,
            way_round: None,
            snow_site: None,
            resumed: None,
            next: None,
            error: None,
            record: default(),
            can_end: false,
            ending: false,
        }
    }

    /// A game for the tests of other modules.
    #[cfg(test)]
    pub(crate) fn sample() -> Self {
        Self::new(Campaign::default())
    }

    /// Approximate walking time, visible only during the call home.
    pub(crate) fn walk_home(&self, who: u32, tick: u64) -> Option<f64> {
        let due = self.landing?;
        let walk = *self.record.walks.get(who as usize)?;
        (!self.record.repelled && tick + campaign::WARNING >= due.tick && walk < f64::MAX)
            .then_some(walk / self.settings.pace())
    }

    pub(crate) fn goal_tick(&self, index: usize) -> Option<u64> {
        self.record.at.get(index).copied().flatten()
    }
}

/// Ticks a second while the crew finishes a shift the player has ended.
const ENDING_RATE: f64 = 2400.;
/// Ticks a second while the player holds F.
const FAST_RATE: f64 = 360.;

/// A call the player made, kept to match the simulator's receipt to it.
struct Sent {
    scientist: u32,
    tick: Option<u64>,
    command: SeatCommand,
}

struct Host {
    game: LocalGame,
    episode: SeatEpisode,
    config: Campaign,
    memory: view::Memory,
    selected: u32,
    granted: usize,
    /// What each scientist does once the trip under way is in.
    next: Vec<Option<Order>>,
    orders: Vec<Option<Order>>,
    duties: Vec<crew::Duty>,
    // A resumed save keeps the crew policy it was played under. Policy 1
    // also keeps the original routing.
    rules: u32,
    /// Trails the mission's forecast says will shut.
    closures: Vec<(u32, u64, u64)>,
    /// The surges and the cost of a load that the briefing gives.
    surges: Vec<(u64, Vec<u32>)>,
    dig: Option<(u32, f32)>,
    landing: Option<campaign::Landing>,
    pending: Vec<Option<Action>>,
    radios: Vec<radio::CompanionRadio>,
    lookouts: radio::Lookouts,
    southern: Vec<basin::Party>,
    ears: Vec<ear::Ear>,
    sends: Vec<Sent>,
    // Words typed beside a call, sent with it.
    notes: Vec<Option<Action>>,
    report_shift: Option<u64>,
    /// This mission's corrupted scientist invents sightings.
    false_calls: bool,
    playing: bool,
    wait_for_release: Option<&'static str>,
    // The last alarm that fast-forward stopped for, or that began without it.
    heeded: Option<u64>,
    // Something for the player to decide, which fast-forward stops for once.
    // It is not an alarm, so it does not call off the end of a shift.
    choice: Option<&'static str>,
    last_seen: bool,
    // The player ended the shift. The crew works on to the final tick.
    ending: bool,
    generation: u64,
    seq: u64,
    turn: u64,
    due: f64,
    link: LinkQueue,
    journal: save::Journal,
    record: record::Record,
    research: Option<Tree>,
    /// The branches the player chose. A delivery that would commit any other
    /// exclusive branch waits, whoever carries it.
    chosen: Vec<String>,
    /// Whose order is waiting for that choice.
    held: Vec<bool>,
}

impl Host {
    fn new(config: Campaign, generation: u64, link: LinkQueue) -> Result<Self, String> {
        let text = config.mission().text_on(config.level(), config.night)?;
        Self::with_mission(config, &text, generation, link)
    }

    /// Play `text` under the selected mission's crew roles and briefing. The
    /// game always passes the mission's own config; the lab may pass another.
    fn with_mission(
        config: Campaign,
        text: &str,
        generation: u64,
        link: LinkQueue,
    ) -> Result<Self, String> {
        let mission = config.mission();
        let registry = mission.custom_materials.then_some(include_str!(
            "../../../thaw-sim/content/registry_custom_materials.toml"
        ));
        let game = LocalGame::new(text, registry)?;
        let mut episode = view::episode(game.metadata())?;
        episode.exposure = view::exposure(text)?;
        let count = episode.agent_count as usize;
        let granted = if config.crew() { 1 } else { count };
        let mut orders = vec![None; count];
        if config.crew() {
            if count != 4 {
                return Err("This mission needs a four-scientist crew.".into());
            }
            if !matches!(
                config.kind(),
                "far_shore" | "conflicting_reports" | "send_home"
            ) {
                for &(k, lanes) in config.supply_roles() {
                    orders[k] = crew::opening_run(&config, lanes[0], game.tick());
                }
                orders[3] = Order::new(&json!({"kind":"maintain"}), game.tick());
            }
        }
        let kind = config.kind();
        let mut memory = view::Memory::new(text)?;
        memory.remember(&game.observations()[..granted]);
        let mut record = record::Record {
            passing: kind == "station_receipts",
            ..Default::default()
        };
        let landing = (kind == "three_signals")
            .then(|| campaign::landing_in(text))
            .flatten();
        record.watch(&episode, &game.observations()[..granted], landing);
        if landing.is_some() {
            record.walks(&game.observations()[0], game.metadata());
        }
        Ok(Self {
            research: Tree::read(episode.tech_tree.as_ref()).filter(Tree::has_choice),
            chosen: vec![],
            held: vec![false; count],
            record,
            game,
            episode,
            closures: config.closures_in(text),
            surges: config.surges(),
            dig: config.dig_cost().map(|(zone, load, _)| (zone, load)),
            landing,
            config,
            memory,
            granted,
            selected: 0,
            next: vec![None; count],
            orders,
            duties: vec![crew::Duty::default(); count],
            rules: crew::RULES,
            pending: vec![None; count],
            ears: vec![ear::Ear::default(); count],
            sends: Vec::new(),
            notes: vec![None; count],
            southern: vec![basin::Party::default(); count],
            radios: (0..count)
                .map(|_| radio::CompanionRadio::new(kind))
                .collect(),
            lookouts: Default::default(),
            report_shift: None,
            false_calls: campaign::false_calls_in(text),
            playing: false,
            wait_for_release: None,
            heeded: None,
            choice: None,
            last_seen: false,
            ending: false,
            generation,
            seq: 0,
            turn: 0,
            due: 0.,
            link,
            journal: save::Journal::default(),
        })
    }

    fn start_shift(&mut self) -> Result<(), String> {
        self.accept(&SeatCommand {
            turn_id: self.turn,
            tool: "start_game".into(),
            arguments: json!({}),
            source: "key".into(),
        })?;
        Ok(())
    }

    fn send(&mut self, msg: Server) {
        self.seq += 1;
        self.link.push(LinkEvent::Message(Box::new(msg)));
    }

    // A companion can hear a call even if the player only controls
    // Fourier. A solo shift has no radio destination.
    fn field_tools(&self) -> impl Iterator<Item = &'static str> {
        let radio = self.episode.agent_count > 1;
        view::TOOLS
            .iter()
            .copied()
            .filter(move |&name| radio || name != "send_message")
    }

    fn hello(&mut self) {
        let radio = self.episode.agent_count > 1;
        let mut tools: Vec<_> = self.field_tools()
            .map(|name| SeatTool {
                name: name.into(),
                description: name.replace('_', " "),
                parameters: if name == "send_message" {
                    json!({"type":"object","properties":{"kind":{"enum":commands::kinds(self.game.metadata())},"at_tick":{"default":"now"}}})
                } else {
                    json!({"type":"object"})
                },
            })
            .collect();
        tools.push(SeatTool {
            name: "start_game".into(),
            description: "Start mission".into(),
            parameters: json!({"type":"object"}),
        });
        self.send(Server::Hello(SeatHello {
            seq: self.seq + 1,
            protocol: SEAT_PROTOCOL_VERSION,
            seat: self.selected,
            session_id: self.session(),
            controller: Some(SeatController {
                name: "player".into(),
                scientists: (0..self.granted as u32).collect(),
            }),
            arm: SeatArm {
                clock: "continuous".into(),
                assigned_latency_ticks: None,
                latency_replay_rate: None,
                pace_tps: self.config.pace(),
                pace_adjustable: false,
                interrupts: true,
                queue_max: 0,
                auto_wait_default: false,
                messaging: radio,
                wake_on_message: radio,
                wake_on_threat: true,
                fogged: true,
                reminder_s: 0.,
                timeout_s: 0.,
                abandon_s: 0.,
            },
            episode: self.episode.clone(),
            teammates: (0..self.episode.agent_count)
                .map(|agent_id| SeatTeammate {
                    agent_id,
                    name: crate::ui::words::scientist_name(agent_id as usize),
                    kind: Some(
                        if (agent_id as usize) < self.granted {
                            "human"
                        } else {
                            "scripted"
                        }
                        .into(),
                    ),
                })
                .collect(),
            system_prompt: self.config.mission().task.into(),
            tools,
        }));
    }

    /// Blight ends on success. Only the winning result confirms the
    /// delivery rate has recovered, so use that tick for the medal.
    fn winning_time(&self) -> Option<u64> {
        if self.game.outcome()?.outcome != "win" {
            return None;
        }
        if self.config.kind() == "blight" {
            return Some(self.game.tick());
        }
        self.record.done(&self.episode)
    }

    /// What the selected scientist's supply order was told to do.
    fn kept_choices(&self) -> Option<(String, Option<u32>, crate::seat::state::SnowRoute)> {
        let k = self.selected as usize;
        let (loads, route) = [&self.next[k], &self.orders[k]]
            .into_iter()
            .flatten()
            .find_map(Order::choices)?;
        Some((self.session(), loads.map(|n| n as u32), route))
    }

    fn session(&self) -> String {
        format!("local-{}", self.generation)
    }

    fn publish(&mut self) {
        let tick = self.game.tick();
        let orders = self.orders[..self.granted]
            .iter()
            .enumerate()
            .filter_map(|(k, o)| o.as_ref().map(|o| (k, o.status(k as u32))))
            .map(|(k, mut status)| {
                if self.held[k] {
                    status.phase = "waiting for a research choice".into();
                }
                status
            })
            .collect();
        let mut obs = self.memory.project(
            &self.game.observations()[..self.granted],
            &self.episode,
            self.selected,
            orders,
        );
        obs.research_chosen = self.chosen.clone();
        let mapped = self
            .episode
            .zones
            .len()
            .saturating_sub(obs.unseen_zones.len());
        self.send(Server::View(SeatView {
            seq: self.seq + 1,
            tick,
            obs,
        }));
        if let Some(score) = self.game.outcome() {
            let met: Vec<bool> = score
                .scenario_results
                .iter()
                .flatten()
                .map(|r| r.met)
                .collect();
            let pace = self.config.pace() as f32;
            let (summary, why) = record::summary(
                &self.episode,
                &self.record,
                &met,
                (
                    self.config.kind(),
                    score.outcome == "loss",
                    !score.corruption_events.is_empty(),
                ),
                pace,
            );
            let (cause, retry) = why.unzip();
            let done = self.winning_time();
            // The win is saved after this message, so count it here too.
            let mut campaign = self.config.clone();
            if let Some(done) = done {
                campaign.keep_best(done);
            }
            if campaign.endurance() {
                campaign.keep_best(tick);
            }
            let result = record::result(
                &self.record,
                done,
                campaign.par(),
                campaign.best().filter(|_| done.is_some()),
                pace,
            );
            let headline = match done {
                _ if campaign.endurance() => {
                    let clock = |ticks: u64| crate::ui::words::mission_clock(ticks as f64, pace);
                    let longest = campaign.best().map_or(tick, |b| b.ticks);
                    Some(format!(
                        "Watch lasted {}. Personal best {}.",
                        clock(tick),
                        clock(longest)
                    ))
                }
                Some(done) => Some(record::headline(
                    done,
                    campaign.par(),
                    campaign.best(),
                    pace,
                    self.game.observations()[0].base_status.integrity,
                )),
                None if score.outcome == "win" => record::held(
                    &self.record,
                    self.game.observations()[0].base_status.integrity,
                ),
                None => None,
            };
            // Only a mission with corruption publishes a station log.
            let reveal = self.game.observations()[0].station_log.is_some().then(|| {
                // Where everyone's calls are honest, the animal is often gone by
                // the time one arrives. That is no evidence against the sender.
                let truth = &score.corruption_events;
                record::reveal(&self.episode, &self.record, truth, self.false_calls, pace)
            });
            self.send(Server::End(SeatEnd {
                seq: self.seq + 1,
                outcome: score.outcome.clone(),
                survival_ticks: Some(tick),
                // The shift is over, so the corruption can be told. The rest
                // of the simulator's hidden history stays out.
                score: json!({
                    "coverage": mapped as f64 / self.episode.zones.len().max(1) as f64,
                    "objectives_met": score.scenario_results.iter().flatten().filter(|r| r.met).count(),
                    "objectives": met.len(),
                    "timeline": summary,
                    "cause": cause,
                    "retry": retry,
                    "headline": headline,
                    "result": result,
                    "reveal": reveal,
                }),
                reveal_token: None,
            }));
            return;
        }
        self.send(Server::Clock(SeatClock {
            seq: self.seq + 1,
            tick,
            state: if self.playing { "running" } else { "your_turn" }.into(),
            pace_tps: self.config.pace(),
        }));
        self.turn += 1;
        let mut tools = if self.playing {
            self.field_tools().collect::<Vec<_>>()
        } else {
            vec!["start_game", "select_scientist"]
        };
        if self.playing && self.research.is_some() {
            tools.push(research::TOOL);
        }
        self.send(Server::Turn(SeatTurn {
            seq: self.seq + 1,
            turn_id: self.turn,
            tick,
            reason: "command_landed".into(),
            tools: tools.iter().map(|s| s.to_string()).collect(),
            queue_len: 0,
            reminder_in_s: 0.,
            timeout_in_s: 0.,
            reminded: false,
        }));
    }

    fn accept(&mut self, c: &SeatCommand) -> Result<&'static str, &'static str> {
        let scientist = self.selected;
        let result = self.apply_command(c)?;
        self.journal.record(self.game.tick(), scientist, c);
        Ok(result)
    }

    /// A single trip by all four fills the ice quota. Otherwise Fourier
    /// handles it and the other three start their supply lines immediately.
    fn dispatch(&mut self, order: &Order, together: bool) -> Result<(), &'static str> {
        let tick = self.game.tick();
        if together && self.record.dispatched {
            return Err("The crew already set out. Use the moon ice run for another trip.");
        }
        for &(k, lanes) in self.config.supply_roles() {
            if !self.record.dispatched {
                let line = Order::new(
                    &json!({
                        "kind":"supply_trip", "lane":lanes[0], "fill":true, "repeat":true
                    }),
                    tick,
                );
                if together {
                    self.orders[k] = Some(order.clone());
                    self.next[k] = line;
                } else {
                    self.orders[k] = line;
                }
            }
            for supply in [&mut self.orders[k], &mut self.next[k]]
                .into_iter()
                .flatten()
            {
                supply.share_destination(order);
            }
        }
        self.record.dispatched = true;
        Ok(())
    }

    fn apply_command(&mut self, c: &SeatCommand) -> Result<&'static str, &'static str> {
        let k = self.selected as usize;
        if c.turn_id != self.turn || self.game.outcome().is_some() {
            return Err("That command expired.");
        }
        match c.tool.as_str() {
            "select_scientist" => {
                let id = c.arguments["scientist"]
                    .as_u64()
                    .filter(|k| *k < self.granted as u64)
                    .ok_or("This scientist is under companion control.")?;
                self.selected = id as u32;
                self.hello();
                Ok("selected")
            }
            "start_game" if !self.playing => {
                if self.config.kind() == "conflicting_reports" && self.report_shift.is_none() {
                    self.deal_reports(reports::draw())
                        .map_err(|_| "Could not start this shift.")?;
                }
                self.playing = true;
                Ok("started")
            }
            _ if !self.playing => Err("Start the mission first."),
            "standing_order"
                if c.arguments["kind"] == "treat"
                    && self
                        .episode
                        .exposure
                        .as_ref()
                        .is_none_or(|e| e.treatment.is_none()) =>
            {
                Err("Nansen cannot treat anyone in this mission.")
            }
            "standing_order"
                if self.config.kind() == "conflicting_reports"
                    && c.arguments["kind"] == "hand_over" =>
            {
                let on = c.arguments["on"]
                    .as_bool()
                    .ok_or("Specify who makes the deliveries.")?;
                self.record.hand_over = on;
                if !on && self.orders[k].as_ref().is_some_and(Order::working_bench) {
                    self.cancel();
                }
                Ok("assigned")
            }
            "standing_order" => {
                let mut order =
                    Order::new(&c.arguments, self.game.tick()).ok_or("Order unavailable.")?;
                let together = c.arguments["crew_ice"] == true;
                if together
                    && (self.config.kind() != "send_home"
                        || c.arguments["lane"] != "ice"
                        || c.arguments["loads"] != 2
                        || c.arguments["repeat"] == true
                        || c.arguments["adjust"] == true)
                {
                    return Err("That ice run is unavailable.");
                }
                if self.config.kind() == "send_home"
                    && order.lane().is_some()
                    && (self.record.dispatched || c.arguments["adjust"] != true)
                {
                    self.dispatch(&order, together)?;
                    self.record.destination = c.arguments["hold_above"].as_u64().map(|n| n as u32);
                }
                if self.config.kind() == "far_shore" {
                    if c.arguments["kind"] == "supply_trip" {
                        match c.arguments["lane"].as_str() {
                            Some("power") if !self.record.crossings[0] => {
                                return Err(
                                    "Use the pump at Vent Ridge (114) to open Glass Basin.",
                                );
                            }
                            Some("biofilter") if !self.record.crossings[1] => {
                                return Err(
                                    "Use the radio on Outer Ridge (128) to open Moss Hollow.",
                                );
                            }
                            _ => {}
                        }
                    }
                    order.basin_supply();
                } else if self.config.kind() == "conflicting_reports" {
                    if order.working_bench() && !self.record.hand_over {
                        return Err("Ask the crew to hand over raw loads first.");
                    }
                    order.reports_supply(false);
                }
                self.heard_stop();
                let filing = self.rules >= crew::FILE_FIRST && self.filing(k);
                let turns = self.rules >= crew::IN_TURN;
                let (obs, info) = (&self.game.observations()[k], self.game.metadata());
                let out = self.orders[k]
                    .as_ref()
                    .is_some_and(|o| o.trip_out(obs, info));
                // The load count alone. It never replaces an order.
                if c.arguments["adjust"] == true {
                    if turns && let Some(now) = &mut self.orders[k] {
                        now.set_loads(&order, out);
                    }
                    if turns && let Some(next) = &mut self.next[k] {
                        next.set_loads(&order, false);
                    }
                    return Ok("adjusted");
                }
                // The station drops a filing whose filer turns to other work.
                if filing {
                    order.mark_relay(obs);
                    if let Some(now) = &mut self.orders[k] {
                        order.follows(now);
                    }
                    self.next[k] = Some(order);
                    return Ok("next");
                }
                if let Some(now) = &mut self.orders[k] {
                    let switch =
                        turns && out && order.lane().is_some() && now.lane() != order.lane();
                    // Switching the furnace from heat to construction mid-load
                    // interrupts the conversion and leaves a kit in the pack.
                    let build = self.rules >= crew::FINISH_TRIP
                        && ((out && order.construction())
                            || (now.construction() && order.lane().is_some()));
                    if switch || build {
                        order.mark_relay(obs);
                        if out {
                            now.last_trip();
                        }
                        self.next[k] = Some(order);
                        return Ok("next");
                    }
                }
                if !order.treats_another(self.selected) {
                    self.next[k] = None;
                }
                self.pending[k] = None;
                order.interrupts(self.orders[k].take(), self.selected);
                self.orders[k] = Some(order);
                Ok("assigned")
            }
            "cancel_order" => {
                self.cancel();
                Ok("cancelled")
            }
            research::TOOL => {
                let unlocked = unlocked(&self.game.observations()[k]);
                let node = c.arguments["node"].as_str().unwrap_or_default();
                self.research
                    .as_ref()
                    .is_some_and(|t| t.choose(node, unlocked, &mut self.chosen))
                    .then_some("chosen")
                    .ok_or("That research is closed.")
            }
            _ => {
                // The crew would walk home, see nothing there and leave again.
                // A call made ahead of a landing is for the landing.
                let due = self.landing.filter(|l| {
                    self.game.tick() < l.tick
                        && c.arguments["kind"] == "rally"
                        && c.arguments["zone"] == l.zone
                        && c.arguments["at_tick"].is_null()
                });
                let mut timed = c.clone();
                if let Some(l) = due {
                    timed.arguments["at_tick"] = l.tick.into();
                }
                let action = commands::action(
                    &timed,
                    self.selected,
                    &self.game.observations()[k],
                    self.game.metadata(),
                )
                .ok_or("That action is no longer available.")?;
                if self.pending[k].is_some() {
                    return Err("Previous command is still queued.");
                }
                if self.waits(&action, &self.game.observations()[k]) {
                    return Err("This delivery picks a research branch. Press L to choose first.");
                }
                if !matches!(action, Action::SendMessage { .. }) {
                    self.orders[k] = None;
                    self.next[k] = None;
                }
                self.pending[k] = Some(action);
                self.notes[k] = commands::note_with(c, self.selected, self.game.tick());
                // Their own signal goes with the count.
                if let Some(signal) = commands::own_signal(c, &self.game.observations()[k]) {
                    self.orders[k] = None;
                    self.next[k] = None;
                    self.notes[k] = Some(signal);
                }
                self.heard_stop();
                Ok("queued")
            }
        }
    }

    /// This scientist has an isolation or a treatment to file and the station
    /// has not confirmed it yet.
    fn filing(&self, k: usize) -> bool {
        matches!(self.pending[k], Some(Action::Quarantine { .. }))
            || self.game.observations()[k]
                .last_action_outcome
                .as_ref()
                .is_some_and(|o| {
                    o.action_executed.action_type == "quarantine"
                        && matches!(o.result.as_str(), "started" | "pending")
                })
    }

    /// A new command for that scientist answers the notice.
    fn heard_stop(&mut self) {
        let k = self.selected;
        self.record.stopped.take_if(|(id, _)| *id == k);
    }

    /// What a delivery to Nansen brings in.
    fn delivered(action: &Action, obs: &Observation) -> Option<String> {
        let Action::Deposit { target, slot } = action else {
            return None;
        };
        let item = obs
            .self_state
            .iter()
            .flat_map(|own| &own.inventory)
            .find(|s| s.slot_index as usize == *slot)
            .and_then(|s| s.item_type.as_deref())?;
        let home = obs
            .available_actions
            .can_deposit
            .iter()
            .any(|d| d.target_id == *target && d.target_type == "outpost");
        home.then(|| crate::adapter::snake_case(item))
    }

    /// Whether this companion waits out a leviathan over the station instead.
    fn shelters(&self, k: usize, action: Option<&Action>) -> bool {
        matches!(
            self.ears[k].outside(action, &self.game.observations()[k], self.game.metadata()),
            Some(ear::Shelter::Stay)
        )
    }

    /// Whether a delivery to Nansen would commit a branch nobody chose.
    fn waits(&self, action: &Action, obs: &Observation) -> bool {
        self.research.as_ref().is_some_and(|tree| {
            Self::delivered(action, obs)
                .is_some_and(|item| tree.unchosen(&item, unlocked(obs), &self.chosen).is_some())
        })
    }

    /// Two deliveries in one tick can choose a branch that neither would
    /// choose alone. An order then waits a tick, and the next look at the
    /// research decides. The player's own command is never the one to wait.
    fn part_deliveries(&mut self, batch: &mut Vec<(u32, Action)>, before: &[Option<Order>]) {
        let Some(tree) = &self.research else { return };
        let ordered = |k: u32| before[k as usize].is_some();
        let mut landing: Vec<String> = Vec::new();
        let mut wait = Vec::new();
        for by_order in [false, true] {
            for (k, action) in batch.iter().filter(|(k, _)| ordered(*k) == by_order) {
                let obs = &self.game.observations()[*k as usize];
                let Some(item) = Self::delivered(action, obs) else {
                    continue;
                };
                landing.push(item);
                if by_order && tree.clash(&landing, unlocked(obs), &self.chosen) {
                    landing.pop();
                    wait.push(*k);
                }
            }
        }
        batch.retain(|(k, action)| !(wait.contains(k) && matches!(action, Action::Deposit { .. })));
        for k in wait {
            self.orders[k as usize] = before[k as usize].clone();
            self.held[k as usize] = true;
        }
    }

    /// Whether this shift's companions act on their radio.
    fn listens(&self) -> bool {
        self.rules >= crew::LISTENING && ear::on(self.game.metadata())
    }

    /// Pass each receipt back on the result of the call it answers. A slow
    /// channel gives two: one when the call goes out, one when it lands.
    fn answer_sends(&mut self) {
        let mut results = Vec::new();
        for (k, obs) in self.game.observations()[..self.granted].iter().enumerate() {
            for r in &obs.message_receipts {
                let kind = commands::kind_word(&r.kind);
                let Some(sent) = self.sends.iter_mut().find(|s| {
                    s.scientist == k as u32
                        && s.command.arguments["kind"] == kind
                        && s.tick.is_none_or(|t| t == r.tick)
                }) else {
                    continue;
                };
                sent.tick = Some(r.tick);
                let to = sent.command.arguments["to"].clone();
                results.push(SeatResult {
                    seq: 0,
                    turn_id: sent.command.turn_id,
                    tool: sent.command.tool.clone(),
                    arguments: sent.command.arguments.clone(),
                    source: sent.command.source.clone(),
                    content: json!({
                        "scientist": k, "tick": obs.tick,
                        "sent": [{
                            "kind": kind, "tick": r.tick, "to": to, "status": r.status,
                            "delivered_to": r.delivered_to, "cost": r.cost,
                        }],
                    })
                    .to_string(),
                    charge_ticks: Some(0),
                    decided_tick: Some(r.tick),
                    land_tick: Some(r.tick),
                });
            }
        }
        for mut result in results {
            result.seq = self.seq + 1;
            self.send(Server::Result(result));
        }
        let excess = self.sends.len().saturating_sub(16);
        self.sends.drain(..excess);
    }

    /// What a load costs the selected scientist in exposure, if they set out
    /// now.
    fn exposure_per_load(&self) -> Option<(&'static str, f32)> {
        let (views, info) = (self.game.observations(), self.game.metadata());
        let own = &views[self.selected as usize];
        let at = own.self_state.as_ref()?.current_zone;
        let (site, _) = self.dig?;
        let walk = orders::path(own, info, at, site)?.0;
        let ahead = walk + u64::from(info.params.gather_duration);
        (self.record).exposure_per_load(&self.episode, views, self.dig, &self.surges, ahead)
    }

    fn cancel(&mut self) {
        self.heard_stop();
        let k = self.selected as usize;
        self.pending[k] = Some(Action::Noop);
        self.orders[k] = None;
        self.next[k] = None;
    }

    fn request(&mut self, cmd: SeatClientMessage) -> bool {
        if self.journal.watching() {
            return false;
        }
        match cmd {
            SeatClientMessage::Command(c) => match self.accept(&c) {
                Ok(status) => {
                    if c.tool == "send_message" {
                        self.sends.push(Sent {
                            scientist: self.selected,
                            tick: None,
                            command: c.clone(),
                        });
                    }
                    self.send(Server::Result(SeatResult {
                        seq: self.seq + 1,
                        turn_id: c.turn_id,
                        tool: c.tool,
                        arguments: c.arguments,
                        source: c.source,
                        content: json!({"status":status}).to_string(),
                        charge_ticks: Some(0),
                        decided_tick: Some(self.game.tick()),
                        land_tick: None,
                    }));
                }
                Err(reason) => self.send(Server::Error(SeatError {
                    seq: self.seq + 1,
                    code: "tool_not_offered".into(),
                    turn_id: Some(c.turn_id),
                    message_type: Some("command".into()),
                    text: reason.into(),
                })),
            },
            SeatClientMessage::Interrupt(_) => {
                return self
                    .accept(&SeatCommand {
                        turn_id: self.turn,
                        tool: "cancel_order".into(),
                        arguments: json!({}),
                        source: "key".into(),
                    })
                    .is_ok();
            }
            SeatClientMessage::Ping(p) => {
                self.send(Server::Pong(SeatPong {
                    seq: self.seq + 1,
                    nonce: p.nonce,
                }));
                return false;
            }
            SeatClientMessage::Resume(_) => self.hello(),
            _ => return false,
        }
        true
    }

    /// One delivery goal is left and a scientist of the player's is carrying
    /// the finished goods for it.
    fn last_load(&self) -> bool {
        let views = &self.game.observations()[..self.granted];
        let mut open = views[0]
            .scenario_item_progress
            .iter()
            .flatten()
            .filter(|g| g.delivered < g.required);
        let (Some(goal), None) = (open.next(), open.next()) else {
            return false;
        };
        let good = goal.item.observation_id();
        let packed = views
            .iter()
            .filter_map(|o| o.self_state.as_ref())
            .flat_map(|s| &s.inventory)
            .filter(|slot| slot.item_type.as_deref() == Some(&*good))
            .map(|slot| slot.quantity)
            .sum::<u32>();
        packed >= goal.required - goal.delivered
    }

    // A serious event drops the shift to normal speed. A held F does not
    // resume by itself, even when the animal departs.
    fn fast_forward(&mut self, held: bool) -> bool {
        // Let the player see the delivery that wins the shift.
        let last_load = self.last_load();
        let arriving = last_load && !self.last_seen;
        self.last_seen = last_load;
        if !held {
            self.wait_for_release = None;
        } else if self.record.signal_offer.is_some() && !self.record.repelled {
            self.wait_for_release = Some("Repel signal ready.");
        } else if self.record.alarm != self.heeded {
            self.wait_for_release = Some(self.record.alarm_reason);
        } else if arriving {
            self.wait_for_release = Some("Last delivery ready.");
        } else if let Some(news) = self.choice {
            self.wait_for_release = Some(news);
        }
        self.choice = None;
        self.heeded = self.record.alarm;
        held && self.wait_for_release.is_none()
    }

    fn advance_due(&mut self, fast: bool) -> Result<(), String> {
        while self.due >= 1. && self.game.outcome().is_none() {
            self.advance()?;
            self.due -= 1.;
            if self.ending && self.record.alarm != self.heeded {
                // The player may need to step in. They can end it again.
                self.heeded = self.record.alarm;
                self.ending = false;
                self.due = 0.;
                break;
            }
            if fast && !self.fast_forward(true) {
                // Publish the first tick with a response available. Do not
                // spend the rest of the accelerated frame on the next frame.
                self.due = 0.;
                break;
            }
        }
        Ok(())
    }

    /// The site with a field station, or the one a player is about to build on.
    /// Whoever works there sets off as soon as the material is made.
    fn camp(&self) -> Option<u32> {
        let info = self.game.metadata();
        (0..self.granted).find_map(|k| {
            let obs = &self.game.observations()[k];
            let coming = || self.orders[k].as_ref()?.camp(obs);
            orders::station(obs, info).or_else(coming)
        })
    }

    fn advance(&mut self) -> Result<(), String> {
        if self.journal.watching() {
            save::play_inputs(self)?;
        }
        let camp = self.camp();
        let mut batch = Vec::new();
        let mut set_out = vec![None; self.orders.len()];
        for k in 0..self.orders.len() {
            self.held[k] = false;
            // Anyone who listens plans from what they were told as well.
            let seen = if k >= self.granted && self.listens() {
                let obs = &self.game.observations()[k];
                let turn = self.ears[k].turn(k as u32, obs, self.game.metadata());
                batch.extend(turn.say.map(|a| (k as u32, a)));
                if turn.busy {
                    self.orders[k] = None;
                    batch.extend(turn.act.map(|a| (k as u32, a)));
                    continue;
                }
                if self.rules >= crew::OUTSIDE
                    && let Some(ear::Shelter::Leave(walk)) =
                        self.ears[k].outside(None, obs, self.game.metadata())
                {
                    self.orders[k] = None;
                    batch.push((k as u32, walk));
                    continue;
                }
                Some(self.ears[k].plan_view(obs))
            } else {
                None
            };
            let obs = seen.as_ref().unwrap_or(&self.game.observations()[k]);
            if k >= self.granted && self.config.kind() == "send_home" {
                // The departure orders already include the trip after the ice.
                if !self.record.dispatched {
                    continue;
                }
            } else if k >= self.granted && self.config.kind() == "far_shore" {
                self.pending[k] = self.southern[k].support(
                    k,
                    obs,
                    self.game.metadata(),
                    &mut self.orders[k],
                    self.rules > crew::COUNTED,
                );
            } else if k >= self.granted && self.config.kind() == "conflicting_reports" {
                let handing = self.record.hand_over;
                reports::support(
                    k,
                    self.config.lanes(k)[0],
                    self.episode.outpost.zone_id,
                    obs,
                    handing,
                    self.config.second_reading(),
                    &mut self.orders[k],
                );
            } else if k >= self.granted && self.rules > 1 {
                self.duties[k].plan(
                    self.rules,
                    k,
                    &self.config,
                    obs,
                    self.game.metadata(),
                    &mut self.orders[k],
                );
                let field = (self.config.bench().iter()).any(|&(id, out)| out && id as usize == k);
                if field && let Some(order) = &mut self.orders[k] {
                    order.move_bench(camp);
                }
                if seen.is_some() {
                    let lanes = self.config.lanes(k);
                    self.ears[k].settle(obs, lanes, &mut self.orders[k]);
                    self.pending[k] =
                        self.ears[k].homeward(obs, self.game.metadata(), &mut self.orders[k]);
                }
            }
            if k >= self.granted && self.rules >= crew::LISTENING && self.orders[k].is_none() {
                let limp = orders::limp_home(&self.game.observations()[k], self.game.metadata());
                self.pending[k] = self.pending[k].take().or(limp);
            }
            batch.extend(self.notes[k].take().map(|note| (k as u32, note)));
            let sheltering = seen.is_some() && self.rules >= crew::OUTSIDE;
            if sheltering && self.shelters(k, self.pending[k].as_ref()) {
                self.pending[k] = None;
                continue;
            }
            if self.rules >= crew::FILE_FIRST
                && self.orders[k].is_none()
                && self.next[k].is_some()
                && !self.filing(k)
            {
                self.orders[k] = follow(&mut self.next[k], self.rules);
            }
            if let Some(action) = self.pending[k].take() {
                batch.push((k as u32, action));
            } else if let Some(order) = &mut self.orders[k] {
                if self.rules == 1 {
                    order.classic();
                }
                if self.rules < crew::LISTENING {
                    order.stranded();
                }
                if self.rules < crew::WALKING_ON {
                    order.stuck();
                }
                if self.rules < crew::HANDOVER {
                    order.brittle();
                }
                if self.rules >= crew::SHELTER || self.rules == crew::HANDOVER {
                    order.foresee(&self.closures);
                }
                if self.rules < crew::WAY_ROUND {
                    order.direct();
                }
                if self.rules < crew::FIELD_BENCH {
                    order.homebound();
                }
                if self.rules < crew::TAKE_TURNS {
                    order.impatient();
                }
                if self.config.water() {
                    order.water();
                }
                if self.rules < crew::TIDY {
                    order.hasty();
                } else if k < self.granted {
                    let tick = obs.tick;
                    // The view shows a trail opening a moment after it does.
                    let mut snow = self.closures.iter();
                    order.snowed(snow.any(|&(_, shut, open)| (shut..=open + 1).contains(&tick)));
                }
                let before = (sheltering || self.research.is_some()).then(|| order.clone());
                let result = order.step(obs, self.game.metadata());
                let finished = order.finished();
                if let (Some(before), Ok(Some(action))) = (&before, &result)
                    && (self.waits(action, obs) || sheltering && self.shelters(k, Some(action)))
                {
                    // Ask the order again next tick, as if it had not yet
                    // reached the counter.
                    self.orders[k] = Some(before.clone());
                    self.held[k] = true;
                    continue;
                }
                set_out[k] = before;
                if finished || result.is_err() {
                    // Back to the line a treatment broke into, or on to the
                    // order the player gave for afterward.
                    self.orders[k] = (self.orders[k].take())
                        .and_then(|mut o| o.next())
                        .or_else(|| follow(&mut self.next[k], self.rules));
                    if k < self.granted && self.orders[k].is_none() {
                        self.choice = Some(if result.is_ok() {
                            "Order complete. Choose the next one."
                        } else {
                            "Order stopped. Choose the next one."
                        });
                    }
                }
                match result {
                    Ok(Some(a)) => batch.push((k as u32, a)),
                    Err(e) if k < self.granted => {
                        self.memory.events.push(format!("Order stopped: {e}"));
                        self.record.stopped = Some((k as u32, e));
                    }
                    Err(_) if self.rules == 1 => self.radios[k].order_stopped(),
                    Err(_) => {
                        if self.duties[k].failed(self.game.tick())
                            && self.duties[k].on_own_lane(k, &self.config)
                        {
                            self.radios[k].order_stopped();
                        }
                    }
                    Ok(None) if self.rules > crew::COUNTED && self.orders[k].is_none() => {
                        self.duties[k].finished();
                        self.radios[k].resumed();
                    }
                    Ok(None) => {}
                }
            }
        }
        // Nothing else carries cargo in, but no path may skip the choice.
        batch.retain(|(k, action)| !self.waits(action, &self.game.observations()[*k as usize]));
        self.part_deliveries(&mut batch, &set_out);
        let typed = self.listens();
        // Only missions about false reports give the receipts a meaning.
        let receipts = self.rules < crew::WALKING_ON
            || matches!(
                self.config.kind(),
                "conflicting_reports" | "station_receipts"
            );
        for k in self.granted..self.orders.len() {
            if self.config.kind() == "research_fieldwork" {
                let tick = self.game.tick();
                let length = self.episode.max_ticks.unwrap_or(u64::MAX);
                let last = (self.closures.iter()).any(|&(_, shut, open)| {
                    open > length && (shut..shut + 300).contains(&(tick + 300))
                });
                self.radios[k].research(
                    tick,
                    self.held[k],
                    self.record.funded.as_deref(),
                    self.record.opened,
                    last,
                );
            }
            if self.config.water() {
                let tick = self.game.tick();
                let near = |&(_, shut, _): &(u32, u64, u64)| tick < shut && shut <= tick + 200;
                self.radios[k].water(self.closures.iter().any(near));
            }
            if let Some(report) = self.radios[k].report(
                k as u32,
                &self.game.observations()[k],
                typed,
                receipts,
                self.config.kind(),
            ) {
                batch.push((k as u32, report));
            }
        }
        if self.rules >= crew::TAKE_TURNS && self.config.kind() == "station_receipts" {
            let sending = |k: u32| {
                (batch.iter())
                    .any(|(id, action)| *id == k && matches!(action, Action::SendMessage { .. }))
            };
            let call = self.lookouts.report(self.game.observations(), sending);
            batch.extend(call);
        }
        let had_relay = self.record.relay;
        self.game.step(batch)?;
        self.answer_sends();
        self.record.watch(
            &self.episode,
            &self.game.observations()[..self.granted],
            self.landing,
        );
        if self.landing.is_some() {
            self.record
                .walks(&self.game.observations()[0], self.game.metadata());
        }
        // Fast time stops while there is still time to walk home.
        let tick = self.game.tick();
        // On these solo supply routes, home is where players decide whether
        // to switch reserves or head back out of radio range. Do not stop
        // partway through unloading a pack or for another scientist's cargo.
        if self.config.kind() == "reconnect_expedition" && self.record.relay && !had_relay {
            self.record
                .warn(tick, "Relay online. Check who can hear you.");
        }
        if matches!(
            self.config.kind(),
            "reconnect_expedition" | "one_more_reading"
        ) && self.record.alarm != Some(tick)
        {
            let selected = &self.game.observations()[self.selected as usize];
            if selected.last_action_outcome.as_ref().is_some_and(|r| {
                r.outcome_tick == tick
                    && r.result == "success"
                    && r.action_executed.action_type == "deposit"
            }) && selected
                .self_state
                .as_ref()
                .is_some_and(|s| s.inventory.iter().all(|slot| slot.quantity == 0))
            {
                self.record
                    .warn(tick, "Pack delivered. Check the next trip.");
            }
        }
        if (self.landing).is_some_and(|l| tick + campaign::WARNING == l.tick) {
            self.record.warn(tick, "Time to call the crew home.");
        } else if self.surges.iter().any(|(start, _)| *start == tick + 120) {
            // The briefing publishes these times. Leave room to cancel a dig.
            let warning = if self.episode.exposure.is_some() {
                "Surge coming. Check exposure before digging."
            } else {
                "Growth surge coming. Check the map for affected sites."
            };
            self.record.warn(tick, warning);
        }
        // The guide starts its countdown to the trail shutting here.
        if (self.closures.iter()).any(|(_, shut, _)| tick + guide::FORECAST == *shut) {
            self.choice = Some(if self.config.water() {
                "Water will cover a trail soon."
            } else {
                "Snow will shut a trail soon."
            });
        }
        self.memory
            .remember(&self.game.observations()[..self.granted]);
        Ok(())
    }
}

/// A solo shift and a command shift both have no automatic companions.
/// Only offer Tab when the current player controls another suit.
pub(crate) fn can_switch_scientists(obs: &thaw_protocol::SeatObservation) -> bool {
    obs.controlled_scientists
        .iter()
        .any(|s| s.scientist != obs.agent.id)
}

/// Take the order given for after the one that just ended.
fn follow(next: &mut Option<Order>, rules: u32) -> Option<Order> {
    let order = next.take()?;
    Some(if rules >= crew::WAIT_NEXT {
        order.following()
    } else {
        order
    })
}

fn unlocked(obs: &Observation) -> &[String] {
    obs.research_unlocked.as_deref().unwrap_or_default()
}

/// Where the sites are on every mission map, for the overview's test.
#[cfg(test)]
pub(crate) fn mission_sites() -> Vec<(&'static str, Vec<Vec2>)> {
    let story = campaign::CHAPTERS.iter();
    story
        .chain(campaign::CHALLENGES.iter().copied().flatten())
        .map(|mission| {
            let mut config = Campaign::default();
            assert!(config.select(mission.id));
            let host = Host::new(config, 1, LinkQueue::default()).unwrap();
            let zones = host.episode.zones.iter();
            let at = zones.map(|z| Vec2::new(z.position.x as f32, z.position.y as f32));
            (mission.id, at.collect())
        })
        .collect()
}

pub fn install(app: &mut App) -> SeatLink {
    let mut link = SeatLink::new("Nansen", LinkQueue::default());
    link.conn = crate::live::Conn::Open;
    link.status = "Local expedition".into();
    let settings = Campaign::load();
    app.insert_resource(Expedition {
        has_save: save::exists(),
        ..Expedition::new(settings)
    })
    .insert_resource(Screen::Title)
    .init_resource::<LocalTickFraction>()
    .insert_non_send(None::<Host>)
    .add_systems(Last, (run, light, forecast).chain())
    .add_plugins(cinema::FieldLog)
    .add_plugins(menu::Menu)
    .add_plugins(lessons::Lessons);
    link
}

/// The orders list names each run's site and warns when snow would catch it.
/// The map counts down to the surges and the landing in the briefing.
fn forecast(
    mut expedition: ResMut<Expedition>,
    seat: Option<ResMut<crate::seat::SeatRes>>,
    mut desk: Option<ResMut<crate::seat::controls::SeatDesk>>,
) {
    let Some(mut seat) = seat else { return };
    if let Some(desk) = &mut desk
        && desk.notice.is_some()
    {
        desk.refresh_cargo_notice(&seat);
    }
    if seat.read_only != expedition.watching {
        seat.read_only = expedition.watching;
    }

    let has_snow = !expedition.snow.is_empty() && !expedition.settings.water();
    if seat.snow_route.is_some() != has_snow {
        seat.snow_route = has_snow.then(Default::default);
    }
    if seat.surges != expedition.surges {
        seat.surges = expedition.surges.clone();
    }
    let landing = expedition.landing.map(|l| (l.tick, l.zone));
    if seat.landing != landing {
        seat.landing = landing;
    }
    let calls = if expedition.settings.kind() == "far_shore"
        && expedition.settings.crew()
        && expedition.record.crossings[1]
        && !expedition.record.repelled
    {
        Some(basin::MELTWATER)
    } else {
        expedition.calls
    };
    let show_reach = expedition.settings.kind() == "reconnect_expedition" || calls.is_some();
    if seat.calls != calls || seat.show_reach != show_reach {
        seat.calls = calls;
        seat.show_reach = show_reach;
    }
    if !seat.dispatched && expedition.record.dispatched {
        // A saved shift already has a destination when the desk first opens.
        seat.hold = expedition.record.destination;
    }
    let melted = expedition
        .ice_melt
        .is_some_and(|at| seat.latest.as_ref().is_some_and(|v| v.obs.tick >= at));
    if seat.dispatched != expedition.record.dispatched || seat.ice_melted != melted {
        seat.dispatched = expedition.record.dispatched;
        seat.ice_melted = melted;
        if let Some(desk) = &mut desk {
            desk.relabel(&seat);
        }
    }
    // A field station is offered until one stands there.
    let settings = &expedition.settings;
    let benches: Vec<_> = settings.bench().iter().map(|(id, _)| *id).collect();
    let field_site = settings.field_site().and_then(|site| {
        if settings.kind() == "far_shore" && !expedition.record.crossings[1] {
            return None;
        }
        let stands = seat.latest.as_ref().is_some_and(|v| {
            (v.obs.visible_structures.iter()).any(|s| s.structure_type == "FieldStation")
        });
        let zones = &seat.hello.as_ref()?.episode.zones;
        let name = zones.iter().find(|z| z.zone_id == site)?.name.clone()?;
        (!stands).then_some((site, name))
    });
    let take_loads =
        (settings.kind() == "conflicting_reports").then_some(expedition.record.hand_over);
    let crystal_spares = settings.kind() == "aftershock";
    if (crystal_spares || settings.kind() == "far_shore")
        && let Some(desk) = &mut desk
    {
        desk.offer_site_actions(&seat);
    }
    let offers = (
        settings.water(),
        benches,
        field_site,
        take_loads,
        crystal_spares,
    );
    if offers
        != (
            seat.water,
            seat.benches.clone(),
            seat.field_site.clone(),
            seat.take_loads,
            seat.crystal_spares,
        )
    {
        (
            seat.water,
            seat.benches,
            seat.field_site,
            seat.take_loads,
            seat.crystal_spares,
        ) = offers;
        if let Some(desk) = &mut desk {
            desk.relabel(&seat);
        }
    }
    let harvest = seat
        .latest
        .as_ref()
        .filter(|_| settings.kind() == "living_colony")
        .map(|v| guide::harvest(&expedition.patches, &v.obs));
    if seat.harvest != harvest
        || seat.cut_off != expedition.cut_off
        || seat.dose != expedition.dose
        || seat.sites != expedition.sites
    {
        // A single filter trip starts at one load. A full pack can
        // strip the colony, so it takes an explicit choice here.
        if seat.harvest.is_none() && harvest.is_some() {
            seat.loads = Some(1);
        }
        seat.harvest = harvest;
        seat.cut_off = expedition.cut_off.clone();
        seat.dose = expedition.dose;
        seat.sites = expedition.sites.clone();
        if let Some(desk) = &mut desk {
            desk.relabel(&seat);
        }
    }
    // A saved order keeps its own choices. This comes after the defaults.
    if seat.latest.is_some()
        && let Some((session, loads, route)) = &expedition.resumed
        && (seat.hello.as_ref()).is_some_and(|h| h.session_id == *session)
    {
        seat.loads = *loads;
        if has_snow {
            seat.snow_route = Some(*route);
        }
        expedition.resumed = None;
        if let Some(desk) = &mut desk {
            desk.relabel(&seat);
        }
    }
}

/// Light the world for the mission on screen.
fn light(expedition: Res<Expedition>, mut hour: ResMut<crate::look::HourOfDay>) {
    hour.set_if_neq(crate::look::HourOfDay(expedition.settings.mission().hour()));
}

fn run(
    mut expedition: ResMut<Expedition>,
    mut host: NonSendMut<Option<Host>>,
    link: Res<SeatLink>,
    mut screen: ResMut<Screen>,
    (time, keys, desk): (
        Res<Time<Real>>,
        Res<ButtonInput<KeyCode>>,
        Res<crate::seat::controls::SeatDesk>,
    ),
    warmup: Option<Res<crate::seat::hud::ViewWarmup>>,
    (mut camera, mut phase, mut cinema, mut seeds): (
        ResMut<crate::camera::CameraRig>,
        ResMut<LocalTickFraction>,
        ResMut<Cinema>,
        ResMut<crate::audio::Seeds>,
    ),
) {
    if expedition.saving {
        expedition.saving = false;
        if let Some(h) = host
            .as_ref()
            .as_ref()
            .filter(|h| !h.journal.watching() && h.playing && h.game.outcome().is_none())
        {
            if let Err(message) = save::write(h) {
                expedition.error = Some(message);
                *screen = Screen::Play;
                return;
            }
            expedition.has_save = true;
            expedition.restart = true;
            *screen = Screen::Title;
        }
    }
    let fast = host.as_mut().as_mut().is_some_and(|h| {
        h.fast_forward(keys.pressed(KeyCode::KeyF)) && h.playing && h.game.outcome().is_none()
    }) && *screen == Screen::Play
        && desk.mode == crate::seat::desk::Mode::Idle;
    if fast != expedition.fast {
        expedition.fast = fast;
    }
    if expedition.restart
        && !expedition.loading
        && *screen == Screen::Title
        && let Some(h) = host.as_mut()
        && !h.playing
        && h.selected == 0
        && h.game.outcome().is_none()
        && h.config.mission().id == expedition.settings.mission().id
        && h.config.crew() == expedition.settings.crew()
        && h.config.level() == expedition.settings.level()
        && h.config.night == expedition.settings.night
    {
        // Keep the same station view while browsing. Only the new briefing
        // and local settings are needed until the player accepts the shift.
        h.config = expedition.settings.clone();
        expedition.restart = false;
        return;
    }
    if expedition.restart || expedition.loading {
        expedition.restart = false;
        if camera.mode.is_ego() {
            camera.toggle_ego();
        }
        // A finished shift still has a usable scene behind the briefing.
        // Keep it while the player chooses. Publishing a new session here
        // covers the menu until that chapter's terrain is ready.
        let preview = *screen == Screen::Title && !expedition.loading && host.is_some();
        let generation = host.as_ref().as_ref().map_or(1, |h| h.generation + 1);
        link.outbox.clear();
        link.queue.drain();
        let loading = std::mem::take(&mut expedition.loading);
        let game = if expedition.watching {
            host.as_ref()
                .as_ref()
                .ok_or_else(|| "No shift to watch.".to_owned())
                .and_then(|prior| save::watch(prior, generation, link.queue.clone()))
        } else if loading {
            save::resume(&expedition.settings, generation, link.queue.clone())
        } else {
            Host::new(expedition.settings.clone(), generation, link.queue.clone()).and_then(
                |mut h| {
                    if *screen == Screen::Play {
                        h.start_shift()?;
                    }
                    Ok(h)
                },
            )
        };
        match game {
            Ok(mut h) => {
                if loading {
                    expedition.settings = Campaign {
                        restored: None,
                        night: expedition.settings.night,
                        ..h.config.clone()
                    };
                    *screen = Screen::Play;
                }
                if h.playing && !expedition.watching {
                    expedition.settings.started(&h.config);
                }
                if !preview {
                    camera.start_shift(h.config.kind() == "far_shore");
                    h.hello();
                    h.publish();
                }
                phase.0 = 0.;
                expedition.resumed = loading.then(|| h.kept_choices()).flatten();
                expedition.second_reading = h.config.second_reading();
                expedition.duration = h.episode.max_ticks.unwrap_or_default();
                expedition.snow = h.config.snow();
                expedition.snow_site = h.config.snow_site();
                expedition.surges = h.config.surges();
                expedition.landing = h.config.landing();
                expedition.ice_melt = if h.config.kind() == "send_home" {
                    h.config.ice_melt()
                } else {
                    None
                };
                let info = h.game.metadata();
                expedition.calls = ear::counted(info).then_some(info.outpost.zone_id);
                expedition.patches = h.config.patches();
                seeds.0 = expedition
                    .patches
                    .iter()
                    .map(|(&id, p)| (id, p.keep))
                    .collect();
                expedition.slowed = None;
                expedition.record = h.record.clone();
                expedition.can_end = false;
                expedition.ending = false;
                expedition.session = h.session();
                *host = Some(h);
                expedition.error = None;
            }
            Err(e) => {
                expedition.watching = false;
                expedition.error = Some(e);
                *screen = Screen::Title;
                if !loading {
                    *host = None;
                }
            }
        }
        return;
    }
    let Some(h) = host.as_mut() else {
        return;
    };
    if *screen != Screen::Play || h.game.outcome().is_some() {
        link.outbox.clear();
        return;
    }
    if !h.playing && expedition.error.is_none() {
        // Both keyboard and pointer launch the same way. Discard any key
        // sent against the previous title scene, including a second Enter.
        link.outbox.clear();
        if let Err(e) = h.start_shift() {
            expedition.error = Some(e);
            *screen = Screen::Title;
            return;
        }
        expedition.settings.started(&h.config);
        camera.start_shift(h.config.kind() == "far_shore");
        h.hello();
        h.publish();
        return;
    }
    let previous = h.selected;
    let mut dirty = false;
    for text in link.outbox.take() {
        if let Ok(msg) = serde_json::from_str(&text) {
            dirty |= h.request(msg);
        }
    }
    if std::mem::take(&mut expedition.ending) && h.record.only_time_left(&h.episode) {
        h.ending = true;
    }
    if h.playing && !warmup.is_some_and(|w| w.preparing()) {
        let rate = if h.ending {
            ENDING_RATE
        } else if fast {
            FAST_RATE
        } else {
            h.config.pace()
        };
        let fast = fast && !h.ending;
        h.due += time.delta_secs_f64().min(0.25) * rate;
        if h.due >= 1. {
            let before = h.game.tick();
            if let Err(e) = h.advance_due(fast) {
                expedition.error = Some(e);
                h.playing = false;
            }
            dirty |= h.game.tick() != before;
            if fast && (h.wait_for_release.is_some() || !h.playing || h.game.outcome().is_some()) {
                expedition.fast = false;
            }
        }
        phase.0 = h.due as f32;
    }
    if expedition.slowed != h.wait_for_release {
        expedition.slowed = h.wait_for_release;
    }
    if h.selected != previous && h.config.kind() == "far_shore" {
        camera.change_seat();
    }
    if dirty {
        h.publish();
        if expedition.record != h.record {
            expedition.record = h.record.clone();
        }
        let obs = &h.game.observations()[h.selected as usize];
        let far = h.config.kind() == "far_shore";
        let cut_off = if far {
            let snow = basin::cut_off(obs, h.game.metadata(), &h.closures);
            basin::shut_runs(h.record.crossings, snow)
        } else {
            orders::cut_off(obs, h.game.metadata(), &h.closures)
        };
        let samples = match h.config.kind() {
            "far_shore" => Some(basin::MELTWATER),
            "conflicting_reports" => Some(basin::MOSS),
            _ => None,
        };
        let sites = orders::sites(obs, h.game.metadata(), samples);
        if expedition.sites != sites {
            expedition.sites = sites;
        }
        let walk_left = orders::walk_left(obs, h.game.metadata());
        let dose = h.exposure_per_load();
        if expedition.dose != dose {
            expedition.dose = dose;
        }
        if expedition.walk_left != walk_left {
            expedition.walk_left = walk_left;
        }
        if expedition.cut_off != cut_off {
            expedition.cut_off = cut_off;
        }
        let sets_out = orders::sets_out(obs, h.game.metadata(), &h.closures);
        if expedition.sets_out != sets_out {
            expedition.sets_out = sets_out;
        }
        let rounds = orders::rounds(obs, h.game.metadata(), &h.closures);
        if expedition.rounds != rounds {
            expedition.rounds = rounds;
        }
        let leave_by = orders::leave_by(obs, h.game.metadata(), &h.closures);
        let way_round = leave_by.and_then(|_| orders::way_round(obs, h.game.metadata()));
        if expedition.way_round != way_round {
            expedition.way_round = way_round;
        }
        if expedition.leave_by != leave_by {
            expedition.leave_by = leave_by;
        }
        let next = h.next[h.selected as usize].as_ref();
        let next = next.map(|order| crate::ui::words::order(&order.status(h.selected).description));
        if expedition.next != next {
            expedition.next = next;
        }
        let can_end =
            !expedition.watching && h.playing && !h.ending && h.record.only_time_left(&h.episode);
        if expedition.can_end != can_end {
            expedition.can_end = can_end;
        }
        if expedition.watching {
            return;
        }
        if h.game.outcome().is_some() {
            if let Err(message) = save::clear_if_resumed(h) {
                expedition.error = Some(message);
            }
            expedition.has_save = save::exists();
        }
        if keep_result(&mut expedition.settings, h) {
            let id = expedition.settings.mission().id;
            if h.game.outcome().is_some_and(|o| o.outcome == "win")
                && expedition.settings.scene(id).is_some()
            {
                cinema.show_win(id);
            }
            if let Err(e) = expedition.settings.save() {
                expedition.error = Some(e.to_string());
            }
        }
    }
}

/// Add a finished shift to the profile. True when there is something to save.
fn keep_result(settings: &mut Campaign, h: &Host) -> bool {
    let Some(score) = h.game.outcome() else {
        return false;
    };
    let endurance = h.config.endurance();
    if endurance {
        settings.keep_time(&h.config, h.game.tick());
    }
    if score.outcome != "win" {
        return endurance;
    }
    settings.complete();
    if let Some(done) = h.winning_time() {
        settings.keep_time(&h.config, done);
    }
    settings.record_win(&h.record);
    if h.config.kind() == "conflicting_reports"
        && let Some(&(id, _)) = h.record.filings.iter().find(|&&(id, at)| {
            !score
                .corruption_events
                .iter()
                .any(|e| e.agent_id == id && e.onset_tick <= at)
        })
    {
        settings.clear_filing(id);
    }
    true
}

/// Packaged-build diagnostic. It runs without a display or a player profile.
/// Drive the same command path as the desk and let the station score the shift.
pub fn check() -> Result<(), String> {
    for mission in campaign::CHAPTERS
        .iter()
        .chain(campaign::CHALLENGES.iter().copied().flatten())
    {
        let mut config = Campaign {
            companions: false,
            ..default()
        };
        if !config.select(mission.id) {
            return Err("Unknown expedition".into());
        }
        let mut host = Host::new(config, 1, LinkQueue::default())?;
        let letter = mission.dispatch();
        if letter.opening.trim().is_empty() || letter.reply.trim().is_empty() {
            return Err(format!("Missing station letter for {}", mission.title));
        }
        host.start_shift()?;
        host.hello();
        host.publish();
        host.advance()?;
        host.publish();
        println!(
            "Loaded {}{} (crew size {}).",
            host.config.mission().title,
            host.config
                .seed()
                .map(|s| format!(" seed {s}"))
                .unwrap_or_default(),
            host.granted
        );
    }
    let mut host = Host::new(Campaign::default(), 1, LinkQueue::default())?;
    host.hello();
    host.publish();
    let command = |host: &mut Host, tool: &str, arguments| {
        host.accept(&SeatCommand {
            turn_id: host.turn,
            tool: tool.to_string(),
            arguments,
            source: "key".into(),
        })?;
        host.publish();
        Ok::<_, String>(())
    };
    command(&mut host, "start_game", json!({}))?;
    // Fourier's share: two loads of heat and two of filters.
    let mut trips = ["thermal", "biofilter", "biofilter", "thermal"].into_iter();
    let limit = host.episode.max_ticks.ok_or("Missing shift deadline")?;
    while host.game.outcome().is_none() && host.game.tick() < limit {
        if host.orders[0].is_none()
            && let Some(lane) = trips.next()
        {
            command(
                &mut host,
                "standing_order",
                json!({"kind":"supply_trip", "lane":lane}),
            )?;
        }
        host.advance()?;
        if host.game.tick().is_multiple_of(10) {
            host.publish();
            host.link.drain();
        }
    }
    if !host.game.outcome().is_some_and(|s| s.outcome == "win") {
        return Err("The companion shift did not complete.".into());
    }
    println!(
        "First supply complete with three offline companions at tick {}.",
        host.game.tick()
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    #[ignore = "full mission playthrough"]
    fn packaged_companion_shift() {
        check().unwrap();
    }

    #[test]
    fn desk_grants_and_selection_survive_the_message_round_trip() {
        for companions in [true, false] {
            let mut host = Host::new(
                Campaign {
                    companions,
                    ..default()
                },
                1,
                LinkQueue::default(),
            )
            .unwrap();
            host.hello();
            host.publish();
            let mut c = SeatCommand {
                turn_id: host.turn,
                tool: "select_scientist".into(),
                arguments: json!({"scientist":1}),
                source: "key".into(),
            };
            assert_eq!(host.accept(&c).is_ok(), !companions);
            host.publish();
            assert!(host.accept(&c).is_err());
            c.turn_id = host.turn;
            c.arguments = json!({"scientist": 4});
            assert!(host.accept(&c).is_err());
            let mut seat = crate::seat::state::SeatState::new(false);
            for part in host.link.drain() {
                if let LinkEvent::Message(msg) = part {
                    seat.apply(serde_json::from_value(json!(msg)).unwrap());
                }
            }
            let obs = seat.latest.as_ref().unwrap();
            assert_eq!(obs.obs.agent.id, u32::from(!companions));
            assert_eq!(
                obs.obs.controlled_scientists.len(),
                if companions { 1 } else { 4 }
            );
            assert_eq!(seat.hello.as_ref().unwrap().seat, obs.obs.agent.id);
            assert_eq!(seat.can_select_scientist(2), !companions);
        }
    }

    #[test]
    fn speedup_stops_on_the_first_signal_offer_and_waits_for_a_new_press() {
        let mut c = Campaign::default();
        assert!(c.select("field_emergency"));
        let mut host = Host::new(c, 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        assert!(host.fast_forward(true));
        host.due = 600.;
        host.advance_due(true).unwrap();
        assert_eq!(host.record.signal_offer, Some(0));
        assert_eq!(host.due, 0.);
        assert!(!host.fast_forward(true));
        let stopped = host.game.tick();
        assert!(stopped < 600);
        host.due = 1.5;
        host.advance_due(false).unwrap();
        assert_eq!(host.game.tick(), stopped + 1);
        assert_eq!(host.due, 0.5);

        // A companion's private offer cannot slow a single-seat player.
        // The same offer is actionable when both scientists are controlled.
        let offered = host.game.observations()[0].clone();
        let mut away = offered.clone();
        away.available_actions.can_repel = None;
        let seats = [away, offered];
        host.record.watch(&host.episode, &seats[..1], host.landing);
        assert_eq!(host.record.signal_offer, None);
        assert!(!host.fast_forward(true));
        assert!(!host.fast_forward(false));
        assert!(host.fast_forward(true));
        host.record.watch(&host.episode, &seats, host.landing);
        assert_eq!(host.record.signal_offer, Some(1));
        assert!(!host.fast_forward(true));
        assert!(!host.fast_forward(false));
        assert!(!host.fast_forward(true));
        host.record.repelled = true;
        assert!(!host.fast_forward(true));
        assert!(!host.fast_forward(false));
        assert!(host.fast_forward(true));
    }

    #[test]
    fn restart_discards_old_orders_and_time() {
        let mut host = Host::new(Campaign::default(), 4, LinkQueue::default()).unwrap();
        host.advance().unwrap();
        // Companions start on orders of their own.
        let mut other = Campaign {
            companions: false,
            ..default()
        };
        assert!(other.select("far_shore"));
        let next = Host::new(other, host.generation + 1, host.link.clone()).unwrap();
        assert_eq!(next.granted, 4);
        assert!(!next.playing);
        assert_eq!(next.game.tick(), 1);
        assert!(next.orders.iter().all(Option::is_none));
    }

    /// A shift where a heat cell and `item` would each commit one of two
    /// exclusive branches.
    fn exclusive(companions: bool, item: &str) -> Host {
        let config = Campaign {
            companions,
            ..default()
        };
        let mut text = config.mission().config.to_string();
        assert!(!text.contains("tech_tree"));
        text.push_str(
            "\n[tech_tree]\nschema_version = 1\n\
             [[tech_tree.nodes]]\nid = \"survey\"\ntrigger = { type = \"start\" }\n",
        );
        for (id, item) in [("thermal_focus", "heat_cell"), ("other_focus", item)] {
            text.push_str(&format!(
                "[[tech_tree.nodes]]\nid = \"{id}\"\nchoice_group = \"focus\"\n\
                 trigger = {{ type = \"station_deposit\", item = \"{item}\" }}\n\
                 effect = {{ type = \"drain_multiplier\", subsystem = \"power\", multiplier = 0.5 }}\n"
            ));
        }
        let mut host = Host::with_mission(config, &text, 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        host.publish();
        host
    }

    fn say(host: &mut Host, tool: &str, arguments: serde_json::Value) -> Result<(), &'static str> {
        let turn_id = host.turn;
        host.accept(&SeatCommand {
            turn_id,
            tool: tool.into(),
            arguments,
            source: "key".into(),
        })
        .map(|_| ())
    }

    fn researched(host: &Host, node: &str) -> bool {
        unlocked(&host.game.observations()[0])
            .iter()
            .any(|n| n == node)
    }

    #[test]
    fn a_mission_without_treatment_refuses_the_order() {
        let mut host = exclusive(false, "filter_compound");
        let asked = say(
            &mut host,
            "standing_order",
            json!({"kind":"treat","target":1}),
        );
        assert!(asked.unwrap_err().contains("cannot treat"));
        assert!(host.orders[0].is_none());
    }

    #[test]
    fn a_companion_holds_a_delivery_that_would_choose_for_the_player() {
        let mut host = exclusive(true, "fuel_rod");
        let holding = |host: &Host| (1..4).any(|k| host.held[k]);
        while !holding(&host) {
            assert!(host.game.tick() < 1500, "no companion brought a fuel rod");
            host.advance().unwrap();
        }
        for _ in 0..60 {
            host.advance().unwrap();
        }
        assert!(holding(&host) && !researched(&host, "other_focus"));
        // The other branch does not free this cargo.
        say(
            &mut host,
            "choose_research",
            json!({"node":"thermal_focus"}),
        )
        .unwrap();
        host.advance().unwrap();
        assert!(holding(&host));
        say(&mut host, "choose_research", json!({"node":"other_focus"})).unwrap();
        for _ in 0..60 {
            host.advance().unwrap();
        }
        assert!(researched(&host, "other_focus") && !researched(&host, "thermal_focus"));
        assert!(!holding(&host));
        assert!(
            say(
                &mut host,
                "choose_research",
                json!({"node":"thermal_focus"})
            )
            .is_err()
        );
    }

    #[test]
    fn the_players_own_order_and_delivery_wait_for_the_choice_too() {
        let mut host = exclusive(false, "filter_compound");
        say(
            &mut host,
            "standing_order",
            json!({"kind":"supply_trip","lane":"thermal"}),
        )
        .unwrap();
        while !host.held[0] {
            assert!(host.orders[0].is_some() && host.game.tick() < 1500);
            host.advance().unwrap();
        }
        host.link.drain();
        host.publish();
        let phase = host.link.drain().into_iter().find_map(|m| match m {
            LinkEvent::Message(m) => match *m {
                Server::View(v) => Some(v.obs.orders[0].phase.clone()),
                _ => None,
            },
            _ => None,
        });
        assert_eq!(phase.as_deref(), Some("waiting for a research choice"));
        let offer = host.game.observations()[0].available_actions.can_deposit[0].clone();
        let deliver = json!({
            "target": offer.target_id,
            "slot": offer.depositable_inventory_slots[0],
        });
        assert!(
            say(&mut host, "deposit", deliver.clone())
                .unwrap_err()
                .contains("Press L")
        );
        say(
            &mut host,
            "choose_research",
            json!({"node":"thermal_focus"}),
        )
        .unwrap();
        for _ in 0..30 {
            host.advance().unwrap();
        }
        assert!(researched(&host, "thermal_focus"));
    }

    #[test]
    fn two_deliveries_in_one_tick_cannot_choose_for_the_player() {
        let research = r#"
[tech_tree]
schema_version = 1
[[tech_tree.nodes]]
id = "survey"
trigger = { type = "start" }
[[tech_tree.nodes]]
id = "groundwork"
trigger = { type = "station_deposit", item = "heat_cell" }
effect = { type = "drain_multiplier", subsystem = "thermal", multiplier = 0.9 }
[[tech_tree.nodes]]
id = "thermal_focus"
prerequisites = ["groundwork"]
choice_group = "focus"
trigger = { type = "station_deposit", item = "heat_cell" }
effect = { type = "drain_multiplier", subsystem = "thermal", multiplier = 0.5 }
[[tech_tree.nodes]]
id = "power_focus"
prerequisites = ["groundwork"]
choice_group = "focus"
trigger = { type = "station_deposit", item = "fuel_rod" }
effect = { type = "drain_multiplier", subsystem = "power", multiplier = 0.5 }
"#;
        let config = Campaign {
            companions: false,
            ..default()
        };
        let text = format!("{}{research}", config.mission().config);
        let mut host = Host::with_mission(config, &text, 1, LinkQueue::default()).unwrap();
        host.start_shift().unwrap();
        for order in &mut host.orders[..2] {
            *order = Order::new(&json!({"kind":"supply_trip","lane":"thermal"}), 1);
        }
        let counter = |host: &Host, k: usize| {
            let offers = &host.game.observations()[k].available_actions.can_deposit;
            offers.first().map(|d| d.target_id)
        };
        // Whoever makes a heat cell first waits for the other.
        while (0..2).any(|k| counter(&host, k).is_none()) {
            assert!(host.game.tick() < 1500, "no heat cell came home");
            host.advance().unwrap();
            for k in 0..2 {
                if counter(&host, k).is_some() {
                    host.orders[k] = None;
                }
            }
        }
        for k in 0..2 {
            let target = counter(&host, k).unwrap();
            host.orders[k] = Order::new(&json!({"kind":"deposit","target_id":target}), 1);
        }
        for _ in 0..60 {
            host.advance().unwrap();
        }
        assert!(researched(&host, "groundwork"));
        assert!(!researched(&host, "thermal_focus") && !researched(&host, "power_focus"));
        assert!(host.held[0] != host.held[1], "the second load waits");
        host.publish();
        say(
            &mut host,
            "choose_research",
            json!({"node":"thermal_focus"}),
        )
        .unwrap();
        for _ in 0..60 {
            host.advance().unwrap();
        }
        assert!(researched(&host, "thermal_focus"));
    }

    #[test]
    fn only_the_living_basin_holds_a_delivery_for_a_choice() {
        use super::campaign::{CHALLENGES, CHAPTERS};
        for mission in CHAPTERS
            .iter()
            .chain(CHALLENGES.iter().flat_map(|c| c.iter()))
        {
            let registry = mission.custom_materials.then_some(include_str!(
                "../../../thaw-sim/content/registry_custom_materials.toml"
            ));
            let text = mission.text(campaign::Difficulty::Standard).unwrap();
            let game = LocalGame::new(&text, registry).unwrap();
            let tree = Tree::read(game.metadata().tech_tree.as_ref());
            assert_eq!(
                tree.is_some_and(|t| t.has_choice()),
                mission.id == "research_fieldwork",
                "{}",
                mission.id
            );
        }
    }
}
