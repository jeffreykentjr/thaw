//! The seat route (`docs/reboot/human_seat_design.md` sections 6.4 and 15,
//! HS-3): one person's browser plays one scientist through the bridge.
//!
//! ```text
//! browser --ws /seat/<id>?token=..--> bridge --DEALER--> runner ROUTER
//!         <------------- seat messages (JSON) ---        <--------
//! ```
//!
//! - **Routes.** `/` and `/spectate` serve the spectator stream; `/seat/<id>`
//!   serves seat `<id>`. Anything else is an HTTP 404, and so is a seat the
//!   session does not have.
//! - **Tokens.** Each seat has its own token (`--seat-tokens`), checked in the
//!   handshake in constant time; a missing or wrong token is an HTTP 401. The
//!   token travels in the query string because the browser's WebSocket API
//!   cannot set headers, so no log line here prints a query string.
//! - **Spectator gating.** With seat tokens configured, the spectator route
//!   always needs a token: the observer token, or a seat's token after the
//!   runner has sent that seat its `end` (HTTP 403 before). A request with no
//!   token is an HTTP 401, whether or not an observer token is set, so a
//!   seat's browser cannot open the full stream by leaving its token off.
//!   Without an observer token only the seats' reveals are served. A bridge
//!   started without `--seat-tokens` never reaches this module and serves the
//!   spectator stream to anyone, as it always has.
//! - **One seat per connection, one connection per seat.** A second connection
//!   with the seat's token takes the seat over: the first is closed with close
//!   code [`CLOSE_TAKEN_OVER`], which a client must not reconnect from, or two
//!   tabs would take the seat from each other forever.
//! - **Relay.** One ZMQ DEALER for the session connects to the runner's
//!   loopback ROUTER (`seat_router` in the runner's endpoints file). Frames are
//!   `[seat id, relay key, JSON]` toward the runner and `[seat id, JSON]` back.
//!   The browser's messages are forwarded as they are, its `resume` (the
//!   first message on every open, with its last seq) included: the bridge
//!   sends no `resume` of its own. It adds `detach` when the connection
//!   closes, and a `ping` whenever the client has sent nothing for
//!   [`PING_EVERY`] (the runner counts 15 seconds of silence as detached).
//!   The runner's answers to the bridge's own pings are not passed on.
//! - **Never dropped.** Every runner message is decoded as a
//!   `SeatServerMessage` first (the Rust types are the seat's allowlist, so a
//!   message outside them is dropped and counted). A slow client's queue drops
//!   only superseded `view` and `clock` messages, never `turn`, `result`,
//!   `error`, `hello`, `pong` or `end`.
//! - **After the end.** The bridge keeps the seat's last `hello` and its `end`,
//!   and a connection that opens after the end gets those two (the runner has
//!   gone by then); what a client sends after the end goes nowhere.

use std::collections::{BTreeMap, HashSet};
use std::net::TcpStream;
use std::path::Path;
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{Arc, Mutex, mpsc};
use std::time::{Duration, Instant};

use serde::Deserialize;
use thaw_protocol::seat::{SeatClientMessage, SeatDetach, SeatPing, SeatServerMessage};
use tungstenite::handshake::server::ErrorResponse;
use tungstenite::http::{StatusCode, Uri};
use tungstenite::protocol::CloseFrame;
use tungstenite::protocol::frame::coding::CloseCode;
use tungstenite::{Message, WebSocket};

use crate::{ClientQueue, Limits, Pushed, is_timeout, write_error};

/// Close code sent to a connection whose seat another connection took over.
/// A client must not reconnect after it.
pub const CLOSE_TAKEN_OVER: u16 = 4001;

/// The bridge pings the runner for a client that has been silent this long.
pub const PING_EVERY: Duration = Duration::from_secs(5);

/// The bridge's own ping nonces start here, far above any a browser counts
/// up to, so the runner's answers to them can be told apart and held back.
pub const BRIDGE_NONCE_BASE: u64 = 1 << 40;

/// How often the relay thread looks for messages to send to the runner.
const RELAY_POLL: Duration = Duration::from_millis(5);

/// The bridge's own pings outstanding per seat before the oldest are
/// forgotten (a runner that never answers must not grow the set).
const NONCES_KEPT: usize = 64;

/// Where a handshake leads.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Route {
    Spectate,
    Seat { seat: u32 },
}

/// The tokens and timings of a seat session.
#[derive(Debug, Clone)]
pub struct SeatConfig {
    /// seat id to its token.
    pub tokens: BTreeMap<u32, String>,
    /// The spectator route's token, if it has one.
    pub observer_token: Option<String>,
    pub ping_every: Duration,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct TokensFile {
    seats: BTreeMap<String, String>,
    #[serde(default)]
    observer: Option<String>,
}

impl SeatConfig {
    /// Parse a tokens file: `{"seats": {"0": "<token>"}, "observer": "<token>"}`
    /// (`observer` may be left out or null).
    pub fn from_tokens_json(text: &str) -> Result<Self, String> {
        let file: TokensFile =
            serde_json::from_str(text).map_err(|e| format!("seat tokens: {e}"))?;
        let mut tokens = BTreeMap::new();
        for (seat, token) in file.seats {
            let seat: u32 = seat
                .parse()
                .map_err(|_| format!("seat tokens: {seat:?} is not a seat id"))?;
            if token.len() < 16 {
                return Err(format!(
                    "seat tokens: the token of seat {seat} is shorter than 16 characters"
                ));
            }
            tokens.insert(seat, token);
        }
        if let Some(token) = &file.observer
            && token.len() < 16
        {
            return Err("seat tokens: the observer token is shorter than 16 characters".into());
        }
        Ok(Self {
            tokens,
            observer_token: file.observer,
            ping_every: PING_EVERY,
        })
    }
}

/// The runner's seat endpoints file (`--seat-endpoints-file` of
/// `llm_agent.py`), as far as the bridge needs it.
#[derive(Debug, Clone, Deserialize)]
pub struct RunnerEndpoints {
    pub seat_router: String,
    pub relay_key: String,
    pub seats: Vec<u32>,
}

impl RunnerEndpoints {
    pub fn parse(text: &str) -> Result<Self, String> {
        serde_json::from_str(text).map_err(|e| format!("seat endpoints: {e}"))
    }

