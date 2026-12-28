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

// A release build on Windows opens no console window beside the game.
#![cfg_attr(all(windows, not(debug_assertions)), windows_subsystem = "windows")]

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
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
mod expedition;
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
mod startup_timing;
mod timeline;
mod ui;
mod view;
mod worldstate;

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
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    expedition: bool,
    #[cfg(not(target_arch = "wasm32"))]
    mute: bool,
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
    /// Display scale of a capture: 1.5 draws the interface half as large again.
    screenshot_scale: f32,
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
    /// many seconds, print them and exit. Browser runs opt in by query.
    frame_stats: Option<f32>,
    frame_stats_speed: Option<f32>,
    frame_stats_window: bool,
    /// Browser-only, finite initialization measurements; off by default.
    startup_timing: bool,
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

impl Args {
    fn interactive(&self) -> bool {
        self.screenshot.is_none()
            && self.ui_gallery.is_none()
            && self.clip.is_none()
            && self.live_shot.is_none()
            && self.frame_stats.is_none()
    }
}

#[cfg(not(target_arch = "wasm32"))]
const USAGE: &str = "thaw-viewer [--mute] [--replay PATH | --frames REC.thawrec | --live ws://HOST:PORT] \
                     [--sidecar PATH] [--at-tick N] [--paused] [--layers fog,messages,decisions,markers,compare] \
                     [--focus K] [--markers world,fauna,scientists,messages,decisions,readouts] \
                     [--jump N] [--compare B.thawrec [--compare-curve coverage|ore|cryo|flora|thermal|power|biofilter]] \
                     [--screenshot OUT.png [--wait-frames N] [--screenshot-size WxH]] [--ui-gallery DIR] \
                     [--clip OUT.rgba [--clip-seconds S] [--clip-fps F] [--clip-speed TICKS]] [--screenshot-scale F] [--live-shot OUT.png] [--world-only] [--no-idle-rings] [--sun-azimuth DEG] [--fill-azimuth DEG] [--asset-override DIR] [--presentation-pack JSON] [--fx-shake S] [--frame-stats SECONDS [--frame-stats-speed TICKS] [--frame-stats-window]] [--classic] \
                     [--camera full|follow|scene|ego] [--zoom Z] [--follow K] [--ego-at FX,FY,DEG[,LIFT[,PITCH]]] [--ego-void-probe] \
                     | --seat ws://HOST:PORT/seat/ID [--token T] [--watch] \
                     | --seat-capture FILE [--at-tick N] [--at-seq N] [--seat-play [--seat-keys STEPS]] [--fauna-close ID]";

