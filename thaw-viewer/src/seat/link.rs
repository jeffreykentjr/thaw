//! The seat's connection to the runner, through the bridge's seat route
//! (`/seat/<id>?token=...`, HS-3), and the capture feed the tests and the
//! screenshots use until that route lands.
//!
//! Seat messages are JSON text. Natively a std thread runs a tungstenite
//! client that polls the outbox between reads; on the web a
//! `web_sys::WebSocket` delivers text and a system flushes the outbox. Both
//! push decoded messages onto one queue that `seat::ingest` drains,
//! reconnect with the live feed's backoff, and stop for good when the
//! bridge closes the socket with `CLOSE_TAKEN_OVER` (the seat was opened
//! in another tab or window, section 6.4 of the design).
//!
//! On every open the client sends `resume` with the last seq it has
//! (`seat::ingest` does, when it sees the connection open), and a `ping`
//! every `PING_SECONDS` while connected. Nothing else is sent in HS-4a:
//! commands go through `SeatState::answer`, which refuses while read-only.

use std::collections::VecDeque;
use std::sync::{Arc, Mutex};

use bevy::prelude::*;
use thaw_protocol::seat::{SeatClientMessage, SeatServerMessage};

use crate::live::{Conn, backoff_ms};

/// The close code the bridge uses for a seat taken over by a newer
/// connection with the same token. The viewer does not reconnect from it.
pub const CLOSE_TAKEN_OVER: u16 = 4001;

/// Seconds between client pings (the runner calls a seat silent for 15 s
/// detached).
pub const PING_SECONDS: f32 = 5.0;

pub enum LinkEvent {
    Message(Box<SeatServerMessage>),
    Conn(Conn, String),
    Status(String),
    /// Closed with `CLOSE_TAKEN_OVER`: the seat is open elsewhere.
    TakenOver,
}

/// Decoded server messages and connection changes, for `seat::ingest`.
#[derive(Clone, Default)]
pub struct LinkQueue(Arc<Mutex<VecDeque<LinkEvent>>>);

impl LinkQueue {
    pub fn push(&self, event: LinkEvent) {
        if let Ok(mut q) = self.0.lock() {
            q.push_back(event);
        }
    }

    pub fn push_text(&self, text: &str) {
        match serde_json::from_str::<SeatServerMessage>(text) {
            Ok(msg) => self.push(LinkEvent::Message(Box::new(msg))),
            Err(e) => self.push(LinkEvent::Status(format!("bad seat message: {e}"))),
        }
    }

    pub fn retrying(&self, attempt: u32, why: String) -> u64 {
        let delay_ms = backoff_ms(attempt);
        self.push(LinkEvent::Conn(
            Conn::Retrying {
                attempt: attempt + 1,
                delay_ms,
            },
            why,
        ));
        delay_ms
    }

    pub fn drain(&self) -> Vec<LinkEvent> {
        self.0
            .lock()
            .map(|mut q| q.drain(..).collect())
            .unwrap_or_default()
    }

    /// Keep observations in order while their terrain bytes are unavailable.
    pub fn drain_when_ready(&self, ready: bool) -> Vec<LinkEvent> {
        if ready { self.drain() } else { Vec::new() }
    }
}

/// Client messages waiting to be sent, as JSON text.
#[derive(Clone, Default)]
pub struct Outbox(Arc<Mutex<VecDeque<String>>>);

impl Outbox {
    pub fn push(&self, msg: &SeatClientMessage) {
        if let (Ok(text), Ok(mut q)) = (serde_json::to_string(msg), self.0.lock()) {
            q.push_back(text);
        }
    }

    pub fn take(&self) -> Vec<String> {
        self.0
            .lock()
            .map(|mut q| q.drain(..).collect())
            .unwrap_or_default()
    }

    /// Drop what was queued for a connection that closed: the runner
    /// resends the open turn after `resume`, so nothing is lost.
    pub fn clear(&self) {
        if let Ok(mut q) = self.0.lock() {
            q.clear();
        }
    }
}

#[derive(Resource)]
pub struct SeatLink {
    pub queue: LinkQueue,
    pub outbox: Outbox,
    pub conn: Conn,
    pub status: String,
    pub taken_over: bool,
    /// A capture, not a connection: nothing is sent.
    pub capture: bool,
    pub since_ping: f32,
    pub nonce: u64,
}

