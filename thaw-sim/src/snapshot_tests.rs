//! Snapshot and restore on the real schedule.
//!
//! Each test builds the app the binary builds (same resources, same systems),
//! drives it tick by tick with scripted actions sent over the real action
//! socket, and compares two continuations of one snapshot: the world that
//! wrote it and a restored one. They are compared tick by tick on the whole
//! world state (the snapshot's canonical bytes, random streams included),
//! the observation messages, and the metrics records.

use super::*;
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

use thaw_sim::config::{
    EpisodeConfig, GameMode, Position2D, ResourceSpawnConfig, ScenarioCriterion,
};
use thaw_sim::ecs::components::*;
use thaw_sim::ecs::resources::{DisasterTracker, ExtractionPollution};
use thaw_sim::lua_mod::LuaModRuntime;
use thaw_sim::net::ZmqSockets;
use thaw_sim::net::protocol::Observation;
use thaw_sim::snapshot::{Shape, WorldSnapshot, load_world, save_world};
use thaw_sim::tech_tree::{TechEffect, TechNode, TechState, TechTrigger};
use thaw_sim::wasm_mod::{WasmModLane, WasmModRuntime};

mod authored_control_lua_tests;
mod combined_event_trigger_tests;
mod lua_dynamic_deposit_tests;
mod lua_research_aware_rules_tests;
mod lua_research_thaw_tests;
mod pollution_threshold_event_tests;
mod research_event_tests;
mod scenario_goal_tests;
mod structure_event_tests;

type Script = BTreeMap<u64, Vec<(u32, Action)>>;

/// Per tick: the tick, the world's canonical snapshot bytes and the
/// observation messages.
type Trace = Vec<(u64, Vec<u8>, Vec<Vec<u8>>)>;

#[test]
fn delivered_item_scenario_passes_fails_and_restores_after_a_delivery() {
    let config = load_config("deliver_goods_dev");
    let delivery = Script::from([(1, vec![(0, Action::Deposit { target: 0, slot: 0 })])]);
    let load_fuel_rod = |sim: &mut Sim, quantity| {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let (_, mut inventory) = agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .expect("agent 0");
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::FuelRod,
            quantity,
            quality: 1.0,
        });
    };

    let mut original = Sim::new(config.clone());
    load_fuel_rod(&mut original, 1);
    let delivered = original.run(&delivery, 1);
    let observation: Observation = rmp_serde::from_slice(&delivered[0].2[0][12..]).unwrap();
    assert_eq!(
        observation.scenario_item_progress,
        Some(vec![thaw_sim::net::protocol::ScenarioItemProgress {
            item: ItemType::FuelRod,
            delivered: 1,
            required: 1,
        }])
    );
    assert_eq!(
        original
            .world()
            .resource::<thaw_sim::ecs::resources::ThroughputTracker>()
            .delivered_item_quantities
            .get(&ItemType::FuelRod),
        Some(&1)
    );
    let snapshot = save_world(original.world()).unwrap();
    let expected = original.run(&Script::new(), 10);

    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 10), expected);
    let score = &restored
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win");
    assert!(score.scenario_results.as_ref().unwrap()[0].met);

    let mut failure_config = config;
    let GameMode::Scenario(scenario) = &mut failure_config.game_mode else {
        panic!("example episode must be a scenario");
    };
    let ScenarioCriterion::DeliverItemQuantity { quantity, .. } = &mut scenario.success_criteria[0]
    else {
        panic!("example episode must use a delivery goal");
    };
    *quantity = 2;
    let mut failure = Sim::new(failure_config);
    load_fuel_rod(&mut failure, 1);
    failure.run(&delivery, 10);
    let score = &failure
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "partial");
    assert!(!score.scenario_results.as_ref().unwrap()[0].met);

    let mut legacy = Sim::new(load_config("race_the_thaw_dev"));
    legacy.world().resource_mut::<ZmqSockets>().use_json = true;
    let trace = legacy.run(&Script::new(), 1);
    let observation: Observation = serde_json::from_slice(&trace[0].2[0][12..]).unwrap();
    assert!(observation.scenario_item_progress.is_none());
    assert!(
        serde_json::to_value(observation)
            .unwrap()
            .get("scenario_item_progress")
            .is_none()
    );
}

#[test]
fn authored_gate_interaction_is_offered_applied_and_restored() {
    let config = load_config("operate_ice_gate_dev");
    let mut sim = Sim::new(config.clone());
    let initial = sim.tick(&[]);
    let observation: Observation = rmp_serde::from_slice(&initial[0][12..]).unwrap();
    assert_eq!(observation.available_actions.can_interact.len(), 2);
    let offer = &observation.available_actions.can_interact[0];
    assert!(
        offer.available,
        "control should be offered as usable at spawn"
    );
    assert_eq!(offer.interaction_id, 1);
    assert!(
        !observation.visible_routes[0].traversable,
        "the route begins behind its authored gate"
    );
    let interaction_id = offer.interaction_id;
    let before_use = save_world(sim.world()).expect("save before interaction");

    let changed = sim.tick(&[(0, Action::Interact { interaction_id })]);
    let observation: Observation = rmp_serde::from_slice(&changed[0][12..]).unwrap();
    assert!(observation.visible_routes[0].traversable);
    assert_eq!(
        sim.world().resource::<DisasterTracker>().fired.get(&1),
        Some(&2),
        "the event starts on the tick the control is used"
    );
    let world = sim.world();
    let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
    assert!(nodes.iter(world).any(|(zone, kind, stock)| {
        zone.0.0 == 1 && kind.0 == ResourceType::CryoCrystal && stock.max == 20.0
    }));
    let outcome = observation
        .last_action_outcome
        .expect("interaction outcome");
    assert_eq!(outcome.action_executed.action_type, "interact");
    assert_eq!(outcome.action_executed.target, Some(1));
    assert_eq!(outcome.result, "success");
    assert_eq!(
        observation.available_actions.can_interact[0]
            .unavailable_reason
            .as_deref(),
        Some("already used")
    );

    let mut restored_before_use = Sim::new(config.clone());
    load_world(restored_before_use.world(), &before_use).expect("restore before interaction");
    let restored_action = restored_before_use.tick(&[(0, Action::Interact { interaction_id })]);
    assert_eq!(restored_action[0], changed[0]);
    assert_eq!(
        save_world(restored_before_use.world())
            .unwrap()
            .canonical_bytes(),
        save_world(sim.world()).unwrap().canonical_bytes(),
        "restoring before use must reproduce the same gate and control state"
    );

    let snapshot = save_world(sim.world()).expect("save after interaction");
    let continuation_tick = sim.tick_now() + 3;
    let expected = sim.run(&Script::new(), continuation_tick);
    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).expect("restore after interaction");
    let restored_until = restored.tick_now() + 3;
    assert_eq!(restored.run(&Script::new(), restored_until), expected);
    let observation: Observation = rmp_serde::from_slice(&expected[0].2[0][12..]).unwrap();
    assert!(observation.visible_routes[0].traversable);
    assert_eq!(
        restored.world().resource::<DisasterTracker>().fired.get(&1),
        Some(&2),
        "restoring after the event must not fire it again"
    );
    assert_eq!(
        observation.available_actions.can_interact[0]
            .unavailable_reason
            .as_deref(),
        Some("already used")
    );
}

#[test]
fn research_can_unlock_a_control_and_locked_attempts_do_not_consume_its_cost() {
    use thaw_sim::config::InteractionEffect;

    let mut config = load_config("operate_ice_gate_dev");
    config.tech_tree = load_config("tech_choice_dev").tech_tree;
    config.map.interactions[0].required_research = vec!["thermal_focus".into()];
    config.map.interactions[0].cost_item = Some("fuel_rod".into());
    let interaction_id = config.map.interactions[0].id;
    let route_id = match &config.map.interactions[0].effect {
        InteractionEffect::ReleaseRouteGate { route_id } => *route_id,
        _ => unreachable!(),
    };
    let mut sim = Sim::new(config);
    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let (_, mut inventory) = agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .expect("agent 0");
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::FuelRod,
            quantity: 1,
            quality: 1.0,
        });
    }

    let initial = sim.tick(&[]);
    let observation: Observation = rmp_serde::from_slice(&initial[0][12..]).unwrap();
    let offer = &observation.available_actions.can_interact[0];
    assert!(!offer.available);
    assert_eq!(
        offer.unavailable_reason.as_deref(),
        Some("requires research: thermal_focus")
    );

    let attempted = sim.tick(&[(0, Action::Interact { interaction_id })]);
    let observation: Observation = rmp_serde::from_slice(&attempted[0][12..]).unwrap();
    let outcome = observation
        .last_action_outcome
        .expect("interaction outcome");
    assert_eq!(outcome.result, "failed_precondition");
    assert_eq!(
        outcome.detail.as_deref(),
        Some("required research has not been completed")
    );
    assert!(
        !sim.world()
            .resource::<InteractionState>()
            .used_controls
            .contains(&interaction_id)
    );
    assert!(
        !sim.world()
            .resource::<InteractionState>()
            .released_route_gates
            .contains(&route_id)
    );
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    let (_, inventory) = agents.iter(world).find(|(id, _)| id.0 == 0).unwrap();
    assert_eq!(inventory.slots[0].as_ref().unwrap().quantity, 1);

    sim.app
        .world_mut()
        .resource_mut::<thaw_sim::tech_tree::TechState>()
        .unlocked
        .insert("thermal_focus".into());
    let ready = sim.tick(&[]);
    let observation: Observation = rmp_serde::from_slice(&ready[0][12..]).unwrap();
    assert!(observation.available_actions.can_interact[0].available);
    let unlocked = sim.tick(&[(0, Action::Interact { interaction_id })]);
    let observation: Observation = rmp_serde::from_slice(&unlocked[0][12..]).unwrap();
    assert!(observation.visible_routes[0].traversable);
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    let (_, inventory) = agents.iter(world).find(|(id, _)| id.0 == 0).unwrap();
    assert!(inventory.slots[0].is_none());
}

#[test]
fn used_interaction_can_wait_as_a_condition_for_a_later_event() {
    use thaw_sim::config::DisasterTrigger;

    let mut config = load_config("operate_ice_gate_dev");
    config.disasters[0].trigger = DisasterTrigger::AllOf {
        conditions: vec![
            DisasterTrigger::AtTick { tick: 4 },
            DisasterTrigger::WhenInteractionUsed { interaction_id: 1 },
        ],
    };
    let mut sim = Sim::new(config);
    sim.tick(&[]); // tick 1
    sim.tick(&[(0, Action::Interact { interaction_id: 1 })]); // tick 2
    assert!(
        !sim.world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&1)
    );
    sim.tick(&[]); // tick 3
    assert!(
        !sim.world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&1)
    );
    sim.tick(&[]); // tick 4
    assert_eq!(
        sim.world().resource::<DisasterTracker>().fired.get(&1),
        Some(&4),
        "the used-control condition remains true until the other condition is met"
    );
}

#[test]
fn interaction_episode_keeps_named_observations_as_controls_enter_and_leave_view() {
    use thaw_sim::config::{InteractionConfig, InteractionEffect};

    let mut config = load_config("level1_1x");
    assert!(
        !matches!(config.game_mode, GameMode::Scenario(_)),
        "this checks an ordinary episode rather than scenario progress"
    );
    let route_id = config.map.routes[0].route_id;
    let control_position = Position2D {
        x: config.outpost.position.x + 10_000.0,
        y: config.outpost.position.y + 10_000.0,
    };
    config.map.interactions = vec![InteractionConfig {
        id: 77,
        name: "Open the route".into(),
        description: "Release the route gate.".into(),
        zone_id: config.outpost.zone_id,
        position: control_position,
        interaction_range: 5.0,
        cost_item: None,
        required_research: Vec::new(),
        effect: InteractionEffect::ReleaseRouteGate { route_id },
    }];
    let mut sim = Sim::new(config);

    let outside = sim.tick(&[]);
    let payload: serde_json::Value = rmp_serde::from_slice(&outside[0][12..]).unwrap();
    assert!(
        payload.is_object(),
        "interaction episodes use named MessagePack"
    );
    let observation: Observation = rmp_serde::from_slice(&outside[0][12..]).unwrap();
    assert!(observation.available_actions.can_interact.is_empty());

    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Position)>();
        let (_, mut position) = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap();
        position.0 = control_position;
    }
    let inside = sim.tick(&[]);
    let payload: serde_json::Value = rmp_serde::from_slice(&inside[0][12..]).unwrap();
    assert!(
        payload.is_object(),
        "the layout stays named when a control appears"
    );
    let observation: Observation = rmp_serde::from_slice(&inside[0][12..]).unwrap();
    assert_eq!(observation.available_actions.can_interact.len(), 1);
    assert_eq!(
        observation.available_actions.can_interact[0].interaction_id,
        77
    );

    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Position)>();
        let (_, mut position) = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap();
        position.0 = Position2D {
            x: control_position.x + 10_000.0,
            y: control_position.y + 10_000.0,
        };
    }
    let outside_again = sim.tick(&[]);
    let payload: serde_json::Value = rmp_serde::from_slice(&outside_again[0][12..]).unwrap();
    assert!(
        payload.is_object(),
        "the layout stays named after a control disappears"
    );
    let observation: Observation = rmp_serde::from_slice(&outside_again[0][12..]).unwrap();
    assert!(observation.available_actions.can_interact.is_empty());
}

#[test]
fn ice_gate_episode_wins_from_its_start_using_offered_actions() {
    fn observe(sim: &mut Sim, actions: &[(u32, Action)]) -> Observation {
        let messages = sim.tick(actions);
        rmp_serde::from_slice(&messages[0][12..]).expect("agent observation")
    }

    fn inventory_slot(observation: &Observation, item: &str) -> Option<usize> {
        observation
            .self_state
            .as_ref()?
            .inventory
            .iter()
            .enumerate()
            .find(|(_, slot)| slot.item_type.as_deref() == Some(item) && slot.quantity > 0)
            .map(|(index, _)| index)
    }

    let config = load_config("operate_ice_gate_dev");
    let site = config
        .map
        .zones
        .iter()
        .find(|zone| zone.zone_id == 1)
        .unwrap()
        .position;
    let base = config.outpost.position;
    let mut sim = Sim::new(config);
    sim.world().insert_resource(
        LuaModRuntime::new(include_str!("../content/lua_control_thaw.lua")).unwrap(),
    );

    let first = observe(&mut sim, &[]);
    assert_eq!(first.available_actions.can_interact.len(), 2);
    assert!(first.available_actions.can_gather.is_empty());
    assert!(!first.visible_routes[0].traversable);

    let lua_control = first
        .available_actions
        .can_interact
        .iter()
        .find(|offer| offer.interaction_id == 2)
        .expect("episode offers its Lua-only thaw control");
    assert!(lua_control.available);
    let trigger = observe(&mut sim, &[(0, Action::Interact { interaction_id: 2 })]);
    assert_eq!(
        trigger.last_action_outcome.as_ref().unwrap().result,
        "success"
    );
    let after_trigger = observe(&mut sim, &[]);
    assert!(!after_trigger.visible_routes[0].traversable);
    let world = sim.world();
    let mut zones = world.query::<(&ZoneId, &ThawState)>();
    assert!(
        zones
            .iter(world)
            .find_map(|(zone_id, thaw)| (zone_id.0 == 1).then_some(thaw.level))
            .unwrap()
            > 0.24,
        "the Lua-only control warms the shelf without opening the route"
    );

    // A route target remains unreachable until its interaction gate opens.
    observe(&mut sim, &[(0, Action::Move { target: site })]);
    let mut current = observe(&mut sim, &[]);
    assert_eq!(
        current.self_state.as_ref().unwrap().location.zone_id,
        Some(0)
    );
    assert!(!current.visible_routes[0].traversable);

    let interaction_id = current.available_actions.can_interact[0].interaction_id;
    current = observe(&mut sim, &[(0, Action::Interact { interaction_id })]);
    assert!(current.visible_routes[0].traversable);
    assert_eq!(
        current
            .last_action_outcome
            .as_ref()
            .unwrap()
            .action_executed
            .action_type,
        "interact"
    );

    current = observe(&mut sim, &[(0, Action::Move { target: site })]);
    let mut ticks = 0;
    while current.available_actions.can_gather.is_empty() && ticks < 70 {
        current = observe(&mut sim, &[]);
        ticks += 1;
    }
    assert!(
        !current.available_actions.can_gather.is_empty(),
        "site became reachable"
    );
    let gather_id = current.available_actions.can_gather[0].node_id;
    current = observe(
        &mut sim,
        &[(
            0,
            Action::Gather {
                resource_node: gather_id,
            },
        )],
    );
    ticks = 0;
    while inventory_slot(&current, "CryoCrystal").is_none() && ticks < 8 {
        current = observe(&mut sim, &[]);
        ticks += 1;
    }
    let raw_slot = inventory_slot(&current, "CryoCrystal").expect("gather produced CryoCrystal");

    current = observe(&mut sim, &[(0, Action::Move { target: base })]);
    ticks = 0;
    while current.available_actions.can_process.is_empty() && ticks < 70 {
        current = observe(&mut sim, &[]);
        ticks += 1;
    }
    let process = current
        .available_actions
        .can_process
        .iter()
        .find(|station| {
            station
                .processable_inventory_slots
                .contains(&(raw_slot as u32))
        })
        .expect("outpost offers processing for the gathered slot");
    current = observe(
        &mut sim,
        &[(
            0,
            Action::Process {
                input_slot: raw_slot,
                station: process.station_id,
                building_material: false,
                recipe_id: None,
            },
        )],
    );
    ticks = 0;
    while inventory_slot(&current, "FuelRod").is_none() && ticks < 8 {
        current = observe(&mut sim, &[]);
        ticks += 1;
    }
    let fuel_slot = inventory_slot(&current, "FuelRod").expect("processing produced FuelRod");
    let delivery = current
        .available_actions
        .can_deposit
        .iter()
        .find(|target| target.target_type == "outpost")
        .expect("outpost offers a delivery target");
    observe(
        &mut sim,
        &[(
            0,
            Action::Deposit {
                target: delivery.target_id,
                slot: fuel_slot,
            },
        )],
    );
    sim.run(&Script::new(), 180);
    assert_eq!(
        sim.world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score
            .outcome,
        "win"
    );
    let world = sim.world();
    let mut zones = world.query::<(&ZoneId, &ThawState)>();
    assert!(
        zones
            .iter(world)
            .find_map(|(zone_id, thaw)| (zone_id.0 == 1).then_some(thaw.level))
            .unwrap()
            > 0.24,
        "the Lua consequence is part of the playable control example"
    );
}

#[test]
fn resource_interaction_deposits_exact_amount_and_never_charges_a_full_node() {
    use thaw_sim::config::{InteractionConfig, InteractionEffect};

    fn configured(full: bool) -> (Sim, f32) {
        let mut config = load_config("operate_ice_gate_dev");
        config.map.routes[0].interaction_gate = false;
        config.resources[0].zone_id = 0;
        config.map.interactions = vec![InteractionConfig {
            id: 9,
            name: "Top up the crystal node".into(),
            description: "Add two CryoCrystal units.".into(),
            zone_id: 0,
            position: config.outpost.position,
            interaction_range: 10.0,
            cost_item: Some("fuel_rod".into()),
            required_research: Vec::new(),
            effect: InteractionEffect::DepositResource {
                resource_type: "cryo_crystal".into(),
                amount: 2.0,
            },
        }];
        let mut sim = Sim::new(config);
        let world = sim.world();
        let mut nodes = world.query::<(
            &CurrentZone,
            &ResourceNodeType,
            &mut thaw_sim::ecs::components::ResourceQuantity,
        )>();
        let mut initial_stock = 0.0;
        for (zone, kind, mut quantity) in nodes.iter_mut(world) {
            if zone.0.0 == 0 && kind.0 == ResourceType::CryoCrystal {
                quantity.current = if full { quantity.max - 1.0 } else { 4.0 };
                quantity.regen_rate = 0.0;
                initial_stock = quantity.current;
            }
        }
        assert!(initial_stock > 0.0, "configured resource target exists");
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let (_, mut inventory) = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap();
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::FuelRod,
            quantity: 1,
            quality: 1.0,
        });
        (sim, initial_stock)
    }

    let (mut sim, initial_stock) = configured(false);
    let observation = sim.tick(&[(0, Action::Interact { interaction_id: 9 })]);
    let observation: Observation = rmp_serde::from_slice(&observation[0][12..]).unwrap();
    let outcome = observation.last_action_outcome.unwrap();
    assert_eq!(outcome.result, "success", "{:?}", outcome.detail);
    let world = sim.world();
    let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
    let stock = nodes
        .iter(world)
        .find(|(zone, kind, _)| zone.0.0 == 0 && kind.0 == ResourceType::CryoCrystal)
        .unwrap()
        .2
        .current;
    assert!((stock - (initial_stock + 2.0)).abs() < 1e-6);
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    let inventory = &agents.iter(world).find(|(id, _)| id.0 == 0).unwrap().1;
    assert!(
        inventory.slots[0].is_none(),
        "the FuelRod cost was paid once"
    );

    let (mut full, initial_stock) = configured(true);
    let before = full.tick(&[]);
    let before: Observation = rmp_serde::from_slice(&before[0][12..]).unwrap();
    assert!(!before.available_actions.can_interact[0].available);
    assert_eq!(
        before.available_actions.can_interact[0]
            .unavailable_reason
            .as_deref(),
        Some("resource node is full")
    );
    let after = full.tick(&[(0, Action::Interact { interaction_id: 9 })]);
    let after: Observation = rmp_serde::from_slice(&after[0][12..]).unwrap();
    assert_eq!(
        after.last_action_outcome.unwrap().result,
        "failed_precondition"
    );
    let world = full.world();
    let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
    let stock = nodes
        .iter(world)
        .find(|(zone, kind, _)| zone.0.0 == 0 && kind.0 == ResourceType::CryoCrystal)
        .unwrap()
        .2
        .current;
    assert_eq!(stock, initial_stock);
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    let inventory = &agents.iter(world).find(|(id, _)| id.0 == 0).unwrap().1;
    assert_eq!(inventory.slots[0].as_ref().unwrap().quantity, 1);
}

#[test]
fn simultaneous_interactions_resolve_by_scientist_id_not_message_order() {
    fn run(arrival_order: [(u32, Action); 2]) -> (String, String, u32, u32) {
        let mut config = load_config("operate_ice_gate_dev");
        config.agents.count = 2;
        config.map.interactions[0].cost_item = Some("fuel_rod".into());
        let mut sim = Sim::new(config);
        {
            let world = sim.world();
            let mut agents = world.query::<(&AgentId, &mut Inventory)>();
            for (id, mut inventory) in agents.iter_mut(world) {
                inventory.slots[0] = Some(InventorySlot {
                    item_type: ItemType::FuelRod,
                    quantity: 1,
                    quality: 1.0,
                });
                assert!(id.0 < 2);
            }
        }
        sim.tick(&arrival_order);
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &Inventory, &ActionOutcome)>();
        let mut results = vec![(String::new(), 0); 2];
        for (id, inventory, outcome) in agents.iter(world) {
            results[id.0 as usize] = (
                outcome.result.as_str().to_string(),
                inventory.slots[0].as_ref().map_or(0, |item| item.quantity),
            );
        }
        (
            results[0].0.clone(),
            results[1].0.clone(),
            results[0].1,
            results[1].1,
        )
    }

    let action = |id| (id, Action::Interact { interaction_id: 1 });
    let forward = run([action(0), action(1)]);
    let reversed = run([action(1), action(0)]);
    assert_eq!(
        forward,
        ("success".into(), "failed_precondition".into(), 0, 1)
    );
    assert_eq!(reversed, forward);
}

#[test]
fn released_interaction_gate_still_obeys_flood_and_lua_route_closures() {
    let config = load_config("operate_ice_gate_dev");
    let mut state = thaw_sim::ecs::resources::InteractionState::default();
    assert!(!thaw_sim::systems::interactions::route_is_open(
        0,
        true,
        &config,
        Some(&state),
    ));
    state.released_route_gates.insert(0);
    assert!(thaw_sim::systems::interactions::route_is_open(
        0,
        true,
        &config,
        Some(&state),
    ));
    // Flood state and Lua set_route_open(false) both close ordinary route
    // traversal. Releasing the separate authored gate cannot clear that state.
    assert!(!thaw_sim::systems::interactions::route_is_open(
        0,
        false,
        &config,
        Some(&state),
    ));
    assert!(thaw_sim::systems::interactions::route_is_open(
        0,
        true,
        &config,
        Some(&state),
    ));
}

#[test]
fn interaction_episode_advertises_and_enforces_per_scientist_capabilities() {
    let mut config = load_config("operate_ice_gate_dev");
    config.agents.count = 2;
    let mut sim = Sim::new(config);
    let info = sim.control(&thaw_protocol::ControlRequest::Info);
    let info: serde_json::Value = rmp_serde::from_slice(&info).unwrap();
    let required_actions = info[1].as_array().unwrap().last().unwrap();
    assert_eq!(required_actions[0], "interact");

    let legacy = sim.control(&thaw_protocol::ControlRequest::Register {
        agent_id: 0,
        supported_actions: None,
    });
    let legacy: serde_json::Value = rmp_serde::from_slice(&legacy).unwrap();
    assert!(
        legacy[1]
            .as_str()
            .unwrap()
            .contains("supported_actions containing interact")
    );
    assert!(
        sim.world()
            .resource::<net::AgentRegistry>()
            .registered
            .is_empty()
    );

    let supported = sim.control(&thaw_protocol::ControlRequest::Register {
        agent_id: 0,
        supported_actions: Some(vec!["interact".to_string()]),
    });
    let supported: serde_json::Value = rmp_serde::from_slice(&supported).unwrap();
    assert_eq!(supported[0], "ok");

    let mixed = sim.control(&thaw_protocol::ControlRequest::Register {
        agent_id: 1,
        supported_actions: Some(vec!["move".to_string()]),
    });
    let mixed: serde_json::Value = rmp_serde::from_slice(&mixed).unwrap();
    assert!(
        mixed[1]
            .as_str()
            .unwrap()
            .contains("supported_actions containing interact")
    );
    assert_eq!(
        sim.world().resource::<net::AgentRegistry>().registered,
        std::collections::HashSet::from([0_u32])
    );
}

#[test]
fn delivery_mission_has_a_legal_gather_process_deposit_witness() {
    fn win_from_initial_episode(name: &str) {
        let config = load_config(name);
        let horizon = config.max_ticks.expect("scenario has a deadline");
        let threshold_event = name == "pollution_threshold_event_dev";
        let mut sim = Sim::new(config);
        let node = {
            let world = sim.world();
            let mut nodes = world.query::<(&ResourceNodeId, &ResourceNodeType)>();
            nodes
                .iter(world)
                .find(|(_, kind)| kind.0 == ResourceType::CryoCrystal)
                .map(|(id, _)| u64::from(id.0))
                .expect("mission starts with CryoCrystal at the outpost")
        };
        let fuel_agent = u32::from(threshold_event);
        let mut script = Script::from([
            (
                1,
                vec![(
                    fuel_agent,
                    Action::Gather {
                        resource_node: node,
                    },
                )],
            ),
            (
                4,
                vec![(
                    fuel_agent,
                    Action::Process {
                        input_slot: 0,
                        station: 0,
                        building_material: false,
                        recipe_id: None,
                    },
                )],
            ),
            (
                7,
                vec![(fuel_agent, Action::Deposit { target: 0, slot: 1 })],
            ),
        ]);
        if threshold_event {
            let geothermal = {
                let world = sim.world();
                let mut nodes = world.query::<(&ResourceNodeId, &ResourceNodeType)>();
                nodes
                    .iter(world)
                    .find(|(_, kind)| kind.0 == ResourceType::GeothermalOre)
                    .map(|(id, _)| u64::from(id.0))
                    .expect("threshold example starts with geothermal ore")
            };
            script.entry(1).or_default().push((
                0,
                Action::Gather {
                    resource_node: geothermal,
                },
            ));
            script.insert(
                8,
                vec![(
                    0,
                    Action::Gather {
                        resource_node: geothermal,
                    },
                )],
            );
        }
        let trace = sim.run(&script, horizon);
        let expected_actions = if threshold_event {
            vec![(0, 1), (1, 1), (1, 4), (1, 7), (0, 8)]
        } else {
            vec![(0, 1), (0, 4), (0, 7)]
        };
        for (agent_id, action_tick) in expected_actions {
            let row = trace.iter().find(|row| row.0 == action_tick).unwrap();
            let message = row
                .2
                .iter()
                .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == agent_id)
                .unwrap();
            let observation: Observation = rmp_serde::from_slice(&message[12..]).unwrap();
            let outcome = observation.last_action_outcome.unwrap();
            assert_ne!(
                outcome.result.as_str(),
                "failed_precondition",
                "tick {action_tick}"
            );
            assert_ne!(outcome.result.as_str(), "invalid", "tick {action_tick}");
        }
        let score = &sim
            .world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score;
        assert_eq!(score.outcome, "win");
        assert!(
            score
                .scenario_results
                .as_ref()
                .unwrap()
                .iter()
                .all(|result| result.met)
        );
        if threshold_event {
            assert!(
                sim.world()
                    .resource::<DisasterTracker>()
                    .fired
                    .contains_key(&1)
            );
        }
    }

    for name in [
        "deliver_goods_dev",
        "alternate_scenario_goals_dev",
        "cache_shelf_life_dev",
        "processing_pollution_dev",
        "pollution_cleanup_event_dev",
        "pollution_threshold_event_dev",
    ] {
        win_from_initial_episode(name);
    }
}

#[test]
fn alternate_scenario_goals_win_through_either_delivery_or_construction() {
    let mut config = load_config("alternate_scenario_goals_dev");
    config.max_ticks = Some(2);
    let mut sim = Sim::new(config.clone());
    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let (_, mut inventory) = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap();
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::FuelRod,
            quantity: 1,
            quality: 1.0,
        });
    }

    let trace = sim.run(
        &Script::from([(1, vec![(0, Action::Deposit { target: 0, slot: 0 })])]),
        2,
    );
    let observation: Observation = rmp_serde::from_slice(&trace[0].2[0][12..]).unwrap();
    assert_eq!(
        observation.scenario_item_progress.as_ref().unwrap()[0].delivered,
        1
    );
    assert!(!observation.scenario_structure_progress.as_ref().unwrap()[0].built);
    let score = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win");
    assert!(score.scenario_results.as_ref().unwrap()[0].met);

    let mut neither = Sim::new(config);
    neither.run(&Script::new(), 2);
    let score = &neither
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "partial");
    assert!(!score.scenario_results.as_ref().unwrap()[0].met);
}

#[test]
fn alternate_scenario_goals_can_win_through_a_research_choice() {
    let mut config = load_config("alternate_scenario_goals_dev");
    config.max_ticks = Some(10);
    let GameMode::Scenario(scenario) = &mut config.game_mode else {
        panic!("example episode must be a scenario");
    };
    scenario.success_criteria[0] = ScenarioCriterion::AnyOf {
        criteria: vec![
            ScenarioCriterion::CompleteResearch {
                node_ids: vec!["thermal_focus".to_string()],
            },
            ScenarioCriterion::CompleteResearch {
                node_ids: vec!["power_focus".to_string()],
            },
        ],
    };
    let mut sim = Sim::new(config);
    let node = {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeId, &ResourceNodeType)>();
        nodes
            .iter(world)
            .find(|(_, kind)| kind.0 == ResourceType::CryoCrystal)
            .map(|(id, _)| u64::from(id.0))
            .expect("research mission starts with CryoCrystal at the outpost")
    };
    let script = Script::from([
        (
            1,
            vec![(
                0,
                Action::Gather {
                    resource_node: node,
                },
            )],
        ),
        (
            4,
            vec![(
                0,
                Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                    recipe_id: None,
                },
            )],
        ),
        (7, vec![(0, Action::Deposit { target: 0, slot: 1 })]),
    ]);
    let trace = sim.run(&script, 10);
    for action_tick in [1, 4, 7] {
        let row = trace.iter().find(|row| row.0 == action_tick).unwrap();
        let message = row
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let observation: Observation = rmp_serde::from_slice(&message[12..]).unwrap();
        let result = observation.last_action_outcome.unwrap().result;
        assert_ne!(result, "failed_precondition", "tick {action_tick}");
        assert_ne!(result, "invalid", "tick {action_tick}");
    }
    assert!(
        sim.world()
            .resource::<TechState>()
            .unlocked
            .contains("power_focus")
    );
    let score = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win");
    assert_eq!(score.scenario_results.as_ref().unwrap().len(), 1);
    assert!(score.scenario_results.as_ref().unwrap()[0].met);
}

#[test]
fn outpost_cold_snap_slows_only_scheduled_recovery_and_restores_cleanly() {
    let mut config = load_config("deliver_goods_dev");
    config.agents.initial_energy = 10.0;
    config.agents.energy_regen_rate = 4.0;
    config.weather = Some(thaw_sim::config::WeatherConfig {
        events: vec![thaw_sim::config::WeatherEventConfig {
            start_tick: 2,
            end_tick: 4,
            zone_id: None,
            route_ids: vec![],
            energy_regen_multiplier: Some(0.25),
            resource_regrowth_multiplier: None,
            thaw_delta_per_tick: None,
            comm_range_multiplier: None,
            travel_speed_multiplier: None,
            energy_drain_per_tick: None,
            pollution_delta_per_tick: None,
        }],
    });

    let mut sim = Sim::new(config.clone());
    let normal = sim.tick(&[]);
    let normal: Observation = rmp_serde::from_slice(&normal[0][12..]).unwrap();
    assert_eq!(normal.self_state.as_ref().unwrap().energy, 14.0);
    let normal_json = serde_json::to_value(&normal).unwrap();
    assert!(
        !normal_json["visible_zones"][0]
            .as_object()
            .unwrap()
            .contains_key("weather_active")
    );
    assert!(
        normal
            .visible_zones
            .iter()
            .all(|zone| zone.weather_active.is_none())
    );

    let active = sim.tick(&[]);
    let active: Observation = rmp_serde::from_slice(&active[0][12..]).unwrap();
    assert_eq!(active.self_state.as_ref().unwrap().energy, 15.0);
    assert_eq!(
        active
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == config.outpost.zone_id)
            .unwrap()
            .weather_active,
        Some(true)
    );
    assert!(
        active
            .visible_zones
            .iter()
            .filter(|zone| zone.zone_id != config.outpost.zone_id)
            .all(|zone| zone.weather_active.is_none())
    );

    let saved = save_world(sim.world()).unwrap();
    let expected = sim.run(&Script::new(), 4);
    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);

    let final_observation: Observation =
        rmp_serde::from_slice(&expected.last().unwrap().2[0][12..]).unwrap();
    assert_eq!(final_observation.self_state.as_ref().unwrap().energy, 20.0);
    assert!(
        final_observation
            .visible_zones
            .iter()
            .all(|zone| zone.weather_active.is_none())
    );

    config.agents.spawn_zone = 2;
    config.agents.perception_range = 1.0;
    let mut out_of_sight = Sim::new(config);
    out_of_sight.tick(&[]);
    let active = out_of_sight.tick(&[]);
    let active: Observation = rmp_serde::from_slice(&active[0][12..]).unwrap();
    assert!(active.visible_zones.iter().all(|zone| zone.zone_id != 0));
}

