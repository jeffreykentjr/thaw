// The JSON header fixture in the tests nests deeper than the default limit.
#![cfg_attr(test, recursion_limit = "256")]

//! thaw-bridge: relays the thaw-sim spectator stream to WebSocket clients.
//!
//! One thread subscribes to the sim's `--zmq-spectate` PUB endpoint and hands
//! every message to the [`Hub`]. One thread per WebSocket client drains that
//! client's queue into binary WebSocket messages. Payloads are relayed
//! unchanged (named-field MessagePack, or JSON when the sim runs with
//! `--json-mode`); `SpectatorMessage::decode` reads either.
//!
//! A client that connects mid-episode first gets the latest header, then the
//! latest frame, then the end message if the episode is over, so it can draw
//! the map at once instead of waiting for the sim's next header. The cached
//! frame and end are dropped when a different header arrives (a new sim
//! process: headers carry a per-process `run_id`, so a rerun of the same
//! config and seed differs; or a restore: the sim republishes the header
//! with `restore_seq` incremented) and when a frame's tick goes below the
//! cached one (a restore on a sim older than `restore_seq`).
//!
//! Memory and threads are bounded ([`Limits`]):
//! - the SUB socket buffers at most [`RECV_HWM`] messages (ZMQ drops the
//!   rest at the publisher);
//! - each client has a queue of at most `client_queue` messages; when a
//!   slow client's queue is full its oldest frame is dropped (headers and
//!   end messages stay, so a slow client loses motion, never the map);
//! - a client must finish the WebSocket handshake within
//!   `handshake_timeout` and take each write within `write_timeout`, or it
//!   is disconnected, so a stuck client cannot pin a thread;
//! - at most `max_clients` connections (handshaking or live) are served at
//!   once; the next one gets an HTTP 503 and a log line.

use std::collections::VecDeque;
use std::io::{ErrorKind, Write};
use std::net::{Shutdown, TcpListener, TcpStream};
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::sync::{Arc, Condvar, Mutex};
use std::time::{Duration, Instant};

use thaw_protocol::SpectatorMessage;
use tungstenite::handshake::HandshakeError;
use tungstenite::handshake::server::{Request, Response};
use tungstenite::protocol::WebSocketConfig;
use tungstenite::{Bytes, Message};

pub mod seat;

pub use seat::{Route, SeatConfig, SeatRelay};

/// Default number of messages queued per client before its oldest frames
/// are dropped: about four seconds of a stream at one frame per tick and
/// 60 ticks/s.
pub const CLIENT_QUEUE: usize = 256;

/// Messages the SUB socket buffers before ZMQ starts dropping them.
pub const RECV_HWM: i32 = 1000;

/// Resource limits for serving clients.
#[derive(Debug, Clone, Copy)]
pub struct Limits {
    /// Messages queued per client.
    pub client_queue: usize,
    /// Connections served at once, handshakes included.
    pub max_clients: usize,
    /// Time allowed for the whole WebSocket handshake.
    pub handshake_timeout: Duration,
    /// Time a single socket write may block before the client is dropped.
    pub write_timeout: Duration,
}

