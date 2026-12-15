//! Playback clock, keyboard controls and live-head following.

use bevy::prelude::*;

use crate::live::ViewState;
use crate::replay::{Replay, ReplayRes};

/// Playback speeds in sim ticks per second of wall time.
pub const SPEEDS: [f32; 8] = [15.0, 30.0, 60.0, 120.0, 240.0, 480.0, 960.0, 1920.0];
const DEFAULT_SPEED: usize = 3;
/// Scrub rate while an arrow key is held, as a multiple of the play speed.
const HOLD_SCRUB_FACTOR: f32 = 4.0;
const STEP_TICKS: f32 = 10.0;
/// Above this playback speed (ticks per second) pulses hold still.
pub const PULSE_MAX_SPEED: f32 = 480.0;
/// While following, stay this many frame gaps behind the newest frame so
/// there is always a next frame to interpolate towards.
const FOLLOW_LAG_FRAMES: f32 = 2.0;
/// Further behind than this many seconds of sim time, jump instead of
/// catching up.
const FOLLOW_SNAP_SECONDS: f32 = 2.0;

#[derive(Resource)]
pub struct Playback {
    pub tick: f32,
    pub playing: bool,
    pub speed_idx: usize,
    /// Track the newest frame of a live stream.
    pub following: bool,
}

impl Playback {
    pub fn speed(&self) -> f32 {
        SPEEDS[self.speed_idx]
    }

    /// A pulse factor on replay time, `1 + amp * sin(rate * t)` with `t`
    /// the playhead in seconds of sim time at 60 ticks a second. Driving it
    /// from the playhead, not the wall clock, makes a screenshot at a tick
    /// the same on every run and keeps scrubbing stable. Still (1) while
    /// playing faster than 480 ticks a second (ui_design.md rule 6).
    pub fn pulse(&self, rate: f32, amp: f32) -> f32 {
        if self.playing && self.speed() > PULSE_MAX_SPEED {
            return 1.0;
        }
        1.0 + amp * (self.tick / 60.0 * rate).sin()
    }

    pub fn toggle(&mut self, first: f32, last: f32) {
        if !self.playing && self.tick >= last {
            self.tick = first;
        }
        self.playing = !self.playing;
        self.following = false;
    }
}

/// Where the playhead should sit while following, and the sim tick rate.
pub fn follow_target(replay: &Replay) -> (f32, f32) {
    let n = replay.frames.len();
    let last = replay.last_tick();
    let gap = if n >= 2 {
        (replay.frames[n - 1].tick - replay.frames[n - 2].tick) as f32
    } else {
        1.0
    };
    // Once an end was observed there is no next frame to interpolate
    // towards. Show the actual final frame rather than hold the live lag.
    let target = if replay.episode.outcome.is_some() {
        last
    } else {
        (last - FOLLOW_LAG_FRAMES * gap).max(replay.first_tick())
    };
    (target, replay.episode.tick_rate.unwrap_or(60.0).max(0.1))
}

/// One step of following: advance at the sim's own rate, slightly faster or
/// slower to close the distance to the target, and jump when far behind.
pub fn follow_step(tick: f32, target: f32, tick_rate: f32, dt: f32) -> f32 {
    let gap = target - tick;
    if gap.abs() > FOLLOW_SNAP_SECONDS * tick_rate {
        return target;
    }
    let rate = tick_rate * (1.0 + (gap / tick_rate).clamp(-0.5, 0.5));
    (tick + rate * dt).min(target.max(tick))
}

pub struct PlaybackPlugin {
    pub start_tick: Option<f32>,
    pub autoplay: bool,
}

#[derive(Resource, Clone, Copy)]
struct PlaybackStart {
    tick: Option<f32>,
    autoplay: bool,
}

impl Plugin for PlaybackPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(PlaybackStart {
            tick: self.start_tick,
            autoplay: self.autoplay,
        })
        .add_systems(OnEnter(ViewState::Ready), start_playback)
        .add_systems(
            PreUpdate,
            (keyboard_controls, advance)
                .chain()
                .in_set(StateWrite::Playback)
                .run_if(in_state(ViewState::Ready)),
        );
    }
}

