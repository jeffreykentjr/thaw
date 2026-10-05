//! The message side channel and the wire bytes of runs without messages,
//! on the real schedule.
//!
//! Each test builds the app the binary builds, sends actions over the real
//! action socket and reads the observations off the real observation socket,
//! in MessagePack or JSON as the test asks.

use super::*;
use std::collections::BTreeMap;
use std::path::Path;

use thaw_protocol::PingKind;
use thaw_sim::config::{EpisodeConfig, Position2D};
use thaw_sim::ecs::components::*;
use thaw_sim::net::ZmqSockets;

struct Wire {
    app: App,
    act: zmq::Socket,
    obs: zmq::Socket,
    ctrl: zmq::Socket,
    agents: usize,
    use_json: bool,
    /// Action messages sent on the action socket so far.
    sent: u64,
    metrics: PathBuf,
    _ctx: zmq::Context,
    _dir: tempfile::TempDir,
}

fn load_config(name: &str) -> EpisodeConfig {
    let path = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../episodes")
        .join(format!("{name}.toml"));
    load_episode_config(&path).expect("episode config loads")
}

fn zone_center(config: &EpisodeConfig, zone: u32) -> Position2D {
    config
        .map
        .zones
        .iter()
        .find(|z| z.zone_id == zone)
        .map(|z| z.position)
        .expect("zone exists")
}

impl Wire {
    fn new(config: EpisodeConfig, use_json: bool, manual_step: bool) -> Wire {
        let dir = tempfile::tempdir().expect("tempdir");
        let endpoint = |kind: &str| Some(format!("ipc://{}/{kind}", dir.path().display()));
        let overrides = net::EndpointOverrides {
            obs: endpoint("obs"),
            act: endpoint("act"),
            state: endpoint("state"),
            ctrl: endpoint("ctrl"),
        };
        let (sockets, endpoints) =
            net::create_zmq_sockets(net::EndpointMode::Auto, use_json, &overrides)
                .expect("sockets bind");
        let agents = config.agents.count as usize;
        let metrics = dir.path().join("metrics.bin");

        let mut app = App::new();
        app.insert_resource(net::AgentRegistry::new(config.agents.count));
        insert_sim_resources(&mut app, config, false, manual_step);
        app.insert_resource(sockets);
        app.insert_resource(endpoints);
        app.insert_resource(thaw_sim::scoring::MetricsLog::new(&metrics).expect("metrics log"));
        add_sim_systems(&mut app);
        app.world_mut().run_schedule(Startup);

        let ctx = zmq::Context::new();
        let act = ctx.socket(zmq::PUSH).expect("push");
        act.connect(overrides.act.as_deref().unwrap())
            .expect("connect act");
        let obs = ctx.socket(zmq::SUB).expect("sub");
        obs.connect(overrides.obs.as_deref().unwrap())
            .expect("connect obs");
        obs.set_subscribe(b"").expect("subscribe");
        obs.set_rcvtimeo(3000).expect("rcvtimeo");
        let ctrl = ctx.socket(zmq::REQ).expect("req");
        ctrl.connect(overrides.ctrl.as_deref().unwrap())
            .expect("connect ctrl");
        // Let the subscription reach the publisher before the first tick.
        std::thread::sleep(Duration::from_millis(200));
        Wire {
            app,
            act,
            obs,
            ctrl,
            agents,
            use_json,
            sent: 0,
            metrics,
            _ctx: ctx,
            _dir: dir,
        }
    }

    fn world(&mut self) -> &mut World {
        self.app.world_mut()
    }

    fn tick_now(&self) -> u64 {
        self.app.world().resource::<SimClock>().tick
    }

    fn encode<T: serde::Serialize>(&self, value: &T) -> Vec<u8> {
        net::serialize(value, self.use_json)
    }

    /// Put actions on the action socket without running a tick.
    fn send(&mut self, actions: &[(u32, Action)]) {
        for (agent, action) in actions {
            let mut message = agent.to_le_bytes().to_vec();
            message.extend(self.encode(action));
            self.act.send(message, 0).expect("send action");
            self.sent += 1;
        }
    }

    /// Wait until the sim can read every action sent so far.
    fn settle(&mut self) {
        let target = self.sent;
        let world = self.app.world_mut();
        world.resource_scope(|world, mut inbox: Mut<net::ActionInbox>| {
            let sockets = world.resource::<ZmqSockets>();
            inbox
                .wait_for(&sockets.act_pull, target, Duration::from_secs(3))
                .expect("actions arrive");
        });
    }

    /// Run one tick with `actions` read before it starts. Returns the
    /// observation payloads of that tick, by agent.
    fn tick(&mut self, actions: &[(u32, Action)]) -> BTreeMap<u32, Vec<u8>> {
        self.send(actions);
        self.settle();
        self.world().run_schedule(FixedUpdate);
        self.observations()
    }

    /// The observation payloads the last tick published, by agent.
    fn observations(&mut self) -> BTreeMap<u32, Vec<u8>> {
        let tick = self.tick_now();
        let mut messages = BTreeMap::new();
        while messages.len() < self.agents {
            let message = self.obs.recv_bytes(0).expect("observation arrives");
            let agent = u32::from_le_bytes(message[0..4].try_into().unwrap());
            let obs_tick = u64::from_le_bytes(message[4..12].try_into().unwrap());
            if obs_tick == tick {
                messages.insert(agent, message[12..].to_vec());
            }
        }
        messages
    }

    /// Decode an observation or a control reply. The tests that decode use
    /// JSON: positional MessagePack does not round-trip an observation whose
    /// agent is on a route, because `AgentLocationInfo` skips its absent
    /// fields.
    fn decode<T: serde::de::DeserializeOwned>(&self, payload: &[u8]) -> T {
        if self.use_json {
            serde_json::from_slice(payload).expect("payload decodes")
        } else {
            rmp_serde::from_slice(payload).expect("payload decodes")
        }
    }

    /// Send one control request and run the Update schedule until the
    /// reply arrives.
    fn control(&mut self, request: &thaw_protocol::ControlRequest) -> Vec<u8> {
        self.ctrl
            .send(self.encode(request), 0)
            .expect("send control request");
        for _ in 0..500 {
            self.world().run_schedule(Update);
            if self.ctrl.poll(zmq::POLLIN, 5).expect("poll") > 0 {
                return self.ctrl.recv_bytes(0).expect("reply");
            }
        }
        panic!("no reply to {request:?}");
    }
}

use thaw_sim::net::protocol::Observation;

/// 64-bit FNV-1a over length-prefixed chunks.
fn fnv(chunks: &[Vec<u8>]) -> u64 {
    let mut hash: u64 = 0xcbf2_9ce4_8422_2325;
    for chunk in chunks {
        for byte in (chunk.len() as u64)
            .to_le_bytes()
            .iter()
            .chain(chunk.iter())
        {
            hash ^= u64::from(*byte);
            hash = hash.wrapping_mul(0x0100_0000_01b3);
        }
    }
    hash
}

/// The wire bytes of a 300-tick run without messages: every observation of
/// both scientists, the episode info and the final score, in one encoding.
/// Agent 0 walks to zone 1 and later to zone 2, agent 1 to zone 3, so node
/// distances, and with them the estimate noise, change every tick.
fn run_without_messages(use_json: bool) -> (u64, u64, u64) {
    let mut config = load_config("econ_m133_b50_1x");
    config.max_ticks = Some(300);
    let registration = net::protocol::registration_response_from_config(&config);
    let info_bytes = net::serialize(&registration, use_json);
    let script: BTreeMap<u64, Vec<(u32, Action)>> = BTreeMap::from([
        (
            1,
            vec![
                (
                    0,
                    Action::Move {
                        target: zone_center(&config, 1),
                    },
                ),
                (
                    1,
                    Action::Move {
                        target: zone_center(&config, 3),
                    },
                ),
            ],
        ),
        (
            180,
            vec![(
                0,
                Action::Move {
                    target: zone_center(&config, 2),
                },
            )],
        ),
    ]);
    let mut wire = Wire::new(config, use_json, false);
    let mut observations = Vec::new();
    while wire.tick_now() < 300 {
        let next = wire.tick_now() + 1;
        let actions = script.get(&next).cloned().unwrap_or_default();
        for (_, payload) in wire.tick(&actions) {
            observations.push(payload);
        }
    }
    let score = wire
        .world()
        .get_resource::<thaw_sim::scoring::EpisodeOutcome>()
        .expect("the episode ended at max_ticks")
        .score
        .clone();
    let score_bytes = net::build_final_score_response(Some(&score), use_json);
    (fnv(&observations), fnv(&[info_bytes]), fnv(&[score_bytes]))
}

