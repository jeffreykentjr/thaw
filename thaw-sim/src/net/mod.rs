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

pub struct EndpointOverrides {
    pub obs: Option<String>,
    pub act: Option<String>,
    pub state: Option<String>,
    pub ctrl: Option<String>,
}

pub fn create_zmq_sockets(
    use_tcp: bool,
    use_json: bool,
    overrides: &EndpointOverrides,
) -> Result<(ZmqSockets, crate::ecs::resources::ZmqEndpoints), String> {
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

    // Determine endpoints: CLI overrides take precedence, then --tcp/IPC defaults
    let (def_obs, def_act, def_state, def_ctrl) = if use_tcp {
        (
            "tcp://0.0.0.0:9100",
            "tcp://0.0.0.0:9101",
            "tcp://0.0.0.0:9102",
            "tcp://0.0.0.0:9103",
        )
    } else {
        (
            "ipc:///tmp/thaw-obs",
            "ipc:///tmp/thaw-act",
            "ipc:///tmp/thaw-state",
            "ipc:///tmp/thaw-ctrl",
        )
    };
    let obs_ep = overrides.obs.clone().unwrap_or_else(|| def_obs.to_string());
    let act_ep = overrides.act.clone().unwrap_or_else(|| def_act.to_string());
    let state_ep = overrides
        .state
        .clone()
        .unwrap_or_else(|| def_state.to_string());
    let ctrl_ep = overrides
        .ctrl
        .clone()
        .unwrap_or_else(|| def_ctrl.to_string());

    obs_pub
        .bind(&obs_ep)
        .map_err(|e| format!("bind obs ({}): {}", obs_ep, e))?;
    act_pull
        .bind(&act_ep)
        .map_err(|e| format!("bind act ({}): {}", act_ep, e))?;
    state_pub
        .bind(&state_ep)
        .map_err(|e| format!("bind state ({}): {}", state_ep, e))?;
    ctrl_rep
        .bind(&ctrl_ep)
        .map_err(|e| format!("bind ctrl ({}): {}", ctrl_ep, e))?;

    println!(
        "thaw: ZMQ listening on obs={} act={} state={} ctrl={}",
        obs_ep, act_ep, state_ep, ctrl_ep
    );

    // Set non-blocking receive on action socket
    act_pull
        .set_rcvtimeo(0)
        .map_err(|e| format!("set rcvtimeo: {}", e))?;

    // Set non-blocking receive on control socket for polling
    ctrl_rep
        .set_rcvtimeo(0)
        .map_err(|e| format!("set rcvtimeo: {}", e))?;

    let endpoints = crate::ecs::resources::ZmqEndpoints {
        obs: obs_ep,
        act: act_ep,
        state: state_ep,
        ctrl: ctrl_ep,
    };

    Ok((
        ZmqSockets {
            obs_pub,
            act_pull,
            state_pub,
            ctrl_rep,
            use_json,
        },
        endpoints,
    ))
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

/// Build the reliable-socket response to a `FinalScore` control request.
///
/// When the episode has finalized, `final_score` holds the exact
/// `EpisodeScore` that is also published on the (lossy) state PUB socket, so
/// the harness parses an identical dict with an `"outcome"` field regardless
/// of which socket it read from. Before finalization there is no score yet,
/// so we answer with a `pending` status instead. The msgpack/JSON duality of
/// the control socket is honored via `use_json`.
pub fn build_final_score_response(
    final_score: Option<&crate::scoring::EpisodeScore>,
    use_json: bool,
) -> Vec<u8> {
    match final_score {
        Some(score) => serialize(score, use_json),
        None => serialize(
            &StatusResponse {
                status: "pending".to_string(),
            },
            use_json,
        ),
    }
}

pub fn process_control_messages(
    sockets: &ZmqSockets,
    registry: &mut AgentRegistry,
    config: &EpisodeConfig,
    endpoints: &crate::ecs::resources::ZmqEndpoints,
    mut manual_step: Option<&mut crate::ecs::resources::ManualStepController>,
    final_score: Option<&crate::scoring::EpisodeScore>,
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
            Ok(ControlRequest::AdvanceTicks { count }) => {
                if let Some(controller) = manual_step.as_deref_mut() {
                    if !controller.enabled {
                        serialize(
                            &ErrorResponse {
                                status: "error".to_string(),
                                error: "manual-step mode is not enabled".to_string(),
                            },
                            sockets.use_json,
                        )
                    } else {
                        controller.pending_ticks = controller.pending_ticks.saturating_add(count);
                        serialize(
                            &StatusResponse {
                                status: "ok".to_string(),
                            },
                            sockets.use_json,
                        )
                    }
                } else {
                    serialize(
                        &ErrorResponse {
                            status: "error".to_string(),
                            error: "advance_ticks unavailable before app start".to_string(),
                        },
                        sockets.use_json,
                    )
                }
            }
            Ok(ControlRequest::Info) => {
                let resp = registration_response_from_config(config);
                serialize(&resp, sockets.use_json)
            }
            Ok(ControlRequest::Spectate) => serialize(
                &SpectateResponse {
                    obs_endpoint: endpoints.obs.clone(),
                    state_endpoint: endpoints.state.clone(),
                },
                sockets.use_json,
            ),
            Ok(ControlRequest::FinalScore) => {
                build_final_score_response(final_score, sockets.use_json)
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

#[cfg(test)]
mod tests {
    use super::*;
    use crate::scoring::EpisodeScore;

    fn sample_final_score() -> EpisodeScore {
        EpisodeScore {
            outcome: "win".to_string(),
            mode: "endurance".to_string(),
            survival_ticks: 1234,
            extraction_completion: None,
            peak_throughput: 3.5,
            mean_throughput: 1.25,
            throughput_stability: 0.1,
            total_messages_sent: 42,
            total_energy_spent: 314.0,
            communication_efficiency: 0.5,
            energy_efficiency: 0.004,
            action_staleness_mean: 2.0,
            decision_latency_p50: 1.0,
            decision_latency_p95: 5.0,
            decision_latency_p99: 9.0,
            adaptation_events: vec![],
            corruption_events: vec![],
            scenario_results: None,
        }
    }

    // Before the episode finalizes there is no cached score, so a FinalScore
    // request must answer with a `pending` status rather than a score payload.
    // Both the msgpack (default) and JSON control-socket encodings are checked.
    #[test]
    fn final_score_response_is_pending_before_finalization() {
        let msgpack = build_final_score_response(None, false);
        let parsed: StatusResponse = rmp_serde::from_slice(&msgpack).unwrap();
        assert_eq!(parsed.status, "pending");

        let json = build_final_score_response(None, true);
        let parsed: StatusResponse = serde_json::from_slice(&json).unwrap();
        assert_eq!(parsed.status, "pending");
    }

    // After finalization the response is the exact same serialized EpisodeScore
    // that goes onto the state PUB socket, so the harness deserializes an
    // identical structure carrying the `outcome` and survival fields.
    #[test]
    fn final_score_response_carries_outcome_after_finalization() {
        let score = sample_final_score();

        // msgpack: round-trips back into a typed EpisodeScore.
        let msgpack = build_final_score_response(Some(&score), false);
        let parsed: EpisodeScore = rmp_serde::from_slice(&msgpack).unwrap();
        assert_eq!(parsed.outcome, "win");
        assert_eq!(parsed.survival_ticks, 1234);

        // JSON: parses into a dict that has the `outcome` and survival fields
        // the Python harness keys off of.
        let json = build_final_score_response(Some(&score), true);
        let value: serde_json::Value = serde_json::from_slice(&json).unwrap();
        assert_eq!(value["outcome"], "win");
        assert_eq!(value["survival_ticks"], 1234);
    }
}
