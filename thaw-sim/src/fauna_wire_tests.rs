//! Fauna on the real schedule: what scientists observe of fauna and repels
//! (P3 WP1, `docs/reboot/p3_design.md` sections 4 and 5).
//!
//! Each test builds the app the binary builds, sends actions over the real
//! action socket and reads JSON observations off the real observation
//! socket.

use super::*;
use std::collections::BTreeMap;
use std::path::Path;

use thaw_sim::config::{EpisodeConfig, Position2D};
use thaw_sim::ecs::components::*;
use thaw_sim::net::ZmqSockets;
use thaw_sim::net::protocol::Observation;

pub(crate) struct Wire {
    pub(crate) app: App,
    act: zmq::Socket,
    obs: zmq::Socket,
    agents: usize,
    sent: u64,
    _ctx: zmq::Context,
    _dir: tempfile::TempDir,
}

pub(crate) fn load_config(name: &str) -> EpisodeConfig {
    let path = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../episodes")
        .join(format!("{name}.toml"));
    load_episode_config(&path).expect("episode config loads")
}

pub(crate) fn zone_center(config: &EpisodeConfig, zone: u32) -> Position2D {
    config
        .map
        .zones
        .iter()
        .find(|z| z.zone_id == zone)
        .map(|z| z.position)
        .expect("zone exists")
}

impl Wire {
    pub(crate) fn new(config: EpisodeConfig) -> Wire {
        Self::new_with_json(config, true)
    }

    pub(crate) fn new_with_json(config: EpisodeConfig, use_json: bool) -> Wire {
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
        let mut app = App::new();
        app.insert_resource(net::AgentRegistry::new(config.agents.count));
        insert_sim_resources(&mut app, config, false, false);
        app.insert_resource(sockets);
        app.insert_resource(endpoints);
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
        std::thread::sleep(Duration::from_millis(200));
        Wire {
            app,
            act,
            obs,
            agents,
            sent: 0,
            _ctx: ctx,
            _dir: dir,
        }
    }

    pub(crate) fn world(&mut self) -> &mut World {
        self.app.world_mut()
    }

    pub(crate) fn tick_now(&self) -> u64 {
        self.app.world().resource::<SimClock>().tick
    }

    /// Run one tick with `actions` read before it starts, and return the
    /// decoded observations of that tick by agent.
    pub(crate) fn observe(&mut self, actions: &[(u32, Action)]) -> BTreeMap<u32, Observation> {
        self.observe_bytes(actions)
            .into_iter()
            .map(|(agent, bytes)| {
                let obs: Observation = serde_json::from_slice(&bytes).expect("observation decodes");
                (agent, obs)
            })
            .collect()
    }

    /// As `observe`, with each observation's JSON bytes as the sim sent
    /// them.
    pub(crate) fn observe_bytes(&mut self, actions: &[(u32, Action)]) -> BTreeMap<u32, Vec<u8>> {
        for (agent, action) in actions {
            let mut message = agent.to_le_bytes().to_vec();
            message.extend(net::serialize(action, true));
            self.act.send(message, 0).expect("send action");
            self.sent += 1;
        }
        let target = self.sent;
        self.world()
            .resource_scope(|world, mut inbox: Mut<net::ActionInbox>| {
                let sockets = world.resource::<ZmqSockets>();
                inbox
                    .wait_for(&sockets.act_pull, target, Duration::from_secs(3))
                    .expect("actions arrive");
            });
        self.world().run_schedule(FixedUpdate);
        let tick = self.tick_now();
        let mut observations = BTreeMap::new();
        while observations.len() < self.agents {
            let message = self.obs.recv_bytes(0).expect("observation arrives");
            let agent = u32::from_le_bytes(message[0..4].try_into().unwrap());
            let obs_tick = u64::from_le_bytes(message[4..12].try_into().unwrap());
            if obs_tick == tick {
                observations.insert(agent, message[12..].to_vec());
            }
        }
        observations
    }

