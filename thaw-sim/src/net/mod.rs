pub mod protocol;

use bevy_ecs::prelude::*;
use std::collections::{HashSet, VecDeque};
use std::time::{Duration, Instant};

use crate::config::EpisodeConfig;
use protocol::*;

// -- ZMQ socket resource --
// zmq::Socket contains a raw pointer (*mut c_void) which is not Sync.
// We wrap it in a newtype with an unsafe Sync impl because:
// - All ZMQ operations happen on the main thread in Bevy systems
// - We never share sockets across threads
// - Bevy's NonSend would work but complicates system scheduling

#[derive(Resource)]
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

/// How long an AdvanceTicks request that carries `actions_sent` waits for
/// the action messages it counts before the sim refuses it. Shorter than the
/// Python bridge's 10 s control receive timeout, so the client sees the
/// error rather than its own timeout.
pub const ACTION_WAIT_TIMEOUT: Duration = Duration::from_secs(5);

/// The action socket as consume_actions reads it: messages read ahead by an
/// AdvanceTicks request that waited for them come first, then the socket.
///
/// `received` counts every action message read off the socket since the
/// sim started, well formed or not. It belongs to the process, not the
/// world: a Restore does not reset it, and messages read ahead before a
/// Restore are consumed after it, as they would have been had they stayed in
/// the socket.
#[derive(Resource, Default)]
pub struct ActionInbox {
    pub received: u64,
    pub queued: VecDeque<Vec<u8>>,
}

impl ActionInbox {
    /// The next action message, without waiting: a queued one, else one from
    /// the socket, else None.
    pub fn next(&mut self, socket: &zmq::Socket) -> Option<Vec<u8>> {
        if let Some(message) = self.queued.pop_front() {
            return Some(message);
        }
        match socket.recv_bytes(zmq::DONTWAIT) {
            Ok(message) => {
                self.received += 1;
                Some(message)
            }
            Err(zmq::Error::EAGAIN) => None,
            Err(e) => {
                eprintln!("thaw: action recv error: {}", e);
                None
            }
        }
    }

    /// Read action messages into the queue until `received` reaches
    /// `target`, waiting at most `timeout`. Errors on timeout with the counts.
    pub fn wait_for(
        &mut self,
        socket: &zmq::Socket,
        target: u64,
        timeout: Duration,
    ) -> Result<(), String> {
        let deadline = Instant::now() + timeout;
        while self.received < target {
            let left = deadline.saturating_duration_since(Instant::now());
            let ready = socket
                .poll(zmq::POLLIN, left.as_millis().min(i64::MAX as u128) as i64)
                .map_err(|e| format!("action socket poll: {}", e))?;
            if ready == 0 {
                return Err(format!(
                    "timed out after {:.1}s waiting for action messages: \
                     client sent {}, sim received {}",
                    timeout.as_secs_f64(),
                    target,
                    self.received
                ));
            }
            match socket.recv_bytes(zmq::DONTWAIT) {
                Ok(message) => {
                    self.received += 1;
                    self.queued.push_back(message);
                }
                Err(zmq::Error::EAGAIN) => {}
                Err(e) => return Err(format!("action recv error: {}", e)),
            }
        }
        Ok(())
    }
}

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

/// Where the four sockets bind when no --zmq-* endpoint names one.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum EndpointMode {
    /// Loopback TCP on ports the OS assigns (`tcp://127.0.0.1:*`), so any
    /// number of sims run side by side without choosing ports. The bound
    /// endpoints are announced (see `announce_endpoints`). The default.
    Auto,
    /// `--tcp`: loopback TCP on the fixed ports 9100-9103.
    Tcp,
    /// `--ipc`: the fixed paths ipc:///tmp/thaw-{obs,act,state,ctrl}, the
    /// default before endpoints were assigned per process.
    Ipc,
}

pub struct EndpointOverrides {
    pub obs: Option<String>,
    pub act: Option<String>,
    pub state: Option<String>,
    pub ctrl: Option<String>,
}

/// Messages the observation and state PUB sockets queue per subscriber
/// before dropping. The libzmq default is 1000; a 1000-tick request for four
/// scientists publishes 4000 observations at once.
const PUB_SNDHWM: i32 = 100_000;