impl Default for Limits {
    fn default() -> Self {
        Self {
            client_queue: CLIENT_QUEUE,
            max_clients: 64,
            handshake_timeout: Duration::from_secs(5),
            write_timeout: Duration::from_secs(5),
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Kind {
    Header,
    Frame,
    End,
}

/// Classify a payload without keeping the decoded value.
pub fn classify(payload: &[u8]) -> Option<Kind> {
    classify_with_tick(payload).map(|(kind, _)| kind)
}

/// The kind of a payload and, for a frame or end, its tick.
fn classify_with_tick(payload: &[u8]) -> Option<(Kind, Option<u64>)> {
    let msg = SpectatorMessage::decode(payload).ok()?;
    let tick = msg.tick();
    let kind = match msg {
        SpectatorMessage::Header(_) => Kind::Header,
        SpectatorMessage::Frame(_) => Kind::Frame,
        SpectatorMessage::End(_) => Kind::End,
    };
    Some((kind, tick))
}

/// What happened to a message pushed into a [`ClientQueue`].
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Pushed {
    Queued,
    /// Queued after dropping the oldest queued frame (or, with no frame
    /// queued, the oldest message).
    DroppedOldest,
    /// The client is gone.
    Closed,
}

struct QueueState<T> {
    /// (droppable, payload)
    items: VecDeque<(bool, T)>,
    closed: bool,
}

impl<T> Default for QueueState<T> {
    fn default() -> Self {
        Self {
            items: VecDeque::new(),
            closed: false,
        }
    }
}

/// Bounded per-client queue. When it is full the oldest droppable message
/// makes room, so a slow client sees the newest state, a little jerkily, and
/// memory stays at `capacity` messages per client.
///
/// A spectator's frames are droppable, and with no frame queued its oldest
/// message goes ([`ClientQueue::push`]). A seat's queue drops only superseded
/// views and clock states, never a turn, a result, an error or the end
/// ([`ClientQueue::push_keeping`]): with nothing droppable queued it grows
/// past `capacity`, and a client that stops reading is cut off by the write
/// timeout instead.
pub struct ClientQueue<T = Bytes> {
    state: Mutex<QueueState<T>>,
    ready: Condvar,
    capacity: usize,
}

impl<T> ClientQueue<T> {
    pub fn new(capacity: usize) -> Self {
        Self {
            state: Mutex::new(QueueState::default()),
            ready: Condvar::new(),
            capacity: capacity.max(1),
        }
    }

    /// A spectator message: frames are droppable, and when nothing droppable
    /// is queued the oldest message makes room.
    pub fn push(&self, kind: Kind, payload: T) -> Pushed {
        self.push_item(kind == Kind::Frame, payload, false)
    }

    /// A message that is dropped only if `droppable`, and that never pushes
    /// out a message that is not.
    pub fn push_keeping(&self, droppable: bool, payload: T) -> Pushed {
        self.push_item(droppable, payload, true)
    }

    fn push_item(&self, droppable: bool, payload: T, keep_rest: bool) -> Pushed {
        let mut s = self.state.lock().expect("client queue lock poisoned");
        if s.closed {
            return Pushed::Closed;
        }
        let mut result = Pushed::Queued;
        if s.items.len() >= self.capacity {
            match s.items.iter().position(|(d, _)| *d) {
                Some(victim) => {
                    s.items.remove(victim);
                    result = Pushed::DroppedOldest;
                }
                None if !keep_rest => {
                    s.items.pop_front();
                    result = Pushed::DroppedOldest;
                }
                None => {}
            }
        }
        s.items.push_back((droppable, payload));
        drop(s);
        self.ready.notify_one();
        result
    }

    /// Wait up to `timeout` for messages and take all of them. Empty after
    /// a timeout, `None` once the queue is closed.
    pub fn pop_all(&self, timeout: Duration) -> Option<Vec<T>> {
        let s = self.state.lock().expect("client queue lock poisoned");
        let (mut s, _) = self
            .ready
            .wait_timeout_while(s, timeout, |s| s.items.is_empty() && !s.closed)
            .expect("client queue lock poisoned");
        if s.closed {
            return None;
        }
        Some(s.items.drain(..).map(|(_, b)| b).collect())
    }

    pub fn close(&self) {
        self.state
            .lock()
            .expect("client queue lock poisoned")
            .closed = true;
        self.ready.notify_all();
    }

    pub fn len(&self) -> usize {
        self.state
            .lock()
            .expect("client queue lock poisoned")
            .items
            .len()
    }

    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }
}

struct Client {
    id: u64,
    queue: Arc<ClientQueue>,
}

/// Fan-out state shared by the subscriber and the client threads.
#[derive(Default)]
pub struct Hub {
    header: Option<Bytes>,
    last_frame: Option<Bytes>,
    last_frame_tick: u64,
    end: Option<Bytes>,
    clients: Vec<Client>,
    next_id: u64,
    pub relayed: u64,
    pub dropped: u64,
    pub ignored: u64,
    /// Connections turned away at the client cap.
    pub refused: u64,
}

impl Hub {
    /// Register a client queue. The cached header, latest frame and end
    /// message go into it first.
    pub fn add_client(&mut self, queue: Arc<ClientQueue>) -> u64 {
        let cached = [
            (Kind::Header, &self.header),
            (Kind::Frame, &self.last_frame),
            (Kind::End, &self.end),
        ];
        for (kind, payload) in cached {
            if let Some(payload) = payload {
                queue.push(kind, payload.clone());
            }
        }
        let id = self.next_id;
        self.next_id += 1;
        self.clients.push(Client { id, queue });
        id
    }

    pub fn remove_client(&mut self, id: u64) {
        self.clients.retain(|c| c.id != id);
    }

    pub fn client_count(&self) -> usize {
        self.clients.len()
    }

    /// Cache and fan out one spectator message. Undecodable payloads are
    /// not relayed.
    pub fn publish(&mut self, payload: Bytes) {
        let Some((kind, tick)) = classify_with_tick(&payload) else {
            self.ignored += 1;
            return;
        };
        match kind {
            Kind::Header => {
                // A header for a new run on the same endpoint resets the
                // late-joiner cache. The periodic republish of the same
                // header keeps it.
                if self.header.as_ref() != Some(&payload) {
                    self.last_frame = None;
                    self.end = None;
                }
                self.header = Some(payload.clone());
            }
            Kind::Frame => {
                let tick = tick.unwrap_or(0);
                // A tick below the cached frame's: the world was rewound, so
                // the cached end belongs to a timeline that is gone.
                if self.last_frame.is_some() && tick < self.last_frame_tick {
                    self.end = None;
                }
                self.last_frame = Some(payload.clone());
                self.last_frame_tick = tick;
            }
            Kind::End => self.end = Some(payload.clone()),
        }
        let mut dropped = 0;
        self.clients
            .retain(|c| match c.queue.push(kind, payload.clone()) {
                Pushed::Queued => true,
                Pushed::DroppedOldest => {
                    dropped += 1;
                    true
                }
                Pushed::Closed => false,
            });
        self.dropped += dropped;
        self.relayed += 1;
    }
}

pub type SharedHub = Arc<Mutex<Hub>>;

/// Subscribe to the spectate endpoint and publish into the hub forever.
pub fn run_subscriber(endpoint: &str, hub: SharedHub) -> Result<(), String> {
    let ctx = zmq::Context::new();
    let sub = ctx
        .socket(zmq::SUB)
        .map_err(|e| format!("create SUB socket: {e}"))?;
    sub.set_subscribe(b"")
        .map_err(|e| format!("subscribe: {e}"))?;
    sub.set_rcvhwm(RECV_HWM)
        .map_err(|e| format!("set rcvhwm: {e}"))?;
    sub.connect(endpoint)
        .map_err(|e| format!("connect {endpoint}: {e}"))?;
    loop {
        let bytes = sub.recv_bytes(0).map_err(|e| format!("recv: {e}"))?;
        hub.lock()
            .expect("hub lock poisoned")
            .publish(Bytes::from(bytes));
    }
}

/// One open connection; gives its place back when the client thread ends.
struct Slot(Arc<AtomicUsize>);

impl Drop for Slot {
    fn drop(&mut self) {
        self.0.fetch_sub(1, Ordering::SeqCst);
    }
}

/// Accept WebSocket clients forever, one thread each, at most
/// `limits.max_clients` at a time. Spectators only: every path serves the
/// spectator stream, as before the seat route existed.
pub fn run_listener(listener: TcpListener, hub: SharedHub, limits: Limits) {
    run_listener_with(listener, hub, limits, None);
}

/// Accept WebSocket clients forever, one thread each, at most
/// `limits.max_clients` at a time (seat connections included). With a
/// [`SeatRelay`] the handshake routes on the path ([`seat::authorize`]):
/// `/` and `/spectate` serve the spectator stream, `/seat/<id>` a seat.
pub fn run_listener_with(
    listener: TcpListener,
    hub: SharedHub,
    limits: Limits,
    seats: Option<Arc<SeatRelay>>,
) {
    let open = Arc::new(AtomicUsize::new(0));
    for stream in listener.incoming() {
        let Ok(stream) = stream else { continue };
        let peer = stream
            .peer_addr()
            .map(|a| a.to_string())
            .unwrap_or_default();
        let before = open.fetch_add(1, Ordering::SeqCst);
        let slot = Slot(open.clone());
        if before >= limits.max_clients {
            drop(slot);
            hub.lock().expect("hub lock poisoned").refused += 1;
            eprintln!(
                "thaw-bridge: refusing client {peer}: {before} connections open, \
                 the cap is {} (--max-clients)",
                limits.max_clients
            );
            refuse(stream);
            continue;
        }
        let hub = hub.clone();
        let seats = seats.clone();
        std::thread::spawn(move || {
            let _slot = slot;
            // The log names the peer and the route, never the query string:
            // it carries the token.
            if let Err(e) = serve_client(stream, hub, limits, seats) {
                eprintln!("thaw-bridge: client {peer}: {e}");
            }
        });
    }
}

/// Turn a connection away with a plain HTTP 503, without letting a client
/// that does not read block the accept loop.
fn refuse(mut stream: TcpStream) {
    let _ = stream.set_write_timeout(Some(Duration::from_millis(200)));
    let _ = stream.write_all(
        b"HTTP/1.1 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\n\r\n",
    );
    let _ = stream.shutdown(Shutdown::Both);
}

/// Largest message a client may send: seat commands are small, and a
/// spectator sends nothing that is read.
pub const MAX_CLIENT_MESSAGE: usize = 64 * 1024;

/// WebSocket handshake that gives up after `timeout` in total, routed by
/// `route` (which may refuse the request with an HTTP status). A watchdog
/// shuts the socket down at the deadline, which also cuts off a client that
/// trickles its request in a byte at a time.
// The callback's error type is tungstenite's HTTP response.
#[allow(clippy::result_large_err)]
fn accept_within(
    stream: TcpStream,
    timeout: Duration,
    route: impl FnOnce(&Request) -> Result<Route, seat::Refusal>,
) -> Result<(tungstenite::WebSocket<TcpStream>, Route), String> {
    stream
        .set_read_timeout(Some(timeout))
        .map_err(|e| e.to_string())?;
    stream
        .set_write_timeout(Some(timeout))
        .map_err(|e| e.to_string())?;
    let done = Arc::new(AtomicBool::new(false));
    if let Ok(watch) = stream.try_clone() {
        let done = done.clone();
        std::thread::spawn(move || {
            let deadline = Instant::now() + timeout;
            while Instant::now() < deadline {
                if done.load(Ordering::SeqCst) {
                    return;
                }
                std::thread::sleep(Duration::from_millis(20).min(timeout));
            }
            if !done.load(Ordering::SeqCst) {
                let _ = watch.shutdown(Shutdown::Both);
            }
        });
    }
    let mut routed = None;
    let callback = |request: &Request, response: Response| match route(request) {
        Ok(r) => {
            routed = Some(r);
            Ok(response)
        }
        Err(refusal) => Err(refusal.response()),
    };
    let config = WebSocketConfig::default()
        .max_message_size(Some(MAX_CLIENT_MESSAGE))
        .max_frame_size(Some(MAX_CLIENT_MESSAGE));
    let result = match tungstenite::accept_hdr_with_config(stream, callback, Some(config)) {
        Ok(ws) => Ok(ws),
        Err(HandshakeError::Interrupted(_)) => {
            Err(format!("handshake timed out after {timeout:?}"))
        }
        Err(HandshakeError::Failure(e)) => Err(format!("handshake: {e}")),
    };
    done.store(true, Ordering::SeqCst);
    let ws = result?;
    let route = routed.ok_or("handshake finished without a route")?;
    Ok((ws, route))
}

fn serve_client(
    stream: TcpStream,
    hub: SharedHub,
    limits: Limits,
    seats: Option<Arc<SeatRelay>>,
) -> Result<(), String> {
    stream.set_nodelay(true).ok();
    let gate = seats.clone();
    let (ws, route) = accept_within(
        stream,
        limits.handshake_timeout,
        move |request| match &gate {
            Some(relay) => seat::authorize(request.uri(), relay),
            None => Ok(Route::Spectate),
        },
    )?;
    // Short reads so one thread can both drain the queue and notice a close;
    // bounded writes so a client that stops reading is dropped.
    ws.get_ref()
        .set_read_timeout(Some(Duration::from_millis(5)))
        .map_err(|e| e.to_string())?;
    ws.get_ref()
        .set_write_timeout(Some(limits.write_timeout))
        .map_err(|e| e.to_string())?;
    match route {
        Route::Spectate => serve_spectator(ws, hub, limits),
        Route::Seat { seat } => {
            let relay = seats.ok_or("a seat route without a seat relay")?;
            seat::serve_seat(ws, &relay, seat, limits)
        }
    }
}

fn serve_spectator(
    mut ws: tungstenite::WebSocket<TcpStream>,
    hub: SharedHub,
    limits: Limits,
) -> Result<(), String> {
    let queue = Arc::new(ClientQueue::new(limits.client_queue));
    let id = hub
        .lock()
        .expect("hub lock poisoned")
        .add_client(queue.clone());
    let result = pump(&mut ws, &queue);
    queue.close();
    hub.lock().expect("hub lock poisoned").remove_client(id);
    let _ = ws.close(None);
    result
}

pub(crate) fn is_timeout(e: &tungstenite::Error) -> bool {
    matches!(e, tungstenite::Error::Io(io)
        if matches!(io.kind(), ErrorKind::WouldBlock | ErrorKind::TimedOut))
}

pub(crate) fn write_error(e: tungstenite::Error) -> String {
    if is_timeout(&e) {
        "write timed out: the client is not reading".to_string()
    } else {
        format!("write: {e}")
    }
}

fn pump(ws: &mut tungstenite::WebSocket<TcpStream>, queue: &ClientQueue) -> Result<(), String> {
    loop {
        match queue.pop_all(Duration::from_millis(20)) {
            None => return Ok(()),
            Some(batch) if batch.is_empty() => {}
            Some(batch) => {
                for payload in batch {
                    ws.write(Message::Binary(payload)).map_err(write_error)?;
                }
                ws.flush().map_err(write_error)?;
            }
        }
        match ws.read() {
            Ok(Message::Close(_)) => return Ok(()),
            Ok(_) => {}
            Err(e) if is_timeout(&e) => {}
            Err(tungstenite::Error::ConnectionClosed | tungstenite::Error::AlreadyClosed) => {
                return Ok(());
            }
            Err(e) => return Err(format!("read: {e}")),
        }
    }
}

#[cfg(test)]
mod tests {
    use std::io::Read;

    use super::*;
    use thaw_protocol::{SpectatorEnd, SpectatorFrame};

    fn frame_with_events(tick: u64, events: Vec<serde_json::Value>) -> Bytes {
        let msg = SpectatorMessage::Frame(SpectatorFrame {
            tick,
            sim_time: 0.0,
            thaw_progress: 0.0,
            agents: vec![],
            nodes: vec![],
            zones: vec![],
            routes: vec![],
            base: serde_like_base(),
            fauna: vec![],
            structures: vec![],
            events,
            messages: vec![],
        });
        Bytes::from(msg.to_msgpack())
    }

    fn frame(tick: u64) -> Bytes {
        frame_with_events(tick, vec![])
    }

    /// A frame of about `bytes` bytes.
    fn big_frame(tick: u64, bytes: usize) -> Bytes {
        frame_with_events(tick, vec![serde_json::json!("x".repeat(bytes))])
    }

    fn serde_like_base() -> thaw_protocol::BaseStatus {
        let sub = || thaw_protocol::SubsystemStatus {
            buffer: 1.0,
            buffer_max: 2.0,
            health: 1.0,
            operational: true,
        };
        thaw_protocol::BaseStatus {
            integrity: 100.0,
            thermal: sub(),
            power: sub(),
            biofilter: sub(),
            contamination_level: 0.0,
            processing_station: thaw_protocol::ProcessingStationStatus {
                total_slots: 1,
                occupied_slots: 0,
                operational: true,
            },
            extraction_depot: None,
        }
    }

    /// A minimal header as JSON: the bridge must relay either encoding.
    fn header(name: &str) -> Bytes {
        header_run(name, "run-1")
    }

    fn header_run(name: &str, run_id: &str) -> Bytes {
        header_restored(name, run_id, None)
    }

    /// With `restore_seq`, as a sim that has the field sends it; without,
    /// as an older sim does.
    fn header_restored(name: &str, run_id: &str, restore_seq: Option<u32>) -> Bytes {
        let mut v = serde_json::json!({
            "kind": "header", "schema": 1, "protocol_version": "0.6.0",
            "config_name": name, "seed": 1, "spectate_every": 1, "run_id": run_id,
            "episode": {
                "tick_rate": 60.0, "realtime_lock": false, "max_ticks": 10,
                "mode": "endurance", "extraction": null, "scenario_criteria": null,
                "zones": [], "routes": [], "thaw_centers": [],
                "outpost": {
                    "zone_id": 0, "position": {"x": 0.0, "y": 0.0},
                    "initial_integrity": 100.0,
                    "thermal": {"initial_buffer": 1.0, "buffer_max": 2.0, "drain_rate": 0.1},
                    "power": {"initial_buffer": 1.0, "buffer_max": 2.0, "drain_rate": 0.1},
                    "biofilter": {"initial_buffer": 1.0, "buffer_max": 2.0, "drain_rate": 0.1},
                    "processing_slots": 1
                },
                "agent_count": 0, "spawn_zone": 0, "initial_energy": 100.0,
                "max_energy": 100.0, "energy_regen_rate": 0.1, "perception_range": 10.0,
                "inventory_slots": 1, "bandwidth_budget": {"max": 1, "refill_per_tick": 1},
                "resource_types": [],
                "params": {
                    "gather_range": 1.0, "interact_range": 1.0, "build_range": 1.0,
                    "gather_duration": 1, "process_duration": 1,
                    "build_duration_field_station": 1, "build_duration_comm_relay": 1,
                    "repair_duration": 1, "repel_duration": 1, "base_move_cost": 1.0,
                    "base_gather_cost": 1.0, "base_process_cost": 1.0, "base_build_cost": 1.0,
                    "base_repair_cost": 1.0, "base_repel_cost": 1.0, "comm_base_range": 1.0,
                    "movement_speed": 1.0, "stalker_speed_multiplier": 1.0,
                    "stalker_pursuit_grace_ticks": 1, "exposure_threshold": 1.0,
                    "exposure_decay_rate": 1.0, "repel_threshold": 1, "repel_window": 1
                }
            },
            "nodes": []
        });
        if let Some(seq) = restore_seq {
            v["restore_seq"] = serde_json::json!(seq);
        }
        Bytes::from(serde_json::to_vec(&v).unwrap())
    }

    fn end() -> Bytes {
        Bytes::from(
            SpectatorMessage::End(SpectatorEnd {
                tick: 10,
                outcome: "win".into(),
                score: serde_json::json!({}),
            })
            .to_msgpack(),
        )
    }

    fn queue(capacity: usize) -> Arc<ClientQueue> {
        Arc::new(ClientQueue::new(capacity))
    }

    fn drain(q: &ClientQueue) -> Vec<Option<u64>> {
        q.pop_all(Duration::ZERO)
            .unwrap_or_default()
            .iter()
            .map(|b| SpectatorMessage::decode(b).unwrap().tick())
            .collect()
    }

    fn wait_until(what: &str, mut cond: impl FnMut() -> bool) {
        let deadline = Instant::now() + Duration::from_secs(10);
        while !cond() {
            assert!(Instant::now() < deadline, "timed out waiting for {what}");
            std::thread::sleep(Duration::from_millis(10));
        }
    }

    fn serve(limits: Limits) -> (std::net::SocketAddr, SharedHub) {
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let addr = listener.local_addr().unwrap();
        let hub: SharedHub = Arc::new(Mutex::new(Hub::default()));
        let server_hub = hub.clone();
        std::thread::spawn(move || run_listener(listener, server_hub, limits));
        (addr, hub)
    }

    #[test]
    fn classify_both_encodings() {
        assert_eq!(classify(&header("a")), Some(Kind::Header));
        assert_eq!(classify(&frame(1)), Some(Kind::Frame));
        assert_eq!(classify(&end()), Some(Kind::End));
        assert_eq!(classify(b"garbage"), None);
    }

    #[test]
    fn late_joiner_gets_header_latest_frame_and_end() {
        let mut hub = Hub::default();
        hub.publish(frame(1)); // before any header: relayed but not a header
        hub.publish(header("a"));
        hub.publish(frame(2));
        hub.publish(frame(3));
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None, Some(3)]);
        hub.publish(frame(4));
        hub.publish(end());
        assert_eq!(drain(&q), vec![Some(4), Some(10)]);
        let q2 = queue(16);
        hub.add_client(q2.clone());
        assert_eq!(drain(&q2), vec![None, Some(4), Some(10)]);
    }