    /// Wait up to `timeout` for the runner to write its endpoints file (the
    /// runner writes it once its ROUTER is bound; a half-written file is
    /// read again).
    pub fn wait_for(path: &Path, timeout: Duration) -> Result<Self, String> {
        let deadline = Instant::now() + timeout;
        loop {
            let last = match std::fs::read_to_string(path) {
                Ok(text) => match Self::parse(&text) {
                    Ok(endpoints) => return Ok(endpoints),
                    Err(e) => e,
                },
                Err(e) => format!("{}: {e}", path.display()),
            };
            if Instant::now() >= deadline {
                return Err(format!("no seat endpoints after {timeout:?}: {last}"));
            }
            std::thread::sleep(Duration::from_millis(100));
        }
    }
}

/// Counters for the stats line and the tests.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct SeatStats {
    /// Messages relayed to the runner (the client's and the bridge's own).
    pub to_runner: u64,
    /// Runner messages passed to a client or kept for one.
    pub from_runner: u64,
    /// Superseded views and clock states dropped for a slow client.
    pub dropped: u64,
    /// Runner frames that were not a seat message of a known seat.
    pub refused: u64,
    pub takeovers: u64,
}

struct SeatConn {
    id: u64,
    queue: Arc<ClientQueue<Message>>,
    taken_over: Arc<AtomicBool>,
}

struct SeatSlot {
    token: String,
    conn: Option<SeatConn>,
    next_conn: u64,
    ended: bool,
    hello: Option<String>,
    end: Option<String>,
    bridge_nonces: HashSet<u64>,
}

/// The seat side of the bridge: tokens, the connection bound to each seat,
/// and the relay to the runner.
pub struct SeatRelay {
    observer_token: Option<String>,
    ping_every: Duration,
    slots: Mutex<BTreeMap<u32, SeatSlot>>,
    outbox: Mutex<mpsc::Sender<ToRunner>>,
    inbox: Mutex<Option<mpsc::Receiver<ToRunner>>>,
    next_nonce: AtomicU64,
    stop: AtomicBool,
    stats: Mutex<SeatStats>,
}

/// A message for the runner: the seat and the JSON.
type ToRunner = (u32, Vec<u8>);

/// A connection bound to a seat by [`SeatRelay::attach`].
pub struct Attached {
    pub conn_id: u64,
    pub taken_over: Arc<AtomicBool>,
}

/// Constant-time comparison (the length is not secret).
fn ct_eq(a: &[u8], b: &[u8]) -> bool {
    a.len() == b.len() && a.iter().zip(b).fold(0u8, |acc, (x, y)| acc | (x ^ y)) == 0
}

fn client_message(message: &SeatClientMessage) -> Vec<u8> {
    serde_json::to_vec(message).expect("seat client messages always serialize")
}

impl SeatRelay {
    pub fn new(config: SeatConfig) -> Arc<Self> {
        let (tx, rx) = mpsc::channel();
        let slots = config
            .tokens
            .into_iter()
            .map(|(seat, token)| {
                let slot = SeatSlot {
                    token,
                    conn: None,
                    next_conn: 0,
                    ended: false,
                    hello: None,
                    end: None,
                    bridge_nonces: HashSet::new(),
                };
                (seat, slot)
            })
            .collect();
        Arc::new(Self {
            observer_token: config.observer_token,
            ping_every: config.ping_every,
            slots: Mutex::new(slots),
            outbox: Mutex::new(tx),
            inbox: Mutex::new(Some(rx)),
            next_nonce: AtomicU64::new(BRIDGE_NONCE_BASE),
            stop: AtomicBool::new(false),
            stats: Mutex::new(SeatStats::default()),
        })
    }