#[cfg(not(target_arch = "wasm32"))]
fn parse_args() -> Args {
    let mut args = Args {
        wait_frames: 30,
        clip_seconds: 15.0,
        screenshot_scale: 1.0,
        clip_fps: 30,
        ..default()
    };
    let mut it = std::env::args().skip(1);
    while let Some(arg) = it.next() {
        match arg.as_str() {
            #[cfg(feature = "expedition")]
            "--expedition" => args.expedition = true,
            "--mute" => args.mute = true,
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
            "--frame-stats" => {
                args.frame_stats = Some(
                    it.next()
                        .and_then(|v| v.parse().ok())
                        .expect("frame-stats seconds required"),
                )
            }
            "--frame-stats-speed" => {
                args.frame_stats_speed = Some(
                    it.next()
                        .and_then(|v| v.parse().ok())
                        .expect("frame-stats speed required"),
                )
            }
            "--frame-stats-window" => args.frame_stats_window = true,
            "--screenshot" => args.screenshot = it.next(),
            "--fx-shake" => {
                args.fx_shake = Some(it.next().and_then(|v| v.parse().ok()).unwrap_or(1.0))
            }
            "--ui-gallery" => args.ui_gallery = it.next(),
            "--clip" => args.clip = it.next(),
            "--screenshot-scale" => {
                args.screenshot_scale = it
                    .next()
                    .and_then(|v| v.parse().ok())
                    .filter(|v| (0.5..=4.0).contains(v))
                    .unwrap_or_else(|| {
                        eprintln!("--screenshot-scale needs a number from 0.5 to 4");
                        std::process::exit(2);
                    })
            }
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
    let benchmark = query("benchmark").is_some_and(|v| v == "1");
    let at_tick = query("at_tick").map(|value| {
        let tick = value.parse::<f32>().expect("at_tick must be a number");
        assert!(
            tick.is_finite() && tick >= 0.0,
            "at_tick must be finite and nonnegative"
        );
        tick
    });
    assert!(
        !benchmark || at_tick.is_some(),
        "benchmark at_tick must be provided"
    );
    let mut args = Args {
        at_tick,
        frames: benchmark.then(|| "benchmark".into()),
        frame_stats: benchmark.then(|| {
            query("benchmark_seconds")
                .and_then(|v| v.parse().ok())
                .expect("positive benchmark seconds")
        }),
        frame_stats_speed: benchmark.then(|| {
            query("benchmark_speed")
                .and_then(|v| v.parse().ok())
                .unwrap_or(60.0)
        }),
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
        startup_timing: query("startup_timing").is_some_and(|v| v == "1"),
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

/// The presentation pack from `--presentation-pack` (a JSON file) or, on
/// the web, from `?pack=` (the JSON itself), with the directory its `root`
/// resolves against.
fn read_presentation_pack(source: &str) -> Result<(art::presentation::Pack, String), String> {
    #[cfg(not(target_arch = "wasm32"))]
    let (text, parent) = {
        let path = std::path::Path::new(source);
        let text =
            std::fs::read_to_string(path).map_err(|e| format!("cannot read {source}: {e}"))?;
        let parent = path
            .canonicalize()
            .map_err(|e| format!("cannot locate {source}: {e}"))?
            .parent()
            .unwrap_or(std::path::Path::new("."))
            .to_path_buf();
        (text, parent)
    };
    #[cfg(target_arch = "wasm32")]
    let (text, parent) = (source.to_owned(), std::path::PathBuf::new());
    presentation_pack_from_text(&text, &parent)
}

fn presentation_pack_from_text(
    text: &str,
    parent: &std::path::Path,
) -> Result<(art::presentation::Pack, String), String> {
    let pack = art::presentation::parse(text)?;
    let root = parent.join(&pack.root).to_string_lossy().into_owned();
    Ok((pack, root))
}

#[cfg(test)]
mod web_args_tests {
    use super::*;

    #[test]
    fn a_malformed_pack_is_an_error_not_a_panic() {
        let parent = std::path::Path::new("/packs");
        for text in ["", "{", "{\"structure\":{}}", "{\"version\":2}"] {
            assert!(
                presentation_pack_from_text(text, parent).is_err(),
                "{text:?}"
            );
        }
        let bundled = include_str!("../assets/presentation/default.json");
        let (pack, root) = presentation_pack_from_text(bundled, parent).unwrap();
        assert_eq!(root, parent.join(&pack.root).to_string_lossy());
    }

    fn query(values: &[(&str, &str)]) -> Args {
        parse_web_args(|name| {
            values
                .iter()
                .find_map(|(key, value)| (*key == name).then(|| (*value).to_owned()))
        })
    }

    #[test]
    fn benchmark_routes_bind_the_requested_playhead_and_existing_camera_fields() {
        for camera in ["full", "follow", "ego"] {
            let args = query(&[
                ("benchmark", "1"),
                ("benchmark_seconds", "12"),
                ("benchmark_speed", "60"),
                ("at_tick", "1200"),
                ("camera", camera),
                ("zoom", "1.7"),
            ]);
            assert_eq!(args.at_tick, Some(1200.0));
            assert_eq!(args.frame_stats, Some(12.0));
            assert_eq!(args.frame_stats_speed, Some(60.0));
            assert_eq!(
                args.camera,
                super::camera::CameraMode::parse(camera).unwrap()
            );
            assert!(args.camera_set);
            assert_eq!(args.zoom, Some(1.7));
        }
    }

    #[test]
    fn a_benchmark_route_cannot_silently_use_the_recordings_first_tick() {
        assert!(
            std::panic::catch_unwind(|| {
                query(&[("benchmark", "1"), ("benchmark_seconds", "12")])
            })
            .is_err()
        );
        assert_eq!(query(&[]).at_tick, None);
    }

    #[test]
    fn browser_start_ticks_use_f32_and_refuse_malformed_values() {
        assert_eq!(query(&[]).at_tick, None);
        for (value, expected) in [
            ("0", 0.0),
            ("1", 1.0),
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
    fn browser_startup_timing_is_exact_opt_in_without_changing_player_options() {
        for value in ["", "0", "true", "01", "2"] {
            assert!(!query(&[("startup_timing", value)]).startup_timing);
        }
        assert!(!query(&[]).startup_timing);
        let args = query(&[
            ("startup_timing", "1"),
            ("seat", "ws://localhost/seat/0"),
            ("token", "public-test-token"),
            ("ui_probe", "1"),
            ("camera", "ego"),
            ("follow", "3"),
        ]);
        assert!(args.startup_timing && args.seat_ui_probe);
        assert_eq!(args.seat.as_deref(), Some("ws://localhost/seat/0"));
        assert_eq!(args.token.as_deref(), Some("public-test-token"));
        assert_eq!(args.camera, camera::CameraMode::Ego);
        assert_eq!(args.focus, Some(3));
        assert_eq!(args.wait_frames, 30);
        assert_eq!(args.at_tick, None);
        assert_eq!(args.frame_stats, None);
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
    #[cfg(target_arch = "wasm32")]
    if args.frames.is_some() {
        let window = web_sys::window().expect("browser window");
        let value = js_sys::Reflect::get(&window, &"thawBenchmarkRecording".into())
            .expect("benchmark recording provided by harness");
        use wasm_bindgen::JsCast;
        assert!(
            value.is_instance_of::<js_sys::Uint8Array>(),
            "benchmark recording must be bytes"
        );
        let bytes = js_sys::Uint8Array::new(&value).to_vec();
        return adapter::replay_from_reader(bytes.as_slice()).expect("benchmark recording parses");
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
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    if std::env::args_os()
        .nth(1)
        .is_some_and(|arg| arg == "--check-expedition")
    {
        if let Err(error) = expedition::check() {
            eprintln!("{error}");
            std::process::exit(1);
        }
        return;
    }
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    if std::env::args_os()
        .nth(1)
        .is_some_and(|arg| arg == "--playtest-expedition")
    {
        if let Err(error) = expedition::playtest::main(std::env::args().skip(2)) {
            eprintln!("{error}");
            std::process::exit(1);
        }
        return;
    }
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
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let seat = if args.expedition || std::env::args_os().skip(1).all(|a| a == "--mute") {
        Some(seat::SeatSource::Expedition)
    } else {
        seat
    };
    let (replay, sidecar, second) = if seat.is_some() {
        (Replay::default(), None, None)
    } else {
        let replay = load_replay(&args);
        let sidecar = load_sidecar(&args, &replay);
        let second = load_compare(&args, &replay);
        (replay, sidecar, second)
    };
    let title = match (&seat, &args.live, replay.episode.config.as_str()) {
        #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
        (Some(seat::SeatSource::Expedition), _, _) => "Thaw".into(),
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
        app.insert_resource(capture::Resolution(screenshot_size, args.screenshot_scale))
            .add_systems(First, capture::keep_resolution);
    }
    // Named sources must exist before AssetPlugin builds the AssetServer.
    // A pack that cannot be read stops a native run. On the web, where it
    // comes from the `?pack=` parameter, the page logs it and falls back to
    // the bundled pack.
    let pack = match args
        .presentation_pack
        .as_deref()
        .map(read_presentation_pack)
    {
        Some(Ok(pack)) => Some(pack),
        None => None,
        Some(Err(error)) => {
            let message = format!("invalid presentation pack: {error}");
            #[cfg(not(target_arch = "wasm32"))]
            {
                eprintln!("{message}");
                std::process::exit(2);
            }
            #[cfg(target_arch = "wasm32")]
            {
                web_sys::console::error_1(&message.into());
                None
            }
        }
    };
    match pack {
        Some((pack, root)) => {
            app.register_asset_source(
                "pack",
                bevy::asset::io::AssetSourceBuilder::platform_default(&root, None),
            );
            art::presentation::install(pack);
            audio::configure_contact_samples(&root);
        }
        None => art::presentation::install(
            art::presentation::parse(include_str!("../assets/presentation/default.json"))
                .expect("bundled presentation pack"),
        ),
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
    let plugins = DefaultPlugins.build();
    // Keep local play from waking a worker for every hardware thread each
    // frame. Leave room for the renderer, audio and window compositor.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let plugins = if matches!(seat, Some(seat::SeatSource::Expedition)) {
        plugins.set(bevy::app::TaskPoolPlugin {
            task_pool_options: bevy::app::TaskPoolOptions {
                max_total_threads: 8,
                ..default()
            },
        })
    } else {
        plugins
    };
    // Run the real GPU renderer without needing a logged-in desktop on a build Mac.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    let plugins = if (args.expedition && args.screenshot.is_some())
        || ((args.clip.is_some() || args.screenshot.is_some())
            && std::env::var_os("THAW_HEADLESS_CAPTURE").is_some())
    {
        app.add_plugins(bevy::app::ScheduleRunnerPlugin::run_loop(
            std::time::Duration::from_millis(16),
        ));
        plugins.disable::<bevy::winit::WinitPlugin>()
    } else {
        plugins
    };
    app.insert_resource(ClearColor(palette::BACKGROUND))
        .insert_resource(ReplayRes(replay))
        .insert_resource(SidecarRes(sidecar))
        .insert_resource(compare::CompareRes(second))
        .insert_resource(theme)
        .insert_resource(camera_rig)
        .add_plugins(
            plugins
                // HUD actions fire on primary press, including drag tracks.
                // The shared pointer adapter owns Pressed for these controls.
                .disable::<bevy::ui_widgets::ButtonPlugin>()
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
                    // WARP shares memory with the CPU. Avoid compiling
                    // the whole first frame's pipelines in parallel there.
                    synchronous_pipeline_compilation: look::forced_warp()
                        || ((args.screenshot.is_some() || args.clip.is_some())
                            && args.camera.is_ego()),
                    ..default()
                }),
        )
        .init_state::<ViewState>()
        .add_plugins(ui::UiPlugin {
            title: seat.is_none() && args.interactive(),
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
            #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
            seat::SeatSource::Expedition => false,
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

    // Only an interactive expedition starts audible by default. Apply this
    // once so the player's choice survives pause, restart and mission changes.
    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    if app.world().contains_resource::<expedition::Expedition>()
        && args.interactive()
        && !args.mute
        && std::env::var_os("THAW_AUDIO").is_none()
    {
        expedition::sound::remember(&mut app);
    }
    #[cfg(not(target_arch = "wasm32"))]
    if args.mute {
        app.world_mut().resource_mut::<audio::AudioMix>().enabled = false;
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
            if let Ok(spec) = std::env::var("THAW_CAPTURE_DOLLY") {
                app.insert_resource(
                    serde_json::from_str::<camera::Dolly>(&spec)
                        .expect("THAW_CAPTURE_DOLLY requires ticks, eye, aim and fov"),
                );
            }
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
        capture::install(
            &mut app,
            capture::Capture {
                path,
                wait_frames: args.wait_frames,
                taken: false,
                target: None,
            },
        );
    }

    if let Some(seconds) = args.frame_stats {
        // Offscreen, as a screenshot is: a hidden or occluded window may
        // never present, which would stall the loop being measured.
        #[cfg(not(target_arch = "wasm32"))]
        {
            app.add_plugins(bevy::render::diagnostic::RenderDiagnosticsPlugin);
            if !args.frame_stats_window {
                app.add_systems(PostStartup, capture::render_offscreen);
            }
        }
        app.insert_resource(stats::FrameStats::new(seconds, args.frame_stats_speed))
            .add_systems(First, stats::begin_work)
            .add_systems(Last, stats::end_work)
            .add_systems(
                PostUpdate,
                stats::prepare_visible_meshes
                    .after(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate)
                    .before(bevy::camera::visibility::VisibilitySystems::CheckVisibility)
                    .run_if(in_state(ViewState::Ready)),
            )
            .add_systems(
                PostUpdate,
                stats::measure
                    .after(bevy::camera::visibility::VisibilitySystems::CheckVisibility)
                    .run_if(in_state(ViewState::Ready)),
            );
        if let Some(render_app) = app.get_sub_app_mut(bevy::render::RenderApp) {
            render_app.add_systems(bevy::render::ExtractSchedule, stats::report_pipelines);
        }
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

    startup_timing::install(&mut app, args.startup_timing);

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

mod stats {
    //! --frame-stats SECONDS: play at 480 ticks a second from `--at-tick`
    //! (or the start), record every frame's wall time for SECONDS, print
    //! the mean, the 99th percentile and the worst, the load time and the
    //! resident memory, then exit. The art design's performance check
    //! (art_design.md section 5) reads these lines.

    use bevy::platform::time::Instant;

    use bevy::prelude::*;

    use crate::playback::{PULSE_MAX_SPEED, Playback, SPEEDS};

    macro_rules! report {
        ($($args:tt)*) => {{
            #[cfg(not(target_arch = "wasm32"))]
            println!($($args)*);
            #[cfg(target_arch = "wasm32")]
            web_sys::console::info_1(&format!("thaw: {}", format!($($args)*)).into());
        }};
    }

    #[derive(Resource)]
    pub struct FrameStats {
        done: bool,
        warmed: bool,
        preparing_drawables: bool,
        pipelines_idle: bool,
        pending_pipeline: Option<String>,
        seconds: f32,
        speed: f32,
        started: Instant,
        ready_at: Option<Instant>,
        last: Option<Instant>,
        frames_ms: Vec<f64>,
        /// Main-world time per frame, First to Last: the CPU work the
        /// viewer does, which the display rate does not cap.
        work_ms: Vec<f64>,
        work_start: Option<Instant>,
        first_tick: f32,
        /// Process CPU seconds when measuring began.
        cpu_at_ready: Option<f32>,
        real_seconds: f64,
        virtual_seconds: f64,
        max_real_delta: f64,
        phase_start: f64,
        max_delta: f64,
    }

    impl FrameStats {
        pub fn new(seconds: f32, speed: Option<f32>) -> Self {
            assert!(
                seconds.is_finite() && seconds > 0.0,
                "frame-stats seconds must be finite and positive"
            );
            if let Some(speed) = speed {
                assert!(
                    speed.is_finite() && speed > 0.0 && SPEEDS.contains(&speed),
                    "frame-stats speed must be one of the playback speeds"
                );
            }
            FrameStats {
                done: false,
                warmed: false,
                preparing_drawables: true,
                pipelines_idle: false,
                pending_pipeline: None,
                seconds,
                speed: speed
                    .filter(|v| v.is_finite() && *v > 0.0)
                    .unwrap_or(PULSE_MAX_SPEED),
                started: Instant::now(),
                ready_at: None,
                last: None,
                frames_ms: Vec::new(),
                work_ms: Vec::new(),
                work_start: None,
                first_tick: 0.0,
                cpu_at_ready: None,
                real_seconds: 0.0,
                virtual_seconds: 0.0,
                max_real_delta: 0.0,
                phase_start: 0.0,
                max_delta: 0.0,
            }
        }

        /// Only statistics preparation may submit current visible drawables.
        /// Normal play has no statistics resource, and seats never opt in.
        pub fn prepares_drawables(&self) -> bool {
            self.preparing_drawables && !self.warmed && !self.done
        }
    }

    /// Identifies a culling override owned by statistics preparation.
    #[derive(Component)]
    pub(super) struct PreparedVisibility;

    /// Submit current inherited-visible meshes before playback can turn them
    /// into view. This preserves hidden ancestors and restores only overrides
    /// added here before the next full settling interval.
    #[allow(clippy::type_complexity)]
    pub(super) fn prepare_visible_meshes(
        stats: Option<Res<FrameStats>>,
        seat: Option<Res<crate::seat::SeatFrames>>,
        mut commands: Commands,
        meshes: Query<
            (
                Entity,
                &InheritedVisibility,
                Option<&bevy::camera::visibility::NoFrustumCulling>,
                Option<&PreparedVisibility>,
            ),
            With<Mesh3d>,
        >,
    ) {
        use bevy::camera::visibility::NoFrustumCulling;
        let preparing = seat.is_none() && stats.is_some_and(|stats| stats.prepares_drawables());
        for (entity, visibility, no_culling, owned) in &meshes {
            if preparing && visibility.get() {
                if no_culling.is_none() {
                    commands
                        .entity(entity)
                        .insert((NoFrustumCulling, PreparedVisibility));
                }
            } else if owned.is_some() {
                commands
                    .entity(entity)
                    .remove::<(NoFrustumCulling, PreparedVisibility)>();
            }
        }
    }

    /// Exact nearest rank, avoiding f32 multiplication and usize overflow.
    fn percentile_rank(count: usize, percent: usize) -> usize {
        assert!(count > 0 && (1..=100).contains(&percent));
        (count / 100) * percent + ((count % 100) * percent).div_ceil(100)
    }

    /// Mean, nearest-rank 99th percentile and worst of `ms`.
    pub fn summary(ms: &[f64]) -> (f64, f64, f64) {
        if ms.is_empty() {
            return (0.0, 0.0, 0.0);
        }
        let mut sorted = ms.to_vec();
        sorted.sort_by(f64::total_cmp);
        let mean = sorted.iter().sum::<f64>() / sorted.len() as f64;
        let p99 = sorted[percentile_rank(sorted.len(), 99) - 1];
        (mean, p99, *sorted.last().unwrap())
    }

    #[cfg(not(target_arch = "wasm32"))]
    fn resident_mb() -> Option<f32> {
        let out = std::process::Command::new("ps")
            .args(["-o", "rss=", "-p", &std::process::id().to_string()])
            .output()
            .ok()?;
        let kb: f32 = String::from_utf8_lossy(&out.stdout).trim().parse().ok()?;
        Some(kb / 1024.0)
    }

    /// User and system CPU seconds of this process, all threads (Linux).
    /// Unlike wall time it barely moves when other processes share the
    /// machine, so runs on a busy machine compare.
    #[cfg(target_arch = "wasm32")]
    fn resident_mb() -> Option<f32> {
        None
    }

    #[cfg(target_arch = "wasm32")]
    fn cpu_seconds() -> Option<f32> {
        None
    }

    #[cfg(not(target_arch = "wasm32"))]
    fn cpu_seconds() -> Option<f32> {
        let stat = std::fs::read_to_string("/proc/self/stat").ok()?;
        // Fields after the command name, which is in parentheses.
        let rest = &stat[stat.rfind(')')? + 2..];
        let fields: Vec<&str> = rest.split_whitespace().collect();
        let utime: f32 = fields.get(11)?.parse().ok()?;
        let stime: f32 = fields.get(12)?.parse().ok()?;
        // USER_HZ, 100 on Linux.
        Some((utime + stime) / 100.0)
    }

    pub fn begin_work(mut stats: ResMut<FrameStats>) {
        stats.work_start = Some(Instant::now());
    }

    pub fn end_work(mut stats: ResMut<FrameStats>) {
        if !stats.done
            && stats.last.is_some()
            && let Some(start) = stats.work_start.take()
        {
            let ms = start.elapsed().as_secs_f64() * 1000.0;
            stats.work_ms.push(ms);
        }
    }

    /// Match the same complete disabled descriptor and actual empty sparse
    /// queue as geometry and capture readiness. Every other shader still waits.
    fn pipeline_blocks_warmup(
        descriptor: &bevy::render::render_resource::PipelineDescriptor,
        storage_buffers_per_stage: u32,
        sparse_jobs_empty: Option<bool>,
    ) -> bool {
        crate::art::geometry::pipeline_blocks_readiness(
            descriptor,
            storage_buffers_per_stage,
            sparse_jobs_empty,
        )
    }

    /// Inspect actual states even when Bevy's waiting iterator omits an Err.
    /// Retryable shader availability keeps readiness false; terminal errors
    /// retain the descriptor and actual error in the failed run's log.
    fn pipeline_state_ready(
        state: &bevy::render::render_resource::CachedPipelineState,
        descriptor: &bevy::render::render_resource::PipelineDescriptor,
    ) -> bool {
        use bevy::render::render_resource::CachedPipelineState;
        use bevy::shader::ShaderCacheError;
        match state {
            CachedPipelineState::Ok(_) => true,
            CachedPipelineState::Queued | CachedPipelineState::Creating(_) => false,
            CachedPipelineState::Err(
                ShaderCacheError::ShaderNotLoaded(_)
                | ShaderCacheError::ShaderImportNotYetAvailable,
            ) => false,
            CachedPipelineState::Err(error) => panic!(
                "benchmark renderer pipeline failed: descriptor={descriptor:?}, error={error:?}"
            ),
        }
    }

    fn cached_pipeline_states_ready<'a>(
        states: impl IntoIterator<
            Item = (
                &'a bevy::render::render_resource::CachedPipelineState,
                &'a bevy::render::render_resource::PipelineDescriptor,
            ),
        >,
    ) -> bool {
        let mut ready = true;
        let mut any = false;
        for (state, descriptor) in states {
            any = true;
            ready &= pipeline_state_ready(state, descriptor);
        }
        ready && any
    }

    fn bounded_reason(reason: String) -> String {
        let mut characters = reason.chars();
        let mut bounded: String = characters.by_ref().take(4096).collect();
        if characters.next().is_some() {
            bounded.push_str(" [truncated]");
        }
        bounded
    }

    #[derive(bevy::ecs::system::SystemParam)]
    pub struct PipelineOwners<'w> {
        base: Option<Res<'w, bevy::pbr::SpecializedMaterialPipelineCache>>,
        prepass: Option<Res<'w, bevy::pbr::SpecializedPrepassMaterialPipelineCache>>,
        shadow: Option<Res<'w, bevy::pbr::SpecializedShadowMaterialPipelineCache>>,
    }

    impl PipelineOwners<'_> {
        fn matching(&self, index: usize) -> Vec<(Entity, &'static str)> {
            let mut owners = Vec::new();
            if let Some(base) = &self.base {
                for view in base.values() {
                    for (owner, id) in view.iter() {
                        if id.id() == index {
                            owners.push((owner.id(), "base"));
                        }
                    }
                }
            }
            if let Some(prepass) = &self.prepass {
                for view in prepass.values() {
                    for (owner, (_, id, _)) in view.iter() {
                        if id.id() == index {
                            owners.push((owner.id(), "prepass"));
                        }
                    }
                }
            }
            if let Some(shadow) = &self.shadow {
                for view in shadow.values() {
                    for (owner, (id, _, _)) in view.iter() {
                        if id.id() == index {
                            owners.push((owner.id(), "shadow"));
                        }
                    }
                }
            }
            owners.sort_unstable();
            owners.dedup();
            owners
        }
    }

    fn owner_reason(world: &World, owner: Entity, pass: &str) -> String {
        let mesh = world.get::<Mesh3d>(owner).map(|mesh| mesh.id());
        let path = mesh.and_then(|mesh| {
            world
                .get_resource::<AssetServer>()
                .and_then(|server| server.get_path(mesh))
        });
        let material = world.get::<MeshMaterial3d<StandardMaterial>>(owner);
        let name = world.get::<Name>(owner);
        let eye_zone = world.get::<crate::art::iso_eye_zone::EyeZone>(owner);
        let mut ancestry = Vec::new();
        let mut parent = world.get::<ChildOf>(owner).map(ChildOf::parent);
        for _ in 0..8 {
            let Some(entity) = parent else { break };
            ancestry.push((
                entity,
                world.get::<Name>(entity),
                world.get::<crate::art::iso_eye_zone::EyeZone>(entity),
            ));
            parent = world.get::<ChildOf>(entity).map(ChildOf::parent);
        }
        format!(
            "pass={pass} entity={owner:?} name={name:?} eye_zone={eye_zone:?} mesh={mesh:?} path={path:?} material={material:?} ancestors={ancestry:?}"
        )
    }

    pub fn report_pipelines(
        mut world: ResMut<bevy::render::MainWorld>,
        pipelines: Res<bevy::render::render_resource::PipelineCache>,
        device: Res<bevy::render::renderer::RenderDevice>,
        sparse_jobs: Option<Res<bevy::render::render_resource::SparseBufferUpdateJobs>>,
        owners: PipelineOwners,
    ) {
        if !world.contains_resource::<FrameStats>() {
            return;
        }
        let storage_limit = device.limits().max_storage_buffers_per_shader_stage;
        let mut disabled = 0;
        let mut pending = None;
        let idle = cached_pipeline_states_ready(pipelines.pipelines().enumerate().filter_map(
            |(index, pipeline)| {
                if pipeline_blocks_warmup(
                    &pipeline.descriptor,
                    storage_limit,
                    sparse_jobs.as_ref().map(|jobs| jobs.is_empty()),
                ) {
                    if pending.is_none()
                        && !matches!(
                            &pipeline.state,
                            bevy::render::render_resource::CachedPipelineState::Ok(_)
                        )
                    {
                        let matching = owners.matching(index);
                        let details: Vec<_> = matching
                            .iter()
                            .take(4)
                            .map(|(entity, pass)| owner_reason(&world, *entity, pass))
                            .collect();
                        // Keep state and owners ahead of the descriptor, whose
                        // verbose layout can otherwise consume the whole limit.
                        pending = Some(bounded_reason(format!(
                            "cache index={index}, state={:?}, owners={}/{}, descriptor={:?}",
                            pipeline.state,
                            details.join("; "),
                            matching.len(),
                            pipeline.descriptor
                        )));
                    }
                    Some((&pipeline.state, &pipeline.descriptor))
                } else {
                    disabled += 1;
                    None
                }
            },
        ));
        let mut stats = world.resource_mut::<FrameStats>();
        let was_idle = stats.pipelines_idle;
        stats.pipelines_idle = idle;
        stats.pending_pipeline = pending;
        if !was_idle && idle && disabled > 0 {
            report!(
                "frame-stats: unused sparse compute pipeline disabled: storage buffers per stage {storage_limit} < 3"
            );
        }
    }

    fn pending_asset_with_reason(
        server: &AssetServer,
        id: bevy::asset::UntypedAssetId,
        context: &str,
        reason: &mut Option<String>,
    ) -> bool {
        let Some((state, dependencies, recursive)) = server.get_load_states(id) else {
            return false;
        };
        assert!(
            !state.is_failed() && !recursive.is_failed(),
            "benchmark asset failed to load: {id:?}"
        );
        let pending = !state.is_loaded() || !recursive.is_loaded();
        if pending && reason.is_none() {
            *reason = Some(bounded_reason(format!(
                "{context}: id={id:?}, path={:?}, states={state:?}/{dependencies:?}/{recursive:?}",
                server.get_path(id),
            )));
        }
        pending
    }

    fn readiness_retained(
        warmed: bool,
        loading: bool,
        pipelines_idle: bool,
        asset_reason: Option<&str>,
        pipeline_reason: Option<&str>,
    ) -> bool {
        let ready = !loading && pipelines_idle;
        assert!(
            ready || !warmed,
            "benchmark scene lost readiness during measurement: loading={loading}, \
             pending_asset={asset_reason:?}, pipelines_idle={pipelines_idle}, \
             pending_pipeline={pipeline_reason:?}"
        );
        ready
    }

    #[allow(clippy::too_many_arguments)]
    pub fn measure(
        mut stats: ResMut<FrameStats>,
        mut pb: ResMut<Playback>,
        diagnostics: Res<bevy::diagnostic::DiagnosticsStore>,
        replay: Res<crate::replay::ReplayRes>,
        real: Res<Time<Real>>,
        virtual_clock: Res<Time<Virtual>>,
        server: Res<AssetServer>,
        roots: Query<&bevy::world_serialization::WorldAssetRoot>,
        materials: Res<Assets<StandardMaterial>>,
        thermal: Option<Res<Assets<crate::art::iso_thermal_material::ThermalTerrainMaterial>>>,
        windows: Query<&Window, With<bevy::window::PrimaryWindow>>,
        mut exit: MessageWriter<AppExit>,
    ) {
        if stats.done {
            return;
        }
        let now = Instant::now();
        let Some(ready) = stats.ready_at else {
            stats.ready_at = Some(now);
            pb.playing = false;
            return;
        };
        {
            use bevy::asset::VisitAssetDependencies;
            let mut asset_reason = None;
            let mut loading = roots.iter().any(|root| {
                pending_asset_with_reason(
                    &server,
                    root.id().into(),
                    "world root",
                    &mut asset_reason,
                )
            });
            for (_, material) in materials.iter() {
                material.visit_dependencies(&mut |id| {
                    loading |= pending_asset_with_reason(
                        &server,
                        id,
                        "standard material dependency",
                        &mut asset_reason,
                    );
                });
            }
            if let Some(thermal) = thermal {
                for (_, material) in thermal.iter() {
                    material.visit_dependencies(&mut |id| {
                        loading |= pending_asset_with_reason(
                            &server,
                            id,
                            "thermal material dependency",
                            &mut asset_reason,
                        );
                    });
                }
            }
            if stats.warmed && (loading || !stats.pipelines_idle) {
                report!(
                    "frame-stats: readiness lost at tick {:.6}, sample started at {:.6}",
                    pb.tick,
                    stats.first_tick
                );
            }
            if !readiness_retained(
                stats.warmed,
                loading,
                stats.pipelines_idle,
                asset_reason.as_deref(),
                stats.pending_pipeline.as_deref(),
            ) {
                stats.ready_at = Some(now);
                return;
            }
        }
        if !stats.warmed {
            if (now - ready).as_secs_f32() < 2.0 {
                return;
            }
            if stats.preparing_drawables {
                // Cargo scenes already exist on the suits. Draw their actual
                // material and shadow variants before timing, then give the
                // observed visibility another full settling interval.
                stats.preparing_drawables = false;
                // update_world still drew prepared cargo this frame. The next
                // restored Update must acknowledge the new settling interval.
                stats.ready_at = None;
                report!(
                    "frame-stats: drawable preparation complete; restoring observed visibility"
                );
                return;
            }
            let window = windows.single().expect("benchmark primary window");
            report!(
                "frame-stats: viewport {}x{}",
                window.resolution.physical_width(),
                window.resolution.physical_height()
            );
            stats.warmed = true;
            stats.ready_at = Some(now);
            stats.last = Some(now);
            stats.cpu_at_ready = cpu_seconds();
            stats.first_tick = pb.tick;
            stats.phase_start =
                (now - real.last_update().expect("benchmark real clock")).as_secs_f64();
            stats.max_delta = virtual_clock.max_delta().as_secs_f64();
            report!(
                "frame-stats: scene {} seed {:?}, {} scientists, {} recording frames",
                replay.episode.config,
                replay.episode.seed,
                replay.episode.agent_count,
                replay.frames.len()
            );
            pb.speed_idx = SPEEDS.iter().position(|s| *s == stats.speed).unwrap_or(0);
            pb.playing = true;
            pb.following = false;
            return;
        }
        assert!(
            !virtual_clock.is_paused()
                && virtual_clock.relative_speed_f64() == 1.0
                && virtual_clock.max_delta().as_secs_f64() == stats.max_delta,
            "benchmark playback clock changed during measurement"
        );
        if let Some(last) = stats.last {
            let ms = (now - last).as_secs_f64() * 1000.0;
            stats.frames_ms.push(ms);
            stats.real_seconds += real.delta_secs_f64();
            stats.virtual_seconds += virtual_clock.delta_secs_f64();
            stats.max_real_delta = stats.max_real_delta.max(real.delta_secs_f64());
        }
        stats.last = Some(now);
        assert!(
            pb.playing || (now - ready).as_secs_f32() >= stats.seconds,
            "benchmark playback ended before requested measurement duration"
        );
        if (now - ready).as_secs_f64() >= f64::from(stats.seconds) {
            let (mean, p99, worst) = summary(&stats.frames_ms);
            report!(
                "frame-stats: {} frames over ticks {:.6}..{:.6} at {} ticks/s: \
                 mean {mean:.6} ms, p99 {p99:.6} ms, worst {worst:.6} ms",
                stats.frames_ms.len(),
                stats.first_tick,
                pb.tick,
                pb.speed()
            );
            let mut ordered = stats.frames_ms.clone();
            ordered.sort_by(f64::total_cmp);
            let percentile = |percent: usize| ordered[percentile_rank(ordered.len(), percent) - 1];
            let missed = stats
                .frames_ms
                .iter()
                .filter(|v| **v > 1000.0 / 60.0)
                .count();
            report!(
                "frame-stats: pacing p50 {:.6} ms, p95 {:.6} ms, over 16.67 ms {missed}/{}",
                percentile(50),
                percentile(95),
                ordered.len()
            );
            let phase_end = (now - real.last_update().expect("benchmark real clock")).as_secs_f64();
            report!(
                "frame-stats: sample elapsed {:.6} s, requested {:.6} s; clock real {:.6} s, virtual {:.6} s, max real delta {:.6} s, clamp {:.6} s, phase start {:.6} s, phase end {:.6} s",
                (now - ready).as_secs_f64(),
                f64::from(stats.seconds),
                stats.real_seconds,
                stats.virtual_seconds,
                stats.max_real_delta,
                stats.max_delta,
                stats.phase_start,
                phase_end
            );
            let (w_mean, w_p99, w_worst) = summary(&stats.work_ms);
            report!(
                "frame-stats: main-world work mean {w_mean:.2} ms, p99 {w_p99:.2} ms, \
                 worst {w_worst:.2} ms"
            );
            if let (Some(start), Some(end)) = (stats.cpu_at_ready, cpu_seconds())
                && !stats.frames_ms.is_empty()
            {
                report!(
                    "frame-stats: process CPU {:.2} ms per frame (all threads)",
                    (end - start) * 1000.0 / (stats.frames_ms.len() + 1) as f32
                );
            }
            report!(
                "frame-stats: load {:.2} s, resident {:.0} MB",
                (ready - stats.started).as_secs_f32(),
                resident_mb().unwrap_or(f32::NAN)
            );
            for diagnostic in diagnostics.iter() {
                let path = diagnostic.path().as_str();
                if (path.contains("gpu") || path.contains("render"))
                    && let Some(value) = diagnostic.average()
                {
                    report!("frame-stats: {path} {value:.3}");
                }
            }
            stats.done = true;
            #[cfg(not(target_arch = "wasm32"))]
            exit.write(AppExit::Success);
            #[cfg(target_arch = "wasm32")]
            {
                let _ = &mut exit;
                pb.playing = false;
            }
        }
    }

    #[cfg(test)]
    mod tests {
        use super::pipeline_blocks_warmup;
        use bevy::render::render_resource::{
            BindGroupLayoutDescriptor, ComputePipelineDescriptor, PipelineDescriptor,
            RenderPipelineDescriptor,
        };

        fn visibility_app() -> bevy::prelude::App {
            use bevy::camera::visibility::{VisibilityPlugin, VisibilitySystems};
            use bevy::prelude::*;
            let mut app = App::new();
            app.add_plugins((
                MinimalPlugins,
                AssetPlugin::default(),
                TransformPlugin,
                bevy::mesh::MeshPlugin,
                VisibilityPlugin,
            ))
            .add_systems(
                PostUpdate,
                super::prepare_visible_meshes
                    .after(VisibilitySystems::VisibilityPropagate)
                    .before(VisibilitySystems::CheckVisibility),
            );
            app
        }

        #[test]
        fn statistics_preparation_preserves_hidden_ancestors_seats_and_existing_culling() {
            use bevy::camera::visibility::NoFrustumCulling;
            use bevy::prelude::*;
            for (statistics, seat) in [(true, false), (false, false), (true, true)] {
                let mut app = visibility_app();
                if statistics {
                    app.insert_resource(super::FrameStats::new(12.0, Some(60.0)));
                }
                if seat {
                    app.init_resource::<crate::seat::SeatFrames>();
                }
                let visible = app.world_mut().spawn(Visibility::Inherited).id();
                let hidden = app.world_mut().spawn(Visibility::Hidden).id();
                let child = |app: &mut App, parent| {
                    app.world_mut()
                        .spawn((Mesh3d::default(), Visibility::Inherited, ChildOf(parent)))
                        .id()
                };
                let draw = child(&mut app, visible);
                let private = child(&mut app, hidden);
                let original = child(&mut app, visible);
                app.world_mut()
                    .entity_mut(original)
                    .insert(NoFrustumCulling);
                app.update();
                assert_eq!(
                    app.world().get::<NoFrustumCulling>(draw).is_some(),
                    statistics && !seat
                );
                assert!(app.world().get::<NoFrustumCulling>(private).is_none());
                assert!(
                    !app.world()
                        .get::<InheritedVisibility>(private)
                        .unwrap()
                        .get()
                );
                assert!(app.world().get::<NoFrustumCulling>(original).is_some());
                assert!(
                    app.world()
                        .get::<super::PreparedVisibility>(original)
                        .is_none()
                );
                *app.world_mut().get_mut::<Visibility>(visible).unwrap() = Visibility::Hidden;
                app.update();
                assert!(app.world().get::<NoFrustumCulling>(draw).is_none());
                assert!(app.world().get::<NoFrustumCulling>(original).is_some());
                *app.world_mut().get_mut::<Visibility>(visible).unwrap() = Visibility::Inherited;
                app.update();
                app.world_mut().remove_resource::<super::FrameStats>();
                app.update();
                assert!(app.world().get::<NoFrustumCulling>(draw).is_none());
                assert!(app.world().get::<super::PreparedVisibility>(draw).is_none());
                assert!(app.world().get::<NoFrustumCulling>(original).is_some());
            }
        }

        #[test]
        fn restored_mesh_culling_precedes_the_full_statistics_settle_interval() {
            use bevy::camera::visibility::{NoFrustumCulling, VisibilitySystems};
            use bevy::prelude::*;
            use std::time::Duration;
            let mut app = visibility_app();
            app.init_resource::<Assets<StandardMaterial>>()
                .init_resource::<crate::replay::ReplayRes>()
                .init_resource::<bevy::diagnostic::DiagnosticsStore>()
                .add_message::<AppExit>()
                .insert_resource(crate::playback::Playback {
                    tick: 1200.0,
                    playing: false,
                    speed_idx: 2,
                    following: false,
                })
                .add_systems(
                    PostUpdate,
                    super::measure.after(VisibilitySystems::CheckVisibility),
                );
            app.world_mut()
                .spawn((Window::default(), bevy::window::PrimaryWindow));
            let mut stats = super::FrameStats::new(12.0, Some(60.0));
            stats.pipelines_idle = true;
            stats.ready_at = Some(super::Instant::now() - Duration::from_secs(3));
            app.insert_resource(stats);
            let mesh = app
                .world_mut()
                .spawn((Mesh3d::default(), Visibility::Inherited))
                .id();
            app.update();
            assert!(app.world().get::<NoFrustumCulling>(mesh).is_some());
            assert!(
                app.world()
                    .resource::<super::FrameStats>()
                    .ready_at
                    .is_none()
            );
            std::thread::sleep(Duration::from_millis(450));
            app.update();
            assert!(app.world().get::<NoFrustumCulling>(mesh).is_none());
            assert!(app.world().get::<super::PreparedVisibility>(mesh).is_none());
            let restored = super::Instant::now();
            std::thread::sleep(Duration::from_millis(1700));
            app.update();
            assert!(restored.elapsed() < Duration::from_secs(2));
            assert!(!app.world().resource::<super::FrameStats>().warmed);
            assert!(app.world().resource::<super::FrameStats>().last.is_none());
            std::thread::sleep(Duration::from_millis(400));
            app.update();
            assert!(restored.elapsed() >= Duration::from_secs(2));
            assert!(app.world().resource::<super::FrameStats>().warmed);
            assert_eq!(
                app.world().resource::<super::FrameStats>().first_tick,
                1200.0
            );
        }

        #[test]
        fn cargo_preparation_settles_then_restores_before_measurement() {
            use bevy::ecs::system::RunSystemOnce;
            use bevy::prelude::*;
            use std::time::Duration;

            let mut app = App::new();
            app.add_plugins((MinimalPlugins, AssetPlugin::default()))
                .init_resource::<Assets<StandardMaterial>>()
                .init_resource::<crate::replay::ReplayRes>()
                .init_resource::<bevy::diagnostic::DiagnosticsStore>()
                .add_message::<AppExit>();
            let mut stats = super::FrameStats::new(12.0, Some(60.0));
            stats.pipelines_idle = true;
            stats.ready_at = Some(super::Instant::now() - Duration::from_secs(3));
            assert!(stats.prepares_drawables());
            app.insert_resource(stats)
                .insert_resource(crate::playback::Playback {
                    tick: 1200.0,
                    playing: false,
                    speed_idx: 2,
                    following: false,
                });
            app.world_mut().run_system_once(super::measure).unwrap();
            let stats = app.world().resource::<super::FrameStats>();
            assert!(!stats.prepares_drawables());
            assert!(!stats.warmed && stats.last.is_none() && stats.frames_ms.is_empty());
            assert!(stats.ready_at.is_none());
            // A slow transition frame must not consume restored settling time.
            std::thread::sleep(Duration::from_millis(450));
            app.world_mut().run_system_once(super::measure).unwrap();
            let stats = app.world().resource::<super::FrameStats>();
            assert!(!stats.warmed);
            assert!(stats.ready_at.unwrap().elapsed() < Duration::from_millis(100));
            std::thread::sleep(Duration::from_millis(1700));
            app.world_mut().run_system_once(super::measure).unwrap();
            let stats = app.world().resource::<super::FrameStats>();
            assert!(!stats.warmed && stats.last.is_none());
            // A pipeline appearing during restored visibility still blocks.
            let mut stats = app.world_mut().resource_mut::<super::FrameStats>();
            stats.pipelines_idle = false;
            stats.ready_at = Some(super::Instant::now() - Duration::from_secs(3));
            app.world_mut().run_system_once(super::measure).unwrap();
            let stats = app.world().resource::<super::FrameStats>();
            assert!(!stats.warmed && !stats.prepares_drawables());
            assert!(stats.ready_at.unwrap().elapsed() < Duration::from_secs(2));
            let playback = app.world().resource::<crate::playback::Playback>();
            assert_eq!(playback.tick, 1200.0);
            assert!(!playback.playing);
        }

        fn disabled_sparse_descriptor() -> ComputePipelineDescriptor {
            ComputePipelineDescriptor {
                label: Some("sparse buffer update pipeline".into()),
                ..Default::default()
            }
        }

        #[test]
        fn unused_sparse_compute_does_not_block_a_device_with_cpu_uploads() {
            let descriptor = PipelineDescriptor::ComputePipelineDescriptor(Box::new(
                disabled_sparse_descriptor(),
            ));
            for limit in 0..3 {
                assert!(!pipeline_blocks_warmup(&descriptor, limit, Some(true)));
            }
        }

        #[test]
        fn sparse_compute_still_blocks_a_device_that_can_run_it() {
            let descriptor = PipelineDescriptor::ComputePipelineDescriptor(Box::new(
                disabled_sparse_descriptor(),
            ));
            assert!(pipeline_blocks_warmup(&descriptor, 0, Some(false)));
            for limit in [3, 4, 8] {
                assert!(pipeline_blocks_warmup(&descriptor, limit, Some(true)));
            }
        }

        #[test]
        fn an_actual_sparse_shader_or_layout_still_blocks_warmup() {
            let mut compute = disabled_sparse_descriptor();
            compute.shader = bevy::asset::uuid_handle!("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa");
            let descriptor = PipelineDescriptor::ComputePipelineDescriptor(Box::new(compute));
            assert!(pipeline_blocks_warmup(&descriptor, 0, Some(true)));

            let mut compute = disabled_sparse_descriptor();
            compute
                .layout
                .push(BindGroupLayoutDescriptor::new("real", &[]));
            let descriptor = PipelineDescriptor::ComputePipelineDescriptor(Box::new(compute));
            assert!(pipeline_blocks_warmup(&descriptor, 0, Some(true)));
        }

        #[test]
        fn other_missing_compute_and_render_shaders_still_block_warmup() {
            for label in [None, Some("real compute shader".into())] {
                let descriptor = PipelineDescriptor::ComputePipelineDescriptor(Box::new(
                    ComputePipelineDescriptor {
                        label,
                        ..Default::default()
                    },
                ));
                assert!(pipeline_blocks_warmup(&descriptor, 0, Some(true)));
            }
            let descriptor = PipelineDescriptor::RenderPipelineDescriptor(Box::default());
            assert!(pipeline_blocks_warmup(&descriptor, 0, Some(true)));
            let descriptor =
                PipelineDescriptor::RenderPipelineDescriptor(Box::new(RenderPipelineDescriptor {
                    label: Some("sparse buffer update pipeline".into()),
                    ..Default::default()
                }));
            assert!(pipeline_blocks_warmup(&descriptor, 0, Some(true)));
        }

        #[test]
        fn measurement_options_refuse_nonfinite_or_nonready_durations() {
            for seconds in [0.0, -1.0, f32::NAN, f32::INFINITY] {
                assert!(
                    std::panic::catch_unwind(|| super::FrameStats::new(seconds, Some(60.0)))
                        .is_err()
                );
            }
            for speed in [0.0, -1.0, f32::NAN, 61.0] {
                assert!(
                    std::panic::catch_unwind(|| super::FrameStats::new(12.0, Some(speed))).is_err()
                );
            }
            let stats = super::FrameStats::new(12.0, Some(60.0));
            assert!(!stats.warmed && !stats.pipelines_idle && !stats.done);
            assert!(stats.frames_ms.is_empty());
        }

        #[test]
        fn warmed_measurements_still_refuse_asset_or_pipeline_readiness_loss() {
            for (loading, pipelines_idle) in [(true, true), (false, false), (true, false)] {
                let panic = std::panic::catch_unwind(|| {
                    super::readiness_retained(
                        true,
                        loading,
                        pipelines_idle,
                        Some("mesh/new-creature.glb: recursive Loading"),
                        Some("cache index=7, descriptor=real rendering shader, state=Queued"),
                    )
                })
                .expect_err("readiness loss remains fatal");
                let message = panic.downcast_ref::<String>().expect("diagnostic panic");
                assert!(message.contains("benchmark scene lost readiness during measurement"));
                assert!(message.contains(&format!("loading={loading}")));
                assert!(message.contains(&format!("pipelines_idle={pipelines_idle}")));
                assert!(message.contains("mesh/new-creature.glb"));
                assert!(message.contains("state=Queued"));
            }
            assert!(super::readiness_retained(true, false, true, None, None));
        }

        #[test]
        fn warmup_waits_for_both_existing_readiness_conditions() {
            for loading in [false, true] {
                for pipelines_idle in [false, true] {
                    assert_eq!(
                        super::readiness_retained(false, loading, pipelines_idle, None, None),
                        !loading && pipelines_idle
                    );
                }
            }
        }

        #[test]
        fn first_pending_reason_is_bounded_at_a_character_boundary() {
            let reason = "asset ".to_owned() + &"é".repeat(5000);
            let bounded = super::bounded_reason(reason);
            assert_eq!(bounded.chars().count(), 4096 + " [truncated]".len());
            assert!(bounded.ends_with(" [truncated]"));
            assert_eq!(super::bounded_reason("state=Queued".into()), "state=Queued");
        }

        #[test]
        fn empty_and_excluded_only_pipeline_sets_cannot_warm_measurements() {
            assert!(!super::cached_pipeline_states_ready(std::iter::empty()));
            let descriptor = PipelineDescriptor::ComputePipelineDescriptor(Box::new(
                disabled_sparse_descriptor(),
            ));
            for jobs in [None, Some(false)] {
                assert!(pipeline_blocks_warmup(&descriptor, 0, jobs));
            }
            let state = bevy::render::render_resource::CachedPipelineState::Queued;
            let remaining = [(&state, &descriptor)]
                .into_iter()
                .filter(|(_, descriptor)| pipeline_blocks_warmup(descriptor, 0, Some(true)));
            assert!(!super::cached_pipeline_states_ready(remaining));
        }

        #[test]
        fn actual_retryable_shader_errors_wait_without_a_waiting_iterator() {
            use bevy::asset::AssetId;
            use bevy::render::render_resource::CachedPipelineState;
            use bevy::shader::{Shader, ShaderCacheError};
            let descriptor = PipelineDescriptor::RenderPipelineDescriptor(Box::default());
            for error in [
                ShaderCacheError::ShaderNotLoaded(AssetId::<Shader>::default()),
                ShaderCacheError::ShaderImportNotYetAvailable,
            ] {
                let state = CachedPipelineState::Err(error);
                // Read every cached state; no waiting-ID iterator is consulted.
                assert!(!super::cached_pipeline_states_ready([(
                    &state,
                    &descriptor
                )]));
            }
            let state = CachedPipelineState::Queued;
            assert!(!super::cached_pipeline_states_ready([(
                &state,
                &descriptor
            )]));
            let pool = bevy::tasks::TaskPoolBuilder::new().num_threads(1).build();
            let state = CachedPipelineState::Creating(pool.spawn(std::future::pending()));
            assert!(!super::cached_pipeline_states_ready([(
                &state,
                &descriptor
            )]));
        }

        #[test]
        fn an_actual_fatal_shader_error_retains_descriptor_and_error() {
            use bevy::render::render_resource::CachedPipelineState;
            use bevy::shader::ShaderCacheError;
            let descriptor =
                PipelineDescriptor::RenderPipelineDescriptor(Box::new(RenderPipelineDescriptor {
                    label: Some("real terminal pipeline".into()),
                    ..Default::default()
                }));
            let state = CachedPipelineState::Err(ShaderCacheError::CreateShaderModule(
                "invalid shader witness".into(),
            ));
            let panic = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                super::cached_pipeline_states_ready([(&state, &descriptor)])
            }))
            .expect_err("actual terminal shader failure must abort");
            let text = panic
                .downcast_ref::<String>()
                .expect("formatted pipeline panic");
            assert!(text.contains("real terminal pipeline"));
            assert!(text.contains("CreateShaderModule"));
            assert!(text.contains("invalid shader witness"));
        }

        #[test]
        fn a_pending_pipeline_cannot_hide_a_later_fatal_error() {
            use bevy::render::render_resource::CachedPipelineState;
            use bevy::shader::ShaderCacheError;
            let descriptor = PipelineDescriptor::RenderPipelineDescriptor(Box::default());
            let pending = CachedPipelineState::Queued;
            let fatal = CachedPipelineState::Err(ShaderCacheError::CreateShaderModule(
                "terminal after pending".into(),
            ));
            assert!(
                std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                    super::cached_pipeline_states_ready([
                        (&pending, &descriptor),
                        (&fatal, &descriptor),
                    ])
                }))
                .is_err()
            );
        }

        #[test]
        fn nearest_rank_uses_exact_integer_arithmetic() {
            for (count, percent, expected) in [
                (1, 99, 1),
                (100, 50, 50),
                (101, 50, 51),
                (101, 99, 100),
                (usize::MAX, 100, usize::MAX),
            ] {
                assert_eq!(super::percentile_rank(count, percent), expected);
            }
            let mut values = vec![16.0; 300];
            values.extend(vec![22.0; 270]);
            values.extend(vec![40.0; 24]);
            values.extend(vec![50.0; 6]);
            assert_eq!(super::summary(&values), (20.0, 40.0, 50.0));
            assert_eq!(values[super::percentile_rank(values.len(), 50) - 1], 16.0);
            assert_eq!(values[super::percentile_rank(values.len(), 95) - 1], 22.0);
        }

        #[test]
        fn summary_takes_mean_p99_and_worst() {
            let ms: Vec<f64> = (1..=100).map(f64::from).collect();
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
        pub target: Option<RenderTarget>,
    }

    pub fn install(app: &mut App, capture: Capture) {
        app.insert_resource(capture).add_systems(
            Last,
            take_screenshot
                .after(crate::devtools::CaptureReadinessUpdate)
                .run_if(in_state(crate::live::ViewState::Ready)),
        );
    }

    /// Fixed captures use the requested logical size even when a desktop
    /// clamps the visible window to leave space for its title bar or dock.
    /// The second value is the display scale they are drawn at.
    #[derive(Resource)]
    pub struct Resolution(pub (u32, u32), pub f32);

    pub fn keep_resolution(
        resolution: Res<Resolution>,
        mut window: Single<&mut Window, With<PrimaryWindow>>,
    ) {
        window
            .resolution
            .set_scale_factor_override(Some(resolution.1));
        window
            .resolution
            .set_physical_resolution(resolution.0.0, resolution.0.1);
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
        let scale_factor = resolution.as_ref().map_or(1.0, |r| r.1);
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
        let target = RenderTarget::Image(ImageRenderTarget {
            handle,
            scale_factor,
        });
        for (camera, is_2d, is_3d) in &cameras {
            if is_2d || (is_3d && crate::palette::isometric()) {
                commands.entity(camera).insert(target.clone());
                if is_2d {
                    commands.entity(camera).insert(IsDefaultUiCamera);
                }
            }
        }
        if let Some(mut capture) = capture {
            capture.target = Some(target);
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
            Some(target) => Screenshot(target.clone()),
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
            app.insert_resource(Resolution((1920, 1080), 1.0))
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
        fn a_scaled_capture_keeps_its_pixels_and_enlarges_the_interface() {
            let mut app = App::new();
            app.insert_resource(Resolution((1080, 1920), 1.5))
                .add_systems(Update, keep_resolution);
            let window = app
                .world_mut()
                .spawn((Window::default(), PrimaryWindow))
                .id();
            app.update();
            let window = app.world().get::<Window>(window).unwrap();
            assert_eq!(window.physical_size(), UVec2::new(1080, 1920));
            assert_eq!(window.width(), 720.0);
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