/// The URL without its query (the token), for the HUD and the title.
pub fn shown_url(url: &str) -> String {
    url.split('?').next().unwrap_or(url).to_string()
}

impl SeatLink {
    pub fn connect(url: &str) -> Self {
        let link = SeatLink::new(url, LinkQueue::default());
        client::spawn(url.to_string(), link.queue.clone(), link.outbox.clone());
        link
    }

    pub fn new(url: &str, queue: LinkQueue) -> Self {
        let shown = shown_url(url);
        SeatLink {
            status: format!("connecting to {shown}"),
            queue,
            outbox: Outbox::default(),
            conn: Conn::Connecting,
            taken_over: false,
            capture: false,
            since_ping: 0.0,
            nonce: 0,
        }
    }

    /// A recorded session fed as if it arrived.
    pub fn from_capture(name: &str, messages: Vec<SeatServerMessage>) -> Self {
        let queue = LinkQueue::default();
        for m in messages {
            queue.push(LinkEvent::Message(Box::new(m)));
        }
        let mut link = SeatLink::new(name, queue);
        link.capture = true;
        link.conn = Conn::Open;
        link.status = format!("capture: {name}");
        link
    }

    /// Queue a client message; a capture sends nothing.
    pub fn send(&self, msg: &SeatClientMessage) {
        if !self.capture && !self.taken_over {
            self.outbox.push(msg);
        }
    }
}

/// A capture file: one server message per line, either bare (the runner
/// capture, the viewer's session fixture) or a `seat_io.jsonl` row
/// (`{"dir": "out", "msg": {...}}`; rows the client sent are skipped).
// The capture feed is native only (`--seat-capture`).
#[cfg_attr(target_arch = "wasm32", allow(dead_code))]
pub fn parse_capture(text: &str) -> Result<Vec<SeatServerMessage>, String> {
    let mut out = Vec::new();
    for (i, line) in text.lines().enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        let value: serde_json::Value =
            serde_json::from_str(line).map_err(|e| format!("line {}: {e}", i + 1))?;
        let msg = match value.get("dir") {
            Some(dir) if dir == "out" => value.get("msg").cloned().unwrap_or_default(),
            Some(_) => continue,
            None => value,
        };
        out.push(serde_json::from_value(msg).map_err(|e| format!("line {}: {e}", i + 1))?);
    }
    Ok(out)
}

/// The tick a message is about, when it names one.
// The capture feed is native only (`--seat-capture`).
#[cfg_attr(target_arch = "wasm32", allow(dead_code))]
pub fn message_tick(m: &SeatServerMessage) -> Option<u64> {
    match m {
        SeatServerMessage::View(v) => Some(v.tick),
        SeatServerMessage::Turn(t) => Some(t.tick),
        SeatServerMessage::Clock(c) => Some(c.tick),
        SeatServerMessage::Result(r) => r.land_tick,
        _ => None,
    }
}

/// The capture as the seat had it at `at_tick`: every message up to the
/// first that is about a later tick. None keeps them all.
// The capture feed is native only (`--seat-capture`).
#[cfg_attr(target_arch = "wasm32", allow(dead_code))]
pub fn capture_until(
    messages: Vec<SeatServerMessage>,
    at_tick: Option<u64>,
) -> Vec<SeatServerMessage> {
    let Some(at) = at_tick else {
        return messages;
    };
    let cut = messages
        .iter()
        .position(|m| message_tick(m).is_some_and(|t| t > at))
        .unwrap_or(messages.len());
    let mut messages = messages;
    messages.truncate(cut);
    messages
}

#[cfg(not(target_arch = "wasm32"))]
mod client {
    use std::time::Duration;

    use tungstenite::Message;
    use tungstenite::stream::MaybeTlsStream;

    use super::{CLOSE_TAKEN_OVER, Conn, LinkEvent, LinkQueue, Outbox};

    /// How long a read waits before the outbox is checked.
    const POLL: Duration = Duration::from_millis(50);

