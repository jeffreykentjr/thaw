//! Seat mode (HS-4a, `docs/reboot/human_seat_design.md` sections 3 and 15):
//! the viewer shows one scientist's seat, built only from the seat
//! messages the runner sends, never from the spectator stream.
//!
//! - `state.rs`: what the seat knows (hello, turns, results, clock, end, the
//!   team log from the tool results) and `answer`, the one way a command
//!   leaves the seat, once per turn id.
//! - `model.rs`: the seat's messages as the viewer's model: the map without
//!   nodes, a node table that grows, scientists placed by zone and route
//!   progress, and the fog states of each view.
//! - `link.rs`: the connection through the bridge's seat route, and the
//!   capture feed the tests and the screenshots use.
//! - `hud.rs`: the seat panel, the clock strip, teammates by zone or last
//!   seen zone, and the end screen.
//! - `input.rs`, `composer.rs`, `desk.rs`, `controls.rs` (HS-4b): gestures
//!   and the tool calls they make, the message composer, the staging and
//!   sending of a call, and the action bar, keys and map clicks.
//!
//! Seat mode runs the map, the scientists, the fauna and the art with the
//! follow camera on the seat's scientist, and leaves out every spectator
//! layer: the analysis marks, fog derived from true frames, messages,
//! decisions, markers, the comparison, the inspector and the timeline.
//! The watching mode (`--watch`, `?watch=1`, and a capture unless
//! `--seat-play`) sends nothing and hides the controls.

pub mod composer;
pub mod controls;
pub mod desk;
#[cfg(target_arch = "wasm32")]
pub mod dom;
#[cfg(test)]
mod e2e;
pub mod evidence;
pub mod hud;
pub mod input;
pub mod link;
pub mod model;
pub mod offline;
pub mod research;
pub mod state;
pub mod treatment;

#[cfg(test)]
pub mod fixtures;

use bevy::prelude::*;
use thaw_protocol::seat::{SeatClientMessage, SeatPing, SeatResume};

use crate::focus::{Focus, Layers};
use crate::live::{self, Conn, ViewState};
use crate::overlay_fog::{FogCompute, FogView};
use crate::playback::Playback;
use crate::replay::ReplayRes;

use link::{LinkEvent, PING_SECONDS, SeatLink};
pub(crate) use model::SeatFrames;
use model::SeatWorld;
use state::{Change, SeatState};

/// Where the seat's messages come from.
pub enum SeatSource {
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    Expedition,
    /// A seat route, `ws://HOST:PORT/seat/<id>?token=...`.
    Live(String),
    /// A recorded session (`--seat-capture`, native only), fed at start.
    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    Capture {
        name: String,
        messages: Vec<thaw_protocol::seat::SeatServerMessage>,
    },
}

#[derive(Resource, Deref, DerefMut)]
pub struct SeatRes(pub SeatState);

/// The zone and route state carried between views.
#[derive(Resource, Default)]
pub struct SeatWorldRes(pub SeatWorld);

/// The recording's public messages, applied to the HUD at the playhead.
/// Geometry keeps its frame history; future receipts, radio and debrief do
/// not appear merely because the whole recording has been loaded.
#[derive(Resource)]
struct RecordedSeat {
    messages: Vec<(u64, thaw_protocol::seat::SeatServerMessage)>,
    cursor: usize,
    tick: Option<u64>,
    state: SeatState,
}

impl RecordedSeat {
    fn new(messages: &[thaw_protocol::seat::SeatServerMessage], watch: bool) -> Self {
        use thaw_protocol::seat::SeatServerMessage as M;
        let mut tick = 0;
        let messages = messages
            .iter()
            .map(|message| {
                tick = tick.max(match message {
                    M::View(v) => v.tick,
                    M::Turn(v) => v.tick,
                    M::Clock(v) => v.tick,
                    M::End(v) => v.survival_ticks.unwrap_or(tick),
                    _ => tick,
                });
                (tick, message.clone())
            })
            .collect();
        Self {
            messages,
            cursor: 0,
            tick: None,
            state: SeatState::new(watch),
        }
    }

