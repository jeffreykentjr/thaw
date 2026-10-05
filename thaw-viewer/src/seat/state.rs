//! What the seat knows, built from seat messages alone (HS-4a).
//!
//! `SeatState` takes each `SeatServerMessage` the runner sends and keeps the
//! hello, the open turn, the results, the clock, the end and the team log.
//! It never sees the spectator stream. The team log is read from
//! `result.content`, the tool-result text a model in the seat reads (its
//! `inbox` and `sent` blocks), at the turn the model would read it.
//!
//! `answer` is the one way a command leaves the seat: it answers the open
//! turn at most once, and refuses in the read-only (watching) mode. HS-4b's
//! input (`controls.rs`) calls it, and keeps each answer until its result
//! arrives, so a command lost with a dropped connection is sent again after
//! the reconnect (`reconnected`) and the runner's one-command-per-turn-id
//! rule keeps it from landing twice.
//!
//! The seat's command queue (decision D6) is mirrored here: the runner
//! replaces its queue with each `queue` message and says nothing when it
//! releases one, so the mirror drops its front when a result with source
//! `queue` for that same call arrives, and commands are added or removed
//! only when that cannot resend one the runner already released
//! (`can_queue`, `queue_remove`). At each newly opened turn the runner is
//! waiting and reports its queue length; when that differs from the
//! mirror, the mirror is sent again, so what the person sees is what runs
//! (design section 20.5).

use std::collections::{BTreeMap, BTreeSet, HashSet};

use serde_json::Value;
use thaw_protocol::seat::{
    SeatClientMessage, SeatClock, SeatCommand, SeatEnd, SeatError, SeatHello, SeatQueue,
    SeatQueuedCommand, SeatResult, SeatServerMessage, SeatSettings, SeatTurn, SeatView,
};

/// Lines the team log keeps.
pub const LOG_KEEP: usize = 200;

/// One line of the team log: a message in or out, with its receipt.
#[derive(Debug, Clone, PartialEq)]
pub struct LogLine {
    pub tick: u64,
    /// The teammate it came from, or None for the seat's own send.
    pub from: Option<u32>,
    pub text: String,
    /// A send the sim did not deliver to anyone it was meant for.
    pub warn: bool,
}

/// A message that reached the seat, with what it said as data: a radio
/// payload (`{"payload": ...}`) or an inbox entry (kind, zone, resource,
/// text). Kept whole, unlike the team log, so a view at any tick of a
/// recording can draw the messages that reached the seat around it.
#[derive(Debug, Clone, PartialEq)]
pub struct Received {
    pub tick: u64,
    pub from: u32,
    pub content: Value,
}

/// Why the seat did not send a command.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum AnswerError {
    /// The watching mode: this view sends no commands.
    ReadOnly,
    NoOpenTurn,
    /// This turn id was answered already (by this client, or resolved).
    AlreadyAnswered(u64),
    ToolNotOffered(String),
    Ended,
}

/// Why a command did not join the queue.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum QueueError {
    ReadOnly,
    Ended,
    /// The arm has no queue (the replay clock, D6).
    Off,
    Full(usize),
    /// Only commands queue; waits and reads do not.
    NotACommand(String),
    /// While the world runs the runner may release the queue's front at
    /// any tick without saying so, so a longer queue is sent only while
    /// the seat's turn is open (the runner is waiting then).
    WaitForTurn,
    /// Nothing is queued.
    Empty,
    /// While the world runs only the front can be removed safely: the
    /// runner may have released it, and a list that still holds it would
    /// run it twice.
    FrontOnly,
}

impl AnswerError {
    pub fn words(&self) -> String {
        match self {
            AnswerError::ReadOnly => "watching: this view sends no commands".into(),
            AnswerError::NoOpenTurn => "no turn is open".into(),
            AnswerError::AlreadyAnswered(t) => format!("turn {t} is answered"),
            AnswerError::ToolNotOffered(t) => format!("{t} is not offered on this turn"),
            AnswerError::Ended => "the episode is over".into(),
        }
    }
}

impl QueueError {
    pub fn words(&self) -> String {
        match self {
            QueueError::ReadOnly => "watching: this view sends no commands".into(),
            QueueError::Ended => "the episode is over".into(),
            QueueError::Off => "this arm has no command queue".into(),
            QueueError::Full(n) => format!("the queue holds {n} commands"),
            QueueError::NotACommand(t) => format!("{t} is not a command and cannot queue"),
            QueueError::WaitForTurn => {
                "the queue grows only on your turn while it holds a command".into()
            }
            QueueError::Empty => "nothing is queued".into(),
            QueueError::FrontOnly => {
                "while the world runs only the next queued command can be cancelled; \
                 Shift+X clears them all"
                    .into()
            }
        }
    }
}

/// The tools a queue may hold (the runner's `COMMAND_TOOLS`).
pub const COMMAND_TOOLS: [&str; 14] = [
    "move_to",
    "gather",
    "process",
    "deposit",
    "repel",
    "interact",
    "send_message",
    "build",
    "repair",
    "maintain",
    "quarantine",
    "select_scientist",
    "standing_order",
    "cancel_order",
];

/// One of the seat's own sends, kept to fill in the content of its receipt
/// in the team log (the receipt carries only the kind).
#[derive(Debug, Clone, PartialEq)]
pub struct SentCall {
    pub land_tick: u64,
    pub arguments: Value,
}