    pub fn spawn(url: String, queue: LinkQueue, outbox: Outbox) {
        let shown = super::shown_url(&url);
        std::thread::spawn(move || {
            let mut attempt = 0u32;
            loop {
                queue.push(LinkEvent::Conn(
                    Conn::Connecting,
                    format!("connecting to {shown}"),
                ));
                let why = match tungstenite::connect(url.as_str()) {
                    Ok((mut ws, _)) => {
                        if let MaybeTlsStream::Plain(s) = ws.get_ref() {
                            let _ = s.set_read_timeout(Some(POLL));
                        }
                        attempt = 0;
                        outbox.clear();
                        queue.push(LinkEvent::Conn(Conn::Open, format!("seat: {shown}")));
                        loop {
                            let mut failed = None;
                            for text in outbox.take() {
                                if let Err(e) = ws.send(Message::Text(text.into())) {
                                    failed = Some(format!("disconnected ({e})"));
                                    break;
                                }
                            }
                            if let Some(why) = failed {
                                break why;
                            }
                            match ws.read() {
                                Ok(Message::Text(t)) => queue.push_text(t.as_str()),
                                Ok(Message::Binary(b)) => {
                                    queue.push_text(&String::from_utf8_lossy(&b))
                                }
                                Ok(Message::Close(frame)) => {
                                    if frame.is_some_and(|f| u16::from(f.code) == CLOSE_TAKEN_OVER)
                                    {
                                        queue.push(LinkEvent::TakenOver);
                                        return;
                                    }
                                    break "bridge closed the seat".into();
                                }
                                Ok(_) => {}
                                Err(tungstenite::Error::Io(e))
                                    if matches!(
                                        e.kind(),
                                        std::io::ErrorKind::WouldBlock
                                            | std::io::ErrorKind::TimedOut
                                    ) => {}
                                Err(e) => break format!("disconnected ({e})"),
                            }
                        }
                    }
                    Err(e) => format!("cannot reach {shown} ({e})"),
                };
                let delay = queue.retrying(attempt, why);
                attempt = attempt.saturating_add(1);
                std::thread::sleep(Duration::from_millis(delay));
            }
        });
    }

    /// Natively the client thread sends; nothing to do here.
    pub fn flush(_outbox: &Outbox) {}
}

#[cfg(target_arch = "wasm32")]
mod client {
    //! One socket at a time, as the live feed keeps; `flush` sends the
    //! outbox while it is open.

    use std::cell::RefCell;

    use wasm_bindgen::JsCast;
    use wasm_bindgen::closure::Closure;
    use web_sys::{CloseEvent, ErrorEvent, MessageEvent, WebSocket};

    use super::{CLOSE_TAKEN_OVER, Conn, LinkEvent, LinkQueue, Outbox};

    struct Seat {
        ws: WebSocket,
        _on_message: Closure<dyn FnMut(MessageEvent)>,
        _on_open: Closure<dyn FnMut()>,
        _on_error: Closure<dyn FnMut(ErrorEvent)>,
        _on_close: Closure<dyn FnMut(CloseEvent)>,
    }

    thread_local! {
        static SEAT: RefCell<Option<Seat>> = const { RefCell::new(None) };
        static ATTEMPT: RefCell<u32> = const { RefCell::new(0) };
    }

    pub fn spawn(url: String, queue: LinkQueue, outbox: Outbox) {
        open(url, queue, outbox);
    }

    pub fn flush(outbox: &Outbox) {
        SEAT.with(|s| {
            let s = s.borrow();
            let Some(seat) = s.as_ref() else { return };
            if seat.ws.ready_state() != WebSocket::OPEN {
                return;
            }
            for text in outbox.take() {
                let _ = seat.ws.send_with_str(&text);
            }
        });
    }

    fn schedule_retry(url: String, queue: LinkQueue, outbox: Outbox, why: String) {
        let attempt = ATTEMPT.with(|a| {
            let n = *a.borrow();
            *a.borrow_mut() = n.saturating_add(1);
            n
        });
        let delay = queue.retrying(attempt, why);
        let retry = Closure::once_into_js(move || open(url, queue, outbox));
        let scheduled = web_sys::window().map(|w| {
            w.set_timeout_with_callback_and_timeout_and_arguments_0(
                retry.unchecked_ref(),
                delay.min(i32::MAX as u64) as i32,
            )
        });
        if !matches!(scheduled, Some(Ok(_))) {
            web_sys::console::error_1(&"thaw-viewer: cannot schedule a seat reconnect".into());
        }
    }

