//! The seat's input state: what the person has open (a pick list, move
//! mode, the composer) and the one path by which a gesture leaves the seat.
//!
//! Keys, clicks on the action bar, clicks on the map and a test's script
//! all become `Intent`s, and `Desk::handle` turns them into seat messages.
//! A gesture sends at once, as in real-time strategy games (design section
//! 20, from the owner's playtest): there is no staged state and nothing
//! asks for confirmation. Only text entry ends with Enter: the composer,
//! the ticks of an explicit wait and a zone id typed in move mode. The last
//! call sent shows briefly over the action bar, and the call log (H) keeps
//! every call, so the exact tool call is visible without being a gate.
//! Nothing here reads Bevy, so the tests drive it directly.
//!
//! A command answers the open turn (`SeatState::answer`). Shift appends it
//! to the queue (`SeatState::queue_add`), and a plain command replaces the
//! queue: on an open turn it clears the queue and answers, and while the
//! world runs it becomes the next command (`SeatState::queue_replace`).
//! Waits never queue: the runner's queue holds commands only.

use thaw_protocol::seat::{SeatClientMessage, SeatHello, SeatInterrupt, SeatObservation};

use super::composer::{self, Composer, Context};
use super::input::{
    ActionKind, Call, DEFAULT_WAIT_TICKS, Gesture, Offer, all_tools, claim_options,
    deposit_options, gather_options, give_options, in_flight, process_options, release_options,
    repel_zone, route_options, store_options, take_options, turn_tools, way_to,
};
use super::state::{SeatState, SnowRoute};

/// On a supply order whose trail snow will shut before they get there.
pub const CAUGHT: &str = " (snow coming)";
/// The same where it's water.
pub const FLOODING: &str = " (water coming)";
/// What one supply trip makes, by lane.
const GOODS: [&str; 4] = ["Heat cell", "Fuel rod", "Filter", "Moon ice"];
/// On a supply order whose trail is shut now.
pub const SHUT: &str = " (trail shut)";
/// Ends the note on a supply order that says what it adds to the gauge.
pub const EXPOSED: &str = " exposure)";
/// Picks the list shows at most (keys 1 to 9).
pub const PICK_MAX: usize = 9;
/// Seconds the last sent call stays over the action bar.
pub const FLASH_S: f64 = 4.0;
/// Calls the call log keeps.
pub const CALL_LOG_KEEP: usize = 50;

/// An entry of a pick list.
#[derive(Debug, Clone, PartialEq)]
pub enum Choice {
    /// Send this gesture.
    Do(Gesture),
    /// Open this action (the composer, an explicit wait).
    Open(ActionKind),
    /// Write a message instead of picking a call.
    Compose,
    /// Explain why a visible seat action cannot be selected yet.
    Unavailable(String),
    /// Show another page of context actions.
    Page(usize),
    /// Change how many loads the repeating supply orders bring home a trip.
    Loads(Option<u32>),
    /// Change when supply orders load the transport.
    Hold(Option<u32>),
    Trail(SnowRoute),
}

#[derive(Debug, Clone, PartialEq, Default)]
pub enum Mode {
    #[default]
    Idle,
    /// Move mode: click a zone or a route, or type a zone id and Enter.
    Target,
    /// Choosing one of several options: those of one action (nodes,
    /// slots), or with no action the context actions where the scientist
    /// stands.
    Pick(Option<ActionKind>, Vec<(Choice, String)>),
    /// Typing the ticks of an explicit wait.
    Ticks,
    /// The message composer is open.
    Compose,
}

/// What a key, a click or a script step asks for.
#[derive(Debug, Clone, PartialEq)]
pub enum Intent {
    StartMission,
    Open(ActionKind),
    /// A click that chose no site while choosing where to go.
    Missed,
    QuickPing,
    PingPoint {
        x: f64,
        y: f64,
    },
    /// A choice from the pick list, from 1.
    Pick(usize),
    Digit(char),
    Backspace,
    /// Enter: ends text entry (the composer, typed ticks, a typed zone).
    Confirm,
    /// Esc: closes what is open.
    Cancel,
    /// A click on a zone (on the map or its edge marker).
    Zone(u32),
    /// A click on a route.
    Route(u32),
    /// A right click on a zone: a move, or on the scientist's own zone a
    /// gather (a right click on a resource in RTS games).
    RightZone(u32),
    /// A click on the seat's own scientist, or the zone it stands in: the
    /// context actions there.
    Here,
    /// The selected scientist's standing orders.
    Orders,
    /// Tab cycles the scientists granted to this controller.
    NextScientist,
    /// Select a scientist from a granted crew portrait.
    SelectScientist(u32),
    /// Cancel a queued command: X the newest (None; with Shift, the whole
    /// queue), a right click on a marker that one (from 0, the front).
    CancelQueued(Option<usize>),
    /// Shift+X: empty the queue.
    ClearQueue,
    /// A: the automatic wait after a command, on or off.
    AutoWait,
    /// I: cut a wait short (play mode arms only).
    Interrupt,
    /// H: the call log, open or closed.
    ToggleLog,
    /// A key for the composer.
    Composer(composer::Key),
}

/// How a call left the seat.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum How {
    /// It answered the open turn.
    Sent,
    /// It joined the queue (Shift).
    Queued,
    /// A plain command while the world runs: it replaced the queue and is
    /// the next command.
    Next,
}

impl How {
    pub fn word(self) -> &'static str {
        match self {
            How::Sent => "Sent",
            How::Queued => "Queued",
            How::Next => "Next up",
        }
    }
}

/// One call that left the seat, for the tests, the flash and the call log.
#[derive(Debug, Clone, PartialEq)]
pub struct Sent {
    pub call: Call,
    pub how: How,
    pub source: String,
    /// The tick of the newest view when it was sent.
    pub tick: Option<u64>,
    /// When it was sent, in the `Env::now` clock.
    pub at: f64,
    /// The way and the ETA of a move.
    pub detail: String,
}

#[cfg(test)]
impl Sent {
    /// Whether it went to the queue rather than answering a turn.
    pub fn queued(&self) -> bool {
        self.how != How::Sent
    }
}

#[derive(Debug, Clone, Default)]
pub struct Desk {
    pub mode: Mode,
    /// The context picker is showing standing orders instead of all actions.
    pub orders_open: bool,
    /// The map target under the cursor.
    pub hover: Option<Gesture>,
    /// The cursor is over the seat's own scientist or zone.
    pub hover_here: bool,
    /// The explicit wait's ticks as typed.
    pub ticks: String,
    /// A zone id typed in move mode.
    pub zone_entry: String,
    pub composer: Option<Composer>,
    /// The last refusal or note, for the panel.
    pub notice: Option<String>,
    /// Every call that left the seat, newest last.
    pub sent: Vec<Sent>,
    /// The call log is open.
    pub log_open: bool,
    /// The map takes no clicks (first person): destinations are typed.
    pub map_off: bool,
}

/// What `handle` reads besides the seat state.
pub struct Env<'a> {
    /// The movement speed the rules state.
    pub speed: Option<f64>,
    /// Whether a route is open as the seat last saw it.
    pub route_open: &'a dyn Fn(u32) -> bool,
    /// Shift is held: append to the queue.
    pub shift: bool,
    /// The intent came from a key (else a click).
    pub key: bool,
    /// Seconds on a clock that only moves forward, for the flash.
    pub now: f64,
}

/// Where a gesture goes.
enum Route {
    /// Answer the open turn, after clearing the queue when it holds any.
    Answer {
        clear: bool,
    },
    Append,
    Replace,
}

/// Equal loads are the same choice. Offer it once.
fn once(mut options: Vec<(Gesture, String)>) -> Vec<(Gesture, String)> {
    let mut seen = std::collections::BTreeSet::new();
    options.retain(|(_, label)| seen.insert(label.clone()));
    options
}

impl Desk {
    pub fn new() -> Self {
        Desk {
            ticks: DEFAULT_WAIT_TICKS.to_string(),
            ..Default::default()
        }
    }

    fn note(&mut self, text: impl Into<String>) {
        self.notice = Some(text.into());
    }

    /// Bring an open orders list up to date without moving any of its keys.
    #[cfg(any(feature = "expedition", test))]
    pub fn relabel(&mut self, seat: &SeatState) {
        let (Mode::Pick(None, shown), true, Some(hello)) =
            (&mut self.mode, self.orders_open, seat.hello.as_ref())
        else {
            return;
        };
        update_ice_orders(seat, shown);
        for (choice, label) in (0..2).flat_map(|page| orders_options(seat, hello, page)) {
            if let Some(old) = shown.iter_mut().find(|(c, _)| *c == choice) {
                old.1 = label;
            }
        }
    }

    /// A key pressed before the load is ready must not leave a refusal
    /// on screen after the same action has become available.
    #[cfg(any(feature = "expedition", test))]
    pub fn refresh_cargo_notice(&mut self, seat: &SeatState) {
        use super::input::{EMPTY_PACK, NO_DELIVERY, NO_HANDOFF, give_reason};
        let obs = seat.latest.as_ref().map(|v| &v.obs);
        match self.notice.as_deref() {
            Some(NO_DELIVERY) if !deposit_options(obs).is_empty() => self.notice = None,
            Some(EMPTY_PACK | NO_HANDOFF) if !give_options(obs).is_empty() => self.notice = None,
            Some(EMPTY_PACK) if give_reason(obs) != EMPTY_PACK => self.notice = None,
            _ => {}
        }
    }

    /// A scientist may reach a crossing or a damaged relay with Actions
    /// already open. Add the new choice without moving any existing key.
    #[cfg(any(feature = "expedition", test))]
    pub fn offer_site_actions(&mut self, seat: &SeatState) {
        let (Mode::Pick(None, shown), false, Some(hello), Some(view)) = (
            &mut self.mode,
            self.orders_open,
            seat.hello.as_ref(),
            seat.latest.as_ref(),
        ) else {
            return;
        };
        let offers = &view.obs.available_actions;
        let missing = |action| {
            let target = Choice::Do(action);
            !shown.iter().any(|(c, _)| *c == target)
        };
        if shown.len() >= PICK_MAX
            || shown.iter().any(|(c, _)| matches!(c, Choice::Page(_)))
            || !(offers
                .can_interact
                .iter()
                .any(|c| c.available && missing(Gesture::Interact(c.interaction_id)))
                || offers
                    .can_repair
                    .iter()
                    .any(|r| missing(Gesture::Repair(r.structure_id))))
        {
            return;
        }
        for (choice, label) in context_options(seat, hello, 0) {
            if matches!(
                choice,
                Choice::Do(Gesture::Interact(_) | Gesture::Repair(_))
            ) && !shown.iter().any(|(c, _)| *c == choice)
            {
                shown.push((choice, label));
                if shown.len() == PICK_MAX {
                    break;
                }
            }
        }
    }

    /// Tell the running supply order how many loads to bring from now on.
    fn tell_loads(
        &mut self,
        lane: &str,
        seat: &mut SeatState,
        hello: &SeatHello,
        env: &Env,
    ) -> Vec<SeatClientMessage> {
        let mut arguments = serde_json::json!({
            "kind": "supply_trip", "lane": lane, "repeat": true, "fill": true, "adjust": true
        });
        if let Some(loads) = seat.loads {
            arguments["loads"] = loads.into();
        }
        if let Some(over) = seat.hold {
            arguments["hold_above"] = over.into();
        }
        if let Some(route) = seat.snow_route {
            route.apply(&mut arguments);
        }
        let tool = "standing_order".into();
        let sent = self.send(Gesture::Controller { tool, arguments }, seat, hello, env);
        if !sent.is_empty() {
            // The list shows the new count. It isn't a new order.
            self.sent.pop();
        }
        sent
    }

    /// Take one intent. Returns the messages to send, in order.
    pub fn handle(
        &mut self,
        intent: Intent,
        seat: &mut SeatState,
        env: &Env,
    ) -> Vec<SeatClientMessage> {
        let Some(hello) = seat.hello.clone() else {
            return Vec::new();
        };
        match intent {
            Intent::QuickPing => {
                let cx = context(&hello, seat.latest.as_ref().map(|v| &v.obs), env);
                let Some(mut c) = Composer::open(&cx) else {
                    return Vec::new();
                };
                let Some(kind) = c.kinds.iter().position(|k| k == "ping") else {
                    self.note("pings are not offered on this mission");
                    return Vec::new();
                };
                self.close();
                c.kind = kind;
                c.prefill(&cx);
                c.field = c
                    .fields()
                    .iter()
                    .position(|f| *f == composer::Field::Ping)
                    .unwrap_or(0);
                self.composer = Some(c);
                self.mode = Mode::Compose;
                Vec::new()
            }
            Intent::PingPoint { x, y } => {
                if self.mode != Mode::Compose
                    || self
                        .composer
                        .as_ref()
                        .is_none_or(|c| c.kind_name() != "ping")
                {
                    return Vec::new();
                }
                let zone = seat
                    .latest
                    .as_ref()
                    .and_then(|v| composer::point_zone(&hello, &v.obs, x, y));
                if let Some(c) = &mut self.composer
                    && let Some(index) = zone.and_then(|z| c.zones.iter().position(|id| *id == z))
                {
                    c.zone = index;
                    c.point = Some((x, y));
                    self.notice = None;
                } else {
                    self.note("choose ground in a currently visible place");
                }
                Vec::new()
            }
            Intent::StartMission => self.send(
                Gesture::Controller {
                    tool: "start_game".into(),
                    arguments: serde_json::json!({}),
                },
                seat,
                &hello,
                env,
            ),
            Intent::Open(kind) => self.open(kind, seat, &hello, env),
            Intent::Missed => {
                if self.mode == Mode::Target {
                    self.note("click a site name");
                }
                Vec::new()
            }
            Intent::Pick(i) => {
                let chosen = match &mut self.mode {
                    Mode::Pick(_, options) => {
                        // A running order may have emptied the pack while this menu was open.
                        if self.orders_open && seat.ice_melted {
                            update_ice_orders(seat, options);
                        }
                        options.get(i.wrapping_sub(1)).cloned()
                    }
                    _ => None,
                };
                match chosen {
                    Some((Choice::Do(g), _)) => self.send(g, seat, &hello, env),
                    Some((Choice::Open(k), _)) => {
                        self.close();
                        self.open(k, seat, &hello, env)
                    }
                    Some((Choice::Compose, _)) => {
                        self.close();
                        self.compose(seat, &hello, env)
                    }
                    Some((Choice::Unavailable(reason), _)) => {
                        self.note(reason);
                        Vec::new()
                    }
                    Some((set @ (Choice::Loads(_) | Choice::Hold(_) | Choice::Trail(_)), _)) => {
                        let was = (seat.loads, seat.hold, seat.snow_route);
                        match set {
                            Choice::Hold(over) => seat.hold = over,
                            Choice::Trail(route) => seat.snow_route = Some(route),
                            Choice::Loads(loads) => seat.loads = loads,
                            _ => {}
                        }
                        // Stay on the page that holds it. Read it before the
                        // command goes: that uses up the turn.
                        let shown = |options: &Vec<(Choice, String)>| {
                            options.iter().any(|(c, _)| matches!(c, Choice::Loads(_)))
                        };
                        let options = (0..2)
                            .map(|page| orders_options(seat, &hello, page))
                            .find(shown);
                        // After dispatch the companions can change destinations
                        // even while Fourier is between orders.
                        let supply = supplying(seat, &hello).or_else(|| {
                            (seat.dispatched && matches!(set, Choice::Hold(_))).then_some("thermal")
                        });
                        let Some(lane) = supply else {
                            self.mode = Mode::Pick(None, options.unwrap_or_default());
                            return Vec::new();
                        };
                        let sent = self.tell_loads(lane, seat, &hello, env);
                        if sent.is_empty() {
                            (seat.loads, seat.hold, seat.snow_route) = was;
                        } else {
                            self.mode = Mode::Pick(None, options.unwrap_or_default());
                        }
                        sent
                    }
                    Some((Choice::Page(page), _)) => {
                        self.mode = Mode::Pick(
                            None,
                            if self.orders_open {
                                orders_options(seat, &hello, page)
                            } else {
                                context_options(seat, &hello, page)
                            },
                        );
                        Vec::new()
                    }
                    None => Vec::new(),
                }
            }
            Intent::Digit(c) => {
                match &self.mode {
                    Mode::Ticks if self.ticks.len() < 4 => self.ticks.push(c),
                    Mode::Target if self.zone_entry.len() < 4 => {
                        self.zone_entry.push(c);
                        if let Ok(z) = self.zone_entry.parse::<u32>() {
                            self.hover = Some(Gesture::MoveZone(z));
                        }
                    }
                    Mode::Pick(..) => {
                        if let Some(d) = c.to_digit(10) {
                            return self.handle(Intent::Pick(d as usize), seat, env);
                        }
                    }
                    _ => {}
                }
                Vec::new()
            }
            Intent::Backspace => {
                match self.mode {
                    Mode::Ticks => {
                        self.ticks.pop();
                    }
                    Mode::Target => {
                        self.zone_entry.pop();
                    }
                    _ => {}
                }
                Vec::new()
            }
            Intent::Confirm => self.enter(seat, &hello, env),
            Intent::Cancel => {
                if self.mode == Mode::Idle {
                    self.notice = None;
                    self.log_open = false;
                }
                self.close();
                Vec::new()
            }
            Intent::Zone(z) => match self.mode {
                Mode::Compose => Vec::new(),
                // Your own zone: what can be done there. Move mode moves.
                Mode::Idle | Mode::Pick(..) | Mode::Ticks if Some(z) == here(seat) => {
                    self.context(seat, &hello, false)
                }
                _ => self.send(Gesture::MoveZone(z), seat, &hello, env),
            },
            Intent::Route(r) => {
                if self.mode == Mode::Compose {
                    return Vec::new();
                }
                self.send(Gesture::MoveRoute(r), seat, &hello, env)
            }
            Intent::RightZone(z) => {
                if self.mode == Mode::Compose {
                    return Vec::new();
                }
                if Some(z) == here(seat) {
                    self.close();
                    return self.open(ActionKind::Gather, seat, &hello, env);
                }
                self.send(Gesture::MoveZone(z), seat, &hello, env)
            }
            Intent::NextScientist => {
                let Some(controller) = &hello.controller else {
                    return Vec::new();
                };
                let crew = &controller.scientists;
                if crew.is_empty() {
                    return Vec::new();
                }
                let index = crew.iter().position(|k| *k == hello.seat).unwrap_or(0);
                let next = if env.shift {
                    (index + crew.len() - 1) % crew.len()
                } else {
                    (index + 1) % crew.len()
                };
                self.handle(Intent::SelectScientist(crew[next]), seat, env)
            }
            Intent::SelectScientist(scientist) => {
                if !seat.can_select_scientist(scientist) {
                    return Vec::new();
                }
                self.send(
                    Gesture::Controller {
                        tool: "select_scientist".into(),
                        arguments: serde_json::json!({"scientist": scientist}),
                    },
                    seat,
                    &hello,
                    env,
                )
            }
            Intent::Here => {
                if self.mode == Mode::Compose {
                    return Vec::new();
                }
                self.context(seat, &hello, false)
            }
            Intent::Orders => {
                if self.mode == Mode::Compose {
                    return Vec::new();
                }
                self.context(seat, &hello, true)
            }
            Intent::CancelQueued(None) if env.shift => self.handle(Intent::ClearQueue, seat, env),
            Intent::CancelQueued(which) => {
                if seat.queue_max() == 0 {
                    self.note("this arm has no command queue");
                    return Vec::new();
                }
                let Some(last) = seat.queue.len().checked_sub(1) else {
                    self.note("nothing is queued");
                    return Vec::new();
                };
                let index = which.unwrap_or(last);
                let call = seat
                    .queue
                    .get(index)
                    .map(|q| format!("{} {}", q.tool, q.arguments));
                match seat.queue_remove(index) {
                    Ok(msg) => {
                        self.note(format!("cancelled {}", call.unwrap_or_default()));
                        vec![msg]
                    }
                    Err(e) => {
                        self.note(e.words());
                        Vec::new()
                    }
                }
            }
            Intent::ClearQueue => {
                let out: Vec<_> = seat.queue_clear().into_iter().collect();
                if !out.is_empty() {
                    self.note("queue cleared");
                }
                out
            }
            Intent::AutoWait => {
                let on = seat.auto_wait.unwrap_or(hello.arm.auto_wait_default);
                seat.set_auto_wait(!on).into_iter().collect()
            }
            Intent::Interrupt => {
                if !hello.arm.interrupts {
                    self.note("interrupts are off in this arm");
                    Vec::new()
                } else if seat.read_only {
                    Vec::new()
                } else {
                    vec![SeatClientMessage::Interrupt(SeatInterrupt {})]
                }
            }
            Intent::ToggleLog => {
                self.log_open = !self.log_open;
                Vec::new()
            }
            Intent::Composer(key) => {
                let obs = seat.latest.as_ref().map(|v| &v.obs);
                if let Some(c) = &mut self.composer {
                    let cx = context(&hello, obs, env);
                    c.key(key, &cx);
                }
                Vec::new()
            }
        }
    }