/// What one message changed, for the systems that rebuild views.
#[derive(Debug, Clone, PartialEq)]
pub enum Change {
    /// A hello for a new session: the map is (re)built from it.
    NewSession,
    /// A hello repeated on resume for the same session.
    Hello,
    View(Box<SeatView>),
    Turn,
    Result,
    Clock,
    Error,
    End,
    /// Nothing the views show (a pong, a duplicate).
    None,
}

#[derive(Debug, Clone, Default)]
pub struct SeatState {
    pub hello: Option<SeatHello>,
    /// Highest seq received, sent back in `resume` on reconnect.
    pub last_seq: u64,
    /// Every turn received, by id (a resent turn keeps its id).
    pub turns: BTreeMap<u64, SeatTurn>,
    /// Turn ids this client answered.
    pub answered: BTreeSet<u64>,
    /// Results by turn id: a resend on resume replaces, never duplicates.
    pub results: BTreeMap<u64, SeatResult>,
    pub clock: Option<SeatClock>,
    pub last_error: Option<SeatError>,
    pub end: Option<SeatEnd>,
    pub log: Vec<LogLine>,
    /// Every message that reached the seat, in arrival order, uncapped.
    pub received: Vec<Received>,
    /// The keys of `received` (tick, sender, a hash of the content), so a
    /// repeat is found without scanning the list.
    received_keys: HashSet<(u64, u32, u64)>,
    /// Tick of the newest view.
    pub view_tick: Option<u64>,
    /// The newest view: what the input enables gestures from (never the
    /// view at the playhead).
    pub latest: Option<Box<SeatView>>,
    /// The watching mode: no command leaves the seat.
    pub read_only: bool,
    /// Commands sent and not yet resolved, by turn id: sent again after a
    /// reconnect.
    pub pending: BTreeMap<u64, SeatClientMessage>,
    /// The mirror of the runner's queue, front first.
    pub queue: Vec<SeatQueuedCommand>,
    /// After a reconnect: send the queue again at the next open turn.
    pub queue_resync: bool,
    /// The seat's auto-wait setting as this client last set it.
    pub auto_wait: Option<bool>,
    /// The seat's own sends, for the team log.
    pub sends: Vec<SentCall>,
    /// Messages the state wants sent (a queue resync).
    pub outgoing: Vec<SeatClientMessage>,
}

impl SeatState {
    /// Keep a received message once, however many views or results
    /// repeat it.
    fn receive(&mut self, got: Received) {
        use std::hash::{Hash, Hasher};
        // SipHash with fixed keys: the same content always gives the same
        // key, on every run.
        let mut h = std::collections::hash_map::DefaultHasher::new();
        got.content.to_string().hash(&mut h);
        if self.received_keys.insert((got.tick, got.from, h.finish())) {
            self.received.push(got);
        }
    }

    pub fn new(read_only: bool) -> Self {
        SeatState {
            read_only,
            ..Default::default()
        }
    }

    /// The scientist this seat plays.
    pub fn seat(&self) -> Option<u32> {
        self.hello.as_ref().map(|h| h.seat)
    }

    /// Crew selection uses the controller's explicit grant, including when
    /// the selected scientist cannot currently see another crew member.
    pub fn can_select_scientist(&self, scientist: u32) -> bool {
        !self.read_only
            && self.end.is_none()
            && self.latest.is_some()
            && self.hello.as_ref().is_some_and(|h| {
                h.seat != scientist
                    && h.controller
                        .as_ref()
                        .is_some_and(|c| c.scientists.contains(&scientist))
            })
    }

    /// A teammate's expedition name, independent of its controller kind.
    pub fn name(&self, agent: u32) -> String {
        crate::ui::words::scientist_name(agent as usize)
    }