    fn lock(&self) -> std::sync::MutexGuard<'_, BTreeMap<u32, SeatSlot>> {
        self.slots.lock().expect("seat slots lock poisoned")
    }

    fn count(&self, f: impl FnOnce(&mut SeatStats)) {
        f(&mut self.stats.lock().expect("seat stats lock poisoned"));
    }

    pub fn stats(&self) -> SeatStats {
        self.stats.lock().expect("seat stats lock poisoned").clone()
    }

    pub fn seats(&self) -> Vec<u32> {
        self.lock().keys().copied().collect()
    }

    pub fn has_seat(&self, seat: u32) -> bool {
        self.lock().contains_key(&seat)
    }

    /// Whether `token` is `seat`'s token.
    pub fn seat_token_ok(&self, seat: u32, token: &str) -> bool {
        self.lock()
            .get(&seat)
            .is_some_and(|slot| ct_eq(slot.token.as_bytes(), token.as_bytes()))
    }

    /// The seat whose token `token` is. Every seat's token is compared, so
    /// the time taken does not say which one matched.
    pub fn seat_of_token(&self, token: &str) -> Option<u32> {
        let mut found = None;
        for (seat, slot) in self.lock().iter() {
            if ct_eq(slot.token.as_bytes(), token.as_bytes()) {
                found = Some(*seat);
            }
        }
        found
    }

    pub fn observer_token_ok(&self, token: &str) -> Option<bool> {
        self.observer_token
            .as_ref()
            .map(|expected| ct_eq(expected.as_bytes(), token.as_bytes()))
    }

    pub fn has_observer_token(&self) -> bool {
        self.observer_token.is_some()
    }

    /// Whether the runner has sent this seat its `end`.
    pub fn ended(&self, seat: u32) -> bool {
        self.lock().get(&seat).is_some_and(|slot| slot.ended)
    }

    /// Queue a message for the runner.
    pub fn to_runner(&self, seat: u32, payload: Vec<u8>) {
        let _ = self
            .outbox
            .lock()
            .expect("seat outbox lock poisoned")
            .send((seat, payload));
    }

    /// A client's message, forwarded as it is until the seat's end (the
    /// runner has gone after it).
    pub fn from_client(&self, seat: u32, payload: Vec<u8>) {
        if !self.ended(seat) {
            self.to_runner(seat, payload);
        }
    }

    /// Ping the runner on behalf of a silent client.
    pub fn ping(&self, seat: u32) {
        let nonce = self.next_nonce.fetch_add(1, Ordering::SeqCst);
        {
            let mut slots = self.lock();
            let Some(slot) = slots.get_mut(&seat) else {
                return;
            };
            if slot.bridge_nonces.len() >= NONCES_KEPT {
                slot.bridge_nonces.clear();
            }
            slot.bridge_nonces.insert(nonce);
        }
        self.to_runner(
            seat,
            client_message(&SeatClientMessage::Ping(SeatPing { nonce })),
        );
    }

    /// Bind a new connection to `seat`, taking the seat over from any
    /// connection bound to it. The client resumes itself; after the end the
    /// connection gets the kept `hello` and `end`.
    pub fn attach(&self, seat: u32, queue: Arc<ClientQueue<Message>>) -> Attached {
        let taken_over = Arc::new(AtomicBool::new(false));
        let (conn_id, took_over) = {
            let mut slots = self.lock();
            let slot = slots
                .get_mut(&seat)
                .expect("attach is called for a seat the handshake found");
            let took_over = if let Some(old) = slot.conn.take() {
                old.taken_over.store(true, Ordering::SeqCst);
                old.queue.close();
                true
            } else {
                false
            };
            let conn_id = slot.next_conn;
            slot.next_conn += 1;
            slot.conn = Some(SeatConn {
                id: conn_id,
                queue: queue.clone(),
                taken_over: taken_over.clone(),
            });
            if slot.ended {
                for kept in [&slot.hello, &slot.end].into_iter().flatten() {
                    queue.push_keeping(false, Message::text(kept.clone()));
                }
            }
            (conn_id, took_over)
        };
        if took_over {
            self.count(|s| s.takeovers += 1);
            eprintln!("thaw-bridge: seat {seat}: taken over by a new connection");
        }
        Attached {
            conn_id,
            taken_over,
        }
    }

    /// Unbind a connection that closed. The runner hears `detach` unless
    /// the connection was taken over (the seat is still attached) or the
    /// episode has ended.
    pub fn release(&self, seat: u32, conn_id: u64) {
        let detach = {
            let mut slots = self.lock();
            let Some(slot) = slots.get_mut(&seat) else {
                return;
            };
            if slot.conn.as_ref().map(|c| c.id) != Some(conn_id) {
                return;
            }
            slot.conn = None;
            !slot.ended
        };
        if detach {
            self.to_runner(
                seat,
                client_message(&SeatClientMessage::Detach(SeatDetach {})),
            );
        }
    }

    /// One `[seat id, JSON]` frame from the runner.
    pub fn from_runner(&self, frames: &[Vec<u8>]) {
        let [seat, payload] = frames else {
            self.count(|s| s.refused += 1);
            return;
        };
        let Some(seat) = std::str::from_utf8(seat)
            .ok()
            .and_then(|s| s.parse::<u32>().ok())
        else {
            self.count(|s| s.refused += 1);
            return;
        };
        self.deliver(seat, payload);
    }

    /// Pass one runner message to the seat's connection, keeping `hello`
    /// and `end` for later connections.
    pub fn deliver(&self, seat: u32, payload: &[u8]) {
        let message: SeatServerMessage = match serde_json::from_slice(payload) {
            Ok(message) => message,
            Err(e) => {
                self.count(|s| s.refused += 1);
                let kind = serde_json::from_slice::<serde_json::Value>(payload)
                    .ok()
                    .and_then(|v| v.get("type").and_then(|t| t.as_str()).map(str::to_owned))
                    .unwrap_or_else(|| "unreadable".to_owned());
                eprintln!(
                    "thaw-bridge: seat {seat}: dropped a runner '{kind}' message this bridge \
                     (seat protocol {}) cannot decode: {e}. An unknown field means the \
                     runner is newer than this bridge; rebuild thaw-bridge.",
                    thaw_protocol::seat::SEAT_PROTOCOL_VERSION
                );
                return;
            }
        };
        let text = String::from_utf8_lossy(payload).into_owned();
        let pushed = {
            let mut slots = self.lock();
            let Some(slot) = slots.get_mut(&seat) else {
                drop(slots);
                self.count(|s| s.refused += 1);
                return;
            };
            match &message {
                SeatServerMessage::Hello(_) => slot.hello = Some(text.clone()),
                SeatServerMessage::End(_) => {
                    slot.ended = true;
                    slot.end = Some(text.clone());
                }
                SeatServerMessage::Pong(pong) if slot.bridge_nonces.remove(&pong.nonce) => {
                    return;
                }
                _ => {}
            }
            let droppable = matches!(
                message,
                SeatServerMessage::View(_) | SeatServerMessage::Clock(_)
            );
            slot.conn
                .as_ref()
                .map(|conn| conn.queue.push_keeping(droppable, Message::text(text)))
        };
        self.count(|s| {
            s.from_runner += 1;
            if pushed == Some(Pushed::DroppedOldest) {
                s.dropped += 1;
            }
        });
    }

    /// Stop the relay thread (tests).
    pub fn stop(&self) {
        self.stop.store(true, Ordering::SeqCst);
    }

    /// Relay between the seats and the runner until [`SeatRelay::stop`]:
    /// one DEALER connected to the runner's ROUTER.
    pub fn run(&self, endpoints: &RunnerEndpoints) -> Result<(), String> {
        let rx = self
            .inbox
            .lock()
            .expect("seat inbox lock poisoned")
            .take()
            .ok_or("the seat relay is already running")?;
        for seat in &endpoints.seats {
            if !self.has_seat(*seat) {
                return Err(format!(
                    "the runner serves seat {seat}, which has no token (--seat-tokens)"
                ));
            }
        }
        let ctx = zmq::Context::new();
        let dealer = ctx
            .socket(zmq::DEALER)
            .map_err(|e| format!("create DEALER socket: {e}"))?;
        dealer
            .set_linger(0)
            .map_err(|e| format!("set linger: {e}"))?;
        dealer
            .connect(&endpoints.seat_router)
            .map_err(|e| format!("connect {}: {e}", endpoints.seat_router))?;
        let key = endpoints.relay_key.as_bytes();
        let poll_ms = RELAY_POLL.as_millis() as i64;
        while !self.stop.load(Ordering::SeqCst) {
            loop {
                match rx.try_recv() {
                    Ok((seat, payload)) => {
                        let seat = seat.to_string();
                        let frames: [&[u8]; 3] = [seat.as_bytes(), key, &payload];
                        match dealer.send_multipart(frames, zmq::DONTWAIT) {
                            Ok(()) => self.count(|s| s.to_runner += 1),
                            Err(e) => eprintln!(
                                "thaw-bridge: seat {seat}: could not relay a message to \
                                 the runner: {e}"
                            ),
                        }
                    }
                    Err(mpsc::TryRecvError::Empty) => break,
                    Err(mpsc::TryRecvError::Disconnected) => return Ok(()),
                }
            }
            let ready = dealer
                .poll(zmq::POLLIN, poll_ms)
                .map_err(|e| format!("poll: {e}"))?;
            if ready > 0 {
                loop {
                    match dealer.recv_multipart(zmq::DONTWAIT) {
                        Ok(frames) => self.from_runner(&frames),
                        Err(zmq::Error::EAGAIN) => break,
                        Err(e) => return Err(format!("recv: {e}")),
                    }
                }
            }
        }
        Ok(())
    }
}

