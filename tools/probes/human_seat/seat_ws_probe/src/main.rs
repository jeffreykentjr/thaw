//! Feasibility probe for docs/reboot/human_seat_design.md.
//!
//! Question: can a WebSocket front door (the shape thaw-bridge would take)
//! carry one seat's commands from a browser to the sim without any change
//! to the sim or its control protocol?
//!
//! The probe runs a tiny seat server with tungstenite (the bridge's
//! WebSocket crate and version). It routes on the request path
//! `/seat/<agent>` and a `token` query parameter during the handshake, binds
//! the connection to that one seat, and relays each command to the sim's
//! PULL action socket as `[agent_id:4 le][action JSON]`, the frame
//! `openreward/zmq_bridge.py` sends. Three clients connect in turn:
//!
//! 1. a wrong token: refused in the handshake with HTTP 401;
//! 2. the right token, naming another agent in its message: refused by the
//!    seat binding (the connection, not the client, picks the agent);
//! 3. the right token, a Move for its own seat: relayed.
//!
//! The Python driver (`seat_ws_probe.py`) starts the sim in manual-step
//! mode, runs this binary against the sim's action endpoint, advances the
//! clock and checks that the scientist moved.
//!
//! Usage: seat_ws_probe ACT_ENDPOINT AGENT_ID TOKEN X Y

use std::net::TcpListener;
use std::thread;

use serde_json::{Value, json};
use tungstenite::handshake::server::{ErrorResponse, Request, Response};
use tungstenite::http::StatusCode;
use tungstenite::{Message, accept_hdr, connect};

fn query_param(query: &str, key: &str) -> Option<String> {
    query.split('&').find_map(|pair| {
        let (k, v) = pair.split_once('=')?;
        (k == key).then(|| v.to_string())
    })
}

fn refuse(status: StatusCode, why: &str) -> ErrorResponse {
    let mut resp = ErrorResponse::new(Some(why.to_string()));
    *resp.status_mut() = status;
    resp
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() != 6 {
        eprintln!("usage: seat_ws_probe ACT_ENDPOINT AGENT_ID TOKEN X Y");
        std::process::exit(2);
    }
    let act_endpoint = args[1].clone();
    let seat: u32 = args[2].parse().expect("agent id");
    let token = args[3].clone();
    let x: f64 = args[4].parse().expect("x");
    let y: f64 = args[5].parse().expect("y");

    let ctx = zmq::Context::new();
    let push = ctx.socket(zmq::PUSH).expect("PUSH socket");
    push.connect(&act_endpoint).expect("connect action socket");

    let listener = TcpListener::bind("127.0.0.1:0").expect("bind");
    let addr = listener.local_addr().expect("addr");
    println!("seat server on ws://{addr}/seat/{seat}");

    let expected_token = token.clone();
    let server = thread::spawn(move || {
        let mut relayed = 0u32;
        for (n, stream) in listener.incoming().take(3).enumerate() {
            let stream = stream.expect("accept");
            let mut bound: Option<u32> = None;
            let callback = |req: &Request, resp: Response| {
                let path = req.uri().path().to_string();
                let query = req.uri().query().unwrap_or("").to_string();
                let Some(id) = path
                    .strip_prefix("/seat/")
                    .and_then(|s| s.parse::<u32>().ok())
                else {
                    return Err(refuse(StatusCode::NOT_FOUND, "no such route"));
                };
                if query_param(&query, "token").as_deref() != Some(expected_token.as_str()) {
                    return Err(refuse(StatusCode::UNAUTHORIZED, "bad seat token"));
                }
                bound = Some(id);
                Ok(resp)
            };
            let mut ws = match accept_hdr(stream, callback) {
                Ok(ws) => ws,
                Err(e) => {
                    println!("server: connection {n} refused in the handshake: {e}");
                    continue;
                }
            };
            let seat_id = bound.expect("bound seat");
            println!("server: connection {n} bound to seat {seat_id}");
            let msg = ws.read().expect("read");
            let text = match msg {
                Message::Text(t) => t.to_string(),
                other => panic!("unexpected message {other:?}"),
            };
            let cmd: Value = serde_json::from_str(&text).expect("json");
            let reply = if cmd
                .get("agent_id")
                .is_some_and(|a| a.as_u64() != Some(seat_id as u64))
            {
                json!({"status": "refused", "reason": "a seat commands only its own scientist"})
            } else {
                let action = cmd.get("action").expect("action").to_string();
                let mut frame = seat_id.to_le_bytes().to_vec();
                frame.extend_from_slice(action.as_bytes());
                push.send(frame, 0).expect("push");
                relayed += 1;
                json!({"status": "relayed", "agent_id": seat_id, "action": cmd["action"]})
            };
            println!("server: connection {n} -> {reply}");
            ws.send(Message::Text(reply.to_string().into()))
                .expect("reply");
            let _ = ws.close(None);
            let _ = ws.flush();
        }
        // PUSH lingers until the message is handed to the sim.
        drop(push);
        relayed
    });

    let base = format!("ws://{addr}/seat/{seat}");
    let move_action = json!({"Move": {"target": {"x": x, "y": y}}});

    // 1. Wrong token.
    match connect(format!("{base}?token=wrong")) {
        Ok(_) => println!("client 1: UNEXPECTED: connected with a wrong token"),
        Err(e) => println!("client 1 (wrong token): refused: {e}"),
    }
    // 2. Right token, commands another scientist.
    let (mut ws, _) = connect(format!("{base}?token={token}")).expect("client 2 connect");
    let other = json!({"agent_id": seat + 1, "action": move_action});
    ws.send(Message::Text(other.to_string().into()))
        .expect("send");
    println!("client 2 (other agent): {}", ws.read().expect("reply"));
    // 3. Right token, its own seat.
    let (mut ws, _) = connect(format!("{base}?token={token}")).expect("client 3 connect");
    let own = json!({"action": move_action});
    ws.send(Message::Text(own.to_string().into()))
        .expect("send");
    println!("client 3 (own seat): {}", ws.read().expect("reply"));

    let relayed = server.join().expect("server thread");
    println!("relayed {relayed} action message(s) to {act_endpoint}");
}