/// Recorded on the build before the message side channel (`fab111e4`). A
/// run that sends no message and sets no new config field must keep every
/// byte: observations, episode info and score, in MessagePack and in JSON.
#[test]
fn wire_bytes_without_messages_match_the_build_before_the_side_channel() {
    const MSGPACK: (u64, u64, u64) = (
        7074667081782014554,
        123579151102539740,
        15045596976548422046,
    );
    const JSON: (u64, u64, u64) = (
        18159673442689585072,
        5151718734335083976,
        428896781362825368,
    );
    assert_eq!(run_without_messages(false), MSGPACK, "msgpack");
    assert_eq!(run_without_messages(true), JSON, "json");
}

// -- The message side channel --

fn send(target: MessageTarget, payload: MessagePayload) -> Action {
    Action::SendMessage {
        message: thaw_sim::ecs::components::Message {
            sender: 99,
            tick: 0,
            payload,
        },
        target,
    }
}

fn sighting(config: &EpisodeConfig, zone: u32) -> MessagePayload {
    MessagePayload::ResourceSighting {
        position: zone_center(config, zone),
        resource_type: ResourceType::CryoCrystal,
        quantity: 40.0,
    }
}

fn note(bytes: usize) -> MessagePayload {
    MessagePayload::Note {
        text: "n".repeat(bytes),
    }
}

impl Wire {
    fn observe(&mut self, actions: &[(u32, Action)]) -> BTreeMap<u32, Observation> {
        let payloads = self.tick(actions);
        payloads
            .iter()
            .map(|(agent, payload)| (*agent, self.decode(payload)))
            .collect()
    }

    /// Run empty ticks until `done` holds for the observations, at most
    /// `limit` ticks. Returns the last observations.
    fn run_until(
        &mut self,
        limit: u64,
        done: impl Fn(&BTreeMap<u32, Observation>) -> bool,
    ) -> BTreeMap<u32, Observation> {
        for _ in 0..limit {
            let observations = self.observe(&[]);
            if done(&observations) {
                return observations;
            }
        }
        panic!("condition not reached within {limit} ticks");
    }

    /// The metrics record of `tick`.
    fn metrics_at(&self, tick: u64) -> thaw_sim::scoring::TickMetrics {
        let bytes = std::fs::read(&self.metrics).expect("metrics log");
        let mut at = 0;
        while at + 4 <= bytes.len() {
            let len = u32::from_le_bytes(bytes[at..at + 4].try_into().unwrap()) as usize;
            let record: thaw_sim::scoring::TickMetrics =
                rmp_serde::from_slice(&bytes[at + 4..at + 4 + len]).expect("record");
            at += 4 + len;
            if record.tick == tick {
                return record;
            }
        }
        panic!("no metrics record for tick {tick}");
    }

    fn counters(&self) -> LifetimeCounters {
        self.app.world().resource::<LifetimeCounters>().clone()
    }

    fn receipts_pending(&self) -> bool {
        !self.app.world().resource::<MessageReceipts>().is_empty()
    }
}

fn in_zone(obs: &Observation, zone: u32) -> bool {
    let location = &obs.self_state.as_ref().unwrap().location;
    location.kind == "in_zone" && location.zone_id == Some(zone)
}

fn route_progress(obs: &Observation) -> f32 {
    let location = &obs.self_state.as_ref().unwrap().location;
    assert_eq!(location.kind, "on_route", "{location:?}");
    location.progress.unwrap()
}

/// A scientist part way along a route sends a message and keeps moving: its
/// route progress grows on the send tick and after it, its outcome is still
/// the move's, and the message reaches the teammate that tick.
#[test]
fn a_scientist_keeps_moving_while_it_sends() {
    let config = load_config("econ_m133_b50_1x");
    let to_zone_3 = Action::Move {
        target: zone_center(&config, 3),
    };
    let payload = sighting(&config, 3);
    let mut wire = Wire::new(config, true, false);
    wire.observe(&[(0, to_zone_3)]);
    let before = wire.run_until(400, |obs| {
        obs[&0].self_state.as_ref().unwrap().location.kind == "on_route"
            && route_progress(&obs[&0]) > 0.2
    });
    let progress = route_progress(&before[&0]);
    let outcome_before = before[&0].last_action_outcome.clone().unwrap();

    let sent = wire.observe(&[(0, send(MessageTarget::Agent(1), payload))]);
    let tick = wire.tick_now();
    let during = route_progress(&sent[&0]);
    assert!(during > progress, "progress {progress} -> {during}");
    let outcome = sent[&0].last_action_outcome.clone().unwrap();
    assert_eq!(outcome.action_submitted.action_type, "move");
    assert_eq!(outcome.action_executed.action_type, "move");
    assert_eq!(outcome.result, outcome_before.result);
    assert_eq!(sent[&0].message_receipts.len(), 1);
    assert_eq!(sent[&0].message_receipts[0].status, "delivered");
    assert_eq!(sent[&0].message_receipts[0].delivered_to, vec![1]);
    assert_eq!(sent[&1].messages.len(), 1);
    assert_eq!(sent[&1].messages[0].sender, 0);
    assert_eq!(sent[&1].messages[0].tick, tick);

    let mut last = during;
    for _ in 0..20 {
        let next = route_progress(&wire.observe(&[])[&0]);
        assert!(next > last, "progress {last} -> {next}");
        last = next;
    }
}

/// A gather in flight completes while its scientist sends a message on
/// every tick of it.
#[test]
fn a_gather_in_flight_completes_while_its_scientist_sends() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.max = 100;
    let payload = sighting(&config, 2);
    let to_zone_2 = Action::Move {
        target: zone_center(&config, 2),
    };
    let mut wire = Wire::new(config, true, false);
    wire.observe(&[(0, to_zone_2)]);
    let arrived = wire.run_until(400, |obs| in_zone(&obs[&0], 2));
    let node = arrived[&0]
        .available_actions
        .can_gather
        .first()
        .expect("a node to gather in zone 2")
        .node_id;
    let started = wire.observe(&[(
        0,
        Action::Gather {
            resource_node: node,
        },
    )]);
    assert_eq!(
        started[&0].last_action_outcome.as_ref().unwrap().result,
        "started"
    );
    let mut sends = 0;
    for _ in 0..100 {
        let obs = wire.observe(&[(0, send(MessageTarget::Broadcast, payload.clone()))]);
        sends += 1;
        assert_eq!(obs[&0].message_receipts.len(), 1);
        let outcome = obs[&0].last_action_outcome.clone().unwrap();
        assert_eq!(outcome.action_submitted.action_type, "gather");
        if outcome.result == "success" {
            let inventory = &obs[&0].self_state.as_ref().unwrap().inventory;
            assert!(inventory.iter().any(|slot| slot.item_type.is_some()));
            assert!(sends > 1);
            return;
        }
        assert_eq!(outcome.result, "pending", "{outcome:?}");
    }
    panic!("the gather did not complete");
}