#[test]
fn local_weather_changes_thaw_and_opens_a_resource_after_restore() {
    let mut config = load_config("exploration_reveals_crystal_dev");
    config.disasters.clear();
    config.agents.spawn_zone = 1;
    config.thaw.thaw_rate = 0.0;
    config.thaw.acceleration = 0.0;
    config.thaw.thaw_centers.clear();
    config.weather = Some(thaw_sim::config::WeatherConfig {
        events: vec![thaw_sim::config::WeatherEventConfig {
            start_tick: 1,
            end_tick: 3,
            zone_id: Some(1),
            route_ids: vec![],
            energy_regen_multiplier: None,
            resource_regrowth_multiplier: None,
            thaw_delta_per_tick: Some(0.25),
            comm_range_multiplier: None,
            travel_speed_multiplier: None,
            energy_drain_per_tick: None,
            pollution_delta_per_tick: None,
        }],
    });

    let mut sim = Sim::new(config.clone());
    sim.world().resource_mut::<ZmqSockets>().use_json = true;
    let first = sim.tick(&[]);
    let first: Observation = serde_json::from_slice(&first[0][12..]).unwrap();
    let ridge = first
        .visible_zones
        .iter()
        .find(|zone| zone.zone_id == 1)
        .unwrap();
    assert_eq!(ridge.thaw_level, 0.25);
    assert_eq!(ridge.weather_active, Some(true));
    assert!(
        !first
            .visible_resources
            .iter()
            .any(|resource| resource.accessible)
    );

    let saved = save_world(sim.world()).unwrap();
    let expected = sim.run(&Script::new(), 3);
    let mut restored = Sim::new(config);
    restored.world().resource_mut::<ZmqSockets>().use_json = true;
    load_world(restored.world(), &saved).unwrap();
    let replayed = restored.run(&Script::new(), 3);
    assert_eq!(
        expected
            .iter()
            .map(|(_, state, _)| state)
            .collect::<Vec<_>>(),
        replayed
            .iter()
            .map(|(_, state, _)| state)
            .collect::<Vec<_>>()
    );
    for ((expected_tick, _, expected_messages), (replayed_tick, _, replayed_messages)) in
        expected.iter().zip(&replayed)
    {
        assert_eq!(expected_tick, replayed_tick);
        let expected_observation: serde_json::Value =
            serde_json::from_slice(&expected_messages[0][12..]).unwrap();
        let replayed_observation: serde_json::Value =
            serde_json::from_slice(&replayed_messages[0][12..]).unwrap();
        assert_eq!(
            expected_observation["visible_zones"],
            replayed_observation["visible_zones"]
        );
        assert_eq!(
            expected_observation["visible_resources"],
            replayed_observation["visible_resources"]
        );
    }

    let final_observation: Observation =
        serde_json::from_slice(&expected.last().unwrap().2[0][12..]).unwrap();
    let ridge = final_observation
        .visible_zones
        .iter()
        .find(|zone| zone.zone_id == 1)
        .unwrap();
    assert_eq!(ridge.thaw_level, 0.5);
    assert_eq!(ridge.weather_active, None);
    assert!(
        final_observation
            .visible_resources
            .iter()
            .any(|resource| resource.accessible)
    );

    let mut cold_config = load_config("exploration_reveals_crystal_dev");
    cold_config.disasters.clear();
    cold_config.agents.spawn_zone = 1;
    cold_config.thaw.thaw_rate = 0.0;
    cold_config.thaw.acceleration = 0.0;
    cold_config.thaw.thaw_centers.clear();
    cold_config.map.zones[1].initial_thaw_level = 0.1;
    cold_config.resources[0].requires_thaw_level = 0.05;
    cold_config.weather = Some(thaw_sim::config::WeatherConfig {
        events: vec![thaw_sim::config::WeatherEventConfig {
            start_tick: 1,
            end_tick: 2,
            zone_id: Some(1),
            route_ids: vec![],
            energy_regen_multiplier: None,
            resource_regrowth_multiplier: None,
            thaw_delta_per_tick: Some(-0.2),
            comm_range_multiplier: None,
            travel_speed_multiplier: None,
            energy_drain_per_tick: None,
            pollution_delta_per_tick: None,
        }],
    });
    let mut cold = Sim::new(cold_config);
    cold.world().resource_mut::<ZmqSockets>().use_json = true;
    cold.tick(&[]);
    let frozen = cold.tick(&[]);
    let frozen: Observation = serde_json::from_slice(&frozen[0][12..]).unwrap();
    let ridge = frozen
        .visible_zones
        .iter()
        .find(|zone| zone.zone_id == 1)
        .unwrap();
    assert_eq!(ridge.thaw_level, 0.0);
    assert_eq!(ridge.terrain, "frozen");
    assert!(
        !frozen
            .visible_resources
            .iter()
            .any(|resource| resource.accessible)
    );
}

#[test]
fn cold_snap_slows_only_configured_resource_regrowth_and_restores_cleanly() {
    let mut config = load_config("cold_snap_dev");
    config
        .weather
        .as_mut()
        .unwrap()
        .events
        .retain(|snap| snap.zone_id.is_some());
    assert!(
        config
            .weather
            .as_ref()
            .unwrap()
            .weather_active_in_zone(2, 1, 0)
    );
    let mut sim = Sim::new(config.clone());
    sim.world().resource_mut::<ZmqSockets>().use_json = true;
    {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeType, &mut ResourceQuantity)>();
        for (kind, mut quantity) in nodes.iter_mut(world) {
            quantity.current = 10.0;
            if kind.0 == ResourceType::XenofloraSample {
                assert_eq!(quantity.weather_regrowth_multiplier, Some(0.2));
            } else {
                assert_eq!(quantity.weather_regrowth_multiplier, None);
            }
        }
    }

    let before_snap = sim.tick(&[]);
    let before_snap: Observation = serde_json::from_slice(&before_snap[0][12..]).unwrap();
    let before_rates: BTreeMap<_, _> = before_snap
        .visible_resources
        .iter()
        .map(|resource| {
            (
                resource.resource_type.as_str(),
                resource.regen_rate.unwrap(),
            )
        })
        .collect();
    assert_eq!(before_rates["XenofloraSample"], 0.1);
    assert_eq!(before_rates["CryoCrystal"], 0.1);

    let during_snap = sim.tick(&[]);
    let during_snap: Observation = serde_json::from_slice(&during_snap[0][12..]).unwrap();
    assert_eq!(
        during_snap
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == config.outpost.zone_id)
            .unwrap()
            .weather_active,
        None
    );
    assert_eq!(during_snap.self_state.as_ref().unwrap().energy, 12.0);
    assert_eq!(
        during_snap
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == 1)
            .unwrap()
            .weather_active,
        Some(true)
    );
    assert_eq!(
        during_snap
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == 1)
            .unwrap()
            .weather_energy_drain_per_tick,
        Some(0.5)
    );
    assert_eq!(
        during_snap
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == config.outpost.zone_id)
            .unwrap()
            .weather_energy_drain_per_tick,
        None
    );
    let during_rates: BTreeMap<_, _> = during_snap
        .visible_resources
        .iter()
        .map(|resource| {
            (
                resource.resource_type.as_str(),
                resource.regen_rate.unwrap(),
            )
        })
        .collect();
    assert!((during_rates["XenofloraSample"] - 0.01).abs() < 1e-6);
    assert_eq!(during_rates["CryoCrystal"], 0.1);

    let saved = save_world(sim.world()).unwrap();
    let expected = sim.run(&Script::new(), 4);
    let mut restored = Sim::new(config.clone());
    restored.world().resource_mut::<ZmqSockets>().use_json = true;
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);

    let mut hidden_config = config;
    hidden_config.agents.spawn_zone = 2;
    hidden_config.agents.perception_range = 1.0;
    let mut hidden = Sim::new(hidden_config);
    hidden.world().resource_mut::<ZmqSockets>().use_json = true;
    let hidden_trace = hidden.run(&Script::new(), 2);
    let hidden_observation: Observation =
        serde_json::from_slice(&hidden_trace[1].2[0][12..]).unwrap();
    assert!(
        hidden_observation
            .visible_zones
            .iter()
            .all(|zone| zone.zone_id != 0 && zone.zone_id != 1)
    );
    assert!(
        hidden_observation
            .visible_zones
            .iter()
            .all(|zone| { zone.weather_energy_drain_per_tick.is_none() })
    );
    assert!(hidden_observation.visible_resources.is_empty());
}

#[test]
fn scheduled_rain_cleans_pollution_and_the_mission_wins_from_offered_actions() {
    fn observations(messages: &[Vec<u8>]) -> BTreeMap<u32, Observation> {
        messages
            .iter()
            .map(|message| {
                (
                    u32::from_le_bytes(message[..4].try_into().unwrap()),
                    rmp_serde::from_slice(&message[12..]).unwrap(),
                )
            })
            .collect()
    }

    let config = load_config("weather_cleaned_ecology_dev");
    let mut sim = Sim::new(config.clone());
    let (ore, cryo) = {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
        let ids: Vec<_> = nodes
            .iter(world)
            .filter(|(_, zone, _)| zone.0.0 == 0)
            .map(|(id, _, kind)| (kind.0.clone(), u64::from(id.0)))
            .collect();
        (
            ids.iter()
                .find(|(kind, _)| *kind == ResourceType::GeothermalOre)
                .unwrap()
                .1,
            ids.iter()
                .find(|(kind, _)| *kind == ResourceType::CryoCrystal)
                .unwrap()
                .1,
        )
    };

    let initial = sim.run(&Script::new(), 1);
    let offered = observations(&initial.last().unwrap().2);
    for (agent, node) in [(0, ore), (1, cryo)] {
        assert!(
            offered[&agent]
                .available_actions
                .can_gather
                .iter()
                .any(|target| { target.node_id == node })
        );
    }

    let gathered = sim.run(
        &Script::from([(
            2,
            vec![
                (0, Action::Gather { resource_node: ore }),
                (
                    1,
                    Action::Gather {
                        resource_node: cryo,
                    },
                ),
            ],
        )]),
        4,
    );
    let pollution = observations(&gathered.last().unwrap().2)[&0]
        .scenario_pollution_progress
        .as_ref()
        .unwrap()[0]
        .current_level;
    assert!(
        (pollution - 0.5).abs() < 1e-6,
        "pollution before rain: {pollution}"
    );
    let saved = save_world(sim.world()).unwrap();

    assert!(
        observations(&gathered.last().unwrap().2)[&1]
            .available_actions
            .can_process
            .iter()
            .any(|target| target.processable_inventory_slots.contains(&0))
    );

    let processing = sim.run(
        &Script::from([(
            5,
            vec![(
                1,
                Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                    recipe_id: None,
                },
            )],
        )]),
        7,
    );
    let pollution_during_rain = observations(&processing.last().unwrap().2)[&0]
        .scenario_pollution_progress
        .as_ref()
        .unwrap()[0]
        .current_level;
    assert!(
        (pollution_during_rain - 0.2).abs() < 1e-6,
        "rain removes pollution after ordinary decay/spread on active ticks five through seven: {pollution_during_rain}"
    );
    let after_processing = observations(&processing.last().unwrap().2);
    let deposit_offer = after_processing[&1]
        .available_actions
        .can_deposit
        .iter()
        .find(|target| target.target_id == 0 && target.accepts.iter().any(|item| item == "FuelRod"))
        .expect("the outpost offers delivery of the FuelRod");
    let fuel_slot = usize::try_from(
        *deposit_offer
            .depositable_inventory_slots
            .first()
            .expect("the delivered FuelRod has an offered inventory slot"),
    )
    .expect("the offered inventory slot fits this host");

    let delivery = Script::from([(
        8,
        vec![(
            1,
            Action::Deposit {
                target: 0,
                slot: fuel_slot,
            },
        )],
    )]);
    let expected = sim.run(&delivery, 30);
    let final_observations = observations(&expected.last().unwrap().2);
    let pollution_after_rain = final_observations[&0]
        .scenario_pollution_progress
        .as_ref()
        .unwrap()[0]
        .current_level;
    assert!(
        pollution_after_rain <= 0.25,
        "pollution after rain: {pollution_after_rain}"
    );
    let score = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win");
    assert!(
        score
            .scenario_results
            .as_ref()
            .unwrap()
            .iter()
            .all(|result| result.met)
    );

    let mut restored = Sim::new(config);
    load_world(restored.world(), &saved).unwrap();
    let restored_processing = restored.run(
        &Script::from([(
            5,
            vec![(
                1,
                Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                    recipe_id: None,
                },
            )],
        )]),
        7,
    );
    assert_eq!(restored_processing, processing);
    assert_eq!(restored.run(&delivery, 30), expected);
}

#[test]
fn scheduled_weather_adds_pollution_on_active_ticks() {
    let mut config = load_config("weather_cleaned_ecology_dev");
    config.weather.as_mut().unwrap().events[0].pollution_delta_per_tick = Some(0.1);

    let mut sim = Sim::new(config);
    sim.world()
        .resource_mut::<ExtractionPollution>()
        .change(0, 0.5);

    sim.run(&Script::new(), 4);
    assert_eq!(sim.world().resource::<ExtractionPollution>().level(0), 0.5);

    sim.run(&Script::new(), 7);
    let pollution = sim.world().resource::<ExtractionPollution>().level(0);
    assert!(
        (pollution - 0.8).abs() < 1e-6,
        "three active weather ticks should add 0.3 pollution, got {pollution}"
    );
}

#[test]
fn build_and_repair_commands_complete_once_until_redispatched() {
    let mut config = load_config("build_relay_dev");
    config.game_mode = GameMode::Endurance;
    config.max_ticks = Some(30);
    config.params.build_duration_comm_relay = 2;
    config.params.repair_duration = 2;
    let site = Position2D { x: 70.0, y: 0.0 };
    let mut sim = Sim::new(config);
    {
        let world = sim.world();
        let mut agents = world.query::<(
            &AgentId,
            &mut Position,
            &mut CurrentZone,
            &mut AgentLocation,
            &mut Inventory,
        )>();
        let (_, mut position, mut zone, mut location, mut inventory) =
            agents.iter_mut(world).find(|(id, ..)| id.0 == 0).unwrap();
        position.0 = site;
        zone.0 = ZoneId(1);
        *location = AgentLocation::InZone(ZoneId(1));
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::BuildingMaterial,
            quantity: 4,
            quality: 1.0,
        });
    }
    sim.tick(&[(
        0,
        Action::Build {
            structure_type: StructureType::CommRelay,
            position: site,
        },
    )]);
    let until = sim.tick_now() + 6;
    sim.run(&Script::new(), until);
    let relay_id = {
        let world = sim.world();
        let mut structures = world.query::<(&StructureId, &mut Structure)>();
        let mut relays = structures
            .iter_mut(world)
            .filter(|(_, structure)| structure.structure_type == StructureType::CommRelay);
        let (id, mut relay) = relays.next().expect("build creates a relay");
        let id = id.0;
        relay.health = relay.max_health * 0.25;
        assert!(
            relays.next().is_none(),
            "one command built more than one relay"
        );
        id
    };
    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &ActionBuffer, &Inventory, &ActionOutcome)>();
        let (_, action, inventory, outcome) =
            agents.iter(world).find(|(id, ..)| id.0 == 0).unwrap();
        assert!(matches!(action.0, Action::Noop), "completed build re-fired");
        assert!(
            matches!(outcome.result, ActionResult::Success),
            "build success was overwritten"
        );
        assert_eq!(outcome.action_executed.action_type, "build");
        assert_eq!(inventory.slots[0].as_ref().unwrap().quantity, 3);
    }
    sim.tick(&[(
        0,
        Action::Repair {
            target: u64::from(relay_id),
        },
    )]);
    let until = sim.tick_now() + 8;
    sim.run(&Script::new(), until);
    {
        let world = sim.world();
        let mut structures = world.query::<(&StructureId, &Structure)>();
        let (_, relay) = structures
            .iter(world)
            .find(|(id, _)| id.0 == relay_id)
            .unwrap();
        assert!(
            (relay.health / relay.max_health - 0.5).abs() < 0.001,
            "one repair command must restore 25% exactly once: {}/{}",
            relay.health,
            relay.max_health
        );
        let mut agents = world.query::<(&AgentId, &ActionBuffer, &Inventory, &ActionOutcome)>();
        let (_, action, inventory, outcome) =
            agents.iter(world).find(|(id, ..)| id.0 == 0).unwrap();
        assert!(
            matches!(action.0, Action::Noop),
            "completed repair re-fired"
        );
        assert_eq!(inventory.slots[0].as_ref().unwrap().quantity, 2);
        assert!(
            matches!(outcome.result, ActionResult::Success),
            "repair success was overwritten"
        );
        assert_eq!(outcome.action_executed.action_type, "repair");
    }
    sim.tick(&[(
        0,
        Action::Repair {
            target: u64::from(relay_id),
        },
    )]);
    let until = sim.tick_now() + 5;
    sim.run(&Script::new(), until);
    let world = sim.world();
    let mut structures = world.query::<(&StructureId, &Structure)>();
    let (_, relay) = structures
        .iter(world)
        .find(|(id, _)| id.0 == relay_id)
        .unwrap();
    assert!(
        (relay.health / relay.max_health - 0.75).abs() < 0.001,
        "a new repair command must still start another repair"
    );
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    let (_, inventory) = agents.iter(world).find(|(id, _)| id.0 == 0).unwrap();
    assert_eq!(inventory.slots[0].as_ref().unwrap().quantity, 1);
}

#[test]
fn building_a_required_structure_updates_progress_and_restores() {
    fn observations(messages: Vec<Vec<u8>>) -> BTreeMap<u32, Observation> {
        messages
            .into_iter()
            .map(|bytes| {
                let id = u32::from_le_bytes(bytes[..4].try_into().unwrap());
                let observation = rmp_serde::from_slice(&bytes[12..]).unwrap();
                (id, observation)
            })
            .collect()
    }

    let mut config = load_config("build_relay_dev");
    config.max_ticks = Some(8);
    config.params.build_duration_comm_relay = 3;
    let GameMode::Scenario(scenario) = &mut config.game_mode else {
        panic!("example episode must be a scenario");
    };
    let required_relay = scenario.success_criteria.pop().unwrap();
    scenario.success_criteria.push(ScenarioCriterion::AnyOf {
        criteria: vec![
            required_relay,
            ScenarioCriterion::DeliverItemQuantity {
                item: ItemType::FuelRod,
                quantity: 1,
            },
        ],
    });
    let structure = StructureType::CommRelay;
    let zone_id = 1;
    let structure_position = thaw_sim::config::Position2D { x: 70.0, y: 0.0 };

    let mut original = Sim::new(config.clone());
    {
        let world = original.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let mut inventory = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap().1;
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::BuildingMaterial,
            quantity: 1,
            quality: 1.0,
        });
    }

    let move_to_site = Script::from([(
        1,
        vec![(
            0,
            Action::Move {
                target: structure_position,
            },
        )],
    )]);
    let first_tick = original.run(&move_to_site, 1);
    assert_eq!(
        observations(first_tick[0].2.clone())[&0].scenario_structure_progress,
        Some(vec![thaw_sim::net::protocol::ScenarioStructureProgress {
            structure,
            zone_id,
            built: false,
        }])
    );

    let build = Script::from([(
        2,
        vec![(
            0,
            Action::Build {
                structure_type: structure,
                position: structure_position,
            },
        )],
    )]);
    let started = original.run(&build, 2);
    assert!(
        !observations(started[0].2.clone())[&0]
            .scenario_structure_progress
            .as_ref()
            .unwrap()[0]
            .built,
        "the goal remains incomplete while construction is underway"
    );

    let snapshot = save_world(original.world()).unwrap();
    let expected = original.run(&Script::new(), 8);
    let after_build = observations(expected.last().unwrap().2.clone());
    assert!(
        after_build[&0]
            .scenario_structure_progress
            .as_ref()
            .unwrap()[0]
            .built
    );
    let success = &original
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(success.outcome, "win");
    assert!(success.scenario_results.as_ref().unwrap()[0].met);

    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 8), expected);

    let mut failure = Sim::new(config);
    let failed = failure.run(&Script::new(), 8);
    assert!(
        !observations(failed.last().unwrap().2.clone())[&0]
            .scenario_structure_progress
            .as_ref()
            .unwrap()[0]
            .built
    );
    let failure_score = &failure
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(failure_score.outcome, "partial");
    assert!(!failure_score.scenario_results.as_ref().unwrap()[0].met);
}

#[test]
fn structure_condition_goal_covers_fauna_damage_repair_failure_and_restore() {
    fn observation(messages: Vec<Vec<u8>>, agent_id: u32) -> Observation {
        let bytes = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == agent_id)
            .expect("agent observation");
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    }

    fn prepare(config: &EpisodeConfig) -> Sim {
        let mut sim = Sim::new(config.clone());
        let world = sim.world();
        world.spawn(thaw_sim::ecs::bundles::StructureBundle {
            structure_id: StructureId(88),
            position: Position(thaw_sim::config::Position2D { x: 75.0, y: 0.0 }),
            current_zone: CurrentZone(ZoneId(1)),
            structure: Structure {
                structure_type: StructureType::CommRelay,
                health: 25.0,
                max_health: 25.0,
                operational: true,
            },
        });
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .unwrap()
            .1
            .slots[0] = Some(InventorySlot {
            item_type: ItemType::BuildingMaterial,
            quantity: 1,
            quality: 1.0,
        });
        sim
    }

    fn set_agent_at_relay(world: &mut World) {
        let mut agents = world.query::<(
            &AgentId,
            &mut Position,
            &mut CurrentZone,
            &mut AgentLocation,
        )>();
        let (_, mut position, mut zone, mut location) =
            agents.iter_mut(world).find(|(id, ..)| id.0 == 0).unwrap();
        position.0 = thaw_sim::config::Position2D { x: 75.0, y: 0.0 };
        zone.0 = ZoneId(1);
        *location = AgentLocation::InZone(ZoneId(1));
    }

    let mut config = load_config("structure_repair_dev");
    config.max_ticks = Some(8);
    config.params.repair_duration = 2;
    config.fauna.schedule[0].at_tick = 1;
    let GameMode::Scenario(scenario) = &mut config.game_mode else {
        panic!("repair example must be a scenario");
    };
    let condition_goal = scenario
        .success_criteria
        .iter_mut()
        .find(|criterion| matches!(criterion, ScenarioCriterion::MaintainStructureHealth { .. }))
        .expect("health objective");
    let ScenarioCriterion::MaintainStructureHealth {
        min_health_fraction,
        ..
    } = condition_goal
    else {
        unreachable!();
    };
    *min_health_fraction = 1.0;

    let mut original = prepare(&config);
    original.tick(&[]);
    let after_contact = original.tick(&[]);
    let payload = after_contact
        .iter()
        .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
        .expect("agent observation");
    let encoded: serde_json::Value = rmp_serde::from_slice(&payload[12..]).unwrap();
    assert!(encoded.get("scenario_structure_health_progress").is_some());
    let progress = observation(after_contact, 0)
        .scenario_structure_health_progress
        .unwrap();
    assert_eq!(progress[0].structure, StructureType::CommRelay);
    assert_eq!(progress[0].zone_id, 1);
    assert!(progress[0].present);
    assert!(
        progress[0].health_fraction < 1.0,
        "scheduled fauna damaged the relay"
    );
    assert_eq!(progress[0].required_fraction, 1.0);

    let world = original.world();
    let mut fauna = world.query::<(Entity, &FaunaId)>();
    let fauna_entity = fauna.iter(world).next().expect("scheduled stalker").0;
    world.despawn(fauna_entity);
    set_agent_at_relay(world);
    let repair_offer = observation(original.tick(&[]), 0);
    assert_eq!(
        repair_offer.available_actions.can_repair[0].structure_id,
        88
    );
    let started = original.tick(&[(0, Action::Repair { target: 88 })]);
    let repairing = observation(started, 0);
    assert_eq!(repairing.last_action_outcome.unwrap().result, "pending");
    let snapshot = save_world(original.world()).unwrap();
    let expected = original.run(&Script::new(), 8);
    let success = &original
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(success.outcome, "win");
    assert!(success.scenario_results.as_ref().unwrap()[1].met);

    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 8), expected);

    let mut unrepaired = prepare(&config);
    unrepaired.run(&Script::new(), 8);
    let failure = &unrepaired
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(failure.outcome, "partial");
    assert!(!failure.scenario_results.as_ref().unwrap()[1].met);
}

fn build_relay_from_initial_episode(name: &str) -> (Sim, u64) {
    let config = load_config(name);
    let horizon = config.max_ticks.expect("mission has a deadline");
    let mut sim = Sim::new(config);
    let cryo = {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeId, &ResourceNodeType)>();
        nodes
            .iter(world)
            .find(|(_, kind)| kind.0 == ResourceType::CryoCrystal)
            .map(|(id, _)| u64::from(id.0))
            .expect("mission starts with CryoCrystal at the outpost")
    };
    let site = thaw_sim::config::Position2D { x: 75.0, y: 0.0 };
    let setup = Script::from([
        (
            1,
            vec![(
                0,
                Action::Gather {
                    resource_node: cryo,
                },
            )],
        ),
        (
            4,
            vec![(
                0,
                Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: true,
                    recipe_id: None,
                },
            )],
        ),
        (7, vec![(0, Action::Move { target: site })]),
        (
            9,
            vec![(
                0,
                Action::Build {
                    structure_type: StructureType::CommRelay,
                    position: site,
                },
            )],
        ),
    ]);
    let trace = sim.run(&setup, 40);
    for action_tick in [1, 4, 7, 9] {
        let row = trace.iter().find(|row| row.0 == action_tick).unwrap();
        let message = row
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let observation: Observation = rmp_serde::from_slice(&message[12..]).unwrap();
        let outcome = observation.last_action_outcome.unwrap();
        assert_ne!(
            outcome.result.as_str(),
            "failed_precondition",
            "tick {action_tick}"
        );
        assert_ne!(outcome.result.as_str(), "invalid", "tick {action_tick}");
    }
    (sim, horizon)
}

#[test]
fn construction_missions_have_a_legal_gather_process_move_build_witness() {
    for name in [
        "build_relay_dev",
        "relay_boom_dev",
        "alternate_scenario_goals_dev",
    ] {
        let (mut sim, horizon) = build_relay_from_initial_episode(name);
        sim.run(&Script::new(), horizon);
        let score = &sim
            .world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score;
        assert_eq!(score.outcome, "win", "{name}");
        assert!(
            score
                .scenario_results
                .as_ref()
                .unwrap()
                .iter()
                .all(|result| result.met),
            "{name}"
        );
        if name == "relay_boom_dev" {
            assert!(
                sim.world()
                    .resource::<DisasterTracker>()
                    .fired
                    .contains_key(&12)
            );
        }
    }
}

#[test]
fn repair_mission_can_be_completed_from_its_initial_world() {
    fn observation(messages: Vec<Vec<u8>>) -> Observation {
        let message = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .expect("scientist observation");
        rmp_serde::from_slice(&message[12..]).unwrap()
    }

    let (mut sim, horizon) = build_relay_from_initial_episode("structure_repair_dev");

    let mut repairs = 0;
    while sim.world().resource::<SimClock>().tick < horizon {
        let observed = observation(sim.tick(&[]));
        let Some(repair) = observed.available_actions.can_repair.first() else {
            continue;
        };
        let started = observation(sim.tick(&[(
            0,
            Action::Repair {
                target: u64::from(repair.structure_id),
            },
        )]));
        let result = started.last_action_outcome.unwrap().result;
        assert!(
            result == "started" || result == "pending" || result == "success",
            "repair offer at tick {} returned {result}",
            sim.world().resource::<SimClock>().tick
        );
        repairs += 1;
    }

    assert!(
        repairs > 0,
        "the configured stalker must create a repair need"
    );
    let score = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win");
    assert!(
        score
            .scenario_results
            .as_ref()
            .unwrap()
            .iter()
            .all(|result| result.met)
    );
}

#[test]
fn quake_repair_mission_is_solvable_and_resumes_after_the_quake() {
    fn observation(messages: Vec<Vec<u8>>) -> Observation {
        let message = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .expect("scientist observation");
        rmp_serde::from_slice(&message[12..]).unwrap()
    }

    fn relay_health(world: &mut World) -> f32 {
        let mut structures = world.query::<(&CurrentZone, &Structure)>();
        structures
            .iter(world)
            .find(|(zone, structure)| {
                zone.0.0 == 1 && structure.structure_type == StructureType::CommRelay
            })
            .expect("built relay in the quake zone")
            .1
            .health
    }

    let (mut sim, horizon) = build_relay_from_initial_episode("quake_repair_dev");
    let mut saw_quake = false;
    let mut repairs = 0;
    while sim.world().resource::<SimClock>().tick < horizon {
        let observed = observation(sim.tick(&[]));
        if sim
            .world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&1)
            && !saw_quake
        {
            saw_quake = true;
            assert!(observed.events.iter().any(|event| {
                event.get("effect").and_then(|value| value.as_str()) == Some("structure_damage")
                    && event
                        .get("zones")
                        .and_then(|zones| zones.as_array())
                        .is_some_and(|zones| zones.len() == 1 && zones[0] == 1)
            }));
            assert!(
                relay_health(sim.world()) < 25.0,
                "the quake damaged the relay"
            );
            let snapshot = save_world(sim.world()).unwrap();
            let expected = sim.run(&Script::new(), 20);
            let mut restored = Sim::new(load_config("quake_repair_dev"));
            load_world(restored.world(), &snapshot).unwrap();
            assert_eq!(restored.run(&Script::new(), 20), expected);
        }
        let Some(repair) = observed.available_actions.can_repair.first() else {
            continue;
        };
        let started = observation(sim.tick(&[(
            0,
            Action::Repair {
                target: u64::from(repair.structure_id),
            },
        )]));
        let result = started.last_action_outcome.unwrap().result;
        assert!(
            result == "started" || result == "pending" || result == "success",
            "repair offer at tick {} returned {result}",
            sim.world().resource::<SimClock>().tick
        );
        repairs += 1;
    }

    assert!(saw_quake, "the scheduled quake must fire");
    assert!(repairs > 0, "the quake must create a repair need");
    let score = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win");
    assert!(
        score
            .scenario_results
            .as_ref()
            .unwrap()
            .iter()
            .all(|result| result.met)
    );
}

#[test]
fn quake_event_reports_only_affected_zones_visible_to_the_seat() {
    let mut config = load_config("quake_repair_dev");
    config.max_ticks = Some(4);
    config.agents.perception_range = 50.0;
    config.disasters[0].trigger = thaw_sim::config::DisasterTrigger::AtTick { tick: 1 };
    config.disasters[0].effect = thaw_sim::config::DisasterEffect::StructureDamage {
        zones: vec![0, 1],
        damage_fraction: 0.35,
    };

    let mut sim = Sim::new(config);
    let messages = sim.tick(&[]);
    let payload = messages
        .iter()
        .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
        .expect("agent observation");
    let observed: Observation = rmp_serde::from_slice(&payload[12..]).unwrap();
    let quake = observed
        .events
        .iter()
        .find(|event| {
            event.get("effect").and_then(|value| value.as_str()) == Some("structure_damage")
        })
        .expect("visible part of the quake event");
    assert_eq!(quake["zones"], serde_json::json!([0]));
}

#[test]
fn pollution_cleanup_scenario_passes_fails_restores_and_hides_unseen_progress() {
    fn observations(messages: Vec<Vec<u8>>) -> BTreeMap<u32, Observation> {
        messages
            .into_iter()
            .map(|bytes| {
                let id = u32::from_le_bytes(bytes[..4].try_into().unwrap());
                (id, rmp_serde::from_slice(&bytes[12..]).unwrap())
            })
            .collect()
    }

    fn cleanup_script(sim: &mut Sim) -> Script {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
        let mut find_node = |resource_type: ResourceType| {
            nodes
                .iter(world)
                .find(|(_, zone, kind)| zone.0.0 == 0 && kind.0 == resource_type)
                .map(|(id, _, _)| u64::from(id.0))
                .expect("target-zone resource exists")
        };
        let ore = find_node(ResourceType::GeothermalOre);
        let xenoflora = find_node(ResourceType::XenofloraSample);
        BTreeMap::from([
            (1, vec![(0, Action::Gather { resource_node: ore })]),
            (
                4,
                vec![(
                    0,
                    Action::Gather {
                        resource_node: xenoflora,
                    },
                )],
            ),
        ])
    }

    let config = load_config("pollution_cleanup_goal_dev");
    let mut original = Sim::new(config.clone());
    let script = cleanup_script(&mut original);
    let before_cleanup = original.run(&script, 3);
    let gather_outcome = |trace: &Trace, tick: u64| {
        let row = trace.iter().find(|row| row.0 == tick).unwrap();
        let message = row
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let observation: Observation = rmp_serde::from_slice(&message[12..]).unwrap();
        observation.last_action_outcome.unwrap().result
    };
    let first_gather = gather_outcome(&before_cleanup, 1);
    assert!(
        ["started", "pending", "success"].contains(&first_gather.as_str()),
        "initial geothermal gather must be legal, got {first_gather}"
    );
    let at_three = observations(before_cleanup.last().unwrap().2.clone());
    assert_eq!(
        at_three[&0].scenario_pollution_progress,
        Some(vec![thaw_sim::net::protocol::ScenarioPollutionProgress {
            zone_id: 0,
            current_level: 0.5,
            max_level: 0.25,
        }])
    );
    let saved = save_world(original.world()).unwrap();
    let expected = original.run(&script, 10);
    let second_gather = gather_outcome(&expected, 4);
    assert!(
        ["started", "pending", "success"].contains(&second_gather.as_str()),
        "initial xenoflora gather must be legal, got {second_gather}"
    );
    let final_views = observations(expected.last().unwrap().2.clone());
    assert_eq!(
        final_views[&0].scenario_pollution_progress,
        Some(vec![thaw_sim::net::protocol::ScenarioPollutionProgress {
            zone_id: 0,
            current_level: 0.0,
            max_level: 0.25,
        }])
    );
    assert_eq!(
        serde_json::to_value(&final_views[&0]).unwrap()["scenario_pollution_progress"][0]["current_level"],
        0.0
    );
    let success = &original
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(success.outcome, "win");
    assert!(success.scenario_results.as_ref().unwrap()[0].met);

    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&script, 10), expected);
    assert_eq!(
        restored
            .world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score
            .outcome,
        "win"
    );

    let mut failure = Sim::new(config.clone());
    let ore_only = {
        let mut script = cleanup_script(&mut failure);
        script.remove(&4);
        script
    };
    let failed = failure.run(&ore_only, 10);
    let failure_views = observations(failed.last().unwrap().2.clone());
    assert_eq!(
        failure_views[&0]
            .scenario_pollution_progress
            .as_ref()
            .unwrap()[0]
            .current_level,
        0.5
    );
    let failure_score = &failure
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(failure_score.outcome, "partial");
    assert!(!failure_score.scenario_results.as_ref().unwrap()[0].met);

    let mut private_config = config;
    private_config.agents.count = 2;
    private_config.agents.perception_range = 20.0;
    let mut private = Sim::new(private_config);
    {
        let world = private.world();
        let mut agents = world.query::<(
            &AgentId,
            &mut Position,
            &mut CurrentZone,
            &mut AgentLocation,
        )>();
        let (_, mut position, mut zone, mut location) = agents
            .iter_mut(world)
            .find(|(id, ..)| id.0 == 1)
            .expect("second scientist");
        position.0 = thaw_sim::config::Position2D { x: 140.0, y: 0.0 };
        zone.0 = ZoneId(2);
        *location = AgentLocation::InZone(ZoneId(2));
    }
    let private_script = cleanup_script(&mut private);
    let private_trace = private.run(&private_script, 3);
    let private_views = observations(private_trace.last().unwrap().2.clone());
    assert!(private_views[&0].scenario_pollution_progress.is_some());
    assert!(
        private_views[&1]
            .visible_zones
            .iter()
            .all(|zone| zone.zone_id != 0)
    );
    assert_eq!(
        private_views[&1].scenario_pollution_progress,
        Some(Vec::new())
    );
    assert_eq!(
        serde_json::to_value(&private_views[&1]).unwrap()["scenario_pollution_progress"],
        serde_json::json!([])
    );

    let mut ordinary = Sim::new(load_config("deliver_goods_dev"));
    let ordinary_trace = ordinary.run(&Script::new(), 1);
    let ordinary_view = observations(ordinary_trace[0].2.clone());
    assert_eq!(ordinary_view[&0].scenario_pollution_progress, None);
    assert!(
        serde_json::to_value(&ordinary_view[&0])
            .unwrap()
            .get("scenario_pollution_progress")
            .is_none()
    );
}

#[test]
fn pollution_erodes_habitat_and_legal_cleanup_wins_from_episode_start() {
    fn xenoflora_stock(sim: &mut Sim) -> f32 {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .find(|(kind, _)| kind.0 == ResourceType::XenofloraSample)
            .map(|(_, quantity)| quantity.current)
            .expect("habitat episode starts with a Xenoflora patch")
    }

    fn legal_cleanup_actions(sim: &mut Sim) -> Script {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeId, &ResourceNodeType)>();
        let mut find_node = |wanted| {
            nodes
                .iter(world)
                .find(|(_, kind)| kind.0 == wanted)
                .map(|(id, _)| u64::from(id.0))
                .expect("episode offers the required resource")
        };
        let ore = find_node(ResourceType::GeothermalOre);
        let xenoflora = find_node(ResourceType::XenofloraSample);
        Script::from([
            (1, vec![(0, Action::Gather { resource_node: ore })]),
            (
                4,
                vec![(
                    0,
                    Action::Gather {
                        resource_node: xenoflora,
                    },
                )],
            ),
        ])
    }

    let config = load_config("pollution_damaged_habitat_dev");
    assert_eq!(
        thaw_sim::net::protocol::registration_response_from_config(&config)
            .episode
            .params
            .xenoflora_pollution_loss_per_tick,
        Some(0.2)
    );
    let mut original = Sim::new(config.clone());
    let actions = legal_cleanup_actions(&mut original);
    assert_eq!(xenoflora_stock(&mut original), 20.0);
    let before_cleanup = original.run(&actions, 4);
    let action_result = |trace: &Trace, tick: u64| {
        let row = trace.iter().find(|row| row.0 == tick).expect("script tick");
        let message = row
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .expect("agent observation");
        let observation: Observation = rmp_serde::from_slice(&message[12..]).unwrap();
        observation.last_action_outcome.unwrap().result
    };
    for tick in [1, 4] {
        let result = action_result(&before_cleanup, tick);
        assert!(
            ["started", "pending", "success"].contains(&result.as_str()),
            "legal resource gather expected at tick {tick}, got {result}"
        );
    }
    assert_eq!(
        original.world().resource::<ExtractionPollution>().level(0),
        0.5
    );
    let eroded_stock = xenoflora_stock(&mut original);
    assert!((eroded_stock - 18.0).abs() < 1e-6);
    let snapshot = save_world(original.world()).unwrap();
    let expected = original.run(&actions, 10);
    assert_eq!(
        original
            .world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score
            .outcome,
        "win"
    );
    assert_eq!(
        original.world().resource::<ExtractionPollution>().level(0),
        0.0
    );
    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&actions, 10), expected);

    let mut exposed = Sim::new(config.clone());
    let mut mining_only = legal_cleanup_actions(&mut exposed);
    mining_only.remove(&4);
    exposed.run(&mining_only, 10);
    assert_eq!(
        exposed
            .world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score
            .outcome,
        "partial"
    );
    assert!(xenoflora_stock(&mut exposed) < eroded_stock);

    let mut control_config = config;
    control_config.params.xenoflora_pollution_loss_per_tick = None;
    let mut control = Sim::new(control_config);
    let control_actions = legal_cleanup_actions(&mut control);
    control.run(&control_actions, 4);
    assert_eq!(xenoflora_stock(&mut control), 20.0);
}