/// Every system that writes the shared view state (the replay model, the
/// seat, the playhead, focus and layers) runs in PreUpdate, in these sets
/// and in this order, so everything in Update reads one settled state each
/// frame. Before, the writers ran in Update unordered against the systems
/// that read them, so a label or a part could be placed from the tick
/// before or after the advance, frame to frame.
#[derive(SystemSet, Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum StateWrite {
    /// New frames from the live stream or the seat link.
    Ingest,
    /// The modal screens and menus (they take keys and clicks first).
    Screens,
    /// The seat's keys, command chips, queue and map clicks.
    Seat,
    /// Marker keys, clicks and jumps.
    Markers,
    /// The timeline's play button, scrubbing and clicks.
    Timeline,
    /// The inspector's clicks.
    Inspector,
    /// Focus keys and clicks.
    Focus,
    /// Playback keys, then the advance of the playhead.
    Playback,
    /// What this view can see at the new tick (`FogView`).
    Fog,
}

pub fn configure_state_write(app: &mut App) {
    app.configure_sets(
        PreUpdate,
        (
            StateWrite::Ingest,
            StateWrite::Screens,
            StateWrite::Seat,
            StateWrite::Markers,
            StateWrite::Timeline,
            StateWrite::Inspector,
            StateWrite::Focus,
            StateWrite::Playback,
            StateWrite::Fog,
        )
            .chain()
            .after(bevy::input::InputSystems)
            .after(bevy::ui::UiSystems::Focus)
            .before(crate::camera::CameraInput),
    );
}

fn start_playback(mut commands: Commands, replay: Res<ReplayRes>, start: Res<PlaybackStart>) {
    let tick = start
        .tick
        .unwrap_or(replay.first_tick())
        .clamp(replay.first_tick(), replay.last_tick());
    commands.insert_resource(Playback {
        tick: if replay.live {
            follow_target(&replay).0
        } else {
            tick
        },
        playing: start.autoplay && !replay.live,
        speed_idx: DEFAULT_SPEED,
        following: replay.live,
    });
}

fn keyboard_controls(
    keys: Res<ButtonInput<KeyCode>>,
    time: Res<Time>,
    replay: Res<ReplayRes>,
    seat: Option<Res<crate::seat::SeatRes>>,
    mut pb: ResMut<Playback>,
) {
    // A playable live seat stays at the observed present. Home belongs to
    // helmet look, and replay shortcuts must not stop or rewind its display.
    if replay.live && seat.is_some_and(|s| !s.read_only) {
        return;
    }
    let (first, last) = (replay.first_tick(), replay.last_tick());
    if keys.just_pressed(KeyCode::Space) {
        pb.toggle(first, last);
    }
    if keys.just_pressed(KeyCode::KeyL) {
        pb.following = !pb.following;
        pb.playing = false;
    }
    if keys.any_just_pressed([KeyCode::ArrowUp, KeyCode::Equal, KeyCode::NumpadAdd]) {
        pb.speed_idx = (pb.speed_idx + 1).min(SPEEDS.len() - 1);
    }
    if keys.any_just_pressed([KeyCode::ArrowDown, KeyCode::Minus, KeyCode::NumpadSubtract]) {
        pb.speed_idx = pb.speed_idx.saturating_sub(1);
    }
    let mut delta = 0.0;
    if keys.just_pressed(KeyCode::ArrowRight) {
        delta += STEP_TICKS;
    }
    if keys.just_pressed(KeyCode::ArrowLeft) {
        delta -= STEP_TICKS;
    }
    let hold = pb.speed().max(60.0) * HOLD_SCRUB_FACTOR * time.delta_secs();
    if keys.pressed(KeyCode::ArrowRight) && !keys.just_pressed(KeyCode::ArrowRight) {
        delta += hold;
    }
    if keys.pressed(KeyCode::ArrowLeft) && !keys.just_pressed(KeyCode::ArrowLeft) {
        delta -= hold;
    }
    if keys.just_pressed(KeyCode::Home) {
        pb.tick = first;
        pb.following = false;
    }
    if keys.just_pressed(KeyCode::End) {
        pb.tick = last;
        pb.playing = false;
        pb.following = replay.live;
    }
    if delta != 0.0 {
        pb.tick = (pb.tick + delta).clamp(first, last);
        pb.following = false;
    }
}