    pub(super) fn close(&mut self) {
        self.mode = Mode::Idle;
        self.composer = None;
        self.zone_entry.clear();
        self.hover = None;
    }

    fn open(
        &mut self,
        kind: ActionKind,
        seat: &mut SeatState,
        hello: &SeatHello,
        env: &Env,
    ) -> Vec<SeatClientMessage> {
        let obs = seat.latest.as_ref().map(|v| v.obs.clone());
        let obs = obs.as_ref();
        match kind {
            ActionKind::WaitDone => self.send(Gesture::WaitDone, seat, hello, env),
            ActionKind::WaitMessage => self.send(Gesture::WaitMessage, seat, hello, env),
            ActionKind::Repel => match obs.and_then(|o| repel_zone(&o.available_actions)) {
                Some(z) => self.send(Gesture::Repel(z), seat, hello, env),
                None => {
                    self.note("no leviathan here to repel");
                    Vec::new()
                }
            },
            ActionKind::Move => {
                let was = self.mode == Mode::Target;
                self.close();
                // An earlier refusal says nothing about where to go.
                self.notice = None;
                if !was {
                    self.mode = Mode::Target;
                }
                Vec::new()
            }
            ActionKind::WaitTicks => {
                let was = self.mode == Mode::Ticks;
                self.close();
                if !was {
                    self.ticks = DEFAULT_WAIT_TICKS.to_string();
                    self.mode = Mode::Ticks;
                }
                Vec::new()
            }
            ActionKind::Message => {
                if !hello.arm.messaging && hello.episode.agent_count == 1 {
                    self.note("You're the only scientist on this shift.");
                    return Vec::new();
                }
                if self.mode == Mode::Compose
                    || matches!(self.mode, Mode::Pick(Some(ActionKind::Message), _))
                {
                    self.close();
                    return Vec::new();
                }
                if let Some(zone) = seat.calls {
                    self.close();
                    self.mode = Mode::Pick(Some(kind), call_options(seat, hello, zone));
                    return Vec::new();
                }
                self.compose(seat, hello, env)
            }
            ActionKind::Note => {
                if self.mode == Mode::Compose {
                    self.close();
                    return Vec::new();
                }
                let tools = match seat.open_turn() {
                    Some(turn) => turn.tools.clone(),
                    None => all_tools(&hello.tools),
                };
                let offer = Offer {
                    tools: &tools,
                    obs,
                    arm: &hello.arm,
                };
                if let Err(e) = offer.kind(ActionKind::Note) {
                    self.note(e.words());
                    return Vec::new();
                }
                let cx = context(hello, obs, env);
                match Composer::board(&cx) {
                    Some(c) => {
                        self.close();
                        self.composer = Some(c);
                        self.mode = Mode::Compose;
                    }
                    None => self.note("no team note can be left here"),
                }
                Vec::new()
            }
            ActionKind::Gather
            | ActionKind::Process
            | ActionKind::Deposit
            | ActionKind::Store
            | ActionKind::Take
            | ActionKind::Give
            | ActionKind::Claim
            | ActionKind::Release
            | ActionKind::ShareRoute => {
                let options = match kind {
                    ActionKind::Gather => gather_options(obs),
                    ActionKind::Process => once(process_options(obs)),
                    ActionKind::Store => store_options(obs),
                    ActionKind::Take => take_options(obs),
                    ActionKind::Give => give_options(obs),
                    ActionKind::Claim => claim_options(obs),
                    ActionKind::Release => release_options(obs),
                    ActionKind::ShareRoute => route_options(obs, &hello.episode),
                    _ => once(deposit_options(obs)),
                };
                // A hand-over, a claim, a release and a shared route name
                // someone or something else: the picker always shows the
                // target before anything is sent, even with one choice.
                let always_pick = matches!(
                    kind,
                    ActionKind::Give
                        | ActionKind::Claim
                        | ActionKind::Release
                        | ActionKind::ShareRoute
                );
                match options.len() {
                    0 => {
                        let why = match kind {
                            ActionKind::Gather => "no node to gather here",
                            ActionKind::Process => "nothing to process here",
                            ActionKind::Store => "nothing to store here",
                            ActionKind::Take => "nothing to take here",
                            ActionKind::Give => super::input::give_reason(obs),
                            ActionKind::Claim => "no open team note to claim",
                            ActionKind::Release => "you hold no claimed note",
                            ActionKind::ShareRoute => "no route in view to share",
                            _ => super::input::NO_DELIVERY,
                        };
                        self.note(why);
                        Vec::new()
                    }
                    1 if !always_pick => {
                        let g = options[0].0.clone();
                        self.send(g, seat, hello, env)
                    }
                    _ => {
                        let was = matches!(&self.mode, Mode::Pick(Some(k), _) if *k == kind);
                        self.close();
                        if !was {
                            let mut options: Vec<(Choice, String)> = options
                                .into_iter()
                                .map(|(g, label)| (Choice::Do(g), label))
                                .collect();
                            options.truncate(PICK_MAX);
                            self.mode = Mode::Pick(Some(kind), options);
                        }
                        Vec::new()
                    }
                }
            }
        }
    }

    fn compose(
        &mut self,
        seat: &SeatState,
        hello: &SeatHello,
        env: &Env,
    ) -> Vec<SeatClientMessage> {
        let cx = context(hello, seat.latest.as_ref().map(|v| &v.obs), env);
        match Composer::open(&cx) {
            Some(c) => {
                self.close();
                self.composer = Some(c);
                self.mode = Mode::Compose;
            }
            None => self.note("this seat has no message kinds"),
        }
        Vec::new()
    }

    /// The context actions where the scientist stands, as a pick list.
    fn context(
        &mut self,
        seat: &SeatState,
        hello: &SeatHello,
        orders: bool,
    ) -> Vec<SeatClientMessage> {
        if matches!(self.mode, Mode::Pick(None, _)) && self.orders_open == orders {
            self.close();
            return Vec::new();
        }
        let options = if orders {
            orders_options(seat, hello, 0)
        } else {
            context_options(seat, hello, 0)
        };
        if options.is_empty() {
            self.note(if seat.open_turn().is_some() {
                "nothing to do here now"
            } else {
                "no turn is open"
            });
            return Vec::new();
        }
        self.close();
        self.orders_open = orders;
        self.mode = Mode::Pick(None, options);
        Vec::new()
    }

    /// Enter: the end of text entry sends what was typed.
    fn enter(
        &mut self,
        seat: &mut SeatState,
        hello: &SeatHello,
        env: &Env,
    ) -> Vec<SeatClientMessage> {
        let g = match &self.mode {
            Mode::Idle
                if hello.controller.is_some()
                    && turn_tools(seat.open_turn())
                        .iter()
                        .any(|tool| tool == "start_game") =>
            {
                Gesture::Controller {
                    tool: "start_game".into(),
                    arguments: serde_json::json!({}),
                }
            }
            Mode::Ticks => match self.ticks.parse::<u32>() {
                Ok(n) if n > 0 => Gesture::WaitTicks(n),
                _ => {
                    self.note("type the ticks to wait, 1 to 1000");
                    return Vec::new();
                }
            },
            Mode::Target => match self.zone_entry.parse::<u32>() {
                Ok(z) => Gesture::MoveZone(z),
                Err(_) => {
                    self.note(if self.map_off {
                        "type a zone id"
                    } else {
                        "click a zone or a route, or type a zone id"
                    });
                    return Vec::new();
                }
            },
            Mode::Compose => {
                let Some(c) = self.composer.as_ref() else {
                    return Vec::new();
                };
                let problems =
                    c.current_problems(&context(hello, seat.latest.as_ref().map(|v| &v.obs), env));
                if !problems.is_empty() {
                    self.note(problems.join("; "));
                    return Vec::new();
                }
                if c.board.is_some() {
                    Gesture::SetMarker(c.note.clone())
                } else {
                    Gesture::Send(c.arguments())
                }
            }
            _ => return Vec::new(),
        };
        self.send(g, seat, hello, env)
    }

    /// Send a gesture now: answer the turn, append to the queue or replace
    /// it (design section 20.2), or say why not.
    fn send(
        &mut self,
        g: Gesture,
        seat: &mut SeatState,
        hello: &SeatHello,
        env: &Env,
    ) -> Vec<SeatClientMessage> {
        if seat.read_only {
            self.note("watching: this view sends no commands");
            return Vec::new();
        }
        if seat.end.is_some() {
            self.note("the episode is over");
            return Vec::new();
        }
        let call = g.call();
        let source = g.source(env.key);
        let turn = seat.open_turn().cloned();
        let obs = seat.latest.as_ref().map(|v| v.obs.clone());
        let obs = obs.as_ref();
        let route = match (turn.is_some(), env.shift) {
            // A plain command replaces the queue; a wait keeps it, since
            // waiting is how the queue gets to run.
            (true, false) => Route::Answer {
                clear: !seat.queue.is_empty()
                    && super::state::COMMAND_TOOLS.contains(&call.tool.as_str()),
            },
            // The head of a queue that starts at once.
            (true, true) if seat.queue.is_empty() && !in_flight(obs) => {
                Route::Answer { clear: false }
            }
            (_, true) => Route::Append,
            (false, false) => Route::Replace,
        };
        // A command bound for the queue lands later: check only that the
        // seat has the tool and the arm the entry. One answering the turn
        // must be offered now.
        let check = match route {
            Route::Answer { .. } => {
                let tools = turn_tools(turn.as_ref());
                Offer {
                    tools: &tools,
                    obs,
                    arm: &hello.arm,
                }
                .gesture(&g, &hello.episode)
            }
            Route::Append | Route::Replace => {
                let tools = all_tools(&hello.tools);
                match (Offer {
                    tools: &tools,
                    obs: None,
                    arm: &hello.arm,
                })
                .gesture(&g, &hello.episode)
                {
                    Err(e @ (super::input::Off::Unoffered(_) | super::input::Off::OutsideArm)) => {
                        Err(e)
                    }
                    _ => Ok(()),
                }
            }
        };
        if let Err(e) = check {
            self.note(e.words());
            return Vec::new();
        }
        let arguments = call.arguments.clone();
        let (how, result) = match route {
            Route::Answer { clear } => {
                let id = turn.map(|t| t.turn_id).unwrap_or_default();
                match seat.answer(id, &call.tool, arguments, source) {
                    Ok(cmd) => {
                        let mut out: Vec<SeatClientMessage> = Vec::new();
                        if clear {
                            // First, so the runner cannot release the old
                            // queue's front after this command lands.
                            out.extend(seat.queue_clear());
                        }
                        out.push(cmd);
                        (How::Sent, Ok(out))
                    }
                    Err(e) => (How::Sent, Err(e.words())),
                }
            }
            Route::Append => {
                let r = seat.queue_add(&call.tool, arguments, source).map_err(|e| {
                    if turn.is_none() {
                        format!("no turn is open, and {}", e.words())
                    } else {
                        e.words()
                    }
                });
                (How::Queued, r.map(|m| vec![m]))
            }
            Route::Replace => {
                let r = seat
                    .queue_replace(&call.tool, arguments, source)
                    .map_err(|e| match e {
                        super::state::QueueError::Off
                        | super::state::QueueError::NotACommand(_) => "no turn is open".to_string(),
                        other => other.words(),
                    });
                (How::Next, r.map(|m| vec![m]))
            }
        };
        match result {
            Ok(out) => {
                let recipe_selection = g.recipe_selection();
                let detail = match (obs, how) {
                    (Some(o), How::Sent) => recipe_selection
                        .unwrap_or_else(|| move_words(&g, hello, o, env).unwrap_or_default()),
                    (_, How::Queued) => recipe_selection
                        .map(|selection| format!("{selection}; added to the queue"))
                        .unwrap_or_else(|| "added to the queue".into()),
                    (_, How::Next) => {
                        recipe_selection
                            .map(|selection| {
                                format!("{selection}; it replaces the queue and runs when the current action is done")
                            })
                            .unwrap_or_else(|| {
                                "it replaces the queue and runs when the current action is done".into()
                            })
                    }
                    _ => String::new(),
                };
                self.sent.push(Sent {
                    call,
                    how,
                    source: source.to_string(),
                    tick: seat.view_tick,
                    at: env.now,
                    detail,
                });
                let excess = self.sent.len().saturating_sub(CALL_LOG_KEEP);
                self.sent.drain(..excess);
                self.notice = None;
                self.close();
                out
            }
            Err(why) => {
                self.note(why);
                Vec::new()
            }
        }
    }

    /// The target of a move the map draws: the zone or route under the
    /// cursor, or the zone typed in move mode.
    pub fn move_target(&self) -> Option<&Gesture> {
        if self.mode == Mode::Compose {
            return None;
        }
        self.hover
            .as_ref()
            .filter(|g| matches!(g, Gesture::MoveZone(_) | Gesture::MoveRoute(_)))
    }

    /// The last call sent, while it still shows.
    pub fn flash(&self, now: f64) -> Option<&Sent> {
        self.sent
            .last()
            .filter(|s| now >= s.at && now - s.at < FLASH_S)
    }

    /// The call log, newest first: "Queued: Move to Zone 3".
    pub fn log_lines(&self, hello: Option<&thaw_protocol::seat::SeatHello>) -> Vec<String> {
        self.sent
            .iter()
            .rev()
            .map(|s| format!("{}: {}", s.how.word(), s.call.words(hello)))
            .collect()
    }

    /// The call log as rows with their mission time when known:
    /// "0:49   Queued: Move to Zone 3". Given the tick it is now, they say
    /// how long ago instead: "38 s ago   Sent: Supply heat".
    pub fn log_rows(
        &self,
        hello: Option<&thaw_protocol::seat::SeatHello>,
        now: Option<u64>,
    ) -> Vec<String> {
        use crate::ui::words;
        let pace = hello.map_or(words::DEFAULT_TICK_RATE, |h| h.arm.pace_tps as f32);
        self.sent
            .iter()
            .rev()
            .zip(self.log_lines(hello))
            .map(|(s, line)| match (s.tick, now) {
                (Some(t), Some(now)) => format!("{}   {line}", words::ago(now, t, pace)),
                (Some(t), None) => format!("{}   {line}", words::mission_clock(t as f64, pace)),
                (None, _) => line,
            })
            .collect()
    }

    /// The panel's two lines: what is open or was just sent, and a detail
    /// or the last refusal.
    pub fn preview(&self, seat: &SeatState, env: &Env) -> (String, String) {
        // Map hover must not replace the start instruction or resize the
        // command bar while a player is moving toward its Start button.
        if self.mode == Mode::Idle && ready_to_start(seat) {
            return (idle_words(seat), self.notice.clone().unwrap_or_default());
        }
        let hello = seat.hello.as_ref();
        let obs = seat.latest.as_ref().map(|v| &v.obs);
        let hover = self.hover.as_ref().map(|g| {
            let how = if self.zone_entry.is_empty() {
                "click"
            } else {
                "Enter"
            };
            let _ = how;
            let mut line = g.call().words(hello);
            if let (Some(h), Some(o)) = (hello, obs)
                && let Some(w) = move_words(g, h, o, env)
            {
                line.push_str(&format!("   {w}"));
            }
            line
        });
        let notice = self.notice.clone().unwrap_or_default();
        match &self.mode {
            Mode::Target => (
                "SELECT DESTINATION".into(),
                hover.unwrap_or_else(|| {
                    if !notice.is_empty() {
                        notice
                    } else if self.zone_entry.is_empty() && self.map_off {
                        "Type a zone ID and Enter; Esc closes".into()
                    } else if self.zone_entry.is_empty() {
                        "Click a zone or route, or type a zone ID and Enter".into()
                    } else {
                        format!("Zone {}: Enter sends, Esc closes", self.zone_entry)
                    }
                }),
            ),
            Mode::Ticks => (
                "WAIT A WHILE".into(),
                match self.ticks.parse::<u64>() {
                    Ok(t) => format!(
                        "{t} ticks ({}): Enter sends, Esc closes",
                        crate::ui::words::span(t, crate::ui::words::DEFAULT_TICK_RATE)
                    ),
                    Err(_) => "Type how many ticks: Enter sends, Esc closes".into(),
                },
            ),
            Mode::Pick(kind, _) => (
                match kind {
                    Some(k) => k.pick_words().to_uppercase(),
                    None if self.orders_open => "ORDERS FOR THIS SCIENTIST".into(),
                    None => "CHOOSE AN ACTION HERE".into(),
                },
                if notice.is_empty() {
                    "Click or press a number. Shift queues; Esc closes".into()
                } else {
                    notice
                },
            ),
            Mode::Compose if self.composer.as_ref().is_some_and(|c| c.board.is_some()) => (
                "TEAM NOTE".into(),
                if notice.is_empty() {
                    "Write a note the whole team can read; Enter posts it, Esc closes".into()
                } else {
                    notice
                },
            ),
            Mode::Compose => (
                "TEAM MESSAGE".into(),
                if notice.is_empty() {
                    if self
                        .composer
                        .as_ref()
                        .is_some_and(|c| c.kind_name() == "ping")
                    {
                        "Arrows choose; Tab changes field; map click places; Enter sends; Esc closes".into()
                    } else {
                        "Writing a team message".into()
                    }
                } else {
                    notice
                },
            ),
            Mode::Idle => {
                if !notice.is_empty() {
                    let head = hover.unwrap_or_else(|| idle_words(seat));
                    return (head, notice);
                }
                if let Some(s) = self.flash(env.now) {
                    return (
                        format!("{}: {}", s.how.word(), s.call.words(hello)),
                        s.detail.clone(),
                    );
                }
                if let Some(h) = hover {
                    return (h, String::new());
                }
                if self.hover_here {
                    return (
                        "Click for the actions here; right click gathers".into(),
                        String::new(),
                    );
                }
                (idle_words(seat), String::new())
            }
        }
    }
}