    /// Take one message from the runner.
    pub fn apply(&mut self, msg: SeatServerMessage) -> Change {
        self.last_seq = self.last_seq.max(msg.seq());
        match msg {
            SeatServerMessage::Hello(h) => {
                let same = self.hello.as_ref().is_some_and(|old| {
                    old.session_id == h.session_id
                        && (old.seat == h.seat
                            || old
                                .controller
                                .as_ref()
                                .zip(h.controller.as_ref())
                                .is_some_and(|(a, b)| a == b))
                });
                if !same {
                    // A new session: nothing from the old one carries.
                    *self = SeatState {
                        read_only: self.read_only,
                        last_seq: self.last_seq,
                        auto_wait: Some(h.arm.auto_wait_default),
                        ..Default::default()
                    };
                }
                self.hello = Some(h);
                if same {
                    Change::Hello
                } else {
                    Change::NewSession
                }
            }
            SeatServerMessage::View(v) => {
                // A view queued before the seat attached reaches it before
                // the hello; the runner resends the latest view after it.
                if self.hello.is_none() {
                    return Change::None;
                }
                if self.view_tick.is_some_and(|t| v.tick < t) {
                    // An older view (a resend): the newer one stands.
                    return Change::None;
                }
                self.view_tick = Some(v.tick);
                for radio in &v.obs.radio {
                    let line = LogLine {
                        tick: radio.received_tick,
                        from: Some(radio.sender),
                        text: format!(
                            "{}: {}",
                            self.name(radio.sender),
                            crate::adapter::message_text(&radio.payload)
                        ),
                        warn: false,
                    };
                    if !self.log.contains(&line) {
                        self.log.push(line);
                    }
                    self.receive(Received {
                        tick: radio.received_tick,
                        from: radio.sender,
                        content: serde_json::json!({ "payload": radio.payload }),
                    });
                }
                let excess = self.log.len().saturating_sub(LOG_KEEP);
                self.log.drain(..excess);
                self.latest = Some(Box::new(v.clone()));
                Change::View(Box::new(v))
            }
            SeatServerMessage::Turn(t) => {
                let id = t.turn_id;
                let reported = t.queue_len as usize;
                let first = self.turns.insert(id, t).is_none();
                let open = self.open_turn().is_some_and(|o| o.turn_id == id);
                // The runner waits on this turn, and every result before
                // it has arrived: the mirror is exact, so it can be sent
                // again safely. It is, after a reconnect, and whenever the
                // runner's queue is not the one the person sees.
                let differs = first && reported != self.queue.len();
                if open && (self.queue_resync || differs) && !self.read_only && self.queue_max() > 0
                {
                    self.queue_resync = false;
                    self.outgoing.push(self.queue_message());
                }
                Change::Turn
            }
            SeatServerMessage::Result(r) => {
                let fresh = !self.results.contains_key(&r.turn_id);
                self.pending.remove(&r.turn_id);
                if fresh {
                    // Only the call the front holds: after a replace, a
                    // release from the old queue is not the new front.
                    if r.source == "queue"
                        && self
                            .queue
                            .first()
                            .is_some_and(|q| q.tool == r.tool && q.arguments == r.arguments)
                    {
                        self.queue.remove(0);
                    }
                    if r.tool == "send_message" {
                        self.sends.push(SentCall {
                            land_tick: r.land_tick.or(r.decided_tick).unwrap_or(0),
                            arguments: r.arguments.clone(),
                        });
                        let excess = self.sends.len().saturating_sub(LOG_KEEP);
                        self.sends.drain(..excess);
                    }
                    for got in received_in(&r.content) {
                        self.receive(got);
                    }
                    let lines = log_lines_with(&r.content, |a| self.name(a), &self.sends);
                    self.log.extend(lines);
                    let excess = self.log.len().saturating_sub(LOG_KEEP);
                    self.log.drain(..excess);
                }
                self.results.insert(r.turn_id, r);
                if fresh { Change::Result } else { Change::None }
            }
            SeatServerMessage::Clock(c) => {
                self.clock = Some(c);
                Change::Clock
            }
            SeatServerMessage::Error(e) => {
                if let Some(id) = e.turn_id.filter(|id| self.pending.contains_key(id)) {
                    self.pending.remove(&id);
                    if matches!(e.code.as_str(), "tool_not_offered" | "bad_message") {
                        // Refused without closing the turn: it is open
                        // for another answer.
                        self.answered.remove(&id);
                    }
                    // stale_turn and no_open_turn: the runner closed the
                    // turn (a resend after a reconnect, or a timeout), so
                    // it stays answered and its result follows.
                }
                self.last_error = Some(e);
                Change::Error
            }
            SeatServerMessage::End(e) => {
                self.end = Some(e);
                Change::End
            }
            SeatServerMessage::Pong(_) => Change::None,
        }
    }

    /// The turn waiting for this seat's answer: the newest turn received
    /// that has no result yet and that this client has not answered.
    pub fn open_turn(&self) -> Option<&SeatTurn> {
        if self.end.is_some() {
            return None;
        }
        self.turns
            .values()
            .rev()
            .find(|t| !self.results.contains_key(&t.turn_id) && !self.answered.contains(&t.turn_id))
    }

    /// Answer the open turn with one tool call. Each turn id is answered at
    /// most once: a turn resent on resume, or seen both before and after a
    /// reconnect, keeps its id and is refused the second time.
    pub fn answer(
        &mut self,
        turn_id: u64,
        tool: &str,
        arguments: Value,
        source: &str,
    ) -> Result<SeatClientMessage, AnswerError> {
        if self.read_only {
            return Err(AnswerError::ReadOnly);
        }
        if self.end.is_some() {
            return Err(AnswerError::Ended);
        }
        if self.answered.contains(&turn_id) || self.results.contains_key(&turn_id) {
            return Err(AnswerError::AlreadyAnswered(turn_id));
        }
        let Some(turn) = self.open_turn().filter(|t| t.turn_id == turn_id) else {
            return Err(AnswerError::NoOpenTurn);
        };
        if !turn.tools.iter().any(|t| t == tool) {
            return Err(AnswerError::ToolNotOffered(tool.to_string()));
        }
        self.answered.insert(turn_id);
        let msg = SeatClientMessage::Command(SeatCommand {
            turn_id,
            tool: tool.to_string(),
            arguments,
            source: source.to_string(),
        });
        self.pending.insert(turn_id, msg.clone());
        Ok(msg)
    }

    /// The connection opened again after a drop (the link cleared its
    /// outbox): what to send after `resume`. Each command still waiting
    /// for its result is sent again. The runner accepts one command per
    /// turn id, so a command that did arrive before the drop is refused as
    /// `stale_turn` and never lands twice, and one that was lost answers
    /// its turn, which the runner resends with its id unchanged. The queue
    /// is sent again at the next open turn, and the auto-wait setting now.
    pub fn reconnected(&mut self) -> Vec<SeatClientMessage> {
        let mut out: Vec<SeatClientMessage> = self.pending.values().cloned().collect();
        if !self.queue.is_empty() {
            self.queue_resync = true;
        }
        let default = self.hello.as_ref().map(|h| h.arm.auto_wait_default);
        if let Some(on) = self.auto_wait.filter(|on| Some(*on) != default) {
            out.push(SeatClientMessage::Settings(SeatSettings {
                auto_wait: Some(on),
                pace_tps: None,
            }));
        }
        out
    }