pub fn create_zmq_sockets(
    mode: EndpointMode,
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
    // A request's ticks run back to back, so a long AdvanceTicks request
    // publishes its observations and global states in one burst. Queue that
    // many for a subscriber still reading instead of dropping them.
    for (socket, name) in [(&obs_pub, "obs"), (&state_pub, "state")] {
        socket
            .set_sndhwm(PUB_SNDHWM)
            .map_err(|e| format!("set {} sndhwm: {}", name, e))?;
    }

    // Determine endpoints: CLI overrides take precedence, then the mode's
    // defaults. The TCP defaults bind loopback only: the control socket
    // accepts Restore, which replaces the whole world, so it is not exposed
    // to the network unless an explicit --zmq-* endpoint asks for that
    // (for example tcp://0.0.0.0:9103 inside a container).
    let (def_obs, def_act, def_state, def_ctrl) = match mode {
        EndpointMode::Auto => (AUTO_ENDPOINT, AUTO_ENDPOINT, AUTO_ENDPOINT, AUTO_ENDPOINT),
        EndpointMode::Tcp => (
            "tcp://127.0.0.1:9100",
            "tcp://127.0.0.1:9101",
            "tcp://127.0.0.1:9102",
            "tcp://127.0.0.1:9103",
        ),
        EndpointMode::Ipc => (
            "ipc:///tmp/thaw-obs",
            "ipc:///tmp/thaw-act",
            "ipc:///tmp/thaw-state",
            "ipc:///tmp/thaw-ctrl",
        ),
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
    // What was actually bound: a wildcard port resolved to the one the OS
    // gave.
    let obs_ep = bound_endpoint(&obs_pub, obs_ep)?;
    let act_ep = bound_endpoint(&act_pull, act_ep)?;
    let state_ep = bound_endpoint(&state_pub, state_ep)?;
    let ctrl_ep = bound_endpoint(&ctrl_rep, ctrl_ep)?;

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

/// The default endpoint of every socket in `EndpointMode::Auto`.
pub const AUTO_ENDPOINT: &str = "tcp://127.0.0.1:*";

/// The endpoint `socket` is bound to, with a wildcard port resolved. Falls
/// back to `requested` for a transport that reports nothing.
fn bound_endpoint(socket: &zmq::Socket, requested: String) -> Result<String, String> {
    match socket.get_last_endpoint() {
        Ok(Ok(endpoint)) if !endpoint.is_empty() => Ok(endpoint),
        Ok(_) => Ok(requested),
        Err(e) => Err(format!("last endpoint of {}: {}", requested, e)),
    }
}

/// The bound endpoints, as announced on stdout and in --endpoints-file.
#[derive(Debug, Clone, PartialEq, serde::Serialize, serde::Deserialize)]
pub struct AnnouncedEndpoints {
    pub obs: String,
    pub act: String,
    pub state: String,
    pub ctrl: String,
    /// The spectator stream, when --zmq-spectate is given.
    pub spectate: Option<String>,
    pub pid: u32,
}

/// Prefix of the stdout line that announces the endpoints.
pub const ENDPOINTS_LINE_PREFIX: &str = "THAW_ENDPOINTS ";

/// Print the bound endpoints as one `THAW_ENDPOINTS {json}` line on stdout
/// and, with `file`, write the same JSON there. The file is written under a
/// temporary name beside it and renamed, so a reader that sees the file
/// sees all of it.
pub fn announce_endpoints(
    endpoints: &crate::ecs::resources::ZmqEndpoints,
    spectate: Option<&str>,
    file: Option<&std::path::Path>,
) -> Result<AnnouncedEndpoints, String> {
    use std::io::Write;
    let announced = AnnouncedEndpoints {
        obs: endpoints.obs.clone(),
        act: endpoints.act.clone(),
        state: endpoints.state.clone(),
        ctrl: endpoints.ctrl.clone(),
        spectate: spectate.map(str::to_string),
        pid: std::process::id(),
    };
    let json = serde_json::to_string(&announced).map_err(|e| e.to_string())?;
    if let Some(path) = file {
        let mut staging = path.as_os_str().to_owned();
        staging.push(format!(".{}.tmp", announced.pid));
        let staging = std::path::PathBuf::from(staging);
        std::fs::write(&staging, format!("{json}\n"))
            .map_err(|e| format!("write endpoints file {}: {}", staging.display(), e))?;
        std::fs::rename(&staging, path)
            .map_err(|e| format!("write endpoints file {}: {}", path.display(), e))?;
    }
    let mut stdout = std::io::stdout().lock();
    let _ = writeln!(stdout, "{ENDPOINTS_LINE_PREFIX}{json}");
    let _ = stdout.flush();
    Ok(announced)
}

// -- Spectator socket --

/// PUB socket for the spectator stream (`--zmq-spectate`). Kept out of
/// ZmqSockets because it is optional and its consumers (viewers, recorders,
/// the WebSocket bridge) differ from the state socket's: nothing new is ever
/// published on the state socket.
pub struct SpectateSocket(pub zmq::Socket);

// SAFETY: as for ZmqSockets, only Bevy systems on the main thread touch it.
unsafe impl Send for SpectateSocket {}
unsafe impl Sync for SpectateSocket {}

/// Messages queued per subscriber before PUB drops. A fast-forward episode
/// publishes thousands of frames in milliseconds, so the libzmq default of
/// 1000 would drop most of a recording.
const SPECTATE_SNDHWM: i32 = 200_000;
/// How long a closing socket keeps flushing queued frames at exit.
const SPECTATE_LINGER_MS: i32 = 3_000;

/// Bind the spectator PUB socket. `auto` binds loopback TCP on a port the
/// OS assigns. Returns the socket and the endpoint it is bound to.
pub fn create_spectate_socket(endpoint: &str) -> Result<(SpectateSocket, String), String> {
    let endpoint = if endpoint == "auto" {
        AUTO_ENDPOINT
    } else {
        endpoint
    };
    let ctx = zmq::Context::new();
    let socket = ctx
        .socket(zmq::PUB)
        .map_err(|e| format!("failed to create spectate PUB socket: {}", e))?;
    socket
        .set_sndhwm(SPECTATE_SNDHWM)
        .map_err(|e| format!("set spectate sndhwm: {}", e))?;
    socket
        .set_linger(SPECTATE_LINGER_MS)
        .map_err(|e| format!("set spectate linger: {}", e))?;
    socket
        .bind(endpoint)
        .map_err(|e| format!("bind spectate ({}): {}", endpoint, e))?;
    let bound = bound_endpoint(&socket, endpoint.to_string())?;
    println!("thaw: spectator stream on {}", bound);
    Ok((SpectateSocket(socket), bound))
}

// -- Serialization helpers --

pub fn serialize_msgpack<T: serde::Serialize>(value: &T) -> Vec<u8> {
    rmp_serde::to_vec(value).expect("msgpack serialization failed")
}

/// Some opt-in observations contain fields that may appear or disappear from
/// tick to tick. A positional array would shift those fields, so use a map
/// for those episodes. Legacy observations keep their pinned positional bytes.
pub fn serialize_observation(
    value: &Observation,
    use_json: bool,
    maintenance_enabled: bool,
    shared_routes_enabled: bool,
    direct_raw_handoff: bool,
    per_seat_movement_speed: bool,
    interactions_enabled: bool,
) -> Vec<u8> {
    if use_json {
        serialize_json(value)
    } else if value.station_log.is_some()
        || value.raw_cache.is_some()
        || value.research_unlocked.is_some()
        || maintenance_enabled
        || shared_routes_enabled
        || direct_raw_handoff
        || per_seat_movement_speed
        || interactions_enabled
        || value.own_perception_range.is_some()
        || value.own_gather_duration_ticks.is_some()
        || value.own_process_duration_ticks.is_some()
        || value.scenario_item_progress.is_some()
        || value.scenario_structure_progress.is_some()
        || value.scenario_structure_health_progress.is_some()
        || value.scenario_pollution_progress.is_some()
        || value
            .available_actions
            .can_repair
            .iter()
            .any(|target| target.material_item != "building_material")
    {
        rmp_serde::to_vec_named(value).expect("named observation msgpack serialization failed")
    } else {
        serialize_msgpack(value)
    }
}

fn serialize_episode_response(config: &EpisodeConfig, use_json: bool) -> Vec<u8> {
    let response = scientist_registration_response_from_config(config);
    if use_json || config.agents.perception_ranges.is_empty() {
        serialize(&response, use_json)
    } else {
        rmp_serde::to_vec_named(&response).expect("named episode msgpack serialization failed")
    }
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

/// Answer the control requests waiting on the socket.
///
/// Snapshot and Restore need the whole world, which this function does not
/// have. Once the app runs (`manual_step` is `Some`), such a request stops the
/// loop and is returned unanswered; the caller must answer it before the next
/// receive (see `snapshot::serve_world_requests`). During the handshake they
/// are refused here.
pub fn process_control_messages(
    sockets: &ZmqSockets,
    registry: &mut AgentRegistry,
    config: &EpisodeConfig,
    endpoints: &crate::ecs::resources::ZmqEndpoints,
    mut manual_step: Option<&mut crate::ecs::resources::ManualStepController>,
    mut inbox: Option<&mut ActionInbox>,
    final_score: Option<&crate::scoring::EpisodeScore>,
) -> Option<crate::snapshot::WorldRequest> {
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
            Ok(ControlRequest::Register {
                agent_id,
                supported_actions,
            }) => {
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
                } else if !config.map.interactions.is_empty()
                    && !supported_actions
                        .as_ref()
                        .is_some_and(|actions| actions.iter().any(|action| action == "interact"))
                {
                    serialize(
                        &ErrorResponse {
                            status: "error".to_string(),
                            error: format!(
                                "agent_id {} must advertise supported_actions containing interact for this episode",
                                agent_id
                            ),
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
                    serialize_episode_response(config, sockets.use_json)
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
            Ok(ControlRequest::AdvanceTicks {
                count,
                actions_sent,
                observe,
            }) => {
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
                        match (actions_sent, inbox.as_deref_mut()) {
                            // Read ahead every action the client sent before
                            // this request, so the first requested tick
                            // consumes them (issue #292).
                            (Some(sent), Some(inbox)) => {
                                match inbox.wait_for(&sockets.act_pull, sent, ACTION_WAIT_TIMEOUT) {
                                    Ok(()) => {
                                        controller.request(count, observe);
                                        serialize(
                                            &AdvanceTicksResponse {
                                                status: "ok".to_string(),
                                                actions_received: inbox.received,
                                            },
                                            sockets.use_json,
                                        )
                                    }
                                    Err(error) => {
                                        eprintln!("thaw: advance_ticks refused: {}", error);
                                        serialize(
                                            &ErrorResponse {
                                                status: "error".to_string(),
                                                error,
                                            },
                                            sockets.use_json,
                                        )
                                    }
                                }
                            }
                            (Some(_), None) => serialize(
                                &ErrorResponse {
                                    status: "error".to_string(),
                                    error: "actions_sent given but the sim has no action inbox"
                                        .to_string(),
                                },
                                sockets.use_json,
                            ),
                            (None, _) => {
                                controller.request(count, observe);
                                serialize(
                                    &StatusResponse {
                                        status: "ok".to_string(),
                                    },
                                    sockets.use_json,
                                )
                            }
                        }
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
            Ok(ControlRequest::Info) => serialize_episode_response(config, sockets.use_json),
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
            Ok(ControlRequest::Snapshot) if manual_step.is_some() => {
                return Some(crate::snapshot::WorldRequest::Snapshot);
            }
            Ok(ControlRequest::Restore { snapshot }) if manual_step.is_some() => {
                return Some(crate::snapshot::WorldRequest::Restore(snapshot));
            }
            Ok(ControlRequest::Snapshot | ControlRequest::Restore { .. }) => serialize(
                &ErrorResponse {
                    status: "error".to_string(),
                    error: "snapshot and restore are unavailable before the episode starts"
                        .to_string(),
                },
                sockets.use_json,
            ),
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
        // The last Ready reply completes the handshake. Leave any control
        // request already queued behind it for the app, where manual-step
        // and snapshot resources exist. Otherwise an immediate AdvanceTicks
        // can be refused before the app starts.
        if manual_step.is_none() && registry.all_ready() {
            break;
        }
    }
    None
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

    fn observation_with_repair_material(material_item: &str) -> Observation {
        let subsystem = || SubsystemStatus {
            buffer: 1.0,
            buffer_max: 1.0,
            health: 1.0,
            operational: true,
        };
        Observation {
            tick: 1,
            sim_time: 1.0,
            self_state: None,
            last_action_outcome: None,
            available_actions: AvailableActions {
                can_repair: vec![RepairTarget {
                    structure_id: 17,
                    structure_type: "CommRelay".to_string(),
                    position: thaw_protocol::Position2D { x: 1.0, y: 2.0 },
                    health_fraction: 0.5,
                    material_item: material_item.to_string(),
                }],
                ..AvailableActions::default()
            },
            visible_agents: vec![],
            visible_zones: vec![],
            visible_routes: vec![],
            visible_resources: vec![],
            visible_fauna: vec![],
            visible_structures: vec![],
            base_status: BaseStatus {
                integrity: 1.0,
                thermal: subsystem(),
                power: subsystem(),
                biofilter: subsystem(),
                contamination_level: 0.0,
                processing_station: ProcessingStationStatus {
                    total_slots: 1,
                    occupied_slots: 0,
                    operational: true,
                },
                extraction_depot: None,
            },
            messages: vec![],
            events: vec![],
            message_receipts: vec![],
            station_log: None,
            quarantined_until: None,
            team_markers: vec![],
            raw_cache: None,
            shared_routes: vec![],
            research_unlocked: None,
            research_revealed_effects: None,
            own_movement_speed: None,
            own_comm_range: None,
            own_perception_range: None,
            own_gather_duration_ticks: None,
            own_process_duration_ticks: None,
            scenario_item_progress: None,
            scenario_structure_progress: None,
            scenario_structure_health_progress: None,
            scenario_pollution_progress: None,
        }
    }

    #[test]
    fn custom_repair_materials_use_named_msgpack_and_legacy_repairs_stay_positional() {
        let legacy = observation_with_repair_material("building_material");
        let legacy_bytes = serialize_observation(&legacy, false, false, false, false, false, false);
        assert!(matches!(legacy_bytes[0], 0x90..=0x9f | 0xdc | 0xdd));

        let custom = observation_with_repair_material("fuel_rod");
        let custom_bytes = serialize_observation(&custom, false, false, false, false, false, false);
        assert!(matches!(custom_bytes[0], 0x80..=0x8f | 0xde | 0xdf));
        let decoded: Observation = rmp_serde::from_slice(&custom_bytes).unwrap();
        assert_eq!(
            decoded.available_actions.can_repair[0].material_item,
            "fuel_rod"
        );
        assert_eq!(decoded.available_actions.can_repair[0].position.x, 1.0);
        assert_eq!(decoded.available_actions.can_repair[0].health_fraction, 0.5);
    }

    #[test]
    fn per_seat_sight_info_round_trips_in_msgpack_without_ranges() {
        let path =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/level0_1x.toml");
        let mut config = crate::config::loader::load_episode_config(&path).unwrap();
        config.agents.perception_ranges = vec![160.0, 20.0];
        let bytes = serialize_episode_response(&config, false);
        let response: RegistrationResponse = rmp_serde::from_slice(&bytes).unwrap();
        assert_eq!(response.episode.fogged_seat_present, Some(true));
        assert_eq!(response.episode.perception_range, 10000.0);
    }

    #[test]
    fn scientist_episode_response_redacts_hidden_research_effects() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/hidden_research_dev.toml");
        let mut config = crate::config::loader::load_episode_config(&path).unwrap();
        config.agents.perception_ranges = vec![160.0, 20.0];

        let bytes = serialize_episode_response(&config, false);
        let response: RegistrationResponse = rmp_serde::from_slice(&bytes).unwrap();
        let scientist_nodes = response.episode.tech_tree.unwrap()["nodes"]
            .as_array()
            .unwrap()
            .clone();
        let spectator_nodes = registration_response_from_config(&config)
            .episode
            .tech_tree
            .unwrap()["nodes"]
            .as_array()
            .unwrap()
            .clone();

        for id in ["thermal_focus", "power_focus"] {
            let scientist = scientist_nodes
                .iter()
                .find(|node| node["id"] == id)
                .unwrap();
            let spectator = spectator_nodes
                .iter()
                .find(|node| node["id"] == id)
                .unwrap();
            assert_eq!(scientist["hide_effect_until_commit"], true);
            assert!(scientist.get("effect").is_none());
            assert!(scientist.get("effects").is_none());
            assert!(spectator.get("effect").is_some());
        }
    }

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
            total_messages_attempted: 0,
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

    fn no_overrides() -> EndpointOverrides {
        EndpointOverrides {
            obs: None,
            act: None,
            state: None,
            ctrl: None,
        }
    }

    #[test]
    fn final_ready_leaves_queued_advance_for_running_app() {
        let config_path =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/level0_1x.toml");
        let config = crate::config::loader::load_episode_config(&config_path).unwrap();
        let (sockets, endpoints) =
            create_zmq_sockets(EndpointMode::Auto, true, &no_overrides()).unwrap();
        let ctx = zmq::Context::new();
        let client = ctx.socket(zmq::DEALER).unwrap();
        client.set_rcvtimeo(2000).unwrap();
        client.connect(&endpoints.ctrl).unwrap();

        // DEALER can pipeline requests on a REP socket. This puts AdvanceTicks
        // behind the final Ready before the handshake server polls either one.
        client
            .send_multipart([b"".as_slice(), br#"{"type":"ready","agent_id":0}"#], 0)
            .unwrap();
        client
            .send_multipart(
                [b"".as_slice(), br#"{"type":"advance_ticks","count":3}"#],
                0,
            )
            .unwrap();
        assert_ne!(sockets.ctrl_rep.poll(zmq::POLLIN, 2000).unwrap(), 0);

        let mut registry = AgentRegistry::new(1);
        registry.registered.insert(0);
        process_control_messages(
            &sockets,
            &mut registry,
            &config,
            &endpoints,
            None,
            None,
            None,
        );
        assert!(registry.all_ready());
        let ready = client.recv_multipart(0).unwrap();
        assert_eq!(
            serde_json::from_slice::<serde_json::Value>(&ready[1]).unwrap()["status"],
            "ok"
        );

        let mut manual = crate::ecs::resources::ManualStepController::new(true);
        let mut inbox = ActionInbox::default();
        process_control_messages(
            &sockets,
            &mut registry,
            &config,
            &endpoints,
            Some(&mut manual),
            Some(&mut inbox),
            None,
        );
        let advance = client.recv_multipart(0).unwrap();
        assert_eq!(
            serde_json::from_slice::<serde_json::Value>(&advance[1]).unwrap()["status"],
            "ok"
        );
        assert_eq!(manual.pending_ticks, 3);
    }

    // The default mode binds every socket on a loopback port the OS assigns
    // and reports the port it got, so two sims never collide.
    #[test]
    fn auto_mode_binds_distinct_loopback_ports_and_reports_them() {
        let (_a, first) = create_zmq_sockets(EndpointMode::Auto, false, &no_overrides()).unwrap();
        let (_b, second) = create_zmq_sockets(EndpointMode::Auto, false, &no_overrides()).unwrap();
        let mut ports = std::collections::BTreeSet::new();
        for endpoints in [&first, &second] {
            for endpoint in [
                &endpoints.obs,
                &endpoints.act,
                &endpoints.state,
                &endpoints.ctrl,
            ] {
                let port = endpoint
                    .strip_prefix("tcp://127.0.0.1:")
                    .unwrap_or_else(|| panic!("not loopback TCP: {endpoint}"));
                let port: u16 = port.parse().expect("a resolved port");
                assert!(port > 0);
                ports.insert(port);
            }
        }
        assert_eq!(ports.len(), 8, "ports reused: {ports:?}");
    }

    // An explicit endpoint still wins over the mode's default.
    #[test]
    fn overrides_win_over_the_mode() {
        let dir = tempfile::tempdir().unwrap();
        let ctrl = format!("ipc://{}/ctrl", dir.path().display());
        let overrides = EndpointOverrides {
            ctrl: Some(ctrl.clone()),
            ..no_overrides()
        };
        let (_s, endpoints) = create_zmq_sockets(EndpointMode::Auto, false, &overrides).unwrap();
        assert_eq!(endpoints.ctrl, ctrl);
        assert!(endpoints.obs.starts_with("tcp://127.0.0.1:"));
    }

    #[test]
    fn announced_endpoints_file_matches_the_bound_sockets() {
        let dir = tempfile::tempdir().unwrap();
        let file = dir.path().join("endpoints.json");
        let (_s, endpoints) =
            create_zmq_sockets(EndpointMode::Auto, false, &no_overrides()).unwrap();
        let (_spectate, spectate) = create_spectate_socket("auto").unwrap();
        assert!(spectate.starts_with("tcp://127.0.0.1:") && !spectate.ends_with('*'));
        let announced = announce_endpoints(&endpoints, Some(&spectate), Some(&file)).unwrap();
        let read: AnnouncedEndpoints =
            serde_json::from_str(&std::fs::read_to_string(&file).unwrap()).unwrap();
        assert_eq!(read, announced);
        assert_eq!(read.ctrl, endpoints.ctrl);
        assert_eq!(read.spectate.as_deref(), Some(spectate.as_str()));
        assert_eq!(read.pid, std::process::id());
        // Only the file itself is left, not the staging copy.
        assert_eq!(std::fs::read_dir(dir.path()).unwrap().count(), 1);
    }
}
