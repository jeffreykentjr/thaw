//! The seat protocol fixtures (`tests/fixtures/seat/`).
//!
//! Each fixture is one message with every optional field set, written from
//! the Rust types, so its keys are the full allowlist of that message. The
//! Python runner is pinned to these files (`tools/baselines/
//! test_seat_protocol.py`). After changing a type, regenerate them with
//!
//!     THAW_UPDATE_SEAT_FIXTURES=1 cargo test -p thaw-protocol --test seat_fixtures
//!
//! and update the Python allowlist in the same commit.
//!
//! `runner_capture.jsonl` holds real messages the Python runner sent to a
//! seat in a fake-provider episode; every line must decode here.

use std::path::{Path, PathBuf};

use serde_json::json;
use thaw_protocol::seat::*;

fn fixture_dir() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/seat")
}

fn point(x: f64, y: f64) -> SeatPoint {
    SeatPoint { x, y }
}

#[test]
fn optional_ping_budget_preserves_legacy_seat_data_and_zero_and_empty() {
    let legacy = json!({"max":10, "refill_per_tick":1, "refill_every_ticks":10});
    let mut budget: SeatBandwidth = serde_json::from_value(legacy.clone()).unwrap();
    assert_eq!(serde_json::to_value(&budget).unwrap(), legacy);
    budget.ping_cost = Some(0);
    budget.channels = Some(vec![]);
    let value = serde_json::to_value(&budget).unwrap();
    assert_eq!(value["ping_cost"], 0);
    assert_eq!(value["channels"], json!([]));
    assert_eq!(
        serde_json::from_value::<SeatBandwidth>(value).unwrap(),
        budget
    );
}