    fn queue_message(&self) -> SeatClientMessage {
        SeatClientMessage::Queue(SeatQueue {
            commands: self.queue.clone(),
        })
    }

    /// The arm's queue size (0: no queue).
    pub fn queue_max(&self) -> usize {
        self.hello.as_ref().map_or(0, |h| h.arm.queue_max as usize)
    }

    /// Whether a command may join the queue now, and why not.
    pub fn can_queue(&self, tool: &str) -> Result<(), QueueError> {
        if self.read_only {
            return Err(QueueError::ReadOnly);
        }
        if self.end.is_some() {
            return Err(QueueError::Ended);
        }
        let max = self.queue_max();
        if max == 0 {
            return Err(QueueError::Off);
        }
        if !COMMAND_TOOLS.contains(&tool) {
            return Err(QueueError::NotACommand(tool.to_string()));
        }
        if self.queue.len() >= max {
            return Err(QueueError::Full(max));
        }
        // With the turn open the runner is waiting, and every result
        // before the turn has arrived, so the mirror is exact. With the
        // world running the runner may have released the front already,
        // and resending the whole list would run it twice. An empty
        // mirror has nothing to resend.
        if self.open_turn().is_none() && !self.queue.is_empty() {
            return Err(QueueError::WaitForTurn);
        }
        Ok(())
    }

    /// Add a command to the queue: the message that replaces the runner's.
    pub fn queue_add(
        &mut self,
        tool: &str,
        arguments: Value,
        source: &str,
    ) -> Result<SeatClientMessage, QueueError> {
        self.can_queue(tool)?;
        self.queue.push(SeatQueuedCommand {
            tool: tool.to_string(),
            arguments,
            source: source.to_string(),
        });
        Ok(self.queue_message())
    }

    /// Replace the queue with one command: a plain command while the world
    /// runs becomes the next one (design section 20.2). Always safe: the
    /// new list holds nothing the runner could have released.
    pub fn queue_replace(
        &mut self,
        tool: &str,
        arguments: Value,
        source: &str,
    ) -> Result<SeatClientMessage, QueueError> {
        if self.read_only {
            return Err(QueueError::ReadOnly);
        }
        if self.end.is_some() {
            return Err(QueueError::Ended);
        }
        if self.queue_max() == 0 {
            return Err(QueueError::Off);
        }
        if !COMMAND_TOOLS.contains(&tool) {
            return Err(QueueError::NotACommand(tool.to_string()));
        }
        self.queue = vec![SeatQueuedCommand {
            tool: tool.to_string(),
            arguments,
            source: source.to_string(),
        }];
        self.queue_resync = false;
        Ok(self.queue_message())
    }

    /// Cancel one queued command (0 is the front). With the turn open the
    /// mirror is exact and any entry can go. While the world runs only the
    /// front can: if the runner released it already, the rest is its queue
    /// anyway, and a list that still held the front would run it twice.
    pub fn queue_remove(&mut self, index: usize) -> Result<SeatClientMessage, QueueError> {
        if self.read_only {
            return Err(QueueError::ReadOnly);
        }
        if self.end.is_some() {
            return Err(QueueError::Ended);
        }
        if self.queue_max() == 0 {
            return Err(QueueError::Off);
        }
        if index >= self.queue.len() {
            return Err(QueueError::Empty);
        }
        if index > 0 && self.open_turn().is_none() {
            return Err(QueueError::FrontOnly);
        }
        self.queue.remove(index);
        Ok(self.queue_message())
    }

    /// Empty the queue. Always safe: it can only drop commands.
    pub fn queue_clear(&mut self) -> Option<SeatClientMessage> {
        if self.read_only || self.end.is_some() || self.queue_max() == 0 {
            return None;
        }
        self.queue.clear();
        self.queue_resync = false;
        Some(self.queue_message())
    }

    /// Turn the automatic wait after a command on or off.
    pub fn set_auto_wait(&mut self, on: bool) -> Option<SeatClientMessage> {
        if self.read_only || self.end.is_some() || self.hello.is_none() {
            return None;
        }
        self.auto_wait = Some(on);
        Some(SeatClientMessage::Settings(SeatSettings {
            auto_wait: Some(on),
            pace_tps: None,
        }))
    }

    /// The newest result, the seat's own last call and what became of it.
    pub fn last_result(&self) -> Option<&SeatResult> {
        self.results.values().next_back()
    }
}

/// A resource name as words: "GeothermalOre" -> "geothermal ore".
pub fn resource_words(name: &str) -> String {
    crate::adapter::snake_case(name).replace('_', " ")
}

fn zone_text(v: &Value) -> Option<String> {
    v.get("zone")
        .and_then(Value::as_u64)
        .map(|z| format!("zone {z}"))
}