fn query_param(query: &str, key: &str) -> Option<String> {
    query.split('&').find_map(|pair| {
        let (k, v) = pair.split_once('=').unwrap_or((pair, ""));
        (k == key).then(|| percent_decode(v))
    })
}

fn percent_decode(text: &str) -> String {
    let bytes = text.as_bytes();
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        let hex = |b: u8| (b as char).to_digit(16);
        match bytes[i] {
            b'%' if i + 2 < bytes.len() => match (hex(bytes[i + 1]), hex(bytes[i + 2])) {
                (Some(h), Some(l)) => {
                    out.push((h * 16 + l) as u8);
                    i += 3;
                    continue;
                }
                _ => out.push(b'%'),
            },
            b'+' => out.push(b' '),
            b => out.push(b),
        }
        i += 1;
    }
    String::from_utf8_lossy(&out).into_owned()
}

/// A handshake refused with an HTTP status and a reason (never the token).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Refusal {
    pub status: StatusCode,
    pub why: &'static str,
}

impl Refusal {
    pub fn response(&self) -> ErrorResponse {
        let mut response = ErrorResponse::new(Some(self.why.to_string()));
        *response.status_mut() = self.status;
        response
    }
}

fn refusal(status: StatusCode, why: &'static str) -> Refusal {
    Refusal { status, why }
}

/// Route a handshake request (see the module docs).
pub fn authorize(uri: &Uri, relay: &SeatRelay) -> Result<Route, Refusal> {
    let path = uri.path();
    let path = if path.len() > 1 {
        path.trim_end_matches('/')
    } else {
        path
    };
    let query = uri.query().unwrap_or("");
    let token = query_param(query, "token");
    if path == "/" || path == "/spectate" {
        return match token {
            None => Err(refusal(
                StatusCode::UNAUTHORIZED,
                "the spectator stream needs a token",
            )),
            Some(token) => {
                if let Some(seat) = relay.seat_of_token(&token) {
                    if relay.ended(seat) {
                        Ok(Route::Spectate)
                    } else {
                        Err(refusal(
                            StatusCode::FORBIDDEN,
                            "a seat's spectator stream opens when its episode ends",
                        ))
                    }
                } else if relay.observer_token_ok(&token) == Some(true) {
                    Ok(Route::Spectate)
                } else {
                    Err(refusal(StatusCode::UNAUTHORIZED, "wrong token"))
                }
            }
        };
    }
    let Some(id) = path.strip_prefix("/seat/") else {
        return Err(refusal(StatusCode::NOT_FOUND, "no such route"));
    };
    let Some(seat) = id.parse::<u32>().ok().filter(|s| relay.has_seat(*s)) else {
        return Err(refusal(StatusCode::NOT_FOUND, "no such seat"));
    };
    match token {
        Some(token) if relay.seat_token_ok(seat, &token) => {}
        _ => {
            return Err(refusal(
                StatusCode::UNAUTHORIZED,
                "wrong or missing seat token",
            ));
        }
    }
    Ok(Route::Seat { seat })
}

/// Serve one seat connection until it closes or is taken over.
pub fn serve_seat(
    mut ws: WebSocket<TcpStream>,
    relay: &SeatRelay,
    seat: u32,
    limits: Limits,
) -> Result<(), String> {
    let queue = Arc::new(ClientQueue::<Message>::new(limits.client_queue));
    let attached = relay.attach(seat, queue.clone());
    let mut last_client = Instant::now();
    let result = loop {
        match queue.pop_all(Duration::from_millis(20)) {
            None => break Ok(()),
            Some(batch) if batch.is_empty() => {}
            Some(batch) => {
                let mut failed = None;
                for message in batch {
                    if let Err(e) = ws.write(message) {
                        failed = Some(write_error(e));
                        break;
                    }
                }
                if failed.is_none()
                    && let Err(e) = ws.flush()
                {
                    failed = Some(write_error(e));
                }
                if let Some(e) = failed {
                    break Err(e);
                }
            }
        }
        match ws.read() {
            Ok(Message::Text(text)) => {
                relay.from_client(seat, text.as_bytes().to_vec());
                last_client = Instant::now();
            }
            Ok(Message::Binary(bytes)) => {
                relay.from_client(seat, bytes.to_vec());
                last_client = Instant::now();
            }
            Ok(Message::Close(_)) => break Ok(()),
            Ok(_) => {}
            Err(e) if is_timeout(&e) => {}
            Err(tungstenite::Error::ConnectionClosed | tungstenite::Error::AlreadyClosed) => {
                break Ok(());
            }
            Err(e) => break Err(format!("read: {e}")),
        }
        if last_client.elapsed() >= relay.ping_every && !relay.ended(seat) {
            relay.ping(seat);
            last_client = Instant::now();
        }
    };
    queue.close();
    if attached.taken_over.load(Ordering::SeqCst) {
        let frame = CloseFrame {
            code: CloseCode::from(CLOSE_TAKEN_OVER),
            reason: "taken over by another connection".into(),
        };
        let _ = ws.close(Some(frame));
        finish_close(&mut ws);
    } else {
        relay.release(seat, attached.conn_id);
        let _ = ws.close(None);
        finish_close(&mut ws);
    }
    result
}