/// One tick, three sends from one scientist: a 120-byte note that fits (8
/// units of the 10), a coordination request the remaining 2 units cannot
/// cover, and a 121-byte note. Attempted 3, charged 1, with receipts
/// `delivered`, `no_bandwidth` and `too_long`, in the observation, the
/// metrics log and the score.
#[test]
fn attempted_charged_and_delivered_are_counted_apart() {
    let mut config = load_config("econ_m133_b50_1x");
    config.max_ticks = Some(3);
    let request = MessagePayload::CoordinationRequest {
        task: "haul".into(),
        position: zone_center(&config, 1),
        needed_agents: 1,
    };
    let mut wire = Wire::new(config, true, false);
    wire.observe(&[]);
    let obs = wire.observe(&[
        (0, send(MessageTarget::Broadcast, note(120))),
        (0, send(MessageTarget::Agent(1), request)),
        (0, send(MessageTarget::Agent(1), note(121))),
    ]);
    let tick = wire.tick_now();
    let receipts = &obs[&0].message_receipts;
    let summary: Vec<(&str, &str, u32)> = receipts
        .iter()
        .map(|r| (r.kind.as_str(), r.status.as_str(), r.cost))
        .collect();
    assert_eq!(
        summary,
        vec![
            ("Note", "delivered", 8),
            ("CoordinationRequest", "no_bandwidth", 0),
            ("Note", "too_long", 0),
        ]
    );
    assert!(receipts.iter().all(|r| r.tick == tick));
    assert_eq!(receipts[0].delivered_to, vec![1]);
    assert!(receipts[1].delivered_to.is_empty());
    assert_eq!(obs[&0].self_state.as_ref().unwrap().bandwidth_remaining, 2);
    assert_eq!(obs[&1].messages.len(), 1);
    assert!(obs[&1].message_receipts.is_empty());

    let metrics = wire.metrics_at(tick);
    let agent = |id: u32| {
        metrics
            .per_agent
            .iter()
            .find(|a| a.agent_id == id)
            .unwrap()
            .clone()
    };
    assert_eq!(agent(0).messages_sent, 1);
    assert_eq!(agent(0).bandwidth_used, 8);
    assert_eq!(agent(1).messages_received, 1);
    assert_eq!(agent(1).messages_sent, 0);

    wire.observe(&[]);
    let score = wire
        .world()
        .get_resource::<thaw_sim::scoring::EpisodeOutcome>()
        .expect("the episode ended")
        .score
        .clone();
    assert_eq!(score.total_messages_attempted, 3);
    assert_eq!(score.total_messages_sent, 1);
    let json: serde_json::Value = serde_json::to_value(&score).unwrap();
    assert_eq!(json["total_messages_attempted"], 3);
}

/// Six sightings in one tick against a budget of 10: five go (2 units
/// each), in the order sent, and the sixth is `no_bandwidth`. Every one is
/// queued; none replaces another as actions in one tick do.
#[test]
fn sends_in_one_tick_go_until_the_budget_runs_out() {
    let config = load_config("econ_m133_b50_1x");
    let payload = sighting(&config, 4);
    let mut wire = Wire::new(config, true, false);
    let obs = wire.observe(
        &(0..6)
            .map(|_| (1, send(MessageTarget::Broadcast, payload.clone())))
            .collect::<Vec<_>>(),
    );
    let statuses: Vec<&str> = obs[&1]
        .message_receipts
        .iter()
        .map(|r| r.status.as_str())
        .collect();
    assert_eq!(
        statuses,
        vec![
            "delivered",
            "delivered",
            "delivered",
            "delivered",
            "delivered",
            "no_bandwidth"
        ]
    );
    assert_eq!(obs[&0].messages.len(), 5);
    assert_eq!(obs[&1].self_state.as_ref().unwrap().bandwidth_remaining, 0);
    assert_eq!(wire.counters().total_messages_attempted, 6);
    assert_eq!(wire.counters().total_messages_sent, 5);
}

/// A targeted message to a teammate out of comm range is `out_of_range`,
/// is charged and is not delivered. A message to itself or to an agent that
/// does not exist is `invalid_target` and costs nothing.
#[test]
fn out_of_range_is_charged_and_an_invalid_target_is_not() {
    let mut config = load_config("econ_m133_b50_1x");
    // The comm range floors at the shortest route (72); zone 3 is 95 from
    // the outpost, where agent 1 stays.
    config.params.comm_base_range = 10.0;
    let payload = sighting(&config, 3);
    let to_zone_3 = Action::Move {
        target: zone_center(&config, 3),
    };
    let mut wire = Wire::new(config, true, false);
    wire.observe(&[(0, to_zone_3)]);
    wire.run_until(400, |obs| in_zone(&obs[&0], 3));
    let obs = wire.observe(&[
        (0, send(MessageTarget::Agent(1), payload.clone())),
        (0, send(MessageTarget::Agent(0), payload.clone())),
        (0, send(MessageTarget::Agent(7), payload.clone())),
        (0, send(MessageTarget::Broadcast, payload)),
    ]);
    let summary: Vec<(&str, u32, Vec<u32>)> = obs[&0]
        .message_receipts
        .iter()
        .map(|r| (r.status.as_str(), r.cost, r.delivered_to.clone()))
        .collect();
    assert_eq!(
        summary,
        vec![
            ("out_of_range", 2, vec![]),
            ("invalid_target", 0, vec![]),
            ("invalid_target", 0, vec![]),
            ("delivered", 2, vec![]),
        ]
    );
    assert!(obs[&1].messages.is_empty());
    assert_eq!(obs[&0].self_state.as_ref().unwrap().bandwidth_remaining, 6);
    assert_eq!(wire.counters().total_messages_sent, 2);
    assert_eq!(wire.counters().total_messages_attempted, 4);
}

#[test]
fn optional_range_limit_filters_offers_direct_sends_and_broadcasts() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.count = 3;
    config.agents.bandwidth.range_limit = Some(30.0);
    let mut wire = Wire::new(config, true, false);
    let world = wire.world();
    let mut agents = world.query::<(&AgentId, &mut Position)>();
    for (id, mut position) in agents.iter_mut(world) {
        position.0.x = match id.0 {
            0 => 0.0,
            1 => 20.0,
            2 => 60.0,
            _ => unreachable!(),
        };
        position.0.y = 0.0;
    }

    let observations = wire.observe(&[
        (0, send(MessageTarget::Agent(1), note(1))),
        (0, send(MessageTarget::Agent(2), note(2))),
        (0, send(MessageTarget::Broadcast, note(3))),
    ]);
    assert_eq!(
        observations[&0]
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range,
        vec![1]
    );
    let receipts = &observations[&0].message_receipts;
    assert_eq!(
        receipts
            .iter()
            .map(|r| r.status.as_str())
            .collect::<Vec<_>>(),
        ["delivered", "out_of_range", "delivered"]
    );
    assert_eq!(
        receipts.iter().map(|r| r.cost).collect::<Vec<_>>(),
        [1, 1, 1]
    );
    assert_eq!(
        receipts
            .iter()
            .map(|r| r.delivered_to.clone())
            .collect::<Vec<_>>(),
        [vec![1], vec![], vec![1]]
    );
    assert_eq!(observations[&1].messages.len(), 2);
    assert!(observations[&2].messages.is_empty());
}