/// A message's content in a few words: "claim zone 2, eta 160",
/// "sighting zone 2 geothermal ore x30", "note \"...\"".
pub fn message_words(entry: &Value) -> String {
    let kind = entry
        .get("kind")
        .and_then(Value::as_str)
        .unwrap_or("message");
    let mut parts = vec![kind.to_string()];
    if let Some(z) = zone_text(entry) {
        parts.push(z);
    }
    if let Some(r) = entry.get("resource_type").and_then(Value::as_str) {
        parts.push(resource_words(r));
    }
    if let Some(q) = entry.get("quantity").and_then(Value::as_f64) {
        parts.push(format!("x{q:.0}"));
    }
    let mut text = parts.join(" ");
    if let Some(eta) = entry.get("eta_ticks").and_then(Value::as_u64) {
        text.push_str(&format!(", eta {eta}"));
    }
    if let Some(note) = entry.get("text").and_then(Value::as_str) {
        text.push_str(&format!(" \"{note}\""));
    }
    text
}

/// The inbox entries in one tool result that came from a teammate.
fn received_in(content: &str) -> Vec<Received> {
    let Ok(obs) = serde_json::from_str::<Value>(content) else {
        return Vec::new();
    };
    obs.get("inbox")
        .and_then(Value::as_array)
        .into_iter()
        .flatten()
        .filter_map(|e| {
            Some(Received {
                tick: e.get("tick")?.as_u64()?,
                from: e.get("from")?.as_u64()? as u32,
                content: e.clone(),
            })
        })
        .collect()
}

/// The team log lines in one tool result: each inbox entry, then each
/// receipt of the seat's own sends. A result that is not an observation
/// (an error text) has none.
#[cfg(test)]
pub fn log_lines(content: &str, name: impl Fn(u32) -> String) -> Vec<LogLine> {
    log_lines_with(content, name, &[])
}

/// The content of the send a receipt answers: a send of that kind whose
/// landing tick is the receipt's tick or just before it (the sim stamps a
/// receipt a tick after the send lands). A note sent with a sighting or a
/// claim has its own receipt, of kind note.
fn sent_content(receipt: &Value, sends: &[SentCall]) -> Option<Value> {
    let kind = receipt.get("kind")?.as_str()?;
    let tick = receipt.get("tick")?.as_u64()?;
    let call = sends.iter().rev().find(|s| {
        tick >= s.land_tick
            && tick <= s.land_tick + 2
            && (s.arguments.get("kind").and_then(Value::as_str) == Some(kind)
                || (kind == "note" && s.arguments.get("note").is_some()))
    })?;
    let mut content = serde_json::Map::new();
    content.insert("kind".into(), Value::String(kind.to_string()));
    if kind == "note" {
        if let Some(n) = call.arguments.get("note") {
            content.insert("text".into(), n.clone());
        }
    } else {
        for key in [
            "zone",
            "resource_type",
            "quantity",
            "eta_ticks",
            "fauna_type",
            "at_tick",
        ] {
            if let Some(v) = call.arguments.get(key) {
                content.insert(key.into(), v.clone());
            }
        }
    }
    Some(Value::Object(content))
}