#[test]
fn wasm_mod_changes_live_outpost_and_restores_exact_continuation() {
    let config = load_config("route_phased");
    let code = include_bytes!("../content/biofilter_pulse.wat");
    let mut original = Sim::new(config.clone());
    original
        .world()
        .insert_resource(WasmModRuntime::new(code).unwrap());
    original.tick(&[]);
    original.tick(&[]);
    let snapshot = save_world(original.world()).unwrap();
    assert_eq!(
        snapshot.resources.wasm_mod.as_ref().unwrap().continuation,
        2
    );
    let expected = original.run(&Script::new(), 4);

    let mut restored = Sim::new(config.clone());
    restored
        .world()
        .insert_resource(WasmModRuntime::new(code).unwrap());
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);

    let other_code =
        br#"(module (func (export "tick") (param i64 i32 i32) (result i64) (i64.const 0)))"#;
    let mut changed = Sim::new(config.clone());
    changed
        .world()
        .insert_resource(WasmModRuntime::new(other_code).unwrap());
    let before = save_world(changed.world()).unwrap().canonical_bytes();
    assert!(
        load_world(changed.world(), &snapshot)
            .unwrap_err()
            .contains("WASM mod differs")
    );
    assert_eq!(
        save_world(changed.world()).unwrap().canonical_bytes(),
        before
    );

    let mut vanilla = Sim::new(config);
    assert!(
        load_world(vanilla.world(), &snapshot)
            .unwrap_err()
            .contains("WASM mod differs")
    );
    vanilla.run(&Script::new(), 4);
    let mod_buffer = {
        let world = original.world();
        let mut query = world.query::<&Biofilter>();
        query.single(world).unwrap().buffer
    };
    let vanilla_buffer = {
        let world = vanilla.world();
        let mut query = world.query::<&Biofilter>();
        query.single(world).unwrap().buffer
    };
    assert!(mod_buffer < vanilla_buffer - 2.0);
}

#[test]
fn lua_mechanic_changes_node_regrowth_and_restores_exact_continuation() {
    let config = load_config("route_phased");
    let code = include_str!("../content/lua_xenoflora_regrowth.lua");
    let mut vanilla = Sim::new(config.clone());
    vanilla.tick(&[]);
    let vanilla_rates: Vec<f32> = {
        let world = vanilla.world();
        let mut query = world.query::<(&ResourceNodeType, &ResourceQuantity)>();
        query
            .iter(world)
            .filter(|(kind, _)| kind.0 == thaw_protocol::ResourceType::XenofloraSample)
            .map(|(_, quantity)| quantity.regen_rate)
            .collect()
    };
    assert!(!vanilla_rates.is_empty());
    assert!(vanilla_rates.iter().all(|rate| *rate != 2.0));

    let mut original = Sim::new(config.clone());
    original
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    original.tick(&[]);
    original.tick(&[]);
    let saved = save_world(original.world()).unwrap();
    assert_eq!(
        saved.resources.lua_mod.as_ref().unwrap().continuation["ticks"],
        2
    );
    let node_rates: Vec<f32> = {
        let world = original.world();
        let mut query = world.query::<(&ResourceNodeType, &ResourceQuantity)>();
        query
            .iter(world)
            .filter(|(kind, _)| kind.0 == thaw_protocol::ResourceType::XenofloraSample)
            .map(|(_, quantity)| quantity.regen_rate)
            .collect()
    };
    assert!(!node_rates.is_empty());
    assert!(node_rates.iter().all(|rate| *rate == 2.0));
    let expected = original.run(&Script::new(), 4);

    let mut restored = Sim::new(config);
    restored
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);
}

#[test]
fn lua_pollution_cleanup_restores_xenoflora_recovery_and_snapshot_continuation() {
    let config = load_config("ecology_research_regrowth_dev");
    let code = include_str!("../content/lua_pollution_cleanup.lua");
    let mut original = Sim::new(config.clone());
    original
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    let mut control = Sim::new(config.clone());
    for sim in [&mut original, &mut control] {
        sim.world()
            .resource_mut::<ExtractionPollution>()
            .change(1, 1.0);
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &mut ResourceQuantity)>();
        for (zone, kind, mut quantity) in nodes.iter_mut(world) {
            if zone.0.0 == 1 && kind.0 == thaw_protocol::ResourceType::XenofloraSample {
                quantity.current = 0.0;
            }
        }
    }

    original.tick(&[]);
    control.tick(&[]);
    let cleaned_level = original.world().resource::<ExtractionPollution>().level(1);
    assert_eq!(cleaned_level, 0.75);
    assert_eq!(
        control.world().resource::<ExtractionPollution>().level(1),
        1.0
    );
    let xenoflora = |sim: &mut Sim| {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .find(|(zone, kind, _)| {
                zone.0.0 == 1 && kind.0 == thaw_protocol::ResourceType::XenofloraSample
            })
            .map(|(_, _, quantity)| (quantity.current, quantity.regen_rate))
            .unwrap()
    };
    let cleaned_growth = xenoflora(&mut original);
    let control_growth = xenoflora(&mut control);
    assert!(cleaned_growth.0 > control_growth.0);

    original.run(&Script::new(), 3);
    let saved = save_world(original.world()).unwrap();
    assert_eq!(
        saved.resources.lua_mod.as_ref().unwrap().continuation["ticks"],
        3
    );
    assert_eq!(
        saved
            .resources
            .extraction_pollution
            .as_ref()
            .unwrap()
            .by_zone[&1],
        0.25
    );
    let expected = original.run(&Script::new(), 4);

    let mut restored = Sim::new(config);
    restored
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);
}

#[test]
fn lua_mechanic_changes_node_quantity_and_restores_exact_continuation() {
    let config = load_config("route_phased");
    let code = include_str!("../content/lua_xenoflora_depletion.lua");
    let mut original = Sim::new(config.clone());
    let (node_id, initial_quantity) = {
        let world = original.world();
        let mut query = world.query::<(&ResourceNodeId, &ResourceNodeType, &ResourceQuantity)>();
        query
            .iter(world)
            .filter(|(_, kind, _)| kind.0 == thaw_protocol::ResourceType::XenofloraSample)
            .map(|(id, _, quantity)| (id.0, quantity.current))
            .min_by_key(|(id, _)| *id)
            .unwrap()
    };
    original
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    original.tick(&[]);
    original.tick(&[]);

    let saved = save_world(original.world()).unwrap();
    let saved_mod = saved.resources.lua_mod.as_ref().unwrap();
    assert_eq!(saved_mod.continuation["ticks"], 2);
    assert_eq!(saved_mod.continuation["node_id"], node_id);
    let current_at_save = {
        let world = original.world();
        let mut query = world.query::<(&ResourceNodeId, &ResourceQuantity)>();
        query
            .iter(world)
            .find(|(id, _)| id.0 == node_id)
            .unwrap()
            .1
            .current
    };
    assert!(current_at_save < initial_quantity);

    let expected = original.run(&Script::new(), 4);
    let expected_mod = original
        .world()
        .resource::<LuaModRuntime>()
        .state
        .continuation
        .clone();
    let mut restored = Sim::new(config);
    restored
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);
    assert_eq!(
        restored
            .world()
            .resource::<LuaModRuntime>()
            .state
            .continuation,
        expected_mod
    );
}

#[test]
fn lua_route_gate_changes_route_choice_and_restores_exactly() {
    let mut config = load_config("route_phased");
    config.params.movement_speed = 1_000.0;
    // Shared-route observations use named MessagePack, which keeps this
    // assertion independent of the legacy positional observation layout.
    config.shared_routes = Some(thaw_sim::config::SharedRouteConfig {
        ttl_ticks: 4,
        max_entries: 1,
    });
    let code = include_str!("../content/lua_route_gate.lua");
    let mut original = Sim::new(config.clone());
    original
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());

    let observations = original.tick(&[(
        0,
        Action::Move {
            target: thaw_protocol::Position2D { x: -120.0, y: 60.0 },
        },
    )]);
    let observation: Observation = rmp_serde::from_slice(&observations[0][12..]).unwrap();
    assert!(
        observation
            .visible_routes
            .iter()
            .any(|route| route.route_id == 0 && !route.traversable)
    );
    let location = {
        let world = original.world();
        let mut agents = world.query::<(&AgentId, &AgentLocation)>();
        agents.iter(world).find(|(id, _)| id.0 == 0).unwrap().1
    };
    assert!(
        matches!(location, AgentLocation::InZone(ZoneId(2))),
        "the agent should take the open detour through zone 2: {location:?}"
    );

    let saved = save_world(original.world()).unwrap();
    assert_eq!(
        saved
            .resources
            .lua_mod
            .as_ref()
            .unwrap()
            .route_gates
            .get(&0),
        Some(&false)
    );
    let expected = original.run(&Script::new(), 5);
    let mut restored = Sim::new(config);
    restored
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 5), expected);
}

#[test]
fn route_storm_slowdown_is_visible_and_restores_mid_crossing() {
    let mut config = load_config("route_storm_dev");
    config.params.movement_speed = 40.0;
    let storm = config.map.route_storms.first_mut().expect("example storm");
    storm.start_tick = 3;
    storm.end_tick = 5;
    config.weather = Some(thaw_sim::config::WeatherConfig {
        events: vec![thaw_sim::config::WeatherEventConfig {
            start_tick: 3,
            end_tick: 5,
            zone_id: None,
            route_ids: vec![0],
            energy_regen_multiplier: None,
            resource_regrowth_multiplier: None,
            thaw_delta_per_tick: None,
            comm_range_multiplier: None,
            travel_speed_multiplier: Some(0.5),
            energy_drain_per_tick: None,
            pollution_delta_per_tick: None,
        }],
    });
    // Optional route metadata uses named MessagePack so the assertion is
    // independent of legacy positional observation layout.
    config.shared_routes = Some(thaw_sim::config::SharedRouteConfig {
        ttl_ticks: 4,
        max_entries: 1,
    });
    let mut original = Sim::new(config.clone());
    let actions = [(
        0,
        Action::Move {
            target: thaw_protocol::Position2D { x: -120.0, y: 60.0 },
        },
    )];
    let first = original.tick(&actions);
    let observation: Observation = rmp_serde::from_slice(&first[0][12..]).unwrap();
    assert_eq!(observation.tick, 1);
    assert!(
        observation
            .visible_routes
            .iter()
            .find(|route| route.route_id == 0)
            .unwrap()
            .movement_speed_multiplier
            .is_none()
    );

    original.tick(&[]);
    let third = original.tick(&[]);
    let observation: Observation = rmp_serde::from_slice(&third[0][12..]).unwrap();
    assert_eq!(observation.tick, 3);
    assert_eq!(
        observation
            .visible_routes
            .iter()
            .find(|route| route.route_id == 0)
            .unwrap()
            .movement_speed_multiplier,
        Some(0.25)
    );
    let progress = {
        let world = original.world();
        let mut agents = world.query::<(&AgentId, &AgentLocation)>();
        let location = agents.iter(world).find(|(id, _)| id.0 == 0).unwrap().1;
        match location {
            AgentLocation::OnRoute { progress, .. } => *progress,
            other => panic!("scientist should still be crossing route 0: {other:?}"),
        }
    };
    let route_length = (120.0_f32.powi(2) + 60.0_f32.powi(2)).sqrt();
    let expected_progress = 90.0 / route_length;
    assert!(
        (progress - expected_progress).abs() < 1e-6,
        "two ordinary ticks plus one slowed tick should reach {expected_progress}, got {progress}"
    );

    let saved = save_world(original.world()).unwrap();
    let expected = original.run(&Script::new(), 8);
    let tick_five = expected.iter().find(|(tick, _, _)| *tick == 5).unwrap();
    let observation: Observation = rmp_serde::from_slice(&tick_five.2[0][12..]).unwrap();
    assert!(
        observation
            .visible_routes
            .iter()
            .find(|route| route.route_id == 0)
            .unwrap()
            .movement_speed_multiplier
            .is_none(),
        "route slowdown ends before the configured end tick"
    );
    let mut restored = Sim::new(config);
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 8), expected);
}

#[test]
fn lua_race_the_thaw_opens_routes_boosts_recovery_and_restores_exactly() {
    let config = load_config("race_the_thaw_dev");
    let code = include_str!("../content/lua_race_the_thaw.lua");
    let mut original = Sim::new(config.clone());
    original
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    let mut control = Sim::new(config.clone());

    for sim in [&mut original, &mut control] {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &mut ResourceQuantity)>();
        for (_, kind, mut quantity) in nodes.iter_mut(world) {
            if kind.0 == thaw_protocol::ResourceType::XenofloraSample {
                quantity.current = 0.0;
            }
        }
    }

    let initial_route_states = {
        let world = original.world();
        let mut routes = world.query::<(&RouteId, &Traversable)>();
        routes
            .iter(world)
            .map(|(id, open)| (id.0, open.0))
            .collect::<BTreeMap<_, _>>()
    };
    assert_eq!(initial_route_states.get(&0), Some(&true));
    assert_eq!(initial_route_states.get(&1), Some(&true));

    original.run(&Script::new(), 5);
    control.run(&Script::new(), 5);

    let route_states = |sim: &mut Sim| {
        sim.world()
            .resource::<LuaModRuntime>()
            .state
            .route_gates
            .clone()
    };
    assert_eq!(route_states(&mut original).get(&0), Some(&false));
    assert_eq!(route_states(&mut original).get(&1), Some(&false));

    original.run(&Script::new(), 10);
    control.run(&Script::new(), 10);
    assert_eq!(
        route_states(&mut original).get(&0),
        Some(&true),
        "front state: {:?}",
        original
            .world()
            .resource::<LuaModRuntime>()
            .state
            .continuation
    );
    assert_eq!(route_states(&mut original).get(&1), Some(&false));

    original.run(&Script::new(), 20);
    control.run(&Script::new(), 20);
    assert_eq!(route_states(&mut original).get(&0), Some(&true));
    assert_eq!(route_states(&mut original).get(&1), Some(&true));

    let zone_quantities = |sim: &mut Sim| {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .filter(|(_, kind, _)| kind.0 == thaw_protocol::ResourceType::XenofloraSample)
            .map(|(zone, _, quantity)| (zone.0.0, (quantity.current, quantity.regen_rate)))
            .collect::<BTreeMap<_, _>>()
    };
    let warmed = zone_quantities(&mut original);
    let baseline = zone_quantities(&mut control);
    assert_eq!(warmed[&1].1, 0.5);
    assert_eq!(warmed[&2].1, 0.5);
    assert!(warmed[&1].0 > baseline[&1].0);
    assert!(warmed[&2].0 > baseline[&2].0);

    let saved = save_world(original.world()).unwrap();
    assert_eq!(
        saved.resources.lua_mod.as_ref().unwrap().continuation["front_stage"],
        2
    );
    let expected = original.run(&Script::new(), 4);
    let mut restored = Sim::new(config);
    restored
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);
}

#[test]
fn thaw_front_extraction_has_a_legal_win_witness() {
    let mut sim = Sim::new(load_config("race_the_thaw_dev"));
    sim.world().insert_resource(
        LuaModRuntime::new(include_str!("../content/lua_race_the_thaw.lua")).unwrap(),
    );
    let cryo = {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeId, &ResourceNodeType, &CurrentZone)>();
        nodes
            .iter(world)
            .find(|(_, kind, zone)| kind.0 == ResourceType::CryoCrystal && zone.0.0 == 2)
            .map(|(id, _, _)| u64::from(id.0))
            .unwrap()
    };
    let script = Script::from([
        (
            12,
            vec![(
                0,
                Action::Move {
                    target: thaw_sim::config::Position2D { x: 70.0, y: 0.0 },
                },
            )],
        ),
        (
            22,
            vec![(
                0,
                Action::Move {
                    target: thaw_sim::config::Position2D { x: 140.0, y: 0.0 },
                },
            )],
        ),
        (
            24,
            vec![(
                0,
                Action::Gather {
                    resource_node: cryo,
                },
            )],
        ),
        (
            28,
            vec![(
                0,
                Action::Move {
                    target: thaw_sim::config::Position2D { x: 70.0, y: 0.0 },
                },
            )],
        ),
        (
            32,
            vec![(
                0,
                Action::Move {
                    target: thaw_sim::config::Position2D { x: 0.0, y: 0.0 },
                },
            )],
        ),
        (
            36,
            vec![(
                0,
                Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                    recipe_id: Some("cryo_crystal_to_fuel_rod".into()),
                },
            )],
        ),
        (40, vec![(0, Action::Deposit { target: 1, slot: 1 })]),
    ]);
    for action_tick in [12, 22, 24, 28, 32, 36, 40] {
        sim.run(&script, action_tick);
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &ActionOutcome)>();
        let outcome = agents
            .iter(world)
            .find(|(id, _)| id.0 == 0)
            .expect("scientist 0 exists")
            .1;
        assert_eq!(outcome.outcome_tick, action_tick);
        assert!(
            !matches!(
                outcome.result.as_str(),
                "failed_precondition" | "invalid" | "exhausted"
            ),
            "action at tick {action_tick} failed: {:?}",
            outcome.detail
        );
    }
    sim.run(&Script::new(), 80);
    let score = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win");
}

#[test]
fn lua_mechanic_changes_node_quality_and_restores_exact_continuation() {
    let config = load_config("route_phased");
    let code = include_str!("../content/lua_high_grade_cryo.lua");
    let mut original = Sim::new(config.clone());
    original
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    original.tick(&[]);
    original.tick(&[]);

    let saved = save_world(original.world()).unwrap();
    assert_eq!(
        saved.resources.lua_mod.as_ref().unwrap().continuation["ticks"],
        2
    );
    let cryo_grades: Vec<f32> = {
        let world = original.world();
        let mut query = world.query::<(&ResourceNodeType, &ResourceQuality)>();
        query
            .iter(world)
            .filter(|(kind, _)| kind.0 == thaw_protocol::ResourceType::CryoCrystal)
            .map(|(_, quality)| quality.0)
            .collect()
    };
    assert!(!cryo_grades.is_empty());
    assert!(cryo_grades.iter().all(|quality| *quality == 1.0));

    let expected = original.run(&Script::new(), 4);
    let expected_mod = original
        .world()
        .resource::<LuaModRuntime>()
        .state
        .continuation
        .clone();
    let mut restored = Sim::new(config);
    restored
        .world()
        .insert_resource(LuaModRuntime::new(code).unwrap());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);
    assert_eq!(
        restored
            .world()
            .resource::<LuaModRuntime>()
            .state
            .continuation,
        expected_mod
    );
}

#[test]
fn external_thermal_mod_changes_only_its_lane_and_rejects_wrong_lane_restore() {
    let config = load_config("route_phased");
    let code = include_bytes!("../content/thermal_pulse.wat");
    let mut modded = Sim::new(config.clone());
    modded
        .world()
        .insert_resource(WasmModRuntime::for_lane(code, WasmModLane::Thermal).unwrap());
    modded.tick(&[]);
    modded.tick(&[]);
    let snapshot = save_world(modded.world()).unwrap();
    assert_eq!(
        snapshot.resources.wasm_mod.as_ref().unwrap().lane,
        WasmModLane::Thermal
    );
    assert_eq!(
        snapshot.resources.wasm_mod.as_ref().unwrap().continuation,
        2
    );

    let mut control = Sim::new(config.clone());
    control.tick(&[]);
    control.tick(&[]);
    let buffers = |sim: &mut Sim| {
        let world = sim.world();
        let mut query = world.query::<(&ThermalRegulator, &PowerGenerator, &Biofilter)>();
        let (thermal, power, biofilter) = query.single(world).unwrap();
        (thermal.buffer, power.buffer, biofilter.buffer)
    };
    let with_mod = buffers(&mut modded);
    let without_mod = buffers(&mut control);
    assert!(with_mod.0 > without_mod.0 + 1.9);
    assert_eq!(with_mod.1, without_mod.1);
    assert_eq!(with_mod.2, without_mod.2);

    let expected = modded.run(&Script::new(), 4);
    let mut restored = Sim::new(config.clone());
    restored
        .world()
        .insert_resource(WasmModRuntime::for_lane(code, WasmModLane::Thermal).unwrap());
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);

    let mut wrong_lane = Sim::new(config);
    wrong_lane
        .world()
        .insert_resource(WasmModRuntime::for_lane(code, WasmModLane::Power).unwrap());
    let before = save_world(wrong_lane.world()).unwrap().canonical_bytes();
    assert!(
        load_world(wrong_lane.world(), &snapshot)
            .unwrap_err()
            .contains("WASM mod differs")
    );
    assert_eq!(
        save_world(wrong_lane.world()).unwrap().canonical_bytes(),
        before
    );

    let mut power_mod = Sim::new(load_config("route_phased"));
    power_mod
        .world()
        .insert_resource(WasmModRuntime::for_lane(code, WasmModLane::Power).unwrap());
    power_mod.tick(&[]);
    let mut power_control = Sim::new(load_config("route_phased"));
    power_control.tick(&[]);
    let selected = buffers(&mut power_mod);
    let plain = buffers(&mut power_control);
    assert_eq!(selected.0, plain.0);
    assert!(selected.1 > plain.1 + 0.9);
    assert_eq!(selected.2, plain.2);
}

struct Sim {
    app: App,
    act: zmq::Socket,
    obs: zmq::Socket,
    ctrl: zmq::Socket,
    agents: usize,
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

#[test]
fn forager_config_without_reproduction_keeps_legacy_fingerprint() {
    const LEGACY_FINGERPRINT: u64 = 0x609a_a41b_df6c_65fa;
    let mut config = load_config("forager_population_dev");
    config.fauna.forager.as_mut().unwrap().reproduction = None;
    assert_eq!(
        thaw_sim::snapshot::config_fingerprint(&config),
        LEGACY_FINGERPRINT
    );
    let enabled = load_config("forager_population_dev");
    assert_ne!(
        thaw_sim::snapshot::config_fingerprint(&enabled),
        LEGACY_FINGERPRINT
    );
}

#[test]
fn disabled_vein_shedding_keeps_the_pre_extension_snapshot_fingerprint() {
    // Captured from the simulator before ResourceSpawnConfig gained
    // vein_shedding. Old snapshots must still load under the same episode.
    const LEGACY_FINGERPRINT: u64 = 0x5bc4_65ac_39b4_31df;
    let config = load_config("level0_1x");
    assert!(config.weather.is_none());
    assert!(
        config
            .resources
            .iter()
            .all(|node| node.vein_shedding.is_none())
    );
    assert_eq!(
        thaw_sim::snapshot::config_fingerprint(&config),
        LEGACY_FINGERPRINT
    );

    let mut original = Sim::new(config.clone());
    original.tick(&[]);
    let saved = save_world(original.world()).unwrap();
    assert_eq!(saved.config_fingerprint, LEGACY_FINGERPRINT);
    let bytes = saved.to_bytes();
    assert!(
        !bytes
            .windows(b"vein_shedding".len())
            .any(|window| window == b"vein_shedding")
    );
    let old_wire_shape = WorldSnapshot::from_bytes(&bytes).unwrap();
    assert_eq!(old_wire_shape.config_fingerprint, LEGACY_FINGERPRINT);
    let expected = original.run(&Script::new(), 3);

    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &old_wire_shape).unwrap();
    assert_eq!(restored.run(&Script::new(), 3), expected);

    let mut enabled = config;
    enabled.resources[0].vein_shedding = Some(thaw_sim::config::VeinShedding {
        interval_ticks: 4,
        amount: 1.0,
    });
    assert_ne!(
        thaw_sim::snapshot::config_fingerprint(&enabled),
        LEGACY_FINGERPRINT
    );
}

#[test]
fn fed_foragers_reproduce_to_a_configured_cap_and_restore_exactly() {
    fn count_foragers(sim: &mut Sim) -> usize {
        let world = sim.world();
        let mut fauna = world.query::<&FaunaType>();
        fauna
            .iter(world)
            .filter(|kind| **kind == FaunaType::Forager)
            .count()
    }

    let config = load_config("forager_population_dev");
    let mut population = Sim::new(config.clone());
    population.run(&Script::new(), 40);
    assert_eq!(
        count_foragers(&mut population),
        4,
        "population reaches its cap"
    );

    let saved = save_world(population.world()).unwrap();
    let expected = population.run(&Script::new(), 10);
    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&Script::new(), 10), expected);
    assert_eq!(count_foragers(&mut restored), 4);
}

#[test]
fn late_scheduled_forager_waits_until_its_configured_tick() {
    fn count_foragers(sim: &mut Sim) -> usize {
        let world = sim.world();
        let mut fauna = world.query::<&FaunaType>();
        fauna
            .iter(world)
            .filter(|kind| **kind == FaunaType::Forager)
            .count()
    }

    let mut config = load_config("forager_population_dev");
    config.fauna.forager.as_mut().unwrap().reproduction = None;
    config
        .fauna
        .schedule
        .push(thaw_sim::config::FaunaScheduleEntry {
            kind: thaw_sim::config::FaunaKind::Forager,
            zone: 1,
            at_tick: 32,
            departure_ticks: None,
            species_id: None,
        });
    let mut population = Sim::new(config);
    population.run(&Script::new(), 31);
    assert_eq!(count_foragers(&mut population), 1);
    population.run(&Script::new(), 32);
    assert_eq!(count_foragers(&mut population), 2);

    // Without reproduction, the original scheduled forager remains solitary.
    let mut control_config = load_config("forager_population_dev");
    control_config.fauna.forager.as_mut().unwrap().reproduction = None;
    let mut control = Sim::new(control_config);
    control.run(&Script::new(), 40);
    assert_eq!(count_foragers(&mut control), 1);
}

#[test]
fn seed_carrier_reseeds_a_depleted_patch_and_saves_its_cargo() {
    fn target_stock(sim: &mut Sim) -> f32 {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .filter(|(zone, kind, _)| zone.0.0 == 1 && kind.0 == ResourceType::XenofloraSample)
            .map(|(_, _, quantity)| quantity.current)
            .next()
            .expect("the empty target patch exists")
    }

    fn agent_zero_observation(trace: &Trace) -> thaw_sim::net::protocol::Observation {
        let message = trace
            .last()
            .unwrap()
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .expect("agent zero observation");
        serde_json::from_slice(&message[12..]).unwrap()
    }

    fn use_json(sim: &mut Sim) {
        sim.world().resource_mut::<ZmqSockets>().use_json = true;
    }

    let config = load_config("seed_carrier_dev");
    let mut enabled = Sim::new(config.clone());
    use_json(&mut enabled);
    let trace = enabled.run(&Script::new(), 80);
    assert!(target_stock(&mut enabled) > 0.0);
    let visible = agent_zero_observation(&trace);
    let target_id = {
        let world = enabled.world();
        let mut nodes = world.query::<(
            &ResourceNodeId,
            &CurrentZone,
            &ResourceNodeType,
            &ResourceQuantity,
        )>();
        nodes
            .iter(world)
            .find(|(_, zone, kind, _)| zone.0.0 == 1 && kind.0 == ResourceType::XenofloraSample)
            .unwrap()
            .0
            .0 as u64
    };
    assert!(
        visible
            .visible_resources
            .iter()
            .any(|node| { node.node_id == target_id && node.estimated_quantity > 10.0 }),
        "target id {target_id}, stock {}, visible resources {:?}",
        target_stock(&mut enabled),
        visible.visible_resources
    );
    assert!(trace.iter().any(|frame| {
        frame
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .map(|message| {
                let observation: thaw_sim::net::protocol::Observation =
                    serde_json::from_slice(&message[12..]).unwrap();
                observation.events.iter().any(|event| {
                    event.get("event_type").and_then(|value| value.as_str())
                        == Some("seed_carrier_dispersed")
                })
            })
            .unwrap_or(false)
    }));

    let mut control_config = config.clone();
    control_config.fauna.seed_carrier = None;
    control_config.fauna.schedule.clear();
    let mut control = Sim::new(control_config);
    use_json(&mut control);
    let control_trace = control.run(&Script::new(), 80);
    assert_eq!(target_stock(&mut control), 0.0);
    let control_view = agent_zero_observation(&control_trace);
    assert!(
        control_view
            .visible_resources
            .iter()
            .any(|node| { node.node_id == target_id && node.estimated_quantity == 0.0 })
    );

    let mut hidden_config = config.clone();
    hidden_config.agents.perception_range = 2.0;
    let mut hidden = Sim::new(hidden_config);
    use_json(&mut hidden);
    let hidden_trace = hidden.run(&Script::new(), 80);
    assert!(target_stock(&mut hidden) > 0.0);
    let hidden_view = agent_zero_observation(&hidden_trace);
    assert!(
        !hidden_view
            .visible_resources
            .iter()
            .any(|node| node.node_id == target_id)
    );
    assert!(!hidden_view.events.iter().any(|event| {
        event.get("event_type").and_then(|value| value.as_str()) == Some("seed_carrier_dispersed")
    }));

    let mut carrying_config = config.clone();
    carrying_config
        .fauna
        .seed_carrier
        .as_mut()
        .unwrap()
        .deposit_amount = 3.0;
    let mut carrying = Sim::new(carrying_config.clone());
    use_json(&mut carrying);
    let cargo = |sim: &mut Sim| {
        let world = sim.world();
        let mut fauna = world.query::<(&FaunaType, &FaunaMemory)>();
        fauna
            .iter(world)
            .find(|(kind, _)| **kind == FaunaType::SeedCarrier)
            .map(|(_, memory)| memory.seed_cargo)
            .unwrap_or_default()
    };
    let mut ticks_to_carry = 0;
    while cargo(&mut carrying) == 0.0 && ticks_to_carry < 50 {
        let next_tick = carrying.tick_now() + 1;
        carrying.run(&Script::new(), next_tick);
        ticks_to_carry += 1;
    }
    assert!(
        cargo(&mut carrying) > 0.0,
        "the carrier starts collecting seeds after {ticks_to_carry} ticks"
    );
    let saved_tick = carrying.tick_now();
    let snapshot = save_world(carrying.world()).unwrap();
    let expected = carrying.run(&Script::new(), saved_tick + 12);
    let mut restored = Sim::new(carrying_config);
    use_json(&mut restored);
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), saved_tick + 12), expected);
    assert_eq!(target_stock(&mut restored), target_stock(&mut carrying));
}

#[test]
fn fauna_snapshot_omits_default_forager_and_seed_cargo_and_round_trips_set_values() {
    use thaw_sim::ecs::bundles::FaunaBundle;

    fn fauna(fed_ticks: u32, seed_cargo: f32) -> FaunaBundle {
        let at = Position2D { x: 3.0, y: 4.0 };
        let mut memory = FaunaMemory::at(at);
        memory.seed_cargo = seed_cargo;
        FaunaBundle {
            fauna_id: FaunaId(7),
            position: Position(at),
            velocity: Velocity(Position2D::default()),
            current_zone: CurrentZone(ZoneId(1)),
            fauna_type: FaunaType::Forager,
            behavior: FaunaBehavior::Patrolling,
            stats: FaunaStats {
                speed_multiplier: 0.5,
                damage: 0.0,
                perception_range: 40.0,
            },
            target: FaunaTarget(None),
            home_zone: FaunaHomeZone(ZoneId(1)),
            interest_timer: InterestTimer(0),
            memory,
            forager_fed_ticks: ForagerFedTicks(fed_ticks),
        }
    }
    // Snapshots encode with named fields, as WorldSnapshot::to_bytes does.
    fn as_value(bundle: &FaunaBundle) -> serde_json::Value {
        rmp_serde::from_slice(&rmp_serde::to_vec_named(bundle).unwrap()).unwrap()
    }
    fn decode(value: &serde_json::Value) -> FaunaBundle {
        rmp_serde::from_slice(&rmp_serde::to_vec_named(value).unwrap()).unwrap()
    }

    // Defaults are left out, so a world without foragers or seed carriers
    // keeps the snapshot bytes the committed witness references hash.
    let default = as_value(&fauna(0, 0.0));
    assert!(default.get("forager_fed_ticks").is_none());
    assert!(default["memory"].get("seed_cargo").is_none());
    let loaded = decode(&default);
    assert_eq!(loaded.forager_fed_ticks.0, 0);
    assert_eq!(loaded.memory.seed_cargo.to_bits(), 0);

    // A snapshot written with the fields present at zero still loads.
    let mut written_out = default.clone();
    written_out["forager_fed_ticks"] = serde_json::json!(0);
    written_out["memory"]["seed_cargo"] = serde_json::json!(0.0);
    assert_eq!(as_value(&decode(&written_out)), default);

    // Set values are written and round-trip exactly, -0.0 included.
    for (fed_ticks, seed_cargo) in [(17, 2.75_f32), (1, f32::MIN_POSITIVE), (0, -0.0)] {
        let set = as_value(&fauna(fed_ticks, seed_cargo));
        assert_eq!(
            set["memory"]["seed_cargo"]
                .as_f64()
                .map(|v| v as f32)
                .map(f32::to_bits),
            Some(seed_cargo.to_bits())
        );
        let loaded = decode(&set);
        assert_eq!(loaded.forager_fed_ticks.0, fed_ticks);
        assert_eq!(loaded.memory.seed_cargo.to_bits(), seed_cargo.to_bits());
        assert_eq!(as_value(&loaded), set);
    }
}

impl Sim {
    /// The binary's app for `config`, with sockets in a fresh directory and
    /// the Startup schedule run.
    fn new(config: EpisodeConfig) -> Sim {
        Sim::build(config, false)
    }

    fn new_without_observation_export(config: EpisodeConfig) -> Sim {
        let mut sim = Sim::new(config);
        let world = sim.world();
        let mut schedule = world
            .resource_mut::<Schedules>()
            .remove(FixedUpdate)
            .expect("FixedUpdate");
        schedule
            .remove_systems_in_set(
                ObservationExportSet,
                world,
                bevy_ecs::schedule::ScheduleCleanupPolicy::RemoveSetAndSystems,
            )
            .expect("remove observation export for direct-state witness");
        world.resource_mut::<Schedules>().insert(schedule);
        sim
    }

    fn build(config: EpisodeConfig, manual_step: bool) -> Sim {
        Sim::build_spectated(config, manual_step, None)
    }

    /// As `new`, with `pad` extra resources inserted before Startup. Each
    /// resource is an entity with an archetype of its own, so the padding
    /// shifts the ids of every world archetype, and with them the order in
    /// which a query that matches several archetypes in one pass visits
    /// them.
    fn padded(config: EpisodeConfig, pad: usize) -> Sim {
        Sim::build_full(config, false, None, pad)
    }

    /// As `build`, with the spectator stream registered as the binary does
    /// when `spectate_every` is given. The sink has no socket and keeps
    /// what it sends in `captured`.
    fn build_spectated(
        config: EpisodeConfig,
        manual_step: bool,
        spectate_every: Option<u32>,
    ) -> Sim {
        Sim::build_full(config, manual_step, spectate_every, 0)
    }

    fn build_full(
        config: EpisodeConfig,
        manual_step: bool,
        spectate_every: Option<u32>,
        pad: usize,
    ) -> Sim {
        let dir = tempfile::tempdir().expect("tempdir");
        let endpoint = |kind: &str| Some(format!("ipc://{}/{kind}", dir.path().display()));
        let overrides = net::EndpointOverrides {
            obs: endpoint("obs"),
            act: endpoint("act"),
            state: endpoint("state"),
            ctrl: endpoint("ctrl"),
        };
        let (sockets, endpoints) =
            net::create_zmq_sockets(net::EndpointMode::Auto, false, &overrides)
                .expect("sockets bind");
        let agents = config.agents.count as usize;
        let metrics = dir.path().join("metrics.bin");

        let mut app = App::new();
        insert_padding(&mut app, pad);
        app.insert_resource(net::AgentRegistry::new(config.agents.count));
        insert_sim_resources(&mut app, config, false, manual_step);
        app.insert_resource(sockets);
        app.insert_resource(endpoints);
        app.insert_resource(thaw_sim::scoring::MetricsLog::new(&metrics).expect("metrics log"));
        add_sim_systems(&mut app);
        if let Some(every) = spectate_every {
            add_spectator_systems(
                &mut app,
                spectator::SpectatorSink::new(None, false, every, "test".into()),
            );
        }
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
        Sim {
            app,
            act,
            obs,
            ctrl,
            agents,
            metrics,
            _ctx: ctx,
            _dir: dir,
        }
    }

    fn world(&mut self) -> &mut World {
        self.app.world_mut()
    }

