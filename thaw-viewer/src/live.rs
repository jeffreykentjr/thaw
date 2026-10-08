//! Live spectator feed over WebSocket (from thaw-bridge).
//!
//! Natively a std thread runs a tungstenite client. On the web a
//! `web_sys::WebSocket` delivers ArrayBuffers from the browser's event loop.
//! Both decode messages with `SpectatorMessage::decode`, push them onto one
//! shared queue that `ingest` drains into the model each frame, report the
//! connection state for the HUD, and reconnect with exponential backoff
//! (`backoff_ms`) when the bridge goes away or is not up yet.

use std::collections::VecDeque;
use std::sync::{Arc, Mutex};

use bevy::prelude::*;
use thaw_protocol::SpectatorMessage;

use crate::adapter::{self, Applied};
use crate::palette;
use crate::replay::ReplayRes;

/// Views are built once the map is known: at once for a replay file, on
/// the first header for a live stream.
#[derive(States, Debug, Clone, Copy, PartialEq, Eq, Hash, Default)]
pub enum ViewState {
    #[default]
    Waiting,
    Ready,
}

/// First reconnect delay; it doubles per failed attempt up to
/// `BACKOFF_MAX_MS`.
pub const BACKOFF_START_MS: u64 = 500;
pub const BACKOFF_MAX_MS: u64 = 10_000;

/// Delay before reconnect attempt `attempt` (0-based): 0.5 s, 1 s, 2 s,
/// 4 s, 8 s, then 10 s.
pub fn backoff_ms(attempt: u32) -> u64 {
    BACKOFF_START_MS
        .saturating_mul(1u64 << attempt.min(16))
        .min(BACKOFF_MAX_MS)
}

/// State of the WebSocket connection.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Conn {
    Connecting,
    Open,
    /// Waiting `delay_ms` before reconnect attempt `attempt` (1-based).
    Retrying {
        attempt: u32,
        delay_ms: u64,
    },
}

impl Conn {
    /// Short HUD label and its color.
    pub fn label(&self) -> (String, Color) {
        match self {
            Conn::Connecting => ("connecting".into(), palette::WARN),
            Conn::Open => ("connected".into(), palette::OK),
            Conn::Retrying { attempt, delay_ms } => (
                format!(
                    "reconnecting in {:.1} s (attempt {attempt})",
                    *delay_ms as f32 / 1000.0
                ),
                palette::LIVE,
            ),
        }
    }
}

pub enum FeedEvent {
    Message(Box<SpectatorMessage>),
    /// Connection state change and a line of detail.
    Conn(Conn, String),
    Status(String),
}

#[derive(Clone, Default)]
pub struct FeedQueue(Arc<Mutex<VecDeque<FeedEvent>>>);

impl FeedQueue {
    pub fn push(&self, event: FeedEvent) {
        if let Ok(mut q) = self.0.lock() {
            q.push_back(event);
        }
    }

    pub fn push_bytes(&self, bytes: &[u8]) {
        match SpectatorMessage::decode(bytes) {
            Ok(msg) => self.push(FeedEvent::Message(Box::new(msg))),
            Err(e) => self.push(FeedEvent::Status(format!("bad message: {e}"))),
        }
    }

    /// After a failed or dropped connection: report the wait before the
    /// next attempt and return it.
    pub fn retrying(&self, attempt: u32, why: String) -> u64 {
        let delay_ms = backoff_ms(attempt);
        self.push(FeedEvent::Conn(
            Conn::Retrying {
                attempt: attempt + 1,
                delay_ms,
            },
            why,
        ));
        delay_ms
    }

    fn drain(&self) -> Vec<FeedEvent> {
        self.0
            .lock()
            .map(|mut q| q.drain(..).collect())
            .unwrap_or_default()
    }
}

#[derive(Resource)]
pub struct LiveFeed {
    pub url: String,
    pub queue: FeedQueue,
    pub conn: Conn,
    /// Latest detail line: the last error, or where the stream comes from.
    pub status: String,
    pub ended: bool,
}

impl LiveFeed {
    pub fn connect(url: &str) -> Self {
        let queue = FeedQueue::default();
        client::spawn(url.to_string(), queue.clone());
        Self::new(url, queue)
    }

    pub fn new(url: &str, queue: FeedQueue) -> Self {
        Self {
            url: url.to_string(),
            queue,
            conn: Conn::Connecting,
            status: format!("connecting to {url}"),
            ended: false,
        }
    }
}