/// Whether this controller can start the ready mission.
fn ready_to_start(seat: &SeatState) -> bool {
    seat.hello.as_ref().is_some_and(|h| h.controller.is_some())
        && turn_tools(seat.open_turn())
            .iter()
            .any(|tool| tool == "start_game")
}

/// The panel's line with nothing open.
fn idle_words(seat: &SeatState) -> String {
    if ready_to_start(seat) {
        "START MISSION: CLICK START OR PRESS ENTER".into()
    } else if seat.open_turn().is_some() {
        "CHOOSE AN ACTION".into()
    } else if seat.queue_max() > 0 {
        "The world is moving: a command now goes next; Shift adds it to the queue".into()
    } else {
        String::new()
    }
}

/// The zone the seat's scientist stands in, in the newest view.
fn here(seat: &SeatState) -> Option<u32> {
    seat.latest.as_ref().and_then(|v| v.obs.agent.zone)
}

/// What can be done where the scientist stands: each node to gather, each
/// slot to process or deposit, repel, the waits and the composer. With the
/// turn open, what the turn and the view allow; while the world runs, the
/// commands the queue can take.
pub fn context_options(seat: &SeatState, hello: &SeatHello, page: usize) -> Vec<(Choice, String)> {
    let local = all_context_options(seat, hello).into_iter().filter(|(choice, _)| {
        !matches!(choice, Choice::Do(Gesture::Controller { tool, .. }) if tool == "standing_order" || tool == "cancel_order")
    }).collect();
    paginate(local, page)
}

/// Who to call to `zone`, the count, and a way to write anything else.
fn call_options(seat: &SeatState, hello: &SeatHello, zone: u32) -> Vec<(Choice, String)> {
    let offer = seat
        .latest
        .as_ref()
        .and_then(|v| v.obs.available_actions.can_send_message.as_ref());
    let home = hello.episode.outpost.zone_id;
    let place = if zone == home {
        "home".into()
    } else {
        let site = hello.episode.zones.iter().find(|z| z.zone_id == zone);
        let name = site.and_then(|z| z.name.as_deref());
        format!("to {}", super::model::zone_name(name, zone, home))
    };
    let send = |to: &str, kind: &str| {
        Choice::Do(Gesture::Send(
            serde_json::json!({"to": to, "kind": kind, "zone": zone}),
        ))
    };
    let mut out = Vec::new();
    let mates = hello.teammates.iter().map(|t| t.agent_id);
    for mate in mates.filter(|k| *k != hello.seat) {
        let name = seat.name(mate);
        let hears = offer.is_some_and(|o| o.agents_in_comm_range.contains(&mate));
        out.push(if hears {
            (
                send(&mate.to_string(), "rally"),
                format!("Call {name} {place}"),
            )
        } else {
            let why = format!("{name} is out of radio range");
            (Choice::Unavailable(why.clone()), why)
        });
    }
    out.push((send("all", "rally"), format!("Call everyone {place}")));
    if zone == home {
        out.push((send("all", "count"), "Give the count: signal now".into()));
    }
    out.push((Choice::Compose, "Write a message".into()));
    out
}

/// The reserve this scientist's repeating order supplies, if they have one.
fn supplying(seat: &SeatState, hello: &SeatHello) -> Option<&'static str> {
    let obs = &seat.latest.as_ref()?.obs;
    let own = obs.orders.iter().find(|o| o.scientist == hello.seat)?;
    let words = own.description.strip_prefix("Supply ")?;
    if !(words.ends_with(" until stopped") || words.ends_with(" a trip")) {
        return None;
    }
    [
        ("heat", "thermal"),
        ("power", "power"),
        ("filtration", "biofilter"),
        ("moon ice", "ice"),
    ]
    .into_iter()
    .find_map(|(name, lane)| words.starts_with(name).then_some(lane))
}

/// A melted deposit can't supply another trip, but a load already on the
/// way home still needs processing. Also update an open menu at the thaw.
fn update_ice_orders(seat: &SeatState, options: &mut [(Choice, String)]) {
    if !seat.ice_melted {
        return;
    }
    let carrying = seat.latest.as_ref().is_some_and(|v| {
        v.obs.agent.inventory.iter().any(|slot| {
            slot.quantity > 0. && matches!(slot.item.as_deref(), Some("moon_ice" | "frostglass"))
        })
    });
    for (choice, label) in options {
        let Choice::Do(Gesture::Controller { arguments, .. }) = choice else {
            continue;
        };
        if arguments["lane"] != "ice" {
            continue;
        }
        if carrying && arguments["repeat"] != true && arguments["crew_ice"] != true {
            *label = "Finish the ice load in your pack".into();
        } else {
            *label = "Moon ice melted away".into();
            *choice = Choice::Unavailable(label.clone());
        }
    }
}

/// Standing orders use the same offered gestures as the context menu.
/// Keep this list independent of local cargo and crew selection entries.
pub fn orders_options(seat: &SeatState, hello: &SeatHello, page: usize) -> Vec<(Choice, String)> {
    let mut options: Vec<_> = all_context_options(seat, hello).into_iter().filter(|(choice, _)| {
        matches!(choice, Choice::Do(Gesture::Controller { tool, .. }) if tool == "standing_order" || tool == "cancel_order")
    }).collect();
    let line = |c: &Choice| matches!(c, Choice::Do(Gesture::Controller { arguments, .. }) if arguments["repeat"] == true);
    let treat = |c: &Choice| matches!(c, Choice::Do(Gesture::Controller { arguments, .. }) if arguments["kind"] == "treat");
    // The supply lines, the load count they use, then treatment, so that each
    // keeps its number whoever is selected. Stop has its own key.
    if options.iter().any(|(c, _)| treat(c)) {
        options.sort_by_key(|(c, _)| match c {
            c if treat(c) => 1,
            Choice::Do(Gesture::Controller { tool, .. }) if tool == "cancel_order" => 3,
            Choice::Do(Gesture::Controller { arguments, .. })
                if arguments["kind"] == "supply_trip" =>
            {
                0
            }
            _ => 2,
        });
    }
    // With a transport to load there are more choices than keys. The repeating
    // orders and what they do with a load come first, single trips last.
    let depot = (seat.latest.as_ref()).is_some_and(|v| v.obs.extraction.is_some());
    if depot {
        options.sort_by_key(|(c, _)| match c {
            Choice::Do(Gesture::Controller { arguments, .. }) if arguments["crew_ice"] == true => 0,
            c if line(c) => 0,
            Choice::Do(Gesture::Controller { arguments, .. })
                if arguments["kind"] == "supply_trip" =>
            {
                2
            }
            _ => 1,
        });
    }
    if let Some(last) = options.iter().rposition(|(c, _)| line(c)) {
        if depot {
            let (next, now) = match seat.hold {
                None => (Some(50), "tanks only".into()),
                Some(50) => (Some(35), "transport, if the tank is over 50%".into()),
                Some(35) => (Some(0), "transport, if the tank is over 35%".into()),
                Some(0) => (None, "transport first".into()),
                Some(n) => (None, format!("transport, if the tank is over {n}%")),
            };
            options.insert(last + 1, (Choice::Hold(next), format!("Deliver to: {now}")));
        }
        if let Some(route) = seat.snow_route {
            let (next, words) = match route {
                SnowRoute::Auto => (SnowRoute::Wait, "auto. Select to wait"),
                SnowRoute::Wait => (SnowRoute::Detour, "wait. Select to detour"),
                SnowRoute::Detour => (SnowRoute::Auto, "detour if possible. Select for auto"),
            };
            options.insert(last + 1, (Choice::Trail(next), format!("Snow: {words}")));
        }
        let next = match seat.loads {
            None => Some(1),
            Some(n) if n + 1 < hello.episode.inventory_slots => Some(n + 1),
            Some(_) => None,
        };
        let now = match seat.loads {
            None => "full pack".into(),
            Some(n) => n.to_string(),
        };
        let home = hello.episode.outpost.zone_id;
        let out = seat
            .latest
            .as_ref()
            .is_some_and(|v| v.obs.agent.zone != Some(home));
        let from = if out && supplying(seat, hello).is_some() {
            "from next"
        } else if seat.harvest.is_some() {
            "per filter or repeat"
        } else if !seat.benches.is_empty() {
            "per bench or repeat"
        } else {
            "each repeat"
        };
        options.insert(
            last + 1,
            (Choice::Loads(next), format!("Loads {from} trip: {now}")),
        );
    }
    // Keep the transport controls on the same keys after the crew sets out.
    if depot && hello.session_id.starts_with("local-") && !options.is_empty() {
        let crew = hello
            .controller
            .as_ref()
            .is_some_and(|c| c.scientists.len() == 1);
        let has_ice = options.iter().any(|(c, _)| {
            matches!(c, Choice::Do(Gesture::Controller { arguments, .. }) if arguments["lane"] == "ice")
        });
        let party = options.iter().any(|(c, _)| {
            matches!(c, Choice::Do(Gesture::Controller { arguments, .. }) if arguments["crew_ice"] == true)
        });
        if crew && has_ice && !party {
            let note = if seat.dispatched {
                "The crew has already set out."
            } else {
                "The group ice run is only available at the start."
            };
            options.insert(0, (Choice::Unavailable(note.into()), note.into()));
        }
        update_ice_orders(seat, &mut options);
    }
    paginate(options, page)
}

/// "Open the trail to Glass Basin from Rime Shelf": the control can stand far
/// from the trail it opens.
pub(crate) fn opening(
    control: &thaw_protocol::SeatInteractionOffer,
    ep: &thaw_protocol::seat::SeatEpisode,
) -> String {
    let zone = ep.zones.iter().find(|z| z.zone_id == control.zone_id);
    let site = super::model::zone_name(
        zone.and_then(|z| z.name.as_deref()),
        control.zone_id,
        ep.outpost.zone_id,
    );
    let what = control.name.replacen("Trail", "trail", 1);
    format!("open the {what} from {site}")
}

/// Whether a control only needs someone to walk to it.
pub(crate) fn openable(control: &thaw_protocol::SeatInteractionOffer) -> bool {
    control.available
        || matches!(
            control.unavailable_reason.as_deref(),
            Some("must be on the ground in this zone" | "out of interaction range")
        )
}