/// `log_lines`, with the seat's own sends to fill in the content of its
/// receipts.
pub fn log_lines_with(
    content: &str,
    name: impl Fn(u32) -> String,
    sends: &[SentCall],
) -> Vec<LogLine> {
    let Ok(obs) = serde_json::from_str::<Value>(content) else {
        return Vec::new();
    };
    let mut out = Vec::new();
    for e in obs
        .get("inbox")
        .and_then(Value::as_array)
        .into_iter()
        .flatten()
    {
        let from = e.get("from").and_then(Value::as_u64).map(|f| f as u32);
        let who = from.map(&name).unwrap_or_else(|| "?".into());
        out.push(LogLine {
            tick: e.get("tick").and_then(Value::as_u64).unwrap_or(0),
            from,
            text: format!("{who}: {}", message_words(e)),
            warn: false,
        });
    }
    for r in obs
        .get("sent")
        .and_then(Value::as_array)
        .into_iter()
        .flatten()
    {
        let to = match r.get("to") {
            Some(Value::String(s)) => s.clone(),
            Some(v) => v.as_u64().map(|a| name(a as u32)).unwrap_or_default(),
            None => "all".into(),
        };
        let status = r.get("status").and_then(Value::as_str).unwrap_or("?");
        let reached: Vec<String> = r
            .get("delivered_to")
            .and_then(Value::as_array)
            .into_iter()
            .flatten()
            .filter_map(Value::as_u64)
            .map(|a| name(a as u32))
            .collect();
        let cost = r.get("cost").and_then(Value::as_u64).unwrap_or(0);
        let receipt = if status == "delivered" && !reached.is_empty() {
            format!("reached {}", reached.join(", "))
        } else if status == "delivered" {
            "reached no one".to_string()
        } else {
            status.replace('_', " ")
        };
        let who = if to == "all" {
            "you".to_string()
        } else {
            format!("you to {to}")
        };
        let words = sent_content(r, sends).map_or_else(|| message_words(r), |c| message_words(&c));
        out.push(LogLine {
            tick: r.get("tick").and_then(Value::as_u64).unwrap_or(0),
            from: None,
            text: format!("{who}: {words}, cost {cost}, {receipt}"),
            warn: status != "delivered" || reached.is_empty(),
        });
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;

    #[test]
    fn every_fixture_and_the_capture_decode() {
        for (name, text) in fixtures::SERVER {
            let msg: SeatServerMessage =
                serde_json::from_str(text).unwrap_or_else(|e| panic!("{name}: {e}"));
            let mut s = SeatState::new(true);
            s.apply(msg);
        }
        for (name, text) in fixtures::CLIENT {
            serde_json::from_str::<SeatClientMessage>(text)
                .unwrap_or_else(|e| panic!("{name}: {e}"));
        }
        let capture = fixtures::capture();
        assert_eq!(capture.len(), 7);
        let session = fixtures::session();
        assert!(session.len() > 1000);
        let mut s = SeatState::new(true);
        for m in session {
            s.apply(m);
        }
        assert!(s.end.is_some());
        assert_eq!(s.name(1), "Kepler");
    }

    #[test]
    fn the_team_log_comes_from_the_tool_results() {
        let mut s = SeatState::new(true);
        for m in fixtures::capture() {
            s.apply(m);
        }
        // The capture's result carries Kepler's claim in its inbox.
        assert_eq!(
            s.log,
            vec![LogLine {
                tick: 3,
                from: Some(1),
                text: "Kepler: claim zone 2, eta 160".into(),
                warn: false,
            }]
        );
        let lines = log_lines(
            r#"{"inbox":[{"tick":212,"from":1,"kind":"sighting","zone":2,
                "resource_type":"GeothermalOre","quantity":30.0}],
               "sent":[{"tick":52,"to":"all","kind":"claim","cost":1,
                "status":"delivered","delivered_to":[1]},
                {"tick":60,"to":1,"kind":"note","cost":3,"status":"out_of_range",
                "delivered_to":[]}]}"#,
            |a| format!("T{a}"),
        );
        let texts: Vec<&str> = lines.iter().map(|l| l.text.as_str()).collect();
        assert_eq!(
            texts,
            vec![
                "T1: sighting zone 2 geothermal ore x30",
                "you: claim, cost 1, reached T1",
                "you to T1: note, cost 3, out of range",
            ]
        );
        assert!(!lines[1].warn && lines[2].warn);
        assert!(log_lines("tool refused: bad zone", |a| a.to_string()).is_empty());
    }

    #[test]
    fn radio_captions_keep_delivered_text_and_do_not_repeat_resends() {
        use thaw_protocol::seat::SeatRadioMessage;
        let messages = fixtures::session();
        let mut state = SeatState::new(true);
        state.apply(
            messages
                .iter()
                .find(|m| matches!(m, SeatServerMessage::Hello(_)))
                .unwrap()
                .clone(),
        );
        let mut view = messages
            .iter()
            .find_map(|m| match m {
                SeatServerMessage::View(view) => Some(view.clone()),
                _ => None,
            })
            .unwrap();
        view.obs.radio = vec![SeatRadioMessage {
            sender: 2,
            tick: 7,
            received_tick: view.tick,
            payload: serde_json::json!({"Note": {"text": "Check the station receipts."}}),
        }];
        state.apply(SeatServerMessage::View(view.clone()));
        state.apply(SeatServerMessage::View(view.clone()));
        assert_eq!(
            state.log,
            vec![LogLine {
                tick: view.tick,
                from: Some(2),
                warn: false,
                text: "Margulis: Check the station receipts.".into(),
            }]
        );
        view.obs.radio[0].payload = serde_json::json!({"Note": {"text": "The route is closed."}});
        state.apply(SeatServerMessage::View(view));
        assert_eq!(state.log.len(), 2);
        assert_eq!(state.log[1].text, "Margulis: The route is closed.");
    }

    #[test]
    fn a_result_resent_on_resume_is_logged_once() {
        let mut s = SeatState::new(true);
        let capture = fixtures::capture();
        for m in capture.iter().cloned() {
            s.apply(m);
        }
        let result = capture
            .iter()
            .find(|m| matches!(m, SeatServerMessage::Result(_)))
            .unwrap()
            .clone();
        assert_eq!(s.apply(result), Change::None);
        assert_eq!(s.log.len(), 1);
    }

    fn turn(id: u64, tools: &[&str]) -> SeatServerMessage {
        serde_json::from_value(serde_json::json!({
            "type": "turn", "seq": id * 10, "turn_id": id, "tick": id, "reason": "start",
            "tools": tools, "queue_len": 0, "reminder_in_s": 60.0, "timeout_in_s": 600.0,
            "reminded": false
        }))
        .unwrap()
    }

    #[test]
    fn each_turn_is_answered_at_most_once() {
        let mut s = SeatState::new(false);
        s.apply(turn(1, &["wait_for", "move_to"]));
        assert_eq!(s.open_turn().map(|t| t.turn_id), Some(1));
        let args = serde_json::json!({"target_zone": 2});
        assert_eq!(
            s.answer(1, "gather", args.clone(), "click"),
            Err(AnswerError::ToolNotOffered("gather".into()))
        );
        let sent = s.answer(1, "move_to", args.clone(), "click").unwrap();
        assert!(matches!(sent, SeatClientMessage::Command(ref c) if c.turn_id == 1));
        // The same turn resent (a reminder, or on resume) keeps its id.
        s.apply(turn(1, &["wait_for", "move_to"]));
        assert!(s.open_turn().is_none());
        assert_eq!(
            s.answer(1, "move_to", args.clone(), "click"),
            Err(AnswerError::AlreadyAnswered(1))
        );
        assert_eq!(
            s.answer(2, "move_to", args.clone(), "click"),
            Err(AnswerError::NoOpenTurn)
        );
        s.apply(turn(2, &["move_to"]));
        assert!(s.answer(2, "move_to", args, "key").is_ok());
    }

    /// The runner's side of a command (`SeatSession._on_command`): one
    /// command per open turn id, anything else refused.
    #[derive(Default)]
    struct Runner {
        open: Option<u64>,
        landed: Vec<(u64, String)>,
        seq: u64,
    }

    impl Runner {
        fn take(&mut self, msg: &SeatClientMessage) -> Option<SeatServerMessage> {
            let SeatClientMessage::Command(c) = msg else {
                return None;
            };
            self.seq += 1;
            let code = match self.open {
                Some(id) if id == c.turn_id => {
                    self.open = None;
                    self.landed.push((c.turn_id, c.tool.clone()));
                    return None;
                }
                Some(_) => "stale_turn",
                None => "no_open_turn",
            };
            Some(
                serde_json::from_value(serde_json::json!({
                    "type": "error", "seq": 5000 + self.seq, "code": code,
                    "message_type": "command", "turn_id": c.turn_id, "text": code
                }))
                .unwrap(),
            )
        }
    }

    fn result(id: u64, tool: &str) -> SeatServerMessage {
        serde_json::from_value(serde_json::json!({
            "type": "result", "seq": id * 10 + 5, "turn_id": id, "tool": tool,
            "arguments": {}, "source": "key", "content": "", "charge_ticks": 0,
            "decided_tick": id, "land_tick": id
        }))
        .unwrap()
    }

    /// Section 16's reconnect rule: a turn is neither lost nor answered
    /// twice. A command lost with the connection is sent again after the
    /// reconnect and lands; one that arrived before the drop is sent again
    /// too, and the runner refuses it as stale.
    #[test]
    fn each_turn_is_answered_once_across_a_reconnect() {
        let mut s = SeatState::new(false);
        let mut runner = Runner::default();

        // Lost: the answer never left (the link cleared its outbox).
        s.apply(turn(1, &["wait_for"]));
        runner.open = Some(1);
        let lost = s
            .answer(1, "wait_for", serde_json::json!({}), "key")
            .unwrap();
        let again = s.reconnected();
        assert_eq!(again, vec![lost]);
        // The runner resends the open turn after resume: still answered.
        s.apply(turn(1, &["wait_for"]));
        assert!(s.open_turn().is_none());
        for m in &again {
            assert!(runner.take(m).is_none());
        }
        s.apply(result(1, "wait_for"));
        assert!(s.pending.is_empty());
        assert!(s.reconnected().is_empty());

        // Arrived: the answer reached the runner before the drop.
        s.apply(turn(2, &["wait_for", "move_to"]));
        runner.open = Some(2);
        let sent = s
            .answer(2, "move_to", serde_json::json!({"target_zone": 2}), "click")
            .unwrap();
        assert!(runner.take(&sent).is_none());
        let again = s.reconnected();
        assert_eq!(again, vec![sent]);
        let refusal = runner.take(&again[0]).unwrap();
        s.apply(refusal);
        assert!(s.pending.is_empty());
        assert!(s.open_turn().is_none(), "a stale turn stays answered");
        s.apply(result(2, "move_to"));
        assert!(s.reconnected().is_empty());

        // Each turn landed exactly once.
        assert_eq!(
            runner.landed,
            vec![(1, "wait_for".to_string()), (2, "move_to".to_string())]
        );
    }

    #[test]
    fn a_refused_tool_reopens_the_turn() {
        let mut s = SeatState::new(false);
        s.apply(turn(3, &["wait_for", "gather"]));
        s.answer(3, "gather", serde_json::json!({"resource_node": 1}), "key")
            .unwrap();
        assert!(s.open_turn().is_none());
        let err: SeatServerMessage = serde_json::from_value(serde_json::json!({
            "type": "error", "seq": 40, "code": "tool_not_offered",
            "message_type": "command", "turn_id": 3, "text": "no"
        }))
        .unwrap();
        s.apply(err);
        assert_eq!(s.open_turn().map(|t| t.turn_id), Some(3));
        assert!(s.pending.is_empty());
        assert!(
            s.answer(3, "wait_for", serde_json::json!({}), "key")
                .is_ok()
        );
    }

    #[test]
    fn the_queue_is_resent_at_the_next_open_turn_after_a_reconnect() {
        let mut s = SeatState::new(false);
        for m in fixtures::session() {
            let turn = matches!(m, SeatServerMessage::Turn(_));
            s.apply(m);
            if turn && s.hello.is_some() && s.open_turn().is_some() {
                break;
            }
        }
        let id = s.open_turn().unwrap().turn_id;
        let q = s
            .queue_add("move_to", serde_json::json!({"target_zone": 2}), "click")
            .unwrap();
        s.answer(
            id,
            "wait_for",
            serde_json::json!({"max_ticks": 1000}),
            "key",
        )
        .unwrap();
        let default = s.hello.as_ref().unwrap().arm.auto_wait_default;
        s.set_auto_wait(!default).unwrap();
        let again = s.reconnected();
        // The command, and the setting (not the default); the queue waits
        // for a turn, when the runner is waiting too.
        assert_eq!(again.len(), 2);
        assert!(matches!(again[1], SeatClientMessage::Settings(_)));
        assert!(s.queue_resync && s.outgoing.is_empty());
        s.apply(result(id, "wait_for"));
        s.apply(turn(id + 1, &["wait_for", "move_to"]));
        assert_eq!(std::mem::take(&mut s.outgoing), vec![q]);
        assert!(!s.queue_resync);
    }

    fn turn_with_queue(id: u64, queue_len: u32) -> SeatServerMessage {
        serde_json::from_value(serde_json::json!({
            "type": "turn", "seq": id * 10, "turn_id": id, "tick": id, "reason": "start",
            "tools": ["wait_for", "move_to"], "queue_len": queue_len,
            "reminder_in_s": 60.0, "timeout_in_s": 600.0, "reminded": false
        }))
        .unwrap()
    }

    /// Design section 20.5: at a newly opened turn the runner is waiting,
    /// so when its queue length is not the mirror's, the mirror is sent.
    #[test]
    fn a_new_turn_brings_the_runners_queue_to_the_mirror() {
        let mut s = SeatState::new(false);
        let hello = fixtures::session()
            .into_iter()
            .find(|m| matches!(m, SeatServerMessage::Hello(_)))
            .unwrap();
        s.apply(hello);
        assert!(s.queue_max() > 0);
        // Agreeing: nothing to send.
        s.apply(turn_with_queue(1, 0));
        assert!(s.outgoing.is_empty());
        let q = s
            .queue_add("move_to", serde_json::json!({"target_zone": 2}), "click")
            .unwrap();
        s.answer(1, "wait_for", serde_json::json!({}), "key")
            .unwrap();
        s.apply(result(1, "wait_for"));
        // The runner reports none (a queue message it never took): resend.
        s.apply(turn_with_queue(2, 0));
        assert_eq!(std::mem::take(&mut s.outgoing), vec![q.clone()]);
        // The same turn again (a reminder) sends nothing more.
        s.apply(turn_with_queue(2, 0));
        assert!(s.outgoing.is_empty());
        // The watching mode never sends.
        s.read_only = true;
        s.apply(turn_with_queue(3, 0));
        assert!(s.outgoing.is_empty());
    }

    #[test]
    fn replace_and_remove_follow_the_turn_rule() {
        let mut s = SeatState::new(false);
        let hello = fixtures::session()
            .into_iter()
            .find(|m| matches!(m, SeatServerMessage::Hello(_)))
            .unwrap();
        s.apply(hello);
        s.apply(turn_with_queue(1, 0));
        for z in [2, 3] {
            s.queue_add("move_to", serde_json::json!({"target_zone": z}), "click")
                .unwrap();
        }
        s.answer(1, "wait_for", serde_json::json!({}), "key")
            .unwrap();
        // The world runs: the back cannot go, the front can.
        assert_eq!(s.queue_remove(1), Err(QueueError::FrontOnly));
        assert!(s.queue_remove(0).is_ok());
        assert_eq!(s.queue.len(), 1);
        // A replace is always safe, and a wait cannot be the next command.
        assert_eq!(
            s.queue_replace("wait_for", serde_json::json!({}), "key"),
            Err(QueueError::NotACommand("wait_for".into()))
        );
        s.queue_replace("gather", serde_json::json!({"resource_node": 4}), "key")
            .unwrap();
        assert_eq!(s.queue.len(), 1);
        assert_eq!(s.queue[0].tool, "gather");
        assert_eq!(s.queue_remove(3), Err(QueueError::Empty));
    }

    #[test]
    fn a_receipt_shows_what_the_seat_sent() {
        let mut s = SeatState::new(false);
        let send: SeatServerMessage = serde_json::from_value(serde_json::json!({
            "type": "result", "seq": 1, "turn_id": 3, "tool": "send_message",
            "arguments": {"to": "all", "kind": "claim", "zone": 2, "eta_ticks": 160,
                          "note": "on my way"},
            "source": "composer", "content": "", "charge_ticks": 16,
            "decided_tick": 35, "land_tick": 51
        }))
        .unwrap();
        s.apply(send);
        let later: SeatServerMessage = serde_json::from_value(serde_json::json!({
            "type": "result", "seq": 2, "turn_id": 4, "tool": "wait_for",
            "arguments": {}, "source": "auto",
            "content": "{\"sent\":[{\"tick\":52,\"to\":\"all\",\"kind\":\"claim\",\"cost\":1,\"status\":\"delivered\",\"delivered_to\":[1]},{\"tick\":52,\"to\":\"all\",\"kind\":\"note\",\"cost\":1,\"status\":\"delivered\",\"delivered_to\":[1]}]}",
            "charge_ticks": 0, "decided_tick": 52, "land_tick": 52
        }))
        .unwrap();
        s.apply(later);
        let texts: Vec<&str> = s.log.iter().map(|l| l.text.as_str()).collect();
        assert_eq!(
            texts,
            vec![
                "you: claim zone 2, eta 160, cost 1, reached Kepler",
                "you: note \"on my way\", cost 1, reached Kepler",
            ]
        );
    }

    #[test]
    fn a_read_only_seat_never_answers() {
        let mut s = SeatState::new(true);
        s.apply(turn(1, &["wait_for"]));
        assert_eq!(s.open_turn().map(|t| t.turn_id), Some(1));
        assert_eq!(
            s.answer(1, "wait_for", serde_json::json!({}), "click"),
            Err(AnswerError::ReadOnly)
        );
        assert!(s.answered.is_empty());
    }

    #[test]
    fn a_turn_the_runner_answered_is_closed() {
        let mut s = SeatState::new(false);
        let capture = fixtures::capture();
        for m in capture {
            s.apply(m);
        }
        // Turn 1's result (an advance) is in: no turn is open.
        assert!(s.open_turn().is_none());
        assert_eq!(
            s.answer(1, "wait_for", serde_json::json!({}), "click"),
            Err(AnswerError::Ended)
        );
    }
}
