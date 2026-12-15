//! Offline desktop game. The headless simulation owns a separate ECS world.
//! Only the selected controller's seat goes to the renderer.
mod basin;
mod campaign;
mod cinema;
mod commands;
mod crew;
mod guide;
mod menu;
mod orders;
#[cfg(test)]
mod proofs;
mod radio;
mod record;
mod save;
mod story;
mod view;

use crate::playback::LocalTickFraction;
use crate::seat::link::{LinkEvent, LinkQueue, SeatLink};
use crate::ui::screens::Screen;
use bevy::prelude::*;
use campaign::Campaign;
use cinema::Cinema;
pub use menu::{briefing, debrief_buttons, pause_buttons};
use orders::Order;
use serde_json::json;
use thaw_protocol::{SeatServerMessage as Server, *};
use thaw_sim::local::LocalGame;

#[derive(Resource)]
pub struct Expedition {
    pub settings: Campaign,
    pub restart: bool,
    pub saving: bool,
    pub loading: bool,
    pub has_save: bool,
    pub fast: bool,
    duration: u64,
    pub error: Option<String>,
    record: record::Record,
}

impl Expedition {
    pub(crate) fn goal_tick(&self, index: usize) -> Option<u64> {
        self.record.at.get(index).copied().flatten()
    }
}

struct Host {
    game: LocalGame,
    episode: SeatEpisode,
    config: Campaign,
    memory: view::Memory,
    selected: u32,
    granted: usize,
    orders: Vec<Option<Order>>,
    duties: Vec<crew::Duty>,
    // Original saves replay with their original routing and crew policy.
    classic: bool,
    pending: Vec<Option<Action>>,
    radios: Vec<radio::CompanionRadio>,
    playing: bool,
    wait_for_release: bool,
    generation: u64,
    seq: u64,
    turn: u64,
    due: f64,
    link: LinkQueue,
    journal: save::Journal,
    record: record::Record,
}