/// Fraction of the next simulation tick already accrued by the offline host.
/// Only local play has a clock in lockstep with the arriving observations.
#[derive(Resource, Default)]
pub(crate) struct LocalTickFraction(pub f32);

pub fn advance(
    time: Res<Time>,
    replay: Res<ReplayRes>,
    mut pb: ResMut<Playback>,
    local: Option<Res<LocalTickFraction>>,
) {
    if pb.following {
        if let Some(phase) = local {
            // Render one tick behind the continuous clock. Both endpoints
            // are already observed, even when a slow frame bundled several
            // ticks. A stopped clock holds its pose. Show the exact ending.
            let last = replay.last_tick();
            pb.tick = if replay.episode.outcome.is_some() {
                last
            } else {
                (last - 1.0 + phase.0).clamp(replay.first_tick(), last)
            };
            return;
        }
        let (target, rate) = follow_target(&replay);
        pb.tick = follow_step(pb.tick, target, rate, time.delta_secs());
        return;
    }
    if !pb.playing {
        return;
    }
    let last = replay.last_tick();
    pb.tick += pb.speed() * time.delta_secs();
    if pb.tick >= last {
        pb.tick = last;
        // A replay stops at its end; a live stream keeps playing into the
        // frames still to come.
        pb.playing = replay.live;
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::Frame;

    fn terminal_seat() -> (App, crate::seat::link::LinkQueue) {
        use crate::seat::{SeatFrames, SeatRes, SeatWorldRes, link, state::SeatState};
        let queue = link::LinkQueue::default();
        let mut app = App::new();
        app.add_plugins(bevy::state::app::StatesPlugin)
            .init_state::<ViewState>()
            .insert_resource(Time::<()>::default())
            .insert_resource(ReplayRes::default())
            .insert_resource(link::SeatLink::new("test", queue.clone()))
            .insert_resource(SeatRes(SeatState::new(false)))
            .init_resource::<SeatWorldRes>()
            .init_resource::<SeatFrames>()
            .init_resource::<crate::focus::Focus>()
            .insert_resource(Playback {
                tick: 2389.0,
                playing: false,
                speed_idx: DEFAULT_SPEED,
                following: true,
            })
            .add_systems(Update, (crate::seat::ingest, advance).chain());
        app.world_mut()
            .resource_mut::<Time>()
            .advance_by(std::time::Duration::from_secs(1));
        (app, queue)
    }

    #[test]
    fn observed_terminal_seat_reaches_its_actual_final_frame() {
        use crate::seat::{fixtures, link::LinkEvent};
        use thaw_protocol::seat::SeatServerMessage as M;

        // Five unchanged public messages from the failed native run. The
        // final gap is four ticks, so unfinished following targets 2392
        // and the rendered at-or-before frame remains 2389.
        let messages = fixtures::parse(include_str!(
            "../tests/seat_fixtures/terminal_conflicting_reports.jsonl"
        ));
        let (mut app, queue) = terminal_seat();
        for message in messages.iter().filter(|m| !matches!(m, M::End(_))) {
            queue.push(LinkEvent::Message(Box::new(message.clone())));
        }
        app.update();
        let replay = app.world().resource::<ReplayRes>();
        assert!(replay.live);
        assert_eq!(replay.episode.max_ticks, Some(2400));
        assert!(replay.episode.outcome.is_none());
        let tick = app.world().resource::<Playback>().tick;
        assert_eq!(tick, 2392.0);
        assert_eq!(replay.try_frame(tick).unwrap().tick, 2389);

        let end = messages.iter().find(|m| matches!(m, M::End(_))).unwrap();
        queue.push(LinkEvent::Message(Box::new(end.clone())));
        app.update();
        let replay = app.world().resource::<ReplayRes>();
        assert!(!replay.live);
        assert_eq!(replay.episode.outcome.as_deref(), Some("win"));
        let tick = app.world().resource::<Playback>().tick;
        assert_eq!(tick, 2400.0);
        assert_eq!(replay.try_frame(tick).unwrap().tick, 2400);
        assert!(
            app.world()
                .resource::<crate::seat::link::SeatLink>()
                .outbox
                .take()
                .is_empty()
        );

        // A different public session clears completion. The old terminal
        // playhead cannot expose an unobserved future in the new episode.
        for message in messages.iter().filter(|m| !matches!(m, M::End(_))) {
            let mut message = message.clone();
            match &mut message {
                M::Hello(h) => h.session_id.push_str("-next"),
                M::View(v) => {
                    v.tick -= 2388;
                    v.obs.tick = v.tick;
                }
                _ => unreachable!(),
            }
            queue.push(LinkEvent::Message(Box::new(message)));
        }
        app.update();
        let replay = app.world().resource::<ReplayRes>();
        assert!(replay.live);
        assert!(replay.episode.outcome.is_none());
        assert!(app.world().resource::<crate::seat::SeatRes>().end.is_none());
        assert_eq!(replay.last_tick(), 12.0);
        assert_eq!(app.world().resource::<Playback>().tick, 4.0);
    }

    #[test]
    fn unfinished_following_and_paused_analysis_do_not_jump_to_the_end() {
        let (mut app, _) = terminal_seat();
        {
            let mut replay = app.world_mut().resource_mut::<ReplayRes>();
            replay.live = true;
            replay.episode.max_ticks = Some(2400);
            for tick in [2389, 2396, 2400] {
                replay.push_frame(Frame { tick, ..default() });
            }
        }
        app.update();
        assert_eq!(app.world().resource::<Playback>().tick, 2392.0);
        app.world_mut().resource_mut::<Playback>().following = false;
        app.world_mut().resource_mut::<ReplayRes>().episode.outcome = Some("win".into());
        app.update();
        assert_eq!(app.world().resource::<Playback>().tick, 2392.0);
    }

    #[test]
    fn completed_following_uses_observed_frames_not_the_episode_limit() {
        let mut replay = Replay::default();
        replay.episode.max_ticks = Some(2400);
        replay.episode.outcome = Some("abandoned".into());
        assert_eq!(follow_target(&replay).0, 0.0);
        for tick in [10, 12, 14] {
            replay.push_frame(Frame { tick, ..default() });
        }
        for outcome in ["win", "loss", "abandoned", "max_steps_reached"] {
            replay.episode.outcome = Some(outcome.into());
            assert_eq!(follow_target(&replay).0, 14.0);
        }
        replay.episode.outcome = None;
        assert_eq!(follow_target(&replay).0, 10.0);
    }

    #[test]
    fn interactive_seats_keep_the_live_playhead_on_navigation_keys() {
        for key in [
            KeyCode::Home,
            KeyCode::End,
            KeyCode::Space,
            KeyCode::KeyL,
            KeyCode::ArrowLeft,
            KeyCode::ArrowRight,
            KeyCode::Equal,
            KeyCode::Minus,
        ] {
            let mut app = App::new();
            let mut keys = ButtonInput::<KeyCode>::default();
            keys.press(key);
            app.insert_resource(keys)
                .insert_resource(Time::<()>::default())
                .insert_resource(ReplayRes(Replay {
                    live: true,
                    frames: vec![
                        Frame {
                            tick: 1,
                            ..default()
                        },
                        Frame {
                            tick: 30,
                            ..default()
                        },
                    ],
                    ..default()
                }))
                .insert_resource(crate::seat::SeatRes(crate::seat::state::SeatState::new(
                    false,
                )))
                .insert_resource(Playback {
                    tick: 20.0,
                    playing: false,
                    speed_idx: 3,
                    following: true,
                })
                .add_systems(Update, keyboard_controls);
            app.update();
            let pb = app.world().resource::<Playback>();
            assert_eq!(pb.tick, 20.0, "{key:?}");
            assert!(pb.following, "{key:?}");
            assert!(!pb.playing, "{key:?}");
            assert_eq!(pb.speed_idx, 3, "{key:?}");
            // Read-only live analysis seats retain their rewind controls.
            app.world_mut()
                .resource_mut::<crate::seat::SeatRes>()
                .read_only = true;
            app.world_mut()
                .resource_mut::<ButtonInput<KeyCode>>()
                .reset(key);
            app.world_mut()
                .resource_mut::<ButtonInput<KeyCode>>()
                .press(KeyCode::Home);
            app.update();
            assert_eq!(app.world().resource::<Playback>().tick, 1.0);
        }
    }

    #[test]
    fn local_motion_advances_between_views_and_keeps_up_with_fast_forward() {
        let mut app = App::new();
        app.insert_resource(Time::<()>::default())
            .insert_resource(ReplayRes::default())
            .init_resource::<LocalTickFraction>()
            .insert_resource(Playback {
                tick: 0.0,
                playing: false,
                speed_idx: DEFAULT_SPEED,
                following: true,
            })
            .add_systems(Update, advance);
        let mut clock = 40.0_f64;
        // A resumed shift, learning and standard pace at 60 fps, fast
        // forward at 30 fps, pause, then normal pace after a missed frame.
        for (rate, frames, dt) in [
            (0., 1, 0.),
            (10., 60, 1. / 60.),
            (30., 60, 1. / 60.),
            (360., 30, 1. / 30.),
            (0., 6, 1. / 60.),
            (10., 1, 0.22),
        ] {
            for _ in 0..frames {
                clock += rate * dt;
                let tick = clock.floor() as u64;
                let world = app.world_mut();
                let mut replay = world.resource_mut::<ReplayRes>();
                if replay.frames.is_empty() || replay.last_tick() < tick as f32 {
                    replay.push_frame(Frame {
                        tick,
                        agents: vec![crate::replay::AgentFrame {
                            x: Some(tick as f32),
                            y: Some(0.0),
                            ..default()
                        }],
                        ..default()
                    });
                }
                world
                    .resource_mut::<Time>()
                    .advance_by(std::time::Duration::from_secs_f64(dt));
                world.resource_mut::<LocalTickFraction>().0 = clock.fract() as f32;
                app.update();
                let drawn = app.world().resource::<Playback>().tick;
                let xy = app
                    .world()
                    .resource::<ReplayRes>()
                    .agent_position(0, drawn)
                    .unwrap();
                assert!((xy.x - (clock as f32 - 1.).max(40.)).abs() < 0.0001);
                assert!(drawn <= tick as f32);
            }
        }
        let mut replay = app.world_mut().resource_mut::<ReplayRes>();
        replay.episode.outcome = Some("win".into());
        let last = replay.last_tick();
        app.update();
        assert_eq!(app.world().resource::<Playback>().tick, last);
    }

    #[test]
    fn follow_keeps_a_frame_of_lead_and_snaps_when_far() {
        let mut r = Replay::default();
        for t in [10, 12, 14] {
            r.push_frame(Frame {
                tick: t,
                ..default()
            });
        }
        r.episode.tick_rate = Some(60.0);
        let (target, rate) = follow_target(&r);
        assert_eq!(target, 10.0);
        assert_eq!(rate, 60.0);
        // Close: move at about the sim rate, never past the target.
        let next = follow_step(9.5, target, rate, 1.0 / 60.0);
        assert!(next > 9.5 && next <= 10.0);
        // Far behind: jump.
        assert_eq!(follow_step(-500.0, target, rate, 1.0 / 60.0), 10.0);
        // Ahead of the target (a gap in the stream): hold.
        assert_eq!(follow_step(11.0, target, rate, 1.0 / 60.0), 11.0);
    }
}
