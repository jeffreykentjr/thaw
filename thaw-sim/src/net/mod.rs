pub mod protocol;

use bevy_ecs::prelude::*;
use std::collections::HashSet;

use crate::config::EpisodeConfig;
use protocol::*;

// -- ZMQ socket resource --
// zmq::Socket contains a raw pointer (*mut c_void) which is not Sync.
// We wrap it in a newtype with an unsafe Sync impl because:
// - All ZMQ operations happen on the main thread in Bevy systems
// - We never share sockets across threads
// - Bevy's NonSend would work but complicates system scheduling

pub struct ZmqSockets {
    pub obs_pub: zmq::Socket,   // PUB: per-agent observations
    pub act_pull: zmq::Socket,  // PULL: agent actions
    pub state_pub: zmq::Socket, // PUB: global state
    pub ctrl_rep: zmq::Socket,  // REP: control/handshake
    pub use_json: bool,         // JSON mode for debugging
}

// SAFETY: ZMQ sockets are only accessed from the main thread via Bevy systems.
// We never send them across threads or share between parallel systems.
unsafe impl Send for ZmqSockets {}
unsafe impl Sync for ZmqSockets {}

impl bevy_ecs::resource::Resource for ZmqSockets {}

#[derive(Resource)]
pub struct AgentRegistry {
    pub registered: HashSet<u32>,
    pub ready: HashSet<u32>,
    pub expected_count: u32,
}

impl AgentRegistry {
    pub fn new(expected_count: u32) -> Self {
        Self {
            registered: HashSet::new(),
            ready: HashSet::new(),
            expected_count,
        }
    }

    pub fn all_ready(&self) -> bool {
        self.ready.len() as u32 >= self.expected_count
    }
}

// -- Socket initialization --

pub fn create_zmq_sockets(use_tcp: bool, use_json: bool) -> Result<ZmqSockets, String> {
    let ctx = zmq::Context::new();

    let obs_pub = ctx
        .socket(zmq::PUB)
        .map_err(|e| format!("failed to create obs PUB socket: {}", e))?;
    let act_pull = ctx
        .socket(zmq::PULL)
        .map_err(|e| format!("failed to create act PULL socket: {}", e))?;
    let state_pub = ctx
        .socket(zmq::PUB)
        .map_err(|e| format!("failed to create state PUB socket: {}", e))?;
    let ctrl_rep = ctx
        .socket(zmq::REP)
        .map_err(|e| format!("failed to create ctrl REP socket: {}", e))?;

    if use_tcp {
        obs_pub
            .bind("tcp://0.0.0.0:9100")
            .map_err(|e| format!("bind obs: {}", e))?;
        act_pull
            .bind("tcp://0.0.0.0:9101")
            .map_err(|e| format!("bind act: {}", e))?;
        state_pub
            .bind("tcp://0.0.0.0:9102")
            .map_err(|e| format!("bind state: {}", e))?;
        ctrl_rep
            .bind("tcp://0.0.0.0:9103")
            .map_err(|e| format!("bind ctrl: {}", e))?;
        println!("thaw: ZMQ listening on TCP ports 9100-9103");
    } else {
        obs_pub
            .bind("ipc:///tmp/thaw-obs")
            .map_err(|e| format!("bind obs: {}", e))?;
        act_pull
            .bind("ipc:///tmp/thaw-act")
            .map_err(|e| format!("bind act: {}", e))?;
        state_pub
            .bind("ipc:///tmp/thaw-state")
            .map_err(|e| format!("bind state: {}", e))?;
        ctrl_rep
            .bind("ipc:///tmp/thaw-ctrl")
            .map_err(|e| format!("bind ctrl: {}", e))?;
        println!("thaw: ZMQ listening on IPC (ipc:///tmp/thaw-*)");
    }

    // Set non-blocking receive on action socket
    act_pull
        .set_rcvtimeo(0)
        .map_err(|e| format!("set rcvtimeo: {}", e))?;

    // Set non-blocking receive on control socket for polling
    ctrl_rep
        .set_rcvtimeo(0)
        .map_err(|e| format!("set rcvtimeo: {}", e))?;

    Ok(ZmqSockets {
        obs_pub,
        act_pull,
        state_pub,
        ctrl_rep,
        use_json,
    })
}

// -- Serialization helpers --

pub fn serialize_msgpack<T: serde::Serialize>(value: &T) -> Vec<u8> {
    rmp_serde::to_vec(value).expect("msgpack serialization failed")
}

pub fn serialize_json<T: serde::Serialize>(value: &T) -> Vec<u8> {
    serde_json::to_vec(value).expect("json serialization failed")
}

pub fn serialize<T: serde::Serialize>(value: &T, use_json: bool) -> Vec<u8> {
    if use_json {
        serialize_json(value)
    } else {
        serialize_msgpack(value)
    }
}

pub fn deserialize_action(
    data: &[u8],
    use_json: bool,
) -> Result<crate::ecs::components::Action, String> {
    if use_json {
        serde_json::from_slice(data).map_err(|e| format!("json deserialize: {}", e))
    } else {
        rmp_serde::from_slice(data).map_err(|e| format!("msgpack deserialize: {}", e))
    }
}

// -- Handshake: process control socket messages --