    fn advance(&mut self, tick: u64) -> bool {
        if self.tick == Some(tick) {
            return false;
        }
        if self.tick.is_some_and(|previous| tick < previous) {
            self.cursor = 0;
            self.state = SeatState::new(self.state.read_only);
        }
        while let Some((at, message)) = self.messages.get(self.cursor) {
            if *at > tick {
                break;
            }
            self.state.apply(message.clone());
            self.cursor += 1;
        }
        self.tick = Some(tick);
        true
    }
}

fn recorded_seat_at_playhead(
    recorded: Option<ResMut<RecordedSeat>>,
    playback: Res<Playback>,
    mut seat: ResMut<SeatRes>,
    mut focus: ResMut<Focus>,
) {
    let Some(mut recorded) = recorded else {
        return;
    };
    if recorded.advance(playback.tick.max(0.0) as u64) {
        seat.0 = recorded.state.clone();
        if let Some(hello) = &seat.hello {
            *focus = Focus::Scientist(hello.seat as usize);
        }
    }
}

pub struct SeatPlugin {
    pub source: std::sync::Mutex<Option<SeatSource>>,
    /// The watching mode: no command leaves the seat.
    pub watch: bool,
    /// Scripted steps (`--seat-keys`), for demos and screenshots.
    pub script: Vec<String>,
}

impl SeatPlugin {
    pub fn new(source: SeatSource, watch: bool, script: Vec<String>) -> Self {
        SeatPlugin {
            source: std::sync::Mutex::new(Some(source)),
            watch,
            script,
        }
    }
}

impl Plugin for SeatPlugin {
    fn build(&self, app: &mut App) {
        let live_play =
            !self.watch
                && self.source.lock().ok().is_some_and(|source| {
                    !matches!(*source, None | Some(SeatSource::Capture { .. }))
                });
        let link = match self.source.lock().ok().and_then(|mut s| s.take()) {
            #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
            Some(SeatSource::Expedition) => crate::expedition::install(app),
            Some(SeatSource::Live(url)) => SeatLink::connect(&url),
            Some(SeatSource::Capture { name, messages }) => {
                app.insert_resource(RecordedSeat::new(&messages, self.watch));
                SeatLink::from_capture(&name, messages)
            }
            None => SeatLink::from_capture("none", Vec::new()),
        };
        app.insert_resource(link)
            .insert_resource(crate::ego::EgoLook {
                enabled: live_play,
                ..default()
            })
            .insert_resource(SeatRes(SeatState::new(self.watch)))
            .insert_resource(controls::SeatScript(self.script.iter().cloned().collect()))
            .init_resource::<SeatWorldRes>()
            .init_resource::<SeatFrames>()
            .init_resource::<FogView>()
            .init_resource::<Focus>()
            .init_resource::<Layers>()
            .add_plugins((
                hud::SeatHudPlugin,
                controls::SeatControlsPlugin,
                evidence::SeatEvidencePlugin,
                research::ResearchPlugin,
            ))
            .add_systems(
                PreUpdate,
                (
                    ingest,
                    live::check_ready.run_if(in_state(ViewState::Waiting)),
                )
                    .chain()
                    .in_set(crate::playback::StateWrite::Ingest),
            )
            .add_systems(Update, (keep_alive, flush_outbox).chain())
            .add_systems(
                PreUpdate,
                recorded_seat_at_playhead
                    .after(crate::playback::StateWrite::Playback)
                    .before(crate::playback::StateWrite::Fog)
                    .run_if(in_state(ViewState::Ready)),
            )
            .add_systems(
                PreUpdate,
                seat_fog
                    .in_set(FogCompute)
                    .in_set(crate::playback::StateWrite::Fog)
                    .run_if(in_state(ViewState::Ready)),
            );
    }
}