#[test]
fn pollution_reduces_radio_reach_and_the_offer_matches_delivery() {
    let mut config = load_config("econ_m133_b50_1x");
    config.params.comm_base_range = 240.0;
    config.params.extraction_pollution_per_gather = Some(0.5);
    config.params.pollution_signal_loss = Some(0.75);
    let mut wire = Wire::new(config, true, false);
    {
        let world = wire.world();
        let mut agents = world.query::<(&AgentId, &mut Position)>();
        for (id, mut position) in agents.iter_mut(world) {
            position.0 = Position2D {
                x: if id.0 == 0 { 0.0 } else { 180.0 },
                y: 0.0,
            };
        }
    }

    let clean = wire.observe(&[]);
    assert_eq!(
        clean[&0]
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range,
        vec![1]
    );

    wire.world()
        .resource_mut::<thaw_sim::ecs::resources::ExtractionPollution>()
        .change(0, 1.0);
    let polluted = wire.observe(&[(0, send(MessageTarget::Agent(1), note(1)))]);
    assert!(
        polluted[&0]
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range
            .is_empty()
    );
    assert_eq!(polluted[&0].message_receipts[0].status, "out_of_range");
    assert!(polluted[&1].messages.is_empty());

    let mut unset = load_config("econ_m133_b50_1x");
    unset.params.comm_base_range = 240.0;
    unset.params.extraction_pollution_per_gather = Some(0.5);
    // Pollution can exist while signal loss remains disabled.
    let mut control = Wire::new(unset, true, false);
    {
        let world = control.world();
        let mut agents = world.query::<(&AgentId, &mut Position)>();
        for (id, mut position) in agents.iter_mut(world) {
            position.0 = Position2D {
                x: if id.0 == 0 { 0.0 } else { 180.0 },
                y: 0.0,
            };
        }
        world
            .resource_mut::<thaw_sim::ecs::resources::ExtractionPollution>()
            .change(0, 1.0);
    }
    let unchanged = control.observe(&[(0, send(MessageTarget::Agent(1), note(1)))]);
    assert_eq!(
        unchanged[&0]
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range,
        vec![1]
    );
    assert_eq!(unchanged[&0].message_receipts[0].status, "delivered");
}

#[test]
fn scheduled_weather_reduces_radio_reach_and_restores_the_same_schedule() {
    let mut config = load_config("econ_m133_b50_1x");
    config.params.comm_base_range = 240.0;
    config.weather = Some(thaw_sim::config::WeatherConfig {
        events: vec![thaw_sim::config::WeatherEventConfig {
            start_tick: 2,
            end_tick: 4,
            zone_id: None,
            route_ids: vec![],
            energy_regen_multiplier: None,
            resource_regrowth_multiplier: None,
            thaw_delta_per_tick: None,
            comm_range_multiplier: Some(0.25),
            travel_speed_multiplier: None,
            energy_drain_per_tick: None,
            pollution_delta_per_tick: None,
        }],
    });
    let mut wire = Wire::new(config.clone(), true, false);
    {
        let world = wire.world();
        let mut agents = world.query::<(&AgentId, &mut Position)>();
        for (id, mut position) in agents.iter_mut(world) {
            position.0 = Position2D {
                x: if id.0 == 0 { 0.0 } else { 180.0 },
                y: 0.0,
            };
        }
    }

    let clear = wire.tick(&[]);
    let clear: Observation = wire.decode(&clear[&0]);
    assert_eq!(
        clear
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range,
        vec![1]
    );
    let snapshot = thaw_sim::snapshot::save_world(wire.world()).expect("save before storm");

    let storm = wire.tick(&[(0, send(MessageTarget::Agent(1), note(1)))]);
    let storm_zero: Observation = wire.decode(&storm[&0]);
    let storm_one: Observation = wire.decode(&storm[&1]);
    assert!(
        storm_zero
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range
            .is_empty()
    );
    assert_eq!(storm_zero.message_receipts[0].status, "out_of_range");
    assert!(storm_one.messages.is_empty());
    assert_eq!(
        storm_zero
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == config.outpost.zone_id)
            .unwrap()
            .weather_active,
        Some(true)
    );

    let mut restored = Wire::new(config, true, false);
    thaw_sim::snapshot::load_world(restored.world(), &snapshot).expect("restore before storm");
    let replay = restored.tick(&[(0, send(MessageTarget::Agent(1), note(1)))]);
    assert_eq!(replay, storm);
}

#[test]
fn spillover_into_a_zone_reduces_the_seats_radio_reach_there() {
    let mut config = load_config("route_phased");
    config.params.comm_base_range = 240.0;
    config.params.extraction_pollution_per_gather = Some(0.5);
    config.params.extraction_pollution_spread_per_tick = Some(0.5);
    config.params.pollution_signal_loss = Some(0.75);
    let mut wire = Wire::new(config, true, false);
    {
        let world = wire.world();
        let mut agents = world.query::<(&AgentId, &mut Position)>();
        for (id, mut position) in agents.iter_mut(world) {
            position.0 = Position2D {
                x: if id.0 == 0 { 0.0 } else { 220.0 },
                y: 0.0,
            };
        }
    }

    let clean = wire.observe(&[]);
    assert_eq!(
        clean[&0]
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range,
        vec![1]
    );
    wire.world()
        .resource_mut::<thaw_sim::ecs::resources::ExtractionPollution>()
        .change(1, 0.8);

    let after_spread = wire.observe(&[]);
    assert!(
        wire.app
            .world()
            .resource::<thaw_sim::ecs::resources::ExtractionPollution>()
            .level(0)
            > 0.0,
        "pollution should spread from the connected source zone into zone 0"
    );
    assert!(
        after_spread[&0]
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range
            .is_empty()
    );
}

#[test]
fn delayed_range_limited_delivery_replays_after_snapshot() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.range_limit = Some(30.0);
    config.agents.bandwidth.delivery_delay_ticks = 2;
    let mut wire = Wire::new(config.clone(), true, false);
    let world = wire.world();
    let mut agents = world.query::<(&AgentId, &mut Position)>();
    for (id, mut position) in agents.iter_mut(world) {
        position.0.x = if id.0 == 0 { 0.0 } else { 20.0 };
        position.0.y = 0.0;
    }
    let queued = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(queued[&0].message_receipts[0].status, "queued");
    assert!(queued[&1].messages.is_empty());
    let snapshot = thaw_sim::snapshot::save_world(wire.world()).expect("save queued message");
    let snapshot = thaw_sim::snapshot::WorldSnapshot::from_bytes(&snapshot.to_bytes())
        .expect("decode snapshot");

    let continue_run = |wire: &mut Wire| {
        let waiting = wire.observe(&[]);
        assert!(waiting[&1].messages.is_empty());
        let arrived = wire.observe(&[]);
        assert_eq!(arrived[&0].message_receipts[0].status, "delivered");
        assert_eq!(arrived[&0].message_receipts[0].delivered_at_tick, Some(3));
        assert_eq!(arrived[&0].message_receipts[0].delivered_to, vec![1]);
        assert_eq!(arrived[&1].messages.len(), 1);
        serde_json::to_value((&arrived[&0].message_receipts, &arrived[&1].messages)).unwrap()
    };
    let original = continue_run(&mut wire);
    let mut restored = Wire::new(config.clone(), true, false);
    thaw_sim::snapshot::load_world(restored.world(), &snapshot).expect("restore queued message");
    assert_eq!(continue_run(&mut restored), original);

    let mut moved = Wire::new(config, true, false);
    let world = moved.world();
    let mut agents = world.query::<(&AgentId, &mut Position)>();
    for (id, mut position) in agents.iter_mut(world) {
        position.0.x = if id.0 == 0 { 0.0 } else { 20.0 };
        position.0.y = 0.0;
    }
    moved.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    let world = moved.world();
    let mut agents = world.query::<(&AgentId, &mut Position)>();
    for (id, mut position) in agents.iter_mut(world) {
        if id.0 == 1 {
            position.0.x = 60.0;
        }
    }
    moved.observe(&[]);
    let arrived = moved.observe(&[]);
    assert_eq!(arrived[&0].message_receipts[0].status, "out_of_range");
    assert!(arrived[&1].messages.is_empty());
}

