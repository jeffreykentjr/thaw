//! thaw-viewer: plays back a Thaw episode, recorded or live.
//!
//! Native usage:
//!   thaw-viewer [--replay PATH | --frames REC.thawrec | --live ws://HOST:PORT]
//!               [--sidecar PATH] [--at-tick N] [--paused]
//!               [--layers fog,messages,...] [--focus K]
//!               [--markers readouts,world,...] [--jump N]
//!               [--compare B.thawrec [--compare-curve NAME]]
//!               [--screenshot OUT.png [--wait-frames N]] [--classic]
//!               [--camera full|follow|scene|ego] [--zoom Z] [--follow K]
//!
//! `--camera follow` starts in the follow and zoom mode (`camera.rs`): the
//! focused scientist, or the action with the team focused, at `--zoom`
//! times the full map's zoom (2 by default). `--follow K` is `--camera
//! follow --focus K`. Z switches between the full map and following.
//! `--camera scene` is an optional closer, lower-angle composition preset
//! for art review and human preview. It keeps seat fog and 2D controls
//! registered to the same ground projection as the 3D scene.
//! `--camera ego` is the first-person camera (`ego.rs`): a perspective view
//! from the followed scientist's eye (`--follow K` or `--focus K`, the
//! seat's own scientist in seat mode, else scientist 0), with no
//! world-anchored 2D marks; `--world-only` also drops the HUD.
//!
//! The art theme is the default; `--classic` (`?classic=1` on the web)
//! draws the analysis look every screenshot before the art pass used, byte
//! for byte, for analysis figures and screenshot comparisons.
//!
//! `--markers` picks the timeline marker rows (and turns the marker layer
//! on), the first one being the category `[` and `]` jump in; `--jump N`
//! jumps N markers forward from `--at-tick` (negative: back), as N presses
//! of `]` would.
//!
//! `--compare B.thawrec` loads a second recording of the same map and turns
//! the comparison layer on (native only); a recording of another map is
//! refused. `--compare-curve` picks the curve the strip shows first
//! (coverage, ore, cryo, flora, thermal, power, biofilter).
//!
//! With `--frames X.thawrec`, `X.sidecar.jsonl` next to it is loaded when
//! present (a sidecar of another run is skipped with a warning); `--sidecar`
//! names one, and the viewer exits if it does not belong to the recording.
//!
//! `--seat ws://HOST:PORT/seat/<id>?token=T` (`?seat=...&token=T` on the
//! web) shows one scientist's seat instead (`seat/`, HS-4a): only what the
//! runner sends that seat, never the spectator stream, in the art theme with
//! the follow camera on the seat's scientist. `--seat-capture FILE` plays a
//! recorded session (a `seat_io.jsonl` or one server message per line) up
//! to `--at-tick` (or through the message `--at-seq`), for tests and
//! screenshots. Seat mode takes none of the
//! replay sources, the sidecar, the comparison or the layers. The seat's
//! controls (HS-4b: the action bar, click-to-move, waits, the queue and
//! the message composer) send each gesture as the model's tool call;
//! `--watch` (`?watch=1`) keeps the view read-only. A capture watches
//! unless `--seat-play` turns the controls on (it still sends nothing),
//! and `--seat-keys "M hover=3"` plays scripted steps, one a frame, for
//! screenshots.
//!
//! Without a source the bundled assets/sample_replay.json is shown. On the
//! web the page shows the bundled replay, or a live stream with
//! `?live=ws://HOST:PORT` in the URL; `?layers=`, `?focus=`, `?markers=`
//! `?jump=`, `?camera=`, `?zoom=` and `?follow=` work as the native flags
//! do.

mod adapter;
mod agents;
mod art;
mod asset_source;
mod audio;
mod camera;
#[cfg(any(target_arch = "wasm32", test))]
mod capture_globals;
mod compare;
mod derived;
#[cfg(not(target_arch = "wasm32"))]
mod devtools;
mod ego;
mod fauna;
mod fauna_close_view;
mod focus;
mod fx;
mod hud;
mod inspector;
mod intent;
mod live;
mod look;
mod map;
mod markers;
mod overlay_decisions;
mod overlay_fog;
mod overlay_messages;
mod palette;
mod pings;
mod playback;
mod render_tier;
mod replay;
mod seat;
mod sidecar;
mod timeline;
mod ui;
mod view;

use bevy::prelude::*;
use bevy::window::WindowResolution;

use focus::{Focus, Layers};
use live::{LiveFeed, ViewState};
use markers::MarkerState;
use replay::{Replay, ReplayRes};
use sidecar::{Sidecar, SidecarRes};

// Browser options come from the page URL; captures also have native flags.
#[derive(Debug, Default)]
#[cfg_attr(target_arch = "wasm32", allow(dead_code))]
struct Args {
    replay: Option<String>,
    frames: Option<String>,
    live: Option<String>,
    /// Controller-side rows for the recording (native only).
    sidecar: Option<String>,
    at_tick: Option<f32>,
    paused: bool,
    screenshot: Option<String>,
    /// Capture every HUD state into this directory and exit (`--ui-gallery`).
    ui_gallery: Option<String>,
    /// Native screenshot window size, as width by height.
    screenshot_size: Option<(u32, u32)>,
    /// Native-only directory containing replacement mesh/ and materials/ assets.
    asset_override: Option<String>,
    presentation_pack: Option<String>,
    wait_frames: u32,
    /// Camera shake and flash strength in a capture: off by default in a
    /// screenshot, full in a clip.
    fx_shake: Option<f32>,
    /// Layers on at start, as `--layers fog,messages`.
    layers: Layers,
    /// Scientist in focus at start.
    focus: Option<usize>,
    /// Marker rows picked at start, as `--markers readouts,world`.
    markers: Option<MarkerState>,
    /// Markers to jump over at start (negative: back).
    jump: i32,
    /// A second recording to compare with (native only).
    compare: Option<String>,
    /// The comparison curve shown first.
    compare_curve: Option<compare::Curve>,
    /// Measure frame times while playing at 480 ticks a second for this
    /// many seconds, print them and exit (native only).
    frame_stats: Option<f32>,
    /// The classic theme (`--classic`, `?classic=1`): the analysis look
    /// every screenshot before the art pass used. The art theme
    /// (`art/mod.rs`, docs/reboot/art_design.md) is the default (D9).
    classic: bool,
    /// Keep the previous flat art skin while comparing the new world.
    flat_art: bool,
    /// The camera mode at start (`--camera`, `?camera=`).
    camera: camera::CameraMode,
    /// The follow mode's zoom relative to the full map (`--zoom`).
    zoom: Option<f32>,
    /// Whether `--camera` or `--follow` chose the camera (seat mode follows
    /// by default).
    camera_set: bool,
    /// A seat route to show (`--seat`, `?seat=`), with its token.
    seat: Option<String>,
    token: Option<String>,
    /// A recorded seat session to show (native only).
    seat_capture: Option<String>,
    /// Explicit visible fauna selection for a reproducible native capture.
    fauna_close: Option<u32>,
    /// Cut the seat capture after the message with this seq.
    at_seq: Option<u64>,
    /// The seat's watching mode (`--watch`, `?watch=1`): nothing is sent.
    watch: bool,
    /// A capture with the controls on (`--seat-play`, native only): for
    /// demos and screenshots; a capture sends nothing either way.
    seat_play: bool,
    /// Scripted seat steps, one per frame (`--seat-keys "M hover=3"`).
    seat_keys: Vec<String>,
    /// Log visible controls for actual-input selfplay. Does not send commands.
    seat_ui_probe: bool,
    /// Raw RGBA frames of an ordinary-speed clip (native only, devtools.rs).
    clip: Option<String>,
    clip_seconds: f32,
    clip_fps: u32,
    clip_speed: Option<f32>,
    /// Rewrite this PNG after every hot reload (native only, devtools.rs).
    live_shot: Option<String>,
    /// Hide the HUD for a world-only capture (native only, devtools.rs).
    world_only: bool,
    /// Hide the ice-blue selection and move rings (`--no-idle-rings`).
    no_idle_rings: bool,
    /// Key and fill azimuth overrides (native only, devtools.rs).
    sun_azimuth: Option<f32>,
    fill_azimuth: Option<f32>,
    /// A fixed first-person eye (`--ego-at FX,FY,DEG`, native, ego.rs).
    ego_at: Option<ego::EgoAt>,
    /// The first-person void probe colors (`--ego-void-probe`, native).
    ego_void_probe: bool,
}