fn all_context_options(seat: &SeatState, hello: &SeatHello) -> Vec<(Choice, String)> {
    let obs = seat.latest.as_ref().map(|v| &v.obs);
    let turn = seat.open_turn();
    let tools = match turn {
        Some(_) => turn_tools(turn),
        None if seat.queue_max() > 0 => all_tools(&hello.tools)
            .into_iter()
            .filter(|t| super::state::COMMAND_TOOLS.contains(&t.as_str()))
            .collect(),
        None => Vec::new(),
    };
    let offer = Offer {
        tools: &tools,
        obs,
        arm: &hello.arm,
    };
    let mut out: Vec<(Choice, String)> = Vec::new();
    let mut gestures: Vec<(Gesture, String)> = Vec::new();
    for (g, label) in gather_options(obs) {
        gestures.push((g, format!("gather {label}")));
    }
    for (g, label) in process_options(obs) {
        gestures.push((g, format!("process {label}")));
    }
    for (g, label) in deposit_options(obs) {
        gestures.push((g, format!("deposit {label}")));
    }
    if let Some(z) = obs.and_then(|o| repel_zone(&o.available_actions)) {
        gestures.push((
            Gesture::Repel(z),
            format!("repel the leviathan in zone {z}"),
        ));
    }
    for (g, label) in store_options(obs) {
        gestures.push((g, format!("store {label} at the station")));
    }
    for (g, label) in take_options(obs) {
        gestures.push((g, format!("take stored {label}")));
    }
    for (g, label) in give_options(obs) {
        gestures.push((g, format!("give {label}")));
    }
    for (g, label) in claim_options(obs) {
        gestures.push((g, format!("claim the note {label}")));
    }
    for (g, label) in release_options(obs) {
        gestures.push((g, format!("release the note {label}")));
    }
    if let Some(obs) = obs {
        if let Some(build) = &obs.available_actions.can_build {
            for option in &build.buildable {
                gestures.push((
                    Gesture::Build {
                        structure_type: option.structure_type.clone(),
                        x: build.position.x,
                        y: build.position.y,
                    },
                    format!(
                        "build {} ({} {})",
                        super::state::resource_words(&option.structure_type),
                        option.material_cost,
                        super::state::resource_words(&option.material_item)
                    ),
                ));
            }
        }
        for (index, repair) in obs.available_actions.can_repair.iter().enumerate() {
            let targets = &obs.available_actions.can_repair;
            let ordinal = if targets
                .iter()
                .filter(|target| target.structure_type == repair.structure_type)
                .count()
                > 1
            {
                format!(
                    " {}",
                    targets[..=index]
                        .iter()
                        .filter(|target| target.structure_type == repair.structure_type)
                        .count()
                )
            } else {
                String::new()
            };
            gestures.push((
                Gesture::Repair(repair.structure_id),
                format!(
                    "repair {}{} (uses {})",
                    super::state::resource_words(&repair.structure_type),
                    ordinal,
                    super::state::resource_words(&repair.material_item)
                ),
            ));
        }
        for subsystem in &obs.available_actions.can_maintain {
            gestures.push((
                Gesture::Maintain(subsystem.to_lowercase()),
                format!("maintain {subsystem}"),
            ));
        }
        if let Some(targets) = obs
            .available_actions
            .can_quarantine
            .as_ref()
            .and_then(|q| q.get("targets"))
            .and_then(serde_json::Value::as_array)
        {
            for target in targets.iter().filter_map(serde_json::Value::as_u64) {
                if let Ok(target) = u32::try_from(target) {
                    if super::treatment::treats(obs) && !super::treatment::treatable(obs, target) {
                        continue;
                    }
                    gestures.push((
                        Gesture::Quarantine(target),
                        if super::treatment::treats(obs) {
                            super::treatment::offer(
                                &seat.name(target),
                                obs.available_actions
                                    .can_quarantine
                                    .as_ref()
                                    .unwrap_or(&serde_json::Value::Null),
                                Some(&hello.episode),
                                hello.arm.pace_tps as f32,
                            )
                        } else {
                            format!("quarantine {} (filing takes time)", seat.name(target))
                        },
                    ));
                }
            }
        }
    }
    gestures.push((Gesture::WaitDone, "wait until done".into()));
    gestures.push((Gesture::WaitMessage, "wait for a message".into()));
    if let Some(controller) = &hello.controller {
        gestures.insert(
            0,
            (
                Gesture::Controller {
                    tool: "start_game".into(),
                    arguments: serde_json::json!({}),
                },
                "start mission (continuous clock)".into(),
            ),
        );
        for scientist in &controller.scientists {
            if *scientist != hello.seat {
                let name = hello
                    .teammates
                    .iter()
                    .find(|t| t.agent_id == *scientist)
                    .map(|t| t.name.clone())
                    .unwrap_or_else(|| format!("scientist {scientist}"));
                gestures.push((
                    Gesture::Controller {
                        tool: "select_scientist".into(),
                        arguments: serde_json::json!({"scientist": scientist}),
                    },
                    format!("Control {name}"),
                ));
            }
        }
        // Said before they set off. The choice stays with the player.
        let snow = |lane: &str, loads: usize| match seat.cut_off.iter().find(|(l, _)| *l == lane) {
            Some((_, 0)) => SHUT,
            Some((_, fewest)) if loads >= *fewest && seat.water => FLOODING,
            Some((_, fewest)) if loads >= *fewest => CAUGHT,
            _ => "",
        };
        let site = |lane: &str| {
            let found = seat.sites.iter().find(|(l, _)| *l == lane);
            found.map(|(_, name)| name.as_str())
        };
        let slots = hello.episode.inventory_slots;
        let dose = |lane: &str, loads: u32, end: &str| match seat.dose {
            Some((l, each)) if l == lane => {
                let cost = (each * loads as f32 * 100.).round();
                format!(" (+{cost:.0}%{end}")
            }
            _ => String::new(),
        };
        // Moon ice goes only to the transport, on a mission that has one.
        let ice = obs.is_some_and(|o| {
            let ice = |n: &thaw_protocol::seat::SeatKnownNode| {
                n.resource_type.as_deref() == Some("moon_ice")
            };
            o.extraction.is_some() && o.known_nodes.iter().any(ice)
        });
        // A fixed number of loads need not commit the player to opening
        // another trip as soon as the first one is in.
        let colony = seat.harvest.is_some() && hello.session_id.starts_with("local-");
        let bank = site("biofilter")
            .and_then(|name| {
                hello
                    .episode
                    .zones
                    .iter()
                    .find(|z| z.name.as_deref() == Some(name))
            })
            .and_then(|z| seat.harvest.as_ref()?.get(&z.zone_id));
        let warning = if bank.is_some_and(|b| b.spare < seat.loads.unwrap_or(slots)) {
            " (seed risk)"
        } else {
            ""
        };
        let lanes = ["thermal", "power", "biofilter", "ice"];
        for (i, lane) in lanes.into_iter().take(3 + usize::from(ice)).enumerate() {
            let mut arguments = serde_json::json!({"kind": "supply_trip", "lane": lane});
            let filters = colony && lane == "biofilter";
            let pack = filters || (ice && hello.session_id.starts_with("local-"));
            if pack {
                arguments["fill"] = true.into();
                if let Some(loads) = seat.loads {
                    arguments["loads"] = loads.into();
                }
            }
            if let Some(over) = seat.hold {
                arguments["hold_above"] = over.into();
            }
            gestures.push((
                Gesture::Controller {
                    tool: "standing_order".into(),
                    arguments,
                },
                {
                    let trip = match site(lane) {
                        Some(name) => format!("{} run to {name}", GOODS[i]),
                        None => format!(
                            "Supply {}: gather, return, process and deliver",
                            ["heat", "power", "filters", "moon ice"][i]
                        ),
                    };
                    let count = if pack { seat.loads.unwrap_or(slots) } else { 1 };
                    let once = if filters {
                        format!(" once ({count}){warning}")
                    } else if pack {
                        format!(" once ({count})")
                    } else {
                        String::new()
                    };
                    format!(
                        "{trip}{once}{}{}",
                        dose(lane, count, EXPOSED),
                        snow(lane, count as usize)
                    )
                },
            ));
        }
        // Only the desktop game's own host knows repeating orders.
        let stop = || Gesture::Controller {
            tool: "cancel_order".into(),
            arguments: serde_json::json!({}),
        };
        let mut stopped = false;
        if hello.session_id.starts_with("local-") {
            if ice
                && !seat.dispatched
                && hello
                    .controller
                    .as_ref()
                    .is_some_and(|c| c.scientists.len() == 1)
                && obs.is_some_and(|o| {
                    o.orders.is_empty()
                        && o.scenario_item_progress
                            .iter()
                            .flatten()
                            .any(|g| g.item.observation_id() == "frostglass" && g.delivered == 0)
                })
            {
                let mut arguments = serde_json::json!({
                    "kind":"supply_trip", "lane":"ice", "fill":true, "loads":2, "crew_ice":true
                });
                if let Some(over) = seat.hold {
                    arguments["hold_above"] = over.into();
                }
                gestures.push((
                    Gesture::Controller {
                        tool: "standing_order".into(),
                        arguments,
                    },
                    "All four fetch moon ice once (2 loads each)".into(),
                ));
            }
            let lines = [
                ("thermal", "heat"),
                ("power", "power"),
                ("biofilter", "filters"),
                ("ice", "moon ice"),
            ];
            for (lane, words) in lines.into_iter().take(3 + usize::from(ice)) {
                let mut arguments = serde_json::json!({
                    "kind": "supply_trip", "lane": lane, "repeat": true, "fill": true
                });
                if let Some(loads) = seat.loads {
                    arguments["loads"] = loads.into();
                }
                if let Some(over) = seat.hold {
                    arguments["hold_above"] = over.into();
                }
                gestures.push((
                    Gesture::Controller {
                        tool: "standing_order".into(),
                        arguments,
                    },
                    if colony && lane == "biofilter" {
                        if warning.is_empty() {
                            "Repeat filters until stopped".into()
                        } else {
                            format!("Repeat filters{warning}")
                        }
                    } else {
                        format!(
                            "Keep {} {words}{}{}",
                            if lane == "ice" {
                                "fetching"
                            } else {
                                "supplying"
                            },
                            // One line has room for the figure alone.
                            dose(lane, seat.loads.unwrap_or(slots), ")"),
                            snow(lane, seat.loads.map_or(usize::MAX, |n| n as usize))
                        )
                    },
                ));
            }
            // Keep key 8 for taking the loads, then processing them, even
            // when the option to stop a trip pushes orders onto page two.
            if seat.take_loads == Some(true) {
                gestures.push((
                    Gesture::Controller {
                        tool: "standing_order".into(),
                        arguments: serde_json::json!({"kind":"work_bench"}),
                    },
                    "Process everyone's loads at Nansen".into(),
                ));
            }
            if let Some(taking) = seat.take_loads {
                gestures.push((
                    Gesture::Controller {
                        tool: "standing_order".into(),
                        arguments: serde_json::json!({"kind":"hand_over", "on":!taking}),
                    },
                    if taking {
                        "Have the crew deliver again"
                    } else {
                        "Ask everyone for raw loads"
                    }
                    .into(),
                ));
            }
            // Leave a place for the field station on the first page, even
            // on missions without a scientist at the bench.
            let station = seat.field_site.as_ref().map(|(zone, name)| {
                (
                    Gesture::Controller {
                        tool: "standing_order".into(),
                        arguments: serde_json::json!({"kind": "build_station", "zone": zone}),
                    },
                    format!("Build a field station at {name}"),
                )
            });
            if seat.benches.is_empty() {
                gestures.extend(station);
            } else {
                let bench = |lane: &str, words: &str, repeat: bool| {
                    let mut arguments = serde_json::json!({
                        "kind": "supply_trip", "lane": lane,
                        "repeat": repeat, "fill": true, "hand": seat.benches
                    });
                    if let Some(loads) = seat.loads {
                        arguments["loads"] = loads.into();
                    }
                    let warning = snow(lane, seat.loads.map_or(usize::MAX, |n| n as usize));
                    (
                        Gesture::Controller {
                            tool: "standing_order".into(),
                            arguments,
                        },
                        if repeat {
                            format!("Keep digging {words} for the bench{warning}")
                        } else {
                            let loads = seat.loads.map_or("full pack".into(), |n| n.to_string());
                            format!("Dig {words} for the bench once ({loads}){warning}")
                        },
                    )
                };
                gestures.push(bench("biofilter", "samples", true));
                gestures.extend(station);
                gestures.push(bench("thermal", "ore", true));
                gestures.push(bench("biofilter", "samples", false));
                gestures.push(bench("thermal", "ore", false));
            }
            for control in obs.iter().flat_map(|o| &o.available_actions.can_interact) {
                if openable(control) {
                    gestures.push((
                        Gesture::Controller {
                            tool: "standing_order".into(),
                            arguments: serde_json::json!({
                                "kind": "open_trail", "control": control.interaction_id
                            }),
                        },
                        opening(control, &hello.episode).replacen("open", "Open", 1),
                    ));
                }
            }
            // Beside the orders it ends, never on a later page.
            if obs.is_some_and(|o| o.orders.iter().any(|w| w.scientist == hello.seat)) {
                gestures.push((stop(), "Stop this order".into()));
                stopped = true;
            }
            for target in obs
                .map(|o| super::treatment::patients(&hello.episode, o))
                .unwrap_or_default()
            {
                let terms = hello.episode.exposure.as_ref();
                let long = terms
                    .and_then(|e| e.treatment.as_ref())
                    .map_or(0, |t| t.duration_ticks);
                gestures.push((
                    Gesture::Controller {
                        tool: "standing_order".into(),
                        arguments: serde_json::json!({"kind": "treat", "target": target}),
                    },
                    // On one line, so that the list still fits beside the crew.
                    format!(
                        "Treat {}: off shift for {}",
                        seat.name(target),
                        crate::ui::words::span(long, hello.arm.pace_tps as f32)
                    ),
                ));
            }
        }
        // In a mission about exposure the list has no room for a relay nobody
        // wants. A relay at the station reaches nobody new. Unless one is ordered for
        // somewhere else, offer it only out in the field.
        let site = obs.and_then(|o| {
            o.scenario_structure_progress
                .iter()
                .flatten()
                .find(|g| !g.built)
                .map(|g| g.zone_id)
        });
        let home = obs.is_some_and(|o| o.agent.zone == Some(hello.episode.outpost.zone_id));
        let stands = obs.is_some_and(|o| {
            o.visible_structures
                .iter()
                .any(|s| s.structure_type == "CommRelay")
        });
        if hello.episode.exposure.is_none() && (site.is_some() || !(home || stands)) {
            gestures.push((
                Gesture::Controller {
                    tool: "standing_order".into(),
                    arguments: serde_json::json!({"kind": "build_relay"}),
                },
                if let Some(id) = site {
                    let zone = hello.episode.zones.iter().find(|z| z.zone_id == id);
                    let name = super::model::zone_name(
                        zone.and_then(|z| z.name.as_deref()),
                        id,
                        hello.episode.outpost.zone_id,
                    );
                    format!("Build relay at {name}")
                } else {
                    "Build a relay here".into()
                },
            ));
        }
        if let Some(obs) = obs {
            let maintain = |subsystem: &str| Gesture::Controller {
                tool: "standing_order".into(),
                arguments: serde_json::json!({"kind": "maintain", "subsystem": subsystem}),
            };
            // Actions need spares in hand. In Aftershock the order can also
            // fetch crystal, process it at Nansen and then do the work.
            let make_spares = seat.crystal_spares
                && hello.session_id.starts_with("local-")
                && !seat.read_only
                && controller.scientists.contains(&hello.seat)
                && tools.iter().any(|t| t == "maintain");
            if make_spares {
                let packed = obs
                    .agent
                    .inventory
                    .iter()
                    .any(|s| s.item.as_deref() == Some("BuildingMaterial") && s.quantity > 0.);
                let systems = &obs.base.subsystems;
                for (name, words, health) in [
                    ("Thermal", "heat", systems.thermal.health),
                    ("Power", "power", systems.power.health),
                    ("Biofilter", "filters", systems.biofilter.health),
                ] {
                    if health < 100. {
                        let label = if packed {
                            format!("Repair {words} with spares. No tank refill.")
                        } else {
                            format!("Repair {words}. 1 crystal load makes spares. No tank refill.")
                        };
                        gestures.push((maintain(name), label));
                    }
                }
            }
            for option in &obs.available_actions.can_gather {
                if let Some(node) = option.node_id {
                    gestures.push((
                        Gesture::Controller {
                            tool: "standing_order".into(),
                            arguments: serde_json::json!({"kind": "gather", "node_id": node}),
                        },
                        format!(
                            "Gather {} until cargo is full or the site is depleted",
                            super::state::resource_words(
                                option.resource_type.as_deref().unwrap_or("samples")
                            )
                        ),
                    ));
                }
            }
            for option in &obs.available_actions.can_process {
                if let Some(station) = option.get("station_id").and_then(serde_json::Value::as_u64)
                {
                    gestures.push((Gesture::Controller {
                        tool: "standing_order".into(),
                        arguments: serde_json::json!({"kind": "process", "station_id": station}),
                    }, "order: process eligible raw inventory".into()));
                }
            }
            for option in &obs.available_actions.can_deposit {
                if let Some(target) = option.get("target_id").and_then(serde_json::Value::as_u64) {
                    gestures.push((
                        Gesture::Controller {
                            tool: "standing_order".into(),
                            arguments: serde_json::json!({"kind": "deposit", "target_id": target}),
                        },
                        "order: deposit eligible processed inventory".into(),
                    ));
                }
            }
            if !make_spares {
                for subsystem in &obs.available_actions.can_maintain {
                    gestures.push((
                        maintain(subsystem),
                        format!("order: keep maintaining {subsystem}"),
                    ));
                }
            }
        }
        if !stopped {
            gestures.push((
                stop(),
                "Stop this scientist's order and current work".into(),
            ));
        }
    }
    if hello.controller.is_some() {
        for phrase in crate::audio::radio::phrases()
            .iter()
            .filter(|p| !p.companion && p.sender == hello.seat)
        {
            gestures.push((
                Gesture::Send(
                    serde_json::json!({"kind": "note", "to": "all", "note": phrase.text}),
                ),
                format!("radio: {}", phrase.text),
            ));
        }
    }
    for (g, _) in process_options(obs) {
        if let Gesture::Process { slot, station } = g {
            gestures.push((
                Gesture::ProcessMaterial { slot, station },
                format!(
                    "process ore into construction material at the {}",
                    if station == 0 {
                        "station".into()
                    } else {
                        format!("field station {station}")
                    }
                ),
            ));
        }
    }
    for (mut g, label) in gestures {
        if let Some(route) = seat.snow_route
            && let Gesture::Controller { arguments, .. } = &mut g
            && arguments["kind"] == "supply_trip"
        {
            route.apply(arguments);
        }
        if offer.gesture(&g, &hello.episode).is_ok() {
            out.push((Choice::Do(g), label));
        }
    }
    // A site can have many routes in view: the list holds one entry that
    // opens the route picker, so the routes do not crowd out the rest.
    for k in [
        ActionKind::WaitTicks,
        ActionKind::Message,
        ActionKind::Note,
        ActionKind::ShareRoute,
    ] {
        if offer.kind(k).is_ok() {
            let label = match k {
                ActionKind::WaitTicks => "wait a while...",
                ActionKind::Note => "leave a team note...",
                ActionKind::ShareRoute => "share a route with the team...",
                _ => "send a message...",
            };
            out.push((Choice::Open(k), label.into()));
        }
    }
    if let Some(obs) = obs {
        // Keep basic local actions first, then field controls, before crew
        // switching and canned radio phrases fill another page.
        let field_start = out
            .iter()
            .position(|(choice, _)| {
                matches!(
                    choice,
                    Choice::Do(Gesture::Controller { .. } | Gesture::Send(_)) | Choice::Open(_)
                )
            })
            .unwrap_or(out.len());
        // The desktop game has an order that walks there, listed above.
        let walks = hello.session_id.starts_with("local-");
        for control in obs.available_actions.can_interact.iter().rev() {
            if walks && !control.available && openable(control) {
                continue;
            }
            let mut label = format!("{}: {}", control.name, control.description);
            if let Some(item) = &control.cost_item {
                label.push_str(&format!(" (cost: {})", item.replace('_', " ")));
            }
            if control.available {
                let gesture = Gesture::Interact(control.interaction_id);
                match offer.gesture(&gesture, &hello.episode) {
                    Ok(()) => out.insert(field_start, (Choice::Do(gesture), label)),
                    Err(error) => {
                        let reason = error.words();
                        out.insert(
                            field_start,
                            (
                                Choice::Unavailable(reason.clone()),
                                format!("{label} (unavailable: {reason})"),
                            ),
                        );
                    }
                }
            } else {
                let reason = control
                    .unavailable_reason
                    .clone()
                    .unwrap_or_else(|| "not available now".to_string());
                let reason = reason.strip_prefix("requires research: ").map_or_else(
                    || reason.clone(),
                    |names| {
                        format!(
                            "requires research: {}",
                            names
                                .split(',')
                                .map(|name| super::state::resource_words(name.trim()))
                                .collect::<Vec<_>>()
                                .join(", ")
                        )
                    },
                );
                out.insert(
                    field_start,
                    (
                        Choice::Unavailable(reason.clone()),
                        format!("{label} (unavailable: {reason})"),
                    ),
                );
            }
        }
    }
    out
}

fn paginate(mut out: Vec<(Choice, String)>, page: usize) -> Vec<(Choice, String)> {
    if out.len() <= PICK_MAX {
        return out;
    }

    let page_size = PICK_MAX - 2;
    let total = out.len();
    let start = if page == 0 {
        0
    } else {
        PICK_MAX - 1 + (page - 1) * page_size
    };
    if start >= total {
        return Vec::new();
    }
    let end = (start + page_size + usize::from(page == 0)).min(total);
    let mut visible = Vec::with_capacity(PICK_MAX);
    if page > 0 {
        visible.push((Choice::Page(page - 1), "previous actions".into()));
    }
    visible.extend(out.drain(start..end));
    if end < total {
        visible.push((Choice::Page(page + 1), "more actions".into()));
    }
    visible
}

/// The composer's context from the seat.
pub fn context<'a>(
    hello: &'a SeatHello,
    obs: Option<&'a SeatObservation>,
    env: &'a Env,
) -> Context<'a> {
    Context {
        hello,
        obs,
        speed: env.speed,
        route_open: env.route_open,
    }
}