    /// Run empty ticks until `done` holds, at most `limit` ticks.
    pub(crate) fn run_until(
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
}

fn in_zone(obs: &Observation, zone: u32) -> bool {
    let location = &obs.self_state.as_ref().unwrap().location;
    location.kind == "in_zone" && location.zone_id == Some(zone)
}

/// The Tight economy with a leviathan in zone 3 from tick 1: zone 3 is
/// thawed, so the natural roll at chance 1 spawns it on the first tick.
/// Stalkers and grazers stay off.
fn natural_leviathan_config() -> EpisodeConfig {
    let mut config = load_config("econ_m133_b50_1x");
    for zone in &mut config.map.zones {
        if zone.zone_id == 3 {
            zone.initial_terrain = "thawed".to_string();
            zone.initial_thaw_level = 1.0;
        }
    }
    config.fauna.leviathan_biosphere_threshold = 0.5;
    config.fauna.leviathan_spawn_chance_per_tick = 1.0;
    config.fauna.leviathan_departure_ticks = 2000;
    config
}

/// D15: a scientist one tick onto a route out of the leviathan's zone is
/// not offered a repel, which would fail since it is in no zone.
#[test]
fn can_repel_is_not_offered_on_a_route_out_of_the_zone() {
    let config = natural_leviathan_config();
    let zone3 = zone_center(&config, 3);
    let outpost = zone_center(&config, 0);
    let mut wire = Wire::new(config);
    wire.observe(&[(0, Action::Move { target: zone3 })]);
    let obs = wire.run_until(600, |o| in_zone(&o[&0], 3));
    let offered = obs[&0]
        .available_actions
        .can_repel
        .as_ref()
        .expect("in the leviathan's zone, a repel is offered");
    assert_eq!(offered.leviathan_zone, Some(3));
    let obs = wire.observe(&[(0, Action::Move { target: outpost })]);
    let location = &obs[&0].self_state.as_ref().unwrap().location;
    assert_eq!(location.kind, "on_route", "{location:?}");
    assert!(
        obs[&0].available_actions.can_repel.is_none(),
        "offered a repel on a route: {:?}",
        obs[&0].available_actions.can_repel
    );
}

fn events_named(obs: &Observation, name: &str) -> Vec<serde_json::Value> {
    obs.events
        .iter()
        .filter(|e| e["event_type"] == name)
        .cloned()
        .collect()
}

/// A scheduled leviathan whose zone already holds one is skipped, and the
/// scientists see a `fauna_spawn_skipped` event with the zone; the first
/// one's spawn is a `fauna_spawned` event like a natural one.
#[test]
fn a_scheduled_leviathan_in_an_occupied_zone_is_skipped() {
    use thaw_sim::config::{FaunaKind, FaunaScheduleEntry};
    let mut config = load_config("econ_m133_b50_1x");
    let entry = |at_tick| FaunaScheduleEntry {
        kind: FaunaKind::Leviathan,
        zone: 3,
        at_tick,
        departure_ticks: Some(100),
        species_id: None,
    };
    config.fauna.schedule = vec![entry(3), entry(5)];
    let mut wire = Wire::new(config);
    let mut spawned = Vec::new();
    let mut skipped = Vec::new();
    for _ in 0..6 {
        let obs = wire.observe(&[]);
        spawned.extend(events_named(&obs[&0], "fauna_spawned"));
        skipped.extend(events_named(&obs[&0], "fauna_spawn_skipped"));
    }
    assert_eq!(spawned.len(), 1, "{spawned:?}");
    assert_eq!(spawned[0]["zone"], 3);
    assert_eq!(spawned[0]["detail"], "leviathan spawned");
    assert_eq!(skipped.len(), 1, "{skipped:?}");
    assert_eq!(skipped[0]["zone"], 3);
    let world = wire.world();
    assert_eq!(world.query::<&FaunaId>().iter(world).count(), 1);
}

// -- Stalkers at 1x physics (D2, D3, #28) --

/// The Tight economy (movement speed 0.5, stalker speed 0.6) with one
/// scheduled stalker in the outpost zone from tick 1, lurking 15 units from
/// the center, and a stationary threshold of 5 ticks.
fn stalker_config() -> EpisodeConfig {
    use thaw_sim::config::{FaunaKind, FaunaScheduleEntry};
    let mut config = load_config("econ_m133_b50_1x");
    config.fauna.natural_spawns = false;
    config.fauna.stalker_stationary_threshold = 5;
    config.fauna.schedule = vec![FaunaScheduleEntry {
        kind: FaunaKind::Stalker,
        zone: 0,
        at_tick: 1,
        departure_ticks: None,
        species_id: None,
    }];
    config
}

fn energy(obs: &Observation) -> f32 {
    obs.self_state.as_ref().unwrap().energy
}

fn stalker_behavior(obs: &Observation) -> String {
    obs.visible_fauna
        .iter()
        .find(|f| f.fauna_type == "stalker")
        .map(|f| f.behavior_state.clone())
        .unwrap_or_default()
}

/// D3 (#134): a scientist standing still next to a stalker is struck once
/// per retreat (120 ticks) plus the approach from the lurk point, never
/// twice within 120 ticks, and every strike after a retreat lands at least
/// (15 - 5) / 0.6 ticks after its hunt starts. Scientist 1 leaves at once,
/// so the stalker has one scientist to hunt.
#[test]
fn a_stalker_strikes_once_per_retreat_and_approaches_each_time() {
    let config = stalker_config();
    let away = zone_center(&config, 5);
    let mut wire = Wire::new(config);
    let mut obs = wire.observe(&[(1, Action::Move { target: away })]);
    let mut strikes = Vec::new();
    let mut struck_events = Vec::new();
    let mut hunts = Vec::new();
    let mut last_behavior = String::new();
    while wire.tick_now() < 600 {
        let before = energy(&obs[&0]);
        obs = wire.observe(&[]);
        let tick = wire.tick_now();
        if before - energy(&obs[&0]) > 20.0 {
            strikes.push(tick);
        }
        for event in events_named(&obs[&0], "fauna_struck") {
            assert_eq!(event["zone"], 0);
            assert_eq!(event["data"]["agent"], 0);
            assert_eq!(event["data"]["fauna_type"], "stalker");
            assert!(event["data"]["energy_lost"].as_f64().unwrap() > 20.0);
            struck_events.push(tick);
        }
        // Section 5.3: a retreating stalker is not ready to strike.
        if let Some(stalker) = obs[&0]
            .visible_fauna
            .iter()
            .find(|f| f.fauna_type == "stalker")
        {
            assert_eq!(
                stalker.strike_ready,
                Some(stalker.behavior_state != "retreating")
            );
        }
        let behavior = stalker_behavior(&obs[&0]);
        if behavior == "hunting" && last_behavior != "hunting" {
            hunts.push(tick);
        }
        last_behavior = behavior;
    }
    assert!(strikes.len() >= 3, "strikes {strikes:?}");
    assert_eq!(struck_events, strikes, "one fauna_struck event per strike");
    for pair in strikes.windows(2) {
        assert!(pair[1] - pair[0] >= 120 + 16, "strikes {strikes:?}");
    }
    for strike in &strikes[1..] {
        let hunt = hunts.iter().rev().find(|h| *h <= strike).unwrap();
        assert!(strike - hunt >= 16, "hunt {hunt}, strike {strike}");
    }
}

/// D2 and #28 at 1x physics: a scientist that leaves along a route when
/// the stalker starts hunting is never struck, the stalker does not follow
/// it out of its zone, and it gives up (grace, then retreat).
#[test]
fn a_scientist_leaving_on_a_route_is_never_struck() {
    let config = stalker_config();
    let (away, target) = (zone_center(&config, 5), zone_center(&config, 3));
    let mut wire = Wire::new(config);
    wire.observe(&[(1, Action::Move { target: away })]);
    let obs = wire.run_until(200, |o| stalker_behavior(&o[&0]) == "hunting");
    let mut last = energy(&obs[&0]);
    let mut obs = wire.observe(&[(0, Action::Move { target })]);
    let mut retreated = false;
    while wire.tick_now() < 500 {
        let now = energy(&obs[&0]);
        assert!(last - now < 20.0, "struck at tick {}", wire.tick_now());
        last = now;
        let stalker = obs[&0]
            .visible_fauna
            .iter()
            .find(|f| f.fauna_type == "stalker")
            .expect("full vision sees the stalker");
        assert_eq!(stalker.current_zone, 0);
        assert!(stalker.position.x.hypot(stalker.position.y) < 30.0);
        retreated |= stalker.behavior_state == "retreating";
        obs = wire.observe(&[]);
    }
    assert!(retreated, "the stalker never gave up");
}

// -- Wire fields, events and the fauna log (D7, section 5.3) --

/// Fogged (range 60) Tight economy with three scientists and a repel
/// threshold of 2. Leviathan A comes to the outpost zone on tick 200 for
/// 400 ticks and B on tick 250 for 100. Scientist 2 walks to zone 5, 90
/// units out, before either arrives.
fn fogged_repel_config() -> EpisodeConfig {
    use thaw_sim::config::{FaunaKind, FaunaScheduleEntry};
    let mut config = load_config("econ_m133_b50_1x");
    config.agents.count = 3;
    config.agents.perception_range = 60.0;
    config.fauna.natural_spawns = false;
    config.fauna.repel_threshold = 2;
    let leviathan = |at_tick, stay| FaunaScheduleEntry {
        kind: FaunaKind::Leviathan,
        zone: 0,
        at_tick,
        departure_ticks: Some(stay),
        species_id: None,
    };
    config.fauna.schedule = vec![leviathan(200, 400), leviathan(250, 100)];
    config
}

/// The fogged repel run: scientists 0 and 1 repel A together from tick
/// 201, scientist 1 repels B alone from tick 251. Returns every
/// observation by tick and agent.
fn fogged_repel_run(wire: &mut Wire, config: &EpisodeConfig) -> Vec<BTreeMap<u32, Observation>> {
    let away = zone_center(config, 5);
    let mut all = vec![wire.observe(&[(2, Action::Move { target: away })])];
    while wire.tick_now() < 400 {
        let actions = match wire.tick_now() + 1 {
            201 => vec![
                (0, Action::Repel { zone: 0 }),
                (1, Action::Repel { zone: 0 }),
            ],
            251 => vec![(1, Action::Repel { zone: 0 })],
            282 => vec![(1, Action::Noop)],
            _ => vec![],
        };
        all.push(wire.observe(&actions));
    }
    all
}

/// D7: `leviathan_repelled` (with its contributors) and
/// `leviathan_departed` reach a scientist in view of the zone and not one
/// outside it under fog, each with its zone. The leviathan's countdown and
/// repel progress are on `VisibleFauna` (section 5.3).
#[test]
fn repel_and_departure_events_are_zone_scoped_under_fog() {
    let config = fogged_repel_config();
    let mut wire = Wire::new(config.clone());
    let all = fogged_repel_run(&mut wire, &config);
    let seen = |agent: u32, name: &str| -> Vec<(u64, serde_json::Value)> {
        all.iter()
            .flat_map(|obs| {
                events_named(&obs[&agent], name)
                    .into_iter()
                    .map(|e| (obs[&agent].tick, e))
            })
            .collect()
    };
    let repelled = seen(0, "leviathan_repelled");
    assert_eq!(repelled.len(), 1, "{repelled:?}");
    assert_eq!(repelled[0].0, 231);
    assert_eq!(repelled[0].1["zone"], 0);
    assert_eq!(
        repelled[0].1["data"]["contributors"],
        serde_json::json!([0, 1])
    );
    let departed = seen(0, "leviathan_departed");
    assert_eq!(departed.len(), 1, "{departed:?}");
    assert_eq!(departed[0].0, 351);
    assert_eq!(departed[0].1["zone"], 0);
    for name in ["leviathan_repelled", "leviathan_departed", "fauna_spawned"] {
        assert!(seen(2, name).is_empty(), "scientist 2 saw {name}");
    }

    // A's countdown: it departs on tick 601 however it is read.
    let departs_at: Vec<u64> = all
        .iter()
        .filter(|obs| (200..231).contains(&obs[&0].tick))
        .map(|obs| {
            let lev = obs[&0]
                .visible_fauna
                .iter()
                .find(|f| f.fauna_type == "leviathan")
                .unwrap();
            obs[&0].tick + lev.departs_in_ticks.unwrap()
        })
        .collect();
    assert_eq!(departs_at.len(), 31);
    assert!(departs_at.iter().all(|t| *t == 601), "{departs_at:?}");
    // B after scientist 1's completion on tick 281: one point, 119 ticks
    // left in its window a tick later. Scientist 2 sees no leviathan.
    let at_282 = all.iter().find(|obs| obs[&0].tick == 282).unwrap();
    let lev = at_282[&0]
        .visible_fauna
        .iter()
        .find(|f| f.fauna_type == "leviathan")
        .unwrap();
    assert_eq!(lev.repel_points, Some(1));
    assert_eq!(lev.repel_window_remaining, Some(119));
    assert_eq!(lev.strike_ready, None);
    assert!(at_282[&2].visible_fauna.is_empty());
}

/// The fauna log of the fogged repel run: spawns with their departure
/// ticks, each repel completion, the repel with its contributors and the
/// departure, in the names `docs/reboot/p3_wp1_notes.md` lists.
#[test]
fn the_fauna_log_records_spawns_repels_and_departures() {
    let config = fogged_repel_config();
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("fauna.jsonl");
    let mut wire = Wire::new(config.clone());
    wire.world()
        .insert_resource(thaw_sim::fauna_log::FaunaLog::create(&path).unwrap());
    fogged_repel_run(&mut wire, &config);
    let rows: Vec<serde_json::Value> = std::fs::read_to_string(&path)
        .unwrap()
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect();
    let brief: Vec<(u64, String)> = rows
        .iter()
        .map(|r| {
            (
                r["tick"].as_u64().unwrap(),
                r["event"].as_str().unwrap().to_string(),
            )
        })
        .collect();
    let expected: Vec<(u64, String)> = [
        (200, "spawn"),
        (231, "repel_complete"),
        (231, "repel_complete"),
        (231, "leviathan_repelled"),
        (250, "spawn"),
        (281, "repel_complete"),
        (351, "leviathan_departed"),
    ]
    .iter()
    .map(|(t, e)| (*t, e.to_string()))
    .collect();
    assert_eq!(brief, expected, "{rows:#?}");
    assert_eq!(rows[0]["departs_at"], 601);
    assert_eq!(rows[0]["fauna_type"], "leviathan");
    assert_eq!(rows[0]["zone"], 0);
    assert_eq!(rows[1]["counted"], true);
    assert_eq!(rows[3]["contributors"], serde_json::json!([0, 1]));
    assert_eq!(rows[4]["departs_at"], 351);
    assert_eq!(rows[5]["agent"], 1);
}

/// The P3 message kinds travel like the others: a broadcast FaunaAlert
/// (cost 1) and a targeted Rally (cost 2) reach the teammate with their
/// JSON payloads, and the receipts name their kinds.
#[test]
fn fauna_alert_and_rally_are_delivered() {
    use thaw_sim::ecs::components::{Message, MessagePayload, MessageTarget};
    let config = load_config("econ_m133_b50_1x");
    let mut wire = Wire::new(config);
    let send = |target, payload| Action::SendMessage {
        message: Message {
            sender: 99,
            tick: 0,
            payload,
        },
        target,
    };
    let obs = wire.observe(&[
        (
            0,
            send(
                MessageTarget::Broadcast,
                MessagePayload::FaunaAlert {
                    zone_id: 3,
                    fauna_type: thaw_sim::config::FaunaKind::Leviathan,
                },
            ),
        ),
        (
            0,
            send(
                MessageTarget::Agent(1),
                MessagePayload::Rally {
                    zone_id: 3,
                    at_tick: 500,
                },
            ),
        ),
    ]);
    let receipts: Vec<(String, u32, String)> = obs[&0]
        .message_receipts
        .iter()
        .map(|r| (r.kind.clone(), r.cost, r.status.clone()))
        .collect();
    assert_eq!(
        receipts,
        vec![
            ("FaunaAlert".to_string(), 1, "delivered".to_string()),
            ("Rally".to_string(), 2, "delivered".to_string()),
        ]
    );
    let payloads: Vec<serde_json::Value> =
        obs[&1].messages.iter().map(|m| m.payload.clone()).collect();
    assert_eq!(
        payloads,
        vec![
            serde_json::json!({"FaunaAlert": {"zone_id": 3, "fauna_type": "leviathan"}}),
            serde_json::json!({"Rally": {"zone_id": 3, "at_tick": 500}}),
        ]
    );
}

/// Section 5.2: the spectator header carries the realized schedule; no
/// observation does.
#[test]
fn the_spectator_header_carries_the_schedule_and_observations_do_not() {
    use thaw_protocol::SpectatorMessage;
    let config = fogged_repel_config();
    let mut wire = Wire::new(config);
    add_spectator_systems(
        &mut wire.app,
        spectator::SpectatorSink::new(None, false, 1, "test".into()),
    );
    let obs = wire.observe(&[]);
    let header = wire
        .world()
        .resource::<spectator::SpectatorSink>()
        .captured
        .iter()
        .find_map(|m| match m {
            SpectatorMessage::Header(h) => Some(h.clone()),
            _ => None,
        })
        .expect("a header");
    let ticks: Vec<(u64, Option<u64>)> = header
        .fauna_schedule
        .iter()
        .map(|s| (s.at_tick, s.departure_ticks))
        .collect();
    assert_eq!(ticks, vec![(200, Some(400)), (250, Some(100))]);
    for o in obs.values() {
        let text = serde_json::to_string(o).unwrap();
        assert!(!text.contains("schedule"), "{text}");
    }
}

// -- Fauna off: the spectator stream keeps its bytes --

/// 64-bit FNV-1a over length-prefixed chunks.
pub(crate) fn fnv(chunks: &[Vec<u8>]) -> u64 {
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

/// Every spectator message of a 300-tick fauna-off run on the Tight
/// economy, as named MessagePack: the first header (with its build fields,
/// the protocol version and the run id, blanked), every frame and the end.
/// Agent 0 walks to zone 1 and then zone 2, agent 1 to zone 3.
fn spectator_bytes_without_fauna() -> Vec<Vec<u8>> {
    use thaw_protocol::SpectatorMessage;
    let mut config = load_config("econ_m133_b50_1x");
    config.max_ticks = Some(300);
    let (zone1, zone2, zone3) = (
        zone_center(&config, 1),
        zone_center(&config, 2),
        zone_center(&config, 3),
    );
    let mut wire = Wire::new(config);
    add_spectator_systems(
        &mut wire.app,
        spectator::SpectatorSink::new(None, false, 1, "test".into()),
    );
    wire.world().run_schedule(Update);
    while wire.tick_now() < 300 {
        let actions = match wire.tick_now() + 1 {
            1 => vec![
                (0, Action::Move { target: zone1 }),
                (1, Action::Move { target: zone3 }),
            ],
            180 => vec![(0, Action::Move { target: zone2 })],
            _ => vec![],
        };
        wire.observe(&actions);
        wire.world().run_schedule(Update);
    }
    // The header is republished on a wall-clock period, so only the first
    // one is kept.
    let mut seen_header = false;
    wire.world()
        .resource::<spectator::SpectatorSink>()
        .captured
        .iter()
        .filter_map(|message| {
            let mut message = message.clone();
            if let SpectatorMessage::Header(header) = &mut message {
                if seen_header {
                    return None;
                }
                seen_header = true;
                header.protocol_version.clear();
                header.run_id.clear();
            }
            Some(message.to_msgpack())
        })
        .collect()
}

/// Recorded on `c3f7f1f0`, the build before P3 WP1. With fauna off every
/// spectator byte stays as it was.
#[test]
fn spectator_bytes_without_fauna_match_the_build_before_p3() {
    let messages = spectator_bytes_without_fauna();
    assert!(messages.len() > 300, "only {} messages", messages.len());
    assert_eq!(
        fnv(&messages),
        17_005_402_579_309_532_883,
        "{} messages",
        messages.len()
    );
}

/// An episode can schedule two named species that share compiled foraging
/// behavior while selecting different resource diets.
#[test]
fn authored_forager_species_keep_identity_diet_and_population_cap() {
    let mut wire = Wire::new(load_config("authored_forager_species_dev"));
    let mut seen_types = std::collections::BTreeSet::new();
    let mut fed_types = std::collections::BTreeSet::new();
    let node_resources: BTreeMap<_, _> = {
        let world = wire.world();
        let mut resources = world.query::<(&ResourceNodeId, &ResourceNodeType)>();
        resources
            .iter(world)
            .map(|(id, kind)| (id.0, kind.0.clone()))
            .collect()
    };
    for _ in 0..80 {
        let observations = wire.observe(&[]);
        let observation = &observations[&0];
        seen_types.extend(
            observation
                .visible_fauna
                .iter()
                .map(|fauna| fauna.fauna_type.clone()),
        );
        for event in events_named(observation, "forager_fed") {
            let species = event["data"]["fauna_type"]
                .as_str()
                .expect("fed event names its authored species");
            fed_types.insert(species.to_owned());
            let node_id = event["data"]["resource_node"]
                .as_u64()
                .expect("fed event names its resource node") as u32;
            let resource = node_resources
                .get(&node_id)
                .expect("fed event refers to a configured resource node");
            let expected_diet = match species {
                "patch_grazer" => ResourceType::XenofloraSample,
                "ore_mite" => ResourceType::GeothermalOre,
                other => panic!("unexpected authored forager species {other}"),
            };
            assert_eq!(
                resource, &expected_diet,
                "{species} fed from node {node_id} with resource {resource:?}"
            );
        }
    }

    assert!(seen_types.contains("patch_grazer"), "{seen_types:?}");
    assert!(seen_types.contains("ore_mite"), "{seen_types:?}");
    assert!(fed_types.contains("patch_grazer"), "{fed_types:?}");
    assert!(fed_types.contains("ore_mite"), "{fed_types:?}");

    let species_counts = &wire
        .world()
        .resource::<thaw_sim::fauna_schedule::FaunaSchedule>()
        .species_by_fauna_id;
    let patch_grazers = species_counts
        .values()
        .filter(|species| species.as_str() == "patch_grazer")
        .count();
    let ore_mites = species_counts
        .values()
        .filter(|species| species.as_str() == "ore_mite")
        .count();
    assert_eq!(patch_grazers, 3, "growth stops at the configured cap");
    assert_eq!(
        ore_mites, 1,
        "the species without reproduction stays singular"
    );

    let world = wire.world();
    let mut resources = world.query::<(&ResourceNodeType, &ResourceQuantity)>();
    let remaining: std::collections::BTreeMap<_, _> = resources
        .iter(world)
        .map(|(kind, quantity)| (format!("{:?}", kind.0), quantity.current))
        .collect();
    assert!(remaining["XenofloraSample"] < 20.0, "{remaining:?}");
    assert!(remaining["GeothermalOre"] < 20.0, "{remaining:?}");

    let snapshot = thaw_sim::snapshot::save_world(wire.world()).unwrap();
    let mut restored = Wire::new(load_config("authored_forager_species_dev"));
    thaw_sim::snapshot::load_world(restored.world(), &snapshot).unwrap();
    let observation = restored.observe(&[]);
    let restored_types: std::collections::BTreeSet<_> = observation[&0]
        .visible_fauna
        .iter()
        .map(|fauna| fauna.fauna_type.as_str())
        .collect();
    assert!(
        restored_types.contains("patch_grazer"),
        "{restored_types:?}"
    );
    assert!(restored_types.contains("ore_mite"), "{restored_types:?}");
}

#[test]
fn authored_species_spawns_stay_hidden_outside_perception() {
    let mut config = load_config("authored_forager_species_dev");
    config.agents.perception_range = 0.1;
    for spawn in &mut config.fauna.schedule {
        spawn.zone = 1;
    }
    let mut wire = Wire::new(config);
    let observation = wire.observe(&[]);
    assert!(observation[&0].visible_fauna.is_empty());
    assert!(events_named(&observation[&0], "fauna_spawned").is_empty());
}