/// Send the close frame and wait briefly for the client's answer.
fn finish_close(ws: &mut WebSocket<TcpStream>) {
    let deadline = Instant::now() + Duration::from_millis(500);
    while Instant::now() < deadline {
        match ws.read() {
            Ok(_) => {}
            Err(e) if is_timeout(&e) => {
                let _ = ws.flush();
            }
            Err(_) => return,
        }
    }
}

#[cfg(test)]
mod tests {
    use std::net::TcpListener;

    use serde_json::{Value, json};

    use super::*;
    use crate::{Hub, SharedHub, run_listener_with};

    const TOK0: &str = "seat0-token-0123456789abcdef";
    const TOK1: &str = "seat1-token-0123456789abcdef";
    const OBS: &str = "observer-token-0123456789abc";
    const KEY: &str = "relay-key-0123456789abcdef0123";

    const HELLO: &str = include_str!("../../thaw-protocol/tests/fixtures/seat/server_hello.json");
    const TURN: &str = include_str!("../../thaw-protocol/tests/fixtures/seat/server_turn.json");
    const VIEW: &str = include_str!("../../thaw-protocol/tests/fixtures/seat/server_view.json");
    const END: &str = include_str!("../../thaw-protocol/tests/fixtures/seat/server_end.json");
    const COMMAND: &str =
        include_str!("../../thaw-protocol/tests/fixtures/seat/client_command.json");

    /// A fixture as the compact one-line JSON the runner sends.
    fn compact(fixture: &str) -> String {
        serde_json::to_string(&serde_json::from_str::<Value>(fixture).unwrap()).unwrap()
    }

    fn with_field(fixture: &str, key: &str, value: Value) -> String {
        let mut v: Value = serde_json::from_str(fixture).unwrap();
        v[key] = value;
        v.to_string()
    }

    fn config(observer: bool, ping_every: Duration) -> SeatConfig {
        SeatConfig {
            tokens: BTreeMap::from([(0, TOK0.to_string()), (1, TOK1.to_string())]),
            observer_token: observer.then(|| OBS.to_string()),
            ping_every,
        }
    }

    fn relay(observer: bool) -> Arc<SeatRelay> {
        SeatRelay::new(config(observer, PING_EVERY))
    }

    /// The messages a relay has queued for the runner (the relay thread is
    /// not running).
    fn outbox(relay: &SeatRelay) -> mpsc::Receiver<ToRunner> {
        relay.inbox.lock().unwrap().take().unwrap()
    }

    fn drained(rx: &mpsc::Receiver<ToRunner>) -> Vec<(u32, Value)> {
        rx.try_iter()
            .map(|(seat, bytes)| (seat, serde_json::from_slice(&bytes).unwrap()))
            .collect()
    }

    fn texts(queue: &ClientQueue<Message>) -> Vec<Value> {
        queue
            .pop_all(Duration::ZERO)
            .unwrap_or_default()
            .into_iter()
            .map(|m| serde_json::from_str(m.to_text().unwrap()).unwrap())
            .collect()
    }

    fn route(relay: &SeatRelay, uri: &str) -> Result<Route, StatusCode> {
        authorize(&uri.parse().unwrap(), relay).map_err(|r| r.status)
    }