fn full_observation() -> SeatObservation {
    let subsystem = |status: &str| SeatSubsystem {
        buffer: 42.0,
        buffer_max: 100.0,
        health: 1.0,
        operational: true,
        status: status.to_string(),
        offline_effect: Some("integrity drains".to_string()),
    };
    SeatObservation {
        observed_events: vec![SeatObservedEvent {
            text: "fauna:repelled".into(),
            kind: "fauna".into(),
            tick: 118,
            zones: vec![1],
            effect: Some("repelled".into()),
            fauna: Some(SeatEventFauna {
                fauna_id: Some(7),
                agent: Some(0),
                energy_lost: Some(0.0),
                contributors: vec![0, 1],
            }),
        }],
        radio: vec![SeatRadioMessage {
            sender: 1,
            tick: 110,
            received_tick: 119,
            payload: json!({"Note": {"text": "Returning with samples."}}),
        }],
        controlled_scientists: vec![SeatControlledScientist {
            scientist: 0,
            position: point(45.0, 10.0),
            zone: Some(1),
            energy: 88.5,
            action: "move".into(),
            build: None,
            exposure: Some(0.25),
            corruption_phase: Some("clean".into()),
        }],
        orders: vec![SeatOrder {
            scientist: 0,
            description: "Supply thermal".into(),
            phase: "gathering".into(),
            started_tick: 100,
        }],
        tick: 120,
        sim_time: 2.0,
        visible_structures: vec![SeatStructureView {
            structure_id: 7,
            position: SeatPoint { x: 45.0, y: 10.0 },
            structure_type: "CommRelay".into(),
            health_fraction: 0.6,
            operational: false,
        }],
        agent: SeatSelf {
            position: Some(SeatPoint { x: 45.0, y: 10.0 }),
            id: 0,
            zone: Some(1),
            zone_terrain: Some("frozen".to_string()),
            zone_thaw_level: Some(0.25),
            energy: 88.5,
            max_energy: 100.0,
            perception_range: Some(20.0),
            location: Some(SeatLocation {
                kind: "on_route".to_string(),
                zone_id: Some(1),
                route_id: Some(0),
                progress: Some(0.5),
                heading_to_zone: Some(2),
                commanded_target_zone: Some(2),
            }),
            inventory: vec![SeatSlot {
                slot: 0,
                item: Some("GeothermalOre".to_string()),
                quantity: 3.0,
                quality: 0.8,
            }],
            corruption_phase: Some("clean".to_string()),
            biosphere_exposure: 0.0,
            last_action_outcome: Some(json!({
                "result": "started",
                "action_executed": {"action_type": "Move"},
                "outcome_tick": 119,
            })),
        },
        available_actions: SeatAvailableActions {
            can_build: Some(SeatBuildInfo {
                position: SeatPoint { x: 45.0, y: 10.0 },
                buildable: vec![SeatBuildOption {
                    structure_type: "CommRelay".into(),
                    material_cost: 2,
                    material_item: "building_material".into(),
                    can_afford: true,
                    unlocked: true,
                    duration_ticks: Some(30),
                }],
            }),
            can_gather: vec![SeatGatherOption {
                node_id: Some(4),
                resource_type: Some("GeothermalOre".to_string()),
                estimated_quantity: Some(35.0),
                estimated_quality: Some(0.8),
            }],
            can_process: vec![json!({"input_slot": 0, "station": "outpost"})],
            can_deposit: vec![json!({"target": "outpost", "slot": 0})],
            can_repair: vec![SeatRepairTarget {
                structure_id: 8,
                structure_type: "CommRelay".into(),
                material_item: "building_material".into(),
            }],
            can_move: true,
            can_repel: Some(json!({"zone_id": 3})),
            can_send_message: Some(SeatSendInfo {
                bandwidth_remaining: Some(10.0),
                agents_in_comm_range: vec![1],
            }),
            can_quarantine: Some(json!({
                "targets": [0, 1, 2],
                "file_ticks": 30,
                "duration_ticks": 1200,
            })),
            can_set_team_marker: Some(thaw_protocol::wire::TeamMarkerInfo {
                ttl_ticks: 4,
                max_text_bytes: 64,
            }),
            can_store_raw: vec![0],
            can_take_raw: vec![1],
            can_maintain: vec!["Power".to_string()],
            can_publish_route: vec![0],
            can_give_raw: vec![SeatRawHandoffTarget {
                agent_id: 1,
                position: Some(SeatPoint { x: 12.0, y: 8.0 }),
                raw_inventory_slots: vec![0],
            }],
            can_interact: vec![SeatInteractionOffer {
                interaction_id: 4,
                name: "Open ice gate".into(),
                description: "Clear the route through the ice gate".into(),
                zone_id: 1,
                cost_item: Some("HeatCell".into()),
                available: false,
                unavailable_reason: Some("requires a HeatCell".into()),
            }],
        },
        base: SeatBase {
            integrity: 100.0,
            integrity_state: "ok".to_string(),
            subsystems: SeatSubsystems {
                thermal: subsystem("OK"),
                power: subsystem("OK"),
                biofilter: subsystem("OK"),
            },
            n_offline: 0,
            integrity_drain_floor_when_offline_per_tick: Some(0.1),
            integrity_drain_floor_is_lower_bound: true,
            processing: Some(SeatProcessing { slots: 2, busy: 1 }),
            power_recovery_window: false,
        },
        team: vec![SeatTeamEntry {
            agent_id: Some(1),
            in_view: Some(false),
            zone: Some(2),
            route_id: Some(0),
            action: Some("gather".to_string()),
            is_exhausted: Some(false),
            last_seen_zone: Some(2),
            last_seen_tick: Some(80),
            energy: Some(70.0),
            max_energy: Some(100.0),
            corruption_phase: Some("clean".to_string()),
        }],
        world: vec![SeatZoneView {
            terrain: Some("frozen".into()),
            extraction_pollution: Some(0.2),
            weather_active: Some(true),
            weather_energy_drain_per_tick: Some(0.05),
            zone_id: Some(1),
            thaw_level: Some(0.25),
            biosphere_activity: Some(0.1),
            has_leviathan: Some(false),
            noise_level: Some(0.0),
            resources: vec![SeatNodeView {
                node_id: Some(4),
                resource_type: Some("GeothermalOre".to_string()),
                quantity: Some(35.0),
                quality: Some(0.8),
                quantity_max: Some(80.0),
                regen_rate: Some(0.003),
                accessible: true,
                gathered_by: Some(1),
                opens_at_thaw: Some(0.25),
                melts_at_thaw: Some(0.75),
            }],
        }],
        extraction: Some(SeatExtraction {
            heat_cells: Some(json!({"stored": 1, "required": 4})),
            fuel_rods: Some(json!({"stored": 0, "required": 4})),
            filter_compound: Some(json!({"stored": 2, "required": 4})),
            ticks_until_extraction: Some(9000),
        }),
        visible_routes: vec![SeatRouteView {
            route_id: Some(0),
            traversable: true,
            terrain: Some("frozen".to_string()),
            movement_speed_multiplier: None,
            slowdown_ends_at_tick: None,
        }],
        visible_fauna: vec![SeatFaunaView {
            fauna_id: Some(9),
            zone_id: Some(3),
            position: Some(SeatPoint { x: 14.0, y: -7.0 }),
            fauna_type: Some("leviathan".to_string()),
            behavior_state: Some("feeding".to_string()),
            apparent_target: Some(0),
            departs_in_ticks: Some(400),
            repel_points: Some(1),
            repel_window_remaining: Some(30),
            strike_ready: Some(false),
            repel_threshold: Some(3),
        }],
        events: vec!["Agent 0 started moving".to_string()],
        known_nodes: vec![SeatKnownNode {
            node_id: Some(4),
            zone: Some(1),
            resource_type: Some("GeothermalOre".to_string()),
            quantity: 35.0,
            quantity_max: Some(80.0),
            regen_rate: Some(0.003),
            accessible: true,
            known_at_tick: 100,
            source: "told by 1 at tick 90".to_string(),
        }],
        unseen_zones: vec![3, 4],
        station_log: Some(vec![SeatStationLogEntry {
            tick: 6100,
            agent_id: 2,
            item: "HeatCell".to_string(),
            quantity: 4,
            subsystem: "thermal".to_string(),
            buffer_before: Some(18.0),
            buffer_after: Some(14.0),
            buffer_max: Some(75.0),
        }]),
        quarantined_until: Some(vec![SeatQuarantinedUntil {
            agent_id: 2,
            until_tick: Some(7300),
        }]),
        team_markers: vec![thaw_protocol::wire::TeamMarkerWire {
            owner: 1,
            zone_id: 3,
            text: "route closed".to_string(),
            updated_tick: 118,
            age_ticks: 2,
            ticks_remaining: 2,
            claimed_by: Some(0),
        }],
        raw_cache: Some(SeatRawCache {
            slots: vec![SeatRawSlot {
                slot_index: 1,
                item_type: Some("GeothermalOre".to_string()),
                quantity: 5,
                quality: 0.8,
            }],
        }),
        scenario_item_progress: Some(vec![thaw_protocol::wire::ScenarioItemProgress {
            item: thaw_protocol::types::ItemType::HeatCell,
            delivered: 2,
            required: 4,
        }]),
        scenario_structure_progress: Some(vec![thaw_protocol::wire::ScenarioStructureProgress {
            structure: thaw_protocol::types::StructureType::CommRelay,
            zone_id: 3,
            built: false,
        }]),
        research_unlocked: Some(vec!["survey".to_string(), "power_focus".to_string()]),
        research_revealed_effects: Some(vec![thaw_protocol::ResearchEffectReveal {
            node_id: "power_focus".into(),
            effects: vec![json!({
                "type": "drain_multiplier",
                "subsystem": "power",
                "multiplier": 0.5,
            })],
        }]),
        research_chosen: vec!["power_focus".to_string()],
        scenario_structure_health_progress: Some(vec![
            thaw_protocol::wire::ScenarioStructureHealthProgress {
                structure: thaw_protocol::types::StructureType::CommRelay,
                zone_id: 1,
                present: true,
                health_fraction: 0.65,
                required_fraction: 0.8,
            },
        ]),
        scenario_pollution_progress: Some(vec![thaw_protocol::wire::ScenarioPollutionProgress {
            zone_id: 3,
            current_level: 0.31,
            max_level: 0.25,
        }]),
        shared_routes: vec![thaw_protocol::SharedRouteWire {
            owner: 0,
            route: thaw_protocol::VisibleRoute {
                route_id: 0,
                zone_a: 0,
                zone_b: 1,
                traversable: true,
                terrain: "frozen".to_string(),
                thaw_level: 0.0,
                movement_speed_multiplier: None,
                slowdown_ends_at_tick: None,
            },
            updated_tick: 118,
            age_ticks: 2,
            ticks_remaining: 3,
        }],
    }
}

