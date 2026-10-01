//! The seat protocol's contract for the viewer's tests: the fixtures HS-1
//! writes from the Rust types (`thaw-protocol/tests/fixtures/seat/`), the
//! runner capture, and a thinned real session
//! (`tests/seat_fixtures/session_fog_r60.jsonl`,
//! `tools/viewer/seat_session_fixture.py`).

use thaw_protocol::seat::SeatServerMessage;

macro_rules! fixture {
    ($name:literal) => {
        (
            $name,
            include_str!(concat!(
                "../../../thaw-protocol/tests/fixtures/seat/",
                $name,
                ".json"
            )),
        )
    };
}

pub const SERVER: [(&str, &str); 8] = [
    fixture!("server_hello"),
    fixture!("server_view"),
    fixture!("server_turn"),
    fixture!("server_result"),
    fixture!("server_clock"),
    fixture!("server_error"),
    fixture!("server_end"),
    fixture!("server_pong"),
];

pub const CLIENT: [(&str, &str); 7] = [
    fixture!("client_command"),
    fixture!("client_queue"),
    fixture!("client_interrupt"),
    fixture!("client_settings"),
    fixture!("client_resume"),
    fixture!("client_ping"),
    fixture!("client_detach"),
];

pub const CAPTURE: &str =
    include_str!("../../../thaw-protocol/tests/fixtures/seat/runner_capture.jsonl");

pub const SESSION: &str = include_str!("../../tests/seat_fixtures/session_fog_r60.jsonl");

pub fn parse(text: &str) -> Vec<SeatServerMessage> {
    super::link::parse_capture(text).expect("the fixture decodes")
}

pub fn capture() -> Vec<SeatServerMessage> {
    parse(CAPTURE)
}

pub fn session() -> Vec<SeatServerMessage> {
    parse(SESSION)
}