#[cfg(not(target_arch = "wasm32"))]
const USAGE: &str = "thaw-viewer [--replay PATH | --frames REC.thawrec | --live ws://HOST:PORT] \
                     [--sidecar PATH] [--at-tick N] [--paused] [--layers fog,messages,decisions,markers,compare] \
                     [--focus K] [--markers world,fauna,scientists,messages,decisions,readouts] \
                     [--jump N] [--compare B.thawrec [--compare-curve coverage|ore|cryo|flora|thermal|power|biofilter]] \
                     [--screenshot OUT.png [--wait-frames N] [--screenshot-size WxH]] [--ui-gallery DIR] \
                     [--clip OUT.rgba [--clip-seconds S] [--clip-fps F] [--clip-speed TICKS]] [--live-shot OUT.png] [--world-only] [--no-idle-rings] [--sun-azimuth DEG] [--fill-azimuth DEG] [--asset-override DIR] [--presentation-pack JSON] [--fx-shake S] [--frame-stats SECONDS] [--classic] \
                     [--camera full|follow|scene|ego] [--zoom Z] [--follow K] [--ego-at FX,FY,DEG[,LIFT[,PITCH]]] [--ego-void-probe] \
                     | --seat ws://HOST:PORT/seat/ID [--token T] [--watch] \
                     | --seat-capture FILE [--at-tick N] [--at-seq N] [--seat-play [--seat-keys STEPS]] [--fauna-close ID]";

#[cfg(not(target_arch = "wasm32"))]
fn parse_args() -> Args {
    let mut args = Args {
        wait_frames: 30,
        clip_seconds: 15.0,
        clip_fps: 30,
        ..default()
    };
    let mut it = std::env::args().skip(1);
    while let Some(arg) = it.next() {
        match arg.as_str() {
            "--replay" => args.replay = it.next(),
            "--frames" => args.frames = it.next(),
            "--live" => args.live = it.next(),
            "--sidecar" => args.sidecar = it.next(),
            "--at-tick" => args.at_tick = it.next().and_then(|v| v.parse().ok()),
            "--paused" => args.paused = true,
            "--classic" => args.classic = true,
            "--flat-art" => args.flat_art = true,
            // The art theme is the default; the old flag still parses.
            "--art" => args.classic = false,
            "--frame-stats" => args.frame_stats = it.next().and_then(|v| v.parse().ok()),
            "--screenshot" => args.screenshot = it.next(),
            "--fx-shake" => {
                args.fx_shake = Some(it.next().and_then(|v| v.parse().ok()).unwrap_or(1.0))
            }
            "--ui-gallery" => args.ui_gallery = it.next(),
            "--clip" => args.clip = it.next(),
            "--clip-seconds" => {
                args.clip_seconds = it.next().and_then(|v| v.parse().ok()).unwrap_or(15.0)
            }
            "--clip-fps" => args.clip_fps = it.next().and_then(|v| v.parse().ok()).unwrap_or(30),
            "--clip-speed" => args.clip_speed = it.next().and_then(|v| v.parse().ok()),
            "--live-shot" => args.live_shot = it.next(),
            "--world-only" => args.world_only = true,
            "--no-idle-rings" => args.no_idle_rings = true,
            "--sun-azimuth" => args.sun_azimuth = it.next().and_then(|v| v.parse().ok()),
            "--fill-azimuth" => args.fill_azimuth = it.next().and_then(|v| v.parse().ok()),
            "--ego-at" => {
                args.ego_at = Some(
                    ego::EgoAt::parse(&it.next().unwrap_or_default()).unwrap_or_else(|e| {
                        eprintln!("{e}\n{USAGE}");
                        std::process::exit(2);
                    }),
                );
            }
            "--ego-void-probe" => args.ego_void_probe = true,
            "--presentation-pack" => {
                args.presentation_pack =
                    Some(it.next().expect("--presentation-pack takes a JSON file"));
            }
            "--asset-override" => {
                args.asset_override = Some(it.next().unwrap_or_else(|| {
                    eprintln!("--asset-override takes a directory\n{USAGE}");
                    std::process::exit(2);
                }));
            }
            "--screenshot-size" => {
                let value = it.next().unwrap_or_default();
                let size = value
                    .split_once('x')
                    .and_then(|(w, h)| Some((w.parse::<u32>().ok()?, h.parse::<u32>().ok()?)));
                args.screenshot_size = Some(
                    size.filter(|(w, h)| *w >= 640 && *h >= 480)
                        .unwrap_or_else(|| {
                            eprintln!("--screenshot-size takes WxH, at least 640x480\n{USAGE}");
                            std::process::exit(2);
                        }),
                );
            }
            "--wait-frames" => {
                args.wait_frames = it.next().and_then(|v| v.parse().ok()).unwrap_or(30)
            }
            "--layers" => {
                let list = it.next().unwrap_or_default();
                args.layers = Layers::parse(&list).unwrap_or_else(|e| {
                    eprintln!("{e}\n{USAGE}");
                    std::process::exit(2);
                });
            }
            "--focus" => {
                args.focus = Some(it.next().and_then(|v| v.parse().ok()).unwrap_or_else(|| {
                    eprintln!("--focus takes a scientist index\n{USAGE}");
                    std::process::exit(2);
                }))
            }
            "--markers" => {
                let list = it.next().unwrap_or_default();
                args.markers = Some(MarkerState::parse(&list).unwrap_or_else(|e| {
                    eprintln!("{e}\n{USAGE}");
                    std::process::exit(2);
                }));
            }
            "--jump" => {
                args.jump = it.next().and_then(|v| v.parse().ok()).unwrap_or_else(|| {
                    eprintln!("--jump takes a marker count\n{USAGE}");
                    std::process::exit(2);
                })
            }
            "--compare" => args.compare = it.next(),
            "--seat" => args.seat = it.next(),
            "--token" => args.token = it.next(),
            "--seat-capture" => args.seat_capture = it.next(),
            "--fauna-close" => args.fauna_close = it.next().and_then(|v| v.parse().ok()),
            "--at-seq" => args.at_seq = it.next().and_then(|v| v.parse().ok()),
            "--watch" => args.watch = true,
            "--seat-play" => args.seat_play = true,
            "--seat-ui-probe" => args.seat_ui_probe = true,
            "--seat-keys" => {
                args.seat_keys = it
                    .next()
                    .unwrap_or_default()
                    .split_whitespace()
                    .map(String::from)
                    .collect()
            }
            "--camera" => {
                let name = it.next().unwrap_or_default();
                args.camera = camera::CameraMode::parse(&name).unwrap_or_else(|e| {
                    eprintln!("{e}\n{USAGE}");
                    std::process::exit(2);
                });
                args.camera_set = true;
            }
            "--zoom" => {
                args.zoom = Some(it.next().and_then(|v| v.parse().ok()).unwrap_or_else(|| {
                    eprintln!("--zoom takes a number\n{USAGE}");
                    std::process::exit(2);
                }))
            }
            "--follow" => {
                args.focus = Some(it.next().and_then(|v| v.parse().ok()).unwrap_or_else(|| {
                    eprintln!("--follow takes a scientist index\n{USAGE}");
                    std::process::exit(2);
                }));
                if !matches!(
                    args.camera,
                    camera::CameraMode::Scene | camera::CameraMode::Ego
                ) {
                    args.camera = camera::CameraMode::Follow;
                }
                args.camera_set = true;
            }
            "--compare-curve" => {
                let name = it.next().unwrap_or_default();
                args.compare_curve = Some(compare::Curve::parse(&name).unwrap_or_else(|e| {
                    eprintln!("{e}\n{USAGE}");
                    std::process::exit(2);
                }));
            }
            "-h" | "--help" => {
                println!("{USAGE}");
                std::process::exit(0);
            }
            other => {
                eprintln!("unknown argument: {other}\n{USAGE}");
                std::process::exit(2);
            }
        }
    }
    args
}

