//! The seat's input against a real runner (HS-4b's end-to-end test).
//!
//! `tools/viewer/test_seat_input_e2e.py` starts the per-agent runner with a
//! human seat, a WebSocket front door to its seat socket (the bridge's seat
//! route when it has one, else `tools/viewer/seat_ws_relay.py`), and then
//! this test with `THAW_SEAT_E2E_URL` set. The test connects the viewer's
//! own link, and at each turn the runner opens it plays scripted gestures
//! through the input layer (`script_step`, `Desk::handle`), the same path
//! keys and clicks take. It writes what it sent to `THAW_SEAT_E2E_OUT`,
//! and the Python side checks the runner's trace against it.
//!
//! Without the variable the test returns at once; it is ignored by default
//! because it needs the runner.

use std::time::{Duration, Instant};

use bevy::prelude::*;
use serde_json::json;

use super::controls::script_step;
use super::desk::{Desk, Env, Intent};
use super::input::move_speed;
use super::link::SeatLink;
use super::model::SeatFrames;
use super::state::SeatState;
use super::{SeatRes, SeatWorldRes, flush_outbox, ingest};
use crate::focus::Focus;
use crate::live::{self, ViewState};
use crate::replay::ReplayRes;

/// The gestures of the first turns, as keys and clicks; later turns wait
/// until done ("w"). Each list is one turn. Every gesture sends at once
/// (design section 20): there is no confirmation step.
const TURNS: [&str; 5] = [
    // A click on a zone moves there (source click).
    "zone=2",
    // The composer: a claim, sent with Enter.
    "c right enter",
    // Wait until done; while the world runs, a shift-click queues a move.
    "w shift+zone=0",
    // An explicit wait of 40 ticks: typed, then Enter.
    "t bksp bksp bksp 4 0 enter",
    // Move mode with a typed zone id and Enter.
    "m 3 enter",
];

#[test]
#[ignore = "needs a runner: tools/viewer/test_seat_input_e2e.py runs it"]
fn seat_input_e2e() {
    let Ok(url) = std::env::var("THAW_SEAT_E2E_URL") else {
        return;
    };
    let out = std::env::var("THAW_SEAT_E2E_OUT").ok();
    let limit = std::env::var("THAW_SEAT_E2E_TIMEOUT_S")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(240);
    let mut app = App::new();
    app.add_plugins((MinimalPlugins, bevy::state::app::StatesPlugin))
        .init_state::<ViewState>()
        .insert_resource(ReplayRes::default())
        .insert_resource(SeatLink::connect(&url))
        .insert_resource(SeatRes(SeatState::new(false)))
        .init_resource::<SeatWorldRes>()
        .init_resource::<SeatFrames>()
        .init_resource::<Focus>()
        .add_systems(
            Update,
            (
                ingest,
                live::check_ready.run_if(in_state(ViewState::Waiting)),
                flush_outbox,
            )
                .chain(),
        );
    let mut desk = Desk::new();
    let mut played = 0usize;
    let mut answered = std::collections::BTreeSet::new();
    let deadline = Instant::now() + Duration::from_secs(limit);
    while Instant::now() < deadline {
        app.update();
        std::thread::sleep(Duration::from_millis(5));
        let world = app.world_mut();
        let outbox = world.resource::<SeatLink>().outbox.clone();
        let mut seat = world.resource_mut::<SeatRes>();
        if seat.end.is_some() {
            break;
        }
        let Some(turn) = seat.open_turn().map(|t| t.turn_id) else {
            continue;
        };
        if seat.latest.is_none() || !answered.insert(turn) {
            continue;
        }
        let speed = seat
            .hello
            .as_ref()
            .and_then(|h| move_speed(&h.system_prompt));
        let steps = TURNS.get(played).copied().unwrap_or("w");
        played += 1;
        let open = |_: u32| true;
        for step in steps.split_whitespace() {
            let (intents, shift, hover) = script_step(step);
            if let Some(z) = hover {
                desk.hover = Some(super::input::Gesture::MoveZone(z));
            }
            for intent in intents {
                let key = !matches!(
                    intent,
                    Intent::Zone(_) | Intent::Route(_) | Intent::RightZone(_) | Intent::Here
                );
                let env = Env {
                    speed,
                    route_open: &open,
                    shift,
                    key,
                    now: 0.0,
                };
                for msg in desk.handle(intent, &mut seat.0, &env) {
                    outbox.push(&msg);
                }
            }
        }
        // A turn the script could not answer (a gesture the turn did not
        // allow) is answered with a wait, so the run goes on.
        if seat.open_turn().is_some_and(|t| t.turn_id == turn) {
            eprintln!(
                "turn {turn}: {steps} did not answer it ({:?}, {:?})",
                desk.mode, desk.notice
            );
            let env = Env {
                speed,
                route_open: &open,
                shift: false,
                key: true,
                now: 0.0,
            };
            for step in ["esc", "w"] {
                for intent in script_step(step).0 {
                    for msg in desk.handle(intent, &mut seat.0, &env) {
                        outbox.push(&msg);
                    }
                }
            }
        }
    }
    let seat = app.world().resource::<SeatRes>();
    let sent: Vec<_> = desk
        .sent
        .iter()
        .map(|s| {
            json!({"tool": s.call.tool, "arguments": s.call.arguments, "source": s.source,
                   "queued": s.queued()})
        })
        .collect();
    let report = json!({
        "sent": sent,
        "ended": seat.end.is_some(),
        "turns_played": played,
        "errors": seat.last_error.as_ref().map(|e| e.code.clone()),
    });
    if let Some(path) = out {
        std::fs::write(path, serde_json::to_string_pretty(&report).unwrap()).unwrap();
    }
    assert!(played >= TURNS.len(), "only {played} turns played");
}