    fn open(url: String, queue: LinkQueue, outbox: Outbox) {
        SEAT.with(|s| {
            if let Some(old) = s.borrow_mut().take() {
                old.ws.set_onmessage(None);
                old.ws.set_onopen(None);
                old.ws.set_onerror(None);
                old.ws.set_onclose(None);
                let _ = old.ws.close();
            }
        });
        let shown = super::shown_url(&url);
        queue.push(LinkEvent::Conn(
            Conn::Connecting,
            format!("connecting to {shown}"),
        ));
        let ws = match WebSocket::new(&url) {
            Ok(ws) => ws,
            Err(e) => {
                schedule_retry(url, queue, outbox, format!("cannot open {shown}: {e:?}"));
                return;
            }
        };

        let q = queue.clone();
        let on_message = Closure::<dyn FnMut(MessageEvent)>::new(move |e: MessageEvent| {
            if let Some(text) = e.data().as_string() {
                q.push_text(&text);
            }
        });
        ws.set_onmessage(Some(on_message.as_ref().unchecked_ref()));

        let q = queue.clone();
        let o = outbox.clone();
        let open_shown = shown.clone();
        let on_open = Closure::<dyn FnMut()>::new(move || {
            ATTEMPT.with(|a| *a.borrow_mut() = 0);
            o.clear();
            q.push(LinkEvent::Conn(Conn::Open, format!("seat: {open_shown}")));
        });
        ws.set_onopen(Some(on_open.as_ref().unchecked_ref()));

        let q = queue.clone();
        let on_error = Closure::<dyn FnMut(ErrorEvent)>::new(move |_e: ErrorEvent| {
            q.push(LinkEvent::Status("websocket error".into()));
        });
        ws.set_onerror(Some(on_error.as_ref().unchecked_ref()));

        let q = queue;
        let o = outbox;
        let retry_url = url;
        let on_close = Closure::<dyn FnMut(CloseEvent)>::new(move |e: CloseEvent| {
            if e.code() == CLOSE_TAKEN_OVER {
                q.push(LinkEvent::TakenOver);
                return;
            }
            let why = if e.code() == 1000 {
                "bridge closed the seat".to_string()
            } else {
                format!("disconnected (code {})", e.code())
            };
            schedule_retry(retry_url.clone(), q.clone(), o.clone(), why);
        });
        ws.set_onclose(Some(on_close.as_ref().unchecked_ref()));

        SEAT.with(|s| {
            *s.borrow_mut() = Some(Seat {
                ws,
                _on_message: on_message,
                _on_open: on_open,
                _on_error: on_error,
                _on_close: on_close,
            })
        });
    }
}