    #[test]
    fn the_tokens_file_parses_and_refuses_short_tokens() {
        let ok = format!(r#"{{"seats": {{"0": "{TOK0}"}}, "observer": "{OBS}"}}"#);
        let config = SeatConfig::from_tokens_json(&ok).unwrap();
        assert_eq!(config.tokens[&0], TOK0);
        assert_eq!(config.observer_token.as_deref(), Some(OBS));
        let no_observer = format!(r#"{{"seats": {{"0": "{TOK0}"}}}}"#);
        assert!(
            SeatConfig::from_tokens_json(&no_observer)
                .unwrap()
                .observer_token
                .is_none()
        );
        assert!(SeatConfig::from_tokens_json(r#"{"seats": {"0": "short"}}"#).is_err());
        let bad_seat = format!(r#"{{"seats": {{"x": "{TOK0}"}}}}"#);
        assert!(SeatConfig::from_tokens_json(&bad_seat).is_err());
        let extra = format!(r#"{{"seats": {{"0": "{TOK0}"}}, "relay_key": "k"}}"#);
        assert!(SeatConfig::from_tokens_json(&extra).is_err());
        let endpoints = RunnerEndpoints::parse(
            r#"{"seat_router": "tcp://127.0.0.1:5", "relay_key": "k", "seats": [0],
                "session_id": "s", "pid": 1}"#,
        )
        .unwrap();
        assert_eq!(endpoints.seats, vec![0]);
    }

    #[test]
    fn the_handshake_routes_on_the_path_and_checks_the_seat_token() {
        let r = relay(false);
        assert_eq!(
            route(&r, &format!("/seat/0?token={TOK0}&last_seq=7")),
            Ok(Route::Seat { seat: 0 })
        );
        assert_eq!(
            route(&r, &format!("/seat/1/?last_seq=x&token={TOK1}")),
            Ok(Route::Seat { seat: 1 })
        );
        // A percent-encoded token decodes to the same token.
        let encoded: String = TOK0.replace('-', "%2D");
        assert_eq!(
            route(&r, &format!("/seat/0?token={encoded}")),
            Ok(Route::Seat { seat: 0 })
        );
        // Seat 1's token does not open seat 0, and no token opens nothing.
        let unauthorized = Err(StatusCode::UNAUTHORIZED);
        assert_eq!(route(&r, &format!("/seat/0?token={TOK1}")), unauthorized);
        assert_eq!(route(&r, "/seat/0"), unauthorized);
        assert_eq!(route(&r, &format!("/seat/0?token={TOK0}x")), unauthorized);
        let not_found = Err(StatusCode::NOT_FOUND);
        assert_eq!(route(&r, &format!("/seat/2?token={TOK0}")), not_found);
        assert_eq!(route(&r, "/seat/zero"), not_found);
        assert_eq!(route(&r, "/seats"), not_found);
        assert_eq!(route(&r, "/?token=junk-junk-junk-junk"), unauthorized);
    }

    #[test]
    fn the_spectator_route_refuses_a_request_with_no_token() {
        // With seat tokens configured the spectator route is closed to a
        // request with no token, with or without an observer token, so a
        // seat's browser cannot open the full stream by leaving its token off.
        for observer in [false, true] {
            let r = relay(observer);
            let unauthorized = Err(StatusCode::UNAUTHORIZED);
            assert_eq!(route(&r, "/"), unauthorized, "observer={observer}");
            assert_eq!(route(&r, "/spectate"), unauthorized);
            assert_eq!(route(&r, "/spectate/"), unauthorized);
            assert_eq!(route(&r, "/spectate?token="), unauthorized);
            assert_eq!(route(&r, "/spectate?last_seq=3"), unauthorized);
            // Before the end a seat token is refused; after it, it opens the
            // seat's reveal.
            let forbidden = Err(StatusCode::FORBIDDEN);
            assert_eq!(route(&r, &format!("/spectate?token={TOK0}")), forbidden);
            r.deliver(0, END.as_bytes());
            assert_eq!(
                route(&r, &format!("/spectate?token={TOK0}")),
                Ok(Route::Spectate)
            );
            assert_eq!(route(&r, "/spectate"), unauthorized);
            // Without an observer token nothing else opens the stream.
            let observer_route = route(&r, &format!("/spectate?token={OBS}"));
            if observer {
                assert_eq!(observer_route, Ok(Route::Spectate));
            } else {
                assert_eq!(observer_route, unauthorized);
            }
        }
    }

    #[test]
    fn a_seat_token_opens_the_spectator_route_only_after_the_end() {
        let r = relay(true);
        let forbidden = Err(StatusCode::FORBIDDEN);
        assert_eq!(route(&r, "/"), Err(StatusCode::UNAUTHORIZED));
        assert_eq!(route(&r, &format!("/?token={OBS}")), Ok(Route::Spectate));
        assert_eq!(
            route(&r, &format!("/spectate?token={OBS}")),
            Ok(Route::Spectate)
        );
        assert_eq!(route(&r, &format!("/spectate?token={TOK0}")), forbidden);
        // The observer token is not a seat token.
        let seat_with_observer = route(&r, &format!("/seat/0?token={OBS}"));
        assert_eq!(seat_with_observer, Err(StatusCode::UNAUTHORIZED));
        r.deliver(0, END.as_bytes());
        assert!(r.ended(0) && !r.ended(1));
        assert_eq!(
            route(&r, &format!("/spectate?token={TOK0}")),
            Ok(Route::Spectate)
        );
        assert_eq!(route(&r, &format!("/spectate?token={TOK1}")), forbidden);
    }

    #[test]
    fn a_seat_queue_drops_superseded_views_and_nothing_else() {
        let q = ClientQueue::<&str>::new(2);
        assert_eq!(q.push_keeping(true, "view1"), Pushed::Queued);
        assert_eq!(q.push_keeping(false, "turn"), Pushed::Queued);
        assert_eq!(q.push_keeping(true, "view2"), Pushed::DroppedOldest);
        assert_eq!(q.push_keeping(false, "result"), Pushed::DroppedOldest);
        // Nothing droppable left: the queue grows rather than lose a turn.
        assert_eq!(q.push_keeping(false, "end"), Pushed::Queued);
        let left = q.pop_all(Duration::ZERO).unwrap();
        assert_eq!(left, vec!["turn", "result", "end"]);
    }

    #[test]
    fn runner_messages_are_checked_and_the_bridges_pongs_held_back() {
        let r = relay(false);
        let rx = outbox(&r);
        let q = Arc::new(ClientQueue::new(16));
        r.attach(0, q.clone());
        // The bridge sends no resume of its own; the client's goes through.
        assert!(drained(&rx).is_empty());
        let resume = json!({"type": "resume", "last_seq": 5});
        r.from_client(0, resume.to_string().into_bytes());
        assert_eq!(drained(&rx), vec![(0, resume)]);
        r.deliver(0, TURN.as_bytes());
        assert_eq!(
            texts(&q),
            vec![serde_json::from_str::<Value>(TURN).unwrap()]
        );
        // Outside the seat protocol: not JSON, an unknown field, an unknown
        // type, a seat the session does not have, bad framing.
        r.deliver(0, b"not json");
        r.deliver(
            0,
            with_field(TURN, "teammate_thinking", json!(1)).as_bytes(),
        );
        r.deliver(0, br#"{"type": "frame", "seq": 3}"#);
        r.deliver(7, TURN.as_bytes());
        r.from_runner(&[b"0".to_vec()]);
        r.from_runner(&[b"zero".to_vec(), TURN.as_bytes().to_vec()]);
        assert!(texts(&q).is_empty());
        assert_eq!(r.stats().refused, 6);
        // The bridge's own ping: its pong stops here, the client's does not.
        r.ping(0);
        let sent = drained(&rx);
        let nonce = sent[0].1["nonce"].as_u64().unwrap();
        assert!(nonce >= BRIDGE_NONCE_BASE && sent[0].1["type"] == "ping");
        let pong = |seq: u64, nonce: u64| json!({"type": "pong", "seq": seq, "nonce": nonce});
        r.deliver(0, pong(9, nonce).to_string().as_bytes());
        r.deliver(0, pong(10, 3).to_string().as_bytes());
        let got = texts(&q);
        assert_eq!(got.len(), 1);
        assert_eq!(got[0]["nonce"], 3);
        // A second pong with the bridge's nonce is not the bridge's any more.
        r.deliver(0, pong(11, nonce).to_string().as_bytes());
        assert_eq!(texts(&q).len(), 1);
    }

    #[test]
    fn a_takeover_closes_the_old_connection_and_only_a_close_detaches() {
        let r = relay(false);
        let rx = outbox(&r);
        let first = Arc::new(ClientQueue::new(16));
        let a = r.attach(0, first.clone());
        let second = Arc::new(ClientQueue::new(16));
        let b = r.attach(0, second.clone());
        assert!(a.taken_over.load(Ordering::SeqCst));
        assert!(!b.taken_over.load(Ordering::SeqCst));
        assert!(
            first.pop_all(Duration::ZERO).is_none(),
            "the first queue is closed"
        );
        assert_eq!(r.stats().takeovers, 1);
        assert!(drained(&rx).is_empty());
        // Runner messages now reach the second connection only.
        r.deliver(0, TURN.as_bytes());
        assert_eq!(texts(&second).len(), 1);
        // The taken-over connection closing sends nothing; the current one
        // closing sends detach.
        r.release(0, a.conn_id);
        assert!(drained(&rx).is_empty());
        r.release(0, b.conn_id);
        assert_eq!(drained(&rx), vec![(0, json!({"type": "detach"}))]);
        r.release(0, b.conn_id);
        assert!(drained(&rx).is_empty());
    }

    #[test]
    fn after_the_end_a_new_connection_gets_hello_and_end_and_nothing_is_relayed() {
        let r = relay(false);
        let rx = outbox(&r);
        let q = Arc::new(ClientQueue::new(16));
        let a = r.attach(0, q.clone());
        for message in [HELLO, VIEW, TURN, END] {
            r.deliver(0, message.as_bytes());
        }
        assert_eq!(texts(&q).len(), 4);
        drained(&rx);
        // After the end a close does not detach: the runner has gone.
        r.release(0, a.conn_id);
        assert!(drained(&rx).is_empty());
        let late = Arc::new(ClientQueue::new(16));
        r.attach(0, late.clone());
        // What a client sends after the end goes nowhere.
        r.from_client(0, br#"{"type": "resume", "last_seq": 0}"#.to_vec());
        let got = texts(&late);
        let kinds: Vec<&str> = got.iter().map(|m| m["type"].as_str().unwrap()).collect();
        assert_eq!(kinds, vec!["hello", "end"]);
        assert!(drained(&rx).is_empty());
    }

    // ---- over real sockets: a fake runner ROUTER, the relay, the listener ----

    struct Rig {
        addr: std::net::SocketAddr,
        relay: Arc<SeatRelay>,
        router: zmq::Socket,
        _ctx: zmq::Context,
    }

    impl Drop for Rig {
        fn drop(&mut self) {
            self.relay.stop();
        }
    }

    fn rig(ping_every: Duration) -> Rig {
        let ctx = zmq::Context::new();
        let router = ctx.socket(zmq::ROUTER).unwrap();
        router.set_linger(0).unwrap();
        router.bind("tcp://127.0.0.1:*").unwrap();
        let endpoint = router.get_last_endpoint().unwrap().unwrap();
        let relay = SeatRelay::new(config(true, ping_every));
        let endpoints = RunnerEndpoints {
            seat_router: endpoint,
            relay_key: KEY.to_string(),
            seats: vec![0],
        };
        let runner_relay = relay.clone();
        std::thread::spawn(move || runner_relay.run(&endpoints).unwrap());
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let addr = listener.local_addr().unwrap();
        let hub: SharedHub = Arc::new(Mutex::new(Hub::default()));
        let listen_relay = relay.clone();
        std::thread::spawn(move || {
            run_listener_with(listener, hub, Limits::default(), Some(listen_relay))
        });
        Rig {
            addr,
            relay,
            router,
            _ctx: ctx,
        }
    }

    type Frame = (Vec<u8>, String, String, Value);

    impl Rig {
        fn url(&self, path: &str) -> String {
            format!("ws://{}{path}", self.addr)
        }

        /// The next frame the runner receives: (identity, seat, key, JSON).
        fn recv(&self, within: Duration) -> Option<Frame> {
            let ready = self
                .router
                .poll(zmq::POLLIN, within.as_millis() as i64)
                .unwrap();
            if ready == 0 {
                return None;
            }
            let frames = self.router.recv_multipart(0).unwrap();
            assert_eq!(frames.len(), 4, "[identity, seat, key, JSON]");
            let text = |b: &[u8]| String::from_utf8(b.to_vec()).unwrap();
            let json = serde_json::from_slice(&frames[3]).unwrap();
            Some((frames[0].clone(), text(&frames[1]), text(&frames[2]), json))
        }

        fn expect(&self, what: &str) -> (Vec<u8>, Value) {
            let (identity, seat, key, json) = self
                .recv(Duration::from_secs(10))
                .unwrap_or_else(|| panic!("the runner never got {what}"));
            assert_eq!((seat.as_str(), key.as_str()), ("0", KEY));
            (identity, json)
        }

        fn send(&self, identity: &[u8], text: &str) {
            self.router
                .send_multipart([identity, b"0".as_slice(), text.as_bytes()], 0)
                .unwrap();
        }
    }

    type Client = tungstenite::WebSocket<tungstenite::stream::MaybeTlsStream<TcpStream>>;

    fn connect(url: &str) -> Client {
        let (client, _) = tungstenite::connect(url).unwrap();
        if let tungstenite::stream::MaybeTlsStream::Plain(s) = client.get_ref() {
            s.set_read_timeout(Some(Duration::from_secs(10))).unwrap();
        }
        client
    }

    /// A client's first message on every open, as the viewer sends it.
    fn send_resume(client: &mut Client, last_seq: u64) {
        let text = json!({"type": "resume", "last_seq": last_seq}).to_string();
        client.send(Message::text(text)).unwrap();
    }

    fn next_text(client: &mut Client) -> String {
        loop {
            match client.read().unwrap() {
                Message::Text(t) => return t.to_string(),
                Message::Ping(_) | Message::Pong(_) => {}
                other => panic!("expected a seat message, got {other:?}"),
            }
        }
    }

    #[test]
    fn a_seat_connection_relays_both_ways_and_a_second_takes_it_over() {
        let rig = rig(PING_EVERY);
        let mut first = connect(&rig.url(&format!("/seat/0?token={TOK0}")));
        send_resume(&mut first, 3);
        let (identity, resume) = rig.expect("resume");
        assert_eq!(resume, json!({"type": "resume", "last_seq": 3}));
        // Runner to browser: the runner's bytes, as text.
        rig.send(&identity, &compact(TURN));
        assert_eq!(next_text(&mut first), compact(TURN));
        // Browser to runner: the browser's bytes, with the seat and the key.
        first.send(Message::text(compact(COMMAND))).unwrap();
        let (_, command) = rig.expect("the command");
        assert_eq!(command, serde_json::from_str::<Value>(COMMAND).unwrap());
        // A second connection takes the seat over.
        let mut second = connect(&rig.url(&format!("/seat/0?token={TOK0}")));
        send_resume(&mut second, 0);
        let (_, resume) = rig.expect("the second resume");
        assert_eq!(resume, json!({"type": "resume", "last_seq": 0}));
        let code = loop {
            match first.read() {
                Ok(Message::Close(Some(frame))) => break u16::from(frame.code),
                Ok(Message::Close(None)) => panic!("closed without a code"),
                Ok(_) => {}
                Err(e) => panic!("no close frame: {e}"),
            }
        };
        assert_eq!(code, CLOSE_TAKEN_OVER);
        assert_eq!(rig.relay.stats().takeovers, 1);
        // The takeover detached nothing; the runner's next message reaches
        // the second connection.
        assert!(rig.recv(Duration::from_millis(300)).is_none());
        rig.send(&identity, &compact(VIEW));
        assert_eq!(next_text(&mut second), compact(VIEW));
        // Closing the connection that holds the seat detaches it.
        second.close(None).unwrap();
        let _ = second.flush();
        let (_, detach) = rig.expect("detach");
        assert_eq!(detach, json!({"type": "detach"}));
    }

    #[test]
    fn a_silent_client_is_pinged_for_and_the_pong_held_back() {
        let rig = rig(Duration::from_millis(150));
        let mut client = connect(&rig.url(&format!("/seat/0?token={TOK0}")));
        send_resume(&mut client, 0);
        let (identity, _) = rig.expect("resume");
        let (_, ping) = rig.expect("a ping");
        assert_eq!(ping["type"], "ping");
        let nonce = ping["nonce"].as_u64().unwrap();
        assert!(nonce >= BRIDGE_NONCE_BASE);
        let pong = json!({"type": "pong", "seq": 1, "nonce": nonce});
        rig.send(&identity, &pong.to_string());
        rig.send(&identity, &compact(TURN));
        // The pong answered the bridge; the client sees the turn first.
        assert_eq!(next_text(&mut client), compact(TURN));
        // Drain the bridge's pings so far, then let the client talk.
        while rig.recv(Duration::from_millis(20)).is_some() {}
        for _ in 0..5 {
            let ping = json!({"type": "ping", "nonce": 1}).to_string();
            client.send(Message::text(ping)).unwrap();
            std::thread::sleep(Duration::from_millis(60));
        }
        let mut bridge_pings = 0;
        while let Some((_, _, _, json)) = rig.recv(Duration::from_millis(50)) {
            let nonce = json["nonce"].as_u64().unwrap_or(0);
            if json["type"] == "ping" && nonce >= BRIDGE_NONCE_BASE {
                bridge_pings += 1;
            }
        }
        assert!(
            bridge_pings <= 1,
            "{bridge_pings} bridge pings while the client talked"
        );
    }

    #[test]
    fn wrong_tokens_and_unknown_seats_are_refused_in_the_handshake() {
        let rig = rig(PING_EVERY);
        let status = |url: String| match tungstenite::connect(url) {
            Err(tungstenite::Error::Http(resp)) => resp.status().as_u16(),
            Err(other) => panic!("expected an HTTP refusal, got {other:?}"),
            Ok(_) => 101,
        };
        assert_eq!(status(rig.url(&format!("/seat/0?token={TOK1}"))), 401);
        assert_eq!(status(rig.url("/seat/0")), 401);
        assert_eq!(status(rig.url(&format!("/seat/9?token={TOK0}"))), 404);
        assert_eq!(status(rig.url(&format!("/spectate?token={TOK0}"))), 403);
        assert_eq!(status(rig.url("/spectate")), 401);
        assert_eq!(status(rig.url(&format!("/spectate?token={OBS}"))), 101);
        // Nothing reached the runner.
        assert!(rig.recv(Duration::from_millis(200)).is_none());
    }

    #[test]
    fn the_end_unlocks_the_spectator_route_for_the_seat() {
        let rig = rig(PING_EVERY);
        let mut client = connect(&rig.url(&format!("/seat/0?token={TOK0}")));
        send_resume(&mut client, 0);
        let (identity, _) = rig.expect("resume");
        rig.send(&identity, &compact(HELLO));
        rig.send(&identity, &compact(END));
        assert_eq!(next_text(&mut client), compact(HELLO));
        assert_eq!(next_text(&mut client), compact(END));
        let spectate = rig.url(&format!("/spectate?token={TOK0}"));
        assert!(tungstenite::connect(spectate).is_ok());
        // A connection after the end gets the kept hello and end.
        let mut late = connect(&rig.url(&format!("/seat/0?token={TOK0}")));
        assert_eq!(next_text(&mut late), compact(HELLO));
        assert_eq!(next_text(&mut late), compact(END));
    }
}