pub fn process_control_messages(
    sockets: &ZmqSockets,
    registry: &mut AgentRegistry,
    config: &EpisodeConfig,
    use_tcp: bool,
) {
    loop {
        let msg = match sockets.ctrl_rep.recv_bytes(zmq::DONTWAIT) {
            Ok(m) => m,
            Err(zmq::Error::EAGAIN) => break, // no more messages
            Err(e) => {
                eprintln!("thaw: ctrl recv error: {}", e);
                break;
            }
        };

        let request: Result<ControlRequest, String> = if sockets.use_json {
            serde_json::from_slice(&msg).map_err(|e| e.to_string())
        } else {
            rmp_serde::from_slice(&msg).map_err(|e| e.to_string())
        };

        let response_bytes = match request {
            Ok(ControlRequest::Register { agent_id }) => {
                if agent_id >= config.agents.count {
                    serialize(
                        &ErrorResponse {
                            status: "error".to_string(),
                            error: format!(
                                "agent_id {} out of range (max {})",
                                agent_id,
                                config.agents.count - 1
                            ),
                        },
                        sockets.use_json,
                    )
                } else if registry.registered.contains(&agent_id) {
                    serialize(
                        &ErrorResponse {
                            status: "error".to_string(),
                            error: format!("agent_id {} already registered", agent_id),
                        },
                        sockets.use_json,
                    )
                } else {
                    registry.registered.insert(agent_id);
                    println!(
                        "thaw: agent {} registered ({}/{})",
                        agent_id,
                        registry.registered.len(),
                        registry.expected_count
                    );
                    let resp = registration_response_from_config(config);
                    serialize(&resp, sockets.use_json)
                }
            }
            Ok(ControlRequest::Ready { agent_id }) => {
                if !registry.registered.contains(&agent_id) {
                    serialize(
                        &ErrorResponse {
                            status: "error".to_string(),
                            error: format!("agent_id {} not registered", agent_id),
                        },
                        sockets.use_json,
                    )
                } else {
                    registry.ready.insert(agent_id);
                    println!(
                        "thaw: agent {} ready ({}/{})",
                        agent_id,
                        registry.ready.len(),
                        registry.expected_count
                    );
                    serialize(
                        &StatusResponse {
                            status: "ok".to_string(),
                        },
                        sockets.use_json,
                    )
                }
            }
            Ok(ControlRequest::Info) => {
                let resp = registration_response_from_config(config);
                serialize(&resp, sockets.use_json)
            }
            Ok(ControlRequest::Spectate) => {
                let (obs_ep, state_ep) = if use_tcp {
                    (
                        "tcp://0.0.0.0:9100".to_string(),
                        "tcp://0.0.0.0:9102".to_string(),
                    )
                } else {
                    (
                        "ipc:///tmp/thaw-obs".to_string(),
                        "ipc:///tmp/thaw-state".to_string(),
                    )
                };
                serialize(
                    &SpectateResponse {
                        obs_endpoint: obs_ep,
                        state_endpoint: state_ep,
                    },
                    sockets.use_json,
                )
            }
            Ok(ControlRequest::Rules) => {
                // Return machine-readable rulebook from thaw-rules.json
                match std::fs::read_to_string("thaw-rules.json") {
                    Ok(json_str) => match serde_json::from_str::<serde_json::Value>(&json_str) {
                        Ok(rules) => serialize(&rules, sockets.use_json),
                        Err(_) => serialize(
                            &StatusResponse {
                                status: "ok".to_string(),
                            },
                            sockets.use_json,
                        ),
                    },
                    Err(_) => {
                        // Fallback: return status ok if file not found
                        serialize(
                            &StatusResponse {
                                status: "ok".to_string(),
                            },
                            sockets.use_json,
                        )
                    }
                }
            }
            Err(e) => serialize(
                &ErrorResponse {
                    status: "error".to_string(),
                    error: format!("invalid request: {}", e),
                },
                sockets.use_json,
            ),
        };

        if let Err(e) = sockets.ctrl_rep.send(&response_bytes, 0) {
            eprintln!("thaw: ctrl send error: {}", e);
        }
    }
}

// -- Wire format helpers --

/// Build an observation message: [agent_id:4][tick:8][payload]
pub fn build_obs_message(agent_id: u32, tick: u64, payload: &[u8]) -> Vec<u8> {
    let mut msg = Vec::with_capacity(12 + payload.len());
    msg.extend_from_slice(&agent_id.to_le_bytes());
    msg.extend_from_slice(&tick.to_le_bytes());
    msg.extend_from_slice(payload);
    msg
}

/// Build a global state message: [tick:8][payload]
pub fn build_state_message(tick: u64, payload: &[u8]) -> Vec<u8> {
    let mut msg = Vec::with_capacity(8 + payload.len());
    msg.extend_from_slice(&tick.to_le_bytes());
    msg.extend_from_slice(payload);
    msg
}

/// Parse an action message: [agent_id:4][payload]
pub fn parse_action_message(data: &[u8]) -> Option<(u32, &[u8])> {
    if data.len() < 4 {
        return None;
    }
    let agent_id = u32::from_le_bytes([data[0], data[1], data[2], data[3]]);
    Some((agent_id, &data[4..]))
}