pub use client::flush;

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;

    #[test]
    fn waiting_for_assets_preserves_connections_and_exact_observation_order() {
        let queue = LinkQueue::default();
        let messages = fixtures::session();
        queue.push(LinkEvent::Conn(Conn::Open, "reconnected".into()));
        for message in &messages {
            queue.push(LinkEvent::Message(Box::new(message.clone())));
        }
        assert!(queue.drain_when_ready(false).is_empty());
        assert!(queue.drain_when_ready(false).is_empty());
        queue.push(LinkEvent::Status("later arrival".into()));
        let mut events = queue.drain_when_ready(true).into_iter();
        assert!(
            matches!(events.next(), Some(LinkEvent::Conn(Conn::Open, detail)) if detail == "reconnected")
        );
        for expected in messages {
            assert!(
                matches!(events.next(), Some(LinkEvent::Message(actual)) if *actual == expected)
            );
        }
        assert!(
            matches!(events.next(), Some(LinkEvent::Status(detail)) if detail == "later arrival")
        );
        assert!(events.next().is_none());
        assert!(queue.drain_when_ready(true).is_empty());
    }

    #[test]
    fn a_capture_reads_bare_messages_and_seat_io_rows() {
        let bare = parse_capture(fixtures::CAPTURE).unwrap();
        assert_eq!(bare.len(), 7);
        let rows: String = fixtures::CAPTURE
            .lines()
            .map(|l| format!("{{\"dir\":\"out\",\"wall\":1.0,\"msg\":{l}}}\n"))
            .chain(std::iter::once(
                "{\"dir\":\"in\",\"wall\":1.0,\"msg\":{\"type\":\"ping\",\"nonce\":1}}\n".into(),
            ))
            .collect();
        assert_eq!(parse_capture(&rows).unwrap(), bare);
        assert!(parse_capture("{\"type\":\"view\",\"seq\":1}").is_err());
    }

    #[test]
    fn a_capture_is_cut_at_a_tick() {
        let all = fixtures::session();
        let cut = capture_until(all.clone(), Some(1000));
        assert!(cut.len() < all.len());
        assert!(cut.iter().filter_map(message_tick).all(|t| t <= 1000));
        assert_eq!(cut[0].seq(), 1);
        assert_eq!(capture_until(all.clone(), None).len(), all.len());
    }

    /// The native client against a local WebSocket server standing in for
    /// the bridge's seat route: it opens, the seat sends `resume`, a server
    /// message is decoded, and a close with `CLOSE_TAKEN_OVER` ends the
    /// link for good instead of reconnecting.
    #[cfg(not(target_arch = "wasm32"))]
    #[test]
    fn the_native_client_resumes_reads_and_stops_when_taken_over() {
        use std::net::TcpListener;
        use std::time::{Duration, Instant};
        use tungstenite::protocol::CloseFrame;
        use tungstenite::protocol::frame::coding::CloseCode;

        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let port = listener.local_addr().unwrap().port();
        let clock = fixtures::SERVER
            .iter()
            .find(|(n, _)| *n == "server_clock")
            .unwrap()
            .1
            .to_string();
        let server = std::thread::spawn(move || {
            let (stream, _) = listener.accept().unwrap();
            let mut ws = tungstenite::accept(stream).unwrap();
            ws.send(tungstenite::Message::Text(clock.into())).unwrap();
            let got = loop {
                match ws.read().unwrap() {
                    tungstenite::Message::Text(t) => break t.to_string(),
                    _ => continue,
                }
            };
            ws.close(Some(CloseFrame {
                code: CloseCode::from(CLOSE_TAKEN_OVER),
                reason: "taken over".into(),
            }))
            .unwrap();
            // Let the close handshake finish.
            let _ = ws.read();
            // A reconnect would land here; none may come.
            listener.set_nonblocking(true).unwrap();
            std::thread::sleep(Duration::from_millis(1500));
            (got, listener.accept().is_err())
        });

        let link = SeatLink::connect(&format!("ws://127.0.0.1:{port}/seat/0?token=t"));
        let deadline = Instant::now() + Duration::from_secs(10);
        let (mut opened, mut clock_seen, mut taken) = (false, false, false);
        while Instant::now() < deadline && !taken {
            for event in link.queue.drain() {
                match event {
                    LinkEvent::Conn(Conn::Open, _) => {
                        opened = true;
                        link.send(&SeatClientMessage::Resume(
                            thaw_protocol::seat::SeatResume { last_seq: 41 },
                        ));
                    }
                    LinkEvent::Message(m) => {
                        clock_seen |= matches!(*m, SeatServerMessage::Clock(_));
                    }
                    LinkEvent::TakenOver => taken = true,
                    _ => {}
                }
            }
            std::thread::sleep(Duration::from_millis(10));
        }
        assert!(
            opened && clock_seen && taken,
            "{opened} {clock_seen} {taken}"
        );
        let (got, no_reconnect) = server.join().unwrap();
        assert_eq!(got, r#"{"type":"resume","last_seq":41}"#);
        assert!(no_reconnect, "the client reconnected after a takeover");
    }

    #[test]
    fn the_shown_url_drops_the_token() {
        assert_eq!(
            shown_url("ws://127.0.0.1:9111/seat/0?token=abc"),
            "ws://127.0.0.1:9111/seat/0"
        );
    }

    #[test]
    fn a_capture_link_sends_nothing() {
        let link = SeatLink::from_capture("x", Vec::new());
        link.send(&SeatClientMessage::Ping(thaw_protocol::seat::SeatPing {
            nonce: 1,
        }));
        assert!(link.outbox.take().is_empty());
        let live = SeatLink::new("ws://h/seat/0?token=t", LinkQueue::default());
        live.send(&SeatClientMessage::Ping(thaw_protocol::seat::SeatPing {
            nonce: 1,
        }));
        assert_eq!(
            live.outbox.take(),
            vec![r#"{"type":"ping","nonce":1}"#.to_string()]
        );
    }
}