    /// Send one control request and run the Update schedule, as the app
    /// loop does, until the reply arrives.
    fn control(&mut self, request: &thaw_protocol::ControlRequest) -> Vec<u8> {
        self.ctrl
            .send(rmp_serde::to_vec_named(request).unwrap(), 0)
            .expect("send control request");
        for _ in 0..500 {
            self.world().run_schedule(Update);
            if self.ctrl.poll(zmq::POLLIN, 5).expect("poll") > 0 {
                return self.ctrl.recv_bytes(0).expect("reply");
            }
        }
        panic!("no reply to {request:?}");
    }

    fn tick_now(&mut self) -> u64 {
        self.app.world().resource::<SimClock>().tick
    }

    /// Run one tick with `actions` delivered before it starts. Returns the
    /// observation messages the tick published, in order.
    fn tick(&mut self, actions: &[(u32, Action)]) -> Vec<Vec<u8>> {
        let use_json = self.app.world().resource::<ZmqSockets>().use_json;
        for (agent, action) in actions {
            let mut message = agent.to_le_bytes().to_vec();
            if use_json {
                message.extend(serde_json::to_vec(action).expect("action encodes"));
            } else {
                message.extend(rmp_serde::to_vec(action).expect("action encodes"));
            }
            self.act.send(message, 0).expect("send action");
        }
        if !actions.is_empty() {
            let ready = self
                .app
                .world()
                .resource::<ZmqSockets>()
                .act_pull
                .poll(zmq::POLLIN, 3000)
                .expect("poll");
            assert!(ready > 0, "actions did not arrive");
            std::thread::sleep(Duration::from_millis(20));
        }
        self.world().run_schedule(FixedUpdate);
        let tick = self.tick_now();
        for (agent, action) in actions {
            if matches!(
                action,
                Action::PublishRoute { .. } | Action::SendMessage { .. }
            ) {
                // These are side actions and leave work timestamps alone.
                continue;
            }
            let stamped = self.stamp(*agent);
            assert_eq!(stamped, tick, "agent {agent}'s action landed late");
        }
        let mut messages = Vec::new();
        while messages.len() < self.agents {
            let message = self.obs.recv_bytes(0).expect("observation arrives");
            let obs_tick = u64::from_le_bytes(message[4..12].try_into().unwrap());
            if obs_tick == tick {
                messages.push(message);
            }
        }
        messages
    }

    fn stamp(&mut self, agent: u32) -> u64 {
        let world = self.world();
        let mut query = world.query::<(&AgentId, &ActionTimestamp)>();
        query
            .iter(world)
            .find(|(id, _)| id.0 == agent)
            .map(|(_, stamp)| stamp.0)
            .expect("agent exists")
    }

    /// Run ticks until `until`, taking actions from `script`. Returns, per
    /// tick, the world's canonical snapshot bytes and the observations.
    fn run(&mut self, script: &Script, until: u64) -> Trace {
        let mut trace = Vec::new();
        while self.tick_now() < until {
            let next = self.tick_now() + 1;
            let actions = script.get(&next).cloned().unwrap_or_default();
            let observations = self.tick(&actions);
            let state = save_world(self.world()).expect("save").canonical_bytes();
            trace.push((next, state, observations));
        }
        trace
    }

    /// The metrics records for ticks after `after`, wall clock removed.
    fn metrics_after(&self, after: u64) -> Vec<serde_json::Value> {
        let bytes = std::fs::read(&self.metrics).expect("metrics log");
        let mut records = Vec::new();
        let mut at = 0;
        while at + 4 <= bytes.len() {
            let len = u32::from_le_bytes(bytes[at..at + 4].try_into().unwrap()) as usize;
            let record: thaw_sim::scoring::TickMetrics =
                rmp_serde::from_slice(&bytes[at + 4..at + 4 + len]).expect("record");
            at += 4 + len;
            if record.tick > after {
                let mut value = serde_json::to_value(&record).unwrap();
                value.as_object_mut().unwrap().remove("wall_time_ms");
                records.push(value);
            }
        }
        records
    }

    /// Per entity (keyed by its shape and row), the names of its components.
    fn component_sets(&mut self) -> BTreeMap<(String, usize), BTreeSet<String>> {
        let world = self.world();
        let is_resource = world.component_id::<bevy_ecs::resource::IsResource>();
        let mut sets = BTreeMap::new();
        let mut query = world.query::<(Entity, Option<&AgentId>)>();
        let entities: Vec<Entity> = query.iter(world).map(|(e, _)| e).collect();
        let mut rows: BTreeMap<Vec<String>, usize> = BTreeMap::new();
        for entity in entities {
            let entity_ref = world.entity(entity);
            let archetype = entity_ref.archetype();
            if is_resource.is_some_and(|id| archetype.contains(id)) {
                continue;
            }
            let names: BTreeSet<String> = archetype
                .components()
                .iter()
                .map(|id| world.components().get_name(*id).unwrap().to_string())
                .collect();
            if !names.iter().any(|n| n.starts_with("thaw_sim::")) {
                continue;
            }
            let key: Vec<String> = names.iter().cloned().collect();
            let row = rows.entry(key.clone()).or_insert(0);
            sets.insert((key.join(","), *row), names);
            *row += 1;
        }
        sets
    }
}

/// Scripted actions for latstress_1x: agent 0 works zone 2, agent 1 zone 3,
/// each gathering every 4 ticks for a while, then both return, and later
/// head out again. Node ids are read from the world.
fn latstress_script(sim: &mut Sim) -> Script {
    let world = sim.world();
    let mut query = world.query::<(&ResourceNodeId, &CurrentZone)>();
    let mut nodes: Vec<(u32, u32)> = query.iter(world).map(|(n, z)| (z.0.0, n.0)).collect();
    nodes.sort();
    let node_in = |zone: u32| {
        nodes
            .iter()
            .find(|(z, _)| *z == zone)
            .map(|(_, n)| u64::from(*n))
            .expect("a node in the zone")
    };
    let to = |x: f32, y: f32| Action::Move {
        target: thaw_sim::config::Position2D { x, y },
    };
    let mut script = Script::new();
    script.insert(1, vec![(0, to(-80.0, 0.0)), (1, to(90.0, 30.0))]);
    let mut tick = 15;
    while tick < 70 {
        script.insert(
            tick,
            vec![
                (
                    0,
                    Action::Gather {
                        resource_node: node_in(2),
                    },
                ),
                (
                    1,
                    Action::Gather {
                        resource_node: node_in(3),
                    },
                ),
            ],
        );
        tick += 4;
    }
    script.insert(72, vec![(0, to(0.0, 0.0)), (1, to(0.0, 0.0))]);
    // Process and deposit at the outpost (station and target 0).
    for slot in 0..4usize {
        let start = 84 + 12 * slot as u64;
        let process = Action::Process {
            input_slot: slot,
            station: 0,
            building_material: false,
            recipe_id: None,
        };
        script.insert(start, vec![(0, process.clone()), (1, process)]);
        let deposit = Action::Deposit { target: 0, slot };
        script.insert(start + 7, vec![(0, deposit.clone()), (1, deposit)]);
    }
    script.insert(140, vec![(0, to(180.0, 30.0))]);
    script.insert(150, vec![(1, to(-120.0, 60.0))]);
    for tick in (185..260).step_by(5) {
        script.insert(
            tick,
            vec![
                (
                    0,
                    Action::Gather {
                        resource_node: node_in(4),
                    },
                ),
                (
                    1,
                    Action::Gather {
                        resource_node: node_in(1),
                    },
                ),
            ],
        );
    }
    script
}

fn assert_same_continuation(label: &str, a: &Trace, b: &Trace) {
    assert_eq!(a.len(), b.len(), "{label}: tick counts differ");
    for ((tick_a, state_a, obs_a), (tick_b, state_b, obs_b)) in a.iter().zip(b) {
        assert_eq!(tick_a, tick_b);
        assert!(
            state_a == state_b,
            "{label}: world state differs at tick {tick_a}"
        );
        assert!(
            obs_a == obs_b,
            "{label}: observations differ at tick {tick_a}"
        );
    }
}

fn shapes_of(snapshot: &WorldSnapshot) -> BTreeMap<&'static str, usize> {
    let e = &snapshot.entities;
    BTreeMap::from([
        ("zones", e.zones.len()),
        ("routes", e.routes.len()),
        ("agents", e.agents.len()),
        ("acting_agents", e.acting_agents.len()),
        ("resource_nodes", e.resource_nodes.len()),
        ("outposts", e.outposts.len()),
        ("fauna", e.fauna.len()),
        ("repellable_fauna", e.repellable_fauna.len()),
    ])
}

/// Save at tick `n`, run `m` more ticks, then restore the snapshot into a
/// fresh app and into the same app, run the same `m` ticks in each, and
/// compare all three continuations.
#[derive(Resource)]
struct Pad<const N: usize>;

fn insert_padding(app: &mut App, pad: usize) {
    for i in 0..pad {
        match i {
            0 => app.insert_resource(Pad::<0>),
            1 => app.insert_resource(Pad::<1>),
            2 => app.insert_resource(Pad::<2>),
            3 => app.insert_resource(Pad::<3>),
            4 => app.insert_resource(Pad::<4>),
            _ => panic!("at most 5 padding resources"),
        };
    }
}

fn check_restore(config: EpisodeConfig, n: u64, m: u64, script_for: fn(&mut Sim) -> Script) {
    check_restore_padded(config, n, m, script_for, 0);
}

fn check_restore_padded(
    config: EpisodeConfig,
    n: u64,
    m: u64,
    script_for: fn(&mut Sim) -> Script,
    pad: usize,
) {
    let mut original = Sim::padded(config.clone(), pad);
    let script = script_for(&mut original);
    original.run(&script, n);
    let snapshot = save_world(original.world()).expect("save");
    let bytes = snapshot.to_bytes();
    let components_at_save = original.component_sets();
    let continued = original.run(&script, n + m);
    let metrics_original = original.metrics_after(n);

    // A fresh process: nothing but Startup has run.
    let mut fresh = Sim::padded(config, pad);
    load_world(fresh.world(), &WorldSnapshot::from_bytes(&bytes).unwrap()).expect("load");
    assert_eq!(fresh.tick_now(), n);
    assert_eq!(
        fresh.component_sets(),
        components_at_save,
        "the restored entities do not carry the same components"
    );
    let resaved = save_world(fresh.world()).expect("save after load");
    assert!(
        resaved.canonical_bytes() == snapshot.canonical_bytes(),
        "save, load and save again changed the snapshot"
    );
    assert_eq!(resaved.archetype_order, snapshot.archetype_order);
    let restored = fresh.run(&script, n + m);
    assert_same_continuation("fresh restore", &continued, &restored);
    assert_eq!(
        fresh.metrics_after(n),
        metrics_original,
        "metrics records differ"
    );

    // The same app, rewound.
    load_world(original.world(), &snapshot).expect("load into the same world");
    let rewound = original.run(&script, n + m);
    assert_same_continuation("same-world restore", &continued, &rewound);
}

#[test]
fn declared_plague_restores_across_its_fire_tick() {
    let mut config = load_config("deplete_1x");
    config.disasters[0].trigger = thaw_sim::config::DisasterTrigger::AtTick { tick: 4 };
    check_restore(config, 3, 3, |_| Script::new());
}

fn resource_trigger_config() -> EpisodeConfig {
    let mut config = load_config("level0_1x");
    config.agents.spawn_zone = 1;
    config.params.gather_duration = 2;
    config.disasters = vec![thaw_sim::config::DisasterSchedule {
        id: 70,
        trigger: thaw_sim::config::DisasterTrigger::WhenResourceBelow {
            zone: 1,
            resource_type: "geothermal_ore".into(),
            below_fraction: 0.99,
        },
        effect: thaw_sim::config::DisasterEffect::ResourceBoom {
            zones: vec![1],
            resource_type: "cryo_crystal".into(),
            quantity: 25.0,
            quality: 0.8,
        },
        enabled: true,
    }];
    config
}

fn resource_trigger_script(sim: &mut Sim) -> Script {
    let world = sim.world();
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let node = nodes
        .iter(world)
        .find(|(_, zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
        .map(|(id, _, _)| u64::from(id.0))
        .expect("configured ore node exists");
    BTreeMap::from([(
        2,
        vec![(
            0,
            Action::Gather {
                resource_node: node,
            },
        )],
    )])
}

#[test]
fn gathering_can_trigger_a_resource_boom_and_the_fork_replays() {
    let config = resource_trigger_config();
    let mut sim = Sim::new(config.clone());
    sim.run(&Script::new(), 8);
    assert!(
        !sim.world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&70)
    );

    let mut sim = Sim::new(config.clone());
    let script = resource_trigger_script(&mut sim);
    sim.run(&script, 8);
    assert_eq!(sim.world().resource::<DisasterTracker>().fired.len(), 1);
    let world = sim.world();
    let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
    assert!(nodes.iter(world).any(|(zone, kind, quantity)| {
        zone.0.0 == 1 && kind.0 == ResourceType::CryoCrystal && quantity.max == 25.0
    }));

    check_restore(config, 1, 7, resource_trigger_script);
}

#[test]
fn resource_boom_updates_stock_for_later_threshold_schedule() {
    use thaw_sim::config::{DisasterEffect, DisasterSchedule, DisasterTrigger};

    let mut config = load_config("level0_1x");
    config.disasters = vec![
        DisasterSchedule {
            id: 71,
            trigger: DisasterTrigger::AtTick { tick: 1 },
            effect: DisasterEffect::ResourceBoom {
                zones: vec![1],
                resource_type: "geothermal_ore".into(),
                quantity: 25.0,
                quality: 0.8,
            },
            enabled: true,
        },
        DisasterSchedule {
            id: 72,
            trigger: DisasterTrigger::WhenResourceBelow {
                zone: 1,
                resource_type: "geothermal_ore".into(),
                below_fraction: 0.2,
            },
            effect: DisasterEffect::ResourceBoom {
                zones: vec![1],
                resource_type: "cryo_crystal".into(),
                quantity: 10.0,
                quality: 0.8,
            },
            enabled: true,
        },
        DisasterSchedule {
            id: 73,
            trigger: DisasterTrigger::AllOf {
                conditions: vec![
                    DisasterTrigger::AtTick { tick: 2 },
                    DisasterTrigger::WhenResourceBelow {
                        zone: 1,
                        resource_type: "geothermal_ore".into(),
                        below_fraction: 0.2,
                    },
                ],
            },
            effect: DisasterEffect::ResourceBoom {
                zones: vec![1],
                resource_type: "cryo_crystal".into(),
                quantity: 10.0,
                quality: 0.8,
            },
            enabled: true,
        },
    ];

    let mut sim = Sim::new(config);
    {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &mut ResourceQuantity)>();
        let (_, _, mut stock) = nodes
            .iter_mut(world)
            .find(|(zone, kind, _)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
            .expect("configured geothermal node in zone 1");
        stock.current = 0.0;
    }

    sim.run(&Script::new(), 2);
    let fired = &sim.world().resource::<DisasterTracker>().fired;
    assert_eq!(fired.get(&71), Some(&1), "the first event should add stock");
    assert_eq!(
        fired.get(&72),
        Some(&1),
        "the later same-tick threshold still sees pre-deferred stock"
    );
    assert_eq!(
        fired.get(&73),
        None,
        "the tick-two threshold should see the node spawned on tick one"
    );
    let world = sim.world();
    let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
    let stock: f32 = nodes
        .iter(world)
        .filter(|(zone, kind, _)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
        .map(|(_, _, quantity)| quantity.current)
        .sum();
    assert!(
        (25.0..25.1).contains(&stock),
        "unexpected live stock: {stock}"
    );
}

#[test]
fn carried_raw_decay_changes_a_free_episode_and_restores_mid_trip() {
    let mut control_config = load_config("level0_1x");
    control_config.agents.spawn_zone = 1;
    control_config.params.gather_duration = 2;
    let mut decay_config = control_config.clone();
    decay_config.params.carried_raw_decay_ticks = Some(2);

    let mut control = Sim::new(control_config);
    let control_script = resource_trigger_script(&mut control);
    let control_trace = control.run(&control_script, 10);

    let mut decaying = Sim::new(decay_config.clone());
    let decay_script = resource_trigger_script(&mut decaying);
    let decay_trace = decaying.run(&decay_script, 10);

    let seat = |trace: &Trace, tick: u64, seat_id: u32| -> serde_json::Value {
        let (_, _, messages) = trace.iter().find(|(t, _, _)| *t == tick).unwrap();
        let message = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == seat_id)
            .unwrap();
        rmp_serde::from_slice(&message[12..]).unwrap()
    };
    let control_last = seat(&control_trace, 10, 0);
    let decay_last = seat(&decay_trace, 10, 0);
    // The compact observation wire is positional: self state is field 2,
    // its inventory field 13, and each slot's quantity field 2.
    let control_quantity = control_last[2][13][0][2].as_u64().unwrap();
    let decay_quantity = decay_last[2][13][0][2].as_u64().unwrap();
    assert!(control_quantity > decay_quantity);
    assert!(decay_trace.iter().any(|(tick, _, _)| {
        seat(&decay_trace, *tick, 0)[13]
            .as_array()
            .unwrap()
            .iter()
            .any(|event| event["event_type"] == "inventory_decayed" && event["data"]["agent"] == 0)
    }));
    assert!(control_trace.iter().all(|(tick, _, _)| {
        seat(&control_trace, *tick, 0)[13]
            .as_array()
            .unwrap()
            .iter()
            .all(|event| event["event_type"] != "inventory_decayed")
    }));
    assert!(decay_trace.iter().all(|(tick, _, _)| {
        seat(&decay_trace, *tick, 1)[13]
            .as_array()
            .unwrap()
            .iter()
            .all(|event| event["event_type"] != "inventory_decayed")
    }));

    check_restore(decay_config, 5, 5, resource_trigger_script);
}

#[test]
fn processing_pollution_runs_through_production_cleanup_and_snapshot_restore() {
    let config = load_config("processing_pollution_dev");
    assert_eq!(
        crate::net::protocol::registration_response_from_config(&config)
            .episode
            .params
            .processing_pollution_per_unit,
        Some(0.2)
    );
    let load_cryo = |sim: &mut Sim| {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let (_, mut inventory) = agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .expect("scientist 0");
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::CryoCrystal,
            quantity: 5,
            quality: 1.0,
        });
    };

    let mut ordinary = Sim::new(load_config("deliver_goods_dev"));
    assert!(!ordinary.world().contains_resource::<ExtractionPollution>());

    let mut cancelled = Sim::new(config.clone());
    load_cryo(&mut cancelled);
    let interrupted_process = Script::from([
        (
            1,
            vec![(
                0,
                Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                    recipe_id: None,
                },
            )],
        ),
        (2, vec![(0, Action::Noop)]),
    ]);
    cancelled.run(&interrupted_process, 3);
    assert_eq!(
        cancelled.world().resource::<ExtractionPollution>().level(0),
        0.0,
        "interrupted work must not create a processing byproduct"
    );

    let mut sim = Sim::new(config.clone());
    load_cryo(&mut sim);
    let world = sim.world();
    let xeno_node = {
        let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
        nodes
            .iter(world)
            .find(|(_, zone, kind)| zone.0.0 == 0 && kind.0 == ResourceType::XenofloraSample)
            .map(|(id, _, _)| u64::from(id.0))
            .expect("example has xenoflora beside the outpost")
    };
    let process = Script::from([(
        1,
        vec![(
            0,
            Action::Process {
                input_slot: 0,
                station: 0,
                building_material: false,
                recipe_id: None,
            },
        )],
    )]);
    let process_trace = sim.run(&process, 3);
    assert!((sim.world().resource::<ExtractionPollution>().level(0) - 0.6).abs() < 1e-6);
    let fuel_quantity = {
        let mut agents = sim.world().query::<(&AgentId, &Inventory)>();
        let (_, inventory) = agents.iter(sim.world()).find(|(id, _)| id.0 == 0).unwrap();
        inventory
            .slots
            .iter()
            .flatten()
            .find(|item| item.item_type == ItemType::FuelRod)
            .map(|item| item.quantity)
            .expect("successful processing produces fuel")
    };
    assert_eq!(fuel_quantity, 3);
    let filter_after_processing = {
        let mut outposts = sim.world().query_filtered::<&Biofilter, With<Outpost>>();
        outposts.iter(sim.world()).next().unwrap().buffer
    };
    assert!(
        filter_after_processing < 100.0,
        "pollution adds filter load"
    );

    let visible_pollution = |trace: &Trace, tick: u64| {
        let message = trace
            .iter()
            .find(|row| row.0 == tick)
            .unwrap()
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let payload: Observation = rmp_serde::from_slice(&message[12..]).unwrap();
        payload
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == 0)
            .unwrap()
            .extraction_pollution
            .unwrap()
    };
    assert!((visible_pollution(&process_trace, 3) - 0.6).abs() < 1e-6);

    let snapshot = save_world(sim.world()).unwrap();
    let cleanup = Script::from([
        (
            4,
            vec![(
                0,
                Action::Gather {
                    resource_node: xeno_node,
                },
            )],
        ),
        (
            7,
            vec![(
                0,
                Action::Gather {
                    resource_node: xeno_node,
                },
            )],
        ),
        (
            10,
            vec![(
                0,
                Action::Gather {
                    resource_node: xeno_node,
                },
            )],
        ),
        (13, vec![(0, Action::Deposit { target: 0, slot: 1 })]),
    ]);
    let expected = sim.run(&cleanup, 30);
    assert!((visible_pollution(&expected, 6) - 0.35).abs() < 1e-6);
    assert!((visible_pollution(&expected, 9) - 0.1).abs() < 1e-6);
    assert_eq!(visible_pollution(&expected, 12), 0.0);
    let outcome = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(outcome.outcome, "win");

    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&cleanup, 30), expected);
}

fn extraction_pollution_config(enabled: bool) -> EpisodeConfig {
    let mut config = load_config("level0_1x");
    config.agents.spawn_zone = 1;
    config.agents.perception_range = 50.0;
    config.params.gather_duration = 2;
    if enabled {
        config.params.extraction_pollution_per_gather = Some(0.5);
    }
    config
}

fn extraction_pollution_script(sim: &mut Sim) -> Script {
    let world = sim.world();
    let mut query = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let mut node = |kind| {
        query
            .iter(world)
            .find(|(_, zone, node_type)| zone.0.0 == 1 && node_type.0 == kind)
            .map(|(id, _, _)| u64::from(id.0))
            .unwrap()
    };
    BTreeMap::from([
        (
            1,
            vec![(
                0,
                Action::Gather {
                    resource_node: node(ResourceType::GeothermalOre),
                },
            )],
        ),
        (
            4,
            vec![(
                0,
                Action::Gather {
                    resource_node: node(ResourceType::XenofloraSample),
                },
            )],
        ),
    ])
}

#[test]
fn ore_pollution_drains_biofilter_and_xenoflora_cleans_it_after_restore() {
    let mut polluted = Sim::new(extraction_pollution_config(true));
    let script = extraction_pollution_script(&mut polluted);
    let polluted_trace = polluted.run(&script, 8);

    let mut clean = Sim::new(extraction_pollution_config(false));
    let clean_script = extraction_pollution_script(&mut clean);
    let clean_trace = clean.run(&clean_script, 8);
    struct PollutionSeatView {
        zones: Vec<(u32, Option<f64>)>,
        biofilter_buffer: f64,
    }
    let observation = |trace: &Trace, tick: u64, seat: u32| -> PollutionSeatView {
        let bytes = trace
            .iter()
            .find(|row| row.0 == tick)
            .unwrap()
            .2
            .iter()
            .find(|bytes| u32::from_le_bytes(bytes[..4].try_into().unwrap()) == seat)
            .unwrap();
        // Existing compact observations are positional MessagePack. Their
        // skipped AgentLocationInfo fields prevent direct Observation decode.
        // Keep all wire offsets here and assert both known zone shapes.
        const VISIBLE_ZONES: usize = 6;
        const BASE_STATUS: usize = 11;
        const ZONE_ID: usize = 0;
        const ZONE_POLLUTION: usize = 6;
        const BASE_BIOFILTER: usize = 3;
        const SUBSYSTEM_BUFFER: usize = 0;
        let payload: serde_json::Value = rmp_serde::from_slice(&bytes[12..]).unwrap();
        let fields = payload.as_array().expect("positional observation");
        let zones = fields[VISIBLE_ZONES]
            .as_array()
            .expect("visible zones")
            .iter()
            .map(|zone| {
                let zone = zone.as_array().expect("positional visible zone");
                assert!(matches!(zone.len(), 6 | 7));
                (
                    zone[ZONE_ID].as_u64().unwrap() as u32,
                    zone.get(ZONE_POLLUTION)
                        .map(|level| level.as_f64().unwrap()),
                )
            })
            .collect();
        PollutionSeatView {
            zones,
            biofilter_buffer: fields[BASE_STATUS][BASE_BIOFILTER][SUBSYSTEM_BUFFER]
                .as_f64()
                .unwrap(),
        }
    };
    let at_three = observation(&polluted_trace, 3, 0);
    let at_six = observation(&polluted_trace, 6, 0);
    assert_eq!(at_three.zones, vec![(1, Some(0.5))]);
    assert_eq!(at_six.zones, vec![(1, Some(0.0))]);
    let clean_at_three = observation(&clean_trace, 3, 0);
    assert_eq!(clean_at_three.zones, vec![(1, None)]);
    assert!(at_three.biofilter_buffer < clean_at_three.biofilter_buffer);
    let buffer = |trace: &Trace, tick| observation(trace, tick, 0).biofilter_buffer;
    let cleaned_drain = buffer(&polluted_trace, 6) - buffer(&polluted_trace, 7);
    let clean_drain = buffer(&clean_trace, 6) - buffer(&clean_trace, 7);
    assert!((cleaned_drain - clean_drain).abs() < 1e-5);

    // A distant seat receives no local pollution value even while the
    // public outpost buffer reflects the added filtration load.
    let mut private = Sim::new(extraction_pollution_config(true));
    {
        let world = private.world();
        let mut query = world.query::<(
            &AgentId,
            &mut Position,
            &mut CurrentZone,
            &mut AgentLocation,
        )>();
        let (_, mut position, mut zone, mut location) =
            query.iter_mut(world).find(|(id, ..)| id.0 == 1).unwrap();
        position.0 = thaw_sim::config::Position2D { x: 0.0, y: 0.0 };
        zone.0 = ZoneId(0);
        *location = AgentLocation::InZone(ZoneId(0));
    }
    let private_script = extraction_pollution_script(&mut private);
    let private_trace = private.run(&private_script, 3);
    let far_view = observation(&private_trace, 3, 1);
    assert!(far_view.zones.iter().all(|zone| zone.0 != 1));

    check_restore(
        extraction_pollution_config(true),
        3,
        5,
        extraction_pollution_script,
    );
}

#[test]
fn scheduled_pollution_cleanup_fires_on_its_tick_and_restores_exactly() {
    let config = load_config("pollution_cleanup_event_dev");
    let mut sim = Sim::new(config.clone());
    let geothermal = {
        let world = sim.world();
        let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
        nodes
            .iter(world)
            .find(|(_, zone, kind)| zone.0.0 == 0 && kind.0 == ResourceType::GeothermalOre)
            .map(|(id, _, _)| u64::from(id.0))
            .expect("example has geothermal ore beside the outpost")
    };
    let gather = Script::from([(
        1,
        vec![(
            0,
            Action::Gather {
                resource_node: geothermal,
            },
        )],
    )]);
    let before_event = sim.run(&gather, 7);
    assert_eq!(sim.world().resource::<ExtractionPollution>().level(0), 0.25);
    assert!(
        !sim.world()
            .resource::<DisasterTracker>()
            .fired
            .contains_key(&1)
    );

    let visible_pollution = |trace: &Trace, tick: u64| {
        let message = trace
            .iter()
            .find(|row| row.0 == tick)
            .unwrap()
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let observation: Observation = rmp_serde::from_slice(&message[12..]).unwrap();
        observation
            .visible_zones
            .iter()
            .find(|zone| zone.zone_id == 0)
            .unwrap()
            .extraction_pollution
            .unwrap()
    };
    assert!((visible_pollution(&before_event, 7) - 0.25).abs() < 1e-6);

    let snapshot = save_world(sim.world()).unwrap();
    let empty = Script::new();
    let continued = sim.run(&empty, 20);
    assert!((sim.world().resource::<ExtractionPollution>().level(0) - 0.05).abs() < 1e-6);
    assert!((visible_pollution(&continued, 8) - 0.05).abs() < 1e-6);
    assert_eq!(
        sim.world().resource::<DisasterTracker>().fired.get(&1),
        Some(&8)
    );

    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&empty, 20), continued);
}

#[test]
fn pollution_signal_loss_configuration_and_state_restore_exactly() {
    let mut config = load_config("level0_1x");
    config.params.extraction_pollution_per_gather = Some(0.5);
    config.params.pollution_signal_loss = Some(0.7);
    let mut original = Sim::new(config.clone());
    original
        .world()
        .resource_mut::<ExtractionPollution>()
        .change(0, 0.8);
    original.tick(&[]);
    let snapshot = save_world(original.world()).unwrap();
    let expected = original.run(&Script::new(), 4);

    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), expected);
    assert_eq!(
        restored.world().resource::<ExtractionPollution>().level(0),
        0.8
    );
}

fn raw_cache_config(slots: u32) -> EpisodeConfig {
    let mut config = load_config("level0_1x");
    let resource_zone = config
        .map
        .zones
        .iter()
        .find(|zone| zone.zone_id == 1)
        .unwrap();
    config.outpost.zone_id = 1;
    config.outpost.position = resource_zone.position;
    config.outpost.raw_cache_slots = slots;
    config.agents.spawn_zone = 1;
    config.params.gather_duration = 2;
    config.params.process_duration = 2;
    config.fauna.natural_spawns = false;
    config
}