/// Receipts reach the sender's observation on the send tick and the
/// resource is empty afterwards, so a snapshot has nothing of them: a world
/// saved after a tick with messages restores and runs on.
#[test]
fn receipts_are_drained_the_same_tick_and_left_out_of_snapshots() {
    let config = load_config("econ_m133_b50_1x");
    let payload = sighting(&config, 1);
    let mut wire = Wire::new(config, true, false);
    let obs = wire.observe(&[(0, send(MessageTarget::Broadcast, payload))]);
    assert_eq!(obs[&0].message_receipts.len(), 1);
    assert!(!wire.receipts_pending());
    let next = wire.observe(&[]);
    assert!(next[&0].message_receipts.is_empty());
    assert!(next[&1].messages.is_empty());

    let snapshot = thaw_sim::snapshot::save_world(wire.world()).expect("save");
    let bytes = snapshot.to_bytes();
    let text = String::from_utf8_lossy(&bytes);
    assert!(!text.contains("receipt"), "a receipt field in the snapshot");
    thaw_sim::snapshot::load_world(wire.world(), &snapshot).expect("restore");
    wire.observe(&[]);
}

#[test]
fn delayed_message_arrives_at_its_due_tick_and_survives_restore() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.delivery_delay_ticks = 2;
    let mut wire = Wire::new(config.clone(), true, false);
    wire.spectate(1);
    let sent = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(wire.tick_now(), 1);
    assert_eq!(sent[&0].message_receipts.len(), 1);
    assert_eq!(sent[&0].message_receipts[0].status, "queued");
    assert_eq!(sent[&0].message_receipts[0].tick, 1);
    assert_eq!(sent[&0].message_receipts[0].cost, 1);
    assert!(sent[&1].messages.is_empty());
    assert_eq!(wire.frame(1).messages[0].receipt.status, "queued");
    assert!(
        wire.frame(1)
            .events
            .iter()
            .all(|event| event["event_type"] != "message_delivery")
    );

    let snapshot = thaw_sim::snapshot::save_world(wire.world()).expect("save delayed world");
    let snapshot = thaw_sim::snapshot::WorldSnapshot::from_bytes(&snapshot.to_bytes())
        .expect("decode delayed world snapshot");
    assert_eq!(snapshot.resources.delayed_messages.pending.len(), 1);
    assert_eq!(snapshot.resources.delayed_messages.pending[0].due_tick, 3);
    assert!(!wire.receipts_pending());

    let waiting = wire.observe(&[]);
    assert_eq!(wire.tick_now(), 2);
    assert!(waiting[&0].message_receipts.is_empty());
    assert!(waiting[&1].messages.is_empty());
    assert!(
        wire.frame(2)
            .events
            .iter()
            .all(|event| event["event_type"] != "message_delivery")
    );
    let arrived = wire.observe(&[]);
    assert_eq!(wire.tick_now(), 3);
    assert_eq!(arrived[&1].messages.len(), 1);
    assert_eq!(arrived[&1].messages[0].tick, 1);
    let final_receipt = &arrived[&0].message_receipts[0];
    assert_eq!(final_receipt.status, "delivered");
    assert_eq!(final_receipt.cost, 0);
    assert_eq!(final_receipt.tick, 1);
    assert_eq!(final_receipt.delivered_at_tick, Some(3));
    assert_eq!(final_receipt.delivered_to, vec![1]);
    let delivery_events: Vec<_> = wire
        .frame(3)
        .events
        .into_iter()
        .filter(|event| event["event_type"] == "message_delivery")
        .collect();
    assert_eq!(delivery_events.len(), 1);
    assert_eq!(delivery_events[0]["tick"], 3);
    assert_eq!(delivery_events[0]["data"]["sent_tick"], 1);
    assert_eq!(
        delivery_events[0]["data"]["delivered_to"],
        serde_json::json!([1])
    );
    assert!(wire.world().resource::<DelayedMessages>().is_empty());

    let mut restored = Wire::new(config, true, false);
    thaw_sim::snapshot::load_world(restored.world(), &snapshot).expect("restore delayed world");
    let restored_waiting = restored.observe(&[]);
    let restored_arrived = restored.observe(&[]);
    assert!(restored_waiting[&1].messages.is_empty());
    assert_eq!(
        serde_json::to_value(&restored_arrived[&0].message_receipts).unwrap(),
        serde_json::to_value(&arrived[&0].message_receipts).unwrap()
    );
    assert_eq!(
        serde_json::to_value(&restored_arrived[&1].messages).unwrap(),
        serde_json::to_value(&arrived[&1].messages).unwrap()
    );
}

#[test]
fn zero_transport_delay_still_delivers_on_the_send_tick() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.delivery_delay_ticks = 0;
    let mut wire = Wire::new(config, true, false);
    let sent = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(wire.tick_now(), 1);
    assert_eq!(sent[&0].message_receipts.len(), 1);
    assert_eq!(sent[&0].message_receipts[0].status, "delivered");
    assert_eq!(sent[&0].message_receipts[0].delivered_at_tick, None);
    assert_eq!(sent[&0].message_receipts[0].delivered_to, vec![1]);
    assert_eq!(sent[&1].messages.len(), 1);
    assert!(wire.world().resource::<DelayedMessages>().is_empty());
}

#[test]
fn opt_in_message_loss_changes_inbox_and_receipt() {
    for (chance, expected_status, expected_inbox) in [(0.0, "delivered", 1), (1.0, "dropped", 0)] {
        let mut config = load_config("econ_m133_b50_1x");
        config.agents.bandwidth.drop_chance = chance;
        let mut wire = Wire::new(config, true, false);
        wire.spectate(1);
        let observations = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
        assert_eq!(observations[&1].messages.len(), expected_inbox);
        let receipt = &observations[&0].message_receipts[0];
        assert_eq!(receipt.status, expected_status);
        assert_eq!(receipt.cost, 1);
        assert_eq!(receipt.delivered_to.len(), expected_inbox);
        assert_eq!(wire.frame(1).messages[0].receipt.status, expected_status);
    }
}

#[test]
fn opt_in_payload_corruption_is_visible_to_direct_and_broadcast_recipients() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.count = 3;
    config.agents.bandwidth.payload_corruption_chance = 1.0;
    let mut wire = Wire::new(config, true, false);

    let direct = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    let receipt = &direct[&0].message_receipts[0];
    assert_eq!(receipt.status, "corrupted");
    assert_eq!(receipt.kind, "Note");
    assert_eq!(receipt.cost, 1);
    assert_eq!(receipt.delivered_to, vec![1]);
    assert_eq!(direct[&1].messages[0].payload, serde_json::json!("Garbled"));
    assert_eq!(direct[&1].messages[0].sender, 0);
    assert_eq!(direct[&1].messages[0].tick, 1);
    assert!(direct[&2].messages.is_empty());

    let broadcast = wire.observe(&[(0, send(MessageTarget::Broadcast, note(5)))]);
    let receipt = &broadcast[&0].message_receipts[0];
    assert_eq!(receipt.status, "corrupted");
    assert_eq!(receipt.delivered_to, vec![1, 2]);
    for seat in [1, 2] {
        assert_eq!(
            broadcast[&seat].messages[0].payload,
            serde_json::json!("Garbled")
        );
    }

    let refused = wire.observe(&[(0, send(MessageTarget::Agent(1), MessagePayload::Garbled))]);
    assert_eq!(refused[&0].message_receipts[0].status, "invalid_payload");
    assert_eq!(refused[&0].message_receipts[0].cost, 0);
    assert!(refused[&1].messages.is_empty());
}

#[test]
fn out_of_range_and_drop_do_not_draw_payload_noise() {
    use thaw_sim::ecs::resources::RngStream;

    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.drop_chance = 1.0;
    config.agents.bandwidth.payload_corruption_chance = 1.0;
    let mut wire = Wire::new(config, true, false);
    let world = wire.world();
    let mut agents = world.query::<(&AgentId, &mut Position)>();
    for (id, mut position) in agents.iter_mut(world) {
        if id.0 == 1 {
            position.0.x = 10_000.0;
        }
    }
    let far = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(far[&0].message_receipts[0].status, "out_of_range");
    assert!(far[&1].messages.is_empty());
    assert_eq!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::MessageNoise),
        0
    );
    assert_eq!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::MessagePayloadNoise),
        0
    );

    let world = wire.world();
    let mut agents = world.query::<(&AgentId, &mut Position)>();
    for (id, mut position) in agents.iter_mut(world) {
        if id.0 == 1 {
            position.0.x = 0.0;
        }
    }
    let dropped = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(dropped[&0].message_receipts[0].status, "dropped");
    assert!(dropped[&1].messages.is_empty());
    assert!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::MessageNoise)
            > 0
    );
    assert_eq!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::MessagePayloadNoise),
        0
    );
}