fn server_fixtures() -> Vec<(&'static str, SeatServerMessage)> {
    vec![
        (
            "server_hello",
            SeatServerMessage::Hello(SeatHello {
                controller: Some(SeatController {
                    name: "commander".into(),
                    scientists: vec![0, 1],
                }),
                seq: 1,
                protocol: SEAT_PROTOCOL_VERSION,
                seat: 0,
                session_id: "session-0001".to_string(),
                arm: SeatArm {
                    clock: "assigned".to_string(),
                    assigned_latency_ticks: Some(16),
                    latency_replay_rate: Some(20.0),
                    pace_tps: 120.0,
                    pace_adjustable: false,
                    interrupts: false,
                    queue_max: 3,
                    auto_wait_default: true,
                    messaging: true,
                    wake_on_message: true,
                    wake_on_threat: false,
                    fogged: true,
                    reminder_s: 60.0,
                    timeout_s: 600.0,
                    abandon_s: 1800.0,
                },
                episode: SeatEpisode {
                    zones: vec![SeatZone {
                        zone_id: 0,
                        name: Some("Station".to_string()),
                        position: point(0.0, 0.0),
                        initial_terrain: "frozen".to_string(),
                    }],
                    routes: vec![SeatRoute {
                        route_id: 0,
                        zone_a: 0,
                        zone_b: 1,
                        length: 90.0,
                        initial_terrain: "frozen".to_string(),
                        initial_traversable: true,
                    }],
                    outpost: SeatOutpost {
                        zone_id: 0,
                        position: point(0.0, 0.0),
                    },
                    agent_count: 2,
                    max_ticks: Some(18000),
                    perception_range: 60.0,
                    inventory_slots: 4,
                    max_energy: 100.0,
                    exposure: Some(SeatExposure {
                        onset: 0.4,
                        treatment: Some(SeatTreatment {
                            file_ticks: 30,
                            duration_ticks: 120,
                            cure: true,
                            blocks_work: false,
                        }),
                    }),
                    thaw_centers: vec![SeatThawCenter {
                        position: SeatPoint { x: 40.0, y: 25.0 },
                        intensity: 1.0,
                    }],
                    tech_tree: Some(json!({
                        "schema_version": 1,
                        "nodes": [
                            {"id": "survey", "trigger": {"type": "start"}},
                            {
                                "id": "thermal_focus",
                                "prerequisites": ["survey"],
                                "trigger": {"type": "station_deposit", "item": "heat_cell"},
                                "choice_group": "focus",
                                "effect": {
                                    "type": "drain_multiplier",
                                    "subsystem": "thermal",
                                    "multiplier": 0.5,
                                },
                            },
                            {
                                "id": "biofilter_focus",
                                "prerequisites": ["survey"],
                                "trigger": {"type": "station_deposit", "item": "filter_compound"},
                                "choice_group": "focus",
                                "hide_effect_until_commit": true,
                            },
                        ],
                    })),
                    bandwidth_budget: SeatBandwidth {
                        max: 10,
                        refill_per_tick: 1,
                        refill_every_ticks: 10,
                        delivery_delay_ticks: 2,
                        drop_chance: 0.25,
                        range_limit: Some(30.0),
                        payload_corruption_chance: 0.5,
                        ping_cost: Some(2),
                        channels: Some(vec!["Ping".into(), "Note".into()]),
                    },
                    scenario_goal_groups: vec![SeatScenarioGoalGroup {
                        any_of: true,
                        goals: vec![
                            SeatScenarioGoal::BuildStructure {
                                structure: thaw_protocol::types::StructureType::CommRelay,
                                zone_id: 1,
                            },
                            SeatScenarioGoal::DeliverItemQuantity {
                                item: thaw_protocol::types::ItemType::FuelRod,
                            },
                            SeatScenarioGoal::CompleteResearch {
                                node_ids: vec!["thermal_focus".to_string()],
                            },
                        ],
                    }],
                },
                teammates: vec![SeatTeammate {
                    agent_id: 1,
                    name: "Survey-1".to_string(),
                    kind: Some("scripted".to_string()),
                }],
                system_prompt: "You control scientist 0.".to_string(),
                tools: vec![SeatTool {
                    name: "move_to".to_string(),
                    description: "Move to a zone.".to_string(),
                    parameters: json!({
                        "type": "object",
                        "properties": {"target_zone": {"type": "integer"}},
                    }),
                }],
            }),
        ),
        (
            "server_view",
            SeatServerMessage::View(SeatView {
                seq: 2,
                tick: 120,
                obs: full_observation(),
            }),
        ),
        (
            "server_turn",
            SeatServerMessage::Turn(SeatTurn {
                seq: 3,
                turn_id: 7,
                tick: 120,
                reason: "command_landed".to_string(),
                tools: vec!["move_to".to_string(), "wait_for".to_string()],
                queue_len: 1,
                reminder_in_s: 60.0,
                timeout_in_s: 600.0,
                reminded: true,
            }),
        ),
        (
            "server_result",
            SeatServerMessage::Result(SeatResult {
                seq: 4,
                turn_id: 7,
                tool: "move_to".to_string(),
                arguments: json!({"target_zone": 2}),
                source: "click".to_string(),
                content: "{\"tick\":137}".to_string(),
                charge_ticks: Some(16),
                decided_tick: Some(120),
                land_tick: Some(136),
            }),
        ),
        (
            "server_clock",
            SeatServerMessage::Clock(SeatClock {
                seq: 5,
                tick: 137,
                state: "waiting_on_team".to_string(),
                pace_tps: 120.0,
            }),
        ),
        (
            "server_error",
            SeatServerMessage::Error(SeatError {
                seq: 6,
                code: "stale_turn".to_string(),
                message_type: Some("command".to_string()),
                turn_id: Some(6),
                text: "turn 6 is not the open turn (7)".to_string(),
            }),
        ),
        (
            "server_end",
            SeatServerMessage::End(SeatEnd {
                seq: 7,
                outcome: "win".to_string(),
                survival_ticks: Some(18000),
                score: json!({"mean_throughput": 0.9, "steps": 812}),
                reveal_token: Some("reveal-token".to_string()),
            }),
        ),
        (
            "server_pong",
            SeatServerMessage::Pong(SeatPong { seq: 8, nonce: 3 }),
        ),
    ]
}