fn raw_cache_script(sim: &mut Sim) -> Script {
    let world = sim.world();
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let ore = nodes
        .iter(world)
        .find(|(_, zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
        .unwrap()
        .0
        .0 as u64;
    BTreeMap::from([
        (1, vec![(0, Action::Gather { resource_node: ore })]),
        (4, vec![(0, Action::StoreRaw { slot: 0 })]),
        (5, vec![(1, Action::TakeRaw { cache_slot: 0 })]),
        (
            6,
            vec![(
                1,
                Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                    recipe_id: None,
                },
            )],
        ),
        (9, vec![(1, Action::Deposit { target: 0, slot: 1 })]),
    ])
}

#[test]
fn outpost_raw_cache_handoff_and_restore() {
    let config = raw_cache_config(1);
    let mut sim = Sim::new(config.clone());
    let script = raw_cache_script(&mut sim);
    let trace = sim.run(&script, 10);
    let observation = |tick: u64, agent: u32| -> Observation {
        let messages = &trace.iter().find(|row| row.0 == tick).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    assert!(observation(1, 0).raw_cache.is_some());
    let cached = observation(4, 1).raw_cache.unwrap().slots[0].clone();
    assert_eq!(cached.item_type.as_deref(), Some("GeothermalOre"));
    assert_eq!(observation(4, 1).available_actions.can_take_raw, vec![0]);
    assert!(
        observation(5, 1).raw_cache.unwrap().slots[0]
            .item_type
            .is_none()
    );
    let withdrawn = observation(5, 1).self_state.unwrap().inventory[0].clone();
    assert_eq!(withdrawn.item_type.as_deref(), Some("GeothermalOre"));
    assert_eq!(withdrawn.quantity, cached.quantity);
    assert_eq!(withdrawn.quality, cached.quality);
    assert_eq!(
        observation(9, 1).last_action_outcome.unwrap().result,
        "success"
    );
    check_restore(config, 4, 6, raw_cache_script);
}

fn raw_cache_unit_limited_script(sim: &mut Sim) -> Script {
    let mut script = raw_cache_script(sim);
    script
        .get_mut(&5)
        .unwrap()
        .insert(0, (0, Action::StoreRaw { slot: 0 }));
    script
        .get_mut(&6)
        .unwrap()
        .insert(0, (0, Action::StoreRaw { slot: 0 }));
    script
}

#[test]
fn raw_cache_unit_limit_partially_stores_and_reopens_after_handoff() {
    let mut config = raw_cache_config(2);
    config.outpost.raw_cache_unit_capacity = Some(3);
    assert_eq!(
        thaw_sim::net::protocol::registration_response_from_config(&config)
            .episode
            .outpost
            .raw_cache_unit_capacity,
        Some(3)
    );
    let mut sim = Sim::new(config.clone());
    let script = raw_cache_unit_limited_script(&mut sim);
    let trace = sim.run(&script, 10);
    let observation = |tick: u64, agent: u32| -> Observation {
        let messages = &trace.iter().find(|row| row.0 == tick).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    let stored = observation(4, 0);
    assert_eq!(stored.self_state.unwrap().inventory[0].quantity, 2);
    let outcome = stored.last_action_outcome.unwrap();
    assert_eq!(outcome.result, "success");
    assert_eq!(outcome.action_submitted.action_type, "store_raw");
    assert!(outcome.detail.unwrap().contains("stored 3 raw units"));
    for agent in 0..2 {
        let view = observation(4, agent);
        assert_eq!(view.raw_cache.unwrap().slots[0].quantity, 3);
        assert!(view.available_actions.can_store_raw.is_empty());
    }
    assert_eq!(observation(4, 1).available_actions.can_take_raw, vec![0]);

    let blocked = observation(5, 0);
    assert_eq!(
        blocked.last_action_outcome.as_ref().unwrap().result,
        "failed_precondition"
    );
    assert_eq!(
        blocked
            .last_action_outcome
            .as_ref()
            .unwrap()
            .action_executed
            .action_type,
        "noop"
    );
    assert_eq!(
        blocked.last_action_outcome.unwrap().detail.as_deref(),
        Some("raw cache unit capacity reached")
    );
    assert_eq!(blocked.self_state.unwrap().inventory[0].quantity, 2);
    assert_eq!(blocked.available_actions.can_store_raw, vec![0]);
    let taken = observation(5, 1);
    assert_eq!(taken.self_state.unwrap().inventory[0].quantity, 3);
    assert_eq!(taken.last_action_outcome.unwrap().result, "success");
    assert_eq!(observation(6, 0).raw_cache.unwrap().slots[0].quantity, 2);
    assert_eq!(
        observation(9, 1).last_action_outcome.unwrap().result,
        "success"
    );
    check_restore(config, 4, 6, raw_cache_unit_limited_script);
}

fn direct_raw_script(sim: &mut Sim) -> Script {
    let world = sim.world();
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let ore = nodes
        .iter(world)
        .find(|(_, zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
        .unwrap()
        .0
        .0 as u64;
    BTreeMap::from([
        (1, vec![(0, Action::Gather { resource_node: ore })]),
        (4, vec![(0, Action::GiveRaw { target: 1, slot: 0 })]),
        (
            5,
            vec![(
                1,
                Action::Process {
                    input_slot: 0,
                    station: 0,
                    building_material: false,
                    recipe_id: None,
                },
            )],
        ),
        (8, vec![(1, Action::Deposit { target: 0, slot: 1 })]),
    ])
}

#[test]
fn direct_raw_handoff_is_filtered_and_replays_from_snapshot() {
    let mut config = raw_cache_config(0);
    config.params.direct_raw_handoff = true;
    config.params.carried_raw_decay_ticks = Some(10);
    let mut sim = Sim::new(config.clone());
    let script = direct_raw_script(&mut sim);
    let trace = sim.run(&script, 8);
    let observe = |tick: u64, agent: u32| -> Observation {
        let messages = &trace.iter().find(|row| row.0 == tick).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    let offers = &observe(3, 0).available_actions.can_give_raw;
    assert_eq!(offers.len(), 1);
    assert_eq!(offers[0].agent_id, 1);
    assert_eq!(offers[0].raw_inventory_slots, vec![0]);
    assert!(observe(3, 1).available_actions.can_give_raw.is_empty());
    let carried = observe(3, 0).self_state.unwrap().inventory[0].clone();
    let given = observe(4, 1).self_state.unwrap().inventory[0].clone();
    assert_eq!(given.item_type, carried.item_type);
    assert_eq!(given.quantity, carried.quantity);
    assert_eq!(given.quality, carried.quality);
    assert_eq!(observe(4, 0).last_action_outcome.unwrap().result, "success");
    assert!(
        observe(4, 0).self_state.unwrap().inventory[0]
            .item_type
            .is_none()
    );
    assert_eq!(observe(8, 1).last_action_outcome.unwrap().result, "success");
    check_restore(config, 3, 5, direct_raw_script);
}

#[test]
fn direct_raw_handoff_rejects_disabled_and_full_receiver() {
    let mut disabled = Sim::new(raw_cache_config(0));
    let disabled_script = direct_raw_script(&mut disabled);
    let disabled_trace = disabled.run(&disabled_script, 4);
    let legacy = |tick: u64, agent: u32| -> serde_json::Value {
        let messages = &disabled_trace.iter().find(|row| row.0 == tick).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    assert_eq!(legacy(4, 0)[3][3], "direct raw handoff disabled");
    assert!(legacy(4, 1)[2][13][0][1].is_null());

    let read = |trace: &Trace, tick: u64, agent: u32| -> Observation {
        let messages = &trace.iter().find(|row| row.0 == tick).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    let mut config = raw_cache_config(0);
    config.params.direct_raw_handoff = true;
    config.agents.inventory_slots = 1;
    let mut full = Sim::new(config);
    let world = full.world();
    let mut inventories = world.query::<(&AgentId, &mut Inventory)>();
    for (id, mut inventory) in inventories.iter_mut(world) {
        if id.0 == 1 {
            inventory.put(
                0,
                thaw_protocol::InventorySlot {
                    item_type: ItemType::HeatCell,
                    quantity: 1,
                    quality: 1.0,
                },
                0,
            );
        }
    }
    let full_script = direct_raw_script(&mut full);
    let full_trace = full.run(&full_script, 4);
    assert_eq!(
        read(&full_trace, 3, 0).available_actions.can_give_raw[0].agent_id,
        1
    );
    assert_eq!(
        read(&full_trace, 4, 0)
            .last_action_outcome
            .unwrap()
            .detail
            .as_deref(),
        Some("recipient inventory full")
    );
    assert_eq!(
        read(&full_trace, 4, 1).self_state.unwrap().inventory[0]
            .item_type
            .as_deref(),
        Some("HeatCell")
    );
    assert_eq!(
        read(&full_trace, 4, 0).self_state.unwrap().inventory[0]
            .item_type
            .as_deref(),
        Some("GeothermalOre")
    );
}

#[test]
fn direct_raw_handoff_resolves_contention_and_rejects_out_of_range() {
    let raw = thaw_protocol::InventorySlot {
        item_type: ItemType::GeothermalOre,
        quantity: 2,
        quality: 0.75,
    };
    let mut config = raw_cache_config(0);
    config.params.direct_raw_handoff = true;
    config.agents.count = 3;
    config.agents.inventory_slots = 1;
    let mut sim = Sim::new(config.clone());
    let world = sim.world();
    let mut inventories = world.query::<(&AgentId, &mut Inventory)>();
    for (id, mut inventory) in inventories.iter_mut(world) {
        if id.0 < 2 {
            inventory.put(0, raw.clone(), 0);
        }
    }
    let messages = sim.tick(&[
        (1, Action::GiveRaw { target: 2, slot: 0 }),
        (0, Action::GiveRaw { target: 2, slot: 0 }),
    ]);
    let read = |messages: &[Vec<u8>], agent: u32| -> Observation {
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    assert_eq!(
        read(&messages, 0).last_action_outcome.unwrap().result,
        "success"
    );
    assert_eq!(
        read(&messages, 1)
            .last_action_outcome
            .unwrap()
            .detail
            .as_deref(),
        Some("recipient inventory full")
    );
    assert_eq!(
        read(&messages, 2).self_state.unwrap().inventory[0].quantity,
        2
    );
    assert!(
        read(&messages, 0).self_state.unwrap().inventory[0]
            .item_type
            .is_none()
    );
    assert_eq!(
        read(&messages, 1).self_state.unwrap().inventory[0].quantity,
        2
    );

    config.agents.count = 2;
    let mut far = Sim::new(config);
    let world = far.world();
    let mut agents = world.query::<(&AgentId, &mut Inventory, &mut Position)>();
    for (id, mut inventory, mut pos) in agents.iter_mut(world) {
        if id.0 == 0 {
            inventory.put(0, raw.clone(), 0);
        } else {
            pos.0.x += 1000.0;
        }
    }
    let messages = far.tick(&[(0, Action::GiveRaw { target: 1, slot: 0 })]);
    assert_eq!(
        read(&messages, 0)
            .last_action_outcome
            .unwrap()
            .detail
            .as_deref(),
        Some("teammate is outside visible handoff range")
    );
    assert!(read(&messages, 0).available_actions.can_give_raw.is_empty());
    assert!(
        read(&messages, 1).self_state.unwrap().inventory[0]
            .item_type
            .is_none()
    );
}

#[test]
fn direct_raw_handoff_keeps_carried_decay_age() {
    let mut config = raw_cache_config(0);
    config.params.direct_raw_handoff = true;
    config.params.carried_raw_decay_ticks = Some(3);
    let mut sim = Sim::new(config);
    let mut script = direct_raw_script(&mut sim);
    script.remove(&5);
    script.remove(&8);
    let trace = sim.run(&script, 6);
    let quantity = |tick: u64| -> u32 {
        let messages = &trace.iter().find(|row| row.0 == tick).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == 1)
            .unwrap();
        let obs: Observation = rmp_serde::from_slice(&bytes[12..]).unwrap();
        obs.self_state.unwrap().inventory[0].quantity
    };
    assert_eq!(quantity(6) + 1, quantity(4));
}

fn raw_cache_spoilage_script(sim: &mut Sim) -> Script {
    let mut script = raw_cache_script(sim);
    script.remove(&5);
    script.remove(&6);
    script.remove(&9);
    script
}

#[test]
fn cached_raw_spoils_on_global_ticks_and_restores() {
    let mut enabled_config = raw_cache_config(1);
    enabled_config.outpost.raw_cache_spoilage_ticks = Some(2);
    let mut enabled = Sim::new(enabled_config.clone());
    let enabled_script = raw_cache_spoilage_script(&mut enabled);
    let enabled_trace = enabled.run(&enabled_script, 14);

    let mut disabled = Sim::new(raw_cache_config(1));
    let disabled_script = raw_cache_spoilage_script(&mut disabled);
    let disabled_trace = disabled.run(&disabled_script, 14);

    let observe = |trace: &Trace, tick: u64, agent: u32| -> Observation {
        let messages = &trace.iter().find(|row| row.0 == tick).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    let quantity = |trace: &Trace, tick, agent| {
        observe(trace, tick, agent).raw_cache.unwrap().slots[0].quantity
    };
    assert_eq!(quantity(&enabled_trace, 4, 0), 5);
    assert_eq!(quantity(&enabled_trace, 5, 1), 5);
    assert_eq!(quantity(&enabled_trace, 6, 0), 4);
    assert_eq!(quantity(&enabled_trace, 6, 1), 4);
    assert_eq!(quantity(&enabled_trace, 7, 1), 4);
    assert_eq!(quantity(&enabled_trace, 8, 1), 3);
    assert_eq!(quantity(&enabled_trace, 14, 0), 0);
    assert!(
        observe(&enabled_trace, 14, 1)
            .available_actions
            .can_take_raw
            .is_empty()
    );
    assert_eq!(quantity(&disabled_trace, 14, 1), 5);

    let mut withdrawn = Sim::new(enabled_config.clone());
    let mut take_on_pulse = raw_cache_spoilage_script(&mut withdrawn);
    take_on_pulse.insert(6, vec![(1, Action::TakeRaw { cache_slot: 0 })]);
    let withdrawal_trace = withdrawn.run(&take_on_pulse, 6);
    assert_eq!(
        observe(&withdrawal_trace, 6, 1)
            .self_state
            .unwrap()
            .inventory[0]
            .quantity,
        4
    );

    check_restore(enabled_config, 7, 7, raw_cache_spoilage_script);
}

#[test]
fn cached_raw_uses_item_shelf_life_and_restores_continuation() {
    let mut config = raw_cache_config(2);
    config.outpost.raw_cache_spoilage_ticks = Some(4);
    config
        .outpost
        .raw_cache_spoilage_by_item
        .insert(ItemType::GeothermalOre, 2);

    let mut original = Sim::new(config.clone());
    original.world().resource_mut::<RawCache>().slots = vec![
        Some(InventorySlot {
            item_type: ItemType::GeothermalOre,
            quantity: 5,
            quality: 1.0,
        }),
        Some(InventorySlot {
            item_type: ItemType::CryoCrystal,
            quantity: 5,
            quality: 0.8,
        }),
    ];
    original.run(&Script::new(), 2);
    let cache = original.world().resource::<RawCache>();
    assert_eq!(cache.slots[0].as_ref().unwrap().quantity, 4);
    assert_eq!(cache.slots[1].as_ref().unwrap().quantity, 5);

    let snapshot = save_world(original.world()).expect("save mixed cache");
    let expected = original.run(&Script::new(), 5);
    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).expect("restore mixed cache");
    assert_eq!(restored.run(&Script::new(), 5), expected);
    let cache = restored.world().resource::<RawCache>();
    assert_eq!(cache.slots[0].as_ref().unwrap().quantity, 3);
    assert_eq!(cache.slots[1].as_ref().unwrap().quantity, 4);
}

fn maintenance_config() -> EpisodeConfig {
    let mut config = raw_cache_config(0);
    config.outpost.maintenance_enabled = true;
    config.outpost.power.initial_buffer = 0.0;
    config.outpost.power.drain_rate = 0.0;
    config.params.process_duration = 1;
    config.params.repair_duration = 2;
    let mut crystal = config
        .resources
        .iter()
        .find(|resource| resource.resource_type == "cryo_crystal")
        .unwrap()
        .clone();
    crystal.zone_id = config.outpost.zone_id;
    crystal.requires_thaw_level = 0.0;
    config.resources.push(crystal);
    config
}

fn maintenance_script(sim: &mut Sim) -> Script {
    let world = sim.world();
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let mut node = |kind| {
        nodes
            .iter(world)
            .find(|(_, zone, resource)| zone.0.0 == 1 && resource.0 == kind)
            .unwrap()
            .0
            .0 as u64
    };
    BTreeMap::from([
        (
            1,
            vec![
                (
                    0,
                    Action::Gather {
                        resource_node: node(ResourceType::GeothermalOre),
                    },
                ),
                (
                    1,
                    Action::Gather {
                        resource_node: node(ResourceType::CryoCrystal),
                    },
                ),
            ],
        ),
        (
            4,
            vec![
                (
                    0,
                    Action::Process {
                        input_slot: 0,
                        station: 0,
                        building_material: true,
                        recipe_id: None,
                    },
                ),
                (
                    1,
                    Action::Process {
                        input_slot: 0,
                        station: 0,
                        building_material: false,
                        recipe_id: None,
                    },
                ),
            ],
        ),
        (8, vec![(1, Action::Deposit { target: 0, slot: 1 })]),
        (
            9,
            vec![(
                0,
                Action::Maintenance {
                    subsystem: "Power".into(),
                },
            )],
        ),
        (12, vec![(1, Action::Deposit { target: 0, slot: 1 })]),
    ])
}

fn pulse_recovery_config(enabled: bool) -> EpisodeConfig {
    let mut config = load_config("level0_1x");
    config.agents.spawn_zone = 1;
    config.params.gather_duration = 1;
    config.fauna.natural_spawns = false;
    let ore = config
        .resources
        .iter_mut()
        .find(|resource| resource.zone_id == 1 && resource.resource_type == "geothermal_ore")
        .unwrap();
    ore.quantity_max = 5.0;
    ore.regen_rate = 0.0;
    if enabled {
        ore.recovery_pulse = Some(thaw_sim::config::ResourceRecoveryPulse {
            interval_ticks: 4,
            amount: 7.0,
        });
    }
    config
}

#[test]
fn vein_shedding_changes_a_nearby_seat_and_restores_exactly() {
    let setup = |enabled| {
        let mut config = load_config("level0_1x");
        config.agents.spawn_zone = 1;
        config.agents.perception_range = 40.0;
        config.params.gather_duration = 1;
        config.fauna.natural_spawns = false;
        let ore = config
            .resources
            .iter_mut()
            .find(|resource| resource.zone_id == 1 && resource.resource_type == "geothermal_ore")
            .unwrap();
        ore.quantity_max = 5.0;
        ore.regen_rate = 0.0;
        ore.harvest_noise = 0.0;
        if enabled {
            ore.vein_shedding = Some(thaw_sim::config::VeinShedding {
                interval_ticks: 4,
                amount: 5.0,
            });
        }
        config
    };
    let observe = |messages: &[Vec<u8>]| -> serde_json::Value {
        let bytes = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    let mut active = Sim::new(setup(true));
    let mut control = Sim::new(setup(false));
    for _ in 0..3 {
        active.tick(&[]);
        control.tick(&[]);
    }
    let snapshot = save_world(active.world()).unwrap();
    let active_seat = observe(&active.tick(&[]));
    let control_seat = observe(&control.tick(&[]));
    assert_eq!(active_seat[8].as_array().unwrap().len(), 2);
    // Ordinary observations use positional MessagePack. The node fields are
    // id, position, type, quantity, quality, accessible, gatherer, zone.
    let active_node = active_seat[8]
        .as_array()
        .unwrap()
        .iter()
        .find(|node| node[2] == "GeothermalOre" && node[7] == 1)
        .unwrap();
    let node_id = active_node[0].as_u64().unwrap();
    let control_node = control_seat[8]
        .as_array()
        .unwrap()
        .iter()
        .find(|node| node[0] == node_id)
        .unwrap();
    assert_eq!(active_node[3], 0.0);
    assert_eq!(control_node[3], 5.0);

    let gather = [(
        0,
        Action::Gather {
            resource_node: node_id,
        },
    )];
    let active_after = observe(&active.tick(&gather));
    let control_after = observe(&control.tick(&gather));
    assert_eq!(active_after[3][2], "failed_precondition");
    assert!(matches!(
        control_after[3][2].as_str(),
        Some("started" | "success")
    ));

    let expected = active.run(&Script::new(), 7);
    let mut restored = Sim::new(setup(true));
    load_world(restored.world(), &snapshot).unwrap();
    let restored_seat = observe(&restored.tick(&[]));
    let restored_node = restored_seat[8]
        .as_array()
        .unwrap()
        .iter()
        .find(|node| node[0] == node_id)
        .unwrap();
    assert_eq!(restored_node[3], 0.0);
    restored.tick(&gather);
    assert_eq!(restored.run(&Script::new(), 7), expected);
}

fn pulse_recovery_script(sim: &mut Sim) -> Script {
    let world = sim.world();
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let ore = nodes
        .iter(world)
        .find(|(_, zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
        .unwrap()
        .0
        .0 as u64;
    BTreeMap::from([
        (1, vec![(0, Action::Gather { resource_node: ore })]),
        (5, vec![(0, Action::Gather { resource_node: ore })]),
    ])
}

#[test]
fn outpost_maintenance_repairs_dead_power_before_fuel_deposit_and_restores() {
    let config = maintenance_config();
    let mut sim = Sim::new(config.clone());
    {
        let world = sim.world();
        let mut outpost = world.query::<(&Outpost, &mut PowerGenerator)>();
        outpost.iter_mut(world).next().unwrap().1.health = 0.0;
    }
    let script = maintenance_script(&mut sim);
    let trace = sim.run(&script, 10);
    let observation = |tick: u64, agent: u32| -> Observation {
        let messages = &trace.iter().find(|row| row.0 == tick).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == agent)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    assert_eq!(
        observation(7, 0).available_actions.can_maintain,
        vec!["Power"]
    );
    assert!(observation(7, 1).available_actions.can_maintain.is_empty());
    assert!(observation(7, 1).available_actions.can_deposit.is_empty());
    assert_eq!(
        observation(8, 1).last_action_outcome.unwrap().result,
        "failed_precondition"
    );
    assert_eq!(
        observation(8, 1)
            .last_action_outcome
            .unwrap()
            .detail
            .as_deref(),
        Some("power subsystem has zero health; maintain before deposit")
    );
    assert_eq!(
        observation(9, 0).last_action_outcome.unwrap().result,
        "pending"
    );
    assert_eq!(observation(9, 0).base_status.power.health, 0.0);
    assert_eq!(observation(9, 0).base_status.power.buffer, 0.0);
    assert_eq!(
        observation(9, 0).self_state.unwrap().inventory[1].quantity,
        3
    );
    let snapshot = save_world(sim.world()).unwrap();
    let continuation = sim.run(&script, 12);
    let before_refill: Observation = {
        let messages = &continuation.iter().find(|row| row.0 == 11).unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == 1)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    assert_eq!(before_refill.base_status.power.buffer, 0.0);
    assert!(
        before_refill
            .available_actions
            .can_deposit
            .iter()
            .any(|target| {
                target.target_id == 0 && target.depositable_inventory_slots == vec![1]
            })
    );
    let final_obs: Observation = {
        let messages = &continuation.last().unwrap().2;
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == 1)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    };
    assert_eq!(final_obs.last_action_outcome.unwrap().result, "success");
    // The tick's empty-buffer decay follows the 25-point repair.
    assert!((24.9..25.0).contains(&final_obs.base_status.power.health));
    assert!(final_obs.base_status.power.buffer > 0.0);
    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    assert_same_continuation(
        "outpost maintenance",
        &continuation,
        &restored.run(&script, 12),
    );
}

#[test]
fn outpost_maintenance_rejects_disabled_invalid_and_unaffordable_starts() {
    let mut disabled_config = maintenance_config();
    disabled_config.outpost.maintenance_enabled = false;
    let mut disabled = Sim::new(disabled_config);
    {
        let world = disabled.world();
        let mut outpost = world.query::<(&Outpost, &mut PowerGenerator)>();
        outpost.iter_mut(world).next().unwrap().1.health = 0.0;
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .unwrap()
            .1
            .slots[0] = Some(InventorySlot {
            item_type: ItemType::BuildingMaterial,
            quantity: 2,
            quality: 1.0,
        });
    }
    disabled.tick(&[(
        0,
        Action::Maintenance {
            subsystem: "Power".into(),
        },
    )]);
    {
        let world = disabled.world();
        let mut agents = world.query::<(&AgentId, &Inventory, &ActionOutcome)>();
        let (_, inventory, outcome) = agents.iter(world).find(|(id, _, _)| id.0 == 0).unwrap();
        assert_eq!(outcome.result.as_str(), "failed_precondition");
        assert_eq!(inventory.slots[0].as_ref().unwrap().quantity, 2);
    }

    let mut enabled = Sim::new(maintenance_config());
    {
        let world = enabled.world();
        let mut outpost = world.query::<(&Outpost, &mut PowerGenerator)>();
        outpost.iter_mut(world).next().unwrap().1.health = 0.0;
    }
    enabled.tick(&[(
        0,
        Action::Maintenance {
            subsystem: "Power".into(),
        },
    )]);
    {
        let world = enabled.world();
        let mut agents = world.query::<(&AgentId, &ActionOutcome)>();
        assert_eq!(
            agents
                .iter(world)
                .find(|(id, _)| id.0 == 0)
                .unwrap()
                .1
                .result
                .as_str(),
            "failed_precondition"
        );
    }
    {
        let world = enabled.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        agents
            .iter_mut(world)
            .find(|(id, _)| id.0 == 0)
            .unwrap()
            .1
            .slots[0] = Some(InventorySlot {
            item_type: ItemType::BuildingMaterial,
            quantity: 2,
            quality: 1.0,
        });
    }
    for subsystem in ["Unknown", "Thermal"] {
        enabled.tick(&[(
            0,
            Action::Maintenance {
                subsystem: subsystem.into(),
            },
        )]);
        let world = enabled.world();
        let mut agents = world.query::<(&AgentId, &Inventory, &ActionOutcome)>();
        let (_, inventory, outcome) = agents.iter(world).find(|(id, _, _)| id.0 == 0).unwrap();
        assert_eq!(outcome.result.as_str(), "failed_precondition");
        assert_eq!(inventory.slots[0].as_ref().unwrap().quantity, 2);
    }
    {
        let world = enabled.world();
        let mut agents = world.query::<(&AgentId, &mut Position, &mut AgentLocation)>();
        let (_, mut position, mut location) =
            agents.iter_mut(world).find(|(id, _, _)| id.0 == 0).unwrap();
        position.0.x += 100.0;
        *location = AgentLocation::InZone(ZoneId(2));
    }
    let messages = enabled.tick(&[(
        0,
        Action::Maintenance {
            subsystem: "Power".into(),
        },
    )]);
    let bytes = messages
        .iter()
        .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == 0)
        .unwrap();
    let observation: Observation = rmp_serde::from_slice(&bytes[12..]).unwrap();
    assert!(observation.available_actions.can_maintain.is_empty());
    assert_eq!(
        observation.last_action_outcome.unwrap().result,
        "failed_precondition"
    );
    let world = enabled.world();
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    assert_eq!(
        agents
            .iter(world)
            .find(|(id, _)| id.0 == 0)
            .unwrap()
            .1
            .slots[0]
            .as_ref()
            .unwrap()
            .quantity,
        2
    );
}

#[test]
fn depleted_resource_recovers_on_pulse_and_replays_from_snapshot() {
    let inspect = |enabled: bool| {
        let mut sim = Sim::new(pulse_recovery_config(enabled));
        let script = pulse_recovery_script(&mut sim);
        let trace = sim.run(&script, 8);
        let visible = |tick: u64| {
            let messages = &trace.iter().find(|row| row.0 == tick).unwrap().2;
            let bytes = messages
                .iter()
                .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
                .unwrap();
            let observation: serde_json::Value = rmp_serde::from_slice(&bytes[12..]).unwrap();
            observation[8]
                .as_array()
                .unwrap()
                .iter()
                .find(|resource| resource[2] == "GeothermalOre" && resource[7] == 1)
                .unwrap()
                .clone()
        };
        let at_two = visible(2);
        let at_three = visible(3);
        let at_four = visible(4);
        let at_six = visible(6);
        let at_eight = visible(8);
        (at_two, at_three, at_four, at_six, at_eight)
    };

    let (depleted, waiting, recovered, harvested_again, recovered_again) = inspect(true);
    assert_eq!(depleted[3], 0.0);
    assert_eq!(waiting[3], 0.0);
    assert_eq!(recovered[3], 5.0);
    assert_eq!(harvested_again[3], 0.0);
    assert_eq!(recovered_again[3], 5.0);
    assert_eq!(recovered[9], 0.0);
    assert_eq!(recovered[10], 4);
    assert_eq!(recovered[11], 7.0);

    let (_, _, disabled_at_four, _, disabled_at_eight) = inspect(false);
    assert_eq!(disabled_at_four[3], 0.0);
    assert_eq!(disabled_at_eight[3], 0.0);
    assert_eq!(disabled_at_four.as_array().unwrap().len(), 10);

    check_restore(pulse_recovery_config(true), 3, 3, pulse_recovery_script);
    check_restore(pulse_recovery_config(true), 7, 2, pulse_recovery_script);
}

#[test]
fn seasonal_regrowth_changes_live_recovery_and_replays_from_snapshot() {
    let config = |enabled: bool| {
        let mut config = load_config("level0_1x");
        config.agents.spawn_zone = 1;
        config.fauna.natural_spawns = false;
        let ore = config
            .resources
            .iter_mut()
            .find(|resource| resource.zone_id == 1 && resource.resource_type == "geothermal_ore")
            .unwrap();
        ore.quantity_max = 10.0;
        ore.regen_rate = 1.0;
        if enabled {
            ore.seasonal_regrowth = Some(thaw_sim::config::SeasonalRegrowth {
                period_ticks: Some(2),
                calendar: None,
                multipliers: vec![0.0, 0.5, 1.5, 0.0],
            });
        }
        config
    };
    let run = |enabled: bool| {
        let mut sim = Sim::new(config(enabled));
        let world = sim.world();
        let mut query = world.query::<(&CurrentZone, &ResourceNodeType, &mut ResourceQuantity)>();
        for (zone, kind, mut quantity) in query.iter_mut(world) {
            if zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre {
                quantity.current = 0.0;
            }
        }
        sim
    };
    let observed_ore = |messages: &[Vec<u8>]| {
        let bytes = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let observation: serde_json::Value = rmp_serde::from_slice(&bytes[12..]).unwrap();
        observation[8]
            .as_array()
            .unwrap()
            .iter()
            .find(|resource| resource[2] == "GeothermalOre" && resource[7] == 1)
            .unwrap()
            .clone()
    };

    let mut enabled = run(true);
    let early: Vec<_> = (0..2).map(|_| observed_ore(&enabled.tick(&[]))).collect();
    assert_eq!(early[0][3], 0.0);
    assert_eq!(early[1][3], 0.0);
    assert_eq!(early[1][9], 0.0);
    assert_eq!(early[1][10], 2);
    assert_eq!(early[1][11], serde_json::json!([0.0, 0.5]));
    assert_eq!(early[1][12], serde_json::json!([0.0, 0.5, 1.5, 0.0]));
    let snapshot = save_world(enabled.world()).unwrap();
    let expected: Vec<_> = (0..10).map(|_| enabled.tick(&[])).collect();
    assert_eq!(observed_ore(&expected[0])[3], 0.5);
    assert_eq!(observed_ore(&expected[1])[3], 1.0);
    assert_eq!(observed_ore(&expected[2])[3], 2.5);
    assert_eq!(observed_ore(&expected[3])[3], 4.0);
    assert_eq!(observed_ore(&expected[4])[3], 4.0);
    assert_eq!(observed_ore(&expected[5])[3], 4.0);
    assert_eq!(observed_ore(&expected[6])[3], 4.0);
    assert_eq!(observed_ore(&expected[7])[3], 4.0);
    assert_eq!(observed_ore(&expected[8])[3], 4.5);
    assert_eq!(observed_ore(&expected[9])[3], 5.0);
    assert_eq!(observed_ore(&expected[0])[9], 0.5);

    let mut restored = Sim::new(config(true));
    load_world(restored.world(), &snapshot).unwrap();
    let replayed: Vec<_> = (0..10).map(|_| restored.tick(&[])).collect();
    assert_eq!(replayed, expected);

    let mut disabled = run(false);
    let observations: Vec<_> = (0..4).map(|_| observed_ore(&disabled.tick(&[]))).collect();
    assert_eq!(observations[0][3], 1.0);
    assert_eq!(observations[1][3], 2.0);
    assert_eq!(observations[2][3], 3.0);
    assert_eq!(observations[3][3], 4.0);
    assert_eq!(observations[0].as_array().unwrap().len(), 10);
}

#[test]
fn four_season_example_shows_each_configured_recovery_rate() {
    let mut sim = Sim::new(load_config("four_seasons_dev"));
    sim.world().resource_mut::<ZmqSockets>().use_json = true;
    let mut rates = BTreeMap::new();

    for tick in 1..=60 {
        let messages = sim.tick(&[]);
        if [1, 16, 31, 46].contains(&tick) {
            let message = messages
                .iter()
                .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
                .expect("scientist observation");
            let observation: Observation = serde_json::from_slice(&message[12..]).unwrap();
            let xenoflora = observation
                .visible_resources
                .iter()
                .find(|resource| {
                    resource.resource_type == "XenofloraSample" && resource.zone_id == Some(1)
                })
                .expect("the example's Xenoflora site is visible");
            rates.insert(tick, xenoflora.regen_rate.unwrap());
        }
    }

    assert_eq!(rates.len(), 4);
    assert_eq!(rates[&1], 0.0);
    assert!((rates[&16] - 0.0018).abs() < 1e-6);
    assert!((rates[&31] - 0.0054).abs() < 1e-6);
    assert!((rates[&46] - 0.0009).abs() < 1e-6);
    assert_eq!(sim.tick_now(), 60);
}

#[test]
fn shared_named_seasons_drive_distinct_sites_and_restore_cleanly() {
    let config = load_config("shared_seasons_dev");
    let mut sim = Sim::new(config.clone());
    sim.world().resource_mut::<ZmqSockets>().use_json = true;
    let read = |messages: &[Vec<u8>]| {
        let message = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .expect("scientist observation");
        serde_json::from_slice::<Observation>(&message[12..]).unwrap()
    };
    let resource = |observation: &Observation, kind: &str| {
        let resource = observation
            .visible_resources
            .iter()
            .find(|resource| resource.resource_type == kind)
            .expect("seasonal resource site is visible");
        (
            resource.current_season.clone().unwrap(),
            resource.regen_rate.unwrap(),
        )
    };

    let mut named_rates = BTreeMap::new();
    let mut snapshot = None;
    let mut expected_after_snapshot = Vec::new();
    for tick in 1..=51 {
        let messages = sim.tick(&[]);
        let observation = read(&messages);
        if [1, 10, 11, 25, 26, 45, 46, 50, 51].contains(&tick) {
            let (xeno_season, xeno_rate) = resource(&observation, "XenofloraSample");
            let (crystal_season, crystal_rate) = resource(&observation, "CryoCrystal");
            named_rates.insert(tick, (xeno_season, xeno_rate, crystal_season, crystal_rate));
        }
        if tick == 11 {
            snapshot = Some(save_world(sim.world()).unwrap());
        }
        if tick > 11 {
            expected_after_snapshot.push(messages);
        }
    }

    let mut restored = Sim::new(config);
    restored.world().resource_mut::<ZmqSockets>().use_json = true;
    load_world(restored.world(), &snapshot.unwrap()).unwrap();
    let replayed: Vec<_> = (0..40).map(|_| restored.tick(&[])).collect();
    assert_eq!(replayed, expected_after_snapshot);

    assert_eq!(named_rates[&1].0, "dormancy");
    assert_eq!(named_rates[&10].0, "dormancy");
    assert_eq!(named_rates[&11].0, "recovery");
    assert_eq!(named_rates[&25].0, "recovery");
    assert_eq!(named_rates[&26].0, "peak_growth");
    assert_eq!(named_rates[&45].0, "peak_growth");
    assert_eq!(named_rates[&46].0, "slowdown");
    assert_eq!(named_rates[&50].0, "slowdown");
    assert_eq!(named_rates[&51].0, "dormancy");
    assert_eq!(named_rates[&1].1, 0.0);
    assert!((named_rates[&11].1 - 0.0018).abs() < 1e-6);
    assert!((named_rates[&26].1 - 0.0054).abs() < 1e-6);
    assert!((named_rates[&46].1 - 0.0009).abs() < 1e-6);
    assert!((named_rates[&1].3 - 0.0036).abs() < 1e-6);
    assert!((named_rates[&11].3 - 0.0024).abs() < 1e-6);
    assert!((named_rates[&26].3 - 0.0003).abs() < 1e-6);
    assert!((named_rates[&46].3 - 0.0012).abs() < 1e-6);
    assert!(
        named_rates
            .values()
            .all(|(xeno, _, crystal, _)| xeno == crystal)
    );
}

#[test]
fn resource_colonies_spread_one_connected_zone_at_a_time_and_restore() {
    let config = load_config("xenoflora_colonies_dev");
    let mut sim = Sim::new(config.clone());
    let initial: BTreeMap<_, _> = {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .map(|(zone, _, quantity)| (zone.0.0, quantity.current))
            .collect()
    };
    assert_eq!(initial, BTreeMap::from([(0, 10.0), (1, 0.0), (2, 0.0)]));

    sim.run(&Script::new(), 4);
    let after_four: BTreeMap<_, _> = {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .map(|(zone, _, quantity)| (zone.0.0, quantity.current))
            .collect()
    };
    assert_eq!(after_four, BTreeMap::from([(0, 10.0), (1, 6.0), (2, 0.0)]));

    let snapshot = save_world(sim.world()).unwrap();
    let expected = sim.run(&Script::new(), 6);
    let after_six: BTreeMap<_, _> = {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .map(|(zone, _, quantity)| (zone.0.0, quantity.current))
            .collect()
    };
    assert_eq!(after_six, BTreeMap::from([(0, 10.0), (1, 9.0), (2, 3.0)]));

    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 6), expected);

    check_restore(config, 3, 5, |_| Script::new());

    let mut closed_route = load_config("xenoflora_colonies_dev");
    closed_route.map.routes[0].initial_traversable = false;
    let mut isolated = Sim::new(closed_route);
    isolated.run(&Script::new(), 4);
    let world = isolated.world();
    let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
    let closed_neighbor_stock = nodes
        .iter(world)
        .find(|(zone, _, _)| zone.0.0 == 1)
        .unwrap()
        .2
        .current;
    assert_eq!(closed_neighbor_stock, 0.0);
}

#[test]
fn seasonal_colonies_wait_for_dispersal_and_restore_cleanly() {
    let config = load_config("seasonal_colonies_dev");
    let mut sim = Sim::new(config.clone());
    sim.run(&Script::new(), 3);
    let stocks = |sim: &mut Sim| {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .map(|(zone, _, quantity)| (zone.0.0, quantity.current))
            .collect::<BTreeMap<_, _>>()
    };
    assert_eq!(
        stocks(&mut sim),
        BTreeMap::from([(0, 10.0), (1, 0.0), (2, 0.0)])
    );

    let snapshot = save_world(sim.world()).unwrap();
    let expected = sim.run(&Script::new(), 12);
    assert_eq!(
        stocks(&mut sim),
        BTreeMap::from([(0, 10.0), (1, 10.0), (2, 6.0)])
    );

    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    let replayed = restored.run(&Script::new(), 12);
    assert_eq!(replayed, expected);
    assert_eq!(
        stocks(&mut restored),
        BTreeMap::from([(0, 10.0), (1, 10.0), (2, 6.0)])
    );
}

#[test]
fn research_changes_seasonal_colony_spread_and_restores_cleanly() {
    fn stocked(item: ItemType) -> Sim {
        let mut sim = Sim::new(load_config("research_colony_spread_dev"));
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        for (id, mut inventory) in agents.iter_mut(world) {
            if id.0 == 0 {
                inventory.slots[0] = Some(InventorySlot {
                    item_type: item.clone(),
                    quantity: 1,
                    quality: 1.0,
                });
            }
        }
        sim
    }
    fn stock(sim: &mut Sim, zone_id: u32) -> f32 {
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &ResourceQuantity)>();
        nodes
            .iter(world)
            .find(|(zone, resource, _)| {
                zone.0.0 == zone_id && resource.0 == ResourceType::XenofloraSample
            })
            .map(|(_, _, quantity)| quantity.current)
            .unwrap()
    }
    fn visible_stock(messages: &[Vec<u8>], zone_id: u32) -> f32 {
        let observation: Observation = rmp_serde::from_slice(&messages[0][12..]).unwrap();
        observation
            .visible_resources
            .iter()
            .find(|resource| {
                resource.resource_type == "XenofloraSample" && resource.zone_id == Some(zone_id)
            })
            .expect("nearby colony site is visible")
            .estimated_quantity
    }
    fn commit(sim: &mut Sim, offers: &[Vec<u8>], item: &str) {
        let observation: Observation = rmp_serde::from_slice(&offers[0][12..]).unwrap();
        let deposit = observation
            .available_actions
            .can_deposit
            .iter()
            .find(|offer| {
                offer.target_type == "outpost"
                    && offer.accepts.iter().any(|accepted| accepted == item)
                    && offer.depositable_inventory_slots.contains(&0)
            })
            .expect("the current legal action offer accepts the research item");
        sim.tick(&[(
            0,
            Action::Deposit {
                target: deposit.target_id,
                slot: 0,
            },
        )]);
    }

    let mut baseline = Sim::new(load_config("research_colony_spread_dev"));
    let mut thermal = stocked(ItemType::HeatCell);
    let mut power = stocked(ItemType::FuelRod);
    for sim in [&mut baseline, &mut thermal, &mut power] {
        sim.run(&Script::new(), 3);
        assert_eq!(stock(sim, 1), 0.0, "dormancy pauses every branch");
    }

    baseline.tick(&[]);
    let thermal_offers = thermal.tick(&[]);
    let power_offers = power.tick(&[]);
    assert_eq!(stock(&mut baseline, 1), 3.0);
    assert_eq!(stock(&mut thermal, 1), 3.0);
    assert_eq!(stock(&mut power, 1), 3.0);

    commit(&mut thermal, &thermal_offers, "HeatCell");
    commit(&mut power, &power_offers, "FuelRod");
    baseline.tick(&[]);
    assert_eq!(
        thermal.world().resource::<TechState>().choices["habitat_policy"],
        "wide_dispersal"
    );
    assert_eq!(
        power.world().resource::<TechState>().choices["habitat_policy"],
        "measured_dispersal"
    );

    let baseline_spread = baseline.tick(&[]);
    let thermal_spread = thermal.tick(&[]);
    let power_spread = power.tick(&[]);
    assert_eq!(stock(&mut baseline, 1), 6.0);
    assert_eq!(stock(&mut thermal, 1), 9.0);
    assert_eq!(stock(&mut power, 1), 7.5);
    let baseline_estimate = visible_stock(&baseline_spread, 1);
    let thermal_estimate = visible_stock(&thermal_spread, 1);
    let power_estimate = visible_stock(&power_spread, 1);
    assert!(
        thermal_estimate > power_estimate && power_estimate > baseline_estimate,
        "the visible colony estimate follows the committed research spread rate"
    );

    let snapshot = save_world(thermal.world()).unwrap();
    let expected = thermal.run(&Script::new(), 12);
    let mut restored = Sim::new(load_config("research_colony_spread_dev"));
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 12), expected);
    assert_eq!(stock(&mut restored, 2), stock(&mut thermal, 2));
}

#[test]
fn pollution_suppresses_seasonal_xenoflora_regrowth_after_restore() {
    let config = |enabled: bool| {
        let mut config = load_config("level0_1x");
        config.agents.spawn_zone = 1;
        config.fauna.natural_spawns = false;
        config.params.extraction_pollution_per_gather = Some(0.5);
        config.params.xenoflora_pollution_regen_penalty = enabled.then_some(1.0);
        for resource in &mut config.resources {
            if resource.zone_id == 1
                && matches!(
                    resource.resource_type.as_str(),
                    "xenoflora_sample" | "geothermal_ore"
                )
            {
                resource.quantity_max = 10.0;
                resource.regen_rate = 1.0;
                resource.seasonal_regrowth = Some(thaw_sim::config::SeasonalRegrowth {
                    period_ticks: Some(2),
                    calendar: None,
                    multipliers: vec![2.0, 0.5],
                });
            }
        }
        config
    };
    let run = |enabled: bool| {
        let mut sim = Sim::new(config(enabled));
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &mut ResourceQuantity)>();
        for (zone, kind, mut quantity) in nodes.iter_mut(world) {
            if zone.0.0 == 1
                && matches!(
                    kind.0,
                    ResourceType::XenofloraSample | ResourceType::GeothermalOre
                )
            {
                quantity.current = 0.0;
            }
        }
        world.resource_mut::<ExtractionPollution>().change(1, 0.5);
        sim
    };
    let visible = |messages: &[Vec<u8>], kind: &str| {
        let bytes = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let observation: serde_json::Value = rmp_serde::from_slice(&bytes[12..]).unwrap();
        observation[8]
            .as_array()
            .unwrap()
            .iter()
            .find(|resource| resource[2] == kind && resource[7] == 1)
            .unwrap()
            .clone()
    };

    let mut enabled = run(true);
    let first = visible(&enabled.tick(&[]), "XenofloraSample");
    let second = visible(&enabled.tick(&[]), "XenofloraSample");
    assert_eq!(
        (first[3].as_f64(), first[9].as_f64()),
        (Some(1.0), Some(1.0))
    );
    assert_eq!(
        (second[3].as_f64(), second[9].as_f64()),
        (Some(2.0), Some(1.0))
    );
    let snapshot = save_world(enabled.world()).unwrap();
    let continuation = enabled.run(&Script::new(), 4);
    let flora = visible(&continuation[0].2, "XenofloraSample");
    let ore = visible(&continuation[0].2, "GeothermalOre");
    assert_eq!(
        (flora[3].as_f64(), flora[9].as_f64()),
        (Some(2.25), Some(0.25))
    );
    assert_eq!((ore[3].as_f64(), ore[9].as_f64()), (Some(4.5), Some(0.5)));
    let mut restored = Sim::new(config(true));
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), continuation);

    let mut disabled = run(false);
    let clean: Vec<_> = (0..3)
        .map(|_| visible(&disabled.tick(&[]), "XenofloraSample"))
        .collect();
    assert_eq!(
        (clean[0][3].as_f64(), clean[0][9].as_f64()),
        (Some(2.0), Some(2.0))
    );
    assert_eq!(
        (clean[2][3].as_f64(), clean[2][9].as_f64()),
        (Some(4.5), Some(0.5))
    );
}

#[test]
fn pollution_spreads_to_route_neighbor_and_slows_visible_regrowth_after_restore() {
    let mut config = load_config("route_phased");
    config.params.extraction_pollution_per_gather = Some(0.25);
    config.params.xenoflora_pollution_regen_penalty = Some(0.5);
    config.params.extraction_pollution_spread_per_tick = Some(0.5);
    config.resources.push(ResourceSpawnConfig {
        zone_id: 0,
        resource_type: "xenoflora_sample".to_string(),
        quantity_max: 10.0,
        quality: 1.0,
        regen_rate: 0.01,
        requires_thaw_level: 0.0,
        degrade_at_thaw_level: None,
        harvest_noise: 0.0,
        initial_quantity: None,
        recovery_pulse: None,
        seasonal_regrowth: None,
        weather_regrowth_multiplier: None,
        vein_shedding: None,
        spread: None,
    });

    let mut original = Sim::new(config.clone());
    original
        .world()
        .resource_mut::<ExtractionPollution>()
        .change(1, 0.8);
    let observation_bytes = original.tick(&[]);
    let seat_zero = observation_bytes
        .iter()
        .find(|bytes| u32::from_le_bytes(bytes[..4].try_into().unwrap()) == 0)
        .unwrap();
    let visible: serde_json::Value = rmp_serde::from_slice(&seat_zero[12..]).unwrap();
    let neighbor_plant = visible[8]
        .as_array()
        .unwrap()
        .iter()
        .find(|node| node[7] == 0 && node[2] == "XenofloraSample")
        .expect("the connected-zone plant is visible");

    let pollution = original.world().resource::<ExtractionPollution>();
    assert!((pollution.level(0) - 0.2).abs() < 1e-6);
    assert!((pollution.level(1) - 0.4).abs() < 1e-6);
    assert_eq!(pollution.level(2), 0.2);
    assert!(
        (neighbor_plant[9].as_f64().unwrap() - 0.009).abs() < 1e-5,
        "visible regrowth should reflect pollution that spread into zone 0"
    );

    let saved = save_world(original.world()).unwrap();
    let expected = original.run(&Script::new(), 5);
    let mut restored = Sim::new(config);
    load_world(restored.world(), &saved).unwrap();
    assert_same_continuation(
        "route-connected pollution spread",
        &expected,
        &restored.run(&Script::new(), 5),
    );
}

#[test]
fn pollution_decay_restores_local_regrowth_and_reduces_filter_drain() {
    let config = |decay: bool| {
        let mut config = load_config("level0_1x");
        config.agents.spawn_zone = 1;
        config.agents.perception_range = 50.0;
        config.fauna.natural_spawns = false;
        config.params.extraction_pollution_per_gather = Some(0.5);
        config.params.xenoflora_pollution_regen_penalty = Some(1.0);
        config.params.extraction_pollution_decay_per_tick = decay.then_some(0.25);
        for resource in &mut config.resources {
            if resource.zone_id == 1 && resource.resource_type == "xenoflora_sample" {
                resource.quantity_max = 10.0;
                resource.regen_rate = 1.0;
            }
        }
        config
    };
    let run = |decay: bool| {
        let mut sim = Sim::new(config(decay));
        let world = sim.world();
        let mut nodes = world.query::<(&CurrentZone, &ResourceNodeType, &mut ResourceQuantity)>();
        for (zone, kind, mut quantity) in nodes.iter_mut(world) {
            if zone.0.0 == 1 && kind.0 == ResourceType::XenofloraSample {
                quantity.current = 0.0;
            }
        }
        let mut pollution = world.resource_mut::<ExtractionPollution>();
        pollution.change(1, 1.0);
        pollution.change(2, 1.0);
        sim
    };
    let view = |messages: &[Vec<u8>]| {
        let bytes = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let payload: serde_json::Value = rmp_serde::from_slice(&bytes[12..]).unwrap();
        let zones = payload[6].as_array().unwrap();
        let zone_ids: Vec<_> = zones.iter().map(|zone| zone[0].as_u64().unwrap()).collect();
        let local_pollution = zones.iter().find(|zone| zone[0] == 1).unwrap()[6]
            .as_f64()
            .unwrap();
        let flora = payload[8]
            .as_array()
            .unwrap()
            .iter()
            .find(|resource| resource[2] == "XenofloraSample" && resource[7] == 1)
            .unwrap();
        (
            zone_ids,
            local_pollution,
            flora[3].as_f64().unwrap(),
            flora[9].as_f64().unwrap(),
            payload[11][3][0].as_f64().unwrap(),
        )
    };

    let mut recovering = run(true);
    let first = view(&recovering.tick(&[]));
    let second = view(&recovering.tick(&[]));
    assert_eq!(first.0, vec![1]);
    assert_eq!((first.1, first.2, first.3), (0.75, 0.25, 0.25));
    assert_eq!((second.1, second.2, second.3), (0.5, 0.75, 0.5));
    let snapshot = save_world(recovering.world()).unwrap();
    let continuation = recovering.run(&Script::new(), 4);
    let fourth = view(&continuation[1].2);
    assert_eq!((fourth.1, fourth.2, fourth.3), (0.0, 2.5, 1.0));
    assert!(
        recovering
            .world()
            .resource::<ExtractionPollution>()
            .by_zone
            .is_empty()
    );
    let mut restored = Sim::new(config(true));
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 4), continuation);

    let mut persistent = run(false);
    persistent.tick(&[]);
    let control = view(&persistent.tick(&[]));
    assert_eq!((control.1, control.2, control.3), (1.0, 0.0, 0.0));
    assert!(second.4 > control.4);
}