/// Drain the link into the seat state and the model. A new session builds
/// the map. Within a session, public node discoveries refresh their dependent
/// layers while the installed scene and controls stay Ready.
#[allow(clippy::too_many_arguments)]
pub fn ingest(
    mut link: ResMut<SeatLink>,
    mut seat: ResMut<SeatRes>,
    mut replay: ResMut<ReplayRes>,
    mut world: ResMut<SeatWorldRes>,
    mut frames: ResMut<SeatFrames>,
    mut focus: ResMut<Focus>,
    state: Res<State<ViewState>>,
    mut next: ResMut<NextState<ViewState>>,
) {
    let mut rebuild = false;
    // A reconnect can contain completed gather receipts before the browser
    // downloads terrain. Their frozen contact surfaces must use actual bytes,
    // so retain the original observations rather than cache empty patches.
    for event in link
        .queue
        .drain_when_ready(crate::asset_source::raw_ready())
    {
        match event {
            LinkEvent::Status(s) => link.status = s,
            LinkEvent::Conn(conn, detail) => {
                if conn == Conn::Open && !link.capture {
                    // Attach, or reattach after a drop: the runner answers
                    // with hello, the results after last_seq, the latest
                    // view and the open turn.
                    let resume = SeatClientMessage::Resume(SeatResume {
                        last_seq: seat.last_seq,
                    });
                    link.send(&resume);
                    link.since_ping = 0.0;
                    // The link dropped what it had not sent: a command
                    // still without its result goes again (the runner
                    // takes one per turn id, so it never lands twice).
                    for msg in seat.reconnected() {
                        link.send(&msg);
                    }
                }
                link.conn = conn;
                link.status = detail;
            }
            LinkEvent::TakenOver => {
                link.taken_over = true;
                link.status = "this seat was opened in another window".into();
            }
            LinkEvent::Message(msg) => {
                if let thaw_protocol::seat::SeatServerMessage::Hello(hello) = msg.as_ref()
                    && let Err(reason) = crate::art::ground::check_capacity(
                        hello.episode.zones.len(),
                        hello.episode.routes.len(),
                        0,
                    )
                {
                    link.status = reason;
                    next.set(ViewState::Waiting);
                    replay.reset_keeping_tables();
                    continue;
                }
                match seat.apply(*msg) {
                    Change::NewSession => {
                        let Some(hello) = seat.hello.as_ref() else {
                            continue;
                        };
                        let (mut fresh, carried) = model::replay_from_hello(hello);
                        fresh.live = !link.capture;
                        fresh.generation = replay.generation + 1;
                        fresh.derived = std::mem::take(&mut replay.derived).emptied();
                        replay.0 = fresh;
                        world.0 = carried;
                        frames.0.clear();
                        *focus = Focus::Scientist(hello.seat as usize);
                        rebuild = true;
                    }
                    Change::Hello => {
                        if let Some(hello) = seat.hello.as_ref() {
                            *focus = Focus::Scientist(hello.seat as usize);
                        }
                    }
                    Change::View(v) => {
                        let Some(hello) = seat.hello.as_ref() else {
                            continue;
                        };
                        if replay.subsystems.is_empty() {
                            replay.subsystems = model::subsystems(&v.obs);
                        }
                        if model::grow_nodes(&mut replay.0, &v.obs) {
                            // Invalidate derived caches without using a
                            // scene reset for a public resource discovery.
                            replay.generation += 1;
                            replay.discoveries += 1;
                        }
                        let (frame, seat_frame) =
                            model::frames_from_view(&replay.0, &mut world.0, hello, v.tick, &v.obs);
                        replay.push_frame(frame);
                        frames.push(seat_frame);
                    }
                    Change::End => {
                        if let Some(end) = &seat.end {
                            replay.episode.outcome = Some(end.outcome.clone());
                        }
                        replay.live = false;
                    }
                    _ => {}
                }
            }
        }
    }
    for msg in std::mem::take(&mut seat.outgoing) {
        link.send(&msg);
    }
    if rebuild && *state.get() == ViewState::Ready {
        next.set(ViewState::Waiting);
    }
}