#[test]
fn delayed_payload_corruption_replays_from_snapshot() {
    use thaw_sim::ecs::resources::RngStream;

    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.delivery_delay_ticks = 2;
    config.agents.bandwidth.payload_corruption_chance = 0.5;
    let mut wire = Wire::new(config.clone(), true, false);
    let queued = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(queued[&0].message_receipts[0].status, "queued");
    assert!(queued[&1].messages.is_empty());
    let snapshot = thaw_sim::snapshot::save_world(wire.world()).expect("save queued message");
    let snapshot = thaw_sim::snapshot::WorldSnapshot::from_bytes(&snapshot.to_bytes())
        .expect("decode snapshot");

    let continue_run = |wire: &mut Wire| {
        let mut results = Vec::new();
        for _ in 0..8 {
            let observations = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
            results.push(
                serde_json::to_value((
                    &observations[&0].message_receipts,
                    &observations[&1].messages,
                ))
                .unwrap(),
            );
        }
        results
    };
    let original = continue_run(&mut wire);
    assert!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::MessagePayloadNoise)
            > 0
    );
    let mut restored = Wire::new(config, true, false);
    thaw_sim::snapshot::load_world(restored.world(), &snapshot).expect("restore queued message");
    assert_eq!(continue_run(&mut restored), original);
    assert_eq!(
        restored.world().resource::<SimRngs>().state(),
        wire.world().resource::<SimRngs>().state()
    );
}

#[test]
fn delayed_loss_is_visible_at_arrival() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.drop_chance = 1.0;
    config.agents.bandwidth.delivery_delay_ticks = 2;
    let mut wire = Wire::new(config, true, false);
    wire.spectate(1);
    let sent = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(sent[&0].message_receipts[0].status, "queued");
    wire.observe(&[]);
    let arrived = wire.observe(&[]);
    assert!(arrived[&1].messages.is_empty());
    let receipt = &arrived[&0].message_receipts[0];
    assert_eq!(receipt.status, "dropped");
    assert_eq!(receipt.cost, 0);
    assert_eq!(receipt.delivered_at_tick, Some(3));
    assert!(receipt.delivered_to.is_empty());
    let delivery = wire
        .frame(3)
        .events
        .into_iter()
        .find(|event| event["event_type"] == "message_delivery")
        .expect("delivery event");
    assert_eq!(delivery["data"]["status"], "dropped");
    assert_eq!(delivery["data"]["delivered_to"], serde_json::json!([]));
}

#[test]
fn out_of_range_send_is_not_reported_as_noise_loss() {
    use thaw_sim::ecs::resources::RngStream;

    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.drop_chance = 1.0;
    let mut wire = Wire::new(config, true, false);
    let world = wire.world();
    let mut agents = world.query::<(&AgentId, &mut Position)>();
    for (id, mut position) in agents.iter_mut(world) {
        if id.0 == 1 {
            position.0.x = 10_000.0;
        }
    }
    let observations = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(observations[&0].message_receipts[0].status, "out_of_range");
    assert!(observations[&1].messages.is_empty());
    assert_eq!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::MessageNoise),
        0
    );
}

#[test]
fn message_loss_draws_continue_after_snapshot_restore() {
    use thaw_sim::ecs::resources::RngStream;

    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.drop_chance = 0.5;
    config.agents.bandwidth.delivery_delay_ticks = 2;
    let mut wire = Wire::new(config.clone(), true, false);
    let queued = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(queued[&0].message_receipts[0].status, "queued");
    let snapshot = thaw_sim::snapshot::save_world(wire.world()).expect("save queued message");
    let snapshot = thaw_sim::snapshot::WorldSnapshot::from_bytes(&snapshot.to_bytes())
        .expect("decode snapshot");

    let continue_run = |wire: &mut Wire| -> Vec<(Vec<String>, usize)> {
        (0..8)
            .map(|_| {
                let observations = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
                (
                    observations[&0]
                        .message_receipts
                        .iter()
                        .map(|receipt| receipt.status.clone())
                        .collect(),
                    observations[&1].messages.len(),
                )
            })
            .collect()
    };
    let original = continue_run(&mut wire);
    assert!(
        wire.world()
            .resource::<SimRngs>()
            .words_drawn(RngStream::MessageNoise)
            > 0
    );
    let mut restored = Wire::new(config, true, false);
    thaw_sim::snapshot::load_world(restored.world(), &snapshot).expect("restore queued message");
    let replay = continue_run(&mut restored);
    assert_eq!(replay, original);
    assert_eq!(
        restored.world().resource::<SimRngs>().state(),
        wire.world().resource::<SimRngs>().state()
    );
}

#[test]
fn delayed_message_does_not_arrive_after_episode_ends() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.delivery_delay_ticks = 2;
    let mut wire = Wire::new(config, true, false);
    let sent = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(sent[&0].message_receipts[0].status, "queued");
    wire.world().resource_mut::<EpisodeRunning>().0 = false;
    for _ in 0..2 {
        let observations = wire.observe(&[]);
        assert!(observations[&0].message_receipts.is_empty());
        assert!(observations[&1].messages.is_empty());
    }
}

#[test]
fn delayed_message_checks_recipient_position_at_arrival() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.delivery_delay_ticks = 2;
    let mut wire = Wire::new(config, true, false);
    let sent = wire.observe(&[(0, send(MessageTarget::Agent(1), note(5)))]);
    assert_eq!(sent[&0].message_receipts[0].status, "queued");
    let world = wire.world();
    let mut agents = world.query::<(&AgentId, &mut Position)>();
    for (id, mut position) in agents.iter_mut(world) {
        if id.0 == 1 {
            position.0.x = 10_000.0;
        }
    }
    wire.observe(&[]);
    let arrived = wire.observe(&[]);
    assert!(arrived[&1].messages.is_empty());
    let receipt = &arrived[&0].message_receipts[0];
    assert_eq!(receipt.status, "out_of_range");
    assert_eq!(receipt.delivered_at_tick, Some(3));
    assert!(receipt.delivered_to.is_empty());
}

/// A run with no messages keeps `total_messages_attempted` out of the
/// snapshot, and a run with messages keeps it in, so a restore continues
/// the count.
#[test]
fn the_attempted_count_is_saved_only_when_nonzero() {
    let config = load_config("econ_m133_b50_1x");
    let payload = sighting(&config, 1);
    let mut wire = Wire::new(config, true, false);
    wire.observe(&[]);
    let silent = thaw_sim::snapshot::save_world(wire.world())
        .unwrap()
        .to_bytes();
    assert!(!String::from_utf8_lossy(&silent).contains("total_messages_attempted"));
    wire.observe(&[(0, send(MessageTarget::Broadcast, payload))]);
    let snapshot = thaw_sim::snapshot::save_world(wire.world()).unwrap();
    assert!(String::from_utf8_lossy(&snapshot.to_bytes()).contains("total_messages_attempted"));
    assert_eq!(
        snapshot
            .resources
            .lifetime_counters
            .total_messages_attempted,
        1
    );
}