#[test]
fn outpost_raw_cache_disabled_and_same_tick_capacity() {
    let mut disabled = Sim::new(raw_cache_config(0));
    assert!(disabled.world().get_resource::<RawCache>().is_none());
    let script = raw_cache_script(&mut disabled);
    disabled.run(&script, 5);
    let world = disabled.world();
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    assert!(
        agents
            .iter(world)
            .find(|(id, _)| id.0 == 0)
            .unwrap()
            .1
            .slots[0]
            .is_some()
    );

    let mut enabled = Sim::new(raw_cache_config(1));
    let world = enabled.world();
    let mut agents = world.query::<(&AgentId, &mut Inventory)>();
    for (id, mut inventory) in agents.iter_mut(world) {
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::GeothermalOre,
            quantity: id.0 + 1,
            quality: 0.8,
        });
    }
    enabled.tick(&[
        (1, Action::StoreRaw { slot: 0 }),
        (0, Action::StoreRaw { slot: 0 }),
    ]);
    assert_eq!(
        enabled.world().resource::<RawCache>().slots[0]
            .as_ref()
            .unwrap()
            .quantity,
        1
    );
    let world = enabled.world();
    let mut agents = world.query::<(&AgentId, &Inventory, &ActionOutcome)>();
    let results: Vec<_> = agents
        .iter(world)
        .map(|(id, inv, outcome)| {
            (
                id.0,
                inv.slots[0].is_some(),
                outcome.result.as_str().to_string(),
            )
        })
        .collect();
    assert!(results.contains(&(0, false, "success".into())));
    assert!(results.contains(&(1, true, "failed_precondition".into())));
    enabled.tick(&[
        (1, Action::TakeRaw { cache_slot: 0 }),
        (0, Action::TakeRaw { cache_slot: 0 }),
    ]);
    assert!(enabled.world().resource::<RawCache>().slots[0].is_none());
    let world = enabled.world();
    let mut agents = world.query::<(&AgentId, &Inventory, &ActionOutcome)>();
    let results: Vec<_> = agents
        .iter(world)
        .map(|(id, inv, outcome)| {
            (
                id.0,
                inv.slots[0].is_some(),
                outcome.result.as_str().to_string(),
            )
        })
        .collect();
    assert!(results.contains(&(0, true, "success".into())));
    assert!(results.contains(&(1, true, "failed_precondition".into())));
}

#[test]
fn disabled_plague_matches_a_config_without_the_schedule() {
    for trigger in [
        thaw_sim::config::DisasterTrigger::AtTick { tick: 4 },
        thaw_sim::config::DisasterTrigger::Random {
            probability_per_tick: 1.0,
        },
    ] {
        let mut disabled = load_config("deplete_1x");
        disabled.disasters[0].trigger = trigger;
        disabled.disasters[0].enabled = false;
        let mut twin = disabled.clone();
        twin.disasters.clear();

        let mut disabled_sim = Sim::new(disabled);
        let mut twin_sim = Sim::new(twin);
        disabled_sim.run(&Script::new(), 6);
        twin_sim.run(&Script::new(), 6);

        let mut disabled_state = save_world(disabled_sim.world()).unwrap();
        let mut twin_state = save_world(twin_sim.world()).unwrap();
        assert_ne!(
            disabled_state.config_fingerprint,
            twin_state.config_fingerprint
        );
        disabled_state.config_fingerprint = 0;
        twin_state.config_fingerprint = 0;
        assert_eq!(
            disabled_state.canonical_bytes(),
            twin_state.canonical_bytes(),
            "disabled plague changed world state or a random stream"
        );
    }
}

/// A committed research effect changes message range and keeps delivery stable
/// through snapshot restore.
#[test]
fn researched_radio_range_extends_offered_and_delivered_messages_after_snapshot() {
    fn observations(messages: &[Vec<u8>]) -> BTreeMap<u32, Observation> {
        messages
            .iter()
            .map(|message| {
                (
                    u32::from_le_bytes(message[..4].try_into().unwrap()),
                    rmp_serde::from_slice(&message[12..]).unwrap(),
                )
            })
            .collect()
    }

    let config = load_config("research_radio_range_dev");
    let destination = config
        .map
        .zones
        .iter()
        .find(|zone| zone.zone_id == 3)
        .unwrap()
        .position;
    let mut sim = Sim::new(config.clone());
    {
        let world = sim.world();
        let mut agents = world.query::<(
            &AgentId,
            &mut Position,
            &mut CurrentZone,
            &mut AgentLocation,
            &mut Inventory,
        )>();
        for (id, mut position, mut zone, mut location, mut inventory) in agents.iter_mut(world) {
            if id.0 == 0 {
                inventory.slots[0] = Some(InventorySlot {
                    item_type: ItemType::HeatCell,
                    quantity: 1,
                    quality: 1.0,
                });
            } else {
                position.0 = destination;
                zone.0 = ZoneId(3);
                *location = AgentLocation::InZone(ZoneId(3));
            }
        }
    }

    let initial = observations(&sim.tick(&[]));
    let before_research = &initial[&0];
    assert_eq!(before_research.own_comm_range, None);
    assert!(
        !before_research
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range
            .contains(&1)
    );
    let deposit = before_research
        .available_actions
        .can_deposit
        .iter()
        .find(|target| {
            target.target_type == "outpost"
                && target.accepts.iter().any(|item| item == "HeatCell")
                && target.depositable_inventory_slots.contains(&0)
        })
        .expect("the outpost offers the carried HeatCell");
    let committed = observations(&sim.tick(&[(
        0,
        Action::Deposit {
            target: deposit.target_id,
            slot: 0,
        },
    )]));
    let after_research = &committed[&0];
    let range = after_research
        .own_comm_range
        .expect("the observation reports research-extended message range");
    let remote = after_research
        .visible_agents
        .iter()
        .find(|agent| agent.agent_id == 1)
        .expect("the example keeps both scientists in view");
    let distance = thaw_sim::systems::simulation::distance(
        &after_research.self_state.as_ref().unwrap().position,
        &remote.position,
    );
    assert!(range > distance);
    assert!(
        after_research
            .available_actions
            .can_send_message
            .as_ref()
            .unwrap()
            .agents_in_comm_range
            .contains(&1)
    );

    let sent_tick = sim.world().resource::<SimClock>().tick + 1;
    let schedule = Script::from([(
        sent_tick,
        vec![(
            0,
            Action::SendMessage {
                message: thaw_sim::ecs::components::Message {
                    sender: 0,
                    tick: sent_tick,
                    payload: thaw_protocol::MessagePayload::RoleDeclaration {
                        role: "radio-researcher".to_string(),
                    },
                },
                target: MessageTarget::Agent(1),
            },
        )],
    )]);
    let saved = save_world(sim.world()).unwrap();
    let expected = sim.run(&schedule, config.max_ticks.unwrap());
    let delivered = observations(&expected.first().unwrap().2);
    assert!(
        delivered[&1]
            .messages
            .iter()
            .any(|message| message.sender == 0)
    );

    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(restored.run(&schedule, config.max_ticks.unwrap()), expected);
    assert_eq!(
        sim.world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score
            .outcome,
        "win"
    );
}

#[test]
fn research_radio_example_wins_from_legal_offered_actions() {
    fn observations(messages: &[Vec<u8>]) -> BTreeMap<u32, Observation> {
        messages
            .iter()
            .map(|message| {
                (
                    u32::from_le_bytes(message[..4].try_into().unwrap()),
                    rmp_serde::from_slice(&message[12..]).unwrap(),
                )
            })
            .collect()
    }

    let config = load_config("research_radio_range_dev");
    let mut sim = Sim::new(config.clone());
    let ore = {
        let world = sim.world();
        let mut query = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
        query
            .iter(world)
            .find(|(_, zone, kind)| zone.0.0 == 0 && kind.0 == ResourceType::GeothermalOre)
            .map(|(id, _, _)| id.0 as u64)
            .expect("the example starts with an outpost-zone ore deposit")
    };
    let mut latest = sim.tick(&[]);
    let mut started_gather = false;
    let mut started_process = false;
    let mut deposited = false;

    for _ in 2..=config.max_ticks.unwrap() {
        let state = observations(&latest);
        let scientist = &state[&0];
        let mut action = Action::Noop;
        if let Some(target) = scientist
            .available_actions
            .can_deposit
            .iter()
            .find(|target| {
                target.target_type == "outpost"
                    && target.accepts.iter().any(|item| item == "HeatCell")
                    && !target.depositable_inventory_slots.is_empty()
            })
        {
            action = Action::Deposit {
                target: target.target_id,
                slot: target.depositable_inventory_slots[0] as usize,
            };
            deposited = true;
        } else if !started_process
            && let Some(target) = scientist
                .available_actions
                .can_process
                .iter()
                .find(|target| target.processable_inventory_slots.contains(&0))
        {
            action = Action::Process {
                input_slot: 0,
                station: target.station_id,
                building_material: false,
                recipe_id: None,
            };
            started_process = true;
        } else if !started_gather
            && let Some(target) = scientist
                .available_actions
                .can_gather
                .iter()
                .find(|target| target.node_id == ore)
        {
            action = Action::Gather {
                resource_node: target.node_id,
            };
            started_gather = true;
        }
        latest = if matches!(action, Action::Noop) {
            sim.tick(&[])
        } else {
            sim.tick(&[(0, action)])
        };
        if deposited {
            break;
        }
    }

    assert!(deposited, "the legal gather-process-deposit path completes");
    assert!(
        sim.world()
            .resource::<TechState>()
            .unlocked
            .contains("radio_focus")
    );
    let ended = sim.run(&Script::new(), config.max_ticks.unwrap());
    assert!(!ended.is_empty());
    assert_eq!(
        sim.world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score
            .outcome,
        "win"
    );
}

#[test]
fn tech_choice_deposit_witness() {
    fn stocked(item: ItemType) -> Sim {
        let mut sim = Sim::new(load_config("tech_choice_dev"));
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        for (id, mut inventory) in agents.iter_mut(world) {
            if id.0 == 0 {
                inventory.slots[0] = Some(InventorySlot {
                    item_type: item.clone(),
                    quantity: 1,
                    quality: 1.0,
                });
            }
        }
        let mut outposts = world.query::<(&mut ThermalRegulator, &mut PowerGenerator)>();
        for (mut thermal, mut power) in outposts.iter_mut(world) {
            thermal.buffer = thermal.buffer_max;
            power.buffer = power.buffer_max;
        }
        sim
    }
    fn buffers(sim: &mut Sim) -> (f32, f32) {
        let world = sim.world();
        let mut query = world.query::<(&ThermalRegulator, &PowerGenerator)>();
        let (thermal, power) = query.iter(world).next().unwrap();
        (thermal.buffer, power.buffer)
    }
    let mut thermal = stocked(ItemType::HeatCell);
    let mut power = stocked(ItemType::FuelRod);
    let mut failed = stocked(ItemType::HeatCell);
    failed.tick(&[(0, Action::Deposit { target: 1, slot: 0 })]);
    assert!(failed.world().resource::<TechState>().choices.is_empty());
    let observations = thermal.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]);
    let power_observations = power.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]);
    assert!(observations.iter().any(|message| {
        let obs: serde_json::Value = rmp_serde::from_slice(&message[12..]).unwrap();
        obs["events"].as_array().unwrap().iter().any(|event| {
            event["event_type"] == "tech_committed"
                && event["data"]["node"] == "thermal_focus"
                && event["data"]["agent"] == 0
                && event["data"]["cause"]
                    == serde_json::json!({"action": "deposit", "target": 0, "slot": 0})
        })
    }));
    assert_eq!(
        thermal.world().resource::<TechState>().choices["focus"],
        "thermal_focus"
    );
    assert_eq!(
        power.world().resource::<TechState>().choices["focus"],
        "power_focus"
    );
    let thermal_observation: Observation = rmp_serde::from_slice(&observations[0][12..]).unwrap();
    let power_observation: Observation =
        rmp_serde::from_slice(&power_observations[0][12..]).unwrap();
    let rate = |observation: &Observation, resource_type: &str, zone_id| {
        observation
            .visible_resources
            .iter()
            .find(|resource| {
                resource.resource_type == resource_type && resource.zone_id == Some(zone_id)
            })
            .and_then(|resource| resource.regen_rate)
            .expect("the visible resource reports its effective recovery rate")
    };
    assert!((rate(&thermal_observation, "CryoCrystal", 3) - 0.0036 * 1.5).abs() < 1e-7);
    assert!((rate(&thermal_observation, "GeothermalOre", 1) - 0.003).abs() < 1e-7);
    assert!((rate(&power_observation, "GeothermalOre", 1) - 0.003 * 1.5).abs() < 1e-7);
    assert!((rate(&power_observation, "CryoCrystal", 3) - 0.0036).abs() < 1e-7);
    let (thermal_t, thermal_p) = buffers(&mut thermal);
    let (power_t, power_p) = buffers(&mut power);
    assert!(((100.0 - thermal_t) * 2.0 - (100.0 - power_t)).abs() < 0.00002);
    assert!(((100.0 - power_p) * 2.0 - (100.0 - thermal_p)).abs() < 0.00002);

    let saved = save_world(thermal.world()).unwrap();
    assert_eq!(
        saved.resources.tech_state.as_ref().unwrap().choices["focus"],
        "thermal_focus"
    );
    let mut restored = Sim::new(load_config("tech_choice_dev"));
    load_world(restored.world(), &saved).unwrap();
    assert_eq!(
        thermal.run(&Script::new(), 5),
        restored.run(&Script::new(), 5)
    );
    let world = thermal.world();
    let mut agents = world.query::<(&AgentId, &mut Inventory)>();
    for (id, mut inventory) in agents.iter_mut(world) {
        if id.0 == 0 {
            inventory.slots[0] = Some(InventorySlot {
                item_type: ItemType::FuelRod,
                quantity: 1,
                quality: 1.0,
            });
        }
    }
    thermal.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]);
    assert_eq!(
        thermal.world().resource::<TechState>().choices["focus"],
        "thermal_focus"
    );
}

#[test]
fn hidden_research_effects_are_redacted_then_team_visible_and_restore() {
    fn decode(messages: Vec<Vec<u8>>) -> BTreeMap<u32, Observation> {
        messages
            .into_iter()
            .map(|bytes| {
                let id = u32::from_le_bytes(bytes[..4].try_into().unwrap());
                let observation = if bytes[12] == b'{' {
                    serde_json::from_slice(&bytes[12..]).unwrap()
                } else {
                    rmp_serde::from_slice(&bytes[12..]).unwrap()
                };
                (id, observation)
            })
            .collect()
    }

    let mut config = load_config("tech_choice_dev");
    let tree = config.tech_tree.as_mut().unwrap();
    for node in &mut tree.nodes {
        if node.choice_group.is_some() {
            node.hide_effect_until_commit = true;
        }
    }
    tree.validate().unwrap();

    let public_graph =
        thaw_sim::net::protocol::scientist_registration_response_from_config(&config)
            .episode
            .tech_tree
            .unwrap();
    for id in ["thermal_focus", "power_focus"] {
        let node = public_graph["nodes"]
            .as_array()
            .unwrap()
            .iter()
            .find(|node| node["id"] == id)
            .unwrap();
        assert!(node.get("effect").is_none());
        assert!(node.get("effects").is_none());
        assert_eq!(node["hide_effect_until_commit"], true);
    }

    let mut original = Sim::new(config.clone());
    let before_commit = decode(original.tick(&[]));
    for seat in 0..2 {
        assert_eq!(before_commit[&seat].research_revealed_effects, Some(vec![]));
    }

    {
        let world = original.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        let mut inventory = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap().1;
        inventory.slots[0] = Some(InventorySlot {
            item_type: ItemType::HeatCell,
            quantity: 1,
            quality: 1.0,
        });
    }
    let committed = decode(original.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]));
    let expected_reveal = vec![thaw_protocol::ResearchEffectReveal {
        node_id: "thermal_focus".to_string(),
        effects: vec![
            serde_json::json!({
                "type": "drain_multiplier",
                "subsystem": "thermal",
                "multiplier": 0.5
            }),
            serde_json::json!({
                "type": "gather_yield_multiplier",
                "resource_type": "cryo_crystal",
                "multiplier": 1.5
            }),
            serde_json::json!({
                "type": "resource_regrowth_multiplier",
                "resource_type": "cryo_crystal",
                "multiplier": 1.5
            }),
        ],
    }];
    for seat in 0..2 {
        assert_eq!(
            committed[&seat].research_revealed_effects,
            Some(expected_reveal.clone()),
            "all scientists learn the team research outcome after commitment"
        );
    }
    assert!(committed[&0].events.iter().any(|event| {
        event["event_type"] == "tech_committed" && event["data"]["node"] == "thermal_focus"
    }));

    let snapshot = save_world(original.world()).unwrap();
    let expected = original.run(&Script::new(), 5);
    let mut restored = Sim::new(config);
    load_world(restored.world(), &snapshot).unwrap();
    assert_eq!(restored.run(&Script::new(), 5), expected);
    let after_restore = decode(expected[0].2.clone());
    for seat in 0..2 {
        assert_eq!(
            after_restore[&seat].research_revealed_effects,
            Some(expected_reveal.clone())
        );
    }
}

#[test]
fn research_movement_speed_changes_travel_and_restores_exactly() {
    fn decode(messages: Vec<Vec<u8>>) -> BTreeMap<u32, Observation> {
        messages
            .into_iter()
            .map(|bytes| {
                let id = u32::from_le_bytes(bytes[..4].try_into().unwrap());
                let observation = if bytes[12] == b'{' {
                    serde_json::from_slice(&bytes[12..]).unwrap()
                } else {
                    rmp_serde::from_slice(&bytes[12..]).unwrap()
                };
                (id, observation)
            })
            .collect()
    }

    fn arrival_tick(trace: &Trace, target_zone: u32) -> u64 {
        trace
            .iter()
            .find_map(|(tick, _, messages)| {
                decode(messages.clone())
                    .get(&0)
                    .and_then(|observation| observation.self_state.as_ref())
                    .filter(|state| state.location.zone_id == Some(target_zone))
                    .map(|_| *tick)
            })
            .unwrap_or_else(|| panic!("scientist did not reach zone {target_zone}"))
    }

    let mut config = load_config("research_travel_speed_dev");
    config.params.movement_speed = 10.0;
    config.agents.movement_speed_multipliers = vec![1.0; config.agents.count as usize];
    let mut researched = Sim::new(config.clone());
    let world = researched.world();
    let mut agents = world.query::<(&AgentId, &mut Inventory)>();
    let mut inventory = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap().1;
    inventory.slots[0] = Some(InventorySlot {
        item_type: ItemType::HeatCell,
        quantity: 1,
        quality: 1.0,
    });

    let committed = decode(researched.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]));
    assert_eq!(committed[&0].own_movement_speed, Some(15.0));
    assert!(committed[&0].events.iter().any(|event| {
        event["event_type"] == "tech_committed" && event["data"]["node"] == "thermal_focus"
    }));
    let saved = save_world(researched.world()).unwrap();
    assert!(
        saved
            .resources
            .tech_state
            .as_ref()
            .unwrap()
            .unlocked
            .contains("thermal_focus")
    );
    let mut restored = Sim::new(config.clone());
    load_world(restored.world(), &saved).unwrap();

    let target = config
        .map
        .zones
        .iter()
        .find(|zone| zone.zone_id == 2)
        .unwrap()
        .position;
    let mut script = Script::new();
    script.insert(2, vec![(0, Action::Move { target })]);
    let researched_trace = researched.run(&script, 20);
    assert_eq!(
        researched_trace,
        restored.run(&script, 20),
        "research movement effect must continue exactly after restore"
    );

    let mut baseline_config = config;
    let tree = baseline_config.tech_tree.as_mut().unwrap();
    for node in &mut tree.nodes {
        node.effects
            .retain(|effect| !matches!(effect, TechEffect::MovementSpeedMultiplier { .. }));
    }
    tree.validate().unwrap();
    let mut baseline = Sim::new(baseline_config);
    let world = baseline.world();
    let mut agents = world.query::<(&AgentId, &mut Inventory)>();
    let mut inventory = agents.iter_mut(world).find(|(id, _)| id.0 == 0).unwrap().1;
    inventory.slots[0] = Some(InventorySlot {
        item_type: ItemType::HeatCell,
        quantity: 1,
        quality: 1.0,
    });
    let baseline_commit = decode(baseline.tick(&[(0, Action::Deposit { target: 0, slot: 0 })]));
    assert_eq!(baseline_commit[&0].own_movement_speed, Some(10.0));
    let baseline_trace = baseline.run(&script, 20);
    assert!(arrival_tick(&researched_trace, 2) < arrival_tick(&baseline_trace, 2));
}

#[test]
fn tech_commit_unlocks_fuel_recipe_and_restores_processing() {
    let mut config = load_config("tech_choice_dev");
    config.params.geothermal_fuel_recipe = true;
    config.params.process_duration = 2;
    config.tech_tree.as_mut().unwrap().nodes.push(TechNode {
        id: "fuel_process".to_string(),
        prerequisites: vec!["thermal_focus".to_string()],
        trigger: TechTrigger::StationDeposit {
            item: "heat_cell".to_string(),
        },
        choice_group: None,
        effect: Some(TechEffect::UnlockRecipe {
            recipe_id: "geothermal_ore_to_fuel_rod".to_string(),
        }),
        effects: Vec::new(),
        hide_effect_until_commit: false,
    });
    config.tech_tree.as_ref().unwrap().validate().unwrap();
    let mut sim = Sim::new(config.clone());
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &mut Inventory)>();
    for (id, mut inventory) in agents.iter_mut(world) {
        if id.0 == 0 {
            for (slot, item_type) in [
                ItemType::GeothermalOre,
                ItemType::HeatCell,
                ItemType::HeatCell,
            ]
            .into_iter()
            .enumerate()
            {
                inventory.slots[slot] = Some(InventorySlot {
                    item_type,
                    quantity: 5,
                    quality: 1.0,
                });
            }
        }
    }
    let seat = |messages: &[Vec<u8>]| -> serde_json::Value {
        let message = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        rmp_serde::from_slice(&message[12..]).unwrap()
    };
    let has_recipe = |observation: &serde_json::Value, id: &str| {
        observation["available_actions"]["can_process"]
            .as_array()
            .unwrap()
            .iter()
            .flat_map(|station| station["recipes"].as_array().into_iter().flatten())
            .any(|recipe| recipe["recipe_id"] == id)
    };

    let before = seat(&sim.tick(&[(
        0,
        Action::Process {
            input_slot: 0,
            station: 0,
            building_material: false,
            recipe_id: Some("geothermal_ore_to_fuel_rod".to_string()),
        },
    )]));
    assert!(!has_recipe(&before, "geothermal_ore_to_fuel_rod"));
    assert!(has_recipe(&before, "geothermal_ore_to_heat_cell"));
    assert_eq!(
        before["last_action_outcome"]["result"],
        "failed_precondition"
    );
    assert!(
        before["last_action_outcome"]["detail"]
            .as_str()
            .unwrap()
            .contains("recipe")
    );
    let after_prerequisite = seat(&sim.tick(&[(0, Action::Deposit { target: 0, slot: 1 })]));
    assert!(
        sim.world()
            .resource::<TechState>()
            .unlocked
            .contains("thermal_focus")
    );
    assert!(!has_recipe(
        &after_prerequisite,
        "geothermal_ore_to_fuel_rod"
    ));
    let after_unlock = seat(&sim.tick(&[(0, Action::Deposit { target: 0, slot: 2 })]));
    assert!(
        sim.world()
            .resource::<TechState>()
            .unlocked
            .contains("fuel_process")
    );
    assert!(has_recipe(&after_unlock, "geothermal_ore_to_fuel_rod"));

    let saved = save_world(sim.world()).unwrap();
    let mut restored = Sim::new(config);
    load_world(restored.world(), &saved).unwrap();
    let next = sim.tick_now() + 1;
    let script = BTreeMap::from([(
        next,
        vec![(
            0,
            Action::Process {
                input_slot: 0,
                station: 0,
                building_material: false,
                recipe_id: Some("geothermal_ore_to_fuel_rod".to_string()),
            },
        )],
    )]);
    assert_eq!(sim.run(&script, next + 3), restored.run(&script, next + 3));
    let world = sim.world();
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    assert!(agents.iter(world).any(|(id, inventory)| {
        id.0 == 0
            && inventory
                .slots
                .iter()
                .flatten()
                .any(|slot| slot.item_type == ItemType::FuelRod)
    }));
}

#[test]
fn recipe_yield_unlock_updates_catalog_and_survives_restore() {
    let config = load_config("processing_yield_research_dev");
    let mut sim = Sim::new(config.clone());
    {
        let world = sim.world();
        let mut agents = world.query::<(&AgentId, &mut Inventory)>();
        for (id, mut inventory) in agents.iter_mut(world) {
            if id.0 == 0 {
                inventory.slots[0] = Some(InventorySlot {
                    item_type: ItemType::CryoCrystal,
                    quantity: 10,
                    quality: 1.0,
                });
                inventory.slots[1] = Some(InventorySlot {
                    item_type: ItemType::HeatCell,
                    quantity: 1,
                    quality: 1.0,
                });
            }
        }
    }
    let seat = |messages: &[Vec<u8>]| -> serde_json::Value {
        let message = messages
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        rmp_serde::from_slice(&message[12..]).unwrap()
    };
    let recipe_yield = |observation: &serde_json::Value| {
        observation["available_actions"]["can_process"]
            .as_array()
            .unwrap()
            .iter()
            .flat_map(|station| station["recipes"].as_array().into_iter().flatten())
            .find(|recipe| recipe["recipe_id"] == "cryo_crystal_to_filter_compound")
            .unwrap()["yield_factor"]
            .as_f64()
            .unwrap()
    };
    let before_unlock = seat(&sim.tick(&[]));
    assert!((recipe_yield(&before_unlock) - 0.35).abs() < 0.000001);
    let after_unlock = seat(&sim.tick(&[(0, Action::Deposit { target: 0, slot: 1 })]));
    assert!((recipe_yield(&after_unlock) - 0.525).abs() < 0.000001);
    assert!(
        after_unlock["research_unlocked"]
            .as_array()
            .unwrap()
            .iter()
            .any(|node| node == "thermal_focus")
    );

    let saved = save_world(sim.world()).unwrap();
    let mut restored = Sim::new(config);
    load_world(restored.world(), &saved).unwrap();
    let process = Action::Process {
        input_slot: 0,
        station: 0,
        building_material: false,
        recipe_id: Some("cryo_crystal_to_filter_compound".to_string()),
    };
    let next = sim.tick_now() + 1;
    let script = BTreeMap::from([(next, vec![(0, process.clone())])]);
    assert_eq!(sim.run(&script, next + 3), restored.run(&script, next + 3));
    let world = restored.world();
    let mut agents = world.query::<(&AgentId, &Inventory)>();
    assert!(agents.iter(world).any(|(id, inventory)| {
        id.0 == 0
            && inventory
                .slots
                .iter()
                .flatten()
                .any(|item| item.item_type == ItemType::FilterCompound && item.quantity == 5)
    }));
}

#[test]
fn restore_continues_latstress_exactly() {
    let config = load_config("latstress_1x");
    // Tick 28 falls inside a gather and tick 86 inside a process at the
    // outpost, so both agents have an OngoingAction.
    for n in [28, 86] {
        let mut probe = Sim::new(config.clone());
        let script = latstress_script(&mut probe);
        probe.run(&script, n);
        let snapshot = save_world(probe.world()).unwrap();
        assert_eq!(
            snapshot.entities.acting_agents.len(),
            2,
            "tick {n}: {:?}",
            shapes_of(&snapshot)
        );
        assert!(
            probe
                .world()
                .resource::<SimRngs>()
                .words_drawn(RngStream::Perception)
                > 0,
            "observation noise was never drawn"
        );
        check_restore(config.clone(), n, 260, latstress_script);
    }
}

/// A fresh process restores before its first tick. If its tick systems first
/// looked at the world after the restore, a query over agents would match
/// the agents with and without an action in progress in one pass, in hash
/// order, and visit them in a different order from the saving process once
/// one agent acts and the other does not. Which order the hash gives depends
/// on the archetype ids, so try several paddings.
#[test]
fn restore_keeps_the_agent_visit_order_for_any_archetype_ids() {
    let config = load_config("latstress_1x");
    // Only agent 0 follows the script, so from its first gather on one agent
    // has an action in progress and the other does not: both archetypes
    // hold an agent.
    fn solo_script(sim: &mut Sim) -> Script {
        let mut script = latstress_script(sim);
        for actions in script.values_mut() {
            actions.retain(|(agent, _)| *agent == 0);
        }
        script
    }
    let mut probe = Sim::new(config.clone());
    let script = solo_script(&mut probe);
    let mut split = None;
    for n in 1..400 {
        probe.run(&script, n);
        let snapshot = save_world(probe.world()).unwrap();
        if snapshot.entities.acting_agents.len() == 1 && snapshot.entities.agents.len() == 1 {
            split = Some(n);
            break;
        }
    }
    let n = split.expect("no tick with one agent acting");
    for pad in 0..5 {
        check_restore_padded(config.clone(), n, 60, solo_script, pad);
    }
}