#[cfg(target_arch = "wasm32")]
fn parse_args() -> Args {
    parse_web_args(web_query_param)
}

#[cfg(any(target_arch = "wasm32", test))]
fn parse_web_args(mut query: impl FnMut(&str) -> Option<String>) -> Args {
    let at_tick = query("at_tick").map(|value| {
        let tick = value.parse::<f32>().expect("at_tick must be a number");
        assert!(
            tick.is_finite() && tick >= 0.0,
            "at_tick must be finite and nonnegative"
        );
        tick
    });
    let mut args = Args {
        at_tick,
        live: query("live"),
        presentation_pack: query("pack"),
        wait_frames: 30,
        layers: query("layers")
            .and_then(|l| Layers::parse(&l).ok())
            .unwrap_or_default(),
        focus: query("focus").and_then(|k| k.parse().ok()),
        markers: query("markers").and_then(|m| MarkerState::parse(&m).ok()),
        jump: query("jump").and_then(|j| j.parse().ok()).unwrap_or(0),
        classic: query("classic").is_some_and(|v| v != "0")
            || query("art").is_some_and(|v| v == "0"),
        flat_art: query("flat").is_some_and(|v| v != "0"),
        seat: query("seat"),
        fauna_close: query("fauna").and_then(|v| v.parse().ok()),
        token: query("token"),
        seat_ui_probe: query("ui_probe").is_some_and(|v| v == "1"),
        watch: query("watch").is_some_and(|v| v != "0"),
        ..default()
    };
    let camera = query("camera").and_then(|c| camera::CameraMode::parse(&c).ok());
    args.camera_set = camera.is_some();
    args.camera = camera.unwrap_or_default();
    args.zoom = query("zoom").and_then(|z| z.parse().ok());
    if let Some(k) = query("follow").and_then(|k| k.parse().ok()) {
        args.focus = Some(k);
        if !matches!(
            args.camera,
            camera::CameraMode::Scene | camera::CameraMode::Ego
        ) {
            args.camera = camera::CameraMode::Follow;
        }
        args.camera_set = true;
    }
    args
}

#[cfg(test)]
mod web_args_tests {
    use super::*;

    fn query(values: &[(&str, &str)]) -> Args {
        parse_web_args(|name| {
            values
                .iter()
                .find_map(|(key, value)| (*key == name).then(|| (*value).to_owned()))
        })
    }

    #[test]
    fn browser_start_ticks_use_f32_and_refuse_malformed_values() {
        assert_eq!(query(&[]).at_tick, None);
        for (value, expected) in [
            ("0", 0.0),
            ("1200", 1200.0),
            ("20.5", 20.5),
            ("0.1", 0.1_f32),
            ("16777217", 16777216.0),
        ] {
            assert_eq!(query(&[("at_tick", value)]).at_tick, Some(expected));
        }
        for value in ["", "wrong", "NaN", "inf", "-inf", "-1", "1e100"] {
            assert!(std::panic::catch_unwind(|| query(&[("at_tick", value)])).is_err());
        }
    }

    fn start_playback(args: Args, live: bool) -> playback::Playback {
        let replay = Replay {
            live,
            frames: vec![
                replay::Frame {
                    tick: 10,
                    ..default()
                },
                replay::Frame {
                    tick: 30,
                    ..default()
                },
            ],
            ..default()
        };
        let mut app = App::new();
        app.add_plugins(bevy::state::app::StatesPlugin)
            .insert_state(ViewState::Ready)
            .insert_resource(ReplayRes(replay))
            .insert_resource(Time::<()>::default())
            .insert_resource(ButtonInput::<KeyCode>::default())
            .add_plugins(playback::PlaybackPlugin {
                start_tick: args.at_tick,
                autoplay: false,
            });
        app.update();
        app.world_mut()
            .remove_resource::<playback::Playback>()
            .unwrap()
    }

    #[test]
    fn browser_requests_reach_real_playback_with_fractional_ticks_and_clamping() {
        assert_eq!(start_playback(query(&[]), false).tick, 10.0);
        for (requested, expected) in [("0", 10.0), ("20.5", 20.5), ("40", 30.0)] {
            let playback = start_playback(query(&[("at_tick", requested)]), false);
            assert_eq!(playback.tick, expected);
            assert!(!playback.playing);
            assert!(!playback.following);
        }
    }

    #[test]
    fn browser_start_does_not_rewind_a_live_seat() {
        let playback = start_playback(
            query(&[("at_tick", "40"), ("seat", "ws://localhost/seat/0")]),
            true,
        );
        assert_eq!(playback.tick, 10.0);
        assert!(playback.following);
        assert!(!playback.playing);
    }