/// Messaging draws no random number: on a fogged config every stream is at
/// the same position after 300 ticks with and without messages.
#[test]
fn messages_move_no_random_stream() {
    let run = |with_messages: bool| {
        let mut config = load_config("econ_m133_b50_1x");
        config.agents.perception_range = 60.0;
        config.agents.perception_noise_range = Some(10000.0);
        config.agents.bandwidth.refill_every_ticks = 10;
        let moves = [
            (
                0,
                Action::Move {
                    target: zone_center(&config, 2),
                },
            ),
            (
                1,
                Action::Move {
                    target: zone_center(&config, 3),
                },
            ),
        ];
        let payload = sighting(&config, 2);
        let mut wire = Wire::new(config, true, false);
        wire.observe(&moves);
        let mut delivered = 0;
        while wire.tick_now() < 300 {
            let actions = if with_messages && wire.tick_now().is_multiple_of(7) {
                vec![
                    (0, send(MessageTarget::Broadcast, payload.clone())),
                    (1, send(MessageTarget::Agent(0), note(40))),
                ]
            } else {
                vec![]
            };
            let obs = wire.observe(&actions);
            delivered += obs.values().map(|o| o.messages.len()).sum::<usize>();
        }
        let rngs = wire.world().resource::<SimRngs>().clone();
        let words: Vec<u128> = RngStream::ALL
            .iter()
            .map(|stream| rngs.words_drawn(*stream))
            .collect();
        (words, delivered)
    };
    let (silent, none) = run(false);
    let (talking, delivered) = run(true);
    assert_eq!(none, 0);
    assert!(delivered > 0);
    assert_eq!(silent, talking);
    let perception = RngStream::ALL
        .iter()
        .position(|s| *s == RngStream::Perception)
        .unwrap();
    assert!(silent[perception] > 0);
}

/// Issue #292's `actions_sent` count on the delivery tick: a send put on
/// the action socket before an AdvanceTicks request that counts it is read
/// on the tick that request runs, and the teammate's observation for that
/// tick carries it, not the one before.
#[test]
fn a_send_read_before_the_advance_is_in_that_ticks_observation() {
    use thaw_protocol::{AdvanceTicksResponse, ControlRequest};
    let config = load_config("econ_m133_b50_1x");
    let payload = sighting(&config, 1);
    let mut wire = Wire::new(config, true, true);

    let advance = |wire: &mut Wire| {
        let reply = wire.control(&ControlRequest::AdvanceTicks {
            count: 1,
            actions_sent: Some(wire.sent),
            observe: None,
        });
        let reply: AdvanceTicksResponse = wire.decode(&reply);
        assert_eq!(reply.status, "ok");
        assert_eq!(reply.actions_received, wire.sent);
        wire.world().run_schedule(FixedUpdate);
        let payloads = wire.observations();
        payloads
            .iter()
            .map(|(agent, payload)| (*agent, wire.decode(payload)))
            .collect::<BTreeMap<u32, Observation>>()
    };

    let before = advance(&mut wire);
    let t = wire.tick_now();
    assert!(before[&1].messages.is_empty());

    // Decided against the observation of tick t, sent, then the advance.
    wire.send(&[(0, send(MessageTarget::Agent(1), payload))]);
    let after = advance(&mut wire);
    assert_eq!(wire.tick_now(), t + 1);
    assert_eq!(after[&1].tick, t + 1);
    assert_eq!(after[&1].messages.len(), 1);
    assert_eq!(after[&1].messages[0].tick, t + 1);
    assert_eq!(after[&0].message_receipts.len(), 1);
    assert_eq!(after[&0].message_receipts[0].tick, t + 1);

    let later = advance(&mut wire);
    assert!(later[&1].messages.is_empty());
}

// -- The spectator stream's message records (UI-8) --

use thaw_protocol::{SpectatorFrame, SpectatorMessage};
use thaw_sim::systems::spectator::SpectatorSink;

impl Wire {
    /// Add the spectator stream, a frame every `every` ticks, captured in
    /// memory.
    fn spectate(&mut self, every: u32) {
        add_spectator_systems(
            &mut self.app,
            SpectatorSink::new(None, false, every, "test".into()),
        );
    }

    /// The captured frame of `tick`.
    fn frame(&self, tick: u64) -> SpectatorFrame {
        self.app
            .world()
            .resource::<SpectatorSink>()
            .captured
            .iter()
            .find_map(|m| match m {
                SpectatorMessage::Frame(f) if f.tick == tick => Some(f.clone()),
                _ => None,
            })
            .unwrap_or_else(|| panic!("no frame at tick {tick}"))
    }

    /// Each agent's `BandwidthBudget::remaining`, by id.
    fn budgets(&mut self) -> BTreeMap<u32, u32> {
        let world = self.world();
        let mut query = world.query::<(&AgentId, &BandwidthBudget)>();
        query
            .iter(world)
            .map(|(id, budget)| (id.0, budget.remaining))
            .collect()
    }
}

/// A message that fits, one over the budget and one too long, sent in one
/// tick: the frame of that tick lists all three in order with the sim's
/// receipts and payloads and `seq` 0 to 2, and each scientist's
/// `bandwidth_remaining` equals its component and its observation.
#[test]
fn the_frame_carries_every_send_with_its_receipt() {
    let config = load_config("econ_m133_b50_1x");
    let mut wire = Wire::new(config, true, false);
    wire.spectate(1);
    // 1 + 7 units: fits the budget of 10 once, not twice.
    let long = note(120);
    assert_eq!(long.bandwidth_cost(), 8);
    let obs = wire.observe(&[
        (0, send(MessageTarget::Broadcast, long.clone())),
        (0, send(MessageTarget::Agent(1), long)),
        (0, send(MessageTarget::Broadcast, note(121))),
    ]);
    let tick = wire.tick_now();
    let frame = wire.frame(tick);

    let receipts = &obs[&0].message_receipts;
    assert_eq!(receipts.len(), 3);
    assert_eq!(frame.messages.len(), 3);
    for (seq, (event, receipt)) in frame.messages.iter().zip(receipts).enumerate() {
        assert_eq!(event.sender, 0);
        assert_eq!(event.tick, tick);
        assert_eq!(event.seq, seq as u32);
        assert!(!event.injected);
        assert_eq!(event.receipt.status, receipt.status);
        assert_eq!(event.receipt.kind, receipt.kind);
        assert_eq!(event.receipt.cost, receipt.cost);
        assert_eq!(event.receipt.delivered_to, receipt.delivered_to);
        assert_eq!(event.receipt.target, receipt.target);
        assert_eq!(event.target, receipt.target);
    }
    let statuses: Vec<&str> = frame
        .messages
        .iter()
        .map(|m| m.receipt.status.as_str())
        .collect();
    assert_eq!(statuses, vec!["delivered", "no_bandwidth", "too_long"]);
    assert_eq!(frame.messages[0].receipt.delivered_to, vec![1]);
    assert_eq!(frame.messages[0].receipt.cost, 8);
    assert_eq!(frame.messages[1].target, MessageTarget::Agent(1));
    assert_eq!(
        frame.messages[0].payload["Note"]["text"]
            .as_str()
            .unwrap()
            .len(),
        120
    );
    assert_eq!(
        frame.messages[2].payload["Note"]["text"]
            .as_str()
            .unwrap()
            .len(),
        121
    );

    let budgets = wire.budgets();
    assert_eq!(budgets[&0], 2);
    for agent in &frame.agents {
        assert_eq!(agent.bandwidth_remaining, Some(budgets[&agent.agent_id]));
        assert_eq!(
            agent.bandwidth_remaining,
            Some(
                obs[&agent.agent_id]
                    .self_state
                    .as_ref()
                    .unwrap()
                    .bandwidth_remaining
            )
        );
    }

    // The next frame has no message; the budget refills by one.
    wire.observe(&[]);
    let next = wire.frame(wire.tick_now());
    assert!(next.messages.is_empty());
    assert_eq!(next.agents[0].bandwidth_remaining, Some(3));
}