    #[test]
    fn new_header_resets_cache() {
        let mut hub = Hub::default();
        hub.publish(header("a"));
        hub.publish(frame(5));
        hub.publish(end());
        hub.publish(header("a")); // periodic republish keeps the cache
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q).len(), 3);
        hub.publish(header("b")); // a new episode drops the old frame and end
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None]);
    }

    #[test]
    fn rerun_of_the_same_config_and_seed_resets_cache() {
        let mut hub = Hub::default();
        hub.publish(header_run("a", "run-1"));
        hub.publish(frame(9));
        hub.publish(end());
        // Same config and seed, new process: only the run id differs.
        hub.publish(header_run("a", "run-2"));
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None]);
        hub.publish(frame(1));
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None, Some(1)]);
    }

    #[test]
    fn rewound_frame_drops_cached_end() {
        let mut hub = Hub::default();
        hub.publish(header("a"));
        hub.publish(frame(8));
        hub.publish(end());
        // A sim older than restore_seq resends the same header on a
        // restore, then frames from the restored tick.
        hub.publish(header("a"));
        hub.publish(frame(4));
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None, Some(4)]);
        // A frame at the same or a later tick keeps the end.
        hub.publish(frame(8));
        hub.publish(end());
        hub.publish(frame(8));
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None, Some(8), Some(10)]);
    }

    #[test]
    fn restore_header_drops_cached_end_at_once() {
        let mut hub = Hub::default();
        hub.publish(header_restored("a", "run-1", Some(0)));
        hub.publish(frame(8));
        hub.publish(end());
        // The periodic republish of the same header keeps the cache.
        hub.publish(header_restored("a", "run-1", Some(0)));
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None, Some(8), Some(10)]);
        // A restore republishes the header with the next restore_seq: a
        // late joiner no longer gets the old End, before any new frame.
        hub.publish(header_restored("a", "run-1", Some(1)));
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None]);
        hub.publish(frame(5));
        let q = queue(16);
        hub.add_client(q.clone());
        assert_eq!(drain(&q), vec![None, Some(5)]);
    }

    #[test]
    fn full_queue_drops_its_oldest_frame_and_keeps_the_header() {
        let q = ClientQueue::new(3);
        assert_eq!(q.push(Kind::Header, header("a")), Pushed::Queued);
        assert_eq!(q.push(Kind::Frame, frame(1)), Pushed::Queued);
        assert_eq!(q.push(Kind::Frame, frame(2)), Pushed::Queued);
        assert_eq!(q.push(Kind::Frame, frame(3)), Pushed::DroppedOldest);
        assert_eq!(q.len(), 3);
        assert_eq!(q.push(Kind::End, end()), Pushed::DroppedOldest);
        assert_eq!(drain(&q), vec![None, Some(3), Some(10)]);
        assert!(q.is_empty());
        // No frame left to drop: the oldest message goes.
        let q = ClientQueue::new(1);
        q.push(Kind::Header, header("a"));
        assert_eq!(q.push(Kind::End, end()), Pushed::DroppedOldest);
        assert_eq!(drain(&q), vec![Some(10)]);
        q.close();
        assert_eq!(q.push(Kind::Frame, frame(4)), Pushed::Closed);
        assert_eq!(q.pop_all(Duration::from_secs(5)), None);
    }

    #[test]
    fn pop_all_wakes_on_push_and_close() {
        let q = queue(8);
        let q2 = q.clone();
        let t = std::thread::spawn(move || q2.pop_all(Duration::from_secs(10)));
        std::thread::sleep(Duration::from_millis(20));
        q.push(Kind::Frame, frame(1));
        assert_eq!(t.join().unwrap().map(|v| v.len()), Some(1));
        let q2 = q.clone();
        let t = std::thread::spawn(move || q2.pop_all(Duration::from_secs(10)));
        std::thread::sleep(Duration::from_millis(20));
        q.close();
        assert_eq!(t.join().unwrap(), None);
        assert!(q.pop_all(Duration::ZERO).is_none());
    }

    #[test]
    fn slow_clients_drop_old_frames_and_gone_clients_are_removed() {
        let mut hub = Hub::default();
        let slow = queue(1);
        let gone = queue(4);
        hub.add_client(slow.clone());
        hub.add_client(gone.clone());
        gone.close();
        hub.publish(frame(1));
        hub.publish(frame(2));
        assert_eq!(hub.client_count(), 1);
        assert_eq!(hub.dropped, 1);
        // The slow client keeps the newest frame, not the oldest.
        assert_eq!(drain(&slow), vec![Some(2)]);
        hub.publish(b"not a message".as_slice().into());
        assert_eq!(hub.ignored, 1);
        assert_eq!(hub.relayed, 2);
    }

    #[test]
    fn websocket_client_receives_relayed_messages() {
        let (addr, hub) = serve(Limits::default());
        hub.lock().unwrap().publish(header("ws"));
        hub.lock().unwrap().publish(frame(7));

        let (mut client, _) = tungstenite::connect(format!("ws://{addr}")).unwrap();
        let mut next = || match client.read().unwrap() {
            Message::Binary(b) => SpectatorMessage::decode(&b).unwrap(),
            other => panic!("unexpected {other:?}"),
        };
        assert!(matches!(next(), SpectatorMessage::Header(h) if h.config_name == "ws"));
        assert_eq!(next().tick(), Some(7));
        // Wait for the client thread to register, then publish live.
        wait_until("client registered", || {
            hub.lock().unwrap().client_count() == 1
        });
        hub.lock().unwrap().publish(frame(8));
        assert_eq!(next().tick(), Some(8));
    }

    #[test]
    fn clients_over_the_cap_are_refused_until_a_place_frees() {
        let (addr, hub) = serve(Limits {
            max_clients: 1,
            ..Limits::default()
        });
        let url = format!("ws://{addr}");
        let (first, _) = tungstenite::connect(&url).unwrap();
        wait_until("first client registered", || {
            hub.lock().unwrap().client_count() == 1
        });
        match tungstenite::connect(&url) {
            Err(tungstenite::Error::Http(resp)) => assert_eq!(resp.status(), 503),
            Err(other) => panic!("expected an HTTP 503, got {other:?}"),
            Ok(_) => panic!("second client was accepted over the cap"),
        }
        assert_eq!(hub.lock().unwrap().refused, 1);
        drop(first);
        wait_until("first client gone", || {
            hub.lock().unwrap().client_count() == 0
        });
        // The place frees once the first client's thread has ended.
        wait_until("a new client accepted", || {
            tungstenite::connect(&url).is_ok()
        });
    }

    /// The server side of `stream` closes within `within`.
    fn assert_closed_by_server(mut stream: TcpStream, within: Duration) {
        stream.set_read_timeout(Some(within)).unwrap();
        let mut buf = [0u8; 64];
        let start = Instant::now();
        loop {
            match stream.read(&mut buf) {
                Ok(0) => return,
                Ok(_) => {}
                Err(e) if matches!(e.kind(), ErrorKind::WouldBlock | ErrorKind::TimedOut) => {
                    panic!("server kept the connection open for {within:?}")
                }
                Err(_) => return, // reset
            }
            assert!(start.elapsed() < within, "server kept sending");
        }
    }

    #[test]
    fn silent_client_is_dropped_at_the_handshake_deadline() {
        let (addr, _hub) = serve(Limits {
            handshake_timeout: Duration::from_millis(200),
            ..Limits::default()
        });
        let stream = TcpStream::connect(addr).unwrap();
        assert_closed_by_server(stream, Duration::from_secs(3));
    }

    #[test]
    fn trickling_client_is_dropped_at_the_handshake_deadline() {
        let (addr, _hub) = serve(Limits {
            handshake_timeout: Duration::from_millis(300),
            ..Limits::default()
        });
        let stream = TcpStream::connect(addr).unwrap();
        let writer = stream.try_clone().unwrap();
        // One byte every 50 ms: every read succeeds, only the total
        // deadline can end it.
        std::thread::spawn(move || {
            let mut writer = writer;
            for b in b"GET / HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\n".iter() {
                if writer.write_all(&[*b]).is_err() {
                    return;
                }
                std::thread::sleep(Duration::from_millis(50));
            }
        });
        stream.set_nodelay(true).ok();
        assert_closed_by_server(stream, Duration::from_secs(2));
    }

    #[test]
    fn client_that_stops_reading_is_dropped_after_the_write_timeout() {
        let (addr, hub) = serve(Limits {
            write_timeout: Duration::from_millis(200),
            client_queue: 16,
            ..Limits::default()
        });
        hub.lock().unwrap().publish(header("stuck"));
        // Connect and never read.
        let (_client, _) = tungstenite::connect(format!("ws://{addr}")).unwrap();
        wait_until("client registered", || {
            hub.lock().unwrap().client_count() == 1
        });
        // Far more than the socket buffers hold.
        let payload = big_frame(1, 256 * 1024);
        let deadline = Instant::now() + Duration::from_secs(20);
        let mut tick = 1;
        while hub.lock().unwrap().client_count() == 1 {
            assert!(Instant::now() < deadline, "stuck client was never dropped");
            hub.lock().unwrap().publish(payload.clone());
            tick += 1;
            std::thread::sleep(Duration::from_millis(2));
        }
        assert!(tick > 1);
    }
}