/// Drain the feed into the model. A header for a new episode rebuilds the
/// views.
pub fn ingest(
    feed: Option<ResMut<LiveFeed>>,
    mut replay: ResMut<ReplayRes>,
    state: Res<State<ViewState>>,
    mut next: ResMut<NextState<ViewState>>,
) {
    let Some(mut feed) = feed else { return };
    for event in feed.queue.drain() {
        match event {
            FeedEvent::Status(s) => feed.status = s,
            FeedEvent::Conn(conn, detail) => {
                feed.conn = conn;
                feed.status = detail;
            }
            FeedEvent::Message(msg) => match adapter::apply(&mut replay.0, *msg) {
                Applied::Reset => {
                    feed.ended = false;
                    if *state.get() == ViewState::Ready {
                        next.set(ViewState::Waiting);
                    }
                }
                Applied::End => feed.ended = true,
                Applied::Rejected => {
                    feed.status =
                        "World exceeds viewer capacity: 128 zones, 256 routes, 8 thaw centers"
                            .into();
                    next.set(ViewState::Waiting);
                    replay.reset_keeping_tables();
                }
                Applied::Header | Applied::Frame | Applied::Dropped => {}
            },
        }
    }
}

/// Build the views once the model has a map and at least one frame.
pub fn check_ready(replay: Res<ReplayRes>, mut next: ResMut<NextState<ViewState>>) {
    if replay.ready() && !replay.frames.is_empty() {
        next.set(ViewState::Ready);
    }
}

#[cfg(not(target_arch = "wasm32"))]
mod client {
    use std::time::Duration;

    use tungstenite::Message;

    use super::{Conn, FeedEvent, FeedQueue};

    pub fn spawn(url: String, queue: FeedQueue) {
        std::thread::spawn(move || {
            let mut attempt = 0u32;
            loop {
                queue.push(FeedEvent::Conn(
                    Conn::Connecting,
                    format!("connecting to {url}"),
                ));
                let why = match tungstenite::connect(url.as_str()) {
                    Ok((mut ws, _)) => {
                        attempt = 0;
                        queue.push(FeedEvent::Conn(Conn::Open, format!("live: {url}")));
                        loop {
                            match ws.read() {
                                Ok(Message::Binary(b)) => queue.push_bytes(&b),
                                Ok(Message::Text(t)) => queue.push_bytes(t.as_bytes()),
                                Ok(Message::Close(_)) => break "bridge closed the stream".into(),
                                Ok(_) => {}
                                Err(e) => break format!("disconnected ({e})"),
                            }
                        }
                    }
                    Err(e) => format!("cannot reach {url} ({e})"),
                };
                let delay = queue.retrying(attempt, why);
                attempt = attempt.saturating_add(1);
                std::thread::sleep(Duration::from_millis(delay));
            }
        });
    }
}

#[cfg(target_arch = "wasm32")]
mod client {
    //! The page keeps one socket at a time. When it closes (or never
    //! opens) a timer opens the next after the backoff delay; a successful
    //! open resets the attempt count.

    use std::cell::RefCell;

    use wasm_bindgen::JsCast;
    use wasm_bindgen::closure::Closure;
    use web_sys::{BinaryType, CloseEvent, ErrorEvent, MessageEvent, WebSocket};

    use super::{Conn, FeedEvent, FeedQueue};

    /// The live socket and the handlers it calls, kept alive together and
    /// dropped together when it is replaced.
    struct Live {
        ws: WebSocket,
        _on_message: Closure<dyn FnMut(MessageEvent)>,
        _on_open: Closure<dyn FnMut()>,
        _on_error: Closure<dyn FnMut(ErrorEvent)>,
        _on_close: Closure<dyn FnMut(CloseEvent)>,
    }

    thread_local! {
        static LIVE: RefCell<Option<Live>> = const { RefCell::new(None) };
        static ATTEMPT: RefCell<u32> = const { RefCell::new(0) };
    }

    pub fn spawn(url: String, queue: FeedQueue) {
        open(url, queue);
    }