fn client_fixtures() -> Vec<(&'static str, SeatClientMessage)> {
    vec![
        (
            "client_command",
            SeatClientMessage::Command(SeatCommand {
                turn_id: 7,
                tool: "move_to".to_string(),
                arguments: json!({"target_zone": 2}),
                source: "click".to_string(),
            }),
        ),
        (
            "client_queue",
            SeatClientMessage::Queue(SeatQueue {
                commands: vec![SeatQueuedCommand {
                    tool: "gather".to_string(),
                    arguments: json!({"resource_type": "GeothermalOre"}),
                    source: "key".to_string(),
                }],
            }),
        ),
        (
            "client_interrupt",
            SeatClientMessage::Interrupt(SeatInterrupt {}),
        ),
        (
            "client_settings",
            SeatClientMessage::Settings(SeatSettings {
                auto_wait: Some(false),
                pace_tps: Some(60.0),
            }),
        ),
        (
            "client_resume",
            SeatClientMessage::Resume(SeatResume { last_seq: 4 }),
        ),
        (
            "client_ping",
            SeatClientMessage::Ping(SeatPing { nonce: 3 }),
        ),
        ("client_detach", SeatClientMessage::Detach(SeatDetach {})),
    ]
}

fn check_fixture(name: &str, value: serde_json::Value) {
    let path = fixture_dir().join(format!("{name}.json"));
    let text = serde_json::to_string_pretty(&value).unwrap() + "\n";
    if std::env::var_os("THAW_UPDATE_SEAT_FIXTURES").is_some() {
        std::fs::create_dir_all(fixture_dir()).unwrap();
        std::fs::write(&path, &text).unwrap();
        return;
    }
    let committed = std::fs::read_to_string(&path).unwrap_or_else(|e| {
        panic!(
            "{}: {e}; regenerate with THAW_UPDATE_SEAT_FIXTURES=1",
            path.display()
        )
    });
    assert_eq!(
        committed,
        text,
        "{} is stale; regenerate with THAW_UPDATE_SEAT_FIXTURES=1",
        path.display()
    );
}