/// "About 5 s away, 2 legs" for a move; route ids and distances stay out
/// of the players' words.
pub fn move_words(
    g: &Gesture,
    hello: &SeatHello,
    obs: &SeatObservation,
    env: &Env,
) -> Option<String> {
    let ep = &hello.episode;
    let (dist, routes) = match g {
        Gesture::MoveZone(z) => way_to(ep, obs, env.route_open, *z)?,
        Gesture::MoveRoute(r) => {
            let route = ep.routes.iter().find(|q| q.route_id == *r)?;
            (route.length, vec![*r])
        }
        _ => return None,
    };
    if routes.is_empty() {
        return Some("You are there".into());
    }
    let legs = if routes.len() == 1 {
        String::new()
    } else {
        format!(", {} legs", routes.len())
    };
    Some(match env.speed {
        Some(s) => format!(
            "About {} away{legs}",
            crate::ui::words::span(
                super::input::eta_ticks(dist, s),
                crate::ui::words::DEFAULT_TICK_RATE
            )
        ),
        None => format!("A walk away{legs}"),
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;
    use serde_json::json;
    use thaw_protocol::seat::{SeatCommand, SeatServerMessage};

    /// The session up to its first open turn that `pred` accepts, in a
    /// live (not read-only) state.
    fn state_at(pred: impl Fn(&SeatState) -> bool) -> SeatState {
        let mut s = SeatState::new(false);
        for m in fixtures::session() {
            let is_turn = matches!(m, SeatServerMessage::Turn(_));
            s.apply(m);
            if is_turn && s.hello.is_some() && s.latest.is_some() && pred(&s) {
                return s;
            }
        }
        panic!("no such turn in the session");
    }

    fn env() -> Env<'static> {
        Env {
            speed: Some(0.5),
            route_open: &|_| true,
            shift: false,
            key: true,
            now: 0.0,
        }
    }

    fn shift() -> Env<'static> {
        Env {
            shift: true,
            ..env()
        }
    }

    fn click() -> Env<'static> {
        Env {
            key: false,
            ..env()
        }
    }

    fn command(msgs: &[SeatClientMessage]) -> &SeatCommand {
        match msgs {
            [SeatClientMessage::Command(c)] => c,
            other => panic!("expected one command, got {other:?}"),
        }
    }

    fn queue_len(msgs: &[SeatClientMessage]) -> usize {
        match msgs {
            [SeatClientMessage::Queue(q)] => q.commands.len(),
            other => panic!("expected one queue message, got {other:?}"),
        }
    }

    fn at_outpost(s: &SeatState) -> bool {
        s.latest
            .as_ref()
            .is_some_and(|v| v.obs.agent.zone == Some(0))
    }

    /// An open turn at the outpost with the scientist idle.
    fn idle_at_outpost() -> SeatState {
        state_at(|s| {
            s.open_turn().is_some()
                && at_outpost(s)
                && !in_flight(s.latest.as_ref().map(|v| &v.obs))
        })
    }

    #[test]
    fn quick_ping_places_without_moving_cancels_and_sends_once() {
        let mut s = idle_at_outpost();
        s.hello
            .as_mut()
            .unwrap()
            .tools
            .iter_mut()
            .find(|t| t.name == "send_message")
            .unwrap()
            .parameters["properties"]["kind"]["enum"] = serde_json::json!(["ping"]);
        s.latest.as_mut().unwrap().obs.agent.position =
            Some(thaw_protocol::seat::SeatPoint { x: 0.0, y: 0.0 });
        let mut d = Desk::new();
        assert!(d.handle(Intent::QuickPing, &mut s, &env()).is_empty());
        assert!(
            d.handle(Intent::PingPoint { x: 2.0, y: 1.0 }, &mut s, &click())
                .is_empty()
        );
        assert_eq!(d.composer.as_ref().unwrap().point, Some((2.0, 1.0)));
        assert!(d.handle(Intent::RightZone(3), &mut s, &click()).is_empty());
        assert!(d.handle(Intent::Route(3), &mut s, &click()).is_empty());
        assert!(d.handle(Intent::Cancel, &mut s, &env()).is_empty());
        assert!(s.open_turn().is_some() && d.sent.is_empty());
        assert!(
            d.handle(Intent::PingPoint { x: 2.0, y: 1.0 }, &mut s, &click())
                .is_empty()
        );
        d.handle(Intent::QuickPing, &mut s, &env());
        d.handle(Intent::PingPoint { x: 2.0, y: 1.0 }, &mut s, &click());
        let sent = d.handle(Intent::Confirm, &mut s, &env());
        let call = command(&sent);
        assert_eq!(call.tool, "send_message");
        assert_eq!(
            call.arguments,
            serde_json::json!({"to":"all", "kind":"ping", "ping":"look", "zone":0, "x":2.0, "y":1.0})
        );
        assert!(d.handle(Intent::Confirm, &mut s, &env()).is_empty());
        assert_eq!(d.sent.len(), 1);
    }

    #[test]
    fn quick_ping_refuses_a_place_lost_before_enter() {
        let mut s = idle_at_outpost();
        s.hello
            .as_mut()
            .unwrap()
            .tools
            .iter_mut()
            .find(|t| t.name == "send_message")
            .unwrap()
            .parameters["properties"]["kind"]["enum"] = serde_json::json!(["ping"]);
        let mut d = Desk::new();
        d.map_off = true;
        d.handle(Intent::QuickPing, &mut s, &env());
        let obs = &mut s.latest.as_mut().unwrap().obs;
        obs.world.clear();
        obs.agent.zone = None;
        assert!(d.handle(Intent::Confirm, &mut s, &env()).is_empty());
        assert!(d.notice.as_deref().unwrap().contains("currently visible"));
        assert!(s.open_turn().is_some());
    }

    /// An open turn at the outpost with the scientist's action in flight.
    fn busy_at_outpost() -> SeatState {
        let mut s = idle_at_outpost();
        s.latest.as_mut().unwrap().obs.agent.last_action_outcome =
            Some(json!({"result": "started"}));
        s
    }

    /// Answer the open turn with a wait, so the world runs.
    fn run(d: &mut Desk, s: &mut SeatState) {
        let out = d.handle(Intent::Open(ActionKind::WaitDone), s, &env());
        command(&out);
        assert!(s.open_turn().is_none());
    }

    #[test]
    fn a_transport_puts_where_supplies_go_on_the_first_page_of_orders() {
        let mut s = idle_at_outpost();
        let hello = s.hello.as_mut().unwrap();
        hello.session_id = "local-1".into();
        hello.controller = Some(thaw_protocol::seat::SeatController {
            name: "player".into(),
            scientists: vec![0, 1, 2, 3],
        });
        let turn_id = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&turn_id)
            .unwrap()
            .tools
            .extend(["standing_order".into(), "cancel_order".into()]);
        let hold = |s: &SeatState| {
            let page = orders_options(s, s.hello.as_ref().unwrap(), 0);
            page.into_iter().find(|(c, _)| matches!(c, Choice::Hold(_)))
        };
        assert_eq!(hold(&s), None);
        s.latest.as_mut().unwrap().obs.extraction = Some(
            serde_json::from_value(json!({
                "heat_cells": null, "fuel_rods": null, "filter_compound": null,
                "ticks_until_extraction": 900,
            }))
            .unwrap(),
        );
        let mut seen = Vec::new();
        for _ in 0..5 {
            let (choice, label) = hold(&s).expect("on the first page");
            let Choice::Hold(next) = choice else {
                unreachable!()
            };
            seen.push(label);
            s.hold = next;
        }
        assert_eq!(seen[0], "Deliver to: tanks only");
        assert_eq!(seen[3], "Deliver to: transport first");
        assert_eq!(seen[4], seen[0]);
        s.hold = Some(35);
        let page = orders_options(&s, s.hello.as_ref().unwrap(), 0);
        let supply = page.iter().find_map(|(c, _)| match c {
            Choice::Do(Gesture::Controller { arguments, .. }) => Some(arguments.clone()),
            _ => None,
        });
        assert_eq!(supply.unwrap()["hold_above"], 35);

        s.hello
            .as_mut()
            .unwrap()
            .controller
            .as_mut()
            .unwrap()
            .scientists = vec![0];
        let obs = &mut s.latest.as_mut().unwrap().obs;
        obs.known_nodes.push(thaw_protocol::seat::SeatKnownNode {
            node_id: Some(9),
            zone: Some(128),
            resource_type: Some("moon_ice".into()),
            quantity: 40.,
            quantity_max: Some(40.),
            regen_rate: None,
            accessible: true,
            known_at_tick: 0,
            source: "seen".into(),
        });
        obs.scenario_item_progress = Some(vec![thaw_protocol::wire::ScenarioItemProgress {
            item: thaw_protocol::types::ItemType::Custom("frostglass".into()),
            delivered: 0,
            required: 24,
        }]);
        let orders = |s: &SeatState| orders_options(s, s.hello.as_ref().unwrap(), 0);
        let before = orders(&s);
        assert!(before[0].1.starts_with("All four"));
        assert!(matches!(before[6].0, Choice::Hold(_)));
        let progress = &mut s.latest.as_mut().unwrap().obs.scenario_item_progress;
        progress.as_mut().unwrap()[0].delivered = 3;
        assert_eq!(orders(&s)[6], before[6]);
        s.dispatched = true;
        let mut shown = orders(&s);
        assert!(matches!(shown[0].0, Choice::Unavailable(_)));
        assert_eq!(before[1..7], shown[1..7]);
        s.ice_melted = true;
        update_ice_orders(&s, &mut shown);
        assert_eq!(shown, orders(&s));
        assert!(matches!(shown[4].0, Choice::Unavailable(_)));
        assert_eq!(before[6], shown[6]);
    }

    #[test]
    fn a_snow_forecast_offers_three_routes_without_changing_the_default() {
        let mut s = idle_at_outpost();
        let hello = s.hello.as_mut().unwrap();
        hello.session_id = "local-1".into();
        hello.controller = Some(thaw_protocol::seat::SeatController {
            name: "player".into(),
            scientists: vec![0],
        });
        let id = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&id)
            .unwrap()
            .tools
            .push("standing_order".into());
        let page = |s: &SeatState| orders_options(s, s.hello.as_ref().unwrap(), 0);
        assert!(!page(&s).iter().any(|(c, _)| matches!(c, Choice::Trail(_))));
        s.snow_route = Some(SnowRoute::Auto);
        for value in [json!(null), json!("wait"), json!("detour"), json!(null)] {
            let orders = page(&s);
            let next = match value.as_str() {
                Some("wait") => "Select to detour",
                Some("detour") => "Select for auto",
                _ => "Select to wait",
            };
            assert!(orders.iter().any(|(_, line)| line.ends_with(next)));
            let mut trips = 0;
            for (c, _) in orders {
                match c {
                    Choice::Trail(next) => s.snow_route = Some(next),
                    Choice::Do(Gesture::Controller { arguments, .. })
                        if arguments["kind"] == "supply_trip" =>
                    {
                        assert_eq!(arguments["snow_route"], value);
                        trips += 1;
                    }
                    _ => {}
                }
            }
            assert_eq!(trips, 6);
        }
    }

    #[test]
    fn a_mission_with_calls_by_name_lists_them_before_the_message_form() {
        let mut s = idle_at_outpost();
        let mates: Vec<u32> = (s.hello.as_ref().unwrap().teammates.iter())
            .map(|t| t.agent_id)
            .collect();
        let offer = &mut s.latest.as_mut().unwrap().obs.available_actions;
        let near = &mut offer
            .can_send_message
            .as_mut()
            .unwrap()
            .agents_in_comm_range;
        *near = vec![mates[0]];
        let mut d = Desk::new();
        // Everywhere else the key still opens the form.
        d.handle(Intent::Open(ActionKind::Message), &mut s, &env());
        assert_eq!(d.mode, Mode::Compose);
        d.handle(Intent::Open(ActionKind::Message), &mut s, &env());
        assert_eq!(d.mode, Mode::Idle);
        let hello = s.hello.as_mut().unwrap();
        // The desktop game's own list of the crew includes the player.
        let mut own = hello.teammates[0].clone();
        own.agent_id = hello.seat;
        hello.teammates.insert(0, own);
        s.calls = Some(hello.episode.outpost.zone_id);
        d.handle(Intent::Open(ActionKind::Message), &mut s, &env());
        let Mode::Pick(Some(ActionKind::Message), options) = d.mode.clone() else {
            panic!("expected the calls: {:?}", d.mode)
        };
        assert_eq!(options.len(), mates.len() + 3);
        for (choice, _) in &options[1..mates.len()] {
            assert!(matches!(choice, Choice::Unavailable(_)));
        }
        d.handle(Intent::Pick(options.len()), &mut s, &env());
        assert_eq!(d.mode, Mode::Compose);
        d.handle(Intent::Open(ActionKind::Message), &mut s, &env());
        d.handle(Intent::Open(ActionKind::Message), &mut s, &env());
        let sent = d.handle(Intent::Pick(1), &mut s, &env());
        let c = command(&sent);
        assert_eq!(c.arguments["to"], mates[0].to_string());
        assert_eq!(c.arguments["kind"], "rally");

        // The shore has no count. Everyone follows the rally.
        let shore = call_options(&s, s.hello.as_ref().unwrap(), 142);
        assert_eq!(shore.len(), mates.len() + 2);
        assert!(matches!(
            &shore[mates.len()].0,
            Choice::Do(Gesture::Send(args))
                if args["kind"] == "rally" && args["to"] == "all" && args["zone"] == 142
        ));
    }

    #[test]
    fn named_repair_choices_keep_distinct_command_targets() {
        let mut seat = idle_at_outpost();
        seat.latest
            .as_mut()
            .unwrap()
            .obs
            .available_actions
            .can_repair = [287, 932]
            .into_iter()
            .map(|structure_id| thaw_protocol::seat::SeatRepairTarget {
                structure_id,
                structure_type: "CommRelay".into(),
                material_item: "Glass".into(),
            })
            .collect();
        let turn = seat.open_turn().unwrap().turn_id;
        seat.turns
            .get_mut(&turn)
            .unwrap()
            .tools
            .push("repair".into());
        let choices = all_context_options(&seat, seat.hello.as_ref().unwrap());
        for (id, ordinal) in [(287, 1), (932, 2)] {
            let label = choices
                .iter()
                .find_map(|(choice, label)| {
                    matches!(choice, Choice::Do(Gesture::Repair(target)) if *target == id)
                        .then_some(label)
                })
                .expect("offered repair remains selectable");
            assert_eq!(label, &format!("repair comm relay {ordinal} (uses glass)"));
        }
    }

    fn damaged_station() -> SeatState {
        let mut s = idle_at_outpost();
        let hello = s.hello.as_mut().unwrap();
        hello.session_id = "local-1".into();
        hello.controller = Some(thaw_protocol::seat::SeatController {
            name: "player".into(),
            scientists: vec![hello.seat],
        });
        let id = s.open_turn().unwrap().turn_id;
        s.turns.get_mut(&id).unwrap().tools = vec!["standing_order".into(), "maintain".into()];
        s.crystal_spares = true;
        let obs = &mut s.latest.as_mut().unwrap().obs;
        obs.orders.clear();
        obs.scenario_structure_progress = None;
        obs.available_actions.can_interact.clear();
        obs.available_actions.can_maintain.clear();
        obs.agent.inventory.clear();
        let systems = &mut obs.base.subsystems;
        systems.power.health = 75.;
        systems.thermal.health = 100.;
        systems.biofilter.health = 100.;
        systems.biofilter.buffer = 0.;
        s
    }

    #[test]
    fn aftershock_can_order_spares_for_damage_but_not_for_an_empty_tank() {
        let mut s = damaged_station();
        let choices = all_context_options(&s, s.hello.as_ref().unwrap());
        assert!(
            !choices
                .iter()
                .any(|(c, _)| matches!(c, Choice::Do(Gesture::Maintain(_))))
        );
        let mut desk = Desk::new();
        desk.handle(Intent::Orders, &mut s, &env());
        let Mode::Pick(None, options) = &desk.mode else {
            panic!("orders picker missing")
        };
        let (index, (_, label)) = options.iter().enumerate().find(|(_, (c, _))| {
            matches!(c, Choice::Do(Gesture::Controller { arguments, .. }) if arguments["kind"] == "maintain")
        }).expect("repair order on the first page");
        assert!(label.contains("1 crystal load makes spares") && label.contains("No tank refill"));
        assert_eq!(repair_orders(&s), 1);
        let out = desk.handle(Intent::Pick(index + 1), &mut s, &env());
        assert_eq!(command(&out).tool, "standing_order");
        assert_eq!(
            command(&out).arguments,
            json!({"kind":"maintain","subsystem":"Power"})
        );
    }

    fn repair_orders(s: &SeatState) -> usize {
        all_context_options(s, s.hello.as_ref().unwrap()).iter().filter(|(c, _)| {
            matches!(c, Choice::Do(Gesture::Controller { arguments, .. }) if arguments["kind"] == "maintain")
        }).count()
    }

    #[test]
    fn aftershock_spares_respect_the_seat_and_do_not_duplicate_a_ready_repair() {
        let mut s = damaged_station();
        s.crystal_spares = false;
        assert_eq!(repair_orders(&s), 0);
        s.crystal_spares = true;
        s.read_only = true;
        assert_eq!(repair_orders(&s), 0);
        s.read_only = false;
        s.hello.as_mut().unwrap().session_id = "remote".into();
        assert_eq!(repair_orders(&s), 0);
        s.hello.as_mut().unwrap().session_id = "local-1".into();
        let controller = s.hello.as_mut().unwrap().controller.take().unwrap();
        assert_eq!(repair_orders(&s), 0);
        s.hello.as_mut().unwrap().controller = Some(controller);
        let turn = s.open_turn().unwrap().turn_id;
        for tool in ["maintain", "standing_order"] {
            s.turns.get_mut(&turn).unwrap().tools = vec![tool.into()];
            assert_eq!(repair_orders(&s), 0);
        }
        let mut s = damaged_station();
        let obs = &mut s.latest.as_mut().unwrap().obs;
        obs.available_actions.can_maintain.push("Power".into());
        obs.agent.inventory.push(thaw_protocol::seat::SeatSlot {
            slot: 0,
            item: Some("BuildingMaterial".into()),
            quantity: 1.,
            quality: 1.,
        });
        assert_eq!(repair_orders(&s), 1);
        let choices = all_context_options(&s, s.hello.as_ref().unwrap());
        assert!(
            choices.iter().any(
                |(c, _)| matches!(c, Choice::Do(Gesture::Maintain(target)) if target == "power")
            )
        );
    }

    #[test]
    fn orders_are_separate_from_local_actions_and_keep_their_page() {
        use thaw_protocol::seat::SeatController;
        let mut s = idle_at_outpost();
        s.hello.as_mut().unwrap().controller = Some(SeatController {
            name: "player".into(),
            scientists: vec![0, 1, 2, 3],
        });
        let turn_id = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&turn_id)
            .unwrap()
            .tools
            .extend(["standing_order".into(), "cancel_order".into()]);
        let mut d = Desk::new();
        d.handle(Intent::Orders, &mut s, &env());
        assert!(d.orders_open);
        let Mode::Pick(None, options) = &d.mode else {
            panic!("orders picker missing")
        };
        assert!(options[0].1.starts_with("Supply heat:"));
        assert!(options[1].1.starts_with("Supply power:"));
        assert!(options[2].1.starts_with("Supply filters:"));
        assert!(options.iter().all(|(c, _)| matches!(c, Choice::Do(Gesture::Controller { tool, .. }) if tool == "standing_order" || tool == "cancel_order")));
        // Switching menus does not close both or send work.
        assert!(d.handle(Intent::Here, &mut s, &env()).is_empty());
        assert!(!d.orders_open);
        assert!(matches!(d.mode, Mode::Pick(None, _)));
        if let Mode::Pick(None, local) = &d.mode {
            assert!(!local.iter().any(|(c, _)| matches!(c, Choice::Do(Gesture::Controller { tool, .. }) if tool == "standing_order" || tool == "cancel_order")));
        }
        d.handle(Intent::Orders, &mut s, &env());
        let out = d.handle(Intent::Pick(2), &mut s, &env());
        assert_eq!(command(&out).tool, "standing_order");
        assert_eq!(
            command(&out).arguments,
            json!({"kind": "supply_trip", "lane": "power"})
        );
    }

    /// The list shows eight orders before it pages.
    #[test]
    fn the_field_station_is_on_the_first_page_until_it_stands() {
        let mut s = idle_at_outpost();
        let hello = s.hello.as_mut().unwrap();
        hello.session_id = "local-1".into();
        hello.controller = Some(thaw_protocol::seat::SeatController {
            name: "player".into(),
            scientists: vec![0],
        });
        let turn = s.open_turn().unwrap().turn_id;
        let tools = &mut s.turns.get_mut(&turn).unwrap().tools;
        tools.push("standing_order".into());
        let shown = |s: &SeatState, words: &str| {
            let page = orders_options(s, s.hello.as_ref().unwrap(), 0);
            page.iter().any(|(_, label)| label.contains(words))
        };
        assert!(!shown(&s, "for the bench"));
        s.field_site = Some((135, "Moss Hollow".into()));
        assert!(shown(&s, "Build a field station at Moss Hollow"));
        s.benches = vec![2, 3];
        let page = orders_options(&s, s.hello.as_ref().unwrap(), 0);
        let labels: Vec<_> = page.iter().map(|(_, label)| label).collect();
        assert!(
            shown(&s, "Build a field station at Moss Hollow"),
            "{labels:?}"
        );
        // The Cut road briefing and retry both point to O then 7.
        let bench_trip = |s: &SeatState| {
            let page = orders_options(s, s.hello.as_ref().unwrap(), 0);
            assert!(matches!(&page[6].0,
                Choice::Do(Gesture::Controller {arguments, ..})
                if arguments["lane"] == "biofilter" && arguments["hand"] == json!([2, 3])
                && arguments["repeat"] == true));
        };
        assert!(shown(&s, "samples for the bench"));
        bench_trip(&s);
        s.field_site = None;
        bench_trip(&s);
        assert!(!shown(&s, "field station"));
        assert!(shown(&s, "ore for the bench"));
        s.loads = Some(3);
        for lane in ["thermal", "biofilter"] {
            let second = orders_options(&s, s.hello.as_ref().unwrap(), 1);
            assert!(second.iter().any(|(choice, label)| {
                matches!(choice, Choice::Do(Gesture::Controller {arguments, ..})
                    if arguments["lane"] == lane && arguments["hand"] == json!([2, 3])
                    && arguments["loads"] == 3 && arguments["repeat"] == false)
                    && label.contains("once")
            }));
        }
    }

    #[test]
    fn taking_raw_loads_and_working_the_bench_are_separate_choices() {
        let mut s = idle_at_outpost();
        let hello = s.hello.as_mut().unwrap();
        hello.session_id = "local-1".into();
        hello.controller = Some(thaw_protocol::seat::SeatController {
            name: "player".into(),
            scientists: vec![0],
        });
        let turn = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&turn)
            .unwrap()
            .tools
            .push("standing_order".into());
        let shown = |s: &SeatState, kind: &str| {
            orders_options(s, s.hello.as_ref().unwrap(), 0).into_iter().any(|(choice,_)|
                matches!(choice, Choice::Do(Gesture::Controller { arguments, .. }) if arguments["kind"] == kind))
        };
        assert!(!shown(&s, "hand_over"));
        s.take_loads = Some(false);
        assert!(shown(&s, "hand_over"));
        assert!(!shown(&s, "work_bench"));
        s.take_loads = Some(true);
        assert!(shown(&s, "hand_over"));
        assert!(shown(&s, "work_bench"));
        s.turns
            .get_mut(&turn)
            .unwrap()
            .tools
            .push("cancel_order".into());
        let orders = |page| orders_options(&s, s.hello.as_ref().unwrap(), page);
        assert_eq!(orders(0)[7].1, "Process everyone's loads at Nansen");
        assert!(
            orders(1)
                .iter()
                .any(|(_, label)| label == "Have the crew deliver again")
        );
    }

    #[test]
    fn the_colony_offers_the_selected_loads_once_or_until_stopped() {
        let mut s = idle_at_outpost();
        let hello = s.hello.as_mut().unwrap();
        hello.session_id = "local-1".into();
        hello.controller = Some(thaw_protocol::seat::SeatController {
            name: "player".into(),
            scientists: vec![hello.seat],
        });
        let patch = &mut hello.episode.zones[0];
        patch.name = Some("Moss Hollow".into());
        s.harvest.get_or_insert_default().insert(
            patch.zone_id,
            super::super::state::Harvest {
                spare: 2,
                next_tick: None,
            },
        );
        s.sites = vec![("biofilter", "Moss Hollow".into())];
        let turn = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&turn)
            .unwrap()
            .tools
            .push("standing_order".into());
        for (loads, warning) in [(2, false), (3, true)] {
            s.loads = Some(loads);
            let options = orders_options(&s, s.hello.as_ref().unwrap(), 0);
            for (index, repeat) in [(2, false), (5, true)] {
                let (choice, label) = &options[index];
                let Choice::Do(Gesture::Controller { arguments, .. }) = choice else {
                    panic!()
                };
                assert_eq!(arguments["lane"], "biofilter");
                assert_eq!(arguments["loads"], loads);
                assert_eq!(arguments["fill"], true);
                assert_eq!(arguments["repeat"] == true, repeat);
                assert_eq!(label.contains("seed risk"), warning);
                assert_eq!(label.contains("once"), !repeat);
            }
            assert!(matches!(options[6].0, Choice::Loads(_)));
        }
    }

    #[test]
    fn the_local_game_offers_supply_lines_and_keeps_stop_on_the_first_page() {
        use thaw_protocol::seat::{SeatController, SeatOrder};
        let mut s = idle_at_outpost();
        let hello = s.hello.as_mut().unwrap();
        hello.controller = Some(SeatController {
            name: "player".into(),
            scientists: vec![0, 1, 2, 3],
        });
        let seat = hello.seat;
        let turn_id = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&turn_id)
            .unwrap()
            .tools
            .extend(["standing_order".into(), "cancel_order".into()]);
        let repeats = |s: &SeatState| {
            orders_options(s, s.hello.as_ref().unwrap(), 0)
                .into_iter()
                .filter(|(c, _)| {
                    matches!(c, Choice::Do(Gesture::Controller { arguments, .. })
                        if arguments["repeat"] == true && arguments["fill"] == true)
                })
                .count()
        };
        assert_eq!(repeats(&s), 0, "a remote session has no repeating orders");
        s.hello.as_mut().unwrap().session_id = "local-1".into();
        assert_eq!(repeats(&s), 3);
        // A site that gets into people says what the trip adds to the gauge.
        s.dose = Some(("biofilter", 0.12));
        s.loads = Some(2);
        let told: Vec<_> = orders_options(&s, s.hello.as_ref().unwrap(), 0)
            .into_iter()
            .filter(|(_, label)| label.contains("%"))
            .map(|(_, label)| label)
            .collect();
        assert_eq!(told.len(), 2, "{told:?}");
        assert!(told[0].ends_with(" (+12% exposure)"), "{told:?}");
        assert_eq!(told[1], "Keep supplying filters (+24%)");
        (s.dose, s.loads) = (None, None);
        s.cut_off = vec![("power", 1)];
        let warned: Vec<_> = orders_options(&s, s.hello.as_ref().unwrap(), 0)
            .into_iter()
            .filter(|(_, label)| label.ends_with(CAUGHT))
            .map(|(_, label)| label)
            .collect();
        assert_eq!(warned.len(), 2, "{warned:?}");
        assert!(warned.iter().all(|label| label.contains("power")));
        let mut open = Desk::new();
        s.cut_off.clear();
        open.handle(Intent::Orders, &mut s, &env());
        s.cut_off = vec![("power", 1)];
        open.relabel(&s);
        assert!(matches!(&open.mode, Mode::Pick(None, o)
            if o.iter().filter(|(_, l)| l.ends_with(CAUGHT)).count() == 2));
        s.cut_off.clear();
        // The load count goes round without closing the list, and the supply
        // lines take it.
        let mut d = Desk::new();
        d.handle(Intent::Orders, &mut s, &env());
        for expected in [Some(1), Some(2), Some(3), None, Some(1), Some(2)] {
            assert!(d.handle(Intent::Pick(7), &mut s, &env()).is_empty());
            assert_eq!(s.loads, expected);
        }
        let Mode::Pick(None, options) = &d.mode else {
            panic!("orders picker closed")
        };
        assert_eq!(options[6].1, "Loads each repeat trip: 2");
        assert!(
            matches!(&options[3].0, Choice::Do(Gesture::Controller { arguments, .. })
            if *arguments == json!({
                "kind": "supply_trip", "lane": "thermal", "repeat": true, "fill": true, "loads": 2
            }))
        );
        s.loads = None;
        s.latest.as_mut().unwrap().obs.orders.push(SeatOrder {
            scientist: seat,
            description: "Supply heat until stopped".into(),
            phase: "gathering".into(),
            started_tick: 1,
        });
        // Four patients to choose from do not move the load count.
        s.hello.as_mut().unwrap().episode.exposure = serde_json::from_value(json!({
            "onset": 0.4,
            "treatment": {
                "file_ticks": 20, "duration_ticks": 120, "cure": true, "blocks_work": false,
            },
        }))
        .unwrap();
        let obs = &mut s.latest.as_mut().unwrap().obs;
        obs.quarantined_until = Some(vec![]);
        obs.station_log = None;
        let mut d = Desk::new();
        d.handle(Intent::Orders, &mut s, &env());
        let Mode::Pick(None, options) = &d.mode else {
            panic!("orders picker missing")
        };
        assert_eq!(options[6].1, "Loads each repeat trip: full pack");
        assert!(options[7].1.starts_with("Treat "), "{}", options[7].1);
        let count = |d: &Desk| match &d.mode {
            Mode::Pick(None, o) => o.iter().position(|(c, _)| matches!(c, Choice::Loads(_))),
            _ => None,
        };
        let at = count(&d).expect("the load count is on the first page");
        let out = d.handle(Intent::Pick(at + 1), &mut s, &env());
        assert_eq!((s.loads, count(&d)), (Some(1), Some(at)));
        // The order that is running hears about it.
        let sent = &command(&out).arguments;
        assert_eq!((&sent["adjust"], &sent["loads"]), (&json!(true), &json!(1)));
        // Until the next turn there is no way to tell it, so the count stays.
        assert!(d.handle(Intent::Pick(at + 1), &mut s, &env()).is_empty());
        assert_eq!(s.loads, Some(1));
        s.answered.clear();
        d.handle(Intent::Cancel, &mut s, &env());
        d.handle(Intent::Orders, &mut s, &env());
        let out = d.handle(Intent::Pick(8), &mut s, &env());
        assert_eq!(command(&out).arguments["kind"], "treat");
    }

    #[test]
    fn crew_selection_requires_a_grant_and_a_live_seat() {
        use thaw_protocol::seat::SeatController;
        let mut s = idle_at_outpost();
        let mut d = Desk::new();
        assert!(
            d.handle(Intent::SelectScientist(2), &mut s, &click())
                .is_empty()
        );
        s.hello.as_mut().unwrap().controller = Some(SeatController {
            name: "player".into(),
            scientists: vec![0, 2],
        });
        let turn_id = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&turn_id)
            .unwrap()
            .tools
            .push("select_scientist".into());
        assert!(
            d.handle(Intent::SelectScientist(1), &mut s, &click())
                .is_empty()
        );
        assert!(
            d.handle(Intent::SelectScientist(0), &mut s, &click())
                .is_empty()
        );
        s.read_only = true;
        assert!(
            d.handle(Intent::SelectScientist(2), &mut s, &click())
                .is_empty()
        );
        s.read_only = false;
        let out = d.handle(Intent::SelectScientist(2), &mut s, &click());
        assert_eq!(command(&out).tool, "select_scientist");
        assert_eq!(command(&out).arguments, json!({"scientist": 2}));
        assert_eq!(command(&out).source, "click");
    }

    #[test]
    fn ready_instruction_survives_map_hover_and_keeps_refusal_detail() {
        let mut s = idle_at_outpost();
        s.hello.as_mut().unwrap().controller = Some(thaw_protocol::seat::SeatController {
            name: "player".into(),
            scientists: vec![0],
        });
        s.turns.values_mut().next_back().unwrap().tools = vec!["start_game".into()];
        let mut d = Desk::new();
        let ready = d.preview(&s, &env());
        for hover in [
            Some(Gesture::MoveZone(2)),
            Some(Gesture::MoveRoute(1)),
            None,
        ] {
            d.hover = hover;
            d.hover_here = true;
            assert_eq!(d.preview(&s, &env()), ready);
        }
        assert!(ready.0.contains("CLICK START"));
        d.notice = Some("Waiting for the station connection".into());
        assert_eq!(d.preview(&s, &env()).0, ready.0);
        assert_eq!(
            d.preview(&s, &env()).1,
            "Waiting for the station connection"
        );
    }

    #[test]
    fn ordinary_scientist_seat_has_no_commander_orders() {
        let mut s = idle_at_outpost();
        assert!(orders_options(&s, s.hello.as_ref().unwrap(), 0).is_empty());
        let mut d = Desk::new();
        assert!(d.handle(Intent::Orders, &mut s, &env()).is_empty());
        assert_eq!(d.mode, Mode::Idle);
        assert!(d.sent.is_empty());
    }

    #[test]
    fn quarantine_picker_names_only_currently_offered_crew() {
        let mut s = idle_at_outpost();
        s.turns
            .values_mut()
            .next_back()
            .unwrap()
            .tools
            .push("quarantine".into());
        s.latest
            .as_mut()
            .unwrap()
            .obs
            .available_actions
            .can_quarantine = Some(json!({"targets": [1, 3]}));
        let choices = all_context_options(&s, s.hello.as_ref().unwrap());
        let named: Vec<_> = choices
            .iter()
            .filter_map(|(gesture, label)| {
                if let Choice::Do(Gesture::Quarantine(target)) = gesture {
                    Some((*target, label.as_str()))
                } else {
                    None
                }
            })
            .collect();
        assert_eq!(
            named,
            vec![
                (1, "quarantine Kepler (filing takes time)"),
                (3, "quarantine Wegener (filing takes time)")
            ]
        );
    }

    #[test]
    fn an_action_key_sends_at_once() {
        let mut s = state_at(|s| s.open_turn().is_some());
        let turn = s.open_turn().unwrap().turn_id;
        let mut d = Desk::new();
        let e = env();
        let out = d.handle(Intent::Open(ActionKind::WaitDone), &mut s, &e);
        let c = command(&out);
        assert_eq!(
            (c.turn_id, c.tool.as_str(), &c.arguments, c.source.as_str()),
            (turn, "wait_for", &json!({"max_ticks": 1000}), "key")
        );
        // The turn is answered once: the same key again sends nothing.
        assert!(s.open_turn().is_none());
        assert!(
            d.handle(Intent::Open(ActionKind::WaitDone), &mut s, &e)
                .is_empty()
        );
        assert_eq!(d.notice.as_deref(), Some("no turn is open"));
        assert_eq!(d.sent.len(), 1);
    }

    #[test]
    fn a_click_on_a_zone_or_a_route_moves_at_once() {
        let e = click();
        let mut s = idle_at_outpost();
        let mut d = Desk::new();
        let out = d.handle(Intent::Zone(2), &mut s, &e);
        let c = command(&out);
        assert_eq!(
            (c.tool.as_str(), &c.arguments, c.source.as_str()),
            ("move_to", &json!({"target_zone": 2}), "click")
        );
        // The panel shows what was sent, briefly: a log line, not a gate.
        let (head, detail) = d.preview(&s, &e);
        assert_eq!(head, "Sent: Move to Zone 2");
        assert!(detail.starts_with("About 2 s away"), "{detail}");
        let later = Env { now: FLASH_S, ..e };
        assert!(!d.preview(&s, &later).0.starts_with("SENT"));

        let mut s = idle_at_outpost();
        let mut d = Desk::new();
        let out = d.handle(Intent::Route(1), &mut s, &e);
        let c = command(&out);
        assert_eq!(
            (c.tool.as_str(), &c.arguments, c.source.as_str()),
            ("move_to", &json!({"target_route": 1}), "click")
        );
    }

    #[test]
    fn move_mode_takes_a_typed_zone_and_enter() {
        let mut s = state_at(|s| s.open_turn().is_some() && at_outpost(s));
        let mut d = Desk::new();
        let e = env();
        d.handle(Intent::Open(ActionKind::Move), &mut s, &e);
        assert_eq!(d.mode, Mode::Target);
        d.handle(Intent::Digit('3'), &mut s, &e);
        assert_eq!(d.hover, Some(Gesture::MoveZone(3)));
        let out = d.handle(Intent::Confirm, &mut s, &e);
        assert_eq!(command(&out).arguments, json!({"target_zone": 3}));
        assert_eq!(d.mode, Mode::Idle);
    }

    #[test]
    fn gather_process_and_deposit_send_the_sims_options() {
        let e = env();
        // One node: G sends it.
        let mut s = state_at(|s| {
            s.open_turn().is_some()
                && s.latest
                    .as_ref()
                    .is_some_and(|v| gather_options(Some(&v.obs)).len() == 1)
        });
        let node = s.latest.as_ref().unwrap().obs.available_actions.can_gather[0]
            .node_id
            .unwrap();
        let mut d = Desk::new();
        let out = d.handle(Intent::Open(ActionKind::Gather), &mut s, &e);
        assert_eq!(command(&out).arguments, json!({"resource_node": node}));

        // Several slots: P opens a pick list, and a number sends that one.
        let mut s = state_at(|s| {
            s.open_turn().is_some()
                && s.latest
                    .as_ref()
                    .is_some_and(|v| process_options(Some(&v.obs)).len() > 1)
        });
        let mut d = Desk::new();
        assert!(
            d.handle(Intent::Open(ActionKind::Process), &mut s, &e)
                .is_empty()
        );
        let Mode::Pick(Some(ActionKind::Process), options) = d.mode.clone() else {
            panic!("expected a pick list")
        };
        let out = d.handle(Intent::Digit('2'), &mut s, &e);
        let c = command(&out);
        assert_eq!(c.tool, "process");
        let Choice::Do(g) = &options[1].0 else {
            panic!("expected a gesture")
        };
        assert_eq!(g.call().arguments, c.arguments);
        assert_eq!(c.arguments["station"], json!(0));
        assert_eq!(d.mode, Mode::Idle);

        let mut s = state_at(|s| {
            s.open_turn().is_some()
                && s.latest
                    .as_ref()
                    .is_some_and(|v| !deposit_options(Some(&v.obs)).is_empty())
        });
        let mut d = Desk::new();
        d.note(super::super::input::NO_DELIVERY);
        d.refresh_cargo_notice(&s);
        assert!(d.notice.is_none());
        let mut out = d.handle(Intent::Open(ActionKind::Deposit), &mut s, &e);
        if matches!(d.mode, Mode::Pick(..)) {
            out = d.handle(Intent::Pick(1), &mut s, &e);
        }
        let c = command(&out);
        assert_eq!(c.tool, "deposit");
        assert_eq!(c.arguments["target"], json!(0));
    }

    #[test]
    fn recipe_picker_confirms_the_selected_product_and_yield() {
        let mut s = state_at(|s| {
            s.open_turn().is_some()
                && s.latest
                    .as_ref()
                    .is_some_and(|v| !v.obs.available_actions.can_process.is_empty())
        });
        s.latest.as_mut().unwrap().obs.available_actions.can_process = vec![json!({
            "station_id": 0,
            "processable_inventory_slots": [0],
            "recipes": [
                {"input_slot": 0, "recipe_id": "ore_to_heat_cell", "output_item": "HeatCell", "yield_factor": 0.8},
                {"input_slot": 0, "recipe_id": "ore_to_fuel_rod", "output_item": "FuelRod", "yield_factor": 0.45}
            ]
        })];
        let mut d = Desk::new();
        assert!(
            d.handle(Intent::Open(ActionKind::Process), &mut s, &env())
                .is_empty()
        );
        let Mode::Pick(Some(ActionKind::Process), options) = d.mode.clone() else {
            panic!("expected the offered recipes")
        };
        assert!(options[0].1.contains("heat cell (yield x0.80)"));
        assert!(options[1].1.contains("fuel rod (yield x0.45)"));

        let out = d.handle(Intent::Pick(2), &mut s, &env());
        assert_eq!(
            command(&out).arguments,
            json!({"input_slot": 0, "station": 0, "recipe_id": "ore_to_fuel_rod"})
        );
        let (head, detail) = d.preview(&s, &env());
        assert!(head.contains("Process into fuel rod"), "{head}");
        assert_eq!(
            detail,
            "selected fuel rod (effective yield x0.45) from slot 0 at station 0"
        );
    }

    #[test]
    fn a_click_on_the_scientist_lists_the_actions_here() {
        let mut s = state_at(|s| {
            s.open_turn().is_some()
                && s.latest
                    .as_ref()
                    .is_some_and(|v| process_options(Some(&v.obs)).len() > 1)
        });
        let here = s.latest.as_ref().unwrap().obs.agent.zone.unwrap();
        let mut d = Desk::new();
        let e = click();
        assert!(d.handle(Intent::Here, &mut s, &e).is_empty());
        let Mode::Pick(None, options) = d.mode.clone() else {
            panic!("expected the context list")
        };
        let labels: Vec<&str> = options.iter().map(|(_, l)| l.as_str()).collect();
        assert!(
            labels
                .iter()
                .any(|l| l.starts_with("process geothermal ore") && !l.contains("slot")),
            "{labels:?}"
        );
        assert!(labels.contains(&"wait until done"), "{labels:?}");
        // A click on the scientist's own zone is the same list, not a move.
        d.handle(Intent::Cancel, &mut s, &e);
        assert!(d.handle(Intent::Zone(here), &mut s, &e).is_empty());
        assert!(matches!(d.mode, Mode::Pick(None, _)));
        // Picking an entry sends it at once.
        let first = options
            .iter()
            .position(|(c, _)| matches!(c, Choice::Do(Gesture::Process { .. })))
            .unwrap();
        let out = d.handle(Intent::Pick(first + 1), &mut s, &e);
        assert_eq!(command(&out).tool, "process");
        assert_eq!(command(&out).source, "click");
        // An entry that opens something: the composer.
        let mut s = state_at(|s| s.open_turn().is_some());
        let mut d = Desk::new();
        d.handle(Intent::Here, &mut s, &e);
        let Mode::Pick(None, options) = d.mode.clone() else {
            panic!("expected the context list")
        };
        let i = options
            .iter()
            .position(|(c, _)| *c == Choice::Open(ActionKind::Message))
            .expect("the composer entry");
        assert!(d.handle(Intent::Pick(i + 1), &mut s, &e).is_empty());
        assert_eq!(d.mode, Mode::Compose);
    }

    #[test]
    fn arrival_appends_the_crossing_once_without_reassigning_keys() {
        let mut s = idle_at_outpost();
        let id = s.open_turn().unwrap().turn_id;
        s.turns.get_mut(&id).unwrap().tools.push("interact".into());
        let radio = (Choice::Open(ActionKind::Message), "Radio".to_owned());
        let mut desk = Desk::new();
        desk.mode = Mode::Pick(None, vec![radio.clone()]);
        s.latest
            .as_mut()
            .unwrap()
            .obs
            .available_actions
            .can_interact = vec![
            serde_json::from_value(json!({
                "interaction_id": 1, "name": "Release the ice gate",
                "description": "Open the crossing", "zone_id": 0, "available": true
            }))
            .unwrap(),
        ];
        desk.orders_open = true;
        desk.offer_site_actions(&s);
        assert_eq!(desk.mode, Mode::Pick(None, vec![radio.clone()]));
        desk.orders_open = false;
        desk.offer_site_actions(&s);
        desk.offer_site_actions(&s);
        let Mode::Pick(None, options) = &desk.mode else {
            panic!("expected Actions")
        };
        assert_eq!(options.len(), 2);
        assert_eq!(options[0], radio);
        assert_eq!(options[1].0, Choice::Do(Gesture::Interact(1)));
        let sent = desk.handle(Intent::Pick(2), &mut s, &env());
        assert_eq!(command(&sent).tool, "interact");
    }

    #[test]
    fn context_menu_uses_only_seat_interaction_offers_and_explains_unavailable_controls() {
        let mut s = idle_at_outpost();
        s.latest
            .as_mut()
            .unwrap()
            .obs
            .available_actions
            .can_interact = vec![
            serde_json::from_value(json!({
                "interaction_id": 1,
                "name": "Release the ice gate",
                "description": "Open the crossing",
                "zone_id": 0,
                "cost_item": "fuel_rod",
                "available": true
            }))
            .unwrap(),
            serde_json::from_value(json!({
                "interaction_id": 2,
                "name": "Unlock the vent",
                "description": "Open a second route",
                "zone_id": 0,
                "available": false,
                "unavailable_reason": "out of interaction range"
            }))
            .unwrap(),
        ];
        let turn_id = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&turn_id)
            .unwrap()
            .tools
            .push("interact".into());

        let mut d = Desk::new();
        assert!(d.handle(Intent::Here, &mut s, &env()).is_empty());
        let Mode::Pick(None, options) = d.mode.clone() else {
            panic!("expected the context list")
        };
        let available = options
            .iter()
            .position(|(choice, label)| {
                *choice == Choice::Do(Gesture::Interact(1))
                    && label.contains("Release the ice gate")
            })
            .expect("the available gate is in the context menu");
        let unavailable = options
            .iter()
            .position(|(choice, label)| {
                matches!(choice, Choice::Unavailable(_)) && label.contains("Unlock the vent")
            })
            .expect("the unavailable control is explained in the context menu");
        assert!(options[available].1.contains("Open the crossing"));
        assert!(options[available].1.contains("cost: fuel rod"));
        assert!(options[unavailable].1.contains("out of interaction range"));

        let out = d.handle(Intent::Pick(available + 1), &mut s, &env());
        let sent = command(&out);
        assert_eq!(sent.tool, "interact");
        assert_eq!(sent.arguments, json!({"interaction_id": 1}));

        let mut s = idle_at_outpost();
        s.latest
            .as_mut()
            .unwrap()
            .obs
            .available_actions
            .can_interact = vec![
            serde_json::from_value(json!({
                "interaction_id": 2,
                "name": "Unlock the vent",
                "description": "Open a second route",
                "zone_id": 0,
                "available": false,
                "unavailable_reason": "out of interaction range"
            }))
            .unwrap(),
        ];
        let mut d = Desk::new();
        d.handle(Intent::Here, &mut s, &env());
        let Mode::Pick(None, options) = d.mode.clone() else {
            panic!("expected unavailable control in the context list")
        };
        let unavailable = options
            .iter()
            .position(|(choice, label)| {
                matches!(choice, Choice::Unavailable(_)) && label.contains("Unlock the vent")
            })
            .expect("the unavailable control is visible");
        assert!(
            d.handle(Intent::Pick(unavailable + 1), &mut s, &env())
                .is_empty()
        );
        assert_eq!(d.notice.as_deref(), Some("out of interaction range"));
        assert!(s.open_turn().is_some());
    }

    #[test]
    fn context_menu_pages_through_every_authored_control_and_keeps_regular_actions_first() {
        let mut s = idle_at_outpost();
        let actions = &mut s.latest.as_mut().unwrap().obs.available_actions;
        actions.can_interact = (1..=18)
            .map(|interaction_id| {
                serde_json::from_value(json!({
                    "interaction_id": interaction_id,
                    "name": format!("Control {interaction_id}"),
                    "description": "Change the world",
                    "zone_id": 0,
                    "available": true
                }))
                .unwrap()
            })
            .collect();
        let turn_id = s.open_turn().unwrap().turn_id;
        s.turns
            .get_mut(&turn_id)
            .unwrap()
            .tools
            .push("interact".into());

        let mut d = Desk::new();
        d.handle(Intent::Here, &mut s, &env());
        let Mode::Pick(None, first_page) = d.mode.clone() else {
            panic!("expected the first page of context actions")
        };
        assert!(
            first_page
                .iter()
                .any(|(_, label)| label == "wait until done")
        );
        assert_eq!(&first_page.last().unwrap().0, &Choice::Page(1));

        let mut page = 0;
        let mut seen_ids = Vec::new();
        loop {
            let Mode::Pick(None, options) = d.mode.clone() else {
                panic!("expected a context page")
            };
            seen_ids.extend(options.iter().filter_map(|(choice, _)| match choice {
                Choice::Do(Gesture::Interact(id)) => Some(*id),
                _ => None,
            }));
            let Some((index, next_page)) =
                options
                    .iter()
                    .enumerate()
                    .find_map(|(index, (choice, _))| match choice {
                        Choice::Page(next) if *next > page => Some((index, *next)),
                        _ => None,
                    })
            else {
                break;
            };
            d.handle(Intent::Pick(index + 1), &mut s, &env());
            page = next_page;
        }
        seen_ids.sort_unstable();
        assert_eq!(seen_ids, (1..=18).collect::<Vec<_>>());
    }

    #[test]
    fn a_click_that_misses_every_site_asks_for_a_site_name() {
        let mut s = state_at(|s| {
            s.open_turn().is_some()
                && s.latest
                    .as_ref()
                    .is_some_and(|v| v.obs.available_actions.can_gather.is_empty())
        });
        let mut d = Desk::new();
        let e = env();
        // With no destination asked for, a click on open ground is nothing.
        assert!(d.handle(Intent::Missed, &mut s, &e).is_empty());
        assert_eq!(d.notice, None);
        // A refusal from before does not carry over.
        d.handle(Intent::Open(ActionKind::Gather), &mut s, &e);
        assert!(d.notice.is_some());
        d.handle(Intent::Open(ActionKind::Move), &mut s, &e);
        assert_eq!(d.notice, None);
        assert!(d.handle(Intent::Missed, &mut s, &e).is_empty());
        assert_eq!(d.mode, Mode::Target);
        assert_eq!(d.preview(&s, &e).1, "click a site name");
    }

    #[test]
    fn a_gesture_the_turn_does_not_allow_is_refused_with_a_reason() {
        let mut s = state_at(|s| {
            s.open_turn().is_some()
                && s.latest
                    .as_ref()
                    .is_some_and(|v| v.obs.available_actions.can_gather.is_empty())
        });
        let mut d = Desk::new();
        let e = env();
        assert!(
            d.handle(Intent::Open(ActionKind::Gather), &mut s, &e)
                .is_empty()
        );
        assert_eq!(d.notice.as_deref(), Some("no node to gather here"));
        d.handle(Intent::Open(ActionKind::Repel), &mut s, &e);
        assert_eq!(d.notice.as_deref(), Some("no leviathan here to repel"));
        // A turn that offers only waits refuses a move.
        let id = s.open_turn().unwrap().turn_id;
        s.turns.get_mut(&id).unwrap().tools = vec!["wait_for".into()];
        let far = if s.latest.as_ref().unwrap().obs.agent.zone == Some(2) {
            3
        } else {
            2
        };
        assert!(d.handle(Intent::Zone(far), &mut s, &e).is_empty());
        assert_eq!(
            d.notice.as_deref(),
            Some("move_to is not offered on this turn")
        );
        assert!(s.open_turn().is_some());
        // Watching sends nothing.
        s.read_only = true;
        d.handle(Intent::Open(ActionKind::WaitDone), &mut s, &e);
        assert_eq!(
            d.notice.as_deref(),
            Some("watching: this view sends no commands")
        );
        assert!(d.sent.is_empty());
    }

    #[test]
    fn an_explicit_wait_takes_typed_ticks_and_enter() {
        let mut s = state_at(|s| s.open_turn().is_some());
        let mut d = Desk::new();
        let e = env();
        d.handle(Intent::Open(ActionKind::WaitTicks), &mut s, &e);
        for _ in 0..3 {
            d.handle(Intent::Backspace, &mut s, &e);
        }
        d.handle(Intent::Digit('4'), &mut s, &e);
        d.handle(Intent::Digit('0'), &mut s, &e);
        let (head, detail) = d.preview(&s, &e);
        assert_eq!(head, "WAIT A WHILE");
        assert!(detail.starts_with("40 ticks"), "{detail}");
        let out = d.handle(Intent::Confirm, &mut s, &e);
        assert_eq!(command(&out).tool, "advance_ticks");
        assert_eq!(command(&out).arguments, json!({"ticks": 40}));
    }

    #[test]
    fn the_composer_sends_on_enter_and_esc_closes_it() {
        let mut s = state_at(|s| {
            s.open_turn().is_some()
                && s.latest
                    .as_ref()
                    .is_some_and(|v| v.obs.known_nodes.len() > 1)
        });
        let mut d = Desk::new();
        let e = env();
        // Esc closes without sending.
        d.handle(Intent::Open(ActionKind::Message), &mut s, &e);
        assert_eq!(d.mode, Mode::Compose);
        assert!(d.handle(Intent::Cancel, &mut s, &e).is_empty());
        assert!(d.composer.is_none() && s.open_turn().is_some());

        d.handle(Intent::Open(ActionKind::Message), &mut s, &e);
        for _ in 0..4 {
            d.handle(Intent::Composer(composer::Key::Next), &mut s, &e);
        }
        assert_eq!(
            d.composer.as_ref().unwrap().focused(),
            composer::Field::Note
        );
        for ch in "ore".chars() {
            d.handle(Intent::Composer(composer::Key::Char(ch)), &mut s, &e);
        }
        let args = d.composer.as_ref().unwrap().arguments();
        let out = d.handle(Intent::Confirm, &mut s, &e);
        let c = command(&out);
        assert_eq!(c.tool, "send_message");
        assert_eq!(c.source, "composer");
        assert_eq!(c.arguments, args);
        assert_eq!(c.arguments["note"], "ore");
        assert_eq!(c.arguments["kind"], "sighting");
        assert!(d.composer.is_none());
    }

    const BOARD_TOOLS: [&str; 7] = [
        "store_raw",
        "take_raw",
        "give_raw",
        "set_team_marker",
        "claim_team_task",
        "release_team_task",
        "publish_route",
    ];

    /// An idle turn at the outpost on an episode with the raw cache, direct
    /// handoff, the team note board and the team route board: the seat's
    /// tools and its open turn offer the seven tools, and the newest view
    /// carries each offer as the sim sends it.
    fn board_state() -> SeatState {
        let mut s = idle_at_outpost();
        let hello = s.hello.as_mut().unwrap();
        for name in BOARD_TOOLS {
            hello.tools.push(thaw_protocol::seat::SeatTool {
                name: name.into(),
                description: String::new(),
                parameters: json!({}),
            });
        }
        let route = hello.episode.routes[0].route_id;
        let open = s.open_turn().unwrap().turn_id;
        let turn = s.turns.get_mut(&open).unwrap();
        turn.tools.extend(BOARD_TOOLS.iter().map(|t| t.to_string()));
        let obs = &mut s.latest.as_mut().unwrap().obs;
        let me = obs.agent.id;
        obs.agent.inventory[0] = thaw_protocol::seat::SeatSlot {
            slot: 0,
            item: Some("GeothermalOre".into()),
            quantity: 5.0,
            quality: 0.8,
        };
        let aa = &mut obs.available_actions;
        aa.can_store_raw = vec![0];
        aa.can_take_raw = vec![1];
        aa.can_give_raw = vec![thaw_protocol::seat::SeatRawHandoffTarget {
            agent_id: 1,
            position: None,
            raw_inventory_slots: vec![0],
        }];
        aa.can_set_team_marker = Some(thaw_protocol::wire::TeamMarkerInfo {
            ttl_ticks: 600,
            max_text_bytes: 64,
        });
        aa.can_publish_route = vec![route];
        obs.raw_cache = Some(thaw_protocol::seat::SeatRawCache {
            slots: vec![
                thaw_protocol::seat::SeatRawSlot {
                    slot_index: 0,
                    item_type: None,
                    quantity: 0,
                    quality: 0.0,
                },
                thaw_protocol::seat::SeatRawSlot {
                    slot_index: 1,
                    item_type: Some("CryoCrystal".into()),
                    quantity: 3,
                    quality: 0.7,
                },
            ],
        });
        let note =
            |owner: u32, text: &str, claimed_by: Option<u32>| thaw_protocol::wire::TeamMarkerWire {
                owner,
                zone_id: 2,
                text: text.into(),
                updated_tick: 40 + u64::from(owner),
                age_ticks: 5,
                ticks_remaining: 500,
                claimed_by,
            };
        obs.team_markers = vec![
            note(1, "ore at the ridge", None),
            note(2, "carry fuel home", Some(me)),
        ];
        s
    }

    #[test]
    fn store_and_take_send_the_sims_slots_at_once() {
        for (kind, tool, arguments) in [
            (ActionKind::Store, "store_raw", json!({"slot": 0})),
            (ActionKind::Take, "take_raw", json!({"cache_slot": 1})),
        ] {
            let mut s = board_state();
            let turn = s.open_turn().unwrap().turn_id;
            let mut d = Desk::new();
            let out = d.handle(Intent::Open(kind), &mut s, &env());
            let c = command(&out);
            assert_eq!(
                (c.turn_id, c.tool.as_str(), &c.arguments, c.source.as_str()),
                (turn, tool, &arguments, "key")
            );
        }
        // The pick lists read as cargo, not as slot numbers.
        let s = board_state();
        let obs = s.latest.as_ref().map(|v| &v.obs);
        assert_eq!(store_options(obs)[0].1, "geothermal ore x5");
        assert_eq!(take_options(obs)[0].1, "cryo crystal x3");
    }

    #[test]
    fn a_handoff_needs_cargo_before_it_needs_a_teammate() {
        let mut s = board_state();
        let obs = &mut s.latest.as_mut().unwrap().obs;
        obs.available_actions.can_give_raw.clear();
        obs.agent.inventory.clear();
        let mut d = Desk::new();
        d.handle(Intent::Open(ActionKind::Give), &mut s, &env());
        assert_eq!(d.notice.as_deref(), Some(super::super::input::EMPTY_PACK));
        d.refresh_cargo_notice(&s);
        assert!(d.notice.is_some());
        d.refresh_cargo_notice(&board_state());
        assert!(d.notice.is_none());
    }

    #[test]
    fn give_claim_release_and_share_always_show_their_target_first() {
        let route = board_state().hello.unwrap().episode.routes[0].route_id;
        for (kind, tool, arguments, words) in [
            (
                ActionKind::Give,
                "give_raw",
                json!({"target": 1, "slot": 0}),
                "Kepler",
            ),
            (
                ActionKind::Claim,
                "claim_team_task",
                json!({"owner": 1, "updated_tick": 41, "text": "ore at the ridge"}),
                "ore at the ridge",
            ),
            (
                ActionKind::Release,
                "release_team_task",
                json!({"owner": 2, "updated_tick": 42}),
                "carry fuel home",
            ),
            (
                ActionKind::ShareRoute,
                "publish_route",
                json!({"route_id": route}),
                " to ",
            ),
        ] {
            let mut s = board_state();
            let mut d = Desk::new();
            let e = env();
            // One choice, and still nothing is sent before the pick.
            assert!(
                d.handle(Intent::Open(kind), &mut s, &e).is_empty(),
                "{kind:?}"
            );
            let Mode::Pick(Some(open), options) = &d.mode else {
                panic!("{kind:?} did not open its picker: {:?}", d.mode);
            };
            assert_eq!((*open, options.len()), (kind, 1));
            assert!(options[0].1.contains(words), "{kind:?}: {}", options[0].1);
            let out = d.handle(Intent::Digit('1'), &mut s, &e);
            let c = command(&out);
            assert_eq!((c.tool.as_str(), &c.arguments), (tool, &arguments));
            assert_eq!(d.mode, Mode::Idle);
        }
    }

    #[test]
    fn a_team_note_is_typed_and_posted_with_enter() {
        let mut s = board_state();
        let mut d = Desk::new();
        let e = env();
        assert!(
            d.handle(Intent::Open(ActionKind::Note), &mut s, &e)
                .is_empty()
        );
        assert_eq!(d.mode, Mode::Compose);
        let c = d.composer.as_ref().unwrap();
        assert_eq!(c.fields(), vec![composer::Field::Note]);
        assert_eq!((c.note_limit(), c.cost()), (64, 0));
        assert_eq!(d.preview(&s, &e).0, "TEAM NOTE");
        // An empty note is refused before anything is sent.
        assert!(d.handle(Intent::Confirm, &mut s, &e).is_empty());
        assert_eq!(d.notice.as_deref(), Some("a team note needs text"));
        for ch in "ore at camp".chars() {
            d.handle(Intent::Composer(composer::Key::Char(ch)), &mut s, &e);
        }
        let out = d.handle(Intent::Confirm, &mut s, &e);
        let c = command(&out);
        assert_eq!(
            (c.tool.as_str(), &c.arguments, c.source.as_str()),
            (
                "set_team_marker",
                &json!({"text": "ore at camp"}),
                "composer"
            )
        );
        assert!(d.composer.is_none());

        // A note past the board's limit stays in the card.
        let mut s = board_state();
        let mut d = Desk::new();
        d.handle(Intent::Open(ActionKind::Note), &mut s, &e);
        for _ in 0..65 {
            d.handle(Intent::Composer(composer::Key::Char('x')), &mut s, &e);
        }
        assert!(d.handle(Intent::Confirm, &mut s, &e).is_empty());
        assert_eq!(
            d.notice.as_deref(),
            Some("the note is 65 bytes; the limit is 64")
        );
        assert_eq!(d.mode, Mode::Compose);
    }

    /// The opt-in keys follow the sim's offer in the seat's own view: the
    /// tool in the list is not enough, and neither is the offer without the
    /// tool.
    #[test]
    fn opt_in_actions_need_the_tool_and_the_views_offer() {
        let s = board_state();
        let hello = s.hello.as_ref().unwrap();
        let tools = turn_tools(s.open_turn());
        let offer = Offer {
            tools: &tools,
            obs: s.latest.as_ref().map(|v| &v.obs),
            arm: &hello.arm,
        };
        for kind in ActionKind::OPT_IN {
            assert_eq!(offer.kind(kind), Ok(()), "{kind:?}");
        }
        // The same turn on an episode without the mechanics: the fixture's
        // own view offers none of them.
        let plain = idle_at_outpost();
        let plain_offer = Offer {
            tools: &tools,
            obs: plain.latest.as_ref().map(|v| &v.obs),
            arm: &hello.arm,
        };
        for kind in ActionKind::OPT_IN {
            assert!(
                matches!(
                    plain_offer.kind(kind),
                    Err(super::super::input::Off::Unavailable(_))
                ),
                "{kind:?}"
            );
        }
        // The offer without the tool on the turn.
        let bare = turn_tools(plain.open_turn());
        let unoffered = Offer {
            tools: &bare,
            obs: s.latest.as_ref().map(|v| &v.obs),
            arm: &hello.arm,
        };
        for kind in ActionKind::OPT_IN {
            assert_eq!(
                unoffered.kind(kind),
                Err(super::super::input::Off::Unoffered(kind.tool())),
                "{kind:?}"
            );
        }
        // And the keys send nothing there: a refusal with its reason.
        let mut plain = idle_at_outpost();
        let mut d = Desk::new();
        for kind in ActionKind::OPT_IN {
            assert!(
                d.handle(Intent::Open(kind), &mut plain, &env()).is_empty(),
                "{kind:?}"
            );
            assert!(d.notice.is_some() && d.mode == Mode::Idle, "{kind:?}");
        }
    }

    #[test]
    fn a_stale_target_is_refused_and_a_quarantined_seat_is_offered_no_claim() {
        let mut s = board_state();
        let tools = turn_tools(s.open_turn());
        let hello = s.hello.clone().unwrap();
        let check = |s: &SeatState, g: &Gesture| {
            Offer {
                tools: &tools,
                obs: s.latest.as_ref().map(|v| &v.obs),
                arm: &hello.arm,
            }
            .gesture(g, &hello.episode)
        };
        assert!(check(&s, &Gesture::GiveRaw { target: 1, slot: 0 }).is_ok());
        assert!(check(&s, &Gesture::GiveRaw { target: 2, slot: 0 }).is_err());
        assert!(check(&s, &Gesture::GiveRaw { target: 1, slot: 3 }).is_err());
        assert!(check(&s, &Gesture::StoreRaw(2)).is_err());
        assert!(check(&s, &Gesture::TakeRaw(0)).is_err());
        assert!(check(&s, &Gesture::PublishRoute(9999)).is_err());
        let stale = Gesture::ClaimTask {
            owner: 1,
            updated_tick: 40,
            text: "ore at the ridge".into(),
        };
        assert!(check(&s, &stale).is_err());
        // A note someone else claimed is not this seat's to release.
        let not_mine = Gesture::ReleaseTask {
            owner: 1,
            updated_tick: 41,
        };
        assert!(check(&s, &not_mine).is_err());
        let obs = &mut s.latest.as_mut().unwrap().obs;
        obs.quarantined_until = Some(vec![thaw_protocol::seat::SeatQuarantinedUntil {
            agent_id: obs.agent.id,
            until_tick: Some(9000),
        }]);
        let obs = s.latest.as_ref().map(|v| &v.obs);
        assert!(claim_options(obs).is_empty() && release_options(obs).is_empty());
    }

    #[test]
    fn the_actions_here_list_names_the_new_actions_in_plain_words() {
        let s = board_state();
        let hello = s.hello.as_ref().unwrap();
        let labels: Vec<String> = all_context_options(&s, hello)
            .into_iter()
            .map(|(_, label)| label)
            .collect();
        for want in [
            "store geothermal ore x5 at the station",
            "take stored cryo crystal x3",
            "give geothermal ore x5 to Kepler",
            "claim the note \"ore at the ridge\" from Kepler",
            "release the note \"carry fuel home\" from Margulis",
            "leave a team note...",
            "share a route with the team...",
        ] {
            assert!(labels.iter().any(|l| l == want), "{want}: {labels:?}");
        }
        // No tool names, slot numbers or ids reach the player.
        for label in &labels {
            for banned in ["_raw", "team_task", "publish_route", "cache_slot", "slot "] {
                assert!(!label.contains(banned), "{label}");
            }
        }
        let sent = Gesture::GiveRaw { target: 1, slot: 0 }.call();
        assert_eq!(sent.words(Some(hello)), "Give cargo to Kepler");
        assert_eq!(sent.arguments, json!({"target": 1, "slot": 0}));
    }

    /// Every gesture that makes a call sends it on its first press or
    /// click: there is no state in which a call waits for a confirmation.
    #[test]
    fn no_gesture_waits_for_a_confirmation() {
        let plays: Vec<(&str, Vec<Intent>)> = vec![
            ("zone", vec![Intent::Zone(2)]),
            ("route", vec![Intent::Route(1)]),
            ("wait", vec![Intent::Open(ActionKind::WaitDone)]),
            (
                "ticks",
                vec![Intent::Open(ActionKind::WaitTicks), Intent::Confirm],
            ),
            (
                "typed zone",
                vec![
                    Intent::Open(ActionKind::Move),
                    Intent::Digit('3'),
                    Intent::Confirm,
                ],
            ),
            (
                "message",
                vec![
                    Intent::Open(ActionKind::Message),
                    Intent::Composer(composer::Key::Right),
                    Intent::Composer(composer::Key::Right),
                    Intent::Composer(composer::Key::Next),
                    Intent::Composer(composer::Key::Next),
                    Intent::Composer(composer::Key::Char('h')),
                    Intent::Composer(composer::Key::Char('i')),
                    Intent::Confirm,
                ],
            ),
            ("context", vec![Intent::Here, Intent::Pick(1)]),
        ];
        for (name, intents) in plays {
            let mut s = idle_at_outpost();
            let turn = s.open_turn().unwrap().turn_id;
            let mut d = Desk::new();
            let last = intents.len() - 1;
            for (i, intent) in intents.into_iter().enumerate() {
                let out = d.handle(intent, &mut s, &click());
                if i < last {
                    assert!(out.is_empty(), "{name}: sent before its last step");
                } else {
                    assert!(
                        matches!(&out[..], [SeatClientMessage::Command(c)] if c.turn_id == turn),
                        "{name}: {out:?} {:?}",
                        d.notice
                    );
                }
            }
            assert!(s.open_turn().is_none(), "{name}: the turn is answered");
            assert_eq!(d.mode, Mode::Idle, "{name}: nothing left open");
            // Enter afterwards sends nothing more: nothing was held back.
            assert!(
                d.handle(Intent::Confirm, &mut s, &click()).is_empty(),
                "{name}"
            );
        }
    }

    #[test]
    fn shift_appends_and_a_plain_command_replaces_the_queue() {
        let mut s = idle_at_outpost();
        let mut d = Desk::new();
        // Shift on an open turn with nothing queued and nothing in flight:
        // the queue's head starts now.
        let out = d.handle(Intent::Zone(2), &mut s, &shift());
        assert_eq!(command(&out).arguments, json!({"target_zone": 2}));
        assert_eq!(d.sent.last().unwrap().how, How::Sent);
        // The world runs: Shift appends to the empty queue.
        let out = d.handle(Intent::Zone(3), &mut s, &shift());
        assert_eq!(queue_len(&out), 1);
        assert_eq!(d.sent.last().unwrap().how, How::Queued);
        assert!(d.preview(&s, &env()).0.starts_with("Queued: Move to"));
        // A longer queue waits for the turn (the resend race).
        assert!(d.handle(Intent::Zone(4), &mut s, &shift()).is_empty());
        assert_eq!(
            d.notice.as_deref(),
            Some("no turn is open, and the queue grows only on your turn while it holds a command")
        );
        // A plain command while the world runs replaces the queue.
        let out = d.handle(Intent::Zone(5), &mut s, &env());
        assert_eq!(queue_len(&out), 1);
        assert_eq!(s.queue[0].arguments, json!({"target_zone": 5}));
        assert_eq!(d.sent.last().unwrap().how, How::Next);
        assert!(d.preview(&s, &env()).0.starts_with("Next up: Move to"));
        // Waits never queue.
        assert!(
            d.handle(Intent::Open(ActionKind::WaitDone), &mut s, &shift())
                .is_empty()
        );
        assert_eq!(
            d.notice.as_deref(),
            Some("no turn is open, and wait_for is not a command and cannot queue")
        );
        assert!(
            d.handle(Intent::Open(ActionKind::WaitDone), &mut s, &env())
                .is_empty()
        );
        assert_eq!(d.notice.as_deref(), Some("no turn is open"));
    }

    #[test]
    fn on_the_turn_shift_fills_the_queue_and_a_plain_command_clears_it() {
        let mut s = busy_at_outpost();
        let mut d = Desk::new();
        // An action in flight: Shift queues behind it, the turn stays open.
        for z in [2, 3, 4] {
            let out = d.handle(Intent::Zone(z), &mut s, &shift());
            assert_eq!(queue_len(&out), s.queue.len());
        }
        assert_eq!(s.queue.len(), 3);
        assert!(s.open_turn().is_some());
        // Up to the arm's three.
        assert!(d.handle(Intent::Zone(5), &mut s, &shift()).is_empty());
        assert_eq!(d.notice.as_deref(), Some("the queue holds 3 commands"));
        // A plain command clears the queue first, then answers the turn.
        let out = d.handle(Intent::Zone(5), &mut s, &env());
        match &out[..] {
            [SeatClientMessage::Queue(q), SeatClientMessage::Command(c)] => {
                assert!(q.commands.is_empty());
                assert_eq!(c.arguments, json!({"target_zone": 5}));
            }
            other => panic!("expected a clear then a command, got {other:?}"),
        }
        assert!(s.queue.is_empty());
    }

    #[test]
    fn a_queued_command_can_be_cancelled() {
        let mut s = busy_at_outpost();
        let mut d = Desk::new();
        let e = env();
        for z in [2, 3, 4] {
            d.handle(Intent::Zone(z), &mut s, &shift());
        }
        // On the turn the mirror is exact: X cancels the newest, and a
        // marker any one.
        let out = d.handle(Intent::CancelQueued(None), &mut s, &e);
        assert_eq!(queue_len(&out), 2);
        assert_eq!(
            d.notice.as_deref(),
            Some(r#"cancelled move_to {"target_zone":4}"#)
        );
        let out = d.handle(Intent::CancelQueued(Some(0)), &mut s, &e);
        assert_eq!(queue_len(&out), 1);
        assert_eq!(s.queue[0].arguments, json!({"target_zone": 3}));
        d.handle(Intent::Zone(4), &mut s, &shift());
        // While the world runs only the front can go.
        run(&mut d, &mut s);
        assert!(d.handle(Intent::CancelQueued(None), &mut s, &e).is_empty());
        assert!(
            d.notice
                .as_deref()
                .unwrap()
                .starts_with("while the world runs")
        );
        let out = d.handle(Intent::CancelQueued(Some(0)), &mut s, &e);
        assert_eq!(queue_len(&out), 1);
        assert_eq!(s.queue[0].arguments, json!({"target_zone": 4}));
        // Shift+X clears, always.
        let out = d.handle(Intent::ClearQueue, &mut s, &e);
        assert_eq!(queue_len(&out), 0);
        assert!(d.handle(Intent::CancelQueued(None), &mut s, &e).is_empty());
        assert_eq!(d.notice.as_deref(), Some("nothing is queued"));
    }

    #[test]
    fn a_release_from_a_replaced_queue_keeps_the_mirror() {
        let mut s = idle_at_outpost();
        let mut d = Desk::new();
        run(&mut d, &mut s);
        d.handle(Intent::Zone(5), &mut s, &shift());
        // A plain command replaces it before the release is heard of.
        d.handle(Intent::Zone(6), &mut s, &env());
        let release = |zone: u64| -> SeatServerMessage {
            serde_json::from_value(json!({
                "type": "result", "seq": 999_990 + zone, "turn_id": 999_990 + zone,
                "tool": "move_to", "arguments": {"target_zone": zone}, "source": "queue",
                "content": "", "charge_ticks": 16, "decided_tick": 1, "land_tick": 17
            }))
            .unwrap()
        };
        // The old front's release does not drop the new front.
        s.apply(release(5));
        assert_eq!(s.queue.len(), 1);
        s.apply(release(6));
        assert!(s.queue.is_empty());
    }

    #[test]
    fn the_replay_clock_has_no_queue() {
        let mut s = busy_at_outpost();
        s.hello.as_mut().unwrap().arm.queue_max = 0;
        let mut d = Desk::new();
        assert!(d.handle(Intent::Zone(2), &mut s, &shift()).is_empty());
        assert_eq!(d.notice.as_deref(), Some("this arm has no command queue"));
        run(&mut d, &mut s);
        // A plain command while the world runs would skip the charge.
        assert!(d.handle(Intent::Zone(2), &mut s, &env()).is_empty());
        assert_eq!(d.notice.as_deref(), Some("no turn is open"));
        assert!(
            d.handle(Intent::CancelQueued(None), &mut s, &env())
                .is_empty()
        );
        assert_eq!(d.notice.as_deref(), Some("this arm has no command queue"));
    }

    #[test]
    fn the_call_log_keeps_every_call() {
        let mut s = idle_at_outpost();
        let mut d = Desk::new();
        d.handle(Intent::Zone(2), &mut s, &click());
        d.handle(Intent::Zone(3), &mut s, &shift());
        assert_eq!(
            d.log_lines(s.hello.as_ref()),
            vec![
                "Queued: Move to Zone 3".to_string(),
                "Sent: Move to Zone 2".to_string()
            ]
        );
        let hello = s.hello.as_mut().unwrap();
        hello.arm.pace_tps = 15.0;
        d.sent[0].tick = Some(150);
        d.sent[1].tick = Some(600);
        assert_eq!(
            d.log_rows(s.hello.as_ref(), None),
            [
                "0:40   Queued: Move to Zone 3",
                "0:10   Sent: Move to Zone 2"
            ]
        );
        assert_eq!(
            d.log_rows(s.hello.as_ref(), Some(615)),
            [
                "just now   Queued: Move to Zone 3",
                "31 s ago   Sent: Move to Zone 2"
            ]
        );
        s.hello.as_mut().unwrap().arm.pace_tps = 0.0;
        assert!(d.log_rows(s.hello.as_ref(), None)[0].starts_with("0:10 "));
        assert!(!d.log_open);
        d.handle(Intent::ToggleLog, &mut s, &click());
        assert!(d.log_open);
    }

    #[test]
    fn auto_wait_and_interrupt_follow_the_arm() {
        let mut s = state_at(|s| s.open_turn().is_some());
        let mut d = Desk::new();
        let e = env();
        let on = s.auto_wait.unwrap();
        let out = d.handle(Intent::AutoWait, &mut s, &e);
        assert!(matches!(&out[..], [SeatClientMessage::Settings(x)] if x.auto_wait == Some(!on)));
        assert_eq!(s.auto_wait, Some(!on));
        assert!(d.handle(Intent::Interrupt, &mut s, &e).is_empty());
        assert_eq!(d.notice.as_deref(), Some("interrupts are off in this arm"));
        s.hello.as_mut().unwrap().arm.interrupts = true;
        let out = d.handle(Intent::Interrupt, &mut s, &e);
        assert!(matches!(&out[..], [SeatClientMessage::Interrupt(_)]));
    }
}