    #[test]
    fn browser_start_preserves_player_and_capture_options() {
        let args = query(&[
            ("at_tick", "20.5"),
            ("live", "ws://localhost/live"),
            ("seat", "ws://localhost/seat/0"),
            ("token", "public-test-token"),
            ("watch", "1"),
            ("ui_probe", "1"),
            ("pack", "{\"structure\":{}}"),
            ("layers", "fog,messages,decisions,markers,compare,analysis"),
            ("markers", "world,readouts"),
            ("focus", "2"),
            ("jump", "-2"),
            ("classic", "1"),
            ("flat", "1"),
            ("fauna", "17"),
            ("camera", "ego"),
            ("zoom", "1.7"),
            ("follow", "3"),
            ("frame_stats", "12"),
        ]);
        assert_eq!(args.at_tick, Some(20.5));
        assert_eq!(args.live.as_deref(), Some("ws://localhost/live"));
        assert_eq!(args.seat.as_deref(), Some("ws://localhost/seat/0"));
        assert_eq!(args.token.as_deref(), Some("public-test-token"));
        assert!(args.watch && args.seat_ui_probe && args.classic && args.flat_art);
        assert_eq!(
            args.presentation_pack.as_deref(),
            Some("{\"structure\":{}}")
        );
        assert_eq!(
            args.layers,
            Layers::parse("fog,messages,decisions,markers,compare,analysis").unwrap()
        );
        assert_eq!(
            args.markers,
            Some(MarkerState::parse("world,readouts").unwrap())
        );
        assert_eq!(args.focus, Some(3));
        assert_eq!(args.jump, -2);
        assert_eq!(args.fauna_close, Some(17));
        assert_eq!(args.camera, camera::CameraMode::Ego);
        assert!(args.camera_set);
        assert_eq!(args.zoom, Some(1.7));
        assert_eq!(args.wait_frames, 30);
        assert_eq!(args.frame_stats, None, "frame stats remains native-only");
        assert!(!args.paused);
    }

    #[test]
    fn browser_camera_and_boolean_defaults_stay_compatible() {
        for camera in ["full", "follow", "scene", "ego"] {
            let args = query(&[("camera", camera)]);
            assert_eq!(args.camera, camera::CameraMode::parse(camera).unwrap());
            assert!(args.camera_set);
            let followed = query(&[("camera", camera), ("follow", "3")]);
            assert_eq!(followed.focus, Some(3));
            assert_eq!(
                followed.camera,
                if matches!(camera, "scene" | "ego") {
                    camera::CameraMode::parse(camera).unwrap()
                } else {
                    camera::CameraMode::Follow
                }
            );
        }
        let args = query(&[
            ("watch", "0"),
            ("ui_probe", "2"),
            ("flat", "0"),
            ("classic", "0"),
        ]);
        assert!(!args.watch && !args.seat_ui_probe && !args.flat_art && !args.classic);
        assert!(query(&[("art", "0")]).classic);
        assert!(!query(&[]).camera_set);
    }
}

/// `?name=value` from the page URL.
#[cfg(target_arch = "wasm32")]
fn web_query_param(name: &str) -> Option<String> {
    let search = web_sys::window()?.location().search().ok()?;
    let params = web_sys::UrlSearchParams::new_with_str(&search).ok()?;
    params.get(name).filter(|v| !v.is_empty())
}

fn load_replay(args: &Args) -> Replay {
    if args.live.is_some() {
        return Replay {
            live: true,
            ..default()
        };
    }
    #[cfg(not(target_arch = "wasm32"))]
    {
        if let Some(path) = &args.frames {
            return read_recording(path);
        }
        if let Some(path) = &args.replay {
            let text =
                std::fs::read_to_string(path).unwrap_or_else(|e| panic!("cannot read {path}: {e}"));
            return Replay::from_json(&text).unwrap_or_else(|e| panic!("bad replay {path}: {e}"));
        }
    }
    Replay::from_json(replay::SAMPLE_REPLAY).expect("bundled sample replay parses")
}

/// A `.thawrec` file, streamed record by record into the model.
#[cfg(not(target_arch = "wasm32"))]
fn read_recording(path: &str) -> Replay {
    let file = std::fs::File::open(path).unwrap_or_else(|e| panic!("cannot read {path}: {e}"));
    adapter::replay_from_reader(std::io::BufReader::with_capacity(1 << 16, file))
        .unwrap_or_else(|e| panic!("bad recording {path}: {e}"))
}

/// The sidecar for a recording: `--sidecar PATH`, which must belong to it,
/// else `X.sidecar.jsonl` next to `--frames X.thawrec` when present, which
/// is skipped with a warning when it belongs to another run.
#[cfg(not(target_arch = "wasm32"))]
fn load_sidecar(args: &Args, replay: &Replay) -> Option<Sidecar> {
    use std::path::Path;
    if let Some(path) = &args.sidecar {
        return match sidecar::load(Path::new(path), &replay.episode) {
            Ok(s) => {
                eprintln!("{}", s.summary());
                Some(s)
            }
            Err(e) => {
                eprintln!("refusing sidecar: {e}");
                std::process::exit(2);
            }
        };
    }
    let path = sidecar::path_for(Path::new(args.frames.as_ref()?));
    if !path.is_file() {
        return None;
    }
    match sidecar::load(&path, &replay.episode) {
        Ok(s) => {
            eprintln!("{}", s.summary());
            Some(s)
        }
        Err(e) => {
            eprintln!("skipping sidecar: {e}");
            None
        }
    }
}

#[cfg(target_arch = "wasm32")]
fn load_sidecar(_args: &Args, _replay: &Replay) -> Option<Sidecar> {
    None
}

/// The second recording for `--compare`, which must show the same map.
#[cfg(not(target_arch = "wasm32"))]
fn load_compare(args: &Args, replay: &Replay) -> Option<compare::Compare> {
    let path = args.compare.as_ref()?;
    let b = read_recording(path);
    match compare::Compare::new(replay, b) {
        Ok(mut c) => {
            eprintln!("comparing with {path} ({})", c.name);
            // Two runs of one config differ by controller: name them by
            // their files.
            let stem = |p: &str| {
                std::path::Path::new(p)
                    .file_stem()
                    .map(|s| s.to_string_lossy().into_owned())
            };
            if let (Some(a), Some(b)) = (args.frames.as_deref().and_then(stem), stem(path)) {
                c.a_name = a;
                c.name = b;
            }
            Some(c)
        }
        Err(e) => {
            eprintln!("refusing to compare with {path}: {e}");
            std::process::exit(2);
        }
    }
}

#[cfg(target_arch = "wasm32")]
fn load_compare(_args: &Args, _replay: &Replay) -> Option<compare::Compare> {
    None
}