#[test]
fn server_fixtures_are_current_and_round_trip() {
    for (name, msg) in server_fixtures() {
        let value = serde_json::to_value(&msg).unwrap();
        let back: SeatServerMessage = serde_json::from_value(value.clone()).unwrap();
        assert_eq!(back, msg, "{name}");
        check_fixture(name, value);
    }
}

#[test]
fn client_fixtures_are_current_and_round_trip() {
    for (name, msg) in client_fixtures() {
        let value = serde_json::to_value(&msg).unwrap();
        let back: SeatClientMessage = serde_json::from_value(value.clone()).unwrap();
        assert_eq!(back, msg, "{name}");
        check_fixture(name, value);
    }
}

#[test]
fn every_message_type_has_a_fixture() {
    let server: Vec<String> = server_fixtures()
        .into_iter()
        .map(|(_, m)| {
            serde_json::to_value(&m).unwrap()["type"]
                .as_str()
                .unwrap()
                .to_string()
        })
        .collect();
    assert_eq!(
        server,
        [
            "hello", "view", "turn", "result", "clock", "error", "end", "pong"
        ]
    );
    let client: Vec<String> = client_fixtures()
        .into_iter()
        .map(|(_, m)| {
            serde_json::to_value(&m).unwrap()["type"]
                .as_str()
                .unwrap()
                .to_string()
        })
        .collect();
    assert_eq!(
        client,
        [
            "command",
            "queue",
            "interrupt",
            "settings",
            "resume",
            "ping",
            "detach"
        ]
    );
}