    fn schedule_retry(url: String, queue: FeedQueue, why: String) {
        let attempt = ATTEMPT.with(|a| {
            let n = *a.borrow();
            *a.borrow_mut() = n.saturating_add(1);
            n
        });
        let delay = queue.retrying(attempt, why);
        let retry = Closure::once_into_js(move || open(url, queue));
        let scheduled = web_sys::window().map(|w| {
            w.set_timeout_with_callback_and_timeout_and_arguments_0(
                retry.unchecked_ref(),
                delay.min(i32::MAX as u64) as i32,
            )
        });
        if !matches!(scheduled, Some(Ok(_))) {
            web_sys::console::error_1(&"thaw-viewer: cannot schedule a reconnect".into());
        }
    }

    fn open(url: String, queue: FeedQueue) {
        // Detach and drop the previous socket, if any, before replacing it.
        LIVE.with(|l| {
            if let Some(old) = l.borrow_mut().take() {
                old.ws.set_onmessage(None);
                old.ws.set_onopen(None);
                old.ws.set_onerror(None);
                old.ws.set_onclose(None);
                let _ = old.ws.close();
            }
        });
        queue.push(FeedEvent::Conn(
            Conn::Connecting,
            format!("connecting to {url}"),
        ));
        let ws = match WebSocket::new(&url) {
            Ok(ws) => ws,
            Err(e) => {
                schedule_retry(url.clone(), queue, format!("cannot open {url}: {e:?}"));
                return;
            }
        };
        ws.set_binary_type(BinaryType::Arraybuffer);

        let q = queue.clone();
        let on_message = Closure::<dyn FnMut(MessageEvent)>::new(move |e: MessageEvent| {
            if let Ok(buf) = e.data().dyn_into::<js_sys::ArrayBuffer>() {
                q.push_bytes(&js_sys::Uint8Array::new(&buf).to_vec());
            } else if let Some(text) = e.data().as_string() {
                q.push_bytes(text.as_bytes());
            }
        });
        ws.set_onmessage(Some(on_message.as_ref().unchecked_ref()));

        let q = queue.clone();
        let live_url = url.clone();
        let on_open = Closure::<dyn FnMut()>::new(move || {
            ATTEMPT.with(|a| *a.borrow_mut() = 0);
            q.push(FeedEvent::Conn(Conn::Open, format!("live: {live_url}")));
        });
        ws.set_onopen(Some(on_open.as_ref().unchecked_ref()));

        // An error is always followed by a close, which schedules the retry.
        let q = queue.clone();
        let on_error = Closure::<dyn FnMut(ErrorEvent)>::new(move |_e: ErrorEvent| {
            q.push(FeedEvent::Status("websocket error".into()));
        });
        ws.set_onerror(Some(on_error.as_ref().unchecked_ref()));

        let q = queue;
        let retry_url = url;
        let on_close = Closure::<dyn FnMut(CloseEvent)>::new(move |e: CloseEvent| {
            let why = if e.code() == 1000 {
                "bridge closed the stream".to_string()
            } else {
                format!("disconnected (code {})", e.code())
            };
            schedule_retry(retry_url.clone(), q.clone(), why);
        });
        ws.set_onclose(Some(on_close.as_ref().unchecked_ref()));

        LIVE.with(|l| {
            *l.borrow_mut() = Some(Live {
                ws,
                _on_message: on_message,
                _on_open: on_open,
                _on_error: on_error,
                _on_close: on_close,
            })
        });
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::adapter::tests::{frame, header};

    #[test]
    fn backoff_doubles_to_a_cap() {
        let delays: Vec<u64> = (0..8).map(backoff_ms).collect();
        assert_eq!(
            delays,
            vec![500, 1000, 2000, 4000, 8000, 10_000, 10_000, 10_000]
        );
        assert_eq!(backoff_ms(u32::MAX), BACKOFF_MAX_MS);
    }

    #[test]
    fn retrying_reports_the_next_attempt_and_its_delay() {
        let q = FeedQueue::default();
        assert_eq!(q.retrying(2, "gone".into()), 2000);
        match q.drain().pop() {
            Some(FeedEvent::Conn(conn, why)) => {
                assert_eq!(
                    conn,
                    Conn::Retrying {
                        attempt: 3,
                        delay_ms: 2000
                    }
                );
                assert_eq!(why, "gone");
                assert!(conn.label().0.contains("2.0 s"));
            }
            _ => panic!("expected a connection event"),
        }
    }

    #[test]
    fn queue_decodes_both_encodings() {
        let q = FeedQueue::default();
        q.push_bytes(&SpectatorMessage::Header(header("q")).to_msgpack());
        q.push_bytes(&SpectatorMessage::Frame(frame(3)).to_json());
        q.push_bytes(b"\x01\x02");
        let events = q.drain();
        assert_eq!(events.len(), 3);
        assert!(
            matches!(&events[0], FeedEvent::Message(m) if matches!(**m, SpectatorMessage::Header(_)))
        );
        assert!(matches!(&events[1], FeedEvent::Message(m) if m.tick() == Some(3)));
        assert!(matches!(&events[2], FeedEvent::Status(_)));
        assert!(q.drain().is_empty());
    }

    fn live_app() -> (App, FeedQueue) {
        let mut app = App::new();
        app.add_plugins(bevy::state::app::StatesPlugin)
            .init_state::<ViewState>()
            .insert_resource(ReplayRes::default())
            .add_systems(
                Update,
                (ingest, check_ready.run_if(in_state(ViewState::Waiting))).chain(),
            );
        let queue = FeedQueue::default();
        app.insert_resource(LiveFeed::new("test", queue.clone()));
        (app, queue)
    }

    #[test]
    fn ingest_tracks_the_connection_state() {
        let (mut app, queue) = live_app();
        assert_eq!(app.world().resource::<LiveFeed>().conn, Conn::Connecting);
        queue.push(FeedEvent::Conn(Conn::Open, "live: test".into()));
        app.update();
        let feed = app.world().resource::<LiveFeed>();
        assert_eq!(feed.conn, Conn::Open);
        assert_eq!(feed.status, "live: test");
        queue.retrying(0, "disconnected".into());
        queue.push(FeedEvent::Status("websocket error".into()));
        app.update();
        let feed = app.world().resource::<LiveFeed>();
        assert!(matches!(feed.conn, Conn::Retrying { attempt: 1, .. }));
        assert_eq!(feed.status, "websocket error");
    }

    #[test]
    fn ingest_resets_views_on_new_episode() {
        let (mut app, queue) = live_app();
        let push = |m: SpectatorMessage| queue.push(FeedEvent::Message(Box::new(m)));

        push(SpectatorMessage::Header(header("a")));
        app.update();
        // Map known but no frame yet: still waiting.
        app.update();
        assert_eq!(
            *app.world().resource::<State<ViewState>>().get(),
            ViewState::Waiting
        );
        push(SpectatorMessage::Frame(frame(1)));
        app.update();
        app.update();
        assert_eq!(
            *app.world().resource::<State<ViewState>>().get(),
            ViewState::Ready
        );
        push(SpectatorMessage::Header(header("b")));
        app.update();
        app.update();
        assert_eq!(
            *app.world().resource::<State<ViewState>>().get(),
            ViewState::Waiting
        );
        assert_eq!(app.world().resource::<ReplayRes>().episode.config, "b");
    }

    #[test]
    fn rejected_then_valid_header_in_one_update_advances_generation() {
        let (mut app, queue) = live_app();
        queue.push_bytes(&SpectatorMessage::Header(header("old")).to_msgpack());
        queue.push_bytes(&SpectatorMessage::Frame(frame(10)).to_msgpack());
        app.update();
        let old_generation = app.world().resource::<ReplayRes>().generation;

        let mut oversized = header("refused");
        oversized.episode.zones.resize(
            crate::art::ground::MAX_ZONES + 1,
            oversized.episode.zones[0].clone(),
        );
        queue.push_bytes(&SpectatorMessage::Header(oversized).to_msgpack());
        queue.push_bytes(&SpectatorMessage::Header(header("replacement")).to_msgpack());
        queue.push_bytes(&SpectatorMessage::Frame(frame(2)).to_msgpack());
        // Drain the rejection and replacement together, as a busy feed can.
        app.update();

        let replay = app.world().resource::<ReplayRes>();
        assert_eq!(replay.episode.config, "replacement");
        assert_eq!(replay.frames.len(), 1);
        assert_eq!(replay.frames[0].tick, 2);
        assert!(
            app.world()
                .resource::<LiveFeed>()
                .status
                .contains("exceeds viewer capacity")
        );
        assert!(
            replay.generation > old_generation,
            "a replacement must not reuse the rejected model's generation"
        );
        let replacement_generation = replay.generation;

        queue.push_bytes(&SpectatorMessage::Header(header("replacement")).to_msgpack());
        app.update();
        assert_eq!(
            app.world().resource::<ReplayRes>().generation,
            replacement_generation,
            "a reconnect header for the same run does not replace the model"
        );
    }
}