/// The seat to show, from `--seat` (with `--token`) or `--seat-capture`,
/// or `?seat=` and `?token=` on the web. Seat mode takes none of the
/// spectator sources, the sidecar, the comparison or the layers, and
/// starts on the follow camera unless the camera was chosen.
fn seat_source(args: &mut Args) -> Option<seat::SeatSource> {
    if args.seat.is_none() && args.seat_capture.is_none() {
        return None;
    }
    let spectator = args.live.is_some()
        || args.frames.is_some()
        || args.replay.is_some()
        || args.sidecar.is_some()
        || args.compare.is_some()
        || args.markers.is_some()
        || args.layers != Layers::default();
    if spectator || (args.seat.is_some() && args.seat_capture.is_some()) {
        let message = "seat mode shows only the seat: it takes no --live, --frames, \
                       --replay, --sidecar, --compare, --markers or --layers, and one of \
                       --seat and --seat-capture";
        #[cfg(not(target_arch = "wasm32"))]
        {
            eprintln!("{message}");
            std::process::exit(2);
        }
        #[cfg(target_arch = "wasm32")]
        {
            web_sys::console::error_1(&message.into());
            return None;
        }
    }
    if !args.camera_set {
        args.camera = camera::CameraMode::Scene;
        args.zoom.get_or_insert(camera::SEAT_ZOOM);
    }
    if let Some(url) = &args.seat {
        let url = match &args.token {
            Some(token) if !url.contains("token=") => {
                let sep = if url.contains('?') { '&' } else { '?' };
                format!("{url}{sep}token={token}")
            }
            _ => url.clone(),
        };
        return Some(seat::SeatSource::Live(url));
    }
    #[cfg(not(target_arch = "wasm32"))]
    if let Some(path) = &args.seat_capture {
        let text =
            std::fs::read_to_string(path).unwrap_or_else(|e| panic!("cannot read {path}: {e}"));
        let messages = seat::link::parse_capture(&text)
            .unwrap_or_else(|e| panic!("bad seat capture {path}: {e}"));
        // Still images discard future knowledge. A motion clip needs the later
        // messages in its recording; SeatFrames applies them at their own tick.
        let cut = if args.clip.is_some() {
            None
        } else {
            args.at_tick.map(|t| t as u64)
        };
        let mut messages = seat::link::capture_until(messages, cut);
        if let Some(seq) = args.at_seq {
            messages.retain(|m| m.seq() <= seq);
        }
        // The playhead starts on the newest view the cut kept.
        if args.at_tick.is_none() {
            args.at_tick = Some(if args.clip.is_some() { 0.0 } else { f32::MAX });
        }
        let name = std::path::Path::new(path)
            .file_name()
            .map(|n| n.to_string_lossy().into_owned())
            .unwrap_or_else(|| path.clone());
        return Some(seat::SeatSource::Capture { name, messages });
    }
    None
}