impl Host {
    fn new(config: Campaign, generation: u64, link: LinkQueue) -> Result<Self, String> {
        let mission = config.mission();
        let registry = (mission.id == "reconnect_expedition").then_some(include_str!(
            "../../../thaw-sim/content/registry_custom_materials.toml"
        ));
        let game = LocalGame::new(mission.config, registry)?;
        let episode = view::episode(game.metadata())?;
        let count = episode.agent_count as usize;
        let granted = if config.crew() { 1 } else { count };
        let mut orders = vec![None; count];
        if config.crew() {
            if count != 4 {
                return Err("This mission needs a four-scientist crew.".into());
            }
            if config.kind() != "far_shore" {
                for &(k, lane) in config.supply_roles() {
                    orders[k] = Order::new(&json!({"kind":"supply_trip","lane":lane}), game.tick());
                }
            }
            orders[3] = Order::new(&json!({"kind":"maintain"}), game.tick());
        }
        let mut memory = view::Memory::default();
        memory.remember(&game.observations()[..granted]);
        let mut record = record::Record::default();
        record.watch(&episode, &game.observations()[..granted]);
        Ok(Self {
            record,
            game,
            episode,
            config,
            memory,
            granted,
            selected: 0,
            orders,
            duties: vec![crew::Duty::default(); count],
            classic: false,
            pending: vec![None; count],
            radios: (0..count).map(|_| Default::default()).collect(),
            playing: false,
            wait_for_release: false,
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

    fn hello(&mut self) {
        let mut tools: Vec<_> = view::TOOLS
            .iter()
            .map(|name| SeatTool {
                name: (*name).into(),
                description: name.replace('_', " "),
                parameters: if *name == "send_message" {
                    json!({"type":"object","properties":{"kind":{"enum":["note"]}}})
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
            session_id: format!("local-{}", self.generation),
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
                messaging: true,
                wake_on_message: true,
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
                    name: ["Fourier", "Kepler", "Margulis", "Wegener"][agent_id as usize].into(),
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

    fn publish(&mut self) {
        let tick = self.game.tick();
        let orders = self.orders[..self.granted]
            .iter()
            .enumerate()
            .filter_map(|(k, o)| o.as_ref().map(|o| o.status(k as u32)))
            .collect();
        let obs = self.memory.project(
            &self.game.observations()[..self.granted],
            &self.episode,
            self.selected,
            orders,
        );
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
            let (summary, retry) = record::summary(
                &self.episode,
                &self.record,
                &met,
                self.config.kind(),
                self.config.pace() as f32,
            );
            self.send(Server::End(SeatEnd {
                seq: self.seq + 1,
                outcome: score.outcome.clone(),
                survival_ticks: Some(tick),
                // A seat has no need for the simulator's hidden event history.
                score: json!({
                    "coverage": mapped as f64 / self.episode.zones.len().max(1) as f64,
                    "objectives_met": score.scenario_results.iter().flatten().filter(|r| r.met).count(),
                    "objectives": met.len(),
                    "timeline": summary,
                    "retry": retry,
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
        let tools = if self.playing {
            view::TOOLS
        } else {
            &["start_game", "select_scientist"]
        };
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
                self.playing = true;
                Ok("started")
            }
            _ if !self.playing => Err("Start the mission first."),
            "standing_order" => {
                let mut order =
                    Order::new(&c.arguments, self.game.tick()).ok_or("Order unavailable.")?;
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
                }
                self.pending[k] = None;
                self.orders[k] = Some(order);
                Ok("assigned")
            }
            "cancel_order" => {
                self.cancel();
                Ok("cancelled")
            }
            _ => {
                let action = commands::action(
                    c,
                    self.selected,
                    &self.game.observations()[k],
                    self.game.metadata(),
                )
                .ok_or("That action is no longer available.")?;
                if self.pending[k].is_some() {
                    return Err("Previous command is still queued.");
                }
                if !matches!(action, Action::SendMessage { .. }) {
                    self.orders[k] = None;
                }
                self.pending[k] = Some(action);
                Ok("queued")
            }
        }
    }

    fn cancel(&mut self) {
        let k = self.selected as usize;
        self.pending[k] = Some(Action::Noop);
        self.orders[k] = None;
    }

    fn request(&mut self, cmd: SeatClientMessage) -> bool {
        match cmd {
            SeatClientMessage::Command(c) => match self.accept(&c) {
                Ok(status) => self.send(Server::Result(SeatResult {
                    seq: self.seq + 1,
                    turn_id: c.turn_id,
                    tool: c.tool,
                    arguments: c.arguments,
                    source: c.source,
                    content: json!({"status":status}).to_string(),
                    charge_ticks: Some(0),
                    decided_tick: Some(self.game.tick()),
                    land_tick: None,
                })),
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

    // Do not resume a held F automatically when the animal departs.
    fn fast_forward(&mut self, held: bool) -> bool {
        if !held {
            self.wait_for_release = false;
        } else if self.record.signal_offer.is_some() && !self.record.repelled {
            self.wait_for_release = true;
        }
        held && !self.wait_for_release
    }

    fn advance_due(&mut self, fast: bool) -> Result<(), String> {
        while self.due >= 1. && self.game.outcome().is_none() {
            self.advance()?;
            self.due -= 1.;
            if fast && !self.fast_forward(true) {
                // Publish the first tick with a response available. Do not
                // spend the rest of the accelerated frame on the next frame.
                self.due = 0.;
                break;
            }
        }
        Ok(())
    }

    fn advance(&mut self) -> Result<(), String> {
        let mut batch = Vec::new();
        for k in 0..self.orders.len() {
            if k >= self.granted && self.config.kind() == "far_shore" {
                self.pending[k] = basin::support(
                    k,
                    &self.game.observations()[k],
                    self.game.metadata(),
                    &mut self.orders[k],
                );
            } else if k >= self.granted && !self.classic {
                self.duties[k].plan(
                    k,
                    &self.config,
                    &self.game.observations()[k],
                    self.game.metadata(),
                    &mut self.orders[k],
                );
            }
            if let Some(action) = self.pending[k].take() {
                batch.push((k as u32, action));
            } else if let Some(order) = &mut self.orders[k] {
                if self.classic {
                    order.classic();
                }
                let result = order.step(&self.game.observations()[k], self.game.metadata());
                if order.finished() || result.is_err() {
                    self.orders[k] = None;
                }
                match result {
                    Ok(Some(a)) => batch.push((k as u32, a)),
                    Err(e) if k < self.granted => {
                        self.memory.events.push(format!("Order stopped: {e}"))
                    }
                    Err(_) if self.classic || self.duties[k].failed(self.game.tick()) => {
                        self.radios[k].order_stopped()
                    }
                    _ => {}
                }
            }
        }
        for k in self.granted..self.orders.len() {
            if let Some(report) = self.radios[k].report(k as u32, &self.game.observations()[k]) {
                batch.push((k as u32, report));
            }
        }
        self.game.step(batch)?;
        self.record
            .watch(&self.episode, &self.game.observations()[..self.granted]);
        self.memory
            .remember(&self.game.observations()[..self.granted]);
        Ok(())
    }
}

pub fn install(app: &mut App) -> SeatLink {
    let mut link = SeatLink::new("Nansen", LinkQueue::default());
    link.conn = crate::live::Conn::Open;
    link.status = "Local expedition".into();
    let settings = Campaign::load();
    app.insert_resource(Expedition {
        settings,
        restart: true,
        saving: false,
        loading: false,
        has_save: save::exists(),
        fast: false,
        duration: 0,
        error: None,
        record: default(),
    })
    .insert_resource(Screen::Title)
    .init_resource::<LocalTickFraction>()
    .insert_non_send(None::<Host>)
    .add_systems(Last, run)
    .add_plugins(cinema::FieldLog)
    .add_plugins(menu::Menu);
    link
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
    (mut camera, mut phase, mut cinema): (
        ResMut<crate::camera::CameraRig>,
        ResMut<LocalTickFraction>,
        ResMut<Cinema>,
    ),
) {
    if expedition.saving {
        expedition.saving = false;
        if let Some(h) = host
            .as_ref()
            .as_ref()
            .filter(|h| h.playing && h.game.outcome().is_none())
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
        let preview = *screen == Screen::Title
            && !expedition.loading
            && host.as_ref().as_ref().is_some_and(|h| !h.playing);
        let generation = host.as_ref().as_ref().map_or(1, |h| h.generation + 1);
        link.outbox.clear();
        link.queue.drain();
        let loading = std::mem::take(&mut expedition.loading);
        let game = if loading {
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
                    expedition.settings = h.config.clone();
                    *screen = Screen::Play;
                }
                // Building a local host is cheap. Keep the current 3D scene
                // alive while choosing a chapter or seed, and install the
                // selected map only once when the player presses Start.
                if !preview {
                    camera.start_shift(h.config.kind() == "far_shore");
                    h.hello();
                    h.publish();
                }
                phase.0 = 0.;
                expedition.duration = h.episode.max_ticks.unwrap_or_default();
                expedition.record = h.record.clone();
                *host = Some(h);
                expedition.error = None;
            }
            Err(e) => {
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
    if h.selected != previous && h.config.kind() == "far_shore" {
        camera.change_seat();
    }
    if h.playing && !warmup.is_some_and(|w| w.preparing()) {
        let rate = if fast { 360. } else { h.config.pace() };
        h.due += time.delta_secs_f64().min(0.25) * rate;
        if h.due >= 1. {
            let before = h.game.tick();
            if let Err(e) = h.advance_due(fast) {
                expedition.error = Some(e);
                h.playing = false;
            }
            dirty |= h.game.tick() != before;
            if fast && (h.wait_for_release || !h.playing || h.game.outcome().is_some()) {
                expedition.fast = false;
            }
        }
        phase.0 = h.due as f32;
    }
    if dirty {
        h.publish();
        if expedition.record != h.record {
            expedition.record = h.record.clone();
        }
        if h.game.outcome().is_some() {
            if let Err(message) = save::clear_if_resumed(h) {
                expedition.error = Some(message);
            }
            expedition.has_save = save::exists();
        }
        if h.game.outcome().is_some_and(|o| o.outcome == "win") {
            expedition.settings.complete();
            expedition.settings.record_win(&h.episode, &h.record);
            if expedition.settings.challenge.is_none() {
                cinema.show_win(expedition.settings.chapter);
            }
            if let Err(e) = expedition.settings.save() {
                expedition.error = Some(e.to_string());
            }
        }
    }
}

/// Packaged-build diagnostic. It runs without a display or a player profile.
/// Drive the same command path as the desk and let the station score the shift.
pub fn check() -> Result<(), String> {
    for mission in campaign::CHAPTERS
        .iter()
        .chain(campaign::CHALLENGES.iter().flatten())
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
    for (tool, arguments) in [
        ("start_game", json!({})),
        (
            "standing_order",
            json!({"kind":"supply_trip", "lane":"thermal"}),
        ),
    ] {
        host.accept(&SeatCommand {
            turn_id: host.turn,
            tool: tool.to_string(),
            arguments,
            source: "key".into(),
        })?;
        host.publish();
    }
    let limit = host.episode.max_ticks.ok_or("Missing shift deadline")?;
    while host.game.outcome().is_none() && host.game.tick() < limit {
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
        host.record.watch(&host.episode, &seats[..1]);
        assert_eq!(host.record.signal_offer, None);
        assert!(!host.fast_forward(true));
        assert!(!host.fast_forward(false));
        assert!(host.fast_forward(true));
        host.record.watch(&host.episode, &seats);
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
        let next = Host::new(
            Campaign {
                chapter: 3,
                ..default()
            },
            host.generation + 1,
            host.link.clone(),
        )
        .unwrap();
        assert_eq!(next.granted, 1);
        assert!(!next.playing);
        assert_eq!(next.game.tick(), 1);
        assert!(next.orders.iter().all(Option::is_none));
    }
}