/// Ping while connected, so the runner does not take the seat for
/// detached.
fn keep_alive(time: Res<Time>, mut link: ResMut<SeatLink>) {
    if link.capture || link.taken_over || link.conn != Conn::Open {
        return;
    }
    link.since_ping += time.delta_secs();
    if link.since_ping >= PING_SECONDS {
        link.since_ping = 0.0;
        link.nonce += 1;
        let ping = SeatClientMessage::Ping(SeatPing { nonce: link.nonce });
        link.send(&ping);
    }
}

pub fn flush_outbox(link: Res<SeatLink>) {
    link::flush(&link.outbox);
}

/// The fog view from the seat's own data at the playhead.
fn seat_fog(
    frames: Res<SeatFrames>,
    seat: Res<SeatRes>,
    pb: Res<Playback>,
    mut fog: ResMut<FogView>,
) {
    let Some(k) = seat.seat() else { return };
    let view = frames.fog_view(pb.tick, k as usize);
    if *fog != view {
        *fog = view;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn recorded_hud_does_not_read_future_views_or_debrief_after_seek() {
        let messages = fixtures::session();
        let ticks: Vec<_> = messages
            .iter()
            .filter_map(|message| match message {
                thaw_protocol::seat::SeatServerMessage::View(v) => Some(v.tick),
                _ => None,
            })
            .collect();
        let first = *ticks.first().expect("views");
        let last = *ticks.last().expect("views");
        assert!(last > first);
        let mut recorded = RecordedSeat::new(&messages, true);
        recorded.advance(first);
        assert_eq!(recorded.state.view_tick, Some(first));
        assert!(recorded.state.end.is_none());
        recorded.advance(last);
        assert_eq!(recorded.state.view_tick, Some(last));
        recorded.advance(first);
        assert_eq!(recorded.state.view_tick, Some(first));
        assert!(recorded.state.end.is_none());
        assert!(
            recorded
                .state
                .latest
                .as_ref()
                .is_some_and(|v| v.tick == first)
        );
    }

    /// Every seat source file, for the boundary test.
    const SOURCES: [(&str, &str); 12] = [
        ("mod.rs", include_str!("mod.rs")),
        ("state.rs", include_str!("state.rs")),
        ("model.rs", include_str!("model.rs")),
        ("offline.rs", include_str!("offline.rs")),
        ("link.rs", include_str!("link.rs")),
        ("hud.rs", include_str!("hud.rs")),
        ("input.rs", include_str!("input.rs")),
        ("composer.rs", include_str!("composer.rs")),
        ("desk.rs", include_str!("desk.rs")),
        ("controls.rs", include_str!("controls.rs")),
        ("dom.rs", include_str!("dom.rs")),
        ("evidence.rs", include_str!("evidence.rs")),
    ];

    /// The first-person camera's sources outside the seat module. A seat
    /// in `--camera ego` runs them, so they keep the same boundary: the eye,
    /// its heading and what it hides, the sky and haze, and the far ring.
    /// The sound a seat hears is held to it too: the listener at the eye,
    /// the room it stands in, and where a radio voice comes from.
    /// The scientists' labels and the intent marks and message arcs
    /// (`agents.rs`, `intent.rs`, `pings.rs`) run in every seat view.
    const EGO_SOURCES: [(&str, &str); 26] = [
        ("ego.rs", include_str!("../ego.rs")),
        ("camera.rs", include_str!("../camera.rs")),
        ("look.rs", include_str!("../look.rs")),
        ("art/iso_horizon.rs", include_str!("../art/iso_horizon.rs")),
        (
            "art/iso_eye_ground.rs",
            include_str!("../art/iso_eye_ground.rs"),
        ),
        (
            "art/iso_eye_zone.rs",
            include_str!("../art/iso_eye_zone.rs"),
        ),
        ("audio.rs", include_str!("../audio.rs")),
        ("audio/bank.rs", include_str!("../audio/bank.rs")),
        ("audio/engine.rs", include_str!("../audio/engine.rs")),
        ("fx/contact.rs", include_str!("../fx/contact.rs")),
        ("audio/mix.rs", include_str!("../audio/mix.rs")),
        ("audio/radio.rs", include_str!("../audio/radio.rs")),
        ("agents.rs", include_str!("../agents.rs")),
        ("intent.rs", include_str!("../intent.rs")),
        ("pings.rs", include_str!("../pings.rs")),
        ("art/discovery.rs", include_str!("../art/discovery.rs")),
        ("art/geometry.rs", include_str!("../art/geometry.rs")),
        (
            "art/player_readiness.rs",
            include_str!("../art/player_readiness.rs"),
        ),
        (
            "art/installed_terrain.rs",
            include_str!("../art/installed_terrain.rs"),
        ),
        (
            "art/surface_layers.rs",
            include_str!("../art/surface_layers.rs"),
        ),
        (
            "art/surface_prepare.rs",
            include_str!("../art/surface_prepare.rs"),
        ),
        (
            "art/terrain_bank.rs",
            include_str!("../art/terrain_bank.rs"),
        ),
        (
            "art/terrain_pipeline.rs",
            include_str!("../art/terrain_pipeline.rs"),
        ),
        (
            "art/terrain_prepare.rs",
            include_str!("../art/terrain_prepare.rs"),
        ),
        (
            "art/presentation.rs",
            include_str!("../art/presentation.rs"),
        ),
        (
            "art/presentation/structure_states.rs",
            include_str!("../art/presentation/structure_states.rs"),
        ),
    ];

    /// The seat view, first person included, never reads spectator-only
    /// data. Its code names no spectator type, no spectator decoder or live
    /// feed, no derived visibility from true frames, and no field the
    /// spectator stream alone carries (the fauna schedule, thaw centers,
    /// true node positions, anyone's corruption phase).
    #[test]
    fn no_spectator_reads() {
        if let Some((name, word)) = spectator_read_violation(SOURCES.into_iter().chain(EGO_SOURCES))
        {
            panic!("{name} mentions {word}");
        }
    }

    fn spectator_read_violation<'a>(
        sources: impl IntoIterator<Item = (&'a str, &'a str)>,
    ) -> Option<(&'a str, &'static str)> {
        let forbidden = [
            "Spectator",
            "spectator::",
            "adapter::apply",
            "adapter::replay_from",
            "frame_from_spectator",
            "LiveFeed",
            "FogTable",
            "derived::",
            "fauna_schedule",
            "thaw_centers",
            "corruption",
            "sidecar",
            // Fog computed from true frames, which reads the fog table.
            "fog_view_at",
            "fog_layer_at",
        ];
        for (name, text) in sources {
            // The test modules list the words and build spectator worlds;
            // everything before the first one is checked, including
            // single items marked for tests.
            let code = text.split("#[cfg(test)]\nmod ").next().unwrap_or(text);
            for word in forbidden {
                if code.contains(word) {
                    return Some((name, word));
                }
            }
        }
        None
    }

    #[test]
    fn boundary_guard_rejects_spectator_imports_in_every_new_reader() {
        for target in [
            "evidence.rs",
            "art/discovery.rs",
            "art/geometry.rs",
            "art/player_readiness.rs",
            "art/installed_terrain.rs",
            "art/surface_layers.rs",
            "art/surface_prepare.rs",
            "art/terrain_bank.rs",
            "art/terrain_pipeline.rs",
            "art/terrain_prepare.rs",
        ] {
            let injected = format!(
                "use thaw_protocol::SpectatorMessage;\n{}",
                SOURCES
                    .into_iter()
                    .chain(EGO_SOURCES)
                    .find(|(name, _)| *name == target)
                    .map_or("", |(_, text)| text),
            );
            let changed = SOURCES.into_iter().chain(EGO_SOURCES).map(|(name, text)| {
                (
                    name,
                    if name == target {
                        injected.as_str()
                    } else {
                        text
                    },
                )
            });
            assert_eq!(
                spectator_read_violation(changed),
                Some((target, "Spectator")),
                "the production guard must reject a spectator import in {target}"
            );
        }
    }

    fn app(messages: Vec<thaw_protocol::seat::SeatServerMessage>) -> App {
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, bevy::state::app::StatesPlugin))
            .init_state::<ViewState>()
            .insert_resource(ReplayRes::default())
            .insert_resource(SeatLink::from_capture("test", messages))
            .insert_resource(SeatRes(SeatState::new(true)))
            .init_resource::<SeatWorldRes>()
            .init_resource::<SeatFrames>()
            .init_resource::<Focus>()
            .add_systems(
                Update,
                (
                    ingest,
                    live::check_ready.run_if(in_state(ViewState::Waiting)),
                )
                    .chain(),
            );
        app
    }

    /// In a seat the first-person eye's history reads the seat's own fog
    /// (`ego::EyeFog`), whatever the fog overlay would compute.
    #[test]
    fn the_seat_eye_history_reads_the_seat_frames() {
        use bevy::ecs::system::RunSystemOnce;
        let mut app = app(fixtures::session());
        app.update();
        app.update();
        app.insert_resource(crate::ego::FogLayerAt(|_, _, _| FogView {
            on: true,
            ..default()
        }));
        let seat = app
            .world_mut()
            .run_system_once(|eye: crate::ego::EyeFog| {
                matches!(
                    eye.history(Some(&FogView {
                        on: true,
                        ..default()
                    })),
                    crate::ego::FogHistory::Seat(_, 0)
                )
            })
            .unwrap();
        assert!(seat);
    }

    #[test]
    fn a_capture_builds_the_model_from_seat_data_only() {
        let mut app = app(fixtures::session());
        app.update();
        app.update();
        let world = app.world();
        let replay = world.resource::<ReplayRes>();
        assert!(replay.ready());
        assert_eq!(
            *world.resource::<State<ViewState>>().get(),
            ViewState::Ready
        );
        assert_eq!(*world.resource::<Focus>(), Focus::Scientist(0));
        assert!(replay.episode.fauna_schedule.is_empty());
        assert!(replay.episode.thaw_centers.is_empty());
        assert!(replay.map.resources.iter().all(|n| n.position().is_none()));
        assert!(
            replay
                .frames
                .iter()
                .flat_map(|f| &f.agents)
                .all(|a| a.corruption.is_none() && a.msg.is_none())
        );
        assert!(replay.frames.iter().all(|f| f.structures.is_empty()));
        assert!(replay.frames.iter().flat_map(|f| &f.agents).any(|agent| {
            agent.last.as_deref() == Some("gather")
                && agent
                    .target
                    .as_deref()
                    .is_some_and(|target| target.starts_with("node "))
        }));
        let frames = world.resource::<SeatFrames>();
        assert_eq!(frames.0.len(), replay.frames.len());
        assert_eq!(replay.episode.outcome.as_deref(), Some("max_steps_reached"));
        let seat = world.resource::<SeatRes>();
        assert!(seat.log.len() > 10);
        assert!(seat.answered.is_empty(), "read-only: nothing answered");
    }

    /// The reconnect rule end to end in the app: the link drops with a
    /// command in its outbox, and on the next open the seat sends `resume`
    /// and then that command again, once.
    #[test]
    fn a_reconnect_resends_the_unanswered_command_after_resume() {
        let msgs = fixtures::session();
        let queue = link::LinkQueue::default();
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, bevy::state::app::StatesPlugin))
            .init_state::<ViewState>()
            .insert_resource(ReplayRes::default())
            .insert_resource(SeatLink::new("ws://h/seat/0?token=t", queue.clone()))
            .insert_resource(SeatRes(SeatState::new(false)))
            .init_resource::<SeatWorldRes>()
            .init_resource::<SeatFrames>()
            .init_resource::<Focus>()
            .add_systems(Update, ingest);
        queue.push(LinkEvent::Conn(Conn::Open, "open".into()));
        // Up to the first turn the seat must answer.
        for m in msgs {
            let is_turn = matches!(m, thaw_protocol::seat::SeatServerMessage::Turn(_));
            queue.push(LinkEvent::Message(Box::new(m)));
            if is_turn {
                app.update();
                let s = app.world().resource::<SeatRes>();
                if s.hello.is_some() && s.open_turn().is_some() {
                    break;
                }
            }
        }
        let outbox = app.world().resource::<SeatLink>().outbox.clone();
        assert_eq!(
            outbox.take(),
            vec![r#"{"type":"resume","last_seq":0}"#.to_string()]
        );
        let id = app
            .world()
            .resource::<SeatRes>()
            .open_turn()
            .unwrap()
            .turn_id;
        let cmd = app
            .world_mut()
            .resource_mut::<SeatRes>()
            .answer(
                id,
                "wait_for",
                serde_json::json!({"max_ticks": 1000}),
                "key",
            )
            .unwrap();
        app.world().resource::<SeatLink>().send(&cmd);
        // The socket drops before the command goes; the next open clears
        // the outbox (as both clients do) and the seat resumes.
        queue.push(LinkEvent::Conn(
            Conn::Retrying {
                attempt: 1,
                delay_ms: 500,
            },
            "x".into(),
        ));
        app.update();
        outbox.clear();
        queue.push(LinkEvent::Conn(Conn::Open, "open".into()));
        app.update();
        let sent = outbox.take();
        let last_seq = app.world().resource::<SeatRes>().last_seq;
        assert_eq!(sent.len(), 2, "{sent:?}");
        assert_eq!(
            sent[0],
            format!(r#"{{"type":"resume","last_seq":{last_seq}}}"#)
        );
        assert_eq!(sent[1], serde_json::to_string(&cmd).unwrap());
        // A second reconnect with the result in: nothing to resend.
        let result: thaw_protocol::seat::SeatServerMessage =
            serde_json::from_value(serde_json::json!({
                "type": "result", "seq": last_seq + 1, "turn_id": id, "tool": "wait_for",
                "arguments": {"max_ticks": 1000}, "source": "key", "content": "",
                "charge_ticks": 0, "decided_tick": 1, "land_tick": 1
            }))
            .unwrap();
        queue.push(LinkEvent::Message(Box::new(result)));
        queue.push(LinkEvent::Conn(Conn::Open, "open".into()));
        app.update();
        let sent = outbox.take();
        assert_eq!(sent.len(), 1, "{sent:?}");
        assert!(sent[0].starts_with(r#"{"type":"resume""#));
    }

    #[test]
    fn a_growing_node_table_keeps_the_installed_scene_and_controls() {
        let msgs = fixtures::session();
        let hello = msgs
            .iter()
            .position(|m| matches!(m, thaw_protocol::seat::SeatServerMessage::Hello(_)))
            .unwrap();
        let first_view = hello
            + msgs[hello..]
                .iter()
                .position(|m| matches!(m, thaw_protocol::seat::SeatServerMessage::View(_)))
                .unwrap();
        let mut app = app(msgs[..=first_view].to_vec());
        app.update();
        app.update();
        assert_eq!(
            *app.world().resource::<State<ViewState>>().get(),
            ViewState::Ready
        );
        let before = app.world().resource::<ReplayRes>().generation;
        let timeline = app.world().resource::<ReplayRes>().timeline();
        let installed = app.world_mut().spawn(DespawnOnExit(ViewState::Ready)).id();
        // Feed views until a node joins the table.
        let link = app.world().resource::<SeatLink>().queue.clone();
        for m in msgs[first_view + 1..].iter().cloned() {
            link.push(LinkEvent::Message(Box::new(m)));
        }
        app.update();
        assert!(app.world().resource::<ReplayRes>().generation > before);
        // A discovery used to cut every sound that was playing.
        assert_eq!(app.world().resource::<ReplayRes>().timeline(), timeline);
        assert!(
            app.world().get_entity(installed).is_ok(),
            "growth retained the scene"
        );
        assert!(
            matches!(
                app.world().resource::<NextState<ViewState>>(),
                NextState::Unchanged
            ),
            "discovery must not schedule a reset for the next frame"
        );
        app.update();
        assert!(
            app.world().get_entity(installed).is_ok(),
            "no delayed Ready exit"
        );
        app.update();
        assert_eq!(
            *app.world().resource::<State<ViewState>>().get(),
            ViewState::Ready
        );
    }
}