fn main() {
    asset_source::init();
    let mut args = parse_args();
    // Picking marker rows or a jump turns the marker layer on.
    if args.markers.is_some() || args.jump != 0 {
        args.layers.markers = true;
    }
    // A second recording turns the comparison layer on.
    if args.compare.is_some() {
        args.layers.compare = true;
    }
    let explicit_zoom = args.zoom.is_some();
    let seat = seat_source(&mut args);
    let (replay, sidecar, second) = if seat.is_some() {
        (Replay::default(), None, None)
    } else {
        let replay = load_replay(&args);
        let sidecar = load_sidecar(&args, &replay);
        let second = load_compare(&args, &replay);
        (replay, sidecar, second)
    };
    let title = match (&seat, &args.live, replay.episode.config.as_str()) {
        (Some(seat::SeatSource::Live(url)), _, _) => {
            format!("Thaw seat: {}", seat::link::shown_url(url))
        }
        (Some(seat::SeatSource::Capture { name, .. }), _, _) => format!("Thaw seat: {name}"),
        (None, Some(url), _) => format!("Thaw live: {url}"),
        (None, None, config) => format!("Thaw replay: {config}"),
    };
    // A screenshot or UI gallery of a replay holds still so it shows
    // exactly --at-tick. A live view always follows the stream.
    let autoplay = !args.paused && args.screenshot.is_none() && args.ui_gallery.is_none();

    // The theme is set before any view is built: the palette's color
    // functions read it.
    let theme = art::Theme::from_flag(!args.classic);
    palette::set_art(theme.is_art());
    palette::set_isometric(theme.is_art() && !args.flat_art);

    // The UI gallery opens at its first shot's size.
    let screenshot_size = args
        .screenshot_size
        .unwrap_or(if args.ui_gallery.is_some() {
            (1920, 1080)
        } else {
            (1440, 860)
        });
    let mut app = App::new();
    #[cfg(not(target_arch = "wasm32"))]
    if args.screenshot.is_some() || args.clip.is_some() || args.frame_stats.is_some() {
        app.insert_resource(capture::Resolution(screenshot_size))
            .add_systems(First, capture::keep_resolution);
    }
    // Named sources must exist before AssetPlugin builds the AssetServer.
    if args.presentation_pack.is_none() {
        art::presentation::install(
            art::presentation::parse(include_str!("../assets/presentation/default.json"))
                .expect("bundled presentation pack"),
        );
    }
    if let Some(source) = &args.presentation_pack {
        #[cfg(not(target_arch = "wasm32"))]
        let (text, parent) = (
            std::fs::read_to_string(source).expect("read presentation pack"),
            std::path::Path::new(source)
                .canonicalize()
                .expect("locate presentation pack")
                .parent()
                .unwrap_or(std::path::Path::new("."))
                .to_path_buf(),
        );
        #[cfg(target_arch = "wasm32")]
        let (text, parent) = (source.clone(), std::path::PathBuf::new());
        let pack = art::presentation::parse(&text)
            .unwrap_or_else(|error| panic!("invalid presentation pack: {error}"));
        let root = parent.join(&pack.root).to_string_lossy().into_owned();
        app.register_asset_source(
            "pack",
            bevy::asset::io::AssetSourceBuilder::platform_default(&root, None),
        );
        art::presentation::install(pack);
    }
    let mut camera_rig = camera::CameraRig::new(
        args.camera,
        args.zoom
            .unwrap_or(if args.camera == camera::CameraMode::Scene {
                camera::SCENE_ZOOM
            } else {
                camera::FOLLOW_ZOOM
            }),
        // A screenshot or UI gallery shows the camera's target, not a frame
        // of its easing, so it is the same on every run and every wait.
        args.screenshot.is_some() || args.ui_gallery.is_some(),
    );
    camera_rig.seat_auto_zoom = seat.is_some() && !args.camera_set && !explicit_zoom;
    app.insert_resource(ClearColor(palette::BACKGROUND))
        .insert_resource(ReplayRes(replay))
        .insert_resource(SidecarRes(sidecar))
        .insert_resource(compare::CompareRes(second))
        .insert_resource(theme)
        .insert_resource(camera_rig)
        .add_plugins(
            DefaultPlugins
                .set(WindowPlugin {
                    primary_window: Some(Window {
                        title,
                        resolution: WindowResolution::new(screenshot_size.0, screenshot_size.1),
                        canvas: Some("#thaw-canvas".into()),
                        fit_canvas_to_parent: true,
                        prevent_default_event_handling: true,
                        ..default()
                    }),
                    ..default()
                })
                .set(asset_source::asset_plugin(
                    args.screenshot.is_some() || args.clip.is_some(),
                ))
                .set(bevy::render::RenderPlugin {
                    // In first person things come into view mid-capture (the
                    // hand, a teammate's cargo), and a pipeline compiled in
                    // the background could leave one out of its first frame
                    // in some runs. A first-person capture waits for it.
                    synchronous_pipeline_compilation: (args.screenshot.is_some()
                        || args.clip.is_some())
                        && args.camera.is_ego(),
                    ..default()
                }),
        )
        .init_state::<ViewState>()
        .add_plugins(ui::UiPlugin {
            title: seat.is_none()
                && args.screenshot.is_none()
                && args.ui_gallery.is_none()
                && args.clip.is_none()
                && args.live_shot.is_none()
                && args.frame_stats.is_none(),
            gallery: args.ui_gallery.clone(),
            motion: if args.clip.is_some() {
                ui::clock::Motion::Clip
            } else if args.screenshot.is_some()
                || args.ui_gallery.is_some()
                || args.live_shot.is_some()
            {
                ui::clock::Motion::Still
            } else {
                ui::clock::Motion::Live
            },
        });

    // Keep the authored world self-contained in native releases and the
    // browser, just like the replay and icon bundle. Bevy's file source is
    // relative to the executable and would miss assets in a shared target.
    let override_root = args.asset_override.as_deref().map(std::path::Path::new);
    #[cfg(not(target_arch = "wasm32"))]
    if let Some(root) = override_root
        && !root.is_dir()
    {
        eprintln!("art override directory does not exist: {}", root.display());
        std::process::exit(2);
    }
    let override_count = asset_source::register_art(&mut app, override_root);
    #[cfg(not(target_arch = "wasm32"))]
    if override_root.is_some() && override_count == 0 {
        eprintln!("art override directory has no recognized mesh/ or materials/ assets");
        std::process::exit(2);
    }
    #[cfg(target_arch = "wasm32")]
    let _ = override_count;

    app.insert_resource(seat::controls::UiProbe(args.seat_ui_probe));
    if let Some(source) = seat {
        // Seat mode: the world, the scientists, the fauna and the art, fed
        // from the seat's messages; none of the spectator layers.
        // A capture watches unless --seat-play asks for the controls.
        let watch = match &source {
            seat::SeatSource::Live(_) => args.watch,
            seat::SeatSource::Capture { .. } => args.watch || !args.seat_play,
        };
        app.add_plugins((
            view::ViewPlugin,
            map::MapPlugin,
            playback::PlaybackPlugin {
                start_tick: args.at_tick,
                autoplay,
            },
            agents::AgentsPlugin,
            fauna::FaunaPlugin,
            fauna_close_view::FaunaCloseViewPlugin {
                seat: true,
                selected_id: args.fauna_close,
            },
            art::ArtPlugin,
            seat::SeatPlugin::new(source, watch, args.seat_keys.clone()),
            audio::AudioPlugin { seat: true },
        ));
    } else {
        add_replay_plugins(&mut app, &args, autoplay);
    }

    app.insert_resource(fx::HideIdleRings(args.no_idle_rings));
    #[cfg(not(target_arch = "wasm32"))]
    {
        if let Some(at) = args.ego_at {
            app.insert_resource(at);
        }
        if args.ego_void_probe {
            app.add_plugins(ego::VoidProbePlugin);
        }
    }
    if let Some(url) = &args.live {
        app.insert_resource(LiveFeed::connect(url));
    }

    #[cfg(all(feature = "dev-brp", not(target_arch = "wasm32")))]
    app.add_plugins(bevy_brp_extras::BrpExtrasPlugin);
    #[cfg(not(target_arch = "wasm32"))]
    if args.ui_gallery.is_some() {
        // The gallery waits, as a screenshot does, until every pipeline is
        // compiled and every asset is in, so no shot misses the world.
        app.add_plugins(devtools::SettlePlugin { fixed_clock: false });
    }
    #[cfg(not(target_arch = "wasm32"))]
    if args.screenshot.is_some() || args.clip.is_some() || args.live_shot.is_some() {
        app.add_plugins((devtools::ActorScreenPlugin, devtools::UiRectsPlugin));
        if args.world_only {
            app.add_plugins(devtools::WorldOnlyPlugin);
        }
        if args.sun_azimuth.is_some() || args.fill_azimuth.is_some() {
            app.add_plugins(devtools::RigOverridePlugin(devtools::RigOverride {
                sun: args.sun_azimuth,
                fill: args.fill_azimuth,
            }));
        }
        app.add_plugins(devtools::SettlePlugin {
            fixed_clock: args.screenshot.is_some() || args.clip.is_some(),
        })
        .add_systems(
            PreUpdate,
            capture::suppress_input
                .after(bevy::input::InputSystems)
                .before(playback::StateWrite::Ingest)
                .before(bevy::ui::UiSystems::Focus),
        )
        .add_systems(PostStartup, capture::render_offscreen);
    }
    #[cfg(not(target_arch = "wasm32"))]
    if let Some(path) = args.clip.clone() {
        // A clip shows the shake and flash on big events, so motion review
        // sees the beat; --fx-shake 0 turns them off. Both are functions of
        // the replay tick, so a clip stays the same run to run.
        app.insert_resource(fx::FxSettings::capture(args.fx_shake.unwrap_or(1.0)));
        app.add_plugins(devtools::ClipPlugin(devtools::Clip {
            path,
            frames: (args.clip_seconds * args.clip_fps as f32).round() as u32,
            fps: args.clip_fps,
            speed: args.clip_speed,
            lead_in: args.wait_frames,
            start_tick: args.at_tick,
        }));
    } else if let Some(path) = args.live_shot.clone() {
        app.insert_resource(devtools::LiveShot::new(path))
            .add_plugins(devtools::LiveShotPlugin);
    }
    #[cfg(not(target_arch = "wasm32"))]
    if let Some(path) = args.screenshot.clone() {
        app.insert_resource(fx::FxSettings::capture(args.fx_shake.unwrap_or(0.0)));
        app.insert_resource(capture::Capture {
            path,
            wait_frames: args.wait_frames,
            taken: false,
            target: None,
        })
        .add_systems(
            Update,
            capture::take_screenshot.run_if(in_state(ViewState::Ready)),
        );
    }

    #[cfg(not(target_arch = "wasm32"))]
    if let Some(seconds) = args.frame_stats {
        // Offscreen, as a screenshot is: a hidden or occluded window may
        // never present, which would stall the loop being measured.
        app.add_plugins(bevy::render::diagnostic::RenderDiagnosticsPlugin);
        app.insert_resource(stats::FrameStats::new(seconds))
            .add_systems(PostStartup, capture::render_offscreen)
            .add_systems(First, stats::begin_work)
            .add_systems(Last, stats::end_work)
            .add_systems(Update, stats::measure.run_if(in_state(ViewState::Ready)));
    }

    #[cfg(target_arch = "wasm32")]
    {
        let values = web_sys::window()
            .and_then(|window| window.location().search().ok())
            .and_then(|search| web_sys::UrlSearchParams::new_with_str(&search).ok())
            .map(|params| {
                params
                    .get_all("capture_frame")
                    .iter()
                    .map(|value| value.as_string().expect("query values are strings"))
                    .collect::<Vec<_>>()
            })
            .unwrap_or_default();
        if capture_globals::register(&mut app, &values) {
            web_sys::console::info_1(&"thaw: paused capture shader frame 0".into());
        }
    }

    // A capture check that fails (the UI gallery's) exits nonzero.
    if app.run().is_error() {
        std::process::exit(1);
    }
}