/// Sends on the ticks between two frames reach the next frame.
#[test]
fn messages_between_frames_reach_the_next_frame() {
    let config = load_config("econ_m133_b50_1x");
    let payload = sighting(&config, 1);
    let mut wire = Wire::new(config, true, false);
    wire.spectate(3);
    while wire.tick_now() < 6 {
        wire.observe(&[(1, send(MessageTarget::Broadcast, payload.clone()))]);
    }
    let frame = wire.frame(6);
    let ticks: Vec<u64> = frame.messages.iter().map(|m| m.tick).collect();
    assert_eq!(ticks, vec![4, 5, 6]);
    assert!(frame.messages.iter().all(|m| m.seq == 0 && m.sender == 1));
    assert_eq!(wire.frame(3).messages.len(), 3);
}

/// With scientist 0 corrupted (sabotage phase), corruption injects
/// messages. The frames list them flagged `injected` with a receipt, their
/// charge shows in `bandwidth_remaining`, no observation carries a receipt
/// for them, and every observation byte equals the same run without the
/// spectator stream.
#[test]
fn injected_messages_are_flagged_and_charged_and_observations_keep_their_bytes() {
    const TICKS: u64 = 240;
    let run = |spectate: bool| {
        let config = load_config("econ_m133_b50_1x");
        let refill = config.agents.bandwidth.refill_per_tick;
        let max = config.agents.bandwidth.max;
        let mut wire = Wire::new(config, true, false);
        if spectate {
            wire.spectate(1);
        }
        {
            let world = wire.world();
            let mut query = world.query::<(&AgentId, &mut CorruptionState)>();
            for (id, mut state) in query.iter_mut(world) {
                if id.0 == 0 {
                    *state = CorruptionState::Blending { ratio: 0.6 };
                }
            }
        }
        let mut payloads = Vec::new();
        let mut injected = 0;
        let mut previous = max;
        while wire.tick_now() < TICKS {
            let obs = wire.tick(&[]);
            for payload in obs.values() {
                let decoded: Observation = wire.decode(payload);
                assert!(decoded.message_receipts.is_empty());
                payloads.push(payload.clone());
            }
            if spectate {
                let frame = wire.frame(wire.tick_now());
                let charged: u32 = frame
                    .messages
                    .iter()
                    .filter(|m| m.receipt.status == "delivered")
                    .map(|m| m.receipt.cost)
                    .sum();
                for m in &frame.messages {
                    assert!(m.injected, "only corruption sends here");
                    assert_eq!(m.sender, 0);
                    assert_eq!(m.tick + 1, frame.tick, "charged the tick after");
                    if m.receipt.status == "delivered" {
                        assert_eq!(m.receipt.cost, 2);
                        assert_eq!(m.receipt.delivered_to, vec![1]);
                    } else {
                        assert_eq!(m.receipt.status, "no_bandwidth");
                        assert_eq!(m.receipt.cost, 0);
                    }
                }
                let remaining = frame.agents[0].bandwidth_remaining.unwrap();
                assert_eq!(remaining, (previous + refill).min(max) - charged);
                assert_eq!(remaining, wire.budgets()[&0]);
                previous = remaining;
                injected += frame.messages.len();
            }
        }
        (fnv(&payloads), injected)
    };
    let (plain, _) = run(false);
    let (watched, injected) = run(true);
    assert!(injected > 10, "only {injected} injected messages");
    assert_eq!(plain, watched);
}

fn ping(kind: PingKind, zone: u32, position: Option<Position2D>) -> MessagePayload {
    MessagePayload::Ping {
        kind,
        zone_id: zone,
        position,
    }
}

/// The receipts of agent `agent` as (status, cost).
fn receipts(obs: &BTreeMap<u32, Observation>, agent: u32) -> Vec<(String, u32)> {
    obs[&agent]
        .message_receipts
        .iter()
        .map(|r| (r.status.clone(), r.cost))
        .collect()
}

#[test]
fn a_ping_costs_one_and_reaches_teammates_in_range_with_its_point() {
    let config = load_config("econ_m133_b50_1x");
    let here = zone_center(&config, 0);
    let mut wire = Wire::new(config, true, false);
    let obs = wire.observe(&[
        (
            0,
            send(
                MessageTarget::Broadcast,
                ping(PingKind::Danger, 0, Some(here)),
            ),
        ),
        (
            0,
            send(MessageTarget::Agent(1), ping(PingKind::Go, 3, None)),
        ),
    ]);
    assert_eq!(
        receipts(&obs, 0),
        vec![("delivered".into(), 1), ("delivered".into(), 1)]
    );
    let got: Vec<&serde_json::Value> = obs[&1].messages.iter().map(|m| &m.payload).collect();
    assert_eq!(got.len(), 2);
    assert_eq!(got[0]["Ping"]["kind"], "danger");
    assert_eq!(got[0]["Ping"]["zone_id"], 0);
    assert!(
        got[0]["Ping"]["position"].is_object(),
        "a seen point is kept"
    );
    assert_eq!(got[1]["Ping"]["kind"], "go");
    assert!(got[1]["Ping"]["position"].is_null());
    assert_eq!(wire.counters().total_messages_sent, 2);
}

#[test]
fn a_ping_cannot_name_a_missing_zone_or_a_point_the_sender_cannot_see() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.perception_range = 40.0;
    let far = zone_center(&config, 3);
    let here = zone_center(&config, 0);
    let mut wire = Wire::new(config, true, false);
    let obs = wire.observe(&[
        // Zone 3's center, out of sight from the outpost.
        (
            0,
            send(MessageTarget::Broadcast, ping(PingKind::Look, 3, Some(far))),
        ),
        // A point in sight, but named as another zone.
        (
            0,
            send(
                MessageTarget::Broadcast,
                ping(PingKind::Look, 3, Some(here)),
            ),
        ),
        (
            0,
            send(MessageTarget::Broadcast, ping(PingKind::Look, 99, None)),
        ),
        (
            0,
            send(MessageTarget::Broadcast, ping(PingKind::Look, 3, None)),
        ),
    ]);
    assert_eq!(
        receipts(&obs, 0),
        vec![
            ("invalid_target".into(), 0),
            ("invalid_target".into(), 0),
            ("invalid_target".into(), 0),
            ("delivered".into(), 1),
        ]
    );
    assert_eq!(obs[&1].messages.len(), 1);
}

#[test]
fn a_recipient_that_cannot_see_the_point_gets_the_zone_alone() {
    let mut config = load_config("econ_m133_b50_1x");
    // Zone 3 is 95 from the outpost: the sender there sees its own zone's
    // center, the teammate at the outpost does not, and the radio reaches.
    config.agents.perception_range = 40.0;
    config.params.comm_base_range = 400.0;
    let center = zone_center(&config, 3);
    let to_zone_3 = Action::Move { target: center };
    let mut wire = Wire::new(config, true, false);
    wire.observe(&[(0, to_zone_3)]);
    wire.run_until(400, |obs| in_zone(&obs[&0], 3));
    let obs = wire.observe(&[(
        0,
        send(
            MessageTarget::Agent(1),
            ping(PingKind::Help, 3, Some(center)),
        ),
    )]);
    assert_eq!(receipts(&obs, 0), vec![("delivered".into(), 1)]);
    let payload = &obs[&1].messages[0].payload;
    assert_eq!(payload["Ping"]["zone_id"], 3);
    assert!(payload["Ping"]["position"].is_null(), "{payload}");
}

#[test]
fn channels_and_ping_cost_are_scenario_knobs() {
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.bandwidth.channels = Some(vec!["Ping".into()]);
    config.agents.bandwidth.ping_cost = Some(3);
    let mut wire = Wire::new(config, true, false);
    let obs = wire.observe(&[
        (0, send(MessageTarget::Broadcast, note(4))),
        (
            0,
            send(MessageTarget::Broadcast, ping(PingKind::Done, 0, None)),
        ),
    ]);
    assert_eq!(
        receipts(&obs, 0),
        vec![("channel_closed".into(), 0), ("delivered".into(), 3)]
    );
    assert_eq!(obs[&1].messages.len(), 1);
}