/// latstress_1x with fauna, leviathans and corruption switched on, so the
/// fauna, corruption and perception streams all draw and fauna entities,
/// with their targets, exist at the snapshot.
fn wild_config() -> EpisodeConfig {
    let mut config = load_config("latstress_1x");
    config.fauna.grazer_noise_threshold = 0.0;
    config.fauna.stalker_biosphere_threshold = -5.0;
    config.fauna.stalker_stationary_threshold = 5;
    config.fauna.leviathan_biosphere_threshold = -1.0;
    config.fauna.leviathan_spawn_chance_per_tick = 0.02;
    config.corruption.exposure_threshold = 0.0;
    config.corruption.base_rate = 0.05;
    config.corruption.onset_threshold = 0.01;
    config.corruption.assimilation_rate = 0.002;
    // Thawed zones have biosphere activity, which exposes agents.
    for zone in &mut config.map.zones {
        if zone.zone_id != config.agents.spawn_zone {
            zone.initial_terrain = "thawed".to_string();
            zone.initial_thaw_level = 1.0;
        }
    }
    config
}

#[test]
fn restore_continues_fauna_and_corruption_exactly() {
    let config = wild_config();
    let n = 100;
    let mut probe = Sim::new(config.clone());
    let script = latstress_script(&mut probe);
    probe.run(&script, n);
    let snapshot = save_world(probe.world()).unwrap();
    let rngs = probe.world().resource::<SimRngs>().clone();
    for stream in [
        RngStream::Fauna,
        RngStream::Corruption,
        RngStream::Perception,
    ] {
        assert!(
            rngs.words_drawn(stream) > 0,
            "the {} stream never drew",
            stream.name()
        );
    }
    let fauna = snapshot.entities.fauna.len() + snapshot.entities.repellable_fauna.len();
    assert!(
        fauna > 0,
        "no fauna at the snapshot: {:?}",
        shapes_of(&snapshot)
    );
    let targeting = snapshot
        .entities
        .fauna
        .iter()
        .filter(|f| f.components.target.0.is_some())
        .count()
        + snapshot
            .entities
            .repellable_fauna
            .iter()
            .filter(|f| f.components.0.target.0.is_some())
            .count();
    // Some of them are chasing an agent, so the FaunaTarget
    // entity references go through the remap.
    assert!(
        targeting > 0,
        "no fauna has a target at tick {n}: {:?}",
        shapes_of(&snapshot)
    );
    check_restore(config, n, 200, latstress_script);
}

fn group_retreat_config(enabled: bool) -> EpisodeConfig {
    use thaw_sim::config::{FaunaKind, FaunaScheduleEntry};
    let mut config = load_config("level0_1x");
    config.fauna.natural_spawns = false;
    config.fauna.grazer_flee_group_size = enabled.then_some(2);
    config.fauna.schedule = vec![FaunaScheduleEntry {
        kind: FaunaKind::Grazer,
        zone: 0,
        at_tick: 1,
        departure_ticks: None,
        species_id: None,
    }];
    config
}

#[test]
fn scheduled_grazer_retreats_from_group_and_replays_after_restore() {
    let inspect = |enabled| {
        let mut sim = Sim::new(group_retreat_config(enabled));
        let trace = sim.run(&Script::new(), 3);
        let seat_zero = trace
            .last()
            .unwrap()
            .2
            .iter()
            .find(|message| u32::from_le_bytes(message[..4].try_into().unwrap()) == 0)
            .unwrap();
        let observed: serde_json::Value = rmp_serde::from_slice(&seat_zero[12..]).unwrap();
        let world = sim.world();
        let mut fauna = world.query::<(&FaunaType, &FaunaBehavior, &Position)>();
        let (_, behavior, position) = fauna.single(world).unwrap();
        let behavior = *behavior;
        let position = position.0;
        let mut agents = world.query::<(&AgentId, &Position)>();
        let scientist = agents.iter(world).find(|(id, _)| id.0 == 0).unwrap().1;
        let dx = position.x - scientist.0.x;
        let dy = position.y - scientist.0.y;
        assert_eq!(observed[9].as_array().unwrap().len(), 1);
        assert_eq!(
            observed[9][0][4],
            match behavior {
                FaunaBehavior::Retreating => "retreating",
                FaunaBehavior::Hunting => "hunting",
                other => panic!("unexpected grazer behavior: {other:?}"),
            }
        );
        if enabled {
            assert_eq!(observed[9][0][6], false);
        }
        (behavior, (dx * dx + dy * dy).sqrt())
    };
    let (retreating, retreat_distance) = inspect(true);
    let (hunting, hunt_distance) = inspect(false);
    assert_eq!(retreating, FaunaBehavior::Retreating);
    assert_eq!(hunting, FaunaBehavior::Hunting);
    assert!(retreat_distance > hunt_distance);
    check_restore(group_retreat_config(true), 3, 3, |_| Script::new());
}

/// latstress_1x with a scheduled leviathan in the outpost zone from tick 5
/// and a drawn one in zone 3, natural spawns off.
fn scheduled_leviathan_config() -> EpisodeConfig {
    use thaw_sim::config::{FaunaKind, FaunaScheduleDraw, FaunaScheduleEntry};
    let mut config = load_config("latstress_1x");
    config.fauna.natural_spawns = false;
    config.fauna.schedule = vec![FaunaScheduleEntry {
        kind: FaunaKind::Leviathan,
        zone: 0,
        at_tick: 5,
        departure_ticks: Some(400),
        species_id: None,
    }];
    config.fauna.schedule_draw = Some(FaunaScheduleDraw {
        kind: FaunaKind::Leviathan,
        zones: vec![3],
        count: 1,
        first_tick: 20,
        last_tick: 30,
        min_gap: 0,
        departure_ticks: Some(300),
    });
    config
}

#[test]
fn repel_order_keeps_contributing_without_a_new_command() {
    let mut config = scheduled_leviathan_config();
    config.fauna.schedule_draw = None;
    config.fauna.repel_threshold = 3;
    config.params.repel_duration = 3;
    config.max_ticks = Some(50);
    let mut sim = Sim::new(config);
    let mut script = Script::new();
    script.insert(10, vec![(0, Action::Repel { zone: 0 })]);
    sim.run(&script, 25);
    let world = sim.world();
    let mut fauna = world.query::<(&CurrentZone, &RepelAccumulator)>();
    let (_, accumulator) = fauna
        .iter(world)
        .find(|(zone, _)| zone.0 == ZoneId(0))
        .expect("leviathan remains without three contributors");
    let (_, tick) = accumulator
        .contributors
        .iter()
        .find(|(id, _)| id.0 == 0)
        .expect("scientist contributed");
    assert!(
        *tick > 14,
        "the original order did not repeat after its first completion"
    );
}

/// Both scientists repel the outpost leviathan from tick 10 (back to back,
/// since the order stays), and scientist 0 leaves for zone 2 at tick 60.
fn repel_script(_sim: &mut Sim) -> Script {
    let mut script = Script::new();
    script.insert(
        10,
        vec![
            (0, Action::Repel { zone: 0 }),
            (1, Action::Repel { zone: 0 }),
        ],
    );
    script.insert(
        60,
        vec![(
            0,
            Action::Move {
                target: thaw_sim::config::Position2D { x: -80.0, y: 0.0 },
            },
        )],
    );
    script
}

/// A restore in the middle of a leviathan's stay and of a repel window
/// continues exactly, and takes the realized schedule from the snapshot.
#[test]
fn restore_continues_a_scheduled_leviathan_exactly() {
    let config = scheduled_leviathan_config();
    let n = 50;
    let mut probe = Sim::new(config.clone());
    let script = repel_script(&mut probe);
    probe.run(&script, n);
    let snapshot = save_world(probe.world()).unwrap();
    assert_eq!(snapshot.resources.fauna_schedule.spawns.len(), 2);
    assert_eq!(snapshot.entities.repellable_fauna.len(), 2);
    assert!(
        snapshot
            .entities
            .repellable_fauna
            .iter()
            .any(|f| f.components.1.contributors.len() == 2),
        "no repel entries at the snapshot"
    );
    assert_eq!(snapshot.entities.acting_agents.len(), 2, "both mid-repel");
    check_restore(config, n, 150, repel_script);
}

/// The worker's script on the P4 member (WP1a): three scientists
/// gathering, processing and depositing, so the station log fills.
fn member_worker_script(_sim: &mut Sim) -> Script {
    super::corruption_wire_tests::worker_script(
        super::corruption_wire_tests::member_config(false),
        1500,
        20,
        &[2, 1, 3],
    )
}

/// P4 WP1a: a member's snapshot saves the realized schedule and the
/// station log, and a restore continues exactly.
#[test]
fn restore_continues_a_corruption_member_exactly() {
    let config = super::corruption_wire_tests::member_config(false);
    let n = 1200;
    let mut probe = Sim::new(config.clone());
    let script = member_worker_script(&mut probe);
    probe.run(&script, n);
    let snapshot = save_world(probe.world()).unwrap();
    let program = &snapshot.resources.corruption_program;
    assert!(program.configured);
    assert_eq!(program.onsets.len(), 1);
    assert!(
        !program.station_log.is_empty(),
        "no deposit before tick {n}"
    );
    check_restore(config, n, 300, member_worker_script);
}

/// The P4 fixture episode's script (WP1b): scientist 1 corrupted on tick
/// 300 (mimic to 500, sabotage to 1100), scientist 0 quarantining it from
/// tick 1000 (filed on 1030, until 1330, cured).
fn fixture_script(_sim: &mut Sim) -> Script {
    super::corruption_wire_tests::fixture_script(
        super::corruption_wire_tests::fixture_config(false),
        1400,
    )
}

/// P4 WP1b: a snapshot mid-sabotage and mid-quarantine, and one mid-filing,
/// restore and continue exactly, through the quarantine's end and the cure.
#[test]
fn restore_continues_mid_sabotage_and_mid_quarantine_exactly() {
    let config = super::corruption_wire_tests::fixture_config(false);
    for (n, m) in [(1060, 300), (1015, 40)] {
        let mut probe = Sim::new(config.clone());
        let script = fixture_script(&mut probe);
        probe.run(&script, n);
        let snapshot = save_world(probe.world()).unwrap();
        let program = &snapshot.resources.corruption_program;
        assert!(program.victims.contains_key(&1));
        if n == 1060 {
            assert!(program.quarantines.contains_key(&1), "not mid-quarantine");
            assert_eq!(
                program.stage(1, n, &config.corruption.program_or_default()),
                thaw_sim::corruption_program::Stage::Sabotage
            );
        } else {
            assert!(program.filings.contains_key(&0), "not mid-filing");
        }
        check_restore(config.clone(), n, m, fixture_script);
    }
}

/// A fauna-off world's snapshot has no schedule field.
#[test]
fn a_world_without_a_schedule_saves_none() {
    let mut sim = Sim::new(load_config("latstress_1x"));
    sim.run(&Script::new(), 2);
    let snapshot = save_world(sim.world()).unwrap();
    let value: serde_json::Value =
        rmp_serde::from_slice::<serde_json::Value>(&snapshot.to_bytes()).expect("snapshot decodes");
    assert!(value["resources"].get("fauna_schedule").is_none());
    assert!(value["resources"].get("corruption_program").is_none());
}

/// A restore into a fresh process creates, before its first tick, every
/// archetype the snapshot has and the fresh world lacks, and each tick
/// system then matches all of them in one pass, in hash order. Fauna with
/// and without a `RepelAccumulator` are two archetypes that the fauna
/// queries both match. Here the grazers come first and the first leviathan
/// some ticks later, so unless the sim creates both archetypes together the
/// saving process matches them in two passes, in creation order, and a
/// restore that visits the leviathans first draws the fauna stream in a
/// different order. Which order the hash gives depends on the archetype
/// ids, so try several paddings.
#[test]
fn restore_keeps_the_fauna_visit_order_for_any_archetype_ids() {
    let mut config = wild_config();
    config.fauna.leviathan_spawn_chance_per_tick = 0.003;
    let mut probe = Sim::new(config.clone());
    let script = latstress_script(&mut probe);
    let mut grazers_at = None;
    let mut both_at = None;
    for n in 1..400 {
        probe.run(&script, n);
        let snapshot = save_world(probe.world()).unwrap();
        let fauna = snapshot.entities.fauna.len();
        let leviathans = snapshot.entities.repellable_fauna.len();
        if fauna > 0 && leviathans == 0 && grazers_at.is_none() {
            grazers_at = Some(n);
            // The first grazers bring the leviathans' archetype with them.
            assert!(
                snapshot.archetype_order.ends_with(&Shape::FAUNA_FAMILY),
                "tick {n}: {:?}",
                snapshot.archetype_order
            );
        }
        if fauna >= 2 && leviathans > 0 {
            both_at = Some(n);
            break;
        }
    }
    let grazers_at = grazers_at.expect("the grazers never came before a leviathan");
    let n = both_at.expect("no tick with both kinds of fauna");
    assert!(grazers_at < n);
    let mut fresh = Sim::new(config.clone());
    let at_start = save_world(fresh.world()).unwrap();
    for shape in [Shape::Fauna, Shape::RepellableFauna] {
        assert!(
            !at_start.archetype_order.contains(&shape),
            "{shape:?} exists before the first tick, so the restore would not create it"
        );
    }
    for pad in 0..5 {
        check_restore_padded(config.clone(), n, 150, latstress_script, pad);
    }
}

/// No system sets `OngoingAction::target_entity` today, so set it by hand:
/// one agent's target is a live node, the other's an entity that no longer
/// exists. After a restore into a fresh world the first points at the
/// respawned node and the second at nothing.
#[test]
fn entity_references_follow_their_entities() {
    let config = load_config("latstress_1x");
    let mut original = Sim::new(config.clone());
    let script = latstress_script(&mut original);
    original.run(&script, 28);
    let world = original.world();
    let mut nodes = world.query::<(Entity, &ResourceNodeId)>();
    let (node, node_id) = nodes
        .iter(world)
        .map(|(e, id)| (e, id.0))
        .max_by_key(|(_, id)| *id)
        .unwrap();
    let gone = world.spawn_empty().id();
    world.despawn(gone);
    let mut acting = world.query::<(&AgentId, &mut OngoingAction)>();
    for (agent, mut ongoing) in acting.iter_mut(world) {
        ongoing.target_entity = Some(if agent.0 == 0 { node } else { gone });
    }
    let bytes = save_world(original.world()).unwrap().to_bytes();

    let mut fresh = Sim::new(config);
    load_world(fresh.world(), &WorldSnapshot::from_bytes(&bytes).unwrap()).unwrap();
    let world = fresh.world();
    let mut acting = world.query::<(&AgentId, &OngoingAction)>();
    let targets: BTreeMap<u32, Entity> = acting
        .iter(world)
        .map(|(agent, ongoing)| (agent.0, ongoing.target_entity.unwrap()))
        .collect();
    assert_eq!(
        world.get::<ResourceNodeId>(targets[&0]).map(|id| id.0),
        Some(node_id)
    );
    assert!(world.get_entity(targets[&1]).is_err());
}

/// References to entities that no longer exist get placeholders allocated
/// in snapshot order, so every restore of one snapshot into a fresh world
/// gives each reference the same placeholder.
#[test]
fn dead_reference_placeholders_are_allocated_in_snapshot_order() {
    let config = wild_config();
    let mut original = Sim::new(config.clone());
    original.run(&Script::new(), 60);
    let world = original.world();
    let mut fauna = world.query::<(&FaunaId, &mut FaunaTarget)>();
    let ids: Vec<u32> = fauna.iter(world).map(|(id, _)| id.0).collect();
    assert!(ids.len() >= 3, "only {} fauna", ids.len());
    // A distinct dead entity per fauna.
    let gone: Vec<Entity> = ids
        .iter()
        .map(|_| {
            let entity = world.spawn_empty().id();
            world.despawn(entity);
            entity
        })
        .collect();
    let mut fauna = world.query::<&mut FaunaTarget>();
    for (mut target, dead) in fauna.iter_mut(world).zip(&gone) {
        target.0 = Some(*dead);
    }
    let snapshot = save_world(original.world()).unwrap();
    // Fauna ids in snapshot row order.
    let order: Vec<u32> = snapshot
        .entities
        .fauna
        .iter()
        .map(|saved| saved.components.fauna_id.0)
        .chain(
            snapshot
                .entities
                .repellable_fauna
                .iter()
                .map(|saved| saved.components.0.fauna_id.0),
        )
        .collect();
    assert_eq!(order.len(), ids.len());

    let restore = || {
        let mut fresh = Sim::new(config.clone());
        load_world(fresh.world(), &snapshot).unwrap();
        let world = fresh.world();
        let mut fauna = world.query::<(&FaunaId, &FaunaTarget)>();
        let targets: BTreeMap<u32, u64> = fauna
            .iter(world)
            .map(|(id, target)| (id.0, target.0.unwrap().to_bits()))
            .collect();
        for bits in targets.values() {
            assert!(world.get_entity(Entity::from_bits(*bits)).is_err());
        }
        targets
    };
    let first = restore();
    let distinct: BTreeSet<u64> = first.values().copied().collect();
    assert_eq!(distinct.len(), first.len(), "placeholders are shared");
    // Allocated in snapshot order. A placeholder is despawned at once and
    // the allocator does not hand its index out again during the restore,
    // so each placeholder has a higher index than the one before it.
    let indices: Vec<u32> = order
        .iter()
        .map(|id| Entity::from_bits(first[id]).index_u32())
        .collect();
    assert!(
        indices.windows(2).all(|pair| pair[0] < pair[1]),
        "placeholders not allocated in snapshot order: {indices:?}"
    );
    for _ in 0..3 {
        assert_eq!(restore(), first);
    }
}

#[test]
fn restore_refuses_another_config_and_leaves_the_world_alone() {
    let mut a = Sim::new(load_config("latstress_1x"));
    let script = latstress_script(&mut a);
    a.run(&script, 10);
    let snapshot = save_world(a.world()).unwrap();

    let mut b = Sim::new(wild_config());
    b.run(&Script::new(), 3);
    let before = save_world(b.world()).unwrap().canonical_bytes();
    let error = load_world(b.world(), &snapshot).unwrap_err();
    assert!(error.contains("another episode config"), "{error}");
    assert!(save_world(b.world()).unwrap().canonical_bytes() == before);

    let mut old = snapshot.clone();
    old.format_version += 1;
    assert!(WorldSnapshot::from_bytes(&old.to_bytes()).is_err());
}

#[test]
fn restore_refuses_an_archetype_order_it_cannot_reproduce() {
    // The snapshot's world made agents act before it built anything; a world
    // that already has an archetype the snapshot lacks, created earlier than
    // one the snapshot has, cannot reproduce the snapshot's order.
    let config = load_config("latstress_1x");
    let mut a = Sim::new(config.clone());
    let script = latstress_script(&mut a);
    a.run(&script, 42);
    let snapshot = save_world(a.world()).unwrap();
    assert!(snapshot.archetype_order.contains(&Shape::ActingAgent));
    assert!(!snapshot.archetype_order.contains(&Shape::Structure));

    let mut b = Sim::new(config);
    let structure = thaw_sim::ecs::bundles::StructureBundle {
        structure_id: StructureId(900),
        position: Position::default(),
        current_zone: CurrentZone(ZoneId(0)),
        structure: Structure {
            structure_type: StructureType::CommRelay,
            health: 1.0,
            max_health: 1.0,
            operational: true,
        },
    };
    let entity = b.world().spawn(structure).id();
    b.world().despawn(entity);
    let error = load_world(b.world(), &snapshot).unwrap_err();
    assert!(error.contains("fresh sim process"), "{error}");
}

fn error_of(reply: &[u8]) -> String {
    let error: thaw_protocol::ErrorResponse = rmp_serde::from_slice(reply).expect("an error reply");
    assert_eq!(error.status, "error");
    error.error
}

/// The control socket path end to end: refused outside manual-step mode and
/// while ticks are pending; otherwise a snapshot, then a restore that
/// rewinds the clock; a malformed snapshot is refused.
#[test]
fn control_socket_serves_snapshot_and_restore() {
    use thaw_protocol::{ControlRequest, RestoreResponse, SnapshotResponse};
    let config = load_config("latstress_1x");

    let mut free_running = Sim::build(config.clone(), false);
    let error = error_of(&free_running.control(&ControlRequest::Snapshot));
    assert!(error.contains("--manual-step"), "{error}");

    let mut sim = Sim::build(config, true);
    let advance = |sim: &mut Sim, count: u32| {
        let reply = sim.control(&ControlRequest::AdvanceTicks {
            count,
            actions_sent: None,
            observe: None,
        });
        let status: thaw_protocol::StatusResponse = rmp_serde::from_slice(&reply).unwrap();
        assert_eq!(status.status, "ok");
    };
    advance(&mut sim, 5);
    let error = error_of(&sim.control(&ControlRequest::Snapshot));
    assert!(error.contains("have not run yet"), "{error}");
    for _ in 0..5 {
        sim.world().run_schedule(FixedUpdate);
    }
    assert_eq!(sim.tick_now(), 5);
    let reply: SnapshotResponse =
        rmp_serde::from_slice(&sim.control(&ControlRequest::Snapshot)).unwrap();
    assert_eq!(reply.status, "ok");
    assert_eq!(reply.tick, 5);
    assert_eq!(reply.format_version, thaw_sim::snapshot::FORMAT_VERSION);
    let expected = save_world(sim.world()).unwrap().canonical_bytes();
    let snapshot_json = serde_json::to_value(save_world(sim.world()).unwrap()).unwrap();
    assert!(snapshot_json.get("custom_content_fingerprint").is_none());

    advance(&mut sim, 7);
    for _ in 0..7 {
        sim.world().run_schedule(FixedUpdate);
    }
    assert_eq!(sim.tick_now(), 12);
    let restored: RestoreResponse = rmp_serde::from_slice(&sim.control(&ControlRequest::Restore {
        snapshot: reply.snapshot.clone(),
    }))
    .unwrap();
    assert_eq!((restored.status.as_str(), restored.tick), ("ok", 5));
    assert_eq!(sim.tick_now(), 5);
    assert!(save_world(sim.world()).unwrap().canonical_bytes() == expected);

    let error = error_of(&sim.control(&ControlRequest::Restore {
        snapshot: vec![1, 2, 3],
    }));
    assert!(error.contains("not a thaw world snapshot"), "{error}");
    assert_eq!(sim.tick_now(), 5);
}

#[test]
fn terminal_score_redelivery_does_not_change_or_restore_world_state() {
    use thaw_protocol::ControlRequest;
    use thaw_sim::scoring::{EpisodeOutcome, TerminalScoreDelivery};

    let mut config = load_config("latstress_1x");
    config.max_ticks = Some(2);
    let mut sim = Sim::build(config, true);
    let reply = sim.control(&ControlRequest::AdvanceTicks {
        count: 2,
        actions_sent: None,
        observe: None,
    });
    let status: thaw_protocol::StatusResponse = rmp_serde::from_slice(&reply).unwrap();
    assert_eq!(status.status, "ok");
    sim.tick(&[]);
    sim.tick(&[]);
    assert!(!sim.world().resource::<EpisodeRunning>().0);
    assert!(sim.world().resource::<EpisodeOutcome>().published);

    let saved = save_world(sim.world()).expect("terminal snapshot");
    let raw = saved.to_bytes();
    let canonical = saved.canonical_bytes();
    for expected in 1..=3 {
        sim.world().run_schedule(Update);
        assert_eq!(
            sim.world().resource::<TerminalScoreDelivery>().republishes,
            expected
        );
        let after = save_world(sim.world()).expect("terminal snapshot after delivery");
        assert_eq!(after.to_bytes(), raw, "delivery changed raw world state");
        assert_eq!(after.canonical_bytes(), canonical);
    }

    load_world(sim.world(), &WorldSnapshot::from_bytes(&raw).unwrap()).unwrap();
    assert_eq!(
        sim.world().resource::<TerminalScoreDelivery>().republishes,
        0
    );
    let restored = save_world(sim.world()).unwrap();
    assert_eq!(restored.canonical_bytes(), canonical);
    let restored_raw = restored.to_bytes();
    for expected in 1..=output::TERMINAL_REPUBLISH_FRAMES {
        sim.world().run_schedule(Update);
        assert_eq!(
            sim.world().resource::<TerminalScoreDelivery>().republishes,
            expected
        );
        if expected == 1 || expected == output::TERMINAL_REPUBLISH_FRAMES {
            let after = save_world(sim.world()).unwrap();
            assert_eq!(after.to_bytes(), restored_raw);
            assert_eq!(after.canonical_bytes(), canonical);
        }
        let exits = sim
            .world()
            .resource::<bevy_ecs::message::Messages<AppExit>>()
            .len();
        assert_eq!(exits > 0, expected == output::TERMINAL_REPUBLISH_FRAMES);
    }
}

/// Stepping on request as the binary runs it: the engine timer never runs a
/// tick, the Update frame that answers an AdvanceTicks request runs its
/// ticks, at most MAX_TICKS_PER_FRAME of them per frame, and one request for
/// k ticks leaves the world exactly as k requests for one tick do.
#[test]
fn stepping_on_request_runs_exactly_the_requested_ticks() {
    use thaw_protocol::ControlRequest;
    const TICKS: u32 = MAX_TICKS_PER_FRAME + 36;
    let stepped = |requests: &[u32]| {
        let mut sim = Sim::build(load_config("latstress_1x"), true);
        use_manual_step_clock(&mut sim.app);
        assert!(
            !sim.app
                .world()
                .resource::<MainScheduleOrder>()
                .labels
                .contains(&RunFixedMainLoop.intern()),
            "the fixed-timestep loop must be off"
        );
        let mut message = 0u32.to_le_bytes().to_vec();
        message.extend(
            rmp_serde::to_vec(&Action::Move {
                target: thaw_sim::config::Position2D { x: -80.0, y: 0.0 },
            })
            .unwrap(),
        );
        sim.act.send(message, 0).expect("send action");
        let mut sent = Some(1);
        for &count in requests {
            let before = sim.tick_now();
            sim.control(&ControlRequest::AdvanceTicks {
                count,
                actions_sent: sent.take(),
                observe: None,
            });
            // The frame that answered the request ran its first ticks.
            assert_eq!(
                sim.tick_now(),
                before + u64::from(count.min(MAX_TICKS_PER_FRAME))
            );
            while sim.world().resource::<ManualStepController>().pending_ticks > 0 {
                sim.world().run_schedule(Update);
            }
            assert_eq!(sim.tick_now(), before + u64::from(count));
            // A frame with nothing pending runs no tick.
            sim.world().run_schedule(Update);
            assert_eq!(sim.tick_now(), before + u64::from(count));
        }
        assert_eq!(sim.stamp(0), 1, "the move landed on the first tick");
        save_world(sim.world()).unwrap().canonical_bytes()
    };
    let one_request = stepped(&[TICKS]);
    let single_ticks = stepped(&vec![1; TICKS as usize]);
    assert!(one_request == single_ticks);
}

/// An AdvanceTicks request with `observe: Last` builds every tick's
/// observations but publishes only the last tick's, and from the tick the
/// episode ends on, every tick's. The world is the same as with every tick
/// published.
#[test]
fn observe_last_publishes_only_the_last_tick_and_the_end() {
    use thaw_protocol::{ControlRequest, ObserveTicks};
    let published = |sim: &mut Sim| {
        let mut ticks = Vec::new();
        while let Ok(message) = sim.obs.recv_bytes(zmq::DONTWAIT) {
            ticks.push(u64::from_le_bytes(message[4..12].try_into().unwrap()));
        }
        ticks.sort_unstable();
        ticks.dedup();
        ticks
    };
    let run = |observe: Option<ObserveTicks>, count: u32, max_ticks: Option<u64>| {
        let mut config = load_config("latstress_1x");
        if max_ticks.is_some() {
            config.max_ticks = max_ticks;
        }
        let mut sim = Sim::build(config, true);
        use_manual_step_clock(&mut sim.app);
        sim.control(&ControlRequest::AdvanceTicks {
            count,
            actions_sent: None,
            observe,
        });
        while sim.world().resource::<ManualStepController>().pending_ticks > 0 {
            sim.world().run_schedule(Update);
        }
        std::thread::sleep(Duration::from_millis(50));
        let ticks = published(&mut sim);
        (ticks, save_world(sim.world()).unwrap().canonical_bytes())
    };
    let (every, every_world) = run(None, 10, None);
    assert_eq!(every, (1..=10).collect::<Vec<u64>>());
    let (last, last_world) = run(Some(ObserveTicks::Last), 10, None);
    assert_eq!(last, vec![10]);
    assert!(every_world == last_world);
    // The episode ends on tick 6: that tick and every later one publish.
    let (ending, _) = run(Some(ObserveTicks::Last), 10, Some(6));
    assert_eq!(ending, (6..=10).collect::<Vec<u64>>());
}

/// Issue #292. An action still in flight when AdvanceTicks arrives lands a
/// tick late unless the request carries `actions_sent`: then the sim waits
/// for it before answering, and the first requested tick consumes it.
#[test]
fn advance_ticks_waits_for_the_actions_the_client_sent() {
    use thaw_protocol::{AdvanceTicksResponse, ControlRequest};
    let mut sim = Sim::build(load_config("latstress_1x"), true);
    let act_endpoint = sim
        .world()
        .resource::<thaw_sim::ecs::resources::ZmqEndpoints>()
        .act
        .clone();
    // A second sender whose action arrives 300 ms after it is asked for, so
    // it is still in flight when the advance request is served.
    let late_action = |agent: u32| {
        let endpoint = act_endpoint.clone();
        std::thread::spawn(move || {
            let ctx = zmq::Context::new();
            let push = ctx.socket(zmq::PUSH).expect("push");
            push.set_linger(2000).expect("linger");
            push.connect(&endpoint).expect("connect act");
            std::thread::sleep(Duration::from_millis(300));
            let mut message = agent.to_le_bytes().to_vec();
            message.extend(rmp_serde::to_vec(&Action::Noop).expect("action encodes"));
            push.send(message, 0).expect("send action");
        })
    };

    // Old behavior, without the field: the tick runs before the action
    // arrives and the action lands on the next one.
    let sender = late_action(0);
    let reply = sim.control(&ControlRequest::AdvanceTicks {
        count: 1,
        actions_sent: None,
        observe: None,
    });
    let status: thaw_protocol::StatusResponse = rmp_serde::from_slice(&reply).unwrap();
    assert_eq!(status.status, "ok");
    sim.world().run_schedule(FixedUpdate);
    assert_eq!(sim.tick_now(), 1);
    assert_ne!(
        sim.stamp(0),
        1,
        "the in-flight action should have missed tick 1"
    );
    sender.join().unwrap();

    // With the count: the late action of agent 1 is the second action ever
    // sent, and the sim waits for it.
    let sender = late_action(1);
    let reply = sim.control(&ControlRequest::AdvanceTicks {
        count: 1,
        actions_sent: Some(2),
        observe: None,
    });
    let reply: AdvanceTicksResponse = rmp_serde::from_slice(&reply).unwrap();
    assert_eq!(reply.status, "ok");
    assert_eq!(reply.actions_received, 2);
    sender.join().unwrap();
    sim.world().run_schedule(FixedUpdate);
    assert_eq!(sim.tick_now(), 2);
    assert_eq!(
        sim.stamp(0),
        2,
        "agent 0's late action is applied on tick 2"
    );
    assert_eq!(sim.stamp(1), 2, "agent 1's action landed late");

    // A count the sim never reaches is refused after the bounded wait, and
    // no tick is queued.
    let error = error_of(&sim.control(&ControlRequest::AdvanceTicks {
        count: 1,
        actions_sent: Some(3),
        observe: None,
    }));
    assert!(error.contains("client sent 3, sim received 2"), "{error}");
    assert_eq!(
        sim.world().resource::<ManualStepController>().pending_ticks,
        0
    );
}

#[test]
fn save_refuses_an_entity_of_unknown_shape() {
    let mut sim = Sim::new(load_config("latstress_1x"));
    sim.world().spawn((AgentId(77), Position::default()));
    let error = save_world(sim.world()).unwrap_err();
    assert!(error.contains("not a snapshot shape"), "{error}");
}

/// Every component type of the sim that the systems touch belongs to a
/// snapshot shape. A component added to an entity but not to a shape fails
/// here (and makes save_world fail at run time).
#[test]
fn every_sim_component_is_in_a_shape() {
    let mut sim = Sim::new(load_config("latstress_1x"));
    sim.run(&Script::new(), 2);
    let world = sim.world();
    let mut in_shapes = BTreeSet::new();
    macro_rules! shape_components {
        ($($bundle:ty),*) => {
            $(
                for id in world.register_bundle::<$bundle>().contributed_components().to_vec() {
                    in_shapes.insert(world.components().get_name(id).unwrap().to_string());
                }
            )*
        };
    }
    use thaw_sim::ecs::bundles::*;
    shape_components!(
        ZoneBundle,
        RouteBundle,
        (AgentBundle, OngoingAction),
        ResourceNodeBundle,
        (OutpostBundle, ExtractionDepot),
        (FaunaBundle, RepelAccumulator),
        StructureBundle,
        FieldStationBundle
    );
    let registered: Vec<String> = world
        .components()
        .iter_registered()
        .map(|(_, info)| info.name().to_string())
        .filter(|name| name.starts_with("thaw_sim::ecs::components::"))
        .collect();
    assert!(
        registered.len() > 50,
        "only {} components",
        registered.len()
    );
    let missing: Vec<&String> = registered
        .iter()
        .filter(|name| !in_shapes.contains(*name))
        .collect();
    assert!(missing.is_empty(), "components in no shape: {missing:?}");
}

/// Every resource the sim defines is either saved in a snapshot, rebuilt, or
/// belongs to the process. A new resource fails here until it is placed.
#[test]
fn every_sim_resource_is_classified() {
    const SAVED: &[&str] = &[
        "SimClock",
        "SimRngs",
        "NextEntityId",
        "EpisodeRunning",
        "EpisodeOutcome",
        "PowerStatus",
        "DisasterTracker",
        "DisasterEvents",
        "ThroughputTracker",
        "LifetimeCounters",
        "CorruptionTracker",
        "AdaptationTrackers",
        "LeviathanRepelTracker",
        "EventLog",
        "FaunaSchedule",
        "CorruptionProgram",
        "TeamMarkers",
        "SharedRoutes",
        "DelayedMessages",
    ];
    // Rebuilt from the config, or every tick before it is read, or (the
    // message receipts) filled and drained within one tick. InteractionState
    // is saved only when the episode declares authored controls.
    const REBUILT: &[&str] = &[
        "EpisodeConfigRes",
        "GameParamsRes",
        "RouteSnapshotCache",
        "MessageReceipts",
        "InteractionState",
    ];
    // Belong to the process, not the world.
    const PROCESS: &[&str] = &[
        "ManualStepController",
        "TerminalScoreDelivery",
        "ZmqSockets",
        "ZmqEndpoints",
        "AgentRegistry",
        "MetricsLog",
        "FaunaLog",
        "CorruptionLog",
        "PendingWorldRequest",
        "ActionInbox",
        "SpectatorSink",
    ];
    let mut sim = Sim::build_spectated(load_config("latstress_1x"), false, Some(1));
    sim.run(&Script::new(), 2);
    let world = sim.world();
    let names: Vec<String> = world
        .iter_resources()
        .map(|(_, info, _)| info.name().to_string())
        .filter(|name| name.starts_with("thaw_sim::"))
        .collect();
    assert!(
        names.len() >= 20,
        "only {} resources: {names:?}",
        names.len()
    );
    assert!(
        names.iter().any(|n| n.ends_with("::SpectatorSink")),
        "the spectator sink is not in the world: {names:?}"
    );
    for name in &names {
        let short = name.rsplit("::").next().unwrap();
        assert!(
            SAVED.contains(&short) || REBUILT.contains(&short) || PROCESS.contains(&short),
            "resource {name} is not classified for snapshots"
        );
    }
}

// -- Spectator stream --

fn captured(sim: &mut Sim) -> Vec<thaw_protocol::SpectatorMessage> {
    sim.world()
        .resource::<spectator::SpectatorSink>()
        .captured
        .clone()
}

#[test]
fn team_marker_restore_replays_without_spectator_content() {
    let mut config = load_config("latstress_1x");
    config.team_markers = Some(thaw_sim::config::TeamMarkerConfig { ttl_ticks: 4 });
    let mut original = Sim::build_spectated(config.clone(), false, Some(1));
    original
        .world()
        .resource_mut::<TeamMarkers>()
        .set(0, 0, "supply route open".to_string(), 0);
    assert!(
        original
            .world()
            .resource_mut::<TeamMarkers>()
            .claim(0, 1, 0, "different task")
            .is_err()
    );
    original
        .world()
        .resource_mut::<TeamMarkers>()
        .claim(0, 1, 0, "supply route open")
        .unwrap();
    let saved = save_world(original.world()).unwrap();
    let bytes = saved.to_bytes();
    let mut restored = Sim::build_spectated(config, false, Some(1));
    load_world(
        restored.world(),
        &WorldSnapshot::from_bytes(&bytes).unwrap(),
    )
    .unwrap();
    let board = |sim: &mut Sim| {
        serde_json::to_value(sim.world().resource::<TeamMarkers>().clone()).unwrap()
    };
    assert_eq!(board(&mut original), board(&mut restored));
    assert_eq!(
        restored.world().resource::<TeamMarkers>().by_owner[&0].text,
        "supply route open"
    );
    assert_eq!(
        restored.world().resource::<TeamMarkers>().by_owner[&0].claimed_by,
        Some(1)
    );
    assert_eq!(
        original.run(&Script::new(), 3),
        restored.run(&Script::new(), 3)
    );
    assert_eq!(board(&mut original), board(&mut restored));
    assert_eq!(
        restored.world().resource::<TeamMarkers>().by_owner[&0].updated_tick,
        0
    );
    assert!(
        !serde_json::to_string(&captured(&mut original))
            .unwrap()
            .contains("supply route open")
    );
    original.run(&Script::new(), 4);
    restored.run(&Script::new(), 4);
    assert_eq!(board(&mut original), board(&mut restored));
    assert!(
        original
            .world()
            .resource::<TeamMarkers>()
            .by_owner
            .is_empty()
    );
    assert!(
        restored
            .world()
            .resource::<TeamMarkers>()
            .by_owner
            .is_empty()
    );
}