/// The replay viewer's plugins: the world, every overlay layer, the HUD and
/// the timeline, fed from a replay file, a recording or the live spectator
/// stream.
fn add_replay_plugins(app: &mut App, args: &Args, autoplay: bool) {
    app.add_plugins((
        view::ViewPlugin,
        map::MapPlugin,
        playback::PlaybackPlugin {
            start_tick: args.at_tick,
            autoplay,
        },
        agents::AgentsPlugin,
        fauna::FaunaPlugin,
        overlay_fog::FogPlugin,
        overlay_decisions::DecisionsPlugin,
        inspector::InspectorPlugin,
        overlay_messages::MessagesPlugin,
        hud::HudPlugin,
        timeline::TimelinePlugin,
        focus::FocusPlugin {
            focus: args.focus.map(Focus::Scientist).unwrap_or_default(),
            layers: args.layers,
        },
        markers::MarkersPlugin {
            state: args.markers.clone().unwrap_or_default(),
            jump: args.jump,
        },
        compare::ComparePlugin {
            curve: args.compare_curve.unwrap_or(compare::Curve::Coverage),
        },
        art::ArtPlugin,
    ))
    .add_plugins(fauna_close_view::FaunaCloseViewPlugin {
        seat: false,
        selected_id: args.fauna_close,
    })
    .add_plugins(audio::AudioPlugin { seat: false })
    .add_systems(
        PreUpdate,
        (
            live::ingest,
            live::check_ready.run_if(in_state(ViewState::Waiting)),
        )
            .chain()
            .in_set(playback::StateWrite::Ingest),
    );
}

#[cfg(not(target_arch = "wasm32"))]
mod stats {
    //! --frame-stats SECONDS: play at 480 ticks a second from `--at-tick`
    //! (or the start), record every frame's wall time for SECONDS, print
    //! the mean, the 99th percentile and the worst, the load time and the
    //! resident memory, then exit. The art design's performance check
    //! (art_design.md section 5) reads these lines.

    use std::time::Instant;

    use bevy::prelude::*;

    use crate::playback::{PULSE_MAX_SPEED, Playback, SPEEDS};

    #[derive(Resource)]
    pub struct FrameStats {
        seconds: f32,
        started: Instant,
        ready_at: Option<Instant>,
        last: Option<Instant>,
        frames_ms: Vec<f32>,
        /// Main-world time per frame, First to Last: the CPU work the
        /// viewer does, which the display rate does not cap.
        work_ms: Vec<f32>,
        work_start: Option<Instant>,
        first_tick: f32,
    }

    impl FrameStats {
        pub fn new(seconds: f32) -> Self {
            FrameStats {
                seconds,
                started: Instant::now(),
                ready_at: None,
                last: None,
                frames_ms: Vec::new(),
                work_ms: Vec::new(),
                work_start: None,
                first_tick: 0.0,
            }
        }
    }

    /// Mean, 99th percentile and worst of `ms`.
    pub fn summary(ms: &[f32]) -> (f32, f32, f32) {
        if ms.is_empty() {
            return (0.0, 0.0, 0.0);
        }
        let mut sorted = ms.to_vec();
        sorted.sort_by(f32::total_cmp);
        let mean = sorted.iter().sum::<f32>() / sorted.len() as f32;
        let p99 = sorted[((sorted.len() as f32 * 0.99).ceil() as usize).min(sorted.len()) - 1];
        (mean, p99, *sorted.last().unwrap())
    }

    fn resident_mb() -> Option<f32> {
        let out = std::process::Command::new("ps")
            .args(["-o", "rss=", "-p", &std::process::id().to_string()])
            .output()
            .ok()?;
        let kb: f32 = String::from_utf8_lossy(&out.stdout).trim().parse().ok()?;
        Some(kb / 1024.0)
    }

    pub fn begin_work(mut stats: ResMut<FrameStats>) {
        stats.work_start = Some(Instant::now());
    }

    pub fn end_work(mut stats: ResMut<FrameStats>) {
        if stats.last.is_some()
            && let Some(start) = stats.work_start.take()
        {
            let ms = start.elapsed().as_secs_f32() * 1000.0;
            stats.work_ms.push(ms);
        }
    }

    pub fn measure(
        mut stats: ResMut<FrameStats>,
        mut pb: ResMut<Playback>,
        diagnostics: Res<bevy::diagnostic::DiagnosticsStore>,
        mut exit: MessageWriter<AppExit>,
    ) {
        let now = Instant::now();
        let Some(ready) = stats.ready_at else {
            stats.ready_at = Some(now);
            stats.first_tick = pb.tick;
            pb.speed_idx = SPEEDS
                .iter()
                .position(|s| *s == PULSE_MAX_SPEED)
                .unwrap_or(0);
            pb.playing = true;
            pb.following = false;
            return;
        };
        if let Some(last) = stats.last {
            let ms = (now - last).as_secs_f32() * 1000.0;
            stats.frames_ms.push(ms);
        }
        stats.last = Some(now);
        if (now - ready).as_secs_f32() >= stats.seconds || !pb.playing {
            let (mean, p99, worst) = summary(&stats.frames_ms);
            println!(
                "frame-stats: {} frames over ticks {:.0}..{:.0} at {} ticks/s: \
                 mean {mean:.2} ms, p99 {p99:.2} ms, worst {worst:.2} ms",
                stats.frames_ms.len(),
                stats.first_tick,
                pb.tick,
                pb.speed()
            );
            let (w_mean, w_p99, w_worst) = summary(&stats.work_ms);
            println!(
                "frame-stats: main-world work mean {w_mean:.2} ms, p99 {w_p99:.2} ms, \
                 worst {w_worst:.2} ms"
            );
            println!(
                "frame-stats: load {:.2} s, resident {:.0} MB",
                (ready - stats.started).as_secs_f32(),
                resident_mb().unwrap_or(f32::NAN)
            );
            for diagnostic in diagnostics.iter() {
                let path = diagnostic.path().as_str();
                if (path.contains("gpu") || path.contains("render"))
                    && let Some(value) = diagnostic.average()
                {
                    println!("frame-stats: {path} {value:.3}");
                }
            }
            exit.write(AppExit::Success);
        }
    }

    #[cfg(test)]
    mod tests {
        #[test]
        fn summary_takes_mean_p99_and_worst() {
            let ms: Vec<f32> = (1..=100).map(|v| v as f32).collect();
            let (mean, p99, worst) = super::summary(&ms);
            assert_eq!(mean, 50.5);
            assert_eq!(p99, 99.0);
            assert_eq!(worst, 100.0);
        }
    }
}

#[cfg(not(target_arch = "wasm32"))]
mod capture {
    //! --screenshot: render into an offscreen image at the requested size
    //! and save it a few frames after the views are built (for a live
    //! stream, after the first header and frame), then exit. Rendering
    //! offscreen makes the capture work when the window cannot be shown,
    //! for example on a locked screen, where a window capture is black.

    use bevy::asset::RenderAssetUsages;
    use bevy::camera::{ImageRenderTarget, RenderTarget};
    use bevy::input::mouse::MouseWheel;
    use bevy::prelude::*;
    use bevy::render::render_resource::{TextureFormat, TextureUsages};
    use bevy::render::view::screenshot::{Screenshot, ScreenshotCaptured, save_to_disk};
    use bevy::window::PrimaryWindow;

    use crate::playback::Playback;