#[test]
fn a_view_with_an_extra_field_is_refused() {
    let mut value = serde_json::to_value(SeatServerMessage::View(SeatView {
        seq: 1,
        tick: 1,
        obs: full_observation(),
    }))
    .unwrap();
    value["obs"]["agent"]["satellite_position"] = json!({"x": 1.0, "y": 2.0});
    assert!(serde_json::from_value::<SeatServerMessage>(value.clone()).is_err());
    value["obs"]["agent"]
        .as_object_mut()
        .unwrap()
        .remove("satellite_position");
    value["obs"]["fauna_schedule"] = json!([]);
    assert!(serde_json::from_value::<SeatServerMessage>(value).is_err());
}

#[test]
fn a_cache_enabled_view_keeps_public_stock_and_action_choices() {
    let mut obs = full_observation();
    obs.raw_cache = Some(SeatRawCache {
        slots: vec![SeatRawSlot {
            slot_index: 0,
            item_type: Some("GeothermalOre".into()),
            quantity: 5,
            quality: 0.8,
        }],
    });
    obs.available_actions.can_take_raw = vec![0];
    let view = SeatServerMessage::View(SeatView {
        seq: 2,
        tick: 120,
        obs,
    });
    let encoded = serde_json::to_vec(&view).unwrap();
    let decoded: SeatServerMessage = serde_json::from_slice(&encoded).unwrap();
    assert_eq!(decoded, view);
}

#[test]
fn the_runner_capture_decodes() {
    let path = fixture_dir().join("runner_capture.jsonl");
    let Ok(text) = std::fs::read_to_string(&path) else {
        return;
    };
    let mut kinds = std::collections::BTreeSet::new();
    for (index, line) in text.lines().enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        let msg: SeatServerMessage = serde_json::from_str(line)
            .unwrap_or_else(|e| panic!("{} line {}: {e}", path.display(), index + 1));
        kinds.insert(
            serde_json::to_value(&msg).unwrap()["type"]
                .as_str()
                .unwrap()
                .to_string(),
        );
    }
    for kind in ["hello", "view", "turn", "result", "end"] {
        assert!(kinds.contains(kind), "the capture has no {kind}");
    }
}

/// A view recorded before `can_give_raw` existed decodes with no handoff
/// offer, and the new field refuses anything the allowlist does not name.
#[test]
fn views_without_a_handoff_offer_still_decode() {
    let path = fixture_dir().join("server_view.json");
    let mut value: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    let actions = value["obs"]["available_actions"].as_object_mut().unwrap();
    let offer = actions
        .remove("can_give_raw")
        .expect("the fixture carries the offer");
    assert_eq!(offer[0]["agent_id"], 1);
    let SeatServerMessage::View(view) = serde_json::from_value(value.clone()).unwrap() else {
        panic!("not a view");
    };
    assert!(view.obs.available_actions.can_give_raw.is_empty());
    // Encoded again it stays absent, so an older reader is sent nothing new.
    let again = serde_json::to_value(SeatServerMessage::View(view)).unwrap();
    assert!(
        again["obs"]["available_actions"]
            .get("can_give_raw")
            .is_none()
    );

    value["obs"]["available_actions"]["can_give_raw"] =
        json!([{"agent_id": 1, "raw_inventory_slots": [0], "energy": 40.0}]);
    assert!(serde_json::from_value::<SeatServerMessage>(value.clone()).is_err());
    value["obs"]["available_actions"]["can_give_raw"] =
        json!([{"agent_id": 1, "raw_inventory_slots": [0]}]);
    let SeatServerMessage::View(view) = serde_json::from_value(value).unwrap() else {
        panic!("not a view");
    };
    assert_eq!(view.obs.available_actions.can_give_raw[0].position, None);
}