#[test]
fn a_seen_route_can_be_shared_without_revealing_other_route_truth_and_replays() {
    use thaw_sim::config::SharedRouteConfig;

    let mut config = load_config("level0_1x");
    config.agents.perception_range = 1.0;
    config.agents.bandwidth.payload_corruption_chance = 1.0;
    config.params.movement_speed = 10_000.0;
    config.outpost.raw_cache_slots = 1;
    config.outpost.raw_cache_unit_capacity = Some(3);
    config.shared_routes = Some(SharedRouteConfig {
        ttl_ticks: 4,
        max_entries: 1,
    });
    let mut original = Sim::new(config.clone());
    let decode = |messages: Vec<Vec<u8>>| -> BTreeMap<u32, Observation> {
        messages
            .into_iter()
            .map(|bytes| {
                let id = u32::from_le_bytes(bytes[..4].try_into().unwrap());
                (id, rmp_serde::from_slice(&bytes[12..]).unwrap())
            })
            .collect()
    };

    let first = decode(original.tick(&[]));
    assert!(
        !first[&0]
            .visible_routes
            .iter()
            .any(|route| route.route_id == 4)
    );
    assert!(
        !first[&1]
            .visible_routes
            .iter()
            .any(|route| route.route_id == 4)
    );
    assert!(first[&0].shared_routes.is_empty());
    assert_eq!(first[&0].raw_cache.as_ref().unwrap().slots.len(), 1);
    let refused = decode(original.tick(&[(0, Action::PublishRoute { route_id: 4 })]));
    assert_eq!(
        refused[&0].last_action_outcome.as_ref().unwrap().result,
        "invalid"
    );
    assert!(refused[&1].shared_routes.is_empty());

    let mut moved = decode(original.tick(&[(
        0,
        Action::Move {
            target: thaw_protocol::Position2D { x: 90.0, y: 30.0 },
        },
    )]));
    for _ in 0..8 {
        if moved[&0].self_state.as_ref().unwrap().location.zone_id == Some(3) {
            break;
        }
        moved = decode(original.tick(&[]));
    }
    assert_eq!(
        moved[&0].self_state.as_ref().unwrap().location.zone_id,
        Some(3)
    );
    assert!(
        moved[&0]
            .visible_routes
            .iter()
            .any(|route| route.route_id == 4)
    );
    assert!(moved[&0].available_actions.can_publish_route.contains(&4));
    assert!(
        !moved[&1]
            .visible_routes
            .iter()
            .any(|route| route.route_id == 4)
    );
    assert!(!moved[&1].available_actions.can_publish_route.contains(&4));
    assert!(moved[&1].shared_routes.is_empty());

    let published = decode(original.tick(&[(0, Action::PublishRoute { route_id: 4 })]));
    assert_eq!(
        published[&0].last_action_outcome.as_ref().unwrap().result,
        "success"
    );
    assert_eq!(published[&0].shared_routes.len(), 1);
    assert_eq!(
        published[&0].shared_routes[0].route,
        *published[&0]
            .visible_routes
            .iter()
            .find(|route| route.route_id == 4)
            .unwrap()
    );
    assert_eq!(published[&1].shared_routes, published[&0].shared_routes);
    assert!(
        !published[&1]
            .visible_routes
            .iter()
            .any(|route| route.route_id == 4)
    );
    assert_eq!(published[&0].shared_routes[0].owner, 0);
    assert_eq!(published[&0].shared_routes[0].age_ticks, 0);
    assert!(
        !published[&0]
            .available_actions
            .can_publish_route
            .contains(&3)
    );
    let world = original.world();
    let mut routes = world.query::<(&RouteId, &mut Terrain)>();
    for (id, mut terrain) in routes.iter_mut(world) {
        if id.0 == 4 {
            *terrain = Terrain::Flooded;
        }
    }
    let changed = decode(original.tick(&[]));
    assert_eq!(
        changed[&0]
            .visible_routes
            .iter()
            .find(|route| route.route_id == 4)
            .unwrap()
            .terrain,
        "flooded"
    );
    assert_eq!(changed[&1].shared_routes[0].route.terrain, "frozen");
    assert!(
        !changed[&1]
            .visible_routes
            .iter()
            .any(|route| route.route_id == 4)
    );

    let saved = save_world(original.world()).unwrap();
    let mut restored = Sim::new(config);
    load_world(
        restored.world(),
        &WorldSnapshot::from_bytes(&saved.to_bytes()).unwrap(),
    )
    .unwrap();
    let next = original.tick_now() + 1;
    let mut script = Script::new();
    script.insert(next, vec![(1, Action::PublishRoute { route_id: 0 })]);
    let trace = original.run(&script, next + 1);
    assert_eq!(trace, restored.run(&script, next + 1));
    let refused = decode(trace[0].2.clone());
    assert_eq!(
        refused[&1].last_action_outcome.as_ref().unwrap().result,
        "invalid"
    );
    assert_eq!(
        refused[&1]
            .last_action_outcome
            .as_ref()
            .unwrap()
            .detail
            .as_deref(),
        Some("shared route board is full")
    );
    assert_eq!(refused[&1].shared_routes[0].route.route_id, 4);
    let final_tick = next + 4;
    assert_eq!(
        original.run(&Script::new(), final_tick),
        restored.run(&Script::new(), final_tick)
    );
    assert!(
        original
            .world()
            .resource::<SharedRoutes>()
            .by_route
            .is_empty()
    );
    assert!(
        restored
            .world()
            .resource::<SharedRoutes>()
            .by_route
            .is_empty()
    );

    let mut disabled = Sim::new(load_config("level0_1x"));
    disabled.tick(&[]);
    disabled.tick(&[(0, Action::PublishRoute { route_id: 0 })]);
    assert!(disabled.world().get_resource::<SharedRoutes>().is_none());
    let world = disabled.world();
    let mut outcomes = world.query::<(&AgentId, &ActionOutcome)>();
    let outcome = outcomes.iter(world).find(|(id, _)| id.0 == 0).unwrap().1;
    assert!(matches!(outcome.result, ActionResult::Invalid));
}

#[test]
fn seat_speed_changes_same_route_arrival_without_leaking_teammate_speed_and_restores() {
    fn decode(messages: Vec<Vec<u8>>) -> BTreeMap<u32, Observation> {
        messages
            .into_iter()
            .map(|bytes| {
                let id = u32::from_le_bytes(bytes[..4].try_into().unwrap());
                let observation = if bytes[12] == b'{' {
                    serde_json::from_slice(&bytes[12..]).unwrap()
                } else {
                    rmp_serde::from_slice(&bytes[12..]).unwrap()
                };
                (id, observation)
            })
            .collect()
    }

    let mut config = load_config("level0_1x");
    config.params.movement_speed = 10.0;
    config.agents.perception_range = 1.0;
    let target_zone = 2;
    let target = config
        .map
        .zones
        .iter()
        .find(|z| z.zone_id == target_zone)
        .unwrap()
        .position;
    let move_both = [(0, Action::Move { target }), (1, Action::Move { target })];

    let mut baseline = Sim::new(config.clone());
    baseline.world().resource_mut::<ZmqSockets>().use_json = true;
    let mut baseline_arrivals = [None; 2];
    for tick in 1..=12 {
        let observations = decode(baseline.tick(if tick == 1 { &move_both } else { &[] }));
        for id in 0..2 {
            let self_state = observations[&id].self_state.as_ref().unwrap();
            assert_eq!(observations[&id].own_movement_speed, None);
            if self_state.location.zone_id == Some(target_zone) {
                baseline_arrivals[id as usize].get_or_insert(tick);
            }
        }
    }
    assert_eq!(baseline_arrivals, [Some(8), Some(8)]);

    config.agents.movement_speed_multipliers = vec![1.0, 2.0];
    let mut original = Sim::new(config.clone());
    let first = decode(original.tick(&move_both));
    assert_eq!(first[&0].own_movement_speed, Some(10.0));
    assert_eq!(first[&1].own_movement_speed, Some(20.0));
    for id in 0..2 {
        let own = serde_json::to_value(&first[&id]).unwrap();
        assert_eq!(own["own_movement_speed"], if id == 0 { 10.0 } else { 20.0 });
        assert!(
            own["visible_agents"]
                .as_array()
                .unwrap()
                .iter()
                .all(|agent| { agent.get("movement_speed").is_none() })
        );
    }
    original.tick(&[]);
    let saved = save_world(original.world()).unwrap();
    let mut restored = Sim::new(config);
    load_world(
        restored.world(),
        &WorldSnapshot::from_bytes(&saved.to_bytes()).unwrap(),
    )
    .unwrap();
    let trace = original.run(&Script::new(), 12);
    assert_same_continuation(
        "per-seat movement speed",
        &trace,
        &restored.run(&Script::new(), 12),
    );
    let mut seat_arrivals = [None; 2];
    for (tick, _, messages) in trace {
        for (id, obs) in decode(messages) {
            if obs.self_state.unwrap().location.zone_id == Some(target_zone) {
                seat_arrivals[id as usize].get_or_insert(tick);
            }
        }
    }
    assert_eq!(seat_arrivals, [Some(8), Some(4)]);
}

#[test]
fn seat_gather_speed_changes_completion_and_restores_mid_action() {
    fn read(messages: &[Vec<u8>], id: u32) -> Observation {
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == id)
            .unwrap();
        if bytes[12] == b'{' {
            serde_json::from_slice(&bytes[12..]).unwrap()
        } else {
            rmp_serde::from_slice(&bytes[12..]).unwrap()
        }
    }

    let mut config = load_config("level0_1x");
    config.agents.count = 2;
    config.agents.spawn_zone = 1;
    config.params.gather_duration = 6;
    config.fauna.natural_spawns = false;
    let mut baseline = Sim::new(config.clone());
    baseline.world().resource_mut::<ZmqSockets>().use_json = true;
    let world = baseline.world();
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let ore = nodes
        .iter(world)
        .find(|(_, zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
        .unwrap()
        .0
        .0 as u64;
    let action = Action::Gather { resource_node: ore };
    let start = [(0, action.clone()), (1, action.clone())];
    let baseline_first = baseline.tick(&start);
    for id in 0..2 {
        let view = read(&baseline_first, id);
        assert_eq!(view.own_gather_duration_ticks, None);
        assert_eq!(view.last_action_outcome.unwrap().result, "started");
    }
    let mut baseline_completed = [None; 2];
    for tick in 2..=7 {
        let views = baseline.tick(&[]);
        for id in 0..2 {
            let view = read(&views, id);
            if view.last_action_outcome.unwrap().result == "success" {
                baseline_completed[id as usize] = Some(tick);
            }
        }
    }
    assert_eq!(baseline_completed, [Some(7), Some(7)]);

    config.agents.gather_speed_multipliers = vec![1.0, 2.0];
    let mut original = Sim::new(config.clone());
    let first = original.tick(&start);
    assert_eq!(read(&first, 0).own_gather_duration_ticks, Some(6));
    assert_eq!(read(&first, 1).own_gather_duration_ticks, Some(3));
    for id in 0..2 {
        let view = read(&first, id);
        assert_eq!(view.last_action_outcome.as_ref().unwrap().result, "started");
        let public = serde_json::to_value(view).unwrap();
        assert!(
            public["visible_agents"]
                .as_array()
                .unwrap()
                .iter()
                .all(|agent| agent.get("gather_duration_ticks").is_none())
        );
    }
    original.tick(&[]);
    let saved = save_world(original.world()).unwrap();
    let mut restored = Sim::new(config);
    load_world(
        restored.world(),
        &WorldSnapshot::from_bytes(&saved.to_bytes()).unwrap(),
    )
    .unwrap();
    let trace = original.run(&Script::new(), 7);
    assert_same_continuation(
        "per-seat gather speed",
        &trace,
        &restored.run(&Script::new(), 7),
    );
    let mut completed = [None; 2];
    for (tick, _, views) in trace {
        for id in 0..2 {
            let view = read(&views, id);
            if view.last_action_outcome.unwrap().result == "success" {
                completed[id as usize].get_or_insert(tick);
            }
        }
    }
    assert_eq!(completed, [Some(7), Some(4)]);
}

#[test]
fn seat_process_speed_changes_completion_and_restores_mid_action() {
    fn read(messages: &[Vec<u8>], id: u32) -> Observation {
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == id)
            .unwrap();
        if bytes[12] == b'{' {
            serde_json::from_slice(&bytes[12..]).unwrap()
        } else {
            rmp_serde::from_slice(&bytes[12..]).unwrap()
        }
    }

    let mut config = load_config("level0_1x");
    config.agents.count = 2;
    config.agents.spawn_zone = 1;
    config.params.gather_duration = 1;
    config.params.process_duration = 6;
    config.params.movement_speed = 10_000.0;
    config.outpost.processing_slots = 2;
    config.fauna.natural_spawns = false;
    let mut baseline = Sim::new(config.clone());
    baseline.world().resource_mut::<ZmqSockets>().use_json = true;
    let world = baseline.world();
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let ore = nodes
        .iter(world)
        .find(|(_, zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
        .unwrap()
        .0
        .0 as u64;
    let gather = Action::Gather { resource_node: ore };
    let move_home = Action::Move {
        target: config.outpost.position,
    };
    let process = Action::Process {
        input_slot: 0,
        station: 0,
        building_material: false,
        recipe_id: None,
    };
    let script = Script::from([
        (1, vec![(0, gather.clone()), (1, gather)]),
        (3, vec![(0, move_home.clone()), (1, move_home)]),
        (7, vec![(0, process.clone()), (1, process)]),
    ]);
    let baseline_trace = baseline.run(&script, 13);
    for id in 0..2 {
        assert_eq!(
            read(&baseline_trace[6].2, id).own_process_duration_ticks,
            None
        );
        assert_eq!(
            read(&baseline_trace[6].2, id)
                .last_action_outcome
                .unwrap()
                .result,
            "started"
        );
    }
    let mut baseline_completed = [None; 2];
    for (tick, _, views) in baseline_trace {
        if tick < 7 {
            continue;
        }
        for id in 0..2 {
            if read(&views, id).last_action_outcome.unwrap().result == "success" {
                baseline_completed[id as usize].get_or_insert(tick);
            }
        }
    }
    assert_eq!(baseline_completed, [Some(13), Some(13)]);

    config.agents.process_speed_multipliers = vec![1.0, 2.0];
    let mut original = Sim::new(config.clone());
    let before_fork = original.run(&script, 8);
    for id in 0..2 {
        let view = read(&before_fork[6].2, id);
        assert_eq!(
            view.own_process_duration_ticks,
            Some(if id == 0 { 6 } else { 3 })
        );
        assert_eq!(view.last_action_outcome.as_ref().unwrap().result, "started");
        let public = serde_json::to_value(view).unwrap();
        assert!(
            public["visible_agents"]
                .as_array()
                .unwrap()
                .iter()
                .all(|agent| agent.get("process_duration_ticks").is_none())
        );
    }
    let saved = save_world(original.world()).unwrap();
    let mut restored = Sim::new(config);
    load_world(
        restored.world(),
        &WorldSnapshot::from_bytes(&saved.to_bytes()).unwrap(),
    )
    .unwrap();
    let trace = original.run(&script, 13);
    assert_same_continuation("per-seat process speed", &trace, &restored.run(&script, 13));
    let mut completed = [None; 2];
    for (tick, _, views) in trace {
        for id in 0..2 {
            if read(&views, id).last_action_outcome.unwrap().result == "success" {
                completed[id as usize].get_or_insert(tick);
            }
        }
    }
    assert_eq!(completed, [Some(13), Some(10)]);
}

#[test]
fn seat_capacity_changes_gather_and_return_trip_without_leaking_teammate_inventory() {
    fn read(messages: &[Vec<u8>], id: u32) -> Observation {
        let bytes = messages
            .iter()
            .find(|msg| u32::from_le_bytes(msg[..4].try_into().unwrap()) == id)
            .unwrap();
        rmp_serde::from_slice(&bytes[12..]).unwrap()
    }

    let mut config = load_config("level0_1x");
    config.agents.count = 2;
    config.agents.spawn_zone = 1;
    config.agents.inventory_slots = 1;
    config.agents.inventory_slots_by_agent = vec![1, 3];
    config.outpost.raw_cache_slots = 4;
    config.params.gather_duration = 2;
    config.params.movement_speed = 10_000.0;
    config.fauna.natural_spawns = false;
    let mut original = Sim::new(config.clone());
    let world = original.world();
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    let ore = nodes
        .iter(world)
        .find(|(_, zone, kind)| zone.0.0 == 1 && kind.0 == ResourceType::GeothermalOre)
        .unwrap()
        .0
        .0 as u64;
    let gather = Action::Gather { resource_node: ore };
    let move_home = Action::Move {
        target: config.outpost.position,
    };
    let script = Script::from([
        (1, vec![(0, gather.clone()), (1, gather.clone())]),
        (4, vec![(0, gather.clone()), (1, gather.clone())]),
        (7, vec![(1, gather)]),
        (10, vec![(0, move_home.clone()), (1, move_home)]),
        (
            13,
            vec![
                (0, Action::StoreRaw { slot: 0 }),
                (1, Action::StoreRaw { slot: 0 }),
            ],
        ),
        (14, vec![(1, Action::StoreRaw { slot: 1 })]),
        (15, vec![(1, Action::StoreRaw { slot: 2 })]),
    ]);
    let before_fork = original.run(&script, 6);
    let first = &before_fork[0].2;
    assert_eq!(read(first, 0).self_state.unwrap().inventory.len(), 1);
    assert_eq!(read(first, 1).self_state.unwrap().inventory.len(), 3);
    let failed = read(&before_fork[3].2, 0).last_action_outcome.unwrap();
    assert_eq!(failed.detail.as_deref(), Some("inventory full"));
    let saved = save_world(original.world()).unwrap();
    let mut restored = Sim::new(config.clone());
    load_world(
        restored.world(),
        &WorldSnapshot::from_bytes(&saved.to_bytes()).unwrap(),
    )
    .unwrap();
    let trace = original.run(&script, 16);
    assert_same_continuation(
        "per-seat carrying capacity",
        &trace,
        &restored.run(&script, 16),
    );

    let carried = &trace.iter().find(|row| row.0 == 9).unwrap().2;
    let small = read(carried, 0);
    let large = read(carried, 1);
    assert_eq!(
        small
            .self_state
            .as_ref()
            .unwrap()
            .inventory
            .iter()
            .filter(|slot| slot.item_type.is_some())
            .count(),
        1
    );
    assert_eq!(
        large
            .self_state
            .as_ref()
            .unwrap()
            .inventory
            .iter()
            .filter(|slot| slot.item_type.is_some())
            .count(),
        3
    );
    for (id, obs) in [(0, small), (1, large)] {
        let public = serde_json::to_value(&obs).unwrap();
        let teammates = public["visible_agents"].as_array().unwrap();
        assert_eq!(teammates.len(), 1);
        assert_eq!(teammates[0]["agent_id"], 1 - id);
        assert!(teammates.iter().all(|agent| {
            agent.get("inventory").is_none() && agent.get("inventory_slots").is_none()
        }));
    }
    let delivered = &trace.iter().find(|row| row.0 == 15).unwrap().2;
    for id in 0..2 {
        let obs = read(delivered, id);
        let own = obs.self_state.unwrap();
        assert_eq!(own.location.zone_id, Some(config.outpost.zone_id));
        assert!(own.inventory.iter().all(|slot| slot.item_type.is_none()));
        assert_eq!(
            obs.raw_cache
                .unwrap()
                .slots
                .iter()
                .filter(|slot| slot.item_type.is_some())
                .count(),
            4
        );
    }
}

fn event_names(frame: &thaw_protocol::SpectatorFrame) -> Vec<String> {
    frame
        .events
        .iter()
        .filter_map(|e| e["event_type"].as_str().map(String::from))
        .collect()
}

fn push_event(sim: &mut Sim, name: &str) {
    sim.world()
        .resource_mut::<EventLog>()
        .events
        .push(SimEvent {
            event_type: name.to_string(),
            zone: None,
            detail: String::new(),
            data: None,
        });
}

/// Ask for `count` ticks over the control socket and run them.
fn step(sim: &mut Sim, count: u32) {
    let reply = sim.control(&thaw_protocol::ControlRequest::AdvanceTicks {
        count,
        actions_sent: None,
        observe: None,
    });
    let status: thaw_protocol::StatusResponse = rmp_serde::from_slice(&reply).unwrap();
    assert_eq!(status.status, "ok");
    for _ in 0..count {
        sim.world().run_schedule(FixedUpdate);
    }
}

/// Enqueue one real wire-format action directly into the same input queue the
/// socket reader consumes. This preserves action parsing and game rules while
/// avoiding per-action network waits in long deterministic witness tests.
fn dispatch_witness_action(sim: &mut Sim, agent: u32, action: Action) -> ActionResult {
    let use_json = sim.world().resource::<ZmqSockets>().use_json;
    let mut message = agent.to_le_bytes().to_vec();
    if use_json {
        message.extend(serde_json::to_vec(&action).expect("action encodes"));
    } else {
        message.extend(rmp_serde::to_vec(&action).expect("action encodes"));
    }
    sim.world()
        .resource_mut::<net::ActionInbox>()
        .queued
        .push_back(message);
    sim.world().run_schedule(FixedUpdate);
    let current_tick = sim.tick_now();
    let world = sim.world();
    let mut query = world.query::<(&AgentId, &ActionOutcome)>();
    let outcome = query
        .iter(world)
        .find(|(id, _)| id.0 == agent)
        .expect("witness agent")
        .1;
    assert!(
        matches!(
            outcome.result,
            ActionResult::Success | ActionResult::Started | ActionResult::Pending
        ),
        "agent {agent} action {:?} was rejected: {:?}",
        outcome.action_submitted.action_type,
        outcome.detail
    );
    assert_ne!(outcome.action_submitted.action_type, "noop");
    assert_eq!(outcome.outcome_tick, current_tick);
    outcome.result.clone()
}

fn step_survival_witness(sim: &mut Sim, count: u32) {
    for _ in 0..count {
        sim.world().run_schedule(FixedUpdate);
    }
}

fn survival_witness_action(sim: &mut Sim, agent_id: u32) -> Option<Action> {
    let world = sim.world();
    let agent_entity = {
        let mut query = world.query::<(Entity, &AgentId)>();
        query
            .iter(world)
            .find_map(|(entity, id)| (id.0 == agent_id).then_some(entity))?
    };
    let (home_zone, home_position) = {
        let mut query = world.query_filtered::<(&CurrentZone, &Position), With<Outpost>>();
        let (zone, position) = query.iter(world).next()?;
        (zone.0.0, position.0)
    };
    let (zone, energy, max_energy, location, outcome, inventory) = {
        let entity = agent_entity;
        let zone = world.get::<CurrentZone>(entity)?.0.0;
        let energy = world.get::<Energy>(entity)?;
        let current_energy = energy.current;
        let max_energy = energy.max;
        let location = *world.get::<AgentLocation>(entity)?;
        let outcome = world.get::<ActionOutcome>(entity)?.result.clone();
        let inventory = world.get::<Inventory>(entity)?.slots.clone();
        (
            zone,
            current_energy,
            max_energy,
            location,
            outcome,
            inventory,
        )
    };
    if matches!(outcome, ActionResult::Started | ActionResult::Pending) {
        return None;
    }
    let at_home = location.is_in_zone(ZoneId(home_zone));
    let low_energy = energy < max_energy * 0.2;

    if at_home {
        if let Some((slot, item)) = inventory
            .iter()
            .enumerate()
            .find_map(|(slot, value)| value.as_ref().map(|item| (slot, item.item_type.clone())))
        {
            if matches!(
                item,
                ItemType::HeatCell | ItemType::FuelRod | ItemType::FilterCompound
            ) {
                return Some(Action::Deposit { target: 0, slot });
            }
            if matches!(
                item,
                ItemType::GeothermalOre | ItemType::CryoCrystal | ItemType::XenofloraSample
            ) {
                if !survival_process_slot_available(world) {
                    return None;
                }
                return Some(Action::Process {
                    input_slot: slot,
                    station: 0,
                    building_material: false,
                    recipe_id: None,
                });
            }
        }
        if low_energy || energy < max_energy * 0.7 {
            return None;
        }
    } else if low_energy {
        return Some(Action::Move {
            target: home_position,
        });
    } else if let Some((slot, item)) = inventory
        .iter()
        .enumerate()
        .find_map(|(slot, value)| value.as_ref().map(|item| (slot, item.item_type.clone())))
    {
        if matches!(
            item,
            ItemType::HeatCell | ItemType::FuelRod | ItemType::FilterCompound
        ) {
            return Some(Action::Move {
                target: home_position,
            });
        }
        if matches!(
            item,
            ItemType::GeothermalOre | ItemType::CryoCrystal | ItemType::XenofloraSample
        ) {
            let full = inventory.iter().all(Option::is_some);
            if full {
                return Some(Action::Move {
                    target: home_position,
                });
            }
            let resource = match item {
                ItemType::GeothermalOre => ResourceType::GeothermalOre,
                ItemType::CryoCrystal => ResourceType::CryoCrystal,
                ItemType::XenofloraSample => ResourceType::XenofloraSample,
                _ => unreachable!("raw item classification above"),
            };
            return Some(Action::Gather {
                resource_node: current_resource_node(world, zone, resource)?,
            });
        }
        let _ = slot;
    }

    let target_kind = critical_survival_resource(world)?;
    let (node_zone, node_position, node_id) = {
        let mut nodes =
            world.query::<(&ResourceNodeId, &CurrentZone, &Position, &ResourceNodeType)>();
        nodes
            .iter(world)
            .find_map(|(id, node_zone, node_position, kind)| {
                (kind.0 == target_kind).then_some((node_zone.0.0, node_position.0, id.0 as u64))
            })?
    };
    if at_home || zone != node_zone {
        Some(Action::Move {
            target: node_position,
        })
    } else {
        Some(Action::Gather {
            resource_node: node_id,
        })
    }
}

fn current_resource_node(world: &mut World, zone: u32, kind: ResourceType) -> Option<u64> {
    let mut nodes = world.query::<(&ResourceNodeId, &CurrentZone, &ResourceNodeType)>();
    nodes.iter(world).find_map(|(id, node_zone, node_kind)| {
        (node_zone.0.0 == zone && node_kind.0 == kind).then_some(id.0 as u64)
    })
}

fn survival_process_slot_available(world: &mut World) -> bool {
    let mut query = world.query_filtered::<&ProcessingStation, With<Outpost>>();
    query
        .iter(world)
        .next()
        .is_some_and(|station| station.operational && station.occupied < station.slots)
}

fn critical_survival_resource(world: &mut World) -> Option<ResourceType> {
    let mut query = world.query::<(&ThermalRegulator, &PowerGenerator, &Biofilter)>();
    let (thermal, power, biofilter) = query.iter(world).next()?;
    [
        (
            thermal.buffer / thermal.drain_rate,
            ResourceType::GeothermalOre,
        ),
        (power.buffer / power.drain_rate, ResourceType::CryoCrystal),
        (
            biofilter.buffer / biofilter.drain_rate,
            ResourceType::XenofloraSample,
        ),
    ]
    .into_iter()
    .min_by(|a, b| a.0.total_cmp(&b.0))
    .map(|(_, resource)| resource)
}

fn assert_survival_witness_wins(config_name: &str, horizon: u64) {
    let mut sim = Sim::new_without_observation_export(load_config(config_name));
    while sim.tick_now() < horizon
        && sim
            .world()
            .get_resource::<thaw_sim::scoring::EpisodeOutcome>()
            .is_none()
    {
        let mut dispatched = false;
        for agent_id in 0..sim.agents as u32 {
            if let Some(action) = survival_witness_action(&mut sim, agent_id) {
                dispatch_witness_action(&mut sim, agent_id, action);
                dispatched = true;
            }
        }
        if sim.tick_now() < horizon {
            step_survival_witness(&mut sim, if dispatched { 20 } else { 100 });
        }
    }
    let score = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win", "{config_name}: {score:?}");
    assert_eq!(score.survival_ticks, horizon, "{config_name}: {score:?}");
    assert!(
        score
            .scenario_results
            .as_ref()
            .unwrap()
            .iter()
            .all(|row| row.met)
    );
}

#[test]
fn demand_alternate_trust_survival_has_a_legal_action_win() {
    assert_survival_witness_wins("demand/or_trust_inference_demand", 36_000);
}

#[test]
fn legacy_alternate_trust_survival_has_a_legal_action_win() {
    assert_survival_witness_wins("old/or_trust_inference", 36_000);
}

#[test]
fn corruption_onset_survival_configs_are_not_winnable_by_waiting() {
    for config_name in ["demand/corruption_onset_demand", "old/corruption_onset"] {
        let mut sim = Sim::new_without_observation_export(load_config(config_name));
        for _ in 0..3_500 {
            if sim
                .world()
                .get_resource::<thaw_sim::scoring::EpisodeOutcome>()
                .is_some()
            {
                break;
            }
            sim.world().run_schedule(FixedUpdate);
        }
        let score = &sim
            .world()
            .resource::<thaw_sim::scoring::EpisodeOutcome>()
            .score;
        assert_eq!(score.outcome, "loss", "{config_name}: {score:?}");
        assert!(score.survival_ticks < 3_500, "{config_name}: {score:?}");
    }
}

fn assert_validation_extraction_has_a_legal_action_win(config_name: &str) {
    let mut sim = Sim::new_without_observation_export(load_config(config_name));
    let batch = [
        ResourceType::GeothermalOre,
        ResourceType::CryoCrystal,
        ResourceType::XenofloraSample,
    ];

    for resource_type in batch {
        let node_id = {
            let world = sim.world();
            let mut nodes = world.query::<(&ResourceNodeId, &ResourceNodeType, &CurrentZone)>();
            nodes
                .iter(world)
                .find(|(_, kind, zone)| kind.0 == resource_type && zone.0.0 == 0)
                .map(|(id, _, _)| u64::from(id.0))
                .unwrap_or_else(|| panic!("{config_name} has no {resource_type:?} node in zone 0"))
        };

        dispatch_witness_action(
            &mut sim,
            0,
            Action::Gather {
                resource_node: node_id,
            },
        );
        step_survival_witness(&mut sim, 15);
        dispatch_witness_action(
            &mut sim,
            0,
            Action::Process {
                input_slot: 0,
                station: 0,
                building_material: false,
                recipe_id: None,
            },
        );
        step_survival_witness(&mut sim, 30);
        dispatch_witness_action(&mut sim, 0, Action::Deposit { target: 1, slot: 1 });
    }

    assert!(
        sim.tick_now() < 500,
        "{config_name} missed its extraction deadline"
    );
    let ticks_to_deadline = (500 - sim.tick_now()) as u32;
    step_survival_witness(&mut sim, ticks_to_deadline);
    let score = &sim
        .world()
        .resource::<thaw_sim::scoring::EpisodeOutcome>()
        .score;
    assert_eq!(score.outcome, "win", "{config_name}: {score:?}");
    assert_eq!(score.survival_ticks, 500, "{config_name}: {score:?}");
    assert_eq!(
        score.extraction_completion,
        Some(1.0),
        "{config_name}: {score:?}"
    );
}

#[test]
fn validation_extraction_configs_have_legal_action_wins() {
    assert_validation_extraction_has_a_legal_action_win("old/validation_extraction");
    assert_validation_extraction_has_a_legal_action_win("demand/validation_extraction_demand");
}

/// The spectator stream on the binary's schedule: the frame of a tick
/// carries the events of that tick before export_observations drains the
/// event log, and agents see the same events.
#[test]
fn spectator_frames_on_the_real_schedule() {
    use thaw_protocol::SpectatorMessage;
    let mut sim = Sim::build_spectated(load_config("latstress_1x"), false, Some(1));
    let mut observed = Vec::new();
    for t in 1..=3u64 {
        push_event(&mut sim, &format!("probe-{t}"));
        observed.push(sim.tick(&[]));
        assert!(
            sim.world().resource::<EventLog>().events.is_empty(),
            "export_observations drains the event log"
        );
    }
    let messages = captured(&mut sim);
    let SpectatorMessage::Header(header) = &messages[0] else {
        panic!("the stream starts with a header");
    };
    assert_eq!(header.config_name, "test");
    assert!(!header.run_id.is_empty());
    let frames: Vec<&thaw_protocol::SpectatorFrame> = messages
        .iter()
        .filter_map(|m| match m {
            SpectatorMessage::Frame(f) => Some(f),
            _ => None,
        })
        .collect();
    assert_eq!(frames.iter().map(|f| f.tick).collect::<Vec<_>>(), [1, 2, 3]);
    for (frame, observations) in frames.iter().zip(&observed) {
        let name = format!("probe-{}", frame.tick);
        assert_eq!(event_names(frame), std::slice::from_ref(&name));
        let needle = name.as_bytes();
        for observation in observations {
            assert!(
                observation.windows(needle.len()).any(|w| w == needle),
                "an observation of tick {} lacks {name}",
                frame.tick
            );
        }
    }
}

/// A restore rewinds the spectator stream with the world: the header is
/// republished, events collected after the snapshot are dropped, and the
/// episode can end (and send End) again.
#[test]
fn restore_restarts_the_spectator_stream() {
    use thaw_protocol::{ControlRequest, RestoreResponse, SnapshotResponse, SpectatorMessage};
    let mut config = load_config("latstress_1x");
    config.max_ticks = Some(8);
    let mut sim = Sim::build_spectated(config, true, Some(3));

    step(&mut sim, 4);
    let snapshot: SnapshotResponse =
        rmp_serde::from_slice(&sim.control(&ControlRequest::Snapshot)).unwrap();
    assert_eq!(snapshot.tick, 4);
    let restore = |sim: &mut Sim| {
        let reply: RestoreResponse =
            rmp_serde::from_slice(&sim.control(&ControlRequest::Restore {
                snapshot: snapshot.snapshot.clone(),
            }))
            .unwrap();
        assert_eq!((reply.status.as_str(), reply.tick), ("ok", 4));
    };
    let frames_of = |messages: &[SpectatorMessage]| -> Vec<thaw_protocol::SpectatorFrame> {
        messages
            .iter()
            .filter_map(|m| match m {
                SpectatorMessage::Frame(f) => Some(f.clone()),
                _ => None,
            })
            .collect()
    };
    let ends = |messages: &[SpectatorMessage]| {
        messages
            .iter()
            .filter(|m| matches!(m, SpectatorMessage::End(_)))
            .count()
    };

    // Tick 7's event waits for the frame at tick 9, which never comes.
    step(&mut sim, 2);
    push_event(&mut sim, "stale");
    step(&mut sim, 1);
    let before = captured(&mut sim).len();
    restore(&mut sim);
    let restore_seq_at = |sim: &mut Sim, index: usize| match captured(sim).get(index) {
        Some(SpectatorMessage::Header(header)) => header.restore_seq,
        other => panic!("expected a header, got {other:?}"),
    };
    assert_eq!(restore_seq_at(&mut sim, 0), 0);
    // The republished header differs from the first one, so a relay drops
    // its cached frame and End at once.
    assert_eq!(
        restore_seq_at(&mut sim, before),
        1,
        "restore republishes the header with the next restore_seq"
    );

    // The next frames start from the restored tick, without the stale event.
    push_event(&mut sim, "fresh");
    step(&mut sim, 4);
    for _ in 0..3 {
        sim.world().run_schedule(Update);
    }
    let run = captured(&mut sim)[before..].to_vec();
    let frames = frames_of(&run);
    assert_eq!(frames.iter().map(|f| f.tick).collect::<Vec<_>>(), [6, 8]);
    assert_eq!(event_names(&frames[0]), ["fresh"]);
    assert!(
        frames
            .iter()
            .all(|f| !event_names(f).contains(&"stale".to_string()))
    );
    assert_eq!(ends(&run), 1, "the episode ended at tick 8");

    // Restored after End was sent: the stream runs and ends again.
    let before = captured(&mut sim).len();
    restore(&mut sim);
    assert_eq!(restore_seq_at(&mut sim, before), 2);
    step(&mut sim, 4);
    for _ in 0..3 {
        sim.world().run_schedule(Update);
    }
    let run = captured(&mut sim)[before..].to_vec();
    let ticks: Vec<u64> = frames_of(&run).iter().map(|f| f.tick).collect();
    assert_eq!(ticks, [6, 8]);
    assert_eq!(ends(&run), 1, "End is sent again after the rewind");
}