    #[derive(Resource)]
    pub struct Capture {
        pub path: String,
        pub wait_frames: u32,
        pub taken: bool,
        pub target: Option<Handle<Image>>,
    }

    /// Fixed captures use the requested logical size even when a desktop
    /// clamps the visible window to leave space for its title bar or dock.
    #[derive(Resource)]
    pub struct Resolution(pub (u32, u32));

    pub fn keep_resolution(
        resolution: Res<Resolution>,
        mut window: Single<&mut Window, With<PrimaryWindow>>,
    ) {
        window.resolution.set_scale_factor_override(Some(1.0));
        window
            .resolution
            .set(resolution.0.0 as f32, resolution.0.1 as f32);
    }

    /// A fixed screenshot must not react to keys or pointer activity from
    /// another viewer window while the offscreen image waits to be captured.
    pub fn suppress_input(
        mut keys: ResMut<ButtonInput<KeyCode>>,
        mut mouse: ResMut<ButtonInput<MouseButton>>,
        mut wheel: ResMut<Messages<MouseWheel>>,
    ) {
        keys.reset_all();
        mouse.reset_all();
        wheel.clear();
    }

    /// Point the camera at an image of the window's logical size, so the
    /// layout matches what the window would show.
    #[allow(clippy::type_complexity)]
    pub fn render_offscreen(
        mut commands: Commands,
        capture: Option<ResMut<Capture>>,
        resolution: Option<Res<Resolution>>,
        mut images: ResMut<Assets<Image>>,
        window: Single<&Window, With<PrimaryWindow>>,
        cameras: Query<
            (Entity, Has<Camera2d>, Has<Camera3d>),
            Or<(With<Camera2d>, With<Camera3d>)>,
        >,
    ) {
        let (width, height) = resolution.map_or_else(
            || {
                (
                    window.resolution.width().round().max(1.0) as u32,
                    window.resolution.height().round().max(1.0) as u32,
                )
            },
            |resolution| resolution.0,
        );
        let mut image =
            Image::new_target_texture(width, height, TextureFormat::Rgba8UnormSrgb, None);
        image.texture_descriptor.usage |= TextureUsages::COPY_SRC;
        image.asset_usage = RenderAssetUsages::RENDER_WORLD;
        let handle = images.add(image);
        for (camera, is_2d, is_3d) in &cameras {
            if is_2d || (is_3d && crate::palette::isometric()) {
                commands
                    .entity(camera)
                    .insert(RenderTarget::Image(ImageRenderTarget {
                        handle: handle.clone(),
                        scale_factor: 1.0,
                    }));
                if is_2d {
                    commands.entity(camera).insert(IsDefaultUiCamera);
                }
            }
        }
        if let Some(mut capture) = capture {
            capture.target = Some(handle);
        }
    }

    /// Frames past `--wait-frames` to wait before refusing an incomplete view.
    const SETTLE_LIMIT: u32 = 1800;

    #[allow(clippy::too_many_arguments)]
    pub fn take_screenshot(
        mut commands: Commands,
        mut capture: ResMut<Capture>,
        playback: Option<Res<Playback>>,
        settle: Res<crate::devtools::Settle>,
        actors: Option<Res<crate::devtools::ActorScreen>>,
        rects: Option<Res<crate::devtools::UiRects>>,
        mut exit: MessageWriter<AppExit>,
        mut frames: Local<u32>,
        mut settled: Local<u32>,
    ) {
        if capture.taken {
            return;
        }
        // Until nothing is loading or compiling (devtools.rs), then
        // --wait-frames more on the capture's fixed clock, so the shot is
        // the same on every run however long loading took.
        *frames += 1;
        if !settle.settled() {
            *settled = 0;
            if *frames < capture.wait_frames + SETTLE_LIMIT {
                return;
            }
            capture.taken = true;
            eprintln!("capture: the requested view did not settle; no screenshot saved");
            exit.write(AppExit::error());
            return;
        } else {
            *settled += 1;
            if *settled < capture.wait_frames.max(1) {
                return;
            }
        }
        capture.taken = true;
        if let Some(playback) = playback {
            println!("capture tick: {}", playback.tick.round() as u64);
        }
        if let Some(actors) = actors {
            println!("{}", actors.lines());
        }
        if let Some(rects) = rects {
            println!("{}", rects.lines());
        }
        let shot = match &capture.target {
            Some(handle) => Screenshot::image(handle.clone()),
            None => Screenshot::primary_window(),
        };
        commands
            .spawn(shot)
            .observe(save_to_disk(capture.path.clone()))
            .observe(
                |_: On<ScreenshotCaptured>, mut exit: MessageWriter<AppExit>| {
                    exit.write(AppExit::Success);
                },
            );
    }

    #[cfg(test)]
    mod tests {
        use super::*;

        #[test]
        fn incomplete_capture_exits_with_error_without_requesting_a_screenshot() {
            let mut app = App::new();
            app.insert_resource(Capture {
                path: "never-captured.png".into(),
                wait_frames: 0,
                taken: false,
                target: None,
            })
            .init_resource::<crate::devtools::Settle>()
            .add_message::<AppExit>()
            .add_systems(Update, take_screenshot);
            for _ in 0..SETTLE_LIMIT - 1 {
                app.update();
                assert!(!app.world().resource::<Capture>().taken);
                assert!(app.should_exit().is_none());
            }
            app.update();
            assert_eq!(app.should_exit(), Some(AppExit::error()));
            assert!(app.world().resource::<Capture>().taken);
            let mut screenshots = app.world_mut().query::<&Screenshot>();
            assert_eq!(screenshots.iter(app.world()).count(), 0);
        }

        #[test]
        fn fixed_capture_keeps_requested_size_despite_desktop_clamping() {
            let mut app = App::new();
            app.insert_resource(Resolution((1920, 1080)))
                .add_systems(Update, keep_resolution);
            let window = app
                .world_mut()
                .spawn((Window::default(), PrimaryWindow))
                .id();
            for height in [1045, 900] {
                app.world_mut()
                    .get_mut::<Window>(window)
                    .unwrap()
                    .resolution
                    .set(1920.0, height as f32);
                app.update();
                let window = app.world().get::<Window>(window).unwrap();
                assert_eq!(window.resolution.width(), 1920.0);
                assert_eq!(window.resolution.height(), 1080.0);
            }
        }

        #[test]
        fn fixed_capture_discards_live_keyboard_and_mouse_input() {
            let mut app = App::new();
            app.init_resource::<ButtonInput<KeyCode>>()
                .init_resource::<ButtonInput<MouseButton>>()
                .init_resource::<Messages<MouseWheel>>()
                .add_systems(Update, suppress_input);
            app.world_mut()
                .resource_mut::<ButtonInput<KeyCode>>()
                .press(KeyCode::Space);
            app.world_mut()
                .resource_mut::<ButtonInput<MouseButton>>()
                .press(MouseButton::Left);
            app.update();
            assert!(
                !app.world()
                    .resource::<ButtonInput<KeyCode>>()
                    .pressed(KeyCode::Space)
            );
            assert!(
                !app.world()
                    .resource::<ButtonInput<MouseButton>>()
                    .pressed(MouseButton::Left)
            );
        }
    }
}
